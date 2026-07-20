"""TRANSCRIPTION AUDIT + mechanical fixture regeneration (the no-LLM-in-the-data-path remediation).

Several committed fixtures were HAND-TRANSCRIBED by the assistant from run logs -- banned by the
full-mechanization ruling. This committed parser regenerates their result tables MECHANICALLY from
the archived run logs and DIFFS against the committed fixtures: any discrepancy is a caught
transcription error. Transitional: future driver runs emit native JSONL (RESULTS_JSONL), and logs
stop being data carriers.

Usage: python3 fixtures_from_logs.py <run-logs-dir>
"""
import json
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(_HERE, "fixtures")


def parse_validate(path):
    rows = {}
    for line in open(path):
        m = re.match(r"^(FR_[0-9_]+)\s+solved=(\d+) certified=(\d+) corpus_F_classes=(\d+)\s+([\d.]+)s", line)
        if m:
            rows[m.group(1)] = {"solved": int(m.group(2)), "certified": int(m.group(3)),
                                "corpus_F_classes": int(m.group(4)), "seconds": float(m.group(5))}
        m = re.match(r"^(FR_[0-9_]+)\s+UNRESOLVED", line)
        if m:
            rows[m.group(1)] = {"outcome": "UNRESOLVED"}
        m = re.match(r"^(?:RING )?(?:solved_)?(FR_[0-9_]+?)(?:\.json)? TIMEOUT_OR_ERROR", line)
        if m:
            rows[m.group(1)] = {"outcome": "TIMEOUT"}
    return rows


def parse_rebaseline(path):
    rows = {}
    for line in open(path):
        m = re.match(r"^(FR_[0-9_]+)\s+n=(\d+) classes=(\d+) sizes=\[([^\]]*)\] \|Aut\|=(\d+) orbits=([0-9?]+)", line)
        if m:
            rows[m.group(1)] = {"n": int(m.group(2)), "classes": int(m.group(3)),
                                "sizes": sorted((int(x) for x in m.group(4).split(",") if x.strip()), reverse=True),
                                "aut": int(m.group(5)),
                                "orbits": None if m.group(6) == "?" else int(m.group(6))}
    return rows


def parse_hex(path):
    per = {}
    cur = None
    for line in open(path):
        m = re.match(r"^(\S+)\s+braidings=(\d+)", line)
        if m:
            cur = m.group(1); per[cur] = {"braidings": int(m.group(2)), "types": {}}
            continue
        m = re.match(r"\s+R\d+ -> (\w+)", line)
        if m and cur:
            per[cur]["types"][m.group(1)] = per[cur]["types"].get(m.group(1), 0) + 1
    return per


def main(logdir):
    bad = 0

    # 1) r45 + r13 validation tables vs the committed fixtures
    logs = {}
    for f in ("solver_validate_r13c.log", "solver_validate_r45.log"):
        p = os.path.join(logdir, f)
        if os.path.exists(p):
            logs.update(parse_validate(p))
    for f in sorted(os.listdir(logdir)):
        if f.startswith("r45_"):
            logs.update(parse_validate(os.path.join(logdir, f)))
    for fx in ("solver_validation_r13.json", "solver_validation_r45.json"):
        doc = json.load(open(os.path.join(FIX, fx)))
        for r in doc["results"]:
            ring = r["ring"]
            got = logs.get(ring)
            if got is None:
                print("  [%s] %s: NO mechanical record found" % (fx, ring)); bad += 1; continue
            for k in ("solved", "certified", "corpus_F_classes"):
                if k in r and got.get(k) != r[k]:
                    print("  [%s] %s.%s: fixture=%s mechanical=%s  <-- TRANSCRIPTION ERROR"
                          % (fx, ring, k, r[k], got.get(k))); bad += 1

    # 2) class/orbit rebaseline (incl. the HAND-TYPED corpus dict) vs the mechanical log
    reb = parse_rebaseline(os.path.join(logdir, "rebaseline.log"))
    doc = json.load(open(os.path.join(FIX, "class_orbit_rebaseline.json")))
    for r in doc["results"]:
        got = reb.get(r["ring"])
        if got is None:
            print("  [rebaseline] %s: NO mechanical record" % r["ring"]); bad += 1; continue
        checks = [("n_candidates", "n"), ("gauge_classes", "classes"), ("aut_order", "aut"), ("orbits", "orbits")]
        for fk, gk in checks:
            if r.get(fk) != got[gk]:
                print("  [rebaseline] %s.%s: fixture=%s mechanical=%s  <-- TRANSCRIPTION ERROR"
                      % (r["ring"], fk, r.get(fk), got[gk])); bad += 1
        if r.get("class_sizes") != got["sizes"]:
            print("  [rebaseline] %s.class_sizes mismatch" % r["ring"]); bad += 1
        # the hand-typed corpus dict cross-checks against the validation logs
        if "corpus_F_classes" in r:
            mech = logs.get(r["ring"], {}).get("corpus_F_classes")
            if mech is not None and mech != r["corpus_F_classes"]:
                print("  [rebaseline] %s.corpus_F_classes: fixture=%s mechanical=%s  <-- HAND-TYPED ERROR"
                      % (r["ring"], r["corpus_F_classes"], mech)); bad += 1

    # 3) stage-B rank-8/9 table vs the sample-sweep log
    hexp = parse_hex(os.path.join(logdir, "hex_sweep.log"))
    doc = json.load(open(os.path.join(FIX, "hexagon_stage_b_first_close.json")))
    for row in doc["rank89_results"]:
        ring = row["ring"]
        tot = {}
        n = 0
        for k, v in hexp.items():
            if k.startswith("solved_%s_" % ring):
                n += v["braidings"]
                for t, c in v["types"].items():
                    tot[t] = tot.get(t, 0) + c
        if n != row["braidings"]:
            print("  [stage-B] %s.braidings: fixture=%d mechanical=%d  <-- TRANSCRIPTION ERROR"
                  % (ring, row["braidings"], n)); bad += 1
        for t, c in row["types"].items():
            if tot.get(t, 0) != c:
                print("  [stage-B] %s.types.%s: fixture=%d mechanical=%d  <-- TRANSCRIPTION ERROR"
                      % (ring, t, c, tot.get(t, 0))); bad += 1

    print("TRANSCRIPTION AUDIT: %s" % ("CLEAN -- every hand-transcribed number matches the mechanical record"
                                       if bad == 0 else "%d DISCREPANCIES (listed above)" % bad))
    return bad


def emit_hex_full(log_path, out_path):
    """Mechanically render the FULL hexagon sweep's archived log into a committed fixture (the sweep
    predates the RESULTS_JSONL retrofit, so its log is the native record; this parser is the bridge)."""
    per = parse_hex(log_path)
    total = sum(v["braidings"] for v in per.values())
    types = {}
    for v in per.values():
        for t, n in v["types"].items():
            types[t] = types.get(t, 0) + n
    doc = {"schema": "hex-full-sweep@v1", "n_f_specs": len(per), "total_braidings": total,
           "type_totals": types, "per_spec": per}
    json.dump(doc, open(out_path, "w"), indent=1, sort_keys=True)
    print("wrote %s: %d F-specs, %d braidings, %s" % (out_path, len(per), total, types))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--emit-hex-full":
        emit_hex_full(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else
                      os.path.join(FIX, "hex_full_sweep.json"))
        raise SystemExit(0)
    raise SystemExit(1 if main(sys.argv[1] if len(sys.argv) > 1 else
                               os.path.expanduser("~/autoTQFT-data/run-logs")) else 0)
