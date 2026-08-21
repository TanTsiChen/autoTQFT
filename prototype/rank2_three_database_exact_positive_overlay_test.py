#!/usr/bin/env python3
"""Focused/adversarial controls for the sparse rank-2 exact-positive overlay."""

from __future__ import annotations

import ast
import copy
import inspect
import pickle

import canonical_identity as CI
import external_a1_exact_presentation_theorem_match as THEOREM
import external_a1_exact_presentation_theorem_match_test as THEOREM_TEST
import rank2_three_database_exact_positive_overlay as OVERLAY


def _must_reject(action, label):
    try:
        action()
    except (OVERLAY.Rank2ThreeDatabaseExactPositiveOverlayRejected,
            OVERLAY.Rank2ThreeDatabaseExactPositiveOverlayUnavailable):
        return
    raise AssertionError("sparse exact-positive overlay accepted " + label)


def _remint(document):
    document["overlay_id"] = OVERLAY._result_id(document["body"])
    return document


def _candidate(theorem_result):
    braided_identity = theorem_result["body"]["validated_a1_handoff"][
        "endpoint"]["braided_mathematical_category_identity"]
    semantic = CI.mint_identity(
        "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2", "SP",
        braided_identity["payload"]["complete_scalar_sp2_payload"])
    assert semantic["id"] == OVERLAY._TARGET_SP2_ID
    occurrences = []
    for ordinal in range(1, 10):
        subject = (
            copy.deepcopy(semantic) if ordinal == 3 else
            {"id": "non-target-semantic-subject-%d" % ordinal})
        body = {"semantic_subject": subject}
        if ordinal == 3:
            body.update({
                "kernel": {"semantic_subject": copy.deepcopy(subject)},
                "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
                "one_presentation_orbit_identity_established": True,
            })
        occurrences.append({
            "survivor_locator": {
                "ring_id": "synthetic-ring-%d" % ordinal,
                "survivor_ordinal": ordinal,
            },
            "survivor_identity_result": {
                "result_id": "synthetic-survivor-result-%d" % ordinal,
                "body": body,
            },
        })
    return {
        "schema": "causal-discovery-bounded-rank2-pilot-result@v1-candidate",
        "result_id": "synthetic-bounded-rank2-result",
        "body": {"identity_occurrences": occurrences},
    }


def _group(label, disposition, reference_ordinal):
    group_id = "typed-reference-action-group-sha256:" + OVERLAY._sha256(
        ("synthetic-" + label).encode("utf-8"))
    return {
        "schema": "typed-reference-action-group@v1-candidate",
        "group_id": group_id,
        "body": {
            "candidate_occurrence_ordinals": [2, 3, 4, 5],
            "reference_occurrence_ordinals": [reference_ordinal],
            "occurrence_pair_count": 4,
            "disposition": disposition,
            "exact_positive_allowed": False,
            "necessary_exclusion_established": False,
        },
    }


def _dossier(candidate, scope):
    candidate_raw = OVERLAY._canonical_bytes(candidate)
    scope_raw = OVERLAY._canonical_bytes(scope)
    return {
        "schema": "rank2-three-database-action-dossier@v1-candidate",
        "dossier_id": "synthetic-rank2-three-database-action-dossier",
        "body": {
            "candidate_result": OVERLAY._artifact_reference(
                candidate, candidate_raw, "result_id"),
            "reference_scope": OVERLAY._artifact_reference(
                scope, scope_raw, "scope_id"),
            "coverage": {
                "candidate_occurrence_count": 9,
                "reference_occurrence_count": 3848,
                "cartesian_occurrence_pair_count": 34632,
                "every_candidate_reference_occurrence_accounted_exactly_once":
                    True,
                "occurrence_multiplicity_preserved": True,
                "expanded_occurrence_pairs_materialized": False,
                "disposition_occurrence_pair_counts": copy.deepcopy(
                    OVERLAY._BASE_COUNTS),
            },
            "rank_mismatch_receipts": [],
            "complete_n_fibre_receipts": [],
            "typed_unresolved_action_groups": [
                _group(
                    "ghy", "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N",
                    2917),
                _group(
                    "kac", "UNRESOLVED_KAC_REFERENCE_ROLE", 3447),
            ],
        },
    }


def _fixture():
    scope = THEOREM_TEST._scope_document()
    a1_result, artifacts = THEOREM_TEST._a1_fixture()
    theorem_result = THEOREM._nonproduction_apply_validated_documents(
        scope, a1_result, artifacts,
        _test_token=THEOREM._NONPRODUCTION_INJECTED_TEST_SEAM)
    candidate = _candidate(theorem_result)
    dossier = _dossier(candidate, scope)
    return dossier, candidate, scope, theorem_result


def main():
    dossier, candidate, scope, theorem_result = _fixture()
    control = OVERLAY._nonproduction_overlay_from_documents(
        dossier, candidate, scope, theorem_result,
        _test_token=OVERLAY._NONPRODUCTION_INJECTED_TEST_SEAM)
    assert OVERLAY.validate_result(control) == control
    body = control["body"]

    assert body["sparse_pair_override_count"] == 2
    assert body["cartesian_occurrence_pair_count"] == 34632
    assert body["unmodified_occurrence_pair_count"] == 34630
    assert body["base_disposition_occurrence_pair_counts"] == (
        OVERLAY._BASE_COUNTS)
    assert body["overlay_disposition_occurrence_pair_counts"] == {
        **OVERLAY._BASE_COUNTS,
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N": 66,
        "UNRESOLVED_KAC_REFERENCE_ROLE": 3833,
        "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM": 2,
    }
    assert [(row["candidate_occurrence_ordinal"],
             row["reference_occurrence_ordinal"], row["source_id"])
            for row in body["sparse_pair_overrides"]] == [
        (3, 2917, "gannon_hoehn"),
        (3, 3447, "kac"),
    ]
    assert [row["prior_disposition"]
            for row in body["sparse_pair_overrides"]] == [
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N",
        "UNRESOLVED_KAC_REFERENCE_ROLE",
    ]
    assert all(row["overlay_disposition"] ==
               "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"
               for row in body["sparse_pair_overrides"])
    assert all(row["common_mode_group"] == "kac-derived-a1-level-1"
               for row in body["sparse_pair_overrides"])
    assert body["independent_scientific_corroboration_count"] == 0
    assert body["candidate_occurrence_three_database_fold"] == {
        "candidate_occurrence_ordinal": 3,
        "anyonwiki": "UNRESOLVED_NO_EXACT_PRESENTATION_MATCH_IN_THIS_OVERLAY",
        "gannon_hoehn": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
        "kac": "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM",
        "three_database_unmatched": False,
        "scope_is_one_candidate_occurrence_only": True,
    }
    assert body["execution_topology"] == {
        "base_action_dossier_exact_reopen_count": 1,
        "candidate_result_exact_reopen_count": 1,
        "reference_scope_exact_reopen_count": 1,
        "sealed_theorem_execution_validation_count": 1,
        "complete_n_fibre_replay_count": 0,
        "candidate_c4_execution_count": 0,
        "candidate_c5_execution_count": 0,
        "candidate_julia_sp2_execution_count": 0,
        "candidate_sp2_algebra_execution_count": 0,
        "expanded_cartesian_pairs_materialized": False,
        "telemetry_verdict_authority": False,
    }
    assert all(body[field] is False
               for field in OVERLAY._SERIALIZED_FALSE_AUTHORITIES)
    assert body["claim_boundaries"]["candidate_selected_by_rank_or_n"] is False
    assert body["claim_boundaries"][
        "reference_selected_by_handwritten_ordinal"] is False
    assert body["claim_boundaries"][
        "two_source_occurrences_are_common_mode"] is True
    assert body["claim_boundaries"][
        "three_database_unmatched_for_candidate_occurrence"] is False

    scope_rows = scope["body"]["reference_occurrences"]
    for row in body["sparse_pair_overrides"]:
        source = scope_rows[row["reference_occurrence_ordinal"]]
        assert row["source_occurrence_canonical_sha256"] == OVERLAY._sha256(
            OVERLAY._canonical_bytes(source))
        pair_core = {
            key: row[key] for key in (
                "candidate_occurrence_ordinal",
                "candidate_semantic_subject_id",
                "reference_occurrence_ordinal", "source_id", "record_id",
                "source_locator", "prior_disposition",
                "overlay_disposition", "common_mode_group")
        }
        assert row["pair_id"] == OVERLAY._pair_id(pair_core)

    _must_reject(
        lambda: OVERLAY._nonproduction_overlay_from_documents(
            dossier, candidate, scope, theorem_result),
        "an unguarded synthetic route")
    _must_reject(
        lambda: OVERLAY.validate_execution(control),
        "serialized control as a process-local execution")
    _must_reject(
        lambda: OVERLAY.Rank2ThreeDatabaseExactPositiveOverlayExecution(
            "dossier", "candidate", "scope", (b"d", b"c", b"s"),
            object(), control, repo=OVERLAY.REPO),
        "a directly constructed execution")

    coordinated_authority = copy.deepcopy(control)
    for field in OVERLAY._SERIALIZED_FALSE_AUTHORITIES:
        coordinated_authority["body"][field] = True
    coordinated_authority["body"]["activation"] = "production"
    coordinated_authority["body"]["authority"] = OVERLAY.CAPABILITY_AUTHORITY
    _must_reject(
        lambda: OVERLAY.validate_result(_remint(coordinated_authority)),
        "a coordinated serialized authority remint")

    for moved_ordinal in (2, 4, 5):
        moved_candidate = copy.deepcopy(candidate)
        moved_candidate["body"]["identity_occurrences"][2], moved_candidate[
            "body"]["identity_occurrences"][moved_ordinal - 1] = (
                moved_candidate["body"]["identity_occurrences"][
                    moved_ordinal - 1],
                moved_candidate["body"]["identity_occurrences"][2])
        moved_candidate["body"]["identity_occurrences"][moved_ordinal - 1][
            "survivor_locator"]["survivor_ordinal"] = moved_ordinal
        _must_reject(
            lambda moved=moved_candidate: (
                OVERLAY._nonproduction_overlay_from_documents(
                    _dossier(moved, scope), moved, scope, theorem_result,
                    _test_token=
                        OVERLAY._NONPRODUCTION_INJECTED_TEST_SEAM)),
            "an ordinal-selected candidate after its semantic identity moved "
            "to occurrence %d" % moved_ordinal)

    reverse_candidate = copy.deepcopy(candidate)
    reverse_body = reverse_candidate["body"]["identity_occurrences"][2][
        "survivor_identity_result"]["body"]
    positive_semantic = reverse_body["semantic_subject"]
    reverse_payload = copy.deepcopy(positive_semantic["payload"])
    reverse_joint = CI.loads_exact_json(
        reverse_payload["canonical_joint_fr_orbit_signature"])
    assert reverse_joint["invariant_vector"][1]["root_index"] == 2
    reverse_joint["invariant_vector"][1]["root_index"] = 1
    reverse_payload["canonical_joint_fr_orbit_signature"] = (
        CI.canonical_json(reverse_joint))
    reverse_semantic = CI.mint_identity(
        positive_semantic["domain"], positive_semantic["namespace"],
        reverse_payload)
    assert reverse_semantic["id"] != OVERLAY._TARGET_SP2_ID
    assert reverse_semantic["payload"]["based_ring_identity"] == (
        positive_semantic["payload"]["based_ring_identity"])
    assert reverse_semantic["payload"]["canonical_f_orbit_signature"] == (
        positive_semantic["payload"]["canonical_f_orbit_signature"])
    reverse_body["semantic_subject"] = copy.deepcopy(reverse_semantic)
    reverse_body["kernel"]["semantic_subject"] = copy.deepcopy(
        reverse_semantic)
    _must_reject(
        lambda: OVERLAY._nonproduction_overlay_from_documents(
            _dossier(reverse_candidate, scope), reverse_candidate, scope,
            theorem_result,
            _test_token=OVERLAY._NONPRODUCTION_INJECTED_TEST_SEAM),
        "the reverse joint-F/R SP2 payload as the positive-chirality target")

    changed_receipt = copy.deepcopy(theorem_result)
    changed_receipt["body"]["match_receipts"][0]["source_occurrence"][
        "reference_role"] = "coordinated-but-not-the-frozen-row"
    _must_reject(
        lambda: OVERLAY._nonproduction_overlay_from_documents(
            dossier, candidate, scope, changed_receipt,
            _test_token=OVERLAY._NONPRODUCTION_INJECTED_TEST_SEAM),
        "a handwritten reference coordinate without the exact scope row")

    duplicated_group = copy.deepcopy(dossier)
    duplicated_group["body"]["typed_unresolved_action_groups"].append(
        copy.deepcopy(duplicated_group["body"][
            "typed_unresolved_action_groups"][0]))
    _must_reject(
        lambda: OVERLAY._nonproduction_overlay_from_documents(
            duplicated_group, candidate, scope, theorem_result,
            _test_token=OVERLAY._NONPRODUCTION_INJECTED_TEST_SEAM),
        "a pair covered by two base factorized groups")

    changed_count = copy.deepcopy(control)
    changed_count["body"]["unmodified_occurrence_pair_count"] = True
    _must_reject(
        lambda: OVERLAY.validate_result(_remint(changed_count)),
        "a boolean occurrence-pair count")

    changed_pair = copy.deepcopy(control)
    changed_pair["body"]["sparse_pair_overrides"][0][
        "reference_occurrence_ordinal"] = 3447
    pair = changed_pair["body"]["sparse_pair_overrides"][0]
    pair_core = {
        key: pair[key] for key in (
            "candidate_occurrence_ordinal", "candidate_semantic_subject_id",
            "reference_occurrence_ordinal", "source_id", "record_id",
            "source_locator", "prior_disposition", "overlay_disposition",
            "common_mode_group")
    }
    pair["pair_id"] = OVERLAY._pair_id(pair_core)
    _must_reject(
        lambda: OVERLAY.validate_result(_remint(changed_pair)),
        "a self-consistently reminted source/ordinal splice")

    _must_reject(
        lambda: OVERLAY.apply_sparse_exact_positive_overlay(
            base_dossier_path="not-entered-dossier",
            candidate_result_path="not-entered-candidate",
            reference_scope_path="not-entered-scope",
            theorem_execution=object(), repo=OVERLAY.REPO),
        "a nonproduction theorem object on the public route")

    calls = []
    original_validate = THEOREM.validate_execution
    THEOREM.validate_execution = lambda value: calls.append(value)
    try:
        _must_reject(
            lambda: OVERLAY.apply_sparse_exact_positive_overlay(
                base_dossier_path="not-entered-dossier",
                candidate_result_path="not-entered-candidate",
                reference_scope_path="not-entered-scope",
                theorem_execution=object(), repo=OVERLAY.REPO),
            "a replaced theorem validator")
        assert calls == []
    finally:
        THEOREM.validate_execution = original_validate

    original_authority = THEOREM.AUTHORITY
    THEOREM.AUTHORITY = "replaced-theorem-authority"
    try:
        _must_reject(
            lambda: OVERLAY.apply_sparse_exact_positive_overlay(
                base_dossier_path="not-entered-dossier",
                candidate_result_path="not-entered-candidate",
                reference_scope_path="not-entered-scope",
                theorem_execution=object(), repo=OVERLAY.REPO),
            "a replaced theorem authority surface")
    finally:
        THEOREM.AUTHORITY = original_authority

    assert "_test_token" not in inspect.signature(
        OVERLAY.apply_sparse_exact_positive_overlay).parameters
    assert "_test_token" not in inspect.signature(
        OVERLAY.validate_execution).parameters
    source = inspect.getsource(OVERLAY)
    imported = {
        alias.name
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        node.module
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    assert not any(name.startswith(
        ("solver_verifier_rank2_three_database_action_executor",
         "solver_verifier_complete_unit_fixing_fibre",
         "causal_discovery_bounded_rank2_pilot"))
                   for name in imported)
    roundtrip = pickle.loads(pickle.dumps(control))
    assert OVERLAY.validate_result(roundtrip) == control
    assert all(roundtrip["body"][field] is False
               for field in OVERLAY._SERIALIZED_FALSE_AUTHORITIES)

    print("rank2_three_database_exact_positive_overlay_test: PASS")


if __name__ == "__main__":
    main()
