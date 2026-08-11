"""Focused exact, adversarial, and nonterminal test for the GAP V4 trial."""

import copy
import json
import os
import resource
import subprocess
import tempfile
import time
from unittest import mock

import gap_orbit_stabilizer_trial_candidate as TRIAL


def _must_reject(operation, fragment=None):
    try:
        operation()
    except TRIAL.TrialValidationError as exc:
        if fragment is not None:
            assert fragment in str(exc), str(exc)
        return
    raise AssertionError("invalid GAP orbit/stabilizer trial input was accepted")


def _completed(stdout, returncode=0, stderr=""):
    return subprocess.CompletedProcess(
        ["test-gap"], returncode, stdout=stdout, stderr=stderr
    )


def _assert_no_machine_path(document, *executables):
    encoded = TRIAL.canonical_bytes(document).decode("ascii")
    for executable in executables:
        assert os.path.realpath(executable) not in encoded
    assert "/Users/" not in encoded
    export = document["backend_proposal"]["gap_export"]
    for package in export["loaded_packages"]:
        assert all(
            "/" not in value and "\\" not in value for value in package.values()
        )


def _run_julia_repository_differential(document, julia_bin, julia_project):
    driver = os.path.join(
        os.path.dirname(__file__),
        "jl",
        "gap_orbit_stabilizer_repo_differential.jl",
    )
    with tempfile.TemporaryDirectory() as directory:
        document_path = os.path.join(directory, "trial.json")
        with open(document_path, "wb") as handle:
            handle.write(TRIAL.canonical_bytes(document))
        command = [
            julia_bin,
            "--startup-file=no",
            "--project=" + julia_project,
        ]
        sysimage = os.environ.get("JULIA_SYSIMAGE")
        if sysimage and os.path.isfile(sysimage):
            command.append("--sysimage=" + sysimage)
        command.extend([driver, document_path])
        process = subprocess.run(
            command,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
    if process.returncode != 0:
        raise AssertionError(
            "Julia repository differential failed:\n%s\n%s"
            % (process.stdout, process.stderr)
        )
    assert process.stderr.strip() == "", process.stderr
    assert process.stdout.strip() == (
        "GAP_ORBIT_STABILIZER_REPO_DIFFERENTIAL|PROVED|6|3|2|18|3"
    ), process.stdout


def main():
    gap_bin = os.environ.get("GAP_BIN")
    julia_bin = os.environ.get("JULIA_BIN")
    julia_project = os.environ.get("JULIA_VERIFY_PROJECT")
    assert gap_bin and os.path.isfile(gap_bin) and os.access(gap_bin, os.X_OK)
    assert julia_bin and os.path.isfile(julia_bin) and os.access(julia_bin, os.X_OK)
    assert julia_project and os.path.isdir(julia_project)

    usage_before = resource.getrusage(resource.RUSAGE_SELF)
    children_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = time.perf_counter()
    document = TRIAL.build_trial(gap_bin)
    build_elapsed = time.perf_counter() - started
    validation = TRIAL.validate_trial(document)

    assert validation["outcome"] == "PROVED_DIFFERENTIAL"
    assert document["schema"] == "gap-v4-fr-orbit-stabilizer-trial@candidate-v1"
    assert document["profile"] == "exact-finite-fr-action-differential@candidate-v1"
    assert document["authority"] == {
        "status": "proposal-trial-only",
        "category": False,
        "f_symbols": False,
        "r_symbols": False,
        "equivalence": False,
        "orbit_completeness": False,
        "identity": False,
        "admission": False,
        "release": False,
        "writer": False,
        "product": False,
        "backend_completeness": False,
        "executable_source_binding": False,
    }
    assert document["environment_boundary"]["executable_source_binding"] == {
        "outcome": "NOT_PROVED",
        "authority": False,
    }
    assert document["backend_proposal"]["outcome"] == "PROPOSAL"
    export = document["backend_proposal"]["gap_export"]
    assert export["core"] == {"name": "GAP", "version": "4.16.0"}
    assert export["method"] == "OrbitStabilizer-custom-inverse-pullback"
    assert export["preflight"] == {
        "outcome": "PROVED",
        "identity_equations": 3,
        "right_action_equations": 108,
        "executed_before_orbit_stabilizer": True,
    }
    assert export["invalid_direct_pullback_action"] == {
        "outcome": "REJECTED",
        "failed_right_action_equations": 54,
        "witness": {
            "g": [1, 3, 2, 4],
            "h": [1, 2, 4, 3],
            "g_times_h": [1, 4, 2, 3],
            "left_r_values": [1, 1, 1, 1, -1, -1, 1, -1, -1],
            "right_r_values": [-1, -1, 1, -1, -1, 1, 1, 1, 1],
        },
        "rejected_before_orbit_stabilizer": True,
    }
    assert _gap_program_preflight_order()

    expected_elements = [list(row) for row in TRIAL.EXPECTED_ELEMENTS]
    assert [
        row["image_tuple"] for row in export["group"]["elements"]
    ] == expected_elements
    assert export["group"]["multiplication_table"] == [
        [1, 2, 3, 4, 5, 6],
        [2, 1, 4, 3, 6, 5],
        [3, 5, 1, 6, 2, 4],
        [4, 6, 2, 5, 1, 3],
        [5, 3, 6, 1, 4, 2],
        [6, 4, 5, 2, 3, 1],
    ]
    assert export["stabilizer_elements"] == [[1, 2, 3, 4], [1, 4, 3, 2]]
    assert [point["r_values"] for point in export["orbit"]] == [
        [-1, -1, 1, -1, -1, 1, 1, 1, 1],
        [-1, 1, -1, 1, 1, 1, -1, 1, -1],
        [1, 1, 1, 1, -1, -1, 1, -1, -1],
    ]
    assert all(point["f_values"] == [1] * 27 for point in export["orbit"])
    assert export["action_table"] == [
        [1, 2, 1, 3, 2, 3],
        [2, 1, 3, 1, 3, 2],
        [3, 3, 2, 2, 1, 1],
    ]

    replay = document["independent_python_replay"]
    assert replay["outcome"] == "PROVED_DIFFERENTIAL"
    assert replay["gap_export_sha256"] == TRIAL.canonical_sha256(export)
    assert replay["coverage"] == {
        "group_elements": 6,
        "group_products": 36,
        "all_n_coordinates": 384,
        "all_f_coordinates_per_point": 27,
        "all_r_coordinates_per_point": 9,
        "orbit_points": 3,
        "identity_equations": 3,
        "right_action_equations": 108,
        "invalid_action_failures": 54,
        "stabilizer_membership_checks": 6,
        "action_table_entries": 18,
        "truncation": "none",
    }
    assert replay["group_order"] == 6
    assert replay["orbit_order"] == 3
    assert replay["stabilizer_order"] == 2
    assert replay["orbit_stabilizer_equality"] is True
    repo_python = replay["repository_python_crosscheck"]
    assert repo_python["exhaustive_aut_n_oracle_order"] == 6
    assert repo_python["aut_n_element_for_element_match"] is True
    assert len(repo_python["ordinary_exact_verifier_rows"]) == 3
    assert all(
        row["fusion_outcome"] == "PROVED"
        and row["braided_outcome"] == "PROVED"
        for row in repo_python["ordinary_exact_verifier_rows"]
    )

    # The current Julia implementation is checked independently of the Python
    # formulas: exact Aut(N), both relabelers, joint orbit, parent stabilizer,
    # and all three ordinary fusion/braided verifier calls must agree.
    _run_julia_repository_differential(
        document, julia_bin, julia_project
    )
    _assert_no_machine_path(document, gap_bin, julia_bin)

    # Repeated GAP execution has canonical bytes; backend iteration order is
    # never part of the artifact contract.
    repeated = TRIAL.build_trial(gap_bin)
    assert TRIAL.canonical_bytes(repeated) == TRIAL.canonical_bytes(document)

    # Backend absence, execution failure, stderr, and malformed output are
    # nonterminal and never become empty-orbit or completeness claims.
    missing = TRIAL.build_trial("")
    assert TRIAL.validate_trial(missing)["outcome"] == "NONTERMINAL"
    assert missing["backend_proposal"] == {
        "outcome": "NONTERMINAL",
        "reason_code": "GAP_BIN_MISSING",
        "empty_orbit_claim": False,
        "empty_stabilizer_claim": False,
        "completeness_claim": False,
    }
    with mock.patch.object(TRIAL.subprocess, "run", side_effect=OSError("test")):
        unavailable = TRIAL.run_gap_backend("test-gap")
    assert unavailable["outcome"] == "NONTERMINAL"
    assert unavailable["reason_code"] == "GAP_EXECUTION_UNAVAILABLE"
    failed_output = TRIAL.PROTOCOL_MAGIC + "\nCORE|4.16.0\n"
    with mock.patch.object(
        TRIAL.subprocess,
        "run",
        return_value=_completed(failed_output, returncode=1, stderr="test failure"),
    ):
        failed = TRIAL.run_gap_backend("test-gap")
    assert failed["outcome"] == "NONTERMINAL"
    assert failed["reason_code"] == "GAP_PROCESS_FAILED"
    assert failed["partial_stdout_consumed"] is False
    with mock.patch.object(
        TRIAL.subprocess, "run", return_value=_completed("malformed")
    ):
        malformed = TRIAL.run_gap_backend("test-gap")
    assert malformed["outcome"] == "NONTERMINAL"
    assert malformed["reason_code"] == "GAP_OUTPUT_MALFORMED"
    assert malformed["partial_stdout_consumed"] is False

    # A fully replayed export from another GAP core remains useful exact
    # evidence but is nonterminal until its environment is audited.
    unaudited = copy.deepcopy(document)
    unaudited["backend_proposal"]["gap_export"]["core"]["version"] = "4.15.0"
    unaudited["independent_python_replay"] = TRIAL._replay_backend(
        unaudited["backend_proposal"]
    )
    assert TRIAL.validate_trial(unaudited)["outcome"] == "NONTERMINAL"
    assert unaudited["independent_python_replay"] == {
        "outcome": "NONTERMINAL",
        "reason_code": "UNAUDITED_GAP_VERSION",
        "empty_orbit_claim": False,
        "empty_stabilizer_claim": False,
        "completeness_claim": False,
        "observed_gap_version": "4.15.0",
        "exact_payload_replayed": True,
    }

    # Every scientific and authority-bearing byte is rebound by validation.
    wrong_inverse = copy.deepcopy(document)
    wrong_inverse["backend_proposal"]["gap_export"]["group"]["elements"][3][
        "inverse_pullback_tuple"
    ] = [1, 3, 4, 2]
    _must_reject(lambda: TRIAL.validate_trial(wrong_inverse), "inverse-pullback")

    wrong_product = copy.deepcopy(document)
    wrong_product["backend_proposal"]["gap_export"]["group"][
        "multiplication_table"
    ][2][1] = 1
    _must_reject(lambda: TRIAL.validate_trial(wrong_product), "multiplication")

    wrong_orbit = copy.deepcopy(document)
    wrong_orbit["backend_proposal"]["gap_export"]["orbit"][0]["r_values"][0] = 1
    _must_reject(lambda: TRIAL.validate_trial(wrong_orbit), "orbit")

    wrong_stabilizer = copy.deepcopy(document)
    wrong_stabilizer["backend_proposal"]["gap_export"]["stabilizer_elements"][1] = [
        1,
        2,
        3,
        4,
    ]
    _must_reject(lambda: TRIAL.validate_trial(wrong_stabilizer), "stabilizer")

    wrong_action = copy.deepcopy(document)
    wrong_action["backend_proposal"]["gap_export"]["action_table"][0][0] = 2
    _must_reject(lambda: TRIAL.validate_trial(wrong_action), "action table")

    incomplete_preflight = copy.deepcopy(document)
    incomplete_preflight["backend_proposal"]["gap_export"]["preflight"][
        "right_action_equations"
    ] = 107
    _must_reject(lambda: TRIAL.validate_trial(incomplete_preflight), "preflight")

    false_bad_action = copy.deepcopy(document)
    false_bad_action["backend_proposal"]["gap_export"][
        "invalid_direct_pullback_action"
    ]["outcome"] = "PROVED"
    _must_reject(lambda: TRIAL.validate_trial(false_bad_action), "invalid")

    stale_replay = copy.deepcopy(document)
    stale_replay["independent_python_replay"]["orbit_order"] = 2
    _must_reject(lambda: TRIAL.validate_trial(stale_replay), "stale or tampered")

    elevated = copy.deepcopy(document)
    elevated["authority"]["equivalence"] = True
    _must_reject(lambda: TRIAL.validate_trial(elevated), "authority")

    false_source_binding = copy.deepcopy(document)
    false_source_binding["environment_boundary"]["executable_source_binding"] = {
        "outcome": "PROVED",
        "authority": True,
    }
    _must_reject(lambda: TRIAL.validate_trial(false_source_binding), "source boundary")

    wrong_program = copy.deepcopy(document)
    wrong_program["gap_program"]["sha256"] = "0" * 64
    _must_reject(lambda: TRIAL.validate_trial(wrong_program), "program provenance")

    usage_after = resource.getrusage(resource.RUSAGE_SELF)
    children_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    full_test_elapsed = time.perf_counter() - started
    document_bytes = TRIAL.canonical_bytes(document)
    measurements = {
        "build_wall_seconds": round(build_elapsed, 6),
        "full_test_wall_seconds": round(full_test_elapsed, 6),
        "self_user_cpu_seconds": round(
            usage_after.ru_utime - usage_before.ru_utime, 6
        ),
        "self_system_cpu_seconds": round(
            usage_after.ru_stime - usage_before.ru_stime, 6
        ),
        "child_user_cpu_seconds": round(
            children_after.ru_utime - children_before.ru_utime, 6
        ),
        "child_system_cpu_seconds": round(
            children_after.ru_stime - children_before.ru_stime, 6
        ),
        "child_maxrss_after_raw": children_after.ru_maxrss,
        "canonical_artifact_bytes": len(document_bytes),
    }
    print(
        "gap_orbit_stabilizer_trial_candidate_test: PROVED "
        "6 elements, 3 F/R points, 108/108 right-action laws, "
        "54 invalid-action failures, 18 Julia-replayed edges; digest=%s; resources=%s"
        % (validation["document_sha256"], json.dumps(measurements, sort_keys=True))
    )


def _gap_program_preflight_order():
    program = TRIAL.GAP_PROGRAM
    preflight = program.index("right action preflight census failed")
    bad_action = program.index("deliberately invalid right action was not rejected")
    orbit_stabilizer = program.index(
        "orbitStabilizer := OrbitStabilizer", bad_action
    )
    return preflight < bad_action < orbit_stabilizer


if __name__ == "__main__":
    main()
