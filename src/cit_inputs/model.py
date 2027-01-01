"""Row schema, GPU naming, per-day aggregation and the append-only price table."""

from __future__ import annotations

import csv
import re
import statistics
from collections.abc import Iterable
from dataclasses import astuple, dataclass, fields
from pathlib import Path


@dataclass(frozen=True)
class Row:
    observed_date: str
    provider: str
    gpu_model: str
    gpu_count: str
    region: str
    term: str
    usd_per_gpu_hour: float
    available: str
    source: str
    retrieved_utc: str

    def key(self) -> tuple[str, ...]:
        return (self.observed_date, self.provider, self.gpu_model, self.gpu_count,
                self.region, self.term, self.source)


HEADER: list[str] = [f.name for f in fields(Row)]

_FAMILY = re.compile(r"(?<![A-Z0-9])(H100|H200|B200|B300|A100)(?![0-9])")
_EXCLUDED = re.compile(r"MIG|GB200|GB300|GH200|A1000|A10G")


def gpu_model(name: str, memory_gb: float | None = None) -> str | None:
    """Canonical name such as H100, H100-SXM, A100-80GB-PCIE; None if out of scope."""
    text = name.upper().replace("_", " ").replace("-", " ")
    if _EXCLUDED.search(text):
        return None
    found = _FAMILY.search(text)
    if found is None:
        # names such as A100SXM4 80GB or H100SXM have no separator
        found = re.search(r"(?<![A-Z0-9])(H100|H200|B200|B300|A100)(?=SXM|PCIE|NVL)", text)
    if found is None:
        return None
    family = found.group(1)
    parts = [family]
    if family == "A100":
        explicit = re.search(r"(40|80) ?G(B|I)?(?![0-9])", text)
        if explicit:
            parts.append(f"{explicit.group(1)}GB")
        elif memory_gb is not None and 36 <= memory_gb <= 44:
            parts.append("40GB")
        elif memory_gb is not None and 70 <= memory_gb <= 85:
            parts.append("80GB")
    for form, label in (("SXM", "SXM"), ("PCIE", "PCIE"), ("NVL", "NVL")):
        if form in text:
            parts.append(label)
            break
    return "-".join(parts)


def number(value: object) -> float | None:
    """Positive float from external input ('$1,234.50' allowed), otherwise None."""
    if value is None or isinstance(value, bool):
        return None
    try:
        result = float(str(value).replace("$", "").replace(",", "").strip())
    except ValueError:
        return None
    return result if 0 < result < 1e9 else None


def count_text(value: object) -> str:
    result = number(value)
    if result is None or result != int(result):
        return ""
    return str(int(result))


def aggregate(rows: Iterable[Row], how: str) -> list[Row]:
    """Collapse rows sharing a key: how='min' (list prices) or 'median' (offers).

    A group is judged on its priced, in-stock rows where any exist. `available` is kept
    when it is 'true' for any row; numeric counts are summed.
    """
    if how not in ("min", "median"):
        raise ValueError(f"unknown aggregation {how!r}")
    groups: dict[tuple[str, ...], list[Row]] = {}
    for row in rows:
        groups.setdefault(row.key(), []).append(row)
    out: list[Row] = []
    for group in groups.values():
        in_stock = [r for r in group if r.available not in ("false", "0")]
        used = in_stock or group
        prices = [r.usd_per_gpu_hour for r in used]
        price = min(prices) if how == "min" else statistics.median(prices)
        flags = [r.available for r in group]
        if all(f.isdigit() for f in flags):
            available = str(sum(int(f) for f in flags))
        elif "true" in flags:
            available = "true"
        elif "false" in flags:
            available = "false"
        else:
            available = next((f for f in flags if f), "")
        first = used[0]
        out.append(Row(first.observed_date, first.provider, first.gpu_model, first.gpu_count,
                       first.region, first.term, round(price, 6), available, first.source,
                       max(r.retrieved_utc for r in group)))
    return out


def append_rows(path: Path, rows: Iterable[Row]) -> int:
    """Append rows whose key is not yet in the table. Existing lines are never rewritten."""
    seen: set[tuple[str, ...]] = set()
    exists = path.exists() and path.stat().st_size > 0
    if exists:
        with path.open(newline="") as handle:
            for rec in csv.DictReader(handle):
                seen.add((rec["observed_date"], rec["provider"], rec["gpu_model"],
                          rec["gpu_count"], rec["region"], rec["term"], rec["source"]))
    path.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with path.open("a", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        if not exists:
            writer.writerow(HEADER)
        for row in sorted(rows, key=lambda r: r.key()):
            if row.key() in seen:
                continue
            seen.add(row.key())
            writer.writerow(astuple(row))
            written += 1
    return written


_ALIASES = {
    "amazon web services": "aws", "amazon": "aws", "microsoft azure": "azure",
    "google cloud": "gcp", "google": "gcp", "google cloud platform": "gcp",
    "lambda labs": "lambda", "lambdalabs": "lambda", "lambda cloud": "lambda",
    "datacrunch": "verda", "verda (formerly datacrunch)": "verda", "vast": "vast.ai",
    "vastai": "vast.ai", "runpod.io": "runpod", "together ai": "together",
    "togetherai": "together", "oracle cloud": "oracle", "oci": "oracle",
    "fluid stack": "fluidstack", "jarvis labs": "jarvislabs", "akash network": "akash",
    "clore.ai": "clore", "do": "digitalocean", "digitalocean gpu droplets": "digitalocean",
    "massed compute": "massedcompute", "oblivus cloud": "oblivus",
    "ionet": "io.net", "latitude": "latitude.sh", "thunder": "thunder compute",
    "thundercompute": "thunder compute", "ovh": "ovhcloud",
}


def provider_name(raw: str) -> str:
    text = " ".join(raw.strip().lower().split())
    return _ALIASES.get(text, text)


_TERMS = {
    "on-demand": "on_demand", "on demand": "on_demand", "ondemand": "on_demand",
    "on_demand": "on_demand", "secure": "on_demand", "spot/interruptible": "spot",
    "interruptible": "spot", "preemptible": "spot", "spot": "spot",
}


def split_tier(provider: str, term: str) -> tuple[str, str]:
    """'runpod community' is the provider runpod selling a community tier."""
    name = provider_name(provider)
    for tier, suffix in ((" community", "_community"), (" secure", "")):
        if name.endswith(tier):
            return provider_name(name.removesuffix(tier)), term + suffix
    return name, term


def term_name(raw: str) -> str:
    text = raw.strip().lower()
    return _TERMS.get(text, re.sub(r"[^a-z0-9]+", "_", text).strip("_"))
