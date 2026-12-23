# Portfolio Forge

AI-driven personal portfolio advisor. See [docs/vision.md](docs/vision.md) for the vision and the 10-day plan.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```bash
uv sync --all-packages
```

`--all-packages` is required: a plain `uv sync` installs only the root project, not the workspace packages under `packages/`.

Before your first commit, create a list of words that must stay out of the repo:

```bash
mkdir -p private && touch private/blocked-words.txt
```

Git ignores this file. Add one word or phrase per line; end a word with `*` to match any ending. Then turn on the check that blocks them:

```bash
python3 scripts/check_private.py --install
```

## Checks

```bash
uv run pytest
uv run ruff check .
python3 scripts/check_private.py
```

## Handing work to agents

In Claude Code, type `/work` and a goal, such as `/work import my broker's CSV export`. Agents plan, build and review the work. You approve the plan and the commit.

- Agent definitions: [.claude/agents/](.claude/agents/)
- Rules they follow: [CLAUDE.md](CLAUDE.md)
