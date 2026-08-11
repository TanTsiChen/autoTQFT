"""Source-bound RuntimeContract for the layered category-v2 candidate lane.

This additive runtime binds the exact independent-C7 predecessor, category-v2
identity registry, 81-profile closure compiler, effective component binding,
and fixed scalar/A1, SP2-pair, and matrix persisted-replay adapter bytes.  It
does not release a rule or identity, attest matrix implementation
independence, establish a general matrix quotient identity, complete route
roles, activate a current view, or authorize a writer/product database.
"""

import copy
import hashlib
import os
from functools import lru_cache

import atlas_runtime_contract_v9 as BASE
import atlas_validator_component_effective_v23 as COMPONENTS
import atlas_validator_component_registry_v23 as CATEGORY_V2_COMPONENT
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v3 as EXECUTION_RUNTIME
import identity_domain_registry_artifact_v16 as IDENTITIES
import solver_verifier_category_v2_candidate as CATEGORY_V2
import solver_verifier_category_v2_profile_registry as PROFILES
import solver_verifier_contract as CONTRACT


SCHEMA = "atlas-category-v2-runtime@v1-candidate"
CONTRACT_VERSION = "autotqft-atlas-runtime@category-v2-candidate-1"
AUTHORITY = (
    "source_bound_category_v2_candidate_no_release_no_current_no_writer")
REGISTRY_SEMANTIC_SHA256 = (
    "d096ce5e00c8c725b477ff641dbd99187a69aa833a6073b710c3a34e9865a6c1")

_RUNTIME_PREFIX = "atlas-category-v2-runtime-sha256-"
_RUNTIME_TAG = "autotqft-atlas-category-v2-runtime@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_runtime_contract_v10_candidate.json")

_SELECTION_FILES = (
    "prototype/atlas_runtime_contract_v9_candidate.json",
    "prototype/atlas_validator_component_registry_v23.py",
    "prototype/atlas_validator_component_registry_v23_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_registry_v23_candidate.schema.json",
    "prototype/atlas_validator_component_effective_v23.py",
    "prototype/atlas_validator_component_effective_v23_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_effective_v23_candidate.schema.json",
    "prototype/identity_domain_registry_artifact_v16.py",
    "prototype/identity_domain_registry_artifact_v16_candidate.json",
    "prototype/schemas/"
    "identity_domain_registry_artifact_v16_candidate.schema.json",
    "prototype/solver_verifier_category_v2_profile_registry.py",
    "prototype/solver_verifier_category_v2_candidate.py",
    "prototype/solver_verifier_category_v2_scalar_a1_adapter.py",
    "prototype/solver_verifier_category_v2_sp2_pair_adapter.py",
    "prototype/solver_verifier_category_v2_matrix_pair_adapter.py",
    "prototype/schemas/scientific_category_v2_candidate.schema.json",
)

_OPEN_REQUIREMENTS = (
    "candidate_evidence_manifest_route_completeness",
    "fresh_category_v2_release_assurance",
    "released_category_v2_identity_profiles",
    "released_matrix_pair_independent_assurance",
    "general_matrix_category_quotient_identity",
    "normalized_state_and_assembly_runtime_unification",
    "current_canon_event_view_assembly_and_guarded_writer_integration",
)

_FALSE_AUTHORITY_FIELDS = tuple(sorted(set(
    CATEGORY_V2._FALSE_AUTHORITY_FIELDS + (
        "scientific_authority",
        "admission_authority",
    ))))


class CategoryV2RuntimeRejected(ValueError):
    """The fixed category-v2 RuntimeContract failed closed."""


class ValidatedCategoryV2Runtime:
    """Nonserializable capability issued only by the fixed runtime loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _RUNTIME_FACTORY_TOKEN:
            raise CategoryV2RuntimeRejected(
                "category-v2 runtime lacks its fixed loader")
        validate_registry(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("category-v2 runtime capability is immutable")

    def __reduce__(self):
        raise TypeError("category-v2 runtime capability is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("category-v2 runtime capability is process-local")

    def __copy__(self):
        raise TypeError("category-v2 runtime capability cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("category-v2 runtime capability cannot be copied")


_RUNTIME_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return _RUNTIME_PREFIX + _sha256(CI.canonical_bytes([
        _RUNTIME_TAG, body]))


def _repo_path(relative):
    path = os.path.realpath(os.path.join(REPO, *relative.split("/")))
    if os.path.commonpath((os.path.realpath(REPO), path)) != os.path.realpath(
            REPO):
        raise CategoryV2RuntimeRejected(
            "category-v2 runtime source escapes the repository")
    if not os.path.isfile(path) or os.path.islink(path):
        raise CategoryV2RuntimeRejected(
            "category-v2 runtime source is absent or symbolic")
    return path


def _source_reference(relative, raw):
    return BASE._source_reference(relative, raw)


@lru_cache(maxsize=1)
def _validated_sources():
    base_document, base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    base_assignments = BASE.artifact_assignments(base_document)
    effective, effective_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    overlay, _overlay_raw = CATEGORY_V2_COMPONENT.load_registry(
        expected_semantic_sha256=
            CATEGORY_V2_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    identities, identities_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)

    compiler = COMPONENTS.resolve_component(
        CATEGORY_V2_COMPONENT.ROLE, scope=CATEGORY_V2_COMPONENT.SCOPE,
        registry=effective)
    if compiler is not PROFILES.compile_category_v2_profile_registry_candidate:
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract resolved another compiler")
    profile_registry = compiler()
    if profile_registry.document["registry_id"] != (
            PROFILES.COMBINED_PROFILE_REGISTRY_ID):
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract profile registry changed")

    binding = COMPONENTS.component_binding(
        CATEGORY_V2_COMPONENT.ROLE, scope=CATEGORY_V2_COMPONENT.SCOPE,
        registry=effective)
    COMPONENTS.validate_component_binding(
        binding, CATEGORY_V2_COMPONENT.ROLE,
        scope=CATEGORY_V2_COMPONENT.SCOPE, registry=effective)
    _scope, implementation = COMPONENTS._scoped_row(
        effective, CATEGORY_V2_COMPONENT.ROLE, CATEGORY_V2_COMPONENT.SCOPE)
    if (
            binding["payload"]["source_registry"] !=
                implementation["source_registry"] or
            binding["payload"]["component"] !=
                implementation["component"] or
            implementation["source_registry"] != {
                "schema": overlay["schema"],
                "registry_version": overlay["registry_version"],
                "semantic_sha256":
                    CATEGORY_V2_COMPONENT.REGISTRY_SEMANTIC_SHA256,
            }):
        raise CategoryV2RuntimeRejected(
            "category-v2 effective and component bindings differ")

    base_source_names = set(BASE._validated_sources()[6])
    component_paths = set(implementation["component"]["dependency_paths"])
    source_names = tuple(sorted(
        base_source_names | component_paths | set(_SELECTION_FILES)))
    raw_by_name = {
        relative: open(_repo_path(relative), "rb").read()
        for relative in source_names}
    if raw_by_name[
            "prototype/atlas_validator_component_effective_v23_"
            "candidate.json"] != effective_raw:
        raise CategoryV2RuntimeRejected(
            "effective v23 bytes changed during runtime load")
    if raw_by_name[
            "prototype/atlas_runtime_contract_v9_candidate.json"] != base_raw:
        raise CategoryV2RuntimeRejected(
            "base Runtime-v9 bytes changed during runtime load")
    if raw_by_name[
            "prototype/identity_domain_registry_artifact_v16_"
            "candidate.json"] != identities_raw:
        raise CategoryV2RuntimeRejected(
            "category-v2 identity-registry bytes changed during runtime load")
    return (
        _copy_exact(base_document), base_raw, tuple(base_assignments),
        _copy_exact(effective), effective_raw, _copy_exact(binding),
        _copy_exact(identities), identities_raw,
        profile_registry, source_names, raw_by_name,
    )


def expected_document():
    data = _validated_sources()
    base_document = data[0]
    effective = data[3]
    binding = data[5]
    identities = data[6]
    profile_registry = data[8]
    source_names = data[9]
    raw_by_name = data[10]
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
        "contract_version": CONTRACT_VERSION,
        "base_independent_c7_runtime": BASE.runtime_reference(base_document),
        "effective_component_registry": references[
            "prototype/atlas_validator_component_effective_v23_"
            "candidate.json"],
        "category_v2_identity_registry": references[
            "prototype/identity_domain_registry_artifact_v16_"
            "candidate.json"],
        "identity_registry_semantic_sha256": (
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256),
        "profile_registry": profile_registry.reference,
        "profile_component_binding": binding,
        "components": components,
        "execution_runtime_schema": EXECUTION_RUNTIME.SCHEMA,
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "scalar_a1_membership_adapter_selected": True,
        "sp2_pair_adapter_selected": True,
        "matrix_fresh_persisted_replay_adapter_selected": True,
        "matrix_result_producer_trusted": False,
        "matrix_replay_implementation_independent": False,
        "stable_general_matrix_category_identity": False,
        "category_v2_release_assurance_established": False,
        "route_role_inventory_complete": False,
        "normalized_state_assembly_runtime_unified": False,
        "open_requirements": list(_OPEN_REQUIREMENTS),
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "runtime_id": _content_id(body),
        "body": body,
    }


def _validate_shape(document):
    required_top = {
        "schema", "canonicalizer", "digest_algorithm", "runtime_id", "body"}
    if not isinstance(document, dict) or set(document) != required_top:
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract has the wrong envelope")
    body = document["body"]
    required_body = {
        "activation", "authority", "contract_version",
        "base_independent_c7_runtime", "effective_component_registry",
        "category_v2_identity_registry", "identity_registry_semantic_sha256",
        "profile_registry", "profile_component_binding", "components",
        "execution_runtime_schema", "exact_source_bytes_required",
        "caller_selected_callbacks", "scalar_a1_membership_adapter_selected",
        "sp2_pair_adapter_selected",
        "matrix_fresh_persisted_replay_adapter_selected",
        "matrix_result_producer_trusted",
        "matrix_replay_implementation_independent",
        "stable_general_matrix_category_identity",
        "category_v2_release_assurance_established",
        "route_role_inventory_complete",
        "normalized_state_assembly_runtime_unified", "open_requirements",
        *_FALSE_AUTHORITY_FIELDS,
    }
    if not isinstance(body, dict) or set(body) != required_body:
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract has the wrong body")
    for field in (
            "base_independent_c7_runtime", "effective_component_registry",
            "category_v2_identity_registry", "profile_registry"):
        try:
            CONTRACT._validate_artifact_reference(body[field])
        except (KeyError, TypeError, ValueError) as exc:
            raise CategoryV2RuntimeRejected(
                "category-v2 RuntimeContract has an invalid reference") from exc
    if not isinstance(body["components"], list) or not body["components"]:
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract has no source closure")
    names = []
    for row in body["components"]:
        if (
                not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} or
                not isinstance(row["logical_name"], str) or
                not row["logical_name"]):
            raise CategoryV2RuntimeRejected(
                "category-v2 RuntimeContract has an invalid source row")
        CONTRACT._validate_artifact_reference(row["artifact"])
        names.append(row["logical_name"])
    if names != sorted(names) or len(names) != len(set(names)):
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract source names are not unique/ordered")
    if (
            document["schema"] != SCHEMA or
            document["canonicalizer"] != CONTRACT.CANONICALIZER or
            document["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            document["runtime_id"] != _content_id(body)):
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract identity changed")
    return document


def validate_registry(document, *, require_released=False):
    if require_released:
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract has no release authority")
    _validate_shape(document)
    if document != expected_document():
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract is not canonical exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract bytes are not canonical")
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise CategoryV2RuntimeRejected(
            "category-v2 RuntimeContract differs from binding")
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


def open_category_v2_runtime():
    document, _raw = load_registry(
        expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    return ValidatedCategoryV2Runtime(
        document, _factory_token=_RUNTIME_FACTORY_TOKEN)


def _put(assignments, reference, raw):
    prior = assignments.get(reference["artifact_id"])
    if prior is not None:
        if prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "category-v2 Runtime source address collided")
        return
    assignments[reference["artifact_id"]] = (_copy_exact(reference), raw)


def artifact_assignments(document=None):
    """Return Runtime-v10 and every fixed source byte it names."""
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    if document != expected_document():
        raise CategoryV2RuntimeRejected(
            "category-v2 Runtime assignment source changed")
    data = _validated_sources()
    assignments = {}
    for reference, raw in data[2]:
        _put(assignments, reference, raw)
    for relative in data[9]:
        raw = data[10][relative]
        _put(assignments, _source_reference(relative, raw), raw)
    profile_registry = data[8]
    _put(assignments, profile_registry.reference, profile_registry.raw)
    runtime_raw = CI.canonical_bytes(document)
    _put(assignments, runtime_reference(document), runtime_raw)
    return tuple(assignments[key] for key in sorted(assignments))
