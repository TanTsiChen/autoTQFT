"""Direct assurance-qualification Runtime for the ADR-0043 join worker.

This candidate preserves the stable qualification-Runtime artifact language
while replacing the broad Runtime-v10--v12 predecessor initialization with
the frozen d065 scalar/A1 Runtime record, the standalone direct component,
the complete 85-profile scalar/A1 slice, identity-v19, and a mechanically
derived repository-source surface for the accepted adapters.  Qualification
still closes under its exact 83-profile subregistry; the common Runtime binds
the 85-profile/identity-v19 successor needed by terminal origin support.  The
d065 record is parsed by its stdlib-only reader; this module does not issue or
reuse the producer Runtime capability.

The loader remains bootstrap code.  Its own bytes are measured in the source
projection but cannot authenticate the record whose identity they help derive.
Independent source reconstruction, access enforcement, external runtime-byte
closure, a portable package, out-of-package trust, fresh release replay, and
all authority therefore remain explicit blockers.
"""

import hashlib
import os
from functools import lru_cache

import canonical_identity as CI
import exact_runtime_attestation_v3 as EXECUTION_RUNTIME
import scalar_a1_release_direct_join_source_projection as SOURCES
import scalar_a1_release_profile_component_projection as COMPONENT
import scalar_a1_release_profile_effective_projection as EFFECTIVE
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_runtime_record as BASE_RECORD
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_runtime_record \
    as RUNTIME_RECORD
import solver_verifier_contract as CONTRACT


SCHEMA = QUAL.QUALIFICATION_RUNTIME_SCHEMA
CONTRACT_VERSION = (
    "autotqft-scalar-a1-direct-qualification-runtime@candidate-3")
AUTHORITY = (
    "direct_scalar_a1_typed_join_runtime_candidate_no_scientific_or_release_"
    "authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE,
    "solver_verifier_category_v2_release_qualification_direct_runtime_"
    "candidate.json")
_SELF_OUTPUT_PATH = os.path.relpath(
    DEFAULT_REGISTRY, REPO).replace(os.sep, "/")
_BASE_RUNTIME_PATH = os.path.relpath(
    BASE_RECORD.DEFAULT_RUNTIME, REPO).replace(os.sep, "/")
_EFFECTIVE_PATH = os.path.relpath(
    EFFECTIVE.DEFAULT_EFFECTIVE, REPO).replace(os.sep, "/")
_IDENTITY_PATH = (
    "prototype/identity_domain_registry_artifact_v19_candidate.json")
_IDENTITY_REGISTRY_SEMANTIC_SHA256 = (
    "c733130d953f1225607cd02cca21a9e49434c8148a0cda5fc5035efc3f98fdb2")
_IDENTITY_REGISTRY_SCHEMA = "identity-domain-artifact-successor-registry@v18"
_IDENTITY_REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-18-"
    "selected-proposal-origin-support")
_IDENTITY_PROFILE_SET = (
    "autotqft-stage-i-selected-proposal-origin-support-identities@"
    "v19-candidate")

_ACTIVATION_BLOCKERS = (
    "independently_reconstruct_direct_join_repository_source_projection",
    "enforce_closed_import_file_native_and_subprocess_access",
    "close_external_python_julia_native_and_loader_bytes",
    "replay_direct_qualification_and_origin_support_vertical",
    "independently_reconstruct_all_four_adr0043_closures",
    "build_and_relocate_portable_package",
    "select_out_of_package_trust_and_run_fresh_release_replay",
)
_DEFERRED_REQUIREMENTS = (
    "general_matrix_category_identity_successor",
    "symmetry_family_coverage_successor",
    "current_view_writer_product_and_genesis_activation",
)
_OPEN_REQUIREMENTS = _ACTIVATION_BLOCKERS + _DEFERRED_REQUIREMENTS
_FALSE_AUTHORITY_FIELDS = RUNTIME_RECORD.FALSE_AUTHORITY_FIELDS


class DirectCategoryReleaseQualificationRuntimeRejected(ValueError):
    """The direct qualification Runtime failed its exact boundary."""


class ValidatedDirectCategoryReleaseQualificationRuntime:
    """Nonserializable capability issued only by this fixed loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _RUNTIME_FACTORY_TOKEN:
            raise DirectCategoryReleaseQualificationRuntimeRejected(
                "direct qualification Runtime lacks its fixed loader")
        validate_registry(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("direct qualification Runtime is immutable")

    def __reduce__(self):
        raise TypeError("direct qualification Runtime is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("direct qualification Runtime is process-local")

    def __copy__(self):
        raise TypeError("direct qualification Runtime cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("direct qualification Runtime cannot be copied")


_RUNTIME_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_file(repo, relative):
    try:
        return SOURCES._repo_file(repo, relative)
    except (TypeError, ValueError) as exc:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification source path is invalid") from exc


def _source_profile(relative):
    if relative.endswith(".schema.json") or "/schemas/" in relative:
        return "json-schema-source@v1", "application/json"
    if relative.endswith(".json"):
        return "json-document-source@v1", "application/json"
    if relative.endswith(".py"):
        return "python-source@v1", "text/plain"
    if relative.endswith(".jl"):
        return "julia-source@v1", "text/plain"
    return "implementation-source@v1", "text/plain"


def _source_reference(relative, raw):
    schema, media_type = _source_profile(relative)
    artifact_id = (
        "scalar-a1-release-repository-source/" + relative +
        "@sha256-" + _sha256(raw))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


def _load_identity_registry_binding(repo):
    """Bind frozen identity-v19 bytes without running its overlay chain."""
    raw = open(_repo_file(repo, _IDENTITY_PATH), "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification identity-v19 binding is not exact JSON") \
            from exc
    canonical = CI.canonical_bytes(document)
    if (
            raw not in {canonical, canonical + b"\n"} or
            _sha256(canonical) != _IDENTITY_REGISTRY_SEMANTIC_SHA256 or
            set(document) != {
                "activation", "additional_entries", "authority",
                "base_registry", "open_requirements", "product_authority",
                "profile_set", "registry_version", "schema"} or
            document.get("schema") != _IDENTITY_REGISTRY_SCHEMA or
            document.get("registry_version") !=
                _IDENTITY_REGISTRY_VERSION or
            document.get("activation") != "release-candidate" or
            document.get("authority") !=
                "identity_resolution_only_no_verdict_no_writer" or
            document.get("product_authority") is not False or
            document.get("profile_set") != _IDENTITY_PROFILE_SET):
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification identity-v19 binding changed")
    return document, raw


@lru_cache(maxsize=1)
def _validated_inputs(repo=REPO):
    base_document, base_raw = BASE_RECORD.load_runtime()
    effective, effective_raw = EFFECTIVE.load_effective(repo=repo)
    identities, identities_raw = _load_identity_registry_binding(repo)
    profile_registry, profile_registry_file_raw = SNAPSHOT.load_registry()
    # The persisted snapshot is a transport file and may carry one terminal
    # LF.  A closed-artifact registry assignment is always the canonical JSON
    # bytes compiled by the registry builder.  Keep both identities explicit:
    # the repository file remains a source component, while the generated
    # profile alias and typed profile reference use canonical bytes.
    profile_registry_raw = CI.canonical_bytes(profile_registry)
    profile_registry_reference = CONTRACT.artifact_reference(
        profile_registry["registry_id"], SNAPSHOT.SCHEMA,
        profile_registry_raw, media_type="application/json")
    profile_registry_transport_reference = CONTRACT.artifact_reference(
        profile_registry["registry_id"], SNAPSHOT.SCHEMA,
        profile_registry_file_raw, media_type="application/json")
    projection = SOURCES.derive_repository_source_projection(repo=repo)
    if (
            base_document["runtime_id"] != BASE_RECORD.SELECTED_RUNTIME_ID or
            profile_registry["registry_id"] != SNAPSHOT.REGISTRY_ID or
            len(profile_registry["body"]["profiles"]) !=
                SNAPSHOT.PROFILE_COUNT or
            profile_registry_transport_reference !=
                base_document["body"]["profile_registry_root"] or
            _source_reference(_IDENTITY_PATH, identities_raw) !=
                base_document["body"]["identity_registry_root"] or
            projection["forbidden_predecessor_modules_reached"] or
            projection["runtime_output_selected_as_input"] is not False or
            projection["scientific_authority"] is not False or
            projection["release_authority"] is not False):
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification inputs crossed the reviewed boundary")

    raw_by_name = {}
    source_rows = {
        row["logical_path"]: row
        for row in projection["component_sources"]}
    for relative, row in source_rows.items():
        raw = open(_repo_file(repo, relative), "rb").read()
        if len(raw) != row["byte_count"] or _sha256(raw) != row["sha256"]:
            raise DirectCategoryReleaseQualificationRuntimeRejected(
                "direct qualification source changed during projection")
        raw_by_name[relative] = raw
    required = {_BASE_RUNTIME_PATH, _EFFECTIVE_PATH, _IDENTITY_PATH}
    if not required.issubset(raw_by_name) or _SELF_OUTPUT_PATH in raw_by_name:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification source roles omit a fixed root or self-bind")
    if (
            raw_by_name[_BASE_RUNTIME_PATH] not in {
                base_raw, base_raw + b"\n"} or
            raw_by_name[_EFFECTIVE_PATH] != effective_raw or
            raw_by_name[_IDENTITY_PATH] != identities_raw):
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification fixed root bytes changed")

    profile_name = RUNTIME_RECORD.PROFILE_REGISTRY_SOURCE_LOGICAL_NAME
    if profile_name in raw_by_name:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "generated profile source alias collides with a repository path")
    raw_by_name[profile_name] = profile_registry_raw
    bootstrap = projection["package_bootstrap_sources"]
    if len(bootstrap) != 1:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification projection has another bootstrap surface")
    bootstrap_raw = open(
        _repo_file(repo, bootstrap[0]["logical_path"]), "rb").read()
    if (
            len(bootstrap_raw) != bootstrap[0]["byte_count"] or
            _sha256(bootstrap_raw) != bootstrap[0]["sha256"]):
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification bootstrap bytes changed")
    return {
        "base_document": _copy_exact(base_document),
        "base_raw": base_raw,
        "effective": _copy_exact(effective),
        "effective_raw": effective_raw,
        "identities": _copy_exact(identities),
        "identities_raw": identities_raw,
        "profile_registry": _copy_exact(profile_registry),
        "profile_registry_raw": profile_registry_raw,
        "profile_registry_reference": _copy_exact(
            profile_registry_reference),
        "projection": _copy_exact(projection),
        "raw_by_name": raw_by_name,
        "bootstrap_raw": bootstrap_raw,
    }


def _expected_document_from_inputs(data):
    raw_by_name = data["raw_by_name"]
    components = [{
        "logical_name": relative,
        "artifact": _source_reference(relative, raw_by_name[relative]),
    } for relative in sorted(raw_by_name)]
    references = {
        row["logical_name"]: row["artifact"] for row in components}
    projection = data["projection"]
    bootstrap = projection["package_bootstrap_sources"][0]
    binding = {
        "schema": "scalar-a1-direct-qualification-component-binding@v1",
        "role": COMPONENT.ROLE,
        "scope": COMPONENT.SCOPE,
        "effective_id": data["effective"]["effective_id"],
        "component_id": data["effective"]["body"]["source_component"][
            "component_id"],
        "compiler_module": "scalar_a1_release_direct_profile_subregistries",
        "qualification_compiler_callable": (
            "compile_direct_qualification_profile_registry_candidate"),
        "origin_support_compiler_callable": (
            "compile_direct_origin_support_profile_registry_candidate"),
        "repository_source_projection_sha256": _sha256(
            CI.canonical_bytes(projection)),
        "repository_component_source_count": projection[
            "component_source_count"],
        "package_bootstrap_source": _source_reference(
            bootstrap["logical_path"], data["bootstrap_raw"]),
        "bootstrap_source_is_runtime_component": False,
        "independent_source_reconstruction_complete": False,
        "scientific_authority": False,
        "release_authority": False,
    }
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "contract_version": CONTRACT_VERSION,
        "base_category_release_runtime": references[_BASE_RUNTIME_PATH],
        "effective_component_registry": references[_EFFECTIVE_PATH],
        "qualification_identity_registry": references[_IDENTITY_PATH],
        "identity_registry_semantic_sha256": (
            _IDENTITY_REGISTRY_SEMANTIC_SHA256),
        "profile_registry": data["profile_registry_reference"],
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
    return {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "runtime_id": RUNTIME_RECORD.content_id(body),
        "body": body,
    }


def expected_document(*, repo=REPO):
    return _expected_document_from_inputs(_validated_inputs(repo))


def validate_registry(document, *, repo=REPO, require_released=False):
    if require_released:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification Runtime has no released authority")
    try:
        RUNTIME_RECORD.validate_runtime(document)
    except (TypeError, ValueError) as exc:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification Runtime record failed closed") from exc
    if document != expected_document(repo=repo):
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification Runtime differs from fixed direct inputs")
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_runtime_id=None, repo=REPO,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification Runtime is not exact JSON") from exc
    canonical = CI.canonical_bytes(document)
    if raw not in {canonical, canonical + b"\n"}:
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification Runtime bytes are not canonical")
    validate_registry(
        document, repo=repo, require_released=require_released)
    if (
            expected_runtime_id is not None and
            document["runtime_id"] != expected_runtime_id):
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification Runtime differs from its binding")
    return document, raw


def loads_runtime(raw, *, repo=REPO):
    document = RUNTIME_RECORD.loads_runtime(raw)
    return validate_registry(document, repo=repo)


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def runtime_reference(document=None, *, repo=REPO):
    if document is None:
        document, _raw = load_registry(repo=repo)
    else:
        validate_registry(document, repo=repo)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document["runtime_id"], SCHEMA, raw)


def open_category_release_qualification_runtime(*, repo=REPO):
    document, _raw = load_registry(repo=repo)
    return ValidatedDirectCategoryReleaseQualificationRuntime(
        document, _factory_token=_RUNTIME_FACTORY_TOKEN)


def _put(assignments, reference, raw):
    prior = assignments.get(reference["artifact_id"])
    if prior is not None:
        if prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "direct qualification Runtime source address collided")
        return
    assignments[reference["artifact_id"]] = (_copy_exact(reference), raw)


def artifact_assignments(document=None, *, repo=REPO):
    """Return the direct Runtime and each exact repository source it names."""
    if document is None:
        document, _raw = load_registry(repo=repo)
    else:
        validate_registry(document, repo=repo)
    data = _validated_inputs(repo)
    assignments = {}
    for relative, raw in data["raw_by_name"].items():
        _put(assignments, _source_reference(relative, raw), raw)
    _put(
        assignments, data["profile_registry_reference"],
        data["profile_registry_raw"])
    runtime_raw = CI.canonical_bytes(document)
    _put(assignments, runtime_reference(document, repo=repo), runtime_raw)
    return tuple(assignments[key] for key in sorted(assignments))


def root_role_assignments(runtime_capability, *, repo=REPO):
    """Return the exact roots accepted by both direct downstream adapters."""
    if not isinstance(
            runtime_capability,
            ValidatedDirectCategoryReleaseQualificationRuntime):
        raise DirectCategoryReleaseQualificationRuntimeRejected(
            "direct qualification roots require the fixed capability")
    document = CI.loads_exact_json(
        runtime_capability._raw.decode("utf-8"))
    validate_registry(document, repo=repo)
    components = {
        row["logical_name"]: row["artifact"]
        for row in document["body"]["components"]}
    data = _validated_inputs(repo)
    roots = {
        "component_registry_root": (
            components[_EFFECTIVE_PATH], data["effective_raw"]),
        "identity_registry_root": (
            components[_IDENTITY_PATH], data["identities_raw"]),
        "runtime_contract_root": (
            runtime_reference(document, repo=repo),
            CI.canonical_bytes(document)),
    }
    for reference, raw in roots.values():
        if reference != CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]):
            raise DirectCategoryReleaseQualificationRuntimeRejected(
                "direct qualification root bytes changed")
    return {
        role: (_copy_exact(reference), raw)
        for role, (reference, raw) in roots.items()}


if __name__ == "__main__":
    print(CI.canonical_json(expected_document()))
