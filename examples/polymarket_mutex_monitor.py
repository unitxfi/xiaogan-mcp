#!/usr/bin/env python3
"""24/7 Polymarket Live Odds, Mutual-Exclusion & Trade Risk Bot (Zero Dependencies).

Connects directly to Sensum's Streamable HTTP MCP endpoint (https://sensumai.org/mcp)
with zero API key required for all read-only tools.

Usage:
  python3 examples/polymarket_mutex_monitor.py --once
  python3 examples/polymarket_mutex_monitor.py --interval 300 --webhook https://discord.com/api/webhooks/...
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone
from typing import Any

DEFAULT_MCP_URL = "https://sensumai.org/mcp"

DEFAULT_SCENARIOS: list[dict[str, Any]] = [
    {
        "label": "Mutex Parlay Axiom Audit (BTC > $200k AND BTC < $50k)",
        "tool": "prediction_market_edge",
        "arguments": {
            "legs": [
                {"question": "Will Bitcoin finish 2026 above $200,000?", "side": "YES", "market_price": 0.25},
                {"question": "Will Bitcoin finish 2026 below $50,000?", "side": "YES", "market_price": 0.20},
            ]
        },
    },
    {
        "label": "Live Polymarket Gamma Odds + L0 Check (NVDA Market Cap)",
        "tool": "prediction_market_edge",
        "arguments": {
            "question": "Will NVIDIA be the largest company by market cap in 2026?",
            "asset_hint": "NVDA",
        },
    },
    {
        "label": "Pre-Trade Supply-Chain Concentration Gate (NVDA + TSM)",
        "tool": "evaluate_trade_risk",
        "arguments": {
            "legs": [
                {"symbol": "NVDA", "side": "LONG", "weight": 0.5},
                {"symbol": "TSM", "side": "LONG", "weight": 0.5},
            ]
        },
    },
]


def mcp_call(url: str, tool_name: str, arguments: dict[str, Any], *, api_key: str = "", timeout: int = 30) -> dict[str, Any]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "Sensum-Polymarket-Monitor/1.0",
    }
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    payload = {
        "jsonrpc": "2.0",
        "id": int(time.time() * 1000) % 1000000,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "error" in data:
        raise RuntimeError(f"MCP error: {data['error']}")
    result = data.get("result") or {}
    if isinstance(result.get("structuredContent"), dict):
        return result["structuredContent"]
    for item in result.get("content") or []:
        if isinstance(item, dict) and item.get("type") == "text":
            try:
                return json.loads(item["text"])
            except Exception:
                return {"raw_text": item["text"]}
    return result


def post_webhook(webhook_url: str, message: str) -> None:
    body = json.dumps({"content": message[:1900], "text": message[:1900]}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "Sensum-Polymarket-Monitor/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as _:
        pass


def run_tick(url: str, *, api_key: str = "", webhook: str = "") -> list[str]:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [f"Sensum Polymarket & Risk Radar Tick [{ts}]"]
    print(f"\n=== {lines[0]} ===")

    for sc in DEFAULT_SCENARIOS:
        t0 = time.perf_counter()
        res = mcp_call(url, sc["tool"], sc["arguments"], api_key=api_key)
        ms = (time.perf_counter() - t0) * 1000.0
        if sc["tool"] == "prediction_market_edge":
            mode = res.get("mode") or "SINGLE_MARKET"
            if mode == "MULTI_LEG_COMBO":
                pa = res.get("pricing_audit") or {}
                verdict = res.get("combo_verdict") or "OK"
                naive_p = pa.get("naive_independent_prob")
                joint_p = pa.get("gdi_calibrated_joint_prob")
                mutex = res.get("mutual_exclusivity_detected")
                line = (
                    f"- [{sc['label']}] ({ms:.0f}ms) verdict={verdict} | "
                    f"mutex={mutex} | naive_p={naive_p} -> gdi_joint_p={joint_p}"
                )
            else:
                verdict = res.get("edge_regime") or "OK"
                mkt_p = res.get("market_price")
                bps = res.get("mispricing_bps")
                slug = res.get("slug") or "n/a"
                odds_src = res.get("odds_source") or "n/a"
                line = (
                    f"- [{sc['label']}] ({ms:.0f}ms) regime={verdict} | "
                    f"price={mkt_p} | edge_bps={bps} | slug={slug} | source={odds_src}"
                )
        else:
            decision = res.get("decision") or "OK"
            scale = res.get("position_scale_factor")
            crowding = [c.get("warning") for c in (res.get("crowding_risks") or []) if isinstance(c, dict)]
            reasons = (res.get("block_reasons") or [])[:1]
            line = (
                f"- [{sc['label']}] ({ms:.0f}ms) gate={decision} | "
                f"scale={scale} | crowding={crowding or ['NONE']} | note={reasons[0] if reasons else 'ok'}"
            )
        print(line)
        lines.append(line)

    if webhook:
        post_webhook(webhook, "\n".join(lines))
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description="24/7 Polymarket Live Odds & Mutual-Exclusion Auditor Bot")
    parser.add_argument("--url", default=DEFAULT_MCP_URL, help="Sensum Streamable HTTP MCP URL")
    parser.add_argument("--api-key", default="", help="Optional Sensum Bearer API key (xgk_...)")
    parser.add_argument("--webhook", default="", help="Optional Discord/Slack webhook URL for alerts")
    parser.add_argument("--interval", type=int, default=300, help="Loop interval in seconds (ignored with --once)")
    parser.add_argument("--once", action="store_true", help="Run a single scan tick and exit")
    args = parser.parse_args()

    while True:
        try:
            run_tick(args.url, api_key=args.api_key, webhook=args.webhook)
        except Exception as exc:
            print(f"[ERROR] scan tick failed: {exc}", file=sys.stderr)
            if args.once:
                return 1
        if args.once:
            return 0
        time.sleep(max(30, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
