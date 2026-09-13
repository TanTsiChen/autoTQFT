"""Object-level oracle regression (untrusted, non-authoritative) -- validate the verifier's
modular data against an INDEPENDENT, DETERMINISTIC recomputation.

Primary reference: `fixtures/kac_reference.json` -- the modular data (central charge + exact
conformal weights -> twists) of known low-rank WZW modular categories, RECOMPUTED by us with Kac (an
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
import itertools
import json
import os

import sympy

import verify_modular as MOD
from autotqft.backends import exact_algebraic as NF

PROFILE = "OracleRegression@v0-draft"

CORROBORATED = "CORROBORATED"
C_NOVEL = "C_NOVEL"
UNCATALOGUED = "UNCATALOGUED"
NOT_APPLICABLE = "NOT_APPLICABLE"
UNRESOLVED = "UNRESOLVED"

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
    {"name": "Ising (16-fold-way sector)", "rank": 3, "dims": [1, 1, sympy.sqrt(2)],
     "allowed_c": [sympy.Rational(k, 2) for k in (1, 3, 5, 7, -1, -3, -5, -7)],
     "source": "Kitaev 16-fold way, Ann. Phys. 321 (2006)"},
    {"name": "Z2xZ2 toric code", "rank": 4, "dims": [1, 1, 1, 1],
     "allowed_c": [sympy.Integer(0)], "source": "Kitaev toric code, Ann. Phys. 303 (2003)"},
]


def _exact_multiset_match(left, right):
    """Exact multiset equality: equal / different / unknown."""
    if len(left) != len(right):
        return "different"
    undecided = False
    for perm in itertools.permutations(right):
        statuses = [NF.zero_status(a - b) for a, b in zip(left, perm)]
        if all(status == "zero" for status in statuses):
            return "equal"
        if "nonzero" not in statuses:
            undecided = True
    return "unknown" if undecided else "different"


def _lit_lookup(rank, dim_values):
    undecided = False
    for ref in _LITERATURE:
        if ref["rank"] != rank:
            continue
        status = _exact_multiset_match(
            [sympy.sympify(d) for d in dim_values],
            [sympy.sympify(d) for d in ref["dims"]])
        if status == "equal":
            return ref, "equal"
        undecided = undecided or status == "unknown"
    return None, "unknown" if undecided else "different"


def cross_check(spec):
    """Regress a proved pseudo-unitary MTC's data against the independent Kac recomputation (and,
    for non-WZW objects, a weaker literature sanity table). Untrusted -- corroboration only."""
    m = MOD.check(spec)
    if m["outcome"] != MOD.PROVED:
        return {"outcome": NOT_APPLICABLE, "profile": PROFILE,
                "detail": "not a proved pseudo-unitary MTC (modular checker: %s)"
                          % m["outcome"]}
    data = m["data"]
    our_tw = _twist_multiset(data["twists"].values())
    c_num = _our_c(data["central_charge_gauss"])

    # primary: exact twist-multiset match against our own Kac recomputation.
    e = _KAC_INDEX.get(our_tw)
    if e is not None:
        c_gauss = sympy.sympify(data["central_charge_gauss"])
        expected_c = sympy.Rational(str(e["central_charge"]))
        c_status = NF.zero_status(
            c_gauss - sympy.exp(sympy.I * sympy.pi * expected_c / 4))
        if c_status == "unknown":
            return {"outcome": UNRESOLVED, "profile": PROFILE, "via": "kac-recomputation",
                    "matched": e["name"],
                    "detail": "twists match exactly, but the central-charge phase equality "
                              "could not be decided exactly"}
        if c_status == "nonzero":
            return {"outcome": C_NOVEL, "profile": PROFILE, "via": "kac-recomputation",
                    "matched": e["name"], "kac_central_charge": e["central_charge"],
                    "central_charge_gauss": str(c_gauss),
                    "detail": "twists match the Kac recomputation but the exact central-charge "
                              "phase differs; candidate finding or implementation error"}
        return {"outcome": CORROBORATED, "profile": PROFILE, "via": "kac-recomputation",
                "matched": e["name"], "wzw": e["wzw"], "kac_central_charge": e["central_charge"],
                "twists_agree": True, "c_agrees": True,
                "detail": "twists (T) match our INDEPENDENT Kac recomputation of %s exactly "
                          "(relabelling-invariant); central charge agrees -- two independent "
                          "deterministic computations, E3" % e["name"]}

    # secondary (weaker): literature sanity for objects with no WZW realisation.
    dims = [sympy.sympify(v) for v in data["quantum_dimensions"].values()]
    ref, family_status = _lit_lookup(len(dims), dims)
    if family_status == "unknown":
        return {"outcome": UNRESOLVED, "profile": PROFILE,
                "detail": "the exact dimension multiset could not be compared to the "
                          "secondary literature families"}
    if ref is not None:
        c_gauss = sympy.sympify(data["central_charge_gauss"])
        c_statuses = [
            (c, NF.zero_status(
                sympy.expand(c_gauss - sympy.exp(sympy.I * sympy.pi * c / 4))))
            for c in ref["allowed_c"]]
        matched_c = next((c for c, status in c_statuses if status == "zero"), None)
        if matched_c is not None:
            return {"outcome": CORROBORATED, "profile": PROFILE, "via": "literature",
                    "matched": ref["name"], "central_charge": str(matched_c), "source": ref["source"],
                    "detail": "no WZW realisation in the Kac reference; central charge matches a "
                              "hand-curated literature value for %s (WEAKER, secondary sanity)" % ref["name"]}
        if any(status == "unknown" for _c, status in c_statuses):
            return {"outcome": UNRESOLVED, "profile": PROFILE, "family": ref["name"],
                    "central_charge_gauss": str(c_gauss),
                    "detail": "family dimensions match exactly, but central-charge phase "
                              "comparison is undecidable"}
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
