# Task 05: basis-risk calculator

Needs task 04. Read `ARCHITECTURE.md` and the shared rules in `tasks/01-store.md`. Runs entirely in the
browser. No request ever carries what the user typed.

## Files

`site/static/basis-math.js` (pure functions, no page access), `site/static/basis.js` (page),
`site/static/basis.html`, `tests/js/basis-math.test.mjs`, `tests/vectors/basis.json`.

## Words and sign

Cost C and index I are in USD per GPU-hour. **Basis = cost minus index.** Positive means the firm pays more
than the index. The hedge examined is the one a compute buyer needs: buying futures on the index, so that a
rise in the index pays out. Cost after hedging with ratio h moves by dC - h * dI.

## Input: where the cost comes from (choose one)

1. **Public list prices.** Up to 8 lines, each: GPU model or family, provider type (or any), region (or
   any), term, and share. Shares are positive and are scaled to sum to 1. Offer only cells that exist in the
   data files. Show how many providers stand behind each line; if 1, say "one provider only".
2. **Your own cost history.** Pasted lines `date,cost`. Reject bad lines with their line number; do not guess
   date order: only `YYYY-MM-DD`, or `YYYY-MM` for monthly (stored as the first of that month).
3. **Another index**, as a stand-in for cost. Useful from day one because index history exists before our
   first run.

Then every collected index is evaluated and shown side by side.

## Step 1: cost series

List prices, lines l with shares a_l:
- C_t = sum(a_l * v_l,t); a run date with any line missing is missing. Shares are not re-scaled on the fly:
  that would look like a price change.
- chg_t = sum(a_l * chg_l,t); null if any line's chg is null.

Own history and index stand-in: C_t as given; chg_t = C_t - C_(previous), null if the gap is over the limit
in step 3. The stand-in is sampled with `alignSeries` on `twiceWeeklyDates` over the period both cover.

## Step 2: pairing

Pair each cost date with the index through `alignSeries(dates, points, index.max_age_days)`; drop dates
where either is null. Units other than `usd_per_gpu_hour`: no basis level, and only h* and HE* are shown.

## Step 3: three samplings

| Sampling | Used when | Change | Gap limit | Periods per year P |
|---|---|---|---|---|
| half_week | daily index | between consecutive pairs | 5 days | 104 |
| week | weekly index: keep the last pair of each ISO week | between consecutive kept pairs | 10 days | 52 |
| month | always offered; the only one for monthly indices or monthly own costs | between consecutive calendar months' means | adjacent months | 12 |

half_week and week, for consecutive kept pairs i-1 and i:
- dI = I_i - I_(i-1)
- dC = sum of chg over all cost dates after pair i-1 up to and including pair i; null if any is null
- **Drop the change** if dC is null, the gap exceeds the limit, or both pairs use the same index `asOf`. The
  last case means no new index value was seen, which is not evidence that the index stood still.

month: the filed CME contracts (GPU1, GPU2) and the ICE contracts on Ornn's index settle on the average of
daily values over the contract month (`research/contracts.md`), so this is the view that matches them.
Architect's dated contracts use the value on the expiry date, for which the shorter samplings fit better. Show
this under the sampling choice. CME averages business days only; we average every published day, a small
difference that the page mentions.
- Index month mean = mean of all index points dated in the month; needs 6 for daily, 3 for weekly, 1 for
  monthly indices.
- Cost month mean, list prices: chain K_t = K_(t-1) + chg_t, starting from C at the first date; mean of K over
  the month's run dates, at least 6. A null chg breaks the chain; use only month pairs with no break from the
  first date of the earlier month to the last date of the later one.
- Cost month mean, own history: mean of the month's entries, at least 1. Stand-in index: same rule as index.
- Leave out the current, unfinished month.

## Step 4: formulas

n pairs, m retained changes. Var and Cov are sample versions, dividing by n-1 or m-1. b_i = C_i - I_i, using
the actual level C, not the chain. dB_j = dC_j - dI_j.

| Output | Formula |
|---|---|
| Current basis | b at the latest pair, and b / I as % |
| Average basis | mean(b); as %: mean(b_i / I_i) |
| Spread of basis | sqrt(Var(b)), min(b), max(b) |
| Basis volatility, per period | s = sqrt(Var(dB)) |
| Basis volatility, per year | s * sqrt(P) |
| Cost and index volatility | the same with dC and dI |
| Correlation | r = Cov(dC, dI) / sqrt(Var(dC) * Var(dI)) |
| Hedge effectiveness, one-for-one | HE1 = 1 - Var(dC - dI) / Var(dC) |
| Best hedge ratio in hindsight | h* = Cov(dC, dI) / Var(dI) |
| Hedge effectiveness at h* | HE* = 1 - Var(dC - h* dI) / Var(dC) = r^2 |
| 90% range for HE* | z = atanh(r); lo, hi = tanh(z -/+ 1.645 / sqrt(m - 3)). If lo and hi have the same sign: min and max of lo^2, hi^2. Otherwise 0 to max(lo^2, hi^2) |

Rules:
- HE1 is the headline. It can be **negative**: the hedge would have made cost less predictable. Never clip it.
- HE* uses a ratio chosen after the fact, so it flatters the hedge. Always label it "in hindsight" and show
  the range beside it.
- Var(dC) = 0: HE1, HE*, r undefined: "This cost did not change in the period. There was no price risk to
  hedge; a futures position would have added risk." Var(dI) = 0: h*, HE*, r undefined.
- Treat a variance below 1e-12 as 0. If |r| > 1 - 1e-12, the range is 1 to 1.
- The per-year figure assumes changes are independent. List prices move in steps, so it is approximate; say so.

## Step 5: minimum sample sizes

| Output | Minimum |
|---|---|
| Current basis | 1 pair |
| Average basis, spread of basis | 8 pairs |
| Volatilities | 20 changes (month: 12) |
| Correlation, HE1, h*, HE* | 30 changes, with at least 5 non-zero dC and 5 non-zero dI (month: 12, with at least 3 each) |

Non-zero means above 1e-9 in size. Below the minimum show no number, only "Needs {need}, have {have}; about
{weeks} more weeks" (half_week: ceil((need - have) / 2); week: need - have; month: "months"). If the count
is met but movement is not: "Prices moved too rarely to measure this."

Check Var(dC) = 0 before the movement rule: at 30 changes with no movement at all, the "did not change"
sentence is the useful answer.

Why 30: with 30 changes and r = 0.5, the 90% range for HE* is 0.05 to 0.49. Even 30 is thin, which is why
the range is always shown.

## Interface

```js
costFromCells(legs)                       // [{share, points}] -> [{d, v, chg}]
costFromLevels(points, gapLimitDays)      // [{d, v}] -> [{d, v, chg}]
parseOwnCosts(text)                       // -> {points, monthly, errors: [{line, reason}]}
pair(cost, indexPoints, maxAgeDays)       // -> [{d, c, i, asOf}]
changes(cost, pairs, sampling)            // half_week | week -> [{from, to, dC, dI}]
monthlyChanges(cost, indexPoints, opts)   // -> [{from, to, dC, dI}]
statistics(pairs, changes, periodsPerYear, minimums)
```

`statistics` returns for each output `{value, status, have, need}`; status is `ok`, `too_few`,
`too_little_movement` or `undefined`. `DEFAULT_MINIMUMS` holds the table above. Tests may pass minimums of 0;
the page always uses the defaults. The range for HE* is null when m <= 3.

## Page

Inputs, then a table: one row per index; columns current basis, average basis, basis volatility per year,
HE1, HE* with range, pairs and changes used, dates covered. Under it a chart of basis over time for the
selected indices, and one sentence for the selected index, for example: "Over {dates}, buying one index unit
per unit of cost would have removed {x}% of the variance of this cost ({y}% of its standard deviation)."
y = 1 - sqrt(1 - HE1). If HE1 < 0: "would have increased the variance of this cost by {-x}%."
If the cost's GPU family differs from the index's: "Different GPU model: the basis includes the price
difference between models." Inputs from options 1 and 3 are kept in the URL fragment (`#...`) so a view can
be shared; **own costs are never put in the URL or stored**.

Limitations shown on the page, not behind a link:
- List prices are not negotiated prices; your basis may differ. Use your own cost history if you can.
- List prices often change later than transaction-based indices; short samplings then understate how well a
  hedge works over longer periods. Compare the monthly view.
- Futures prices are not used. This measures cost against the index, not against the futures price before
  expiry, margin cost, fees or contract size.
- History begins on {first_run_at} for list prices.
- Past basis does not predict future basis.

## Hand-worked cases (put in `tests/vectors/basis.json`; tolerance 1e-6; minimums 0 unless stated)

**A. Main case.** Index max age 3, each as_of equal to the cost date.

| Date | C | I | b | dC | dI | dB |
|---|---|---|---|---|---|---|
| 2027-01-04 | 2.50 | 2.00 | 0.50 | | | |
| 2027-01-07 | 2.60 | 2.10 | 0.50 | 0.10 | 0.10 | 0.00 |
| 2027-01-11 | 2.60 | 2.00 | 0.60 | 0.00 | -0.10 | 0.10 |
| 2027-01-14 | 2.70 | 2.20 | 0.50 | 0.10 | 0.20 | -0.10 |
| 2027-01-18 | 2.50 | 2.00 | 0.50 | -0.20 | -0.20 | 0.00 |

All three change columns have mean 0, so variances are sums of squares over 3:
Var(dC) = 0.06/3 = 0.02; Var(dI) = 0.10/3 = 0.033333; Var(dB) = 0.02/3 = 0.006667;
Cov = (0.01 + 0 + 0.02 + 0.04)/3 = 0.07/3 = 0.023333.
Average basis 0.52, as % 25.307359; spread of basis sqrt(0.008/4) = 0.044721; basis volatility per period
0.081650, per year (x sqrt(104)) 0.832666; HE1 = 1 - 0.02/0.06 = **0.666667**; h* = 0.07/0.10 = **0.7**;
HE* = 0.07^2 / (0.10 x 0.06) = **0.816667**; r = 0.903696.

**B. Constant basis.** C = I + 0.5 with the I of case A: basis 0.5, volatility 0, HE1 = 1, h* = 1, HE* = 1.

**C. Hedge that hurts.** dC = (0.1, -0.1), dI = (-0.1, 0.1): dB = (0.2, -0.2); Var(dC) = 0.02,
Var(dB) = 0.08; HE1 = 1 - 4 = **-3**; h* = -1; HE* = 1.

**D. Cost never moves.** dC = (0, 0, 0), dI = (0.1, -0.1, 0.2): HE1, HE*, r undefined; h* = 0; basis
volatility per period sqrt(0.07/3) = 0.152753.

**E. Missed run.** Case A as own cost history without 2027-01-11: 07 to 14 January is 7 days, dropped.
Changes left: (0.10, 0.10) and (-0.20, -0.20); basis volatility 0; HE1 = 1.

**F. Mix.** Line 1 share 3, v = 2.40, chg = 0.10; line 2 share 1, v = 4.00, chg = -0.20. Scaled shares 0.75
and 0.25. C = 1.80 + 1.00 = **2.80**; chg = 0.075 - 0.05 = **0.025**. If line 2 has chg null, chg is null; if
line 2 has no point that date, the date is missing.

**G. Matched change wins.** One line with points (2027-01-04, v 3.00, chg null) and (2027-01-07, v 2.60,
chg 0.05): dC = 0.05, not -0.40.

**H. Repeated index date.** Cost on 2027-01-04 and 01-07; only index point 01-04; max age 3. Both dates pair;
no change is kept.

**I. Range.** r = 0.5, m = 30: r range 0.228613 to 0.699278, HE* range 0.052264 to 0.488990. r = 0.1, m = 30:
r range -0.212936 to 0.394329, HE* range 0 to 0.155495.

**J. Months.** Own monthly costs 2.0, 2.2, 2.1; index month means 1.8, 1.9, 1.9 (monthly index, one point
each). dC = (0.2, -0.1), dI = (0.1, 0), dB = (0.1, -0.1). Var(dC) = 0.045, Var(dI) = 0.005, Var(dB) = 0.02;
HE1 = 1 - 0.02/0.045 = **0.555556**; h* = 0.015/0.005 = **3**; HE* = 1 (always so with two changes, which is
why a minimum exists); basis volatility per year sqrt(0.02 x 12) = 0.489898.

**K. Default minimums.** Case A with the defaults: current basis 0.50 `ok`; average basis `too_few` 5 of 8;
volatility `too_few` 4 of 20; HE1 `too_few` 4 of 30.

Also test: `parseOwnCosts` with a header line, a bad date, a negative cost, a duplicate date (error) and
mixed monthly and daily lines (error); a broken chain in the month view; the weekly sampling keeps the last
pair of each ISO week across a year end; option 2 input never reaches `location` or storage.

Done when `node --test tests/js` passes and the page has been used in a browser with each of the three inputs
on an empty, a one-run and a synthetic 60-run ledger.

## Addition (2026-12-28): user-supplied index series

The indices that listed futures settle on may not be collected. Add a third optional input, "An index you are
licensed to see": pasted lines `date,value` plus a free-text name. Parse and reject exactly as for cost history.
The series is used in the same basis, volatility and hedge-effectiveness formulas and minimum sample sizes as a
collected index, and is labelled "supplied by you, not checked". It is read in the browser only: never sent,
never written to storage or to the URL. Test that parsing and results match a collected series with the same
numbers.

## Addition: fixes seen on the live Index levels page

- List indices that have values first, then collected indices with no data yet, then the uncollected ones
  in a separate, collapsed section.
- A collected index with no value yet reads "no data yet", never "not collected".
- "Why not collected" must be one plain sentence for readers. Do not show internal notes such as
  "Collect: no. Republish: no." (keep the full note in the data files).
- Format timestamps for people, for example "28 December 2026, 23:01 UTC".
