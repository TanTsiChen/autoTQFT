"""Fixed exact odd-metaplectic symmetry parameter and construction contract.

Only the preregistered ``so(5)_2`` member
``(p,r,kappa,lambda)=(2,1,1,1)`` is admitted.  The parameter is proposal-only;
completion supplies the output of the pinned Julia formula materializer, and
the ordinary closed-object verifier remains the sole pentagon/hexagon owner.
"""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path
from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import scalar_spec as SPEC


PARAMETER_SCHEMA = "symmetry-odd-metaplectic-so5-parameter@v1-candidate"
STRATUM_SCHEMA = "symmetry-odd-metaplectic-so5-stratum@v1-candidate"
RULESET_SCHEMA = "symmetry-odd-metaplectic-so5-ruleset@v1-candidate"
CONSTRUCTION_SCHEMA = "symmetry-odd-metaplectic-so5-construction@v1-candidate"
PRIMARY_OUTPUT_SCHEMA = "odd-metaplectic-so5-primary-output@v1"
FAMILY = "odd-metaplectic-so5-fixed-formula-feasibility@v1"
CONSTRUCTOR_ROUTE = "odd-metaplectic-so5-fixed-formula-constructor@v1"

_PARAMETER_PREFIX = "symmetry-odd-metaplectic-so5-parameter-sha256-"
_STRATUM_PREFIX = "symmetry-odd-metaplectic-so5-stratum-sha256-"
_RULESET_PREFIX = "symmetry-odd-metaplectic-so5-ruleset-sha256-"
_CONSTRUCTION_PREFIX = "symmetry-odd-metaplectic-so5-construction-sha256-"
_DOMAIN = b"autoTQFT\0symmetry-odd-metaplectic-so5@v1\0"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_ROOT = _PROTOTYPE.parent
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "symmetry_odd_metaplectic_so5_parameter_v1_candidate.schema.json")
_PARAMETERS = {"p": 2, "r": 1, "kappa": 1, "lambda": 1}
_LABELS = ("1", "epsilon", "phi1", "phi2", "psi+", "psi-")
_SPEC_SHA256 = "7ba8ab12bca474e6b69a055abcc74da6e236733d6856352308247bf54e51d07e"
_EXPECTED_COVERAGE = {
    "fusion_nonzero_row_count": 58,
    "required_all_nonunit_F_key_count": 725,
    "emitted_all_nonunit_F_key_count": 725,
    "required_all_nonunit_R_key_count": 47,
    "emitted_all_nonunit_R_key_count": 47,
}
_EXPECTED_CHECKS = {
    "fusion_associativity_check_count": 1296,
    "exact_orthogonal_F_matrix_check_count": 315,
    "complete_allowed_nonunit_F_key_universe": True,
    "complete_allowed_nonunit_R_key_universe": True,
    "pentagon_or_hexagon_authority_claimed": False,
}
_IMPLEMENTATION_FILES = (
    "prototype/autotqft/search/metaplectic.py",
    "prototype/schemas/"
    "symmetry_odd_metaplectic_so5_parameter_v1_candidate.schema.json",
    "prototype/jl/odd_metaplectic_so5_generate.jl",
    "prototype/jl/src/OddMetaplecticSO5.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/schemas/spec_v3.schema.json",
)
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "constructor_validity_authority": False,
    "family_exhaustion_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
})


class OddMetaplecticSO5Rejected(ValueError):
    """The fixed parameter, formula output, or content binding changed."""


def _reject(message):
    raise OddMetaplecticSO5Rejected(message)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise OddMetaplecticSO5Rejected(
            "odd-metaplectic value is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, kind, body):
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[id_field], schema, raw), raw


def _component_reference(relative):
    try:
        raw = (_ROOT / relative).read_bytes()
    except OSError as exc:
        raise OddMetaplecticSO5Rejected(
            "odd-metaplectic implementation component is unavailable") \
            from exc
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "json-schema-source@v1" if relative.endswith(".schema.json") else
        "julia-source@v1" if suffix == "jl" else
        "python-source@v1" if suffix == "py" else
        "implementation-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    digest = _sha256(CI.canonical_bytes([
        "autotqft-odd-metaplectic-so5-component@v1", relative,
        len(raw), _sha256(raw),
    ]))
    return REFERENCE.build(
        "odd-metaplectic-so5-component-sha256-" + digest,
        schema, raw, media_type=media_type), raw


def _stratum_body():
    return {
        "authority": "one_fixed_formula_feasibility_member_no_family_verdict",
        "stratum_key": "odd-metaplectic-so5-p2-r1-kappa1-lambda1@v1",
        "family": FAMILY,
        "parameter_points": [{"ordinal": 1, **_PARAMETERS}],
        "parameter_count": 1,
        "selection_scope": (
            "one-preregistered-nonpointed-multiplicity-free-feasibility-"
            "member"),
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def stratum_document():
    body = _stratum_body()
    return {
        "schema": STRATUM_SCHEMA,
        "stratum_id": _content_id(_STRATUM_PREFIX, "STRATUM", body),
        "body": body,
    }


def stratum_reference():
    return _reference(stratum_document(), "stratum_id", STRATUM_SCHEMA)


def ruleset_document():
    components = []
    for relative in _IMPLEMENTATION_FILES:
        reference, _raw = _component_reference(relative)
        components.append({"logical_name": relative, "artifact": reference})
    components.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": "fixed_exact_formula_materializer_no_validity_or_writer",
        "constructor_route": CONSTRUCTOR_ROUTE,
        "family": FAMILY,
        "parameter_schema": PARAMETER_SCHEMA,
        "formula_source": (
            "Ardonne_Finch_Titsworth_metaplectic_FR@arxiv_1608_03762v2"),
        "formula_locator": "sections-4.1-through-4.3",
        "output_profile": "complete-exact-nfr-presentation@v1",
        "components": components,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": RULESET_SCHEMA,
        "ruleset_id": _content_id(_RULESET_PREFIX, "RULESET", body),
        "body": body,
    }


def ruleset_reference():
    return _reference(ruleset_document(), "ruleset_id", RULESET_SCHEMA)


@functools.lru_cache(maxsize=1)
def _parameter_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise OddMetaplecticSO5Rejected(
            "odd-metaplectic parameter schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def build_parameter():
    stratum = stratum_document()
    body = {
        "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
        "stratum_id": stratum["stratum_id"],
        "family": FAMILY,
        **_PARAMETERS,
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": PARAMETER_SCHEMA,
        "parameter_id": _content_id(_PARAMETER_PREFIX, "PARAMETER", body),
        "body": body,
    }
    return validate_parameter(document)


def validate_parameter(document):
    exact = _copy_exact(document)
    try:
        _parameter_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise OddMetaplecticSO5Rejected(
            "odd-metaplectic parameter fails its strict schema") from exc
    body = exact["body"]
    if (
            exact["parameter_id"] != _content_id(
                _PARAMETER_PREFIX, "PARAMETER", body) or
            body["stratum_id"] != stratum_document()["stratum_id"] or
            {name: body[name] for name in _PARAMETERS} != _PARAMETERS or
            body["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("odd-metaplectic parameter changed its fixed member")
    return exact


def parameter_reference(parameter):
    exact = validate_parameter(parameter)
    return _reference(exact, "parameter_id", PARAMETER_SCHEMA)


def _expected_fusion_rows():
    def product(left, right):
        if left == "1":
            return [right]
        if right == "1":
            return [left]
        if left == right == "epsilon":
            return ["1"]
        if left == "epsilon" or right == "epsilon":
            other = right if left == "epsilon" else left
            if other.startswith("phi"):
                return [other]
            return ["psi-" if other == "psi+" else "psi+"]
        if left.startswith("phi") and right.startswith("phi"):
            i, j = int(left[-1]), int(right[-1])
            g = lambda value: min(value % 5, 5 - value % 5)
            outputs = (
                ["1", "epsilon", "phi%d" % g(2*i)] if i == j else
                ["phi%d" % g(i-j), "phi%d" % g(i+j)])
            return sorted(set(outputs), key=_LABELS.index)
        if left.startswith("phi") or right.startswith("phi"):
            return ["psi+", "psi-"]
        return (
            ["1", "phi1", "phi2"] if left == right else
            ["epsilon", "phi1", "phi2"])
    return [
        [left, right, output, 1]
        for left in _LABELS for right in _LABELS
        for output in product(left, right)
    ]


def _validate_spec(spec):
    try:
        SPEC.validate_complete(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise OddMetaplecticSO5Rejected(
            "odd-metaplectic materializer emitted invalid spec@v3") from exc
    if (
            spec["ring"] != "odd-metaplectic-so5-fusion-ring" or
            spec["cat"] != "odd-metaplectic-so5-p2-r1-kappa1-lambda1" or
            spec["labels"] != list(_LABELS) or spec["unit"] != "1" or
            spec["N"] != _expected_fusion_rows() or
            len(spec["F"]) != 725 or len(spec["R"]) != 47 or
            spec["unrecognised"] or spec["multiplicity_free"] is not True or
            _sha256(CI.canonical_bytes(spec)) != _SPEC_SHA256):
        _reject("odd-metaplectic complete coordinate denominator changed")
    return spec


def construct_from_primary(parameter, primary_output):
    exact_parameter = validate_parameter(parameter)
    output = _copy_exact(primary_output)
    if (
            type(output) is not dict or
            set(output) != {
                "schema", "parameters", "spec", "coverage",
                "producer_checks"} or
            output["schema"] != PRIMARY_OUTPUT_SCHEMA or
            output["parameters"] != _PARAMETERS or
            output["coverage"] != _EXPECTED_COVERAGE or
            output["producer_checks"] != _EXPECTED_CHECKS):
        _reject("odd-metaplectic primary output contract changed")
    spec = _validate_spec(output["spec"])
    parameter_ref, _ = parameter_reference(exact_parameter)
    stratum_ref, _ = stratum_reference()
    ruleset_ref, _ = ruleset_reference()
    body = {
        "authority": "deterministic_complete_coordinate_materialization_no_verdict",
        "parameter": parameter_ref,
        "stratum": stratum_ref,
        "ruleset": ruleset_ref,
        "constructor_route": CONSTRUCTOR_ROUTE,
        "structural_checks": {
            **_EXPECTED_COVERAGE, **_EXPECTED_CHECKS,
            "solver_invoked": False,
            "verifier_invoked": False,
        },
        "spec": spec,
        "coordinate_closure": "complete-exact-nfr-materialized-unverified",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    construction = {
        "schema": CONSTRUCTION_SCHEMA,
        "construction_id": _content_id(
            _CONSTRUCTION_PREFIX, "CONSTRUCTION", body),
        "body": body,
    }
    return validate_construction(construction, parameter=exact_parameter)


def validate_construction(document, *, parameter=None):
    exact = _copy_exact(document)
    exact_parameter = validate_parameter(parameter)
    body = exact.get("body") if type(exact) is dict else None
    expected_structural = {
        **_EXPECTED_COVERAGE, **_EXPECTED_CHECKS,
        "solver_invoked": False, "verifier_invoked": False,
    }
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "construction_id", "body"} or
            exact.get("schema") != CONSTRUCTION_SCHEMA or
            exact["construction_id"] != _content_id(
                _CONSTRUCTION_PREFIX, "CONSTRUCTION", body) or
            type(body) is not dict or
            set(body) != {
                "authority", "parameter", "stratum", "ruleset",
                "constructor_route", "structural_checks", "spec",
                "coordinate_closure", "scientific_verdict", "authorities"} or
            body.get("authority") !=
                "deterministic_complete_coordinate_materialization_no_verdict" or
            body.get("parameter") != parameter_reference(exact_parameter)[0] or
            body.get("stratum") != stratum_reference()[0] or
            body.get("ruleset") != ruleset_reference()[0] or
            body.get("constructor_route") != CONSTRUCTOR_ROUTE or
            body.get("structural_checks") != expected_structural or
            body.get("coordinate_closure") !=
                "complete-exact-nfr-materialized-unverified" or
            body.get("scientific_verdict") != "NONE" or
            body.get("authorities") != dict(_FALSE_AUTHORITIES)):
        _reject("odd-metaplectic construction binding changed")
    _validate_spec(body["spec"])
    return exact


def construction_reference(construction, *, parameter):
    exact = validate_construction(construction, parameter=parameter)
    return _reference(exact, "construction_id", CONSTRUCTION_SCHEMA)
