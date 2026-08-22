#!/usr/bin/env python3
"""Cheap fake-worker gates for the default-unrun R4_005 experiment."""

from __future__ import annotations

import ast
import copy
import io
import os
from pathlib import Path
import tempfile

import jsonschema

import canonical_identity as CI
import causal_discovery_rank4_r4_005_profiled_presolve_experiment as EXPERIMENT


def _must_fail(action, expected=(Exception,)):
    try:
        action()
    except expected:
        return
    raise AssertionError("malformed profiled-presolve experiment was accepted")


def _fake_output():
    return {
        "schema": "scientific-scalar-category-proposal-output@v1-candidate",
        "authority": (
            "untrusted_coordinate_solver_output_no_verdict_no_coverage_no_"
            "identity_no_writer"),
        "mode": "fusion",
        "execution_outcome": "COMPLETED",
        "detail": "fake subprocess completed without materialized candidates",
        "raw_engine_candidates_seen": 0,
        "complete_presentations": [],
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _startup(context):
    profile = context["child_profile"]
    runtime = context["plan"]["body"]["runtime"]
    pinned = runtime["julia_manifest_environment"]
    return {
        "schema": EXPERIMENT.STARTUP_SCHEMA,
        "profile": profile["profile"],
        "profile_sha256": profile["profile_sha256"],
        "registry_sha256": profile["registry_sha256"],
        "profile_environment": copy.deepcopy(profile["profile_environment"]),
        "thread_environment": copy.deepcopy(profile["thread_environment"]),
        "runtime": {
            "julia_runtime": {
                "implementation": "Julia", "version": pinned["julia_version"]},
            "oscar_environment": {
                "project_identity": "prototype/jl/Project.toml+Manifest.toml",
                "project_toml_sha256": runtime["project_toml"]["sha256"],
                "manifest_toml_sha256": runtime["manifest_toml"]["sha256"],
                "manifest_julia_version": pinned["julia_version"],
                "package_versions": {
                    name: {
                        "manifest": pinned["package_versions"][name],
                        "runtime": pinned["package_versions"][name],
                    }
                    for name in ("Hecke", "Nemo", "Singular")
                } | {
                    "Oscar": {
                        "manifest": "NOT_IN_PINNED_MANIFEST",
                        "runtime": "NOT_IN_PINNED_PROJECT",
                    }
                },
            },
            "singular_runtime": {
                "julia_package_version": pinned["package_versions"]["Singular"],
                "singular_jll_manifest_version":
                    pinned["package_versions"]["Singular_jll"],
            },
            "platform": {
                "kernel": "fake", "architecture": "fake", "word_size_bits": 64,
            },
            "thread_environment": {
                "julia_threads": 1,
                "variables": copy.deepcopy(profile["thread_environment"]),
            },
        },
        "source_blind": True,
        "diagnostic_only": True,
        "scientific_authority": False,
        "coverage_authority": False,
        "identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


class _FakeStdout:
    def __init__(self, lines):
        self.lines = lines

    def readline(self):
        if not self.lines:
            return b""
        return self.lines.pop(0)


class _FakeStdin:
    def __init__(self, process):
        self.process = process

    def write(self, raw):
        command = CI.loads_exact_json(raw.rstrip(b"\n").decode("utf-8"))
        self.process.dispatch_count += command["command"] == "propose"
        if command["command"] == "propose":
            Path(command["output_path"]).write_bytes(
                CI.canonical_bytes(self.process.output))
            self.process.stdout.lines.extend([
                b"presolve diagnostic progress retained verbatim\n",
                b"AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000001\n",
            ])
        else:
            self.process.stdout.lines.append(
                b"AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED close-000002\n")
        return len(raw)

    def flush(self):
        return None


class _FakeProcess:
    def __init__(self, ready, output):
        self.output = output
        self.dispatch_count = 0
        self.stdout = _FakeStdout([ready + b"\n"])
        self.stdin = _FakeStdin(self)
        self.returncode = 0
        self.killed = False

    def wait(self):
        return self.returncode

    def poll(self):
        return self.returncode if self.killed else None

    def kill(self):
        self.killed = True
        self.returncode = -9


def _fake_launcher_factory(*, mutate_startup=None, tracker=None):
    def launch(context, root):
        startup = _startup(context)
        if mutate_startup is not None:
            mutate_startup(startup)
        (root / "startup-attestation.json").write_bytes(CI.canonical_bytes(startup))
        stderr = open(root / "worker.stderr.log", "xb", buffering=0)
        stderr.write(b"fake subprocess stderr retained\n")
        profile = context["child_profile"]
        ready = (
            "AUTOTQFT_PROFILED_PROPOSAL_CAMPAIGN_READY " +
            profile["profile_sha256"] + " " + profile["registry_sha256"]
        ).encode("ascii")
        process = _FakeProcess(ready, _fake_output())
        if tracker is not None:
            tracker.append(process)
        return process, stderr
    return launch


def _context(temporary):
    depot = Path(temporary) / "depot"
    depot.mkdir()
    environment = {
        "PATH": os.environ.get("PATH", ""),
        "JULIA_BIN": "/usr/bin/true",
        "JULIA_VERIFY_PROJECT": str(EXPERIMENT.REPO / "prototype" / "jl"),
        "JULIA_DEPOT_PATH": str(depot),
        "UNRELATED_OPERATIONAL_CONTROL": "retained",
    }
    for key in EXPERIMENT.PROFILE._SCRUB_KEYS:
        environment[key] = "ambient-forged-value"
    return EXPERIMENT._prepare_context(
        EXPERIMENT.REPO, "0" * 40, environment)


def _assert_no_authority(document):
    boundaries = document.get("authority_boundaries") or document["body"][
        "authority_boundaries"]
    assert set(boundaries) == set(EXPERIMENT._FALSE_AUTHORITY_FIELDS)
    assert all(value is False for value in boundaries.values())


def _fake_integrity(_context, _phase):
    return None


def main():
    # The executable surface does nothing unless the long explicit flag is set.
    assert EXPERIMENT.main([]) == 2

    with tempfile.TemporaryDirectory(prefix="r4-005-profile-test-") as temporary:
        context = _context(temporary)
        plan = context["plan"]
        EXPERIMENT._schema_validator().validate(plan)
        assert plan["body"]["campaign_binding"]["rank4_record_count"] == 10
        assert plan["body"]["campaign_binding"]["rank4_nonzero_n_row_count"] == 214
        assert plan["body"]["campaign_binding"]["diagnostic_cohort_ordinal"] == 5
        assert context["prepared"]["input_document"]["ring"] == "R4_005"
        assert context["prepared"]["input_document"]["labels"] == ["1", "2", "3", "4"]
        assert len(context["child_profile"]["profile_environment"]) == 14
        assert len(context["child_profile"]["scrub_keys"]) == 81
        forbidden = set(context["child_profile"]["scrub_keys"]) - set(
            context["child_profile"]["profile_environment"])
        assert not forbidden.intersection(context["environment"])
        _assert_no_authority(plan)

        root = Path(temporary) / "success"
        trackers = []
        integrity_phases = []
        def track_integrity(_context, phase):
            integrity_phases.append(phase)
        complete = EXPERIMENT._run_prepared(
            context, root, launcher=_fake_launcher_factory(tracker=trackers),
            integrity_revalidator=track_integrity)
        assert complete["diagnostic_complete"] is True
        assert complete["rank4_campaign_complete"] is False
        assert complete["production_proposer_v2_qualified"] is False
        assert trackers[0].dispatch_count == 1
        assert integrity_phases == [
            "ready_before_dispatch", "postworker_prepublish", "precomplete"]
        assert (root / "DIAGNOSTIC_COMPLETE.json").is_file()
        assert (root / "worker.stdout.log").read_bytes().startswith(
            b"AUTOTQFT_PROFILED_PROPOSAL_CAMPAIGN_READY")
        assert b"presolve diagnostic progress retained" in (
            root / "worker.stdout.log").read_bytes()
        assert (root / "worker.stderr.log").read_bytes()
        assert (root / "proposal-result.raw.json").is_file()
        result = CI.loads_exact_json((root / "result.json").read_text())
        EXPERIMENT._schema_validator().validate(result)
        assert result["raw_engine_candidates_seen"] == 0
        assert result["materialized_proposal_count"] == 0
        assert result["adapter_artifact_count"] == len(result["adapter_artifacts"])
        assert result["adapter_artifact_count"] >= 4
        _assert_no_authority(result)
        _assert_no_authority(complete)

        # Every staged prefix is terminally noncomplete and retains a failure.
        for stage in ("prepared", "worker", "adapter", "result"):
            failed = Path(temporary) / ("failed-" + stage)
            _must_fail(lambda stage=stage, failed=failed: EXPERIMENT._run_prepared(
                context, failed, launcher=_fake_launcher_factory(),
                integrity_revalidator=_fake_integrity,
                fault_after=stage), (RuntimeError,))
            assert not (failed / "DIAGNOSTIC_COMPLETE.json").exists()
            failure = CI.loads_exact_json((failed / "FAILURE.json").read_text())
            EXPERIMENT._schema_validator().validate(failure)
            assert failure["diagnostic_complete"] is False
            _assert_no_authority(failure)

        # Child-profile/runtime drift is rejected before the request is sent.
        drift_tracker = []
        drift_root = Path(temporary) / "startup-drift"
        def mutate_startup(document):
            document["profile_environment"]["AUTOTQFT_PENTAGON_PRESOLVE"] = "0"
        _must_fail(lambda: EXPERIMENT._run_prepared(
            context, drift_root,
            launcher=_fake_launcher_factory(
                mutate_startup=mutate_startup, tracker=drift_tracker),
            integrity_revalidator=_fake_integrity),
            (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        assert drift_tracker[0].dispatch_count == 0
        assert not (drift_root / "proposal-result.raw.json").exists()
        assert not (drift_root / "DIAGNOSTIC_COMPLETE.json").exists()

        # Source/runtime drift at READY fails before dispatch; postworker drift
        # fails before result publication.  Both preserve only FAILURE.
        ready_tracker = []
        ready_root = Path(temporary) / "source-drift-ready"
        def reject_ready(_context, phase):
            if phase == "ready_before_dispatch":
                raise EXPERIMENT.ProfiledPresolveExperimentRejected(
                    "injected source drift at READY")
        _must_fail(lambda: EXPERIMENT._run_prepared(
            context, ready_root,
            launcher=_fake_launcher_factory(tracker=ready_tracker),
            integrity_revalidator=reject_ready),
            (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        assert ready_tracker[0].dispatch_count == 0
        assert (ready_root / "FAILURE.json").is_file()
        assert not (ready_root / "result.json").exists()
        assert not (ready_root / "DIAGNOSTIC_COMPLETE.json").exists()

        post_tracker = []
        post_root = Path(temporary) / "source-drift-postworker"
        def reject_post(_context, phase):
            if phase == "postworker_prepublish":
                raise EXPERIMENT.ProfiledPresolveExperimentRejected(
                    "injected source drift after worker")
        _must_fail(lambda: EXPERIMENT._run_prepared(
            context, post_root,
            launcher=_fake_launcher_factory(tracker=post_tracker),
            integrity_revalidator=reject_post),
            (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        assert post_tracker[0].dispatch_count == 1
        assert (post_root / "FAILURE.json").is_file()
        assert not (post_root / "result.json").exists()
        assert not (post_root / "DIAGNOSTIC_COMPLETE.json").exists()

        expected_integrity = EXPERIMENT._expected_integrity_snapshot(context)
        changed_integrity = copy.deepcopy(expected_integrity)
        changed_integrity["source_closure"][0]["sha256"] = "0" * 64
        _must_fail(lambda: EXPERIMENT._require_integrity_match(
            changed_integrity, expected_integrity, "ready_before_dispatch"),
            (EXPERIMENT.ProfiledPresolveExperimentRejected,))

        # Output creation is rejected before launch when it lies under either
        # the repository/project source root or the exact Julia depot.
        forbidden_trackers = []
        repo_output = EXPERIMENT.REPO / "r4-005-forbidden-output-test"
        _must_fail(lambda: EXPERIMENT._run_prepared(
            context, repo_output,
            launcher=_fake_launcher_factory(tracker=forbidden_trackers),
            integrity_revalidator=_fake_integrity),
            (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        depot_output = context["protected_roots"][2] / "forbidden-output"
        _must_fail(lambda: EXPERIMENT._run_prepared(
            context, depot_output,
            launcher=_fake_launcher_factory(tracker=forbidden_trackers),
            integrity_revalidator=_fake_integrity),
            (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        assert forbidden_trackers == []
        assert not repo_output.exists()
        assert not depot_output.exists()

        # JSON Schema integer fields reject booleans.
        changed = copy.deepcopy(result)
        changed["raw_engine_candidates_seen"] = True
        _must_fail(
            lambda: EXPERIMENT._schema_validator().validate(changed),
            (jsonschema.ValidationError,))
        changed = copy.deepcopy(plan)
        changed["body"]["campaign_binding"]["diagnostic_cohort_ordinal"] = True
        _must_fail(
            lambda: EXPERIMENT._schema_validator().validate(changed),
            (jsonschema.ValidationError,))

    # The new module does not import any production runner/session/attempt/SP2 path.
    source = Path(EXPERIMENT.__file__).read_text()
    imported = {
        alias.name
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Import)
        for alias in node.names
    } | {
        node.module
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.ImportFrom) and node.module is not None
    }
    forbidden_imports = {
        "causal_discovery_bounded_rank4_runner",
        "causal_discovery_bounded_multi_n_runner_core",
        "solver_verifier_causal_proposal_campaign",
        "solver_verifier_attempt_executor",
        "s2_campaign",
    }
    assert not imported.intersection(forbidden_imports)
    driver_source = EXPERIMENT.DRIVER_PATH.read_text()
    assert "AUTOTQFT_PROFILED_PROPOSAL_CAMPAIGN_READY" in driver_source
    assert "startup-attestation.json" in driver_source
    assert "result = proposal_request" in driver_source
    assert "JSON.parse(String(copy(raw)))" in driver_source

    # Direct, adapter-alias, and dual callpoint substitution all fail closed.
    original_launch = EXPERIMENT._launch_worker
    original_launch_alias = EXPERIMENT._PRODUCTION_LAUNCH_WORKER
    original_complete = EXPERIMENT.ADAPTER._complete_scalar_category_children
    original_guard = EXPERIMENT._require_callpoints
    original_guard_alias = EXPERIMENT._PRODUCTION_REQUIRE_CALLPOINTS
    original_run_defaults = EXPERIMENT.run_real.__kwdefaults__
    original_prepared_defaults = dict(EXPERIMENT._run_prepared.__kwdefaults__)
    original_main_core = EXPERIMENT._main_core
    original_main_core_alias = EXPERIMENT._PRODUCTION_MAIN_CORE
    try:
        EXPERIMENT._launch_worker = lambda *_args, **_kwargs: None
        _must_fail(lambda: EXPERIMENT.run_real("/invalid", "0" * 40, "/invalid"),
                   (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        EXPERIMENT._launch_worker = original_launch
        EXPERIMENT.ADAPTER._complete_scalar_category_children = lambda *_args: None
        _must_fail(lambda: EXPERIMENT.run_real("/invalid", "0" * 40, "/invalid"),
                   (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        EXPERIMENT._launch_worker = lambda *_args, **_kwargs: None
        _must_fail(lambda: EXPERIMENT.run_real("/invalid", "0" * 40, "/invalid"),
                   (EXPERIMENT.ProfiledPresolveExperimentRejected,))

        # Coherent direct+alias substitution cannot replace closure-frozen
        # expectations or enter the forged worker.
        entered = []
        def forged_launch(*_args, **_kwargs):
            entered.append(True)
        EXPERIMENT.ADAPTER._complete_scalar_category_children = original_complete
        EXPERIMENT._launch_worker = forged_launch
        EXPERIMENT._PRODUCTION_LAUNCH_WORKER = forged_launch
        _must_fail(lambda: EXPERIMENT.run_real("/invalid", "0" * 40, "/invalid"),
                   (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        assert entered == []

        # A coherent public no-op guard remint is rejected before its body.
        guard_entered = []
        def forged_guard():
            guard_entered.append(True)
        EXPERIMENT._launch_worker = original_launch
        EXPERIMENT._PRODUCTION_LAUNCH_WORKER = original_launch_alias
        EXPERIMENT._require_callpoints = forged_guard
        EXPERIMENT._PRODUCTION_REQUIRE_CALLPOINTS = forged_guard
        _must_fail(lambda: EXPERIMENT.run_real("/invalid", "0" * 40, "/invalid"),
                   (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        assert guard_entered == []

        # Public omitted-argument defaults are part of the self-binding.
        EXPERIMENT._require_callpoints = original_guard
        EXPERIMENT._PRODUCTION_REQUIRE_CALLPOINTS = original_guard_alias
        EXPERIMENT.run_real.__kwdefaults__ = {"environment": {}}
        _must_fail(lambda: EXPERIMENT.run_real("/invalid", "0" * 40, "/invalid"),
                   (EXPERIMENT.ProfiledPresolveExperimentRejected,))

        EXPERIMENT.run_real.__kwdefaults__ = original_run_defaults
        EXPERIMENT._run_prepared.__kwdefaults__["integrity_revalidator"] = (
            lambda *_args: None)
        _must_fail(lambda: EXPERIMENT.run_real("/invalid", "0" * 40, "/invalid"),
                   (EXPERIMENT.ProfiledPresolveExperimentRejected,))

        # The CLI remains bound to its original core even under a coherent
        # direct+alias replacement, and the forged core is never entered.
        EXPERIMENT._run_prepared.__kwdefaults__ = dict(original_prepared_defaults)
        main_entered = []
        def forged_main_core(*_args):
            main_entered.append(True)
            return 0
        EXPERIMENT._main_core = forged_main_core
        EXPERIMENT._PRODUCTION_MAIN_CORE = forged_main_core
        _must_fail(lambda: EXPERIMENT.main([]),
                   (EXPERIMENT.ProfiledPresolveExperimentRejected,))
        assert main_entered == []
    finally:
        EXPERIMENT._launch_worker = original_launch
        EXPERIMENT._PRODUCTION_LAUNCH_WORKER = original_launch_alias
        EXPERIMENT.ADAPTER._complete_scalar_category_children = original_complete
        EXPERIMENT._require_callpoints = original_guard
        EXPERIMENT._PRODUCTION_REQUIRE_CALLPOINTS = original_guard_alias
        EXPERIMENT.run_real.__kwdefaults__ = original_run_defaults
        EXPERIMENT._run_prepared.__kwdefaults__ = original_prepared_defaults
        EXPERIMENT._main_core = original_main_core
        EXPERIMENT._PRODUCTION_MAIN_CORE = original_main_core_alias

    print(
        "causal_discovery_rank4_r4_005_profiled_presolve_experiment_test: PASS "
        "fake_subprocess=1 denominator=10/214 selected=R4_005 authority=false")


if __name__ == "__main__":
    main()
