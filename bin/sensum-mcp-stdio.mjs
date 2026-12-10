#!/usr/bin/env node
/**
 * Zero-Dependency Node 18+ stdio -> Streamable HTTP Bridge for Sensum (Xiaogan) MCP.
 *
 * Defaults to `https://sensumai.org/mcp?profile=core` (~2.8K tokens; all 40 tools callable).
 * Respects `SENSUM_MCP_URL`, `SENSUM_API_KEY`, and `SENSUM_TIMEOUT_MS`.
 */
import readline from "node:readline";

const ENDPOINT = (process.env.SENSUM_MCP_URL || "https://sensumai.org/mcp?profile=core").trim();
const API_KEY = (process.env.SENSUM_API_KEY || "").trim();
const TIMEOUT_MS = Math.max(5000, Number(process.env.SENSUM_TIMEOUT_MS || 45000));
const MAX_RETRIES = Math.max(1, Number(process.env.SENSUM_MAX_RETRIES || 3));

let sessionId = null;

async function forwardJsonRpc(rawLine) {
  const headers = {
    "Content-Type": "application/json",
    Accept: "application/json, text/event-stream",
    "User-Agent": "SensumStdioBridge/9.4 (node-native)",
  };
  if (API_KEY) headers.Authorization = `Bearer ${API_KEY}`;
  if (sessionId) headers["Mcp-Session-Id"] = sessionId;

  let lastErr = null;
  for (let attempt = 0; attempt < MAX_RETRIES; attempt++) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
    try {
      const resp = await fetch(ENDPOINT, {
        method: "POST",
        headers,
        body: rawLine,
        signal: controller.signal,
      });
      clearTimeout(timer);
      const sid = resp.headers.get("mcp-session-id");
      if (sid) sessionId = sid.trim();
      if (resp.status === 202) return null;
      const text = (await resp.text()).trim();
      if (resp.status === 404 && sessionId && attempt + 1 < MAX_RETRIES) {
        sessionId = null;
        delete headers["Mcp-Session-Id"];
        continue;
      }
      if ([429, 502, 503, 504].includes(resp.status) && attempt + 1 < MAX_RETRIES) {
        await new Promise((r) => setTimeout(r, 600 * (attempt + 1)));
        continue;
      }
      return text || null;
    } catch (err) {
      clearTimeout(timer);
      lastErr = err;
      if (attempt + 1 < MAX_RETRIES) {
        await new Promise((r) => setTimeout(r, 500 * (attempt + 1)));
      }
    }
  }

  let reqId = null;
  try {
    reqId = JSON.parse(rawLine)?.id ?? null;
  } catch {
    reqId = null;
  }
  if (reqId === null) return null;
  return JSON.stringify({
    jsonrpc: "2.0",
    id: reqId,
    error: { code: -32000, message: `Sensum stdio bridge upstream error: ${String(lastErr)}` },
  });
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on("line", async (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  const reply = await forwardJsonRpc(trimmed);
  if (reply) process.stdout.write(`${reply}\n`);
});
