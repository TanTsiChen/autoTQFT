"""Causal, archive-before-verification scalar category invocation candidate.

One attempt freezes and durably publishes an exact launch intent before a
single scalar F or R producer process is started.  A typed ``COMPLETED``
producer return is converted to the existing v2 normal-return bridge and
published as one complete objects-first/root-last batch before a terminal
attempt root becomes visible.  Loading a completed attempt freshly reopens
the intent archive, terminal archive, and complete batch archive.

This module records a local supervisor observation; it does not yet close the
producer implementation, Julia/native runtime, environment, or source trust
unit.  Consequently every causality/scientific/release/writer authority stays
false.  ``UNSUPPORTED``, ``IMPLEMENTATION_FAILURE``, a process error, or any
interruption before batch-root publication leaves only a prelaunch intent and
is NONTERMINAL.  A completed-empty normal-return batch is retained but has no
emptiness or coverage authority.
"""

import functools
import hashlib
import os
import re
import subprocess
import tempfile
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_empty_solution_domain as EMPTY_DOMAIN
import solver_verifier_local_verification_batch as LOCAL_BATCH
import solver_verifier_local_verification_campaign as LOCAL_CAMPAIGN
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_causal_proposal_campaign as PROPOSAL_CAMPAIGN
import solver_verifier_causal_profiled_proposal_campaign_v2_candidate as PROFILED_CAMPAIGN
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import solver_verifier_real_batch_v2_bridge_candidate as BRIDGE
import solver_verifier_scalar_braiding_coverage as R_COVERAGE


INTENT_SCHEMA = "scientific-causal-category-attempt-intent@v1-candidate"
TERMINAL_SCHEMA = "scientific-causal-category-attempt-terminal@v1-candidate"
COMPONENT_SCHEMA = "producer-component-bytes@v1-candidate"
PERSISTENT_WORKER_EXIT_SCHEMA = (
    "persistent-proposer-worker-exit@v1-candidate")
PERSISTENT_WORKER_STDERR_SCHEMA = (
    "persistent-proposer-worker-stderr@v1-candidate")
_HERE = os.path.dirname(os.path.abspath(__file__))
_BRAIDING_COUNT_DRIVER = os.path.join(
    _HERE, "jl", "scientific_scalar_braiding_count_candidate_driver.jl")
_BRAIDING_COVERAGE_ARCHIVE_TOKEN = object()

INTENT_AUTHORITY = (
    "prelaunch_intent_only_no_causal_provenance_no_scientific_verdict_no_"
    "identity_no_admission_no_release_no_writer_no_product")
TERMINAL_AUTHORITY = (
    "local_supervisor_and_archive_order_observation_only_no_trusted_causal_"
    "provenance_no_scientific_verdict_no_identity_no_admission_no_release_"
    "no_writer_no_product")

_INTENT_PREFIX = "causal-category-attempt-sha256-"
_TERMINAL_PREFIX = "causal-category-terminal-sha256-"
_COMPONENT_PREFIX = "producer-component-sha256-"
_WORKER_EXIT_PREFIX = "persistent-proposer-worker-exit-sha256-"
_WORKER_STDERR_PREFIX = "persistent-proposer-worker-stderr-sha256-"
_INTENT_TAG = "autotqft-causal-category-attempt-intent@v1"
_TERMINAL_TAG = "autotqft-causal-category-attempt-terminal@v1"
_COMPONENT_TAG = "autotqft-producer-component-bytes@v1"
_WORKER_EXIT_TAG = "autotqft-persistent-proposer-worker-exit@v1"
_WORKER_STDERR_TAG = "autotqft-persistent-proposer-worker-stderr@v1"
_OPAQUE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")

_PERSISTENT_SESSION_CONTRACTS = MappingProxyType({
    PROPOSAL_CAMPAIGN.SNAPSHOT_SCHEMA: (
        PROPOSAL_CAMPAIGN.CausalProposalCampaignSession,
        PROPOSAL_CAMPAIGN.loads_snapshot_manifest,
        "persistent-julia-category-campaign@v1",
        "persistent-worker-request@v1",
        "one-request-in-one-poison-on-failure-persistent-worker-candidate",
        frozenset({"fusion", "braiding"}),
    ),
    PROFILED_CAMPAIGN.SNAPSHOT_SCHEMA: (
        PROFILED_CAMPAIGN.ProfiledCausalProposalCampaignSession,
        PROFILED_CAMPAIGN.loads_snapshot_manifest,
        "profiled-persistent-julia-category-campaign@v2-candidate",
        "profiled-single-f-worker-request@v2-candidate",
        "one-request-in-one-poison-on-failure-profiled-worker-candidate",
        frozenset({"fusion"}),
    ),
})
_PERSISTENT_TOPOLOGIES = frozenset(
    contract[3] for contract in _PERSISTENT_SESSION_CONTRACTS.values())

_SCHEMA_PATHS = {
    INTENT_SCHEMA: os.path.join(
        _HERE, "schemas",
        "scientific_causal_category_attempt_intent_v1_candidate.schema.json"),
    TERMINAL_SCHEMA: os.path.join(
        _HERE, "schemas",
        "scientific_causal_category_attempt_terminal_v1_candidate.schema.json"),
}

_FALSE_AUTHORITY_FIELDS = (
    "causal_invocation_provenance_authority",
    "complete_source_closure_authority",
    "complete_runtime_closure_authority",
    "complete_environment_closure_authority",
    "arbitrary_interruption_losslessness_authority",
    "raw_candidate_disposition_authority",
    "coverage_authority",
    "c8_set_claim_authority",
    "search_exhaustion_authority",
    "family_exhaustion_authority",
    "equivalence_authority",
    "scientific_authority",
    "verdict_authority",
    "object_validity_authority",
    "identity_authority",
    "category_identity_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
)


class CausalCategoryAttemptRejected(ValueError):
    """The causal attempt input, archive, or terminal linkage is invalid."""


class CausalCategoryAttemptNonterminal(RuntimeError):
    """The attempt has no eligible normal-return batch/terminal root."""

    def __init__(self, detail, attempt_id, intent_manifest_id):
        super().__init__(detail)
        self.attempt_id = attempt_id
        self.intent_manifest_id = intent_manifest_id
        self.scientific_verdict = None
        self.release_authority = False
        self.writer_authority = False
        self.product_authority = False


class CausalCategoryAttemptNoNormalReturn(CausalCategoryAttemptNonterminal):
    """The process returned, but the solver boundary was not COMPLETED."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _document_id(prefix, tag, schema, body):
    return prefix + _sha256(CI.canonical_bytes([tag, schema, body]))


def _reference_matches_raw(reference, raw, label):
    if not isinstance(raw, bytes):
        raise CausalCategoryAttemptRejected(label + " is not exact bytes")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            label + " has an invalid artifact reference") from exc
    if expected != reference:
        raise CausalCategoryAttemptRejected(
            label + " bytes differ from their exact reference")


def _parse_canonical(raw, label):
    if not isinstance(raw, bytes):
        raise CausalCategoryAttemptRejected(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            label + " is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalCategoryAttemptRejected(
            label + " is not canonical exact JSON")
    return document


@functools.lru_cache(maxsize=2)
def _schema_validator(schema):
    try:
        with open(_SCHEMA_PATHS[schema], encoding="utf-8") as handle:
            document = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(document)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise CausalCategoryAttemptRejected(
            "causal attempt schema is unavailable or invalid") from exc
    return jsonschema.Draft202012Validator(document)


def _schema_validate(document, schema):
    try:
        CI.canonical_bytes(document)
        _schema_validator(schema).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise CausalCategoryAttemptRejected(
            schema + " structural contract rejected the document") from exc


def _validate_no_authority(body):
    if body.get("scientific_verdict") != "NONE":
        raise CausalCategoryAttemptRejected(
            "causal attempt acquired a scientific verdict")
    for field in _FALSE_AUTHORITY_FIELDS:
        if body.get(field) is not False:
            raise CausalCategoryAttemptRejected(
                "causal attempt crossed authority field " + field)
    if any(
            value is not False
            for field, value in body.items()
            if field.endswith("_authority")):
        raise CausalCategoryAttemptRejected(
            "causal attempt acquired an undeclared authority")


def validate_intent(document):
    _schema_validate(document, INTENT_SCHEMA)
    body = document["body"]
    expected = _expected_intent_id(body)
    if document["attempt_id"] != expected:
        raise CausalCategoryAttemptRejected(
            "causal attempt intent identity is stale")
    _validate_no_authority(body)
    if body["producer_components"] != sorted(
            body["producer_components"], key=lambda row: row["role"]):
        raise CausalCategoryAttemptRejected(
            "causal producer components are not in canonical order")
    component_roles = [row["role"] for row in body["producer_components"]]
    expected_component_roles = [
        "python_causal_supervisor", "python_proposal_adapter",
        "julia_category_driver", "julia_project", "julia_manifest",
    ]
    if body["mode"] == "fusion_atlas":
        expected_component_roles.append(
            "python_fusion_coverage_candidate_builder")
    expected_component_roles.sort()
    if (
            len(component_roles) != len(set(component_roles)) or
            component_roles != expected_component_roles):
        raise CausalCategoryAttemptRejected(
            "causal intent producer component roles are incomplete or repeated")
    references = [
        body["request_reference"], *body["input_artifacts"],
        *(row["artifact"] for row in body["producer_components"])]
    if body["producer_session_binding"] is not None:
        references.append(body["producer_session_binding"])
    upstream = body["upstream_parent_binding"]
    if upstream is not None:
        references.extend((
            upstream["parent_attempt_terminal"],
            upstream["parent_selection_qualification"],
        ))
    ids = []
    for reference in references:
        try:
            CONTRACT._validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalCategoryAttemptRejected(
                "causal intent contains an invalid artifact reference") from exc
        ids.append(reference["artifact_id"])
    if len(ids) != len(set(ids)):
        raise CausalCategoryAttemptRejected(
            "causal intent repeats one bound artifact")
    if body["request_reference"]["artifact_schema"] != CONTRACT.REQUEST_SCHEMA:
        raise CausalCategoryAttemptRejected(
            "causal intent request has the wrong profile")
    persistent = body["producer_session_binding"] is not None
    if persistent:
        session_binding = body["producer_session_binding"]
        contract = _PERSISTENT_SESSION_CONTRACTS.get(
            session_binding["artifact_schema"])
        if (
                contract is None or
                body["mode"] not in contract[5] or
                body["command_profile"] != contract[2] or
                body["invocation_topology_profile"] != contract[3] or
                body["process_failure_model"] != contract[4] or
                body["selected_component_bytes_bound"] is not False):
            raise CausalCategoryAttemptRejected(
                "persistent causal intent changed its request topology")
    elif (
            body["command_profile"] !=
                "julia-category-driver-no-startup-no-history@v1" or
            body["invocation_topology_profile"] !=
                "direct-single-producer-invocation@v1" or
            body["process_failure_model"] !=
                "one-supervised-local-subprocess-candidate" or
            body["selected_component_bytes_bound"] is not True):
        raise CausalCategoryAttemptRejected(
            "one-shot causal intent changed its process topology")
    expected_routes = {
        "fusion": {"scalar-pentagon-normal-return-batch@v1"},
        "fusion_atlas": {
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"},
        "braiding": {
            "scalar-hexagon-normal-return-batch@v1",
            "scalar-hexagon-enumeration-normal-return-batch@v1"},
    }[body["mode"]]
    if body["solver_route_profile"] not in expected_routes:
        raise CausalCategoryAttemptRejected(
            "causal intent mode and route differ")
    input_schemas = [
        row["artifact_schema"] for row in body["input_artifacts"]]
    expected_input_schemas = (
        ["complete-exact-n-presentation@v1"]
        if body["mode"] in {"fusion", "fusion_atlas"} else
        [ADAPTER.FUSION_PRESENTATION_PROFILE, CONTRACT.RECEIPT_SCHEMA])
    if input_schemas != expected_input_schemas:
        raise CausalCategoryAttemptRejected(
            "causal intent has the wrong exact input profile set")
    if body["mode"] in {"fusion", "fusion_atlas"} and upstream is not None:
        raise CausalCategoryAttemptRejected(
            "scalar F attempt unexpectedly acquired an upstream parent")
    if body["mode"] == "braiding":
        if upstream is None:
            raise CausalCategoryAttemptRejected(
                "scalar R attempt lacks its archive-qualified F parent")
        for field in (
                "parent_attempt_terminal",
                "parent_selection_qualification", "parent_presentation",
                "positive_parent_receipt"):
            try:
                CONTRACT._validate_artifact_reference(upstream[field])
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalCategoryAttemptRejected(
                    "scalar R parent binding contains an invalid reference") \
                    from exc
        if (
                upstream["parent_attempt_terminal"]["artifact_schema"] !=
                    TERMINAL_SCHEMA or
                upstream["parent_selection_qualification"][
                    "artifact_schema"] != BATCH_ARCHIVE.SELECTION_SCHEMA or
                upstream["parent_presentation"]["artifact_schema"] !=
                    ADAPTER.FUSION_PRESENTATION_PROFILE or
                upstream["positive_parent_receipt"]["artifact_schema"] !=
                    CONTRACT.RECEIPT_SCHEMA or
                body["input_artifacts"] != [
                    upstream["parent_presentation"],
                    upstream["positive_parent_receipt"]]):
            raise CausalCategoryAttemptRejected(
                "scalar R parent binding differs from its exact request inputs")
    if (
            not isinstance(body["attempt_nonce"], str) or
            not _OPAQUE.fullmatch(body["attempt_nonce"])):
        raise CausalCategoryAttemptRejected(
            "attempt nonce is not an opaque portable identifier")
    return document


def loads_intent(raw):
    return validate_intent(_parse_canonical(raw, "causal attempt intent"))


def intent_reference(document):
    validate_intent(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["attempt_id"], INTENT_SCHEMA, raw)


def validate_terminal(document):
    _schema_validate(document, TERMINAL_SCHEMA)
    body = document["body"]
    expected = _document_id(
        _TERMINAL_PREFIX, _TERMINAL_TAG, TERMINAL_SCHEMA, body)
    if document["terminal_id"] != expected:
        raise CausalCategoryAttemptRejected(
            "causal attempt terminal identity is stale")
    _validate_no_authority(body)
    persistent = body["invocation_topology_profile"] in _PERSISTENT_TOPOLOGIES
    if (
            body["producer_declared_execution_outcome"] != "COMPLETED" or
            body["request_dispatch_observed_after_intent"] is not True or
            body["request_normal_return_observed"] is not True or
            body["producer_launch_observed"] is persistent or
            body["producer_zero_exit_observed"] is persistent or
            body["producer_normal_return_causally_observed"] is persistent or
            body["complete_batch_archived_before_terminal"] is not True or
            body["fresh_batch_archive_replayed_before_terminal"] is not True or
            body["category_verifier_invoked_before_terminal"] is not False):
        raise CausalCategoryAttemptRejected(
            "terminal attempt changed its strict execution ordering")
    if persistent:
        if body["process_boundary_outcome"] != "PROCESS_REMAINS_SESSION_SCOPED":
            raise CausalCategoryAttemptRejected(
                "persistent terminal invented a process-return observation")
    elif (
            body["process_boundary_outcome"] != "NORMAL_RETURN" or
            body["persistent_worker_alive_after_response_observed"] is not
                False):
        raise CausalCategoryAttemptRejected(
            "one-shot terminal changed its process-return observation")
    for field in (
            "intent_root", "batch_archive_root", "request_reference"):
        try:
            CONTRACT._validate_artifact_reference(body[field])
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalCategoryAttemptRejected(
                "terminal attempt contains an invalid exact reference") from exc
    if (
            body["intent_root"]["artifact_id"] != body["attempt_id"] or
            body["intent_root"]["artifact_schema"] != INTENT_SCHEMA or
            body["batch_archive_root"]["artifact_schema"] !=
                BATCH_ARCHIVE.ROOT_SCHEMA or
            body["request_reference"]["artifact_schema"] !=
                CONTRACT.REQUEST_SCHEMA):
        raise CausalCategoryAttemptRejected(
            "terminal attempt changed an exact typed root")
    expected_routes = {
        "fusion": {"scalar-pentagon-normal-return-batch@v1"},
        "fusion_atlas": {
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"},
        "braiding": {
            "scalar-hexagon-normal-return-batch@v1",
            "scalar-hexagon-enumeration-normal-return-batch@v1"},
    }[body["mode"]]
    if body["solver_route_profile"] not in expected_routes:
        raise CausalCategoryAttemptRejected(
            "terminal attempt mode and route differ")
    return document


def loads_terminal(raw):
    return validate_terminal(_parse_canonical(raw, "causal attempt terminal"))


def terminal_reference(document):
    validate_terminal(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["terminal_id"], TERMINAL_SCHEMA, raw)


def _component_reference(role, path):
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CausalCategoryAttemptRejected(
            "causal producer component is unavailable") from exc
    artifact_id = _COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
        _COMPONENT_TAG, role, len(raw), _sha256(raw)]))
    return CONTRACT.artifact_reference(
        artifact_id, COMPONENT_SCHEMA, raw,
        media_type="application/octet-stream"), raw


def _producer_components(mode):
    paths = [
        ("python_causal_supervisor", __file__),
        ("python_proposal_adapter", ADAPTER.__file__),
        ("julia_category_driver", ADAPTER._CATEGORY_DRIVER),
        ("julia_project", os.path.join(_HERE, "jl", "Project.toml")),
        ("julia_manifest", os.path.join(_HERE, "jl", "Manifest.toml")),
    ]
    if mode == "fusion_atlas":
        # The atlas adapter constructs and retains a coverage candidate after
        # the Julia producer returns.  Freeze those exact builder bytes in the
        # prelaunch intent; otherwise the archived batch could depend on code
        # that was not bound before launch.
        paths.append((
            "python_fusion_coverage_candidate_builder",
            ADAPTER.F_COVERAGE.__file__))
    values = [
        (role, *_component_reference(role, path)) for role, path in paths]
    values.sort(key=lambda item: item[0])
    return tuple(values)


def _generic_json(raw):
    return _parse_canonical(raw, "causal attempt JSON dependency")


def _request_document(raw):
    try:
        return CONTRACT.loads_exact_document(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "causal attempt request is not an exact solver request") from exc


def _spec_document(raw):
    try:
        return ADAPTER._exact_spec(raw, "causal attempt presentation input")
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "causal attempt presentation input is invalid") from exc


def _receipt_document(raw):
    document = _parse_canonical(raw, "causal attempt parent receipt")
    try:
        CONTRACT.validate_verification_receipt(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "causal attempt parent receipt is invalid") from exc
    return document


def _component_bytes(raw):
    if not isinstance(raw, bytes):
        raise CausalCategoryAttemptRejected(
            "causal producer component is not exact bytes")
    return raw


def _intent_occurrences(document):
    values = [document["body"]["request_reference"]]
    values.extend(document["body"]["input_artifacts"])
    values.extend(
        row["artifact"] for row in document["body"]["producer_components"])
    if document["body"]["producer_session_binding"] is not None:
        values.append(document["body"]["producer_session_binding"])
    upstream = document["body"]["upstream_parent_binding"]
    if upstream is not None:
        values.extend((
            upstream["parent_attempt_terminal"],
            upstream["parent_selection_qualification"],
        ))
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="bound_artifact", occurrence="artifact-%08d" % index,
            reference=reference)
        for index, reference in enumerate(values)
    )


def _terminal_occurrences(document):
    return (
        CLOSURE.DependencyOccurrence(
            role="intent_snapshot", occurrence="intent-00000001",
            reference=document["body"]["intent_root"]),
        CLOSURE.DependencyOccurrence(
            role="batch_root_snapshot", occurrence="batch-00000001",
            reference=document["body"]["batch_archive_root"]),
    )


def _profile(schema, media_type, rules, loader, extractor, identity):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type=media_type,
        byte_validation_profile=(
            "autotqft-exact-json@v1"
            if media_type == "application/json" else
            "autotqft-exact-bytes@v1"),
        identity_validation_profile=identity,
        dependency_extraction_profile=(
            "causal-attempt-dependencies@candidate-v1" if rules else
            "no-dependencies@v1"),
        dependency_rules=rules,
        validator=loader,
        dependency_extractor=extractor)


@functools.lru_cache(maxsize=1)
def _intent_registry():
    loaders = {
        CONTRACT.REQUEST_SCHEMA: _request_document,
        CONTRACT.RECEIPT_SCHEMA: _receipt_document,
        "complete-exact-n-presentation@v1": _spec_document,
        ADAPTER.FUSION_PRESENTATION_PROFILE: _spec_document,
        TERMINAL_SCHEMA: loads_terminal,
        BATCH_ARCHIVE.SELECTION_SCHEMA:
            BATCH_ARCHIVE.loads_selection_qualification,
        PROPOSAL_CAMPAIGN.SNAPSHOT_SCHEMA:
            PROPOSAL_CAMPAIGN.loads_snapshot_manifest,
        PROFILED_CAMPAIGN.SNAPSHOT_SCHEMA:
            PROFILED_CAMPAIGN.loads_snapshot_manifest,
    }
    json_schemas = tuple(loaders)
    profiles = [
        _profile(
            INTENT_SCHEMA, "application/json",
            (("bound_artifact", (*json_schemas, COMPONENT_SCHEMA)),),
            loads_intent, _intent_occurrences,
            "causal-attempt-intent-content-address@candidate-v1"),
        _profile(
            COMPONENT_SCHEMA, "application/octet-stream", (),
            _component_bytes, lambda _raw: (),
            "producer-component-content-address@candidate-v1"),
    ]
    profiles.extend(
        _profile(
            schema, "application/json", (), loaders[schema],
            lambda _document: (),
            "intent-bound-json-content-address@candidate-v1")
        for schema in json_schemas)
    return CLOSURE.compile_candidate_profile_registry(profiles)


@functools.lru_cache(maxsize=1)
def _terminal_registry():
    return CLOSURE.compile_candidate_profile_registry((
        _profile(
            TERMINAL_SCHEMA, "application/json",
            (("intent_snapshot", (INTENT_SCHEMA,)),
             ("batch_root_snapshot", (BATCH_ARCHIVE.ROOT_SCHEMA,))),
            loads_terminal, _terminal_occurrences,
            "causal-attempt-terminal-content-address@candidate-v1"),
        _profile(
            INTENT_SCHEMA, "application/json", (), loads_intent,
            lambda _document: (),
            "cross-archive-intent-snapshot-content-address@candidate-v1"),
        _profile(
            BATCH_ARCHIVE.ROOT_SCHEMA, "application/json", (),
            BATCH_ARCHIVE.loads_archive_root, lambda _document: (),
            "cross-archive-batch-root-snapshot-content-address@candidate-v1"),
    ))


def _archive_root_files(path):
    roots = os.path.join(path, "roots")
    if not os.path.isdir(roots):
        return ()
    return tuple(sorted(
        name for name in os.listdir(roots) if not name.startswith(".")))


def _new_attempt_directory(base_directory, attempt_id):
    try:
        base = ARCHIVE._ensure_directory(base_directory)
    except (OSError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "causal attempt store is unavailable") from exc
    name = "attempt-" + _sha256(attempt_id.encode("ascii"))
    path = os.path.join(base, name)
    try:
        os.mkdir(path)
        ARCHIVE._fsync_directory(base)
    except FileExistsError as exc:
        raise CausalCategoryAttemptRejected(
            "attempt identity/nonce was already allocated; retry requires a "
            "new nonce") from exc
    except OSError as exc:
        raise CausalCategoryAttemptRejected(
            "causal attempt directory could not be allocated") from exc
    return path


def _attempt_directory(base_directory, attempt_id):
    return os.path.join(
        os.path.abspath(base_directory),
        "attempt-" + _sha256(attempt_id.encode("ascii")))


def _worker_stderr_reference(stderr_raw):
    artifact_id = _WORKER_STDERR_PREFIX + _sha256(CI.canonical_bytes([
        _WORKER_STDERR_TAG, len(stderr_raw), _sha256(stderr_raw)]))
    return CONTRACT.artifact_reference(
        artifact_id, PERSISTENT_WORKER_STDERR_SCHEMA, stderr_raw,
        media_type="application/octet-stream")


def _open_persistent_worker_progress_log(attempt_directory):
    """Open one verdict-inert request progress stream if storage permits."""
    operational_directory = os.path.join(attempt_directory, "operational")
    try:
        os.mkdir(operational_directory)
        ARCHIVE._fsync_directory(attempt_directory)
        handle = open(
            os.path.join(operational_directory, "producer-progress.jsonl"),
            "xb", buffering=0)
    except OSError:
        return None
    return handle


def _close_persistent_worker_progress_log(handle, attempt_directory):
    """Best-effort close; progress durability never changes a science result."""
    if handle is None:
        return
    try:
        os.fsync(handle.fileno())
    except OSError:
        pass
    try:
        handle.close()
    except OSError:
        pass
    try:
        ARCHIVE._fsync_directory(os.path.join(attempt_directory, "operational"))
        ARCHIVE._fsync_directory(attempt_directory)
    except OSError:
        pass


def _write_persistent_worker_progress_event(handle, event):
    """Append one complete canonical line or raise to disable this observer."""
    pending = memoryview(CI.canonical_bytes(event) + b"\n")
    while pending:
        written = handle.write(pending)
        if written is None or written <= 0:
            raise OSError("persistent worker progress write did not advance")
        pending = pending[written:]


def _validate_persistent_worker_exit_observation(document, stderr_raw):
    if not isinstance(stderr_raw, bytes):
        raise CausalCategoryAttemptRejected(
            "persistent worker stderr is not exact bytes")
    required = {
        "schema", "canonicalizer", "digest_algorithm", "observation_id",
        "body",
    }
    body_required = {
        "authority", "attempt_id", "intent_archive_manifest_id",
        "producer_session_id", "invocation_ordinal", "observation_phase",
        "wait_status_kind", "process_returncode", "exit_code",
        "signal_number", "stderr_artifact",
        "request_identity_influence", "proposal_result_identity_influence",
        "batch_published", "terminal_published", "scientific_verdict",
        "scientific_authority", "coverage_authority", "identity_authority",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != PERSISTENT_WORKER_EXIT_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != body_required):
        raise CausalCategoryAttemptRejected(
            "persistent worker exit observation changed shape")
    body = document["body"]
    if (
            body["authority"] !=
                "operational_worker_exit_only_no_request_or_result_identity_"
                "no_scientific_or_lifecycle_authority" or
            not isinstance(body["attempt_id"], str) or
            not body["attempt_id"].startswith(_INTENT_PREFIX) or
            not isinstance(body["intent_archive_manifest_id"], str) or
            not body["intent_archive_manifest_id"] or
            not isinstance(body["producer_session_id"], str) or
            not body["producer_session_id"].startswith(
                "causal-proposal-campaign-session-sha256-") or
            isinstance(body["invocation_ordinal"], bool) or
            not isinstance(body["invocation_ordinal"], int) or
            body["invocation_ordinal"] <= 0 or
            body["observation_phase"] !=
                "after_durable_intent_before_valid_response" or
            isinstance(body["process_returncode"], bool) or
            not isinstance(body["process_returncode"], int) or
            body["request_identity_influence"] is not False or
            body["proposal_result_identity_influence"] is not False or
            body["batch_published"] is not False or
            body["terminal_published"] is not False or
            body["scientific_verdict"] != "NONE" or
            any(body[field] is not False for field in (
                "scientific_authority", "coverage_authority",
                "identity_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority"))):
        raise CausalCategoryAttemptRejected(
            "persistent worker exit observation crossed its authority boundary")
    if body["wait_status_kind"] == "EXIT_CODE":
        if (
                isinstance(body["exit_code"], bool) or
                not isinstance(body["exit_code"], int) or
                body["exit_code"] < 0 or
                body["signal_number"] is not None or
                body["process_returncode"] != body["exit_code"]):
            raise CausalCategoryAttemptRejected(
                "persistent worker exit code observation is inconsistent")
    elif body["wait_status_kind"] == "SIGNAL":
        if (
                body["exit_code"] is not None or
                isinstance(body["signal_number"], bool) or
                not isinstance(body["signal_number"], int) or
                body["signal_number"] <= 0 or
                body["process_returncode"] != -body["signal_number"]):
            raise CausalCategoryAttemptRejected(
                "persistent worker signal observation is inconsistent")
    else:
        raise CausalCategoryAttemptRejected(
            "persistent worker wait status is unsupported")
    try:
        CONTRACT._validate_artifact_reference(body["stderr_artifact"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "persistent worker stderr reference is invalid") from exc
    expected_stderr = _worker_stderr_reference(stderr_raw)
    if body["stderr_artifact"] != expected_stderr:
        raise CausalCategoryAttemptRejected(
            "persistent worker stderr bytes differ from their exact reference")
    expected_id = _document_id(
        _WORKER_EXIT_PREFIX, _WORKER_EXIT_TAG,
        PERSISTENT_WORKER_EXIT_SCHEMA, body)
    if document["observation_id"] != expected_id:
        raise CausalCategoryAttemptRejected(
            "persistent worker exit observation identity is stale")
    return document


def _publish_persistent_worker_exit_observation(
        intent, intent_manifest_id, worker_exit, attempt_directory):
    if (
            not isinstance(worker_exit, dict) or
            set(worker_exit) != {
                "producer_session_id", "request_ordinal",
                "wait_status_kind", "process_returncode", "exit_code",
                "signal_number", "stderr_raw"} or
            worker_exit["producer_session_id"] !=
                intent["body"]["producer_session_binding"]["artifact_id"] or
            worker_exit["request_ordinal"] !=
                intent["body"]["invocation_ordinal"]):
        raise CausalCategoryAttemptRejected(
            "persistent worker exit differs from its durable intent")
    stderr_raw = worker_exit["stderr_raw"]
    stderr_reference = _worker_stderr_reference(stderr_raw)
    body = {
        "authority": (
            "operational_worker_exit_only_no_request_or_result_identity_no_"
            "scientific_or_lifecycle_authority"),
        "attempt_id": intent["attempt_id"],
        "intent_archive_manifest_id": intent_manifest_id,
        "producer_session_id": worker_exit["producer_session_id"],
        "invocation_ordinal": worker_exit["request_ordinal"],
        "observation_phase": "after_durable_intent_before_valid_response",
        "wait_status_kind": worker_exit["wait_status_kind"],
        "process_returncode": worker_exit["process_returncode"],
        "exit_code": worker_exit["exit_code"],
        "signal_number": worker_exit["signal_number"],
        "stderr_artifact": stderr_reference,
        "request_identity_influence": False,
        "proposal_result_identity_influence": False,
        "batch_published": False,
        "terminal_published": False,
        "scientific_verdict": "NONE",
        "scientific_authority": False,
        "coverage_authority": False,
        "identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": PERSISTENT_WORKER_EXIT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "observation_id": _document_id(
            _WORKER_EXIT_PREFIX, _WORKER_EXIT_TAG,
            PERSISTENT_WORKER_EXIT_SCHEMA, body),
        "body": body,
    }
    _validate_persistent_worker_exit_observation(document, stderr_raw)
    operational_directory = os.path.join(attempt_directory, "operational")
    try:
        try:
            os.mkdir(operational_directory)
            ARCHIVE._fsync_directory(attempt_directory)
        except FileExistsError:
            if (
                    os.path.islink(operational_directory) or
                    not os.path.isdir(operational_directory)):
                raise CausalCategoryAttemptRejected(
                    "persistent worker operational directory changed kind")
        ARCHIVE._write_new_fsynced(
            os.path.join(operational_directory, "worker.stderr.log"),
            stderr_raw)
        ARCHIVE._fsync_directory(operational_directory)
        ARCHIVE._write_new_fsynced(
            os.path.join(operational_directory, "worker-exit.json"),
            CI.canonical_bytes(document))
        ARCHIVE._fsync_directory(operational_directory)
        ARCHIVE._fsync_directory(attempt_directory)
    except OSError as exc:
        raise CausalCategoryAttemptRejected(
            "persistent worker exit observation could not be published") \
            from exc
    reopened = load_persistent_worker_exit_observation(
        os.path.dirname(attempt_directory), intent["attempt_id"])
    if reopened != document:
        raise CausalCategoryAttemptRejected(
            "persistent worker exit observation did not reopen exactly")
    return document


def load_persistent_worker_exit_observation(base_directory, attempt_id):
    """Reopen one operational-only worker exit without reading science state."""
    directory = os.path.join(
        _attempt_directory(base_directory, attempt_id), "operational")
    try:
        with open(os.path.join(directory, "worker.stderr.log"), "rb") as handle:
            stderr_raw = handle.read()
        with open(os.path.join(directory, "worker-exit.json"), "rb") as handle:
            document_raw = handle.read()
    except OSError as exc:
        raise CausalCategoryAttemptRejected(
            "persistent worker exit observation is incomplete") from exc
    document = _parse_canonical(
        document_raw, "persistent worker exit observation")
    return _copy_exact(_validate_persistent_worker_exit_observation(
        document, stderr_raw))


def _build_intent(
        prepared, attempt_nonce, invocation_ordinal, retry_of_attempt_id,
        upstream_parent, proposal_session):
    if (
            not isinstance(attempt_nonce, str) or
            not _OPAQUE.fullmatch(attempt_nonce)):
        raise CausalCategoryAttemptRejected(
            "attempt nonce must be a nonempty opaque portable identifier")
    if (
            isinstance(invocation_ordinal, bool) or
            not isinstance(invocation_ordinal, int) or
            invocation_ordinal <= 0):
        raise CausalCategoryAttemptRejected(
            "invocation ordinal must be a positive integer")
    if retry_of_attempt_id is not None and (
            not isinstance(retry_of_attempt_id, str) or
            not retry_of_attempt_id.startswith(_INTENT_PREFIX)):
        raise CausalCategoryAttemptRejected(
            "retry predecessor is not a causal attempt identity")
    request = prepared["request"]
    request_raw = CI.canonical_bytes(request)
    request_reference = CONTRACT.document_reference(request)
    components = _producer_components(prepared["mode"])
    if proposal_session is None:
        producer_session_binding = None
        command_profile = "julia-category-driver-no-startup-no-history@v1"
        invocation_topology = "direct-single-producer-invocation@v1"
        process_failure_model = "one-supervised-local-subprocess-candidate"
    else:
        contract = next((
            value for value in _PERSISTENT_SESSION_CONTRACTS.values()
            if type(proposal_session) is value[0]), None)
        if (
                contract is None or
                prepared["mode"] not in contract[5] or
                proposal_session.next_request_ordinal != invocation_ordinal):
            raise CausalCategoryAttemptRejected(
                "persistent proposal session does not match this request")
        producer_session_binding = CONTRACT.artifact_reference(
            proposal_session.session_id,
            proposal_session.snapshot_manifest["schema"],
            proposal_session.snapshot_manifest_raw)
        command_profile = contract[2]
        invocation_topology = contract[3]
        process_failure_model = contract[4]
    body = {
        "authority": INTENT_AUTHORITY,
        "attempt_nonce": attempt_nonce,
        "invocation_ordinal": invocation_ordinal,
        "retry_of_attempt_id": retry_of_attempt_id,
        "lane": prepared["lane"],
        "mode": prepared["mode"],
        "solver_route_profile": prepared["route"],
        "source_mode": prepared["source_mode"],
        "request_reference": request_reference,
        "input_artifacts": _copy_exact(prepared["input_artifacts"]),
        "upstream_parent_binding": (
            None if upstream_parent is None else
            _copy_exact(upstream_parent["binding"])),
        "producer_session_binding": (
            None if producer_session_binding is None else
            _copy_exact(producer_session_binding)),
        "producer_components": [
            {"role": role, "artifact": _copy_exact(reference)}
            for role, reference, _raw in components],
        "command_profile": command_profile,
        "invocation_topology_profile": invocation_topology,
        "retention_profile": "normal-return-batch-archive-atomic@v1",
        "acknowledged_prefix_profile": "not-selected-for-this-direct-route",
        "rng_profile": "producer-rng-closure-not-yet-established",
        "operational_controls": _copy_exact(
            request["body"]["operational_controls"]),
        "storage_failure_model": (
            "local-single-host-owner-writable-filesystem-fsync-candidate"),
        "process_failure_model": process_failure_model,
        "selected_component_bytes_bound": proposal_session is None,
        "complete_source_closure_established": False,
        "complete_runtime_closure_established": False,
        "complete_environment_closure_established": False,
        "producer_launch_observed": False,
        "producer_return_observed": False,
        "scientific_verdict": "NONE",
    }
    body.update({field: False for field in _FALSE_AUTHORITY_FIELDS})
    attempt_id = _document_id(
        _INTENT_PREFIX, _INTENT_TAG, INTENT_SCHEMA, body)
    document = {
        "schema": INTENT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "attempt_id": attempt_id,
        "body": body,
    }
    return document, request_raw, components


def _expected_intent_id(body):
    return _document_id(
        _INTENT_PREFIX, _INTENT_TAG, INTENT_SCHEMA, body)


def _publish_intent(
        intent, request_raw, prepared, components, upstream_parent,
        proposal_session, directory):
    intent_raw = CI.canonical_bytes(intent)
    intent_ref = CONTRACT.artifact_reference(
        intent["attempt_id"], INTENT_SCHEMA, intent_raw)
    assignments = [(intent_ref, intent_raw)]
    assignments.append((intent["body"]["request_reference"], request_raw))
    input_raw_by_id = {
        reference["artifact_id"]: raw
        for reference, raw in prepared["retained_input_bytes"]}
    assignments.extend(
        (reference, input_raw_by_id[reference["artifact_id"]])
        for reference in intent["body"]["input_artifacts"])
    assignments.extend(
        (reference, raw) for _role, reference, raw in components)
    if proposal_session is not None:
        assignments.append((
            intent["body"]["producer_session_binding"],
            proposal_session.snapshot_manifest_raw))
    if upstream_parent is not None:
        assignments.extend(upstream_parent["retained_snapshot_bytes"])
    registry = _intent_registry()
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [intent_ref], assignments, registry)
        session = ARCHIVE.open_archive_session(registry)
        result = session.archive(resolved, directory)
        loaded = session.load(directory, result["manifest_id"])
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "prelaunch intent could not be durably published and reopened") \
            from exc
    if (
            result["root_publication"] != "PUBLISHED" or
            loaded.root_ids != (intent["attempt_id"],) or
            loaded.artifact_bytes(intent["attempt_id"]) != intent_raw):
        raise CausalCategoryAttemptRejected(
            "prelaunch intent publication did not establish a new exact root")
    _validate_loaded_intent_closure(loaded)
    return result["manifest_id"], intent_ref, intent_raw


def _validate_loaded_intent_closure(loaded):
    if not isinstance(loaded, CLOSURE.ResolvedArtifactClosure):
        raise CausalCategoryAttemptRejected(
            "prelaunch intent did not reopen as a resolved closure")
    if len(loaded.root_ids) != 1:
        raise CausalCategoryAttemptRejected(
            "prelaunch intent archive has multiple roots")
    intent_id = loaded.root_ids[0]
    intent = loads_intent(loaded.artifact_bytes(intent_id))
    body = intent["body"]
    request_reference = body["request_reference"]
    try:
        request_raw = loaded.artifact_bytes(request_reference["artifact_id"])
        _reference_matches_raw(
            request_reference, request_raw, "archived intent request")
        request = CONTRACT.loads_exact_document(request_raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "archived intent request did not reopen exactly") from exc
    request_body = request["body"]
    if (
            CONTRACT.document_reference(request) != request_reference or
            body["solver_route_profile"] !=
                request_body["solver_route_profile"] or
            body["source_mode"] != request_body["source_mode"] or
            body["input_artifacts"] != request_body["input_artifacts"] or
            body["operational_controls"] !=
                request_body["operational_controls"]):
        raise CausalCategoryAttemptRejected(
            "prelaunch intent differs from its archived exact request")
    for reference in body["input_artifacts"]:
        try:
            raw = loaded.artifact_bytes(reference["artifact_id"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalCategoryAttemptRejected(
                "prelaunch intent omitted a bound exact artifact") from exc
        _reference_matches_raw(reference, raw, "prelaunch bound artifact")
    for row in body["producer_components"]:
        reference = row["artifact"]
        try:
            raw = loaded.artifact_bytes(reference["artifact_id"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalCategoryAttemptRejected(
                "prelaunch intent omitted a producer component") from exc
        _reference_matches_raw(reference, raw, "producer component")
        expected_id = _COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
            _COMPONENT_TAG, row["role"], len(raw), _sha256(raw)]))
        if reference["artifact_id"] != expected_id:
            raise CausalCategoryAttemptRejected(
                "producer component role/address binding is stale")
    session_reference = body["producer_session_binding"]
    if session_reference is not None:
        try:
            raw = loaded.artifact_bytes(session_reference["artifact_id"])
            _reference_matches_raw(
                session_reference, raw, "persistent producer session snapshot")
            contract = _PERSISTENT_SESSION_CONTRACTS.get(
                session_reference["artifact_schema"])
            if contract is None:
                raise CausalCategoryAttemptRejected(
                    "persistent producer session schema is unsupported")
            session_manifest = contract[1](raw)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalCategoryAttemptRejected(
                "persistent producer session snapshot is incomplete") from exc
        if session_manifest["session_id"] != session_reference["artifact_id"]:
            raise CausalCategoryAttemptRejected(
                "persistent producer session identity changed")
    upstream = body["upstream_parent_binding"]
    if upstream is not None:
        for field in (
                "parent_attempt_terminal",
                "parent_selection_qualification"):
            reference = upstream[field]
            try:
                raw = loaded.artifact_bytes(reference["artifact_id"])
            except (KeyError, TypeError, ValueError) as exc:
                raise CausalCategoryAttemptRejected(
                    "prelaunch intent omitted an upstream parent snapshot") \
                    from exc
            _reference_matches_raw(
                reference, raw, "upstream parent snapshot")
        terminal = loads_terminal(loaded.artifact_bytes(
            upstream["parent_attempt_terminal"]["artifact_id"]))
        qualification = BATCH_ARCHIVE.loads_selection_qualification(
            loaded.artifact_bytes(
                upstream["parent_selection_qualification"]["artifact_id"]))
        if (
                terminal["body"]["attempt_id"] !=
                    upstream["parent_attempt_id"] or
                qualification["body"]["selected_proposal"] !=
                    upstream["parent_presentation"] or
                qualification["body"]["batch_archive_root"] !=
                    terminal["body"]["batch_archive_root"] or
                body["input_artifacts"] != [
                    upstream["parent_presentation"],
                    upstream["positive_parent_receipt"]]):
            raise CausalCategoryAttemptRejected(
                "upstream parent snapshots differ from their exact binding")
        receipt_raw = loaded.artifact_bytes(
            upstream["positive_parent_receipt"]["artifact_id"])
        receipt = _receipt_document(receipt_raw)
        receipt_body = receipt["body"]
        if (
                CONTRACT.document_reference(receipt) !=
                    upstream["positive_parent_receipt"] or
                receipt_body["subject"] !=
                    upstream["parent_presentation"] or
                receipt_body["verifier_role"] != "primary_exact" or
                receipt_body["verification_scope"] !=
                    "one_closed_presentation" or
                receipt_body["proposition_profile"] !=
                    ADAPTER.CHILD.PARENT_PROPOSITION_PROFILE or
                receipt_body["outcome"] != "PROVED"):
            raise CausalCategoryAttemptRejected(
                "upstream parent receipt is not an exact positive F proof")
    return intent, request


def _build_terminal(
        intent, intent_manifest_id, intent_ref, batch_capability,
        batch_root_ref, *, persistent_worker_alive):
    persistent = intent["body"]["producer_session_binding"] is not None
    if persistent_worker_alive is not None and not persistent:
        raise CausalCategoryAttemptRejected(
            "one-shot terminal received a persistent-worker observation")
    body = {
        "authority": TERMINAL_AUTHORITY,
        "attempt_id": intent["attempt_id"],
        "attempt_nonce": intent["body"]["attempt_nonce"],
        "intent_root": _copy_exact(intent_ref),
        "intent_archive_manifest_id": intent_manifest_id,
        "batch_archive_root": _copy_exact(batch_root_ref),
        "batch_archive_manifest_id": batch_capability.manifest_id,
        "request_reference": _copy_exact(intent["body"]["request_reference"]),
        "lane": intent["body"]["lane"],
        "mode": intent["body"]["mode"],
        "solver_route_profile": intent["body"]["solver_route_profile"],
        "invocation_topology_profile":
            intent["body"]["invocation_topology_profile"],
        "process_boundary_outcome": (
            "PROCESS_REMAINS_SESSION_SCOPED" if persistent else
            "NORMAL_RETURN"),
        "producer_declared_execution_outcome": "COMPLETED",
        "request_dispatch_observed_after_intent": True,
        "request_normal_return_observed": True,
        "producer_launch_observed": not persistent,
        "producer_zero_exit_observed": not persistent,
        "persistent_worker_alive_after_response_observed": (
            False if persistent_worker_alive is None else
            persistent_worker_alive),
        "producer_normal_return_causally_observed": not persistent,
        "complete_batch_archived_before_terminal": True,
        "fresh_batch_archive_replayed_before_terminal": True,
        "category_verifier_invoked_before_terminal": False,
        "direct_child_invocation_count": 0,
        "causal_observation_scope": (
            "single-local-supervisor-process-order-observation-candidate"),
        "complete_source_closure_established": False,
        "complete_runtime_closure_established": False,
        "complete_environment_closure_established": False,
        "scientific_verdict": "NONE",
    }
    body.update({field: False for field in _FALSE_AUTHORITY_FIELDS})
    document = {
        "schema": TERMINAL_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "terminal_id": _document_id(
            _TERMINAL_PREFIX, _TERMINAL_TAG, TERMINAL_SCHEMA, body),
        "body": body,
    }
    return validate_terminal(document)


def _publish_terminal(
        terminal, intent_ref, intent_raw, batch_root_ref, batch_root_raw,
        directory):
    terminal_raw = CI.canonical_bytes(terminal)
    terminal_ref = terminal_reference(terminal)
    assignments = (
        (terminal_ref, terminal_raw),
        (intent_ref, intent_raw),
        (batch_root_ref, batch_root_raw),
    )
    registry = _terminal_registry()
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [terminal_ref], assignments, registry)
        session = ARCHIVE.open_archive_session(registry)
        result = session.archive(resolved, directory)
        loaded = session.load(directory, result["manifest_id"])
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "terminal causal attempt root could not be published") from exc
    if (
            result["root_publication"] != "PUBLISHED" or
            loaded.root_ids != (terminal["terminal_id"],) or
            loaded.artifact_bytes(terminal["terminal_id"]) != terminal_raw):
        raise CausalCategoryAttemptRejected(
            "terminal causal attempt publication was not a new exact root")
    return result["manifest_id"]


class CompletedCausalCategoryAttempt:
    """Process-local handle reopened from all three physical archive roots."""

    __slots__ = (
        "_base_directory", "_attempt_id", "_terminal_manifest_id",
        "_terminal_raw", "_batch_capability", "_initial_state", "_sealed")

    def __init__(
            self, base_directory, attempt_id, terminal_manifest_id,
            terminal_raw, batch_capability, initial_state, *,
            _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CausalCategoryAttemptRejected(
                "completed causal attempt lacks its archive-aware factory")
        object.__setattr__(self, "_base_directory", base_directory)
        object.__setattr__(self, "_attempt_id", attempt_id)
        object.__setattr__(self, "_terminal_manifest_id", terminal_manifest_id)
        object.__setattr__(self, "_terminal_raw", terminal_raw)
        object.__setattr__(self, "_batch_capability", batch_capability)
        object.__setattr__(self, "_initial_state", initial_state)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("completed causal attempts are immutable")

    def __reduce__(self):
        raise TypeError("completed causal attempts are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("completed causal attempts are process-local")

    @property
    def attempt_id(self):
        return self._attempt_id

    @property
    def terminal_manifest_id(self):
        return self._terminal_manifest_id

    @property
    def terminal(self):
        return loads_terminal(self._terminal_raw)

    @property
    def proposal_ids(self):
        return self._batch_capability.proposal_ids

    @property
    def scientific_authority(self):
        return False

    @property
    def causal_invocation_provenance_authority(self):
        return False

    @property
    def release_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    @property
    def product_authority(self):
        return False

    def qualify_many(self, proposal_ids=None):
        # Selection remains archive-bound and performs a fresh complete batch
        # reload.  The terminal handle itself grants no standalone authority.
        return self._batch_capability.qualify_many(proposal_ids)

    def verify_one(
            self, proposal_id, *, parent_verification=None, environment=None):
        """Fresh-open the archived batch, then run only its exact verifier."""
        return verify_one_archived_proposal(
            self, proposal_id, parent_verification=parent_verification,
            environment=environment)

    def verify_many(
            self, proposal_ids=None, *, parent_verification=None,
            environment=None, verifier_session=None):
        """Fresh-open one immutable batch, then verify each selected member."""
        return verify_many_archived_proposals(
            self, proposal_ids, parent_verification=parent_verification,
            environment=environment, verifier_session=verifier_session)

    def reopen_intent(self):
        """Freshly reopen and return the validated prelaunch intent."""
        return reopen_completed_attempt_intent(self)

    def reopen_proposal_batch(self):
        """Freshly reopen the archived normal return for CR-1 composition.

        The returned process-local batch is reconstructed only from the
        already published intent, batch, and terminal roots.  It does not
        re-run the producer or verifier and grants no persistence, coverage,
        equivalence, identity, release, writer, or product authority.
        """
        return reopen_completed_attempt_proposal_batch(self)


_FACTORY_TOKEN = object()


class ArchiveQualifiedProposalVerification:
    """Process-local verifier result bound to one fresh archived selection."""

    __slots__ = (
        "_base_directory", "_attempt_id", "_terminal_manifest_id",
        "_terminal_raw", "_proposal_id", "_qualification_raw",
        "_execution", "_route", "_sealed")

    def __init__(
            self, state, proposal_id, qualification, execution, *,
            _factory_token=None):
        if _factory_token is not _VERIFICATION_TOKEN:
            raise CausalCategoryAttemptRejected(
                "archive-qualified verification lacks its exact factory")
        object.__setattr__(self, "_base_directory", state["base_directory"])
        object.__setattr__(self, "_attempt_id", state["attempt_id"])
        object.__setattr__(
            self, "_terminal_manifest_id", state["terminal_manifest_id"])
        object.__setattr__(self, "_terminal_raw", state["terminal_raw"])
        object.__setattr__(self, "_proposal_id", proposal_id)
        object.__setattr__(
            self, "_qualification_raw", CI.canonical_bytes(qualification))
        object.__setattr__(self, "_execution", execution)
        object.__setattr__(
            self, "_route",
            state["request"]["body"]["solver_route_profile"])
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("archive-qualified verifications are immutable")

    def __reduce__(self):
        raise TypeError("archive-qualified verifications are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("archive-qualified verifications are process-local")

    @property
    def attempt_id(self):
        return self._attempt_id

    @property
    def proposal_id(self):
        return self._proposal_id

    @property
    def qualification(self):
        return BATCH_ARCHIVE.loads_selection_qualification(
            self._qualification_raw)

    @property
    def receipt(self):
        return self._execution.receipt

    @property
    def execution(self):
        # Exposed for exact CR-1 composition.  Consumers requiring the
        # archive-qualified ordering must accept this wrapper, not this raw
        # execution alone.
        return self._execution

    @property
    def verification_after_complete_archive_observed(self):
        return True

    @property
    def archive_observation_authority(self):
        return False

    @property
    def causal_invocation_provenance_authority(self):
        return False

    @property
    def scientific_authority(self):
        return False

    @property
    def release_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    @property
    def product_authority(self):
        return False


_VERIFICATION_TOKEN = object()


def _open_completed_attempt_state(
        base_directory, attempt_id, terminal_manifest_id):
    """Freshly reopen all three physical roots in one validation transaction."""
    if (
            not isinstance(attempt_id, str) or
            not attempt_id.startswith(_INTENT_PREFIX) or
            not isinstance(terminal_manifest_id, str) or not terminal_manifest_id):
        raise CausalCategoryAttemptRejected(
            "completed causal attempt locator is invalid")
    attempt_directory = _attempt_directory(base_directory, attempt_id)
    terminal_directory = os.path.join(attempt_directory, "terminal")
    terminal_session = ARCHIVE.open_archive_session(_terminal_registry())
    try:
        terminal_closure = terminal_session.load(
            terminal_directory, terminal_manifest_id)
        if len(terminal_closure.root_ids) != 1:
            raise CausalCategoryAttemptRejected(
                "terminal archive has multiple roots")
        terminal_id = terminal_closure.root_ids[0]
        terminal_raw = terminal_closure.artifact_bytes(terminal_id)
        terminal = loads_terminal(terminal_raw)
        if terminal["body"]["attempt_id"] != attempt_id:
            raise CausalCategoryAttemptRejected(
                "terminal archive belongs to another attempt")
        intent_ref = terminal["body"]["intent_root"]
        batch_root_ref = terminal["body"]["batch_archive_root"]
        if terminal_closure.artifact_reference(
                intent_ref["artifact_id"]) != intent_ref or (
                terminal_closure.artifact_reference(
                    batch_root_ref["artifact_id"]) != batch_root_ref):
            raise CausalCategoryAttemptRejected(
                "terminal cross-archive snapshots changed")
        intent_raw = terminal_closure.artifact_bytes(intent_ref["artifact_id"])
        batch_root_raw = terminal_closure.artifact_bytes(
            batch_root_ref["artifact_id"])
        _reference_matches_raw(intent_ref, intent_raw, "terminal intent snapshot")
        _reference_matches_raw(
            batch_root_ref, batch_root_raw, "terminal batch-root snapshot")

        intent_session = ARCHIVE.open_archive_session(_intent_registry())
        intent_closure = intent_session.load(
            os.path.join(attempt_directory, "intent"),
            terminal["body"]["intent_archive_manifest_id"])
        if (
                intent_closure.root_ids != (attempt_id,) or
                intent_closure.artifact_bytes(attempt_id) != intent_raw):
            raise CausalCategoryAttemptRejected(
                "fresh intent archive differs from terminal snapshot")
        intent, intent_request = _validate_loaded_intent_closure(intent_closure)
        intent_body = intent["body"]
        terminal_body = terminal["body"]
        if (
                terminal_body["attempt_nonce"] !=
                    intent_body["attempt_nonce"] or
                terminal_body["request_reference"] !=
                    intent_body["request_reference"] or
                terminal_body["lane"] != intent_body["lane"] or
                terminal_body["mode"] != intent_body["mode"] or
                terminal_body["solver_route_profile"] !=
                    intent_body["solver_route_profile"] or
                terminal_body["invocation_topology_profile"] !=
                    intent_body["invocation_topology_profile"] or
                CONTRACT.document_reference(intent_request) !=
                    terminal_body["request_reference"]):
            raise CausalCategoryAttemptRejected(
                "fresh terminal fields differ from the prelaunch intent")

        batch_directory = os.path.join(attempt_directory, "batch")
        batch_session = BATCH_ARCHIVE.open_normal_return_batch_archive_session()
        loaded_batch = batch_session._archive.load(
            batch_directory,
            terminal["body"]["batch_archive_manifest_id"])
        batch_state = BATCH_ARCHIVE._state_from_loaded_closure(loaded_batch)
        batch_capability = batch_session._fresh_capability(
            loaded_batch, batch_directory)
        if (
                batch_state["root_reference"] != batch_root_ref or
                CI.canonical_bytes(batch_state["root"]) != batch_root_raw or
                batch_state["root"]["body"]["request_reference"] !=
                    intent["body"]["request_reference"] or
                batch_state["root"]["body"]["solver_route_profile"] !=
                    intent["body"]["solver_route_profile"] or
                batch_state["request"] != intent_request):
            raise CausalCategoryAttemptRejected(
                "fresh batch archive differs from intent/terminal linkage")
    except CausalCategoryAttemptRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "completed causal attempt could not be freshly reopened") from exc
    return {
        "base_directory": os.path.abspath(base_directory),
        "attempt_id": attempt_id,
        "terminal_manifest_id": terminal_manifest_id,
        "terminal_raw": terminal_raw,
        "terminal": terminal,
        "intent": intent,
        "request": intent_request,
        "batch_state": batch_state,
        "batch_capability": batch_capability,
    }


def load_completed_attempt(base_directory, attempt_id, terminal_manifest_id):
    """Freshly reopen terminal, intent, and batch archives as one candidate."""
    state = _open_completed_attempt_state(
        base_directory, attempt_id, terminal_manifest_id)
    return CompletedCausalCategoryAttempt(
        state["base_directory"], state["attempt_id"],
        state["terminal_manifest_id"], state["terminal_raw"],
        state["batch_capability"], state, _factory_token=_FACTORY_TOKEN)


def reopen_completed_attempt_intent(completed_attempt):
    """Freshly reopen one completed attempt and expose only its exact intent.

    This is a read-only durable join primitive.  It does not rehydrate a
    proposer/verifier capability and grants no scientific or lifecycle
    authority.
    """
    if type(completed_attempt) is not CompletedCausalCategoryAttempt:
        raise CausalCategoryAttemptRejected(
            "intent reopen requires an exact completed attempt capability")
    state = _fresh_completed_attempt_state(completed_attempt)
    return _copy_exact(state["intent"])


def reopen_completed_attempt_proposal_batch(completed_attempt):
    """Reconstruct one exact proposal batch after a full physical reopen.

    CR-1 receipt closure consumes the original resolved proposal batch rather
    than a selection document or a naked verifier execution.  A completed
    causal attempt already retains every byte of that batch inside its normal-
    return archive; this adapter exposes exactly that immutable subset after
    the outer terminal/intent/batch join has been checked again.

    This is deliberately not a resume or capability-rehydration interface.
    It cannot launch work, it does not reconstruct a proposer or verifier, and
    it never treats a persisted receipt as a live verification capability.
    """
    if type(completed_attempt) is not CompletedCausalCategoryAttempt:
        raise CausalCategoryAttemptRejected(
            "proposal-batch reopen requires an exact completed attempt "
            "capability")
    state = _fresh_completed_attempt_state(completed_attempt)
    batch_state = state["batch_state"]
    request = batch_state["request"]
    bundle = batch_state["v1_bundle"]
    route = request["body"]["solver_route_profile"]
    if route not in {
            "scalar-pentagon-normal-return-batch@v1",
            "scalar-hexagon-normal-return-batch@v1"}:
        raise CausalCategoryAttemptRejected(
            "CR-1 proposal-batch reopen supports only direct scalar F/R "
            "normal returns")

    references = {}

    def retain(reference, label):
        try:
            CONTRACT._validate_artifact_reference(reference)
            raw = batch_state["resolver"][reference["artifact_id"]]
            _reference_matches_raw(reference, raw, label)
        except CausalCategoryAttemptRejected:
            raise
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalCategoryAttemptRejected(
                label + " is absent from the completed normal return") from exc
        prior = references.get(reference["artifact_id"])
        if prior is not None and prior != reference:
            raise CausalCategoryAttemptRejected(
                "proposal-batch reopen found an unequal artifact collision")
        references[reference["artifact_id"]] = _copy_exact(reference)

    retain(CONTRACT.document_reference(request), "archived solver request")
    retain(CONTRACT.artifact_reference(
        bundle["bundle_id"], CONTRACT.BUNDLE_SCHEMA,
        CI.canonical_bytes(bundle)), "archived proposal bundle")
    for reference in request["body"]["input_artifacts"]:
        retain(reference, "archived solver input")
    invocation = batch_state["invocation"]
    returns = invocation["return_batch_artifacts"]
    if len(returns) != 1:
        raise CausalCategoryAttemptRejected(
            "direct normal return changed its producer artifact count")
    retain(returns[0], "archived producer return")
    for proposal in bundle["body"]["proposals"]:
        retain(proposal["proposal_artifact"], "archived proposal")
    for reference in batch_state["origin_artifacts"]:
        retain(reference, "archived proposal origin")

    resolver = {
        artifact_id: batch_state["resolver"][artifact_id]
        for artifact_id in references
    }
    try:
        reopened = ADAPTER.ResolvedProposalBatch(
            CI.canonical_bytes(request), CI.canonical_bytes(bundle), resolver,
            "freshly reopened completed causal attempt normal return")
        # Exercise the public typed accessors before returning the handle.
        if (
                reopened.request != request or reopened.bundle != bundle or
                set(reopened.artifact_ids) != set(references) or
                reopened.proposal_ids != tuple(sorted(
                    row["proposal_artifact"]["artifact_id"]
                    for row in bundle["body"]["proposals"]))):
            raise CausalCategoryAttemptRejected(
                "reconstructed proposal batch differs from its archive")
    except CausalCategoryAttemptRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "completed proposal batch could not be reconstructed") from exc
    return reopened


def _validate_parent_matches_request(parent_execution, request):
    try:
        (
            _parent_receipt, parent_receipt_reference, parent_receipt_raw,
            parent_reference, parent_raw,
        ) = ADAPTER.CHILD._validate_parent_execution(parent_execution)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "archived R verification requires one exact positive F parent") \
            from exc
    expected = request["body"]["input_artifacts"]
    if expected != [parent_reference, parent_receipt_reference]:
        raise CausalCategoryAttemptRejected(
            "R verifier parent differs from the archived producer request")
    _reference_matches_raw(
        parent_reference, parent_raw, "archived R parent presentation")
    _reference_matches_raw(
        parent_receipt_reference, parent_receipt_raw,
        "archived R parent receipt")


def _reopen_archive_qualified_verification(verification):
    if type(verification) is not ArchiveQualifiedProposalVerification:
        raise CausalCategoryAttemptRejected(
            "upstream verification is not an exact archive-qualified result")
    state = _open_completed_attempt_state(
        verification._base_directory, verification._attempt_id,
        verification._terminal_manifest_id)
    if state["terminal_raw"] != verification._terminal_raw:
        raise CausalCategoryAttemptRejected(
            "upstream verification terminal changed on fresh reopen")
    if state["request"]["body"]["solver_route_profile"] != verification._route:
        raise CausalCategoryAttemptRejected(
            "upstream verification route changed on fresh reopen")
    batch_state = state["batch_state"]
    qualification = BATCH_ARCHIVE._qualification_from_state(
        batch_state, verification._proposal_id)
    if CI.canonical_bytes(qualification) != verification._qualification_raw:
        raise CausalCategoryAttemptRejected(
            "upstream archived selection qualification changed")
    try:
        proposal = {
            row["proposal_artifact"]["artifact_id"]: row
            for row in batch_state["v2_bundle"]["body"]["proposals"]
        }[verification._proposal_id]["proposal_artifact"]
        proposal_raw = batch_state["resolver"][verification._proposal_id]
        receipt = verification._execution.receipt
        CONTRACT.validate_verification_receipt(receipt)
        receipt_reference = CONTRACT.document_reference(receipt)
        receipt_raw = verification._execution.artifact_bytes(
            receipt["receipt_id"])
        execution_subject_raw = verification._execution.artifact_bytes(
            proposal["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "upstream verification execution closure is incomplete") from exc
    _reference_matches_raw(
        proposal, proposal_raw, "upstream archived proposal")
    _reference_matches_raw(
        receipt_reference, receipt_raw, "upstream verification receipt")
    if (
            receipt["body"]["subject"] != proposal or
            execution_subject_raw != proposal_raw):
        raise CausalCategoryAttemptRejected(
            "upstream verification subject differs from archived proposal")
    return {
        "state": state,
        "qualification": qualification,
        "proposal_reference": proposal,
        "proposal_raw": proposal_raw,
        "receipt": receipt,
        "receipt_reference": receipt_reference,
        "receipt_raw": receipt_raw,
        "execution": verification._execution,
    }


def _fusion_parent_binding(parent_verification):
    reopened = _reopen_archive_qualified_verification(parent_verification)
    if parent_verification._route not in {
            "scalar-pentagon-normal-return-batch@v1",
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
    }:
        raise CausalCategoryAttemptRejected(
            "R producer parent is not an archived scalar-F verification")
    try:
        ADAPTER.CHILD._validate_parent_execution(reopened["execution"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "R producer parent is not an exact positive F verification") \
            from exc
    state = reopened["state"]
    terminal = state["terminal"]
    terminal_raw = state["terminal_raw"]
    terminal_ref = terminal_reference(terminal)
    qualification = reopened["qualification"]
    qualification_raw = CI.canonical_bytes(qualification)
    qualification_ref = CONTRACT.artifact_reference(
        qualification["qualification_id"], BATCH_ARCHIVE.SELECTION_SCHEMA,
        qualification_raw)
    binding = {
        "parent_attempt_id": state["attempt_id"],
        "parent_attempt_terminal": terminal_ref,
        "parent_selection_qualification": qualification_ref,
        "parent_presentation": _copy_exact(
            reopened["proposal_reference"]),
        "positive_parent_receipt": _copy_exact(
            reopened["receipt_reference"]),
    }
    return {
        "binding": binding,
        "retained_snapshot_bytes": (
            (terminal_ref, terminal_raw),
            (qualification_ref, qualification_raw),
        ),
        "execution": reopened["execution"],
    }


def _verify_archived_proposal_from_state(
        state, proposal_id, *, parent_verification=None,
        prevalidated_upstream_parent=None, environment=None):
    """Verify one member derived from one already complete loaded snapshot."""
    qualification, reference, raw = _archived_selection_from_state(
        state, proposal_id)
    request = state["request"]
    body = request["body"]
    route = body["solver_route_profile"]
    if route in {
            "scalar-pentagon-normal-return-batch@v1",
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"}:
        expected_query = (
            "enumerate_declared_finite_solution_domain"
            if route ==
                "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"
            else "find_one_presentation")
        if (
                parent_verification is not None or
                body["query_kind"] != expected_query or
                body["target_profile"] != "fusion-category-validity@v1" or
                body["presentation_profile"] !=
                    ADAPTER.FUSION_PRESENTATION_PROFILE or
                reference["artifact_schema"] !=
                    ADAPTER.FUSION_PRESENTATION_PROFILE):
            raise CausalCategoryAttemptRejected(
                "archived scalar F proposal has the wrong verifier binding")
        execution = ADAPTER.OBJECT.execute_closed_presentation(
            reference, raw, "fusion_category", environment=environment)
    elif route in {
            "scalar-hexagon-normal-return-batch@v1",
            "scalar-hexagon-enumeration-normal-return-batch@v1"}:
        expected_query = (
            "enumerate_declared_finite_solution_domain"
            if route ==
                "scalar-hexagon-enumeration-normal-return-batch@v1"
            else "complete_partial_presentation")
        if (
                parent_verification is None or
                body["query_kind"] != expected_query or
                body["target_profile"] !=
                    "braided-fusion-category-validity@v1" or
                body["presentation_profile"] !=
                    ADAPTER.BRAIDED_PRESENTATION_PROFILE or
                reference["artifact_schema"] !=
                    ADAPTER.BRAIDED_PRESENTATION_PROFILE):
            raise CausalCategoryAttemptRejected(
                "archived scalar R proposal has the wrong verifier binding")
        upstream_parent = (
            prevalidated_upstream_parent
            if prevalidated_upstream_parent is not None else
            _fusion_parent_binding(parent_verification))
        if (
                state["intent"]["body"]["upstream_parent_binding"] !=
                upstream_parent["binding"]):
            raise CausalCategoryAttemptRejected(
                "R verifier parent differs from the prelaunch parent binding")
        _validate_parent_matches_request(
            upstream_parent["execution"], request)
        execution = ADAPTER.CHILD.execute_braided_child_presentation(
            upstream_parent["execution"], reference, raw,
            environment=environment)
    else:
        raise CausalCategoryAttemptRejected(
            "completed causal attempt has no registered verifier dispatch")
    return _archive_qualified_execution(
        state, proposal_id, qualification, reference, execution)


def _archived_selection_from_state(
        state, proposal_id, *, selection_indexes=None):
    """Resolve and bind one proposal without running category algebra."""
    if not isinstance(proposal_id, str) or not proposal_id:
        raise CausalCategoryAttemptRejected(
            "archive-qualified verification requires one proposal identity")
    batch_state = state["batch_state"]
    if selection_indexes is None:
        selection_indexes = BATCH_ARCHIVE._selection_indexes(batch_state)
    _root_id, proposals, _origin_references = selection_indexes
    try:
        selected = proposals[proposal_id]
        reference = selected["proposal_artifact"]
        raw = batch_state["resolver"][proposal_id]
    except KeyError as exc:
        raise CausalCategoryAttemptRejected(
            "proposal is outside the completed archived batch") from exc
    qualification = BATCH_ARCHIVE._qualification_from_state(
        batch_state, proposal_id, selection_indexes=selection_indexes)
    if (
            qualification["body"]["selected_proposal"] != reference or
            [row["artifact_id"] for row in qualification["body"][
                "selected_origin_artifacts"]] != selected["origin_ids"]):
        raise CausalCategoryAttemptRejected(
            "archive-qualified proposal owner projection changed")
    _reference_matches_raw(reference, raw, "archived selected proposal")
    return qualification, reference, raw


def _archive_qualified_execution(
        state, proposal_id, qualification, reference, execution):
    """Bind one already computed execution to its archived selection."""
    receipt = execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "archive-qualified verifier emitted an invalid receipt") from exc
    if receipt["body"]["subject"] != reference:
        raise CausalCategoryAttemptRejected(
            "archive-qualified verifier changed its exact proposal subject")
    return ArchiveQualifiedProposalVerification(
        state, proposal_id, qualification, execution,
        _factory_token=_VERIFICATION_TOKEN)


def _fresh_completed_attempt_state(completed_attempt):
    if type(completed_attempt) is not CompletedCausalCategoryAttempt:
        raise CausalCategoryAttemptRejected(
            "archive-qualified verification requires an exact completed "
            "attempt capability")
    state = completed_attempt._initial_state
    if state is None:
        state = _open_completed_attempt_state(
            completed_attempt._base_directory,
            completed_attempt._attempt_id,
            completed_attempt._terminal_manifest_id)
    else:
        # ``load_completed_attempt`` already freshly reopened all three roots
        # after terminal publication.  Consume that exact process-local state
        # once instead of immediately performing an identical physical reopen.
        # Any later verification, cross-attempt parent handoff, or persisted
        # result validation still performs its own fresh reopen.
        object.__setattr__(completed_attempt, "_initial_state", None)
    if state["terminal_raw"] != completed_attempt._terminal_raw:
        raise CausalCategoryAttemptRejected(
            "completed attempt handle differs from the fresh terminal root")
    return state


def verify_one_archived_proposal(
        completed_attempt, proposal_id, *, parent_verification=None,
        environment=None):
    """Run one exact verifier only after one complete physical batch reopen.

    The caller supplies no proposal bytes or origin list.  The selected exact
    proposal and its complete owner set are derived from the same fresh-loaded
    normal-return archive snapshot.  This handoff grants no set/coverage,
    equivalence, identity, release, writer, or product authority.
    """
    if type(completed_attempt) is not CompletedCausalCategoryAttempt:
        raise CausalCategoryAttemptRejected(
            "archive-qualified verification requires an exact completed "
            "attempt capability")
    if not isinstance(proposal_id, str) or not proposal_id:
        raise CausalCategoryAttemptRejected(
            "archive-qualified verification requires one proposal identity")
    state = _fresh_completed_attempt_state(completed_attempt)
    return _verify_archived_proposal_from_state(
        state, proposal_id, parent_verification=parent_verification,
        environment=environment)


def verify_many_archived_proposals(
        completed_attempt, proposal_ids=None, *, parent_verification=None,
        environment=None, verifier_session=None):
    """Verify selected members after one complete physical batch reopen.

    ``None`` selects the complete returned batch.  An explicit subset remains
    a subset and carries no coverage or completeness authority.  Archive,
    owner, origin, implementation-snapshot, and process setup are shared.
    C1 may be reused only for the complete canonical exact-N domain; every
    selected presentation still receives its own unchanged full C4 or C5
    mathematical evaluation and subject-bound receipt.
    """
    if type(completed_attempt) is not CompletedCausalCategoryAttempt:
        raise CausalCategoryAttemptRejected(
            "archive-qualified verification requires an exact completed "
            "attempt capability")
    if (
            verifier_session is not None and
            type(verifier_session) is not
                LOCAL_CAMPAIGN.LocalVerificationCampaignSession):
        raise CausalCategoryAttemptRejected(
            "archive-qualified verification requires the canonical persistent "
            "verifier session")
    if proposal_ids is None:
        selected_ids = None
    else:
        if not isinstance(proposal_ids, (tuple, list)):
            raise CausalCategoryAttemptRejected(
                "multi-verification proposal identities are not an exact list")
        selected_ids = tuple(proposal_ids)
        if (
                any(not isinstance(value, str) or not value
                    for value in selected_ids) or
                len(selected_ids) != len(set(selected_ids))):
            raise CausalCategoryAttemptRejected(
                "multi-verification proposal identities are invalid or repeated")
        selected_ids = tuple(sorted(selected_ids))
    state = _fresh_completed_attempt_state(completed_attempt)
    all_ids = tuple(sorted(
        row["proposal_artifact"]["artifact_id"]
        for row in state["batch_state"]["v2_bundle"]["body"]["proposals"]))
    if selected_ids is None:
        selected_ids = all_ids
    if not set(selected_ids).issubset(all_ids):
        raise CausalCategoryAttemptRejected(
            "multi-verification contains a proposal outside the archived batch")
    if not selected_ids:
        return ()

    selection_indexes = BATCH_ARCHIVE._selection_indexes(
        state["batch_state"])
    selections = tuple(
        _archived_selection_from_state(
            state, proposal_id, selection_indexes=selection_indexes)
        for proposal_id in selected_ids)
    request = state["request"]
    body = request["body"]
    route = body["solver_route_profile"]
    upstream_parent = None
    if route in {
            "scalar-pentagon-normal-return-batch@v1",
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"}:
        expected_query = (
            "enumerate_declared_finite_solution_domain"
            if route ==
                "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1"
            else "find_one_presentation")
        if (
                parent_verification is not None or
                body["query_kind"] != expected_query or
                body["target_profile"] != "fusion-category-validity@v1" or
                body["presentation_profile"] !=
                    ADAPTER.FUSION_PRESENTATION_PROFILE or
                any(reference["artifact_schema"] !=
                    ADAPTER.FUSION_PRESENTATION_PROFILE
                    for _qualification, reference, _raw in selections)):
            raise CausalCategoryAttemptRejected(
                "archived scalar F batch has the wrong verifier binding")
        items = [
            (reference, raw)
            for _qualification, reference, raw in selections]
        executions = (
            LOCAL_BATCH.execute_primary_batch(
                items, "fusion_category", environment=environment)
            if verifier_session is None else
            verifier_session.execute_primary_batch(
                items, "fusion_category"))
    elif route in {
            "scalar-hexagon-normal-return-batch@v1",
            "scalar-hexagon-enumeration-normal-return-batch@v1"}:
        expected_query = (
            "enumerate_declared_finite_solution_domain"
            if route ==
                "scalar-hexagon-enumeration-normal-return-batch@v1"
            else "complete_partial_presentation")
        if (
                parent_verification is None or
                body["query_kind"] != expected_query or
                body["target_profile"] !=
                    "braided-fusion-category-validity@v1" or
                body["presentation_profile"] !=
                    ADAPTER.BRAIDED_PRESENTATION_PROFILE or
                any(reference["artifact_schema"] !=
                    ADAPTER.BRAIDED_PRESENTATION_PROFILE
                    for _qualification, reference, _raw in selections)):
            raise CausalCategoryAttemptRejected(
                "archived scalar R batch has the wrong verifier binding")
        upstream_parent = _fusion_parent_binding(parent_verification)
        if (
                state["intent"]["body"]["upstream_parent_binding"] !=
                upstream_parent["binding"]):
            raise CausalCategoryAttemptRejected(
                "R verifier parent differs from the prelaunch parent binding")
        _validate_parent_matches_request(
            upstream_parent["execution"], request)
        items = [
            (reference, raw)
            for _qualification, reference, raw in selections]
        executions = (
            LOCAL_BATCH.execute_braided_child_batch(
                upstream_parent["execution"], items,
                environment=environment)
            if verifier_session is None else
            verifier_session.execute_braided_child_batch(
                upstream_parent["execution"], items))
    else:
        raise CausalCategoryAttemptRejected(
            "completed causal attempt has no registered batch verifier dispatch")
    if len(executions) != len(selections):
        raise CausalCategoryAttemptRejected(
            "local batch verifier lost an archived presentation")
    return tuple(
        _archive_qualified_execution(
            state, proposal_id, qualification, reference, execution)
        for proposal_id, (qualification, reference, _raw), execution in zip(
            selected_ids, selections, executions))


def _supervise_prepared(
        prepared, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id, upstream_parent=None, proposal_session=None):
    intent, request_raw, components = _build_intent(
        prepared, attempt_nonce, invocation_ordinal, retry_of_attempt_id,
        upstream_parent, proposal_session)
    if intent["attempt_id"] != _expected_intent_id(intent["body"]):
        raise CausalCategoryAttemptRejected(
            "causal attempt intent identity construction is inconsistent")
    attempt_directory = _new_attempt_directory(
        base_directory, intent["attempt_id"])
    intent_manifest_id, intent_ref, intent_raw = _publish_intent(
        intent, request_raw, prepared, components, upstream_parent,
        proposal_session, os.path.join(attempt_directory, "intent"))

    launched = {"observed": False}
    progress_handle = None

    def launch_observer():
        if launched["observed"]:
            raise CausalCategoryAttemptRejected(
                "producer launch was observed more than once")
        if not _archive_root_files(os.path.join(attempt_directory, "intent")):
            raise CausalCategoryAttemptRejected(
                "producer launch preceded durable prelaunch intent")
        launched["observed"] = True

    try:
        if proposal_session is not None:
            progress_handle = _open_persistent_worker_progress_log(
                attempt_directory)

            def progress_observer(event):
                if progress_handle is None:
                    return
                _write_persistent_worker_progress_event(
                    progress_handle, event)

            output = proposal_session.execute(
                prepared["mode"], prepared["driver_input_raw"],
                dispatch_observer=launch_observer,
                progress_observer=progress_observer)
            witness_bytes = None
        elif prepared["mode"] == "fusion_atlas":
            output, witness_bytes = ADAPTER._run_category_atlas_driver(
                prepared["driver_input_raw"], prepared["environment"],
                launch_observer=launch_observer)
        else:
            output = ADAPTER._run_category_driver(
                prepared["mode"], prepared["driver_input_raw"],
                prepared["environment"], launch_observer=launch_observer)
            witness_bytes = None
    except PROPOSAL_CAMPAIGN.CausalProposalCampaignUnavailable as exc:
        if proposal_session is not None and exc.worker_exit is not None:
            try:
                _publish_persistent_worker_exit_observation(
                    intent, intent_manifest_id, exc.worker_exit,
                    attempt_directory)
            except Exception as operational_exc:
                raise CausalCategoryAttemptNonterminal(
                    "producer process failed and its operational exit did not "
                    "publish completely",
                    intent["attempt_id"], intent_manifest_id) from operational_exc
        raise CausalCategoryAttemptNonterminal(
            "producer process did not yield a completed normal-return batch",
            intent["attempt_id"], intent_manifest_id) from exc
    except Exception as exc:
        raise CausalCategoryAttemptNonterminal(
            "producer process did not yield a completed normal-return batch",
            intent["attempt_id"], intent_manifest_id) from exc
    finally:
        _close_persistent_worker_progress_log(
            progress_handle, attempt_directory)
    if not launched["observed"]:
        raise CausalCategoryAttemptNonterminal(
            "producer returned without a supervisor launch observation",
            intent["attempt_id"], intent_manifest_id)
    try:
        if prepared["mode"] == "fusion_atlas":
            ADAPTER._validate_atlas_output(
                output, prepared["input_document"], witness_bytes)
        else:
            ADAPTER._validate_category_output(
                output, prepared["mode"], prepared["input_document"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptNonterminal(
            "producer return failed exact boundary validation",
            intent["attempt_id"], intent_manifest_id) from exc
    if output["execution_outcome"] != "COMPLETED":
        raise CausalCategoryAttemptNoNormalReturn(
            "producer declared " + output["execution_outcome"] +
            "; no normal-return batch root is eligible",
            intent["attempt_id"], intent_manifest_id)
    try:
        batch = (
            ADAPTER._complete_scalar_fusion_atlas(
                prepared, output, witness_bytes)
            if prepared["mode"] == "fusion_atlas" else
            ADAPTER._complete_scalar_category_children(prepared, output))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptNonterminal(
            "completed producer return could not form an exact proposal batch",
            intent["attempt_id"], intent_manifest_id) from exc

    try:
        bridge = BRIDGE.bridge_resolved_proposal_batch(batch)
        batch_session = BATCH_ARCHIVE.open_normal_return_batch_archive_session()
        batch_capability = batch_session.archive_bridge(
            bridge, os.path.join(attempt_directory, "batch"))
        batch_state = BATCH_ARCHIVE._capability_state(batch_capability)
        batch_root_ref = batch_state["root_reference"]
        batch_root_raw = CI.canonical_bytes(batch_state["root"])
        terminal = _build_terminal(
            intent, intent_manifest_id, intent_ref, batch_capability,
            batch_root_ref,
            persistent_worker_alive=(
                None if proposal_session is None else
                proposal_session.worker_alive))
        terminal_manifest_id = _publish_terminal(
            terminal, intent_ref, intent_raw, batch_root_ref, batch_root_raw,
            os.path.join(attempt_directory, "terminal"))
    except Exception as exc:
        raise CausalCategoryAttemptNonterminal(
            "normal return did not reach a complete terminal archive root",
            intent["attempt_id"], intent_manifest_id) from exc
    return load_completed_attempt(
        base_directory, intent["attempt_id"], terminal_manifest_id)


def supervise_scalar_fusion(
        n_reference, n_raw, *, base_directory, attempt_nonce,
        invocation_ordinal, retry_of_attempt_id=None, environment=None,
        source_mode="source_blind_discovery", proposal_session=None):
    """Supervise one direct scalar-F producer invocation and archive it."""
    if (
            proposal_session is not None and
            type(proposal_session) is not
                PROPOSAL_CAMPAIGN.CausalProposalCampaignSession):
        raise CausalCategoryAttemptRejected(
            "ordinary scalar F requires the ordinary persistent session")
    prepared = ADAPTER._prepare_scalar_fusion_children(
        n_reference, n_raw, environment=environment, source_mode=source_mode)
    return _supervise_prepared(
        prepared, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id, proposal_session=proposal_session)


def _make_profiled_scalar_fusion_route(session_type, prepare, supervise):
    rejected = CausalCategoryAttemptRejected
    def state(function):
        return (
            function.__code__, function.__defaults__,
            tuple(sorted((function.__kwdefaults__ or {}).items())))

    prepare_state = state(prepare)
    supervise_state = (
        state(supervise))

    def supervise_profiled_scalar_fusion(
            n_reference, n_raw, *, base_directory, attempt_nonce,
            invocation_ordinal, proposal_session, retry_of_attempt_id=None,
            environment=None, source_mode="source_blind_discovery"):
        """Archive one exact-profile F arm through the existing attempt path."""
        if (
                globals().get("supervise_profiled_scalar_fusion") is not
                    supervise_profiled_scalar_fusion or
                PROFILED_CAMPAIGN.ProfiledCausalProposalCampaignSession is not
                    session_type or
                ADAPTER._prepare_scalar_fusion_children is not prepare or
                globals().get("_supervise_prepared") is not supervise or
                state(prepare) != prepare_state or
                state(supervise) != supervise_state):
            raise rejected("profiled scalar F route binding changed")
        if type(proposal_session) is not session_type:
            raise rejected(
                "profiled scalar F requires the exact profiled session")
        prepared = prepare(
            n_reference, n_raw, environment=environment,
            source_mode=source_mode)
        return supervise(
            prepared, base_directory, attempt_nonce, invocation_ordinal,
            retry_of_attempt_id, proposal_session=proposal_session)

    return supervise_profiled_scalar_fusion


supervise_profiled_scalar_fusion = _make_profiled_scalar_fusion_route(
    PROFILED_CAMPAIGN.ProfiledCausalProposalCampaignSession,
    ADAPTER._prepare_scalar_fusion_children, _supervise_prepared)
del _make_profiled_scalar_fusion_route


def supervise_scalar_fusion_atlas(
        n_reference, n_raw, *, base_directory, attempt_nonce,
        invocation_ordinal, retry_of_attempt_id=None, environment=None,
        source_mode="source_blind_discovery"):
    """Supervise one full-ideal F-atlas producer and archive every return."""
    prepared = ADAPTER._prepare_scalar_fusion_atlas(
        n_reference, n_raw, environment=environment, source_mode=source_mode)
    return _supervise_prepared(
        prepared, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id)


def supervise_scalar_braiding(
        parent_verification, *, base_directory, attempt_nonce,
        invocation_ordinal, retry_of_attempt_id=None, environment=None,
        source_mode="source_blind_discovery", proposal_session=None):
    """Supervise one direct scalar-R producer invocation and archive it."""
    if (
            proposal_session is not None and
            type(proposal_session) is not
                PROPOSAL_CAMPAIGN.CausalProposalCampaignSession):
        raise CausalCategoryAttemptRejected(
            "ordinary scalar R requires the ordinary persistent session")
    upstream_parent = _fusion_parent_binding(parent_verification)
    prepared = ADAPTER._prepare_scalar_braiding_children(
        upstream_parent["execution"], environment=environment,
        source_mode=source_mode)
    binding = upstream_parent["binding"]
    if prepared["input_artifacts"] != [
            binding["parent_presentation"],
            binding["positive_parent_receipt"]]:
        raise CausalCategoryAttemptRejected(
            "R producer request differs from its archive-qualified parent")
    return _supervise_prepared(
        prepared, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id, upstream_parent=upstream_parent,
        proposal_session=proposal_session)


def supervise_scalar_braiding_family(
        parent_verification, *, base_directory, attempt_nonce,
        invocation_ordinal, retry_of_attempt_id=None, environment=None,
        source_mode="source_blind_discovery"):
    """Supervise one predeclared finite per-F R enumeration batch."""
    upstream_parent = _fusion_parent_binding(parent_verification)
    prepared = ADAPTER._prepare_scalar_braiding_family(
        upstream_parent["execution"], environment=environment,
        source_mode=source_mode)
    binding = upstream_parent["binding"]
    if prepared["input_artifacts"] != [
            binding["parent_presentation"],
            binding["positive_parent_receipt"]]:
        raise CausalCategoryAttemptRejected(
            "R-family producer request differs from its archived parent")
    return _supervise_prepared(
        prepared, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id, upstream_parent=upstream_parent)


def propose_archived_scalar_braiding_coverage_candidate(
        completed_attempt, parent_verification, *, environment=None):
    """Build C8 candidate bytes after a complete R-family archive exists.

    This is deliberately a proposer, not a verifier.  It derives the exact R
    count and solver order from a fresh physical archive load, runs a separate
    count-witness process that never calls the R solver, and returns an
    untrusted coverage candidate plus every witness byte.  The caller must
    separately persist these outputs and invoke C8.
    """
    if type(completed_attempt) is not CompletedCausalCategoryAttempt:
        raise CausalCategoryAttemptRejected(
            "braiding coverage proposer requires an exact completed attempt")
    state = _open_completed_attempt_state(
        completed_attempt._base_directory, completed_attempt._attempt_id,
        completed_attempt._terminal_manifest_id)
    request = state["request"]
    if request["body"]["solver_route_profile"] != (
            "scalar-hexagon-enumeration-normal-return-batch@v1") or (
            request["body"]["query_kind"] !=
            "enumerate_declared_finite_solution_domain"):
        raise CausalCategoryAttemptRejected(
            "braiding coverage proposer requires the predeclared R-family route")
    upstream = _fusion_parent_binding(parent_verification)
    if state["intent"]["body"]["upstream_parent_binding"] != upstream["binding"]:
        raise CausalCategoryAttemptRejected(
            "braiding coverage proposer parent differs from the R archive")
    _validate_parent_matches_request(upstream["execution"], request)

    replay_rows = state["batch_state"]["replay_receipt"]["body"][
        "reconstructed_presentations"]
    proposal_references = [
        _copy_exact(row["proposal_artifact"]) for row in replay_rows]
    if len({row["artifact_id"] for row in proposal_references}) != len(
            proposal_references):
        raise CausalCategoryAttemptRejected(
            "R-family replay order repeats one exact presentation")

    parent_reference = upstream["binding"]["parent_presentation"]
    parent_receipt = upstream["execution"].receipt
    parent_raw = upstream["execution"].artifact_bytes(
        parent_reference["artifact_id"])
    scientific_environment = ADAPTER._scrubbed_environment(environment)
    julia, project = ADAPTER._julia_runtime(scientific_environment)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braiding-count-candidate-") as temporary:
        parent_path = os.path.join(temporary, "fusion-parent.spec.json")
        output_directory = os.path.join(temporary, "count-candidate")
        with open(parent_path, "xb") as handle:
            handle.write(parent_raw)
        try:
            completed = subprocess.run(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + project, _BRAIDING_COUNT_DRIVER,
                    parent_path, str(len(replay_rows)), output_directory,
                ],
                cwd=ADAPTER._REPO, env=scientific_environment,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=(
                    None if scientific_environment.get(
                        "AUTOTQFT_REPLAY_DEBUG", "0") == "1" else
                    subprocess.DEVNULL),
                check=False)
        except OSError as exc:
            raise CausalCategoryAttemptRejected(
                "braiding count-candidate process could not start") from exc
        if completed.returncode != 0:
            raise CausalCategoryAttemptRejected(
                "braiding count-candidate process did not close normally")
        coverage_raw = open(os.path.join(
            output_directory, "hexagon-count-candidate.json"), "rb").read()
        try:
            coverage = CI.loads_exact_json(coverage_raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise CausalCategoryAttemptRejected(
                "braiding count candidate is not exact JSON") from exc
        if CI.canonical_bytes(coverage) != coverage_raw:
            raise CausalCategoryAttemptRejected(
                "braiding count candidate is not canonical")
        witness_bytes = {}
        witness = coverage.get("witness")
        if witness is not None:
            logical_name = witness.get("file")
            if logical_name != "hexagon-count-witness.json":
                raise CausalCategoryAttemptRejected(
                    "braiding count witness acquired an unexpected path")
            witness_path = os.path.join(output_directory, logical_name)
            try:
                witness_bytes[logical_name] = open(witness_path, "rb").read()
            except OSError as exc:
                raise CausalCategoryAttemptRejected(
                    "braiding count witness is absent") from exc
    try:
        candidate = (
            R_COVERAGE.build_scalar_braiding_coverage_candidate(
                request, parent_reference, parent_receipt,
                proposal_references, coverage, witness_bytes)
            if proposal_references else
            R_COVERAGE.build_scalar_braiding_empty_candidate(
                request, parent_reference, parent_receipt,
                coverage, witness_bytes))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "braiding count output did not form an exact coverage candidate") \
            from exc
    return candidate, witness_bytes


def _braiding_coverage_candidate_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="coverage_witness",
            occurrence="witness-%08d" % index,
            reference=row["artifact"])
        for index, row in enumerate(
            document["body"]["witness_artifacts"], 1))


@functools.lru_cache(maxsize=1)
def _braiding_coverage_candidate_archive_registry():
    return CLOSURE.compile_candidate_profile_registry((
        _profile(
            R_COVERAGE.CANDIDATE_SCHEMA, "application/json",
            (("coverage_witness", ("exact-polynomial-witness@v1",)),),
            R_COVERAGE.loads_exact_scalar_braiding_coverage_candidate,
            _braiding_coverage_candidate_occurrences,
            "braiding-coverage-candidate-content-address@candidate-v1"),
        _profile(
            "exact-polynomial-witness@v1", "application/json", (),
            functools.partial(_parse_canonical, label="braiding count witness"),
            lambda _document: (),
            "braiding-count-witness-content-address@candidate-v1"),
    ))


def _load_braiding_coverage_candidate_archive(
        archive_session, directory, manifest_id):
    try:
        loaded = archive_session.load(directory, manifest_id)
        if len(loaded.root_ids) != 1:
            raise CausalCategoryAttemptRejected(
                "braiding coverage candidate archive has multiple roots")
        candidate_id = loaded.root_ids[0]
        candidate_raw = loaded.artifact_bytes(candidate_id)
        candidate = R_COVERAGE.loads_exact_scalar_braiding_coverage_candidate(
            candidate_raw)
        if candidate["candidate_id"] != candidate_id:
            raise CausalCategoryAttemptRejected(
                "braiding coverage candidate archive root is stale")
        witness_bytes = {}
        for row in candidate["body"]["witness_artifacts"]:
            reference = row["artifact"]
            raw = loaded.artifact_bytes(reference["artifact_id"])
            _reference_matches_raw(
                reference, raw, "archived braiding count witness")
            witness_bytes[row["logical_name"]] = raw
    except CausalCategoryAttemptRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "braiding coverage candidate archive could not be reopened") \
            from exc
    return candidate, witness_bytes


class FreshArchivedBraidingCoverageCandidate:
    """Zero-authority handle that physically reloads candidate evidence."""

    __slots__ = ("_session", "_directory", "_manifest_id", "_sealed")

    def __init__(self, session, directory, manifest_id, *, _factory_token=None):
        if _factory_token is not _BRAIDING_COVERAGE_ARCHIVE_TOKEN:
            raise CausalCategoryAttemptRejected(
                "braiding coverage archive handle lacks its factory")
        object.__setattr__(self, "_session", session)
        object.__setattr__(self, "_directory", os.path.abspath(directory))
        object.__setattr__(self, "_manifest_id", manifest_id)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("braiding coverage archive handles are immutable")

    def __reduce__(self):
        raise TypeError("braiding coverage archive handles are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("braiding coverage archive handles are process-local")

    @property
    def manifest_id(self):
        return self._manifest_id

    @property
    def scientific_authority(self):
        return False

    @property
    def coverage_authority(self):
        return False

    def resolve(self):
        return _load_braiding_coverage_candidate_archive(
            self._session, self._directory, self._manifest_id)


def archive_scalar_braiding_coverage_candidate(
        candidate, witness_bytes, directory):
    """Publish one untrusted count candidate objects-first/root-last."""
    try:
        R_COVERAGE.validate_scalar_braiding_coverage_candidate(candidate)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "braiding coverage archive input is invalid") from exc
    if not isinstance(witness_bytes, dict):
        raise CausalCategoryAttemptRejected(
            "braiding coverage archive witness map is invalid")
    expected_names = {
        row["logical_name"] for row in candidate["body"]["witness_artifacts"]}
    if set(witness_bytes) != expected_names:
        raise CausalCategoryAttemptRejected(
            "braiding coverage archive witness map is incomplete")
    candidate_raw = CI.canonical_bytes(candidate)
    candidate_reference = R_COVERAGE.candidate_reference(candidate)
    assignments = [(candidate_reference, candidate_raw)]
    for row in candidate["body"]["witness_artifacts"]:
        reference = row["artifact"]
        raw = witness_bytes[row["logical_name"]]
        _reference_matches_raw(
            reference, raw, "braiding coverage archive witness")
        assignments.append((reference, raw))
    registry = _braiding_coverage_candidate_archive_registry()
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [candidate_reference], assignments, registry)
        session = ARCHIVE.open_archive_session(registry)
        result = session.archive(resolved, directory)
        if result["root_publication"] != "PUBLISHED":
            raise CausalCategoryAttemptRejected(
                "braiding coverage candidate root was not published")
        _load_braiding_coverage_candidate_archive(
            session, directory, result["manifest_id"])
    except CausalCategoryAttemptRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "braiding coverage candidate could not be durably published") \
            from exc
    return FreshArchivedBraidingCoverageCandidate(
        session, directory, result["manifest_id"],
        _factory_token=_BRAIDING_COVERAGE_ARCHIVE_TOKEN)


def resolve_archived_scalar_braiding_empty_domain_input(
        completed_attempt, parent_verification, archived_candidate):
    """Bind a zero R batch to its separately archived emptiness candidate."""
    if type(completed_attempt) is not CompletedCausalCategoryAttempt:
        raise CausalCategoryAttemptRejected(
            "empty-domain input requires an exact completed R attempt")
    if type(archived_candidate) is not FreshArchivedBraidingCoverageCandidate:
        raise CausalCategoryAttemptRejected(
            "empty-domain input requires a separately archived candidate")
    state = _open_completed_attempt_state(
        completed_attempt._base_directory, completed_attempt._attempt_id,
        completed_attempt._terminal_manifest_id)
    request = state["request"]
    batch = state["batch_state"]
    bundle = batch["v1_bundle"]
    if (
            request["body"]["solver_route_profile"] !=
                "scalar-hexagon-enumeration-normal-return-batch@v1" or
            request["body"]["query_kind"] !=
                "enumerate_declared_finite_solution_domain" or
            bundle["body"]["proposals"]):
        raise CausalCategoryAttemptRejected(
            "empty-domain input requires one archived zero-member R enumeration")
    upstream = _fusion_parent_binding(parent_verification)
    if state["intent"]["body"]["upstream_parent_binding"] != upstream["binding"]:
        raise CausalCategoryAttemptRejected(
            "empty-domain input parent differs from the R archive")
    _validate_parent_matches_request(upstream["execution"], request)
    candidate, _witness_bytes = archived_candidate.resolve()
    if (
            candidate["body"]["solver_request"] !=
                CONTRACT.document_reference(request) or
            candidate["body"]["coverage_route"] !=
                "replayed_hexagon_empty_witness" or
            candidate["body"]["proposal_bindings"]):
        raise CausalCategoryAttemptRejected(
            "archived empty candidate differs from the zero-member R batch")
    candidate_raw = CI.canonical_bytes(candidate)
    try:
        document = EMPTY_DOMAIN.build_empty_solution_domain_input(
            request, bundle, upstream["execution"],
            coverage_candidate_bytes=candidate_raw,
            coverage_candidate_binding=EMPTY_DOMAIN.POST_ARCHIVE_CANDIDATE,
            coverage_candidate_reference=R_COVERAGE.candidate_reference(
                candidate))
        return EMPTY_DOMAIN.resolve_empty_solution_domain_input(
            document,
            request_bytes=CI.canonical_bytes(request),
            bundle_bytes=CI.canonical_bytes(bundle),
            parent_execution=upstream["execution"],
            coverage_candidate_bytes=candidate_raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalCategoryAttemptRejected(
            "archived zero R batch did not form an exact empty C8 input") from exc
