"""Source-bound runtime for the scalar/A1 ADR-0042 release basis.

This runtime binds the exact v10 predecessor, v24 effective component,
v17 identity registry, scalar/A1-only 80-profile compiler, release record
implementation, and real scalar/A1 adapter bytes.  Its process-local
capability is the only source of the component, identity, and runtime roots
accepted by that adapter.  It remains a candidate and grants no release,
current-view, writer, product, census, or genesis authority.

This loader is part of the candidate trusted bootstrap.  Its JSON does not
pretend that self-hashing the loader would be independent evidence; immutable
activation must bind the reviewed bootstrap through an external release
package or authenticated manifest.
"""

import copy
import hashlib
import os
from functools import lru_cache

import atlas_runtime_contract_v10 as BASE
import atlas_validator_component_effective_v24 as COMPONENTS
import atlas_validator_component_registry_v24 as RELEASE_COMPONENT
import canonical_identity as CI
import exact_runtime_attestation_v3 as EXECUTION_RUNTIME
import identity_domain_registry_artifact_v17 as IDENTITIES
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_profile_registry as PROFILES
import solver_verifier_contract as CONTRACT


SCHEMA = "atlas-category-release-runtime@v1-candidate"
CONTRACT_VERSION = "autotqft-atlas-runtime@category-release-candidate-1"
AUTHORITY = (
    "source_bound_scalar_a1_category_release_candidate_no_release_no_writer")
REGISTRY_SEMANTIC_SHA256 = (
    "fd29a0a2ac4d48ef2421350e07ac034a1142298588869b303b474e44a00f2f1e")

_RUNTIME_PREFIX = "atlas-category-release-runtime-sha256-"
_RUNTIME_TAG = "autotqft-atlas-category-release-runtime@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_runtime_contract_v11_candidate.json")

_SELECTION_FILES = (
    "prototype/atlas_runtime_contract_v10_candidate.json",
    "prototype/atlas_validator_component_registry_v24.py",
    "prototype/atlas_validator_component_registry_v24_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_registry_v24_candidate.schema.json",
    "prototype/atlas_validator_component_effective_v24.py",
    "prototype/atlas_validator_component_effective_v24_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_effective_v24_candidate.schema.json",
    "prototype/identity_domain_registry_artifact_v17.py",
    "prototype/identity_domain_registry_artifact_v17_candidate.json",
    "prototype/schemas/"
    "identity_domain_registry_artifact_v17_candidate.schema.json",
    "prototype/solver_verifier_category_v2_release_profile_registry.py",
    "prototype/solver_verifier_category_v2_release_candidate.py",
    "prototype/solver_verifier_category_v2_release_scalar_a1_adapter.py",
    "prototype/schemas/"
    "scientific_category_v2_release_candidate.schema.json",
)

_ACTIVATION_BLOCKERS = RELEASE_COMPONENT._RELEASE_BLOCKERS
_DEFERRED_REQUIREMENTS = RELEASE_COMPONENT._DEFERRED_REQUIREMENTS + (
    "normalized_state_and_assembly_runtime_unification",
)
_OPEN_REQUIREMENTS = _ACTIVATION_BLOCKERS + _DEFERRED_REQUIREMENTS

_FALSE_AUTHORITY_FIELDS = tuple(sorted(set(
    RELEASE._FALSE_AUTHORITY_FIELDS + (
        "scientific_authority",
        "admission_authority",
    ))))


class CategoryReleaseRuntimeRejected(ValueError):
    """The fixed scalar/A1 release RuntimeContract failed closed."""


class ValidatedCategoryReleaseRuntime:
    """Nonserializable capability issued only by the fixed runtime loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _RUNTIME_FACTORY_TOKEN:
            raise CategoryReleaseRuntimeRejected(
                "category release runtime lacks its fixed loader")
        validate_registry(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("category release runtime capability is immutable")

    def __reduce__(self):
        raise TypeError("category release runtime capability is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("category release runtime capability is process-local")

    def __copy__(self):
        raise TypeError("category release runtime capability cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("category release runtime capability cannot be copied")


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
        raise CategoryReleaseRuntimeRejected(
            "category release runtime source escapes the repository")
    if not os.path.isfile(path) or os.path.islink(path):
        raise CategoryReleaseRuntimeRejected(
            "category release runtime source is absent or symbolic")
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
    overlay, _overlay_raw = RELEASE_COMPONENT.load_registry(
        expected_semantic_sha256=
            RELEASE_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    identities, identities_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)

    compiler = COMPONENTS.resolve_component(
        RELEASE_COMPONENT.ROLE, scope=RELEASE_COMPONENT.SCOPE,
        registry=effective)
    if compiler is not (
            PROFILES.compile_category_v2_release_profile_registry_candidate):
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract resolved another compiler")
    profile_registry = compiler()
    if profile_registry.document["registry_id"] != (
            PROFILES.COMBINED_PROFILE_REGISTRY_ID):
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract profile registry changed")

    binding = COMPONENTS.component_binding(
        RELEASE_COMPONENT.ROLE, scope=RELEASE_COMPONENT.SCOPE,
        registry=effective)
    COMPONENTS.validate_component_binding(
        binding, RELEASE_COMPONENT.ROLE,
        scope=RELEASE_COMPONENT.SCOPE, registry=effective)
    _scope, implementation = COMPONENTS._scoped_row(
        effective, RELEASE_COMPONENT.ROLE, RELEASE_COMPONENT.SCOPE)
    if (
            binding["payload"]["source_registry"] !=
                implementation["source_registry"] or
            binding["payload"]["component"] !=
                implementation["component"] or
            implementation["source_registry"] != {
                "schema": overlay["schema"],
                "registry_version": overlay["registry_version"],
                "semantic_sha256":
                    RELEASE_COMPONENT.REGISTRY_SEMANTIC_SHA256,
            }):
        raise CategoryReleaseRuntimeRejected(
            "category release effective and component bindings differ")

    base_source_names = {
        row["logical_name"]
        for row in base_document["body"]["components"]}
    component_paths = set(implementation["component"]["dependency_paths"])
    source_names = tuple(sorted(
        base_source_names | component_paths | set(_SELECTION_FILES)))
    raw_by_name = {
        relative: open(_repo_path(relative), "rb").read()
        for relative in source_names}
    if raw_by_name[
            "prototype/atlas_validator_component_effective_v24_"
            "candidate.json"] != effective_raw:
        raise CategoryReleaseRuntimeRejected(
            "effective v24 bytes changed during runtime load")
    if raw_by_name[
            "prototype/atlas_runtime_contract_v10_candidate.json"] != base_raw:
        raise CategoryReleaseRuntimeRejected(
            "base Runtime-v10 bytes changed during runtime load")
    if raw_by_name[
            "prototype/identity_domain_registry_artifact_v17_"
            "candidate.json"] != identities_raw:
        raise CategoryReleaseRuntimeRejected(
            "category release identity-registry bytes changed during load")
    return (
        _copy_exact(base_document), base_raw, tuple(base_assignments),
        _copy_exact(effective), effective_raw, _copy_exact(binding),
        _copy_exact(identities), identities_raw,
        profile_registry, source_names, raw_by_name, _copy_exact(overlay),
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
        "base_category_v2_runtime": BASE.runtime_reference(base_document),
        "effective_component_registry": references[
            "prototype/atlas_validator_component_effective_v24_"
            "candidate.json"],
        "category_release_identity_registry": references[
            "prototype/identity_domain_registry_artifact_v17_"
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
        "production_spec_v3_remint_selected": True,
        "complete_n_multiplicity_free_guard_selected": True,
        "mathematical_identity_membership_separation_selected": True,
        "pair_uses_only_mathematical_identity_selected": True,
        "candidate_route_role_inventory_complete": True,
        "released_roots_established": False,
        "fresh_release_assurance_established": False,
        "assurance_qualified_pair_partition_established": False,
        "identical_presentation_multiple_origin_qualified": False,
        "current_scope_closure_established": False,
        "general_matrix_category_identity_established": False,
        "normalized_state_assembly_runtime_unified": False,
        "activation_blockers": list(_ACTIVATION_BLOCKERS),
        "deferred_requirements": list(_DEFERRED_REQUIREMENTS),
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
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract has the wrong envelope")
    body = document["body"]
    required_body = {
        "activation", "authority", "contract_version",
        "base_category_v2_runtime", "effective_component_registry",
        "category_release_identity_registry",
        "identity_registry_semantic_sha256", "profile_registry",
        "profile_component_binding", "components",
        "execution_runtime_schema", "exact_source_bytes_required",
        "caller_selected_callbacks", "scalar_a1_release_adapter_selected",
        "production_spec_v3_remint_selected",
        "complete_n_multiplicity_free_guard_selected",
        "mathematical_identity_membership_separation_selected",
        "pair_uses_only_mathematical_identity_selected",
        "candidate_route_role_inventory_complete",
        "released_roots_established", "fresh_release_assurance_established",
        "assurance_qualified_pair_partition_established",
        "identical_presentation_multiple_origin_qualified",
        "current_scope_closure_established",
        "general_matrix_category_identity_established",
        "normalized_state_assembly_runtime_unified", "activation_blockers",
        "deferred_requirements", "open_requirements",
        *_FALSE_AUTHORITY_FIELDS,
    }
    if not isinstance(body, dict) or set(body) != required_body:
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract has the wrong body")
    for field in (
            "base_category_v2_runtime", "effective_component_registry",
            "category_release_identity_registry", "profile_registry"):
        try:
            CONTRACT._validate_artifact_reference(body[field])
        except (KeyError, TypeError, ValueError) as exc:
            raise CategoryReleaseRuntimeRejected(
                "category release RuntimeContract has an invalid reference") \
                from exc
    if not isinstance(body["components"], list) or not body["components"]:
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract has no source closure")
    names = []
    for row in body["components"]:
        if (
                not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} or
                not isinstance(row["logical_name"], str) or
                not row["logical_name"]):
            raise CategoryReleaseRuntimeRejected(
                "category release RuntimeContract has an invalid source row")
        CONTRACT._validate_artifact_reference(row["artifact"])
        names.append(row["logical_name"])
    if names != sorted(names) or len(names) != len(set(names)):
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract sources are not unique/ordered")
    if (
            document["schema"] != SCHEMA or
            document["canonicalizer"] != CONTRACT.CANONICALIZER or
            document["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            document["runtime_id"] != _content_id(body) or
            body["activation"] != "release-candidate" or
            body["authority"] != AUTHORITY or
            body["contract_version"] != CONTRACT_VERSION or
            body["identity_registry_semantic_sha256"] !=
                IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256 or
            body["execution_runtime_schema"] != EXECUTION_RUNTIME.SCHEMA or
            any(body[field] is not True for field in (
                "exact_source_bytes_required",
                "scalar_a1_release_adapter_selected",
                "production_spec_v3_remint_selected",
                "complete_n_multiplicity_free_guard_selected",
                "mathematical_identity_membership_separation_selected",
                "pair_uses_only_mathematical_identity_selected",
                "candidate_route_role_inventory_complete")) or
            body["caller_selected_callbacks"] is not False or
            any(body[field] is not False for field in (
                "released_roots_established",
                "fresh_release_assurance_established",
                "assurance_qualified_pair_partition_established",
                "identical_presentation_multiple_origin_qualified",
                "current_scope_closure_established",
                "general_matrix_category_identity_established",
                "normalized_state_assembly_runtime_unified")) or
            body["activation_blockers"] != list(_ACTIVATION_BLOCKERS) or
            body["deferred_requirements"] != list(_DEFERRED_REQUIREMENTS) or
            body["open_requirements"] != list(_OPEN_REQUIREMENTS) or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract crossed its candidate boundary")
    return document


def validate_registry(document, *, require_released=False):
    if require_released:
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract has no released authority")
    _validate_shape(document)
    if document != expected_document():
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract bytes are not canonical")
    validate_registry(document, require_released=require_released)
    digest = _sha256(canonical)
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise CategoryReleaseRuntimeRejected(
            "category release RuntimeContract differs from binding")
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


def open_category_release_runtime():
    document, _raw = load_registry(
        expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    return ValidatedCategoryReleaseRuntime(
        document, _factory_token=_RUNTIME_FACTORY_TOKEN)


def _put(assignments, reference, raw):
    prior = assignments.get(reference["artifact_id"])
    if prior is not None:
        if prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "category release Runtime source address collided")
        return
    assignments[reference["artifact_id"]] = (_copy_exact(reference), raw)


def artifact_assignments(document=None):
    """Return Runtime-v11 and every fixed source byte it names."""
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    if document != expected_document():
        raise CategoryReleaseRuntimeRejected(
            "category release Runtime assignment source changed")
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
    """Return fresh exact roots accepted by the scalar/A1 release adapter."""
    if not isinstance(runtime_capability, ValidatedCategoryReleaseRuntime):
        raise CategoryReleaseRuntimeRejected(
            "category release roots require the fixed runtime capability")
    document = CI.loads_exact_json(runtime_capability._raw.decode("utf-8"))
    validate_registry(document)
    components = {
        row["logical_name"]: row["artifact"]
        for row in document["body"]["components"]}
    data = _validated_sources()
    relative_rows = {
        "component_registry_root": (
            "prototype/atlas_validator_component_effective_v24_"
            "candidate.json"),
        "identity_registry_root": (
            "prototype/identity_domain_registry_artifact_v17_"
            "candidate.json"),
    }
    roots = {}
    for role, relative in relative_rows.items():
        reference = components[relative]
        raw = data[10][relative]
        if reference != _source_reference(relative, raw):
            raise CategoryReleaseRuntimeRejected(
                "category release root differs from runtime source closure")
        roots[role] = (_copy_exact(reference), raw)
    runtime_raw = CI.canonical_bytes(document)
    runtime_relative = "prototype/atlas_runtime_contract_v11_candidate.json"
    roots["runtime_contract_root"] = (
        _source_reference(runtime_relative, runtime_raw), runtime_raw)
    return {
        role: (_copy_exact(reference), raw)
        for role, (reference, raw) in roots.items()
    }
