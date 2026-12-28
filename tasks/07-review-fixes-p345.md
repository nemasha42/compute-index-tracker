# Task 07: fix the Phase 3-5 review findings

Findings: `reviews/phases-3-5.md` (20). Fix all of them, each with a test that fails without the fix.

Notes:
- `data/ledger` is append-only and holds one real run. Never edit it. Fixes must read that run correctly
  (missing new fields are allowed in old rows) and must `cit verify` cleanly.
- 1: add the distinguishing offer attributes (SKU, memory, machine shape) to the matching key.
- 7: a terms snapshot without the expected heading and substantive length counts as failed, never "unchanged".
  Point `config/documents.toml` at the real document if the saved fixtures reveal it; research on the live page
  is in `research/jarvis_terms.md` if present.
- 9: where the publisher's chain-linked series is not collected, give no change across a basket-version break.
- 12: treat unfinished-month values as provisional; analysis uses one value per completed month.
- 16: one central table of credits, links and licence URLs, used by pages and downloads.
- 18: unknown quality in old rows stays unknown.
