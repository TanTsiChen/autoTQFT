"""Optional Singular backend (E3 cross-check + heavier commutative algebra).

Singular is an *independent* CAS implementation. When it is on PATH, it
differentially confirms sympy's polynomial results -- raising a result from E2
`EXACT_CERTIFIED` to E3 `EXACT_CROSS_CHECKED` (docs/CREDIBILITY_GRADING.md §4) --
and supplies capabilities sympy lacks or gets wrong: a reliable ideal dimension,
the 0-dimensional solution count `vdim`, and (later) primary decomposition.

It is UNTRUSTED, exactly like the sympy solver: its output is cross-checked
against an independent computation or re-verified by the exact checkers, never
trusted to deliver a verdict on its own. When Singular is absent, every caller
falls back to the pure-sympy path and records the missing capability as a
first-class blocker -- the core verifier stays pure-Python.
"""
import shutil
import subprocess

import sympy

import numberfield as NF

_SINGULAR = shutil.which("Singular")


def available():
    return _SINGULAR is not None


def _poly(p):
    return str(sympy.expand(p)).replace("**", "^")


def _rational_ideal(polys, gens):
    """True iff every poly is a polynomial in `gens` with rational coefficients, so it
    can be sent to Singular's ring over Q. Number-field coefficients (a GoldenRatio, a
    sqrt, a solved braiding eigenvalue -- e.g. the hexagon ideal after F is substituted)
    are NOT yet supported by this backend, which builds `ring r=0`; such an ideal must
    be reported as un-cross-checkable, never silently mishandled."""
    gs = list(gens)
    for p in polys:
        try:
            poly = sympy.Poly(sympy.expand(p), *gs)
        except (sympy.PolynomialError, sympy.GeneratorsError, TypeError, ValueError):
            return False
        if not all(getattr(c, "is_rational", False) for c in poly.coeffs()):
            return False
    return True


def _coeff_atoms(polys, gens):
    """The non-rational coefficients appearing in `polys` as polynomials in `gens`."""
    atoms = []
    for p in polys:
        pol = sympy.Poly(sympy.expand(p), *gens, domain="EX")
        for c in pol.coeffs():
            ce = c.as_expr() if hasattr(c, "as_expr") else sympy.sympify(c)
            if not ce.is_rational and ce not in atoms:
                atoms.append(ce)
    return atoms


def _anp_in_a(elt, a="a"):
    """A K-domain element (its power-basis rational coordinates, highest degree first)
    as a Singular polynomial in the algebraic generator `a`."""
    rep = [sympy.Rational(int(x.numerator), int(x.denominator)) for x in elt.rep]
    n = len(rep)
    parts = []
    for i, r in enumerate(rep):
        if r == 0:
            continue
        power = n - 1 - i
        mono = ("*%s^%d" % (a, power)) if power > 1 else (("*" + a) if power == 1 else "")
        parts.append("(%s)%s" % (r, mono))
    return "+".join(parts) if parts else "0"


def _poly_over_K(p, gens, K, a="a"):
    """`p` (a sympy polynomial in `gens` with number-field coefficients) as a Singular
    polynomial string over Q(a): each coefficient rewritten in Q(theta)-coordinates."""
    pol = sympy.Poly(sympy.expand(p), *gens, domain="EX")
    terms = []
    for monom, coeff in pol.terms():
        ce = coeff.as_expr() if hasattr(coeff, "as_expr") else sympy.sympify(coeff)
        cstr = _anp_in_a(K.from_sympy(ce), a)
        mono = "*".join("%s^%d" % (g, e) for g, e in zip(gens, monom) if e) or "1"
        terms.append("(%s)*%s" % (cstr, mono))
    return "+".join(terms) if terms else "0"


def _timeout_seconds(timeout):
    if timeout is None or timeout == 0:
        return None
    if timeout < 0:
        raise ValueError("Singular timeout must be nonnegative or None")
    return timeout


def _run(script, timeout=0):
    out = subprocess.run([_SINGULAR, "-q"], input=script,
                         capture_output=True, text=True,
                         timeout=_timeout_seconds(timeout))
    vals = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if len(tok) == 2 and tok[0].isupper() and tok[1].lstrip("-").isdigit():
            vals[tok[0]] = int(tok[1])
    return vals, out.stdout


def lex_groebner(polys, gens, timeout=0):
    """The LEX Groebner basis of <polys> in Q[gens] via Singular `stdfglm` (compute a fast
    degrevlex basis, then FGLM-convert to lex).  Singular's compiled Buchberger handles the
    tens-of-variables pentagon/hexagon systems in seconds where sympy.groebner's pure-Python lex
    engine stalls for minutes -- this is the tooling-ladder escalation for the solver, mirroring
    the count cross-check that already runs on these same ideals.

    Returns {available: False} | {available: True, supported: False, reason} |
    {available: True, supported: True, dim, basis: [generator strings, Singular `^` syntax]}.
    In shape position the caller reads a univariate g(x_last) (its roots enumerate the solutions)
    and each other x_i = r_i(x_last) straight off `basis`.  Only the rational-coefficient case is
    wired here (the pentagon/hexagon ideals are over Q); a number-field ideal returns supported:False."""
    if not available():
        return {"available": False}
    polys = list(polys)
    if not _rational_ideal(polys, gens):
        return {"available": True, "supported": False,
                "reason": "number-field ideal; lex_groebner is wired for Q[gens] only"}
    varnames = ",".join(str(g) for g in gens)
    ideal = ",".join(_poly(p) for p in polys) or "0"
    lines = ["ring r=0,(%s),lp;" % varnames, "ideal I=%s;" % ideal, "ideal G=stdfglm(I);",
             '"DIM",dim(G);', '"BEGINBASIS";', "for(int i=1;i<=size(G);i++){G[i];}", '"ENDBASIS";',
             "exit;"]
    try:
        out = subprocess.run([_SINGULAR, "-q"], input=" ".join(lines),
                             capture_output=True, text=True,
                             timeout=_timeout_seconds(timeout))
    except subprocess.TimeoutExpired:
        return {"available": True, "supported": False, "reason": "Singular stdfglm timed out"}
    dim, basis, collecting = None, [], False
    for line in out.stdout.splitlines():
        s = line.strip()
        if s.startswith("DIM"):
            tok = s.split()
            dim = int(tok[1]) if len(tok) == 2 and tok[1].lstrip("-").isdigit() else None
        elif s == "BEGINBASIS":
            collecting = True
        elif s == "ENDBASIS":
            collecting = False
        elif collecting and s:
            basis.append(s)
    return {"available": True, "supported": True, "dim": dim, "basis": basis}


def zero_dimensional_count(polys, gens, nondeg=None, timeout=0):
    """Krull dimension of the ideal <polys> in Q[gens], and -- if 0-dimensional --
    both `vdim` (the Q-vector-space dimension: solution count WITH multiplicity over
    Q-bar) and `vdim_radical` (the vdim of the radical: the number of DISTINCT
    solutions). If `nondeg` (polynomials that must be nonzero) is given, the ideal is
    first saturated by their product, isolating the non-degenerate solutions, before
    both counts. The distinct count is what certifies an enumeration complete: a solver
    that found k distinct solutions is complete iff k == vdim_radical (whereas vdim >
    vdim_radical merely signals multiplicity, not a missed solution).

    A number-field (non-rational-coefficient) ideal is handled by building a Singular
    ring over Q(a) with a primitive element a for the coefficients (minpoly support), so
    e.g. the hexagon ideal after F is substituted is now cross-checkable.

    Returns one of:
      {available: False}                              -- Singular not on PATH.
      {available: True, supported: False, reason}     -- a Q(a) ring could not be built.
      {available: True, supported: True, dim, vdim, vdim_radical}
                                                      -- computed (values None only on a
                                                         genuine Singular failure)."""
    if not available():
        return {"available": False}
    polys, nondeg = list(polys), list(nondeg or [])
    varnames = ",".join(str(g) for g in gens)

    if _rational_ideal(polys + nondeg, gens):
        ring, emit = "ring r=0,(%s),dp;" % varnames, _poly
    else:
        try:                                             # number field: Q(a), a = primitive element
            F = NF.Field(_coeff_atoms(polys + nondeg, gens))
            if F.theta is None:
                raise ValueError("no primitive element for the coefficients")
            minpoly = str(sympy.Poly([sympy.Rational(int(c.numerator), int(c.denominator))
                                      for c in F.K.mod.to_list()], sympy.Symbol("a")).as_expr())
            ring = "ring r=(0,a),(%s),dp; minpoly=%s;" % (varnames, minpoly.replace("**", "^"))
            emit = lambda p: _poly_over_K(p, gens, F.K)   # noqa: E731
        except Exception as exc:                          # noqa: BLE001
            return {"available": True, "supported": False,
                    "reason": "number-field ideal; could not build a Singular Q(a) ring: %s" % exc}

    ideal = ",".join(emit(p) for p in polys) or "0"
    lines = ['LIB "primdec.lib";', 'LIB "elim.lib";', ring, "ideal I=%s;" % ideal]
    if nondeg:
        prod = "*".join("(%s)" % emit(d) for d in nondeg)
        lines += ["I=sat(I, ideal(%s))[1];" % prod]
    lines += ['ideal G=std(I);', '"DIM",dim(G);',
              'if(dim(G)==0){"VDIM",vdim(G); "VDIMRAD",vdim(std(radical(I)));}', "exit;"]
    try:
        vals, _out = _run(" ".join(lines), timeout=timeout)
    except subprocess.TimeoutExpired:
        return {
            "available": True,
            "supported": False,
            "reason": "Singular exact count exceeded an operational watchdog; "
                      "rerun with a raised limit or timeout=0",
        }
    return {"available": True, "supported": True, "dim": vals.get("DIM"),
            "vdim": vals.get("VDIM"), "vdim_radical": vals.get("VDIMRAD")}
