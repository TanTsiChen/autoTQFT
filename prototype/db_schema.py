"""The Python<->Julia data contracts (ADR 0012 D3), validated against ONE canonical schema file.

Versioned structures cross the single narrow boundary between the Python
glue/recognition layer and the Julia/Oscar exact core:

  spec@v1/v2   legacy finite-decimal root-selector inputs
  spec@v3      exact-root scalar or multiplicity inputs
  verdicts@v1  Julia verify/classify -> Python            (schemas/verdicts.schema.json)

Per ADR 0012, each contract is AUTHORITATIVELY validated on the Python side (which has `jsonschema`):
the spec is validated by its PRODUCER (`export_spec`) before it is written; the verdicts are validated
by their CONSUMER (`db_roundtrip_julia` / `db_verify_julia`) as they are read.  The Julia side does a
defensive version + shape check against the same schema file (see `jl/verify_batch.jl`).  The schema
files are the single source of truth for both stacks.

Exact constructive realization evidence has a separate Python-side schema.  It
does not cross the Julia boundary and is recomputed by its family-specific
exact verifier before it can affect KB validity.
"""
import functools
import json
import math
import os
import re
from fractions import Fraction

import jsonschema

_HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_V1 = "spec@v1"
SPEC_V2 = "spec@v2"
SPEC_V3 = "spec@v3"
VERDICTS_V1 = "verdicts@v1"
RING_RESULT_V1 = "ring_result@v1"
RING_RESULT_V2 = "ring_result@v2"
FUSION_CATEGORY_REALIZATION_V1 = "fusion-category-realization@v1"
FULL_IDEAL_ATLAS_R4_ROUTE = "full_ideal_atlas_preferred_chart"
FULL_IDEAL_ATLAS_R4_METHOD = (
    "replayed determinant-nondegenerate preferred full-ideal chart count")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
# This ID/set pair is immutable.  A changed set is a successor contract, never
# an in-place edit or an observed-tag union.
BRAIDED_TERMINAL_ROUTING_CONTRACT_ID = (
    "ring-result-v2-braided-terminal-routing@v1")
CURRENT_BRAIDED_TERMINAL_VERDICTS = frozenset({
    "MTC_pseudounitary",
    "premodular",
    "symmetric",
    "nondegenerate_braided_nonunitary",
    "degenerate_braided_nonunitary",
    "symmetric_nonunitary",
})


def braided_terminal_routing_contract():
    """Return the versioned fail-closed routing vocabulary.

    This is a language-boundary contract, not a category-validity result.
    Changing its ID or terminal set requires an explicit cross-language
    contract update; consumers must never grow the set by unioning observed
    or future strings into it.
    """
    return {
        "schema": "braided-terminal-routing-contract-export@v1",
        "contract_id": BRAIDED_TERMINAL_ROUTING_CONTRACT_ID,
        "current_braided_terminal_verdicts": sorted(
            CURRENT_BRAIDED_TERMINAL_VERDICTS),
    }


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


def validate_spec(doc):
    """Validate a spec@v1 document; raise jsonschema.ValidationError on violation.  Returns the doc."""
    jsonschema.validate(doc, schema("spec.schema.json"))
    return _validate_spec_common(doc, f_segments=6, r_segments=3)


def validate_fusion_realization(doc):
    """Validate the shape of an exact constructive categorification witness."""
    jsonschema.validate(
        doc, schema("fusion_category_realization.schema.json"))
    return doc


def _multiplicity_index_bounds(doc, schema_name):
    """The AUTHORITATIVE half of the spec@v2 contract the JSON schema cannot express:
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


@functools.lru_cache(maxsize=None)
def _is_irreducible_integer_polynomial(coeffs):
    from sympy import Poly, symbols
    x = symbols("x")
    return bool(Poly(list(reversed(coeffs)), x, domain="ZZ").is_irreducible)


def _validate_spec_common(doc, f_segments, r_segments, exact_roots=False):
    """Validate cross-field clauses that JSON Schema cannot express."""
    labels = doc["labels"]
    label_set = set(labels)
    if len(label_set) != len(labels):
        raise jsonschema.ValidationError("basis labels must be unique")
    if doc["unit"] not in label_set:
        raise jsonschema.ValidationError("unit must be one of the basis labels")

    seen = set()
    for row in doc["N"]:
        a, b, c, n = row
        key = (a, b, c)
        if key in seen:
            raise jsonschema.ValidationError(
                "duplicate fusion coefficient N%s; coefficients must be aggregated" % (key,))
        seen.add(key)
        if any(x not in label_set for x in key):
            raise jsonschema.ValidationError("fusion coefficient N%s uses an unknown label" % (key,))
        if n < 0:
            raise jsonschema.ValidationError("fusion coefficient N%s is negative" % (key,))
    if doc["multiplicity_free"] and any(row[3] > 1 for row in doc["N"]):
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
            if "rat" in value:
                numerator, denominator = value["rat"]
                if denominator == 0:
                    raise jsonschema.ValidationError(
                        "%s key %r has a zero rational denominator" % (name, key))
                if exact_roots and (
                        denominator < 0 or
                        math.gcd(abs(numerator), denominator) != 1):
                    raise jsonschema.ValidationError(
                        "%s key %r has a noncanonical exact rational"
                        % (name, key))
            else:
                if value["coeffs"][-1] == 0:
                    raise jsonschema.ValidationError(
                        "%s key %r has a zero polynomial leading coefficient" % (name, key))
                if exact_roots:
                    coeffs = tuple(value["coeffs"])
                    if coeffs[-1] < 0 or functools.reduce(
                            math.gcd, (abs(c) for c in coeffs), 0) != 1:
                        raise jsonschema.ValidationError(
                            "%s key %r has a noncanonical indexed polynomial"
                            % (name, key))
                    if not _is_irreducible_integer_polynomial(coeffs):
                        raise jsonschema.ValidationError(
                            "%s key %r has a reducible indexed polynomial"
                            % (name, key))
                    if value["root_index"] > len(coeffs) - 1:
                        raise jsonschema.ValidationError(
                            "%s key %r has an out-of-range exact root index"
                            % (name, key))
                elif not math.isfinite(value["re"]) or not math.isfinite(value["im"]):
                    raise jsonschema.ValidationError(
                        "%s key %r has a non-finite root selector" % (name, key))
    check_table(doc["F"], f_segments, "F")
    check_table(doc["R"], r_segments, "R")
    return doc


def validate_spec_v2(doc):
    """Validate a spec@v2 document (schema shape + the code-authoritative multiplicity
    index bounds); raise jsonschema.ValidationError on violation.  Returns the doc."""
    jsonschema.validate(doc, schema("spec_v2.schema.json"))
    _validate_spec_common(doc, f_segments=10, r_segments=5)
    return _multiplicity_index_bounds(doc, SPEC_V2)


def validate_spec_v3(doc):
    """Validate the exact-root successor contract.

    `scalar@v1` retains the six-/three-segment multiplicity-free indexing;
    `multiplicity@v2` retains the ten-/five-segment matrix indexing.  Both use
    exact polynomial root indices and reject legacy finite-decimal selectors.
    """
    jsonschema.validate(doc, schema("spec_v3.schema.json"))
    if doc["indexing"] == "scalar@v1":
        return _validate_spec_common(
            doc, f_segments=6, r_segments=3,
            exact_roots=True)
    _validate_spec_common(
        doc, f_segments=10, r_segments=5,
        exact_roots=True)
    return _multiplicity_index_bounds(doc, SPEC_V3)


def validate_spec_document(doc):
    """Validate any supported specification without changing its semantics."""
    version = doc.get("schema") if isinstance(doc, dict) else None
    if version == SPEC_V1:
        return validate_spec(doc)
    if version == SPEC_V2:
        return validate_spec_v2(doc)
    if version == SPEC_V3:
        return validate_spec_v3(doc)
    raise jsonschema.ValidationError(
        "unsupported exact specification schema %r" % version)


def validate_scalar_spec(doc):
    """Validate an input accepted by the scalar Julia checker.

    Legacy ``spec@v1`` remains readable. New production data must use
    ``spec@v3`` with the explicit ``scalar@v1`` indexing declaration.
    Matrix-valued v2/v3 data belongs to the multiplicity checker and is not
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


def spec_to_v2(doc):
    """Embed: a spec@v1 document becomes the all-indices-1 slice of spec@v2 (no artifact
    migration -- v1 stays valid v1; this reader lifts on demand).  v2 passes through."""
    if doc.get("schema") == SPEC_V2:
        return validate_spec_v2(doc)
    validate_spec(doc)
    out = dict(doc)
    out["schema"] = SPEC_V2
    out["F"] = {k + "|1|1|1|1": v for k, v in doc["F"].items()}
    out["R"] = {k + "|1|1": v for k, v in doc["R"].items()}
    return validate_spec_v2(out)


def validate_verdicts(doc):
    """Validate a verdicts@v1 document; raise jsonschema.ValidationError on violation.  Returns the doc."""
    jsonschema.validate(doc, schema("verdicts.schema.json"))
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


def validate_ring_result_v1(doc):
    """Read a historical ring_result@v1 artifact.  V1 is evidence-readable but is never a
    current production/ingest contract: its EMPTY status predates C4 proof admission."""
    jsonschema.validate(doc, schema("ring_result.schema.json"))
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


def _terminal_f_verdicts(rows):
    proved = sum(1 for row in rows if row.get("verdict") == "PROVED")
    disproved = sum(1 for row in rows if row.get("verdict") == "DISPROVED")
    return {
        "total": len(rows),
        "proved": proved,
        "disproved": disproved,
        "unresolved": len(rows) - proved - disproved,
    }


def _validate_partition(groups, expected, label):
    flat = [item for group in groups for item in group]
    if len(flat) != len(set(flat)) or set(flat) != set(expected):
        raise jsonschema.ValidationError("%s is not a disjoint exhaustive partition" % label)


def _validate_full_ideal_child_atlas(atlas, nsol, f_classes):
    """Validate exact chart accounting that is independent of Julia's algebra replay."""
    leaves = atlas["leaves"]
    if atlas["n_leaves"] != len(leaves):
        raise jsonschema.ValidationError("child-atlas leaf count is inconsistent")
    expected_ids = ["leaf-%06d" % i for i in range(1, len(leaves) + 1)]
    leaf_ids = [row["leaf_id"] for row in leaves]
    if leaf_ids != expected_ids:
        raise jsonschema.ValidationError("child-atlas leaf IDs are not canonical and exhaustive")
    if atlas["m1_gauge_rank"] > atlas["full_gauge_rank"]:
        raise jsonschema.ValidationError("child-atlas M1 gauge rank exceeds the full rank")
    if not set(atlas["preferred_complement_indices"]) <= set(atlas["candidate_order"]):
        raise jsonschema.ValidationError("child-atlas preferred complement is outside its candidate order")

    full_rows = [row for row in leaves if row["kind"] == "full_rank"]
    residual_rows = [row for row in leaves if row["kind"] == "rank_deficient"]
    if atlas["n_full_rank_charts"] != len(full_rows):
        raise jsonschema.ValidationError("child-atlas full-rank chart count is inconsistent")
    if atlas["n_rank_deficient_residuals"] != len(residual_rows):
        raise jsonschema.ValidationError("child-atlas residual count is inconsistent")
    if not full_rows:
        raise jsonschema.ValidationError("a nonempty child atlas has no full-rank chart")

    witness_paths = []
    extracted_by_leaf = {}
    for row in leaves:
        fixed = row["fixed_indices"]
        zeros = row["zero_indices"]
        if fixed != sorted(fixed) or zeros != sorted(zeros):
            raise jsonschema.ValidationError("child-atlas chart indices are not canonical")
        if set(fixed) & set(zeros):
            raise jsonschema.ValidationError("child-atlas chart fixes one coordinate to both zero and one")
        decisions = row["decision_path"]
        pivots = [decision["pivot_index"] for decision in decisions]
        if len(pivots) != len(set(pivots)):
            raise jsonschema.ValidationError("child-atlas decision path repeats a pivot")
        for decision in decisions:
            target = fixed if decision["nonzero"] else zeros
            if decision["pivot_index"] not in target:
                raise jsonschema.ValidationError(
                    "child-atlas decision path is inconsistent with its chart premises")
        if not set(pivots) <= set(atlas["candidate_order"]):
            raise jsonschema.ValidationError("child-atlas decision uses an undeclared candidate")
        replay_checks = row["replay"]["checks"]
        if replay_checks["standard_monomials"] != row["vdim"]:
            raise jsonschema.ValidationError(
                "child-atlas leaf scheme-length replay is inconsistent")
        if row["distinct_points"] != row["extracted"]:
            raise jsonschema.ValidationError(
                "child-atlas distinct-point and extraction counts disagree")
        if row["point_count_method"] == "scheme_length_equals_extracted@v1":
            if row["vdim"] != row["distinct_points"]:
                raise jsonschema.ValidationError(
                    "child-atlas scheme-length point count is inconsistent")
        elif replay_checks.get("trace_form_rank") != row["distinct_points"]:
            raise jsonschema.ValidationError(
                "child-atlas trace-form point count is inconsistent")
        if row["dimension"] == -1 and row["extracted"] != 0:
            raise jsonschema.ValidationError("empty child-atlas leaf has extracted points")
        if row["dimension"] == 0 and row["extracted"] < 1:
            raise jsonschema.ValidationError("zero-dimensional child-atlas leaf has no point")
        if row["kind"] == "rank_deficient" and (
                row["dimension"] != -1 or row["extracted"] != 0):
            raise jsonschema.ValidationError("child-atlas rank-deficient residual is not proved empty")
        witness_paths.append(row["witness"]["file"])
        extracted_by_leaf[row["leaf_id"]] = row["extracted"]
    if len(witness_paths) != len(set(witness_paths)):
        raise jsonschema.ValidationError("child-atlas witness paths are not unique")

    raw = sum(row["extracted"] for row in full_rows)
    if not (atlas["raw_extracted"] == atlas["distinct_extracted"] == raw == nsol):
        raise jsonschema.ValidationError("child-atlas raw/distinct/SOLVED counts disagree")
    origins = atlas["solution_origins"]
    if [row["k"] for row in origins] != list(range(1, nsol + 1)):
        raise jsonschema.ValidationError("child-atlas solution-origin manifest is not exhaustive")
    full_ids = {row["leaf_id"] for row in full_rows}
    if any(row["leaf_id"] not in full_ids for row in origins):
        raise jsonschema.ValidationError("child-atlas solution originates from a residual leaf")
    origin_counts = {
        leaf_id: sum(row["leaf_id"] == leaf_id for row in origins)
        for leaf_id in full_ids
    }
    if any(origin_counts[leaf_id] != extracted_by_leaf[leaf_id] for leaf_id in full_ids):
        raise jsonschema.ValidationError("child-atlas per-leaf origins do not match replayed counts")
    origin_by_k = {row["k"]: row["leaf_id"] for row in origins}
    if any(row.get("chart_leaf") != origin_by_k[int(row["k"])] for row in f_classes):
        raise jsonschema.ValidationError("F-table chart origins are not bound to the child atlas")
    return origin_by_k


def _validate_full_ideal_atlas_r4(r4, atlas):
    """Bind an atlas-projected local R4 certificate to its exact leaf.

    Historical full-atlas artifacts may carry the older independently
    computed R4 slice and therefore have neither projection field.  If either
    new field is present, however, both are mandatory and every mathematical
    count and replay object must be the one on the unique preferred
    determinant-open chart.  The global coverage claim continues to rest on
    the complete atlas, not on this local projection.
    """
    route_present = "route" in r4
    leaf_present = "atlas_leaf_id" in r4
    if route_present != leaf_present:
        raise jsonschema.ValidationError(
            "full-atlas R4 projection route and leaf ID must appear together")
    if not route_present:
        return
    if r4["route"] != FULL_IDEAL_ATLAS_R4_ROUTE:
        raise jsonschema.ValidationError(
            "unsupported full-atlas R4 projection route")

    preferred_rows = [
        row for row in atlas["leaves"]
        if row["kind"] == "full_rank" and
        row["zero_indices"] == [] and
        all(decision["nonzero"] is True
            for decision in row["decision_path"])
    ]
    if len(preferred_rows) != 1:
        raise jsonschema.ValidationError(
            "child atlas lacks one unique preferred determinant-open chart")
    leaf = preferred_rows[0]
    pivots = [decision["pivot_index"]
              for decision in leaf["decision_path"]]
    if (leaf["leaf_id"] != "leaf-000001" or
            pivots != atlas["preferred_complement_indices"] or
            len(leaf["fixed_indices"]) != atlas["full_gauge_rank"] or
            len(pivots) !=
            atlas["full_gauge_rank"] - atlas["m1_gauge_rank"]):
        raise jsonschema.ValidationError(
            "child-atlas preferred chart is not the declared main gauge slice")
    if r4["atlas_leaf_id"] != leaf["leaf_id"]:
        raise jsonschema.ValidationError(
            "full-atlas R4 projection names the wrong chart leaf")
    if (r4["certified"] is not True or
            r4["trust"] != "witnessed" or
            r4["method"] != FULL_IDEAL_ATLAS_R4_METHOD):
        raise jsonschema.ValidationError(
            "full-atlas R4 projection lacks its exact replayed trust binding")
    forbidden = {
        "localization", "gauge_complement_indices", "witness_error",
    }
    if forbidden & set(r4):
        raise jsonschema.ValidationError(
            "full-atlas R4 projection mixes incompatible slice evidence")
    bindings = {
        "dim": "dimension",
        "vdim": "vdim",
        "extracted": "extracted",
        "witness": "witness",
        "replay": "replay",
    }
    if any(r4.get(target) != leaf[source]
           for target, source in bindings.items()):
        raise jsonschema.ValidationError(
            "full-atlas R4 projection is not bound to its chart count")
    if leaf["point_count_method"] == "trace_form_rank_char0":
        if r4.get("vdim_radical") != leaf["distinct_points"]:
            raise jsonschema.ValidationError(
                "full-atlas R4 projection loses its trace-form point count")
    elif "vdim_radical" in r4:
        raise jsonschema.ValidationError(
            "radical count is not part of a reduced full-atlas R4 projection")


def _validate_ring_automorphisms(rows, labels, unit, nrows):
    expected = set(labels)
    seen = set()
    nv = {(a, b, c): int(n) for a, b, c, n in nrows}
    for row in rows:
        key = tuple(row)
        if len(row) != len(labels) or set(row) != expected or key in seen:
            raise jsonschema.ValidationError("F quotient automorphism manifest is not a unique permutation set")
        seen.add(key)
        sigma = dict(zip(labels, row))
        if sigma[unit] != unit:
            raise jsonschema.ValidationError("F quotient automorphism does not fix the tensor unit")
        for a in labels:
            for b in labels:
                for c in labels:
                    if nv.get((a, b, c), 0) != nv.get((sigma[a], sigma[b], sigma[c]), 0):
                        raise jsonschema.ValidationError(
                            "F quotient automorphism does not preserve the fusion tensor")
    if tuple(labels) not in seen:
        raise jsonschema.ValidationError("F quotient automorphism manifest omits the identity")
    signatures = {
        a: (
            a == unit,
            tuple(sorted(nv.get((a, b, c), 0) for b in labels for c in labels)),
            tuple(sorted(nv.get((b, a, c), 0) for b in labels for c in labels)),
        )
        for a in labels
    }
    exhaustive = set()

    def visit(sigma, remaining):
        if not remaining:
            exhaustive.add(tuple(sigma[a] for a in labels))
            return
        a = remaining[0]
        for target in labels:
            if target in sigma.values() or signatures[a] != signatures[target]:
                continue
            sigma[a] = target
            assigned = tuple(sigma)
            if all(nv.get((x, y, z), 0) ==
                   nv.get((sigma[x], sigma[y], sigma[z]), 0)
                   for x in assigned for y in assigned for z in assigned):
                visit(sigma, remaining[1:])
            del sigma[a]

    visit({unit: unit}, [a for a in labels if a != unit])
    if seen != exhaustive:
        raise jsonschema.ValidationError("F quotient automorphism manifest is not exhaustive")


def _is_rank_one_tensor_unit_object(object_data):
    unit = object_data["unit"]
    return (
        object_data["rank"] == 1 and
        object_data["labels"] == [unit] and
        object_data["N"] == [[unit, unit, unit, 1]]
    )


def _is_positive_json_index(value):
    """Return whether ``value`` is a positive JSON integer, excluding bool."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def _validate_braided_spec_reference(spec, row_index):
    """Validate the path syntax that ring_result@v2 can bind by itself.

    This is deliberately a lexical contract check.  Physical containment and
    exact referenced bytes belong to the consuming replay boundary; accepting
    an absolute or parent-traversing reference here would nevertheless make
    even that later check ambiguous.
    """
    if (not isinstance(spec, str) or not spec or
            os.path.isabs(spec) or "\0" in spec or
            ".." in spec.replace("\\", "/").split("/")):
        raise jsonschema.ValidationError(
            "raw braided pair %d lacks a safe exact-spec reference" %
            row_index)


def _validate_positive_braided_row(row, obj, row_index):
    """Validate one current positive classifier row, in every v2 lane."""
    if "seconds" not in row or "detail" not in row:
        raise jsonschema.ValidationError(
            "terminal braided pair %d lacks its exact classifier record" %
            row_index)
    missing_profile = CURRENT_BRAIDED_REQUIRED_PROFILE_FIELDS - set(row)
    if missing_profile:
        raise jsonschema.ValidationError(
            "terminal braided pair %d lacks current profile fields: %s" %
            (row_index, ", ".join(sorted(missing_profile))))
    classifier_row = dict(row)
    classifier_row["time"] = classifier_row["seconds"]
    validate_verdicts({
        "schema": VERDICTS_V1,
        "results": {"pair-%d" % row_index: classifier_row},
    })
    if row.get("rank") != obj["rank"]:
        raise jsonschema.ValidationError(
            "terminal braided pair rank disagrees with its parent ring")
    labels = set(obj["labels"])
    unit = obj["unit"]
    twists = row.get("twist_h_by_label_exact")
    if twists is not None and set(twists) != labels:
        raise jsonschema.ValidationError(
            "terminal braided pair twists do not name the parent labels")
    transparent = row.get("muger_center_simple_labels")
    if (not isinstance(transparent, list) or
            not set(transparent) <= labels or unit not in transparent):
        raise jsonschema.ValidationError(
            "terminal braided pair has an invalid Muger-center label set")
    center = row.get("muger_center_kind")
    if row.get("pseudo_unitary") is True and (
            row.get("spherical_structure") != "PROVED" or
            row.get("spherical_structure_origin") !=
            "canonical_from_pseudounitarity" or
            row.get("ribbon_structure") != "PROVED" or
            row.get("ribbon_structure_origin") !=
            "canonical_spherical_structure_plus_braiding"):
        raise jsonschema.ValidationError(
            "pseudo-unitary terminal pair lacks its canonical "
            "spherical/ribbon provenance")
    if row.get("pseudo_unitary") is False and (
            row.get("spherical_structure") != "NOT_SUPPLIED" or
            row.get("spherical_structure_origin") != "none" or
            row.get("ribbon_structure") != "NOT_SUPPLIED" or
            row.get("ribbon_structure_origin") != "none"):
        raise jsonschema.ValidationError(
            "non-pseudo-unitary terminal pair invents unsupported "
            "spherical/ribbon provenance")
    if center == "trivial" and set(transparent) != {unit}:
        raise jsonschema.ValidationError(
            "trivial Muger center is not exactly the tensor unit")
    if center == "symmetric" and set(transparent) != labels:
        raise jsonschema.ValidationError(
            "symmetric Muger center does not contain every parent label")


def _validate_braided_pair_rows(doc):
    """Return all materialized F/R pair rows after unconditional v2 checks.

    Hexagon-solver operational rows contain only ``f_k`` plus ``status`` and
    remain non-pair evidence.  Any row carrying a child coordinate, spec, or
    classifier verdict is a materialized pair and must have a unique positive
    coordinate, a safe exact-spec reference, and the correct F parent.  A
    current positive verdict additionally receives the complete classifier
    profile validation irrespective of global-completeness mode.
    """
    proved_f = {
        int(row["k"]) for row in doc["f_classes"]
        if row.get("verdict") == "PROVED" and
        _is_positive_json_index(row.get("k"))
    }
    full_data = doc.get("pentagon", {}).get("status") == "FULL_DATA"
    pair_rows = []
    coordinates = set()
    for row_index, row in enumerate(doc["braidings"], 1):
        is_pair = any(field in row for field in ("k", "spec", "verdict"))
        if not is_pair:
            continue
        f_k = row.get("f_k")
        r_k = row.get("k")
        if (not _is_positive_json_index(f_k) or
                not _is_positive_json_index(r_k)):
            raise jsonschema.ValidationError(
                "raw braided pair %d has invalid F/R indices" % row_index)
        if full_data:
            if f_k != 1:
                raise jsonschema.ValidationError(
                    "FULL_DATA braided pair is not bound to its inline F parent")
        elif f_k not in proved_f:
            raise jsonschema.ValidationError(
                "raw braided pair is not bound to a certified parent F table")
        _validate_braided_spec_reference(row.get("spec"), row_index)
        coordinate = (int(f_k), int(r_k))
        if coordinate in coordinates:
            raise jsonschema.ValidationError(
                "raw braided pair coordinates are not unique")
        coordinates.add(coordinate)
        pair_rows.append(row)
        if row.get("verdict") in CURRENT_BRAIDED_TERMINAL_VERDICTS:
            _validate_positive_braided_row(row, doc["object"], row_index)
    return pair_rows


def validate_ring_result(doc):
    """Validate the ring_result@v2 producer envelope, not certificate authority."""
    jsonschema.validate(doc, schema("ring_result_v2.schema.json"))
    status = doc["pipeline_status"]
    pent = doc.get("pentagon", {})
    fcomp = doc.get("f_completeness")
    # Cheap row-shape and current positive-classifier checks run before the
    # more expensive completeness/quotient consistency graph below.
    raw_pairs = _validate_braided_pair_rows(doc)
    if status in ("OK", "EMPTY", "COUNTEREXAMPLE") and doc["gate"]["outcome"] != "PROVED":
        raise jsonschema.ValidationError("%s requires a PROVED based-ring gate" % status)
    if status == "EMPTY":
        proof = pent["proof"]
        strata = proof["strata"]
        _validate_pivot_partition(strata, "NOCAT proof")
        refs = [proof["slice"]["witness"]["file"]]
        refs += [r["witness"]["file"] for r in strata["strata"]]
        if len(refs) != len(set(refs)):
            raise jsonschema.ValidationError("NOCAT proof witness paths are not unique")
        replays = [proof["slice"]["replay"]] + [r["replay"] for r in strata["strata"]]
        def failed_replay_check(replay):
            checks = replay["checks"]
            for key, value in checks.items():
                if value is not False:
                    continue
                # A v3 global-localization identity closes all values of every
                # nonunit coordinate simultaneously; it deliberately does not
                # claim that the exponential zero/nonzero branch partition was
                # materialized.  The JSON schema admits this sole declarative
                # false only when the producer declares the v3 global-closure
                # checks present and true. A consumer still has to replay the
                # referenced certificate content independently.
                if (
                    key == "branch_partition_exhaustive" and
                    checks.get("binding_global_membership_scope") is True and
                    checks.get("global_localized_ideal_closed") is True
                ):
                    continue
                return True
            return False
        if any(failed_replay_check(replay) for replay in replays):
            raise jsonschema.ValidationError("NOCAT proof replay contains a failed check")
    if pent.get("status") == "COUNTEREXAMPLE":
        if status != "COUNTEREXAMPLE":
            raise jsonschema.ValidationError(
                "a NOCAT counterexample requires the COUNTEREXAMPLE pipeline lane")
        nsol = pent["n_solutions"]
        nchecked = pent["n_checked"]
        ncert = pent["n_certified"]
        if not (1 <= nchecked <= nsol):
            raise jsonschema.ValidationError(
                "COUNTEREXAMPLE checked-table count exceeds the extracted solution set")
        if not (1 <= ncert <= nchecked):
            raise jsonschema.ValidationError(
                "COUNTEREXAMPLE certified-table count exceeds checked tables")
        if len(doc["f_classes"]) != nchecked:
            raise jsonschema.ValidationError(
                "COUNTEREXAMPLE n_checked does not match f_classes manifest")
        proved = [
            row for row in doc["f_classes"]
            if row.get("verdict") == "PROVED"]
        if len(proved) != ncert:
            raise jsonschema.ValidationError(
                "COUNTEREXAMPLE n_certified does not match exact checker verdicts")
        counterexample_spec = pent["counterexample_spec"]
        if (os.path.basename(counterexample_spec) != counterexample_spec or
                not any(row.get("spec") == counterexample_spec for row in proved)):
            raise jsonschema.ValidationError(
                "COUNTEREXAMPLE artifact is not bound to a proved local F-table")
        forbidden = {
            "gauge", "r4", "f_completeness", "hex_completeness",
            "braided_completeness",
        }
        if forbidden & set(doc):
            raise jsonschema.ValidationError(
                "COUNTEREXAMPLE must stop before completeness or braiding stages")
    elif status == "COUNTEREXAMPLE":
        raise jsonschema.ValidationError(
            "COUNTEREXAMPLE pipeline lane lacks its exact positive F-table status")
    if pent.get("status") == "SOLVED":
        if status not in ("OK", "UNRESOLVED") or doc["gate"]["outcome"] != "PROVED":
            raise jsonschema.ValidationError("SOLVED pentagon output requires a proved ring and a live result lane")
        nsol = pent.get("n_solutions", 0)
        ncert = pent.get("n_certified", 0)
        if nsol < 1 or ncert < 1:
            raise jsonschema.ValidationError("SOLVED pentagon output requires at least one certified F-table")
        if len(doc["f_classes"]) != nsol:
            raise jsonschema.ValidationError("SOLVED n_solutions does not match f_classes manifest")
        if sum(1 for r in doc["f_classes"] if r.get("verdict") == "PROVED") != ncert:
            raise jsonschema.ValidationError("SOLVED n_certified does not match checker verdicts")
        fcomp = doc["f_completeness"]
        coverage = fcomp["coverage"]
        quotient = fcomp["quotient"]
        atlas_route = coverage["route"] == "full_ideal_child_chart_atlas"
        r4 = doc["r4"]
        if (not atlas_route and
                ("route" in r4 or "atlas_leaf_id" in r4)):
            raise jsonschema.ValidationError(
                "an atlas-projected R4 certificate requires full-atlas coverage")
        if not atlas_route and r4["extracted"] != nsol:
            raise jsonschema.ValidationError("R4 slice count does not match SOLVED extraction")
        localization = r4.get("localization")
        if localization is not None:
            if localization["reduced_nvars"] > localization["original_nvars"]:
                raise jsonschema.ValidationError(
                    "localized R4 has more reduced variables than original variables")
            expected_anchor = (
                localization["reduced_nvars"] == 0 and
                localization["factor_count"] == 0)
            if localization["zero_dimensional_anchor"] is not expected_anchor:
                raise jsonschema.ValidationError(
                    "localized R4 zero-dimensional anchor is inconsistent")
        if r4["certified"]:
            counted = r4.get("vdim_radical", r4.get("vdim"))
            zero_dimensional = (
                r4["dim"] == 0 and counted == r4["extracted"])
            empty_slice = (
                r4["dim"] == -1 and r4["extracted"] == 0 and counted == 0)
            if (not (zero_dimensional or empty_slice) or
                    r4["trust"] == "residual"):
                raise jsonschema.ValidationError("R4 certified slice has inconsistent count or trust")
        if r4["trust"] == "witnessed":
            if not r4["certified"] or "witness" not in r4 or "replay" not in r4:
                raise jsonschema.ValidationError("witnessed R4 slice lacks its witness or replay")
            checks = r4["replay"]["checks"]
            if checks["standard_monomials"] != r4.get("vdim"):
                raise jsonschema.ValidationError(
                    "R4 replay multiplicity count does not match its declared vdim")
            replay_count = checks.get(
                "trace_form_rank", checks["standard_monomials"])
            if replay_count != r4["extracted"]:
                raise jsonschema.ValidationError(
                    "R4 replay distinct count does not match its local extraction")
            if "trace_form_rank" in checks and (
                    checks.get("binding_point_count_method") is not True or
                    checks.get("claim_distinct_points") is not True):
                raise jsonschema.ValidationError(
                    "R4 trace-form point count lacks its exact claim binding")
        if atlas_route:
            atlas_evidence = coverage.get("atlas")
            if not isinstance(atlas_evidence, dict):
                raise jsonschema.ValidationError(
                    "full-atlas coverage route lacks its chart atlas")
            _validate_full_ideal_atlas_r4(r4, atlas_evidence)
        accounting = _terminal_f_verdicts(doc["f_classes"])
        if fcomp["terminal_verifier"] != accounting:
            raise jsonschema.ValidationError("global F completeness verifier accounting is inconsistent")
        atlas_origins = None
        if coverage["certified"]:
            if accounting["unresolved"] != 0:
                raise jsonschema.ValidationError("global F coverage has nonterminal verifier rows")
            if coverage["route"] == "trivial":
                if (r4["trust"] != "theorem" or nsol != 1 or
                        not _is_rank_one_tensor_unit_object(doc["object"])):
                    raise jsonschema.ValidationError("trivial global F coverage has nontrivial R4 evidence")
            elif coverage["route"] == "main_slice_plus_empty_pivot_strata":
                if r4["trust"] != "witnessed" or not r4["certified"]:
                    raise jsonschema.ValidationError("global F coverage lacks witnessed slice completeness")
                if "slice" not in coverage or "strata" not in coverage:
                    raise jsonschema.ValidationError("global F coverage lacks slice or cover evidence")
                sl = coverage["slice"]
                if (sl["extracted"] != nsol or sl["witness"] != r4["witness"] or
                        sl["replay"] != r4["replay"]):
                    raise jsonschema.ValidationError("global F coverage slice is not bound to R4")
                _validate_pivot_partition(coverage["strata"], "global F coverage proof")
                refs = [sl["witness"]["file"]]
                refs += [row["witness"]["file"] for row in coverage["strata"]["strata"]]
                if len(refs) != len(set(refs)):
                    raise jsonschema.ValidationError("global F coverage witness paths are not unique")
            elif atlas_route:
                if accounting["proved"] != nsol or accounting["disproved"] != 0:
                    raise jsonschema.ValidationError(
                        "full-ideal child coverage has a non-PROVED determinant-open point")
                if "atlas" not in coverage or "slice" in coverage or "strata" in coverage:
                    raise jsonschema.ValidationError(
                        "full-ideal child coverage has the wrong evidence shape")
                atlas_origins = _validate_full_ideal_child_atlas(
                    coverage["atlas"], nsol, doc["f_classes"])
            else:
                raise jsonschema.ValidationError("global F coverage uses a local-only route")
        if quotient["certified"]:
            if accounting["unresolved"] != 0:
                raise jsonschema.ValidationError("F quotient has nonterminal verifier rows")
            proved_ids = [int(row["k"]) for row in doc["f_classes"]
                          if row.get("verdict") == "PROVED"]
            if quotient["n_gauge_classes"] != len(quotient["gauge_classes"]):
                raise jsonschema.ValidationError("F quotient gauge-class count is inconsistent")
            if quotient["n_orbits"] != len(quotient["orbits"]):
                raise jsonschema.ValidationError("F quotient orbit count is inconsistent")
            _validate_partition(quotient["gauge_classes"], proved_ids, "F gauge classes")
            _validate_partition(quotient["orbits"], proved_ids, "F equivalence orbits")
            orbit_sets = [set(group) for group in quotient["orbits"]]
            if any(not any(set(group) <= orbit for orbit in orbit_sets)
                   for group in quotient["gauge_classes"]):
                raise jsonschema.ValidationError("F equivalence orbit splits a gauge class")
            obj = doc["object"]
            _validate_ring_automorphisms(
                quotient["automorphisms"], obj["labels"], obj["unit"], obj["N"])
            if quotient["route"] == "trivial":
                if (quotient["trust"] != "theorem" or not coverage["certified"] or
                        coverage["route"] != "trivial" or nsol != 1):
                    raise jsonschema.ValidationError("inconsistent trivial F quotient certificate")
            elif (quotient["route"] != "exact_aut_gauge_orbits" or
                  quotient["trust"] != "exact_checker"):
                raise jsonschema.ValidationError("unsupported F quotient certificate route")
            memberships = quotient.get("membership_witnesses")
            replay = quotient.get("membership_replay")
            expected_memberships = (
                len(quotient["gauge_classes"]) *
                len(quotient["automorphisms"]))
            if (not isinstance(memberships, list) or
                    len(memberships) != expected_memberships):
                raise jsonschema.ValidationError(
                    "F quotient lacks an exhaustive Aut(N) membership witness set")
            seen_memberships = set()
            for edge in memberships:
                if not isinstance(edge, dict) or set(edge) != {
                        "source_class", "source", "automorphism",
                        "target_class", "target"}:
                    raise jsonschema.ValidationError(
                        "F quotient membership witness is malformed")
                values = list(edge.values())
                if any(not isinstance(value, int) or isinstance(value, bool)
                       for value in values):
                    raise jsonschema.ValidationError(
                        "F quotient membership indices must be integers")
                source_class = edge["source_class"]
                target_class = edge["target_class"]
                automorphism = edge["automorphism"]
                if not (1 <= source_class <= len(quotient["gauge_classes"]) and
                        1 <= target_class <= len(quotient["gauge_classes"]) and
                        1 <= automorphism <= len(quotient["automorphisms"])):
                    raise jsonschema.ValidationError(
                        "F quotient membership witness index is out of range")
                key = (source_class, automorphism)
                if key in seen_memberships:
                    raise jsonschema.ValidationError(
                        "F quotient membership repeats a class/automorphism edge")
                seen_memberships.add(key)
                if edge["source"] != quotient["gauge_classes"][source_class - 1][0]:
                    raise jsonschema.ValidationError(
                        "F quotient membership source is not its class representative")
                if edge["target"] != quotient["gauge_classes"][target_class - 1][0]:
                    raise jsonschema.ValidationError(
                        "F quotient membership target is not its class representative")
                if not any(
                        {edge["source"], edge["target"]} <= set(orbit)
                        for orbit in quotient["orbits"]):
                    raise jsonschema.ValidationError(
                        "F quotient membership edge crosses declared equivalence orbits")
            if (not isinstance(replay, dict) or
                    replay.get("replayed") is not True or
                    not isinstance(replay.get("checks"), dict) or
                    not replay["checks"] or
                    any(value is not True
                        for value in replay["checks"].values())):
                raise jsonschema.ValidationError(
                    "F quotient memberships lack an independent exact replay")
            if atlas_route:
                if atlas_origins is None:
                    raise jsonschema.ValidationError(
                        "child-atlas quotient lacks certified chart origins")
                if quotient.get("chart_origins") != coverage["atlas"]["solution_origins"]:
                    raise jsonschema.ValidationError(
                        "child-atlas quotient origin manifest is not bound to coverage")
                expected_cross = []
                for orbit in quotient["orbits"]:
                    leaf_ids = sorted({atlas_origins[i] for i in orbit})
                    if len(leaf_ids) > 1:
                        expected_cross.append({
                            "members": orbit,
                            "leaf_ids": leaf_ids,
                        })
                if quotient.get("cross_chart_orbits") != expected_cross:
                    raise jsonschema.ValidationError(
                        "child-atlas cross-chart orbit witnesses are incomplete")
                expected_cross_memberships = [
                    edge for edge in memberships
                    if atlas_origins[edge["source"]] != atlas_origins[edge["target"]]
                ]
                if quotient.get("cross_chart_memberships") != expected_cross_memberships:
                    raise jsonschema.ValidationError(
                        "child-atlas explicit cross-chart memberships are incomplete")
        expected_complete = coverage["certified"] and quotient["certified"]
        if fcomp["certified"] is not expected_complete:
            raise jsonschema.ValidationError(
                "overall F completeness does not equal coverage plus quotient completeness")
    for hc in doc.get("hex_completeness", []):
        if not isinstance(hc, dict):
            raise jsonschema.ValidationError("hexagon completeness row is not an object")
        certified = hc.get("certified")
        trust = hc.get("trust")
        if not isinstance(certified, bool) or trust not in (
                "theorem", "engine", "witnessed", "residual"):
            raise jsonschema.ValidationError(
                "hexagon completeness row lacks typed certified/trust semantics")
        if certified:
            extracted = hc.get("extracted")
            counted = hc.get("vdim_radical", hc.get("vdim"))
            if (not isinstance(extracted, int) or extracted < 0 or
                    counted != extracted or trust == "residual"):
                raise jsonschema.ValidationError(
                    "certified hexagon completeness has inconsistent count or trust")
        if trust == "witnessed":
            replay = hc.get("replay")
            if (not certified or not isinstance(hc.get("witness"), dict) or
                    not isinstance(replay, dict) or
                    replay.get("replayed") is not True):
                raise jsonschema.ValidationError(
                    "witnessed hexagon completeness lacks an exact replay")
            if any(v is False for v in replay.get("checks", {}).values()):
                raise jsonschema.ValidationError(
                    "witnessed hexagon completeness replay contains a failed check")
            checks = replay.get("checks", {})
            if checks.get("binding_coefficient_field") is not True:
                raise jsonschema.ValidationError(
                    "hexagon witness is not bound to its exact coefficient field")
            if "binding_bub" in checks:
                required_empty_checks = (
                    "binding_gens_hash_encoding",
                    "binding_gens_sha256",
                    "binding_n_gens",
                    "binding_nvars",
                    "binding_coefficient_field",
                    "binding_bub",
                    "cofactor_identity_bub_s",
                )
                witness = hc.get("witness", {})
                if (any(checks.get(key) is not True
                        for key in required_empty_checks) or
                        hc.get("dim") != -1 or hc.get("vdim") != 0 or
                        hc.get("extracted") != 0 or
                        witness.get("kind") != "empty"):
                    raise jsonschema.ValidationError(
                        "hexagon cofactor replay is not an exact empty-variety certificate")
            elif "toric_point_count" in checks:
                toric_count = checks.get("toric_point_count")
                if (checks.get("exact_laurent_character_claim") is not True or
                        checks.get("binding_point_count_method") is not True or
                        checks.get("claim_vdim") is not True or
                        checks.get("claim_distinct_points") is not True):
                    raise jsonschema.ValidationError(
                        "hexagon Laurent-character count lacks its exact claim binding")
                if (toric_count != hc.get("vdim") or
                        toric_count != hc.get("extracted") or
                        ("vdim_radical" in hc and
                         toric_count != hc.get("vdim_radical"))):
                    raise jsonschema.ValidationError(
                        "hexagon Laurent-character point count disagrees with the declared counts")
                route = checks.get("toric_route")
                route_checks = {
                    "unit_monomial_contradiction": (
                        "all_generators_laurent_monomial_or_binomial",
                        "unit_monomial_contradiction",
                        "binding_analysis_claim",
                    ),
                    "duplicate_character_contradiction": (
                        "all_generators_laurent_binomial",
                        "duplicate_character_contradiction",
                        "binding_contradiction_constants",
                        "binding_relation_consistency",
                        "binding_analysis_claim",
                    ),
                    "character_relation_contradiction": (
                        "all_generators_laurent_binomial",
                        "contradiction_character_relation",
                        "contradiction_constant_nontrivial",
                        "binding_contradiction_constant",
                        "binding_relation_consistency",
                        "binding_analysis_claim",
                    ),
                    "smith_lattice_index": (
                        "all_generators_laurent_binomial",
                        "complete_integer_relation_basis",
                        "all_character_relations_trivial",
                        "duplicate_character_constants_consistent",
                        "binding_relation_consistency",
                        "binding_dimension",
                        "smith_invariants_exact",
                        "lattice_point_count_exact",
                    ),
                }
                if (route not in route_checks or
                        any(checks.get(key) is not True
                            for key in route_checks[route])):
                    raise jsonschema.ValidationError(
                        "hexagon Laurent-character replay lacks its route-specific exact checks")
                contradiction = route != "smith_lattice_index"
                if ((contradiction and
                     (toric_count != 0 or hc.get("dim") != -1)) or
                        (not contradiction and
                         (toric_count <= 0 or hc.get("dim") != 0))):
                    raise jsonschema.ValidationError(
                        "hexagon Laurent-character route has inconsistent dimension semantics")
            else:
                if checks.get("standard_monomials") != hc.get("vdim"):
                    raise jsonschema.ValidationError(
                        "hexagon replay multiplicity count does not match its declared vdim")
                replay_count = checks.get(
                    "trace_form_rank", checks.get("standard_monomials"))
                if replay_count != hc.get("extracted"):
                    raise jsonschema.ValidationError(
                        "hexagon replay distinct count does not match its extraction")
                if "trace_form_rank" in checks and (
                        checks.get("binding_point_count_method") is not True or
                        checks.get("claim_distinct_points") is not True):
                    raise jsonschema.ValidationError(
                        "hexagon trace-form point count lacks its exact claim binding")
    braided = doc.get("braided_completeness")
    if braided is not None and "solution_coverage" in braided:
        if pent.get("status") != "SOLVED" or "f_completeness" not in doc:
            raise jsonschema.ValidationError(
                "global braided completeness requires the N-only SOLVED lane")
        parent_complete = doc["f_completeness"]["certified"]
        if braided["parent_f_completeness"] is not parent_complete:
            raise jsonschema.ValidationError(
                "braided completeness is not bound to global F completeness")
        proved_f = sorted(
            int(row["k"]) for row in doc["f_classes"]
            if row.get("verdict") == "PROVED")
        solution = braided["solution_coverage"]
        if solution["parent_f_indices"] != proved_f:
            raise jsonschema.ValidationError(
                "braided solution coverage does not name every certified F table")
        hex_rows = doc.get("hex_completeness", [])
        if len({int(row["f_k"]) for row in hex_rows}) != len(hex_rows):
            raise jsonschema.ValidationError(
                "hexagon completeness has duplicate F-table rows")
        all_braiding_rows_are_pairs = (
            len(raw_pairs) == len(doc["braidings"]))
        pair_coordinates = [
            (int(row["f_k"]), int(row["k"])) for row in raw_pairs]
        for f_k in proved_f:
            r_indices = sorted(
                r_k for parent, r_k in pair_coordinates if parent == f_k)
            if r_indices != list(range(1, len(r_indices) + 1)):
                raise jsonschema.ValidationError(
                    "raw R indices are not consecutive within one parent F table")
        pair_counts = {
            k: sum(1 for row in raw_pairs if int(row["f_k"]) == k)
            for k in proved_f
        }
        admitted_hex = sorted(
            int(row["f_k"]) for row in hex_rows
            if int(row["f_k"]) in pair_counts and
            row.get("certified") is True and
            row.get("trust") in ("theorem", "witnessed") and
            row.get("extracted") == pair_counts[int(row["f_k"])])
        if solution["covered_f_indices"] != admitted_hex:
            raise jsonschema.ValidationError(
                "braided solution coverage is inconsistent with admitted hexagon counts")
        if solution["certified"] is not (admitted_hex == proved_f):
            raise jsonschema.ValidationError(
                "braided raw-solution coverage has inconsistent certification")

        rejected_tags = {"DISPROVED", "INPUT_INVALID", "GATE_FAILED"}
        n_classified = sum(
            row.get("verdict", "") in CURRENT_BRAIDED_TERMINAL_VERDICTS
            for row in raw_pairs)
        n_rejected = sum(
            row.get("verdict", "") in rejected_tags for row in raw_pairs)
        # Unknown/future classifier labels fail closed.  Adding a scientific
        # terminal type requires an explicit contract update; arbitrary text
        # is never interpreted as a positive braided classification.
        n_unresolved = len(raw_pairs) - n_classified - n_rejected
        expected_terminal = {
            "total": len(raw_pairs),
            "classified": n_classified,
            "rejected": n_rejected,
            "unresolved": n_unresolved,
        }
        if braided["terminal_verifier"] != expected_terminal:
            raise jsonschema.ValidationError(
                "braided completeness terminal-verifier accounting is inconsistent")

        quotient = braided["quotient"]
        expected_pairs = [
            {"pair": i, "f_k": int(row["f_k"]), "r_k": int(row["k"])}
            for i, row in enumerate(raw_pairs, 1)]
        if quotient["pairs"] != expected_pairs:
            raise jsonschema.ValidationError(
                "braided quotient pair manifest is not bound to the raw F/R list")
        if quotient["route"] == "exact_joint_aut_gauge_orbits":
            pair_ids = list(range(1, len(raw_pairs) + 1))
            if quotient["n_gauge_classes"] != len(quotient["gauge_classes"]):
                raise jsonschema.ValidationError(
                    "braided quotient gauge-class count is inconsistent")
            if quotient["n_orbits"] != len(quotient["orbits"]):
                raise jsonschema.ValidationError(
                    "braided quotient orbit count is inconsistent")
            _validate_partition(
                quotient["gauge_classes"], pair_ids,
                "braided F/R gauge classes")
            _validate_partition(
                quotient["orbits"], pair_ids,
                "braided F/R equivalence orbits")
            orbit_sets = [set(group) for group in quotient["orbits"]]
            if any(not any(set(group) <= orbit for orbit in orbit_sets)
                   for group in quotient["gauge_classes"]):
                raise jsonschema.ValidationError(
                    "braided equivalence orbit splits a joint F/R gauge class")
            obj = doc["object"]
            _validate_ring_automorphisms(
                quotient["automorphisms"], obj["labels"], obj["unit"], obj["N"])
            memberships = quotient.get("membership_witnesses")
            replay = quotient.get("membership_replay")
            if (not isinstance(memberships, list) or
                    len(memberships) !=
                    len(quotient["gauge_classes"]) *
                    len(quotient["automorphisms"])):
                raise jsonschema.ValidationError(
                    "braided quotient lacks an exhaustive Aut(N) membership witness set")
            seen_memberships = set()
            for edge in memberships:
                if not isinstance(edge, dict) or set(edge) != {
                        "source_class", "source", "automorphism",
                        "target_class", "target"}:
                    raise jsonschema.ValidationError(
                        "braided quotient membership witness is malformed")
                values = list(edge.values())
                if any(not isinstance(value, int) or isinstance(value, bool)
                       for value in values):
                    raise jsonschema.ValidationError(
                        "braided quotient membership indices must be integers")
                source_class = edge["source_class"]
                target_class = edge["target_class"]
                automorphism = edge["automorphism"]
                if (not 1 <= source_class <= len(quotient["gauge_classes"]) or
                        not 1 <= target_class <= len(quotient["gauge_classes"]) or
                        not 1 <= automorphism <= len(quotient["automorphisms"]) or
                        edge["source"] !=
                        quotient["gauge_classes"][source_class - 1][0] or
                        edge["target"] !=
                        quotient["gauge_classes"][target_class - 1][0] or
                        (source_class, automorphism) in seen_memberships):
                    raise jsonschema.ValidationError(
                        "braided quotient membership witness is inconsistent")
                seen_memberships.add((source_class, automorphism))
            if (not isinstance(replay, dict) or
                    replay.get("replayed") is not True or
                    not isinstance(replay.get("checks"), dict) or
                    any(value is False
                        for value in replay["checks"].values())):
                raise jsonschema.ValidationError(
                    "braided quotient memberships lack an independent exact replay")
            for ci, members in enumerate(quotient["gauge_classes"], 1):
                if any(raw_pairs[i - 1].get("braided_gauge_class") != ci
                       for i in members):
                    raise jsonschema.ValidationError(
                        "raw braiding row has an inconsistent joint gauge-class index")
            for oi, members in enumerate(quotient["orbits"], 1):
                if any(raw_pairs[i - 1].get(
                        "braided_equivalence_orbit") != oi for i in members):
                    raise jsonschema.ValidationError(
                        "raw braiding row has an inconsistent equivalence-orbit index")
        elif quotient["certified"]:
            raise jsonschema.ValidationError(
                "a pending braided quotient cannot be certified")
        expected_braided = (
            parent_complete and solution["certified"] and
            quotient["certified"] and n_rejected == 0 and n_unresolved == 0)
        expected_braided = (
            expected_braided and all_braiding_rows_are_pairs)
        if braided["certified"] is not expected_braided:
            raise jsonschema.ValidationError(
                "global braided completeness is not the conjunction of its proof obligations")
    request_environment = doc.get("env") or {}
    requested_f_coverage = bool(
        request_environment.get("global_f_coverage_requested"))
    requested_f_completeness = bool(
        request_environment.get("global_f_completeness_requested"))
    requested_full_atlas = (
        request_environment.get("f_coverage_route") ==
        "full_ideal_atlas")
    rank_one_trivial_coverage = bool(
        fcomp is not None and
        fcomp.get("coverage", {}).get("route") == "trivial" and
        _is_rank_one_tensor_unit_object(doc["object"]))
    if status == "OK" and requested_f_coverage and (
            fcomp is None or
            fcomp.get("coverage", {}).get("certified") is not True):
        raise jsonschema.ValidationError(
            "OK under the global F-coverage mode requires certified global coverage")
    if status == "OK" and requested_f_completeness and (
            fcomp is None or fcomp.get("certified") is not True):
        raise jsonschema.ValidationError(
            "OK under the global F-completeness mode requires a certified quotient")
    if (status == "OK" and requested_full_atlas and
            (requested_f_coverage or requested_f_completeness) and
            (fcomp is None or
             (fcomp.get("coverage", {}).get("route") !=
              "full_ideal_child_chart_atlas" and
              not rank_one_trivial_coverage))):
        raise jsonschema.ValidationError(
            "OK under the full-ideal-atlas request requires that exact route "
            "or the rank-one trivial theorem")
    requested_braided = bool(
        request_environment.get("global_braided_completeness_requested"))
    if requested_braided and status == "OK" and (
            braided is None or braided.get("certified") is not True):
        raise jsonschema.ValidationError(
            "OK under the global braided-completeness mode requires a certified joint quotient")
    if status == "OK" and pent["status"] == "F_PRESENT" and pent.get("n_certified") != 1:
        raise jsonschema.ValidationError("F_PRESENT/OK requires the supplied F-table to be certified")
    if status == "OK" and pent["status"] == "FULL_DATA":
        if (len(doc["braidings"]) != 1 or
                doc["braidings"][0].get("verdict") not in
                CURRENT_BRAIDED_TERMINAL_VERDICTS):
            raise jsonschema.ValidationError(
                "FULL_DATA/OK requires exactly one current positive "
                "terminal classifier verdict")
    if status == "UNRESOLVED" and pent.get("status") == "PROVED_EMPTY":
        raise jsonschema.ValidationError(
            "a producer-declared global EMPTY cannot be routed as UNRESOLVED")
    return doc


def validate_nocat_grade(grade):
    """Validate the historical compact KB-side C4 grade envelope.

    This checks shape, partition accounting, and witness digest syntax only. It
    does not parse or independently replay certificate bytes and therefore
    cannot by itself grant no-categorification authority.
    """
    required = {
        "scope", "route", "replayed", "pivots", "m1_pivots", "strata_pivots",
        "m1", "strata", "slice_witness", "strata_witnesses",
    }
    if not isinstance(grade, dict) or not required.issubset(grade):
        raise jsonschema.ValidationError("NOCAT grade is missing C4 admission fields")
    if (grade["scope"] != "all_categorifications" or grade["replayed"] is not True or
            grade["route"] not in ("ungauged_localized", "gauge_slice_plus_strata")):
        raise jsonschema.ValidationError(
            "NOCAT grade lacks the historical claimed-global envelope")
    m1 = grade["m1"]
    strata = grade["strata"]
    if not isinstance(m1, list) or not isinstance(strata, list):
        raise jsonschema.ValidationError("NOCAT pivot manifests must be arrays")
    if (grade["pivots"] != grade["m1_pivots"] + grade["strata_pivots"] or
            grade["m1_pivots"] != len(m1) or
            grade["strata_pivots"] != len(strata)):
        raise jsonschema.ValidationError("NOCAT grade pivot partition is not exhaustive")
    if len(m1) != len(set(m1)) or len(strata) != len(set(strata)) or set(m1) & set(strata):
        raise jsonschema.ValidationError("NOCAT grade pivot manifests are not disjoint sets")
    refs = [grade["slice_witness"]] + list(grade["strata_witnesses"])
    if len(grade["strata_witnesses"]) != grade["strata_pivots"]:
        raise jsonschema.ValidationError("NOCAT grade witness count does not cover all strata")
    paths = []
    for ref in refs:
        if not isinstance(ref, dict):
            raise jsonschema.ValidationError("NOCAT witness reference is not an object")
        path = ref.get("file")
        if (not isinstance(path, str) or not path or path.startswith("/") or
                ".." in path.split("/") or "\0" in path):
            raise jsonschema.ValidationError("NOCAT witness path is unsafe")
        if (ref.get("kind") != "empty" or ref.get("replayed") is not True or
                not _SHA256_RE.fullmatch(str(ref.get("sha256", "")))):
            raise jsonschema.ValidationError("NOCAT witness reference is not replay-bound")
        paths.append(path)
    if len(paths) != len(set(paths)):
        raise jsonschema.ValidationError("NOCAT witness paths are not unique")
    return grade


def load_verdicts(path):
    """Read + validate a verdicts@v1 file, returning its `results` map (the per-cat records)."""
    doc = validate_verdicts(json.load(open(path)))
    return doc["results"]
