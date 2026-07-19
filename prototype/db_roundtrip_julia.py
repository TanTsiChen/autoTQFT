"""Closed-loop round-trip on the DB -- the JULIA-engine tier (ADR 0010 D2 linchpin / ADR 0011).

The sympy-engine round-trip (`verify_db_roundtrip.py`) stalls on high-degree number fields (its
`CAT_BUDGET` TIMEOUT).  This driver runs the SAME closed loop on the exact Julia/Hecke/Calcium
classifier, which verifies all rank-1..5 categorifications with 0 ERROR:

    recognise F/R  ->  exact-verify (N,F,R)  ->  classify + DERIVE S/T (the twist multiset)
    ->  require the derived twists to REPRODUCE one of the DB's own listed modular structures
        (AnyonWiki `FusionRings/<ring>/twistfactors`).

It reads the classifier's `verdicts.json` (`verdicts@v1`: `verify_batch.jl` emits `twist_h` as a
STRUCTURED array field per braided object, ADR 0012) and grades each categorification.  This is the
TEST tier: a numeric twist-multiset
match (tolerance `TOL`), the same tier as `verify_db_roundtrip`; the CERTIFICATE tier (exact S/T
equality) follows the exact recognition of the DB's own S/T.

The DB is a regression ORACLE here, never a verification dependency: a mismatch is a FINDING to
investigate (our exact derivation vs the DB's numeric listing), not an error in either direction.

Per-cat grade (the classifier tag + a `roundtrip` evidence field):
  ROUNDTRIP_CONFIRMED   modular (UMTC / MTC_nonunitary) AND derived twists match a DB structure
  NONUNITARY_BEYOND_DB  a non-unitary MTC whose twists don't match -> EXPECTED: AnyonWiki's
                        twistfactors list only unitary/pseudo-unitary modular data, so our exact
                        non-unitary Galois-conjugate derivation (e.g. Yang-Lee h=4/5) is beyond it
  VERIFIED_NO_DB_MATCH  a UNITARY modular object with NO DB match -> a genuine FINDING to investigate
  VERIFIED_NO_DB_DATA   modular but the ring lists no modular data -> our derivation exceeds the DB
  NOT_MODULAR           classified below modular (symmetric / pre-modular) -> no S/T to round-trip
  NOT_BRAIDED           classified as fusion-only -> no braiding, no twist
  REJECTED              DISPROVED (inconsistent) / non-ribbon -> a correct rejection, not a failure
  UNRECOGNISED          an F/R value could not be recognised exactly (INPUT_INCOMPLETE)
  MULTIPLICITY          matrix-valued R (UNSUPPORTED, multiplicity > 1)
  ERROR / UNRESOLVED    the classifier ERROR'd / returned UNRESOLVED

Usage: python3 db_roundtrip_julia.py <verdicts.json> [out.json]     (env: ANYONWIKI_DIR)
"""
import json
import os
import re
import sys
from collections import Counter, OrderedDict

import db_anyonwiki as AW
import verify_db_roundtrip as RT

TOL = 1e-4                                                   # < min gap between distinct p/q twists (q<=60)
_TWH = re.compile(r"twist_h=\[([^\]]*)\]")

# classifier verdict -> round-trip grade (for the non-modular tiers; modular tiers are graded by match)
_MODULAR = {"UMTC", "MTC_nonunitary"}
_GRADE = {
    "premodular": "NOT_MODULAR", "symmetric": "NOT_MODULAR",
    "premodular_nonunitary": "NOT_MODULAR", "symmetric_nonunitary": "NOT_MODULAR",
    "fusion": "NOT_BRAIDED", "fusion_nonunitary": "NOT_BRAIDED",
    "INPUT_INCOMPLETE": "UNRECOGNISED", "UNSUPPORTED": "MULTIPLICITY",
    "DISPROVED": "REJECTED", "braided_nonribbon": "REJECTED",
    "ERROR": "ERROR", "UNRESOLVED": "UNRESOLVED",
}


def _canon(hs):
    """Canonical twist fingerprint: sorted multiset of h mod 1 (6-digit), mod-1 wrap 1.0 -> 0.0."""
    out = []
    for h in hs:
        v = round(float(h) % 1.0, 6)
        if abs(v - 1.0) < 1e-9:                             # 0.9999997 -> round 1.0 -> 0.0
            v = 0.0
        out.append(round(v, 6))
    return tuple(sorted(out))


def _parse_twist_h(detail):
    m = _TWH.search(detail or "")
    if not m or not m.group(1).strip():
        return None
    return _canon(float(x) for x in m.group(1).split(","))


def _twist_fp(v):
    """The derived twist fingerprint from the STRUCTURED verdict field `twist_h` (ADR 0012: the
    Julia->Python boundary is structured data, not a prose string to re-parse).  The regex over
    `detail` is a fallback for legacy pre-`verdicts@v1` files only."""
    tw = v.get("twist_h")
    if tw is not None:
        return _canon(tw) if tw else None
    return _parse_twist_h(v.get("detail", ""))


def _match(our, db_fps):
    """`our` (a canon tuple) matches a DB fingerprint if same length and all sorted pairs within TOL."""
    for fp in db_fps:
        cand = _canon(fp)
        if len(cand) == len(our) and all(abs(a - b) < TOL for a, b in zip(our, cand)):
            return True
    return False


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
        fps = RT._db_structures(AW.parse_ring(frdir))
    except Exception:                                       # noqa: BLE001  (missing/odd ring -> no oracle)
        fps = []
    cache[ring] = fps
    return fps


def roundtrip(verdicts_path, root):
    verdicts = json.load(open(verdicts_path))
    verdicts = verdicts.get("results", verdicts)            # verdicts@v1 envelope (or a legacy flat dict)
    cache = {}
    out = OrderedDict()
    for spec_file in sorted(verdicts):
        if "__cat" not in spec_file:                        # skip any non-categorification key (e.g. schema)
            continue
        v = verdicts[spec_file]
        verdict, detail = v.get("verdict", ""), v.get("detail", "")
        ring, cat = _ring_of(spec_file)
        rec = {"ring": ring, "cat": cat, "classifier": verdict}
        if verdict in _MODULAR:
            our = _twist_fp(v)
            db_fps = _db_fps_for(ring, root, cache)
            if our is None:
                rec["grade"] = "ERROR"
                rec["detail"] = "modular verdict but no twist_h field (verdicts@v1 contract violated)"
            elif not db_fps:
                rec["grade"] = "VERIFIED_NO_DB_DATA"
                rec["roundtrip"] = {"our_twist_fp": list(our), "n_db_structures": 0}
            else:
                matched = _match(our, db_fps)
                if matched:
                    rec["grade"] = "ROUNDTRIP_CONFIRMED"
                elif verdict == "MTC_nonunitary":            # DB lists only unitary modular data
                    rec["grade"] = "NONUNITARY_BEYOND_DB"
                else:                                        # a UNITARY object the DB doesn't list -> real finding
                    rec["grade"] = "VERIFIED_NO_DB_MATCH"
                rec["roundtrip"] = {"our_twist_fp": list(our), "matched": matched,
                                    "n_db_structures": len(db_fps),
                                    "via": "twist-multiset (h mod 1, numeric tol=%g) vs the ring's own DB S/T" % TOL}
        else:
            rec["grade"] = _GRADE.get(verdict, "OTHER:" + verdict)
            if detail:
                rec["detail"] = detail[:120]
        out[spec_file] = rec
    return out


def summarize(out):
    """Print the closed-loop distribution; return the aggregate Counter."""
    agg = Counter(r["grade"] for r in out.values())
    print("Closed-loop round-trip on %d categorifications (Julia classifier -> derive S/T -> match DB):"
          % len(out))
    for k, n in sorted(agg.items(), key=lambda kv: -kv[1]):
        print("  %-22s %d" % (k, n))
    conf = agg.get("ROUNDTRIP_CONFIRMED", 0)
    beyond = agg.get("NONUNITARY_BEYOND_DB", 0)
    print("  -> %d/%d UNITARY modular categorifications round-trip CONFIRMED against the DB's own S/T"
          % (conf, conf + agg.get("VERIFIED_NO_DB_MATCH", 0)))
    print("  -> %d additional NON-UNITARY modular structures derived beyond the DB (it lists only unitary data)"
          % beyond)
    findings = [(f, r) for f, r in out.items() if r["grade"] == "VERIFIED_NO_DB_MATCH"]
    if findings:
        print("  !! %d UNITARY no-DB-match FINDINGS (investigate: our derivation vs the DB):" % len(findings))
        for f, r in findings[:8]:
            print("     FINDING %-32s our_fp=%s (%d DB structures)"
                  % (f, r["roundtrip"]["our_twist_fp"], r["roundtrip"]["n_db_structures"]))
    else:
        print("  -> 0 unitary no-DB-match findings (no contradiction: every unitary object matched)")
    return agg


def write_report(out, path):
    with open(path, "w") as fh:
        json.dump({"schema": "DBRoundtripJulia@v0", "tol": TOL, "results": out}, fh, indent=2)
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
