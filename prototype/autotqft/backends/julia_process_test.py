#!/usr/bin/env python3
"""Focused command-shape controls for the Julia exact-process boundary."""

from pathlib import Path
import tempfile

from . import julia_process as BACKEND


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


class _Pipe:
    def __init__(self, lines):
        self._lines = lines

    def __iter__(self):
        return iter(self._lines)


class _Process:
    def __init__(self, command, keywords, calls):
        calls.append((command, keywords))
        self.stderr = _Pipe([b"first\n", b"second\n"])

    def __enter__(self):
        return self

    def __exit__(self, _kind, _value, _traceback):
        return False

    def wait(self):
        return 7


def main():
    files = {"input.json": b"{}", "jl/src/kernel.jl": b"\x00\xffexact\n"}
    try:
        with BACKEND.staged_julia_inputs(files, prefix="autotqft-input-test-") as root:
            assert {p.relative_to(root).as_posix(): p.read_bytes()
                    for p in Path(root).rglob("*") if p.is_file()} == files
            raise RuntimeError("caller failed")
    except RuntimeError as exc:
        assert str(exc) == "caller failed"
    assert not Path(root).exists()
    for name in ("", ".", "../escape", "/absolute", "a/../b", "a//b", "a\\b", 1):
        try:
            with BACKEND.staged_julia_inputs({name: b""}, prefix="autotqft-input-test-"):
                raise AssertionError("unsafe input name accepted")
        except ValueError:
            pass
    try:
        with BACKEND.staged_julia_inputs({"input": "not bytes"}, prefix="autotqft-input-test-"):
            raise AssertionError("mutable/nonbyte input accepted")
    except TypeError:
        pass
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

        BACKEND.subprocess.run = agreeing_run
        try:
            resolved = BACKEND.resolve_configured_julia_process(
                environment, repo=root)
        finally:
            BACKEND.subprocess.run = original_run
        assert resolved.runtime == BACKEND.JuliaProcessRuntime(
            executable="julia", project=str(project))
        assert resolved.sysimage == str(image)

        original_popen = BACKEND.subprocess.Popen
        process_calls = []
        observed = []

        def fake_popen(command, **keywords):
            return _Process(command, keywords, process_calls)

        BACKEND.subprocess.Popen = fake_popen
        try:
            streamed = BACKEND.stream_resolved_julia_process(
                resolved, "driver.jl", "request.json",
                repo=root, environment=environment,
                observe_stderr_line=lambda line: observed.append(line))
            inert = BACKEND.stream_resolved_julia_process(
                resolved, "driver.jl", repo=root, environment=environment,
                observe_stderr_line=lambda _line: 1 / 0)
        finally:
            BACKEND.subprocess.Popen = original_popen
        assert streamed == BACKEND.JuliaProcessExit(7, 2, 0)
        assert inert == BACKEND.JuliaProcessExit(7, 2, 2)
        assert observed == [b"first\n", b"second\n"]
        assert process_calls[0][0] == [
            "julia", "--startup-file=no", "--history-file=no",
            "-J", str(image), "--project=" + str(project),
            "driver.jl", "request.json"]
        assert process_calls[0][1]["cwd"] == str(root)
        assert process_calls[0][1]["stdin"] is BACKEND.subprocess.DEVNULL
        assert process_calls[0][1]["stdout"] is BACKEND.subprocess.DEVNULL
        assert process_calls[0][1]["stderr"] is BACKEND.subprocess.PIPE

    print(
        "backends.julia_process_test: configuration rejection, no-sysimage, "
        "valid-sysimage, resolver-disagreement, fixed command shape, and "
        "verdict-inert live stderr streaming PASS")


if __name__ == "__main__":
    main()
