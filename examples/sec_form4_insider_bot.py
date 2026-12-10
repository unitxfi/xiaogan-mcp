#!/usr/bin/env python3
"""24/7 SEC Form 4 XML Insider Trade & As-Filed XBRL Watchdog Bot (Zero Dependencies).

Polls Sensum's Streamable HTTP MCP endpoint (https://sensumai.org/mcp) to:
  1. Check live risk lights, market quotes & latest As-Filed SEC XBRL financials
  2. Parse 30-day SEC EDGAR Form 4 XML open-market insider sales & buys (`skill.microstructure_forensics`)
  3. Deduplicate seen Form 4 filings across loop ticks and optionally alert Discord/Slack

Usage:
  python3 examples/sec_form4_insider_bot.py --symbols AAPL,NVDA,MSFT --once
  python3 examples/sec_form4_insider_bot.py --symbols AAPL,NVDA,TSLA --interval 600 --webhook https://...
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from typing import Any

DEFAULT_MCP_URL = "https://sensumai.org/mcp"


def mcp_call(url: str, tool_name: str, arguments: dict[str, Any], *, api_key: str = "", timeout: int = 30) -> dict[str, Any]:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "Sensum-Form4-Watchdog/1.0",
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
        headers={"Content-Type": "application/json", "User-Agent": "Sensum-Form4-Watchdog/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as _:
        pass


def load_seen(state_path: str) -> set[str]:
    if not state_path or not os.path.exists(state_path):
        return set()
    try:
        with open(state_path, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except Exception:
        return set()


def save_seen(state_path: str, seen: set[str]) -> None:
    if not state_path:
        return
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(sorted(seen)[-5000:], f)


def scan_symbol(url: str, symbol: str, seen: set[str], *, api_key: str = "") -> list[str]:
    alerts: list[str] = []
    state = mcp_call(url, "get_subject_state", {"xg_id": symbol, "detail_level": "compact"}, api_key=api_key)
    risk = state.get("risk_light") or "UNKNOWN"
    facts = state.get("deterministic_facts") or {}
    price = facts.get("price_usd")
    pe = facts.get("pe_ratio")

    # Fetch As-Filed latest annual XBRL snapshot
    xbrl = mcp_call(url, "query_sec_xbrl_history", {"subject": symbol, "filing_type": "xbrl"}, api_key=api_key)
    stmts = xbrl.get("statements") or []
    latest_xbrl = stmts[-1] if stmts else {}
    rev_m = (latest_xbrl.get("usd_millions") or {}).get("revenue")
    xbrl_tag = (
        f"{latest_xbrl.get('period')} rev=${rev_m:,.0f}M (filed {latest_xbrl.get('latest_filed_date')})"
        if rev_m
        else "n/a"
    )
    print(f"\n[{symbol}] risk={risk} | price=${price} | PE={pe} | SEC XBRL: {xbrl_tag}")

    # Parse 30-day SEC Form 4 XML insider transactions
    micro = mcp_call(
        url,
        "run_detective_skill",
        {"skill_id": "skill.microstructure_forensics", "subject": symbol},
        api_key=api_key,
    )
    out = (micro.get("skill_outputs") or {}).get("skill.microstructure_forensics") or {}
    f4 = out.get("form4_xml_details") or {}
    summ = f4.get("summary") or {}
    filings_parsed = int(f4.get("filings_parsed") or 0)
    sales_usd = float(summ.get("open_market_sales_usd") or 0.0)
    buys_usd = float(summ.get("open_market_buys_usd") or 0.0)
    net_usd = float(summ.get("net_open_market_usd") or 0.0)
    status = out.get("triangulation_status") or "QUIET"
    print(
        f"  Form 4 (30d): status={status} | parsed={filings_parsed} | "
        f"open_sales=${sales_usd:,.0f} | open_buys=${buys_usd:,.0f} | net=${net_usd:+,.0f}"
    )

    for tx in (f4.get("recent_transactions") or [])[:3]:
        key = f"{symbol}:{tx.get('accession') or tx.get('filing_date')}:{tx.get('owner')}:{tx.get('shares')}"
        if key in seen:
            continue
        owner = tx.get("owner") or "Insider"
        role = tx.get("role") or ""
        code = tx.get("transaction_code") or tx.get("code") or "?"
        shares = tx.get("shares") or 0
        val = tx.get("value_usd") or 0
        tx_date = tx.get("transaction_date") or tx.get("filing_date") or ""
        line = f"  -> [{tx_date}] {owner} ({role}) code={code} | {shares:,.0f} sh (~${val:,.0f})"
        print(line)
        alerts.append(f"[{symbol}] {line.strip()}")
        seen.add(key)

    return alerts


def main() -> int:
    parser = argparse.ArgumentParser(description="24/7 SEC Form 4 XML Insider Trade & XBRL Watchdog Bot")
    parser.add_argument("--url", default=DEFAULT_MCP_URL, help="Sensum Streamable HTTP MCP URL")
    parser.add_argument("--symbols", default="AAPL,NVDA,MSFT", help="Comma-separated equity tickers")
    parser.add_argument("--api-key", default="", help="Optional Sensum Bearer API key (xgk_...)")
    parser.add_argument("--webhook", default="", help="Optional Discord/Slack webhook URL")
    parser.add_argument("--state-file", default="", help="Optional JSON file path to persist seen Form 4 transactions")
    parser.add_argument("--interval", type=int, default=600, help="Loop interval in seconds (ignored with --once)")
    parser.add_argument("--once", action="store_true", help="Run a single check and exit")
    args = parser.parse_args()

    symbols = [s.strip().upper() for s in args.symbols.split(",") if s.strip()]
    seen = load_seen(args.state_file)

    while True:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        print(f"=== Sensum SEC Form 4 & XBRL Watchdog [{ts}] ===")
        all_alerts: list[str] = []
        for sym in symbols:
            try:
                all_alerts.extend(scan_symbol(args.url, sym, seen, api_key=args.api_key))
            except Exception as exc:
                print(f"  [WARN] {sym}: {exc}", file=sys.stderr)
        save_seen(args.state_file, seen)
        if all_alerts and args.webhook:
            post_webhook(args.webhook, f"Sensum SEC Form 4 Alerts ({ts}):\n" + "\n".join(all_alerts))
        if args.once:
            return 0
        time.sleep(max(60, args.interval))


if __name__ == "__main__":
    raise SystemExit(main())
