# Experiments
## E1 (2026-12-29): which weekdays does each series change on?
Command: `.venv/bin/python src/cit_replica/patterns.py`. Data: long daily export (Bloomberg values copied by a student repository; private).
Hypothesis: a daily index from daily inputs changes about equally often on every weekday.
Result since 2025-12-15:
- Rejected for Silicon Data H100: changes on 48/50 Mondays (96%) against 57-66% on other days. A100: 46% Mondays against 18-31%.
- Ornn H100 and B200 and Silicon Data B200: no clear weekday effect on the same scale.
- Compute Desk: business days only, changes nearly every day.
Reading: something in Silicon Data H100 and A100 updates weekly (an input refreshed for Mondays, weekend records arriving together, or a weekly refit). Not yet separated.
Next: compare Monday move sizes with other days; check whether Friday-to-Monday moves reverse.
## E2 (2026-12-29): Ornn from independent public price inputs
Hypothesis: a replica from marketplace and list prices tracks OCPI. Holdout 2026-09-01 to 11-26.
Result (rejected so far): best replica RMSE H100 8.65%, B200 18.00%; daily-change correlation 0.20 and 0.08. Carry-forward baseline RMSE 5.54% and 2.03%.
Caveats: H100 inputs mixed SXM, PCIe and NVL while the index is SXM only. This holdout is now used up; a pass needs dates from 11-27 onward.
Also: a daily window shifted about 7-11 hours later explains 63% (H100) and 46% (B200) of the variance between the two history copies (inferred, not confirmed). Once-daily price snapshots cannot reach 1% on H100 (estimated floor about 1.9%).
Scripts were temporary; to be reproduced under tasks/01.

## E3: Compute Desk cap and smoothing (2026-12-29)
From published values, today's weight in the smoothing is pinned to 0.2995-0.3003 by four days at exactly the 10% cap, confirming 30/70. Changes 10 publication days apart are negatively correlated (-0.12 to -0.17, pooled p<0.001), consistent with the disclosed 14-day window. No link to weekday or on-demand list changes found (preliminary). Baselines from 2026-08-01, RMSE H100/H200/B200/B300: yesterday's value 0.99/0.76/0.75/1.35%; held flat 4.9/6.4/10.5/20.7%. No input replica yet.

## E4: Ornn replica rebuilt as scripts, wider scan (2026-12-29)
Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.ornn_run`. 87 previously viewed days (no fresh holdout). Hypothesis: price-input replica beats carry-forward. Rejected: H100 (SXM only) RMSE 10.94%, daily-change correlation -0.02; B200 25.53%, -0.06; carry-forward 5.54% and 2.03%. Pooled H100 rerun 8.51% (E2 said 8.65%). E2's B200 18.00% was not reproduced (its scripts were discarded; this scan tried 120 settings against 16). Built by Codex.

## E5: publisher's free Ornn history against held copies (2026-12-29)
data.ornn.com public-index feed (no key), 2026-09-30 to 12-28, five GPUs. Against the Bloomberg-derived copy on the same dates: H100 RMSE 0.00% (58 days), B200 0.00% (58). Against private/values/ornn.csv: 0.09% and 0.08%. So the feed is the same series, dated by its UTC timestamp, settled 12:00 AM ET (page text). Days 2026-11-27 to 12-28 are a fresh Ornn holdout: score once, never tune on them.

## E6: Silicon Data from neocloud list prices (2026-12-29)
Spec: methodology/silicondata/SPEC.md. Rejected. Holdout 2026-09-16 to 11-30 (now spent): replica RMSE H100/A100/B200 3.31/5.69/3.51%, daily-change correlation +0.08/-0.05/+0.20; carry-forward 0.89/0.63/1.34%. No non-negative weights reach 1% even in sample. Monday moves persist; their larger size was not confirmed on the holdout for H100 and B200. Inputs: private/raw/prices.first-build.csv.

### E7. U1a input frequency, 2026-11-19 through 2026-12-28
Run PYTHONPATH=src .venv/bin/python -m cit_replica.sd_records. Working provider classifications in sd_records.py. Daily stock means available at least once. Minimum five providers after carry. Consecutive valid days only, unrounded relative changes above 1e-12.

|Panel|GPU|Rentable changed|Median absolute move|All changed|All median absolute move|
|---|---|---|---|---|---|
|A|H100|38/38|0.368%|38/38|0.098%|
|A|A100|38/38|0.633%|38/38|0.271%|
|A|B200|insufficient providers|undefined|27/30|0.897%|
|B|H100|38/38|1.463%|38/38|0.684%|
|B|A100|38/38|0.787%|38/38|0.536%|
|B|B200|38/38|1.923%|38/38|1.508%|

Training frequencies 62%, 28%, 81% respectively. Only A H100 approaches its typical 0.4–0.8% move. A100 exceeds zero and B B200 exceeds 0.4–0.6%. Both filters move frequently. U1a survives the low-frequency rule. SkyPilot provider catalog sample (USD/GPU-hour, United first, one GPU) Hyperstack A100-80GB-PCIE Nov 20 1.35 vs 1.35, RunPod A100-80GB-SXM Nov 19 2.19 vs 1.79 (+0.40). Region unspecified and RunPod excluded. No published observations loaded.

## E7: Compute Desk replica from on-demand substitute quotes (2026-12-29)
2026-12-29T17:21:41.372061+00:00 Desk Track 1 opening DESKH100 ['U2b-U7a-U9?', 'U2b-U7c-U9?'] selected U2b-U7a-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T17:21:42.590296+00:00 Desk Track 1 opening DESKH200 ['U2b-U7a-U9?', 'U2b-U7c-U9?'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T17:21:43.374262+00:00 Desk Track 1 opening DESKB200 ['U2b-U7a-U9?', 'U2b-U7c-U9?'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

First Desk openings superseded. Median preceded conversion on mixed variants. Selected P errors H100 16.07%, H200 6.06%, B200 5.95%. Repeat with conversion first, identical search, splits and selection rule. Repeated holdout is no longer blind.

2026-12-29T17:22:20.025179+00:00 Desk Track 1 opening DESKH100 ['U2b-U7a-U9?', 'U2b-U7c-U9?'] selected U2b-U7a-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T17:22:21.641965+00:00 Desk Track 1 opening DESKH200 ['U2b-U7a-U9?', 'U2b-U7c-U9?'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T17:22:22.530781+00:00 Desk Track 1 opening DESKB200 ['U2b-U7a-U9?', 'U2b-U7c-U9?'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

Corrected Desk Track 1. Hypothesis U2b, equal vs constant fitted weights. Four expanding validation blocks on C selected equal H100 and fitted H200/B200. Free P RMSE respectively 17.71%, 6.06%, 5.95%. All failed. See private/results/desk_1_2026-12-29.csv for both sets, intervals and version splits. Ten simulated vendor weights recovered with maximum absolute error 5.64e-11.

## E8: top-tier adversarial review of the three replicas (gpt-6.3-astra, 2026-12-29)
Reviewer's reruns, not yet re-checked by us. No replica demonstrated.
- Desk: vendor panel was chosen on the whole fit period, leaking into validation. Rebuilt per fold, H100 choice reverses (validation RMSE fitted 9.68% vs equal 12.85%; H200 8.99 vs 10.61; B200 6.24 vs 7.43). Quotes used up to 684 days old.
- Ornn: the selected H100 model reads the next day's snapshot (lag -1). The replica moved on 2 of 87 days.
- Silicon Data: panel filled up to 60 days back from a future price. Without it holdout RMSE H100/A100/B200 3.06/6.05/3.50% (was 3.31/5.69/3.51); conclusion unchanged.
- Claims withdrawn as too strong: Ornn 1.9% error floor (holds only under the simulated process); Ornn event study p=0.032 (0.106 with circular shifts); Silicon Data weekly-adjustment rejection (with Thursday weeks A100 in-sample 0.79%); Desk cap and window identification.

2026-12-29T17:30:20.772497+00:00 Desk Track 1 opening DESKH100 ['U2b-U7a-U9?', 'U2b-U7c-U9?', 'U2b-U7a-U9?-30d', 'U2b-U7c-U9?-30d'] selected U2b-U7c-U9?, including all version slices. Inputs {}

## E9: Silicon Data from offer records, development window only (2026-12-29)
`PYTHONPATH=src .venv/bin/python -m cit_replica.sd_offers`; values in private/results/task05.md. 2026-11-19 to 11-30, neoclouds with own hardware, one level constant per series and variant fitted on the same window (in-sample). 10 daily changes: nothing is established.
- H100, stock-share weighted average price (V3): correlation +0.51, median daily move 0.75%, RMSE 2.27%. List prices (V1): -0.02, 0.02%, 0.73%. Last value held: RMSE 0.58%.
- H100 matched offers: -0.37, RMSE 0.80%. Hardware/size adjustment made every H100 result worse.
- A100: published value did not move, correlation undefined. B200: too few providers.
Reading: stock weighting is the first input that moves about as much as the H100 index. Not yet evidence of reproduction.
Frozen for a later single test: V3, unadjusted, H100, constant -> as fitted here; score once on 2026-12-01 to 2027-01-09 or later (40 days), nothing tuned on it.

## E10: reruns after fixing the review's flaws (tasks/04, 2026-12-29)
Already-viewed windows only; values in private/results/task04.md. RMSE H100/A100/B200 Silicon Data 3.06/6.05/3.50%, correlation +0.09/-0.05/+0.21. Desk H100/H200/B200 10.31/6.08/6.09% (H100 was 17.71%: fitted weights now chosen), correlation -0.00/+0.19/+0.03. Ornn H100 6.38% on 38 days (the 10.94% was on 87 days, not comparable), B200 25.55%. No target met.

## E11: can stock weighting be tested on a longer history? (2026-12-29)
Hypothesis: a held source carries neocloud stock status before December. Checked H100, A100, B200 on-demand. hf_afhubbard (258 days, 480 snapshots): every row marked available; own-hardware clouds' row counts changed 0 to 10 times in 258 days, so it does not track stock. Only marketplaces (RunPod, Vast.ai, Lium, excluded by the publisher) changed counts often (23 to 162 times). hf_gpurentalprices (from 2026-09-20): no in-stock/out-of-stock flag for any major neocloud (Lambda, Nebius, Verda, Crusoe, Hyperstack). Rejected: no held source extends the E9 test before 2026-11-19. Also seen: Verda's mean price moved on 47 to 53 of 255 days at unchanged row counts.

## E12: does stock at Hyperstack and Scaleway explain SDH100RT moves? (2026-12-29)
Hypothesis: weighting provider list prices by daily in-stock share gives a positive daily-change correlation. Data: gpu.compare hourly stock, 2026-09-16 to 11-30 (spent holdout, used for development), 75 changes. Result (`python -m cit_replica.sd_stock`): H100 unweighted +0.07, stock weighted +0.08; A100 -0.02 vs -0.10; B200 +0.14 vs +0.15; no stock share alone above +0.17. Rejected for these providers. It does not reject stock weighting itself: only 1 or 2 of the providers have stock history. E9's +0.51 (10 changes, all offers with stock) stays untested on longer data.

## E13: does a weekly one-year reserved median drive Compute Desk? (2026-12-29)
Hypothesis: the weekly 12-month median of GetDeploying (CC BY 4.0; provider mix changes, hyperscalers cannot be removed), smoothed 0.3/0.7, tracks DESK. One level factor fitted before 2026-08-01, scored on 82 days of Aug to Nov (spent holdout, development use). Using only weeks already finished: H100 RMSE 8.3%, daily-change correlation +0.17; H200 12.3%, +0.14; B200 14.7%, -0.21. Using the week that is still running gives H100 +0.42 and B200 +0.40; that reads up to six days ahead, so it is not counted. Rejected as a replica input. Lead for later: daily reserved quotes might carry signal that a weekly median loses.

## E14: do executed Akash leases reproduce Ornn H100? (2026-12-29)
Hypothesis: the price of H100 SXM leases newly opened on Akash (on-chain, completed deals) tracks OCPI H100. Data: 2,303 non-trial lease rows, Ornn published values 2026-08-01 to 11-26 (spent window, development use; 11-27 on not read). GPU-weighted mean or median over the last 1, 3, 7 or 14 days, one level factor. Result (`PYTHONPATH=src .venv/bin/python -m cit_replica.ornn_akash`): best RMSE 10.01% (14-day mean) on 118 days, worse than a constant (7.79%); level fitted before 10-01 and scored after, 11.87% against 10.17%; daily-change correlation -0.11 to +0.04. Rejected: Akash prices are not a usable Ornn input.

## E15: does a flexible model of the held price changes follow the indexes? (2026-12-29)
Ridge regression of each published daily change on changes of every held price series and row count for the GPU (135 to 323), same step and the day before; 6 contiguous folds, best of 8 settings; development dates only. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.ceiling`. Out-of-fold correlation (95th percentile of shifted placebos; planted additive control, true about 0.71), with Desk now on its own publication days:

| Index | Changes | Found | Placebo 95th | Control |
|---|---|---|---|---|
| SDH100RT | 342 | +0.06 | +0.14 | +0.63 |
| SDA100RT | 343 | +0.07 | +0.16 | +0.66 |
| SDB200RT | 344 | +0.01 | +0.13 | +0.66 |
| DESKH100 | 236 | +0.05 | +0.18 | +0.58 |
| DESKH200 | 235 | -0.03 | +0.17 | +0.53 |
| DESKB200 | 235 | +0.30 | +0.16 | +0.62 |
| ORNNH100 | 346 | +0.22 | +0.16 | +0.59 |
| ORNNB200 | 346 | +0.14 | +0.14 | +0.64 |

Result: this predictor does not replicate any index. **It does not show that the data are insufficient.** The Codex top-tier review (private/codex/07-review-e15.jsonl) built noiseless indexes from held H100 records (equal-weight, row-weighted and median provider rules) and this method scored them 0.06 to 0.14, no better than chance, because it uses price changes and loses levels and providers entering or leaving. Other flaws it found: folds train on later dates and select columns on the whole sample (walk-forward: DESKB200 0.02, ORNNH100 0.15, ORNNB200 0.08); no intraday cutoff (before 21:00 UTC alone moved SDH100RT from 0.09 to 0.13); no lags past one day; stock history and Akash leases left out. Claim withdrawn: whether data or the calculation model binds is unresolved.

## E16: can a fixed weighted average of held list prices follow the indexes, even with weights picked in hindsight? (2026-12-29)
Hypothesis: one of these rules reaches change correlation 0.9. Rule: mean, median or lowest on-demand list price per provider and day, carried 30 days, averaged over providers present with fixed weights capped near 20%. Weights are fitted to the published changes themselves (in-sample, best of 24 starts), so each figure is flattering. "Panel" is one source per neocloud; "wide" counts every source and provider pair (94 to 202 members, far more free weights, more flattering still). Same day and one-day lag. Development dates to 2026-11-30. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.rules`.

Check: an index planted with random weights of the same rule was recovered at 1.00 in every run.

| Index | Panel best | Wide best | Wide best without Monday steps |
|---|---|---|---|
| SDH100RT | 0.15 | 0.48 | 0.51 |
| SDA100RT | 0.29 | 0.45 | 0.51 |
| SDB200RT | 0.06 | 0.35 | 0.53 |
| DESKH100 | 0.15 | 0.50 | 0.52 |
| DESKH200 | 0.12 | 0.36 | 0.37 |
| DESKB200 | 0.10 | 0.42 | 0.51 |

Result: rejected for every run; nothing reaches 0.9 (highest 0.53). Lowest tracking error after fitting a constant offset was 3.5% (SDA100RT, wide); weights were fitted to correlation, not to tracking error, so this column is not a floor.

Does not cover: weights that change over time, level adjustments or recalibration, stock weighting, trade or reserved-quote inputs, smoothing, intraday cut-off times, Ornn. A local search can miss the best weights, although it found every planted set. So this does not show that data rather than formula is the limit.

### E16 after Codex review (2026-12-29, private/codex/08-review-e16.jsonl)
The table above is kept as first run. Its "rejected" verdict is withdrawn:
- The weight search is weak: on a harder made-up index of the same kind it found 0.20 where 1.00 exists, and it beat its own best real figure from 0.51 to 0.56 when searched another way. The figures are what was found, not a ceiling.
- The 20% cap limits nominal weights only; with providers missing, one provider reached up to 99% of a day.
- The "without Mondays" figures are a separate fit on easier days (Mondays carry about half the movement) and are not comparable with the target.
- Same-day inputs can include prices seen after the publication time (SkyPilot catalogue).
- Fixed since: DigitalOcean was missing from the panel; Desk values were cut to cents. Rerun: all-steps best 0.48 (SDH100RT, DESKH100), 0.45 (SDA100RT), 0.41 (DESKB200), 0.37 (DESKH200), 0.35 (SDB200RT); no run reaches 0.9.
Result: inconclusive. No tested solution reaches 0.9; whether this family can is not settled.

## E17: do list prices as they stood before publication time follow the indexes better? (2026-12-29)
Hypothesis: prices added after publication time blur the daily changes, so cutting them off raises the change correlation. SkyPilot rows rebuilt from the catalogue history at 19:00 UTC (Silicon Data) and 16:30 New York (Desk); other sources unchanged, their time of day is unknown. Control: rebuilding at end of day reproduced the stored rows exactly (0 differences). Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.asof`. Change correlation, provider means, same day, stored to cut-off:

| Index | Panel, weights in hindsight | Wide, weights in hindsight |
|---|---|---|
| SDH100RT | 0.10 to 0.12 | 0.38 to 0.37 |
| SDA100RT | 0.29 to 0.30 | 0.44 to 0.46 |
| SDB200RT | 0.06 to 0.06 | 0.35 to 0.35 |
| DESKH100 | 0.13 to 0.13 | 0.48 to 0.53 |
| DESKH200 | 0.11 to 0.14 | 0.34 to 0.35 |
| DESKB200 | 0.01 to 0.01 | 0.35 to 0.35 |

With equal weights every figure stays between -0.06 and +0.06 either way.
Result: rejected. The cut-off moves no figure by more than 0.05; timing of SkyPilot prices is not why the daily changes fail to match. Same caveat on the search as E16.

## E18: how far can any same-day formula get on our panel of list prices? (2026-12-29)
If no panel provider's price or presence differs between two publication days, a formula that reads only those two days' prices gives a zero change. That caps the change correlation for every such formula, weights and all, computed exactly from the index's own moves on those days. Development dates only. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.frozen`. Panel = one source per neocloud, carried up to 30 days.

| Index | Steps with no input change | Ceiling, same day / one-day lag | Ceiling if every Monday may also move |
|---|---|---|---|
| SDH100RT | 255 of 342 | 0.50 / 0.46 | 0.63 / 0.65 |
| SDA100RT | 245 of 343 | 0.55 / 0.50 | 0.61 / 0.65 |
| SDB200RT | 268 of 344 | 0.43 / 0.32 | 0.83 / 0.79 |
| DESKH100 | 159 of 236 | 0.56 / 0.59 | 0.66 / 0.69 |
| DESKH200 | 101 of 235 | 0.77 / 0.69 | 0.80 / 0.74 |
| DESKB200 | 167 of 235 | 0.49 / 0.50 | 0.61 / 0.62 |

Result: with this panel as inputs, no same-day formula reaches 0.9 for any of the six, even allowing a free weekly reset on Mondays.

Does not cover: more providers or sources (counting every source and provider, something changes almost daily and the ceiling is near 1 except SDB200RT, 0.71); formulas with their own memory (trailing averages, scheduled re-weighting other than Mondays, recalibration); prices that changed and changed back between our once-a-day readings; Ornn, which is built from trades.

### E18 after Codex review (2026-12-29, private/codex/09-review-e18.jsonl)
The first table is wrong in part: it compared only model and price, so changes in GPU count or region counted as "no change". Comparing every stored quote (rerun, same command):

| Index | Frozen steps | Ceiling, same day / one-day lag | With free Mondays |
|---|---|---|---|
| SDH100RT | 249 of 342 | 0.51 / 0.47 | 0.63 / 0.66 |
| SDA100RT | 188 of 343 | 0.73 / 0.67 | 0.76 / 0.77 |
| SDB200RT | 266 of 344 | 0.45 / 0.33 | 0.83 / 0.79 |
| DESKH100 | 153 of 236 | 0.58 / 0.59 | 0.67 / 0.69 |
| DESKH200 | 77 of 235 | 0.84 / 0.78 | 0.86 / 0.82 |
| DESKB200 | 165 of 235 | 0.50 / 0.50 | 0.62 / 0.63 |

Claim, narrowed: a fixed formula with no memory, reading only the stored panel quotes and which providers are present, stays below 0.9 on all six. A formula that uses how old a carried quote is, or any memory, is not bounded. Some publication steps span a missing day; the reviewer's calendar correction still gave at most 0.83 same day.
E17 notes from the same review: an identical-input rerun moved one figure by 0.025 (search instability); the largest cut-off effect with consistent ordering was 0.047. The conclusion covers SkyPilot only, not the other sources' time of day.

## E19: does any one held price series move with an index? (2026-12-29)
Every (source, provider, term) daily mean that changes at least 15 times, at lags -2 to +2 days, against each index's publication-day changes. 'Shifted' repeats the whole search with the index changes moved in time (200 shifts). Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.movers`.

Corrected after review (the first version counted unpriced days as unchanged prices and judged the split score against full-sample maxima; its 'no series beats chance' is withdrawn for DESKH100). 'Share' is the part of 200 shifted runs of the split procedure scoring as high.

| Index | Series-lags | Best | Shifted 95th | Chosen on first half, scored on second | Share |
|---|---|---|---|---|---|
| SDH100RT | 105 | 0.23 | 0.32 | 0.04 | 0.270 |
| SDA100RT | 105 | 0.29 | 0.56 | -0.04 | 0.815 |
| SDB200RT | 98 | 0.27 | 0.47 | 0.08 | 0.115 |
| DESKH100 | 90 | 0.23 | 0.32 | 0.23 | 0.025 |
| DESKH200 | 85 | 0.15 | 0.28 | 0.04 | 0.380 |
| DESKB200 | 80 | 0.25 | 0.25 | -0.05 | 0.655 |

Result: no full-sample best beats the shifted searches. The one split result above chance is DESKH100 (Shadeform, two days earlier), modest after allowing for six indexes. The test has low power: the review planted a +0.30 relationship in SDB200RT and found it 25 times in 284.

## E20: does a formula with memory follow the daily changes? (2026-12-29)
Equal-weighted provider mean, as an exponential trailing average (six speeds) or as a pull of the index toward the current mean given the published previous value (generous). Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.memory`.
Result: rejected for these aggregations only (equal-weighted mean, six speeds, not 0.3; no chance test). Trailing averages -0.04 to 0.08; pull toward the mean -0.05 to 0.10, over all six indexes, panel and all sources. The review found a far better memory formula on one vendor: E21.

## E21: one vendor's price, smoothed with Desk's 30/70 step (2026-12-29)
Hypothesis (from the review of E20): the mean SkyPilot/Shadeform price at 16:30 New York, smoothed P = 0.3 M + 0.7 P before, follows DESKH100. Also re-selected among all SkyPilot vendors and two weights on the first half, scored on the second. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.smoothed`.

| Index | Shadeform 30/70, daily-change correlation | First half / second | Selection procedure, second half | Later level error (RMSE) |
|---|---|---|---|---|
| DESKH100 | **+0.366** (236 changes; no shift as high) | 0.44 / 0.33 | picks Shadeform 30/70: 0.33 (share 0.007) | 11.9% |
| SDH100RT | +0.11 (share 0.035) | 0.02 / 0.18 | picks Verda 30/70: 0.15 (share 0.016) | 18.2% |
| SDA100RT | +0.08 | 0.08 / 0.07 | picked vendor has too few later changes | 4.3% |
| DESKB200 | +0.12 | 0.01 / 0.25 | 0.03 | 8.9% |
| SDB200RT | +0.05 | 0.06 / 0.05 | -0.01 | 13.3% |
| DESKH200 | +0.00 | 0.04 / -0.07 | -0.11 | 9.8% |

Result: an association for DESKH100, retrospective only. 0.37 against a 0.9 target, level error 12% against 1% (one scale fitted on the first half). The second half is not fresh: E19 and the E20 review had already seen all development days, and most of the eight candidates had only one or two raw first-half price changes before smoothing.

After review (private/codex/11): the number reproduces and no look-ahead was found. It comes mainly from which offers are listed, not from price changes: holding every listing at its first seen price still gives 0.356 (second half 0.337; 28 of 2278 matched listing steps changed price). Removing 29 September and 12 November lowers the later figure from 0.33 to 0.22 (reviewer). Not shown: that Desk uses these offers, or that this holds on new days. Frozen rule to score on new days once collected: mean of SkyPilot Shadeform H100 on-demand offers at 16:30 New York, P = 0.3 M + 0.7 P, against DESKH100.

## E22: does which offers are listed explain the indexes? (2026-12-29)
Hypothesis: the E21 link is about availability, so figures built from which offers are listed (mean, lowest, count, mean at first-seen price) follow more indexes. Every SkyPilot vendor and term at 16:30 New York; figure, direction and weight chosen on the first half, scored on the second, the whole choice repeated on every shift. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.offers`.

| Index | Chosen on first half | Second half | Share of shifts as high |
|---|---|---|---|
| DESKH100 | Shadeform mean, weight 0.3 | +0.33 | 0.000 |
| SDH100RT | Verda count, weight 1.0 | +0.04 | 0.369 |
| SDB200RT | Verda spot count, weight 1.0 | +0.06 | 0.320 |
| DESKH200 | Shadeform availability, weight 1.0 | +0.03 | 0.383 |
| SDA100RT | Verda mean, weight 0.3 | -0.08 | 0.813 |
| DESKB200 | Verda spot availability, weight 0.3 | undefined (no later moves) | - |

Result: rejected for the other five. The DESKH100 link rests on one listing: a single-GPU H100 in Shadeform's New York region at a constant $5.99. Without it the correlation falls from 0.366 to 0.117; without any other offer it stays at 0.34 or above. It was listed 203 of 239 days and switched on or off 24 times. On the 12 days it appeared the index rose 0.8% on average (up 83% of them); on the 12 days it vanished it fell 0.3% (up 42%). So E21 amounts to about two dozen events on one expensive listing, chosen after search: too thin to call an input. Kept as a frozen rule to check on new days (E21). Not separately reviewed: a diagnostic that only narrows E21.

## E23: does any held price stay in a steady ratio to an index's level? (2026-12-29)
Hypothesis: a list-price series, or a small geometric mix of them, times one constant tracks the level. Series and mix built on the first half of the publication days; scale fitted there; error and daily-change correlation on the second half. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.levels` (weights in private/results/levels.txt).

| Index | Single series chosen (error, correlation) | Mix (error, correlation) | Flat line error |
|---|---|---|---|
| SDH100RT | RunPod: 3.6%, +0.02 | 17.0%, -0.09 | 12.4% |
| SDA100RT | Shadeform: 5.1%, -0.02 | 5.0%, -0.02 | 13.1% |
| SDB200RT | GCP spot: 9.2%, +0.05 | 6.3%, +0.12 | 20.4% |
| DESKH100 | Lambda: 7.9%, +0.05 | **3.7%, +0.40** | 22.8% |
| DESKH200 | RunPod: 5.2%, +0.06 | 3.5%, -0.11 | 21.7% |
| DESKB200 | RunPod: 5.6%, -0.28 | 5.9%, -0.27 | 23.1% |

Result: none meets 1% or 0.9. Scaled list prices track the level far better than a flat line, and for Desk better than the earlier replicas (on different, shorter windows, so not a like-for-like comparison). The mix is unstable (SDH100RT 17%). The second half has been looked at in earlier experiments; only new days can confirm.

Stability at other split points (same procedure, build before, score after): DESKH100 mix at 0.4: 11.6%, -0.29; at 0.6: 5.5%, +0.38; at 0.7: 4.3%, +0.42. The recipe at 0.4 uses other sources, so the result needs at least half the days to find Lambda and Shadeform. SDH100RT mix 4.2% to 17%; SDA100RT 5.0% to 10.3%; DESKH200 2.6% to 7.3%; SDB200RT 4.8% to 8.1%; DESKB200 5.5% to 12.3%. Independent review not yet done: Codex quota ran out on 2026-12-29 at 20:00, resets 23:33.


## E24: does any held price stay in a steady ratio to an Ornn level? (2026-12-29)
Hypothesis: as E23, the Ornn H100 or B200 level follows a scaled list-price series or small mix (Ornn had not had this test). Development days 2025-12-15 to 11-26; the 11-27 onward holdout not read. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.levels_ornn` (output private/results/levels_ornn.txt).

| Index and inputs | Single series (error, correlation) | Mix at half split (error, correlation) | Mix, splits 0.4 to 0.7 (error) | Flat line |
|---|---|---|---|---|
| ORNNH100, all H100 rows | 14.5%, +0.12 | 19.1%, +0.10 | 12.5% to 28.6% | 37.3% |
| ORNNH100, SXM rows only | 21.2%, +0.02 | 21.0%, +0.04 | 20.0% to 32.2% | 37.3% |
| ORNNB200 | 34.6%, -0.26 | 35.6%, -0.31 | 35.5% to 42.1% | 47.3% |

Result: rejected. Scaled list prices miss the Ornn level by 12% or more, against 3.5% to 9% for most Silicon Data and Desk series (E23). Restricting to SXM rows does not help (only 14 series qualify). Ornn moves far more than the list prices do, so it needs inputs closer to trades (marketplace fills or rented offers), which we hold only from 2026-12-29.

## E25: do Vast.ai rented-price statistics reproduce Ornn? (2026-12-29)
New input: 500.farm public dashboard history (hourly 10th, median, 90th percentile and GPU counts, rented and free, verified and not, from 2025). Fetch: `PYTHONPATH=src .venv/bin/python -m cit_replica.vast_history` (private/raw/vast_500farm/history). Test: `python -m cit_replica.vast_ornn` (private/results/vast_ornn.txt). Grid fixed before running: 4 statistics x rented yes/any x verified yes/any x 3 day lags = 48; one scale; chosen on the first half of 2025-12-15 to 2026-11-26, scored on the second.

| Index | Chosen (same by both criteria) | Later level error | Later daily-change correlation | Flat line |
|---|---|---|---|---|
| ORNNH100 | mean of 10th, median, 90th; rented, verified; lag +1 | 4.9% | +0.90 (first half +0.95) | 37.3% |
| ORNNB200 | same | 2.2% | +0.91 (first half +0.92) | 47.3% |

Result: by far the closest input so far for any index. B200 meets the correlation target on development days and neither meets 1% level error. Lag +1 means the window is the publication date's own day (New York time). The 11-27 onward holdout is not read by this test.

## E26: finer timing and weighting of the Vast.ai rule for Ornn (development days only)
Hypothesis: the remaining level error comes from the window hours, the weights on the three percentiles, or the mix of data-centre and private hosts and machine sizes. Command: `python -m cit_replica.vast_refine` (private/results/vast_refine.txt). Each choice made on the first half of 2025-12-15 to 2026-11-26, figures below are the second half.

| Variant | H100 error / corr | B200 error / corr |
|---|---|---|
| Window shifted +1h, 24h long (chosen) | 4.9% / +0.91 | 2.1% / +0.92 |
| Fitted percentile weights | 5.8% / +0.91 | 3.2% / +0.87 |
| Single percentile, or data-centre / size splits | worse | worse |

Result: rejected. Tuning does not reduce the error. Monthly published/replica ratio is near 1.00 until mid-2026, then H100 sits 5 to 8% below the replica in September to November: a change in Ornn's inputs that these variants do not capture.

Timing note: the publisher feed stamps a value dated D at 00:00 New York time at the start of D. The copy saved on 2026-12-29 at 17:03 UTC ended at 12-28, so a value appears only after its date is over. Using prices from day D is therefore taken as not look-ahead; this is an inference from one retrieval.

## E27: the frozen Vast.ai rule on the unseen Ornn days (scored once)
Rule committed before the run (src/cit_replica/vast_holdout.py): mean of the 10th, median and 90th percentile price of rented, verified GPUs over the publication date's New York day. Primary scale 1; secondary scale from the development days. Days 2026-11-27 to 12-28, 32 of 32. Command: `python -m cit_replica.vast_holdout` (private/results/vast_holdout.txt).

| Index | Primary error / corr | Secondary error / corr |
|---|---|---|
| ORNNH100 | 5.85% / 0.93 | 5.73% / 0.93 |
| ORNNB200 | 1.06% / 0.68 | 1.23% / 0.68 |

Result: target not met. H100 passes correlation and fails level; B200 is just over 1% and fails correlation. These days are now seen: later changes to the rule must be judged on days from 2026-12-29 on.

## E28: Vast.ai price history against Silicon Data and Compute Desk (development days only)
Hypothesis: the input that reproduces Ornn also drives the other indexes. Command: `python -m cit_replica.vast_other` (private/results/vast_other.txt). Candidates: 4 statistics x rented yes/any x verified yes/any x 2 windows ending before publication x 2 memory weights, per GPU version (H100 SXM, NVL, PCIe; A100 SXM4, PCIe; H200; B200). Chosen on the first half of 2025-12-15 to 2026-11-30, scored on the second.

| Index | Chosen by level: later error / corr | Chosen by changes: later error / corr | Mix: later error / corr |
|---|---|---|---|
| SDH100RT | 7.7% / +0.10 | 19.6% / -0.02 | 10.4% / +0.05 |
| SDA100RT | 16.2% / +0.02 | 57% / +0.13 | 14.2% / +0.08 |
| SDB200RT | 59% / -0.06 | 59% / +0.21 | 50% / 0.00 |
| DESKH100 | 12.4% / -0.07 | 14.5% / +0.01 | 8.9% / -0.08 |
| DESKH200 | 39% / -0.17 | 37% / -0.09 | 41% / -0.03 |
| DESKB200 | 48% / +0.24 | 59% / +0.26 | 45% / +0.25 |

Result: rejected for all six. Marketplace rented prices are not what moves Silicon Data or Compute Desk.

## E29: why Ornn H100 drifts from the Vast.ai rule from August 2026 (development days only, in-sample)
Hypotheses: a thin expensive tail (90th percentile rose to $5.30 while rented verified GPUs fell from 332 to under 100) that Ornn trims; unverified hosts; other H100 versions. Variants compared over 2025-12-15 to 2026-11-26.

| H100 variant | All days error / corr | From August error / corr |
|---|---|---|
| Base rule (verified) | 3.4% / not recomputed | 5.5% / +0.91 |
| 90th percentile capped at 2x median | not used: correlation falls | 4.6% / +0.72 |
| Half verified, half all hosts | 3.1% / +0.90 | 4.1% / +0.90 |
| SXM and PCIe weighted by rented count | 2.8% / +0.90 | 3.7% / +0.89 |

Result: the cap removes the monthly bias but not the daily error and loses the daily moves, so trimming the tail is rejected as the explanation. Two mixes help a little and none reaches 1%. SXM plus PCIe is held as a second candidate (picked from about 15 variants, so to be judged only on days from 2026-12-29). The frozen primary rule is unchanged. B200 is unaffected by any cap of 2.4x or more.

## E30: is B200's weak unseen-day correlation a worse fit or a calmer market? (2026-12-29)
Hypothesis: the frozen rule did not get worse on B200; the published index moved less, or one or two days drive the figure. Command: `python -m cit_replica.vast_noise` (private/results/vast_noise.txt). "Miss" is the standard deviation of replica daily change minus published daily change. Unseen days are diagnosed only; the rule is unchanged.

| | ORNNH100 | ORNNB200 |
|---|---|---|
| Unseen correlation (31 changes) | 0.93 | 0.68 |
| Leaving out any one change | 0.91 to 0.94 | 0.63 to 0.72 |
| Published daily move: unseen / typical development stretch | 3.95% / 3.09% | 0.91% / 2.98% |
| Daily miss: unseen / typical development stretch | 3.37% / 1.25% | 0.71% / 1.16% |
| Development 31-change stretches with lower correlation than unseen | 70% | 1% |

Result: B200's miss was smaller than usual and no single day drives the figure; the index moved a third as much as usual. So the rule did not break on B200, but 0.9 in a market this calm needs a miss near 0.4%, and it has 0.71%. H100 is the reverse: the miss nearly tripled and only larger market moves keep its correlation high. H100 has lost an input or gained noise; B200 needs a finer input than before.

## E31: how many settings of the Vast.ai rule fit Ornn equally well? (2026-12-29, development days only)
Hypothesis: the rented, verified, own-day rule is one of few settings that fit, not one of many. Command: `python -m cit_replica.vast_identify` (private/results/vast_identify.txt). Equal fit: 95% interval of extra squared error (14-day blocks, 2,000 draws) includes zero.

| Grid | H100 kept | B200 kept |
|---|---|---|
| 48 named variants | 2 (verified or all hosts) | 1 |
| 231 percentile weightings | 16 (p10 0.05-0.45, median 0.25-0.75, p90 0.20-0.30) | 12 (0.20-0.40, 0.25-0.45, 0.30-0.40) |
| 294 timing windows | 11 (+0h/24h to +11h/36h) | 3 (+1h to +3h, 24h) |

Result: supported. Rented prices and the own-day window are well pinned down; percentile weights only loosely. In-sample, one scale each. H100 weightings reach 2.5% error against 3.0% for named variants, not adopted (hindsight).

## E32: was the early-April 2026 fall in SDH100RT an announced coverage change? (2026-12-29)
Hypothesis (from a web search summary): an April 2026 notice added cloud providers to the H100 neocloud index, impact about -7% to -3%; if so, a level step identifies which providers joined. Checked the publisher's announcements page, its documentation search and the published daily history (01-01 to 11-30).

- No such notice: the GPU index announcements are 251203-1, 251203-2, 260630-1, 260911-1 and 261221-1 only. A second search found none either.
- The step is real: 04-06 (-3.5%) is the only one-day fall of 3% or more in the window (typical absolute daily move 0.4%); five days to 04-08, -6.3%.
- It did not persist: April closed at 2.59 against 2.63 at its start, and the publisher's May blog puts the dip down to softer demand after a conference.
- Held list prices that week: Lambda +15%, Seeweb -10% (04-10), Verda on-demand price flat.

Result: not supported. The fall is not usable as a known change of provider set. No replica change.

## E33: does a secondhand variant-conversion formula fit Compute Desk H100? (2026-12-29)
Hypothesis (SPEC U5a, lead from a web search summary of an exchange's CFTC comment letter; the letter itself was refused with 403 and not read): a variant's price is divided by (FP16 TFLOPS ratio)^0.7 x (memory ratio)^0.3 against H100 SXM5 80GB. With NVIDIA's figures that multiplies PCIe prices by 1.207 and NVL prices by 1.073. Fit 2025-10 to 2026-07, scored 08-01 to 11-30 (already-opened development days). Code: `python -m cit_replica.desk_variant`.

| Weights | Factors | Fit-period error | Later error | Later daily-change correlation |
|---|---|---|---|---|
| equal | all 1.0 | 11.91% | 17.54% | -0.13 |
| equal | formula | 11.94% | 17.12% | -0.12 |
| equal | fitted | 11.82% | 17.72% | -0.13 |
| free | all 1.0 | 4.56% | 6.80% | 0.01 |
| free | formula | 4.38% | 5.43% | 0.03 |
| free | fitted | 4.51% | 10.31% | 0.00 |

Control: 35 arbitrary factor pairs (free weights). Fit-period error stays within 4.33% to 5.10% and picks no pair; later error ranges 4.9% to 11.3%, and many pairs do as well as the formula.

Result: neither confirmed nor rejected. The held data cannot identify the conversion, and no choice brings the replica near 1% or 0.9. No replica change.

## E34: does the frozen Ornn rule carry to H200 and A100? (2026-12-29)
Hypothesis: the E27 rule (mean of p10, median and p90 of rented, verified Vast.ai GPUs over the date's New York day, scale 1) is Ornn's method, so it should follow series it was not built on; and if the H100 drift is a method change, it should appear on the same date elsewhere. Code: `python -m cit_replica.vast_transfer`. A100 uses A100 SXM4.

| Series | Days | Error, scale 1 | Daily-change correlation |
|---|---|---|---|
| H200 development 09-30 to 11-26 | 58 | 5.85% | 0.866 |
| H200 unseen 11-27 to 12-28 | 32 | 4.94% | 0.806 |
| A100 development 2025-12-15 to 11-26 | 338 | 2.16% | 0.764 |
| A100 unseen 11-27 to 12-28 | 32 | 2.31% | 0.807 |

Weekly published/replica ratios: A100 stays within about 2.5% of 1 until mid-August, is 0.93 to 0.96 from late August to late September, then returns to about 0.97 to 1.01. H100 falls from mid-August and stays 0.92 to 0.97. B200 rises to 1.08 in the week of 09-07 and stays 1.01 to 1.04. H200 (from 09-30 only) is 0.92 to 0.99. The history has no A100 price for 09-01 to 09-08.

Result: transfer supported (all four series follow, without a fitted number), target not met. A single common method change as the cause of the drift is not supported: sizes and signs differ by type. Whether the break is in Ornn or in the 500.farm history is open.

## E35: does a second Vast.ai history show the August-September break? (2026-12-29)

Hypothesis: if the break is in Ornn's index, the published/price ratio should shift the same way against a second Vast.ai history. Code `src/cit_replica/vast_break.py`, output `private/results/vast_break.txt`. Second source: afhubbard public snapshots (asking prices, not rented). Before = 07-01..08-14, after = 09-15..11-05, development days only.

| Series | 500.farm ratio change | afhubbard ratio change | afhubbard middle-half spread before/after |
|---|---|---|---|
| H100 | -6.4% | +7.1% | 34% / 68% |
| B200 | +2.6% | +230% | 55% / 10% |
| A100 | -1.8% | -30% | 35% / 41% |

H200 has no published days before mid-August. The 500.farm ratios have a middle-half spread of only 1% to 3% in both periods.

Also checked: 500.farm has thin or missing days 09-01 to 09-08 (and 03-26 to 03-27) for every model, and the weekly counts of rented, verified GPUs show no step across the gap.

Result: not decided. The second source is far noisier than the shift being tested (and lists offers, not rentals), so it neither confirms nor rules out a change in Ornn's method. The H100 step is larger than the day-to-day spread against 500.farm, so it is not ordinary noise.

## E36: are the Ornn replica's misses caused by days with few rented machines? (2026-12-29, development days only, in-sample)

Hypothesis: the frozen rule misses when few machines are rented, so Ornn may hold its value on thin days (a minimum-observation rule). Code `src/cit_replica/vast_thin.py`, output `private/results/vast_thin.txt`. Days 2025-12-15 to 2026-11-26; minimum chosen on the first half.

| Error by rented, verified machine count | H100 | B200 |
|---|---|---|
| fewest third | 5.3% (median 125 machines) | 1.5% (51) |
| middle third | 2.0% (178) | 2.7% (234) |
| most third | 1.4% (260) | 2.4% (294) |

Minimum-count rule: no minimum from 0 to 128 improves the later half for either series (H100 4.62% without, 4.81% at 96, 10.1% at 128; B200 2.26% throughout); 0 is chosen for both.

Result: rejected. B200 is not worse on thin days. H100's thin days are mostly the months from August, when the replica also turned high, so count and date cannot be separated.

By month (same output): replica error is under 1% for H100 in January to April 2026 (0.48% to 0.92%) and for B200 in February (0.93%, with December and January 1.01%). The later misses are level offsets that persist for weeks: H100 replica high by 2.6% to 6.4% from August to October, B200 low by 2.3% to 3.8% in May, September and October. These months are in-sample and do not count toward the target.

## E37: did Ornn announce a change that explains the August-October offset? (2026-12-29)

Hypothesis: a dated method or venue change falls between August and October. Read the change log and method paper on data.ornn.com, and searched for notices.

Result: no. The change log holds only the 2026-07-24 initial publication; the paper is unchanged. So no announced change; an unannounced change in venues or contributors cannot be ruled out. Side result: the values held agree exactly (H100 on 11-19, 11-30, 12-10, 12-18; H200, B200, A100 on 12-18) with those a third-party article quotes.

## E38: how much of the Ornn error is slow level drift? (2026-12-29, development days only, diagnostic)

Hypothesis: if only a slowly moving level factor were missing, rescaling the frozen rule by the recent published/replica ratio would bring the error under 1%. This uses published values, so it is not a replica and cannot count toward the target. Code `src/cit_replica/vast_anchor.py`, output `private/results/vast_anchor.txt`. Number of earlier days chosen on the first half (1 for both); figures are the later half.

| Later half | H100 error / corr | B200 error / corr |
|---|---|---|
| frozen rule | 4.62% / 0.90 | 2.26% / 0.91 |
| yesterday's published value | 4.50% / -0.03 | 2.38% / 0.39 |
| rule rescaled on 1 earlier day | 2.13% / 0.81 | 1.01% / 0.84 |
| rule rescaled on 30 earlier days | 2.85% / 0.90 | 1.90% / 0.91 |

Result: rejected for H100. About half of the error goes with the level factor; 2% remains from one day to the next, so finding the cause of the drift alone would not meet the target on this stretch. It needs inputs closer to Ornn's (trades, or other venues). B200 comes close on error but loses correlation.

## E39: do the Ornn replica's daily misses share a cause? (2026-12-29, development days only)

Hypothesis: the misses come from one common cause (cut-off time or method step), which would show as correlated misses across GPU types or a timing offset. Code `src/cit_replica/vast_residual.py`, output `private/results/vast_residual.txt`.

- Misses are unrelated across types: H100/B200 +0.05, H100/A100 +0.12, B200/A100 -0.01. Rejected: no common daily cause.
- A100 alone follows a partly stale replica: miss against the replica's change the day before +0.42, same day -0.60.
- Blending with the previous day's replica (weight chosen on the first half): H100 and B200 choose 0; A100 chooses 0.2, later half 2.69% / 0.79 without, 2.50% / 0.82 with. A small gain, still far from target.

## E40: how much of Silicon Data's movement sits on Mondays? (development days only)
Hypothesis: the weekly recalibration the publisher describes is a Monday step that carries enough of the daily movement that a replica which cannot see it must fail the 0.9 correlation test. Code: `python -m cit_replica.sd_weekday` (2025-12-15 to 2026-11-30, about 343 daily changes per series).

| series | Monday share of squared movement | correlation if exact on all other days, flat on Mondays | Monday share without the 5 largest days | median move, Monday / other |
|---|---|---|---|---|
| SDH100RT | 23% | 0.874 | 26% | 0.80% / 0.37% |
| SDB200RT | 53% | 0.688 | 19% | 0.45% / 0.35% |
| SDA100RT | 20% | 0.890 | 24% | 0.00% / 0.00% |

Result: H100 Mondays are larger than usual (median twice the other days) and worth about a quarter of the movement; missing them alone would put the best correlation just under 0.9, but Wednesday is almost as large (0.880). B200's 53% comes from a few large Mondays (5 of the 10 largest moves). No weekday's change is reliably undone over the next four days (all within -0.26 to +0.24). Reading: a replica has to reproduce what happens on Mondays for H100 and B200, but the data do not show that Monday moves are a separate adjustment step; the figures are bounds only if the whole Monday change were invisible.

## E41: do Silicon Data's Monday moves catch up with the week before? (development days only)
Hypothesis: the weekly recalibration pulls the index toward the market, so the Monday step follows the previous seven days' change in rented Vast.ai prices or in the series itself. Code: `python -m cit_replica.sd_catchup` (2025-12-15 to 2026-11-30, 48-49 Mondays; other weekdays as control).
Result: rejected. Monday correlation with the previous week's Vast.ai change is +0.06 (H100), +0.11 (B200), +0.12 (A100); with the series' own previous week +0.21, -0.22, +0.25. With 49 pairs a figure under about 0.28 is chance, and other weekdays reach -0.35 to +0.31. No Monday figure is above chance.

## E42: do the three publishers' indexes move together, or does one lead? (development days only)
Hypothesis: the indexes share inputs, so weekly changes correlate across publishers, possibly with a lag a replica could use. Code: `python -m cit_replica.cross_index` (Wednesday-to-Wednesday log changes, 2025-12-17 to 2026-11-25, H100 and B200, 0 to 2 weeks lag, 47-49 pairs).
Result: mostly rejected. Same week: H100 +0.05 (Silicon Data/Ornn), +0.04 (Silicon Data/Desk), -0.03 (Ornn/Desk); B200 +0.26, +0.29, +0.37. Lagged figures run from -0.29 to +0.32. With about 48 pairs a figure under 0.28 is chance, and of 30 distinct figures one or two would pass that by chance; five do, none above 0.37. B200 shows a weak common movement in the same week; no index can be built from another.

## E43: which price window does each copy of Ornn history follow? (development days only)
Hypothesis: the two copies differ because the calculation window moved and history was recalculated, so the Vast.ai rule fits each copy best at a different window. Code: `python -m cit_replica.ornn_copies` (24-hour window moved in 1-hour steps; 89 shared days, 2026-02-24 to 05-23).
Result (supported):

| series and copy | daily-change correlation, window ending at New York midnight | best correlation | window end that gives it | best in first / later half |
|---|---|---|---|---|
| H100, May copy | 0.823 | 0.959 | -7h | -6h 0.912 / -7h 0.964 |
| H100, November copy | 0.947 | 0.947 | 0h | +1h 0.862 / 0h 0.952 |
| B200, May copy | 0.743 | 0.958 | -6h | -6h 0.950 / -7h 0.969 |
| B200, November copy | 0.902 | 0.949 | +2h | +2h 0.942 / +1h 0.964 |

Level error barely changes with the window (H100 1.3-1.4%). The November copy (today's values) stays the target. The B200 gain at +2h is on seen days; the E27 rule is not changed, and +2h may be judged only on days from 2026-12-29.

## E44: does the cut-off of today's Ornn history change over time? (development days only)
Hypothesis: the Aug 2026 drift of Ornn H100 from the rule (question 23a) comes with a change in the daily cut-off. Code: `python -m cit_replica.ornn_quarters` (window moved in 1-hour steps, by quarter of 2026).
Result: rejected. The best window end stays within 0 to +2 hours of New York midnight in every quarter for H100 (+1, +1, +2, 0) and B200 (+2, +1, +1, +2), while H100 level error rises 0.73%, 2.14%, 4.42%, 5.47%. Moving the window raises the daily-change correlation by at most 0.05 (B200 Q1). The drift is not a timing change.

2026-12-29T23:43:00.260826+00:00 Desk Track 1 opening DESKH100 ['U2b-U7a-U9?', 'U2b-U7c-U9?', 'U2b-U7a-U9?-30d', 'U2b-U7c-U9?-30d'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T23:43:04.583407+00:00 Desk Track 1 opening DESKH200 ['U2b-U7a-U9?', 'U2b-U7c-U9?'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T23:43:09.704988+00:00 Desk Track 1 opening DESKB200 ['U2b-U7a-U9?', 'U2b-U7c-U9?', 'U2b-U7a-U9?-30d', 'U2b-U7c-U9?-30d'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T23:43:50.672905+00:00 Desk Track 1 opening DESKH100 ['U2b-U7a-U9?', 'U2b-U7c-U9?', 'U2b-U7a-U9?-30d', 'U2b-U7c-U9?-30d'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T23:44:00.806564+00:00 Desk Track 1 opening DESKH200 ['U2b-U7a-U9?', 'U2b-U7c-U9?', 'U2b-U7a-U9?-30d', 'U2b-U7c-U9?-30d'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

2026-12-29T23:44:05.901576+00:00 Desk Track 1 opening DESKB200 ['U2b-U7a-U9?', 'U2b-U7c-U9?', 'U2b-U7a-U9?-30d', 'U2b-U7c-U9?-30d'] selected U2b-U7c-U9?, including all version slices. Inputs {'private/raw/prices.csv': ['36b03de273e51fd901226c5247f319a8e3a2f7c5e17274240be366d7f5fb9a55', 2014732], 'private/values/literature.csv': ['3098199c834fd34f1e930c562ad804366326ecfc5416fade96b78fdf46cee908', 8835]}

## E45: review of E23 and E25-E38 (gpt-6.3-astra), and the fixes (2026-12-29)

**Ornn timing** (`python -m cit_replica.ornn_timing`; 32 days 11-27 to 12-28, all already seen).

| window | H100 error / corr | B200 error / corr |
|---|---|---|
| as scored in E27 (23:00 before to 23:00) | 5.85% / +0.93 | 1.06% / +0.68 |
| exact New York day | 5.84% / +0.93 | 1.06% / +0.68 |
| day before only | 8.23% / -0.30 | 1.37% / +0.31 |
| repeat yesterday's published value | 4.02% / - | 1.18% / - |

Without its 3 largest change products the correlation is 0.88 (H100) and 0.57 (B200). Replica daily spread 6.7% against 3.9% published (H100).

The one-hour shift from `avg_over_time(...[1h])` changes nothing that matters. Whether "day before only" is the honest window depends on when a value stamped D exists. One request to the public feed at about 23:40 UTC on 12-29 (private/raw/ornn_feed/) returned no 12-29 entry; its newest was 12-28T05:00Z. A value set at the midnight that starts its stamp would have appeared about 19 hours earlier, unless the 3-month public feed lags. So the stamp very likely names the day covered. Not proven; refetch after 05:00 UTC 12-30 and record when 12-29 appears.

**E23 rescored without later information.** Series are now eligible on the building days only, and each price is used from the next day.

| index | mix error before / after | correlation before / after |
|---|---|---|
| DESKH100 | 3.68% / 4.9% | +0.40 / +0.18 |

Other mixes after the fix: SDH100RT 17.1%, SDA100RT 3.5%, DESKH200 3.5%, SDB200RT 6.4%, DESKB200 6.7% (`python -m cit_replica.levels`). DESKH100: 106 of 120 later days priced, largest miss 10.2%. Reviewer, with exact 16:30 New York times: 4.47% / +0.28; without the single $5.99 Shadeform listing 5.11% / +0.10; dropping the first ten building days 10.66%.

**Desk replica with prior-day prices** (selected U2b-U7c, 08-01 to 11-30): H100 12.43% / -0.00, H200 6.18% / +0.13, B200 5.63% / +0.07 (before: 10.31 / 6.08 / 6.09%). E33 with free weights: formula 7.98%, all 1.0 7.29%, fitted 12.43%; its "neither confirmed nor rejected" result stands.

**Claims narrowed.** E27 is a retrospective frozen-rule test, not a holdout pass or fail under tasks/01 (32 of 60 days, registry not written, 5 to 6 values probably already held). E31 counts overstate identification (no repeat of selection inside the bootstrap). E30's 31 changes cannot show the B200 rule is stable. E36 used GPU counts, not machine counts. E38 cannot attribute error to drift or show that more venues are needed.

## E46 (2026-12-29): is Ornn's daily value volume-weighted within the day?

Hypothesis: weighting each hour by volume fits the published value better than a plain mean. Volume is stood in for by the count of rented, verified GPUs per hour; price is the mean of the 10th, 50th and 90th percentiles (500.farm). Development days to 2026-11-26 only, 347 days, 97% priced; one scale fitted on the first half, error and correlation read on the second. `python -m cit_replica.vast_volume`.

| index, 24 h window | plain: error / correlation | count-weighted: error / correlation | largest gap between the two series |
|---|---|---|---|
| H100, D's own New York day | 4.91% / +0.903 | 4.99% / +0.901 | 0.66% |
| H100, day before | 6.87% / -0.07 | 6.93% / -0.07 | 0.66% |
| B200, D's own New York day | 2.19% / +0.914 | 2.21% / +0.912 | 3.14% |
| B200, day before | 3.50% / +0.38 | 3.51% / +0.38 | 3.14% |

Result: no gain. Count weighting is very slightly worse in all four rows. The test cannot settle the rule: the two series are too close (at most 0.66% on H100), and offer counts are not trade volume. The plain mean stays. The D's-own-day rows depend on the publication time still being checked (E45).

## E47 (2026-12-29): do Ornn misses follow how busy the Vast.ai market is?

Hypothesis: the gap between Ornn and the replica moves with the rented share of verified GPUs, because a tighter market changes the mix of what trades. Replica: D's own New York day. log(published/replica) = a + b log(share), fitted on the first part of the development days, scored on the rest, against a constant alone. `python -m cit_replica.vast_share`.

| index, fit share of days | constant: later error | with rented share: later error | b |
|---|---|---|---|
| H100, 0.4 / 0.5 / 0.6 | 4.49 / 5.07 / 5.38% | 4.48 / 5.20 / 5.65% | -0.001 / +0.015 / +0.022 |
| B200, 0.4 / 0.5 / 0.6 | 2.63 / 2.05 / 2.26% | 2.90 / 2.02 / 2.14% | -0.016 / +0.002 / +0.009 |

Result: rejected. The slope is near zero, changes sign on B200 and never improves the error by more than 0.12 points. The constant rows differ slightly from E46 because the scale here is the mean log ratio.

## E48 (2026-12-29): does Compute Desk's blend follow a trailing average of market prices?

Hypothesis: the trade leg averages the trailing 14 days, so the daily change of the blend C = (P - 0.7 P previous) / 0.3 should move with the change of a trailing average of market prices. Proxy: rented, verified Vast.ai price (500.farm), days before publication only. Development days 2025-12-16 to 2026-11-25, about 228 changes each. `python -m cit_replica.desk_window`.

| series | largest correlation over windows of 1, 3, 7, 10, 14, 21, 28 days | at 14 days |
|---|---|---|
| DESKH100 | -0.117 (3 days) | -0.005 |
| DESKH200 | -0.073 (10 days) | -0.054 |
| DESKB200 | +0.068 (1 day) | -0.011 |

Result: rejected. No window passes the chance limit of 0.13 in any series. Vast.ai prices are not a usable stand-in for Desk's trades. The trade leg is at most 35% to 40% of the blend, so a weak link could still be hidden.

## E49 (2026-12-29): can other providers' prices close the gap the Vast.ai rule leaves?

Hypothesis: a mix of the Vast.ai rule (D's own New York day) with held provider price series fits Ornn better than the rule alone. Greedy geometric mix built on the first part of the development days, provider prices used from the next day. `python -m cit_replica.vast_mix`.

Result: rejected. At building shares 0.4, 0.5, 0.6 and 0.7, on H100 (all rows and SXM rows) and B200, the mix gives the Vast.ai series a weight of 1.0: no provider series reduces the first-part spread. Later error: H100 4.48 / 4.91 / 5.33 / 6.14%, B200 2.68 / 2.19 / 2.47 / 2.83%.

## E50 (2026-12-30): the frozen Ornn rule on H200 days it had never seen (06-08 to 09-29)

Hypothesis: if the E27 rule is Ornn's method, it follows H200 months that were unknown when it was fixed, with no fitted number. Values: a third party's public copy (SystemCapital/AI-Dashboard), found afterwards. `python -m cit_replica.vast_h200_old`.

105 of 113 days priced. Error 4.69%, daily-change correlation 0.726. By month: June 2.30% (correlation not computable), July 5.78% / 0.60, August 4.63% / 0.91, September 4.94% (not computable).

Result: the rule follows the series roughly but does not meet the target on either number. The copy is not the publisher's own file and was not checked against it for these dates.

## E51: does the first version of Ornn history follow a 16:00 New York cut-off? (2026-12-30)
Third-party GitHub copies hold two versions of Ornn's history: an earlier one stamped 20:00 UTC (16:00 New York; dates 06-27 to 10-03) and the later midnight one. On shared dates they differ (H100 1.8% root mean square, B200 1.0%, against our November copy). Hypothesis, fixed by the stamp before scoring: the frozen Vast.ai rule with its 24-hour window ending at 16:00 fits the earlier version, with no fitted number. `python -m cit_replica.ornn_first` (private/results/ornn_first.txt). 91 of 99 days priced (no Vast.ai history 09-01 to 09-08).

| series | 16:00 error / correlation | midnight error / correlation |
|---|---|---|
| H100 | 4.41% / 0.79 | 4.48% / 0.77 |
| B200 | 2.44% / 0.91 | 2.42% / 0.82 |
| H200 | 4.76% / 0.76 | 4.96% / 0.72 |

Result: partly supported. Daily moves match better at 16:00 on all three; level error barely changes. Choosing the hour after seeing scores, H100 and B200 peak 4 to 6 hours before midnight (correlation 0.86 and 0.92), H200 exactly at 16:00. B200 by month: July 1.17%, August 1.09%, September 4.58%. No series meets 1%.

## E52 (2026-12-30): is Ornn a damped or smoothed form of the Vast.ai rule?
Hypothesis: a smooth of the rule, or damping toward its own 30-day mean, fits Ornn better than the plain rule (H100 moves were too large on later days). Chosen on the first part of the development days, scored on the rest, no scale constant. `python -m cit_replica.vast_damp` (private/results/vast_damp.txt).
Result: rejected. The fit picks almost no smoothing (factor 0 to 0.05) and, for H100, slightly amplified moves (1.05 to 1.10). Later error at the half split: H100 4.74% against 4.62% plain, B200 2.26% both. Damping does not explain the H100 gap.

## E53 (2026-12-30): do hyperscaler on-demand list prices give SDH100_HS?
SDH100_HS is a newly found Silicon Data H100 sub-index, read here as "hyperscalers" (10 September days, 7.19 to 7.23; the December day is holdout and unused). Hypothesis: it is a mean or median of AWS, Azure, GCP and Oracle on-demand list prices (US or all regions). Eight rules fixed in advance, no scale. `python -m cit_replica.sd_hyperscaler` (private/results/sd_hyperscaler.txt).
Result: rejected. Every rule is too high: values 8.52 to 9.44, level error 18% to 31%. With these list prices the sub-index sits 15% to 24% lower, so it needs cheaper inputs (reserved, discounted or spot prices), unequal weights toward AWS and Azure, or an adjustment. Ten nearly flat days cannot say which.

## E54 (2026-12-30): do one-year reserved prices explain SDH100_HS?
Hypothesis: the sub-index (7.19 to 7.23) is a plain mean of hyperscaler on-demand and one-year reserved prices. Held: AWS (list of 28 July, convertible, no upfront) 6.88 on demand, 5.42 reserved; Azure (eastus, December fetch) 12.29 and 7.87. Three blends fixed in advance, no scale. `python -m cit_replica.sd_hyperscaler`.
Result: none meets 1%. Reserved only 6.64 (error 7.9%), all four prices 8.11 (12.6%), AWS only 6.15 (14.7%). Reserved prices are the right order of size, unlike on-demand alone (E53), but GCP and Oracle reserved prices are not held, so their part cannot be tested.

## E55 (2026-12-30): do smaller clouds' H200 list prices give SDH200_NEO?
Hypothesis: the sub-index (3.27 to 3.30 on 10 September days) is the mean or median of on-demand H200 list prices of at least 5 providers other than the four large clouds. Rules fixed in advance, no scale. `python -m cit_replica.sd_neocloud` (private/results/sd_neocloud.txt).
Result: not reproduced. Best is the pooled mean: 3.24 on average, level error 5.9%, but it swings 2.82 to 3.56 as the providers present change, while the index is flat. Carrying each provider's last price forward (checked afterwards) gives 3.13 to 3.78, so the close average is luck of coverage. Skypilot alone: 2.85 (13.5%). A flat published series over changing public lists again points to a fixed, curated provider set we do not hold.

## E56 (2026-12-30): how much weight can the large clouds have inside SDH100RT?
Hypothesis: SDH100RT = w x SDH100_HS + (1 - w) x an average of other providers' H100 list prices, with w > 0. Nine September days (index 2.65, large clouds 7.21). `python -m cit_replica.sd_hyperweight` (private/results/sd_hyperweight.txt).
Result: rejected for the held lists. Every average of the other providers (2.87 to 3.51) is already above the index, so w comes out between -0.25 and -0.01. With these prices no large-cloud weight can produce the level. It is positive only if the other inputs average below 2.65 or a downward adjustment is applied. This does not decide whether the large clouds are excluded.

## E57: when does the Ornn value stamped 12-29 appear? (2026-12-30)

Hypothesis (from E45): a value stamped D appears in the public feed only after day D has ended. One request at 05:07 UTC on 12-30 (00:07 in New York), compared with the one at 23:40 UTC on 12-29.

Result: the newest stamp is 12-28T05:00Z both times; no 12-29 value; the 89 dates the two replies share have identical values; the older reply's first date (09-30) has left the three-month window. So the newest public value was stamped 48 hours before the second request. A value published at the start of the day it is stamped with would have to be held back by more than 24 hours to be missing from both. This fits the own-day window but does not prove it, because the free feed may run late on purpose (it labels itself `public-3mo`). Next: one request after 12:00 UTC on 12-30 to see whether 12-29 has appeared.

## E58: a second free Ornn address gives a fresher value (2026-12-30)

Found through a public collector on GitHub (pradeepu191/gpu-price-mix). `api.ornnai.com/api/gpu/{chip}` answered without a key at 05:10 UTC with one current value per chip, all updated at 05:01:14 UTC on 12-30 (00:01 in New York): H100 2.68, H200 5.04, B200 7.90, B300 9.57, A100 0.90. The same service's daily list still ends at 12-28 (H100 2.62). Replies are in private/raw/ornn_feed/api_20261230/.

Written down before it can be checked: the value stamped 12-29, when it appears, is H100 2.68, H200 5.04, B200 7.90. If so, Ornn fixes a day's value one minute after that New York day ends, and the replica's own-day window has no look-ahead (question E45). If `last_updated` has moved an hour later, the address gives hourly values instead, which would help question 7.

Also checked: cherielilili/gpu-pricing-tracker as a second price history for August to October (question 24). Rejected: it keeps asking prices by region, usually one or two H100 offers.

**E58 follow-up (06:08 UTC, 12-30).** `last_updated` moved to 06:01:30 and H100 went from 2.68 to 2.91 (+8.6% in one hour). So this address gives hourly values, and the conditional prediction above (12-29 daily equals 2.68) is withdrawn. New inference, not yet tested: the daily value averages hourly values that can swing by several per cent, so question E45 stays open and question 7 (within-day weighting) could be tested with a day or more of hourly values. We hold two H100 readings only.

## E59: the 12-29 Ornn values, and the first forward day of the frozen rules (2026-12-30)

The daily list showed 12-29 between 05:09 and 06:09 UTC on 12-30, an hour or so after that New York day ended: H100 2.68, H200 4.75, B200 7.84, B300 9.67, A100 0.92. It was absent at 23:40 on 12-29 and at 05:07. So the value stamped D becomes public after day D, and the own-day window is not look-ahead as far as public timing shows (question E45; it cannot show how Ornn computes it). The 05:01 current values of E58 equal the daily value only for H100 (H200 5.04 against 4.75, B200 7.90 against 7.84).

Frozen rules on 12-29 (`python -m cit_replica.vast_forward`, private/results/vast_forward.txt; history points held before were unchanged by the refresh):

| rule | miss on 12-29 |
|---|---|
| H100 primary (E27) | +10.3% |
| H100 SXM and PCIe by rented count (E29) | +8.1% |
| B200 primary | +0.52% |
| B200 window +2h (E43) | +0.52% (window makes no difference that day) |

One day: no verdict, and no correlation. The E29 candidate's definition (H100 SXM plus H100 PCIE) was recovered by reproducing its development figures, 2.75% and 3.66%. H100 is further off than on any earlier average (5.85% on 11-27 to 12-28; 9.1% on 12-28).

## E60: does Ornn average the three Vast.ai price levels with less pull from the expensive end? (2026-12-30)

Hypothesis: the H100 gap comes from the 90th percentile (10th percentile has been $1.73 and the median about $2.33 for weeks, so the plain mean moves with the expensive tail). A power mean with exponent k below 1 should follow Ornn more closely than the plain mean (k = 1). Development days from 2025-12-15 to 2026-11-26; days 11-27 to 12-29 already seen. `python -m cit_replica.vast_power`.

| index | k = 1, before August | k = 0.5, before August | k = 1, from August | k = 0.5, from August |
|---|---|---|---|---|
| H100 (228 / 110 days) | 1.55% / 0.941 | 2.84% / 0.931 | 5.46% / 0.904 | 2.45% / 0.905 |
| B200 (228 / 110 days) | 2.03% / 0.919 | 3.08% / 0.902 | 2.65% / 0.850 | 3.03% / 0.849 |
| H200 (from August only, 58 days) | - | - | 5.85% / 0.866 | 2.87% / 0.892 |

Each cell is error / daily-change correlation. Month by month the best H100 exponent is 1.0 to 1.3 from December to July and 0.4 to 0.6 from August to December. The older H200 copy (E50, not used to find this) goes the same way in July to September (error 5.8, 4.6, 4.9% with k = 1; 4.2, 2.9, 4.0% with k = 0.5) and the other way in June (2.3% to 3.1%). H100 days 11-27 to 12-29: 6.03% to 2.53%.

Result: supported for H100 and H200 from about July or August 2026, not for B200. It reads as a change in Ornn's averaging or filtering around mid-summer, though no notice of such a change was found (E37). It does not reach 1%. The k = 0.5 rule is frozen for H100 and H200 and scored only on days from 2026-12-30 (`vast_forward`). Also seen: with the plain mean H100 is inside 1% in each month from January to April 2026 (0.48 to 0.92%), which are development days.

## E61: an outlier filter against the last value, and the date the H100 rule changed (2026-12-30)

Hypotheses: from August Ornn (a) caps the 90th percentile at a multiple of its own previous value, (b) caps it at a multiple of the median, (c) blends with its previous value, or (d) simply gives the 90th percentile less weight. Constant chosen on 08-01..09-30, scored on 10-01..11-26, H100. (a) and (c) use published values, so they are diagnostics. Scratch script, not kept; development days only.

| rule | chosen constant | Aug-Sep error | Oct-Nov error / corr |
|---|---|---|---|
| power mean (E60) | k = 0.50 | 2.66% | 2.24% / 0.92 |
| 90th percentile weight below 1 | 0.80 | 2.99% | 2.21% / 0.93 |
| cap at multiple of previous value | 1.55 | 3.22% | 4.59% / 0.45 |
| cap at multiple of median | 1.80 | 3.36% | 6.93% / 0.56 |
| blend with previous value | 0.60 | 3.82% | 3.95% / 0.50 |

Change date: taking the plain mean before a day and the square-root mean from it, the squared error is smallest for 2026-08-15. On that day the published H100 value fell from 2.78 to 2.63 (-5.4%) while the plain mean fell 0.9%. 08-14 fits almost as well (1.799% against 1.796% over the whole history). Plain mean to 08-14: 1.55% / 0.926 over 242 days. From 08-15: plain 5.81%, square-root 2.30% / 0.913 (96 days). B200 shows no step on that date.

Result: (a) to (c) rejected. (d) fits as well as the power mean on Oct-Nov, so the data cannot tell the two apart. The H100 rule appears to change on about 2026-08-15, in-sample and picked from many dates.

Review (gpt-6.3-astra, read-only, 2026-12-30): weights 25/50/25 on p10/median/p90 do about as well as the square-root mean (H100 from 08-15: 2.51% against 2.30%; H200: 2.47% against 2.87%; 11-27 to 12-29 both: 3.08% each), so k = 0.5 is not identified. A constant 0.95 on the plain mean recovers most of the gain from August (H100 2.58%, H200 3.80%). The older H200 copy puts the best switch at 07-14, not 08-15, so a common change date is not shown. All series lack about 192 hours around 09-01 to 09-08. The 25/50/25 rule is added to `vast_forward` beside the square-root mean, both scored from 12-30 only.
From August the 25/50/25 weights also help B200 (2.65% / 0.85 to 1.92% / 0.89), which the square-root mean does not, and give H200 2.47% / 0.92; before August they are worse on H100 (3.26%) and B200 (3.66%). B200 is added to the forward test for this rule too.

## E62 (2026-12-30): does a shift in the host mix explain the H100 drift?
Hypothesis: from August the drift comes from a change in which hosts are rented (data-centre or not, machine size). If so, holding the pre-August mix fixed removes it. Data: 500.farm `v2_` series (rented, verified), cells of data-centre x GPUs per machine, mean of the three price levels per cell. Days 2025-12-15 to 11-26. Error against published values / daily-change correlation, from 1 August (110 days; H200 58 days):

| Rule | H100 | H200 | B200 |
|---|---|---|---|
| Plain mean of three levels (current rule) | 5.46% / 0.90 | 5.85% / 0.87 | 2.65% / 0.85 |
| Cells weighted by GPUs rented that day | 4.73% / 0.89 | 3.24% / 0.92 | 1.56% / 0.91 |
| Cells weighted by the fixed pre-August mix | 13.28% / 0.73 | no earlier data | 1.67% / 0.89 |

Before August the plain mean is best: H100 1.55% (cells weighted by rented GPUs 3.32%, fixed mix 5.23%), B200 2.03% (2.85%, 6.05%).
Result: **hypothesis rejected for H100.** The mix did shift (private 8-GPU machines fell from 44% to 25% of rented verified H100), but holding it fixed makes the fit much worse. From August, weighting cells by rented GPUs helps H200 and B200 and barely helps H100. That was seen after the fact on days already used, so it is a lead, not a rule.
Also checked: Vast.ai's "August 2026 Product Update" (dated 2026-08-07, https://vast.ai/article/august-2026-product-update, read by a fetch agent) reports expanded B200 supply and no change to H100 pricing, verification or fees.

## E63 (2026-12-30): do the E60 and E62 rules carry over to a series they were not chosen on (A100)?
Hypothesis: if a rule reflects how Ornn calculates, it should beat the plain mean on A100 (SXM4) from August too. These rules had not been scored on A100. Days 2025-12-15 to 11-26. Error / daily-change correlation.

| Rule | before August (228 days) | from August (110 days) |
|---|---|---|
| Plain mean | 1.47% / 0.75 | 3.13% / 0.82 |
| Weights 25/50/25 | 2.07% / 0.73 | 2.62% / 0.82 |
| Square-root power mean | 3.25% / 0.74 | 3.44% / 0.81 |
| Cells weighted by rented GPUs (221 days before) | 3.33% / 0.63 | 2.31% / 0.80 |

Result: **the square-root mean does not carry over** (worse than plain in both periods). 25/50/25 and rented-GPU weighting each beat plain from August and lose before it. No rule reaches 1% on A100. Retrospective: A100 values had been seen.

## E64 (2026-12-30): does the CF Benchmarks draft H100 rule reproduce one of our three indexes?

Source: "CF H100 Neo-Cloud GPU Compute Index", version 1.0 dated 28 July 2026, marked a draft for internal discussion (docs.cfbenchmarks.com/CF%20GPU%20Rental%20Series%20Methodology%20Guide.pdf, read 2026-12-30; copy in private/documents). It is a different index from our three, but the only H100 rule found with the panel and every parameter written out: equal weight per on-demand H100 SXM quote, 25% cap per provider, 33% gate on a provider's own move, 60% gate against the panel median, at least five providers, no smoothing.

Hypothesis: a rule of this form on the quotes we hold follows SDH100RT, DESKH100 or ORNNH100. Test: SkyPilot catalogue history at 16:30 New York, panel providers only, development days only. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.cf_rule`.

| Target | Error, nothing fitted | Later-half error, one scale from first half | Daily-change correlation | Days (below five providers) |
|---|---|---|---|---|
| SDH100RT | 10.2% (without cap 10.3%) | 10.2% (8.6%) | +0.09 (+0.06) | 343 (18) |
| DESKH100 | 17.3% (18.0%) | 10.0% (7.6%) | +0.08 (+0.09) | 239 (9) |
| ORNNH100 | 28.3% (28.8%) | 25.6% (24.2%) | -0.06 (-0.08) | 347 (17) |

Result: rejected for all three. The cap does not rescue it. Limits: the catalogue history is not the set of live APIs the guide names (Vast.ai is a handful of rows with no verified flag; several providers have thin or missing listings), so this does not test CF's own index, only whether its rule on our inputs explains the others. Not independently reviewed (a rejection, no claim built on it).

## E65 (2026-12-30): the frozen Compute Desk rules on December days
Hypothesis: the DESKH100 price mix from E23 (first half 4.1% spread, later days 3.7%) and the E21 Shadeform rule hold on 1 to 29 December, which played no part in choosing or scaling them. Scale from the first half of the days to 11-30; 30/70 step; prices used from the next day. Command: `PYTHONPATH=src .venv/bin/python -m cit_replica.desk_december` (private/results/desk_december.txt). 20 December publication days. The December values had already been downloaded on 12-29, so this is a retrospective check of frozen rules, not a registered holdout.

| Rule | December level error | Change correlation | Days priced |
|---|---|---|---|
| DESKH100, first recorded mix (0.567 Lambda, 0.333 Shadeform, 0.100 GCP spot) | **1.75%** | +0.19 | 20 of 20 |
| DESKH100, E21 Shadeform alone | 5.54% | -0.28 | 20 of 20 |
| DESKH100, last November value held | 2.51% | none | 20 of 20 |
| DESKH100, mix after the E45 fix | not scorable | - | 0 of 20 |
| DESKH200, mix | 1.67% | +0.73 | 3 of 20 (too few to count) |
| DESKB200, mix | not scorable | - | 0 of 20 |
| Last November value held: DESKH200, DESKB200 | 3.92%, 4.05% | none | 20 of 20 |

Result: target not met. The first recorded H100 mix is the only rule that runs through December: 1.75% against the 1% target, a little better than holding November's value, and its daily changes barely follow the index (+0.19). The E21 rule fails. The mixes built after the E45 fix lean on series that stopped (RunPod spot on 2026-10-08; the Wayback-collected RunPod and Together pages on 11-02), so they cannot be run now. The first recorded weights were chosen with same-day prices (the flaw E45 fixed, within development days only); on later development days with next-day prices they give 3.80% and +0.15.

## E66 (2026-12-30): Desk mixes from series still published, frozen
Hypothesis: the E23 recipe restricted to series observed in the 14 days before 11-30 gives mixes that can be run on new days and keep their 3.5% to 5% error. Weights and scale from days to 11-30. December was already seen in E65, so its figures describe, not confirm. `PYTHONPATH=src .venv/bin/python -m cit_replica.desk_live` (private/results/desk_live.txt).

| Index | Frozen mix (30/70 step unless noted) x scale | Later development days | December |
|---|---|---|---|
| DESKH100 | 0.567 Lambda, 0.343 Shadeform, 0.090 GCP spot x 1.422685 | 3.84%, +0.14 | 1.65%, +0.19 |
| DESKH200 | 0.486 RunPod, 0.324 GCP spot, 0.190 Shadeform x 1.505062 | 4.10%, -0.10 | 5.04%, -0.22 |
| DESKB200 | 0.432 RunPod, 0.288 Shadeform, 0.180 Prime Intellect, 0.100 GCP spot (no step) x 1.229662 | 4.79%, +0.29 (92 of 119 days) | 15.41%, -0.34 |

All series are SkyPilot's; on-demand unless marked spot; prices used from the next day. Result: rejected for H200 and B200, which miss December by 5% and 15% (worse than holding November's value, 3.92% and 4.05%). H100 stays near 1.7%, above 1%. A constant multiple of list prices is not the Desk method. The three are frozen as written and judged on days from 2026-12-30.

## E67 (2026-12-30): does Ornn publish its own trades without an account?
Hypothesis: the marketplace API documented at docs.ornn.com has an endpoint open without a key that shows trades feeding OCPI. Test: read the published OpenAPI file (private/documents/ornn/dl_2026-12-30_v0/openapi.yaml).
Result: rejected. 145 operations, 0 marked as open without a key; the file sets a key requirement for the whole API. It does show that the trade feed exists: "list recent trades" returns up to 50 fills per GPU type with price, GPUs, time and region, and there are order books. Whether these fills enter OCPI, and what account approval they need, is not stated. Owner request added to NEEDS_HUMAN.md.

## E68 (2026-12-30): publicly disclosed term deals against Desk
Hypothesis: disclosed contract rates sit within 10% of the Desk value on the deal date, so they could be an input.
Data: deals_new.csv rows with one chip and a computable USD per GPU-hour (5, two added today: HIVE B200, Corvex H200; Corvex assumes 8 GPUs a server), Desk value within 3 days. Code: src/cit_replica/deal_gap.py, output private/results/deal_gap.txt.
Result: deal/Desk ratios 0.66, 0.66, 0.85, 0.92, 0.96; median 0.85; 2 of 5 within 10%. Rejected.
Also: 5 dated points in 11 months cannot move a daily index. Deals stay a level cross-check, not an input. Desk says its index is on-demand style; term contracts being cheaper is what one would expect (interpretation, not tested).

## E69 (2026-12-30): why B200 daily moves match at 0.68 late in the year (question 23b)
Hypothesis: the copy did not get noisier; the published B200 index simply moved less.
Data: days already seen, E27 rule. Code: src/cit_replica/b200_signal.py, output private/results/b200_signal.txt.
| B200 window | published daily moves (sd) | replica miss in moves (sd) | correlation |
|---|---|---|---|
| 2025-12-15 to 07-31 | 4.19% | 1.69% | 0.92 |
| 08-01 to 11-26 | 2.32% | 1.23% | 0.85 |
| 11-27 to 12-28 | 0.91% | 0.71% | 0.68 |
Result: confirmed. The miss fell (1.69 to 0.71%) while the index's own moves fell faster (4.19 to 0.91%). In a calm stretch the 0.9 target needs a miss in daily moves of about 0.4% for B200. H100 differs: its miss rose to 3.37% on 11-27 to 12-28.

## E70 (2026-12-30): is the late-2026 H100 miss a few bad days? (question 23a)
Hypothesis: a few days carry the miss in daily moves. Diagnostic on days already seen, E27 rule. Code: src/cit_replica/h100_jumps.py, output private/results/h100_jumps.txt.
Result: worst 3 days carry 20% of the squared miss before August (228 changes), 17% for 08-01 to 11-26 (117), 40% for 11-27 to 12-28 (31). The late three are 12-16 (-7.7%), 12-21 (+6.6%), 12-23 (-6.1%). Partly confirmed: more concentrated than before, but 60% is still spread over the other days, so fixing three dates would not reach the target. Cause of those dates not tested.

## E71 (2026-12-30): what happened on the three bad H100 dates (follows E70)
Hypothesis: one of the three Vast.ai price levels moved alone on those days. Diagnostic on seen days.
| date | p10 | median | p90, day before to day | replica move | published move |
|---|---|---|---|---|---|
| 12-16 | 1.73 flat | 2.38 to 2.35 | 4.53 to 3.65 | -11% | -3% |
| 12-21 | 1.73 flat | 2.33 flat | 4.23 to 5.44 | +14% | +7% |
| 12-23 | 1.73 flat | 2.33 to 2.32 | 5.21 to 4.02 | -14% | -8% |
Result: confirmed. All three are swings in the dear end (p90) with the cheap and middle prices flat; Ornn followed them at about a third to a half of our strength. Consistent with the two rules frozen under E60 that give p90 less weight; they are judged from 12-30 and are not changed.

## E72 (2026-12-30): how strongly Ornn follows each Vast.ai price level, by window
Hypothesis: the weight on the 90th percentile price is below one third and has fallen. Least squares of published daily changes on the three levels' changes (plain mean = 0.33 each). Days already seen. Code: src/cit_replica/level_weights.py, output private/results/level_weights.txt.
| p90 weight | 12-15 to 07-31 (226) | 08-01 to 11-26 (108) | 11-27 to 12-28 (31) |
|---|---|---|---|
| H100 | 0.35 | 0.25 | 0.17 |
| B200 | 0.33 | 0.20 | 0.17 |
Result: confirmed for both chips, without standard errors. The late H100 p10 and median weights (2.33, 1.00) mean nothing: p10 did not move and the median barely did. The E60 rules give p90 a weight of 0.25 (25/50/25) or a smaller pull (square-root mean); they stay frozen.

## E73 (2026-12-30): is the fall in the p90 weight (E72) larger than chance?
Hypothesis: the fall from the first window to the last exceeds two combined standard errors. Block bootstrap (5 changes, 2000 draws), added to level_weights.py; output as E72.
Result: H100 0.35 (se 0.01) to 0.17 (se 0.01): 0.18 fall, about 13 combined se. B200 0.33 (se 0.03) to 0.17 (se 0.06): 0.16 fall, about 2.4 se. Confirmed, strongly for H100 and weakly for B200. The errors cover day-to-day noise only, not a wrong choice of inputs.

## E74 (2026-12-30): does Ornn discount the dear level when it is stretched? (why the weight fell, E72)
Hypothesis: the p90 weight is lower when p90/median is high, for both chips, as a trim of extreme prices would give. Days 12-15-2025 to 12-28-2026, already seen. Code: src/cit_replica/p90_stretch.py, output private/results/p90_stretch.txt.
Result: H100 low stretch 0.32 (se 0.03), high 0.24 (se 0.01), split at 1.57. B200 low 0.28 (se 0.03), high 0.33 (se 0.04), split at 1.17. Not supported as a general rule: only H100 shows it, and its stretched days may simply be the later ones (not separated). Why the weight fell stays open.

## E75 (2026-12-30): did Ornn announce a method change around August? (why the weight fell, E72)
Hypothesis: a published change to the OCPI method near August explains the lower p90 weight.
Test: one web search, plus the change log already read on 12-29 (methodology/ornn/EVIDENCE.md). No Ornn or blocked site fetched today.
Result: 0 logged changes after the initial publication of 2026-07-24 (version 1.0); the search found no announcement either. Not supported. An unannounced change, or a change in which rentals reach Ornn's venues, stays possible; 07-24 is when the text was first published on data.ornn.com, so it cannot show what the method was before.

## E76 (2026-12-30): refit the Ornn weights and scale each month on past values only
Hypothesis: a monthly refit on the 30, 60 or 90 days before the month brings H100 tracking error below the 2.44% of the square-root mean from August, and below 1% for some series. No value of the predicted month is used. Days already seen. Code: src/cit_replica/rolling_fit.py, output private/results/rolling_fit.txt.
Result: rejected. H100 from August: best refit 2.87% (correlation 0.900), worse than the unfitted square-root mean (2.44%); March to December best 2.67% against 2.85%. B200 from August: best 1.82% (0.906, 25/50/25 with a 60-day scale), but the same rule gives 3.39% from March, so it is one of many variants picked after the fact. H200 (November and December, 58 days): best 2.99%. No rule reaches 1%. The missing part is not a slowly drifting weight or markup that past values can supply. Nothing frozen.

## E77 (2026-12-30): does counting other Vast.ai hosts explain the drift since August?
Hypothesis: a share of another host group (unverified rented, all rented, listed but not rented) mixed into the rented verified price, share chosen on August and September, brings H100 below the 2.24% that the square-root mean gets on October to 26 November, without losing daily-change correlation. Days already seen. Code: src/cit_replica/host_mix.py, output private/results/host_mix.txt.
Result: rejected. H100 with 20% unverified rentals: error 3.78% on October to November (5.47% without), but correlation falls from 0.93 to 0.85, and unverified data covers only 13 of the 32 days from 27 November. It lowers the level, which is the right direction, but fits worse than giving the 90th percentile less weight. B200: no group helps consistently. Nothing frozen.

## E78 (2026-12-30): do offers that disappear between snapshots follow Ornn?
Hypothesis: an offer listed in one Vast.ai snapshot and gone from the next was rented, so the GPU-weighted price of those offers follows Ornn H100 and B200 better than the rented-price levels, with daily-change correlation of at least 0.9. One scale constant fitted to 31 October, scored on November and on 27 November to 28 December (days already seen). Data: github.com/leonidas7806/gpu-price-tracker, about three snapshots a day from 16 September, kept in private/. Code: src/cit_replica/vast_taken.py, output private/results/vast_taken.txt.
Result: rejected. H100 error 16% to 26%, correlation -0.14 to +0.17. B200 error 4.8% on 1-26 November (correlation 0.56) and 6.2% after (0.05). Using all listed offers instead is no better. Three snapshots a day miss short rentals, and a vanished offer can also be a host going offline, so this says that this stand-in for rentals does not work, not that Ornn ignores rentals. A second public tracker (woodsonl/gpu-pricing-tracker, February to 21 October, listed prices only, one a day) was saved and not used. Neither starts before August with rented prices, so question 24 stays open.

## E79 (2026-12-30): a second set of listed prices (February to October) against Silicon Data and Compute Desk
Hypothesis: the daily listed prices saved by github.com/woodsonl/gpu-pricing-tracker (kept in private/), a source not tried before, follow Silicon Data or Compute Desk: replica within 1% with daily-change correlation of at least 0.9. Rules fixed before scoring: mean on-demand median price per provider and day, carried up to 30 days; providers other than hyperscalers and Vast.ai combined by mean or median; one scale constant fitted to 31 July, scored 1 August to 21 October (days already seen). Code: src/cit_replica/woodsonl_listed.py, output private/results/woodsonl_listed.txt.
Result: rejected for all six. Silicon Data H100 6.9% to 13.4% (correlation -0.10 to -0.20), A100 5.0% to 8.3% (-0.03), B200 9.8% to 10.0% (-0.08 to +0.02). Desk H100 4.6% to 11.7% (+0.12 to +0.19), H200 17% (+0.41 to +0.43), B200 3.9% to 9.4% (-0.26 to -0.32). Same verdict as the listed-price sources tried before; it adds no evidence that a missing list-price source is the gap.

## E80 (2026-12-30): does a second Vast.ai history show the August break (question 24)?
Hypothesis: if the break in published/Vast.ai price is a change in Ornn and not a fault in the 500.farm history, the same ratio against another Vast.ai history shifts the same way (H100 and A100 down, B200 up), by more than that history's own scatter. Data: Vast.ai on-demand asking prices from woodsonl/gpu-pricing-tracker, offer-weighted. Windows as in E35 (1 July to 14 August; 15 September onward, ending 21 October). Code: src/cit_replica/woodsonl_break.py, output private/results/woodsonl_break.txt.
Result: cannot decide. H100 -21% (middle-half scatter 22% before, 38% after), A100 -10% (11%, 21%), B200 -3% (17%, 22%), against -6.4%, -1.8% and +2.6% with rented prices. Every shift is within the scatter, and B200 moves the other way. Asking prices are too noisy to stand in for rented ones, as E35 found with a different source. Question 24 stays open and still needs a second history of rented prices.

## E81 (2026-12-30): the one planned feed request after 12:00 UTC (question E45)
Hypothesis: the free history now holds the 12-29 value, the same as in the daily list (2.68), and has not rewritten earlier days since 05:07 UTC. One request at 12:01 UTC to data.ornn.com (H100).
Result: confirmed. 90 values, newest 12-29 = 2.68; all 89 dates shared with the 05:07 reply are identical. The value was not there at 05:07 and is by 12:01, which fits E59 (public between 05:09 and 06:09 on the daily list). No sign of look-ahead in the replica's own-day window; public timing cannot show how Ornn computes the value. No further request planned.

## E82 (2026-12-30): does the cell-weighted rule (E62) hold on later days?
Hypothesis: weighting data-centre x machine-size cells by rented GPUs, picked out in E62 on days up to 26 November, also beats the plain mean on 27 November to 29 December. Code: src/cit_replica/vast_cells.py, output private/results/vast_cells.txt. Also run with the two level mixes frozen in E60 applied inside each cell.
Error against published values / daily-change correlation, 27 November to 29 December (33 days):

| Rule | H100 | H200 | B200 |
|---|---|---|---|
| No cells, plain mean | 6.03% / 0.93 | 4.95% / 0.80 | 1.05% / 0.71 |
| Cells, plain mean | 1.39% / 0.97 | 2.88% / 0.93 | 1.19% / 0.76 |
| Cells, square-root mean | 1.50% / 0.97 | 2.06% / 0.94 | 1.00% / 0.77 |
| Cells, 25/50/25 | 1.38% / 0.97 | 1.49% / 0.95 | 0.67% / 0.79 |

On 1 August to 26 November the 25/50/25 cells give H100 2.96% / 0.91, H200 2.30% / 0.95, B200 1.51% / 0.90.
Result: the closest Ornn fit so far, **not independently confirmed** (the later days had already been examined, and the mix was picked among three on them). Shifting the price window by one day either way destroys the daily-change match (H100 25/50/25: 0.97 to -0.32 or -0.22; the -0.33 / -0.15 first written here belonged to plain cells), so the fit is not a slow common trend. **The target is not met:** H100 and H200 are above 1% error and B200's correlation is below 0.9. Cautions: the later days had been looked at with other rules, so they are not untouched; before August the plain mean without cells is better (E62), so the rule describes Ornn since August only. Frozen for days from 30 December.

Review (gpt-6.3-astra, private/codex/15-review-e82.jsonl): all 12 table entries reproduce; fails as independent confirmation. Also found: (a) the hourly points are trailing averages, so the 00:00-23:00 'day' covers 23:00 the evening before to 23:00; with the exact calendar day the 25/50/25 errors are H100 1.41%, H200 1.43%, B200 0.66% (reviewer's computation); (b) cells with a price missing are dropped silently (H200: 4.8% of rented GPU-hours); (c) E60 and E82 count daily changes differently across gaps (the late window has no gaps). The frozen rule is left as is.

## E83 (2026-12-30): does the frozen E82 cell rule carry over to Ornn A100?
Hypothesis, fixed before scoring: the E82 rule with nothing changed (25/50/25 mix inside data-centre x machine-size cells, weighted by rented GPUs) on A100 SXM4 beats the plain mean without cells on A100, a series the cell rule had never been tried on. A100 values had been seen with other rules. Code: src/cit_replica/vast_cells_a100.py, output private/results/vast_cells_a100.txt. A100 price history refreshed first.
27 November to 29 December (33 days): no cells 2.31% / 0.80; cells plain 1.76% / 0.89; cells 25/50/25 1.92% / 0.91. 1 August to 26 November (110 days): 3.13% / 0.82; 2.31% / 0.81; 2.36% / 0.78. PCIe cards alone 19% to 24% error; both cards pooled 5.9% to 6.8%.
Result: **partly confirmed**. Cell weighting lowers the error in both windows. The 25/50/25 mix is no better than the plain mean inside cells on A100, so this does not support that mix. The target is not met on error. Ornn A100 follows the SXM4 card far better than PCIe (inferred). Nothing new frozen.

## E84 (2026-12-30): in the E82 cell rule, does weighting by rented GPUs matter?
Hypothesis: cells weighted by the number of GPUs rented fit better than cells weighted by the square root of that number or equally. Same cells and 25/50/25 mix as E82. All days had been seen. Code: src/cit_replica/vast_cells_weights.py, output private/results/vast_cells_weights.txt.
27 November to 29 December (33 days), error / daily-change correlation:

| Cell weights | H100 | H200 | B200 |
|---|---|---|---|
| Rented GPUs | 1.38% / 0.97 | 1.49% / 0.95 | 0.67% / 0.79 |
| Square root | 1.68% / 0.97 | 3.09% / 0.92 | 0.82% / 0.77 |
| Equal | 3.16% / 0.94 | 7.19% / 0.47 | 3.28% / 0.49 |

Same order on 1 August to 26 November (H100 2.96, 3.32, 5.67; H200 2.30, 5.76, 10.81; B200 1.51, 1.64, 3.50).
Result: **confirmed** on these days. Weighting by rented GPUs is what makes the cell rule work, which is what a transaction-weighted index would do (inferred: Ornn's own weighting is not observed). Leaving one cell out: the large-machine cells (8 or more GPUs) carry the fit; the 1-3 GPU cell barely matters for H200 and B200. Target still not met; no frozen rule changed.

## E85 (2026-12-31T13:21:40Z): is the error left in the cell rule a constant offset?

Hypothesis: most of the E82 rule's remaining error on H100 and H200 is a constant level offset, and removing the offset measured on 1 August to 26 November brings later days under 1%. Code: `vast_cells_bias.py`.

| Series | offset, earlier | offset, later | scatter, later | later error with earlier offset removed |
|---|---|---|---|---|
| H100 | +1.08% | -0.86% | 1.08% | 2.20% |
| H200 | +1.05% | +0.49% | 1.40% | 1.49% |
| B200 | -0.20% | +0.00% | 0.67% | 0.70% |

Result: **rejected**. The offset is not stable (H100 changes sign), and the scatter alone on later days is above 1% for H100 and H200, so no constant correction can reach the target there. No frozen rule changed.

## E86 (2026-12-31T13:28:22Z): first forward test of the frozen rules, day 2026-12-30

Hypothesis: the frozen Ornn and Compute Desk rules are within 1% on a day none of them had seen. Code: the frozen modules unchanged (`vast_forward.py`, `vast_cells.py`, `vast_cells_a100.py`) and `desk_forward.py` for the E66 mixes. Values: Ornn public daily feed and Compute Desk, retrieved 2026-12-31; Vast.ai history refreshed the same day (earlier periods changed by at most 0.03 points). One day, so the number is the size of one miss and daily-change correlation is not defined.

| Frozen rule | H100 | H200 | B200 |
|---|---|---|---|
| E82 cells, 25/50/25 | -1.11% | +3.38% | -1.71% |
| Cells, plain mean | 1.09% | 3.85% | 1.11% |
| No cells, plain mean | +10.75% | 0.01% | +0.38% |
| Square-root mean | +4.66% | -1.36% | |
| 25/50/25, no cells | +3.96% | -3.57% | -0.58% |
| Compute Desk E66 mix | +1.53% | -1.61% | -23.07% |

(Unsigned entries are error sizes; vast_forward 12-29 and 12-30 together: H100 10.51%, B200 0.46%.) Ornn A100 (SXM4) cell rule: 1.29%. In the E66 table the figure after each Desk mix is a divisor (mix / published), not a multiplier.

Result: **target not met**. No frozen candidate is within 1% on H100. H200 is within 1% only for the no-cells plain mean, which missed late-period days by 4.96%. B200 is within 1% for the no-cells rules, not for the E82 candidate. Silicon Data's frozen rule is not yet due. No rule changed.

## E87 (2026-12-31T13:29:24Z): why did the frozen Desk B200 mix miss by 23% on 12-30?

Hypothesis: one input price broke, and holding it at its 11-30 value brings the miss near zero. Method: trace the frozen E66 mix and its four inputs; rerun 12-30 with the changed input held. Diagnostic on days already seen.

The mix missed by -5.9% on 10-30, -8.9% on 11-30, -12.2% on 12-15 and -23.1% on 12-30. Its Shadeform input (weight 0.288) stepped from 10.12 to 6.69 on 12-14; the other three barely moved. With Shadeform held: -13.5%. From 11-30 to 12-30 Desk B200 rose 7.2% while Ornn B200 fell 16.0% and the Vast.ai rented cell level fell 18.7% (22 days; daily-change correlation with Desk -0.31 and -0.15).

Result: **rejected**. The broken input explains about half; the rest is that Desk B200 rose in December while the list prices held did not and rented-market prices fell. Ornn-style rented prices are no guide to Desk B200. No frozen rule changed.

## E88 (2026-12-31T13:29:49Z): do the held B200 prices rise broadly in December, as Desk B200 did?

Hypothesis: Desk B200's 7.2% rise from 11-30 to 12-30 shows as a broad rise across held B200 price series. Method: change of every held series observed within 5 days of both ends (125 series; 142 lacked one end). Diagnostic on days already seen.

27 rose 4% or more, 29 fell 4% or more, 66 moved less than 1%. Result: **rejected**: there is no broad rise. Single series rose far more (spot prices of Nebius, Nebulablock), but choosing one out of 125 to fit one month would be chance fitting, so none is added to any mix.

## E89 (2026-12-31T13:31:04Z): does the cell rule fit better with a day that ends early?

Hypothesis: moving the E82 rule's day window back by some hours (0 to 10) lowers the Ornn error. Shift chosen on 1 August to 26 November, scored on 27 November to 29 December (seen before). Code: `vast_cells_window.py`.

| Series | chosen shift | error / correlation, chosen on | later | later, unshifted |
|---|---|---|---|---|
| H100 | 0 h | 2.96% / 0.91 | 1.38% / 0.97 | same |
| H200 | 0 h | 2.30% / 0.95 | 1.52% / 0.95 | same |
| B200 | -2 h | 1.51% / 0.89 | 0.68% / 0.78 | 0.67% / 0.79 |

Result: **rejected**. The New York calendar day is already the best window. No frozen rule changed.

## E90 (2026-12-31T13:32:31Z): does Ornn blend in the previous day's market price?

Hypothesis: mixing the E82 rule of day D-1 into day D lowers the Ornn error. Weight (0 to 0.60) chosen on 1 August to 26 November, scored on 27 November to 29 December (seen before). Code: `vast_cells_memory.py`.

| Series | chosen weight | error chosen on (no blend) | later error / correlation | later, no blend |
|---|---|---|---|---|
| H100 | 0.00 | 2.96% (2.96%) | 1.38% / 0.97 | same |
| H200 | 0.05 | 2.28% (2.30%) | 1.49% / 0.95 | 1.52% / 0.95 |
| B200 | 0.15 | 1.47% (1.51%) | 0.68% / 0.78 | 0.67% / 0.79 |

Result: **rejected**: gains are at most 0.04 points, so Ornn's value is in line with each day's own prices. No frozen rule changed.

## E91 (2026-12-31T13:33:57Z): do unverified rented hosts belong in the cell rule?

Hypothesis: adding the unverified rented cells, their rented-GPU counts scaled by 0 to 1, lowers the Ornn error. Factor chosen on 1 August to 26 November, scored on 27 November to 29 December (seen before). Code: `vast_cells_unverified.py`.

| Series | chosen factor | error chosen on (verified only) | later error / correlation | later, verified only |
|---|---|---|---|---|
| H100 | 0.1 | 2.79% (2.96%) | 2.29% / 0.93 | 1.38% / 0.97 |
| H200 | 0.1 | 2.23% (2.30%) | 1.43% / 0.95 | 1.52% / 0.95 |
| B200 | 0.1 | 1.51% (1.51%) | 0.67% / 0.78 | 0.67% / 0.79 |

Result: **rejected**. The small gain on the choosing days makes H100 much worse afterwards. No frozen rule changed.

## E92 (2026-12-31T13:34:57Z): should the cheap and dear prices carry unequal weight in the cell rule?

Hypothesis: giving the 10th percentile more or less than the 90th (sum 0.5, median 0.5) lowers the Ornn error. Low-price weight 0 to 0.5 chosen on 1 August to 26 November. Code: `vast_cells_tilt.py`.

All three series chose 0.25 (equal tails): H100 2.96%, H200 2.30%, B200 1.51% on the choosing days, later figures unchanged.

Result: **rejected**. Equal tails, as frozen in E82, are already best. No frozen rule changed.

## E93 (2026-12-31T13:36:14Z): does a cap on one cell's weight improve the cell rule?

Hypothesis: Ornn limits how much one cell can weigh, as other index rules limit one provider.
Test (`src/cit_replica/vast_cells_cap.py`, days already seen): cap chosen on 1 Aug to 26 Nov
from 0.2 to 1.0, scored on 27 Nov to 29 Dec. Error / daily-change correlation, no cap then
chosen cap:
- H100: 2.96% / 0.91 then 2.92% / 0.92 (cap 0.40); later days 1.38% / 0.97 both.
- H200: cap 0.80 chosen; identical (2.30% and 1.52%).
- B200: cap 0.80 chosen; identical (1.51% and 0.67%).
Rejected: a cap changes nothing that matters. The frozen rule stands; target not met.

## E94 (2026-12-31T14:16:44Z): do GPU marketplaces improve the Silicon Data replica?

Source: the publisher's letter to the CFTC (2026-10-20) says H100 and B200 inputs include
marketplaces. Our panel left them out and covers far less than the stated 18-40 providers.
Test (`src/cit_replica/sd_marketplaces.py`): add Vast.ai, Hyperbolic, Mithril; fit on 2025-12-15
to 07-31, compare on 08-01 to 09-15. No December values.
- H100, best test error: 1.87% neoclouds only, 1.80% with Mithril or Vast.ai; daily-change
  correlation stays below zero (-0.04 to -0.30).
- B200: 2.17% neoclouds only; only Vast.ai history entered the panel and it made it worse (6.35%).
Rejected: public marketplace list prices do not supply the missing inputs. Target not met.

## E95 (2026-12-31T14:45:04Z): should the Ornn H100 cell rule include PCIe and NVL cards?

Hypothesis: adding the other H100 card types as extra cells lowers the error, as pooling did for
a simpler rule in E29. Code `src/cit_replica/vast_cells_variants.py`, days already seen.
Error / daily-change correlation, 1 Aug to 26 Nov then 27 Nov to 29 Dec:
- SXM only (frozen rule): 2.96% / 0.91; 1.38% / 0.97.
- SXM + PCIe: 3.38% / 0.89; 1.74% / 0.97.
- SXM + NVL: 2.79% / 0.91; 1.45% / 0.96.
- all three: 4.09% / 0.89; 1.37% / 0.96.
Rejected: no set is better in both periods. The frozen rule stands; target not met.

## E96 (2026-12-31T15:56:39Z): is the Silicon Data index a fixed multiple of listed-price medians?
Hypothesis: each neocloud index equals a constant times the PriceIQ neocloud quarterly list median.
Code `src/cit_replica/sd_priceiq.py`; Q1-Q3 2026 only (Q4 holds December). The constant is fitted
on the same three quarters, so this is a lower bound on the error.
RMSE of quarterly levels: H100 5.8%, A100 6.0%, B200 17.4%.
Rejected: even with a fitted constant the error is far above 1%. PriceIQ medians are not the index
input by themselves. Three points only, and nothing about daily changes.

## E97 (2026-12-31): can the saved chart images replace the locked daily download?
Hypothesis: the blue line on each index chart can be traced to within 1% of the exact values.
Code `src/cit_replica/sd_trace.py`; output `private/values/sd_traced.csv` (approximate). Calibration
is from the axis ticks only. Compared with exact values collected earlier, 2025-12-15 to 2026-11-30
(343 days; September-November and earlier windows).
Level RMSE: H100 0.29-0.42%, A100 0.31-0.40%, B200 0.10-0.64%. Worst day 4.3%.
Daily-change correlation of the tracing itself: H100 0.65-0.77, A100 0.45-0.59, B200 0.84-0.92.
Accepted for levels only. Tracing noise alone is below the 0.9 correlation target on H100 and A100,
so traced values cannot be used to judge that target. New span gained: H100 and A100 from
2024-09-01 and B200 from 2025-08-01, up to 2025-12-14. Dates from 2026-12-01 stay holdout.

## E98 (2027-01-01): second forward day, 31 December
Hypothesis: the frozen Ornn cell rules stay within 1% on the next unseen day.
Appended 31 Dec published values, refreshed rented-price history, ran vast_forward, vast_cells,
vast_cells_a100 and desk_forward unchanged.
Two-day error (30-31 Dec), square root of mean squared miss:
- Ornn B200: cell rule 25/50/25 1.22%, no cells 0.84%; individual-price 25/50/25 rule 0.51%.
- Ornn H100: cell rule 25/50/25 0.99%, cells plain 0.77%; individual-price 25/50/25 rule 2.81%.
- Ornn H200: cell rule 25/50/25 2.89%; Ornn A100: 2.17%.
Not accepted: two days, no correlation can be computed, and no rule is under 1% on all series.

## E99 (2027-01-01): datasets from all saved chart screenshots, and how accurate they are
Hypothesis: fitting each chart line to a fraction of a pixel recovers daily values well enough to
judge the 0.9 daily-change correlation target (E97 said it could not).
Code `src/cit_replica/sd_trace.py` (daily lines, curves) and `sd_panels.py` (box plots, regional
panels, residual bars), text reading `scripts/ocr.swift`. Output `private/values/sd_traced/`
(individual research use, never published). Dates from December 2026 are marked holdout.
Test against an independent exact source, students' Bloomberg export on GitHub (dates to 30 Nov 2026):

| Series | Days | RMSE | Worst day | Same to the cent | Daily-change correlation |
|---|---|---|---|---|---|
| H100 neocloud | 812 | 0.115% | 1.02% | 98% | 0.996 |
| A100 neocloud | 814 | 0.104% | 1.13% | 98% | 0.974 |
| B200 neocloud | 481 | 0.111% | 1.48% | 90% | 0.997 |

Confirmed. E97's limit on traced values no longer applies.
Other picture types: regional quarterly lines are within about one pixel of the printed headline
(52 checks, 45 within 1.5 cents, worst 2.8 cents; the headline replaces the traced latest quarter);
all 18 box-plot charts read; residual-value bars are printed numbers, read from the picture
(A100 21 months, B200 11, H100 21), their highest and lowest matching the chart headers.
Not traced: the two "market trends" screenshots repeat index series already traced, at lower size.
No forecast or replica was changed; no December value was used to build or choose anything.
