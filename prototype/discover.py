"""End-to-end generative discovery loop L0 -> L1 -> L2 (ADR 0008 §3).

Given a rank (and multiplicity bound), run the whole object pipeline and emit the
catalog of every UMTC of that rank, each checker-certified with its central charge:

  L0  enumerate every fusion ring of the rank (`fusion_rings`)
  L1  categorify each -> every fusion category, F-symbols (`categorify`)
  L2  braid each -> every braiding; keep the modular ones = UMTCs (`braid` + verify_modular)

Every step is an untrusted solver whose proposal the exact checkers certify; the
UMTCs are then deduped by object identity (R3, `identity.modular_equivalent` --
same fusion ring + same twists). This is a single "give a rank, get all its UMTCs".

Validation (rank 2): 2 fusion rings -> the 4 unitary rank-2 UMTCs -- semion (c=1),
anti-semion (c=-1), Fibonacci (c=14/5), Fibonacci-conjugate (c=-14/5) -- reproducing
the Rowell-Stong-Wang rank-2 classification. Yang-Lee (Fibonacci fusion, non-unitary)
is correctly excluded: it is out of the v1 unitary scope, so verify_modular's
admissibility rejects it -- the profile boundary working as designed, not a gap.

Scaling: L1/L2 use sympy.solve, which is slow on the more complex rings (rank >= 3,
e.g. PSU(2)_5), so the default demo is rank 2. Faster/complete L1/L2 (Groebner via
`completeness`, the Singular backend, and an L2 completeness pass) is future work.
"""
import fusion_rings as L0
import categorify as L1
import braid as L2
import identity as ID


def _fusion_key(spec):
    """A short, relabel-invariant fingerprint of the fusion ring (for display)."""
    return ID.canonical_form(spec)[1]


def discover(rank, mult_bound=1):
    rings = L0.enumerate_fusion_rings(rank, mult_bound)["rings"]
    entries = []
    umtcs = []                                          # (fusion_key, c, spec) for every UMTC found
    for ring in rings:
        cat = L1.solve(ring)
        entry = {"fusion": _fusion_key(ring), "categorify": cat["outcome"],
                 "n_categorifications": cat.get("n_solutions", 0), "umtc_charges": []}
        for f in cat.get("witnesses", []):
            fc = dict(ring)
            fc["f_symbols"] = f
            br = L2.solve(fc)
            for w in br.get("witnesses", []):
                if not w["modular"]:
                    continue
                spec = dict(fc)
                spec["r_symbols"] = w["r_symbols"]
                umtcs.append((entry["fusion"], w["central_charge_gauss"], spec))
                entry["umtc_charges"].append(w["central_charge_gauss"])
        entries.append(entry)

    # dedup UMTCs by object identity (R3): same fusion ring AND same twists.
    distinct = []
    for fkey, c, spec in umtcs:
        if any(fkey == fk and ID.modular_equivalent(spec, s)["outcome"] == ID.MODULAR_EQUIVALENT
               for fk, s in distinct):
            continue
        distinct.append((fkey, spec))

    return {"rank": rank, "mult_bound": mult_bound,
            "n_fusion_rings": len(rings), "n_umtcs_found": len(umtcs),
            "n_umtcs_distinct": len(distinct), "entries": entries}


if __name__ == "__main__":
    import sys

    for rank in (int(a) for a in (sys.argv[1:] or ["2"])):   # rank >= 3: slow (L1/L2 solve)
        cat = discover(rank)
        print("rank %d: %d fusion rings -> %d UMTCs found (%d distinct up to identity)"
              % (rank, cat["n_fusion_rings"], cat["n_umtcs_found"], cat["n_umtcs_distinct"]))
        for e in cat["entries"]:
            if e["umtc_charges"]:
                print("    fusion %-8s categorifications=%s  UMTC c(Gauss)=%s"
                      % (e["fusion"][:8], e["n_categorifications"],
                         [str(c)[:16] for c in e["umtc_charges"]]))
