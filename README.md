# ◈ Agentic AI Atlas

[Explore in English](https://bentaleb-toufik.github.io/agentic-ai-atlas/en/) · [Français](https://bentaleb-toufik.github.io/agentic-ai-atlas/fr/) · [العربية](https://bentaleb-toufik.github.io/agentic-ai-atlas/ar/) · [Build status](https://github.com/bentaleb-toufik/agentic-ai-atlas/actions)

Find a model with tool calling, inspect an API contract or look up an MCP server without running its code. The browser, CLI and local MCP server use the same schema. Search runs locally.

| Bundled snapshot | Records | Identity |
|---|---:|---|
| Agent frameworks | 12 | Project name |
| Model offerings | 10,261 | Provider and model ID |
| OpenAPI specifications | 2,521 | Directory key, preferred version |
| MCP servers | 4,924 | Registry name, active latest version |
| **Total** | **17,718** | **37 primary categories** |

The initial MCP sample covers the first 50 pages in registry order. It is alphabetically biased. Different providers can offer the same underlying model. API specifications include general-purpose services useful to agents. These figures count directory listings, not unique AI APIs or independently tested services.

## Try it locally

Python 3.12 and a modern browser are sufficient for offline use. Run from the repository root.

```sh
python unpack.py
python -m unittest
python atlas.py "openai" --kind model --tools --limit 3
python atlas.py --kind api --category location
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open [localhost](http://127.0.0.1:8000/en/). The language switcher preserves search and filter parameters. Avoid entering secrets in URLs. Names and IDs retain their upstream spelling.

## Connect an MCP client

Install the optional SDK in a virtual environment using `python -m pip install -r requirements.txt`. Use absolute paths in your client's configuration.

```json
{"mcpServers":{"atlas":{"command":"/absolute/path/.venv/bin/python","args":["/absolute/path/agentic-ai-atlas/server.py"]}}}
```

The read-only `search` tool accepts query, kind, category, price, tools and limit (1–100). It reads local data only. Treat all third-party metadata as untrusted. Review authorship, permissions and costs before installing any package.

## Use the data

[JSON](https://bentaleb-toufik.github.io/agentic-ai-atlas/atlas.json) · [CSV](https://bentaleb-toufik.github.io/agentic-ai-atlas/atlas.csv) · [YAML](https://bentaleb-toufik.github.io/agentic-ai-atlas/atlas.yaml) · [Manifest](https://bentaleb-toufik.github.io/agentic-ai-atlas/manifest.json)

```sh
curl -fsS http://127.0.0.1:8000/atlas.json -o /tmp/atlas.json
```

```python
from atlas import search
print(search("langgraph", kind="agent", limit=1))
```

```js
// In the local site console
const rows = await (await fetch("../atlas.json")).json()
console.table(rows.filter(r => r.tools && r.context >= 128000).slice(0, 5))
```

Model input and output are listed USD per million tokens. A zero rate does not guarantee free access. Unknown values remain unknown. Context is in tokens. CSV escapes leading spreadsheet formula characters. Use JSON for lossless IDs.

## Sources and maintenance

- [Models.dev](https://github.com/anomalyco/models.dev) provides provider metadata, rates and capabilities under [MIT](docs/models-dev-LICENSE.txt). Deprecated entries are excluded.
- [APIs.guru](https://github.com/APIs-guru/openapi-directory) provides CC0 directory metadata. Linked specifications retain their respective terms.
- [Official MCP Registry](https://registry.modelcontextprotocol.io/) supplies public identifiers, titles and versions. Listings link to registry metadata. No server code is bundled.
- [Agent projects](agents.tsv) are hand selected. [Agentic AI APIs](https://github.com/cporter202/agentic-ai-apis) inspired the scope. Its catalogue was not imported.

Run `python build.py` with curl installed to refresh the local exports from the network. The scheduled build runs at 04:17 UTC. It checks feed access and structure, ignores duplicate IDs after merging, validates HTTPS links syntactically and rejects drops over 15% against the bundled baseline. It stops on pagination failure or safety limits. It does not probe every listed endpoint. Failed builds leave the previous Pages deployment intact. A push to main redeploys the bundled snapshot. Scheduled and manual runs refresh Pages without rewriting Git history.

Edit translations in site.py and run `python site.py`. Include a source URL and test changes with `python -m unittest` and `node --check docs/app.js`. Original code is [MIT licensed](LICENSE).
