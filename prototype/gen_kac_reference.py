"""Generate the Kac-computed reference test set (DEV-TIME; requires a LOCAL Kac via KAC_BIN).

Deterministically RE-COMPUTES -- with Bert Schellekens' Kac, an implementation independent of our
sympy pipeline -- the modular data (central charge + exact conformal weights -> twists) of the
low-rank WZW modular categories, and writes it to `fixtures/kac_reference.json`.  This is how we recompute the
public / literature classification OURSELVES rather than trust it (reading a published table is a
common-mode risk).  The committed JSON (DATA, not the binary) feeds the external modular-signature
index and the verifier's oracle regression. It is not an object-identity oracle or a verified
category database.

  KAC_BIN=/path/to/kac python3 prototype/gen_kac_reference.py
  python3 prototype/gen_kac_reference.py --upgrade-v0-in-place
      mechanically preserves the historical v0 rows while replacing only
      checked decimal central charges by exact affine-formula rationals.

Rather than a hand list, we SYSTEMATICALLY SWEEP the affine types x ranks x levels so that we
Kac-verify as many source-local objects as a single-factor WZW can reach.  We restrict to NON-degenerate
rank ranges (Kac aliases/degenerates the low-rank exceptional isomorphisms B_1, C_1=A_1, D_2=A_1^2,
D_3=A_3 -- it returned c=0 for D_3), VALIDATE every result (drop the trivial c=0/single-primary
artifact), and keep only <= 9 primaries (the declared comparison window).  Every finite sweep
point is retained in a source-enumeration manifest.  T-fingerprint coincidences are annotations:
they never deduplicate source objects or establish categorical identity.  Products/cosets are a
later step.

Kac is third-party software (NIKHEF), kept local and NOT redistributed with this repo.
"""
import argparse
import copy
import json
import os
import sys
import tempfile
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


def _lie_dimension_and_dual_coxeter(t, r):
    """Exact (dim g, h∨) for the simple Lie algebras in the released sweep."""
    if t == "A":
        return r * (r + 2), r + 1
    if t == "B":
        return r * (2 * r + 1), 2 * r - 1
    if t == "C":
        return r * (2 * r + 1), r + 1
    if t == "D":
        return r * (2 * r - 1), 2 * r - 2
    exceptional = {
        ("G", 2): (14, 4),
        ("F", 4): (52, 9),
        ("E", 6): (78, 12),
        ("E", 7): (133, 18),
        ("E", 8): (248, 30),
    }
    return exceptional[(t, r)]


def _central_charge_exact(t, r, level):
    """Affine central charge c = k dim(g)/(k+h∨), as an exact rational."""
    dim_g, h_dual = _lie_dimension_and_dual_coxeter(t, r)
    return Fraction(level * dim_g, level + h_dual)


def _name(t, r, l):
    return "%s_%d" % (_NAMES.get((t, r), "%s%d" % (t, r)), l)


def _fingerprint(hs):
    """Relabelling-invariant modular key: sorted multiset of (h mod 1)."""
    return tuple(sorted(Fraction(int(sympy.Rational(h).p), int(sympy.Rational(h).q)) % 1 for h in hs))


def _build_reference(
        modular_data=KAC.modular_data, types_ranks=TYPES_RANKS,
        levels=LEVELS, max_primaries=MAX_PRIMARIES, progress=None):
    """Build a losslessly enumerated finite Kac sweep without writing a file."""
    types_ranks = {
        key: tuple(ranks) for key, ranks in types_ranks.items()}
    levels = tuple(levels)
    entries = []
    by_fingerprint = {}
    source_enumeration = []
    failures = []
    for t, ranks in types_ranks.items():
        for r in ranks:
            for level in levels:
                name = _name(t, r, level)
                source_id = "KAC:%s" % name
                c, hs, qd = modular_data(t, r, level)
                row = {
                    "source_id": source_id,
                    "wzw": [t, r, level],
                }
                if c is None or hs is None:
                    row.update({
                        "status": "SOURCE_CALL_OR_PARSE_ERROR",
                        "has_c": c is not None,
                        "has_weights": hs is not None,
                        "has_quantum_dims": qd is not None,
                    })
                    source_enumeration.append(row)
                    failures.append(row)
                    continue
                if len(hs) <= 1 and abs(c) < 1e-9:
                    row.update({
                        "status": "EXCLUDED_DEGENERATE_SOURCE_ARTIFACT",
                        "n_primaries": len(hs),
                    })
                    source_enumeration.append(row)
                    continue

                c_exact = _central_charge_exact(t, r, level)
                if abs(c - float(c_exact)) > 1e-9:
                    row.update({
                        "status": "SOURCE_EXACT_FORMULA_MISMATCH",
                        "source_c": repr(c),
                        "exact_c": str(c_exact),
                    })
                    source_enumeration.append(row)
                    failures.append(row)
                    continue
                if len(hs) > max_primaries:
                    row.update({
                        "status": "OUTSIDE_DECLARED_RANK_WINDOW",
                        "n_primaries": len(hs),
                    })
                    source_enumeration.append(row)
                    continue
                if qd is None or len(qd) != len(hs):
                    row.update({
                        "status": "SOURCE_CALL_OR_PARSE_ERROR",
                        "n_primaries": len(hs),
                        "n_quantum_dims": (
                            None if qd is None else len(qd)),
                    })
                    source_enumeration.append(row)
                    failures.append(row)
                    continue

                fp = _fingerprint(hs)
                by_fingerprint.setdefault(fp, []).append(source_id)
                entry = {
                    "source_id": source_id,
                    "name": name,
                    "wzw": [t, r, level],
                    "central_charge": str(c_exact),
                    "n_primaries": len(hs),
                    "conformal_weights": [str(h) for h in hs],
                    "quantum_dims": [round(d, 9) for d in qd],
                }
                entries.append(entry)
                row.update({
                    "status": "ADMITTED",
                    "n_primaries": len(hs),
                })
                source_enumeration.append(row)
                if progress is not None:
                    progress(entry)

    if failures:
        sample = ", ".join(row["source_id"] for row in failures[:8])
        raise RuntimeError(
            "Kac sweep incomplete at %d source points (%s); "
            "reference artifact not written" % (len(failures), sample))

    coincidences = [
        {
            "twist_fingerprint": [str(h) for h in fp],
            "source_ids": ids,
            "claim_scope": (
                "T-signature coincidence only; no object identity or "
                "categorical equivalence claim"),
        }
        for fp, ids in sorted(
            by_fingerprint.items(),
            key=lambda item: (len(item[0]), item[0]))
        if len(ids) > 1
    ]
    counts = {
        status: sum(
            row["status"] == status for row in source_enumeration)
        for status in sorted({row["status"] for row in source_enumeration})
    }
    return {
        "schema": "KacReference@v1",
        "generated_by": (
            "Kac (Schellekens, NIKHEF) via KAC_BIN; run "
            "prototype/gen_kac_reference.py locally -- the Kac binary is "
            "not redistributed with this repository"),
        "note": (
            "Deterministic independent recomputation of a finite low-rank "
            "single-factor WZW source window. Conformal weights and the "
            "affine-formula central charge are exact rationals; the latter is "
            "checked against Kac's decimal output. Every sweep point is "
            "accounted for. Source-local objects are never deduplicated by a "
            "T fingerprint; coincidences are candidate-corroboration metadata "
            "only."),
        "sweep": {
            "types_ranks": {k: list(v) for k, v in types_ranks.items()},
            "levels": list(levels),
            "max_primaries": max_primaries,
            "n_source_points": len(source_enumeration),
            "counts": counts,
            "source_projection_complete": True,
        },
        "source_enumeration": source_enumeration,
        "twist_fingerprint_coincidences": coincidences,
        "entries": entries,
    }


def _upgrade_v0_document(document):
    """Replace v0 decimal central charges by checked exact affine values.

    This preserves the historical row set and schema; it is not a substitute
    for the lossless v1 source sweep.
    """
    if document.get("schema") != "KacReference@v0":
        raise ValueError("expected a historical KacReference@v0 document")
    upgraded = copy.deepcopy(document)
    entries = upgraded.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("KacReference@v0 entries must be a nonempty list")
    for index, entry in enumerate(entries):
        wzw = entry.get("wzw")
        if (not isinstance(wzw, list) or len(wzw) != 3 or
                not isinstance(wzw[0], str) or
                isinstance(wzw[1], bool) or
                isinstance(wzw[2], bool) or
                not isinstance(wzw[1], int) or
                not isinstance(wzw[2], int)):
            raise ValueError("invalid WZW coordinates at entry %d" % index)
        exact = _central_charge_exact(*wzw)
        recorded = entry.get("central_charge")
        try:
            if isinstance(recorded, str):
                recorded_value = Fraction(recorded)
                agrees = recorded_value == exact
            else:
                if isinstance(recorded, bool):
                    raise TypeError("boolean is not a central charge")
                agrees = abs(float(recorded) - float(exact)) <= 1e-9
        except (TypeError, ValueError, ZeroDivisionError):
            raise ValueError(
                "invalid historical central charge at entry %d" % index)
        if not agrees:
            raise ValueError(
                "historical central charge disagrees with affine formula "
                "at entry %d" % index)
        entry["central_charge"] = str(exact)
    upgraded["note"] = (
        "deterministic, independent recomputation of low-rank WZW modular "
        "data (NOT copied from a published table), by a systematic types x "
        "ranks x levels sweep. Conformal weights h and the affine-formula "
        "central charge c are exact rationals; c is checked against Kac's "
        "decimal output. Topological twists theta_a = exp(2 pi i h_a). "
        "Deduped by relabelling-invariant fingerprint; coincidences recorded. "
        "The reference corroborates exact verifier results; it does not by "
        "itself prove a compatible unitary structure.")
    return upgraded


def _write_json_atomic(path, document):
    fd, tmp = tempfile.mkstemp(
        prefix=".%s." % os.path.basename(path),
        suffix=".json",
        dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w") as fh:
            json.dump(document, fh, indent=2)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="generate or exactly upgrade the local Kac reference")
    parser.add_argument(
        "--upgrade-v0-in-place",
        action="store_true",
        help=("preserve the historical v0 row set while replacing decimal "
              "central charges by checked exact affine-formula rationals"))
    args = parser.parse_args(argv)
    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "fixtures", "kac_reference.json")

    if args.upgrade_v0_in_place:
        with open(path) as fh:
            historical = json.load(fh)
        _write_json_atomic(path, _upgrade_v0_document(historical))
        print("upgraded exact central charges in historical "
              "fixtures/kac_reference.json")
        return 0

    if not KAC.available():
        print("Kac not available. Set KAC_BIN to your LOCAL Kac executable (it is not bundled).")
        return 2
    print("Sweeping WZW modular data with Kac (types x ranks x levels; <= %d primaries):" % MAX_PRIMARIES)
    def progress(entry):
        t, r, level = entry["wzw"]
        print("  %-9s A=%s r=%d k=%d  c=%-8s %d prim  h=%s"
              % (entry["name"], t, r, level,
                 entry["central_charge"], entry["n_primaries"],
                 entry["conformal_weights"]))

    out = _build_reference(progress=progress)
    _write_json_atomic(path, out)
    print("wrote %d source-local WZW objects (%d T-signature collision groups) -> "
          "fixtures/kac_reference.json"
          % (len(out["entries"]),
             len(out["twist_fingerprint_coincidences"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
