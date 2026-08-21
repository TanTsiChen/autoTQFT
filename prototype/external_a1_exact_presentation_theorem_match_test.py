#!/usr/bin/env python3
"""Focused/adversarial controls for the external A1 theorem application."""

import copy

import canonical_identity as CI
import external_a1_exact_presentation_bridge_decision as DECISION
import external_a1_exact_presentation_theorem_match as MATCH
import solver_verifier_causal_symmetry_a1_verified_category_adapter as A1
import solver_verifier_causal_symmetry_a1_verified_category_adapter_test as A1_TEST
import solver_verifier_three_database_reference_scope as SCOPE
import solver_verifier_three_database_reference_scope_test as SCOPE_TEST


_TARGET_LOCATORS = {
    (
        "gannon_hoehn",
        "gannon_hoehn:listed-record:kmA1_1",
    ): "kmA1_1",
    (
        "kac",
        "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:1",
    ): "A1_1",
}


def _must_reject(action, label):
    try:
        action()
    except (MATCH.ExternalA1ExactPresentationTheoremMatchRejected,
            MATCH.ExternalA1ExactPresentationTheoremMatchUnavailable):
        return
    raise AssertionError("external A1 theorem application accepted " + label)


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


def _member(artifacts, reference):
    return CI.loads_exact_json(
        artifacts[reference["artifact_id"]].decode("utf-8"))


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
    assert body["discover_overlay_authority"] is False

    receipts = body["match_receipts"]
    assert [(row["source_occurrence"]["source_id"],
             row["source_occurrence"]["source_locator"])
            for row in receipts] == [
        ("gannon_hoehn", "kmA1_1"),
        ("kac", "A1_1"),
    ]
    assert len({row["source_occurrence"]["occurrence_ordinal"]
                for row in receipts}) == 2
    assert all(row["common_mode_group"] == MATCH.COMMON_MODE_GROUP
               for row in receipts)
    assert all(row["independent_scientific_corroboration"] is False
               for row in receipts)
    endpoint = body["validated_a1_handoff"]["endpoint"]
    assert endpoint["level"] == 1 and endpoint["rank"] == 2
    assert endpoint["braided_mathematical_category_identity"]["id"] == (
        MATCH._EXPECTED_LEVEL_ONE_BRAIDED_ID)
    assert endpoint["complete_n_f_r_presentation"] == (
        MATCH._expected_level_one_spec_reference())
    assert endpoint["positive_R_value"] == "+i"
    assert endpoint["reverse_R_value_rejected_by_joint_fr_identity"] == "-i"
    assert all(row["target_braided_mathematical_category_identity"] ==
               endpoint["braided_mathematical_category_identity"]
               for row in receipts)
    assert body["topology"] == {
        "frozen_scope_reopen_or_focused_validation_count": 1,
        "a1_handoff_validation_or_focused_result_validation_count": 1,
        "theorem_application_receipt_count": 2,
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
        "production match assembly without its route capability")

    wrong_scope = _scope_document(exact_target_locators=False)
    _must_reject(
        lambda: MATCH._target_occurrences(
            wrong_scope, DECISION.build_decision_candidate()),
        "locator-only substitution for an approved source coordinate")

    changed_a1 = copy.deepcopy(a1_result)
    changed_a1["body"]["members"][0]["source_c6_member"] = copy.deepcopy(
        a1_result["body"]["members"][1]["source_c6_member"])
    changed_a1["result_id"] = A1._content_id(changed_a1["body"])
    _must_reject(
        lambda: MATCH._build_body(
            scope_document, changed_a1, artifacts.__getitem__,
            DECISION.build_decision_candidate(),
            _factory_token=MATCH._NONPRODUCTION_INJECTED_TEST_SEAM),
        "a level-one C6/member splice")

    level_one = a1_result["body"]["members"][0]
    level_one_member = _member(artifacts, level_one["verified_category_member"])
    spec_id = level_one_member["body"][
        "braided_production_spec_v3"]["artifact_id"]
    changed_artifacts = dict(artifacts)
    changed_artifacts[spec_id] = artifacts[spec_id] + b"\n"
    _must_reject(
        lambda: MATCH._build_body(
            scope_document, a1_result, changed_artifacts.__getitem__,
            DECISION.build_decision_candidate(),
            _factory_token=MATCH._NONPRODUCTION_INJECTED_TEST_SEAM),
        "changed complete N/F/R bytes")

    level_two = a1_result["body"]["members"][1]
    level_two_member = _member(artifacts, level_two["verified_category_member"])
    other_identity = level_two_member["body"][
        "braided_mathematical_category_identity"]
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: (
                value["validated_a1_handoff"]["endpoint"].__setitem__(
                    "braided_mathematical_category_identity",
                    copy.deepcopy(other_identity)),
                [row.__setitem__(
                    "target_braided_mathematical_category_identity",
                    copy.deepcopy(other_identity))
                 for row in value["match_receipts"]]))),
        "a self-consistently reminted different braided identity")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value.__setitem__(
                "external_known_match_authority", True))),
        "known-match authority from a focused control")
    def promote_serialized_control(value):
        value["activation"] = "scientific-theorem-application-candidate"
        value["status"] = MATCH.MATCH_STATUS
        value["production_capabilities_consumed"] = True
        for receipt in value["match_receipts"]:
            receipt["status"] = MATCH.MATCH_STATUS
        for field in MATCH._MATCH_AUTHORITIES:
            value[field] = True

    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result, promote_serialized_control)),
        "a coordinated serialized control-to-production remint")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value.__setitem__(
                "candidate_occurrence_joined", True))),
        "a missing candidate occurrence join")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value.__setitem__(
                "discover_overlay_authority", True))),
        "discover overlay authority")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value["match_receipts"][0].__setitem__(
                "common_mode_group", "independent-ghy"))),
        "false independent corroboration")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value["match_receipts"][0].__setitem__(
                "ribbon_equivalence_claimed", True))),
        "ribbon promotion")
    _must_reject(
        lambda: MATCH.validate_result(_mutated(
            result,
            lambda value: value["topology"].__setitem__(
                "post_handoff_candidate_c4_execution_count", False))),
        "boolean zero execution count")

    _must_reject(
        lambda: MATCH.apply_exact_presentation_theorem(
            "unused-scope-path", object()),
        "a forged process-local A1 capability")
    _must_reject(
        lambda: MATCH.ExternalA1ExactPresentationTheoremMatchExecution(
            "unused-scope-path", b"{}", object(), result, repo=MATCH.REPO),
        "a caller-forged theorem-match execution")
    _must_reject(
        lambda: MATCH.validate_execution(result),
        "serialized theorem result as process-local match authority")

    original_reopen = SCOPE.reopen_reference_scope
    entered = {"count": 0}

    def forged_reopen(*_args, **_kwargs):
        entered["count"] += 1
        raise AssertionError("forged scope reopen entered")

    SCOPE.reopen_reference_scope = forged_reopen
    try:
        _must_reject(
            lambda: MATCH.apply_exact_presentation_theorem(
                "unused-scope-path", object()),
            "a replaced scope reopen callpoint")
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
            "a replaced A1 validation callpoint")
        assert entered["count"] == 0
    finally:
        A1.validate_execution = original_validate

    print(
        "external_a1_exact_presentation_theorem_match_test=PASS "
        "two occurrence-specific common-mode controls, exact level-one "
        "N/F/R+C6+C7+construction+ADR0042 join, +i orientation, zero "
        "post-handoff algebra, public production closure, and explicit "
        "candidate-overlay P0 boundary")


if __name__ == "__main__":
    main()
