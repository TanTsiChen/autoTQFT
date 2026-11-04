"""One-per-session Python worker for the DeepSeek Harness integration.

The direct entry speaks newline-delimited JSON-RPC 2.0 on stdio; the hosted
entry uses retained single-operation transport. Both dispatch program verbs to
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
    """A typed scientific or operational nonresult with a one-line reason."""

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
                 operator_roots=None, operator_briefs=None, lattice_context=None, research_products=None,
                 check_context=None, investment=None):
        self.investment = investment
        if investment is not None:
            from autotqft.execution.investment import selection
            if program not in {'lattice-proposal', 'proposal-check'}:
                raise ValueError('Investment-controlled Workers serve only their selected research role.')
            selection(investment['binding'])
            if not Path(run_root).resolve().is_relative_to(Path(investment['root']).resolve()):
                raise ValueError('Use the original investment caller.')
        self.run_root = Path(run_root).absolute() if run_root else None
        self.program = program
        if program == "numerical-study" and not numerical_context:
            raise WorkerRefused("invalid_request", "Fresh Study research is retired. Use ordinary numerical research; numerical-study requires an original --numerical-context for recovery.")
        # Realization roles and the operator are never included in the category exploration union.
        if program in {"lattice-proposal", "numerical-study", "target-comparison", "proposal-check", "operator"}:
            entry = PROGRAMS.Program(_REPO / "integrations/dsh/programs" / program)
            self.registry = {program: entry}
        else:
            self.registry = PROGRAMS.registry()
        self.ledger = {"program": program, "candidates": [], "validations": [], "errors": []}
        # Numerical startup must check its actual input/evidence owners before
        # creating an invocation directory; continuation may share another root.
        if self.run_root is not None and program not in {"numerical-study", "lattice-proposal", "proposal-check"}:
            self.run_root.mkdir(parents=True, exist_ok=True)
        if program == "lattice-proposal":
            from autotqft.realization.lattice_program import Session
            self.lattice_session = Session(self.run_root, lattice_task, context=lattice_context, products=research_products)
            self.ledger["lattice_proposal"] = self.lattice_session.ledger
            self.ledger["errors"] = self.lattice_session.previous_errors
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
            self.check_session = Session(self.run_root, check_task, context=check_context, products=research_products)
            self.ledger["proposal_check"] = self.check_session.ledger
            self.ledger['errors'] = self.check_session.previous_errors
        if program == "target-comparison":
            from autotqft.realization.comparison_program import Session
            self.comparison_session = Session(self.run_root, comparison_task, products=research_products)
            self.ledger["target_comparison"] = self.comparison_session.ledger
        if program == "operator":
            from autotqft.realization.operator_program import Session
            roots = [entry for entry in (operator_roots or "").split(":") if entry]
            self.operator_session = Session(self.run_root, roots, briefs=operator_briefs or None)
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

    def proposal_slots(self):
        """Count retained work, independently of a containing call's outcome.

        A method attempt which emits a candidate is already represented in
        candidates. Its report or typed nonresult counts through experiments.
        An unfinished input has no whole-attempt disposition to charge.
        """
        return (sum(isinstance(row.get("candidate_record_id"), str)
                    for row in self.ledger["candidates"])
                + sum(not isinstance(row.get("candidate_record_id"), str)
                      for row in self.ledger.get("method_development", {}).get("experiments", [])))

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

    def dispatch(self, method, params):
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
        if self.investment is not None and verb not in {
                'describe', 'read', 'write', 'decide', 'report', 'category_data', 'catalogue', 'recall'}:
            from autotqft.execution.investment import admit, InvestmentRequired, InvestmentUnavailable
            try:
                with admit(self.investment['binding'], self.investment['root']):
                    pass  # Admission precedes this operation, not its completion.
            except InvestmentRequired as error:
                raise WorkerRefused('investment_required', str(error)) from None
            except InvestmentUnavailable as error:
                raise WorkerRefused('implementation_failure', str(error)) from None
        return program.call(verb, params, self)


def error_reply(cls, reason, code):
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


def configured_worker():
    return Worker(os.environ.get("AUTOTQFT_RUN_ROOT", ""),
                    os.environ.get("AUTOTQFT_PROGRAM", "finite-symmetry"),
                    os.environ.get("AUTOTQFT_LATTICE_TASK"),
                    os.environ.get("AUTOTQFT_NUMERICAL_TASK"),
                    os.environ.get("AUTOTQFT_COMPARISON_TASK"),
                    os.environ.get("AUTOTQFT_NUMERICAL_EXECUTION"),
                    os.environ.get("AUTOTQFT_CHECK_TASK"),
                    os.environ.get("AUTOTQFT_NUMERICAL_CONTEXT"),
                    os.environ.get("AUTOTQFT_OPERATOR_ROOTS"),
                    os.environ.get("AUTOTQFT_OPERATOR_BRIEFS"),
                    os.environ.get("AUTOTQFT_LATTICE_CONTEXT"),
                    os.environ.get("AUTOTQFT_RESEARCH_PRODUCTS") or None,
                    os.environ.get("AUTOTQFT_CHECK_CONTEXT"),
                    json.loads(os.environ['AUTOTQFT_INVESTMENT']) if os.environ.get('AUTOTQFT_INVESTMENT') else None)


def execute(worker, request_id, method, params):
    """Dispatch once; both transports retain the same typed result boundary."""
    try:
        result = worker.dispatch(method, params)
        return {"jsonrpc": "2.0", "id": request_id, "result": result}
    except Exception as exc:
        if _is_refusal(exc):
            worker.ledger["errors"].append({"method": method, "class": exc.cls, "reason": exc.reason})
            error = error_reply(exc.cls, exc.reason, -32010)
        else:
            worker.ledger["errors"].append({"method": method, "class": "implementation_failure",
                "reason": type(exc).__name__, "traceback": traceback.format_exc()})
            error = error_reply("implementation_failure", "worker verb failed: " + type(exc).__name__, -32011)
        return {"jsonrpc": "2.0", "id": request_id, "error": error}


def serve(stdin=sys.stdin, stdout=sys.stdout):
    worker = configured_worker()
    integer_error = False

    def parse_integer(token):
        nonlocal integer_error
        try:
            return int(token)
        except ValueError:
            # Finish reading the envelope so a runtime conversion limit can
            # receive its original request id. Never dispatch the placeholder.
            integer_error = True
            return None

    for line in _frames(stdin):
        line = line.strip()
        if not line:
            continue
        integer_error = False
        try:
            frame = json.loads(line, parse_int=parse_integer)
            request_id = frame.get("id")
            method = frame["method"]
            params = frame.get("params") or {}
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
        if method == "shutdown" and not integer_error:
            worker.checkpoint()
            worker.close()
            _emit(stdout, {"jsonrpc": "2.0", "id": request_id, "result": {"ok": True}})
            return 0
        if integer_error:
            reply = {"jsonrpc": "2.0", "id": request_id, "error": error_reply("unsupported",
                "JSON integer exceeds the configured Python conversion limit "
                "(%s digits); no method was dispatched." % sys.get_int_max_str_digits(), -32010)}
            worker.ledger["errors"].append({"method": method, **reply["error"]["data"]})
        else:
            reply = execute(worker, request_id, method, params)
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
    if '--persistent' in sys.argv:
        from autotqft.worker_transport import serve as persistent_serve
        run_root = Path(os.environ['AUTOTQFT_RUN_ROOT'])
        run_root.mkdir(parents=True, exist_ok=True)
        with (run_root / 'worker.log').open('a', buffering=1) as log:
            os.dup2(log.fileno(), sys.stdout.fileno())
            os.dup2(log.fileno(), sys.stderr.fileno())
            return persistent_serve(configured_worker, run_root)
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
