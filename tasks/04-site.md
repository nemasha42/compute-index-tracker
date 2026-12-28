# Task 04: static site and its data files

Needs tasks 01 and 02, and `health.py` from 03. Read `ARCHITECTURE.md` and the shared rules in
`tasks/01-store.md`. Task 05 adds the basis page; this task defines the data it reads.

## Files

`src/cit/sitebuild.py`, `site/static/{index,basis,futures,methodology,data}.html`,
`site/static/{style.css,common.js,align.js,chart.js,levels.js,futures.js,methodology.js,data.js}`,
`config/contracts.toml`, `.github/workflows/site.yml`, tests.

`python -m cit build-site --out _site` deletes and rebuilds `_site/` from the ledger and config, then copies
`site/static`. Same input gives the same bytes except `generated_at`. `_site/` is not committed. Plain ES
modules, no npm packages, no CDN, no cookies, no analytics. **Relative URLs only**: the site is served
under `/compute-index-tracker/`.

## Data files, `_site/data/`

Dates are `YYYY-MM-DD`. Prices are JSON numbers rounded to 6 places. No NaN; missing is null. Every file has
`"schema": 1`.

**meta.json**: generated_at, last_run_id, last_run_at, first_run_at, run_count, code_commit,
max_expected_gap_days (5).

**indices.json**: `indices`: list of id, name, publisher, gpu_family, unit, frequency, max_age_days,
input_type, region, commitment_key, homepage_url, summary, collected (bool), not_collected_reason, latest
(`{value_text, value, as_of, observed_at, source_url}` or null), stale_since, never_collected,
publisher_stale. Includes indices that are not collected.

**index_series.json**: `series`: map index_id -> list of `{"d", "v"}` sorted by d, from
`series.index_series`; a restated point also has `"first": <first observed value>` and `"restated": true`.

**prices/<gpu key>.json**, one per family and per model id that has data, listed in **prices/index.json**
(`files`: gpu key, path, name, cells, first and last date):

```json
{"schema": 1, "gpu": "h100", "run_dates": ["2027-01-04", "2027-01-07"],
 "cells": [{"type": "neocloud", "region": "us", "term": "on_demand", "providers": ["a", "b", "c"],
            "points": [{"d": "2027-01-04", "v": 3.0, "n": 3, "chg": null},
                       {"d": "2027-01-07", "v": 2.6, "n": 2, "chg": 0.05}]}],
 "providers": [{"id": "a", "name": "A", "type": "neocloud", "region": "us", "term": "on_demand",
                "points": [{"d": "2027-01-04", "v": 2.1}]}]}
```

`type` and `region` include `any`. `chg` is the matched change from `series.cell_series`; the browser must
never recompute it from `v`.

**futures.json**: `contracts` from `contracts.toml`: id, venue, name, code, index_id (or null) and
index_name, instrument (`future`/`perpetual`/`binary`/`swap`), status (`announced`/`filed`/`approved`/
`trading`/`closed`/`unknown`), status_note, status_date, contract_size, quote_unit, settlement_rule,
settlement_kind (`month_average`/`expiry_date`/`funding`/`binary`/`unknown`), listed_months, first_trade_date,
volume_note, open_interest_note,
sources (list of `{url, checked_on}`, at least one). All text in our own words. Fill from
`research/contracts.md` and `.json`; what research does not establish is null and shows as "not published".

**methodology.json**: `documents`: doc_id, index_id, kind, url, archive_url, last_checked, last_changed,
status (`unchanged`/`changed`/`unavailable`/`failed`), raw_sha256, needs_capture; `changes`: newest first,
from `document_changes.jsonl`: date, doc_id, change_type, summary, sections.

**health.json**: `sources`: id, name, kind, status, last_attempt, last_success, stale_since,
never_collected, message, terms_status, terms_checked_on, terms_changed_since_review; `excluded_rows`:
counts by reason (non-USD, unknown term); `documents_needing_capture`.

**regression.json**: from task 02.

**downloads/**: `index_values.csv`, `prices.csv`, `document_changes.csv`, `source_status.csv`,
`corrections.csv`: raw rows of all runs, all fields, plus `corrected` and `voided` columns; originals are
never hidden. Python `csv`, UTF-8. A cell from outside that starts with `=`, `+`, `-`, `@`, tab or carriage
return is prefixed with `'` so that spreadsheets do not run it; say so on the data page. Numeric
columns are exempt.

## Pages

Every page: same header with five links, the time of the last collection, and a banner, computed in the
browser, if now - last_run_at exceeds max_expected_gap_days: "Collection has not run since {date}. Everything
below may be out of date." Footer: "Prices and index values are shown as published on the dates given. Not
investment advice." with a link to the repository.

1. **index.html, Index levels**
   - Table of all indices: name, GPU, latest value as shown, its date, change over 30 days, status. Status
     is "current", "stale since {date}", "publisher has not updated since {date}", or "not collected:
     {reason}".
   - Chart: levels over time, choose up to 6; range 3 months, 1 year, all.
   - Chart: spread between two chosen indices, first minus second, in USD per GPU-hour; both values must
     come from `alignSeries` below. Refuse with a sentence if units differ. Note if GPU models differ.
   - Chart: one index against provider prices for a chosen region and term: providers as thin lines, the
     cell median as a thick line, the index in a contrasting color.
2. **basis.html**: task 05.
3. **futures.html**: futures first, then perpetuals, swaps and binary contracts in separate tables, because
   only the first group works as an ordinary hedge. A claim known only from press is marked so. Each index
   name links to its methodology; "checked on" date per row.
4. **methodology.html**: per index: our summary, link to the original, last checked, last changed, change
   history, and the regression sentence and weights.
5. **data.html**: downloads with row counts, field descriptions, source status table, excluded rows, how
   collection works, and what is not collected and why.

Plain language, no marketing. Define "basis", "index points" and "matched change" where first used.

Empty states are the normal state at launch and must look intended: 0 points: "No data yet." 1 point: a dot
with its value and "One observation so far; a line appears after the next collection."

### align.js

`alignSeries(dates, points, maxAgeDays)` -> list the length of `dates`: for each D the last point with
d <= D and D - d <= maxAgeDays as `{asOf, v}`, else null. Day arithmetic in UTC. `twiceWeeklyDates(from, to)`
-> every Monday and Thursday. Spread charts use the union of both series' dates and drop dates where either
side is null.

Case: points 2027-01-03: 2.00 and 2027-01-06: 2.10, maxAge 3. 2027-01-04 -> 2.00; 01-07 -> 2.10;
01-11 -> null (age 5); 01-02 -> null.

### chart.js

`lineChart(element, {series, yLabel, dates})` drawing SVG: axis with 4 to 6 round ticks, y range fitted to
data with 5% margin (say "axis does not start at zero" when so), gaps where data is missing (never join
across a gap over 14 days), hover and keyboard focus showing date and values, a legend in text, and a "show as
table" switch. Colors: #0072B2 #D55E00 #009E73 #CC79A7 #E69F00 #56B4E9; also vary dash pattern so color
is not the only cue. Works at 360 px width and in dark mode.

**Safety:** all text from data files goes in through `textContent` or `createElementNS`, never `innerHTML`.
Provider pages are outside our control. Links only if they start with `https://` or `http://`.

## Workflow `site.yml`

Triggers: `workflow_call`, `workflow_dispatch`, push to main touching `site/`, `src/`, `config/`. Checkout
`ref: main` (not the triggering commit, which predates the new data). Build with `.[analysis]`:
`cit build-site --out _site`, then `cit regress --no-report --json _site/data/regression.json`. Upload with
`actions/upload-pages-artifact`, deploy with `actions/deploy-pages`; permissions `pages: write`, `id-token:
write`, `contents: read`; concurrency group `pages`. The calling job in `collect.yml` must grant the same
permissions. Pages must be set to "GitHub Actions" once in the repository settings.

After deploying: `python -m cit check-site --url <page url> --expect-run <last run id>`: all five pages return
200; meta.json, indices.json and index_series.json parse; last_run_id matches. Retry for up to 3 minutes.

## Tests required

pytest: build from a small ledger with two runs, one restatement, one failed source, one uncollected index,
one correction, and compare each JSON file with expected values, including the `chg` of 0.05 above; build
from an empty ledger; two builds identical apart from generated_at; CSV prefixing; every local link and
script in the HTML exists; no absolute-path URLs; no `innerHTML` in `site/static`.
node --test: `alignSeries` case, `twiceWeeklyDates`, tick selection, gap splitting, banner at 4, 5 and 6 days.

Done when those pass and all five pages have been opened in a browser with an empty ledger, a one-run ledger
and a synthetic 60-run ledger, with no console errors.

## Addition (from the Phase 1-2 review and first workflow run)

- Never render a link to silicondata.com, wherever the URL comes from (show the text without a link). Test it.
- The data page and each chart show the attribution each source's licence requires (see config/sources.toml):
  CC BY sources with a link and licence name; BenchLM as CC BY-NC 4.0, non-commercial; MPW with a link.
- `collect.yml` calls `site.yml`, which does not exist yet, so GitHub rejects the whole workflow. Creating
  `site.yml` fixes it. Add a test that every local `uses: ./...` in `.github/workflows` points to a file
  that exists.
