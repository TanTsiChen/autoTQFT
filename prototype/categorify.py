"""Categorification solver (prototype, P3): does a fusion ring admit F-symbols?

L1, per ADR 0006 (solver proposes / checker certifies). Given a based ring
(N, unit, dual) with NO F-symbols, PROPOSE F-symbols by solving the pentagon
equations (an untrusted method: sympy.solve), then have each candidate
independently CERTIFIED by the exact L0 pentagon checker
(verify_fusion_category). Trust rests on the checker, not the solver. A cheap
d-number obstruction (obstructions.py) can refute categorifiability before the
solve.

Outcomes:
  CATEGORIFIABLE     -- >= 1 non-degenerate, checker-verified categorification;
                        returns the F-symbol witnesses and the branch count.
  NOT_CATEGORIFIABLE -- a cheap obstruction refutes it (FPdim not a d-number).
  UNRESOLVED         -- neither a verified solution nor a cheap refutation (a
                        Gröbner non-existence certificate is future work).
  UNSUPPORTED        -- multiplicity N>1 (v1 is multiplicity-free).
  INPUT_INVALID / INPUT_INCOMPLETE -- not a valid based ring.

NOT A COMPLETENESS ORACLE / NOT FOR PIPELINE USE. This is a proposer: sympy.solve can
silently under-enumerate, so `n_solutions`/`witnesses` are NOT a complete list (every
result carries completeness_certified=False). It fails honest (a no-solution outcome is
UNRESOLVED, never a false NOT_CATEGORIFIABLE), but the discovery loop and any
completeness claim must use `completeness.enumerate_categorifications`, which carries a
0-dim Groebner certificate + Singular cross-check. This module is for development /
self-tests only.
"""
import sympy

import verify_based_ring as VBR
import verify_fusion_category as FC
import obstructions as OB

PROFILE = "CategorificationProfile@v0-draft"
SOLVER = "prototype-pentagon-solver@v0"

CATEGORIFIABLE = "CATEGORIFIABLE"
NOT_CATEGORIFIABLE = "NOT_CATEGORIFIABLE"
UNRESOLVED = "UNRESOLVED"
UNSUPPORTED = "UNSUPPORTED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"


def _res(outcome, detail, **extra):
    # completeness_certified is always False: this is a PROPOSER (untrusted sympy.solve),
    # its n_solutions/witnesses are NOT a completeness certificate. The pipeline must use
    # completeness.enumerate_categorifications (0-dim Groebner + Singular vdim) for a
    # certified count. See the module banner.
    d = {"outcome": outcome, "profile": PROFILE, "solver": SOLVER,
         "certified_by": FC.CHECKER, "completeness_certified": False, "detail": detail}
    d.update(extra)
    return d


def _build_pentagon(labels, unit, Nc):
    """The unknown all-non-unit F-symbols and the pentagon equations of a fusion
    ring. Returns (keys, non, X, U, F, eqs): the vertex keys, the non-unit labels,
    the sympy unknowns X, the key->symbol map U, the F-symbol accessor F, and the
    set of pentagon residues (each must vanish). Shared by the solver and the
    completeness enumerator (R4)."""
    keys = []
    non = [x for x in labels if x != unit]
    for a in non:
        for b in non:
            for c in non:
                for d in labels:
                    for e in labels:
                        for f in labels:
                            if Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d):
                                keys.append((a, b, c, d, e, f))
    X = sympy.symbols("x0:%d" % max(len(keys), 1))
    U = dict(zip(keys, X))

    def F(a, b, c, d, e, f):
        if not (Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d)):
            return sympy.Integer(0)
        if a == unit:
            return sympy.Integer(1) if (e == b and f == d) else sympy.Integer(0)
        if b == unit:
            return sympy.Integer(1) if (e == a and f == c) else sympy.Integer(0)
        if c == unit:
            return sympy.Integer(1) if (e == d and f == b) else sympy.Integer(0)
        return U.get((a, b, c, d, e, f), sympy.Integer(0))

    eqs = set()
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    for e in labels:
                        for f in labels:
                            for g in labels:
                                for k in labels:
                                    for ll in labels:
                                        lhs = F(f, c, d, e, g, ll) * F(a, b, ll, e, f, k)
                                        rhs = sum((F(a, b, c, g, f, h) * F(a, h, d, e, g, k)
                                                   * F(b, c, d, k, h, ll) for h in labels),
                                                  sympy.Integer(0))
                                        r = sympy.expand(lhs - rhs)
                                        if r != 0:
                                            eqs.add(r)
    return keys, non, X, U, F, eqs


def solve(spec):
    br = VBR.check(spec)
    if br["outcome"] in (VBR.INPUT_INVALID, VBR.INPUT_INCOMPLETE):
        return _res(br["outcome"], "not a valid based ring: " + br["detail"])
    if br["outcome"] == VBR.DISPROVED:
        return _res(INPUT_INVALID, "not a valid based ring: " + br["detail"])

    labels = spec["basis_labels"]
    unit = spec["unit_label"]
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in spec["fusion_coefficients"]}
    for e in spec["fusion_coefficients"]:
        if e["n"] > 1:
            return _res(UNSUPPORTED, "multiplicity N>1 at (%s,%s,%s); v1 is multiplicity-free"
                        % (e["a"], e["b"], e["c"]))

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    # Cheap refutation first.  scientific-ref:
    # Ostrik_FPdim_d_number@arxiv_0810_3242v2
    # The d-number obstruction is Corollary 1.3; commutativity is not
    # required for a plain fusion categorification, so we ignore it here.
    ob = OB.check(spec)
    dn = next((c for c in ob.get("conditions", []) if c["name"] == "fpdim_is_d_number"), None)
    if dn is not None and dn["passed"] is False:
        return _res(NOT_CATEGORIFIABLE,
                    "cheap refutation: FPdim(C) is not a d-number "
                    "(Ostrik, arXiv:0810.3242v2, Corollary 1.3)",
                    certificate=dn)

    # ---- unknown all-non-unit F-symbols and the pentagon equations ----
    keys, non, X, U, F, eqs = _build_pentagon(labels, unit, Nc)

    if not keys:                                        # pointed rank-1: trivial
        cand = FC.as_fusion_spec(spec)
        cand["f_symbols"] = {}
        if FC.check(cand)["outcome"] == FC.PROVED:
            return _res(CATEGORIFIABLE, "trivial (no non-unit F-symbols)",
                        n_solutions=1, witnesses=[{}])

    try:
        sols = sympy.solve(list(eqs), list(X), dict=True) if eqs else [{}]
    except Exception as exc:                            # noqa: BLE001
        return _res(UNRESOLVED, "pentagon solve failed/did not terminate: %s" % exc)

    verified = []
    for s in sols:
        subs = {x: sympy.simplify((s.get(x, x)).subs({y: 1 for y in X})) for x in X}
        fsyms = {"%s|%s|%s|%s|%s|%s" % k: str(subs[U[k]]) for k in keys}
        cand = FC.as_fusion_spec(spec)
        cand["f_symbols"] = fsyms
        if FC.check(cand)["outcome"] != FC.PROVED:
            continue
        if not _nondegenerate(labels, unit, Nc, subs, U, keys):
            continue
        if fsyms not in verified:
            verified.append(fsyms)

    if verified:
        return _res(CATEGORIFIABLE,
                    "%d checker-verified categorification branch(es)" % len(verified),
                    n_solutions=len(verified), witnesses=verified)
    return _res(UNRESOLVED,
                "no non-degenerate checker-verified solution and no cheap refutation; "
                "a Gröbner non-existence certificate is future work")


def _nondegenerate(labels, unit, Nc, subs, U, keys):
    """Every F-matrix [F^{abc}_d]_{ef} must be invertible (a fusion category, not a
    degenerate pentagon solution)."""
    def Fval(a, b, c, d, e, f):
        if not (Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d)):
            return sympy.Integer(0)
        if a == unit:
            return sympy.Integer(1) if (e == b and f == d) else sympy.Integer(0)
        if b == unit:
            return sympy.Integer(1) if (e == a and f == c) else sympy.Integer(0)
        if c == unit:
            return sympy.Integer(1) if (e == d and f == b) else sympy.Integer(0)
        return subs.get(U.get((a, b, c, d, e, f)), sympy.Integer(0))

    for a in [x for x in labels if x != unit]:
        for b in [x for x in labels if x != unit]:
            for c in [x for x in labels if x != unit]:
                for d in labels:
                    es = [e for e in labels if Nc(a, b, e) and Nc(e, c, d)]
                    fs = [f for f in labels if Nc(b, c, f) and Nc(a, f, d)]
                    if not es or len(es) != len(fs):
                        continue
                    M = sympy.Matrix([[Fval(a, b, c, d, e, f) for f in fs] for e in es])
                    if sympy.simplify(M.det()) == 0:
                        return False
    return True
