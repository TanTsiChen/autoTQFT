"""The full DB closed loop as ONE command (ADR 0010 D2 linchpin, Stage A).

  recognise DB F/R  ->  exact-verify + classify + DERIVE S/T (Julia/Hecke/Calcium)
  ->  round-trip the derived S/T against the DB's own listed S/T (AnyonWiki twistfactors).

This is the SHIPPED-F/R half: every AnyonWiki `NumericCategories` categorification in the rank range,
recognised exactly, verified through the modular axioms, then cross-checked against the DB oracle.  The
DB is a regression oracle, never a verification dependency -- a mismatch is a FINDING, not an error.

Stage B (the categorification SOLVER completing DB entries that ship NO F/R -- e.g. the object-level
`verified_local_db` rows that give S/T but not F/R) is the OTHER half, not run here; see STATUS.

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

    print("== Stage A closed loop, ranks %d-%d ==" % (lo, hi))
    DVJ.export_phase(lo, hi, work)                 # 1) recognise F/R exactly -> JSON specs
    DVJ.verify_phase(work, verdicts)               # 2) exact-verify + classify + derive S/T (Julia)
    out = RTJ.roundtrip(verdicts, root)            # 3) round-trip derived S/T vs the DB's own S/T
    print()
    RTJ.summarize(out)
    if len(sys.argv) > 3:
        RTJ.write_report(out, sys.argv[3])
