# Working with the eVoost Data integration

This is the public client integration repository, not the server implementation.
The remote service is free, anonymous and read-only. Never add credentials,
private datasets or write tools to this integration.

- Read [README.md](README.md) for connection instructions and the generated catalogue.
- Read [the research skill](skills/evoost-data/SKILL.md) before proposing a workflow.
- Discover current coverage and schemas at https://data.evoost.ai/api/v1/capabilities
  and https://data.evoost.ai/openapi.json; do not infer capabilities from example names.
- Keep `plugin.json` and `mcp.json` compliant with Agent Plugins 1.1.0.
  The portable transport name is `streamable-http`; individual clients may use `http`.
- Keep public examples bilingual where prose is user-facing. Never assert a client
  or app-directory approval without a recorded test or the publisher's decision.
- Preserve each source, observation period, geographic level, licence and evidence
  edition. Missing observations are not zeros or parent-territory substitutes.
- Run `python3 -m unittest discover -s scripts -p 'test_*.py'` after changing packaging.
- Use Conventional Commits. Do not edit the generated README sections manually;
  `scripts/update_readme.py` refreshes them from public responses.

Operational project decisions and private commercial evidence belong in
[Gravity OS](https://evoost.ai/products/gravity-os), not this integration.
