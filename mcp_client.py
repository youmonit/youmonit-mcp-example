"""Talk to the YouMonit MCP server without any MCP library.

The Model Context Protocol is JSON-RPC over HTTP. This script shows the
whole conversation in the open: say hello, list the tools, call one.
Standard library only.

    export YOUMONIT_API_KEY=ymk_live_your_key
    python mcp_client.py                      list the tools
    python mcp_client.py list_monitors        call a tool
    python mcp_client.py list_monitors '{"status": "offline"}'
    python mcp_client.py get_monitor_uptime '{"monitor_id": 123, "period": "30d"}'

More about the server: https://www.youmonit.com/mcp
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import urllib.error
import urllib.request

ENDPOINT = "https://api.youmonit.com/api/mcp"
PROTOCOL = "2025-06-18"


class McpError(Exception):
    pass


class YouMonitMcp:
    def __init__(self, api_key: str, endpoint: str = ENDPOINT):
        self.api_key = api_key
        self.endpoint = endpoint
        self._ids = itertools.count(1)

    def _post(self, message: dict) -> dict | None:
        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(message).encode(),
            method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "MCP-Protocol-Version": PROTOCOL,
                # Name your client. Requests with Python's default
                # User-Agent are refused before they reach the server.
                "User-Agent": "youmonit-mcp-example/1.0",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                raw = res.read()
        except urllib.error.HTTPError as e:
            raise McpError(f"HTTP {e.code}: {e.read().decode(errors='replace')}") from None
        return json.loads(raw) if raw else None    # a notification gets an empty 202

    def rpc(self, method: str, params: dict | None = None) -> dict:
        """A request: has an id and gets a result or an error back."""
        answer = self._post({"jsonrpc": "2.0", "id": next(self._ids),
                             "method": method, "params": params or {}})
        if answer is None:
            raise McpError("empty answer")
        if "error" in answer:
            raise McpError(f"{answer['error'].get('code')}: {answer['error'].get('message')}")
        return answer["result"]

    def notify(self, method: str) -> None:
        """A notification: no id, no answer."""
        self._post({"jsonrpc": "2.0", "method": method})

    # ---- the three steps of an MCP session ------------------------------
    def initialize(self) -> dict:
        result = self.rpc("initialize", {
            "protocolVersion": PROTOCOL,
            "capabilities": {},
            "clientInfo": {"name": "youmonit-mcp-example", "version": "1.0"},
        })
        self.notify("notifications/initialized")
        return result

    def list_tools(self) -> list[dict]:
        return self.rpc("tools/list")["tools"]

    def call(self, tool: str, arguments: dict | None = None):
        """Call a tool. The result comes as JSON text inside `content`."""
        result = self.rpc("tools/call", {"name": tool, "arguments": arguments or {}})
        text = result["content"][0]["text"] if result.get("content") else ""
        if result.get("isError"):
            # A tool error is a normal answer the assistant is meant to read:
            # a missing scope, a plan limit, an unknown id.
            raise McpError(text)
        try:
            return json.loads(text)
        except ValueError:
            return text


def main() -> int:
    key = os.environ.get("YOUMONIT_API_KEY", "")
    if not key:
        print("Set your API key first:\n  export YOUMONIT_API_KEY=ymk_live_...", file=sys.stderr)
        return 1

    mcp = YouMonitMcp(key)
    try:
        info = mcp.initialize()
        server = info.get("serverInfo", {})
        print(f"Connected to {server.get('title') or server.get('name')} "
              f"(protocol {info.get('protocolVersion')})\n", file=sys.stderr)

        if len(sys.argv) < 2:
            for tool in mcp.list_tools():
                needs = ", ".join(tool["inputSchema"].get("required", [])) or "-"
                print(f"{tool['name']:<22} {tool['description']}\n{'':<22} required: {needs}\n")
            return 0

        arguments = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        print(json.dumps(mcp.call(sys.argv[1], arguments), indent=2, ensure_ascii=False))
    except McpError as e:
        print(f"MCP error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
