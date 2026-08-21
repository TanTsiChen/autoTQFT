#!/usr/bin/env python3
"""Cheap controls for the unrun real Kac rank-15 checkpoint harness."""

from __future__ import annotations

import ast
from contextlib import contextmanager, redirect_stderr, redirect_stdout
import copy
import inspect
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import kac_rank15_canonicalization_checkpoint_real_integration as REAL
import kac_rank15_external_feedback as FEEDBACK
import kac_rank15_external_feedback_test as SCAFFOLD_TEST


def _must_fail(action, text=None):
    try:
        action()
    except (REAL.KacRank15CanonicalizationIntegrationRejected, ValueError,
            RuntimeError, TypeError) as exc:
        if text is not None:
            assert text in str(exc)
        return
    raise AssertionError("off-contract Kac rank-15 real harness was accepted")


def _call_attribute(node):
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    if isinstance(node.func, ast.Name):
        return node.func.id
    return None


def _remint(checkpoint):
    checkpoint["checkpoint_id"] = FEEDBACK._checkpoint_identity(
        checkpoint["body"])
    return checkpoint


def main():
    source = inspect.getsource(REAL)
    tree = ast.parse(source)
    calls = [
        _call_attribute(node)
        for node in ast.walk(tree) if isinstance(node, ast.Call)]
    assert calls.count("_PRODUCTION_RUN_CANONICALIZATION_CHECKPOINT") == 1
    assert calls.count("run_canonicalization_checkpoint") == 0
    assert calls.count("run_full_cohort") == 0
    public_signature = inspect.signature(
        FEEDBACK.run_canonicalization_checkpoint)
    assert set(public_signature.parameters) == {
        "primary_session", "independent_session", "telemetry_probe"}
    assert all(name not in public_signature.parameters for name in (
        "fibre_worker", "record_ids", "subset", "timeout", "ram_cap",
        "rank_cap", "mapping_cap"))

    completed = subprocess.run(
        [sys.executable, "-B", os.path.abspath(REAL.__file__), "--help"],
        cwd=REAL.IMPORTED_REPO, check=False, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True)
    assert completed.returncode == 0
    assert "--run-real-checkpoint" in completed.stdout
    assert "--source-capture" in completed.stdout
    assert "--validation-derived" in completed.stdout

    binding_entered = []
    original_binding = REAL._require_execution_binding

    def forbidden_binding(**_keywords):
        binding_entered.append(True)
        raise AssertionError("default CLI entered real preflight")

    REAL._require_execution_binding = forbidden_binding
    try:
        with redirect_stderr(io.StringIO()):
            try:
                REAL.main([
                    "--repo", str(REAL.IMPORTED_REPO),
                    "--source-capture", "/not/read/capture",
                    "--validation-derived", "/not/read/derived",
                ])
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError("default CLI executed without opt-in")
    finally:
        REAL._require_execution_binding = original_binding
    assert binding_entered == []

    with tempfile.TemporaryDirectory(
            prefix="autotqft-kac-rank15-binding-control-") as temporary:
        capture = os.path.join(temporary, "capture.json")
        derived = os.path.join(temporary, "derived.json")
        Path(capture).write_text("{}\n", encoding="utf-8")
        Path(derived).write_text("{}\n", encoding="utf-8")
        environment = dict(os.environ)
        environment.update({
            REAL.RUNTIME_ENVIRONMENT_KEY: sys.executable,
            REAL.SOURCE_ENVIRONMENT_KEYS[0]: capture,
            REAL.SOURCE_ENVIRONMENT_KEYS[1]: derived,
        })
        binding = REAL._require_execution_binding(
            repo=str(REAL.IMPORTED_REPO), source_capture=capture,
            validation_derived=derived, environment=environment)
        assert binding["repo"] == os.path.realpath(REAL.IMPORTED_REPO)
        assert binding["source_capture"] == os.path.realpath(capture)
        assert binding["validation_derived"] == os.path.realpath(derived)
        assert len(binding["runtime_fingerprint_sha256"]) == 64

        changed_environment = dict(environment)
        changed_environment[REAL.SOURCE_ENVIRONMENT_KEYS[0]] = derived
        _must_fail(lambda: REAL._require_execution_binding(
            repo=str(REAL.IMPORTED_REPO), source_capture=capture,
            validation_derived=derived, environment=changed_environment),
            "source root")
        changed_environment = dict(environment)
        changed_environment[REAL.RUNTIME_ENVIRONMENT_KEY] = capture
        _must_fail(lambda: REAL._require_execution_binding(
            repo=str(REAL.IMPORTED_REPO), source_capture=capture,
            validation_derived=derived, environment=changed_environment),
            "runtime")
        _must_fail(lambda: REAL._require_execution_binding(
            repo=temporary, source_capture=capture,
            validation_derived=derived, environment=environment),
            "repository roots")

    guard = REAL._ForbiddenFibreCallpoints()
    try:
        with guard:
            FEEDBACK._run_fibre({}, {})
    except REAL.KacRank15CanonicalizationIntegrationRejected as exc:
        assert "kac_fibre_adapter" in str(exc)
    else:
        raise AssertionError("fibre code-entry guard did not poison entry")
    assert guard.entered == ("kac_fibre_adapter",)
    FEEDBACK._validate_production_route_bindings()

    synthetic = SCAFFOLD_TEST._run_checkpoint()
    public_calls = []
    original_public = FEEDBACK.run_canonicalization_checkpoint

    def fake_public(*, primary_session, independent_session,
                    telemetry_probe=None):
        public_calls.append(
            (primary_session, independent_session, telemetry_probe))
        return copy.deepcopy(synthetic)

    primary = object()
    independent = object()
    FEEDBACK.run_canonicalization_checkpoint = fake_public
    try:
        _must_fail(
            lambda: REAL._run_checkpoint_once(primary, independent),
            "production callpoint binding")
    finally:
        FEEDBACK.run_canonicalization_checkpoint = original_public
    assert public_calls == []

    validator_calls = []
    original_validator = FEEDBACK.validate_canonicalization_checkpoint

    def fake_validator(value):
        validator_calls.append(value)
        return copy.deepcopy(synthetic)

    FEEDBACK.validate_canonicalization_checkpoint = fake_validator
    try:
        _must_fail(
            lambda: REAL._strict_checkpoint(copy.deepcopy(synthetic)),
            "production callpoint binding")
    finally:
        FEEDBACK.validate_canonicalization_checkpoint = original_validator
    assert validator_calls == []

    manifest_calls = []
    original_manifest = FEEDBACK.load_manifest

    def fake_manifest(*_arguments, **_keywords):
        manifest_calls.append(True)
        return {}

    FEEDBACK.load_manifest = fake_manifest
    try:
        _must_fail(
            lambda: REAL._strict_checkpoint(copy.deepcopy(synthetic)),
            "production callpoint binding")
    finally:
        FEEDBACK.load_manifest = original_manifest
    assert manifest_calls == []
    assert REAL._strict_checkpoint(copy.deepcopy(synthetic)) == synthetic
    assert len(REAL._canonical_result_digest(synthetic)) == 64

    missing = copy.deepcopy(synthetic)
    missing["body"]["record_results"].pop()
    _remint(missing)
    _must_fail(lambda: REAL._strict_checkpoint(missing))
    fibre = copy.deepcopy(synthetic)
    fibre["body"]["ordered_pair_results"].append({})
    _remint(fibre)
    _must_fail(lambda: REAL._strict_checkpoint(fibre))
    authority = copy.deepcopy(synthetic)
    authority["body"]["authority_boundaries"][
        "category_equivalence_authority"] = True
    _remint(authority)
    _must_fail(lambda: REAL._strict_checkpoint(authority))

    commit = "a" * 40
    git_calls = []
    original_git = REAL._git

    def clean_git(arguments, repo):
        git_calls.append((tuple(arguments), repo))
        if arguments[0] == "status":
            return "# branch.oid %s\n# branch.head (detached)" % commit
        if arguments[:2] == ["rev-parse", "HEAD"]:
            return commit
        raise AssertionError("unexpected Git query")

    REAL._git = clean_git
    try:
        assert REAL._require_clean_exact_commit(
            str(REAL.IMPORTED_REPO)) == commit
        assert REAL._require_same_clean_commit(
            str(REAL.IMPORTED_REPO), commit) == commit
    finally:
        REAL._git = original_git
    assert [row[0][0] for row in git_calls] == [
        "status", "rev-parse", "status", "rev-parse"]

    lifecycle = []
    original_clean = REAL._require_clean_exact_commit
    original_same = REAL._require_same_clean_commit
    original_sessions = REAL._live_sessions
    original_once = REAL._run_checkpoint_once
    REAL._require_execution_binding = lambda **_keywords: {
        "repo": os.path.realpath(REAL.IMPORTED_REPO),
        "source_capture": "/synthetic/capture",
        "validation_derived": "/synthetic/derived",
        "runtime_fingerprint_sha256": "b" * 64,
    }
    REAL._require_clean_exact_commit = lambda repo: (
        lifecycle.append(("start", repo)) or commit)
    REAL._require_same_clean_commit = lambda repo, expected: (
        lifecycle.append(("end", repo, expected)) or expected)

    @contextmanager
    def fake_sessions(_binding):
        lifecycle.append(("sessions", "enter"))
        try:
            yield primary, independent
        finally:
            lifecycle.append(("sessions", "exit"))

    REAL._live_sessions = fake_sessions
    REAL._run_checkpoint_once = lambda left, right: (
        lifecycle.append(("checkpoint", left, right)) or
        (copy.deepcopy(synthetic), ()))
    output = io.StringIO()
    try:
        with redirect_stdout(output):
            REAL.main([
                "--repo", str(REAL.IMPORTED_REPO),
                "--source-capture", "/synthetic/capture",
                "--validation-derived", "/synthetic/derived",
                "--run-real-checkpoint",
            ])
    finally:
        REAL._require_execution_binding = original_binding
        REAL._require_clean_exact_commit = original_clean
        REAL._require_same_clean_commit = original_same
        REAL._live_sessions = original_sessions
        REAL._run_checkpoint_once = original_once
    text = output.getvalue()
    assert lifecycle[0][0] == "start"
    assert lifecycle[1:] == [
        ("sessions", "enter"),
        ("checkpoint", primary, independent),
        ("sessions", "exit"),
        ("end", os.path.realpath(REAL.IMPORTED_REPO), commit),
    ]
    for fragment in (
            "records=11", "fibre_rows=0", "fibre_calls=0",
            "fibre_callpoint_entries=0", "verdict_inert_telemetry=true",
            "result_persisted=false", "durable_replay_authority=false",
            "full_benchmark_completion_authority=false",
            "category_equivalence_authority=false",
            "scientific_authority=false"):
        assert fragment in text

    print(
        "Kac rank-15 real eleven-record canonicalization integration "
        "structural/CLI/zero-fibre controls: PASS")


if __name__ == "__main__":
    main()
