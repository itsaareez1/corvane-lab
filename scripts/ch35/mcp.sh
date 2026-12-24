#!/bin/bash
# Ask the carrier's MCP server something: mcp.sh METHOD [PARAMS]
curl -s http://carrier01:8080/mcp \
  -H "Content-Type: application/json" \
  -H "MCP-Protocol-Version: 2026-07-28" \
  -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"$1\",
       \"params\":${2:-{\}}}" | jq "${3:-.result}"
