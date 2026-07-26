"""R5 characterization of a proved pseudo-unitary MTC -- the fourth verifier decision.

Given a proved pseudo-unitary MTC (R2 PROVED), produce a graded characterization record.
R5 is a verifier decision like R2/R3/R4 -- exact, E-graded, with certificate + blocker --
but its output is structural FACTS (invariants, type flags, relations), not a boolean.
Three tiers, added incrementally:

  A invariants  -- rank, FPdim, D, the Gauss phase and central charge mod 8,
                   quantum dims, twists, and the
                   relabel-invariant fusion fingerprint (R3a canonical form).
  B type flags  -- pointed / abelian / (weakly-)integral / self-dual / has-fermion /
                   has-condensable-boson: exact structural predicates on (N, d, theta).
  C relations   -- the twist-vector cyclotomic Galois signature
                   (theta_a -> theta_a^k), Deligne factorisation (prime? via
                   Muger), named-family placement (with a NOVEL flag when no
                   known family matches -- a candidate-new-object signal).

Deferred (C-hard, not v1): Drinfeld-center recognition, gauging / anyon-condensation edges.

Every fact is exact (E2), derived from proved pseudo-unitary modular data. Full
existential unitarizability is a separate profile and remains unresolved unless
the input carries its own compatible unitary-structure certificate.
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
    """Three-valued exact integrality predicate (True / False / None)."""
    return sympy.sympify(x).is_integer


def _all_decided(values):
    """Three-valued conjunction for exact predicates."""
    values = list(values)
    if False in values:
        return False
    if None in values:
        return None
    return True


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
    undecided = []
    for r in range(1, len(non)):                         # proper, nontrivial subsets
        for combo in itertools.combinations(non, r):
            sub = (unit,) + combo
            subset = set(sub)
            if not all(dual[a] in subset for a in sub):
                continue
            if not all(c in subset for a in sub for b in sub for c in labels if Nc(a, b, c)):
                continue
            M = sympy.Matrix([[S[(a, b)] for b in sub] for a in sub])
            determinant = NF.zero_status(M.det())
            if determinant == "nonzero":                 # a modular subcategory -> not prime
                return {"prime": False, "factor_labels": sorted(combo)}
            if determinant == "unknown":
                undecided.append(sorted(combo))
    if undecided:
        return {"prime": None, "factor_labels": None,
                "undecided_candidate_subcategories": undecided,
                "blocker": "exact non-degeneracy was undecidable; primality is not established"}
    return {"prime": True, "factor_labels": None}


def _order(x, bound=840):
    """The proved multiplicative order of a root of unity, or a typed blocker."""
    p = sympy.Integer(1)
    earlier_unknown = False
    for m in range(1, bound + 1):
        p = p * x
        status = NF.zero_status(p - 1)
        if status == "zero":
            if earlier_unknown:
                return None, "an earlier power was undecidable, so minimality is not proved"
            return m, None
        if status == "unknown":
            earlier_unknown = True
    return None, ("exact order not established within the declared proposer bound %d"
                  % bound)


def _root_of_unity_phase_exact(x):
    """Return h in [0,1) with x = exp(2πih), with an exact equality check.

    `as_root_of_unity` is only a candidate selector among conjugate roots of a
    cyclotomic polynomial.  The selected embedding becomes authoritative only
    after `zero_status(x-candidate)` proves exact equality.
    """
    candidate = NF.as_root_of_unity(sympy.sympify(x))
    if candidate is None:
        return None, None, (
            "no root-of-unity candidate was found by the exact-minimal-polynomial lane")
    equality = NF.zero_status(sympy.sympify(x) - candidate)
    if equality != "zero":
        return None, str(candidate), (
            "the selected root-of-unity embedding was not proved equal to the Gauss phase "
            "(equality status: %s)" % equality)
    phase = sympy.simplify(sympy.arg(candidate) / (2 * sympy.pi)) % 1
    if not isinstance(phase, sympy.Rational):
        return None, str(candidate), (
            "the exactly matched root of unity did not normalize to a rational phase")
    return phase, str(candidate), None


def _twist_galois_signature(labels, th):
    """The cyclotomic Galois orbit of the twist vector: theta_a -> theta_a^k for
    k in (Z/N)*, N = lcm of the twist orders. Returns the conductor N, the Galois group
    order phi(N), and the number of distinct conjugate twist multisets.

    This is not a full categorical Galois-orbit computation: collisions at the
    twist-vector level can hide distinct F/R conjugates, and the complete
    coefficient field may be larger than the twist field.
    """
    decisions = [_order(th[a]) for a in labels]
    orders = [decision[0] for decision in decisions]
    if None in orders:
        return {"scope": "twist_vector_only", "conductor": None,
                "blockers": [decision[1] for decision in decisions if decision[0] is None],
                "note": "twist conductor remains unresolved; the search bound is not a "
                        "non-cyclotomicity result"}
    N = sympy.ilcm(*[sympy.Integer(o) for o in orders]) if orders else sympy.Integer(1)
    orbit = set()
    for k in range(1, int(N) + 1):
        if sympy.igcd(k, int(N)) != 1:
            continue
        orbit.add(tuple(sorted(str(NF.as_root_of_unity(sympy.expand(th[a] ** k)) or th[a] ** k)
                               for a in labels)))
    return {
        "scope": "twist_vector_only",
        "conductor": int(N),
        "galois_group_order": int(sympy.totient(N)),
        "twist_orbit_size": len(orbit),
        "note": "a twist-vector invariant only; not a complete categorical "
                "Galois-orbit count",
    }


def _family(rank, tf, Nc, labels, unit):
    """Lightweight named-family placement against a small catalogue; NOVEL otherwise --
    the candidate-new-object signal. Honest: a small catalogue, not exhaustive; a NOVEL
    result means "not in this catalogue", not "provably new"."""
    if rank == 1:
        return "Vec (trivial)"
    if tf["abelian"] is True:
        return "abelian anyons (pointed, order %d)" % rank
    non = [x for x in labels if x != unit]
    if rank == 2 and all(
            Nc(non[0], non[0], c) == (1 if c in (unit, non[0]) else 0)
            for c in labels):
        return "Fibonacci-type"                          # X^2 = 1 + X
    if rank == 3 and tf["has_fermion"] is True:
        psi = tf["fermion"]
        sigma = next(a for a in non if a != psi)
        is_ising = (
            all(Nc(psi, psi, c) == (1 if c == unit else 0) for c in labels) and
            all(Nc(psi, sigma, c) == (1 if c == sigma else 0) for c in labels) and
            all(Nc(sigma, psi, c) == (1 if c == sigma else 0) for c in labels) and
            all(Nc(sigma, sigma, c) == (1 if c in (unit, psi) else 0)
                for c in labels))
        if is_ising:
            return "Ising-type"                          # sigma^2 = 1 + psi
    if rank == 3 and tf["has_fermion"] is None:
        return "UNRESOLVED (family placement depends on an undecided fermion predicate)"
    return "NOVEL (no known-family match in the catalogue)"


def characterize(spec):
    """R5 on a pseudo-unitary MTC spec; NOT_APPLICABLE outside that profile."""
    m = MOD.check(spec)
    if m["outcome"] != MOD.PROVED:
        return {"outcome": NOT_APPLICABLE, "profile": PROFILE,
                "detail": "not a proved pseudo-unitary MTC (modular checker: %s)"
                          % m["outcome"]}

    data = m["data"]
    labels, unit, dual = spec["basis_labels"], spec["unit_label"], spec["dual"]
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in spec["fusion_coefficients"]}

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    d = {a: sympy.sympify(v) for a, v in data["quantum_dimensions"].items()}
    th = {a: sympy.sympify(v) for a, v in data["twists"].items()}
    non = [a for a in labels if a != unit]
    # Select a cyclotomic embedding and then prove it equals the exact Gauss
    # phase.  Only that exact equality licenses the rational discrete log.
    gauss_phase_fraction, gauss_root, central_charge_blocker = \
        _root_of_unity_phase_exact(data["central_charge_gauss"])
    central_charge_mod8 = (
        sympy.simplify(8 * gauss_phase_fraction)
        if gauss_phase_fraction is not None else None)

    # ---- Tier A: invariants (exact, from the verified modular data) ----
    invariants = {
        "rank": len(labels),
        "FPdim": data["dim_squared"],                    # D^2 = sum d_a^2
        "total_dimension": data["total_dimension"],      # D
        "gauss_phase": data["central_charge_gauss"],      # exp(2 pi i c / 8)
        "gauss_root_of_unity": gauss_root,
        "gauss_phase_fraction": (
            str(gauss_phase_fraction)
            if gauss_phase_fraction is not None else None),
        "central_charge_mod_8": (
            str(central_charge_mod8)
            if central_charge_mod8 is not None else None),
        "quantum_dimensions": data["quantum_dimensions"],
        "twists": data["twists"],
        "fusion_fingerprint": ID.canonical_form(spec)[1],
    }

    # ---- Tier B: structural type flags (exact predicates on N, d, theta) ----
    pointed = _all_decided(
        {"zero": True, "nonzero": False, "unknown": None}[NF.zero_status(d[a] - 1)]
        for a in labels)
    commutative = all(Nc(a, b, c) == Nc(b, a, c) for a in labels for b in labels for c in labels)
    self_dual = all(dual[a] == a for a in labels)
    integral = _all_decided(_is_int(d[a]) for a in labels)       # every d_a in Z
    weakly_integral = _all_decided(                              # every d_a^2 in Z
        _is_int(sympy.expand(d[a] ** 2)) for a in labels)
    # an invertible (d=1) self-dual object with twist -1 is a fermion; with twist +1 a
    # non-trivial condensable boson (a candidate for anyon condensation / a Z_2 subcategory).
    def exact_particle(target):
        undecided = False
        for a in non:
            if dual[a] != a:
                continue
            dim_status = NF.zero_status(d[a] - 1)
            twist_status = NF.zero_status(th[a] - target)
            if dim_status == "zero" and twist_status == "zero":
                return a, True
            if "unknown" in (dim_status, twist_status):
                undecided = True
        return None, None if undecided else False

    fermion, has_fermion = exact_particle(sympy.Integer(-1))
    boson, has_boson = exact_particle(sympy.Integer(1))

    if pointed is False or commutative is False:
        abelian = False
    elif pointed is None:
        abelian = None
    else:
        abelian = True

    type_flags = {
        "pointed": pointed,                              # all quantum dims 1 (all invertible)
        "abelian": abelian,                              # fusion is a finite abelian group
        "commutative_fusion": commutative,
        "integral": integral,
        "weakly_integral": weakly_integral,
        "self_dual": self_dual,
        "has_fermion": has_fermion, "fermion": fermion,
        "has_condensable_boson": has_boson, "boson": boson,
    }

    # ---- Tier C: relations (the static map) ----
    S = _stilde(labels, unit, Nc, dual, d, th)
    relations = {
        "factorization": _factorization(labels, unit, Nc, dual, S),   # prime? / Deligne factors
        "twist_galois_signature": _twist_galois_signature(labels, th),
        "named_family": _family(len(labels), type_flags, Nc, labels, unit),  # catalogue or NOVEL
    }

    unresolved_flags = [k for k, value in type_flags.items() if value is None]
    relation_blockers = []
    if relations["factorization"].get("prime") is None:
        relation_blockers.append(relations["factorization"]["blocker"])
    relation_blockers.extend(
        relations["twist_galois_signature"].get("blockers", []))
    if central_charge_blocker is not None:
        relation_blockers.append(
            "central charge mod 8: " + central_charge_blocker)

    return {"outcome": CHARACTERIZED, "profile": PROFILE, "rung": "E2",
            "invariants": invariants, "type_flags": type_flags, "relations": relations,
            "blockers": [{"capability": "Tier C-hard relations (Drinfeld-center recognition, "
                          "gauging / anyon-condensation edges)", "detail": "deferred (ADR 0009 D3)"},
                         {"capability": "named-family catalogue coverage",
                          "detail": "a small catalogue; NOVEL means 'not catalogued', not 'provably new'"}]
                        + ([{"capability": "exact type flags",
                            "detail": "undecided predicates: " + ", ".join(unresolved_flags)}]
                           if unresolved_flags else [])
                        + [{"capability": "exact relation decision", "detail": detail}
                           for detail in relation_blockers],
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
        print("  %-11s rank=%d FPdim=%s gauss=%s c(mod 8)=%s" %
              (name, inv["rank"], inv["FPdim"], inv["gauss_phase"][:12],
               inv["central_charge_mod_8"]))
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
    assert characterize(loadb("semion"))["invariants"]["central_charge_mod_8"] == "1"
    assert characterize(loadb("fibonacci"))["invariants"]["central_charge_mod_8"] == "14/5"
    assert characterize(loadb("ising"))["invariants"]["central_charge_mod_8"] == "1/2"
    assert characterize(loadb("toric_code"))["invariants"]["central_charge_mod_8"] == "0"

    # ---- Tier C: relations ----
    print("\nR5 characterization (Tier C relations):")
    for name in ["semion", "fibonacci", "ising", "toric_code"]:
        rel = characterize(loadb(name))["relations"]
        galois = rel["twist_galois_signature"]
        print("  %-11s prime=%-5s family=%-32s galois(N=%s, orbit=%s)"
              % (name, rel["factorization"]["prime"], rel["named_family"],
                 galois["conductor"], galois["twist_orbit_size"]))
    # Hand-known relations: all four fixtures are PRIME modular categories.
    for name in ["semion", "fibonacci", "ising", "toric_code"]:
        assert characterize(loadb(name))["relations"]["factorization"]["prime"], name
    # named families
    assert characterize(loadb("fibonacci"))["relations"]["named_family"] == "Fibonacci-type"
    assert characterize(loadb("ising"))["relations"]["named_family"] == "Ising-type"
    assert characterize(loadb("semion"))["relations"]["named_family"].startswith("abelian")
    # Galois orbits: semion <-> anti-semion are conjugate (orbit 2); toric is Galois-stable (orbit 1).
    assert characterize(loadb("semion"))["relations"][
        "twist_galois_signature"]["twist_orbit_size"] == 2
    assert characterize(loadb("toric_code"))["relations"][
        "twist_galois_signature"]["twist_orbit_size"] == 1
    print("all R5 (Tier A+B+C) characterization self-tests passed")
