# Progress

Read this first after any pause.

## Now (2026-12-28)
- All phases are built. The site is live: https://nemasha42.github.io/compute-index-tracker/
- Two real runs are in the ledger, both started by hand on 2026-12-28 (23:01 and 23:32 UTC). The live site shows the second.
- Final review done. README.md, REPORT.md, NEEDS_HUMAN.md and CLAUDE.md written. Phase status is in PLAN.md.

## Next
1. Thursday 2026-12-31, after 15:17 UTC: check that the first scheduled run worked.
2. From 2027-01-01: check that no Babbage value dated 2027 or later is stored.
3. After 2027-01-08 (end of the CFTC review period for the CME contracts): check the contracts and update `config/contracts.toml`.
4. Owner actions: NEEDS_HUMAN.md.
5. Faults still open after the final review: REPORT.md, section 3.

## Log
- 2026-12-28: Phase 0 setup done (subagents, Codex tiers, state files).
- 2026-12-28: Phase 1 research committed, reviewed and corrected.
- 2026-12-28: tasks/01 store and tasks/02 regression built and tested. CI green on GitHub.
- 2026-12-28: tasks/03 collector built. Review of phases 1-2: 22 findings, fixed in tasks/06 and the research files, except old figures in git history and some Silicon Data addresses (NEEDS_HUMAN.md).
- 2026-12-28: tasks/04 site built and deployed; first real collection.
- 2026-12-28: tasks/05 calculator built. Review of phases 3-5: 20 findings, fixed in tasks/07.
- 2026-12-28: second real collection; final review and documents.
- 2026-12-28: fixed the final-review faults (run records now keep the code commit, GPU labels, token index note, method-copy wording, regression wording, task 03 note). Not committed.
