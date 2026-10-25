"""Exact category input, verifier-output and empty-domain proposal contracts.

Python validates scalar/multiplicity coordinates and exact-root syntax before
native verification. Legacy scalar spec@v1 remains an external recognition
input; all matrix inputs and new exact evidence use spec@v3. Verifier rows are validated when
consumed. Shape and accounting checks never replace exact mathematics.

The obsolete whole ring-result and compact KB-grade protocols are recoverable
at Git revision ad954dd7. Current empty-domain proposals still share the
NOCAT schema definitions, pivot partition and complete witness references;
those producer checks do not grant a no-categorification verdict.
"""
import functools
from itertools import islice
import json
import math
import os
import re
from fractions import Fraction

import jsonschema
from autotqft.backends import exact_algebraic as EXACT

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
SPEC_V1 = "spec@v1"
SPEC_V3 = "spec@v3"
VERDICTS_V1 = "verdicts@v1"
FUSION_CATEGORY_REALIZATION_V1 = "fusion-category-realization@v1"

# Optional property vocabulary, not complete-category admission conditions.
CATEGORY_PROPERTY_SCOPES = {
    "unitarizable": "fusion_parent",
    "nondegenerate": "given_braiding",
    "symmetric": "given_braiding",
    "center_is_svec": "given_braiding",
    "ribbon": "supplied_twists",
    "unitary_ribbon": "supplied_twists",
    "modular": "given_braiding_and_supplied_twists",
    "unitary_modular": "given_braiding_and_supplied_twists",
    "unitary_super_modular": "given_braiding_and_supplied_twists",
}


def category_property_summary(spec, *, braided, witnesses, checks):
    """Derive optional properties from recorded predicates, without algebra.

    This is the shared live/cold consequence rule, not a verifier or producer
    authentication. Checks and their exact inputs must come from the same
    retained assessment. In particular, a failed witness is not nonexistence.
    """
    allowed = {"metric", "ribbon", "unitary_ribbon", "transparency", "central_exchange", "structure_execution"}
    outcomes = {"PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE", "UNSUPPORTED", "UNRESOLVED"}
    if (type(braided) is not bool or type(witnesses) is not dict or set(witnesses) - {"gram", "twists"}
            or type(checks) is not dict or set(checks) - allowed):
        raise ValueError("invalid category property predicates")
    for name, row in checks.items():
        if type(row) is not dict or row.get("outcome") not in outcomes:
            raise ValueError("invalid property predicate outcome")
        if name in {"transparency", "central_exchange", "structure_execution"} and row["outcome"] not in {"PROVED", "UNRESOLVED"}:
            raise ValueError("invalid property execution outcome")
        if name == "structure_execution" and row["outcome"] != "UNRESOLVED":
            raise ValueError("execution diagnostics cannot prove properties")
        if name in {"metric", "ribbon", "unitary_ribbon"}:
            required = "gram" if name == "metric" else "twists"
            if required not in witnesses or witnesses[required] is None:
                raise ValueError("property predicate lacks its supplied witness")
        if not braided and name in {"ribbon", "unitary_ribbon", "transparency", "central_exchange"}:
            raise ValueError("NF evidence cannot classify an unsupplied braiding")

    properties = {name: {"value": None, "scope": scope, "reason": "not_checked"}
                  for name, scope in CATEGORY_PROPERTY_SCOPES.items()}

    def put(name, value, reason):
        properties[name].update(value=value, reason=reason)

    def proved(name):
        return checks.get(name, {}).get("outcome") == "PROVED"

    def data(name):
        value = checks[name].get("data")
        if type(value) is not dict:
            raise ValueError("proved property lacks its predicate data")
        return value

    if proved("metric") and (type(witnesses["gram"]) is not dict or not witnesses["gram"]
                              or data("metric").get("compatible_unitarity") is not True):
        raise ValueError("positive metric predicate lacks its witness or check data")
    put("unitarizable", True if proved("metric") else None,
        "positive_metric_witness" if proved("metric") else
        "metric_not_supplied" if "gram" not in witnesses else "supplied_metric_not_proved")
    if not braided:
        for name in CATEGORY_PROPERTY_SCOPES.keys() - {"unitarizable"}:
            put(name, None, "braiding_not_supplied_or_verified")
        return properties

    center = None
    if proved("transparency"):
        center = data("transparency").get("transparent_simple_objects")
        if (type(center) is not list or any(type(a) is not str for a in center)
                or len(set(center)) != len(center) or spec["unit"] not in center
                or any(a not in spec["labels"] for a in center)):
            raise ValueError("invalid complete transparency result")
        put("nondegenerate", center == [spec["unit"]], "complete_double_braiding")
        put("symmetric", set(center) == set(spec["labels"]), "complete_double_braiding")
        # scientific-ref: Bruillard_et_al_super_modular@arxiv_1603_09294v3
        # The entire center, not just an object with twist -1, must be sVec.
        if len(center) != 2:
            put("center_is_svec", False, "complete_center_has_other_rank")
        else:
            f = next(a for a in center if a != spec["unit"])
            square = [(c,n) for a,b,c,n in spec["N"] if a == b == f and n]
            if square != [(spec["unit"], 1)]:
                put("center_is_svec", False, "center_generator_is_not_an_involution")
    if proved("central_exchange"):
        row = checks["central_exchange"]
        if (center is None or len(center) != 2 or properties["center_is_svec"]["value"] is False
                or row.get("object") not in center or row.get("object") == spec["unit"]
                or row.get("exchange") not in ({"rat": [-1,1]}, {"rat": [1,1]})):
            raise ValueError("fermion exchange does not match the complete involutive center")
        put("center_is_svec", row["exchange"] == {"rat": [-1,1]}, "complete_center_and_fermion_exchange")

    if proved("ribbon"):
        lineage = data("ribbon")
        if (lineage.get("balanced") is not True or type(lineage.get("ribbon")) is not bool
                or type(witnesses["twists"]) is not dict or set(witnesses["twists"]) != set(spec["labels"])):
            raise ValueError("ribbon predicate lacks its complete selected twists or lineage")
        put("ribbon", lineage["ribbon"], "exact_balancing_and_drinfeld_lineage")
    else:
        put("ribbon", None, "twists_not_supplied" if "twists" not in witnesses else "supplied_twists_not_proved")
    if proved("unitary_ribbon"):
        if (not proved("metric") or properties["ribbon"]["value"] is not True
                or data("unitary_ribbon").get("unitary_ribbon_compatibility") is not True):
            raise ValueError("unitary ribbon predicate lacks its positive metric and ribbon premises")
        put("unitary_ribbon", True, "positive_metric_and_same_positive_ribbon_child")
    elif checks.get("unitary_ribbon", {}).get("outcome") == "DISPROVED":
        rejected = checks["unitary_ribbon"].get("data")
        obstruction = rejected.get("obstruction") if type(rejected) is dict else None
        if obstruction in {"not_a_ribbon_child", "exact_nonreal_ribbon_quantum_dimension", "exact_nonpositive_ribbon_quantum_dimension"}:
            if not proved("ribbon"):
                raise ValueError("ribbon-child obstruction lacks its checked lineage")
            put("unitary_ribbon", False, obstruction)
    for name, terms in (("modular", ("ribbon", "nondegenerate")),
                        ("unitary_modular", ("unitary_ribbon", "nondegenerate")),
                        ("unitary_super_modular", ("unitary_ribbon", "center_is_svec"))):
        values = [properties[p]["value"] for p in terms]
        value = False if any(v is False for v in values) else True if all(v is True for v in values) else None
        put(name, value, "same_subject_conjunction:" + ",".join(terms))
    return properties


def category_property_tags(properties, *, braided):
    """View of proved properties on a complete parent, not a validity gate."""
    tags = ["FC"] + (["BFC"] if braided else [])
    if properties["unitarizable"]["value"] is True:
        tags += ["UFC"] + (["UBFC"] if braided else [])
    for name, tag in (("symmetric", "symmetric"), ("ribbon", "ribbon"),
                      ("modular", "MTC"), ("unitary_modular", "UMTC"),
                      ("unitary_super_modular", "unitary_super_modular")):
        if properties[name]["value"] is True:
            tags.append(tag)
    return tags


# Recorded result tags are explicit; never extend them from observed strings.
CURRENT_BRAIDED_TERMINAL_VERDICTS = frozenset({
    "MTC_pseudounitary",
    "premodular",
    "symmetric",
    "nondegenerate_braided_nonunitary",
    "degenerate_braided_nonunitary",
    "symmetric_nonunitary",
})


CURRENT_BRAIDED_REQUIRED_PROFILE_FIELDS = frozenset({
    "rank",
    "pseudo_unitary",
    "unitarizability",
    "spherical_structure",
    "spherical_structure_origin",
    "ribbon_structure",
    "ribbon_structure_origin",
    "muger_center_kind",
    "muger_center_simple_labels",
    "global_dimension",
    "fp_global_dimension",
})


def _canonical_fraction(value, field):
    """Parse the canonical JSON rational syntax used by exact phase fields."""
    if not isinstance(value, str):
        raise jsonschema.ValidationError("%s must be a rational string" % field)
    try:
        q = Fraction(value)
    except (ValueError, ZeroDivisionError):
        raise jsonschema.ValidationError("%s is not a rational string" % field)
    canonical = str(q.numerator) if q.denominator == 1 else \
        "%d/%d" % (q.numerator, q.denominator)
    if value != canonical:
        raise jsonschema.ValidationError(
            "%s must use canonical reduced rational syntax (got %r, expected %r)"
            % (field, value, canonical))
    return q


@functools.lru_cache(maxsize=None)
def schema(filename):
    with open(os.path.join(_HERE, "schemas", filename)) as fh:
        return json.load(fh)


@functools.lru_cache(maxsize=None)
def _schema_validator(filename):
    """Check the already process-local schema once, never cache input validity."""
    document = schema(filename)
    validator = jsonschema.validators.validator_for(document)
    validator.check_schema(document)
    return validator(document)


def _validate_schema(doc, filename):
    # Preserve jsonschema.validate's draft and best-error selection while
    # avoiding its repeated schema-definition check for every input document.
    error = jsonschema.exceptions.best_match(
        _schema_validator(filename).iter_errors(doc))
    if error is not None:
        raise error


def validate_spec(doc):
    """Validate a spec@v1 document; raise jsonschema.ValidationError on violation.  Returns the doc."""
    _validate_schema(doc, "spec.schema.json")
    return _validate_spec_common(doc, f_segments=6, r_segments=3)


def validate_fusion_realization(doc):
    """Validate the shape of an exact constructive categorification witness."""
    _validate_schema(doc, "fusion_category_realization.schema.json")
    return doc


def _multiplicity_index_bounds(doc, schema_name):
    """The multiplicity-coordinate bounds the JSON schema cannot express:
    multiplicity-index bounds against N, under THE index convention (D3.1,
    docs/design/multiplicity.md): F key a|b|c|d|e|f|alpha|beta|gamma|delta addresses
    [F^{abc}_d]_{(e,alpha,beta),(f,gamma,delta)} with alpha<=N^{ab}_e, beta<=N^{ec}_d,
    gamma<=N^{bc}_f, delta<=N^{af}_d.  The accepted R basis-expansion
    convention is c_ab(B_ab)=R^{ab}_c B_ba, so R key
    a|b|c|alpha|beta has source-row alpha<=N^{ab}_c and target-column
    beta<=N^{ba}_c."""
    labels = set(doc["labels"])
    N = {}
    for a, b, c, n in doc["N"]:
        N[(a, b, c)] = n
    def die(key, msg):
        raise jsonschema.ValidationError(
            "%s %r: %s" % (schema_name, key, msg))
    def idx(key, s):
        if re.fullmatch(r"[1-9][0-9]*", s) is None:
            die(key, "multiplicity index %r is not a canonical positive decimal integer" % s)
        return int(s)
    def bound(key, v, trip, what):
        n = N.get(trip, 0)
        v <= n or die(key, "%s index %d exceeds N%s = %d" % (what, v, trip, n))
    for key in doc["F"]:
        p = key.split("|")
        a, b, c, d, e, f = p[:6]
        for x in (a, b, c, d, e, f):
            x in labels or die(key, "unknown label %r" % x)
        al, be, ga, de = (idx(key, s) for s in p[6:])
        bound(key, al, (a, b, e), "alpha")
        bound(key, be, (e, c, d), "beta")
        bound(key, ga, (b, c, f), "gamma")
        bound(key, de, (a, f, d), "delta")
    for key in doc["R"]:
        p = key.split("|")
        a, b, c = p[:3]
        for x in (a, b, c):
            x in labels or die(key, "unknown label %r" % x)
        alpha, beta = (idx(key, s) for s in p[3:])
        bound(key, alpha, (a, b, c), "source-row alpha")
        bound(key, beta, (b, a, c), "target-column beta")
    return doc


def fusion_coefficients(labels, rows, *, exact=True):
    """Read aggregated nonnegative N as a positive sparse mathematical view.

    Check every supplied row before omitting zeros, including duplicate zero
    coordinates. Never rewrite the presentation or its evidence subject. This
    checks N syntax only, not based-ring/category axioms. ``exact=False`` is
    solely for the existing spec@v1 reader's integral JSON-number convention.
    """
    if type(rows) is not list:
        raise ValueError("fusion coefficients must be a list")
    label_set = set(labels)
    coefficients, seen = {}, set()
    for row in rows:
        if (type(row) is not list or len(row) != 4 or
                any(type(a) is not str or a not in label_set for a in row[:3])):
            raise ValueError("fusion coefficient has malformed or unknown labels")
        a, b, c, n = row
        if (type(n) is not int and
                (exact or type(n) is not float or not n.is_integer())):
            raise ValueError("fusion coefficients must be exact nonnegative integers")
        key = (a, b, c)
        if key in seen:
            raise ValueError("duplicate fusion coefficient N%s" % (key,))
        seen.add(key)
        if n < 0:
            raise ValueError("fusion coefficient N%s is negative" % (key,))
        if n:
            coefficients[key] = n
    return coefficients


def _validate_spec_common(doc, f_segments, r_segments, exact_roots=False):
    """Validate cross-field clauses that JSON Schema cannot express."""
    labels = doc["labels"]
    generator = doc.get("coefficient_field")
    if generator is not None:
        try:
            EXACT.LiteralDecoder(generator)
        except EXACT.ProductExactAlgebraicRejected as exc:
            raise jsonschema.ValidationError("invalid exact coefficient field") from exc
    label_set = set(labels)
    if len(label_set) != len(labels):
        raise jsonschema.ValidationError("basis labels must be unique")
    if doc["unit"] not in label_set:
        raise jsonschema.ValidationError("unit must be one of the basis labels")

    try:
        fusion = fusion_coefficients(labels, doc["N"], exact=exact_roots)
    except ValueError as exc:
        raise jsonschema.ValidationError(str(exc)) from exc
    if (doc.get("multiplicity_free", False) or doc.get("indexing") == "scalar@v1") and any(n > 1 for n in fusion.values()):
        raise jsonschema.ValidationError(
            "multiplicity_free=true contradicts a fusion coefficient greater than one")

    def check_table(table, segments, name):
        for key, value in table.items():
            parts = key.split("|")
            if len(parts) != segments:
                raise jsonschema.ValidationError(
                    "%s key %r has %d segments, expected %d"
                    % (name, key, len(parts), segments))
            label_parts = parts[:6] if name == "F" else parts[:3]
            if any(x not in label_set for x in label_parts):
                raise jsonschema.ValidationError(
                    "%s key %r uses an unknown label" % (name, key))
            if exact_roots:
                try:
                    EXACT.validate_literal(value, generator=generator)
                except EXACT.ProductExactAlgebraicRejected as exc:
                    raise jsonschema.ValidationError(
                        "%s key %r has an invalid canonical exact value" % (name, key)) from exc
            elif "rat" in value:
                numerator, denominator = value["rat"]
                if denominator == 0:
                    raise jsonschema.ValidationError(
                        "%s key %r has a zero rational denominator" % (name, key))
            else:
                if value["coeffs"][-1] == 0:
                    raise jsonschema.ValidationError(
                        "%s key %r has a zero polynomial leading coefficient" % (name, key))
                if not math.isfinite(value["re"]) or not math.isfinite(value["im"]):
                    raise jsonschema.ValidationError(
                        "%s key %r has a non-finite root selector" % (name, key))
    check_table(doc["F"], f_segments, "F")
    check_table(doc["R"], r_segments, "R")
    return doc


def validate_spec_v3(doc):
    """Validate the exact-root successor contract.

    `scalar@v1` retains the six-/three-segment multiplicity-free indexing;
    `multiplicity@v2` retains the ten-/five-segment matrix indexing.  Both use
    exact polynomial root indices and reject legacy finite-decimal selectors.
    """
    _validate_schema(doc, "spec_v3.schema.json")
    if doc["indexing"] == "scalar@v1":
        return _validate_spec_common(
            doc, f_segments=6, r_segments=3,
            exact_roots=True)
    _validate_spec_common(
        doc, f_segments=10, r_segments=5,
        exact_roots=True)
    return _multiplicity_index_bounds(doc, SPEC_V3)


class IncompletePresentation(jsonschema.ValidationError):
    """Full coordinate counts failed; examples help repair data, not prove it."""

    def __init__(self, message, coordinate_diagnostics):
        super().__init__(message)
        self.coordinate_diagnostics = coordinate_diagnostics


def _missing_coordinates(doc, products, table):
    """Stream missing nonunit coordinates of an already shape-checked input.

    No expected-key set or multiplicity-sized iterator pools are constructed.
    Acceptance uses complete block counts; this iterator only supplies examples.
    """
    unit = doc["unit"]
    scalar = doc["indexing"] == "scalar@v1"
    for (a, b), outputs in products.items():
        if unit in (a, b):
            continue
        if table == "R":
            for c, nab in outputs.items():
                nba = 1 if scalar else products.get((b, a), {}).get(c, 0)
                for alpha in range(1, nab + 1):
                    for beta in range(1, nba + 1):
                        key = "|".join((a, b, c) + (() if scalar else (str(alpha), str(beta))))
                        if key not in doc[table]:
                            yield key
            continue
        for c in doc["labels"]:
            if c == unit:
                continue
            for e, nab in outputs.items():
                for f, nbc in products.get((b, c), {}).items():
                    for d, nec in products.get((e, c), {}).items():
                        naf = products.get((a, f), {}).get(d, 0)
                        if not naf:
                            continue
                        for alpha in range(1, nab + 1):
                            for beta in range(1, nec + 1):
                                for gamma in range(1, nbc + 1):
                                    for delta in range(1, naf + 1):
                                        indices = () if scalar else tuple(map(str, (alpha, beta, gamma, delta)))
                                        key = "|".join((a, b, c, d, e, f) + indices)
                                        if key not in doc[table]:
                                            yield key


def validate_complete_spec_v3(doc, *, braided):
    """Check complete strict-unit scalar or matrix N/F(/R) accounting.

    Each supplied key must be a distinct admissible coordinate. Equality of
    the nonunit table size with the sum of the full block dimensions proves
    completeness, without constructing another set of every expected entry.
    Unit coordinates may be implicit or explicitly recorded. Their values,
    like associativity, coherence and rigidity, belong to exact verification;
    this structural reader neither verifies nor removes them.
    No associativity or commutativity of the untrusted N is assumed.
    An incomplete table reports full counts and at most eight missing examples
    per table through IncompletePresentation, shared by ordinary method feedback.
    """
    if type(braided) is not bool:
        raise ValueError("complete presentation needs an explicit braided boolean")
    validate_spec_v3(doc)
    if doc.get("unrecognised", []):
        raise jsonschema.ValidationError("complete presentation has unresolved coordinates")
    products = {}
    for a, b, c, n in doc["N"]:
        if n:
            products.setdefault((a, b), {})[c] = n
    unit = doc["unit"]
    scalar = doc["indexing"] == "scalar@v1"
    if not braided and doc["R"]:
        raise jsonschema.ValidationError("complete N/F presentation must not supply R entries")
    nonunit_counts = {"F": 0, "R": 0}
    # Matrix indices were bounded by validate_spec_v3. Scalar coordinates
    # need the same four nonzero fusion supports, with all indices equal to 1.
    for name, arity in (("F", 3), ("R", 2)):
        for key in doc[name]:
            labels = key.split("|")
            nonunit_counts[name] += unit not in labels[:arity]
            if scalar:
                a, b, c = labels[:3]
                supports = ((a, b, c),) if name == "R" else (
                    (a, b, labels[4]), (labels[4], c, labels[3]),
                    (b, c, labels[5]), (a, labels[5], labels[3]))
                if any(not products.get((x, y), {}).get(z, 0) for x, y, z in supports):
                    raise jsonschema.ValidationError("complete presentation has an out-of-universe %s entry %r" % (name, key))
    nonunit = [label for label in doc["labels"] if label != unit]
    successors = {}
    for a, b in products:
        if a != unit and b != unit:
            successors.setdefault(a, []).append(b)
    expected_f = 0
    for a in nonunit:
        # An empty a*b or b*c has no F coordinate. Join nonzero supports
        # even for invalid, nonassociative N; do not scan labels^3 blindly.
        for b in successors.get(a, ()):
            for c in successors.get(b, ()):
                rows, columns = {}, {}
                for e, nab in products.get((a, b), {}).items():
                    for d, nec in products.get((e, c), {}).items():
                        rows[d] = rows.get(d, 0) + nab * nec
                for f, nbc in products.get((b, c), {}).items():
                    for d, naf in products.get((a, f), {}).items():
                        columns[d] = columns.get(d, 0) + nbc * naf
                expected_f += sum(size * columns.get(d, 0) for d, size in rows.items())
    expected_r = (sum(nab * (1 if scalar else products.get((b, a), {}).get(c, 0))
                      for (a, b), outputs in products.items() if unit not in (a, b)
                      for c, nab in outputs.items()) if braided else 0)
    if nonunit_counts["F"] != expected_f or nonunit_counts["R"] != expected_r:
        diagnostics = {name: {
            "missing_count": expected - nonunit_counts[name],
            "missing_examples": list(islice(_missing_coordinates(doc, products, name), 8)),
        } for name, expected in (("F", expected_f), ("R", expected_r))
            if expected != nonunit_counts[name]}
        raise IncompletePresentation(
            "presentation does not materialize its complete %s universe (F %d/%d, R %d/%d)"
            % ("N/F/R" if braided else "N/F", nonunit_counts["F"], expected_f, nonunit_counts["R"], expected_r),
            diagnostics)
    return doc


WITNESS_NAMES = ("splitting_basis", "coefficient_coordinates", "near_group_source")


def split_input(document):
    """Select a presentation and supplied witnesses; null means not supplied.

    This only reads the input shape. It neither checks coordinates/coherence nor
    drops malformed non-null witnesses, and leaves the original value untouched.
    """
    if not isinstance(document, dict):
        raise ValueError("complete input must be a JSON object")
    spec = document.get("spec", document)
    auxiliary = ({name: value for name, value in document.items() if name != "spec"}
                 if "spec" in document else {})
    if not isinstance(spec, dict):
        raise ValueError("complete presentation must be a JSON object")
    if set(auxiliary) - set(WITNESS_NAMES):
        raise ValueError("complete input contains non-mathematical fields")
    auxiliary = {name: value for name, value in auxiliary.items() if value is not None}
    if any(not isinstance(value, dict) for value in auxiliary.values()):
        raise ValueError("auxiliary inputs must be JSON objects or null")
    return spec, auxiliary


def complete_input(document, *, braided):
    """Check complete coordinates and witness applicability, not coherence.

    Returned values keep exact coefficients, explicit zeros and conventions;
    no candidate/method protocol or missing-data construction is required.
    """
    spec, auxiliary = split_input(document)
    validate_complete_spec_v3(spec, braided=braided)
    if auxiliary and spec["indexing"] != "multiplicity@v2":
        raise ValueError("auxiliary inputs require a matrix presentation and JSON objects")
    if "near_group_source" in auxiliary and "splitting_basis" in auxiliary:
        raise ValueError("select one complete coherence witness")
    return spec, auxiliary


def symbol_coordinates(document, table):
    """Materialize the checked same-basis symbol view when a mapping is needed."""
    return dict(iter_symbol_coordinates(document, table))


def iter_symbol_coordinates(document, table):
    """Same-basis F or R with checked strict-unit entries left implicit.

    The caller has validated completeness and exact literals once. Check supplied
    strict-unit values before omitting them; canonical literals preserve embeddings.
    No nonunit coordinate is filled or changed. This is neither a gauge quotient
    nor a proof of coherence, and never replaces original evidence bytes.
    """
    if table not in ("F", "R"):
        raise ValueError("category symbols must be F or R")
    unit = document["unit"]
    scalar = document["indexing"] == "scalar@v1"
    fusion = None
    for key, value in document[table].items():
        parts = key.split("|")
        if unit not in parts[:3 if table == "F" else 2]:
            yield key, value
            continue
        # Check precisely the coordinates being omitted, including on original
        # proof reads that must not invoke a current whole-input validator.
        arity, width = (6, 4) if table == "F" else (3, 2)
        if (len(parts) != arity + (0 if scalar else width) or
                any(a not in document["labels"] for a in parts[:arity])):
            raise jsonschema.ValidationError("malformed strict-unit coordinate: " + key)
        indices = (1,) * width if scalar else tuple(map(int, parts[arity:]))
        if not scalar and any(str(i) != raw or i < 1 for i, raw in zip(indices, parts[arity:])):
            raise jsonschema.ValidationError("invalid strict-unit index: " + key)
        a, b, c = parts[:3]
        channels = ((a, b, c), (b, a, c)) if table == "R" else (
            (a, b, parts[4]), (parts[4], c, parts[3]),
            (b, c, parts[5]), (a, parts[5], parts[3]))
        if fusion is None:
            fusion = fusion_coefficients(document["labels"], document["N"])
        if any(i > fusion.get(channel, 0) for i, channel in zip(indices, channels)):
            raise jsonschema.ValidationError("out-of-universe strict-unit coordinate: " + key)
        if table == "F":
            a, b, c, d, e, f = parts[:6]
            alpha, beta, gamma, delta = indices
            expected = int((e == b and f == d and beta == gamma) if a == unit else
                           (e == a and f == c and beta == delta) if b == unit else
                           (e == d and f == b and alpha == delta))
        else:
            alpha, beta = indices
            expected = int(alpha == beta)
        # Exact literal syntax is canonical: the integers 0 and 1 have only
        # these rational encodings. An indexed irreducible degree >= 2 root
        # cannot equal either integer. No numeric approximation is involved.
        coordinate_identity = value.get("coordinates")
        if coordinate_identity is not None:
            # Degree-bounded power coordinates in a checked irreducible field
            # equal an integer iff their constant is that integer and the
            # other coefficients vanish. No root isolation is needed.
            agrees = (coordinate_identity[0] == [expected, 1] and
                      all(q == [0, 1] for q in coordinate_identity[1:]))
        else:
            agrees = value == {"rat": [expected, 1]}
        if not agrees:
            raise jsonschema.ValidationError("supplied strict-unit %s coordinate contradicts its identity: %s" % (table, key))


def same_fusion_coordinates(left, right):
    """Bind the same labelled N/F, allowing exact coefficient representations.

    Equal field presentations compare rational power coordinates directly.
    Only different encodings need exact value comparison; no gauge, object
    permutation or approximate equality is inferred. A failed exact comparison
    is an operational nonresult, not a contradictory parent proof.
    """
    if any(left[k] != right[k] for k in ("labels", "unit", "indexing")) or (
            fusion_coefficients(left["labels"], left["N"]) != fusion_coefficients(right["labels"], right["N"])):
        return False
    return same_symbol_coordinates(left, right, "F")


def same_symbol_coordinates(left, right, table):
    """Compare a same-basis symbol table including its coefficient embedding."""
    a, b = symbol_coordinates(left, table), symbol_coordinates(right, table)
    if a.keys() != b.keys():
        return False
    generators = left.get("coefficient_field"), right.get("coefficient_field")
    readers = EXACT.LiteralDecoder(generators[0]), EXACT.LiteralDecoder(generators[1])
    comparisons = {}

    def powers(value):
        terms = value.get("coordinates", [value["rat"]] if "rat" in value else None)
        if terms is None:
            return None
        terms = list(map(tuple, terms))
        while len(terms) > 1 and terms[-1] == (0, 1):
            terms.pop()
        return tuple(terms)

    for key, x in a.items():
        y = b[key]
        contextual = "coordinates" in x or "coordinates" in y
        if x == y and (not contextual or generators[0] == generators[1]):
            continue
        if generators[0] == generators[1] and powers(x) is not None and powers(y) is not None:
            if powers(x) != powers(y):
                return False
            continue
        token = json.dumps([x, y], sort_keys=True, separators=(",", ":"))
        if token not in comparisons:
            comparisons[token] = EXACT.zero_status(readers[0](x) - readers[1](y))
        if comparisons[token] == "unknown":
            raise EXACT.ProductExactAlgebraicOperationalUnavailable("exact parent F comparison did not complete")
        if comparisons[token] != "zero":
            return False
    return True


def validate_spec_document(doc):
    """Validate any supported specification without changing its semantics."""
    version = doc.get("schema") if isinstance(doc, dict) else None
    if version == SPEC_V1:
        return validate_spec(doc)
    if version == SPEC_V3:
        return validate_spec_v3(doc)
    raise jsonschema.ValidationError(
        "unsupported exact specification schema %r" % version)


def validate_scalar_spec(doc):
    """Validate an input accepted by the scalar Julia checker.

    Legacy ``spec@v1`` remains readable. New production data must use
    ``spec@v3`` with the explicit ``scalar@v1`` indexing declaration.
    Matrix-valued data belongs to the multiplicity checker and is not
    silently projected onto this lane.
    """
    version = doc.get("schema") if isinstance(doc, dict) else None
    if version == SPEC_V1:
        return validate_spec(doc)
    if version == SPEC_V3:
        validate_spec_v3(doc)
        if doc["indexing"] != "scalar@v1":
            raise jsonschema.ValidationError(
                "scalar checker requires spec@v3 indexing=scalar@v1")
        return doc
    raise jsonschema.ValidationError(
        "scalar checker supports legacy spec@v1 and scalar spec@v3")


def _unique_json_object(pairs):
    """Reject repeated members before Python materializes a spec object."""
    document = {}
    for key, value in pairs:
        if key in document:
            raise jsonschema.ValidationError(
                "duplicate JSON key %r in exact specification" % key)
        document[key] = value
    return document


def _reject_json_constant(value):
    raise jsonschema.ValidationError(
        "non-standard JSON numeric constant %r in exact specification" %
        value)


def loads_spec_document(text):
    """Parse and validate one supported spec without duplicate-key collapse."""
    try:
        document = json.loads(
            text,
            object_pairs_hook=_unique_json_object,
            parse_constant=_reject_json_constant)
    except jsonschema.ValidationError:
        raise
    except (TypeError, ValueError, json.JSONDecodeError) as error:
        raise jsonschema.ValidationError(
            "invalid exact specification JSON: %s" % error)
    return validate_spec_document(document)


def load_spec_document(path):
    """Read UTF-8 spec bytes through the duplicate-rejecting parser."""
    try:
        with open(path, encoding="utf-8") as handle:
            return loads_spec_document(handle.read())
    except UnicodeError as error:
        raise jsonschema.ValidationError(
            "exact specification is not valid UTF-8: %s" % error)


def load_scalar_spec(path):
    """Read one scalar-checker input through the strict byte boundary."""
    return validate_scalar_spec(load_spec_document(path))


def validate_verdicts(doc):
    """Validate a verdicts@v1 document; raise jsonschema.ValidationError on violation.  Returns the doc."""
    _validate_schema(doc, "verdicts.schema.json")
    for artifact, row in doc["results"].items():
        verdict = row["verdict"]
        pseudo = row.get("pseudo_unitary")
        unitarizability = row.get("unitarizability")
        spherical = row.get("spherical_structure")
        ribbon = row.get("ribbon_structure")
        center = row.get("muger_center_kind")
        transparent = row.get("muger_center_simple_labels")

        if not math.isfinite(row["time"]) or row["time"] < 0:
            raise jsonschema.ValidationError(
                "verdict %r has a non-finite or negative runtime" % artifact)
        for field in ("twist_h", "gauss"):
            if field in row and any(not math.isfinite(x) for x in row[field]):
                raise jsonschema.ValidationError(
                    "verdict %r has non-finite %s data" % (artifact, field))

        exact_twists = None
        if "twist_h_exact" in row:
            exact_twists = [
                _canonical_fraction(x, "%s.twist_h_exact" % artifact)
                for x in row["twist_h_exact"]]
            if any(not 0 <= x < 1 for x in exact_twists):
                raise jsonschema.ValidationError(
                    "exact twist phases must lie in [0,1)")
            if exact_twists != sorted(exact_twists):
                raise jsonschema.ValidationError(
                    "twist_h_exact must be a sorted multiset")
            if row.get("rank") is not None and len(exact_twists) != row["rank"]:
                raise jsonschema.ValidationError(
                    "twist_h_exact length must equal rank")
            if "twist_h" in row and (
                    len(row["twist_h"]) != len(exact_twists) or
                    any(abs(float(q) - x) > 1e-12
                        for q, x in zip(exact_twists, row["twist_h"]))):
                raise jsonschema.ValidationError(
                    "numeric twist_h display disagrees with twist_h_exact")
        if "twist_h_by_label_exact" in row:
            by_label = [
                _canonical_fraction(x, "%s.twist_h_by_label_exact" % artifact)
                for x in row["twist_h_by_label_exact"].values()]
            if any(not 0 <= x < 1 for x in by_label):
                raise jsonschema.ValidationError(
                    "label-indexed exact twist phases must lie in [0,1)")
            if row.get("rank") is not None and \
                    len(row["twist_h_by_label_exact"]) != row["rank"]:
                raise jsonschema.ValidationError(
                    "twist_h_by_label_exact size must equal rank")
            if exact_twists is not None and sorted(by_label) != exact_twists:
                raise jsonschema.ValidationError(
                    "label-indexed twists disagree with twist_h_exact")
        gauss_phase = None
        if "gauss_phase_exact" in row:
            gauss_phase = _canonical_fraction(
                row["gauss_phase_exact"], "%s.gauss_phase_exact" % artifact)
            if not 0 <= gauss_phase < 1:
                raise jsonschema.ValidationError(
                    "gauss_phase_exact must lie in [0,1)")
        if "central_charge_mod_8_exact" in row:
            central_charge = _canonical_fraction(
                row["central_charge_mod_8_exact"],
                "%s.central_charge_mod_8_exact" % artifact)
            if not 0 <= central_charge < 8:
                raise jsonschema.ValidationError(
                    "central_charge_mod_8_exact must lie in [0,8)")
            if gauss_phase is None or central_charge != 8 * gauss_phase:
                raise jsonschema.ValidationError(
                    "exact central charge must equal 8*gauss_phase_exact")

        # Orthogonal profile axes must agree. In particular, pseudo-unitarity
        # is necessary for unitarizability, but is not sufficient for it.
        if unitarizability == "PROVED" and pseudo is not True:
            raise jsonschema.ValidationError(
                "unitarizability=PROVED requires pseudo_unitary=true")
        if unitarizability == "DISPROVED_BY_NON_PSEUDOUNITARITY" and pseudo is not False:
            raise jsonschema.ValidationError(
                "non-pseudo-unitarity obstruction requires pseudo_unitary=false")
        if pseudo is False and unitarizability in ("PROVED", "UNRESOLVED"):
            raise jsonschema.ValidationError(
                "pseudo_unitary=false is inconsistent with %s" % unitarizability)
        if transparent is not None:
            if len(transparent) != len(set(transparent)):
                raise jsonschema.ValidationError(
                    "Muger-center simple-label list contains duplicates")
            if center == "trivial" and len(transparent) != 1:
                raise jsonschema.ValidationError(
                    "trivial Muger center must contain exactly the tensor unit")
            if center == "symmetric" and row.get("rank") is not None and \
                    len(transparent) != row["rank"]:
                raise jsonschema.ValidationError(
                    "symmetric category must list every simple in the Muger center")
            if center == "nontrivial" and row.get("rank") is not None and not \
                    (1 < len(transparent) < row["rank"]):
                raise jsonschema.ValidationError(
                    "nontrivial proper Muger center has an inconsistent simple count")

        if verdict == "MTC_pseudounitary":
            if pseudo is not True or unitarizability not in ("UNRESOLVED", "PROVED"):
                raise jsonschema.ValidationError(
                    "MTC_pseudounitary requires explicit pseudo-unitarity and a "
                    "separate unitarizability status")
            if not all(field in row for field in (
                    "twist_h_exact", "twist_h_by_label_exact",
                    "gauss_phase_exact", "central_charge_mod_8_exact")):
                raise jsonschema.ValidationError(
                    "MTC_pseudounitary requires exact label-indexed twists, "
                    "twist fingerprint, Gauss phase, and central charge")
            if spherical not in (None, "PROVED") or ribbon not in (None, "PROVED") or \
                    center not in (None, "trivial"):
                raise jsonschema.ValidationError(
                    "MTC_pseudounitary contradicts its canonical spherical/ribbon "
                    "or trivial-center evidence")
        if verdict in ("premodular", "symmetric"):
            expected_center = {
                "premodular": "nontrivial",
                "symmetric": "symmetric",
            }[verdict]
            if (pseudo is not True or
                    unitarizability not in ("UNRESOLVED", "PROVED") or
                    spherical != "PROVED" or ribbon != "PROVED" or
                    center != expected_center):
                raise jsonschema.ValidationError(
                    "%s requires the canonical pseudo-unitary spherical/ribbon "
                    "branch and Muger center=%s"
                    % (verdict, expected_center))
            if not all(field in row for field in (
                    "twist_h_exact", "twist_h_by_label_exact")):
                raise jsonschema.ValidationError(
                    "%s requires exact canonical twist data" % verdict)
        if verdict == "UMTC":
            current_axes = any(value is not None for value in (
                pseudo, unitarizability, spherical, ribbon, center))
            if current_axes and not (
                    pseudo is True and unitarizability == "PROVED" and
                    spherical in (None, "PROVED") and ribbon in (None, "PROVED") and
                    center in (None, "trivial")):
                raise jsonschema.ValidationError(
                    "a current UMTC claim requires pseudo_unitary=true and a proved "
                    "compatible unitary structure; field-less UMTC remains readable "
                    "only as a historical tag")
            if current_axes and not all(field in row for field in (
                    "twist_h_exact", "twist_h_by_label_exact",
                    "gauss_phase_exact", "central_charge_mod_8_exact")):
                raise jsonschema.ValidationError(
                    "a current UMTC claim requires exact modular phase data")
        if verdict == "MTC_nonunitary":
            current_axes = any(value is not None for value in (
                pseudo, unitarizability, spherical, ribbon, center))
            if current_axes and not (
                    pseudo is False and
                    unitarizability == "DISPROVED_BY_NON_PSEUDOUNITARITY" and
                    spherical == "PROVED" and ribbon == "PROVED" and
                    center == "trivial"):
                raise jsonschema.ValidationError(
                    "a current non-unitary MTC claim requires supplied proved "
                    "spherical/ribbon structure and a trivial Muger center")
            if current_axes and not all(field in row for field in (
                    "twist_h_exact", "twist_h_by_label_exact",
                    "gauss_phase_exact", "central_charge_mod_8_exact")):
                raise jsonschema.ValidationError(
                    "a current non-unitary MTC claim requires exact modular phase data")
        if verdict in ("nondegenerate_braided_nonunitary",
                       "degenerate_braided_nonunitary",
                       "symmetric_nonunitary"):
            if (pseudo is not False or
                    unitarizability != "DISPROVED_BY_NON_PSEUDOUNITARITY"):
                raise jsonschema.ValidationError(
                    "%s requires the explicit non-pseudo-unitarity obstruction" % verdict)
            expected_center = {
                "nondegenerate_braided_nonunitary": "trivial",
                "degenerate_braided_nonunitary": "nontrivial",
                "symmetric_nonunitary": "symmetric",
            }[verdict]
            if center != expected_center or ribbon != "NOT_SUPPLIED":
                raise jsonschema.ValidationError(
                    "%s requires Muger center=%s and ribbon_structure=NOT_SUPPLIED"
                    % (verdict, expected_center))
            if any(field in row for field in (
                    "twist_h", "twist_h_exact", "twist_h_by_label_exact",
                    "gauss", "gauss_phase_exact", "central_charge_mod_8_exact")):
                raise jsonschema.ValidationError(
                    "%s may not carry derived ribbon/modular data without a "
                    "ribbon-structure witness" % verdict)
    return doc


def _validate_pivot_partition(strata, label):
    """Validate an exhaustive M1/explicit gauge-pivot partition."""
    if strata["pivots"] != strata["m1_pivots"] + strata["strata_pivots"]:
        raise jsonschema.ValidationError("%s pivot partition is not exhaustive" % label)
    if strata["m1_pivots"] != len(strata["m1"]):
        raise jsonschema.ValidationError("%s M1 pivot count does not match its manifest" % label)
    if strata["strata_pivots"] != len(strata["strata"]):
        raise jsonschema.ValidationError("%s stratum count does not match its manifest" % label)
    m1 = strata["m1"]
    explicit = [r["pivot"] for r in strata["strata"]]
    if len(m1) != len(set(m1)) or len(explicit) != len(set(explicit)):
        raise jsonschema.ValidationError("%s pivot manifests contain duplicates" % label)
    if set(m1) & set(explicit):
        raise jsonschema.ValidationError("%s M1 and explicit strata overlap" % label)
    return explicit


def nocat_proof_witnesses(proof):
    """Check accounting in a schema-checked proof envelope; return all references.

    These are producer claims, not independent mathematical replay authority.
    Current empty-domain proposals keep every original certificate reference.
    """
    strata = proof["strata"]
    _validate_pivot_partition(strata, "NOCAT proof")
    witnesses = [proof["slice"]["witness"]] + [r["witness"] for r in strata["strata"]]
    if len(witnesses) != len({row["file"] for row in witnesses}):
        raise jsonschema.ValidationError("NOCAT proof witness paths are not unique")
    replays = [proof["slice"]["replay"]] + [r["replay"] for r in strata["strata"]]
    for replay in replays:
        checks = replay["checks"]
        for key, value in checks.items():
            if value is not False:
                continue
            # A v3 global-localization identity does not claim that the
            # exponential zero/nonzero branch partition was materialized.
            # The referenced identity still requires independent replay.
            if (key == "branch_partition_exhaustive" and
                    checks.get("binding_global_membership_scope") is True and
                    checks.get("global_localized_ideal_closed") is True):
                continue
            raise jsonschema.ValidationError("NOCAT proof replay contains a failed check")
    return witnesses


def load_verdicts(path):
    """Read + validate a verdicts@v1 file, returning its `results` map (the per-cat records)."""
    doc = validate_verdicts(json.load(open(path)))
    return doc["results"]
