"""One-per-session Python worker for the DeepSeek Harness integration.

Speaks newline-delimited JSON-RPC 2.0 on stdio.  Dispatches program verbs to
``autotqft.search.programs`` and validation to the public evidence bridge.
Returns record ids, run-root paths, typed outcomes, and identity status only;
exact bytes stay in the run root.  Every result carries the untrusted
authority literal and no verb can write scientific state.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import traceback

from autotqft.search import programs as PROGRAMS


AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"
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
            check=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


class Worker:
    def __init__(self, run_root, program):
        self.run_root = Path(run_root).absolute() if run_root else None
        self.program = program
        self.registry = PROGRAMS.registry()
        self.ledger = {"candidates": [], "validations": [], "errors": []}
        if self.run_root is not None:
            self.run_root.mkdir(parents=True, exist_ok=True)

    def _served(self):
        if self.program == "free-exploration":
            return [p for p in self.registry.values()
                    if p.manifest["constructor_state"] == "exists"]
        try:
            return [self.registry[self.program]]
        except KeyError as exc:
            raise WorkerRefused(
                "invalid_request", "unknown program " + self.program) from exc

    def hello(self, _params):
        commit = _git("rev-parse", "HEAD")
        dirty = _git("status", "--porcelain") != ""
        return {
            "module": "autotqft.dshworker",
            "module_sha256": hashlib.sha256(_HERE.read_bytes()).hexdigest(),
            "python_version": platform.python_version(),
            "checkout_commit": commit,
            "dirty_tree": dirty,
            "programs": [p.advertise() for p in self._served()],
        }

    def list_programs(self, _params):
        return {"authority": AUTHORITY, "programs": [
            {"name": p.manifest["name"], "coordinate": p.manifest["coordinate"],
             "constructor_state": p.manifest["constructor_state"],
             "firewall_class": p.manifest["firewall_class"],
             "description": p.manifest["description"]}
            for p in self.registry.values()]}

    def ledger_view(self, _params):
        return {"authority": AUTHORITY, **self.ledger}

    def dispatch(self, method, params):
        if method == "hello":
            return self.hello(params)
        if method == "list_programs":
            return self.list_programs(params)
        if method == "ledger":
            return self.ledger_view(params)
        if "." not in method:
            raise WorkerRefused("invalid_request", "unknown method " + method)
        program_name, verb = method.split(".", 1)
        served = {p.manifest["name"]: p for p in self._served()}
        program = served.get(program_name)
        if program is None:
            raise WorkerRefused(
                "invalid_request", "program not served in this session: " +
                program_name)
        return program.call(verb, params, self)


def _error(cls, reason, code):
    return {"code": code, "message": reason, "data": {"class": cls, "reason": reason}}


def serve(stdin=sys.stdin, stdout=sys.stdout):
    worker = Worker(os.environ.get("AUTOTQFT_RUN_ROOT", ""),
                    os.environ.get("AUTOTQFT_PROGRAM", "finite-symmetry"))
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            frame = json.loads(line)
            request_id = frame.get("id")
            method = frame["method"]
            params = frame.get("params") or {}
        except (KeyError, TypeError, ValueError):
            continue
        if method == "shutdown":
            _emit(stdout, {"jsonrpc": "2.0", "id": request_id, "result": {"ok": True}})
            return 0
        try:
            result = worker.dispatch(method, params)
            reply = {"jsonrpc": "2.0", "id": request_id, "result": result}
        except WorkerRefused as exc:
            worker.ledger["errors"].append({"method": method, "class": exc.cls, "reason": exc.reason})
            reply = {"jsonrpc": "2.0", "id": request_id, "error": _error(exc.cls, exc.reason, -32010)}
        except Exception as exc:  # implementation failure: traceback stays local
            worker.ledger["errors"].append({
                "method": method, "class": "implementation_failure",
                "reason": type(exc).__name__, "traceback": traceback.format_exc()})
            reply = {"jsonrpc": "2.0", "id": request_id,
                     "error": _error("implementation_failure",
                                     "worker verb failed: " + type(exc).__name__, -32011)}
        _emit(stdout, reply)
    return 0


def _emit(stdout, reply):
    stdout.write(json.dumps(reply, sort_keys=True) + "\n")
    stdout.flush()


if __name__ == "__main__":
    sys.exit(serve())
