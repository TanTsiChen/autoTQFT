"""ADR 0038 explicit content-bound successor RuntimeContract candidate.

The contract binds the exact scientific vocabularies, support and admission
schemas, validator implementations, and scoped components used by successor
records.  It keeps the legacy claim contract only as a byte-exact
differential target.  Candidate admission is not released admission, and no
function here invokes a writer.
"""

import copy
import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_claim_contract_registry as LEGACY_CLAIMS
import atlas_profile_registry as ATLAS
import atlas_subject_artifact_effective_v12 as SUBJECTS
import atlas_validator_component_effective_v13 as COMPONENTS
import canonical_identity as CI
import identity_domain_registry_artifact_v13 as IDENTITIES


SCHEMA = "atlas-runtime-contract@v1-candidate"
CONTRACT_VERSION = (
    "autotqft-atlas-runtime@transaction-validation-session-candidate-6")
AUTHORITY = "runtime_binding_only_no_admission_no_writer_no_product"
RUNTIME_BODY_SCHEMA = "scientific-runtime-contract-body@v1"
REGISTRY_SEMANTIC_SHA256 = (
    "2eda5b1b7b70255751abc9634ce4f1cd89519311b6aecf7d91adc30a736aab97")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_runtime_contract_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_runtime_contract_v1_candidate.schema.json")

_SUPPORT_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_support_records_v1_candidate.schema.json")
_SUPPORT_VALIDATOR_RELATIVE = "prototype/atlas_support_record_v1.py"
_SUPPORT_V2_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_support_records_v2_candidate.schema.json")
_SUPPORT_V2_VALIDATOR_RELATIVE = "prototype/atlas_support_record_v2.py"
_ADMISSION_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_successor_admission_v1_candidate.schema.json")
_ADMISSION_VALIDATOR_RELATIVE = "prototype/atlas_successor_admission_v1.py"
_ADMISSION_V2_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_successor_admission_v2_candidate.schema.json")
_ADMISSION_V2_VALIDATOR_RELATIVE = (
    "prototype/atlas_successor_admission_v2.py")
_CLAIM_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_successor_claim_v1_candidate.schema.json")
_CLAIM_VALIDATOR_RELATIVE = "prototype/atlas_successor_claim_v1.py"
_ADMISSION_V3_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_successor_admission_v3_candidate.schema.json")
_ADMISSION_V3_VALIDATOR_RELATIVE = (
    "prototype/atlas_successor_admission_v3.py")
_RECORD_ENGINE_RELATIVE = "prototype/atlas_record_engine.py"
_RECORD_STATE_ENGINE_RELATIVE = "prototype/atlas_record_state_engine.py"
_RECORD_ASSEMBLY_ENGINE_RELATIVE = (
    "prototype/atlas_record_assembly_engine.py")
_PHYSICAL_DAG_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_claim_bundle_v1_proposal.schema.json")
_PHYSICAL_DAG_CODEC_RELATIVE = "prototype/atlas_claim_bundle.py"
_STATE_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_successor_state_v1_candidate.schema.json")
_STATE_VALIDATOR_RELATIVE = "prototype/atlas_successor_state_v1.py"
_ASSEMBLY_SCHEMA_RELATIVE = (
    "prototype/schemas/atlas_successor_assembly_v1_candidate.schema.json")
_ASSEMBLY_VALIDATOR_RELATIVE = "prototype/atlas_successor_assembly_v1.py"
_VALIDATION_SESSION_RELATIVE = "prototype/atlas_validation_session.py"

_RUNTIME_PROFILE = {
    "object_kind": "scientific_runtime_contract",
    "identity_profile": "scientific-runtime-contract-body@v1",
    "equivalence_ruleset": (
        "exact-content-bound-runtime-contract-body-equality@v1"),
}
_RECORD_FAMILIES = (
    {
        "id": "scientific_artifact_relation_record",
        "document_schema": (
            "scientific-artifact-relation-record@v1-candidate"),
        "body_schema": "scientific-artifact-relation-record-body@v1",
        "identity_profile": {
            "object_kind": "scientific_artifact_relation_record",
            "identity_profile": (
                "scientific-artifact-relation-record-body@v1"),
            "equivalence_ruleset": (
                "exact-artifact-subject-endpoint-scope-support-body-"
                "equality@v1"),
        },
        "validation_status": "content_bound_candidate",
        "admission_status": "content_bound_candidate_not_released",
        "writer_authority": False,
    },
    {
        "id": "scientific_claim_record",
        "document_schema": (
            "scientific-successor-claim-record@v1-candidate"),
        "body_schema": "scientific-successor-claim-record-body@v1",
        "identity_profile": {
            "object_kind": "scientific_claim_record",
            "identity_profile": (
                "scientific-successor-claim-record-body@v1"),
            "equivalence_ruleset": (
                "exact-key-value-artifact-proposition-support-dependency-"
                "body-equality@v1"),
        },
        "validation_status": "content_bound_candidate",
        "admission_status": "content_bound_candidate_not_released",
        "writer_authority": False,
    },
    {
        "id": "scientific_subject_resolution_record",
        "document_schema": (
            "scientific-subject-resolution-record@v1-candidate"),
        "body_schema": "scientific-subject-resolution-record-body@v1",
        "identity_profile": {
            "object_kind": "scientific_subject_resolution_record",
            "identity_profile": (
                "scientific-subject-resolution-record-body@v1"),
            "equivalence_ruleset": (
                "exact-subject-artifact-proposition-evidence-component-"
                "support-body-equality@v1"),
        },
        "validation_status": "content_bound_candidate",
        "admission_status": "content_bound_candidate_not_released",
        "writer_authority": False,
    },
    {
        "id": "scientific_subject_resolution_record_v2",
        "document_schema": (
            "scientific-subject-resolution-record@v2-candidate"),
        "body_schema": "scientific-subject-resolution-record-body@v2",
        "identity_profile": {
            "object_kind": "scientific_subject_resolution_record",
            "identity_profile": (
                "scientific-subject-resolution-record-body@v2"),
            "equivalence_ruleset": (
                "exact-subject-parent-artifact-proposition-direct-result-"
                "dependency-body-equality@v2"),
        },
        "validation_status": "content_bound_candidate",
        "admission_status": "content_bound_candidate_not_released",
        "writer_authority": False,
    },
)
_COMPONENT_SCOPES = (
    ("additional_artifact_relation_validator",
     "based_ring_equivalence_context_for_f_or_fr"),
    ("artifact_locator", "based_ring_canonical_evidence_package"),
    ("artifact_parser", "based_ring_canonical_evidence_package"),
    ("evidence_replayer", "based_ring_canonicalization_e3"),
    ("proposition_validator", "based_ring_canonical_identity"),
    ("proposition_validator", "n_based_ring_validity_v2"),
    ("subject_and_parent_validator",
     "based_ring_subject_from_validity_and_canonical"),
    ("subject_and_parent_validator",
     "braided_fusion_category_scalar_with_based_ring_context"),
    ("subject_and_parent_validator",
     "fusion_category_scalar_with_based_ring_context"),
)
_RELEASE_BLOCKERS = (
    "common_successor_record_state_and_dependency_fold",
    "complete_a1_n_f_r_successor_claim_vertical",
    "component_bound_rank31_final_replay",
    "complete_115_ring_and_affected_f_r_differential",
    "guarded_writer_common_assembly_integration",
    "human_immutable_rule_release_review",
    "item_accounted_legacy_migration",
    "legacy_byte_exact_runtime_differential",
    "released_successor_assurance_and_record_admission",
    "successor_record_state_and_common_assembly",
    "successor_record_validity_and_lifecycle_events",
    "source_firewall_and_genesis_regression",
)


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def _schema_validator():
    """Compile the static schema once; bound source bytes are still reread."""
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _repo_path(relative):
    path = os.path.realpath(os.path.join(REPO, relative))
    root = os.path.realpath(REPO)
    if os.path.commonpath((root, path)) != root:
        raise ValueError("runtime-contract dependency escapes the repository")
    return path


def _blob(relative):
    return {
        "path": relative,
        "sha256": _sha256(open(_repo_path(relative), "rb").read()),
    }


def _semantic_digest(document):
    return _sha256(CI.canonical_bytes(document))


def _binding(document, digest):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": digest,
    }


def _atlas_digest(document):
    ATLAS.validate_registry(document)
    return _semantic_digest(document)


@lru_cache(maxsize=1)
def _validated_sources():
    identities, _identity_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    atlas, _atlas_raw = ATLAS.load_registry()
    subjects, _subject_raw = SUBJECTS.load_registry(
        expected_semantic_sha256=
            SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    components, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    legacy, _legacy_raw = LEGACY_CLAIMS.load_registry(
        expected_semantic_sha256=
            LEGACY_CLAIMS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    # ``load_registry`` above has already completed each static validator.
    # Retain the Atlas digest with that validated snapshot instead of running
    # the same static Atlas validator again for every runtime identity use.
    atlas_digest = _semantic_digest(atlas)
    return (
        *tuple(_copy_exact(value) for value in (
            identities, atlas, subjects, components, legacy)),
        atlas_digest,
    )


def _read_bound(module, expected_digest, validated, label):
    raw = open(module.DEFAULT_REGISTRY, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(label + " source is not UTF-8") from exc
    if _semantic_digest(document) != expected_digest:
        raise ValueError(label + " source differs from its immutable binding")
    if document != validated:
        raise ValueError(label + " source changed after static validation")
    return document


def _source_documents():
    (
        identities, atlas, subjects, components, legacy,
        atlas_digest,
    ) = _validated_sources()
    return {
        "identities": _read_bound(
            IDENTITIES, IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
            identities, "identity-domain"),
        "atlas": _read_bound(
            ATLAS, atlas_digest, atlas, "Atlas profile"),
        "subjects": _read_bound(
            SUBJECTS, SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
            subjects, "subject/artifact"),
        "components": _read_bound(
            COMPONENTS, COMPONENTS.REGISTRY_SEMANTIC_SHA256,
            components, "validator-component"),
        "legacy": _read_bound(
            LEGACY_CLAIMS,
            LEGACY_CLAIMS.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
            legacy, "legacy claim-contract"),
        "atlas_digest": atlas_digest,
    }


def _component_identity(registry, role, scope):
    # ``registry`` already completed the exact component validator above.
    # Minting from its unique scoped row avoids repeating the same dependency
    # closure scan nine times while preserving the public binding semantics.
    scope_row, implementation = COMPONENTS._scoped_row(
        registry, role, scope)
    return CI.mint_identity(
        COMPONENTS.COMPONENT_DOMAIN, COMPONENTS.COMPONENT_NAMESPACE, {
            "schema": COMPONENTS.COMPONENT_BODY_SCHEMA,
            "effective_registry": {
                "schema": registry["schema"],
                "registry_version": registry["registry_version"],
                "semantic_sha256": COMPONENTS.REGISTRY_SEMANTIC_SHA256,
            },
            "source_registry": _copy_exact(
                implementation["source_registry"]),
            "role": role,
            "scope": scope,
            "implementation_id": scope_row["implementation_id"],
            "component": _copy_exact(implementation["component"]),
            "released_authority": False,
            "product_authority": False,
        })


def expected_document():
    sources = _source_documents()
    component_rows = [
        {
            "role": role,
            "scope": scope,
            "component": _component_identity(
                sources["components"], role, scope),
        }
        for role, scope in _COMPONENT_SCOPES
    ]
    return {
        "schema": SCHEMA,
        "contract_version": CONTRACT_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "product_authority": False,
        "identity_domain_registry": _binding(
            sources["identities"],
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256),
        "atlas_profile_registry": _binding(
            sources["atlas"], sources["atlas_digest"]),
        "subject_artifact_contract": _binding(
            sources["subjects"],
            SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256),
        "validator_component_registry": _binding(
            sources["components"], COMPONENTS.REGISTRY_SEMANTIC_SHA256),
        "legacy_claim_contract": {
            "binding": _binding(
                sources["legacy"],
                LEGACY_CLAIMS.PROPOSAL_REGISTRY_SEMANTIC_SHA256),
            "role": "byte_exact_differential_target_only",
            "accepted_by_successor": False,
            "automatic_upgrade": False,
        },
        "support_record_schema": _blob(_SUPPORT_SCHEMA_RELATIVE),
        "support_record_validator": _blob(_SUPPORT_VALIDATOR_RELATIVE),
        "support_record_v2_schema": _blob(_SUPPORT_V2_SCHEMA_RELATIVE),
        "support_record_v2_validator": _blob(
            _SUPPORT_V2_VALIDATOR_RELATIVE),
        "successor_admission_schema": _blob(_ADMISSION_SCHEMA_RELATIVE),
        "successor_admission_validator": _blob(
            _ADMISSION_VALIDATOR_RELATIVE),
        "successor_admission_v2_schema": _blob(
            _ADMISSION_V2_SCHEMA_RELATIVE),
        "successor_admission_v2_validator": _blob(
            _ADMISSION_V2_VALIDATOR_RELATIVE),
        "successor_claim_schema": _blob(_CLAIM_SCHEMA_RELATIVE),
        "successor_claim_validator": _blob(_CLAIM_VALIDATOR_RELATIVE),
        "successor_admission_v3_schema": _blob(
            _ADMISSION_V3_SCHEMA_RELATIVE),
        "successor_admission_v3_validator": _blob(
            _ADMISSION_V3_VALIDATOR_RELATIVE),
        "record_engine": _blob(_RECORD_ENGINE_RELATIVE),
        "record_state_engine": _blob(_RECORD_STATE_ENGINE_RELATIVE),
        "record_assembly_engine": _blob(_RECORD_ASSEMBLY_ENGINE_RELATIVE),
        "physical_dag_schema": _blob(_PHYSICAL_DAG_SCHEMA_RELATIVE),
        "physical_dag_codec": _blob(_PHYSICAL_DAG_CODEC_RELATIVE),
        "successor_state_schema": _blob(_STATE_SCHEMA_RELATIVE),
        "successor_state_validator": _blob(_STATE_VALIDATOR_RELATIVE),
        "successor_assembly_schema": _blob(_ASSEMBLY_SCHEMA_RELATIVE),
        "successor_assembly_validator": _blob(
            _ASSEMBLY_VALIDATOR_RELATIVE),
        "validation_session": _blob(_VALIDATION_SESSION_RELATIVE),
        "supported_record_families": _copy_exact(list(_RECORD_FAMILIES)),
        "required_component_scopes": component_rows,
        "engine_policy": {
            "static_contract_validation_once_per_process": True,
            "static_source_bytes_reread_and_rehashed_once_per_outer_operation":
                True,
            "scientific_instances_evaluated_once_per_exact_transaction_binding":
                True,
            "fresh_independent_replay_requires_new_transaction": True,
            "runtime_validation_reuse_requires_full_envelope_equality": True,
            "validation_session_serializable": False,
            "local_shape_checked_before_dependency_replay": True,
            "state_and_assembly_invoke_category_algebra": False,
            "resource_thresholds_select_scientific_scope": False,
            "time_for_space_substitution": False,
            "single_guarded_writer_required": True,
            "support_records_have_writer_authority": False,
            "claim_records_have_writer_authority": False,
            "assurance_and_admission_have_writer_authority": False,
            "state_and_assembly_have_writer_authority": False,
            "physical_dag_codec_has_scientific_authority": False,
            "physical_dag_streaming_changes_logical_bytes": False,
            "baseline_state_event_semantics_complete": False,
            "direct_support_duplicates_transitive_e3": False,
            "typed_dependency_roles_preserved": True,
            "claim_keys_bind_runtime_implementation": False,
        },
        "adapter_policy": {
            "shared_engine_status": (
                "version_neutral_dependency_admission_engine_extracted"),
            "legacy_adapter_status": (
                "byte_exact_dependency_graph_differential_passed_"
                "state_unchanged"),
            "successor_adapter_status": (
                "v1_v2_support_v3_claim_baseline_state_assembly_and_"
                "transaction_local_reuse_candidate_events_deferred"),
            "legacy_bytes_must_match": True,
            "cross_version_record_reinterpretation": False,
            "ambient_registry_mutation": False,
            "automatic_successor_fallback": False,
        },
        "release_blockers": list(_RELEASE_BLOCKERS),
    }


def validate_registry(document, *, require_released=False):
    _schema_validator().validate(document)
    if require_released:
        raise ValueError("runtime contract has no released authority")
    if document != expected_document():
        raise ValueError("runtime contract differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("runtime contract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _semantic_digest(document)
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("runtime contract differs from its bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return _semantic_digest(document)


@lru_cache(maxsize=1)
def _runtime_profile_entry():
    identities = _source_documents()["identities"]
    return IDENTITIES.resolve_profiles(
        identities, (_RUNTIME_PROFILE,),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)[
                _RUNTIME_PROFILE["identity_profile"]]


def _mint_runtime_identity(document):
    entry = _runtime_profile_entry()
    return CI.mint_identity(entry["domain"], entry["namespace"], {
        "schema": RUNTIME_BODY_SCHEMA,
        "runtime_contract_registry": {
            "schema": document["schema"],
            "contract_version": document["contract_version"],
            "semantic_sha256": _semantic_digest(document),
        },
        "contract": _copy_exact(document),
        "released_authority": False,
        "product_authority": False,
    })


def runtime_contract_identity(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return _mint_runtime_identity(document)


def validate_runtime_contract_identity(identity):
    entry = _runtime_profile_entry()
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    payload = identity["payload"]
    if not isinstance(payload, dict) or set(payload) != {
            "schema", "runtime_contract_registry", "contract",
            "released_authority", "product_authority"}:
        raise ValueError("invalid runtime-contract identity body")
    document = payload["contract"]
    validate_registry(document)
    expected = _mint_runtime_identity(document)
    if (
            payload["schema"] != RUNTIME_BODY_SCHEMA or
            payload["runtime_contract_registry"] != {
                "schema": SCHEMA,
                "contract_version": CONTRACT_VERSION,
                "semantic_sha256": _semantic_digest(document),
            } or
            payload["released_authority"] is not False or
            payload["product_authority"] is not False or
            identity["id"] != expected["id"] or
            not CI.compare_identity_for_write(identity, expected)):
        raise ValueError("runtime-contract identity does not replay exactly")
    return document
