# Security Policy

## Architecture & Security Boundaries

Xiaogan (Sensum) operates with defense-in-depth across edge gateway and application layers:

- **Fail-Closed Read-Only Sandbox**: Anonymous public MCP access is strictly read-only and deterministic. State-mutating operations require valid SHA-256 hashed Bearer tokens with strict per-tenant isolation.
- **Zero-Lookahead & Epistemic Integrity**: Primary L0 evidence is separated from L2 social feeds, and historical Point-in-Time queries enforce immutable `tau_available <= tau_max`.
- **Outbound SSRF Firewall**: All outbound evidence fetches and HMAC-SHA256 signed webhooks block RFC1918 private networks, loopback, link-local metadata endpoints, non-HTTP(S) schemes, and unsafe redirects.
- **Public Manifest Repository**: This repository (`unitxfi/xiaogan-mcp`) intentionally contains only public MCP protocol metadata, documentation, and skill specifications — zero backend credentials or proprietary server source code.

## Reporting a Vulnerability

If you discover a security vulnerability, authorization bypass, SSRF vector, or data integrity issue in `sensumai.org` or its MCP endpoints:

- **Email:** `hello@sensumai.org` (Subject: `[Security] Xiaogan Disclosure`)
- **Response SLA:** Initial acknowledgment within **24 hours**.

Please do not publicly disclose or exploit issues before coordinated remediation.
