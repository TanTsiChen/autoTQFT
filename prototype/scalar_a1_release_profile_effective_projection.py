"""Standalone effective binding for the ADR-0043 profile component.

Exactly one role/scope pair resolves to the direct scalar/A1 profile compiler.
There is no inherited component inventory, ambient mutation, fallback, or
caller-selected implementation.  Dependency and release closures remain
explicitly incomplete and every authority is false.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import scalar_a1_release_profile_component_projection as COMPONENT


SCHEMA = "scalar-a1-release-profile-effective-projection@v1-candidate"
EFFECTIVE_VERSION = (
    "autotqft-scalar-a1-release-profile-effective-projection@candidate-1")
EFFECTIVE_PREFIX = "scalar-a1-release-profile-effective-sha256-"
EFFECTIVE_TAG = "autotqft-scalar-a1-release-profile-effective@v1"
AUTHORITY = "single_scope_component_binding_only_no_verdict_or_release"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_EFFECTIVE = os.path.join(
    _HERE,
    "scalar_a1_release_profile_effective_projection_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_profile_effective_projection_v1_candidate.schema.json")
COMPONENT_PATH = (
    "prototype/"
    "scalar_a1_release_profile_component_projection_v1_candidate.json")

_FALSE_AUTHORITY_FIELDS = COMPONENT._FALSE_AUTHORITY_FIELDS


class ScalarA1ReleaseProfileEffectiveProjectionRejected(ValueError):
    """The standalone effective profile binding failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _effective_id(body):
    return EFFECTIVE_PREFIX + _sha256(CI.canonical_bytes([
        EFFECTIVE_TAG, body]))


def _repo_file(repo, relative):
    try:
        return COMPONENT._repo_file(repo, relative)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective projection names an invalid repository file") from exc


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(
        _repo_file(repo, relative), encoding="utf-8").read())


def expected_document(*, repo=REPO):
    component, component_raw = COMPONENT.load_component(repo=repo)
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "source_component": {
            "component_id": component["component_id"],
            "logical_path": COMPONENT_PATH,
            "semantic_sha256": _sha256(CI.canonical_bytes(component)),
            "exact_file_sha256": _sha256(component_raw),
            "byte_count": len(component_raw),
        },
        "scope_index": [{
            "role": COMPONENT.ROLE,
            "scope": COMPONENT.SCOPE,
            "component_id": component["component_id"],
        }],
        "exact_role_count": 1,
        "exact_scope_count": 1,
        "resolver_strategy": "direct_fixed_component_no_dynamic_chain",
        "component_predecessor_inherited": False,
        "ambient_registry_mutation": False,
        "automatic_fallback": False,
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
        "activation_blockers": list(
            component["body"]["activation_blockers"]),
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "effective_version": EFFECTIVE_VERSION,
        "effective_id": _effective_id(body),
        "body": body,
    }


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective profile projection has no released authority")
    schema = _load_schema(repo)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective profile projection failed its exact schema") from exc
    if document != expected_document(repo=repo):
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective profile projection differs from its fixed component")
    return document


def load_effective(
        path=DEFAULT_EFFECTIVE, *, expected_effective_id=None, repo=REPO,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective profile projection is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective profile projection bytes are not canonical")
    validate_document(
        document, repo=repo, require_released=require_released)
    if (
            expected_effective_id is not None and
            document["effective_id"] != expected_effective_id):
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective profile projection differs from its binding")
    return document, raw


def resolve_component(
        role, *, scope, document=None, repo=REPO,
        require_released=False):
    if role != COMPONENT.ROLE or scope != COMPONENT.SCOPE:
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective profile projection received an unselected role/scope")
    if document is None:
        document, _raw = load_effective(
            repo=repo, require_released=require_released)
    else:
        validate_document(
            document, repo=repo, require_released=require_released)
    row = document["body"]["scope_index"]
    if row != [{
            "role": role,
            "scope": scope,
            "component_id": document["body"]["source_component"][
                "component_id"],
            }]:
        raise ScalarA1ReleaseProfileEffectiveProjectionRejected(
            "effective role/scope binding changed")
    component, _component_raw = COMPONENT.load_component(
        expected_component_id=row[0]["component_id"], repo=repo,
        require_released=require_released)
    return COMPONENT.resolve_component(
        role, scope=scope, document=component, repo=repo,
        require_released=require_released)


def effective_semantic_sha256(path=DEFAULT_EFFECTIVE):
    document, _raw = load_effective(path)
    return _sha256(CI.canonical_bytes(document))
