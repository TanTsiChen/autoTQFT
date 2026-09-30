"""R5 characterization of a proved pseudo-unitary MTC -- the fourth verifier decision.

Given a proved pseudo-unitary MTC (R2 PROVED), produce a graded characterization record.
R5 is a verifier decision like R2/R3/R4 -- exact, E-graded, with certificate + blocker --
but its output is structural FACTS (invariants, type flags, relations), not a boolean.
Three tiers, added incrementally:

  A invariants  -- rank, FPdim, D, the Gauss phase and central charge mod 8,
                   quantum dims, twists, and the
                   relabel-invariant fusion fingerprint (complete canonical N).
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
import sympy

import solver_verifier_causal_product_modular_projection_independent as MOD
from autotqft.evidence import exact_json as CI
from autotqft.identity import spine as SPINE
from autotqft.backends import exact_algebraic as NF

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


def _factorization(labels, unit, Nc, dual, S):
    """Deligne primality (Mueger): a modular category is PRIME iff its only modular
    subcategories are the trivial one and itself. Search the fusion-closed subsets D
    (unit in D; closed under fusion and dual) whose S~ submatrix is non-degenerate; a
    proper nontrivial one witnesses a factorisation C = D (x) centraliser(D)."""
    supports = {(a, b): {c for c in labels if Nc(a, b, c)}
                for a in labels for b in labels}
    undecided = []
    # One exact nondegenerate proper child refutes primality; do not finish
    # the entire census before inspecting it. True/unknown still exhaust it.
    for subset in SPINE.iter_fusion_subrings(labels, unit, dual, supports):
        if not 1 < len(subset) < len(labels):
            continue
        combo = tuple(a for a in labels if a != unit and a in subset)
        sub = (unit,) + combo
        M = sympy.Matrix([[S[(a, b)] for b in sub] for a in sub])
        determinant = NF.zero_status(M.det())
        if determinant == "nonzero":                     # a modular subcategory -> not prime
            return {"prime": False, "factor_labels": sorted(combo)}
        if determinant == "unknown":
            undecided.append(sorted(combo))
    if undecided:
        return {"prime": None, "factor_labels": None,
                "undecided_candidate_subcategories": undecided,
                "blocker": "exact non-degeneracy was undecidable; primality is not established"}
    return {"prime": True, "factor_labels": None}


def _twist_galois_signature(phases):
    """The cyclotomic Galois orbit of the twist vector: theta_a -> theta_a^k for
    k in (Z/N)*, N = lcm of the twist orders. Returns the conductor N, the Galois group
    order phi(N), and the number of distinct conjugate twist multisets.

    This is not a full categorical Galois-orbit computation: collisions at the
    twist-vector level can hide distinct F/R conjugates, and the complete
    coefficient field may be larger than the twist field.
    """
    # The projection already proves every exact root and rational phase.
    # Repeating minimal-polynomial/root searches adds no independent assurance.
    N = sympy.ilcm(1, *(phase.q for phase in phases))
    orbit = {tuple(sorted((k * phase) % 1 for phase in phases))
             for k in range(1, int(N) + 1) if sympy.igcd(k, int(N)) == 1}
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
    """Exact R5 on canonical scalar N/F/R; no categorical Galois/novelty claim.

    Unsupported coordinates or a proved profile exclusion are NOT_APPLICABLE.
    Invalid data and unavailable arithmetic retain the projection's typed failures.
    """
    try:
        data = MOD.project(spec)
    except MOD.IndependentProductModularProjectionInapplicable as exc:
        return {"outcome": NOT_APPLICABLE, "profile": PROFILE,
                "detail": str(exc)}

    labels, unit, dual = data["labels"], data["unit_label"], data["dual_labels"]
    # The projection has checked every input row. Identity consumes positive
    # sparse N; explicit zeros do not change the mathematical fusion tensor.
    N = {(a, b, c): n for a, b, c, n in spec["N"] if n}

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    d = {a: NF.decode(v) for a, v in data["quantum_dimensions"].items()}
    th = {a: NF.decode(v) for a, v in data["canonical_twists"].items()}
    non = [a for a in labels if a != unit]
    gauss_phase_fraction = sympy.Rational(*data["gauss_phase_mod_1"])
    central_charge_mod8 = sympy.Rational(*data["central_charge_mod_8"])
    gauss = NF.decode(data["gauss_phase"])

    # ---- Tier A: invariants (exact, from the verified modular data) ----
    invariants = {
        "rank": len(labels),
        "FPdim": str(NF.decode(data["global_dimension_squared"])),
        "total_dimension": str(NF.decode(data["total_dimension"])),
        "gauss_phase": str(gauss),
        "gauss_root_of_unity": str(gauss),
        "gauss_phase_fraction": str(gauss_phase_fraction),
        "central_charge_mod_8": str(central_charge_mod8),
        "quantum_dimensions": {a: str(v) for a, v in d.items()},
        "twists": {a: str(v) for a, v in th.items()},
        "fusion_fingerprint": CI.canonical_json(SPINE.canonical_based_ring(
            labels, unit, [[a, b, c, n] for (a, b, c), n in N.items()])),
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
    s_egno = {(row["row_label"], row["column_label"]): NF.decode(row["exact_value"])
              for row in data["unnormalized_s_egno"]}
    S = {(a, b): s_egno[dual[a], b] for a in labels for b in labels}
    relations = {
        "factorization": _factorization(labels, unit, Nc, dual, S),   # prime? / Deligne factors
        "twist_galois_signature": _twist_galois_signature(
            [sympy.Rational(*data["twist_phases_mod_1"][a]) for a in labels]),
        "named_family": _family(len(labels), type_flags, Nc, labels, unit),  # catalogue or NOVEL
    }

    unresolved_flags = [k for k, value in type_flags.items() if value is None]
    relation_blockers = []
    if relations["factorization"].get("prime") is None:
        relation_blockers.append(relations["factorization"]["blocker"])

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
    import metamorphic_test as META

    def loadb(name):
        return META.canonical_spec(META._load(name))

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
    #   semion: pointed, abelian, self-dual; its nontrivial twist is i.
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
