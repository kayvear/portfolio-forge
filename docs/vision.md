# Portfolio Forge — Vision & 10-Day Plan

_Last updated: 2026-12-22 · Decision records: [ADR 002](decisions/002-scope-and-phasing.md) (scope), [ADR 003](decisions/003-market-and-macro-data.md) (data sources), [ADR 004](decisions/004-development-agents.md) (agents)_

## Target state

Portfolio Forge is a personal portfolio tool for one user's brokerage account. It tracks real holdings, syncs them from the broker, and uses AI agents to produce recommendation reports you can audit: trades, rationale, a risk check and a trading-rules checklist. You approve or reject each recommendation in a React dashboard and place any trade yourself. Every phase leaves behind a working product, and every phase teaches the technology it uses.

## Goal tracks

| Track | Goal |
|---|---|
| **A: Tech, architecture, learning** | Build a clean, layered Python + React system (uv workspace, SQLAlchemy, FastAPI, LangGraph/deepagents, React). Learn each technology by using it in the phase that needs it. Record design decisions as ADRs. |
| **B: Product** | A personal portfolio manager used on real holdings: what I own, how it's performing, how far it is from my risk profile, and what to do about it. |

## Constraints

- **Human in control.** Only one brokerage is supported. Every proposed trade is checked against your own trading rules: a do-not-trade list and no-trade dates. The pattern is fixed: **the agent proposes, the rules gate checks, the human places the order.** The system never places orders on its own.
- **Single user, runs locally.** SQLite and local processes; no hosting.
- **Time.** About 10 calendar days at a few hours a day. The user is often offline and hands work to Claude Code agents, so each phase needs "done" criteria that an agent can check unattended.
- **Process gates (from CLAUDE.md).** Plan approval before code, the ADR question asked before design choices, and the user confirms every commit.

## Phases

Phase 4 runs in parallel with Phases 2–3, from Day 4.

| Phase | Days | Product at the end |
|---|---|---|
| 0. Foundation + agent setup | 1 | A repo that agents can work in on their own |
| 1. Portfolio Ledger | 2–3 | CSV-driven holdings, P&L and drift, through a CLI and an API |
| 2. Live broker sync (read-only) | 4–5 | Daily API sync replaces the CSV |
| 3. AI Advisor | 6–8 | Recommendation reports that wait for your approval |
| 4. React dashboard | 4–10 | A UI for holdings, drift, reports and approvals |

### Phase 0 — Foundation + agent setup (Day 1)
- **Outcome:** a committed repo with this vision, ADRs, a project `CLAUDE.md`, and defined dev-agent roles (design, build, review, ops) with a `/work` command to hand them work.
- **In scope:** git init commit, pytest + ruff wiring, `.claude/agents/` definitions, a project CLAUDE.md with conventions. **Out of scope:** product code.
- **Tech learning:** uv workspaces, ADRs, delegating work to Claude Code agents.
- **Done when:**
  - [ ] `uv sync --all-packages` succeeds and every package imports
  - [ ] `uv run pytest` and `uv run ruff check .` exit 0
  - [ ] `docs/vision.md`, ADRs 001–004 exist and are Accepted
  - [ ] Project `CLAUDE.md` and four agent definitions exist under `.claude/agents/`, and each has completed a trial task
  - [ ] The private word check blocks a commit that contains a planted test word

### Phase 1 — Portfolio Ledger (Days 2–3)
- **Outcome:** import the broker's CSV export and see holdings, lots, cost basis, unrealized and realized P&L at current prices, plus drift from your chosen risk profile. Available through the `forge` CLI and FastAPI.
- **In scope:** SQLAlchemy models plus Alembic migrations (accounts, instruments, lots, transactions, risk profiles); CSV importer; yfinance price adapter behind a provider interface, with Tiingo as the backup; three risk profiles (conservative, moderate, aggressive) with target ranges per asset class and limits on single positions; read-only API endpoints. **Out of scope:** live API, the agent, the UI.
- **Tech learning:** SQLAlchemy 2.x, Alembic, Typer, the adapter/Protocol pattern, FastAPI basics.
- **Done when:**
  - [ ] `uv run alembic upgrade head` creates a fresh database from nothing
  - [ ] `forge import <sample.csv>` loads a checked-in anonymized fixture CSV; importing it twice gives no duplicates
  - [ ] `forge holdings` and `forge drift --profile moderate` print tables that match the expected values in tests
  - [ ] P&L and drift calculations are covered by unit tests using fixed prices (no network in tests)
  - [ ] If yfinance fails, prices come from Tiingo (test with a stubbed failure)
  - [ ] `GET /holdings` and `GET /drift` return the same numbers as the CLI (API test)

### Phase 2 — Live broker sync, read-only (Days 4–5)
- **Outcome:** `forge sync` pulls accounts, positions, balances and quotes from the broker's official developer API and replaces the CSV as the main source. Sandbox first, then the real account. **No order endpoints.**
- **In scope:** OAuth 1.0a sign-in (a daily re-auth flow); a broker API client behind the same provider interface as the CSV importer; credentials in `.env` only; a sandbox mode. **Out of scope:** order preview or placement, community MCP servers.
- **Tech learning:** OAuth 1.0a, wrapping an external API, recorded HTTP fixtures for tests.
- **Done when:**
  - [ ] `forge sync --sandbox` completes against the broker's sandbox and writes positions to the database
  - [ ] Client tests run offline against recorded responses
  - [ ] A grep test confirms no order-placement endpoint is referenced anywhere in the codebase
  - [ ] No secrets in git (`.env` is ignored; a check passes)
  - [ ] Live sync of the real account is **verified by the user** (the one manual check)

### Phase 3 — AI Advisor (Days 6–8)
- **Outcome:** `forge advise` produces a recommendation report: proposed trades, rationale, risk check, and a trading-rules checklist (a do-not-trade list file and no-trade dates). The run **pauses for approval** (a LangGraph interrupt) and resumes on approve or reject. Reports are saved and served through the API.
- **In scope:** a deepagents advisor with a Risk Manager sub-agent; tools for reading the portfolio, market data and risk metrics; a macro panel (Fed funds rate, CPI, unemployment, 10-year Treasury) fetched live from FRED; a macro sub-agent that reads the official FRED MCP Connector; structured report output; a deterministic rules gate (not an LLM call); a checkpointer for pause and resume; multi-provider models through `init_chat_model`. **Out of scope:** placing orders, Markowitz/factor models.
- **Tech learning:** deepagents (planner, virtual filesystem, sub-agents), LangGraph interrupts and checkpoints, structured output, LangGraph Studio, connecting an agent to an MCP server.
- **Done when:**
  - [ ] `forge advise` on fixture data produces a report that validates against the Pydantic report schema
  - [ ] Every proposed trade passes the deterministic risk limits, or is flagged with the rule it breaks
  - [ ] A ticker on the do-not-trade list is always blocked by the rules gate (test)
  - [ ] An interrupted run resumes correctly after approve and after reject (test with a stubbed model)
  - [ ] The graph runs in `langgraph dev` / Studio
  - [ ] `GET /macro` returns the four indicators with FRED attribution (test with a stubbed FRED client)
  - [ ] No FRED values reach the database, checkpoints or saved reports (test with marker values)
  - [ ] With the connector down, `forge advise` still produces a report that says macro context is missing (test)
  - [ ] Signing in to the FRED MCP Connector is **done by the user**, after checking its terms

### Phase 4 — React dashboard (Days 4–10, in parallel)
- **Outcome:** a Vite + React + TanStack Query app showing holdings, drift, P&L, the macro panel and reports, where you approve or reject recommendations.
- **In scope:** pages that track the API as it grows (holdings and drift first, reports once Phase 3 lands); an OpenAPI-generated client. **Out of scope:** auth (it's local), mobile, charting beyond the basics.
- **Tech learning:** Vite, React, TanStack Query, generating a client from OpenAPI.
- **Done when:**
  - [ ] `npm run build` and `npm run lint` pass
  - [ ] Component tests pass against a mocked API
  - [ ] The holdings, drift and reports pages render against a locally running API (Playwright smoke test)
  - [ ] Approve/reject in the UI resumes the paused Advisor run

## Backlog (after Day 10)

- Paper-trading simulator (positions rebuilt from an event log, simulated fills, slippage and fees)
- Order placement through the API — needs its own safety design and ADR first
- Markowitz optimisation, factor models, Black-Litterman
- Options and other derivatives, using the broker's option chain data. Finance lessons start here, from scratch.
- Crypto, on-chain and sentiment data
- Deeper multi-sub-agent architectures

## Pinned versions (as of 2026-12-20)

| Package | Version |
|---|---|
| langgraph | 1.3.5 |
| deepagents | 0.7.53 |
| langchain | 1.7.0 |
| langchain-anthropic | 1.9.1 |
| langgraph-cli | 0.5.2 |

## Open questions

1. The original Step 3 was never defined. This phasing replaces the old step numbering.
2. Broker API token lifetime (thought to expire at midnight ET and go stale after about 2 hours idle) needs checking against the official developer docs before Phase 2.
3. Does the broker's market data agreement allow storing quotes or passing them to an AI model? Check before Phase 2.
4. Do FRED's terms allow a personal app to read its data into an AI model? Settle before switching on the connector in Phase 3.
