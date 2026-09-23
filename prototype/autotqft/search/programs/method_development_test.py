"""Focused controls for the method-development program.

A scripted proposer drives the worker verbs the way a model would.  The
controls cover the natural loop (propose, confined execution, shared
validation, feedback, worker-evaluated qualification, reuse from an
authorized method root on fresh inputs in a second session), a labelled
controlled failure injection (a wrong associator is a DISPROVED
counterexample whose first failing hexagon reaches the proposer, the
revision succeeds and qualifies), revocation of a qualification by a later
pentagon counterexample of the same version, and the typed nonresults:
invalid mathematical output, implementation failure, unsupported input and
output, resource stops, unavailable execution, ingestion failures, exhausted
revisions and experiment budgets, and attempts to alter trusted validation
or evidence.  Verifier and identity run for real inside the Python exact
domain; nothing here grants validity.

Where the confined backend (macOS Seatbelt) is unavailable, the loop
controls run the frozen program bytes through an unconfined test double with
the same driver contract so that the qualification, revision, accounting and
reuse logic is covered on every platform; the confinement controls
themselves run only on the real backend.
"""

from __future__ import annotations

import io
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from autotqft import dshworker as WORKER
from autotqft.completion import representations as REPRESENTATIONS
from autotqft.evidence import exact_json as CI
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.identity import presentation_pair as PAIR
from autotqft.backends import confined as CONFINED
from autotqft.realization import category_input, category_handoff, lattice_task, operator_program
from autotqft.search import candidate as CANDIDATE
from autotqft.search.programs import validate as VALIDATE
from autotqft.search.programs.method_development import verbs as VERBS
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import receipt as RECEIPT

PROGRAM = "method-development"
CONFINED_AVAILABLE = CONFINED.execution_capability()["available"]

STATEMENT = {
    "subject": "pointed braided fusion categories on the cyclic group Z_n from a quadratic form",
    "assumptions": ["N is the group law of Z_n", "F is the 3-cocycle attached to the quadratic form",
                    "R is the bicharacter attached to the quadratic form"],
    "theorem_dependencies": ["classification of braided pointed fusion categories by pre-metric groups"],
    "input_domain": {"description": "n from 2 to 3 and an integer k",
                     "parameter_schema": {"type": "object", "required": ["n"], "additionalProperties": False,
                                          "properties": {"n": {"type": "integer", "minimum": 2, "maximum": 3},
                                                         "k": {"type": "integer"}}}},
    "output_profile": "scalar-N/F/R", "intended_benefit": "cyclic pointed categories outside the existing constructors",
    "max_rank": 4,
}

# Trivial associator with the bicharacter braiding; valid for n = 2 and 3. The
# leading future import checks that generated source is compiled as its own module.
SOURCE_OK = '''from __future__ import annotations
from autotqft_method_kit import rational, root_of_unity, fkey, rkey, presentation

def construct(parameters):
    n = parameters["n"]; k = parameters.get("k", 1)
    labels = [str(i) for i in range(n)]
    N = [[str(a), str(b), str((a + b) % n), 1] for a in range(n) for b in range(n)]
    F, R = {}, {}
    for a in range(1, n):
        for b in range(1, n):
            for c in range(1, n):
                F[fkey(str(a), str(b), str(c), str((a + b + c) % n), str((a + b) % n), str((b + c) % n))] = rational(1)
    for a in range(1, n):
        for b in range(1, n):
            R[rkey(str(a), str(b), str((a + b) % n))] = root_of_unity(2 * n, 2 * k * a * b)
    return presentation(labels, "0", N, F, R, ring="Z%d" % n, cat="cyclic-pointed")
'''

# Controlled failure injection: the associator sign is wrong for n = 2 with a
# trivial braiding, so the hexagon fails; the pentagon still holds.
SOURCE_WRONG_ASSOCIATOR = SOURCE_OK.replace(
    "= rational(1)", "= rational(-1 if n == 2 else 1)").replace(
    "root_of_unity(2 * n, 2 * k * a * b)", "rational(1) if n == 2 else root_of_unity(2 * n, 2 * k * a * b)")

# Valid on n = 2, but a constant associator -1 on Z_3 violates the pentagon:
# a later in-domain counterexample of an already qualified version.
SOURCE_MIXED = SOURCE_OK.replace("= rational(1)", "= rational(-1 if n == 3 else 1)")

# Legal source that needs the generated module registered in sys.modules.
SOURCE_DATACLASS = SOURCE_OK.replace(
    "def construct(parameters):",
    "from dataclasses import dataclass\n\n@dataclass\nclass Request:\n    n: int\n    k: int = 1\n\ndef construct(parameters):\n    parameters = {\"n\": Request(**parameters).n, \"k\": Request(**parameters).k}")

# A rank-2 output whose single exact literal is a huge polynomial: bounded out before any algebra.
SOURCE_BIG_LITERAL = SOURCE_OK.replace(
    "R[rkey(str(a), str(b), str((a + b) % n))] = root_of_unity(2 * n, 2 * k * a * b)",
    "R[rkey(str(a), str(b), str((a + b) % n))] = {\"coeffs\": [1] + [0] * 199 + [1], \"root_order\": \"real_imag_lex_exact@v1\", \"root_index\": 1}")

# The cat name carries whatever the input says (a local path in the control).
SOURCE_NAMED_CAT = SOURCE_OK.replace('cat="cyclic-pointed"', 'cat=parameters["cat"]')

SOURCE_INCOMPLETE = '''
def construct(parameters):
    n = parameters["n"]
    labels = [str(i) for i in range(n)]
    N = [[str(a), str(b), str((a + b) % n), 1] for a in range(n) for b in range(n)]
    return {"schema": "spec@v3", "indexing": "scalar@v1", "ring": "Zn", "cat": "incomplete", "labels": labels,
            "unit": "0", "N": N, "F": {}, "R": {}, "unrecognised": [], "multiplicity_free": True}
'''

SOURCE_NULL = '''
def construct(parameters):
    return None
'''

SOURCE_RAISES = '''
def construct(parameters):
    raise KeyError("this implementation is broken")
'''

SOURCE_LOOPS = '''
def construct(parameters):
    while True:
        pass
'''

SOURCE_ESCAPES = '''
import os
def construct(parameters):
    for target in parameters["targets"]:
        try:
            with open(target, "w") as handle:
                handle.write("tampered")
            print("WROTE", target)
        except Exception as exc:
            print("DENIED", target, type(exc).__name__)
    return {"schema": "spec@v3"}
'''

SOURCE_PROBES = '''
import json, socket, subprocess
def construct(parameters):
    outcomes = {}
    try:
        socket.create_connection(("127.0.0.1", 9), timeout=1).close()
        outcomes["network"] = "ALLOWED"
    except Exception as exc:
        outcomes["network"] = "DENIED " + type(exc).__name__
    try:
        subprocess.run(["/bin/echo", "child"], capture_output=True, timeout=5)
        outcomes["process"] = "ALLOWED"
    except Exception as exc:
        outcomes["process"] = "DENIED " + type(exc).__name__
    for label, target in parameters["reads"].items():
        try:
            with open(target, "rb") as handle:
                handle.read(1)
            outcomes[label] = "ALLOWED"
        except Exception as exc:
            outcomes[label] = "DENIED " + type(exc).__name__
    print(json.dumps(outcomes))
    return {"schema": "spec@v3"}
'''


def _unconfined_python_for_tests(code, inputs, outputs, *, seconds=30, **_grants):
    """Test double of the confined backend: the same driver contract, no confinement.

    Used only where macOS Seatbelt is unavailable so the loop logic is covered;
    it is never a substitute for the backend outside this test module.
    """
    with tempfile.TemporaryDirectory(prefix="autotqft-method-test-") as temporary:
        root = Path(temporary)
        source, destination = root / "inputs", root / "outputs"
        source.mkdir()
        destination.mkdir()
        (source / "code.txt").write_bytes(code)
        for name, raw in inputs.items():
            (source / name).write_bytes(raw)
        started = time.monotonic()
        runner = "import runpy; runpy.run_path(%r, run_name='__main__')" % str(source / "code.txt")
        env = {"PATH": "/usr/bin:/bin", "RESEARCH_OUTPUT": str(destination), "TMPDIR": str(destination)}
        files = {}
        try:
            completed = subprocess.run([sys.executable, "-I", "-B", "-c", runner], cwd=source, env=env,
                                       capture_output=True, timeout=seconds)
            status = "completed" if completed.returncode == 0 else "execution_failed"
            exit_code, files["stdout.txt"], files["stderr.txt"] = completed.returncode, completed.stdout, completed.stderr
        except subprocess.TimeoutExpired as exc:
            status, exit_code = "resource_limit", None
            files["stdout.txt"], files["stderr.txt"] = exc.stdout or b"", exc.stderr or b""
        for name in outputs:
            path = destination / name
            if path.is_file():
                files["output-" + name] = path.read_bytes()
            elif status == "completed":
                status = "incomplete_output"
        return {"status": status, "exit_code": exit_code, "seconds": round(time.monotonic() - started, 3),
                "peak_sampled_rss": None}, files


def _serve(run_root, program, frames, env=None):
    stdin = io.StringIO("".join(json.dumps(f) + "\n" for f in frames))
    stdout = io.StringIO()
    previous = {k: os.environ.get(k) for k in ("AUTOTQFT_RUN_ROOT", "AUTOTQFT_PROGRAM", *(env or {}))}
    os.environ["AUTOTQFT_RUN_ROOT"] = run_root
    os.environ["AUTOTQFT_PROGRAM"] = program
    os.environ.update(env or {})
    try:
        WORKER.serve(stdin, stdout)
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    return {frame["id"]: frame for frame in (json.loads(line) for line in stdout.getvalue().splitlines())}


def _call(worker, verb, params):
    return worker.dispatch(PROGRAM + "." + verb, params)


def _refused(testcase, worker, verb, params, cls):
    with testcase.assertRaises(WORKER.WorkerRefused) as caught:
        _call(worker, verb, params)
    testcase.assertEqual(caught.exception.cls, cls, caught.exception.reason)
    return caught.exception.reason


def _propose(worker, source, name="cyclic-pointed", statement=STATEMENT):
    return _call(worker, "propose_method", {"name": name, "statement": statement, "python_source": source,
                                            "rationale": "a bounded cyclic pointed construction"})


def _run_and_validate(worker, name, inputs, version=None):
    params = {"name": name, "slots": len(inputs), "parameters": inputs}
    if version is not None:
        params["version"] = version
    run = _call(worker, "run_method", params)
    validations = [_call(worker, "validate", {"candidate_record_id": c["candidate_record_id"]}) for c in run["candidates"]]
    return run, validations


def _statement_with_schema(schema):
    statement = json.loads(json.dumps(STATEMENT))
    statement["input_domain"]["parameter_schema"] = schema
    return statement


class MethodDevelopmentAdvertisementTest(unittest.TestCase):
    def test_incomplete_feedback_does_not_call_explicit_units_unexpected(self):
        from autotqft.search.programs.method_development import verbs
        from autotqft.search.deligne_test import _z2
        spec = _z2()
        spec["F"] = {"1|x|x|1|x|1": {"rat": [1, 1]}}
        spec["R"]["1|x|x"] = {"rat": [1, 1]}
        self.assertEqual(verbs._scalar_diagnostics(spec), {"F": {
            "missing_count": 1, "missing_examples": ["x|x|x|x|1|1"],
            "unexpected_count": 0, "unexpected_examples": []}})

    def test_execution_grant_is_launch_owned_frozen_and_not_shared_default(self):
        grant = {'backends': ['python', 'julia'], 'seconds': 90,
                 'memory_bytes': 3*1024**3, 'output_bytes': 6*1024**2}
        with tempfile.TemporaryDirectory() as root:
            with patch.dict(os.environ, {'AUTOTQFT_METHOD_EXECUTION': json.dumps(grant)}):
                worker = WORKER.Worker(root, PROGRAM)
                response = _call(worker, 'describe', {})
                self.assertEqual(response['execution_grant'], grant)
                self.assertEqual(response['limits']['max_seconds_per_execution'], 90)
            # Later environment edits are not a tool-level grant increase.
            with patch.dict(os.environ, {'AUTOTQFT_METHOD_EXECUTION': 'invalid later edit'}):
                self.assertEqual(_call(worker, 'describe', {})['execution_grant'], grant)
            self.assertEqual(CONFINED.execution_capability()['max_seconds'], 60)
            self.assertEqual(CONFINED.execution_capability()['polled_resident_bytes'], 2*1024**3)
            _propose(worker, SOURCE_OK)
            _refused(self, worker, 'run_method', {'name':'cyclic-pointed', 'slots':1,
                'parameters':[{'n':2}], 'seconds':91}, 'invalid_request')
            _refused(self, worker, 'run_method', {'name':'cyclic-pointed', 'slots':1,
                'parameters':[{'n':2}], 'memory_bytes': 16*1024**3}, 'invalid_request')
            raw = b' '*(2*1024**2) + b'{}'
            self.assertIsNotNone(VERBS._decode_output(raw)[1])
            self.assertEqual(VERBS._decode_output(raw, grant['output_bytes']), ({}, None))
        for grant in ({}, {'backends':['julia'], 'seconds':True, 'memory_bytes':1, 'output_bytes':1},
                      {'backends':['shell'], 'seconds':1, 'memory_bytes':1, 'output_bytes':1}):
            with patch.dict(os.environ, {'AUTOTQFT_METHOD_EXECUTION': json.dumps(grant)}):
                _refused(self, WORKER.Worker('', PROGRAM), 'describe', {}, 'invalid_request')
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {}, clear=True):
            worker = WORKER.Worker(root, PROGRAM)
            _refused(self, worker, 'propose_method', {'name':'native', 'statement':STATEMENT,
                'julia_source':'construct(p) = p', 'rationale':'Not granted.'}, 'invalid_request')
            self.assertEqual(worker.ledger['method_development']['methods'], [])

    def test_program_is_advertised_served_in_free_exploration_and_refuses_without_run_root(self):
        with tempfile.TemporaryDirectory() as root:
            replies = _serve(root, PROGRAM, [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "method-development.describe", "params": {}},
                {"jsonrpc": "2.0", "id": 3, "method": "method-development.run_method", "params": {"name": "nothing", "slots": 1, "parameters": [{}]}},
                {"jsonrpc": "2.0", "id": 4, "method": "method-development.qualify_method", "params": {"name": "nothing"}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            program = replies[1]["result"]["programs"][0]
            self.assertEqual(program["name"], PROGRAM)
            self.assertEqual([v["name"] for v in program["verbs"]],
                             ["describe", "propose_method", "revise_method", "run_method", "validate", "compare_matrix", "feedback",
                              "qualify_method", "conclude_method", "list_methods", "apply_method"])
            roles = {v["name"]: v["role"] for v in program["verbs"]}
            self.assertEqual(roles["run_method"], "propose")
            self.assertEqual(roles["apply_method"], "propose")
            self.assertEqual(roles["validate"], "validate")
            self.assertEqual(roles["compare_matrix"], "validate")
            described = replies[2]["result"]
            self.assertIn("pentagon", described["conventions"])
            self.assertIn("hexagons", described["conventions"])
            self.assertIn("splitting_basis", described["conventions"])
            self.assertIn("research_scope", described["conventions"])
            self.assertIn("specified generator", described["conventions"]["research_scope"])
            self.assertIn("presentation(labels, unit, fusion, F, R", described["conventions"]["source_contract"])
            self.assertEqual(described["limits"]["max_versions_per_method"], VERBS.MAX_VERSIONS_DEFAULT)
            self.assertEqual(described["limits"]["max_experiments_per_version"], VERBS.MAX_EXPERIMENTS_PER_VERSION)
            self.assertIn("every admitted experiment", described["limits"]["charging"])
            self.assertEqual(replies[3]["error"]["data"]["class"], "invalid_request")
            self.assertEqual(replies[4]["error"]["data"]["class"], "invalid_request")
        worker = WORKER.Worker("", "free-exploration")
        self.assertIn(PROGRAM, {p.manifest["name"] for p in worker._served()})
        with self.assertRaises(WORKER.WorkerRefused):
            _propose(worker, SOURCE_OK)

    def test_proposal_refusals_are_static_and_typed(self):
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, PROGRAM)
            _refused(self, worker, "propose_method", {"name": "Bad Name", "statement": STATEMENT, "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
            _refused(self, worker, "propose_method", {"name": "finite-symmetry", "statement": STATEMENT, "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
            bad_statement = dict(STATEMENT, output_profile="matrix-N/F")
            _refused(self, worker, "propose_method", {"name": "m", "statement": bad_statement, "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
            for bad in ({k: v for k, v in STATEMENT.items() if k != "max_rank"},
                        dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)):
                self.assertIn("max_rank", _refused(self, worker, "propose_method", {
                    "name": "report", "statement": bad, "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request"))
            # The input schema is a bounded subset: no references, no regular
            # expressions, no composition, an object root, bounded depth.
            for schema, fragment in (
                    ({"type": "not-a-type"}, "type must be one of"),
                    ({"type": "object", "$ref": "https://example.invalid/schema.json"}, "unsupported schema keyword"),
                    ({"type": "object", "$defs": {"a": {}}, "properties": {"x": {"$ref": "#/$defs/a"}}}, "unsupported schema keyword"),
                    ({"type": "object", "properties": {"s": {"type": "string", "pattern": "^(a+)+$"}}}, "unsupported schema keyword"),
                    ({"type": "object", "anyOf": [{"type": "object"}]}, "unsupported schema keyword"),
                    ({"type": "integer"}, "root schema must declare type object"),
                    ({"type": "object", "additionalProperties": {"type": "string"}}, "additionalProperties must be a boolean"),
                    ({"type": "object", "properties": {"a": {"type": "object", "properties": {"b": {"type": "object", "properties": {"c": {"type": "object", "properties": {"d": {"type": "object", "properties": {"e": {"type": "integer"}}}}}}}}}}}, "deeper than"),
            ):
                reason = _refused(self, worker, "propose_method", {"name": "m", "statement": _statement_with_schema(schema), "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
                self.assertIn(fragment, reason, schema)
            reason = _refused(self, worker, "propose_method", {"name": "m", "statement": STATEMENT, "python_source": "def construct(p:\n", "rationale": "r"}, "invalid_request")
            self.assertIn("does not parse", reason)
            reason = _refused(self, worker, "propose_method", {"name": "m", "statement": STATEMENT, "python_source": "x = 1\nfrom __future__ import annotations\ndef construct(p):\n    return {}\n", "rationale": "r"}, "invalid_request")
            self.assertIn("does not parse", reason)
            reason = _refused(self, worker, "propose_method", {"name": "m", "statement": STATEMENT, "python_source": "x = 1\n", "rationale": "r"}, "invalid_request")
            self.assertIn("construct", reason)
            self.assertEqual(worker.ledger.get("method_development", {}).get("methods", []), [])
            proposed = _propose(worker, SOURCE_OK, name="m")
            version_dir = Path(root) / "method-experiments" / "m" / "v0001"
            # The exact program bytes a version executes are frozen with it.
            program = (version_dir / "program.py.txt").read_bytes()
            self.assertEqual(VERBS._sha256(program), proposed["program_sha256"])
            self.assertEqual(program, VERBS._program_text((version_dir / "method.py.txt").read_bytes()))
            self.assertEqual(json.loads((version_dir / "VERSION.json").read_text())["kit_sha256"], VERBS._KIT_SHA256)
            _refused(self, worker, "propose_method", {"name": "m", "statement": STATEMENT, "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
            _refused(self, worker, "revise_method", {"name": "m", "rationale": "nothing changed"}, "invalid_request")
            _refused(self, worker, "run_method", {"name": "m", "slots": 2, "parameters": [{"n": 2}]}, "invalid_request")
            _refused(self, worker, "run_method", {"name": "m", "slots": 1, "parameters": [{"n": 2}], "seconds": 999}, "invalid_request")
            _refused(self, worker, "run_method", {"name": "m", "slots": 1, "parameters": [{"n": 2.5}]}, "invalid_request")
            _refused(self, worker, "qualify_method", {"name": "m"}, "invalid_request")
            _refused(self, worker, "conclude_method", {"name": "m", "outcome": "success", "rationale": "r"}, "invalid_request")

    def test_candidate_outcome_classes_follow_every_validation(self):
        """A DISPROVED receipt is the only mathematical counterexample; it is never displaced by a later retry."""
        disproved = {"outcome": "verifier_rejection", "stage": "verification",
                     "verification_outcome": "DISPROVED", "verification_receipt_id": "original-receipt",
                     "complete_verification_root": "verification/0001",
                     "reason": "FiniteSymmetryVerificationRejected: not exactly proved (receipt outcome DISPROVED)"}
        integrity = {"outcome": "verifier_rejection", "stage": "completion",
                     "reason": "FiniteSymmetryCompletionRejected: parameter bytes changed during validation"}
        invalid = {"outcome": "verifier_rejection", "stage": "verification",
                   "verification_outcome": "INPUT_INVALID",
                   "reason": "FiniteSymmetryVerificationRejected: (receipt outcome INPUT_INVALID)"}
        terminal = {"outcome": "verifier_positive_identity_terminal", "stage": "retention"}
        complete = {"outcome": "unsupported", "stage": "identity", "verification_proved": True,
                    "verification_outcome": "PROVED", "verification_receipt_id": "original-receipt",
                    "complete_verification_root": "verification/0001"}
        self.assertEqual(VERBS.candidate_outcome([])[0], "not_validated")
        self.assertEqual(VERBS.candidate_outcome([disproved])[0], "mathematical_counterexample")
        for field in ("verification_outcome", "verification_receipt_id", "complete_verification_root"):
            prose_only = dict(disproved)
            prose_only.pop(field)
            self.assertNotEqual(VERBS.candidate_outcome([prose_only])[0], "mathematical_counterexample")
        self.assertEqual(VERBS.candidate_outcome([dict(disproved, reason="human wording changed")])[0],
                         "mathematical_counterexample")
        self.assertEqual(VERBS.candidate_outcome([integrity])[0], "contract_rejection")
        self.assertEqual(VERBS.candidate_outcome([invalid])[0], "contract_rejection")
        self.assertEqual(VERBS.candidate_outcome([disproved, {"outcome": "unresolved", "stage": "verification"}])[0], "mathematical_counterexample")
        self.assertEqual(VERBS.candidate_outcome([{"outcome": "unresolved"}, terminal])[0], "terminal_complete_verified_identity")
        self.assertEqual(VERBS.candidate_outcome([terminal, integrity])[0], "contract_rejection")
        self.assertEqual(VERBS.candidate_outcome([integrity, terminal])[0], "contract_rejection")
        self.assertEqual(VERBS.candidate_outcome([complete])[0], "complete_verified_identity_unresolved")
        self.assertEqual(VERBS.candidate_outcome([complete, terminal])[0], "terminal_complete_verified_identity")
        self.assertEqual(VERBS.candidate_outcome([complete, disproved])[0], "mathematical_counterexample")
        self.assertEqual(VERBS.candidate_outcome([integrity, complete])[0], "contract_rejection")
        for field in ("verification_proved", "verification_outcome", "verification_receipt_id", "complete_verification_root"):
            incomplete = dict(complete)
            incomplete.pop(field)
            self.assertEqual(VERBS.candidate_outcome([incomplete])[0], "unsupported")
        nested = b"[" * 100000 + b"]" * 100000
        self.assertEqual(VERBS._decode_output(nested)[1][0], "invalid_output")
        self.assertIn("deeply", VERBS._decode_output(nested)[1][1])
        self.assertEqual(VERBS._decode_output(b"null")[1][1][:24], "the method returned null")
        self.assertEqual(VERBS._decode_output(b'{"a": 1, "a": 2}')[1][0], "invalid_output")
        bounded = {"labels": ["1"], "F": {}, "R": {}}
        self.assertIn("polynomial literal", VERBS._literal_bounds(bounded,
            {"fusion_basis": {"injections": [{"coeffs": [1] * (VERBS.MAX_LITERAL_DEGREE + 2)}]}}))
        self.assertIn("rational literal", VERBS._literal_bounds(bounded,
            {"fusion_basis": {"injections": [{"rat": [1 << (VERBS.MAX_LITERAL_BITS + 1), 1]}]}}))
        self.assertEqual(VERBS.candidate_outcome([{"outcome": "unsupported"}])[0], "unsupported")
        self.assertEqual(VERBS.candidate_outcome([{"outcome": "unresolved"}])[0], "unresolved")
        rule = VERBS._rule([{"reference": "v0001/0001", "classification": "candidate_written", "candidate_record_id": "c", "input": {}}],
                           {"c": [integrity]}, lambda *a: None)
        self.assertTrue(any("contract rejection" in b for b in rule[2]))
        with patch.object(BRIDGE, "inspect_retained_result", side_effect=ValueError("missing original proof")) as reopen:
            qualified, _, blockers = VERBS._rule(
                [{"reference": "v0001/0001", "classification": "candidate_written", "candidate_record_id": "c", "input": {}}],
                {"c": [complete]}, reopen)
        self.assertEqual(qualified, [])
        self.assertTrue(blockers)


    def test_backend_failure_reason_reaches_feedback_without_a_candidate(self):
        """Runtime diagnostics survive the public loop without acquiring validity."""
        cases = (
            ({"status": "implementation_failure", "exit_code": -9,
              "reason": "Diagnostic resource observation failed: PermissionError"},
             b"", "implementation_failure", "resource observation failed: PermissionError"),
            ({"status": "execution_failed", "exit_code": 1,
              "reason": "backend rejected the execution"},
             b"RuntimeError: test failure", "implementation_failure", "backend rejected"),
            ({"status": "execution_failed", "exit_code": 1},
             b"KeyError: test failure", "implementation_failure", "KeyError"),
            ({"status": "unavailable", "reason": "no backend at " +
              os.path.expanduser("~") + "/test-backend", "diagnostics": [
                  {"detail": os.path.expanduser("~") + "/test-project", "count": 2}, None]},
             b"", "execution_unavailable", "no backend at ~/test-backend"),
        )
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, PROGRAM)
            _propose(worker, SOURCE_OK)
            for result, stderr, classification, diagnostic in cases:
                with self.subTest(status=result["status"], diagnostic=diagnostic):
                    original = copy.deepcopy(result)
                    # Even an output file cannot turn a failed execution into a candidate.
                    files = {"stderr.txt": stderr, "output-spec.json": b"{}"}
                    with patch.object(CONFINED, "isolated_python", return_value=(result, files)) as execute:
                        run = _call(worker, "run_method", {
                            "name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]})
                    execute.assert_called_once()
                    row = run["experiments"][0]
                    self.assertEqual(row["classification"], classification)
                    self.assertIn(diagnostic, row["reason"])
                    if stderr:
                        self.assertIn(stderr.decode(), row["reason"])
                    self.assertNotIn(os.path.expanduser("~"), row["reason"])
                    retained = json.loads((Path(root) / row["path"] / "result.json").read_text())
                    self.assertEqual(retained["reason"], row["reason"])
                    feedback = _call(worker, "feedback", {"name": "cyclic-pointed"})
                    self.assertEqual(feedback["experiments"][-1]["reason"], row["reason"])
                    self.assertEqual(result, original)  # no mutation of the backend's result
                    for view in (run, retained, feedback, worker.ledger):
                        self.assertNotIn(os.path.expanduser("~"), json.dumps(view))
                    self.assertNotIn(os.path.expanduser("~"),
                                     (Path(root)/"worker"/"ledger.json").read_text())
                    self.assertEqual(retained["execution"], row["execution"])
                    self.assertEqual(feedback["experiments"][-1]["execution"], row["execution"])
                    self.assertEqual(run["slots_charged"], 1)
                    self.assertEqual(run["candidates"], [])
            self.assertEqual(worker.ledger["candidates"], [])
            self.assertEqual(worker.ledger["validations"], [])
            _refused(self, worker, "qualify_method", {"name": "cyclic-pointed"}, "invalid_request")

    @unittest.skipUnless(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(),
                         "Real confined Julia startup control requires macOS Seatbelt.")
    def test_missing_julia_diagnostic_is_scrubbed_before_retention(self):
        grant = {"backends":["julia"], "seconds":2, "memory_bytes":2*1024**3, "output_bytes":1024**2}
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {
                "AUTOTQFT_METHOD_EXECUTION": json.dumps(grant),
                "JULIA_BIN": os.path.expanduser("~") + "/autotqft-test-missing-julia",
                "JULIA_VERIFY_PROJECT": str(Path(root)/"unused-project")}):
            worker = WORKER.Worker(root, PROGRAM)
            _call(worker, "propose_method", {"name":"probe", "statement":STATEMENT,
                "julia_source":"construct(p) = Dict()", "rationale":"Unavailable runtime diagnostic control."})
            run = _call(worker, "run_method", {"name":"probe", "slots":1, "parameters":[{"n":2}]})
            row = run["experiments"][0]
            self.assertEqual(row["classification"], "execution_unavailable")
            self.assertIn("~/autotqft-test-missing-julia", row["execution"]["reason"])
            for view in (run, _call(worker, "feedback", {"name":"probe"}), worker.ledger):
                self.assertNotIn(os.path.expanduser("~"), json.dumps(view))
            for path in (Path(root)/row["path"]/"result.json", Path(root)/"worker"/"ledger.json"):
                self.assertNotIn(os.path.expanduser("~"), path.read_text())
            self.assertEqual(run["candidates"], [])
            self.assertEqual(worker.ledger["validations"], [])


class MethodDevelopmentLoopTest(unittest.TestCase):
    """The loop on the real backend, or on the unconfined test double where Seatbelt is unavailable."""

    @classmethod
    def setUpClass(cls):
        cls._double = None
        if not CONFINED_AVAILABLE:
            cls._double = patch.object(CONFINED, "isolated_python", _unconfined_python_for_tests)
            cls._double.start()

    @classmethod
    def tearDownClass(cls):
        if cls._double is not None:
            cls._double.stop()

    def test_bounded_research_report_without_category_carrier(self):
        """A real high-multiplicity cost calculation returns analysis, not a proof."""
        n = 10  # Rep(Aff1(F11)): ten invertibles and one dimension-ten object.
        labels = [str(a) for a in range(n)] + ["X"]
        fusion = [[str(a), str(b), str((a+b) % n), 1] for a in range(n) for b in range(n)]
        fusion += [[str(a), "X", "X", 1] for a in range(n)] + [["X", str(a), "X", 1] for a in range(n)]
        fusion += [["X", "X", str(a), 1] for a in range(n)] + [["X", "X", "X", n-1]]
        inputs = {"labels": labels, "N": fusion, "unit": "0"}
        statement = dict(STATEMENT, subject="Count the full associator workload of one supplied fusion tensor",
                         assumptions=["The supplied fusion tensor is the selected input, not a proved category."],
                         theorem_dependencies=[], output_profile=VERBS.REPORT_PROFILE,
                         input_domain={"description": "one fusion tensor", "parameter_schema": {"type": "object"}},
                         intended_benefit="Inspect multiplicity costs before choosing a completion or proof method.")
        statement.pop("max_rank")
        source = '''from itertools import product
import time
def construct(p):
    started = time.perf_counter()
    labels, unit = p['labels'], p['unit']
    N = {(a,b,c): m for a,b,c,m in p['N']}
    entries, mismatches = 0, 0
    for a,b,c,d in product(labels, repeat=4):
        left = sum(N.get((a,b,e),0)*N.get((e,c,d),0) for e in labels)
        right = sum(N.get((b,c,f),0)*N.get((a,f,d),0) for f in labels)
        mismatches += (left != right)
        if unit not in (a,b,c): entries += left*right
    return {'rank':len(labels), 'multiplicity':max(N.values()), 'F_coordinates':entries,
            'dimension_mismatches':mismatches, 'seconds':time.perf_counter()-started,
            'claimed_verdict':'PROVED'}
'''
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(tmp, PROGRAM)
            _propose(worker, source, name="workload", statement=statement)
            with patch.object(BRIDGE, "run_real", side_effect=AssertionError("a report must not enter category validation")):
                run = _call(worker, "run_method", {"name": "workload", "slots": 1, "parameters": [inputs]})
                row, = run["experiments"]
                self.assertEqual((row["classification"], run["candidates"], run["slots_charged"]), ("research_report", [], 1))
                self.assertNotIn("report", row)
                self.assertFalse((Path(tmp) / row["path"] / "spec.json").exists())
                feedback = _call(worker, "feedback", {"name": "workload"})
                self.assertEqual(feedback["counts"], {"research_report": 1})
                self.assertNotIn("report", feedback["experiments"][0])
                request = {"name": "workload", "report_reference": row["reference"]}
                with patch.object(subprocess, "Popen", side_effect=AssertionError("a report read must not run a process")):
                    report = _call(worker, "feedback", request)["experiments"][0]["report"]
                self.assertEqual((report["status"], report["untrusted"]), ("available", True))
                data = report["data"]
                self.assertEqual((data["rank"], data["multiplicity"], data["dimension_mismatches"]), (11, 9, 0))
                # Count individual fusion paths independently of the method's
                # block-dimension product; no retired coordinate-blob adapter.
                products = {}
                for a, b, c, multiplicity in fusion:
                    products.setdefault((a, b), []).extend([c] * multiplicity)
                expected = sum(d == target
                    for a in labels[1:] for b in labels[1:] for c in labels[1:]
                    for e in products.get((a, b), ()) for d in products.get((e, c), ())
                    for f in products.get((b, c), ()) for target in products.get((a, f), ()))
                self.assertEqual(data["F_coordinates"], expected)
                self.assertGreater(data["seconds"], 0)
                self.assertEqual(data["claimed_verdict"], "PROVED")  # Still untrusted; no promoted field.
                self.assertEqual(worker.ledger["validations"], [])
                self.assertIn("no candidate", _refused(self, worker, "qualify_method", {"name": "workload"}, "invalid_request"))
                _refused(self, worker, "feedback", dict(request, report_reference="v0001/0099"), "invalid_request")
                path = Path(tmp) / row["path"] / "report.json"
                original = path.read_bytes()
                for bad in (b'{"number": NaN}', b'{"same":1,"same":2}', b'x'*(len(original)+1),
                            json.dumps({"path": os.path.expanduser("~")}).encode()):
                    path.write_bytes(bad)
                    self.assertEqual(_call(worker, "feedback", request)["experiments"][0]["report"]["status"], "unavailable")
                path.write_bytes(original)
                # Failed/oversized analysis is an execution or intake nonresult,
                # never a mathematical counterexample or a hidden candidate.
                for name, result in (("null-report", "None"), ("nan-report", "{'x': float('nan')}"),
                                     ("private-report", "{'x': p['path']}")):
                    _propose(worker, "def construct(p):\n    return " + result, name=name, statement=statement)
                    attempt = _call(worker, "run_method", {"name": name, "slots": 1,
                        "parameters": [{"path": os.path.expanduser("~")} ]})
                    self.assertEqual(attempt["experiments"][0]["classification"], "invalid_output")
                    self.assertEqual(attempt["candidates"], [])
                _propose(worker, "def construct(p):\n    return {'padding':'x'*2000}", name="oversized-report", statement=statement)
                grant = dict(VERBS._grant(worker), output_bytes=128)
                with patch.object(VERBS, "_grant", return_value=grant):
                    attempt = _call(worker, "run_method", {"name": "oversized-report", "slots": 1, "parameters": [{}]})
                self.assertIn(attempt["experiments"][0]["classification"], ("resource_stop", "unsupported_output"))
                self.assertEqual(attempt["candidates"], [])
                self.assertEqual(worker.ledger["candidates"], [])

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "exact native verifier is required; no scientific verdict")
    def test_complete_matrix_worker_proofs_and_negative_feedback(self):
        """Known full m=2 controls exercise execution, intake, proof and feedback.

        A scripted method returns fixed known data, not a model discovery.
        This replaces the lower-level duplicate matrix bridge vertical.
        """
        fixture = Path(__file__).resolve().parents[3] / "fixtures" / "a4_neargroup_classification_certificate.json"
        nf = CI.loads_exact_json(fixture.read_text())["classes"][0]["representative_spec"]
        nfr = REPRESENTATIONS.alternating_four()
        split_spec, construction = REPRESENTATIONS.quantum_double(
            ["0:1", "0:1p", "0:1pp", "0:3"], group="A4", with_construction_data=True)
        splitting_basis = {"simple_modules": [{"label":r["label"], "vector_space_dimension":r["vector_space_dimension"]}
                                               for r in construction["simple_modules"]],
                           "fusion_basis": construction["fusion_basis"]}
        broken_nf, broken_nfr = CI.copy_exact(nf), CI.copy_exact(nfr)
        broken_nf["F"] = {key: {"rat": [0, 1]} for key in nf["F"]}
        broken_nfr["R"] = {key: {"rat": [0, 1]} for key in nfr["R"]}
        for name, constructor, spec, verdict in (
                ("fusion", VERBS.FUSION, nf, "PROVED"),
                ("braided", VERBS.BRAIDED, nfr, "PROVED"),
                ("zero-associator", VERBS.FUSION, broken_nf, "DISPROVED"),
                ("zero-braiding", VERBS.BRAIDED, broken_nfr, "DISPROVED"),
                ("splitting", VERBS.BRAIDED, split_spec, "PROVED"),
                ("false-splitting", VERBS.BRAIDED, split_spec, "PROVED")):
            with self.subTest(profile=name), tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as consumer:
                self.assertGreater(max(row[3] for row in spec["N"]), 1)
                worker = WORKER.Worker(tmp, PROGRAM)
                statement = dict(STATEMENT, output_profile=constructor.PRESENTATION_PROFILE,
                                 subject="Known complete matrix data with a controlled zero-coordinate fault",
                                 assumptions=["Use the complete stored exact presentation and its gauge."],
                                 theorem_dependencies=[], intended_benefit="Qualify the complete matrix method consumer.")
                field = "R" if constructor.braided else "F"
                source = ("def construct(parameters):\n    spec = " + repr(spec) +
                          "\n    if parameters.get('k') == -1:\n        spec['%s'] = {key: {'rat': [0, 1]} for key in spec['%s']}"
                          "\n    return spec" % (field, field))
                if "splitting" in name:
                    proposed_basis = splitting_basis if name == "splitting" else {}
                    source = source.replace("    return spec", "    return {'spec': spec, 'splitting_basis': " + repr(proposed_basis) + "}")
                _propose(worker, source,
                         name=name, statement=statement)
                run, validations = _run_and_validate(worker, name, [{"n": 2}])
                self.assertEqual(run["experiments"][0]["classification"], "candidate_written")
                envelope = CI.loads_canonical_document((Path(tmp) / "candidates" / "0001-candidate.json").read_bytes())
                self.assertEqual(envelope["body"]["requested_claim"]["presentation_profile"], spec["indexing"])
                self.assertEqual(envelope["body"]["requested_claim"]["blocking_profile"],
                                 "braided_fusion_category" if constructor.braided else "fusion_category")
                validation, = validations
                self.assertEqual(validation["verification_outcome"], verdict)
                self.assertEqual(validation["verification_proved"], verdict == "PROVED")
                self.assertEqual(validation["outcome"],
                                 "unresolved" if verdict == "PROVED" else "verifier_rejection")
                self.assertEqual(validation["stage_reached"], "identity" if verdict == "PROVED" else "verification")
                self.assertEqual(validation["retained_root"], "validations/0001" if verdict == "PROVED" else None)
                self.assertEqual(validation["identity"]["status"], "not_computed")
                self.assertEqual((Path(tmp) / "validations" / "0001").exists(), verdict == "PROVED")
                proof_root = Path(tmp) / validation["complete_verification_root"]
                with patch("subprocess.Popen", side_effect=AssertionError("reopening must not recompute")):
                    execution = CLOSED.reopen_closed_execution(proof_root)
                    feedback = _call(worker, "feedback", {"name": name})
                body = execution.receipt["body"]
                self.assertEqual(body["outcome"], verdict)
                self.assertEqual(body["proposition_profile"],
                                 "braided-fusion-category-validity@v1" if constructor.braided else "fusion-category-validity@v1")
                self.assertEqual(execution.artifact_bytes(body["subject"]["artifact_id"]), CI.canonical_bytes(spec))
                if "splitting" in name:
                    kernel = RECEIPT.recorded_kernel(execution.receipt, execution.artifact_bytes, schema=CLOSED.KERNEL_SCHEMA)
                    self.assertEqual("complete splitting basis" in kernel["fusion"]["detail"], name == "splitting")
                    basis_ref, = [ref for ref in RECEIPT.artifact_references(execution.receipt).values()
                                  if ref["artifact_schema"] == CLOSED.SPLITTING_BASIS_SCHEMA]
                    self.assertEqual(execution.artifact_bytes(basis_ref["artifact_id"]), CI.canonical_bytes(proposed_basis))
                    for other_basis in (None, {"changed": True}):
                        with self.assertRaisesRegex(ValueError, "different splitting-basis"):
                            BRIDGE._proved_proof(body["subject"], CI.canonical_bytes(execution.receipt),
                                CI.canonical_bytes(kernel), categorical_profile="braided_fusion_category",
                                scalar_only=False, splitting_basis=other_basis)
                row, = feedback["experiments"]
                self.assertEqual(row["validation"]["verification_outcome"], verdict)
                if verdict == "DISPROVED":
                    self.assertEqual(row["outcome_class"], "mathematical_counterexample")
                    self.assertEqual(row["diagnosis"]["status"], "diagnosed")
                    with self.assertRaisesRegex(ValueError, "positive proof"):
                        category_input.export_category_input(proof_root)
                    self.assertEqual(category_handoff.inspect_category_run(tmp)["complete_category_input_ordinals"], [])
                    _refused(self, worker, "qualify_method", {"name": name}, "invalid_request")
                else:
                    self.assertEqual(row["outcome_class"], "complete_verified_identity_unresolved")
                    if constructor.braided:
                        with patch.object(PAIR, "execute_exact_matrix_presentation_pair", side_effect=AssertionError("braided input reached fusion comparison")):
                            pair = _call(worker, "compare_matrix", {
                                "candidate_record_ids": [run["candidates"][0]["candidate_record_id"]]*2,
                                "categorical_profile":"fusion_category", "seconds":10})
                        self.assertEqual((pair["outcome"], pair["stage"]), ("unresolved", "parents"))
                    # One actual proof serves execution, public receiving and
                    # lattice navigation; no second matrix verification fixture.
                    original = {p.name: p.read_bytes() for p in proof_root.iterdir() if p.is_file()}
                    brief, task = Path(consumer) / "brief.md", Path(consumer) / "task"
                    brief.write_text("Inspect this complete fusion input; no physical target is assumed.")
                    with patch.object(subprocess, "Popen", side_effect=AssertionError("receiving must not reconstruct or verify")):
                        bare_proof = category_input.export_category_input(proof_root)
                        self.assertIsNone(bare_proof["source_candidate"])
                        category_root = Path(tmp) / validation["retained_root"]
                        exported = category_input.export_category_input(category_root)
                        self.assertEqual(exported["complete_presentation"], spec)
                        self.assertEqual(exported["source_candidate"]["candidate_record_id"], validation["candidate_record_id"])
                        self.assertEqual(exported["identity_status"], "not_computed")
                        from autotqft.search.programs import retained as RETAINED
                        pooled, = RETAINED.retained_roots(worker, result_ids={validation["retained_root_reference"]})
                        self.assertEqual(pooled["categorical_profile"], body["proposition_profile"])
                        self.assertFalse(pooled["complete_proof_only"])
                        self.assertIsNone(pooled["identity_id"])
                        self.assertIn('"not_computed"', category_input.render_category_input(exported))
                        selected, root = category_handoff.select_category(category_run=tmp, validation=1)
                        self.assertEqual(root, category_root)
                        self.assertEqual(selected["positive_validation_ordinals"], [])
                        self.assertEqual(selected["complete_category_input_ordinals"], [1])
                        self.assertEqual(category_handoff.select_category(category_root=proof_root)[0]["identity"], None)
                        inventory, = operator_program.scan([proof_root.parent])
                        self.assertTrue(inventory["readable"])
                        self.assertEqual(inventory["disposition"], "COMPLETE_VERIFIED_IDENTITY_UNRESOLVED")
                        self.assertIsNone(inventory["identity"])
                        self.assertEqual(operator_program.transitions_for(inventory)[1]["transition"], "lattice_task")
                        unavailable = category_handoff.prepare_category_run_task(task, run_root=tmp, validation=1, brief=brief)
                        self.assertEqual(unavailable["status"], "interpretation_unavailable")
                        ready = category_handoff.prepare_category_run_task(
                            task, run_root=tmp, validation=1, brief=brief, allow_uninterpreted=True)
                        self.assertTrue(ready["task_created"])
                        _, files, _ = lattice_task.read_task(task)
                        self.assertEqual(json.loads(files["category.json"]), exported)
                        self.assertEqual(json.loads(files["interpretation.json"])["status"], "unsupported")
                        self.assertEqual(json.loads(files["retained-verification_receipt.json"]), execution.receipt)
                        subject = exported["construction_context"]["subject"]
                        self.assertEqual(category_input.read_category_artifacts(proof_root, [subject, subject]),
                                         [CI.canonical_bytes(spec)] * 2)
                        with self.assertRaises(ValueError):
                            category_input.read_category_artifacts(proof_root, [dict(subject, byte_count=1)])
                        receiver = WORKER.Worker(Path(consumer) / "receiver", "lattice-proposal", task)
                        a, b, c, multiplicity = next(row for row in spec["N"] if row[3] > 1)
                        query = {"kind": "F", "labels": [spec["unit"], a, b, c]}
                        block = receiver.dispatch("lattice-proposal.category_data", query)
                        self.assertEqual(block["matrix"], [[{"rat": [int(i == j), 1]}
                            for j in range(multiplicity)] for i in range(multiplicity)])
                        braid = receiver.dispatch("lattice-proposal.category_data", {"kind": "R", "labels": [a, b, c]})
                        if constructor.braided:
                            self.assertEqual(braid["matrix"], [[spec["R"]["|".join((a, b, c, str(i), str(j))) ]
                                for j in braid["target_basis"]] for i in braid["source_basis"]])
                        else:
                            self.assertEqual(braid["availability"], "not_supplied_in_fusion_profile")
                            self.assertIsNone(braid["value"])
                    self.assertEqual({p.name: p.read_bytes() for p in proof_root.iterdir() if p.is_file()}, original)
                    # Operational status and a different proved subject cannot
                    # replace the exact candidate-to-proof join.
                    ledger = worker.ledger["validations"][0]
                    receipt_id = ledger["verification_receipt_id"]
                    ledger["verification_receipt_id"] = "different-proof"
                    worker.checkpoint()
                    with self.assertRaisesRegex(ValueError, "receipt"):
                        category_handoff.inspect_category_run(tmp)
                    _refused(self, worker, "qualify_method", {"name": name}, "invalid_request")
                    ledger["verification_receipt_id"] = receipt_id
                    worker.checkpoint()
                    proposed = worker.ledger["candidates"][0]
                    candidate_path = Path(tmp) / proposed["artifact"]
                    candidate_raw = candidate_path.read_bytes()
                    candidate = json.loads(candidate_raw)
                    payload = candidate["body"]["payload"]
                    parameter_path = Path(tmp) / "candidates" / payload["file"]
                    parameter_raw, record_id = parameter_path.read_bytes(), proposed["candidate_record_id"]
                    for change in ("spec", "profile"):
                        altered = json.loads(parameter_raw)
                        if change == "spec":
                            altered["body"]["spec"]["cat"] += "-other-presentation"
                        else:
                            altered["body"]["requested_output"] = "wrong-profile"
                        parameter_path.write_bytes(CI.canonical_bytes(altered))
                        origin = candidate["body"]["origin"]
                        changed = CANDIDATE.build_parameter_candidate(
                            parameter_path.parent, parameter_path.name, payload["payload_schema"],
                            origin["coordinate_lane"], origin["producer_kind"], origin["producer_ruleset"])
                        candidate_path.write_bytes(CI.canonical_bytes(changed))
                        ledger["candidate_record_id"] = proposed["candidate_record_id"] = changed["candidate_record_id"]
                        worker.checkpoint()
                        with self.assertRaisesRegex(ValueError, "do not match"):
                            category_handoff.inspect_category_run(tmp)
                    parameter_path.write_bytes(parameter_raw)
                    candidate_path.write_bytes(candidate_raw)
                    ledger["candidate_record_id"] = proposed["candidate_record_id"] = record_id
                    worker.checkpoint()
                    experiment = worker.ledger["method_development"]["experiments"][0]
                    method = json.loads(parameter_raw)["body"]["method"]
                    for changed_record, changed_method, profile in (
                            (experiment, method, VERBS.FUSION if constructor.braided else VERBS.BRAIDED),
                            (dict(experiment, input={"n": 3}), method, constructor),
                            (experiment, dict(method, version_id="another-version"), constructor)):
                        with self.assertRaisesRegex(ValueError, "version, input or output profile"):
                            VERBS._reopen_bound(Path(tmp), changed_record, ledger, changed_method, profile)
                    with patch.object(subprocess, "Popen", side_effect=AssertionError("qualification must only read evidence")), \
                            patch.object(BRIDGE, "inspect_retained_result", wraps=BRIDGE.inspect_retained_result) as reopen:
                        qualified = _call(worker, "qualify_method", {"name": name})
                    self.assertEqual(reopen.call_count, 1)
                    self.assertEqual(qualified["scope"], "experimental")
                    self.assertEqual(qualified["qualified_inputs"][0]["result_id"], validation["retained_root_reference"])
                    self.assertIsNone(qualified["qualified_inputs"][0]["identity_id"])
                    self.assertEqual(qualified["limitations"][0]["class"], "complete_verified_identity_unresolved")
                    # A later, explicitly authorized session reuses the frozen
                    # method, not the old verdict; this fixed output is no new
                    # category claim even though its method input is fresh.
                    reuser = WORKER.Worker(Path(consumer) / "matrix-reuse", PROGRAM)
                    self.assertEqual(_call(reuser, "list_methods", {})["qualified_methods"], [])
                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": tmp}), \
                            patch.object(VERBS, "_program_text", side_effect=AssertionError("reuse consulted the current driver")):
                        listed, = _call(reuser, "list_methods", {})["qualified_methods"]
                        self.assertTrue(listed["available"])
                        request = {"method_root": Path(tmp).name, "name": name, "version": 1, "slots": 1}
                        _refused(self, reuser, "apply_method", dict(request, parameters=[{"n": 2}]), "invalid_request")
                        applied = _call(reuser, "apply_method", dict(request, parameters=[{"n": 3}]))
                        self.assertEqual(applied["fresh_inputs"], 1)
                        reused = _call(reuser, "validate", {"candidate_record_id": applied["candidates"][0]["candidate_record_id"]})
                        self.assertEqual(reused["verification_outcome"], "PROVED")
                        self.assertEqual(reused["outcome"], "unresolved")
                        self.assertEqual(reused["retained_root"], "validations/0001")
                        self.assertEqual(_call(reuser, "feedback", {
                            "name": name, "version": 1, "method_root": Path(tmp).name})["counts"],
                            {"complete_verified_identity_unresolved": 1})
                        self.assertEqual(category_handoff.inspect_category_run(reuser.run_root)["complete_category_input_ordinals"], [1])
                        # The same exact version later produces a genuine
                        # counterexample. Availability is withdrawn; the prior
                        # complete proof remains immutable and readable.
                        _, rejected = _run_and_validate(worker, name, [{"n": 3, "k": -1}])
                        self.assertEqual(rejected[0]["verification_outcome"], "DISPROVED")
                        self.assertEqual(len(rejected[0]["revoked_qualifications"]), 1)
                        self.assertFalse(_call(reuser, "list_methods", {})["qualified_methods"][0]["available"])
                        _refused(self, reuser, "apply_method", dict(request, parameters=[{"n": 2, "k": 1}]), "invalid_request")
                    self.assertEqual({p.name: p.read_bytes() for p in proof_root.iterdir() if p.is_file()}, original)

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "exact native C7 and verifier are required; no scientific verdict")
    def test_selected_matrix_comparison(self):
        for braided in (False, True):
            with self.subTest(braided=braided):
                self._selected_matrix_comparison(braided)

    def _selected_matrix_comparison(self, braided):
        """Actual method outputs -> full proofs -> scoped C7/replay -> feedback.

        The second A4 presentation changes its two-dimensional fusion basis,
        not just a label. The rank-two control is genuinely fusion-distinct.
        These known data test the consumer, not a model discovery or census.
        """
        base = REPRESENTATIONS.alternating_four()
        if not braided:
            base["R"] = {}
        profile = "braided_fusion_category" if braided else "fusion_category"
        permuted = CI.copy_exact(base)
        permuted["cat"] += "-permuted-fusion-basis"
        permuted["F"] = {}
        for key, value in base["F"].items():
            a, b, c, d, e, f, *indices = key.split("|")
            spaces = ((a,b,e), (e,c,d), (b,c,f), (a,f,d))
            indices = [str(3-int(i)) if space == ("3","3","3") else i for i, space in zip(indices, spaces)]
            permuted["F"]["|".join((a,b,c,d,e,f,*indices))] = value
        self.assertNotEqual(permuted["F"], base["F"])
        permuted["R"] = {}
        for key, value in base["R"].items():
            a,b,c,i,j = key.split("|")
            if (a,b,c) == ("3","3","3"):
                i,j = str(3-int(i)), str(3-int(j))
            permuted["R"]["|".join((a,b,c,i,j))] = value
        third = dict(schema="spec@v3", indexing="multiplicity@v2", ring="Z2", cat="rank-distinct",
            labels=["1","s"], unit="1", N=[["1","1","1",1],["1","s","s",1],["s","1","s",1],["s","s","1",1]],
            F={"s|s|s|s|1|1|1|1|1|1":{"rat":[1,1]}},
            R={"s|s|1|1|1":{"rat":[1,1]}} if braided else {}, unrecognised=[], multiplicity_free=True)
        statement = dict(STATEMENT, output_profile=(VERBS.BRAIDED if braided else VERBS.FUSION).PRESENTATION_PROFILE,
            subject="Selected complete matrix comparison controls",
            assumptions=["Known complete A4 and Z2 data in their stated bases"], theorem_dependencies=[])
        source = ("def construct(parameters):\n    k = parameters.get('k', 0)\n"
                  "    return None if k < 0 else " + repr([base, permuted, third]) + "[k % 3]")
        with tempfile.TemporaryDirectory(prefix="method-matrix-comparison-") as tmp:
            worker = WORKER.Worker(tmp, PROGRAM)
            _propose(worker, source, name="matrix-pair", statement=statement)
            run, validations = _run_and_validate(worker, "matrix-pair", [{"n": 2, "k": k} for k in (0,1,2,3,-1)])
            self.assertEqual([v["verification_outcome"] for v in validations], ["PROVED"]*4)
            keys = [c["candidate_record_id"] for c in run["candidates"]]
            originals = {p.relative_to(tmp):p.read_bytes() for p in (Path(tmp)/"verification").rglob("*") if p.is_file()}
            prior_validations = copy.deepcopy(worker.ledger["validations"])
            selection = {"candidate_record_ids": keys, "categorical_profile": profile}
            feedback_request = {"name": "matrix-pair", "selected_partition": selection}
            with patch.object(subprocess, "Popen", side_effect=AssertionError("partition ran algebra")):
                incomplete = _call(worker, "feedback", feedback_request)["selected_partition"]
                self.assertEqual(incomplete["status"], "PAIR_REQUIRED")
                self.assertIsNotNone(incomplete["next_pair"])
                self.assertEqual(incomplete["identical_presentation_groups"], [sorted((keys[0],keys[3]))])
                self.assertEqual(incomplete["terminal_comparison_ordinals"], [])
                for selected in ({}, dict(selection, candidate_record_ids=[]),
                                 dict(selection, candidate_record_ids=keys[:1]*2),
                                 dict(selection, candidate_record_ids=["not-this-version"]),
                                 dict(selection, categorical_profile="ribbon_category"),
                                 dict(selection, categorical_profile=("fusion_category" if braided else "braided_fusion_category"))):
                    _refused(self, worker, "feedback", dict(feedback_request, selected_partition=selected), "invalid_request")
            request = {"candidate_record_ids":keys[:2], "categorical_profile":profile, "seconds":240}
            for params in ({}, {"candidate_record_ids":keys[:1], "seconds":10},
                           {"candidate_record_ids":[keys[0],"unknown"], "seconds":10},
                           *({"candidate_record_ids":keys[:2], "seconds":s} for s in (True, 0, -1, float("nan"), float("inf")))):
                _refused(self, worker, "compare_matrix", {"categorical_profile":profile, **params}, "invalid_request")
            _refused(self, worker, "compare_matrix", {k:v for k,v in request.items() if k != "categorical_profile"}, "invalid_request")
            _refused(self, worker, "compare_matrix", dict(request, categorical_profile="ribbon_category"), "invalid_request")
            with patch.object(CLOSED, "execute_closed_presentation", side_effect=AssertionError("comparison repeated C4")), \
                    patch.object(PAIR, "execute_exact_matrix_presentation_pair", wraps=PAIR.execute_exact_matrix_presentation_pair) as decide:
                equivalent = _call(worker, "compare_matrix", request)
                distinct = _call(worker, "compare_matrix", dict(request, candidate_record_ids=[keys[0],keys[2]]))
            self.assertEqual(decide.call_count, 2)
            for row, expected in ((equivalent,"EQUIVALENT"),(distinct,"DISTINCT")):
                self.assertEqual(row["outcome"], expected, row)
                self.assertFalse(row["global_identity_computed"])
                self.assertFalse(row["novelty_assessed"])
                self.assertEqual(row["stage"], "complete")
                self.assertLessEqual(len(row["artifacts"]), 5)  # never duplicate the complete parent closure
                for field in ("seconds", "cpu_seconds", "native_cpu_seconds"):
                    self.assertGreaterEqual(row[field], 0)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("original read or reflexivity ran algebra")), \
                    patch.object(CLOSED, "_implementation_snapshot", side_effect=AssertionError("current-code lock")):
                opened = VALIDATE.read_matrix_comparison(tmp, equivalent)
                self.assertIn(opened["evidence"]["witness_search_route"],
                              {"DIRECT_EXACT_WITNESS_REPLAY", "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY"})
                self.assertEqual(VALIDATE.read_matrix_comparison(tmp, distinct)["proof_kind"],
                                 "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION")
                same = _call(worker, "compare_matrix", dict(request, candidate_record_ids=[keys[0]]*2))
                self.assertEqual(VALIDATE.read_matrix_comparison(tmp, same)["proof_kind"], "IDENTICAL_COMPLETE_PRESENTATION")
                self.assertEqual(same["artifacts"], {})
                self.assertFalse((Path(tmp)/"matrix-comparisons"/"0003").exists())
                for change in ("endpoint", "verdict", "proof", "profile"):
                    altered = copy.deepcopy(equivalent)
                    if change == "endpoint":
                        altered["endpoints"][1] = {"candidate_record_id":keys[2], "validation_ordinal":3}
                    elif change == "verdict":
                        altered["outcome"] = "DISTINCT"
                    elif change == "proof":
                        altered["record"]["replay"]["sha256"] = "0"*64
                    else:
                        altered["categorical_profile"] = "fusion_category" if braided else "braided_fusion_category"
                    with self.assertRaises(ValueError, msg=change):
                        VALIDATE.read_matrix_comparison(tmp, altered)
                exhausted = _call(worker, "compare_matrix", dict(request, seconds=1e-9))
                self.assertEqual(exhausted["outcome"], "unresolved")
                self.assertEqual(exhausted["reason"], "TimeoutError")
            # A real stalled attestation must stop before the algebra kernel;
            # the worker retains an operational nonresult, not a pair verdict.
            with patch.object(PAIR.RUNTIME.PROCESS, "configured_julia_command", return_value=[
                    sys.executable, "-c", "import time; time.sleep(10)"]) as probe, \
                    patch.object(PAIR, "_matrix_run_kernel", side_effect=AssertionError("kernel after expired probe")) as kernel:
                began = time.monotonic()
                stopped = _call(worker, "compare_matrix", dict(request, seconds=1))
            probe.assert_called_once()
            kernel.assert_not_called()
            self.assertLess(time.monotonic()-began, 3)
            self.assertEqual((stopped["outcome"], stopped["reason"], stopped["stage"]),
                             ("unresolved", "TimeoutExpired", "C7"))
            self.assertIsNone(stopped["record"])
            self.assertEqual(stopped["artifacts"], {})
            self.assertNotIn("kernel_outcome", stopped)
            # A proved C7 result whose certificate stage fails is still not an
            # accepted pair. Retain that exact attempt for a later scoped review.
            with patch.object(PAIR, "replay_matrix_pair_execution", side_effect=TimeoutError("controlled replay timeout")):
                failed = _call(worker, "compare_matrix", dict(request, candidate_record_ids=[keys[0],keys[2]]))
            self.assertEqual((failed["outcome"], failed["kernel_outcome"], failed["stage"]),
                             ("unresolved", "DISTINCT", "certificate_replay"))
            self.assertIsNone(failed["record"])
            self.assertEqual(len(failed["artifacts"]), 3)
            witness = {"target_candidate_record_id": keys[1],
                "target_to_source_labels": {label:label for label in base["labels"]},
                "target_basis_gauge": {"|".join((a,b,c)):
                    [[{"rat":[int(i+j == n-1 if (a,b,c)==("3","3","3") else i==j),1]}
                      for j in range(n)] for i in range(n)] for a,b,c,n in base["N"] if n}}
            supplied = _call(worker, "compare_matrix", dict(request, supplied_witness=witness))
            self.assertEqual(supplied["outcome"], "EQUIVALENT", supplied)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("supplied original read ran algebra")):
                result = VALIDATE.read_matrix_comparison(tmp, supplied)
            self.assertEqual(result["evidence"]["witness_search_route"], "SUPPLIED_EXACT_WITNESS_REPLAY")
            self.assertIsNone(result["evidence"]["based_ring_isomorphism_count"])
            # Reuse the pair owner's semantic forgery controls over these real
            # worker proofs; do not construct another set of complete parents.
            from autotqft.identity.presentation_pair_test import recorded_matrix_controls
            parent_artifacts = {}
            for ordinal in (1,2):
                parent = CLOSED.reopen_closed_execution(Path(tmp)/"verification"/("%04d" % ordinal))
                parent_artifacts.update({key:parent.artifact_bytes(key) for key in parent.artifact_ids})
            parent_artifacts.update({key:(Path(tmp)/path).read_bytes() for key,path in supplied["artifacts"].items()})
            self.assertEqual(recorded_matrix_controls(supplied["record"], parent_artifacts), 19)
            wrong = CI.copy_exact(witness)
            wrong["target_basis_gauge"]["3|3|3"][0] = wrong["target_basis_gauge"]["3|3|3"][1]
            rejected = _call(worker, "compare_matrix", dict(request, supplied_witness=wrong))
            self.assertEqual(rejected["outcome"], "unresolved", rejected)
            self.assertEqual(rejected["kernel_outcome"], "INDETERMINATE")
            self.assertEqual(rejected["supplied_witness"], wrong)
            identical = _call(worker, "compare_matrix", dict(request, candidate_record_ids=[keys[1]]*2, supplied_witness=witness))
            self.assertEqual((identical["outcome"], identical["stage"]), ("unresolved", "parents"))
            feedback = _call(worker, "feedback", {"name":"matrix-pair"})
            self.assertEqual(len(feedback["matrix_comparisons"]), 9)
            self.assertIsNone(feedback["selected_partition"])
            self.assertEqual(feedback["counts"], {"complete_verified_identity_unresolved":4, "invalid_output":1})
            with patch.object(subprocess, "Popen", side_effect=AssertionError("partition ran algebra")), \
                    patch.object(CLOSED, "_implementation_snapshot", side_effect=AssertionError("current-code lock")), \
                    patch.object(BRIDGE, "inspect_retained_result", wraps=BRIDGE.inspect_retained_result) as parent_read:
                complete = _call(worker, "feedback", feedback_request)
            self.assertEqual(parent_read.call_count, 4)  # each candidate/proof join once, not once per edge
            view = complete["selected_partition"]
            self.assertEqual((view["status"], view["selected_member_count"], view["processed_member_count"]),
                             ("COMPLETE", 4, 4))
            self.assertEqual({frozenset(c) for c in view["classes"]},
                             {frozenset((keys[0], keys[1], keys[3])), frozenset((keys[2],))})
            self.assertEqual(len(view["required_pairs"]), 3)  # two C7 edges and one exact-subject equality
            self.assertIsNone(view["next_pair"])
            self.assertEqual(view["terminal_comparison_ordinals"],
                             [r["ordinal"] for r in (equivalent, distinct, same, supplied)])
            self.assertEqual(view["nonterminal_comparison_ordinals"],
                             [r["ordinal"] for r in (exhausted, stopped, failed, rejected, identical)])
            self.assertTrue(view["selected_scope_only"])
            self.assertFalse(view["global_identity_computed"])
            self.assertFalse(view["novelty_assessed"])
            self.assertEqual(complete["counts"], feedback["counts"])
            self.assertEqual(complete["matrix_comparisons"], feedback["matrix_comparisons"])
            self.assertEqual(len(complete["experiments"]), 5)  # duplicates and the failed proposal remain
            permuted_request = dict(feedback_request, selected_partition=dict(selection, candidate_record_ids=keys[::-1]))
            self.assertEqual(_call(worker, "feedback", permuted_request)["selected_partition"], view)
            # A forged redundant pair cannot hide behind the already complete spanning proof.
            bad = copy.deepcopy(worker.ledger["matrix_comparisons"][supplied["ordinal"] - 1])
            bad["ordinal"] = len(worker.ledger["matrix_comparisons"]) + 1
            bad["record"]["replay"]["sha256"] = "0"*64
            worker.ledger["matrix_comparisons"].append(bad)
            try:
                _refused(self, worker, "feedback", feedback_request, "invalid_request")
            finally:
                worker.ledger["matrix_comparisons"].pop()
                worker.checkpoint()
            # Even a singleton with no pair needs its complete original proof.
            worker.ledger["validations"][3]["verification_receipt_id"] = "changed"
            try:
                _refused(self, worker, "feedback", dict(feedback_request, selected_partition=dict(
                    selection, candidate_record_ids=[keys[3]])), "invalid_request")
            finally:
                worker.ledger["validations"] = copy.deepcopy(prior_validations)
                worker.checkpoint()
            self.assertEqual(worker.ledger["validations"], prior_validations)
            self.assertEqual({p.relative_to(tmp):p.read_bytes() for p in (Path(tmp)/"verification").rglob("*") if p.is_file()}, originals)

    def test_general_scalar_profile_uses_existing_terminal_and_qualification(self):
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.BRAIDED.PRESENTATION_PROFILE, max_rank=24)
            _propose(worker, SOURCE_OK, statement=statement)
            # No second expected-coordinate universe is built on successful intake.
            with patch.object(VERBS.SPEC, "coordinate_universe", side_effect=AssertionError("duplicate preflight")):
                run, validations = _run_and_validate(worker, "cyclic-pointed", [{"n": 2}])
            self.assertEqual(len(run["candidates"]), 1)
            self.assertEqual(validations[0]["outcome"], "verifier_positive_identity_terminal")
            qualified = _call(worker, "qualify_method", {"name": "cyclic-pointed"})
            self.assertEqual(qualified["domain"]["output_profile"], VERBS.BRAIDED.PRESENTATION_PROFILE)

    def test_natural_loop_qualification_and_scoped_reuse_on_a_fresh_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "develop"
            worker = WORKER.Worker(first, PROGRAM)
            proposed = _propose(worker, SOURCE_OK)
            self.assertEqual(proposed["version"], 1)
            self.assertFalse(proposed["executed"] or proposed["validated"])
            self.assertEqual(proposed["origin"]["firewall_class"], "source_blind")
            self.assertFalse(proposed["origin"]["external_records_supplied"])
            self.assertTrue((first / "method-experiments" / "cyclic-pointed" / "v0001" / "method.py.txt").is_file())
            run, validations = _run_and_validate(worker, "cyclic-pointed", [{"n": 2, "k": 1}, {"n": 3, "k": 1}])
            self.assertEqual([e["classification"] for e in run["experiments"]], ["candidate_written"] * 2)
            self.assertEqual(run["slots_charged"], 2)
            self.assertEqual(len(run["candidates"]), 2)
            self.assertTrue(all(c["ruleset"] == "dsh-generated-method@v1:cyclic-pointed@v1" for c in run["candidates"]))
            self.assertEqual([v["outcome"] for v in validations], ["verifier_positive_identity_terminal"] * 2)
            self.assertNotEqual(validations[0]["identity"]["id"], validations[1]["identity"]["id"])
            feedback = _call(worker, "feedback", {"name": "cyclic-pointed"})
            self.assertEqual(feedback["counts"], {"terminal_complete_verified_identity": 2})
            self.assertFalse(feedback["qualified"])
            qualified = _call(worker, "qualify_method", {"name": "cyclic-pointed"})
            self.assertEqual(qualified["scope"], "experimental")
            self.assertEqual(len(qualified["qualified_inputs"]), 2)
            self.assertEqual(qualified["limitations"], [])
            self.assertEqual(qualified["source_sha256"], proposed["source_sha256"])
            self.assertEqual(qualified["program_sha256"], proposed["program_sha256"])
            _refused(self, worker, "qualify_method", {"name": "cyclic-pointed"}, "invalid_request")
            worker.checkpoint()
            ledger = json.loads((first / "worker" / "ledger.json").read_text())
            self.assertEqual(len(ledger["method_development"]["qualifications"]), 1)
            self.assertEqual(ledger["candidates"][0]["program"], PROGRAM)
            # The retained roots are ordinary evidence of the evidence owner.
            for validation in validations:
                self.assertEqual(BRIDGE.reopen(first / validation["retained_root"])["disposition"], "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
            _propose(worker, SOURCE_OK, name="other-cyclic")
            _run_and_validate(worker, "other-cyclic", [{"n": 2}])
            _call(worker, "qualify_method", {"name": "other-cyclic"})
            # A run never reuses its own root, even when it is named.
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.fspath(first)}):
                own = _call(worker, "list_methods", {})
                self.assertEqual(own["qualified_methods"], [])
                self.assertEqual([r["method_root"] for r in own["excluded_method_roots"]], ["develop"])
                _refused(self, worker, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1, "slots": 1, "parameters": [{"n": 3, "k": 2}]}, "invalid_request")

            # A second session sees nothing without an authorized method root.
            second = Path(tmp) / "reuse"
            alone = WORKER.Worker(second, PROGRAM)
            self.assertEqual(_call(alone, "list_methods", {})["qualified_methods"], [])
            _refused(self, alone, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1, "slots": 1, "parameters": [{"n": 3, "k": 2}]}, "invalid_request")

            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.fspath(first)}):
                reuser = WORKER.Worker(second, PROGRAM)
                with patch.object(VERBS, "_program_text", side_effect=AssertionError("listing consulted the current driver")):
                    listed = _call(reuser, "list_methods", {})["qualified_methods"]
                self.assertEqual([(m["name"], m["version"], m["available"]) for m in listed],
                                 [("cyclic-pointed", 1, True), ("other-cyclic", 1, True)])
                self.assertTrue(listed[0]["evidence_reopened_by_evidence_owner"])
                self.assertFalse(any(key.startswith("_") for key in listed[0]))
                # Inputs equal to a qualified input are refused before execution: reuse means fresh inputs.
                reason = _refused(self, reuser, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1,
                                                                  "slots": 2, "parameters": [{"n": 3, "k": 2}, {"n": 2, "k": 1}]}, "invalid_request")
                self.assertIn("not fresh", reason)
                self.assertEqual(reuser.ledger["candidates"], [])
                with patch.object(VERBS, "_check_root_version", wraps=VERBS._check_root_version) as checks, \
                        patch.object(VERBS, "_program_text", side_effect=AssertionError("reuse consulted the current driver")), \
                        patch.object(BRIDGE, "reopen", side_effect=AssertionError("duplicate complete evidence read")):
                    applied = _call(reuser, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1,
                                                              "slots": 1, "parameters": [{"n": 3, "k": 2}]})
                self.assertEqual([(c.args[1].name, c.args[2].name) for c in checks.call_args_list],
                                 [("cyclic-pointed", "v0001")])
                self.assertEqual(applied["fresh_inputs"], 1)
                self.assertEqual(applied["slots_charged"], 1)
                self.assertEqual(applied["experiments"][0]["classification"], "candidate_written")
                self.assertEqual(applied["candidates"][0]["ruleset"], "dsh-reused-generated-method@v1:cyclic-pointed@v1")
                # The same fresh input is not applied twice in one session.
                _refused(self, reuser, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1,
                                                         "slots": 1, "parameters": [{"n": 3, "k": 2}]}, "invalid_request")
                reused = _call(reuser, "validate", {"candidate_record_id": applied["candidates"][0]["candidate_record_id"]})
                self.assertEqual(reused["outcome"], "verifier_positive_identity_terminal")
                inspected = BRIDGE.inspect_retained_result(second / reused["retained_root"], BRIDGE.reopen(second / reused["retained_root"]))
                parameter = json.loads(inspected["source_parameter_raw"])
                self.assertEqual(parameter["body"]["method"]["origin"], "reused-generated-method")
                self.assertEqual(parameter["body"]["method"]["version_id"], listed[0]["version_id"])
                self.assertEqual(json.loads(inspected["complete_spec_raw"])["labels"], ["0", "1", "2"])
                reuse_dir = second / "method-experiments" / "reused" / "develop" / "cyclic-pointed" / "v0001"
                reuse_record = json.loads((reuse_dir / "REUSE.json").read_text())
                self.assertEqual(reuse_record["method_root"], "develop")
                self.assertNotIn(os.fspath(first), json.dumps(reuse_record))
                self.assertEqual((reuse_dir / "program.py.txt").read_bytes(), (first / "method-experiments" / "cyclic-pointed" / "v0001" / "program.py.txt").read_bytes())
                # Feedback addresses the reused experiments through the method root.
                reuse_feedback = _call(reuser, "feedback", {"name": "cyclic-pointed", "version": 1, "method_root": "develop"})
                self.assertEqual(reuse_feedback["counts"], {"terminal_complete_verified_identity": 1})
                self.assertEqual(reuse_feedback["reuse_of"], "develop:cyclic-pointed@v1")
                # Inputs outside the qualified domain are refused before execution.
                out = _call(reuser, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1,
                                                      "slots": 1, "parameters": [{"n": 7}]})
                self.assertEqual(out["experiments"][0]["classification"], "unsupported_input")
                self.assertEqual(out["candidates"], [])
                # A tampered method root is unavailable: no trust in unchanged-looking bytes.
                version_dir = first / "method-experiments" / "cyclic-pointed" / "v0001"
                source = version_dir / "method.py.txt"
                original = source.read_bytes()
                try:
                    source.write_bytes(original + b"\n# edited after qualification\n")
                    tampered = _call(reuser, "list_methods", {})["qualified_methods"]
                    self.assertFalse(tampered[0]["available"])
                    _refused(self, reuser, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1,
                                                             "slots": 1, "parameters": [{"n": 2, "k": 3}]}, "invalid_request")
                finally:
                    source.write_bytes(original)
                # Replacement source with consistently recomputed digests and records
                # is still unavailable: the retained evidence binds the original version.
                kept = {name: (version_dir / name).read_bytes() for name in ("method.py.txt", "program.py.txt", "VERSION.json", "QUALIFICATION.json")}
                kept_ledger = (first / "worker" / "ledger.json").read_bytes()
                # Also replace only the full program while keeping the source
                # unchanged. Rebind its version ID and every outer ledger too:
                # the original complete candidate proof must defeat both swaps.
                for source_replacement, program_replacement in (
                        (SOURCE_MIXED.encode("utf-8"), None),
                        (kept["method.py.txt"], VERBS._program_text(SOURCE_MIXED.encode("utf-8")))):
                    try:
                        self._replace_source_consistently(first, "cyclic-pointed", 1,
                            source_replacement, program=program_replacement)
                        swapped = _call(reuser, "list_methods", {})["qualified_methods"][0]
                        self.assertFalse(swapped["available"])
                        self.assertIn("bound", swapped["reason"])
                    finally:
                        for name, raw in kept.items():
                            (version_dir / name).write_bytes(raw)
                        (first / "worker" / "ledger.json").write_bytes(kept_ledger)
                # Damaged retained evidence likewise withdraws availability.
                leaf = first / validations[0]["retained_root"] / BRIDGE._SPEC_FILE
                original = leaf.read_bytes()
                try:
                    leaf.write_bytes(original + b" ")
                    self.assertFalse(_call(reuser, "list_methods", {})["qualified_methods"][0]["available"])
                finally:
                    leaf.write_bytes(original)
                self.assertTrue(_call(reuser, "list_methods", {})["qualified_methods"][0]["available"])

    @staticmethod
    def _replace_source_consistently(root, name, version, new_source, *, program=None):
        """Rewrite one version's source, program, records and ledger digests as a tamperer with root access could."""
        version_dir = root / "method-experiments" / name / ("v%04d" % version)
        record = json.loads((version_dir / "VERSION.json").read_text())
        statement = json.loads((version_dir / "STATEMENT.json").read_text())
        if program is None:
            program = VERBS._program_text(new_source)
        digests = {"source_sha256": VERBS._sha256(new_source), "program_sha256": VERBS._sha256(program),
                   "version_id": VERBS._version_id(name, version, statement, new_source, record["kit_sha256"],
                                                    VERBS._sha256(program))}
        (version_dir / "method.py.txt").write_bytes(new_source)
        (version_dir / "program.py.txt").write_bytes(program)
        for file in ("VERSION.json", "QUALIFICATION.json"):
            document = json.loads((version_dir / file).read_text())
            document.update(digests)
            (version_dir / file).write_text(json.dumps(document, sort_keys=True, indent=1))
        ledger = json.loads((root / "worker" / "ledger.json").read_text())
        for row in ledger["method_development"]["versions"] + ledger["method_development"]["qualifications"]:
            if row["name"] == name and row["version"] == version:
                row.update(digests)
        (root / "worker" / "ledger.json").write_text(json.dumps(ledger, sort_keys=True, indent=1))

    def test_controlled_failure_injection_reaches_the_proposer_and_the_revision_qualifies(self):
        """Labelled control: an injected wrong associator, not natural research evidence."""
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "injected", PROGRAM)
            _propose(worker, SOURCE_WRONG_ASSOCIATOR)
            run, validations = _run_and_validate(worker, "cyclic-pointed", [{"n": 2, "k": 1}])
            self.assertEqual(run["experiments"][0]["classification"], "candidate_written")
            self.assertEqual(validations[0]["outcome"], "verifier_rejection")
            self.assertEqual(validations[0]["stage_reached"], "verification")
            self.assertEqual(validations[0]["verification_outcome"], "DISPROVED")
            self.assertFalse(validations[0]["verification_proved"])
            proof_root = worker.run_root / validations[0]["complete_verification_root"]
            original = {p.name: p.read_bytes() for p in proof_root.iterdir()}
            execution = VERBS.CLOSED.reopen_closed_execution(proof_root)
            self.assertEqual(execution.receipt["receipt_id"], validations[0]["verification_receipt_id"])
            self.assertEqual(execution.receipt["body"]["outcome"], "DISPROVED")
            with patch.object(VERBS.CLOSED, "execute_closed_presentation",
                              side_effect=AssertionError("feedback recomputed the category")), \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("feedback started a process")):
                feedback = _call(worker, "feedback", {"name": "cyclic-pointed"})
            self.assertEqual({p.name: p.read_bytes() for p in proof_root.iterdir()}, original)
            row = feedback["experiments"][0]
            self.assertEqual(row["outcome_class"], "mathematical_counterexample")
            self.assertEqual(feedback["counts"], {"mathematical_counterexample": 1})
            diagnosis = row["diagnosis"]
            self.assertTrue(diagnosis["diagnostic_only"])
            self.assertFalse(diagnosis["evidence"])
            self.assertEqual(diagnosis["status"], "diagnosed")
            self.assertEqual(diagnosis["outcome"], "DISPROVED")
            self.assertEqual(diagnosis["fusion"]["outcome"], "PROVED")
            self.assertEqual(diagnosis["braided"]["outcome"], "DISPROVED")
            self.assertIn("residue", diagnosis["first_failure"])
            self.assertGreaterEqual(diagnosis["cpu_seconds"], 0.0)
            _call(worker, "feedback", {"name": "cyclic-pointed"})
            self.assertEqual(len(worker.ledger["method_development"]["diagnoses"]), 1)
            for failure in (OSError("controlled evidence write failure"), None):
                with patch.object(VERBS.CLOSED, "persist_closed_execution", side_effect=failure):
                    stopped = _call(worker, "validate", {
                        "candidate_record_id": run["candidates"][0]["candidate_record_id"]})
                self.assertEqual(stopped["outcome"], "unresolved")
                self.assertIsNone(stopped["verification_outcome"])
                self.assertIsNone(stopped["complete_verification_root"])
            # A real retained negative for rank two cannot refute rank three.
            other = _call(worker, "run_method", {"name": "cyclic-pointed", "slots": 1,
                                                 "parameters": [{"n": 3, "k": 1}]})
            with patch.object(VERBS.CLOSED, "execute_closed_presentation", return_value=execution):
                unbound = _call(worker, "validate", {
                    "candidate_record_id": other["candidates"][0]["candidate_record_id"]})
            self.assertEqual(unbound["outcome"], "unresolved")
            self.assertIsNone(unbound["verification_outcome"])
            self.assertIsNone(unbound["complete_verification_root"])
            self.assertEqual(_call(worker, "feedback", {"name": "cyclic-pointed"})["counts"],
                             {"mathematical_counterexample": 1, "unresolved": 1})
            self.assertEqual({p.name: p.read_bytes() for p in proof_root.iterdir()}, original)
            reason = _refused(self, worker, "qualify_method", {"name": "cyclic-pointed"}, "invalid_request")
            self.assertIn("counterexample", reason)
            _refused(self, worker, "revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_OK, "rationale": "fix", "addresses": ["v0009/0001"]}, "invalid_request")
            revised = _call(worker, "revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_OK,
                                                       "rationale": "the hexagon residue at (x,x,x,x,1,1) shows the associator sign is incompatible with a trivial braiding; use the bicharacter braiding",
                                                       "addresses": ["v0001/0001"]})
            self.assertEqual(revised["version"], 2)
            self.assertEqual(revised["predecessor"], 1)
            run, validations = _run_and_validate(worker, "cyclic-pointed", [{"n": 2, "k": 1}])
            self.assertEqual(validations[0]["outcome"], "verifier_positive_identity_terminal")
            qualified = _call(worker, "qualify_method", {"name": "cyclic-pointed"})
            self.assertEqual(qualified["version"], 2)
            version_dir = Path(tmp) / "injected" / "method-experiments" / "cyclic-pointed"
            self.assertTrue((version_dir / "v0001" / "experiments" / "0001" / "diagnosis.json").is_file())
            self.assertFalse((version_dir / "v0001" / "QUALIFICATION.json").exists())
            self.assertTrue((version_dir / "v0002" / "QUALIFICATION.json").is_file())
            # Version 1 stays readable and unchanged: history is not rewritten by the revision.
            self.assertEqual(json.loads((version_dir / "v0001" / "VERSION.json").read_text())["version"], 1)
            self.assertIn("addresses", json.loads((version_dir / "v0002" / "VERSION.json").read_text()))

    def test_a_later_pentagon_counterexample_revokes_a_qualification(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "develop"
            worker = WORKER.Worker(first, PROGRAM)
            _propose(worker, SOURCE_MIXED, name="mixed")
            _run, validations = _run_and_validate(worker, "mixed", [{"n": 2, "k": 1}])
            self.assertEqual(validations[0]["outcome"], "verifier_positive_identity_terminal")
            qualified = _call(worker, "qualify_method", {"name": "mixed"})
            self.assertEqual(qualified["experiments_at_qualification"], 1)
            # The same exact version keeps experimenting; n = 3 is an in-domain counterexample.
            run, validations = _run_and_validate(worker, "mixed", [{"n": 3, "k": 1}])
            self.assertEqual(run["revoked_qualifications"], [])  # not yet validated
            self.assertEqual(validations[0]["outcome"], "verifier_rejection")
            # The program's validate verb reconciles at once: the qualification is
            # revoked in the request that recorded the counterexample.
            self.assertEqual([r["version"] for r in validations[0]["revoked_qualifications"]], [1])
            record_path = first / "method-experiments" / "mixed" / "v0001" / "QUALIFICATION.json"
            self.assertIn("revoked", json.loads(record_path.read_text()))
            second = Path(tmp) / "reuse"
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.fspath(first)}):
                listed = _call(WORKER.Worker(second, PROGRAM), "list_methods", {})["qualified_methods"]
                self.assertEqual([(m["version"], m["available"]) for m in listed], [(1, False)])
                self.assertIn("revoked", listed[0]["reason"])
            # A stale record (no revocation on disk) carries no availability either:
            # the reader recomputes the rule from the worker ledger's validations.
            ledger_path = first / "worker" / "ledger.json"
            kept_record, kept_ledger = record_path.read_bytes(), ledger_path.read_bytes()
            try:
                stale = json.loads(kept_record)
                del stale["revoked"]
                record_path.write_text(json.dumps(stale, sort_keys=True, indent=1))
                ledger = json.loads(kept_ledger)
                ledger["method_development"]["revocations"] = []
                ledger_path.write_text(json.dumps(ledger, sort_keys=True, indent=1))
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.fspath(first)}):
                    listed = _call(WORKER.Worker(second, PROGRAM), "list_methods", {})["qualified_methods"]
                    self.assertFalse(listed[0]["available"])
                    self.assertIn("counterexample", listed[0]["reason"])
            finally:
                record_path.write_bytes(kept_record)
                ledger_path.write_bytes(kept_ledger)
            feedback = _call(worker, "feedback", {"name": "mixed"})
            self.assertFalse(feedback["qualified"])
            self.assertTrue(feedback["revoked"])
            self.assertEqual(feedback["counts"], {"terminal_complete_verified_identity": 1, "mathematical_counterexample": 1})
            diagnosis = feedback["experiments"][1]["diagnosis"]
            self.assertEqual(diagnosis["fusion"]["outcome"], "DISPROVED")
            self.assertIn("residue", diagnosis["first_failure"])
            record = json.loads((first / "method-experiments" / "mixed" / "v0001" / "QUALIFICATION.json").read_text())
            self.assertIn("revoked", record)
            self.assertTrue(any("counterexample" in b for b in record["revoked"]["blockers"]))
            self.assertEqual(worker.ledger["method_development"]["revocations"][0]["version"], 1)
            self.assertEqual(json.loads((first / "worker" / "ledger.json").read_text())["method_development"]["methods"][0]["revoked_versions"], [1])
            reason = _refused(self, worker, "qualify_method", {"name": "mixed"}, "invalid_request")
            self.assertIn("revoked", reason)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.fspath(first)}):
                reuser = WORKER.Worker(second, PROGRAM)
                self.assertFalse(_call(reuser, "list_methods", {})["qualified_methods"][0]["available"])
                _refused(self, reuser, "apply_method", {"method_root": "develop", "name": "mixed", "version": 1, "slots": 1, "parameters": [{"n": 2, "k": 2}]}, "invalid_request")
            # A narrowed revision qualifies separately; version 1 stays revoked history.
            narrowed = json.loads(json.dumps(STATEMENT))
            narrowed["input_domain"]["parameter_schema"]["properties"]["n"]["maximum"] = 2
            revised = _call(worker, "revise_method", {"name": "mixed", "statement": narrowed, "rationale": "n = 3 fails the pentagon; narrow the domain", "addresses": ["v0001/0002"]})
            _run, validations = _run_and_validate(worker, "mixed", [{"n": 2, "k": 3}], version=revised["version"])
            self.assertEqual(validations[0]["outcome"], "verifier_positive_identity_terminal")
            self.assertEqual(_call(worker, "qualify_method", {"name": "mixed"})["version"], 2)
            listed = _call(worker, "list_methods", {})["this_run"][0]
            self.assertEqual((listed["qualified_versions"], listed["revoked_versions"]), ([2], [1]))

    def test_free_exploration_validates_a_method_candidate_only_through_its_own_verb(self):
        """Another program's validate verb cannot bypass this program's reconciliation."""
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "union", "free-exploration")
            _propose(worker, SOURCE_MIXED, name="mixed")
            run = _call(worker, "run_method", {"name": "mixed", "slots": 2, "parameters": [{"n": 2, "k": 1}, {"n": 3, "k": 1}]})
            first, second = (c["candidate_record_id"] for c in run["candidates"])
            with self.assertRaises(WORKER.WorkerRefused) as caught:
                worker.dispatch("finite-symmetry.validate", {"candidate_record_id": second})
            self.assertIn("method-development", caught.exception.reason)
            self.assertEqual(worker.ledger["validations"], [])
            self.assertEqual(_call(worker, "validate", {"candidate_record_id": first})["outcome"], "verifier_positive_identity_terminal")
            _call(worker, "qualify_method", {"name": "mixed"})
            rejected = _call(worker, "validate", {"candidate_record_id": second})
            self.assertEqual(rejected["outcome"], "verifier_rejection")
            self.assertEqual([r["version"] for r in rejected["revoked_qualifications"]], [1])

    def test_typed_nonresults_never_become_candidates_or_verdicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "controls", PROGRAM)
            _propose(worker, SOURCE_INCOMPLETE, name="incomplete")
            run = _call(worker, "run_method", {"name": "incomplete", "slots": 1, "parameters": [{"n": 2}]})
            row = run["experiments"][0]
            self.assertEqual(row["classification"], "invalid_output")
            self.assertEqual(row["coordinate_diagnostics"]["F"]["missing_count"], 1)
            self.assertEqual(row["coordinate_diagnostics"]["R"]["missing_count"], 1)
            self.assertEqual(run["candidates"], [])
            self.assertEqual(run["slots_charged"], 1)
            _propose(worker, SOURCE_NULL, name="null")
            row = _call(worker, "run_method", {"name": "null", "slots": 1, "parameters": [{"n": 2}]})["experiments"][0]
            self.assertEqual(row["classification"], "invalid_output")
            self.assertIn("null", row["reason"])
            _propose(worker, SOURCE_RAISES, name="broken")
            row = _call(worker, "run_method", {"name": "broken", "slots": 1, "parameters": [{"n": 2}]})["experiments"][0]
            self.assertEqual(row["classification"], "implementation_failure")
            self.assertIn("KeyError", row["reason"])
            self.assertIn("method.py", row["reason"])
            self.assertNotIn(os.path.expanduser("~"), row["reason"])
            self.assertNotIn(os.path.expanduser("~"), (Path(tmp) / "controls" / row["path"] / "stderr.txt").read_text())
            row = _call(worker, "run_method", {"name": "broken", "slots": 1, "parameters": [{"n": 9}]})["experiments"][0]
            self.assertEqual(row["classification"], "unsupported_input")
            self.assertIsNone(row["exit_code"])
            _propose(worker, SOURCE_LOOPS, name="looping")
            row = _call(worker, "run_method", {"name": "looping", "slots": 1, "parameters": [{"n": 2}], "seconds": 2})["experiments"][0]
            self.assertEqual(row["classification"], "resource_stop")
            self.assertGreaterEqual(row["seconds"], 2)
            small = json.loads(json.dumps(STATEMENT))
            small["max_rank"] = 2
            _propose(worker, SOURCE_OK, name="narrow", statement=small)
            row = _call(worker, "run_method", {"name": "narrow", "slots": 1, "parameters": [{"n": 3}]})["experiments"][0]
            self.assertEqual(row["classification"], "unsupported_output")
            feedback = _call(worker, "feedback", {"name": "narrow"})
            self.assertEqual(feedback["counts"], {"unsupported_output": 1})
            # Exact-literal bounds are checked before any algebra runs on the output.
            _propose(worker, SOURCE_BIG_LITERAL, name="big")
            row = _call(worker, "run_method", {"name": "big", "slots": 1, "parameters": [{"n": 2}]})["experiments"][0]
            self.assertEqual(row["classification"], "invalid_output")
            self.assertIn("degree", row["reason"])
            # A presentation carrying a local path never becomes a candidate.
            wide = _statement_with_schema({"type": "object"})
            _propose(worker, SOURCE_NAMED_CAT, name="named", statement=wide)
            row = _call(worker, "run_method", {"name": "named", "slots": 1, "parameters": [{"n": 2, "cat": os.path.expanduser("~") + "/x"}]})["experiments"][0]
            self.assertEqual(row["classification"], "invalid_output")
            self.assertIn("local filesystem path", row["reason"])
            self.assertFalse((Path(tmp) / "controls" / row["path"] / "spec.json").exists())
            self.assertNotIn(os.path.expanduser("~"), json.dumps(worker.ledger["method_development"]["experiments"][-1]["reason"]))
            # Both fields share intake privacy, byte and exact-literal bounds;
            # malformed auxiliary data cannot bypass these via a valid spec.
            aux_worker = WORKER.Worker(Path(tmp) / "auxiliary", PROGRAM)
            _propose(aux_worker, "def construct(p):\n    return {'spec': {}, 'splitting_basis': p['basis']}",
                     name="auxiliary", statement=wide)
            for basis, reason in (([], "objects"), ({"path": os.path.expanduser("~") + "/x"}, "local filesystem path")):
                result = _call(aux_worker, "run_method", {"name": "auxiliary", "slots": 1, "parameters": [{"basis": basis}]})
                row, = result["experiments"]
                self.assertEqual(row["classification"], "invalid_output")
                self.assertIn(reason, row["reason"])
                self.assertEqual(result["candidates"], [])
                self.assertFalse((aux_worker.run_root / row["path"] / "spec.json").exists())
            # Ordinary source with a dataclass and future annotations executes.
            _propose(worker, SOURCE_DATACLASS, name="dataclass")
            row = _call(worker, "run_method", {"name": "dataclass", "slots": 1, "parameters": [{"n": 2}]})["experiments"][0]
            self.assertEqual(row["classification"], "candidate_written", row.get("reason"))
            worker.ledger["candidates"].clear()
            # An unavailable backend is the typed nonresult execution_unavailable, a limitation.
            with patch.object(CONFINED, "isolated_python", lambda *a, **k: ({"status": "unavailable", "reason": "no backend here"}, {})):
                row = _call(worker, "run_method", {"name": "narrow", "slots": 1, "parameters": [{"n": 2}]})["experiments"][0]
            self.assertEqual(row["classification"], "execution_unavailable")
            self.assertEqual(row["reason"], "no backend here")
            # The worker's own failure to ingest an output is retained as ingestion_failure.
            with patch.object(VERBS.PRESENTED, "build_parameter", side_effect=RuntimeError("ingestion broke")):
                row = _call(worker, "run_method", {"name": "narrow", "slots": 1, "parameters": [{"n": 2}]})["experiments"][0]
            self.assertEqual(row["classification"], "ingestion_failure")
            self.assertIn("RuntimeError", row["reason"])
            self.assertTrue((Path(tmp) / "controls" / row["path"] / "result.json").is_file())
            self.assertEqual(worker.ledger["candidates"], [])
            # An empty method_root means a method of this run (models fill optional fields).
            self.assertEqual(_call(worker, "feedback", {"name": "narrow", "method_root": ""})["reuse_of"], None)
            self.assertIn("omit method_root", _refused(self, worker, "feedback", {"name": "narrow", "version": 1, "method_root": "x"}, "invalid_request"))
            self.assertEqual(worker.ledger["validations"], [])
            for name in ("incomplete", "null", "broken", "looping", "narrow", "big", "named"):
                _refused(self, worker, "qualify_method", {"name": name}, "invalid_request")
            self.assertIn("ingestion_failure", _refused(self, worker, "qualify_method", {"name": "narrow"}, "invalid_request"))
            experiments = sorted(p.name for p in (Path(tmp) / "controls" / "method-experiments" / "narrow" / "v0001" / "experiments").iterdir())
            self.assertEqual(experiments, ["0001", "0002", "0003"])

    def test_exhausted_budgets_and_explicit_conclusions(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"AUTOTQFT_METHOD_MAX_VERSIONS": "2"}):
            worker = WORKER.Worker(Path(tmp) / "budget", PROGRAM)
            _propose(worker, SOURCE_RAISES)
            # Every admitted experiment counts toward the per-version budget, whatever its class.
            out = _call(worker, "run_method", {"name": "cyclic-pointed", "slots": VERBS.MAX_EXPERIMENTS_PER_VERSION,
                                               "parameters": [{"n": 9}] * VERBS.MAX_EXPERIMENTS_PER_VERSION})
            self.assertEqual(out["slots_charged"], VERBS.MAX_EXPERIMENTS_PER_VERSION)
            self.assertTrue(all(e["classification"] == "unsupported_input" for e in out["experiments"]))
            reason = _refused(self, worker, "run_method", {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]}, "budget_exhausted")
            self.assertIn("experiments", reason)
            _call(worker, "revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_INCOMPLETE, "rationale": "try again"})
            reason = _refused(self, worker, "revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_OK, "rationale": "third"}, "budget_exhausted")
            self.assertIn("conclude", reason)
            concluded = _call(worker, "conclude_method", {"name": "cyclic-pointed", "outcome": "unresolved",
                                                           "rationale": "two versions failed to execute; the question stays open"})
            self.assertEqual(concluded["outcome"], "unresolved")
            self.assertEqual(concluded["at_version"], 2)
            for verb, params in (("run_method", {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]}),
                                 ("revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_OK, "rationale": "r"}),
                                 ("qualify_method", {"name": "cyclic-pointed"}),
                                 ("conclude_method", {"name": "cyclic-pointed", "outcome": "withdrawn", "rationale": "r"})):
                _refused(self, worker, verb, params, "invalid_request")
            listed = _call(worker, "list_methods", {})["this_run"][0]
            self.assertEqual(listed["concluded"]["outcome"], "unresolved")
            ledger = json.loads((worker.run_root / "worker" / "ledger.json").read_text())
            self.assertEqual(ledger["method_development"]["conclusions"][0]["outcome"], "unresolved")
            self.assertEqual((worker.run_root / "method-experiments" / "cyclic-pointed" / "CONCLUSION.md").read_text(),
                             "two versions failed to execute; the question stays open")
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_MAX_VERSIONS": "abc"}):
                _refused(self, worker, "describe", {}, "invalid_request")


@unittest.skipUnless(CONFINED_AVAILABLE, "the confined execution backend is unavailable on this platform")
class MethodDevelopmentConfinementTest(unittest.TestCase):
    """The confinement itself: only the real backend can show these."""

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_DEPOT_PATH'),
                         'Selected native runtime is required.')
    def test_native_exact_codec_reuses_selected_sources_without_host_writes(self):
        # A research constructor needs exact IO, not the verifier or a package
        # manager. Keep the same confined permissions; no scratch-write grant
        # should be necessary just to read and serialize algebraic numbers.
        root = Path(__file__).resolve().parents[3] / 'jl' / 'src'
        files = {name: (root / name).read_bytes() for name in ('SpecIO.jl', 'Exact.jl')}
        source = b'''include("SpecIO.jl")
using .SpecIO, Nemo
import JSON
E=SpecIO.Exact; q=E.QQb
values=[q(0),q(-1),q(2)/3,sqrt(q(2)),sqrt(q(2)+sqrt(q(2))),
        E.qqbar_from_root_index(BigInt[-1,-1,big(10)^30],E.EXACT_ROOT_ORDER,1),
        E.qqbar_from_root_index(BigInt[-1,-1,big(10)^30],E.EXACT_ROOT_ORDER,2)]
for n in (3,4,8,16)
    z=E.standard_primitive_root(n)
    append!(values,[z^k for k in 0:n-1])
end
encoded=[E.serialize_qqbar(v) for v in values]
@assert all(SpecIO.rebuild_exact(v)==x for (v,x) in zip(encoded,values))
@assert E.qqbar_from([1,0,1],0.0,1.0)==Nemo.root_of_unity(q,4)
rejected=0
for operation in (() -> E.qqbar_from([1,0,1],3.0,0.0),
                  () -> E.qqbar_from([0,-1,10_000_000_000_000],0.0,0.0),
                  () -> E.qqbar_from_root_index([-1,0,1],E.EXACT_ROOT_ORDER,1),
                  () -> E.qqbar_from_root_index([1,0,1],E.EXACT_ROOT_ORDER,true))
    try
        operation()
    catch error
        error isa E.ExactInputError || rethrow()
        global rejected+=1
    end
end
@assert rejected==4
open(joinpath(ENV["RESEARCH_OUTPUT"],"codec.json"),"w") do io
    JSON.print(io,Dict("roundtrips"=>length(values),"rejected"=>rejected))
end
'''
        result, emitted = VERBS.JULIA.isolated_julia(
            source, files, ['codec.json'], seconds=120, memory_bytes=4*1024**3)
        self.assertEqual(result['status'], 'completed',
                         (result, emitted.get('stderr.txt', b'').decode(errors='replace')))
        self.assertEqual(json.loads(emitted['output-codec.json']),
                         {'roundtrips': 38, 'rejected': 4})

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_DEPOT_PATH'),
                         'Selected native runtime is required.')
    def test_native_source_has_no_host_write_read_network_or_child_authority(self):
        source = '''using Sockets
function construct(p)
    @assert !haskey(ENV,"AUTOTQFT_FAKE_CREDENTIAL")
    @assert !haskey(ENV,"AUTOTQFT_METHOD_EXECUTION")
    @assert !haskey(ENV,"JULIA_VERIFY_PROJECT")
    denied = String[]
    for (name, action) in [("read", ()->read(p["outside"],String)),
                            ("write", ()->write(p["outside"],"changed")),
                            ("network", ()->connect(ip"127.0.0.1",1)),
                            ("process", ()->run(`/usr/bin/true`))]
        try
            action()
        catch
            push!(denied,name)
        end
    end
    @assert denied == ["read","write","network","process"]
    @assert ccall(:kill,Cint,(Cint,Cint),ccall(:getppid,Cint,()),0) == -1
    JSON.print(stdout,denied)
    return Dict()
end
'''
        grant = {'backends':['julia'],'seconds':30,'memory_bytes':2*1024**3,'output_bytes':1024**2}
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
                'AUTOTQFT_METHOD_EXECUTION':json.dumps(grant),
                'AUTOTQFT_FAKE_CREDENTIAL': 'NOT_A_SECRET',
        }):
            private = Path(tmp)/'private.txt'
            private.write_text('unchanged canary')
            worker = WORKER.Worker(Path(tmp)/'run', PROGRAM)
            _call(worker, 'propose_method', {'name':'probe','statement':_statement_with_schema({'type':'object'}),
                'julia_source':source,'rationale':'Native execution authority control, no science.'})
            run = _call(worker, 'run_method', {'name':'probe','slots':1,'parameters':[{'outside':str(private)}]})
            self.assertEqual(run['experiments'][0]['classification'], 'invalid_output', run)
            self.assertEqual(run['experiments'][0]['execution_status'], 'completed', run)
            self.assertEqual(json.loads((worker.run_root/run['experiments'][0]['path']/'stdout.txt').read_text()),
                             ['read','write','network','process'])
            self.assertEqual(private.read_text(), 'unchanged canary')
            self.assertEqual(worker.ledger['validations'], [])
            # Native absence is never a request to launch unrestricted code.
            with patch.object(VERBS.JULIA.sys, 'platform', 'unsupported'), \
                    patch.object(VERBS.JULIA.subprocess, 'Popen', side_effect=AssertionError('No fallback')):
                unavailable = _call(worker, 'run_method', {'name':'probe','slots':1,'parameters':[{}]})
            self.assertEqual(unavailable['experiments'][0]['classification'], 'execution_unavailable')
            _call(worker, 'revise_method', {'name':'probe','julia_source':'while true; end',
                'rationale':'Explicit resource stop control.'})
            stopped = _call(worker, 'run_method', {'name':'probe','slots':1,'parameters':[{}],'seconds':1})
            self.assertEqual(stopped['experiments'][0]['classification'], 'resource_stop', stopped)
            self.assertEqual(stopped['candidates'], [])

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_DEPOT_PATH'),
                         'Selected native runtime is required; never substitute plain execution.')
    def test_native_matrix_method_revision_qualification_and_fresh_reuse(self):
        spec = REPRESENTATIONS.alternating_four()
        spec['R'] = {}
        statement = dict(STATEMENT, output_profile=VERBS.FUSION.PRESENTATION_PROFILE,
                         max_rank=len(spec['labels']), input_domain={
            'description':'Known multiplicity-two complete NF transport control, not discovery.',
            'parameter_schema': {'type':'object', 'properties':{'trial':{'type':'integer'}},
                                 'required':['trial'], 'additionalProperties':False}})
        # The selected exact package does real polynomial arithmetic. Complete
        # A4 data is a disclosed qualification input, not an LLM research result.
        source = ('using Nemo\nfunction construct(parameters)\n'
            '  P,t = polynomial_ring(QQ,"t")\n'
            '  @assert gcd(t^3-t,t^2-1) == t^2-1\n'
            '  JSON.print(stderr, Dict("phase"=>"exact-reduction", "completed"=>1,"total"=>1)); println(stderr)\n'
            '  return JSON.parse(raw"""' + json.dumps(spec) + '""")\nend\n')
        grant = {'backends':['python','julia'], 'seconds':180,
                 'memory_bytes':4*1024**3, 'output_bytes':4*1024**2}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(os.environ, {'AUTOTQFT_METHOD_EXECUTION':json.dumps(grant)}):
            root = Path(tmp)/'native'
            worker = WORKER.Worker(root, PROGRAM)
            _call(worker, 'propose_method', {'name':'exact-matrix', 'statement':statement,
                'julia_source':'construct(p) = error("controlled failed method")',
                'rationale':'Explicit failed execution control.'})
            failed = _call(worker, 'run_method', {'name':'exact-matrix','slots':1,'parameters':[{'trial':0}], 'seconds':180})
            self.assertEqual(failed['experiments'][0]['classification'], 'implementation_failure', failed)
            self.assertEqual(failed['candidates'], [])
            _call(worker, 'revise_method', {'name':'exact-matrix', 'julia_source':source,
                'rationale':'Replace the controlled failure by the disclosed complete matrix input.',
                'addresses':['v0001/0001']})
            run = _call(worker, 'run_method', {'name':'exact-matrix', 'slots':1,
                                              'parameters':[{'trial':1}], 'seconds':180})
            self.assertEqual(run['experiments'][0]['classification'], 'candidate_written', run)
            self.assertEqual(run['experiments'][0]['language'], 'julia')
            self.assertEqual(run['experiments'][0]['execution']['memory_bytes'], grant['memory_bytes'])
            experiment = root / run['experiments'][0]['path']
            self.assertTrue((experiment/'Manifest.toml').is_file())
            self.assertIn('exact-reduction', (experiment/'stderr.txt').read_text())
            validation = _call(worker, 'validate', {'candidate_record_id':run['candidates'][0]['candidate_record_id']})
            self.assertTrue(validation['verification_proved'], validation)
            self.assertEqual(validation['verification_outcome'], 'PROVED')
            qualification = _call(worker, 'qualify_method', {'name':'exact-matrix'})
            self.assertEqual(qualification['language'], 'julia')
            originals = {p.relative_to(root):p.read_bytes() for p in root.rglob('*') if p.is_file()}
            with patch.dict(os.environ, {'AUTOTQFT_METHOD_ROOTS':str(root)}), \
                    patch.object(VERBS, '_program_text', side_effect=AssertionError('native reuse consulted the current driver')):
                consumer = WORKER.Worker(Path(tmp)/'fresh', PROGRAM)
                with patch.object(VERBS.JULIA, 'isolated_julia', side_effect=AssertionError('Read must not execute')):
                    available = _call(consumer, 'list_methods', {})
                self.assertTrue(available['qualified_methods'][0]['available'], available)
                fresh = _call(consumer, 'apply_method', {'method_root':'native', 'name':'exact-matrix',
                    'version':2,'slots':1,'parameters':[{'trial':2}],'seconds':180})
                self.assertEqual(fresh['experiments'][0]['classification'], 'candidate_written', fresh)
                proof = _call(consumer, 'validate', {'candidate_record_id':fresh['candidates'][0]['candidate_record_id']})
                self.assertTrue(proof['verification_proved'], proof)
                with patch.dict(os.environ, {'AUTOTQFT_METHOD_EXECUTION':json.dumps({**grant,'backends':['python']})}):
                    denied = WORKER.Worker(Path(tmp)/'ungranted', PROGRAM)
                    with patch.object(VERBS.JULIA, 'isolated_julia', side_effect=AssertionError('No execution grant')):
                        _refused(self, denied, 'apply_method', {'method_root':'native','name':'exact-matrix',
                            'version':2,'slots':1,'parameters':[{'trial':3}]}, 'invalid_request')
            self.assertEqual(originals, {p.relative_to(root):p.read_bytes() for p in root.rglob('*') if p.is_file()})
            report_worker = WORKER.Worker(Path(tmp)/'native-report', PROGRAM)
            report_statement = dict(statement, output_profile=VERBS.REPORT_PROFILE)
            report_statement.pop('max_rank')
            _call(report_worker, 'propose_method', {'name':'polynomial-study', 'statement':report_statement,
                'julia_source':'using Nemo\nfunction construct(p)\n P,t=polynomial_ring(QQ,"t")\n return Dict("common_degree"=>degree(gcd(t^3-t,t^2-1)))\nend',
                'rationale':'Return the actual exact-algebra calculation without a category carrier.'})
            observed = _call(report_worker, 'run_method', {'name':'polynomial-study','slots':1,'parameters':[{'trial':0}], 'seconds':180})
            report_row, = observed['experiments']
            self.assertEqual((report_row['classification'], observed['candidates']), ('research_report', []))
            read = _call(report_worker, 'feedback', {'name':'polynomial-study','report_reference':report_row['reference']})
            self.assertEqual(read['experiments'][0]['report'], {'status':'available','untrusted':True,'data':{'common_degree':2}})
            _refused(self, report_worker, 'qualify_method', {'name':'polynomial-study'}, 'invalid_request')

    def test_generated_code_cannot_alter_trusted_validation_or_evidence(self):
        """Writes outside the declared output file are denied; the run root and checkout stay unchanged."""
        with tempfile.TemporaryDirectory() as tmp:
            run_root = Path(tmp) / "escape"
            worker = WORKER.Worker(run_root, PROGRAM)
            statement = _statement_with_schema({"type": "object"})
            _propose(worker, SOURCE_ESCAPES, name="escape", statement=statement)
            checkout_target = Path(VERBS.__file__).with_name("TAMPERED.txt")
            targets = [os.fspath(run_root / "worker" / "ledger.json"), os.fspath(run_root / "TAMPERED.txt"),
                       os.fspath(checkout_target), os.fspath(Path(tmp) / "TAMPERED.txt")]
            run = _call(worker, "run_method", {"name": "escape", "slots": 1, "parameters": [{"targets": targets}]})
            row = run["experiments"][0]
            self.assertIn(row["classification"], ("invalid_output", "implementation_failure"))
            self.assertEqual(run["candidates"], [])
            for target in targets[1:]:
                self.assertFalse(Path(target).exists(), target)
            stdout = (run_root / row["path"] / "stdout.txt").read_text()
            self.assertNotIn("WROTE", stdout)
            self.assertEqual(stdout.count("DENIED"), len(targets))
            ledger = json.loads((run_root / "worker" / "ledger.json").read_text())
            self.assertEqual(ledger["program"], PROGRAM)
            # No verb lets a proposer mint a validation or a qualification.
            self.assertEqual(worker.ledger["validations"], [])
            _refused(self, worker, "qualify_method", {"name": "escape"}, "invalid_request")
            _refused(self, worker, "validate", {"candidate_record_id": "theory-candidate-sha256:" + "0" * 64}, "invalid_request")

    def test_generated_code_cannot_reach_the_network_child_processes_the_checkout_or_the_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_root = Path(tmp) / "probe"
            worker = WORKER.Worker(run_root, PROGRAM)
            _propose(worker, SOURCE_PROBES, name="probe", statement=_statement_with_schema({"type": "object"}))
            worker.checkpoint()
            reads = {"checkout": os.fspath(Path(VERBS.__file__)), "ledger": os.fspath(run_root / "worker" / "ledger.json")}
            run = _call(worker, "run_method", {"name": "probe", "slots": 1, "parameters": [{"reads": reads}]})
            row = run["experiments"][0]
            self.assertEqual(row["classification"], "invalid_output")
            outcomes = json.loads((run_root / row["path"] / "stdout.txt").read_text().strip().splitlines()[-1])
            self.assertEqual(set(outcomes), {"network", "process", "checkout", "ledger"})
            for key, value in outcomes.items():
                self.assertTrue(value.startswith("DENIED"), (key, value))
            self.assertIn("PermissionError", outcomes["network"])
            self.assertIn("PermissionError", outcomes["checkout"])
            self.assertIn("PermissionError", outcomes["ledger"])


if __name__ == "__main__":
    unittest.main()
