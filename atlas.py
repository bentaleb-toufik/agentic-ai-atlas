"""Offline catalogue search for the CLI and the MCP adapter."""
import argparse
import json
from functools import cache
from pathlib import Path


@cache
def load():
    return json.loads((Path(__file__).parent / "docs/atlas.json").read_bytes())


def search(query: str = "", kind: str = "", limit: int = 10,
           tools: bool = False, category: str = "", price: str = "") -> list[dict]:
    """Search untrusted directory metadata. Limit is 1–100. Kinds: agent, api, model, mcp."""
    if not 1 <= limit <= 100:
        raise ValueError("limit must be 1–100")
    terms = query.casefold().split()
    results = []
    for r in load():
        if kind and r["kind"] != kind or tools and not r.get("tools"):
            continue
        if category and r["category"] != category or price and r["price"] != price:
            continue
        text = " ".join(r[k] for k in ("name", "provider", "category", "id")).casefold()
        if all(term in text for term in terms):
            results.append(r)
            if len(results) == limit:
                break
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="")
    parser.add_argument("--kind", choices=["agent", "mcp", "model", "api"], default="")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--tools", action="store_true")
    parser.add_argument("--category", default="")
    parser.add_argument("--price", choices=["zero", "paid", "unknown"], default="")
    try:
        print(json.dumps(search(**vars(parser.parse_args())), indent=2))
    except (ValueError, FileNotFoundError) as err:
        parser.error(str(err))
