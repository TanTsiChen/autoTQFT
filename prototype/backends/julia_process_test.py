#!/usr/bin/env python3
"""Focused command-shape controls for the Julia exact-process boundary."""

from pathlib import Path
import tempfile

from . import julia_process as BACKEND
import solver_verifier_proposal_adapters as CURRENT_PROPOSAL


def _must_reject(action):
    try:
        action()
    except BACKEND.ExactBackendProcessConfigurationError:
        return
    raise AssertionError("exact-backend process boundary accepted bad config")


class _Completed:
    def __init__(self, returncode=0, stdout=b""):
        self.returncode = returncode
        self.stdout = stdout


def main():
    _must_reject(lambda: BACKEND.JuliaProcessRuntime.from_environment({}))
    _must_reject(lambda: BACKEND.JuliaProcessRuntime.from_environment({
        "JULIA_BIN": "julia",
        "JULIA_VERIFY_PROJECT": 3,
    }))
    runtime = BACKEND.JuliaProcessRuntime.from_environment({
        "JULIA_BIN": " /runtime/julia ",
        "JULIA_VERIFY_PROJECT": " /runtime/project ",
    })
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

    original_run = BACKEND.subprocess.run
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        project = root / "project"
        project.mkdir()
        resolver = project / "latest_sysimage.sh"
        resolver.write_bytes(b"resolver placeholder\n")
        image = root / "packages.so"
        image.write_bytes(b"image")
        environment = {
            "JULIA_BIN": "julia",
            "JULIA_VERIFY_PROJECT": str(project),
            "JULIA_SYSIMAGE": str(image),
        }
        calls = []

        def agreeing_run(command, **keywords):
            calls.append((command, keywords))
            return _Completed(stdout=(str(image) + "\n").encode("utf-8"))

        BACKEND.subprocess.run = agreeing_run
        try:
            command = BACKEND.configured_julia_command(
                environment, "driver.jl", "arg", repo=root)
        finally:
            BACKEND.subprocess.run = original_run
        assert command == [
            "julia", "--startup-file=no", "--history-file=no",
            "-J", str(image), "--project=" + str(project),
            "driver.jl", "arg",
        ]
        assert calls[0][0] == [
            "sh", str(resolver), str(project), str(root)]
        assert calls[0][1]["check"] is False

        def disagreeing_run(_command, **_keywords):
            return _Completed(stdout=b"/different/image\n")

        BACKEND.subprocess.run = disagreeing_run
        try:
            fallback = BACKEND.configured_julia_command(
                environment, "driver.jl", "arg", repo=root)
        finally:
            BACKEND.subprocess.run = original_run
        assert fallback == [
            "julia", "--startup-file=no", "--history-file=no",
            "--project=" + str(project), "driver.jl", "arg",
        ]

    print(
        "backends.julia_process_test: configuration rejection, no-sysimage, "
        "valid-sysimage, resolver-disagreement, and predecessor command "
        "shape differential PASS")


if __name__ == "__main__":
    main()
