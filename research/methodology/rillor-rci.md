# Rillor Compute Index (RCI)

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://rillor.com/markets/compute-index (retrieved 2026-12-28, sha256 `555290b90a4d0eea...`)
- https://rillor.com/markets/compute-index/methodology-v1.1.pdf (retrieved 2026-12-28, sha256 `3251aed59ce1d761...`)

## Method

### Constituents

Official pricing APIs and published pricing pages whose terms allow index use; source register. Rillor's own quotes excluded. Source list: not disclosed in the PDF.

### Weighting

Median per provider, then median across providers; equal provider weight.

### Outlier handling

Judgment may exclude observations a source corrects or withdraws; otherwise the median is the control. A print is withheld below 8 neocloud or 3 hyperscaler provider groups, or if a group exceeds 25% (neocloud); 90 days of history required.

### On-demand vs reserved

On-demand, spot and reserved kept separate, reserved with term length.

### Regions

Region is a series dimension.

### Normalisation

Per GPU-hour in USD; mapped to GPU class, variant, interconnect, node size, region, term and pricing type.

### Calculation time

Fixed schedule with a UTC as-of time; the actual times are not disclosed in the PDF.

### Restatement policy

Corrections are published and marked, with the original kept.

## Notes

Version 1.1, 2026-11-07 (first 1.0 on 2026-10-09). The PDF says the series are not offered for settlement of any contract. No values were visible on the page.
