"""Focused scoped-proof and fail-closed test for the proposal-only GAP trial."""

import copy
import json
import os
import resource
import subprocess
import time
from unittest import mock

import gap_rep_character_fusion_trial_candidate as TRIAL


def _must_reject(operation, expected_fragment=None):
    try:
        operation()
    except TRIAL.TrialValidationError as exc:
        if expected_fragment is not None:
            assert expected_fragment in str(exc), str(exc)
        return
    raise AssertionError("invalid GAP trial input was accepted")


def _assert_no_machine_path(document, gap_bin):
    encoded = TRIAL.canonical_bytes(document).decode("ascii")
    assert os.path.realpath(gap_bin) not in encoded
    for value in document["gap_export"]["loaded_packages"]:
        assert "/" not in value["record_name"]
        assert "/" not in value["declared_name"]
        assert "/" not in value["version"]


def main():
    gap_bin = os.environ.get("GAP_BIN")
    assert gap_bin, "source .autotqft/env.local before this permanent-environment test"
    assert os.path.isfile(gap_bin) and os.access(gap_bin, os.X_OK)

    child_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = time.perf_counter()
    document = TRIAL.build_trial(gap_bin)
    elapsed = time.perf_counter() - started
    child_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    validation = TRIAL.validate_trial(document)
    repeated_document = TRIAL.build_trial(gap_bin)
    assert TRIAL.canonical_bytes(repeated_document) == TRIAL.canonical_bytes(document)

    assert validation["outcome"] == TRIAL.SCOPED_PROOF_OUTCOME
    assert TRIAL.AUDITED_GAP_VERSION == "4.16.0"
    assert validation["observed_gap_version"] == TRIAL.AUDITED_GAP_VERSION
    assert validation["proof_scope"] == TRIAL.INDEPENDENT_PROOF_SCOPE
    assert validation["executable_source_binding"] is False
    assert validation["document_sha256"] == TRIAL.canonical_sha256(document)
    assert document["authority"] == {
        "status": "proposal-trial-only",
        "category": False,
        "f_symbols": False,
        "r_symbols": False,
        "category_equivalence": False,
        "identity": False,
        "admission": False,
        "release": False,
        "writer": False,
        "product": False,
        "executable_source_binding": False,
    }
    assert document["environment_boundary"] == {
        "release_metadata_record": {
            "version": "4.16.0",
            "recorded_official_archive_sha256": (
                "aaa296b32a5d7bf25fd80f241d23ec1f58b74e991ae730fafe40e54eb3af6e7e"
            ),
            "status": "recorded-not-executable-bound",
        },
        "runtime_observation": "GAPInfo.Version",
        "executable_source_binding": {
            "outcome": "NOT_PROVED",
            "authority": False,
        },
        "authenticated_production_environment": "OPEN",
    }
    assert document["gap_program"]["launch_flags"] == ["-r", "-A", "-q", "-b"]
    replay = document["independent_replay"]
    assert replay["outcome"] == TRIAL.SCOPED_PROOF_OUTCOME
    assert replay["proof_scope"] == TRIAL.INDEPENDENT_PROOF_SCOPE
    assert replay["gap_export_sha256"] == TRIAL.canonical_sha256(document["gap_export"])
    assert replay["coverage"] == {
        "scope": "exactly-three-fixed-explicit-controls",
        "control_identifiers": ["rep_s3", "rep_d11_order_22", "rep_a4"],
        "control_count": 3,
        "per_control": {
            "rep_s3": {
                "rank": 3,
                "class_count": 3,
                "complete_exported_character_rows_replayed": 3,
                "complete_exported_class_columns_replayed": 3,
                "complete_full_n_coefficients_replayed": 27,
            },
            "rep_d11_order_22": {
                "rank": 7,
                "class_count": 7,
                "complete_exported_character_rows_replayed": 7,
                "complete_exported_class_columns_replayed": 7,
                "complete_full_n_coefficients_replayed": 343,
            },
            "rep_a4": {
                "rank": 4,
                "class_count": 4,
                "complete_exported_character_rows_replayed": 4,
                "complete_exported_class_columns_replayed": 4,
                "complete_full_n_coefficients_replayed": 64,
            },
        },
        "coordinate_truncation_within_each_fixed_control": "none",
        "general_finite_group_backend_completeness": False,
        "general_search_or_family_coverage_claim": False,
    }
    assert replay["backend_observations"] == {
        "authority": False,
        "excluded_from_proved_predicates": True,
        "observed_gap_core_version": "4.16.0",
        "loaded_packages": [
            {
                "record_name": "gapdoc",
                "declared_name": "GAPDoc",
                "version": "1.6.10",
            },
            {
                "record_name": "primgrp",
                "declared_name": "PrimGrp",
                "version": "4.0.2",
            },
            {
                "record_name": "smallgrp",
                "declared_name": "SmallGrp",
                "version": "1.5.4",
            },
            {
                "record_name": "transgrp",
                "declared_name": "TransGrp",
                "version": "3.6.5",
            },
        ],
        "executable_source_binding": "NOT_PROVED",
    }

    expected_named_observation_maps = {
        "rep_s3": {"1": "B", "2": "C", "3": "A"},
        "rep_d11_order_22": {
            "1": "A",
            "2": "B",
            "3": "V1",
            "4": "V2",
            "5": "V3",
            "6": "V4",
            "7": "V5",
        },
        "rep_a4": {"1": "1", "2": "3", "3": "1pp", "4": "1p"},
    }
    expected_complete_isomorphisms = {
        "rep_s3": [
            {"1": "B", "2": "C", "3": "A"},
        ],
        "rep_d11_order_22": [
            {
                "1": "A", "2": "B", "3": "V1", "4": "V2",
                "5": "V3", "6": "V4", "7": "V5",
            },
            {
                "1": "A", "2": "B", "3": "V2", "4": "V4",
                "5": "V5", "6": "V3", "7": "V1",
            },
            {
                "1": "A", "2": "B", "3": "V3", "4": "V5",
                "5": "V2", "6": "V1", "7": "V4",
            },
            {
                "1": "A", "2": "B", "3": "V4", "4": "V3",
                "5": "V1", "6": "V5", "7": "V2",
            },
            {
                "1": "A", "2": "B", "3": "V5", "4": "V1",
                "5": "V4", "6": "V2", "7": "V3",
            },
        ],
        "rep_a4": [
            {"1": "1", "2": "3", "3": "1p", "4": "1pp"},
            {"1": "1", "2": "3", "3": "1pp", "4": "1p"},
        ],
    }
    expected_counts = {"rep_s3": 27, "rep_d11_order_22": 343, "rep_a4": 64}
    expected_bijections = {"rep_s3": 2, "rep_d11_order_22": 720, "rep_a4": 6}
    for identifier, result in replay["groups"].items():
        assert result["outcome"] == TRIAL.SCOPED_PROOF_OUTCOME
        assert result["proof_scope"] == TRIAL.INDEPENDENT_PROOF_SCOPE
        proved = result["proved_predicates"]
        assert proved["degree_square_census"] == "PROVED"
        assert proved["row_character_orthogonality"] == "PROVED"
        assert proved["column_character_orthogonality"] == "PROVED"
        assert proved["every_tensor_coefficient_recomputed"] == expected_counts[identifier]
        assert proved["every_tensor_character_reconstructed"] == expected_counts[identifier]
        comparison = proved["fixed_control_full_n_isomorphism"]
        assert comparison["outcome"] == "PROVED_COMPLETE_FINITE_SET"
        assert comparison["claim"] == "unit-preserving-based-ring-full-n-isomorphism"
        assert comparison["category_equivalence"] is False
        assert comparison["coefficient_count_per_bijection"] == expected_counts[identifier]
        assert comparison["unit_preserving_bijections_exhausted"] == expected_bijections[identifier]
        assert comparison["isomorphism_count"] == len(expected_complete_isomorphisms[identifier])
        assert comparison["complete_gap_index_to_repo_label_isomorphisms"] == (
            expected_complete_isomorphisms[identifier]
        )
        assert proved["based_ring_validators"]["ordinary"]["outcome"] == "PROVED"
        assert proved["based_ring_validators"]["independent_dense"]["outcome"] == "PROVED"
        observations = result["backend_observations"]
        assert observations["authority"] is False
        assert observations["excluded_from_proved_predicates"] is True
        named = observations["named_label_anchor"]
        assert named["outcome"] == "BACKEND_OBSERVATION"
        assert named["authority"] is False
        assert named["gap_index_to_repo_label"] == (
            expected_named_observation_maps[identifier]
        )
        assert named["independently_checked_as_one_full_n_isomorphism"] is True
    assert sum(expected_counts.values()) == 434
    _assert_no_machine_path(document, gap_bin)

    # Environment, subprocess-output, and version failures all close the trial.
    _must_reject(lambda: TRIAL.build_trial(""), "GAP_BIN")
    with mock.patch.object(TRIAL, "_invoke_gap", return_value=""):
        _must_reject(lambda: TRIAL.build_trial("test-gap"), "empty output")
    malformed = TRIAL.PROTOCOL_MAGIC + "\nCORE|4.16.0\nEND\n"
    with mock.patch.object(TRIAL, "_invoke_gap", return_value=malformed):
        _must_reject(lambda: TRIAL.build_trial("test-gap"), "group sequence")
    partial = TRIAL.PROTOCOL_MAGIC + "\nCORE|4.16.0\nGROUP|rep_s3|6|6|3|3\n"
    with mock.patch.object(TRIAL, "_invoke_gap", return_value=partial):
        _must_reject(lambda: TRIAL.build_trial("test-gap"), "incomplete")
    failed_process = subprocess.CompletedProcess(
        ["test-gap"],
        1,
        stdout=TRIAL.PROTOCOL_MAGIC + "\nCORE|4.16.0\n",
        stderr="intentional test failure",
    )
    with mock.patch.object(TRIAL.subprocess, "run", return_value=failed_process):
        _must_reject(lambda: TRIAL._invoke_gap("test-gap"), "exit code 1")
    _must_reject(
        lambda: TRIAL.validate_trial(document, expected_gap_version="0.0.0"),
        "cannot override",
    )
    coupled_version_override = copy.deepcopy(document)
    coupled_version_override["gap_export"]["core"]["version"] = "0.0.0"
    _must_reject(
        lambda: TRIAL._replay_export(coupled_version_override["gap_export"]),
        "unaudited GAP version",
    )
    _must_reject(
        lambda: TRIAL.validate_trial(
            coupled_version_override, expected_gap_version="0.0.0"
        ),
        "cannot override",
    )
    _must_reject(
        lambda: TRIAL.validate_trial(coupled_version_override),
        "core version",
    )

    # Exact scientific inputs, the stored replay, provenance, and authority are bound.
    wrong_class_size = copy.deepcopy(document)
    wrong_class_size["gap_export"]["groups"][0]["class_sizes"][0] += 1
    _must_reject(lambda: TRIAL.validate_trial(wrong_class_size), "group order")

    wrong_character = copy.deepcopy(document)
    coefficient = wrong_character["gap_export"]["groups"][0]["characters"][0][
        "class_value_coefficients"
    ][0][0]
    coefficient[0] += coefficient[1]
    _must_reject(lambda: TRIAL.validate_trial(wrong_character))

    wrong_fusion = copy.deepcopy(document)
    wrong_fusion["gap_export"]["groups"][0]["fusion_coefficients"][0][0][0] += 1
    _must_reject(lambda: TRIAL.validate_trial(wrong_fusion), "tensor coefficients")

    stale_replay = copy.deepcopy(document)
    stale_replay["independent_replay"]["outcome"] = "DISPROVED"
    _must_reject(lambda: TRIAL.validate_trial(stale_replay), "stale or tampered")

    wrong_package = copy.deepcopy(document)
    wrong_package["gap_export"]["loaded_packages"][0]["version"] = "tampered"
    _must_reject(lambda: TRIAL.validate_trial(wrong_package), "stale or tampered")

    # Recomputed backend-only metadata remains explicitly outside the scoped
    # proof.  In particular, a probe mutation may select another genuine N
    # isomorphism, but it cannot become a proved generator-anchored identity.
    observation_mutations = copy.deepcopy(document)
    observation_mutations["gap_export"]["groups"][0][
        "class_representative_orders"
    ][1] = 6
    observation_mutations["gap_export"]["groups"][0]["characters"][0][
        "conductor"
    ] = 2
    observation_mutations["gap_export"]["groups"][1][
        "probe_class_positions"
    ]["r"] = 4
    observation_mutations["gap_export"]["loaded_packages"][0][
        "version"
    ] = "backend-observation-only"
    observation_mutations["independent_replay"] = TRIAL._replay_export(
        observation_mutations["gap_export"]
    )
    observation_validation = TRIAL.validate_trial(observation_mutations)
    assert observation_validation["outcome"] == TRIAL.SCOPED_PROOF_OUTCOME
    mutated_replay = observation_mutations["independent_replay"]
    assert mutated_replay["backend_observations"]["authority"] is False
    assert mutated_replay["backend_observations"]["loaded_packages"][0][
        "version"
    ] == "backend-observation-only"
    for identifier in replay["groups"]:
        assert mutated_replay["groups"][identifier]["proved_predicates"] == (
            replay["groups"][identifier]["proved_predicates"]
        )
        assert mutated_replay["groups"][identifier]["backend_observations"][
            "authority"
        ] is False
    mutated_d11_anchor = mutated_replay["groups"]["rep_d11_order_22"][
        "backend_observations"
    ]["named_label_anchor"]
    assert mutated_d11_anchor["authority"] is False
    assert mutated_d11_anchor["dependency"] == (
        "backend-observed-probe-class-position:r"
    )
    assert mutated_d11_anchor["gap_index_to_repo_label"] == (
        expected_complete_isomorphisms["rep_d11_order_22"][1]
    )

    elevated_authority = copy.deepcopy(document)
    elevated_authority["authority"]["admission"] = True
    _must_reject(lambda: TRIAL.validate_trial(elevated_authority), "authority")

    false_source_binding = copy.deepcopy(document)
    false_source_binding["environment_boundary"]["executable_source_binding"] = {
        "outcome": "PROVED",
        "authority": True,
    }
    _must_reject(
        lambda: TRIAL.validate_trial(false_source_binding), "executable-source boundary"
    )

    wrong_program = copy.deepcopy(document)
    wrong_program["gap_program"]["sha256"] = "0" * 64
    _must_reject(lambda: TRIAL.validate_trial(wrong_program), "program provenance")

    measurement = {
        "wall_seconds": round(elapsed, 6),
        "child_maxrss_before_raw": child_before.ru_maxrss,
        "child_maxrss_after_raw": child_after.ru_maxrss,
    }
    print(
        "gap_rep_character_fusion_trial_candidate_test: "
        "PROVED_FIXED_CONTROL_CHARACTER_N_DIFFERENTIAL "
        "3 scoped character-table replays, complete full-N isomorphism sets, "
        "434 coefficients per selected witness; digest=%s; resources=%s"
        % (validation["document_sha256"], json.dumps(measurement, sort_keys=True))
    )


if __name__ == "__main__":
    main()
