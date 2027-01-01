# Task 04: fix the evaluation flaws found in review (EXPERIMENTS.md E8)

Full review text: private/codex/04-review.md. Read it first. Python 3.12, type hints, tests on invented numbers in tests/replica/. No git commands. Do not edit private/raw/. Do not score any date that EXPERIMENTS.md records as unscored: Ornn from 2026-11-27, Silicon Data from 2026-12-01, Desk from 2027-02-01. Do not edit sd_records.py or add files named sd_offers*.py (another task owns them).

1. Silicon Data: build_panel must never use an observation dated after day t - lag. Fix the test that asserts the old behaviour.
2. Compute Desk: choose the vendor panel, collector and variants inside each validation fold from data before that fold's validation block; use the same number of optimizer starts in validation and final fit; never bridge a missing publication day in smoothing or changes; report the age of the quotes used and add a freshness limit as a selectable variant (chosen on validation only).
3. Ornn: remove negative lags (no input stamped after day t). Load targets from private/values/ornn_public.csv as well as ornn.csv. Refuse to score unscored dates until at least 60 observations exist. Apply pooled variants to fresh inputs with the same transformation as in training. Choose eligible inputs without looking at coverage of any holdout.
4. ornn_ocpi.py: winsorise the pooled GPU-weighted distribution, not each venue separately; a day with missing hours is flagged, not silently averaged.
5. Daily-change correlation everywhere: Pearson of one-day log changes over consecutive published days (DECISIONS.md).

## Accept when
- Each point has a test that fails on the old code. `pytest tests` passes.
- Rerun on already-viewed windows only, and write before/after numbers to private/results/task04.md.
