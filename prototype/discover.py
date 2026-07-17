"""End-to-end generative discovery loop L0 -> L1 -> L2 (ADR 0008 §3).

Given a rank (and multiplicity bound), run the whole object pipeline and emit the
catalog of every UMTC of that rank -- each checker-certified with its central charge,
and each layer certified COMPLETE (not merely "some found"):

  L0  enumerate every fusion ring of the rank            (`fusion_rings`, exhaustive)
  L1  categorify each -> every fusion category (F)        (`completeness`, Groebner 0-dim)
  L2  braid each -> every braiding; keep the modular ones (`braid_completeness`, 0-dim)

Each step is an untrusted solver whose proposals the exact checkers certify; L1 and L2
additionally carry a completeness certificate (a 0-dimensional Groebner basis, with an
optional Singular vdim cross-check at E3), so "these are ALL the UMTCs of this rank" is
a claim, not a hope. This is why the loop runs the completeness enumerators rather than
the plain `categorify`/`braid` solvers: on the harder rings sympy.solve can SILENTLY
return nothing where solutions exist (e.g. rank-3 Ising -- `categorify.solve` yields
UNRESOLVED while `completeness` finds all four), so completeness is a correctness
requirement, not a speed optimisation. Solved R-symbols are canonicalised to their
exact cyclotomic form (`numberfield.as_root_of_unity`) so the checkers verify them in
seconds rather than minutes.

Honesty: a ring whose pentagon/hexagon ideal the tooling cannot yet certify
0-dimensional (or cannot solve/enumerate) is reported UNRESOLVED and counted
separately -- never silently dropped or reported as "no UMTC". The rank is fully
classified (`complete`) only when every ring resolves.

Validation (rank 2): 2 fusion rings -> the 4 unitary rank-2 UMTCs (semion c=1,
anti-semion c=-1, Fibonacci c=14/5, Fibonacci-conjugate c=-14/5), reproducing the
Rowell-Stong-Wang classification; Yang-Lee (non-unitary) is correctly excluded by the
modular admissibility (out of the v1 unitary profile).
"""
import multiprocessing as mp

import fusion_rings as L0
import completeness as L1
import braid_completeness as L2
import identity as ID


def _fusion_key(spec):
    """A short, relabel-invariant fingerprint of the fusion ring (for display)."""
    return ID.canonical_form(spec)[1]


def _resolve_ring(ring):
    """Fully resolve one fusion ring: categorify (L1, complete) then braid each
    categorification (L2, complete), collecting the modular witnesses (UMTCs). Returns
    (entry, umtcs). Run in a child process by `discover` so a ring whose ideal is a
    Groebner frontier can be given a hard time budget without hanging the whole run."""
    cat = L1.enumerate_categorifications(ring)
    entry = {"fusion": _fusion_key(ring), "categorify": cat["outcome"],
             "categorify_rung": cat.get("rung"), "braidings": [],
             "n_categorifications": cat.get("n_categorifications", 0),
             "umtc_charges": [], "unresolved": cat["outcome"] == L1.UNRESOLVED}
    umtcs = []
    for f in cat.get("witnesses", []):
        fc = dict(ring)
        fc["f_symbols"] = f
        br = L2.enumerate_braidings(fc)
        entry["braidings"].append({"outcome": br["outcome"], "rung": br.get("rung"),
                                   "n_braidings": br.get("n_braidings", 0),
                                   "n_modular": br.get("n_modular", 0)})
        if br["outcome"] == L2.UNRESOLVED:
            entry["unresolved"] = True
        for w in br.get("witnesses", []):
            if not w["modular"]:
                continue
            spec = dict(fc)
            spec["r_symbols"] = w["r_symbols"]
            umtcs.append((entry["fusion"], w["central_charge_gauss"], spec))
            entry["umtc_charges"].append(w["central_charge_gauss"])
    return entry, umtcs


def _resolve_ring_child(ring, q):
    q.put(_resolve_ring(ring))


def discover(rank, mult_bound=1, time_budget=180):
    """Catalog every UMTC of `rank`. Each ring gets up to `time_budget` seconds of a
    child process; a ring that exceeds it (a genuine Groebner frontier) is reported
    UNRESOLVED and counted separately -- never silently dropped, never a hang. Set
    `time_budget=None` to run unbounded (in-process)."""
    rings = L0.enumerate_fusion_rings(rank, mult_bound)["rings"]
    entries = []
    umtcs = []                                          # (fusion_key, c, spec) per UMTC found
    n_unresolved = 0
    ctx = mp.get_context("fork")
    for ring in rings:
        if time_budget is None:
            entry, ring_umtcs = _resolve_ring(ring)
        else:
            q = ctx.Queue()
            p = ctx.Process(target=_resolve_ring_child, args=(ring, q))
            p.start()
            p.join(time_budget)
            if p.is_alive():                            # exceeded the budget: hard-kill, mark UNRESOLVED
                p.terminate()
                p.join()
                entry = {"fusion": _fusion_key(ring), "categorify": "UNRESOLVED (time budget)",
                         "categorify_rung": None, "braidings": [], "n_categorifications": 0,
                         "umtc_charges": [], "unresolved": True}
                ring_umtcs = []
            else:
                entry, ring_umtcs = q.get()
        umtcs.extend(ring_umtcs)
        n_unresolved += bool(entry["unresolved"])
        entries.append(entry)

    # dedup UMTCs by object identity (R3): same fusion ring AND same twists.
    distinct = []
    for fkey, c, spec in umtcs:
        if any(fkey == fk and ID.modular_equivalent(spec, s)["outcome"] == ID.MODULAR_EQUIVALENT
               for fk, s in distinct):
            continue
        distinct.append((fkey, spec))

    return {"rank": rank, "mult_bound": mult_bound,
            "n_fusion_rings": len(rings), "n_rings_unresolved": n_unresolved,
            "complete": n_unresolved == 0,
            "n_umtcs_found": len(umtcs), "n_umtcs_distinct": len(distinct), "entries": entries}


if __name__ == "__main__":
    import sys

    for rank in (int(a) for a in (sys.argv[1:] or ["2"])):
        cat = discover(rank)
        status = "COMPLETE" if cat["complete"] else "%d ring(s) UNRESOLVED" % cat["n_rings_unresolved"]
        print("rank %d: %d fusion rings -> %d UMTCs found (%d distinct up to identity)  [%s]"
              % (rank, cat["n_fusion_rings"], cat["n_umtcs_found"], cat["n_umtcs_distinct"], status))
        for e in cat["entries"]:
            tag = "UNRESOLVED" if e["unresolved"] else "%s (%d cat)" % (e["categorify"],
                                                                        e["n_categorifications"])
            print("    fusion %-10s %-22s UMTC c(Gauss)=%s"
                  % (e["fusion"][:10], tag, [str(c)[:16] for c in e["umtc_charges"]]))
