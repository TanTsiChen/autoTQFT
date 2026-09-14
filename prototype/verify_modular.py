"""Modular-data checker for the legacy pseudo-unitary branch (prototype).

Given a braided fusion category (checked by the hexagon verifier), it derives
topological data exactly from (N, F, R) on the pseudo-unitary branch and checks
modularity. A positive result proves a pseudo-unitary modular tensor category,
not the existence of a compatible positive dagger structure. Full
unitarizability is a separate existential profile.

Derived data (all exact):
  d_a          Frobenius-Perron dimension (Perron eigenvector of the fusion matrices)
  theta_a      = (1/d_a) sum_c N_{aa}^c d_c R^{aa}_c            (ribbon twist)
  D            = sqrt(sum_a d_a^2)                              (total dimension)
  S_{ab}       = (1/D) sum_c N_{a* b}^c (theta_c/(theta_a theta_b)) d_c
  modular  <=>  S is non-degenerate (invertible)
  e^{2 pi i c / 8} = (1/D) sum_a d_a^2 theta_a                  (Gauss sum -> c mod 8)

The modularity and admissibility checks run as exact arithmetic in the modular
data's number field K = Q(theta) (exact_algebraic.Field): the axioms are phrased on
the *unnormalised* S~ = D*S and G~ = D*gauss so they never leave K for the nested
radical D = sqrt(D2). Complex conjugation is the field reciprocal theta -> 1/theta
(licensed by first checking, exactly, that the twists are roots of unity; d_a is
real). This is exact AND fast -- a bare minimal_polynomial on the un-reduced
(S~ T)^3 blows up, whereas domain arithmetic keeps every coefficient vector bounded.

Outcomes:
  PROVED       -- braided, pseudo-unitary, S non-degenerate, and the requested
                  modular-data identities hold. Full unitarizability remains
                  UNRESOLVED unless separately witnessed.
  NOT_MODULAR  -- braided but S is degenerate or another modular predicate fails.
                  This is a
                  classification below the requested profile, not inconsistency.
  NOT_UNITARY  -- the valid braided presentation provably lies outside the legacy
                  pseudo-unitary branch. The authoritative Julia classifier determines its
                  non-unitary rung; this legacy FP-dimensional oracle never rejects it.
  DISPROVED    -- fails a lower rung (surfaced from the hexagon/pentagon checkers)
  INPUT_* / UNSUPPORTED / UNRESOLVED as usual
The PROVED result carries the derived (d, theta, D2, central_charge_gauss).
"""
import sympy

from autotqft.verification import scalar as FC
from autotqft.backends import exact_algebraic as NF

PROFILE = "ModularTensorCategoryProfile@v1-draft"
CHECKER = "prototype-modular-checker@v0"

PROVED = "PROVED"
NOT_MODULAR = "NOT_MODULAR"
NOT_UNITARY = "NOT_UNITARY"
DISPROVED = "DISPROVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNSUPPORTED = "UNSUPPORTED"
UNRESOLVED = "UNRESOLVED"


def _res(outcome, predicate, detail, data=None):
    return {"outcome": outcome, "profile": PROFILE, "checker": CHECKER,
            "predicate": predicate, "detail": detail, "data": data or {}}


def _root_of_unity_torsion_exponent(field_degree):
    """A theorem-complete exponent for every root of unity in a degree-D field.

    If ``z`` in ``K`` has order ``n``, then ``Q(zeta_n) = Q(z)`` is a subfield
    of ``K``.  The tower law therefore forces ``phi(n)`` to divide
    ``D = [K:Q]``.  ``exact_algebraic.root_of_unity_orders_in_field_degree``
    exactly inverts the totient on every divisor of D, so their least common
    multiple is divisible by every possible order.  Consequently
    ``z**exponent == 1`` is an exact if-and-only-if torsion test for elements
    already coerced into K; there is no empirical order cutoff.
    """
    orders = NF.root_of_unity_orders_in_field_degree(field_degree)
    if not orders:
        raise ValueError(
            "a positive-degree number field has no torsion-order candidates")
    return int(sympy.ilcm(*orders))


def _quantum_dims(labels, unit, Nc):
    """Frobenius-Perron dimensions, normalised d_unit = 1. Returns a dict label -> exact value.

    d_a is the Perron eigenvalue of the fusion matrix N_a -- the largest real root of N_a's INTEGER
    characteristic polynomial, kept as a `CRootOf` (an implicit root of an integer polynomial). This
    is exact and, unlike `sympy.eigenvects` (which expands a degree>=3 char-poly into nested
    radicals whose `minimal_polynomial` blows up in Hensel lifting), keeps every downstream zero/sign
    test cheap -- so the modular checker works in any-degree number fields, not only quadratic ones.
    (Perron-Frobenius: an irreducible non-negative N_a has a real, positive, strictly-largest
    eigenvalue; N_unit = I gives d_unit = 1.)"""
    n = len(labels)
    lam = sympy.Symbol("_fp_lam")
    dims = {}
    for a in labels:
        Na = sympy.zeros(n, n)
        for j, b in enumerate(labels):
            for k, c in enumerate(labels):
                Na[j, k] += Nc(a, b, c)
        try:
            roots = sympy.real_roots(sympy.Poly(Na.charpoly(lam).as_expr(), lam))
        except (sympy.PolynomialError, NotImplementedError):
            return None
        if not roots:
            return None
        dims[a] = max(roots)
    d_unit = dims[unit]
    return {lab: dims[lab] / d_unit for lab in labels}


def _singular_over_K(labels, M, K):
    """Is the matrix M (dict (a,b) -> K element) singular over the field K? Exact
    Gaussian elimination; K is a field so every nonzero pivot inverts."""
    n = len(labels)
    rows = [[M[(labels[i], labels[j])] for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if rows[r][col] != K.zero), None)
        if piv is None:
            return True
        rows[col], rows[piv] = rows[piv], rows[col]
        inv = K.one / rows[col][col]
        for r in range(col + 1, n):
            f = rows[r][col] * inv
            if f != K.zero:
                rows[r] = [rows[r][c] - f * rows[col][c] for c in range(n)]
    return False


def _aggregate_zero_status(statuses):
    """Conjunction of exact zero decisions.

    A proved nonzero residual is decisive. Otherwise an undecided residual keeps
    the profile check unresolved; it must never be collapsed into a negative
    scientific verdict.
    """
    statuses = list(statuses)
    if "nonzero" in statuses:
        return "nonzero"
    if "unknown" in statuses:
        return "unknown"
    return "zero"


def check(spec):
    # ---- necessary condition: a valid braided fusion category (hexagon) ----
    br = FC.check_braided(spec)
    if br["outcome"] in (FC.INPUT_INVALID, FC.INPUT_INCOMPLETE, FC.UNSUPPORTED):
        return _res(br["outcome"], "braided:%s" % br["predicate"], br["detail"])
    if br["outcome"] == FC.DISPROVED:
        return _res(DISPROVED, "braided:%s" % br["predicate"],
                    "fails the braided necessary condition: " + br["detail"])
    if br["outcome"] == FC.UNRESOLVED:
        return _res(UNRESOLVED, "braided", br["detail"])

    labels, unit, Nc, F = FC.fusion_data(spec)
    dual = spec["dual"]
    Rtab = {tuple(k.split("|")): FC.exact_value(v) for k, v in spec["r_symbols"].items()}

    def R(a, b, c):
        if not Nc(a, b, c):
            return sympy.Integer(0)
        if a == unit or b == unit:
            return sympy.Integer(1)
        return Rtab.get((a, b, c), sympy.Integer(0))

    # ---- quantum dimensions ----
    d = _quantum_dims(labels, unit, Nc)
    if d is None:
        return _res(UNRESOLVED, "quantum_dimensions", "no positive Perron eigenvector found")

    # ---- legacy pseudo-unitary modular-data applicability gate ----
    # This Python path derives theta and S from FP dimensions, which is valid only
    # on the pseudo-unitary branch. A known failure therefore classifies the
    # already-verified braided object outside this legacy profile; it is not an
    # inconsistency. The Julia exact classifier owns the non-unitary rung.
    def _mod1_status(x):
        return NF.zero_status(sympy.expand(x * sympy.conjugate(x) - 1))

    def _bubble(a):
        return F(a, dual[a], a, a, unit, unit)

    # An individual reciprocal bubble is gauge-covariant for a non-self-dual
    # simple. The intrinsic squared norm is the reciprocal product for a and
    # a*, and pseudo-unitarity is DEFINED by equality of the resulting global
    # dimension with FPdim(C).
    squared_norms = {
        a: sympy.simplify(1 / (_bubble(a) * _bubble(dual[a])))
        for a in labels
    }
    norm_signs = {a: NF.exact_sign(v) for a, v in squared_norms.items()}
    undecided_norms = [a for a, sign in norm_signs.items() if sign != 1]
    if undecided_norms:
        return _res(
            UNRESOLVED, "squared_norms",
            "could not certify positive real simple-object squared norm(s): "
            + ", ".join(undecided_norms),
            {"squared_norms": {a: str(v) for a, v in squared_norms.items()}})
    global_dim = sympy.expand(sum(squared_norms.values(), sympy.Integer(0)))
    fp_global_dim = sympy.expand(sum((d[a] ** 2 for a in labels), sympy.Integer(0)))
    pseudo_status = NF.zero_status(global_dim - fp_global_dim)
    transparency = {}
    for a in labels:
        statuses = [
            NF.zero_status(sympy.expand(R(a, b, c) * R(b, a, c) - 1))
            for b in labels for c in labels if Nc(a, b, c)
        ]
        transparency[a] = (
            False if "nonzero" in statuses else
            None if "unknown" in statuses else
            True)
    transparent = [a for a in labels if transparency[a] is True]
    if any(value is None for value in transparency.values()):
        center_kind = None
    elif transparent == [unit]:
        center_kind = "trivial"
    elif len(transparent) == len(labels):
        center_kind = "symmetric"
    else:
        center_kind = "nontrivial"
    monodromy_modulus_status = _aggregate_zero_status(
        _mod1_status(R(a, b, c) * R(b, a, c))
        for (a, b, c) in Rtab if Nc(a, b, c))
    diagnostics = {
        "pseudo_unitary": pseudo_status,
        "monodromy_modulus": monodromy_modulus_status,
    }
    gate_data = {
        "fp_dimensions": {a: str(d[a]) for a in labels},
        "squared_norms": {a: str(v) for a, v in squared_norms.items()},
        "global_dimension": str(global_dim),
        "fp_global_dimension": str(fp_global_dim),
        "muger_center_kind": center_kind,
        "muger_center_simple_labels": transparent,
        "pseudo_unitary_profile_checks": diagnostics,
    }
    if pseudo_status == "nonzero":
        gate_data.update({
            "spherical_structure": "NOT_SUPPLIED",
            "spherical_structure_origin": "none",
            "ribbon_structure": "NOT_SUPPLIED",
            "ribbon_structure_origin": "none",
        })
        return _res(
            NOT_UNITARY, "pseudo_unitary_profile:global_dimension",
            "valid braided presentation is outside the legacy pseudo-unitary "
            "modular-data profile because dim(C) != FPdim(C); its direct "
            "Muger-center result is %s, but no pivotal/spherical/ribbon witness "
            "was supplied; use the Julia classifier for the exact braided rung"
            % (center_kind or "UNRESOLVED"),
            gate_data)
    if pseudo_status == "unknown":
        return _res(
            UNRESOLVED, "pseudo_unitary_profile:global_dimension",
            "could not decide the exact global-dimension equality defining "
            "pseudo-unitarity",
            gate_data)
    gate_data.update({
        "spherical_structure": "PROVED",
        "spherical_structure_origin": "canonical_from_pseudounitarity",
        "ribbon_structure": "PROVED",
        "ribbon_structure_origin": "canonical_spherical_structure_plus_braiding",
    })
    if center_kind is None:
        return _res(
            UNRESOLVED, "muger_center",
            "pseudo-unitarity is proved, but exact double-braiding transparency "
            "could not be decided for every simple object",
            gate_data)

    # ---- twists ----
    theta = {}
    for a in labels:
        theta[a] = sympy.simplify(
            sum((Nc(a, a, c) * d[c] * R(a, a, c) for c in labels), sympy.Integer(0)) / d[a])

    # ---- exact arithmetic in the modular data's number field K = Q(theta) ----
    # d, theta, S~ and G~ all live in one number field. Doing the admissibility as
    # domain arithmetic (coefficient vectors, auto-reduced and bounded) makes every
    # zero test exact AND fast: a bare minimal_polynomial on the un-reduced matrix
    # powers (e.g. (S~T)^3, mixing GoldenRatio with a root of unity) blows up.
    #
    # The S-matrix is kept unnormalised, S~ = D*S: the normalisation D = sqrt(D2)
    # is a nested radical that would leave K, so every axiom is phrased on S~ and
    # divides by the field element D2 = D^2 instead.
    try:
        K = NF.Field(list(d.values()) + list(theta.values()))
        dK = {a: K(d[a]) for a in labels}
        thK = {a: K(theta[a]) for a in labels}
    except (NF.FieldConstructionError, ValueError, TypeError) as exc:
        return _res(UNRESOLVED, "number_field",
                    "could not construct/coerce into one exact modular-data field: %s" % exc)
    thI = {a: K.one / thK[a] for a in labels}                  # 1/theta_a

    def Ksum(terms):
        s = K.zero
        for t in terms:
            s = s + t
        return s

    # T finite order: the twists must be roots of unity (Vafa).  These are all
    # orders mathematically possible in K by inverse-totient enumeration plus
    # the tower law; the finite list is a theorem, not a search cap.  Testing
    # the sorted orders individually lets the common low-order case terminate
    # early.  (One lcm exponent is equivalent but markedly slower in SymPy's
    # dense algebraic-field representation.)
    possible_torsion_orders = (
        NF.root_of_unity_orders_in_field_degree(K.degree))

    def _is_root_of_unity(xk):
        return any(
            xk ** order == K.one
            for order in possible_torsion_orders)

    t_finite = (thK[unit] == K.one) and all(_is_root_of_unity(thK[a]) for a in labels)
    twist_dual = all(thK[a] == thK[dual[a]] for a in labels)

    D2K = Ksum(dK[a] * dK[a] for a in labels)
    # S~_{ab} = sum_c N(a*,b,c) (theta_c/(theta_a theta_b)) d_c   and its conjugate
    St = {(a, b): Ksum(K(Nc(dual[a], b, c)) * thK[c] * thI[a] * thI[b] * dK[c] for c in labels)
          for a in labels for b in labels}
    cSt = {(a, b): Ksum(K(Nc(dual[a], b, c)) * thI[c] * thK[a] * thK[b] * dK[c] for c in labels)
           for a in labels for b in labels}
    GtilK = Ksum(dK[a] * dK[a] * thK[a] for a in labels)
    cGtilK = Ksum(dK[a] * dK[a] * thI[a] for a in labels)

    # ---- display data (strings only; all comparisons happen in K) ----
    D2 = sympy.expand(sum((d[a] ** 2 for a in labels), sympy.Integer(0)))
    D = sympy.sqrt(D2)
    Gtil = sympy.expand(sum((d[a] ** 2 * theta[a] for a in labels), sympy.Integer(0)))
    data = dict(gate_data)
    data.update({
        "quantum_dimensions": {a: str(d[a]) for a in labels},
        "twists": {a: str(theta[a]) for a in labels},
        "total_dimension": str(D),
        "dim_squared": str(D2),
        "gauss_tilde": str(Gtil),
        "central_charge_gauss": str(Gtil / D),
    })

    s_singular = _singular_over_K(labels, St, K)               # det S = det S~ / D^n
    if s_singular != (center_kind != "trivial"):
        return _res(
            UNRESOLVED, "canonical_modular_data:muger_center",
            "direct Muger-center and reconstructed S-determinant tests disagree",
            data)
    if s_singular:
        return _res(NOT_MODULAR, "modularity",
                    "direct double braiding has a %s Muger center and the "
                    "canonical S-matrix is degenerate: pre-modular, not modular"
                    % center_kind, data)

    # ---- modular-data admissibility (rigorous, exact in K) ----
    def matmul(P, Q):
        return {(a, b): Ksum(P[(a, x)] * Q[(x, b)] for x in labels)
                for a in labels for b in labels}

    adm = {}
    adm["S_symmetric"] = all(St[(a, b)] == St[(b, a)] for a in labels for b in labels)
    # S unitary  <=>  S~ S~^dagger = D2 I
    adm["S_unitary"] = all(
        Ksum(St[(a, x)] * cSt[(b, x)] for x in labels) == (D2K if a == b else K.zero)
        for a in labels for b in labels)
    # Verlinde: D2 N_{ab}^c = sum_x S~_ax S~_bx conj(S~_cx)/S~_0x   (S~_0x = d_x)
    verlinde = adm["S_unitary"]
    if verlinde:
        for a in labels:
            for b in labels:
                for c in labels:
                    val = Ksum(St[(a, x)] * St[(b, x)] * cSt[(c, x)] / St[(unit, x)]
                               for x in labels)
                    if val != D2K * K(Nc(a, b, c)):
                        verlinde = False
    adm["verlinde_reproduces_fusion"] = verlinde
    # S^2 = C  <=>  S~^2 = D2 C
    S2 = matmul(St, St)
    adm["S_squared_is_charge_conjugation"] = all(
        S2[(a, b)] == (D2K if b == dual[a] else K.zero) for a in labels for b in labels)
    adm["T_finite_order"] = t_finite
    # (ST)^3 = e^{2 pi i c/8} S^2  <=>  (S~ T)^3 = G~ S~^2   (T diagonal, (S~T)_ab = S~_ab theta_b)
    ST = {(a, b): St[(a, b)] * thK[b] for a in labels for b in labels}
    ST3 = matmul(matmul(ST, ST), ST)
    adm["modular_relation_ST3"] = all(ST3[(a, b)] == GtilK * S2[(a, b)]
                                      for a in labels for b in labels)
    adm["twist_dual_symmetric"] = twist_dual
    # anomaly: |gauss| = 1 (p+ p- = D^2)  <=>  G~ conj(G~) = D2.
    adm["central_charge_welldefined"] = (GtilK * cGtilK == D2K)

    # The exact applicability gate above proved pseudo-unitarity before FP
    # dimensions were used. Monodromy modulus is a separate diagnostic, not
    # part of the definition.
    adm["pseudo_unitary"] = True
    adm["monodromy_modulus"] = monodromy_modulus_status == "zero"
    data["admissibility"] = adm

    gated = ["S_symmetric", "S_unitary", "verlinde_reproduces_fusion",
             "S_squared_is_charge_conjugation", "T_finite_order", "modular_relation_ST3",
             "twist_dual_symmetric", "central_charge_welldefined",
             "pseudo_unitary"]
    failed = [k for k in gated if not adm[k]]
    if failed:
        return _res(
            UNRESOLVED, "canonical_modular_data:" + failed[0],
            "pseudo-unitary braided category proved, but the reconstructed "
            "canonical modular data failed an internal identity: "
            + ", ".join(failed),
            data)
    # Pseudo-unitarity licenses the positive spherical dimensions used above.
    # It does not construct a compatible dagger/Hermitian structure.
    data["pseudo_unitary"] = True
    data["unitarizability"] = "UNRESOLVED"
    data["assumptions"] = [
        "full unitarizability is not implied by pseudo-unitarity and is not separately certified"]
    return _res(PROVED, None,
                "a pseudo-unitary MTC: modular (S non-degenerate) + admissible (S symmetric, "
                "Verlinde, S²=C, T finite order, (ST)³, |Gauss|=D) + VERIFIED "
                "pseudo-unitarity dim(C) = FPdim(C); monodromy modulus is recorded "
                "as a separate diagnostic; "
                "full unitarizability remains unresolved", data)
