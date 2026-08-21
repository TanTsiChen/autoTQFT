#!/usr/bin/env python3
"""Focused/adversarial checks for the approved braided-only A1 decision."""

import copy
import os
import shutil
import tempfile

import external_a1_exact_presentation_bridge_decision as BRIDGE


def _must_reject(action, label):
    try:
        action()
    except BRIDGE.ExternalA1ExactPresentationBridgeRejected:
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

    assert body["status"] == "APPROVED_BRAIDED_ONLY"
    statement = body["approved_mathematical_statement"]
    assert statement["source_subject"] == "unextended Rep_HL(V_sl2,1)"
    assert statement["wzw_realization"] == "simply-connected SU(2)_1"
    assert statement[
        "wzw_realization_is_not_locator_encoded_global_form"] is True
    assert statement["executed_conclusion"] == (
        "EXACT_PRESENTATION_THEOREM_MATCH")
    assert statement["ribbon_equivalence_claimed"] is False
    assert statement["umtc_equivalence_claimed"] is False

    scope = body["decision_scope"]
    assert scope["source_locator_encodes_global_form"] is False
    assert [(row["source_id"], row["record_id"], row["source_locator"])
            for row in scope["source_occurrences"]] == [
        (
            "gannon_hoehn",
            "gannon_hoehn:listed-record:kmA1_1",
            "kmA1_1",
        ),
        (
            "kac",
            "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:1:1",
            "A1_1",
        ),
    ]
    assert scope["kac_and_ghy_are_independent_scientific_evidence"] is False
    assert scope["other_kac_occurrences_changed_by_this_decision"] == 0

    theorem = body["approved_theorem_binding"]
    direct = theorem["direct_theorem_authority"]
    assert direct == {
        "reference_id": (
            "Ciamprone_Giannone_Pinzari_KLF@arxiv_2101.10016v15"),
        "locator": "Theorem 2.11(c)",
        "specialization": {
            "lie_type": "A1", "level": 1, "l": 3,
            "q": "exp(+pi*i/3)"},
        "pdf_sha256": (
            "9745a0fae2453be2afc907742db7499b80aa06fa1286af47bb5608b8d1553e37"),
        "authority_role": "direct_braided_equivalence_theorem",
    }
    assert all(row["role"].endswith("not_direct_authority")
               for row in theorem["lineage_only"])
    assert theorem["kac_coordinate_semantics"] == {
        "reference_id": "Schellekens_Kac_manual@version_7",
        "manual_sha256": (
            "c0d67370aa53d4a71ffe580b86930a4038c7a35f322466575df4768ead29061f"),
        "algebra_A_r_k_semantics": "untwisted_unextended_affine_algebra",
        "extension_operation": "Current",
        "extension_is_separate_from_A_r_k": True,
    }
    assert theorem["ghy_coordinate_semantics"][
        "positive_chirality_locator"] == "kmA1_1"
    assert theorem["ghy_coordinate_semantics"][
        "conjugate_locator"] == "kmA1_1-"
    translation = theorem["bonderson_to_repository_translation"]
    assert translation["label_convention"] == "doubled_spins"
    assert translation["q_repository"] == "exp(pi*i/(k+2))=zeta^4"
    assert translation["exact_level_one_F"] == {
        "1|1|1|1|0|0": {"rat": [-1, 1]}}
    assert translation["positive_R_value"] == "+i"
    assert translation["reverse_R_value"] == "-i"
    assert translation["joint_fr_identity_separates_reverse_braiding"] is True

    assert body["approval_blockers"] == []
    assert body["selected_input_semantic_projection"]["ghy_frozen_source"] == {
        "query_manifest_sha256": (
            "917f75052f7494989b7869af60b9b4221fc673bcaa65211b96977fd004bbebb1"),
        "capture_document_sha256": (
            "d795f1a8c2cdbec3ab427221ab335c54d01f5756626ccad89ffb23ab0056ed18"),
        "capture_id": (
            "ghy-online-capture-sha256:e5b8bd553dc2c3db59a9754c81e6b8ab4a940dceaa52b25b2948ea8b39fb8069"),
        "capture_tree_sha256": (
            "788c8744b1b71ae13e50dc1af393797e9fe3e416493b5c4de01aafd2e4e3faca"),
        "universe_id": (
            "source-local-universe-sha256:9a61e03dd2eeb21de8658dee1cdb8b2940b2225931c12483f8a541012688cdad"),
    }
    assert all(body[field] is True for field in BRIDGE._TRUE_AUTHORITIES)
    assert all(body[field] is False for field in BRIDGE._FALSE_AUTHORITIES)
    assert body["external_known_match_authority"] is False

    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value.__setitem__(
                "external_known_match_authority", True))),
        "decision-only known-match authority")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["approved_mathematical_statement"].
                __setitem__("ribbon_equivalence_claimed", True))),
        "ribbon promotion")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["approved_theorem_binding"][
                "direct_theorem_authority"].__setitem__(
                    "locator", "Theorem 2.11(a)"))),
        "theorem locator mutation")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["approved_theorem_binding"][
                "direct_theorem_authority"]["specialization"].__setitem__(
                    "q", "exp(-pi*i/3)"))),
        "reverse theorem root")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["decision_scope"].__setitem__(
                "source_locator_encodes_global_form", True))),
        "locator-implied global form")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["decision_scope"]["source_occurrences"][1].
                __setitem__("source_locator", "A1_14"))),
        "unapproved A1 level")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["decision_scope"].__setitem__(
                "kac_and_ghy_are_independent_scientific_evidence", True))),
        "common-mode independence promotion")
    _must_reject(
        lambda: BRIDGE.validate_decision_candidate(_mutated(
            decision,
            lambda value: value["decision_scope"].__setitem__(
                "source_occurrence_count", True))),
        "boolean occurrence count")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-external-a1-bridge-test-") as temporary:
        _copy_selected_inputs(temporary)
        local = BRIDGE.build_decision_candidate(repo=temporary)
        target = os.path.join(
            temporary, "sources", "ghy_online_query_manifest_v1.json")
        with open(target, "ab") as handle:
            handle.write(b"\n")
        _must_reject(
            lambda: BRIDGE.validate_decision_candidate(local, repo=temporary),
            "changed frozen GHY source pin")

    print(
        "external_a1_exact_presentation_bridge_decision_test=PASS "
        "approved braided-only A1_1/kmA1_1 theorem and convention pins, "
        "common-mode accounting, decision-only no-match boundary")


if __name__ == "__main__":
    main()
