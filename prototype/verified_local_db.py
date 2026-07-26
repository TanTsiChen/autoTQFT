"""Build an external modular-data *signature index* (legacy filename).

Every source-local twist row remains an independently identified record.  Rows
may be bucketed by the comparison signature ``(rank, T multiset, dimension
multiset)`` and mechanically compared with a Kac recomputation, but they are
never deduplicated as categorical objects.  Equal T data are not a complete
invariant; even equal modular data need not imply categorical equivalence.

The output is therefore a regression/corroboration index, not an object-level
union, a verified category database, or a verifier dependency.  Source parse
and recognition failures remain in a lossless audit rather than disappearing.
The historical module and artifact names are retained only for compatibility.
"""
import cmath
import json
import math
import os
from fractions import Fraction

import numpy as np
import sympy

import db_anyonwiki as AW

_HERE = os.path.dirname(os.path.abspath(__file__))
CTOL = 1e-4


def _h_mod1(h):
    """Conformal weight h reduced mod 1 as an exact Fraction (the twist theta=e^{2 pi i h} only
    depends on h mod 1)."""
    r = sympy.Rational(h)
    return Fraction(int(r.p), int(r.q)) % 1


def modular_fingerprint(twists_h):
    """Relabelling-invariant key of a modular structure: the sorted multiset of twists (h mod 1),
    EXACT (both AnyonWiki via rational reconstruction and Kac via exact rationals)."""
    return tuple(sorted(_h_mod1(h) for h in twists_h))


def _conjugate(fp):
    """Fingerprint of the complex-conjugate category (h -> -h mod 1)."""
    return tuple(sorted((-x) % 1 for x in fp))


def gauss_c_mod8(dims, twists_h):
    """Central charge c mod 8 from the Gauss sum p_+ = sum d_a^2 theta_a (arg p_+ = pi c / 4)."""
    d = np.array([float(x) for x in dims], dtype=float)
    th = np.array([cmath.exp(2j * math.pi * float(sympy.Rational(h))) for h in twists_h], dtype=complex)
    p = np.sum(d ** 2 * th)
    return (cmath.phase(p) * 8 / (2 * math.pi)) % 8


def _c_close(a, b):
    return abs((a - b) % 8) < CTOL or abs((a - b) % 8 - 8) < CTOL


def _load_kac_reference():
    """Load every Kac source object plus its finite-sweep completeness audit."""
    idx = {}
    path = os.path.join(_HERE, "fixtures", "kac_reference.json")
    if not os.path.exists(path):
        return idx, {
            "schema": None, "source_projection_complete": False,
            "error": "kac_reference.json is absent",
        }
    doc = json.load(open(path))
    for e in doc["entries"]:
        idx.setdefault(
            modular_fingerprint(e["conformal_weights"]), []).append(e)
    sweep = doc.get("sweep", {})
    source_rows = doc.get("source_enumeration", [])
    audit = {
        "schema": doc.get("schema"),
        "source_points": sweep.get("n_source_points"),
        "source_rows_accounted": len(source_rows),
        "objects_admitted": len(doc["entries"]),
        "source_projection_complete": bool(
            doc.get("schema") == "KacReference@v1" and
            sweep.get("source_projection_complete") is True and
            sweep.get("n_source_points") == len(source_rows)),
    }
    return idx, audit


def _load_kac_index():
    """Compatibility helper returning the lossless fingerprint multimap."""
    return _load_kac_reference()[0]


def _dims_key(dims):
    return tuple(sorted(round(float(d), 6) for d in dims)) if dims else None


def _dims_close(a, b, tol=1e-4):
    """None if either dims-multiset is unknown (can't check); else exact-length + tol match."""
    if a is None or b is None:
        return None
    return len(a) == len(b) and all(abs(x - y) < tol for x, y in zip(sorted(a), sorted(b)))


def _kac_product_closure(kac_index, max_rank):
    """Every modular fingerprint INDEPENDENTLY DETERMINED from the Kac-verified WZW UMTCs: the
    entries themselves (exact), their complex conjugates, and everything reachable by the Deligne
    product A |X| B.  A product's modular data is exact arithmetic on the factors -- theta multiply
    (so h add mod 1), quantum dims multiply, c adds (mod 8), rank multiplies -- so a product of
    Kac-verified factors is itself independently determined WITHOUT any new Kac run.  Returns
    fingerprint -> list of distinct (T,c,dimensions) signature candidates.
    Multiple source objects with one T fingerprint are never overwritten.
    """
    base = {}

    def add_candidate(target, fp, candidate):
        key = (str(Fraction(candidate["c"]) % 8), candidate["dims"])
        for existing in target.setdefault(fp, []):
            if (str(Fraction(existing["c"]) % 8),
                    existing["dims"]) == key:
                existing["source_ids"] = sorted(set(
                    existing.get("source_ids", []) +
                    candidate.get("source_ids", [])))
                return False
        target[fp].append(candidate)
        return True

    for fp, entries in kac_index.items():
        for e in entries:
            c = Fraction(e["central_charge"]) % 8
            dims = _dims_key(e.get("quantum_dims"))
            source_id = e.get("source_id", "KAC:%s" % e["name"])
            add_candidate(base, fp, {
                "c": c, "name": e["name"], "via": "exact",
                "factors": [e["name"]], "dims": dims,
                "source_ids": [source_id],
            })
            cf = tuple(sorted((-x) % 1 for x in fp))
            add_candidate(base, cf, {
                "c": (-c) % 8, "name": e["name"] + "-",
                "via": "conjugate", "factors": [e["name"] + "-"],
                "dims": dims, "source_ids": [source_id],
            })
    closure = {
        fp: [dict(candidate) for candidate in candidates]
        for fp, candidates in base.items()
    }
    changed = True
    while changed:
        changed = False
        snapshot = [
            (fp, dict(candidate))
            for fp, candidates in closure.items()
            for candidate in candidates
        ]
        for fp1, info1 in snapshot:
            for fp2, base_candidates in base.items():
                if len(fp1) * len(fp2) > max_rank:
                    continue
                pfp = tuple(sorted(
                    (a + b) % 1 for a in fp1 for b in fp2))
                for info2 in base_candidates:
                    pdims = _dims_key([
                        d1 * d2
                        for d1 in info1["dims"]
                        for d2 in info2["dims"]
                    ]) if (info1["dims"] and info2["dims"]) else None
                    changed = add_candidate(closure, pfp, {
                        "c": (info1["c"] + info2["c"]) % 8,
                        "name": (
                            info1["name"] + " x " + info2["name"]),
                        "via": "product",
                        "factors": (
                            info1["factors"] + info2["factors"]),
                        "dims": pdims,
                        "source_ids": sorted(set(
                            info1.get("source_ids", []) +
                            info2.get("source_ids", []))),
                    }) or changed
    return closure


def _assess_kac_candidates(candidates, c_self, dims_self, conjugate=False):
    """Assess every T-coincident Kac source candidate against c and dimensions."""
    details = []
    for candidate in candidates:
        c = Fraction(candidate["central_charge"])
        compared_c = (-c) % 8 if conjugate else c % 8
        dims_agree = _dims_close(
            _dims_key(candidate.get("quantum_dims")), dims_self)
        details.append({
            "source_id": candidate.get(
                "source_id", "KAC:%s" % candidate["name"]),
            "name": candidate["name"],
            "wzw": candidate.get("wzw"),
            "c_kac": candidate["central_charge"],
            "c_agrees": _c_close(c_self, float(compared_c)),
            "dims_agree": dims_agree,
        })
    compatible = [
        detail for detail in details
        if detail["c_agrees"] and detail["dims_agree"] is not False
    ]
    c_compatible = [detail for detail in details if detail["c_agrees"]]
    return {
        "matched": bool(details),
        "via": "conjugate" if conjugate else "exact",
        "c_agrees": bool(c_compatible),
        "dims_agree": (
            True if any(d["dims_agree"] is True for d in compatible)
            else None if compatible
            else False),
        "candidates": details,
        "compatible_source_ids": [
            detail["source_id"] for detail in compatible],
    }


def _source_structures(root):
    """Return admitted comparison rows and a complete AnyonWiki source audit."""
    rows = []
    audit = {
        "rings_parsed": 0,
        "ring_parse_errors": [],
        "twist_rows_total": 0,
        "twist_candidates_admitted": 0,
        "unadmitted_twist_rows": [],
    }
    for rec in AW.iter_corpus(root):
        if "error" in rec:
            audit["ring_parse_errors"].append(
                {"id": rec["id"], "error": rec["error"]})
            continue
        audit["rings_parsed"] += 1
        if not rec["has_modular_data"]:
            continue
        block_ids = rec.get(
            "modular_block_ids", list(range(1, len(rec["twist_blocks"]) + 1)))
        if len(block_ids) != len(rec["twist_blocks"]):
            raise RuntimeError(
                "%s: modular block manifest is not positionally complete"
                % rec["id"])
        for block_pos, (block_id, block) in enumerate(
                zip(block_ids, rec["twist_blocks"])):
            raw_block = rec["twist_token_blocks"][block_pos]
            if len(raw_block) != len(block):
                raise RuntimeError(
                    "%s/s%d: raw and candidate row manifests differ"
                    % (rec["id"], block_id))
            for row_pos, (raw, row) in enumerate(zip(raw_block, block), 1):
                source_id = "AW:%s/s%dr%d" % (
                    rec["id"], block_id, row_pos)
                audit["twist_rows_total"] += 1
                if row is None:
                    error = next(
                        (e["error"] for e in rec["twist_candidate_errors"]
                         if e["block"] == block_id and e["row"] == row_pos),
                        "candidate recognition failed without detail")
                    audit["unadmitted_twist_rows"].append({
                        "id": source_id,
                        "source_h_tokens": raw,
                        "error": error,
                    })
                    continue
                rows.append(
                    ("anyonwiki", source_id, rec["id"], block_id, row_pos,
                     rec["dims"], row))
                audit["twist_candidates_admitted"] += 1
    audit["ring_enumeration_complete"] = bool(
        audit["rings_parsed"] or audit["ring_parse_errors"]
    ) and not audit["ring_parse_errors"]
    audit["signature_projection_complete"] = (
        audit["ring_enumeration_complete"] and
        not audit["unadmitted_twist_rows"])
    return rows, audit


# Per-signature status.  These names deliberately avoid the project-wide
# VERIFIED label: Kac agreement corroborates metadata, not category identity.
KAC_SIGNATURE_CORROBORATED = "KAC_SIGNATURE_CORROBORATED"
KAC_SIGNATURE_PENDING = "KAC_SIGNATURE_PENDING"
SIGNATURE_CONFLICT = "SIGNATURE_CONFLICT"
KAC_SIGNATURE_MISMATCH = "KAC_SIGNATURE_MISMATCH"


def _status(cross_check, kac):
    if cross_check["result"] == "C_CONFLICT":
        return SIGNATURE_CONFLICT
    if kac["matched"]:
        return (KAC_SIGNATURE_CORROBORATED
                if kac["c_agrees"] and kac.get("dims_agree") is not False
                else KAC_SIGNATURE_MISMATCH)
    return KAC_SIGNATURE_PENDING


def build(root=None):
    """Build comparison buckets without asserting source-object equivalence."""
    source_rows, source_audit = _source_structures(root)
    kac, kac_audit = _load_kac_reference()
    source_audit["kac"] = kac_audit
    source_audit["source_enumeration_complete"] = (
        source_audit["ring_enumeration_complete"] and
        kac_audit["source_projection_complete"])
    source_audit["signature_projection_complete"] = (
        source_audit["signature_projection_complete"] and
        kac_audit["source_projection_complete"])
    max_rank = max((len(row) for *_, row in source_rows), default=9)
    closure = _kac_product_closure(kac, max_rank)
    buckets = {}

    # Bucket source-local rows by a comparison signature.  This is an index,
    # not an identity quotient: all source IDs remain present below.
    for db, source_id, ring_id, block_id, row_pos, dims, row in source_rows:
        fp = modular_fingerprint(row)
        c = gauss_c_mod8(dims, row)
        dimset = tuple(sorted(round(float(x), 6) for x in dims))
        key = str({
            "rank": len(dims),
            "twists": list(map(str, fp)),
            "dims": list(dimset),
        })
        rec = buckets.setdefault(key, {
            "fingerprint": [str(x) for x in fp], "_fp": fp,
            "dims": list(dimset), "rank": len(dims), "_sources": []})
        rec["_sources"].append({"db": db, "source_id": source_id,
                                "ring": ring_id, "block": block_id,
                                "row": row_pos,
                                "twists_h": [str(x) for x in row], "c_mod8": round(c, 6),
                                "dims": list(dimset)})

    for rec in buckets.values():
        fp = rec.pop("_fp")
        srcs = rec.pop("_sources")

        # Compare records in one signature bucket.  Agreement corroborates the
        # signature only; it never merges or equates their source-local objects.
        c_ok = all(_c_close(s["c_mod8"], srcs[0]["c_mod8"]) for s in srcs)
        dbs = sorted({s["db"] for s in srcs})
        if not c_ok:
            result = "C_CONFLICT"
        elif len(dbs) > 1:
            result = "cross-source-signature-agreement"
        elif len(srcs) > 1:
            result = "same-source-signature-collision"
        else:
            result = "single-record"
        cross_check = {"result": result, "dims_agree": True, "c_agree": c_ok,
                       "c_values": sorted({s["c_mod8"] for s in srcs}),
                       "n_records": len(srcs), "dbs": dbs,
                       "categorical_equivalence": "UNPROVED"}

        # Kac signature corroboration: a single WZW (exact / complex-conjugate)
        #    or a Deligne product of Kac-verified factors (exact composition, no new Kac run). We
        #    match the twist fingerprint AND require c and the quantum-dims multiset to agree -- the
        #    dims guard strengthens the metadata comparison but still does not identify a category.
        el_dims = tuple(rec["dims"])
        c_self = srcs[0]["c_mod8"]
        candidates = kac.get(fp, [])
        if candidates:
            kv = _assess_kac_candidates(
                candidates, c_self, el_dims)
        elif kac.get(_conjugate(fp), []):
            kv = _assess_kac_candidates(
                kac[_conjugate(fp)], c_self, el_dims,
                conjugate=True)
        elif fp in closure:
            pcs = closure[fp]
            details = [{
                "name": pc["name"],
                "factors": pc["factors"],
                "source_ids": pc.get("source_ids", []),
                "c_kac": str(pc["c"]),
                "c_agrees": _c_close(c_self, float(pc["c"])),
                "dims_agree": _dims_close(pc["dims"], el_dims),
            } for pc in pcs]
            compatible = [
                detail for detail in details
                if detail["c_agrees"] and
                detail["dims_agree"] is not False
            ]
            kv = {
                "matched": True,
                "via": "product",
                "c_agrees": any(
                    detail["c_agrees"] for detail in details),
                "dims_agree": (
                    True if any(
                        d["dims_agree"] is True for d in compatible)
                    else None if compatible
                    else False),
                "candidates": details,
                "compatible_source_factorizations": [
                    detail["source_ids"] for detail in compatible],
            }
        else:
            kv = {"matched": False, "via": None, "wzw": None,
                  "reason": "no single-WZW or product-of-WZW realisation in the Kac closure "
                            "(needs abelian/metric-group, coset, or our verifier's exact recompute)"}
        kv["claim_scope"] = (
            "T/dimension/c signature corroboration only; category identity "
            "and categorical equivalence are unproved")

        rec["status"] = _status(cross_check, kv)
        rec["evidence"] = {"provenance": {"records": srcs, "n_records": len(srcs)},
                           "cross_check": cross_check, "kac": kv}
    return {"buckets": buckets, "source_audit": source_audit}


def report(index):
    buckets = index["buckets"]
    n = len(buckets)
    by_status = {}
    for r in buckets.values():
        by_status.setdefault(r["status"], []).append(r)
    xc = [r["evidence"]["cross_check"]["result"] for r in buckets.values()]
    print("External modular-signature corroboration index:")
    print("  comparison buckets (not object-equivalence classes): %d" % n)
    print("  comparison tag : %d cross-source, %d single-record, %d conflicts"
          % (xc.count("cross-source-signature-agreement"),
             xc.count("single-record"), xc.count("C_CONFLICT")))
    print("  status tag      : "
          + ", ".join("%s=%d" % (s, len(by_status.get(s, [])))
                      for s in (
                          KAC_SIGNATURE_CORROBORATED,
                          KAC_SIGNATURE_PENDING,
                          SIGNATURE_CONFLICT,
                          KAC_SIGNATURE_MISMATCH)))
    by_via = {}
    for r in by_status.get(KAC_SIGNATURE_CORROBORATED, []):
        by_via[r["evidence"]["kac"]["via"]] = by_via.get(r["evidence"]["kac"]["via"], 0) + 1
    if by_via:
        print("  Kac-signature corroboration by route: "
              + ", ".join("%s=%d" % (k, v) for k, v in sorted(by_via.items())))
    pending = by_status.get(KAC_SIGNATURE_PENDING, [])
    print("  KAC_SIGNATURE_PENDING: %d buckets; first by rank:" % len(pending))
    for r in sorted(pending, key=lambda r: (r["rank"], r["dims"]))[:24]:
        ex = r["evidence"]["provenance"]["records"][0]
        print("    rank %d  dims=%s  c=%.4f  e.g. %s  h=%s"
              % (r["rank"], r["dims"], ex["c_mod8"], ex["ring"], r["fingerprint"]))
    if len(pending) > 24:
        print("    ... (%d more)" % (len(pending) - 24))


if __name__ == "__main__":
    root = AW.corpus_dir()
    if not root:
        print("ANYONWIKI_DIR not set; source corpus is a local, un-bundled third-party input.")
        raise SystemExit(2)
    index = build(root)
    report(index)
    buckets = index["buckets"]

    # Corpus-dependent invariants for the comparison index.
    def _find(pred):
        return next((r for r in buckets.values() if pred(r)), None)
    assert not [
        r for r in buckets.values() if r["status"] == SIGNATURE_CONFLICT
    ], "signature conflict present"
    assert not [
        r for r in buckets.values() if r["status"] == KAC_SIGNATURE_MISMATCH
    ], "Kac signature mismatch present"
    semion = _find(lambda r: r["fingerprint"] == ["0", "1/4"])
    assert (semion and semion["status"] == KAC_SIGNATURE_CORROBORATED and
            semion["evidence"]["kac"]["via"] == "exact"), \
        "semion signature must be corroborated by exact SU(2)_1 data"
    prod = _find(lambda r: r["evidence"]["kac"].get("via") == "product")
    if prod is not None:
        assert prod["evidence"]["kac"]["c_agrees"] and prod["evidence"]["kac"].get("dims_agree") is not False
    print("  invariants OK (0 signature conflicts, 0 Kac-signature mismatches)")

    out = os.path.join(_HERE, "fixtures", "verified_local_db.json")
    rows = sorted(
        buckets.values(),
        key=lambda r: (r["rank"], r["dims"], r["fingerprint"]))
    with open(out, "w") as fh:
        json.dump({
            "schema": "ExternalModularSignatureIndex@v2",
            "artifact_scope": (
                "source-local modular-data records bucketed by rank/T/dimensions "
                "for corroboration; not an object-level union or equivalence quotient"),
            "method": (
                "preserve every source-local row; compare signature buckets with "
                "Kac recomputation without merging categorical objects"),
            "evidence_tags": {
                "status": (
                    "KAC_SIGNATURE_CORROBORATED | KAC_SIGNATURE_PENDING | "
                    "SIGNATURE_CONFLICT | KAC_SIGNATURE_MISMATCH"),
                "provenance": "all source-local record IDs retained",
                "cross_check": "signature comparison only; no category-equivalence claim",
                "kac": "independent T/dimension/c signature corroboration",
            },
            "caveat": (
                "Untrusted regression oracle, not a verification dependency. "
                "Equal signatures do not prove source identity, modular-data "
                "completeness, or categorical equivalence."),
            "sources": {"anyonwiki": "local ANYONWIKI_DIR clone (not bundled)",
                        "kac": "fixtures/kac_reference.json (our own Kac recomputation)"},
            "source_enumeration_audit": index["source_audit"],
            "source_enumeration_complete":
                index["source_audit"]["source_enumeration_complete"],
            "source_projection_complete":
                index["source_audit"]["signature_projection_complete"],
            "counts": {
                "signature_buckets": len(rows),
                "source_records": sum(
                    r["evidence"]["provenance"]["n_records"] for r in rows),
                "by_status": {
                    s: sum(1 for r in rows if r["status"] == s)
                    for s in (
                        KAC_SIGNATURE_CORROBORATED,
                        KAC_SIGNATURE_PENDING,
                        SIGNATURE_CONFLICT,
                        KAC_SIGNATURE_MISMATCH)},
            },
            "rows": rows,
        }, fh, indent=2)
    print("  wrote %s (source-local IDs retained; signature evidence only)"
          % os.path.relpath(out, _HERE))
    raise SystemExit(
        0 if index["source_audit"]["signature_projection_complete"]
        else 1)
