"""Focused controls for the direct ADR-0043 scalar/A1 route adapter."""

import ast
import collections
import copy
import pathlib
import pickle
import sys

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_release_callback_reachability_audit as CALLS
import scalar_a1_release_dependency_gap_audit as GAP
import scalar_a1_release_current_profile_callback_binding as CALLBACKS
import scalar_a1_release_projection_boundary_audit as BOUNDARY
import scalar_a1_release_repository_byte_envelope as ENVELOPE
import scalar_a1_release_runtime_contract as RUNTIME
import solver_verifier_category_v2_release_scalar_a1_direct_adapter as ADAPTER
import solver_verifier_category_v2_scalar_a1_adapter as CANDIDATE_ADAPTER
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7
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


def _registry_only_resolved(registry_id):
    reference = {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": registry_id,
        "artifact_schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "sha256": "0" * 64,
        "byte_count": 1,
        "media_type": "application/json",
    }
    manifest = {"body": {"profile_registry": reference}}
    return CLOSURE.ResolvedArtifactClosure(
        CI.canonical_bytes(manifest), "registry-mode-unit-control",
        {registry_id: reference}, {registry_id: b"x"}, ())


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

    def adapt_function(tree):
        return next(
            node for node in tree.body
            if isinstance(node, ast.FunctionDef) and
            node.name == "adapt_membership_chain")

    def registry_calls(function):
        return [
            node for node in ast.walk(function)
            if isinstance(node, ast.Call) and
            isinstance(node.func, ast.Attribute) and
            isinstance(node.func.value, ast.Name) and
            node.func.value.id == "CANDIDATE_ADAPTER" and
            node.func.attr == "_require_registry"]

    old_adapt = copy.deepcopy(adapt_function(old_tree))
    new_adapt = copy.deepcopy(adapt_function(new_tree))
    old_calls = registry_calls(old_adapt)
    new_calls = registry_calls(new_adapt)
    assert len(old_calls) == len(new_calls) == 1
    assert old_calls[0].keywords == []
    assert len(new_calls[0].keywords) == 1
    keyword = new_calls[0].keywords[0]
    assert keyword.arg == "expected_registry_id"
    assert ast.dump(keyword.value, include_attributes=False) == ast.dump(
        ast.Attribute(
            value=ast.Name(id="INDEPENDENT_C7", ctx=ast.Load()),
            attr="CURRENT_COMBINED_PROFILE_REGISTRY_ID", ctx=ast.Load()),
        include_attributes=False)
    new_calls[0].keywords = []
    assert ast.dump(new_adapt, include_attributes=False) == ast.dump(
        old_adapt, include_attributes=False)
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
    ) == (85, 429, 1)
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

    binding, _binding_raw = CALLBACKS.load_binding()
    gap = GAP.expected_document()
    modules = {
        row["module"] for row in gap["body"][
            "registered_dynamic_resolution"]["expanded_modules"]}
    modules |= route_modules
    combined = CALLS._call_graph(
        RUNTIME.REPO, modules, binding, (
            (GAP.BOUNDARY.PROFILE_COMPILER_SEED,
             GAP.BOUNDARY.PROFILE_COMPILER_CALLABLE,
             "direct-profile-compiler-entrypoint"),
            (module, "adapt_membership_chain",
             "direct-route-entrypoint-audit-only"),
        ))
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
        661, 49, 1404, 2258, 1062, 26)
    # The combined graph retains the current direct-compiler seed used by the
    # base audit and adds the fixed route entrypoint.  Every aggregate is thus
    # a genuine nonnegative extension of the current callback graph.
    assert tuple(combined[field] - base[field] for field in fields) == (
        61, 3, 228, 127, 91, 2)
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

    historical = _registry_only_resolved(
        INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID)
    current = _registry_only_resolved(
        INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)
    CANDIDATE_ADAPTER._require_registry(historical)
    rejects(
        lambda: CANDIDATE_ADAPTER._require_registry(current),
        "current independent-C7 closure in historical mode")
    CANDIDATE_ADAPTER._require_registry(
        current,
        expected_registry_id=
            INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)
    rejects(
        lambda: CANDIDATE_ADAPTER._require_registry(
            historical,
            expected_registry_id=
                INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID),
        "historical independent-C7 closure in current mode")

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
