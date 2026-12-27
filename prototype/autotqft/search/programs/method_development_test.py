"""Focused controls for the method-development program.

A scripted proposer drives the worker verbs the way a model would.  The
controls cover the natural loop (propose, confined execution, shared
validation, feedback, reuse from an authorized method root in a second
session), a labelled
controlled failure injection (a wrong associator is a DISPROVED
counterexample whose first failing hexagon reaches the proposer, the
revision succeeds), a later pentagon counterexample of the same version,
and the typed nonresults:
invalid mathematical output, implementation failure, unsupported input and
output, resource stops, unavailable execution, ingestion failures, exhausted
execution grants and explicit stops, and attempts to alter trusted validation
or evidence.  Verifier and identity run for real inside the Python exact
domain; nothing here grants validity.

Where the confined backend (macOS Seatbelt) is unavailable, the loop
controls run the frozen program bytes through an unconfined test double with
the same driver contract so that the revision, accounting and
reuse logic is covered on every platform; the confinement controls
themselves run only on the real backend.
"""

from __future__ import annotations

import io
import copy
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import weakref
from types import SimpleNamespace
from unittest.mock import patch

from autotqft.search import execution as EXECUTION
from autotqft import dshworker as WORKER
from autotqft.completion import representations as REPRESENTATIONS
from autotqft.evidence import exact_json as CI
from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.identity import presentation_pair as PAIR
from autotqft.backends import confined as CONFINED
from autotqft.backends.julia_process import JuliaProcessRuntime
from autotqft.realization import category_input, category_handoff, lattice_task, operator_program
from autotqft.search import candidate as CANDIDATE
from autotqft.search.presented import FUSION, BRAIDED
from autotqft.search.programs import validate as VALIDATE
from autotqft.search.programs.method_development import verbs as VERBS, kit as KIT
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import tqft as TQFT
from autotqft.evidence import category as CATEGORY_PROOF
from autotqft.evidence import category_record as RECORD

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
    "output_profile": "complete-exact-nfr-presentation@v1", "intended_benefit": "cyclic pointed categories outside the existing constructors",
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
# a later in-domain counterexample of a previously successful version.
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


def _run_and_validate(worker, name, inputs, version=None, *, identify=True):
    """Exercise the full research loop; validation and optional identity are separate calls."""
    params = {"name": name, "slots": len(inputs), "parameters": inputs}
    if version is not None:
        params["version"] = version
    run = _call(worker, "run_method", params)
    for experiment in run["experiments"]:
        if experiment["classification"] == "candidate_written":
            assert not (worker.run_root / experiment["path"] / "spec.json").exists()
    validations = [_call(worker, "validate", {"candidate_record_id": c["candidate_record_id"]}) for c in run["candidates"]]
    if identify:
        validations = [_call(worker, "identify", {"validation_ordinal": row["validation_ordinal"]})
                       if row["verification_proved"] else row for row in validations]
    return run, validations


def _statement_with_schema(schema):
    statement = json.loads(json.dumps(STATEMENT))
    statement["input_domain"]["parameter_schema"] = schema
    return statement


class MethodCoordinateKitTest(unittest.TestCase):
    def test_confined_selected_hexagons_and_frozen_reuse(self):
        source = '''from autotqft_method_kit import hexagon
def construct(p):
    tools = hexagon()
    labels = [0,1]
    N = {(a,b,(a+b)%2):1 for a in labels for b in labels}
    coordinates = list(tools.hexagon_coordinates(
        labels, N, inputs=(1,1,1), outputs=(1,)))
    return {"coordinates":coordinates,
            "forward":[list(tools.hexagon_terms(labels,N,c)) for c in coordinates],
            "inverse":[list(tools.hexagon_terms(labels,N,c,inverse=True)) for c in coordinates]}
'''
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp)/"producer", PROGRAM)
            receiver = WORKER.Worker(Path(tmp)/"receiver", PROGRAM)
            self.addCleanup(producer.close)
            self.addCleanup(receiver.close)
            _propose(producer, source, name="selected-hexagon", statement=statement)
            first = _call(producer, "run_method", {"name":"selected-hexagon",
                "slots":1, "parameters":[{"n":2}]})["experiments"][0]
            self.assertEqual(first["classification"], "research_report")
            original = json.loads((producer.run_root/first["path"]/"report.json").read_text())
            self.assertEqual(len(original["coordinates"]),1)
            self.assertEqual(original["inverse"][0][0][1][0][0],"R_inverse")
            producer.checkpoint()
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS":str(producer.run_root)}), \
                    patch.object(VERBS, "_python_kit_source", side_effect=AssertionError("live helper")), \
                    patch.object(VERBS, "resource_files", side_effect=AssertionError("live checkout")):
                reused = _call(receiver, "apply_method", {"method_root":"producer",
                    "name":"selected-hexagon", "version":1, "slots":1,
                    "parameters":[{"n":2}]})["experiments"][0]
            self.assertEqual(reused["classification"], "research_report")
            self.assertEqual(json.loads((receiver.run_root/reused["path"]/"report.json").read_text()), original)
            self.assertFalse(producer.ledger["validations"])
            self.assertFalse(receiver.ledger["candidates"])

    def test_confined_selected_pentagons_and_frozen_reuse(self):
        source = '''from autotqft_method_kit import pentagon
def construct(p):
    tools = pentagon()
    labels = [0,1]
    N = {(a,b,(a+b)%2):1 for a in labels for b in labels}
    coordinates = list(tools.pentagon_coordinates(
        labels, N, inputs=(1,1,1,1), outputs=(0,)))
    return {"coordinates":coordinates,
            "terms":[list(tools.pentagon_terms(labels,N,c)) for c in coordinates]}
'''
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp)/"producer", PROGRAM)
            receiver = WORKER.Worker(Path(tmp)/"receiver", PROGRAM)
            self.addCleanup(producer.close)
            self.addCleanup(receiver.close)
            _propose(producer, source, name="selected-pentagon", statement=statement)
            first = _call(producer, "run_method", {"name":"selected-pentagon",
                "slots":1, "parameters":[{"n":2}]})["experiments"][0]
            self.assertEqual(first["classification"], "research_report")
            original = json.loads((producer.run_root/first["path"]/"report.json").read_text())
            self.assertEqual(len(original["coordinates"]), 1)
            self.assertEqual([len(keys) for _,keys in original["terms"][0]], [2,3])
            producer.checkpoint()
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS":str(producer.run_root)}), \
                    patch.object(VERBS, "_python_kit_source", side_effect=AssertionError("live helper")), \
                    patch.object(VERBS, "resource_files", side_effect=AssertionError("live checkout")):
                reused = _call(receiver, "apply_method", {"method_root":"producer",
                    "name":"selected-pentagon", "version":1, "slots":1,
                    "parameters":[{"n":2}]})["experiments"][0]
            self.assertEqual(reused["classification"], "research_report")
            self.assertEqual(json.loads((receiver.run_root/reused["path"]/"report.json").read_text()), original)
            self.assertFalse(producer.ledger["validations"])
            self.assertFalse(receiver.ledger["candidates"])

    def test_field_context_is_preserved_by_frozen_helpers(self):
        import sympy as S
        namespace = {}
        exec(VERBS._python_kit_source(), namespace)
        generator = KIT.root_of_unity(4, 1)
        literal = {"coordinates": [[0,1],[1,1]]}
        algebra = namespace["exact_algebraic"]()
        self.assertEqual(algebra.LiteralDecoder(generator)(literal), S.I)
        spec = namespace["presentation"](["1"], "1", [["1","1","1",1]], {},
                                         coefficient_field=generator)
        self.assertEqual(spec["coefficient_field"], generator)

    def test_frozen_exact_algebra_preserves_embeddings_and_domains(self):
        import builtins
        import sympy as S
        namespace = {}
        exec(VERBS._python_kit_source(), namespace)
        owner_import = builtins.__import__

        def without_repository(name, *args, **kwargs):
            if name == 'autotqft' or name.startswith('autotqft.'):
                raise AssertionError('frozen mathematics imported the repository')
            return owner_import(name, *args, **kwargs)

        with patch('builtins.__import__', side_effect=without_repository):
            algebra = namespace['exact_algebraic']()
            for value, literal in (
                    (S.Rational(-2, 3), {'rat': [-2, 3]}),
                    (-S.I, KIT.root_of_unity(4, -1)),
                    (S.I, KIT.root_of_unity(4, 1)),
                    ((-1-S.sqrt(3)*S.I)/2, KIT.root_of_unity(3, -1)),
                    ((-1+S.sqrt(3)*S.I)/2, KIT.root_of_unity(3, 1)),
                    (S.sqrt(2), {'coeffs': [-2, 0, 1], 'root_order': KIT.ROOT_ORDER, 'root_index': 2})):
                with self.subTest(value=value):
                    self.assertEqual(S.simplify(S.expand_complex(algebra.decode(literal)) - value), 0)
                    self.assertEqual(algebra.serialize(value), literal)
            field = algebra.Field([S.sqrt(3)*S.I])
            for value in (0, S.Rational(2, 3), (-1+S.sqrt(3)*S.I)/2):
                self.assertEqual(algebra.serialize(field(value), field=field.K), algebra.serialize(value))
            for bad in ({'rat': [True, 1]}, {'rat': [1.0, 1]}, {'rat': [2, 2]},
                        {'coeffs': [1, 0, 1], 'root_order': KIT.ROOT_ORDER, 'root_index': 3},
                        {'coeffs': [-1, 0, 1], 'root_order': KIT.ROOT_ORDER, 'root_index': 1}):
                with self.subTest(bad=bad), self.assertRaises(algebra.ProductExactAlgebraicRejected):
                    algebra.decode(bad)

    def test_frozen_tensor_basis_matches_complete_constructor_coordinates(self):
        namespace = {}
        exec(VERBS._python_kit_source(), namespace)
        frozen = namespace['tensor_basis']()
        algebra = namespace['exact_algebraic']()
        owner = REPRESENTATIONS.TENSOR.recouple
        for twisted in (False, True):
            with self.subTest(twisted=twisted), patch.object(
                    REPRESENTATIONS.TENSOR, 'recouple', wraps=owner) as calls:
                expected = REPRESENTATIONS.alternating_four(twisted=twisted)
            self.assertEqual(calls.call_count, 1)
            args, kwargs = calls.call_args
            kwargs['encode'] = lambda value: algebra.serialize(value, field=args[4])
            before = repr(args[2])
            F, R = frozen.recouple(*args, **kwargs)
            self.assertEqual((F, R), (expected['F'], expected['R']))
            sparse_args = (*args[:3], {key: n for key, n in args[3].items() if n}, *args[4:])
            self.assertEqual(frozen.recouple(*sparse_args, **kwargs), (F, R))
            self.assertEqual(repr(args[2]), before)
            self.assertTrue(any(v == {'rat': [0, 1]} for v in F.values()))
            self.assertEqual(expected['indexing'], 'multiplicity@v2')

    def test_frozen_reynolds_basis_serves_complete_constructor_consumers(self):
        namespace = {}
        exec(VERBS._python_kit_source(), namespace)
        frozen = namespace['tensor_basis']()
        # Projection/normalized and injection/projective callers share the
        # same owner without exposing the constructor or verifier to methods.
        for constructor, kwargs in ((REPRESENTATIONS.alternating_four, {}),
                (REPRESENTATIONS.quantum_double, {'group': 'C2', 'cyclic_cocycle': 1})):
            with self.subTest(kwargs=kwargs):
                expected = constructor(**kwargs)
                with patch.object(REPRESENTATIONS.TENSOR, 'reynolds_basis',
                                  wraps=frozen.reynolds_basis) as calls:
                    self.assertEqual(constructor(**kwargs), expected)
                self.assertGreater(calls.call_count, 0)

    def test_confined_tensor_basis_reuse_keeps_its_recorded_helper(self):
        source = '''from itertools import product
import sympy as S
from sympy.polys.matrices import DomainMatrix as DM
from autotqft_method_kit import tensor_basis, exact_algebraic, presentation
def construct(p):
    tensor = tensor_basis()
    algebra = exact_algebraic()
    labels = ['0', '1']
    fusion = {(a,b,c):int((int(a)+int(b))%2 == int(c))
              for a,b,c in product(labels, repeat=3)}
    maps = {key:[DM.eye(1, S.QQ)] for key,n in fusion.items() if n}
    F, R = tensor.recouple(labels, dict.fromkeys(labels,1), maps, fusion, S.QQ,
        encode=lambda v:algebra.serialize(v, field=S.QQ),
        braid=lambda a,b:DM.eye(1,S.QQ)*S.QQ((-1)**(int(a)*int(b))))
    return presentation(labels, '0', [[*key,n] for key,n in fusion.items() if n], F, R)
'''
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp) / 'producer', PROGRAM)
            _propose(producer, source, name='tensor-bases')
            run, validations = _run_and_validate(producer, 'tensor-bases', [{'n': 2}])
            self.assertEqual(validations[0]['verification_outcome'], 'PROVED')
            self.assertEqual(run['experiments'][0]['classification'], 'candidate_written')
            receiver = WORKER.Worker(Path(tmp) / 'receiver', PROGRAM)
            with patch.dict(os.environ, {'AUTOTQFT_METHOD_ROOTS': str(producer.run_root)}), \
                    patch.object(VERBS, '_python_kit_source', side_effect=AssertionError('reuse requested current helper')), \
                    patch.object(VERBS, 'resource_files', side_effect=AssertionError('reuse read current code')):
                viewed = _call(receiver, 'read_method', {'method_root': 'producer',
                    'name': 'tensor-bases', 'version': 1})
                self.assertEqual(viewed['source'], source)
                self.assertEqual(viewed['helpers']['kit.py'],
                    (producer.run_root / 'method-experiments/tensor-bases/v0001/kit.py.txt').read_text())
                local = _call(producer, 'run_method', {'name': 'tensor-bases',
                    'slots': 1, 'parameters': [{'n': 2}]})
                reused = _call(receiver, 'apply_method', {'method_root': 'producer',
                    'name': 'tensor-bases', 'version': 1, 'slots': 1, 'parameters': [{'n': 2}]})
            self.assertEqual(reused['experiments'][0]['classification'], 'candidate_written')
            self.assertEqual(local['experiments'][0]['classification'], 'candidate_written')
            self.assertEqual(Path(CANDIDATE.resolve_file(producer.run_root, local['candidates'][0]['artifact'])).read_bytes(),
                Path(CANDIDATE.resolve_file(receiver.run_root, reused['candidates'][0]['artifact'])).read_bytes())
            result = _call(receiver, 'validate', {'candidate_record_id': reused['candidates'][0]['candidate_record_id']})
            self.assertEqual(result['verification_outcome'], 'PROVED')

    def test_exact_integer_indices_from_symbolic_matrix_callbacks(self):
        import sympy
        values = {"x|x|x|1|1": 0, "x|x|x|1|2": 1,
                  "x|x|x|2|1": 1, "x|x|x|2|2": 0}
        matrix = sympy.Matrix(2, 2, lambda i, j: values[KIT.rkey("x", "x", "x", i + 1, j + 1)])
        self.assertEqual(matrix, sympy.Matrix([[0, 1], [1, 0]]))
        self.assertEqual(KIT.fkey(*(["x"] * 6), *(sympy.Integer(i) for i in (1, 2, 1, 2))),
                         "x|x|x|x|x|x|1|2|1|2")
        for invalid in (True, 0, -1, 1.0, sympy.Rational(3, 2), "1"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                KIT.rkey("x", "x", "x", invalid, 1)

    def test_existing_integer_label_convenience_through_the_worker(self):
        source = SOURCE_OK.replace("labels = [str(i) for i in range(n)]", "labels = list(range(n))").replace(
            "[str(a), str(b), str((a + b) % n), 1]", "[a, b, (a + b) % n, 1]")
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(tmp, PROGRAM)
            _propose(worker, source, name="integer-labels")
            run, validations = _run_and_validate(worker, "integer-labels", [{"n": 2}])
            self.assertEqual(run["experiments"][0]["classification"], "candidate_written")
            self.assertTrue(validations[0]["verification_proved"])
            self.assertEqual(validations[0]["verification_outcome"], "PROVED")

    def test_mathematical_encodings_survive_method_verification_and_reuse(self):
        from autotqft.identity.complete_scalar_test import semantic_encoding_inputs
        statement = copy.deepcopy(STATEMENT)
        statement["input_domain"]["parameter_schema"] = {"type": "object"}
        source = 'def construct(p):\n    return p["data"]\n'
        with tempfile.TemporaryDirectory() as temporary:
            worker = WORKER.Worker(Path(temporary)/"producer", PROGRAM)
            _propose(worker, source, name="encoding", statement=statement)
            specs = semantic_encoding_inputs()
            run, validations = _run_and_validate(worker, "encoding", [{"data": spec} for spec in specs])
            self.assertEqual(len(validations), len(specs), run)
            self.assertTrue(all(v["verification_proved"] for v in validations), validations)
            self.assertTrue(all(v["outcome"] == "verifier_positive_identity_terminal" for v in validations), validations)
            self.assertEqual(len({v["identity"]["id"] for v in validations}), 1)
            for spec, validation in zip(specs, validations):
                product = CATEGORY_PROOF.read(worker.run_root/validation["retained_root"])
                self.assertEqual(CI.loads_source_json(product["complete_spec_raw"]), spec)
            receiver = WORKER.Worker(Path(temporary)/"receiver", PROGRAM)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(worker.run_root)}):
                reused = _call(receiver, "apply_method", dict(method_root="producer", name="encoding", version=1,
                    slots=1, parameters=[{"data": specs[-1]}]))
            self.assertTrue(reused["candidates"], reused)
            with patch.object(VERBS.CONTRACT, "validate_complete_spec_v3",
                    side_effect=AssertionError("host repeated the verifier's mathematical intake")):
                validation = _call(receiver, "validate", {"candidate_record_id": reused["candidates"][0]["candidate_record_id"]})
            self.assertTrue(validation["verification_proved"], validation)
            receiver.checkpoint()
            with patch.object(subprocess, "Popen", side_effect=AssertionError("receiving launched a backend")):
                exported = category_input.export_category_input(receiver.run_root/validation["retained_root"])
            with patch.object(VERBS.CONTRACT, "validate_complete_spec_v3",
                    side_effect=AssertionError("original-proof reading rechecked completeness")):
                proof = VALIDATE.read_validation_proof(receiver.run_root, receiver.ledger["validations"][0])
                supplied = VALIDATE.read_validation_input(receiver.ledger["candidates"][0],
                    receiver.ledger["validations"][0], receiver.run_root, proof)
                self.assertEqual(supplied["spec"], specs[-1])
            self.assertEqual(exported["complete_presentation"], specs[-1])

    def test_complete_matrix_coordinates_match_independent_constructions(self):
        from autotqft.evidence import category_contract
        for twisted in (False, True):
            spec = REPRESENTATIONS.alternating_four(twisted=twisted)
            spec["F"].update({"1|3|3|3|3|3|1|1|1|1": {"rat": [1, 1]},
                              "1|3|3|3|3|3|1|1|2|1": {"rat": [0, 1]}})
            if not twisted:
                spec["R"]["1|3|3|1|1"] = {"rat": [1, 1]}
            supplied = copy.deepcopy(spec)
            with patch.object(KIT, "coordinate_universe", side_effect=AssertionError("assembly enumerated coordinates")):
                actual = KIT.presentation(spec["labels"], spec["unit"], spec["N"], spec["F"],
                    spec["R"] if not twisted else None, ring=spec["ring"], cat=spec["cat"], indexing=spec["indexing"])
            self.assertEqual(actual, supplied)
            self.assertEqual(spec, supplied)
            category_contract.validate_complete_spec_v3(actual, braided=not twisted)
            self.assertTrue(any(value == {"rat": [0, 1]} for value in actual["F"].values()))
            incomplete = dict(spec["F"])
            missing = next(k for k, v in incomplete.items() if v == {"rat": [0, 1]} and "1" not in k.split("|")[:3])
            incomplete.pop(missing)
            proposed = KIT.presentation(spec["labels"], spec["unit"], spec["N"], incomplete,
                spec["R"] if not twisted else None, indexing=spec["indexing"])
            with self.assertRaises(category_contract.IncompletePresentation) as caught:
                category_contract.validate_complete_spec_v3(proposed, braided=not twisted)
            self.assertEqual(caught.exception.coordinate_diagnostics["F"]["missing_examples"], [missing])
        with self.assertRaisesRegex(ValueError, "scalar indexing"):
            KIT.coordinate_universe(spec["labels"], spec["unit"], spec["N"])

    def test_assembly_preserves_invalid_and_explicit_zero_fusion_rows(self):
        from autotqft.evidence import category_contract
        for n in (0, False, -1, 0.0, "0"):
            rows = [["1", "1", "1", n]]
            spec = KIT.presentation(["1"], "1", rows, {}, {})
            self.assertEqual(spec["N"], rows)
            self.assertIs(type(spec["N"][0][3]), type(n))
            if type(n) is int and n == 0:
                category_contract.validate_complete_spec_v3(spec, braided=True)  # Shape, not C1 validity.
            else:
                with self.assertRaises(VERBS.jsonschema.ValidationError):
                    category_contract.validate_complete_spec_v3(spec, braided=True)
        duplicate = KIT.presentation(["1"], "1", [["1", "1", "1", 1]] * 2, {}, {})
        self.assertEqual(len(duplicate["N"]), 2)
        with self.assertRaises(VERBS.jsonschema.ValidationError):
            category_contract.validate_complete_spec_v3(duplicate, braided=True)

    def test_fusion_only_coordinates_do_not_require_commutative_N(self):
        from itertools import permutations
        from autotqft.evidence import category_contract
        group = list(permutations(range(3)))
        labels = [str(i) for i in range(len(group))]
        N = [[str(i), str(j), str(group.index(tuple(g[h[k]] for k in range(3)))), 1]
             for i, g in enumerate(group) for j, h in enumerate(group)]
        products = {(a, b): c for a, b, c, _ in N}
        self.assertTrue(any(c != products[b, a] for (a, b), c in products.items()))
        for indexing in ("scalar@v1", "multiplicity@v2"):
            keys = KIT.coordinate_universe(labels, "0", N, indexing=indexing, braided=False)
            self.assertEqual(len(keys["F"]), 5**3)
            self.assertEqual(keys["R"], [])
            spec = KIT.presentation(labels, "0", N, dict.fromkeys(keys["F"], {"rat": [1, 1]}), indexing=indexing)
            category_contract.validate_complete_spec_v3(spec, braided=False)


class ResearchInputOwnershipTest(unittest.TestCase):
    def test_preparation_releases_parsed_supplied_and_constructor_inputs(self):
        from autotqft.verification.category_test import matrix_c2

        class Tracked(dict):
            pass

        class BeforeVerification(Exception):
            pass

        spec = matrix_c2()
        witness = {"note": "arbitrary intake witness; computation intentionally not started"}
        references = []

        def track(value):
            result = Tracked(value)
            references.append(weakref.ref(result))
            return result

        def read(*args, **kwargs):
            return dict(spec=track(copy.deepcopy(spec)), splitting_basis=track(witness))

        def parameter(*args):
            return track({"unused": "constructor parameter"}), {"recorded": "source"}

        def construct(value):
            resolved = track(copy.deepcopy(spec))
            return (resolved, "complete-exact-nfr-presentation@v1",
                    track({"body": {"spec": resolved, "note": "needed for retention"}}),
                    track({"splitting_basis": track(witness)}))

        def stop(raw, **options):
            self.assertTrue(references)
            self.assertTrue(all(reference() is None for reference in references),
                            "expanded preparation state survived into verification")
            self.assertEqual(json.loads(raw), spec)
            self.assertEqual(json.loads(options["splitting_basis"]), witness)
            self.assertTrue(options["braided"])
            raise BeforeVerification

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "input.json").write_bytes(CI.source_bytes(dict(spec=spec, splitting_basis=witness)))
            for supplied in (True, False):
                references.clear()
                row = {"artifact": "input.json"}
                if supplied:
                    row["categorical_profile"] = "braided_fusion_category"
                attempt = SimpleNamespace(stage="verification" if supplied else "completion")
                with self.subTest(supplied=supplied), \
                        patch.object(CI, "loads_source_json", new=read), \
                        patch.object(VALIDATE, "parameter_input", new=parameter), \
                        patch.object(EXECUTION, "resolve_parameter", new=construct), \
                        patch.object(VALIDATE.VERIFICATION, "verify_record", new=stop), \
                        self.assertRaises(BeforeVerification):
                    VALIDATE._verify_input(row, root, root / "proof", attempt)
                self.assertEqual(attempt.stage, "verification")
                self.assertFalse((root / "proof").exists())

            # The direct structured CLI must obey the same preparation
            # lifetime without a Worker or research run around it.
            references.clear()
            with patch.object(CI, "loads_source_json", new=lambda *args, **kwargs: track({})), \
                    patch.object(EXECUTION, "resolve_parameter", new=construct), \
                    patch.object(EXECUTION.VERIFICATION, "verify_record", new=stop), \
                    self.assertRaises(BeforeVerification):
                EXECUTION.main([str(root / "input.json"), str(root / "proof")])
            self.assertFalse((root / "proof").exists())

    def test_comparison_reads_each_needed_presentation_once_without_emitting_bytes(self):
        from autotqft.verification.category_test import matrix_c2
        spec = matrix_c2()
        raw = CI.source_bytes(spec)
        proof = VALIDATE.VERIFICATION.verify_record(raw, braided=True)
        self.assertEqual(proof.outcome, "PROVED")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            destination = root / "verification" / "0001"
            destination.mkdir(parents=True)
            RECORD.retain(proof, destination / RECORD.FILE)
            (root / "input.json").write_bytes(raw)
            identifier = RECORD.reference(proof)["artifact_id"]
            candidate = dict(candidate_record_id="selected", categorical_profile="braided_fusion_category",
                             artifact="input.json")
            validation = dict(ordinal=1, candidate_record_id="selected", outcome="verifier_positive",
                              verification_proved=True, verification_outcome="PROVED",
                              complete_verification_root="verification/0001", retained_root="verification/0001",
                              verification_record_id=identifier, retained_root_reference=identifier)
            for retained, expected_reads in ((False, 2), (True, 1)):
                with self.subTest(retained=retained), \
                        patch.object(CI, "loads_source_json", wraps=CI.loads_source_json) as read, \
                        patch("autotqft.search.programs.retained.loads_source_json", new=read), \
                        patch.object(CI, "source_bytes", side_effect=AssertionError("comparison serialized its inputs")):
                    if retained:
                        parent = VALIDATE._retained_matrix_parent(SimpleNamespace(run_root=root), identifier, "fusion_category")
                    else:
                        parent = VALIDATE._matrix_parent(root, candidate, validation, "fusion_category")
                    self.assertEqual(parent["complete_spec_raw"], raw)
                    self.assertEqual(sum(call.args[0] == raw for call in read.call_args_list), expected_reads)
            for value in (True, 1.0, 2):
                changed = copy.deepcopy(spec)
                changed["N"][0][3] = value
                (root / "input.json").write_bytes(CI.source_bytes(changed))
                with self.subTest(value=value), self.assertRaisesRegex(VALIDATE.ResearchInputError, "mathematical input"):
                    VALIDATE._matrix_parent(root, candidate, validation, "fusion_category")
            self.assertEqual((destination / RECORD.FILE).read_bytes(), proof.raw)


class MethodDevelopmentAdvertisementTest(unittest.TestCase):
    def test_cold_method_import_does_not_capture_current_mathematics(self):
        # A warm process could hide an import-time dependency on the current
        # helper checkout. This is an owner-boundary check, not a sandbox test.
        code = '''from unittest.mock import patch
import importlib.resources
files = importlib.resources.files
def without_current_helpers(anchor):
    if anchor in ('autotqft.backends', 'autotqft.completion'):
        raise AssertionError('current mathematical helper requested')
    return files(anchor)
with patch('importlib.resources.files', side_effect=without_current_helpers):
    from autotqft.search.programs.method_development import verbs
    from autotqft.search.programs import registry
    description = registry()['method-development'].advertise()
    assert any(v['name'] == 'apply_method' for v in description['verbs'])
'''
        result = subprocess.run([sys.executable, '-B', '-c', code],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_only_new_versions_capture_current_helpers(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp), PROGRAM)
            original_kit = VERBS._python_kit_source()
            changed_kit = original_kit + '\n# new-version helper control\n'
            with patch.object(VERBS, '_python_kit_source', return_value=original_kit) as capture:
                _propose(worker, SOURCE_OK)
            capture.assert_called_once_with()
            before = copy.deepcopy(worker.ledger['method_development'])
            request = {'name': 'cyclic-pointed', 'python_source': SOURCE_OK + '\n# revised method\n',
                       'rationale': 'New versions select current helpers; recorded versions do not.'}
            with patch.object(VERBS, 'resource_files', side_effect=FileNotFoundError('current helper unavailable')):
                with self.assertRaises(FileNotFoundError):
                    _call(worker, 'revise_method', request)
                self.assertEqual(worker.ledger['method_development'], before)
                self.assertFalse((worker.run_root / 'method-experiments/cyclic-pointed/v0002').exists())
                self.assertEqual(_call(worker, 'read_method', {'name': 'cyclic-pointed'})['helpers']['kit.py'],
                                 original_kit)
            with patch.object(VERBS, '_python_kit_source', return_value=changed_kit) as capture:
                self.assertEqual(_call(worker, 'revise_method', request)['version'], 2)
                self.assertEqual(_call(worker, 'read_method', {'name': 'cyclic-pointed'})['helpers']['kit.py'],
                                 changed_kit)
                self.assertEqual(_call(worker, 'read_method', {'name': 'cyclic-pointed', 'version': 1})['helpers']['kit.py'],
                                 original_kit)
            capture.assert_called_once_with()
            self.assertEqual(worker.ledger['method_development']['experiments'], [])
            self.assertEqual(worker.ledger['candidates'], [])

    def test_report_and_history_reads_do_not_require_execution_sources(self):
        grant = {"backends": ["python", "julia"], "seconds": 60,
                 "memory_bytes": 2 * 1024**3, "output_bytes": 1048576}
        for language in ("python", "julia"):
            with self.subTest(language=language), tempfile.TemporaryDirectory() as tmp, \
                    patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
                producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
                statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
                statement.pop("max_rank")
                source = "def construct(p):\n    return p\n" if language == "python" else "construct(p) = p"
                _call(producer, "propose_method", {"name": "report", "statement": statement,
                    language + "_source": source, "rationale": "Read the result independently of execution inputs."})
                executor = CONFINED if language == "python" else VERBS.JULIA
                function = "isolated_python" if language == "python" else "isolated_julia"
                with patch.object(executor, function, return_value=(
                        {"status": "completed", "exit_code": 0}, {"output-spec.json": b'{"n":2}'})):
                    run = _call(producer, "run_method", {"name": "report", "slots": 2,
                        "parameters": [{"n": 2}, {"n": 3}]})
                reference = run["experiments"][1]["reference"]
                producer.checkpoint()
                original = {p: p.read_bytes() for p in producer.run_root.rglob("*") if p.is_file()}
                consumer = WORKER.Worker(Path(tmp) / "consumer", PROGRAM)
                consumer_before = copy.deepcopy(consumer.ledger)
                for worker, selection in ((producer, {"name": "report"}),
                        (consumer, {"method_root": "producer", "name": "report", "version": 1})):
                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                            patch.object(executor, function, side_effect=AssertionError("inspection executed")):
                        selected = dict(selection, report_reference=reference, start=50, limit=1)
                        full = _call(worker, "read_method", dict(selected, include_source=True))
                        self.assertEqual(full["source"], source)
                        self.assertTrue(full["helpers"])
                        self.assertTrue(full["source_included"])
                        brief = _call(worker, "read_method", selected)
                        self.assertEqual(brief, {**{k: v for k, v in full.items()
                            if k not in ("source", "helpers")}, "source_included": False})
                        self.assertEqual(brief["historical_outcomes"], {"research_report": 2})
                        self.assertEqual(brief["experiments"][0]["report"]["data"], {"n": 2})
                        self.assertEqual(_call(worker, "read_method", dict(selection,
                            report_reference=""))["source"], source)
                        read = VERBS.EVIDENCE_FILES.read_regular
                        def unavailable_code(path):
                            if Path(path).name in {"method.py.txt", "method.jl.txt", "kit.py.txt", "SpecIO.jl"}:
                                raise OSError("controlled unavailable execution input")
                            return read(path)
                        with patch.object(VERBS.EVIDENCE_FILES, "read_regular", side_effect=unavailable_code):
                            self.assertEqual(_call(worker, "read_method", selected), brief)
                            history = _call(worker, "read_method", dict(selection, include_source=False, limit=1))
                            self.assertEqual(history["historical_outcomes"], {"research_report": 2})
                            self.assertEqual(history["experiments_page"]["total_count"], 2)
                            self.assertNotIn("source", history)
                            _refused(self, worker, "read_method", dict(selected, include_source=True), "invalid_request")
                        for invalid in (0, 1, "false", None, []):
                            _refused(self, worker, "read_method", dict(selected, include_source=invalid), "invalid_request")
                self.assertEqual(original, {p: p.read_bytes() for p in producer.run_root.rglob("*") if p.is_file()})
                self.assertEqual(consumer.ledger, consumer_before)

    def test_native_helpers_are_recorded_mathematics_not_the_verifier(self):
        grant = {"backends": ["julia"], "seconds": 60,
                 "memory_bytes": 2 * 1024**3, "output_bytes": 1048576}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
            worker = WORKER.Worker(Path(tmp), PROGRAM)
            _call(worker, "propose_method", {"name": "native", "statement": STATEMENT,
                "julia_source": "construct(p) = p", "rationale": "Frozen construction helper control."})
            viewed = _call(worker, "read_method", {"name": "native"})
            self.assertEqual(set(viewed["helpers"]), set(VERBS._JULIA_HELPERS))
            self.assertNotIn("Verify.jl", viewed["helpers"])
            self.assertNotIn("CyclicNearGroupInvariantArtifact.jl", viewed["helpers"])
            for name, raw in VERBS._julia_helpers(Path(tmp) / "method-experiments/native/v0001").items():
                self.assertEqual(raw, (VERBS._JULIA_SOURCE / name).read_bytes())

    def test_old_native_helpers_reuse_the_actual_recorded_bundle(self):
        grant = {"backends": ["julia"], "seconds": 60,
                 "memory_bytes": 2 * 1024**3, "output_bytes": 1048576}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
            statement.pop("max_rank")
            _call(producer, "propose_method", {"name": "native", "statement": statement,
                "julia_source": "construct(p) = p", "rationale": "Original codec-only method."})
            directory = producer.run_root / "method-experiments/native/v0001"
            for name in set(VERBS._JULIA_HELPERS) - {"SpecIO.jl", "Exact.jl"}:
                (directory / name).unlink()
            producer.checkpoint()
            original = {p: p.read_bytes() for p in producer.run_root.rglob("*") if p.is_file()}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                    patch.object(VERBS, "_JULIA_SOURCE", Path("/not-a-current-checkout")), \
                    patch.object(VERBS.JULIA, "isolated_julia", return_value=(
                        {"status": "completed", "exit_code": 0}, {"output-spec.json": b'{"n":2}'})) as execute:
                consumer = WORKER.Worker(Path(tmp) / "consumer", PROGRAM)
                selection = {"method_root": "producer", "name": "native", "version": 1}
                viewed = _call(consumer, "read_method", selection)
                self.assertEqual(set(viewed["helpers"]), {"SpecIO.jl", "Exact.jl"})
                result = _call(consumer, "apply_method", dict(selection, slots=1, parameters=[{"n": 2}]))
                self.assertEqual(result["experiments"][0]["classification"], "research_report")
                supplied = execute.call_args.args[1]
                self.assertEqual(set(supplied), {"parameters.json", "SpecIO.jl", "Exact.jl"})
                for name in ("SpecIO.jl", "Exact.jl"):
                    self.assertEqual(supplied[name], original[directory / name])
            self.assertEqual(original, {p: p.read_bytes() for p in original})

    def test_malformed_native_helper_refuses_before_reuse_mutation(self):
        grant = {"backends": ["julia"], "seconds": 60,
                 "memory_bytes": 2 * 1024**3, "output_bytes": 1048576}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            _call(producer, "propose_method", {"name": "native", "statement": STATEMENT,
                "julia_source": "construct(p) = p", "rationale": "Bad native-helper input control."})
            producer.checkpoint()
            helper = producer.run_root / "method-experiments/native/v0001/CyclicNearGroupCuntzCategory.jl"
            helper.write_bytes(b"\xff")
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                    patch.object(VERBS.JULIA, "isolated_julia", side_effect=AssertionError("bad input executed")):
                consumer = WORKER.Worker(Path(tmp) / "consumer", PROGRAM)
                _refused(self, consumer, "apply_method", {
                    "method_root": "producer", "name": "native", "version": 1,
                    "slots": 1, "parameters": [{"n": 2}]}, "invalid_request")
                self.assertEqual(consumer.ledger["method_development"]["reuses"], [])
                self.assertEqual(consumer.ledger["method_development"]["experiments"], [])
                self.assertFalse((consumer.run_root / "method-experiments/reused").exists())

    def test_history_pages_preserve_complete_accounting_and_report_selection(self):
        """Paging changes the view, never the experiment domain or a recorded outcome."""
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            receiver = WORKER.Worker(Path(tmp) / "receiver", PROGRAM)
            _propose(worker, SOURCE_OK)
            state = worker.ledger["method_development"]
            for ordinal in range(1, 36):
                state["experiments"].append({
                    "name": "cyclic-pointed", "version": 1, "experiment": ordinal,
                    "reference": "v0001/%04d" % ordinal, "input": {"n": 2},
                    "classification": "implementation_failure", "reason": "recorded diagnostic",
                    "reuse_of": None, "path": "method-experiments/cyclic-pointed/v0001/experiments/%04d" % ordinal})
            report = state["experiments"][-1]
            report.update(classification="research_report", report_bytes=11)
            report_path = worker.run_root / report["path"] / "report.json"
            report_path.parent.mkdir(parents=True)
            report_path.write_bytes(b'{"value":4}')
            # Unrelated versions/reuses must affect neither counts nor pages.
            state["experiments"].extend((dict(report, version=2), dict(report, reuse_of="elsewhere:m@v1")))
            worker.checkpoint()
            original = {p: p.read_bytes() for p in worker.run_root.rglob("*") if p.is_file()}
            selections = ((worker, "feedback", {"name": "cyclic-pointed"}, "counts"),
                          (worker, "read_method", {"name": "cyclic-pointed"}, "historical_outcomes"),
                          (receiver, "read_method", {"method_root": "producer", "name": "cyclic-pointed", "version": 1},
                           "historical_outcomes"))
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(worker.run_root)}), \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("history executed")):
                for consumer, verb, selection, count_key in selections:
                    with self.subTest(verb=verb, prior=consumer is receiver):
                        first = _call(consumer, verb, selection)
                        self.assertEqual(len(first["experiments"]), 16)
                        self.assertEqual(first["experiments_page"], {
                            "start": 1, "returned_count": 16, "total_count": 35, "next_start": 17})
                        seen, start = [], 1
                        while start is not None:
                            page = _call(consumer, verb, dict(selection, start=start, limit=7))
                            self.assertEqual(page[count_key], {"implementation_failure": 34, "research_report": 1})
                            seen.extend(row["reference"] for row in page["experiments"])
                            start = page["experiments_page"]["next_start"]
                        self.assertEqual(seen, ["v0001/%04d" % i for i in range(1, 36)])
                        selected = _call(consumer, verb, dict(selection, report_reference=report["reference"]))
                        self.assertEqual(len(selected["experiments"]), 1)
                        self.assertEqual(selected["experiments"][0]["report"]["data"], {"value": 4})
                        self.assertEqual(selected["experiments_page"]["start"], 35)
                        empty = _call(consumer, verb, dict(selection, start=36))
                        self.assertEqual(empty["experiments"], [])
                        self.assertIsNone(empty["experiments_page"]["next_start"])
                        for invalid in ({"start": 0}, {"start": True}, {"limit": 0}, {"limit": 33}, {"limit": 1.5}):
                            _refused(self, consumer, verb, dict(selection, **invalid), "invalid_request")
                _refused(self, worker, "feedback", {"name": "cyclic-pointed", "report_reference": "v0001/0001"},
                         "invalid_request")
            self.assertTrue(all(p.read_bytes() == raw for p, raw in original.items()))

    def test_original_history_preserves_its_recorded_diagnosis_without_reexecution(self):
        # Reading research history preserves the original record, including a
        # pre-cutover proof reference. It does not certify or rerun that proof.
        for field in ("verification_record_id", "verification_receipt_id"):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
                receiver = WORKER.Worker(Path(tmp) / "receiver", PROGRAM)
                _propose(producer, SOURCE_OK)
                state = producer.ledger["method_development"]
                experiment = dict(name="cyclic-pointed", version=1, experiment=1,
                    reference="v0001/0001", classification="candidate_written",
                    candidate_record_id="candidate-1", reuse_of=None)
                state["experiments"].append(experiment)
                producer.ledger["validations"].append(dict(ordinal=1, candidate_record_id="candidate-1",
                    outcome="verifier_rejection", stage="verification", verification_outcome="DISPROVED",
                    complete_verification_root="verification/0001", **{field: "original-proof"}))
                diagnosis = dict(name=experiment["name"], reference=experiment["reference"], reuse_of=None,
                    validation_ordinal=1, status="diagnosed", outcome="DISPROVED",
                    first_failure="recorded exact equation", **{field: "original-proof"})
                state["diagnoses"].append(diagnosis)
                producer.checkpoint()
                original = {p: p.read_bytes() for p in producer.run_root.rglob("*") if p.is_file()}
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                        patch.object(subprocess, "Popen", side_effect=AssertionError("history reran a method or verifier")):
                    view = _call(receiver, "read_method", {
                        "method_root": "producer", "name": experiment["name"], "version": 1})
                self.assertEqual(view["historical_outcomes"], {"mathematical_counterexample": 1})
                self.assertEqual(view["experiments"][0]["validation"][field], "original-proof")
                self.assertEqual(view["experiments"][0]["diagnosis"], diagnosis)
                self.assertEqual({p: p.read_bytes() for p in original}, original)
                changed = dict(diagnosis, **{field: "different-proof"})
                self.assertIsNone(VERBS._recorded_diagnosis([changed], experiment, producer.ledger["validations"][0]))

    def test_feedback_pages_diagnose_only_selected_rows_without_narrowing_partition(self):
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, PROGRAM)
            _propose(worker, SOURCE_OK)
            state = worker.ledger["method_development"]
            for ordinal in range(1, 36):
                key = "candidate-%d" % ordinal
                state["experiments"].append({"name": "cyclic-pointed", "version": 1, "experiment": ordinal,
                    "reference": "v0001/%04d" % ordinal, "classification": "candidate_written",
                    "candidate_record_id": key, "reuse_of": None})
                worker.ledger["validations"].append({"ordinal": ordinal, "candidate_record_id": key,
                    "outcome": "verifier_rejection", "stage": "verification", "verification_outcome": "DISPROVED",
                    "verification_record_id": "receipt-%d" % ordinal, "complete_verification_root": "verification/%04d" % ordinal})
            worker.ledger["matrix_comparisons"] = [{"ordinal": i, "endpoints": [{"candidate_record_id": "candidate-35"}],
                "supplied_witness": {"untrusted": i}} for i in range(1, 36)]
            selection = {"candidate_record_ids": ["candidate-35"], "categorical_profile": "fusion_category"}
            with patch.object(VERBS, "_diagnose", return_value={"status": "diagnosed"}) as diagnose, \
                    patch.object(VALIDATE, "read_matrix_partition", return_value={"status": "control"}) as partition:
                view = _call(worker, "feedback", {"name": "cyclic-pointed", "start": 17, "limit": 7,
                                                  "selected_partition": selection})
                self.assertEqual([call.args[1]["experiment"] for call in diagnose.call_args_list], list(range(17, 24)))
                self.assertEqual(view["counts"], {"mathematical_counterexample": 35})
                self.assertEqual([row["ordinal"] for row in view["matrix_comparisons"]], list(range(17, 24)))
                self.assertTrue(all("supplied_witness" not in row for row in view["matrix_comparisons"]))
                self.assertEqual(view["matrix_comparisons_page"]["total_count"], 35)
                partition.assert_called_once_with(worker.run_root, **selection)
                diagnose.reset_mock()
                _call(worker, "feedback", {"name": "cyclic-pointed", "start": 36})
                diagnose.assert_not_called()
                before = copy.deepcopy(worker.ledger)
                _refused(self, worker, "feedback", {"name": "cyclic-pointed", "limit": False}, "invalid_request")
                self.assertEqual(worker.ledger, before)

    def test_method_index_pages_both_collections_without_opening_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            receiver = WORKER.Worker(Path(tmp) / "receiver", PROGRAM)
            _propose(producer, SOURCE_OK)
            state = producer.ledger["method_development"]
            method, version = state["methods"][0], state["versions"][0]
            for i in range(34):
                name = "method-" + chr(97 + i // 26) + chr(97 + i % 26)
                state["methods"].append(dict(method, name=name))
                state["versions"].append(dict(version, name=name))
            conclusion = {"name": state["methods"][-1]["name"], "outcome": "withdrawn", "at_version": 1}
            state["methods"][-1]["concluded"] = conclusion
            for method in state["methods"]:
                (producer.run_root / "method-experiments" / method["name"]).mkdir(exist_ok=True)
                VERBS._retain_method_index(producer, method, state["versions"])
            producer.checkpoint()
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                    patch.object(VERBS, "_read_method", side_effect=AssertionError("index opened source")):
                for worker, collection in ((producer, "this_run"), (receiver, "methods")):
                    first = _call(worker, "list_methods", {})
                    self.assertEqual(len(first[collection]), 16)
                    self.assertEqual(first[collection + "_page"]["total_count"], 35)
                    last = _call(worker, "list_methods", {"start": 33, "limit": 3})
                    self.assertEqual(len(last[collection]), 3)
                    self.assertIsNone(last[collection + "_page"]["next_start"])
                    self.assertEqual(last[collection][-1]["concluded"], conclusion)
                    if collection == "methods":
                        self.assertFalse(last[collection][-1]["available"])
                    _refused(self, worker, "list_methods", {"start": -1}, "invalid_request")
                    advertised = worker.registry[PROGRAM].advertise()
                    for verb in ("feedback", "read_method", "list_methods"):
                        parameters = next(row["parameters"] for row in advertised["verbs"] if row["name"] == verb)
                        self.assertEqual(parameters["properties"]["limit"]["maximum"], 32)
                        self.assertEqual(parameters["properties"]["start"]["minimum"], 1)

    def test_retained_comparison_requires_a_run_root_before_accounting(self):
        worker = WORKER.Worker(None, PROGRAM)
        request = {"presentation_ids": ["verification-receipt-sha256-" + "0"*64]*2,
                   "categorical_profile": "fusion_category", "seconds": 1}
        with patch.object(VALIDATE, "retained_roots", side_effect=AssertionError("no authorized output root")), \
                patch.object(PAIR, "compare_inputs", side_effect=AssertionError("no accounting root")) as compare:
            _refused(self, worker, "compare_matrix", request, "invalid_request")
        compare.assert_not_called()
        self.assertNotIn("matrix_comparisons", worker.ledger)

    def test_generated_witness_report_is_input_not_comparison_authority(self):
        witness = {"target_presentation_id": "generated", "target_to_source_labels": {"x": "x"},
                   "target_basis_gauge": {"x|x|x": [[{"rat": [1, 1]}]]}}
        annotated = dict(witness, derivation="Untrusted research explanation",
                         elapsed_seconds=0.25, outcome="EQUIVALENT")
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            _propose(worker, "def construct(p):\n    return " + repr(annotated),
                     name="gauge", statement=statement)
            report, = _call(worker, "run_method", {"name": "gauge", "slots": 1,
                                                   "parameters": [{"n": 2}]})["experiments"]
            worker.ledger["candidates"] = [{"candidate_record_id": key}
                                            for key in ("generated", "constructed")]
            worker.ledger["validations"] = [{"candidate_record_id": key, "ordinal": i}
                for i, key in enumerate(("generated", "constructed"), 1)]
            request = dict(presentation_ids=["generated", "constructed"],
                           categorical_profile="fusion_category", seconds=1,
                           supplied_witness=report["path"])
            validator = VERBS.jsonschema.Draft202012Validator(VALIDATE.compare_matrix.parameters)
            validator.validate(request)
            validator.validate(dict(request, supplied_witness=witness))
            with patch.object(VALIDATE, "candidate_outcome", return_value=(
                    "complete_verified_identity_unresolved", {"ordinal": 1})), \
                    patch.object(VALIDATE, "_matrix_parent", side_effect=ValueError("no original proof")) as parent, \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("report granted a proof")):
                result = _call(worker, "compare_matrix", request)
            parent.assert_called_once()
            self.assertNotIn("supplied_witness", result)
            self.assertEqual(worker.ledger["matrix_comparisons"][0]["supplied_witness"], witness)
            self.assertNotIn("supplied_witness", worker.dispatch("ledger", {})["matrix_comparisons"][0])
            self.assertEqual(json.loads((Path(root) / "worker/ledger.json").read_bytes())[
                "matrix_comparisons"][0]["supplied_witness"], witness)
            self.assertEqual((result["outcome"], result["stage"]), ("unresolved", "parents"))
            self.assertIsNone(result["record"])
            report_file = Path(root) / report["path"] / "report.json"
            original = report_file.read_bytes()
            self.assertEqual(json.loads(original), annotated)
            for wrong in ("unrecorded/report", str(report_file), report["path"] + "/../other"):
                _refused(self, worker, "compare_matrix", dict(request, supplied_witness=wrong), "invalid_request")
            # The same owning reader serves method feedback, method inputs and
            # comparison. A verdict label, bad JSON or approximate gauge is not
            # an exact witness; no pair attempt is registered for these inputs.
            approximate = CI.copy_exact(witness)
            approximate["target_basis_gauge"]["x|x|x"] = [[1.0]]
            wrong_target = dict(witness, target_presentation_id="foreign")
            for value in (b"{", b"null", b"[]", b'"not a witness"',
                          b'{"outcome":"EQUIVALENT"}', b'{"value":NaN}',
                          json.dumps(approximate).encode(), json.dumps(wrong_target).encode()):
                report_file.write_bytes(value)
                _refused(self, worker, "compare_matrix", request, "invalid_request")
            report_file.write_bytes(original)
            for wrong in (approximate, wrong_target, annotated):
                _refused(self, worker, "compare_matrix", dict(request, supplied_witness=wrong), "invalid_request")
            self.assertEqual(len(worker.ledger["matrix_comparisons"]), 1)
            clock, offset, reader = time.monotonic, [0.0], VERBS.read_report

            def delayed_read(*args):
                result = reader(*args)
                offset[0] = 2.0  # deterministic input-cost injection, no sleep
                return result

            with patch.object(VALIDATE.time, "monotonic", side_effect=lambda: clock() + offset[0]), \
                    patch.object(VERBS, "read_report", side_effect=delayed_read), \
                    patch.object(VALIDATE, "candidate_outcome", return_value=(
                        "complete_verified_identity_unresolved", {"ordinal": 1})), \
                    patch.object(VALIDATE, "_matrix_parent", side_effect=AssertionError("expired before parent read")):
                expired = _call(worker, "compare_matrix", request)
            self.assertEqual((expired["outcome"], expired["stage"], expired["reason"]),
                             ("unresolved", "parents", "TimeoutError"))
            self.assertEqual(report_file.read_bytes(), original)

    def test_cross_program_comparison_still_requires_original_proofs(self):
        # Dispatch only: synthetic positive metadata must not supply proof.
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            worker.ledger["candidates"] = [
                {"candidate_record_id": key, "program": program}
                for key, program in (("generated", PROGRAM), ("constructed", "stacking"))]
            worker.ledger["validations"] = [{"candidate_record_id": key, "ordinal": i}
                for i, key in enumerate(("generated", "constructed"), 1)]
            request = dict(presentation_ids=["generated", "constructed"],
                           categorical_profile="braided_fusion_category", seconds=1)
            for caller in (PROGRAM, "stacking"):
                for state in ("complete_verified_identity_unresolved", "terminal_complete_verified_identity"):
                    with patch.object(VALIDATE, "candidate_outcome", return_value=(state, {"ordinal": 1})), \
                            patch.object(VALIDATE, "_matrix_parent", side_effect=PAIR.MatrixPairEquivalenceRejected("missing original proof")) as parent, \
                            patch.object(PAIR, "compare_inputs", side_effect=AssertionError("unproved pair")) as compare:
                        result = worker.dispatch(caller + ".compare_matrix", request)
                    parent.assert_called_once()
                    compare.assert_not_called()
                    self.assertEqual((result["outcome"], result["stage"]), ("unresolved", "parents"))
                    self.assertIn("missing original proof", result["reason"])
                    self.assertIsNone(result["record"])
                    self.assertEqual(result["artifacts"], {})
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch(caller + ".compare_matrix", request)  # no positive metadata
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch(caller + ".compare_matrix", dict(request, presentation_ids=["generated", "foreign"]))

    def test_literal_grant_covers_the_whole_matrix_output(self):
        spec = {"labels": ["1"], "F": {}, "R": {}}
        limits = {"max_literal_degree": 128, "max_literal_bits": 512}
        large = {"coeffs": [1 << 392] + [0] * 127 + [1],
                 "root_order": "real_imag_lex_exact@v1", "root_index": 1}
        # These are intake controls, not irreducibility or category proofs.
        for table in ("F", "R"):
            value = {**spec, table: {"1": large}}
            self.assertIsNotNone(VERBS._literal_bounds(value))
            self.assertIsNone(VERBS._literal_bounds(value, **limits))
        for name, auxiliary in (
                ("splitting_basis", {"fusion_basis": {"indexing": "multiplicity@v2",
                    "channels": [{"injections": [[[large]]]}]}}),
                ("near_group_source", {"b": [large]}),
                ("coefficient_coordinates", {"fields": [{"polynomial": ["0/1"] * 129}],
                                             "values": [[large, str(1 << 392) + "/1"]]})):
            with self.subTest(auxiliary=name):
                self.assertIsNotNone(VERBS._literal_bounds(spec, **{name: auxiliary}))
                self.assertIsNone(VERBS._literal_bounds(spec, **{name: auxiliary}, **limits))
        for rejected in ({"rat": [1 << 512, 1]}, {"coeffs": [1] * 130}):
            self.assertIsNotNone(VERBS._literal_bounds({**spec, "F": {"1": rejected}}, **limits))

    def test_source_theorem_input_and_literal_limits(self):
        spec = {"labels": ["1"], "F": {}, "R": {}}
        self.assertIsNone(VERBS._literal_bounds(spec, near_group_source={"a": [{"rat": [1, 1]}]}))
        for literal in ({"rat": [1 << 257, 1]}, {"coeffs": [1] * 66}):
            self.assertIn("near_group_source", VERBS._literal_bounds(
                spec, near_group_source={"b": [literal]}))
        description = VERBS.CONVENTIONS["near_group_source"]
        self.assertIn("complete", description)
        self.assertIn("nonresult", description)

    def test_auxiliary_limits_select_mathematics_not_annotations(self):
        spec = {"labels": ["1"], "F": {}, "R": {}}
        note = {"rat": "an annotation, not a coefficient", "coeffs": [0] * 100,
                "polynomial": [0] * 100, "counter": 1 << 1024}
        source = dict(group_orders=[], pairing=[[{"rat": [1, 1]}]],
                      a=[{"rat": [1, 1]}], b=[{"rat": [-1, 1]}], c={"rat": [1, 1]},
                      note=note, diagnostic_seconds=0.125)
        splitting = dict(note=note,
            simple_modules=[dict(label="1", vector_space_dimension=1, note=note)],
            fusion_basis=dict(indexing="multiplicity@v2", note=note,
                channels=[dict(labels=["1"] * 3, injections=[[[{"rat": [1, 1]}]]], note=note)]),
            graded_associator=dict(multiplication_table=[[0]], unit=0,
                object_grades={"1": [0]}, values=[[[{"rat": [1, 1]}]]], note=note))
        self.assertIsNone(VERBS._literal_bounds(spec, near_group_source=source, splitting_basis=splitting))
        # Every selected numerical field remains bounded; these controls do not
        # assert that the proposed source or basis satisfies its mathematics.
        large = {"rat": [1 << 257, 1]}
        for name, value in (("group_orders", [1 << 257]), ("pairing", [[large]]),
                            ("a", [large]), ("b", [large]), ("c", large)):
            with self.subTest(source_field=name):
                self.assertIn("near_group_source", VERBS._literal_bounds(
                    spec, near_group_source={**source, name: value}))
        for basis in ({"simple_modules": [{"vector_space_dimension": 1 << 257}]},
                      {"fusion_basis": {"indexing": "scalar@v1", "channels": [{"injection": [[large]]}]}},
                      {"fusion_basis": {"indexing": "multiplicity@v2", "channels": [{"injections": [[[large]]]}]}},
                      *({"graded_associator": {name: value}} for name, value in (
                          ("multiplication_table", [[1 << 257]]), ("unit", 1 << 257),
                          ("object_grades", {"1": [1 << 257]}), ("values", [[[large]]])))):
            with self.subTest(splitting_field=basis):
                self.assertIn("splitting_basis", VERBS._literal_bounds(spec, splitting_basis=basis))

    def test_coordinate_input_literal_limits(self):
        spec = {"labels": ["1"], "F": {}, "R": {}}
        self.assertIsNone(VERBS._literal_bounds(spec, coefficient_coordinates={"fields": [], "values": []}))
        for coordinates in ({"fields": [{"polynomial": ["0/1"] * 66}]},
                            {"values": [[{"rat": [1, 1]}, str(1 << 257) + "/1"]]},
                            {"values": [[{"rat": [1, 1]}, "1/" + "1" * 600]]},
                            {"fields": [{"root": {"coeffs": [1 << 257, 0, 1]}}]}):
            with self.subTest(coordinates=coordinates):
                self.assertIn("coefficient_coordinates", VERBS._literal_bounds(spec, coefficient_coordinates=coordinates))

    def test_incomplete_feedback_covers_both_profiles_and_indexings(self):
        from autotqft.search.deligne_test import _z2
        from autotqft.search.deligne_test import MatrixDeligneTest
        def source(spec, braided):
            return ("from autotqft_method_kit import presentation\ndef construct(p):\n    s = " + repr(spec) +
                    "\n    return presentation(s['labels'], s['unit'], s['N'], s['F'], " +
                    ("s['R']" if braided else "None") + ", indexing=s['indexing'])")
        for original in (_z2(), MatrixDeligneTest._rational_control()):
            for owner in (FUSION, BRAIDED):
                spec = copy.deepcopy(original)
                if not owner.braided:
                    spec["R"] = {}
                missing = next(iter(spec["F"]))
                spec["F"].pop(missing)  # Includes a required zero in the matrix control.
                suffix = "|1|1|1|1" if spec["indexing"] == "multiplicity@v2" else ""
                spec["F"]["1|x|1|x|x|x" + suffix] = {"rat": [1, 1]}
                statement = dict(STATEMENT, output_profile=owner.PRESENTATION_PROFILE)
                with self.subTest(indexing=spec["indexing"], profile=owner.PRESENTATION_PROFILE), tempfile.TemporaryDirectory() as root:
                    worker = WORKER.Worker(root, PROGRAM)
                    _propose(worker, source(spec, owner.braided), name="missing-channel", statement=statement)
                    # Execute the actual helper and source; no mocked output or
                    # mathematical verdict. Non-macOS uses the same test driver.
                    with patch.object(VERBS.CONFINED, "isolated_python", wraps=(
                            CONFINED.isolated_python if CONFINED_AVAILABLE else _unconfined_python_for_tests)), \
                            patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("incomplete data reached verification")) as verify:
                        run = _call(worker, "run_method", {"name": "missing-channel", "slots": 1, "parameters": [{"n": 2}]})
                    verify.assert_not_called()
                    row, = run["experiments"]
                    self.assertEqual((row["classification"], run["candidates"], run["slots_charged"]), ("invalid_output", [], 1))
                    diagnostics = row["coordinate_diagnostics"]
                    self.assertEqual(set(diagnostics), {"F"})
                    self.assertEqual(diagnostics["F"]["missing_count"], 1)
                    self.assertEqual(diagnostics["F"]["missing_examples"], [missing])
                    self.assertEqual(diagnostics["F"].get("unexpected_count", 0), 0)
                    with patch.object(subprocess, "Popen", side_effect=AssertionError("feedback re-ran work")):
                        feedback = _call(worker, "feedback", {"name": "missing-channel"})
                    self.assertEqual(feedback["experiments"][0]["coordinate_diagnostics"], row["coordinate_diagnostics"])
                    self.assertEqual(feedback["counts"], {"invalid_output": 1})
                    self.assertEqual(worker.ledger["validations"], [])
                    emitted = json.loads((worker.run_root / row["path"] / "spec.json").read_bytes())
                    self.assertEqual((emitted["N"], emitted["F"], emitted["R"]), (spec["N"], spec["F"], spec["R"]))
                    # Matching counts do not excuse an unsupported channel.
                    invalid = copy.deepcopy(original)
                    if not owner.braided:
                        invalid["R"] = {}
                    parts = missing.split("|")
                    parts[4 if spec["indexing"] == "scalar@v1" else 6] = "x" if spec["indexing"] == "scalar@v1" else "3"
                    wrong = "|".join(parts)
                    invalid["F"][wrong] = invalid["F"].pop(missing)
                    _call(worker, "revise_method", {"name": "missing-channel", "python_source": source(invalid, owner.braided),
                                                    "rationale": "Test a forbidden replacement, not a missing coordinate."})
                    with patch.object(VERBS.CONFINED, "isolated_python", wraps=(
                            CONFINED.isolated_python if CONFINED_AVAILABLE else _unconfined_python_for_tests)):
                        rejected = _call(worker, "run_method", {"name": "missing-channel", "slots": 1, "parameters": [{"n": 2}]})
                    row, = rejected["experiments"]
                    self.assertEqual((row["classification"], rejected["candidates"]), ("invalid_output", []))
                    self.assertIn(wrong, row["reason"])
                    self.assertNotIn("coordinate_diagnostics", row)

    def test_failed_output_retention_covers_the_whole_ingestion_boundary(self):
        from autotqft.search.deligne_test import _z2, MatrixDeligneTest

        spec = _z2()
        # Coordinate-only multiplicity-2 control, not a verified category.
        matrix = MatrixDeligneTest._rational_control()
        cases = (
            ("auxiliary", {"spec": spec, "splitting_basis": []}, STATEMENT),
            ("envelope", {"spec": spec, "unexpected": {}}, STATEMENT),
            ("presentation", {"spec": []}, STATEMENT),
            ("coordinates", {**spec, "F": {}}, STATEMENT),
            ("matrix-nfr", {"spec": matrix, "near_group_source": []}, STATEMENT),
            ("matrix-nf", {"spec": {**matrix, "R": {}}, "coefficient_coordinates": []},
             dict(STATEMENT, output_profile=FUSION.PRESENTATION_PROFILE)),
            ("report", {"value": float("nan")}, {**{k: v for k, v in STATEMENT.items() if k != "max_rank"},
                                                   "output_profile": VERBS.REPORT_PROFILE}),
        )
        for reused in (False, True):
            for label, output, statement in cases:
                with self.subTest(reused=reused, boundary=label), tempfile.TemporaryDirectory() as tmp:
                    producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
                    _propose(producer, SOURCE_OK, name="intake", statement=statement)
                    producer.checkpoint()
                    worker = WORKER.Worker(Path(tmp) / "consumer", PROGRAM) if reused else producer
                    request = {"name": "intake", "slots": 1, "parameters": [{"n": 2}]}
                    if reused:
                        request.update(method_root="producer", version=1)
                    raw = json.dumps(output, indent=2).encode()
                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                            patch.object(CONFINED, "isolated_python", return_value=(
                                {"status": "completed", "exit_code": 0}, {"output-spec.json": raw})):
                        reply = _call(worker, "apply_method" if reused else "run_method", request)
                    row, = reply["experiments"]
                    self.assertEqual(row["classification"], "invalid_output")
                    self.assertEqual(reply["candidates"], [])
                    diagnostic = worker.run_root / row["path"] / "spec.json"
                    self.assertEqual(diagnostic.read_bytes(), raw)
                    self.assertFalse(diagnostic.with_name("report.json").exists())
                    self.assertEqual(worker.ledger["validations"], [])
                    feedback_request = {"name": "intake"}
                    if reused:
                        feedback_request.update(method_root="producer", version=1)
                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                            patch.object(subprocess, "Popen", side_effect=AssertionError("feedback executed")):
                        feedback = _call(worker, "feedback", feedback_request)
                    self.assertEqual(feedback["counts"], {"invalid_output": 1})
                    self.assertNotIn("report", feedback["experiments"][0])
                    self.assertEqual(diagnostic.read_bytes(), raw)

    def test_output_retention_preserves_intake_guards_and_single_success_copy(self):
        from autotqft.search.deligne_test import _z2

        cases = (
            (b"{", STATEMENT, "invalid_output", None),
            (b"null", STATEMENT, "invalid_output", None),
            (b" " * (VERBS.MAX_SPEC_BYTES + 1), STATEMENT, "unsupported_output", None),
            (json.dumps({"spec": {}, "splitting_basis": [], "private": os.path.expanduser("~")}).encode(),
             STATEMENT, "invalid_output", None),
            (CI.canonical_bytes(_z2()), STATEMENT, "candidate_written", None),
            (b'{"value":4}', {**{k: v for k, v in STATEMENT.items() if k != "max_rank"},
                                "output_profile": VERBS.REPORT_PROFILE}, "research_report", "report.json"),
        )
        for raw, statement, expected, filename in cases:
            with self.subTest(outcome=expected, bytes=len(raw)), tempfile.TemporaryDirectory() as tmp:
                worker = WORKER.Worker(tmp, PROGRAM)
                _propose(worker, SOURCE_OK, statement=statement)
                with patch.object(CONFINED, "isolated_python", return_value=(
                        {"status": "completed", "exit_code": 0}, {"output-spec.json": raw})):
                    reply = _call(worker, "run_method", {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]})
                row, = reply["experiments"]
                self.assertEqual(row["classification"], expected)
                directory = Path(tmp) / row["path"]
                self.assertFalse((directory / "spec.json").exists())
                if filename:
                    self.assertEqual((directory / filename).read_bytes(), raw)
                else:
                    self.assertFalse((directory / "report.json").exists())
                self.assertEqual(len(reply["candidates"]), int(expected == "candidate_written"))
                self.assertEqual(worker.ledger["validations"], [])

    def test_failed_complete_input_write_does_not_block_later_ingestion(self):
        from autotqft.search.deligne_test import _z2

        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(tmp, PROGRAM)
            _propose(worker, SOURCE_OK)
            write = Path.write_bytes

            def partial_input(path, raw):
                if path.name == "0001-input.json":
                    write(path, raw[:7])
                    raise OSError("controlled incomplete input write")
                return write(path, raw)

            request = {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]}
            with patch.object(CONFINED, "isolated_python", return_value=(
                    {"status": "completed", "exit_code": 0}, {"output-spec.json": CI.canonical_bytes(_z2())})):
                with patch.object(Path, "write_bytes", partial_input):
                    failed = _call(worker, "run_method", request)
                self.assertEqual(failed["experiments"][0]["classification"], "ingestion_failure")
                self.assertEqual(failed["candidates"], [])
                self.assertEqual(worker.ledger["candidates"], [])
                self.assertEqual(list((Path(tmp) / "candidates").iterdir()), [])
                diagnostic = Path(tmp) / failed["experiments"][0]["path"] / "spec.json"
                self.assertEqual(diagnostic.read_bytes(), CI.canonical_bytes(_z2()))
                retry = _call(worker, "run_method", request)
            candidate, = retry["candidates"]
            self.assertEqual(candidate["ordinal"], 1)
            self.assertEqual(retry["experiments"][0]["classification"], "candidate_written")
            self.assertEqual(CI.loads_canonical_document((Path(tmp)/candidate["artifact"]).read_bytes()), _z2())
            self.assertEqual([row["classification"] for row in worker.ledger["method_development"]["experiments"]],
                             ["ingestion_failure", "candidate_written"])
            result = _call(worker, "validate", {"candidate_record_id": candidate["candidate_record_id"]})
            self.assertTrue(result["verification_proved"], result)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("cold read executed")):
                validation = worker.ledger["validations"][-1]
                proof = VALIDATE.read_validation_proof(worker.run_root, validation)
                original = VALIDATE.read_validation_input(candidate, validation, worker.run_root, proof)
            self.assertEqual(original["spec"], _z2())
            self.assertEqual({p.name for p in (Path(tmp) / "candidates").iterdir()}, {"0001-input.json"})

    def test_research_output_replacement_cleans_failed_staging(self):
        # Mutable scratch/metadata publication, not the immutable proof writer.
        old, new = b"original research bytes", b"replacement research bytes"
        write = Path.write_bytes
        for exists in (False, True):
            for failure in ("write", "short_write", "rename"):
                with self.subTest(exists=exists, failure=failure), tempfile.TemporaryDirectory() as tmp:
                    target = Path(tmp) / "output.json"
                    if exists:
                        target.write_bytes(old)

                    def partial(path, raw):
                        count = write(path, raw[:7])
                        if failure == "write":
                            raise OSError("controlled partial write")
                        return count

                    def refuse_rename(path, destination):
                        raise PermissionError("controlled publication failure")

                    operation, replacement = (("replace", refuse_rename) if failure == "rename"
                                              else ("write_bytes", partial))
                    with patch.object(Path, operation, replacement), self.assertRaises(OSError):
                        VERBS.EVIDENCE_FILES.replace_bytes(target, new)
                    self.assertEqual(set(Path(tmp).iterdir()), {target} if exists else set())
                    if exists:
                        self.assertEqual(target.read_bytes(), old)
                    VERBS.EVIDENCE_FILES.replace_bytes(target, new)
                    self.assertEqual(target.read_bytes(), new)
                    self.assertEqual(set(Path(tmp).iterdir()), {target})

    def test_failed_diagnostic_write_leaves_no_partial_output(self):
        from autotqft.search.deligne_test import _z2

        raw = CI.source_bytes({**_z2(), "F": {}})
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(tmp, PROGRAM)
            _propose(worker, SOURCE_OK)
            write = Path.write_bytes

            def partial_diagnostic(path, data):
                if path.name == "spec.json":
                    write(path, data[:7])
                    raise OSError("controlled incomplete diagnostic write")
                return write(path, data)

            request = {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]}
            with patch.object(CONFINED, "isolated_python", return_value=(
                    {"status": "completed", "exit_code": 0}, {"output-spec.json": raw})):
                with patch.object(Path, "write_bytes", partial_diagnostic):
                    failed = _call(worker, "run_method", request)
                row, = failed["experiments"]
                self.assertEqual(row["classification"], "ingestion_failure")
                directory = Path(tmp) / row["path"]
                self.assertEqual(list(directory.iterdir()), [])
                retry = _call(worker, "run_method", request)
            row, = retry["experiments"]
            self.assertEqual(row["classification"], "invalid_output")
            self.assertEqual((Path(tmp) / row["path"] / "spec.json").read_bytes(), raw)
            self.assertEqual(worker.ledger["candidates"], [])
            self.assertEqual(worker.ledger["validations"], [])

    def test_failed_finding_metadata_reuses_the_retained_report_bytes(self):
        raw = b'{"value":"' + b"x" * (128 * 1024) + b'"}'
        statement = {**{k: v for k, v in STATEMENT.items() if k != "max_rank"},
                     "output_profile": VERBS.REPORT_PROFILE}
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(tmp, PROGRAM)
            _propose(worker, SOURCE_OK, statement=statement)
            original = VERBS._write_json

            def fail_finding(path, value):
                if path.name == "FINDING.json":
                    raise OSError("controlled finding publication failure")
                return original(path, value)

            request = {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]}
            write = Path.write_bytes
            writes = []

            def observe_write(path, data):
                if path.name in {"spec.json", "report.json"}:
                    writes.append((path.name, len(data)))
                return write(path, data)

            with patch.object(CONFINED, "isolated_python", return_value=(
                    {"status": "completed", "exit_code": 0}, {"output-spec.json": raw})):
                with patch.object(VERBS, "_write_json", fail_finding), \
                        patch.object(Path, "write_bytes", observe_write):
                    failed = _call(worker, "run_method", request)
                row, = failed["experiments"]
                self.assertEqual(row["classification"], "ingestion_failure")
                directory = Path(tmp) / row["path"]
                self.assertEqual((directory / "spec.json").read_bytes(), raw)
                self.assertEqual({p.name for p in directory.iterdir()}, {"spec.json"})
                self.assertEqual(writes, [("report.json", len(raw))])
                retry = _call(worker, "run_method", request)
            row, = retry["experiments"]
            self.assertEqual(row["classification"], "research_report")
            self.assertEqual((Path(tmp) / row["path"] / "report.json").read_bytes(), raw)
            self.assertEqual(worker.ledger["candidates"], [])
            self.assertEqual(worker.ledger["validations"], [])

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

    def test_literal_limits_are_explicit_launch_authority(self):
        grant = {"backends": ["python"], "seconds": 60,
                 "memory_bytes": 2*1024**3, "output_bytes": 96*1024**2,
                 "max_literal_degree": 128, "max_literal_bits": 512}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
            worker = WORKER.Worker(tmp, PROGRAM)
            first = _call(worker, "describe", {})
            self.assertEqual(first["execution_grant"], grant)
            for key in ("max_literal_degree", "max_literal_bits"):
                self.assertEqual(first["limits"][key], grant[key])
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(dict(grant, max_literal_bits=1024))}):
                self.assertEqual(_call(worker, "describe", {})["execution_grant"], grant)
            _propose(worker, SOURCE_OK)
            _refused(self, worker, "run_method", {"name": "cyclic-pointed", "slots": 1,
                "parameters": [{"n": 2}], "max_literal_degree": 256}, "invalid_request")
        for key in ("max_literal_degree", "max_literal_bits"):
            for invalid in (0, -1, True, 128.0, "128"):
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps({**grant, key: invalid})}):
                    _refused(self, WORKER.Worker("", PROGRAM), "describe", {}, "invalid_request")

    def test_program_is_advertised_served_in_free_exploration_and_refuses_without_run_root(self):
        with tempfile.TemporaryDirectory() as root:
            replies = _serve(root, PROGRAM, [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "method-development.describe", "params": {}},
                {"jsonrpc": "2.0", "id": 3, "method": "method-development.run_method", "params": {"name": "nothing", "slots": 1, "parameters": [{}]}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            program = replies[1]["result"]["programs"][0]
            self.assertEqual(program["name"], PROGRAM)
            self.assertEqual([v["name"] for v in program["verbs"]],
                             ["describe", "list_retained", "qualify_tqft", "read_tqft",
                              "propose_method", "revise_method", "run_method", "validate", "identify", "compare_matrix", "feedback",
                              "conclude_method", "list_methods", "read_method", "apply_method"])
            roles = {v["name"]: v["role"] for v in program["verbs"]}
            self.assertEqual(roles["qualify_tqft"], "validate")
            self.assertEqual(roles["read_tqft"], "knowledge")
            self.assertEqual(roles["run_method"], "propose")
            self.assertEqual(roles["apply_method"], "propose")
            self.assertEqual(roles["validate"], "validate")
            self.assertEqual(roles["identify"], "validate")
            self.assertEqual(roles["compare_matrix"], "validate")
            self.assertEqual(roles["read_method"], "knowledge")
            described = replies[2]["result"]
            self.assertEqual(described["output_profile"], "complete-N/F-or-N/F/R")
            self.assertIn("pentagon", described["conventions"])
            self.assertIn("hexagons", described["conventions"])
            self.assertIn("splitting_basis", described["conventions"])
            self.assertIn("coefficient_coordinates", described["conventions"])
            self.assertIn("research_scope", described["conventions"])
            self.assertIn("specified generator", described["conventions"]["research_scope"])
            guidance = described["conventions"]["research_scope"]
            self.assertIn("before major investment", guidance)
            self.assertIn("permitted internal results", guidance)
            self.assertIn("what new question the next calculation can answer", guidance)
            self.assertIn("respect blind/held-out boundaries", guidance)
            self.assertIn("Different raw F coordinates do not establish inequivalence", guidance)
            self.assertIn("completed host goal does not establish discovery", guidance)
            self.assertIn("known fusion ring does not identify all", guidance)
            self.assertIn("distinct purpose and observable endpoint", guidance)
            self.assertIn("without a new approval or novelty certificate", guidance)
            self.assertIn("novelty never gates exact verification", guidance)
            self.assertIn("presentation(labels, unit, fusion, F, R", described["conventions"]["source_contract"])
            self.assertEqual(set(described["limits"]["output_profiles"]), {
                "complete-exact-nf-presentation@v1",
                "complete-exact-nfr-presentation@v1", "untrusted-research-report"})
            self.assertEqual(described["statement_template"]["output_profile"],
                             "complete-exact-nfr-presentation@v1")
            # The public template must reach the general profile, not impose
            # the old scalar rank/multiplicity restriction on method research.
            statement = dict(described["statement_template"], max_rank=22)
            self.assertEqual(VERBS._statement(statement), statement)
            for retired in ("max_methods_per_run", "max_versions_per_method", "max_experiments_per_version"):
                self.assertNotIn(retired, described["limits"])
            self.assertIn("every admitted experiment", described["limits"]["charging"])
            self.assertEqual(replies[3]["error"]["data"]["class"], "invalid_request")
        worker = WORKER.Worker("", "free-exploration")
        self.assertIn(PROGRAM, {p.manifest["name"] for p in worker._served()})
        with self.assertRaises(WORKER.WorkerRefused):
            _propose(worker, SOURCE_OK)

    def test_proposal_refusals_are_static_and_typed(self):
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, PROGRAM)
            _refused(self, worker, "propose_method", {"name": "Bad Name", "statement": STATEMENT, "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
            _refused(self, worker, "propose_method", {"name": "finite-symmetry", "statement": STATEMENT, "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
            for profile in ("matrix-N/F", "scalar-N/F/R"):
                _refused(self, worker, "propose_method", {"name": "m",
                    "statement": dict(STATEMENT, output_profile=profile),
                    "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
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
            # Keep actual source/helper inputs once; no digest chain or embedded copy.
            self.assertEqual((version_dir / "method.py.txt").read_text(), SOURCE_OK)
            self.assertEqual((version_dir / "kit.py.txt").read_text(), VERBS._python_kit_source())
            self.assertFalse((version_dir / "program.py.txt").exists())
            self.assertFalse((version_dir / "VERSION.json").exists())
            self.assertFalse(any("sha256" in key or key.endswith("_id")
                                 for key in worker.ledger["method_development"]["versions"][0]))
            _refused(self, worker, "propose_method", {"name": "m", "statement": STATEMENT, "python_source": SOURCE_OK, "rationale": "r"}, "invalid_request")
            _refused(self, worker, "revise_method", {"name": "m", "rationale": "nothing changed"}, "invalid_request")
            _refused(self, worker, "run_method", {"name": "m", "slots": 2, "parameters": [{"n": 2}]}, "invalid_request")
            _refused(self, worker, "run_method", {"name": "m", "slots": 1, "parameters": [{"n": 2}], "seconds": 999}, "invalid_request")
            # A finite JSON number is a valid research input. This particular
            # method declares an integer domain, so it records a nonexecuted
            # unsupported input instead of misclassifying JSON transport.
            with patch.object(CONFINED, 'isolated_python', side_effect=AssertionError('out-of-domain input executed')):
                outside = _call(worker, 'run_method', {'name': 'm', 'slots': 1, 'parameters': [{'n': 2.5}]})
            self.assertEqual(outside['experiments'][0]['classification'], 'unsupported_input')
            self.assertEqual(outside['candidates'], [])
            _refused(self, worker, "conclude_method", {"name": "m", "outcome": "success", "rationale": "r"}, "invalid_request")

    def test_candidate_outcome_classes_follow_every_validation(self):
        """A DISPROVED receipt is the only mathematical counterexample; it is never displaced by a later retry."""
        disproved = {"outcome": "verifier_rejection", "stage": "verification",
                     "verification_outcome": "DISPROVED", "verification_record_id": "original-receipt",
                     "complete_verification_root": "verification/0001",
                     "reason": "FiniteSymmetryVerificationRejected: not exactly proved (receipt outcome DISPROVED)"}
        integrity = {"outcome": "verifier_rejection", "stage": "completion",
                     "reason": "FiniteSymmetryCompletionRejected: parameter bytes changed during validation"}
        invalid = {"outcome": "verifier_rejection", "stage": "verification",
                   "verification_outcome": "INPUT_INVALID",
                   "reason": "FiniteSymmetryVerificationRejected: (receipt outcome INPUT_INVALID)"}
        terminal = {"outcome": "verifier_positive_identity_terminal", "stage": "retention"}
        complete = {"outcome": "unsupported", "stage": "identity", "verification_proved": True,
                    "verification_outcome": "PROVED", "verification_record_id": "original-receipt",
                    "complete_verification_root": "verification/0001"}
        self.assertEqual(VERBS.candidate_outcome([])[0], "not_validated")
        self.assertEqual(VERBS.candidate_outcome([disproved])[0], "mathematical_counterexample")
        for field in ("verification_outcome", "verification_record_id", "complete_verification_root"):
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
        self.assertEqual(VERBS.candidate_outcome([dict(complete, outcome="verifier_positive", stage="retention")])[0],
                         "complete_verified_identity_unresolved")
        self.assertEqual(VERBS.candidate_outcome([complete, terminal])[0], "terminal_complete_verified_identity")
        self.assertEqual(VERBS.candidate_outcome([complete, disproved])[0], "mathematical_counterexample")
        self.assertEqual(VERBS.candidate_outcome([integrity, complete])[0], "contract_rejection")
        for field in ("verification_proved", "verification_outcome", "verification_record_id", "complete_verification_root"):
            incomplete = dict(complete)
            incomplete.pop(field)
            self.assertEqual(VERBS.candidate_outcome([incomplete])[0], "unsupported")
        nested = b"[" * 100000 + b"]" * 100000
        self.assertEqual(VERBS._decode_output(nested)[1][0], "invalid_output")
        self.assertIn("deeply", VERBS._decode_output(nested)[1][1])
        self.assertEqual(VERBS._decode_output(b"null")[1][1][:24], "the method returned null")
        self.assertEqual(VERBS._decode_output(b'{"a": 1, "a": 2}')[1][0], "invalid_output")
        self.assertEqual(VERBS.candidate_outcome([{"outcome": "unsupported"}])[0], "unsupported")
        self.assertEqual(VERBS.candidate_outcome([{"outcome": "unresolved"}])[0], "unresolved")


    def test_backend_failure_reason_reaches_feedback_without_a_candidate(self):
        """Runtime diagnostics survive the public loop without acquiring validity."""
        cases = (
            ({"status": "resource_limit", "exit_code": -24,
              "reason": "Process exited with SIGXCPU; configured CPU allowance: 180 CPU-seconds."},
             b"", "resource_stop", "SIGXCPU"),
            ({"status": "resource_limit", "reason": "Julia runtime probe timed out."},
             b"", "resource_stop", "Julia runtime probe timed out"),
            ({"status": "resource_limit", "reason": "Sampled RSS exceeds allowance: 4096 > 1024 bytes."},
             b"", "resource_stop", "Sampled RSS"),
            ({"status": "resource_limit"},
             b"", "resource_stop", "specific cause unavailable"),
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
                    retained = json.loads((Path(root) / "worker/ledger.json").read_text())[
                        "method_development"]["experiments"][-1]
                    self.assertEqual(retained["reason"], row["reason"])
                    feedback = _call(worker, "feedback", {"name": "cyclic-pointed"})
                    self.assertEqual(feedback["experiments"][-1]["reason"], row["reason"])
                    history = _call(worker, "read_method", {"name": "cyclic-pointed"})
                    self.assertEqual(history["experiments"][-1]["reason"], row["reason"])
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
            self.assertNotIn(os.path.expanduser("~"), (Path(root)/"worker"/"ledger.json").read_text())
            self.assertEqual(run["candidates"], [])
            self.assertEqual(worker.ledger["validations"], [])


    def test_method_publication_failure_preserves_state_and_allows_retry(self):
        """Definition, revision and reuse publish complete inputs before recording them."""
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        grant = {"backends": ["python", "julia"], "seconds": 10,
                 "memory_bytes": 2 * 1024**3, "output_bytes": 1048576}
        sources = {"python": 'def construct(p):\n    return {"value": 4}\n',
                   "julia": 'construct(p) = Dict("value" => 4)\n'}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
            for language, source in sources.items():
                producer = WORKER.Worker(Path(tmp) / ("producer-" + language), PROGRAM)
                definition = {"name": "report", "statement": statement,
                              language + "_source": source, "rationale": "bounded report control"}
                _call(producer, "propose_method", definition)
                producer.checkpoint()
                original = {p: p.read_bytes() for p in producer.run_root.rglob('*') if p.is_file()}
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                    for verb in ("propose_method", "revise_method", "apply_method"):
                        with self.subTest(language=language, verb=verb):
                            worker = WORKER.Worker(Path(tmp) / (language + "-" + verb), PROGRAM)
                            params = dict(definition)
                            relative = "method-experiments/report/v0001"
                            if verb == "revise_method":
                                _call(worker, "propose_method", definition)
                                params = {"name": "report", language + "_source": source.replace("4", "5"),
                                          "rationale": "change the report value"}
                                relative = "method-experiments/report/v0002"
                            elif verb == "apply_method":
                                params = {"method_root": producer.run_root.name, "name": "report", "version": 1,
                                          "slots": 1, "parameters": [{"n": 2}]}
                                relative = "method-experiments/reused/%s/report/v0001" % producer.run_root.name
                            target = worker.run_root / relative
                            state = VERBS._state(worker)
                            VERBS._grant(worker)
                            before = copy.deepcopy(state)
                            old_files = {p: p.read_bytes() for p in (worker.run_root / "method-experiments").rglob('*')
                                         if p.is_file()}
                            write_bytes = Path.write_bytes

                            def interrupted(path, raw):
                                if path.name == "STATEMENT.json":
                                    raise OSError("injected method publication failure")
                                return write_bytes(path, raw)

                            executor = VERBS.JULIA if language == "julia" else CONFINED
                            entry = "isolated_julia" if language == "julia" else "isolated_python"
                            with patch.object(executor, entry, return_value=(
                                    {"status": "completed", "exit_code": 0},
                                    {"output-spec.json": b'{"value":4}'})) as execute:
                                with patch.object(Path, "write_bytes", interrupted), self.assertRaises(OSError):
                                    _call(worker, verb, params)
                                execute.assert_not_called()
                                worker.checkpoint()
                                self.assertEqual(len(state["methods"]), len(before["methods"]))
                                self.assertEqual(state, before)
                                self.assertEqual(json.loads((worker.run_root / "worker/ledger.json").read_text())
                                                 ["method_development"], before)
                                self.assertFalse(target.exists())
                                self.assertEqual(list(target.parent.glob(".method-*")), [])
                                self.assertTrue(all(p.read_bytes() == raw for p, raw in old_files.items()))
                                result = _call(worker, verb, params)
                                if verb == "apply_method":
                                    execute.assert_called_once()
                                    self.assertEqual(result["inputs"], 1)
                                    self.assertEqual(result["experiments"][0]["classification"], "research_report")
                                    self.assertEqual(result["experiments"][0]["reference"], "v0001/0001")
                                else:
                                    execute.assert_not_called()
                                    self.assertEqual(result["version"], 2 if verb == "revise_method" else 1)
                                self.assertEqual(worker.ledger["candidates"], [])
                                self.assertEqual(worker.ledger["validations"], [])
                            self.assertTrue(all(p.read_bytes() == raw for p, raw in original.items()))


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

    def test_category_names_share_output_bytes_not_coefficient_limits(self):
        from autotqft.verification.category_test import c2
        spec = c2()
        names = {"1": "unit-" + "𝟙" * 70, "x": "e\u0301" * 80}
        spec.update(labels=[names[name] for name in spec["labels"]], unit=names[spec["unit"]],
                    N=[[names[a], names[b], names[c], n] for a, b, c, n in spec["N"]],
                    ring="research ring description " * 20, cat="research category description " * 20)
        for table in ("F", "R"):
            spec[table] = {"|".join(names[name] for name in key.split("|")): value
                           for key, value in spec[table].items()}
        with tempfile.TemporaryDirectory() as temporary:
            worker = WORKER.Worker(temporary, PROGRAM)
            _propose(worker, "def construct(p):\n    return " + repr(spec), name="long-labels")
            run, validations = _run_and_validate(worker, "long-labels", [{"n": 2}], identify=False)
            self.assertEqual(run["experiments"][0]["classification"], "candidate_written")
            validation, = validations
            self.assertEqual(validation["verification_outcome"], "PROVED", validation)
            worker.checkpoint()
            root = worker.run_root/validation["complete_verification_root"]
            with patch.object(subprocess, "Popen", side_effect=AssertionError("receiving reran algebra")):
                exported = category_input.export_category_input(root)
                self.assertEqual(exported["complete_presentation"], spec)
                self.assertEqual(category_handoff.inspect_category_run(temporary)[
                    "complete_category_input_ordinals"], [1])
                self.assertEqual(json.loads(VERBS._input_files(worker, {
                    "parent.json": validation["retained_root_reference"]})["parent.json"]), {"spec": spec})

    def test_common_field_matrix_method_and_receiving(self):
        from autotqft.verification.category_test import field_a4
        _, spec = field_a4()
        self._check_matrix_method_cases([
            ("field-coordinates", BRAIDED, spec, "PROVED", {}),
        ], reuse=True)

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "exact native verifier is required; no scientific verdict")
    def test_common_field_method_calculation_revision_and_reuse(self):
        """A computed basis change, not copied output or a registered constructor.

        Omitting the induced R change preserves pentagons but breaks hexagons.
        Corrected source and later reuse must pass the ordinary full verifier.
        This known Rep(A4) control establishes no novelty or live-agent behavior.
        """
        from autotqft.backends import category_execution
        from autotqft.verification.category_test import field_a4
        _, spec = field_a4()
        source = '''import json
from fractions import Fraction
def construct(p):
    with open('parent.json', encoding='utf-8') as handle: s = json.load(handle)['spec']
    def u(a,b,c,i):
        return 2 if (a,b,c,i) == ('3','3','3','1') else 1
    def scale(value, factor):
        if 'rat' in value:
            q = Fraction(*value['rat']) * factor
            return {'rat': [q.numerator,q.denominator]}
        assert set(value) == {'coordinates'}
        return {'coordinates': [[q.numerator,q.denominator]
            for pair in value['coordinates'] for q in [Fraction(*pair)*factor]]}
    for key,value in s['F'].items():
        a,b,c,d,e,f,alpha,beta,gamma,delta = key.split('|')
        s['F'][key] = scale(value,Fraction(u(a,b,e,alpha)*u(e,c,d,beta),
                                         u(b,c,f,gamma)*u(a,f,d,delta)))
    # transform R
    return s
'''
        corrected = source.replace('# transform R', '''for key,value in s['R'].items():
        a,b,c,alpha,beta = key.split('|')
        s['R'][key] = scale(value,Fraction(u(a,b,c,alpha),u(b,a,c,beta)))''')
        namespace = {}
        exec(corrected, namespace)
        with patch('builtins.open', return_value=io.StringIO(json.dumps({'spec': spec}))):
            expected = namespace['construct']({})
        self.assertNotEqual(expected['F'], spec['F'])
        self.assertNotEqual(expected['R'], spec['R'])
        statement = dict(STATEMENT, subject='Exact fusion-basis change of known Rep(A4)',
            assumptions=['Complete source-row N/F/R and diagonal invertible fusion-basis maps.'],
            theorem_dependencies=[], intended_benefit='Qualify calculation, corrective feedback and reuse.',
            input_domain={'description':'Selected known control',
                          'parameter_schema':{'type':'object','additionalProperties':False}})
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            parent_root = root/'parents'/'a4'
            parent_root.mkdir(parents=True)
            parent = category_execution.verify_record(CI.source_bytes(spec), braided=True)
            self.assertEqual(parent.outcome, 'PROVED')
            RECORD.retain(parent, parent_root/RECORD.FILE)
            producer = WORKER.Worker(root/'producer', PROGRAM)
            receiver = WORKER.Worker(root/'receiver', PROGRAM)
            self.addCleanup(producer.close)
            self.addCleanup(receiver.close)
            inputs = {'parent.json': RECORD.reference(parent)['artifact_id']}
            with patch.dict(os.environ, {'AUTOTQFT_RETAINED_ROOTS': str(root/'parents'),
                                        'AUTOTQFT_METHOD_ROOTS': str(producer.run_root)}), \
                    patch.object(EXECUTION, 'resolve_parameter', side_effect=AssertionError('complete output invoked completion')):
                _propose(producer, source, name='basis-research', statement=statement)
                attempt = _call(producer, 'run_method', dict(name='basis-research', slots=1,
                    parameters=[{}], input_files=inputs))
                rejected = _call(producer, 'validate', {'candidate_record_id': attempt['candidates'][0]['candidate_record_id']})
                self.assertEqual(rejected['verification_outcome'], 'DISPROVED')
                feedback = _call(producer, 'feedback', {'name':'basis-research'})['experiments'][0]
                self.assertEqual(feedback['outcome_class'], 'mathematical_counterexample')
                checks = {row['stage']: row['outcome'] for row in feedback['diagnosis']['checks']}
                self.assertEqual(checks, {'intake':'PROVED','fusion':'PROVED','braiding':'DISPROVED'})
                _call(producer, 'revise_method', dict(name='basis-research', python_source=corrected,
                    rationale='Transform R in the same fusion bases as F.',
                    addresses=[attempt['experiments'][0]['reference']]))
                for worker, verb, selection in ((producer, 'run_method', {}),
                                                (receiver, 'apply_method', {'method_root':'producer'})):
                    attempt = _call(worker, verb, dict(selection, name='basis-research', version=2,
                        slots=1, parameters=[{}], input_files=inputs))
                    result = _call(worker, 'validate', {'candidate_record_id': attempt['candidates'][0]['candidate_record_id']})
                    self.assertEqual(result['verification_outcome'], 'PROVED')
                    self.assertEqual(result['identity']['status'], 'not_computed')
                    with patch.object(subprocess, 'Popen', side_effect=AssertionError('cold read ran algebra')):
                        exported = category_input.export_category_input(worker.run_root/result['complete_verification_root'])
                    self.assertEqual(exported['complete_presentation'], expected)
            self.assertEqual((parent_root/RECORD.FILE).read_bytes(), parent.raw)

    def test_method_listing_isolates_unreadable_indexes(self):
        with tempfile.TemporaryDirectory() as temporary:
            producer = WORKER.Worker(Path(temporary) / "prior", PROGRAM)
            receiver = WORKER.Worker(Path(temporary) / "next", PROGRAM)
            self.addCleanup(producer.close)
            self.addCleanup(receiver.close)
            for name in ("healthy", "unreadable"):
                _propose(producer, SOURCE_OK, name=name)
            index = producer.run_root / "method-experiments/unreadable/METHOD.json"
            original = index.read_bytes()
            VERBS._write_json(index, {})
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("listing ran a method")):
                listed = _call(receiver, "list_methods", {})
                self.assertEqual([row["name"] for row in listed["methods"]], ["healthy"])
                self.assertEqual(listed["unavailable_methods"], [{
                    "method_root": "prior", "name": "unreadable", "error_type": "ValueError"}])
                read = _call(receiver, "read_method", {
                    "method_root": "prior", "name": "healthy", "version": 1})
                self.assertEqual(read["source"], SOURCE_OK)
                VERBS._write_json(index, json.loads(original))
                repaired = _call(receiver, "list_methods", {})
                self.assertEqual([row["name"] for row in repaired["methods"]], ["healthy", "unreadable"])
                self.assertEqual(repaired["unavailable_methods"], [])

    def test_category_selection_uses_the_real_input_boundary(self):
        with tempfile.TemporaryDirectory() as temporary:
            worker = WORKER.Worker(Path(temporary), PROGRAM)
            self.addCleanup(worker.close)
            _propose(worker, SOURCE_OK)
            _run_and_validate(worker, "cyclic-pointed", [{"n": 2}], identify=False)
            worker.checkpoint()
            for ordinal in (0, 2, -1, True, "1"):
                with self.subTest(ordinal=ordinal), self.assertRaisesRegex(ValueError, "validation"):
                    category_handoff.select_category(category_run=temporary, validation=ordinal)
            self.assertIsNotNone(category_handoff.select_category(category_run=temporary, validation=1))

    def test_incomplete_large_multiplicity_counts_without_coordinate_materialization(self):
        from autotqft.verification.category_test import matrix_c2
        # Untrusted rank-two fusion data, not a categorifiability claim. The
        # full missing denominator is enormous even though the input is tiny.
        multiplicity = 10**9
        spec = matrix_c2(braided=False)
        spec["N"].append(["x", "x", "x", multiplicity])
        spec.update(F={}, multiplicity_free=False)
        statement = dict(STATEMENT, output_profile="complete-exact-nf-presentation@v1")
        with tempfile.TemporaryDirectory() as temporary:
            worker = WORKER.Worker(temporary, PROGRAM)
            _propose(worker, "def construct(p):\n    return " + repr(spec),
                     name="incomplete-matrix", statement=statement)
            result = _call(worker, "run_method", dict(name="incomplete-matrix", slots=1, parameters=[{"n": 2}]))
            experiment, = result["experiments"]
            self.assertEqual(experiment["classification"], "invalid_output")
            missing = experiment["coordinate_diagnostics"]["F"]
            self.assertEqual(missing["missing_count"], multiplicity**2 + (1 + multiplicity**2)**2)
            self.assertEqual(len(missing["missing_examples"]), 8)
            self.assertEqual(result["candidates"], [])
            self.assertEqual(worker.ledger["validations"], [])
            feedback = _call(worker, "feedback", dict(name="incomplete-matrix"))
            self.assertEqual(feedback["experiments"][0]["coordinate_diagnostics"]["F"], missing)

    def test_null_witnesses_in_method_outputs_and_supplied_worker_inputs(self):
        from autotqft.search.presented_test import z2

        for owner in (FUSION, BRAIDED):
            spec = z2() if owner.braided else dict(z2(), R={})
            document = {"spec": spec, **dict.fromkeys(VERBS.CONTRACT.WITNESS_NAMES)}
            statement = dict(STATEMENT, output_profile=owner.PRESENTATION_PROFILE)
            with self.subTest(profile=owner.PRESENTATION_PROFILE), tempfile.TemporaryDirectory() as tmp:
                worker = WORKER.Worker(Path(tmp), PROGRAM)
                self.addCleanup(worker.close)
                _propose(worker, "def construct(p):\n    return " + repr(document), statement=statement)
                run = _call(worker, "run_method", dict(name="cyclic-pointed", slots=1, parameters=[{"n": 2}]))
                candidate, = run["candidates"]
                self.assertEqual(run["experiments"][0]["classification"], "candidate_written", run)
                # Also exercise the existing supplied-file read boundary with
                # explicit nulls, independently of method-output materialization.
                (worker.run_root / candidate["artifact"]).write_bytes(CI.source_bytes(document))
                verified = _call(worker, "validate", {"candidate_record_id": candidate["candidate_record_id"]})
                self.assertEqual(verified["verification_outcome"], "PROVED", verified)
                proof = RECORD.reopen(worker.run_root / verified["retained_root"] / RECORD.FILE)
                self.assertEqual(proof.witnesses, {})
                self.assertEqual(CI.loads_source_json(proof.input_bytes), spec)

    def test_finite_research_inputs_are_not_exact_category_coefficients(self):
        statement = copy.deepcopy(STATEMENT)
        statement['subject'] = 'cafe\u0301: research inputs, not proof coefficients'
        statement['input_domain']['parameter_schema'] = {
            'type': 'object', 'required': ['n', 'tolerance'], 'properties': {
                'n': {'type': 'integer', 'const': 2},
                'tolerance': {'type': 'number', 'minimum': 0.125, 'maximum': 0.75,
                              'enum': [0.25, 0.5]}, 'note': {'type': 'string'}}}
        report_statement = dict(statement, output_profile=VERBS.REPORT_PROFILE)
        report_statement.pop('max_rank')
        described = dict(report_statement, assumptions=['é' * 1000] * 5)
        self.assertEqual(VERBS._statement(described), described)
        large_domain = copy.deepcopy(report_statement)
        large_domain['input_domain']['parameter_schema']['properties']['n']['maximum'] = 2 ** 300
        self.assertEqual(VERBS._statement(large_domain), large_domain)
        inputs = {'n': 2, 'tolerance': 0.25, 'note': 'e\u0301'}
        with tempfile.TemporaryDirectory() as temporary:
            producer = WORKER.Worker(Path(temporary) / 'producer', PROGRAM)
            _propose(producer, 'def construct(p):\n    return {"input": p}',
                     name='finite-input', statement=report_statement)
            producer.checkpoint()
            consumer = WORKER.Worker(Path(temporary) / 'consumer', PROGRAM)
            with patch.dict(os.environ, {'AUTOTQFT_METHOD_ROOTS': str(producer.run_root)}):
                for worker, reused in ((producer, False), (consumer, True)):
                    request = dict(name='finite-input', slots=1, parameters=[inputs])
                    if reused:
                        request.update(method_root='producer', version=1)
                    run = _call(worker, 'apply_method' if reused else 'run_method', request)
                    row, = run['experiments']
                    self.assertEqual(row['classification'], 'research_report', row)
                    self.assertEqual(row['input'], inputs)
                    self.assertEqual(run['candidates'], [])
                    report = VERBS.read_report(worker.run_root, row)[1]
                    self.assertEqual(report, {'input': inputs})
                    self.assertEqual(worker.ledger['validations'], [])
            for invalid in (float('nan'), float('inf'), -float('inf')):
                _refused(self, producer, 'run_method', dict(name='finite-input', slots=1,
                    parameters=[dict(inputs, tolerance=invalid)]), 'invalid_request')
            source = SOURCE_OK.replace('cyclic-pointed', 'cafe\u0301')
            approximate = source.replace('= rational(1)', '= {"rat": [1.0, 1]}')
            _propose(producer, approximate, name='exact-output', statement=statement)
            request = dict(name='exact-output', slots=1, parameters=[inputs])
            failed = _call(producer, 'run_method', request)
            self.assertEqual(failed['experiments'][0]['classification'], 'invalid_output', failed)
            self.assertEqual(failed['candidates'], [])
            _call(producer, 'revise_method', dict(name='exact-output', python_source=source,
                rationale='Use exact coefficients; leave the research tolerance and text unchanged.'))
            completed = _call(producer, 'run_method', request)
            candidate, = completed['candidates']
            verified = _call(producer, 'validate', {'candidate_record_id': candidate['candidate_record_id']})
            self.assertEqual(verified['outcome'], 'verifier_positive', verified)
            exported = category_input.export_category_input(producer.run_root / verified['retained_root'])
            self.assertEqual(exported['complete_presentation']['cat'], 'cafe\u0301')

    def test_large_exact_coordinates_need_launch_scope_not_a_new_acceptance_path(self):
        # Vec(Z3) in a deliberately large rational fusion basis. Coherence and
        # braiding are still checked by the ordinary complete verifier.
        source = SOURCE_OK.replace('    F, R = {}, {}',
            '    F, R = {}, {}\n    def g(a,b):\n        return (1 << 300) if a == b == 1 else 1')
        source = source.replace('] = rational(1)',
            '] = rational(g(a,b)*g((a+b)%n,c), g(b,c)*g(a,(b+c)%n))')
        grant = {"backends": ["python"], "seconds": 60,
                 "memory_bytes": 2*1024**3, "output_bytes": 1024**2}
        with tempfile.TemporaryDirectory() as tmp, \
                patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
            narrow = WORKER.Worker(Path(tmp) / "default", PROGRAM)
            _propose(narrow, source)
            refused = _call(narrow, "run_method", {"name": "cyclic-pointed", "slots": 1,
                                                    "parameters": [{"n": 3, "k": 0}]})
            self.assertEqual(refused["candidates"], [])
            self.assertIn("256-bit", refused["experiments"][0]["reason"])
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps({**grant, "max_literal_bits": 512,
                                                                                 "max_literal_degree": 256})}):
                wide = WORKER.Worker(Path(tmp) / "wide", PROGRAM)
                _propose(wide, source)
                admitted = _call(wide, "run_method", {"name": "cyclic-pointed", "slots": 1,
                                                       "parameters": [{"n": 3, "k": 0}]})
                self.assertEqual(admitted["experiments"][0]["classification"], "candidate_written", admitted)
                checked = _call(wide, "validate", {"candidate_record_id": admitted["candidates"][0]["candidate_record_id"]})
                self.assertTrue(checked["verification_proved"], checked)
                self.assertEqual(checked["verification_outcome"], "PROVED")
                view = category_input.export_category_input(wide.run_root / checked["retained_root"])
                self.assertEqual(len(view["complete_presentation"]["F"]), 8)
                self.assertTrue(any(abs(i).bit_length() > 256 for v in view["complete_presentation"]["F"].values()
                                    for i in v["rat"]))
                # Increasing intake limits grants no canonical-value or coherence shortcut.
                _propose(wide, SOURCE_BIG_LITERAL, name="reducible")
                malformed = _call(wide, "run_method", {"name": "reducible", "slots": 1, "parameters": [{"n": 2}]})
                self.assertEqual(malformed["candidates"], [])
                self.assertEqual(malformed["experiments"][0]["classification"], "invalid_output")
                self.assertIn("canonical", malformed["experiments"][0]["reason"])
            # Source reuse carries no producer-side execution grant.
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(wide.run_root)}):
                receiver = WORKER.Worker(Path(tmp) / "receiver", PROGRAM)
                reused = _call(receiver, "apply_method", {"method_root": "wide",
                    "name": "cyclic-pointed", "version": 1, "slots": 1,
                    "parameters": [{"n": 3, "k": 0}]})
                self.assertEqual(reused["candidates"], [])
                self.assertIn("256-bit", reused["experiments"][0]["reason"])

    def test_fresh_run_inspects_failure_and_derives_without_inheriting_authority(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "prior", Path(tmp) / "next"
            producer, receiver = WORKER.Worker(first, PROGRAM), WORKER.Worker(second, PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
            statement.pop("max_rank")
            _propose(producer, SOURCE_RAISES, name="report", statement=statement)
            failed = _call(producer, "run_method", {"name": "report", "slots": 1,
                                                    "parameters": [{"n": 2}]})
            self.assertEqual(failed["experiments"][0]["classification"], "implementation_failure")
            producer.checkpoint()
            original = {p.relative_to(first): p.read_bytes() for p in first.rglob("*") if p.is_file()}
            selection = {"method_root": "prior", "name": "report", "version": 1}
            _refused(self, receiver, "read_method", selection, "invalid_request")
            fixed = 'def construct(parameters):\n    return {"value": parameters["n"] ** 2}\n'
            derivative = {"name": "revised-report", "statement": statement,
                          "python_source": fixed, "rationale": "Replace the failing operation with the selected exact calculation.",
                          "predecessor": selection}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(first)}):
                with patch("hashlib.sha256", side_effect=AssertionError("research inspection hash")), \
                        patch.object(BRIDGE, "inspect_retained_result", side_effect=AssertionError("proof replay")), \
                        patch.object(subprocess, "Popen", side_effect=AssertionError("inspection execution")):
                    read = _call(receiver, "read_method", selection)
                    self.assertTrue(read["untrusted"])
                    self.assertEqual(read["source"], SOURCE_RAISES)
                    self.assertEqual(read["rationale"], "a bounded cyclic pointed construction")
                    self.assertEqual(read["helpers"]["kit.py"], VERBS._python_kit_source())
                    self.assertEqual(read["historical_outcomes"], {"implementation_failure": 1})
                    self.assertEqual(read["experiments"][0]["input"], {"n": 2})
                    self.assertIn("KeyError", json.dumps(read["experiments"][0]))
                    unchanged = _call(receiver, "propose_method", dict(derivative,
                        name="unchanged-report", python_source=SOURCE_RAISES))
                    self.assertEqual(unchanged["predecessor"], selection)
                    self.assertFalse(unchanged["validated"])
                    proposed = _call(receiver, "propose_method", derivative)
                self.assertEqual(proposed["predecessor"], selection)
                self.assertFalse(proposed["executed"])
                self.assertFalse(proposed["validated"])
                self.assertEqual(receiver.ledger["validations"], [])
                self.assertEqual(receiver.ledger["method_development"]["experiments"], [])
                self.assertEqual(_call(receiver, "read_method", {"name": "revised-report"})["predecessor"], selection)
                result = _call(receiver, "run_method", {"name": "revised-report", "slots": 1,
                                                        "parameters": [{"n": 2}]})
                self.assertEqual(result["candidates"], [])
                reference = result["experiments"][0]["reference"]
                local = _call(receiver, "read_method", {"name": "revised-report", "report_reference": reference})
                self.assertEqual(local["experiments"][0]["report"],
                                 {"status": "available", "untrusted": True, "data": {"value": 4}})
                _refused(self, receiver, "read_method", dict(selection, version=True), "invalid_request")
                _refused(self, receiver, "read_method", dict(selection, name="../report"), "invalid_request")
                _refused(self, receiver, "read_method", dict(selection, report_reference=reference), "invalid_request")
                _refused(self, receiver, "read_method", dict(selection, version=99), "invalid_request")
            self.assertEqual(original, {p.relative_to(first): p.read_bytes() for p in first.rglob("*") if p.is_file()})
            # A third process context can read the selected report without applying the method.
            receiver.checkpoint()
            third = WORKER.Worker(Path(tmp) / "third", PROGRAM)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(second)}), \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("read executed")):
                read = _call(third, "read_method", {"method_root": "next", "name": "revised-report",
                                                  "version": 1, "report_reference": reference})
            self.assertEqual(read["experiments"][0]["report"]["data"], {"value": 4})

    def test_retired_statement_is_readable_and_explicitly_adapted(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = Path(tmp) / "prior", Path(tmp) / "next"
            producer, receiver = WORKER.Worker(first, PROGRAM), WORKER.Worker(second, PROGRAM)
            _propose(producer, SOURCE_OK)
            # Model a recorded earlier statement, not a current executable alias.
            old = dict(STATEMENT, output_profile="scalar-N/F/R")
            directory = first / "method-experiments/cyclic-pointed/v0001"
            (directory / "STATEMENT.json").write_bytes(CI.canonical_bytes(old))
            producer.checkpoint()
            original = {p.relative_to(first): p.read_bytes() for p in first.rglob("*") if p.is_file()}
            selection = {"method_root": "prior", "name": "cyclic-pointed", "version": 1}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(first)}):
                with patch.object(subprocess, "Popen", side_effect=AssertionError("read executed")), \
                        patch.object(VERBS, "_statement", side_effect=AssertionError("read re-admitted history")), \
                        patch.object(VERBS, "_source", side_effect=AssertionError("read re-admitted source")):
                    read = _call(receiver, "read_method", selection)
                self.assertEqual(read["statement"], old)
                self.assertEqual(read["source"], SOURCE_OK)
                self.assertTrue(read["untrusted"])
                request = dict(selection, slots=1, parameters=[{"n": 2}])
                _refused(self, receiver, "apply_method", request, "invalid_request")
                _refused(self, producer, "run_method", {"name": "cyclic-pointed",
                    "slots": 1, "parameters": [{"n": 2}]}, "invalid_request")
                self.assertEqual(receiver.ledger["method_development"]["reuses"], [])
                self.assertFalse((second / "method-experiments/reused").exists())
                _call(receiver, "propose_method", {"name": "adapted", "statement": {
                    **read["statement"], "output_profile": BRAIDED.PRESENTATION_PROFILE},
                    "python_source": read["source"], "rationale": "Use the complete NFR input contract.",
                    "predecessor": selection})
                run, proofs = _run_and_validate(receiver, "adapted", [{"n": 2}])
                self.assertEqual(run["experiments"][0]["classification"], "candidate_written")
                self.assertEqual(proofs[0]["outcome"], "verifier_positive_identity_terminal")
            self.assertEqual(original, {p.relative_to(first): p.read_bytes() for p in first.rglob("*") if p.is_file()})

    def test_prior_native_source_read_does_not_grant_native_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "prior"
            grant = {"backends": ["julia"], "seconds": 90, "memory_bytes": 3*1024**3, "output_bytes": 2*1024**2}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
                producer = WORKER.Worker(first, PROGRAM)
                _call(producer, "propose_method", {"name": "native", "statement": STATEMENT,
                      "julia_source": "construct(p) = p", "rationale": "Unexecuted native control."})
                _call(producer, "conclude_method", {"name": "native", "outcome": "withdrawn", "rationale": "Needs a different calculation."})
            selection = {"method_root": "prior", "name": "native", "version": 1}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(first), "AUTOTQFT_METHOD_EXECUTION": json.dumps(dict(grant, backends=["python"], seconds=2))}):
                receiver = WORKER.Worker(Path(tmp) / "next", PROGRAM)
                read = _call(receiver, "read_method", selection)
                self.assertEqual(read["concluded"]["outcome"], "withdrawn")
                self.assertEqual(read["conclusion_rationale"], "Needs a different calculation.")
                self.assertIsNone(read["conclusion_rationale_unavailable"])
                self.assertEqual(set(read["helpers"]), set(VERBS._JULIA_HELPERS))
                self.assertEqual(read["source"], "construct(p) = p")
                _refused(self, receiver, "propose_method", {"name": "derived", "statement": STATEMENT,
                         "julia_source": "construct(p) = copy(p)", "rationale": "Not granted.", "predecessor": selection}, "invalid_request")
                self.assertEqual(receiver.ledger["method_development"]["methods"], [])

    def test_recorded_representation_inputs_reach_local_and_reused_methods(self):
        """Select recorded mathematics without changing complete-output inputs."""
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        data = {"construction": "ordinary_group_representations", "group": {"order": 12},
                "simple_modules": [{"label": str(i), "vector_space_dimension": d}
                                   for i, d in enumerate((1, 1, 1, 3))],
                "scope": "Recorded construction, not a categorical action or proof."}
        parent = {"result_id": "parent", "spec": {"unit": "0"},
                  "mathematical_inputs": {}, "representation_data": data}
        selected = {"parent.json": "parent", "modules.json": {
            "result_id": "parent", "component": "representation_data"}}
        source = '''import json
def construct(p):
    with open('parent.json') as f: parent = json.load(f)
    with open('modules.json') as f: data = json.load(f)
    assert set(parent) == {'spec'}
    assert parent['spec']['unit'] == data['simple_modules'][0]['label']
    return {'order': data['group']['order'],
            'dimension': sum(row['vector_space_dimension']**2 for row in data['simple_modules'])}
'''
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            _propose(worker, source, name="modules", statement=statement)
            request = {"name": "modules", "slots": 1, "parameters": [{"n": 2}],
                       "input_files": selected}
            for operation in ("run_method", "apply_method"):
                if operation == "apply_method":
                    worker = WORKER.Worker(Path(tmp) / "receiver", PROGRAM)
                    request.update(method_root="producer", version=1)
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(Path(tmp) / "producer")}), \
                        patch.object(VERBS, "retained_roots", return_value=iter([parent])) as reads:
                    run = _call(worker, operation, request)
                reads.assert_called_once_with(worker, result_ids={"parent"},
                                              include_mathematical_inputs=True, include_representation=True)
                record, = run["experiments"]
                self.assertEqual(record["classification"], "research_report", record)
                self.assertEqual(record["input_files"], selected)
                _, report = VERBS.read_report(worker.run_root, record)
                self.assertEqual(report, {"order": 12, "dimension": 12})
                self.assertEqual(worker.ledger["candidates"], [])
                self.assertEqual(worker.ledger["validations"], [])

            for bad in ({"result_id": "parent", "component": "missing"},
                        {"result_id": "", "component": "representation_data"},
                        {"result_id": "parent", "component": "representation_data", "path": "/ungranted"},
                        {}, [], 1):
                with self.subTest(selection=bad), patch.object(CONFINED, "isolated_python",
                        side_effect=AssertionError("bad selection executed")):
                    _refused(self, worker, "apply_method", dict(request, input_files={"modules.json": bad}), "invalid_request")
            without_modules = {k: v for k, v in parent.items() if k != "representation_data"}
            with patch.object(VERBS, "retained_roots", return_value=iter([without_modules])), \
                    patch.object(CONFINED, "isolated_python", side_effect=AssertionError("absent modules executed")):
                _refused(self, worker, "apply_method", request, "invalid_request")
            self.assertEqual(len(worker.ledger["method_development"]["experiments"]), 1)

    def test_ordinary_mathematical_inputs_reach_confined_method_and_reuse(self):
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        source = '''import json
def construct(p):
    with open("partial.json", encoding="utf-8") as f: value = json.load(f)
    return {"coefficient": value["coefficient"], "label": value["label"],
            "count": len(value["partial"]), "estimate": value["estimate"]}
'''
        value = {"coefficient": 2**120, "label": "e\u0301", "estimate": 0.25,
                 "partial": [{"unknown": True}] * 300}
        raw = json.dumps(value, ensure_ascii=False, indent=1).encode("utf-8")
        self.assertGreater(len(raw), VERBS.MAX_INPUT_BYTES)
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp)/"producer", PROGRAM)
            receiver = WORKER.Worker(Path(tmp)/"receiver", PROGRAM)
            _propose(producer, source, name="consume-input", statement=statement)
            path = producer.run_root/"partial.json"
            path.write_bytes(raw)
            selected = {"partial.json": {"input_path": "partial.json"}}
            # Ordinary input has no fabricated METHOD/FINDING/category record.
            with patch.object(VERBS, "retained_roots", side_effect=AssertionError("input became a category")), \
                    patch.object(VERBS, "read_selected_report", side_effect=AssertionError("input became a finding")), \
                    patch.object(VERBS.EVIDENCE_FILES, "read_regular", wraps=VERBS.EVIDENCE_FILES.read_regular) as reads:
                attempt = _call(producer, "run_method", {
                    "name": "consume-input", "slots": 2, "parameters": [{"n": 2}, {"n": 2}],
                    "input_files": selected})
            self.assertEqual(sum(Path(call.args[0]) == path.resolve() for call in reads.call_args_list), 1)
            expected = {"coefficient": 2**120, "label": "e\u0301", "count": 300, "estimate": 0.25}
            self.assertEqual(attempt["candidates"], [])
            for row in attempt["experiments"]:
                self.assertEqual(row["classification"], "research_report", row)
                self.assertEqual(row["input_files"], selected)
                self.assertEqual(VERBS.read_report(producer.run_root, row)[1], expected)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                selected = {"partial.json": {"method_root": "producer", "input_path": "partial.json"}}
                reused = _call(receiver, "apply_method", {"method_root": "producer",
                    "name": "consume-input", "version": 1, "slots": 1, "parameters": [{"n": 2}],
                    "input_files": selected})
                self.assertEqual(reused["candidates"], [])
                report, = reused["experiments"]
                feedback = _call(receiver, "feedback", {"method_root": "producer",
                    "name": "consume-input", "version": 1, "report_reference": report["reference"]})
                self.assertEqual(feedback["experiments"][0]["report"]["data"], expected)
                self.assertEqual(VERBS._input_files(receiver, selected)["partial.json"], raw)
            self.assertEqual(path.read_bytes(), raw)
            self.assertEqual(producer.ledger["validations"], [])
            self.assertEqual(receiver.ledger["validations"], [])

    def test_ordinary_input_refusals_precede_execution_and_reuse_mutation(self):
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp)/"producer", PROGRAM)
            receiver = WORKER.Worker(Path(tmp)/"receiver", PROGRAM)
            _propose(producer, "def construct(p): return p", name="reader", statement=statement)
            path = producer.run_root/"partial.json"
            path.write_bytes(b'{"x":1}')
            outside = Path(tmp)/"outside.json"
            outside.write_bytes(b'{"private":true}')
            (producer.run_root/"linked.json").symlink_to(outside)
            (producer.run_root/"alias.json").symlink_to(path)
            source_bytes = {p: p.read_bytes() for p in receiver.run_root.rglob("*") if p.is_file()}
            request = {"method_root": "producer", "name": "reader", "version": 1,
                       "slots": 1, "parameters": [{"n": 2}]}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                    patch.object(CONFINED, "isolated_python", side_effect=AssertionError("invalid input ran")):
                selection = {"method_root": "producer", "input_path": "partial.json"}
                for bad in (
                        dict(selection, method_root="ungranted"),
                        dict(selection, method_root=str(producer.run_root)),
                        dict(selection, input_path="../outside.json"),
                        dict(selection, input_path=str(path)),
                        dict(selection, input_path="linked.json"),
                        dict(selection, input_path="alias.json"),
                        dict(selection, input_path="missing.json"),
                        dict(selection, input_path=True),
                        dict(selection, extra="ignored"),
                        dict(selection, report_path="conflicting"),
                        dict(selection, method_root="")):
                    _refused(self, receiver, "apply_method",
                             dict(request, input_files={"partial.json": bad}), "invalid_request")
                for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":1e999}',
                            b'\xff', b'{', json.dumps({"path": str(Path.home())}).encode()):
                    path.write_bytes(raw)
                    _refused(self, receiver, "apply_method",
                             dict(request, input_files={"partial.json": selection}), "invalid_request")
            self.assertEqual(receiver.ledger["method_development"]["reuses"], [])
            self.assertFalse((receiver.run_root/"method-experiments/reused").exists())
            self.assertEqual(source_bytes, {p: p.read_bytes() for p in receiver.run_root.rglob("*") if p.is_file()})

    def test_ordinary_inputs_are_frozen_before_any_slot_executes(self):
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp)/"run", PROGRAM)
            _propose(worker, "def construct(p): return p", statement=statement)
            path = worker.run_root/"partial.json"
            original = b'{"partial":[1, 2, 3]}'
            path.write_bytes(original)
            received = []

            def execute(code, inputs, outputs, **kwargs):
                received.append(inputs["partial.json"])
                path.write_bytes(b'{"changed_after_intake":true}')
                return {"status": "completed", "exit_code": 0}, {"output-spec.json": b'{"untrusted":true}'}

            with patch.object(CONFINED, "isolated_python", execute):
                result = _call(worker, "run_method", {"name": "cyclic-pointed", "slots": 2,
                    "parameters": [{"n": 2}, {"n": 2}],
                    "input_files": {"partial.json": {"input_path": "partial.json"}}})
            self.assertEqual(received, [original, original])
            self.assertEqual([r["classification"] for r in result["experiments"]], ["research_report"] * 2)
            self.assertEqual(result["candidates"], [])

    def test_selected_large_parent_and_report_inputs_reach_confined_methods(self):
        statement = dict(STATEMENT, max_rank=8, input_domain={
            'description':'Complete retained input transport control.',
            'parameter_schema':{'type':'object'}})
        report_statement = dict(statement, output_profile=VERBS.REPORT_PROFILE)
        report_statement.pop('max_rank')
        source = '''import json
def construct(p):
    with open('parent.json') as f: spec = json.load(f)['spec']
    if p.get('report'):
        with open('algebra.json') as f: data = json.load(f)
        assert data['unit'] == spec['unit']
    if p.get('corrupt'): spec['F'][next(iter(spec['F']))] = {'rat':[2,1]}
    return spec
'''
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {'AUTOTQFT_RETAINED_ROOTS':''}):
            root = Path(tmp)/'producer'
            worker = WORKER.Worker(root, PROGRAM)
            _propose(worker, SOURCE_OK, name='parent', statement=statement)
            _, proofs = _run_and_validate(worker, 'parent', [{'n':8,'k':0}])
            self.assertTrue(proofs[0]['verification_proved'], proofs)
            listing = _call(worker, 'list_retained', {})
            parent_id = next(row['result_id'] for row in listing['retained']
                             if row['complete_proof_only'])
            self.assertEqual(parent_id, proofs[0]['retained_root_reference'])
            parent_root = root/proofs[0]['retained_root']
            (parent_root/'RESULT.json').write_bytes(b'{"note":"not part of the original proof"}')
            originals = {p.name:p.read_bytes() for p in parent_root.iterdir()}
            parent = CATEGORY_PROOF.read(parent_root)
            spec_raw = parent['complete_spec_raw']
            self.assertGreater(len(spec_raw), VERBS.MAX_INPUT_BYTES)
            _propose(worker, "def construct(p): return {'unit':'0','claimed_verdict':'PROVED'}",
                     name='algebra', statement=report_statement)
            report = _call(worker, 'run_method', {'name':'algebra','slots':1,'parameters':[{}]})['experiments'][0]
            _propose(worker, source, name='consume-parent', statement=statement)
            selected = {'parent.json':parent_id, 'algebra.json':report['path']}
            request = {'name':'consume-parent','slots':2,'parameters':[{'report':True},{'corrupt':True}],
                       'input_files':selected}
            with patch.object(VERBS, 'retained_roots', wraps=VERBS.retained_roots) as reads:
                run = _call(worker, 'run_method', request)
            self.assertEqual(reads.call_count, 1)  # one proof read for this two-slot operation
            self.assertEqual(len(run['candidates']), 2, run)
            for row in run['experiments']:
                self.assertEqual(row['input_files'], selected)
            for ordinal, candidate in enumerate(run['candidates']):
                validation = _call(worker, 'validate', {'candidate_record_id':candidate['candidate_record_id']})
                self.assertEqual(validation['verification_outcome'], 'PROVED' if ordinal == 0 else 'DISPROVED')
            self.assertEqual(worker.ledger['candidates'][1]['method_origin']['input_files'], selected)
            self.assertEqual((root/'candidates/0002-input.json').read_bytes(), spec_raw)
            for bad in ({'../parent.json':parent_id}, {'parameters.json':parent_id},
                        {'PARAMETERS.json':parent_id}, {'parent.json':parent_id,'Parent.json':parent_id},
                        {'parent.json':'ungranted-result'}, {'algebra.json':'/ungranted/report.json'}):
                with patch.object(CONFINED, 'isolated_python', side_effect=AssertionError('invalid input executed')):
                    _refused(self, worker, 'run_method', dict(request, input_files=bad), 'invalid_request')
            report_path = root/report['path']/'report.json'
            original_report = report_path.read_bytes()
            report_path.write_bytes(b'{"value":NaN}')
            _refused(self, worker, 'run_method', request, 'invalid_request')
            report_path.write_bytes(original_report)
            with patch.dict(os.environ, {'AUTOTQFT_METHOD_ROOTS':str(root),
                                        'AUTOTQFT_RETAINED_ROOTS':str(parent_root.parent)}):
                consumer = WORKER.Worker(Path(tmp)/'consumer', PROGRAM)
                parents = _call(consumer, 'list_retained', {})['retained']
                self.assertIn(parent_id, [row['result_id'] for row in parents])
                reuse = {'method_root':'producer','name':'consume-parent','version':1,
                         'slots':1,'parameters':[{}], 'input_files':{'parent.json':parent_id}}
                copied = _call(consumer, 'apply_method', reuse)
                self.assertEqual(len(copied['candidates']), 1, copied)
                self.assertEqual(copied['experiments'][0]['input_files'], {'parent.json':parent_id})
                _refused(self, consumer, 'apply_method', dict(reuse, input_files=selected), 'invalid_request')
            self.assertEqual(originals, {p.name:p.read_bytes() for p in parent_root.iterdir()})

    def test_prior_report_inputs_share_selection_without_execution_or_authority(self):
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        value = {"integer": 2**120, "zero": {"rat": [0, 1]},
                 "matrix": [[{"rat": [1, 3]}, {"rat": [0, 1]}]], "claimed_verdict": "PROVED",
                 "source_firewall": {"exact_literature_solution_values_available_to_proposer": True}}
        reader_source = 'import json\ndef construct(p):\n    with open("prior.json") as f: return json.load(f)\n'
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp)/"producer", PROGRAM)
            consumer = WORKER.Worker(Path(tmp)/"consumer", PROGRAM)
            proposed = _propose(producer, 'def construct(p):\n    return ' + repr(value),
                                name="report", statement=statement)
            # Tool restrictions cannot attest to the information in supplied
            # source/inputs. Permitted literature-informed work remains usable.
            self.assertEqual(proposed["origin"]["firewall_class"], "source_blind")
            self.assertNotIn("external_records_supplied", proposed["origin"])
            self.assertEqual(producer.ledger["method_development"]["methods"][0]["origin"],
                             proposed["origin"])
            report, = _call(producer, "run_method", {"name": "report", "slots": 1,
                                                     "parameters": [{"n": 2}]})["experiments"]
            _propose(producer, reader_source, name="reader", statement=statement)
            producer.checkpoint()
            original = {p:p.read_bytes() for p in producer.run_root.rglob('*') if p.is_file()}
            selected = {"method_root": "producer", "report_path": report["path"]}
            request = {"method_root": "producer", "name": "reader", "version": 1,
                       "slots": 1, "parameters": [{"n": 2}], "input_files": {"prior.json": selected}}
            directory = consumer.run_root/"method-experiments/reused/producer/reader/v0001"
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                inspected = _call(consumer, "read_method", {"method_root": "producer", "name": "report",
                    "version": 1, "report_reference": report["reference"]})
                self.assertEqual(inspected["experiments"][0]["path"], selected["report_path"])
                with patch.object(subprocess, "Popen", side_effect=AssertionError("report selection ran code")), \
                        patch.object(VERBS, "retained_roots", side_effect=AssertionError("report became a category")):
                    selected_raw = VERBS._input_files(consumer, request["input_files"])["prior.json"]
                report_file = producer.run_root/report["path"]/"report.json"
                self.assertEqual(selected_raw, report_file.read_bytes())
                for bad in (dict(selected, method_root="ungranted"),
                            dict(selected, method_root=str(producer.run_root)),
                            dict(selected, report_path=str(report_file)),
                            dict(selected, report_path=report["path"] + "/../other"),
                            dict(selected, report_path="missing"), dict(selected, report_path=True),
                            {"method_root": "producer"}, dict(selected, extra="ignored")):
                    with patch.object(CONFINED, "isolated_python", side_effect=AssertionError("bad report executed")):
                        _refused(self, consumer, "apply_method", dict(request, input_files={"prior.json": bad}), "invalid_request")
                raw = report_file.read_bytes()
                for bad in (b'{"value":NaN}', b'[]', b'{"x":1,"x":2}'):
                    report_file.write_bytes(bad)
                    _refused(self, consumer, "apply_method", request, "invalid_request")
                report_file.write_bytes(raw)
                method_file = producer.run_root/"method-experiments/reader/METHOD.json"
                finding_file = report_file.with_name("FINDING.json")
                for metadata in (method_file, finding_file):
                    saved = metadata.read_bytes()
                    for bad in (b'[]', b'{}', b'{"versions":null}'):
                        metadata.write_bytes(bad)
                        _refused(self, consumer, "apply_method", request, "invalid_request")
                        if metadata == finding_file:
                            with self.assertRaises(WORKER.WorkerRefused):
                                VERBS.read_selected_report(consumer, selected)
                        else:
                            _refused(self, consumer, "read_method", {"method_root": "producer", "name": "reader",
                                "version": 1}, "invalid_request")
                            listing = _call(consumer, "list_methods", {})
                            self.assertEqual([m["name"] for m in listing["methods"]], ["report"])
                            self.assertEqual(listing["unavailable_methods"], [{
                                "method_root": "producer", "name": "reader", "error_type": "ValueError"}])
                    metadata.write_bytes(saved)
                report_file.unlink()
                _refused(self, consumer, "apply_method", request, "invalid_request")
                report_file.write_bytes(raw)
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)+":"+str(Path(tmp)/"other/producer")}):
                    _refused(self, consumer, "apply_method", request, "invalid_request")
                self.assertFalse(directory.exists())
                self.assertEqual(consumer.ledger["method_development"]["experiments"], [])
                self.assertEqual(consumer.ledger["method_development"]["reuses"], [])
                reused = _call(consumer, "apply_method", request)
                self.assertEqual((reused["inputs"], reused["experiments"][0]["classification"]), (1, "research_report"))
                self.assertEqual(VERBS.read_report(consumer.run_root, reused["experiments"][0])[1], value)
                _propose(consumer, reader_source, name="reader", statement=statement)
                local = _call(consumer, "run_method", {"name": "reader", "slots": 1,
                    "parameters": [{"n": 2}], "input_files": request["input_files"]})
                self.assertEqual(VERBS.read_report(consumer.run_root, local["experiments"][0])[1], value)
                for result in (local, reused):
                    self.assertEqual(result["experiments"][0]["input_files"], request["input_files"])
                    self.assertEqual(result["candidates"], [])
                self.assertEqual(consumer.ledger["validations"], [])
                # Original and reused histories can produce reports with the
                # same short reference; the recorded path selects one occurrence.
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(consumer.run_root)}):
                    for result in (local, reused):
                        chosen = {"method_root": "consumer", "report_path": result["experiments"][0]["path"]}
                        self.assertEqual(VERBS.read_selected_report(producer, chosen)[1], value)
            self.assertEqual(original, {p:p.read_bytes() for p in producer.run_root.rglob('*') if p.is_file()})

    def test_selected_methods_and_findings_survive_run_history_retirement(self):
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        source = 'def construct(p):\n    return {"square": p["n"] ** 2}\n'
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp)/"producer", PROGRAM)
            receiver = WORKER.Worker(Path(tmp)/"receiver", PROGRAM)
            _propose(producer, source, name="arithmetic", statement=statement)
            report, = _call(producer, "run_method", {"name": "arithmetic", "slots": 1,
                "parameters": [{"n": 2}]})["experiments"]
            selection = {"method_root": "producer", "name": "arithmetic", "version": 1}
            request = dict(selection, slots=1, parameters=[{"n": 3}])
            finding = {"method_root": "producer", "report_path": report["path"]}
            retained = {p: p.read_bytes() for p in (producer.run_root/"method-experiments").rglob("*") if p.is_file()}
            ledger = producer.run_root/"worker/ledger.json"
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                # The receiver has already copied the source when the producer
                # retires its campaign. First-time reuse must also remain possible.
                _call(receiver, "apply_method", request)
                for old_history in (None, b'[]', b'{}', b'{"method_development":null}',
                                    b'{"method_development":{}}', b'{"method_development":{"experiments":[null]}}'):
                    if old_history is None:
                        ledger.unlink()
                    else:
                        ledger.write_bytes(old_history)
                    with patch.object(subprocess, "Popen", side_effect=AssertionError("inspection ran code")), \
                            patch.object(VERBS, "retained_roots", side_effect=AssertionError("report became a proof")):
                        listed = _call(receiver, "list_methods", {})["methods"]
                        self.assertEqual([(r["name"], r["version"]) for r in listed], [("arithmetic", 1)])
                        read = _call(receiver, "read_method", selection)
                        self.assertEqual(read["source"], source)
                        self.assertIsNone(read["historical_outcomes"])
                        self.assertIsNone(read["experiments_page"])
                        self.assertIsNotNone(read["history_unavailable"])
                        self.assertEqual(VERBS.read_selected_report(receiver, finding)[1], {"square": 4})
                        view = _call(receiver, "read_method", dict(selection, report_reference=report["reference"]))
                        self.assertFalse(view["source_included"])
                        self.assertEqual(view["experiments"][0]["report"]["data"], {"square": 4})
                        self.assertEqual(view["experiments"][0]["input"], {"n": 2})
                    with patch.object(VERBS, "_read_method", side_effect=AssertionError("copied method reread source")):
                        applied = _call(receiver, "apply_method", request)
                    self.assertEqual(VERBS.read_report(receiver.run_root, applied["experiments"][0])[1], {"square": 9})
                first_time = WORKER.Worker(Path(tmp)/"first-time", PROGRAM)
                applied = _call(first_time, "apply_method", request)
                self.assertEqual(applied["experiments"][0]["classification"], "research_report")
                adapted = _call(first_time, "propose_method", {"name": "adapted", "statement": statement,
                    "python_source": source, "rationale": "Explicitly adapt the retained method.", "predecessor": selection})
                self.assertEqual(adapted["predecessor"], selection)
                self.assertEqual(retained, {p: p.read_bytes() for p in retained})
                metadata = json.loads((producer.run_root/report["path"]/"FINDING.json").read_bytes())
                self.assertEqual(metadata["input"], {"n": 2})
                self.assertEqual(metadata["classification"], "research_report")
                self.assertEqual(receiver.ledger["validations"], [])
                # Retain only the chosen method/finding under a different
                # authorized root; neither the original campaign nor its ledger
                # is a hidden dependency of first-time use there.
                from shutil import copytree
                exported = Path(tmp)/"selected-products"
                copytree(producer.run_root/"method-experiments/arithmetic",
                         exported/"method-experiments/arithmetic")
                with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(exported)}):
                    moved = dict(selection, method_root=exported.name)
                    self.assertEqual(_call(receiver, "read_method", moved)["source"], source)
                    applied = _call(receiver, "apply_method", dict(moved, slots=1, parameters=[{"n": 3}]))
                    self.assertEqual(applied["experiments"][0]["classification"], "research_report", applied)
                    self.assertEqual(VERBS.read_report(receiver.run_root, applied["experiments"][0])[1], {"square": 9})
                    moved_report = dict(finding, method_root=exported.name)
                    self.assertEqual(VERBS.read_selected_report(receiver, moved_report)[1], {"square": 4})
                # The persistent method stop, not a missing ledger or note,
                # controls both original and already-copied execution.
                _call(producer, "conclude_method", {"name": "arithmetic", "outcome": "withdrawn",
                    "rationale": "This scoped approach is retired."})
                ledger.unlink()
                (producer.run_root/"method-experiments/arithmetic/CONCLUSION.md").unlink()
                _refused(self, receiver, "apply_method", request, "invalid_request")
                self.assertFalse(_call(receiver, "list_methods", {})["methods"][0]["available"])
                read = _call(receiver, "read_method", selection)
                self.assertEqual(read["concluded"]["outcome"], "withdrawn")
                self.assertIsNotNone(read["conclusion_rationale_unavailable"])
                # A finding is still inspectable; withdrawal is not erasure or
                # a verdict on its mathematical assertions.
                self.assertEqual(VERBS.read_selected_report(receiver, finding)[1], {"square": 4})
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": ""}):
                _refused(self, receiver, "apply_method", request, "invalid_request")
                with self.assertRaises(WORKER.WorkerRefused):
                    VERBS.read_selected_report(receiver, finding)

    def test_retained_method_metadata_failure_does_not_publish_a_partial_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp)/"producer", PROGRAM)
            _propose(worker, SOURCE_OK)
            path = worker.run_root/"method-experiments/cyclic-pointed/METHOD.json"
            original = path.read_bytes()
            before = copy.deepcopy(worker.ledger)
            write = Path.write_bytes

            def fail(path, raw):
                if path.name == "METHOD.json":
                    write(path, b"partial")
                    raise OSError("interrupted index write")
                return write(path, raw)

            request = {"name": "cyclic-pointed", "python_source": SOURCE_INCOMPLETE, "rationale": "try a revision"}
            with patch.object(Path, "write_bytes", fail), self.assertRaises(OSError):
                _call(worker, "revise_method", request)
            self.assertEqual(worker.ledger, before)
            self.assertEqual(path.read_bytes(), original)
            self.assertFalse((path.parent/"v0002").exists())
            self.assertEqual(list(path.parent.glob(".write-*")), [])
            self.assertEqual(_call(worker, "revise_method", request)["version"], 2)

    def test_finding_write_failure_is_not_a_reusable_report(self):
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp), PROGRAM)
            _propose(worker, 'def construct(p):\n    return {"value": 4}\n', name="report", statement=statement)
            write = Path.write_bytes

            def fail(path, raw):
                if path.name == "FINDING.json":
                    write(path, raw)
                    raise OSError("interrupted finding write")
                return write(path, raw)

            request = {"name": "report", "slots": 1, "parameters": [{"n": 2}]}
            with patch.object(Path, "write_bytes", fail):
                bad, = _call(worker, "run_method", request)["experiments"]
            self.assertEqual(bad["classification"], "ingestion_failure")
            self.assertFalse((worker.run_root/bad["path"]/"FINDING.json").exists())
            with self.assertRaises(WORKER.WorkerRefused):
                VERBS.read_selected_report(worker, bad["path"])
            self.assertEqual(json.loads((worker.run_root/bad["path"]/"spec.json").read_bytes()), {"value": 4})
            self.assertFalse((worker.run_root/bad["path"]/"report.json").exists())
            good, = _call(worker, "run_method", request)["experiments"]
            self.assertEqual(good["classification"], "research_report")
            self.assertEqual(VERBS.read_selected_report(worker, good["path"])[1], {"value": 4})

    def test_distinct_same_named_roots_keep_complete_report_and_reuse_selection(self):
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        with tempfile.TemporaryDirectory() as tmp:
            sources = [WORKER.Worker(Path(tmp)/name/"worker", PROGRAM) for name in ("first", "second")]
            consumer = WORKER.Worker(Path(tmp)/"consumer", PROGRAM)
            reports = []
            for value, producer in enumerate(sources):
                _propose(producer, 'def construct(p):\n    return {"value": %d}\n' % value,
                         name="report", statement=statement)
                reports.append(_call(producer, "run_method", {
                    "name": "report", "slots": 1, "parameters": [{"n": 2}]})["experiments"][0])
                producer.checkpoint()
            original = {p:p.read_bytes() for producer in sources for p in producer.run_root.rglob('*') if p.is_file()}
            keys = ["first/worker", "second/worker"]
            selections = [{"method_root": key, "report_path": report["path"]}
                          for key, report in zip(keys, reports)]
            grant = os.pathsep.join(str(s.run_root) for s in sources)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": grant}):
                listing = _call(consumer, "list_methods", {})
                self.assertEqual(listing["authorized_method_roots"], keys)
                self.assertEqual([row["method_root"] for row in listing["methods"]], keys)
                self.assertEqual(_call(consumer, "describe", {})["authorized_method_roots"], keys)
                for bad in ("worker", "../first/worker", str(sources[0].run_root), "missing/worker"):
                    _refused(self, consumer, "read_method", {
                        "method_root": bad, "name": "report", "version": 1}, "invalid_request")
                    _refused(self, consumer, "apply_method", {
                        "method_root": bad, "name": "report", "version": 1,
                        "slots": 1, "parameters": [{"n": 2}]}, "invalid_request")
                    with self.assertRaises(WORKER.WorkerRefused):
                        VERBS.read_selected_report(consumer, dict(selections[0], method_root=bad))
                self.assertEqual(consumer.ledger["method_development"]["reuses"], [])
                for value, key in enumerate(keys):
                    selection = {"method_root": key, "name": "report", "version": 1}
                    read = _call(consumer, "read_method", dict(selection, report_reference=reports[value]["reference"]))
                    self.assertEqual(read["experiments"][0]["report"]["data"], {"value": value})
                    self.assertTrue(read["untrusted"])
                    derived = _call(consumer, "propose_method", {
                        "name": "derived-" + ("first" if value == 0 else "second"),
                        "python_source": "def construct(p): return p", "statement": statement,
                        "predecessor": selection, "rationale": "Explicit original-source selection."})
                    self.assertEqual(derived["predecessor"], selection)
                    reused = _call(consumer, "apply_method", dict(selection, slots=1, parameters=[{"n": 2}]))
                    entry, = reused["experiments"]
                    self.assertEqual(VERBS.read_report(consumer.run_root, entry)[1], {"value": value})
                    self.assertTrue((consumer.run_root/entry["path"]).resolve().is_relative_to(consumer.run_root.resolve()))
                    repeated = _call(consumer, "apply_method", dict(selection, slots=1, parameters=[{"n": 2}]))
                    self.assertEqual(repeated["inputs"], 2)
                    self.assertEqual(_call(consumer, "feedback", selection)["counts"], {"research_report": 2})
                with patch.object(subprocess, "Popen", side_effect=AssertionError("report read executed code")):
                    self.assertEqual([VERBS.read_selected_report(consumer, s)[1] for s in selections],
                                     [{"value": 0}, {"value": 1}])
                _propose(consumer, 'import json\ndef construct(p):\n    return {n:json.load(open(n)) for n in ("a.json", "b.json")}\n',
                         name="join", statement=statement)
                joined = _call(consumer, "run_method", {"name": "join", "slots": 1, "parameters": [{"n": 2}],
                    "input_files": dict(zip(("a.json", "b.json"), selections))})
                self.assertEqual(VERBS.read_report(consumer.run_root, joined["experiments"][0])[1],
                                 {"a.json": {"value": 0}, "b.json": {"value": 1}})
                self.assertEqual(len(consumer.ledger["method_development"]["reuses"]), 2)
                copies = consumer.run_root/"method-experiments/reused"
                self.assertEqual({p.name for p in copies.iterdir()}, {"first%2Fworker", "second%2Fworker"})
                self.assertEqual(consumer.ledger["candidates"], [])
                self.assertEqual(consumer.ledger["validations"], [])
            self.assertEqual(original, {p:p.read_bytes() for producer in sources for p in producer.run_root.rglob('*') if p.is_file()})
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.pathsep.join([str(sources[1].run_root),
                    str(sources[0].run_root), str(sources[0].run_root)])}):
                self.assertEqual(set(_call(consumer, "list_methods", {})["authorized_method_roots"]), set(keys))
                own = _call(sources[0], "list_methods", {})
                self.assertEqual(own["authorized_method_roots"], [keys[1]])
                self.assertEqual(own["excluded_method_roots"], [{"method_root": keys[0], "reason": "use run_method in its own run"}])

    def test_method_root_selectors_use_only_needed_suffix_and_deduplicate_aliases(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            first, second = (base/name/"shared/worker" for name in ("first", "second"))
            first.mkdir(parents=True)
            alias = base/"alias"
            alias.symlink_to(first, target_is_directory=True)
            worker = WORKER.Worker(base/"consumer", PROGRAM)
            roots = [first, second, base/"unique", alias]
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.pathsep.join(map(str, roots))}):
                self.assertEqual(VERBS._method_roots(worker), {
                    "first/shared/worker": first, "second/shared/worker": second, "unique": base/"unique"})
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": ""}):
                self.assertEqual(VERBS._method_roots(worker), {})
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(Path(tmp).anchor)}):
                _refused(self, worker, "list_methods", {}, "invalid_request")

    def test_prior_witness_report_still_requires_exact_original_parents(self):
        witness = {"target_presentation_id": "verification-receipt-sha256-" + "0"*64,
                   "target_to_source_labels": {"x": "x"},
                   "target_basis_gauge": {"x|x|x": [[{"rat": [1, 1]}]]}}
        annotated = dict(witness, derivation="An explanation is not an extra witness field")
        statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
        statement.pop("max_rank")
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp)/"producer", PROGRAM)
            consumer = WORKER.Worker(Path(tmp)/"consumer", "free-exploration")
            _propose(producer, 'def construct(p):\n    return ' + repr(annotated), name="gauge", statement=statement)
            report, = _call(producer, "run_method", {"name": "gauge", "slots": 1,
                "parameters": [{"n": 2}]})["experiments"]
            request = dict(presentation_ids=[witness["target_presentation_id"]]*2,
                categorical_profile="fusion_category", seconds=1,
                supplied_witness={"method_root": "producer", "report_path": report["path"]})
            report_file = producer.run_root / report["path"] / "report.json"
            original = report_file.read_bytes()
            VERBS.jsonschema.Draft202012Validator(VALIDATE.compare_matrix.parameters).validate(request)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                    patch.object(VALIDATE, "retained_roots", return_value=[]), \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("report supplies no parent proof")):
                result = _call(consumer, "compare_matrix", request)
            self.assertEqual((result["outcome"], result["stage"], result["record"]), ("unresolved", "parents", None))
            self.assertEqual(consumer.ledger["matrix_comparisons"][0]["supplied_witness"], witness)
            before = copy.deepcopy(consumer.ledger)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": ""}):
                _refused(self, consumer, "compare_matrix", request, "invalid_request")
            self.assertEqual(consumer.ledger, before)
            self.assertEqual(report_file.read_bytes(), original)

    def test_refused_first_reuse_can_retry_without_phantom_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            consumer = WORKER.Worker(Path(tmp) / "consumer", PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
            statement.pop("max_rank")
            _propose(producer, 'import json\ndef construct(p):\n    with open("report.json") as f: return json.load(f)\n',
                     name="read-report", statement=statement)
            producer.checkpoint()
            request = {"method_root": "producer", "name": "read-report", "version": 1,
                       "slots": 1, "parameters": [{"n": 2}], "input_files": {"report.json": "missing-result"}}
            directory = consumer.run_root / "method-experiments/reused/producer/read-report/v0001"
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root), "AUTOTQFT_RETAINED_ROOTS": ""}):
                with patch.object(CONFINED, "isolated_python", side_effect=AssertionError("refused input executed")):
                    _refused(self, consumer, "apply_method", request, "invalid_request")
                self.assertEqual(consumer.ledger["method_development"]["reuses"], [])
                self.assertEqual(consumer.ledger["method_development"]["experiments"], [])
                self.assertFalse(directory.exists())
                _propose(consumer, 'def construct(p):\n    return {"value": 4}\n',
                         name="make-report", statement=statement)
                report = _call(consumer, "run_method", {"name": "make-report", "slots": 1,
                                                       "parameters": [{"n": 2}]})["experiments"][0]
                request["input_files"] = {"report.json": report["path"]}
                report_file = consumer.run_root / report["path"] / "report.json"
                original = report_file.read_bytes()
                report_file.unlink()
                _refused(self, consumer, "apply_method", request, "invalid_request")
                self.assertEqual(consumer.ledger["method_development"]["reuses"], [])
                self.assertFalse(directory.exists())
                report_file.write_bytes(original)
                result = _call(consumer, "apply_method", request)
                self.assertEqual(result["inputs"], 1)
                self.assertEqual(result["experiments"][0]["reference"], "v0001/0001")
                feedback = _call(consumer, "feedback", {"method_root": "producer", "name": "read-report",
                    "version": 1, "report_reference": "v0001/0001"})
                self.assertEqual(feedback["experiments"][0]["report"]["data"], {"value": 4})
                self.assertEqual(consumer.ledger["candidates"], [])

    def test_reuse_checkpoints_follow_complete_accounting(self):
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            consumer = WORKER.Worker(Path(tmp) / "consumer", PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
            statement.pop("max_rank")
            _propose(producer, 'def construct(p):\n    return {"value": 4}\n',
                     name="report", statement=statement)
            producer.checkpoint()
            request = {"method_root": "producer", "name": "report", "version": 1,
                       "slots": 2, "parameters": [{"n": 2}, {"n": 3}]}
            checkpoints = []
            checkpoint = consumer.checkpoint

            def observe_checkpoint():
                checkpoint()
                checkpoints.append(json.loads((consumer.run_root / "worker/ledger.json").read_text()))

            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                 patch.object(consumer, "checkpoint", side_effect=observe_checkpoint), \
                 patch.object(CONFINED, "isolated_python", return_value=(
                     {"status": "completed", "exit_code": 0}, {"output-spec.json": b'{"value":4}'})):
                for count in (2, 4):
                    self.assertEqual(_call(consumer, "apply_method", request)["inputs"], count)
            self.assertTrue(checkpoints)
            for ledger in checkpoints:
                state = ledger["method_development"]
                for reuse in state["reuses"]:
                    completed = sum(e["reuse_of"] == reuse["reuse_of"] for e in state["experiments"])
                    self.assertGreater(reuse["inputs"], 0)
                    self.assertEqual(reuse["inputs"], completed)

    def test_partial_method_batches_keep_attempts_accounted_and_can_continue(self):
        from autotqft.search.deligne_test import _z2

        grant = {"backends": ["python", "julia"], "seconds": 10,
                 "memory_bytes": 2 * 1024**3, "output_bytes": 1048576}
        cases = [(stage, ordinal) for stage in ("directory", "report")
                 for ordinal in (1, 2)] + [("metadata", 1), ("candidate", 2), ("native-codec", 1)]
        for reused in (False, True):
            for stage, failed_ordinal in cases:
                with self.subTest(reused=reused, stage=stage, ordinal=failed_ordinal), \
                        tempfile.TemporaryDirectory() as tmp, \
                        patch.dict(os.environ, {"AUTOTQFT_METHOD_EXECUTION": json.dumps(grant)}):
                    producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
                    statement = dict(STATEMENT)
                    if stage != "candidate":
                        statement.update(output_profile=VERBS.REPORT_PROFILE)
                        statement.pop("max_rank")
                    language = "julia" if stage == "native-codec" else "python"
                    source = "construct(p) = Dict()" if language == "julia" else SOURCE_OK
                    _call(producer, "propose_method", {"name": "probe", "statement": statement,
                        language + "_source": source, "rationale": "Attempt-accounting control."})
                    producer.checkpoint()
                    originals = {p: p.read_bytes() for p in producer.run_root.rglob("*") if p.is_file()}
                    worker = WORKER.Worker(Path(tmp) / "consumer", PROGRAM) if reused else producer
                    verb = "apply_method" if reused else "run_method"
                    inputs = [{"n": 2}] if (stage, failed_ordinal) == ("directory", 1) else [{"n": 2}, {"n": 3}]
                    request = {"name": "probe", "slots": len(inputs), "parameters": inputs}
                    if reused:
                        request.update(method_root="producer", version=1)
                    directory = worker.run_root / "method-experiments" / (
                        "reused/producer/probe/v0001" if reused else "probe/v0001")
                    failed = directory / "experiments" / ("%04d" % failed_ordinal)
                    write_json, mkdir, read_bytes = VERBS._write_json, Path.mkdir, VERBS.EVIDENCE_FILES.read_regular
                    publish = VERBS.EVIDENCE_FILES.replace_bytes

                    def write(path, document):
                        if path.name in ("input.json", "result.json"):
                            raise OSError("redundant attempt metadata write")
                        return write_json(path, document)

                    def output_write(path, raw):
                        if ((stage == "report" and path == failed / "report.json") or
                                (stage == "candidate" and path == worker.run_root / "candidates/0002-input.json")):
                            raise OSError("controlled output write failure")
                        return publish(path, raw)

                    def make(path, *args, **kwargs):
                        if stage == "directory" and path == failed:
                            raise OSError("controlled attempt directory failure")
                        return mkdir(path, *args, **kwargs)

                    def read(path):
                        if stage == "native-codec" and path == directory / "Exact.jl":
                            raise OSError("controlled selected-codec read failure")
                        return read_bytes(path)

                    output = json.dumps(_z2()).encode() if stage == "candidate" else b'{"value":4}'
                    executor = VERBS.JULIA if language == "julia" else CONFINED
                    entry = "isolated_julia" if language == "julia" else "isolated_python"
                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                            patch.object(executor, entry, return_value=(
                                {"status": "completed", "exit_code": 0}, {"output-spec.json": output})):
                        with patch.object(VERBS, "_write_json", side_effect=write), \
                                patch.object(Path, "mkdir", make), patch.object(VERBS.EVIDENCE_FILES, "read_regular", read), \
                                patch.object(VERBS.EVIDENCE_FILES, "replace_bytes", output_write), \
                                patch.object(WORKER, "Worker", return_value=worker):
                            reply = _serve(str(worker.run_root), PROGRAM, [
                                {"id": 1, "method": PROGRAM + "." + verb, "params": request},
                                {"id": 2, "method": "shutdown", "params": {}}])[1]
                        count = len(inputs)
                        self.assertEqual(reply["result"]["slots_charged"], count)
                        saved = json.loads((worker.run_root / "worker/ledger.json").read_bytes())
                        state = saved["method_development"]
                        self.assertEqual(len(state["experiments"]), count)
                        expected = "candidate_written" if stage == "candidate" else "research_report"
                        for row in state["experiments"]:
                            failed_attempt = (stage == "native-codec" or
                                (stage in ("report", "directory", "candidate") and row["experiment"] == failed_ordinal))
                            self.assertEqual(row["classification"], "ingestion_failure" if failed_attempt else expected)
                            for obsolete in ("input.json", "result.json"):
                                self.assertFalse((worker.run_root / row["path"] / obsolete).exists())
                        self.assertEqual([r["inputs"] for r in state["reuses"]], [count] if reused else [])
                        self.assertEqual({r["candidate_record_id"] for r in state["experiments"] if r["candidate_record_id"]},
                                         {r["candidate_record_id"] for r in saved["candidates"]})
                        # No resume, replay or historical source migration: the
                        # next explicit input gets a fresh, nonaliased ordinal.
                        continued = _call(worker, verb, dict(request, slots=1, parameters=[{"n": 2}]))
                        self.assertEqual(continued["experiments"][0]["reference"], "v0001/%04d" % (count + 1))
                        if reused:
                            self.assertEqual(continued["inputs"], count + 1)
                            self.assertTrue(all(p.read_bytes() == raw for p, raw in originals.items()))
                        self.assertEqual(worker.ledger["validations"], [])
                        feedback_request = {"name": "probe"}
                        if reused:
                            feedback_request.update(method_root="producer", version=1)
                        with patch.object(subprocess, "Popen", side_effect=AssertionError("feedback executed")):
                            feedback = _call(worker, "feedback", feedback_request)
                        self.assertEqual(sum(feedback["counts"].values()), count + 1)

    def test_interrupted_batch_keeps_each_completed_attempt_readable(self):
        from autotqft.search.deligne_test import _z2

        # An interruption in a later input must not erase earlier complete
        # outputs or nonresults from the on-disk research history. This is
        # completed-attempt persistence, not resuming a process or its state.
        cases = (
            ("report", VERBS.REPORT_PROFILE, "completed", b'{"value":4}', "research_report"),
            ("candidate", STATEMENT["output_profile"], "completed",
             CI.canonical_bytes(_z2()), "candidate_written"),
            ("failure", VERBS.REPORT_PROFILE, "execution_failed", b"", "implementation_failure"),
        )
        for reused in (False, True):
            for name, profile, status, raw, expected in cases:
                with self.subTest(reused=reused, outcome=expected), tempfile.TemporaryDirectory() as tmp:
                    producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
                    statement = dict(STATEMENT, output_profile=profile)
                    if profile == VERBS.REPORT_PROFILE:
                        statement.pop("max_rank")
                    _propose(producer, SOURCE_OK, name=name, statement=statement)
                    producer.checkpoint()
                    worker = WORKER.Worker(Path(tmp) / "consumer", PROGRAM) if reused else producer
                    request = {"name": name, "slots": 2, "parameters": [{"n": 2}, {"n": 3}]}
                    if reused:
                        request.update(method_root="producer", version=1)
                    verb = "apply_method" if reused else "run_method"
                    calls = []

                    def execute(*args, **kwargs):
                        calls.append(None)
                        if len(calls) == 2:
                            raise KeyboardInterrupt("controlled later-input interruption")
                        return {"status": status, "exit_code": 0 if status == "completed" else 1}, {"output-spec.json": raw}

                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                            patch.object(CONFINED, "isolated_python", side_effect=execute):
                        with self.assertRaises(KeyboardInterrupt):
                            _call(worker, verb, request)
                    ledger_path = worker.run_root / "worker/ledger.json"
                    saved = json.loads(ledger_path.read_text()) if ledger_path.exists() else {}
                    state = saved.get("method_development", {})
                    self.assertEqual(len(state.get("experiments", [])), 1)
                    record = state["experiments"][0]
                    self.assertEqual((record["reference"], record["classification"]), ("v0001/0001", expected))
                    self.assertEqual(len(saved["candidates"]), int(name == "candidate"))
                    self.assertEqual(saved["validations"], [])  # emission is never a category proof
                    if reused:
                        self.assertEqual(state["reuses"][0]["inputs"], 1)
                    if name == "report":
                        self.assertEqual(VERBS.read_report(worker.run_root, record)[1], {"value": 4})
                    if name == "candidate":
                        candidate = saved["candidates"][0]
                        presentation = json.loads((worker.run_root / candidate["artifact"]).read_text())
                        self.assertEqual(presentation, _z2())
                    # Explicit continuation in the same live worker does not
                    # reuse the interrupted directory or rerun the first input.
                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}), \
                            patch.object(CONFINED, "isolated_python", return_value=(
                                {"status": status, "exit_code": 0}, {"output-spec.json": raw})):
                        continued = _call(worker, verb, dict(request, slots=1, parameters=[{"n": 3}]))
                    self.assertEqual(continued["experiments"][0]["reference"], "v0001/0003")
                    after = json.loads(ledger_path.read_text())["method_development"]
                    self.assertEqual(after["experiments"][0], record)
                    self.assertEqual(len(after["experiments"]), 2)
                    if reused:
                        self.assertEqual(after["reuses"][0]["inputs"], 2)

    def test_unreadable_reuse_inputs_leave_no_copy_and_can_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
            statement.pop("max_rank")
            _propose(producer, 'def construct(p):\n    return {"value": p["n"] ** 2}\n',
                     name="report", statement=statement)
            producer.checkpoint()
            source = producer.run_root / "method-experiments/report/v0001"
            request = {"method_root": "producer", "name": "report", "version": 1,
                       "slots": 1, "parameters": [{"n": 2}]}
            failures = [("kit.py.txt", b"\xff"), ("method.py.txt", b"\xff"),
                        ("STATEMENT.json", b"{"), ("kit.py.txt", None)]
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                for index, (filename, damaged) in enumerate(failures):
                    with self.subTest(filename=filename, damaged=damaged):
                        consumer = WORKER.Worker(Path(tmp) / ("consumer%d" % index), PROGRAM)
                        path = source / filename
                        original = path.read_bytes()
                        if damaged is None:
                            path.unlink()
                        else:
                            path.write_bytes(damaged)
                        try:
                            with patch.object(CONFINED, "isolated_python", side_effect=AssertionError("unreadable input executed")):
                                _refused(self, consumer, "read_method",
                                         {key: request[key] for key in ("method_root", "name", "version")},
                                         "invalid_request")
                                _refused(self, consumer, "apply_method", request, "invalid_request")
                            consumer.checkpoint()
                            retained = json.loads((consumer.run_root / "worker/ledger.json").read_text())
                            self.assertEqual(retained["method_development"]["reuses"], [])
                            self.assertEqual(retained["method_development"]["experiments"], [])
                            self.assertFalse((consumer.run_root / "method-experiments/reused").exists())
                        finally:
                            path.write_bytes(original)
                        result = _call(consumer, "apply_method", request)
                        self.assertEqual(result["inputs"], 1)
                        self.assertEqual(result["experiments"][0]["classification"], "research_report")
                        self.assertEqual(result["experiments"][0]["reference"], "v0001/0001")
                        self.assertEqual(consumer.ledger["validations"], [])
                        # Successful reuse freezes this run's helper as well as its method.
                        helper = source / "kit.py.txt"
                        helper_raw = helper.read_bytes()
                        helper.write_bytes(b"\xff")
                        try:
                            repeated = _call(consumer, "apply_method", request)
                        finally:
                            helper.write_bytes(helper_raw)
                        self.assertEqual(repeated["inputs"], 2)
                        self.assertEqual(repeated["experiments"][0]["classification"], "research_report")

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
            with patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("a report must not enter category validation")) as verify, \
                    patch.object(EXECUTION, "resolve_parameter", side_effect=AssertionError("a report must not construct a category")) as construct:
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
                empty_partition = {"candidate_record_ids": [], "categorical_profile": "fusion_category",
                                   "identity_method": "recorded_comparisons"}
                with patch.object(subprocess, "Popen", side_effect=AssertionError("reading launched a process")), \
                        patch.object(VALIDATE, "read_matrix_partition", side_effect=AssertionError("empty selection requested proof")):
                    for verb in ("feedback", "read_method"):
                        for reference in ("", row["reference"]):
                            selected = dict(request, method_root="", report_reference=reference)
                            if verb == "feedback":
                                selected["selected_partition"] = empty_partition
                            VERBS.jsonschema.validate(selected, getattr(VERBS, verb).parameters)
                            view = _call(worker, verb, selected)
                            self.assertEqual("report" in view["experiments"][0], bool(reference))
                            if reference:
                                self.assertEqual(view["experiments"][0]["report"]["data"], data)
                            if verb == "feedback":
                                self.assertIsNone(view["selected_partition"])
                            else:
                                self.assertIsNone(view["method_root"])
                        for key in ("method_root", "report_reference"):
                            for invalid in (False, 0, [], {}, "/"):
                                _refused(self, worker, verb, dict(request, **{key: invalid}), "invalid_request")
                    for invalid in ({}, dict(empty_partition, candidate_record_ids=False),
                                    dict(empty_partition, categorical_profile="wrong"),
                                    dict(empty_partition, identity_method="wrong"),
                                    dict(empty_partition, candidate_record_ids=["unowned"])):
                        _refused(self, worker, "feedback", dict(request, selected_partition=invalid), "invalid_request")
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

                verify.assert_not_called()
                construct.assert_not_called()

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "exact native verifier is required; no scientific verdict")
    def test_complete_matrix_worker_proofs_and_negative_feedback(self):
        """Ordinary complete m=2 NF/NFR, coherence failures and actual receiving.

        These controls require no optional coefficient/splitting certificate.
        The bad blocks stay invertible, so rejection must reach coherence.
        A scripted method supplies known data, not a model discovery.
        """
        nfr = REPRESENTATIONS.alternating_four()
        nf = dict(nfr, R={})
        broken_nf, broken_nfr = CI.copy_exact(nf), CI.copy_exact(nfr)
        # In this recorded gauge F(3,3,3;1)=I_2 and R(3,3;3) is the
        # two-dimensional exchange matrix. Scaling just these blocks by two
        # keeps their determinants nonzero and preserves all unit blocks.
        for spec, table, prefix in ((broken_nf, "F", "3|3|3|1|"),
                                    (broken_nfr, "R", "3|3|3|")):
            keys = [key for key in spec[table] if key.startswith(prefix)]
            self.assertEqual(len(keys), 4)
            block = [spec[table][key]["rat"] for key in keys]
            self.assertTrue(all(q == 1 for p, q in block))
            a, b, c, d = (p for p, q in block)
            self.assertIn(a*d-b*c, (-1, 1))
            for key in keys:
                spec[table][key]["rat"][0] *= 2
        self._check_matrix_method_cases([
            ("fusion", FUSION, nf, "PROVED", {}),
            ("braided", BRAIDED, nfr, "PROVED", {}),
            ("wrong-associator", FUSION, broken_nf, "DISPROVED", {}),
            ("wrong-braiding", BRAIDED, broken_nfr, "DISPROVED", {}),
        ], expected_failures={"wrong-associator": "pentagon", "wrong-braiding": "matrix hexr"})

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "exact native verifier is required; no scientific verdict")
    def test_matrix_coefficient_splitting_inputs_and_reuse(self):
        """Optional exact inputs, fallback, source binding and fresh method reuse.

        Preserve the former compound test's entire six-case qualification.
        This is separately selectable from the ordinary matrix research chain.
        """
        fixture = Path(__file__).resolve().parents[3] / "fixtures" / "a4_neargroup_classification_certificate.json"
        nf = CI.loads_exact_json(fixture.read_text())["classes"][0]["representative_spec"]
        nfr = REPRESENTATIONS.alternating_four()
        split_spec, construction = REPRESENTATIONS.quantum_double(
            ["0:1", "0:1p", "0:1pp", "0:3"], group="A4", with_construction_data=True)
        splitting_basis = {"simple_modules": [{"label":r["label"], "vector_space_dimension":r["vector_space_dimension"]}
                                               for r in construction["simple_modules"]],
                           "fusion_basis": construction["fusion_basis"]}
        # Inert annotations remain original proposed input throughout the real
        # verifier/receiving/reuse chain, even when they use mathematical names.
        note = {"rat": "annotation, not a scalar", "polynomial": [0] * 100}
        splitting_basis["note"] = note
        splitting_basis["simple_modules"][0]["note"] = note
        splitting_basis["fusion_basis"]["channels"][0]["note"] = note
        # Prepare ordinary untrusted inputs through the existing native codec;
        # the independent closed verifier must still check the images and all
        # equations. This is not another coordinate implementation or proof.
        with tempfile.TemporaryDirectory() as temporary:
            inputs, output = Path(temporary) / "inputs.json", Path(temporary) / "coordinates.json"
            inputs.write_text(json.dumps([nf, nfr, split_spec]))
            subprocess.run(JuliaProcessRuntime.from_environment(os.environ).command("-e", '''
include(joinpath(ARGS[1],"src","Verify.jl")); using JSON
CF=Verify.CoefficientFields
documents=map(JSON.parsefile(ARGS[2])) do spec
    inputs=unique([Verify.SpecIO.rebuild_exact(v) for name in ("F","R") for v in values(spec[name])])
    append!(inputs,conj.(inputs)); unique!(inputs)
    home=CF.relative_coefficient_home(inputs;reduced=true,descriptor=false,keep_relative=true)
    CF.coefficient_home_coordinates(home;encode_scalar=Verify.Exact.serialize_qqbar)
end
open(io->JSON.print(io,documents),ARGS[3],"w")
''', str(fixture.parents[1] / "jl"), str(inputs), str(output)), check=True, capture_output=True)
            nf_coordinates, nfr_coordinates, split_coordinates = json.loads(output.read_text())
        broken_nf, broken_nfr = CI.copy_exact(nf), CI.copy_exact(nfr)
        broken_nf["F"] = {key: {"rat": [0, 1]} for key in nf["F"]}
        broken_nfr["R"] = {key: {"rat": [0, 1]} for key in nfr["R"]}
        self._check_matrix_method_cases([
            ("fusion", FUSION, nf, "PROVED", {"coefficient_coordinates": nf_coordinates}),
            ("braided", BRAIDED, nfr, "PROVED", {"coefficient_coordinates": nfr_coordinates}),
            ("zero-associator", FUSION, broken_nf, "DISPROVED", {}),
            ("zero-braiding", BRAIDED, broken_nfr, "DISPROVED", {}),
            ("splitting", BRAIDED, split_spec, "PROVED",
             {"coefficient_coordinates": split_coordinates, "splitting_basis": splitting_basis}),
            ("false-splitting", BRAIDED, split_spec, "PROVED",
             {"coefficient_coordinates": split_coordinates, "splitting_basis": {}}),
        ], reuse=True)

    def _check_matrix_method_cases(self, cases, *, reuse=False, expected_failures=None):
        for name, constructor, spec, verdict, auxiliary in cases:
            with self.subTest(profile=name), tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as consumer:
                self.assertGreater(max(row[3] for row in spec["N"]), 1)
                worker = WORKER.Worker(tmp, PROGRAM)
                statement = dict(STATEMENT, output_profile=constructor.PRESENTATION_PROFILE,
                                 subject="Known complete matrix data with controlled coordinate/coherence faults",
                                 assumptions=["Use the complete stored exact presentation and its gauge."],
                                 theorem_dependencies=[], intended_benefit="Qualify the complete matrix method consumer.")
                field = "R" if constructor.braided else "F"
                coordinates = auxiliary.get("coefficient_coordinates")
                proposed_basis = auxiliary.get("splitting_basis")
                source = '''from autotqft_method_kit import presentation
def construct(parameters):
    if parameters.get('n') == 3:
        import json
        with open('parent.json') as f: value = json.load(f)
    else:
        spec = %r
        value = dict(%r, spec=presentation(spec['labels'], spec['unit'], spec['N'],
            spec['F'], %s, ring=spec['ring'], cat=spec['cat'], indexing=spec['indexing'],
            coefficient_field=spec.get('coefficient_field')))
    if parameters.get('k') == -1:
        value['spec']['%s'] = {key: {'rat': [0, 1]} for key in value['spec']['%s']}
    return value
''' % (spec, auxiliary, "spec['R']" if constructor.braided else "None", field, field)
                version = 1
                if name in ("fusion", "braided"):
                    # The same full path starts with a missing matrix channel,
                    # reads the actual intake feedback, then repairs its source.
                    incomplete = copy.deepcopy(spec)
                    missing = next(iter(incomplete[field]))
                    incomplete[field].pop(missing)
                    _propose(worker, "def construct(p):\n    return " + repr(incomplete), name=name, statement=statement)
                    rejected = _call(worker, "run_method", {"name": name, "slots": 1, "parameters": [{"n": 2}]})
                    self.assertEqual(rejected["candidates"], [])
                    feedback = _call(worker, "feedback", {"name": name})
                    self.assertEqual(feedback["counts"], {"invalid_output": 1})
                    self.assertEqual(feedback["experiments"][0]["coordinate_diagnostics"], {field: {
                        "missing_count": 1, "missing_examples": [missing]}})
                    self.assertEqual(worker.ledger["validations"], [])
                    revision = _call(worker, "revise_method", {"name": name, "python_source": source,
                        "rationale": "Restore the exact missing matrix coordinate reported by intake.",
                        "addresses": [rejected["experiments"][0]["reference"]]})
                    version = revision["version"]
                else:
                    _propose(worker, source, name=name, statement=statement)
                with patch.object(EXECUTION, "resolve_parameter", side_effect=AssertionError("supplied matrix data invoked completion")) as construct:
                    run, validations = _run_and_validate(worker, name, [{"n": 2}])
                construct.assert_not_called()
                self.assertEqual(run["experiments"][0]["classification"], "candidate_written")
                mathematical_input = CI.loads_canonical_document((Path(tmp) / "candidates" / "0001-input.json").read_bytes())
                self.assertEqual(mathematical_input, {"spec": spec, **auxiliary} if auxiliary else spec)
                self.assertEqual(worker.ledger["candidates"][0]["categorical_profile"],
                                 "braided_fusion_category" if constructor.braided else "fusion_category")
                validation, = validations
                self.assertEqual(validation["verification_outcome"], verdict)
                self.assertEqual(validation["verification_proved"], verdict == "PROVED")
                self.assertEqual(validation["outcome"],
                                 "verifier_positive" if verdict == "PROVED" else "verifier_rejection", validation)
                self.assertEqual(validation["stage_reached"], "retention" if verdict == "PROVED" else "verification")
                self.assertEqual(validation["retained_root"], "verification/0001" if verdict == "PROVED" else None)
                self.assertEqual(validation["identity"]["status"], "not_computed")
                self.assertFalse((Path(tmp) / "validations").exists())
                proof_root = Path(tmp) / validation["complete_verification_root"]
                with patch("subprocess.Popen", side_effect=AssertionError("reopening must not recompute")):
                    execution = RECORD.reopen(proof_root / RECORD.FILE)
                    feedback = _call(worker, "feedback", {"name": name})
                self.assertEqual(execution.outcome, verdict)
                self.assertEqual(execution.scope, "NFR" if constructor.braided else "NF")
                self.assertEqual(execution.input_bytes, CI.source_bytes(spec))
                self.assertEqual(execution.witnesses, {key: CI.source_bytes(value) for key, value in auxiliary.items()})
                if proposed_basis is not None:
                    fusion = next(row for row in execution.body["checks"] if row["stage"] == "fusion")
                    self.assertEqual("complete splitting basis" in fusion["detail"], name == "splitting")
                for key in auxiliary:
                    changed = json.loads(execution.raw)
                    changed["body"]["witnesses"][key] = "eyJjaGFuZ2VkIjp0cnVlfQ=="
                    with self.assertRaises(ValueError):
                        RECORD.CategoryRecord.load(CI.source_bytes(changed))
                row, = feedback["experiments"]
                self.assertEqual(row["validation"]["verification_outcome"], verdict)
                if verdict == "DISPROVED":
                    self.assertEqual(row["outcome_class"], "mathematical_counterexample")
                    self.assertEqual(row["diagnosis"]["status"], "diagnosed")
                    if name in (expected_failures or {}):
                        self.assertIn(expected_failures[name], execution.body["checks"][-1]["detail"].lower())
                        if constructor.braided:
                            self.assertEqual(execution.body["checks"][-2]["outcome"], "PROVED")
                    with self.assertRaisesRegex(ValueError, "positive proof"):
                        category_input.export_category_input(proof_root)
                    self.assertEqual(category_handoff.inspect_category_run(tmp)["complete_category_input_ordinals"], [])
                else:
                    self.assertEqual(row["outcome_class"], "complete_verified_identity_unresolved")
                    self.assertIn("complete category and proof retained", row["validation"]["reason"])
                    self.assertNotIn("construction retained", row["validation"]["reason"])
                    # Reuse the proved NF premise of NFR without reminting it;
                    # the reverse direction must not invent a braiding proof.
                    with patch.object(PAIR, "compare_inputs", wraps=PAIR.compare_inputs) as compare, \
                            patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("scope selection repeated verification")) as verify, \
                            patch.object(subprocess, "Popen", side_effect=AssertionError("reflexive comparison launched algebra")):
                        pair = _call(worker, "compare_matrix", {
                            "presentation_ids": [run["candidates"][0]["candidate_record_id"]]*2,
                            "categorical_profile": "fusion_category" if constructor.braided else "braided_fusion_category",
                            "seconds": 10})
                        if constructor.braided:
                            compare.assert_called_once()
                            self.assertEqual(compare.call_args.args, (execution.input_bytes,)*2)
                            self.assertFalse(compare.call_args.kwargs["braided"])
                            self.assertEqual((pair["outcome"], pair["stage"]), ("EQUIVALENT", "complete"), pair)
                            self.assertEqual(VALIDATE.read_matrix_comparison(tmp, pair)["scope"], "NF")
                        else:
                            compare.assert_not_called()
                            self.assertEqual((pair["outcome"], pair["stage"]), ("unresolved", "parents"), pair)
                        verify.assert_not_called()
                        self.assertEqual(RECORD.reopen(proof_root / RECORD.FILE).raw, execution.raw)
                    # One actual proof serves execution, public receiving and
                    # lattice navigation; no second matrix verification fixture.
                    (proof_root / "RESULT.json").write_bytes(b'{"note":"unbound research summary"}')
                    original = {p.name: p.read_bytes() for p in proof_root.iterdir() if p.is_file()}
                    brief, task = Path(consumer) / "brief.md", Path(consumer) / "task"
                    brief.write_text("Inspect this complete fusion input; no physical target is assumed.")
                    with patch.object(subprocess, "Popen", side_effect=AssertionError("receiving must not reconstruct or verify")):
                        bare_proof = category_input.export_category_input(proof_root)
                        self.assertIsNone(bare_proof["source_candidate"])
                        category_root = Path(tmp) / validation["retained_root"]
                        exported = category_input.export_category_input(category_root)
                        self.assertEqual(exported["complete_presentation"], spec)
                        self.assertFalse((category_root / "CONSTRUCTION.json").exists())
                        self.assertNotIn("constructor_route", exported["retained_result"])
                        self.assertEqual(exported["construction_context"]["recorded_construction"]["availability"], "not_recorded_by_complete_verification")
                        self.assertIsNone(exported["source_parameter"])
                        self.assertIsNone(exported["source_candidate"])
                        self.assertEqual(worker.ledger["candidates"][0]["method_origin"]["origin"], "generated-method")
                        self.assertEqual(exported["identity_status"], "not_computed")
                        from autotqft.search.programs import retained as RETAINED
                        pooled, = RETAINED.retained_roots(worker, result_ids={validation["retained_root_reference"]})
                        self.assertEqual(pooled["categorical_profile"], VALIDATE._MATRIX_PROPOSITIONS[
                            "braided_fusion_category" if constructor.braided else "fusion_category"])
                        self.assertTrue(pooled["complete_proof_only"])
                        self.assertIsNone(pooled["identity_id"])
                        selected_proof = VALIDATE._retained_matrix_parent(
                            worker, validation["verification_record_id"],
                            "braided_fusion_category" if constructor.braided else "fusion_category")
                        self.assertEqual(selected_proof["record"].raw, execution.raw)
                        selected_inputs = {"result.json": validation["retained_root_reference"],
                                           "proof.json": validation["verification_record_id"]}
                        selected = {key: json.loads(raw) for key, raw in
                                    VERBS._input_files(worker, selected_inputs).items()}
                        expected_input = {"spec": spec, **auxiliary}
                        self.assertEqual(selected, {key: expected_input for key in selected_inputs})
                        self.assertIn('"not_computed"', category_input.render_category_input(exported))
                        selected, root = category_handoff.select_category(category_run=tmp, validation=1)
                        self.assertEqual(root, category_root.resolve())
                        self.assertEqual(selected["validation"]["ordinal"], 1)
                        self.assertTrue(selected["validation"]["complete_category_input_ready"])
                        self.assertIsNone(selected["validation"]["identity"])
                        self.assertEqual(selected["validation"]["retained_result_reference"],
                                         exported["retained_result_reference"])
                        inventory = category_handoff.inspect_category_run(tmp)
                        self.assertEqual(inventory["positive_validation_ordinals"], [])
                        self.assertEqual(inventory["complete_category_input_ordinals"], [1])
                        self.assertEqual(category_handoff.select_category(category_root=proof_root)[0]["identity"], None)
                        inventory, = operator_program.scan([proof_root.parent])
                        self.assertTrue(inventory["readable"])
                        self.assertEqual(inventory["disposition"], "COMPLETE_VERIFIED_IDENTITY_UNRESOLVED")
                        self.assertIsNone(inventory["identity"])
                        self.assertEqual(operator_program.transitions_for(inventory)[1]["transition"], "lattice_task")
                        unavailable = category_handoff.prepare_category_run_task(
                            task, run_root=tmp, validation=1, brief=brief, profile=TQFT.PROFILE)
                        self.assertEqual(unavailable["status"], "interpretation_unavailable")
                        ready = category_handoff.prepare_category_run_task(
                            task, run_root=tmp, validation=1, brief=brief,
                            profile=TQFT.PROFILE, allow_uninterpreted=True)
                        self.assertTrue(ready["task_created"])
                        _, files, _ = lattice_task.read_task(task)
                        self.assertEqual(json.loads(files["category.json"]), exported)
                        self.assertEqual(json.loads(files["interpretation.json"])["status"], "unsupported")
                        self.assertEqual(files["retained-verification_record.json"], execution.raw)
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
                    receipt_id = ledger["verification_record_id"]
                    ledger["verification_record_id"] = "different-proof"
                    worker.checkpoint()
                    with self.assertRaisesRegex(ValueError, "proof"):
                        category_handoff.inspect_category_run(tmp)
                    ledger["verification_record_id"] = receipt_id
                    worker.checkpoint()
                    proposed = worker.ledger["candidates"][0]
                    candidate_path = Path(tmp) / proposed["artifact"]
                    candidate_raw = candidate_path.read_bytes()
                    profile = proposed["categorical_profile"]
                    for change in ("spec", "profile", *(("coordinates",) if coordinates is not None else ())):
                        altered = json.loads(candidate_raw)
                        if change == "spec":
                            altered.get("spec", altered)["cat"] += "-other-presentation"
                        elif change == "profile":
                            proposed["categorical_profile"] = "wrong-profile"
                        else:
                            altered.pop("coefficient_coordinates")
                        candidate_path.write_bytes(CI.canonical_bytes(altered))
                        worker.checkpoint()
                        with self.assertRaises(ValueError):
                            category_handoff.inspect_category_run(tmp)
                        with self.assertRaises(ValueError):
                            VALIDATE._matrix_parent(worker.run_root, proposed, ledger, profile)
                        proposed["categorical_profile"] = profile
                    candidate_path.write_bytes(candidate_raw)
                    worker.checkpoint()
                    # A later, explicitly authorized session reuses the frozen
                    # method, not the old verdict; this fixed output is no new
                    # category claim even though its method input is fresh.
                    if not reuse:
                        continue
                    reuser = WORKER.Worker(Path(consumer) / "matrix-reuse", PROGRAM)
                    self.assertEqual(_call(reuser, "list_methods", {})["methods"], [])
                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": tmp,
                            "AUTOTQFT_RETAINED_ROOTS": os.pathsep.join((str(proof_root.parent), str(category_root.parent)))}):
                        listed, = [row for row in _call(reuser, "list_methods", {})["methods"]
                                   if row["version"] == version]
                        self.assertTrue(listed["available"])
                        parent_input = {"parent.json": validation["retained_root_reference"]}
                        request = {"method_root": Path(tmp).name, "name": name, "version": version, "slots": 1,
                                   "input_files": parent_input}
                        applied = _call(reuser, "apply_method", dict(request, parameters=[{"n": 3}]))
                        self.assertEqual(applied["slots_charged"], 1)
                        reused = _call(reuser, "validate", {"candidate_record_id": applied["candidates"][0]["candidate_record_id"]})
                        self.assertEqual(reused["verification_outcome"], "PROVED")
                        self.assertEqual(reused["outcome"], "verifier_positive")
                        self.assertEqual(reused["retained_root"], "verification/0001")
                        self.assertEqual(_call(reuser, "feedback", {
                            "name": name, "version": version, "method_root": Path(tmp).name})["counts"],
                            {"complete_verified_identity_unresolved": 1})
                        self.assertEqual(category_handoff.inspect_category_run(reuser.run_root)["complete_category_input_ordinals"], [1])
                        # A later counterexample is feedback, not authority over
                        # the earlier complete proof or future experiments.
                        corrupted = _call(worker, "run_method", {"name": name, "slots": 1,
                            "parameters": [{"n": 3, "k": -1}], "input_files": parent_input})
                        rejected = [_call(worker, "validate", {"candidate_record_id": row["candidate_record_id"]})
                                    for row in corrupted["candidates"]]
                        self.assertEqual(rejected[0]["verification_outcome"], "DISPROVED")
                        self.assertTrue(_call(reuser, "list_methods", {})["methods"][0]["available"])
                    self.assertEqual({p.name: p.read_bytes() for p in proof_root.iterdir() if p.is_file()}, original)

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "exact native verifier is required; no scientific verdict")
    def test_coordinate_failures_reach_feedback_without_refuting_the_category(self):
        source = SOURCE_OK.replace("    return presentation(", "    spec = presentation(") + '''
    spec['indexing'] = 'multiplicity@v2'
    spec['F'] = {key + '|1|1|1|1': value for key, value in spec['F'].items()}
    spec['R'] = {key + '|1|1': value for key, value in spec['R'].items()}
    return {'spec': spec, 'coefficient_coordinates': parameters['coordinates']} if 'coordinates' in parameters else spec
'''
        statement = CI.copy_exact(STATEMENT)
        statement["input_domain"]["parameter_schema"]["additionalProperties"] = True
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(tmp, PROGRAM)
            _propose(worker, source, name="wrong-coordinates",
                     statement=statement)
            for coordinates, detail in (
                    ({"fields": [], "values": [[{"rat": [1, 1]}, "0/1"]]}, "matrix coefficient image is not exact"),
                    ({"fields": [{"root": {"rat": [1, 1]}, "polynomial": ["-1/1"]}],
                      "values": []}, "positive-degree polynomial")):
                with self.subTest(coordinates=coordinates):
                    run, validations = _run_and_validate(worker, "wrong-coordinates", [{"n": 2, "coordinates": coordinates}])
                    self.assertEqual(run["experiments"][0]["classification"], "candidate_written", run["experiments"])
                    validation, = validations
                    self.assertEqual(validation["verification_outcome"], "UNRESOLVED")
                    self.assertEqual(validation["outcome"], "unresolved")
                    self.assertFalse(validation["verification_proved"])
                    self.assertIsNone(validation["retained_root"])
                    self.assertIn(detail, validation["reason"])
                    with patch.object(subprocess, "Popen", side_effect=AssertionError("diagnosis reran algebra")):
                        feedback = _call(worker, "feedback", {"name": "wrong-coordinates"})
                        diagnosis = feedback["experiments"][-1]["diagnosis"]
                        self.assertEqual(diagnosis["outcome"], "UNRESOLVED")
                        self.assertEqual(validation["reason"], "UNRESOLVED: " + diagnosis["first_failure"])
                        self.assertIn(detail, diagnosis["first_failure"])
                        self.assertEqual(diagnosis["checks"][-1]["outcome"], "UNRESOLVED")
                        read = _call(worker, "read_method", {"name": "wrong-coordinates"})
                        self.assertEqual(read["experiments"][-1]["diagnosis"], diagnosis)
            self.assertEqual(category_handoff.inspect_category_run(tmp)["complete_category_input_ordinals"], [])
            original = {p.relative_to(worker.run_root): p.read_bytes()
                        for p in (worker.run_root / "verification").rglob("*") if p.is_file()}
            # The same complete category without optional arithmetic succeeds;
            # neither failed proposal is a refutation or an accepted category.
            _, revised = _run_and_validate(worker, "wrong-coordinates", [{"n": 2}])
            self.assertEqual(revised[0]["verification_outcome"], "PROVED")
            self.assertEqual({p: (worker.run_root / p).read_bytes() for p in original}, original)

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
        statement = dict(STATEMENT, output_profile=(BRAIDED if braided else FUSION).PRESENTATION_PROFILE,
            subject="Selected complete matrix comparison controls",
            assumptions=["Known complete A4 and Z2 data in their stated bases"], theorem_dependencies=[])
        source = ("def construct(parameters):\n    k = parameters.get('k', 0)\n"
                  "    return None if k < 0 else " + repr([base, permuted, third]) + "[k % 3]")
        with tempfile.TemporaryDirectory(prefix="method-matrix-comparison-") as tmp:
            worker = WORKER.Worker(tmp, "free-exploration")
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
                empty = _call(worker, "feedback", dict(feedback_request,
                    selected_partition=dict(selection, candidate_record_ids=[])))
                self.assertIsNone(empty["selected_partition"])
                for selected in ({},
                                 dict(selection, candidate_record_ids=keys[:1]*2),
                                 dict(selection, candidate_record_ids=["not-this-version"]),
                                 dict(selection, categorical_profile="ribbon_category")):
                    _refused(self, worker, "feedback", dict(feedback_request, selected_partition=selected), "invalid_request")
                other_selection = dict(selection, categorical_profile=(
                    "fusion_category" if braided else "braided_fusion_category"))
                other_request = dict(feedback_request, selected_partition=other_selection)
                if braided:
                    fusion = _call(worker, "feedback", other_request)["selected_partition"]
                    self.assertEqual((fusion["status"], fusion["categorical_profile"]),
                                     ("PAIR_REQUIRED", "fusion_category"))
                    self.assertEqual(fusion["proof_parents"], incomplete["proof_parents"])
                else:
                    _refused(self, worker, "feedback", other_request, "invalid_request")
            request = {"presentation_ids":keys[:2], "categorical_profile":profile, "seconds":240}
            for params in ({}, {"presentation_ids":keys[:1], "seconds":10},
                           *({"presentation_ids":keys[:2], "seconds":s} for s in (True, 0, -1, float("nan"), float("inf")))):
                _refused(self, worker, "compare_matrix", {"categorical_profile":profile, **params}, "invalid_request")
            _refused(self, worker, "compare_matrix", {k:v for k,v in request.items() if k != "categorical_profile"}, "invalid_request")
            _refused(self, worker, "compare_matrix", dict(request, categorical_profile="ribbon_category"), "invalid_request")
            with patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("comparison repeated category verification")) as verify, \
                    patch.object(PAIR, "compare_inputs", wraps=PAIR.compare_inputs) as decide:
                equivalent = _call(worker, "compare_matrix", request)
                distinct = _call(worker, "compare_matrix", dict(request, presentation_ids=[keys[0],keys[2]]))
            self.assertEqual(decide.call_count, 2)
            verify.assert_not_called()
            for row, expected in ((equivalent,"EQUIVALENT"),(distinct,"DISTINCT")):
                self.assertEqual(row["outcome"], expected, row)
                self.assertFalse(row["global_identity_computed"])
                self.assertFalse(row["novelty_assessed"])
                self.assertEqual(row["stage"], "complete")
                self.assertLessEqual(len(row["artifacts"]), 5)  # never duplicate the complete parent closure
                for field in ("seconds", "cpu_seconds", "native_cpu_seconds"):
                    self.assertGreaterEqual(row[field], 0)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("original read or reflexivity ran algebra")), \
                    patch.object(VALIDATE.VERIFICATION, "_sources", side_effect=AssertionError("original read requested verifier sources")) as sources:
                opened = VALIDATE.read_matrix_comparison(tmp, equivalent)
                self.assertIn(opened["result"]["evidence"]["witness_search_route"],
                              {"DIRECT_EXACT_WITNESS_REPLAY", "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY"})
                self.assertEqual(VALIDATE.read_matrix_comparison(tmp, distinct)["proof_kind"],
                                 "EXACT_SELF_BRAIDING_TRACE_EXCLUSION" if braided else
                                 "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION")
                same = _call(worker, "compare_matrix", dict(request, presentation_ids=[keys[0]]*2))
                self.assertEqual(VALIDATE.read_matrix_comparison(tmp, same)["proof_kind"], "IDENTICAL_COMPLETE_PRESENTATION")
                self.assertEqual(len(same["artifacts"]), 1)  # the original selected premises, no copied parents
                for change in ("endpoint", "verdict", "proof", "profile"):
                    altered = copy.deepcopy(equivalent)
                    if change == "endpoint":
                        altered["endpoints"][1] = {"candidate_record_id":keys[2], "validation_ordinal":3}
                    elif change == "verdict":
                        altered["outcome"] = "DISTINCT"
                    elif change == "proof":
                        altered["record"]["comparison"]["sha256"] = "0"*64
                    else:
                        altered["categorical_profile"] = "fusion_category" if braided else "braided_fusion_category"
                    with self.assertRaises(ValueError, msg=change):
                        VALIDATE.read_matrix_comparison(tmp, altered)
                exhausted = _call(worker, "compare_matrix", dict(request, seconds=1e-9))
                self.assertEqual(exhausted["outcome"], "unresolved")
                self.assertEqual(exhausted["reason"], "TimeoutError")
            sources.assert_not_called()
            # One real stalled native process, including runtime observation,
            # remains bounded; no second preflight probe or algebra process.
            with patch.object(PAIR.PROCESS.JuliaProcessRuntime, "command", return_value=[
                    sys.executable, "-c", "import time; time.sleep(10)"]) as launch:
                began = time.monotonic()
                stopped = _call(worker, "compare_matrix", dict(request, seconds=1))
            launch.assert_called_once()
            self.assertLess(time.monotonic()-began, 3)
            self.assertEqual((stopped["outcome"], stopped["stage"]), ("unresolved", "comparison"))
            self.assertIn("Timeout", stopped["detail"])
            self.assertEqual(len(stopped["artifacts"]), 1)
            self.assertIsNone(VALIDATE.read_matrix_comparison(tmp, stopped)["result"])
            # A proved C7 result whose certificate stage fails is still not an
            # accepted pair. Retain that exact attempt for a later scoped review.
            capture = PAIR.PROCESS.capture_process
            def incomplete_replay(*args, **options):
                result = capture(*args, **options)
                path = Path(options["repo"]) / "check.json"
                document = json.loads(path.read_bytes())
                document["replay"] = dict(replay_state="REPLAY_REJECTED", detail="controlled incomplete replay", proof_replay={})
                path.write_bytes(CI.source_bytes(document))
                return result
            with patch.object(PAIR.PROCESS, "capture_process", side_effect=incomplete_replay):
                failed = _call(worker, "compare_matrix", dict(request, presentation_ids=[keys[0],keys[2]]))
            self.assertEqual((failed["outcome"], failed["stage"]), ("unresolved", "comparison"))
            self.assertEqual(VALIDATE.read_matrix_comparison(tmp, failed)["result"]["outcome"], "DISTINCT")
            self.assertEqual(len(failed["artifacts"]), 1)
            self.assertEqual(failed["detail"], "controlled incomplete replay")
            witness = {"target_presentation_id": keys[1],
                "target_to_source_labels": {label:label for label in base["labels"]},
                "target_basis_gauge": {"|".join((a,b,c)):
                    [[{"rat":[int(i+j == n-1 if (a,b,c)==("3","3","3") else i==j),1]}
                      for j in range(n)] for i in range(n)] for a,b,c,n in base["N"] if n}}
            report_statement = dict(statement, output_profile=VERBS.REPORT_PROFILE,
                subject="Generate an explicit fusion-basis gauge from retained N",
                input_domain={"description": "Known A4 basis-permutation control", "parameter_schema": {"type": "object"}})
            report_statement.pop("max_rank")
            report_source = '''import json
def construct(p):
    with open('parent.json') as handle: spec = json.load(handle)['spec']
    gauge = {'|'.join((a,b,c)):
        [[{'rat':[int(i+j == n-1 if (a,b,c)==('3','3','3') else i==j),1]}
          for j in range(n)] for i in range(n)] for a,b,c,n in spec['N'] if n}
    if p.get('bad'): gauge['3|3|3'][0] = gauge['3|3|3'][1]
    return {'target_presentation_id':p['target'],
            'target_to_source_labels':{label:label for label in spec['labels']},
            'target_basis_gauge':gauge,
            'derivation':'Exchange the two multiplicity coordinates',
            'elapsed_seconds':0.125, 'outcome':'EQUIVALENT'}
'''
            report_worker = WORKER.Worker(Path(tmp)/"report-producer", PROGRAM) if braided else worker
            _propose(report_worker, report_source, name="basis-witness", statement=report_statement)
            with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": str(Path(tmp)/"verification")}):
                reports = _call(report_worker, "run_method", {"name": "basis-witness", "slots": 2,
                    "parameters": [{"target": keys[1]}, {"target": keys[1], "bad": True}],
                    "input_files": {"parent.json": validations[0][
                        "verification_record_id" if braided else "retained_root_reference"]}})["experiments"]
            self.assertEqual([row["classification"] for row in reports], ["research_report"] * 2)
            selections = [{"method_root": "report-producer", "report_path": row["path"]}
                          if braided else row["path"] for row in reports]
            # Keep current-run NF and authorized-prior NFR report consumers in
            # one existing pair qualification, not another set of parent proofs.
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(report_worker.run_root)}):
                supplied = _call(worker, "compare_matrix", dict(request, supplied_witness=selections[0]))
            self.assertEqual(supplied["outcome"], "EQUIVALENT", supplied)
            self.assertNotIn("supplied_witness", supplied)
            self.assertEqual(worker.ledger["matrix_comparisons"][supplied["ordinal"] - 1]["supplied_witness"], witness)
            report_file = report_worker.run_root / reports[0]["path"] / "report.json"
            original_report = report_file.read_bytes()
            report_file.write_bytes(b'{"outcome":"DISTINCT"}')
            with patch.object(subprocess, "Popen", side_effect=AssertionError("supplied original read ran algebra")):
                result = VALIDATE.read_matrix_comparison(tmp, supplied)
            report_file.write_bytes(original_report)
            self.assertEqual(result["result"]["evidence"]["witness_search_route"], "SUPPLIED_EXACT_WITNESS_REPLAY")
            self.assertIsNone(result["result"]["evidence"]["based_ring_isomorphism_count"])
            # Reuse the pair owner's semantic forgery controls over these real
            # worker proofs; do not construct another set of complete parents.
            from autotqft.identity.presentation_pair_test import recorded_comparison_controls
            parents = [CATEGORY_PROOF.read(Path(tmp)/"verification"/("%04d" % ordinal)) for ordinal in (1,2)]
            original_comparison = (Path(tmp)/next(iter(supplied["artifacts"].values()))).read_bytes()
            self.assertEqual(recorded_comparison_controls(original_comparison, parents), 17)
            wrong = CI.copy_exact(witness)
            wrong["target_basis_gauge"]["3|3|3"][0] = wrong["target_basis_gauge"]["3|3|3"][1]
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(report_worker.run_root)}):
                rejected = _call(worker, "compare_matrix", dict(request, supplied_witness=selections[1]))
            self.assertEqual(rejected["outcome"], "unresolved", rejected)
            kernel = VALIDATE.read_matrix_comparison(tmp, rejected)["result"]
            self.assertEqual(kernel["outcome"], "INDETERMINATE")
            self.assertEqual(rejected["detail"], kernel["detail"])
            self.assertTrue(rejected["detail"])
            self.assertIn("singular", rejected["detail"].lower())
            self.assertNotIn("supplied_witness", rejected)
            self.assertEqual(worker.ledger["matrix_comparisons"][rejected["ordinal"] - 1]["supplied_witness"], wrong)
            identical = _call(worker, "compare_matrix", dict(request, presentation_ids=[keys[1]]*2, supplied_witness=witness))
            self.assertEqual((identical["outcome"], identical["stage"]), ("unresolved", "comparison"))
            self.assertIn("F equation", identical["detail"])
            self_witness = dict(witness, target_basis_gauge={"|".join((a,b,c)):
                [[{"rat": [int(i == j), 1]} for j in range(n)] for i in range(n)]
                for a,b,c,n in base["N"] if n})
            with patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("self-map repeated category verification")) as verify:
                self_map = _call(worker, "compare_matrix", dict(request,
                    presentation_ids=[keys[1]]*2, supplied_witness=self_witness))
            verify.assert_not_called()
            self.assertEqual((self_map["outcome"], self_map["proof_kind"]),
                             ("EQUIVALENT", "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"), self_map)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("self-map read ran algebra")):
                opened = VALIDATE.read_matrix_comparison(tmp, self_map)
            self.assertEqual(opened["result"]["evidence"]["witness_search_route"], "SUPPLIED_EXACT_WITNESS_REPLAY")
            self.assertEqual(opened["result"]["evidence"]["target_basis_gauge"], self_witness["target_basis_gauge"])
            if not braided:  # This lower-level partition interface explicitly owns NF.
                with patch.object(subprocess, "Popen", side_effect=AssertionError("self partition ran algebra")):
                    self_plan = VALIDATE.read_matrix_partition(tmp, [keys[1]], profile)
                    self.assertEqual((self_plan["status"],self_plan["selected_member_count"],
                                      self_plan["terminal_input_pair_count"]), ("COMPLETE",1,0))
            feedback = _call(worker, "feedback", {"name":"matrix-pair"})
            self.assertEqual(len(feedback["matrix_comparisons"]), 10)
            self.assertTrue(all("supplied_witness" not in row for row in feedback["matrix_comparisons"]))
            self.assertEqual(feedback["matrix_comparisons"][failed["ordinal"] - 1]["detail"], failed["detail"])
            self.assertEqual(feedback["matrix_comparisons"][rejected["ordinal"] - 1]["detail"], rejected["detail"])
            self.assertIsNone(feedback["selected_partition"])
            self.assertEqual(feedback["counts"], {"complete_verified_identity_unresolved":4, "invalid_output":1})
            with patch.object(subprocess, "Popen", side_effect=AssertionError("partition ran algebra")), \
                    patch.object(VALIDATE.VERIFICATION, "_sources", side_effect=AssertionError("partition read requested verifier sources")) as sources, \
                    patch.object(VALIDATE, "_complete_input", wraps=VALIDATE._complete_input) as parent_read:
                complete = _call(worker, "feedback", feedback_request)
            sources.assert_not_called()
            self.assertEqual(parent_read.call_count, 4)  # each candidate/proof join once, not once per edge
            view = complete["selected_partition"]
            self.assertEqual((view["status"], view["selected_member_count"], view["processed_member_count"]),
                             ("COMPLETE", 4, 4))
            self.assertEqual({frozenset(c) for c in view["classes"]},
                             {frozenset((keys[0], keys[1], keys[3])), frozenset((keys[2],))})
            self.assertEqual(len(view["required_pairs"]), 3)  # two C7 edges and one exact-subject equality
            self.assertIsNone(view["next_pair"])
            self.assertEqual(view["terminal_comparison_ordinals"],
                             [r["ordinal"] for r in (equivalent, distinct, same, supplied, self_map)])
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
            bad["record"]["comparison"]["sha256"] = "0"*64
            worker.ledger["matrix_comparisons"].append(bad)
            try:
                _refused(self, worker, "feedback", feedback_request, "invalid_request")
            finally:
                worker.ledger["matrix_comparisons"].pop()
                worker.checkpoint()
            # Even a singleton with no pair needs its complete original proof.
            worker.ledger["validations"][3]["verification_record_id"] = "changed"
            try:
                _refused(self, worker, "feedback", dict(feedback_request, selected_partition=dict(
                    selection, candidate_record_ids=[keys[3]])), "invalid_request")
            finally:
                worker.ledger["validations"] = copy.deepcopy(prior_validations)
                worker.checkpoint()
            self.assertEqual(worker.ledger["validations"], prior_validations)
            self.assertEqual({p.relative_to(tmp):p.read_bytes() for p in (Path(tmp)/"verification").rglob("*") if p.is_file()}, originals)

            # A deterministic full subcategory and a generated nonabelian gauge
            # presentation meet at the same complete proof/C7 boundary. Neither
            # candidate is copied into the other program or revalidated there.
            structured = worker.dispatch("stacking.propose", {"slots": 1, "subcategories": [{
                "parent_id": validations[0]["retained_root_reference"], "simple_labels": base["labels"]}]})["candidates"][0]
            structured_id = structured["candidate_record_id"]
            with self.assertRaises(WORKER.WorkerRefused):
                _call(worker, "validate", {"candidate_record_id": structured_id})
            cross_request = dict(request, presentation_ids=[keys[1], structured_id])
            with self.assertRaises(WORKER.WorkerRefused):
                _call(worker, "compare_matrix", cross_request)  # not yet validated
            valid = worker.dispatch("stacking.validate", {"candidate_record_id": structured_id})
            self.assertEqual(valid["verification_outcome"], "PROVED", valid)
            original_candidates = copy.deepcopy(worker.ledger["candidates"])
            original_validations = copy.deepcopy(worker.ledger["validations"])
            complete_proofs = {p.relative_to(tmp): p.read_bytes() for p in (Path(tmp)/"verification").rglob("*") if p.is_file()}
            with patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("comparison reverified parents")) as verify:
                cross = _call(worker, "compare_matrix", cross_request)
            verify.assert_not_called()
            self.assertEqual(cross["outcome"], "EQUIVALENT", cross)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("recorded cross-program read ran algebra")):
                self.assertEqual(VALIDATE.read_matrix_comparison(tmp, cross)["outcome"], "EQUIVALENT")
                selected = VALIDATE.read_matrix_partition(tmp, cross_request["presentation_ids"], profile)
                self.assertEqual((selected["status"], len(selected["classes"])), ("COMPLETE", 1))
                feedback = _call(worker, "feedback", {"name": "matrix-pair"})
            self.assertIn(cross, [{"authority": cross["authority"], **row} for row in feedback["matrix_comparisons"]])
            self.assertEqual(feedback["counts"], {"complete_verified_identity_unresolved": 4, "invalid_output": 1})
            _refused(self, worker, "feedback", dict(feedback_request, selected_partition=dict(
                selection, candidate_record_ids=cross_request["presentation_ids"])), "invalid_request")
            self.assertEqual(worker.ledger["candidates"], original_candidates)
            self.assertEqual(worker.ledger["validations"], original_validations)
            self.assertEqual({p.relative_to(tmp): p.read_bytes() for p in (Path(tmp)/"verification").rglob("*") if p.is_file()}, complete_proofs)

            # A later study selects original complete proofs directly. This
            # needs neither copying candidates nor rerunning their verifier.
            receipt_ids = [row["verification_record_id"] for row in validations]
            with tempfile.TemporaryDirectory(prefix="method-matrix-receiver-") as receiver_root, \
                    patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": str(Path(tmp)/"verification")}), \
                    patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("retained comparison reverified a parent")) as verify, \
                    patch.object(EXECUTION, "resolve_parameter", side_effect=AssertionError("retained comparison rebuilt a category")) as construct:
                receiver = WORKER.Worker(receiver_root, "free-exploration")
                retained_request = dict(request, presentation_ids=receipt_ids[:2])
                retained_witness = dict(witness, target_presentation_id=receipt_ids[1])
                positive = _call(receiver, "compare_matrix", dict(retained_request, supplied_witness=retained_witness))
                negative = _call(receiver, "compare_matrix", dict(retained_request,
                    presentation_ids=[receipt_ids[0], receipt_ids[2]]))
                mixed = _call(worker, "compare_matrix", dict(request,
                    presentation_ids=[keys[1], receipt_ids[0]], supplied_witness=witness))
                for entry, expected in ((positive, "EQUIVALENT"), (negative, "DISTINCT"), (mixed, "EQUIVALENT")):
                    self.assertEqual(entry["outcome"], expected, entry)
                    self.assertLessEqual(len(entry["artifacts"]), 5)  # parent closures stay in their original roots
                self.assertEqual(positive["endpoints"], [{"product_id": key} for key in receipt_ids[:2]])
                self.assertEqual(receiver.ledger["candidates"], [])
                self.assertEqual(receiver.ledger["validations"], [])
                self.assertFalse((Path(receiver_root)/"verification").exists())
                with patch.object(subprocess, "Popen", side_effect=AssertionError("retained original read ran algebra")):
                    for entry in (positive, negative):
                        self.assertEqual(VALIDATE.read_matrix_comparison(receiver_root, entry)["outcome"], entry["outcome"])
                    self.assertEqual(VALIDATE.read_matrix_comparison(tmp, mixed)["outcome"], "EQUIVALENT")
                    same_request = dict(retained_request, presentation_ids=[receipt_ids[0]]*2)
                    same_retained = _call(receiver, "compare_matrix", same_request)
                    self.assertEqual(same_retained["proof_kind"], "IDENTICAL_COMPLETE_PRESENTATION")
                    # A retained endpoint cannot silently enlarge a method's
                    # selected-partition denominator or create an experiment.
                    feedback = _call(worker, "feedback", feedback_request)
                    self.assertEqual(feedback["selected_partition"], view)
                    self.assertIn(mixed["ordinal"], [row["ordinal"] for row in feedback["matrix_comparisons"]])
                    self.assertEqual(feedback["counts"], {"complete_verified_identity_unresolved":4, "invalid_output":1})
                    other_profile = _call(receiver, "compare_matrix", dict(same_request,
                        categorical_profile="fusion_category" if braided else "braided_fusion_category"))
                    self.assertEqual((other_profile["outcome"], other_profile["stage"]),
                                     ("EQUIVALENT", "complete") if braided else ("unresolved", "parents"))
                    changed = copy.deepcopy(positive)
                    changed["endpoints"][1] = {"product_id": receipt_ids[2]}
                    with self.assertRaises(ValueError):
                        VALIDATE.read_matrix_comparison(receiver_root, changed)
                    # Authorization and readable complete evidence are live
                    # dependencies, not cached facts or scientific rejections.
                    with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}):
                        missing = _call(receiver, "compare_matrix", retained_request)
                        self.assertEqual((missing["outcome"], missing["stage"]), ("unresolved", "parents"))
                        with self.assertRaises(ValueError):
                            VALIDATE.read_matrix_comparison(receiver_root, positive)
                    receipt_file = Path(tmp)/"verification/0002"/RECORD.FILE
                    receipt_raw = receipt_file.read_bytes()
                    try:
                        receipt_file.write_bytes(b"{}")
                        damaged = _call(receiver, "compare_matrix", retained_request)
                        self.assertEqual((damaged["outcome"], damaged["stage"]), ("unresolved", "parents"))
                        with self.assertRaises(ValueError):
                            VALIDATE.read_matrix_comparison(receiver_root, positive)
                    finally:
                        receipt_file.write_bytes(receipt_raw)
                    repaired = _call(receiver, "compare_matrix", same_request)
                    self.assertEqual(repaired["outcome"], "EQUIVALENT")
                    self.assertEqual(VALIDATE.read_matrix_comparison(receiver_root, positive)["outcome"], "EQUIVALENT")
                verify.assert_not_called()
                construct.assert_not_called()
                self.assertEqual(worker.ledger["candidates"], original_candidates)
                self.assertEqual(worker.ledger["validations"], original_validations)
                self.assertEqual({p.relative_to(tmp): p.read_bytes() for p in (Path(tmp)/"verification").rglob("*") if p.is_file()}, complete_proofs)

    def test_general_scalar_profile_uses_existing_terminal(self):
        with tempfile.TemporaryDirectory() as root, \
                patch.object(EXECUTION, "resolve_parameter",
                             side_effect=AssertionError("complete method output must not invoke a constructor")) as construct, \
                patch.object(CANDIDATE, "build_parameter_candidate", side_effect=AssertionError("old candidate envelope")), \
                patch.object(BRAIDED, "build_parameter", side_effect=AssertionError("old parameter envelope")):
            worker = WORKER.Worker(root, PROGRAM)
            statement = dict(STATEMENT, output_profile=BRAIDED.PRESENTATION_PROFILE, max_rank=24)
            _propose(worker, SOURCE_OK, statement=statement)
            # No second expected-coordinate universe is built on successful intake.
            with patch.object(VERBS.CONTRACT, "_missing_coordinates", side_effect=AssertionError("successful intake enumerated diagnostics")):
                run, validations = _run_and_validate(worker, "cyclic-pointed", [{"n": 2}])
            construct.assert_not_called()
            self.assertEqual(len(run["candidates"]), 1)
            self.assertEqual(validations[0]["outcome"], "verifier_positive_identity_terminal", validations[0])
            retained = Path(root) / validations[0]["retained_root"]
            with patch.object(subprocess, "Popen", side_effect=AssertionError("retained method output must not execute")):
                exported = category_input.export_category_input(retained)
            self.assertFalse((retained / "CONSTRUCTION.json").exists())
            self.assertFalse((Path(root) / "validations").exists())
            self.assertEqual([p.name for p in (Path(root) / "candidates").iterdir()], ["0001-input.json"])
            self.assertEqual(json.loads((Path(root) / "candidates/0001-input.json").read_bytes()), exported["complete_presentation"])
            self.assertNotIn("constructor_route", exported["retained_result"])
            self.assertIsNone(exported["source_parameter"])
            self.assertIsNone(exported["source_candidate"])
            self.assertEqual(worker.ledger["candidates"][0]["method_origin"],
                {"method_id": "cyclic-pointed", "version": 1, "origin": "generated-method"})
            self.assertEqual(worker.ledger["method_development"]["experiments"][0]["input"], {"n": 2})
            worker.checkpoint()
            with patch.object(subprocess, "Popen", side_effect=AssertionError("receiving must not execute")):
                received = category_handoff.inspect_category_run(root)
            self.assertEqual(received["validations"][0]["identity"]["id"], validations[0]["identity"]["id"])
            self.assertEqual(received["complete_category_input_ordinals"], [1])
            self.assertEqual(received["proposals"][0]["method_origin"], worker.ledger["candidates"][0]["method_origin"])
            identity_path = Path(root) / validations[0]["identity_evidence"]["path"]
            original = identity_path.read_bytes()
            identity_path.write_bytes(b"{}")
            with self.assertRaises(ValueError):
                category_handoff.inspect_category_run(root)
            self.assertEqual(category_input.export_category_input(retained)["complete_presentation"], exported["complete_presentation"])
            identity_path.write_bytes(original)
            again, checked = _run_and_validate(worker, "cyclic-pointed", [{"n": 2}])
            self.assertNotEqual(again["candidates"][0]["candidate_record_id"], run["candidates"][0]["candidate_record_id"])
            left = CATEGORY_PROOF.read(retained)
            right = CATEGORY_PROOF.read(Path(root) / checked[0]["retained_root"])
            self.assertEqual(left["complete_presentation_reference"], right["complete_presentation_reference"])
            self.assertEqual(checked[0]["identity_comparison"]["status"], "duplicate")

    def test_complete_category_is_independent_of_identity_but_not_failed_retention(self):
        for stage in ("identity", "identity_budget", "identity_write", "verification", "retention"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as root:
                worker = WORKER.Worker(root, PROGRAM)
                _propose(worker, SOURCE_OK)
                run = _call(worker, "run_method", {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]})
                write = VALIDATE.FILES.write_bytes_new
                def write_identity(path, raw):
                    if "identities" in path.parts:
                        raise OSError("identity retention failure")
                    return write(path, raw)
                fault = {
                    "identity": patch.object(VALIDATE.SCALAR_IDENTITY, "compute_complete_scalar_braided_identity_kernel",
                                             side_effect=RuntimeError("unavailable identity")),
                    "identity_budget": patch.dict(os.environ, {"AUTOTQFT_IDENTITY_WALL_SECONDS": "not-a-number"}),
                    "identity_write": patch.object(VALIDATE.FILES, "write_bytes_new", side_effect=write_identity),
                    "verification": patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=RuntimeError("unavailable verifier")),
                    "retention": patch.object(RECORD, "retain", side_effect=OSError("unavailable proof storage")),
                }[stage]
                with fault:
                    validation = _call(worker, "validate", {"candidate_record_id": run["candidates"][0]["candidate_record_id"]})
                    if stage.startswith("identity"):
                        self.assertEqual(validation["outcome"], "verifier_positive")
                        validation = _call(worker, "identify", {"validation_ordinal": validation["validation_ordinal"]})
                        self.assertEqual(validation["identification"]["status"], "unresolved")
                complete = stage.startswith("identity")
                self.assertEqual(validation["outcome"], "verifier_positive" if complete else "unresolved", validation)
                self.assertEqual(validation["verification_proved"], complete)
                self.assertEqual(validation["identity"]["status"], "not_computed")
                self.assertNotIn("identity_id", worker.ledger["candidates"][0])
                self.assertNotIn("identity_evidence", validation)
                worker.checkpoint()
                with patch.object(subprocess, "Popen", side_effect=AssertionError("consumer executes")):
                    received = category_handoff.inspect_category_run(root)
                self.assertEqual(received["complete_category_input_ordinals"], [1] if complete else [])
                self.assertEqual(received["positive_validation_ordinals"], [])  # no exact identity yield
                if complete:
                    retained = Path(root) / validation["retained_root"]
                    original = {p.name: p.read_bytes() for p in retained.iterdir()}
                    self.assertEqual(_call(worker, "feedback", {"name": "cyclic-pointed"})["counts"],
                                     {"complete_verified_identity_unresolved": 1})
                    with patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("identity reran verifier")), \
                            patch.object(EXECUTION, "resolve_parameter", side_effect=AssertionError("identity reran constructor")):
                        retry = _call(worker, "identify", {"validation_ordinal": validation["validation_ordinal"]})
                    self.assertEqual(retry["outcome"], "verifier_positive_identity_terminal", retry)
                    self.assertEqual(retry["retained_root"], validation["retained_root"])
                    self.assertEqual(len(worker.ledger["validations"]), 1)
                    with patch.object(VALIDATE.SCALAR_IDENTITY, "compute_complete_scalar_braided_identity_kernel",
                                      side_effect=AssertionError("identity recomputed")):
                        self.assertEqual(_call(worker, "identify", {"validation_ordinal": 1})["identity"], retry["identity"])
                    self.assertEqual(original, {p.name: p.read_bytes() for p in retained.iterdir()})

    def test_interruption_after_complete_product_preserves_proof_without_identity(self):
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, PROGRAM)
            _propose(worker, SOURCE_OK)
            run = _call(worker, "run_method", {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]})
            verify = VALIDATE._verify_input

            def interrupt(*args):
                verify(*args)
                raise KeyboardInterrupt("interruption after independent products were retained")

            with patch.object(VALIDATE, "_verify_input", side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
                _call(worker, "validate", {"candidate_record_id": run["candidates"][0]["candidate_record_id"]})
            worker.checkpoint()
            row = worker.ledger["validations"][0]
            self.assertEqual(row["outcome"], "verifier_positive")
            self.assertNotIn("identity_id", worker.ledger["candidates"][0])
            self.assertNotIn("identity_evidence", row)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("consumer executes")):
                received = category_handoff.inspect_category_run(root)
            self.assertEqual(received["complete_category_input_ordinals"], [1])
            self.assertEqual(received["positive_validation_ordinals"], [])

    def test_authorized_untrusted_reuse_without_hashes_or_proof_reopening(self):
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(EXECUTION, "resolve_parameter",
                             side_effect=AssertionError("reused complete output must not invoke a constructor")) as construct:
            first, second = Path(tmp) / "develop", Path(tmp) / "reuse"
            worker, reuser = WORKER.Worker(first, PROGRAM), WORKER.Worker(second, PROGRAM)
            with patch("hashlib.sha256", side_effect=AssertionError("method proposal must not hash")):
                _propose(worker, SOURCE_OK)
            worker.checkpoint()
            self.assertEqual(_call(reuser, "list_methods", {})["methods"], [])
            request = {"method_root": "develop", "name": "cyclic-pointed", "version": 1,
                       "slots": 1, "parameters": [{"n": 2}]}
            _refused(self, reuser, "apply_method", request, "invalid_request")
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.fspath(first)}):
                with patch("hashlib.sha256", side_effect=AssertionError("method listing must not hash")), \
                        patch.object(BRIDGE, "inspect_retained_result", side_effect=AssertionError("proof reopen")), \
                        patch.object(subprocess, "Popen", side_effect=AssertionError("process")):
                    listed, = _call(reuser, "list_methods", {})["methods"]
                self.assertTrue(listed["available"], listed)
                self.assertNotIn("historical_outcomes", listed)
                self.assertEqual(_call(reuser, "read_method", {
                    "method_root": "develop", "name": "cyclic-pointed", "version": 1})["historical_outcomes"], {})
                self.assertEqual(_call(worker, "list_methods", {})["methods"], [])
                _refused(self, worker, "apply_method", request, "invalid_request")
                applied = _call(reuser, "apply_method", request)
                self.assertFalse(applied["validated"])
                self.assertEqual(reuser.ledger["validations"], [])
                validated = _call(reuser, "validate", {"candidate_record_id":
                    applied["candidates"][0]["candidate_record_id"]})
                self.assertEqual(validated["outcome"], "verifier_positive")
                identified = _call(reuser, "identify", {
                    "validation_ordinal": validated["validation_ordinal"]})
                self.assertEqual(identified["outcome"], "verifier_positive_identity_terminal")
                inspected = CATEGORY_PROOF.read(second / validated["retained_root"])
                self.assertEqual(inspected["record"].outcome, "PROVED")
                self.assertFalse((second / validated["retained_root"] / "CONSTRUCTION.json").exists())
                self.assertEqual(reuser.ledger["candidates"][0]["method_origin"],
                    {"method_id": "cyclic-pointed", "version": 1,
                     "origin": "reused-generated-method", "method_root": "develop"})
                # Deliberate repetitions remain experiments, not verdict reuse.
                # The already copied source stays stable if its origin changes.
                version = first / "method-experiments" / "cyclic-pointed" / "v0001"
                (version / "method.py.txt").write_text("incomplete origin edit !")
                with patch.object(VERBS, "_read_method", side_effect=AssertionError("copied source reloaded")):
                    repeated = _call(reuser, "apply_method", request)
                (version / "method.py.txt").write_text(SOURCE_WRONG_ASSOCIATOR)
                checked = _call(reuser, "validate", {"candidate_record_id":
                    repeated["candidates"][0]["candidate_record_id"]})
                self.assertEqual(checked["verification_outcome"], "PROVED")
                self.assertEqual(len(reuser.ledger["validations"]), 2)
                self.assertEqual(len(reuser.ledger["method_development"]["experiments"]), 2)
                # Another run takes the now supplied source as untrusted; its
                # wrong hexagon still fails the ordinary exact verifier.
                later = WORKER.Worker(Path(tmp) / "later", PROGRAM)
                bad = _call(later, "apply_method", request)
                rejected = _call(later, "validate", {"candidate_record_id":
                    bad["candidates"][0]["candidate_record_id"]})
                self.assertEqual(rejected["verification_outcome"], "DISPROVED")
                _call(worker, "conclude_method", {"name": "cyclic-pointed",
                    "outcome": "withdrawn", "rationale": "Stop using this approach."})
                self.assertFalse(_call(reuser, "list_methods", {})["methods"][0]["available"])
                for receiver in (reuser, later):
                    _refused(self, receiver, "apply_method", request, "invalid_request")
                self.assertEqual(category_handoff.inspect_category_run(second)["validations"][0]["identity"]["id"],
                                 identified["identity"]["id"])
            construct.assert_not_called()

    def test_recorded_nonresults_reach_feedback_and_method_reads(self):
        """Injected kernel outcomes test transport, not mathematical conclusions."""
        for outcome in ("INPUT_INVALID", "INPUT_INCOMPLETE", "UNRESOLVED", "UNSUPPORTED"):
            with self.subTest(outcome=outcome), tempfile.TemporaryDirectory() as tmp:
                worker = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
                _propose(worker, SOURCE_OK)
                detail = "controlled exact-stage diagnostic: " + outcome
                def diagnosed(raw, *, braided, **options):
                    return RECORD.CategoryRecord.build(raw=raw, braided=braided,
                        checks=[dict(stage="intake", outcome="PROVED", detail="controlled intake"),
                                dict(stage="fusion", outcome=outcome, detail=detail)],
                        runtime={}, sources={})
                with patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=diagnosed):
                    _, validations = _run_and_validate(worker, "cyclic-pointed", [{"n": 2}])
                validation, = validations
                expected = ("unsupported" if outcome == "UNSUPPORTED" else
                            "verifier_rejection" if outcome == "INPUT_INVALID" else "unresolved")
                self.assertEqual(validation["outcome"], expected)
                self.assertEqual(worker.ledger["candidates"][0]["outcome"], expected)
                self.assertEqual(validation["stage_reached"], "verification")
                self.assertEqual(validation["verification_outcome"], outcome)
                self.assertEqual(validation["reason"], outcome + ": " + detail)
                self.assertFalse(validation["verification_proved"])
                original = {p.relative_to(worker.run_root): p.read_bytes()
                            for p in (worker.run_root / "verification").rglob("*") if p.is_file()}
                with patch.object(subprocess, "Popen", side_effect=AssertionError("diagnosis ran a process")):
                    without = _call(worker, "feedback", {"name": "cyclic-pointed", "diagnose": False})
                    self.assertNotIn("diagnosis", without["experiments"][0])
                    feedback = _call(worker, "feedback", {"name": "cyclic-pointed"})
                    row, = feedback["experiments"]
                    self.assertNotEqual(row["outcome_class"], "mathematical_counterexample")
                    self.assertEqual(row["outcome_class"],
                                     "contract_rejection" if outcome == "INPUT_INVALID" else expected)
                    self.assertEqual(row["diagnosis"]["status"], "diagnosed")
                    self.assertEqual(row["diagnosis"]["outcome"], outcome)
                    self.assertEqual(row["diagnosis"]["first_failure"], detail)
                    self.assertFalse(row["diagnosis"]["evidence"])
                    reader = WORKER.Worker(Path(tmp) / "reader", PROGRAM)
                    with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(worker.run_root)}):
                        read = _call(reader, "read_method", {"name": "cyclic-pointed",
                            "version": 1, "method_root": "producer"})
                    self.assertEqual(read["experiments"][0]["diagnosis"], row["diagnosis"])
                    self.assertEqual(read["historical_outcomes"], feedback["counts"])
                self.assertEqual({p: (worker.run_root / p).read_bytes() for p in original}, original)

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "exact native verifier is required; no scientific verdict")
    def test_matrix_source_nonresult_feedback_and_revision(self):
        """A refused auxiliary theorem must help repair a valid m=2 proposal."""
        fixture = Path(__file__).resolve().parents[3] / "fixtures" / "a4_neargroup_classification_certificate.json"
        spec = CI.loads_exact_json(fixture.read_text())["classes"][0]["representative_spec"]
        self.assertGreater(max(row[3] for row in spec["N"]), 1)
        statement = dict(STATEMENT, output_profile=FUSION.PRESENTATION_PROFILE)
        source = "def construct(p):\n    return " + repr(spec)
        auxiliary = {"schema": "cyclic-near-group-exact-invariants@v1-candidate"}
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(tmp, PROGRAM)
            _propose(worker, "def construct(p):\n    return " + repr({"spec": spec, "near_group_source": auxiliary}),
                     statement=statement)
            run, validations = _run_and_validate(worker, "cyclic-pointed", [{"n": 2}])
            self.assertEqual(validations[0]["verification_outcome"], "UNRESOLVED")
            self.assertFalse(validations[0]["verification_proved"])
            original = {p.relative_to(worker.run_root): p.read_bytes()
                        for p in (worker.run_root / "verification").rglob("*") if p.is_file()}
            with patch.object(subprocess, "Popen", side_effect=AssertionError("feedback repeated verification")):
                feedback = _call(worker, "feedback", {"name": "cyclic-pointed"})
            row, = feedback["experiments"]
            self.assertEqual(row["outcome_class"], "unresolved")
            self.assertEqual(row["diagnosis"]["outcome"], "UNRESOLVED")
            self.assertIn("source theorem premises did not bind", row["diagnosis"]["first_failure"])
            self.assertIn("no generic fallback", row["diagnosis"]["first_failure"])
            _call(worker, "revise_method", {"name": "cyclic-pointed", "python_source": source,
                "rationale": "Discard the inapplicable auxiliary theorem; request ordinary full verification.",
                "addresses": [run["experiments"][0]["reference"]]})
            _, revised = _run_and_validate(worker, "cyclic-pointed", [{"n": 2}])
            self.assertEqual(revised[0]["verification_outcome"], "PROVED")
            self.assertEqual(_call(worker, "feedback", {"name": "cyclic-pointed"})["counts"],
                             {"complete_verified_identity_unresolved": 1})
            self.assertEqual({p: (worker.run_root / p).read_bytes() for p in original}, original)

    def test_controlled_failure_and_successful_revision(self):
        """Labelled control: an injected wrong associator, not natural research evidence."""
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(EXECUTION, "resolve_parameter",
                             side_effect=AssertionError("method revision must verify supplied data directly")) as construct:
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
            execution = RECORD.reopen(proof_root / RECORD.FILE)
            self.assertEqual(RECORD.reference(execution)["artifact_id"], validations[0]["verification_record_id"])
            self.assertEqual(execution.outcome, "DISPROVED")
            self.assertFalse((worker.run_root / run["experiments"][0]["path"] / "spec.json").exists())
            with patch.object(VALIDATE.VERIFICATION, "verify_record",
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
            self.assertEqual(diagnosis["checks"][-2], execution.body["checks"][-2])
            self.assertEqual(diagnosis["checks"][-1]["stage"], "braiding")
            self.assertEqual(diagnosis["checks"][-1]["outcome"], "DISPROVED")
            self.assertIn("residue", diagnosis["first_failure"])
            self.assertGreaterEqual(diagnosis["cpu_seconds"], 0.0)
            # Diagnosis selects the original complete attempt, never a later
            # mutable experiment copy or today's candidate input.
            state = worker.ledger["method_development"]
            saved_id = worker.ledger["validations"][0]["verification_record_id"]
            state["diagnoses"].clear()
            worker.ledger["validations"][0]["verification_record_id"] = "wrong-receipt"
            wrong = _call(worker, "feedback", {"name": "cyclic-pointed"})
            self.assertEqual(wrong["experiments"][0]["diagnosis"]["status"], "unavailable")
            worker.ledger["validations"][0]["verification_record_id"] = saved_id
            state["diagnoses"].clear()
            _call(worker, "feedback", {"name": "cyclic-pointed"})
            self.assertEqual(len(worker.ledger["method_development"]["diagnoses"]), 1)
            for failure in (OSError("controlled evidence write failure"), None):
                with patch.object(RECORD, "retain", side_effect=failure, return_value=None):
                    stopped = _call(worker, "validate", {
                        "candidate_record_id": run["candidates"][0]["candidate_record_id"]})
                self.assertEqual(stopped["outcome"], "unresolved")
                self.assertIsNone(stopped["verification_outcome"])
                self.assertIsNone(stopped["complete_verification_root"])
            # A real retained negative for rank two cannot refute rank three.
            other = _call(worker, "run_method", {"name": "cyclic-pointed", "slots": 1,
                                                 "parameters": [{"n": 3, "k": 1}]})
            def return_other_proof(_process, document, **_options):
                path = Path(document["path"])
                self.assertNotEqual((path / "input-0.json").read_bytes(), execution.input_bytes)
                (path / "record-0.json").write_bytes(execution.raw)
                return {"completed": 1}
            with patch.object(VALIDATE.VERIFICATION._LineWorker, "request",
                              autospec=True, side_effect=return_other_proof) as returned:
                unbound = _call(worker, "validate", {
                    "candidate_record_id": other["candidates"][0]["candidate_record_id"]})
            returned.assert_called_once()
            self.assertEqual(unbound["outcome"], "unresolved")
            self.assertIsNone(unbound["verification_outcome"])
            self.assertIsNone(unbound["complete_verification_root"])
            self.assertEqual(_call(worker, "feedback", {"name": "cyclic-pointed"})["counts"],
                             {"mathematical_counterexample": 1, "unresolved": 1})
            self.assertEqual({p.name: p.read_bytes() for p in proof_root.iterdir()}, original)
            _refused(self, worker, "revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_OK, "rationale": "fix", "addresses": ["v0009/0001"]}, "invalid_request")
            revised = _call(worker, "revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_OK,
                                                       "rationale": "the hexagon residue at (x,x,x,x,1,1) shows the associator sign is incompatible with a trivial braiding; use the bicharacter braiding",
                                                       "addresses": ["v0001/0001"]})
            self.assertEqual(revised["version"], 2)
            self.assertEqual(revised["predecessor"], 1)
            run, validations = _run_and_validate(worker, "cyclic-pointed", [{"n": 2, "k": 1}])
            self.assertEqual(validations[0]["outcome"], "verifier_positive_identity_terminal")
            retained = worker.run_root / validations[0]["retained_root"]
            with patch.object(subprocess, "Popen", side_effect=AssertionError("revision read must not execute")):
                exported = category_input.export_category_input(retained)
            self.assertIsNone(exported["source_parameter"])
            self.assertEqual(worker.ledger["candidates"][-1]["method_origin"],
                {"method_id": "cyclic-pointed", "version": 2, "origin": "generated-method"})
            self.assertFalse((retained / "CONSTRUCTION.json").exists())
            version_dir = Path(tmp) / "injected" / "method-experiments" / "cyclic-pointed"
            self.assertFalse((version_dir / "v0001" / "experiments" / "0001" / "diagnosis.json").exists())
            self.assertFalse((version_dir / "v0001" / "QUALIFICATION.json").exists())
            self.assertFalse((version_dir / "v0002" / "QUALIFICATION.json").exists())
            # Version 1 stays readable and unchanged: history is not rewritten by the revision.
            self.assertEqual(_call(worker, "read_method", {"name": "cyclic-pointed", "version": 1})["source"], SOURCE_WRONG_ASSOCIATOR)
            self.assertEqual(_call(worker, "read_method", {"name": "cyclic-pointed", "version": 2})["addresses"], ["v0001/0001"])
            # A fresh research context can learn from the recorded original negative
            # without recomputing it or silently importing the old method's validity.
            producer_root = Path(tmp) / "injected"
            original = {p.relative_to(producer_root): p.read_bytes() for p in producer_root.rglob("*") if p.is_file()}
            receiver = WORKER.Worker(Path(tmp) / "derived", PROGRAM)
            predecessor = {"method_root": "injected", "name": "cyclic-pointed", "version": 1}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer_root)}):
                with patch.object(subprocess, "Popen", side_effect=AssertionError("historical failure replay")):
                    read = _call(receiver, "read_method", predecessor)
                self.assertEqual(read["experiments"][0]["diagnosis"]["first_failure"], diagnosis["first_failure"])
                derived = _call(receiver, "propose_method", {"name": "repaired", "statement": read["statement"],
                    "python_source": SOURCE_OK, "rationale": "Repair the recorded hexagon counterexample.",
                    "predecessor": predecessor})
                self.assertFalse(derived["validated"])
                _, new_validations = _run_and_validate(receiver, "repaired", [{"n": 2}])
                self.assertEqual(new_validations[0]["verification_outcome"], "PROVED")
            self.assertEqual(original, {p.relative_to(producer_root): p.read_bytes() for p in producer_root.rglob("*") if p.is_file()})

            construct.assert_not_called()

    def test_method_history_keeps_counterexamples_without_certifying_or_banning(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "develop"
            worker = WORKER.Worker(first, PROGRAM)
            _propose(worker, SOURCE_MIXED, name="mixed")
            _, validations = _run_and_validate(worker, "mixed", [{"n": 2, "k": 1}, {"n": 3, "k": 1}])
            self.assertEqual([v["verification_outcome"] for v in validations], ["PROVED", "DISPROVED"])
            feedback = _call(worker, "feedback", {"name": "mixed"})
            self.assertEqual(feedback["counts"],
                             {"terminal_complete_verified_identity": 1, "mathematical_counterexample": 1})
            self.assertEqual(feedback["experiments"][1]["diagnosis"]["checks"][-1]["stage"], "fusion")
            self.assertEqual(feedback["experiments"][1]["diagnosis"]["checks"][-1]["outcome"], "DISPROVED")
            reuser = WORKER.Worker(Path(tmp) / "reuse", PROGRAM)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": os.fspath(first)}):
                listed, = _call(reuser, "list_methods", {})["methods"]
                self.assertTrue(listed["available"])
                self.assertEqual(_call(reuser, "read_method", {
                    "method_root": "develop", "name": "mixed", "version": 1})["historical_outcomes"], feedback["counts"])
            narrowed = copy.deepcopy(STATEMENT)
            narrowed["input_domain"]["parameter_schema"]["properties"]["n"]["maximum"] = 2
            revision = _call(worker, "revise_method", {"name": "mixed", "statement": narrowed,
                "rationale": "Narrow the declared domain after the pentagon counterexample.",
                "addresses": ["v0001/0002"]})
            _, validations = _run_and_validate(worker, "mixed", [{"n": 2, "k": 3}], version=revision["version"])
            self.assertEqual(validations[0]["verification_outcome"], "PROVED")
            self.assertEqual(_call(worker, "feedback", {"name": "mixed", "version": 1})["counts"],
                             feedback["counts"])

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
            self.assertEqual(_call(worker, "validate", {"candidate_record_id": first})["outcome"], "verifier_positive")
            self.assertEqual(_call(worker, "identify", {"validation_ordinal": 1})["outcome"], "verifier_positive_identity_terminal")
            rejected = _call(worker, "validate", {"candidate_record_id": second})
            self.assertEqual(rejected["outcome"], "verifier_rejection")
            self.assertEqual(rejected["verification_outcome"], "DISPROVED")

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
            rejected_spec = json.loads((worker.run_root / row["path"] / "spec.json").read_bytes())
            self.assertEqual(rejected_spec["F"], {})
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
            for basis, reason, diagnostic in (
                    ([], "objects", {"spec": {}, "splitting_basis": []}),
                    ({"path": os.path.expanduser("~") + "/x"}, "local filesystem path", None)):
                result = _call(aux_worker, "run_method", {"name": "auxiliary", "slots": 1, "parameters": [{"basis": basis}]})
                row, = result["experiments"]
                self.assertEqual(row["classification"], "invalid_output")
                self.assertIn(reason, row["reason"])
                self.assertEqual(result["candidates"], [])
                self.assertEqual(result["slots_charged"], 1)
                output = aux_worker.run_root / row["path"] / "spec.json"
                if diagnostic is None:
                    self.assertFalse(output.exists())
                else:
                    self.assertEqual(json.loads(output.read_bytes()), diagnostic)
                self.assertFalse(output.with_name("report.json").exists())
                self.assertEqual(aux_worker.ledger["candidates"], [])
                self.assertEqual(aux_worker.ledger["validations"], [])
            result = _call(aux_worker, "run_method", {"name": "auxiliary", "slots": 1,
                                                     "parameters": [{"basis": {}}]})
            row, = result["experiments"]
            self.assertEqual(row["classification"], "invalid_output")
            self.assertEqual(json.loads((aux_worker.run_root / row["path"] / "spec.json").read_bytes()),
                             {"spec": {}, "splitting_basis": {}})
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
            with patch.object(VERBS.CONTRACT, "complete_input", side_effect=RuntimeError("ingestion broke")):
                row = _call(worker, "run_method", {"name": "narrow", "slots": 1, "parameters": [{"n": 2}]})["experiments"][0]
            self.assertEqual(row["classification"], "ingestion_failure")
            self.assertIn("RuntimeError", row["reason"])
            self.assertEqual(json.loads((worker.run_root / "worker/ledger.json").read_bytes())[
                "method_development"]["experiments"][-1]["classification"], "ingestion_failure")
            self.assertTrue((worker.run_root / row["path"] / "spec.json").is_file())
            self.assertEqual(worker.ledger["candidates"], [])
            # An empty method_root means a method of this run (models fill optional fields).
            self.assertEqual(_call(worker, "feedback", {"name": "narrow", "method_root": ""})["reuse_of"], None)
            self.assertIn("omit method_root", _refused(self, worker, "feedback", {"name": "narrow", "version": 1, "method_root": "x"}, "invalid_request"))
            self.assertEqual(worker.ledger["validations"], [])
            experiments = sorted(p.name for p in (Path(tmp) / "controls" / "method-experiments" / "narrow" / "v0001" / "experiments").iterdir())
            self.assertEqual(experiments, ["0001", "0002", "0003"])

    def test_research_does_not_require_artificial_method_or_version_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE,
                input_domain={"description": "An integer arithmetic control.",
                    "parameter_schema": {"type": "object", "required": ["n"],
                        "properties": {"n": {"type": "integer"}}}})
            statement.pop("max_rank")
            source = 'def construct(p):\n    return {"value": p["n"] ** 2}\n'
            for ordinal in range(9):
                _propose(producer, source, name="arithmetic-%d" % ordinal, statement=statement)
            request = {"name": "arithmetic-0", "slots": 16, "parameters": [{"n": n} for n in range(16)]}
            first = _call(producer, "run_method", request)
            again = _call(producer, "run_method", dict(request, slots=1, parameters=[{"n": 16}]))
            self.assertEqual(again["version"], first["version"])
            self.assertEqual(len(producer.ledger["method_development"]["experiments"]), 17)
            self.assertTrue(all(e["classification"] == "research_report"
                for e in first["experiments"] + again["experiments"]))
            original = {p.relative_to(producer.run_root): p.read_bytes()
                        for p in producer.run_root.rglob("*") if p.is_file()}
            receiver = WORKER.Worker(Path(tmp) / "receiver", PROGRAM)
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                reuse = dict(request, method_root="producer", version=1)
                _call(receiver, "apply_method", reuse)
                more = _call(receiver, "apply_method", dict(reuse, slots=1, parameters=[{"n": 16}]))
            self.assertEqual(more["inputs"], 17)
            for worker, selected in ((producer, {"name": request["name"], "version": 1}),
                                     (receiver, {"name": request["name"], "version": 1, "method_root": "producer"})):
                page = _call(worker, "feedback", selected)
                self.assertEqual(page["counts"], {"research_report": 17})
                self.assertEqual(len(page["experiments"]), 16)
                last_page = _call(worker, "feedback", dict(selected, start=page["experiments_page"]["next_start"]))
                self.assertEqual([row["input"] for row in last_page["experiments"]], [{"n": 16}])
                self.assertEqual(last_page["counts"], page["counts"])
            self.assertEqual(original, {p.relative_to(producer.run_root): p.read_bytes()
                              for p in producer.run_root.rglob("*") if p.is_file()})
            for ordinal in range(1, 7):
                revision = _call(producer, "revise_method", {"name": request["name"],
                    "python_source": source.replace('** 2', '** 2 + %d' % ordinal),
                    "rationale": "Exercise a changed finite arithmetic question."})
                self.assertEqual(revision["version"], ordinal + 1)
            last = _call(producer, "run_method", dict(request, slots=1, parameters=[{"n": 2}]))
            observed = _call(producer, "feedback", {"name": request["name"],
                "report_reference": last["experiments"][0]["reference"]})
            self.assertEqual(observed["experiments"][0]["report"]["data"], {"value": 10})
            self.assertEqual(producer.ledger["candidates"], [])
            self.assertEqual(receiver.ledger["validations"], [])

    def test_experiment_numbers_expand_for_local_and_reused_methods(self):
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            receiver = WORKER.Worker(Path(tmp) / "receiver", PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
            statement.pop("max_rank")
            _propose(producer, 'def construct(p):\n    return {"value": p["n"] ** 2}\n',
                     name="arithmetic", statement=statement)
            selection = {"name": "arithmetic", "version": 1}
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                for worker, verb, selected in (
                    (producer, "run_method", selection),
                    (receiver, "apply_method", dict(selection, method_root="producer")),
                ):
                    with self.subTest(verb=verb):
                        request = dict(selected, slots=1, parameters=[{"n": 2}])
                        first = _call(worker, verb, request)
                        original = worker.run_root / first["experiments"][0]["path"] / "report.json"
                        original_bytes = original.read_bytes()
                        # Reserve a boundary ordinal without running thousands of experiments.
                        (original.parent.parent / "9998").mkdir()
                        batch = _call(worker, verb, dict(request, slots=2, parameters=[{"n": 2}, {"n": 3}]))
                        following = _call(worker, verb, request)
                        self.assertEqual([e["reference"] for e in batch["experiments"] + following["experiments"]],
                                         ["v0001/9999", "v0001/10000", "v0001/10001"])
                        feedback = _call(worker, "feedback", dict(selected, report_reference="v0001/10001"))
                        report = next(e["report"] for e in feedback["experiments"] if e["reference"] == "v0001/10001")
                        self.assertEqual(report["data"], {"value": 4})
                        self.assertEqual(original.read_bytes(), original_bytes)

    def test_listing_is_index_only_and_explanatory_notes_do_not_gate_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            producer = WORKER.Worker(Path(tmp) / "producer", PROGRAM)
            statement = dict(STATEMENT, output_profile=VERBS.REPORT_PROFILE)
            statement.pop("max_rank")
            source = 'def construct(p):\n    return {"value": p["n"] ** 2}\n'
            _propose(producer, source, name="arithmetic", statement=statement)
            _call(producer, "revise_method", {"name": "arithmetic",
                "python_source": source.replace('** 2', '** 3'), "rationale": "Compute the cube."})
            producer.checkpoint()
            receiver = WORKER.Worker(Path(tmp) / "receiver", PROGRAM)
            selection = {"method_root": "producer", "name": "arithmetic", "version": 1}
            note = producer.run_root / "method-experiments/arithmetic/v0001/RATIONALE.md"
            note.unlink()
            with patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root)}):
                with patch.object(VERBS, "_read_method", side_effect=AssertionError("listing read source")), \
                        patch.object(VERBS, "_source", side_effect=AssertionError("listing parsed source")), \
                        patch.object(VERBS, "_experiment_feedback", side_effect=AssertionError("listing read feedback")), \
                        patch.object(VERBS, "_read_json", wraps=VERBS._read_json) as reads:
                    listing = _call(receiver, "list_methods", {})
                self.assertEqual(len(listing["methods"]), 2)
                self.assertTrue(all(row["available"] for row in listing["methods"]))
                self.assertEqual(reads.call_count, 1)
                self.assertTrue(Path(reads.call_args.args[0]).samefile(producer.run_root / "method-experiments/arithmetic/METHOD.json"))
                for absent in (True, False):
                    if not absent:
                        note.write_bytes(b'\xff')
                    read = _call(receiver, "read_method", selection)
                    self.assertEqual(read["source"], source)
                    self.assertIsNone(read["rationale"])
                    self.assertIsNotNone(read["rationale_unavailable"])
                    self.assertEqual(read["historical_outcomes"], {})
                    applied = _call(receiver, "apply_method", dict(selection, slots=1, parameters=[{"n": 2}]))
                    self.assertEqual(applied["experiments"][0]["classification"], "research_report")
                self.assertEqual(receiver.ledger["validations"], [])
                # Index eligibility never waives missing code, launch grants or explicit withdrawal.
                (note.parent / "method.py.txt").unlink()
                other = WORKER.Worker(Path(tmp) / "other", PROGRAM)
                _refused(self, other, "apply_method", dict(selection, slots=1, parameters=[{"n": 2}]), "invalid_request")
                _call(producer, "conclude_method", {"name": "arithmetic", "outcome": "withdrawn",
                    "rationale": "Do not execute this approach."})
                self.assertTrue(all(not row["available"] for row in _call(receiver, "list_methods", {})["methods"]))
                _refused(self, receiver, "apply_method", dict(selection, slots=1, parameters=[{"n": 2}]), "invalid_request")

    def test_explicit_conclusions_still_stop_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            worker = WORKER.Worker(Path(tmp) / "budget", PROGRAM)
            _propose(worker, SOURCE_RAISES)
            self.assertIsNone(_call(worker, "read_method", {"name": "cyclic-pointed"})["conclusion_rationale"])
            _call(worker, "revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_INCOMPLETE, "rationale": "try again"})
            stop = {"name": "cyclic-pointed", "outcome": "unresolved",
                    "rationale": "two versions failed to execute; the question stays open"}
            with patch.object(Path, "write_text", side_effect=OSError("stop note unavailable")):
                with self.assertRaises(OSError):
                    _call(worker, "conclude_method", stop)
            worker.checkpoint()  # The service also checkpoints after a failed verb.
            failed = json.loads((worker.run_root / "worker" / "ledger.json").read_text())["method_development"]
            self.assertIsNone(failed["methods"][0]["concluded"])
            self.assertEqual(failed["conclusions"], [])
            concluded = _call(worker, "conclude_method", stop)
            self.assertEqual(concluded["outcome"], "unresolved")
            self.assertEqual(concluded["at_version"], 2)
            for verb, params in (("run_method", {"name": "cyclic-pointed", "slots": 1, "parameters": [{"n": 2}]}),
                                 ("revise_method", {"name": "cyclic-pointed", "python_source": SOURCE_OK, "rationale": "r"}),
                                 ("conclude_method", {"name": "cyclic-pointed", "outcome": "withdrawn", "rationale": "r"})):
                _refused(self, worker, verb, params, "invalid_request")
            listed = _call(worker, "list_methods", {})["this_run"][0]
            self.assertEqual(listed["concluded"]["outcome"], "unresolved")
            ledger = json.loads((worker.run_root / "worker" / "ledger.json").read_text())
            self.assertEqual(ledger["method_development"]["conclusions"][0]["outcome"], "unresolved")
            conclusion = worker.run_root / "method-experiments" / "cyclic-pointed" / "CONCLUSION.md"
            reason = "two versions failed to execute; the question stays open"
            self.assertEqual(conclusion.read_text(), reason)
            with patch.object(subprocess, "Popen", side_effect=AssertionError("reading a stop ran code")):
                read = _call(worker, "read_method", {"name": "cyclic-pointed", "version": 1})
            self.assertEqual(read["concluded"]["at_version"], 2)
            self.assertEqual(read["conclusion_rationale"], reason)
            self.assertIsNone(read["conclusion_rationale_unavailable"])
            conclusion.unlink()  # Missing explanation cannot erase the recorded stop.
            read = _call(worker, "read_method", {"name": "cyclic-pointed"})
            self.assertEqual(read["concluded"]["outcome"], "unresolved")
            self.assertIsNone(read["conclusion_rationale"])
            self.assertIsNotNone(read["conclusion_rationale_unavailable"])


@unittest.skipUnless(CONFINED_AVAILABLE, "the confined execution backend is unavailable on this platform")
class MethodDevelopmentConfinementTest(unittest.TestCase):
    """The confinement itself: only the real backend can show these."""

    def test_direct_python_execution_needs_no_research_or_numerical_controller(self):
        code = '''import importlib.abc,json,sys
class NoResearch(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(('autotqft.search', 'autotqft.realization', 'autotqft.dshworker')):
            raise AssertionError('process backend imported a research controller: '+fullname)
sys.meta_path.insert(0, NoResearch())
from autotqft.backends.confined import isolated_python,THREAD_ENV
source = ('import json,os\\nfrom pathlib import Path\\n'
          'Path(os.environ["RESEARCH_OUTPUT"],"threads.json").write_text(json.dumps('
          '{k:os.environ[k] for k in '+repr(THREAD_ENV)+'}))\\n').encode()
result,files=isolated_python(source,{},['threads.json'],seconds=5)
assert result['status']=='completed',result
assert json.loads(files['output-threads.json'])==dict.fromkeys(THREAD_ENV,'2')
print('independent confined execution passed')
'''
        result = subprocess.run([sys.executable, '-B', '-c', code],
            env={**os.environ, 'AUTOTQFT_EXECUTION_THREADS': '2'},
            capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('independent confined execution passed', result.stdout)

    def test_preparation_and_monitoring_share_the_execution_deadline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "outputs").mkdir()
            with patch.object(CONFINED.subprocess, "Popen") as launch:
                result, files = CONFINED.run_confined([sys.executable], source=root,
                    root=root, executables=[], read_roots=[], env={}, outputs=[],
                    seconds=1, memory_bytes=1024**3, output_bytes=1024**2,
                    started=time.monotonic()-2)
            launch.assert_not_called()
            self.assertEqual(result["status"], "resource_limit")
            self.assertEqual(files, {})
        started = time.monotonic()
        with patch.object(CONFINED.subprocess, "run", wraps=subprocess.run) as sample:
            result, _ = CONFINED.isolated_python(b"import time; time.sleep(5)", {}, [], seconds=1)
        self.assertEqual(result["status"], "resource_limit", result)
        self.assertIn("Wall", result["reason"])
        self.assertLess(time.monotonic()-started, 2)
        self.assertTrue(sample.call_args_list)
        self.assertTrue(all(0 < call.kwargs["timeout"] <= 1 for call in sample.call_args_list))

    def test_native_probe_deadline_and_malformed_observation_are_recorded_nonresults(self):
        grant = {"backends":["julia"], "seconds":1, "memory_bytes":1024**3, "output_bytes":1024**2}
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
                "AUTOTQFT_METHOD_EXECUTION":json.dumps(grant),
                "JULIA_BIN":sys.executable, "JULIA_VERIFY_PROJECT":tmp}):
            worker = WORKER.Worker(Path(tmp)/"run", PROGRAM)
            _call(worker, "propose_method", {"name":"probe", "statement":STATEMENT,
                "julia_source":"construct(p) = Dict()", "rationale":"Runtime-boundary adverse control."})
            # Only the trusted environment probe is replaced by a real process.
            # Neither a stalled nor a malformed observation may launch method code.
            for source, expected in (("import time; time.sleep(5)", "resource_stop"),
                                     ("pass", "execution_unavailable"),
                                     ("print('version = 7')", "execution_unavailable")):
                with self.subTest(expected=expected, source=source), \
                        patch.object(JuliaProcessRuntime, "command", return_value=[sys.executable, "-c", source]), \
                        patch.object(CONFINED, "run_confined", side_effect=AssertionError("No generated-code fallback")):
                    started = time.monotonic()
                    run = _call(worker, "run_method", {"name":"probe", "slots":1, "parameters":[{"n":2}]})
                    self.assertLess(time.monotonic()-started, 2)
                    self.assertEqual(run["experiments"][0]["classification"], expected, run)
                    if expected == "resource_stop":
                        self.assertIn("Julia runtime probe timed out", run["experiments"][0]["reason"])
                    self.assertEqual(run["candidates"], [])
            self.assertEqual(len(worker.ledger["method_development"]["experiments"]), 3)
            self.assertEqual(worker.ledger["validations"], [])

    def test_private_temporary_files_are_disposable_not_extra_outputs(self):
        source = b'''import json, os, tempfile
from pathlib import Path
scratch = Path(tempfile.mkdtemp())
(scratch / "working").write_bytes(b"temporary calculation")
assert scratch.parent == Path(os.environ["HOME"]) == Path(os.environ["TMPDIR"])
denied = []
for name, path in (("input", Path("input.txt")),
                   ("output", Path(os.environ["RESEARCH_OUTPUT"]) / "unlisted.txt")):
    try:
        path.write_text("changed")
    except PermissionError:
        denied.append(name)
link = scratch / "input-link"
link.symlink_to(Path("input.txt").resolve())
try:
    link.write_text("changed through link")
except PermissionError:
    denied.append("linked-input")
try:
    os.link("input.txt", scratch / "input-hardlink")
    (scratch / "input-hardlink").write_text("changed through hardlink")
except PermissionError:
    denied.append("hardlinked-input")
assert denied == ["input", "output", "linked-input", "hardlinked-input"]
assert Path("input.txt").read_text() == "immutable input"
Path(os.environ["RESEARCH_OUTPUT"], "value.json").write_text(json.dumps(denied))
print(scratch)
'''
        result, files = CONFINED.isolated_python(source, {"input.txt": b"immutable input"}, ["value.json"])
        self.assertEqual(result["status"], "completed", (result, files.get("stderr.txt")))
        self.assertEqual(json.loads(files["output-value.json"]), ["input", "output", "linked-input", "hardlinked-input"])
        self.assertGreaterEqual(result["peak_sampled_temporary_bytes"], 4096)
        self.assertFalse(Path(files["stdout.txt"].decode().strip()).exists())
        self.assertEqual([name for name in files if name.startswith("output-")], ["output-value.json"])

    def test_private_temporary_storage_cannot_evade_the_output_budget(self):
        source = b'''import os, tempfile
from pathlib import Path
root = Path(tempfile.gettempdir())
for name in ("first", "second"):
    (root / name).write_bytes(b"x" * 700_000)
print(root)
Path(os.environ["RESEARCH_OUTPUT"], "value.txt").write_text("not accepted")
'''
        result, files = CONFINED.isolated_python(source, {}, ["value.txt"], output_bytes=1024**2)
        self.assertEqual(result["status"], "resource_limit", (result, files.get("stderr.txt")))
        self.assertIn("temporary", result["reason"])
        self.assertGreater(result["peak_sampled_temporary_bytes"], result["max_temporary_bytes"])
        self.assertFalse(Path(files["stdout.txt"].decode().strip()).exists())

    def test_observed_resource_causes_do_not_guess_from_an_unknown_signal(self):
        for sig in (signal.SIGXCPU, signal.SIGXFSZ, signal.SIGKILL):
            with self.subTest(signal=sig.name):
                reset = "" if sig == signal.SIGKILL else "signal.signal(signal." + sig.name + ", signal.SIG_DFL); "
                code = ("import os, signal; " + reset + "os.kill(os.getpid(), signal." + sig.name + ")").encode()
                result, _ = CONFINED.isolated_python(code, {}, [], seconds=5)
                self.assertEqual(result["exit_code"], -sig, result)
                if sig == signal.SIGKILL:
                    self.assertEqual(result["status"], "execution_failed", result)
                    self.assertNotIn("reason", result)
                else:
                    self.assertEqual(result["status"], "resource_limit", result)
                    self.assertIn(sig.name, result["reason"])
                    self.assertIn("configured", result["reason"])
        result, _ = CONFINED.isolated_python(b"import time; time.sleep(5)", {}, [],
                                             seconds=5, memory_bytes=1)
        self.assertEqual(result["status"], "resource_limit", result)
        self.assertGreater(result["peak_sampled_rss"], 1)
        self.assertIn("RSS", result["reason"])
        result, _ = CONFINED.isolated_python(b"import os; os.write(1, b'x'*4096)", {}, [],
                                             seconds=5, output_bytes=4096)
        self.assertEqual(result["status"], "resource_limit", result)
        self.assertIn("stdout", result["reason"])
        with patch.object(CONFINED.subprocess, "run", side_effect=subprocess.TimeoutExpired("ps", 0.01)):
            result, _ = CONFINED.isolated_python(b"import time; time.sleep(5)", {}, [], seconds=5)
        self.assertEqual(result["status"], "implementation_failure", result)
        self.assertIn("monitoring timed out", result["reason"])

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_DEPOT_PATH'),
                         'Selected native runtime is required.')
    def test_native_exact_codec_reuses_selected_sources_without_host_writes(self):
        # A research constructor needs exact IO, not the verifier or a package
        # manager. Selected arithmetic remains read-only; temporary package
        # work does not grant writes to its installed source or host environment.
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
    def test_native_complete_constructor_requires_ordinary_verification(self):
        source = r'''
include("SpecIO.jl")
include("CoefficientFields.jl")
include("CyclicNearGroupCuntzCategory.jl")
include("NearGroupSource.jl")
function construct(p)
    @assert !isdefined(@__MODULE__, :Verify)
    C = CyclicNearGroupCuntzCategory
    invariants = Base.structdiff(C.z3_plus_3_invariants(), (source_branch=nothing,))
    document = NearGroupSource.source_data(invariants)
    @assert Set(keys(document)) == Set(["group_orders", "pairing", "a", "b", "c"])
    observe = e -> begin
        JSON.print(stderr, Dict("phase"=>e.phase, "completed"=>e.completed, "total"=>e.total))
        println(stderr)
    end
    document["diagnostic_seconds"] = 0.125
    document["body"] = Dict("note"=>"opaque annotation, not a source artifact")
    category = NearGroupSource.construct_category(document; progress=observe)
    spec = SpecIO.matrix_spec(category.labels, category.unit, category.fusion, category.F;
        ring=category.ring, cat=category.category)
    if p["alter"]
        key = first(k for k in sort(collect(keys(spec["F"])))
            if startswith(k,"rho|rho|rho|rho|rho|rho|") &&
                !iszero(SpecIO.rebuild_exact(spec["F"][k])))
        spec["F"][key] = Dict("rat"=>[0,1])
    end
    return Dict("spec"=>spec, "near_group_source"=>document)
end
'''
        statement = dict(STATEMENT, subject="Complete Z3+3 normal-gauge construction control",
            assumptions=["Positive-dimension source with multiplicity equal to group order"],
            theorem_dependencies=["Evans-Gannon Corollary 5; all premises checked afresh"],
            output_profile=FUSION.PRESENTATION_PROFILE, max_rank=4,
            intended_benefit="Reuse construction mathematics without importing or approving a verifier",
            input_domain={"description":"Known construction and deliberately altered F control",
                "parameter_schema":{"type":"object", "required":["alter"],
                    "properties":{"alter":{"type":"boolean"}}, "additionalProperties":False}})
        grant = {"backends":["julia"], "seconds":180,
                 "memory_bytes":4*1024**3, "output_bytes":4*1024**2}
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
                "AUTOTQFT_METHOD_EXECUTION":json.dumps(grant)}):
            worker = WORKER.Worker(Path(tmp), PROGRAM)
            advertised = _call(worker, "describe", {})
            self.assertIn("native_near_group_construction", advertised["conventions"])
            _call(worker, "propose_method", {"name":"source-construction", "statement":statement,
                "julia_source":source, "rationale":"Existing exact constructor, not a duplicated F implementation."})
            for altered, expected in ((False, "PROVED"), (True, "UNRESOLVED")):
                run = _call(worker, "run_method", {"name":"source-construction", "slots":1,
                    "parameters":[{"alter":altered}], "seconds":180})
                self.assertEqual(run["experiments"][0]["classification"], "candidate_written", run)
                proof = _call(worker, "validate", {
                    "candidate_record_id":run["candidates"][0]["candidate_record_id"]})
                self.assertEqual(proof["verification_outcome"], expected, proof)
                self.assertEqual(proof["verification_proved"], not altered, proof)
                if not altered:
                    parent_id = proof["verification_record_id"]
            # Reuse the original annotated positive proof through the actual
            # research input selector. No construction or verification on read.
            report_statement = dict(statement, output_profile=VERBS.REPORT_PROFILE)
            report_statement.pop("max_rank")
            _call(worker, "propose_method", {"name":"source-reuse", "statement":report_statement,
                "julia_source":'''function construct(p)
    parent = JSON.parsefile("parent.json")
    source = parent["near_group_source"]
    @assert Set(["group_orders", "pairing", "a", "b", "c"]) ⊆ keys(source)
    @assert source["diagnostic_seconds"] == 0.125
    @assert source["body"] == Dict("note"=>"opaque annotation, not a source artifact")
    return Dict("group_orders"=>source["group_orders"], "F_count"=>length(parent["spec"]["F"]))
end''', "rationale":"Read original mathematical inputs, without recertifying them."})
            with patch.object(VALIDATE.VERIFICATION, "verify_record", side_effect=AssertionError("input read reverified")):
                reused = _call(worker, "run_method", {"name":"source-reuse", "slots":1,
                    "parameters":[{"alter":False}], "input_files":{"parent.json":parent_id}, "seconds":180})
            self.assertEqual(reused["experiments"][0]["classification"], "research_report", reused)
            report = json.loads((worker.run_root / reused["experiments"][0]["path"] / "report.json").read_bytes())
            self.assertEqual(report, {"group_orders":[3], "F_count":263})

    @unittest.skipUnless(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_DEPOT_PATH'),
                         'Selected native runtime is required; never substitute plain execution.')
    def test_native_matrix_method_revision_and_reuse(self):
        spec = REPRESENTATIONS.alternating_four()
        spec['R'] = {}
        statement = dict(STATEMENT, output_profile=FUSION.PRESENTATION_PROFILE,
                         max_rank=len(spec['labels']), input_domain={
            'description':'Known multiplicity-two complete NF transport control, not discovery.',
            'parameter_schema': {'type':'object', 'properties':{'trial':{'type':'integer'}},
                                 'required':['trial'], 'additionalProperties':False}})
        # The selected exact package does real polynomial arithmetic. Complete
        # A4 data is a disclosed test input, not an LLM research result.
        source = ('include("SpecIO.jl")\nusing .SpecIO, Nemo\nfunction construct(parameters)\n'
            '  @assert SpecIO.rebuild_exact(Dict("rat"=>[2,3])) == QQBarField()(2)/3\n'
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
            originals = {p.relative_to(root):p.read_bytes() for p in root.rglob('*') if p.is_file()}
            with patch.dict(os.environ, {'AUTOTQFT_METHOD_ROOTS':str(root)}):
                consumer = WORKER.Worker(Path(tmp)/'fresh', PROGRAM)
                with patch.object(VERBS.JULIA, 'isolated_julia', side_effect=AssertionError('Read must not execute')):
                    available = _call(consumer, 'list_methods', {})
                self.assertTrue(available['methods'][0]['available'], available)
                fresh = _call(consumer, 'apply_method', {'method_root':'native', 'name':'exact-matrix',
                    'version':2,'slots':1,'parameters':[{'trial':2}],'seconds':180})
                for filename in VERBS._JULIA_HELPERS:
                    self.assertEqual((root/'method-experiments/exact-matrix/v0002'/filename).read_bytes(),
                        (Path(tmp)/'fresh/method-experiments/reused/native/exact-matrix/v0002'/filename).read_bytes())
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

    def test_generated_code_cannot_alter_trusted_validation_or_evidence(self):
        """Private scratch cannot reach trusted state; the run root and checkout stay unchanged."""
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
            # No verb lets a proposer mint a validation result.
            self.assertEqual(worker.ledger["validations"], [])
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
