"""Focused controls for the direct ADR-0043 scalar/A1 route adapter."""

import ast
import collections
import copy
import pathlib
import pickle
import sys

import canonical_identity as CI
import scalar_a1_release_callback_reachability_audit as CALLS
import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_profile_callback_binding as CALLBACKS
import scalar_a1_release_projection_boundary_audit as BOUNDARY
import scalar_a1_release_repository_byte_envelope as ENVELOPE
import scalar_a1_release_runtime_contract as RUNTIME
import solver_verifier_category_v2_release_scalar_a1_direct_adapter as ADAPTER
import solver_verifier_contract as CONTRACT


_OLD_RUNTIME_MODULES = {
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
}
_UNCHANGED_TRANSFORM_FUNCTIONS = (
    "_load_reference",
    "_load_logical",
    "_logical_reference",
    "_additional_assignments",
    "_role_artifacts",
    "adapt_membership_chain",
    "artifact_assignments",
)


def rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid direct release adapter accepted: " + label)


def raises_identity_collision(action, label):
    try:
        action()
    except CI.IdentityCollisionError:
        return
    except Exception as exc:
        raise AssertionError(
            "direct release adapter collision raised the wrong exception: " +
            label) from exc
    raise AssertionError(
        "direct release adapter collision was not quarantined: " + label)


def _function_asts(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=path.name)
    return {
        node.name: ast.dump(node, include_attributes=False)
        for node in tree.body if isinstance(node, ast.FunctionDef)
    }, tree


def _assert_transform_ast_preserved():
    here = pathlib.Path(__file__).resolve().parent
    old_path = here / "solver_verifier_category_v2_release_scalar_a1_adapter.py"
    new_path = here / (
        "solver_verifier_category_v2_release_scalar_a1_direct_adapter.py")
    old_functions, old_tree = _function_asts(old_path)
    new_functions, new_tree = _function_asts(new_path)
    for name in _UNCHANGED_TRANSFORM_FUNCTIONS:
        assert new_functions[name] == old_functions[name], name
    old_imports = {
        alias.name
        for node in old_tree.body if isinstance(node, ast.Import)
        for alias in node.names}
    new_imports = {
        alias.name
        for node in new_tree.body if isinstance(node, ast.Import)
        for alias in node.names}
    assert "atlas_runtime_contract_v11" in old_imports
    assert "scalar_a1_release_runtime_contract" in new_imports
    assert not (_OLD_RUNTIME_MODULES & new_imports)


def _assert_positive_execution_projection():
    module = ADAPTER.__name__
    route_graph = BOUNDARY.derive_execution_influence_graph((module,))
    runtime_graph = BOUNDARY.derive_execution_influence_graph((
        RUNTIME.__name__,))
    route_modules = {row["module"] for row in route_graph["modules"]}
    runtime_modules = {row["module"] for row in runtime_graph["modules"]}
    assert (
        route_graph["module_count"],
        route_graph["import_edge_count"],
        route_graph["dynamic_import_site_count"],
    ) == (126, 535, 16)
    assert not (BOUNDARY.FORBIDDEN_BROAD_BOOTSTRAP_MODULES & route_modules)
    assert route_modules - runtime_modules == {
        "solver_verifier_category_v2_candidate",
        "solver_verifier_category_v2_release_scalar_a1_direct_adapter",
        "solver_verifier_category_v2_scalar_a1_adapter",
    }

    envelope, _raw = ENVELOPE.load_envelope_binding()
    envelope_paths = {
        row["logical_path"] for row in envelope["body"]["files"]}
    route_delta_paths = {
        row["logical_path"] for row in route_graph["modules"]
        if row["module"] in route_modules - runtime_modules}
    assert route_delta_paths.isdisjoint(envelope_paths)
    assert route_delta_paths <= set(RUNTIME._BOOTSTRAP_SOURCE_PATHS)

    here = pathlib.Path(__file__).resolve().parent
    adapter_tree = ast.parse((here / (
        "solver_verifier_category_v2_release_scalar_a1_direct_adapter.py"
    )).read_text(encoding="utf-8"))
    entry_line = next(
        node.lineno for node in adapter_tree.body
        if isinstance(node, ast.FunctionDef) and
        node.name == "adapt_membership_chain")
    binding, _binding_raw = CALLBACKS.load_binding()
    binding = copy.deepcopy(binding)
    binding["body"]["callbacks"].append({
        "artifact_schema": "direct-route-entrypoint-audit-only",
        "callback_role": "adapter_entrypoint",
        "module": module,
        "first_line": entry_line,
    })
    gap = GAP.expected_document()
    modules = {
        row["module"] for row in gap["body"][
            "registered_dynamic_resolution"]["expanded_modules"]}
    modules |= route_modules
    combined = CALLS._call_graph(RUNTIME.REPO, modules, binding)
    base = CALLS.expected_document()["body"][
        "conservative_direct_call_graph"]
    fields = (
        "reachable_function_count",
        "reachable_source_module_count",
        "resolved_call_edge_count",
        "unresolved_call_site_count",
        "resolved_runtime_leaf_call_count",
        "interprocedural_fixed_file_read_count",
    )
    assert tuple(combined[field] for field in fields) == (
        942, 77, 2056, 2732, 1263, 112)
    # Adding the fixed route entrypoint reaches 31 functions and resolves
    # some sites that remain unresolved from the callback-only contexts.
    # Therefore unresolved dispatch has a negative net delta even though the
    # route contributes the separately classified sites below.
    assert tuple(combined[field] - base[field] for field in fields) == (
        31, 0, 173, -8, 18, 0)
    unresolved_key = lambda row: (
        row["caller_module"], row["caller_first_line"], row["call_line"],
        row["call_column"], row["call_expression"], row["classification"])
    base_unresolved = {
        unresolved_key(row) for row in base["unresolved_call_sites"]}
    route_unresolved = [
        row for row in combined["unresolved_call_sites"]
        if unresolved_key(row) not in base_unresolved]
    assert collections.Counter(
        row["classification"] for row in route_unresolved) == {
            "external_python_module_or_symbol_dispatch_unresolved": 8,
            "local_value_receiver_dispatch_unresolved": 24,
            "parameter_receiver_method_dispatch_unresolved": 15,
            "python_builtin_or_runtime_protocol_dispatch_unresolved": 74,
            "returned_value_receiver_dispatch_unresolved": 6,
        }


def main():
    assert not (_OLD_RUNTIME_MODULES & set(sys.modules))
    _assert_transform_ast_preserved()
    _assert_positive_execution_projection()
    assert not (_OLD_RUNTIME_MODULES & set(sys.modules))

    capability = RUNTIME.open_runtime()
    rejects(lambda: copy.copy(capability), "copied Runtime capability")
    rejects(lambda: copy.deepcopy(capability), "deep-copied Runtime capability")
    rejects(lambda: pickle.dumps(capability), "serialized Runtime capability")
    roots = ADAPTER._root_assignments(capability)
    assert tuple(roots) == ADAPTER._ROUTE_ROOT_ROLES
    assert set(roots) == {
        "component_registry_root",
        "identity_registry_root",
        "runtime_contract_root",
    }
    for role, (reference, raw) in roots.items():
        CONTRACT._validate_artifact_reference(reference)
        assert reference["artifact_schema"] == "json-document-source@v1"
        assert reference["byte_count"] == len(raw)
        assert role.endswith("_root")

    changed = ADAPTER._root_assignments(capability)
    changed["identity_registry_root"][0]["sha256"] = "0" * 64
    assert ADAPTER._root_assignments(capability) == roots
    rejects(
        lambda: ADAPTER._root_assignments(object()),
        "caller-selected direct Runtime object")

    original_root_roles = RUNTIME.root_role_assignments

    def colliding_root_roles(_capability):
        raise CI.IdentityCollisionError(
            "adversarial direct Runtime-root address collision")

    try:
        RUNTIME.root_role_assignments = colliding_root_roles
        raises_identity_collision(
            lambda: ADAPTER._root_assignments(capability),
            "direct Runtime root assignment")
    finally:
        RUNTIME.root_role_assignments = original_root_roles

    def incomplete_root_roles(_runtime_capability):
        return {}

    try:
        RUNTIME.root_role_assignments = incomplete_root_roles
        rejects(
            lambda: ADAPTER._root_assignments(capability),
            "missing direct Runtime role")
    finally:
        RUNTIME.root_role_assignments = original_root_roles

    rejects(
        lambda: ADAPTER.artifact_assignments({
            "levels": ("F", "R"),
            "memberships": {},
            "released_authority": True,
        }),
        "released adapter output")
    rejects(
        lambda: ADAPTER.artifact_assignments({
            "levels": ("R",),
            "memberships": {},
            "released_authority": False,
        }),
        "R-only parentless output")
    assert not (_OLD_RUNTIME_MODULES & set(sys.modules))

    print(
        "solver_verifier_category_v2_release_scalar_a1_direct_adapter_test: "
        "direct fixed roots, mutation isolation, old/new transform AST "
        "equality, exact positive import/call projection, explicit bootstrap-"
        "bound source delta, old-Runtime import denial, collision quarantine, "
        "and no authority passed")


if __name__ == "__main__":
    main()
