# Precision plan: what data would reduce the error

Labels (U1, U2, ...) are the unknowns in each index's SPEC.md. "Gain" is a judgement from the tests so far, not a measurement. No replica has met the target yet.

## What the held data can do (E15)

Not yet known. A broad test on daily price changes found at most a weak link, but its review showed the test misses indexes that can be rebuilt exactly from our data. Do not read it as proof that more data is the only way forward.

E16 update: the best fixed weighted average of list prices found so far reaches about 0.5 change correlation (target 0.9), with weights picked in hindsight. A review showed the search can miss better weights, so this is not a proven limit. The next data step is to use prices as they stood before each publication time.

E18: on many publication days no stored quote in our one-source-per-provider panel changes, yet the indexes move. A fixed formula with no memory on those quotes cannot reach 0.9 (same-day ceiling 0.45 to 0.84). Worth collecting: several readings a day of each provider's prices, providers and price feeds outside the panel, transaction data. Still untested: formulas with memory or that weigh how old a quote is.

E19 to E21: the Shadeform H100 price at 16:30 New York with Desk's 30/70 smoothing follows DESKH100 daily changes at 0.37, mostly through which offers are listed (retrospective; E22: it rests on one $5.99 listing switching on and off, so treat as unproven); no comparably clear link for the other five, on tests that could miss a moderate one. Worth collecting: Shadeform offers several times a day, by underlying vendor and region. Formulas built on one vendor or one-input mean cannot be expected to close the gap alone; new inputs and combinations are both open.

## Silicon Data

| What to collect | How often | Unknowns it addresses | Expected gain | Cost |
|---|---|---|---|---|
| Offer records with stock share (United Compute, free) | Mon and Thu (each file carries the full daily history) | U1 (which records count), U4 (weights) | Highest we have. Stock weighting gave daily-change correlation +0.51 on 10 changes (E9); not yet established | Automatic |
| Published index value for every day | Weekly | Needed to score any hypothesis | Required | Automatic from public copies; gaps need the owner |
| Provider list: confirm which neoclouds are inside | Once | U1 | Medium: today the provider set is guessed | Not published; only the publisher knows |

Natural experiments: a day when one large neocloud changes its list price (the index move shows that provider's weight); a day when stock at one provider goes to zero (shows whether unavailable offers count); Mondays against other days (isolates the weekly recalibration, U3); quarterly weight resets (U5).

Scoring date for the frozen candidate: once 40 days from 2026-12-01 exist, about 2027-01-09.

## Ornn

| What to collect | How often | Unknowns it addresses | Expected gain | Cost |
|---|---|---|---|---|
| Vast.ai rented-price history (500.farm), hourly | Twice weekly (collector) | Already explains most of Ornn's moves (E25 to E27): H100 0.93 correlation, B200 1.06% error on unseen days | Needed to keep scoring later days | Free, automatic |
| Completed rentals: a source showing an offer going from free to rented | Hourly | U1 (venues), U2 (trades or running rentals), U3 (outlier level) | High for the remaining gap: H100 level drift of 5 to 8% from August 2026 | No free source found. Anonymous Vast.ai replies show no rented offers |
| Free public index history | Weekly | U4 (daily-value rule), U7 (restatements) | Lets us test which daily rule is used and detect rewrites | Automatic once added to the collector |
| Hourly index values (if a free tier shows them) | Hourly | U4, U8 | Medium | Owner check |

Natural experiments: thin hours and weekends (show the carry-forward limit, U8); days of sharp moves (show the outlier bounds, U3); differences between two captures of the same past date (show restatement, U7).

## Compute Desk

| What to collect | How often | Unknowns it addresses | Expected gain | Cost |
|---|---|---|---|---|
| Live one-year reserved quotes from neoclouds, with the date each was seen | Weekly | U1 (vendors), U2 (which list prices count) | Highest we have. Held quotes are up to 684 days old (E8) | Public price pages; some providers quote only on request |
| Trade-only token series published by Compute Desk, if public | Daily | U4, U9 (trade supply and weight) | High: separates the list leg from the trade leg | Owner check |
| Published index value | Daily | Needed to score | Required | Public |

Natural experiments: days at the daily move cap (show U10); days with no trades (show the weight function, U9, and the carry rule, U11).

## Order of work

1. Keep the offer records flowing and score the Silicon Data candidate.
2. Gather live one-year quotes for Compute Desk.
3. Ornn: explain the H100 drift from August 2026 (other venues, Ornn's own exchange or a method change) and judge any new rule only on days from 2026-12-29.
