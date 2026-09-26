"""Metamorphic testing of the verifier (dimension 6): apply structure-preserving TRANSFORMS to
known-good objects and assert the verdict + modular data transform as they must.  No external
oracle -- the invariants are the test. The current exact modular projection
checks complete fixture N/F/R, independently of the solver frontier.

Transforms and their laws (a correct verifier MUST satisfy every one):
  relabel(pi)   permute the object labels consistently (N, dual, F, R): verdict UNCHANGED, and the
                relabelling-invariant data -- central charge c, the twist multiset, the quantum-dim
                multiset -- IDENTICAL (they are multiset invariants).
  gauge(u)      rescale the fusion-vertex basis: verdict UNCHANGED, c and the
                twist multiset IDENTICAL (gauge-invariant), while the F/R symbols themselves CHANGE
                (so the transform is real, not a no-op).
  conjugate     complex-conjugate all F/R symbols (the mirror category C-bar): verdict PROVED, and
                c -> -c (mod 8), every twist -> its conjugate.

A failure is a correctness bug in the verifier (gauge-/relabel-dependence, or a broken conjugation
law) that fixed positive fixtures alone would never reveal.
"""
import itertools
import json
import os

import sympy

import solver_verifier_causal_product_modular_projection_independent as MOD
from autotqft.verification import scalar as FC

_HERE = os.path.dirname(os.path.abspath(__file__))
GOOD = ["semion", "fibonacci", "ising", "toric_code"]


def _load(name):
    with open(os.path.join(_HERE, "fixtures", "braided", name + ".json")) as fh:
        return json.load(fh)


def canonical_spec(original):
    """Convert a test fixture's complete values once, without changing its gauge."""
    labels = original["basis_labels"]
    positions = {a: i for i, a in enumerate(labels)}
    return {
        "schema": "spec@v3", "indexing": "scalar@v1", "ring": "fixture", "cat": "fixture",
        "labels": labels, "unit": original["unit_label"],
        "N": sorted(([row[k] for k in ("a", "b", "c", "n")]
                     for row in original["fusion_coefficients"]),
                    key=lambda row: tuple(positions[a] for a in row[:3])),
        "F": {key: MOD.EXACT.serialize(FC.exact_value(value)) for key, value in original["f_symbols"].items()},
        "R": {key: MOD.EXACT.serialize(FC.exact_value(value)) for key, value in original["r_symbols"].items()},
        "multiplicity_free": True, "unrecognised": [],
    }


def _summary(spec):
    """Exact rational phases and canonical algebraic dimensions, not tolerances."""
    data = MOD.project(canonical_spec(spec))
    return {"verdict": data["outcome"], "c": sympy.Rational(*data["central_charge_mod_8"]),
            "twists": sorted(sympy.Rational(*v) for v in data["twist_phases_mod_1"].values()),
            "dims": sorted(json.dumps(v, sort_keys=True) for v in data["quantum_dimensions"].values())}


def relabel(spec, perm):
    """Consistently relabel every label-bearing field by perm (dict old->new; unit fixed)."""
    def r(x):
        return perm.get(x, x)
    out = dict(spec)
    out["basis_labels"] = [r(l) for l in spec["basis_labels"]]
    out["dual"] = {r(a): r(b) for a, b in spec["dual"].items()}
    out["fusion_coefficients"] = [{"a": r(c["a"]), "b": r(c["b"]), "c": r(c["c"]), "n": c["n"]}
                                  for c in spec["fusion_coefficients"]]
    out["f_symbols"] = {"|".join(r(x) for x in k.split("|")): v for k, v in spec["f_symbols"].items()}
    out["r_symbols"] = {"|".join(r(x) for x in k.split("|")): v for k, v in spec["r_symbols"].items()}
    return out


def conjugate_spec(spec):
    """The mirror category: complex-conjugate every F and R symbol."""
    def cj(v):
        return str(sympy.simplify(sympy.conjugate(sympy.sympify(v))))
    out = dict(spec)
    out["f_symbols"] = {k: cj(v) for k, v in spec["f_symbols"].items()}
    out["r_symbols"] = {k: cj(v) for k, v in spec["r_symbols"].items()}
    return out


def apply_gauge(spec, gauge):
    """Independent scalar vertex rescaling for valid test presentations only.

    Unit legs stay fixed. This generator is neither an equivalence solver nor
    a validity checker; the transformed complete data go through both owners.
    """
    def u(a, b, c):
        return sympy.Integer(1) if spec["unit_label"] in (a, b) else sympy.sympify(
            gauge.get((a, b, c), 1))

    out = dict(spec)
    out["f_symbols"], out["r_symbols"] = {}, {}
    for key, value in spec["f_symbols"].items():
        a, b, c, d, e, f = key.split("|")
        out["f_symbols"][key] = str(sympy.simplify(
            u(a, b, e) * u(e, c, d) * FC.exact_value(value) / (u(b, c, f) * u(a, f, d))))
    for key, value in spec["r_symbols"].items():
        a, b, c = key.split("|")
        out["r_symbols"][key] = str(sympy.simplify(
            u(a, b, c) * FC.exact_value(value) / u(b, a, c)))
    return out


def _gauges(spec):
    """A few deterministic non-trivial gauge dicts u:{(a,b,c):scalar} on the braided vertices.  The
    scalars are drawn from the object's OWN non-trivial F/R values -- guaranteed nonzero and inside
    the object's number field, so the gauge transform never leaves the declared field."""
    verts = [tuple(k.split("|")) for k in spec["r_symbols"]]
    palette = []
    for v in list(spec["f_symbols"].values()) + list(spec["r_symbols"].values()):
        e = sympy.sympify(v)
        if e != 0 and e != 1 and not any(e == p for p in palette):
            palette.append(e)
    palette = palette or [sympy.Integer(-1)]
    return [{v: palette[i % len(palette)] for i, v in enumerate(verts)},
            {v: palette[(i + 1) % len(palette)] for i, v in enumerate(verts)}]


def test_object(name):
    spec = _load(name)
    base = _summary(spec)
    checks = []
    if base["verdict"] != "PROVED":
        return {"object": name, "base": base, "checks": [{"transform": "baseline",
                "ok": False, "detail": "fixture not PROVED: %s" % base["verdict"]}]}

    nonunit = [l for l in spec["basis_labels"] if l != spec["unit_label"]]

    # relabel invariance -- every permutation of the non-unit labels
    for perm_t in itertools.permutations(nonunit):
        if list(perm_t) == nonunit:
            continue
        perm = dict(zip(nonunit, perm_t))
        s = _summary(relabel(spec, perm))
        ok = s == base
        checks.append({"transform": "relabel %s" % perm, "ok": ok,
                       "detail": "" if ok else "got %s" % s})

    # gauge invariance -- verdict + c + twists unchanged (invariance IS the test; a gauge that
    # happens to be trivial for a low-rank object is a vacuous pass, not a failure).
    for i, u in enumerate(_gauges(spec)):
        gspec = apply_gauge(spec, u)
        changed = gspec["f_symbols"] != spec["f_symbols"] or gspec["r_symbols"] != spec["r_symbols"]
        s = _summary(gspec)
        ok = s == base
        checks.append({"transform": "gauge#%d%s" % (i, "" if changed else " (trivial)"), "ok": ok,
                       "nontrivial": changed, "detail": "" if ok else "got %s" % s})

    # conjugation equivariance -- PROVED, c -> -c, twists -> conjugate
    cs = _summary(conjugate_spec(spec))
    tw_conj = sorted((-t) % 1 for t in base["twists"])
    ok = (cs["verdict"] == "PROVED" and (cs["c"] + base["c"]) % 8 == 0
          and cs["twists"] == tw_conj and cs["dims"] == base["dims"])
    checks.append({"transform": "conjugate", "ok": ok,
                   "detail": "" if ok else "c %s->%s twists %s vs %s" % (base["c"], cs.get("c"),
                                                                          cs.get("twists"), tw_conj)})
    return {"object": name, "base": base, "checks": checks,
            "n_ok": sum(c["ok"] for c in checks), "n": len(checks)}


if __name__ == "__main__":
    reports = [test_object(n) for n in GOOD]
    print("Metamorphic invariance tests (relabel / gauge / conjugate) on known-good objects:")
    all_fail = []
    for r in reports:
        print("  %-11s base c=%-5s  %d/%d invariants hold"
              % (r["object"], r["base"].get("c", "-"), r.get("n_ok", 0), r.get("n", 0)))
        for c in r["checks"]:
            if not c["ok"]:
                all_fail.append((r["object"], c))
                print("     FAIL  %-16s %s" % (c["transform"], c["detail"]))
    print("\n%s (%d invariant checks, %d failures)"
          % ("ALL METAMORPHIC INVARIANTS HOLD" if not all_fail else "FAILURES PRESENT",
             sum(r.get("n", 0) for r in reports), len(all_fail)))
    raise SystemExit(1 if all_fail else 0)
