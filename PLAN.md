# Plan

A phase is done when its tests pass and Codex review findings are resolved or logged.

## Status on 2026-12-28

| Phase | Status | What is missing |
|---|---|---|
| 0 Setup | done | nothing |
| 1 Research | done, with limits | Silicon Data and Ornn methods may not be summarised; Platts method could not be opened; claims marked [search] are unverified |
| 2 Data design | done | regression has no real result yet; it needs at least 10 to 13 weeks of data |
| 3 Collector | done, schedule unproven | both runs were started by hand; first scheduled run is due 2026-12-31 15:17 UTC; usable price data is thin |
| 4 Web page | done | live and showing the latest run |
| 5 Basis risk | built and tested | no hedge result yet: about 15 weeks of data needed, no regions, and no futures-settlement index may be collected |
| Finish | documents written | owner actions in NEEDS_HUMAN.md |

## Phase 0 - Setup
Subagents, Codex tiers, state files.

## Phase 1 - Research (/research, /methodology)
1a indices inventory -> research/indices.md
1b futures and derivatives -> research/contracts.md
1c methodologies with saved originals and SHA-256 -> research/methodology/<index>.md
1d raw price sources (providers, marketplaces) -> research/price_sources.md
1e product-market fit -> research/pmf.md
Test: every claim has URL and date; every saved document's hash matches its manifest.
Review: strategist, then Codex top tier.

## Phase 2 - Data design
Append-only store: index values, raw list prices, methodology snapshots with diff log.
Regression script per index (weights, tracking error) -> REPORT.md.
Test: unit tests for store (no overwrite) and regression on synthetic data with known weights.

## Phase 3 - Collector
Parsers per source, failure isolation, "stale since", GitHub Actions Monday and Thursday.
Test: a test per parser on saved fixtures; full dry run; one real workflow run.

## Phase 4 - Web page
Static site on GitHub Pages, rebuilt after each collection.
Test: build tests; deployed page loads and shows current data.

## Phase 5 - Basis risk
Calculator: GPU model, provider type, region, term -> basis, volatility, hedge effectiveness.
Test: calculations checked against hand-worked cases.

## Finish
README.md, REPORT.md, ARCHITECTURE.md, CLAUDE.md.
