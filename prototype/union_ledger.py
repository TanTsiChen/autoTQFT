"""The 3-source UNION LEDGER (task #42): AnyonWiki x Gannon-Hoehn x Kac, one row per object-level
modular structure, EVERY row carrying its own verdict -- the operational form of the verifier test
bar ("所有DB的并集…one by one check").

Three entry TYPES cover the sources' granularities (the bar covers all three):
  RING             AnyonWiki's 353 fusion rings      -> 353/353 based-ring PROVED (db_crosscheck)
  CATEGORIFICATION AnyonWiki's NumericCategories     -> per-entry classifier verdict + closed loop
                                                       (fixtures/db_roundtrip_julia_report.json;
                                                        ranks 6-7 chain extends this)
  MODULAR          the R3-joined union of object-level modular structures across AW twistfactors
                   x GH .std x our Kac recomputation -> the rows built HERE

The MODULAR join key is EXACT: (rank, sorted multiset of h mod 1 as RATIONALS) -- all three sources
ship rational h, so the join has zero rounding.  Intersections get a mechanical c-agreement check
(mod 8) where both sides carry c.  Each row's `ours` verdict matches the committed KB's modular
fingerprints (rounded convention only at THIS boundary): REPRODUCED_BY_OURS / IN_REACH_UNMATCHED
(finding bucket; mechanical known-wall annotation) / BEYOND_CURRENT_REACH (honest, upgradeable).
Deterministic -- re-run as coverage grows.

Usage: python3 union_ledger.py [out.json]    (env: ANYONWIKI_DIR, GANNONHOEHN_DIR, KB_DIR optional)
"""
import glob
import json
import os
import sys
from collections import Counter
from fractions import Fraction

import db_anyonwiki as AW
import db_gannonhoehn as GH

_HERE = os.path.dirname(os.path.abspath(__file__))


def _key(rank, hs):
    return (rank, tuple(sorted(Fraction(h) % 1 for h in hs)))


def collect():
    """All object-level modular structures from the three sources, keyed exactly."""
    rows = {}

    def add(key, source, entry):
        rows.setdefault(key, {"anyonwiki": [], "gh": [], "kac": []})[source].append(entry)

    # AnyonWiki: every twistfactor row of every ring
    root = AW.corpus_dir()
    frdir = os.path.join(root, "data", "FusionRings")
    n_aw = 0
    for ring in sorted(os.listdir(frdir)):
        if not ring.startswith("FR_"):
            continue
        try:
            rec = AW.parse_ring(os.path.join(frdir, ring))
        except Exception:                                   # noqa: BLE001 (unparseable ring: not a structure carrier)
            continue
        for t, blk in enumerate(rec["twist_blocks"], 1):
            for j, hs in enumerate(blk, 1):
                add(_key(len(hs), hs), "anyonwiki", {"id": "AW:%s/s%dr%d" % (ring, t, j)})
                n_aw += 1

    # Gannon-Hoehn: every parsed record
    recs, _ = GH.load_all(GH.corpus_dir())
    for rid in sorted(recs):
        r = recs[rid]
        add(_key(r["rank"], r["weights"]), "gh",
            {"id": "GH:%s" % rid, "c": str(r["c"]), "kac_common_mode": r["kac_common_mode"]})

    # Kac: our own recomputation (fixtures/kac_reference.json)
    kac = json.load(open(os.path.join(_HERE, "fixtures", "kac_reference.json")))
    for e in kac["entries"]:
        hs = [Fraction(w) for w in e["conformal_weights"]]
        add(_key(int(e["n_primaries"]), hs), "kac",
            {"id": "KAC:%s" % e["name"], "c": e["central_charge"]})

    return rows, n_aw, len(recs), len(kac["entries"])


def build(full_lo=1, full_hi=5):
    rows, n_aw, n_gh, n_kac = collect()
    ours = GH.load_our_modular_fps(os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb")))
    # ranks 6-7 chain: our classifier's modular fingerprints live in the committed roundtrip fixture
    # (recognized-lane results, not KB entries pre-genesis) -- merge them as an ours-source
    r67p = os.path.join(_HERE, "fixtures", "r67_roundtrip_report.json")
    if os.path.exists(r67p):
        for cat, r in json.load(open(r67p))["results"].items():
            fp = (r.get("roundtrip") or {}).get("our_twist_fp")
            if fp and r.get("classifier") in ("UMTC", "MTC_nonunitary"):
                key = (len(fp), tuple(sorted(round(float(x) % 1, 5) for x in fp)))
                ours.setdefault(key, []).append(("RT67:%s/%s" % (r["ring"], r["cat"]), r["classifier"]))
    out = []
    for key in sorted(rows, key=lambda k: (k[0], [str(x) for x in k[1]])):
        rank, hs = key
        src = rows[key]
        # cross-check: c agreement (mod 8) among every pair that carries c
        cs = [Fraction(e["c"]) for e in src["gh"]] + \
             [Fraction(str(e["c"])).limit_denominator(10**6) for e in src["kac"]]
        if len(cs) >= 2:
            cross_c = "AGREE" if all(abs(float((a - b) % 8)) < 1e-6 or abs(float((a - b) % 8) - 8) < 1e-6
                                     for a in cs for b in cs) else "DISAGREE"
        else:
            cross_c = "single-source" if cs else "no-c"
        rounded = tuple(sorted(round(float(h), 5) for h in hs))
        hit = ours.get((rank, rounded), [])
        if hit:
            verdict = "REPRODUCED_BY_OURS"
        elif full_lo <= rank <= full_hi:
            verdict = "IN_REACH_UNMATCHED"
        else:
            verdict = "BEYOND_CURRENT_REACH"
        wall = None
        if verdict == "IN_REACH_UNMATCHED":
            dens = {Fraction(h).denominator for h in hs}
            if any(d >= 11 for d in dens):
                wall = "recognition-frontier (h denominator >= 11 > maxdeg window)"
        out.append({
            "rank": rank, "h": [str(h) for h in hs],
            "sources": {k: v for k, v in src.items() if v},
            "n_sources": sum(1 for v in src.values() if v),
            "cross_c": cross_c,
            "ours": verdict,
            "matched_ours": sorted(i for i, _ in hit),
            "known_wall": wall,
        })
    return out, {"anyonwiki_structures": n_aw, "gh_records": n_gh, "kac_entries": n_kac}


if __name__ == "__main__":
    rows, src_counts = build()
    agg = Counter(r["ours"] for r in rows)
    multi = sum(1 for r in rows if r["n_sources"] >= 2)
    disagree = [r for r in rows if r["cross_c"] == "DISAGREE"]
    print("UNION LEDGER (modular structures): %d rows from %s" % (len(rows), src_counts))
    print("  verdicts: %s" % dict(agg))
    print("  multi-source rows: %d   c-cross-checks DISAGREE: %d" % (multi, len(disagree)))
    for r in disagree[:6]:
        print("   DISAGREE rank=%d h=%s sources=%s" % (r["rank"], r["h"], {k: [e["id"] for e in v] for k, v in r["sources"].items()}))
    walls = Counter(r["known_wall"] for r in rows if r["ours"] == "IN_REACH_UNMATCHED")
    print("  in-reach-unmatched walls: %s" % dict(walls))
    doc = {
        "schema": "union-ledger@v0",
        "bar": "verifier test bar (#42): the COMPLETE AnyonWiki x GH x Kac union, one row per object-level modular structure, EVERY row verdicted (plus the RING and CATEGORIFICATION sections referencing their own one-by-one artifacts)",
        "sections": {
            "rings": {"count": 353, "verdict": "353/353 based-ring PROVED", "artifact": "db_crosscheck (committed result)"},
            "categorifications": {"ranks_1_5": 279, "verdict_artifact": "fixtures/db_roundtrip_julia_report.json",
                                  "ranks_6_7": 710, "r67_artifact": "fixtures/r67_roundtrip_report.json",
                                  "note": "rank-8/9 braidings are KB children (hex full sweep 235/235); "
                                          "16 DISPROVED = proven corpus errors (fixtures/corpus_finding_*.json)"},
            "modular_union": {"rows": len(rows), "aggregate": dict(agg), "multi_source_rows": multi,
                              "c_disagreements": len(disagree),
                              # epistemic split of REPRODUCED (the lead's precision, 2026-07-20):
                              # solver_lane = matched by a SOLVED: entry (input was N ONLY -- true
                              # independent reproduction); recognized_lane = matched only via the
                              # RT67: recognized-corpus verdicts (their F/R verified + closed-loop
                              # -- verification of their data, NOT independent reproduction; the
                              # #50 production campaign upgrades these to solver_lane)
                              "reproduced_by_provenance": {
                                  "solver_lane": sum(1 for r in rows if r["ours"] == "REPRODUCED_BY_OURS"
                                                     and any(not i.startswith("RT67:") for i in r["matched_ours"])),
                                  "recognized_lane_only": sum(1 for r in rows if r["ours"] == "REPRODUCED_BY_OURS"
                                                              and all(i.startswith("RT67:") for i in r["matched_ours"]))}},
        },
        "source_counts": src_counts,
        "rows": rows,
    }
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "fixtures", "union_ledger.json")
    json.dump(doc, open(out, "w"), indent=1)
    print("wrote", out)
