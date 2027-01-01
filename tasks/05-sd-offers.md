# Task 05: Silicon Data from offer-level records

Question: do offer-level records reproduce the index's daily movement better than provider list prices (E6)?
Read methodology/silicondata/SPEC.md and private/codex/04-review.md section 5. Python 3.12, type hints, tests on invented numbers. No git commands. Do not edit private/raw/ or existing sd_*.py (import from them). Build src/cit_replica/sd_offers.py.

Data: newest private/raw/hf_united_compute/daily_prices_*.parquet (date, offer_id, provider_id, pricing, gpu_count, price_min/avg/max, list_price_per_hour, in_stock_share). On-demand; H100, A100 80/40GB, B200. Provider groups: PROVIDERS in sd_records.py. Published values come from the loader in sd_data.py.

**Holdout rule: load no published value dated 2026-12-01 or later.** Development window: 2026-11-19 to 2026-11-30 (already viewed). State plainly that 11 daily changes cannot establish anything by themselves.

Variants (preregister this list in the module before scoring; add none after):
 V1 all offers, list price; V2 offers available at least once that day, average price; V3 average price weighted by in_stock_share; V4 fixed matched set of offers present on every day of the window (price change separated from composition change).
Within provider: mean over offers. Across providers: equal weights, 20% cap, at least 5, carry forward only (never backwards), at most 30 days. Each variant with and without a hardware/size adjustment estimated from same-day, same-provider price differences, recalibrated weekly from past days only; H100 first.
Level: one fitted constant per series. Also report the last-value-held baseline.

Report per variant and series: RMSE of replica/published - 1; Pearson correlation of one-day log changes on consecutive published days with a block-bootstrap interval; number of days. Also, using inputs only through 2026-12-28, the share of days each variant moves and its median absolute move. Write values to private/results/task05.md.

Accept when: tests pass (stock share weighting; no backfill; matched set; adjustment uses only past days; changing published values from 12-01 changes nothing).
