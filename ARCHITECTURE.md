# Architecture

Status: built and deployed, 2026-12-28. The site is https://nemasha42.github.io/compute-index-tracker/.
Research behind it: `research/indices.md`, `research/contracts.md`, `research/price_sources.md`. Specs:
`tasks/01-store.md` to `tasks/07-review-fixes-p345.md`; where a spec and this file differ, this file wins. What may be
collected is decided by `config/sources.toml` and `research/price_sources.json`, not by a spec.

Collected today: five index publishers (20 series) and five price sources. No index that a futures contract
settles on is among them, because the terms prohibit it or do not clearly allow it.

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
  replay.py               re-append a run that lost the publish race (task 07)
  __main__.py             command line
config/                   indices, sources, providers, gpu_models, documents, contracts (.toml)
data/ledger/<year>/<run_id>/   the ledger
site/static/              hand-written HTML, CSS, JS                 (tasks 04, 05)
tests/                    pytest; tests/js for node --test; tests/fixtures/<source_id>/
.github/workflows/        ci.yml, collect.yml, site.yml
```

Commands: `python -m cit collect | verify | check-history | correct | regress | build-site |
capture-documents | check-site`.

Build order was 01, then 02 and 03 in parallel, 06 (first review fixes), 04, 05, then 07 (second review fixes).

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
| `write_run` takes a file lock, checks that the latest run matches its manifest, builds in a staging directory, refuses an existing run, renames into place | bugs in our code, half-written runs, two writers at once | manual edits; writers on other machines (the lock is a local POSIX `flock`) |
| `check-history`: `git log --diff-merges=separate --no-renames --diff-filter=MDT` on the ledger path must be empty | any edit or deletion in any commit, even one later reverted | rewritten (force-pushed) history |
| manifest hash chain, plus "previous branch tip is an ancestor of the new one" | uncommitted edits, casual rewrites, force-push | an owner who rewrites history and recomputes the whole chain |

The last hole needs a GitHub branch-protection rule that blocks force-pushes. That is a repository setting.

`--diff-merges=separate` compares a merge with each parent, so a merge that edits the ledger or drops one
side's run is reported. Plain `-m` is not enough: it follows the `log.diffMerges` setting, which can limit
the comparison to the first parent.

Rows are checked before they are written and again by `verify`: an index value must be in its index's unit;
a correction must leave a row whose index, unit or GPU model is in the registry; and a document's `same_as`
or a change's record ids must point to an earlier snapshot of the same document. Corrections are not
re-checked against source or provider policy, which changes over time.

**A concurrent commit does not lose a run.** A run written against an old tip cannot be rebased, because
its manifest names the previous one. When the push is rejected, `collect.yml` copies the unpublished run
aside, checks out the new tip and runs `python -m cit.replay`, which keeps the observations and rebuilds what
depended on history: record ids, the chain, unchanged fixings and document changes. A replay after midnight
UTC dates latest prices to the replay's day.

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
which saves originals locally under `methodology/` (git-ignored). The job that builds the public site never
sees those files, so the public page cannot say whether a copy has been saved, and says so. **If a document changes and is then
withdrawn before anyone captures it, its wording is lost.** Private storage would close this gap.

A first observation is reported as `first_seen`, separately from the last confirmed change. A terms page can
answer with only a banner, so `jarvis-terms` (read as markdown) must contain a terms heading and at least 1000
characters; otherwise monitoring shows as failed, and older banner snapshots are not used as a baseline.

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
A 429 on robots.txt is a temporary refusal: nothing is cached and the host is left alone until it may be asked again.
Committed test fixtures are small hand-made fragments with invented numbers, never saved pages.

## Failure and staleness

Each source runs in its own error boundary; the run is written whatever fails. Each source has a time budget,
checked on every received chunk and enforced by an alarm, and all sources together have 30 minutes, inside the
job's 45. A failed regression does not stop the deployment: the ledger is published, the site says the
regression is unavailable, and the workflow still fails to notify. Three different things can
be stale and the site shows them separately:

- **Collection failed**: latest attempt failed. "Stale since" is the time of the last successful one.
- **Publisher has not updated**: we read the page, but its latest date is older than that index normally allows.
- **The job itself stopped**: judged in the browser, by comparing the last run time with the reader's clock,
  since a job that is not running cannot report that. Limit 5 days (the normal longest gap is 4).

## From rows to series

`series.py` is the only place rows become time series, so the report, charts and calculator agree.

- Every price row has a `service_type`: `vm`, `serverless_gpu`, `marketplace_offer` or `other`. Series use
  `vm` and `marketplace_offer`. A serverless GPU-only charge leaves out CPU and memory, so it is stored but
  never mixed with whole-machine rentals.
- One price per offer (source, provider, service type, GPU model and its listed SKU text, machine shape, GPU
  count, region, term, statistic, currency, unit) and date: a
  price observed on the day beats a later historical backfill; within the same kind the newest run wins. A
  disagreeing report is recorded as a revision. Offers a later report does not mention stay.
- Provider price: median of that provider's offers for the same GPU, region, term. One provider, one vote.
- Cell price (GPU, provider type, region, term): median across providers.
- **Matched change**: offers are first matched within each provider, then the change between two runs uses
  only providers with a matched offer. Otherwise a page that drops one region or breaks would look like a
  market move. Example in `tasks/01-store.md`: true change +0.05, unmatched median says -0.40.
- Index level: for each index date, the value most recently observed; earlier different values are kept and
  shown as restatements. A GPURentalPrices GRPI value counts only for a month end observed after that day;
  month-to-date readings are stored but left out.
- Values outside the range for their unit are rejected at collection.
- Every row left out of price series has one reason, and the data page counts them all.
- Indicative fixings (Spheron marks them) are shown, but changes spanning one are excluded from risk
  statistics. Unknown quality is included.
- Changes across ModelPriceWatch's 1 August 2026 basket expansion are excluded. An index is never used as
  evidence about itself.
- Source credits, licence links and the modification notice live in one table in `sitebuild.py`, used by the
  pages and the downloads.
- The regression's dates are the dates of scheduled and manual runs. A correction run observes nothing.
- Real-time performance is judged point in time: each prediction uses only index values, prices and
  corrections known at the previous run, and chooses providers from that window alone. The look-back using
  data as revised today is reported separately and never decides the verdict.

## What can be known, and when

At two runs a week, starting from no price history (almost no provider publishes any):

| Result | Needs | Earliest after first run |
|---|---|---|
| Index levels, index-vs-index spreads | history on the publisher's page, where terms allow | first run |
| Current basis | 1 paired observation | first run |
| Average basis | 8 | 4 weeks |
| Basis volatility | 20 changes | 10 weeks |
| Regression by provider type: a fit | 20 runs, and prices that move | 10 weeks |
| Regression: a chance of being called usable | 25 runs (15 to fit, 10 changes to test) | 13 weeks |
| Hedge effectiveness | 30 changes, and movement on both sides | 15 weeks |
| Hedge effectiveness on monthly averages | 12 monthly changes | 13 months |

Below these, the site and report say how many observations exist and how many are needed, and show no number.
A fit is called `usable` only if, on dates not used for fitting, it beats both the previous index value and
a recent average, its basket of prices moves, and it removes at least half of the variance of the index's
changes. Weights that the prices cannot tell apart are not shown.

`python scripts/simulate_regression.py --trials 200` runs the implemented fitting code on artificial data
(three providers, true weights 0.5, 0.3, 0.2, a price moving on a given share of runs, noise in USD added to
the index). Results on 2026-12-28, share of trials called usable:

| Price moves per run, noise | 20 runs | 30 runs | 52 runs | 104 runs |
|---|---:|---:|---:|---:|
| 30%, 0.01 | 0% | 98% | 100% | 100% |
| 10%, 0.01 | 0% | 36% | 51% | 66% |
| 5%, 0.01 | 0% | 10% | 16% | 23% |
| 30%, 0.05 | 0% | 16% | 16% | 11% |
| 10%, 0.05 | 0% | 2% | 2% | 0% |
| 5%, 0.05 | 0% | 0% | 0% | 0% |

- An index unrelated to the prices (random walk or mean-reverting) was never called usable: 0 of 800 trials.
- With 30% moves and 0.01 noise, the largest weight error among usable fits was below 0.019 in 90% of trials
  with 30 runs and below 0.006 with 104. Among the few usable fits in noisier or quieter cases it reached 0.12.
- Two identical providers: their split was flagged in every trial.
- Two providers whose prices differ by about 1%: usually called usable, the largest weight error was up to
  0.11 in one trial in ten with 30 runs, and the split was flagged in only 13% to 16% of trials. **A
  `usable` verdict is about tracking the index; it does not prove individual weights**, especially between
  providers with similar prices.

So 20 runs is a floor for fitting, not a promise of an answer. If list prices rarely change, or the index has
daily noise of a few cents, the normal outcome stays "do not rely on this".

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
