#!/usr/bin/env python3
"""Focused/adversarial controls for the A1 levels 2--4 application."""

import copy

import canonical_identity as CI
import external_a1_levels_2_4_exact_presentation_bridge_decision as DECISION
import external_a1_levels_2_4_exact_presentation_theorem_match as MATCH
import solver_verifier_causal_symmetry_a1_verified_category_adapter as A1
import solver_verifier_causal_symmetry_a1_verified_category_adapter_test as A1_TEST
import solver_verifier_three_database_reference_scope as SCOPE
import solver_verifier_three_database_reference_scope_test as SCOPE_TEST


_TARGET_LOCATORS = {
    ("gannon_hoehn", "gannon_hoehn:listed-record:kmA1_2"): "kmA1_2",
    ("kac", "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:2"):
        "A1_2",
    ("gannon_hoehn", "gannon_hoehn:listed-record:kmA1_3"): "kmA1_3",
    ("kac", "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:3"):
        "A1_3",
    ("gannon_hoehn", "gannon_hoehn:listed-record:kmA1_4"): "kmA1_4",
    ("kac", "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:4"):
        "A1_4",
}


def _must_reject(action, label):
    try:
        action()
    except (MATCH.ExternalA1LevelsTwoThroughFourTheoremMatchRejected,
            MATCH.ExternalA1LevelsTwoThroughFourTheoremMatchUnavailable):
        return
    raise AssertionError("A1 levels 2--4 theorem application accepted " + label)


def _remint(document):
    document["result_id"] = MATCH._result_id(document["body"])
    return document


def _mutated(document, mutation):
    changed = copy.deepcopy(document)
    mutation(changed["body"])
    return _remint(changed)


def _scope_document(*, exact_target_locators=True):
    projection = SCOPE_TEST._projection()
    targets = (
        _TARGET_LOCATORS if exact_target_locators else
        {key: "not-the-approved-coordinate" for key in _TARGET_LOCATORS})
    projection["locator_by_key"].update(targets)
    core = projection["selection"]["body"]["selection_core"]
    for membership_projection in core["membership_projections"]:
        source_id = membership_projection["body"]["source_id"]
        for row in membership_projection["body"]["record_memberships"]:
            key = (source_id, row["record_id"])
            if key in targets:
                row["source_locator"] = targets[key]
        projection_id = SCOPE.UNION._membership_projection_id(
            membership_projection["body"])
        membership_projection["membership_projection_id"] = projection_id
        for row in membership_projection["body"]["record_memberships"]:
            projection["membership_by_key"][(source_id, row["record_id"])] = (
                projection_id)
    for row in core["record_identities"]:
        row["membership_projection_id"] = projection["membership_by_key"][
            (row["source_id"], row["record_id"])]
    selection = projection["selection"]
    selection["selection_id"] = SCOPE.UNION._selection_core_id(core)
    selection["envelope_id"] = SCOPE.UNION._envelope_id(
        selection["selection_id"], selection["body"])
    SCOPE.UNION.validate_selection_envelope(selection)
    return SCOPE._nonproduction_document_from_projection(
        projection, _token=SCOPE._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)


def _a1_fixture():
    source, store = A1_TEST._source_fixture()
    result, generated = A1._compile_validated_source(
        source, store.__getitem__, _test_token=A1._SYNTHETIC_TEST_TOKEN)
    return result, {
        artifact_id: raw for artifact_id, (raw, _schema) in generated.items()}


def main():
    scope_document = _scope_document()
    a1_result, artifacts = _a1_fixture()
    result = MATCH._nonproduction_apply_validated_documents(
        scope_document, a1_result, artifacts,
        _test_token=MATCH._NONPRODUCTION_INJECTED_TEST_SEAM)
    assert MATCH.validate_result(result) == result
    body = result["body"]

    assert body["status"] == MATCH.CONTROL_STATUS
    assert body["production_capabilities_consumed"] is False
    assert all(body[field] is False for field in MATCH._MATCH_AUTHORITIES)
    assert all(body[field] is False for field in MATCH._FALSE_AUTHORITIES)
    assert body["candidate_occurrence_joined"] is False
    assert body["candidate_dossier_reference"] is None
    assert body["candidate_join_p0_successor"] == (
        "CONTENT_BOUND_CANDIDATE_OCCURRENCE_JOIN_REQUIRED")

    endpoints = body["validated_a1_handoff"]["endpoints"]
    assert [(row["level"], row["rank"], row["q_repository"])
            for row in endpoints] == [
        (2, 3, "exp(+pi*i/4)"),
        (3, 4, "exp(+pi*i/5)"),
        (4, 5, "exp(+pi*i/6)"),
    ]
    assert [row["source_sp2_r_identity"]["id"] for row in endpoints] == [
        row["expected_internal_sp2_r_identity"]
        for row in DECISION._LEVEL_TABLE
    ]
    assert [row["braided_mathematical_category_identity"]["id"]
            for row in endpoints] == [
        row["expected_internal_braided_category_identity"]
        for row in DECISION._LEVEL_TABLE
    ]
    assert [row["complete_n_f_r_sha256"] for row in endpoints] == [
        row["expected_internal_complete_n_f_r_sha256"]
        for row in DECISION._LEVEL_TABLE
    ]
    assert all(row["level_1_crosspath_support"] is None for row in endpoints)
    assert all(row["positive_chirality"] is True for row in endpoints)
    assert all(row["reverse_or_conjugate_braiding_matched"] is False
               for row in endpoints)

    receipts = body["match_receipts"]
    assert [(row["level"], row["source_occurrence"]["source_id"],
             row["source_occurrence"]["source_locator"],
             row["source_occurrence"]["occurrence_ordinal"])
            for row in receipts] == [
        (2, "gannon_hoehn", "kmA1_2", 2928),
        (2, "kac", "A1_2", 3458),
        (3, "gannon_hoehn", "kmA1_3", 2939),
        (3, "kac", "A1_3", 3469),
        (4, "gannon_hoehn", "kmA1_4", 2941),
        (4, "kac", "A1_4", 3471),
    ]
    assert all(row["independent_scientific_corroboration"] is False
               for row in receipts)
    assert [row["common_mode_group"] for row in receipts] == [
        "kac-derived-a1-level-2", "kac-derived-a1-level-2",
        "kac-derived-a1-level-3", "kac-derived-a1-level-3",
        "kac-derived-a1-level-4", "kac-derived-a1-level-4",
    ]
    endpoint_by_level = {row["level"]: row for row in endpoints}
    assert all(
        row["target_braided_mathematical_category_identity"] ==
            endpoint_by_level[row["level"]][
                "braided_mathematical_category_identity"]
        for row in receipts)
    assert body["topology"] == {
        "frozen_scope_reopen_or_focused_validation_count": 1,
        "a1_handoff_validation_or_focused_result_validation_count": 1,
        "theorem_application_receipt_count": 6,
        "post_handoff_candidate_c4_execution_count": 0,
        "post_handoff_candidate_c5_execution_count": 0,
        "post_handoff_candidate_julia_sp2_execution_count": 0,
        "post_handoff_a1_construction_execution_count": 0,
    }

    _must_reject(
        lambda: MATCH._nonproduction_apply_validated_documents(
            scope_document, a1_result, artifacts),
        "a public synthetic seam")
    _must_reject(
        lambda: MATCH._build_body(
            scope_document, a1_result, artifacts.__getitem__,
            DECISION.build_decision_candidate()),
        "production assembly without route capability")
    _must_reject(
        lambda: MATCH._target_occurrences(
            _scope_document(exact_target_locators=False),
            DECISION.build_decision_candidate()),
        "locator-only source substitution")

    wrong_ordinal_scope = copy.deepcopy(scope_document)
    target = next(
        row for row in wrong_ordinal_scope["body"]["reference_occurrences"]
        if row["record_id"] == "gannon_hoehn:listed-record:kmA1_2")
    target["occurrence_ordinal"] = 2929
    _must_reject(
        lambda: MATCH._target_occurrences(
            wrong_ordinal_scope, DECISION.build_decision_candidate()),
        "wrong global source occurrence ordinal")

    changed_a1 = copy.deepcopy(a1_result)
    changed_a1["body"]["members"][1]["source_c6_member"] = copy.deepcopy(
        a1_result["body"]["members"][2]["source_c6_member"])
    changed_a1["result_id"] = A1._content_id(changed_a1["body"])
    _must_reject(
        lambda: MATCH._build_body(
            scope_document, changed_a1, artifacts.__getitem__,
            DECISION.build_decision_candidate(),
            _factory_token=MATCH._NONPRODUCTION_INJECTED_TEST_SEAM),
        "a cross-level C6/member splice")

    level_two = endpoints[0]
    changed_artifacts = dict(artifacts)
    spec_id = level_two["complete_n_f_r_presentation"]["artifact_id"]
    changed_artifacts[spec_id] = artifacts[spec_id] + b"\n"
    _must_reject(
        lambda: MATCH._build_body(
            scope_document, a1_result, changed_artifacts.__getitem__,
            DECISION.build_decision_candidate(),
            _factory_token=MATCH._NONPRODUCTION_INJECTED_TEST_SEAM),
        "changed level-two complete N/F/R bytes")

    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value.__setitem__(
                "external_known_match_authority", True))),
        "known-match authority from serialized control")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value["match_receipts"][0].__setitem__(
                "common_mode_group", "independent-ghy"))),
        "false independent corroboration")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value["match_receipts"][2].__setitem__(
                "ribbon_equivalence_claimed", True))),
        "ribbon promotion")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value.__setitem__(
                "candidate_occurrence_joined", True))),
        "missing candidate occurrence join")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value["topology"].__setitem__(
                "post_handoff_candidate_julia_sp2_execution_count", False))),
        "boolean zero execution count")

    _must_reject(
        lambda: MATCH.apply_exact_presentation_theorem(
            "unused-scope-path", object()),
        "forged process-local A1 capability")
    _must_reject(
        lambda: MATCH.ExternalA1LevelsTwoThroughFourTheoremMatchExecution(
            "unused", b"{}", object(), result, repo=MATCH.REPO),
        "caller-forged theorem capability")
    _must_reject(
        lambda: MATCH.validate_execution(result),
        "serialized result as process-local authority")

    entered = {"count": 0}
    original_reopen = SCOPE.reopen_reference_scope

    def forged_reopen(*_args, **_kwargs):
        entered["count"] += 1
        raise AssertionError("forged scope reopen entered")

    SCOPE.reopen_reference_scope = forged_reopen
    try:
        _must_reject(
            lambda: MATCH.apply_exact_presentation_theorem(
                "unused-scope-path", object()),
            "replaced scope reopen callpoint")
        assert entered["count"] == 0
    finally:
        SCOPE.reopen_reference_scope = original_reopen

    original_validate = A1.validate_execution

    def forged_validate(_execution):
        entered["count"] += 1
        raise AssertionError("forged A1 validator entered")

    A1.validate_execution = forged_validate
    try:
        _must_reject(
            lambda: MATCH.apply_exact_presentation_theorem(
                "unused-scope-path", object()),
            "replaced A1 validation callpoint")
        assert entered["count"] == 0
    finally:
        A1.validate_execution = original_validate

    print(
        "external_a1_levels_2_4_exact_presentation_theorem_match_test=PASS "
        "six exact common-mode controls, three content-bound A1 endpoints, "
        "positive chirality, zero post-handoff algebra, sealed-only match "
        "authority, and explicit candidate-overlay boundary")


if __name__ == "__main__":
    main()
