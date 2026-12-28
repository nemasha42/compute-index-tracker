# Compute Desk / General Index 1-year reserved GPU indices (DESKH100, H200, B200, B300)

**Rights warning:** No Compute Desk terms of use were found. The values are labelled 'GX official' and General Index terms restrict GX data to personal non-commercial use and bar analysing it. Using the values in a calculation needs a licence that covers analysis.

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://www.computedesk.com/index-methodology (retrieved 2026-12-28, sha256 `2a525f2a77d956a6...`)
- https://cdn.prod.website-files.com/6abd15a2fbf8354a3a5910c0/6afb45365ba8746dc7bc2ee1_GX0022671_Compute_Index_H100_US_Factsheet_v3%20(1).pdf (retrieved 2026-12-28, sha256 `2d6620fce61d31e7...`)
- https://cdn.prod.website-files.com/6abd15a2fbf8354a3a5910c0/6af58d1dbf6dde907ddbdf0b_GX0022877_Compute_Index_H200_US_Factsheet_v1%20(1).pdf (retrieved 2026-12-28, sha256 `9408a35f6f728001...`)
- https://cdn.prod.website-files.com/6abd15a2fbf8354a3a5910c0/6af58d334039d50ac812b934_GX0022885_Compute_Index_B200_US_Factsheet_v1.pdf (retrieved 2026-12-28, sha256 `06624615328d0e9b...`)
- https://cdn.prod.website-files.com/6abd15a2fbf8354a3a5910c0/6af58d456a527a4b9432a2bd_GX0022893_Compute_Index_B300_US_Factsheet_v1.pdf (retrieved 2026-12-28, sha256 `b978a4a85a94abfc...`)

## Method

### Constituents

Settled transactions reported to General Index by its data partner (trailing 14 days, at least 2) plus list prices from an approved neocloud vendor list. Hyperscalers and resold hyperscaler capacity excluded. Names of vendors: not disclosed.

### Weighting

List leg: vendor-weighted average of vendor median prices. Trade leg: competitiveness-weighted average. Blend: trade-leg weight rises with trade count from 10% to a maximum of 35% (H100), 30% (H200), 40% (B200) or 25% (B300). Vendor and competitiveness weights: not disclosed.

### Outlier handling

List prices screened for outliers (method not disclosed); concentration safeguards on the list leg; day-over-day change capped at 10%; then exponential smoothing (30% today, 70% previous).

### On-demand vs reserved

Target is a 1-year reserved contract; trade prices normalised to that term.

### Regions

US regions plus listings offered globally.

### Normalisation

Performance normalisation to a reference variant: nvidia-h100sxm5-80gb, nvidia-h200-sxm-141gb, nvidia-b200-sxm6-192gb (includes GB200), nvidia-b300-sxm6-288gb (includes GB300). Coefficients: not disclosed.

### Calculation time

Each US business day, 16:30 New York time. 4 decimals.

### Restatement policy

Every value carries its factsheet version. Values before live publication were calculated retrospectively. Policy for restating errors: not disclosed.

## Notes

Carry-forward limits: list leg 7 days, trade leg 60 days. History starts: H100 2024-04-01, H200 2024-10-09, B200 2025-04-03, B300 2025-11-03. H100 factsheet version 3 valid from 2026-11-03; H200, B200 and B300 version 1 valid from 2026-11-11. General Index calculates under UK BMR and IOSCO Principles; ComputeDesk owns the methodology.
