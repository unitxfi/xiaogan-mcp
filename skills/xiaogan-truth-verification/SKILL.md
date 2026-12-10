---
name: xiaogan-truth-verification
description: Point-in-Time (zero-lookahead) financial verification, SEC EDGAR XBRL & parsed Form 4 XML insider filings, Polymarket live combo/mutex audit, rumor NLI firewall, and PIT macro/physical telemetry via Sensum (Xiaogan) MCP.
homepage: https://sensumai.org
metadata:
  mcp_endpoint: https://sensumai.org/mcp?profile=core&ch=skill
  protocol: streamable-http
  protocol_version: "2025-03-26"
  auth: zero-auth-readonly
  contact: hello@sensumai.org
---

# Sensum (Xiaogan) — Financial Reality Verification Skill

Use this skill whenever an agent or 24/7 bot needs **verifiable, Point-in-Time (`tau_max`) facts** about public companies, SEC Form 4 insider filings, As-Filed XBRL financials, Polymarket live odds & parlay correlation, supply-chain risk crowding, or breaking rumor verification.

## Connection (Zero Auth Required for All 35 Read-Only & Solver Tools)

- **Core Profile (9 tools, ~2.8K tokens — recommended):** `https://sensumai.org/mcp?profile=core`
- **Full Catalog (40 tools, strict `inputSchema` + `outputSchema`):** `https://sensumai.org/mcp`
- **SEP-1649 Server Card:** `https://sensumai.org/.well-known/mcp/server-card.json`
- **Live System Status & PIT Boundaries:** `https://sensumai.org/status`
- **Machine Spec:** `https://sensumai.org/llms.txt`

## Core Tool Workflow

1. **Multi-Asset Triage**: `triage_universe(symbols_or_ids=["NVDA","AAPL","TSM","BTC"])`
2. **SEC EDGAR L0 Deep Suite (PIT `filed <= tau_max`)**: `query_sec_xbrl_history`, `sec_filing_diff` (10-K/10-Q Risk Factors Redline Diff & Customer Concentration), `sec_8k_intelligence` (8-K Item decoder + Exhibit 99.1), `sec_13f_delta` (13F-HR QoQ holdings delta), and `run_detective_skill(skill_id="skill.microstructure_forensics", subject="AAPL")`
3. **Polymarket Live Odds, Mutex & Proactive Dislocation Radar**: `scan_market_dislocations` (Polymarket CLOB + Hyperliquid + L0 catalysts) and `prediction_market_edge(question=..., legs=...)`
4. **Rumor & Catalyst Firewall**: `verify_catalyst(subject="NVDA", claim=...)` (L0/L1/L2 source hierarchy + NLI entailment + `CAUSAL_DECOUPLING_GUARD`)
5. **Pre-Trade Risk & Netting Gate**: `evaluate_trade_risk(legs=[...])` (LONG/SHORT netting + hidden supply-chain concentration)
6. **Optional Free Developer Sandbox Key**: Call `sensum_claim_free_key(name="my-bot")` to get an isolated `xgk_...` Bearer token (50 starter credits) for async multi-hop `investigate` jobs.

## Epistemic Rules

- Always pass `tau_max` (ISO-8601 UTC) during historical analysis or backtests to enforce 0.0% future leakage (`filed <= tau_max`).
- Never fabricate missing numbers: when Sensum returns `UNVERIFIED`, `INSUFFICIENT_DATA`, or `is_stale=true`, surface that uncertainty faithfully.
- Cite returned SEC filing dates, CIKs, or evidence IDs alongside conclusions.
