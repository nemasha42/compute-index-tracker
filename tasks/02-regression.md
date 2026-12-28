# Task 02: regression of each index on raw list prices

Needs task 01. Read `ARCHITECTURE.md` and the shared rules at the top of `tasks/01-store.md`.

## Purpose

If a publisher stops documenting an index, can public list prices reproduce it, and with which weights? The
output is read by someone who does not read code and may hedge on it. A wrong confident answer is the worst
outcome; "not enough data yet" is a normal, correct answer and will be the answer for about 10 weeks.

## Files

`src/cit/regression.py`, `tests/test_regression.py`. Command `python -m cit regress [--ledger PATH]
[--report REPORT.md | --no-report] [--json PATH]`. Uses numpy and `scipy.optimize.nnls`, extra `analysis`.

## Observations

For each index with unit `usd_per_gpu_hour` and a `source_id`. Other units get status `not_applicable`;
indices without a source get `not_collected` with the registry reason.

One candidate observation per run date D:
- y = index value with the latest as_of <= D and D - as_of <= max_age_days. Otherwise drop D.
- Drop D if that as_of was already used by an earlier observation (no new information).
- x_p = `provider_series` value of provider p for the index's gpu_family, fit_region and commitment_key.
  fit_region is `any` by default, because most neocloud pages state no region (`research/price_sources.md`).
  If the index covers one region only and fit_region is `any`, say so in the paragraph for that index. If
  missing at D, use the value at the immediately preceding run date if at most 5 days older; otherwise missing.

Index history from before our first run is not used unless `history` price rows exist for those dates. At
launch there are none. Say so.

## Regressors

1. Keep providers present (after the one-step fill) on at least 80% of observations.
2. Then drop observations with any kept provider missing. n = observations left.
3. A provider is **moving** if its price changed at least 3 times over these n observations, else **static**.
4. Average all static providers into one column, `static`. Prices that never move cannot be told apart, so
   giving them separate weights would be invention.

Two models:
- `by_type`: one column per provider type, the equal-weighted mean of its moving providers, plus `static`.
- `by_provider`: one column per moving provider, plus `static`.

k = number of columns. A model is fitted only if **n >= 20 and n >= 5k**. Both are fitted if both qualify.

## Fit

Minimise ||y - Xw||^2 subject to w >= 0 and sum(w) = 1: an index of this kind is a weighted average of
prices. No intercept. Method: append to X a row of ones times L and to y the value L, with
L = 1000 * max(|X|); solve with `nnls`; divide w by its sum. If the sum is 0 or not finite, status `failed`.

## What to report for each fit

With e_t = y_t - (Xw)_t:

| Name | Formula |
|---|---|
| rmse_in | sqrt(mean(e_t^2)) |
| rmse_in_pct | rmse_in / mean(y) |
| te_change | sample standard deviation (n-1) of e_t - e_(t-1), over consecutive observations at most 5 days apart |
| rmse_out | refit on observations before t, predict y_t from x_t, for t from m0+1 to n with m0 = max(15, 4k); root mean square of those errors |
| rmse_last | same t: error of "same as the previous index value", y_t - y_(t-1) |
| rmse_equal | same t: error of the equal-weighted mean of the columns |
| weight range | 5th to 95th percentile from a moving-block bootstrap: 500 resamples of (x_t, y_t), blocks of 4 consecutive observations, `numpy.random.default_rng(20261228)` |

`te_change` needs at least 10 changes and `rmse_out` at least 5 predictions, otherwise null. The headline
tracking error is `rmse_out`; the in-sample figure is always better than reality and must be labelled so.

## Point in time

Each prediction uses only index values, prices and corrections known at the end of the previous run date, and
repeats provider selection, grouping and fitting on that window. The target is predicted from prices known on
its own date. The same walk over data as revised today is reported under `retrospective` and never affects
status. Run dates come from scheduled and manual runs only.

Columns whose prices differ by no more than 0.2% of the price level are merged and only their combined weight
exists (`combined`). If the price differences between columns do not pin the weights down, no individual
weights are given (`weights_reliability` = `not_identified`, `unidentified` lists the columns). Otherwise the
reliability is `unreliable` if the bootstrap range, or the range among weights fitting about as well, is wider
than 0.5.

## Status, checked in this order

| Status | Condition |
|---|---|
| not_collected, not_applicable | above |
| invalid_units | a stored index value is not in the index's unit |
| insufficient_coverage | there are dates, but no provider covers 80% of them; n = 0 |
| insufficient_data | n < 20, or no model meets n >= 5k |
| insufficient_movement | y has fewer than 5 changes, or no provider is moving |
| failed | solver problem; log it |
| weak | any condition for usable is missing (`reasons` says which) |
| usable | at least 5 predictions; rmse_out below rmse_last and below the error of the mean of the last 8 training values; at least 10 out-of-sample changes; the fitted basket moves; variance of (index change - predicted change) is at most half the variance of index changes |

Status is judged for each model. The index takes the status of the `headline` model (`by_type` if fitted).
Weight reliability is separate from status. Simulation results are in `ARCHITECTURE.md`; reproduce them with
`scripts/simulate_regression.py`.

`regress` refuses a report or JSON path that is inside the ledger or its staging directory, links to a file
there, or is the same file as the other output.

## Output

JSON (default `_site/data/regression.json`), numbers as floats, no NaN:

```json
{"generated_at": "...", "indices": [{"index_id": "...", "status": "...", "n": 0, "n_needed": 20,
 "first_date": null, "last_date": null, "input_type": "transactions", "models": [{"kind": "by_type",
 "k": 3, "weights": [{"name": "neocloud", "weight": 0.61, "low": 0.45, "high": 0.72}],
 "rmse_in": 0, "rmse_in_pct": 0, "te_change": null, "rmse_out": null, "rmse_last": null,
 "rmse_equal": null}], "sentence": "..."}]}
```

`REPORT.md`: replace only the text between `<!-- regression:start -->` and `<!-- regression:end -->`.
Append the markers with a heading `## Can public prices reproduce each index?` if absent; create the file
if absent; raise if only one marker is present. Everything outside stays byte-identical. Write nothing if
the section is unchanged.

Content: one opening line with the date and number of runs, one table (index, observations, status in
words, typical error), then a short paragraph per index. Wording, with numbers filled in:

- insufficient_data: "**{name}**: too few observations to fit anything. We have {n}; at least {needed} are
  needed. At two runs a week that is about {weeks} more weeks." weeks = ceil((needed - n) / 2). `needed` is
  20, or 5k for the smaller model if that is larger. No weights, no error figure.
- insufficient_movement: "**{name}**: {n} observations, but prices hardly moved, so no weights can be worked
  out. More time will help only if prices change."
- weak: "**{name}**: a fit exists but should not be relied on, because {reason}." Then the weights with ranges.
- usable: "**{name}**: using only what was known at the time, public list prices follow this index to within
  about ${rmse_out} per GPU-hour ({pct}% of its level) on dates not used for fitting, and remove {share}% of
  the variance of its changes ({count} predictions). Fitted weights: {name w% (low% to high%)}, ..."
- If input_type is not `list_prices`, add: "This index is built from {input_type in words}, so these weights
  describe a public stand-in, not the publisher's own weights."
- If a `static` column has weight, add: "{w}% falls on providers whose price did not move; how it divides
  between them cannot be known."

If all indices share one status with n = 0 or 1, one paragraph for all of them is enough.

## Tests required

Synthetic step prices: k providers start uniform in 2 to 4; each run each price moves with probability 0.3
by a factor exp(N(0, 0.05)); y = Xw. Fixed seeds.

1. No noise, n = 60, w = (0.5, 0.3, 0.2): each weight within 1e-4 and status usable.
2. Noise sd 0.01, n = 104, same w: each weight within 0.03, and rmse_out between 0.007 and 0.015.
3. n = 19: insufficient_data, no weights in JSON or report, sentence names 19 and 20.
4. n = 1 and an empty ledger: a valid report, no exception.
5. All prices constant: insufficient_movement.
6. y an independent random walk: status is not usable.
7. Two static providers are merged into one `static` column.
8. A provider present on 70% of observations is excluded.
9. n = 25 with 6 moving providers in 2 types: `by_type` is fitted, `by_provider` is not (needs 30).
10. A repeated as_of is counted once; an index value older than max_age_days is dropped.
11. REPORT.md: text outside the markers unchanged; second run makes no change; single marker raises.
12. Weights are >= 0 and sum to 1 within 1e-9.

For tests 5 to 9, call the fitting function on matrices; test 10 goes through a small ledger.

Done when ruff, mypy --strict and pytest pass.
