# Babbage Index (BI-G GPU, per-chip and token indices)

**Rights warning:** CC BY 4.0 covers only data dated through 2026-12-31. Data dated from 2027-01-01 is not covered.

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://www.babbageindex.com/methodology (retrieved 2026-12-28, sha256 `e0fe498b7d7f0061...`)

## Method

### Constituents

Public list prices. Each GPU leg is the mean of three tiers: hyperscale (AWS, GCP, Azure, OCI), neocloud (CoreWeave, Nebius, Crusoe, Lambda) and the Vast.ai marketplace median. Token index: flagship output prices of OpenAI, Anthropic, Google and xAI.

### Weighting

BI-G: H100 55%, A100 25%, B200 10%, H200 10%.

### Outlier handling

Vast.ai uses a 'corrected median'; other outlier rules: not disclosed on the page read.

### On-demand vs reserved

List prices; the methodology summary does not state the commitment term for each leg.

### Regions

not disclosed

### Normalisation

Basket value times a constant K, rebased so 2026-05-10 = 1000.

### Calculation time

Collected daily. Time: not disclosed.

### Restatement policy

The whole series is recomputed when the basket, a source or a correction changes; each restatement is dated; earlier versions remain in hashed snapshots and the history API.

## Notes

Through 2026-11-19 the B200 and H200 legs were neocloud means only. robots.txt disallows /api/.
