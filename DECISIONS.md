# Decisions

- 2026-12-28: The repository is public, so third-party methodology documents are saved locally under
  /methodology but not committed (copyright). The repo holds URL, retrieval date, SHA-256, our own
  summary and a change log. Documents whose licence allows redistribution may be committed.
- 2026-12-28: Commits use the GitHub no-reply address so no personal email is published.
- 2026-12-28: New agent files load only in a later session, so this session runs general-purpose agents on the same models (strategist=opus high, researcher=sonnet, clerk=haiku), each told to read its role file.
- 2026-12-28: Architecture design (Phase 2) starts in parallel with Phase 1 research to save time.
- 2026-12-28: Saved samples of real provider pages are not committed (public repo). Committed test fixtures are small hand-made ones in tests/fixtures/synthetic/ that copy the structure, not the content.
- 2026-12-28: Terms that are ambiguous or unread mean no collection.
- 2026-12-28: The collector's request header names no owner or project.
- 2026-12-28: Non-dollar prices are stored but left out of price series. AWS price archives are not backfilled.
- 2026-12-28: Price sources are collected only where the research marks collect=true (6 of 40 at first pass). Aggregator rows from excluded providers are dropped.
- 2026-12-28: The indices the futures settle on prohibit collection, so the calculator also accepts an index series the user supplies (read in the browser only, never uploaded or stored).

## 2026-12-28
- One combined top-tier review covers Phases 3-5, instead of one per phase, to stay within the ChatGPT usage limit.
