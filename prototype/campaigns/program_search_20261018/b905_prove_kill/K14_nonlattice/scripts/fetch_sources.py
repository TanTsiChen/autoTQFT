"""Bounded, reproducible retrieval of public research sources."""

import argparse
import hashlib
import json
from pathlib import Path
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument("url")
parser.add_argument("name")
args = parser.parse_args()
folder = Path(__file__).resolve().parents[1] / "results" / "sources"
folder.mkdir(parents=True, exist_ok=True)
request = urllib.request.Request(args.url, headers={"User-Agent": "K14-VOA-research/1.0"})
with urllib.request.urlopen(request, timeout=45) as response:
    data = response.read(24 * 1024**2 + 1)
    if len(data) > 24 * 1024**2:
        raise ValueError("source exceeds the 24 MiB download ceiling")
    metadata = {"requested_url": args.url, "resolved_url": response.url,
                "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
path = folder / args.name
path.write_bytes(data)
path.with_suffix(path.suffix + ".json").write_text(json.dumps(metadata, indent=2) + "\n")
print(json.dumps(metadata))
