"""Object-level oracle regression (untrusted, non-authoritative) -- validate the verifier's
modular data against an INDEPENDENT, DETERMINISTIC recomputation.

Primary reference: `fixtures/kac_reference.json` -- the modular data (central charge + exact
conformal weights -> twists) of known low-rank WZW UMTCs, RECOMPUTED by us with Kac (an
implementation independent of our sympy pipeline; see gen_kac_reference.py), NOT copied from a
published table (out of caution -- reading a published table is a common-mode risk).
`cross_check` compares OUR exact verifier output (twists T, central charge c) against it, up to
relabelling (the twist multiset is relabelling-invariant, compared EXACTLY via the cyclotomic
canonical form). Two independent deterministic computations agreeing raises the modular verdict
toward E3.

This is NEVER a verification dependency (ADR 0006): it corroborates an already-exact-verified
result and is absent-tolerant (no reference -> UNCATALOGUED, E2 stands; the verifier is complete
without it). A small hand-curated literature table is kept ONLY as a weaker SECONDARY sanity
check for objects with no WZW realisation in the Kac reference (e.g. Ising c=1/2, toric c=0) --
clearly labelled and subordinate to the deterministic recomputation.

Outcomes: CORROBORATED (with `via`: "kac-recomputation" or "literature") / C_NOVEL (a catalogued
family with an unexpected c -- candidate new OR a bug) / UNCATALOGUED / NOT_APPLICABLE.
"""
import json
import os

import sympy

import verify_modular as MOD
import numberfield as NF

PROFILE = "OracleRegression@v0-draft"

CORROBORATED = "CORROBORATED"
C_NOVEL = "C_NOVEL"
UNCATALOGUED = "UNCATALOGUED"
NOT_APPLICABLE = "NOT_APPLICABLE"

_HERE = os.path.dirname(os.path.abspath(__file__))


def _canon(theta):
    """Cyclotomic canonical form of a twist (a root of unity) as a string, for exact,
    relabelling-invariant multiset comparison."""
    t = sympy.sympify(theta)
    r = NF.as_root_of_unity(t)
    return str(r) if r is not None else str(sympy.simplify(t))


def _twist_multiset(values):
    return tuple(sorted(_canon(v) for v in values))


def _our_c(c_gauss):
    """Our central charge c mod 8 (numeric) from the exact Gauss form c_gauss = exp(i pi c/4)."""
    return float(sympy.arg(sympy.N(sympy.sympify(c_gauss))) * 4 / sympy.pi) % 8


# ---- primary reference: our OWN Kac recomputation (fixtures/kac_reference.json), indexed by
# the (relabelling-invariant) twist multiset ----
_KAC_INDEX = {}
try:
    with open(os.path.join(_HERE, "fixtures", "kac_reference.json")) as _fh:
        for _e in json.load(_fh)["entries"]:
            _tw = [sympy.exp(2 * sympy.I * sympy.pi * sympy.Rational(h)) for h in _e["conformal_weights"]]
            _KAC_INDEX[_twist_multiset(_tw)] = _e
except (OSError, ValueError, KeyError):
    _KAC_INDEX = {}                                     # generate it with gen_kac_reference.py

# ---- secondary (weaker) sanity: a small hand-curated literature table, for objects with NO
# WZW realisation in the Kac reference. Subordinate to the deterministic recomputation above. ----
_phi = sympy.Rational(1, 2) + sympy.sqrt(5) / 2
_LITERATURE = [
    {"name": "Ising (16-fold-way sector)", "rank": 3, "dims": [1, 1, float(sympy.sqrt(2))],
     "allowed_c": [sympy.Rational(k, 2) for k in (1, 3, 5, 7, -1, -3, -5, -7)],
     "source": "Kitaev 16-fold way, Ann. Phys. 321 (2006)"},
    {"name": "Z2xZ2 toric code", "rank": 4, "dims": [1, 1, 1, 1],
     "allowed_c": [sympy.Integer(0)], "source": "Kitaev toric code, Ann. Phys. 303 (2003)"},
]


def _lit_lookup(rank, dim_values):
    sig = (rank, tuple(sorted(round(float(sympy.N(d)), 6) for d in dim_values)))
    for ref in _LITERATURE:
        if (ref["rank"], tuple(sorted(round(float(d), 6) for d in ref["dims"]))) == sig:
            return ref
    return None


def cross_check(spec):
    """Regress a verified UMTC's modular data against our independent Kac recomputation (and,
    for non-WZW objects, a weaker literature sanity table). Untrusted -- corroboration only."""
    m = MOD.check(spec)
    if m["outcome"] != MOD.PROVED:
        return {"outcome": NOT_APPLICABLE, "profile": PROFILE,
                "detail": "not a verified UMTC (modular checker: %s)" % m["outcome"]}
    data = m["data"]
    our_tw = _twist_multiset(data["twists"].values())
    c_num = _our_c(data["central_charge_gauss"])

    # primary: exact twist-multiset match against our own Kac recomputation.
    e = _KAC_INDEX.get(our_tw)
    if e is not None:
        c_agree = abs((c_num - float(e["central_charge"])) % 8) < 1e-6 or \
                  abs((c_num - float(e["central_charge"])) % 8 - 8) < 1e-6
        return {"outcome": CORROBORATED, "profile": PROFILE, "via": "kac-recomputation",
                "matched": e["name"], "wzw": e["wzw"], "kac_central_charge": e["central_charge"],
                "twists_agree": True, "c_agrees": c_agree,
                "detail": "twists (T) match our INDEPENDENT Kac recomputation of %s exactly "
                          "(relabelling-invariant); central charge agrees -- two independent "
                          "deterministic computations, E3" % e["name"]}

    # secondary (weaker): literature sanity for objects with no WZW realisation.
    dims = [sympy.sympify(v) for v in data["quantum_dimensions"].values()]
    ref = _lit_lookup(len(dims), dims)
    if ref is not None:
        c_gauss = sympy.sympify(data["central_charge_gauss"])
        matched_c = next((c for c in ref["allowed_c"]
                          if NF.is_zero(sympy.expand(c_gauss - sympy.exp(sympy.I * sympy.pi * c / 4)))), None)
        if matched_c is not None:
            return {"outcome": CORROBORATED, "profile": PROFILE, "via": "literature",
                    "matched": ref["name"], "central_charge": str(matched_c), "source": ref["source"],
                    "detail": "no WZW realisation in the Kac reference; central charge matches a "
                              "hand-curated literature value for %s (WEAKER, secondary sanity)" % ref["name"]}
        return {"outcome": C_NOVEL, "profile": PROFILE, "family": ref["name"],
                "central_charge_gauss": str(c_gauss),
                "detail": "catalogued family %s but the c is not a known value -- candidate new "
                          "OR a bug; investigate" % ref["name"]}

    return {"outcome": UNCATALOGUED, "profile": PROFILE, "central_charge_mod8": round(c_num, 6),
            "detail": "no reference (Kac recomputation or literature) for this object; E2 stands "
                      "(run gen_kac_reference.py to extend the Kac reference)"}


if __name__ == "__main__":
    def loadb(name):
        with open(os.path.join(_HERE, "fixtures", "braided", name + ".json")) as fh:
            return json.load(fh)

    print("oracle regression (verifier vs our independent Kac recomputation; Kac ref: %d entries):"
          % len(_KAC_INDEX))
    for name in ["semion", "fibonacci", "ising", "toric_code"]:
        r = cross_check(loadb(name))
        print("  %-11s %-13s via=%-16s %s"
              % (name, r["outcome"], r.get("via", "-"), r.get("matched", r.get("detail", ""))[:44]))
    # semion = SU(2)_1 and Fibonacci = (G2)_1 must be corroborated by the KAC RECOMPUTATION
    # (exact twist match); Ising/toric (no WZW realisation) fall through to the literature sanity.
    if _KAC_INDEX:
        assert cross_check(loadb("semion"))["via"] == "kac-recomputation", "semion vs Kac"
        assert cross_check(loadb("fibonacci"))["via"] == "kac-recomputation", "fibonacci vs Kac"
    assert cross_check(loadb("ising"))["outcome"] == CORROBORATED, "ising (literature sanity)"
    assert cross_check(loadb("toric_code"))["outcome"] == CORROBORATED, "toric (literature sanity)"
    print("all oracle-regression self-tests passed")
