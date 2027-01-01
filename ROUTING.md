# Routing
## Claude subagents (.claude/agents)
strategist = opus, high effort: hypotheses, specs, review. researcher = sonnet: sources and extraction. clerk = haiku: fetching, parsing, bookkeeping, tests. Never Fable.
## Codex tiers (codex exec --json -m <model>), listed 2026-12-29 from the account
top = gpt-6.3-astra (high effort): adversarial review of every SPEC.md and claimed result.
workhorse = gpt-6.2-sol: implementation from /tasks.
cheap = gpt-6-luna: parsers for a known layout, test scaffolds.
## Task log
| time (UTC) | task | tier | model | attempts | outcome |
|---|---|---|---|---|---|
| 2026-12-29 16:30 | quota check | cheap | gpt-6-luna | 1 | OK |
| 2026-12-29 18:00 | review of three specs and replicas | top | gpt-6.3-astra | 1 | flaws found (E8) |
| 2026-12-29 18:20 | tasks/05 offer records | workhorse | gpt-6.2-sol | 1 | done, two small fixes by orchestrator (E9) |
| 2026-12-29 18:20 | tasks/04 evaluation fixes | workhorse | gpt-6.2-sol | 1 | done (E10) |
| 2026-12-30 00:00 | three research searches (copies, deals, method clues) | workhorse | sonnet | 1 each | done; copies checked against held files, deal rows not yet checked |
| 2026-12-30 06:16 | review of E60/E61 | top | gpt-6.3-astra | 1 | flaws found; recorded under E61 |
| 2026-12-30 12:06 | review of E82 | top | gpt-6.3-astra | 1 | numbers reproduce; independent confirmation rejected; recorded under E82 |
