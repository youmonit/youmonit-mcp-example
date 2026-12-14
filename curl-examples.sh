#!/bin/sh
# The same conversation as mcp_client.py, with curl.
#   export YOUMONIT_API_KEY=ymk_live_your_key
#   sh curl-examples.sh
set -e
: "${YOUMONIT_API_KEY:?Set YOUMONIT_API_KEY first}"
URL=https://api.youmonit.com/api/mcp

call() {
  curl -sS -X POST "$URL" \
    -H "Authorization: Bearer $YOUMONIT_API_KEY" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json, text/event-stream" \
    -d "$1"
  echo
}

echo "--- initialize"
call '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}}}'

echo "--- tools/list"
call '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'

echo "--- tools/call list_monitors (only those that are down)"
call '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"list_monitors","arguments":{"status":"offline"}}}'
