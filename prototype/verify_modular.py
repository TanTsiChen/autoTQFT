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
  PROVED       -- braided, S non-degenerate, and the modular data (built on the
                  Frobenius-Perron dimensions) is admissible: a unitary MTC UNDER the
                  recorded pseudo-unitarity assumption (categorical dim = FP dim; the
                  pivotal/spherical + ribbon structure is assumed, not reconstructed
                  from (N,F,R)). Surfaced in the result's data.assumptions.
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
    """Frobenius-Perron dimensions as the positive common eigenvector of the fusion
    matrices, normalised to d_unit = 1. Returns a dict label -> exact value. The Perron
    eigenvector is the unique one with all-real, same-sign entries; the sign is decided
    exactly (numberfield.exact_sign), not by a float threshold."""
    n = len(labels)
    Nsum = sympy.zeros(n, n)
    for a in labels:
        for j, b in enumerate(labels):
            for k, c in enumerate(labels):
                Nsum[j, k] += Nc(a, b, c)
    for _val, _mult, vecs in Nsum.eigenvects():
        for v in vecs:
            ent = [sympy.simplify(x) for x in v]
            if any(e.is_real is False for e in ent):     # a non-real eigenvector is not FP
                continue
            try:
                signs = [NF.exact_sign(e) for e in ent]
            except (TypeError, ValueError):
                continue
            if 0 in signs:
                continue
            if all(s > 0 for s in signs) or all(s < 0 for s in signs):
                u = ent[labels.index(unit)]
                return {lab: sympy.simplify(ent[i] / u) for i, lab in enumerate(labels)}
    return None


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

    labels, unit, Nc, _F = BR._fusion_and_F(spec)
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
    data["admissibility"] = adm

    gated = ["S_symmetric", "S_unitary", "verlinde_reproduces_fusion",
             "S_squared_is_charge_conjugation", "T_finite_order", "modular_relation_ST3",
             "twist_dual_symmetric", "central_charge_welldefined"]
    failed = [k for k in gated if not adm[k]]
    if failed:
        return _res(DISPROVED, "admissibility:" + failed[0],
                    "derived modular data fails admissibility: " + ", ".join(failed), data)
    # What is certified vs assumed: the quantum dimensions are the Frobenius-Perron
    # dimensions throughout, so the S/T data and this verdict are the UNITARY (pseudo-
    # unitary) modular data. The pivotal/spherical structure and the ribbon/balancing
    # axiom are not independently reconstructed from (N,F,R); "unitary" rests on that
    # assumption, recorded here as a first-class item rather than silently claimed.
    data["assumptions"] = [
        "pseudo-unitarity: quantum dimensions taken as the Frobenius-Perron dimensions "
        "(categorical dim = FP dim); pivotal/spherical structure and the ribbon/balancing "
        "axiom assumed, not independently verified from (N,F,R)"]
    return _res(PROVED, None,
                "modular (S non-degenerate) with admissible modular data on the Frobenius-"
                "Perron dimensions (S symmetric & unitary, Verlinde reproduces the fusion, "
                "S²=C, T finite order, (ST)³, |Gauss|=D) -- a unitary MTC under the recorded "
                "pseudo-unitarity assumption (data.assumptions)", data)
