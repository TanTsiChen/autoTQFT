"""Flat-current, exact-source-bound Atlas Runtime contract candidate.

The Runtime binds one immutable identity/subject/component snapshot, the
selected source-bound callbacks, and every record/admission source file used
by the existing v1/v2/v3 successor path.  Opening it imports no numbered
identity, subject, component, or Runtime predecessor.  The frozen legacy claim
contract is bound only by exact bytes and is never imported or executed.

This module grants no scientific verdict, admission, release, migration,
compatibility, writer, or product authority.
"""

import functools
import hashlib
import os
import types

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
RUNTIME_BODY_SCHEMA = "scientific-runtime-contract-body@v1"
REGISTRY_SHA256 = (
    "af561c4e461d031d08123d8a82936635e6ba574bfb4d68b1ea2406749bb93070")
SEMANTIC_PROJECTION_SHA256 = (
    "4aa0ec6ece55fd61eb8ad5435a71628dc1ae831c6e84024b2e25c5e75ae0c0bb")

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DEFAULT_REGISTRY = os.path.join(
    HERE, "atlas_runtime_contract_current_candidate.json")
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

_RUNTIME_PROFILE = {
    "object_kind": "scientific_runtime_contract",
    "identity_profile": "scientific-runtime-contract-body@v1",
    "equivalence_ruleset": (
        "exact-content-bound-runtime-contract-body-equality@v1"),
}
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "migration_authority",
    "compatibility_authority",
)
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
_FIELDS = {
    "schema", "contract_version", "activation", "authority",
    "contract_semantics", "historical_source_chain_required_at_runtime",
    "callbacks_activated", *_FALSE_AUTHORITY_FIELDS,
    "identity_domain_registry", "atlas_profile_registry",
    "subject_artifact_contract", "validator_component_registry",
    "legacy_claim_contract", *_BLOB_FIELDS,
    "supported_record_families", "required_component_scopes",
    "engine_policy", "adapter_policy", "release_blockers",
}


class CurrentRuntimeContractRejected(ValueError):
    """The exact current Runtime envelope failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _read_exact_frozen(path, raw_sha256, semantic_sha256, label):
    if os.path.islink(path) or not os.path.isfile(path):
        raise CurrentRuntimeContractRejected(
            label + " is not one frozen regular file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CurrentRuntimeContractRejected(
            label + " is not exact UTF-8 JSON") from exc
    if (
            _sha256(raw) != raw_sha256 or
            _sha256(CI.canonical_bytes(document)) != semantic_sha256):
        raise CurrentRuntimeContractRejected(
            label + " differs from its frozen exact bytes")
    return document, raw


def _repo_blob(relative):
    if not isinstance(relative, str) or not relative:
        raise CurrentRuntimeContractRejected(
            "current Runtime source path is invalid")
    root = os.path.realpath(REPO)
    path = os.path.realpath(os.path.join(root, relative))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise CurrentRuntimeContractRejected(
            "current Runtime source binding is not one repository file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CurrentRuntimeContractRejected(
            "current Runtime source bytes are unavailable") from exc
    return {"path": relative, "sha256": _sha256(raw)}


def _artifact_reference(prefix, document, raw):
    return CONTRACT.artifact_reference(
        prefix + _sha256(raw), document["schema"], raw,
        media_type="application/json")


@functools.lru_cache(maxsize=1)
def _source_snapshot():
    identities = IDENTITIES.open_default_current_identity_registry()
    subjects = SUBJECTS.open_default_current_subject_artifact_registry()
    components = COMPONENTS.open_default_current_validator_component_registry()
    callbacks = CALLBACKS.open_current_validator_callbacks(components)
    atlas, atlas_raw = _read_exact_frozen(
        ATLAS_PATH, ATLAS_RAW_SHA256, ATLAS_SEMANTIC_SHA256,
        "Atlas profile registry")
    ATLAS.validate_registry(atlas)
    legacy, legacy_raw = _read_exact_frozen(
        LEGACY_CLAIM_PATH, LEGACY_CLAIM_RAW_SHA256,
        LEGACY_CLAIM_SEMANTIC_SHA256, "legacy claim contract")
    if (
            subjects.identity_domain_registry != identities.artifact_reference or
            components.document["identity_domain_registry"] !=
                identities.artifact_reference or
            components.document["subject_artifact_registry"] !=
                subjects.artifact_reference):
        raise CurrentRuntimeContractRejected(
            "flat-current registries do not form one exact snapshot")
    return (
        identities, subjects, components, callbacks,
        atlas, atlas_raw, legacy, legacy_raw,
    )


def _semantic_projection(document):
    return {
        "supported_record_families": _copy_exact(
            document["supported_record_families"]),
        "engine_policy": _copy_exact(document["engine_policy"]),
        "adapter_policy": _copy_exact(document["adapter_policy"]),
        "release_blockers": _copy_exact(document["release_blockers"]),
        "source_paths": {
            field: document[field]["path"] for field in _BLOB_FIELDS},
        "component_scopes": [
            [row["role"], row["scope"]]
            for row in document["required_component_scopes"]
        ],
    }


def _validate_projection(document):
    (
        identities, subjects, components, callbacks,
        atlas, atlas_raw, legacy, legacy_raw,
    ) = _source_snapshot()
    if (
            not isinstance(document, dict) or set(document) != _FIELDS or
            document["schema"] != SCHEMA or
            document["contract_version"] != CONTRACT_VERSION or
            document["activation"] != "release-candidate" or
            document["authority"] != AUTHORITY or
            document["contract_semantics"] != CONTRACT_SEMANTICS or
            document["historical_source_chain_required_at_runtime"] is not
                False or
            document["callbacks_activated"] is not True or
            any(document[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS) or
            _sha256(CI.canonical_bytes(_semantic_projection(document))) !=
                SEMANTIC_PROJECTION_SHA256):
        raise CurrentRuntimeContractRejected(
            "current Runtime differs from its reviewed semantic projection")

    if (
            document["identity_domain_registry"] !=
                identities.artifact_reference or
            document["subject_artifact_contract"] !=
                subjects.artifact_reference or
            document["validator_component_registry"] !=
                components.artifact_reference or
            document["atlas_profile_registry"] != _artifact_reference(
                "atlas-profile-registry-proposal-sha256-", atlas,
                atlas_raw)):
        raise CurrentRuntimeContractRejected(
            "current Runtime names another semantic-interface snapshot")

    expected_legacy = {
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
    }
    if document["legacy_claim_contract"] != expected_legacy:
        raise CurrentRuntimeContractRejected(
            "legacy claim bytes acquired current Runtime semantics")

    for field in _BLOB_FIELDS:
        blob = document[field]
        if (
                not isinstance(blob, dict) or
                set(blob) != {"path", "sha256"} or
                blob != _repo_blob(blob["path"])):
            raise CurrentRuntimeContractRejected(
                "current Runtime source binding changed: " + field)

    rows = document["required_component_scopes"]
    if not isinstance(rows, list) or len(rows) != 9:
        raise CurrentRuntimeContractRejected(
            "current Runtime component scope closure changed")
    seen = set()
    for row in rows:
        if (
                not isinstance(row, dict) or
                set(row) != {"role", "scope", "component"}):
            raise CurrentRuntimeContractRejected(
                "current Runtime component row changed")
        key = row["role"], row["scope"]
        if key in seen:
            raise CurrentRuntimeContractRejected(
                "current Runtime repeats one component scope")
        seen.add(key)
        callbacks.validate_callback_binding(
            row["component"], row["role"], scope=row["scope"])
    return callbacks


def loads_current_runtime_contract(raw):
    if not isinstance(raw, bytes):
        raise CurrentRuntimeContractRejected(
            "current Runtime input is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CurrentRuntimeContractRejected(
            "current Runtime bytes are invalid") from exc
    if (
            raw != CI.canonical_bytes(document) + b"\n" or
            _sha256(raw) != REGISTRY_SHA256):
        raise CurrentRuntimeContractRejected(
            "current Runtime differs from its exact reviewed artifact")
    _validate_projection(document)
    return document


def _load_exact(path):
    if (
            not isinstance(path, str) or not path or os.path.islink(path) or
            not os.path.isfile(path)):
        raise CurrentRuntimeContractRejected(
            "current Runtime path is not one real file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CurrentRuntimeContractRejected(
            "current Runtime bytes are unavailable") from exc
    return loads_current_runtime_contract(raw), raw


def validate_registry(document, *, require_released=False):
    if require_released:
        raise CurrentRuntimeContractRejected(
            "current Runtime has no released authority")
    raw = CI.canonical_bytes(document) + b"\n"
    return loads_current_runtime_contract(raw)


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    if require_released:
        raise CurrentRuntimeContractRejected(
            "current Runtime has no released authority")
    document, raw = _load_exact(path)
    if (
            expected_semantic_sha256 is not None and
            expected_semantic_sha256 != _sha256(raw)):
        raise CurrentRuntimeContractRejected(
            "current Runtime differs from its requested exact artifact")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    _document, raw = _load_exact(path)
    return _sha256(raw)


def _runtime_artifact_reference(document):
    raw = CI.canonical_bytes(document) + b"\n"
    return CONTRACT.artifact_reference(
        "atlas-runtime-contract-current-sha256-" + _sha256(raw),
        SCHEMA, raw, media_type="application/json")


def _mint_runtime_identity(document):
    identities = _source_snapshot()[0]
    return identities.mint_identity(_RUNTIME_PROFILE, {
        "schema": RUNTIME_BODY_SCHEMA,
        "runtime_contract_artifact": _runtime_artifact_reference(document),
        "contract": _copy_exact(document),
        "released_authority": False,
        "product_authority": False,
    })


def runtime_contract_identity(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SHA256)
    else:
        document = validate_registry(document)
    return _mint_runtime_identity(document)


def validate_runtime_contract_identity(identity):
    identities = _source_snapshot()[0]
    identities.validate_identity(_RUNTIME_PROFILE, identity)
    payload = identity.get("payload")
    if not isinstance(payload, dict) or set(payload) != {
            "schema", "runtime_contract_artifact", "contract",
            "released_authority", "product_authority"}:
        raise CurrentRuntimeContractRejected(
            "current Runtime identity body changed")
    document = validate_registry(payload["contract"])
    expected = _mint_runtime_identity(document)
    if (
            payload["schema"] != RUNTIME_BODY_SCHEMA or
            payload["runtime_contract_artifact"] !=
                _runtime_artifact_reference(document) or
            payload["released_authority"] is not False or
            payload["product_authority"] is not False or
            identity["id"] != expected["id"] or
            not CI.compare_identity_for_write(identity, expected)):
        raise CurrentRuntimeContractRejected(
            "current Runtime identity does not replay exactly")
    return document


_FACTORY_TOKEN = object()


class ValidatedCurrentRuntimeContract:
    """Immutable process-local Runtime and selected callback capability."""

    __slots__ = ("_raw", "_components", "_callbacks", "_sealed")

    def __init__(self, document, raw, callbacks, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CurrentRuntimeContractRejected(
                "current Runtime capability lacks its loader")
        rows = {}
        for row in document["required_component_scopes"]:
            rows[(row["role"], row["scope"])] = CI.canonical_bytes(
                row["component"])
        object.__setattr__(self, "_raw", bytes(raw))
        object.__setattr__(
            self, "_components", types.MappingProxyType(rows))
        object.__setattr__(self, "_callbacks", callbacks)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("current Runtime capabilities are immutable")

    def __reduce__(self):
        raise TypeError("current Runtime capability is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("current Runtime capability is process-local")

    @property
    def raw(self):
        return self._raw

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def identity(self):
        return _mint_runtime_identity(self.document)

    @property
    def artifact_reference(self):
        return _runtime_artifact_reference(self.document)

    @property
    def scientific_authority(self):
        return False

    @property
    def admission_authority(self):
        return False

    @property
    def release_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    @property
    def product_authority(self):
        return False

    def component_binding(self, role, *, scope):
        try:
            raw = self._components[(role, scope)]
        except KeyError as exc:
            raise CurrentRuntimeContractRejected(
                "component scope is outside this Runtime") from exc
        return CI.loads_exact_json(raw.decode("utf-8"))

    def resolve_component(self, role, *, scope):
        binding = self.component_binding(role, scope=scope)
        self._callbacks.validate_callback_binding(
            binding, role, scope=scope)
        return self._callbacks.resolve_component(role, scope=scope)


def open_current_runtime_contract(path=DEFAULT_REGISTRY):
    document, raw = _load_exact(path)
    # ``_load_exact`` already completed the full source and binding replay.
    # Reuse the immutable callback capability from that exact source snapshot
    # instead of repeating the same nine dependency-closure hashes.
    callbacks = _source_snapshot()[3]
    return ValidatedCurrentRuntimeContract(
        document, raw, callbacks, _factory_token=_FACTORY_TOKEN)


@functools.lru_cache(maxsize=1)
def open_default_current_runtime_contract():
    return open_current_runtime_contract(DEFAULT_REGISTRY)
