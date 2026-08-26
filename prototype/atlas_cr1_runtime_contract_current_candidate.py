"""Flat-current exact-byte RuntimeContract for the CR-1 receipt lane.

This document preserves the reviewed CR-1 Runtime schema while selecting the
current 33-profile compiler through the flat current component snapshot and
binding the flat current base Runtime.  The three additional profiles close
the typed current component, subject, and identity provenance that did not
exist in the frozen 30-profile Runtime.  Numbered Runtime and component
predecessors remain historical source evidence only; opening this Runtime does
not execute them.

The contract grants no scientific verdict, admission, release, writer, or
product authority.
"""

import functools
import hashlib
import json
import os

import jsonschema

import atlas_runtime_contract_current_candidate as BASE
import atlas_validator_component_current_candidate as COMPONENTS
import atlas_validator_component_current_runtime as CALLBACKS
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1


SCHEMA = CR1.CR1_RUNTIME_SCHEMA
AUTHORITY = CR1.CR1_RUNTIME_AUTHORITY
REGISTRY_SHA256 = (
    "796fd5e3d234590d3a481b714ae816c5cdf3fccdef891fab4170b1fb60ccc518")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_cr1_runtime_contract_current_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_runtime_contract_v2_candidate.schema.json")
_BASE_PATH = "prototype/atlas_runtime_contract_current_candidate.json"
_COMPONENT_PATH = (
    "prototype/atlas_validator_component_current_candidate.json")


class CurrentCR1RuntimeContractRejected(ValueError):
    """The flat-current CR-1 Runtime failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _repo_file(relative):
    if not isinstance(relative, str) or not relative:
        raise CurrentCR1RuntimeContractRejected(
            "current CR-1 Runtime source path is invalid")
    root = os.path.realpath(REPO)
    path = os.path.realpath(os.path.join(root, relative))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise CurrentCR1RuntimeContractRejected(
            "current CR-1 Runtime source is not one repository file")
    return path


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


@functools.lru_cache(maxsize=1)
def _validated_sources():
    base_document, base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SHA256)
    components = COMPONENTS.open_default_current_validator_component_registry()
    callbacks = CALLBACKS.open_current_validator_callbacks(components)
    compiler = callbacks.resolve_component(
        CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    if compiler is not (
            CR1.compile_scalar_a1_profile_registry_current_candidate):
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime resolved a different compiler")
    binding = components.component_binding(
        CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    components.validate_component_binding(
        binding, CR1.CR1_PROFILE_COMPONENT_ROLE,
        scope=CR1.CR1_PROFILE_COMPONENT_SCOPE)
    profile_registry = compiler()
    if profile_registry.document["registry_id"] != (
            CR1.CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID):
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 profile registry changed")

    component = binding["payload"]["component"]
    source_names = tuple(sorted(set(
        component["dependency_paths"] +
        list(CR1._CURRENT_RUNTIME_SELECTION_FILES))))
    raw_by_name = {
        relative: open(_repo_file(relative), "rb").read()
        for relative in source_names}
    if raw_by_name[_BASE_PATH] != base_raw:
        raise CurrentCR1RuntimeContractRejected(
            "flat-current base Runtime bytes changed during selection")
    if raw_by_name[_COMPONENT_PATH] != components.raw:
        raise CurrentCR1RuntimeContractRejected(
            "flat-current component bytes changed during selection")
    return (
        _copy_exact(base_document), base_raw, components, _copy_exact(binding),
        profile_registry, source_names, raw_by_name)


def expected_document():
    (
        _base_document, _base_raw, _components, binding,
        _profile_registry, source_names, raw_by_name,
    ) = _validated_sources()
    components = [{
        "logical_name": relative,
        "artifact": _source_reference(relative, raw_by_name[relative]),
    } for relative in source_names]
    references = {
        row["logical_name"]: row["artifact"] for row in components}
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "base_runtime_contract": references[_BASE_PATH],
        "effective_component_registry": references[_COMPONENT_PATH],
        "profile_registry": {
            "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
            "registry_id": CR1.CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID,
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
    return {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "runtime_id": CR1._CR1_RUNTIME_PREFIX + _sha256(
            CI.canonical_bytes([CR1._CR1_RUNTIME_TAG, body])),
        "body": body,
    }


@functools.lru_cache(maxsize=1)
def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def validate_registry(document, *, require_released=False):
    if require_released:
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime has no released authority")
    try:
        jsonschema.validate(document, _load_schema())
    except jsonschema.ValidationError as exc:
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime changed schema") from exc
    try:
        CR1._validate_cr1_runtime_contract(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime failed its semantic contract") from exc
    if document != expected_document():
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime differs from current exact sources")
    return document


def loads_registry(raw):
    if not isinstance(raw, bytes):
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime input is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime is not exact JSON") from exc
    if (
            raw != CI.canonical_bytes(document) + b"\n" or
            _sha256(raw) != REGISTRY_SHA256):
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime differs from its selected bytes")
    return validate_registry(document)


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    if require_released:
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime has no released authority")
    if (
            not isinstance(path, str) or not path or os.path.islink(path) or
            not os.path.isfile(path)):
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime path is not one real file")
    with open(path, "rb") as handle:
        raw = handle.read()
    document = loads_registry(raw)
    if (
            expected_semantic_sha256 is not None and
            expected_semantic_sha256 != _sha256(raw)):
        raise CurrentCR1RuntimeContractRejected(
            "flat-current CR-1 Runtime differs from its requested bytes")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    _document, raw = load_registry(path)
    return _sha256(raw)


def runtime_reference(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SHA256)
    else:
        validate_registry(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document["runtime_id"], SCHEMA, raw)


def artifact_assignments(document=None):
    """Return the Runtime, sources, and typed flat provenance closure."""
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SHA256)
    else:
        validate_registry(document)
    source_names = _validated_sources()[5]
    raw_by_name = _validated_sources()[6]
    assignments = [
        (_source_reference(relative, raw_by_name[relative]),
         raw_by_name[relative])
        for relative in source_names]
    identities = (
        COMPONENTS.IDENTITIES.open_default_current_identity_registry())
    subjects = (
        COMPONENTS.SUBJECTS.open_default_current_subject_artifact_registry())
    components = COMPONENTS.open_default_current_validator_component_registry()
    assignments.extend((
        (identities.artifact_reference, identities.raw),
        (subjects.artifact_reference, subjects.raw),
        (components.artifact_reference, components.raw),
    ))
    runtime_raw = CI.canonical_bytes(document)
    assignments.append((
        CONTRACT.artifact_reference(
            document["runtime_id"], SCHEMA, runtime_raw),
        runtime_raw))
    assignments.sort(key=lambda row: row[0]["artifact_id"])
    return tuple(assignments)
