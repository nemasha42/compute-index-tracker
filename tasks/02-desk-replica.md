# Task 02: Compute Desk replica

Build a replica of DESKH100, DESKH200, DESKB200 and DESKB300 from input prices. Read `methodology/computedesk/SPEC.md` first. Reuse `src/cit_replica/desk_chain.py` (cap, smoothing, inversion) and do not change its behaviour.

Rules: Python 3.12, type hints, tests on invented numbers in `tests/replica/`. Values and results that contain values go under `private/` only. No git commands. Do not edit `private/raw/` or `src/cit_inputs/`.

## 1. What to build
- `src/cit_replica/desk_legs.py`
  - `list_leg`: per vendor, median of eligible prices converted to the reference variant; weighted average over vendors, one vendor limited; carry at most 7 days.
  - `trade_leg`: weighted mean of trades dated t-13 to t (calendar days), at least 2; carry at most 60 days. Accept an empty trade table.
  - `trade_weight`: three forms from SPEC U9, limited to the disclosed range per index.
  - Return, for each day, the value, the number of vendors and trades, and a carried flag. After the carry limit return missing, never a filled value.
- `src/cit_replica/desk_replica.py`: join the legs, call `apply_chain`, fit, score. One configuration object per hypothesis, named by its SPEC code (for example `U2a-U7a-U9a`).
- Command: `.venv/bin/python -m cit_replica.desk_replica --track 1`. Writes `private/results/desk_<track>_<date>.csv` and prints the table in section 5.

Eligible list prices: vendor not a hyperscaler, not a marketplace; region US or none; model in the family table of EVIDENCE section 2. Use only prices observed on or before the assessment day. Never mix two collectors for one vendor inside one series, because the switch looks like a price change. Record the SHA-256 and row count of the input file with every result.

## 2. Lagged published values do not count as reproduction
Smoothing puts 70% of yesterday's published value into today's. A formula given yesterday's published value is therefore nearly right with no knowledge of the inputs.
- The replica runs **free**: seeded once, before the fit period, and afterwards it uses only its own past P and C.
- No re-seeding, no level correction and no refit inside the holdout.
- Any run that reads a published value after the seed date is labelled "one-step" and may not be quoted as tracking error.
- Add a test that replaces every published value after the seed by nonsense and checks that the replica's output is unchanged.

## 3. Fit and holdout

**Track 1: long history, substitute inputs.** Reserved list prices are not available before late October 2026, so this track uses on-demand prices times one constant discount per index (SPEC U2b). It tests structure, and may fail for that reason alone.
- Seed 2025-09-03. Fit from 2025-10-01 to 2026-07-31 (the seed has faded by then: 0.7^19 is about 0.1%).
- Holdout: 2026-08-01 to 2026-11-30, 4-decimal values. H100, H200, B200.
- H100 changed version on 2026-10-13 and 2026-11-03. Report the holdout as a whole and in three parts. Do not drop a part.

**Track 2: right inputs, short history.** One-year reserved prices.
- Fit from the first day with at least 5 vendors to 2027-01-31. Holdout from 2027-02-01, at least 40 publication days. All four indices.
- Published values are cents, cut downwards: add half a cent and carry the reading error into the results.
- Until 40 holdout days exist, report "not yet testable". Do not shorten the holdout.

**Discipline.** Fit on C (SPEC section 2). Choose between hypotheses by walk-forward validation inside the fit period (4 blocks, each fitted only on earlier data). Open the holdout once per hypothesis set. Log every opening in EXPERIMENTS.md, including failures.

Parameters per index: vendor weights (non-negative, sum 1, one vendor at most 40%), one discount, one variant factor per variant with at least 20 days of data, and U9's one or two. With no trades, set w T to an unknown constant share of L and say so. Do not invent trades.

## 4. Metrics
Per index, per hypothesis set, on the holdout:
1. **Tracking error**: RMSE of replica / published - 1, free-running. Target 1% or less.
2. **Correlation of daily changes** of P. Target 0.9 or more.
3. The same two on C. This is the stricter test, because smoothing hides daily errors.
4. **Uncertainty**: 95% intervals from a block bootstrap (blocks of 10 publication days, 2,000 draws). Smoothed changes carry about a third of the information of independent ones.
5. **Identifiability**: from at least 500 random starts plus sampling around the best fit, report (a) how many clearly different parameter sets have fit RMSE within 5% of the best (different: some vendor weight differs by more than 0.05), (b) the range of each parameter among them, (c) the rank and condition number of the vendor price-change matrix. A parameter whose range covers more than half of what is allowed is reported as "not identified", whatever its best value.

## 5. Baselines
| Baseline | Definition | Use |
|---|---|---|
| B0 carry-forward | today = yesterday's published value | One-step. Reference only |
| B1 flat | last published value before the holdout, held | Free. The replica must beat it |
| B2 plain mean | equal-weight mean of vendor medians, one scale fitted, no trades, through the chain | Free. Fitted weights must beat it |

Computed 2026-12-29, RMSE from 2026-08-01 to the end of the data (2026-11-30; B300 in cents to 2026-12-28):

| | H100 | H200 | B200 | B300 |
|---|---|---|---|---|
| B0 | 0.99% | 0.76% | 0.75% | 1.35% |
| B1 | 4.9% | 6.4% | 10.5% | 20.7% |

**B0 already meets the 1% target for three indices without any model.** So tracking error counts only when free-running, and only together with the correlation target. By construction B0 predicts no change, so its correlation is undefined.

Output table, one row per index and hypothesis set: track, days, RMSE of P, correlation of dP, RMSE of C, correlation of dC, intervals, B0, B1, B2, number of equal-fit sets, parameters not identified.

## 6. Accept when
- Tests pass: carry limits, window edges (day 13 in, day 14 out), fewer than 2 trades, single-vendor limit, cap and smoothing order, the no-leak test of section 2, and recovery of known weights from simulated prices.
- On simulated data with 10 vendors and realistic price changes, fitted weights are reported with their error. If they cannot be recovered there, say so before touching real data.
- The table exists for Track 1 with all baselines, and Track 2 prints its state.
- A miss is a result. Report it with the numbers. Do not tune on the holdout.
