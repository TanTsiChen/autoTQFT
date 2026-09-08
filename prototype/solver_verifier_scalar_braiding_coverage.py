"""Exact C8 coverage for all scalar R children over one frozen F parent.

This set certifier consumes one positive fusion-parent receipt and every
positive parent-dependent braided-child receipt.  It freshly replays the exact
hexagon count witness and proves that the distinct supplied R tables exhaust
that finite root set.  It never recomputes fusion or child validity and does
not compute the joint ``(F,R)`` equivalence quotient.
"""

import functools
import hashlib
import os
import subprocess
import tempfile

import jsonschema

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation as RUNTIME
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_empty_solution_domain as EMPTY_DOMAIN
import solver_verifier_solution_domain as DOMAIN
import theory_candidate as CANDIDATE


CANDIDATE_SCHEMA = (
    "scientific-scalar-braiding-coverage-candidate@v1-candidate")
CANDIDATE_AUTHORITY = (
    "untrusted_scalar_braiding_coverage_candidate_no_verdict_no_quotient_no_writer")
COVERAGE_DOMAIN_PROFILE = (
    "all-nondegenerate-scalar-hexagon-solutions-over-one-exact-f-parent@v1")
CANDIDATE_CANONICALIZER = "autotqft-exact-json@v1"
CANDIDATE_DIGEST_ALGORITHM = "sha256"

KERNEL_SCHEMA = "scientific-scalar-braiding-coverage-kernel@v1-candidate"
KERNEL_SCOPE = (
    "declared_scalar_r_solution_domain_over_one_f_parent_only_no_joint_quotient")
IMPLEMENTATION_SCHEMA = (
    "scientific-scalar-braiding-coverage-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_exact_scalar_r_family_c8_no_joint_quotient_no_writer")
PROPOSITION_PROFILE = (
    "exact-scalar-braiding-solution-family-over-one-f-parent-coverage@v1")
EMPTY_PROPOSITION_PROFILE = (
    "exact-scalar-braiding-empty-locus-over-one-f-parent@v1")
VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-scalar-hexagon-witness-and-point-set-replay@v1")
EMPTY_VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-scalar-hexagon-emptiness-witness-replay@v1")
PARENT_PROPOSITION_PROFILE = "fusion-category-validity@v1"
MEMBER_PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"

_ROUTES = {
    "trivial",
    "replayed_hexagon_witness",
    "replayed_hexagon_empty_witness",
}
_OUTCOMES = {
    "PROVED", "INPUT_INVALID", "UNRESOLVED", "IMPLEMENTATION_FAILURE",
}
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_scalar_braiding_coverage_candidate_v1_candidate.schema.json")

_COMPONENT_FILES = (
    "prototype/solver_verifier_scalar_braiding_coverage.py",
    "prototype/schemas/scientific_scalar_braiding_coverage_candidate_v1_candidate.schema.json",
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/solver_verifier_solution_domain.py",
    "prototype/schemas/scientific_solution_domain_family_input_v1_candidate.schema.json",
    "prototype/solver_verifier_empty_solution_domain.py",
    "prototype/schemas/scientific_empty_solution_domain_input_v1_candidate.schema.json",
    "prototype/solver_verifier_frozen_family.py",
    "prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_solver_request_v1_candidate.schema.json",
    "prototype/schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/exact_runtime_attestation.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/scientific_scalar_braiding_coverage_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/SparsePoly.jl",
    "prototype/jl/src/Presolve.jl",
    "prototype/jl/src/MSolveEngine.jl",
    "prototype/jl/src/Toric.jl",
    "prototype/jl/src/Solve.jl",
    "prototype/jl/src/Witness.jl",
    "prototype/jl/src/ChildCharts.jl",
)
_JULIA_SNAPSHOT_FILES = tuple(
    relative for relative in _COMPONENT_FILES
    if relative.startswith("prototype/jl/") and
    relative not in {
        "prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})


class ScalarBraidingCoverageRejected(ValueError):
    """The parent, R-family, witness, or C8 binding is invalid."""


class ScalarBraidingCoverageUnavailable(RuntimeError):
    """The pinned exact runtime needed by the C8 replay is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _validate_exact_json_bytes(raw, label):
    if not isinstance(raw, bytes):
        raise ScalarBraidingCoverageRejected(label + " bytes are not frozen")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarBraidingCoverageRejected(
            label + " bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarBraidingCoverageRejected(
            label + " bytes are not canonical exact JSON")
    return document


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _candidate_id(body):
    return "scalar-braiding-coverage-candidate-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-scalar-braiding-coverage-candidate@v1",
            CANDIDATE_SCHEMA,
            body,
        ]))


def _safe_logical_name(value):
    if (
            not isinstance(value, str) or not value or
            os.path.isabs(value) or "\\" in value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise ScalarBraidingCoverageRejected(
            "braiding coverage witness has an unsafe logical name")
    return value


def _normalized_coverage(coverage, proposal_count):
    if not isinstance(coverage, dict):
        raise ScalarBraidingCoverageRejected(
            "hexagon coverage candidate is not an exact object")
    permitted = {
        "dim", "vdim", "vdim_radical", "extracted", "certified",
        "trust", "method", "witness", "replay", "seconds", "f_k",
        "scope", "route",
    }
    if not set(coverage).issubset(permitted):
        raise ScalarBraidingCoverageRejected(
            "hexagon coverage candidate has unknown scientific fields")
    core = {
        key: _copy_exact(value)
        for key, value in coverage.items()
        if key not in {"seconds", "f_k"}
    }
    declared_scope = core.pop("scope", None)
    declared_route = core.pop("route", None)
    required = {"dim", "extracted", "certified", "trust", "method"}
    if not required.issubset(core):
        raise ScalarBraidingCoverageRejected(
            "hexagon coverage candidate omits its exact count claim")
    if (
            isinstance(core["extracted"], bool) or
            not isinstance(core["extracted"], int) or
            core["extracted"] != proposal_count or
            core["certified"] is not True or
            not isinstance(core["method"], str) or not core["method"]):
        raise ScalarBraidingCoverageRejected(
            "hexagon coverage count differs from the complete proposal family")
    witness = core.get("witness")
    if witness is None:
        if set(core) != {
                "dim", "vdim", "extracted", "certified", "trust", "method"}:
            raise ScalarBraidingCoverageRejected(
                "trivial hexagon coverage carries unsupported evidence")
        if (
                core["dim"] != 0 or core["vdim"] != 1 or
                core["extracted"] != 1 or core["trust"] != "theorem"):
            raise ScalarBraidingCoverageRejected(
                "unwitnessed hexagon coverage is not the trivial theorem")
        route = "trivial"
    else:
        if not isinstance(witness, dict) or set(witness) != {
                "file", "kind", "sha256"}:
            raise ScalarBraidingCoverageRejected(
                "hexagon coverage witness reference is malformed")
        _safe_logical_name(witness["file"])
        if witness["kind"] not in {"empty", "vdim"}:
            raise ScalarBraidingCoverageRejected(
                "hexagon coverage witness has an unsupported claim kind")
        digest = witness["sha256"]
        if (
                not isinstance(digest, str) or len(digest) != 64 or
                any(character not in "0123456789abcdef"
                    for character in digest)):
            raise ScalarBraidingCoverageRejected(
                "hexagon coverage witness digest is invalid")
        replay = core.get("replay")
        if (
                core["trust"] != "witnessed" or
                not isinstance(replay, dict) or
                replay.get("replayed") is not True or
                not isinstance(replay.get("checks"), dict)):
            raise ScalarBraidingCoverageRejected(
                "hexagon coverage lacks a positive exact witness replay")
        if proposal_count == 0:
            if (
                    core["dim"] != -1 or core.get("vdim") != 0 or
                    core["extracted"] != 0):
                raise ScalarBraidingCoverageRejected(
                    "an empty R locus requires an exact zero-point claim")
            route = "replayed_hexagon_empty_witness"
        else:
            if witness["kind"] != "vdim" or core["dim"] != 0:
                raise ScalarBraidingCoverageRejected(
                    "a nonempty R-family requires a zero-dimensional "
                    "distinct-point witness")
            route = "replayed_hexagon_witness"
    core["scope"] = (
        "empty_raw_hexagon_solution_locus_over_exact_f_parent"
        if route == "replayed_hexagon_empty_witness" else
        "all_raw_hexagon_solutions_over_exact_f_parent")
    core["route"] = route
    if declared_scope is not None and declared_scope != core["scope"]:
        raise ScalarBraidingCoverageRejected(
            "hexagon coverage scope changed")
    if declared_route is not None and declared_route != route:
        raise ScalarBraidingCoverageRejected(
            "hexagon coverage route changed")
    return route, core


def _witness_artifact_id(logical_name, digest):
    return "scalar-braiding-coverage-witness-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scalar-braiding-coverage-witness@v1",
            logical_name,
            digest,
        ]))


def validate_scalar_braiding_coverage_candidate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage structural contract failed") from exc
    if document["candidate_id"] != _candidate_id(document["body"]):
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage candidate identity is stale")
    body = document["body"]
    if body["authority"] != CANDIDATE_AUTHORITY:
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage authority changed")
    try:
        for field in (
                "solver_request", "fusion_parent_subject",
                "fusion_parent_receipt", "exact_coordinate_domain"):
            CONTRACT._validate_artifact_reference(body[field])
        for row in body["proposal_bindings"]:
            CONTRACT._validate_artifact_reference(row["proposal_artifact"])
        for row in body["witness_artifacts"]:
            CONTRACT._validate_artifact_reference(row["artifact"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage has an invalid artifact reference") from exc
    if (
            body["solver_request"]["artifact_schema"] !=
            CONTRACT.REQUEST_SCHEMA or
            body["fusion_parent_receipt"]["artifact_schema"] !=
            CONTRACT.RECEIPT_SCHEMA or
            body["coverage_domain_profile"] != COVERAGE_DOMAIN_PROFILE or
            body["member_proposition_profile"] !=
            MEMBER_PROPOSITION_PROFILE):
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage binds another proposition")
    proposals = body["proposal_bindings"]
    if [row["solver_index"] for row in proposals] != list(
            range(1, len(proposals) + 1)):
        raise ScalarBraidingCoverageRejected(
            "braiding proposal indices are not consecutive")
    proposal_ids = [
        row["proposal_artifact"]["artifact_id"] for row in proposals]
    if len(proposal_ids) != len(set(proposal_ids)):
        raise ScalarBraidingCoverageRejected(
            "braiding coverage candidate repeats a proposal")
    if any(
            row["proposal_artifact"]["artifact_schema"] !=
            body["presentation_profile"] for row in proposals):
        raise ScalarBraidingCoverageRejected(
            "braiding proposal profile changed")

    route, coverage = _normalized_coverage(body["coverage"], len(proposals))
    if (
            (route == "replayed_hexagon_empty_witness" and proposals) or
            (route != "replayed_hexagon_empty_witness" and not proposals)):
        raise ScalarBraidingCoverageRejected(
            "braiding coverage route and proposal cardinality differ")
    if route != body["coverage_route"] or coverage != body["coverage"]:
        raise ScalarBraidingCoverageRejected(
            "braiding coverage route or normalized proof changed")
    witness_rows = body["witness_artifacts"]
    if route == "trivial":
        if witness_rows:
            raise ScalarBraidingCoverageRejected(
                "trivial braiding coverage carries a witness artifact")
    else:
        if len(witness_rows) != 1:
            raise ScalarBraidingCoverageRejected(
                "witnessed braiding coverage lacks its one witness")
        witness = coverage["witness"]
        row = witness_rows[0]
        expected_id = _witness_artifact_id(
            witness["file"], witness["sha256"])
        if (
                row["logical_name"] != witness["file"] or
                row["witness_kind"] != witness["kind"] or
                row["artifact"]["artifact_id"] != expected_id or
                row["artifact"]["artifact_schema"] !=
                "exact-polynomial-witness@v1" or
                row["artifact"]["sha256"] != witness["sha256"] or
                row["artifact"]["media_type"] != "application/json"):
            raise ScalarBraidingCoverageRejected(
                "braiding witness manifest differs from its proof")
    return document


def _validated_parent_request(
        request, fusion_parent_subject, fusion_parent_receipt,
        expected_query_kind):
    try:
        CONTRACT.validate_solver_request(request)
        CONTRACT.validate_verification_receipt(fusion_parent_receipt)
        CONTRACT._validate_artifact_reference(fusion_parent_subject)
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarBraidingCoverageRejected(
            "braiding coverage requires exact request and parent bindings") from exc
    request_body = request["body"]
    parent_body = fusion_parent_receipt["body"]
    parent_receipt_reference = CONTRACT.document_reference(
        fusion_parent_receipt)
    expected_query_kinds = (
        {expected_query_kind} if isinstance(expected_query_kind, str) else
        set(expected_query_kind))
    if (
            request_body["query_kind"] not in expected_query_kinds or
            request_body["target_profile"] != MEMBER_PROPOSITION_PROFILE or
            request_body["exact_coordinate_domain"] !=
            fusion_parent_subject or
            {reference["artifact_id"] for reference in
             request_body["input_artifacts"]} != {
                 fusion_parent_subject["artifact_id"],
                 parent_receipt_reference["artifact_id"]} or
            parent_body["verification_scope"] !=
            "one_closed_presentation" or
            parent_body["proposition_profile"] !=
            PARENT_PROPOSITION_PROFILE or
            parent_body["subject"] != fusion_parent_subject or
            parent_body["outcome"] != "PROVED"):
        raise ScalarBraidingCoverageRejected(
            "braiding request does not name exactly one proved fusion parent")
    return request_body, parent_receipt_reference


def build_scalar_braiding_coverage_candidate(
        request, fusion_parent_subject, fusion_parent_receipt,
        proposal_references_in_solver_order, hexagon_coverage,
        witness_bytes_by_logical_name):
    """Freeze one untrusted nonempty per-F R-family coverage candidate."""
    request_body, parent_receipt_reference = _validated_parent_request(
        request, fusion_parent_subject, fusion_parent_receipt,
        "enumerate_declared_finite_solution_domain")
    if not isinstance(proposal_references_in_solver_order, (list, tuple)) or (
            not proposal_references_in_solver_order):
        raise ScalarBraidingCoverageRejected(
            "positive R-family coverage requires materialized children")
    proposals = []
    for index, reference in enumerate(
            proposal_references_in_solver_order, 1):
        try:
            CONTRACT._validate_artifact_reference(reference)
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarBraidingCoverageRejected(
                "braiding proposal reference is invalid") from exc
        proposals.append({
            "solver_index": index,
            "proposal_artifact": _copy_exact(reference),
        })
    route, coverage = _normalized_coverage(
        hexagon_coverage, len(proposals))
    if not isinstance(witness_bytes_by_logical_name, dict):
        raise ScalarBraidingCoverageRejected(
            "braiding coverage requires an exact witness byte map")
    expected_names = (
        set() if route == "trivial" else {coverage["witness"]["file"]})
    if set(witness_bytes_by_logical_name) != expected_names:
        raise ScalarBraidingCoverageRejected(
            "braiding witness byte map differs from its exact proof")
    witness_rows = []
    if route != "trivial":
        witness = coverage["witness"]
        logical_name = witness["file"]
        raw = witness_bytes_by_logical_name[logical_name]
        _validate_exact_json_bytes(raw, "braiding coverage witness")
        if _sha256(raw) != witness["sha256"]:
            raise ScalarBraidingCoverageRejected(
                "braiding witness bytes differ from their proof reference")
        witness_rows.append({
            "logical_name": logical_name,
            "witness_kind": witness["kind"],
            "artifact": CONTRACT.artifact_reference(
                _witness_artifact_id(logical_name, witness["sha256"]),
                "exact-polynomial-witness@v1", raw),
        })
    body = {
        "authority": CANDIDATE_AUTHORITY,
        "solver_request": CONTRACT.document_reference(request),
        "fusion_parent_subject": _copy_exact(fusion_parent_subject),
        "fusion_parent_receipt": parent_receipt_reference,
        "exact_coordinate_domain": _copy_exact(
            request_body["exact_coordinate_domain"]),
        "presentation_profile": request_body["presentation_profile"],
        "member_proposition_profile": request_body["target_profile"],
        "solver_route_profile": request_body["solver_route_profile"],
        "coverage_domain_profile": COVERAGE_DOMAIN_PROFILE,
        "coverage_route": route,
        "proposal_bindings": proposals,
        "coverage": coverage,
        "witness_artifacts": witness_rows,
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": CANDIDATE_SCHEMA,
        "canonicalizer": CANDIDATE_CANONICALIZER,
        "digest_algorithm": CANDIDATE_DIGEST_ALGORITHM,
        "candidate_id": _candidate_id(body),
        "body": body,
    }
    return validate_scalar_braiding_coverage_candidate(document)


def build_scalar_braiding_empty_candidate(
        request, fusion_parent_subject, fusion_parent_receipt,
        hexagon_coverage, witness_bytes_by_logical_name):
    """Freeze an untrusted exact claim that one proved F parent has no R child."""
    request_body, parent_receipt_reference = _validated_parent_request(
        request, fusion_parent_subject, fusion_parent_receipt,
        {
            "propose_empty_domain_certificate",
            "enumerate_declared_finite_solution_domain",
        })
    expected_route = (
        "exact-scalar-hexagon-emptiness@v1"
        if request_body["query_kind"] == "propose_empty_domain_certificate"
        else "scalar-hexagon-enumeration-normal-return-batch@v1")
    if (
            request_body["solver_route_profile"] != expected_route or
            request_body["equivalence_profile"] != "joint-fr-equivalence@v1"):
        raise ScalarBraidingCoverageRejected(
            "empty R-locus request changed its exact route or equivalence scope")
    route, coverage = _normalized_coverage(hexagon_coverage, 0)
    if route != "replayed_hexagon_empty_witness":
        raise ScalarBraidingCoverageRejected(
            "empty R-locus coverage requires a replayed exact emptiness witness")
    if not isinstance(witness_bytes_by_logical_name, dict):
        raise ScalarBraidingCoverageRejected(
            "empty R-locus coverage requires an exact witness byte map")
    witness = coverage["witness"]
    logical_name = witness["file"]
    if set(witness_bytes_by_logical_name) != {logical_name}:
        raise ScalarBraidingCoverageRejected(
            "empty R-locus witness byte map differs from its exact proof")
    raw = witness_bytes_by_logical_name[logical_name]
    _validate_exact_json_bytes(raw, "empty R-locus witness")
    if _sha256(raw) != witness["sha256"]:
        raise ScalarBraidingCoverageRejected(
            "empty R-locus witness bytes differ from their proof reference")
    witness_rows = [{
        "logical_name": logical_name,
        "witness_kind": witness["kind"],
        "artifact": CONTRACT.artifact_reference(
            _witness_artifact_id(logical_name, witness["sha256"]),
            "exact-polynomial-witness@v1", raw),
    }]
    body = {
        "authority": CANDIDATE_AUTHORITY,
        "solver_request": CONTRACT.document_reference(request),
        "fusion_parent_subject": _copy_exact(fusion_parent_subject),
        "fusion_parent_receipt": parent_receipt_reference,
        "exact_coordinate_domain": _copy_exact(
            request_body["exact_coordinate_domain"]),
        "presentation_profile": request_body["presentation_profile"],
        "member_proposition_profile": request_body["target_profile"],
        "solver_route_profile": request_body["solver_route_profile"],
        "coverage_domain_profile": COVERAGE_DOMAIN_PROFILE,
        "coverage_route": route,
        "proposal_bindings": [],
        "coverage": coverage,
        "witness_artifacts": witness_rows,
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": CANDIDATE_SCHEMA,
        "canonicalizer": CANDIDATE_CANONICALIZER,
        "digest_algorithm": CANDIDATE_DIGEST_ALGORITHM,
        "candidate_id": _candidate_id(body),
        "body": body,
    }
    return validate_scalar_braiding_coverage_candidate(document)


def loads_exact_scalar_braiding_coverage_candidate(raw_bytes):
    document = _validate_exact_json_bytes(
        raw_bytes, "braiding coverage candidate")
    return validate_scalar_braiding_coverage_candidate(document)


def candidate_reference(candidate):
    validate_scalar_braiding_coverage_candidate(candidate)
    raw = CI.canonical_bytes(candidate)
    return CONTRACT.artifact_reference(
        candidate["candidate_id"], CANDIDATE_SCHEMA, raw)


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-scalar-braiding-coverage-component@v1",
        relative,
        _sha256(raw),
    ]))
    suffix = relative.rsplit(".", 1)[-1]
    artifact_schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and (
                "/schemas/" in relative or
                relative.endswith(".schema.json"))) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else
        "implementation-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    return CONTRACT.artifact_reference(
        "scalar-braiding-coverage-component-sha256-" + logical_digest,
        artifact_schema, raw, media_type=media_type)


def _implementation_snapshot():
    raw_by_file = {}
    rows = []
    for relative in _COMPONENT_FILES:
        raw = open(os.path.join(_REPO, relative), "rb").read()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "fresh-exact-per-f-scalar-hexagon-domain-cover-or-empty@v1"),
        "fusion_parent_receipt_consumed": True,
        "braided_child_receipts_consumed_when_nonempty": True,
        "fusion_validity_recomputed": False,
        "braided_child_validity_recomputed": False,
        "components": rows,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_coverage_authority": True,
        "exact_equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_id = (
        "scalar-braiding-coverage-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-scalar-braiding-coverage-implementation@v1", body])))
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CANDIDATE_CANONICALIZER,
        "digest_algorithm": CANDIDATE_DIGEST_ALGORITHM,
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, closure, raw_by_file


def _scrubbed_environment(environment, implementation_snapshot):
    clean = dict(os.environ if environment is None else environment)
    registry_raw = implementation_snapshot[
        "prototype/theory_boundary_registry.json"]
    registry = CANDIDATE._load_json_bytes(
        registry_raw, "theory boundary registry", allow_float=False)
    theory_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    for key in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | theory_controls | {
            "KB_DIR"}:
        clean.pop(key, None)
    return clean


def _implementation_failure(detail):
    return {
        "schema": KERNEL_SCHEMA,
        "scope": KERNEL_SCOPE,
        "coverage_route": "UNKNOWN",
        "outcome": "IMPLEMENTATION_FAILURE",
        "detail": detail,
        "checks": {"process_result_available": False},
        "contract": {"outcome": "IMPLEMENTATION_FAILURE", "detail": detail},
        "coverage": None,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "fusion_validity_recomputed": False,
        "braided_child_validity_recomputed": False,
        "solution_family_coverage_replayed": False,
        "exact_equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def _run_kernel(
        parent_raw, candidate_raw, proposal_raw_in_order,
        witness_bytes_by_logical_name, runtime_attestation, *,
        implementation_snapshot, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _implementation_failure(
            "the pinned exact scalar braiding C8 runtime is unavailable")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-scalar-braiding-c8-") as temporary:
        parent_path = os.path.join(temporary, "fusion-parent.spec.json")
        candidate_path = os.path.join(temporary, "coverage-candidate.json")
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "coverage-kernel.json")
        proposal_root = os.path.join(temporary, "proposals")
        witness_root = os.path.join(temporary, "witnesses")
        os.makedirs(proposal_root)
        os.makedirs(witness_root)
        for path, raw in (
                (parent_path, parent_raw),
                (candidate_path, candidate_raw),
                (runtime_path, CI.canonical_bytes(runtime_attestation))):
            with open(path, "xb") as handle:
                handle.write(raw)
        for index, raw in enumerate(proposal_raw_in_order, 1):
            with open(os.path.join(
                    proposal_root,
                    "proposal-%06d.json" % index), "xb") as handle:
                handle.write(raw)
        for logical_name, raw in witness_bytes_by_logical_name.items():
            path = os.path.join(witness_root, *logical_name.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "xb") as handle:
                handle.write(raw)
        snapshot_root = os.path.join(temporary, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        driver = os.path.join(
            snapshot_root, "scientific_scalar_braiding_coverage_driver.jl")
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    driver,
                    parent_path,
                    candidate_path,
                    proposal_root,
                    witness_root,
                    runtime_path,
                    output_path,
                ],
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=(
                    None if environment.get(
                        "AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                    else subprocess.DEVNULL),
            )
        except OSError:
            return _implementation_failure(
                "the exact scalar braiding C8 process could not start")
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return _implementation_failure(
                "the exact scalar braiding C8 process did not emit a result")
        raw = open(output_path, "rb").read()
        try:
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return _implementation_failure(
                "the exact scalar braiding C8 result was not exact JSON")


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
        raise ScalarBraidingCoverageRejected(
            label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise ScalarBraidingCoverageRejected(
            label + " kernel outcome is unknown")
    if not isinstance(stage["detail"], str) or not stage["detail"]:
        raise ScalarBraidingCoverageRejected(
            label + " kernel detail is absent")


def validate_scalar_braiding_coverage_kernel(kernel, expected_route):
    required = {
        "schema", "scope", "coverage_route", "outcome", "detail", "checks",
        "contract", "coverage", "unknown_coordinates_selected",
        "solver_invoked", "heuristic_pruning_used",
        "fusion_validity_recomputed", "braided_child_validity_recomputed",
        "solution_family_coverage_replayed", "exact_equivalence_computed",
        "global_quotient_computed", "category_identity_computed",
        "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage kernel fields changed")
    if kernel["schema"] != KERNEL_SCHEMA or kernel["scope"] != KERNEL_SCOPE:
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage kernel scope changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage detail is absent")
    if (
            not isinstance(kernel["checks"], dict) or not kernel["checks"] or
            any(not isinstance(key, str) or not isinstance(value, bool)
                for key, value in kernel["checks"].items())):
        raise ScalarBraidingCoverageRejected(
            "scalar braiding coverage checks are not exact booleans")
    for field in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "fusion_validity_recomputed",
            "braided_child_validity_recomputed", "exact_equivalence_computed",
            "global_quotient_computed", "category_identity_computed",
            "writer_invoked"):
        if kernel[field] is not False:
            raise ScalarBraidingCoverageRejected(
                "scalar braiding coverage crossed authority at " + field)
    _validate_stage(kernel["contract"], "contract")
    if kernel["contract"]["outcome"] != "PROVED":
        if (
                kernel["coverage"] is not None or
                kernel["outcome"] != kernel["contract"]["outcome"] or
                kernel["coverage_route"] != "UNKNOWN" or
                kernel["solution_family_coverage_replayed"] is not False):
            raise ScalarBraidingCoverageRejected(
                "braiding C8 continued after contract failure")
        return kernel
    if kernel["coverage"] is None:
        raise ScalarBraidingCoverageRejected(
            "braiding C8 kernel omitted its coverage stage")
    _validate_stage(kernel["coverage"], "coverage")
    if (
            kernel["coverage"]["outcome"] != kernel["outcome"] or
            kernel["coverage_route"] != expected_route):
        raise ScalarBraidingCoverageRejected(
            "braiding C8 result differs from its selected route")
    if kernel["outcome"] == "PROVED":
        if (
                any(value is not True for value in kernel["checks"].values()) or
                kernel["solution_family_coverage_replayed"] is not True):
            raise ScalarBraidingCoverageRejected(
                "positive braiding C8 lacks a complete exact replay")
    elif kernel["solution_family_coverage_replayed"] is not False:
        raise ScalarBraidingCoverageRejected(
            "non-positive braiding C8 claims family coverage")
    return kernel


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return CONTRACT.artifact_reference(
        "scalar-braiding-coverage-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise ScalarBraidingCoverageRejected(
            "braiding C8 artifact collision has unequal bytes")
    store[artifact_id] = raw


class ScalarBraidingCoverageExecution:
    """Process-local per-F R-family receipt and exact evidence closure."""

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt_raw, artifact_bytes):
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("scalar braiding coverage executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("scalar braiding coverage executions are process-local")

    def __copy__(self):
        raise TypeError("scalar braiding coverage executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("scalar braiding coverage executions cannot be copied")

    @property
    def receipt(self):
        return CONTRACT.loads_exact_document(self._receipt_raw)

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise ScalarBraidingCoverageRejected(
                "artifact is outside this braiding C8 execution") from exc


def execute_scalar_braiding_solution_family_coverage(
        resolved_input, *, witness_bytes_by_logical_name, environment=None):
    """Replay one nonempty per-F R-family count without a joint quotient."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainFamilyInput):
        raise ScalarBraidingCoverageRejected(
            "braiding C8 requires a resolved solution-domain input")
    if resolved_input.c8_replay_readiness != DOMAIN.READY:
        raise ScalarBraidingCoverageRejected(
            "braiding C8 cannot use nonterminal child dispositions")
    input_document = resolved_input.document
    input_body = input_document["body"]
    candidate_reference_in_input = input_body[
        "coverage_certificate_candidate"]
    if candidate_reference_in_input["artifact_schema"] != CANDIDATE_SCHEMA:
        raise ScalarBraidingCoverageRejected(
            "solution-domain input selected another coverage profile")
    candidate_raw = resolved_input.artifact_bytes(
        candidate_reference_in_input["artifact_id"])
    candidate = loads_exact_scalar_braiding_coverage_candidate(candidate_raw)
    if candidate_reference(candidate) != candidate_reference_in_input:
        raise ScalarBraidingCoverageRejected(
            "resolved braiding coverage candidate differs from the C8 input")

    request_raw = resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"])
    bundle_raw = resolved_input.artifact_bytes(
        input_body["solver_proposal_bundle"]["artifact_id"])
    try:
        request = CONTRACT.loads_exact_document(request_raw)
        bundle = CONTRACT.loads_exact_document(
            bundle_raw, linked_request=request)
    except (TypeError, ValueError) as exc:
        raise ScalarBraidingCoverageRejected(
            "resolved braiding request or bundle is invalid") from exc
    candidate_body = candidate["body"]
    request_body = request["body"]
    if (
            candidate_body["solver_request"] !=
            CONTRACT.document_reference(request) or
            candidate_body["exact_coordinate_domain"] !=
            request_body["exact_coordinate_domain"] or
            candidate_body["presentation_profile"] !=
            request_body["presentation_profile"] or
            candidate_body["member_proposition_profile"] !=
            request_body["target_profile"] or
            input_body["member_proposition_profile"] !=
            MEMBER_PROPOSITION_PROFILE):
        raise ScalarBraidingCoverageRejected(
            "braiding coverage differs from the declared solver proposition")
    bundle_proposals = {
        row["proposal_artifact"]["artifact_id"]: row["proposal_artifact"]
        for row in bundle["body"]["proposals"]}
    candidate_proposals = {
        row["proposal_artifact"]["artifact_id"]: row["proposal_artifact"]
        for row in candidate_body["proposal_bindings"]}
    if candidate_proposals != bundle_proposals:
        raise ScalarBraidingCoverageRejected(
            "braiding coverage proposal set differs from the lossless bundle")
    if any(
            row["outcome"] != "PROVED"
            for row in input_body["proposal_dispositions"]):
        raise ScalarBraidingCoverageRejected(
            "every counted R point requires a positive braided-child receipt")

    parent_reference = candidate_body["fusion_parent_subject"]
    parent_receipt_reference = candidate_body["fusion_parent_receipt"]
    parent_raw = resolved_input.artifact_bytes(parent_reference["artifact_id"])
    parent_receipt_raw = resolved_input.artifact_bytes(
        parent_receipt_reference["artifact_id"])
    try:
        parent_receipt = CONTRACT.loads_exact_document(parent_receipt_raw)
    except (TypeError, ValueError) as exc:
        raise ScalarBraidingCoverageRejected(
            "resolved fusion-parent receipt is invalid") from exc
    parent_body = parent_receipt["body"]
    if (
            CONTRACT.document_reference(parent_receipt) !=
            parent_receipt_reference or
            parent_body["subject"] != parent_reference or
            parent_body["proposition_profile"] !=
            PARENT_PROPOSITION_PROFILE or
            parent_body["outcome"] != "PROVED"):
        raise ScalarBraidingCoverageRejected(
            "braiding C8 fusion-parent dependency changed")
    _validate_exact_json_bytes(parent_raw, "resolved fusion parent")

    dispositions_by_id = {
        row["proposal_artifact"]["artifact_id"]: row
        for row in input_body["proposal_dispositions"]}
    for proposal_id in candidate_proposals:
        row = dispositions_by_id[proposal_id]
        receipt_raw = resolved_input.artifact_bytes(row["object_receipt_id"])
        child_receipt = CONTRACT.loads_exact_document(receipt_raw)
        child_body = child_receipt["body"]
        if (
                child_body["verifier_role"] != "dependent_exact" or
                child_body["proposition_profile"] !=
                MEMBER_PROPOSITION_PROFILE or
                child_body["parent_receipt_ids"] !=
                [parent_receipt["receipt_id"]] or
                child_body["outcome"] != "PROVED"):
            raise ScalarBraidingCoverageRejected(
                "one R child is detached from the exact fusion parent")

    if not isinstance(witness_bytes_by_logical_name, dict):
        raise ScalarBraidingCoverageRejected(
            "braiding C8 requires an exact witness byte map")
    witness_rows = candidate_body["witness_artifacts"]
    if set(witness_bytes_by_logical_name) != {
            row["logical_name"] for row in witness_rows}:
        raise ScalarBraidingCoverageRejected(
            "resolved braiding witness map differs from the candidate")
    witness_bytes_by_id = {}
    for row in witness_rows:
        raw = witness_bytes_by_logical_name[row["logical_name"]]
        _validate_exact_json_bytes(raw, "resolved braiding witness")
        reference = row["artifact"]
        if CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            raise ScalarBraidingCoverageRejected(
                "resolved braiding witness bytes differ from their artifact")
        witness_bytes_by_id[reference["artifact_id"]] = raw

    proposal_raw_in_order = [
        resolved_input.artifact_bytes(
            row["proposal_artifact"]["artifact_id"])
        for row in candidate_body["proposal_bindings"]]
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = _scrubbed_environment(
        environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "scalar_braiding_solution_family_coverage_replay_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise ScalarBraidingCoverageUnavailable(
            "the pinned exact braiding C8 runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        parent_raw, candidate_raw, proposal_raw_in_order,
        witness_bytes_by_logical_name, runtime,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment)
    validate_scalar_braiding_coverage_kernel(
        kernel, candidate_body["coverage_route"])
    kernel_reference, kernel_raw = _kernel_reference(kernel)

    input_raw = CI.canonical_bytes(input_document)
    input_reference = CONTRACT.artifact_reference(
        input_document["input_id"], DOMAIN.SCHEMA, input_raw)
    binding_evidence = [
        input_reference,
        input_body["solver_request"],
        input_body["solver_proposal_bundle"],
        input_body["frozen_positive_family"],
        candidate_reference_in_input,
        parent_reference,
        parent_receipt_reference,
        *[row["proposal_artifact"]
          for row in input_body["proposal_dispositions"]],
        *[row["object_receipt"]
          for row in input_body["proposal_dispositions"]],
    ]
    unique_binding = {}
    for reference in binding_evidence:
        artifact_id = reference["artifact_id"]
        prior = unique_binding.get(artifact_id)
        if prior is not None and prior != reference:
            raise ScalarBraidingCoverageRejected(
                "braiding C8 binding has an unequal identity collision")
        unique_binding[artifact_id] = reference
    binding_evidence = sorted(
        unique_binding.values(),
        key=lambda reference: reference["artifact_id"])
    c8_evidence = sorted(
        [kernel_reference, *[row["artifact"] for row in witness_rows]],
        key=lambda reference: reference["artifact_id"])
    predicate_plan = [
        {
            "predicate_id": "parent_and_child_family_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-f-parent-r-bundle-and-dependent-child-binding@v1"),
        },
        {
            "predicate_id": "braiding_solution_family_coverage",
            "cost_class": "C8_set_claims",
            "depends_on": ["parent_and_child_family_binding"],
            "proposition": PROPOSITION_PROFILE,
        },
    ]
    execution_trace = [{
        "predicate_id": "parent_and_child_family_binding",
        "outcome": kernel["contract"]["outcome"],
        "evidence_artifacts": binding_evidence,
    }]
    if kernel["contract"]["outcome"] == "PROVED":
        execution_trace.append({
            "predicate_id": "braiding_solution_family_coverage",
            "outcome": kernel["outcome"],
            "evidence_artifacts": c8_evidence,
        })
    parent_receipt_ids = sorted({
        parent_receipt["receipt_id"],
        *[row["object_receipt_id"]
          for row in input_body["proposal_dispositions"]],
    })
    receipt = CONTRACT.build_set_certificate_receipt(
        verification_scope="declared_solution_family",
        subject=input_reference,
        proposition_profile=PROPOSITION_PROFILE,
        verification_route_profile=VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=kernel["outcome"],
        fresh_process=True)

    artifacts = {}
    _put_artifact(artifacts, input_reference["artifact_id"], input_raw)
    for artifact_id in resolved_input.artifact_ids:
        _put_artifact(
            artifacts, artifact_id,
            resolved_input.artifact_bytes(artifact_id))
    for artifact_id, raw in witness_bytes_by_id.items():
        _put_artifact(artifacts, artifact_id, raw)
    _put_artifact(artifacts, runtime_reference["artifact_id"], runtime_raw)
    _put_artifact(
        artifacts, implementation_reference["artifact_id"],
        implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"]["artifact_id"],
            implementation_snapshot[row["logical_name"]])
    _put_artifact(artifacts, kernel_reference["artifact_id"], kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    receipt_reference = CONTRACT.document_reference(receipt)
    _put_artifact(artifacts, receipt_reference["artifact_id"], receipt_raw)
    return ScalarBraidingCoverageExecution(receipt_raw, artifacts)


def execute_scalar_braiding_empty_locus(
        request_or_resolved_input, bundle=None, parent_execution=None,
        candidate=None, *, witness_bytes_by_logical_name, environment=None):
    """Replay exact absence of every scalar R child over one proved F parent.

    This endpoint deliberately has no frozen positive-family input.  An empty
    locus is a C8 theorem over the complete hexagon coordinate domain, not a
    degenerate instance of a nonempty family and not a quotient claim.
    """
    resolved_empty_input = (
        request_or_resolved_input
        if isinstance(
            request_or_resolved_input,
            EMPTY_DOMAIN.ResolvedEmptySolutionDomainInput)
        else None)
    if resolved_empty_input is not None:
        if bundle is not None or parent_execution is not None or candidate is not None:
            raise ScalarBraidingCoverageRejected(
                "resolved empty-domain replay forbids parallel legacy inputs")
        empty_input = resolved_empty_input.document
        empty_body = empty_input["body"]
        try:
            request = CONTRACT.loads_exact_document(
                resolved_empty_input.artifact_bytes(
                    empty_body["solver_request"]["artifact_id"]))
            bundle = CONTRACT.loads_exact_document(
                resolved_empty_input.artifact_bytes(
                    empty_body["solver_proposal_bundle"]["artifact_id"]),
                linked_request=request)
            candidate_raw = resolved_empty_input.artifact_bytes(
                empty_body["coverage_certificate_candidate"]["artifact_id"])
            candidate = loads_exact_scalar_braiding_coverage_candidate(
                candidate_raw)
            parent_reference = empty_body["fusion_parent_subject"]
            parent_raw = resolved_empty_input.artifact_bytes(
                parent_reference["artifact_id"])
            parent_receipt_reference = empty_body["fusion_parent_receipt"]
            parent_receipt_raw = resolved_empty_input.artifact_bytes(
                parent_receipt_reference["artifact_id"])
            parent_receipt = CONTRACT.loads_exact_document(parent_receipt_raw)
        except (KeyError, TypeError, ValueError) as exc:
            raise ScalarBraidingCoverageRejected(
                "resolved empty-domain input is not exactly closed") from exc
        input_raw = CI.canonical_bytes(empty_input)
        subject_reference = CONTRACT.artifact_reference(
            empty_input["input_id"], EMPTY_DOMAIN.SCHEMA, input_raw)
        compatibility_mode = False
    else:
        request = request_or_resolved_input
        try:
            (
                parent_receipt, parent_receipt_reference, _parent_receipt_raw,
                parent_reference, parent_raw,
            ) = CHILD._validate_parent_execution(parent_execution)
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarBraidingCoverageRejected(
                "empty R-locus replay requires a positive fusion-parent execution") \
                from exc
        try:
            CONTRACT.validate_solver_request(request)
            CONTRACT.validate_solver_proposal_bundle(bundle, request)
            validate_scalar_braiding_coverage_candidate(candidate)
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarBraidingCoverageRejected(
                "empty R-locus request, bundle, or candidate is invalid") from exc
        candidate_raw = CI.canonical_bytes(candidate)
        empty_input = None
        input_raw = None
        subject_reference = None
        compatibility_mode = True
    expected_query = (
        "propose_empty_domain_certificate" if compatibility_mode else
        "enumerate_declared_finite_solution_domain")
    request_body, expected_parent_receipt_reference = (
        _validated_parent_request(
            request, parent_reference, parent_receipt, expected_query))
    candidate_body = candidate["body"]
    candidate_ref = candidate_reference(candidate)
    request_raw = CI.canonical_bytes(request)
    request_ref = CONTRACT.document_reference(request)
    bundle_raw = CI.canonical_bytes(bundle)
    bundle_ref = CONTRACT.artifact_reference(
        bundle["bundle_id"], CONTRACT.BUNDLE_SCHEMA, bundle_raw)
    expected_certificates = ([{
        "certificate_kind": "empty_locus", "artifact": candidate_ref,
        "scientific_authority": False,
    }] if compatibility_mode else [])
    if (
            request_body["query_kind"] != expected_query or
            bundle["body"]["proposals"] or
            bundle["body"]["certificate_candidates"] !=
            expected_certificates or
            bundle["body"]["execution_outcome"] != "COMPLETED" or
            bundle["body"]["materialization_accounting"][
                "all_raw_candidate_dispositions_accounted"] is not True or
            candidate_body["solver_request"] != request_ref or
            candidate_body["fusion_parent_subject"] != parent_reference or
            candidate_body["fusion_parent_receipt"] !=
            expected_parent_receipt_reference or
            candidate_body["exact_coordinate_domain"] != parent_reference or
            candidate_body["coverage_route"] !=
            "replayed_hexagon_empty_witness" or
            candidate_body["proposal_bindings"]):
        raise ScalarBraidingCoverageRejected(
            "empty R-locus bindings do not close one exact parent domain")
    if not compatibility_mode and (
            empty_body["coverage_candidate_binding"] !=
                EMPTY_DOMAIN.POST_ARCHIVE_CANDIDATE or
            empty_body["solver_request"] != request_ref or
            empty_body["solver_proposal_bundle"] != bundle_ref or
            empty_body["coverage_certificate_candidate"] != candidate_ref or
            empty_body["fusion_parent_subject"] != parent_reference or
            empty_body["fusion_parent_receipt"] != parent_receipt_reference):
        raise ScalarBraidingCoverageRejected(
            "post-archive empty-domain manifest changed one exact dependency")

    if not isinstance(witness_bytes_by_logical_name, dict):
        raise ScalarBraidingCoverageRejected(
            "empty R-locus replay requires an exact witness byte map")
    witness_rows = candidate_body["witness_artifacts"]
    if set(witness_bytes_by_logical_name) != {
            row["logical_name"] for row in witness_rows}:
        raise ScalarBraidingCoverageRejected(
            "empty R-locus witness map differs from the candidate")
    witness_bytes_by_id = {}
    for row in witness_rows:
        raw = witness_bytes_by_logical_name[row["logical_name"]]
        _validate_exact_json_bytes(raw, "resolved empty R-locus witness")
        reference = row["artifact"]
        if CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            raise ScalarBraidingCoverageRejected(
                "empty R-locus witness bytes differ from their artifact")
        witness_bytes_by_id[reference["artifact_id"]] = raw

    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = _scrubbed_environment(
        environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "scalar_braiding_solution_family_coverage_replay_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise ScalarBraidingCoverageUnavailable(
            "the pinned exact empty R-locus runtime could not be attested") \
            from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        parent_raw, candidate_raw, [], witness_bytes_by_logical_name, runtime,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment)
    validate_scalar_braiding_coverage_kernel(
        kernel, "replayed_hexagon_empty_witness")
    kernel_reference, kernel_raw = _kernel_reference(kernel)

    binding_evidence = sorted(
        ([subject_reference] if subject_reference is not None else []) + [
            request_ref, bundle_ref, candidate_ref, parent_reference,
            parent_receipt_reference,
        ],
        key=lambda reference: reference["artifact_id"])
    c8_evidence = sorted(
        [kernel_reference, *[row["artifact"] for row in witness_rows]],
        key=lambda reference: reference["artifact_id"])
    predicate_plan = [
        {
            "predicate_id": "empty_domain_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-f-parent-empty-query-bundle-and-witness-binding@v1"),
        },
        {
            "predicate_id": "braiding_empty_locus",
            "cost_class": "C8_set_claims",
            "depends_on": ["empty_domain_binding"],
            "proposition": EMPTY_PROPOSITION_PROFILE,
        },
    ]
    execution_trace = [{
        "predicate_id": "empty_domain_binding",
        "outcome": kernel["contract"]["outcome"],
        "evidence_artifacts": binding_evidence,
    }]
    if kernel["contract"]["outcome"] == "PROVED":
        execution_trace.append({
            "predicate_id": "braiding_empty_locus",
            "outcome": kernel["outcome"],
            "evidence_artifacts": c8_evidence,
        })
    receipt = CONTRACT.build_set_certificate_receipt(
        verification_scope="declared_empty_locus",
        subject=bundle_ref if compatibility_mode else subject_reference,
        proposition_profile=EMPTY_PROPOSITION_PROFILE,
        verification_route_profile=EMPTY_VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        parent_receipt_ids=[parent_receipt["receipt_id"]],
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=kernel["outcome"],
        fresh_process=True)

    artifacts = {}
    if compatibility_mode:
        for artifact_id in parent_execution.artifact_ids:
            _put_artifact(
                artifacts, artifact_id,
                parent_execution.artifact_bytes(artifact_id))
    else:
        _put_artifact(artifacts, subject_reference["artifact_id"], input_raw)
        for artifact_id in resolved_empty_input.artifact_ids:
            _put_artifact(
                artifacts, artifact_id,
                resolved_empty_input.artifact_bytes(artifact_id))
    for reference, raw in (
            (request_ref, request_raw),
            (bundle_ref, bundle_raw),
            (candidate_ref, candidate_raw),
            (runtime_reference, runtime_raw),
            (implementation_reference, implementation_raw),
            (kernel_reference, kernel_raw)):
        _put_artifact(artifacts, reference["artifact_id"], raw)
    for artifact_id, raw in witness_bytes_by_id.items():
        _put_artifact(artifacts, artifact_id, raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"]["artifact_id"],
            implementation_snapshot[row["logical_name"]])
    receipt_raw = CI.canonical_bytes(receipt)
    receipt_reference = CONTRACT.document_reference(receipt)
    _put_artifact(artifacts, receipt_reference["artifact_id"], receipt_raw)
    return ScalarBraidingCoverageExecution(receipt_raw, artifacts)
