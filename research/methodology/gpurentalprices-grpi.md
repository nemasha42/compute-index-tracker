# GPU Rental Prices index (GRPI, gpurentalprices.com)

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://gpurentalprices.com/gpu-price-index (retrieved 2026-12-28, sha256 `d86901372625d247...`)
- https://gpurentalprices.com/methodology (retrieved 2026-12-28, sha256 `882b8f2297e10354...`)

## Method

### Constituents

Public provider price pages; on 2026-12-28: 602 offers, 33 providers, 37 GPUs.

### Weighting

Geometric mean of daily changes of matched offers; each provider counts once per GPU. Cross-GPU weights: not disclosed on the page read.

### Outlier handling

A swing that reverses within a week is not drawn; an offer joining or leaving does not move the index.

### On-demand vs reserved

On-demand prices are the headline; spot is shown separately.

### Regions

All regions, including prices with no stated region; euro prices converted at the ECB daily rate, tax excluded.

### Normalisation

Like-for-like matching on provider, GPU version, plan, machine size and region; base 100 on 2026-07-05.

### Calculation time

Daily. Time of day: not disclosed.

### Restatement policy

Corrections are listed on the index page; the series was restated on 2026-10-26.

## Notes

A provider page that fails to answer keeps its last price for up to 4 days.
