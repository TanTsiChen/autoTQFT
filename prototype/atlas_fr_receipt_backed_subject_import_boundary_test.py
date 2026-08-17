"""Static initialization-boundary control for the scalar/A1 vertical."""

import ast
import os
from collections import deque


_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT_MODULE = "atlas_fr_receipt_backed_subject_test"
_DIRECT_ROOT_MODULE = "scalar_a1_release_direct_validation_vertical_candidate"
_CATEGORY_RELEASE_FORBIDDEN_MODULES = frozenset({
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
    "solver_verifier_category_v2_matrix_pair_adapter",
    "solver_verifier_category_v2_profile_registry",
    "solver_verifier_category_v2_release_scalar_a1_adapter",
    "solver_verifier_category_v2_release_qualification_adapter",
    "solver_verifier_category_v2_release_origin_support_adapter",
})
_CONTROL_PLANE_FORBIDDEN_MODULES = frozenset({
    *("atlas_runtime_contract_v%d" % version for version in range(3, 10)),
    *("atlas_validator_component_effective_v%d" % version
      for version in range(18, 23)),
    *("atlas_validator_component_registry_v%d" % version
      for version in range(18, 23)),
})
_FORBIDDEN_INITIALIZATION_MODULES = (
    _CATEGORY_RELEASE_FORBIDDEN_MODULES |
    _CONTROL_PLANE_FORBIDDEN_MODULES)


def _initialization_imports(path):
    tree = ast.parse(open(path, "rb").read(), filename=path)
    imported = set()

    def visit(statement):
        if isinstance(statement, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return
        if isinstance(statement, ast.Import):
            imported.update(
                alias.name.split(".")[0] for alias in statement.names)
            return
        if (
                isinstance(statement, ast.ImportFrom) and
                statement.level == 0 and statement.module):
            imported.add(statement.module.split(".")[0])
            return
        for child in ast.iter_child_nodes(statement):
            if isinstance(child, ast.stmt):
                visit(child)

    for statement in tree.body:
        visit(statement)
    return imported


def _local_module_paths():
    return {
        name[:-3]: os.path.join(_HERE, name)
        for name in os.listdir(_HERE)
        if name.endswith(".py") and os.path.isfile(os.path.join(_HERE, name))
    }


def _loader_reachability(loader, paths):
    loader_imports = {
        alias.name.split(".")[0]
        for node in ast.walk(loader)
        if isinstance(node, ast.Import)
        for alias in node.names}
    reached = {name for name in loader_imports if name in paths}
    pending = deque(sorted(reached))
    while pending:
        module = pending.popleft()
        for dependency in sorted(_initialization_imports(paths[module])):
            if dependency in paths and dependency not in reached:
                reached.add(dependency)
                pending.append(dependency)
    return reached


def main():
    paths = _local_module_paths()
    pending = deque((_ROOT_MODULE, _DIRECT_ROOT_MODULE))
    reached = {_ROOT_MODULE, _DIRECT_ROOT_MODULE}
    while pending:
        module = pending.popleft()
        for dependency in sorted(_initialization_imports(paths[module])):
            if dependency in paths and dependency not in reached:
                reached.add(dependency)
                pending.append(dependency)

    forbidden = sorted(reached & _FORBIDDEN_INITIALIZATION_MODULES)
    assert forbidden == []

    root_path = paths[_ROOT_MODULE]
    root_tree = ast.parse(open(root_path, "rb").read(), filename=root_path)
    functions = {
        node.name: node for node in root_tree.body
        if isinstance(node, ast.FunctionDef)}
    category_reached = _loader_reachability(
        functions["_load_historical_category_release_dependencies"], paths)
    control_reached = _loader_reachability(
        functions["_load_historical_control_plane_dependencies"], paths)
    assert _CATEGORY_RELEASE_FORBIDDEN_MODULES.issubset(category_reached)
    assert _CONTROL_PLANE_FORBIDDEN_MODULES.issubset(control_reached)
    main_function = functions["main"]
    expected_loaders = (
        "_load_historical_category_release_dependencies",
        "_load_historical_control_plane_dependencies",
    )
    for statement, expected in zip(main_function.body[:2], expected_loaders):
        assert (
            isinstance(statement, ast.Expr) and
            isinstance(statement.value, ast.Call) and
            isinstance(statement.value.func, ast.Name) and
            statement.value.func.id == expected)

    direct_path = paths[_DIRECT_ROOT_MODULE]
    direct_tree = ast.parse(
        open(direct_path, "rb").read(), filename=direct_path)
    assert not any(
        isinstance(node, ast.Name) and
        node.id in {
            "_load_historical_category_release_dependencies",
            "_load_historical_control_plane_dependencies",
        }
        for node in ast.walk(direct_tree))

    print(
        "atlas_fr_receipt_backed_subject_import_boundary_test: " +
        str(len(reached)) + " initialization-local modules exclude every "
        "broad predecessor for both reusable and direct roots; category-"
        "release and control-plane predecessors remain behind their two "
        "explicit historical loaders")


if __name__ == "__main__":
    main()
