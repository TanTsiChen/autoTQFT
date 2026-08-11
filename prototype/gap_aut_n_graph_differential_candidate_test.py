"""Focused exact, adversarial, and nonterminal tests for the Aut(N) trial."""

import copy
import json
import os
import resource
import subprocess
import time
from unittest import mock

import gap_aut_n_graph_differential_candidate as TRIAL


def _must_reject(operation, fragment=None):
    try:
        operation()
    except TRIAL.TrialValidationError as exc:
        if fragment is not None:
            assert fragment in str(exc), str(exc)
        return
    raise AssertionError("invalid Aut(N) trial input was accepted")


def _assert_no_machine_path(document, gap_bin):
    encoded = TRIAL.canonical_bytes(document).decode("ascii")
    assert os.path.realpath(gap_bin) not in encoded
    assert "/Users/" not in encoded
    for package in document["backend_proposal"]["gap_export"]["loaded_packages"]:
        assert all("/" not in value and "\\" not in value for value in package.values())


def _completed(stdout, returncode=0, stderr=""):
    return subprocess.CompletedProcess(
        ["test-gap"], returncode, stdout=stdout, stderr=stderr
    )


def main():
    gap_bin = os.environ.get("GAP_BIN")
    assert gap_bin, "source .autotqft/env.local before this permanent-environment test"
    assert os.path.isfile(gap_bin) and os.access(gap_bin, os.X_OK)

    usage_before = resource.getrusage(resource.RUSAGE_SELF)
    children_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = time.perf_counter()
    document = TRIAL.build_trial(gap_bin)
    repeated_document = TRIAL.build_trial(gap_bin)
    elapsed = time.perf_counter() - started
    usage_after = resource.getrusage(resource.RUSAGE_SELF)
    children_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    validation = TRIAL.validate_trial(document)
    assert TRIAL.canonical_bytes(repeated_document) == TRIAL.canonical_bytes(document)

    assert validation["outcome"] == "PROVED_DIFFERENTIAL"
    assert document["authority"] == {
        "status": "proposal-trial-only",
        "aut_n": False,
        "category": False,
        "equivalence": False,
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
    assert document["environment_boundary"]["authenticated_production_environment"] == "OPEN"
    assert document["backend_proposal"]["outcome"] == "PROPOSAL"
    export = document["backend_proposal"]["gap_export"]
    assert export["core"] == {"name": "GAP", "version": "4.16.0"}
    assert export["backend"] == {
        "outcome": "AVAILABLE",
        "package": "ferret",
        "version": "1.0.16",
        "method": "Solve-ConStabilize-OnDirectedGraph",
    }
    assert export["loaded_packages"] == [
        {"record_name": "ferret", "declared_name": "ferret", "version": "1.0.16"},
        {"record_name": "gapdoc", "declared_name": "GAPDoc", "version": "1.6.10"},
        {"record_name": "primgrp", "declared_name": "PrimGrp", "version": "4.0.2"},
        {"record_name": "smallgrp", "declared_name": "SmallGrp", "version": "1.5.4"},
        {"record_name": "transgrp", "declared_name": "TransGrp", "version": "3.6.5"},
    ]

    replay = document["independent_replay"]
    assert replay["outcome"] == "PROVED_DIFFERENTIAL"
    assert replay["gap_export_sha256"] == TRIAL.canonical_sha256(export)
    assert replay["coverage"] == {
        "subjects": 4,
        "all_unit_constraints": True,
        "all_duals": True,
        "all_n_coordinates": 408,
        "all_automorphism_elements": True,
        "truncation": "none",
    }
    expected_orders = {"vec_z4": 2, "vec_v4": 6, "rep_a4": 2, "vec_s3": 6}
    expected_permutations = {
        "vec_z4": [
            ["1", "a", "b", "c"],
            ["1", "c", "b", "a"],
        ],
        "vec_v4": [
            ["1", "e", "m", "f"],
            ["1", "e", "f", "m"],
            ["1", "m", "e", "f"],
            ["1", "m", "f", "e"],
            ["1", "f", "e", "m"],
            ["1", "f", "m", "e"],
        ],
        "rep_a4": [
            ["1", "1p", "1pp", "3"],
            ["1", "1pp", "1p", "3"],
        ],
        "vec_s3": [
            ["e", "r", "r2", "s", "t", "u"],
            ["e", "r", "r2", "t", "u", "s"],
            ["e", "r", "r2", "u", "s", "t"],
            ["e", "r2", "r", "s", "u", "t"],
            ["e", "r2", "r", "t", "s", "u"],
            ["e", "r2", "r", "u", "t", "s"],
        ],
    }
    for identifier, result in replay["subjects"].items():
        assert result["outcome"] == "PROVED"
        assert result["gap_graph_group_order"] == expected_orders[identifier]
        assert result["repo_exhaustive_oracle_order"] == expected_orders[identifier]
        assert result["element_for_element_match"] is True
        assert result["projection_kernel_trivial"] is True
        assert result["unit_all_n_and_dual_replayed"] is True
        assert result["complete_permutations"] == expected_permutations[identifier]

    encoding_census = {
        encoding["subject_identifier"]: (
            encoding["vertex_count"],
            len(encoding["edges"]),
            len(encoding["colour_classes"]),
        )
        for encoding in document["encodings"]
    }
    assert encoding_census == {
        "vec_z4": (260, 384, 7),
        "vec_v4": (260, 384, 7),
        "rep_a4": (260, 384, 8),
        "vec_s3": (870, 1296, 7),
    }
    assert sum(value[0] for value in encoding_census.values()) == 1650
    assert sum(value[1] for value in encoding_census.values()) == 2448
    assert sum(expected_orders.values()) == 16
    _assert_no_machine_path(document, gap_bin)

    # Required semantic features are checked structurally, not trusted from flags.
    subject = document["subjects"][0]
    for omission in (
        "unit",
        "left_input",
        "right_input",
        "output",
        "coefficient_colours",
    ):
        adversarial = TRIAL.build_encoding(subject, omitted={omission})
        _must_reject(
            lambda graph=adversarial: TRIAL.validate_encoding(subject, graph),
            "omits a required semantic feature",
        )
        lying = copy.deepcopy(adversarial)
        lying["feature_contract"] = copy.deepcopy(TRIAL.REQUIRED_FEATURES)
        _must_reject(lambda graph=lying: TRIAL.validate_encoding(subject, graph))

    # Missing, failed, partial, malformed, and unsupported backends stay nonterminal.
    no_binary = TRIAL.build_trial("")
    assert TRIAL.validate_trial(no_binary)["outcome"] == "NONTERMINAL"
    assert no_binary["backend_proposal"] == {
        "outcome": "NONTERMINAL",
        "reason_code": "GAP_BIN_MISSING",
        "empty_aut_n_claim": False,
        "completeness_claim": False,
    }

    program = TRIAL.make_gap_program(document["encodings"])
    with mock.patch.object(TRIAL.subprocess, "run", side_effect=OSError("test")):
        missing = TRIAL.run_gap_backend("test-gap", program)
    assert missing["outcome"] == "NONTERMINAL"
    assert missing["empty_aut_n_claim"] is False
    assert missing["completeness_claim"] is False

    partial = TRIAL.PROTOCOL_MAGIC + "\nCORE|4.16.0\n"
    with mock.patch.object(
        TRIAL.subprocess, "run", return_value=_completed(partial, 1, "test failure")
    ):
        failed = TRIAL.run_gap_backend("test-gap", program)
    assert failed["outcome"] == "NONTERMINAL"
    assert failed["reason_code"] == "GAP_PROCESS_FAILED"
    assert failed["partial_stdout_consumed"] is False

    with mock.patch.object(
        TRIAL.subprocess, "run", return_value=_completed("malformed")
    ):
        malformed = TRIAL.run_gap_backend("test-gap", program)
    assert malformed["outcome"] == "NONTERMINAL"
    assert malformed["reason_code"] == "GAP_OUTPUT_MALFORMED"
    assert malformed["partial_stdout_consumed"] is False

    unsupported_output = "\n".join(
        [
            TRIAL.PROTOCOL_MAGIC,
            "CORE|4.16.0",
            "BACKEND|UNSUPPORTED|ferret-load-failed",
            "PACKAGE|gapdoc|GAPDoc|1.6.10",
            "END",
            "",
        ]
    )
    with mock.patch.object(
        TRIAL.subprocess, "run", return_value=_completed(unsupported_output)
    ):
        unsupported = TRIAL.run_gap_backend("test-gap", program)
    assert unsupported["outcome"] == "NONTERMINAL"
    assert unsupported["reason_code"] == "FERRET_UNSUPPORTED"
    assert "subjects" not in unsupported

    unaudited = copy.deepcopy(document)
    unaudited["backend_proposal"]["gap_export"]["core"]["version"] = "4.15.0"
    unaudited["independent_replay"] = TRIAL._replay_document(
        unaudited["subjects"],
        unaudited["encodings"],
        unaudited["backend_proposal"],
    )
    assert TRIAL.validate_trial(unaudited)["outcome"] == "NONTERMINAL"
    assert unaudited["independent_replay"]["reason_code"] == "UNAUDITED_GAP_VERSION"

    for mutation in ("missing", "wrong-version"):
        inconsistent_package = copy.deepcopy(document)
        packages = inconsistent_package["backend_proposal"]["gap_export"][
            "loaded_packages"
        ]
        ferret = next(
            package for package in packages if package["record_name"] == "ferret"
        )
        if mutation == "missing":
            packages.remove(ferret)
        else:
            ferret["version"] = "0.0.0"
        inconsistent_package["independent_replay"] = TRIAL._replay_document(
            inconsistent_package["subjects"],
            inconsistent_package["encodings"],
            inconsistent_package["backend_proposal"],
        )
        assert TRIAL.validate_trial(inconsistent_package)["outcome"] == "NONTERMINAL"
        assert inconsistent_package["independent_replay"]["reason_code"] == (
            "FERRET_PACKAGE_PROVENANCE_MISMATCH"
        )

    # Scientific coordinates, backend elements, program, and authority are bound.
    wrong_n = copy.deepcopy(document)
    wrong_n["subjects"][0]["dense_n"][0] += 1
    _must_reject(lambda: TRIAL.validate_trial(wrong_n))

    wrong_colour = copy.deepcopy(document)
    wrong_colour["encodings"][0]["vertex_colours"][0] = "object"
    _must_reject(lambda: TRIAL.validate_trial(wrong_colour))

    wrong_backend_element = copy.deepcopy(document)
    rows = wrong_backend_element["backend_proposal"]["gap_export"]["subjects"][0][
        "object_image_permutations"
    ]
    rows[0] = rows[1]
    _must_reject(lambda: TRIAL.validate_trial(wrong_backend_element), "stale or tampered")

    wrong_program = copy.deepcopy(document)
    wrong_program["gap_program"]["instantiated_sha256"] = "0" * 64
    _must_reject(lambda: TRIAL.validate_trial(wrong_program), "program provenance")

    elevated = copy.deepcopy(document)
    elevated["authority"]["equivalence"] = True
    _must_reject(lambda: TRIAL.validate_trial(elevated), "authority")

    false_source_binding = copy.deepcopy(document)
    false_source_binding["environment_boundary"]["executable_source_binding"] = {
        "outcome": "PROVED",
        "authority": True,
    }
    _must_reject(lambda: TRIAL.validate_trial(false_source_binding), "source boundary")

    document_bytes = TRIAL.canonical_bytes(document)
    measurements = {
        "wall_seconds": round(elapsed, 6),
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
        "gap_aut_n_graph_differential_candidate_test: PROVED "
        "4 faithful coloured graphs, 16/16 Aut(N) elements, 408 complete N "
        "coordinates; digest=%s; resources=%s"
        % (validation["document_sha256"], json.dumps(measurements, sort_keys=True))
    )


if __name__ == "__main__":
    main()
