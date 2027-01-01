# Compute index reconstruction: working rules

Goal: MISSION.md (local file). Restore the methodology of the Silicon Data GPU rental index, Ornn OCPI and Compute Desk DESK series, with replicas that meet on holdout data: tracking error (RMSE of replica/published - 1) <= 1% and daily-change correlation >= 0.9. A page, a collector or passing tests are tools, not the goal.

## How to work
- Fully autonomous. Never ask the owner questions. Ambiguous choice: take the most reasonable option, log it in DECISIONS.md. Owner-only actions (account, login, CAPTCHA, paid terminal, pasting values): log the exact request in NEEDS_HUMAN.md (link, what to copy, where) and carry on.
- State: PLAN.md, PROGRESS.md, OPEN_QUESTIONS.md, EXPERIMENTS.md, DECISIONS.md, NEEDS_HUMAN.md, ROUTING.md, USAGE.csv. Start each iteration by reading PROGRESS.md and OPEN_QUESTIONS.md. Commit after every task.
- One iteration: pick the open question with the highest expected reduction in tracking error, state a hypothesis, gather data, test it, record a number in EXPERIMENTS.md, update OPEN_QUESTIONS.md. No tested hypothesis and number, no iteration.
- The owner does not read code: plain language in REPORT.md.
- Model routing: MISSION.md section 7. Never use Fable.

## Obstacles are findings, never stopping points
Storage ladder for published values: (1) repo if terms allow; (2) else private/ only, labelled "individual research use"; (3) if even that is ruled out, keep only derived results (fits, residuals, daily % changes, ratios, URL, retrieval time).
Access ladder: (1) filings, notices, specs, governance statements, press, posts; (2) third parties quoting dated values (start: arXiv 2607.12156, Bocconi BSIC paper); (3) web archives; (4) free or trial API tiers; (5) NEEDS_HUMAN.md paste request. Try every rung, list the routes tried, retry blocked items later.
Do not get past logins, CAPTCHAs or bot blocks yourself; hand them to the owner. Pace requests.

## Never pushed or published
Everything under private/ (values, third-party documents, raw data) and MISSION.md. The GitHub repository is public: do not push main until the owner has decided (NEEDS_HUMAN.md). The old build is on branch archive/v1; do not read or reuse its code or notes.
Nothing personal about the owner and no secrets in any file or request header.

## When to stop (MISSION.md section 8)
Only when all three indexes meet the target on holdout data and the top-tier Codex review finds no unresolved flaw, or the owner stops you. Exhausted quota is a pause: record the reset time in PROGRESS.md and resume. Never report completion because tests pass or a page loads.
