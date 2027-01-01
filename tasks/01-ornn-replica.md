# Task 01: Ornn replica under `src/cit_replica/`

Read first: `CLAUDE.md`, `methodology/ornn/SPEC.md`. Goal: a repeatable test bench that scores any replica of the Ornn H100 and B200 daily index honestly. Passing the target is not expected with today's inputs; a correct negative result completes the task.

## 1. Rules that decide whether a score counts
1. **Independent inputs only.** A replica may use prices of venues, never a value published by Ornn or anything computed from one (Bloomberg tickers, futures, prediction markets, other indices that copy it).
2. **Lagged published values are not reproduction.** Yesterday's index explains today's because prices persist. No replica may take a published value, a lag, or a residual of one as an input at prediction time. The published series is used only to fit parameters on fit days and to score.
3. **Always print the carry-forward baseline** (published value of the previous calendar day) beside every score, plus a constant baseline (mean over fit and validation days). Label both "baseline, not a replica". A model that does not beat carry-forward is reported as failing, in those words.
4. **No refitting on the holdout.** Parameters are frozen before the first holdout day. A rolling refit uses recent published levels and is therefore persistence by another route; if run at all, report it separately as "rolling, not a reproduction".
5. **One copy of history per run.** Never mix copies. Default target: the November copy (`source_url` contains `shivmuru`). The May copy (`nishantforchess`) is for the vintage test only.
6. **Holdout state.** 2026-09-01 to 2026-11-26 has been viewed and is spent: report it as "viewed". A pass can only be claimed on dates from 2026-11-27, with the model written to the registry (section 4) before those values are loaded.

## 2. Inputs (read-only)
- `private/values/ornn.csv`: `series,date,value,unit,source_url,retrieved_utc,method_of_reading`.
- `private/raw/prices.csv`: `observed_date,provider,gpu_model,gpu_count,region,term,usd_per_gpu_hour,available,source,retrieved_utc`. About 1.56 million rows: stream it, do not load it whole. Do not edit it or `src/cit_inputs/`.
- H100 inputs: SXM only by default. Where a source writes plain `H100`, keep it as a separate, flagged input; never pool it silently with `H100-SXM`, `H100-PCIE` or `H100-NVL`.
- `available` may be true/false or a number. A missing day stays missing: no filling. List prices that do not change are real observations only on days the source has a row.
- An input series is (source, provider, GPU model, term, statistic), the statistic being the minimum or the GPU-weighted median.
- Snapshot dates may be stamped after the day they describe. An offset of +1 day is allowed, but it is a parameter: count it and list it in the output.

## 3. Modules
Python 3.12, `numpy` and `scipy` only, type hints on every signature, no `pandas`. Convert outside values with `try/except ValueError` and log each skipped row count.

| File | Content |
|---|---|
| `__init__.py` | Package docstring |
| `data.py` | `load_target(path, series, copy)` and `load_inputs(path, gpu, start, end)`; duplicate dates with different values raise an error |
| `ocpi.py` | `winsorised_mean(prices, gpus, alpha)` exactly as SPEC section 2 (smallest price whose cumulative share reaches the level); `hourly_index(trades, alpha)`; `daily_pooled(trades, alpha, cut_hour, tz)`; `daily_mean_of_hourly(hourly, cut_hour, tz)`. Time zone `America/New_York` through `zoneinfo`, so days of 23 and 25 hours work |
| `models.py` | Constant; one input scaled; non-negative weights summing to any level (`scipy.optimize.nnls`); ridge; formula replica (venue weights x `winsorised_mean`) |
| `score.py` | Split, metrics, baselines, identifiability count |
| `vintage.py` | Test of two copies: constrained regression on t-1, t, t+1, block bootstrap, sign test, simulated window shifts |
| `run_ornn.py` | Command line: `python -m cit_replica.run_ornn --gpu H100 --copy nov` with `PYTHONPATH=src` |

`patterns.py` stays as it is.

## 4. Fit, validation, holdout
| Part | Dates | Use |
|---|---|---|
| Fit | first common day (2025-09-24 or later) to 2026-05-31 | Parameters |
| Validation | 2026-06-01 to 2026-08-31 | Choice of model, inputs, lag, alpha |
| Holdout, viewed | 2026-09-01 to 2026-11-26 | Reported, never used to choose |
| Holdout, fresh | from 2026-11-27, at least 60 days | The only basis for a pass |

Procedure: choose on validation, refit the chosen model once on fit plus validation days (to 2026-08-31), then freeze. An input must cover at least 90% of the days in each part, otherwise it is dropped and listed. All models in one table are scored on the same days.

Registry: append one JSON line per run to `private/derived/ornn/registry.jsonl` before scoring the holdout: UTC time, SHA-256 of both input files, copy, GPU, inputs, model, grid size, frozen parameters, split. The scorer refuses the fresh holdout if no matching line exists.

## 5. Metrics
For days t in a part, with replica R and published P:
- **Error:** `sqrt(mean((R_t / P_t - 1)^2))`. Also the mean of `R/P - 1` (bias) and the largest absolute value.
- **Correlation of daily changes:** Pearson correlation of `ln(R_t/R_{t-1})` and `ln(P_t/P_{t-1})`, using pairs of consecutive calendar days only. Also Spearman, and Pearson without the 3 days of largest `|product|`. If R is constant, print "undefined", never 0 or 1. Give a 95% block-bootstrap interval (7-day blocks, 2,000 draws, fixed seed).
- **Skill:** `1 - error / carry-forward error` on the same days.
- **Identifiability count:** the number of tried settings whose validation error is within 10% of the best, over the number tried. Report the range of each parameter (alpha, lag, cut hour, each venue weight) inside that set. A parameter is "identified" only if its range is under one fifth of its grid. Report the number of free parameters and of independent inputs too (rank of the matrix of input changes).
- **Number of settings tried**, always. For any claimed lag or venue effect, compare the largest score with the 95th percentile from 400 circular shifts of the target over the whole scan.

**Pass:** on the fresh holdout, error at most 1%, correlation at least 0.9, and skill above 0. Anything else is "not reproduced".

## 6. Grid (declare before running)
- alpha: 0, 1, 2.5, 5, 10, 20, 25%.
- Lag of inputs: -1 to +3 days, one common lag per model.
- Daily rule: pooled or mean of hourly values; cut hour 16:00 or 00:00 Eastern. Run these only on inputs with at least 12 observations a day; otherwise print "not testable with daily snapshots".
- Weights: equal, non-negative fitted, ridge penalty 0.1, 1, 10, 100.

## 7. Output
- Anything holding a price, an index value, a fitted level or a daily series: `private/derived/ornn/` only.
- Standard output: derived statistics only (percentages, correlations, counts). These may be copied to `EXPERIMENTS.md`.
- Columns: GPU, copy, model, inputs, free parameters, settings tried, and for each part: days, error, bias, largest error, correlation (interval), skill; then the two baselines and the identifiability line.

## 8. Tests (`tests/replica/`, invented data only)
1. `winsorised_mean` against hand-worked cases: alpha 0 equals the weighted mean; one outlier moved to the bound; a cumulative share exactly equal to alpha; one trade; alpha of 0.5 or more, unequal lengths and zero total GPUs raise `ValueError`.
2. A trade for n GPUs equals n trades for one GPU.
3. Days of 23 and 25 hours around the clock changes; cut hours 16 and 0.
4. Pooled and mean-of-hourly rules agree with equal hourly volume and no winsorisation, and differ otherwise.
5. Recovery: build an index from 5 invented venues with known weights; the fitted error on invented holdout is under 0.1% and weights are within 0.02.
6. Non-identifiability: two identical inputs must give a wide weight range and "not identified".
7. **Leak test:** changing every published value in the holdout must leave all replica values unchanged. Passing a published series as an input raises an error.
8. Persistence trap: on a random walk with unrelated inputs, carry-forward scores well, the replica is reported as failing, and skill is negative.
9. Missing days are neither filled nor used in changes; duplicates raise.
10. `vintage.py` recovers an 8-hour shift in invented hourly data within 2 hours.

## 9. Reproduce first
Before any new model, reproduce these from SPEC section 4, within 0.3 percentage points or 0.03 for correlations and weights:
- Copies: H100 1.01%, B200 2.83%, A100 0; next-day weight 0.30 and 0.38.
- Carry-forward, 87 viewed days: H100 5.54%, B200 2.03%.
- Constant baseline (mean of 2025-09-24 to 2026-08-31): 27.88% and 47.83%.

Then repeat the replica on SXM-only H100 inputs. Earlier replica scores (8.65% and 18.00%) pooled variants and may differ; explain any gap instead of tuning to it.

## 10. Event study (after the bench works)
For every venue price step over 10% that lasts at least 3 days, and every shock over 30%, take the index change from day -2 to day +3 less its average over days -10 to -3. Fix the event list from venue prices alone, before joining the index. Compare with 1,000 random date sets of the same size. Report the May 2026 B200 event separately as "found earlier" and leave it out of the test statistic.

## Done when
- Tests, `ruff check` and strict `mypy` pass on `src/cit_replica/`, and no placeholder code is left.
- Section 9 is reproduced or its differences are explained.
- The table of section 7 is printed for H100 and B200, with baselines and identifiability.
- No values outside `private/`, no visit to Ornn's sites, and no git command.
