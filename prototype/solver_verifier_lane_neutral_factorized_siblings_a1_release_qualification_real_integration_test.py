#!/usr/bin/env python3
"""Cheap boundaries for the six-member real integration harness."""

from __future__ import annotations

import ast
import contextlib
import inspect
import io
from pathlib import Path
import tempfile

import solver_verifier_lane_neutral_factorized_siblings_a1_release_qualification_real_integration \
    as REAL


def rejects(action, label):
    try:
        action()
    except (OSError, RuntimeError, TypeError, ValueError):
        return
    raise AssertionError("real qualification harness accepted " + label)


class BrokenStderr:
    def write(self, _value):
        raise OSError("focused broken stderr")

    def flush(self):
        raise OSError("focused broken stderr")


def _static_scope():
    path = Path(REAL.__file__).resolve()
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    imports = {
        alias.name
        for node in tree.body if isinstance(node, ast.Import)
        for alias in node.names
    }
    assert "tempfile" not in imports
    assert "multiprocessing" not in imports
    assert "threading" not in imports
    assert "signal" not in imports
    assert "time" not in imports
    assert "object.__new__" not in source
    assert "_FACTORY_TOKEN" not in source
    assert "_TEST_TOKEN" not in source
    assert "PASS" not in source
    assert "COMPLETE" not in source
    assert '"percent"' not in source.lower()
    assert '"eta"' not in source.lower()
    assert tuple(inspect.signature(REAL.run_real).parameters) == (
        "repo", "expected_commit", "factorized_revalidation_root",
        "factorized_source_repo", "work_directory", "environment")

    expected_public_calls = {
        ("SOURCE_OUTCOME", "reopen"): 1,
        ("FACTORIZED", "build_causal_factorized_category_admission"): 1,
        ("SIBLING_SOURCE", "reopen_verified_braided_siblings"): 1,
        ("SIBLING_SOURCE", "resolve_verified_sibling_identities"): 1,
        ("SIBLING_MEMBER", "build_verified_unselected_sibling_member"): 1,
        ("A1_ATTEMPT", "supervise_a1_member"): 1,
        ("A1_PACKAGE", "build_levels_1_4_package"): 1,
        ("A1_PACKAGE", "publish_package"): 1,
        ("A1_PACKAGE", "load_package"): 1,
        ("A1_SOURCE", "execute_construction_membership"): 1,
        ("A1_PRIMARY", "execute_primary_qualification"): 1,
        ("A1_C6", "execute_independent_c6"): 1,
        ("A1_C6_ASSURANCE", "execute_c6_assurance"): 1,
        ("A1_C7", "execute_independent_c7"): 1,
        ("A1_HANDOFF", "compile_verified_category_handoff"): 1,
        ("A1_TRANSITIVE", "build_a1_transitive_closure"): 1,
        ("ADMISSION", "build_causal_factorized_siblings_a1_admission"): 1,
        ("BASIS", "build_causal_factorized_siblings_a1_release_basis"): 1,
        ("QUALIFICATION",
         "qualify_causal_factorized_siblings_a1_release_basis"): 1,
        ("QUALIFICATION",
         "validate_causal_factorized_siblings_a1_release_qualification"): 1,
    }
    observed = {key: 0 for key in expected_public_calls}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        owner = node.func.value
        if isinstance(owner, ast.Name):
            key = (owner.id, node.func.attr)
            if key in observed:
                observed[key] += 1
    assert observed == expected_public_calls

    private_attributes = sorted({
        (node.value.id, node.attr)
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and
        isinstance(node.value, ast.Name) and node.attr.startswith("_")
    })
    assert private_attributes == [
        ("A1_ATTEMPT", "_attempt_directory"),
        ("A1_ATTEMPT", "_intent_registry"),
        ("A1_ATTEMPT", "_open_completed_attempt_state"),
        ("A1_ATTEMPT", "_terminal_registry"),
        ("batch_session", "_archive"),
    ]


def _default_unrun():
    entered = []
    original = REAL.run_real

    def forbidden(**_keywords):
        entered.append(True)
        raise AssertionError("default route entered real execution")

    REAL.run_real = forbidden
    try:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            assert REAL.main([]) == 0
        assert output.getvalue().strip().endswith(
            "UNRUN (explicit --run-real required)")
        assert entered == []
    finally:
        REAL.run_real = original


def _progress_contract():
    assert len(REAL.PHASES) == 9
    assert len(set(REAL.PHASES)) == 9
    output = io.StringIO()
    with contextlib.redirect_stderr(output):
        REAL._progress(REAL.PHASES[0], "STARTED", 1)
    line = output.getvalue().strip()
    assert line.startswith(REAL.PROGRESS_PREFIX)
    event = REAL.CI.loads_exact_json(line[len(REAL.PROGRESS_PREFIX):])
    assert event["schema"] == REAL.PROGRESS_SCHEMA
    assert event["unit_count"] == 9
    assert event["unit_ordinal"] == 1
    assert event["state"] == "STARTED"
    assert all(event[field] is False for field in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority"))
    with contextlib.redirect_stderr(BrokenStderr()):
        REAL._progress(REAL.PHASES[0], "RETURNED", 1)


def _fresh_output_contract():
    with tempfile.TemporaryDirectory(
            prefix="autotqft-six-qualification-integration-focused-") as root:
        parent = Path(root)
        protected = parent / "protected"
        protected.mkdir()
        outside = parent / "outside"
        made = REAL._require_fresh_work_directory(outside, (protected,))
        assert made == Path(REAL.os.path.realpath(outside.parent)) / outside.name
        assert made.is_dir()
        rejects(
            lambda: REAL._require_fresh_work_directory(outside, (protected,)),
            "an existing output")
        rejects(
            lambda: REAL._require_fresh_work_directory(
                protected / "nested", (protected,)),
            "an output inside a protected root")


def _runtime_environment_contract():
    environment = {
        name: expected for name, expected in REAL.REPLAY_THREAD_ENVIRONMENT
        if expected is not None
    }
    REAL._require_replay_thread_environment(environment)
    for name, expected in REAL.REPLAY_THREAD_ENVIRONMENT:
        changed = dict(environment)
        if expected is None:
            changed[name] = "1"
        else:
            changed[name] = "UNSET" if expected == "1" else "1"
        rejects(
            lambda value=changed:
                REAL._require_replay_thread_environment(value),
            "a changed replay thread environment at " + name)


def main():
    _static_scope()
    _default_unrun()
    _progress_contract()
    _fresh_output_contract()
    _runtime_environment_contract()
    assert all(field.endswith("authority")
               for field in REAL.FALSE_AUTHORITIES)
    print(
        "solver_verifier_lane_neutral_factorized_siblings_a1_release_"
        "qualification_real_integration_test=PASS stages=9 "
        "public_causal_routes=20 default_unrun=true progress_fail_open=true "
        "runtime_thread_environment_exact=true authority=false")


if __name__ == "__main__":
    main()
