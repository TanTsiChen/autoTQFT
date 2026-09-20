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
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.realization import lattice_research as CONFINED
from autotqft.search.programs.method_development import verbs as VERBS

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

SOURCE_OBSTRUCTION = '''
def construct(parameters):
    return {"schema": "method-derived-obstruction@v1",
            "statement": "the ring admits no braiding compatible with this associator",
            "equations": ["inverse hexagon at (T0,T0,T0,T0,E,C0) forces x**2 = -w",
                          "hexagon at (T0,T0,T1,T1,C2,C2) forces x**2 = w"],
            "scope": "one transport-normalized gauge chart; associator gauge classes were not enumerated"}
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


def _unconfined_python_for_tests(code, inputs, outputs, *, seconds=30):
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


def _spec_of_rank(rank):
    """A structurally complete spec@v3 of the given rank; only its rank is under test."""
    labels = [str(i) for i in range(rank)]
    return {"schema": "spec@v3", "indexing": "scalar@v1", "ring": "Zn", "cat": "oversized",
            "labels": labels, "unit": "0", "multiplicity_free": True, "unrecognised": [],
            "N": [[str(a), str(b), str((a + b) % rank), 1] for a in range(rank) for b in range(rank)],
            "F": {}, "R": {}}


def _statement_with_schema(schema):
    statement = json.loads(json.dumps(STATEMENT))
    statement["input_domain"]["parameter_schema"] = schema
    return statement


class MethodDevelopmentAdvertisementTest(unittest.TestCase):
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
                             ["describe", "propose_method", "revise_method", "run_method", "validate", "feedback",
                              "qualify_method", "conclude_method", "list_methods", "apply_method"])
            roles = {v["name"]: v["role"] for v in program["verbs"]}
            self.assertEqual(roles["run_method"], "propose")
            self.assertEqual(roles["apply_method"], "propose")
            self.assertEqual(roles["validate"], "validate")
            described = replies[2]["result"]
            self.assertIn("pentagon", described["conventions"])
            self.assertIn("hexagons", described["conventions"])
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
                     "reason": "FiniteSymmetryVerificationRejected: not exactly proved (receipt outcome DISPROVED)"}
        integrity = {"outcome": "verifier_rejection", "stage": "completion",
                     "reason": "FiniteSymmetryCompletionRejected: parameter bytes changed during validation"}
        invalid = {"outcome": "verifier_rejection", "stage": "verification",
                   "reason": "FiniteSymmetryVerificationRejected: (receipt outcome INPUT_INVALID)"}
        terminal = {"outcome": "verifier_positive_identity_terminal", "stage": "retention"}
        self.assertEqual(VERBS._outcome([])[0], "not_validated")
        self.assertEqual(VERBS._outcome([disproved])[0], "mathematical_counterexample")
        self.assertEqual(VERBS._outcome([integrity])[0], "contract_rejection")
        self.assertEqual(VERBS._outcome([invalid])[0], "contract_rejection")
        self.assertEqual(VERBS._outcome([disproved, {"outcome": "unresolved", "stage": "verification"}])[0], "mathematical_counterexample")
        self.assertEqual(VERBS._outcome([{"outcome": "unresolved"}, terminal])[0], "terminal_complete_verified_identity")
        self.assertEqual(VERBS._outcome([terminal, integrity])[0], "contract_rejection")
        self.assertEqual(VERBS._outcome([integrity, terminal])[0], "contract_rejection")
        nested = b"[" * 100000 + b"]" * 100000
        self.assertEqual(VERBS._decode_output(nested)[1][0], "invalid_output")
        self.assertIn("deeply", VERBS._decode_output(nested)[1][1])
        self.assertEqual(VERBS._decode_output(b"null")[1][1][:24], "the method returned null")
        self.assertEqual(VERBS._decode_output(b'{"a": 1, "a": 2}')[1][0], "invalid_output")
        self.assertEqual(VERBS._outcome([{"outcome": "unsupported"}])[0], "unsupported")
        self.assertEqual(VERBS._outcome([{"outcome": "unresolved"}])[0], "unresolved")
        rule = VERBS._rule([{"reference": "v0001/0001", "classification": "candidate_written", "candidate_record_id": "c", "input": {}}],
                           {"c": [integrity]}, {}, lambda *a: None)
        self.assertTrue(any("contract rejection" in b for b in rule[2]))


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
                listed = _call(reuser, "list_methods", {})["qualified_methods"]
                self.assertEqual([(m["name"], m["version"], m["available"]) for m in listed], [("cyclic-pointed", 1, True)])
                self.assertTrue(listed[0]["evidence_reopened_by_evidence_owner"])
                self.assertFalse(any(key.startswith("_") for key in listed[0]))
                # Inputs equal to a qualified input are refused before execution: reuse means fresh inputs.
                reason = _refused(self, reuser, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1,
                                                                  "slots": 2, "parameters": [{"n": 3, "k": 2}, {"n": 2, "k": 1}]}, "invalid_request")
                self.assertIn("not fresh", reason)
                self.assertEqual(reuser.ledger["candidates"], [])
                applied = _call(reuser, "apply_method", {"method_root": "develop", "name": "cyclic-pointed", "version": 1,
                                                          "slots": 1, "parameters": [{"n": 3, "k": 2}]})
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
                try:
                    self._replace_source_consistently(first, "cyclic-pointed", 1, SOURCE_MIXED.encode("utf-8"))
                    swapped = _call(reuser, "list_methods", {})["qualified_methods"][0]
                    self.assertFalse(swapped["available"])
                    self.assertIn("bound", swapped["reason"])
                finally:
                    for name, raw in kept.items():
                        (version_dir / name).write_bytes(raw)
                    (first / "worker" / "ledger.json").write_bytes(kept_ledger)
                # Replacing only the frozen program (with its recorded digest) is
                # unavailable too: the program must be the composition of the frozen
                # source and kit, whose digests the retained evidence binds.
                kept = {name: (version_dir / name).read_bytes() for name in ("program.py.txt", "VERSION.json", "QUALIFICATION.json")}
                try:
                    swapped_program = VERBS._program_text(SOURCE_MIXED.encode("utf-8"))
                    (version_dir / "program.py.txt").write_bytes(swapped_program)
                    for name in ("VERSION.json", "QUALIFICATION.json"):
                        document = json.loads(kept[name])
                        document["program_sha256"] = VERBS._sha256(swapped_program)
                        (version_dir / name).write_text(json.dumps(document, sort_keys=True, indent=1))
                    swapped = _call(reuser, "list_methods", {})["qualified_methods"][0]
                    self.assertFalse(swapped["available"])
                    self.assertIn("composition", swapped["reason"])
                finally:
                    for name, raw in kept.items():
                        (version_dir / name).write_bytes(raw)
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
    def _replace_source_consistently(root, name, version, new_source):
        """Rewrite one version's source, program, records and ledger digests as a tamperer with root access could."""
        version_dir = root / "method-experiments" / name / ("v%04d" % version)
        record = json.loads((version_dir / "VERSION.json").read_text())
        statement = json.loads((version_dir / "STATEMENT.json").read_text())
        program = VERBS._program_text(new_source)
        digests = {"source_sha256": VERBS._sha256(new_source), "program_sha256": VERBS._sha256(program),
                   "version_id": VERBS._version_id(name, version, statement, new_source, record["kit_sha256"])}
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
            feedback = _call(worker, "feedback", {"name": "cyclic-pointed"})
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
            self.assertEqual(json.loads((first / "method-experiments" / "index.json").read_text())["methods"][0]["revoked_versions"], [1])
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
            self.assertTrue((Path(tmp) / "budget" / "method-experiments" / "cyclic-pointed" / "CONCLUSION.json").is_file())
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_MAX_VERSIONS": "abc"}):
                _refused(self, worker, "describe", {}, "invalid_request")

    def test_declared_output_ceiling_is_a_bounded_operational_scope(self):
        """The emitted-presentation ceiling is the default unless a launch declares a larger bounded scope."""
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "ceiling", PROGRAM)
            self.assertEqual(_call(worker, "describe", {})["limits"]["max_output_bytes"], VERBS.MAX_SPEC_BYTES)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_MAX_OUTPUT_BYTES": str(16 * VERBS.MAX_SPEC_BYTES)}):
                described = _call(worker, "describe", {})
                self.assertEqual(described["limits"]["max_output_bytes"], 16 * VERBS.MAX_SPEC_BYTES)
                self.assertEqual(described["execution"]["max_output_bytes_per_file"], 16 * VERBS.MAX_SPEC_BYTES)
                spec, problem = VERBS._decode_output(b'{"a":[' + b"1," * VERBS.MAX_SPEC_BYTES + b"1]}")
                self.assertIsNone(problem)
                self.assertEqual(len(spec["a"]), VERBS.MAX_SPEC_BYTES + 1)
            for bad in ("0", "abc", "-1", str(VERBS.MAX_SPEC_BYTES_CAP + 1)):
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_MAX_OUTPUT_BYTES": bad}):
                    self.assertIn("AUTOTQFT_METHOD_MAX_OUTPUT_BYTES", _refused(self, worker, "describe", {}, "invalid_request"))
            # Beyond the ceiling the output is the typed class unsupported_output, never a candidate or a verdict.
            spec, problem = VERBS._decode_output(b"{" + b" " * VERBS.MAX_SPEC_BYTES + b"}")
            self.assertIsNone(spec)
            self.assertEqual(problem[0], "unsupported_output")
            self.assertIn("exceeds %d bytes" % VERBS.MAX_SPEC_BYTES, problem[1])
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_MAX_OUTPUT_BYTES": "64"}):
                self.assertEqual(VERBS._decode_output(b"{" + b" " * 70 + b"}")[1], ("unsupported_output", "the emitted presentation exceeds 64 bytes"))


    def test_a_derived_obstruction_is_a_limitation_not_a_qualification_blocker(self):
        """A version that verified one input and derived an obstruction on another qualifies on the first."""
        experiments = [
            {"reference": "v0001/0001", "classification": "candidate_written", "candidate_record_id": "c1", "input": {"n": 2}},
            {"reference": "v0001/0002", "classification": "derived_obstruction", "input": {"n": 3},
             "obstruction": {"statement": "a contradiction", "scope": "one gauge class", "equations": []}},
        ]
        validations = {"c1": [{"candidate_record_id": "c1", "outcome": "verifier_positive_identity_terminal",
                               "retained_root": "validations/0001", "retained_root_reference": "r1", "ordinal": 1}]}

        def reopen(retained_root, input_parameters, result_id):
            return {"result_id": result_id, "braided_category_identity_id": "id1"}

        qualified, limitations, blockers = VERBS._rule(experiments, validations, "method", reopen)
        self.assertEqual([q["experiment"] for q in qualified], ["v0001/0001"])
        self.assertEqual(blockers, [])
        self.assertEqual([(l["experiment"], l["class"]) for l in limitations], [("v0001/0002", "derived_obstruction")])
        # An unknown class still blocks: the rule never guesses.
        experiments.append({"reference": "v0001/0003", "classification": "something_else", "input": {"n": 4}})
        _q, _l, blockers = VERBS._rule(experiments, validations, "method", reopen)
        self.assertEqual(blockers, ["v0001/0003 has no typed class"])

    def test_a_derived_contradiction_is_retained_as_its_own_typed_class(self):
        """A method that derives a contradiction reports it; it is retained verbatim and decides nothing."""
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "obstruction", PROGRAM)
            described = _call(worker, "describe", {})
            self.assertIn("method-derived-obstruction@v1", described["conventions"]["derived_obstruction"])
            _propose(worker, SOURCE_OBSTRUCTION, name="obstructed")
            run = _call(worker, "run_method", {"name": "obstructed", "slots": 1, "parameters": [{"n": 3}]})
            row = run["experiments"][0]
            self.assertEqual(row["classification"], "derived_obstruction")
            self.assertIsNone(row["reason"])
            self.assertEqual(run["candidates"], [])  # a derivation is never a candidate
            report = row["obstruction"]
            self.assertEqual(len(report["equations"]), 2)
            self.assertIn("forces x**2 = -w", report["equations"][0])
            self.assertIn("gauge classes were not enumerated", report["scope"])
            # It carries its own limits: no verdict, and no nonexistence proof.
            self.assertEqual(report["authority"], "proposer_derivation_no_verdict_not_a_nonexistence_proof")
            feedback = _call(worker, "feedback", {"name": "obstructed"})
            self.assertIn("derived_obstruction", feedback["classes"]["experiment"])
            self.assertEqual(feedback["counts"], {"derived_obstruction": 1})
            self.assertIn("nor a proof that no completion exists", feedback["note"])

    def test_a_malformed_derivation_is_an_invalid_output_not_a_derivation(self):
        """The obstruction shape is bounded; anything else stays a typed nonresult."""
        for bad, expected in (
                ({"schema": VERBS.OBSTRUCTION_SCHEMA, "statement": "s", "equations": [], "scope": "c"},
                 "non-empty equations list"),
                ({"schema": VERBS.OBSTRUCTION_SCHEMA, "statement": "s", "equations": ["e"], "scope": ""},
                 "non-empty scope string"),
                ({"schema": VERBS.OBSTRUCTION_SCHEMA, "statement": "s", "equations": ["e"], "scope": "c", "F": {}},
                 "carries no other field"),
                ({"schema": VERBS.OBSTRUCTION_SCHEMA, "statement": "s", "scope": "c",
                  "equations": ["e" * (VERBS._MAX_EQUATION_CHARS + 1)]},
                 "exceeds %d characters" % VERBS._MAX_EQUATION_CHARS),
                ({"schema": VERBS.OBSTRUCTION_SCHEMA, "statement": "s", "scope": "c",
                  "equations": ["e"] * (VERBS._MAX_OBSTRUCTION_EQUATIONS + 1)},
                 "at most %d" % VERBS._MAX_OBSTRUCTION_EQUATIONS)):
            report, reason = VERBS._obstruction(bad)
            self.assertIsNone(report)
            self.assertIn(expected, reason)


    def test_declared_execution_wall_is_a_bounded_operational_scope(self):
        """The per-execution wall clock is the default unless a launch declares a larger bounded scope."""
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "wall", PROGRAM)
            self.assertEqual(_call(worker, "describe", {})["limits"]["max_seconds_per_execution"], VERBS.MAX_SECONDS)
            _propose(worker, SOURCE_OK)
            # Beyond the run's ceiling the request is refused; it never silently becomes a shorter run.
            self.assertIn("1 to %d" % VERBS.MAX_SECONDS, _refused(
                self, worker, "run_method",
                {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 3}], "seconds": VERBS.MAX_SECONDS + 1},
                "invalid_request"))
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_MAX_SECONDS": str(VERBS.MAX_SECONDS_CAP)}):
                described = _call(worker, "describe", {})
                self.assertEqual(described["limits"]["max_seconds_per_execution"], VERBS.MAX_SECONDS_CAP)
                # The execution block agrees with limits: one effective ceiling, not two surfaces.
                self.assertEqual(described["execution"]["max_seconds"], VERBS.MAX_SECONDS_CAP)
                run = _call(worker, "run_method", {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 3}],
                                                   "seconds": VERBS.MAX_SECONDS + 1})
                self.assertEqual(run["experiments"][0]["classification"], "candidate_written")
            for bad in ("0", "abc", "-1", str(VERBS.MAX_SECONDS_CAP + 1)):
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_MAX_SECONDS": bad}):
                    self.assertIn("AUTOTQFT_METHOD_MAX_SECONDS", _refused(self, worker, "describe", {}, "invalid_request"))
            # The confined backend carries the same ceiling, so a declared scope cannot exceed it.
            self.assertEqual(VERBS.MAX_SECONDS_CAP, CONFINED.MAX_SECONDS)


    def test_declared_rank_ceiling_is_a_bounded_operational_scope(self):
        """The presented-rank ceiling is the default unless a launch declares a larger bounded scope."""
        from autotqft.search import presented_scalar as PRESENTED
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "rank", PROGRAM)
            self.assertEqual(_call(worker, "describe", {})["limits"]["max_rank"], PRESENTED.MAX_RANK)
            self.assertEqual(PRESENTED.max_rank(), PRESENTED.MAX_RANK)
            with patch.dict(os.environ, {"AUTOTQFT_PRESENTED_MAX_RANK": str(PRESENTED.MAX_RANK_CAP)}):
                self.assertEqual(_call(worker, "describe", {})["limits"]["max_rank"], PRESENTED.MAX_RANK_CAP)
                self.assertEqual(PRESENTED.max_rank(), PRESENTED.MAX_RANK_CAP)
            for bad in ("0", "abc", "-1", str(PRESENTED.MAX_RANK_CAP + 1)):
                with patch.dict(os.environ, {"AUTOTQFT_PRESENTED_MAX_RANK": bad}):
                    with self.assertRaises(ValueError) as caught:
                        PRESENTED.max_rank()
                    self.assertIn("AUTOTQFT_PRESENTED_MAX_RANK", str(caught.exception))
            # The ceiling is an operational scope: the closed-presentation verifier bounds no rank,
            # so a presentation above the declared ceiling is the typed class, never a verdict.
            spec = dict(_spec_of_rank(PRESENTED.MAX_RANK + 1))
            statement = _statement_with_schema({"type": "object"})
            statement["max_rank"] = PRESENTED.MAX_RANK_CAP  # isolate the family ceiling from the method's own
            cls, reason, _ = VERBS._shape(spec, statement)
            self.assertEqual(cls, "unsupported_output")
            self.assertIn("exceeds the family ceiling %d" % PRESENTED.MAX_RANK, reason)


@unittest.skipUnless(CONFINED_AVAILABLE, "the confined execution backend is unavailable on this platform")
class MethodDevelopmentConfinementTest(unittest.TestCase):
    """The confinement itself: only the real backend can show these."""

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
