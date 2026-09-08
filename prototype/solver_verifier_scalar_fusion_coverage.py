"""Profile-specific exact C8 executor for scalar fusion-family coverage.

This module is the first real set-certifier endpoint under ADR 0039.  It
accepts only a resolved declared-domain input, consumes every object receipt
without replaying object validity, and freshly replays one of the existing
exact scalar Pentagon coverage certificates.  Coverage of the presentation
family is the only proposition.  Exact equivalence, a global quotient,
category identity, admission, writing, and product activation remain separate.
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
import solver_verifier_contract as CONTRACT
import solver_verifier_solution_domain as DOMAIN
import theory_candidate as CANDIDATE


CANDIDATE_SCHEMA = (
    "scientific-scalar-fusion-coverage-candidate@v1-candidate")
CANDIDATE_AUTHORITY = (
    "untrusted_scalar_fusion_coverage_candidate_no_verdict_no_quotient_no_writer")
COVERAGE_DOMAIN_PROFILE = (
    "all-nondegenerate-scalar-pentagon-solutions-mod-gauge@v1")
CANDIDATE_CANONICALIZER = "autotqft-exact-json@v1"
CANDIDATE_DIGEST_ALGORITHM = "sha256"

KERNEL_SCHEMA = (
    "scientific-scalar-fusion-coverage-kernel@v1-candidate")
KERNEL_SCOPE = (
    "declared_scalar_fusion_solution_family_coverage_only_no_quotient_no_writer")
IMPLEMENTATION_SCHEMA = (
    "scientific-scalar-fusion-coverage-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_exact_scalar_fusion_c8_no_quotient_no_admission_no_writer")
PROPOSITION_PROFILE = (
    "exact-scalar-fusion-solution-family-coverage@v1")
VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-scalar-pentagon-coverage-replay@v1")

_ROUTES = {
    "trivial",
    "main_slice_plus_empty_pivot_strata",
    "full_ideal_child_chart_atlas",
}
_OUTCOMES = {
    "PROVED", "INPUT_INVALID", "UNRESOLVED", "IMPLEMENTATION_FAILURE",
}

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_scalar_fusion_coverage_candidate_v1_candidate.schema.json")

_COMPONENT_FILES = (
    "prototype/solver_verifier_scalar_fusion_coverage.py",
    "prototype/schemas/scientific_scalar_fusion_coverage_candidate_v1_candidate.schema.json",
    "prototype/solver_verifier_solution_domain.py",
    "prototype/schemas/scientific_solution_domain_family_input_v1_candidate.schema.json",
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
    "prototype/jl/scientific_scalar_fusion_coverage_driver.jl",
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


class ScalarFusionCoverageRejected(ValueError):
    """The C8 candidate, domain, evidence, or receipt binding is invalid."""


class ScalarFusionCoverageUnavailable(RuntimeError):
    """The pinned exact runtime needed by the C8 replay is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _validate_exact_json_bytes(raw, label):
    """Reject ambiguous or noncanonical persisted mathematical evidence."""
    if not isinstance(raw, bytes):
        raise ScalarFusionCoverageRejected(label + " bytes are not frozen")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarFusionCoverageRejected(
            label + " bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ScalarFusionCoverageRejected(
            label + " bytes are not canonical exact JSON")
    return document


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _candidate_id(body):
    return "scalar-fusion-coverage-candidate-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-scalar-fusion-coverage-candidate@v1",
            CANDIDATE_SCHEMA,
            body,
        ]))


def _safe_logical_name(value):
    if (
            not isinstance(value, str) or not value or
            os.path.isabs(value) or "\\" in value or
            any(part in {"", ".", ".."} for part in value.split("/"))):
        raise ScalarFusionCoverageRejected(
            "coverage witness has an unsafe logical name")
    return value


def _witness_reference_rows(coverage):
    route = coverage.get("route") if isinstance(coverage, dict) else None
    try:
        if route == "trivial":
            refs = []
            expected_fields = {"scope", "certified", "route", "reason"}
        elif route == "main_slice_plus_empty_pivot_strata":
            refs = [coverage["slice"]["witness"]]
            refs.extend(
                row["witness"] for row in coverage["strata"]["strata"])
            expected_fields = {
                "scope", "certified", "route", "reason", "slice", "strata"}
        elif route == "full_ideal_child_chart_atlas":
            refs = [
                row["witness"] for row in coverage["atlas"]["leaves"]]
            expected_fields = {
                "scope", "certified", "route", "reason", "atlas"}
        else:
            raise ScalarFusionCoverageRejected(
                "unsupported scalar fusion coverage route")
    except (KeyError, TypeError) as exc:
        raise ScalarFusionCoverageRejected(
            "coverage candidate omits route-specific exact evidence") from exc
    if set(coverage) != expected_fields:
        raise ScalarFusionCoverageRejected(
            "coverage candidate has the wrong route-specific fields")
    if (
            coverage["scope"] != "all_nondegenerate_gauge_orbits" or
            coverage["certified"] is not True or
            not isinstance(coverage["reason"], str) or
            not coverage["reason"]):
        raise ScalarFusionCoverageRejected(
            "coverage candidate does not assert its exact algebraic scope")
    rows = []
    seen = set()
    for reference in refs:
        if not isinstance(reference, dict) or set(reference) != {
                "file", "kind", "sha256"}:
            raise ScalarFusionCoverageRejected(
                "coverage witness reference is malformed")
        logical_name = _safe_logical_name(reference["file"])
        if logical_name in seen:
            raise ScalarFusionCoverageRejected(
                "coverage proof repeats a witness logical name")
        seen.add(logical_name)
        if reference["kind"] not in {"empty", "vdim"}:
            raise ScalarFusionCoverageRejected(
                "coverage proof uses an unsupported witness kind")
        digest = reference["sha256"]
        if (
                not isinstance(digest, str) or len(digest) != 64 or
                any(character not in "0123456789abcdef" for character in digest)):
            raise ScalarFusionCoverageRejected(
                "coverage witness digest is invalid")
        rows.append((logical_name, reference["kind"], digest))
    return rows


def _witness_artifact_id(logical_name, digest):
    return "scalar-fusion-coverage-witness-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scalar-fusion-coverage-witness@v1",
            logical_name,
            digest,
        ]))


def validate_scalar_fusion_coverage_candidate(document):
    """Validate the portable untrusted coverage candidate."""
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage candidate structural contract failed") from exc
    if document["candidate_id"] != _candidate_id(document["body"]):
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage candidate identity is stale")
    body = document["body"]
    if body["authority"] != CANDIDATE_AUTHORITY:
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage candidate authority changed")
    try:
        CONTRACT._validate_artifact_reference(body["solver_request"])
        CONTRACT._validate_artifact_reference(body["exact_coordinate_domain"])
        for row in body["proposal_bindings"]:
            CONTRACT._validate_artifact_reference(row["proposal_artifact"])
        for row in body["witness_artifacts"]:
            CONTRACT._validate_artifact_reference(row["artifact"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage candidate has an invalid artifact reference") from exc
    if body["solver_request"]["artifact_schema"] != CONTRACT.REQUEST_SCHEMA:
        raise ScalarFusionCoverageRejected(
            "coverage candidate does not bind a solver request")
    if body["coverage_domain_profile"] != COVERAGE_DOMAIN_PROFILE:
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage domain profile changed")
    proposal_rows = body["proposal_bindings"]
    if [row["solver_index"] for row in proposal_rows] != list(
            range(1, len(proposal_rows) + 1)):
        raise ScalarFusionCoverageRejected(
            "coverage proposal indices are not consecutive")
    proposal_ids = [
        row["proposal_artifact"]["artifact_id"] for row in proposal_rows]
    if len(proposal_ids) != len(set(proposal_ids)):
        raise ScalarFusionCoverageRejected(
            "coverage candidate repeats a proposal")
    if any(
            row["proposal_artifact"]["artifact_schema"] !=
            body["presentation_profile"]
            for row in proposal_rows):
        raise ScalarFusionCoverageRejected(
            "coverage proposal profile differs from its declared presentation")
    if body["coverage_route"] != body["coverage"].get("route"):
        raise ScalarFusionCoverageRejected(
            "coverage route differs from its exact certificate")

    expected_witnesses = _witness_reference_rows(body["coverage"])
    witness_rows = body["witness_artifacts"]
    if witness_rows != sorted(
            witness_rows, key=lambda row: row["logical_name"]):
        raise ScalarFusionCoverageRejected(
            "coverage witness artifacts are not in canonical order")
    if [
            (row["logical_name"], row["witness_kind"],
             row["artifact"]["sha256"])
            for row in witness_rows] != sorted(expected_witnesses):
        raise ScalarFusionCoverageRejected(
            "coverage witness artifact manifest differs from its proof")
    witness_ids = []
    for row in witness_rows:
        expected_id = _witness_artifact_id(
            row["logical_name"], row["artifact"]["sha256"])
        if (
                row["artifact"]["artifact_id"] != expected_id or
                row["artifact"]["artifact_schema"] !=
                "exact-polynomial-witness@v1" or
                row["artifact"]["media_type"] != "application/json"):
            raise ScalarFusionCoverageRejected(
                "coverage witness artifact identity changed")
        witness_ids.append(expected_id)
    if len(witness_ids) != len(set(witness_ids)):
        raise ScalarFusionCoverageRejected(
            "coverage witness identities are not role-distinct")
    return document


def build_scalar_fusion_coverage_candidate(
        request, proposal_references_in_solver_order, coverage,
        witness_bytes_by_logical_name):
    """Freeze one untrusted route-specific coverage candidate."""
    try:
        CONTRACT.validate_solver_request(request)
    except (TypeError, ValueError) as exc:
        raise ScalarFusionCoverageRejected(
            "coverage candidate requires a valid solver request") from exc
    if request["body"]["query_kind"] != (
            "enumerate_declared_finite_solution_domain"):
        raise ScalarFusionCoverageRejected(
            "coverage candidate belongs to a different solver quantifier")
    if (
            not isinstance(proposal_references_in_solver_order, (list, tuple)) or
            not proposal_references_in_solver_order):
        raise ScalarFusionCoverageRejected(
            "coverage candidate requires every materialized proposal")
    if not isinstance(witness_bytes_by_logical_name, dict):
        raise ScalarFusionCoverageRejected(
            "coverage candidate requires an exact witness byte map")
    exact_coverage = _copy_exact(coverage)
    expected_witnesses = _witness_reference_rows(exact_coverage)
    expected_names = {row[0] for row in expected_witnesses}
    if set(witness_bytes_by_logical_name) != expected_names:
        raise ScalarFusionCoverageRejected(
            "coverage witness byte map differs from the exact proof")
    witness_rows = []
    for logical_name, kind, digest in expected_witnesses:
        raw = witness_bytes_by_logical_name[logical_name]
        _validate_exact_json_bytes(raw, "coverage witness")
        if _sha256(raw) != digest:
            raise ScalarFusionCoverageRejected(
                "coverage witness bytes differ from their proof reference")
        artifact_id = _witness_artifact_id(logical_name, digest)
        witness_rows.append({
            "logical_name": logical_name,
            "witness_kind": kind,
            "artifact": CONTRACT.artifact_reference(
                artifact_id, "exact-polynomial-witness@v1", raw),
        })
    witness_rows.sort(key=lambda row: row["logical_name"])
    proposals = []
    for index, reference in enumerate(
            proposal_references_in_solver_order, 1):
        try:
            CONTRACT._validate_artifact_reference(reference)
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarFusionCoverageRejected(
                "coverage proposal reference is invalid") from exc
        proposals.append({
            "solver_index": index,
            "proposal_artifact": _copy_exact(reference),
        })
    request_body = request["body"]
    body = {
        "authority": CANDIDATE_AUTHORITY,
        "solver_request": CONTRACT.document_reference(request),
        "exact_coordinate_domain": _copy_exact(
            request_body["exact_coordinate_domain"]),
        "presentation_profile": request_body["presentation_profile"],
        "member_proposition_profile": request_body["target_profile"],
        "solver_route_profile": request_body["solver_route_profile"],
        "coverage_domain_profile": COVERAGE_DOMAIN_PROFILE,
        "coverage_route": exact_coverage["route"],
        "proposal_bindings": proposals,
        "coverage": exact_coverage,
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
    return validate_scalar_fusion_coverage_candidate(document)


def loads_exact_scalar_fusion_coverage_candidate(raw_bytes):
    if not isinstance(raw_bytes, bytes):
        raise ScalarFusionCoverageRejected(
            "coverage candidate requires frozen exact bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarFusionCoverageRejected(
            "coverage candidate bytes are invalid") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise ScalarFusionCoverageRejected(
            "persisted coverage candidate bytes are not canonical")
    return validate_scalar_fusion_coverage_candidate(document)


def candidate_reference(candidate):
    validate_scalar_fusion_coverage_candidate(candidate)
    raw = CI.canonical_bytes(candidate)
    return CONTRACT.artifact_reference(
        candidate["candidate_id"], CANDIDATE_SCHEMA, raw)


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-scalar-fusion-coverage-component@v1",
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
        "scalar-fusion-coverage-component-sha256-" + logical_digest,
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
            "fresh-sparsepolys-scalar-pentagon-family-cover@v1"),
        "components": rows,
        "parent_object_receipts_consumed": True,
        "object_validity_recomputed": False,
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
        "scalar-fusion-coverage-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-scalar-fusion-coverage-implementation@v1", body])))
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
        "object_validity_recomputed": False,
        "solution_family_coverage_replayed": False,
        "exact_equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def _run_kernel(
        domain_raw, candidate_raw, proposal_raw_in_order,
        witness_bytes_by_logical_name, runtime_attestation, *,
        implementation_snapshot, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _implementation_failure(
            "the pinned exact scalar coverage runtime is unavailable")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-scalar-fusion-c8-") as temporary:
        domain_path = os.path.join(temporary, "coordinate-domain.spec.json")
        candidate_path = os.path.join(temporary, "coverage-candidate.json")
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "coverage-kernel.json")
        proposal_root = os.path.join(temporary, "proposals")
        witness_root = os.path.join(temporary, "witnesses")
        os.makedirs(proposal_root)
        os.makedirs(witness_root)
        for path, raw in (
                (domain_path, domain_raw),
                (candidate_path, candidate_raw),
                (runtime_path, CI.canonical_bytes(runtime_attestation))):
            with open(path, "xb") as handle:
                handle.write(raw)
        for index, raw in enumerate(proposal_raw_in_order, 1):
            path = os.path.join(
                proposal_root, "proposal-%06d.json" % index)
            with open(path, "xb") as handle:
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
            snapshot_root, "scientific_scalar_fusion_coverage_driver.jl")
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    driver,
                    domain_path,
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
                "the exact scalar coverage process could not start")
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return _implementation_failure(
                "the exact scalar coverage process did not emit a result")
        raw = open(output_path, "rb").read()
        try:
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return _implementation_failure(
                "the exact scalar coverage result was not exact JSON")


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
        raise ScalarFusionCoverageRejected(label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise ScalarFusionCoverageRejected(label + " kernel outcome is unknown")
    if not isinstance(stage["detail"], str) or not stage["detail"]:
        raise ScalarFusionCoverageRejected(label + " kernel detail is absent")


def validate_scalar_fusion_coverage_kernel(kernel, expected_route):
    required = {
        "schema", "scope", "coverage_route", "outcome", "detail", "checks",
        "contract", "coverage", "unknown_coordinates_selected",
        "solver_invoked", "heuristic_pruning_used",
        "object_validity_recomputed", "solution_family_coverage_replayed",
        "exact_equivalence_computed", "global_quotient_computed",
        "category_identity_computed", "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage kernel fields changed")
    if kernel["schema"] != KERNEL_SCHEMA or kernel["scope"] != KERNEL_SCOPE:
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage kernel scope changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage kernel outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage kernel detail is absent")
    if (
            not isinstance(kernel["checks"], dict) or
            not kernel["checks"] or
            any(not isinstance(key, str) or not isinstance(value, bool)
                for key, value in kernel["checks"].items())):
        raise ScalarFusionCoverageRejected(
            "scalar fusion coverage checks are not exact booleans")
    for field in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "object_validity_recomputed",
            "exact_equivalence_computed", "global_quotient_computed",
            "category_identity_computed", "writer_invoked"):
        if kernel[field] is not False:
            raise ScalarFusionCoverageRejected(
                "scalar fusion coverage kernel crossed authority at " + field)
    _validate_stage(kernel["contract"], "contract")
    contract_outcome = kernel["contract"]["outcome"]
    if contract_outcome != "PROVED":
        if (
                kernel["coverage"] is not None or
                kernel["outcome"] != contract_outcome or
                kernel["coverage_route"] != "UNKNOWN" or
                kernel["solution_family_coverage_replayed"] is not False):
            raise ScalarFusionCoverageRejected(
                "coverage kernel continued after an input-contract failure")
        return kernel
    if kernel["coverage"] is None:
        raise ScalarFusionCoverageRejected(
            "coverage kernel omitted its C8 stage")
    _validate_stage(kernel["coverage"], "coverage")
    if (
            kernel["coverage"]["outcome"] != kernel["outcome"] or
            kernel["coverage_route"] != expected_route):
        raise ScalarFusionCoverageRejected(
            "coverage kernel result differs from its selected route")
    if kernel["outcome"] == "PROVED":
        if (
                any(value is not True for value in kernel["checks"].values()) or
                kernel["solution_family_coverage_replayed"] is not True):
            raise ScalarFusionCoverageRejected(
                "positive C8 kernel lacks a complete exact replay")
    elif kernel["solution_family_coverage_replayed"] is not False:
        raise ScalarFusionCoverageRejected(
            "non-positive C8 kernel claims family coverage")
    return kernel


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return CONTRACT.artifact_reference(
        "scalar-fusion-coverage-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise ScalarFusionCoverageRejected(
            "coverage execution artifact collision has unequal bytes")
    store[artifact_id] = raw


class ScalarFusionCoverageExecution:
    """Process-local C8 receipt plus its complete exact evidence closure."""

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt_raw, artifact_bytes):
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("scalar fusion coverage executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("scalar fusion coverage executions are process-local")

    def __copy__(self):
        raise TypeError("scalar fusion coverage executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("scalar fusion coverage executions cannot be copied")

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
            raise ScalarFusionCoverageRejected(
                "artifact is outside this scalar fusion coverage execution") from exc


def execute_scalar_fusion_solution_family_coverage(
        resolved_input, *, witness_bytes_by_logical_name, environment=None):
    """Freshly replay one C8 coverage claim without computing a quotient."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainFamilyInput):
        raise ScalarFusionCoverageRejected(
            "scalar fusion C8 requires a resolved solution-domain input")
    if resolved_input.c8_replay_readiness != DOMAIN.READY:
        raise ScalarFusionCoverageRejected(
            "scalar fusion C8 cannot run with nonterminal proposal dispositions")
    input_document = resolved_input.document
    input_body = input_document["body"]
    candidate_reference_in_input = input_body[
        "coverage_certificate_candidate"]
    if candidate_reference_in_input["artifact_schema"] != CANDIDATE_SCHEMA:
        raise ScalarFusionCoverageRejected(
            "solution-domain input selected another coverage-certificate profile")
    candidate_raw = resolved_input.artifact_bytes(
        candidate_reference_in_input["artifact_id"])
    candidate = loads_exact_scalar_fusion_coverage_candidate(candidate_raw)
    if candidate_reference(candidate) != candidate_reference_in_input:
        raise ScalarFusionCoverageRejected(
            "resolved coverage candidate differs from the C8 input")

    request_raw = resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"])
    bundle_raw = resolved_input.artifact_bytes(
        input_body["solver_proposal_bundle"]["artifact_id"])
    try:
        request = CONTRACT.loads_exact_document(request_raw)
        bundle = CONTRACT.loads_exact_document(
            bundle_raw, linked_request=request)
    except (TypeError, ValueError) as exc:
        raise ScalarFusionCoverageRejected(
            "resolved scalar fusion request or bundle is invalid") from exc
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
            candidate_body["member_proposition_profile"] !=
            input_body["member_proposition_profile"] or
            candidate_body["solver_route_profile"] !=
            request_body["solver_route_profile"]):
        raise ScalarFusionCoverageRejected(
            "coverage candidate differs from the declared solver proposition")
    bundle_proposals = {
        row["proposal_artifact"]["artifact_id"]:
            row["proposal_artifact"]
        for row in bundle["body"]["proposals"]}
    candidate_proposals = {
        row["proposal_artifact"]["artifact_id"]:
            row["proposal_artifact"]
        for row in candidate_body["proposal_bindings"]}
    if candidate_proposals != bundle_proposals:
        raise ScalarFusionCoverageRejected(
            "coverage candidate proposal set differs from the lossless bundle")

    # This profile certifies the complete family of nondegenerate scalar
    # Pentagon solutions as positive fusion-category presentations.  A
    # refuted or malformed algebraic point is therefore a contradiction to
    # the selected profile, not an item that may be used to fill the replayed
    # point count.  Other set-certifier profiles may legitimately define a
    # proved subset after terminal negative dispositions; this one may not.
    if any(
            row["outcome"] != "PROVED"
            for row in input_body["proposal_dispositions"]):
        raise ScalarFusionCoverageRejected(
            "scalar fusion family coverage requires every algebraic proposal "
            "to have a positive fusion-category receipt")

    if not isinstance(witness_bytes_by_logical_name, dict):
        raise ScalarFusionCoverageRejected(
            "scalar fusion C8 requires an exact witness byte map")
    witness_rows = candidate_body["witness_artifacts"]
    if set(witness_bytes_by_logical_name) != {
            row["logical_name"] for row in witness_rows}:
        raise ScalarFusionCoverageRejected(
            "resolved C8 witness byte map differs from the candidate")
    witness_bytes_by_id = {}
    for row in witness_rows:
        raw = witness_bytes_by_logical_name[row["logical_name"]]
        _validate_exact_json_bytes(raw, "resolved C8 witness")
        reference = row["artifact"]
        if not isinstance(raw, bytes) or CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            raise ScalarFusionCoverageRejected(
                "resolved C8 witness bytes differ from their artifact")
        witness_bytes_by_id[reference["artifact_id"]] = raw

    domain_reference = request_body["exact_coordinate_domain"]
    domain_raw = resolved_input.artifact_bytes(
        domain_reference["artifact_id"])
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
                "scalar_fusion_solution_family_coverage_replay_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise ScalarFusionCoverageUnavailable(
            "the pinned exact scalar fusion C8 runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        domain_raw, candidate_raw, proposal_raw_in_order,
        witness_bytes_by_logical_name, runtime,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment)
    validate_scalar_fusion_coverage_kernel(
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
        domain_reference,
        *[row["proposal_artifact"]
          for row in input_body["proposal_dispositions"]],
        *[row["object_receipt"]
          for row in input_body["proposal_dispositions"]],
    ]
    unique_binding_evidence = {}
    for reference in binding_evidence:
        artifact_id = reference["artifact_id"]
        prior = unique_binding_evidence.get(artifact_id)
        if prior is not None and prior != reference:
            raise ScalarFusionCoverageRejected(
                "C8 binding evidence contains an unequal identity collision")
        unique_binding_evidence[artifact_id] = reference
    binding_evidence = sorted(
        unique_binding_evidence.values(),
        key=lambda reference: reference["artifact_id"])
    c8_evidence = sorted(
        [kernel_reference, *[row["artifact"] for row in witness_rows]],
        key=lambda reference: reference["artifact_id"])
    predicate_plan = [
        {
            "predicate_id": "declared_domain_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-solver-domain-bundle-candidate-and-parent-binding@v1"),
        },
        {
            "predicate_id": "solution_family_coverage",
            "cost_class": "C8_set_claims",
            "depends_on": ["declared_domain_binding"],
            "proposition": PROPOSITION_PROFILE,
        },
    ]
    execution_trace = [{
        "predicate_id": "declared_domain_binding",
        "outcome": kernel["contract"]["outcome"],
        "evidence_artifacts": binding_evidence,
    }]
    if kernel["contract"]["outcome"] == "PROVED":
        execution_trace.append({
            "predicate_id": "solution_family_coverage",
            "outcome": kernel["outcome"],
            "evidence_artifacts": c8_evidence,
        })
    parent_receipt_ids = sorted(
        row["object_receipt_id"]
        for row in input_body["proposal_dispositions"])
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
    _put_artifact(
        artifacts, runtime_reference["artifact_id"], runtime_raw)
    _put_artifact(
        artifacts, implementation_reference["artifact_id"],
        implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"]["artifact_id"],
            implementation_snapshot[row["logical_name"]])
    _put_artifact(
        artifacts, kernel_reference["artifact_id"], kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    receipt_reference = CONTRACT.document_reference(receipt)
    _put_artifact(artifacts, receipt_reference["artifact_id"], receipt_raw)
    return ScalarFusionCoverageExecution(receipt_raw, artifacts)
