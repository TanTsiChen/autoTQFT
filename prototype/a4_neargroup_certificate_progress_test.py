"""Focused transport and exact-output progress for the A4 certificate lane."""

import hashlib
import json
import os
import subprocess
import tempfile
from types import SimpleNamespace

import a4_neargroup_certificate as CERTIFICATE
import a4_neargroup_certificate_test as CONTRACT_TEST
import canonical_identity as CI
import db_schema
import mult_control_a4_twisted


PREFIX = b"AUTOTQFT_PROGRESS "
WRITER_CANDIDATE_SHA256 = (
    "acd2185c98706b41b3ec5cd1dd2c26e4397c2a4fe1d023ef26042ec408e5cf3f")
REPLAYER_STDOUT_SHA256 = (
    "5cd23aff89e85c87a9f066d7facc7455687e5d3d7ce2dd63443398094ae05494")
WRITER_UNITS = {
    ("A4_NEARGROUP_WRITER_INPUT_PARENT", "ordinary-v2-parent"),
    ("A4_NEARGROUP_WRITER_INPUT_PARENT", "twisted-v2-parent"),
    (
        "A4_NEARGROUP_WRITER_SELECTOR_FREE_PARENT",
        "trivial_v4_3cocycle_class",
    ),
    (
        "A4_NEARGROUP_WRITER_SELECTOR_FREE_PARENT",
        "nontrivial_v4_3cocycle_class",
    ),
}
REPLAYER_UNITS = {
    (
        "A4_NEARGROUP_REPLAY_REPRESENTATIVE_PARENT",
        "A4_NEARGROUP__trivial_v4_h3",
    ),
    (
        "A4_NEARGROUP_REPLAY_REPRESENTATIVE_PARENT",
        "A4_NEARGROUP__nontrivial_v4_h3",
    ),
}


def _fixture_bytes():
    with open(CERTIFICATE.FIXTURE, "rb") as handle:
        return handle.read()


def _fixture_document():
    return CI.loads_exact_json(_fixture_bytes().decode("utf-8"))


def _events(raw):
    return [
        CI.loads_exact_json(line[len(PREFIX):].decode("utf-8"))
        for line in raw.splitlines()
        if line.startswith(PREFIX)
    ]


def _assert_events(raw, lane, expected_units):
    events = _events(raw)
    assert events
    grouped = {}
    for event in events:
        assert event["schema"] == (
            "scientific-operational-progress-event@v1-candidate")
        assert event["lane"] == lane
        assert event["phase"] in {
            "EXACT_SPEC_VALUE_RECONSTRUCTION",
            "MATRIX_ASSOCIATOR_INVERTIBILITY",
            "MATRIX_PENTAGON",
        }, event["phase"]
        assert event["unit_kind"] == (
            "EXACT_VALUE"
            if event["phase"] == "EXACT_SPEC_VALUE_RECONSTRUCTION"
            else "EQUATION_PREDICATE"
        )
        assert all(event[field] is False for field in (
            "scientific_authority",
            "execution_authority",
            "resume_authority",
            "standalone_authority",
        ))
        key = (event["context"], event["unit_id"])
        grouped.setdefault(key, []).append(event)
    assert set(grouped) == expected_units
    for rows in grouped.values():
        by_phase = {}
        for row in rows:
            by_phase.setdefault(row["phase"], []).append(row)
        assert {
            "MATRIX_ASSOCIATOR_INVERTIBILITY",
            "MATRIX_PENTAGON",
        } <= set(by_phase) <= {
            "EXACT_SPEC_VALUE_RECONSTRUCTION",
            "MATRIX_ASSOCIATOR_INVERTIBILITY",
            "MATRIX_PENTAGON",
        }
        for phase_rows in by_phase.values():
            assert phase_rows[0]["state"] == "STARTED"
            assert phase_rows[-1]["state"] == "RETURNED"
            assert phase_rows[-1]["unit_count"] > 0
            assert (
                phase_rows[-1]["unit_ordinal"] ==
                phase_rows[-1]["unit_count"]
            )


def _assert_python_transport():
    fixture = _fixture_bytes()
    original_writer_run = CERTIFICATE.subprocess.run
    original_replay_run = CONTRACT_TEST.subprocess.run
    calls = []

    def fake_writer(argv, **kwargs):
        calls.append(("writer", tuple(argv), dict(kwargs)))
        with open(argv[-1], "wb") as handle:
            handle.write(fixture)
        return SimpleNamespace(returncode=0)

    valid_result = {
        "artifact": "valid.json",
        "outcome": "CERTIFICATE_PROVED",
    }

    def fake_replayer(argv, **kwargs):
        calls.append(("replayer", tuple(argv), dict(kwargs)))
        return SimpleNamespace(stdout=json.dumps(valid_result) + "\n")

    old_julia = os.environ.get("JULIA_BIN")
    old_project = os.environ.get("JULIA_VERIFY_PROJECT")
    try:
        os.environ["JULIA_BIN"] = "/focused/fake/julia"
        os.environ["JULIA_VERIFY_PROJECT"] = "/focused/fake/project"
        CERTIFICATE.subprocess.run = fake_writer
        assert CERTIFICATE.build_candidate() == fixture
        CONTRACT_TEST.subprocess.run = fake_replayer
        assert CONTRACT_TEST._replay(
            [("valid", _fixture_document())]) == [valid_result]
    finally:
        CERTIFICATE.subprocess.run = original_writer_run
        CONTRACT_TEST.subprocess.run = original_replay_run
        if old_julia is None:
            os.environ.pop("JULIA_BIN", None)
        else:
            os.environ["JULIA_BIN"] = old_julia
        if old_project is None:
            os.environ.pop("JULIA_VERIFY_PROJECT", None)
        else:
            os.environ["JULIA_VERIFY_PROJECT"] = old_project

    writer = calls[0][2]
    assert "capture_output" not in writer
    assert "stdout" not in writer
    assert "stderr" not in writer
    replayer = calls[1][2]
    assert replayer["stdout"] is subprocess.PIPE
    assert replayer["stderr"] is None
    assert replayer["text"] is True
    assert replayer["check"] is True
    assert "capture_output" not in replayer


def _assert_real_writer(julia, project):
    with tempfile.TemporaryDirectory() as temporary:
        twisted_path = os.path.join(temporary, "twisted-v2.json")
        output_path = os.path.join(temporary, "certificate.json")
        with open(twisted_path, "w", encoding="utf-8") as handle:
            json.dump(
                db_schema.validate_spec_v2(
                    mult_control_a4_twisted.build()),
                handle,
                sort_keys=True,
            )
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                CERTIFICATE.WRITER,
                twisted_path,
                output_path,
            ],
            cwd=CERTIFICATE.ROOT,
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        with open(output_path, "rb") as handle:
            candidate = handle.read()
    assert completed.returncode == 0, completed.stderr.decode(
        "utf-8", "replace")
    assert completed.stdout == b""
    assert (
        b"a4 near-group certificate writer: "
        b"two exact selector-free parent classes emitted\n"
        in completed.stderr)
    published_candidate = candidate + b"\n"
    assert hashlib.sha256(published_candidate).hexdigest() == (
        WRITER_CANDIDATE_SHA256)
    assert published_candidate == _fixture_bytes()
    assert PREFIX not in completed.stdout
    _assert_events(
        completed.stderr,
        "a4_neargroup_certificate_writer",
        WRITER_UNITS,
    )


def _assert_real_replayer(julia, project):
    completed = subprocess.run(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            CONTRACT_TEST.REPLAYER,
            CERTIFICATE.FIXTURE,
        ],
        cwd=CERTIFICATE.ROOT,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert completed.returncode == 0, completed.stderr.decode(
        "utf-8", "replace")
    assert hashlib.sha256(completed.stdout).hexdigest() == (
        REPLAYER_STDOUT_SHA256)
    assert PREFIX not in completed.stdout
    result = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    assert result["outcome"] == "CERTIFICATE_PROVED"
    _assert_events(
        completed.stderr,
        "a4_neargroup_certificate_replay",
        REPLAYER_UNITS,
    )


def main():
    _assert_python_transport()
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        print("a4_neargroup_certificate_progress_test: cheap PASS; real UNRUN")
        return
    _assert_real_writer(julia, project)
    _assert_real_replayer(julia, project)
    print(
        "a4_neargroup_certificate_progress_test: transport and "
        "real exact-output progress PASS")


if __name__ == "__main__":
    main()
