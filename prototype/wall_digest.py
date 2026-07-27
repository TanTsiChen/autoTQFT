"""wall_digest: mechanical triage of a campaign's unresolved tail (the algorithm-evolution
lane's demand queue; design owner docs/design/agent-system.md).

Reads a campaign run dir's quarantine.jsonl + per-ring debris and attributes every
unresolved ring to its named wall class -- or says UNATTRIBUTED honestly.  Attribution
uses only MECHANICAL signals:

  reason               TIMEOUT_BUDGET | RUNNER_ERROR | MEM_BUDGET | ... (quarantine row)
  stage heartbeat      <ring>/progress.jsonl (ring_runner, SIGKILL-safe append): the last
                       `start` without a matching `done` = the stage that burned the
                       budget -> a wall CLASS attribution
  legacy stage line    runner.log "stage: ... start" narration (older debris; secondary)
  death signature      RUNNER_ERROR + empty runner.log = startup death (memory-wall class)
  rank                 parsed from the ring id (R<rank>_<idx> or FR_<rank>_...)
  named-wall registry  the walls register's NAMED ring ids (FR namespace; ROADMAP section 4)

Attribution is to the COMPUTATION CLASS that burned the budget (a mechanical fact),
never a claim about which named wall entry the ring belongs to; anything without a
signal stays UNATTRIBUTED honestly.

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

# stage -> wall CLASS (the computation family that burned the budget)
STAGE_WALL = {
    "pentagon_solve": "W1_class_pentagon_groebner",
    "r4_completeness": "W7_class_completeness",
    "hexagon_solve": "W4_class_hexagon",
    "hexagon_completeness": "W4_class_hexagon",
    "gate": "gate_class",
    "run": "startup_class",
}
_LEGACY_STAGE = re.compile(r"^stage: (pentagon solve|R4 completeness|hexagon solve|"
                           r"hexagon completeness) start")
_LEGACY_MAP = {"pentagon solve": "pentagon_solve", "R4 completeness": "r4_completeness",
               "hexagon solve": "hexagon_solve", "hexagon completeness": "hexagon_completeness"}
_CLOSURE_TERMINAL = {"OK", "EMPTY", "COUNTEREXAMPLE"}


def _rank(ring):
    m = _RING_RE.match(ring)
    return int(m.group(1)) if m else None


def _burning_stage(ring_dir):
    """(stage, basis) from heartbeats (preferred) or legacy log lines; (None, None) if no signal."""
    hb = os.path.join(ring_dir, "progress.jsonl")
    if os.path.exists(hb):
        open_stages = []
        for line in open(hb):
            line = line.strip()
            if not line:
                continue
            ev = json.loads(line)
            if ev.get("event") == "start":
                open_stages.append(ev.get("stage"))
            elif ev.get("event") == "done" and ev.get("stage") in open_stages:
                open_stages.remove(ev.get("stage"))
        if open_stages:
            return open_stages[-1], "stage heartbeat: budget burned in %r" % open_stages[-1]
        return None, "heartbeats all closed (death outside a tracked stage)"
    rlog = os.path.join(ring_dir, "runner.log")
    if os.path.exists(rlog) and os.path.getsize(rlog) > 0:
        last = None
        for line in open(rlog, errors="replace"):
            m = _LEGACY_STAGE.match(line.strip())
            if m:
                last = _LEGACY_MAP[m.group(1)]
        if last:
            return last, "legacy runner.log stage line (pre-heartbeat debris)"
    return None, None


def current_residual_rows(run_dir):
    """Current non-closure rows, with quarantine retained only as evidence.

    quarantine.jsonl is an append-only attempt history. A successful resume
    must not remain a current TIMEOUT merely because its earlier row is still
    present. Conversely, a current UNRESOLVED status may have no quarantine
    row and must not disappear from closure accounting. The overwritten
    run_summary therefore owns current state; the latest quarantine row for a
    current residual supplies detail. Older runs without a summary fall back
    to one latest row per ring.
    """
    qpath = os.path.join(run_dir, "quarantine.jsonl")
    history = []
    if os.path.exists(qpath):
        history = [json.loads(line) for line in open(qpath) if line.strip()]
    latest = {}
    for row in history:
        latest[row.get("ring", "?")] = row

    summary_path = os.path.join(run_dir, "run_summary.json")
    if not os.path.exists(summary_path):
        return list(latest.values())
    try:
        summary = json.load(open(summary_path))
        rows = summary.get("rows")
    except OSError:
        return list(latest.values())
    except (ValueError, AttributeError) as exc:
        raise ValueError("run_summary is not a valid object: %s" %
                         type(exc).__name__)
    if not isinstance(rows, list):
        raise ValueError("run_summary.rows must be a list")
    if (
        isinstance(summary.get("n_specs"), int) and
        summary["n_specs"] != len(rows)
    ):
        raise ValueError("run_summary row count does not match n_specs")

    residuals = []
    seen = set()
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError("run_summary row %d is not an object" % index)
        status = row.get("status")
        if not isinstance(status, str) or not status:
            raise ValueError(
                "run_summary row %d has no status" % index)
        effective = (
            status[5:-1]
            if status.startswith("SKIP(") and status.endswith(")")
            else status)
        ring = row.get("ring")
        if not isinstance(ring, str) or not ring:
            spec = row.get("spec", "?")
            ring = spec[:-5] if isinstance(spec, str) and spec.endswith(".json") else spec
        if not isinstance(ring, str) or not ring:
            raise ValueError(
                "run_summary row %d has no ring identity" % index)
        if ring in seen:
            raise ValueError("run_summary repeats ring %s" % ring)
        seen.add(ring)
        if effective in _CLOSURE_TERMINAL:
            continue
        evidence = dict(latest.get(ring, {}))
        evidence["ring"] = ring
        evidence["reason"] = effective
        evidence.setdefault(
            "detail",
            "current run summary is nonterminal; no quarantine detail was emitted")
        residuals.append(evidence)
    return residuals


def digest(run_dir):
    rows = current_residual_rows(run_dir)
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
            stage, sbasis = _burning_stage(os.path.join(run_dir, ring))
            if stage is not None:
                wall, basis = STAGE_WALL.get(stage, "stage_" + stage), [sbasis]
        if wall is None:
            wall = "UNATTRIBUTED_NO_FORENSICS"
            basis = ["no heartbeat, no legacy stage line: wall class unknown among "
                     "{W1,W2,W4,W7,...} for this run's debris"]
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
