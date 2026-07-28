"""Completeness of categorification (prototype, R4).

`categorify.solve` finds categorifications of a fusion ring but does not certify
the list is *complete*. This enumerates them with a completeness certificate:

  1. the pentagon equations (`categorify._build_pentagon`) constrain the F-symbols;
  2. the continuous gauge freedom is removed by a TRANSVERSE gauge-fix. The gauge
     acts on log F linearly through an exponent matrix M (rows = F-symbols, cols =
     non-unit vertices, entries +/-1 from
     [F~^{abc}_d]_{ef} = (u^{ab}_e u^{ec}_d / u^{bc}_f u^{af}_d) F). Fixing a set of
     F-symbols whose M-rows are independent (a rank-r subset) to 1 removes exactly
     the r-dimensional gauge;
  3. a Groebner basis certifies the gauge-fixed ideal is 0-DIMENSIONAL -- finitely
     many solutions, but a separate distinct-count gate must still prove that the
     solution extractor enumerated every non-degenerate point;
  4. each solution is checker-verified (pentagon PROVED + non-degenerate);
  5. a separate exact quotient procedure must certify the gauge-orbit partition.
     `identity.fusion_gauge_equivalent` can prove SAME by exhibiting a witness, but
     failure to find a witness does not prove DISTINCT.

Outcomes:
  COMPLETE      -- k categorifications, with the solution count, all gauge strata,
                   and the gauge quotient certified complete.
  NONE          -- a cheap obstruction (FPdim not a d-number) rules out ALL: k = 0.
  UNRESOLVED    -- the gauge-fixed ideal is not 0-dimensional (a residual positive-
                   dimensional component), so completeness is not certified.
  UNSUPPORTED   -- multiplicity N > 1 (v1 is multiplicity-free).
  INPUT_INVALID / INPUT_INCOMPLETE.

Assurance (docs/CREDIBILITY_GRADING.md §4): the sympy path is E2. When the optional
Singular backend is present it independently re-computes the ideal's dimension and,
for the non-degenerate 0-dimensional ideal, its `vdim` -- the exact solution count
-- differentially confirming the count and raising the result to E3
(EXACT_CROSS_CHECKED). Singular is UNTRUSTED: it only cross-checks; the categories
are still pentagon-verified by the exact checker.

Honest ceilings (first-class blockers, recorded in the result): the transverse
slice {fixed F = 1} must be proved to miss no non-degenerate lower stratum; the
finite solution enumerator must be count-certified; and a multi-class gauge quotient
needs a complete equivalence decision, not only positive equivalence witnesses.
This legacy Python path is therefore a candidate/diagnostic path unless all three
obligations close. Production completeness authority lives in the Julia exact-core
pipeline and its replayable coverage and quotient contracts.
"""
import sympy

import verify_based_ring as VBR
import verify_fusion_category as FC
import obstructions as OB
import categorify as CAT
import identity as ID
import singular_backend as SB

PROFILE = "CategorificationCompleteness@v0-draft"

COMPLETE = "COMPLETE"
NONE = "NONE"
UNRESOLVED = "UNRESOLVED"
UNSUPPORTED = "UNSUPPORTED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"


def _res(outcome, detail, **extra):
    d = {"outcome": outcome, "profile": PROFILE, "detail": detail}
    d.update(extra)
    return d


def _completion_gaps(count_certified, stratification_complete, quotient_certified):
    """Return every missing logical obligation for a final COMPLETE claim.

    These are semantic gates, not assurance decorations.  In particular, a
    zero-dimensional ideal does not imply that a general-purpose solver enumerated
    every point, and positive gauge witnesses do not prove inequivalence between
    the remaining representatives.
    """
    gaps = []
    if not count_certified:
        gaps.append("the distinct non-degenerate solution count is not certified")
    if not stratification_complete:
        gaps.append("coverage of lower gauge strata is not certified")
    if not quotient_certified:
        gaps.append("the gauge-orbit quotient is not certified")
    return gaps


def _gauge_matrix(keys, labels, unit, Nc):
    """Exponent matrix M of the gauge action on log F (rows = F-symbol keys, cols =
    non-unit vertices), with the returned vertex list. Entries are +/-1."""
    non = [x for x in labels if x != unit]
    verts = [(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
    vidx = {v: i for i, v in enumerate(verts)}
    M = sympy.zeros(len(keys), max(len(verts), 1))
    for r, (a, b, c, d, e, f) in enumerate(keys):
        for vv, s in (((a, b, e), 1), ((e, c, d), 1), ((b, c, f), -1), ((a, f, d), -1)):
            if vv[0] != unit and vv[1] != unit and vv in vidx:
                M[r, vidx[vv]] += s
    return M, verts


def _nondeg_dets(labels, unit, Nc, U):
    """The F-matrix determinants [F^{abc}_d] (a,b,c non-unit) as polynomials in the
    unknowns; a categorification needs each nonzero (every F-matrix invertible)."""
    non = [x for x in labels if x != unit]
    out = []
    for a in non:
        for b in non:
            for c in non:
                for d in labels:
                    es = [e for e in labels if Nc(a, b, e) and Nc(e, c, d)]
                    fs = [f for f in labels if Nc(b, c, f) and Nc(a, f, d)]
                    if es and len(es) == len(fs):
                        Mx = sympy.Matrix([[U.get((a, b, c, d, e, f), sympy.Integer(0))
                                            for f in fs] for e in es])
                        det = sympy.expand(Mx.det())
                        if det not in (sympy.Integer(0), sympy.Integer(1)) and det not in out:
                            out.append(det)
    return out


def _solutions_from_lex_gb(basis, X):
    """Enumerate the solutions of a 0-dimensional ideal from its LEX Groebner basis (Singular),
    when the basis is in SHAPE POSITION: one univariate g(x_last) whose roots enumerate the
    solutions, and for every other variable a generator that pins it to a polynomial in x_last
    (x_i = r_i(x_last)) or a constant.  Returns a list of {var: exact value} dicts (values are exact
    CRootOf / algebraic numbers -- no radical expansion), or None if the basis is not in shape
    position (the caller then falls back to sympy or reports UNRESOLVED -- never a silent miss)."""
    xlast = X[-1]
    polys = [sympy.sympify(g.replace("^", "**")) for g in basis]
    g_uni, pinned = None, {}
    for p in polys:
        fs = p.free_symbols
        if not fs:
            continue
        if fs == {xlast}:
            g_uni = p
            continue
        if xlast in fs and len(fs) == 2:
            other = (fs - {xlast}).pop()
        elif xlast not in fs and len(fs) == 1:
            other = next(iter(fs))
        else:
            return None                              # >1 non-last variable: not shape position
        pd = sympy.Poly(p, other)
        if pd.degree() != 1:
            return None                              # non-linear in its lead variable: not shape
        a1, a0 = pd.all_coeffs()
        pinned[other] = sympy.expand(-a0 / a1)       # other = -a0/a1 (a polynomial in x_last)
    if g_uni is None or any(x not in pinned for x in X[:-1]):
        return None                                  # some variable is unpinned / no univariate tail
    sols = []
    for rho in sympy.Poly(g_uni, xlast).all_roots():
        sub = {xlast: rho}
        for x in X[:-1]:
            sub[x] = pinned[x].subs(xlast, rho)
        sols.append(sub)
    return sols


def enumerate_categorifications(spec):
    """Certified-complete count of the fusion-category structures on a fusion ring."""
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

    # Cheap non-existence.  scientific-ref:
    # Ostrik_FPdim_d_number@arxiv_0810_3242v2
    # Corollary 1.3 makes failure of the exact d-number criterion an
    # obstruction to every categorification.
    ob = OB.check(spec)
    dn = next((c for c in ob.get("conditions", []) if c["name"] == "fpdim_is_d_number"), None)
    if dn is not None and dn["passed"] is False:
        return _res(NONE, "FPdim(C) is not a d-number "
                          "(Ostrik, arXiv:0810.3242v2, Corollary 1.3): "
                          "no categorification exists", n_categorifications=0, certificate=dn,
                    count_certified=True)                 # a proof of non-existence, not enumeration

    keys, non, X, U, F, eqs = CAT._build_pentagon(labels, unit, Nc)

    if not keys:                                        # trivial ring (e.g. Vec)
        cand = FC.as_fusion_spec(spec)
        cand["f_symbols"] = {}
        if FC.check(cand)["outcome"] == FC.PROVED:
            return _res(COMPLETE, "trivial ring: the unique categorification (no non-unit "
                                  "F-symbols)", n_categorifications=1, witnesses=[{}],
                        zero_dimensional=True, gauge_rank=0, count_certified=True)  # unique by construction
        return _res(UNRESOLVED, "trivial ring but the empty F fails the pentagon checker")

    # transverse gauge-fix: set a full-row-rank set of F-symbols to 1.
    M, _verts = _gauge_matrix(keys, labels, unit, Nc)
    rank = M.rank()
    _rref, pivots = M.T.rref()                          # independent rows of M
    fixed = list(pivots)[:rank]
    gauge_fix = [U[keys[i]] - 1 for i in fixed]

    polys = list(eqs) + gauge_fix

    # Solve the gauge-fixed 0-dim pentagon ideal.  Singular's stdfglm (compiled Buchberger + FGLM)
    # returns the lex Groebner basis in seconds where sympy.groebner/solve stall on the larger
    # systems (tens of F-variables / degree>=3 solution fields, e.g. FR_3_1_0_3's 64-variable,
    # cubic-field pentagon); solutions are read off the shape-position basis as exact CRootOf
    # values.  We fall back to sympy when Singular is absent, unsupported, or the basis is not in
    # shape position -- never a silent miss.
    sols, zero_dim = None, None
    gb = SB.lex_groebner(polys, X)
    if gb.get("supported"):
        zero_dim = (gb["dim"] == 0)
        if not zero_dim:
            return _res(UNRESOLVED,
                        "gauge-fixed pentagon ideal is not 0-dimensional (a residual "
                        "positive-dimensional component remains); completeness not certified",
                        gauge_rank=rank, n_fixed=len(fixed))
        sols = _solutions_from_lex_gb(gb["basis"], list(X))     # None if not shape position
    if sols is None:                                           # Singular absent/unsupported/non-shape
        try:
            G = sympy.groebner(polys, *X, order="lex")
            zero_dim = bool(G.is_zero_dimensional)
        except Exception as exc:                               # noqa: BLE001
            return _res(UNRESOLVED, "Groebner basis computation failed: %s" % exc)
        if not zero_dim:
            return _res(UNRESOLVED,
                        "gauge-fixed pentagon ideal is not 0-dimensional (a residual "
                        "positive-dimensional component remains); completeness not certified",
                        gauge_rank=rank, n_fixed=len(fixed))
        sols = sympy.solve(polys, list(X), dict=True)
    valid = []
    for s in sols:
        subs = {x: sympy.simplify((s.get(x, x)).subs({y: 1 for y in X})) for x in X}
        if any(getattr(v, "free_symbols", set()) for v in subs.values()):
            continue
        fsyms = {"%s|%s|%s|%s|%s|%s" % k: str(subs[U[k]]) for k in keys}
        cand = FC.as_fusion_spec(spec)
        cand["f_symbols"] = fsyms
        if FC.check(cand)["outcome"] != FC.PROVED:
            continue
        if not CAT._nondegenerate(labels, unit, Nc, subs, U, keys):
            continue
        valid.append(cand)

    classes = []
    for cand in valid:
        if not any(ID.fusion_gauge_equivalent(cand, rep) for rep in classes):
            classes.append(cand)

    k = len(classes)
    # distinct slice solutions sympy actually enumerated, BEFORE the gauge quotient --
    # this is what an independent distinct-count (Singular vdim_radical) certifies
    # complete. sympy.solve is not guaranteed to enumerate every point of a certified
    # 0-dim variety, so the count is only certified when a second engine confirms it.
    k_raw = len({tuple(sorted(c["f_symbols"].items())) for c in valid})

    blockers = []
    ndets = _nondeg_dets(labels, unit, Nc, U)

    # Independent count via Singular: vdim_radical is the number of DISTINCT solutions of
    # the non-degenerate gauge-fixed ideal. k_raw == vdim_radical certifies sympy's
    # enumeration complete (E3); vdim_radical > k_raw PROVES sympy missed solutions ->
    # UNRESOLVED (never a silent short COMPLETE); a number-field ideal Singular cannot
    # handle, or its absence, leaves the count resting on sympy (E2), recorded as a
    # first-class blocker -- not disguised as a disagreement.
    rung, count_certified, unresolved = "E2", False, None
    cross_check = {"backend": None}
    xc = SB.zero_dimensional_count(polys, X, nondeg=ndets)
    if not xc.get("available"):
        blockers.append({"capability": "independent distinct-count (Singular) / E3 cross-check",
                         "detail": "Singular not installed; count rests on sympy.solve over the "
                                   "certified 0-dim variety, not independently confirmed (E2)"})
    elif not xc.get("supported"):
        cross_check = {"backend": "singular", "supported": False, "reason": xc.get("reason")}
        blockers.append({"capability": "independent distinct-count (Singular) / E3 cross-check",
                         "detail": xc.get("reason") + "; count rests on sympy.solve (E2)"})
    else:
        vr = xc.get("vdim_radical")
        cross_check = {"backend": "singular", "dim": xc.get("dim"),
                       "vdim": xc.get("vdim"), "vdim_radical": vr}
        if xc.get("dim") not in (0, None):
            unresolved = ("Singular reports dim=%s but sympy certified 0-dim; the backends "
                          "disagree, completeness not certified" % xc.get("dim"))
        elif vr is None:
            blockers.append({"capability": "independent distinct-count / E3 cross-check",
                             "detail": "Singular could not compute the radical vdim; count rests "
                                       "on sympy.solve (E2)"})
        elif vr > k_raw:
            unresolved = ("sympy.solve enumerated %d of %d distinct solutions (Singular "
                          "vdim_radical=%d); the categorification list is INCOMPLETE" % (k_raw, vr, vr))
        elif vr < k_raw:
            unresolved = ("count inconsistency: sympy enumerated %d distinct solutions but "
                          "Singular vdim_radical=%d" % (k_raw, vr))
        else:
            rung, count_certified = "E3", True

    # ---- R4 stratification: does the transverse slice miss a lower stratum? ----
    # The slice {fixed F = 1} reaches a category iff NONE of its gauge-fixed F-symbols is 0
    # (F_i = 0 is gauge-invariant: gauge only rescales F_i). So the enumeration is complete
    # ACROSS STRATA iff no non-degenerate pentagon solution has any fixed F_i = 0 -- i.e.
    # each ideal (eqs + <F_i>) saturated by non-degeneracy is empty (Krull dim = -1). We
    # CHECK this exactly via Singular (the pentagon ideal is rational); if some (eqs + <F_i>)
    # is non-empty a lower stratum exists and the count may be incomplete (-> UNRESOLVED).
    if xc.get("available") and xc.get("supported"):
        sdims = []
        for i in fixed:
            di = SB.zero_dimensional_count(list(eqs) + [U[keys[i]]], X, nondeg=ndets)
            sdims.append(di.get("dim") if di.get("supported") else None)
        if None in sdims:
            blockers.append({"capability": "stratification (no missed lower stratum)",
                             "detail": "could not certify via Singular that no non-degenerate "
                                       "category lies on a lower stratum (a gauge-fixed F = 0)"})
        else:
            missed = [str(keys[fixed[j]]) for j, dm in enumerate(sdims) if dm != -1]
            if missed:
                unresolved = unresolved or (
                    "a lower stratum exists -- a non-degenerate pentagon solution with the "
                    "gauge-fixed F-symbol(s) %s = 0 is not reached by the transverse slice, so the "
                    "count is INCOMPLETE (enumerate by primary decomposition)" % ", ".join(missed))
            else:
                cross_check["stratification"] = ("complete: no non-degenerate category has a "
                                                 "gauge-fixed F-symbol = 0 (Singular, dim=-1 each)")
    else:
        blockers.append({"capability": "stratification (no missed lower stratum)",
                         "detail": "Singular unavailable/unsupported; a category on a lower "
                                   "stratum (a gauge-fixed F forced to 0) may be unenumerated"})

    stratified = "stratification" in cross_check

    # `fusion_gauge_equivalent` is a one-sided prover: True carries an exact
    # witness, while False can mean either genuine inequivalence or proposal
    # failure.  A quotient containing zero or one representative is therefore
    # closed by the enumerated positive witnesses; multiple representatives need
    # an independent exact DISTINCT/partition certificate that this legacy path
    # does not implement.
    quotient_certified = k <= 1
    if not quotient_certified:
        blockers.append({
            "capability": "complete gauge-orbit quotient",
            "detail": "positive gauge witnesses formed %d candidate classes, but failure "
                      "to find a cross-class witness does not prove inequivalence" % k,
        })

    gaps = _completion_gaps(count_certified, stratified, quotient_certified)
    if gaps and unresolved is None:
        unresolved = "; ".join(gaps)

    if unresolved:
        return _res(UNRESOLVED, unresolved + " -- not certified complete",
                    n_categorifications=k, n_enumerated=k_raw,
                    witnesses=[c["f_symbols"] for c in classes], gauge_rank=rank,
                    rung=rung if count_certified else "E2", count_certified=count_certified,
                    stratification_complete=stratified,
                    quotient_certified=quotient_certified,
                    cross_check=cross_check, blockers=blockers)

    outcome = COMPLETE if k else NONE
    subject = ("%d categorification(s), each pentagon-verified" % k if k else
               "no non-degenerate categorification")
    return _res(outcome,
                "%s: 0-dimensional after a transverse gauge-fix; gauge quotient certified; "
                "count %s%s"
                % (subject, "Singular radical-vdim cross-confirmed (E3)" if count_certified
                   else "via sympy.solve enumeration, not independently certified (E2)",
                   "; stratification-complete (no lower stratum missed)" if stratified else ""),
                n_categorifications=k, n_enumerated=k_raw, witnesses=[c["f_symbols"] for c in classes],
                zero_dimensional=True, gauge_rank=rank, rung=rung, count_certified=count_certified,
                stratification_complete=stratified,
                quotient_certified=quotient_certified,
                cross_check=cross_check, blockers=blockers,
                trust_basis="pentagon 0-dim + transverse gauge slice + gauge quotient + FC "
                            "pentagon check" + ("; Singular radical-vdim cross-confirms the count "
                            "(E3)" if count_certified else "; count via sympy.solve (E2)")
                            + ("; stratification-complete (each fixed F != 0 on every non-degenerate "
                               "solution)" if stratified else ""))


if __name__ == "__main__":
    import json
    import os

    here = os.path.dirname(os.path.abspath(__file__))

    def load(name):
        with open(os.path.join(here, "fixtures", name + ".json")) as fh:
            return json.load(fh)

    # Hand-known categorification counts are regression references, not authority for
    # this legacy path's quotient completeness.
    #   Vec: 1 (trivial). Fibonacci: 2 (unitary + non-unitary Yang-Lee, a Galois orbit).
    #   Z3 = C[Z3]: 3 (the H^3(Z3, U(1)) = Z3 associator cocycles). Ising: 2.
    expected = {"vec": 1, "fibonacci": 2, "z3": 3, "ising": 2}
    print("categorification completeness (R4):  Singular backend: %s"
          % ("present" if SB.available() else "absent"))
    for name in ["vec", "fibonacci", "z3", "ising"]:
        r = enumerate_categorifications(load(name))
        k = r.get("n_categorifications")
        ok = "OK" if (k == expected[name] and
                      (name == "vec" or r["outcome"] == UNRESOLVED)) else "MISMATCH"
        xc = r.get("cross_check", {})
        print("  %-11s %-9s n=%-3s rung=%-3s vdim=%-4s [%s exp %d]"
              % (name, r["outcome"], k, r.get("rung", "-"), xc.get("vdim"), ok, expected[name]))
        assert r["outcome"] == (COMPLETE if name == "vec" else UNRESOLVED), (name, r)
        assert k == expected[name], (name, "got", k, "expected", expected[name])

    # With Singular present, the non-trivial rings may close count and strata, but they
    # remain UNRESOLVED until the gauge quotient has a complete decision procedure.
    if SB.available():
        for name in ["fibonacci", "z3", "ising"]:
            r = enumerate_categorifications(load(name))
            assert r["outcome"] == UNRESOLVED, name
            assert r.get("count_certified") is True, (name, "count not certified")
            assert r.get("stratification_complete") is True, (name, "stratification not certified")
            assert r.get("quotient_certified") is False, (name, "quotient unexpectedly certified")

    print("all R4 semantic-gate self-tests passed (legacy multi-class quotient fails closed)")
