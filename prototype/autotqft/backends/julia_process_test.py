#!/usr/bin/env python3
"""Focused command-shape controls for the Julia exact-process boundary."""

from pathlib import Path
import os
import signal
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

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


def check_confined_manifest_provenance():
    if sys.platform != "darwin" or not os.environ.get("JULIA_BIN"):
        return
    runtime = subprocess.run([os.environ["JULIA_BIN"], "--version"],
                             capture_output=True, text=True, check=True).stdout.split()[-1]
    recorded_version = ".".join(runtime.split(".")[:2]) + (".1" if runtime.endswith(".0") else ".0")
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        (project / "Project.toml").write_text("[deps]\n")
        manifest = ('julia_version = "%s"\nmanifest_format = "2.0"\n[deps]\n' % recorded_version).encode()
        (project / "Manifest.toml").write_bytes(manifest)
        # Downloads creates a private temporary file at load time, even when
        # no network operation is requested. Ordinary installed-package use
        # must work without granting network, child or host-write authority.
        code = b'''using Downloads
p, f = mktemp()
write(f, "private working data"); close(f)
@assert read(p, String) == "private working data"
@assert dirname(p) == ENV["TMPDIR"] == ENV["HOME"]
println(p)
open(joinpath(ENV["RESEARCH_OUTPUT"], "value.txt"), "w") do io
    print(io, sum(big(1):big(10)))
end
'''
        result, files = BACKEND.isolated_julia(code, {}, ["value.txt"], seconds=30,
            environment=dict(os.environ, JULIA_VERIFY_PROJECT=str(project), JULIA_SYSIMAGE=""))
        assert result["status"] == "completed", (result, files.get("stderr.txt"))
        assert files["output-value.txt"] == b"55"
        assert result["julia_version"] == runtime
        assert files["Manifest.toml"] == manifest
        assert not Path(files["stdout.txt"].decode().strip()).exists()
        failed, _ = BACKEND.isolated_julia(b'error("incompatible method")', {}, ["value.txt"], seconds=30,
            environment=dict(os.environ, JULIA_VERIFY_PROJECT=str(project), JULIA_SYSIMAGE=""))
        assert failed["status"] != "completed", failed
        # The shared process owner's observed cause must survive native
        # adaptation; signal injection tests transport, not CPU cost.
        stopped, _ = BACKEND.isolated_julia(
            ("ccall(:raise, Cint, (Cint,), %d)" % signal.SIGXCPU).encode(), {}, [], seconds=30,
            environment=dict(os.environ, JULIA_VERIFY_PROJECT=str(project), JULIA_SYSIMAGE=""))
        assert stopped["status"] == "resource_limit", stopped
        assert stopped["exit_code"] == -signal.SIGXCPU, stopped
        assert "SIGXCPU" in stopped["reason"] and "30 CPU-seconds" in stopped["reason"], stopped


def check_observed_capture():
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        # The child waits for the observer: delivery after exit would deadlock.
        program = """import pathlib, sys, time
sys.stderr.write('started\\n'); sys.stderr.flush()
while not pathlib.Path('observed').exists(): time.sleep(0.01)
sys.stdout.write('x'*200000); sys.stdout.flush()
sys.stderr.write('y'*200000+'\\nlast'); sys.stderr.flush()
"""
        events = []
        def observe(raw):
            events.append(raw)
            (root / 'observed').touch()
        completed = BACKEND.capture_process([sys.executable, '-c', program], repo=root,
            environment=os.environ, deadline=time.monotonic()+5, observe_stderr_line=observe)
        assert completed.returncode == 0 and completed.stdout == b'x'*200000
        assert events == [b'started\n', b'y'*200000+b'\n', b'last']
        assert completed.stderr == b''.join(events)
        def broken(raw):
            raise OSError('observation unavailable')
        ignored = BACKEND.capture_process([sys.executable, '-c', "print('ok'); import sys; print('event',file=sys.stderr)"],
            repo=root, environment=os.environ, deadline=time.monotonic()+5, text=True, observe_stderr_line=broken)
        assert ignored.stdout == 'ok\n' and ignored.stderr == 'event\n'
        children = []
        popen = subprocess.Popen
        def launch(*args, **kwargs):
            child = popen(*args, **kwargs)
            children.append(child)
            return child
        began = time.monotonic()
        with patch.object(BACKEND.subprocess, 'Popen', side_effect=launch):
            try:
                BACKEND.capture_process([sys.executable, '-c', 'import time; time.sleep(5)'],
                    repo=root, environment=os.environ, deadline=began+0.15, observe_stderr_line=broken)
            except (TimeoutError, subprocess.TimeoutExpired):
                pass
            else:
                raise AssertionError('silent observed process escaped deadline')
        assert time.monotonic()-began < 2 and children[0].poll() is not None


def check_exit_diagnostics():
    """Real short child exits reach mathematical callers without becoming verdicts."""
    from autotqft.backends import category_execution as CATEGORY, exact_runtime as RUNTIME, algebraic_products as PRODUCTS
    from autotqft.completion import quantum_group as QUANTUM, cyclic_near_group as NEAR
    from autotqft.identity import presentation_pair as PAIR
    from autotqft.search.programs.validate import classify

    assert BACKEND.process_failure_detail(7, b"last stage: \xff\n") == "returncode=7: last stage: \ufffd\n"
    assert BACKEND.process_failure_detail(-15, "") == "returncode=-15"
    assert BACKEND.process_failure_detail(None) == "exit status unavailable"
    environment = dict(os.environ, JULIA_BIN="unlaunched-julia", JULIA_VERIFY_PROJECT=".")
    cases = [(7, "raise SystemExit(7)")]
    if os.name == "posix":
        cases.append((-signal.SIGTERM, "os.kill(os.getpid(), signal.SIGTERM)"))
    for returncode, exit_code in cases:
        command = [sys.executable, "-B", "-c",
            "import os,signal,sys; sys.stderr.write('last exact stage\\n'); sys.stderr.flush(); " + exit_code]
        observed = BACKEND.capture_process(command, repo=Path.cwd(), environment=environment)
        assert observed.returncode == returncode and observed.stderr == b"last exact stage\n"
        expected = f"returncode={returncode}"

        def unavailable(action, *, captured=True):
            try:
                action()
            except (RuntimeError, ValueError) as error:
                assert expected in str(error), str(error)
                if captured:
                    assert "last exact stage" in str(error), str(error)
                assert classify(error)[0] == "unresolved", error
            else:
                raise AssertionError("failed process was accepted")

        with patch.object(BACKEND.JuliaProcessRuntime, "command", return_value=command):
            for braided, dependent in ((False, False), (True, False), (True, True)):
                result, sources = CATEGORY.native_check(b"{}", braided=braided,
                    dependent=dependent, environment=environment)
                detail = result["braiding" if dependent else "fusion"]
                assert detail["outcome"] == "UNRESOLVED" and result["runtime"] == {}
                assert expected in detail["detail"] and "last exact stage" in detail["detail"]
                assert sources, "failed native execution lost its selected source"
            result = PAIR.compare_inputs(b"left", b"right", braided=False, environment=environment)
            assert result["outcome"] == "UNRESOLVED"
            assert expected in result["detail"] and "last exact stage" in result["detail"]
            with patch.object(NEAR.FILES, "read_regular", side_effect=AssertionError("failed constructor read output")):
                unavailable(lambda: NEAR.complete("source.json", "output.json", environment=environment), captured=False)
        with patch.object(BACKEND, "configured_julia_command", return_value=command):
            unavailable(lambda: QUANTUM.generate_a1(1, environment=environment))
            unavailable(lambda: RUNTIME.observe(environment))
        with patch.object(CATEGORY._LineWorker, "request", side_effect=RuntimeError(
                'category worker failed: '+BACKEND.process_failure_detail(returncode,observed.stderr))):
            unavailable(lambda: CATEGORY.verify_record(b"{}", braided=False))
        with patch.object(BACKEND, "resolve_configured_julia_process"), \
                patch.object(BACKEND, "capture_process", return_value=observed):
            unavailable(lambda: PRODUCTS._native_products(b"[]", environment=environment))
    print("EXACT_EXIT_DIAGNOSTICS_PASS", flush=True)


def check_scalar_exit_diagnostics():
    """Existing scalar proof routes retain failure codes, even without runtime output."""
    from autotqft.backends import exact_runtime as RUNTIME
    from autotqft.evidence import exact_json as JSON
    from autotqft.identity import complete_scalar as SCALAR, independent_scalar as C7, scalar_quotient as QUOTIENT
    from autotqft.verification import independent_scalar_c6 as C6, scalar_coverage as COVERAGE
    from autotqft.completion import scalar as COMPLETION

    environment = dict(os.environ, JULIA_BIN="unlaunched-julia", JULIA_VERIFY_PROJECT=".")
    failed = subprocess.CompletedProcess([], 7, b"", None)
    request = JSON.source_bytes(dict(schema=C6.INPUT_SCHEMA, source_id="exit-control",
                                    fusion_presentations=[], braided_presentations=[]))
    calls = [lambda: SCALAR._run_native([], environment, budget=None),
             lambda: C7._run_evaluator({}, julia_bin="unlaunched-julia", julia_project="."),
             lambda: C6.run_kernel(request, {}, environment)]
    with patch.object(BACKEND, "configured_julia_command", return_value=["unlaunched-julia"]), \
            patch.object(BACKEND, "capture_process", return_value=failed), \
            patch.object(subprocess, "run", return_value=failed), \
            patch.object(RUNTIME, "observe", return_value={}):
        for call in calls:
            try:
                call()
            except RuntimeError as error:
                assert "returncode=7" in str(error), str(error)
            else:
                raise AssertionError("failed scalar kernel was accepted")

    for kind, coverage in (("fusion", COVERAGE.FUSION), ("braiding", COVERAGE.BRAIDING)):
        for observed in (False, True):
            def run(command, **_options):
                if observed:
                    path, = [Path(p) for p in command if Path(p).name == "runtime-observation.json"]
                    path.write_bytes(b"{}")
                return failed
            with patch.object(subprocess, "run", side_effect=run), \
                    patch.object(RUNTIME, "observe", return_value={}), \
                    patch.object(BACKEND, "resolve_configured_julia_process",
                        return_value=BACKEND.JuliaProcessRuntime.from_environment(environment)):
                calls = [lambda: QUOTIENT._run_kernel(kind, [], domain_raw=b"{}", environment=environment,
                            implementation_snapshot={p: b"" for p in QUOTIENT._JULIA_SNAPSHOT_FILES}),
                         lambda: coverage._run_kernel(b"{}", b"{}", [], {}, environment=environment,
                            implementation_snapshot={p: b"" for p in coverage._JULIA_SNAPSHOT_FILES})]
                for call in calls:
                    try:
                        result, _runtime = call()
                    except RuntimeError as error:
                        assert not observed and "returncode=7" in str(error), str(error)
                    else:
                        assert observed and result["outcome"] == "IMPLEMENTATION_FAILURE", result
                        assert "returncode=7" in result["detail"], result
    for code, trailing in ((7, ""), (0, "unexpected response"), (0, "")):
        # Isolate orderly close from mathematical startup; use a real child.
        session = object.__new__(COMPLETION.CausalProposalCampaignSession)
        session._closed = session._poisoned = False
        session._temporary = session._stderr_reader = None
        session._process = subprocess.Popen([sys.executable, "-B", "-c",
            f"import sys; sys.stdin.read(); sys.stdout.write({trailing!r}); sys.exit({code})"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        child = session._process
        try:
            session.close()
        except COMPLETION.CausalProposalCampaignUnavailable as error:
            assert (code or trailing) and f"returncode={code}" in str(error), str(error)
        else:
            assert code == 0 and not trailing, "failed scalar close was accepted"
        finally:
            session._abort()
        session.close()
        assert child.returncode == code and session._process is None
    print("SCALAR_EXIT_DIAGNOSTICS_PASS", flush=True)


def check_confined_cache_reuse():
    if sys.platform != "darwin" or not os.environ.get("JULIA_BIN"):
        return
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        project, depot = root / "project", root / "depot"
        package = depot / "packages" / "CacheProbe" / "selected"
        project.mkdir()
        (package / "src").mkdir(parents=True)
        package_source = b'''module CacheProbe
const PRECOMPILED = ccall(:jl_generating_output, Cint, ()) != 0
answer() = 6*7
end
'''
        (package / "src/CacheProbe.jl").write_bytes(package_source)
        uuid = "557ec60e-5a64-4b85-9a8e-562907a81823"
        (package / "Project.toml").write_text('name = "CacheProbe"\nuuid = "' + uuid + '"\nversion = "0.1.0"\n')
        (project / "Project.toml").write_text('[deps]\nCacheProbe = "' + uuid + '"\n')
        (project / "Manifest.toml").write_text(
            'manifest_format = "2.0"\n[[deps.CacheProbe]]\npath = "' + str(package) +
            '"\nuuid = "' + uuid + '"\nversion = "0.1.0"\n')
        environment = dict(os.environ, JULIA_VERIFY_PROJECT=str(project),
                           JULIA_DEPOT_PATH=str(depot), JULIA_SYSIMAGE="")
        runtime = BACKEND.JuliaProcessRuntime.from_environment(environment)
        # Trusted fixture setup writes only this disposable depot. The actual
        # method must load it without package installation or precompilation.
        subprocess.run(runtime.command("-e", "using CacheProbe; @assert CacheProbe.PRECOMPILED"),
                       env=environment, cwd=project, capture_output=True, check=True, timeout=30)
        cache, = (depot / "compiled").glob("v*/CacheProbe")
        originals = {p.relative_to(cache): p.read_bytes() for p in cache.rglob("*") if p.is_file()}
        foreign = cache.with_name("Unselected")
        foreign.mkdir()
        (foreign / "private.txt").write_text("unselected canary")
        # Existing caches are installed-code inputs, not permission to read
        # another package's cache or to change the selected package/cache.
        code = ('''
using CacheProbe
@assert CacheProbe.PRECOMPILED == EXPECT_CACHED
@assert CacheProbe.answer() == 42
denied = 0
for action in (() -> write(raw"CACHE_WRITE", "changed"),
               () -> write(raw"SOURCE_WRITE", "changed"),
               () -> read(raw"FOREIGN_READ", String))
    try
        action()
    catch
        global denied += 1
    end
end
@assert denied == 3
write(joinpath(ENV["RESEARCH_OUTPUT"], "value.txt"), string(CacheProbe.answer()))
'''.replace("CACHE_WRITE", str(cache / "forbidden"))
           .replace("SOURCE_WRITE", str(package / "forbidden"))
           .replace("FOREIGN_READ", str(foreign / "private.txt")))
        for expected in (True, False):
            result, files = BACKEND.isolated_julia(
                code.replace("EXPECT_CACHED", str(expected).lower()).encode(), {}, ["value.txt"],
                seconds=30, environment=environment)
            assert result["status"] == "completed", (result, files.get("stderr.txt"))
            assert files["output-value.txt"] == b"42"
            assert result["package_caches"] == "existing_read_only"
            assert not (cache / "forbidden").exists()
            assert not (package / "forbidden").exists()
            if expected:
                assert originals == {p.relative_to(cache): p.read_bytes()
                                     for p in cache.rglob("*") if p.is_file()}
                # Missing caches must still load source in-process, without
                # creating a cache or selecting unrestricted execution.
                cache.rename(cache.with_name("retained-original"))
            else:
                assert not cache.exists()
        assert (foreign / "private.txt").read_text() == "unselected canary"
        assert (package / "src/CacheProbe.jl").read_bytes() == package_source
        # An empty TOML key must not select the entire runtime cache tree.
        (project / "Manifest.toml").write_text('[deps]\n"" = []\n')
        result, _ = BACKEND.isolated_julia(b'error("must not execute")', {}, [],
                                         seconds=30, environment=environment)
        assert result["status"] == "unavailable", result


def main():
    check_observed_capture()
    check_exit_diagnostics()
    check_scalar_exit_diagnostics()
    check_confined_manifest_provenance()
    check_confined_cache_reuse()
    # A resolver may launch Julia itself. The shared capture boundary owns the
    # whole process group, and a timeout must never select an unbounded fallback.
    with patch.object(BACKEND.subprocess, "Popen", wraps=subprocess.Popen) as launch:
        try:
            BACKEND.capture_process([sys.executable, "-c", "import time; time.sleep(5)"],
                repo=Path.cwd(), environment=os.environ, deadline=time.monotonic() - 1)
        except TimeoutError:
            pass
        else:
            raise AssertionError("expired deadline launched a process")
        launch.assert_not_called()
    children = []
    original_popen = subprocess.Popen
    def launch_child(*args, **kwargs):
        child = original_popen(*args, **kwargs)
        children.append(child)
        return child
    began = time.monotonic()
    with patch.object(BACKEND.subprocess, "Popen", side_effect=launch_child):
        try:
            BACKEND.capture_process([sys.executable, "-c", "import time; time.sleep(5)"],
                repo=Path.cwd(), environment=os.environ, deadline=began + 0.15)
        except subprocess.TimeoutExpired:
            pass
        else:
            raise AssertionError("stalled process escaped its deadline")
    assert time.monotonic() - began < 2
    assert len(children) == 1 and children[0].poll() is not None
    with tempfile.TemporaryFile(mode="w+") as progress:
        completed = BACKEND.capture_process(
            [sys.executable, "-c", "import sys; print('result'); print('progress', file=sys.stderr)"],
            repo=Path.cwd(), environment=os.environ, text=True, stderr=progress)
        assert completed.returncode == 0 and completed.stdout == "result\n" and completed.stderr is None
        progress.seek(0)
        assert progress.read() == "progress\n"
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
    original_run = BACKEND.capture_process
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

        BACKEND.capture_process = agreeing_run
        try:
            command = BACKEND.configured_julia_command(
                environment, "driver.jl", "arg", repo=root)
        finally:
            BACKEND.capture_process = original_run
        assert command == [
            "julia", "--startup-file=no", "--history-file=no",
            "-J", str(image), "--project=" + str(project),
            "driver.jl", "arg",
        ]
        assert calls[0][0] == [
            "sh", str(resolver), str(project), str(root)]
        assert calls[0][1]["deadline"] is None
        assert calls[0][1]["new_session"] is True
        with patch.object(BACKEND, "capture_process", side_effect=agreeing_run):
            BACKEND.configured_julia_command(environment, "driver.jl", repo=root, deadline=123,new_session=False)
        assert calls[-1][1]["deadline"] == 123
        assert calls[-1][1]["new_session"] is False
        for failure in (TimeoutError("exhausted"), subprocess.TimeoutExpired("resolver", 0.1)):
            with patch.object(BACKEND, "capture_process", side_effect=failure):
                try:
                    BACKEND.configured_julia_command(environment, "driver.jl", repo=root, deadline=123)
                except type(failure):
                    pass
                else:
                    raise AssertionError("exhausted resolver fell back to plain Julia")

        def disagreeing_run(_command, **_keywords):
            return _Completed(stdout=b"/different/image\n")

        BACKEND.capture_process = disagreeing_run
        try:
            fallback = BACKEND.configured_julia_command(
                environment, "driver.jl", "arg", repo=root)
        finally:
            BACKEND.capture_process = original_run
        assert fallback == [
            "julia", "--startup-file=no", "--history-file=no",
            "--project=" + str(project), "driver.jl", "arg",
        ]

        BACKEND.capture_process = agreeing_run
        try:
            resolved = BACKEND.resolve_configured_julia_process(
                environment, repo=root)
        finally:
            BACKEND.capture_process = original_run
        assert resolved.runtime == BACKEND.JuliaProcessRuntime(
            executable="julia", project=str(project))
        assert resolved.sysimage == str(image)

        if os.name == "posix":
            resolver.write_text('"$JULIA_BIN" -c "import time; time.sleep(5)" &\necho $!\nwait\n')
            for new_session in (True,False):
                began = time.monotonic()
                try:
                    BACKEND.configured_julia_command(dict(environment, JULIA_BIN=sys.executable),
                        "driver.jl", repo=root, deadline=began + 0.15,new_session=new_session)
                except subprocess.TimeoutExpired as exc:
                    descendant = int(exc.output.strip())
                else:
                    raise AssertionError("stalled resolver escaped its deadline")
                assert time.monotonic() - began < 2
                # A terminated child may briefly be a zombie awaiting OS reaping,
                # but it must not keep running after its resolver has timed out.
                for _ in range(50):
                    status = subprocess.run(["ps", "-p", str(descendant), "-o", "stat="],
                        capture_output=True, text=True, check=False).stdout.strip()
                    if not status or status.startswith("Z"):
                        break
                    time.sleep(0.01)
                else:
                    raise AssertionError("resolver left its Julia child running")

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
