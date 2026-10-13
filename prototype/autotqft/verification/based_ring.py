"""Exact checker for BasedRingProfile@v1 (prototype).

Draft prototype, not released. Checks the based-ring axioms of
docs/THEORY_AND_REALIZATION_CONTRACTS.md section 3.1 exactly, in integer
arithmetic. A PROVED result records the exact predicates checked here; it does
not claim a Lean proof or schedule additional formalization. Required assurance
is selected for the scientific claim, not inferred from the checker language.

Outcomes:
  PROVED / DISPROVED  -- exact scientific outcome (run COMPLETED)
  INPUT_INVALID / INPUT_INCOMPLETE -- input failures, NOT refutations
  UNSUPPORTED         -- out of the v1 profile scope, NOT a refutation
"""

PROFILE = "BasedRingProfile@v1"
CHECKER = "prototype-based-ring-checker@v0"

PROVED = "PROVED"
DISPROVED = "DISPROVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNSUPPORTED = "UNSUPPORTED"

REQUIRED_FIELDS = (
    "schema_version", "convention_version",
    "basis_labels", "unit_label", "dual", "fusion_coefficients",
)
_VERSION_PAIRS = {
    ("BasedRingPresentationSpec@v1", "autotqft-basedring-conventions@v0-draft"),
    ("FusionCategoryPresentationSpec@v1-draft", "autotqft-fusioncat-conventions@v0-draft"),
    ("BraidedFusionCategoryPresentationSpec@v1-draft", "autotqft-braided-conventions@v0-draft"),
}
_ALLOWED_FIELDS = {
    "BasedRingPresentationSpec@v1": set(REQUIRED_FIELDS),
    "FusionCategoryPresentationSpec@v1-draft": (
        set(REQUIRED_FIELDS) | {"f_symbols", "number_field", "derived_from"}),
    "BraidedFusionCategoryPresentationSpec@v1-draft": (
        set(REQUIRED_FIELDS) |
        {"f_symbols", "r_symbols", "number_field", "derived_from"}),
}


def _res(outcome, predicate, detail):
    return {"outcome": outcome, "profile": PROFILE, "checker": CHECKER,
            "predicate": predicate, "detail": detail}


def check(spec):
    """Run BasedRingProfile@v1 on a spec dict; return a result dict."""
    # ---- completeness / shape ----
    if not isinstance(spec, dict):
        return _res(INPUT_INVALID, "shape", "spec must be an object")
    missing = [f for f in REQUIRED_FIELDS if f not in spec]
    if missing:
        return _res(INPUT_INCOMPLETE, "shape", "missing required field(s): " + ", ".join(missing))

    labels = spec["basis_labels"]
    unit = spec["unit_label"]
    dual = spec["dual"]
    coeffs = spec["fusion_coefficients"]

    versions = (spec["schema_version"], spec["convention_version"])
    if versions not in _VERSION_PAIRS:
        return _res(
            INPUT_INVALID, "version",
            "unsupported or mismatched schema/convention pair %r" % (versions,))
    unknown = set(spec) - _ALLOWED_FIELDS[spec["schema_version"]]
    if unknown:
        return _res(
            INPUT_INVALID, "shape",
            "unknown top-level field(s) for %s: %s"
            % (spec["schema_version"], ", ".join(sorted(unknown))))
    for metadata in ("number_field", "derived_from"):
        if metadata in spec and not isinstance(spec[metadata], str):
            return _res(
                INPUT_INVALID, "shape",
                "%s is descriptive metadata and must be a string" % metadata)
    return check_data(labels, unit, dual, coeffs)


def check_data(labels, unit, dual, coeffs):
    """Check the based-ring mathematics, without a presentation envelope.

    ``coeffs`` is the validated sparse coefficient format shared with the
    scalar predicates. Public exact N tables are validated and normalized by
    their intake before reaching this kernel; metadata has no mathematical role.
    """
    if not isinstance(labels, list) or not labels:
        return _res(INPUT_INVALID, "shape", "basis_labels must be a non-empty list")
    if any(not isinstance(a, str) or not a or "|" in a for a in labels):
        return _res(
            INPUT_INVALID, "shape",
            "basis labels must be non-empty strings without the key delimiter '|'")
    if len(set(labels)) != len(labels):
        return _res(INPUT_INVALID, "shape", "basis_labels must be unique")
    label_set = set(labels)
    if not isinstance(unit, str):
        return _res(INPUT_INVALID, "shape", "unit_label must be a string")
    if unit not in label_set:
        return _res(INPUT_INVALID, "shape", "unit_label %r not in basis_labels" % (unit,))
    if not isinstance(dual, dict) or set(dual.keys()) != label_set:
        return _res(INPUT_INCOMPLETE, "dual", "dual must be a total map on basis_labels")
    for a, da in dual.items():
        if da not in label_set:
            return _res(INPUT_INVALID, "dual", "dual(%r)=%r not in basis_labels" % (a, da))

    # ---- coefficients: index closure + positive integrality (predicate 1) ----
    if not isinstance(coeffs, list):
        return _res(INPUT_INVALID, "coefficients", "fusion_coefficients must be a list")
    N = {}
    for i, e in enumerate(coeffs):
        if not isinstance(e, dict):
            return _res(INPUT_INVALID, "coefficients", "entry %d must be an object" % i)
        if not all(k in e for k in ("a", "b", "c", "n")):
            return _res(INPUT_INCOMPLETE, "coefficients", "entry %d missing a/b/c/n" % i)
        if set(e) != {"a", "b", "c", "n"}:
            return _res(INPUT_INVALID, "coefficients",
                        "entry %d has ignored/unknown fields" % i)
        a, b, c, n = e["a"], e["b"], e["c"], e["n"]
        if a not in label_set or b not in label_set or c not in label_set:
            return _res(INPUT_INVALID, "index_closure",
                        "entry %d: label not in basis_labels (%r,%r,%r)" % (i, a, b, c))
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            return _res(INPUT_INVALID, "integrality",
                        "entry %d: coefficient must be a positive integer, got %r" % (i, n))
        if (a, b, c) in N:
            return _res(INPUT_INVALID, "coefficients", "duplicate coefficient for (%r,%r,%r)" % (a, b, c))
        N[(a, b, c)] = n

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    # ---- predicate 2: unit equations  N[1,a,b] = N[a,1,b] = delta_{ab} ----
    for a in labels:
        for b in labels:
            want = 1 if a == b else 0
            if Nc(unit, a, b) != want:
                return _res(DISPROVED, "unit", "N[1,%s,%s]=%d != %d" % (a, b, Nc(unit, a, b), want))
            if Nc(a, unit, b) != want:
                return _res(DISPROVED, "unit", "N[%s,1,%s]=%d != %d" % (a, b, Nc(a, unit, b), want))

    # ---- predicate 4a: dual involution  1*=1, (a*)*=a ----
    if dual[unit] != unit:
        return _res(DISPROVED, "duality", "dual(1)=%s != 1" % dual[unit])
    for a in labels:
        if dual[dual[a]] != a:
            return _res(DISPROVED, "duality", "dual(dual(%s))=%s != %s" % (a, dual[dual[a]], a))

    # ---- predicate 4b: simple-unit pairing  N[a,b,1] = delta_{b,a*} ----
    for a in labels:
        astar = dual[a]
        for b in labels:
            want = 1 if b == astar else 0
            if Nc(a, b, unit) != want:
                return _res(DISPROVED, "pairing",
                            "N[%s,%s,1]=%d != delta(b,a*)=%d" % (a, b, Nc(a, b, unit), want))

    # ---- predicate 3: associativity ----
    #   sum_e N[a,b,e] N[e,c,d]  =  sum_e N[b,c,e] N[a,e,d]
    # Multiply the complete nonzero supports. Equality of the resulting
    # coefficient vectors checks every d, including absent (zero) entries.
    products = {}
    for (a, b, c), n in N.items():
        products.setdefault((a, b), []).append((c, n))
    for a in labels:
        for b in labels:
            for c in labels:
                left, right = {}, {}
                for e, n in products.get((a, b), ()):
                    for d, m in products.get((e, c), ()):
                        left[d] = left.get(d, 0) + n*m
                for e, n in products.get((b, c), ()):
                    for d, m in products.get((a, e), ()):
                        right[d] = right.get(d, 0) + n*m
                if left != right:
                    # Retain the original first-coordinate failure and bytes.
                    d = next(d for d in labels if left.get(d, 0) != right.get(d, 0))
                    lhs, rhs = left.get(d, 0), right.get(d, 0)
                    return _res(DISPROVED, "associativity",
                                "(a,b,c,d)=(%s,%s,%s,%s): LHS=%d != RHS=%d, residue=%d"
                                % (a, b, c, d, lhs, rhs, lhs - rhs))

    # ---- predicate 5: dual anti-involution vs multiplication  N[a,b,c] = N[b*,a*,c*] ----
    for a in labels:
        for b in labels:
            for c in labels:
                if Nc(a, b, c) != Nc(dual[b], dual[a], dual[c]):
                    return _res(DISPROVED, "dual_anti_mult",
                                "N[%s,%s,%s]=%d != N[%s*,%s*,%s*]=%d"
                                % (a, b, c, Nc(a, b, c), b, a, c, Nc(dual[b], dual[a], dual[c])))

    # ---- predicate 6: Frobenius reciprocity (derived cross-check) ----
    #   N[a,b,c] = N[a*,c,b] = N[c,b*,a]
    for a in labels:
        for b in labels:
            for c in labels:
                v = Nc(a, b, c)
                if Nc(dual[a], c, b) != v:
                    return _res(DISPROVED, "frobenius",
                                "N[%s,%s,%s]=%d != N[%s*,%s,%s]=%d"
                                % (a, b, c, v, a, c, b, Nc(dual[a], c, b)))
                if Nc(c, dual[b], a) != v:
                    return _res(DISPROVED, "frobenius",
                                "N[%s,%s,%s]=%d != N[%s,%s*,%s]=%d"
                                % (a, b, c, v, c, b, a, Nc(c, dual[b], a)))

    return _res(PROVED, None, "all BasedRingProfile@v1 predicates hold")
