"""Merge chunked verdicts@v1 files into one (the parallel-classify pattern: K verify_batch
processes over disjoint spec chunks -- object x branch parallelism -- then a mechanical union).
Keys must be disjoint (each spec verified exactly once); any overlap is a hard error, never a
silent overwrite.

Usage: python3 merge_verdicts.py <out.json> <chunk1.json> <chunk2.json> ...
"""
import json
import sys

import db_schema


def main(out, chunks):
    base = None
    results = {}
    for p in chunks:
        doc = db_schema.validate_verdicts(json.load(open(p)))
        if base is None:
            base = {k: v for k, v in doc.items() if k != "results"}
        for k, v in doc["results"].items():
            if k in results:
                raise SystemExit("OVERLAP: %s appears in more than one chunk" % k)
            results[k] = v
    base["results"] = results
    db_schema.validate_verdicts(base)
    json.dump(base, open(out, "w"))
    print("merged %d chunks -> %s (%d results)" % (len(chunks), out, len(results)))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("usage: merge_verdicts.py <out.json> <chunk.json> ...")
    main(sys.argv[1], sys.argv[2:])
