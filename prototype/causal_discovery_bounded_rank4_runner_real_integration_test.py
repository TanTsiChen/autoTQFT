#!/usr/bin/env python3
"""Cheap controls for the default-unrun real rank-four harness."""

from __future__ import annotations

import inspect
import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import causal_discovery_bounded_rank4_runner as RANK4
import causal_discovery_bounded_rank4_runner_real_integration as HARNESS


def _must_fail(action, label):
    try:
        action()
    except (HARNESS.BoundedRank4RealIntegrationRejected,
            RANK4.BoundedRank4RunnerRejected, SystemExit, ValueError):
        return
    raise AssertionError("rank-four real harness accepted " + label)


def main():
    signature = inspect.signature(RANK4.run)
    assert set(signature.parameters) == {"output_dir", "repo", "environment"}
    assert all(name not in signature.parameters for name in (
        "record_ids", "subset", "first_ordinal", "timeout", "ram_cap",
        "candidate_cap", "rank_cap", "expected_outcomes", "kb_dir",
        "external_database"))

    completed = subprocess.run(
        [sys.executable, HARNESS.__file__, "--help"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, check=False,
        env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)})
    assert completed.returncode == 0
    assert "--run-real-rank4" in completed.stdout
    assert "--output-dir" in completed.stdout
    assert "--subset" not in completed.stdout
    assert "--timeout" not in completed.stdout

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank4-real-harness-cheap-") as root:
        absent = os.path.join(root, "absent-output")
        with contextlib.redirect_stderr(io.StringIO()):
            _must_fail(
                lambda: HARNESS.main(["--output-dir", absent]),
                "a default run without the explicit real flag")
        assert not os.path.lexists(absent)

        existing = os.path.join(root, "existing")
        os.mkdir(existing)
        _must_fail(
            lambda: HARNESS._require_fresh_external_output(
                existing, RANK4.REPO),
            "an existing output root")
        assert HARNESS._require_fresh_external_output(
            absent, RANK4.REPO) == os.path.realpath(absent)
        _must_fail(
            lambda: HARNESS._require_fresh_external_output(
                os.path.join(RANK4.REPO, "rank4-real-output"), RANK4.REPO),
            "an output inside the repository")

    entered = []

    def forged(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("forged callpoint entered real rank-four harness")

    def rejected_patch(owner, name):
        original = getattr(owner, name)
        setattr(owner, name, forged)
        try:
            _must_fail(
                HARNESS._require_callpoints,
                "a replaced production callpoint " + name)
        finally:
            setattr(owner, name, original)
        assert entered == []

    def rejected_dual_patch(definition_name, alias_name):
        original_definition = getattr(RANK4, definition_name)
        original_alias = getattr(HARNESS, alias_name)
        setattr(RANK4, definition_name, forged)
        setattr(HARNESS, alias_name, forged)
        try:
            _must_fail(
                HARNESS._require_callpoints,
                "a reminted production callpoint " + definition_name)
        finally:
            setattr(HARNESS, alias_name, original_alias)
            setattr(RANK4, definition_name, original_definition)
        assert entered == []

    for name in (
            "run", "_require_repository", "_require_julia_project",
            "_source_blind_environment", "_load_exact", "validate_result"):
        rejected_patch(RANK4, name)
    rejected_dual_patch("run", "_PRODUCTION_RUN")
    rejected_dual_patch("validate_result", "_PRODUCTION_VALIDATE_RESULT")
    HARNESS._require_callpoints()

    print(
        "causal_discovery_bounded_rank4_runner_real_integration_test: "
        "default-unrun flag + no subset/cap + external fresh output + "
        "production callpoint controls PASS")


if __name__ == "__main__":
    main()
