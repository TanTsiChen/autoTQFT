#!/usr/bin/env python3
"""Cheap/default-unrun controls for rank-four resume-plan validation."""

from __future__ import annotations

import contextlib
import inspect
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import causal_discovery_bounded_rank4_resume as RESUME
import causal_discovery_bounded_rank4_resume_real_integration as HARNESS


def _must_reject(action):
    try:
        action()
    except (HARNESS.BoundedRank4ResumeIntegrationRejected,
            RESUME.BoundedRank4ResumeRejected, SystemExit, ValueError,
            TypeError):
        return
    raise AssertionError("off-contract rank-four resume integration accepted")


def _callpoint_controls():
    entered = []

    def forged(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("forged resume integration callpoint entered")

    def patch(owner, name):
        original = getattr(owner, name)
        setattr(owner, name, forged)
        try:
            _must_reject(HARNESS._require_callpoints)
        finally:
            setattr(owner, name, original)
        assert entered == []

    def dual_patch(owner, direct_name, alias_name):
        original_direct = getattr(owner, direct_name)
        original_alias = getattr(HARNESS, alias_name)
        setattr(owner, direct_name, forged)
        setattr(HARNESS, alias_name, forged)
        try:
            _must_reject(HARNESS._require_callpoints)
        finally:
            setattr(HARNESS, alias_name, original_alias)
            setattr(owner, direct_name, original_direct)
        assert entered == []

    def alias_patch(alias_name):
        original = getattr(HARNESS, alias_name)
        setattr(HARNESS, alias_name, forged)
        try:
            _must_reject(HARNESS._require_callpoints)
        finally:
            setattr(HARNESS, alias_name, original)
        assert entered == []

    patch(HARNESS.hashlib, "sha256")
    patch(HARNESS.CI, "canonical_bytes")
    patch(HARNESS.subprocess, "run")
    patch(HARNESS.resource, "getrusage")
    patch(HARNESS.time, "perf_counter_ns")
    patch(HARNESS.time, "process_time_ns")
    patch(RESUME, "build_resume_checkpoint")
    patch(HARNESS, "_read_only_tree_fingerprint")
    for alias_name in (
            "_PRODUCTION_HASHLIB_SHA256",
            "_PRODUCTION_CI_CANONICAL_BYTES",
            "_PRODUCTION_SUBPROCESS_RUN",
            "_PRODUCTION_RESOURCE_GETRUSAGE",
            "_PRODUCTION_TIME_PERF_COUNTER_NS",
            "_PRODUCTION_TIME_PROCESS_TIME_NS"):
        alias_patch(alias_name)
    dual_patch(
        HARNESS.hashlib, "sha256", "_PRODUCTION_HASHLIB_SHA256")
    dual_patch(
        HARNESS.CI, "canonical_bytes",
        "_PRODUCTION_CI_CANONICAL_BYTES")
    dual_patch(
        HARNESS.subprocess, "run", "_PRODUCTION_SUBPROCESS_RUN")
    dual_patch(
        HARNESS.resource, "getrusage",
        "_PRODUCTION_RESOURCE_GETRUSAGE")
    dual_patch(
        HARNESS.time, "perf_counter_ns",
        "_PRODUCTION_TIME_PERF_COUNTER_NS")
    dual_patch(
        HARNESS.time, "process_time_ns",
        "_PRODUCTION_TIME_PROCESS_TIME_NS")
    dual_patch(
        RESUME, "build_resume_checkpoint", "_PRODUCTION_RESUME_BUILD")
    dual_patch(HARNESS, "_git", "_PRODUCTION_GIT")
    original_main = HARNESS.main
    original_main_alias = HARNESS._PRODUCTION_MAIN
    HARNESS.main = forged
    HARNESS._PRODUCTION_MAIN = forged
    try:
        _must_reject(lambda: original_main([]))
    finally:
        HARNESS._PRODUCTION_MAIN = original_main_alias
        HARNESS.main = original_main
    assert entered == []
    original_core = HARNESS._main_core
    original_core_alias = HARNESS._PRODUCTION_MAIN_CORE
    HARNESS._main_core = forged
    HARNESS._PRODUCTION_MAIN_CORE = forged
    try:
        _must_reject(lambda: original_main([]))
    finally:
        HARNESS._PRODUCTION_MAIN_CORE = original_core_alias
        HARNESS._main_core = original_core
    assert entered == []
    original_guard = HARNESS._PUBLIC_GUARD
    original_alias = HARNESS._PRODUCTION_PUBLIC_GUARD
    HARNESS._PUBLIC_GUARD = lambda *_args: None
    HARNESS._PRODUCTION_PUBLIC_GUARD = HARNESS._PUBLIC_GUARD
    try:
        _must_reject(lambda: HARNESS.main([]))
    finally:
        HARNESS._PRODUCTION_PUBLIC_GUARD = original_alias
        HARNESS._PUBLIC_GUARD = original_guard
    assert entered == []
    HARNESS._require_callpoints()


def main():
    signature = inspect.signature(HARNESS.main)
    assert set(signature.parameters) == {"argv"}
    completed = subprocess.run(
        [sys.executable, HARNESS.__file__, "--help"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, check=False,
        env={**os.environ,
             "PYTHONPATH": str(Path(__file__).resolve().parent)})
    assert completed.returncode == 0
    assert "--validate-resume-plan" in completed.stdout
    assert "--run-real-resume-checkpoint" not in completed.stdout
    assert "--interrupted-output" in completed.stdout
    assert "--expected-commit" in completed.stdout
    assert "--output-dir" not in completed.stdout
    assert "--subset" not in completed.stdout
    assert "--timeout" not in completed.stdout
    assert "--ram-cap" not in completed.stdout

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank4-resume-integration-cheap-",
            dir=os.path.dirname(HARNESS.REPO)) as root:
        interrupted = os.path.join(root, "interrupted")
        with contextlib.redirect_stderr(io.StringIO()):
            _must_reject(lambda: HARNESS.main([
                "--expected-commit", "0" * 40,
                "--interrupted-output", interrupted,
            ]))
        assert not os.path.lexists(interrupted)
        os.mkdir(interrupted)
        before = HARNESS._read_only_tree_fingerprint(
            interrupted, HARNESS.REPO)
        after = HARNESS._read_only_tree_fingerprint(
            interrupted, HARNESS.REPO)
        assert before == after == {
            "entry_count": 0,
            "tree_sha256": (
                "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba8"
                "73c2f11161202b945"),
        }

    _callpoint_controls()
    print(
        "causal_discovery_bounded_rank4_resume_plan_validation_test: "
        "default-unrun + read-only/no-output + exact commit/path + explicit "
        "non-executable-resume scope + no subset/cap/Julia + callpoint "
        "controls PASS")


if __name__ == "__main__":
    main()
