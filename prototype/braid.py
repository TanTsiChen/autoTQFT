"""Braiding solver (prototype, L2): does a fusion category admit R-symbols? (ADR 0008)

Given a fusion category (N + F, verified by the pentagon checker), PROPOSE R-symbols
by solving the hexagon equations (untrusted: sympy.solve), then have each candidate
independently CERTIFIED by the exact hexagon checker (`verify_braided`) and, where it
holds, the modular checker (`verify_modular`). Trust rests on the checkers, not the
solver -- the L2 analogue of `categorify` (which solves the pentagon for F). This is
the step from a fusion category to a braided category and, on the legacy
pseudo-unitary branch, a pseudo-unitary MTC. Full unitarizability is separate.

Outcomes:
  BRAIDABLE      -- >= 1 checker-verified braiding; returns the R-symbol witnesses,
                    each tagged by the pseudo-unitary modular-data profile.
  NOT_BRAIDABLE  -- no non-degenerate checker-verified braiding (e.g. the fusion is
                    non-commutative, so no braiding can exist).
  UNSUPPORTED    -- multiplicity N>1 (v1 is multiplicity-free).
  INPUT_*        -- not a valid fusion category (surfaced from the pentagon checker).

NOT A COMPLETENESS ORACLE / NOT FOR PIPELINE USE. This is a proposer: sympy.solve can
silently under-enumerate, so `n_braidings`/`witnesses` are NOT a complete list (every
result carries completeness_certified=False), and a no-solution outcome is UNRESOLVED
(never a false NOT_BRAIDABLE) unless the fusion is non-commutative. The discovery loop
and any completeness claim must use `braid_completeness.enumerate_braidings`, which
carries a 0-dim Groebner certificate + Singular cross-check. This module is for
development / self-tests only.
"""
import sympy

import verify_fusion_category as FC
import verify_braided as BR
import verify_modular as MOD
import numberfield as NF

PROFILE = "BraidingSolver@v0-draft"
SOLVER = "prototype-hexagon-solver@v0"

BRAIDABLE = "BRAIDABLE"
NOT_BRAIDABLE = "NOT_BRAIDABLE"
UNSUPPORTED = "UNSUPPORTED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNRESOLVED = "UNRESOLVED"


def _res(outcome, detail, **extra):
    # completeness_certified is always False: this is a PROPOSER (untrusted sympy.solve),
    # its n_braidings/witnesses are NOT a completeness certificate. The pipeline must use
    # braid_completeness.enumerate_braidings (0-dim Groebner + Singular vdim) for a
    # certified count. See the module banner.
    d = {"outcome": outcome, "profile": PROFILE, "solver": SOLVER,
         "certified_by": BR.CHECKER, "completeness_certified": False, "detail": detail}
    d.update(extra)
    return d


def _build_hexagon(labels, unit, Nc, F):
    """The unknown R-symbols and the hexagon equations of a fusion category (N + F
    fixed). Returns (keys, X, U, R, Rinv, eqs): the R-symbol vertex keys R^{ab}_c
    (a,b non-unit, c in a*b; unit-leg R = 1), the sympy unknowns X, the key->symbol
    map U, the R / R^{-1} accessors, and the set of hexagon residues (each must
    vanish). Shared by the solver (`solve`) and the completeness enumerator
    (`braid_completeness`) -- the L2 analogue of `categorify._build_pentagon`."""
    keys = [(a, b, c) for a in labels if a != unit for b in labels if b != unit
            for c in labels if Nc(a, b, c)]
    X = sympy.symbols("r0:%d" % max(len(keys), 1))
    U = dict(zip(keys, X))

    def R(a, b, c):
        if not Nc(a, b, c):
            return sympy.Integer(0)
        if a == unit or b == unit:
            return sympy.Integer(1)
        return U.get((a, b, c), sympy.Integer(0))

    def Rinv(a, b, c):
        v = R(a, b, c)
        return sympy.Integer(0) if v == 0 else 1 / v

    eqs = set()
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    for e in labels:
                        if not Nc(e, b, d):
                            continue
                        for g in labels:
                            if not Nc(a, g, d):
                                continue
                            F0 = F(a, c, b, d, e, g)
                            lhs1 = R(c, a, e) * F0 * R(c, b, g)
                            lhs2 = Rinv(a, c, e) * F0 * Rinv(b, c, g)
                            rhs1 = rhs2 = sympy.Integer(0)
                            for f in labels:
                                fac = F(c, a, b, d, e, f) * F(a, b, c, d, f, g)
                                if fac == 0:
                                    continue
                                rhs1 += fac * R(c, f, d)
                                rhs2 += fac * Rinv(f, c, d)
                            for lhs, rhs in ((lhs1, rhs1), (lhs2, rhs2)):
                                r = sympy.expand(sympy.together(lhs - rhs))
                                num = sympy.numer(r) if r.is_rational_function() else r
                                if num != 0:
                                    eqs.add(num)
    return keys, X, U, R, Rinv, eqs


def solve(spec):
    fc = FC.check(spec)
    if fc["outcome"] in (FC.INPUT_INVALID, FC.INPUT_INCOMPLETE):
        return _res(fc["outcome"], "not a valid fusion category: " + fc["detail"])
    if fc["outcome"] == FC.UNSUPPORTED:
        return _res(UNSUPPORTED, fc["detail"])
    if fc["outcome"] == FC.DISPROVED:
        return _res(INPUT_INVALID, "not a valid fusion category: " + fc["detail"])
    if fc["outcome"] == FC.UNRESOLVED:
        return _res(UNRESOLVED, "fusion-category verification unresolved: " + fc["detail"])

    labels, unit, Nc, F = BR._fusion_and_F(spec)
    keys, X, U, R, Rinv, eqs = _build_hexagon(labels, unit, Nc, F)

    if not keys:                                        # nothing to brace (rank-1)
        cand = BR.as_braided_spec(spec)
        cand["r_symbols"] = {}
        br = BR.check(cand)
        if br["outcome"] == BR.PROVED:
            return _res(BRAIDABLE, "trivial (no non-unit R-symbols)", n_braidings=1,
                        witnesses=[_witness({}, cand)])
        return _res(UNRESOLVED,
                    "the unique trivial braiding was not certified by the hexagon checker "
                    "(%s: %s)" % (br["outcome"], br["detail"]))

    try:
        sols = sympy.solve(list(eqs), list(X), dict=True) if eqs else [{}]
    except Exception as exc:                            # noqa: BLE001
        return _res(UNRESOLVED, "hexagon solve failed: %s" % exc)

    verified = []
    for s in sols:
        rsyms = {}
        ok = True
        for k in keys:
            val = sympy.simplify(s.get(U[k], U[k]))
            if getattr(val, "free_symbols", set()):     # undetermined -> skip this branch
                ok = False
                break
            if val == 0:                                # a zero braiding eigenvalue is degenerate
                ok = False
                break
            val = NF.as_root_of_unity(val) or val       # canonicalise (R is cyclotomic): fast exact verify
            rsyms["%s|%s|%s" % k] = str(val)
        if not ok:
            continue
        cand = BR.as_braided_spec(spec)
        cand["r_symbols"] = rsyms
        if BR.check(cand)["outcome"] != BR.PROVED:
            continue
        if rsyms not in [w["r_symbols"] for w in verified]:
            verified.append(_witness(rsyms, cand))

    if verified:
        n_mod = sum(1 for w in verified if w["modular"] is True)
        return _res(BRAIDABLE, "%d checker-verified braiding(s), %d modular"
                    % (len(verified), n_mod), n_braidings=len(verified), witnesses=verified)
    # No braiding found. Only NON-COMMUTATIVE fusion lets us claim none EXISTS (sound);
    # otherwise sympy.solve may simply have under-enumerated, so the honest verdict is
    # UNRESOLVED, never a false NOT_BRAIDABLE. (braid_completeness gives the certified
    # verdict via a 0-dim Groebner basis; this solver is a proposer, not an oracle.)
    if any(Nc(a, b, c) != Nc(b, a, c) for a in labels for b in labels for c in labels):
        return _res(NOT_BRAIDABLE, "the fusion ring is non-commutative; no braiding exists")
    return _res(UNRESOLVED,
                "no checker-verified braiding found, but sympy.solve is not a completeness "
                "certificate (it can silently under-enumerate); use braid_completeness for a "
                "certified verdict")


def _witness(rsyms, cand):
    """Tag a verified braiding with the legacy pseudo-unitary MTC classifier."""
    m = MOD.check(cand)
    modular = (True if m["outcome"] == MOD.PROVED
               else False if m["outcome"] == MOD.NOT_MODULAR
               else None)
    return {"r_symbols": rsyms, "modular": modular,
            "modular_outcome": m["outcome"], "modular_detail": m["detail"],
            "gauss_phase": m["data"].get("central_charge_gauss")
            if modular is True else None}


if __name__ == "__main__":
    import json
    import os

    here = os.path.dirname(os.path.abspath(__file__))

    def load(name):
        with open(os.path.join(here, "fixtures", "braided", name + ".json")) as fh:
            return json.load(fh)

    # Strip the R-symbols from a braided fixture -> a bare fusion category -> re-solve
    # the hexagon and check the known braiding is recovered.
    print("L2 braiding solver (hexagon):")
    for name in ["fibonacci", "semion", "ising"]:
        spec = load(name)
        fc = {k: v for k, v in spec.items() if k != "r_symbols"}
        r = solve(fc)
        n, nm = r.get("n_braidings"), sum(1 for w in r.get("witnesses", []) if w["modular"])
        print("  %-10s %-14s braidings=%s modular=%s" % (name, r["outcome"], n, nm))
        assert r["outcome"] == BRAIDABLE and n and n >= 1, (name, r)
        assert nm >= 1, (name, "expected a modular braiding")

    print("all L2 braiding self-tests passed")
