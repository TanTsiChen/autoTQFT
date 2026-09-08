"""Exact global quotient executor for one covered scalar-F family.

This ADR 0039 endpoint consumes positive one-object receipts and one positive
C8 solution-family receipt. It freshly replays the complete scalar
``Aut(N) semidirect Gauge`` relation without resolving coordinates, rerunning
object validity, or rerunning family coverage. The output is a candidate C7/C8
global-presentation-quotient receipt, not a category identity, admission,
writer action, or product row.
"""

import functools
import hashlib
import os
import subprocess
import tempfile

import jsonschema

import canonical_identity as CI
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_scalar_fusion_coverage as COVERAGE
import solver_verifier_solution_domain as DOMAIN


CANDIDATE_SCHEMA = (
    "scientific-scalar-fusion-quotient-candidate@v1-candidate")
CANDIDATE_AUTHORITY = (
    "untrusted_scalar_fusion_global_quotient_candidate_no_verdict_no_identity_no_writer")
CANDIDATE_CANONICALIZER = "autotqft-exact-json@v1"
CANDIDATE_DIGEST_ALGORITHM = "sha256"
QUOTIENT_RULESET = "equivalence@v1:Aut(N)_semidirect_Gauge"

KERNEL_SCHEMA = (
    "scientific-scalar-fusion-global-quotient-kernel@v1-candidate")
KERNEL_SCOPE = (
    "covered_scalar_fusion_family_global_presentation_quotient_only_no_identity_no_writer")
IMPLEMENTATION_SCHEMA = (
    "scientific-scalar-fusion-global-quotient-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_exact_scalar_fusion_global_quotient_no_identity_no_writer")
PROPOSITION_PROFILE = (
    "exact-scalar-fusion-global-presentation-quotient@v1")
VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-scalar-autn-gauge-global-quotient-replay@v1")

_OUTCOMES = {"PROVED", "UNRESOLVED", "IMPLEMENTATION_FAILURE"}
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_scalar_fusion_quotient_candidate_v1_candidate.schema.json")

_COMPONENT_FILES = (
    "prototype/solver_verifier_scalar_fusion_quotient.py",
    "prototype/schemas/scientific_scalar_fusion_quotient_candidate_v1_candidate.schema.json",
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
    "prototype/jl/scientific_scalar_fusion_quotient_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/GaugeClasses.jl",
)
_JULIA_SNAPSHOT_FILES = tuple(
    relative for relative in _COMPONENT_FILES
    if relative.startswith("prototype/jl/") and
    relative not in {
        "prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})


class ScalarFusionQuotientRejected(ValueError):
    """The quotient candidate, parent chain, or replay result is invalid."""


class ScalarFusionQuotientUnavailable(RuntimeError):
    """The pinned exact quotient runtime is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _candidate_id(body):
    return "scalar-fusion-quotient-candidate-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-scalar-fusion-quotient-candidate@v1",
            CANDIDATE_SCHEMA,
            body,
        ]))


def _input_reference(resolved_input):
    document = resolved_input.document
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["input_id"], DOMAIN.SCHEMA, raw), raw


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise ScalarFusionQuotientRejected(label + " bytes are not frozen")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarFusionQuotientRejected(
            label + " reference is invalid") from exc
    if reference != expected:
        raise ScalarFusionQuotientRejected(
            label + " bytes differ from their artifact reference")


def _receipt_references(receipt):
    body = receipt["body"]
    references = [
        body["subject"], body["runtime_contract"], body["implementation"],
        *body["component_closure"],
    ]
    for row in body["execution_trace"]:
        references.extend(row["evidence_artifacts"])
    unique = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        prior = unique.get(artifact_id)
        if prior is not None and prior != reference:
            raise ScalarFusionQuotientRejected(
                "coverage receipt has an unequal artifact identity collision")
        unique[artifact_id] = reference
    return tuple(unique.values())


def _validate_coverage_dependency(resolved_input, coverage_execution):
    if not isinstance(
            coverage_execution, COVERAGE.ScalarFusionCoverageExecution):
        raise ScalarFusionQuotientRejected(
            "global quotient requires a scalar-F C8 execution capability")
    receipt = coverage_execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise ScalarFusionQuotientRejected(
            "global quotient coverage receipt is invalid") from exc
    input_reference, _input_raw = _input_reference(resolved_input)
    body = receipt["body"]
    expected_parents = sorted(
        row["object_receipt_id"]
        for row in resolved_input.document["body"]["proposal_dispositions"])
    if (
            body["verification_scope"] != "declared_solution_family" or
            body["proposition_profile"] != COVERAGE.PROPOSITION_PROFILE or
            body["subject"] != input_reference or
            body["outcome"] != "PROVED" or
            body["parent_receipt_ids"] != expected_parents):
        raise ScalarFusionQuotientRejected(
            "global quotient requires the exact positive C8 parent receipt")
    receipt_raw = CI.canonical_bytes(receipt)
    receipt_reference = CONTRACT.document_reference(receipt)
    _artifact_bytes_match(
        receipt_reference,
        coverage_execution.artifact_bytes(receipt_reference["artifact_id"]),
        "coverage receipt")
    for reference in _receipt_references(receipt):
        try:
            raw = coverage_execution.artifact_bytes(reference["artifact_id"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarFusionQuotientRejected(
                "coverage execution omits receipt evidence") from exc
        _artifact_bytes_match(reference, raw, "coverage receipt evidence")
    return receipt, receipt_reference, receipt_raw


def _validate_partition(rows, proposal_count, label):
    if any(row != sorted(row) for row in rows):
        raise ScalarFusionQuotientRejected(label + " members are not ordered")
    if rows != sorted(rows, key=lambda row: row[0]):
        raise ScalarFusionQuotientRejected(label + " rows are not canonical")
    flattened = [member for row in rows for member in row]
    if sorted(flattened) != list(range(1, proposal_count + 1)):
        raise ScalarFusionQuotientRejected(
            label + " does not partition every proposal exactly once")


def validate_scalar_fusion_quotient_candidate(document):
    """Validate portable untrusted quotient structure and self-accounting."""
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient candidate structural contract failed") from exc
    if document["candidate_id"] != _candidate_id(document["body"]):
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient candidate identity is stale")
    body = document["body"]
    if body["authority"] != CANDIDATE_AUTHORITY:
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient candidate authority changed")
    try:
        CONTRACT._validate_artifact_reference(body["solution_domain_input"])
        CONTRACT._validate_artifact_reference(body["coverage_receipt"])
        for row in body["proposal_bindings"]:
            CONTRACT._validate_artifact_reference(row["proposal_artifact"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient candidate artifact reference is invalid") from exc
    if (
            body["solution_domain_input"]["artifact_schema"] != DOMAIN.SCHEMA or
            body["coverage_receipt"]["artifact_schema"] !=
            CONTRACT.RECEIPT_SCHEMA or
            body["quotient_ruleset"] != QUOTIENT_RULESET):
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient candidate binds another proposition")
    proposals = body["proposal_bindings"]
    if [row["solver_index"] for row in proposals] != list(
            range(1, len(proposals) + 1)):
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient proposal indices are not consecutive")
    proposal_ids = [
        row["proposal_artifact"]["artifact_id"] for row in proposals]
    if len(proposal_ids) != len(set(proposal_ids)):
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient candidate repeats a proposal")
    if any(
            row["proposal_artifact"]["artifact_schema"] !=
            body["presentation_profile"] for row in proposals):
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient proposal profile changed")

    claim = body["quotient_claim"]
    proposal_count = len(proposals)
    classes = claim["gauge_classes"]
    orbits = claim["orbits"]
    _validate_partition(classes, proposal_count, "gauge-class partition")
    _validate_partition(orbits, proposal_count, "orbit partition")
    orbit_of = {
        member: orbit_index
        for orbit_index, orbit in enumerate(orbits, 1)
        for member in orbit}
    if any(len({orbit_of[member] for member in row}) != 1 for row in classes):
        raise ScalarFusionQuotientRejected(
            "one gauge class crosses claimed Aut(N) orbits")
    automorphisms = claim["automorphisms"]
    label_counts = {len(row) for row in automorphisms}
    if len(label_counts) != 1:
        raise ScalarFusionQuotientRejected(
            "claimed automorphisms use different label bases")
    edges = claim["membership_witnesses"]
    expected_pairs = [
        (class_index, automorphism_index)
        for class_index in range(1, len(classes) + 1)
        for automorphism_index in range(1, len(automorphisms) + 1)]
    actual_pairs = [
        (row["source_class"], row["automorphism"]) for row in edges]
    if actual_pairs != expected_pairs:
        raise ScalarFusionQuotientRejected(
            "membership witnesses do not account for every class action once")
    for row in edges:
        source_class = row["source_class"]
        target_class = row["target_class"]
        if not 1 <= target_class <= len(classes):
            raise ScalarFusionQuotientRejected(
                "membership witness target class is out of range")
        if (
                row["source"] != classes[source_class - 1][0] or
                row["target"] != classes[target_class - 1][0]):
            raise ScalarFusionQuotientRejected(
                "membership witness does not name canonical class representatives")
    if claim["route"] == "trivial" and (
            proposal_count != 1 or classes != [[1]] or orbits != [[1]]):
        raise ScalarFusionQuotientRejected(
            "trivial quotient claim is not the one-member partition")
    return document


def loads_exact_scalar_fusion_quotient_candidate(raw_bytes):
    if not isinstance(raw_bytes, bytes):
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient candidate requires frozen bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient candidate bytes are invalid") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise ScalarFusionQuotientRejected(
            "persisted scalar fusion quotient candidate is not canonical")
    return validate_scalar_fusion_quotient_candidate(document)


def candidate_reference(candidate):
    validate_scalar_fusion_quotient_candidate(candidate)
    raw = CI.canonical_bytes(candidate)
    return CONTRACT.artifact_reference(
        candidate["candidate_id"], CANDIDATE_SCHEMA, raw)


def build_scalar_fusion_quotient_candidate(
        resolved_input, coverage_execution, quotient_claim):
    """Freeze one no-verdict quotient proposal over an exact positive C8 parent."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainFamilyInput):
        raise ScalarFusionQuotientRejected(
            "quotient candidate requires a resolved solution-domain input")
    if resolved_input.c8_replay_readiness != DOMAIN.READY:
        raise ScalarFusionQuotientRejected(
            "quotient candidate cannot use nonterminal proposal dispositions")
    _coverage_receipt, coverage_reference, _coverage_raw = (
        _validate_coverage_dependency(resolved_input, coverage_execution))
    input_reference, _input_raw = _input_reference(resolved_input)
    input_body = resolved_input.document["body"]
    request_raw = resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"])
    try:
        request = CONTRACT.loads_exact_document(request_raw)
    except (TypeError, ValueError) as exc:
        raise ScalarFusionQuotientRejected(
            "quotient candidate solver request is invalid") from exc
    if request["body"]["equivalence_profile"] != "fusion-equivalence@v1":
        raise ScalarFusionQuotientRejected(
            "quotient candidate requires the scalar fusion equivalence profile")
    coverage_raw = resolved_input.artifact_bytes(
        input_body["coverage_certificate_candidate"]["artifact_id"])
    coverage_candidate = (
        COVERAGE.loads_exact_scalar_fusion_coverage_candidate(coverage_raw))
    proposal_bindings = _copy_exact(
        coverage_candidate["body"]["proposal_bindings"])
    if any(
            row["outcome"] != "PROVED"
            for row in input_body["proposal_dispositions"]):
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient requires every covered proposal positive")
    if not isinstance(quotient_claim, dict) or (
            quotient_claim.get("certified") is not True or
            quotient_claim.get("equivalence") != QUOTIENT_RULESET):
        raise ScalarFusionQuotientRejected(
            "quotient producer did not assert the selected exact ruleset")
    required = {
        "route", "gauge_classes", "orbits", "automorphisms",
        "membership_witnesses",
    }
    if not required.issubset(quotient_claim):
        raise ScalarFusionQuotientRejected(
            "quotient producer omitted exact partition evidence")
    core_claim = {
        key: _copy_exact(quotient_claim[key]) for key in sorted(required)}
    body = {
        "authority": CANDIDATE_AUTHORITY,
        "solution_domain_input": input_reference,
        "coverage_receipt": coverage_reference,
        "presentation_profile": request["body"]["presentation_profile"],
        "member_proposition_profile": input_body[
            "member_proposition_profile"],
        "equivalence_profile": request["body"]["equivalence_profile"],
        "quotient_ruleset": QUOTIENT_RULESET,
        "proposal_bindings": proposal_bindings,
        "quotient_claim": core_claim,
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
    return validate_scalar_fusion_quotient_candidate(document)


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-scalar-fusion-global-quotient-component@v1",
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
        "scalar-fusion-global-quotient-component-sha256-" + logical_digest,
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
            "covered-parent-scalar-character-lattice-global-quotient@v1"),
        "components": rows,
        "parent_object_receipts_consumed": True,
        "parent_c8_coverage_receipt_consumed": True,
        "object_validity_recomputed": False,
        "solution_family_coverage_recomputed": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "exact_global_quotient_authority": True,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_id = (
        "scalar-fusion-global-quotient-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-scalar-fusion-global-quotient-implementation@v1",
            body,
        ])))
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


def _implementation_failure(detail):
    return {
        "schema": KERNEL_SCHEMA,
        "scope": KERNEL_SCOPE,
        "outcome": "IMPLEMENTATION_FAILURE",
        "detail": detail,
        "checks": {"process_result_available": False},
        "quotient": None,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "object_validity_recomputed": False,
        "solution_family_coverage_recomputed": False,
        "pairwise_object_verification_invoked": False,
        "exact_equivalence_relation_replayed": False,
        "global_quotient_replayed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def _run_kernel(
        domain_raw, candidate_raw, proposal_raw_in_order,
        runtime_attestation, *, implementation_snapshot, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _implementation_failure(
            "the pinned exact scalar quotient runtime is unavailable")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-scalar-fusion-global-quotient-") as temporary:
        domain_path = os.path.join(temporary, "coordinate-domain.spec.json")
        candidate_path = os.path.join(temporary, "quotient-candidate.json")
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "quotient-kernel.json")
        proposal_root = os.path.join(temporary, "proposals")
        os.makedirs(proposal_root)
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
        snapshot_root = os.path.join(temporary, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        driver = os.path.join(
            snapshot_root, "scientific_scalar_fusion_quotient_driver.jl")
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
                    runtime_path,
                    output_path,
                ],
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=None,
            )
        except OSError:
            return _implementation_failure(
                "the exact scalar quotient process could not start")
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return _implementation_failure(
                "the exact scalar quotient process did not emit a result")
        raw = open(output_path, "rb").read()
        try:
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return _implementation_failure(
                "the exact scalar quotient result was not exact JSON")


def validate_scalar_fusion_quotient_kernel(kernel, expected_claim):
    required = {
        "schema", "scope", "outcome", "detail", "checks", "quotient",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "object_validity_recomputed",
        "solution_family_coverage_recomputed",
        "pairwise_object_verification_invoked",
        "exact_equivalence_relation_replayed", "global_quotient_replayed",
        "category_identity_computed", "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient kernel fields changed")
    if kernel["schema"] != KERNEL_SCHEMA or kernel["scope"] != KERNEL_SCOPE:
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient kernel scope changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient kernel outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient kernel detail is absent")
    if (
            not isinstance(kernel["checks"], dict) or
            not kernel["checks"] or
            any(not isinstance(key, str) or not isinstance(value, bool)
                for key, value in kernel["checks"].items())):
        raise ScalarFusionQuotientRejected(
            "scalar fusion quotient checks are not exact booleans")
    for field in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "object_validity_recomputed",
            "solution_family_coverage_recomputed",
            "pairwise_object_verification_invoked",
            "category_identity_computed", "writer_invoked"):
        if kernel[field] is not False:
            raise ScalarFusionQuotientRejected(
                "scalar fusion quotient crossed authority at " + field)
    if kernel["outcome"] == "PROVED":
        if (
                kernel["quotient"] != expected_claim or
                any(value is not True for value in kernel["checks"].values()) or
                kernel["exact_equivalence_relation_replayed"] is not True or
                kernel["global_quotient_replayed"] is not True):
            raise ScalarFusionQuotientRejected(
                "positive scalar fusion quotient lacks complete exact replay")
    else:
        if (
                kernel["exact_equivalence_relation_replayed"] is not False or
                kernel["global_quotient_replayed"] is not False or
                (kernel["quotient"] is not None and
                 kernel["quotient"] != expected_claim)):
            raise ScalarFusionQuotientRejected(
                "non-positive scalar fusion quotient crossed authority")
    return kernel


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return CONTRACT.artifact_reference(
        "scalar-fusion-global-quotient-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise ScalarFusionQuotientRejected(
            "global quotient artifact identity collision has unequal bytes")
    store[artifact_id] = raw


def _deduplicate_references(references):
    unique = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        prior = unique.get(artifact_id)
        if prior is not None and prior != reference:
            raise ScalarFusionQuotientRejected(
                "global quotient evidence has an unequal identity collision")
        unique[artifact_id] = reference
    return sorted(
        unique.values(), key=lambda reference: reference["artifact_id"])


class ScalarFusionQuotientExecution:
    """Process-local global-quotient receipt and exact evidence closure."""

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt_raw, artifact_bytes):
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("scalar fusion quotient executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("scalar fusion quotient executions are process-local")

    def __copy__(self):
        raise TypeError("scalar fusion quotient executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("scalar fusion quotient executions cannot be copied")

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
            raise ScalarFusionQuotientRejected(
                "artifact is outside this scalar fusion quotient execution") from exc


def execute_scalar_fusion_global_quotient(
        resolved_input, coverage_execution, quotient_candidate, *,
        environment=None):
    """Replay C7 globally and consume, rather than recompute, positive C8."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainFamilyInput):
        raise ScalarFusionQuotientRejected(
            "global quotient requires a resolved solution-domain input")
    if resolved_input.c8_replay_readiness != DOMAIN.READY:
        raise ScalarFusionQuotientRejected(
            "global quotient cannot use nonterminal proposal dispositions")
    input_document = resolved_input.document
    input_body = input_document["body"]
    if any(
            row["outcome"] != "PROVED"
            for row in input_body["proposal_dispositions"]):
        raise ScalarFusionQuotientRejected(
            "scalar fusion global quotient requires every proposal positive")
    coverage_receipt, coverage_reference, coverage_raw = (
        _validate_coverage_dependency(resolved_input, coverage_execution))
    candidate = validate_scalar_fusion_quotient_candidate(quotient_candidate)
    candidate_raw = CI.canonical_bytes(candidate)
    candidate_ref = candidate_reference(candidate)
    input_reference, input_raw = _input_reference(resolved_input)
    candidate_body = candidate["body"]
    if (
            candidate_body["solution_domain_input"] != input_reference or
            candidate_body["coverage_receipt"] != coverage_reference or
            candidate_body["member_proposition_profile"] !=
            input_body["member_proposition_profile"]):
        raise ScalarFusionQuotientRejected(
            "global quotient candidate differs from its exact C8 parent chain")

    request_raw = resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"])
    try:
        request = CONTRACT.loads_exact_document(request_raw)
    except (TypeError, ValueError) as exc:
        raise ScalarFusionQuotientRejected(
            "global quotient request bytes are invalid") from exc
    request_body = request["body"]
    if (
            request_body["presentation_profile"] !=
            candidate_body["presentation_profile"] or
            request_body["equivalence_profile"] !=
            candidate_body["equivalence_profile"]):
        raise ScalarFusionQuotientRejected(
            "global quotient candidate changed the solver profiles")
    coverage_candidate_raw = resolved_input.artifact_bytes(
        input_body["coverage_certificate_candidate"]["artifact_id"])
    coverage_candidate = (
        COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
            coverage_candidate_raw))
    if candidate_body["proposal_bindings"] != coverage_candidate[
            "body"]["proposal_bindings"]:
        raise ScalarFusionQuotientRejected(
            "global quotient family order differs from the C8 family")

    domain_reference = request_body["exact_coordinate_domain"]
    domain_raw = resolved_input.artifact_bytes(domain_reference["artifact_id"])
    proposal_raw_in_order = [
        resolved_input.artifact_bytes(
            row["proposal_artifact"]["artifact_id"])
        for row in candidate_body["proposal_bindings"]]
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = COVERAGE._scrubbed_environment(
        environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "scalar_fusion_global_quotient_replay_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise ScalarFusionQuotientUnavailable(
            "the pinned exact scalar quotient runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        domain_raw, candidate_raw, proposal_raw_in_order, runtime,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment)
    validate_scalar_fusion_quotient_kernel(
        kernel, candidate_body["quotient_claim"])
    kernel_reference, kernel_raw = _kernel_reference(kernel)

    c0_evidence = _deduplicate_references([
        candidate_ref,
        input_reference,
        coverage_reference,
        input_body["solver_request"],
        input_body["solver_proposal_bundle"],
        input_body["frozen_positive_family"],
        domain_reference,
        *[row["proposal_artifact"]
          for row in input_body["proposal_dispositions"]],
        *[row["object_receipt"]
          for row in input_body["proposal_dispositions"]],
    ])
    predicate_plan = [
        {
            "predicate_id": "covered_family_and_quotient_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-covered-family-quotient-candidate-binding@v1"),
        },
        {
            "predicate_id": "global_equivalence_relation",
            "cost_class": "C7_identity_equivalence",
            "depends_on": ["covered_family_and_quotient_binding"],
            "proposition": (
                "exact-scalar-autn-gauge-presentation-partition@v1"),
        },
        {
            "predicate_id": "solution_family_coverage_dependency",
            "cost_class": "C8_set_claims",
            "depends_on": ["global_equivalence_relation"],
            "proposition": COVERAGE.PROPOSITION_PROFILE,
        },
    ]
    execution_trace = [{
        "predicate_id": "covered_family_and_quotient_binding",
        "outcome": "PROVED",
        "evidence_artifacts": c0_evidence,
    }, {
        "predicate_id": "global_equivalence_relation",
        "outcome": kernel["outcome"],
        "evidence_artifacts": [kernel_reference],
    }]
    if kernel["outcome"] == "PROVED":
        execution_trace.append({
            "predicate_id": "solution_family_coverage_dependency",
            "outcome": "PROVED",
            "evidence_artifacts": [coverage_reference],
        })
    parent_receipt_ids = sorted({
        coverage_receipt["receipt_id"],
        *[
            row["object_receipt_id"]
            for row in input_body["proposal_dispositions"]
        ],
    })
    receipt = CONTRACT.build_equivalence_certificate_receipt(
        verification_scope="global_presentation_quotient",
        subject=candidate_ref,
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
    for artifact_id in resolved_input.artifact_ids:
        _put_artifact(
            artifacts, artifact_id,
            resolved_input.artifact_bytes(artifact_id))
    for artifact_id in coverage_execution.artifact_ids:
        _put_artifact(
            artifacts, artifact_id,
            coverage_execution.artifact_bytes(artifact_id))
    _put_artifact(artifacts, input_reference["artifact_id"], input_raw)
    _put_artifact(artifacts, coverage_reference["artifact_id"], coverage_raw)
    _put_artifact(artifacts, candidate_ref["artifact_id"], candidate_raw)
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
    return ScalarFusionQuotientExecution(receipt_raw, artifacts)
