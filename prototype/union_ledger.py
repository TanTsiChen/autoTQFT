"""Three-external-database T-FINGERPRINT LEDGER.

Each row is one rank-plus-twist-multiset fingerprint and retains every source
record that landed on it.  It is a corroboration/indexing artifact, not an
object-level union: distinct modular categories can share T data, and a single
fingerprint match may not be copied into a verdict for every object in the row.
An object-complete external test bar requires separate entity resolution using
fusion data, S where available, explicit source mappings, and source-local IDs.
The external validation union has three membership sources: online AnyonWiki,
online Gannon-Hoehn-Yamauchi, and the versioned local Kac database. Shared
generation provenance affects corroboration independence, not membership.

Three entry types describe the source granularities:
  RING             AnyonWiki's 353 fusion rings      -> 353/353 based-ring PROVED (db_crosscheck)
  CATEGORIFICATION AnyonWiki's NumericCategories     -> per-entry classifier verdict + closed loop
                                                       (fixtures/db_roundtrip_julia_report.json;
                                                        ranks 6-7 chain extends this)
  MODULAR          a T-fingerprint join across AW twist candidates x GH .std x
                   our Kac recomputation -> the rows built here

The MODULAR join key is (rank, sorted multiset of rational h candidates mod 1).
GH and Kac provide explicit rational tokens.  AnyonWiki provides finite decimals,
so its key is an admitted bounded rational candidate, not an exact-source
identity theorem.  Equality of this T fingerprint proves neither S equality nor
categorical equivalence.  Intersections get an exact c-agreement check (mod 8)
where both sides carry exact rational c.  Current KB rows with exact internally
derived phases receive `DERIVED_T_CANDIDATE_MATCH`; historical numeric-only rows
receive `LEGACY_NUMERIC_TWIST_MATCH`.  Deterministic -- re-run as coverage grows.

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
import classification_semantics as CS

_HERE = os.path.dirname(os.path.abspath(__file__))


def _key(rank, hs):
    return (rank, tuple(sorted(Fraction(h) % 1 for h in hs)))


def collect():
    """All source T fingerprints plus a lossless source-enumeration audit.

    A source row that cannot be projected to an exact candidate is retained in
    the audit and is never converted into an absent object.
    """
    rows = {}

    def add(key, source, entry):
        rows.setdefault(key, {"anyonwiki": [], "gh": [], "kac": []})[source].append(entry)

    # AnyonWiki: every twistfactor row of every ring
    root = AW.corpus_dir()
    if not root:
        raise RuntimeError("ANYONWIKI_DIR does not contain data/FusionRings")
    aw_audit = {
        "rings_parsed": 0,
        "ring_parse_errors": [],
        "twist_rows_total": 0,
        "twist_candidates_admitted": 0,
        "unadmitted_twist_rows": [],
    }
    n_aw = 0
    for rec in AW.iter_corpus(root):
        if "error" in rec:
            aw_audit["ring_parse_errors"].append({
                "id": rec["id"],
                "error": rec["error"],
            })
            continue
        aw_audit["rings_parsed"] += 1
        block_ids = rec.get(
            "modular_block_ids", list(range(1, len(rec["twist_blocks"]) + 1)))
        if len(block_ids) != len(rec["twist_blocks"]):
            raise RuntimeError(
                "%s: modular block manifest is not positionally complete"
                % rec["id"])
        error_by_row = {
            (int(e["block"]), int(e["row"])): e
            for e in rec.get("twist_candidate_errors", [])
        }
        for block_pos, (block_id, blk) in enumerate(
                zip(block_ids, rec["twist_blocks"])):
            raw_block = rec.get("twist_token_blocks", [])[block_pos]
            if len(raw_block) != len(blk):
                raise RuntimeError(
                    "%s/s%d: raw and candidate row manifests differ"
                    % (rec["id"], block_id))
            for j, (raw, hs) in enumerate(zip(raw_block, blk), 1):
                source_id = "AW:%s/s%dr%d" % (
                    rec["id"], block_id, j)
                aw_audit["twist_rows_total"] += 1
                if hs is None:
                    err = error_by_row.get((int(block_id), j), {})
                    aw_audit["unadmitted_twist_rows"].append({
                        "id": source_id,
                        "source_h_tokens": raw,
                        "error": err.get(
                            "error", "candidate recognition failed without detail"),
                    })
                    continue
                add(_key(len(hs), hs), "anyonwiki", {
                    "id": source_id,
                    "source_h_tokens": raw,
                    "rational_candidate_policy":
                        rec.get("twist_candidate_policy", {}),
                })
                n_aw += 1
                aw_audit["twist_candidates_admitted"] += 1

    # Gannon-Hoehn: every parsed record
    gh_root = GH.corpus_dir()
    if not gh_root:
        raise RuntimeError("GANNONHOEHN_DIR is not configured")
    recs, gh_skipped = GH.load_all(gh_root)
    for rid in sorted(recs):
        r = recs[rid]
        add(_key(r["rank"], r["weights"]), "gh",
            {"id": "GH:%s" % rid, "c": str(r["c"]), "kac_common_mode": r["kac_common_mode"]})

    # Kac: our own recomputation (fixtures/kac_reference.json)
    kac = json.load(open(os.path.join(_HERE, "fixtures", "kac_reference.json")))
    for e in kac["entries"]:
        hs = [Fraction(w) for w in e["conformal_weights"]]
        add(_key(int(e["n_primaries"]), hs), "kac",
            {"id": e.get("source_id", "KAC:%s" % e["name"]),
             "c": e["central_charge"]})

    aw_audit["ring_enumeration_complete"] = bool(
        aw_audit["rings_parsed"] or aw_audit["ring_parse_errors"]
    ) and not aw_audit["ring_parse_errors"]
    aw_audit["t_fingerprint_projection_complete"] = (
        aw_audit["ring_enumeration_complete"] and
        not aw_audit["unadmitted_twist_rows"])
    gh_audit = {
        "records_parsed": len(recs),
        "skipped_source_files": [
            {"file": path, "reason": reason}
            for path, reason in gh_skipped
        ],
        "fingerprint_projection_complete": bool(
            recs or gh_skipped) and not gh_skipped,
    }
    sweep = kac.get("sweep", {})
    kac_audit = {
        "schema": kac.get("schema"),
        "source_points": sweep.get("n_source_points"),
        "source_rows_accounted": len(kac.get("source_enumeration", [])),
        "objects_admitted": len(kac["entries"]),
        "source_projection_complete": bool(
            kac.get("schema") == "KacReference@v1" and
            sweep.get("source_projection_complete") is True and
            sweep.get("n_source_points") ==
            len(kac.get("source_enumeration", []))),
        "note": (
            "KacReference@v1 retains every finite sweep point and every "
            "source-local object; v0 is historical and not a complete source "
            "projection."),
    }
    return rows, aw_audit, gh_audit, kac_audit


_W1_RINGS = {"FR_4_1_0_6", "FR_5_1_0_6", "FR_5_1_0_7", "FR_5_1_0_10", "FR_5_1_2_4"}
_MULT_IDS = None


def _mult_gh_ids():
    """GH ids determined multiplicity>1 by another station (the one-by-one wave, and the
    kac_peterson determination station) -- consulted so the ledger never re-litigates a
    determination another station already made."""
    global _MULT_IDS
    if _MULT_IDS is None:
        _MULT_IDS = set()
        p = os.path.join(_HERE, "fixtures", "gh_one_by_one_grades.json")
        if os.path.exists(p):
            doc = json.load(open(p))
            for rec in doc.get("rows", []):
                blob = json.dumps(rec)
                if ("MULTIPLICITY" in blob or "multiplicity>1" in blob.lower()) and rec.get("id"):
                    _MULT_IDS.add(rec["id"])
            for note in doc.get("findings", []):           # determinations recorded as findings
                if isinstance(note, str) and "MULTIPLICITY" in note:
                    _MULT_IDS.add(note.split()[0].strip())
        p = os.path.join(_HERE, "fixtures", "kac_peterson_mult.json")
        if os.path.exists(p):
            doc = json.load(open(p))
            if doc.get("determination", {}).get("max_multiplicity", 0) > 1:
                for oid in doc.get("object", {}).get("ids", []):
                    if oid.startswith("GH:"):
                        _MULT_IDS.add(oid.split(":", 1)[1])
    return _MULT_IDS


_SCF_IDS = None


def _selfcheck_fail_ids():
    global _SCF_IDS
    if _SCF_IDS is None:
        _SCF_IDS = set()
        p = os.path.join(_HERE, "fixtures", "gh_one_by_one_grades.json")
        if os.path.exists(p):
            for rec in json.load(open(p)).get("rows", []):
                if rec.get("grade") == "SELFCHECK_FAIL" and rec.get("id"):
                    _SCF_IDS.add(rec["id"])
    return _SCF_IDS


def build(full_lo=1, full_hi=5):
    rows, aw_audit, gh_audit, kac_audit = collect()
    kb_dir = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
    ours_exact, ours_legacy = {}, {}
    for path in glob.glob(os.path.join(kb_dir, "objects", "*.json")):
        entry = json.load(open(path))
        effective = CS.effective_kb_type(entry)
        if not CS.is_current_modular(effective):
            continue
        derived = entry.get("derived") or {}
        obj = entry["payload"]["object"] if entry.get("schema") == "kb-entry@v2" \
            else entry["object"]
        exact = derived.get("twist_h_exact")
        if exact:
            ours_exact.setdefault(_key(obj["rank"], exact), []).append(
                (entry["id"], effective))
        elif derived.get("twist_h"):
            rounded = tuple(sorted(round(float(x) % 1, 5)
                                   for x in derived["twist_h"]))
            ours_legacy.setdefault((obj["rank"], rounded), []).append(
                (entry["id"], effective))
    # ranks 6-7 chain: our classifier's modular fingerprints live in the committed roundtrip fixture
    # (recognized-lane results, not KB entries pre-genesis) -- merge them as an ours-source
    r67p = os.path.join(_HERE, "fixtures", "r67_roundtrip_report.json")
    if os.path.exists(r67p):
        for cat, r in json.load(open(r67p))["results"].items():
            fp = (r.get("roundtrip") or {}).get("our_twist_fp")
            effective = CS.effective_type(r.get("classifier"), r)
            if fp and CS.is_current_modular(effective):
                key = (len(fp), tuple(sorted(round(float(x) % 1, 5) for x in fp)))
                ours_legacy.setdefault(key, []).append(
                    ("RT67:%s/%s" % (r["ring"], r["cat"]), effective))
    out = []
    for key in sorted(rows, key=lambda k: (k[0], [str(x) for x in k[1]])):
        rank, hs = key
        src = rows[key]
        # cross-check: c agreement (mod 8) among every pair that carries c
        cs = [Fraction(e["c"]) for e in src["gh"]] + \
             [Fraction(e["c"]) for e in src["kac"]]
        if len(cs) >= 2:
            cross_c = "AGREE" if all((a - b) % 8 == 0
                                     for a in cs for b in cs) else "DISAGREE"
        else:
            cross_c = "single-source" if cs else "no-c"
        rounded = tuple(sorted(round(float(h), 5) for h in hs))
        exact_hit = ours_exact.get(key, [])
        legacy_hit = ours_legacy.get((rank, rounded), [])
        hit = exact_hit or legacy_hit
        # PER-ROW WINDOW-BOUNDARY ANNOTATION (the lead's no-leak + windowed-milestone rulings,
        # 2026-07-22): every unmatched row names the boundary excluding it and the capability
        # release that brings it in-window -- aggregate buckets are not auditable debts.
        wall = None
        if exact_hit:
            verdict = "DERIVED_T_CANDIDATE_MATCH"
        elif legacy_hit:
            verdict = "LEGACY_NUMERIC_TWIST_MATCH"
        else:
            bounds = []
            aw_rings = {e["id"].split(":", 1)[1].split("/", 1)[0]
                        for e in src.get("anyonwiki", []) if ":" in e.get("id", "")}
            gh_ids = {e["id"].split(":", 1)[1] for e in src.get("gh", []) if ":" in e.get("id", "")}
            if gh_ids & _mult_gh_ids():
                bounds.append("out-of-window:multiplicity (D3 release, milestone B)")
            if gh_ids & _selfcheck_fail_ids():
                bounds.append("finding:GH-internal inconsistency (one-by-one SELFCHECK_FAIL, "
                              "data-internal; dossier retrofit pending)")
            if rank > 9:
                bounds.append("out-of-window:rank>9 (object-level check lane, milestone C)")
            elif rank > 7:
                bounds.append("out-of-window:rank>7 (rank-8/9 release, step 8)")
            hitw = aw_rings & _W1_RINGS
            if hitw:
                bounds.append("wall:W1 stdfglm-timeout ring %s (escalated-budget retry)" % sorted(hitw))
            maxden = max(Fraction(h).denominator for h in hs) if hs else 1
            if maxden >= 11:
                bounds.append("wall:W2-recognition (twist conductor %d beyond window; D4/Hecke tier-2, step 9)" % maxden)
            if not bounds:
                verdict = "IN_REACH_UNMATCHED"              # a TRUE alarm: nothing excludes it
            else:
                verdict = "NAMED_DEFERRED"
                wall = "; ".join(bounds)
        out.append({
            "rank": rank, "h": [str(h) for h in hs],
            "sources": {k: v for k, v in src.items() if v},
            "n_sources": sum(1 for v in src.values() if v),
            "cross_c": cross_c,
            "ours": verdict,
            "matched_ours": sorted(i for i, _ in hit),
            "match_semantics": (
                "exact derived T fingerprint equals the admitted source candidate; "
                "external-source identity, S equality, and category equivalence are unproved"
                if exact_hit else
                "legacy numeric T fingerprint tolerance only"
                if legacy_hit else None),
            "known_wall": wall,
        })
    return out, {
        "anyonwiki_structures": aw_audit["twist_candidates_admitted"],
        "anyonwiki_twist_rows_total": aw_audit["twist_rows_total"],
        "anyonwiki_unadmitted_twist_rows":
            len(aw_audit["unadmitted_twist_rows"]),
        "anyonwiki_ring_parse_errors": len(aw_audit["ring_parse_errors"]),
        "gh_records": gh_audit["records_parsed"],
        "gh_skipped_source_files": len(gh_audit["skipped_source_files"]),
        "kac_entries": kac_audit["objects_admitted"],
        "source_enumeration_complete": (
            aw_audit["ring_enumeration_complete"] and
            gh_audit["fingerprint_projection_complete"] and
            kac_audit["source_projection_complete"]),
        "source_projection_complete": (
            aw_audit["t_fingerprint_projection_complete"] and
            gh_audit["fingerprint_projection_complete"] and
            kac_audit["source_projection_complete"]),
        "source_enumeration_audit": {
            "anyonwiki": aw_audit,
            "gannon_hoehn": gh_audit,
            "kac": kac_audit,
        },
    }


if __name__ == "__main__":
    rows, src_counts = build()
    agg = Counter(r["ours"] for r in rows)
    multi = sum(1 for r in rows if r["n_sources"] >= 2)
    disagree = [r for r in rows if r["cross_c"] == "DISAGREE"]
    print("T-FINGERPRINT LEDGER: %d fingerprint rows from %s" % (len(rows), src_counts))
    print("  verdicts: %s" % dict(agg))
    print("  multi-source rows: %d   c-cross-checks DISAGREE: %d" % (multi, len(disagree)))
    for r in disagree[:6]:
        print("   DISAGREE rank=%d h=%s sources=%s" % (r["rank"], r["h"], {k: [e["id"] for e in v] for k, v in r["sources"].items()}))
    walls = Counter(r["known_wall"] for r in rows if r["ours"] == "IN_REACH_UNMATCHED")
    print("  in-reach-unmatched walls: %s" % dict(walls))
    doc = {
        "schema": "union-ledger@v2",
        "artifact_scope": (
            "three-external-database rank-and-T-fingerprint corroboration "
            "ledger; not an object-level union and not a category-equivalence "
            "or completeness certificate"),
        "object_level_union_status": (
            "DEFERRED: union membership comes from AnyonWiki, "
            "Gannon-Hoehn-Yamauchi, and the versioned local Kac database and "
            "requires source-local object enumeration plus entity resolution "
            "using N/S/explicit mappings; common-mode provenance changes "
            "independence weight, not membership"),
        "source_enumeration_complete":
            src_counts["source_enumeration_complete"],
        "source_projection_complete":
            src_counts["source_projection_complete"],
        "sections": {
            "rings": {
                "count": (
                    src_counts["source_enumeration_audit"]["anyonwiki"][
                        "rings_parsed"] +
                    len(src_counts["source_enumeration_audit"]["anyonwiki"][
                        "ring_parse_errors"])),
                "verdict": (
                    "source directories enumerated; exact based-ring "
                    "verification is a separate db_crosscheck artifact"),
                "artifact": "db_crosscheck",
            },
            "categorifications": {"ranks_1_5": 279, "verdict_artifact": "fixtures/db_roundtrip_julia_report.json",
                                  "ranks_6_7": 710, "r67_artifact": "fixtures/r67_roundtrip_report.json",
                                  "note": "rank-8/9 braidings are KB children (hex full sweep 235/235); "
                                          "24 DISPROVED = proven corpus errors (fixtures/corpus_finding_*.json; "
                                          "FR_6_1_0_6 20 + FR_7_1_2_12 4 after the convergence wave)"},
            "modular_union": {"rows": len(rows), "aggregate": dict(agg), "multi_source_rows": multi,
                              "c_disagreements": len(disagree),
                              "join_semantics": (
                                  "exact equality over admitted rational T candidates; "
                                  "AnyonWiki finite-decimal source identity, S equality, "
                                  "and categorical equivalence are not established"),
                              # provenance split of candidate matches:
                              # solver_lane = matched by a SOLVED: entry (input was N ONLY -- true
                              # independent reproduction); recognized_lane = matched only via the
                              # RT67: recognized-corpus verdicts (their F/R verified + closed-loop
                              # -- verification of their data, NOT independent reproduction; the
                              # #50 production campaign upgrades these to solver_lane)
                              "candidate_matches_by_provenance": {
                                  "solver_lane": sum(1 for r in rows if r["ours"] in (
                                                         "DERIVED_T_CANDIDATE_MATCH",
                                                         "LEGACY_NUMERIC_TWIST_MATCH")
                                                     and any(not i.startswith("RT67:") for i in r["matched_ours"])),
                                  "recognized_lane_only": sum(1 for r in rows if r["ours"] in (
                                                                    "DERIVED_T_CANDIDATE_MATCH",
                                                                    "LEGACY_NUMERIC_TWIST_MATCH")
                                                              and all(i.startswith("RT67:") for i in r["matched_ours"]))}},
        },
        "source_counts": src_counts,
        "rows": rows,
    }
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "fixtures", "union_ledger.json")
    json.dump(doc, open(out, "w"), indent=1)
    print("wrote", out)
    raise SystemExit(
        0 if doc["source_projection_complete"] else 1)
