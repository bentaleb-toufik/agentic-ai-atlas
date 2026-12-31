"""Generate the searchable snapshot, rejecting broken imports before writing."""
import csv
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlsplit

from sources import APIS, MCP, MODELS, get, servers

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
MINIMUM = {"agent": 10, "api": 2000, "model": 4000, "mcp": 100}


def safe(link):
    url = urlsplit(link or "")
    return bool(url.scheme == "https" and url.hostname and not url.username
                and not any(c in link for c in " \t\r\n\\"))


def row(kind, key, name, provider, url, category, price="unknown", **extra):
    return dict(id=kind + ":" + key, kind=kind, name=name or key, provider=provider,
                url=url, category=category, price=price, **extra)


def records(cached=False, pages=None):
    for line in (ROOT / "agents.tsv").read_text().splitlines():
        name, provider, link = line.split("\t")
        yield row("agent", name, name, provider, link, "orchestration")
    for item in servers(cached, pages):
        meta = item["_meta"]["io.modelcontextprotocol.registry/official"]
        if meta["status"] != "active" or not meta["isLatest"]:
            continue
        server = item["server"]
        key = server["name"]
        link = MCP + "/" + quote(key, safe="") + "/versions/latest"
        yield row("mcp", key, server.get("title") or key.split("/")[-1],
                  key.split("/")[0], link, "integration", version=server["version"])
    for key, api in get(APIS, "apis", cached).items():
        spec = api["versions"][api["preferred"]]
        info = spec["info"]
        tags = info.get("x-apisguru-categories") or ["other"]
        category = tags[0] if isinstance(tags, list) else tags
        if category == "s":
            category = "security"
        if safe(spec["swaggerUrl"]):
            yield row("api", key, info.get("title"), key.split(":")[0],
                      spec["swaggerUrl"], category, version=api["preferred"])
    for pid, provider in get(MODELS, "models", cached).items():
        for mid, model in provider["models"].items():
            if model.get("status") == "deprecated":
                continue
            cost = model.get("cost") or {}
            inp, out = cost.get("input"), cost.get("output")
            price = "unknown"
            if inp is not None and out is not None:
                price = "paid" if inp or out else "zero"
            link = provider.get("doc")
            if not safe(link):
                link = "https://models.dev/"
            yield row("model", pid + "/" + mid, model.get("name"), provider["name"],
                      link, "inference", price, input=inp, output=out,
                      context=model.get("limit", {}).get("context"),
                      tools=model.get("tool_call") is True)


def validate(rows, previous=None):
    counts = Counter(r["kind"] for r in rows)
    for k, floor in MINIMUM.items():
        if counts[k] < max(floor, (previous or {}).get(k, 0) * .85):
            raise ValueError(f"Insufficient {k} records: {counts[k]}")
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate IDs")
    for r in rows:
        if not (safe(r["url"]) and all(isinstance(r[k], str) and r[k].strip()
                for k in ("name", "category", "provider", "id"))):
            raise ValueError(r["id"])
    return counts


def build(cached=False, pages=None):
    unique = {}
    for r in records(cached, pages):
        unique[r["id"]] = r
    rows = list(unique.values())
    manifest = DOCS / "manifest.json"
    old = json.loads(manifest.read_text())["counts"] if manifest.exists() else {}
    counts = validate(rows, old)
    print(counts, len(rows))
    export(rows)
    manifest.write_text(json.dumps(dict(counts=counts, partialMcp=cached,
                        built=datetime.now(timezone.utc).isoformat()), indent=2))


def export(rows):
    payload = json.dumps(rows, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    (DOCS / "atlas.json").write_text(payload)
    # JSON is a YAML 1.2 subset. Use block sequences for individual records.
    (DOCS / "atlas.yaml").write_text("".join("- " + json.dumps(r) + "\n" for r in rows))
    with (DOCS / "atlas.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        for r in rows:
            writer.writerow({k: "'" + v if isinstance(v, str) and
                             v.lstrip().startswith(("=", "+", "-", "@")) else v
                             for k, v in r.items()})


if __name__ == "__main__":
    build("--cached" in sys.argv, int(sys.argv[-1]) if "--cached" in sys.argv else None)
