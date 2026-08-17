"""Generate the flat-current Atlas Runtime contract candidate.

The frozen v1 Runtime artifact supplies only the already reviewed record,
engine, adapter, source-path, and release-blocker semantics.  Current identity,
subject/artifact, validator-component, and callback bindings are rebuilt from
one process-local flat-current snapshot.  The legacy claim contract is read as
exact frozen bytes and is never imported or executed.
"""

import argparse
import copy
import hashlib
import os
import tempfile

import atlas_profile_registry as ATLAS
import atlas_subject_artifact_current_candidate as SUBJECTS
import atlas_validator_component_current_candidate as COMPONENTS
import atlas_validator_component_current_runtime as CALLBACKS
import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES
import solver_verifier_contract as CONTRACT


SCHEMA = "atlas-runtime-contract-current@v1-candidate"
CONTRACT_VERSION = (
    "autotqft-atlas-runtime@flat-current-interface-candidate-1")
AUTHORITY = "runtime_binding_only_no_admission_no_writer_no_product"
CONTRACT_SEMANTICS = (
    "v1-record-and-engine-semantics-rebound-to-one-flat-current-interface-"
    "snapshot-without-runtime-predecessor-execution")

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DEFAULT_OUTPUT = os.path.join(
    HERE, "atlas_runtime_contract_current_candidate.json")
FROZEN_RUNTIME = os.path.join(HERE, "atlas_runtime_contract_v1_candidate.json")
FROZEN_RUNTIME_RAW_SHA256 = (
    "7e011b5ea866572c7c75edea228727fe04a81c3f88265721a1178b27c768364c")
FROZEN_RUNTIME_SEMANTIC_SHA256 = (
    "2eda5b1b7b70255751abc9634ce4f1cd89519311b6aecf7d91adc30a736aab97")
ATLAS_PATH = os.path.join(HERE, "atlas_profile_registry_proposal.json")
ATLAS_RAW_SHA256 = (
    "b29f999e127283daaa4de2cf832817b27834f1da4fa0bec0db24190c1c745a2a")
ATLAS_SEMANTIC_SHA256 = (
    "0601662b4053d61a2ab2da71275ad9761e4f149119445f6200ac9be2f358fb9d")
LEGACY_CLAIM_PATH = os.path.join(
    HERE, "atlas_claim_contract_registry_proposal.json")
LEGACY_CLAIM_RAW_SHA256 = (
    "65b35879e1a91ce57ab8c0388bbe2b97192cb546c5f8743bd9527e65224aca99")
LEGACY_CLAIM_SEMANTIC_SHA256 = (
    "1457a3b5b08be1e2bbd9aab31e1f5ba8477fcfd052e0761c3dcd023c6a7560fb")

_BLOB_FIELDS = (
    "support_record_schema",
    "support_record_validator",
    "support_record_v2_schema",
    "support_record_v2_validator",
    "successor_admission_schema",
    "successor_admission_validator",
    "successor_admission_v2_schema",
    "successor_admission_v2_validator",
    "successor_claim_schema",
    "successor_claim_validator",
    "successor_admission_v3_schema",
    "successor_admission_v3_validator",
    "record_engine",
    "record_state_engine",
    "record_assembly_engine",
    "physical_dag_schema",
    "physical_dag_codec",
    "successor_state_schema",
    "successor_state_validator",
    "successor_assembly_schema",
    "successor_assembly_validator",
    "validation_session",
)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _load_frozen(path, raw_sha256, semantic_sha256, label):
    if os.path.islink(path) or not os.path.isfile(path):
        raise ValueError(label + " is not one frozen regular file")
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ValueError(label + " is not exact UTF-8 JSON") from exc
    if (
            _sha256(raw) != raw_sha256 or
            _sha256(CI.canonical_bytes(document)) != semantic_sha256):
        raise ValueError(label + " differs from its frozen exact bytes")
    return document, raw


def _repo_blob(relative):
    root = os.path.realpath(REPO)
    path = os.path.realpath(os.path.join(root, relative))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise ValueError("Runtime source binding is not one repository file")
    with open(path, "rb") as handle:
        raw = handle.read()
    return {"path": relative, "sha256": _sha256(raw)}


def _artifact_reference(prefix, document, raw):
    return CONTRACT.artifact_reference(
        prefix + _sha256(raw), document["schema"], raw,
        media_type="application/json")


def build_document():
    frozen, _frozen_raw = _load_frozen(
        FROZEN_RUNTIME, FROZEN_RUNTIME_RAW_SHA256,
        FROZEN_RUNTIME_SEMANTIC_SHA256, "frozen v1 Runtime")
    atlas, atlas_raw = _load_frozen(
        ATLAS_PATH, ATLAS_RAW_SHA256, ATLAS_SEMANTIC_SHA256,
        "Atlas profile registry")
    ATLAS.validate_registry(atlas)
    legacy, legacy_raw = _load_frozen(
        LEGACY_CLAIM_PATH, LEGACY_CLAIM_RAW_SHA256,
        LEGACY_CLAIM_SEMANTIC_SHA256, "legacy claim contract")

    identities = IDENTITIES.open_default_current_identity_registry()
    subjects = SUBJECTS.open_default_current_subject_artifact_registry()
    components = COMPONENTS.open_default_current_validator_component_registry()
    callbacks = CALLBACKS.open_current_validator_callbacks(components)
    if (
            subjects.identity_domain_registry != identities.artifact_reference or
            components.document["identity_domain_registry"] !=
                identities.artifact_reference or
            components.document["subject_artifact_registry"] !=
                subjects.artifact_reference):
        raise ValueError("flat-current registries do not form one snapshot")

    component_rows = []
    for old_row in frozen["required_component_scopes"]:
        role = old_row["role"]
        scope = old_row["scope"]
        component_rows.append({
            "role": role,
            "scope": scope,
            "component": callbacks.callback_binding(role, scope=scope),
        })

    document = {
        "schema": SCHEMA,
        "contract_version": CONTRACT_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "contract_semantics": CONTRACT_SEMANTICS,
        "historical_source_chain_required_at_runtime": False,
        "callbacks_activated": True,
        "scientific_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "migration_authority": False,
        "compatibility_authority": False,
        "identity_domain_registry": identities.artifact_reference,
        "atlas_profile_registry": _artifact_reference(
            "atlas-profile-registry-proposal-sha256-", atlas, atlas_raw),
        "subject_artifact_contract": subjects.artifact_reference,
        "validator_component_registry": components.artifact_reference,
        "legacy_claim_contract": {
            "artifact": _artifact_reference(
                "atlas-claim-contract-registry-proposal-sha256-",
                legacy, legacy_raw),
            "semantic_binding": {
                "schema": legacy["schema"],
                "registry_version": legacy["registry_version"],
                "semantic_sha256": LEGACY_CLAIM_SEMANTIC_SHA256,
            },
            "role": "byte_exact_differential_target_only",
            "accepted_by_successor": False,
            "automatic_upgrade": False,
        },
        "supported_record_families": copy.deepcopy(
            frozen["supported_record_families"]),
        "required_component_scopes": component_rows,
        "engine_policy": copy.deepcopy(frozen["engine_policy"]),
        "adapter_policy": copy.deepcopy(frozen["adapter_policy"]),
        "release_blockers": copy.deepcopy(frozen["release_blockers"]),
    }
    for field in _BLOB_FIELDS:
        document[field] = _repo_blob(frozen[field]["path"])
    return document


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    output = os.path.realpath(args.output)
    if os.path.dirname(output) != os.path.realpath(HERE):
        raise ValueError("current Runtime artifact output must stay in prototype")
    raw = CI.canonical_bytes(build_document()) + b"\n"
    descriptor, temporary = tempfile.mkstemp(
        prefix=".atlas-runtime-current-", dir=HERE)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, output)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(_sha256(raw))


if __name__ == "__main__":
    main()
