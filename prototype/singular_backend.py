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


def _run(script, timeout=180):
    out = subprocess.run([_SINGULAR, "-q"], input=script,
                         capture_output=True, text=True, timeout=timeout)
    vals = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if len(tok) == 2 and tok[0].isupper() and tok[1].lstrip("-").isdigit():
            vals[tok[0]] = int(tok[1])
    return vals, out.stdout


def zero_dimensional_count(polys, gens, nondeg=None):
    """Krull dimension of the ideal <polys> in Q[gens], and -- if 0-dimensional --
    both `vdim` (the Q-vector-space dimension: solution count WITH multiplicity over
    Q-bar) and `vdim_radical` (the vdim of the radical: the number of DISTINCT
    solutions). If `nondeg` (polynomials that must be nonzero) is given, the ideal is
    first saturated by their product, isolating the non-degenerate solutions, before
    both counts. The distinct count is what certifies an enumeration complete: a solver
    that found k distinct solutions is complete iff k == vdim_radical (whereas vdim >
    vdim_radical merely signals multiplicity, not a missed solution).

    Returns one of:
      {available: False}                              -- Singular not on PATH.
      {available: True, supported: False, reason}     -- number-field coefficients;
                                                         this Q-backend cannot cross-
                                                         check the ideal (NOT a
                                                         disagreement -- a capability gap).
      {available: True, supported: True, dim, vdim, vdim_radical}
                                                      -- computed (values None only on a
                                                         genuine Singular failure)."""
    if not available():
        return {"available": False}
    if not _rational_ideal(list(polys) + list(nondeg or []), gens):
        return {"available": True, "supported": False,
                "reason": "ideal has number-field (non-rational) coefficients; the "
                          "Singular-over-Q backend cannot cross-check it (needs minpoly "
                          "support)"}
    varnames = ",".join(str(g) for g in gens)
    ideal = ",".join(_poly(p) for p in polys) or "0"
    lines = ['LIB "primdec.lib";', 'LIB "elim.lib";',
             "ring r=0,(%s),dp;" % varnames, "ideal I=%s;" % ideal]
    if nondeg:
        prod = "*".join("(%s)" % _poly(d) for d in nondeg)
        lines += ["I=sat(I, ideal(%s))[1];" % prod]
    lines += ['ideal G=std(I);', '"DIM",dim(G);',
              'if(dim(G)==0){"VDIM",vdim(G); "VDIMRAD",vdim(std(radical(I)));}', "exit;"]
    vals, _out = _run(" ".join(lines))
    return {"available": True, "supported": True, "dim": vals.get("DIM"),
            "vdim": vals.get("VDIM"), "vdim_radical": vals.get("VDIMRAD")}
