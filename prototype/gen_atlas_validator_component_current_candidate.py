"""Materialize the complete flat current validator-component candidate.

The generator reads one fixed effective-v25 artifact without importing its
25-registry predecessor chain. The explicit G4 differential reconstructs that
chain and proves complete projection equality.
"""

import hashlib
import os
import re
import tempfile

import atlas_subject_artifact_current_candidate as SUBJECTS
import canonical_identity as CI
import identity_domain_registry_current_candidate as IDENTITIES
import scalar_a1_release_projection_boundary_audit as BOUNDARY


SCHEMA = "atlas-validator-component-current-registry@v1-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@current-candidate-1")
AUTHORITY = "flat_complete_effective_v25_contract_no_verdict_no_writer"
OUTPUT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "atlas_validator_component_current_candidate.json")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SOURCE_NAME = "atlas_validator_component_effective_v25_candidate.json"
_SOURCE_SHA256 = (
    "cd1b9c7140dd439d3ebdc578c2a601d10879ada47eab6607c24657d27aee2125")
_PROJECTED_FIELDS = (
    "required_roles", "unscoped_registry_components",
    "scoped_component_implementations", "scope_index",
    "scoped_implementation_count", "scope_count", "open_roles",
    "global_role_completion_claimed", "activation_blockers",
    "deferred_requirements", "open_requirements",
)
_CR1_PROFILE_ROLE = "atlas_profile_registry_validator"
_CR1_PROFILE_SCOPE = "closed_artifact_scalar_a1"
_CR1_CURRENT_DEPENDENCIES = (
    "prototype/atlas_subject_artifact_current_candidate.py",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/identity_domain_registry_current_candidate.py",
    "prototype/identity_domain_registry_current_candidate.json",
)
_CURRENT_PROFILE_COMPONENTS = {
    "closed_artifact_scalar_a1_receipt_backed_successor":
        "compile_current_successor_profile_registry_candidate",
    "closed_artifact_scalar_a1_receipt_backed_independent_c6":
        "compile_current_c6_profile_registry_candidate",
    "closed_artifact_scalar_a1_c6_assurance":
        "compile_current_c6_assurance_profile_registry_candidate",
    "closed_artifact_scalar_a1_native_n_context_claim_validation":
        "compile_current_native_profile_registry_candidate",
    "closed_artifact_scalar_a1_candidate_admission":
        "compile_current_admission_profile_registry_candidate",
    "closed_artifact_scalar_a1_category_identity_membership":
        "compile_current_membership_profile_registry_candidate",
    "closed_artifact_scalar_a1_independent_c7_category_identity":
        "compile_current_independent_c7_profile_registry_candidate",
}
_PREDECESSOR_DEPENDENCY = re.compile(
    r"^prototype/(?:"
    r"atlas_runtime_contract_v[0-9]+(?:[_./]|$)|"
    r"atlas_subject_artifact_registry(?:_v[0-9]+)?(?:[_./]|$)|"
    r"atlas_validator_component_(?:registry|effective)"
    r"(?:_v[0-9]+)?(?:[_./]|$)|"
    r"identity_domain_registry_(?:artifact_v[0-9]+|successor)"
    r"(?:[_./]|$))")
_CURRENT_PROFILE_DATA_DEPENDENCIES = (
    "prototype/identity_domain_registry_current_candidate.json",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/scalar_a1_release_current_profile_registry_v1_candidate.json",
    "prototype/scalar_a1_release_current_profile_callback_binding_v1_"
    "candidate.json",
    "prototype/schemas/"
    "scalar_a1_release_current_profile_callback_binding_v1_candidate."
    "schema.json",
)
_REPLACED_HISTORICAL_PROFILE_DATA_DEPENDENCIES = frozenset({
    "prototype/scalar_a1_release_profile_registry_v1_candidate.json",
    "prototype/scalar_a1_release_profile_callback_binding_v1_candidate.json",
    "prototype/schemas/"
    "scalar_a1_release_profile_callback_binding_v1_candidate.schema.json",
})
_RUNTIME_BOUND_OUTSIDE_COMPONENT_DIGEST = frozenset({
    # These files participate in the typed current Runtime/registry binding.
    # Including one in the component digest would create a content-hash cycle
    # through REGISTRY_SHA256 rather than add scientific provenance.  Their
    # exact bytes remain bound by the enclosing Runtime artifacts.
    "prototype/atlas_runtime_contract_current_candidate.py",
    "prototype/atlas_cr1_runtime_contract_current_candidate.py",
    "prototype/atlas_validator_component_current_candidate.py",
})
_SCALAR_ORBIT_DRIVER_DEPENDENCIES = frozenset({
    "prototype/jl/atlas_f_scalar_subject_driver.jl",
    "prototype/jl/atlas_r_scalar_subject_driver.jl",
    "prototype/jl/atlas_fr_receipt_backed_subject_driver.jl",
})
_SCALAR_ORBIT_SHARED_DEPENDENCY = (
    "prototype/jl/src/ScalarOrbitIdentity.jl")
_JULIA_DIRECT_INCLUDE_DEPENDENCIES = (
    (
        b'include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))',
        "prototype/jl/scientific_exact_verifier_progress.jl",
    ),
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_effective_source():
    source = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), _SOURCE_NAME)
    with open(source, "rb") as handle:
        raw = handle.read()
    if hashlib.sha256(raw).hexdigest() != _SOURCE_SHA256:
        raise RuntimeError("historical effective component bytes changed")
    document = CI.loads_exact_json(raw.decode("utf-8"))
    if raw != CI.canonical_bytes(document) + b"\n":
        raise RuntimeError("historical effective component is not canonical")
    return document


def _repo_file(relative):
    if not isinstance(relative, str) or not relative:
        raise RuntimeError("component dependency path is invalid")
    root = os.path.realpath(REPO)
    path = os.path.realpath(os.path.join(root, relative))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise RuntimeError("component dependency is not one repository file")
    return path


def _dependency_digest(paths):
    rows = []
    for relative in paths:
        with open(_repo_file(relative), "rb") as handle:
            raw = handle.read()
        rows.append({
            "path": relative,
            "sha256": hashlib.sha256(raw).hexdigest(),
        })
    return hashlib.sha256(CI.canonical_bytes(rows)).hexdigest()


def _current_dependency_paths(paths):
    """Add current direct source dependencies without rewriting history."""
    current = set(paths)
    if current & _SCALAR_ORBIT_DRIVER_DEPENDENCIES:
        current.add(_SCALAR_ORBIT_SHARED_DEPENDENCY)
    for relative in tuple(current):
        if not relative.endswith(".jl"):
            continue
        with open(_repo_file(relative), "rb") as handle:
            raw = handle.read()
        for marker, dependency in _JULIA_DIRECT_INCLUDE_DEPENDENCIES:
            if marker in raw:
                current.add(dependency)
    for relative in current:
        _repo_file(relative)
    return sorted(current)


def _current_profile_dependency_paths(historical):
    """Conservatively bind the current compiler without predecessor ladders."""
    selected = []
    retained = set()
    for row in historical["scoped_component_implementations"]:
        component = row["component"]
        if (
                component["role"] == _CR1_PROFILE_ROLE and
                set(component["supported_scopes"]) &
                    set(_CURRENT_PROFILE_COMPONENTS)):
            selected.append(component)
            retained.update(
                path for path in component["dependency_paths"]
                if not _PREDECESSOR_DEPENDENCY.search(path))
    if len(selected) != len(_CURRENT_PROFILE_COMPONENTS):
        raise RuntimeError(
            "historical current-profile component scope set changed")

    retained.difference_update(
        _REPLACED_HISTORICAL_PROFILE_DATA_DEPENDENCIES)
    graph = BOUNDARY.derive_execution_influence_graph(
        ("scalar_a1_release_current_direct_profile_registry",), repo=REPO)
    retained.update(row["logical_path"] for row in graph["modules"])
    retained.update(_CURRENT_PROFILE_DATA_DEPENDENCIES)
    retained.add("requirements.txt")
    retained.difference_update(_RUNTIME_BOUND_OUTSIDE_COMPONENT_DIGEST)
    if any(_PREDECESSOR_DEPENDENCY.search(path) for path in retained):
        raise RuntimeError(
            "flat-current profile dependency projection retained a "
            "numbered predecessor ladder")
    for path in retained:
        _repo_file(path)
    return tuple(sorted(retained))


def _source_bound_projection(historical):
    implementations = []
    replacement_ids = {}
    current_profile_dependencies = _current_profile_dependency_paths(
        historical)
    for old in historical["scoped_component_implementations"]:
        component = _copy_exact(old["component"])
        if (
                component["role"] == _CR1_PROFILE_ROLE and
                _CR1_PROFILE_SCOPE in component["supported_scopes"]):
            if component["entrypoint"] != {
                    "module": "solver_verifier_cr1_adapter",
                    "callable":
                        "compile_scalar_a1_profile_registry_candidate"}:
                raise RuntimeError(
                    "historical CR-1 profile component changed unexpectedly")
            component["entrypoint"]["callable"] = (
                "compile_scalar_a1_profile_registry_current_candidate")
            component["implementation_status"] = (
                "flat_current_scalar_a1_cr1_profile_component_candidate_"
                "not_released")
            component["semantic_contract"] = (
                "fixed-33-schema-scalar-category-a1-complete-envelope-and-"
                "typed-flat-current-provenance-profile-role-target-universe-"
                "with-exact-byte-validation-and-dependency-extraction@v1")
            component["dependency_paths"] = sorted(set(
                component["dependency_paths"] +
                list(_CR1_CURRENT_DEPENDENCIES)))
        selected_scopes = (
            set(component["supported_scopes"]) &
            set(_CURRENT_PROFILE_COMPONENTS))
        if selected_scopes:
            if (
                    component["role"] != _CR1_PROFILE_ROLE or
                    len(selected_scopes) != 1 or
                    len(component["supported_scopes"]) != 1):
                raise RuntimeError(
                    "current profile component scope is not exact")
            scope = next(iter(selected_scopes))
            component["entrypoint"] = {
                "module": "scalar_a1_release_current_direct_profile_registry",
                "callable": _CURRENT_PROFILE_COMPONENTS[scope],
            }
            component["implementation_status"] = (
                "flat_current_scalar_a1_additive_profile_projection_"
                "candidate_not_released")
            component["semantic_contract"] = (
                "persisted-exact-88-profile-current-snapshot-and-176-"
                "callback-binding-with-frozen-mathematical-record-prefix-"
                "plus-three-typed-provenance-profiles@v1")
            component["dependency_paths"] = list(
                current_profile_dependencies)
        component["dependency_paths"] = _current_dependency_paths(
            component["dependency_paths"])
        component["dependency_sha256"] = _dependency_digest(
            component["dependency_paths"])
        body = {
            "source_registry": _copy_exact(old["source_registry"]),
            "component": component,
        }
        implementation_id = hashlib.sha256(
            CI.canonical_bytes(body)).hexdigest()
        replacement_ids[old["implementation_id"]] = implementation_id
        implementations.append({
            "implementation_id": implementation_id,
            **body,
        })
    implementations.sort(key=lambda row: row["implementation_id"])

    scopes = [{
        "role": row["role"],
        "scope": row["scope"],
        "implementation_id": replacement_ids[row["implementation_id"]],
    } for row in historical["scope_index"]]
    scopes.sort(key=lambda row: (row["role"], row["scope"]))

    unscoped = []
    for old in historical["unscoped_registry_components"]:
        row = _copy_exact(old)
        row["component"]["dependency_paths"] = _current_dependency_paths(
            row["component"]["dependency_paths"])
        row["component"]["dependency_sha256"] = _dependency_digest(
            row["component"]["dependency_paths"])
        unscoped.append(row)
    return implementations, scopes, unscoped


def expected_document():
    historical = _load_effective_source()
    identities = IDENTITIES.open_default_current_identity_registry()
    subjects = SUBJECTS.open_default_current_subject_artifact_registry()
    implementations, scopes, unscoped = _source_bound_projection(historical)
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "identity_domain_registry": identities.artifact_reference,
        "subject_artifact_registry": subjects.artifact_reference,
        **{
            field: _copy_exact(historical[field])
            for field in _PROJECTED_FIELDS
            if field not in {
                "unscoped_registry_components",
                "scoped_component_implementations", "scope_index",
            }
        },
        "unscoped_registry_components": unscoped,
        "scoped_component_implementations": implementations,
        "scope_index": scopes,
        "component_projection_semantics": (
            "complete_effective_v25_semantics_rebound_to_current_exact_source_"
            "bytes_without_runtime_predecessor_execution"),
        "historical_source_chain_required_at_runtime": False,
        "callbacks_activated": False,
        "scientific_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "migration_authority": False,
        "compatibility_authority": False,
    }


def main():
    raw = CI.canonical_bytes(expected_document()) + b"\n"
    directory = os.path.dirname(OUTPUT)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".atlas-validator-component-current-", suffix=".tmp",
        dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, OUTPUT)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    print(hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
