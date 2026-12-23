# ADR 004: Development Agents and Handoff

## Status
Accepted

## Context
The user has a few hours a day, is often offline, and wants Claude Code agents to do most of the building while they stay in charge of direction. The repo is public, so unattended agents must not leak private details into it.

## Decisions

### Four agents with separate jobs
Agents are defined in `.claude/agents/`:

| Agent | Job | Limits |
|---|---|---|
| design | Plans work and drafts ADRs | Writes only in `docs/` |
| build | Writes code and tests for approved plans | Follows the plan |
| review | Checks work and reports problems | Never fixes them |
| ops | Setup, migrations, running the app | Doesn't change product code |

Alternatives considered:
- **One general agent** — simpler, but it would review its own work.
- **More specialists from the start** (frontend, data, security) — more to maintain before there's a need. A frontend agent can join in Phase 4.

### One command to hand off work
`/work <goal>` runs design, build and review in order. It stops twice for the user: to approve the plan, and to approve the commit. Review problems go back to build at most twice before reaching the user.

Alternatives considered:
- **Calling each agent by hand** — too hands-on, and steps get skipped.
- **Fully automatic, including commits** — removes the user's control over a public repo.

### A private word check on every commit
`scripts/check_private.py` compares files and commit messages with a word list in `private/`, which git ignores. Git hooks run it on every commit. It reports where a match is, never the word itself. If the list is missing, the commit is blocked.

Alternatives considered:
- **Listing the words in `CLAUDE.md`** — would publish them.
- **Relying on agents to be careful** — not enough when nobody is watching.

### Pre-approved commands
`.claude/settings.json` lets agents install packages and run tests, ruff and the word check without asking. It denies reading `.env` and `private/`.

## Consequences
- Most work can continue without the user, while the Mac is awake and the app is open.
- Folder limits are instructions, not locks. The review agent checks them.
- The hooks aren't part of the repo, so each fresh clone needs `python3 scripts/check_private.py --install` and its own word list.
- The check catches only listed words. It doesn't cover branch names or pull request text.
