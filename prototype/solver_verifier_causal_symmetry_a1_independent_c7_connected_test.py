#!/usr/bin/env python3
"""Cheap structural controls for the unrun real C7-to-overlay harness."""

from __future__ import annotations

import ast
import contextlib
import inspect
import io
import os
import sys

import solver_verifier_causal_symmetry_a1_independent_c7_integration_test as CONNECTED


def _attribute_calls(tree, owner, name):
    return [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and
        isinstance(node.func, ast.Attribute) and
        node.func.attr == name and
        isinstance(node.func.value, ast.Name) and
        node.func.value.id == owner
    ]


def _name_calls(tree, name):
    return [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and
        isinstance(node.func, ast.Name) and node.func.id == name
    ]


def main():
    help_text = CONNECTED._argument_parser().format_help()
    compact_help = "".join(help_text.split())
    assert "--run-real-connected-overlay" in help_text
    assert "--reference-scope" in help_text
    assert "--base-action-dossier" in help_text
    assert "--candidate-result" in help_text
    assert "--historical-base-action-dossier" in help_text
    assert "--historical-candidate-result" in help_text
    assert "--historical-reference-scope" in help_text
    assert CONNECTED.REFERENCE_SCOPE_ENV in help_text
    assert CONNECTED.BASE_ACTION_DOSSIER_ENV in help_text
    assert CONNECTED.CANDIDATE_RESULT_ENV in help_text
    assert CONNECTED.HISTORICAL_ACTION_DOSSIER_ENV in compact_help
    assert CONNECTED.HISTORICAL_CANDIDATE_RESULT_ENV in compact_help
    assert CONNECTED.HISTORICAL_REFERENCE_SCOPE_ENV in compact_help

    parsed = CONNECTED._argument_parser().parse_args([
        "--run-real-connected-overlay",
        "--reference-scope", "/nonexecuted/reference-scope.json",
        "--base-action-dossier", "/nonexecuted/action-dossier.json",
        "--candidate-result", "/nonexecuted/candidate-result.json",
        "--historical-base-action-dossier",
        "/nonexecuted/historical-action-dossier.json",
        "--historical-candidate-result",
        "/nonexecuted/historical-candidate-result.json",
        "--historical-reference-scope",
        "/nonexecuted/historical-reference-scope.json",
    ])
    assert parsed.run_real_connected_overlay is True
    assert parsed.reference_scope.endswith("reference-scope.json")
    assert parsed.base_action_dossier.endswith("action-dossier.json")
    assert parsed.candidate_result.endswith("candidate-result.json")
    assert parsed.historical_base_action_dossier.endswith(
        "historical-action-dossier.json")
    assert parsed.historical_candidate_result.endswith(
        "historical-candidate-result.json")
    assert parsed.historical_reference_scope.endswith(
        "historical-reference-scope.json")

    saved = {
        variable: os.environ.get(variable)
        for variable in CONNECTED.INPUT_PATH_ENVIRONMENTS}
    try:
        for variable in CONNECTED.INPUT_PATH_ENVIRONMENTS:
            os.environ[variable] = "/must-not-enter-source-blind-construction"
        environment = CONNECTED._source_blind_construction_environment()
    finally:
        for variable, value in saved.items():
            if value is None:
                os.environ.pop(variable, None)
            else:
                os.environ[variable] = value
    assert all(variable not in environment
               for variable in CONNECTED.INPUT_PATH_ENVIRONMENTS)
    assert environment["AUTOTQFT_EXTERNAL_DB_ROOT"] == (
        "/forbidden/external-root")
    assert environment["ANYONWIKI_DIR"] == "/forbidden/anyonwiki"
    assert environment["GANNONHOEHN_DIR"] == "/forbidden/gannon-hoehn"
    assert environment["KAC_ARCHIVE"] == "/forbidden/kac-archive"
    assert environment["KAC_BIN"] == "/forbidden/kac-bin"
    assert environment["KAC_SOURCE_CAPTURE"] == "/forbidden/kac-source"
    assert environment["KAC_VALIDATION_DERIVED"] == "/forbidden/kac-derived"
    assert environment["KB_DIR"] == "/forbidden/prior-product"

    forbidden_codes = CONNECTED._post_c7_forbidden_call_codes()
    assert len(forbidden_codes) == 16
    assert set(forbidden_codes.values()) == {
        "historical action execution",
        "historical action execution core",
        "historical action durable validation",
        "historical action durable validation core",
        "complete-N fibre enumeration",
        "complete-N fibre validation",
        "complete-N fibre durable replay",
        "independent complete-N reconstruction",
        "independent complete-N validation",
        "Julia singleton SP2 kernel",
        "Julia batch SP2 kernel",
        "Python SP2 kernel validation",
        "singleton survivor identity",
        "batch survivor identity",
        "immediate survivor identity validation",
        "immediate batch survivor identity validation",
    }

    with contextlib.redirect_stderr(io.StringIO()):
        try:
            CONNECTED.main([
                "--reference-scope", "/nonexecuted/reference-scope.json",
                "--base-action-dossier", "/nonexecuted/action-dossier.json",
                "--candidate-result", "/nonexecuted/candidate-result.json",
                "--historical-base-action-dossier",
                "/nonexecuted/historical-action-dossier.json",
                "--historical-candidate-result",
                "/nonexecuted/historical-candidate-result.json",
                "--historical-reference-scope",
                "/nonexecuted/historical-reference-scope.json",
            ])
        except SystemExit as exc:
            assert exc.code == 2
        else:
            raise AssertionError(
                "connected real harness ran without its explicit flag")

    real_arguments = [
        "--run-real-connected-overlay",
        "--reference-scope", "/not-opened/reference-scope.json",
        "--base-action-dossier", "/not-opened/action-dossier.json",
        "--candidate-result", "/not-opened/candidate-result.json",
        "--historical-base-action-dossier",
        "/not-opened/historical-action-dossier.json",
        "--historical-candidate-result",
        "/not-opened/historical-candidate-result.json",
        "--historical-reference-scope",
        "/not-opened/historical-reference-scope.json",
    ]
    construction_code = CONNECTED._PRODUCTION_ATTEMPT_SUPERVISE.__code__

    def invoke_rejected(label, public=None):
        construction_entered = []
        previous_profile = sys.getprofile()

        def profile(frame, event, argument):
            if event == "call" and frame.f_code is construction_code:
                construction_entered.append(label)
                raise AssertionError("construction entered after " + label)
            if previous_profile is not None:
                previous_profile(frame, event, argument)

        sys.setprofile(profile)
        try:
            try:
                (CONNECTED.main if public is None else public)(real_arguments)
            except CONNECTED.ConnectedC7OverlayIntegrationRejected:
                pass
            else:
                raise AssertionError("connected harness accepted " + label)
        finally:
            sys.setprofile(previous_profile)
        assert construction_entered == []

    forged_entered = []

    def forged(*_args, **_kwargs):
        forged_entered.append(True)
        raise AssertionError("forged connected callpoint entered")

    def check_external_binding(owner, attribute, alias_name):
        original = getattr(owner, attribute)
        original_alias = getattr(CONNECTED, alias_name)
        try:
            for mode in ("direct", "alias", "dual"):
                setattr(
                    owner, attribute,
                    forged if mode in ("direct", "dual") else original)
                setattr(
                    CONNECTED, alias_name,
                    forged if mode in ("alias", "dual") else original_alias)
                invoke_rejected(
                    "%s %s replacement" % (attribute, mode))
                assert forged_entered == []
        finally:
            setattr(owner, attribute, original)
            setattr(CONNECTED, alias_name, original_alias)

    for owner, attribute, alias_name in (
            (CONNECTED.THEOREM_MATCH, "apply_exact_presentation_theorem",
             "_PRODUCTION_LEVEL1_THEOREM_APPLY"),
            (CONNECTED.THEOREM_MATCH, "validate_execution",
             "_PRODUCTION_LEVEL1_THEOREM_VALIDATE"),
            (CONNECTED.THEOREM_MATCH, "_require_production_callpoints",
             "_PRODUCTION_LEVEL1_THEOREM_GUARD"),
            (CONNECTED.EXACT_POSITIVE_OVERLAY,
             "apply_sparse_exact_positive_overlay",
             "_PRODUCTION_RANK2_OVERLAY_APPLY"),
            (CONNECTED.EXACT_POSITIVE_OVERLAY, "validate_execution",
             "_PRODUCTION_RANK2_OVERLAY_VALIDATE_EXECUTION"),
            (CONNECTED.EXACT_POSITIVE_OVERLAY, "validate_result",
             "_PRODUCTION_RANK2_OVERLAY_VALIDATE_RESULT"),
            (CONNECTED.EXACT_POSITIVE_OVERLAY,
             "_require_production_callpoints",
             "_PRODUCTION_RANK2_OVERLAY_GUARD"),
            (CONNECTED.LEVELS_THEOREM_MATCH,
             "apply_exact_presentation_theorem",
             "_PRODUCTION_LEVELS_THEOREM_APPLY"),
            (CONNECTED.LEVELS_THEOREM_MATCH, "validate_execution",
             "_PRODUCTION_LEVELS_THEOREM_VALIDATE"),
            (CONNECTED.LEVELS_THEOREM_MATCH,
             "_require_production_callpoints",
             "_PRODUCTION_LEVELS_THEOREM_GUARD"),
            (CONNECTED.HISTORICAL_OVERLAY,
             "apply_sparse_exact_positive_overlay",
             "_PRODUCTION_HISTORICAL_OVERLAY_APPLY"),
            (CONNECTED.HISTORICAL_OVERLAY, "validate_execution",
             "_PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_EXECUTION"),
            (CONNECTED.HISTORICAL_OVERLAY, "execution_document",
             "_PRODUCTION_HISTORICAL_OVERLAY_DOCUMENT"),
            (CONNECTED.HISTORICAL_OVERLAY, "validate_result",
             "_PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_RESULT"),
            (CONNECTED.HISTORICAL_OVERLAY,
             "_require_production_callpoints",
             "_PRODUCTION_HISTORICAL_OVERLAY_GUARD")):
        check_external_binding(owner, attribute, alias_name)

    original_forbidden = CONNECTED.HISTORICAL_ACTION.run
    original_forbidden_alias = CONNECTED._PRODUCTION_FORBIDDEN_CALLPOINTS
    changed_forbidden_alias = tuple(
        (label, forged if label == "historical action execution" else value)
        for label, value in original_forbidden_alias)
    try:
        for mode in ("direct", "alias", "dual"):
            CONNECTED.HISTORICAL_ACTION.run = (
                forged if mode in ("direct", "dual") else original_forbidden)
            CONNECTED._PRODUCTION_FORBIDDEN_CALLPOINTS = (
                changed_forbidden_alias
                if mode in ("alias", "dual") else original_forbidden_alias)
            frozen_codes = CONNECTED._post_c7_forbidden_call_codes()
            assert forged.__code__ not in frozen_codes
            invoke_rejected("forbidden action %s replacement" % mode)
            assert forged_entered == []
    finally:
        CONNECTED.HISTORICAL_ACTION.run = original_forbidden
        CONNECTED._PRODUCTION_FORBIDDEN_CALLPOINTS = original_forbidden_alias

    original_forbidden_codes = CONNECTED._PRODUCTION_FORBIDDEN_CALL_CODES
    changed_forbidden_codes = (
        (forged.__code__, original_forbidden_codes[0][1]),
        *original_forbidden_codes[1:])
    CONNECTED._PRODUCTION_FORBIDDEN_CALL_CODES = changed_forbidden_codes
    try:
        invoke_rejected("forbidden code snapshot replacement")
    finally:
        CONNECTED._PRODUCTION_FORBIDDEN_CALL_CODES = original_forbidden_codes

    original_repo = CONNECTED.REPO
    original_repo_alias = CONNECTED._PRODUCTION_REPOSITORY_ROOT
    foreign_repo = "/not-opened/foreign-connected-repository"
    try:
        for mode in ("direct", "alias", "dual"):
            CONNECTED.REPO = (
                foreign_repo if mode in ("direct", "dual") else original_repo)
            CONNECTED._PRODUCTION_REPOSITORY_ROOT = (
                foreign_repo
                if mode in ("alias", "dual") else original_repo_alias)
            invoke_rejected("repository root %s replacement" % mode)
    finally:
        CONNECTED.REPO = original_repo
        CONNECTED._PRODUCTION_REPOSITORY_ROOT = original_repo_alias

    def check_value_binding(definition_name, alias_name, changed):
        original = getattr(CONNECTED, definition_name)
        original_alias = getattr(CONNECTED, alias_name)
        try:
            for mode in ("direct", "alias", "dual"):
                setattr(
                    CONNECTED, definition_name,
                    changed if mode in ("direct", "dual") else original)
                setattr(
                    CONNECTED, alias_name,
                    changed if mode in ("alias", "dual") else original_alias)
                invoke_rejected(
                    "%s %s replacement" % (definition_name, mode))
        finally:
            setattr(CONNECTED, definition_name, original)
            setattr(CONNECTED, alias_name, original_alias)

    check_value_binding(
        "LEVELS", "_PRODUCTION_LEVELS", (1, 2, 3, 5))
    check_value_binding(
        "FAMILY_RELEASE", "_PRODUCTION_FAMILY_RELEASE",
        "/not-opened/foreign-family-release")
    check_value_binding(
        "INPUT_PATH_ENVIRONMENTS", "_PRODUCTION_INPUT_PATH_ENVIRONMENTS",
        CONNECTED.INPUT_PATH_ENVIRONMENTS[:-1])

    root_module = CONNECTED.LEVELS_THEOREM_MATCH
    original_module_file = root_module.__file__
    original_module_files = CONNECTED._PRODUCTION_MODULE_FILES
    module_index = CONNECTED._CONNECTED_MODULES.index(root_module)
    changed_module_files = list(original_module_files)
    changed_module_files[module_index] = "/not-opened/foreign-module.py"
    changed_module_files = tuple(changed_module_files)
    try:
        for mode in ("direct", "alias", "dual"):
            root_module.__file__ = (
                "/not-opened/foreign-module.py"
                if mode in ("direct", "dual") else original_module_file)
            CONNECTED._PRODUCTION_MODULE_FILES = (
                changed_module_files
                if mode in ("alias", "dual") else original_module_files)
            invoke_rejected("module file root %s replacement" % mode)
    finally:
        root_module.__file__ = original_module_file
        CONNECTED._PRODUCTION_MODULE_FILES = original_module_files

    original_declared_root = root_module.REPO
    original_declared_roots = CONNECTED._PRODUCTION_DECLARED_REPOSITORY_ROOTS
    changed_declared_roots = tuple(
        (module, foreign_repo if module is root_module else root)
        for module, root in original_declared_roots)
    try:
        for mode in ("direct", "alias", "dual"):
            root_module.REPO = (
                foreign_repo
                if mode in ("direct", "dual") else original_declared_root)
            CONNECTED._PRODUCTION_DECLARED_REPOSITORY_ROOTS = (
                changed_declared_roots
                if mode in ("alias", "dual") else original_declared_roots)
            invoke_rejected("declared module root %s replacement" % mode)
    finally:
        root_module.REPO = original_declared_root
        CONNECTED._PRODUCTION_DECLARED_REPOSITORY_ROOTS = (
            original_declared_roots)

    public_main = CONNECTED.main
    original_main_alias = CONNECTED._PRODUCTION_PUBLIC_MAIN
    try:
        for mode in ("direct", "alias", "dual"):
            CONNECTED.main = (
                forged if mode in ("direct", "dual") else public_main)
            CONNECTED._PRODUCTION_PUBLIC_MAIN = (
                forged if mode in ("alias", "dual") else original_main_alias)
            invoke_rejected("public main %s replacement" % mode, public_main)
            assert forged_entered == []
    finally:
        CONNECTED.main = public_main
        CONNECTED._PRODUCTION_PUBLIC_MAIN = original_main_alias

    def check_harness_binding(definition_name, alias_name):
        original = getattr(CONNECTED, definition_name)
        original_alias = getattr(CONNECTED, alias_name)
        try:
            for mode in ("direct", "alias", "dual"):
                setattr(
                    CONNECTED, definition_name,
                    forged if mode in ("direct", "dual") else original)
                setattr(
                    CONNECTED, alias_name,
                    forged if mode in ("alias", "dual") else original_alias)
                invoke_rejected(
                    "%s %s replacement" % (definition_name, mode),
                    public_main)
                assert forged_entered == []
        finally:
            setattr(CONNECTED, definition_name, original)
            setattr(CONNECTED, alias_name, original_alias)

    for definition_name, alias_name in (
            ("_forbidden_category_algebra",
             "_PRODUCTION_FORBIDDEN_CATEGORY_ALGEBRA"),
            ("_forbidden_post_c7_stage",
             "_PRODUCTION_FORBIDDEN_POST_C7_STAGE"),
            ("_post_c7_forbidden_call_codes",
             "_PRODUCTION_POST_C7_FORBIDDEN_CODES"),
            ("_rejects", "_PRODUCTION_REJECTS"),
            ("_argument_parser", "_PRODUCTION_ARGUMENT_PARSER"),
            ("_source_blind_construction_environment",
             "_PRODUCTION_SOURCE_BLIND_ENVIRONMENT"),
            ("_main_core", "_PRODUCTION_MAIN_CORE")):
        check_harness_binding(definition_name, alias_name)

    def noop():
        return None

    original_guard = CONNECTED._require_production_callpoints
    original_guard_alias = CONNECTED._PRODUCTION_GUARD
    try:
        for mode in ("direct", "alias", "dual"):
            CONNECTED._require_production_callpoints = (
                noop if mode in ("direct", "dual") else original_guard)
            CONNECTED._PRODUCTION_GUARD = (
                noop if mode in ("alias", "dual") else original_guard_alias)
            invoke_rejected("no-op guard %s replacement" % mode, public_main)
            assert forged_entered == []
    finally:
        CONNECTED._require_production_callpoints = original_guard
        CONNECTED._PRODUCTION_GUARD = original_guard_alias

    original_guard_core = CONNECTED._require_callpoints_core
    CONNECTED._require_callpoints_core = noop
    try:
        invoke_rejected("no-op guard core", public_main)
    finally:
        CONNECTED._require_callpoints_core = original_guard_core
    assert forged_entered == []

    source = inspect.getsource(CONNECTED)
    tree = ast.parse(source)
    theorem_calls = _name_calls(tree, "_PRODUCTION_LEVEL1_THEOREM_APPLY")
    overlay_calls = _name_calls(tree, "_PRODUCTION_RANK2_OVERLAY_APPLY")
    overlay_validation_calls = _name_calls(
        tree, "_PRODUCTION_RANK2_OVERLAY_VALIDATE_EXECUTION")
    overlay_control_validation_calls = _name_calls(
        tree, "_PRODUCTION_RANK2_OVERLAY_VALIDATE_RESULT")
    levels_theorem_calls = _name_calls(
        tree, "_PRODUCTION_LEVELS_THEOREM_APPLY")
    levels_theorem_validation_calls = _name_calls(
        tree, "_PRODUCTION_LEVELS_THEOREM_VALIDATE")
    historical_overlay_calls = _name_calls(
        tree, "_PRODUCTION_HISTORICAL_OVERLAY_APPLY")
    historical_overlay_validation_calls = _name_calls(
        tree, "_PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_EXECUTION")
    historical_overlay_document_calls = _name_calls(
        tree, "_PRODUCTION_HISTORICAL_OVERLAY_DOCUMENT")
    historical_overlay_control_validation_calls = _name_calls(
        tree, "_PRODUCTION_HISTORICAL_OVERLAY_VALIDATE_RESULT")
    assert len(theorem_calls) == 1
    assert len(overlay_calls) == 1
    assert len(overlay_validation_calls) == 1
    assert len(overlay_control_validation_calls) == 1
    assert len(levels_theorem_calls) == 1
    assert len(levels_theorem_validation_calls) == 1
    assert len(historical_overlay_calls) == 1
    assert len(historical_overlay_validation_calls) == 1
    assert len(historical_overlay_document_calls) == 1
    assert len(historical_overlay_control_validation_calls) == 1
    keywords = {row.arg: row.value for row in overlay_calls[0].keywords}
    assert set(keywords) == {
        "base_dossier_path", "candidate_result_path",
        "reference_scope_path", "theorem_execution", "repo"}
    assert isinstance(keywords["theorem_execution"], ast.Name)
    assert keywords["theorem_execution"].id == "theorem_execution"
    for keyword, attribute in (
            ("base_dossier_path", "base_action_dossier"),
            ("candidate_result_path", "candidate_result"),
            ("reference_scope_path", "reference_scope")):
        value = keywords[keyword]
        assert isinstance(value, ast.Attribute)
        assert isinstance(value.value, ast.Name)
        assert value.value.id == "arguments" and value.attr == attribute

    historical_keywords = {
        row.arg: row.value for row in historical_overlay_calls[0].keywords}
    assert set(historical_keywords) == {
        "base_action_dossier_path", "candidate_result_path",
        "reference_scope_path", "theorem_execution", "repo"}
    assert isinstance(historical_keywords["theorem_execution"], ast.Name)
    assert historical_keywords["theorem_execution"].id == (
        "levels_theorem_execution")
    for keyword, attribute in (
            ("base_action_dossier_path",
             "historical_base_action_dossier"),
            ("candidate_result_path", "historical_candidate_result"),
            ("reference_scope_path", "historical_reference_scope")):
        value = historical_keywords[keyword]
        assert isinstance(value, ast.Attribute)
        assert isinstance(value.value, ast.Name)
        assert value.value.id == "arguments" and value.attr == attribute

    assert source.index("theorem_execution =") < source.index(
        "_PRODUCTION_RANK2_OVERLAY_APPLY(")
    assert source.index("levels_theorem_execution =") < source.index(
        "_PRODUCTION_HISTORICAL_OVERLAY_APPLY(")
    assert source.index("sys.setprofile(forbid_post_c7_call)") < source.index(
        "_PRODUCTION_HANDOFF_COMPILE(")
    assert source.index(
        "_PRODUCTION_HISTORICAL_OVERLAY_APPLY(") < (
            source.index("sys.setprofile(previous_profile)"))
    assert source.index(
        "environment = _PRODUCTION_SOURCE_BLIND_ENVIRONMENT()") < (
            source.index("_PRODUCTION_ATTEMPT_SUPERVISE("))
    assert "_nonproduction" not in source
    assert "34632" in source and "34630" in source
    assert "119288" in source and "119284" in source
    for scientific_boundary in (
            "exact_positive_match_count == 2",
            "candidate_occurrence_ordinal\": 3",
            "three_database_unmatched is False",
            "complete_n_fibre_replay_count\": 0",
            "candidate_c4_execution_count\": 0",
            "candidate_c5_execution_count\": 0",
            "candidate_julia_sp2_execution_count\": 0",
            "historical_overlay_execution.exact_positive_match_count == 4",
            "for row in historical_candidates] == [3, 8]",
            "(3, 2928, \"gannon_hoehn\")",
            "(3, 3458, \"kac\")",
            "(8, 2928, \"gannon_hoehn\")",
            "(8, 3458, \"kac\")",
            "historical_action_executor_execution_count\": 0",
            "historical_action_full_durable_replay_count\": 0",
            "candidate_sp2_algebra_execution_count\": 0",
            "two_source_occurrences_are_common_mode\": True",
            "three_database_unmatched_for_target_occurrences\": False"):
        assert scientific_boundary in source

    assert len(_attribute_calls(tree, "sys", "setprofile")) == 2
    for no_entry_callpoint in (
            "HISTORICAL_ACTION.run",
            "HISTORICAL_ACTION._run_core",
            "HISTORICAL_ACTION.validate_dossier",
            "HISTORICAL_ACTION._validate_dossier_core",
            "FIBRE.enumerate_complete_fibre",
            "FIBRE.validate_result",
            "FIBRE.replay_result",
            "FIBRE.INDEPENDENT.reconstruct",
            "FIBRE.INDEPENDENT.validate_result",
            "SURVIVOR._run_kernel",
            "SURVIVOR._run_kernel_batch",
            "SURVIVOR._validate_kernel",
            "SURVIVOR.resolve_braided_survivor_identity",
            "SURVIVOR.resolve_braided_survivor_identity_batch"):
        assert no_entry_callpoint in source
    forbidden_entry_names = {
        "run", "_run_core", "validate_dossier", "_validate_dossier_core",
        "enumerate_complete_fibre",
        "replay_result", "reconstruct", "_run_kernel", "_run_kernel_batch",
        "_validate_kernel", "resolve_braided_survivor_identity",
        "resolve_braided_survivor_identity_batch",
    }
    assert not any(
        isinstance(node, ast.Call) and
        isinstance(node.func, ast.Attribute) and
        node.func.attr in forbidden_entry_names and
        isinstance(node.func.value, ast.Name) and
        node.func.value.id in {"HISTORICAL_ACTION", "FIBRE", "SURVIVOR"}
        for node in ast.walk(tree))

    imported = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    assert not any(name.startswith(
        ("causal_discovery_bounded_rank2_pilot",
         "solver_verifier_rank2_three_database_action_executor",
         "solver_verifier_complete_unit_fixing_fibre"))
                   for name in imported)

    print(
        "solver_verifier_causal_symmetry_a1_independent_c7_connected_test: "
        "PASS")


if __name__ == "__main__":
    main()
