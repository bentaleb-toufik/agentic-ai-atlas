"""Retrieve only fixed upstream sources. Never run third-party server packages."""
import json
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


def servers(cached=False, pages=500):
    cursor = ""
    seen = set()
    for i in range(pages):
        url = MCP + "?version=latest&limit=100"
        if cursor:
            url += "&cursor=" + quote(cursor, safe="")
        page = get(url, f"m{i}", cached)
        yield from page["servers"]
        cursor = page["metadata"].get("nextCursor")
        if not cursor:
            return
        if cursor in seen:
            raise ValueError("Repeated MCP cursor")
        seen.add(cursor)
    if not cached:
        raise ValueError("MCP pagination limit exceeded")
