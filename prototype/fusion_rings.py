"""L0 -- enumerate fusion rings (the coarsest generative layer, ADR 0008 §3).

The first genuinely generative step of the search: from integer constraints alone,
produce every fusion ring (based ring) of a given rank within a multiplicity bound,
deduped up to fusion-ring isomorphism. This is where *new* fusion rings first appear
-- categorify (L1) and the rest build on a *given* ring.

Method (exact, complete within the bound):
  - one dual involution per cycle type suffices up to unit-preserving relabeling;
    its number of transpositions determines that type, and relabeling preserves
    the multiplicity bound and every equation;
  - the unit rows/cols and the c=0 entries are fixed by the unit and duality axioms,
    so only N^c_{ab} with a,b,c non-unit is free, indexed by the chosen dual involution;
  - the Frobenius relations (N[a,b,c] = N[b*,a*,c*] = N[a*,c,b] = N[c,b*,a], which the
    checker enforces for every fusion ring) hold identically, so N is constant on their
    orbits -- one free variable per orbit;
  - the free orbits are assigned by BACKTRACKING with associativity FORWARD-CHECKING:
    each associativity equation is checked exactly once, at the moment its last
    dependency orbit is assigned (equations grouped by max dependency index), so a
    partial table that already breaks associativity is pruned immediately;
  - each surviving full table is certified by the exact `verify_based_ring` (the
    backtracking is an untrusted solver; the checker is the trust anchor) and deduped
    by the current exact based-ring canonical form.
Bounded => finite => exhaustive => COMPLETE for (rank, m): an R4-style completeness.

Complete regression windows have counts 1/2/4/10/16/39 for ranks 1..6 at
multiplicity bound one, and 1/3/7/27 for ranks 1..4 at bound two. These are
based-ring results, not F/R completions. Larger windows still need their own
whole-run qualification and cost measurement; no frontier is inferred here.
"""
import collections
from functools import reduce
from itertools import product
from math import gcd
import sys

from autotqft.verification import based_ring as VBR
from autotqft.evidence import exact_json as CI
from autotqft.identity import spine as SPINE

PROFILE = "FusionRingEnumeration@v0-draft"

COMPLETE = "COMPLETE"


def _dual_representatives(items):
    """One involution of each cycle type, in the old first-occurrence order.

    Every dual consists of fixed points and disjoint transpositions. Relabel
    those cycles to this representative, transporting the complete N tensor.
    Unit, Frobenius, associativity and the multiplicity bound are invariant,
    so all other labelled duals contribute only already enumerated ring classes.
    """
    items = list(items)
    for pairs in range(len(items)//2+1):
        dual = dict(zip(items, items))
        for position in range(len(items)-2*pairs, len(items), 2):
            a, b = items[position:position+2]
            dual[a], dual[b] = b, a
        yield dual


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


def _associativity_polynomials(labels, dual, orbit_of, bound):
    """Normalize every integer associativity equation, retaining its coordinate.

    Unit/duality coefficients are constants; other cells are Frobenius-orbit
    variables. Combine identical monomials and divide only by a nonzero integer
    common factor, never by a variable. For bound one only, x²=x is exact on
    every admissible assignment. A zero polynomial is an identity, not an
    omitted equation. Larger bounds retain the quadratic terms unchanged.
    """
    def cell(a, b, c):
        if a == "0":
            return () if b == c else None
        if b == "0":
            return () if a == c else None
        if c == "0":
            return () if b == dual[a] else None
        return (orbit_of[a, b, c],)

    for a, b, c, d in product(labels, repeat=4):
        coefficients = collections.Counter()
        for e in labels:
            for sign, left, right in (
                    (1, cell(a, b, e), cell(e, c, d)),
                    (-1, cell(b, c, e), cell(a, e, d))):
                if left is None or right is None:
                    continue
                monomial = tuple(sorted(left + right))
                if bound == 1 and len(monomial) == 2 and monomial[0] == monomial[1]:
                    monomial = monomial[:1]
                coefficients[monomial] += sign
        terms = sorted((m, k) for m, k in coefficients.items() if k)
        divisor = reduce(gcd, (abs(k) for _, k in terms), 0)
        if terms and terms[0][1] < 0:
            divisor = -divisor
        yield (a, b, c, d), tuple((m, k // divisor) for m, k in terms)


def _candidates_for_dual(
        labels, non, dual, fusion_multiplicity_upper_bound):
    """Backtrack over the Frobenius-orbit values for a fixed dual involution,
    forward-checking associativity, yielding every full table that satisfies it."""
    orbs = _frobenius_orbits(non, dual)
    orbit_of = {t: i for i, orb in enumerate(orbs) for t in orb}
    n_orb = len(orbs)
    # The last entry is a constant one, not an additional search variable.
    av = [None] * n_orb + [1]
    by_maxdep = collections.defaultdict(list)
    seen = set()
    for _, polynomial in _associativity_polynomials(
            labels, dual, orbit_of, fusion_multiplicity_upper_bound):
        if not polynomial or polynomial in seen:
            continue
        seen.add(polynomial)
        last = max((i for monomial, _ in polynomial for i in monomial), default=-1)
        by_maxdep[last].append([
            (coefficient, *(monomial + (n_orb,) * (2 - len(monomial))))
            for monomial, coefficient in polynomial])

    def holds(eq):
        return sum(coefficient * av[i] * av[j] for coefficient, i, j in eq) == 0

    if not all(holds(eq) for eq in by_maxdep.get(-1, [])):   # constant equations
        return

    out = []

    def bt(k):
        if k == n_orb:
            N = {}
            for a in labels:
                N[("0", a, a)] = 1
                N[(a, "0", a)] = 1
            for a in non:
                N[(a, dual[a], "0")] = 1
            for oi, orb in enumerate(orbs):
                if av[oi]:
                    for (a, b, c) in orb:
                        N[(a, b, c)] = av[oi]
            out.append(_spec(labels, dual, N))
            return
        for v in range(fusion_multiplicity_upper_bound + 1):
            av[k] = v
            if all(holds(eq) for eq in by_maxdep.get(k, [])):
                bt(k + 1)
        av[k] = None

    bt(0)
    return out


def enumerate_fusion_rings(rank, fusion_multiplicity_upper_bound=1):
    """Every fusion ring of the given rank with
    ``N[a,b,c] <= fusion_multiplicity_upper_bound``, up to fusion-ring
    isomorphism. Returns the deduped list of based-ring specs and a
    completeness grade."""
    if (not isinstance(rank, int) or isinstance(rank, bool) or rank < 1):
        raise ValueError("rank must be a positive categorical rank")
    if (not isinstance(fusion_multiplicity_upper_bound, int) or
            isinstance(fusion_multiplicity_upper_bound, bool) or
            fusion_multiplicity_upper_bound < 1):
        raise ValueError(
            "fusion_multiplicity_upper_bound must be a positive integer")
    labels = [str(i) for i in range(rank)]
    non = labels[1:]
    seen, keys = [], set()
    for inv in _dual_representatives(non):
        dual = {"0": "0", **inv}
        for spec in _candidates_for_dual(
                labels, non, dual, fusion_multiplicity_upper_bound) or ():
            if VBR.check(spec)["outcome"] != VBR.PROVED:      # trusted final certification
                continue
            key = CI.canonical_bytes(SPINE.canonical_based_ring(
                labels, "0", [[row[k] for k in ("a", "b", "c", "n")]
                              for row in spec["fusion_coefficients"]]))
            if key in keys:
                continue
            keys.add(key)
            seen.append(spec)

    return {"outcome": COMPLETE, "profile": PROFILE, "rank": rank,
            "fusion_multiplicity_upper_bound":
                fusion_multiplicity_upper_bound,
            "n_fusion_rings": len(seen), "rings": seen,
            "detail": "exhaustive over N<=%d (unit/duality fixed, Frobenius orbits reduced, "
                      "associativity-pruned backtracking), checker-verified, deduped up to "
                      "isomorphism -- complete for (rank=%d, fusion multiplicity<=%d)"
                      % (fusion_multiplicity_upper_bound, rank,
                         fusion_multiplicity_upper_bound),
            "trust_basis": "exhaustive integer enumeration + verify_based_ring + "
                           "unit-duality-layout-lexmin@v1 canonical form"}


if __name__ == "__main__":
    # AnyonWiki multiplicity-free fusion-ring counts (regression oracle, non-authoritative;
    # verified against the explicit AnyonWiki lists). rank 6 is slow (~10 min): --full.
    expected = {1: 1, 2: 2, 3: 4, 4: 10, 5: 16, 6: 39}
    ranks = (1, 2, 3, 4, 5, 6) if "--full" in sys.argv else (1, 2, 3, 4, 5)
    print("L0 fusion-ring enumeration (m=1); AnyonWiki counts in [ ]:")
    for r in ranks:
        res = enumerate_fusion_rings(
            r, fusion_multiplicity_upper_bound=1)
        k = res["n_fusion_rings"]
        ok = "OK" if k == expected[r] else "MISMATCH"
        print("  rank %d -> %d fusion rings  [%s exp %d]" % (r, k, ok, expected[r]))
        assert res["outcome"] == COMPLETE and k == expected[r], (r, k)

    print("all L0 self-tests passed (reproduces AnyonWiki rank 1-%d)" % ranks[-1])
