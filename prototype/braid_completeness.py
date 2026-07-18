"""Completeness of braidings (prototype, L2 -- the hexagon analogue of R4).

`braid.solve` finds braidings of a fusion category but (like `categorify`) does not
certify the list is *complete*, and its `sympy.solve` can silently fail to enumerate
(returning nothing where solutions exist). This enumerates the braidings with a
completeness certificate, mirroring `completeness` (the pentagon/R4 enumerator):

  1. the hexagon equations (`braid._build_hexagon`) constrain the R-symbols, with the
     F-symbols FIXED (a given categorification from L1);
  2. NO gauge-fix is needed. The residual (F-preserving) gauge acts on R by
     R~^{ab}_c = (u^{ab}_c / u^{ba}_c) R^{ab}_c, and the continuous "diagonal" gauge
     u^{ab}_c = lambda_a lambda_b / lambda_c -- which preserves every F -- acts
     TRIVIALLY on R (the ratio is 1). So the R-variety is generically already discrete;
  3. a Groebner basis certifies the hexagon ideal is 0-DIMENSIONAL -- finitely many
     braidings, so the enumeration is COMPLETE. We do not ASSUME this: we CHECK it,
     and if a residual positive-dimensional component remains we report UNRESOLVED
     rather than a silent count;
  4. each solution is checker-verified (`verify_braided` PROVED, every R^{ab}_c != 0)
     and tagged modular (`verify_modular` -- a UMTC, with its central charge c).

Outcomes:
  COMPLETE     -- k braidings, Groebner-0-dim-certified complete; witnesses tagged
                  modular / not, each with its central charge where modular.
  NONE         -- the fusion is non-commutative (no braiding can exist): k = 0,
                  complete a priori (a braiding needs N^c_{ab} = N^c_{ba}).
  UNRESOLVED   -- the hexagon ideal is not 0-dimensional, or the Groebner/solve did
                  not terminate. Completeness is NOT certified -- and this is reported,
                  never silently returned as 0 braidings.
  UNSUPPORTED  -- multiplicity N>1 (v1 is multiplicity-free).
  INPUT_INVALID / INPUT_INCOMPLETE -- not a valid fusion category (from the checker).

Assurance (docs/CREDIBILITY_GRADING.md): the sympy path is E2. When the optional
Singular backend is present it independently re-computes the hexagon ideal's dim and,
saturated by the R-non-degeneracy, its `vdim` -- the exact braiding count -- raising a
matching count to E3 (EXACT_CROSS_CHECKED). Singular is UNTRUSTED: it only
cross-checks; every braiding is hexagon-verified by the exact checker.
"""
import sympy

import verify_fusion_category as FC
import verify_braided as BR
import verify_modular as MOD
import braid as L2
import numberfield as NF
import singular_backend as SB

PROFILE = "BraidingCompleteness@v0-draft"

COMPLETE = "COMPLETE"
NONE = "NONE"
UNRESOLVED = "UNRESOLVED"
UNSUPPORTED = "UNSUPPORTED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"


def _res(outcome, detail, **extra):
    d = {"outcome": outcome, "profile": PROFILE, "certified_by": BR.CHECKER, "detail": detail}
    d.update(extra)
    return d


def _witness(rsyms, spec):
    """Tag a checker-verified braiding with whether it is modular (a UMTC) and its c."""
    cand = dict(spec)
    cand["r_symbols"] = rsyms
    m = MOD.check(cand)
    modular = m["outcome"] == MOD.PROVED
    return {"r_symbols": rsyms, "modular": modular,
            "central_charge_gauss": m["data"].get("central_charge_gauss") if modular else None}


def enumerate_braidings(spec):
    """Certified-complete count of the braidings on a fusion category (N + F fixed)."""
    fc = FC.check(spec)
    if fc["outcome"] in (FC.INPUT_INVALID, FC.INPUT_INCOMPLETE):
        return _res(fc["outcome"], "not a valid fusion category: " + fc["detail"])
    if fc["outcome"] == FC.UNSUPPORTED:
        return _res(UNSUPPORTED, fc["detail"])
    if fc["outcome"] == FC.DISPROVED:
        return _res(INPUT_INVALID, "not a valid fusion category: " + fc["detail"])

    labels, unit, Nc, F = BR._fusion_and_F(spec)

    # a braiding needs a commutative fusion ring (N^c_{ab} = N^c_{ba}); otherwise none
    # can exist -- a complete answer of 0, a priori.
    for a in labels:
        for b in labels:
            for c in labels:
                if Nc(a, b, c) != Nc(b, a, c):
                    return _res(NONE, "the fusion ring is non-commutative "
                                "(N[%s,%s,%s]=%d != N[%s,%s,%s]=%d); no braiding exists"
                                % (a, b, c, Nc(a, b, c), b, a, c, Nc(b, a, c)),
                                n_braidings=0, witnesses=[], count_certified=True)  # proof, not enumeration

    keys, X, U, R, Rinv, eqs = L2._build_hexagon(labels, unit, Nc, F)

    if not keys:                                        # rank-1: the unique trivial braiding
        cand = dict(spec)
        cand["r_symbols"] = {}
        if BR.check(cand)["outcome"] == BR.PROVED:
            return _res(COMPLETE, "trivial ring: the unique (empty) braiding",
                        n_braidings=1, n_modular=sum(1 for w in [_witness({}, spec)] if w["modular"]),
                        witnesses=[_witness({}, spec)], zero_dimensional=True, rung="E2",
                        count_certified=True, cross_check={"backend": None})  # unique by construction
        return _res(UNRESOLVED, "trivial ring but the empty braiding fails the hexagon checker")

    # Clear the R-denominators (the hexagon carries 1/R from inverse braidings; with
    # radical F-coefficients `is_rational_function` is False, so the numerator was not
    # taken during the build). fraction(together(.)) clears them, keeping the algebraic
    # coefficients Groebner already handles. Spurious R=0 branches this introduces are
    # removed by the non-degeneracy filter (below) and Singular's R!=0 saturation.
    polys = [sympy.fraction(sympy.together(e))[0] for e in eqs]

    # 0-dimensionality: certify finitely many braidings (do NOT assume it). Use Singular, which
    # correctly reads the substituted number-field (Q(a)) coefficients: sympy's is_zero_dimensional
    # mistakes the algebraic constant a for a free direction and falsely reports the hexagon
    # positive-dimensional (observed on FR_3_1_0_3, where Singular gives dim=0, vdim_radical=2).
    # Computed once here (with the R-non-degeneracy saturation) and reused for the count below.
    xc = SB.zero_dimensional_count(polys, X, nondeg=[U[key] for key in keys])
    if xc.get("available") and xc.get("supported"):
        if xc.get("dim") not in (0, None):
            return _res(UNRESOLVED,
                        "hexagon ideal is not 0-dimensional (Singular dim=%s); a residual "
                        "positive-dimensional component remains; braiding completeness not certified"
                        % xc.get("dim"))
    else:                                               # Singular absent/unsupported: sympy fallback
        try:
            G = sympy.groebner(polys, *X, order="lex")
            zero_dim = bool(G.is_zero_dimensional)
        except Exception as exc:                        # noqa: BLE001
            return _res(UNRESOLVED, "Groebner basis computation failed/did not terminate: %s" % exc)
        if not zero_dim:
            return _res(UNRESOLVED,
                        "hexagon ideal is not 0-dimensional (a residual positive-dimensional "
                        "component remains); braiding completeness not certified")

    # enumerate the (finite) solutions and checker-verify each.
    try:
        sols = sympy.solve(list(eqs), list(X), dict=True)
    except Exception as exc:                            # noqa: BLE001
        return _res(UNRESOLVED, "hexagon solve failed/did not terminate: %s" % exc)

    verified = []
    for s in sols:
        rsyms, ok = {}, True
        for k in keys:
            val = sympy.simplify(s.get(U[k], U[k]))
            if getattr(val, "free_symbols", set()) or val == 0:   # undetermined or degenerate
                ok = False
                break
            val = NF.as_root_of_unity(val) or val       # canonicalise (R is cyclotomic): fast exact verify
            rsyms["%s|%s|%s" % k] = str(val)
        if not ok:
            continue
        cand = dict(spec)
        cand["r_symbols"] = rsyms
        if BR.check(cand)["outcome"] != BR.PROVED:
            continue
        if rsyms not in [w["r_symbols"] for w in verified]:
            verified.append(_witness(rsyms, spec))

    k = len(verified)                                   # distinct braidings (deduped by R above)
    n_mod = sum(1 for w in verified if w["modular"])

    # Independent count via Singular: vdim_radical is the number of DISTINCT braidings of
    # the R-non-degenerate hexagon ideal. k == vdim_radical certifies the enumeration
    # complete (E3); vdim_radical > k PROVES sympy missed braidings -> UNRESOLVED. The
    # hexagon ideal carries the substituted F-symbols, so its coefficients are usually a
    # number field Singular-over-Q cannot read: that is reported as an un-cross-checkable
    # ideal (E2 + first-class blocker), NOT as a disagreement.
    blockers = []
    rung, count_certified, unresolved = "E2", False, None
    cross_check = {"backend": None}
    # xc was computed above (0-dim check); reuse it for the independent distinct-count.
    if not xc.get("available"):
        blockers.append({"capability": "independent distinct-count (Singular) / E3 cross-check",
                         "detail": "Singular not installed; count rests on sympy.solve over the "
                                   "certified 0-dim variety, not independently confirmed (E2)"})
    elif not xc.get("supported"):
        cross_check = {"backend": "singular", "supported": False, "reason": xc.get("reason")}
        blockers.append({"capability": "independent distinct-count (Singular) / E3 cross-check",
                         "detail": xc.get("reason") + "; count rests on sympy.solve (E2)"})
    else:
        nd = xc.get("vdim_radical")
        cross_check = {"backend": "singular", "dim": xc.get("dim"),
                       "vdim": xc.get("vdim"), "vdim_radical": nd}
        if xc.get("dim") not in (0, None):
            unresolved = ("Singular reports dim=%s but sympy certified 0-dim; the backends "
                          "disagree, completeness not certified" % xc.get("dim"))
        elif nd is None:
            blockers.append({"capability": "independent distinct-count / E3 cross-check",
                             "detail": "Singular could not compute the radical vdim; count rests "
                                       "on sympy.solve (E2)"})
        elif nd > k:
            unresolved = ("sympy.solve enumerated %d of %d distinct braidings (Singular "
                          "vdim_radical=%d); the braiding list is INCOMPLETE" % (k, nd, nd))
        elif nd < k:
            unresolved = ("count inconsistency: sympy enumerated %d distinct braidings but "
                          "Singular vdim_radical=%d" % (k, nd))
        else:
            rung, count_certified = "E3", True

    if unresolved:
        return _res(UNRESOLVED, unresolved + " -- not certified complete",
                    n_braidings=k, n_modular=n_mod, witnesses=verified, zero_dimensional=True,
                    rung="E2", count_certified=False, cross_check=cross_check, blockers=blockers)

    outcome = COMPLETE if k else NONE
    return _res(outcome,
                "%d braiding(s) (%d modular): hexagon ideal 0-dimensional, each "
                "hexagon-verified; count %s" % (k, n_mod, "Singular radical-vdim cross-confirmed "
                "(E3)" if count_certified else "via sympy.solve, not independently certified (E2)"),
                n_braidings=k, n_modular=n_mod, witnesses=verified, zero_dimensional=True,
                rung=rung, count_certified=count_certified, cross_check=cross_check, blockers=blockers,
                trust_basis="hexagon 0-dim (Groebner) + per-solution verify_braided" +
                            ("; Singular radical-vdim cross-confirms the count (E3)" if count_certified
                             else "; count via sympy.solve (E2)"))


if __name__ == "__main__":
    import json
    import os

    here = os.path.dirname(os.path.abspath(__file__))

    def load(name):
        with open(os.path.join(here, "fixtures", "braided", name + ".json")) as fh:
            return json.load(fh)

    # Strip R from a braided fixture -> bare fusion category -> re-enumerate braidings.
    # Hand-known braiding counts (up to the raw R-solution set, matching vdim):
    #   Fibonacci 2 (c = +/-14/5), semion 2 (c = +/-1), Ising 4 (the Ising-family braidings).
    expected_modular = {"fibonacci": 2, "semion": 2, "ising": 4}
    print("braiding completeness (L2 hexagon):  Singular backend: %s"
          % ("present" if SB.available() else "absent"))
    for name in ["fibonacci", "semion", "ising"]:
        spec = load(name)
        fcat = {kk: vv for kk, vv in spec.items() if kk != "r_symbols"}
        r = enumerate_braidings(fcat)
        xc = r.get("cross_check", {})
        print("  %-10s %-9s braidings=%-3s modular=%-3s rung=%-3s vdim=%-4s"
              % (name, r["outcome"], r.get("n_braidings"), r.get("n_modular"),
                 r.get("rung", "-"), xc.get("vdim")))
        assert r["outcome"] == COMPLETE, (name, r)
        assert r.get("n_modular") == expected_modular[name], (name, "modular", r.get("n_modular"))

    # With Singular's number-field (minpoly) support, the radical-coefficient hexagons
    # (fibonacci, ising) reach E3 too -- Singular's vdim_radical independently confirms
    # the braiding count over Q(a), not just the rational-coefficient case (semion).
    if SB.available():
        for name in ["semion", "fibonacci", "ising"]:
            fcat = {kk: vv for kk, vv in load(name).items() if kk != "r_symbols"}
            assert enumerate_braidings(fcat)["rung"] == "E3", "%s -> E3 (number-field vdim)" % name

    print("all L2 braiding-completeness self-tests passed")
