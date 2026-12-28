from __future__ import annotations

import hashlib
import subprocess
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import httpx
import pytest

from cit.collect import Collector, code_commit, command, key
from cit.documents import compare, extract, load_documents, snapshot
from cit.health import health, source_health
from cit.http import (
    CrawlDelayTooLong,
    HttpError,
    Page,
    PoliteClient,
    ResponseTooLarge,
    RobotsDisallowed,
    SourceDeadlineExceeded,
)
from cit.models import Document, DocumentChange, IndexValue, Price, SourceStatus
from cit.normalise import ParseError, UnknownGpu, commitment, gpu_model, parse_money, region
from cit.registry import load_registry
from cit.store import Ledger

REG = load_registry(Path("config"))
DOCS = load_documents(Path("config/documents.toml"), REG)
DOC = DOCS["modal-terms"]
URL = "https://local.test/items"
START = datetime(2026, 11, 29, tzinfo=UTC)
ROOT = Path("tests/fixtures/synthetic")


class Clock:
    def __init__(self) -> None:
        self.t = 0.0

    def time(self) -> float:
        return self.t

    def sleep(self, duration: float) -> None:
        self.t += duration


def client(handler: Callable[[httpx.Request], httpx.Response]) -> PoliteClient:
    clock = Clock()
    return PoliteClient(httpx.MockTransport(handler), clock=clock.time, sleep=clock.sleep)


@pytest.mark.parametrize("code", [401, 403, 429, 500, 503])
def test_robots_errors(code: int) -> None:
    calls = []

    def handle(req: httpx.Request) -> httpx.Response:
        calls.append(req.url.path)
        return httpx.Response(code)

    http = client(handle)
    for _ in range(2):
        with pytest.raises(RobotsDisallowed):
            http.get(URL)
    assert calls == ["/robots.txt"] * (3 if code >= 500 or code==429 else 1)


def test_robots_paths() -> None:
    calls = []

    def handle(req: httpx.Request) -> httpx.Response:
        calls.append(str(req.url))
        if req.url.path == "/robots.txt":
            return httpx.Response(
                200,
                text="User-agent: *\nAllow: /\nDisallow: /items/private\nDisallow: /*.pdf$\nCrawl-delay: 4",
            )
        return httpx.Response(302, headers={"location": "https://other.test/items/private"})

    http = client(handle)
    for path in ("/private", "/a.pdf", ""):
        with pytest.raises(RobotsDisallowed):
            http.get(URL + path)
    assert calls == ["https://local.test/robots.txt", URL, "https://other.test/robots.txt"]
    assert http.clock() == 4


@pytest.mark.parametrize(
    "status,delay,attempts", [(503, "9", 2), (404, "", 1), (429, "65", 1), (422, "", 1)]
)
def test_retry(status: int, delay: str, attempts: int) -> None:
    calls = []

    def handle(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/robots.txt":
            return httpx.Response(404)
        calls.append(req.url)
        if len(calls) == 1:
            return httpx.Response(status, headers={"Retry-After": delay})
        return httpx.Response(200, content=b"keep\nomit\nkeep")

    http = client(handle)
    if attempts == 1:
        with pytest.raises(HttpError) as err:
            http.get(URL)
        assert err.value.status == status
    else:
        page = http.get_filtered_lines(URL, lambda line: line == b"keep", 16)
        assert page.body == b"keep\nkeep"
        assert page.sha256 == hashlib.sha256(b"keep\nomit\nkeep").hexdigest()
        assert http.clock() == 11
    assert len(calls) == attempts


def test_limits() -> None:
    http = client(lambda req: httpx.Response(200, content=b"User-agent: *\nCrawl-delay: 61"))
    with pytest.raises(CrawlDelayTooLong):
        http.get(URL)
    http = client(lambda req: httpx.Response(200, content=b"abcdefgh"))
    with pytest.raises(ResponseTooLarge):
        http.get_filtered_lines(URL, bool, 3)
    http.start_source(1)
    with pytest.raises(SourceDeadlineExceeded):
        http.get(URL)


@pytest.mark.parametrize(
    ("text", "amount", "currency"),
    [
        ("$2.49", "2.49", "USD"),
        ("$1,234.50", "1234.50", "USD"),
        ("USD 2.49", "2.49", "USD"),
        ("2.49 USD", "2.49", "USD"),
        ("€2.10", "2.10", "EUR"),
        ("2,49 €", "2.49", "EUR"),
        ("£1.99", "1.99", "GBP"),
        ("$2", "2", "USD"),
    ],
)
def test_money(text: str, amount: str, currency: str) -> None:
    value = parse_money(text)
    assert (value.amount, value.currency) == (Decimal(amount), currency)


@pytest.mark.parametrize(
    "text", ["$2-$3", "from $2", "contact us", "$2 and $3", "1.99", "2,3 €", "€£2"]
)
def test_invalid_money(text: str) -> None:
    with pytest.raises(ParseError):
        parse_money(text)


def test_normalisation() -> None:
    assert gpu_model("H-100 sXm5", REG) == "h100-sxm"
    assert gpu_model("H 100", REG) == "h100-unspecified"
    with pytest.raises(UnknownGpu):
        gpu_model("Z800", REG)
    assert region("us-east-1") == "us" and region("unlabelled") == "unknown"
    assert commitment("3-yr reserved") == ("reserved", 36)
    assert commitment("12 months") == commitment("1 year") == ("reserved", 12)


def page(body: bytes) -> Page:
    return Page(URL, URL, 200, "text/html", body, hashlib.sha256(body).hexdigest(), START)


def test_document_comparison() -> None:
    sentence = "Quiet clouds pass above the lake while our team records each changing colour today"
    old = extract(
        page(
            f"<main><nav>gone</nav><h1>A</h1>{sentence} median 3%<h2>B</h2>two<h2>C</h2>three<h2>D</h2>four</main>".encode()
        ),
        DOC,
    )
    old = replace(old, record_id="do-20261129T000000Z-00001")
    new = extract(
        page(b"<main><h2>B</h2>two<h1>A</h1>mean 4%<h2>E</h2>three<h2>F</h2>five</main>"), DOC
    )
    new = replace(new, record_id="do-20261130T000000Z-00001")
    assert compare(old, [])[1][0].change_type == "first_seen"
    same, events = compare(replace(new, text_sha256=old.text_sha256), [old])
    assert same.same_as == old.record_id and same.sections is None and not events
    for item in [old, new]:
        assert (
            compare(replace(item, extractor_version="2"), [old])[1][0].change_type == "rebaselined"
        )
    gone = snapshot(client(lambda req: httpx.Response(404)), DOC)
    assert compare(gone, [old])[1][0].change_type == "unavailable"
    assert not compare(gone, [old, gone])[1]
    assert [c.change_type for c in compare(old, [old, gone])[1]] == ["available_again"]
    events = compare(new, [old, same, gone])[1]
    assert [e.change_type for e in events] == ["available_again", "changed"]
    assert {d.op for d in events[-1].sections} == {
        "changed",
        "added",
        "removed",
        "renamed",
        "moved",
    }
    assert all(" ".join(sentence.split()[i : i + 12]) not in str([old, events]) for i in range(3))
    assert "3%" in events[-1].summary and "4%" in events[-1].summary
    with pytest.raises(ValueError):
        extract(page(b"<main><script>secret</script></main>"), DOC)


def test_collector(tmp_path: Path) -> None:
    registry = load_registry(Path("config"))
    ledger = Ledger(tmp_path / "ledger", registry=registry)
    good = registry.sources["modal"]
    cfg = registry.sources["gcp"]
    registry.sources["gcp"] = replace(cfg, min_rows=4)
    registry.sources["jarvis"] = replace(registry.sources["jarvis"], terms_status="unreviewed")
    calls = []

    def handle(req: httpx.Request) -> httpx.Response:
        calls.append(str(req.url))
        if req.url.path == "/robots.txt":
            return httpx.Response(404)
        if str(req.url) == good.urls[0]:
            return httpx.Response(200, content=(ROOT / "modal/page.html").read_bytes())
        if str(req.url) == cfg.urls[0]:
            return httpx.Response(200, content=(ROOT / "gcp/page.html").read_bytes())
        if str(req.url) == registry.sources["clore"].urls[0]:
            raise httpx.ReadTimeout("timeout")
        raise ValueError("invalid")

    http = client(handle)
    run = Collector(registry, ledger, http, started_at=START).run(
        {}, {"clore", "cirrascale", "modal", "gcp", "jarvis"}
    )
    assert not any("jarvis" in url for url in calls)
    assert [s.status for s in run.source_status] == [
        "failed",
        "failed",
        "ok",
        "skipped_terms",
        "failed",
    ]
    assert len(run.prices) == 3 and not ledger.verify()
    for n in range(1, 4):
        if n == 3:
            registry.sources["modal"] = good
        else:
            registry.sources["modal"] = replace(good, min_rows=6)
        bundle = Collector(registry, ledger, http, started_at=START + timedelta(days=n)).run(
            {}, {"modal"}
        )
        state = source_health(ledger.read(type(bundle.source_status[0])))["modal"]
        assert state.stale_since == (START if n != 3 else None)
        assert state.last_success == (START if n != 3 else START + timedelta(days=3))
    assert not ledger.verify()


def test_restatement_and_capture(tmp_path: Path) -> None:
    ledger = Ledger(tmp_path / "history", registry=REG)
    data = (ROOT / "mpw-llm/page.json").read_bytes()

    def handle(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/robots.txt":
            return httpx.Response(404)
        if req.url.path.endswith(".json"):
            return httpx.Response(200, content=data)
        return httpx.Response(200, content=b"<main>Median 18%</main>")

    http = client(handle)
    for n, count in enumerate([3, 1, 2]):
        if n == 2:
            data = data.replace(b"13.11", b"21.10")
        bundle = Collector(REG, ledger, http, started_at=START + timedelta(days=n)).run(
            {"modal-terms": DOC}, {"mpw-llm", "doc:modal-terms"}
        )
        assert len(bundle.index_values) == count
        assert len(bundle.documents) == 1
    assert len(list(ledger.read(IndexValue))) == 6 and not ledger.verify()
    assert len(list(ledger.read(DocumentChange))) == 1 and len(list(ledger.read(Document))) == 3
    assert health(ledger, REG)["mpw-llm"].publisher_stale
    unused = tmp_path / "dry"
    assert command(unused, dry_run=True, only=["mpw-llm"], client=http) == 0
    assert not unused.exists()


def test_failures_and_disabled_sources(tmp_path: Path) -> None:
    requested = []

    def refuse(req: httpx.Request) -> httpx.Response:
        requested.append(req.url)
        return httpx.Response(403)

    http = client(refuse)
    root = tmp_path / "ledger"
    assert command(root, only=["modal", "jarvis", "gpuhunt"], client=http) == 0
    ledger = Ledger(root)
    assert not ledger.verify()
    assert all(r.status in ("skipped_robots", "disabled") for r in ledger.read(SourceStatus))
    assert len(requested) == 2
    assert all(req.path == "/robots.txt" and "amazonaws" not in req.host for req in requested)


def test_limits_and_jump(tmp_path: Path) -> None:
    from cit.sources import ParseResult
    from cit.sources.modal import parse

    cfg = REG.sources["modal"]
    ledger = Ledger(tmp_path / "ledger", registry=REG)
    http = client(lambda req: httpx.Response(404))
    parsed = parse([page((ROOT / "modal/page.html").read_bytes())], cfg, REG)
    price = parsed.rows[0]
    assert isinstance(price, Price)
    collector = Collector(REG, ledger, http, started_at=START)
    collector.previous[key(price)] = Decimal("0.3")
    invalid = replace(price, price=Decimal(5), usd_per_gpu_hour=Decimal(18000))
    assert collector.accept(cfg, ParseResult(rows=[price, invalid]))[0] is None
    assert not collector.bundle.prices
    count, notes, partial = collector.accept(cfg, ParseResult(rows=[invalid] + [price] * 2001))
    assert count == 2000 and partial
    assert any("2001" in msg for msg in notes)
    assert any("60%" in msg for msg in notes)
    assert len(collector.bundle.prices) == 2000


def test_pdf_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    from cit.documents import pdf_sections

    class Sheet:
        def __init__(self, text: str) -> None:
            self.text = text

        def extract_text(self) -> str:
            return self.text

    class Reader:
        def __init__(self, stream: object) -> None:
            self.pages = [Sheet("1. Scope\nAlpha"), Sheet("Beta")]

    monkeypatch.setattr("cit.documents.pypdf.PdfReader", Reader)
    assert pdf_sections(b"pdf") == [("Page 1", "1. Scope\nAlpha"), ("Page 2", "Beta")]


def test_capture_guard(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CI", "true")
    with pytest.raises(ValueError, match="CI"):
        command(
            tmp_path,
            capture_docs=True,
            doc_id="modal-terms",
            client=client(lambda request: httpx.Response(200)),
        )


def test_clean_run(tmp_path: Path) -> None:
    sources = {s.urls[0]: s.id for s in REG.sources.values() if s.enabled}
    docs = {d.url for d in DOCS.values() if d.enabled}
    seen = set()

    def fake(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/robots.txt":
            return httpx.Response(404)
        url = str(req.url)
        if url in sources:
            seen.add(sources[url])
            return httpx.Response(
                200, content=next((ROOT / sources[url]).glob("page.*")).read_bytes()
            )
        assert url in docs
        if url.endswith(".md"):
            body = "# Terms of Services\n\n" + "Independent exercise clause 18%. " * 40
            return httpx.Response(200, content=body.encode())
        return httpx.Response(200, content=b"<main>Independent exercise terms 18%</main>")

    ledger = Ledger(tmp_path / "ledger", registry=REG)
    run = Collector(REG, ledger, client(fake), started_at=START).run(DOCS)
    assert seen == set(sources.values())
    assert len(run.documents) == len(DOCS)
    assert all(status.status in ("ok", "disabled") for status in run.source_status)
    assert not ledger.verify()


def test_code_commit(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    monkeypatch.setenv("GITHUB_SHA", "a" * 40)
    assert code_commit() == head
    ledger = Ledger(tmp_path / "ledger")
    collector = Collector(REG, ledger, client(lambda request: httpx.Response(404)))
    ledger.write_run(collector.bundle)
    assert ledger.manifest(collector.bundle.run_id).code_commit == head
    assert ledger.verify() == []
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    assert code_commit() == "a" * 40
    monkeypatch.delenv("GITHUB_SHA")
    assert code_commit() is None
    assert "Code commit not recorded" in caplog.text
