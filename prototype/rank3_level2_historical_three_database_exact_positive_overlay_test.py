#!/usr/bin/env python3
"""Cheap focused controls for the historical rank-three level-two overlay."""

from __future__ import annotations

import ast
import copy
import hashlib
import inspect

import jsonschema

import canonical_identity as CI
import rank3_level2_historical_three_database_exact_positive_overlay as \
    OVERLAY
import rank3_level2_historical_three_database_exact_positive_overlay_integration \
    as INTEGRATION


def _must_reject(action):
    try:
        action()
    except (
            OVERLAY.Rank3Level2HistoricalOverlayRejected,
            OVERLAY.Rank3Level2HistoricalOverlayDisagreement,
            INTEGRATION.Rank3Level2HistoricalOverlayIntegrationRejected):
        return
    raise AssertionError("malformed historical overlay was accepted")


def _remint(document):
    document["overlay_id"] = OVERLAY._result_id(document["body"])
    return document


def _artifact_reference(pin):
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": pin["artifact_id"],
        "artifact_schema": pin["schema"],
        "media_type": "application/json",
        "byte_count": pin["byte_count"],
        "sha256": pin["sha256"],
    }


def _fixture_body():
    registration = OVERLAY.build_registration()
    candidate_rows = []
    for target in OVERLAY._TARGET_CANDIDATES:
        ordinal = target["candidate_occurrence_ordinal"]
        candidate_rows.append({
            "candidate_occurrence_ordinal": ordinal,
            "survivor_locator": copy.deepcopy(target["survivor_locator"]),
            "survivor_identity_result_id": target[
                "survivor_identity_result_id"],
            "occurrence_canonical_sha256":
                OVERLAY._CANDIDATE_OCCURRENCE_HASHES[ordinal],
            "semantic_subject_id": OVERLAY._TARGET_SP2_ID,
        })
    reference_by_ordinal = {
        row["scope_occurrence_ordinal"]: row
        for row in OVERLAY._TARGET_REFERENCES}
    candidate_by_ordinal = {
        row["candidate_occurrence_ordinal"]: row
        for row in OVERLAY._TARGET_CANDIDATES}
    overrides = []
    for candidate_ordinal in OVERLAY._TARGET_CANDIDATE_ORDINALS:
        for reference_ordinal in OVERLAY._TARGET_REFERENCE_ORDINALS:
            candidate = candidate_by_ordinal[candidate_ordinal]
            reference = reference_by_ordinal[reference_ordinal]
            prior = {
                "collection": "typed_unresolved_action_groups",
                **copy.deepcopy(
                    OVERLAY._PRIOR_GROUPS[reference["source_id"]]),
            }
            pair_core = {
                "candidate_occurrence_ordinal": candidate_ordinal,
                "candidate_survivor_identity_result_id": candidate[
                    "survivor_identity_result_id"],
                "candidate_sp2_r_identity": OVERLAY._TARGET_SP2_ID,
                "reference_occurrence_ordinal": reference_ordinal,
                "source_id": reference["source_id"],
                "record_id": reference["record_id"],
                "source_locator": reference["source_locator"],
                "prior_disposition": reference[
                    "expected_prior_disposition"],
                "overlay_disposition": (
                    "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"),
                "common_mode_group": OVERLAY._COMMON_MODE_GROUP,
            }
            overrides.append({
                "pair_id": OVERLAY._pair_id(pair_core),
                **pair_core,
                "candidate_occurrence_canonical_sha256":
                    OVERLAY._CANDIDATE_OCCURRENCE_HASHES[
                        candidate_ordinal],
                "reference_occurrence_canonical_sha256":
                    OVERLAY._REFERENCE_OCCURRENCE_HASHES[
                        reference_ordinal],
                "prior_disposition_group": prior,
                "theorem_receipt": {
                    "receipt_ordinal": 0 if reference_ordinal == 2928 else 1,
                    "canonical_sha256": (
                        "a" if reference_ordinal == 2928 else "b") * 64,
                    "approved_decision_id": OVERLAY._APPROVED_DECISION_ID,
                    "approved_theorem_binding_sha256":
                        OVERLAY._APPROVED_THEOREM_BINDING_SHA256,
                },
            })
    return {
        "activation": "nonproduction-historical-overlay-control",
        "authority": OVERLAY.SERIALIZED_AUTHORITY,
        "status": OVERLAY.SERIALIZED_STATUS,
        "implementation": OVERLAY._implementation_binding(OVERLAY.REPO),
        "registration": {
            "schema": OVERLAY.REGISTRATION_SCHEMA,
            "registration_id": registration["registration_id"],
            "canonical_sha256": hashlib.sha256(
                CI.canonical_bytes(registration)).hexdigest(),
        },
        "base_action_dossier": _artifact_reference(
            OVERLAY._EXPECTED_DOSSIER),
        "candidate_result": _artifact_reference(
            OVERLAY._EXPECTED_CANDIDATE),
        "reference_scope": _artifact_reference(OVERLAY._EXPECTED_SCOPE),
        "theorem_application_control": {
            "schema": OVERLAY._PRODUCTION_THEOREM_SCHEMA,
            "result_id": (
                "external-a1-levels-2-4-theorem-match-sha256:" + "c" * 64),
            "canonical_sha256": "d" * 64,
            "sealed_execution_required_for_match_authority": True,
            "matched_level": 2,
            "source_receipt_count": 2,
        },
        "candidate_occurrences": candidate_rows,
        "target_braided_mathematical_category_identity": {
            "id": OVERLAY._TARGET_BRAIDED_ID,
            "canonical_sha256": "e" * 64,
        },
        "sparse_pair_overrides": overrides,
        "sparse_pair_override_count": 4,
        "common_mode_group": OVERLAY._COMMON_MODE_GROUP,
        "independent_scientific_corroboration_count": 0,
        "base_disposition_occurrence_pair_counts": copy.deepcopy(
            OVERLAY._BASE_COUNTS),
        "overlay_disposition_occurrence_pair_counts": copy.deepcopy(
            OVERLAY._OVERLAY_COUNTS),
        "cartesian_occurrence_pair_count": 119288,
        "unmodified_occurrence_pair_count": 119284,
        "candidate_occurrence_three_database_folds": [{
            "candidate_occurrence_ordinal": ordinal,
            "anyonwiki": (
                "UNRESOLVED_NO_EXACT_PRESENTATION_MATCH_IN_THIS_OVERLAY"),
            "gannon_hoehn": (
                "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"),
            "kac": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
            "three_database_unmatched": False,
        } for ordinal in OVERLAY._TARGET_CANDIDATE_ORDINALS],
        "execution_topology": {
            "base_action_dossier_exact_read_count": 1,
            "candidate_result_exact_read_count": 1,
            "reference_scope_overlay_exact_read_count": 1,
            "sealed_theorem_execution_validation_count": 1,
            "sealed_theorem_causal_parent_replay_count": 1,
            "historical_action_dossier_structural_validation_count": 1,
            "historical_action_executor_execution_count": 0,
            "historical_action_full_durable_replay_count": 0,
            "complete_n_fibre_replay_count": 0,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
            "candidate_sp2_algebra_execution_count": 0,
            "expanded_cartesian_pairs_materialized": False,
            "telemetry_verdict_authority": False,
        },
        "claim_boundaries": {
            "match_equivalence_notion": (
                "braided fusion category equivalence under "
                "equivalence@v1-joint-fr-gauge@2"),
            "candidate_selected_by_rank_or_n": False,
            "reference_selected_by_handwritten_ordinal": False,
            "two_source_occurrences_are_common_mode": True,
            "ribbon_or_umtc_match_claimed": False,
            "three_database_unmatched_for_target_occurrences": False,
            "other_candidate_occurrences_disposed": False,
            "novelty_or_admission_side_effect": False,
            "theorem_validation_replays_its_scope_and_a1_parents": True,
        },
        **{field: False for field in OVERLAY._FALSE_AUTHORITIES},
    }


class _PathPoison:
    def __init__(self):
        self.entered = 0

    def __fspath__(self):
        self.entered += 1
        raise AssertionError("scientific path was inspected")


def main() -> None:
    registration = OVERLAY.load_registration()
    body = registration["body"]
    assert registration == OVERLAY.build_registration()
    assert body["status"] == OVERLAY.REGISTRATION_STATUS
    assert body["registration_claim_boundaries"] == {
        "dossier_post_run_audit_status": "ACCEPTED_P0_0_P1_0",
        "dossier_post_run_audit_exact_bytes": True,
        "theorem_execution_present": False,
        "candidate_or_scope_reopened": False,
        "overlay_executed": False,
    }
    assert body["historical_action_dossier"] == OVERLAY._EXPECTED_DOSSIER
    assert body["candidate_occurrence_ordinals"] == [3, 8]
    assert body["reference_occurrence_ordinals"] == [2928, 3458]
    assert body["cartesian_occurrence_pair_count"] == 119288
    assert body["exact_positive_pair_count"] == 4
    assert body["unmodified_occurrence_pair_count"] == 119284
    assert body["real_overlay_run_status"] == "UNRUN"
    assert not any(body["authority_boundaries"].values())

    schema = CI.loads_exact_json(
        OVERLAY.SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)

    control = OVERLAY._nonproduction_control_from_body(
        _fixture_body(),
        _test_token=OVERLAY._NONPRODUCTION_INJECTED_TEST_SEAM)
    assert OVERLAY.validate_result(control) == control
    result_body = control["body"]
    assert [
        (row["candidate_occurrence_ordinal"],
         row["reference_occurrence_ordinal"])
        for row in result_body["sparse_pair_overrides"]
    ] == [(3, 2928), (3, 3458), (8, 2928), (8, 3458)]
    assert result_body["overlay_disposition_occurrence_pair_counts"][
        "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"] == 4
    assert result_body["overlay_disposition_occurrence_pair_counts"][
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] == 1238
    assert result_body["overlay_disposition_occurrence_pair_counts"][
        "UNRESOLVED_KAC_REFERENCE_ROLE"] == 13204
    assert not any(result_body[field] for field in OVERLAY._FALSE_AUTHORITIES)

    # A coordinated self-hash remint remains only a rejected plain control.
    mutations = (
        lambda changed: changed["body"]["execution_topology"].__setitem__(
            "complete_n_fibre_replay_count", False),
        lambda changed: changed["body"][
            "base_disposition_occurrence_pair_counts"].__setitem__(
                "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N", True),
        lambda changed: changed["body"]["candidate_occurrences"][0].__setitem__(
            "candidate_occurrence_ordinal", 4),
        lambda changed: changed["body"]["sparse_pair_overrides"][0].__setitem__(
            "candidate_sp2_r_identity", "SP2-sha256-" + "0" * 64),
        lambda changed: changed["body"]["sparse_pair_overrides"][0][
            "theorem_receipt"].__setitem__(
                "approved_decision_id", "invented-decision"),
        lambda changed: changed["body"].__setitem__(
            "external_known_match_authority", True),
        lambda changed: changed["body"][
            "candidate_occurrence_three_database_folds"][0].__setitem__(
                "three_database_unmatched", True),
    )
    for mutate in mutations:
        changed = copy.deepcopy(control)
        mutate(changed)
        for row in changed["body"]["sparse_pair_overrides"]:
            pair_core = {key: row[key] for key in (
                "candidate_occurrence_ordinal",
                "candidate_survivor_identity_result_id",
                "candidate_sp2_r_identity", "reference_occurrence_ordinal",
                "source_id", "record_id", "source_locator",
                "prior_disposition", "overlay_disposition",
                "common_mode_group")}
            row["pair_id"] = OVERLAY._pair_id(pair_core)
        _must_reject(lambda changed=_remint(changed):
                     OVERLAY.validate_result(changed))

    _must_reject(lambda: OVERLAY.validate_execution(control))
    _must_reject(lambda: OVERLAY.execution_document(control))
    _must_reject(lambda: OVERLAY.Rank3Level2HistoricalOverlayExecution(
        object(), object(), object(), object(), (), control, OVERLAY.REPO,
        _token=object()))

    # A non-capability request fails before any parent path is inspected.
    poisons = [_PathPoison() for _ in range(3)]
    _must_reject(lambda: OVERLAY.apply_sparse_exact_positive_overlay(
        base_action_dossier_path=poisons[0],
        candidate_result_path=poisons[1],
        reference_scope_path=poisons[2], theorem_execution=object()))
    assert [row.entered for row in poisons] == [0, 0, 0]

    # Direct, captured-alias, and coordinated public-core replacements all
    # fail before the forged implementation is entered.
    original_apply = OVERLAY._apply_core
    original_apply_alias = OVERLAY._PRODUCTION_APPLY_CORE
    entered = []

    def forged_apply(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("forged apply entered")

    try:
        for mode in ("direct", "alias", "dual"):
            OVERLAY._apply_core = (
                forged_apply if mode in ("direct", "dual") else
                original_apply)
            OVERLAY._PRODUCTION_APPLY_CORE = (
                forged_apply if mode in ("alias", "dual") else
                original_apply_alias)
            _must_reject(lambda: OVERLAY.apply_sparse_exact_positive_overlay(
                base_action_dossier_path=object(),
                candidate_result_path=object(),
                reference_scope_path=object(), theorem_execution=object()))
            assert entered == []
    finally:
        OVERLAY._apply_core = original_apply
        OVERLAY._PRODUCTION_APPLY_CORE = original_apply_alias

    original_guard = OVERLAY._require_production_callpoints
    original_guard_alias = OVERLAY._PRODUCTION_GUARD

    def no_guard():
        entered.append(True)

    try:
        for mode in ("direct", "alias", "dual"):
            OVERLAY._require_production_callpoints = (
                no_guard if mode in ("direct", "dual") else original_guard)
            OVERLAY._PRODUCTION_GUARD = (
                no_guard if mode in ("alias", "dual") else
                original_guard_alias)
            _must_reject(lambda: OVERLAY.validate_result(control))
            assert entered == []
    finally:
        OVERLAY._require_production_callpoints = original_guard
        OVERLAY._PRODUCTION_GUARD = original_guard_alias

    def check_external_binding(owner, attribute, alias_name):
        original = getattr(owner, attribute)
        original_alias = getattr(OVERLAY, alias_name)

        def forged(*_args, **_kwargs):
            entered.append((attribute, True))
            return None

        try:
            for mode in ("direct", "alias", "dual"):
                setattr(
                    owner, attribute,
                    forged if mode in ("direct", "dual") else original)
                setattr(
                    OVERLAY, alias_name,
                    forged if mode in ("alias", "dual") else original_alias)
                # Probe the guard itself: a wrong theorem-capability type must
                # not hide a coordinated external-binding bypass.
                _must_reject(OVERLAY._require_production_callpoints)
                assert entered == []
        finally:
            setattr(owner, attribute, original)
            setattr(OVERLAY, alias_name, original_alias)

    for owner, attribute, alias_name in (
            (OVERLAY.THEOREM, "validate_execution",
             "_PRODUCTION_THEOREM_VALIDATE"),
            (OVERLAY.THEOREM, "validate_result",
             "_PRODUCTION_THEOREM_VALIDATE_RESULT"),
            (OVERLAY.ACTION, "_require_production_callpoints",
             "_PRODUCTION_ACTION_GUARD"),
            (OVERLAY.DESIGN, "_require_production_callpoints",
             "_PRODUCTION_DESIGN_GUARD"),
            (OVERLAY.CI, "validate_identity",
             "_PRODUCTION_VALIDATE_IDENTITY")):
        check_external_binding(owner, attribute, alias_name)

    # The default-unrun integration has no serialization seam for theorem
    # authority and independently closes over the overlay public surfaces.
    parsed = INTEGRATION._argument_parser().parse_args([
        "--base-action-dossier", "/not-opened/dossier.json",
        "--candidate-result", "/not-opened/candidate.json",
        "--reference-scope", "/not-opened/scope.json",
        "--run-real-rank3-level2-historical-overlay",
    ])
    assert parsed.run_real_rank3_level2_historical_overlay is True
    try:
        INTEGRATION.main([
            "--base-action-dossier", "/not-opened/dossier.json",
            "--candidate-result", "/not-opened/candidate.json",
            "--reference-scope", "/not-opened/scope.json",
            "--run-real-rank3-level2-historical-overlay",
        ])
    except INTEGRATION.Rank3Level2HistoricalOverlayIntegrationUnavailable:
        pass
    else:
        raise AssertionError("default-unrun integration became active")

    integration_apply = INTEGRATION._PRODUCTION_APPLY
    overlay_apply = OVERLAY.apply_sparse_exact_positive_overlay
    try:
        for mode in ("direct", "alias", "dual"):
            OVERLAY.apply_sparse_exact_positive_overlay = (
                forged_apply if mode in ("direct", "dual") else overlay_apply)
            INTEGRATION._PRODUCTION_APPLY = (
                forged_apply if mode in ("alias", "dual") else
                integration_apply)
            _must_reject(lambda: INTEGRATION.run_integration(
                base_action_dossier_path=object(),
                candidate_result_path=object(),
                reference_scope_path=object(), theorem_execution=object()))
            assert entered == []
    finally:
        OVERLAY.apply_sparse_exact_positive_overlay = overlay_apply
        INTEGRATION._PRODUCTION_APPLY = integration_apply

    source = inspect.getsource(OVERLAY)
    tree = ast.parse(source)
    forbidden_attributes = {
        "run_registered_action", "run", "validate_dossier",
        "enumerate_complete_unit_fixing_fibre",
        "replay_complete_unit_fixing_fibre", "resolve_braided_survivor_identity",
        "resolve_braided_survivor_identity_batch",
    }
    assert not any(
        isinstance(node, ast.Call) and
        isinstance(node.func, ast.Attribute) and
        node.func.attr in forbidden_attributes
        for node in ast.walk(tree))
    production_source = inspect.getsource(OVERLAY._production_projection_core)
    assert "_theorem_level_two_control" not in production_source
    assert production_source.count("_PRODUCTION_THEOREM_LEVEL_TWO(") == 1
    assert "_PRODUCTION_ACTION_BASE_PROJECTION" not in production_source

    print(
        "rank3_level2_historical_three_database_exact_positive_overlay_test: "
        "PASS")


if __name__ == "__main__":
    main()
