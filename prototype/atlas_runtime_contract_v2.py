"""CR-1 exact-byte RuntimeContract successor candidate.

The v1 complete-envelope RuntimeContract remains byte-for-byte available as a
frozen differential oracle.  This v2 candidate binds the fixed CR-1 profile
registry, its one effective v14 component, and every selected component source
as compact references whose exact bytes must accompany the closure.  It has no
scientific verdict, admission, writer, release, or product authority.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_runtime_contract_v1 as BASE
import atlas_validator_component_effective_v14 as COMPONENTS
import atlas_validator_component_registry_v14 as V14
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1


SCHEMA = CR1.CR1_RUNTIME_SCHEMA
CONTRACT_VERSION = "autotqft-atlas-runtime@cr1-exact-byte-candidate-1"
AUTHORITY = CR1.CR1_RUNTIME_AUTHORITY
REGISTRY_SEMANTIC_SHA256 = (
    "00f2526c870c0723b973b1c3723003289f00a88fd6347d6dbe0b1f8e39bc1c28")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_runtime_contract_v2_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_runtime_contract_v2_candidate.schema.json")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _repo_path(relative):
    return V14._repo_path(REPO, relative)


def _source_profile(relative):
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
    return artifact_schema, media_type


def _source_reference(relative, raw):
    artifact_schema, media_type = _source_profile(relative)
    return CONTRACT.artifact_reference(
        CR1._runtime_component_id(relative, _sha256(raw)),
        artifact_schema, raw, media_type=media_type)


@lru_cache(maxsize=1)
def _validated_sources():
    base_document, base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    component_document, component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    compiler = COMPONENTS.resolve_component(
        V14.ROLE, scope=V14.SCOPE, registry=component_document)
    if compiler is not CR1.compile_scalar_a1_profile_registry_candidate:
        raise ValueError("CR-1 RuntimeContract resolved a different compiler")
    profile_registry = compiler()
    if profile_registry.document["registry_id"] != (
            CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID):
        raise ValueError("CR-1 RuntimeContract profile registry changed")
    binding = COMPONENTS.component_binding(
        V14.ROLE, scope=V14.SCOPE, registry=component_document)
    COMPONENTS.validate_component_binding(
        binding, V14.ROLE, scope=V14.SCOPE, registry=component_document)
    component_paths = binding["payload"]["component"]["dependency_paths"]
    source_names = tuple(sorted(set(
        component_paths + list(CR1._RUNTIME_SELECTION_FILES))))
    raw_by_name = {
        relative: open(_repo_path(relative), "rb").read()
        for relative in source_names}
    if raw_by_name[
            "prototype/atlas_runtime_contract_v1_candidate.json"] != base_raw:
        raise ValueError("frozen v1 RuntimeContract bytes changed during load")
    if raw_by_name[
            "prototype/atlas_validator_component_effective_v14_"
            "candidate.json"] != component_raw:
        raise ValueError("effective v14 bytes changed during load")
    return (
        _copy_exact(base_document), base_raw,
        _copy_exact(component_document), component_raw,
        _copy_exact(binding), source_names, raw_by_name)


def expected_document():
    (
        _base_document, _base_raw, _component_document, _component_raw,
        binding, source_names, raw_by_name,
    ) = _validated_sources()
    components = [
        {
            "logical_name": relative,
            "artifact": _source_reference(relative, raw_by_name[relative]),
        }
        for relative in source_names]
    references = {
        row["logical_name"]: row["artifact"] for row in components}
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "base_runtime_contract": references[
            "prototype/atlas_runtime_contract_v1_candidate.json"],
        "effective_component_registry": references[
            "prototype/atlas_validator_component_effective_v14_"
            "candidate.json"],
        "profile_registry": {
            "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
            "registry_id": CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID,
        },
        "profile_component_binding": binding,
        "components": components,
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "runtime_id": CR1._CR1_RUNTIME_PREFIX + _sha256(
            CI.canonical_bytes([CR1._CR1_RUNTIME_TAG, body])),
        "body": body,
    }
    return document


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("CR-1 RuntimeContract has no released authority")
    CR1._validate_cr1_runtime_contract(document)
    if document != expected_document():
        raise ValueError("CR-1 RuntimeContract differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("CR-1 RuntimeContract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("CR-1 RuntimeContract differs from its binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return _sha256(CI.canonical_bytes(document))


def runtime_reference(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["runtime_id"], SCHEMA, raw)


def artifact_assignments(document=None):
    """Return the RuntimeContract and every exact selected source byte."""
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    expected = expected_document()
    if document != expected:
        raise ValueError("CR-1 RuntimeContract assignment source changed")
    source_names = _validated_sources()[5]
    raw_by_name = _validated_sources()[6]
    assignments = [
        (_source_reference(relative, raw_by_name[relative]),
         raw_by_name[relative])
        for relative in source_names]
    runtime_raw = CI.canonical_bytes(document)
    assignments.append((
        CONTRACT.artifact_reference(
            document["runtime_id"], SCHEMA, runtime_raw),
        runtime_raw))
    assignments.sort(key=lambda row: row[0]["artifact_id"])
    return tuple(assignments)
