# Silicon Data index: working specification

> Review note (EXPERIMENTS.md E8, E10): the weekly-adjustment rejection depends on where weeks start and is withdrawn. The holdout figures below used a panel filled backwards from later prices; without that they are 3.06 / 6.05 / 3.50%.

Series: SDH100RT, SDA100RT, SDB200RT. Status on 2026-12-29: **not reproduced**. Sources for every DISCLOSED item are in `EVIDENCE.md`. No index values appear here.

Tags: DISCLOSED = the publisher says so. INFERRED = our reading of data, may be wrong. UNKNOWN = open.

## 1. The calculation, step by step

| # | Element | Tag | What we hold |
|---|---|---|---|
| 1 | Unit price = total price / (GPUs x hours) | DISCLOSED | |
| 2 | Adjusted price = unit price + adjustment, additive | DISCLOSED | A deterministic econometric model against a US on-demand reference |
| 3 | What is adjusted: tenor, hardware, geography | DISCLOSED | The factor list differs between documents |
| 4 | Size of each adjustment, form of the model | UNKNOWN | U2 |
| 5 | Adjustments recalibrated weekly | DISCLOSED | Weekday: UNKNOWN (U3) |
| 6 | Tier 1: plain mean of a provider's records | DISCLOSED | Which records count: UNKNOWN (U1) |
| 7 | Tier 2: weighted sum over at least 5 providers | DISCLOSED | |
| 8 | Weights near equal, at most 20%, fixed between reviews, reset at least every 3 months | DISCLOSED | Values and reset dates: UNKNOWN (U4, U5) |
| 9 | Provider names | UNKNOWN | Confidential (U1) |
| 10 | H100 and B200: no hyperscalers; neoclouds and GPU marketplaces (letter of 2026-10-20), 18-40 providers and over 200 records a day | DISCLOSED | Governance text says neocloud only. For A100 a page also mentions hyperscalers: UNKNOWN |
| 11 | Silent provider: carried up to 30 days, after which its weight is shared equally; a model value is also named | DISCLOSED | Whether the model value applies only to technical disruptions (review reading of the governance text) |
| 12 | New provider needs 90 days of history | DISCLOSED | |
| 13 | Static rate cards and aggregator feeds excluded | DISCLOSED | Contradicted by a blog that speaks of posted prices |
| 14 | Outlier limits; moves above 5% reviewed by hand | DISCLOSED | Limits: UNKNOWN (U6) |
| 15 | Published every calendar day | INFERRED | Weekend values exist and change |
| 16 | Published to 0.01 | INFERRED | Limits the reachable daily correlation (section 4) |
| 17 | Cut-off time, 19:00 or 21:00 UTC | UNKNOWN | Two documents disagree (U7) |
| 18 | No later restatement; December 2025 was an exception | DISCLOSED | We use data from 2025-12-15 only |

## 2. Windows, fixed before any fitting

| Window | Dates | Use |
|---|---|---|
| Training | 2025-12-15 to 2026-07-31 | Fit, diagnose |
| Validation | 2026-08-01 to 2026-09-15 | Choose the model |
| Holdout | 2026-09-16 to 2026-11-30 | Scored once on 2026-12-29. **Now spent** |
| Unspent | 2026-12-01 onward | Published values are stored through 2026-12-28; not scored |

Two weak points. Experiment E1 had already counted weekday changes over dates inside the holdout. And we had looked at input prices (not index values) in the holdout to check that sources were continuous.

## 3. Choice recorded before the holdout was scored (2026-12-29)
Rule: lowest validation RMSE after fitting on training data; a tie goes to lag 0. Five weight models and two lags were compared, 10 per series.

| Series | Model | Lag | Validation RMSE | Validation daily-change correlation |
|---|---|---|---|---|
| SDH100RT | equal + constant | 0 | 1.98% | -0.30 |
| SDA100RT | equal + constant | 0 | 1.66% | +0.08 |
| SDB200RT | equal x scale | 0 | 2.09% | -0.52 |

"Equal x scale" is not the disclosed additive form; it won on validation and was kept because the rule said so.

### Holdout result (76 days, fitted on training + validation)

| Series | Replica RMSE | Correlation of daily changes | Yesterday's published value | Last fitted value held |
|---|---|---|---|---|
| SDH100RT | 3.31% | +0.08 | 0.89% | 9.12% |
| SDA100RT | 5.69% | -0.05 | 0.63% | 2.63% |
| SDB200RT | 3.51% | +0.20 | 1.34% | 11.75% |
| Target | 1.00% | 0.90 | | |

**Rejected for all three.** For H100 and B200 list prices follow the slow trend (better than holding a value) and miss the daily moves. For A100 the replica is worse than holding a value. In validation the picture for B200 was the reverse (holding 0.83%, replica 2.09%), so even the trend result is not stable. Yesterday's value beats the target for H100 and A100 with no knowledge of inputs, so RMSE counts only for a replica that never sees published values, and only with the correlation target.

Panel: 14 providers for H100, 12 for A100, 6 for B200, on-demand **list** prices, one source per provider. These are the "static rate cards" of element 13, so the panel may be the wrong kind of input. A silent source is carried up to 60 days, not the disclosed 30, because our archive has holes of up to 59 days.

## 4. What the published series can identify (training window)

With a fixed panel, Index = sum of w x P + sum of w x a. Three consequences:
- Only the total of the adjustments, one constant, is visible. Single adjustments appear only when a provider enters, leaves or changes weight.
- A weight is visible only when that provider's price changes. A price that never moves cannot be told from the constant.
- Two providers that reprice on the same day cannot be separated.

| | H100 | A100 | B200 |
|---|---|---|---|
| Providers / ever repriced / independent directions (99% of variance) | 14 / 7 / 4 | 12 / 6 / 4 | 6 / 5 / 4 |
| Days on which the index changed | 133 of 213 | 60 of 215 | 175 of 217 |
| Days on or right after an input change | 19 | 65 | 22 |
| Share of the index's daily variance on those days | 22% | 52% | 8% |
| RMSE, equal weights + one constant | 4.84% | 2.94% | 7.84% |
| RMSE, best weights within 0-20% | 3.74% | 1.46% | 5.43% |
| RMSE, any non-negative weights, no cap | 3.29% | 1.36% | 4.78% |
| RMSE, equal weights, constant read afresh every 91 / 28 / 7 days | 3.53 / 1.90 / 0.95% | 1.89 / 1.68 / 1.25% | 7.08 / 3.76 / 1.52% |
| Highest daily correlation possible with 0.01 rounding | 0.98 | 0.92 | 1.00 |

- **No choice of weights reaches 1% with this panel, even in sample.**
- Even an adjustment known perfectly each week leaves A100 and B200 above 1%. The missing piece is inputs, not only the adjustment.
- H100: 12 of 14 weights can take a range at least 0.19 wide, out of 0.20 allowed, with a fit within 5% of the best. They are not identified. Lambda (0.17-0.20) and Together (0.00-0.09) look narrower, but the best fit is itself poor, so these are not estimates of true weights. B200 ranges are narrow for the same bad reason.
- A100: most of the 65 input days come from one noisy provider (Vultr), so the 52% overstates the link.

Repricing events do not leave the expected mark. H100: Hyperstack +33% (07-15) with the index unchanged from the day before to two days after; Lambda +15% (04-06) with the index down 6.4%. Agreeing cases: Verda +23% on B200 (02-14), index +5.6%; Verda +30% on A100 (05-25), index +3.2%. Either the first group is not in the panel, or the panel uses other prices for it.

## 5. Mondays (follow-up to E1)
Move = change from the previous calendar day. Slope = how much of a move is continued (+) or undone (-1 = fully) later, corrected for rounding.

| | H100 | A100 | B200 |
|---|---|---|---|
| Training + validation, 38 Mondays: mean move, Monday / other days | 0.97 / 0.46% | 0.51 / 0.27% | 1.67 / 0.68% |
| Median move | 0.83 / 0.37% | 0.00 / 0.00% | 0.55 / 0.35% |
| Share of days changed | 97 / 58% | 45 / 25% | 89 / 77% |
| Chance of this by luck (permutation) | 0.0002 | 0.019 | 0.002 |
| Slope next day after a Monday move | +0.12 [-0.05, +0.27] | -0.17 [-0.54, -0.01] | +0.02 [-0.01, +0.19] |
| Slope over 6 days | +0.41 [-0.08, +0.84] | +0.09 [-0.25, +0.33] | -0.04 [-0.75, +0.36] |
| Holdout, 11 Mondays: mean move | 0.70 / 0.62% | 0.53 / 0.25% | 0.53 / 0.97% |
| Chance by luck | 0.37 | 0.09 | 0.92 |

- Monday moves **persist**. None of the three series undoes them within a week. The intervals are wide.
- B200's Monday share of variance (64%) comes largely from two days, 03-23 and 03-30.
- The size effect **did not repeat** in the holdout for H100 and B200. With 11 Mondays the test is weak, so this is "not confirmed", not "disproved". H100 still changed on 10 of 11 Mondays, against 77% of other days.
- The three series do not move together on Mondays (rank correlations -0.22 to +0.07). One shared weekly refit that shifts all GPUs at once is therefore unlikely. Separate refits per GPU remain possible.
- Weekends are active (H100 changes on 57% of weekend days), so weekend records piling up for Monday is unlikely.

## 6. Unknowns and competing hypotheses
Ranked by expected cut in tracking error. "Bound" is the best in-sample gain from section 4, not a forecast.

**U1. Which records from which providers** (largest: section 4 shows no other element is sufficient)
- a. Records that can be rented now. The provider mean moves when stock changes, with no list price change. Explains daily moves and fits element 13. Favoured; the needed data starts 2026-11-19.
- b. Partner transaction or contract records. Then public data cannot reproduce daily moves, and only the slow trend is reachable.
- c. List prices of a wider or different panel of small clouds. The dead events in section 4 are evidence against our present panel only.
- d. Marketplace or spot prices drive the days. Tested: the best 1-day correlation among all daily-moving sources, lags 0-7, is 0.21 / 0.28 / 0.14 (H100 / A100 / B200), no better than time-shifted data (p = 0.62 / 0.39 / 0.73). Over 7 days, A100 with Vast.ai gives 0.58 (p = 0.045), one of six tests, so a weak lead only.

**U2. Level and drift of the adjustments** (bound: H100 4.84 to 0.95%, B200 7.84 to 1.52%, if known every week)
- a. Drifts with the mix of tenors and regions in the records.
- b. One constant, stable for months. Leaves 4.84 / 2.94 / 7.84%, so rejected for this panel. **Withdrawn (E8):** the result depends on where weeks start (A100 in-sample 0.79% with Thursday weeks).
- c. A share of the price in practice (a scale). Better on B200 validation only.

**U3. Weekly step**
- a. Refit per GPU, applied on Mondays. Fits persistence and lack of common movement; not confirmed in the holdout.
- b. Some inputs refreshed weekly.
- c. No weekly step; training Mondays were a chance cluster or a practice that ended.

**U4. Weights** (bound: H100 4.84 to 3.74%, A100 2.94 to 1.46%, B200 7.84 to 5.43%)
- a. Equal. b. Between half and one and a half times equal. c. Free within 0-20%.
- On validation c. beat a. on neither H100 (2.56 against 1.98%) nor A100 (2.05 against 1.66%): extra freedom overfits.

**U5. Panel and weight reset dates** (bound: with a new constant each 91 days, H100 3.53%, A100 1.89%, B200 7.08%)
- a. Calendar quarters. b. At provider entry. c. At dates given to clients only.

**U6. Outlier handling.** a. Record dropped. b. Previous value carried. c. Accepted after review. Matters on days above 5% (few).

**U7. Cut-off and lag.** a. Same day. b. Previous day. c. 19:00 against 21:00 UTC. Lag 0 and 1 differ by at most 0.06 points of RMSE; not separable with once-a-day inputs.

## 7. Next test
U1a, in `tasks/03-sd-replica.md`. It starts with a check that needs no index values.

## 8. Commands
`PYTHONPATH=src .venv/bin/python -m cit_replica.sd_weekly` (section 5), `sd_replica` (validation), `sd_identify` (section 4), `sd_drivers` (U1d). The holdout run is `sd_replica.final` with the choices of section 3.

Input file used for every number here: `private/raw/prices.csv` as built on 2026-12-29 at 17:03, SHA-256 a44cc31bbe5173e87a6b04f8d4afc63fc0f4ee07f1240ae0485ae82370d29bc5, 2,014,709 rows. The file was being rebuilt by another task when this was written; a new build may shift the numbers.
