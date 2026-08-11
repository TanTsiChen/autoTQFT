"""Exact Runtime for the ADR-0042 assurance-qualification bridge.

This successor binds the immutable Runtime-v11 predecessor bytes, v25
effective component contract, v18 identity registry, 83-profile closure
registry, qualification implementation, and its scalar/A1 adapter.  Its
process-local capability is the only source of roots accepted by that
adapter.  The Runtime remains a candidate and grants no release, current
view, writer, product, census, genesis, or scientific authority.

As in Runtime-v11, this loader is trusted bootstrap code.  The candidate JSON
does not claim that self-hashing this Python module is independent evidence;
immutable activation still requires an external authenticated package.
"""

import copy
import hashlib
import os
from functools import lru_cache

import atlas_runtime_contract_v11 as BASE
import atlas_validator_component_effective_v25 as COMPONENTS
import atlas_validator_component_registry_v25 as QUALIFICATION_COMPONENT
import canonical_identity as CI
import exact_runtime_attestation_v3 as EXECUTION_RUNTIME
import identity_domain_registry_artifact_v18 as IDENTITIES
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_profile_registry as PROFILES
import solver_verifier_category_v2_release_qualification_runtime_record as RUNTIME_RECORD
import solver_verifier_contract as CONTRACT


SCHEMA = QUAL.QUALIFICATION_RUNTIME_SCHEMA
CONTRACT_VERSION = (
    "autotqft-atlas-runtime@category-release-qualification-candidate-1")
AUTHORITY = (
    "source_bound_scalar_a1_assurance_qualification_candidate_no_release_"
    "no_writer")
REGISTRY_SEMANTIC_SHA256 = (
    "7dd219ad9a9a3df0307c3c1dc4cc53492201b67ad162305b9362b2b245758387")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_runtime_contract_v12_candidate.json")

_SELECTION_FILES = (
    "prototype/atlas_runtime_contract_v11_candidate.json",
    "prototype/atlas_validator_component_registry_v25.py",
    "prototype/atlas_validator_component_registry_v25_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_registry_v25_candidate.schema.json",
    "prototype/atlas_validator_component_effective_v25.py",
    "prototype/atlas_validator_component_effective_v25_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_effective_v25_candidate.schema.json",
    "prototype/identity_domain_registry_artifact_v18.py",
    "prototype/identity_domain_registry_artifact_v18_candidate.json",
    "prototype/schemas/"
    "identity_domain_registry_artifact_v18_candidate.schema.json",
    "prototype/solver_verifier_category_v2_release_qualification_candidate.py",
    "prototype/solver_verifier_category_v2_release_qualification_profile_registry.py",
    "prototype/solver_verifier_category_v2_release_qualification_runtime_record.py",
    "prototype/solver_verifier_category_v2_release_qualification_adapter.py",
    "prototype/schemas/"
    "scientific_category_v2_release_qualification_v1_candidate.schema.json",
)

_ACTIVATION_BLOCKERS = QUALIFICATION_COMPONENT._RELEASE_BLOCKERS
_DEFERRED_REQUIREMENTS = QUALIFICATION_COMPONENT._DEFERRED_REQUIREMENTS + (
    "normalized_state_and_assembly_runtime_unification",
)
_OPEN_REQUIREMENTS = _ACTIVATION_BLOCKERS + _DEFERRED_REQUIREMENTS
_FALSE_AUTHORITY_FIELDS = RUNTIME_RECORD.FALSE_AUTHORITY_FIELDS


class CategoryReleaseQualificationRuntimeRejected(ValueError):
    """The fixed assurance-qualification Runtime failed closed."""


class ValidatedCategoryReleaseQualificationRuntime:
    """Nonserializable capability issued only by the fixed Runtime loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _RUNTIME_FACTORY_TOKEN:
            raise CategoryReleaseQualificationRuntimeRejected(
                "qualification Runtime lacks its fixed loader")
        validate_registry(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("qualification Runtime capability is immutable")

    def __reduce__(self):
        raise TypeError("qualification Runtime capability is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("qualification Runtime capability is process-local")

    def __copy__(self):
        raise TypeError("qualification Runtime capability cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("qualification Runtime capability cannot be copied")


_RUNTIME_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return RUNTIME_RECORD.content_id(body)


def _repo_path(relative):
    path = os.path.realpath(os.path.join(REPO, *relative.split("/")))
    if os.path.commonpath((os.path.realpath(REPO), path)) != os.path.realpath(
            REPO):
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime source escapes the repository")
    if not os.path.isfile(path) or os.path.islink(path):
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime source is absent or symbolic")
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
    overlay, _overlay_raw = QUALIFICATION_COMPONENT.load_registry(
        expected_semantic_sha256=
            QUALIFICATION_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    identities, identities_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)

    compiler = COMPONENTS.resolve_component(
        QUALIFICATION_COMPONENT.ROLE, scope=QUALIFICATION_COMPONENT.SCOPE,
        registry=effective)
    if compiler is not (
            PROFILES.compile_category_v2_release_qualification_profile_registry_candidate):
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime resolved another profile compiler")
    profile_registry = compiler()
    if (
            profile_registry.document["registry_id"] !=
                PROFILES.COMBINED_PROFILE_REGISTRY_ID or
            len(profile_registry.document["body"]["profiles"]) != 83):
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime profile registry changed")

    binding = COMPONENTS.component_binding(
        QUALIFICATION_COMPONENT.ROLE, scope=QUALIFICATION_COMPONENT.SCOPE,
        registry=effective)
    COMPONENTS.validate_component_binding(
        binding, QUALIFICATION_COMPONENT.ROLE,
        scope=QUALIFICATION_COMPONENT.SCOPE, registry=effective)
    _scope, implementation = COMPONENTS._scoped_row(
        effective, QUALIFICATION_COMPONENT.ROLE,
        QUALIFICATION_COMPONENT.SCOPE)
    if (
            binding["payload"]["source_registry"] !=
                implementation["source_registry"] or
            binding["payload"]["component"] !=
                implementation["component"] or
            implementation["source_registry"] != {
                "schema": overlay["schema"],
                "registry_version": overlay["registry_version"],
                "semantic_sha256":
                    QUALIFICATION_COMPONENT.REGISTRY_SEMANTIC_SHA256,
            }):
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification effective and component bindings differ")

    base_source_names = {
        row["logical_name"]
        for row in base_document["body"]["components"]}
    component_paths = set(implementation["component"]["dependency_paths"])
    file_source_names = tuple(sorted(
        base_source_names | component_paths | set(_SELECTION_FILES)))
    raw_by_name = {
        relative: open(_repo_path(relative), "rb").read()
        for relative in file_source_names}
    profile_source_name = (
        RUNTIME_RECORD.PROFILE_REGISTRY_SOURCE_LOGICAL_NAME)
    if profile_source_name in raw_by_name:
        raise CategoryReleaseQualificationRuntimeRejected(
            "profile-registry source alias collides with a repository file")
    raw_by_name[profile_source_name] = profile_registry.raw
    source_names = tuple(sorted((*file_source_names, profile_source_name)))
    if raw_by_name[
            "prototype/atlas_validator_component_effective_v25_"
            "candidate.json"] != effective_raw:
        raise CategoryReleaseQualificationRuntimeRejected(
            "effective v25 bytes changed during Runtime load")
    if raw_by_name[
            "prototype/atlas_runtime_contract_v11_candidate.json"] != base_raw:
        raise CategoryReleaseQualificationRuntimeRejected(
            "base Runtime-v11 bytes changed during Runtime load")
    if raw_by_name[
            "prototype/identity_domain_registry_artifact_v18_"
            "candidate.json"] != identities_raw:
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification identity-registry bytes changed during load")
    return (
        _copy_exact(base_document), base_raw, tuple(base_assignments),
        _copy_exact(effective), effective_raw, _copy_exact(binding),
        _copy_exact(identities), identities_raw,
        profile_registry, source_names, raw_by_name, _copy_exact(overlay),
    )


def expected_document():
    data = _validated_sources()
    effective = data[3]
    binding = data[5]
    source_names = data[9]
    raw_by_name = data[10]
    profile_registry = data[8]
    components = [{
        "logical_name": relative,
        "artifact": _source_reference(relative, raw_by_name[relative]),
    } for relative in source_names]
    references = {
        row["logical_name"]: row["artifact"] for row in components}
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "contract_version": CONTRACT_VERSION,
        "base_category_release_runtime": references[
            "prototype/atlas_runtime_contract_v11_candidate.json"],
        "effective_component_registry": references[
            "prototype/atlas_validator_component_effective_v25_"
            "candidate.json"],
        "qualification_identity_registry": references[
            "prototype/identity_domain_registry_artifact_v18_"
            "candidate.json"],
        "identity_registry_semantic_sha256": (
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256),
        "profile_registry": profile_registry.reference,
        "profile_component_binding": binding,
        "components": components,
        "execution_runtime_schema": EXECUTION_RUNTIME.SCHEMA,
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "scalar_a1_release_adapter_selected": True,
        "assurance_qualification_candidate_bridge_selected": True,
        "pair_exact_membership_assurance_coverage_selected": True,
        "partition_exact_membership_and_pair_coverage_selected": True,
        "transitive_runtime_source_closure_selected": True,
        "released_roots_established": False,
        "fresh_release_assurance_established": False,
        "assurance_qualification_candidate_bridge_established": True,
        "released_assurance_qualified_pair_partition_established": False,
        "identical_presentation_multiple_origin_qualified": False,
        "current_scope_closure_established": False,
        "general_matrix_category_identity_established": False,
        "normalized_state_assembly_runtime_unified": False,
        "activation_blockers": list(_ACTIVATION_BLOCKERS),
        "deferred_requirements": list(_DEFERRED_REQUIREMENTS),
        "open_requirements": list(_OPEN_REQUIREMENTS),
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    if effective["activation_blockers"] != list(_ACTIVATION_BLOCKERS):
        raise CategoryReleaseQualificationRuntimeRejected(
            "effective and Runtime activation blockers differ")
    return {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "runtime_id": _content_id(body),
        "body": body,
    }


def _validate_shape(document):
    try:
        RUNTIME_RECORD.validate_runtime(document)
    except (TypeError, ValueError) as exc:
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime record failed closed") from exc
    body = document["body"]
    if (
            body["authority"] != AUTHORITY or
            body["contract_version"] != CONTRACT_VERSION or
            body["identity_registry_semantic_sha256"] !=
                IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256 or
            body["execution_runtime_schema"] != EXECUTION_RUNTIME.SCHEMA or
            body["activation_blockers"] != list(_ACTIVATION_BLOCKERS) or
            body["deferred_requirements"] != list(_DEFERRED_REQUIREMENTS) or
            body["open_requirements"] != list(_OPEN_REQUIREMENTS)):
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime fixed semantics changed")
    return document


def validate_registry(document, *, require_released=False):
    if require_released:
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime has no released authority")
    _validate_shape(document)
    if document != expected_document():
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime bytes are not canonical")
    validate_registry(document, require_released=require_released)
    digest = _sha256(canonical)
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime differs from binding")
    return document, raw


def loads_runtime(raw):
    """Load the typed canonical bytes used inside a closure."""
    document = RUNTIME_RECORD.loads_runtime(raw)
    return validate_registry(document)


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
    return CONTRACT.artifact_reference(document["runtime_id"], SCHEMA, raw)


def open_category_release_qualification_runtime():
    document, _raw = load_registry(
        expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    return ValidatedCategoryReleaseQualificationRuntime(
        document, _factory_token=_RUNTIME_FACTORY_TOKEN)


def _put(assignments, reference, raw):
    prior = assignments.get(reference["artifact_id"])
    if prior is not None:
        if prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "qualification Runtime source address collided")
        return
    assignments[reference["artifact_id"]] = (_copy_exact(reference), raw)


def artifact_assignments(document=None):
    """Return Runtime-v12 and every exact predecessor/source byte it names."""
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    if document != expected_document():
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification Runtime assignment source changed")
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


def root_role_assignments(runtime_capability):
    """Return exact roots accepted by the qualification adapter."""
    if not isinstance(
            runtime_capability,
            ValidatedCategoryReleaseQualificationRuntime):
        raise CategoryReleaseQualificationRuntimeRejected(
            "qualification roots require the fixed Runtime capability")
    document = CI.loads_exact_json(runtime_capability._raw.decode("utf-8"))
    validate_registry(document)
    components = {
        row["logical_name"]: row["artifact"]
        for row in document["body"]["components"]}
    data = _validated_sources()
    relative_rows = {
        "component_registry_root": (
            "prototype/atlas_validator_component_effective_v25_"
            "candidate.json"),
        "identity_registry_root": (
            "prototype/identity_domain_registry_artifact_v18_"
            "candidate.json"),
    }
    roots = {}
    for role, relative in relative_rows.items():
        reference = components[relative]
        raw = data[10][relative]
        if reference != _source_reference(relative, raw):
            raise CategoryReleaseQualificationRuntimeRejected(
                "qualification root differs from Runtime source closure")
        roots[role] = (_copy_exact(reference), raw)
    runtime_raw = CI.canonical_bytes(document)
    roots["runtime_contract_root"] = (
        runtime_reference(document), runtime_raw)
    return {
        role: (_copy_exact(reference), raw)
        for role, (reference, raw) in roots.items()
    }
