"""wall_digest: mechanical triage of a campaign's unresolved tail (the algorithm-evolution
lane's demand queue; design owner docs/design/agent-system.md).

Reads a campaign run dir's quarantine.jsonl + per-ring debris and attributes every
unresolved ring to its named wall class -- or says UNATTRIBUTED honestly.  Attribution
uses only MECHANICAL signals:

  reason               TIMEOUT_BUDGET | RUNNER_ERROR | MEM_BUDGET | ... (quarantine row)
  death signature      RUNNER_ERROR + empty runner.log = startup death (memory-wall class)
  rank                 parsed from the ring id (R<rank>_<idx> or FR_<rank>_...)
  named-wall registry  the walls register's NAMED ring ids (FR namespace; ROADMAP section 4)

The forensics gap is reported, never papered over: TIMEOUT rings currently leave a
0-byte runner.log (no stage heartbeats), so per-stage budget attribution is impossible
until ring_runner emits progress artifacts -- the digest's standing recommendation.

CLI: python3 wall_digest.py <run_dir> [--json out.json]
"""
import json
import os
import re
import sys

# The walls register's NAMED ring ids (owner: docs/ROADMAP.md section 4; FR namespace).
# W7 gen-3 state: 5 of the 9 broken; the 4 below are the RESIDUE.
NAMED_WALLS = {
    "W1_groebner": ["FR_4_1_0_6", "FR_5_1_0_6", "FR_5_1_0_7", "FR_5_1_0_10", "FR_5_1_2_4"],
    "W7_strata_residue": ["FR_4_1_0_5", "FR_4_1_2_4", "FR_5_1_0_3", "FR_5_1_2_3"],
}

_RING_RE = re.compile(r"^(?:FR_|R)(\d+)")


def _rank(ring):
    m = _RING_RE.match(ring)
    return int(m.group(1)) if m else None


def digest(run_dir):
    qpath = os.path.join(run_dir, "quarantine.jsonl")
    rows = []
    if os.path.exists(qpath):
        rows = [json.loads(l) for l in open(qpath) if l.strip()]
    per_ring, summary = [], {}
    for r in rows:
        ring = r.get("ring", "?")
        reason = r.get("reason", "?")
        rlog = os.path.join(run_dir, ring, "runner.log")
        log_bytes = os.path.getsize(rlog) if os.path.exists(rlog) else None
        startup_death = (reason == "RUNNER_ERROR" and log_bytes == 0)
        wall = None
        basis = []
        for wname, rings in NAMED_WALLS.items():
            if ring in rings:
                wall, basis = wname, ["named-wall registry"]
                break
        if wall is None and startup_death:
            wall, basis = "memory_wall", ["RUNNER_ERROR + empty runner.log (startup death)"]
        if wall is None and reason == "MEM_BUDGET":
            wall, basis = "memory_wall", ["MEM_BUDGET quarantine (rule 9a watchdog)"]
        if wall is None:
            wall = "UNATTRIBUTED_NO_FORENSICS"
            basis = ["TIMEOUT with 0-byte runner.log: no stage heartbeat to attribute; "
                     "wall class unknown among {W1,W2,W4,W7,...} until forensics land"]
        per_ring.append({"ring": ring, "rank": _rank(ring), "reason": reason,
                         "runner_log_bytes": log_bytes, "wall": wall,
                         "attribution_basis": basis})
        summary[wall] = summary.get(wall, 0) + 1
    by_rank = {}
    for p in per_ring:
        k = str(p["rank"])
        by_rank[k] = by_rank.get(k, 0) + 1
    return {
        "schema": "wall-digest@v1",
        "run_dir_basename": os.path.basename(os.path.normpath(run_dir)),
        "unresolved": len(per_ring),
        "summary_by_wall": dict(sorted(summary.items(), key=lambda kv: -kv[1])),
        "summary_by_rank": dict(sorted(by_rank.items())),
        "per_ring": sorted(per_ring, key=lambda p: (p["wall"], p["rank"] or 0, p["ring"])),
        "forensics_gap": {
            "present": any(p["wall"] == "UNATTRIBUTED_NO_FORENSICS" for p in per_ring),
            "recommendation": "ring_runner should emit stage-progress heartbeats/partial "
                              "artifacts so TIMEOUT debris supports per-stage budget "
                              "attribution (engineering-debt family: timing telemetry)",
        },
    }


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    out = None
    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
    doc = digest(argv[1])
    s = json.dumps(doc, indent=1, sort_keys=True)
    if out:
        open(out, "w").write(s + "\n")
        print("wrote %s (unresolved=%d)" % (out, doc["unresolved"]))
    else:
        print(s)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
