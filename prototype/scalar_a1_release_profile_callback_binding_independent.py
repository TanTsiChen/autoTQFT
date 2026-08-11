"""Independent stdlib replay of the scalar/A1 callback-definition binding."""

import hashlib
import json
import os

import scalar_a1_release_profile_registry_snapshot_independent as PROFILE


SCHEMA = "scalar-a1-release-profile-callback-binding@v1-candidate"
BINDING_VERSION = (
    "autotqft-scalar-a1-release-profile-callback-binding@candidate-1")
BINDING_PREFIX = "scalar-a1-release-profile-callback-binding-sha256-"
BINDING_TAG = "autotqft-scalar-a1-release-profile-callback-binding@v1"
AUTHORITY = "exact_callback_definition_binding_only_no_execution_or_release"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)


class IndependentScalarA1CallbackBindingRejected(ValueError):
    """The independent callback-definition replay failed closed."""


def _repo_file(repo, relative):
    if (
            not isinstance(relative, str) or not relative.startswith(
                "prototype/") or os.path.isabs(relative) or
            "\\" in relative or "//" in relative or
            any(part in {"", ".", ".."} for part in relative.split("/"))):
        raise IndependentScalarA1CallbackBindingRejected(
            "callback source path is not portable")
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath((root, path)) != root:
        raise IndependentScalarA1CallbackBindingRejected(
            "callback source escapes the repository")
    if not os.path.isfile(path) or os.path.islink(path):
        raise IndependentScalarA1CallbackBindingRejected(
            "callback source is absent or symbolic")
    return path


def _parse_exact(raw, label):
    if not isinstance(raw, bytes):
        raise IndependentScalarA1CallbackBindingRejected(
            label + " is not exact bytes")
    canonical_raw = raw[:-1] if raw.endswith(b"\n") else raw
    if canonical_raw.endswith(b"\n"):
        raise IndependentScalarA1CallbackBindingRejected(
            label + " has multiple trailing newlines")
    try:
        document = json.loads(
            canonical_raw.decode("utf-8"),
            object_pairs_hook=PROFILE._no_duplicate_object,
            parse_float=lambda _value: (_ for _ in ()).throw(
                IndependentScalarA1CallbackBindingRejected(
                    label + " contains a floating-point value")))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise IndependentScalarA1CallbackBindingRejected(
            label + " is not exact UTF-8 JSON") from exc
    if PROFILE._canonical(document).encode("utf-8") != canonical_raw:
        raise IndependentScalarA1CallbackBindingRejected(
            label + " is not canonically spelled")
    return document, canonical_raw


def replay(binding_raw, profile_raw, *, repo=REPO):
    profile = PROFILE.replay(profile_raw)
    document, canonical_raw = _parse_exact(
        binding_raw, "callback-definition binding")
    if set(document) != {"schema", "binding_version", "binding_id", "body"}:
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding changed its envelope")
    if (
            document["schema"] != SCHEMA or
            document["binding_version"] != BINDING_VERSION):
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding changed its fixed version")
    body = document["body"]
    required = {
        "activation", "authority", "profile_registry_snapshot", "callbacks",
        "callback_definition_sources", "profile_coverage_complete",
        "all_callbacks_repo_local_exact_source_bound",
        "callback_execution_independently_replayed",
        "execution_influence_closure_complete",
        "non_python_dependency_closure_complete",
        "instance_occurrence_closure_complete", "activation_blockers",
        "scientific_authority", "release_authority", "admission_authority",
        "current_view_authority", "writer_authority", "product_authority",
        "external_union_authority", "genesis_authority",
    }
    if not isinstance(body, dict) or set(body) != required:
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding changed its body")
    if (
            body["activation"] != "release-candidate" or
            body["authority"] != AUTHORITY or
            any(body[field] is not False for field in (
                "scientific_authority", "release_authority",
                "admission_authority", "current_view_authority",
                "writer_authority", "product_authority",
                "external_union_authority", "genesis_authority"))):
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding crossed its no-authority boundary")

    canonical_profile = (
        profile_raw[:-1] if profile_raw.endswith(b"\n") else profile_raw)
    expected_profile_binding = {
        "registry_id": PROFILE.EXPECTED_REGISTRY_ID,
        "semantic_sha256": hashlib.sha256(canonical_profile).hexdigest(),
        "exact_file_sha256": hashlib.sha256(profile_raw).hexdigest(),
        "profile_count": PROFILE.EXPECTED_PROFILE_COUNT,
    }
    if body["profile_registry_snapshot"] != expected_profile_binding:
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding names another profile snapshot")

    sources = body["callback_definition_sources"]
    source_by_path = {}
    for row in sources:
        if not isinstance(row, dict) or set(row) != {
                "logical_path", "sha256", "byte_count"}:
            raise IndependentScalarA1CallbackBindingRejected(
                "callback source row changed shape")
        path = row["logical_path"]
        if path in source_by_path:
            raise IndependentScalarA1CallbackBindingRejected(
                "callback source row is duplicated")
        raw = open(_repo_file(repo, path), "rb").read()
        if (
                row["sha256"] != hashlib.sha256(raw).hexdigest() or
                row["byte_count"] != len(raw)):
            raise IndependentScalarA1CallbackBindingRejected(
                "callback source bytes changed")
        source_by_path[path] = row
    if [row["logical_path"] for row in sources] != sorted(source_by_path):
        raise IndependentScalarA1CallbackBindingRejected(
            "callback sources are not canonically ordered")

    callbacks = body["callbacks"]
    if not isinstance(callbacks, list) or len(callbacks) != 170:
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding changed its callback count")
    expected_fields = {
        "artifact_schema", "callback_role", "callable_type", "callable_kind",
        "module", "name", "qualname", "factory_qualname", "first_line",
        "defaults", "keyword_defaults", "closure_values",
        "source_logical_path", "source_sha256",
    }
    keys = []
    for row in callbacks:
        if not isinstance(row, dict) or set(row) != expected_fields:
            raise IndependentScalarA1CallbackBindingRejected(
                "callback row changed its field universe")
        key = (row["artifact_schema"], row["callback_role"])
        keys.append(key)
        source = source_by_path.get(row["source_logical_path"])
        if (
                source is None or row["source_sha256"] != source["sha256"] or
                row["callable_type"] != "builtins.function" or
                row["callback_role"] not in {
                    "validator", "dependency_extractor"} or
                row["callable_kind"] not in {
                    "top-level", "factory-local", "factory-lambda"} or
                not isinstance(row["first_line"], int) or
                row["first_line"] < 1):
            raise IndependentScalarA1CallbackBindingRejected(
                "callback row is not exact-source-bound")
    profile_schemas = set(profile["reachable_artifact_schemas"])
    if (
            keys != sorted(keys) or len(keys) != len(set(keys)) or
            {key[0] for key in keys} != profile_schemas or
            any({role for schema, role in keys if schema == profile_schema} !=
                {"validator", "dependency_extractor"}
                for profile_schema in profile_schemas)):
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding does not cover every profile exactly twice")
    if (
            body["profile_coverage_complete"] is not True or
            body["all_callbacks_repo_local_exact_source_bound"] is not True or
            any(body[field] is not False for field in (
                "callback_execution_independently_replayed",
                "execution_influence_closure_complete",
                "non_python_dependency_closure_complete",
                "instance_occurrence_closure_complete"))):
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding overclaimed its closure")

    expected_id = BINDING_PREFIX + hashlib.sha256(PROFILE._canonical([
        BINDING_TAG, body]).encode("utf-8")).hexdigest()
    if document["binding_id"] != expected_id:
        raise IndependentScalarA1CallbackBindingRejected(
            "callback binding ID does not bind its exact body")
    return {
        "binding_id": expected_id,
        "binding_semantic_sha256": hashlib.sha256(canonical_raw).hexdigest(),
        "profile_registry_id": profile["registry_id"],
        "profile_count": len(profile_schemas),
        "callback_count": len(callbacks),
        "source_count": len(sources),
        "factory_local_count": sum(
            row["callable_kind"] == "factory-local" for row in callbacks),
        "factory_lambda_count": sum(
            row["callable_kind"] == "factory-lambda" for row in callbacks),
        "callback_execution_independently_replayed": False,
        "release_authority": False,
    }
