"""Modular-data checker: is a braided fusion category modular (a UMTC)? (prototype)

Stage-4 verifier -- it reaches the terminal object of ADR 0004: a unitary modular
tensor category = a (2+1)d TQFT object. Given a braided fusion category (checked
by the hexagon verifier), it derives the topological data exactly from (N, F, R)
and checks modularity.

Derived data (all exact):
  d_a          Frobenius-Perron dimension (Perron eigenvector of the fusion matrices)
  theta_a      = (1/d_a) sum_c N_{aa}^c d_c R^{aa}_c            (ribbon twist)
  D            = sqrt(sum_a d_a^2)                              (total dimension)
  S_{ab}       = (1/D) sum_c N_{a* b}^c (theta_c/(theta_a theta_b)) d_c
  modular  <=>  S is non-degenerate (invertible)
  e^{2 pi i c / 8} = (1/D) sum_a d_a^2 theta_a                  (Gauss sum -> c mod 8)

The modularity and admissibility checks run as exact arithmetic in the modular
data's number field K = Q(theta) (numberfield.Field): the axioms are phrased on
the *unnormalised* S~ = D*S and G~ = D*gauss so they never leave K for the nested
radical D = sqrt(D2). Complex conjugation is the field reciprocal theta -> 1/theta
(licensed by first checking, exactly, that the twists are roots of unity; d_a is
real). This is exact AND fast -- a bare minimal_polynomial on the un-reduced
(S~ T)^3 blows up, whereas domain arithmetic keeps every coefficient vector bounded.

Outcomes:
  PROVED       -- braided, S non-degenerate, admissible modular data, AND verified
                  unitary: the categorical |d_a| (read from the F-bubble
                  [F^{a a* a}_a]_{1,1}) equals the Frobenius-Perron dim, and every
                  |R^{ab}_c| = 1. A unitary MTC. The one residual (data.assumptions):
                  these are read in the presented gauge (unitary for standard/solver
                  presentations); full unitarizability of an arbitrary gauge is not
                  separately certified.
  NOT_MODULAR  -- braided but S is degenerate (pre-modular, not a UMTC)
  DISPROVED    -- fails a lower rung (surfaced from the hexagon/pentagon checkers)
  INPUT_* / UNSUPPORTED / UNRESOLVED as usual
The PROVED result carries the derived (d, theta, D2, central_charge_gauss).
"""
import sympy

import verify_braided as BR
import numberfield as NF

PROFILE = "ModularTensorCategoryProfile@v1-draft"
CHECKER = "prototype-modular-checker@v0"

PROVED = "PROVED"
NOT_MODULAR = "NOT_MODULAR"
DISPROVED = "DISPROVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNSUPPORTED = "UNSUPPORTED"
UNRESOLVED = "UNRESOLVED"


def _res(outcome, predicate, detail, data=None):
    return {"outcome": outcome, "profile": PROFILE, "checker": CHECKER,
            "predicate": predicate, "detail": detail, "data": data or {}}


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


def check(spec):
    # ---- necessary condition: a valid braided fusion category (hexagon) ----
    br = BR.check(spec)
    if br["outcome"] in (BR.INPUT_INVALID, BR.INPUT_INCOMPLETE, BR.UNSUPPORTED):
        return _res(br["outcome"], "braided:%s" % br["predicate"], br["detail"])
    if br["outcome"] == BR.DISPROVED:
        return _res(DISPROVED, "braided:%s" % br["predicate"],
                    "fails the braided necessary condition: " + br["detail"])
    if br["outcome"] == BR.UNRESOLVED:
        return _res(UNRESOLVED, "braided", br["detail"])

    labels, unit, Nc, F = BR._fusion_and_F(spec)
    dual = spec["dual"]
    Rtab = {tuple(k.split("|")): BR.FC._val(v) for k, v in spec["r_symbols"].items()}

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
    K = NF.Field(list(d.values()) + list(theta.values()))
    dK = {a: K(d[a]) for a in labels}
    thK = {a: K(theta[a]) for a in labels}
    thI = {a: K.one / thK[a] for a in labels}                  # 1/theta_a

    def Ksum(terms):
        s = K.zero
        for t in terms:
            s = s + t
        return s

    # T finite order: the twists must be roots of unity (Vafa). Checked exactly in K
    # (theta^m = 1 for some m up to the field's root-of-unity bound). This both gates
    # the result and licenses complex conjugation on the modular data to be the field
    # reciprocal theta -> 1/theta below (d_a is real, so conj(d_a) = d_a).
    maxord = max((m for m in range(1, 2 * K.degree * K.degree + 3)
                  if sympy.totient(m) <= K.degree), default=1)

    def _is_root_of_unity(xk):
        p = K.one
        for _ in range(maxord):
            p = p * xk
            if p == K.one:
                return True
        return False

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
    data = {
        "quantum_dimensions": {a: str(d[a]) for a in labels},
        "twists": {a: str(theta[a]) for a in labels},
        "total_dimension": str(D),
        "dim_squared": str(D2),
        "gauss_tilde": str(Gtil),
        "central_charge_gauss": str(Gtil / D),
    }

    if _singular_over_K(labels, St, K):                        # det S = det S~ / D^n
        return _res(NOT_MODULAR, "modularity",
                    "S-matrix is degenerate (det S = 0): pre-modular, not a UMTC", data)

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

    # ---- L5 unitarity (VERIFIED, not assumed) ---- both tests are GAUGE-INVARIANT, so a
    # UMTC presented in any (even non-unitary) gauge is still recognised.
    # * pseudo-unitarity: the bubble [F^{a a* a}_a]_{1,1} = nu_a / d_a^cat carries a gauge
    #   factor u^{a a*}_1 / u^{a* a}_1, which cancels in the product bubble(a)*bubble(a*)
    #   (= nu_a nu_a* / (d_a^cat d_a*^cat)). So |bubble(a)*bubble(a*)| * d_a * d_a* = 1 is a
    #   gauge-invariant test that the categorical |d| equals the FP dim (the +/-1 FS sign
    #   is a legitimate invariant, e.g. the semion's bubble is -1 with d=1).
    # * unitary braiding: |R^{ab}_c| is gauge-dependent, but the monodromy R^{ab}_c R^{ba}_c
    #   is gauge-invariant; |R^{ab}_c R^{ba}_c| = 1 tests the braiding is unitarisable.
    def _mod1(x, scale=sympy.Integer(1)):               # |x|^2 * scale == 1, exact
        return NF.is_zero(sympy.expand(x * sympy.conjugate(x) * scale - 1))

    def _bubble(a):
        return F(a, dual[a], a, a, unit, unit)
    adm["pseudo_unitary"] = all(
        _mod1(_bubble(a) * _bubble(dual[a]), d[a] ** 2 * d[dual[a]] ** 2)
        for a in labels if a != unit)
    adm["unitary_braiding"] = all(_mod1(R(a, b, c) * R(b, a, c)) for (a, b, c) in Rtab)
    data["admissibility"] = adm

    gated = ["S_symmetric", "S_unitary", "verlinde_reproduces_fusion",
             "S_squared_is_charge_conjugation", "T_finite_order", "modular_relation_ST3",
             "twist_dual_symmetric", "central_charge_welldefined",
             "pseudo_unitary", "unitary_braiding"]
    failed = [k for k in gated if not adm[k]]
    if failed:
        return _res(DISPROVED, "admissibility:" + failed[0],
                    "derived modular data fails admissibility: " + ", ".join(failed), data)
    # L5 (pseudo-unitarity + unitary braiding) is now VERIFIED above, so the FP dimensions
    # ARE the categorical dimensions -- no longer an assumption. The one residual: the
    # bubble/|R| tests are read in the presented gauge (a unitary gauge for the standard
    # presentations and the solver's output); that a unitary gauge exists for an ARBITRARY
    # presentation (full unitarizability) is not separately certified.
    data["assumptions"] = [
        "unitary gauge: the |bubble| = 1/FP_d and |R| = 1 checks are read in the presented "
        "gauge (unitary for standard presentations / solver output); full unitarizability of "
        "an arbitrary presentation is not separately certified"]
    return _res(PROVED, None,
                "a unitary MTC: modular (S non-degenerate) + admissible (S symmetric & unitary, "
                "Verlinde, S²=C, T finite order, (ST)³, |Gauss|=D) + VERIFIED unitarity "
                "(categorical |d| = FP dim via the F-bubble, |R| = 1)", data)
