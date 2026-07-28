"""Focused portability and fail-closed tests for exact runtime evidence."""

import copy
import json
import math
import os
import shutil
import tempfile

import exact_runtime_attestation as RUNTIME


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _must_fail(action):
    try:
        action()
    except (ValueError, TypeError):
        return
    raise AssertionError("invalid exact-runtime evidence was accepted")


def _rehash(attestation):
    attestation["attestation_id"] = RUNTIME._attestation_id(
        attestation["observation_context"], attestation["body"])
    return attestation


def main():
    environment = dict(os.environ)
    solver = RUNTIME.observe(
        environment,
        observation_context="first_positive_solver_process",
        repo=REPO)
    replay = RUNTIME.observe(
        environment,
        observation_context="first_positive_fresh_replay_process",
        repo=REPO)
    RUNTIME.validate_live(solver, repo=REPO)
    RUNTIME.validate_recorded(solver, repo=REPO)
    RUNTIME.validate_live(replay, repo=REPO)
    assert set(solver["body"]) == set(RUNTIME.REQUIRED_KEYS)
    assert solver["body"] == replay["body"]
    assert solver["attestation_id"] != replay["attestation_id"]
    assert RUNTIME.canonical_digest(solver) != (
        RUNTIME.canonical_digest(replay))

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
    _must_fail(lambda: RUNTIME.validate_recorded(
        stale_manifest, repo=REPO))

    stale_package = copy.deepcopy(solver)
    stale_package["body"]["oscar_environment"]["package_versions"][
        "Nemo"] = {"manifest": "9.9.9", "runtime": "9.9.9"}
    _rehash(stale_package)
    _must_fail(lambda: RUNTIME.validate_recorded(
        stale_package, repo=REPO))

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

    for invalid_timeout in (
            True, False, 0, -1, math.nan, math.inf, -math.inf, "1"):
        _must_fail(lambda invalid_timeout=invalid_timeout:
                   RUNTIME._resource_controls(invalid_timeout))

    # A machine-local path may point to an identical copy of the pins, but a
    # byte-different Project or Manifest must fail before Julia starts.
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
        _must_fail(lambda: RUNTIME.observe(
            copied_environment,
            observation_context="first_positive_solver_process",
            repo=REPO))

    print(
        "exact_runtime_attestation_test: live/recorded split, pinned-kernel "
        "consistency, path-free portability, resource controls, and "
        "byte-identical external project acceptance pass")


if __name__ == "__main__":
    main()
