#!/bin/sh
# Calls the eVoost Data MCP server with curl: no assistant, no key.
# Usage: sh examples/try.sh
# Each call is one JSON-RPC request over HTTP POST. With jq installed the
# answers are printed indented; without it, as they arrive.
set -eu

MCP="https://data.evoost.ai/mcp"

show() {
  if command -v jq >/dev/null 2>&1; then jq "${1:-.}"; else cat; echo; fi
}

call() {
  curl -sS --fail-with-body "$MCP" \
    -H 'content-type: application/json' \
    -H 'accept: application/json, text/event-stream' \
    -d "$1"
}

echo "== 1. The tools the server offers"
call '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' \
  | show '[.result.tools[] | {name, title}]'

echo "== 2. A name into a territory id"
call '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"find_territory","arguments":{"query":"Valladolid","country":"ES"}}}' \
  | show '.result.structuredContent'

echo "== 3. The latest figures of that territory, each with its source"
call '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_territory","arguments":{"territory":"ES:ine:47186","dataset":"es-appraised-value-municipalities"}}}' \
  | show '.result.structuredContent'

echo "== 4. Rows of a dataset: appraised value in Valladolid in 2007, 2025 and 2026"
call '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"query","arguments":{"dataset":"es-appraised-value-municipalities","where":[{"column":"territory","op":"eq","value":"ES:ine:47186"},{"column":"year","op":"in","value":[2007,2025,2026]}],"order_by":"year"}}}' \
  | show '.result.structuredContent | {source: .dataset.source.name, retrieved: .dataset.retrieved, total, rows}'

echo "== 5. Two territories on one measure: years of income for an 80 m2 flat, Madrid and Barcelona"
call '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"compare_territories","arguments":{"territories":["ES:ine:28079","ES:ine:08019"],"measure":"years_of_income"}}}' \
  | show '.result.structuredContent'

echo "== 6. How to cite a dataset"
call '{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"cite","arguments":{"dataset":"es-appraised-value-municipalities"}}}' \
  | show '.result.structuredContent'
