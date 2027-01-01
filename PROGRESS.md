# Progress
- 2026-12-29 16:30 UTC: reset done. Iteration 1: evidence gathering started.
- 2026-12-29 16:50 UTC: papers/deals agent done: long daily histories (private/values/literature.csv) and governance documents found. E1 recorded. Four agents still running.
- 2026-12-29 17:00 UTC: Ornn evidence done (methodology/ornn/). Calculation disclosed except percentile; history differs between copies.
- 2026-12-29 17:10 UTC: Compute Desk evidence done (methodology/computedesk/); factsheet parameters found. Ornn spec started.
- 2026-12-29 17:25 UTC: Ornn SPEC.md and tasks/01 written; E2 recorded. Codex building the Ornn replica.

## 2026-12-29 17:15
- Price history built (private/raw/prices.csv, about 2.0M rows). Silicon Data list-price replica rejected (E6). Ornn free feed saved; fresh Ornn holdout 11-27 to 12-28 unscored (E5).
- No replica meets the target yet.
- Next: tasks/03 step 1 (rentable-now records); repeated Vast.ai snapshots; top-model review of the Ornn, Desk and Silicon Data specs; build tasks/02 (Desk replica).

Desk 02 Track 1 missed all targets. Track 2 awaits 40 publication days from February 2027. Corrected mixed-variant median and repeated scoring, see EXPERIMENTS.md.

- 2026-12-29: top-tier review recorded (E8). Next: tasks/04 (fix evaluation flaws), tasks/05 (offer-level Silicon Data records).

- 2026-12-29: E9, E10 done; REPORT.md rewritten. Candidate frozen (DECISIONS.md). Next: collect United Compute records daily (scheduled job); reserved one-year quotes for Desk; find a source of Ornn rental transitions (question 17).
E11, E12 done: stock history before 11-19 is too thin to test stock weighting; twice-weekly collection installed; PRECISION_PLAN.md written. Next: reserved one-year quotes for Desk; a source of Ornn rental transitions (question 17).
E13 done: no dated one-year quotes per provider exist for Aug to Dec; a weekly aggregate does not reproduce Desk. Next: a source of Ornn rental transitions (question 17).
- 2026-12-29: E14: executed Akash leases do not reproduce Ornn H100 (RMSE 10.01%, a constant gives 7.79%). Vast/CLORE rented-now snapshots added to the collector (twice-weekly job; hourly schedule not installed). Next: score accumulated snapshots against Ornn; SF Compute token.
- 2026-12-29: E15: held inputs explain little of any index's daily moves (best 0.26). Codex review of E15 started. Next: what drives the weak DESKB200 and ORNNH100 signals (question 20).
- 2026-12-29: Codex review rejected E15's data-binding claim; claim withdrawn, Desk calendar fixed. Next: question 20 (level-based rule families with synthetic recovery).
- 2026-12-29: E16: fixed-weight list-price rules reach at most 0.53 (planted rules recovered 1.00). Codex review of E16 started. Next: time-varying weights (question 20).
- 2026-12-29: E16 review: verdict withdrawn (inconclusive); DigitalOcean and Desk precision fixed. Next: question 21, inputs as they stood before publication time.
- 2026-12-29: E17: publication-time cut-off changes correlations by at most 0.05. Next: weights that change monthly or quarterly (question 20).
- 2026-12-29: E18: no same-day formula on the panel can exceed 0.32 to 0.77 (0.61 to 0.83 with free Mondays). Codex review started. Next: question 22.
- 2026-12-29: E18 review: quote collapse fixed; narrowed claim holds (same-day ceiling 0.45 to 0.84, below 0.9 on all six). Next: question 22, sources outside the panel and formulas with memory.
- 2026-12-29: E19, E20: no held series and no simple memory form follows the daily changes. Codex review started. Next: inputs not yet held (NEEDS_HUMAN tokens), question 22.
- 2026-12-29: Review of E19/E20 found real errors (unpriced days counted as unchanged, wrong chance level, a missed formula); fixed. E21: Shadeform with 30/70 smoothing follows DESKH100 at 0.37. Next: break Shadeform down by vendor and region.
- 2026-12-29: Review of E21: reproduces; it is mostly offer availability, later half not fresh, so retrospective only. Next: which offers carry it; availability effects for the other indexes.
- 2026-12-29: E22: the Shadeform link is one listing (24 on/off switches), too thin to count; availability does not help the other five. Next: level error of held figures; score frozen rules on new days.
- 2026-12-29: E23: list-price mixes track levels to 3.5-9% on later days; DESKH100 3.7% and 0.40. No index meets the target. Codex review of E23 started.
- 2026-12-29 20:00: Codex quota exhausted, resets 23:33 today. Pending: rerun the E23 review (same prompt, private/codex/13). Checked meanwhile: DESKH100 mix holds at splits 0.6 and 0.7, fails at 0.4.
- 2026-12-29: E24: scaled list prices do not track Ornn levels (12% error at best). Next: rerun the E23 review after 23:33; trade-like inputs for Ornn (question 17).
- 2026-12-29 20:15: E25 to E27: rented Vast.ai prices follow Ornn. Unseen days: H100 5.85% / 0.93, B200 1.06% / 0.68; target not met. Next: question 23 (test the same history on Silicon Data and Desk; H100 drift); rerun E23 review and review E25-E27 after Codex resets at 23:33.
- 2026-12-29 20:30: E28: Vast history does not follow Silicon Data or Desk (correlation at most 0.26). Next: after 23:33 rerun E23 review and review E25-E28; Ornn H100 drift; score later Ornn days.
- 2026-12-29 20:20: E29: H100 drift not explained (best variant 2.8% over development days). Next: after 23:33 rerun E23 review and review E25-E29; score later Ornn days when there are enough.
- 2026-12-29: built the local, unpublished page (cit_replica.page): Ornn published vs replica, Silicon Data and Desk published to 11-30. Codex review of E23 and E25-E29 still pending until quota reset at 23:33.
- 2026-12-29: E30: B200's 0.68 comes from a calm market (misses smaller than usual); H100 misses nearly tripled. Next: after 23:33 the Codex reviews (E23, E25-E30); score Ornn on days from 12-29 when published.
- 2026-12-29: E31 identifiability of the Vast rule (few settings fit); Ornn SPEC updated with the working replica. Next: Codex review of E23, E25-E31 and the three specs after 23:33.
- 2026-12-29: E32: no April 2026 coverage notice exists on the publisher's pages; the 04-06 fall in SDH100RT is real but reversed within weeks. Next: after 23:33 the Codex reviews.
- 2026-12-29: E33: a secondhand Compute Desk variant formula is not identifiable from held data (later error 5.4% against 6.8% with no conversion; arbitrary factors do as well). Next: after 23:33 the Codex reviews.
- 2026-12-29: E34: the frozen Ornn rule carries to H200 (4.9%/0.81) and A100 (2.3%/0.81) on unseen days; drift differs by GPU type. Next: question 24 (history break or Ornn); Codex reviews after 23:33.
- 2026-12-29: E35: second Vast.ai history too noisy to say whether the Aug-Sep break is Ornn's or the history's; no machine-count step. Next: Codex reviews of E23 and E25-E34 after 23:33.
- 2026-12-29: E36: a minimum-machine-count rule does not help (rejected). The Ornn rule is under 1% error for H100 in Jan-Apr 2026 (in-sample); the later misses are multi-week level offsets. Next: find what creates the offsets; Codex reviews after 23:33.
- 2026-12-29: E37: Ornn's change log shows no change since its July 24 publication; third-party quoted values match the held ones. Next: Codex reviews after 23:33.
- 2026-12-29: E38: even with the level corrected from the previous day's published value, H100 stays at 2.1% on later development days; drift alone is not the whole gap. Next: Codex reviews after 23:33.
- 2026-12-29: E39: daily misses are unrelated across GPU types; only A100 shows a previous-day component (small gain). Next: act on the Codex reviews (running after 23:35).
- 2026-12-29: E40: a replica blind to Silicon Data's Monday moves could reach at most 0.87 (H100) and 0.69 (B200) daily correlation; Monday moves are not shown to be a separate adjustment step. Next: act on the Codex reviews (running after 23:35).
- 2026-12-29: E41: Silicon Data's Monday moves do not follow the previous week's market or own change. Next: act on the Codex reviews (running after 23:35).
- 2026-12-29: E42: the three publishers' weekly moves are nearly unrelated (B200 weakly, at most 0.37; H100 about zero same week); none leads another usefully. Next: act on the Codex reviews (running after 23:35).
- 2026-12-29: E43: the May copy of Ornn history follows a price window ending about 6 hours before midnight, today's copy one ending at midnight or later (correlation 0.96 against 0.82): history was probably recalculated. Next: act on the Codex reviews (running after 23:35); score B200 +2h only on days from 12-29.
- 2026-12-29: E44: today's Ornn history uses the same cut-off (midnight to 2 hours after) in every quarter of 2026; the H100 drift is not a timing change. Next: act on the Codex reviews (running after 23:35).

## 2026-12-29 late: two Codex reviews (E45)
Reviews of E23 and E25-E38 done; verdict: nothing reproduced, stands. Fixed: look-ahead in the level test and the Desk replica; Ornn test relabelled retrospective, baseline and robustness added. Open: Ornn publication time (refetch the feed after 05:00 UTC 12-30). Next: that, then score the frozen SD candidate from 2027-01-09 and the Ornn rules on days from 12-29.
- 2026-12-29: E46: weighting Ornn's hours by rented GPU count does not help (H100 4.99% against 4.91% plain, B200 2.21% against 2.19%, development days). Next: refetch the Ornn feed after 05:00 UTC 12-30.
- 2026-12-29: E47: the Ornn gap does not follow the Vast.ai rented share (at best 0.12 points better, sometimes worse). Next: refetch the Ornn feed after 05:00 UTC 12-30.
- 2026-12-29: E48: Compute Desk's blend does not move with trailing Vast.ai prices at any window (largest correlation 0.12, chance limit 0.13). Desk's inputs are still missing. Next: refetch the Ornn feed after 05:00 UTC 12-30 (timer set).
- 2026-12-29: E49: no held provider price improves the Vast.ai rule for Ornn. Owner asked for wide research: three researchers started (copies and replicas; deals; method clues), reports to private/research/.
- 2026-12-30: searched GitHub copies of index values (private/research/github_index_values_new.csv). 2,962 Silicon Data rows match values already held within 0.006, an independent check of them. New: ORNNH200 113 dates (06-08 to 09-29), SDH100_HS and SDH200_NEO 11 dates each, SDH100RT and SDB200RT for 12-29 (holdout days: not for building). Deals: 38 rows in private/research/deals_new.csv, not yet checked. No Compute Desk history found. One search still running.
- 2026-12-30: E50: frozen Ornn rule on 105 unseen H200 days (June to September): error 4.69%, correlation 0.73.
- 2026-12-30: copies search done: no new Silicon Data or Desk dates, no published replica with a tested fit. Ornn history exists in two versions (16:00 and midnight New York). E51: the 16:00 window fits the earlier version's moves better (B200 correlation 0.91), no level target met. Next: refetch the Ornn feed after 05:00 UTC 12-30, then check the 38 deal rows.
- 2026-12-30: E52: Ornn is not a smoothed or damped form of the Vast.ai rule (development days). Next: refetch the Ornn feed after 05:00 UTC 12-30, then check the 38 deal rows.

2026-12-30: checked the collected deal rows against their source pages (private/research/deal_check.md). The 20 loan rates and most large contract values are printed where cited. Not confirmed: one GPU count (Anthropic/xAI), one Indian rate, and three sources that cannot be read automatically. Next: read the Ornn feed fetch after 05:05 UTC.
- 2026-12-30: E53: hyperscaler on-demand list prices do not give SDH100_HS (18% to 31% too high). Next: read the Ornn feed fetch after 05:05 UTC.
- 2026-12-30: E54: AWS and Azure reserved prices are closer to SDH100_HS (8% off) but do not give it. Next: read the Ornn feed fetch after 05:05 UTC.
- 2026-12-30: E55: smaller clouds' H200 list prices do not reproduce SDH200_NEO (5.9% at best, unstable). Next: read the Ornn feed fetch after 05:05 UTC.
- 2026-12-30: E56: held public lists average above SDH100RT even without the large clouds, so their weight cannot be estimated. Next: read the Ornn feed fetch after 05:05 UTC.
- 2026-12-30: E57: at 05:07 UTC on 12-30 the Ornn feed still ends at 12-28; values unchanged. Next: one Ornn feed request after 12:00 UTC (save to private/raw/ornn_feed/) to see whether 12-29 has appeared.
- 2026-12-30: E58: found a free Ornn address with a current value (H100 2.68 at 00:01 New York). Next: one request after 06:05 UTC and one after 12:00 UTC, no schedule.
- 2026-12-30: E58 follow-up: Ornn's current value is hourly (2.68 then 2.91); no daily prediction from it. Next: the one request after 12:00 UTC to see whether the 12-29 daily value has appeared; hourly day is in NEEDS_HUMAN.md.
- 2026-12-30: E59: 12-29 published after the day ended (no look-ahead on timing). First forward day: H100 miss +10.3% (+8.1% mix), B200 +0.5%. Next: score each new day with vast_history then vast_forward.
- 2026-12-30: E60: square-root mean of the three Vast.ai levels cuts H100 from August to 2.45% (5.46% plain) and H200 to 2.87%; frozen, judged from 12-30. Next: score new days with vast_history (H100 SXM, B200, H200, H100 PCIE) then vast_forward; look for what Ornn changed around July/August.
- 2026-12-30: E61: H100 rule change best dated 2026-08-15 (plain mean 1.55% / 0.93 up to 08-14). Next: search for an Ornn or Vast.ai event around 08-15; score forward days.
- 2026-12-30: web search found no Ornn or Vast.ai announcement near 2026-08-15 (a Vast.ai August 2026 product update exists, not yet read; snippet mentions B200 supply only). The E60 average is not tried on Silicon Data or Desk: E28 found near-zero daily correlation with Vast.ai prices. Next: after 06:00 UTC 12-31, append the 12-30 Ornn values to ornn_forward.csv, refresh vast_history, run vast_forward.
- 2026-12-30: Codex review of E60/E61: the exponent and change date are not identified; 25/50/25 weights added as a second frozen rule from 12-30.
- 2026-12-30: E62: host-mix shift rejected as the H100 cause; Vast.ai August update shows no H100 change. Next unchanged: score 12-30 values after 06:00 UTC 12-31.
- 2026-12-30: E63: square-root mean fails on A100; 25/50/25 and rented-GPU weighting help from August only. No rule change; forward scoring unchanged.
- 2026-12-30: E64: CF Benchmarks draft H100 rule found and rebuilt; rejected for all three (10% to 28% error). Searches and two articles give no Ornn change for mid-2026. Next unchanged: score 12-30 Ornn values after 06:00 UTC 12-31.
- 2026-12-30: publisher methodology documents re-fetched (MISSION 5a): no method change for any of the three. Compute Desk 12-29 values added (4); no revisions in its feed.
- 2026-12-30T06:34:33Z: E65: frozen Desk rules on December. H100 mix 1.75% and +0.19, not at target; other mixes lost inputs. Next: mixes from live series only, judged from 12-30.
- 2026-12-30T06:35:38Z: E66: live-series Desk mixes frozen; December H100 1.65%, H200 5.0%, B200 15%. Next: deals and public-copy search; Ornn 12-30 values after 06:00 UTC 12-31; one Ornn feed request after 12:00 UTC today.
- 2026-12-30T06:37:28Z: E67: Ornn trade feed exists but needs a key (0 open operations); owner request logged. Search found no published replica. Next: retry the 2025 Ornn paper in the web archive from 2027-01-05; Ornn 12-30 values after 06:00 UTC 12-31.
- 2026-12-30T06:39:48Z: E68: term deals vs Desk, median ratio 0.85 (0.66-0.96), rejected as an input. Added HIVE B200 and Corvex H200 deals.
- 2026-12-30T06:40:30Z: E69: B200 correlation fell because the index got calmer (moves 4.19% to 0.91%, miss 1.69% to 0.71%).
- 2026-12-30T06:41:31Z: E70: late H100 miss partly concentrated (12-16, 12-21, 12-23 = 40%). Next: what changed on Vast.ai those days.
- 2026-12-30T07:14:38Z: E71: the three bad H100 dates are p90-only swings; frozen lower-p90 rules test it from 12-30.
- 2026-12-30T07:44:41Z: E72: p90 weight in Ornn fell 0.34 to 0.17 (H100, B200); frozen rules unchanged.
- 2026-12-30T08:14:39Z: E73: p90 weight fall clear for H100 (13 se), weak for B200 (2.4 se).
- 2026-12-30T08:44:42Z: E74: trim-of-stretched-prices explanation not supported.
- 2026-12-30T09:15:20Z: E75: no announced Ornn method change since 07-24; p90 fall still unexplained.
- 2026-12-30T09:45:16Z: E76: monthly refit on past values does not help; best H100 2.67%, B200 1.82% (after-the-fact pick). Nothing frozen.
- 2026-12-30T10:15:12Z: E77: mixing in other Vast.ai hosts does not explain the H100 drift (3.78% at best out of sample, correlation falls).
- 2026-12-30T10:45:43Z: E78: vanished Vast.ai offers do not follow Ornn (H100 error 16-26%). Two more public trackers saved in private/.
- 2026-12-30T11:15:05Z: E79: a second set of listed prices (woodsonl, Feb-Oct) does not follow Silicon Data or Desk (errors 3.9% to 17%, none near the target).
- 2026-12-30T11:44:56Z: E80: a second Vast.ai history (asking prices) is too noisy to say whether the August break is in Ornn or in 500.farm.
- 2026-12-30T12:01:31Z: E81: Ornn's free history shows 12-29 = 2.68 at 12:01 UTC, earlier days unchanged.
- 2026-12-30T12:03:06Z: E82: cell-weighted rule much closer on late days (Ornn H100 1.38%/0.97, H200 1.49%/0.95, B200 0.67%/0.79); frozen from 12-30. Target still not met. Codex review: numbers reproduce, not independent confirmation (days seen before).
- 2026-12-30: E83: cell rule carried over to Ornn A100 (late days 1.92% / 0.91, was 2.31% / 0.80); cell weighting supported, the 25/50/25 mix not; target not met.
- 2026-12-30T15:14:57Z: E84: rented-GPU weighting of cells beats square-root and equal weights on all three Ornn series, both windows. Next unchanged: score 12-30 values after 06:00 UTC 12-31.
- 2026-12-31T13:21:40Z: E85: offset correction rejected; later-day scatter alone is 1.08% (H100), 1.40% (H200). Next: score 12-30 Ornn values after 06:00 UTC 12-31.
- 2026-12-31T13:28:22Z: E86: first forward day (12-30). E82 cell rule misses Ornn H100 -1.11%, H200 +3.38%, B200 -1.71%; Desk mixes H100 +1.53%, H200 -1.61%, B200 -23.07%. Target not met. Next: score each new day; SD candidate due about 2027-01-09.
- 2026-12-31T13:29:24Z: E87: Desk B200 miss is half a Shadeform price step (-23.1% to -13.5% if held), half Desk B200 rising 7% in December against falling rented prices. Target not met.
- 2026-12-31T13:29:49Z: E88: held B200 prices show no broad December rise (27 up, 29 down, 66 flat of 125). Desk B200's move is still unexplained. Next: score 12-31 values once published.
- 2026-12-31T13:31:04Z: E89: moving the cell rule's day window does not help (best shift 0h for H100, H200; B200 -2h, no gain). Next: score 12-31 values once published.
- 2026-12-31T13:32:31Z: E90: blending in the previous day's price does not help (gains at most 0.04 points). Next: score 12-31 values once published.
- 2026-12-31T13:33:57Z: E91: adding unverified hosts to the cell rule does not help (H100 later error 1.38% to 2.29%). Next: score 12-31 values once published.
- 2026-12-31T13:34:57Z: E92: equal weights on the cheap and dear prices are best for all three Ornn series; the frozen rule stands. Next: score 12-31 values once published.
- 2026-12-31T13:36:14Z: E93: a cap on one cell's weight does not help the cell rule (H100 2.96% to 2.92% on choosing days, later days unchanged). Next: score 12-31 values once published.
- 2026-12-31T14:16:44Z: read the Silicon Data CFTC letter (marketplaces are inputs; 18-40 providers a day). E94: adding public marketplace prices does not help (H100 error 1.87% to 1.80%, B200 worse). Next: score 12-31 values once published; Silicon Data trial history when the owner provides it.
- 2026-12-31T14:45:04Z: E95: adding PCIe or NVL cards to the H100 cell rule does not help (no set better in both periods). Next: score 12-31 values once published.
- 2026-12-31T14:54:16Z: loop changed from every 30 minutes to daily 13:23 (nothing new can be scored more often). Silicon Data trial history: not obtained; needs Claude in Chrome connected, or exported files in private/raw/silicondata_trial/.
- 2026-12-31T15:55:58Z: Silicon Data trial: 83 files saved under private/raw/silicondata_trial/ (charts at the longest periods, two quarterly CSVs, documentation). Daily index CSV is locked. No new hypothesis tested. December-onward values stay holdout. Next: score 12-31 values; official connector (NEEDS_HUMAN); re-save H200 after 01-05.
- 2026-12-31T15:56:39Z: E96: PriceIQ listed-price medians do not explain the index (H100 5.8%, A100 6.0%, B200 17.4% quarterly, in-sample). Next: score 12-31 values once published.
- 2026-12-31: E97: traced Silicon Data chart images into daily values (level error about 0.4% against exact values; daily changes too noisy for the correlation test). Adds H100/A100 history from 2024-09. Next: score 12-31 values once published.
- 2027-01-01: E98: second forward day. Two-day error Ornn B200 1.22%, H100 0.99%, H200 2.89%, A100 2.17% (cell rule 25/50/25). Too few days; target not met. Next: trace all saved Silicon Data charts into datasets.
- 2027-01-01: E99: saved Silicon Data screenshots turned into datasets (private/values/sd_traced/); H100/A100/B200 agree with a public Bloomberg export to about 0.1% (daily-change correlation 0.97 to 0.997).
