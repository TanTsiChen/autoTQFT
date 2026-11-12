"""Import a reviewed corpus of original complete category inputs without changes.

This writer checks the complete coordinate contract, not category coherence or
computational capability. Original provenance is retained as supplied metadata;
neither a provenance label nor import success is a mathematical certificate.
Existing different bytes are never overwritten. Compressed inputs stay compressed.
"""
import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path
import tempfile

from autotqft.evidence import category_contract as CONTRACT
from autotqft.evidence.exact_json import loads_source_json


def import_corpus(source, destination):
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("source and destination must be distinct")
    manifest = (source / "sources.json").read_bytes()
    rows = loads_source_json(manifest)
    if not isinstance(rows, list) or not rows:
        raise ValueError("a nonempty source manifest is required")
    pending = {"sources.json": manifest}
    summary = []
    for row in rows:
        name = row["file"]
        if (not isinstance(name, str) or Path(name).name != name or
                not name.endswith((".json", ".json.xz")) or name in pending):
            raise ValueError("fixture names must be distinct plain category filenames")
        raw = (source / name).read_bytes()
        decoded = lzma.decompress(raw) if name.endswith(".xz") else raw
        CONTRACT.validate_complete_spec_v3(loads_source_json(decoded), braided=True)
        pending[name] = raw
        summary.append({"file": name, "stored_sha256": hashlib.sha256(raw).hexdigest(),
                        "category_sha256": hashlib.sha256(decoded).hexdigest()})
    # Check the entire write set before creating or replacing any output.
    for name, raw in pending.items():
        target = destination / name
        if target.exists() and target.read_bytes() != raw:
            raise ValueError("refusing to overwrite different fixture bytes: " + name)
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="category-fixture-import-", dir=destination.parent) as temporary:
        staging = Path(temporary)
        for name, raw in pending.items():
            (staging / name).write_bytes(raw)
        for name in pending:
            os.replace(staging / name, destination / name)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(json.dumps(import_corpus(args.source, args.destination), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
