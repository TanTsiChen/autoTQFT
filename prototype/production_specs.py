"""production_specs: #50 -- emit the PRODUCTION campaign's intake specs from OUR OWN
self-enumerated canon (rings/rings_rank*.json), under scheduler-policy@v1.

PRODUCT NAMING: rings are `R{rank}_{index:03d}` -- the catalogue's own ids, zero external
source tags (the product/annex separation); provenance pins the canon list_sha256 (self-
referential: the enumerator's current complete-run record is the source).  Production admission
must not promote that provenance pin into an exhaustion claim until the independently replayed
L0 certificate exists.

scheduler-policy@v1 (versioned, mechanical): rank ascending, then N-row count ascending
(smallest first -- the observed cost axis), encoded in zero-padded filename sort order;
optional watchdog tiers may protect a launch host, but never change this target set or
support completion.  Every resource residual is rerun with a raised or disabled
watchdog.  Deterministic: same canon -> same specs, same order, same manifest.

Usage: python3 production_specs.py <out_dir> [max_rank=7]
"""
import hashlib
import json
import os
import sys

import db_schema as DBS

_HERE = os.path.dirname(os.path.abspath(__file__))


def emit(out_dir, max_rank=7):
    os.makedirs(out_dir, exist_ok=True)
    rows, order = [], 0
    for rank in range(1, max_rank + 1):
        path = os.path.join(_HERE, "..", "rings", "rings_rank%d.json" % rank)
        doc = json.load(open(path))
        canon_sha = doc["certificate"]["list_sha256"]
        recs = sorted(enumerate(doc["rings"], 1), key=lambda t: (len(t[1]["N"]), t[0]))
        for idx, (canon_pos, rec) in enumerate(recs, 1):
            ring = "R%d_%03d" % (rank, canon_pos)          # id = CANON position (stable), order = policy
            order += 1
            labels = sorted({str(t[0]) for t in rec["N"]} | {str(t[1]) for t in rec["N"]},
                            key=int)
            o = {"schema": DBS.SPEC_V1, "ring": ring, "cat": "",
                 "labels": labels, "unit": "1",
                 "N": [[str(a), str(b), str(c), int(n)] for a, b, c, n in rec["N"]],
                 "F": {}, "R": {}, "unrecognised": [],
                 "multiplicity_free": all(int(t[3]) <= 1 for t in rec["N"])}
            DBS.validate_spec(o)                           # spec@v1 is FROZEN: no source field --
            fn = "%04d_%s.json" % (order, ring)            # provenance rides the manifest+event pins
            blob = json.dumps(o, sort_keys=True)
            json.dump(o, open(os.path.join(out_dir, fn), "w"), sort_keys=True)
            rows.append({"order": order, "ring": ring, "rank": rank, "n_rows": len(rec["N"]),
                         "file": fn, "canon_list_sha256": canon_sha,
                         "spec_sha256": hashlib.sha256(blob.encode()).hexdigest()})
    man = {"schema": "production-campaign@v1", "policy": "scheduler-policy@v1: rank-asc, "
           "size-asc; optional watchdogs are scientifically non-semantic and "
           "resource residuals remain open",
           "n_specs": len(rows), "rings": rows}
    json.dump(man, open(os.path.join(out_dir, "campaign_manifest.json"), "w"),
              indent=1, sort_keys=True)
    print("production specs: %d rings -> %s" % (len(rows), out_dir))


if __name__ == "__main__":
    emit(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 7)
