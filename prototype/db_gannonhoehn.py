"""Gannon-Hoehn-Yamauchi MTC/VOA database: deterministic parser + mechanical self-check + the
third-oracle fingerprint cross-check (task #37; ADR 0010 answer-key program).

The GH database is a LOCAL third-party mirror (env `GANNONHOEHN_DIR`, never vendored/committed --
no redistribution right; the mirror's per-file hashes go into the committed source manifest).  Each
object `X` ships `X.std` (machine-readable: %-tagged fields), `X.html` (summary), `X.m` (Magma).
The `.std` carries a modular-data signature used for candidate matching: rank, the
conformal-weight multiset h_a (RATIONAL, mod 1 -> twists), quantum dims, central charge c (mod 8),
conjugate id, and -- crucially -- a machine-readable `%source` line, so the Kac COMMON-MODE tag
(GH's `km*` entries are generated from Schellekens' Kac; NOT an independent edge vs our Kac
recomputation) is applied mechanically, never guessed.

Signature equality does not prove categorical equivalence or source-object
identity. Source-file enumeration and signature projection are recorded
separately; an unparseable file remains an explicit unresolved source row.

Self-checks are GH-INTERNAL consistency only (rank/lengths, vacuum, conjugate pairing h -> -h mod 1
and c -> -c mod 8).  The cross-check matches GH entries against OUR classifier's derived twist
fingerprints (fixtures/db_roundtrip_julia_report.json) -- the same twist-multiset machinery as the
Stage-A closed loop.  GH stays a regression ORACLE, never a dependency; a mismatch is a FINDING.

Usage: python3 db_gannonhoehn.py [selfcheck|cross|both]     (env: GANNONHOEHN_DIR)
"""
import glob
import json
import os
import sys
from fractions import Fraction

import classification_semantics as CS

_HERE = os.path.dirname(os.path.abspath(__file__))


def corpus_dir():
    return os.environ.get("GANNONHOEHN_DIR")


def _parse_std(path):
    """A .std file as {tag: [lines]} / {tag: {subtag: [lines]}} (tags = %..., subtags = %%...)."""
    rec, tag, sub = {}, None, None
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("%%"):
            sub = line[2:].strip()
            if not isinstance(rec.get(tag), dict):
                rec[tag] = {}
            rec[tag].setdefault(sub, [])
        elif line.startswith("%"):
            tag, sub = line[1:].strip(), None
            rec.setdefault(tag, [])
        elif tag is not None:
            (rec[tag][sub] if sub is not None else rec[tag]).append(line)
    return rec


def _fractions(lines):
    toks = [t.strip() for t in ",".join(lines).split(",") if t.strip()]
    return [Fraction(t) for t in toks]


def _floats(lines):
    toks = [t.strip() for t in ",".join(lines).split(",") if t.strip()]
    return [float(t) for t in toks]


def record(path):
    """One GH object as a structured record; None (with reason) if it lacks the simple-object data."""
    r = _parse_std(path)
    simple = r.get("simple")
    if not isinstance(simple, dict) or "weights" not in simple:
        return None, "no %simple/%%weights block"
    try:
        rid = r.get("id", ["?"])[0]
        weights = _fractions(simple["weights"])
        num = int(simple.get("number", [str(len(weights))])[0])
        cc = Fraction(r.get("central_charge", ["0"])[0])
    except Exception as exc:                               # noqa: BLE001  (malformed -> skip, listed)
        return None, "parse: %s" % exc
    try:                                                   # qdims may be SYMBOLIC (Sqrt[2], 2*Cos[Pi/7]);
        qdims = _floats(simple.get("qdims", []))           # the fingerprint match doesn't need them --
    except Exception:                                      # noqa: BLE001  keep the record, qdims raw
        qdims = []
    src = " ".join(r.get("source", []))
    modular = r.get("modular")                             # S-LEVEL data (raw Mathematica strings; the
    s_raw = modular.get("S") if isinstance(modular, dict) else None    # gh_s_level lane evaluates them)
    return {
        "id": rid, "file": os.path.basename(path), "rank": num,
        "weights": weights, "qdims": qdims, "c": cc,
        "conjugate": r.get("conjugate", [""])[0].split()[0] if r.get("conjugate") else "",
        "properties": r.get("properties", []),
        "kac_common_mode": ("Kac" in src) or ("Schelleken" in src) or rid.startswith("km"),
        "source": src,
        # raw S-level payload (only 7/476 records carry %modular/%%S; 401 carry qdims, 472 discriminant)
        "s_raw": s_raw,                                    # list of row lines (order = %%weights order)
        "qdims_raw": simple.get("qdims", []),
        "discriminant_raw": r.get("discriminant", []),
        "simple_note": simple.get("note", []),             # GH's own caveats (e.g. 3fieldsx: "order may
    }, None                                                # be wrong, missprint in RSW")


def load_all(root):
    recs, skipped = {}, []
    for path in sorted(glob.glob(os.path.join(root, "*.std"))):
        rec, why = record(path)
        if rec is None:
            skipped.append((os.path.basename(path), why))
        else:
            recs[rec["id"]] = rec
    return recs, skipped


def _h_fp(weights):
    """Twist fingerprint: sorted multiset of h mod 1 (rounded 5dp) -- the shared matcher convention."""
    return tuple(sorted(round(float(h % 1), 5) for h in weights))


def selfcheck(recs):
    """GH-internal mechanical consistency; every failure is listed, never silently dropped."""
    bad = []
    n_conj = 0
    for rid, r in recs.items():
        if not (r["rank"] == len(r["weights"]) and (not r["qdims"] or r["rank"] == len(r["qdims"]))):
            bad.append((rid, "rank=%d != #weights=%d / #qdims=%d"
                        % (r["rank"], len(r["weights"]), len(r["qdims"]))))
        if all(h % 1 != 0 for h in r["weights"]):
            bad.append((rid, "no vacuum (no weight = 0 mod 1)"))
        cj = r["conjugate"]
        if cj and cj in recs:
            n_conj += 1
            q = recs[cj]
            if _h_fp([-h for h in r["weights"]]) != _h_fp(q["weights"]):
                bad.append((rid, "conjugate %s weights != -h mod 1" % cj))
            if (r["c"] + q["c"]) % 8 != 0:
                bad.append((rid, "conjugate %s c != -c mod 8 (%s + %s)" % (cj, r["c"], q["c"])))
    return bad, n_conj


def crosscheck(recs, report_path=None):
    """Match OUR classifier's derived twist fingerprints against GH's (rank, h-multiset)."""
    report_path = report_path or os.path.join(_HERE, "fixtures", "db_roundtrip_julia_report.json")
    ours = json.load(open(report_path))["results"]
    gh_by_key = {}
    for rid, r in recs.items():
        gh_by_key.setdefault((r["rank"], _h_fp(r["weights"])), []).append(rid)
    rows = []
    for f, res in sorted(ours.items()):
        rt = res.get("roundtrip")
        if not rt or "our_twist_fp" not in rt:
            continue
        fp = tuple(round(float(x), 5) for x in rt["our_twist_fp"])
        hits = gh_by_key.get((len(fp), fp), [])
        rows.append({"ours": "%s/%s" % (res["ring"], res["cat"]), "classifier": res["classifier"],
                     "fp": list(fp), "gh_matches": sorted(hits),
                     "gh_kac_common_mode": [recs[h]["kac_common_mode"] for h in sorted(hits)]})
    return rows




def load_our_modular_fps(kb_dir):
    """Our verified modular fingerprints from the committed KB: (rank, h-multiset) -> [(id, type)]."""
    fps = {}
    for path in glob.glob(os.path.join(kb_dir, "objects", "*.json")):
        e = json.load(open(path))
        tw = (e.get("derived") or {}).get("twist_h")
        ty = CS.effective_kb_type(e)
        if tw and CS.is_current_modular(ty):
            obj = e["payload"]["object"] if e.get("schema") == "kb-entry@v2" else e["object"]
            key = (obj["rank"], tuple(sorted(round(float(x) % 1, 5) for x in tw)))
            fps.setdefault(key, []).append((e["id"], ty))
    return fps


def grade_all(recs, kb_dir, full_lo=1, full_hi=5, skipped=()):
    """One-by-one signature grading of every GH source file: each parsed entry
    gets its own verdict -- nothing sampled, nothing skipped.  Grades:
      SELFCHECK_FAIL         internal inconsistency (listed issues)
      REPRODUCED_BY_OURS     (rank, h-multiset) matches a verified modular entry in our KB
      IN_REACH_UNMATCHED     rank within our full-coverage window but no match -> a FINDING bucket
                             (candidate explanations: multiplicity>1 ring / conjugate convention /
                             coverage hole -- to investigate, never silently absorbed)
      BEYOND_CURRENT_REACH   rank beyond current coverage -- honest, upgradeable as coverage grows
    Deterministic; re-run as coverage grows (the KB pin dates the snapshot)."""
    ours = load_our_modular_fps(kb_dir)
    rows = []
    for rid in sorted(recs):
        r = recs[rid]
        issues = []
        if not (r["rank"] == len(r["weights"]) and (not r["qdims"] or r["rank"] == len(r["qdims"]))):
            issues.append("rank != #weights/#qdims")
        if all(h % 1 != 0 for h in r["weights"]):
            issues.append("no vacuum weight")
        hit = ours.get((r["rank"], _h_fp(r["weights"])), [])
        if issues:
            grade = "SELFCHECK_FAIL"
        elif hit:
            grade = "REPRODUCED_BY_OURS"
        elif full_lo <= r["rank"] <= full_hi:
            grade = "IN_REACH_UNMATCHED"
        else:
            grade = "BEYOND_CURRENT_REACH"
        rows.append({"id": rid, "rank": r["rank"], "grade": grade, "issues": issues,
                     "matched_ours": sorted(i for i, _ in hit),
                     "kac_common_mode": r["kac_common_mode"]})
    for filename, why in skipped:
        rows.append({
            "id": "SOURCE_FILE:%s" % filename,
            "rank": None,
            "grade": "SOURCE_UNPARSEABLE",
            "issues": [why],
            "matched_ours": [],
            "kac_common_mode": False,
            "source_file": filename,
        })
    return rows



if __name__ == "__main__":
    root = corpus_dir()
    if not root:
        print("GANNONHOEHN_DIR not set (local third-party mirror).")
        raise SystemExit(2)
    mode = sys.argv[1] if len(sys.argv) > 1 else "both"
    recs, skipped = load_all(root)
    source_fail = not recs or bool(skipped)
    n_km = sum(1 for r in recs.values() if r["kac_common_mode"])
    print("GH corpus: %d parsed records (%d Kac-common-mode, %d independent), %d skipped"
          % (len(recs), n_km, len(recs) - n_km, len(skipped)))
    for f, why in skipped[:6]:
        print("   skipped %-24s %s" % (f, why))
    if mode in ("selfcheck", "both"):
        bad, n_conj = selfcheck(recs)
        source_fail = source_fail or bool(bad)
        print("self-check: %d conjugate pairs checked; %d FAILURES" % (n_conj, len(bad)))
        for rid, why in bad[:10]:
            print("   FAIL %-20s %s" % (rid, why))
    if mode == "grade":
        kb = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
        rows = grade_all(recs, kb, skipped=skipped)
        from collections import Counter
        agg = Counter(r["grade"] for r in rows)
        source_fail = source_fail or any(
            r["grade"] in ("SELFCHECK_FAIL", "SOURCE_UNPARSEABLE")
            for r in rows)
        print("one-by-one grades over %d entries: %s" % (len(rows), dict(agg)))
        for r in rows:
            if r["grade"] == "SELFCHECK_FAIL":
                print("   FAIL %-20s %s" % (r["id"], r["issues"]))
        by_rank = Counter(
            (r["rank"], r["grade"]) for r in rows
            if r["rank"] is not None)
        for rk in sorted({r["rank"] for r in rows
                          if r["rank"] is not None}):
            parts = ", ".join("%s=%d" % (g, by_rank[(rk, g)]) for g in
                              ("REPRODUCED_BY_OURS", "IN_REACH_UNMATCHED", "BEYOND_CURRENT_REACH", "SELFCHECK_FAIL")
                              if by_rank.get((rk, g)))
            print("   rank %-3d %s" % (rk, parts))
        import sys as _s
        if len(_s.argv) > 2:
            json.dump({
                "schema": "GHOneByOne@v1",
                "n_source_files": len(recs) + len(skipped),
                "n_parsed_records": len(recs),
                "n_skipped_source_files": len(skipped),
                "source_projection_complete": not skipped,
                "rows": rows,
            }, open(_s.argv[2], "w"), indent=1)
            print("wrote", _s.argv[2])
    if mode in ("cross", "both"):
        rows = crosscheck(recs)
        matched = [r for r in rows if r["gh_matches"]]
        indep = [r for r in matched if not all(r["gh_kac_common_mode"])]
        print("cross-check vs OUR derived twists: %d of our modular cats carry a fingerprint; "
              "%d matched in GH (%d via a Kac-INDEPENDENT GH entry)"
              % (len(rows), len(matched), len(indep)))
        for r in matched[:12]:
            print("   %-28s %-16s -> GH %s%s"
                  % (r["ours"], r["classifier"], ",".join(r["gh_matches"]),
                     "" if not all(r["gh_kac_common_mode"]) else "  [all km/Kac-common-mode]"))
    raise SystemExit(1 if source_fail else 0)
