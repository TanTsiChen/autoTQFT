"""L0 -- enumerate fusion rings (the coarsest generative layer, ADR 0008 §3).

The first genuinely generative step of the search: from integer constraints alone,
produce every fusion ring (based ring) of a given rank within a multiplicity bound,
deduped up to fusion-ring isomorphism. This is where *new* fusion rings first
appear -- categorify (L1) and the rest build on a *given* ring.

Method (v0, exact and complete within the bound, but brute): enumerate every
non-negative integer table N^c_{ab} with the unit rows/cols fixed and every other
entry in {0..m}, keep the ones the exact based-ring checker (`verify_based_ring`)
proves are fusion rings, and dedup by fusion-ring isomorphism (`identity`, R3a).
Bounded => finite => exhaustive => COMPLETE for (rank, m) -- an R4-style completeness
by exhaustion.

Blocker (recorded, not hidden): the brute enumeration is m^{((r-1)^2 * r)} and does
not scale past rank ~3 (rank 4, m=1 is 2^36). Reaching rank >=4 -- and the
"reproduce AnyonWiki low-rank" milestone above rank 3 -- needs a BACKTRACKING
enumerator with incremental associativity/duality pruning (future work).

Validation: reproduces AnyonWiki's multiplicity-free fusion-ring counts exactly at
rank 1/2/3 = 1/2/4 (Vec; Z2 & Fibonacci; Ising, Rep(D3)=Rep(S3), PSU(2)_5, Z3).
"""
import itertools

import verify_based_ring as VBR
import identity as ID

PROFILE = "FusionRingEnumeration@v0-draft"

COMPLETE = "COMPLETE"
UNSUPPORTED = "UNSUPPORTED"


def _spec(rank, N):
    labels = [str(i) for i in range(rank)]
    dual = {}
    for a in labels:
        dual[a] = next((b for b in labels if N.get((a, b, "0"), 0) == 1), a)
    return {"schema_version": "BasedRingPresentationSpec@v1",
            "convention_version": "autotqft-basedring-conventions@v0-draft",
            "basis_labels": labels, "unit_label": "0", "dual": dual,
            "fusion_coefficients": [{"a": a, "b": b, "c": c, "n": n}
                                    for (a, b, c), n in N.items()]}


def enumerate_fusion_rings(rank, mult_bound=1):
    """Every fusion ring of the given rank with N <= mult_bound, up to fusion-ring
    isomorphism. Returns a dict with the deduped list of based-ring specs and the
    completeness grade."""
    labels = [str(i) for i in range(rank)]
    non = labels[1:]
    # free entries: N^c_{ab} for a,b non-unit, c any label. Unit rows/cols are fixed
    # by the unit axiom, so they are not enumerated.
    free = [(a, b, c) for a in non for b in non for c in labels]
    n_states = (mult_bound + 1) ** len(free)
    # brute enumeration only; guard against the combinatorial wall.
    if n_states > 2 ** 22:
        return {"outcome": UNSUPPORTED, "profile": PROFILE,
                "detail": "brute enumeration space %d exceeds the v0 bound; rank>=4 "
                          "needs the backtracking enumerator" % n_states,
                "blocker": {"capability": "backtracking fusion-ring enumerator",
                            "detail": "brute is m^((r-1)^2*r); rank>=4 (m=1) is 2^36"}}

    seen = []
    for vals in itertools.product(range(mult_bound + 1), repeat=len(free)):
        N = {}
        for a in labels:                                # unit axiom
            N[("0", a, a)] = 1
            N[(a, "0", a)] = 1
        for (a, b, c), v in zip(free, vals):
            if v:
                N[(a, b, c)] = v
        spec = _spec(rank, N)
        if VBR.check(spec)["outcome"] != VBR.PROVED:
            continue
        if any(ID.isomorphisms(spec, s) for s in seen):  # dedup by fusion-ring iso (R3a)
            continue
        seen.append(spec)

    return {"outcome": COMPLETE, "profile": PROFILE, "rank": rank, "mult_bound": mult_bound,
            "n_fusion_rings": len(seen), "rings": seen,
            "detail": "exhaustive over N<=%d, checker-verified, deduped up to fusion-ring "
                      "isomorphism -- complete for (rank=%d, mult<=%d)" % (mult_bound, rank, mult_bound),
            "trust_basis": "exhaustive integer enumeration + verify_based_ring + R3a dedup"}


if __name__ == "__main__":
    # AnyonWiki multiplicity-free fusion-ring counts (regression oracle, non-authoritative):
    #   rank 1: 1 (Vec); rank 2: 2 (Z2, Fibonacci); rank 3: 4 (Ising, Rep(D3), PSU(2)_5, Z3).
    expected = {1: 1, 2: 2, 3: 4}
    print("L0 fusion-ring enumeration (m=1); AnyonWiki counts in [ ]:")
    for r in (1, 2, 3):
        res = enumerate_fusion_rings(r, mult_bound=1)
        k = res["n_fusion_rings"]
        ok = "OK" if k == expected[r] else "MISMATCH"
        print("  rank %d -> %d fusion rings  [%s exp %d]" % (r, k, ok, expected[r]))
        assert res["outcome"] == COMPLETE and k == expected[r], (r, k)

    print("all L0 self-tests passed (reproduces AnyonWiki rank 1-3)")
