"""30-line Zero-Hallucination Financial Fact-Check & Shock Verification Example via Xiaogan MCP.

Works with zero API key and zero external dependencies (Python 3.9+ stdlib only).
Connects to https://sensumai.org/mcp?ch=github-example (Streamable HTTP MCP 2025-03-26).

Usage:
    python3 examples/financial_factcheck_mcp.py NVDA
    python3 examples/financial_factcheck_mcp.py 600519
"""

from __future__ import annotations

import json
import sys
import urllib.request

MCP_URL = "https://sensumai.org/mcp?ch=github-example"


def call_xiaogan(tool: str, arguments: dict) -> dict:
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": arguments}}
    req = urllib.request.Request(
        MCP_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "Xiaogan-Python-Example/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return (json.loads(resp.read().decode("utf-8")).get("result") or {}).get("structuredContent") or {}


def main() -> None:
    asset = sys.argv[1] if len(sys.argv) > 1 else "NVDA"
    state = call_xiaogan("get_subject_state", {"xg_id": asset, "detail_level": "compact"})
    shock = call_xiaogan("sensum_shock_verify", {"asset": asset})
    forensic = call_xiaogan("run_detective_skill", {"subject": asset, "skill_id": "skill.forensic_accounting"})
    df = state.get("deterministic_facts") or {}

    print(f"=== Xiaogan Reality Check: {state.get('display_name', asset)} ({state.get('xg_id', asset)}) ===")
    print(f"Risk Light      : {state.get('risk_light')} | Stance: {state.get('stance')} | Confidence: {state.get('confidence')}")
    print(f"Shock Verify    : {shock.get('regime') or shock.get('verdict')}")
    print(f"L0 Price / Rev  : {df.get('price_local_display') or df.get('price_usd')} | {df.get('latest_revenue_display') or df.get('latest_revenue_local_display')}")
    print(f"Forensic Skill  : {forensic.get('verdict') or forensic.get('status')} — {str(forensic.get('summary') or '')[:160]}")


if __name__ == "__main__":
    main()
