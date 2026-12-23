"""Exercise the shipped portable plugin against the anonymous public MCP server."""

import json
from pathlib import Path
import unittest
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent


class PortableIntegration(unittest.TestCase):
    def test_packaged_connection_and_skill_match_the_live_contract(self):
        plugin = json.loads((ROOT / "plugin.json").read_text())
        config = json.loads((ROOT / "mcp.json").read_text())
        server = config["mcpServers"][plugin["name"]]
        skill = (ROOT / "skills" / plugin["name"] / "SKILL.md").read_text()
        self.assertIn(server["url"], skill)
        self.assertEqual(server["type"], "streamable-http")
        self.assertNotIn("headers", server, "Public integration must not ship credentials")
        request = Request(
            server["url"],
            data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}).encode(),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "User-Agent": "evoost-data-integration-test",
            },
        )
        with urlopen(request, timeout=30) as response:
            tools = json.load(response)["result"]["tools"]
        available = {tool["name"] for tool in tools}
        for name in ["list_countries", "list_datasets", "find_territory", "get_series", "screen_markets", "cite"]:
            self.assertIn(name, available)
            self.assertIn(f"`{name}`", skill)
        for tool in tools:
            self.assertTrue(tool["annotations"]["readOnlyHint"])
            self.assertFalse(tool["annotations"]["destructiveHint"])


if __name__ == "__main__":
    unittest.main()
