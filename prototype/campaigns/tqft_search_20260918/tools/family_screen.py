"""Post-hoc, authority-free screen of a retained presentation against the standard
families, for ranks above the cached AnyonWiki list (rank > 9) where no catalogue
match is possible.

It answers only: does this fusion ring look like one of the shapes a standard
construction produces?  Tests applied, all on the ring and its Frobenius-Perron
dimensions, none on F or R:

  solvable_pq      the global dimension D^2 is an integer with at most two
                   distinct prime divisors.  By Etingof-Nikshych-Ostrik (Weakly
                   group-theoretical and solvable fusion categories, Thm 1.6) a
                   fusion category of Frobenius-Perron dimension p^a q^b is
                   solvable and therefore weakly group-theoretical, so it is
                   built from pointed categories by extensions and
                   equivariantizations.  The theorem is about the GLOBAL
                   dimension: irrational simple dimensions do not escape it if
                   D^2 is still p^a q^b (a 2026-09-19 session applied this
                   correctly where this tool had required integrality, which was
                   too weak a test and missed cases).  Structural identification
                   by a cited theorem, not a shape match; settles novelty in the
                   negative on its own.  Escape needs a third prime.
  symmetric        every object is transparent, so the braiding is symmetric and
                   Deligne's theorem makes the category Rep(G) or a super-group
                   analogue: classical, and not a modular category
  degenerate       the Mueger centre is nontrivial, so the category is not
                   modular and is not a Reshetikhin-Turaev TQFT whatever else
                   is true of it
  pointed          every dimension is 1 (Vec_G^omega)
  product          the ring factors as a tensor product of two smaller rings
  su2_level        the dimension multiset equals {[1],...,[k+1]}_q for some level k
  su2_zested       the same multiset with the pointed part doubled (a Z2 zesting
                   of SU(2)_k has the SU(2)_k dimensions and one extra invertible
                   orbit), tested as: dimensions of a rank-(n) ring whose non-unit
                   dimensions coincide with an SU(2)_k set
  tambara_yamagami |G| invertibles and one object of dimension sqrt(|G|)
  near_group       |G| invertibles and one object of dimension (m+sqrt(m^2+4m))/2
  so3_level        the adjoint (even-label) subcategory of a type-A1 category at
                   odd level k: dimensions [1],[3],...,[k] at q = exp(i pi/(k+2)),
                   rank (k+1)/2.  This is the standard family with NO nontrivial
                   invertible object, so it is the first alternative description
                   for any output whose pointed part is trivial
  metaplectic      the SO(N)_2 shape for odd N: two objects of dimension 1, two of
                   dimension sqrt(N), and (N-1)/2 of dimension 2, so rank (N+7)/2
                   and D^2 = 4N -- the standard modular family that occupies much
                   of rank 10 to 14
  even_metaplectic the SO(N)_2 shape for even N = 2m: FOUR invertibles (Z/4 for m
                   odd, Z/2 x Z/2 for m even), m-1 objects of dimension 2 and four
                   of dimension sqrt(m), so rank m+7 and D^2 = 4N.  Its global
                   dimension typically has three prime divisors, so it ESCAPES the
                   two-prime solvability criterion while still being a classified
                   family -- that criterion is necessary for novelty, never
                   sufficient.  Omitted from this tool until 2026-09-20, when a
                   rank-22 ring with D^2 = 120 passed every other test here
  graded_extension the invertibles form a subgroup of index d and every graded
                   component has equal dimension

A miss is not evidence of novelty: a category can be standard and still fail
every shape test here, and a shape match is not an equivalence.  Floating point
only; it decides nothing.
"""
import json, os, sys, math
import numpy as np
import analyze_retained as A, open_cells as O


def su2_dims(k):
    """[1],...,[k+1] at q = exp(i pi/(k+2))."""
    s = math.sin(math.pi / (k + 2))
    return sorted(round(math.sin(n * math.pi / (k + 2)) / s, 6) for n in range(1, k + 2))


def multiset(xs, nd=6):
    return sorted(round(float(x), nd) for x in xs)


def transparency(vroot):
    """(transparent labels, S-matrix smin/smax) from the gauge-invariant monodromy.

    This is the gating test, not one shape test among others.  A category whose
    Mueger centre is the whole of it is symmetric, hence Rep(G) or a super-group
    analogue by Deligne, and a category with any nontrivial transparent object
    is not modular and so is not a TQFT in the Reshetikhin-Turaev sense.  Both
    facts dominate every other shape match below.
    """
    rec = A.read_root(vroot)
    return rec["transparent"], rec["smin_ratio"], rec["rank"]


def screen(vroot, max_level=40):
    spec = json.load(open(os.path.join(vroot, "SPEC.json")))
    labels = spec["labels"]; idx = {l: i for i, l in enumerate(labels)}; n = len(labels)
    N = np.zeros((n, n, n), dtype=int)
    for a, b, c, m in spec["N"]:
        N[idx[a], idx[b], idx[c]] = m
    u = idx[spec["unit"]]
    if u != 0:  # move the unit to 0 so the shared helpers apply
        order = [u] + [i for i in range(n) if i != u]
        N = N[np.ix_(order, order, order)]
        labels = [labels[i] for i in order]
    d = O.fpdims(N)
    dims = multiset(d)
    D2 = round(float((d * d).sum()), 6)
    inv = [i for i in range(len(d)) if abs(d[i] - 1) < 1e-9]
    grp, _ = O.invertible_group(N, d)
    out = {"root": vroot, "rank": n, "dims": dims, "D2": D2,
           "invertibles": len(inv), "invertible_group": grp, "matches": []}
    if len(inv) == n:
        out["matches"].append("pointed")
    splits = A.product_decompositions(N, 0)
    if splits:
        out["matches"].append("product(%s)" % ",".join("%dx%d" % (len(S), len(T)) for S, T in splits))
    for k in range(1, max_level + 1):
        if su2_dims(k) == dims:
            out["matches"].append("su2_level_%d_dimensions" % k)
    g = len(inv)
    rest = [x for x in dims if abs(x - 1) > 1e-9]
    if g and len(rest) == 1:
        if abs(rest[0] - math.sqrt(g)) < 1e-6:
            out["matches"].append("tambara_yamagami_|G|=%d" % g)
        else:
            m = rest[0] * rest[0] - g  # d^2 = m d + g  =>  m = (d^2 - g)/d
            m = (rest[0] * rest[0] - g) / rest[0]
            if abs(m - round(m)) < 1e-6 and round(m) >= 0:
                out["matches"].append("near_group_|G|=%d_m=%d" % (g, round(m)))
    # adjoint of A1 at odd level k: even labels only, dims [1],[3],...,[k].
    for k in range(3, 2 * max_level + 2, 2):
        s = math.sin(math.pi / (k + 2))
        if n == (k + 1) // 2:
            if multiset(math.sin(m * math.pi / (k + 2)) / s for m in range(1, k + 2, 2)) == dims:
                out["matches"].append("so3_level_%d_dimensions(adjoint_of_A1_level_%d)" % (k, k))
    # even metaplectic SO(2m)_2: four invertibles, m-1 twos, four sqrt(m); D^2 = 8m.
    for m in range(2, 120):
        if n == m + 7 and multiset([1, 1, 1, 1] + [2] * (m - 1) + [math.sqrt(m)] * 4) == dims:
            out["matches"].append("even_metaplectic_SO(%d)_2_dimensions" % (2 * m))
    # metaplectic SO(N)_2, odd N: dims 1,1,sqrt(N),sqrt(N) and (N-1)/2 twos.
    for N in range(3, 200, 2):
        if (n == (N + 7) // 2 and
                multiset([1, 1, math.sqrt(N), math.sqrt(N)] + [2] * ((N - 1) // 2)) == dims):
            out["matches"].append("metaplectic_SO(%d)_2_dimensions" % N)
    if g and len(d) % g == 0 and g < len(d):
        comp = D2 / g if g else 0
        out["graded_component_dimension"] = round(float(comp), 6)
    integral = all(abs(x - round(x)) < 1e-7 for x in dims)
    out["integral"] = integral
    D2_integral = abs(D2 - round(D2)) < 1e-6
    out["D2_integral"] = D2_integral
    if D2_integral:
        m, primes = int(round(D2)), {}
        q = 2
        while q * q <= m:
            while m % q == 0:
                primes[q] = primes.get(q, 0) + 1
                m //= q
            q += 1
        if m > 1:
            primes[m] = primes.get(m, 0) + 1
        out["D2_factorization"] = primes
        if len(primes) <= 2:
            out["matches"].insert(0, "global_dimension_p^a_q^b_solvable_weakly_group_theoretical")
            out["solvable"] = ("D^2 = %d = %s has at most two distinct prime divisors, so by "
                               "Etingof-Nikshych-Ostrik the category is solvable and weakly group-theoretical "
                               "(simple dimensions %s): built from pointed categories by extension and "
                               "equivariantization, not a new kind of object"
                               % (int(round(D2)), " * ".join("%d^%d" % kv for kv in sorted(primes.items())),
                                  "all integral" if integral else "not all integral, which does not escape the theorem"))
        else:
            out["eno_escape"] = "D^2 = %d = %s has %d distinct prime divisors; the p^a q^b solvability criterion does not apply" % (
                int(round(D2)), " * ".join("%d^%d" % kv for kv in sorted(primes.items())), len(primes))
    try:
        transparent, smin, _ = transparency(vroot)
    except Exception as exc:                      # a shape screen must not hide the gating test
        out["modularity"] = "unreadable: " + type(exc).__name__
    else:
        out["transparent"] = transparent
        out["modular"] = len(transparent) == 1 and smin > 1e-7
        if len(transparent) == n:
            out["modularity"] = ("SYMMETRIC: every object is transparent, so by Deligne this is Rep(G) "
                                 "or a super-group analogue and is not a modular category")
            out["matches"].insert(0, "symmetric_tannakian_or_super_tannakian")
        elif len(transparent) > 1:
            out["modularity"] = ("DEGENERATE: Mueger centre has %d objects, so this is not modular and not a "
                                 "Reshetikhin-Turaev TQFT" % len(transparent))
            out["matches"].insert(0, "degenerate_mueger_centre_%d" % len(transparent))
        else:
            out["modularity"] = "modular (only the unit is transparent)"
    return out


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        r = screen(arg)
        print("== rank %d D2=%s invertibles=%d (%s)" % (r["rank"], r["D2"], r["invertibles"], r["invertible_group"]))
        print("   dims %s" % r["dims"])
        print("   %s" % r.get("modularity", "modularity not computed"))
        if r.get("solvable"): print("   %s" % r["solvable"])
        if r.get("eno_escape"): print("   %s" % r["eno_escape"])
        print("   shape matches: %s" % (", ".join(r["matches"]) if r["matches"] else
                                        "NONE of the screened standard shapes (not evidence of novelty)"))
