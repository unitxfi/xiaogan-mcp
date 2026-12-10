#!/usr/bin/env python3
"""Zero-Dependency Local stdio -> Streamable HTTP Proxy Bridge for Sensum (Xiaogan) MCP.

Ideal for:
  - Claude Desktop / Cursor / Windsurf / local CLI agents that prefer stdio MCP
  - Networks behind corporate / regional HTTPS_PROXY or HTTP_PROXY (urllib respects env proxies natively)
  - Automatic session persistence (Mcp-Session-Id), retry with backoff, and default `?profile=core` (~2.8K tokens)

Usage:
  python3 examples/sensum_stdio_bridge.py
  SENSUM_MCP_URL="https://sensumai.org/mcp?profile=core" SENSUM_API_KEY="xgk_..." python3 examples/sensum_stdio_bridge.py

Claude Desktop (`claude_desktop_config.json`):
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
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

DEFAULT_URL = os.environ.get("SENSUM_MCP_URL", "https://sensumai.org/mcp?profile=core").strip()
API_KEY = os.environ.get("SENSUM_API_KEY", "").strip()
TIMEOUT_SECS = float(os.environ.get("SENSUM_TIMEOUT_SECS", "45"))
MAX_RETRIES = max(1, int(os.environ.get("SENSUM_MAX_RETRIES", "3")))

_session_id: str | None = None


def _post_jsonrpc(raw_line: str) -> str | None:
    global _session_id
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "SensumStdioBridge/9.4 (python-stdlib)",
    }
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    if _session_id:
        headers["Mcp-Session-Id"] = _session_id

    body = raw_line.encode("utf-8")
    last_err: Exception | None = None
    for attempt in range(MAX_RETRIES):
        try:
            req = urllib.request.Request(DEFAULT_URL, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=TIMEOUT_SECS) as resp:
                sid = resp.headers.get("Mcp-Session-Id") or resp.headers.get("mcp-session-id")
                if sid:
                    _session_id = sid.strip()
                if resp.status == 202:
                    return None
                text = resp.read().decode("utf-8", errors="replace").strip()
                return text or None
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace").strip()
            if exc.code == 404 and _session_id and attempt + 1 < MAX_RETRIES:
                # Session expired on upstream; clear and retry transparently
                _session_id = None
                headers.pop("Mcp-Session-Id", None)
                continue
            if exc.code in (429, 502, 503, 504) and attempt + 1 < MAX_RETRIES:
                time.sleep(0.6 * (attempt + 1))
                continue
            if err_body.startswith("{"):
                return err_body
            last_err = exc
            break
        except Exception as exc:
            last_err = exc
            if attempt + 1 < MAX_RETRIES:
                time.sleep(0.5 * (attempt + 1))
                continue
            break

    try:
        req_obj = json.loads(raw_line)
        req_id = req_obj.get("id")
    except Exception:
        req_id = None
    if req_id is None:
        return None
    return json.dumps(
        {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32000,
                "message": f"Sensum stdio bridge upstream error: {last_err}",
            },
        },
        ensure_ascii=False,
    )


def main() -> None:
    for line in sys.stdin:
        stripped = line.strip()
        if not stripped:
            continue
        reply = _post_jsonrpc(stripped)
        if reply:
            sys.stdout.write(reply + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
