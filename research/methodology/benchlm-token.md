# BenchLM Token Price Index

**Rights warning:** CC BY-NC 4.0: commercial display needs a licence.

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://benchlm.ai/token-price-index/methodology (retrieved 2026-12-28, sha256 `335192b7453637cb...`)

## Method

### Constituents

Hosted general-purpose API models of OpenAI, Anthropic, Google, DeepSeek, Mistral, xAI and Moonshot AI, each with a tier (frontier, mid, budget); audio, coding and restricted models excluded.

### Weighting

Unweighted median of active constituents in each tier.

### Outlier handling

Median only; prices over 12 months old drop out.

### On-demand vs reserved

Standard uncached list prices; batch, caching, volume and off-peak discounts excluded.

### Regions

No regional dimension stated.

### Normalisation

(3 x input + output) / 4 per million tokens; March 2023 = 100 for the headline frontier tier.

### Calculation time

Monthly series, recomputed at each site build.

### Restatement policy

No frozen vintages: basket or rule changes can revise history, with a version bump.

## Notes

Version 1.3.
