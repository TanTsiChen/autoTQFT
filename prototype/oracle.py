"""Object-level oracle regression (untrusted, non-authoritative) -- P2 verdict E3 cross-check.

Cross-checks a verified UMTC's EXACT-derived central charge c against the KNOWN c-values for
its fusion family, curated from the literature (Rowell-Stong-Wang classification; Kitaev's
16-fold way). This is NEVER a verification dependency (ADR 0006, [[external-oracles]]): it
CORROBORATES an already-exact-verified result -- a step toward verdict-level E3 -- and is
absent-tolerant, so the verifier is complete at E2 without it. Reading an oracle is itself a
common-mode risk (the WebFetch-miscount lesson), so the reference values are hand-curated with
cited sources and the comparison is EXACT (NF.is_zero on the Gauss form e^{2 pi i c/8}), not
numerical, and never trusted to deliver a verdict.

Outcomes of cross_check:
  CORROBORATED   -- the fusion family is catalogued and the exact c is a known value for it.
  C_NOVEL        -- the fusion family is catalogued but the exact c is NOT a known value
                    (a candidate new object OR a bug -- flagged for investigation, never
                    silently accepted).
  UNCATALOGUED   -- no reference entry for this fusion family (NOVEL fusion; E2 stands).
  NOT_APPLICABLE -- not a verified UMTC.

Pluggable: this literature reference table is the first backend; the local Kac (WZW c/(S,T),
a macOS universal binary in the repo) and the Gannon-Hohn object-level S/T/c database are
future backends (their I/O protocols are TBD), wired in behind the same cross_check contract.
"""
import sympy

import verify_modular as MOD
import kac_backend as KAC

PROFILE = "OracleRegression@v0-draft"

_KAC_OK = None                                          # cached Kac availability (checked once)


def _kac_available():
    global _KAC_OK
    if _KAC_OK is None:
        _KAC_OK = KAC.available()
    return _KAC_OK

CORROBORATED = "CORROBORATED"
C_NOVEL = "C_NOVEL"
UNCATALOGUED = "UNCATALOGUED"
NOT_APPLICABLE = "NOT_APPLICABLE"

_phi = sympy.Rational(1, 2) + sympy.sqrt(5) / 2

# Reference table: (rank, sorted quantum-dimension multiset) -> known modular data.
#   allowed_c : the set of central charges c (mod 8) the KNOWN unitary MTCs on this fusion
#               family carry (our verifier only PROVEs unitary, so non-unitary Galois cousins
#               like Yang-Lee are intentionally absent).  source : the citation.
# Matched numerically (rounded dims) for lookup; c is then corroborated EXACTLY.
_REFERENCE = [
    {"name": "Z2 pointed (semion / anti-semion)", "rank": 2, "dims": [1, 1],
     "allowed_c": [sympy.Integer(1), sympy.Integer(-1)],
     "wzw": ("A", 1, 1),                                 # SU(2)_1 -> c = 1 (the semion)
     "source": "Kitaev, Ann. Phys. 321 (2006); RSW rank<=4 classification"},
    {"name": "Fibonacci", "rank": 2, "dims": [1, float(_phi)],
     "allowed_c": [sympy.Rational(14, 5), sympy.Rational(-14, 5)],
     "wzw": ("G", 2, 1),                                 # (G2)_1 -> c = 14/5 (Fibonacci)
     "source": "Rowell-Stong-Wang, Comm. Math. Phys. 292 (2009)"},
    {"name": "Ising (16-fold-way sector)", "rank": 3, "dims": [1, 1, float(sympy.sqrt(2))],
     "allowed_c": [sympy.Rational(k, 2) for k in (1, 3, 5, 7, -1, -3, -5, -7)],
     "source": "Kitaev 16-fold way; Ann. Phys. 321 (2006)"},
    {"name": "Z2xZ2 toric code", "rank": 4, "dims": [1, 1, 1, 1],
     "allowed_c": [sympy.Integer(0)],
     "source": "Kitaev toric code; Ann. Phys. 303 (2003)"},
]


def _gauss(c):
    """The exact Gauss form e^{2 pi i c / 8} = exp(i pi c / 4) of a central charge c."""
    return sympy.exp(sympy.I * sympy.pi * sympy.sympify(c) / 4)


def _dim_signature(dims):
    return (len(dims), tuple(sorted(round(float(sympy.N(d)), 6) for d in dims)))


def _lookup(rank, dim_values):
    sig = _dim_signature(dim_values)
    for ref in _REFERENCE:
        if (ref["rank"], tuple(sorted(round(float(d), 6) for d in ref["dims"]))) == sig:
            return ref
    return None


def cross_check(spec):
    """Regress the spec's exact central charge against the literature. Untrusted: it never
    gates the modular verdict, only corroborates it (or flags an unexpected c)."""
    m = MOD.check(spec)
    if m["outcome"] != MOD.PROVED:
        return {"outcome": NOT_APPLICABLE, "profile": PROFILE,
                "detail": "not a verified UMTC (modular checker: %s)" % m["outcome"]}
    data = m["data"]
    dims = [sympy.sympify(v) for v in data["quantum_dimensions"].values()]
    c_gauss = sympy.sympify(data["central_charge_gauss"])

    ref = _lookup(len(dims), dims)
    if ref is None:
        return {"outcome": UNCATALOGUED, "profile": PROFILE,
                "detail": "no reference entry for this fusion family (NOVEL fusion); E2 stands",
                "central_charge_gauss": str(c_gauss)}

    import numberfield as NF
    matched_c = next((c for c in ref["allowed_c"]
                      if NF.is_zero(sympy.expand(c_gauss - _gauss(c)))), None)
    if matched_c is not None:
        res = {"outcome": CORROBORATED, "profile": PROFILE, "family": ref["name"],
               "central_charge": str(matched_c), "source": ref["source"],
               "detail": "exact central charge matches a known value for %s (independent "
                         "literature source) -- verdict corroborated toward E3" % ref["name"]}
        # Stronger: an independent COMPUTATION (Kac, WZW) of c, when the family has a WZW
        # realisation and Kac runs here -- an independent-implementation cross-check, not just
        # a table lookup. Untrusted, absent-tolerant (never gates; falls back to the table).
        if ref.get("wzw") and _kac_available():
            kc = KAC.central_charge(*ref["wzw"])
            if kc is not None:
                agrees = abs(float(matched_c) - kc) < 1e-9
                res["kac"] = {"wzw": ref["wzw"], "kac_central_charge": kc, "agrees": agrees}
                if agrees:
                    res["detail"] += ("; independently RE-COMPUTED by Kac (WZW %s%d level %d, "
                                      "c=%g) -- an independent implementation, E3" % (
                                          ref["wzw"][0], ref["wzw"][1], ref["wzw"][2], kc))
        return res
    return {"outcome": C_NOVEL, "profile": PROFILE, "family": ref["name"],
            "central_charge_gauss": str(c_gauss), "source": ref["source"],
            "detail": "fusion family %s is catalogued but the exact central charge is NOT a "
                      "known value -- a candidate new object OR a bug; investigate, never accept "
                      "silently" % ref["name"]}


if __name__ == "__main__":
    import json
    import os

    here = os.path.dirname(os.path.abspath(__file__))

    def loadb(name):
        with open(os.path.join(here, "fixtures", "braided", name + ".json")) as fh:
            return json.load(fh)

    print("object-level oracle regression (central charge vs literature):")
    expect = {"semion": (CORROBORATED, "1"), "fibonacci": (CORROBORATED, "14/5"),
              "ising": (CORROBORATED, "1/2"), "toric_code": (CORROBORATED, "0")}
    for name in ["semion", "fibonacci", "ising", "toric_code"]:
        r = cross_check(loadb(name))
        got = (r["outcome"], r.get("central_charge"))
        ok = "OK" if got == expect[name] else "MISMATCH exp %s" % (expect[name],)
        print("  %-11s %-13s c=%-6s [%s]  (%s)" % (name, r["outcome"], r.get("central_charge"),
                                                   ok, r.get("family", "")))
        assert got == expect[name], (name, got, expect[name])
    print("all oracle-regression self-tests passed (c corroborated vs literature)")
