"""Generate the Kac-computed reference test set (DEV-TIME; requires a LOCAL Kac via KAC_BIN).

Deterministically RE-COMPUTES -- with Bert Schellekens' Kac, an implementation independent of
our sympy pipeline -- the modular data of known low-rank WZW UMTCs, and writes it to
`fixtures/kac_reference.json`. This is how we recompute the public / literature classification
OURSELVES rather than trust it (out of caution -- reading a published table is a common-mode
risk). The committed JSON (DATA, not the binary) is the reference the verifier's oracle
regression validates against. Re-run to reproduce / extend the catalogue.

  KAC_BIN=/path/to/kac python3 prototype/gen_kac_reference.py

Kac is third-party software (NIKHEF), kept local and NOT redistributed with this repo.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kac_backend as KAC          # noqa: E402

# Known low-rank WZW UMTCs to (re)compute: (name, affine type, rank, level).
CATALOGUE = [
    ("SU(2)_1", "A", 1, 1), ("SU(2)_2", "A", 1, 2), ("SU(2)_3", "A", 1, 3),
    ("SU(2)_4", "A", 1, 4), ("SU(3)_1", "A", 2, 1), ("SU(4)_1", "A", 3, 1),
    ("(G2)_1", "G", 2, 1), ("(F4)_1", "F", 4, 1),
    ("(E6)_1", "E", 6, 1), ("(E7)_1", "E", 7, 1), ("(E8)_1", "E", 8, 1),
]


def main():
    if not KAC.available():
        print("Kac not available. Set KAC_BIN to your LOCAL Kac executable (it is not bundled).")
        return 2
    entries = []
    print("Recomputing known low-rank WZW UMTC modular data with Kac:")
    for (name, t, r, l) in CATALOGUE:
        c = KAC.central_charge(t, r, l)
        hs = KAC.conformal_weights(t, r, l)
        if c is None or hs is None:
            print("  %-9s SKIP (Kac produced no data)" % name)
            continue
        entries.append({"name": name, "wzw": [t, r, l], "central_charge": c,
                        "n_primaries": len(hs), "conformal_weights": [str(h) for h in hs]})
        print("  %-9s A=%s r=%d k=%d  c=%-9s  %d primaries  h=%s"
              % (name, t, r, l, c, len(hs), [str(h) for h in hs]))
    out = {
        "schema": "KacReference@v0",
        "generated_by": "Kac (Schellekens, NIKHEF) via KAC_BIN; run prototype/gen_kac_reference.py "
                        "locally -- the Kac binary is NOT redistributed with this repo",
        "note": "deterministic, independent recomputation of known low-rank WZW UMTC modular data "
                "(NOT copied from a published table). Conformal weights h are EXACT (rational); the "
                "topological twists are theta_a = exp(2 pi i h_a). The verifier's oracle regression "
                "cross-checks our own exact (c, twists) against these.",
        "entries": entries,
    }
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "kac_reference.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)
    print("wrote %d entries -> fixtures/kac_reference.json" % len(entries))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
