"""Mechanical repository-source projection for the ADR-0043 join worker.

The roots are the three accepted scalar/A1 adapters, the direct current
86/88-profile
compiler, and the direct qualification Runtime loader.  The projection closes
ordinary local imports, every repository-local registry entrypoint already
derived by the dependency-gap audit, every registered source dependency, and
every mechanically resolvable existing repository path in the expanded graph.

This is a conservative repository-byte projection, not a claim that every
bound file executes on every request.  The Runtime loader source is classified
as package bootstrap rather than inserted into its own content-addressed
record, avoiding a self-hash cycle.  External Python/Julia/native bytes,
runtime access enforcement, independent reconstruction, package trust, and all
scientific or release authority remain open.
"""

import hashlib
import os

import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_projection_boundary_audit as BOUNDARY


AUTHORITY = (
    "mechanical_direct_join_repository_source_projection_no_scientific_or_"
    "release_authority")
RUNTIME_MODULE = (
    "solver_verifier_category_v2_release_qualification_direct_runtime")
RUNTIME_SOURCE_PATH = "prototype/" + RUNTIME_MODULE + ".py"
RUNTIME_OUTPUT_PATH = (
    "prototype/solver_verifier_category_v2_release_qualification_direct_"
    "runtime_candidate.json")
ROOT_MODULES = (
    "solver_verifier_category_v2_release_scalar_a1_direct_adapter",
    "solver_verifier_category_v2_release_qualification_direct_adapter",
    "solver_verifier_category_v2_release_origin_support_direct_adapter",
    "scalar_a1_release_direct_profile_subregistries",
    RUNTIME_MODULE,
)

_FORBIDDEN_DIRECT_JOIN_MODULES = frozenset({
    *BOUNDARY.FORBIDDEN_BROAD_BOOTSTRAP_MODULES,
    "solver_verifier_category_v2_release_qualification_adapter",
    "solver_verifier_category_v2_release_origin_support_adapter",
    "solver_verifier_category_v2_release_qualification_profile_registry",
    "solver_verifier_category_v2_release_origin_support_profile_registry",
})


class ScalarA1ReleaseDirectJoinSourceProjectionRejected(ValueError):
    """The direct join-worker repository projection failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_file(repo, relative):
    root = os.path.realpath(repo)
    path = os.path.realpath(os.path.join(root, *relative.split("/")))
    if (
            os.path.commonpath((root, path)) != root or
            not os.path.isfile(path) or os.path.islink(path)):
        raise ScalarA1ReleaseDirectJoinSourceProjectionRejected(
            "direct join source is absent, symbolic, or outside the repository")
    return path


def _source_row(repo, relative, roles):
    raw = open(_repo_file(repo, relative), "rb").read()
    return {
        "logical_path": relative,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
        "roles": sorted(roles),
    }


def derive_repository_source_projection(*, repo=BOUNDARY.REPO):
    """Return the exact current repository-byte roles for the join worker."""
    gap = GAP.expected_document(repo=repo)
    registered_modules = {
        row["module"] for row in gap["body"][
            "registered_dynamic_resolution"]["expanded_modules"]}
    graph = BOUNDARY.derive_execution_influence_graph(
        tuple(sorted(registered_modules | set(ROOT_MODULES))), repo=repo)
    modules = {row["module"] for row in graph["modules"]}
    forbidden = sorted(modules & _FORBIDDEN_DIRECT_JOIN_MODULES)
    if forbidden:
        raise ScalarA1ReleaseDirectJoinSourceProjectionRejected(
            "direct join graph reaches a forbidden predecessor: " +
            ", ".join(forbidden))

    roles_by_path = {}

    def add(relative, role):
        roles_by_path.setdefault(relative, set()).add(role)

    for row in graph["modules"]:
        add(row["logical_path"], "expanded_static_or_registered_module")
    for row in gap["body"]["registered_dependency_projection"]["files"]:
        add(row["logical_path"], "registered_source_dependency")
    for relative in GAP._source_path_references(repo, graph):
        add(relative, "mechanically_resolved_existing_path")

    # The candidate JSON is an output, never an input.  The loader module is
    # an input to the later package/trust layer but cannot occur inside the
    # document whose identity its own bytes help compute.
    roles_by_path.pop(RUNTIME_OUTPUT_PATH, None)
    if RUNTIME_SOURCE_PATH not in roles_by_path:
        raise ScalarA1ReleaseDirectJoinSourceProjectionRejected(
            "direct qualification Runtime bootstrap source is absent")
    bootstrap_roles = roles_by_path.pop(RUNTIME_SOURCE_PATH)
    component_rows = tuple(
        _source_row(repo, relative, roles_by_path[relative])
        for relative in sorted(roles_by_path))
    bootstrap_row = _source_row(
        repo, RUNTIME_SOURCE_PATH,
        set(bootstrap_roles) | {"external_package_bootstrap"})

    return {
        "authority": AUTHORITY,
        "root_modules": list(ROOT_MODULES),
        "expanded_module_count": graph["module_count"],
        "expanded_import_edge_count": graph["import_edge_count"],
        "data_driven_dynamic_import_site_count": graph[
            "dynamic_import_site_count"],
        "component_sources": list(component_rows),
        "component_source_count": len(component_rows),
        "component_source_byte_count": sum(
            row["byte_count"] for row in component_rows),
        "package_bootstrap_sources": [bootstrap_row],
        "package_bootstrap_source_count": 1,
        "forbidden_predecessor_modules_reached": forbidden,
        "runtime_output_selected_as_input": False,
        "repository_paths_mechanically_derived": True,
        "runtime_self_hash_cycle_avoided": True,
        "complete_execution_influence_closure_established": False,
        "complete_external_runtime_byte_closure_established": False,
        "exact_source_byte_closure_established": False,
        "independent_reconstruction_complete": False,
        "portable_package_complete": False,
        "scientific_authority": False,
        "release_authority": False,
    }
