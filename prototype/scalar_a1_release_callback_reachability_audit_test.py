"""Adversarial controls for conservative callback call reachability."""

import ast
import copy

import scalar_a1_release_callback_reachability_audit as AUDIT


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    guarded_source = (
        "def validate(reference, resolver=None):\n"
        "    if resolver is None:\n"
        "        return reference\n"
        "    return resolver(reference)\n")
    guarded = ast.parse(guarded_source).body[0]
    guarded_parents = {
        child: parent
        for parent in ast.walk(guarded)
        for child in ast.iter_child_nodes(parent)}
    guarded_call = next(
        node for node in ast.walk(guarded)
        if isinstance(node, ast.Call) and
        isinstance(node.func, ast.Name) and node.func.id == "resolver")
    assert AUDIT._none_return_guard_line(
        guarded, "resolver", guarded_call, guarded_parents) == 2
    assert AUDIT._call_parameter_exact_none_mode(
        ast.parse("validate(reference)").body[0].value,
        guarded, "resolver") == "default_none"
    assert AUDIT._call_parameter_exact_none_mode(
        ast.parse("validate(reference, None)").body[0].value,
        guarded, "resolver") == "explicit_none"
    assert AUDIT._call_parameter_exact_none_mode(
        ast.parse("validate(reference, resolver=other)").body[0].value,
        guarded, "resolver") is None
    assert AUDIT._call_parameter_exact_none_mode(
        ast.parse("validate(*arguments)").body[0].value,
        guarded, "resolver") is None
    for unsafe_source in (
            "def validate(reference, resolver=None):\n"
            "    if resolver == None:\n"
            "        return reference\n"
            "    return resolver(reference)\n",
            "def validate(reference, resolver=None):\n"
            "    if resolver is None:\n"
            "        pass\n"
            "    return resolver(reference)\n",
            "def validate(reference, resolver=None):\n"
            "    if resolver is None:\n"
            "        return reference\n"
            "    resolver = replacement\n"
            "    return resolver(reference)\n"):
        unsafe = ast.parse(unsafe_source).body[0]
        unsafe_parents = {
            child: parent
            for parent in ast.walk(unsafe)
            for child in ast.iter_child_nodes(parent)}
        unsafe_call = next(
            node for node in ast.walk(unsafe)
            if isinstance(node, ast.Call) and
            isinstance(node.func, ast.Name) and node.func.id == "resolver")
        assert AUDIT._none_return_guard_line(
            unsafe, "resolver", unsafe_call, unsafe_parents) is None

    plain_dataclass = ast.parse(
        "@dataclass(frozen=True)\n"
        "class Record:\n"
        "    value: str\n"
        "    def read(self):\n"
        "        return self.value\n").body[0]
    dataclass_syntax = {
        "imports": {"dataclass": ("symbol", "dataclasses", "dataclass")},
        "top_assignments": set(),
        "top_functions": {},
        "top_classes": {"Record": plain_dataclass},
    }
    assert AUDIT._plain_frozen_dataclass_constructor(
        plain_dataclass, dataclass_syntax) is True
    shadowed_dataclass_syntax = copy.deepcopy(dataclass_syntax)
    shadowed_dataclass_syntax["top_assignments"].add("dataclass")
    assert AUDIT._plain_frozen_dataclass_constructor(
        plain_dataclass, shadowed_dataclass_syntax) is False
    wrong_import_syntax = copy.deepcopy(dataclass_syntax)
    wrong_import_syntax["imports"]["dataclass"] = (
        "symbol", "unreviewed_helpers", "dataclass")
    assert AUDIT._plain_frozen_dataclass_constructor(
        plain_dataclass, wrong_import_syntax) is False
    for source in (
            "@dataclass\nclass Record:\n    value: str\n",
            "@dataclass(frozen=True)\nclass Record(Base):\n    value: str\n",
            "@dataclass(frozen=True)\nclass Record:\n"
            "    value: str = field(default_factory=str)\n",
            "@dataclass(frozen=True)\nclass Record:\n"
            "    value: str\n    def __post_init__(self):\n        pass\n"):
        assert AUDIT._plain_frozen_dataclass_constructor(
            ast.parse(source).body[0], dataclass_syntax) is False

    runtime_syntax = {"control": {"imports": {
        "MappingProxyType": ("symbol", "types", "MappingProxyType"),
        "re": ("module", "re"),
    }}}
    assert AUDIT._exact_module_runtime_object(
        "control", (ast.parse("{}").body[0].value,), "items",
        runtime_syntax) == "dict"
    assert AUDIT._exact_module_runtime_object(
        "control", (ast.parse("MappingProxyType({})").body[0].value,),
        "get", runtime_syntax) == "mappingproxy"
    assert AUDIT._exact_module_runtime_object(
        "control", (ast.parse("re.compile('x')").body[0].value,),
        "fullmatch", runtime_syntax) == "regex-pattern"
    assert AUDIT._exact_module_runtime_object(
        "control", (ast.parse("MappingProxyType(source)").body[0].value,),
        "items", runtime_syntax) is None
    assert AUDIT._exact_module_runtime_object(
        "control", (ast.parse("re.compile(pattern)").body[0].value,),
        "fullmatch", runtime_syntax) is None
    assert AUDIT._exact_module_runtime_object(
        "control", (ast.parse("{}").body[0].value,), "pop",
        runtime_syntax) is None

    document = AUDIT.expected_document()
    AUDIT.validate_document(document)
    body = document["body"]
    graph = body["conservative_direct_call_graph"]

    assert graph["callback_seed_function_count"] == 105
    assert graph["direct_profile_compiler_seed_function_count"] == 1
    assert graph["total_execution_seed_function_count"] == 106
    assert graph["direct_profile_compiler_seed_functions"] == [{
        "module": "scalar_a1_release_direct_profile_registry",
        "first_line": 195,
        "seed_slots": ["direct-profile-compiler-entrypoint"],
    }]
    assert graph["reachable_function_count"] == 911
    assert graph["resolved_call_edge_count"] == 1883
    assert graph["resolved_runtime_leaf_call_count"] == 1245
    assert graph["unresolved_call_site_count"] == 2740
    assert graph["context_guarded_parameter_dispatch_count"] == 1
    assert graph["reachable_source_module_count"] == 77
    assert graph["interesting_execution_call_count"] == 109
    assert graph["fixed_path_context_count"] == 975
    assert graph["interprocedural_fixed_file_read_count"] == 112
    assert graph["fixed_callable_context_count"] == 935
    assert graph["context_bound_callable_edge_count"] == 13
    assert graph["inline_lambda_edge_count"] == 0
    assert graph["reachable_fixed_path_collection_count"] == 2
    assert graph["direct_static_call_resolution_complete"] is False
    assert graph["unresolved_dispatch_proves_nonreachability"] is False
    assert graph["function_body_calls_only"] is True
    assert graph[
        "unresolved_dispatch_syntactic_classification_complete"] is True
    assert graph["definition_time_initialization_graph_complete"] is False
    assert {
        classification: sum(
            row["classification"] == classification
            for row in graph["resolved_runtime_leaf_calls"])
        for classification in {
            row["classification"]
            for row in graph["resolved_runtime_leaf_calls"]}
    } == {
        "python_builtin_exception_runtime_leaf": 526,
        "repository_exact_module_object_runtime_leaf": 46,
        "repository_plain_dataclass_generated_constructor_runtime_leaf": 21,
        "repository_plain_value_error_runtime_leaf": 652,
    }
    assert {
        row["classification"]: row["count"]
        for row in graph["unresolved_dispatch_class_counts"]
    } == {
        "external_python_module_or_symbol_dispatch_unresolved": 318,
        "local_value_receiver_dispatch_unresolved": 457,
        "module_bound_object_dispatch_unresolved": 1,
        "parameter_receiver_method_dispatch_unresolved": 193,
        "python_builtin_or_runtime_protocol_dispatch_unresolved": 1549,
        "repository_local_class_construction_dispatch_unresolved": 1,
        "returned_value_receiver_dispatch_unresolved": 221,
    }
    guarded_dispatch = graph["context_guarded_parameter_dispatches"][0]
    assert guarded_dispatch["caller_module"] == "kb_identity_v2"
    assert guarded_dispatch["caller_first_line"] == 1062
    assert guarded_dispatch["call_line"] == 1083
    assert guarded_dispatch["callable_parameter"] == "resolver"
    assert guarded_dispatch["none_return_guard_line"] == 1079
    assert guarded_dispatch["positive_incoming_call_count"] == 2
    assert {
        (row["caller_module"], row["parameter_binding"])
        for row in guarded_dispatch["positive_incoming_calls"]
    } == {
        ("atlas_fr_context_subject", "default_none"),
        ("atlas_record_engine", "default_none"),
    }
    assert guarded_dispatch[
        "positive_resolved_context_nonexecution_established"] is True
    assert guarded_dispatch["global_nonreachability_established"] is False
    assert guarded_dispatch[
        "upstream_unresolved_dispatch_may_invalidate_global_claim"] is True
    assert graph[
        "context_guard_nonexecution_proves_global_nonreachability"] is False
    same_line_isinstance = [
        row for row in graph["unresolved_call_sites"]
        if row["caller_module"] == "atlas_f_primary_artifact" and
        row["caller_first_line"] == 126 and row["call_line"] == 127 and
        row["call_expression"] == "isinstance"]
    assert [row["call_column"] for row in same_line_isinstance] == [11, 42]
    assert len({
        (row["caller_module"], row["caller_first_line"], row["call_line"],
         row["call_column"], row["call_expression"], row["classification"])
        for row in graph["unresolved_call_sites"]
    }) == graph["unresolved_call_site_count"]

    fixed = body["fixed_reachable_file_reads"]
    assert fixed["path_count"] == len(fixed["paths"]) == 101
    assert fixed["previously_unclassified_path_count"] == len(
        fixed["previously_unclassified_paths"]) == 36
    assert {
        "prototype/atlas_support_record_v1.py",
        "prototype/atlas_successor_admission_v3.py",
        "prototype/scalar_a1_release_profile_callback_binding_v1_candidate.json",
        "prototype/scalar_a1_release_profile_registry_v1_candidate.json",
        "prototype/schemas/identity_domain_registry_artifact_v19_candidate.schema.json",
        "prototype/schemas/scientific_category_v2_release_origin_support_v1_candidate.schema.json",
        "prototype/identity_domain_registry_artifact_v19_candidate.json",
    } <= set(fixed["previously_unclassified_paths"])

    vocabulary = body["reachable_fixed_path_name_vocabulary"]
    assert vocabulary["path_count"] == len(vocabulary["paths"]) == 86
    assert vocabulary["previously_unclassified_path_count"] == len(
        vocabulary[
            "previously_unclassified_paths_without_fixed_file_read_evidence"
        ]) == 12
    assert vocabulary["target_file_byte_influence_established"] is False
    assert {
        "prototype/complete_envelope_a1_differential.py",
        "prototype/solver_verifier_cr1_fresh_replay.py",
        "prototype/schemas/atlas_runtime_contract_v2_candidate.schema.json",
    } <= set(vocabulary[
        "previously_unclassified_paths_without_fixed_file_read_evidence"])

    remaining = set(body["remaining_unclassified_source_references"])
    assert body["remaining_unclassified_source_reference_count"] == (
        len(remaining)) == 20
    assert {
        "prototype/jl/symmetry_a1_s1_generate.jl",
        "prototype/jl/symmetry_a1_s1_replay.jl",
        "prototype/jl/symmetry_a1_s1_spine_identity.jl",
        "prototype/schemas/scalar_a1_release_profile_callback_binding_v1_candidate.schema.json",
    } <= remaining
    assert body["forbidden_broad_bootstrap_modules_reached"] == []
    assert body["callback_execution_influence_closure_complete"] is False
    assert body["dynamic_dispatch_classification_complete"] is False
    assert body["non_python_execution_dependency_closure_complete"] is False
    for field in AUDIT._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "callback reachability audit accepted scientific authority")

    changed = copy.deepcopy(document)
    changed["body"]["conservative_direct_call_graph"][
        "unresolved_call_sites"].pop()
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "callback reachability audit hid an unresolved dispatch")

    changed = copy.deepcopy(document)
    changed["body"]["remaining_unclassified_source_references"].pop()
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "callback reachability audit hid an unclassified source path")

    _expect_rejected(
        lambda: AUDIT.validate_document(document, require_released=True),
        "callback reachability audit acquired released authority")

    print(
        "scalar_a1_release_callback_reachability_audit_test: the direct "
        "compiler plus 105 exact callback definitions conservatively reached "
        "911 functions in 77 modules and proved 36 dependency-table "
        "omissions to be fixed "
        "reachable reads; 12 more old paths are reachable path-name "
        "vocabulary with target-byte influence unestablished; one exact-None "
        "guard proves a callable parameter unexecuted only in the positive "
        "resolved contexts, while 2740 dispatch sites and 20 source paths "
        "remain explicit blockers with zero authority")


if __name__ == "__main__":
    main()
