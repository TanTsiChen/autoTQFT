#!/usr/bin/env python3
"""Cheap controls for the inactive rank-three level-two overlay."""

from __future__ import annotations

import copy
import inspect
import os
import tempfile

import rank3_level2_three_database_exact_positive_overlay as OVERLAY
import rank3_level2_three_database_exact_positive_overlay_integration as \
    INTEGRATION


def _must_reject(action):
    try:
        action()
    except (
            OVERLAY.Rank3Level2ExactPositiveOverlayRejected,
            OVERLAY.Rank3Level2ExactPositiveOverlayDisagreement,
            INTEGRATION.Rank3Level2ExactPositiveOverlayIntegrationRejected):
        return
    raise AssertionError("malformed inactive level-two overlay was accepted")


def _must_be_unavailable(action):
    try:
        action()
    except OVERLAY.Rank3Level2ExactPositiveOverlayUnavailable:
        return
    raise AssertionError("inactive rank-three level-two overlay became active")


def _remint(document):
    document["registration_id"] = OVERLAY._registration_id(document["body"])
    return document


def _public_calls(output_path):
    shared = {
        "base_action_dossier_path": object(),
        "candidate_result_path": object(),
        "reference_scope_path": object(),
        "theorem_execution": object(),
    }
    return (
        lambda: OVERLAY.apply_exact_positive_overlay(
            **shared, output_path=output_path),
        lambda: OVERLAY.validate_result(object(), **shared),
        lambda: OVERLAY.validate_execution(object(), **shared),
    )


def main() -> None:
    registration = OVERLAY.load_registration()
    body = registration["body"]
    candidate = body["candidate_result_binding"]
    dossier = body["base_action_dossier_registration"]
    base_counts = body["base_disposition_occurrence_pair_counts"]
    overlay_counts = body[
        "projected_overlay_counts_after_future_exact_join"]

    assert body["status"] == OVERLAY.REGISTRATION_STATUS
    assert body["activation"]["status"] == OVERLAY.REGISTRATION_STATUS
    assert candidate["artifact_id"] == (
        "causal-discovery-bounded-rank3-result-sha256-"
        "9a35801f85f331859fe3f24d2c4ce38926b911fac3e4d9ef71685d3878c35d4f")
    assert candidate["sha256"] == (
        "e126b08103a7c6730cff1e4309a8594849474cde664f378415efb8ba2bfee2fb")
    assert candidate["byte_count"] == 1763993
    assert candidate["candidate_occurrence_count"] == 31
    assert candidate["candidate_exact_n_group_multiplicities"] == [16, 6, 6, 3]

    candidate_targets = body["candidate_targets"]
    assert [row["candidate_occurrence_ordinal"]
            for row in candidate_targets] == [3, 8]
    assert [row["survivor_locator"]["ring_id"]
            for row in candidate_targets] == ["R3_001", "R3_001"]
    assert [row["survivor_locator"]["survivor_ordinal"]
            for row in candidate_targets] == [3, 8]
    assert len({row["survivor_identity_result_id"]
                for row in candidate_targets}) == 2
    assert len({row["logical_f_id"] for row in candidate_targets}) == 2
    assert len({row["logical_r_id"] for row in candidate_targets}) == 2
    assert {row["logical_n_id"] for row in candidate_targets} == {
        "LP2-sha256-7f05a58eb51054d15abfe66a952da75019dd1879b52bc463814626d448e6bb2f"}
    assert {row["candidate_sp2_r_identity"]
            for row in candidate_targets} == {OVERLAY._TARGET_SP2_R_ID}
    assert {row["target_theorem_braided_identity"]
            for row in candidate_targets} == {OVERLAY._TARGET_CRI2_ID}

    target_pairs = body["target_pairs"]
    assert [row["pair_ordinal"] for row in target_pairs] == [0, 1, 2, 3]
    assert [
        (row["candidate_occurrence_ordinal"], row["source_id"],
         row["source_locator"], row["scope_occurrence_ordinal"])
        for row in target_pairs
    ] == [
        (3, "gannon_hoehn", "kmA1_2", 2928),
        (3, "kac", "A1_2", 3458),
        (8, "gannon_hoehn", "kmA1_2", 2928),
        (8, "kac", "A1_2", 3458),
    ]
    assert all(row["common_mode_group"] == "kac-derived-a1-level-2"
               for row in target_pairs)
    assert all(row["prior_disposition_receipt_reference"] is None
               for row in target_pairs)

    assert dossier == {
        "dossier_schema": (
            "bounded-three-database-action-dossier@v1-candidate"),
        "registered_exact_dossier": False,
        "dossier_id": None,
        "sha256": None,
        "byte_count": None,
        "prior_disposition_receipt_count": 0,
        "required_prior_disposition_receipt_count": 4,
    }
    for counts in (base_counts, overlay_counts):
        assert counts[
            "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE"] is None
        assert counts[
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE"] is None
        assert counts["complete_n_fibre_occurrence_pair_partition"] == 2418
        assert counts["cartesian_occurrence_pair_count"] == 119288
    assert overlay_counts[
        "EXACT_KNOWN_MATCH_BRAIDED_PRESENTATION_THEOREM"] == 4
    assert overlay_counts["unmodified_occurrence_pair_count"] == 119284
    assert overlay_counts[
        "UNRESOLVED_COMPATIBLE_RANK_NO_COMPLETE_N"] == 1238
    assert overlay_counts["UNRESOLVED_KAC_REFERENCE_ROLE"] == 13204
    assert not any(body["authority_boundaries"].values())
    assert set(body["inactive_execution_topology"].values()) == {0}

    # Self-hash reminting cannot invent the dossier, either E/U partition, a
    # prior receipt, or an authority bit.
    for field, value in (
            ("dossier_id", "invented-rank3-action-dossier"),
            ("sha256", "0" * 64),
            ("byte_count", 1)):
        changed = copy.deepcopy(registration)
        changed["body"]["base_action_dossier_registration"][field] = value
        _must_reject(lambda changed=_remint(changed):
                     OVERLAY.validate_registration(changed))
    for count_name in (
            "NECESSARY_EXCLUSION_EMPTY_UNIT_FIXING_N_FIBRE",
            "UNRESOLVED_NONEMPTY_UNIT_FIXING_N_FIBRE"):
        changed = copy.deepcopy(registration)
        changed["body"]["base_disposition_occurrence_pair_counts"][
            count_name] = 0
        _must_reject(lambda changed=_remint(changed):
                     OVERLAY.validate_registration(changed))
    for pair_ordinal in range(4):
        changed = copy.deepcopy(registration)
        changed["body"]["target_pairs"][pair_ordinal][
            "prior_disposition_receipt_reference"] = {
                "artifact_id": "invented-prior-receipt"}
        _must_reject(lambda changed=_remint(changed):
                     OVERLAY.validate_registration(changed))
    changed = copy.deepcopy(registration)
    changed["body"]["authority_boundaries"][
        "exact_positive_overlay_authority"] = True
    _must_reject(lambda: OVERLAY.validate_registration(_remint(changed)))

    for mutate in (
            lambda changed: changed["body"]["candidate_targets"][0].__setitem__(
                "candidate_occurrence_ordinal", 4),
            lambda changed: changed["body"]["candidate_targets"][0].__setitem__(
                "candidate_sp2_r_identity", "SP2-sha256-" + "0" * 64),
            lambda changed: changed["body"]["candidate_targets"][0].__setitem__(
                "target_theorem_braided_identity",
                "CRI2-sha256-" + "0" * 64),
            lambda changed: changed["body"]["target_pairs"][0].__setitem__(
                "scope_occurrence_ordinal", 2929),
            lambda changed: changed["body"]["target_pairs"][0].__setitem__(
                "common_mode_group", "independent-level-two")):
        changed = copy.deepcopy(registration)
        mutate(changed)
        _must_reject(lambda changed=_remint(changed):
                     OVERLAY.validate_registration(changed))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank3-level2-inactive-") as root:
        output_path = os.path.join(root, "must-not-exist.json")
        for call in _public_calls(output_path):
            _must_be_unavailable(call)
        assert not os.path.lexists(output_path)

        arguments = [
            "--base-action-dossier", os.path.join(root, "not-read-dossier"),
            "--candidate-result", os.path.join(root, "not-read-candidate"),
            "--reference-scope", os.path.join(root, "not-read-scope"),
            "--output", output_path,
        ]
        _must_reject(lambda: INTEGRATION.main(arguments))
        _must_be_unavailable(lambda: INTEGRATION.main([
            *arguments, "--run-real-rank3-level2-overlay"]))
        assert not os.path.lexists(output_path)

        # Direct, captured-alias, and coordinated gate replacement all fail
        # before the replacement or any supplied runtime value is inspected.
        original_gate = OVERLAY.require_activated_registration
        original_alias = OVERLAY._PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION
        bypass_entered = []

        def bypass_gate(*, repo=OVERLAY.REPO):
            del repo
            bypass_entered.append(True)
            return registration

        try:
            for mode in ("direct", "alias", "dual"):
                OVERLAY.require_activated_registration = (
                    bypass_gate if mode in ("direct", "dual") else
                    original_gate)
                OVERLAY._PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION = (
                    bypass_gate if mode in ("alias", "dual") else
                    original_alias)
                for call in _public_calls(output_path):
                    _must_be_unavailable(call)
                assert bypass_entered == []
                assert not os.path.lexists(output_path)
        finally:
            OVERLAY.require_activated_registration = original_gate
            OVERLAY._PRODUCTION_REQUIRE_ACTIVATED_REGISTRATION = original_alias

        original_load = OVERLAY.load_registration
        original_load_alias = OVERLAY._PRODUCTION_LOAD_REGISTRATION
        load_entered = []

        def forged_load(*_args, **_kwargs):
            load_entered.append(True)
            return registration

        try:
            for mode in ("direct", "alias", "dual"):
                OVERLAY.load_registration = (
                    forged_load if mode in ("direct", "dual") else
                    original_load)
                OVERLAY._PRODUCTION_LOAD_REGISTRATION = (
                    forged_load if mode in ("alias", "dual") else
                    original_load_alias)
                _must_be_unavailable(
                    lambda: OVERLAY.require_activated_registration())
                assert load_entered == []
                assert not os.path.lexists(output_path)
        finally:
            OVERLAY.load_registration = original_load
            OVERLAY._PRODUCTION_LOAD_REGISTRATION = original_load_alias

        # The integration independently freezes its gate and downstream
        # surfaces.  Replacement is rejected before activation or output.
        original_integration_gate = INTEGRATION._PRODUCTION_REQUIRE_ACTIVATION
        original_apply = OVERLAY.apply_exact_positive_overlay
        apply_entered = []

        def forged_apply(**_kwargs):
            apply_entered.append(True)
            raise AssertionError("forged overlay apply entered")

        try:
            INTEGRATION._PRODUCTION_REQUIRE_ACTIVATION = bypass_gate
            _must_be_unavailable(lambda: INTEGRATION.main([
                *arguments, "--run-real-rank3-level2-overlay"]))
            assert bypass_entered == []
            INTEGRATION._PRODUCTION_REQUIRE_ACTIVATION = (
                original_integration_gate)
            OVERLAY.apply_exact_positive_overlay = forged_apply
            _must_be_unavailable(lambda: INTEGRATION.main([
                *arguments, "--run-real-rank3-level2-overlay"]))
            assert apply_entered == []
            assert not os.path.lexists(output_path)
        finally:
            INTEGRATION._PRODUCTION_REQUIRE_ACTIVATION = (
                original_integration_gate)
            OVERLAY.apply_exact_positive_overlay = original_apply

    main_source = inspect.getsource(INTEGRATION.main)
    gate_at = main_source.index("_PRODUCTION_REQUIRE_ACTIVATION")
    assert gate_at < main_source.index(
        'raise AssertionError("inactive overlay integration returned")')
    for public in (
            OVERLAY.apply_exact_positive_overlay,
            OVERLAY.validate_result,
            OVERLAY.validate_execution):
        assert "require_frozen_activation(repo)" in inspect.getsource(public)

    print(
        "rank3 level2 exact-positive overlay inactive scaffold: PASS "
        "(2 candidates x 2 source rows; dossier/E/U/prior receipts absent)")


if __name__ == "__main__":
    main()
