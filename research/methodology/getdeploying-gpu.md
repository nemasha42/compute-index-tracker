# GetDeploying GPU price trends

**Rights warning:** The terms forbid scraping the site. Dataset files are CC BY 4.0, but the licence does not add automated access rights.

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://getdeploying.com/gpu-price-trends (retrieved 2026-12-28, sha256 `c077b94781017234...`)
- https://getdeploying.com/methodology/pricing (retrieved 2026-12-28, sha256 `d05b72b4ed632dd6...`)

## Method

### Constituents

Published provider rates; the trends page reports 48 providers for H100.

### Weighting

Median of provider medians; equal weight per model.

### Outlier handling

not disclosed

### On-demand vs reserved

Headline is on-demand; reserved and spot shown separately.

### Regions

Where a provider has regions, the one nearest North Virginia or Frankfurt.

### Normalisation

Instance price per hour; monthly and per-second rates converted (720 hours per month unless the provider states otherwise); excludes VAT.

### Calculation time

Weekly. Time: not disclosed.

### Restatement policy

not disclosed

## Notes

getdeploying.com/terms was fetched once although robots.txt disallows that path; do not refetch it automatically.
