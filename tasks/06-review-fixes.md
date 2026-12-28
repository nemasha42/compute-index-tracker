# Fix the Phase 1-2 adversarial review findings (code)

The full review is in logs/review-p1p2.md (local). Fix findings 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16,
17, 18, 20 and 21. Each needs a regression test that fails before the fix.

- 1: a "usable" verdict needs variation in the fitted basket and out-of-sample variance reduction in
  changes, not only beating the previous-value forecast.
- 2: detect unidentifiable or near-collinear weights; do not report individual weights then.
- 3, 5: each training window may use only what was observed by its cutoff, including provider selection.
- 8: match comparable offers within a provider before computing matched changes.
- 9: record service type (vm / serverless_gpu / marketplace_offer / other) and keep serverless GPU-only
  charges out of VM series. No real ledger data exists yet, so the schema may change freely.
- 18: commit a reproducible simulation script of the implemented pipeline and correct ARCHITECTURE.md.

Also: the Jarvis parser reports 8 unreadable offers on the live page (tests/fixtures/raw/price-jarvis*);
read them or classify them as skipped with a reason. tasks/03-collector.md has an outdated terms table;
replace it with a pointer to config/sources.toml.

If a finding cannot be fixed, say which and why; do not stub it.
