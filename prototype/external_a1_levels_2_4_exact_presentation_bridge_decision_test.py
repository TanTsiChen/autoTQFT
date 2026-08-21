#!/usr/bin/env python3
"""Focused/adversarial checks for the A1 levels 2--4 decision."""

import copy
import os
import shutil
import tempfile

import external_a1_levels_2_4_exact_presentation_bridge_decision as BRIDGE


def _must_reject(action, label):
    try:
        action()
    except BRIDGE.ExternalA1LevelsTwoThroughFourBridgeRejected:
        return
    raise AssertionError(label + " was accepted")


def _remint(document):
    document["decision_id"] = BRIDGE._decision_id(document["body"])
    return document


def _mutated(document, mutation):
    changed = copy.deepcopy(document)
    mutation(changed["body"])
    return _remint(changed)


def _copy_selected_inputs(destination):
    for relative in BRIDGE._INPUT_ROLES:
        source = os.path.join(BRIDGE.REPO, *relative.split("/"))
        target = os.path.join(destination, *relative.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copyfile(source, target)


def main():
    decision = BRIDGE.build_decision_candidate()
    assert BRIDGE.validate_decision_candidate(decision) == decision
    assert BRIDGE.require_approved_bridge(decision) == decision
    body = decision["body"]
    scope = body["decision_scope"]

    assert body["status"] == "APPROVED_BRAIDED_ONLY"
    assert scope["levels"] == [2, 3, 4]
    assert scope["ranks"] == [3, 4, 5]
    assert [(row["level"], row["rank"], row["l"], row["q"])
            for row in scope["level_specializations"]] == [
        (2, 3, 4, "exp(+pi*i/4)"),
        (3, 4, 5, "exp(+pi*i/5)"),
        (4, 5, 6, "exp(+pi*i/6)"),
    ]
    assert [row["expected_internal_braided_category_identity"]
            for row in scope["level_specializations"]] == [
        "CRI2-sha256-5389b17c2bc71c3d1727d697cbc800542a21d2eaac3ecabbf4569c6a6e3e10a5",
        "CRI2-sha256-81dd4c9163c804e53d01911c267de49d05f5537ce57e5be082f0f340ef8cad58",
        "CRI2-sha256-cab27c76216b0fef1e667dfdcd42bdce863f7fdd1b7c87a5d54e64f8b9686bdb",
    ]
    occurrences = scope["source_occurrences"]
    assert [
        (row["level"], row["source_id"], row["record_id"],
         row["source_locator"], row["scope_occurrence_ordinal"])
        for row in occurrences
    ] == [
        (2, "gannon_hoehn", "gannon_hoehn:listed-record:kmA1_2",
         "kmA1_2", 2928),
        (2, "kac",
         "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:2",
         "A1_2", 3458),
        (3, "gannon_hoehn", "gannon_hoehn:listed-record:kmA1_3",
         "kmA1_3", 2939),
        (3, "kac",
         "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:3",
         "A1_3", 3469),
        (4, "gannon_hoehn", "gannon_hoehn:listed-record:kmA1_4",
         "kmA1_4", 2941),
        (4, "kac",
         "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:4",
         "A1_4", 3471),
    ]
    assert scope["source_occurrence_count"] == 6
    assert scope["kac_and_ghy_are_independent_scientific_evidence"] is False
    assert scope["source_locator_encodes_global_form_or_chirality"] is False
    assert scope["other_kac_occurrences_changed_by_this_decision"] == 0

    theorem = body["approved_theorem_binding"]
    direct = theorem["direct_theorem_authority"]
    assert direct["locator"] == "Theorem 2.11(c)"
    assert direct["specializations"] == [
        {"level": 2, "l": 4, "q": "exp(+pi*i/4)"},
        {"level": 3, "l": 5, "q": "exp(+pi*i/5)"},
        {"level": 4, "l": 6, "q": "exp(+pi*i/6)"},
    ]
    assert direct["root_length_factor_d"] == 1
    assert direct["dual_coxeter_number"] == 2
    assert direct["shifted_level_formula"] == "l=d*(h_dual+k)=k+2"
    assert direct["source_theorem_is_ribbon_braided"] is True
    assert direct["repository_authority_ceiling"] == (
        "BRAIDED_FUSION_CATEGORY_ONLY")
    kac = theorem["kac_coordinate_semantics"]
    assert kac["approved_exact_locators"] == ["A1_2", "A1_3", "A1_4"]
    assert kac["algebra_A_r_k_semantics"] == (
        "untwisted_unextended_affine_algebra")
    assert kac["locator_encodes_global_form"] is False
    assert kac["locator_encodes_chirality"] is False
    ghy = theorem["ghy_coordinate_semantics"]
    assert [(row["positive_chirality_locator"],
             row["reverse_or_conjugate_locator"],
             row["reverse_locator_is_separate_scope_occurrence"])
            for row in ghy["approved_positive_and_reverse_locators"]] == [
        ("kmA1_2", "kmA1_2-", False),
        ("kmA1_3", "kmA1_3-", False),
        ("kmA1_4", "kmA1_4-", False),
    ]
    assert ghy["coordinates_are_common_mode_with_kac"] is True
    assert ghy["rank_n_twist_c_are_not_equivalence_proof"] is True
    assert theorem["bonderson_to_repository_translation"]["q_repository"] == (
        "exp(pi*i/(k+2))=zeta^4")
    assert theorem["bonderson_to_repository_translation"][
        "zeta_repository"] == "exp(2*pi*i/(8*(k+2)))"
    assert theorem["bonderson_to_repository_translation"][
        "complete_n_f_r_endpoint_join_required"] is True
    assert theorem["bonderson_to_repository_translation"][
        "raw_matrix_equality_across_gauges_claimed"] is False
    statement = body["approved_mathematical_statement"]
    assert statement["ribbon_equivalence_claimed"] is False
    assert statement["umtc_equivalence_claimed"] is False
    assert statement["family_wide_or_all_kac_claimed"] is False
    assert all(body[field] is True for field in BRIDGE._TRUE_AUTHORITIES)
    assert all(body[field] is False for field in BRIDGE._FALSE_AUTHORITIES)

    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["decision_scope"]["level_specializations"][0].
                __setitem__("q", "exp(-pi*i/4)"))),
        "reverse theorem root")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["decision_scope"]["source_occurrences"][0].
                __setitem__("scope_occurrence_ordinal", 2929))),
        "wrong source occurrence ordinal")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["approved_theorem_binding"][
                "ghy_coordinate_semantics"][
                    "approved_positive_and_reverse_locators"][1].__setitem__(
                        "reverse_or_conjugate_locator", "kmA1_3"))),
        "positive/reverse locator collapse")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["approved_theorem_binding"][
                "kac_coordinate_semantics"].__setitem__(
                    "locator_encodes_global_form", True))),
        "Kac locator-implied global form")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["decision_scope"].__setitem__(
                "kac_and_ghy_are_independent_scientific_evidence", True))),
        "common-mode independence promotion")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["approved_mathematical_statement"].
                __setitem__("ribbon_equivalence_claimed", True))),
        "ribbon authority promotion")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["approved_mathematical_statement"].
                __setitem__("family_wide_or_all_kac_claimed", True))),
        "family-wide Kac role promotion")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value.__setitem__(
                "external_known_match_authority", True))),
        "decision-only known-match authority")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-a1-levels-2-4-bridge-test-") as temporary:
        _copy_selected_inputs(temporary)
        local = BRIDGE.build_decision_candidate(repo=temporary)
        target = os.path.join(
            temporary, "sources", "kac_query_manifest_v2.json")
        with open(target, "ab") as handle:
            handle.write(b"\n")
        _must_reject(
            lambda: BRIDGE.validate_decision_candidate(local, repo=temporary),
            "changed frozen Kac query bytes")

    print(
        "external_a1_levels_2_4_exact_presentation_bridge_decision_test=PASS "
        "three explicit theorem parameters, six exact source ordinals, "
        "positive/reverse semantics, common-mode accounting, braided-only "
        "ceiling, and decision-only no-match boundary")


if __name__ == "__main__":
    main()
