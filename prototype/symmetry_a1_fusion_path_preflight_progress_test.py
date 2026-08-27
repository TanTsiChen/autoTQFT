#!/usr/bin/env python3
"""Focused exact-output control for A1 path-candidate preflight progress."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

import canonical_identity as CI


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
GENERATOR = HERE / "jl" / "symmetry_a1_s1_generate.jl"
DRIVER = HERE / "jl" / (
    "symmetry_a1_fusion_path_verifier_candidate_differential.jl")
PREFIX = b"AUTOTQFT_PROGRESS "
EXPECTED_INPUT_SHA256 = (
    "657adc8bf372b6b9dbb05c958e838463ec8fc3a6e895f89eec5c4136f22302e7")
EXPECTED_STDOUT_SHA256 = (
    "6e17fc838236cc255cda64d21ec2de5a002f082e60978981379a1de511e325f1")
EXPECTED_PHASE_TOTALS = {
    "PATH_INPUT_LOAD": 1,
    "EXACT_SPEC_VALUE_RECONSTRUCTION": 678,
    "PATH_FUSION_PREPARATION": 4,
    "PATH_F_TABLE_CLOSURE": 27_633,
    "PATH_RIGIDITY": 5,
    "PATH_ASSOCIATOR_INVERTIBILITY": 1_296,
    "PATH_PENTAGON": 13_328,
    "PATH_BRAIDED_PREPARATION": 1,
    "PATH_BRAIDED_COMMUTATIVITY": 216,
    "PATH_R_TABLE_INVERTIBILITY": 195,
    "PATH_HEXAGON": 1_568,
}


def _run(argv):
    return subprocess.run(
        argv,
        cwd=REPO,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def _events(raw):
    return [
        CI.loads_exact_json(line[len(PREFIX):].decode("utf-8"))
        for line in raw.splitlines()
        if line.startswith(PREFIX)
    ]


def main():
    julia = os.environ.get("JULIA_BIN")
    project = os.environ.get("JULIA_VERIFY_PROJECT")
    if not julia or not project:
        print(
            "symmetry_a1_fusion_path_preflight_progress_test: "
            "cheap PASS; real UNRUN")
        return

    generated = _run([
        julia,
        "--startup-file=no",
        "--history-file=no",
        "--project=" + project,
        os.fspath(GENERATOR),
        "5",
    ])
    assert generated.returncode == 0, generated.stderr.decode(
        "utf-8", "replace")
    wrapper = CI.loads_exact_json(generated.stdout.decode("utf-8"))
    assert wrapper["schema"] == "symmetry-a1-s1-primary-output@v1"
    assert wrapper["level"] == 5
    # The construction campaign transports canonical JSON with one terminal
    # newline; keep this focused input byte-identical to that durable object.
    spec_raw = CI.canonical_bytes(wrapper["spec"]) + b"\n"
    assert hashlib.sha256(spec_raw).hexdigest() == EXPECTED_INPUT_SHA256

    with tempfile.TemporaryDirectory() as temporary:
        spec_path = Path(temporary) / "level5.spec.json"
        spec_path.write_bytes(spec_raw)
        completed = _run([
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            os.fspath(DRIVER),
            "5",
            os.fspath(spec_path),
        ])
    assert completed.returncode == 0, completed.stderr.decode(
        "utf-8", "replace")
    actual_stdout_sha256 = hashlib.sha256(completed.stdout).hexdigest()
    assert actual_stdout_sha256 == EXPECTED_STDOUT_SHA256, (
        actual_stdout_sha256, EXPECTED_STDOUT_SHA256)
    assert PREFIX not in completed.stdout

    path_events = [
        event for event in _events(completed.stderr)
        if event["context"] == "PATH_CANDIDATE_DIFFERENTIAL"
    ]
    assert path_events
    phase_order = list(dict.fromkeys(event["phase"] for event in path_events))
    assert phase_order == list(EXPECTED_PHASE_TOTALS)
    for phase, total in EXPECTED_PHASE_TOTALS.items():
        rows = [event for event in path_events if event["phase"] == phase]
        assert rows[0]["state"] == "STARTED"
        assert rows[-1]["state"] == "RETURNED"
        assert rows[0]["unit_count"] == total
        assert rows[-1]["unit_count"] == total
        assert rows[-1]["unit_ordinal"] == total
        expected_kind = (
            "EXACT_VALUE" if phase == "EXACT_SPEC_VALUE_RECONSTRUCTION" else
            "VERIFIER_PREDICATE")
        for row in rows:
            assert row["unit_kind"] == expected_kind
            assert all(row[field] is False for field in (
                "scientific_authority",
                "execution_authority",
                "resume_authority",
                "standalone_authority",
            ))
    exact_return = [
        event for event in path_events
        if event["phase"] == "EXACT_SPEC_VALUE_RECONSTRUCTION"
    ][-1]
    assert "unique_values=42" in exact_return["message"]
    assert "cache_hits=636" in exact_return["message"]
    assert "cache_misses=42" in exact_return["message"]

    print(
        "symmetry_a1_fusion_path_preflight_progress_test: level5 exact "
        "stdout successor bound; 11 load/preflight/equation phases PASS")


if __name__ == "__main__":
    main()
