# Examples

One ready file per client that keeps its servers in a file. Each one holds only this server: if you already have a file in that place, copy the `evoost-data` entry into it instead of replacing the file.

The address is the same everywhere: `https://data.evoost.ai/mcp`, Streamable HTTP, nothing to sign in to.

| Client | File here | Where it goes |
|---|---|---|
| Claude Code | [`claude-code/.mcp.json`](claude-code/.mcp.json) | `.mcp.json` at the root of a project, to share it with the team. For yourself only, run `claude mcp add --transport http evoost-data https://data.evoost.ai/mcp` instead. |
| Cursor | [`cursor/mcp.json`](cursor/mcp.json) | `~/.cursor/mcp.json` for every project, or `.cursor/mcp.json` inside one. |
| VS Code (GitHub Copilot) | [`vscode/mcp-config.json`](vscode/mcp-config.json) | `~/.copilot/mcp-config.json` for every workspace (`$COPILOT_HOME/mcp-config.json` if that variable is set), or `.mcp.json` at the root of a workspace. |
| Gemini CLI | [`gemini-cli/settings.json`](gemini-cli/settings.json) | `~/.gemini/settings.json` for every project, or `.gemini/settings.json` inside one. |
| Codex | [`codex/config.toml`](codex/config.toml) | `~/.codex/config.toml`. The Codex extension for editors and the ChatGPT desktop app read the same file. |
| Windsurf (Devin Desktop) | [`windsurf/mcp_config.json`](windsurf/mcp_config.json) | `~/.config/devin/mcp_config.json` for every project, or `.devin/mcp_config.json` inside one. |
| Any other client | [`other/mcp.json`](other/mcp.json) | Wherever the client keeps its `mcpServers`. It is the configuration the portal publishes on its [developers page](https://data.evoost.ai/en/developers). |

Claude (web and desktop) and ChatGPT on the web have no file: the address is pasted into their settings. The steps are in the [main README](../README.md#how-to-connect).

Two notes on the files:

- The VS Code file names the server `evoostData`, because VS Code's documentation asks for camelCase names without special characters. `"tools": ["*"]` makes every tool of the server available.
- The Gemini CLI file uses `httpUrl`, the field its documentation gives for a Streamable HTTP address. Its own `gemini mcp add --transport http` command writes `"url"` with `"type": "http"` instead. Gemini CLI 0.72.0 connected with both.

## try.sh

[`try.sh`](try.sh) calls the server with `curl`, with no assistant in between: it lists the tools, finds a territory, reads its figures, queries a dataset, compares two territories and asks for a citation.

```sh
sh examples/try.sh
```

It needs `curl`. With `jq` installed the answers are printed indented.
