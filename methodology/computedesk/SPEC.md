# Compute Desk GPU rental indices: specification (draft 1, 2026-12-29)

> Review note (EXPERIMENTS.md E8, E10): the cap reference and window length are less identified than stated below, and the first Track 1 results chose vendors using later data.

Covers DESKH100, DESKH200, DESKB200, DESKB300. Sources: [EVIDENCE.md](EVIDENCE.md) (section numbers below refer to it).
- **DISCLOSED**: stated by the publisher or calculator.
- **INFERRED**: not stated; supported by our own test (T numbers, section 3).
- **UNKNOWN**: not stated and not yet tested well enough; competing hypotheses in section 4.

No index values appear here. Tests: `.venv/bin/python -m cit_replica.desk_diagnostics` (prints derived statistics only).

## 1. In short
The last two steps of the calculation (cap, then smoothing) are disclosed, and our tests confirm them to the fourth decimal. They can be undone exactly. So for each day we know the index **before smoothing**, to about 0.01%, without knowing any input. What is missing is how that one daily number is made: which vendors, which trades, which weights. One number a day cannot settle that alone. It needs input prices.

## 2. Calculation chain

For one index on publication day t:

| Step | Rule | Status |
|---|---|---|
| 0. Product | US price of a one-year reserved rental, USD per GPU-hour, reference variant per index | DISCLOSED (2) |
| 0a. Calendar | 16:30 New York, US business days, GX holiday calendar | DISCLOSED (2, 6) |
| 0b. Time step | One step per publication day. A weekend or holiday is not several steps | INFERRED (T3) |
| 1. List inputs | Live list prices of approved neoclouds, collected daily; hyperscalers and their resold capacity excluded; US or no region | DISCLOSED (3) |
| 1a. Vendor list | | UNKNOWN U1 |
| 1b. Which list prices count (reserved only, or on-demand converted) | | UNKNOWN U2 |
| 1c. Outlier screen on list prices | Exists. Rule not stated | UNKNOWN U3 |
| 2. Trade inputs | Completed trades from unnamed data partners; brokers are a favoured source (CTO interview 2026-09-30, EVIDENCE.md); a trading principal's data alone is not enough; affiliates excluded | DISCLOSED (3) |
| 2a. Who supplies the trades, how many | | UNKNOWN U4 |
| 3. Conversion to the reference variant | Exists for lists and trades. Factors not stated | UNKNOWN U5 |
| 3a. Conversion of trade terms to one year | Exists. Curve not stated | UNKNOWN U6 |
| 4. Vendor price m(v,t) | Median of the vendor's prices | DISCLOSED (4) |
| 5. List leg L(t) = sum of a(v) m(v,t) | Vendor-weighted average; one vendor's influence is limited; carried at most 7 days | DISCLOSED (3, 4) |
| 5a. Weights a(v) and the limit | | UNKNOWN U7 |
| 6. Trade leg T(t) = sum of c(i) x(i) | Trades of the trailing 14 days, at least 2, else carried at most 60 days | DISCLOSED (4) |
| 6a. Window edge | A trade counts for 14 calendar days including its own, and is gone on the 14th day after. Same as 10 publication days in a normal fortnight | INFERRED (T5) |
| 6b. "Competitiveness" weights c(i) | | UNKNOWN U8 |
| 7. Blend B(t) = w(t) T(t) + (1 - w(t)) L(t) | w from 10% up to 35% (H100), 30% (H200), 40% (B200), 25% (B300), rising with the number of trades | DISCLOSED (4) |
| 7a. The function w(number of trades) | | UNKNOWN U9 |
| 8. Cap: C(t) = B(t) held within 10% of the day before | | DISCLOSED (4) |
| 8a. "The day before" means the previous capped blend C(t-1), not the published value | | INFERRED (T3) |
| 8b. After a capped day: compare with C(t-1) or with the uncapped B(t-1) | | UNKNOWN U10 |
| 9. Smoothing: P(t) = 0.3 C(t) + 0.7 P(t-1) | | DISCLOSED (4), confirmed (T2, T3) |
| 10. Rounding | To 0.0001. The public data feed cuts to cents, always downwards | DISCLOSED (4); cut INFERRED (T1) |
| 11. Both carry limits exhausted | | UNKNOWN U11 |
| 12. Earlier versions and calculated-back history | H100 versions 1 to 3; the others start 2026-11-11 | DISCLOSED (5) |
| 12a. Whether old values were calculated with today's rules | | UNKNOWN U12 |

**Undoing the last steps.** C(t) = (P(t) - 0.7 P(t-1)) / 0.3. With four-decimal values the largest reading error of C is 0.0003 USD (about 0.01%). With the public cents it is about 0.03 USD (roughly 0.5% to 1%). On days when the cap does not bind, C = B. Replicas should therefore be fitted to C, not to P.

## 3. Tests run on 2026-12-29

Data: 4-decimal student copy of a Bloomberg export, 2025-09-02 to 2026-11-30, 309 to 310 days (H100, H200, B200); public feed in cents, 2025-11-14 to 2026-12-28 (all four). `dC` is the daily change of C.

| Test | Question | Result | Verdict |
|---|---|---|---|
| T1 | Do two copies agree? Is the feed rounded or cut? | Cutting matches 769 of 769 shared days; rounding matches 391 | Cut. No restatement seen between the copies |
| T2 | Is 30% on today or on yesterday? | With 30% on today the largest daily change of C is exactly 10.00% (H100 and H200) and 8.9% (B200), with no day above. With 70% on today the largest are 4.6%, 3.9%, 4.1%: the cap would never have been reached. With 25% on today, 7, 3 and 2 days break the cap | 30% on today. The reverse is rejected |
| T2 | Exact repeats of C (H100, H200, B200) | 30% on today: 9, 16, 4 days against 2.8, 3.4, 3.1 expected by chance. 70%: 3, 4, 3 against 1.9, 2.2, 1.5 | Supports 30% for H100 and H200; B200 no evidence |
| T3 | Do cap days fix the weight? | Four days sit at 10% within reading error (H100 2026-03-02, 2026-05-06, 2026-09-29; H200 2026-05-26). Each allows only weights near 0.30; together 0.2995 to 0.3003 | Weight is 0.30 |
| T3 | Is the cap measured from the published value? | On these days C differs from P(t-1) by -3.1%, +8.2%, +11.4%, -6.3%, not 10%. H100 exceeds 10.1% on 5 days | Rejected |
| T3 | Do weekends count as extra steps? | Two of the four cap days follow gaps of 3 and 4 days and fit a single step | Rejected |
| T4 | Does the cap hold on data not used above? | December 2026: largest 9.1% (H100), 8.2% (H200), 5.2% (B200). B300, whole history: no day clearly above | Holds. Weak for B300: cents only |
| T5 | Does a trade leaving the 14-day window leave a trace? | Correlation of dC with dC 10 publication days earlier: -0.17, -0.12, -0.13; mean -0.138, one-sided p = 0.0002, the lowest of all lags from 2 to 40. Lags 9, 11 and 14: +0.03, +0.06, -0.04. First half of the sample -0.08 (p = 0.06), second half -0.18 (p = 0.001) | Window confirmed; a window of 14 publication days, or one day longer, is not supported |
| T6 | Are lists refreshed weekly? | Size of dC does not differ by weekday (p = 0.68, 0.61, 0.66); lag 5: -0.05, +0.11, -0.04 | No sign of a fixed weekly refresh |
| T7 | When does C stand still? | Up to 2025-12-31: 8, 14, 2 days (chance 0.9, 1.4, 1.0). From 2026-01-01: 1, 2, 2 (chance 1.9, 2.0, 2.2) | In late 2025 H100 and H200 inputs were often unchanged from day to day; not since |
| T8 | Do daily changes reverse the next day? | Correlation of dC with the day before: -0.31 (H100), -0.21 (H200), -0.01 (B200). If all from one-day blips, they are 61%, 42% and 2% of the variance | See U3 |
| T9 | Do the indices move together, or one ahead of another? | Same-day correlations from -0.06 to +0.17; no lag from -10 to +10 passes the 95% limit for any pair. Five-day changes: -0.13 to +0.28 | No lead or lag found. Common-factor share is small |
| T11 | Do neocloud on-demand list changes move C? | Same direction the same day: 23 of 46 (H100), 22 of 38 (H200), 27 of 45 (B200). No better at lags 1 and 2, nor at lag -1 | No link found. Preliminary: raw table still growing, few vendors |
| T12 | Is there a break at H100 version dates? | Size of dC, percentile of all days: 24 (2025-10-09), 96 (2026-10-13), 19 (2026-11-03) | Possible break on 2026-10-13; one day proves nothing |

**What T5 and T8 suggest (weak).** If trades arrive independently, about 24% to 34% of the variance of dC is trades entering and leaving the window. The trade weight is at most 30% to 40%, so the trade leg itself must move by some 2% to 5% on a typical day. That needs few trades: if single trades differ by 20% and one enters and one leaves daily, about 6 to 12 in the window. Next-day reversals cannot come from a trade ageing out, because a trade stays 14 days. They point to the list side, to screening, or to trades being corrected.

## 4. Hypotheses for each UNKNOWN

Common rules. "Fit" means the free-running replica of `tasks/02-desk-replica.md`, compared on C. A hypothesis is **rejected** when its holdout RMSE is more than 10% (relative) above the best rival's and the paired block-bootstrap 95% interval of the difference excludes zero, unless a sharper test is given. "Vendor event": a day on which exactly one candidate vendor changes its price.

### U1. Vendor list
| | Hypothesis | Rejected if |
|---|---|---|
| a | About ten US neoclouds with public prices (the count Compute Desk gave for B200) | the best set of 8 to 12 public vendors leaves holdout RMSE of C above 3% |
| b | A small core of 3 to 5 vendors | over 20 or more vendor events outside the core, mean dC in the event's direction is above zero at the 5% level |
| c | Mostly vendors whose reserved prices are by quotation, not public | the public-vendor replica reaches RMSE of 1% or less with correlation of dC of 0.9 or more |

### U2. Which list prices count
| | Hypothesis | Rejected if |
|---|---|---|
| a | One-year reserved prices only | dC responds to on-demand changes at vendors whose reserved price did not change (mean response / size above 0.02, p < 0.05, 20 or more events) |
| b | On-demand prices times one fixed discount | the ratio of C to the on-demand vendor mean moves by more than 10% over the fit period with no vendor change |
| c | All terms, each converted to one year | adding 1-, 3- and 36-month prices to (a) does not lower holdout RMSE by 10% |

T11 is mild evidence against (b).

### U3. Outlier screen, and what causes next-day reversals
| | Hypothesis | Rejected if |
|---|---|---|
| a | Fixed distance from the cross-vendor median (for example 3 median deviations) | with the real vendor table, simulated correlation of dC at lag 1 is outside -0.31 +/- 0.11 (H100) or -0.21 +/- 0.11 (H200) |
| b | Fixed percentage band around the vendor's own previous price | after a vendor change above the band C responds the same day, in 5 or more such events |
| c | No statistical reversal rule: vendors drop out for a day because only live listings count | reversal days do not coincide with a listing gap more often than other days (Fisher test p > 0.05 with 30 or more reversal days) |
| d | Trades corrected or withdrawn after entry | T built from the token-only trade feed shows no next-day revisions |

### U4. Source and number of trades
| | Hypothesis | Rejected if |
|---|---|---|
| a | Compute Desk's own deal platform only | trades in the feed exceed what the platform reports, or T5 vanishes when platform trades are removed |
| b | Invoices from partner neoclouds, many small trades | the effective number of trades implied by T5 stays below 15 for all indices once real price dispersion is known |
| c | A few large deals dominate | dC on the 5 days after publicly announced deals of 500 or more GPUs is not larger in size than on other days (rank test p > 0.05, 15 or more deals) |

### U5. Conversion to the reference variant
| | Hypothesis | Rejected if |
|---|---|---|
| a | Fixed factors from published performance figures | fitted factor for PCIe against SXM differs from the performance ratio by more than 10% (95% interval) |
| b | Factors from observed price ratios, updated over time | a constant factor fits the second half of the fit period as well as the first (RMSE within 5%) |
| c | No real adjustment: variants enter near 1.0 | fitted factors have 95% intervals excluding 0.97 to 1.03 |

### U6. Conversion of trade terms to one year
| | Hypothesis | Rejected if |
|---|---|---|
| a | Fixed percentage per year of term | residuals against term show curvature (quadratic term p < 0.05, 50 or more trades) |
| b | Curve fitted to current list prices by term | converted prices do not shift when list term spreads shift by 5% or more |
| c | Only trades near one year are used (for example 6 to 18 months) | feed trades outside that range improve holdout RMSE of C by 10% |

### U7. Vendor weights and the single-vendor limit
| | Hypothesis | Rejected if |
|---|---|---|
| a | Equal weights | across vendor events, response / size differs between vendors (heterogeneity test p < 0.05) |
| b | Weights by size (GPUs or listings), with a cap | fitted weights have rank correlation below 0.3 with public fleet size |
| c | Weights by reliability or by an expert score, constant for months | weights re-estimated by quarter differ by more than their 95% intervals |

A vendor event shows a(v)(1 - w) directly. For a vendor with a 10% weight and a 10% price change, the expected dC is about 0.8%, against daily noise in dC of about 3.0% (H100), 2.5% (H200) and 1.9% (B200). A clear reading (two standard errors) needs about 55, 41 and 23 such events. Joint fitting on all days needs fewer.

### U8. "Competitiveness" weights of trades
| | Hypothesis | Rejected if |
|---|---|---|
| a | More weight to lower prices | T built this way is not below the plain mean on at least 60% of days, or fits worse than equal weights |
| b | More weight to trades with more bidders or quotes | no such field exists in the trade feed or its documentation |
| c | Weight by GPU-hours | T weighted by GPU-hours fits worse than equal weights |
| d | More weight to recent trades | correlation of dC at lag 10 equals that of equal weights in simulation (-0.5 times the trade share). Fading weights shrink the echo |

The clear echo in T5 speaks against strong fading under (d).

### U9. Trade weight w as a function of the number of trades n
| | Hypothesis | Rejected if |
|---|---|---|
| a | Straight line from the minimum at 2 trades to the maximum at some N | rival has AIC lower by 10 or more on the fit period |
| b | Steps (for example 2-4, 5-9, 10 or more) | w solved from C, L and T takes more than 6 separate values, beyond error |
| c | n / (n + k), limited to the disclosed range | as (a) |

w and T enter only through w(T - L). Without trade data, a large w with a small gap fits as well as a small w with a large gap.

### U10. Reference after a capped day
| | Hypothesis | Rejected if |
|---|---|---|
| a | Previous capped blend | the day after a cap shows a change above 10% of C |
| b | Previous uncapped blend | two cap days in a row both sit at exactly 10% while the inputs jumped only once |
| c | Limit is lifted or reviewed by hand after a cap day | the day after a cap is itself at the cap with inputs still far away |

After the four known cap days the next changes were +1.0%, -4.0%, +4.4% and +2.0%. This decides nothing. Effect on tracking is small: 4 days in about 925.

### U11. Both carry limits exhausted
| | Hypothesis | Rejected if |
|---|---|---|
| a | Only the live leg is used, at 100% | C does not jump to L on day 61 without trades |
| b | Last value repeated | C changes on such a day |
| c | No publication | a value is published on such a day |

Has probably never happened. Lowest priority.

### U12. Old history and versions
| | Hypothesis | Rejected if |
|---|---|---|
| a | Whole history recalculated with the current version | H100 values captured before 2026-10-13 differ from today's on no day |
| b | Values kept as first published, method changed on the version dates | such captures differ on any day |
| c | Values before live publication recalculated, later ones kept | captures differ only before the live date |

Cap and smoothing hold from 2026-03 to 2026-09, before versions 2 and 3, so these two steps are not new in October 2026, or the history was recalculated.

## 5. What can and cannot be identified
- **From published values alone:** smoothing weight, cap, cap reference, window length, time step. Smoothing weight, cap and time step are settled; the exact 14-day boundary and the cap reference are not (E8).
- **Not from published values alone:** L, T and w. There is one equation a day and at least three unknowns.
- **Vendor weights** can only be learned from days when vendors change prices differently. While lists stand still, only the total is visible, and conversion factors cannot be told apart from vendor weights.
- **Best next data, in order:** (1) daily one-year reserved prices of neoclouds, collected from now on, with a record of which were live at 16:30 New York; (2) the aggregated trade feed (needs a token), which would fix T, w and the echo; (3) four-decimal values for December 2026 and for all of B300; (4) H100 captures before 2026-10-13.

## 6. Limits
- The 4-decimal history is a student's copy of licensed data. It matches the public feed on every shared day.
- The whole sample was used to check disclosed steps. Those steps have no fitted parameters, but the period is no longer unseen for them.
- About 40 statistics were computed. T5 was predicted from the disclosed 14-day rule before looking; T7 and T8 were not predicted and need confirming on new data.
- GX's terms forbid analysing or reverse-engineering its data (EVIDENCE 11). Whether to continue is the owner's decision.
