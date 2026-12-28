# Model routing

## Claude subagents (.claude/agents/)
| Agent | Model | Use |
|---|---|---|
| strategist | opus, effort high | methodology analysis, reverse-engineering design, PMF, architecture, phase review |
| researcher | sonnet | web research, source extraction, task specs |
| clerk | haiku | fetching/parsing, bookkeeping, running tests, formatting |

Fable is never used.

## Codex tiers (Codex CLI 0.180.0, ChatGPT plan; model list read 2026-12-28)
| Tier | Model | Use |
|---|---|---|
| cheap | gpt-6-luna | boilerplate, parsers for a known layout, test scaffolds |
| workhorse | gpt-6.2-sol | normal implementation from a spec in /tasks |
| top | gpt-6.3-astra, `-c model_reasoning_effort=high` | phase-end adversarial review; bugs surviving two fix attempts |

All three answered a test prompt on 2026-12-28. Call form:
`codex exec -m <model> -s workspace-write "<brief>" </dev/null`

Escalate one tier after two failed attempts. If one provider is out of quota, use the other.

## Task log
| Task | Tier | Model | Attempts | Outcome |
|---|---|---|---|---|
| Routing setup, model discovery | orchestrator | - | 1 | done |
| 1a+1c indices and methodologies | researcher | sonnet | 1 | done, then redacted for public repo |
| 1b contracts | researcher | sonnet | 1 | done, then redacted |
| 1d raw price sources | researcher | sonnet | 2 | done; verdicts tightened |
| 2 architecture and specs | strategist | opus | 1 | done |
| 01 data store | workhorse | gpt-6.2-sol | 1 | done; ruff, mypy, 40 tests pass |
| 02 regression | workhorse | gpt-6.2-sol | 1 | done; ruff, mypy, 47 tests pass |
| 1e PMF evidence | researcher | sonnet | 1 | done |
| 1e PMF ranking + Phase 1 review | strategist | opus | 1 | done |
| Phase 1-2 adversarial review | top (high) | gpt-6.3-astra | 1 | 22 findings |
| Research fixes from review | strategist | opus | 1 | done |
| 03 collector | workhorse | gpt-6.2-sol | 1 | done; 104 tests; live dry run 10/10 sources |
| 06 review fixes | workhorse | gpt-6.2-sol | 1 | not started: ChatGPT usage limit reached (resets 22:51); routed to Claude |
| 06 review fixes | workhorse | Claude sonnet | 1 | done; 17 findings + Jarvis (partly) fixed; ruff, mypy, 135 tests pass |
| 04 static site | workhorse | gpt-6.2-sol | 1 | done; 138 tests; deployed and checked live |
| 05 basis calculator + page fixes | workhorse | gpt-6.2-sol | 1 | done; 138 Python and 44 JS test cases; checked in browser |
| Phase 3-5 adversarial review | top (high) | gpt-6.3-astra | 1 | 20 findings (reviews/phases-3-5.md) |
| Jarvis terms check | researcher | sonnet | 1 | silent; real text at /termsandservice/page.md |
| 07 review fixes | workhorse | gpt-6.2-sol | 1 | partial: ChatGPT usage limit (resets 2026-12-29 03:52); handed to Claude |
| 07 review fixes (finish) | workhorse | Claude sonnet | 1 | done; all 20 fixed; 154 Python and 60 JS tests pass |
| Final per-phase review, README and REPORT | strategist | opus | 1 | done; documents written; 7 defects listed |
| Final review fixes | workhorse | Claude sonnet (Codex out of quota) | 1 | done; 159 Python and 31 JS tests pass |
