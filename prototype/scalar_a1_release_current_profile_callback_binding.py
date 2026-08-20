"""Exact callback-definition binding for the flat-current 88 profiles.

This artifact is deliberately separate from the historical 170-callback
binding.  It binds both callbacks for every current descriptor, including the
three typed provenance profiles, but does not establish callback execution,
transitive influence closure, artifact occurrences, or any authority.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import scalar_a1_release_current_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_profile_callback_binding as CALLBACK_COMMON


SCHEMA = "scalar-a1-release-current-profile-callback-binding@v1-candidate"
BINDING_VERSION = (
    "autotqft-scalar-a1-release-current-profile-callback-binding@candidate-1")
BINDING_PREFIX = (
    "scalar-a1-release-current-profile-callback-binding-sha256-")
BINDING_TAG = (
    "autotqft-scalar-a1-release-current-profile-callback-binding@v1")
AUTHORITY = (
    "exact_flat_current_callback_definition_binding_only_no_execution_or_"
    "release")
PROFILE_COUNT = SNAPSHOT.PROFILE_COUNT
CALLBACK_COUNT = PROFILE_COUNT * 2

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_BINDING = os.path.join(
    _HERE,
    "scalar_a1_release_current_profile_callback_binding_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_current_profile_callback_binding_v1_candidate."
    "schema.json")
_FALSE_AUTHORITY_FIELDS = CALLBACK_COMMON._FALSE_AUTHORITY_FIELDS


class ScalarA1ReleaseCurrentProfileCallbackBindingRejected(ValueError):
    """The current exact callback-definition binding failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def callback_definition_row(
        artifact_schema, callback_role, function, source_rows, *, repo=REPO):
    try:
        return CALLBACK_COMMON.callback_definition_row(
            artifact_schema, callback_role, function, source_rows, repo=repo)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback could not be measured exactly") from exc


def _binding_id(body):
    return BINDING_PREFIX + _sha256(CI.canonical_bytes([BINDING_TAG, body]))


def _repo_file(repo, relative):
    try:
        return CALLBACK_COMMON._repo_file(repo, relative)
    except (TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback source path is invalid") from exc


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(_repo_file(repo, relative), encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback-definition binding has no released authority")
    try:
        schema = _load_schema(repo)
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback-definition binding failed its schema") from exc
    body = document["body"]
    if (
            document["binding_id"] != _binding_id(body) or
            body["authority"] != AUTHORITY or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback-definition binding crossed its boundary")

    profile_document, profile_raw = SNAPSHOT.load_registry()
    if body["profile_registry_snapshot"] != {
            "registry_id": SNAPSHOT.REGISTRY_ID,
            "semantic_sha256": SNAPSHOT.snapshot_sha256(),
            "exact_file_sha256": _sha256(profile_raw),
            "profile_count": SNAPSHOT.PROFILE_COUNT,
            }:
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback binding names another profile snapshot")
    profile_schemas = {
        row["artifact_schema"]
        for row in profile_document["body"]["profiles"]}

    sources = body["callback_definition_sources"]
    source_by_path = {}
    for row in sources:
        path = row["logical_path"]
        if path in source_by_path:
            raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
                "current callback binding repeats a source path")
        raw = open(_repo_file(repo, path), "rb").read()
        if (
                row["sha256"] != _sha256(raw) or
                row["byte_count"] != len(raw)):
            raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
                "current callback source bytes changed")
        source_by_path[path] = row
    if [row["logical_path"] for row in sources] != sorted(source_by_path):
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback source rows are not canonical")

    callbacks = body["callbacks"]
    keys = [(row["artifact_schema"], row["callback_role"])
            for row in callbacks]
    if (
            len(callbacks) != CALLBACK_COUNT or
            len(keys) != len(set(keys)) or
            keys != sorted(keys) or
            {key[0] for key in keys} != profile_schemas or
            any({role for schema, role in keys if schema == profile} !=
                {"dependency_extractor", "validator"}
                for profile in profile_schemas)):
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback binding does not cover every profile twice")
    for row in callbacks:
        source = source_by_path.get(row["source_logical_path"])
        if source is None or row["source_sha256"] != source["sha256"]:
            raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
                "current callback differs from its definition source")
        if (
                row["callable_type"] != "builtins.function" or
                row["callable_kind"] not in {
                    "top-level", "factory-local", "factory-lambda"} or
                (row["callable_kind"] == "top-level") !=
                    (row["factory_qualname"] is None) or
                row["first_line"] < 1):
            raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
                "current callback callable identity is invalid")
    if (
            body["profile_coverage_complete"] is not True or
            body["all_callbacks_repo_local_exact_source_bound"] is not True or
            body["callback_execution_independently_replayed"] is not False or
            body["execution_influence_closure_complete"] is not False or
            body["non_python_dependency_closure_complete"] is not False or
            body["instance_occurrence_closure_complete"] is not False):
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback binding misstated its established scope")
    return document


def load_binding(
        path=DEFAULT_BINDING, *, expected_binding_id=None,
        repo=REPO, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback binding is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback binding bytes are not canonical")
    validate_document(
        document, repo=repo, require_released=require_released)
    if (
            expected_binding_id is not None and
            document["binding_id"] != expected_binding_id):
        raise ScalarA1ReleaseCurrentProfileCallbackBindingRejected(
            "current callback binding differs from its exact identity")
    return document, raw


def binding_semantic_sha256(path=DEFAULT_BINDING):
    document, _raw = load_binding(path)
    return _sha256(CI.canonical_bytes(document))
