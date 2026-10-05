"""Finite confined research execution, shared by Python and Julia adapters.

Only copied inputs and selected installed runtimes are readable. Writes stay
in named outputs and bounded, disposable private temporary storage.
No network, child processes or unrestricted fallback.
Operational success is research data, never scientific acceptance.
"""

import json
import math
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time


MAX_OUTPUT_BYTES = 4 * 1024**2
# Standard process keys, local to this boundary. The numerical driver is
# independently executable; importing it just to share constants couples lifetimes.
THREAD_ENV = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")


def positive_limits(**values):
    for name, value in values.items():
        if type(value) is not int or value < 1:
            raise ValueError(name + " must be a positive integer.")


def execution_capability(*, max_seconds=60, memory_bytes=2*1024**3,
                         output_bytes=MAX_OUTPUT_BYTES):
    positive_limits(max_seconds=max_seconds, memory_bytes=memory_bytes, output_bytes=output_bytes)
    raw = os.environ.get('AUTOTQFT_EXECUTION_THREADS')
    if raw is not None and not re.fullmatch(r'[1-9][0-9]*', raw):
        raise ValueError('Execution thread allocation must be a positive integer.')
    threads = int(raw) if raw is not None else os.cpu_count()
    if threads is None:
        raise ValueError('Execution CPU capacity is unavailable.')
    return {"backend": "macos-seatbelt", "available": sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(),
            "network": "denied", "child_processes": "denied", "environment": "explicit_clean_allowlist",
            "max_seconds": max_seconds, "max_output_bytes_per_file": output_bytes,
            "max_temporary_bytes": output_bytes,
            "temporary_storage": "Private HOME/TMPDIR, discarded after each call; sampled disk charge (at least 4 KiB per entry) shares the output-byte ceiling. Only declared outputs are returned.",
            "polled_resident_bytes": memory_bytes, "threads": threads,
            "thread_allocation_source": "execution_grant" if raw is not None else "logical_cpu_capacity_hint",
            "memory_limit_scope": "RSS sampled every 0.1 seconds; transient overshoot is possible",
            "authority": "proposal_diagnostic_only_not_independent_verification_or_blind_numerics"}


def observe(observer, phase, **values):
    if observer is not None:
        try:
            observer({"phase": phase, **values})
        except Exception:
            pass  # An observer never decides or interrupts the computation.


def _temporary_bytes(root, limit):
    """Bound private scratch use, without following symlinks or counting forever.

    Charge at least one 4-KiB block per entry, including directories. This
    bounds tiny-file trees as well as payloads; concurrent deletion is normal.
    """
    total = 0
    def visit(directory):
        nonlocal total
        with os.scandir(directory) as entries:
            for entry in entries:
                try:
                    value = entry.stat(follow_symlinks=False)
                    total += max(4096, value.st_size, value.st_blocks * 512)
                    if total > limit:
                        return
                    if stat.S_ISDIR(value.st_mode):
                        child = os.open(entry.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
                        try:
                            visit(child)
                        finally:
                            os.close(child)
                        if total > limit:
                            return
                except (FileNotFoundError, NotADirectoryError):
                    continue
    descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        visit(descriptor)
    finally:
        os.close(descriptor)
    return total


def run_confined(command, *, source, root, executables, read_roots, env, outputs,
                 seconds, memory_bytes, output_bytes, threads=1, nofile=None,
                 observer=None, started=None):
    """Own one process from launch through cleanup and bounded output reading.

    Language adapters own runtime resolution, input staging and result formats.
    This primitive grants no host-shell or general filesystem access.
    """
    positive_limits(seconds=seconds, memory_bytes=memory_bytes, output_bytes=output_bytes, threads=threads)
    if len(set(outputs)) != len(outputs) or any(
            not isinstance(name, str) or not name or Path(name).name != name or
            name in (".", "..") or "\\" in name for name in outputs):
        raise ValueError("Confined outputs must be distinct flat filenames.")
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").is_file():
        return {"status": "unavailable", "reason": "No qualified confined execution backend on this platform."}, {}
    import resource
    began = time.monotonic() if started is None else started
    deadline = began + seconds
    destination = root / "outputs"
    scratch = root / "scratch"
    scratch.mkdir()
    env = {**env, "HOME": str(scratch), "TMPDIR": str(scratch)}
    quote = lambda path: json.dumps(str(path), ensure_ascii=False)
    reads = [*read_roots, source, destination, scratch, Path("/System/Library"),
             Path("/usr/lib"), Path("/private/var/db/dyld")]
    profile = ('(version 1)\n(deny default)\n'
               '(allow process-exec ' + ' '.join('(literal ' + quote(p) + ')' for p in executables) + ')\n'
               '(allow file-read* (literal "/") ' + ' '.join('(subpath ' + quote(p) + ')' for p in reads) + ')\n'
               '(allow file-read-metadata)\n(allow sysctl-read)\n'
               '(allow mach-lookup (global-name "com.apple.system.logger"))\n'
               '(allow file-read* file-write* (literal "/dev/null"))\n'
               '(allow file-write* (subpath ' + quote(scratch) + '))\n' +
               ('(allow file-write* ' + ' '.join('(literal ' + quote(destination / p) + ')' for p in outputs) + ')\n' if outputs else ''))
    (root / "profile.sb").write_text(profile)

    def limits():
        selected = [(resource.RLIMIT_CPU, math.ceil(seconds)*threads),
                    (resource.RLIMIT_FSIZE, output_bytes), (resource.RLIMIT_CORE, 0)]
        if nofile is not None:
            selected.append((resource.RLIMIT_NOFILE, nofile))
        for kind, value in selected:
            resource.setrlimit(kind, (value, value))

    position = 0

    def drain(progress, final=False):
        nonlocal position
        progress.seek(position)
        for line in progress:
            if not final and not line.endswith(b"\n"):
                break
            position += len(line)
            try:
                event = json.loads(line)
                if isinstance(event, dict):
                    observe(observer, "observation", event=event)
            except (ValueError, UnicodeError, RecursionError):
                pass

    result, files = {}, {}
    with (root / "stdout").open("wb") as stdout, (root / "stderr").open("wb") as stderr:
        if time.monotonic() >= deadline:
            return {"status": "resource_limit", "reason": "Wall budget exhausted before confined launch.",
                    "seconds": time.monotonic() - began}, files
        try:
            child = subprocess.Popen(["/usr/bin/sandbox-exec", "-f", str(root / "profile.sb"), *command],
                cwd=source, env=env, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                close_fds=True, start_new_session=True, preexec_fn=limits)
        except (OSError, subprocess.SubprocessError) as exc:
            return {"status": "unavailable", "reason": "Confined process launch failed: " + type(exc).__name__}, files
        status, peak_rss, peak_temporary = "execution_failed", 0, 0
        try:
            with (root / "stderr").open("rb") as progress:
                while child.poll() is None:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        status = "resource_limit"
                        result["reason"] = "Wall limit reached: %d seconds." % seconds
                        break
                    sampled = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(child.pid)],
                        capture_output=True, text=True, timeout=min(2, remaining), env={"PATH": "/usr/bin:/bin"})
                    if sampled.returncode == 0:
                        peak_rss = max(peak_rss, int(sampled.stdout.strip())*1024)
                    elif child.poll() is None:
                        raise OSError("Unable to sample confined process memory.")
                    drain(progress)
                    peak_temporary = max(peak_temporary, _temporary_bytes(scratch, output_bytes))
                    if time.monotonic() >= deadline:
                        status = "resource_limit"
                        result["reason"] = "Wall limit reached: %d seconds." % seconds
                        break
                    if peak_rss > memory_bytes:
                        status = "resource_limit"
                        result["reason"] = "Sampled RSS exceeds allowance: %d > %d bytes." % (peak_rss, memory_bytes)
                        break
                    if peak_temporary > output_bytes:
                        status = "resource_limit"
                        result["reason"] = "Sampled temporary storage exceeds allowance: %d > %d bytes." % (peak_temporary, output_bytes)
                        break
                    try:
                        child.wait(timeout=min(0.1, max(0, deadline-time.monotonic())))
                    except subprocess.TimeoutExpired:
                        pass
            if status != "resource_limit":
                status = "completed" if child.returncode == 0 else "execution_failed"
            peak_temporary = max(peak_temporary, _temporary_bytes(scratch, output_bytes))
            if peak_temporary > output_bytes:
                status = "resource_limit"
                result.setdefault("reason", "Sampled temporary storage exceeds allowance: %d > %d bytes." % (peak_temporary, output_bytes))
        except subprocess.TimeoutExpired:
            status = "resource_limit" if time.monotonic() >= deadline else "implementation_failure"
            result["reason"] = ("Wall limit reached during resource monitoring: %d seconds." % seconds
                                if status == "resource_limit" else "Resource monitoring timed out.")
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            status = "implementation_failure"
            result["reason"] = "Resource monitoring failed: " + type(exc).__name__
        finally:
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            exit_code = child.wait()
    with (root / "stderr").open("rb") as progress:
        drain(progress, final=True)
    for name in ("stdout", "stderr"):
        files[name + ".txt"] = (root / name).read_bytes()
        if len(files[name + ".txt"]) >= output_bytes:
            status = "resource_limit"
            result.setdefault("reason", "%s reached the per-file output allowance: %d bytes." % (name, output_bytes))
    if exit_code in {-signal.SIGXCPU, -signal.SIGXFSZ}:
        status = "resource_limit"
        # Report the observed signal and configured allowance, not a guessed
        # memory failure. An unexplained SIGKILL is not evidence of a limit.
        allowance = ("%d CPU-seconds" % (math.ceil(seconds)*threads)
                     if exit_code == -signal.SIGXCPU else "%d bytes per file" % output_bytes)
        result.setdefault("reason", "Process exited with %s; configured allowance: %s." % (
            signal.Signals(-exit_code).name, allowance))
    missing = []
    for name in outputs:
        path = destination / name
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
            status = "invalid_output"
        elif not path.exists():
            missing.append(name)
        elif path.stat().st_size > output_bytes:
            status = "resource_limit"
            result.setdefault("reason", "Output %s exceeds the per-file allowance: %d bytes." % (name, output_bytes))
        else:
            files["output-" + name] = path.read_bytes()
    if missing and status == "completed":
        status = "incomplete_output"
    result.update(status=status, exit_code=exit_code, seconds=time.monotonic()-began,
                  peak_sampled_rss=peak_rss, peak_sampled_temporary_bytes=peak_temporary,
                  max_temporary_bytes=output_bytes, missing_outputs=missing)
    return result, files


def isolated_python(code, inputs, outputs, *, seconds=30, max_seconds=60,
                    memory_bytes=2*1024**3, output_bytes=MAX_OUTPUT_BYTES, observer=None):
    """Run frozen Python with explicit grants; existing diagnostic defaults stay unchanged."""
    capability = execution_capability(max_seconds=max_seconds, memory_bytes=memory_bytes, output_bytes=output_bytes)
    result = {"status": "unavailable", "execution": capability}
    files = {"code.txt": code, **{"input-" + name: raw for name, raw in inputs.items()}}
    if not capability["available"]:
        return {**result, "reason": "No qualified confined execution backend on this platform."}, files
    if (type(seconds) is not int or not 1 <= seconds <= max_seconds or
            len(outputs) > 8 or len(set(outputs)) != len(outputs) or
            any(not isinstance(n, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", n) or ".." in n
                for n in [*inputs, *outputs])):
        raise ValueError("Invalid diagnostic limits or flat input/output names.")
    began = time.monotonic()
    observe(observer, "python_start", input_bytes=sum(map(len, files.values())), seconds=seconds)
    with tempfile.TemporaryDirectory(prefix="autotqft-research-") as temporary:
        root = Path(temporary).resolve()
        source, destination = root / "inputs", root / "outputs"
        source.mkdir()
        destination.mkdir()
        (source / "code.txt").write_bytes(code)
        for name, raw in inputs.items():
            if name == "code.txt":
                raise ValueError("Reserved diagnostic input name.")
            (source / name).write_bytes(raw)
        executables = [Path(sys.executable).resolve()]
        # Framework Python's venv entrypoint execs this binary before user code.
        framework = Path(sys.base_prefix).resolve() / "Resources/Python.app/Contents/MacOS/Python"
        if framework.is_file():
            executables.append(framework.resolve())
        runner = "import runpy; runpy.run_path(" + repr(str(source / "code.txt")) + ",run_name='__main__')"
        execution, emitted = run_confined([sys.executable, "-I", "-B", "-c", runner],
            source=source, root=root, executables=executables,
            read_roots=[Path(sys.base_prefix).resolve(), Path(sys.prefix).resolve()],
            env={"PATH": "/usr/bin:/bin", "RESEARCH_OUTPUT": str(destination),
                 **{key: str(capability['threads']) for key in THREAD_ENV}}, outputs=outputs,
            seconds=seconds, memory_bytes=memory_bytes, output_bytes=output_bytes,
            threads=capability['threads'], nofile=64, observer=observer, started=began)
        if "seconds" in execution:
            execution["seconds"] = round(execution["seconds"], 3)
            execution["requested_seconds"] = seconds
        observe(observer, "python_return", **execution)
        return {**result, **execution}, {**files, **emitted}
