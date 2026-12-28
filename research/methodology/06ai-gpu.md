# 06.ai GPU Compute Price Index

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://06.ai/trackers/gpu-compute-price-index/ (retrieved 2026-12-28, sha256 `289611c170f06af5...`)

## Method

### Constituents

Published prices from 32 sources (page headline also mentions 27 providers and 35 sources) for 9 reference GPUs, collected 6 times a day; each provider counted once at its median.

### Weighting

Equal weight per provider: 20% trimmed mean with 5 or more providers, otherwise median.

### Outlier handling

Trimming as above. Spot offers at or above the same provider's on-demand price are left out of the spot index.

### On-demand vs reserved

Separate tenors: spot, on-demand, 1M, 3M, 6M, 1Y, 2Y, 3Y, 5Y.

### Regions

Global, with regional like-for-like comparisons; hyperscaler, neocloud and marketplace breakdowns.

### Normalisation

USD per GPU-hour per GPU model; 7-day and 30-day moving averages. Further hardware adjustment: not disclosed.

### Calculation time

Daily fixing 16:00 UTC.

### Restatement policy

The daily fixing is final. Error correction: not disclosed.

## Notes

Daily fixings start 2026-10-26.
