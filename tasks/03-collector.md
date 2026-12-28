# Task 03: collector

Needs task 01. Read `ARCHITECTURE.md` and the shared rules at the top of `tasks/01-store.md`.

Part A (framework, one implementer) comes first. Part B is one small task per source. Part C is the workflow.

## Part A: framework

### `http.py`

```python
@dataclass(frozen=True)
class Page:
    url: str; final_url: str; status: int; content_type: str
    body: bytes; sha256: str; retrieved_at: datetime

class PoliteClient:
    def get(self, url: str, *, params: Mapping[str, str] | None = None) -> Page
```

- `httpx.Client`, GET only, no cookies kept between sources, no login, no API keys. Timeout 30 s. Largest
  body 20 MB (stop reading beyond it, raise `ResponseTooLarge`).
- User-Agent: environment variable `COLLECTOR_USER_AGENT`, default `price-index-collector/1.0`. Never
  imitate a browser. Never add a person's name, email or repository link by default.
- **robots.txt** through `protego`, fetched once per scheme+host per run and checked before every request.
  Status 200: parse. 404, 410 and other 4xx: allowed. 401, 403, 5xx, timeout: disallowed. Disallowed raises
  `RobotsDisallowed`. Match using the product token `price-index-collector` (the part before `/`).
- Follow redirects by hand, at most 5, checking robots for each new address. Refuse a redirect to a
  non-http(s) scheme.
- Wait at least 2 s between requests to one host, or `Crawl-delay` if longer; above 60 s raise
  `CrawlDelayTooLong`.
- Retry 429, 500, 502, 503, 529, timeouts and connection errors: at most 3 attempts, waiting 1 s then 2 s,
  or `Retry-After` if longer; if that exceeds 60 s give up. Never retry 401, 403, 404, 422.
- Final non-200 raises `HttpError(status)`.
- `get_filtered_lines(url, keep: Callable[[bytes], bool], max_bytes) -> Page` for very large files (the AWS
  us-east-1 price file is about 300 MB): read as a stream, keep only matching lines in `body`, hash the
  whole stream, never hold it in memory.
- Each source gets `budget_seconds` from its config (default 180, at most 600), checked before each request
  and during streaming; beyond it raise `SourceDeadlineExceeded`. Add this field to `sources.toml`.
- Clock and sleep are injected so tests do not wait. Tests use `httpx.MockTransport`.

### `normalise.py`

- `parse_money(text) -> Money(amount: Decimal, currency: str)`. Accept `$2.49`, `$1,234.50`, `USD 2.49`,
  `2.49 USD`, `€2.10`, `2,49 €`, `£1.99`, `$2`. A comma followed by exactly two digits at the end, with no
  period in the text, is a decimal comma; other commas are thousands separators. Anything else, including a
  range (`$2-$3`), "from", "contact us" or two amounts, raises `ParseError`.
- `gpu_model(text, registry) -> str` through aliases (case, space and hyphen insensitive, longest alias
  wins), raising `UnknownGpu`. An unstated variant gives `<family>-unspecified`; never guess SXM or PCIe.
- `region(text) -> str`: a table of common names and cloud region codes; unknown text gives `unknown`.
- `commitment(text) -> tuple[str, int | None]`: "1 year", "12 months", "3-yr reserved" and so on.

### Source modules

`src/cit/sources/<source_id>.py`, registered by module name equal to the id in `sources.toml` (hyphens
become underscores). Each has:

```python
PARSER_VERSION = "1"        # raise by one on every change that can alter output
def fetch(client: PoliteClient, cfg: SourceConfig) -> list[Page]: ...
def parse(pages: Sequence[Page], cfg: SourceConfig, reg: Registry) -> ParseResult: ...
```

`parse` is a pure function: no network, clock or file access. `ParseResult` has `rows` (parsed index values
or prices without ids, run fields or observed_at, which the collector adds from the page), `skipped`
(reasons for rows it should have read but could not) and `ignored` (count of rows outside our scope, such as
GPUs not in `gpu_models.toml` or prices with partial upfront payment). Ignored rows are not a failure. A
helper `fetch_all` gets `cfg.urls` in order; write a custom `fetch`
only for paging.

Allowed: HTML, JSON embedded in it, and a JSON address the public page itself loads without a key, if robots
and terms allow it. Pages that need a browser to render: set `needs_browser = true`, `enabled = false`.

### `documents.py`

`documents.toml` `[[document]]`: id, kind, index_id or source_id, url, format (`html`/`pdf`), selector (CSS,
default `main`, falling back to `body`), terms_status, terms_checked_on, archive_url (optional).

Every enabled document is fetched every run, under the same terms and robots rules, with status id
`doc:<id>`.

1. Text. HTML: drop script, style, nav, footer, noscript; sections start at h1 to h4; text before the first
   heading is section "(start)". PDF: `pypdf`; a line matching `^\d+(\.\d+)*\.?\s+[A-Z].{0,78}$` starts a
   section; if fewer than 2 are found, one section per page, "Page n".
2. Normalise: Unicode NFKC, remove zero-width characters, collapse whitespace to one space, strip.
3. Hash section text. text_sha256 = hash of all `heading + "\n" + text` joined by `"\n\n"`. Headings cut to
   80 characters.
4. Numbers: distinct matches of `\$?\d[\d,]*(?:\.\d+)?%?` in order of appearance, at most 100.
5. Terms: case-insensitive whole-word counts of a constant list: median, mean, average, weighted, weight,
   volume, trimmed, outlier, percentile, exclude, transaction, list price, quote, survey, on-demand, spot,
   reserved, region, provider, H100, H200, B200, restate, revision, settlement, discretion, prohibited,
   scrape, automated, redistribute.
6. `EXTRACTOR_VERSION` = own number + pypdf version. Raise it when steps 1 to 5 change.

Zero text extracted from a 200 response is a failure, not an empty document.

Comparison with the last snapshot of that document that has a text hash:

| Situation | Log |
|---|---|
| none exists | `first_seen` |
| different extractor_version, same raw_sha256 | `rebaselined`, "our reader changed, document identical" |
| different extractor_version, different raw_sha256 | `rebaselined`, "our reader changed; cannot tell if the document changed" |
| same text_sha256 | nothing; snapshot has `same_as` set, `sections` null. A different raw hash alone is not a change |
| different text_sha256 | `changed` |
| 404 or 410 and previous attempt was available | `unavailable`; a snapshot row with null hashes |
| 200 after unavailable | `available_again`, plus `changed` if the text differs |

Other errors only give a failed status. Section comparison: match by casefolded heading plus its occurrence
number; different hash -> `changed`; an unmatched old and new section with equal text hash -> `renamed`;
the rest -> `added`/`removed`; matched sections whose relative order changed -> one `moved` entry. `summary`
is built from these fields, as in the example in ARCHITECTURE.md, and never quotes document text except
headings and numbers.

`python -m cit capture-documents [--id ID]` is for a person's machine only: it saves
`methodology/<index_id or doc_id>/<date>/original.<ext>` and refuses to run when `CI` is set. **Never
upload document text as a workflow artifact or cache: on a public repository others can read them.**

### `collect.py`

`python -m cit collect [--dry-run] [--only ID ...] [--run-kind scheduled|manual]`.

For each source in registry order:
1. `enabled = false` or needs_browser -> `disabled`. terms_status not `permits`/`silent` -> `skipped_terms`.
   No request of any kind is made for these, not even robots.txt.
2. fetch, parse. This is the only place with `except Exception`: log with traceback, status `failed`
   (`RobotsDisallowed` -> `skipped_robots`), message in our own words plus exception class, never page content.
3. Validate each row. Reject, and note, usd_per_gpu_hour outside 0.01 to 200, index value <= 0, or as_of in
   the future by more than one day.
4. Fewer accepted rows than `min_rows` -> `failed`, "page layout may have changed"; keep the accepted rows
   out of the ledger. Some rows skipped or rejected -> `partial`.
5. Change of more than 60% against the previous value for the same series: **keep the row** and add a note.
   The ledger records what was shown.
6. Index rows: always store `latest`. Store a `history` point only if no stored row for the same index_id
   and as_of has the same value_text. This keeps files small and still catches restatements.
7. More than 2,000 price rows: keep the first 2,000, status `partial`, note the total. Never cut silently.

Then documents, then `write_run`. Always write the run, even if everything failed. Exit 0 whenever the run
was written; non-zero only for config, ledger or verify errors. `--dry-run` uses a temporary ledger seeded
with no history, writes nothing in the repository and prints the table. Print a plain table (source, status,
rows, message) and, when `GITHUB_STEP_SUMMARY` is set, write it there with a list of documents needing
capture and terms pages changed since review.

### Staleness (`health.py`, used by the site)

Per source: `last_attempt`, `last_success` (latest `ok` or `partial`), `status`, `stale_since` =
last_success if the latest attempt is not ok/partial, else null; `never_collected` = true if there was no
success. Per index also `publisher_stale` = latest attempt succeeded but run date - latest as_of >
max_age_days. A source `disabled` or `skipped_terms` is "not collected", not stale.

## Part B: one task per source

Inputs: `research/indices.md` and `research/price_sources.md` / `.json`. First fill `indices.toml`,
`sources.toml`, `providers.toml`, `documents.toml` from them. Uncollected indices still get an entry with
`not_collected_reason`, so the site lists them. Every terms_status needs a basis in `terms_note` and a date.
The research file uses three verdicts; "unclear" covers different situations, so map by its stated reason:

| Research says | terms_status | Price sources as of 2026-12-28 |
|---|---|---|
| allowed | `permits` | azure, aws |
| unclear, no automated-access clause found | `silent` | ovh, clore, coreweave, nebius, together, hyperstack, digitalocean, paperspace, civo, cirrascale, modal, hotaisle, salad, primeintellect |
| unclear, bars only disruptive crawling or crawling against robots.txt | `silent` | lambda, crusoe, gcp |
| unclear, terms could not be read or do not exist | `unreviewed` | scaleway, linode, vultr, latitude, jarvis, akash, sesterce |
| unclear, but a clause bars automated means or restricts copying | `prohibits` | oracle, verda |
| unclear, no licence stated for a data set | `unreviewed` | gpuhunt, skypilot |
| prohibited | `prohibits` | all listed there |

The research was a keyword search of the terms, not a legal review; repeat that in `terms_note`. The last
four groups go in NEEDS_HUMAN.md. Never take a provider's prices from an aggregator if its own terms prohibit it.

Order: azure, aws, then the neocloud pages with the most GPU models, then the rest. Notes that affect parsing:
- aws: regions us-east-1, us-west-2, eu-central-1 only (file size). On-demand and no-upfront reserved.
  Archived versions exist since 2015, but loading them is **not** part of this task: tens of gigabytes for a
  single provider. The `history` point kind leaves the option open.
- azure: reservation prices are totals for the term (`instance_term`); the GPU count per VM size comes from a
  table in the module, and an unknown size is `skipped`, never guessed.
- clore: per-offer rows. Store no host names or host ids.
- ovh: prices are in euro, so they are stored but do not enter series.

Brief for each source: "Write `src/cit/sources/<id>.py` and `tests/sources/test_<id>.py` for the page
described in <research section>. Follow Part A."

Fixture `tests/fixtures/synthetic/<id>/page.html` (or `.json`): a small hand-made fragment with the page's real tag
structure and field names and **invented** prices and names of plans; never a saved copy. Real copies for
development sit directly in `tests/fixtures/`, which git ignores. Tests must not depend on them.

Tests per source: every field of at least 3 expected rows; `value_text`/`price_text` identical to the
fixture characters; a fixture with the price element removed gives no rows, not a wrong row; one unreadable
row is in `skipped` while the others survive; a multi-GPU instance is divided correctly if the page has one.

## Part C: `.github/workflows/collect.yml`

- `schedule: cron "17 15 * * 1,4"` and `workflow_dispatch`. `concurrency: {group: ledger,
  cancel-in-progress: false}`. Job timeout 45 minutes.
- Job `collect`, permissions `contents: write`: checkout main with `fetch-depth: 0`; Python 3.12; install
  `.[analysis]`; `cit verify`; `cit check-history`; `cit collect --run-kind scheduled` (`manual` on
  dispatch); `cit regress --json "$RUNNER_TEMP/regression.json"`; `cit verify`; commit as
  `github-actions[bot]` with only `data/ledger` and `REPORT.md` staged; `cit check-history`; push. If the
  push is rejected, `git pull --rebase` and retry, at most 3 times. Never force-push.
- If `regress` fails, the ledger is still committed and pushed, and the job then ends as failed.
- Then call `site.yml` (task 04) with `workflow_call`, because a push by the built-in token starts no workflow.
- No secrets other than the built-in token. Pin actions to commit SHAs.

## Tests required for Part A

robots: disallow after a broader allow, wildcard rule, 403, 500, 404, redirect to a disallowed host.
Retries: 503 then 200; 404 not retried; long `Retry-After`. `parse_money` table including every rejected form.
Documents: each row of the comparison table; each section operation; the change log and snapshot contain no
12-word sequence from the fixture document. Collect: one source raising, one timing out, one under
`min_rows` and one good -> run written, exit 0, good rows present; all sources failing -> run written, exit
0; `skipped_terms` makes zero requests (assert on the transport); history deduplication; restatement stored
as a second row; staleness across ok, failed, failed, ok; dry run leaves the repository untouched.

Done when ruff, mypy --strict and pytest pass, and `cit collect --dry-run` completes on a real machine.
