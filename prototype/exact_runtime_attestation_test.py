"""Focused portability and fail-closed tests for exact runtime evidence."""

import copy
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

import jsonschema

from autotqft.backends import exact_runtime as RUNTIME


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _must_fail(action):
    try:
        action()
    except (ValueError, TypeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid exact-runtime evidence was accepted")


def _rehash(attestation):
    attestation["attestation_id"] = RUNTIME.bind_observation(
        attestation["body"], attestation["observation_context"])["attestation_id"]
    return attestation


def independent_c7_controls(environment, replay, python_exact):
    context = RUNTIME.INDEPENDENT_C7_CONTEXT
    observed = RUNTIME.observe(environment, observation_context=context, repo=REPO)
    RUNTIME.validate_live(observed, expected_context=context, repo=REPO)
    assert observed["schema"] == RUNTIME.INDEPENDENT_C7_SCHEMA
    assert observed["observation_context"] == context
    assert observed["attestation_id"].startswith("exact-runtime-attestation-v3-sha256:")
    assert observed["body"] == replay["body"]
    assert observed == RUNTIME.bind_observation(replay["body"], context)
    assert observed["attestation_id"] != replay["attestation_id"]
    # Neither the default v1 reader nor an explicitly C7 reader widens its scope.
    _must_fail(lambda: RUNTIME.validate_recorded(observed))
    _must_fail(lambda: RUNTIME.validate_live(observed, repo=REPO))
    _must_fail(lambda: RUNTIME.validate_recorded(replay, expected_context=context))
    _must_fail(lambda: RUNTIME.observe({}, python_exact=True, observation_context=context))
    wrong_engine = RUNTIME.bind_observation(python_exact["body"], context)
    _must_fail(lambda: RUNTIME.validate_recorded(wrong_engine, expected_context=context))
    wrong_context = copy.deepcopy(observed)
    wrong_context["observation_context"] = replay["observation_context"]
    _must_fail(lambda: RUNTIME.validate_recorded(_rehash(wrong_context), expected_context=context))
    _must_fail(lambda: RUNTIME.observe(environment, observation_context="unsupported", repo=REPO))
    changed = copy.deepcopy(observed)
    changed["body"]["oscar_environment"]["manifest_toml_sha256"] = "0" * 64
    _must_fail(lambda: RUNTIME.validate_recorded(changed, expected_context=context))
    _rehash(changed)
    with patch.object(RUNTIME, "_python_runtime", side_effect=AssertionError("observe today's Python")):
        assert RUNTIME.validate_recorded(changed, expected_context=context, repo=object()) is changed
    assert RUNTIME.validate_live(changed, expected_context=context, repo=object()) is changed
    # The original complete v1 body checks still apply inside the C7 envelope.
    for location, replacement in (
            (("julia_runtime", "version"), "not-a-version"),
            (("thread_environment", "julia_threads"), None),
            (("resource_controls", "wall_time_seconds"), "0"),
            (("platform", "word_size_bits"), "64")):
        malformed = copy.deepcopy(observed)
        row = malformed["body"]
        for key in location[:-1]:
            row = row[key]
        row[location[-1]] = replacement
        _must_fail(lambda: RUNTIME.validate_recorded(_rehash(malformed), expected_context=context))
    encoded = json.dumps(observed, sort_keys=True)
    for physical_path in (REPO, environment["JULIA_BIN"], environment["JULIA_VERIFY_PROJECT"]):
        assert physical_path not in encoded


def probe_deadline_controls():
    environment = dict(os.environ, JULIA_BIN="probe-control", JULIA_VERIFY_PROJECT=HERE + "/jl")
    command = [sys.executable, "-c", "import time; time.sleep(5)"]
    began = time.monotonic()
    with patch.object(RUNTIME.PROCESS, "configured_julia_command", return_value=command):
        try:
            RUNTIME.observe(environment, operational_timeout_seconds=0.15)
        except subprocess.TimeoutExpired:
            pass
        else:
            raise AssertionError("stalled attestation exceeded its budget")
    assert time.monotonic() - began < 2
    for elapsed in (0.4, 1.1):
        clock = [100.0]
        def resolve(_environment, *_arguments, deadline, **_keywords):
            assert deadline == 101.0
            clock[0] += elapsed
            return command
        with patch.object(RUNTIME.time, "monotonic", side_effect=lambda: clock[0]), \
                patch.object(RUNTIME.PROCESS, "configured_julia_command", side_effect=resolve), \
                patch.object(RUNTIME.PROCESS.subprocess, "Popen") as launch:
            child = launch.return_value.__enter__.return_value
            child.communicate.return_value = ("", "")
            child.returncode = 1
            try:
                RUNTIME.observe(environment, operational_timeout_seconds=1)
            except TimeoutError:
                assert elapsed > 1
                launch.assert_not_called()
            except ValueError:
                assert elapsed < 1
                assert abs(child.communicate.call_args.kwargs["timeout"] - (1-elapsed)) < 1e-12
            else:
                raise AssertionError("failed probe produced an attestation")


def main():
    probe_deadline_controls()
    environment = dict(os.environ)
    plain_environment = dict(environment)
    plain_environment.pop("JULIA_SYSIMAGE", None)
    solver = RUNTIME.observe(
        plain_environment,
        observation_context="first_positive_solver_process",
        repo=REPO)
    replay = RUNTIME.observe(
        environment,
        observation_context="first_positive_fresh_replay_process",
        repo=REPO)
    parent_pair = RUNTIME.observe(
        environment,
        observation_context="candidate_equivalence_parent_receipt_process",
        repo=REPO)
    closed_object = RUNTIME.observe(
        environment,
        observation_context="single_closed_presentation_primary_process",
        repo=REPO)
    braided_child = RUNTIME.observe(
        environment,
        observation_context="braided_child_from_fusion_parent_process",
        repo=REPO)
    scalar_coverage = RUNTIME.observe(
        environment,
        observation_context=(
            "scalar_fusion_solution_family_coverage_replay_process"),
        repo=REPO)
    braiding_coverage = RUNTIME.observe(
        environment,
        observation_context=(
            "scalar_braiding_solution_family_coverage_replay_process"),
        repo=REPO)
    scalar_quotient = RUNTIME.observe(
        environment,
        observation_context=(
            "scalar_fusion_global_quotient_replay_process"),
        repo=REPO)
    braiding_quotient = RUNTIME.observe(
        environment,
        observation_context=(
            "scalar_braiding_global_joint_quotient_replay_process"),
        repo=REPO)
    braiding_accounting = RUNTIME.observe(
        environment,
        observation_context="braiding_domain_accounting_process",
        repo=REPO)
    RUNTIME.validate_live(solver, repo=REPO)
    RUNTIME.validate_recorded(solver, repo=REPO)
    RUNTIME.validate_live(replay, repo=REPO)
    RUNTIME.validate_live(parent_pair, repo=REPO)
    RUNTIME.validate_live(closed_object, repo=REPO)
    RUNTIME.validate_live(braided_child, repo=REPO)
    RUNTIME.validate_live(scalar_coverage, repo=REPO)
    RUNTIME.validate_live(braiding_coverage, repo=REPO)
    RUNTIME.validate_live(scalar_quotient, repo=REPO)
    RUNTIME.validate_live(braiding_quotient, repo=REPO)
    RUNTIME.validate_live(braiding_accounting, repo=REPO)
    assert set(solver["body"]) == set(RUNTIME.REQUIRED_KEYS)
    native = {key: value for key, value in closed_object["body"].items()
              if key not in {"python_runtime", "resource_controls"}}
    with patch.object(RUNTIME.PROCESS.subprocess, "Popen", side_effect=AssertionError("worker observation launched a probe")):
        assert RUNTIME.observe(environment, native_observation=native, repo=REPO) == closed_object
        for malformed in (None, [], "invalid"):
            _must_fail(lambda: RUNTIME.observe(environment, native_observation=malformed, repo=REPO))
        for key in native:
            incomplete = dict(native)
            del incomplete[key]
            _must_fail(lambda: RUNTIME.observe(environment, native_observation=incomplete, repo=REPO))
        changed = copy.deepcopy(native)
        changed["julia_runtime"]["version"] = "9.9.9"
        observed = RUNTIME.observe(environment, native_observation=changed, repo=REPO)
        assert observed["body"]["julia_runtime"] == changed["julia_runtime"]
        changed["julia_runtime"]["version"] = "not-a-version"
        _must_fail(lambda: RUNTIME.observe(environment, native_observation=changed, repo=REPO))
        changed["julia_runtime"] = "malformed"
        _must_fail(lambda: RUNTIME.observe(environment, native_observation=changed, repo=REPO))
        _must_fail(lambda: RUNTIME.observe({}, python_exact=True, native_observation=native))
    assert solver["body"] == replay["body"]
    assert solver["body"] == parent_pair["body"]
    assert solver["body"] == closed_object["body"]
    assert solver["body"] == braided_child["body"]
    assert solver["body"] == scalar_coverage["body"]
    assert solver["body"] == braiding_coverage["body"]
    assert solver["body"] == scalar_quotient["body"]
    assert solver["body"] == braiding_quotient["body"]
    assert solver["body"] == braiding_accounting["body"]
    assert solver["attestation_id"] != replay["attestation_id"]
    assert solver["attestation_id"] != parent_pair["attestation_id"]
    assert solver["attestation_id"] != closed_object["attestation_id"]
    # The selected primary uses Python arithmetic without an installed Julia.
    with patch.object(RUNTIME.PROCESS.subprocess, "Popen", side_effect=AssertionError("unused Julia probe")):
        python_exact = RUNTIME.observe({}, repo=object(), python_exact=True)
        RUNTIME.validate_live(python_exact, repo=object())
        python_child = RUNTIME.observe({}, repo=object(), python_exact=True,
            observation_context="braided_child_from_fusion_parent_process")
        RUNTIME.validate_live(python_child, repo=object())
        RUNTIME.validate_recorded(python_child, repo=object())
        assert python_child["body"] == python_exact["body"]
        assert python_child["attestation_id"] != python_exact["attestation_id"]
    assert all(python_exact["body"][key] is None for key in (
        "julia_runtime", "oscar_environment", "singular_runtime"))
    assert python_exact["body"]["thread_environment"]["julia_threads"] is None
    assert python_exact["body"]["python_runtime"] == RUNTIME._python_runtime(exact=True)
    RUNTIME.validate_recorded(python_exact, repo=REPO)
    independent_c7_controls(environment, replay, python_exact)
    # Original mixed Python/native observations remain readable, not reminted.
    original_mixed = copy.deepcopy(solver)
    original_mixed["body"]["python_runtime"] = RUNTIME._python_runtime(exact=True)
    RUNTIME.validate_recorded(_rehash(original_mixed), repo=object())
    for key in ("julia_runtime", "oscar_environment", "singular_runtime"):
        for original, replacement in ((solver, None), (python_exact, solver["body"][key])):
            inconsistent = copy.deepcopy(original)
            inconsistent["body"][key] = replacement
            _must_fail(lambda: RUNTIME.validate_recorded(_rehash(inconsistent)))
    for original, threads in ((solver, None), (python_exact, 1)):
        inconsistent = copy.deepcopy(original)
        inconsistent["body"]["thread_environment"]["julia_threads"] = threads
        _must_fail(lambda: RUNTIME.validate_recorded(_rehash(inconsistent)))
    missing_packages = copy.deepcopy(python_exact)
    del missing_packages["body"]["python_runtime"]["exact_packages"]
    _must_fail(lambda: RUNTIME.validate_recorded(_rehash(missing_packages)))
    unsupported = RUNTIME.bind_observation(python_exact["body"], "single_closed_presentation_independent_c6_process")
    _must_fail(lambda: RUNTIME.validate_recorded(unsupported))
    _must_fail(lambda: RUNTIME.observe({}, python_exact=True,
        observation_context="first_positive_solver_process"))
    _must_fail(lambda: RUNTIME.observe({}, python_exact=True, operational_timeout_seconds=1))
    _must_fail(lambda: RUNTIME.observe({}, python_exact=True, bind_dependencies=True))
    unsupported = copy.deepcopy(python_exact)
    unsupported["body"]["resource_controls"]["wall_time_seconds"] = "1"
    _must_fail(lambda: RUNTIME.validate_recorded(_rehash(unsupported)))
    _must_fail(lambda: RUNTIME.observe({}))  # Missing native runtime is not a Python selection.
    other_packages = copy.deepcopy(python_exact)
    other_packages["body"]["python_runtime"]["exact_packages"]["sympy"] = "99.0.1"
    _rehash(other_packages)
    RUNTIME.validate_recorded(other_packages, repo=REPO)
    _must_fail(lambda: RUNTIME.validate_live(other_packages, repo=REPO))
    assert solver["attestation_id"] != braided_child["attestation_id"]
    assert solver["attestation_id"] != scalar_coverage["attestation_id"]
    assert solver["attestation_id"] != braiding_coverage["attestation_id"]
    assert solver["attestation_id"] != scalar_quotient["attestation_id"]
    assert solver["attestation_id"] != braiding_quotient["attestation_id"]
    assert hashlib.sha256(RUNTIME.CI.canonical_bytes(solver)).digest() != (
        hashlib.sha256(RUNTIME.CI.canonical_bytes(replay)).digest())

    # Persisted evidence contains stable logical identity and hashes, never
    # machine-local executable/project/depot paths.
    encoded = json.dumps(solver, sort_keys=True)
    for physical_path in (
            REPO,
            environment["JULIA_BIN"],
            environment["JULIA_VERIFY_PROJECT"]):
        assert physical_path not in encoded

    stale_manifest = copy.deepcopy(solver)
    stale_manifest["body"]["oscar_environment"][
        "manifest_toml_sha256"] = "0" * 64
    _rehash(stale_manifest)
    RUNTIME.validate_recorded(stale_manifest, repo=REPO)
    assert RUNTIME.validate_live(stale_manifest, repo=object()) is stale_manifest

    stale_package = copy.deepcopy(solver)
    stale_package["body"]["oscar_environment"]["package_versions"][
        "Nemo"] = {"manifest": "9.9.9", "runtime": "9.9.9"}
    _rehash(stale_package)
    RUNTIME.validate_recorded(stale_package, repo=REPO)
    assert RUNTIME.validate_live(stale_package, repo=object()) is stale_package

    # Completed provenance is portable; it neither opens today's pins nor
    # grants fresh-execution authority. Integrity and internal agreement remain.
    with patch.object(RUNTIME, "_python_runtime", side_effect=AssertionError("observe today's Python")):
        assert RUNTIME.validate_recorded(solver, repo=object()) is solver
        assert RUNTIME.validate_recorded(python_exact, repo=object()) is python_exact
    for location in (("julia_runtime", "version"),
                     ("oscar_environment", "package_versions", "Nemo", "runtime"),
                     ("singular_runtime", "julia_package_version")):
        inconsistent = copy.deepcopy(solver)
        row = inconsistent["body"]
        for key in location[:-1]:
            row = row[key]
        row[location[-1]] = "9.9.9"
        _rehash(inconsistent)
        if location[0] == "singular_runtime":
            _must_fail(lambda: RUNTIME.validate_recorded(inconsistent))
        else:
            assert RUNTIME.validate_recorded(inconsistent) is inconsistent
    unused_package = copy.deepcopy(solver)
    unused_package["body"]["oscar_environment"]["package_versions"]["Oscar"] = {
        "manifest": "1.0.0", "runtime": "NOT_LOADED"}
    assert RUNTIME.validate_recorded(_rehash(unused_package)) is unused_package
    changed_bytes = copy.deepcopy(solver)
    changed_bytes["body"]["oscar_environment"]["manifest_toml_sha256"] = "0" * 64
    _must_fail(lambda: RUNTIME.validate_recorded(changed_bytes))

    zero_timeout = copy.deepcopy(solver)
    zero_timeout["body"]["resource_controls"][
        "wall_time_seconds"] = "0"
    _rehash(zero_timeout)
    _must_fail(lambda: RUNTIME.validate_recorded(
        zero_timeout, repo=REPO))

    # Recorded artifacts remain portable across supported CPython patch
    # releases; only validation of a newly observed local runtime demands
    # equality with the current producer.
    other_python = copy.deepcopy(solver)
    other_python["body"]["python_runtime"]["version"] = "3.99.1"
    _rehash(other_python)
    RUNTIME.validate_recorded(other_python, repo=REPO)
    _must_fail(lambda: RUNTIME.validate_live(other_python, repo=REPO))
    _must_fail(lambda: RUNTIME.validate_live(
        solver, repo=REPO, expected_context="archived_proposal_batch_primary_process"))
    _must_fail(lambda: RUNTIME.validate_recorded(solver, repo=REPO, required_keys=[]))
    shared = [RUNTIME.bind_observation(solver["body"], context) for context in (
        "archived_proposal_batch_primary_process", "archived_proposal_batch_braided_child_process")]
    assert shared[0]["body"] == shared[1]["body"] == solver["body"]
    assert shared[0]["attestation_id"] != shared[1]["attestation_id"]
    for document in shared:
        RUNTIME.validate_live(document, repo=REPO, expected_context=document["observation_context"])
    shared[0]["body"]["python_runtime"]["version"] = "3.99.1"
    assert shared[1]["body"] == solver["body"]
    _must_fail(lambda: RUNTIME.validate_recorded(shared[0], repo=REPO))

    for invalid_timeout in (
            True, False, 0, -1, math.nan, math.inf, -math.inf, "1"):
        _must_fail(lambda invalid_timeout=invalid_timeout:
                   RUNTIME._resource_controls(invalid_timeout))

    # Configured runtime versions matter; harmless environment-file edits do
    # not create source identities or prevent an otherwise identical run.
    with tempfile.TemporaryDirectory(
            prefix="autotqft-runtime-pin-test-") as temporary:
        source_project = os.path.join(REPO, "prototype", "jl")
        shutil.copyfile(
            os.path.join(source_project, "Project.toml"),
            os.path.join(temporary, "Project.toml"))
        shutil.copyfile(
            os.path.join(source_project, "Manifest.toml"),
            os.path.join(temporary, "Manifest.toml"))
        copied_environment = dict(environment)
        copied_environment["JULIA_VERIFY_PROJECT"] = temporary
        copied = RUNTIME.observe(
            copied_environment,
            observation_context="first_positive_solver_process",
            repo=REPO)
        assert copied["body"] == solver["body"]
        with open(os.path.join(temporary, "Project.toml"), "ab") as handle:
            handle.write(b"\n# byte-different control\n")
        edited = RUNTIME.observe(copied_environment,
            observation_context="first_positive_solver_process", repo=REPO)
        before, after = copied["body"]["oscar_environment"], edited["body"]["oscar_environment"]
        assert before["package_versions"] == after["package_versions"]
        assert before == after
        assert "project_toml_sha256" not in after and "manifest_toml_sha256" not in after
        bound = RUNTIME.observe(copied_environment, bind_dependencies=True, repo=REPO)
        with open(os.path.join(temporary, "Project.toml"), "rb") as handle:
            project_raw = handle.read()
        with open(os.path.join(temporary, "Manifest.toml"), "rb") as handle:
            manifest_raw = handle.read()
        bound_environment = bound["body"]["oscar_environment"]
        assert bound_environment["project_toml_sha256"] == hashlib.sha256(project_raw).hexdigest()
        assert bound_environment["manifest_toml_sha256"] == hashlib.sha256(manifest_raw).hexdigest()
        # Julia owns filename selection. The ordinary observation must describe
        # the same selected file as the opt-in attempt-resume digest.
        version = bound["body"]["julia_runtime"]["version"]
        manifest_name = "Manifest-v" + ".".join(version.split(".")[:2]) + ".toml"
        selected_manifest = os.path.join(temporary, manifest_name)
        selected_raw, count = re.subn(
            rb'(\[\[deps.Nemo\]\](?:(?!\[\[).)*?version = ")[^"]+("\n)',
            rb'\g<1>0.0.0\2', manifest_raw, count=1, flags=re.S)
        assert count == 1
        with open(selected_manifest, "wb") as handle:
            handle.write(selected_raw)
        selected = RUNTIME.observe(copied_environment, bind_dependencies=True, repo=REPO)
        assert selected["body"]["oscar_environment"]["manifest_toml_sha256"] == hashlib.sha256(selected_raw).hexdigest()
        packages = selected["body"]["oscar_environment"]["package_versions"]
        assert packages["Nemo"]["manifest"] == "0.0.0"
        assert packages["Nemo"]["runtime"] == before["package_versions"]["Nemo"]["runtime"]
        os.remove(os.path.join(temporary, "Manifest.toml"))
        observed = RUNTIME.observe(copied_environment, repo=REPO)
        assert observed["body"]["oscar_environment"]["package_versions"] == packages
        assert "manifest_toml_sha256" not in observed["body"]["oscar_environment"]
        # Julia's alternate standard project/manifest names are selected by the
        # same runtime rule, with no Python filename or version dispatch.
        os.rename(os.path.join(temporary, "Project.toml"), os.path.join(temporary, "JuliaProject.toml"))
        os.rename(selected_manifest, os.path.join(temporary, "Julia" + manifest_name))
        assert RUNTIME.observe(copied_environment, bind_dependencies=True, repo=REPO) == selected
        if sys.platform == "darwin" and os.path.isfile("/usr/bin/sandbox-exec"):
            code = (b'using TOML; m = TOML.parsefile(Base.project_file_manifest_path(Base.active_project())); '
                    b'open(joinpath(ENV["RESEARCH_OUTPUT"], "value.txt"), "w") do io; '
                    b'print(io, m["deps"]["Nemo"][1]["version"]); end')
            result, files = RUNTIME.PROCESS.isolated_julia(code, {}, ["value.txt"],
                environment=copied_environment, seconds=30)
            assert result["status"] == "completed", result
            assert files["output-value.txt"] == b"0.0.0"
            assert files["Project.toml"] == project_raw
            assert files["Manifest.toml"] == selected_raw
        for filename in os.listdir(temporary):
            os.remove(os.path.join(temporary, filename))
        with patch.object(RUNTIME.PROCESS, "configured_julia_command", side_effect=AssertionError("completed read launched Julia")):
            assert RUNTIME.validate_recorded(selected, repo=object()) is selected
            _must_fail(lambda: RUNTIME.observe(copied_environment, native_observation=native,
                                             bind_dependencies=True, repo=object()))

    print(
        "exact_runtime_attestation_test: live/recorded split, recorded-kernel "
        "consistency, explicit independent-C7 context, path-free portability, resource controls, and "
        "configured environment acceptance without repository byte locks pass")


if __name__ == "__main__":
    main()
