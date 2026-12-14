#!/bin/sh
# Adds the YouMonit MCP server to Claude Code.
# Replace YOUR_API_KEY with a key from the app (Integrations & API).
claude mcp add --transport http youmonit https://api.youmonit.com/api/mcp \
  --header "Authorization: Bearer YOUR_API_KEY"
