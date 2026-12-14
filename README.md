# YouMonit MCP examples

Examples for the MCP server of [YouMonit](https://www.youmonit.com), a service that watches your websites, APIs, servers and AI agents and alerts you when something breaks.

With the MCP server connected, an AI assistant can answer "Is anything down?", show the uptime of a site, add a monitor or acknowledge an incident, using your YouMonit account. MCP (Model Context Protocol) is the open standard assistants use to reach outside tools.

## What is here

| File | What it does |
| --- | --- |
| `config/claude-code.sh` | One command that adds the server to Claude Code. |
| `config/mcp.json` | Configuration for Cursor, VS Code and other clients that take JSON. |
| `mcp_client.py` | A complete MCP conversation in plain Python, no MCP library. |
| `curl-examples.sh` | The same conversation with curl. |

## The server

| | |
| --- | --- |
| Address | `https://api.youmonit.com/api/mcp` |
| Transport | Streamable HTTP |
| Sign-in | `Authorization: Bearer <API key>` |

The key is the same one the REST API uses. Create it in the app under **Integrations & API**; it starts with `ymk_live_` and is shown once.

## Connect an assistant

**Claude Code**

```bash
claude mcp add --transport http youmonit https://api.youmonit.com/api/mcp \
  --header "Authorization: Bearer YOUR_API_KEY"
```

**Cursor, VS Code and other clients with a JSON configuration**

```json
{
  "mcpServers": {
    "youmonit": {
      "url": "https://api.youmonit.com/api/mcp",
      "headers": { "Authorization": "Bearer YOUR_API_KEY" }
    }
  }
}
```

Then ask, for example:

- "Is anything down right now?"
- "What was the uptime of my storefront over the last 30 days?"
- "Add a monitor for https://shop.example.com that checks every 5 minutes."
- "Pause the staging monitors."
- "Show me open incidents and acknowledge the one for the API."

## Tools

| Tool | What it does | Scope the key needs |
| --- | --- | --- |
| `list_monitors` | Monitors with their current state. Filter by state, type or tag. | `read:monitors` |
| `get_monitor` | Settings and current state of one monitor. | `read:monitors` |
| `get_monitor_checks` | Recent check results of a monitor. | `read:monitors` |
| `get_monitor_uptime` | Uptime and response time over 24h, 7d, 30d or 90d. | `read:monitors` |
| `create_monitor` | Creates a monitor and starts checking. | `write:monitors` |
| `update_monitor` | Changes, pauses or resumes a monitor. | `write:monitors` |
| `delete_monitor` | Deletes a monitor for good. | `write:monitors` |
| `list_incidents` | Incidents, newest first. | `read:incidents` |
| `get_incident` | Details of one incident. | `read:incidents` |
| `acknowledge_incident` | Marks an incident as being handled. | `write:incidents` |

## Choose the scopes with care

The assistant can do exactly what the key allows, in the one workspace the key belongs to.

- For an assistant that only looks, give the key `read:monitors` and `read:incidents`. It then cannot change or delete anything.
- Add `write:monitors` or `write:incidents` only when you want it to act.
- The limits of your [plan](https://www.youmonit.com/pricing) apply the same way as in the app.

## Talk to the server from your own code

`mcp_client.py` shows that MCP is plain JSON-RPC over HTTP: say hello, list the tools, call one. It needs Python 3.9 or newer and nothing else.

```bash
export YOUMONIT_API_KEY=ymk_live_your_key

python mcp_client.py                                   # list the tools
python mcp_client.py list_monitors                     # call a tool
python mcp_client.py list_monitors '{"status": "offline"}'
python mcp_client.py get_monitor_uptime '{"monitor_id": 123, "period": "30d"}'
```

The conversation it has:

```jsonc
// 1. hello
{"jsonrpc": "2.0", "id": 1, "method": "initialize",
 "params": {"protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "my-client", "version": "1.0"}}}

// 2. what can you do?
{"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}

// 3. do it
{"jsonrpc": "2.0", "id": 3, "method": "tools/call",
 "params": {"name": "list_monitors", "arguments": {"status": "offline"}}}
```

A tool answers with JSON text inside `result.content[0].text`. When `result.isError` is true, that text is a plain explanation for the assistant to read: a missing scope, a plan limit, an unknown id.

Good to know when writing your own client:

- Each request stands alone. There is no session to keep open.
- A wrong or missing key gets HTTP 401.
- Send a `User-Agent` that names your client. Requests with the default `Python-urllib` one are refused.

## Links

- [YouMonit](https://www.youmonit.com)
- [About the MCP server](https://www.youmonit.com/mcp)
- [API reference](https://www.youmonit.com/docs)
- [PHP API examples](https://github.com/youmonit/youmonit-api-php)
- [Python API examples](https://github.com/youmonit/youmonit-api-python)
- [Webhook receiver in PHP](https://github.com/youmonit/youmonit-webhook-php)
- Questions: support@youmonit.com

## License

MIT
