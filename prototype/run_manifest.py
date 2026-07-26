#!/usr/bin/env python3
"""Acceptance manifest: run every designed example through its verifier rung and check
the expected outcome, then print a coverage table. One command, auditable coverage.

  python3 prototype/run_manifest.py

Covers the four R2 rungs (based-ring / pentagon / hexagon / modular), the negative and
input-failure cases, the out-of-scope UNSUPPORTED boundary (multiplicity N>1), and the
R3/R4/R5 generative self-tests (invoked by name). Exit 0 iff every case matches.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_based_ring as VBR          # noqa: E402
import verify_fusion_category as FC      # noqa: E402
import verify_braided as BR              # noqa: E402
import verify_modular as MOD             # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# (checker, fixture-path-relative-to-fixtures/, expected-outcome)
CASES = [
    # ---- R2 rung 0: based ring ----
    (VBR, "vec.json", "PROVED"), (VBR, "z3.json", "PROVED"),
    (VBR, "fibonacci.json", "PROVED"), (VBR, "ising.json", "PROVED"),
    (VBR, "vec_s3.json", "PROVED"), (VBR, "rank2_x2eq1p2x.json", "PROVED"),
    (VBR, "toric_code.json", "PROVED"),
    (VBR, "z3_assoc_broken.json", "DISPROVED"), (VBR, "z3_pairing_broken.json", "DISPROVED"),
    (VBR, "malformed_bad_label.json", "INPUT_INVALID"),
    (VBR, "incomplete_no_dual.json", "INPUT_INCOMPLETE"),
    # A based-ring envelope is not silently reinterpreted as an N+F presentation.
    (FC, "rank2_x2eq1p2x.json", "INPUT_INVALID"),
    # ---- registered N+F profile, but multiplicity N>1 is outside Python v1 ----
    (FC, "fusion_category/rank2_x2eq1p2x_unsupported.json", "UNSUPPORTED"),
    # ---- R2 rung 1: pentagon ----
    (FC, "fusion_category/fibonacci.json", "PROVED"), (FC, "fusion_category/semion.json", "PROVED"),
    (FC, "fusion_category/fibonacci_bad_F.json", "DISPROVED"),
    # ---- R2 rung 2: hexagon ----
    (BR, "braided/fibonacci.json", "PROVED"), (BR, "braided/ising.json", "PROVED"),
    (BR, "braided/semion.json", "PROVED"), (BR, "braided/toric_code.json", "PROVED"),
    (BR, "braided/rep_z2.json", "PROVED"), (BR, "braided/fibonacci_bad_R.json", "DISPROVED"),
    # ---- R2 rung 3: pseudo-unitary MTC (full unitarizability is separate) ----
    (MOD, "braided/fibonacci.json", "PROVED"), (MOD, "braided/ising.json", "PROVED"),
    (MOD, "braided/semion.json", "PROVED"), (MOD, "braided/toric_code.json", "PROVED"),
    (MOD, "braided/rep_z2.json", "NOT_MODULAR"),
]

SELF_TESTS = ["identity.py (R3)", "fusion_rings.py (L0)", "completeness.py (R4 pentagon)",
              "braid_completeness.py (R4 hexagon)", "characterize.py (R5 A+B+C)",
              "oracle.py (object-level oracle regression: c vs literature + Kac)",
              "discover.py 2 (end-to-end -> RSW rank-2)"]


def main():
    rung = {VBR: "R2:based-ring", FC: "R2:pentagon", BR: "R2:hexagon", MOD: "R2:modular"}
    n = ok = 0
    print("autoTQFT acceptance manifest\n" + "=" * 60)
    for mod, path, want in CASES:
        spec = json.load(open(os.path.join(HERE, "fixtures", path)))
        got = mod.check(spec)["outcome"]
        n += 1
        ok += got == want
        print("  %-13s %-34s %-16s %s" % (rung[mod], os.path.basename(path), got,
                                          "OK" if got == want else "MISMATCH -> want " + want))
    print("=" * 60)
    print("fixture cases: %d/%d match expected" % (ok, n))
    print("\ngenerative / R3-R4-R5 self-tests (run each directly):")
    for t in SELF_TESTS:
        print("  python3 prototype/%s" % t)
    return 0 if ok == n else 1


if __name__ == "__main__":
    raise SystemExit(main())
