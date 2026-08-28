#!/usr/bin/env python3
"""Focused controls for the inactive exact-backend process adapter."""

from pathlib import Path
import subprocess
import tempfile

import exact_backend_process_adapter_candidate as ADAPTER
import solver_verifier_proposal_adapters as CURRENT_PROPOSAL


def _must_reject(action):
    try:
        action()
    except ADAPTER.ExactBackendProcessConfigurationError:
        return
    raise AssertionError("exact-backend process adapter accepted bad config")


class _Completed:
    def __init__(self, returncode=0, stdout=b""):
        self.returncode = returncode
        self.stdout = stdout


def main():
    _must_reject(lambda: ADAPTER.JuliaProcessRuntime.from_environment({}))
    _must_reject(lambda: ADAPTER.JuliaProcessRuntime.from_environment({
        "JULIA_BIN": "julia",
        "JULIA_VERIFY_PROJECT": 3,
    }))
    runtime = ADAPTER.JuliaProcessRuntime.from_environment({
        "JULIA_BIN": " /runtime/julia ",
        "JULIA_VERIFY_PROJECT": " /runtime/project ",
    })
    assert runtime == ADAPTER.JuliaProcessRuntime(
        executable="/runtime/julia", project="/runtime/project")
    assert runtime.command("driver.jl", "arg") == [
        "/runtime/julia", "--startup-file=no", "--history-file=no",
        "--project=/runtime/project", "driver.jl", "arg",
    ]
    assert runtime.command(
        Path("driver.jl"), sysimage="/runtime/packages.so") == [
            "/runtime/julia", "--startup-file=no", "--history-file=no",
            "-J", "/runtime/packages.so", "--project=/runtime/project",
        "driver.jl",
    ]
    assert runtime.command("driver.jl", "arg") == (
        CURRENT_PROPOSAL._proposal_julia_command(
            {}, "/runtime/julia", "/runtime/project", "driver.jl", "arg"))

    original_run = ADAPTER.subprocess.run
    run_calls = []

    def fake_run(command, **keywords):
        run_calls.append((command, keywords))
        return _Completed(returncode=7, stdout=b"uninterpreted")

    ADAPTER.subprocess.run = fake_run
    try:
        environment = {"EXACT_TEST": "1"}
        completed = runtime.run(
            "one-shot.jl", environment=environment, cwd="/repo",
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        assert completed.returncode == 7
    finally:
        ADAPTER.subprocess.run = original_run

    assert run_calls[0][0][-1] == "one-shot.jl"
    assert run_calls[0][1]["check"] is False
    assert run_calls[0][1]["env"] == {"EXACT_TEST": "1"}

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        project = root / "project"
        project.mkdir()
        resolver = project / "latest_sysimage.sh"
        resolver.write_bytes(b"resolver placeholder\n")
        image = root / "packages.so"
        image.write_bytes(b"image")
        resolved_runtime = ADAPTER.JuliaProcessRuntime(
            executable="julia", project=str(project))
        environment = {"JULIA_SYSIMAGE": str(image)}
        calls = []

        def agreeing_run(command, **keywords):
            calls.append((command, keywords))
            return _Completed(stdout=(str(image) + "\n").encode("utf-8"))

        ADAPTER.subprocess.run = agreeing_run
        try:
            assert ADAPTER.resolve_package_sysimage(
                environment, resolved_runtime, repo=root) == str(image)
        finally:
            ADAPTER.subprocess.run = original_run
        assert calls[0][0] == [
            "sh", str(resolver), str(project), str(root)]
        assert calls[0][1]["check"] is False

        differential_calls = []

        def differential_agreement(command, **keywords):
            differential_calls.append((command, keywords))
            return _Completed(stdout=(str(image) + "\n").encode("utf-8"))

        ADAPTER.subprocess.run = differential_agreement
        try:
            current_command = CURRENT_PROPOSAL._proposal_julia_command(
                environment, "julia", str(project), "driver.jl", "arg")
            selected_image = ADAPTER.resolve_package_sysimage(
                environment, resolved_runtime,
                repo=CURRENT_PROPOSAL._REPO)
            candidate_command = resolved_runtime.command(
                "driver.jl", "arg", sysimage=selected_image)
        finally:
            ADAPTER.subprocess.run = original_run
        assert candidate_command == current_command
        assert candidate_command == [
            "julia", "--startup-file=no", "--history-file=no",
            "-J", str(image), "--project=" + str(project),
            "driver.jl", "arg",
        ]
        assert len(differential_calls) == 2
        assert differential_calls[0] == differential_calls[1]

        def disagreeing_run(_command, **_keywords):
            return _Completed(stdout=b"/different/image\n")

        ADAPTER.subprocess.run = disagreeing_run
        try:
            assert ADAPTER.resolve_package_sysimage(
                environment, resolved_runtime, repo=root) is None
        finally:
            ADAPTER.subprocess.run = original_run

        fallback_calls = []

        def differential_disagreement(command, **keywords):
            fallback_calls.append((command, keywords))
            return _Completed(stdout=b"/different/image\n")

        ADAPTER.subprocess.run = differential_disagreement
        try:
            current_fallback = CURRENT_PROPOSAL._proposal_julia_command(
                environment, "julia", str(project), "driver.jl", "arg")
            selected_fallback = ADAPTER.resolve_package_sysimage(
                environment, resolved_runtime,
                repo=CURRENT_PROPOSAL._REPO)
            candidate_fallback = resolved_runtime.command(
                "driver.jl", "arg", sysimage=selected_fallback)
        finally:
            ADAPTER.subprocess.run = original_run
        assert selected_fallback is None
        assert candidate_fallback == current_fallback
        assert candidate_fallback == [
            "julia", "--startup-file=no", "--history-file=no",
            "--project=" + str(project), "driver.jl", "arg",
        ]
        assert len(fallback_calls) == 2
        assert fallback_calls[0] == fallback_calls[1]

    assert ADAPTER.candidate_status() == {
        "schema": "exact-backend-process-adapter-status@v1-candidate",
        "activation": "NOT_ACTIVE",
        "environment_scrubbing_owned": False,
        "runtime_attestation_owned": False,
        "stdout_contract_owned": False,
        "failure_semantics_owned": False,
        "resume_semantics_owned": False,
        "scientific_authority": False,
        "verification_authority": False,
        "migration_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    print(
        "exact_backend_process_adapter_candidate_test: no-sysimage, "
        "valid-sysimage, and resolver-disagreement command differentials; "
        "uninterpreted launch and all-false inactive status PASS")


if __name__ == "__main__":
    main()
