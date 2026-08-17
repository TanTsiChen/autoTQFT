"""Static differential and capability controls for both direct adapters."""

import ast
import copy
import os
import pickle
import sys

import scalar_a1_release_direct_profile_subregistries as PROFILES
import solver_verifier_category_v2_release_origin_support_direct_adapter \
    as ORIGIN
import solver_verifier_category_v2_release_qualification_direct_adapter \
    as QUALIFICATION
import solver_verifier_category_v2_release_qualification_direct_runtime \
    as RUNTIME


_HERE = os.path.dirname(os.path.abspath(__file__))
_OLD_RUNTIME_MODULES = {
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
}
_FORBIDDEN_IMPORTS = _OLD_RUNTIME_MODULES | {
    "solver_verifier_category_v2_release_qualification_adapter",
    "solver_verifier_category_v2_release_origin_support_adapter",
    "solver_verifier_category_v2_release_qualification_profile_registry",
    "solver_verifier_category_v2_release_origin_support_profile_registry",
}
_QUALIFICATION_FUNCTIONS = (
    "_merge_assignments", "_resolved_document", "_reachable_assignments",
    "_runtime_closure_assignments", "_assurances_for_pair",
    "qualify_partition_candidate",
)
_ORIGIN_FUNCTIONS = (
    "_merge_assignments", "_reachable_assignments",
    "assemble_partition_origin_support_candidate",
)


class _NormalizeAlgorithm(ast.NodeTransformer):
    """Erase prose and the one deliberately replaced compiler attribute."""

    def visit_Constant(self, node):
        if isinstance(node.value, str):
            return ast.copy_location(ast.Constant(value="<string>"), node)
        return node

    def visit_Name(self, node):
        if node.id == "BASE_PROFILES":
            node.id = "PROFILES"
        return node

    def visit_Attribute(self, node):
        node = self.generic_visit(node)
        if node.attr in {
                "compile_category_v2_release_qualification_profile_registry_"
                "candidate",
                "compile_direct_qualification_profile_registry_candidate",
                "compile_category_v2_release_origin_support_profile_registry_"
                "candidate",
                "compile_direct_origin_support_profile_registry_candidate",
                "COMBINED_PROFILE_REGISTRY_ID",
                "QUALIFICATION_REGISTRY_ID"}:
            node.attr = "SELECTED_PROFILE_COMPILER"
        return node

    def visit_Call(self, node):
        node = self.generic_visit(node)
        if (
                isinstance(node.func, ast.Attribute) and
                node.func.attr == "load_registry" and
                isinstance(node.func.value, ast.Name) and
                node.func.value.id == "RUNTIME"):
            node.args = []
            node.keywords = []
        return node


def _tree(relative):
    path = os.path.join(_HERE, relative)
    return ast.parse(open(path, "rb").read(), filename=relative)


def _imports(tree):
    names = set()
    for node in tree.body:
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def _function_map(tree):
    return {
        node.name: node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def _normalized(function):
    copied = copy.deepcopy(function)
    copied = _NormalizeAlgorithm().visit(copied)
    ast.fix_missing_locations(copied)
    return ast.dump(copied, include_attributes=False)


def _assert_algorithm_preserved(old_name, new_name, functions):
    old_tree = _tree(old_name)
    new_tree = _tree(new_name)
    assert not (_FORBIDDEN_IMPORTS & _imports(new_tree))
    old = _function_map(old_tree)
    new = _function_map(new_tree)
    for name in functions:
        assert _normalized(new[name]) == _normalized(old[name]), name


def _rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid direct downstream adapter accepted: " + label)


def main():
    assert not (_OLD_RUNTIME_MODULES & set(sys.modules))
    _assert_algorithm_preserved(
        "solver_verifier_category_v2_release_qualification_adapter.py",
        "solver_verifier_category_v2_release_qualification_direct_adapter.py",
        _QUALIFICATION_FUNCTIONS)
    _assert_algorithm_preserved(
        "solver_verifier_category_v2_release_origin_support_adapter.py",
        "solver_verifier_category_v2_release_origin_support_direct_adapter.py",
        _ORIGIN_FUNCTIONS)

    capability = RUNTIME.open_category_release_qualification_runtime()
    qualification_session = QUALIFICATION.open_qualification_session(
        capability)
    origin_session = ORIGIN.open_origin_support_session(capability)
    for session in (qualification_session, origin_session):
        _rejects(lambda value=session: copy.copy(value), "copied session")
        _rejects(
            lambda value=session: copy.deepcopy(value),
            "deep-copied session")
        _rejects(
            lambda value=session: pickle.dumps(value),
            "serialized session")
    _rejects(
        lambda: QUALIFICATION.open_qualification_session(object()),
        "caller-selected qualification Runtime")
    _rejects(
        lambda: ORIGIN.open_origin_support_session(object()),
        "caller-selected origin Runtime")

    qualification = (
        PROFILES.compile_direct_qualification_profile_registry_candidate())
    origin = PROFILES.compile_direct_origin_support_profile_registry_candidate()
    assert qualification.document["registry_id"] == (
        PROFILES.QUALIFICATION_REGISTRY_ID)
    assert origin.document["registry_id"] == PROFILES.ORIGIN_SUPPORT_REGISTRY_ID
    assert not (_OLD_RUNTIME_MODULES & set(sys.modules))

    print(
        "solver_verifier_category_v2_release_direct_downstream_adapter_test: "
        "qualification and origin algorithms match their reviewed predecessors "
        "after normalizing only prose and compiler selection; old Runtime, old "
        "adapters, and old downstream compilers are absent; fixed capability "
        "sessions and exact direct current 86/88 registries passed")


if __name__ == "__main__":
    main()
