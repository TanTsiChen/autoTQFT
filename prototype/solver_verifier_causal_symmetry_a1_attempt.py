"""Causal, source-blind A1 constructor-attempt archive.

One attempt binds an exact A1 parameter request and the selected constructor
components before the Julia constructor starts.  A successful normal return
is passed unchanged through the common proposal/origin bridge and common
normal-return archive, then exposed by one terminal root.  The constructor is
run once; this layer invokes no category verifier, identity algorithm,
equivalence algorithm, family replay, writer, or product operation.

The attempt is deliberately one manifest member, not an A1-family coverage
claim.  Family accounting belongs to the separate finite-family package.  All
documents in this module are authority-free candidates.
"""

import functools
import hashlib
import os
import re

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import solver_verifier_real_batch_v2_bridge_candidate as BRIDGE


INTENT_SCHEMA = "scientific-causal-symmetry-attempt-intent@v1-candidate"
TERMINAL_SCHEMA = "scientific-causal-symmetry-attempt-terminal@v1-candidate"
COMPONENT_SCHEMA = "symmetry-producer-component-bytes@v1-candidate"

INTENT_AUTHORITY = (
    "prelaunch_a1_parameter_intent_only_no_scientific_verdict_no_identity_"
    "no_admission_no_release_no_writer_no_product")
TERMINAL_AUTHORITY = (
    "local_a1_constructor_order_observation_only_no_scientific_verdict_"
    "no_identity_no_admission_no_release_no_writer_no_product")

_INTENT_PREFIX = "causal-symmetry-attempt-sha256-"
_TERMINAL_PREFIX = "causal-symmetry-terminal-sha256-"
_COMPONENT_PREFIX = "symmetry-producer-component-sha256-"
_INTENT_TAG = "autotqft-causal-symmetry-attempt-intent@v1"
_TERMINAL_TAG = "autotqft-causal-symmetry-attempt-terminal@v1"
_COMPONENT_TAG = "autotqft-symmetry-producer-component-bytes@v1"
_ROUTE = "a1-wzw-q6j-fr-constructor@v1"
_SOURCE_MODE = "source_blind_discovery"
_OPAQUE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")

_HERE = os.path.dirname(os.path.abspath(__file__))

_FALSE_AUTHORITY_FIELDS = (
    "causal_invocation_provenance_authority",
    "complete_source_closure_authority",
    "complete_runtime_closure_authority",
    "complete_environment_closure_authority",
    "arbitrary_interruption_losslessness_authority",
    "raw_candidate_disposition_authority",
    "coverage_authority",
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

_INTENT_FIELDS = {
    "authority", "attempt_nonce", "invocation_ordinal",
    "retry_of_attempt_id", "lane", "coordinates", "data_profile",
    "solver_route_profile", "source_mode", "request_reference",
    "input_artifacts", "producer_components", "command_profile",
    "invocation_topology_profile", "retention_profile",
    "operational_controls", "storage_failure_model",
    "process_failure_model", "selected_component_bytes_bound",
    "external_source_inputs_removed", "prior_product_input_removed",
    "producer_launch_observed", "producer_return_observed",
    "scientific_verdict", *_FALSE_AUTHORITY_FIELDS,
}

_TERMINAL_FIELDS = {
    "authority", "attempt_id", "attempt_nonce", "coordinates",
    "intent_root", "intent_archive_manifest_id", "batch_archive_root",
    "batch_archive_manifest_id", "request_reference", "lane",
    "data_profile", "solver_route_profile", "source_mode",
    "process_boundary_outcome", "producer_declared_execution_outcome",
    "producer_launch_observed", "producer_zero_exit_observed",
    "producer_normal_return_causally_observed",
    "complete_batch_archived_before_terminal",
    "fresh_batch_archive_replayed_before_terminal",
    "category_verifier_invoked_before_terminal",
    "family_replay_invoked_before_terminal", "direct_output_count",
    "causal_observation_scope", "scientific_verdict",
    *_FALSE_AUTHORITY_FIELDS,
}


class CausalSymmetryAttemptRejected(ValueError):
    """The A1 attempt input, archive, or causal linkage failed closed."""


class CausalSymmetryAttemptNonterminal(RuntimeError):
    """The attempt has no complete normal-return terminal."""

    def __init__(self, detail, attempt_id, intent_manifest_id):
        super().__init__(detail)
        self.attempt_id = attempt_id
        self.intent_manifest_id = intent_manifest_id
        self.scientific_verdict = None
        self.release_authority = False
        self.writer_authority = False
        self.product_authority = False


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _document_id(prefix, tag, schema, body):
    return prefix + _sha256(CI.canonical_bytes([tag, schema, body]))


def _parse_canonical(raw, label):
    if not isinstance(raw, bytes):
        raise CausalSymmetryAttemptRejected(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            label + " is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalSymmetryAttemptRejected(
            label + " is not canonical exact JSON")
    return document


def _reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise CausalSymmetryAttemptRejected(label + " changed profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            label + " is not one exact artifact") from exc
    if expected != reference:
        raise CausalSymmetryAttemptRejected(
            label + " bytes differ from their reference")


def _validate_no_authority(body):
    if body.get("scientific_verdict") != "NONE":
        raise CausalSymmetryAttemptRejected(
            "A1 causal attempt acquired a scientific verdict")
    for field in _FALSE_AUTHORITY_FIELDS:
        if body.get(field) is not False:
            raise CausalSymmetryAttemptRejected(
                "A1 causal attempt crossed authority field " + field)
    if any(
            value is not False for field, value in body.items()
            if field.endswith("_authority")):
        raise CausalSymmetryAttemptRejected(
            "A1 causal attempt acquired an undeclared authority")


def _validate_coordinates(coordinates):
    expected = {
        "root_datum": "A1",
        "global_form": "simply_connected_SU2",
        "chiral_orientation": "positive_standard_zeta",
    }
    if (
            not isinstance(coordinates, dict) or
            set(coordinates) != {*expected, "level"} or
            any(coordinates[field] != value
                for field, value in expected.items()) or
            isinstance(coordinates["level"], bool) or
            not isinstance(coordinates["level"], int) or
            coordinates["level"] <= 0):
        raise CausalSymmetryAttemptRejected(
            "A1 causal attempt has invalid symmetry coordinates")
    return coordinates["level"]


def validate_intent(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            "A1 causal intent is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "attempt_id", "body"} or
            exact["schema"] != INTENT_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _INTENT_FIELDS or
            exact["attempt_id"] != _document_id(
                _INTENT_PREFIX, _INTENT_TAG, INTENT_SCHEMA, exact["body"])):
        raise CausalSymmetryAttemptRejected(
            "A1 causal intent identity or fields changed")
    body = exact["body"]
    _validate_no_authority(body)
    level = _validate_coordinates(body["coordinates"])
    if (
            body["authority"] != INTENT_AUTHORITY or
            body["lane"] != "symmetry_coordinates" or
            body["data_profile"] != ADAPTER.A1.DATA_PROFILE or
            body["solver_route_profile"] != _ROUTE or
            body["source_mode"] != _SOURCE_MODE or
            body["external_source_inputs_removed"] is not True or
            body["prior_product_input_removed"] is not True or
            body["selected_component_bytes_bound"] is not True or
            body["producer_launch_observed"] is not False or
            body["producer_return_observed"] is not False or
            not isinstance(body["attempt_nonce"], str) or
            _OPAQUE.fullmatch(body["attempt_nonce"]) is None or
            isinstance(body["invocation_ordinal"], bool) or
            not isinstance(body["invocation_ordinal"], int) or
            body["invocation_ordinal"] <= 0):
        raise CausalSymmetryAttemptRejected(
            "A1 causal intent changed its source-blind boundary")
    retry = body["retry_of_attempt_id"]
    if retry is not None and (
            not isinstance(retry, str) or
            not retry.startswith(_INTENT_PREFIX)):
        raise CausalSymmetryAttemptRejected(
            "A1 retry predecessor is not a symmetry attempt")
    _reference(body["request_reference"], CONTRACT.REQUEST_SCHEMA,
               "A1 solver request")
    input_artifacts = body["input_artifacts"]
    if (
            not isinstance(input_artifacts, list) or
            [row.get("artifact_schema") for row in input_artifacts] != [
                "symmetry-constructor-parameter@v1-candidate",
                "symmetry-construction-ruleset@v1-candidate"]):
        raise CausalSymmetryAttemptRejected(
            "A1 causal intent changed its exact parameter inputs")
    for reference in input_artifacts:
        CONTRACT._validate_artifact_reference(reference)
    components = body["producer_components"]
    roles = [row.get("role") for row in components]
    expected_roles = sorted({
        "python_causal_symmetry_supervisor",
        "python_proposal_adapter", "python_a1_constructor",
        "julia_a1_generator", "julia_a1_formula_kernel",
        "julia_project", "julia_manifest",
    })
    if (
            not isinstance(components, list) or
            components != sorted(components, key=lambda row: row["role"]) or
            roles != expected_roles or len(roles) != len(set(roles))):
        raise CausalSymmetryAttemptRejected(
            "A1 producer component role set changed")
    for row in components:
        if not isinstance(row, dict) or set(row) != {"role", "artifact"}:
            raise CausalSymmetryAttemptRejected(
                "A1 producer component row changed shape")
        _reference(row["artifact"], COMPONENT_SCHEMA,
                   "A1 producer component")
    if level != body["coordinates"]["level"]:
        raise CausalSymmetryAttemptRejected("A1 level binding changed")
    return exact


def loads_intent(raw):
    return validate_intent(_parse_canonical(raw, "A1 causal intent"))


def intent_reference(document):
    document = validate_intent(document)
    return CONTRACT.artifact_reference(
        document["attempt_id"], INTENT_SCHEMA, CI.canonical_bytes(document))


def validate_terminal(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            "A1 causal terminal is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "terminal_id", "body"} or
            exact["schema"] != TERMINAL_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != _TERMINAL_FIELDS or
            exact["terminal_id"] != _document_id(
                _TERMINAL_PREFIX, _TERMINAL_TAG, TERMINAL_SCHEMA,
                exact["body"])):
        raise CausalSymmetryAttemptRejected(
            "A1 causal terminal identity or fields changed")
    body = exact["body"]
    _validate_no_authority(body)
    _validate_coordinates(body["coordinates"])
    if (
            body["authority"] != TERMINAL_AUTHORITY or
            body["lane"] != "symmetry_coordinates" or
            body["data_profile"] != ADAPTER.A1.DATA_PROFILE or
            body["solver_route_profile"] != _ROUTE or
            body["source_mode"] != _SOURCE_MODE or
            body["process_boundary_outcome"] != "NORMAL_RETURN" or
            body["producer_declared_execution_outcome"] != "COMPLETED" or
            body["producer_launch_observed"] is not True or
            body["producer_zero_exit_observed"] is not True or
            body["producer_normal_return_causally_observed"] is not True or
            body["complete_batch_archived_before_terminal"] is not True or
            body["fresh_batch_archive_replayed_before_terminal"] is not True or
            body["category_verifier_invoked_before_terminal"] is not False or
            body["family_replay_invoked_before_terminal"] is not False or
            body["direct_output_count"] != 1):
        raise CausalSymmetryAttemptRejected(
            "A1 causal terminal changed strict execution ordering")
    _reference(body["intent_root"], INTENT_SCHEMA, "A1 intent root")
    _reference(body["batch_archive_root"], BATCH_ARCHIVE.ROOT_SCHEMA,
               "A1 batch root")
    _reference(body["request_reference"], CONTRACT.REQUEST_SCHEMA,
               "A1 terminal request")
    if body["intent_root"]["artifact_id"] != body["attempt_id"]:
        raise CausalSymmetryAttemptRejected(
            "A1 terminal points to another attempt")
    return exact


def loads_terminal(raw):
    return validate_terminal(_parse_canonical(raw, "A1 causal terminal"))


def terminal_reference(document):
    document = validate_terminal(document)
    return CONTRACT.artifact_reference(
        document["terminal_id"], TERMINAL_SCHEMA,
        CI.canonical_bytes(document))


def _component_reference(role, path):
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CausalSymmetryAttemptRejected(
            "A1 producer component is unavailable") from exc
    artifact_id = _COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
        _COMPONENT_TAG, role, len(raw), _sha256(raw)]))
    return CONTRACT.artifact_reference(
        artifact_id, COMPONENT_SCHEMA, raw,
        media_type="application/octet-stream"), raw


def _producer_components():
    paths = [
        ("python_causal_symmetry_supervisor", __file__),
        ("python_proposal_adapter", ADAPTER.__file__),
        ("python_a1_constructor", ADAPTER.A1.__file__),
        ("julia_a1_generator", ADAPTER.A1._PRIMARY_SCRIPT),
        ("julia_a1_formula_kernel", os.path.join(
            _HERE, "jl", "src", "A1WZW.jl")),
        ("julia_project", os.path.join(_HERE, "jl", "Project.toml")),
        ("julia_manifest", os.path.join(_HERE, "jl", "Manifest.toml")),
    ]
    rows = [(role, *_component_reference(role, path))
            for role, path in paths]
    rows.sort(key=lambda row: row[0])
    return tuple(rows)


def _generic_json(raw):
    return _parse_canonical(raw, "A1 attempt JSON artifact")


def _request_document(raw):
    try:
        return CONTRACT.loads_exact_document(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            "A1 attempt request is invalid") from exc


def _component_bytes(raw):
    if not isinstance(raw, bytes):
        raise CausalSymmetryAttemptRejected(
            "A1 producer component is not exact bytes")
    return raw


def _intent_occurrences(document):
    references = [document["body"]["request_reference"]]
    references.extend(document["body"]["input_artifacts"])
    references.extend(
        row["artifact"] for row in document["body"]["producer_components"])
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="bound_artifact", occurrence="artifact-%08d" % index,
            reference=reference)
        for index, reference in enumerate(references))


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
        artifact_schema=schema, media_type=media_type,
        byte_validation_profile=(
            "autotqft-exact-json@v1" if media_type == "application/json"
            else "autotqft-exact-bytes@v1"),
        identity_validation_profile=identity,
        dependency_extraction_profile=(
            "causal-symmetry-attempt-dependencies@candidate-v1"
            if rules else "no-dependencies@v1"),
        dependency_rules=rules, validator=loader,
        dependency_extractor=extractor)


@functools.lru_cache(maxsize=1)
def _intent_registry():
    parameter_schema = "symmetry-constructor-parameter@v1-candidate"
    ruleset_schema = "symmetry-construction-ruleset@v1-candidate"
    dependencies = (
        CONTRACT.REQUEST_SCHEMA, parameter_schema, ruleset_schema,
        COMPONENT_SCHEMA)
    return CLOSURE.compile_candidate_profile_registry((
        _profile(
            INTENT_SCHEMA, "application/json",
            (("bound_artifact", dependencies),), loads_intent,
            _intent_occurrences,
            "causal-symmetry-intent-content-address@candidate-v1"),
        _profile(
            CONTRACT.REQUEST_SCHEMA, "application/json", (),
            _request_document, lambda _document: (),
            "solver-request-content-address@candidate-v1"),
        _profile(
            parameter_schema, "application/json", (), _generic_json,
            lambda _document: (),
            "symmetry-parameter-content-address@candidate-v1"),
        _profile(
            ruleset_schema, "application/json", (), _generic_json,
            lambda _document: (),
            "symmetry-ruleset-content-address@candidate-v1"),
        _profile(
            COMPONENT_SCHEMA, "application/octet-stream", (),
            _component_bytes, lambda _raw: (),
            "symmetry-component-content-address@candidate-v1"),
    ))


@functools.lru_cache(maxsize=1)
def _terminal_registry():
    return CLOSURE.compile_candidate_profile_registry((
        _profile(
            TERMINAL_SCHEMA, "application/json",
            (("intent_snapshot", (INTENT_SCHEMA,)),
             ("batch_root_snapshot", (BATCH_ARCHIVE.ROOT_SCHEMA,))),
            loads_terminal, _terminal_occurrences,
            "causal-symmetry-terminal-content-address@candidate-v1"),
        _profile(
            INTENT_SCHEMA, "application/json", (), loads_intent,
            lambda _document: (),
            "cross-archive-symmetry-intent-content-address@candidate-v1"),
        _profile(
            BATCH_ARCHIVE.ROOT_SCHEMA, "application/json", (),
            BATCH_ARCHIVE.loads_archive_root, lambda _document: (),
            "cross-archive-batch-root-content-address@candidate-v1"),
    ))


def _attempt_directory(base_directory, attempt_id):
    return os.path.join(
        os.path.abspath(base_directory),
        "symmetry-attempt-" + _sha256(attempt_id.encode("ascii")))


def _archive_root_files(path):
    roots = os.path.join(path, "roots")
    if not os.path.isdir(roots):
        return ()
    return tuple(sorted(
        name for name in os.listdir(roots) if not name.startswith(".")))


def _build_intent(prepared, attempt_nonce, invocation_ordinal,
                  retry_of_attempt_id):
    if (
            not isinstance(attempt_nonce, str) or
            _OPAQUE.fullmatch(attempt_nonce) is None):
        raise CausalSymmetryAttemptRejected(
            "A1 attempt nonce must be an opaque portable identifier")
    if (
            isinstance(invocation_ordinal, bool) or
            not isinstance(invocation_ordinal, int) or
            invocation_ordinal <= 0):
        raise CausalSymmetryAttemptRejected(
            "A1 invocation ordinal must be positive")
    if retry_of_attempt_id is not None and (
            not isinstance(retry_of_attempt_id, str) or
            not retry_of_attempt_id.startswith(_INTENT_PREFIX)):
        raise CausalSymmetryAttemptRejected(
            "A1 retry predecessor is not a symmetry attempt")
    request = prepared["request"]
    components = _producer_components()
    body = {
        "authority": INTENT_AUTHORITY,
        "attempt_nonce": attempt_nonce,
        "invocation_ordinal": invocation_ordinal,
        "retry_of_attempt_id": retry_of_attempt_id,
        "lane": "symmetry_coordinates",
        "coordinates": {
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "level": prepared["level"],
        },
        "data_profile": ADAPTER.A1.DATA_PROFILE,
        "solver_route_profile": _ROUTE,
        "source_mode": _SOURCE_MODE,
        "request_reference": CONTRACT.document_reference(request),
        "input_artifacts": _copy_exact(prepared["input_artifacts"]),
        "producer_components": [
            {"role": role, "artifact": _copy_exact(reference)}
            for role, reference, _raw in components],
        "command_profile": "julia-a1-generator-no-startup@v1",
        "invocation_topology_profile":
            "direct-single-parameter-constructor-invocation@v1",
        "retention_profile": "normal-return-batch-archive-atomic@v1",
        "operational_controls": _copy_exact(
            request["body"]["operational_controls"]),
        "storage_failure_model":
            "local-single-host-owner-writable-filesystem-fsync-candidate",
        "process_failure_model": "one-supervised-local-subprocess-candidate",
        "selected_component_bytes_bound": True,
        "external_source_inputs_removed": True,
        "prior_product_input_removed": True,
        "producer_launch_observed": False,
        "producer_return_observed": False,
        "scientific_verdict": "NONE",
    }
    body.update({field: False for field in _FALSE_AUTHORITY_FIELDS})
    return validate_intent({
        "schema": INTENT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "attempt_id": _document_id(
            _INTENT_PREFIX, _INTENT_TAG, INTENT_SCHEMA, body),
        "body": body,
    }), components


def _publish_intent(intent, prepared, components, directory):
    intent_raw = CI.canonical_bytes(intent)
    intent_ref = intent_reference(intent)
    request_raw = CI.canonical_bytes(prepared["request"])
    assignments = [
        (intent_ref, intent_raw),
        (intent["body"]["request_reference"], request_raw),
        *prepared["retained_input_bytes"],
        *((reference, raw) for _role, reference, raw in components),
    ]
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [intent_ref], assignments, _intent_registry())
        session = ARCHIVE.open_archive_session(_intent_registry())
        result = session.archive(resolved, directory)
        loaded = session.load(directory, result["manifest_id"])
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            "A1 prelaunch intent could not be published") from exc
    if (
            result["root_publication"] != "PUBLISHED" or
            loaded.root_ids != (intent["attempt_id"],) or
            loaded.artifact_bytes(intent["attempt_id"]) != intent_raw):
        raise CausalSymmetryAttemptRejected(
            "A1 prelaunch intent did not publish one new exact root")
    _validate_loaded_intent(loaded)
    return result["manifest_id"], intent_ref, intent_raw


def _validate_loaded_intent(loaded):
    if not isinstance(loaded, CLOSURE.ResolvedArtifactClosure):
        raise CausalSymmetryAttemptRejected(
            "A1 intent did not reopen as one resolved closure")
    if len(loaded.root_ids) != 1:
        raise CausalSymmetryAttemptRejected("A1 intent has multiple roots")
    intent = loads_intent(loaded.artifact_bytes(loaded.root_ids[0]))
    body = intent["body"]
    request_ref = body["request_reference"]
    request_raw = loaded.artifact_bytes(request_ref["artifact_id"])
    _reference_matches_raw(request_ref, request_raw, "A1 archived request")
    request = _request_document(request_raw)
    level = body["coordinates"]["level"]
    prepared = ADAPTER._prepare_a1_symmetry_category(
        level, environment={}, source_mode=_SOURCE_MODE)
    if (
            request != prepared["request"] or
            body["input_artifacts"] != prepared["input_artifacts"] or
            request["body"]["solver_route_profile"] != _ROUTE or
            request["body"]["presentation_profile"] !=
                ADAPTER.BRAIDED_PRESENTATION_PROFILE):
        raise CausalSymmetryAttemptRejected(
            "A1 intent differs from its exact parameter request")
    expected_inputs = {
        reference["artifact_id"]: raw
        for reference, raw in prepared["retained_input_bytes"]}
    for reference in body["input_artifacts"]:
        raw = loaded.artifact_bytes(reference["artifact_id"])
        _reference_matches_raw(reference, raw, "A1 intent input")
        if expected_inputs.get(reference["artifact_id"]) != raw:
            raise CausalSymmetryAttemptRejected(
                "A1 intent input changed its parameter semantics")
    for row in body["producer_components"]:
        reference = row["artifact"]
        raw = loaded.artifact_bytes(reference["artifact_id"])
        _reference_matches_raw(reference, raw, "A1 producer component")
        expected_id = _COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
            _COMPONENT_TAG, row["role"], len(raw), _sha256(raw)]))
        if reference["artifact_id"] != expected_id:
            raise CausalSymmetryAttemptRejected(
                "A1 producer component role/address binding is stale")
    return intent, request


def _build_terminal(intent, intent_manifest_id, intent_ref,
                    batch_capability, batch_root_ref):
    body = {
        "authority": TERMINAL_AUTHORITY,
        "attempt_id": intent["attempt_id"],
        "attempt_nonce": intent["body"]["attempt_nonce"],
        "coordinates": _copy_exact(intent["body"]["coordinates"]),
        "intent_root": _copy_exact(intent_ref),
        "intent_archive_manifest_id": intent_manifest_id,
        "batch_archive_root": _copy_exact(batch_root_ref),
        "batch_archive_manifest_id": batch_capability.manifest_id,
        "request_reference": _copy_exact(intent["body"]["request_reference"]),
        "lane": "symmetry_coordinates",
        "data_profile": ADAPTER.A1.DATA_PROFILE,
        "solver_route_profile": _ROUTE,
        "source_mode": _SOURCE_MODE,
        "process_boundary_outcome": "NORMAL_RETURN",
        "producer_declared_execution_outcome": "COMPLETED",
        "producer_launch_observed": True,
        "producer_zero_exit_observed": True,
        "producer_normal_return_causally_observed": True,
        "complete_batch_archived_before_terminal": True,
        "fresh_batch_archive_replayed_before_terminal": True,
        "category_verifier_invoked_before_terminal": False,
        "family_replay_invoked_before_terminal": False,
        "direct_output_count": 1,
        "causal_observation_scope":
            "single-local-supervisor-process-order-observation-candidate",
        "scientific_verdict": "NONE",
    }
    body.update({field: False for field in _FALSE_AUTHORITY_FIELDS})
    return validate_terminal({
        "schema": TERMINAL_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "terminal_id": _document_id(
            _TERMINAL_PREFIX, _TERMINAL_TAG, TERMINAL_SCHEMA, body),
        "body": body,
    })


def _publish_terminal(terminal, intent_ref, intent_raw, batch_root_ref,
                      batch_root_raw, directory):
    terminal_raw = CI.canonical_bytes(terminal)
    terminal_ref = terminal_reference(terminal)
    assignments = (
        (terminal_ref, terminal_raw), (intent_ref, intent_raw),
        (batch_root_ref, batch_root_raw))
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [terminal_ref], assignments, _terminal_registry())
        session = ARCHIVE.open_archive_session(_terminal_registry())
        result = session.archive(resolved, directory)
        loaded = session.load(directory, result["manifest_id"])
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            "A1 terminal could not be published") from exc
    if (
            result["root_publication"] != "PUBLISHED" or
            loaded.root_ids != (terminal["terminal_id"],) or
            loaded.artifact_bytes(terminal["terminal_id"]) != terminal_raw):
        raise CausalSymmetryAttemptRejected(
            "A1 terminal publication did not establish one new root")
    return result["manifest_id"]


def _open_completed_attempt_state(base_directory, attempt_id,
                                  terminal_manifest_id):
    if (
            not isinstance(attempt_id, str) or
            not attempt_id.startswith(_INTENT_PREFIX) or
            not isinstance(terminal_manifest_id, str) or
            not terminal_manifest_id):
        raise CausalSymmetryAttemptRejected(
            "completed A1 attempt locator is invalid")
    directory = _attempt_directory(base_directory, attempt_id)
    try:
        terminal_session = ARCHIVE.open_archive_session(_terminal_registry())
        terminal_closure = terminal_session.load(
            os.path.join(directory, "terminal"), terminal_manifest_id)
        if len(terminal_closure.root_ids) != 1:
            raise CausalSymmetryAttemptRejected(
                "A1 terminal archive has multiple roots")
        terminal_raw = terminal_closure.artifact_bytes(
            terminal_closure.root_ids[0])
        terminal = loads_terminal(terminal_raw)
        if terminal["body"]["attempt_id"] != attempt_id:
            raise CausalSymmetryAttemptRejected(
                "A1 terminal belongs to another attempt")
        intent_ref = terminal["body"]["intent_root"]
        batch_ref = terminal["body"]["batch_archive_root"]
        intent_raw = terminal_closure.artifact_bytes(intent_ref["artifact_id"])
        batch_raw = terminal_closure.artifact_bytes(batch_ref["artifact_id"])
        _reference_matches_raw(intent_ref, intent_raw, "A1 intent snapshot")
        _reference_matches_raw(batch_ref, batch_raw, "A1 batch snapshot")

        intent_session = ARCHIVE.open_archive_session(_intent_registry())
        intent_closure = intent_session.load(
            os.path.join(directory, "intent"),
            terminal["body"]["intent_archive_manifest_id"])
        if (
                intent_closure.root_ids != (attempt_id,) or
                intent_closure.artifact_bytes(attempt_id) != intent_raw):
            raise CausalSymmetryAttemptRejected(
                "fresh A1 intent differs from terminal snapshot")
        intent, request = _validate_loaded_intent(intent_closure)

        batch_session = BATCH_ARCHIVE.open_normal_return_batch_archive_session()
        loaded_batch = batch_session._archive.load(
            os.path.join(directory, "batch"),
            terminal["body"]["batch_archive_manifest_id"])
        batch_state = BATCH_ARCHIVE._state_from_loaded_closure(loaded_batch)
        batch_capability = batch_session._fresh_capability(
            loaded_batch, os.path.join(directory, "batch"))
        if (
                batch_state["root_reference"] != batch_ref or
                CI.canonical_bytes(batch_state["root"]) != batch_raw or
                batch_state["request"] != request or
                batch_state["root"]["body"]["solver_route_profile"] !=
                    _ROUTE or
                len(batch_state["v2_bundle"]["body"]["proposals"]) != 1):
            raise CausalSymmetryAttemptRejected(
                "fresh A1 batch differs from intent/terminal linkage")
        if (
                terminal["body"]["coordinates"] !=
                    intent["body"]["coordinates"] or
                terminal["body"]["request_reference"] !=
                    intent["body"]["request_reference"]):
            raise CausalSymmetryAttemptRejected(
                "A1 terminal differs from prelaunch intent")
    except CausalSymmetryAttemptRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise CausalSymmetryAttemptRejected(
            "completed A1 attempt could not be freshly reopened") from exc
    return {
        "base_directory": os.path.abspath(base_directory),
        "attempt_id": attempt_id,
        "terminal_manifest_id": terminal_manifest_id,
        "terminal": terminal,
        "terminal_raw": terminal_raw,
        "intent": intent,
        "request": request,
        "batch_state": batch_state,
        "batch_capability": batch_capability,
    }


class CompletedCausalSymmetryAttempt:
    """Immutable process-local handle to three freshly reopened roots."""

    __slots__ = (
        "_base_directory", "_attempt_id", "_terminal_manifest_id",
        "_terminal_raw", "_batch_capability", "_sealed")

    def __init__(self, state, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CausalSymmetryAttemptRejected(
                "completed A1 attempt lacks its archive factory")
        object.__setattr__(self, "_base_directory", state["base_directory"])
        object.__setattr__(self, "_attempt_id", state["attempt_id"])
        object.__setattr__(
            self, "_terminal_manifest_id", state["terminal_manifest_id"])
        object.__setattr__(self, "_terminal_raw", state["terminal_raw"])
        object.__setattr__(
            self, "_batch_capability", state["batch_capability"])
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("completed A1 attempts are immutable")

    def __reduce__(self):
        raise TypeError("completed A1 attempts are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("completed A1 attempts are process-local")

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

    def qualify_many(self):
        return self._batch_capability.qualify_many()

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


_FACTORY_TOKEN = object()


def load_completed_attempt(base_directory, attempt_id, terminal_manifest_id):
    return CompletedCausalSymmetryAttempt(
        _open_completed_attempt_state(
            base_directory, attempt_id, terminal_manifest_id),
        _factory_token=_FACTORY_TOKEN)


def supervise_a1_member(
        level, *, base_directory, attempt_nonce, invocation_ordinal,
        retry_of_attempt_id=None, environment=None,
        source_mode=_SOURCE_MODE):
    """Run and archive one source-blind A1 parameter constructor attempt."""
    if source_mode != _SOURCE_MODE:
        raise CausalSymmetryAttemptRejected(
            "causal A1 production accepts only source-blind discovery mode")
    prepared = ADAPTER._prepare_a1_symmetry_category(
        level, environment=environment, source_mode=source_mode)
    intent, components = _build_intent(
        prepared, attempt_nonce, invocation_ordinal, retry_of_attempt_id)
    base = ARCHIVE._ensure_directory(base_directory)
    directory = _attempt_directory(base, intent["attempt_id"])
    try:
        os.mkdir(directory)
        ARCHIVE._fsync_directory(base)
    except FileExistsError as exc:
        raise CausalSymmetryAttemptRejected(
            "A1 attempt identity was already allocated; retry needs a new "
            "nonce") from exc
    except OSError as exc:
        raise CausalSymmetryAttemptRejected(
            "A1 attempt directory could not be allocated") from exc
    intent_manifest_id, intent_ref, intent_raw = _publish_intent(
        intent, prepared, components, os.path.join(directory, "intent"))

    launched = {"observed": False}

    def launch_observer():
        if launched["observed"]:
            raise CausalSymmetryAttemptRejected(
                "A1 constructor launch was observed more than once")
        if not _archive_root_files(os.path.join(directory, "intent")):
            raise CausalSymmetryAttemptRejected(
                "A1 constructor launch preceded its durable intent")
        launched["observed"] = True

    try:
        batch = ADAPTER.propose_a1_symmetry_category(
            level, environment=prepared["environment"],
            source_mode=source_mode, launch_observer=launch_observer)
    except Exception as exc:
        raise CausalSymmetryAttemptNonterminal(
            "A1 constructor did not yield a completed normal-return batch",
            intent["attempt_id"], intent_manifest_id) from exc
    if not launched["observed"]:
        raise CausalSymmetryAttemptNonterminal(
            "A1 constructor returned without a launch observation",
            intent["attempt_id"], intent_manifest_id)
    try:
        if (
                batch.request != prepared["request"] or
                len(batch.proposal_ids) != 1):
            raise CausalSymmetryAttemptRejected(
                "A1 normal return differs from its prelaunch request")
        bridge = BRIDGE.bridge_resolved_proposal_batch(batch)
        batch_session = BATCH_ARCHIVE.open_normal_return_batch_archive_session()
        batch_capability = batch_session.archive_bridge(
            bridge, os.path.join(directory, "batch"))
        batch_state = BATCH_ARCHIVE._capability_state(batch_capability)
        batch_root_ref = batch_state["root_reference"]
        batch_root_raw = CI.canonical_bytes(batch_state["root"])
        terminal = _build_terminal(
            intent, intent_manifest_id, intent_ref, batch_capability,
            batch_root_ref)
        terminal_manifest_id = _publish_terminal(
            terminal, intent_ref, intent_raw, batch_root_ref, batch_root_raw,
            os.path.join(directory, "terminal"))
    except Exception as exc:
        raise CausalSymmetryAttemptNonterminal(
            "A1 normal return did not reach a complete terminal archive",
            intent["attempt_id"], intent_manifest_id) from exc
    return load_completed_attempt(
        base, intent["attempt_id"], terminal_manifest_id)
