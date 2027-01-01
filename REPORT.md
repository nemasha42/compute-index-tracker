# Report: reconstructing three compute-price indexes
Last updated: 2027-01-01. **None of the three indexes is reproduced yet.** Target: error of at most 1% and daily-change correlation of at least 0.9, on dates the replica never saw.

## 1. Unanswered questions and blockers
- What makes Silicon Data move from day to day. Provider list prices barely move; offer records weighted by stock move about the right amount (10 daily changes only).
- Why Ornn H100 drifted 5 to 8% below rented Vast.ai prices from August 2026. Ornn's other venues or a method change are possible explanations; neither is shown. Ornn's change log lists no change since July 2026 (checked 2026-12-29), so any change would be unannounced.
- Which live one-year reserved prices Compute Desk uses, and its private trade feed.
- Full list in OPEN_QUESTIONS.md. Things only you can do are in NEEDS_HUMAN.md.

## 2. Per index
"Error" is the typical gap between replica and published value (root mean square). "Correlation" compares day-to-day changes: 1 is a perfect match, 0 is none. All windows below have been looked at before, so none of these figures is a fresh test.

### Silicon Data (SDH100RT, SDA100RT, SDB200RT)
Method: average each provider's price, then average at least five providers, none above 20%, plus weekly adjustments.
- Disclosed by the publisher: that two-step average, the 20% limit, the five-provider minimum, the 30-day carry.
- Our inference: published every day, to the cent.
- Unknown: the providers, weights, size of adjustments, cut-off time.

| | Error | Correlation | Days |
|---|---|---|---|
| H100 | 3.06% | +0.09 | 76 |
| A100 | 6.05% | -0.05 | 76 |
| B200 | 3.50% | +0.21 | 76 |

New (31 December): the publisher's letter to the US regulator says H100 and B200 use specialist GPU clouds and marketplaces, more than 200 price records from 18 to 40 providers a day. Adding public prices from three marketplaces to the replica did not help (H100 best error 1.87% to 1.80% on August to mid-September, B200 no better).

Rejected: list prices with any tried weighting. Being tested: offer prices weighted by stock (H100: correlation +0.51, error 2.3%, 10 changes; frozen, to be scored once on 40 days from 1 December).

**Silicon Data trial (31 December, E96, E97).** Charts from your trial are saved privately. A fixed multiple of the publisher's quarterly median list prices misses the index by 5.8% (H100), 6.0% (A100) and 17.4% (B200), even with the multiple chosen on the same quarters. Tracing the chart lines gives daily values with about 0.4% typical error, back to September 2024 for H100 and A100 and August 2025 for B200. Day-to-day changes are too blurred by tracing to test the correlation target.

### Ornn (OCPI)
Method: hourly prices of actual rentals, extremes trimmed, weighted by number of chips, combined into a daily value.
- Disclosed: the use of transactions, trimming and chip weighting.
- Our inference: the daily value is stamped by its midnight (US Eastern) settlement.
- Probable, from our test rather than any statement by Ornn: the history copied in May 2026 used a day ending about 5 to 6 p.m. New York time, and today's history uses one ending at midnight. So the past values appear to have been recalculated. Public copies saved by other people confirm two versions: an older one dated 4 p.m. New York and the current midnight one, which differ by about 1 to 2% on the same dates.
- Unknown: the trimming level, venues and their weights, share from Ornn's own exchange.

**Closest result so far.** Take the low (10th percentile), middle and high (90th percentile) hourly price of GPUs actually rented on the Vast.ai marketplace, verified hosts only, average the three over the day. No fitted numbers. History comes from a public third-party dashboard (500.farm).

Later days, 27 November to 28 December. The rule was fixed before these were scored, but this is a backward-looking check, not a clean test: a few of the values had already been collected, and 32 days is short of the 60 our own procedure requires.

| | Error (target 1% or less) | Correlation (target 0.9 or more) | Days | Verdict |
|---|---|---|---|---|
| H100 | 5.85% | 0.93 | 32 | moves partly match, level does not |
| B200 | 1.06% | 0.68 | 32 | level just over, moves do not match |

For comparison, simply repeating Ornn's value from the day before misses by 4.02% on H100 (better than the replica) and 1.18% on B200. The replica never sees Ornn's prices, so the two are not the same kind of thing, but its H100 level is not useful yet. Its H100 moves are also about 1.7 times as large as Ornn's; leaving out the three biggest days lowers the H100 correlation to 0.88, below the target.

One timing question is open. Ornn's feed stamps each value at the midnight that starts the day. If the value were really set at that moment, the replica would be using prices from afterwards, and with only the earlier day it scores 8.2% and -0.30 (H100), 1.34% and 0.31 (B200). We think the stamp names the day the value covers: late on 29 December the feed had no 29 December value yet, and it still had none just after that day ended (05:07 UTC on 30 December). This is still not proof, because the free feed may be running late on purpose. The 29 December value appeared an hour or so after that day ended (05:09 to 06:09 UTC), which fits.

**First day after the rules were fixed (29 December).** The replica missed Ornn H100 by 10.3% (8.1% with the backup rule that adds PCIe cards) and B200 by 0.5%. One day decides nothing, but H100 is drifting further off, not closer.

**Why H100 drifts (30 December).** The replica takes a plain average of a cheap, a middle and an expensive price. Since about August the expensive one has swung widely, and Ornn moves much less with it. An average that gives the expensive price less pull cuts the H100 error on August to November from 5.5% to 2.5%, and H200 from 5.9% to 2.9%. It does not help B200, and it is worse than the plain average before August, so Ornn may have changed its calculation in mid-summer (the best fitting date is 15 August; up to then the plain average was within 1.6% over eight months). An independent review found that other ways of giving the expensive price less weight fit about as well, so we do not know which one Ornn uses, and the August date is not confirmed by H200. This was noticed after looking at those days, so it only counts if it holds on days from 30 December. It is still well short of 1%. A further test: the mix of hosts renting H100 on Vast.ai did change over the summer, but holding the earlier mix fixed makes the match much worse, so that is not the explanation in that simple form.

**A published rule from another firm (30 December).** CF Benchmarks has a draft H100 index with every step written out: average all listed prices from a named set of small clouds, no cloud counting for more than a quarter. I applied it to the prices we hold to see whether it explains any of your three indexes. It does not: it misses Silicon Data by 10%, Compute Desk by 17% and Ornn by 28%, and its day-to-day moves are unrelated to theirs.

On the earlier days used to build the rule (second half of December 2025 to November 2026): H100 4.9% and 0.90, B200 2.2% and 0.91. A flat line misses by 37% and 47%.

Why B200's daily moves matched worse on the unseen days: the index was calm, moving about a third as much as usual. The replica's daily misses were actually smaller than usual, but in a calm market even small misses hide the match. H100 is different: its daily misses nearly tripled, so something real changed or is missing (`python -m cit_replica.vast_noise`).

How firmly the rule is pinned down ("identifiability"): of 48 named variants only 1 fits B200 and 2 fit H100 as well as the best; of 294 time windows, 3 and 11. These counts compare against the winner picked on the same days, so they overstate how firmly the rule is fixed; most surviving H100 windows are 36 hours long, not one day. The mix of the three price levels is only loosely fixed. The full rule is in [methodology/ornn/SPEC.md](methodology/ornn/SPEC.md).

Rejected: list prices (12% error at best), completed Akash rentals, and as worse fits (not ruled out) other time windows and other percentile weights. Splits by data centre and machine size looked worse when first tried; combined with rented-GPU weighting they now fit much better (next paragraph but one). Days up to 28 December have now been seen, so any improved rule must be judged on later days.

**Closest fit now (30 December, E82).** Instead of one price for the whole Vast.ai market, I price each group (data-centre or private host, by machine size) separately and weight each group by the number of GPUs rented in it, with the middle price counting twice as much as the cheap and dear ones.

| 27 November to 29 December (33 days) | Error (target 1% or less) | Correlation (target 0.9 or more) | Previous best rule, same days |
|---|---|---|---|
| H100 | 1.38% | 0.97 | 6.03% / 0.93 |
| H200 | 1.49% | 0.95 | 4.95% / 0.80 |
| B200 | 0.67% | 0.79 | 1.05% / 0.71 |

Read this with care. A second model (Codex) recalculated every figure and got the same numbers, but rejected calling it proof: I had already looked at these days, and I chose the best of three price mixes on them. No series meets both targets. From August to 26 November the same rule misses by 1.5% to 3.0%, and before August the simpler rule is better. It also has small flaws: its day runs from 11 p.m. to 11 p.m. rather than midnight to midnight, and it skips groups with missing prices. I have left it unchanged so the test on days from 30 December is fair; that test is the one that counts. Where it differs from the figures above, this is the newer result.

**Does it carry over? (E83).** I then applied the same rule, unchanged, to Ornn A100. Error fell from 2.31% to 1.92% and correlation rose from 0.80 to 0.91 on 27 November to 29 December; on August to November error fell from 3.13% to 2.36%, though correlation slipped from 0.82 to 0.78. This supports weighting each group by rented GPUs. It does not support the extra weight on the middle price, which did no better than a plain average here. A100 also misses the 1% target.

**Does the weighting matter? (E84).** Yes. Counting each group by how many of its GPUs are rented beats counting all groups equally: on 27 November to 29 December the error is 1.38% against 3.16% for H100, 1.49% against 7.19% for H200 and 0.67% against 3.28% for B200. These days had been seen before, so this explains the rule rather than proving it.

**Would a fixed correction close the gap? (E85).** No. The gap between the rule and Ornn's H100 value was 1.08% above on average before 27 November and 0.86% below after it, so a correction measured earlier makes later days worse (2.20%). Even with a perfect fixed correction, H100 (1.08%) and H200 (1.40%) would stay above the 1% target.

**First unseen day (30 December, E86).** I scored the rules I had fixed beforehand on values published after they were fixed. The main rule missed Ornn by 1.1% (H100), 3.4% (H200) and 1.7% (B200). The Compute Desk mixes missed by 1.5% (H100), 1.6% (H200) and 23% (B200). Some simpler rules did better on one chip (B200 0.4%, H200 0.01%) but have been much worse on other days, so picking them now would be picking after the fact. One day cannot show whether the replica follows day-to-day changes. The target is not met.

**Why the Compute Desk B200 mix failed (E87).** One price it relies on (Shadeform's) dropped by a third on 14 December; without that drop the miss would be 13.5% instead of 23%. The rest is that Compute Desk's B200 figure rose 7% in December while the public prices I hold stayed flat and rented-market prices fell. I do not yet have whatever drove that rise.

**The same rule on two other Ornn series (E34).** Nothing was changed for them.

| Ornn series | Error, unseen days | Correlation, unseen days | Error, earlier days | Correlation, earlier days |
|---|---|---|---|---|
| H200 | 4.94% | 0.81 | 5.85% (58 days) | 0.87 |
| A100 | 2.31% | 0.81 | 2.16% (338 days) | 0.76 |

Neither meets the target, but it shows the rule is not a coincidence of H100 and B200. It also narrows the drift question: the A100 and H100 gaps open around late August and early September, B200 moves the other way, and our history has no A100 prices for 1 to 8 September. The cause is not known.

**Found in other people's public copies (E50, E51).** About 100 days of older Ornn values. On H200 days the rule had never seen it misses by 4.69% (correlation 0.73). On the older version, using a day that ends at 4 p.m. instead of midnight follows daily moves better: correlation 0.79 (H100), 0.91 (B200), 0.76 (H200), but the error is still 2.4 to 4.8%. These copies added no new Silicon Data or Compute Desk dates; no one appears to have published a tested replica. One copy is Bloomberg-licensed data reposted by someone else; it stays private and is used only as a cross-check.

**Two explanations tested since (E35, E36), neither settled it.** Days with few rented machines do not explain the misses: a rule that holds the price on such days makes nothing better. A second Vast.ai price history (asking prices, not rentals) swings too much from day to day to say whether the change is in Ornn or in our history. In January to April 2026 the H100 replica was within 1% of Ornn; those months helped build the rule, so they do not count towards the target. A further check (E38): even when the H100 replica is corrected each day with the previous day's Ornn price, the later error is 2.1%, above the 1% target. That suggests the lasting gap is not the whole problem, but it cannot show how much comes from the gap or what inputs would close it.

The same rented-price history was tried on Silicon Data and Compute Desk (E28) and does not follow either: correlation at most 0.26 on later days.

### Compute Desk (DESK series)
Method: blend of one-year reserved prices and trades, a limit on daily moves, then 30% new value and 70% previous value.
- Disclosed: the two inputs, the 30/70 smoothing, the 10% daily limit.
- Our inference: a 14-day window for trades.
- Unknown: vendors, their weights, how trades are weighted.

| | Error | Correlation | Days |
|---|---|---|---|
| H100 | 12.43% | -0.00 | 82 |
| H200 | 6.18% | +0.13 | 82 |
| B200 | 5.63% | +0.07 | 82 |

These figures were recalculated after a review found that the earlier ones used some prices published later in the day than the index itself. Each day now uses only the previous day's prices.

**December check (30 December, E65).** I took the price mixes I had fixed on 29 December, built only on days to 30 November, and ran them on December. The one H100 mix that still has all its inputs (Lambda, Shadeform and Google spot prices times one constant) misses Desk's H100 index by 1.75% on 20 days. That is the closest I have come on Desk, but the target is 1%, and it barely follows the day-to-day changes (0.19 against 0.9). Simply holding November's last value misses by 2.51%, so the gain over doing nothing is small. The mixes for H200 and B200 could not be run, or ran on only 3 days, because some of the price lists they use stopped in October or early November.

I then rebuilt the three mixes using only price lists that are still published (E66). H100 stays about the same (1.65% on December, a month I had by then already looked at). H200 misses by 5% and B200 by 15%, worse than holding November's value. So a fixed multiple of public list prices is not how Desk builds these. The three mixes are now frozen and will be checked against days from 30 December.

Rejected: ordinary on-demand prices as a substitute for reserved prices and trades. Yesterday's published value is within 1% on its own, so only a replica that never sees it counts.

**A Silicon Data sub-index (E53).** A public copy also holds ten days of a Silicon Data H100 figure that appears to cover only the large cloud companies (about $7.20 an hour). Their public hourly prices give $8.50 to $9.40, so the figure is not a plain average of those prices. One-year contract prices of Amazon and Microsoft average $6.64, closer but still 8% low (E54); Google's and Oracle's contract prices are not held. A second sub-index, for H200 at smaller clouds ($3.28), is also not reproduced: the average of their public prices comes close on the whole but jumps around by up to 14% while the index stays still (E55). For the main H100 index, even the smaller clouds' public prices average more than the index itself ($2.87 to $3.51 against $2.65), so Silicon Data must use cheaper prices than the public ones I hold, or adjust them downward (E56).

**Search on 30 December (E67).** I found no published replica of any of the three indexes. Ornn's own marketplace offers a feed of recent trades and order books, which may be the missing input, but it needs an account key. The request is in NEEDS_HUMAN.md.

**Deal prices (30 December, E68).** Five announced contracts give a price per GPU-hour for one chip on a known date. They run from 34% to 4% below Compute Desk's figure for that chip (middle case 15% below). There are too few, and they are too far off, to rebuild an index from; they are only a rough check on the level.

**Ornn B200 in December (E69).** The copy follows B200's daily moves less well than earlier in the year mainly because the index hardly moved: its typical daily move fell from 4.2% to 0.9%, while our miss also fell, from 1.7% to 0.7%, only more slowly.

**Ornn H100 bad days (E71).** The three days with the largest misses in December were all days when only the dear end of the Vast.ai market jumped or fell. Ornn moved the same way but by much less. Our two rules that give the dear end less weight were fixed earlier and are being tested on days from 30 December.

**The dear end counts for less (E72).** Up to July Ornn moved as if the dear end of the Vast.ai market made up about a third of its figure, as a plain average would. Since August it has counted for less: about a sixth in December, for both H100 and B200. A check of chance (E73) says the fall is clear for H100 and less certain for B200. We do not know why.

**More leads tried (30 December, E77 to E81).** Counting other groups of Vast.ai hosts did not explain the H100 drift. Using the offers that disappeared (likely rented) did not reproduce Ornn, and a second public price collection from GitHub did not reproduce Silicon Data or Compute Desk. That second collection was too noisy to say whether Ornn changed in August. Ornn's feed still showed the same history at noon UTC.

**Re-tuning each month (30 December).** I let the Ornn copy re-tune its mix and markup every month, using only values published before that month. It did not help: the best H100 version still misses by 2.7%, and B200 by 1.8% at best, a version picked after seeing the results. The target is 1%.

## 3. What was built
Run from the project folder.
- Price collector: `./scripts/collect.sh` (log in logs/collect.log)
- Twice-weekly schedule, Monday and Thursday 10:00: `./scripts/install_schedule.sh` (installed on this computer)
- Ornn replica on the unseen days: `PYTHONPATH=src .venv/bin/python -m cit_replica.vast_holdout` (fetch history first: `PYTHONPATH=src .venv/bin/python -m cit_replica.vast_history`)
- The same Ornn rule on H200 and A100: `PYTHONPATH=src .venv/bin/python -m cit_replica.vast_transfer`
- Silicon Data offer test: `PYTHONPATH=src .venv/bin/python -m cit_replica.sd_offers`
- Local page with published values beside the replica, for your own use only: `PYTHONPATH=src .venv/bin/python -m cit_replica.page`, then open [private/page/index.html](private/page/index.html). The collector rebuilds it on each full run.
- Chart tracing (approximate daily Silicon Data values): `PYTHONPATH=src .venv/bin/python -m cit_replica.sd_trace`
- Tests (124 pass): `.venv/bin/python -m pytest -q tests`

Completed rentals from the Akash network were tested against Ornn and do not reproduce it (H100 error 10.0%, a flat line gives 7.8%). A broad test of whether our data can explain daily index moves failed review: it could not recover even a made-up index built from that data, so whether we lack data or the right formula is still open (E15). A narrower test (E16) looked for a fixed weighted average of our list prices, with weights picked in hindsight: the best found matched daily moves at about 0.5 correlation (target 0.9). Review showed the search can miss better weights, so this does not rule the simple formula out. A firmer check (E18): on many days no stored price in our one-source-per-provider set changes, yet Silicon Data and Compute Desk move. A fixed formula with no memory reading those prices can reach at most 0.45 to 0.84 same-day correlation, against the 0.9 target. It does not cover formulas with memory, or our full collection of sources, where something changes almost daily. A later search found one lead: the average of one reseller's (Shadeform) listed H100 offers, smoothed the way Compute Desk says it smooths, moves with Desk's H100 index at 0.37 correlation (0.33 on the later half of the days). The target is 0.9 and the level is off by 12%. Looking closer (E22), it rests almost entirely on one expensive listing ($5.99, New York) appearing and disappearing 24 times; without it the correlation drops to 0.12. That is too thin to treat as a real input until it repeats on new days. Testing which offers are listed did not help the other five indexes (E21, E22). Other single prices and simple averages tested did not clearly beat chance, but those tests could miss a moderate link (E19, E20). Deals and other data we do not hold remain the likeliest missing part; that is not proven. On price level (E23), a few list prices times one constant, built on the first half of the days, have a typical (root-mean-square) error of 3.5% to 7% on the second half for five indexes and 17% for Silicon Data H100. These were rescored after a review found that the first version used later information. For Compute Desk H100 the figure is 4.9% with 0.18 daily correlation (the reviewer, using exact times of day, got 4.5% and 0.28; the first version said 3.7% and 0.40), with single days off by up to 10% and 14 of 120 later days unpriced. Its link to day-to-day changes rests largely on that one Shadeform listing, and its error depends heavily on which early days it was built on. The target is 1% and 0.9, and those later days had been looked at before. This is evidence that the level can be followed roughly, not a reconstruction. The data plan is in PRECISION_PLAN.md.

## 4. Storage
Published values, third-party documents and raw prices are kept only in private/ on this computer, marked for individual research use. The repository holds code, specifications and derived results. Nothing from this rebuild has been pushed.

## 5. Effort
Work started 2026-12-29 about 16:30 UTC. Tokens logged so far (USAGE.csv): Codex about 15.8 million input (most of it cached) and 0.07 million output. Claude helper agents: at least 0.9 million in total. The coordinating Claude session is not counted yet.

## 6. What needs you
See NEEDS_HUMAN.md. Most useful: connect Silicon Data's official connector before the trial ends on 7 January (it may give exact numbers; untested), an Ornn account key for its trade feed, and whether the GitHub repository should be made private.

## 7. Next data to collect
See PRECISION_PLAN.md. In short: offer records with stock status (Silicon Data); live one-year reserved quotes (Compute Desk); daily rented-price history from the dashboard above and whatever explains the H100 drift (Ornn).
