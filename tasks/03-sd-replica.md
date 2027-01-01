# Task 03: Silicon Data replica from rentable records

Read `methodology/silicondata/SPEC.md` first. List prices failed (holdout RMSE 3.3-5.7%, correlation about 0). This task tests hypothesis U1a: the index averages records that can be rented now, so it moves when stock changes.

Rules: Python 3.12, type hints, tests on invented numbers in `tests/replica/`. Outputs that contain values go under `private/` only. No git commands. Do not edit `private/raw/`, `src/cit_inputs/` or the behaviour of existing `sd_*.py`. Published values are never an input of a replica.

## Step 1. Inputs only (load no index value dated 2026-12-01 or later)
Build `src/cit_replica/sd_records.py`.
- Source `hf_united_compute` (from 2026-11-19, with `available`), on-demand, families H100, A100, B200. It is a third-party collection, so check a sample against the providers' own prices in the other sources for the same day and report the differences.
- Panel A: neoclouds with their own hardware. Panel B: A plus small resellers. Put the provider list and the reason for each exclusion in one table in the code. Exclude hyperscalers and marketplaces from both.
- Per provider and day: mean over rentable records, and mean over all records. No rentable record: carry at most 30 days, then share the weight equally.
- Report for each panel and family: share of days the equal-weight mean changes, median absolute change, and the same for the all-records mean.

Compare with the index in training (SPEC sections 4 and 5): changes on 62% (H100), 28% (A100) and 81% (B200) of days; median move 0.4-0.8%, 0% and 0.4-0.6%.
**Stop rule:** if the rentable mean changes on under 30% of days for H100 and B200 in both panels, U1a is rejected for this source. Report and stop. No index date is spent.

## Step 2. Replica (only if step 1 passes)
- Fit: 2026-11-19 to 2026-12-31. Test: 2027-01-01 to at least 2027-02-15. This uses December for fitting, because the source has no earlier history. Record the choice of panel in SPEC.md before opening the test window; open it once.
- Models: equal weights + constant; near-equal weights + constant. Reuse `sd_replica.aggregate`, `fit_weights`, `score`. At least 5 providers, cap 20%.
- Until the test window has 40 days, print "not yet testable".

## Report
Per series: RMSE of replica/published - 1; correlation of daily changes with a 95% block-bootstrap interval (blocks of 7 days); the baselines "yesterday's published value" (one-step, reference only) and "last fitted value held" (the replica must beat it); `sd_identify.weight_range` per provider.

## Accept when
- Tests cover: stock change with unchanged prices moves the mean; carry limit at day 30 and 31; fewer than 5 providers gives no value; changing published values in the test window does not change the replica.
- Step 1 table exists. A rejection is a valid result. Do not tune on the test window.
