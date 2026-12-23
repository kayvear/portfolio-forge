# Portfolio Forge

A personal portfolio tool that runs locally for one user. Read [docs/vision.md](docs/vision.md) for goals and each phase's "Done when" list, and [docs/decisions/](docs/decisions/) for the decisions behind the design.

## Commands
- Install: `uv sync --all-packages` (a plain `uv sync` skips the packages)
- Test: `uv run pytest`
- Lint and format: `uv run ruff check .` and `uv run ruff format .`
- Private word check: `python3 scripts/check_private.py`

## Structure
- Code lives in `packages/<name>/src/<name>/`, with tests in `packages/<name>/tests/`. Repo-wide tests go in `tests/`.
- Dependencies point one way: `data ← portfolio ← agents ← api`. Never import against the arrows.
- Each package declares its own dependencies in its `pyproject.toml`.

## Approval
- Get the user's approval of a plan before writing code.
- Before a new design or technology choice, ask the user whether to record it as an ADR.
- Show the user the commit message and wait for a yes before committing. Never push, merge or open a pull request without being asked.
- Commit messages: a title and 2–3 short bullets, with no co-author line.

## Hard rules
- **Never add order placement.** No code may reference a brokerage order endpoint. The user places every trade.
- **This repo is public.** Never put personal details about the user in files, commit messages, branch names or pull requests. That includes work, finances, accounts and real holdings.
- **Private data stays in `private/` and `.env`.** Don't open, quote or copy them. Test data is always made up.
- If the private word check fails, reword the text. Never bypass it (no `--no-verify`) and never repeat the word in a file or report.
- Use these terms: "rules gate", "do-not-trade list", "no-trade dates".
- **Never store FRED data** in files, the database, logs, checkpoints, reports or tests ([ADR 003](docs/decisions/003-market-and-macro-data.md)).
- Tests never use the network.

## Done means
- Tests, ruff and the private word check all pass.
- New behavior has a test that fails without it.
- The matching "Done when" items in the vision doc hold. Report anything skipped or unverified plainly.
