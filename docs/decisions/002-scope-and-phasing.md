# ADR 002: Scope and Phasing

## Status
Accepted

## Context
The original plan covered a wide scope: deep multi-agent systems, Markowitz/factor/Black-Litterman models, crypto and sentiment data, a paper-trading engine, and live brokerage trading. The user wants a working tool in about 10 days at a few hours a day, often offline, with Claude Code agents doing most of the build. Only one brokerage is in scope, and the user makes the final call on every trade. The project has two goals: learn the tech, and run a personal portfolio tool on real holdings.

## Decisions

### A 10-day plan in phases, each phase a usable product
Phases: 0 foundation + agent setup, 1 Portfolio Ledger, 2 live broker sync (read-only), 3 AI Advisor, 4 React dashboard (in parallel from Day 4). Each phase has "done" criteria that agents can check unattended. Details are in [vision.md](../vision.md).

Alternatives considered:
- **Build in layers** (finish data, then portfolio, then agents) — nothing usable until late; a bad fit for limited, interrupted time.
- **Keep the full original scope** — doesn't fit 10 days.

### CSV import before the live API
Phase 1 imports the broker's CSV exports. The ledger becomes useful with no OAuth or API approval needed, and the importer sets up the provider interface that the API client later implements.

Alternatives considered:
- **Live API first** — blocks all progress on getting the broker's developer keys and on the OAuth work.

### Read-only broker access through the official developer API
Phase 2 uses the broker's own developer API (OAuth 1.0a), sandbox first, read-only: accounts, positions, balances, quotes. Other data sources are covered in [ADR 003](003-market-and-macro-data.md).

Alternatives considered:
- **Community brokerage MCP servers** — unvetted third-party code holding brokerage credentials, maintenance unknown, some able to place orders. Rejected.
- **Hosted aggregators** (Trade It, Truthifi, BankSync) — send account data to a third party. Rejected for privacy reasons.

### No automated order placement
The system proposes trades, a deterministic rules gate (do-not-trade list, no-trade dates) checks them, and the user places orders manually with the broker. Order endpoints are not wired up at all, and a test enforces that.

Alternatives considered:
- **Agent-placed orders with human approval** — technically possible, but a mistake costs real money, so it needs its own safety design first. Deferred to the backlog.

### deepagents + LangGraph interrupts for the Advisor
The Advisor is a `deepagents` agent (planner, virtual filesystem, Risk Manager sub-agent). LangGraph interrupts and a checkpointer pause the run until the user approves or rejects. The rules gate is plain code, not an LLM decision.

Alternatives considered:
- **A plain LangGraph `StateGraph` only** — more to build by hand; deepagents gives planning and sub-agents out of the box, and the interrupts are still learned directly.
- **A single tool-calling loop with no framework** — misses the learning goal and gives no pause/resume.

### React for the UI, built in parallel
Vite + React + TanStack Query, built by a frontend agent from Day 4 against the growing API.

Alternatives considered:
- **Streamlit** — faster to build, but the user prefers React for the learning value and as a longer-term base.

### Deferred
Paper-trading simulator, order placement through the API, Markowitz/factor/Black-Litterman, crypto/on-chain/sentiment data, and deeper multi-sub-agent architectures move to the backlog.

## Consequences
- Every phase leaves a working tool, so stopping early still pays off.
- Phase 2 depends on getting the broker's developer keys; Phase 1 works without them.
- Running the React work in parallel needs a stable API contract early; OpenAPI from FastAPI is the source of truth.
- The paper-trading simulator replaces Alpaca in the original roadmap but is deferred, so recommendations can't be tested against simulated execution within 10 days.
- The original step-based curriculum is replaced by the per-phase learning topics in vision.md.
