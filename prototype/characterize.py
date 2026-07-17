"""R5 characterization (prototype): what IS this UMTC? -- the fourth verifier decision.

Given a verified UMTC (R2 PROVED), produce a CERTIFIED, graded characterization record.
R5 is a verifier decision like R2/R3/R4 -- exact, E-graded, with certificate + blocker --
but its output is structural FACTS (invariants, type flags, relations), not a boolean.
Three tiers, added incrementally:

  A invariants  -- rank, FPdim, D, central charge c, (S,T), quantum dims, twists, and the
                   relabel-invariant fusion fingerprint (R3a canonical form).
  B type flags  -- pointed / abelian / (weakly-)integral / self-dual / has-fermion /
                   has-condensable-boson: exact structural predicates on (N, d, theta).
  C relations   -- Galois orbit (theta_a -> theta_a^k), Deligne factorisation (prime? via
                   Mueger), named-family placement (with a NOVEL flag when no known family
                   matches -- the candidate-new-object signal). Implemented below.

Deferred (C-hard, not v1): Drinfeld-center recognition, gauging / anyon-condensation edges.

Every fact is exact (E2), derived from the verified modular data (which now includes
verified L5 unitarity -- categorical |d| = FP dim and |R| = 1 -- so the characterization
rests on a verified unitary MTC, not an assumption).
"""
import itertools

import sympy

import verify_modular as MOD
import identity as ID
import numberfield as NF

PROFILE = "Characterization@v0-draft"

CHARACTERIZED = "CHARACTERIZED"
NOT_APPLICABLE = "NOT_APPLICABLE"


def _is_int(x):
    """True iff the algebraic number x is (provably) a rational integer."""
    return bool(sympy.sympify(x).is_integer)


def _stilde(labels, unit, Nc, dual, d, th):
    """The unnormalised S-matrix S~_{ab} = D*S_{ab} = sum_c N[a*,b,c] (theta_c/theta_a theta_b) d_c
    (D-free -- avoids the nested radical D). Its submatrix non-degeneracy detects a
    modular subcategory."""
    return {(a, b): sympy.expand(sum((Nc(dual[a], b, c) * th[c] / (th[a] * th[b]) * d[c]
                                      for c in labels), sympy.Integer(0)))
            for a in labels for b in labels}


def _factorization(labels, unit, Nc, dual, S):
    """Deligne primality (Mueger): a modular category is PRIME iff its only modular
    subcategories are the trivial one and itself. Search the fusion-closed subsets D
    (unit in D; closed under fusion and dual) whose S~ submatrix is non-degenerate; a
    proper nontrivial one witnesses a factorisation C = D (x) centraliser(D)."""
    non = [x for x in labels if x != unit]
    for r in range(1, len(non)):                         # proper, nontrivial subsets
        for combo in itertools.combinations(non, r):
            sub = (unit,) + combo
            subset = set(sub)
            if not all(dual[a] in subset for a in sub):
                continue
            if not all(c in subset for a in sub for b in sub for c in labels if Nc(a, b, c)):
                continue
            M = sympy.Matrix([[S[(a, b)] for b in sub] for a in sub])
            if not NF.is_zero(M.det()):                  # a modular subcategory -> not prime
                return {"prime": False, "factor_labels": sorted(combo)}
    return {"prime": True, "factor_labels": None}


def _order(x, bound=840):
    """The multiplicative order of a root of unity x (smallest m>=1 with x^m = 1)."""
    p = sympy.Integer(1)
    for m in range(1, bound + 1):
        p = p * x
        if NF.is_zero(p - 1):
            return m
    return None


def _galois_orbit(labels, th):
    """The cyclotomic Galois orbit of the twist vector: theta_a -> theta_a^k for
    k in (Z/N)*, N = lcm of the twist orders. Returns the conductor N, the Galois group
    order phi(N), and the orbit size (distinct conjugate twist-vectors up to relabelling);
    orbit_size 1 = Galois-stable, >1 = the entry has (possibly non-unitary) Galois cousins."""
    orders = [_order(th[a]) for a in labels]
    if None in orders:
        return {"conductor": None, "note": "a twist is not a root of unity within the bound"}
    N = sympy.ilcm(*[sympy.Integer(o) for o in orders]) if orders else sympy.Integer(1)
    orbit = set()
    for k in range(1, int(N) + 1):
        if sympy.igcd(k, int(N)) != 1:
            continue
        orbit.add(tuple(sorted(str(NF.as_root_of_unity(sympy.expand(th[a] ** k)) or th[a] ** k)
                               for a in labels)))
    return {"conductor": int(N), "galois_group_order": int(sympy.totient(N)),
            "orbit_size": len(orbit)}


def _family(rank, tf, Nc, labels, unit):
    """Lightweight named-family placement against a small catalogue; NOVEL otherwise --
    the candidate-new-object signal. Honest: a small catalogue, not exhaustive; a NOVEL
    result means "not in this catalogue", not "provably new"."""
    if rank == 1:
        return "Vec (trivial)"
    if tf["abelian"]:
        return "abelian anyons (pointed, order %d)" % rank
    non = [x for x in labels if x != unit]
    if rank == 2 and Nc(non[0], non[0], unit) and Nc(non[0], non[0], non[0]):
        return "Fibonacci-type"                          # X^2 = 1 + X
    if rank == 3 and tf["has_fermion"]:
        return "Ising-type"                              # sigma^2 = 1 + psi
    return "NOVEL (no known-family match in the catalogue)"


def characterize(spec):
    """R5 on a UMTC spec: run the modular checker (R2), then emit the certified
    characterization record. NOT_APPLICABLE if the object is not a verified UMTC."""
    m = MOD.check(spec)
    if m["outcome"] != MOD.PROVED:
        return {"outcome": NOT_APPLICABLE, "profile": PROFILE,
                "detail": "not a verified UMTC (modular checker: %s)" % m["outcome"]}

    data = m["data"]
    labels, unit, dual = spec["basis_labels"], spec["unit_label"], spec["dual"]
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in spec["fusion_coefficients"]}

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    d = {a: sympy.sympify(v) for a, v in data["quantum_dimensions"].items()}
    th = {a: sympy.sympify(v) for a, v in data["twists"].items()}
    non = [a for a in labels if a != unit]

    # ---- Tier A: invariants (exact, from the verified modular data) ----
    invariants = {
        "rank": len(labels),
        "FPdim": data["dim_squared"],                    # D^2 = sum d_a^2
        "total_dimension": data["total_dimension"],      # D
        "central_charge": data["central_charge_gauss"],  # c mod 8 (as e^{2 pi i c/8})
        "quantum_dimensions": data["quantum_dimensions"],
        "twists": data["twists"],
        "fusion_fingerprint": ID.canonical_form(spec)[1],
    }

    # ---- Tier B: structural type flags (exact predicates on N, d, theta) ----
    pointed = all(d[a] == 1 for a in labels)
    commutative = all(Nc(a, b, c) == Nc(b, a, c) for a in labels for b in labels for c in labels)
    self_dual = all(dual[a] == a for a in labels)
    integral = all(_is_int(d[a]) for a in labels)                 # every d_a in Z
    weakly_integral = all(_is_int(sympy.expand(d[a] ** 2)) for a in labels)   # every d_a^2 in Z
    # an invertible (d=1) self-dual object with twist -1 is a fermion; with twist +1 a
    # non-trivial condensable boson (a candidate for anyon condensation / a Z_2 subcategory).
    fermion = next((a for a in non if d[a] == 1 and dual[a] == a and th[a] == -1), None)
    boson = next((a for a in non if d[a] == 1 and dual[a] == a and th[a] == 1), None)

    type_flags = {
        "pointed": pointed,                              # all quantum dims 1 (all invertible)
        "abelian": pointed and commutative,              # fusion is a finite abelian group
        "commutative_fusion": commutative,
        "integral": integral,
        "weakly_integral": weakly_integral,
        "self_dual": self_dual,
        "has_fermion": fermion is not None, "fermion": fermion,
        "has_condensable_boson": boson is not None, "boson": boson,
    }

    # ---- Tier C: relations (the static map) ----
    S = _stilde(labels, unit, Nc, dual, d, th)
    relations = {
        "factorization": _factorization(labels, unit, Nc, dual, S),   # prime? / Deligne factors
        "galois_orbit": _galois_orbit(labels, th),                    # cyclotomic Galois cousins
        "named_family": _family(len(labels), type_flags, Nc, labels, unit),  # catalogue or NOVEL
    }

    return {"outcome": CHARACTERIZED, "profile": PROFILE, "rung": "E2",
            "invariants": invariants, "type_flags": type_flags, "relations": relations,
            "blockers": [{"capability": "Tier C-hard relations (Drinfeld-center recognition, "
                          "gauging / anyon-condensation edges)", "detail": "deferred (ADR 0009 D3)"},
                         {"capability": "named-family catalogue coverage",
                          "detail": "a small catalogue; NOVEL means 'not catalogued', not 'provably new'"}],
            "assurance": "exact characterization from verified modular data (E2)"}


if __name__ == "__main__":
    import json
    import os

    here = os.path.dirname(os.path.abspath(__file__))

    def loadb(name):
        with open(os.path.join(here, "fixtures", "braided", name + ".json")) as fh:
            return json.load(fh)

    print("R5 characterization (Tier A+B):")
    for name in ["semion", "fibonacci", "ising", "toric_code"]:
        r = characterize(loadb(name))
        assert r["outcome"] == CHARACTERIZED, (name, r)
        inv, tf = r["invariants"], r["type_flags"]
        flags = [k for k in ("pointed", "abelian", "integral", "weakly_integral", "self_dual",
                             "has_fermion", "has_condensable_boson") if tf[k]]
        print("  %-11s rank=%d FPdim=%s c=%s" % (name, inv["rank"], inv["FPdim"], inv["central_charge"][:12]))
        print("               flags: %s%s" % (", ".join(flags) or "(none)",
              "  fermion=%s" % tf["fermion"] if tf["fermion"] else ""))

    # Hand-known type facts:
    #   toric code = C[Z2xZ2]: pointed, abelian, integral, has fermion (f) + bosons (e,m).
    #   Ising: not pointed (sigma has d=sqrt2), weakly-integral, self-dual, has fermion (psi).
    #   Fibonacci: not (weakly-)integral (d_tau = golden ratio), self-dual, no fermion.
    #   semion: pointed, abelian, NOT self-dual (s* = s but twist i, order 4... actually s is self-dual),
    tc = characterize(loadb("toric_code"))["type_flags"]
    assert tc["pointed"] and tc["abelian"] and tc["integral"] and tc["has_fermion"], tc
    isg = characterize(loadb("ising"))["type_flags"]
    assert (not isg["pointed"]) and isg["weakly_integral"] and isg["self_dual"] and isg["has_fermion"], isg
    fib = characterize(loadb("fibonacci"))["type_flags"]
    assert (not fib["weakly_integral"]) and (not fib["has_fermion"]), fib

    # ---- Tier C: relations ----
    print("\nR5 characterization (Tier C relations):")
    for name in ["semion", "fibonacci", "ising", "toric_code"]:
        rel = characterize(loadb(name))["relations"]
        print("  %-11s prime=%-5s family=%-32s galois(N=%s, orbit=%s)"
              % (name, rel["factorization"]["prime"], rel["named_family"],
                 rel["galois_orbit"]["conductor"], rel["galois_orbit"]["orbit_size"]))
    # Hand-known relations: all four fixtures are PRIME modular categories.
    for name in ["semion", "fibonacci", "ising", "toric_code"]:
        assert characterize(loadb(name))["relations"]["factorization"]["prime"], name
    # named families
    assert characterize(loadb("fibonacci"))["relations"]["named_family"] == "Fibonacci-type"
    assert characterize(loadb("ising"))["relations"]["named_family"] == "Ising-type"
    assert characterize(loadb("semion"))["relations"]["named_family"].startswith("abelian")
    # Galois orbits: semion <-> anti-semion are conjugate (orbit 2); toric is Galois-stable (orbit 1).
    assert characterize(loadb("semion"))["relations"]["galois_orbit"]["orbit_size"] == 2
    assert characterize(loadb("toric_code"))["relations"]["galois_orbit"]["orbit_size"] == 1
    print("all R5 (Tier A+B+C) characterization self-tests passed")
