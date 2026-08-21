#!/usr/bin/env python3
"""Cheap structural controls for the unrun real C7-to-overlay harness."""

from __future__ import annotations

import ast
import contextlib
import inspect
import io
import os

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


def main():
    help_text = CONNECTED._argument_parser().format_help()
    assert "--run-real-connected-overlay" in help_text
    assert "--reference-scope" in help_text
    assert "--base-action-dossier" in help_text
    assert "--candidate-result" in help_text
    assert CONNECTED.REFERENCE_SCOPE_ENV in help_text
    assert CONNECTED.BASE_ACTION_DOSSIER_ENV in help_text
    assert CONNECTED.CANDIDATE_RESULT_ENV in help_text

    parsed = CONNECTED._argument_parser().parse_args([
        "--run-real-connected-overlay",
        "--reference-scope", "/nonexecuted/reference-scope.json",
        "--base-action-dossier", "/nonexecuted/action-dossier.json",
        "--candidate-result", "/nonexecuted/candidate-result.json",
    ])
    assert parsed.run_real_connected_overlay is True
    assert parsed.reference_scope.endswith("reference-scope.json")
    assert parsed.base_action_dossier.endswith("action-dossier.json")
    assert parsed.candidate_result.endswith("candidate-result.json")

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

    entered = []
    original_supervise = CONNECTED.ATTEMPT.supervise_a1_member
    CONNECTED.ATTEMPT.supervise_a1_member = (
        lambda *_args, **_kwargs: entered.append(True))
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                CONNECTED.main([
                    "--reference-scope", "/nonexecuted/reference-scope.json",
                    "--base-action-dossier",
                    "/nonexecuted/action-dossier.json",
                    "--candidate-result", "/nonexecuted/candidate-result.json",
                ])
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError(
                    "connected real harness ran without its explicit flag")
    finally:
        CONNECTED.ATTEMPT.supervise_a1_member = original_supervise
    assert entered == []

    source = inspect.getsource(CONNECTED)
    tree = ast.parse(source)
    theorem_calls = _attribute_calls(
        tree, "THEOREM_MATCH", "apply_exact_presentation_theorem")
    overlay_calls = _attribute_calls(
        tree, "EXACT_POSITIVE_OVERLAY",
        "apply_sparse_exact_positive_overlay")
    overlay_validation_calls = _attribute_calls(
        tree, "EXACT_POSITIVE_OVERLAY", "validate_execution")
    overlay_control_validation_calls = _attribute_calls(
        tree, "EXACT_POSITIVE_OVERLAY", "validate_result")
    assert len(theorem_calls) == 1
    assert len(overlay_calls) == 1
    assert len(overlay_validation_calls) == 1
    assert len(overlay_control_validation_calls) == 1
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

    assert source.index("theorem_execution =") < source.index(
        "EXACT_POSITIVE_OVERLAY.apply_sparse_exact_positive_overlay(")
    assert source.index(
        "environment = _source_blind_construction_environment()") < (
            source.index("ATTEMPT.supervise_a1_member("))
    assert "_nonproduction" not in source
    assert "34632" in source and "34630" in source
    for scientific_boundary in (
            "exact_positive_match_count == 2",
            "candidate_occurrence_ordinal\": 3",
            "three_database_unmatched is False",
            "complete_n_fibre_replay_count\": 0",
            "candidate_c4_execution_count\": 0",
            "candidate_c5_execution_count\": 0",
            "candidate_julia_sp2_execution_count\": 0"):
        assert scientific_boundary in source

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
