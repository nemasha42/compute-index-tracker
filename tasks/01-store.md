# Task 01: records, ledger, append-only check, series

Read `ARCHITECTURE.md` first. This task creates the package. Tasks 02 to 05 depend on it.

## Rules for every task in this project

- Python 3.12, `src/cit/`, type hints on every function signature, `from __future__ import annotations`.
- No TODO, stub, `pass` body, dummy value or `example.com`. Use `.test` host names in tests.
- No bare `except:`. `except Exception` only at the one source boundary in task 03, and it logs.
- `is not None` for optional numbers. Guard `int`/`float`/`Decimal` conversion of outside input.
- Money is `decimal.Decimal` in Python and a decimal **string** in the ledger. Floats only in statistics
  and in site files.
- All times are timezone-aware UTC, written `2027-01-04T15:17:02Z`. Reject naive datetimes.
- `logging`, not `print`, except command output.
- Tests need no network. Do not commit or push. Do not edit `research/`.

## Files

`pyproject.toml`, `.gitattributes`, `src/cit/{__init__,__main__,models,store,history,registry,series}.py`,
`config/{indices,sources,providers,gpu_models}.toml`, `.github/workflows/ci.yml`, tests.

`pyproject.toml`: runtime dependencies `httpx`, `beautifulsoup4`, `protego`, `pypdf` (pin `==`, because its
text output affects hashes); extra `analysis`: `numpy`, `scipy`; extra `dev`: `pytest`, `ruff`, `mypy`.
`.gitattributes`: `data/ledger/** -text`. Add to `.gitignore`: `data/.staging/`, `_site/`.

## Records (`models.py`)

Frozen dataclasses with `to_json() -> dict` and `from_json(dict)`. `from_json` rejects unknown and missing
keys and bad enum values with `SchemaError` naming the field. Every record has `record_id` and `run_id`.
`record_id` is `<prefix>-<run_id>-<5-digit row number>`, assigned by the store, never by callers.
`run_id` is the UTC start time `YYYYMMDDTHHMMSSZ`.

**IndexValue** (`iv`), `index_values.jsonl`

| Field | Type | Notes |
|---|---|---|
| source_id, index_id | str | must exist in the registry |
| value_text | str | exactly the characters shown, e.g. `"$2.35"`. Never cleaned |
| value | decimal str | parsed from value_text |
| unit | `usd_per_gpu_hour` / `index_points` / `other` | |
| unit_text | str or null | as shown |
| as_of | date str | the date the publisher gives the value |
| as_of_text | str or null | as shown |
| as_of_basis | `shown` / `retrieval_date` | second when the page shows no date; then as_of = UTC retrieval date |
| point_kind | `latest` / `history` | history = older point on the publisher's chart or table |
| observed_at, source_url, response_sha256, parser_version | str | |

**Price** (`pr`), `prices.jsonl`

| Field | Type | Notes |
|---|---|---|
| source_id, provider_id | str | |
| provider_type | `hyperscaler` / `neocloud` / `marketplace` / `other` | copied from registry at run time |
| gpu_model, gpu_model_text | str | canonical id from `gpu_models.toml`; text as shown |
| gpu_count | int >= 1 | GPUs covered by the shown price |
| point_kind, price_date | `latest` / `history`, date | latest: price_date = UTC run date. History: a date-stamped price from a provider's own archive |
| statistic | `posted` / `min` / `max` / `median` / `mean` | `posted` = one actual price. Others only when the site itself publishes an aggregate |
| region, region_text | enum, str or null | `us eu uk ca apac me latam africa global unknown`; `global` only if the page says the price holds everywhere; if no region is stated use `unknown`, since many neoclouds run in one region only |
| commitment | `on_demand` / `spot` / `reserved` / `unknown` | |
| term_months | int or null | required when reserved, otherwise null |
| commitment_text | str or null | |
| price_text | str | exactly as shown |
| price, currency | decimal str, ISO code | |
| price_unit | `gpu_` or `instance_` + `minute` / `hour` / `month` / `term` | `term` = total for the whole commitment (Azure reservations) |
| usd_per_gpu_hour | decimal str or null | null if currency is not USD |
| normalisation | str | the arithmetic in words, e.g. `98.32 / 8 GPUs` |
| offer_gpus | int or null | marketplaces: GPUs in this offer |
| available | bool or null | |
| observed_at, source_url, response_sha256, parser_version | str | |

`usd_per_gpu_hour` = price, divided by gpu_count for instance units; times 60 for minute, divided by 730 for
month, divided by 730 x term_months for term; rounded to 6 places half-even. One function:
`usd_per_gpu_hour(price, currency, unit, gpu_count, term_months)`. 98.32 instance_hour, 8 GPUs -> 12.290000.
1460 gpu_month -> 2.000000. 140160 instance_term, 8 GPUs, 12 months -> 2.000000. 0.05 gpu_minute ->
3.000000. EUR -> None.

**Document** (`do`), `documents.jsonl`: doc_id, doc_kind (`methodology`/`terms`/`contract_spec`), url,
retrieved_at, http_status, content_type, byte_length, raw_sha256, text_sha256, extractor_version (last five
null when http_status is 404 or 410), `same_as` (record_id of the last full snapshot, or null), `sections`
(list, or null when `same_as` is set). Section: heading (max 80 characters), text_sha256, char_count,
numbers (list of str), terms (map word -> count, non-zero only). **No other document text may be stored**;
`from_json` rejects a heading over 80 characters.

**DocumentChange** (`dc`), `document_changes.jsonl`: doc_id, change_type (`first_seen`/`changed`/
`unavailable`/`available_again`/`rebaselined`), previous_record_id or null, new_record_id, sections (list of
op, heading, old_sha256, new_sha256, old_chars, new_chars, numbers_removed, numbers_added, terms_delta),
summary (our sentence). Task 03 produces these.

**SourceStatus** (`ss`), `source_status.jsonl`: source_id (or `doc:<doc_id>`), status (`ok`/`partial`/
`failed`/`skipped_terms`/`skipped_robots`/`disabled`), error_class or null, message (max 300) or null,
http_status or null, rows int, notes (list of str), started_at, finished_at.

**Correction** (`co`), `corrections.jsonl`: target_record_id, action (`void`/`replace`), replacement (map or
null), reason (non-empty), created_at. Only IndexValue and Price rows can be corrected. Replaceable:
IndexValue `value, unit, as_of`; Price `gpu_model, gpu_count, region, commitment, term_months, price,
currency, price_unit, usd_per_gpu_hour`. The `*_text` fields can never be replaced.

## Ledger (`store.py`)

```python
class Ledger:
    def __init__(self, root: Path) -> None                       # normally data/ledger
    def run_ids(self) -> list[str]                                # sorted
    def write_run(self, bundle: RunBundle) -> Path
    def read(self, record_type: type[R], *, corrected: bool = True) -> Iterator[R]   # run order
    def verify(self) -> list[Violation]                           # empty = good
```

`RunBundle`: run_id, run_kind (`scheduled`/`manual`/`correction`), started_at, finished_at, code_commit
(str or null) and one list per record type.

`write_run`:
1. Refuse (`AppendOnlyError`) if the run directory exists or run_id is not greater than the last one.
2. Assign record ids. Validate every record by a `from_json(to_json())` round trip.
3. Write all six `.jsonl` files (also when empty) into `<root>/../.staging/<run_id>/`. One JSON object per
   line: `sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False`, UTF-8, LF.
4. Write `manifest.json` last: schema_version 1, run_id, run_kind, times, code_commit, prev_run_id,
   prev_manifest_sha256 (hash of the previous manifest file's bytes; null for the first run), files (name,
   sha256, rows).
5. `os.rename` staging to final (same filesystem, so atomic). On any error delete staging and re-raise.

There is no update or delete method. `Ledger` never opens a file under `root` for writing.

`read` with `corrected=True` drops voided rows and applies replacements; the latest correction per target wins.

`verify` reports: missing manifest or file, hash or row-count mismatch, unlisted file, broken chain, schema
error, duplicate record_id, run_id not matching its directory or year, correction whose target is missing,
not correctable or not from an earlier run.

`python -m cit correct --target ID --action void|replace [--set field=value ...] --reason "..."` writes a
run of kind `correction`.

## Git check (`history.py`)

`check_history(repo: Path, ledger_path: str, before: str | None) -> list[Violation]`, using `subprocess`
with argument lists:

1. Fail if `git rev-parse --is-shallow-repository` is `true` (a shallow clone would hide violations).
2. `git log --diff-merges=separate --no-renames --diff-filter=MDT --name-status --format=%H -- data/ledger` must print no
   paths. Keep `--diff-merges=separate`: without it, edits made inside merge commits are
   missed, and plain `-m` follows the `log.diffMerges` setting.
3. `git diff --no-renames --diff-filter=MDT --name-status HEAD -- data/ledger` must be empty.
4. If `before` is given and is not all zeros, `git merge-base --is-ancestor <before> HEAD` must succeed. If
   the commit is unknown locally, that is also a violation (history was rewritten).

Exit status 1 with a readable list on violation. `python -m cit check-history --before <sha>`.

`ci.yml`, on push and pull_request: checkout with `fetch-depth: 0`, Python 3.12, install `.[analysis,dev]`,
ruff, mypy, pytest, `node --test tests/js` when that directory exists, `cit verify`, then `cit check-history`
(`--before ${{ github.event.before }}` on push only). Permissions `contents: read`. Pin actions to commit SHAs.
Pass event values through `env:`, not inline in the shell command.

## Registry (`registry.py`, `tomllib`)

Frozen dataclasses; `load_registry(config_dir) -> Registry` raises `ConfigError` listing **all** problems.

- `indices.toml` `[[index]]`: id, name, publisher, gpu_family, unit, frequency (`daily`/`weekly`/`monthly`),
  max_age_days (default daily 3, weekly 8, monthly 35), fit_region (default `any`; used in task 02),
  input_type (`transactions`/`list_prices`/`mixed`/
  `undisclosed`), region (enum or `any`), commitment_key (default `on_demand`), homepage_url, source_id
  (absent if not collected), not_collected_reason (required if source_id absent), summary (our own words).
- `sources.toml` `[[source]]`: id, kind (`index`/`price`), urls, provider_id (price only), terms_url,
  terms_status (`permits`/`silent`/`prohibits`/`unreviewed`), terms_checked_on, terms_note, enabled,
  needs_browser, min_rows (>= 1).
- `providers.toml` `[[provider]]`: id, name, type, homepage_url.
- `gpu_models.toml` `[[gpu]]`: id (`h100-sxm`), family (`h100`), name, vram_gb, aliases. Include for each
  family an `<family>-unspecified` id for pages that do not state the variant.

Check references between files, unique ids, and `terms_checked_on` present unless unreviewed. Seed
`gpu_models.toml` with A100, H100, H200, B200, B300, GB200, GB300, L40S, RTX PRO 6000, MI300X, MI325X,
MI355X. The other three start with a comment
header and no entries, which must load as empty; task 03 fills them from research.

## Series (`series.py`)

`commitment_key`: `on_demand`, `spot`, `reserved_<n>m`. Rows with commitment `unknown` or null
usd_per_gpu_hour are left out and counted in `excluded_rows`. So are `min`, `max` and `mean` statistics: only
`posted` and `median` enter series.

Series are keyed by price_date. If several runs share a date, use the last one that has data for the source.
A `latest` row beats a `history` row for the same provider and date.

- `index_series(rows) -> dict[index_id, list[IndexPoint]]`: one point per as_of: value most recently
  observed, first value observed, `restated` (true if values differ and as_of_basis is `shown`).
- `provider_series(...)`: per (provider, gpu key, region key, commitment_key) and date, the median of
  matching rows. A gpu key is a model id or a family. A region key is a region or `any`. `global` rows
  count for every region key; `unknown` rows only for `any`.
- `cell_series(...)`: key (gpu key, provider type or `any`, region key, commitment_key). Per date:
  `level` = median across providers; `providers` = count; `chg` = median over matched providers now minus
  median over the same providers at the cell's previous date. `chg` is null if the cell has no previous
  date, no provider is matched, or the gap is over 5 days. A price change that happens while one provider is
  missing is therefore not counted; that is preferred to inventing one.

Median of an even count is the mean of the middle two.

Hand-worked case (must be a test), cell h100 / neocloud / us / on_demand:

| Provider | Run 1, 2027-01-04 | Run 2, 2027-01-07 |
|---|---|---|
| A | 2.00 and 2.20 (two rows) -> 2.10 | 2.20 |
| B | 3.00 | 3.00 |
| C | 4.00 | missing |

Run 1 level = median(2.10, 3.00, 4.00) = 3.00. Run 2 level = median(2.20, 3.00) = 2.60. Matched providers A
and B: 2.60 - median(2.10, 3.00) = 2.60 - 2.55 = **+0.05**. The unmatched difference would be -0.40.

## Tests required

- Round trip and rejection for each record type; `value_text` with odd characters survives unchanged.
- Writing the same run_id twice raises and leaves the first run's bytes unchanged; an older run_id raises.
- An error during writing leaves no run directory and no staging directory.
- `verify` detects each listed violation (one test per kind, by tampering with a copy).
- `check_history` on temporary git repositories: clean linear history; clean merge of two branches that
  each add runs; modified file; deleted file; modified then restored; renamed run; edit inside a merge
  commit; shallow clone; rewritten history with `before`. Only the first two pass.
- Corrections: void, replace, last one wins, raw read unaffected, `*_text` replacement refused.
- The hand-worked series case, a 7-day gap giving null `chg`, region `global` and `unknown` handling.

Done when: `ruff check`, `mypy --strict src`, `pytest` pass, and `cit verify` passes on an empty ledger.

## Changes from the review (2026-12-28)

These override the text above where they differ. See "From rows to series" in `ARCHITECTURE.md`.

- `Price` has a required `service_type`: `vm`, `serverless_gpu`, `marketplace_offer` or `other`. Only `vm`
  and `marketplace_offer` enter series.
- Series keep one price per offer and date: `latest` beats `history`, then the newest run wins; disagreements
  are recorded as revisions. Matched changes compare offers within each provider.
- `write_run` holds a file lock and checks the latest run against its manifest. Index units, corrected
  references and document record references are validated when written and by `verify`.
