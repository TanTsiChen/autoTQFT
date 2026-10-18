"""Exact complete scalar fusion and braiding predicates.

Stage-2 verifier. Given a based-ring-consistent presentation plus its F-symbols
(exact algebraic numbers), it checks the pentagon equations exactly, in a chosen
number field, via SymPy. It builds ON the based-ring checker: a based ring is a
necessary condition, so the fusion input is first run through
`verify_based_ring` and only then the pentagon.

F-symbol convention (multiplicity-free): `[F^{abc}_d]_{ef}` is the associator
matrix element for reassociating `(ab)c -> d` through `e in a*b` into
`a(bc) -> d` through `f in b*c`. F-symbols with a unit external leg take the
standard gauge value (a Kronecker delta). Every admissible nonunit entry must
be supplied, including zeros; only fusion-forbidden entries are implicitly 0.

Pentagon (summed over h):
  [F^{fcd}_e]_{gl} [F^{abl}_e]_{fk}
     = sum_h [F^{abc}_g]_{fh} [F^{ahd}_e]_{gk} [F^{bcd}_k]_{hl}

Outcomes:
  PROVED / DISPROVED         -- exact scientific outcome
  INPUT_INVALID / INPUT_INCOMPLETE -- input failures, not refutations
  UNSUPPORTED                -- out of v1 scope (e.g. multiplicity N>1)
  UNRESOLVED                 -- an equation sympy could not exactly decide
"""
import sympy
import jsonschema

from autotqft.verification import based_ring as VBR
from autotqft.evidence import category_contract as CONTRACT
from autotqft.backends import exact_algebraic as NF
from autotqft.backends import scalar_alphabets as ALPHABETS
from autotqft.evidence import exact_json as CI

PROFILE = "FusionCategoryProfile@v1-draft"
CHECKER = "prototype-pentagon-checker@v0"

PROVED = "PROVED"
DISPROVED = "DISPROVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNSUPPORTED = "UNSUPPORTED"
UNRESOLVED = "UNRESOLVED"

_SYMS = {"GoldenRatio": sympy.GoldenRatio}


def as_fusion_spec(spec):
    """Return a presentation envelope for an N+F fusion-category table.

    Adding F-symbols changes the scientific contract of a based-ring
    presentation.  Candidate generators must make that transition explicit
    instead of leaving a based-ring schema label on a richer object.
    """
    out = dict(spec)
    out["schema_version"] = "FusionCategoryPresentationSpec@v1-draft"
    out["convention_version"] = "autotqft-fusioncat-conventions@v0-draft"
    return out


def _res(outcome, predicate, detail):
    return {"outcome": outcome, "profile": PROFILE, "checker": CHECKER,
            "predicate": predicate, "detail": detail}


def _singular_over_K(rows, K):
    """Is the square matrix `rows` (K-domain entries) singular? Exact Gaussian
    elimination; K is a field so every nonzero pivot inverts."""
    n = len(rows)
    rows = [list(r) for r in rows]
    for col in range(n):
        piv = next((r for r in range(col, n) if rows[r][col] != K.zero), None)
        if piv is None:
            return True
        rows[col], rows[piv] = rows[piv], rows[col]
        inv = K.one / rows[col][col]
        for r in range(col + 1, n):
            fac = rows[r][col] * inv
            if fac != K.zero:
                rows[r] = [rows[r][cc] - fac * rows[col][cc] for cc in range(n)]
    return False


def _fusion_supports(labels, Nc):
    """Ordered product and right-input supports of the checked fusion tensor."""
    products = {(a, b): tuple(c for c in labels if Nc(a, b, c))
                for a in labels for b in labels}
    right_inputs = {(a, c): tuple(b for b in labels if Nc(a, b, c))
                    for a in labels for c in labels}
    return products, right_inputs


def _noninvertible_F(labels, unit, Nc, FK, K):
    """The associator of a fusion category is an ISOMORPHISM, so every F-matrix
    [F^{abc}_d]_{ef} (a,b,c non-unit) must be invertible -- a necessary condition the
    pentagon equations alone do not force (degenerate pentagon solutions exist on lower
    strata). Returns the first (a,b,c,d) whose F-block is non-square or singular (an
    exact test over K), or None if all associator blocks are invertible."""
    non = [x for x in labels if x != unit]
    for a in non:
        for b in non:
            for c in non:
                for d in labels:
                    es = [e for e in labels if Nc(a, b, e) and Nc(e, c, d)]
                    fs = [f for f in labels if Nc(b, c, f) and Nc(a, f, d)]
                    if not es:
                        continue
                    if len(es) != len(fs):
                        return (a, b, c, d)                # non-square: cannot be an iso
                    if _singular_over_K([[FK(a, b, c, d, e, f) for f in fs] for e in es], K):
                        return (a, b, c, d)
    return None


def exact_value(s):
    """Decode a trusted legacy expression or preserve an already exact value.

    Modern proposal inputs use selected_presentation, never this string path.
    Only SympifyError denotes invalid expression syntax; operational failures
    must reach the verifier boundary as nonresults, not input refutations.
    """
    if isinstance(s, sympy.Expr):
        return s
    return sympy.sympify(s, locals=_SYMS)


def check(spec):
    # ---- necessary condition: a valid based ring ----
    br = VBR.check(spec)
    if br["outcome"] in (VBR.INPUT_INVALID, VBR.INPUT_INCOMPLETE):
        return _res(br["outcome"], "based_ring:" + br["predicate"], br["detail"])
    if br["outcome"] == VBR.DISPROVED:
        return _res(DISPROVED, "based_ring:" + br["predicate"],
                    "fails the based-ring necessary condition: " + br["detail"])
    if spec["schema_version"] not in (
            "FusionCategoryPresentationSpec@v1-draft",
            "BraidedFusionCategoryPresentationSpec@v1-draft"):
        return _res(
            INPUT_INVALID, "version",
            "fusion-category checking requires the registered fusion or braided "
            "presentation schema")
    if "f_symbols" not in spec:
        return _res(INPUT_INCOMPLETE, "f_symbols", "missing required field: f_symbols")
    return _check_fusion_data(spec["basis_labels"], spec["unit_label"],
        spec["dual"], spec["fusion_coefficients"], spec["f_symbols"])


def check_fusion_data(labels, unit, dual, coefficients, f_symbols):
    """Exact complete scalar N/F, independent of research or receipt protocols."""
    br = VBR.check_data(labels, unit, dual, coefficients)
    if br["outcome"] != PROVED:
        return _res(br["outcome"], "based_ring:" + str(br["predicate"]), br["detail"])
    return _check_fusion_data(labels, unit, dual, coefficients, f_symbols)


def _check_fusion_data(labels, unit, dual, coefficients, f_symbols):

    # ---- multiplicity-free scope ----
    N = {}
    for e in coefficients:
        N[(e["a"], e["b"], e["c"])] = e["n"]
        if e["n"] > 1:
            return _res(UNSUPPORTED, "multiplicity",
                        "N[%s,%s,%s]=%d; v1 pentagon is multiplicity-free"
                        % (e["a"], e["b"], e["c"], e["n"]))

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    # ---- F-symbols ----
    if not isinstance(f_symbols, dict):
        return _res(INPUT_INVALID, "f_symbols", "f_symbols must be an object")
    Ftab = {}
    for key, v in f_symbols.items():
        if not isinstance(key, str):
            return _res(INPUT_INVALID, "f_symbols", "every F-symbol key must be a string")
        if isinstance(v, bool) or not isinstance(v, (str, int, sympy.Expr)):
            return _res(
                INPUT_INVALID, "f_symbols",
                "F-symbol %s must be an exact expression string or integer" % key)
        parts = key.split("|")
        if len(parts) != 6 or any(p not in labels for p in parts):
            return _res(INPUT_INVALID, "f_symbols",
                        "bad F-symbol key %r (want a|b|c|d|e|f over basis)" % key)
        try:
            value = exact_value(v)
        except sympy.SympifyError as exc:
            return _res(INPUT_INVALID, "f_symbols", "unparseable value %r: %s" % (v, exc))
        if getattr(value, "free_symbols", set()):
            return _res(INPUT_INVALID, "f_symbols",
                        "F-symbol %s contains free symbol(s); a concrete exact algebraic "
                        "value is required" % key)
        if value.atoms(sympy.Float):
            return _res(INPUT_INVALID, "f_symbols",
                        "F-symbol %s contains floating-point data; use an exact algebraic "
                        "expression instead" % key)
        Ftab[tuple(parts)] = value

    def allowed(a, b, c, d, e, f):
        return Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d)

    # The compact presentation may omit unit-leg and fusion-forbidden entries because
    # their values are fixed by convention. If it supplies one redundantly, however,
    # it must agree exactly with that convention. Silently ignoring a contradictory
    # entry would certify a different table from the table the input actually states.
    for key, value in Ftab.items():
        a, b, c, d, e, f = key
        expected = None
        if not allowed(a, b, c, d, e, f):
            expected = sympy.Integer(0)
        elif a == unit:
            expected = sympy.Integer(1) if (e == b and f == d) else sympy.Integer(0)
        elif b == unit:
            expected = sympy.Integer(1) if (e == a and f == c) else sympy.Integer(0)
        elif c == unit:
            expected = sympy.Integer(1) if (e == d and f == b) else sympy.Integer(0)
        if expected is None:                            # a genuine all-nonunit datum
            continue
        status = NF.zero_status(value - expected)
        rendered = "|".join(key)
        if status == "unknown":
            return _res(UNRESOLVED, "f_symbols",
                        "could not decide exactly whether redundant F-symbol %s agrees "
                        "with its canonical value %s" % (rendered, expected))
        if status == "nonzero":
            return _res(INPUT_INVALID, "f_symbols",
                        "redundant F-symbol %s contradicts its canonical value %s"
                        % (rendered, expected))

    # ---- coverage: every all-non-unit allowed F-channel must be provided ----
    # A missing key would silently default to 0 (an unspecified associator entry), so
    # PROVED would certify a table the input never fully gave. Require them all present.
    non = [x for x in labels if x != unit]
    missing = next(((a, b, c, d, e, f) for a in non for b in non for c in non
                    for d in labels for e in labels for f in labels
                    if allowed(a, b, c, d, e, f) and (a, b, c, d, e, f) not in Ftab), None)
    if missing is not None:
        return _res(INPUT_INCOMPLETE, "f_symbols",
                    "missing F-symbol for the allowed channel %s|%s|%s|%s|%s|%s (it would "
                    "silently default to 0, an unspecified associator entry)" % missing)

    def F(a, b, c, d, e, f):                       # sympy, for the (rare) failure message
        if not allowed(a, b, c, d, e, f):
            return sympy.Integer(0)
        if a == unit:
            return sympy.Integer(1) if (e == b and f == d) else sympy.Integer(0)
        if b == unit:
            return sympy.Integer(1) if (e == a and f == c) else sympy.Integer(0)
        if c == unit:
            return sympy.Integer(1) if (e == d and f == b) else sympy.Integer(0)
        return Ftab.get((a, b, c, d, e, f), sympy.Integer(0))

    # Exact, fast domain arithmetic in the F-symbols' number field: `==` is a
    # coefficient-vector comparison, so the pentagon loop never builds a sympy
    # expression or calls minimal_polynomial per equation.
    try:
        K = NF.Field(list(Ftab.values()))
        # Match the hexagon owner: coerce each structurally identical atom once
        # in this field, while preserving every original F occurrence below.
        atoms = {v: K(v) for v in dict.fromkeys(Ftab.values())}
        FtabK = {key: atoms[v] for key, v in Ftab.items()}
    except (NF.FieldConstructionError, ValueError, TypeError) as exc:
        return _res(UNRESOLVED, "number_field",
                    "could not construct/coerce into one exact F-symbol field: %s" % exc)

    def FK(a, b, c, d, e, f):
        if not allowed(a, b, c, d, e, f):
            return K.zero
        if a == unit:
            return K.one if (e == b and f == d) else K.zero
        if b == unit:
            return K.one if (e == a and f == c) else K.zero
        if c == unit:
            return K.one if (e == d and f == b) else K.zero
        return FtabK.get((a, b, c, d, e, f), K.zero)

    # ---- rigidity / duality-bubble nondegeneracy ----
    # Pentagon and invertibility of the full associator blocks do not by
    # themselves make the reconstructed semisimple monoidal category rigid.
    # Under this skeletal convention, the simple dual selected by the based
    # ring is realised iff [F^{a,a*,a}_a]_{1,1} is nonzero.
    for a in non:
        if FK(a, dual[a], a, a, unit, unit) == K.zero:
            return _res(DISPROVED, "rigidity",
                        "F-bubble [F^{%s,%s,%s}_%s]_{1,1}=0; the supplied "
                        "pentagon solution is not a rigid fusion-category "
                        "presentation" % (a, dual[a], a, a))

    # ---- pentagon ----
    # A source/target basis path requires N(a,b,f), N(f,c,g), N(g,d,e),
    # N(c,d,l), N(b,l,k), N(a,k,e). Each missing factor makes both sides
    # identically zero by the already checked F support, not by a fitted value.
    # The intermediate path additionally requires N(b,c,h), N(a,h,g),
    # N(h,d,k); omitted summands are exactly zero. Keep label order so even
    # the first-failure coordinates and full symbolic residue are unchanged.
    # With the checked strict unit convention, a unit among a,b,c,d
    # collapses both paths to the SAME F coefficient (or structural zero).
    # Those equations are discharged by N/unit and redundant-F checks above;
    # no pentagon assumption or nonunit F value is used in this reduction.
    products, right_inputs = _fusion_supports(labels, Nc)
    for a in non:
        for b in non:
            for c in non:
                for d in non:
                    for e in labels:
                        for f in products[a, b]:
                            for g in products[f, c]:
                                if not Nc(g, d, e):
                                    continue
                                for k in right_inputs[a, e]:
                                    for l in products[c, d]:
                                        if not Nc(b, l, k):
                                            continue
                                        lhs = FK(f, c, d, e, g, l) * FK(a, b, l, e, f, k)
                                        rhs = K.zero
                                        for h in products[b, c]:
                                            if not (Nc(a, h, g) and Nc(h, d, k)):
                                                continue
                                            rhs = rhs + (FK(a, b, c, g, f, h)
                                                         * FK(a, h, d, e, g, k)
                                                         * FK(b, c, d, k, h, l))
                                        if lhs == rhs:
                                            continue
                                        diff = sympy.expand(
                                            F(f, c, d, e, g, l) * F(a, b, l, e, f, k)
                                            - sum((F(a, b, c, g, f, h) * F(a, h, d, e, g, k)
                                                   * F(b, c, d, k, h, l) for h in labels),
                                                  sympy.Integer(0)))
                                        where = ",".join([a, b, c, d, e, f, g, k, l])
                                        return _res(DISPROVED, "pentagon",
                                                    "(a,b,c,d,e,f,g,k,l)=(%s): residue=%s"
                                                    % (where, sympy.nsimplify(diff)))

    # ---- associator invertibility (a fusion-category axiom beyond the pentagon) ----
    bad = _noninvertible_F(labels, unit, Nc, FK, K)
    if bad is not None:
        return _res(DISPROVED, "associator_invertible",
                    "the F-matrix [F^{%s%s%s}_%s] is singular: the associator is not an "
                    "isomorphism (a degenerate pentagon solution, not a fusion category)" % bad)

    return _res(PROVED, None,
                "all pentagon equations hold, every associator F-matrix is invertible, "
                "and every simple duality bubble is nonzero")


def _braided_res(outcome, predicate, detail):
    return {"outcome": outcome, "profile": "BraidedFusionCategoryProfile@v1-draft",
            "checker": "prototype-hexagon-checker@v0",
            "predicate": predicate, "detail": detail}


def fusion_data(spec):
    """(labels, unit, Nc, F) for a spec already validated as a fusion category."""
    return fusion_symbols(spec["basis_labels"], spec["unit_label"],
                          spec["fusion_coefficients"], spec["f_symbols"])


def fusion_symbols(labels, unit, coefficients, f_symbols):
    """Scalar associator accessor in the checked strict-unit convention."""
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in coefficients}

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    Ftab = {tuple(k.split("|")): exact_value(v) for k, v in f_symbols.items()}

    def allowed(a, b, c, d, e, f):
        return Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d)

    def F(a, b, c, d, e, f):
        if not allowed(a, b, c, d, e, f):
            return sympy.Integer(0)
        if a == unit:
            return sympy.Integer(1) if (e == b and f == d) else sympy.Integer(0)
        if b == unit:
            return sympy.Integer(1) if (e == a and f == c) else sympy.Integer(0)
        if c == unit:
            return sympy.Integer(1) if (e == d and f == b) else sympy.Integer(0)
        return Ftab.get((a, b, c, d, e, f), sympy.Integer(0))

    return labels, unit, Nc, F


def check_braided(spec):
    """Check complete N/F and both scalar hexagons exactly.

    R[a|b|c] is the eigenvalue of a over b in channel c; unit legs are
    one and forbidden channels zero. For every a,b,c,d,e,g, sum over f:
      R(c,a,e) F(a,c,b,d,e,g) R(c,b,g)
        = sum F(c,a,b,d,e,f) R(c,f,d) F(a,b,c,d,f,g).
    The second orientation inverts R and swaps its two input labels.
    A complete nonsingular associator and nonzero allowed R are prerequisites.
    """
    # ---- necessary condition: a valid fusion category (pentagon) ----
    fc, braided = check_stages(spec)
    if fc["outcome"] in (INPUT_INVALID, INPUT_INCOMPLETE, UNSUPPORTED):
        return _braided_res(fc["outcome"], "fusion_category:%s" % fc["predicate"], fc["detail"])
    if fc["outcome"] == DISPROVED:
        return _braided_res(DISPROVED, "fusion_category:%s" % fc["predicate"],
                    "fails the fusion-category necessary condition: " + fc["detail"])
    if fc["outcome"] == UNRESOLVED:
        return _braided_res(UNRESOLVED, "fusion_category", fc["detail"])
    return braided


def check_stages(spec):
    """Check full fusion once, then its braiding; retain both stage outcomes."""
    fusion = check(spec)
    return fusion, check_braiding_after_fusion(spec) if fusion["outcome"] == PROVED else None


def selected_presentation(raw, *, braided=True):
    """Read the historical scalar envelope at its remaining explicit callers."""
    try:
        spec = CI.loads_exact_json(raw.decode("utf-8"))
        data = select_data(spec, braided=braided)
    except (UnicodeError, ValueError):
        return None
    if data is None:
        return None
    selected = dict(
        schema_version="BraidedFusionCategoryPresentationSpec@v1-draft",
        convention_version="autotqft-braided-conventions@v0-draft",
        basis_labels=data["labels"], unit_label=data["unit"], dual=data["dual"],
        fusion_coefficients=data["coefficients"], f_symbols=data["f_symbols"],
        r_symbols=data["r_symbols"])
    if not braided:
        selected.pop("r_symbols")
        selected = as_fusion_spec(selected)
    return selected


def select_data(spec, *, braided=True):
    """Read the existing raw-input selection boundary for remaining callers."""
    try:
        CONTRACT.validate_complete_spec_v3(spec, braided=braided)
        return select_checked_data(spec)
    except (UnicodeError, ValueError, jsonschema.ValidationError):
        return None


def select_checked_data(spec):
    """Choose arithmetic for already validated complete mathematical data.

    Selection is not acceptance. Unsupported alphabets return None for native
    checking; unexpected arithmetic failures propagate as operational failures.
    """
    if (not isinstance(spec, dict) or not isinstance(spec.get("labels"), list)
            or not 1 <= len(spec["labels"]) <= 9
            or any(not isinstance(spec.get(table), dict) for table in ("F", "R"))):
        return None
    if spec["indexing"] != "scalar@v1" or not spec.get("multiplicity_free", True):
        return None
    positive_rows = [row for row in spec["N"] if row[3]]
    atoms = {CI.canonical_json(value):value
             for table in ("F", "R") for value in spec[table].values()}
    if all(set(value) == {"rat"}
            for table in ("F", "R") for value in spec[table].values()):
        decoded = {key:sympy.Rational(*value["rat"]) for key,value in atoms.items()}
    else:
        pointed = (len(positive_rows) == len(spec["labels"]) ** 2
            and len({tuple(row[:2]) for row in positive_rows}) == len(positive_rows)
            and all(row[3] == 1 for row in positive_rows))
        phases = dict(ALPHABETS.phase_values_24()) if pointed else {}
        if atoms.keys() <= phases.keys():
            decoded = phases
        else:
            decoded = ALPHABETS.scalar_field_values(atoms.values(),
                generator=spec.get("coefficient_field"))
            if decoded is None:
                return None
    fusion = {(a,b,c): value for a,b,c,value in spec["N"]}
    dual = {}
    for a in spec["labels"]:
        partners = [b for b in spec["labels"] if fusion.get((a,b,spec["unit"]),0) == 1]
        if len(partners) != 1:
            return None
        dual[a] = partners[0]
    return dict(
        labels=spec["labels"], unit=spec["unit"], dual=dual,
        coefficients=[dict(a=a,b=b,c=c,n=n) for a,b,c,n in positive_rows],
        f_symbols={key:decoded[CI.canonical_json(value)] for key,value in spec["F"].items()},
        r_symbols={key:decoded[CI.canonical_json(value)] for key,value in spec["R"].items()})


def check_braiding_after_fusion(spec):
    """Both hexagons, requiring the caller's exact positive N/F parent binding.

    This mathematical predicate does not validate a receipt or prove N/F. The
    full checker calls it after its own positive fusion result; a dependent
    executor must first bind every N/F coordinate to a proved fusion parent.
    """
    if spec["schema_version"] != "BraidedFusionCategoryPresentationSpec@v1-draft":
        return _braided_res(
            INPUT_INVALID, "version",
            "braided checking requires the registered braided presentation schema")

    if "r_symbols" not in spec:
        return _braided_res(INPUT_INCOMPLETE, "r_symbols", "missing required field: r_symbols")
    return check_braiding_data(spec["basis_labels"], spec["unit_label"],
        spec["fusion_coefficients"], spec["f_symbols"], spec["r_symbols"])


def check_braiding_data(labels, unit, coefficients, f_symbols, r_symbols):
    """Both hexagons, conditional on these exact N/F having been proved.

    The full category operation establishes that premise. This lower predicate
    neither reads products nor upgrades an R-only result to complete N/F/R.
    """
    labels, unit, Nc, F = fusion_symbols(labels, unit, coefficients, f_symbols)

    # A braiding c_{a,b}: a⊗b -> b⊗a requires the fusion multiplicities to
    # agree channel by channel. Do not rely on the hexagon equations to expose
    # a non-commutative Grothendieck ring indirectly.
    for a in labels:
        for b in labels:
            for c in labels:
                if Nc(a, b, c) != Nc(b, a, c):
                    return _braided_res(DISPROVED, "braided_commutativity",
                                "N[%s,%s,%s]=%d != N[%s,%s,%s]=%d; a braiding "
                                "cannot exist" % (a, b, c, Nc(a, b, c),
                                                  b, a, c, Nc(b, a, c)))

    # ---- R-symbols ----
    if not isinstance(r_symbols, dict):
        return _braided_res(INPUT_INVALID, "r_symbols", "r_symbols must be an object")
    Rtab = {}
    for key, v in r_symbols.items():
        if not isinstance(key, str):
            return _braided_res(INPUT_INVALID, "r_symbols", "every R-symbol key must be a string")
        if isinstance(v, bool) or not isinstance(v, (str, int, sympy.Expr)):
            return _braided_res(
                INPUT_INVALID, "r_symbols",
                "R-symbol %s must be an exact expression string or integer" % key)
        parts = key.split("|")
        if len(parts) != 3 or any(p not in labels for p in parts):
            return _braided_res(INPUT_INVALID, "r_symbols", "bad R-symbol key %r (want a|b|c)" % key)
        try:
            value = exact_value(v)
        except sympy.SympifyError as exc:
            return _braided_res(INPUT_INVALID, "r_symbols", "unparseable value %r: %s" % (v, exc))
        if getattr(value, "free_symbols", set()):
            return _braided_res(INPUT_INVALID, "r_symbols",
                        "R-symbol %s contains free symbol(s); a concrete exact algebraic "
                        "value is required" % key)
        if value.atoms(sympy.Float):
            return _braided_res(INPUT_INVALID, "r_symbols",
                        "R-symbol %s contains floating-point data; use an exact algebraic "
                        "expression instead" % key)
        Rtab[tuple(parts)] = value

    # Unit-leg and fusion-forbidden entries are fixed (1 and 0 respectively) and
    # may be omitted. A redundant supplied entry is part of the stated table, so
    # require exact agreement instead of silently replacing it in the accessor.
    for key, value in Rtab.items():
        a, b, c = key
        expected = None
        if not Nc(a, b, c):
            expected = sympy.Integer(0)
        elif a == unit or b == unit:
            expected = sympy.Integer(1)
        if expected is None:
            continue
        status = NF.zero_status(value - expected)
        rendered = "|".join(key)
        if status == "unknown":
            return _braided_res(UNRESOLVED, "r_symbols",
                        "could not decide exactly whether redundant R-symbol %s agrees "
                        "with its canonical value %s" % (rendered, expected))
        if status == "nonzero":
            return _braided_res(INPUT_INVALID, "r_symbols",
                        "redundant R-symbol %s contradicts its canonical value %s"
                        % (rendered, expected))

    # ---- coverage + non-degeneracy: every all-non-unit allowed R-channel must be
    # provided (a missing key would silently default to 0) and nonzero (a braiding
    # eigenvalue is invertible), else PROVED would certify an under-specified braiding.
    non = [x for x in labels if x != unit]
    for a in non:
        for b in non:
            for c in labels:
                if not Nc(a, b, c):
                    continue
                if (a, b, c) not in Rtab:
                    return _braided_res(INPUT_INCOMPLETE, "r_symbols",
                                "missing R-symbol for the allowed channel %s|%s|%s (it would "
                                "silently default to 0)" % (a, b, c))
                nondegenerate = NF.zero_status(Rtab[(a, b, c)])
                if nondegenerate == "unknown":
                    return _braided_res(UNRESOLVED, "braiding_nondegenerate",
                                "could not decide exactly whether R^{%s%s}_%s is zero; "
                                "invertibility is required before the hexagon check"
                                % (a, b, c))
                if nondegenerate == "zero":
                    return _braided_res(DISPROVED, "braiding_nondegenerate",
                                "R^{%s%s}_%s = 0: a degenerate (non-invertible) braiding "
                                "eigenvalue, not a braiding" % (a, b, c))

    def R(a, b, c):                                     # sympy, for the failure message
        if not Nc(a, b, c):
            return sympy.Integer(0)
        if a == unit or b == unit:
            return sympy.Integer(1)
        return Rtab.get((a, b, c), sympy.Integer(0))

    def Rinv(a, b, c):
        val = R(a, b, c)
        return sympy.Integer(0) if val == 0 else 1 / val

    # All hexagons share the same finite F/R alphabet. Construct its exact
    # field once, instead of a minimal polynomial for every residual. A
    # construction/coercion failure preserves the complete symbolic route;
    # it is neither a category rejection nor permission to skip equations.
    FK, RK, RIK = F, R, Rinv
    field = None
    zero = sympy.Integer(0)
    try:
        values = [zero, sympy.Integer(1),
                  *(exact_value(v) for v in f_symbols.values()), *Rtab.values()]
        proposed = NF.Field(values)
        atoms = {value: proposed(value) for value in dict.fromkeys(values)}
        inverses = {value: proposed.zero if atoms[value] == proposed.zero else proposed.one / atoms[value]
                    for value in dict.fromkeys([zero, sympy.Integer(1), *Rtab.values()])}
    except (NF.FieldConstructionError, ValueError, TypeError):
        pass
    else:
        field, zero = proposed, proposed.zero
        FK = lambda *args: atoms[F(*args)]
        RK = lambda *args: atoms[R(*args)]
        RIK = lambda *args: inverses[R(*args)]

    # ---- hexagon equations ----
    # Both sides require N(c,a,e), N(c,b,g), N(e,b,d), N(a,g,d), and
    # each rhs term requires N(a,b,f). Fusion validity/support and braiding
    # commutativity were checked above, so absent factors mean identically
    # zero equations/terms, not a fitted cancellation. Ordered supports keep
    # the first-failure coordinates and complete symbolic residue unchanged.
    # A unit among a,b,c leaves the identical R (respectively inverse R)
    # on both sides, or 1 when c is the unit. The checked unit/support
    # convention discharges both orientations, even for otherwise invalid R.
    products, _ = _fusion_supports(labels, Nc)
    for a in non:
        for b in non:
            for c in non:
                for d in labels:
                    for e in products[c, a]:
                        if not Nc(e, b, d):
                            continue
                        for g in products[c, b]:
                            if not Nc(a, g, d):
                                continue
                            F0 = FK(a, c, b, d, e, g)
                            lhs1 = RK(c, a, e) * F0 * RK(c, b, g)
                            lhs2 = RIK(a, c, e) * F0 * RIK(b, c, g)
                            rhs1 = rhs2 = zero
                            for f in products[a, b]:
                                fac = FK(c, a, b, d, e, f) * FK(a, b, c, d, f, g)
                                if fac == zero:
                                    continue
                                rhs1 += fac * RK(c, f, d)
                                rhs2 += fac * RIK(f, c, d)
                            for tag, lhs, rhs in (("hexR", lhs1, rhs1), ("hexRinv", lhs2, rhs2)):
                                if field is not None:
                                    if lhs == rhs:
                                        continue
                                    # Preserve the original symbolic first-failure
                                    # evidence, not a field-dependent rendering.
                                    braid = R if tag == "hexR" else Rinv
                                    left = (braid(c, a, e) * F(a, c, b, d, e, g) * braid(c, b, g)
                                            if tag == "hexR" else
                                            braid(a, c, e) * F(a, c, b, d, e, g) * braid(b, c, g))
                                    right = sum((F(c, a, b, d, e, f) * F(a, b, c, d, f, g) *
                                                 (braid(c, f, d) if tag == "hexR" else braid(f, c, d))
                                                 for f in labels), sympy.Integer(0))
                                    resid, status = sympy.expand(left - right), "nonzero"
                                else:
                                    resid = sympy.expand(lhs - rhs)
                                    status = NF.zero_status(resid)
                                if status == "zero":
                                    continue
                                where = ",".join([a, b, c, d, e, g])
                                if status == "unknown":     # exact test inconclusive -> never guess
                                    return _braided_res(UNRESOLVED, tag,
                                                "(a,b,c,d,e,g)=(%s): hexagon residue could not be "
                                                "exactly decided zero or nonzero" % where)
                                return _braided_res(DISPROVED, tag,
                                            "(a,b,c,d,e,g)=(%s): residue=%s"
                                            % (where, sympy.nsimplify(resid)))

    return _braided_res(PROVED, None, "both hexagon equations hold in the given field")
