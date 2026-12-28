# SemiAnalysis GPU Spot-Contract Composite Indices and H100 1-year contract index

**Rights warning:** SemiAnalysis terms (https://semianalysis.com/terms-and-conditions/) forbid automated collection and reproduction. The original is kept locally and is not committed.

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://gpu-index.semianalysis.com/ (retrieved 2026-12-28, sha256 `b73f6914c4668b34...`)

## Method

### Constituents

Hyperscalers, neoclouds, marketplaces and routers, plus analyst contract surveys (H100 only for the composite). One price per provider per hour. Provider list: not disclosed.

### Weighting

Weighted mean; hyperscalers weighted more than marketplaces and neoclouds. Weights: not disclosed.

### Outlier handling

Sanity checks and a per-step move cap; implausible jumps rejected; limited forward-fill. Thresholds: not disclosed.

### On-demand vs reserved

Composite blends spot and contract data. The H100 1-year contract index is monthly, from a survey of more than 100 participants, shown as a 25th to 75th percentile range.

### Regions

not disclosed

### Normalisation

not disclosed

### Calculation time

Composite: hourly. 1-year contract index: monthly.

### Restatement policy

not disclosed

## Notes

Bloomberg ticker SAH100SC. The public page describes the method only at summary level.
