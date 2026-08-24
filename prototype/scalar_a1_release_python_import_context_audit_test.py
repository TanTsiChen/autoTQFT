"""Adversarial controls for the scalar/A1 Python import-context audit."""

import ast
import copy

import scalar_a1_release_python_import_context_audit as AUDIT


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document = AUDIT.expected_document()
    AUDIT.validate_document(document)
    body = document["body"]

    assert body["all_lexical_import_site_count"] == 728
    assert {
        row["context"]: row["count"]
        for row in body["import_context_counts"]
    } == {
        "not_positively_reached_callable_body": 23,
        "reached_callable_body": 1,
        "unconditional_module_initialization": 704,
    }
    assert body["selected_local_module_count"] == 71
    assert body["selected_local_import_edge_count"] == 334
    assert body["selected_external_import_count"] == 35
    external_calls = body["unresolved_external_python_call_obligations"]
    assert external_calls["call_site_count"] == len(
        external_calls["call_sites"]) == 165
    assert external_calls["lexical_import_association_count"] == len(
        external_calls["lexical_import_associations"]) == 18
    assert external_calls[
        "stdlib_in_audit_interpreter_call_site_count"] == 106
    assert external_calls[
        "nonstdlib_in_audit_interpreter_call_site_count"] == 59
    assert external_calls[
        "every_site_has_repository_nonlocal_lexical_import_association"] is True
    assert external_calls["runtime_target_identity_established"] is False
    assert external_calls[
        "external_environment_byte_closure_complete"] is False
    module_call_counts = {
        row["lexically_imported_module"]: row["call_site_count"]
        for row in external_calls["lexical_import_associations"]
        if row["lexical_import_binding_kind"] == "module"
    }
    assert {
        "jsonschema": 57, "hashlib": 29, "os": 32
    }.items() <= module_call_counts.items()
    assert sum(
        row["call_site_count"]
        for row in external_calls["lexical_import_associations"]
        if row["lexically_imported_module"] == "sympy") == 2
    assert all(
        row["runtime_target_identity_established"] is False and
        row["external_environment_bytes_bound"] is False
        for row in external_calls["call_sites"])
    assert len({
        (row["caller_module"], row["caller_first_line"], row["call_line"],
         row["call_column"], row["call_expression"])
        for row in external_calls["call_sites"]
    }) == external_calls["call_site_count"]
    assert body["unselected_local_function_import_site_count"] == 15
    assert body["relative_import_site_count"] == 0
    assert body["combined_positive_callable_count"] == 607
    assert body["initialization_only_callable_count"] == 7
    initialization = body["module_initialization_execution"]
    assert initialization["selected_module_loading_mode"] == (
        "python_import_not_script_execution")
    assert initialization["module_initialization_call_site_count"] == 410
    assert initialization[
        "script_entrypoint_not_selected_call_site_count"] == 10
    assert initialization[
        "classified_definition_import_or_script_call_site_count"] == 420
    assert initialization["repository_direct_call_site_count"] == 25
    assert initialization["repository_direct_callable_seed_count"] == 9
    assert initialization["reachable_function_count"] == 28
    assert initialization["reachable_source_module_count"] == 6
    assert initialization["fixed_callable_context_count"] == 28
    assert initialization["resolved_call_edge_count"] == 35
    assert initialization["unresolved_context_call_site_count"] == 173
    assert initialization["interesting_execution_call_count"] == 3
    assert initialization["subprocess_call_count"] == 0
    assert initialization["fixed_file_read_path_count"] == 2
    assert initialization["fixed_path_context_count"] == 32

    script = initialization["script_entrypoint_execution"]
    assert script["entrypoint_universe"] == (
        "exact_main_guards_within_selected_local_modules_only")
    assert script["selected_execution"] is False
    assert script["import_initialization_influence"] is False
    assert script["separate_capability"] is True
    assert script["scientific_authority"] is False
    assert script["release_authority"] is False
    assert script["repository_direct_call_site_count"] == 6
    assert script["repository_direct_callable_seed_count"] == 6
    assert script["reachable_function_count"] == 162
    assert script["reachable_source_module_count"] == 13
    assert script["fixed_callable_context_count"] == 162
    assert script["resolved_call_edge_count"] == 283
    assert script["unresolved_context_call_site_count"] == 1079
    assert script["interesting_execution_call_count"] == 30
    assert script["subprocess_call_count"] == 2
    assert script["fixed_file_read_path_count"] == 14
    assert script["fixed_path_context_count"] == 180
    assert script["complete_repository_script_entrypoint_census"] is False
    script_seeds = {
        (row["module"], row["first_line"])
        for row in script["repository_direct_callable_seeds"]}
    assert script_seeds == {
        ("category_l0_canon", 486),
        ("category_l0_release", 524),
        ("discovery_campaign", 464),
        ("discovery_claims", 439),
        ("theory_boundary_gate", 210),
        ("theory_candidate", 276),
    }
    selected_initialization_functions = {
        (row["module"], row["first_line"])
        for row in initialization["reachable_functions"]}
    assert script_seeds.isdisjoint(selected_initialization_functions)

    combined_reads = body["combined_positive_fixed_file_reads"]
    assert combined_reads["path_count"] == len(
        combined_reads["paths"]) == 24
    assert combined_reads["old_registered_projection_omission_count"] == len(
        combined_reads["old_registered_projection_omissions"]) == 6
    assert combined_reads["newly_proved_by_initialization_count"] == len(
        combined_reads["newly_proved_by_initialization"]) == 0
    assert combined_reads[
        "separate_script_entrypoint_fixed_read_path_count"] == len(
            combined_reads[
                "separate_script_entrypoint_fixed_read_paths"]) == 14
    assert combined_reads[
        "separate_script_entrypoint_old_registered_projection_omission_count"
    ] == len(combined_reads[
        "separate_script_entrypoint_old_registered_projection_omissions"
    ]) == 13
    assert combined_reads["residual_path_count"] == len(
        combined_reads[
            "residual_after_fixed_reads_and_reached_path_vocabulary"]) == 23
    assert combined_reads[
        "residual_read_only_by_separate_script_entrypoint_graph_count"] == len(
            combined_reads[
                "residual_read_only_by_separate_script_entrypoint_graph"
            ]) == 13
    assert combined_reads[
        "residual_without_selected_or_script_fixed_read_count"] == len(
            combined_reads[
                "residual_without_selected_or_script_fixed_read"]) == 10
    assert combined_reads["residual_path_role_count"] == len(
        combined_reads["residual_path_roles"]) == 23
    residual_roles = combined_reads["residual_path_roles"]
    residual_paths = {
        row["target_logical_path"] for row in residual_roles
    }
    assert residual_paths == set(combined_reads[
        "residual_after_fixed_reads_and_reached_path_vocabulary"])
    no_selected_or_script_read = {
        "prototype/jl/l0_exhaustion_campaign.jl",
        "prototype/jl/scientific_scalar_category_proposal_driver.jl",
        "prototype/jl/symmetry_a1_s1_generate.jl",
        "prototype/jl/symmetry_a1_s1_replay.jl",
        "prototype/jl/symmetry_a1_s1_spine_identity.jl",
        "prototype/scalar_a1_release_profile_callback_binding_v1_candidate.json",
        "prototype/scalar_a1_release_profile_registry_v1_candidate.json",
        "prototype/schemas/scalar_a1_release_profile_callback_binding_v1_candidate.schema.json",
        "prototype/schemas/scalar_a1_release_current_profile_callback_binding_v1_candidate.schema.json",
        "prototype/schemas/spine_origin_v1_proposal.schema.json",
    }
    assert set(combined_reads[
        "residual_without_selected_or_script_fixed_read"
    ]) == no_selected_or_script_read
    script_only_reads = residual_paths - no_selected_or_script_read
    assert script_only_reads == set(combined_reads[
        "residual_read_only_by_separate_script_entrypoint_graph"])
    assert all(
        row["target_byte_influence_established_by_positive_graph"] is False and
        row["positive_nonreachability_established"] is False
        for row in residual_roles)
    assert {
        row["target_logical_path"] for row in residual_roles
        if row["selected_nonbinding_path_use_count"]
    } == {
        "prototype/schemas/scalar_a1_release_current_profile_callback_binding_v1_candidate.schema.json",
        "rings/category_l0_canon_v1.json",
    }
    assert all(
        row["target_byte_influence_established_by_script_entrypoint_graph"] is
        (row["target_logical_path"] in script_only_reads)
        for row in residual_roles)
    assert all(
        row["script_entrypoint_nonbinding_path_use_count"] > 0
        for row in residual_roles
        if row["target_logical_path"] in script_only_reads)
    assert all(
        row["script_entrypoint_nonbinding_path_use_count"] == 0
        for row in residual_roles
        if row["target_logical_path"] in no_selected_or_script_read)
    assert {
        use["syntactic_role"]
        for row in residual_roles for use in row["path_uses"]
    } == {
        "callable_default_path_name_binding",
        "direct_python_file_access_path_argument",
        "non_python_command_path_argument",
        "other_call_path_argument",
        "path_name_load",
    }
    assert {
        "kb/registry/profiles.json",
        "prototype/discovery_claim_registry.json",
        "prototype/schemas/category_l0_canon_v1.schema.json",
        "rings/category_l0_multfree_ranks_1_7_release_v1.json",
    } <= script_only_reads
    assert {
        row["top_level_package"]
        for row in body["selected_external_imports"]
        if not row["stdlib_in_audit_interpreter"]
    } == {"jsonschema", "sympy"}
    selected_modules = {
        row["module"] for row in body["selected_local_module_sources"]}
    assert {
        "atlas_balanced_primary_artifact",
        "atlas_compatible_unitary_primary_artifact",
        "atlas_pivotal_primary_artifact",
        "scalar_refinement_artifact",
    }.isdisjoint(selected_modules)
    assert body["conditional_selected_imports_included"] is True
    assert body["unreached_function_import_proves_nonreachability"] is False
    assert body["definition_time_call_graph_complete"] is False
    assert body["data_driven_dynamic_import_closure_complete"] is False
    assert body["external_python_environment_byte_closure_complete"] is False
    assert body["python_execution_influence_closure_complete"] is False
    for field in AUDIT._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    changed = copy.deepcopy(document)
    changed["body"]["all_lexical_import_sites"].pop()
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "Python import audit accepted a hidden lexical import")

    changed = copy.deepcopy(document)
    changed["body"]["unresolved_external_python_call_obligations"][
        "call_sites"].pop()
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "Python import audit accepted a hidden unresolved external call")

    changed = copy.deepcopy(document)
    changed["body"]["release_authority"] = True
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "Python import audit accepted release authority")

    _expect_rejected(
        lambda: AUDIT.validate_document(document, require_released=True),
        "Python import audit acquired released authority")

    equal_guard = ast.parse(
        'if __name__ == "__main__":\n    pass\n').body[0].test
    reverse_equal_guard = ast.parse(
        'if "__main__" == __name__:\n    pass\n').body[0].test
    unequal_guard = ast.parse(
        'if __name__ != "__main__":\n    pass\n').body[0].test
    unrelated_guard = ast.parse('if enabled:\n    pass\n').body[0].test
    assert AUDIT._main_guard_truth_during_import(equal_guard) is False
    assert AUDIT._main_guard_truth_during_import(reverse_equal_guard) is False
    assert AUDIT._main_guard_truth_during_import(unequal_guard) is True
    assert AUDIT._main_guard_truth_during_import(unrelated_guard) is None

    print(
        "scalar_a1_release_python_import_context_audit_test: 728 lexical "
        "imports were separated into 704 module-initialization, one reached-"
        "callable, and 23 not-positively-reached-callable sites; the positive "
        "local projection contains 71 modules and 334 edges; 410 selected "
        "module/definition-time calls add seven positive functions, while ten "
        "calls beneath exact main guards form a separate six-entrypoint "
        "capability. The selected graph proves no additional old-table reads; "
        "13 residual paths are script-only reads and ten more lack either "
        "selected or script-read proof, with no nonreachability inference. "
        "All 165 unresolved external calls retain exact lexical import "
        "associations while runtime target identity and environment bytes "
        "remain open. Dynamic, external-byte, and non-Python closure stay "
        "false")


if __name__ == "__main__":
    main()
