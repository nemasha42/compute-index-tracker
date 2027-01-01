# Decisions
- 2026-12-29: Old build archived to archive/v1 (pushed; same commit that was already public). main emptied with a normal commit, history kept.
- 2026-12-29: New main stays local. The repository is public and the research is private. Side effect: the old collector and site keep running from GitHub's main until the owner decides.
- 2026-12-29: MISSION.md is git-ignored because it names the owner.
- 2026-12-29: Old untracked leftovers moved to private/v1_leftovers; not to be read or reused.
- 2026-12-29: private/research/literature.md is kept private because it quotes index values.
- 2026-12-29: data.ornn.com terms (read after first fetches) bar automation, time series, AI use and recovering the method. Automated access to Ornn sites stopped. Values and copies already held stay in private/ (owner accepted private-storage risk in MISSION.md); the reverse-engineering ban is reported to the owner.
- 2026-12-29: Silicon Data terms forbid storage and reverse engineering. Values stay in private/ (storage rung 2), as MISSION.md accepts that risk; owner told in NEEDS_HUMAN.md.
- 2026-12-29: SEC filings: the site refuses anonymous scripts (403). As an earlier project did, read single filings in the built-in browser or with WebFetch, at a human pace; no bulk scripted download and no contact address sent. Route tested there: full-text search at efts.sec.gov works in the browser.
- 2026-12-29: General Index terms forbid analysing its data; Compute Desk work continues in private storage under the risk MISSION.md accepts (owner told in NEEDS_HUMAN.md).
- 2026-12-29: Copied price histories, one Vast.ai offer snapshot (27 Oct 2026) and deal notes from an earlier research project into private/.

2026-12-29: Owner instruction: website terms that forbid automated collection do not stop private research collection; read pages in the browser or with published tools and keep everything under private/. Logins, CAPTCHAs and bot blocks are still not bypassed.

2026-12-29: Silicon Data dates from 2026-12-01 stay unscored as holdout. tasks/03 step 2 must not fit on December; it waits for enough availability history and a later test window.

Desk 02. One collector per vendor by fit observation count, latest dated snapshot treated as standing quote until replaced. Snapshot age is unbounded, liveness unknown. Three active vendors minimum for 40% ceiling. No trades, so one effective scale absorbs discount and constant wT/L. U9 forms observationally equivalent. Variant range 0.5 to 2, scale 0.01 to 1.5. Four expanding validation blocks after initial fifth. B2 uses unit conversion factors. Matrix differences use zero for absent vendor contributions.
- 2026-12-29: one daily-change correlation for every index from now on: Pearson correlation of one-day log changes, over consecutive published days only. Older experiments used differing definitions and are not restated.
- 2026-12-29: no December Silicon Data value is used to build or choose anything (replaces the December fit in tasks/03 step 2).
- 2026-12-29: frozen E9 candidate: sd_offers V3, H100, no adjustment, level constant -0.684823 (USD/hour). Scored once when 40 days from 2026-12-01 exist; no change before that.

- 2026-12-29: twice-weekly collection runs as a macOS LaunchAgent (no AI tokens, runs with the app closed). Each United Compute download holds the full daily history, so twice a week loses nothing while the publisher keeps it.
- 2026-12-29: web.archive.org answered 429 (suspected bot traffic) to a helper search. No new Wayback queries until at least 2027-01-05.
- 2026-12-29: sd_data.PANEL_SOURCE calls DigitalOcean "do", which matches no rows. Left as is until the frozen candidate is scored; rules.py adds the full name.
- 2026-12-30: E66 Desk mixes from live SkyPilot series frozen (weights and scales in EXPERIMENTS.md E66); judged on days from 2026-12-30, no change before then.
- 2026-12-30: E82 cell-weighted 25/50/25 rule for Ornn H100, H200, B200 frozen (src/cit_replica/vast_cells.py, 500.farm v2 cells, New York day, scale 1); judged on days from 2026-12-30, no change before then.

2027-01-01: the owner approved pushing to the public repository. Pushed as a one-commit snapshot to branch `reconstruction` (no private/, no MISSION.md, no demand/ stream, no old history). main was left as it is, because it still holds the code that updates the live page.
