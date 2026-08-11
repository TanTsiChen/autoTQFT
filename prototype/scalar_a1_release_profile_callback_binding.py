"""Exact no-authority callback binding for the scalar/A1 profile snapshot.

The persisted document binds every one of the 85 descriptor profiles to one
validator function and one dependency-extractor function returned by the
reviewed compiler.  Factory-local functions and lambdas are not treated as
importable top-level symbols: their exact factory qualname, source bytes,
source line, defaults, keyword defaults, and closure values are recorded.

This closes callback-definition accounting only.  It does not independently
execute the callbacks or close their transitive imports, dynamic data,
non-Python dependencies, instance artifact occurrences, Runtime, trust, or
release authority.
"""

import hashlib
import inspect
import json
import os
import re

import jsonschema

import canonical_identity as CI
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT


SCHEMA = "scalar-a1-release-profile-callback-binding@v1-candidate"
BINDING_VERSION = (
    "autotqft-scalar-a1-release-profile-callback-binding@candidate-1")
BINDING_PREFIX = "scalar-a1-release-profile-callback-binding-sha256-"
BINDING_TAG = "autotqft-scalar-a1-release-profile-callback-binding@v1"
AUTHORITY = "exact_callback_definition_binding_only_no_execution_or_release"
PROFILE_COUNT = SNAPSHOT.PROFILE_COUNT
CALLBACK_COUNT = PROFILE_COUNT * 2

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_BINDING = os.path.join(
    _HERE, "scalar_a1_release_profile_callback_binding_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_profile_callback_binding_v1_candidate.schema.json")

_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)(?!.*[\x00-\x1f\x7f]).+$")
_HEX = re.compile(r"^[0-9a-f]{64}$")
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "release_authority",
    "admission_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
)


class ScalarA1ReleaseProfileCallbackBindingRejected(ValueError):
    """The exact callback-definition binding failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _encode_callback_value(value):
    """Encode only the portable values admitted by the callback binding."""
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, tuple):
        return {
            "kind": "tuple",
            "items": [_encode_callback_value(item) for item in value],
        }
    if isinstance(value, list):
        return {
            "kind": "list",
            "items": [_encode_callback_value(item) for item in value],
        }
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise ScalarA1ReleaseProfileCallbackBindingRejected(
                "callback binding contains a non-string dictionary key")
        return {
            "kind": "dict",
            "items": [{
                "key": key,
                "value": _encode_callback_value(value[key]),
            } for key in sorted(value)],
        }
    raise ScalarA1ReleaseProfileCallbackBindingRejected(
        "callback binding contains a nonportable captured value")


def _callback_source(function, *, repo=REPO):
    path = inspect.getsourcefile(function)
    if path is None:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback lacks inspectable source")
    root = os.path.realpath(repo)
    exact = os.path.realpath(path)
    if os.path.commonpath((root, exact)) != root:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback source is outside the repository")
    relative = os.path.relpath(exact, root).replace(os.sep, "/")
    _repo_file(repo, relative)
    return relative


def _callback_closure_values(function):
    values = []
    for cell in function.__closure__ or ():
        try:
            value = cell.cell_contents
        except ValueError:
            value = {"kind": "empty-cell"}
        values.append(_encode_callback_value(value))
    return {"kind": "tuple", "items": values}


def callback_definition_row(
        artifact_schema, callback_role, function, source_rows, *, repo=REPO):
    """Measure one live callback using the persisted binding vocabulary.

    This helper does not establish execution equivalence.  It only makes the
    generator and the direct compiler apply one exact definition-identity
    rule before either can compare a callback with the persisted binding.
    """
    if not inspect.isfunction(function):
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "profile callback is not a Python function")
    if callback_role not in {"validator", "dependency_extractor"}:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "profile callback role is invalid")
    relative = _callback_source(function, repo=repo)
    raw = open(_repo_file(repo, relative), "rb").read()
    source_rows.setdefault(relative, {
        "logical_path": relative,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
    })
    qualname = function.__qualname__
    factory = None
    kind = "top-level"
    if ".<locals>." in qualname:
        factory = qualname.split(".<locals>.", 1)[0]
        kind = (
            "factory-lambda" if function.__name__ == "<lambda>" else
            "factory-local")
    return {
        "artifact_schema": artifact_schema,
        "callback_role": callback_role,
        "callable_type": (
            type(function).__module__ + "." + type(function).__qualname__),
        "callable_kind": kind,
        "module": function.__module__,
        "name": function.__name__,
        "qualname": qualname,
        "factory_qualname": factory,
        "first_line": function.__code__.co_firstlineno,
        "defaults": _encode_callback_value(function.__defaults__),
        "keyword_defaults": _encode_callback_value(function.__kwdefaults__),
        "closure_values": _callback_closure_values(function),
        "source_logical_path": relative,
        "source_sha256": source_rows[relative]["sha256"],
    }


def _repo_file(repo, relative):
    if not isinstance(relative, str) or not _SAFE_PATH.fullmatch(relative):
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback source path is not portable")
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath((root, path)) != root:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback source escapes the repository")
    if not os.path.isfile(path) or os.path.islink(path):
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback source is absent or symbolic")
    return path


def _binding_id(body):
    return BINDING_PREFIX + _sha256(CI.canonical_bytes([
        BINDING_TAG, body]))


def _load_schema(repo=REPO):
    relative = os.path.relpath(SCHEMA_PATH, REPO).replace(os.sep, "/")
    return json.loads(open(_repo_file(repo, relative), encoding="utf-8").read())


def validate_document(document, *, repo=REPO, require_released=False):
    if require_released:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback-definition binding has no released authority")
    schema = _load_schema(repo)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.validate(document, schema)
    except (jsonschema.SchemaError, jsonschema.ValidationError) as exc:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback-definition binding failed its fixed schema") from exc
    body = document["body"]
    if (
            document["binding_id"] != _binding_id(body) or
            body["authority"] != AUTHORITY or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback-definition binding crossed its fixed boundary")

    profile_document, profile_raw = SNAPSHOT.load_registry()
    profile_binding = body["profile_registry_snapshot"]
    if profile_binding != {
            "registry_id": SNAPSHOT.REGISTRY_ID,
            "semantic_sha256": SNAPSHOT.snapshot_sha256(),
            "exact_file_sha256": _sha256(profile_raw),
            "profile_count": SNAPSHOT.PROFILE_COUNT,
            }:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback binding names another profile snapshot")
    profile_schemas = {
        row["artifact_schema"]
        for row in profile_document["body"]["profiles"]}

    source_rows = body["callback_definition_sources"]
    source_by_path = {}
    for row in source_rows:
        path = row["logical_path"]
        if path in source_by_path:
            raise ScalarA1ReleaseProfileCallbackBindingRejected(
                "callback binding repeats a source path")
        raw = open(_repo_file(repo, path), "rb").read()
        if (
                row["sha256"] != _sha256(raw) or
                row["byte_count"] != len(raw)):
            raise ScalarA1ReleaseProfileCallbackBindingRejected(
                "callback source bytes changed")
        source_by_path[path] = row
    if [row["logical_path"] for row in source_rows] != sorted(source_by_path):
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback source rows are not canonical")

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
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback binding does not cover every profile exactly twice")
    for row in callbacks:
        source = source_by_path.get(row["source_logical_path"])
        if source is None or row["source_sha256"] != source["sha256"]:
            raise ScalarA1ReleaseProfileCallbackBindingRejected(
                "callback differs from its exact definition source")
        if (
                row["callable_type"] != "builtins.function" or
                row["callable_kind"] not in {
                    "top-level", "factory-local", "factory-lambda"} or
                (row["callable_kind"] == "top-level") !=
                    (row["factory_qualname"] is None) or
                row["first_line"] < 1):
            raise ScalarA1ReleaseProfileCallbackBindingRejected(
                "callback callable identity is invalid")

    if (
            body["profile_coverage_complete"] is not True or
            body["all_callbacks_repo_local_exact_source_bound"] is not True or
            body["callback_execution_independently_replayed"] is not False or
            body["execution_influence_closure_complete"] is not False or
            body["non_python_dependency_closure_complete"] is not False or
            body["instance_occurrence_closure_complete"] is not False):
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback binding misstated its established scope")
    return document


def load_binding(
        path=DEFAULT_BINDING, *, expected_binding_id=None,
        repo=REPO, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback binding is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback binding bytes are not canonical")
    validate_document(
        document, repo=repo, require_released=require_released)
    if (expected_binding_id is not None and
            document["binding_id"] != expected_binding_id):
        raise ScalarA1ReleaseProfileCallbackBindingRejected(
            "callback binding differs from its exact expected identity")
    return document, raw


def binding_semantic_sha256(path=DEFAULT_BINDING):
    document, _raw = load_binding(path)
    return _sha256(CI.canonical_bytes(document))
