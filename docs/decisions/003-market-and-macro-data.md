# ADR 003: Market and Macro Data Sources

## Status
Accepted

## Context
Portfolio Forge needs current prices, price history, basic fundamentals and a little macro context (interest rates, inflation, unemployment). No single free source covers all of it, and each has its own limits and terms. The data must fit a single-user local tool and the 10-day plan in [ADR 002](002-scope-and-phasing.md).

## Decisions

### One source per job, behind a shared interface

| Need | Source | Phase |
|---|---|---|
| Price history, basic fundamentals | yfinance, with Tiingo (free plan) as backup | 1 |
| Current quotes for holdings | Broker API; yfinance until Phase 2 | 2 |
| Macro panel for the user | FRED API, fetched live | 3 |
| Macro context for the Advisor | Official FRED MCP Connector | 3 |

yfinance is unofficial and can break without warning, so Tiingo sits behind the same provider interface. The broker's market API documents quotes, symbol lookup and options, but no price history endpoint, so it can't replace the others.

Alternatives considered:
- **yfinance only** — no fallback when it breaks.
- **Broker API only** — no price history, and nothing works until developer keys arrive.
- **Finnhub, Alpha Vantage, Twelve Data, Massive (formerly Polygon)** — tighter free limits or less free history than Tiingo, according to comparison sites.

### FRED for macro data, never stored
The macro panel shows four series: Fed funds rate (`FEDFUNDS`), CPI year over year (`CPIAUCSL`), unemployment (`UNRATE`) and the 10-year Treasury yield (`DGS10`). FRED's terms prohibit storing, caching or archiving its content, so values are fetched live and never written to SQLite, files, saved reports, logs, traces or test fixtures. Tests use made-up values.

Alternatives considered:
- **Cache FRED values in SQLite** — faster, but against the terms.
- **Treasury and BLS APIs directly** — two more integrations for the same four numbers. This is the fallback if FRED's terms become a problem.

### The Advisor reads macro data through the official FRED MCP Connector
The St. Louis Fed runs the connector at `https://mcp.stlouisfed.org`. The Advisor connects with LangChain's built-in MCP support (`langchain[mcp]`, currently in beta), signing in through OAuth with a free FRED MCP Connector account.

The Advisor's checkpointer saves agent state, including tool results, which would store FRED data. So the FRED tools run inside a separate macro sub-agent, wrapped as a tool:
- It runs without a checkpointer (`checkpointer=False`) and with tracing off.
- It returns a short summary in words, with FRED series IDs but no FRED values. Only that summary reaches the Advisor's saved state and reports.
- It can use only the search, metadata and observations tools, not the download-link or graph tools.

If the connector is unavailable, the Advisor still produces a report and says macro context is missing.

Alternatives considered:
- **Give the Advisor the FRED tools directly** — simplest, but the checkpointer would store FRED data.
- **Community FRED MCP servers** — unofficial, and need an API key. The official connector does the same job.
- **No macro data for the Advisor** — loses useful context and a chance to learn MCP.

## Consequences
- The user needs a Tiingo key, a FRED API key and a FRED MCP Connector account.
- Phase 3 starts with a short check that our own client can sign in and list the connector's tools. Its published sign-in settings include client registration, but its help page only discusses AI assistants.
- FRED's terms also bar use "in connection with the development or training" of software or AI. They don't clearly address a personal app that reads FRED data into a model, so this needs a full read of the terms, or an answer from FRED, before the connector is switched on.
- The app must show FRED's attribution notices and cite FRED as the source.
- Tiingo's free plan allows 50 requests an hour, 1,000 a day and 500 symbols a month, for internal use only.
- The broker's market data agreement must be checked before storing its quotes or passing them to a model.
- This adds about half a day to the plan.
