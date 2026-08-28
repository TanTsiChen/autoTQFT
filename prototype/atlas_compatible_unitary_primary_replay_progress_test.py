"""Focused transport and exact Z2 compatible-unitary replay progress."""

import hashlib
import os
import subprocess
import tempfile
from types import SimpleNamespace

import atlas_compatible_unitary_primary_artifact as UNITARY
import canonical_identity as CI


PREFIX = b"AUTOTQFT_PROGRESS "
EXPECTED_STDOUT_SHA256 = (
    "88819cbc51f2e505de23513b9fc9d68b30c785314e0ec7dcaf3d595957a2bea3")
EXPECTED_CONTEXT = "ATLAS_COMPATIBLE_UNITARY_BRAIDED_PARENT_REPLAY"
EXPECTED_UNIT_ID = "braided-parent-replay"


def _z2_inputs():
    one = {"rat": [1, 1]}
    spec = {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "compatible-unitary-progress-z2",
        "cat": "compatible-unitary-progress-z2",
        "labels": ["0", "1"],
        "unit": "0",
        "N": [
            [str(a), str(b), str((a + b) % 2), 1]
            for a in range(2) for b in range(2)
        ],
        "F": {
            "1|1|1|1|0|0|1|1|1|1": one,
        },
        "R": {
            "1|1|0|1|1": one,
        },
        "unrecognised": [],
        "multiplicity_free": True,
    }
    witness = {
        "schema": UNITARY.REPLAY_INPUT_SCHEMA,
        "theta": {label: one for label in spec["labels"]},
        "gram_entries": [
            {"a": a, "b": b, "c": c, "value": one}
            for a, b, c, multiplicity in spec["N"]
            if multiplicity > 0
        ],
    }
    return spec, witness


def _fake_receipt():
    return {
        "schema": UNITARY.REPLAY_SCHEMA,
        "braided_parent_replayed": True,
        "complete_scalar_metric_coordinate_universe": True,
        "metric_coordinate_count": 4,
        "parent_metric_witness": {
            "checker": "Verify.verify_compatible_unitary_witness_v2",
            "outcome": "PROVED",
            "detail": "focused fake parent",
            "evidence": {
                "compatible_unitarity": True,
                "metric_model": UNITARY.METRIC_MODEL,
                "conjugation": UNITARY.CONJUGATION_EMBEDDING,
                "braiding_isometry_checked": True,
                "negative_scope": "candidate_witness_only",
            },
        },
        "unitary_ribbon_child": {
            "checker": UNITARY.CHILD_CHECKER,
            "outcome": "PROVED",
            "detail": "focused fake child",
            "evidence": {
                "parent_unitarizability": "PROVED",
                "child_compatible_unitarity": "PROVED",
                "unitary_ribbon_compatibility": True,
                "identification_profile": UNITARY.IDENTIFICATION_PROFILE,
                "drinfeld_lineage_convention":
                    UNITARY.BALANCED.DRINFELD_LINEAGE_CONVENTION,
                "product_authority": False,
            },
        },
        "metric_existence_search_computed": False,
        "metric_orbit_quotient_computed": False,
        "global_refinement_enumeration_computed": False,
        "independent_mathematical_replay": False,
        "released_authority": False,
        "product_authority": False,
    }


def _assert_python_transport():
    spec, witness = _z2_inputs()
    receipt = _fake_receipt()
    original_transport = UNITARY._replay_transport
    original_run = UNITARY.subprocess.run
    old_julia = os.environ.get("JULIA_BIN")
    old_project = os.environ.get("JULIA_VERIFY_PROJECT")
    calls = []

    def fake_run(argv, **kwargs):
        calls.append((tuple(argv), dict(kwargs)))
        with open(argv[-2], "rb") as handle:
            assert handle.read() == CI.canonical_bytes(spec)
        with open(argv[-1], "rb") as handle:
            assert handle.read() == CI.canonical_bytes(witness)
        return SimpleNamespace(
            returncode=0,
            stdout=CI.canonical_bytes(receipt).decode("utf-8"),
            stderr=None,
        )

    try:
        os.environ["JULIA_BIN"] = "/focused/fake/julia"
        os.environ["JULIA_VERIFY_PROJECT"] = "/focused/fake/project"
        UNITARY._replay_transport = lambda _logical: (
            spec, witness, ["0", "1"], ["0", "1"])
        UNITARY.subprocess.run = fake_run
        logical = {"payload": {"gram_coordinates": [None] * 4}}
        assert UNITARY._run_replay(logical) == receipt
        assert len(calls) == 1
        argv, kwargs = calls[0]
        assert argv[-3] == UNITARY.JULIA_DRIVER
        assert kwargs["stdout"] is subprocess.PIPE
        assert kwargs["stderr"] is None
        assert kwargs["text"] is True
        assert kwargs["check"] is False
        assert "capture_output" not in kwargs

        UNITARY.subprocess.run = lambda _argv, **_kwargs: SimpleNamespace(
            returncode=7, stdout="", stderr=None)
        try:
            UNITARY._run_replay(logical)
        except RuntimeError as failure:
            assert str(failure).endswith("return code 7")
        else:
            raise AssertionError(
                "nonzero compatible-unitary replay was accepted")
    finally:
        UNITARY._replay_transport = original_transport
        UNITARY.subprocess.run = original_run
        if old_julia is None:
            os.environ.pop("JULIA_BIN", None)
        else:
            os.environ["JULIA_BIN"] = old_julia
        if old_project is None:
            os.environ.pop("JULIA_VERIFY_PROJECT", None)
        else:
            os.environ["JULIA_VERIFY_PROJECT"] = old_project


def _progress_events(stderr):
    return [
        CI.loads_exact_json(line[len(PREFIX):].decode("utf-8"))
        for line in stderr.splitlines()
        if line.startswith(PREFIX)
    ]


def _assert_real_driver():
    spec, witness = _z2_inputs()
    with tempfile.TemporaryDirectory() as temporary:
        spec_path = os.path.join(temporary, "parent.spec.json")
        witness_path = os.path.join(temporary, "metric-witness.json")
        with open(spec_path, "wb") as handle:
            handle.write(CI.canonical_bytes(spec))
        with open(witness_path, "wb") as handle:
            handle.write(CI.canonical_bytes(witness))
        completed = subprocess.run(
            [
                os.environ["JULIA_BIN"],
                "--startup-file=no",
                "--history-file=no",
                "--project=" + os.environ["JULIA_VERIFY_PROJECT"],
                UNITARY.JULIA_DRIVER,
                spec_path,
                witness_path,
            ],
            cwd=UNITARY._REPO,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    assert completed.returncode == 0, completed.stderr.decode(
        "utf-8", "replace")
    assert hashlib.sha256(completed.stdout).hexdigest() == (
        EXPECTED_STDOUT_SHA256)
    assert PREFIX not in completed.stdout
    replay = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    assert replay["parent_metric_witness"]["outcome"] == "PROVED"
    assert replay["unitary_ribbon_child"]["outcome"] == "PROVED"

    events = _progress_events(completed.stderr)
    assert events
    assert {event["context"] for event in events} == {EXPECTED_CONTEXT}
    assert {event["unit_id"] for event in events} == {EXPECTED_UNIT_ID}
    assert {event["phase"] for event in events} == {
        "EXACT_SPEC_VALUE_RECONSTRUCTION",
        "MATRIX_ASSOCIATOR_INVERTIBILITY",
        "MATRIX_PENTAGON", "MATRIX_HEXAGON"}
    grouped = {}
    for event in events:
        assert event["schema"] == (
            "scientific-operational-progress-event@v1-candidate")
        assert event["lane"] == "atlas_compatible_unitary_primary_replay"
        assert event["unit_kind"] == (
            "EXACT_VALUE"
            if event["phase"] == "EXACT_SPEC_VALUE_RECONSTRUCTION"
            else "EQUATION_PREDICATE")
        assert all(event[field] is False for field in (
            "scientific_authority", "execution_authority",
            "resume_authority", "standalone_authority"))
        grouped.setdefault(event["phase"], []).append(event)
    for rows in grouped.values():
        assert rows[0]["state"] == "STARTED"
        assert rows[-1]["state"] == "RETURNED"
        assert rows[-1]["unit_ordinal"] == rows[-1]["unit_count"]


def main():
    _assert_python_transport()
    with open(UNITARY.JULIA_DRIVER, encoding="utf-8") as handle:
        driver_source = handle.read()
    assert 'include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))' in (
        driver_source)
    if not os.environ.get("JULIA_BIN") or not os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        print(
            "atlas_compatible_unitary_primary_replay_progress_test: "
            "cheap PASS; real UNRUN")
        return
    _assert_real_driver()
    print(
        "atlas_compatible_unitary_primary_replay_progress_test: Python "
        "routing and real exact-output progress PASS")


if __name__ == "__main__":
    main()
