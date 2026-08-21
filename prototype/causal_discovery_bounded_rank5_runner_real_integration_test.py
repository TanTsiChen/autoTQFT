#!/usr/bin/env python3
"""Cheap controls for the default-unrun real rank-five harness."""

from __future__ import annotations

import inspect
import contextlib
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import canonical_identity as CI
import causal_discovery_bounded_rank5_runner as RANK5
import causal_discovery_bounded_rank5_runner_real_integration as HARNESS


def _must_fail(action, label):
    try:
        action()
    except (HARNESS.BoundedRank5RealIntegrationRejected,
            RANK5.BoundedRank5RunnerRejected, SystemExit, ValueError):
        return
    raise AssertionError("rank-five real harness accepted " + label)


def main():
    signature = inspect.signature(RANK5.run)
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
    assert "--run-real-rank5" in completed.stdout
    assert "--output-dir" in completed.stdout
    assert "--subset" not in completed.stdout
    assert "--timeout" not in completed.stdout

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank5-real-harness-cheap-") as root:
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
                existing, RANK5.REPO),
            "an existing output root")
        assert HARNESS._require_fresh_external_output(
            absent, RANK5.REPO) == os.path.realpath(absent)
        _must_fail(
            lambda: HARNESS._require_fresh_external_output(
                os.path.join(RANK5.REPO, "rank5-real-output"), RANK5.REPO),
            "an output inside the repository")

    entered = []
    frozen_harness_main = HARNESS.main
    frozen_runner_run = RANK5.run

    def forged(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("forged callpoint entered real rank-five harness")

    def noop(*_args, **_kwargs):
        return None

    def invoke_harness_public(label):
        with tempfile.TemporaryDirectory(
                prefix="autotqft-rank5-harness-binding-") as root:
            output = os.path.join(root, "output")
            with contextlib.redirect_stderr(io.StringIO()):
                _must_fail(
                    lambda: frozen_harness_main(["--output-dir", output]),
                    label)
            assert not os.path.lexists(output)

    def invoke_runner_public(label):
        with tempfile.TemporaryDirectory(
                prefix="autotqft-rank5-runner-binding-") as root:
            output = os.path.join(root, "output")
            _must_fail(
                lambda: frozen_runner_run(
                    output_dir=output, environment={}), label)
            assert not os.path.lexists(output)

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
        original_definition = getattr(RANK5, definition_name)
        original_alias = getattr(HARNESS, alias_name)
        setattr(RANK5, definition_name, forged)
        setattr(HARNESS, alias_name, forged)
        try:
            _must_fail(
                HARNESS._require_callpoints,
                "a reminted production callpoint " + definition_name)
        finally:
            setattr(HARNESS, alias_name, original_alias)
            setattr(RANK5, definition_name, original_definition)
        assert entered == []

    for name in (
            "run", "_require_repository", "_require_julia_project",
            "_source_blind_environment", "_load_exact", "validate_result"):
        rejected_patch(RANK5, name)
    rejected_dual_patch("run", "_PRODUCTION_RUN")
    rejected_dual_patch("validate_result", "_PRODUCTION_VALIDATE_RESULT")
    HARNESS._require_callpoints()

    def rejected_harness_binding(definition_name, alias_name):
        original_definition = getattr(HARNESS, definition_name)
        original_alias = getattr(HARNESS, alias_name)
        for replace_definition, replace_alias in (
                (True, False), (False, True), (True, True)):
            if replace_definition:
                setattr(HARNESS, definition_name, forged)
            if replace_alias:
                setattr(HARNESS, alias_name, forged)
            try:
                invoke_harness_public(
                    "a replaced harness helper " + definition_name)
            finally:
                setattr(HARNESS, definition_name, original_definition)
                setattr(HARNESS, alias_name, original_alias)
            assert entered == []

    for definition_name, alias_name in (
            ("_git", "_PRODUCTION_GIT"),
            ("_require_clean_exact_commit",
             "_PRODUCTION_REQUIRE_CLEAN_EXACT_COMMIT"),
            ("_require_same_clean_commit",
             "_PRODUCTION_REQUIRE_SAME_CLEAN_COMMIT"),
            ("_require_fresh_external_output",
             "_PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT"),
            ("_assert_complete_result",
             "_PRODUCTION_ASSERT_COMPLETE_RESULT"),
            ("_usage_snapshot", "_PRODUCTION_USAGE_SNAPSHOT"),
            ("_main_core", "_PRODUCTION_MAIN_CORE")):
        rejected_harness_binding(definition_name, alias_name)

    original_guard = HARNESS._require_callpoints
    original_guard_alias = HARNESS._PRODUCTION_REQUIRE_CALLPOINTS
    for replace_guard, replace_alias in (
            (True, False), (False, True), (True, True)):
        if replace_guard:
            HARNESS._require_callpoints = noop
        if replace_alias:
            HARNESS._PRODUCTION_REQUIRE_CALLPOINTS = noop
        try:
            invoke_harness_public("a no-op harness guard")
        finally:
            HARNESS._require_callpoints = original_guard
            HARNESS._PRODUCTION_REQUIRE_CALLPOINTS = original_guard_alias
        assert entered == []

    original_guard_core = HARNESS._require_callpoints_core
    HARNESS._require_callpoints_core = noop
    try:
        invoke_harness_public("a replaced harness guard core")
    finally:
        HARNESS._require_callpoints_core = original_guard_core
    assert entered == []

    original_main = HARNESS.main
    original_main_alias = HARNESS._PRODUCTION_MAIN
    for replace_main, replace_alias in (
            (True, False), (False, True), (True, True)):
        if replace_main:
            HARNESS.main = forged
        if replace_alias:
            HARNESS._PRODUCTION_MAIN = forged
        try:
            invoke_harness_public("a replaced public harness main")
        finally:
            HARNESS.main = original_main
            HARNESS._PRODUCTION_MAIN = original_main_alias
        assert entered == []

    def rejected_runner_binding(definition_name, alias_name):
        original_definition = getattr(RANK5, definition_name)
        original_alias = getattr(RANK5, alias_name)
        for replace_definition, replace_alias in (
                (True, False), (False, True), (True, True)):
            if replace_definition:
                setattr(RANK5, definition_name, forged)
            if replace_alias:
                setattr(RANK5, alias_name, forged)
            try:
                invoke_runner_public(
                    "a replaced runner helper " + definition_name)
            finally:
                setattr(RANK5, definition_name, original_definition)
                setattr(RANK5, alias_name, original_alias)
            assert entered == []

    for definition_name, alias_name in (
            ("_sha256", "_PRODUCTION_SHA256"),
            ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
            ("_canonical_bytes", "_PRODUCTION_CANONICAL_BYTES"),
            ("_schema_validator", "_PRODUCTION_SCHEMA_VALIDATOR"),
            ("_artifact_file_reference",
             "_PRODUCTION_ARTIFACT_FILE_REFERENCE"),
            ("_ring_spec", "_PRODUCTION_RING_SPEC"),
            ("_implementation_binding",
             "_PRODUCTION_IMPLEMENTATION_BINDING"),
            ("_validity_id", "_PRODUCTION_VALIDITY_ID"),
            ("_result_id", "_PRODUCTION_RESULT_ID"),
            ("_validity_document", "_PRODUCTION_VALIDITY_DOCUMENT"),
            ("_reference_matches", "_PRODUCTION_REFERENCE_MATCHES"),
            ("_validity_reference", "_PRODUCTION_VALIDITY_REFERENCE"),
            ("_result_document", "_PRODUCTION_RESULT_DOCUMENT"),
            ("_validate_result_schema",
             "_PRODUCTION_VALIDATE_RESULT_SCHEMA"),
            ("_validate_result_envelope",
             "_PRODUCTION_VALIDATE_RESULT_ENVELOPE"),
            ("_validate_result_identity_joins",
             "_PRODUCTION_VALIDATE_RESULT_IDENTITY_JOINS"),
            ("_run_core", "_PRODUCTION_RUN_CORE")):
        rejected_runner_binding(definition_name, alias_name)

    def rejected_runner_external_binding(owner, definition_name, alias_name):
        original_definition = getattr(owner, definition_name)
        original_alias = getattr(RANK5, alias_name)
        for replace_definition, replace_alias in (
                (True, False), (False, True), (True, True)):
            if replace_definition:
                setattr(owner, definition_name, forged)
            if replace_alias:
                setattr(RANK5, alias_name, forged)
            try:
                invoke_runner_public(
                    "a replaced exact dependency " + definition_name)
            finally:
                setattr(owner, definition_name, original_definition)
                setattr(RANK5, alias_name, original_alias)
            assert entered == []

    rejected_runner_external_binding(
        hashlib, "sha256", "_PRODUCTION_HASHLIB_SHA256")
    rejected_runner_external_binding(
        CI, "canonical_bytes", "_PRODUCTION_CI_CANONICAL_BYTES")

    original_public_run = RANK5.run
    original_public_run_alias = RANK5._PRODUCTION_RUN
    for replace_run, replace_alias in (
            (True, False), (False, True), (True, True)):
        if replace_run:
            RANK5.run = forged
        if replace_alias:
            RANK5._PRODUCTION_RUN = forged
        try:
            invoke_runner_public("a replaced public runner")
        finally:
            RANK5.run = original_public_run
            RANK5._PRODUCTION_RUN = original_public_run_alias
        assert entered == []

    original_runner_guard = RANK5._require_production_callpoints
    original_runner_guard_alias = (
        RANK5._PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS)
    for replace_guard, replace_alias in (
            (True, False), (False, True), (True, True)):
        if replace_guard:
            RANK5._require_production_callpoints = noop
        if replace_alias:
            RANK5._PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS = noop
        try:
            invoke_runner_public("a no-op runner guard")
        finally:
            RANK5._require_production_callpoints = original_runner_guard
            RANK5._PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS = (
                original_runner_guard_alias)
        assert entered == []

    original_runner_guard_core = RANK5._require_production_callpoints_core
    RANK5._require_production_callpoints_core = noop
    try:
        invoke_runner_public("a replaced runner guard core")
    finally:
        RANK5._require_production_callpoints_core = original_runner_guard_core
    assert entered == []

    saved_runner_main = RANK5.main

    def invoke_runner_main(label):
        with tempfile.TemporaryDirectory(
                prefix="autotqft-rank5-main-binding-") as root:
            output = os.path.join(root, "output")
            _must_fail(
                lambda: saved_runner_main(
                    ["run", "--output-dir", output]), label)
            assert not os.path.lexists(output)

    original_runner_main = RANK5.main
    original_runner_main_alias = RANK5._PRODUCTION_MAIN
    for replace_main, replace_alias in (
            (True, False), (False, True), (True, True)):
        if replace_main:
            RANK5.main = forged
        if replace_alias:
            RANK5._PRODUCTION_MAIN = forged
        try:
            invoke_runner_main("a replaced runner main")
        finally:
            RANK5.main = original_runner_main
            RANK5._PRODUCTION_MAIN = original_runner_main_alias
        assert entered == []

    original_runner_main_core = RANK5._main_core
    original_runner_main_core_alias = RANK5._PRODUCTION_MAIN_CORE
    for replace_core, replace_alias in (
            (True, False), (False, True), (True, True)):
        if replace_core:
            RANK5._main_core = forged
        if replace_alias:
            RANK5._PRODUCTION_MAIN_CORE = forged
        try:
            invoke_runner_main("a replaced runner main core")
        finally:
            RANK5._main_core = original_runner_main_core
            RANK5._PRODUCTION_MAIN_CORE = original_runner_main_core_alias
        assert entered == []

    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank5-public-validator-binding-") as root:
        public_routes = (
            ("load_cohort", "_PRODUCTION_LOAD_COHORT",
             "_load_cohort_core", "_PRODUCTION_LOAD_COHORT_CORE",
             lambda call: call(repo=RANK5.REPO)),
            ("validate_validity_freeze",
             "_PRODUCTION_VALIDATE_VALIDITY_FREEZE",
             "_validate_validity_freeze_core",
             "_PRODUCTION_VALIDATE_VALIDITY_FREEZE_CORE",
             lambda call: call({}, result_root=root)),
            ("validate_immediate_result",
             "_PRODUCTION_VALIDATE_IMMEDIATE_RESULT",
             "_validate_immediate_result_core",
             "_PRODUCTION_VALIDATE_IMMEDIATE_RESULT_CORE",
             lambda call: call({}, {}, result_root=root)),
            ("validate_result", "_PRODUCTION_VALIDATE_RESULT",
             "_validate_result_core", "_PRODUCTION_VALIDATE_RESULT_CORE",
             lambda call: call({}, result_root=root)),
            ("scientific_projection",
             "_PRODUCTION_PUBLIC_SCIENTIFIC_PROJECTION",
             "_scientific_projection_core",
             "_PRODUCTION_SCIENTIFIC_PROJECTION_CORE",
             lambda call: call({}, {})),
        )
        for (public_name, public_alias_name, core_name, core_alias_name,
             invoke) in public_routes:
            saved_public = getattr(RANK5, public_name)
            original_public_alias = getattr(RANK5, public_alias_name)
            for replace_public, replace_alias in (
                    (True, False), (False, True), (True, True)):
                if replace_public:
                    setattr(RANK5, public_name, forged)
                if replace_alias:
                    setattr(RANK5, public_alias_name, forged)
                try:
                    _must_fail(
                        lambda: invoke(saved_public),
                        "a replaced public route " + public_name)
                finally:
                    setattr(RANK5, public_name, saved_public)
                    setattr(RANK5, public_alias_name, original_public_alias)
                assert entered == []

            original_core = getattr(RANK5, core_name)
            original_core_alias = getattr(RANK5, core_alias_name)
            for replace_core, replace_alias in (
                    (True, False), (False, True), (True, True)):
                if replace_core:
                    setattr(RANK5, core_name, forged)
                if replace_alias:
                    setattr(RANK5, core_alias_name, forged)
                try:
                    _must_fail(
                        lambda: invoke(saved_public),
                        "a replaced route core " + core_name)
                finally:
                    setattr(RANK5, core_name, original_core)
                    setattr(RANK5, core_alias_name, original_core_alias)
                assert entered == []

    print(
        "causal_discovery_bounded_rank5_runner_real_integration_test: "
        "default-unrun flag + no subset/cap + external fresh output + "
        "production callpoint controls PASS")


if __name__ == "__main__":
    main()
