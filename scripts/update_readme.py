#!/usr/bin/env python3
"""Rebuild the generated blocks of README.md from the live server and API.

Reads the MCP server (https://data.evoost.ai/mcp) and the REST API
(https://data.evoost.ai/api/v1) and rewrites what sits between the
`<!-- BEGIN GENERATED: name -->` and `<!-- END GENERATED: name -->` markers.

If the server does not answer, or answers something this script does not
expect, it exits with a non-zero status and writes nothing. Running it twice
in a row leaves the file as it was. Python standard library only.

    python3 scripts/update_readme.py           rewrite README.md if needed
    python3 scripts/update_readme.py --check   exit 1 if README.md is out of date
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SITE = "https://data.evoost.ai"
MCP_URL = f"{SITE}/mcp"
API = f"{SITE}/api/v1"
SERVER_CARD = f"{SITE}/.well-known/mcp/server-card.json"
README = Path(__file__).resolve().parent.parent / "README.md"
USER_AGENT = "evoost-data-mcp-guide (+https://github.com/evoost-ai/evoost-data-mcp)"

# The newest protocol version this script knows; the server answers with the
# one it will speak.
PROTOCOL_VERSION = "2025-11-25"

# Tools the prose of README.md names outside the generated blocks. If the
# server drops or renames one, the prose is wrong and a person has to fix it.
TOOLS_IN_PROSE = (
    "list_countries",
    "list_datasets",
    "query",
    "find_territory",
    "get_territory",
    "compare_territories",
    "cite",
    "list_findings",
)

# The call shown as the example of an answer.
EXAMPLE_CALL = {
    "name": "query",
    "arguments": {
        "dataset": "es-appraised-value-municipalities",
        "where": [{"column": "territory", "op": "eq", "value": "ES:ine:47186"}],
        "columns": ["territory", "name", "year", "value_eur_m2", "quarters"],
        "order_by": "year",
        "order": "desc",
        "limit": 2,
    },
}


class Unexpected(Exception):
    """The server or the API answered something this script cannot use."""


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise Unexpected(message)


def fetch(url: str, body: dict | None = None) -> tuple[str, str]:
    """Return (content type, text) of a GET, or of a POST when a body is given."""
    headers = {"user-agent": USER_AGENT, "accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["content-type"] = "application/json"
        headers["accept"] = "application/json, text/event-stream"
    last: Exception | None = None
    for attempt in range(3):
        if attempt:
            time.sleep(2 * attempt)
        request = urllib.request.Request(url, data=data, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                content_type = response.headers.get("content-type", "")
                return content_type, response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            last = error
            if error.code not in (429, 500, 502, 503, 504):
                break
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            last = error
    raise Unexpected(f"{url} did not answer: {last}")


def get_json(url: str) -> dict:
    _, text = fetch(url)
    try:
        answer = json.loads(text)
    except ValueError as error:
        raise Unexpected(f"{url} did not return JSON: {error}") from error
    expect(isinstance(answer, dict), f"{url} did not return a JSON object")
    return answer


def rpc(method: str, params: dict | None = None) -> dict:
    """One JSON-RPC request to the MCP server; returns its `result`."""
    body: dict = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        body["params"] = params
    content_type, text = fetch(MCP_URL, body)
    if content_type.startswith("text/event-stream"):
        chunks = [line[5:].strip() for line in text.splitlines() if line.startswith("data:")]
        expect(bool(chunks), f"{method}: empty event stream")
        text = chunks[-1]
    try:
        answer = json.loads(text)
    except ValueError as error:
        raise Unexpected(f"{method} did not return JSON: {error}") from error
    expect(isinstance(answer, dict), f"{method} did not return a JSON object")
    expect("error" not in answer, f"{method} returned an error: {answer.get('error')}")
    result = answer.get("result")
    expect(isinstance(result, dict), f"{method} returned no result")
    return result


def english(value: object, what: str) -> str:
    """The English text of a field that comes as {"es": ..., "en": ...} or as a string."""
    if isinstance(value, dict):
        value = value.get("en")
    expect(isinstance(value, str) and value.strip() != "", f"{what} has no English text")
    return str(value).strip()


def cell(text: str) -> str:
    """Text that is safe inside a Markdown table cell."""
    return " ".join(text.split()).replace("|", "\\|")


def plural(count: int, noun: str) -> str:
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def drop_spanish(value: object) -> object:
    """The same structure without the `es` member of each bilingual text."""
    if isinstance(value, dict):
        if set(value) == {"es", "en"}:
            return {"en": value["en"]}
        return {key: drop_spanish(item) for key, item in value.items()}
    if isinstance(value, list):
        return [drop_spanish(item) for item in value]
    return value


def read_countries() -> dict[str, str]:
    """Country code -> English name."""
    countries = get_json(f"{API}/countries").get("countries")
    expect(isinstance(countries, list) and bool(countries), "/countries returned no countries")
    names = {}
    for country in countries:
        expect(isinstance(country, dict) and isinstance(country.get("code"), str), "/countries: an entry has no code")
        names[country["code"]] = english(country.get("name"), "country name")
    return names


def read_datasets() -> list[dict]:
    answer = get_json(f"{API}/datasets")
    datasets = answer.get("datasets")
    expect(isinstance(datasets, list) and bool(datasets), "/datasets returned no datasets")
    expect(answer.get("count") == len(datasets), "/datasets: count does not match the list")
    for dataset in datasets:
        expect(isinstance(dataset, dict), "/datasets: an entry is not an object")
        expect(isinstance(dataset.get("id"), str) and bool(dataset["id"]), "/datasets: an entry has no id")
    return datasets


def compact_texts(pretty: str) -> str:
    """Put each {"en": "..."} of an indented JSON text on one line."""
    return re.sub(r'\{\n\s+("en": "(?:[^"\\]|\\.)*")\n\s+\}', r"{\1}", pretty)


def block_datasets(datasets: list[dict], names: dict[str, str]) -> str:
    lines = [
        f"{plural(len(datasets), 'dataset')}, read from [`{API}/datasets`]({API}/datasets).",
        "",
        "| Dataset | Title | Source | Period | Grain | Countries |",
        "|---|---|---|---|---|---|",
    ]
    for dataset in datasets:
        dataset_id = dataset["id"]
        page = (dataset.get("links") or {}).get("page")
        expect(
            isinstance(page, str) and page.startswith(f"{SITE}/"),
            f"{dataset_id}: no page link on {SITE}",
        )
        codes = dataset.get("countries")
        expect(isinstance(codes, list) and bool(codes), f"{dataset_id}: no countries")
        for code in codes:
            expect(code in names, f"{dataset_id}: unknown country {code}")
        source = dataset.get("source")
        expect(isinstance(source, str) and bool(source), f"{dataset_id}: no source")
        lines.append(
            "| [`{id}`]({page}) | {title} | {source} | {period} | {grain} | {countries} |".format(
                id=dataset_id,
                page=page,
                title=cell(english(dataset.get("title"), f"{dataset_id} title")),
                source=cell(source),
                period=cell(english(dataset.get("period"), f"{dataset_id} period")),
                grain=cell(english(dataset.get("grain"), f"{dataset_id} grain")),
                countries=cell(", ".join(names[code] for code in codes)),
            )
        )
    return "\n".join(lines)


def read_tools() -> list[dict]:
    tools = rpc("tools/list").get("tools")
    expect(isinstance(tools, list) and bool(tools), "tools/list returned no tools")
    for tool in tools:
        expect(isinstance(tool, dict), "tools/list: an entry is not an object")
        expect(isinstance(tool.get("name"), str) and bool(tool["name"]), "tools/list: a tool has no name")
        expect(
            isinstance(tool.get("description"), str) and bool(tool["description"].strip()),
            f"tools/list: {tool['name']} has no description",
        )
    return tools


def block_tools(tools: list[dict]) -> str:
    read_only = all((tool.get("annotations") or {}).get("readOnlyHint") is True for tool in tools)
    lines = [
        f"{plural(len(tools), 'tool')}, read from `tools/list`. The descriptions are the server's own."
        + (" Every one is annotated as read-only (`readOnlyHint: true`)." if read_only else ""),
        "",
        "| Tool | What it does |",
        "|---|---|",
    ]
    for tool in tools:
        lines.append(f"| `{tool['name']}` | {cell(tool['description'])} |")
    return "\n".join(lines)


def block_findings() -> str:
    answer = get_json(f"{API}/findings")
    findings = answer.get("findings")
    expect(isinstance(findings, list), "/findings returned no list")
    expect(answer.get("count") == len(findings), "/findings: count does not match the list")
    return (
        f"{plural(len(findings), 'finding')} published. Each one, with its chart, how to read it "
        f"and what it does not say, is at [{SITE.removeprefix('https://')}/en/findings]({SITE}/en/findings); "
        f"the same list comes from the `list_findings` tool and from [`{API}/findings`]({API}/findings)."
    )


def block_limits(tools: list[dict]) -> str:
    rate = get_json(API).get("rate_limit")
    expect(isinstance(rate, dict), "/api/v1 has no rate_limit")
    limit, window = rate.get("limit"), rate.get("windowSeconds")
    expect(isinstance(limit, int) and limit > 0, "/api/v1: rate_limit.limit is not a positive integer")
    expect(isinstance(window, int) and window > 0, "/api/v1: rate_limit.windowSeconds is not a positive integer")

    query = next((tool for tool in tools if tool["name"] == "query"), None)
    expect(query is not None, "tools/list has no query tool")
    rows = ((query.get("inputSchema") or {}).get("properties") or {}).get("limit") or {}
    maximum = rows.get("maximum")
    expect(isinstance(maximum, int) and maximum > 0, "query: limit has no maximum")

    return "\n".join(
        [
            f"- {limit} requests every {window} seconds per client (`rate_limit` at [`{API}`]({API})).",
            f"- At most {maximum} rows per `query` call (the maximum of `limit` in its input schema); "
            "the answer carries `total`, and `offset` pages through the rest.",
        ]
    )


def block_server() -> str:
    init = rpc(
        "initialize",
        {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "evoost-data-mcp-guide", "version": "1"},
        },
    )
    info = init.get("serverInfo")
    expect(isinstance(info, dict), "initialize returned no serverInfo")
    for key in ("name", "title", "version"):
        expect(isinstance(info.get(key), str) and bool(info[key]), f"serverInfo has no {key}")
    expect(isinstance(init.get("protocolVersion"), str), "initialize returned no protocolVersion")
    capabilities = init.get("capabilities")
    expect(isinstance(capabilities, dict) and bool(capabilities), "initialize returned no capabilities")

    card = get_json(SERVER_CARD)
    remotes = card.get("remotes")
    expect(isinstance(remotes, list) and len(remotes) == 1, "server card: expected one remote")
    remote = remotes[0]
    expect(remote.get("url") == MCP_URL, f"server card: the remote is not {MCP_URL}")
    expect(remote.get("type") == "streamable-http", "server card: the remote is not streamable-http")
    versions = remote.get("supportedProtocolVersions")
    expect(
        isinstance(versions, list) and bool(versions) and all(isinstance(v, str) for v in versions),
        "server card: no supportedProtocolVersions",
    )
    expect(init["protocolVersion"] in versions, "initialize answered a version the server card does not list")

    lines = [
        "| | |",
        "|---|---|",
        f"| Address | `{MCP_URL}` |",
        "| Transport | Streamable HTTP (`streamable-http` in the server card) |",
        f"| Server | `{cell(info['name'])}` ({cell(info['title'])}), version {cell(info['version'])} |",
        f"| Protocol versions | {', '.join(f'`{cell(v)}`' for v in versions)} |",
        f"| Capabilities | {', '.join(f'`{cell(name)}`' for name in capabilities)} |",
    ]

    if "resources" in capabilities:
        resources = rpc("resources/list").get("resources")
        expect(isinstance(resources, list), "resources/list returned no list")
        listed = []
        for resource in resources:
            expect(isinstance(resource, dict) and isinstance(resource.get("uri"), str), "a resource has no uri")
            title = resource.get("title") or resource.get("name") or resource["uri"]
            listed.append(f"[{cell(str(title))}]({resource['uri']})")
        lines.append(f"| Resources | {', '.join(listed) if listed else 'none'} |")
    return "\n".join(lines)


def block_example() -> str:
    result = rpc("tools/call", EXAMPLE_CALL)
    expect(result.get("isError") is not True, "the example call returned an error")
    content = result.get("content")
    expect(isinstance(content, list) and bool(content), "the example call returned no content")
    text = content[0].get("text") if isinstance(content[0], dict) else None
    expect(isinstance(text, str) and bool(text.strip()), "the example call returned no text")
    summary = text.splitlines()[0].strip()

    structured = result.get("structuredContent")
    expect(isinstance(structured, dict), "the example call returned no structuredContent")
    dataset = structured.get("dataset")
    expect(isinstance(dataset, dict), "the example answer has no dataset")
    source = dataset.get("source")
    expect(isinstance(source, dict), "the example answer has no source")
    for key in ("name", "origin", "url", "license"):
        expect(key in source, f"the example answer has no source.{key}")
    for key in ("period", "retrieved"):
        expect(key in dataset, f"the example answer has no dataset.{key}")
    columns = structured.get("columns")
    expect(isinstance(columns, list), "the example answer has no columns")
    expect(any(isinstance(c, dict) and "unit" in c for c in columns), "no column of the example carries a unit")
    rows = structured.get("rows")
    expect(isinstance(rows, list) and bool(rows), "the example answer has no rows")
    expect(all(isinstance(r, dict) and "territory" in r for r in rows), "a row of the example has no territory")

    request = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": EXAMPLE_CALL}
    return "\n".join(
        [
            "The request:",
            "",
            "```json",
            json.dumps(request, ensure_ascii=False),
            "```",
            "",
            f"The answer starts with one line of text, «{summary}», and then carries this:",
            "",
            "```json",
            compact_texts(json.dumps(drop_spanish(structured), ensure_ascii=False, indent=2)),
            "```",
        ]
    )


def check_prose(text: str, datasets: list[dict], names: dict[str, str], tools: list[dict]) -> None:
    """What README.md says by hand must still exist on the server."""
    prose = re.sub(r"<!-- BEGIN GENERATED: (\w+) -->.*?<!-- END GENERATED: \1 -->", "", text, flags=re.S)
    dataset_ids = {dataset["id"] for dataset in datasets}
    prefixes = tuple(f"{code.lower()}-" for code in names)
    for token in sorted(set(re.findall(r"`([a-z]{2}-[a-z0-9-]+)`", prose))):
        if token.startswith(prefixes):
            expect(token in dataset_ids, f"README.md names the dataset {token}, which the API no longer lists")
    tool_names = {tool["name"] for tool in tools}
    for name in TOOLS_IN_PROSE:
        expect(f"`{name}`" in prose, f"README.md no longer names the tool {name}: update TOOLS_IN_PROSE")
        expect(name in tool_names, f"README.md names the tool {name}, which the server no longer lists")


def replace_block(text: str, name: str, body: str) -> str:
    begin = f"<!-- BEGIN GENERATED: {name} -->"
    end = f"<!-- END GENERATED: {name} -->"
    expect(text.count(begin) == 1 and text.count(end) == 1, f"README.md needs exactly one pair of {name} markers")
    head, rest = text.split(begin)
    expect(end in rest, f"README.md: the {name} markers are in the wrong order")
    _, tail = rest.split(end)
    return f"{head}{begin}\n{body}\n{end}{tail}"


def main(argv: list[str]) -> int:
    check_only = "--check" in argv[1:]
    try:
        tools = read_tools()
        names = read_countries()
        datasets = read_datasets()
        blocks = {
            "example": block_example(),
            "datasets": block_datasets(datasets, names),
            "tools": block_tools(tools),
            "findings": block_findings(),
            "limits": block_limits(tools),
            "server": block_server(),
        }
        current = README.read_text(encoding="utf-8")
        check_prose(current, datasets, names, tools)
        updated = current
        for name, body in blocks.items():
            updated = replace_block(updated, name, body)
    except Unexpected as error:
        print(f"update_readme: {error}. README.md was not touched.", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"update_readme: cannot read README.md: {error}", file=sys.stderr)
        return 1

    if updated == current:
        print("README.md is up to date.")
        return 0
    if check_only:
        print("README.md is out of date. Run python3 scripts/update_readme.py", file=sys.stderr)
        return 1
    temporary = README.with_suffix(".md.tmp")
    temporary.write_text(updated, encoding="utf-8")
    os.replace(temporary, README)
    print("README.md updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
