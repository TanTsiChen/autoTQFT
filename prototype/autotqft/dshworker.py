"""One-per-session Python worker for the DeepSeek Harness integration.

Speaks newline-delimited JSON-RPC 2.0 on stdio, with successful result documents
encoded as JSON text so host number parsing cannot change exact integers.
Dispatches program verbs to
``autotqft.search.programs`` and validation to the public evidence bridge.
Separate proposal, numerical, comparison and check-production sessions bind
their realization-owned tools; none is served in the category exploration union.
Category verbs return record ids, run-root paths, typed outcomes and identity
status. The realization roles return only their scoped resources and results.
Tool results are untrusted; validation reports the qualified owners' bound
evidence. Neither the agent nor this worker self-approves validity or admission.

Process hygiene: an exact backend child that shares this process's standard
descriptors can flip them to non-blocking mode; the request reader therefore
reasserts blocking mode on every read.  When run as a module the JSON-RPC
channel is a private duplicate of the original stdout and the ordinary
stdout is redirected onto stderr, so stray prints never corrupt a frame.
"""

from __future__ import annotations

import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import traceback

from autotqft.search import programs as PROGRAMS


AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"
FREE_EXPLORATION = "free-exploration"
_HERE = Path(__file__).resolve()
_REPO = _HERE.parents[2]


class WorkerRefused(Exception):
    """A typed nonresult: ``cls`` is an ADR 0051 class, ``reason`` one line."""

    def __init__(self, cls, reason):
        super().__init__(reason)
        self.cls = cls
        self.reason = reason


def _git(*args):
    try:
        return subprocess.run(
            ["git", *args], cwd=_REPO, capture_output=True, text=True,
            check=True, timeout=30, stdin=subprocess.DEVNULL).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


class Worker:
    def __init__(self, run_root, program, lattice_task=None, numerical_task=None, comparison_task=None,
                 numerical_execution=None, check_task=None, numerical_context=None,
                 operator_roots=None, operator_briefs=None, operator_policies=None):
        self.run_root = Path(run_root).absolute() if run_root else None
        self.program = program
        # Realization roles and the operator are never included in the category exploration union.
        if program in {"lattice-proposal", "numerical-study", "target-comparison", "proposal-check", "operator"}:
            entry = PROGRAMS.Program(_REPO / "integrations/dsh/programs" / program)
            self.registry = {program: entry}
        else:
            self.registry = PROGRAMS.registry()
        self.ledger = {"program": program, "candidates": [], "validations": [], "errors": []}
        # Numerical startup must check its actual input/evidence owners before
        # creating an invocation directory; continuation may share another root.
        if self.run_root is not None and program != "numerical-study":
            self.run_root.mkdir(parents=True, exist_ok=True)
        if program == "lattice-proposal":
            from autotqft.realization.lattice_program import Session
            self.lattice_session = Session(self.run_root, lattice_task)
            self.ledger["lattice_proposal"] = self.lattice_session.ledger
        if program == "numerical-study":
            from autotqft.realization.numerical_program import Session
            self.numerical_session = Session(self.run_root, numerical_task, execution=numerical_execution,
                                             context=numerical_context)
            self.ledger["numerical_study"] = self.numerical_session.ledger
            # Commit writer handover before accepting any new research request.
            # Subsequent checkpoints atomically replace this one ledger file.
            try:
                self.checkpoint()
            except BaseException:
                self.close()
                raise
        if program == "proposal-check":
            from autotqft.realization.proposal_check_program import Session
            self.check_session = Session(self.run_root, check_task)
            self.ledger["proposal_check"] = self.check_session.ledger
        if program == "target-comparison":
            from autotqft.realization.comparison_program import Session
            self.comparison_session = Session(self.run_root, comparison_task)
            self.ledger["target_comparison"] = self.comparison_session.ledger
        if program == "operator":
            from autotqft.realization.operator_program import Session
            roots = [entry for entry in (operator_roots or "").split(":") if entry]
            self.operator_session = Session(self.run_root, roots, briefs=operator_briefs or None,
                                            policies=operator_policies or None)
            self.ledger["operator"] = self.operator_session.ledger

    def _served(self):
        if self.program == FREE_EXPLORATION:
            served = [p for p in self.registry.values()
                      if p.manifest["constructor_state"] == "exists"]
            if FREE_EXPLORATION in self.registry:
                served.append(self.registry[FREE_EXPLORATION])
            return served
        try:
            return [self.registry[self.program]]
        except KeyError as exc:
            raise WorkerRefused(
                "invalid_request", "unknown program " + self.program) from exc

    def hello(self, _params):
        commit = _git("rev-parse", "HEAD")
        status = _git("status", "--porcelain")
        branch = _git("rev-parse", "--abbrev-ref", "HEAD")
        return {
            "module": "autotqft.dshworker",
            "python_version": platform.python_version(),
            "checkout_commit": commit,
            "dirty_tree": None if status is None else status != "",
            # A detached checkout is observable; its immutability is not.
            "checkout_kind": (None if branch is None else "detached-worktree" if branch == "HEAD" else
                              "main-worktree" if branch == "main" else "branch-worktree"),
            "selected_program": self.program,
            "programs": [p.advertise() for p in self._served()],
        }

    def list_programs(self, _params):
        served = {p.manifest["name"] for p in self._served_or_empty()}
        return {"authority": AUTHORITY, "selected_program": self.program, "programs": [
            {"name": p.manifest["name"], "coordinate": p.manifest["coordinate"],
             "constructor_state": p.manifest["constructor_state"],
             "firewall_class": p.manifest["firewall_class"],
             "verbs": [v["name"] for v in p.manifest["verbs"]],
             "served_in_this_session": p.manifest["name"] in served,
             "description": p.manifest["description"]}
            for p in self.registry.values()]}

    def _served_or_empty(self):
        try:
            return self._served()
        except WorkerRefused:
            return []

    def ledger_view(self, _params):
        """The ledger without local tracebacks or repeated exact witness payloads."""
        view = dict(self.ledger)
        view["errors"] = [{k: v for k, v in e.items() if k != "traceback"}
                          for e in self.ledger["errors"]]
        if "matrix_comparisons" in view:
            from autotqft.search.programs.validate import matrix_comparison_view
            view["matrix_comparisons"] = [matrix_comparison_view(row) for row in view["matrix_comparisons"]]
        return {"authority": AUTHORITY, **view}

    def checkpoint(self):
        """Write the on-disk ledger after every request; the manifest falls back to it."""
        if self.run_root is None:
            return
        if self.program == 'numerical-study':
            from autotqft.realization import numerical_storage as storage
            session = self.numerical_session
            if session._writer.closed:
                raise ValueError('The numerical writer has been released.')
            storage.checkpoint(session.root, self.run_root,
                (json.dumps({"authority": AUTHORITY, **self.ledger}, sort_keys=True, indent=1)+'\n').encode('utf-8'))
            return
        directory = self.run_root / "worker"
        directory.mkdir(parents=True, exist_ok=True)
        staged = directory / "ledger.json.tmp"
        staged.write_text(json.dumps({"authority": AUTHORITY, **self.ledger}, sort_keys=True, indent=1) + "\n",
                          encoding="utf-8")
        os.replace(staged, directory / "ledger.json")

    def close(self):
        if self.program == 'numerical-study':
            self.numerical_session.close()

    def validate_run_manifest(self, params):
        """Check a run manifest against the committed `autotqft-dsh-run@v1` contract before it is written.

        Returns the violations; it never writes, and conformance is not a
        scientific statement.  The run surface records a non-empty list as the
        typed terminal ``accounting_mismatch``.
        """
        manifest = params.get("manifest")
        if not isinstance(manifest, dict):
            raise WorkerRefused("invalid_request", "manifest must be an object")
        errors = PROGRAMS.contract_errors(manifest, PROGRAMS.RUN_SCHEMA)
        return {"authority": AUTHORITY, "conforms": not errors, "errors": errors[:20],
                "schema": "autotqft-dsh-run@v1"}

    def dispatch(self, method, params, *, json_text_arguments=False):
        if method == "hello":
            return self.hello(params)
        if method == "list_programs":
            return self.list_programs(params)
        if method == "ledger":
            return self.ledger_view(params)
        if method == "validate_run_manifest":
            return self.validate_run_manifest(params)
        if "." not in method:
            raise WorkerRefused("invalid_request", "unknown method " + method)
        program_name, verb = method.split(".", 1)
        served = {p.manifest["name"]: p for p in self._served()}
        program = served.get(program_name)
        if program is None:
            raise WorkerRefused(
                "invalid_request", "program not served in this session: " +
                program_name)
        if json_text_arguments:
            params = _decode_arguments(params, program.parameter_schema(verb))
        return program.call(verb, params, self)


def _decode_arguments(value, schema):
    """Decode only declared exact payloads at the JS boundary, before dispatch.

    Native Python callers keep typed values. DSH projects x-exact-json fields
    to strings; neither the host nor its session snapshots interpret their
    numbers. Scientific validation remains with the ordinary verb owner.
    """
    if schema.get("x-exact-json"):
        from autotqft.evidence.exact_json import loads_source_json
        if not isinstance(value, str):
            raise WorkerRefused("invalid_request", "Exact mathematical arguments require JSON text, not JavaScript numbers.")
        try:
            return loads_source_json(value.encode("utf-8"), "exact argument")
        except (ValueError, RecursionError) as exc:
            raise WorkerRefused("invalid_request", str(exc)) from exc
    if isinstance(value, dict):
        # Object alternatives may describe different keys (e.g. a supplied
        # gauge or a report reference). Their ordinary owner checks the choice.
        properties = dict(schema.get("properties", {}))
        for alternative in schema.get("oneOf", []):
            properties.update(alternative.get("properties", {}))
        return {key: _decode_arguments(item, properties.get(key, {})) for key, item in value.items()}
    if isinstance(value, list):
        return [_decode_arguments(item, schema.get("items", {})) for item in value]
    return value


def _error(cls, reason, code):
    return {"code": code, "message": reason, "data": {"class": cls, "reason": reason}}


def _reassert_blocking(*streams):
    """Undo a child's O_NONBLOCK flip on a descriptor this process shares."""
    for stream in streams:
        try:
            os.set_blocking(stream.fileno(), True)
        except (AttributeError, OSError, ValueError, io.UnsupportedOperation):
            continue


def _frames(stdin):
    """Yield one request line at a time from a descriptor or any text stream."""
    try:
        fd = stdin.fileno()
    except (AttributeError, OSError, ValueError, io.UnsupportedOperation):
        fd = None
    if fd is None:
        for line in stdin:
            yield line
        return
    buffer = b""
    while True:
        _reassert_blocking(stdin)
        try:
            chunk = os.read(fd, 65536)
        except (BlockingIOError, InterruptedError):
            continue
        if not chunk:
            if buffer:
                yield buffer.decode("utf-8", "replace")
            return
        buffer += chunk
        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            yield line.decode("utf-8", "replace")


def serve(stdin=sys.stdin, stdout=sys.stdout):
    worker = Worker(os.environ.get("AUTOTQFT_RUN_ROOT", ""),
                    os.environ.get("AUTOTQFT_PROGRAM", "finite-symmetry"),
                    os.environ.get("AUTOTQFT_LATTICE_TASK"),
                    os.environ.get("AUTOTQFT_NUMERICAL_TASK"),
                    os.environ.get("AUTOTQFT_COMPARISON_TASK"),
                    os.environ.get("AUTOTQFT_NUMERICAL_EXECUTION"),
                    os.environ.get("AUTOTQFT_CHECK_TASK"),
                    os.environ.get("AUTOTQFT_NUMERICAL_CONTEXT"),
                    os.environ.get("AUTOTQFT_OPERATOR_ROOTS"),
                    os.environ.get("AUTOTQFT_OPERATOR_BRIEFS"),
                    os.environ.get("AUTOTQFT_OPERATOR_POLICIES"))
    for line in _frames(stdin):
        line = line.strip()
        if not line:
            continue
        try:
            frame = json.loads(line)
            request_id = frame.get("id")
            method = frame["method"]
            params = frame.get("params") or {}
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        if method == "shutdown":
            worker.checkpoint()
            worker.close()
            _emit(stdout, {"jsonrpc": "2.0", "id": request_id, "result": '{"ok": true}'})
            return 0
        try:
            result = worker.dispatch(method, params, json_text_arguments=True)
            reply = {"jsonrpc": "2.0", "id": request_id,
                     "result": json.dumps(result, sort_keys=True, allow_nan=False)}
        except Exception as exc:
            if _is_refusal(exc):
                # A typed nonresult; the class survives a __main__ import of this module.
                worker.ledger["errors"].append({"method": method, "class": exc.cls, "reason": exc.reason})
                reply = {"jsonrpc": "2.0", "id": request_id, "error": _error(exc.cls, exc.reason, -32010)}
            else:  # implementation failure: traceback stays local
                worker.ledger["errors"].append({
                    "method": method, "class": "implementation_failure",
                    "reason": type(exc).__name__, "traceback": traceback.format_exc()})
                reply = {"jsonrpc": "2.0", "id": request_id,
                         "error": _error("implementation_failure",
                                         "worker verb failed: " + type(exc).__name__, -32011)}
        _reassert_blocking(stdin, stdout, sys.stderr)
        worker.checkpoint()
        _emit(stdout, reply)
    worker.checkpoint()
    worker.close()
    return 0


def _emit(stdout, reply):
    stdout.write(json.dumps(reply, sort_keys=True) + "\n")
    stdout.flush()


def main():
    """Serve on a private duplicate of stdout; ordinary stdout joins stderr."""
    protocol = os.fdopen(os.dup(sys.stdout.fileno()), "w", encoding="utf-8", buffering=1)
    sys.stdout.flush()
    os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
    return serve(sys.stdin, protocol)


def _is_refusal(exc):
    """A WorkerRefused from any import path of this module (``__main__`` or package)."""
    return type(exc).__name__ == "WorkerRefused" and isinstance(getattr(exc, "cls", None), str) \
        and isinstance(getattr(exc, "reason", None), str)


if __name__ == "__main__":
    # Run through the package module so verbs and the server share one class namespace.
    from autotqft import dshworker as CANONICAL
    sys.exit(CANONICAL.main())
