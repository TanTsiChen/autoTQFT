"""The shipped-F/R external-corpus calibration as ONE command.

  recognise external F/R -> exact-verify + classify + derive exact T phases
  -> compare the derived T multiset with admitted rational candidates proposed
     from AnyonWiki's finite-decimal `twistfactors` rows.

This is a calibration component of ADR 0010 D2, not the full closed loop: it
does not compare S, prove the external decimals' exact identity, resolve
source-object identity, or prove categorical equivalence. Every admitted
F/R candidate is checked internally; the external corpus is a regression
oracle, never a verification dependency. A mismatch is a finding to
investigate, not an automatic attribution of error.

Stage B (the categorification SOLVER completing DB entries that ship NO F/R -- e.g. the object-level
modular-signature rows that give S/T but not F/R) is a separate component, not run here. The full
D2 gate additionally requires lossless source enumeration and object-level mapping; see ROADMAP.

Usage:
  python3 db_closed_loop.py <lo-hi> <work_dir> [report.json]
    env: ANYONWIKI_DIR (corpus), JULIA_DEPOT_PATH + JULIA_VERIFY_PROJECT (the pinned Julia env)
"""
import os
import sys

import db_anyonwiki as AW
import db_roundtrip_julia as RTJ
import db_verify_julia as DVJ

if __name__ == "__main__":
    root = AW.corpus_dir()
    if not root:
        print("ANYONWIKI_DIR not set (local third-party corpus).")
        raise SystemExit(0)
    if len(sys.argv) < 3:
        print(__doc__.strip().splitlines()[-2].strip())
        raise SystemExit(2)
    lo, hi = (int(x) for x in sys.argv[1].split("-"))
    work = sys.argv[2]
    verdicts = os.path.join(work, "verdicts.json")

    print("== Shipped-F/R external T-fingerprint calibration, ranks %d-%d ==" % (lo, hi))
    DVJ.export_phase(lo, hi, work)                 # 1) recognise F/R exactly -> JSON specs
    DVJ.verify_phase(work, verdicts)               # 2) exact-verify + classify + derive T (Julia)
    out = RTJ.roundtrip(verdicts, root)            # 3) compare T with admitted external candidates
    print()
    RTJ.summarize(out)
    if len(sys.argv) > 3:
        RTJ.write_report(out, sys.argv[3])
