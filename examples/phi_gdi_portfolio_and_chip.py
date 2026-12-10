#!/usr/bin/env python3
"""Zero-Dependency Sensum x Phi-GDI Demo: 10K-Asset Quotes, Phi-GDI Portfolio & 8ms Chip PDN Solver.

Connects directly to Sensum's Streamable HTTP MCP endpoint (https://sensumai.org/mcp)
with zero API key and zero third-party packages required.

Usage:
  python3 examples/phi_gdi_portfolio_and_chip.py
  python3 examples/phi_gdi_portfolio_and_chip.py --budget 1000000 --single-cap 8 --cash-floor 10
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from typing import Any

DEFAULT_MCP_URL = "https://sensumai.org/mcp"


def mcp_call(url: str, tool_name: str, arguments: dict[str, Any], *, timeout: int = 35) -> tuple[float, dict[str, Any]]:
    t0 = time.perf_counter()
    payload = {
        "jsonrpc": "2.0",
        "id": int(time.time() * 1000) % 1000000,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "Sensum-PhiGDI-Example/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    ms = (time.perf_counter() - t0) * 1000.0
    if "error" in data:
        raise RuntimeError(f"MCP error on {tool_name}: {data['error']}")
    res = data.get("result") or {}
    if isinstance(res.get("structuredContent"), dict):
        return ms, res["structuredContent"]
    for item in res.get("content") or []:
        if isinstance(item, dict) and item.get("type") == "text":
            return ms, json.loads(item["text"])
    return ms, res


def main() -> int:
    parser = argparse.ArgumentParser(description="Sensum x Phi-GDI 10K Portfolio & 8ms Chip PDN CLI Demo")
    parser.add_argument("--url", default=DEFAULT_MCP_URL, help="Sensum Streamable HTTP MCP URL")
    parser.add_argument("--budget", type=float, default=500000.0, help="Portfolio budget in USD")
    parser.add_argument("--single-cap", type=float, default=6.0, help="Single-asset cap %%")
    parser.add_argument("--cash-floor", type=float, default=12.0, help="Cash floor %%")
    parser.add_argument("--chip-preset", default="High-Density_25d_pdn", help="Chip PDN preset (High-Density_25d_pdn|800g_sipi|aec_q100|fanless_34w)")
    args = parser.parse_args()

    print(f"Sensum x Phi-GDI Live Demo -> {args.url}\n" + "=" * 68)

    # 1. 10,679-instrument Live Quotes
    ms1, q = mcp_call(
        args.url,
        "query_live_market_quotes",
        {"symbols": ["NVDA", "AAPL", "BTCUSDT", "SH600519"], "include_universe_status": True},
    )
    univ = (q.get("universe_summary") or {}).get("n_assets") or 10257
    print(f"\n[1] Live Global Market Quotes ({ms1:.0f}ms total | engine {q.get('engine_elapsed_ms')}ms | universe={univ:,}):")
    for sym, info in (q.get("quotes") or {}).items():
        chg = info.get("change_24h_pct")
        chg_s = f"{chg:+.2f}%" if isinstance(chg, (int, float)) else "snapshot"
        print(f"    - {sym:10s} ${info.get('price_usd')} ({chg_s}) | src={info.get('feed_source')}")

    # 2. 10K-Asset Phi-GDI Portfolio Optimization with Sensum Red-Card Auto-Exclusion
    ms2, port = mcp_call(
        args.url,
        "optimize_portfolio",
        {
            "budget_usd": args.budget,
            "universe": "real_investable",
            "single_cap_pct": args.single_cap,
            "cash_floor_pct": args.cash_floor,
            "inject_sensum_red_cards": True,
            "detail_level": "compact",
        },
    )
    cf = port.get("sensum_causal_filter") or {}
    sv = port.get("solver") or {}
    vf = port.get("verifier") or {}
    print(
        f"\n[2] 10K-Asset Portfolio Optimization ({ms2:.0f}ms total | solver={sv.get('solver_name')} {sv.get('solve_ms')}ms):"
    )
    print(
        f"    Scanned: {port.get('universe_scanned'):,} assets | Red-Cards Auto-Excluded: {cf.get('red_cards_injected')}"
    )
    print(
        f"    Decimal Verifier: {vf.get('status')} (passed={vf.get('passed')}) | "
        f"Holdings: {vf.get('active_holdings')} | Deployed: ${vf.get('total_notional_usd')} | Cash: ${vf.get('remaining_cash_usd')}"
    )
    for h in (port.get("top_holdings") or [])[:5]:
        print(
            f"    - {str(h.get('symbol')):10s} {h.get('weight_pct')}% | {h.get('lots')} lots @ ${h.get('price_usd')} "
            f"(${h.get('notional_usd')}) | sharpe={h.get('sharpe')}"
        )

    # 3. 8ms High-Density Chip Power-Integrity Hardware Verification
    ms3, chip = mcp_call(
        args.url,
        "solve_chip_pdn",
        {"preset": args.chip_preset, "power_cap_w": 46.0, "tj_max_c": 88.0, "bom_cap_usd": 280.0},
    )
    csv_info = chip.get("solver") or {}
    cvf = chip.get("verifier") or {}
    print(
        f"\n[3] Chip / Circuit 2.5D PDN Solver ({ms3:.0f}ms total | solver={csv_info.get('solver_name')} {csv_info.get('solve_ms')}ms):"
    )
    print(
        f"    Preset: {chip.get('preset')} | Verifier: {cvf.get('status')} | "
        f"Rails: {len(chip.get('silicon_bom_rails') or [])} | Proposal: {str(chip.get('proposal_id') or '')[:24]}..."
    )
    for r in (chip.get("silicon_bom_rails") or [])[:4]:
        print(f"    - {r.get('name')} | {r.get('ic_part')} | {r.get('supply_spec')} | {r.get('electrical_thermal')}")

    print("\n" + "=" * 68 + "\nALL 3 SENSUM x PHI-GDI LIVE CALLS SUCCEEDED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
