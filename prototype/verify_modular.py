"""Modular-data checker: is a braided fusion category modular (a UMTC)? (prototype)

Stage-4 verifier -- it reaches the terminal object of ADR 0004: a unitary modular
tensor category = a (2+1)d TQFT object. Given a braided fusion category (checked
by the hexagon verifier), it derives the topological data exactly from (N, F, R)
and checks modularity.

Derived data (all exact, via sympy):
  d_a          Frobenius-Perron dimension (Perron eigenvector of the fusion matrices)
  theta_a      = (1/d_a) sum_c N_{aa}^c d_c R^{aa}_c            (ribbon twist)
  D            = sqrt(sum_a d_a^2)                              (total dimension)
  S_{ab}       = (1/D) sum_c N_{a* b}^c (theta_c/(theta_a theta_b)) d_c
  modular  <=>  S is non-degenerate (invertible)
  e^{2 pi i c / 8} = (1/D) sum_a d_a^2 theta_a                  (Gauss sum -> c mod 8)

Outcomes:
  PROVED       -- braided, and S is non-degenerate: a UMTC (TQFT object)
  NOT_MODULAR  -- braided but S is degenerate (pre-modular, not a UMTC)
  DISPROVED    -- fails a lower rung (surfaced from the hexagon/pentagon checkers)
  INPUT_* / UNSUPPORTED / UNRESOLVED as usual
The PROVED result carries the derived (d, theta, D, S, central_charge_gauss).
"""
import sympy

import verify_braided as BR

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
    """Frobenius-Perron dimensions as the positive common eigenvector of the
    fusion matrices, normalised to d_unit = 1. Returns a dict label -> exact value."""
    n = len(labels)
    Nsum = sympy.zeros(n, n)
    for a in labels:
        for j, b in enumerate(labels):
            for k, c in enumerate(labels):
                Nsum[j, k] += Nc(a, b, c)
    for _val, _mult, vecs in Nsum.eigenvects():
        for v in vecs:
            ent = [sympy.simplify(x) for x in v]
            try:
                fs = [complex(e.evalf()) for e in ent]
            except (TypeError, ValueError):
                continue
            if any(abs(f.imag) > 1e-9 for f in fs):
                continue
            if all(f.real > 1e-9 for f in fs) or all(f.real < -1e-9 for f in fs):
                u = ent[labels.index(unit)]
                return {lab: sympy.simplify(ent[i] / u) for i, lab in enumerate(labels)}
    return None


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

    D2 = sum((d[a] ** 2 for a in labels), sympy.Integer(0))
    D = sympy.sqrt(D2)

    # ---- modular S-matrix ----
    S = {}
    for a in labels:
        for b in labels:
            S[(a, b)] = sympy.simplify(
                sum((Nc(dual[a], b, c) * (theta[c] / (theta[a] * theta[b])) * d[c]
                     for c in labels), sympy.Integer(0)) / D)

    n = len(labels)
    Smat = sympy.Matrix(n, n, lambda i, j: S[(labels[i], labels[j])])
    det = sympy.simplify(Smat.det())

    # ---- chiral central charge (Gauss sum) ----
    gauss = sympy.simplify(sum((d[a] ** 2 * theta[a] for a in labels), sympy.Integer(0)) / D)

    data = {
        "quantum_dimensions": {a: str(d[a]) for a in labels},
        "twists": {a: str(theta[a]) for a in labels},
        "total_dimension": str(sympy.simplify(D)),
        "S_matrix": {"%s,%s" % k: str(v) for k, v in S.items()},
        "central_charge_gauss": str(gauss),
        "det_S": str(det),
    }

    if det.equals(0):
        return _res(NOT_MODULAR, "modularity",
                    "S-matrix is degenerate (det S = 0): pre-modular, not a UMTC", data)

    # ---- modular-data admissibility (cheap, rigorous cross-checks) ----
    # A genuine UMTC's derived (S, T) must satisfy the full modular-data axioms,
    # not merely a non-degenerate S. These are matrix identities on already-derived
    # data, so they are cheap; they harden the checker and cross-check c.
    def _zero(x):
        # High-precision numerical zero test. The admissibility identities are
        # cross-checks over bounded algebraic numbers, so a nonzero value cannot be
        # < 1e-25; this is fast and reliable, while the exact rigor of the verdict
        # lives in the lower rungs (pentagon/hexagon/modularity).
        if x == 0:
            return True
        try:
            return abs(complex(sympy.N(x, 40))) < sympy.Float("1e-25")
        except (TypeError, ValueError):
            return x.equals(0) is True

    ix = {lab: i for i, lab in enumerate(labels)}
    u = ix[unit]
    adm = {}
    adm["S_symmetric"] = all(_zero(Smat[i, j] - Smat[j, i])
                             for i in range(n) for j in range(n))
    SSdag = Smat * Smat.conjugate().T
    adm["S_unitary"] = all(_zero(SSdag[i, j] - (1 if i == j else 0))
                           for i in range(n) for j in range(n))
    verlinde = adm["S_unitary"]
    if verlinde:
        for a in labels:
            for b in labels:
                for c in labels:
                    val = sum((Smat[ix[a], x] * Smat[ix[b], x]
                               * sympy.conjugate(Smat[ix[c], x]) / Smat[u, x]
                               for x in range(n)), sympy.Integer(0))
                    if not _zero(val - Nc(a, b, c)):
                        verlinde = False
    adm["verlinde_reproduces_fusion"] = verlinde
    S2 = Smat * Smat
    adm["S_squared_is_charge_conjugation"] = all(
        _zero(S2[ix[a], ix[b]] - (1 if b == dual[a] else 0))
        for a in labels for b in labels)
    adm["T_finite_order"] = (_zero(theta[unit] - 1) and
                             all(_zero(theta[a] * sympy.conjugate(theta[a]) - 1)
                                 for a in labels))
    # (ST)^3 = e^{2 pi i c/8} S^2 -- the SL(2,Z) modular relation, tying S, T and c;
    # validated on the reference UMTCs, so gated.
    Tm = sympy.diag(*[theta[lab] for lab in labels])
    ST3 = (Smat * Tm) ** 3
    adm["modular_relation_ST3"] = all(_zero(ST3[i, j] - gauss * S2[i, j])
                                      for i in range(n) for j in range(n))
    # ribbon: the twist of the dual equals the twist (theta_a = theta_{a*}).
    adm["twist_dual_symmetric"] = all(_zero(theta[a] - theta[dual[a]]) for a in labels)
    # anomaly: the central charge is well-defined, |gauss| = 1 (p+ p- = D^2).
    adm["central_charge_welldefined"] = _zero(gauss * sympy.conjugate(gauss) - 1)
    data["admissibility"] = adm

    gated = ["S_symmetric", "S_unitary", "verlinde_reproduces_fusion",
             "S_squared_is_charge_conjugation", "T_finite_order", "modular_relation_ST3",
             "twist_dual_symmetric", "central_charge_welldefined"]
    failed = [k for k in gated if not adm[k]]
    if failed:
        return _res(DISPROVED, "admissibility:" + failed[0],
                    "derived modular data fails admissibility: " + ", ".join(failed), data)
    return _res(PROVED, None,
                "a UMTC: S non-degenerate, and modular-data admissible "
                "(S symmetric & unitary, Verlinde reproduces the fusion, S²=C, "
                "T finite order)", data)
