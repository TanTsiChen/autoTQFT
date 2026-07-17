"""L0 -- enumerate fusion rings (the coarsest generative layer, ADR 0008 §3).

The first genuinely generative step of the search: from integer constraints alone,
produce every fusion ring (based ring) of a given rank within a multiplicity bound,
deduped up to fusion-ring isomorphism. This is where *new* fusion rings first appear
-- categorify (L1) and the rest build on a *given* ring.

Method (exact, complete within the bound): enumerate candidate integer tables, keep
the ones the exact based-ring checker (`verify_based_ring`) proves are fusion rings,
and dedup by a fusion-ring canonical form (`identity.canonical_form`, R3a). Two
reductions cut the raw search enormously and losslessly:
  - the unit rows/cols and the c=0 entries are fixed by the unit and duality axioms,
    so only N^c_{ab} with a,b,c non-unit is free, indexed by the chosen dual involution;
  - the Frobenius relations (N[a,b,c] = N[b*,a*,c*] = N[a*,c,b] = N[c,b*,a], which the
    checker enforces) hold for every fusion ring, so N is constant on their orbits --
    one free variable per orbit.
Bounded => finite => exhaustive => COMPLETE for (rank, m): an R4-style completeness
by exhaustion.

Blocker (recorded, not hidden): this is still brute over the orbit assignments
(sum over dual involutions of 2^{#orbits}); it clears rank <= 4 fast but the
assignment count walls at rank ~5. Reaching rank >= 5 needs **associativity
forward-checking** during a backtracking assignment (prune partial tables that
already violate associativity), which is the next increment.

Validation: reproduces AnyonWiki's multiplicity-free fusion-ring lists exactly at
rank 1/2/3/4 = 1/2/4/10 (Vec; Z2, Fib; Ising, Rep(S3), PSU(2)5, Z3; and the ten
rank-4 rings Z2xZ2, SU(2)3, Rep(D5), PSU(2)6, FibxFib, PSU(2)7, Z4, TY(Z3),
Fib(Z3), Pseudo-PSU(2)6).
"""
import itertools

import verify_based_ring as VBR
import identity as ID

PROFILE = "FusionRingEnumeration@v0-draft"

COMPLETE = "COMPLETE"
UNSUPPORTED = "UNSUPPORTED"

_ASSIGNMENT_CAP = 1 << 17               # brute wall; above this, backtracking is owed


def _involutions(items):
    """Every involution (self-pairing allowed) on `items`, as a dict."""
    items = list(items)
    out = []

    def rec(rem, cur):
        if not rem:
            out.append(dict(cur))
            return
        x, rest = rem[0], rem[1:]
        cur[x] = x
        rec(rest, cur)
        del cur[x]
        for i, y in enumerate(rest):
            cur[x] = y
            cur[y] = x
            rec(rest[:i] + rest[i + 1:], cur)
            del cur[x]
            del cur[y]

    rec(items, {})
    return out


def _frobenius_orbits(non, dual):
    """Partition the non-unit triples into Frobenius orbits (N is constant on each)."""
    triples = [(a, b, c) for a in non for b in non for c in non]
    universe = set(triples)
    seen, orbits = set(), []

    def gens(t):
        a, b, c = t
        return [(dual[b], dual[a], dual[c]), (dual[a], c, b), (c, dual[b], a)]

    for t in triples:
        if t in seen:
            continue
        orbit, stack = set(), [t]
        while stack:
            u = stack.pop()
            if u in orbit:
                continue
            orbit.add(u)
            for v in gens(u):
                if v in universe and v not in orbit:
                    stack.append(v)
        seen |= orbit
        orbits.append(sorted(orbit))
    return orbits


def _spec(labels, dual, N):
    return {"schema_version": "BasedRingPresentationSpec@v1",
            "convention_version": "autotqft-basedring-conventions@v0-draft",
            "basis_labels": labels, "unit_label": "0", "dual": dual,
            "fusion_coefficients": [{"a": a, "b": b, "c": c, "n": n}
                                    for (a, b, c), n in N.items()]}


def enumerate_fusion_rings(rank, mult_bound=1):
    """Every fusion ring of the given rank with N <= mult_bound, up to fusion-ring
    isomorphism. Returns the deduped list of based-ring specs and a completeness grade."""
    labels = [str(i) for i in range(rank)]
    non = labels[1:]

    plan = [(dual, _frobenius_orbits(non, dual))
            for dual in ({"0": "0", **inv} for inv in _involutions(non))]
    assignments = sum((mult_bound + 1) ** len(orbs) for _dual, orbs in plan)
    if assignments > _ASSIGNMENT_CAP:
        return {"outcome": UNSUPPORTED, "profile": PROFILE,
                "detail": "orbit-assignment space %d exceeds the brute cap; rank>=5 needs "
                          "associativity forward-checking" % assignments,
                "blocker": {"capability": "associativity forward-checking backtracking",
                            "detail": "brute over Frobenius-orbit assignments walls at rank ~5"}}

    seen, keys = [], set()
    for dual, orbs in plan:
        for vals in itertools.product(range(mult_bound + 1), repeat=len(orbs)):
            N = {}
            for a in labels:                            # unit axiom
                N[("0", a, a)] = 1
                N[(a, "0", a)] = 1
            for a in non:                               # duality-fixed c=0 entries
                N[(a, dual[a], "0")] = 1
            for orb, v in zip(orbs, vals):
                if v:
                    for (a, b, c) in orb:
                        N[(a, b, c)] = v
            spec = _spec(labels, dual, N)
            if VBR.check(spec)["outcome"] != VBR.PROVED:
                continue
            key = ID.canonical_form(spec)[1]             # dedup by fusion-ring canonical form
            if key in keys:
                continue
            keys.add(key)
            seen.append(spec)

    return {"outcome": COMPLETE, "profile": PROFILE, "rank": rank, "mult_bound": mult_bound,
            "n_fusion_rings": len(seen), "rings": seen,
            "detail": "exhaustive over N<=%d (unit/duality fixed, Frobenius orbits reduced), "
                      "checker-verified, deduped up to isomorphism -- complete for "
                      "(rank=%d, mult<=%d)" % (mult_bound, rank, mult_bound),
            "trust_basis": "exhaustive integer enumeration + verify_based_ring + R3a canonical form"}


if __name__ == "__main__":
    # AnyonWiki multiplicity-free fusion-ring lists (regression oracle, non-authoritative):
    #   rank 1/2/3/4 = 1/2/4/10 (verified against the explicit AnyonWiki lists).
    expected = {1: 1, 2: 2, 3: 4, 4: 10}
    print("L0 fusion-ring enumeration (m=1); AnyonWiki counts in [ ]:")
    for r in (1, 2, 3, 4):
        res = enumerate_fusion_rings(r, mult_bound=1)
        k = res.get("n_fusion_rings")
        ok = "OK" if (res["outcome"] == COMPLETE and k == expected[r]) else "MISMATCH"
        print("  rank %d -> %s fusion rings  [%s exp %d]" % (r, k, ok, expected[r]))
        assert res["outcome"] == COMPLETE and k == expected[r], (r, k, res["outcome"])

    print("all L0 self-tests passed (reproduces AnyonWiki rank 1-4)")
