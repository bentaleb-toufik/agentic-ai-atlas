"""Retrieve only fixed upstream sources. Never run third-party server packages."""
import json
import os
import subprocess
from pathlib import Path
from urllib.parse import quote

MODELS = "https://models.dev/api.json"
APIS = "https://api.apis.guru/v2/list.json"
MCP = "https://registry.modelcontextprotocol.io/v0.1/servers"


def get(url, name, cached=False):
    path = Path(".cache", name)
    if cached and path.exists():
        return json.loads(path.read_bytes())
    raw = subprocess.check_output(["curl", "-fsSL", "--proto", "=https",
                                   "--max-time", "50", "--retry", "2", url])
    data = json.loads(raw)
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(raw)
    return data


def servers(cached=False, pages=None):
    if pages is None:
        pages = int(os.environ.get("MCP_MAX_PAGES", "5000"))
    if pages <= 0:
        raise ValueError("MCP page limit must be positive")
    cursor = ""
    seen = set()
    for i in range(pages):
        url = MCP + "?version=latest&limit=100"
        if cursor:
            url += "&cursor=" + quote(cursor, safe="")
        page = get(url, f"m{i}", cached)
        if (i + 1) % 100 == 0:
            print(f"MCP registry: fetched {i + 1} pages", flush=True)
        yield from page["servers"]
        cursor = page["metadata"].get("nextCursor")
        if not cursor:
            return
        if cursor in seen:
            raise ValueError("Repeated MCP cursor")
        seen.add(cursor)
    if not cached:
        raise ValueError(f"MCP pagination limit exceeded after {pages} pages; "
                         "check registry progress before raising MCP_MAX_PAGES")
