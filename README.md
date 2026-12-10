# Sensum (Xiaogan) MCP Server

[![Glama MCP Server](https://glama.ai/mcp/servers/unitxfi/xiaogan-mcp/badges/score.svg)](https://glama.ai/mcp/servers/unitxfi/xiaogan-mcp)

Remote **Streamable HTTP (`2025-03-26`) MCP server** for **Point-in-Time (`tau_max`) financial verification, SEC EDGAR L0 deep filings, Polymarket live combo/dislocation auditing, 10K-asset millisecond portfolio optimization, and 8ms High-Density 2.5D chip PDN solving** — hosted at [sensumai.org](https://sensumai.org).

- **Remote MCP Endpoint (Core Profile, 9 tools, ~2.8K tokens):** `https://sensumai.org/mcp?profile=core`
- **Remote MCP Endpoint (Full Catalog, 40 tools):** `https://sensumai.org/mcp`
- **Live System Status & PIT Boundaries:** [sensumai.org/status](https://sensumai.org/status) (`GET /api/v1/status`)
- **Interactive Polymarket Combo Auditor:** [sensumai.org/predictions](https://sensumai.org/predictions)
- **Machine Discovery:** [`/.well-known/mcp/server-card.json`](https://sensumai.org/.well-known/mcp/server-card.json) · [`/.well-known/mcp.json`](https://sensumai.org/.well-known/mcp.json) · [`/llms.txt`](https://sensumai.org/llms.txt)

---

## What Makes Sensum Different for 24/7 Bots & Agents?

1. **Zero-Auth Read-Only Access (< 3s setup)**: All read-only & proposal-only MCP tools work immediately over Streamable HTTP with no signup, no credit card, and no Docker container.
2. **Real Parsed SEC EDGAR L0 Deep Suite**: As-Filed XBRL financials (`filed <= tau_max` back to 2016), parsed **Form 4 XML** insider trades, **10-K/10-Q paragraph Redline Diff** (`sec_filing_diff`), **8-K + Exhibit 99.1** extractor (`sec_8k_intelligence`), and **13F-HR QoQ holdings delta** (`sec_13f_delta`).
3. **10K-Asset Live Quotes & Millisecond Phi-GDI Portfolio Optimizer**: `query_live_market_quotes` taps a **10,679-instrument** global feed (US/ETF, Crypto, HK/CN, Futures/FX + Hyperliquid live ticks); `optimize_portfolio` auto-injects Sensum's live L0 red-card exclusions and solves across **10,257 real assets** with 80-digit `Decimal` verification, Pareto tiers, and KKT shadow prices.
4. **8ms Chip / Circuit 2.5D PDN Verification Engine**: `solve_chip_pdn` solves High-Density Power-Integrity / 800G SI-PI / AEC-Q100 / 34W Fanless power rails with deterministic multi-rail hardware verification.
5. **Polymarket Live Odds, Mutex Audit & Dislocation Scanner**: `prediction_market_edge` + `scan_market_dislocations` detect impossible parlay legs (`joint_prob = 0.0`), NegRisk/monotone price inversions, and Hyperliquid vs. Polymarket divergences.
6. **Context-Budget Native**: `?profile=core` trims schema overhead by **74%+** (`40 tools -> 9 core tools`, ~2.8K tokens) while keeping all 40 tools directly callable.

---

## Quickstart: Connect in 10 Seconds

### Claude Code
```bash
claude mcp add --transport http sensum "https://sensumai.org/mcp?profile=core"
```

### Cursor / Windsurf / VS Code / Antigravity (`mcp.json`)
```json
{
  "mcpServers": {
    "sensum": {
      "type": "http",
      "url": "https://sensumai.org/mcp?profile=core"
    }
  }
}
```

### Local `stdio` Bridge (Zero-Dependency, Respects `HTTPS_PROXY` / Corporate Firewalls)
For Claude Desktop or restricted networks where direct HTTP to Cloudflare times out, run our open-source local `stdio` bridge (`Python 3` stdlib or `Node 18+`, defaults to `?profile=core`):
```json
{
  "mcpServers": {
    "sensum": {
      "command": "python3",
      "args": ["/path/to/xiaogan-mcp/examples/sensum_stdio_bridge.py"],
      "env": {
        "SENSUM_MCP_URL": "https://sensumai.org/mcp?profile=core",
        "HTTPS_PROXY": "http://127.0.0.1:7890"
      }
    }
  }
}
```
Or with Node 18+: `node bin/sensum-mcp-stdio.mjs` (`npx` compatible).

### Agent Skills CLI
```bash
npx skills add unitxfi/xiaogan-mcp
```

---

## Runnable Zero-Dependency Python 3 Examples (No API Key, No `pip install`)

### 1. 10K-Asset Portfolio Optimizer + 8ms Chip PDN Solver Demo
```bash
python3 examples/phi_gdi_portfolio_and_chip.py --budget 500000 --single-cap 6 --cash-floor 12
```

### 2. 24/7 SEC Form 4 XML Insider Trade & As-Filed XBRL Watchdog
```bash
python3 examples/sec_form4_insider_bot.py --symbols AAPL,NVDA,MSFT --once
# 24/7 Discord/Slack loop:
python3 examples/sec_form4_insider_bot.py --symbols AAPL,NVDA,TSLA --interval 600 --state-file seen.json --webhook "$WEBHOOK_URL"
```

### 3. 24/7 Polymarket Live Odds, Mutual-Exclusion & Trade Risk Bot
```bash
python3 examples/polymarket_mutex_monitor.py --once
```

### 4. Reproducible 8-Test Live Verification Benchmark
Verify protocol compliance, As-Filed 2022 PIT isolation, cold 13F zero-leakage, Polymarket mutex axiom, NLI prompt-injection defense, LONG/SHORT hedge netting, 10K-asset portfolio Phi-GDI, and 8ms chip PDN solving live:
```bash
python3 benchmarks/sensum_mcp_benchmark.py --url https://sensumai.org/mcp
```

---

## Tool Catalog Overview (40 Full · 9 in `?profile=core`)

| Category | Key Tools |
| :--- | :--- |
| **Core Screening & Topics** | `triage_universe`, `resolve_entity`, `get_subject_state`, `batch_risk_gate`, `list_hot_topics`, `get_topic_dossier` |
| **SEC EDGAR L0 Deep Suite** | `query_sec_xbrl_history` (`xbrl`/`form4`/`13f`), `sec_filing_diff`, `sec_8k_intelligence`, `sec_13f_delta`, `run_detective_skill`, `fetch_evidence_blob` |
| **10K Portfolio & Chip Solvers** | `query_live_market_quotes` (10,679 instruments), `optimize_portfolio` (10,257-asset Φ-GDI quantitative optimization + red-card filter), `solve_chip_pdn` (8ms 2.5D PDN + `deterministic circuit verifier`) |
| **Polymarket & Risk Gate** | `prediction_market_edge`, `scan_market_dislocations`, `evaluate_trade_risk`, `simulate_scenario`, `verify_catalyst`, `sensum_shock_verify` |
| **Graph & PIT Lakehouse** | `query_field_subgraph`, `find_hidden_paths`, `solve_field_propagation`, `query_pit_lakehouse` (FRED, Fama-French, USGS, EIA-930, ERA5) |
| **Auth / Async Investigation** | `sensum_claim_free_key` (free `xgk_` key, 50 starter credits), `investigate` (async multi-hop detective -> `get_job_status`) |

---

## Honest PIT Coverage Boundaries

Check live operational health anytime at [sensumai.org/status](https://sensumai.org/status):

| Data Layer | Earliest PIT Date | Guarantee |
| :--- | :--- | :--- |
| SEC EDGAR XBRL CompanyFacts | `2016-01-01` | Strict `filed <= tau_max` (As-Filed) |
| SEC L0 Filings (8-K / 10-K / Form 4 / 13F) | `2021-01-01` | Exact `acceptanceDateTime` -> `tau_available` |
| PIT Physical & Macro Lakehouse | `2018-01-01` | Read-only Parquet `tau <= tau_max` |
| Live Multi-Source News & Narrative Graph | `2026-12-02` | Real-time 7x24 ingestion |

---

- **Live Status & Degraded Source Transparency:** [sensumai.org/status](https://sensumai.org/status) (`GET /api/v1/status`)
- **Contact & Custom Quotas:** `hello@sensumai.org` · **Security:** `security@sensumai.org`
