"""Reproduce all three exports offline from the bundled snapshot."""
import gzip
import json
from build import DOCS, ROOT, export, validate

if __name__ == "__main__":
    rows = json.loads(gzip.decompress((ROOT / "snapshot.json.gz").read_bytes()))
    counts = validate(rows)
    if counts != json.loads((DOCS / "manifest.json").read_text())["counts"]:
        raise ValueError("Manifest mismatch")
    export(rows)
