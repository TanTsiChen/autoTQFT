"""Generate the Kac-computed reference test set (DEV-TIME; requires a LOCAL Kac via KAC_BIN).

Deterministically RE-COMPUTES -- with Bert Schellekens' Kac, an implementation independent of our
sympy pipeline -- the modular data (central charge + exact conformal weights -> twists) of the
low-rank WZW UMTCs, and writes it to `fixtures/kac_reference.json`.  This is how we recompute the
public / literature classification OURSELVES rather than trust it (reading a published table is a
common-mode risk).  The committed JSON (DATA, not the binary) is the reference the verified-local-DB
build and the verifier's oracle regression validate against.

  KAC_BIN=/path/to/kac python3 prototype/gen_kac_reference.py

Rather than a hand list, we SYSTEMATICALLY SWEEP the affine types x ranks x levels so that we
Kac-verify as many union elements as a single-factor WZW can reach.  We restrict to NON-degenerate
rank ranges (Kac aliases/degenerates the low-rank exceptional isomorphisms B_1, C_1=A_1, D_2=A_1^2,
D_3=A_3 -- it returned c=0 for D_3), VALIDATE every result (drop the trivial c=0/single-primary
artifact), keep only <= 9 primaries (the corpus rank bound), and dedup by the relabelling-invariant
modular fingerprint.  Products/cosets (needed for the remaining union elements) are a later step.

Kac is third-party software (NIKHEF), kept local and NOT redistributed with this repo.
"""
import json
import os
import sys
from fractions import Fraction

import sympy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kac_backend as KAC          # noqa: E402

# NON-degenerate (type -> rank range) for single-factor affine algebras (avoid Kac's low-rank aliases)
TYPES_RANKS = {
    "A": range(1, 9),      # SU(2)..SU(9)
    "B": range(2, 5),      # SO(5), SO(7), SO(9)          (B_1 degenerate)
    "C": range(2, 5),      # Sp(4), Sp(6), Sp(8)          (C_1 = A_1)
    "D": range(4, 6),      # SO(8), SO(10)                (D_2=A_1^2, D_3=A_3 -- Kac degenerates them)
    "G": [2], "F": [4], "E": [6, 7, 8],
}
LEVELS = range(1, 9)
MAX_PRIMARIES = 9          # match the corpus (ranks 1-9)

_NAMES = {("A", 1): "SU(2)", ("A", 2): "SU(3)", ("A", 3): "SU(4)", ("A", 4): "SU(5)",
          ("A", 5): "SU(6)", ("A", 6): "SU(7)", ("A", 7): "SU(8)", ("A", 8): "SU(9)",
          ("B", 2): "SO(5)", ("B", 3): "SO(7)", ("B", 4): "SO(9)",
          ("C", 2): "Sp(4)", ("C", 3): "Sp(6)", ("C", 4): "Sp(8)",
          ("D", 4): "SO(8)", ("D", 5): "SO(10)",
          ("G", 2): "(G2)", ("F", 4): "(F4)", ("E", 6): "(E6)", ("E", 7): "(E7)", ("E", 8): "(E8)"}


def _name(t, r, l):
    return "%s_%d" % (_NAMES.get((t, r), "%s%d" % (t, r)), l)


def _fingerprint(hs):
    """Relabelling-invariant modular key: sorted multiset of (h mod 1)."""
    return tuple(sorted(Fraction(int(sympy.Rational(h).p), int(sympy.Rational(h).q)) % 1 for h in hs))


def _valid(c, hs):
    """Reject Kac's degenerate/trivial artifact (c=0 single primary) and anything > MAX_PRIMARIES."""
    if c is None or hs is None:
        return False
    if len(hs) <= 1 and abs(c) < 1e-9:
        return False
    return len(hs) <= MAX_PRIMARIES


def main():
    if not KAC.available():
        print("Kac not available. Set KAC_BIN to your LOCAL Kac executable (it is not bundled).")
        return 2
    entries, seen = [], {}
    print("Sweeping WZW modular data with Kac (types x ranks x levels; <= %d primaries):" % MAX_PRIMARIES)
    for t, ranks in TYPES_RANKS.items():
        for r in ranks:
            for l in LEVELS:
                c, hs, qd = KAC.modular_data(t, r, l)
                if not _valid(c, hs):
                    continue
                fp = _fingerprint(hs)
                name = _name(t, r, l)
                if fp in seen:
                    seen[fp].append(name)              # record the coincidence, keep first
                    continue
                seen[fp] = [name]
                entries.append({"name": name, "wzw": [t, r, l], "central_charge": c,
                                "n_primaries": len(hs), "conformal_weights": [str(h) for h in hs],
                                "quantum_dims": [round(d, 9) for d in qd] if qd else None})
                print("  %-9s A=%s r=%d k=%d  c=%-8s %d prim  h=%s"
                      % (name, t, r, l, c, len(hs), [str(h) for h in hs]))
    # note the level-rank / isomorphism coincidences we collapsed (same fingerprint)
    coincidences = {entries_names[0]: entries_names[1:] for fp, entries_names in seen.items()
                    if len(entries_names) > 1}
    out = {
        "schema": "KacReference@v0",
        "generated_by": "Kac (Schellekens, NIKHEF) via KAC_BIN; run prototype/gen_kac_reference.py "
                        "locally -- the Kac binary is NOT redistributed with this repo",
        "note": "deterministic, independent recomputation of low-rank WZW UMTC modular data (NOT "
                "copied from a published table), by a systematic types x ranks x levels sweep. "
                "Conformal weights h are EXACT (rational); topological twists theta_a = exp(2 pi i h_a). "
                "Deduped by relabelling-invariant fingerprint; coincidences recorded.",
        "sweep": {"types_ranks": {k: list(v) for k, v in TYPES_RANKS.items()},
                  "levels": list(LEVELS), "max_primaries": MAX_PRIMARIES},
        "fingerprint_coincidences": coincidences,
        "entries": entries,
    }
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "kac_reference.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)
    print("wrote %d distinct WZW UMTCs (%d fingerprint coincidences collapsed) -> "
          "fixtures/kac_reference.json" % (len(entries), sum(len(v) for v in coincidences.values())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
