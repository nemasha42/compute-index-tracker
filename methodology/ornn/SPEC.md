# Ornn Compute Price Index (OCPI): calculation spec and open hypotheses

> Review note (EXPERIMENTS.md E8, E10): the 1.9% error floor holds only under the simulated price process, the event-study significance does not survive circular shifts (p=0.106), and the E4 H100 model read the next day's prices.

Written 2026-12-29. Evidence keys in square brackets ([M], [F], ...) are those of `EVIDENCE.md`. No index values appear here; every number is a derived statistic. Build task: `tasks/01-ornn-replica.md`.

**Terms.** Ornn's terms bar automated collection, building a time series, derived indices and reverse engineering ([T]). Whether to go on is the owner's decision (DECISIONS.md, NEEDS_HUMAN.md item 4). Nothing here needs a new visit to Ornn's sites.

**Labels.** DISCLOSED: Ornn or an exchange says it. INFERRED: our data support it, at the strength stated. UNKNOWN: not published; hypotheses are in section 3.

## 1. Where we stand
**Update, later on 2026-12-29 (section 6):** rented Vast.ai prices now give a working replica, not yet on target. Points 2 to 4 below, section 4.5 and the "rejected" note for U6e were written before that input was found.
1. The formula is mostly public. The inputs (Ornn's own trade records) are not, and they matter more than any hidden parameter.
2. No replica built from independent prices works yet. On 87 holdout days the best had an error of 8.65% (H100) and 18.00% (B200). Repeating yesterday's published value gives 5.54% and 2.03%. The target is 1%.
3. About half of the variance of the difference between the May and November 2026 copies (63% for H100, 46% for B200) looks like a daily window moved later by roughly 7 to 11 hours. A move from 4 p.m. to midnight Eastern time (8 hours) fits. This is inferred, not confirmed.
4. One episode in May 2026 suggests that Vast.ai, or a venue sharing its hosts, feeds the B200 index. It is one event found after searching, so it is a lead and not a result.

## 2. Calculation chain

| # | Step | Status | Rule or evidence |
|---|---|---|---|
| 1 | What counts | DISCLOSED | Prices paid under executed on-demand rentals between different parties. No offers, reserved or forward contracts [M] |
| 2 | GPU types | DISCLOSED | H100 SXM, A100 SXM4, B200 and others, one index each [F] |
| 3 | Size | DISCLOSED | No minimum trade size; weight is the GPU count [M] |
| 4 | Hardware checks | Existence DISCLOSED, thresholds UNKNOWN (U9) | Checked at onboarding and clearing; failing machines are suspended, past values stay [M] |
| 5 | Venues and their weights | UNKNOWN (U1) | About 150 providers, unnamed [F]; Hydra Host is a named data partner [HY] |
| 6 | Trades in the hour, or all rentals running in the hour | UNKNOWN (U2) | The method document uses both wordings [M] |
| 7 | Regions | Pooling DISCLOSED, mix UNKNOWN (U5) | One worldwide pool, no fixed regional weights; mostly US volume [F] |
| 8 | Hourly bounds | Rule DISCLOSED, level alpha UNKNOWN (U3) | Volume-weighted quantiles at alpha and 1 - alpha; a quantile is the smallest price whose cumulative share reaches the level; outliers are moved to the bound [M] |
| 9 | Hourly value | DISCLOSED | Sum of GPUs x clamped price / sum of GPUs, over one hour, rounded to 0.001 USD, stamped at the window's close [M] |
| 10 | No usable trades | Rule DISCLOSED, limit UNKNOWN (U8) | Last value carried for a limited number of windows, then suspension [M] |
| 11 | Daily value | DISCLOSED for Ornn's daily print; which rule our copies follow is UNKNOWN (U4) | FAQ: volume-weighted, winsorised, 24 hours to 12:00 AM Eastern [F]. ICE: plain mean of hourly prints [ICE] |
| 12 | Rounding of our copies | INFERRED (strong) | At most two decimals in every row, although the hourly rule states three. Rounding error is well under 1% |
| 13 | Restatement | Policy DISCLOSED, observed changes UNKNOWN (U7) | "Never silently restated" [F], yet copies captured at different dates differ |

Formula for GPU type g and window W, with trades i of price p_i and n_i GPUs:

    F(x)  = sum(n_i for p_i <= x) / sum(n_i)
    lo    = min(x : F(x) >= alpha);   hi = min(x : F(x) >= 1 - alpha)
    I(W)  = sum(n_i * min(max(p_i, lo), hi)) / sum(n_i)

The hourly index uses a one-hour W; the FAQ's daily print uses a 24-hour W. Under U2 (stock), n_i also counts running rentals, not only new ones.

**Corrections to EVIDENCE.md.** (a) Section 4 of that file says the glossary omits winsorisation; the FAQ does state that the daily print is winsorised. (b) The saved `cftc_comment_ornn_0058.pdf` is a 919-byte "403" page, not the letter.

## 3. Hypotheses for each UNKNOWN

Definitions used below. *Copy*: a published history captured at one date ("May", "Nov"). *Change*: one-day log change. *Error*: RMSE of replica/published - 1. Thresholds were set today, before the data they need exist, except where marked "tested".

### U1. Venues and weights
| | Hypothesis | Data | Rejected if |
|---|---|---|---|
| a | Mostly Ornn's own or affiliated market and partner clouds (Hydra Host and similar) | Hydra Host and Ornn-market rental prices, daily, 60+ days | Correlation of changes below 0.2 on 60+ new days, and scaled error no better than a constant |
| b | Mostly large open marketplaces (Vast.ai, RunPod) | Hourly offers with rented status, 60+ days | Same test; or 3+ further venue price shocks over 30% (as in section 4.4) with index moves under 2% |
| c | Broad mix of about 150 small clouds, none dominant | Price lists for 20+ small clouds | A single venue's shock over 30% moves the index over 5% in at least 2 separate events |
| d | A few large customers' invoices dominate, so the mix jumps | Trade records | Not testable from public data. Weak sign: H100 7-day variance ratio of 0.32 in Sep-Nov 2026, meaning most moves reverse |

### U2. New trades or running rentals
| | Hypothesis | Data | Rejected if |
|---|---|---|---|
| a | Flow: only rentals started or cleared in the window | Rented-status snapshots, hourly | After a venue price step, the index passes through less than half of its final response within 2 days |
| b | Stock: every rental running in the window | Same | After a step, over 80% of the final response arrives on the first day |
| c | Hybrid: running rentals re-billed hourly at a floating price | Same, plus billing rules per venue | Fixed-price and floating-price venues show the same speed of response (difference under 0.5 day, 5+ events each) |

### U3. Winsorisation level alpha (symmetric)
| | Hypothesis | Data | Rejected if |
|---|---|---|---|
| a | Small, 2.5% or less | Trade-level prices and GPU counts | Error is worse than the best alpha's by more than 2 standard errors (block bootstrap) on validation and holdout |
| b | About 5% | Same | Same |
| c | 10% or more | Same | Same; or a venue under 10% of volume moves the index by more than its clamped price allows |

Not identifiable today. Effect of alpha compared with none, using listed prices and random weights (a stand-in, not trades):

| alpha | 1% | 2.5% | 5% | 10% | 20% | 25% |
|---|---|---|---|---|---|---|
| H100 | 0.12% | 0.35% | 0.77% | 1.53% | 3.11% | 3.88% |
| B200 | 0.05% | 0.16% | 0.41% | 1.00% | 2.27% | 2.92% |

Unknown venue weights move the same proxy by 9.4% (H100) and 7.5% (B200). So weights come first. If alpha is 5% or less, it matters by less than 1%.

### U4. Hourly to daily, for the series we hold
| | Hypothesis | Data | Rejected if |
|---|---|---|---|
| a | One pooled, volume-weighted, winsorised 24-hour window to midnight Eastern | 30+ days of hourly index values, plus the daily copy | Mean of hourly values matches the daily value within 0.05% on 95% of days while hourly volume varies |
| b | Plain mean of 24 hourly values | Same | Differs from the daily value by more than 0.1% on over 10% of days |
| c | The value at a fixed hour (last print) | Same | No single hour matches within 0.1% on 90% of days |
| d | Any of the above, cut at 4 p.m. Eastern | Same | The best-fitting cut hour, scanned over 0-23, is not 16:00 |

Today: a 24-hour mean of a random walk would give next-day correlation of changes near +0.25. H100 shows about 0 and B200 0.29 (Jul 23 to Nov 26). This does not reject any row, because noise or changes in mix also lower it.

### U5. Regional mix
| | Hypothesis | Data | Rejected if |
|---|---|---|---|
| a | Nearly all US (over 80%) | Regional prices for the same venues, 90+ days, in which regions diverge by 5% or more | Best-fit US share has a 95% interval below 80% |
| b | US majority with a material Europe and Asia share (20-50%) | Same | Interval lies wholly outside 50-80% US |
| c | Mix changes over time, driving moves without price changes | Same, plus trade volumes by region | Fixed weights do as well as monthly weights on holdout (improvement under 5% of error) |

Not testable today: price is confounded with venue. The May 2026 event involved offers located in Japan, so a zero Asian weight would be doubtful if that event is confirmed.

### U6. Relation to open marketplace prices, with lags
| | Hypothesis | Data | Rejected if |
|---|---|---|---|
| a | Moves the same day | Daily venue prices | Lag-0 score is under the 95th percentile of the largest scores from 400 circular shifts. Tested on list and offer prices: rejected for H100 as a detectable effect; B200 shows only the May event |
| b | The index follows by 1-10 days (contracts reprice slowly) | Same | Same bar over lags +1 to +10. Tested: nothing passes |
| c | The index leads list prices (providers adjust lists later) | Same | Same bar over lags -5 to -1. Tested: nothing passes |
| d | Related in level only, through a changing premium | 6+ months of overlap | Ratio to venue price has a monthly spread over 10%. Tested for Vast.ai B200: ratio ran from 1.07 to 1.75, so a stable premium is rejected for it |
| e | Follows *rented* prices, not offers | Hourly rented-status snapshots, 60+ days | Correlation of changes with rented prices no higher than with offers (difference under 0.1) |

### U7. Why copies differ
| | Hypothesis | Data | Rejected if | Today |
|---|---|---|---|---|
| a | The daily window moved later and history was recalculated | Two copies | Weight on the next day's old value has a 95% interval including 0 | Not rejected: 0.30 (0.24-0.41) H100, 0.38 (0.30-0.45) B200 |
| b | Late or corrected trades | Two or more later copies | Differences line up with the next day's move more often than chance | Rejected as the only cause: 45 of 52 (H100), 61 of 73 (B200) |
| c | Bloomberg and Ornn's own feed differ | Both channels on one date | Ornn's own feed also changes between dates, or a series is identical across channels | Disfavoured: A100 identical on 89 of 89 days; [BO] saw changes within one channel |
| d | Alpha, filters or provider set also changed | Two copies, trade data | Nothing is left after the window shift beyond 0.1% | Not rejected: 0.61% (H100) and 2.06% (B200) remain |
| e | Averaging over a longer window | Two copies | New copy is not smoother (variance of changes not lower) | Disfavoured |

Test of row a with independent prices (E43, INFERRED): run on rented Vast.ai prices, the May 2026 copy's daily changes are followed best by a 24-hour window ending 6 to 7 hours before New York midnight (correlation 0.96 H100 and B200; 0.82 and 0.74 at midnight), and the November copy's by a window ending at midnight to 2 hours after (0.95 and 0.95). This holds in each half of the 89 shared days. The reading is that the calculation window moved from about 5-6 p.m. to midnight and the history was recalculated. A change in how the May exporter labelled dates or hours would look the same.

### U8. Carry-forward limit
| | Hypothesis | Data | Rejected if |
|---|---|---|---|
| a | 1-3 hourly windows | Hourly values, 90+ days | A run of 5+ identical values to 0.001 USD appears without suspension |
| b | 4-24 windows | Same | A run over 25, or a suspension after fewer than 4 |
| c | More than 24, so a whole day can repeat | Same | Suspension after 24 or fewer identical windows |

Identical daily values alone do not prove carrying, because copies are rounded to cents.

### U9. Hardware and quality filter
| | Hypothesis | Data | Rejected if |
|---|---|---|---|
| a | Light: any working SXM machine passes | Offers with reliability score and bandwidth | A price series filtered to high scores beats the unfiltered one by over 10% of error on holdout |
| b | Strict: data-centre machines only | Same | Shocks confined to unverified hosts move the index by 2% or more in 2+ events |
| c | Strict, but applied by whole provider | Same, by provider | Adding a machine-level filter improves holdout error by over 10% once providers are selected |

## 4. What was tested today
Scripts were throwaway; the task file asks for a repeatable version. H100 inputs pooled SXM, PCIe and NVL listings by prefix, although the index is SXM only, so the H100 tests should be repeated on SXM.

**4.1 The two copies (89 shared days).** Error between copies: H100 1.01%, B200 2.83%, A100 zero. Writing the November value as a mix of neighbouring May values cuts this to 0.61% and 2.06%. The weight falls on the next day, not the previous one (-0.09 and 0.08, both intervals include 0). In a simulated random walk, an 8-hour later window gives a next-day weight of 0.25-0.34; 4 hours gives 0.10-0.16 and 20 hours 0.82-0.88. H100 fits 8 hours. B200 fits 9-11 hours best; its interval still touches 8.
Limits: the simulation assumes prices move evenly through the day. Third-party quotes made before October 2026 do not settle it (8 quotes: 1.44% error unshifted, 1.30% shifted). A page of 2026-10-29 still says 4 p.m., although its H100 figure equals the November copy.

**4.2 Replica from independent prices.** Fit from 2025-09-24 to 2026-05-31, choose the model on June-August, refit the chosen model on everything to 2026-08-31, then test on 2026-09-01 to 2026-11-26 (87 days):

| | H100 | B200 |
|---|---|---|
| Inputs / models tried | 23 / 30 | 9 / 16 |
| Chosen on validation | Nebius list price, scaled | ridge, penalty 10 |
| Holdout error | 8.65% | 18.00% |
| Holdout correlation of changes | 0.20 | 0.08 |
| Constant (mean to 2026-08-31) error | 27.88% | 47.83% |
| Carry-forward error (baseline, not a replica) | 5.54% | 2.03% |

These holdout days have now been seen and are **spent**. A new claim needs dates after 2026-11-26.

**4.3 Lags.** H100: 336 tests, largest score 2.9 against a chance level of 5.3. B200: 208 tests, 5.4 against 5.5. Nothing passes. The chance level came from only 60 circular shifts, so it is approximate.

**4.4 The May 2026 B200 event.** For three daily snapshots (stamped 9, 10 and 11 May), the Vast.ai offers in our data came only from Japan at 16-30% of the usual price. The usual offer was back on the 12th. The index fell 24% from its 7 May level by the 10th and was within about 3% of it by the 12th. None of the other 17 B200 venue series we track fell. The November copy fell earlier than the May copy, as a later window would.
- For: such short dips over 15% happened in only two or three episodes in 424 days.
- Against: it is one event, found after 208 tests. Without its three largest days the correlation drops from 0.54 to 0.09. Two other Vast.ai sources, covering later dates, do not repeat it. Offers are not trades, and both could share another cause.
- If the link were causal and other prices were steady, those hosts would have been about a third of B200 volume, and alpha would have to be below that share. Treat this as an upper-end guess.

**4.5 Limits from daily snapshots.** One snapshot a day cannot reproduce a 24-hour average. The error is at least about 0.35 of a daily move for a mid-window snapshot and 0.68 for an end-of-window one. With recent daily moves of 5.3% (H100) and 2.1% (B200), that is about 1.9% and 0.7% at best. **H100 cannot reach the 1% target from once-daily inputs.** A wrong 8-hour cut alone costs about 0.40 of a daily move.

## 5. Testable now, and what is missing

| Can be tested now | Needs new data |
|---|---|
| U7 on any further copy of the history | U4, U8: 30-90 days of hourly index values |
| U6 a-d on SXM-only inputs, and price-step event studies (RunPod had several) | U2, U6e, U9: hourly offers with rented status, Vast.ai, Clore and Akash first |
| U1b, U1c with any new venue shock | U1a: Hydra Host or Ornn-market prices |
| Formula code on invented trades | U3, U5: trade-level prices, sizes and regions |

Order by expected gain: (1) hourly marketplace snapshots with rented status; (2) hourly index values, by a route the owner approves; (3) a third dated copy of the daily history; (4) alpha last.

## 6. Working replica (2026-12-29, E25 to E31)

**Input.** 500.farm public Grafana dashboard: hourly 10th, median and 90th percentile price of Vast.ai GPUs, split by rented and verified. Code `src/cit_replica/vast_history.py` (fetch), `vast_holdout.py` (score).

**Rule.** Value for date D = plain mean of the three percentiles of *rented, verified* GPUs, each averaged over the hours of D in New York time. H100 uses H100 SXM. No fitted number.

| Element | Label | Evidence |
|---|---|---|
| Rented, not offered, prices | INFERRED (strong) | Best of 48 variants; for B200 no other fits as well (E25, E31); consistent with U6e |
| Verified hosts | INFERRED (weak for H100) | "All hosts" fits H100 equally well (E31) |
| Window is D's own New York day | INFERRED (moderate) | Survivors are +1h to +3h (B200) and +0h to +11h with 24h or 36h lengths (H100) of 294 windows (E26, E31); matches the publisher's midnight Eastern cut. Weakened by review: the comparison is against the in-sample winner, 9 of 11 H100 survivors are 36h long, B200 excludes offset 0. Assumes the stamp D names the day covered (E45) |
| Three percentiles, near-equal weights | INFERRED (moderate) | 12 of 231 weightings (B200) and 16 of 231 (H100) fit equally well; no single percentile is among them (E31) |
| Vast.ai is Ornn's source | UNKNOWN | It may be one venue, or another may share its hosts |

**Tracking.** Retrospective frozen-rule test, 2026-11-27 to 12-28 (E27, E45; 32 days, short of the 60 in tasks/01, some values already held): H100 error 5.85%, daily-change correlation 0.93; B200 1.06% and 0.68. Target 1% and 0.9: not met. B200's lower correlation is a calm market with smaller misses than usual; H100's daily misses nearly tripled (E30).

**Transfer (E34).** The unchanged rule on series it was not built on, days 11-27 to 12-28: H200 error 4.94%, correlation 0.81; A100 (SXM4) 2.31% and 0.81. Those days are now seen for all four series.

**Identifiability (development days, E31).** A setting fits equally well when the 95% block-bootstrap interval of its extra squared error includes zero; each has one fitted scale. Command `python -m cit_replica.vast_identify`.

| Grid | H100 | B200 |
|---|---|---|
| 48 named variants | 2 | 1 |
| 231 percentile weightings | 16 | 12 |
| 294 timing windows | 11 | 3 |

**Not explained.** H100 runs 5 to 8% below the rule from August 2026; trimming the expensive tail does not explain it, and a mix with PCIe cards helps a little (E29, held for testing on days from 2026-12-29).

## 7. Upper-tail weighting from mid-2026 (2026-12-30, E60, E61)

Code `src/cit_replica/vast_power.py` (score on days to 11-26), `vast_forward.py` (frozen forward test).

**What is seen (INFERRED, retrospective).** The section 6 rule drifts on H100 from about August 2026. Giving the expensive percentile less influence removes most of the drift, on H100 and H200. Daily error against the published H100 value from August: 5.46% with the plain mean, 2.45% with the square-root power mean. Before August the plain mean is better (1.55% against 2.84%).

**Label: UNKNOWN.** The data do not say how Ornn down-weights the tail. These fit about as well from August (review, gpt-6.3-astra):

| Variant | H100 | H200 | B200 |
|---|---|---|---|
| Square-root power mean | 2.45% | 2.87% (from 09-30) | worse than plain |
| Weights 25/50/25 | 2.62% | 2.47% | 1.92% (plain 2.65%) |
| Plain mean times 0.95 | 2.58% | 3.80% | not tried |

| Hypothesis for the tail | Status | Would be rejected if |
|---|---|---|
| Power mean with exponent below 1 | open | The 25/50/25 rule beats it on 30+ days from 2026-12-30 |
| Fixed middle-heavy weights | open | The square-root rule beats it on the same days, or it loses to the plain mean |
| Level shift from a change in venue mix (constant multiplier) | open | A rule that reshapes the tail keeps beating a scaled plain mean on new days |
| Cap on the top price (at a multiple of the median or of the previous value) | rejected | Daily-change correlation 0.45 to 0.56 in E61 |

**Transfer to A100 (E63).** From August the square-root mean is worse than the plain mean (3.44% against 3.13%); 25/50/25 is better (2.62%). This counts against the power-mean hypothesis.

**Date of change: UNKNOWN.** 15 August fits H100 best, but the older H200 copy prefers 14 July, 14 August ties, and about 192 hours of input are missing near 09-01 to 09-08. Ornn's change log shows no method change. B200 shows no step.

**Status.** Target (1%, 0.9) not met. Both variants are frozen and are judged only on days from 2026-12-30.
