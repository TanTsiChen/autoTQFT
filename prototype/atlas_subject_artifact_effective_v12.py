"""Compile the immutable subject/artifact successor chain once.

This release-candidate compiler materializes the exact proposal-10 root plus
the v2--v12 successor overlays.  It changes no predecessor bytes and grants no
claim, verdict, admission, writer, migration, or product authority.  The
compiled contract exists so a future generic claim runtime can bind one exact
effective vocabulary instead of silently consulting incompatible module
globals.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_subject_artifact_registry as ROOT
import atlas_subject_artifact_registry_v2 as V2
import atlas_subject_artifact_registry_v3 as V3
import atlas_subject_artifact_registry_v4 as V4
import atlas_subject_artifact_registry_v5 as V5
import atlas_subject_artifact_registry_v6 as V6
import atlas_subject_artifact_registry_v7 as V7
import atlas_subject_artifact_registry_v8 as V8
import atlas_subject_artifact_registry_v9 as V9
import atlas_subject_artifact_registry_v10 as V10
import atlas_subject_artifact_registry_v11 as V11
import atlas_subject_artifact_registry_v12 as V12
import canonical_identity as CI


SCHEMA = "atlas-subject-artifact-effective-contract@v12-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@effective-proposal-21-candidate-1")
AUTHORITY = "compiled_contract_only_no_verdict_no_writer"
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "6f205470c71dc7a89eef78cb2c3c55328bf29519c17c4abd7d46714cf0099c62")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_effective_v12_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_effective_v12_candidate.schema.json")

_MODULES = (ROOT, V2, V3, V4, V5, V6, V7, V8, V9, V10, V11, V12)
_DIGESTS = {
    module: module.PROPOSAL_REGISTRY_SEMANTIC_SHA256
    for module in _MODULES
}
_OPEN_REQUIREMENTS = tuple(sorted(set(V12._OPEN_REQUIREMENTS) | {
    "released_successor_claim_contract",
    "released_successor_claim_runtime_adapter",
}))


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _binding(module, document):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": _DIGESTS[module],
    }


def _read_bound_document(module):
    raw = open(module.DEFAULT_REGISTRY, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("subject/artifact source is not UTF-8") from exc
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if digest != _DIGESTS[module]:
        raise ValueError("subject/artifact source differs from bound digest")
    if (
            document.get("schema") != module.SCHEMA or
            (hasattr(module, "REGISTRY_VERSION") and
             document.get("registry_version") != module.REGISTRY_VERSION)):
        raise ValueError("subject/artifact source binding changed")
    return document


def _check_chain(documents):
    root = documents[ROOT]
    if documents[V2]["base_registry"] != _binding(ROOT, root):
        raise ValueError("v2 does not bind the exact root contract")
    chain = (V2, V3, V4, V5, V6, V7, V8, V9, V10, V11, V12)
    for predecessor, successor in zip(chain, chain[1:]):
        if documents[successor]["base_registry"] != _binding(
                predecessor, documents[predecessor]):
            raise ValueError("subject/artifact successor chain is discontinuous")
    if documents[V12]["n_predecessor_registry"] != _binding(
            V2, documents[V2]):
        raise ValueError("v12 does not bind the exact N predecessor")


@lru_cache(maxsize=1)
def _validated_default_template():
    # The v12 validator recursively validates the exact v11 base chain and its
    # separately bound v2 N predecessor.  Once that theorem-sized static work
    # completes, later calls still reread and rehash every source document but
    # need not repeat the same recursive schema proof for each scientific row.
    V12.load_registry(
        expected_semantic_sha256=V12.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    documents = {module: _read_bound_document(module) for module in _MODULES}
    _check_chain(documents)
    return tuple(
        (module.__name__, _copy_exact(documents[module]))
        for module in _MODULES)


def _default_documents():
    # Re-read every file to detect in-process replacement while reusing the
    # already completed semantic validation of identical content-bound bytes.
    template = dict(_validated_default_template())
    documents = {module: _read_bound_document(module) for module in _MODULES}
    for module in _MODULES:
        if documents[module] != template[module.__name__]:
            raise ValueError("subject/artifact source changed after validation")
    _check_chain(documents)
    return documents


def _unique_rows(rows, label):
    result = {}
    for row in rows:
        row_id = row["id"]
        if row_id in result:
            raise ValueError("duplicate " + label + " id: " + row_id)
        result[row_id] = _copy_exact(row)
    return result


def _compile(documents):
    _check_chain(documents)
    root = documents[ROOT]
    artifacts = _unique_rows(root["artifact_bindings"], "root artifact")
    for module in (V2, V3, V4, V5, V6, V7, V8, V9, V10, V11, V12):
        overlay = documents[module]
        rows = []
        for field in ("replacement_bindings", "additional_replacement_bindings"):
            value = overlay.get(field)
            if value is not None:
                rows.extend(value)
        replacements = _unique_rows(rows, module.__name__ + " replacement")
        for row_id, row in replacements.items():
            if row_id not in artifacts:
                raise ValueError(
                    "successor replacement has no predecessor: " + row_id)
            artifacts[row_id] = row

    additions = _unique_rows(
        documents[V12]["additional_artifact_bindings"],
        "v12 additional artifact")
    for row_id, row in additions.items():
        if row_id in artifacts:
            raise ValueError("additional artifact collides with predecessor")
        artifacts[row_id] = row

    record_profiles = []
    for row_id, row in sorted(artifacts.items()):
        profile = (
            row.get("logical_presentation_identity_profile") or
            row.get("logical_witness_identity_profile") or
            row.get("identity_profile"))
        if profile is None:
            raise ValueError(
                "effective artifact has no record identity: " + row_id)
        record_profiles.append({
            "id": row_id,
            "identity_profile": _copy_exact(profile),
        })

    artifact_ids = set(artifacts)
    for row in root["subject_default_artifacts"]:
        if not set(row["required_artifact_profiles"]) <= artifact_ids:
            raise ValueError("subject default references an unknown artifact")
    for row in root["profile_artifact_policies"]:
        for role in row["effective_required_artifact_roles"]:
            if role["artifact_profile"] not in artifact_ids:
                raise ValueError("profile policy references an unknown artifact")
    for row in artifacts.values():
        for parent in row.get("parent_artifact_roles", []):
            if parent["artifact_profile"] not in artifact_ids:
                raise ValueError("artifact parent references an unknown artifact")

    legacy = []
    for row_id, row in sorted(artifacts.items()):
        if "legacy_profile" in row:
            legacy.append({
                "id": row_id,
                "legacy_profile": _copy_exact(row["legacy_profile"]),
                "status": row["legacy_status"],
            })

    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "product_authority": False,
        "source_registry_closure": [
            _binding(module, documents[module]) for module in _MODULES],
        "identity_domain_registry": _copy_exact(
            documents[V12]["identity_domain_registry"]),
        "artifact_bindings": [
            artifacts[row_id] for row_id in sorted(artifacts)],
        "artifact_record_identity_profiles": record_profiles,
        "subject_bindings": _copy_exact(root["subject_bindings"]),
        "subject_default_artifacts": _copy_exact(
            root["subject_default_artifacts"]),
        "profile_artifact_policies": _copy_exact(
            root["profile_artifact_policies"]),
        "legacy_compatibility_dispositions": legacy,
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def expected_document(*, source_documents=None):
    documents = (
        _default_documents() if source_documents is None else source_documents)
    for module in _MODULES:
        if module not in documents:
            raise ValueError("effective contract source closure is incomplete")
        document = documents[module]
        if hashlib.sha256(CI.canonical_bytes(document)).hexdigest() != (
                _DIGESTS[module]):
            raise ValueError("effective contract source digest changed")
    return _compile(documents)


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("effective contract has no released authority")
    if document != expected_document():
        raise ValueError("effective subject/artifact contract changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("effective contract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("effective contract differs from bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def artifact_binding(document, artifact_id):
    validate_registry(document)
    matches = [
        row for row in document["artifact_bindings"]
        if row["id"] == artifact_id]
    if len(matches) != 1:
        raise ValueError("effective artifact does not resolve exactly once")
    return _copy_exact(matches[0])


def artifact_record_identity_profile(document, artifact_id):
    validate_registry(document)
    matches = [
        row["identity_profile"]
        for row in document["artifact_record_identity_profiles"]
        if row["id"] == artifact_id]
    if len(matches) != 1:
        raise ValueError(
            "effective artifact identity does not resolve exactly once")
    return _copy_exact(matches[0])
