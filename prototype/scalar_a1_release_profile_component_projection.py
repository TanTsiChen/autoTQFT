"""Direct no-authority profile component for the ADR-0043 projection.

The component selects the direct exact current 88-profile compiler.  It does not
inherit the historical profile-compiler composition or v23--v25 component
chains, dynamically resolve an implementation, or claim that the compiler's
execution/source dependencies are closed.  The
persisted descriptor snapshot, callback-definition binding, dependency-gap
audit, and independently reconstructed conservative repository-byte envelope
are exact prerequisites.  External runtime and package bytes, execution
closure, and all release and scientific authority remain false.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_current_profile_callback_binding as CALLBACKS
import scalar_a1_release_current_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_repository_byte_envelope as REPOSITORY_ENVELOPE


SCHEMA = "scalar-a1-release-profile-component-projection@v1-candidate"
COMPONENT_VERSION = (
    "autotqft-scalar-a1-release-profile-component-projection@candidate-2")
COMPONENT_PREFIX = "scalar-a1-release-profile-component-sha256-"
COMPONENT_TAG = "autotqft-scalar-a1-release-profile-component@v1"
AUTHORITY = "fixed_profile_compiler_resolution_only_no_verdict_or_release"
ROLE = "atlas_profile_registry_validator"
SCOPE = "closed_artifact_scalar_a1_release_origin_support_projection"
ENTRYPOINT_MODULE = (
    "scalar_a1_release_current_direct_profile_registry")
ENTRYPOINT_CALLABLE = (
    "compile_scalar_a1_release_current_profile_registry_direct_candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_COMPONENT = os.path.join(
    _HERE,
    "scalar_a1_release_profile_component_projection_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_profile_component_projection_v1_candidate.schema.json")
ENTRYPOINT_PATH = (
    "prototype/scalar_a1_release_current_direct_profile_registry.py")

_FALSE_AUTHORITY_FIELDS = GAP._FALSE_AUTHORITY_FIELDS


class ScalarA1ReleaseProfileComponentProjectionRejected(ValueError):
    """The direct scalar/A1 profile component failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _component_id(body):
    return COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
        COMPONENT_TAG, body]))


def _repo_file(repo, relative):
    try:
        return GAP._repo_file(repo, relative)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "component projection names an invalid repository file") from exc


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def _source_row(repo, relative):
    raw = open(_repo_file(repo, relative), "rb").read()
    return {
        "logical_path": relative,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
    }


def expected_document(*, repo=REPO):
    snapshot_document, snapshot_raw = SNAPSHOT.load_registry()
    callback_document, callback_raw = CALLBACKS.load_binding()
    envelope_document, envelope_raw = (
        REPOSITORY_ENVELOPE.load_envelope_binding())
    gap_document = GAP.expected_document(repo=repo)
    gap_body = gap_document["body"]
    compiler_source = _source_row(repo, ENTRYPOINT_PATH)
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "role": ROLE,
        "scope": SCOPE,
        "entrypoint": {
            "module": ENTRYPOINT_MODULE,
            "callable": ENTRYPOINT_CALLABLE,
            "source": compiler_source,
        },
        "profile_registry_snapshot": {
            "registry_id": snapshot_document["registry_id"],
            "semantic_sha256": _sha256(CI.canonical_bytes(snapshot_document)),
            "exact_file_sha256": _sha256(snapshot_raw),
            "byte_count": len(snapshot_raw),
            "profile_count": SNAPSHOT.PROFILE_COUNT,
        },
        "callback_definition_binding": {
            "binding_id": callback_document["binding_id"],
            "semantic_sha256": _sha256(CI.canonical_bytes(callback_document)),
            "exact_file_sha256": _sha256(callback_raw),
            "byte_count": len(callback_raw),
            "callback_slot_count": CALLBACKS.CALLBACK_COUNT,
            "definition_source_count": len(
                callback_document["body"]["callback_definition_sources"]),
        },
        "dependency_gap_audit": {
            "audit_id": gap_document["audit_id"],
            "registered_projection_sha256": gap_body[
                "registered_dependency_projection"]["projection_sha256"],
            "registered_file_count": gap_body[
                "registered_dependency_projection"]["file_count"],
            "unclassified_reference_count": gap_body[
                "mechanical_source_path_projection"][
                    "unclassified_reference_count"],
        },
        "repository_byte_envelope": {
            "envelope_id": envelope_document["envelope_id"],
            "semantic_sha256": _sha256(CI.canonical_bytes(
                envelope_document)),
            "exact_file_sha256": _sha256(envelope_raw),
            "byte_count": len(envelope_raw),
            "repository_file_count": envelope_document["body"]["file_count"],
            "repository_total_byte_count": envelope_document["body"][
                "total_byte_count"],
            "independent_inventory_reconstruction_scope":
                envelope_document["body"][
                    "independent_inventory_reconstruction_scope"],
        },
        "direct_fixed_entrypoint_selected": True,
        "broad_component_predecessor_inherited": False,
        "dynamic_component_resolution_selected": False,
        "caller_selected_component_or_callback": False,
        "profile_descriptor_coverage_complete": True,
        "callback_definition_coverage_complete": True,
        "fixed_repository_envelope_inventory_complete": True,
        "complete_execution_influencing_repository_byte_universe_established":
            False,
        "repository_byte_inventory_independently_reconstructed": True,
        "callback_execution_replay_complete": False,
        "execution_influence_closure_complete": False,
        "exact_source_byte_closure_complete": False,
        "artifact_typed_occurrence_closure_complete": False,
        "activation_blockers": [
            "exact_callback_call_reachability_and_dynamic_dispatch_classification",
            "complete_python_and_non_python_execution_dependency_closure",
            "complete_dynamic_external_runtime_and_non_python_byte_closure",
            "direct_qualification_runtime_and_downstream_successor_adapters",
            "artifact_typed_occurrence_closure_and_external_trust",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "component_version": COMPONENT_VERSION,
        "component_id": _component_id(body),
        "body": body,
    }


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "profile component projection has no released authority")
    schema = _load_schema(repo)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "profile component projection failed its exact schema") from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "profile component projection differs from exact prerequisites")
    return document


def load_component(
        path=DEFAULT_COMPONENT, *, expected_component_id=None, repo=REPO,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "profile component projection is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "profile component projection bytes are not canonical")
    validate_document(
        document, repo=repo, require_released=require_released)
    if (
            expected_component_id is not None and
            document["component_id"] != expected_component_id):
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "profile component projection differs from its binding")
    return document, raw


def resolve_component(
        role, *, scope, document=None, repo=REPO,
        require_released=False):
    if role != ROLE or scope != SCOPE:
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "profile component projection received an unselected role/scope")
    if document is None:
        document, _raw = load_component(
            repo=repo, require_released=require_released)
    else:
        validate_document(
            document, repo=repo, require_released=require_released)
    # Keep metadata validation lightweight.  The selected compiler and its
    # module-initialization closure are imported only when the fixed component
    # is actually resolved for execution.
    import scalar_a1_release_current_direct_profile_registry as source

    function = getattr(source, ENTRYPOINT_CALLABLE, None)
    if (
            not callable(function) or
            function.__module__ != ENTRYPOINT_MODULE or
            function.__name__ != ENTRYPOINT_CALLABLE):
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "fixed profile compiler entrypoint changed")
    source = document["body"]["entrypoint"]["source"]
    if source != _source_row(repo, ENTRYPOINT_PATH):
        raise ScalarA1ReleaseProfileComponentProjectionRejected(
            "fixed profile compiler source changed")
    return function


def component_semantic_sha256(path=DEFAULT_COMPONENT):
    document, _raw = load_component(path)
    return _sha256(CI.canonical_bytes(document))
