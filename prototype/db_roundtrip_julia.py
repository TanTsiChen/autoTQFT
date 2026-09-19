"""Closed-loop round-trip on the DB -- the JULIA-engine tier (ADR 0010 D2 linchpin / ADR 0011).

The old whole-ring Python calibration driver remains at its preserved source;
the independent Python mathematical checkers remain current. This consumer
reads the exact Julia/Hecke/Calcium classifier's complete per-occurrence output:

    propose exact F/R candidates -> exact-verify the candidate (N,F,R) table
    -> classify + derive exact T phases
    -> compare the exact derived twist multiset with a bounded rational candidate
       proposed from one of AnyonWiki's finite-decimal `twistfactors` rows.

It reads the classifier's `verdicts.json` (`verdicts@v1`: `verify_batch.jl` emits `twist_h` as a
STRUCTURED fields per braided object, ADR 0012) and grades each categorification.
`twist_h_exact` is the authoritative exact rational fingerprint; `twist_h` is a
legacy numeric display.  The external comparison remains a TEST-tier
corroboration: finite decimals do not prove source identity, and this driver
compares T only, not S or categorical equivalence.

The DB is a regression ORACLE here, never a verification dependency: a mismatch is a FINDING to
investigate (our exact derivation vs the DB's numeric listing), not an error in either direction.

Per-cat grade (the classifier tag + a `roundtrip` evidence field):
  EXTERNAL_TWIST_CANDIDATE_MATCH
                        exact derived T fingerprint equals an admitted rational
                        candidate from an external decimal twist row
  EXTERNAL_TWIST_CANDIDATE_MISMATCH
                        exact derived T fingerprint has no external candidate match
  LEGACY_NUMERIC_TWIST_MATCH / _MISMATCH
                        old artifact lacks exact phases; tolerance comparison only
  VERIFIED_NO_EXTERNAL_TWIST_DATA
                        modular object but the ring lists no twist rows
  EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
                        source twist rows exist, but at least one has no admitted
                        exact candidate and therefore a mismatch cannot be decided
  NOT_MODULAR           classified below modular (symmetric / pre-modular) -> no S/T to round-trip
  NOT_BRAIDED           classified as fusion-only -> no braiding, no twist
  NOT_RIBBON            a self-consistent braided presentation outside the current ribbon profile
  REJECTED              DISPROVED (inconsistent)
  UNRECOGNISED          no F/R exact candidate was admitted (INPUT_INCOMPLETE)
  MULTIPLICITY          matrix-valued R (UNSUPPORTED, multiplicity > 1)
  ERROR / UNRESOLVED    the classifier ERROR'd / returned UNRESOLVED
  LEGACY_CLASSIFICATION_REVERIFY
                        an old UMTC/non-unitary-MTC tag lacks the structured
                        evidence required by the current profile contract

Usage: python3 db_roundtrip_julia.py <verdicts.json> [out.json]     (env: ANYONWIKI_DIR)
"""
import json
import os
import re
import sys
from collections import Counter, OrderedDict
from fractions import Fraction

import db_anyonwiki as AW
from autotqft.evidence import category_contract as DBS
import classification_semantics as CS

TOL = 1e-4                                                   # < min gap between distinct p/q twists (q<=60)
_TWH = re.compile(r"twist_h=\[([^\]]*)\]")
EXTERNAL_TWIST_CANDIDATE_MATCH = "EXTERNAL_TWIST_CANDIDATE_MATCH"
EXTERNAL_TWIST_CANDIDATE_MISMATCH = "EXTERNAL_TWIST_CANDIDATE_MISMATCH"
LEGACY_NUMERIC_TWIST_MATCH = "LEGACY_NUMERIC_TWIST_MATCH"
LEGACY_NUMERIC_TWIST_MISMATCH = "LEGACY_NUMERIC_TWIST_MISMATCH"
VERIFIED_NO_EXTERNAL_TWIST_DATA = "VERIFIED_NO_EXTERNAL_TWIST_DATA"
EXTERNAL_TWIST_RECOGNITION_UNRESOLVED = "EXTERNAL_TWIST_RECOGNITION_UNRESOLVED"

# classifier verdict -> round-trip grade (for the non-modular tiers; modular tiers are graded by match)
_MODULAR = CS.CURRENT_MODULAR_TYPES
_GRADE = {
    "premodular": "NOT_MODULAR", "symmetric": "NOT_MODULAR",
    "premodular_nonunitary": "NOT_MODULAR", "symmetric_nonunitary": "NOT_MODULAR",
    "degenerate_braided_nonunitary": "NOT_MODULAR",
    "nondegenerate_braided_nonunitary": "RIBBON_PROFILE_UNRESOLVED",
    "fusion": "NOT_BRAIDED", "fusion_nonunitary": "NOT_BRAIDED",
    "INPUT_INCOMPLETE": "UNRECOGNISED", "UNSUPPORTED": "MULTIPLICITY",
    "DISPROVED": "REJECTED", "braided_nonribbon": "NOT_RIBBON",
    "ERROR": "ERROR", "UNRESOLVED": "UNRESOLVED",
    CS.LEGACY_UMTC_REVERIFY: "LEGACY_CLASSIFICATION_REVERIFY",
    CS.LEGACY_NONUNITARY_MTC_REVERIFY: "LEGACY_CLASSIFICATION_REVERIFY",
    CS.LEGACY_PSEUDOUNITARY_MTC_REVERIFY: "LEGACY_CLASSIFICATION_REVERIFY",
}


def _canon(hs):
    """Legacy numeric twist fingerprint; never an exact scientific identity key."""
    out = []
    for h in hs:
        v = round(float(h) % 1.0, 6)
        if abs(v - 1.0) < 1e-9:                             # 0.9999997 -> round 1.0 -> 0.0
            v = 0.0
        out.append(round(v, 6))
    return tuple(sorted(out))


def _canon_exact(hs):
    """Exact sorted twist fingerprint from canonical rational strings/numbers."""
    return tuple(sorted(Fraction(str(h)) % 1 for h in hs))


def _parse_twist_h(detail):
    m = _TWH.search(detail or "")
    if not m or not m.group(1).strip():
        return None
    return _canon(float(x) for x in m.group(1).split(","))


def _twist_fp(v):
    """Legacy numeric fingerprint for pre-exact-phase artifacts."""
    tw = v.get("twist_h")
    if tw is not None:
        return _canon(tw) if tw else None
    return _parse_twist_h(v.get("detail", ""))


def _twist_fp_exact(v):
    """Authoritative exact derived twist fingerprint, or None for legacy rows."""
    tw = v.get("twist_h_exact")
    return _canon_exact(tw) if tw is not None else None


def _match(our, db_fps):
    """Legacy tolerance matcher."""
    for fp in db_fps:
        cand = _canon(fp)
        if len(cand) == len(our) and all(abs(a - b) < TOL for a, b in zip(our, cand)):
            return True
    return False


def _db_candidate_fps(record):
    """Exact keys over admitted rational candidates, not external-source values."""
    return [_canon_exact(row)
            for block in record.get("twist_blocks", [])
            for row in block if row is not None]


def _ring_of(spec_file):
    """`FR_3_1_2_1__cat_1_1_2.json` -> (`FR_3_1_2_1`, `cat_1_1_2`)."""
    base = spec_file[:-5] if spec_file.endswith(".json") else spec_file
    ring, _, cat = base.partition("__")
    return ring, cat


def _db_fps_for(ring, root, cache):
    if ring in cache:
        return cache[ring]
    frdir = os.path.join(root, "data", "FusionRings", ring)
    try:
        rec = AW.parse_ring(frdir)
        fps = {
            "exact_candidates": _db_candidate_fps(rec),
            # Preserve the historical five-decimal display fingerprint when
            # reading old results; it is never an exact identity predicate.
            "legacy_numeric": [tuple(sorted(round(float(h) % 1, 5) for h in row))
                for block in rec.get("twist_blocks", []) for row in block if row is not None],
            "n_source_rows": rec.get("n_twist_rows", 0),
            "unadmitted_rows": rec.get("twist_candidate_errors", []),
            "source_error": None,
        }
    except Exception as exc:                                # noqa: BLE001
        fps = {
            "exact_candidates": [],
            "legacy_numeric": [],
            "n_source_rows": 0,
            "unadmitted_rows": [],
            "source_error": "%s: %s" % (type(exc).__name__, exc),
        }
    cache[ring] = fps
    return fps


def roundtrip(verdicts_path, root):
    verdicts = DBS.load_verdicts(verdicts_path)             # consumer-authoritative: validate verdicts@v1
    cache = {}
    out = OrderedDict()
    for spec_file in sorted(verdicts):
        if "__cat" not in spec_file:                        # skip any non-categorification key (e.g. schema)
            continue
        v = verdicts[spec_file]
        asserted = v.get("verdict", "")
        verdict, detail = CS.effective_verdict(v), v.get("detail", "")
        ring, cat = _ring_of(spec_file)
        rec = {"ring": ring, "cat": cat, "classifier": verdict}
        if verdict != asserted:
            rec["asserted_classifier"] = asserted
        rec.update(CS.explicit_profile_evidence(v))
        if verdict in _MODULAR:
            our_exact = _twist_fp_exact(v)
            our_numeric = _twist_fp(v)
            db_fps = _db_fps_for(ring, root, cache)
            if our_exact is None and our_numeric is None:
                rec["grade"] = "ERROR"
                rec["detail"] = "modular verdict but no structured twist fingerprint"
            elif db_fps["source_error"]:
                rec["grade"] = EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
                rec["detail"] = "external twist source could not be parsed"
                rec["roundtrip"] = {
                    "source_error": db_fps["source_error"],
                    "claim_scope": "external comparison unresolved; internal exact verdict unchanged",
                }
            elif db_fps["n_source_rows"] == 0:
                rec["grade"] = VERIFIED_NO_EXTERNAL_TWIST_DATA
                rec["roundtrip"] = {
                    "our_twist_fp_exact": (
                        [str(x) for x in our_exact] if our_exact is not None else None),
                    "our_twist_fp": (
                        list(our_numeric) if our_numeric is not None else None),
                    "n_external_twist_rows": 0,
                    "claim_scope": "no external T-fingerprint row to compare",
                }
            else:
                if our_exact is not None:
                    matched = our_exact in db_fps["exact_candidates"]
                    method = "exact equality to an admitted rational candidate from a finite-decimal T row"
                else:
                    matched = _match(our_numeric, db_fps["legacy_numeric"])
                    method = "legacy numeric T-multiset tolerance %g" % TOL
                if matched:
                    rec["grade"] = (
                        EXTERNAL_TWIST_CANDIDATE_MATCH if our_exact is not None
                        else LEGACY_NUMERIC_TWIST_MATCH)
                elif db_fps["unadmitted_rows"]:
                    rec["grade"] = EXTERNAL_TWIST_RECOGNITION_UNRESOLVED
                    rec["detail"] = (
                        "no admitted candidate matched, but unadmitted source rows "
                        "prevent a complete external comparison")
                else:
                    rec["grade"] = (
                        EXTERNAL_TWIST_CANDIDATE_MISMATCH if our_exact is not None
                        else LEGACY_NUMERIC_TWIST_MISMATCH)
                rec["roundtrip"] = {
                    "our_twist_fp_exact": (
                        [str(x) for x in our_exact] if our_exact is not None else None),
                    "our_twist_fp": (
                        list(our_numeric) if our_numeric is not None else None),
                    "matched": matched,
                    "n_external_twist_rows": db_fps["n_source_rows"],
                    "n_admitted_candidates": len(db_fps["exact_candidates"]),
                    "n_unadmitted_rows": len(db_fps["unadmitted_rows"]),
                    "via": method,
                    "claim_scope": "T-fingerprint corroboration only; no S or category-equivalence claim",
                    "external_source_identity": "UNPROVED_FROM_FINITE_DECIMALS",
                }
        else:
            rec["grade"] = _GRADE.get(verdict, "OTHER:" + verdict)
            if detail:
                rec["detail"] = detail[:120]
        out[spec_file] = rec
    return out


def summarize(out):
    """Print the closed-loop distribution; return the aggregate Counter."""
    agg = Counter(r["grade"] for r in out.values())
    print("External T-fingerprint calibration on %d categorifications "
          "(Julia classifier -> exact T -> admitted source candidates):"
          % len(out))
    for k, n in sorted(agg.items(), key=lambda kv: -kv[1]):
        print("  %-22s %d" % (k, n))
    conf = agg.get(EXTERNAL_TWIST_CANDIDATE_MATCH, 0)
    mismatch = agg.get(EXTERNAL_TWIST_CANDIDATE_MISMATCH, 0)
    print("  -> %d/%d current modular rows have an exact derived T fingerprint "
          "matching an admitted external rational candidate"
          % (conf, conf + mismatch))
    findings = [(f, r) for f, r in out.items()
                if r["grade"] == EXTERNAL_TWIST_CANDIDATE_MISMATCH]
    if findings:
        print("  !! %d exact-derived/external-candidate T mismatch FINDINGS:" % len(findings))
        for f, r in findings[:8]:
            print("     FINDING %-32s our_fp=%s (%d DB structures)"
                  % (f, r["roundtrip"]["our_twist_fp_exact"],
                     r["roundtrip"]["n_external_twist_rows"]))
    else:
        print("  -> 0 exact-derived/external-candidate T mismatches")
    return agg


def write_report(out, path):
    with open(path, "x") as fh:
        json.dump({"schema": "DBRoundtripJulia@v1",
                   "legacy_numeric_tolerance": TOL,
                   "evidence_boundary": {
                       "compared": "exact derived T fingerprint vs admitted rational candidates",
                       "not_proved": [
                           "external finite-decimal source identity",
                           "S-matrix equality",
                           "modular-data completeness",
                           "categorical equivalence",
                       ],
                   },
                   "results": out}, fh, indent=2)
    print("wrote", path)


if __name__ == "__main__":
    root = AW.corpus_dir()
    if not root:
        print("ANYONWIKI_DIR not set (local third-party oracle).")
        raise SystemExit(0)
    if len(sys.argv) < 2:
        print(__doc__.strip().splitlines()[-1])
        raise SystemExit(2)
    out = roundtrip(sys.argv[1], root)
    summarize(out)
    if len(sys.argv) > 2:
        write_report(out, sys.argv[2])
