"""Category execution, with a separate retained-proof entry.

Direct mathematics does not require Python-source packaging. A retained proof
executes its selected implementation from frozen source, rather than attaching
today's disk files to functions imported earlier into a long-lived process.
This adapter is not a research controller or a resume service.
"""

from contextlib import ExitStack
import base64
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import tempfile
import time

from autotqft.backends import julia_process as PROCESS
from autotqft.evidence import exact_json as JSON

_REPO = Path(__file__).resolve().parents[3]
_PYTHON_SOURCES = (
    "prototype/autotqft/__init__.py",
    "prototype/autotqft/backends/__init__.py",
    "prototype/autotqft/evidence/__init__.py",
    "prototype/autotqft/verification/__init__.py",
    "prototype/autotqft/verification/category.py",
    "prototype/autotqft/verification/scalar.py",
    "prototype/autotqft/verification/based_ring.py",
    "prototype/autotqft/backends/exact_algebraic.py",
    "prototype/autotqft/backends/scalar_alphabets.py",
    "prototype/autotqft/backends/category_execution.py",
    "prototype/autotqft/backends/julia_process.py",
    "prototype/autotqft/evidence/category_contract.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/evidence/category_record.py",
    "prototype/autotqft/evidence/files.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/schemas/spec_v3.schema.json",
)
_NATIVE_SOURCES = (
    "prototype/jl/category_verify.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/EquationBlocks.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/CoefficientFields.jl",
)
_NEAR_GROUP_SOURCES = (
    "prototype/jl/src/CyclicNearGroupCuntzCategory.jl",
    "prototype/jl/src/NearGroupSource.jl",
)


def _sources(root, names):
    return {name: (root / name).read_bytes() for name in names}


def batch_sources():
    """Actual scalar-batch sources for conservative unfinished-attempt reuse."""
    return _sources(_REPO, _PYTHON_SOURCES + _NATIVE_SOURCES)


def native_check(raw, *, braided, dependent, environment, source_root=None,
                 new_session=True, deadline=None, progress=None,
                 splitting_basis=None, coefficient_coordinates=None, near_group_source=None,
                 _capture=None):
    """Return kernel results or a transport nonresult, with selected source.

    The kernel owns mathematical stages. This adapter never infers a completed
    proof from progress or an abnormal process exit. Source capture precedes
    execution and survives launch, deadline, exit and decoding failures.
    """
    sources = {}
    try:
        runtime = PROCESS.JuliaProcessRuntime.from_environment(environment)
        selected = _NATIVE_SOURCES + (_NEAR_GROUP_SOURCES if near_group_source is not None else ())
        sources = _sources(_REPO if source_root is None else Path(source_root), selected)
        witnesses = {name: value for name, value in (
            ("splitting_basis", splitting_basis), ("coefficient_coordinates", coefficient_coordinates),
            ("near_group_source", near_group_source))
            if value is not None}
        with PROCESS.staged_julia_inputs({**sources, "input.json": raw,
                                         **{name + ".json": value for name, value in witnesses.items()}},
                                        prefix="autotqft-category-native-") as root:
            command = runtime.command(Path(root) / "prototype/jl/category_verify.jl",
                "R" if dependent else "NFR" if braided else "NF", Path(root) / "input.json",
                *[str(Path(root) / (name + ".json")) if name in witnesses else ""
                  for name in ("splitting_basis", "coefficient_coordinates", "near_group_source")])
            process = (_capture or PROCESS.capture_process)(command, repo=root, environment=environment,
                deadline=deadline, observe_stderr_line=progress, new_session=new_session)
        if process.returncode:
            raise RuntimeError("exact category process failed: " +
                               PROCESS.process_failure_detail(process.returncode, process.stderr))
        result = JSON.loads_source_json(process.stdout, "category kernel result")
        if (not isinstance(result, dict) or not isinstance(result.get("runtime"), dict)
                or result["runtime"].get("backend") != "julia"):
            raise RuntimeError("exact kernel omitted its actual runtime observation")
    except Exception as error:
        result = dict(runtime={}, fusion=None, braiding=None)
        result["braiding" if dependent else "fusion"] = dict(outcome="UNRESOLVED", detail=str(error))
    return result, sources


def verify_record(raw, *, braided, fusion_parent=None, environment=None,
                  deadline=None, progress=None, new_session=True,
                  splitting_basis=None, coefficient_coordinates=None,
                  near_group_source=None):
    """Execute once on retained source and return a complete scientific record.

    Source/transport failures raise operational exceptions, not input rejection.
    The deadline covers the entire child process, including input algebra. The
    parent is read once by that process; retaining the result never reruns math.
    Inside an owning command runner, use new_session=False so its stop reaches
    the proof process and native children. Standalone calls own their group.
    """
    witnesses = {name: value for name, value in (
        ("splitting_basis", splitting_basis), ("coefficient_coordinates", coefficient_coordinates),
        ("near_group_source", near_group_source))
        if value is not None}
    if any(not isinstance(value, bytes) for value in witnesses.values()):
        raise TypeError("mathematical witnesses require original bytes")
    with CategoryVerificationSession(environment=environment, new_session=new_session) as session:
        return session._verify((raw,), braided=braided, fusion_parent=fusion_parent,
            deadline=deadline, progress=progress, single=True, witnesses=witnesses)[0]


class _LineWorker:
    """Serial process transport only; no verdicts, recovery or proof cache."""

    def __init__(self, command, *, root, environment, new_session):
        self.new_session = new_session and os.name == "posix"
        self.command = command
        self.process = None
        self.failed = False
        self.ordinal = 0
        try:
            self.process = subprocess.Popen(command, cwd=root, env=environment,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                bufsize=0, start_new_session=self.new_session)
        except BaseException:
            if self.process is not None:
                self.close(abort=True)
            raise

    def _send(self, document):
        pending = memoryview(json.dumps(document, allow_nan=False).encode() + b"\n")
        while pending:
            pending = pending[self.process.stdin.write(pending):]
        self.process.stdin.flush()

    def request(self, document, *, deadline=None, progress=None, native=None):
        if self.failed or self.process.poll() is not None:
            raise RuntimeError("category worker is no longer available: " +
                               PROCESS.process_failure_detail(self.process.returncode))
        try:
            PROCESS.remaining_seconds(deadline)
            self.ordinal += 1
            self._send(dict(document, request_id=self.ordinal))
            output, diagnostic, pending = b"", bytearray(), b""
            response = None
            output_ended = False
            with selectors.DefaultSelector() as selected:
                for stream in (self.process.stdout, self.process.stderr):
                    selected.register(stream, selectors.EVENT_READ)
                while selected.get_map():
                    ready = selected.select(0 if response is not None else PROCESS.remaining_seconds(deadline))
                    if response is not None and not ready:
                        return response
                    for key, _ in sorted(ready, key=lambda row: row[0].fileobj is self.process.stdout):
                        stream = key.fileobj
                        raw = os.read(stream.fileno(), 65536)
                        if not raw:
                            selected.unregister(stream)
                            if stream is self.process.stdout:
                                output_ended = True
                            continue
                        if stream is self.process.stdout:
                            output += raw
                            if b"\n" in output:
                                if not output.endswith(b"\n") or output.count(b"\n") != 1:
                                    raise RuntimeError("category worker returned an invalid response boundary")
                                response = JSON.loads_source_json(output, "category worker response", allow_float=True)
                                if not isinstance(response, dict):
                                    raise RuntimeError("category worker response is not an object")
                                returned_id = response.pop("request_id", None)
                                if type(returned_id) is not int or returned_id != self.ordinal:
                                    raise RuntimeError("category worker responded to a different request")
                                if "native" in response:
                                    if native is None or set(response) != {"native"}:
                                        raise RuntimeError("unexpected category native request")
                                    result = native(response["native"])
                                    self._send(dict(request_id=self.ordinal, native_result=result))
                                    response, output = None, b""
                        else:
                            diagnostic.extend(raw)
                            lines = (pending + raw).split(b"\n")
                            pending = lines.pop()
                            for line in lines:
                                if progress is not None:
                                    try:
                                        progress(line + b"\n")
                                    except Exception:
                                        pass  # Observation cannot change mathematical output.
                    if output_ended:
                        break  # Do not wait for a descendant retaining stderr.
            if response is not None:
                return response
            raise RuntimeError("category worker ended without a complete response: " +
                               PROCESS.process_failure_detail(self.process.poll(), diagnostic))
        except BaseException:
            self.failed = True
            self.close(abort=True)
            raise

    def close(self, *, abort=False):
        child = self.process
        try:
            if child.poll() is None and not abort:
                child.stdin.close()
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    abort = True
            # Direct ownership permits immediate stop even inside C algebra.
            if (abort and self.new_session) or child.poll() is None:
                PROCESS.stop_process(child, new_session=self.new_session)
        finally:
            for stream in (child.stdin, child.stdout, child.stderr):
                stream.close()
        if not abort and child.returncode:
            raise RuntimeError("category worker did not close normally: " +
                               PROCESS.process_failure_detail(child.returncode))


class _NativeSession:
    """Frozen worker selects mathematics; its caller owns native processes.

    Requests use the existing serial worker pipe, not another job service.
    Only small command/results cross it; original inputs and frozen sources
    stay in the operation's staged files. No native child is owned here.
    """

    def __init__(self):
        self.stack = ExitStack()
        self.root = None
        self.sources = {}
        self.reset = True
        self.failed = False
        self.request_id = None
        self.single = False

    def _request(self, request):
        print(json.dumps(dict(request_id=self.request_id, native=request)), flush=True)
        response = JSON.loads_source_json(sys.stdin.buffer.readline(), "native execution response", allow_float=True)
        if (not isinstance(response, dict) or set(response) != {"request_id", "native_result"}
                or type(response["request_id"]) is not int or response["request_id"] != self.request_id):
            raise RuntimeError("native execution answered a different verification")
        result = response["native_result"]
        if "error" in result:
            raise RuntimeError(result["error"])
        return result

    def _capture(self, command, *, repo, **_options):
        result = self._request(dict(command=command, root=str(repo), capture=True))
        return subprocess.CompletedProcess(command, result["returncode"],
            base64.b64decode(result["stdout"], validate=True),
            base64.b64decode(result["stderr"], validate=True))

    def __call__(self, raw, *, braided, dependent, environment, source_root=None,
                 deadline=None, progress=None, splitting_basis=None,
                 coefficient_coordinates=None, near_group_source=None, **_options):
        try:
            if self.single:
                return native_check(raw, braided=braided, dependent=dependent, environment=environment,
                    source_root=source_root, deadline=deadline, progress=progress,
                    splitting_basis=splitting_basis, coefficient_coordinates=coefficient_coordinates,
                    near_group_source=near_group_source, _capture=self._capture)
            if any(value is not None for value in (splitting_basis, coefficient_coordinates, near_group_source)):
                raise ValueError("this batch consumes complete inputs without auxiliary witnesses")
            origin = _REPO if source_root is None else Path(source_root)
            if self.root is None:
                self.sources = _sources(origin, _NATIVE_SOURCES)
                self.root = Path(self.stack.enter_context(PROCESS.staged_julia_inputs(
                    self.sources, prefix="autotqft-category-kernel-")))
                runtime = PROCESS.JuliaProcessRuntime.from_environment(environment)
                self.command = runtime.command(self.root / "prototype/jl/category_verify.jl", "worker")
            with PROCESS.staged_julia_inputs({"input.json": raw}, prefix="autotqft-category-input-") as path:
                args = ["R" if dependent else "NFR" if braided else "NF", str(Path(path) / "input.json"), "", "", ""]
                result = self._request(dict(command=self.command, root=str(self.root), capture=False,
                                            document=dict(args=args, reset=self.reset)))
            self.reset = False
            if not isinstance(result, dict) or result.get("runtime", {}).get("backend") != "julia":
                raise RuntimeError("category worker omitted its actual runtime observation")
            return result, dict(self.sources)
        except BaseException:
            self.failed = True
            raise

    def close(self):
        self.stack.close()


class CategoryVerificationSession:
    """Original category records with directly owned Python and native processes.

    Each batch returns all records in input order or fails without publishing a
    prefix. No verdict is carried across batches; all F and R checks run. The
    native kernel may share the exact N check within a single batch only.
    Set new_session=False when an external runner owns termination of this
    entire foreground command, as with verify_record.
    """

    def __init__(self, *, environment=None, new_session=True):
        self.environment = dict(os.environ if environment is None else environment)
        self.new_session = new_session
        self.stack = ExitStack()
        self.worker = None
        self.native = None
        self.closed = False

    def verify_many(self, inputs, *, braided, fusion_parent=None, deadline=None, progress=None):
        return self._verify(inputs, braided=braided, fusion_parent=fusion_parent,
                            deadline=deadline, progress=progress, single=False, witnesses={})

    def _verify(self, inputs, *, braided, fusion_parent, deadline, progress, single, witnesses):
        from autotqft.evidence.category_record import CategoryRecord
        inputs = tuple(inputs)
        if any(not isinstance(raw, bytes) for raw in inputs) or type(braided) is not bool:
            raise TypeError("batch verification requires original input bytes and an explicit scope")
        if fusion_parent is not None and (not isinstance(fusion_parent, CategoryRecord)
                or not braided or fusion_parent.scope != "NF" or fusion_parent.outcome != "PROVED"):
            raise ValueError("dependent verification needs a complete positive NF record")
        if self.closed:
            raise RuntimeError("category verification session is closed")
        if not inputs:
            return ()
        try:
            if self.worker is None:
                self.root = Path(self.stack.enter_context(PROCESS.staged_julia_inputs(
                    _sources(_REPO, _PYTHON_SOURCES), prefix="autotqft-category-batch-")))
                env = dict(self.environment, PYTHONPATH=str(self.root / "prototype"),
                           PYTHONDONTWRITEBYTECODE="1", TMPDIR=str(self.root))
                self.native_environment = env
                self.worker = _LineWorker([sys.executable, "-B", "-m", "autotqft.backends.category_execution",
                    "worker", str(_REPO)], root=self.root, environment=env,
                    new_session=self.new_session)
            with tempfile.TemporaryDirectory(prefix="batch-", dir=self.root) as temporary:
                path = Path(temporary)
                for ordinal, raw in enumerate(inputs):
                    (path / f"input-{ordinal}.json").write_bytes(raw)
                if fusion_parent is not None:
                    (path / "parent.json").write_bytes(fusion_parent.raw)
                for name, raw in witnesses.items():
                    (path / (name + ".json")).write_bytes(raw)
                response = self.worker.request(dict(path=str(path), count=len(inputs),
                    braided=braided, deadline=deadline, single=single), deadline=deadline, progress=progress,
                    native=lambda request: self._native_request(request, deadline=deadline, progress=progress))
                if response != {"completed": len(inputs)}:
                    raise RuntimeError("category worker did not return the complete batch")
                records = tuple(CategoryRecord.load((path / f"record-{i}.json").read_bytes())
                                for i in range(len(inputs)))
                for raw, record in zip(inputs, records):
                    if (record.input_bytes != raw or record.scope != ("NFR" if braided else "NF")
                            or record.witnesses != witnesses or (record.fusion_parent.raw if record.fusion_parent else None)
                            != (fusion_parent.raw if fusion_parent else None)):
                        raise RuntimeError("category proof process returned a different mathematical request")
                return records
        except BaseException:
            self.close(abort=True)
            raise

    def _native_request(self, request, *, deadline, progress):
        """Transport only: the frozen worker selected the actual source/input."""
        try:
            if request["capture"]:
                process = PROCESS.capture_process(request["command"], repo=request["root"],
                    environment=self.native_environment, deadline=deadline, observe_stderr_line=progress,
                    new_session=self.new_session)
                return dict(returncode=process.returncode,
                    stdout=base64.b64encode(process.stdout).decode(),
                    stderr=base64.b64encode(process.stderr).decode())
            if self.native is None:
                self.native = _LineWorker(request["command"], root=request["root"],
                    environment=self.native_environment, new_session=self.new_session)
            elif request["command"] != self.native.command:
                raise RuntimeError("category batch changed its selected native command")
            return self.native.request(request["document"], deadline=deadline, progress=progress)
        except (TimeoutError, subprocess.TimeoutExpired):
            raise  # Stop calculation now, not after another computing worker unwinds.
        except Exception as error:
            return dict(error=str(error))

    def close(self, *, abort=False):
        if self.closed:
            return
        self.closed = True
        try:
            if self.native is not None:
                self.native.close(abort=abort)
        finally:
            try:
                if self.worker is not None:
                    self.worker.close(abort=abort)
            finally:
                self.stack.close()

    def __enter__(self):
        return self

    def __exit__(self, kind, *_args):
        self.close(abort=kind is not None)


def _serve():
    from autotqft.evidence.category_record import CategoryRecord, reopen
    from autotqft.verification.category import verify
    sources = _sources(Path.cwd(), _PYTHON_SOURCES)
    native = _NativeSession()
    def progress(line):
        sys.stderr.buffer.write(line)
        sys.stderr.buffer.flush()
    try:
        for line in sys.stdin.buffer:
            request = JSON.loads_source_json(line, "category batch request", allow_float=True)
            path = Path(request["path"])
            parent = reopen(path / "parent.json") if (path / "parent.json").exists() else None
            witnesses = {name: (path / (name + ".json")).read_bytes()
                for name in ("splitting_basis", "coefficient_coordinates", "near_group_source")
                if (path / (name + ".json")).exists()}
            native.reset = True
            native.request_id = request["request_id"]
            native.single = request.get("single", False)
            last, interval = 0, 60
            for ordinal in range(request["count"]):
                now = time.monotonic()
                if ordinal == 0 or now - last >= interval:
                    progress(json.dumps(dict(phase="CATEGORY_BATCH", completed=ordinal,
                        total=request["count"], state="STARTED" if ordinal == 0 else "PROGRESS")).encode() + b"\n")
                    if ordinal:
                        interval = min(interval * 2, 1800)
                    last = now
                raw = (path / f"input-{ordinal}.json").read_bytes()
                result = verify(raw, braided=request["braided"],
                    fusion_input=None if parent is None else parent.input_bytes,
                    native_source_root=sys.argv[2], native_check=native,
                    deadline=request["deadline"], progress=progress, **witnesses)
                if native.failed:
                    raise RuntimeError("category batch lost its native worker; no successful prefix")
                record = CategoryRecord.build(raw=raw, braided=request["braided"],
                    checks=result.checks, runtime=result.runtime,
                    sources={**sources, **result.native_sources}, fusion_parent=parent, witnesses=witnesses)
                (path / f"record-{ordinal}.json").write_bytes(record.raw)
                # The complete bytes now belong to the batch files. Neither
                # the next proof nor an idle worker needs this expanded record.
                del record, result, raw
            del parent
            progress(json.dumps(dict(phase="CATEGORY_BATCH", completed=request["count"],
                total=request["count"], state="RETURNED")).encode() + b"\n")
            print(json.dumps(dict(request_id=request["request_id"], completed=request["count"])), flush=True)
    finally:
        native.close()


if __name__ == "__main__":
    _serve()
