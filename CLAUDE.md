# Compute Index Tracker: working notes

Public repository. Site: https://nemasha42.github.io/compute-index-tracker/ . Design and reasons: ARCHITECTURE.md. State: PROGRESS.md. Choices: DECISIONS.md. Owner actions: NEEDS_HUMAN.md.

## Layout
- `src/cit/`: Python 3.12 package. `sources/` holds one parser per source; `series.py` is the only place ledger rows become time series.
- `config/*.toml`: indices, sources, providers, GPU models, documents, contracts (contracts are kept by hand).
- `data/ledger/<year>/<run_id>/`: append-only record.
- `site/static/`: hand-written HTML, CSS and JavaScript. Calculator logic exists only here.
- `tests/`: pytest; `tests/js/` for Node.
- `research/`, `reviews/`, `tasks/`: findings, reviews, build specs. For which sources may be collected, use `config/sources.toml` and `research/price_sources.json`, not the build specs.
- `.github/workflows/`: `ci.yml`, `collect.yml` (Mon and Thu 15:17 UTC), `site.yml`.

## Commands
```
python3.12 -m venv .venv && .venv/bin/pip install -e '.[analysis,dev]'
.venv/bin/ruff check
.venv/bin/mypy --strict src
.venv/bin/pytest
node --test tests/js/*.js tests/js/*.mjs
.venv/bin/python -m cit verify            # ledger hashes and rows
.venv/bin/python -m cit check-history     # nothing in the ledger was edited in git
.venv/bin/python -m cit build-site --out _site
.venv/bin/python -m cit capture-documents # save method pages locally (not committed)
```
Do not run `cit collect` locally to test: it writes a real run. Start the Collect workflow on GitHub instead.

## Rules
- Never edit, move or delete anything in `data/ledger`. Fix a wrong row with `python -m cit correct --target ... --action void|replace --reason ...`.
- Collect a price source only if `research/price_sources.json` says `collect: true`. Unclear or unread terms mean no. Respect robots.txt.
- Store nothing from Babbage dated 2027-01-01 or later without a renewed licence.
- Do not estimate the hidden weights of Silicon Data, Ornn or Compute Desk indices, and do not link to Silicon Data's site.
- Never commit third-party documents or real page samples. Committed fixtures are invented, in `tests/fixtures/synthetic/`.
- Nothing personal about the owner, and no secrets, in any file or request header.
- `REPORT.md` holds one generated block between two regression comment markers. Write only above it. Never repeat the marker text elsewhere in the file: the job fails unless there is exactly one pair.
- A missing observation stays missing. Do not fill gaps with old prices or zero changes.
- README.md, REPORT.md, NEEDS_HUMAN.md and the site are for a reader who does not read code: plain words, and state limits.
