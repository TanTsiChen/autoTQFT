"""Object identity at the fusion-ring level (prototype, R3a).

The linchpin primitive (ADR 0007): decide when two based rings are THE SAME
ring. A fusion-ring isomorphism is a unit-preserving bijection of the basis that
preserves every fusion coefficient. This is the coarsest layer of object
identity -- the catalog's join key (dedup, novelty detection) and the foundation
the modular-data refinement (R3b) builds on.

Rigorous in both directions, exactly, in integer arithmetic:
  - an isomorphism is a WITNESS -> the rings ARE the same (verified on every
    fusion coefficient);
  - an exhaustive search finding none is a CERTIFICATE -> the rings are
    DISTINCT (with the cheapest distinguishing invariant: rank, or the canonical
    form).

A fusion-ring isomorphism is only NECESSARY for a braided/modular equivalence:
two rings can be isomorphic while their UMTCs differ. The toric code is the
standard example -- its fusion-ring automorphism group is S_3 (any permutation
of {e, m, f}), but only the Z_2 subgroup that fixes the twists (theta_f = -1
while theta_e = theta_m = 1) lifts to a modular auto-equivalence. R3b refines
this coarse identity with the (S, T, c) data; R3a is the necessary first sieve.

API:
  isomorphisms(specA, specB) -> list of {label: label} bijections ([] if none)
  automorphisms(spec)        -> isomorphisms(spec, spec) (the Aut group)
  canonical_form(spec)       -> (canonical fusion tensor, hashable key string);
                                two rings are isomorphic iff their keys match
  are_isomorphic(specA, specB) -> graded result: SAME (witness) / DISTINCT
                                (certificate) / INPUT_INVALID
"""
import itertools

import verify_based_ring as VBR

PROFILE = "FusionRingIdentity@v0-draft"

SAME = "SAME"
DISTINCT = "DISTINCT"
INPUT_INVALID = "INPUT_INVALID"


def _parse(spec):
    labels = list(spec["basis_labels"])
    unit = spec["unit_label"]
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in spec["fusion_coefficients"]}
    return labels, unit, N


def _dual(labels, unit, N):
    """Dual read off the fusion: a* is the unique b with N[a,b,1] >= 1."""
    d = {}
    for a in labels:
        for b in labels:
            if N.get((a, b, unit), 0) >= 1:
                d[a] = b
                break
    return d


def _color(labels, unit, N, dual, a):
    """A permutation-invariant fingerprint of object a, for pruning only.

    Every part is invariant under a relabeling sigma (N_{sigma a} =
    P N_a P^{-1}): the unit flag, self-duality, and the multisets of entries,
    row sums and column sums of the fusion matrix N_a. Correctness never rests
    on the colour -- the backtracking search checks fusion exactly -- so a
    coarse colour only costs speed, never soundness.
    """
    entries, rows, cols = [], {}, {}
    for b in labels:
        for c in labels:
            v = N.get((a, b, c), 0)
            entries.append(v)
            rows[b] = rows.get(b, 0) + v
            cols[c] = cols.get(c, 0) + v
    return (a == unit, dual.get(a) == a,
            tuple(sorted(entries)),
            tuple(sorted(rows.values())),
            tuple(sorted(cols.values())))


def _isos(A, B):
    """Every fusion-ring isomorphism A -> B, as a list of {a: b} dicts."""
    la, ua, Na = A
    lb, ub, Nb = B
    if len(la) != len(lb):
        return []
    da, db = _dual(la, ua, Na), _dual(lb, ub, Nb)
    colA = {a: _color(la, ua, Na, da, a) for a in la}
    colB = {b: _color(lb, ub, Nb, db, b) for b in lb}
    if sorted(colA.values()) != sorted(colB.values()):
        return []
    cand = {a: [b for b in lb if colB[b] == colA[a]] for a in la}
    if any(not cand[a] for a in la):
        return []
    order = sorted(la, key=lambda a: len(cand[a]))       # most-constrained first

    out, sigma, used = [], {}, set()

    def consistent(a, ap):
        """Every fully-assigned triple that involves a must match under sigma."""
        m = dict(sigma)
        m[a] = ap
        dom = set(m)
        for x in dom:
            for y in dom:
                for z in dom:
                    if a in (x, y, z):
                        if Na.get((x, y, z), 0) != Nb.get((m[x], m[y], m[z]), 0):
                            return False
        return True

    def bt(i):
        if i == len(order):
            out.append(dict(sigma))
            return
        a = order[i]
        for ap in cand[a]:
            if ap in used or not consistent(a, ap):
                continue
            sigma[a] = ap
            used.add(ap)
            bt(i + 1)
            used.discard(ap)
            del sigma[a]

    bt(0)
    return out


def isomorphisms(specA, specB):
    return _isos(_parse(specA), _parse(specB))


def automorphisms(spec):
    A = _parse(spec)
    return _isos(A, A)


def canonical_form(spec):
    """Canonical fusion tensor and a hashable key, over all relabelings with the
    unit sent to index 0. Two based rings are isomorphic iff their keys match;
    the key is the join primitive for dedup / novelty at the fusion-ring level.

    Exact by brute force over the (rank-1)! non-unit relabelings -- fine for the
    small ranks a prototype handles; a canonical-labeling refinement is future
    work for large rank.
    """
    labels, unit, N = _parse(spec)
    non = [x for x in labels if x != unit]
    best = None
    for perm in itertools.permutations(range(1, len(labels))):
        phi = {unit: 0}
        phi.update(zip(non, perm))
        key = tuple(sorted((phi[a], phi[b], phi[c], n) for (a, b, c), n in N.items()))
        if best is None or key < best:
            best = key
    keystr = "n=%d|" % len(labels) + ";".join("%d,%d,%d:%d" % t for t in best)
    return best, keystr


def are_isomorphic(specA, specB):
    """Graded identity result. Both inputs must be valid based rings."""
    for tag, v in (("A", VBR.check(specA)), ("B", VBR.check(specB))):
        if v["outcome"] != VBR.PROVED:
            return {"outcome": INPUT_INVALID, "profile": PROFILE,
                    "detail": "spec %s is not a valid based ring: %s" % (tag, v["detail"])}
    isos = isomorphisms(specA, specB)
    if isos:
        return {"outcome": SAME, "profile": PROFILE, "n_isomorphisms": len(isos),
                "witness": isos[0],
                "detail": "fusion-ring isomorphism exhibited and checked on every "
                          "fusion coefficient (necessary, not sufficient, for UMTC "
                          "equivalence -- see R3b)"}
    la, lb = _parse(specA)[0], _parse(specB)[0]
    if len(la) != len(lb):
        cert = "different rank (%d vs %d)" % (len(la), len(lb))
    else:
        cert = "distinct canonical forms (%s vs %s)" % (
            canonical_form(specA)[1], canonical_form(specB)[1])
    return {"outcome": DISTINCT, "profile": PROFILE, "certificate": cert,
            "detail": "no fusion-ring isomorphism exists (exhaustive search)"}


if __name__ == "__main__":
    import json
    import os

    here = os.path.dirname(os.path.abspath(__file__))

    def load(name):
        with open(os.path.join(here, "fixtures", name + ".json")) as fh:
            return json.load(fh)

    names = ["vec", "z3", "fibonacci", "ising", "toric_code", "vec_s3"]
    fx = {n: load(n) for n in names}

    # Hand-derived fusion-ring automorphism groups:
    #   Vec: trivial. C[Z_3]: Aut(Z_3)=Z_2 -> 2. Fibonacci, Ising: rigid -> 1.
    #   toric code = C[Z_2 x Z_2]: Aut = GL(2,2) = S_3 -> 6.
    #   Vec_S3 = C[S_3]: Aut(S_3) -> 6.
    expected = {"vec": 1, "z3": 2, "fibonacci": 1, "ising": 1,
                "toric_code": 6, "vec_s3": 6}
    print("fusion-ring automorphism groups:")
    for n in names:
        k = len(automorphisms(fx[n]))
        ok = "OK" if k == expected[n] else "MISMATCH (expected %d)" % expected[n]
        print("  %-11s |Aut| = %d   [%s]" % (n, k, ok))
        assert k == expected[n], (n, k, expected[n])

    # DISTINCT: same rank but different rings, and different ranks.
    assert are_isomorphic(fx["z3"], fx["ising"])["outcome"] == DISTINCT
    assert are_isomorphic(fx["fibonacci"], fx["ising"])["outcome"] == DISTINCT
    assert are_isomorphic(fx["toric_code"], fx["vec_s3"])["outcome"] == DISTINCT

    # SAME across a relabeling + basis reordering of the toric code.
    tc = fx["toric_code"]
    ren = {"1": "1", "e": "X", "m": "Y", "f": "Z"}
    tc2 = {
        "schema_version": tc["schema_version"],
        "convention_version": tc["convention_version"],
        "basis_labels": ["Z", "1", "X", "Y"],
        "unit_label": "1",
        "dual": {"1": "1", "X": "X", "Y": "Y", "Z": "Z"},
        "fusion_coefficients": [
            {"a": ren[e["a"]], "b": ren[e["b"]], "c": ren[e["c"]], "n": e["n"]}
            for e in tc["fusion_coefficients"]],
    }
    res = are_isomorphic(tc, tc2)
    print("toric vs relabeled+reordered toric: %s (%d isomorphisms)"
          % (res["outcome"], res.get("n_isomorphisms", 0)))
    assert res["outcome"] == SAME and res["n_isomorphisms"] == 6
    assert canonical_form(tc)[1] == canonical_form(tc2)[1], "canonical key must be relabel-invariant"
    assert canonical_form(fx["z3"])[1] != canonical_form(fx["ising"])[1], \
        "canonical key must separate non-isomorphic rings"

    print("all R3a identity self-tests passed")
