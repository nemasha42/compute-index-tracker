# Architecture

Status: design, 2026-12-28. Uses `research/price_sources.md` and `research/contracts.md`. The research on
indices and their methodologies had not arrived, so nothing here depends on which indices can be collected.
Specs: `tasks/01-store.md` to `tasks/05-basis.md`.

## What the system does

Twice a week a GitHub Actions job reads public web pages, appends what it saw to a ledger in this
repository, rebuilds a static site from the ledger and publishes it. No language model runs in the job.

```
config/*.toml ──> collector ──> data/ledger/ (append-only) ──┬──> regression ──> REPORT.md section
   (what to       (robots,       index values                 │                     │
    read, and      terms gate,   list prices                  └──> site build <─────┘
    permission)    parsers)      document hashes + changes             │
                                 source status, corrections            v
                                                            GitHub Pages: static files,
                                                            basis calculator runs in browser
```

## Four rules everything follows

1. **The ledger is the only truth.** Site data, CSV downloads and the report are derived and can be
   deleted and rebuilt. Derived files are never read back as input.
2. **Nothing in the ledger changes.** A wrong row is fixed by adding a correction row that points to it.
3. **Default is do not collect.** A source runs only if someone has read its terms and recorded the result.
4. **A missing observation is missing.** It is never filled in with a zero change or an old price
   presented as new.

## Layout

```
pyproject.toml            package "cit" (src layout), Python 3.12
src/cit/
  models.py               record dataclasses and validation          (task 01)
  store.py                Ledger: write_run, read, verify            (task 01)
  history.py              append-only check against git history      (task 01)
  registry.py             loads and validates config/*.toml          (task 01)
  series.py               ledger rows -> time series                 (task 01)
  regression.py           fits and REPORT.md section                 (task 02)
  http.py  documents.py  collect.py  normalise.py  health.py         (task 03)
  sources/<source_id>.py  one module per source                      (task 03)
  sitebuild.py            ledger -> _site/                           (task 04)
  __main__.py             command line
config/                   indices, sources, providers, gpu_models, documents, contracts (.toml)
data/ledger/<year>/<run_id>/   the ledger
site/static/              hand-written HTML, CSS, JS                 (tasks 04, 05)
tests/                    pytest; tests/js for node --test; tests/fixtures/<source_id>/
.github/workflows/        ci.yml, collect.yml, site.yml
```

Commands: `python -m cit collect | verify | check-history | correct | regress | build-site |
capture-documents | check-site`.

Build order: 01, then 02 and 03 in parallel, then 04, then 05.

## The ledger

One directory per run, named by UTC start time, for example `data/ledger/2027/20270104T151702Z/`:

| File | Content |
|---|---|
| `index_values.jsonl` | index values exactly as shown, plus a parsed number |
| `prices.jsonl` | list prices by provider, GPU model, region, commitment term |
| `documents.jsonl` | methodology and terms snapshots: URL, time, SHA-256, per-section hashes |
| `document_changes.jsonl` | our change log, written only when a document changed |
| `source_status.jsonl` | what happened to every source, including skipped ones |
| `corrections.jsonl` | corrections to rows of earlier runs |
| `manifest.json` | SHA-256 and row count of each file, and the hash of the previous manifest |

One directory per run, instead of appending to big files, because "never overwrite" then becomes a rule git
can check mechanically: under `data/ledger/` commits may only add files.

Enforcement has three layers, because each has a hole the next one covers:

| Layer | Catches | Misses |
|---|---|---|
| `write_run` builds in a staging directory, refuses an existing run, renames into place | bugs in our code, half-written runs | manual edits |
| `check-history`: `git log -m --no-renames --diff-filter=MDT` on the ledger path must be empty | any edit or deletion in any commit, even one later reverted | rewritten (force-pushed) history |
| manifest hash chain, plus "previous branch tip is an ancestor of the new one" | uncommitted edits, casual rewrites, force-push | an owner who rewrites history and recomputes the whole chain |

The last hole needs a GitHub branch-protection rule that blocks force-pushes. That is a repository setting.

The `-m` flag matters: tested 2026-12-28, without it git reports nothing when the edit is made inside a
merge commit.

**Bot pushes do not start other workflows.** Pushes made with the workflow's built-in token do not trigger
`ci.yml`, so `collect.yml` runs `verify` and `check-history` itself before pushing, and deploys the site itself.

## Methodology snapshots without republishing text

The repository is public, so document text is never committed, and neither are workflow artifacts or caches
of it, because others can download those. Each run stores per section: short heading, SHA-256 of the
normalised text, length, the numbers that appear in it, and counts of a fixed list of our own search words
("median", "outlier", "reserved" and so on). A change is logged like this:

> Section "Outlier treatment" changed: numbers removed 25%, added 20%; "median" 0 -> 2; 812 -> 940 characters.

That is enough to know that something changed and usually what kind of parameter, without publishing text.
It is not enough to reconstruct the new wording. CI cannot keep the new original anywhere private, so the
site and job summary list documents needing capture and a person runs `python -m cit capture-documents`,
which saves originals locally under `methodology/` (git-ignored). **If a document changes and is then
withdrawn before anyone captures it, its wording is lost.** Private storage would close this gap.

## Permission to collect

Each source has a `terms_status`, set by a person or research agent who read the terms:

| Status | Meaning | Collected |
|---|---|---|
| `permits` | terms explicitly allow this use | yes |
| `silent` | terms searched; no clause restricts collection or redistribution, or it only bars disruptive crawling | yes |
| `prohibits` | a clause restricts any of those, or the wording is ambiguous | no |
| `unreviewed` | nobody has read them, or they could not be read | no |

Anything behind a login, key or paywall is `prohibits`. The gate is in the collector, not in each parser.
For price sources, `research/price_sources.json` is the only authority on what may be collected: each entry has
a `collect` decision and a reason, from the terms reading of 2026-12-28. No other file, including task files,
overrides it. Ambiguous, unread or missing permission means no. `silent` is a judgement from reading the terms,
not permission: the owner can switch any source off in `config/sources.toml`, but switching one on there does
not make it allowed.

Terms pages are hashed like methodology pages; a change raises a "terms changed since review" flag, and does
not switch the source off, because page hashes also change for trivial reasons.

robots.txt is checked for every request, including each redirect. We use Protego, not Python's built-in
parser: in our test the built-in one allowed two paths that the file disallowed (rule order and wildcards).

An unreadable robots.txt (401, 403 or server error) counts as a refusal, which is stricter than the standard.
Committed test fixtures are small hand-made fragments with invented numbers, never saved pages.

## Failure and staleness

Each source runs in its own error boundary; the run is written whatever fails. Three different things can
be stale and the site shows them separately:

- **Collection failed**: latest attempt failed. "Stale since" is the time of the last successful one.
- **Publisher has not updated**: we read the page, but its latest date is older than that index normally allows.
- **The job itself stopped**: judged in the browser, by comparing the last run time with the reader's clock,
  since a job that is not running cannot report that. Limit 5 days (the normal longest gap is 4).

## From rows to series

`series.py` is the only place rows become time series, so the report, charts and calculator agree.

- Provider price: median of that provider's rows for the same GPU, region, term. One provider, one vote.
- Cell price (GPU, provider type, region, term): median across providers.
- **Matched change**: the change between two runs uses only providers present in both. Otherwise a provider
  whose page broke would look like a market move. Example in `tasks/01-store.md`: true change +0.05,
  unmatched median says -0.40.
- Index level: for each index date, the value most recently observed; earlier different values are kept and
  shown as restatements.

## What can be known, and when

At two runs a week, starting from no price history (almost no provider publishes any):

| Result | Needs | Earliest after first run |
|---|---|---|
| Index levels, index-vs-index spreads | history on the publisher's page, where terms allow | first run |
| Current basis | 1 paired observation | first run |
| Average basis | 8 | 4 weeks |
| Basis volatility | 20 changes | 10 weeks |
| Regression by provider type | 20 runs, and prices that move | 10 weeks |
| Hedge effectiveness | 30 changes, and movement on both sides | 15 weeks |
| Hedge effectiveness on monthly averages | 12 monthly changes | 13 months |

Below these, the site and report say how many observations exist and how many are needed, and show no number.
The regression floor comes from a simulation (2026-12-28, 150 trials per case, three providers): when 5% of
list prices move per run, the largest error among the three weights (true values 0.5, 0.3, 0.2) stayed below
0.42 in 90% of trials with 12 runs, 0.15 with 20 and 0.04 with 52, at 0.01 USD noise. With 0.05 USD noise it
was still 0.38 at 20 runs. So
20 runs is a floor, not a guarantee, and every fit also carries a range and a reliability verdict.

## Limits of the design

- List prices are not transaction prices. Large buyers negotiate, so real basis can differ from list-price
  basis. The calculator therefore also accepts the user's own cost history, which stays in the browser.
- For an index built from private transactions the regression finds a public stand-in, not the index's
  actual weights. The report says so per index.
- Pages needing a real browser to render are not read at launch; they are recorded as `needs_browser`.
- Most neocloud pages state no region, so their prices count only under "any region". Regional basis will rest
  mainly on the large cloud providers.
- Prices not in US dollars are stored as shown and left out of series. They can be converted later from
  published historical exchange rates, so nothing is lost.

## Decisions taken here

| Decision | Reason |
|---|---|
| Ambiguous terms count as prohibiting | the cost of wrongly publishing exceeds that of a gap |
| Request header is `price-index-collector/1.0`, with no name, project or link | naming the owner to third parties is the owner's choice; can be changed with `COLLECTOR_USER_AGENT` |
| No headless browser, database, web framework or CDN | fewer parts that break unattended |
| Calculator logic exists once, in JavaScript, tested against hand-worked cases | two implementations would drift |
| Schedule 15:17 UTC Monday and Thursday | off the hour, when GitHub's scheduler is less loaded |
| Futures data is maintained by hand in `config/contracts.toml` with a check date | exchange data is commonly licensed |
