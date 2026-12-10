# Installing Xiaogan (Sensum) MCP Server

Xiaogan (`com.unitxfi/xiaogan`) is a hosted, remote **Streamable HTTP (`2025-03-26`)** MCP server. No local runtime, Docker container, Python/Node package, or API key is required for all 18 read-only and deterministic tools.

## Endpoint

- **Remote MCP URL:** `https://sensumai.org/mcp`
- **Transport:** `streamable-http`
- **Authentication:** None required for read-only & deterministic tools (optional Bearer token via `POST https://sensumai.org/api/v1/mcp/tenants` for write/queue tools)
- **Privacy Policy:** `https://sensumai.org/privacy`
- **Terms of Service:** `https://sensumai.org/terms`

## Client Configuration Snippets

### Claude Code
```bash
claude mcp add --transport http sensum "https://sensumai.org/mcp?profile=core&ch=claude-code"
```

### Cursor / Windsurf / VS Code / Antigravity (`mcp.json`)
```json
{
  "mcpServers": {
    "xiaogan": {
      "type": "http",
      "url": "https://sensumai.org/mcp?ch=ide"
    }
  }
}
```

### Cline (`cline_mcp_settings.json`)
```json
{
  "mcpServers": {
    "xiaogan": {
      "url": "https://sensumai.org/mcp?ch=cline",
      "transportType": "streamableHttp",
      "disabled": false,
      "autoApprove": [
        "resolve_entity",
        "get_subject_state",
        "batch_risk_gate",
        "list_deltas",
        "query_field_subgraph",
        "trace_talent_lineage",
        "find_hidden_paths",
        "solve_field_propagation",
        "get_event_chain",
        "sensum.truth_vector",
        "sensum_shock_verify",
        "sensum.pit_batch_slice",
        "run_detective_skill",
        "query_pit_lakehouse"
      ]
    }
  }
}
```

### Agent Skills CLI (`skills.sh` / Claude / Cursor / OpenClaw)
```bash
npx skills add unitxfi/xiaogan-mcp
```

## Verification Handshake

```bash
curl -s -X POST "https://sensumai.org/mcp" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```
