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
    return _res(PROVED, None, "braided and S non-degenerate: a UMTC (TQFT object)", data)
