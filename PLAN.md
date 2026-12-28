# Plan

A phase is done when its tests pass and Codex review findings are resolved or logged.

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
