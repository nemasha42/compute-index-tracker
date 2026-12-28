# Spheron GPU Price Index (SGPI)

Retrieved 2026-12-28. Summary in our own words.

## Sources

- https://www.spheron.network/gpu-price-index/methodology/ (retrieved 2026-12-28, sha256 `797890ffda2c2297...`)

## Method

### Constituents

Offers available on the Spheron marketplace only (5+ aggregated providers); one form factor per GPU: B300 SXM6, B200 SXM6, H200 SXM5, H100 SXM5, A100 80GB SXM4, RTX PRO 6000, RTX 5090.

### Weighting

Provider-weighted median, one vote per provider; 3 or more providers is a full print, 2 indicative, 1 none.

### Outlier handling

Fence 1.5 x IQR (IQR at least 20% of median), or more than 3 times above or below the last median; a move over 25% in a day is checked by a person.

### On-demand vs reserved

On-demand and spot are separate indices. No reserved index.

### Regions

All regions on the marketplace; no regional adjustment stated.

### Normalisation

Offer price divided by GPU count, before promotions or credit.

### Calculation time

13:00 America/Los_Angeles daily; offers read three times five minutes apart.

### Restatement policy

Restated only for calculation or data errors found within 30 days, marked in restated_at; method changes are announced ahead and not applied to past fixings.

## Notes

Version 1.0, first fixing 2026-12-09 per the change log (data files start 2026-12-11). The last fixing shown on 2026-12-28 was 2026-12-11. Stated conflict: Spheron runs the marketplace measured.
