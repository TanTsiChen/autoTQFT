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
    its Q-vector-space dimension `vdim` (the number of solutions with multiplicity
    over Q-bar). If `nondeg` (a list of polynomials that must be nonzero) is given,
    the ideal is first saturated by their product, isolating the non-degenerate
    solutions. Returns a dict {available, dim, vdim} (vdim None unless dim == 0),
    or {available: False} when Singular is absent."""
    if not available():
        return {"available": False}
    varnames = ",".join(str(g) for g in gens)
    ideal = ",".join(_poly(p) for p in polys) or "0"
    lines = ["ring r=0,(%s),dp;" % varnames, "ideal I=%s;" % ideal]
    if nondeg:
        prod = "*".join("(%s)" % _poly(d) for d in nondeg)
        lines += ['LIB "elim.lib";', "I=sat(I, ideal(%s))[1];" % prod]
    lines += ['ideal G=std(I);', '"DIM",dim(G);',
              'if(dim(G)==0){"VDIM",vdim(G);}', "exit;"]
    vals, _out = _run(" ".join(lines))
    return {"available": True, "dim": vals.get("DIM"), "vdim": vals.get("VDIM")}
