"""Behavioral qualification of the independent complete-category successor."""

import copy
from contextlib import redirect_stderr, redirect_stdout
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import weakref

from autotqft.evidence import exact_json as JSON, category_record as RECORD
from autotqft.verification import category as CATEGORY
from autotqft.backends import category_execution as EXECUTION


def c2(*, braided=True, label="x"):
    return dict(schema="spec@v3", indexing="scalar@v1", labels=["1", label], unit="1",
        N=[["1", "1", "1", 1], ["1", label, label, 1],
           [label, "1", label, 1], [label, label, "1", 1]],
        F={"|".join((label, label, label, label, "1", "1")): {"rat": [1, 1]}},
        R={"|".join((label, label, "1")): {"rat": [1, 1]}} if braided else {},
        unrecognised=[], multiplicity_free=True)


def matrix_c2(*, braided=True):
    spec = c2(braided=braided)
    spec["indexing"] = "multiplicity@v2"
    spec["F"] = {key + "|1|1|1|1": value for key, value in spec["F"].items()}
    spec["R"] = {key + "|1|1": value for key, value in spec["R"].items()}
    return spec


def input_bytes(document):
    # Use ordinary caller JSON, not an identity encoder that narrows the input.
    return json.dumps(document, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def check(document, *, braided=True, **options):
    return EXECUTION.verify_record(input_bytes(document), braided=braided, **options)


def direct(document, *, braided=True, **options):
    return CATEGORY.verify(input_bytes(document), braided=braided, **options)


def field_a4():
    """Same complete multiplicity-2 control in Q(zeta_12), no new mathematics."""
    from fractions import Fraction
    original = json.loads((EXECUTION._REPO / "prototype/fixtures/mult_control_a4.spec.json").read_bytes())
    document = copy.deepcopy(original)
    document["coefficient_field"] = dict(coeffs=[1, 0, -1, 0, 1],
        root_order="real_imag_lex_exact@v1", root_index=4)
    for name in ("F", "R"):
        for key, value in original[name].items():
            if "rat" in value:
                continue
            p, i = value["coeffs"], value["root_index"]
            if p in ([-3, 0, 1], [-1, 0, 3], [-1, 0, 27]):
                denominator = 1 if p[-1] == 1 else 3 if p[-1] == 3 else 9
                coefficients = [0, Fraction(2, denominator), 0, Fraction(-1, denominator)]
            elif p in ([1, 1, 1], [1, 3, 9]):
                scale = Fraction(1, 1 if p[-1] == 1 else 3)
                coefficients = [0, 0, -scale] if i == 1 else [-scale, 0, scale]
            else:
                raise AssertionError("unaccounted fixture value")
            document[name][key] = {"coordinates": [[Fraction(q).numerator, Fraction(q).denominator]
                                                  for q in coefficients]}
    return original, document


def field_gauged_z3():
    """Vec(C3) with the vertex basis u(1,2)=i; full F/R, not a new category."""
    from autotqft.identity.independent_scalar_test import _braided
    def power(n):
        r, i = ((1,0), (0,1), (-1,0), (0,-1))[n % 4]
        return {"coordinates": [[r,1],[i,1]]}
    def u(a,b):
        return int((a,b) == (1,2))
    spec = _braided(3,
        lambda a,b,c: power(u(a,b)+u((a+b)%3,c)-u(b,c)-u(a,(b+c)%3)),
        lambda a,b: power(u(a,b)-u(b,a)))
    spec["coefficient_field"] = dict(coeffs=[1,0,1], root_order="real_imag_lex_exact@v1", root_index=2)
    return spec


class FieldInputContractTest(unittest.TestCase):
    def test_coefficient_reader_owns_its_embedding_snapshot(self):
        from autotqft.backends import exact_algebraic
        import sympy
        generator = dict(coeffs=[1,0,1], root_order="real_imag_lex_exact@v1", root_index=2)
        reader = exact_algebraic.LiteralDecoder(generator)
        generator["root_index"] = 1
        self.assertEqual(reader({"coordinates": [[0,1],[1,1]]}), sympy.I)
        self.assertEqual(exact_algebraic.LiteralDecoder(generator)({"coordinates": [[0,1],[1,1]]}), -sympy.I)

    def test_optional_modular_projection_and_characterization_preserve_values(self):
        import characterize
        import solver_verifier_causal_product_modular_projection_independent as projection
        original = c2()
        generator = dict(coeffs=[1,0,1], root_order="real_imag_lex_exact@v1", root_index=2)
        original["F"]["x|x|x|x|1|1"] = {"rat": [-1,1]}
        original["R"]["x|x|1"] = generator
        field = copy.deepcopy(original)
        field["coefficient_field"] = copy.deepcopy(generator)
        field["F"]["x|x|x|x|1|1"] = {"coordinates": [[-1,1],[0,1]]}
        field["R"]["x|x|1"] = {"coordinates": [[0,1],[1,1]]}
        field["F"]["1|x|x|1|x|1"] = {"coordinates": [[1,1],[0,1]]}
        field["R"]["1|x|x"] = {"coordinates": [[1,1]]}
        before = input_bytes(field)
        self.assertEqual(projection.project(field), projection.project(original))
        self.assertEqual(characterize.characterize(field), characterize.characterize(original))
        self.assertEqual(input_bytes(field), before)
        opposite = copy.deepcopy(field)
        opposite["coefficient_field"]["root_index"] = 1
        self.assertNotEqual(projection.project(opposite)["canonical_twists"],
                            projection.project(field)["canonical_twists"])
        for bad in ({"coordinates": [[True,1]]}, {"coordinates": [[1,0]]}):
            changed = copy.deepcopy(field)
            changed["R"]["x|x|1"] = bad
            with self.assertRaises(projection.IndependentProductModularProjectionRejected):
                characterize.characterize(changed)

    def test_independent_c6_transports_and_binds_the_exact_field(self):
        from autotqft.verification import independent_scalar_c6 as independent
        from autotqft.evidence import reference
        from autotqft.backends import exact_algebraic
        original = field_gauged_z3()
        parent = dict(original, R={})
        bound = reference.build("field-f-parent", "spec@v3", input_bytes(parent))
        def request(child):
            return independent.build_input("field-control", [dict(presentation=bound, spec=parent)],
                [dict(presentation=reference.build("field-child", "spec@v3", input_bytes(child)),
                      parent_fusion_presentation=bound, spec=child)])
        child = copy.deepcopy(original)
        child["F"]["o0|o1|o1|o2|o1|o2"] = {"coordinates": [[1,1],[0,1]]}
        child["R"]["o0|o1|o1"] = {"coordinates": [[1,1]]}
        before = input_bytes(child)
        document = JSON.loads_exact_json(request(child).decode())
        transport = document["braided_presentations"][0]["transport"]
        self.assertEqual(transport["coefficient_field"], original["coefficient_field"])
        self.assertEqual(input_bytes(child), before)
        reader = exact_algebraic.LiteralDecoder(child.pop("coefficient_field"))
        for table in ("F", "R"):
            child[table] = {key: exact_algebraic.serialize(reader(value)) for key,value in child[table].items()}
        request(child)  # Same values in independent-root syntax remain bound.
        opposite = copy.deepcopy(original)
        opposite["coefficient_field"]["root_index"] = 1
        with self.assertRaises(independent.IndependentScalarC6Rejected):
            request(opposite)
        invalid = copy.deepcopy(original)
        invalid["R"]["o0|o1|o1"] = {"coordinates": [[1,1],[1,1]]}
        with self.assertRaises(independent.IndependentScalarC6Rejected):
            request(invalid)

    def test_selected_construction_and_optional_interpretation_keep_the_embedding(self):
        from autotqft.completion import deligne, subcategory
        from autotqft.identity.spine import braiding_transparency
        from autotqft.verification import tqft
        spec = c2()
        generator = dict(coeffs=[1,0,1], root_order="real_imag_lex_exact@v1", root_index=2)
        spec["coefficient_field"] = generator
        spec["F"]["x|x|x|x|1|1"] = {"coordinates": [[-1,1]]}
        spec["R"]["x|x|1"] = {"coordinates": [[0,1],[1,1]]}
        child = subcategory.restrict_spec(spec, spec["labels"])
        self.assertEqual(child, spec)
        subcategory.check_restriction(spec, spec["labels"], child)
        self.assertEqual(braiding_transparency(spec, allow_native=False)["transparent_simple_objects"], ["1"])
        product = deligne.product_spec(spec, spec)
        self.assertEqual(direct(product).outcome, "PROVED")
        data = tqft._decode_coordinates(spec, lambda *args, **kwargs: None)
        import sympy
        self.assertEqual(data[1]["x","x","1"], sympy.I)
        opposite = copy.deepcopy(spec)
        opposite["coefficient_field"]["root_index"] = 1
        with self.assertRaisesRegex(ValueError, "changed a parent coordinate"):
            subcategory.check_restriction(spec, spec["labels"], opposite)

    def test_same_values_and_embedding_bound_parent(self):
        from autotqft.backends import exact_algebraic as ALG
        from autotqft.evidence import category_contract as CONTRACT
        original, compact = field_a4()
        CONTRACT.validate_complete_spec_v3(compact, braided=True)
        reader = ALG.LiteralDecoder(compact["coefficient_field"])
        pairs = {(input_bytes(a), input_bytes(compact[name][key]))
                 for name in ("F", "R") for key, a in original[name].items()}
        for old, new in pairs:
            self.assertEqual(ALG.zero_status(ALG.decode(json.loads(old)) - reader(json.loads(new))), "zero")
        self.assertTrue(CONTRACT.same_fusion_coordinates(original, compact))
        changed = copy.deepcopy(compact)
        changed["coefficient_field"]["root_index"] = 3
        self.assertFalse(CONTRACT.same_fusion_coordinates(compact, changed))
        equivalent = copy.deepcopy(compact)
        key = next(k for k,v in equivalent["F"].items() if v == {"rat": [1,1]})
        equivalent["F"][key] = {"coordinates": [[1,1], [0,1], [0,1]]}
        self.assertTrue(CONTRACT.same_fusion_coordinates(compact, equivalent))

    def test_bad_coordinates_are_input_errors_not_operational_failures(self):
        _, compact = field_a4()
        key = next(iter(compact["F"]))
        for value in ({"coordinates": []}, {"coordinates": [[0,1]]*5},
                      {"coordinates": [[1.0,1]]}, {"coordinates": [[True,1]]},
                      {"coordinates": [[1,0]]}, {"coordinates": [[2,2]]}):
            bad = copy.deepcopy(compact)
            bad["F"][key] = value
            self.assertEqual(direct(bad).outcome, "INPUT_INVALID")
        missing = dict(compact)
        del missing["coefficient_field"]
        self.assertEqual(direct(missing).outcome, "INPUT_INVALID")
        for generator in ({"rat": [1,1]}, dict(coeffs=[-1,0,1],
                root_order="real_imag_lex_exact@v1", root_index=2)):
            bad = dict(compact, coefficient_field=generator)
            self.assertEqual(direct(bad).outcome, "INPUT_INVALID")

    def test_generated_intake_and_limits_keep_field_data(self):
        from autotqft.search.programs.method_development import verbs
        from autotqft.evidence import category_contract as CONTRACT
        _, compact = field_a4()
        decoded, problem = verbs._decode_output(input_bytes(compact))
        self.assertIsNone(problem)
        self.assertEqual(CONTRACT.complete_input(decoded, braided=True)[0], compact)
        self.assertIsNone(verbs._literal_bounds(compact))
        self.assertIn("coefficient_field", verbs._literal_bounds(compact, max_literal_degree=3))
        bad = copy.deepcopy(compact)
        bad["F"][next(iter(bad["F"]))] = {"coordinates": [[1 << 100, 1]]}
        self.assertIn("intake bounds", verbs._literal_bounds(bad, max_literal_bits=64))

    def test_redundant_unit_coordinates_are_checked_in_the_field(self):
        from autotqft.evidence import category_contract as CONTRACT
        _, compact = field_a4()
        diagonal = "1|3|3|3|3|3|1|1|1|1"
        off_diagonal = "1|3|3|3|3|3|1|1|2|1"
        compact["F"][diagonal] = {"coordinates": [[1,1],[0,1]]}
        compact["F"][off_diagonal] = {"coordinates": [[0,1],[0,1]]}
        CONTRACT.validate_complete_spec_v3(compact, braided=True)
        self.assertNotIn(diagonal, CONTRACT.symbol_coordinates(compact, "F"))
        for key, value in ((off_diagonal, [[1,1]]), (diagonal, [[1,1],[1,1]])):
            bad = copy.deepcopy(compact)
            bad["F"][key] = {"coordinates": value}
            self.assertEqual(direct(bad).outcome, "INPUT_INVALID")


class NativeFieldInputTest(unittest.TestCase):
    def test_braiding_reuses_coordinates_without_unused_conjugates(self):
        from autotqft.identity.independent_scalar_test import _braided
        from autotqft.evidence import category as PRODUCT
        # A nonreal root theta of t^3-2 generates a degree-three field which
        # does not contain conjugate(theta). The vertex change u(1,2)=theta
        # preserves Vec(C3), but is not unitary in these coordinates.
        theta = dict(coeffs=[-2,0,0,1], root_order="real_imag_lex_exact@v1", root_index=2)
        inverse = dict(coeffs=[-1,0,0,2], root_order="real_imag_lex_exact@v1", root_index=1)
        def power(n):
            return {0: {"rat": [1,1]}, 1: theta, -1: inverse}[n]
        def u(a,b):
            return int((a,b) == (1,2))
        spec = _braided(3,
            lambda a,b,c: power(u(a,b)+u((a+b)%3,c)-u(b,c)-u(a,(b+c)%3)),
            lambda a,b: power(u(a,b)-u(b,a)))
        spec["indexing"] = "multiplicity@v2"
        spec["F"] = {k+"|1|1|1|1": v for k,v in spec["F"].items()}
        spec["R"] = {k+"|1|1": v for k,v in spec["R"].items()}
        witness = input_bytes(dict(fields=[dict(root=theta,
            polynomial=["-2/1","0/1","0/1","1/1"])],
            values=[[theta,["0/1","1/1","0/1"]], [inverse,["0/1","0/1","1/2"]]]))
        parent = check(dict(spec,R={}), braided=False, deadline=time.monotonic()+120)
        self.assertEqual(parent.outcome, "PROVED", parent.checks)
        progress = []
        child = check(spec, fusion_parent=parent, coefficient_coordinates=witness,
            deadline=time.monotonic()+120, progress=progress.append)
        self.assertEqual(child.outcome, "PROVED", child.checks)
        events = [json.loads(line) for line in b"".join(progress).splitlines() if line.startswith(b"{")]
        self.assertFalse(any(e.get("phase", "").startswith("COEFFICIENT_HOME_RELATIVE_") for e in events))
        completed = next(e for e in events if e.get("phase") == "MATRIX_HEXAGON"
                         and e.get("state") == "RETURNED")
        self.assertEqual((completed["completed"], completed["total"]), (54,54))
        with tempfile.TemporaryDirectory(prefix="autotqft-nonreal-braiding-") as directory:
            path = Path(directory)/RECORD.FILE
            RECORD.retain(child,path)
            with mock.patch.object(subprocess,"Popen",side_effect=AssertionError("cold read ran algebra")):
                reopened = RECORD.reopen(path)
                exported = PRODUCT.read(directory)
            self.assertEqual(reopened.input_bytes,input_bytes(spec))
            self.assertEqual(reopened.fusion_parent.raw,parent.raw)
            self.assertEqual(reopened.witnesses,{"coefficient_coordinates":witness})
            self.assertEqual(exported["complete_spec_raw"],input_bytes(spec))

    def test_independent_c6_field_kernel_preserves_parent_and_children(self):
        from autotqft.verification import independent_scalar_c6 as independent
        from autotqft.evidence import reference
        from autotqft.backends import exact_algebraic
        field = field_gauged_z3()
        self.assertEqual(direct(field).outcome, "PROVED")
        parent = dict(field, R={})
        bound = reference.build("field-parent", "spec@v3", input_bytes(parent))
        ordinary = copy.deepcopy(field)
        reader = exact_algebraic.LiteralDecoder(ordinary.pop("coefficient_field"))
        for table in ("F", "R"):
            ordinary[table] = {key: exact_algebraic.serialize(reader(value)) for key,value in ordinary[table].items()}
        request = independent.build_input("native-field-control", [dict(presentation=bound,spec=parent)],
            [dict(presentation=reference.build(label,"spec@v3",input_bytes(child)),
                  parent_fusion_presentation=bound,spec=child)
             for label, child in (("field",field),("ordinary",ordinary))])
        environment = independent.scrubbed_environment()
        kernel, _ = independent.run_kernel(request, independent.observe_runtime(environment), environment)
        self.assertEqual(kernel["fusion_execution_count"], 1)
        self.assertEqual([independent.braided_outcome(row) for row in kernel["braided_results"]],
                         ["PROVED", "PROVED"])

    def test_serial_and_parallel_check_the_same_field_predicates(self):
        _, compact = field_a4()
        subjects = [compact]
        for table in ("F", "R"):
            bad = copy.deepcopy(compact)
            key = next(k for k,v in bad[table].items() if v == {"rat": [1,1]})
            bad[table][key] = {"coordinates": [[2,1]]}
            subjects.append(bad)
        checks = None
        counts = None
        for threads in (1,4):
            events = []
            with EXECUTION.CategoryVerificationSession(environment=dict(
                    os.environ, JULIA_NUM_THREADS=str(threads))) as session:
                rows = session.verify_many([input_bytes(s) for s in subjects], braided=True,
                    deadline=time.monotonic()+180, progress=events.append)
            self.assertEqual([r.outcome for r in rows], ["PROVED","DISPROVED","DISPROVED"],
                             [r.checks for r in rows])
            current = [r.checks for r in rows]
            if checks is not None:
                self.assertEqual(current, checks)
            checks = current
            observations = [json.loads(line) for line in b"".join(events).splitlines()
                            if b'"requested_workers"' in line]
            self.assertTrue(observations)
            self.assertTrue(all(e["workers"]==e["requested_workers"]==threads for e in observations))
            totals = [(e["phase"], e["total"]) for e in observations]
            self.assertTrue(all(total > 0 for _,total in totals))
            if counts is not None:
                self.assertEqual(totals, counts)
            counts = totals

    def test_complete_public_chain_and_wrong_values(self):
        from autotqft.realization.category_input import read_category_input
        original, compact = field_a4()
        events = []
        altered = []
        for table in ("F", "R"):
            bad = copy.deepcopy(compact)
            key = next(k for k,v in bad[table].items() if v == {"rat": [1,1]})
            bad[table][key] = {"coordinates": [[2,1]]}
            altered.append(bad)
        with EXECUTION.CategoryVerificationSession(environment=dict(os.environ, JULIA_NUM_THREADS="1")) as session:
            records = session.verify_many([input_bytes(d) for d in (original, compact, *altered)],
                braided=True, deadline=time.monotonic()+180, progress=events.append)
            self.assertEqual([r.outcome for r in records], ["PROVED", "PROVED", "DISPROVED", "DISPROVED"],
                             [r.checks for r in records])
            parent = session.verify_many([input_bytes(dict(compact, R={}))],
                braided=False, deadline=time.monotonic()+120)[0]
            self.assertEqual(parent.outcome, "PROVED", parent.checks)
            children = session.verify_many([input_bytes(original), input_bytes(compact)],
                braided=True, fusion_parent=parent, deadline=time.monotonic()+120)
            self.assertEqual([r.outcome for r in children], ["PROVED"]*2,
                             [r.checks for r in children])
        self.assertIn(b"EXACT_INPUT_FIELD", b"".join(events))
        for record in [records[1], parent, *children]:
            with tempfile.TemporaryDirectory(prefix="autotqft-field-read-") as directory:
                path = Path(directory) / RECORD.FILE
                RECORD.retain(record, path)
                with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("cold read launched algebra")):
                    self.assertEqual(RECORD.reopen(path).input_bytes, record.input_bytes)
                    view, _ = read_category_input(directory)
                    self.assertEqual(view["complete_presentation"], json.loads(record.input_bytes))

    def test_scalar_coordinates_and_mixed_roots(self):
        spec = c2()
        spec["coefficient_field"] = dict(coeffs=[1,0,1], root_order="real_imag_lex_exact@v1", root_index=2)
        spec["F"]["x|x|x|x|1|1"] = {"coordinates": [[-1,1]]}
        spec["R"]["x|x|1"] = {"coordinates": [[0,1],[1,1]]}
        mixed = copy.deepcopy(spec)
        mixed["R"]["x|x|1"] = dict(spec["coefficient_field"])
        nonmonic = copy.deepcopy(spec)
        nonmonic["coefficient_field"]["coeffs"] = [1,0,4]
        nonmonic["R"]["x|x|1"]["coordinates"][1] = [2,1]
        rank_one = dict(spec, labels=["1"], N=[["1","1","1",1]], F={}, R={})
        with EXECUTION.CategoryVerificationSession() as session:
            rows = session.verify_many([input_bytes(s) for s in (spec,mixed,nonmonic,rank_one)], braided=True,
                                       deadline=time.monotonic()+120)
        self.assertEqual([r.outcome for r in rows], ["PROVED"]*4, [r.checks for r in rows])


class CategoryBatchTest(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "process ownership is POSIX-specific")
    def test_native_deadline_reaps_both_direct_children_even_if_worker_exits_during_cleanup(self):
        original = subprocess.Popen
        previous = signal.getsignal(signal.SIGTERM)
        stop = EXECUTION.PROCESS.stop_process
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / 'native.json'
            executable = root / 'native'
            executable.write_text('#!' + sys.executable + '\n' +
                'import json,os,pathlib,sys,time\n' +
                f'pathlib.Path({str(marker)!r}).write_text(json.dumps(dict(pid=os.getpid(),parent=os.getppid())))\n' +
                "print('entered native',file=sys.stderr,flush=True)\ntime.sleep(30)\n")
            executable.chmod(0o700)
            environment = dict(os.environ, JULIA_BIN=str(executable), JULIA_VERIFY_PROJECT=directory)
            for single, observed in ((a,b) for a in (True,False) for b in (True,False)):
                children, events = [], []
                def launch(*args, **options):
                    child = original(*args, **options)
                    children.append(child)
                    return child
                def simultaneous_stop(child, **options):
                    if len(children)==2 and child is children[1]:
                        # Deterministically interrupt the old computing owner
                        # at the cleanup seam. It now owns no native child.
                        children[0].terminate()
                    return stop(child, **options)
                try:
                    with self.subTest(single=single, observed=observed), \
                            mock.patch.object(subprocess, 'Popen', launch), \
                            mock.patch.object(EXECUTION.PROCESS, 'stop_process', simultaneous_stop), \
                            self.assertRaises((TimeoutError, subprocess.TimeoutExpired)):
                        options = dict(braided=True, deadline=time.monotonic()+1.3,
                                       progress=events.append if observed else None)
                        if single:
                            EXECUTION.verify_record(input_bytes(matrix_c2()), environment=environment,
                                                    new_session=False, **options)
                        else:
                            with EXECUTION.CategoryVerificationSession(environment=environment,
                                    new_session=False) as session:
                                session.verify_many([input_bytes(matrix_c2())], **options)
                    self.assertEqual(json.loads(marker.read_text())['parent'], os.getpid())
                    self.assertEqual(len(children), 2)
                    for child in children:
                        self.assertIsNotNone(child.returncode)
                        with self.assertRaises(ChildProcessError):
                            os.waitpid(child.pid, os.WNOHANG)
                        self.assertTrue(all(s is None or s.closed for s in (child.stdin,child.stdout,child.stderr)))
                    self.assertEqual(signal.getsignal(signal.SIGTERM), previous)
                finally:
                    for child in children:
                        child.kill()
                        child.wait()
                        for stream in (child.stdin,child.stdout,child.stderr):
                            if stream is not None:
                                stream.close()
                    marker.unlink(missing_ok=True)

    @unittest.skipUnless(os.name == 'posix', 'bounded process-group diagnostic')
    def test_actual_c_backed_input_algebra_obeys_shared_deadline(self):
        # Public input; actual SymPy/FLINT factorization, not interruptible sleep.
        # An outer watchdog bounds this regression even on the broken base.
        program = '''import os,random,subprocess,sys,time
from unittest.mock import patch
from autotqft.verification.category_test import c2,matrix_c2,input_bytes
from autotqft.backends.category_execution import verify_record,CategoryVerificationSession
r=random.Random(520); data=c2()
data['coefficient_field']={'coeffs':[r.randrange(-1000,1001) for _ in range(8192)]+[1],
 'root_order':'real_imag_lex_exact@v1','root_index':1}
raw=input_bytes(data); children=[]; popen=subprocess.Popen
def launch(*args,**options):
 child=popen(*args,**options); children.append(child); return child
with patch.object(subprocess,'Popen',launch), CategoryVerificationSession(new_session=False) as s:
 if sys.argv[1]=='warm-batch':
  first,=s.verify_many([input_bytes(matrix_c2())],braided=True,deadline=time.monotonic()+30)
  assert first.outcome=='PROVED',first.checks
  assert s.native.process.poll() is None
 start=time.monotonic()
 try:
  if sys.argv[1]=='single': verify_record(raw,braided=True,new_session=False,deadline=start+.8)
  else: s.verify_many([raw],braided=True,deadline=start+.8)
 except (TimeoutError,subprocess.TimeoutExpired):
  assert time.monotonic()-start<3
 else: raise AssertionError('input algebra escaped deadline')
for child in children:
 assert child.returncode is not None
 try: os.waitpid(child.pid,os.WNOHANG)
 except ChildProcessError: pass
 else: raise AssertionError('child not already reaped')
print('INPUT_ALGEBRA_CANCELLED',flush=True)
'''
        modes = ['single','batch']
        if os.environ.get('JULIA_VERIFY_PROJECT'):
            modes.append('warm-batch')
        for mode in modes:
            with self.subTest(mode=mode):
                child = subprocess.Popen([sys.executable,'-B','-c',program,mode],
                    stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
                try:
                    output,error = child.communicate(timeout=40 if mode=='warm-batch' else 5)
                    self.assertEqual(child.returncode,0,error.decode())
                    self.assertIn(b'INPUT_ALGEBRA_CANCELLED',output)
                finally:
                    try:
                        os.killpg(child.pid,signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    child.communicate()

    def test_worker_releases_written_records_and_idle_parent(self):
        records, parents = [], []
        build, reopen, verify = RECORD.CategoryRecord.build, RECORD.reopen, CATEGORY.verify

        def make_record(**options):
            record = build(**options)
            records.append(weakref.ref(record))
            return record

        def read_parent(path):
            record = reopen(path)
            parents.append(weakref.ref(record))
            return record

        def checked(*args, **options):
            self.assertTrue(all(ref() is None for ref in records),
                            "previous written proof survived into the next verification")
            return verify(*args, **options)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            nf, nfr = root / "nf", root / "nfr"
            nf.mkdir()
            nfr.mkdir()
            for ordinal in range(2):
                (nf / f"input-{ordinal}.json").write_bytes(input_bytes(c2(braided=False)))
            (nfr / "input-0.json").write_bytes(input_bytes(c2()))

            def requests():
                for ordinal, (path, count, braided) in enumerate(((nf, 2, False), (nfr, 1, True)), 1):
                    if braided:
                        (nfr / "parent.json").write_bytes((nf / "record-0.json").read_bytes())
                    yield JSON.source_bytes(dict(request_id=ordinal, path=str(path),
                        count=count, braided=braided, deadline=None)) + b"\n"
                    self.assertTrue(all(ref() is None for ref in records + parents),
                                    "idle worker retained a finished proof or NF parent")

            with mock.patch.object(sys, "stdin", mock.Mock(buffer=requests())), \
                    mock.patch.object(sys, "stderr", mock.Mock(buffer=BytesIO())), \
                    mock.patch.object(sys, "argv", ["worker", "worker", str(EXECUTION._REPO)]), \
                    mock.patch.object(EXECUTION, "_sources", return_value={"test.py": b"test source"}), \
                    mock.patch.object(EXECUTION, "_NativeSession", return_value=mock.Mock(failed=False)), \
                    mock.patch.object(RECORD.CategoryRecord, "build", new=make_record), \
                    mock.patch.object(RECORD, "reopen", new=read_parent), \
                    mock.patch.object(CATEGORY, "verify", new=checked), \
                    redirect_stdout(StringIO()):
                EXECUTION._serve()
            self.assertEqual((len(records), len(parents)), (3, 1))
            child = reopen(nfr / "record-0.json")
            self.assertEqual(child.outcome, "PROVED")
            self.assertEqual(child.fusion_parent.raw, (nf / "record-0.json").read_bytes())

    def test_complete_order_parent_join_and_native_free_python(self):
        parent_raw = input_bytes(c2(braided=False))
        annotated = dict(c2(braided=False), cat="not mathematical identity")
        annotated["N"].reverse()
        annotated["N"].append(["x", "x", "x", 0])
        alternate = json.dumps(annotated, indent=2).encode() + b"\n"
        bad = c2()
        bad["R"]["x|x|1"] = {"rat": [2, 1]}
        sources = EXECUTION._sources(EXECUTION._REPO, EXECUTION._PYTHON_SOURCES)
        observed = []
        # An actually native-free checkout, not merely a patched import list.
        with EXECUTION.PROCESS.staged_julia_inputs(sources, prefix="autotqft-batch-python-") as root:
            with mock.patch.object(EXECUTION, "_REPO", Path(root)), \
                    EXECUTION.CategoryVerificationSession() as session:
                parents = session.verify_many([parent_raw, alternate, parent_raw], braided=False,
                                              progress=observed.append)
                process = session.worker.process
                children = session.verify_many([input_bytes(c2()), input_bytes(bad)],
                    braided=True, fusion_parent=parents[1], progress=observed.append)
                self.assertIs(session.worker.process, process)
                self.assertEqual([r.outcome for r in parents], ["PROVED"] * 3)
                self.assertEqual([r.input_bytes for r in parents], [parent_raw, alternate, parent_raw])
                self.assertEqual([r.outcome for r in children], ["PROVED", "DISPROVED"])
                for child in children:
                    self.assertEqual(child.scope, "NFR")
                    self.assertEqual(child.fusion_parent.raw, parents[1].raw)
                    self.assertEqual([c["stage"] for c in child.body["checks"]],
                                     ["intake", "fusion_binding", "braiding"])
                self.assertEqual(parents[0].sources, sources)
                self.assertTrue(all(r.body["runtime"]["backend"] == "python" for r in parents + children))
            self.assertIsNotNone(process.poll())
            self.assertFalse(session.root.exists())
        self.assertTrue(any(b'"completed": 3' in line for line in observed))
        with tempfile.TemporaryDirectory() as root, \
                mock.patch.object(subprocess, "Popen", side_effect=AssertionError("cold read ran math")):
            proof = Path(root) / RECORD.FILE
            RECORD.retain(children[0], proof)
            self.assertEqual(RECORD.reopen(proof).fusion_parent.raw, parents[1].raw)
            from autotqft.evidence.category import read
            self.assertEqual(read(root)["record"].raw, children[0].raw)

    def test_whole_batch_includes_nonresults_and_repeated_occurrences(self):
        raw = input_bytes(c2(braided=False))
        missing = c2(braided=False)
        missing["F"] = {}
        bad = c2(braided=False)
        bad["F"]["x|x|x|x|1|1"] = {"rat": [2, 1]}
        inputs = [raw, b"{bad", input_bytes(missing), input_bytes(bad), raw]
        with EXECUTION.CategoryVerificationSession() as session:
            records = session.verify_many(inputs, braided=False,
                progress=lambda _line: (_ for _ in ()).throw(OSError("observation failed")))
            self.assertEqual([r.outcome for r in records],
                             ["PROVED", "INPUT_INVALID", "INPUT_INCOMPLETE", "DISPROVED", "PROVED"])
            self.assertEqual([r.input_bytes for r in records], inputs)
            self.assertEqual(records[0].raw, records[-1].raw)

    def test_empty_or_bad_parent_does_not_launch(self):
        parent = check(c2(braided=False), braided=False)
        bad = check(c2(), braided=True)
        with EXECUTION.CategoryVerificationSession() as session, mock.patch.object(subprocess, "Popen") as launch:
            self.assertEqual(session.verify_many([], braided=False), ())
            for options in (dict(braided=False, fusion_parent=parent), dict(braided=True, fusion_parent=bad)):
                with self.assertRaises(ValueError):
                    session.verify_many([input_bytes(c2())], **options)
            with self.assertRaises(TypeError):
                session.verify_many([c2()], braided=True)
            launch.assert_not_called()

    def test_changed_parent_coordinates_are_not_a_valid_child(self):
        parent = check(c2(braided=False), braided=False)
        other = c2()
        other["F"]["x|x|x|x|1|1"] = {"rat": [-1, 1]}
        with EXECUTION.CategoryVerificationSession() as session:
            record, = session.verify_many([input_bytes(other)], braided=True, fusion_parent=parent)
        self.assertEqual(record.outcome, "INPUT_INVALID")
        self.assertEqual(record.body["checks"][-1]["stage"], "fusion_binding")

    def test_native_unavailability_cannot_publish_a_python_prefix(self):
        with EXECUTION.CategoryVerificationSession(environment={}) as session:
            with self.assertRaisesRegex(RuntimeError, "lost its native worker"):
                session.verify_many([input_bytes(c2(braided=False)), input_bytes(matrix_c2(braided=False))],
                                    braided=False, deadline=time.monotonic() + 5)
            self.assertTrue(session.closed)
            self.assertFalse(session.root.exists())

    def test_transport_noise_fails_without_waiting_for_a_later_request(self):
        for text in ("null", '"not a kernel"', "{}\\n{}"):
            with self.subTest(text=text):
                code = "import sys; sys.stdin.readline(); print(" + repr(text) + ", flush=True); sys.stdin.readline()"
                worker = EXECUTION._LineWorker([sys.executable, "-B", "-c", code],
                    root=EXECUTION._REPO, environment=os.environ, new_session=True)
                with self.assertRaises((RuntimeError, ValueError)):
                    worker.request({}, deadline=time.monotonic() + 5)
                self.assertTrue(worker.failed)
                self.assertIsNotNone(worker.process.poll())

    def test_a_stale_response_cannot_be_the_next_inputs_proof(self):
        code = ('import json,sys\nfor line in sys.stdin:\n'
                ' print(json.dumps({"request_id":1,"completed":1}), flush=True)\n')
        worker = EXECUTION._LineWorker([sys.executable, "-B", "-c", code],
            root=EXECUTION._REPO, environment=os.environ, new_session=True)
        try:
            self.assertEqual(worker.request({}), {"completed": 1})
            with self.assertRaisesRegex(RuntimeError, "different request"):
                worker.request({}, deadline=time.monotonic() + 5)
            self.assertTrue(worker.failed)
        finally:
            worker.close(abort=True)

    def test_worker_exit_diagnostics_do_not_invent_cleanup_as_the_cause(self):
        code = "import os,sys,time; sys.stdin.readline(); os.close(1); time.sleep(30)"
        worker = EXECUTION._LineWorker([sys.executable, "-B", "-c", code],
            root=EXECUTION._REPO, environment=os.environ, new_session=True)
        try:
            with self.assertRaisesRegex(RuntimeError, "exit status unavailable") as caught:
                worker.request({}, deadline=time.monotonic() + 2)
            self.assertNotIn("returncode=-9", str(caught.exception))
            self.assertIsNotNone(worker.process.poll(), "failed request left its child alive")
        finally:
            worker.close(abort=True)

    def test_worker_known_exit_status_survives_close_and_unavailability(self):
        code = "import sys; sys.stdin.read(); raise SystemExit(7)"
        worker = EXECUTION._LineWorker([sys.executable, "-B", "-c", code],
            root=EXECUTION._REPO, environment=os.environ, new_session=True)
        try:
            with self.assertRaisesRegex(RuntimeError, "did not close normally: returncode=7"):
                worker.close()
            with self.assertRaisesRegex(RuntimeError, "no longer available: returncode=7"):
                worker.request({})
        finally:
            worker.close(abort=True)

    @unittest.skipUnless(os.name == "posix", "process-group lifetime is POSIX-specific")
    def test_crashed_owner_cannot_leave_a_native_child_holding_the_pipe(self):
        with tempfile.TemporaryDirectory() as root:
            heartbeat = Path(root) / "heartbeat"
            child = "import pathlib,sys,time\np=pathlib.Path(sys.argv[1])\nwhile True:\n p.touch(); time.sleep(.02)\n"
            owner = ("import pathlib,subprocess,sys,time\nsys.stdin.readline()\n"
                "subprocess.Popen([sys.executable, '-B', '-c', " + repr(child) + ", sys.argv[1]], "
                "stdout=subprocess.DEVNULL, stderr=sys.stderr)\n"
                "while not pathlib.Path(sys.argv[1]).exists(): time.sleep(.01)\n"
                "raise SystemExit(17)\n")
            worker = EXECUTION._LineWorker([sys.executable, "-B", "-c", owner, str(heartbeat)],
                root=root, environment=os.environ, new_session=True)
            start = time.monotonic()
            try:
                with self.assertRaisesRegex(RuntimeError, "without a complete response"):
                    worker.request({}, deadline=start + 5)
                self.assertLess(time.monotonic() - start, 2, "EOF waited on an orphan's inherited stderr")
                time.sleep(.05)
                stopped = heartbeat.stat().st_mtime_ns
                time.sleep(.1)
                self.assertEqual(heartbeat.stat().st_mtime_ns, stopped, "native child survived its owning worker")
            finally:
                worker.close(abort=True)

    def test_executed_source_and_mid_batch_failure_leave_no_prefix(self):
        name = "prototype/autotqft/verification/scalar.py"
        sources = EXECUTION._sources(EXECUTION._REPO, EXECUTION._PYTHON_SOURCES)
        good = input_bytes(c2(braided=False))
        bad = c2(braided=False)
        bad["F"]["x|x|x|x|1|1"] = {"rat": [2, 1]}
        # The process really executes this frozen source; the first member
        # closes before the second either stalls or exits abruptly.
        wrapper = b'''\n_original_batch_check = check_fusion_data
def check_fusion_data(**data):
    if any(value == 2 for value in data["f_symbols"].values()):
        ACTION
    return _original_batch_check(**data)
'''
        for action, expected, new_session in (
                (action, expected, new_session)
                for action, expected in ((b"__import__('time').sleep(60)", TimeoutError),
                                         (b"raise SystemExit(17)", RuntimeError))
                for new_session in (True, False)):
            selected = dict(sources, **{name: sources[name] + wrapper.replace(b"ACTION", action)})
            with self.subTest(action=action, new_session=new_session), EXECUTION.PROCESS.staged_julia_inputs(
                    selected, prefix="autotqft-batch-failure-") as root, \
                    mock.patch.object(EXECUTION, "_REPO", Path(root)), \
                    EXECUTION.CategoryVerificationSession(new_session=new_session) as session:
                record, = session.verify_many([good], braided=False)
                self.assertEqual(record.sources, selected)
                process = session.worker.process
                started = time.monotonic()
                with self.assertRaises(expected):
                    session.verify_many([good, input_bytes(bad)], braided=False, deadline=started + 1)
                self.assertLess(time.monotonic() - started, 5)
                self.assertTrue(session.closed)
                self.assertIsNotNone(process.poll())
                self.assertFalse(session.root.exists())
                with self.assertRaises(RuntimeError):
                    session.verify_many([good], braided=False)


class CategoryCoreTest(unittest.TestCase):
    def test_record_display_does_not_expand_original_payloads_or_parent(self):
        parent = check(c2(braided=False), braided=False)
        child = check(c2(), fusion_parent=parent)
        wrong = c2()
        wrong["R"]["x|x|1"] = {"rat": [2, 1]}
        rejected = check(wrong)
        unavailable = RECORD.CategoryRecord.build(raw=b"unparsed input" * 10000, braided=False,
            checks=[dict(stage="intake", outcome="UNRESOLVED", detail="backend unavailable")],
            runtime={}, sources={})
        for record in (parent, child, rejected, unavailable):
            with self.subTest(scope=record.scope, outcome=record.outcome):
                original = record.raw
                with mock.patch.object(RECORD.json, "loads", side_effect=AssertionError("display parsed evidence")), \
                        mock.patch.object(RECORD, "_encoded_body", side_effect=AssertionError("display encoded evidence")):
                    shown = repr(record)
                    self.assertLess(len(shown), 256)
                    self.assertIn(record.scope, shown)
                    self.assertIn(record.outcome, shown)
                    self.assertEqual(str(record), shown)
                    self.assertLess(len(repr({"result": record})), 300)
                self.assertEqual(record.raw, original)
                reopened = RECORD.CategoryRecord.load(original)
                self.assertEqual(reopened.checks, record.checks)
                self.assertEqual(reopened.input_bytes, record.input_bytes)
                self.assertEqual(repr(reopened), shown)
        self.assertEqual(child.fusion_parent.raw, parent.raw)

    def test_direct_check_display_keeps_diagnostics_without_native_sources(self):
        result = direct(c2())
        sources = {"kernel": b"OPAQUE_NATIVE_SOURCE" * 10000}
        result.native_sources = sources
        shown = repr(result)
        self.assertLess(len(shown), 1024)
        self.assertIn(result.scope, shown)
        self.assertIn(result.outcome, shown)
        for item in result.checks:
            self.assertIn(item["stage"], shown)
            self.assertIn(item["detail"], shown)
        self.assertNotIn("OPAQUE_NATIVE_SOURCE", shown)
        self.assertIs(result.native_sources, sources)

    def test_native_call_does_not_retain_intake_or_parent_json_trees(self):
        class Document(dict):
            pass

        original = CATEGORY._document
        for braided, conditional in ((False, False), (True, False), (True, True)):
            for fails in (False, True):
                references = []
                raw = input_bytes(matrix_c2(braided=braided))
                parent = input_bytes(matrix_c2(braided=False)) if conditional else None

                def document(*args, **kwargs):
                    parsed = Document(original(*args, **kwargs))
                    references.append(weakref.ref(parsed))
                    return parsed

                def native(supplied, **options):
                    self.assertEqual(supplied, raw)
                    self.assertEqual(options["dependent"], conditional)
                    self.assertEqual(len(references), 2 if conditional else 1)
                    self.assertTrue(all(reference() is None for reference in references))
                    if fails:
                        raise RuntimeError("native unavailable after intake")
                    passed = dict(outcome="PROVED", detail="test transport")
                    return dict(fusion=None if conditional else passed,
                                braiding=passed if braided else None,
                                runtime=dict(backend="test")), {}

                with self.subTest(braided=braided, conditional=conditional, fails=fails), \
                        mock.patch.object(CATEGORY, "_document", document):
                    result = CATEGORY.verify(raw, braided=braided, fusion_input=parent,
                                             native_check=native)
                    self.assertEqual(result.outcome, "UNRESOLVED" if fails else "PROVED",
                                     result.checks)
                    if fails:
                        self.assertIn("native unavailable after intake", result.checks[-1]["detail"])

    def test_process_return_binds_this_request_once(self):
        parent = check(c2(braided=False), braided=False)
        original = check(c2())
        def returned(_worker, document, **_options):
            (Path(document['path'])/'record-0.json').write_bytes(original.raw)
            return dict(completed=1)
        variants = [dict(c2(), cat="different original bytes"), c2(braided=False)]
        for spec in variants:
            with mock.patch.object(EXECUTION._LineWorker, "request", returned):
                with self.assertRaisesRegex(RuntimeError, "different mathematical request"):
                    check(spec, braided=bool(spec["R"]))
        for options in ({"splitting_basis": b"{}"}, {"fusion_parent": parent}):
            with mock.patch.object(EXECUTION._LineWorker, "request", returned):
                with self.assertRaisesRegex(RuntimeError, "different mathematical request"):
                    check(c2(), **options)
        with mock.patch.object(EXECUTION._LineWorker, "request", returned):
            self.assertEqual(check(c2()).raw, original.raw)

    def test_witness_scope_and_original_bytes(self):
        for name in ("splitting_basis", "coefficient_coordinates", "near_group_source"):
            with self.subTest(name=name):
                raw = b"not valid auxiliary JSON"
                result = check(c2(), **{name: raw})
                self.assertEqual(result.outcome, "UNSUPPORTED")
                self.assertEqual(result.witnesses, {name: raw})
                self.assertEqual(RECORD.CategoryRecord.load(result.raw).witnesses, result.witnesses)
                changed = json.loads(result.raw)
                changed["body"]["witnesses"][name] = "e30="
                with self.assertRaisesRegex(ValueError, "original binding"):
                    RECORD.CategoryRecord.load(json.dumps(changed).encode())
                with mock.patch.object(subprocess, "Popen") as launch:
                    with self.assertRaises(TypeError):
                        check(matrix_c2(), **{name: {}})
                    with self.assertRaises(TypeError):
                        direct(matrix_c2(), **{name: {}})
                launch.assert_not_called()
        result = direct(matrix_c2(), splitting_basis=b"{}",
            fusion_input=JSON.canonical_bytes(matrix_c2(braided=False)))
        self.assertEqual(result.outcome, "UNSUPPORTED", result.checks)

    def test_native_transport_preserves_witness_bytes_without_old_protocol(self):
        witnesses = dict(splitting_basis=b'{"basis":"e\xcc\x81"}',
                         coefficient_coordinates=b'{"fields":[],"values":[]}')
        roots = []
        def capture(command, **options):
            root = Path(options["repo"])
            roots.append(root)
            self.assertEqual(command[-5], "NFR")
            self.assertEqual(command[-1], "")
            for name, path in zip(witnesses, command[-3:-1]):
                self.assertEqual(Path(path).read_bytes(), witnesses[name])
            result = dict(runtime={"backend": "julia"}, fusion=dict(outcome="PROVED", detail="transport control"),
                          braiding=dict(outcome="PROVED", detail="transport control"))
            return subprocess.CompletedProcess(command, 0, JSON.canonical_bytes(result), b"")
        with mock.patch.object(EXECUTION.PROCESS, "capture_process", capture):
            result = direct(matrix_c2(), **witnesses,
                environment=dict(JULIA_BIN="unlaunched-julia", JULIA_VERIFY_PROJECT="."))
        self.assertEqual(result.outcome, "PROVED", result.checks)
        self.assertTrue(roots)
        self.assertTrue(all(not root.exists() for root in roots))

    def test_python_arithmetic_does_not_select_an_ambient_backend(self):
        spec = c2()
        spec["F"]["x|x|x|x|1|1"] = {"rat": [-1, 1]}
        spec["R"]["x|x|1"] = dict(coeffs=[1, 0, 1],
            root_order="real_imag_lex_exact@v1", root_index=2)
        with mock.patch.object(CATEGORY.SCALAR.NF, "_qqbar_is_zero",
                side_effect=AssertionError("ambient Sage was selected")) as sage:
            result = direct(spec)
            self.assertEqual(result.outcome, "PROVED", result.checks)
            sage.assert_not_called()
        name = "prototype/autotqft/backends/exact_algebraic.py"
        original = Path.read_bytes
        def forbid_ambient_backend(path, *args, **kwargs):
            raw = original(path, *args, **kwargs)
            if path == EXECUTION._REPO / name:
                raw = raw.replace(b"def _qqbar_is_zero(x):\n",
                    b'def _qqbar_is_zero(x):\n    raise AssertionError("ambient Sage was selected")\n', 1)
            return raw
        with mock.patch.object(Path, "read_bytes", forbid_ambient_backend):
            record = check(spec)
        self.assertEqual(record.outcome, "PROVED", record.body["checks"])
        self.assertEqual(record.body["runtime"]["backend"], "python")

    def test_native_transport_failures_keep_selected_source(self):
        spec = matrix_c2()
        environment = dict(JULIA_BIN="unlaunched-julia", JULIA_VERIFY_PROJECT=".")
        failures = (
            subprocess.CompletedProcess([], 7, b"", b"abrupt native exit"),
            subprocess.CompletedProcess([], -9, b"", b""),
            subprocess.CompletedProcess([], 23, b"", b"last stage: \xff"),
            subprocess.CompletedProcess([], 0, b"not JSON", b""),
            subprocess.CompletedProcess([], 0, b'{"runtime":null}', b""),
            OSError("native launch failed"),
            subprocess.TimeoutExpired("native", 1),
        )
        for conditional, failure in ((conditional, failure)
                for conditional in (False, True) for failure in failures):
            roots = []
            def fail_capture(*args, **kwargs):
                roots.append(Path(kwargs["repo"]))
                self.assertTrue((roots[-1] / "prototype/jl/category_verify.jl").is_file())
                if isinstance(failure, Exception):
                    raise failure
                return failure
            with self.subTest(conditional=conditional, failure=repr(failure)), mock.patch.object(
                    EXECUTION.PROCESS, "capture_process", fail_capture):
                result = direct(spec, environment=environment,
                    fusion_input=JSON.canonical_bytes(matrix_c2(braided=False)) if conditional else None)
            self.assertEqual(result.outcome, "UNRESOLVED", result.checks)
            self.assertEqual(result.scope, "R-on-NF" if conditional else "NFR")
            self.assertEqual(result.checks[-1]["stage"], "braiding" if conditional else "fusion")
            self.assertEqual(result.runtime, {}, "unobserved runtime was invented")
            if isinstance(failure, subprocess.CompletedProcess) and failure.returncode:
                self.assertIn(f"returncode={failure.returncode}", result.checks[-1]["detail"])
                self.assertIn(failure.stderr.decode("utf-8", errors="replace"), result.checks[-1]["detail"])
            self.assertEqual(result.native_sources, EXECUTION._sources(
                EXECUTION._REPO, EXECUTION._NATIVE_SOURCES))
            self.assertTrue(roots)
            self.assertTrue(all(not root.exists() for root in roots))

    def test_optional_parse_annotations_do_not_gate_mathematics(self):
        spec = c2()
        del spec["unrecognised"], spec["multiplicity_free"]
        before = copy.deepcopy(spec)
        self.assertEqual(direct(spec).outcome, "PROVED")
        self.assertEqual(check(spec).outcome, "PROVED")
        self.assertEqual(spec, before, "intake synthesized parser annotations")
        spec["N"][-1][-1] = 2
        self.assertEqual(direct(spec).outcome, "INPUT_INVALID")

    def test_description_unicode_does_not_gate_mathematics_or_parent_binding(self):
        parent = check(c2(braided=False), braided=False)
        for name in ("caf\u00e9", "cafe\u0301"):
            with self.subTest(name=name):
                spec = dict(c2(), cat=name, ring=name)
                self.assertEqual(direct(spec).outcome, "PROVED")
                for options in ({}, {"fusion_parent": parent}):
                    record = check(spec, **options)
                    self.assertEqual(record.outcome, "PROVED", record.body["checks"])
                    self.assertEqual(record.input_bytes, input_bytes(spec))
                    self.assertEqual(RECORD.CategoryRecord.load(record.raw).raw, record.raw)
                spec["F"]["x|x|x|x|1|1"] = {"rat": [2, 1]}
                self.assertEqual(check(spec).outcome, "DISPROVED")

    def test_mathematical_labels_are_preserved_not_unicode_normalized(self):
        spec = c2()
        labels = {"1": "\u00e9", "x": "e\u0301"}
        spec.update(labels=list(labels.values()), unit=labels["1"],
            N=[[*(labels[label] for label in row[:3]), row[3]] for row in spec["N"]])
        for field in ("F", "R"):
            spec[field] = {"|".join(labels[label] for label in key.split("|")): value
                           for key, value in spec[field].items()}
        record = check(spec)
        self.assertEqual(record.outcome, "PROVED", record.body["checks"])
        self.assertEqual(record.input_bytes, input_bytes(spec))
        # A different coordinate labelling is not silently treated as the same NF.
        changed = dict(spec, unit=labels["x"])
        result = CATEGORY.verify(input_bytes(changed), braided=True,
            fusion_input=input_bytes(dict(spec, R={})))
        self.assertNotEqual(result.outcome, "PROVED")

    def test_native_result_text_does_not_discard_completed_predicates(self):
        diagnostic = "native diagnostic: e\u0301"
        native = dict(runtime={"backend": "julia", "version": "e\u0301"},
            fusion=dict(outcome="PROVED", detail="fusion e\u0301"),
            braiding=dict(outcome="UNRESOLVED", detail=diagnostic))
        # JSON escaping must not make the decoder enforce Unicode normalization.
        process = subprocess.CompletedProcess([], 0, json.dumps(native).encode(), b"")
        with mock.patch.object(EXECUTION.PROCESS, "capture_process", return_value=process):
            result = direct(matrix_c2(),
                environment=dict(JULIA_BIN="unlaunched-julia", JULIA_VERIFY_PROJECT="."))
        self.assertEqual([(c["stage"], c["outcome"]) for c in result.checks],
            [("intake", "PROVED"), ("fusion", "PROVED"), ("braiding", "UNRESOLVED")])
        self.assertEqual(result.checks[-1]["detail"], diagnostic)
        self.assertEqual(result.runtime, native["runtime"])

    def test_input_json_still_rejects_ambiguous_or_inexact_values(self):
        for raw in (b'{"F":{},"F":{}}', b'{"N":[["1","1","1",1.0]]}',
                    b'{"F":{"a":{"rat":[NaN,1]}}}', b'{"N":Infinity}',
                    b'{"N":-Infinity}', b'\xff', b'{'):
            with self.subTest(raw=raw):
                self.assertEqual(CATEGORY.verify(raw, braided=True).outcome, "INPUT_INVALID")
                record = EXECUTION.verify_record(raw, braided=True)
                self.assertEqual(record.outcome, "INPUT_INVALID")
                self.assertEqual(RECORD.CategoryRecord.load(record.raw).input_bytes, raw)

    def test_intake_algebra_failures_are_not_invalid_input(self):
        spec = c2()
        spec["F"]["x|x|x|x|1|1"] = {"rat": [-1, 1]}
        spec["R"]["x|x|1"] = dict(coeffs=[1, 0, 1],
            root_order="real_imag_lex_exact@v1", root_index=2)
        self.assertEqual(direct(spec).outcome, "PROVED")
        for error in (ValueError("algebra unavailable"), OSError("backend unavailable"),
                CATEGORY.CONTRACT.EXACT.ProductExactAlgebraicOperationalUnavailable("exact operation failed")):
            with self.subTest(error=type(error).__name__), mock.patch.object(
                    CATEGORY.CONTRACT.EXACT, "_irreducible_literal_polynomial", side_effect=error):
                result = direct(spec)
                self.assertEqual(result.outcome, "UNRESOLVED")
                self.assertEqual(result.checks[-1]["stage"], "intake")

    def test_only_the_input_boundary_classifies_validation_exceptions(self):
        with mock.patch.object(CATEGORY.SCALAR, "check_fusion_data",
                side_effect=CATEGORY.jsonschema.ValidationError("internal schema failure")):
            self.assertEqual(direct(c2()).outcome, "UNRESOLVED")
        with mock.patch.object(CATEGORY.CONTRACT, "same_fusion_coordinates",
                side_effect=ValueError("unexpected binding algebra failure")):
            result = direct(c2(), fusion_input=JSON.canonical_bytes(c2(braided=False)))
            self.assertEqual(result.outcome, "UNRESOLVED")
            self.assertEqual(result.checks[-1]["stage"], "fusion_binding")

    def test_data_are_validated_once_per_subject(self):
        with mock.patch.object(CATEGORY.CONTRACT, "validate_complete_spec_v3",
                wraps=CATEGORY.CONTRACT.validate_complete_spec_v3) as validate:
            self.assertEqual(direct(c2()).outcome, "PROVED")
            self.assertEqual(validate.call_count, 1)
            validate.reset_mock()
            result = direct(c2(), fusion_input=JSON.canonical_bytes(c2(braided=False)))
            self.assertEqual(result.outcome, "PROVED")
            self.assertEqual(result.scope, "R-on-NF")
            self.assertEqual(validate.call_count, 2)

    def test_direct_math_needs_neither_source_packaging_nor_record_creation(self):
        with mock.patch.object(Path, "read_bytes", side_effect=OSError("source unavailable")), \
                mock.patch.object(RECORD.CategoryRecord, "build", side_effect=AssertionError("storage called")):
            self.assertEqual(direct(c2()).outcome, "PROVED")
            with self.assertRaises(OSError):
                check(c2())

    def test_frozen_source_is_the_source_actually_executed(self):
        name = "prototype/autotqft/verification/scalar.py"
        original = Path.read_bytes
        needle = b"def check_fusion_data(labels, unit, dual, coefficients, f_symbols):\n"
        diagnostic = "frozen-source-sentinel: e\u0301 \udcff"
        replacement = needle + ('    raise RuntimeError(%s)\n' % ascii(diagnostic)).encode()
        def changed_source(path, *args, **kwargs):
            raw = original(path, *args, **kwargs)
            if path == EXECUTION._REPO / name:
                self.assertEqual(raw.count(needle), 1)
                return raw.replace(needle, replacement, 1)
            return raw
        with mock.patch.object(Path, "read_bytes", changed_source):
            self.assertEqual(direct(c2()).outcome, "PROVED")
            record = check(c2())
        self.assertEqual(record.outcome, "UNRESOLVED")
        self.assertEqual(record.body["checks"][-1]["detail"], diagnostic)
        self.assertIn(replacement, record.sources[name])
        with tempfile.TemporaryDirectory(prefix="autotqft-diagnostic-record-") as root:
            path = Path(root) / "nonresult.json"
            RECORD.retain(record, path)
            self.assertEqual(RECORD.reopen(path).body["checks"][-1]["detail"], diagnostic)
        modified = json.loads(record.raw)
        modified["body"]["checks"][-1]["detail"] = diagnostic.replace("e\u0301", "\u00e9")
        with self.assertRaisesRegex(ValueError, "original binding"):
            RECORD.CategoryRecord.load(json.dumps(modified).encode())

    def test_source_is_opaque_bytes_not_canonical_mathematical_text(self):
        name = "prototype/autotqft/verification/scalar.py"
        original = Path.read_bytes
        prefix = "# e\u0301\n".encode("utf-8")
        def non_normalized_comment(path, *args, **kwargs):
            raw = original(path, *args, **kwargs)
            return prefix + raw if path == EXECUTION._REPO / name else raw
        with mock.patch.object(Path, "read_bytes", non_normalized_comment):
            record = check(c2())
        self.assertEqual(record.outcome, "PROVED")
        self.assertEqual(record.sources[name], prefix + original(EXECUTION._REPO / name))
        self.assertEqual(RECORD.CategoryRecord.load(record.raw).sources, record.sources)

    def test_record_access_and_retention_do_not_repeat_validation(self):
        parent = check(c2(braided=False), braided=False)
        child = check(c2(), fusion_parent=parent)
        self.assertIsNone(child.body["sources"], "same implementation stored twice")
        self.assertEqual(child.sources, parent.sources)
        address = RECORD.reference(child)
        with tempfile.TemporaryDirectory(prefix="autotqft-record-access-") as root:
            with mock.patch.object(JSON, "loads_source_json", side_effect=AssertionError("reparsed")), \
                    mock.patch.object(RECORD.hashlib, "sha256", side_effect=AssertionError("rehashed")):
                for _ in range(10):
                    self.assertEqual(child.outcome, "PROVED")
                    self.assertEqual(child.scope, "NFR")
                    self.assertEqual(child.input_bytes, JSON.canonical_bytes(c2()))
                    self.assertEqual(RECORD.reference(child), address)
                self.assertIs(RECORD.retain(child, Path(root) / "proof.json"), child)
                self.assertEqual((Path(root) / "proof.json.id").read_text(), address["artifact_id"])
            self.assertEqual(RECORD.reopen(Path(root) / "proof.json").raw, child.raw)
        address["artifact_id"] = "changed external copy"
        self.assertNotEqual(RECORD.reference(child), address)
        copy_of_body = child.body
        copy_of_body["checks"][-1]["outcome"] = "DISPROVED"
        self.assertEqual(child.outcome, "PROVED")

    def test_record_deadline_bounds_input_algebra_too(self):
        original = Path.read_bytes
        name = "prototype/autotqft/evidence/category_contract.py"
        needle = b"def validate_complete_spec_v3(doc, *, braided):\n"
        def stalled_input(path, *args, **kwargs):
            raw = original(path, *args, **kwargs)
            return raw.replace(needle, needle + b"    import time; time.sleep(10)\n", 1) if path == EXECUTION._REPO / name else raw
        for new_session in (True, False):
            started = time.monotonic()
            with self.subTest(new_session=new_session), mock.patch.object(Path, "read_bytes", stalled_input), \
                    self.assertRaises((TimeoutError, subprocess.TimeoutExpired)):
                check(c2(), deadline=started + 0.7, new_session=new_session)
            self.assertLess(time.monotonic() - started, 4)

    @unittest.skipUnless(os.name == "posix", "POSIX process-group lifecycle")
    def test_record_deadline_cleans_nested_native_process_and_staging(self):
        events, roots = [], []
        capture = EXECUTION.PROCESS.capture_process
        def observed_capture(*args, **kwargs):
            roots.append(Path(kwargs["repo"]))
            return capture(*args, **kwargs)
        with tempfile.TemporaryDirectory(prefix="autotqft-stalled-backend-") as root:
            executable = Path(root) / "native"
            RECORD.FILES.write_bytes_new(executable, (
                "#!" + sys.executable + "\nimport os,sys,time\n"
                "print(os.getpid(),file=sys.stderr,flush=True)\ntime.sleep(10)\n").encode())
            executable.chmod(0o700)
            with mock.patch.object(EXECUTION.PROCESS, "capture_process", observed_capture), \
                    self.assertRaises((TimeoutError, subprocess.TimeoutExpired)):
                check(matrix_c2(), environment=dict(os.environ,
                    JULIA_BIN=str(executable), JULIA_VERIFY_PROJECT="."),
                    deadline=time.monotonic() + 1.2, progress=events.append)
        pids = [int(line) for line in events if line.strip().isdigit()]
        self.assertEqual(len(pids), 1, events)
        self.assertTrue(roots)
        self.assertTrue(all(not root.exists() for root in roots), "transient execution tree leaked")
        state = subprocess.run(["ps", "-o", "stat=", "-p", str(pids[0])], capture_output=True, text=True).stdout.strip()
        if state and not state.startswith("Z"):
            os.kill(pids[0], 9)  # Dispose only this test's leaked child before failing.
            self.fail("nested native process outlived its owner deadline: " + state)

    def test_full_nf_and_nfr_without_legacy_envelopes(self):
        with mock.patch.object(CATEGORY.SCALAR, "check", side_effect=AssertionError("old envelope")), \
                mock.patch.object(CATEGORY.SCALAR, "selected_presentation", side_effect=AssertionError("old intake")), \
                mock.patch.object(subprocess, "Popen", side_effect=AssertionError("unused native backend")):
            for braided in (False, True):
                result = direct(c2(braided=braided), braided=braided)
                self.assertEqual(result.outcome, "PROVED", result.checks)
                self.assertEqual(result.scope, "NFR" if braided else "NF")
                self.assertEqual(result.runtime["backend"], "python")
                self.assertFalse(result.native_sources)

    def test_semantic_encoding_variants(self):
        spec = c2()
        spec.update(ring="untrusted description", cat="no scientific role")
        spec["N"].reverse()
        spec["N"].append(["1", "1", "x", 0])
        spec["F"]["1|x|x|1|x|1"] = {"rat": [1, 1]}
        spec["R"]["1|x|x"] = {"rat": [1, 1]}
        with mock.patch.dict(os.environ, {"KB_DIR": "/unrelated", "ANYONWIKI_DIR": "/unrelated"}):
            self.assertEqual(check(spec).outcome, "PROVED")
        spec["F"]["1|x|x|1|x|1"] = {"rat": [2, 1]}
        self.assertEqual(check(spec).outcome, "INPUT_INVALID")
        spec["F"]["1|x|x|1|x|1"] = {"rat": [1, 1]}
        spec["R"]["1|x|x"] = {"rat": [2, 1]}
        self.assertEqual(check(spec).outcome, "INPUT_INVALID")

    def test_adverse_and_incomplete_are_distinct(self):
        spec = c2()
        spec["F"]["x|x|x|x|1|1"] = {"rat": [2, 1]}
        self.assertEqual(check(spec).outcome, "DISPROVED")
        spec["F"] = {}
        self.assertEqual(check(spec).outcome, "INPUT_INCOMPLETE")
        spec = c2()
        spec["N"].append(spec["N"][0])
        self.assertEqual(check(spec).outcome, "INPUT_INVALID")
        self.assertEqual(CATEGORY.verify(b"invalid", braided=True).outcome, "INPUT_INVALID")

    def test_operational_failures_are_nonresults(self):
        for target in ("check_fusion_data", "check_braiding_data"):
            with self.subTest(target=target), mock.patch.object(CATEGORY.SCALAR, target, side_effect=OSError("unavailable")):
                result = direct(c2())
                self.assertEqual(result.outcome, "UNRESOLVED")
                self.assertEqual(result.checks[-1]["stage"], "fusion" if target == "check_fusion_data" else "braiding")

    def test_malformed_kernel_returns_are_nonresults(self):
        for target in ("check_fusion_data", "check_braiding_data"):
            for value in (None, {}, {"outcome": "SUCCESS", "detail": "not a predicate"}):
                with self.subTest(target=target, value=value), mock.patch.object(CATEGORY.SCALAR, target, return_value=value):
                    self.assertEqual(direct(c2()).outcome, "UNRESOLVED")

    def test_unused_native_sources_are_not_read(self):
        original = Path.read_bytes
        def read(path, *args, **kwargs):
            if "/jl/" in str(path):
                raise FileNotFoundError("native source intentionally unavailable")
            return original(path, *args, **kwargs)
        with mock.patch.object(Path, "read_bytes", read):
            self.assertEqual(check(c2()).outcome, "PROVED")

    def test_retention_and_original_binding(self):
        record = check(c2())
        with tempfile.TemporaryDirectory(prefix="autotqft-category-test-") as root:
            path = Path(root) / "proof.json"
            self.assertEqual(RECORD.retain(record, path).raw, record.raw)
            with self.assertRaises(FileExistsError):
                RECORD.retain(record, path)
            modified = json.loads(record.raw)
            modified["body"]["checks"][-1]["detail"] = "changed original proof"
            with self.assertRaisesRegex(ValueError, "original binding"):
                RECORD.CategoryRecord.load(json.dumps(modified).encode())

    def test_record_transport_is_not_a_canonical_identity_contract(self):
        original = check(c2())
        record = RECORD.CategoryRecord.build(raw=original.input_bytes, braided=True,
            checks=original.body["checks"], sources=original.sources,
            runtime=dict(original.body["runtime"], note="e\u0301", elapsed_seconds=0.125))
        self.assertEqual(RECORD.CategoryRecord.load(record.raw).body, record.body)
        formatted = json.dumps(json.loads(record.raw), indent=2).encode()
        self.assertEqual(RECORD.CategoryRecord.load(formatted).raw, formatted)
        self.assertEqual(RECORD.CategoryRecord.load(formatted).body, record.body)
        for raw in (b'{"body":{},' + record.raw[1:], b'{"body":NaN,"sha256":""}',
                    b'{"body":Infinity,"sha256":""}', b'\xff'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                RECORD.CategoryRecord.load(raw)
        with self.assertRaises(ValueError):
            RECORD.CategoryRecord.build(raw=original.input_bytes, braided=True,
                checks=original.body["checks"], sources=original.sources,
                runtime=dict(backend="python", elapsed_seconds=float("inf")))

    def test_record_build_serializes_complete_body_once_with_identical_bytes(self):
        parent = check(c2(braided=False), braided=False)
        for conditional in (False, True):
            raw = input_bytes(c2())
            checked = CATEGORY.verify(raw, braided=True,
                                      fusion_input=parent.input_bytes if conditional else None)
            serialize = RECORD._record_bytes
            with mock.patch.object(RECORD, "_record_bytes", wraps=serialize) as encode:
                record = RECORD.CategoryRecord.build(raw=raw, braided=True,
                    checks=checked.checks, runtime=dict(checked.runtime, note="e\u0301", elapsed=0.125),
                    sources=parent.sources, fusion_parent=parent if conditional else None)
            self.assertEqual(encode.call_count, 1, "complete scientific body was serialized twice")
            body = record.body
            expected = serialize(dict(body=body,
                sha256=RECORD.hashlib.sha256(serialize(body)).hexdigest()))
            self.assertEqual(record.raw, expected)
            self.assertEqual(RECORD.CategoryRecord.load(record.raw).body, body)

    def test_record_payloads_decode_once_and_build_never_decodes(self):
        from autotqft.evidence import category as PRODUCTS
        original = check(c2())
        options = dict(raw=original.input_bytes, braided=True, checks=original.body["checks"],
                       runtime=original.body["runtime"], sources=original.sources)
        # This is a storage/nonresult witness control, not a positive assertion
        # that an arbitrary witness proves mathematics.
        for witnesses in ({}, {"splitting_basis": b'{}', "coefficient_coordinates": b'{"x":1}'}):
            checks = original.body["checks"] if not witnesses else [
                dict(stage="intake", outcome="UNRESOLVED", detail="Storage fixture; witness not verified.")]
            with mock.patch.object(RECORD.base64, "b64decode", side_effect=AssertionError("build decoded its own bytes")):
                record = RECORD.CategoryRecord.build(**dict(options, checks=checks), witnesses=witnesses)
                self.assertEqual(record.input_bytes, original.input_bytes)
                self.assertEqual(record.witnesses, witnesses)
            decode = RECORD.base64.b64decode
            with mock.patch.object(RECORD.base64, "b64decode", wraps=decode) as decoding:
                loaded = RECORD.CategoryRecord.load(record.raw)
                for _ in range(3):
                    self.assertEqual(loaded.input_bytes, options["raw"])
                    self.assertEqual(loaded.witnesses, witnesses)
                    self.assertEqual(RECORD.input_reference(loaded), RECORD.input_reference(record))
                    self.assertEqual(loaded.checks, checks)
                self.assertEqual(decoding.call_count, 1 + len(witnesses) + len(original.sources))
            copy_of_witnesses = loaded.witnesses
            copy_of_witnesses.clear()
            self.assertEqual(loaded.witnesses, witnesses)
            copy_of_checks = loaded.checks
            copy_of_checks[-1]["outcome"] = "DISPROVED"
            self.assertEqual(loaded.outcome, checks[-1]["outcome"])
            self.assertEqual(loaded.body, json.loads(record.raw)["body"])
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(original, root / RECORD.FILE)
            with mock.patch.object(RECORD.base64, "b64decode", wraps=decode) as decoding:
                inspected = PRODUCTS.read(root, include_construction=False)
            self.assertEqual(decoding.call_count, 1 + len(original.sources))
            self.assertEqual(inspected["complete_spec_raw"], original.input_bytes)

    def test_payload_decode_rejects_bad_encoding_after_valid_envelope_binding(self):
        record = check(c2())
        for field in ("input", "witnesses", "sources"):
            body = record.body
            body[field] = "!not-base64!" if field == "input" else {
                "splitting_basis" if field == "witnesses" else "verifier.py": "!not-base64!"}
            document = dict(body=body, sha256=RECORD.hashlib.sha256(RECORD._record_bytes(body)).hexdigest())
            with self.subTest(field=field), self.assertRaises(ValueError):
                RECORD.CategoryRecord.load(RECORD._record_bytes(document))

    def test_optional_routing_hint_never_conditions_original_retention(self):
        record = check(c2())
        write = RECORD.FILES.write_bytes_new

        def unavailable(path, raw):
            if path.name == "hint":
                raise OSError("routing hint unavailable")
            return write(path, raw)

        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary)/RECORD.FILE
            with mock.patch.object(RECORD.FILES, "write_bytes_new", unavailable):
                self.assertIs(RECORD.retain(record, path), record)
            self.assertEqual(list(path.parent.iterdir()), [path])
            self.assertEqual(RECORD.reopen(path).raw, record.raw)

    def test_interrupted_retention_publishes_no_partial_record(self):
        record = check(c2())
        writer = RECORD.FILES.write_bytes_new
        def interrupted(path, raw):
            writer(path, raw[:7])
            raise OSError("interrupted evidence write")
        with tempfile.TemporaryDirectory(prefix="autotqft-record-write-") as root:
            target = Path(root) / "proof.json"
            with mock.patch.object(RECORD.FILES, "write_bytes_new", interrupted), self.assertRaises(OSError):
                RECORD.retain(record, target)
            self.assertEqual(list(Path(root).iterdir()), [])
            RECORD.retain(record, target)
            self.assertEqual(RECORD.reopen(target).raw, record.raw)

    def test_partial_trace_cannot_be_a_complete_proof(self):
        record = check(c2())
        with self.assertRaisesRegex(ValueError, "partial verification"):
            RECORD.CategoryRecord.build(raw=record.input_bytes, braided=True,
                checks=record.body["checks"][:-1], sources=record.sources, runtime=record.body["runtime"])

    def test_proved_nf_plus_r_does_not_repeat_pentagons(self):
        parent = check(c2(braided=False), braided=False)
        child = c2()
        child["N"].reverse()
        child["N"].append(["1", "1", "x", 0])
        child["F"]["1|x|x|1|x|1"] = {"rat": [1, 1]}
        with mock.patch.object(CATEGORY.SCALAR, "check_fusion_data", side_effect=AssertionError("pentagons repeated")), \
                mock.patch.object(subprocess, "Popen", side_effect=AssertionError("unused native backend")):
            result = direct(child, fusion_input=parent.input_bytes)
        self.assertEqual(result.outcome, "PROVED", result.checks)
        self.assertEqual(result.scope, "R-on-NF")
        record = check(child, fusion_parent=parent)
        self.assertEqual(record.body["fusion_parent"].encode(), parent.raw)
        self.assertEqual(record.body["checks"][1]["stage"], "fusion_binding")
        child["F"]["1|x|x|1|x|1"] = {"rat": [0, 1]}
        self.assertEqual(check(child, fusion_parent=parent).outcome, "INPUT_INVALID")
        child = c2()
        child["F"]["x|x|x|x|1|1"] = {"rat": [-1, 1]}
        self.assertEqual(check(child, fusion_parent=parent).outcome, "INPUT_INVALID")
        child = c2()
        child["R"]["x|x|1"] = {"rat": [0, 1]}
        self.assertEqual(check(child, fusion_parent=parent).outcome, "DISPROVED")

    def test_parent_evidence_is_required_and_immutable(self):
        parent = check(c2(braided=False), braided=False)
        child = check(c2(), fusion_parent=parent)
        original = child.body
        bad_parent = json.loads(parent.raw)
        bad_parent["body"]["checks"][-1]["detail"] = "changed parent"
        class ChangedParent:
            raw = json.dumps(bad_parent).encode()
        with self.assertRaisesRegex(ValueError, "original binding"):
            RECORD.CategoryRecord.load(ChangedParent.raw)
        with self.assertRaises(ValueError):
            check(c2(), fusion_parent=ChangedParent())
        with self.assertRaises(ValueError):
            RECORD.CategoryRecord.build(raw=child.input_bytes, braided=True,
                checks=original["checks"], runtime=original["runtime"], sources=child.sources)
        with self.assertRaises(ValueError):
            check(c2(), fusion_parent=check(c2()))

    def test_fresh_producer_and_cold_reader_without_old_control(self):
        self.exercise_independent_products(dict(c2(), cat="e\u0301", ring="e\u0301"))

    def exercise_independent_products(self, spec):
        program = r'''
import importlib.abc, json, sys
from pathlib import Path
blocked = ("autotqft.search", "autotqft.dshworker", "autotqft.realization",
           "autotqft.completion", "autotqft.verification.closed_object",
           "autotqft.verification.local_batch", "autotqft.verification.receipt",
           "autotqft.evidence.finite_symmetry", "autotqft.backends.confined")
if sys.argv[1] == "read":
    blocked += ("autotqft.verification", "autotqft.backends")
class Isolated(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if any(fullname == p or fullname.startswith(p + ".") for p in blocked):
            raise AssertionError("forbidden dependency " + fullname)
sys.meta_path.insert(0, Isolated())
from autotqft.evidence import category_record as record
if sys.argv[1] == "produce":
    from autotqft.backends.category_execution import verify_record as verify
    result = verify(Path(sys.argv[2]).read_bytes(), braided=True)
    assert result.outcome == "PROVED", result.body["checks"]
    record.retain(result, sys.argv[3])
elif sys.argv[1] == "produce-child":
    from autotqft.backends.category_execution import verify_record as verify
    original = Path(sys.argv[2]).read_bytes()
    spec = json.loads(original)
    spec["R"] = {}
    parent = verify(json.dumps(spec).encode(), braided=False)
    result = verify(original, braided=True, fusion_parent=parent)
    assert result.outcome == "PROVED", result.body["checks"]
    record.retain(result, sys.argv[3])
else:
    import subprocess
    def forbidden(*args, **kwargs):
        raise AssertionError("cold reader started a process")
    subprocess.Popen = forbidden
    result = record.reopen(sys.argv[3])
    assert result.outcome == "PROVED"
assert result.input_bytes == Path(sys.argv[2]).read_bytes()
'''
        with tempfile.TemporaryDirectory(prefix="autotqft-category-isolation-") as root:
            input_path, proof_path = Path(root) / "input.json", Path(root) / "proof.json"
            RECORD.FILES.write_bytes_new(input_path, input_bytes(spec))
            for produce in ("produce", "produce-child"):
                selected = proof_path.with_name(produce + ".json")
                for phase in (produce, "read"):
                    result = subprocess.run([sys.executable, "-B", "-c", program, phase,
                        str(input_path), str(selected)], env=os.environ, capture_output=True, text=True, timeout=120)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class CategoryCommandTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="category-command-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.input = self.root / "input.json"
        self.input.write_bytes(input_bytes(c2()))

    def invoke(self, *arguments, environment=None):
        program = '''import importlib.abc, runpy, sys
excluded = ("autotqft.search", "autotqft.dsh", "autotqft.realization", "autotqft.completion",
    "autotqft.verification.closed_object", "autotqft.verification.local_batch",
    "autotqft.verification.receipt", "autotqft.evidence.finite_symmetry", "autotqft.backends.confined")
if sys.argv[1] == "reopen":
    excluded += ("autotqft.verification", "autotqft.backends")
    import subprocess
    def forbidden(*args, **kwargs):
        raise AssertionError("record reader started a process")
    subprocess.Popen = forbidden
class Exclude(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(excluded):
            raise AssertionError("Excluded dependency: " + fullname)
sys.meta_path.insert(0, Exclude())
runpy.run_module("autotqft.evidence.category", run_name="__main__")
'''
        return subprocess.run([sys.executable, "-B", "-c", program, *map(str, arguments)],
            cwd=self.root, env={**(os.environ if environment is None else environment),
                "PYTHONPATH": str(EXECUTION._REPO / "prototype"), "PYTHONDONTWRITEBYTECODE": "1"},
            capture_output=True, text=True, timeout=30)

    def test_complete_original_nf_parent_nfr_and_cold_read(self):
        original = self.input.read_bytes()
        parent, child = self.root / "nf", self.root / "nfr"
        for scope, target, options in (("NF", parent, ()),
                ("NFR", child, ("--fusion-parent", parent))):
            submitted = input_bytes(c2(braided=False)) if scope == "NF" else original
            self.input.write_bytes(submitted)
            result = self.invoke("verify", self.input, target, "--scope", scope, *options)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual({p.name for p in target.iterdir()}, {RECORD.FILE, RECORD.FILE + ".id"})
            raw = (target / RECORD.FILE).read_bytes()
            record = RECORD.CategoryRecord.load(raw)
            summary = dict(category_record=RECORD.FILE, verification_outcome="PROVED",
                           scope=scope, checks=record.checks)
            self.assertEqual(json.loads(result.stdout), summary)
            self.assertEqual(record.input_bytes, submitted)
            if scope == "NFR":
                self.assertEqual(record.fusion_parent.raw, (parent / RECORD.FILE).read_bytes())
                self.assertEqual([c["stage"] for c in record.body["checks"]],
                                 ["intake", "fusion_binding", "braiding"])
            reopened = self.invoke("reopen", target)
            self.assertEqual(reopened.returncode, 0, reopened.stderr)
            self.assertEqual(json.loads(reopened.stdout), summary)
            self.assertFalse(reopened.stderr)
            self.assertEqual((target / RECORD.FILE).read_bytes(), raw)
        self.assertEqual(self.input.read_bytes(), original)

    def test_explicit_nf_scope_does_not_silently_drop_supplied_r(self):
        target = self.root / "scope-mismatch"
        result = self.invoke("verify", self.input, target, "--scope", "NF")
        self.assertEqual(result.returncode, 2, result.stderr)
        record = RECORD.reopen(target / RECORD.FILE)
        self.assertEqual(record.outcome, "INPUT_INVALID")
        self.assertEqual(record.input_bytes, self.input.read_bytes())
        self.assertIn("must not supply R", record.body["checks"][-1]["detail"])

    def test_nonpositive_records_keep_original_input_and_scientific_outcome(self):
        broken = c2()
        broken["F"]["x|x|x|x|1|1"] = {"rat": [0, 1]}
        for raw, expected in ((input_bytes(broken), "DISPROVED"),
                              (b"not JSON", "INPUT_INVALID"),
                              (input_bytes(dict(c2(), F={})), "INPUT_INCOMPLETE")):
            with self.subTest(expected=expected):
                self.input.write_bytes(raw)
                target = self.root / expected
                result = self.invoke("verify", self.input, target, "--scope", "NFR")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(json.loads(result.stdout)["verification_outcome"], expected)
                record = RECORD.reopen(target / RECORD.FILE)
                self.assertEqual(record.input_bytes, raw)
                self.assertEqual(json.loads(result.stdout)["checks"], record.checks)
                reopened = self.invoke("reopen", target)
                self.assertEqual(reopened.returncode, 2, reopened.stderr)
                self.assertEqual(reopened.stdout, result.stdout)

    def test_unavailable_native_is_not_a_category_refutation(self):
        self.input.write_bytes(input_bytes(matrix_c2()))
        target = self.root / "missing-runtime"
        result = self.invoke("verify", self.input, target, "--scope", "NFR", environment={})
        self.assertEqual(result.returncode, 2, result.stderr)
        record = RECORD.reopen(target / RECORD.FILE)
        self.assertEqual(record.outcome, "UNRESOLVED")
        self.assertEqual(json.loads(result.stdout)["checks"], record.checks)

    def test_input_diagnostics_preserve_escaped_labels_in_verify_and_reopen(self):
        for index, label in enumerate(("\udcff", "e\u0301\ud800")):
            with self.subTest(label=ascii(label)):
                spec = c2(label=label)
                spec["F"]["|".join(("1", label, label, "1", label, "1"))] = {"rat": [2, 1]}
                raw = JSON.source_bytes(spec)
                self.input.write_bytes(raw)
                target = self.root / ("escaped-label-%d" % index)
                result = self.invoke("verify", self.input, target, "--scope", "NFR")
                self.assertEqual(result.returncode, 2, result.stderr)
                record = RECORD.reopen(target / RECORD.FILE)
                self.assertEqual(record.outcome, "INPUT_INVALID")
                self.assertIn(label, record.checks[-1]["detail"])
                self.assertEqual(record.input_bytes, raw)
                self.assertTrue(result.stdout.isascii())
                self.assertEqual(json.loads(result.stdout)["checks"], record.checks)
                original = (target / RECORD.FILE).read_bytes()
                reopened = self.invoke("reopen", target)
                self.assertEqual(reopened.returncode, 2, reopened.stderr)
                self.assertEqual(reopened.stdout, result.stdout)
                self.assertEqual((target / RECORD.FILE).read_bytes(), original)

    def test_retained_nonresult_diagnostics_reopen_as_ordinary_json(self):
        diagnostic = 'backend text: e\u0301 \udcff \ud800 "quoted"\nnext line'
        record = RECORD.CategoryRecord.build(raw=b"{}", braided=False,
            checks=[dict(stage="intake", outcome="UNRESOLVED", detail=diagnostic)],
            runtime={}, sources={})
        target = self.root / "escaped-nonresult"
        target.mkdir()
        RECORD.retain(record, target / RECORD.FILE)
        original = (target / RECORD.FILE).read_bytes()
        reopened = self.invoke("reopen", target, environment={})
        self.assertEqual(reopened.returncode, 2, reopened.stderr)
        summary = json.loads(reopened.stdout)
        self.assertEqual(summary["verification_outcome"], "UNRESOLVED")
        self.assertEqual(summary["checks"], record.checks)
        self.assertTrue(reopened.stdout.isascii())
        self.assertEqual((target / RECORD.FILE).read_bytes(), original)

    def test_supplied_witness_files_are_original_proposals_not_authority(self):
        witnesses = {}
        options = []
        for name in ("splitting_basis", "coefficient_coordinates", "near_group_source"):
            raw = ('{"proposed":"' + name + ' e\u0301"}').encode()
            path = self.root / (name + ".json")
            path.write_bytes(raw)
            witnesses[name] = raw
            options += ["--" + name.replace("_", "-"), path]
        target = self.root / "unsupported"
        result = self.invoke("verify", self.input, target, "--scope", "NFR", *options)
        self.assertEqual(result.returncode, 2, result.stderr)
        record = RECORD.reopen(target / RECORD.FILE)
        self.assertEqual(record.outcome, "UNSUPPORTED")
        self.assertEqual(record.witnesses, witnesses)
        self.assertEqual(json.loads(result.stdout)["checks"], record.checks)

    def test_returned_diagnostics_support_revision_without_an_extra_proof_read(self):
        wrong = c2()
        wrong["R"]["x|x|1"] = {"rat": [2, 1]}
        self.input.write_bytes(input_bytes(wrong))
        rejected = self.root / "wrong-r"
        response = self.invoke("verify", self.input, rejected, "--scope", "NFR")
        self.assertEqual(response.returncode, 2, response.stderr)
        checks = json.loads(response.stdout)["checks"]
        self.assertEqual([row["stage"] for row in checks], ["intake", "fusion", "braiding"])
        self.assertEqual([row["outcome"] for row in checks], ["PROVED", "PROVED", "DISPROVED"])
        self.assertTrue(checks[-1]["detail"])
        # This is a scripted known-case revision, not autonomous research or a
        # rule that the failing stage determines how to solve a new problem.
        before = (rejected / RECORD.FILE).read_bytes()
        self.input.write_bytes(input_bytes(c2()))
        accepted = self.invoke("verify", self.input, self.root / "correct-r", "--scope", "NFR")
        self.assertEqual(accepted.returncode, 0, accepted.stderr)
        self.assertTrue(all(row["outcome"] == "PROVED"
                            for row in json.loads(accepted.stdout)["checks"]))
        self.assertEqual((rejected / RECORD.FILE).read_bytes(), before)

    def test_cli_receives_checks_without_expanding_the_proof_or_reverifying(self):
        from autotqft.evidence import category as PRODUCT
        record = check(c2())
        target = self.root / "original"
        target.mkdir()
        RECORD.retain(record, target / RECORD.FILE)
        original = (target / RECORD.FILE).read_bytes()
        with mock.patch.object(RECORD.CategoryRecord, "body", new_callable=mock.PropertyMock,
                               side_effect=AssertionError("diagnostics expanded the proof")), \
                mock.patch.object(EXECUTION, "verify_record",
                                  side_effect=AssertionError("reader reran verification")), \
                redirect_stdout(StringIO()) as output:
            self.assertEqual(PRODUCT.main(["reopen", str(target)]), 0)
        self.assertEqual(json.loads(output.getvalue())["checks"], record.checks)
        self.assertEqual((target / RECORD.FILE).read_bytes(), original)

    def test_bad_options_and_existing_destination_never_enter_verification(self):
        from autotqft.evidence import category as PRODUCT
        target = self.root / "fresh"
        invalid = [(), ("--scope", "NF", "--fusion-parent", self.root)]
        invalid += [("--scope", "NFR", "--seconds", value) for value in ("0", "-1", "nan", "inf")]
        for options in invalid:
            with self.subTest(options=options), redirect_stderr(StringIO()), \
                    mock.patch.object(EXECUTION, "verify_record", side_effect=AssertionError("invalid CLI launched math")):
                with self.assertRaises(SystemExit) as result:
                    PRODUCT.main(list(map(str, ("verify", self.input, target, *options))))
                self.assertEqual(result.exception.code, 2)
                self.assertFalse(target.exists())
        target.mkdir()
        with mock.patch.object(EXECUTION, "verify_record", side_effect=AssertionError("occupied destination launched math")):
            with self.assertRaisesRegex(ValueError, "fresh path"):
                PRODUCT.main(["verify", str(self.input), str(target), "--scope", "NF"])
        self.assertEqual(list(target.iterdir()), [])

    def test_operational_exception_and_deadline_do_not_publish_a_false_result(self):
        from autotqft.evidence import category as PRODUCT
        target = self.root / "failed"
        before = time.monotonic()
        with mock.patch.object(EXECUTION, "verify_record", side_effect=TimeoutError("verification deadline")) as run, \
                redirect_stdout(StringIO()) as output:
            with self.assertRaises(TimeoutError):
                PRODUCT.main(["verify", str(self.input), str(target), "--scope", "NFR", "--seconds", "0.2"])
        self.assertGreaterEqual(run.call_args.kwargs["deadline"], before + .2)
        self.assertLessEqual(run.call_args.kwargs["deadline"], time.monotonic() + .2)
        self.assertIs(run.call_args.kwargs["new_session"], False)
        self.assertFalse(target.exists())
        self.assertFalse(output.getvalue())


class NativeCategoryCoreTest(unittest.TestCase):
    def test_public_serial_parallel_complete_and_adverse_equations(self):
        # Rank ten deliberately exercises the native scalar path, not the
        # small Python specialization. A4 exercises genuine multiplicity.
        n = 10
        scalar = dict(schema="spec@v3", indexing="scalar@v1",
            labels=list(map(str, range(n))), unit="0",
            N=[[str(a), str(b), str((a+b) % n), 1] for a in range(n) for b in range(n)],
            F={"|".join(map(str, (a,b,c,(a+b+c) % n,(a+b) % n,(b+c) % n))): {"rat": [1,1]}
               for a in range(1,n) for b in range(1,n) for c in range(1,n)},
            R={"|".join(map(str, (a,b,(a+b) % n))): {"rat": [1,1]}
               for a in range(1,n) for b in range(1,n)})
        matrix_scalar = copy.deepcopy(scalar)
        matrix_scalar["indexing"] = "multiplicity@v2"
        matrix_scalar["F"] = {key + "|1|1|1|1": value
                              for key, value in matrix_scalar["F"].items()}
        matrix_scalar["R"] = {key + "|1|1": value
                              for key, value in matrix_scalar["R"].items()}
        subjects = []
        for spec in (scalar, matrix_scalar, self.spec):
            subjects.append(input_bytes(spec))
            for table in ("F", "R"):
                bad = copy.deepcopy(spec)
                key = next(key for key, value in bad[table].items()
                    if bad["unit"] not in key.split("|")[:(3 if table == "F" else 2)]
                    and value == {"rat": [1, 1]})
                bad[table][key] = {"rat": [2, 1]}
                subjects.append(input_bytes(bad))
        previous = None
        for threads in (1, 4):
            events = []
            with EXECUTION.CategoryVerificationSession(environment=dict(
                    os.environ, JULIA_NUM_THREADS=str(threads))) as session:
                records = session.verify_many(subjects, braided=True,
                    deadline=time.monotonic()+180, progress=events.append)
            self.assertEqual([record.outcome for record in records],
                             ["PROVED", "DISPROVED", "DISPROVED"]*3)
            if previous is not None:
                self.assertEqual([r.body["checks"] for r in records], previous)
            previous = [r.body["checks"] for r in records]
            for raw, record in zip(subjects, records):
                self.assertEqual(RECORD.CategoryRecord.load(record.raw).input_bytes, raw)
            observed = b"".join(events)
            configuration = [json.loads(line) for line in observed.splitlines()
                             if b'"requested_workers"' in line]
            self.assertTrue(configuration)
            self.assertTrue(all(event["workers"]==event["requested_workers"]==threads
                                for event in configuration))
            self.assertIn(b"SCALAR_PENTAGON", observed)
            self.assertIn(b"MATRIX_PENTAGON", observed)
            self.assertIn(b"SCALAR_HEXAGON", observed)
            self.assertIn(b"MATRIX_HEXAGON", observed)

    def test_batch_reuses_process_and_exact_n_but_checks_every_f_and_r(self):
        sources = EXECUTION._sources(EXECUTION._REPO,
            EXECUTION._PYTHON_SOURCES + EXECUTION._NATIVE_SOURCES)
        name = "prototype/jl/src/Verify.jl"
        source = sources[name]
        source = source.replace(b"function _certify_based_ring_domain_loaded(loaded)\n",
            b'function _certify_based_ring_domain_loaded(loaded)\n    println(stderr, "BATCH_N_CHECK"); flush(stderr)\n')
        source = source.replace(b"    domain = check_matrix_fusion_domain(loaded, based_ring; progress=progress)\n",
            b'    println(stderr, "BATCH_F_CHECK"); flush(stderr)\n    domain = check_matrix_fusion_domain(loaded, based_ring; progress=progress)\n')
        sources[name] = source
        driver = "prototype/jl/category_verify.jl"
        sources[driver] = b'println(stderr, "BATCH_NATIVE_BOOT"); flush(stderr)\n' + sources[driver]
        nf = matrix_c2(braided=False)
        variant = dict(nf, cat="another input encoding", N=list(reversed(nf["N"])))
        bad_f = matrix_c2(braided=False)
        bad_f["F"]["x|x|x|x|1|1|1|1|1|1"] = {"rat": [2, 1]}
        bad_r = matrix_c2()
        bad_r["R"]["x|x|1|1|1"] = {"rat": [2, 1]}
        genuine = dict(self.spec, R={})
        self.assertGreater(max(row[3] for row in genuine["N"]), 1)
        events = []
        with EXECUTION.PROCESS.staged_julia_inputs(sources, prefix="autotqft-batch-native-") as root, \
                mock.patch.object(EXECUTION, "_REPO", Path(root)), \
                EXECUTION.CategoryVerificationSession() as session:
            parents = session.verify_many([input_bytes(nf), json.dumps(variant, indent=2).encode(),
                input_bytes(genuine), input_bytes(dict(genuine, cat="same genuine-multiplicity N"))],
                braided=False, deadline=time.monotonic() + 120, progress=events.append)
            bad, = session.verify_many([input_bytes(bad_f)], braided=False,
                deadline=time.monotonic() + 120, progress=events.append)
            children = session.verify_many([input_bytes(matrix_c2()), input_bytes(bad_r)],
                braided=True, fusion_parent=parents[0], deadline=time.monotonic() + 120, progress=events.append)
            genuine_child, = session.verify_many([input_bytes(self.spec)], braided=True,
                fusion_parent=parents[2], deadline=time.monotonic() + 120, progress=events.append)
            one_pass, = session.verify_many([input_bytes(matrix_c2())], braided=True,
                deadline=time.monotonic() + 120, progress=events.append)
            self.assertEqual([r.outcome for r in parents], ["PROVED"] * 4)
            self.assertEqual(bad.outcome, "DISPROVED", bad.body["checks"])
            self.assertEqual([r.outcome for r in children], ["PROVED", "DISPROVED"])
            self.assertEqual(parents[0].sources, sources)
            self.assertEqual(children[0].fusion_parent.raw, parents[0].raw)
            self.assertEqual(genuine_child.outcome, "PROVED", genuine_child.body["checks"])
            self.assertEqual(genuine_child.fusion_parent.raw, parents[2].raw)
            self.assertEqual(one_pass.outcome, "PROVED", one_pass.body["checks"])
            self.assertIsNone(one_pass.fusion_parent)
        observed = b"".join(events)
        self.assertEqual(observed.count(b"BATCH_NATIVE_BOOT\n"), 1, observed[-2000:])
        self.assertEqual(observed.count(b"BATCH_N_CHECK\n"), 4, "N proof crossed exact domains/batches or was not reused")
        self.assertEqual(observed.count(b"BATCH_F_CHECK\n"), 6, "an F predicate was skipped or R rechecked its parent")

    @classmethod
    def setUpClass(cls):
        if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
            raise RuntimeError("native qualification requires the configured exact environment")
        from autotqft.completion import representations
        cls.spec = representations.group_representation("a4")
        # The genuine-multiplicity native path accepts mathematical input
        # without a parser's diagnostic state or a redundant multiplicity flag.
        del cls.spec["unrecognised"], cls.spec["multiplicity_free"]

    def test_native_failures_preserve_stage_and_executed_source(self):
        sources = EXECUTION._sources(EXECUTION._REPO,
            EXECUTION._PYTHON_SOURCES + EXECUTION._NATIVE_SOURCES)
        name = "prototype/jl/src/Verify.jl"
        source = sources[name]
        start = source.index(b"function _verify_braided_after_fusion_v2_loaded(")
        body = source.index(b"\n    labels, unit, Nd, FM, RM = loaded.data", start)
        for fault, expected in (
                ('\n    error("braiding-only-operational-failure: e\u0301")'.encode(),
                 [("intake", "PROVED"), ("fusion", "PROVED"), ("braiding", "UNRESOLVED")]),
                (b'\n    println(stderr, "abrupt-native-exit"); flush(stderr); exit(7)',
                 [("intake", "PROVED"), ("fusion", "UNRESOLVED")])):
            selected = dict(sources)
            selected[name] = source[:body] + fault + source[body:]
            with self.subTest(fault=fault), EXECUTION.PROCESS.staged_julia_inputs(
                    selected, prefix="autotqft-native-failure-") as root:
                with mock.patch.object(EXECUTION, "_REPO", Path(root)):
                    record = check(self.spec, deadline=time.monotonic() + 90)
                self.assertEqual(record.outcome, "UNRESOLVED")
                self.assertEqual([(c["stage"], c["outcome"]) for c in record.body["checks"]], expected)
                self.assertEqual(record.sources, selected, "failed execution lost its actual source")
                self.assertIn("failure" if len(expected) == 3 else "abrupt-native-exit",
                              record.body["checks"][-1]["detail"])
                if len(expected) == 3:
                    self.assertEqual(record.body["runtime"]["backend"], "julia")
                    self.assertIn("e\u0301", record.body["checks"][-1]["detail"])
                else:
                    self.assertEqual(record.body["runtime"], {})
                    self.assertIn("returncode=7", record.body["checks"][-1]["detail"])
                proof = Path(root) / "failure.json"
                with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("cold read ran math")):
                    RECORD.retain(record, proof)
                    self.assertEqual(RECORD.reopen(proof).sources, selected)
            self.assertFalse(Path(root).exists())

    def test_genuine_multiplicity_complete_nf_nfr_and_units(self):
        self.assertGreater(max(row[3] for row in self.spec["N"]), 1)
        self.assertEqual(len(self.spec["labels"]), 4)
        for braided in (False, True):
            spec = copy.deepcopy(self.spec)
            spec.pop("ring", None)
            spec.pop("cat", None)
            if braided:
                spec.update(cat="cafe\u0301", ring="cafe\u0301")
            if not braided:
                spec["R"] = {}
            unit = spec["unit"]
            spec["F"]["|".join([unit] * 6 + ["1"] * 4)] = {"rat": [1, 1]}
            observed = []
            result = check(spec, braided=braided, deadline=time.monotonic() + 120, progress=observed.append)
            self.assertEqual(result.outcome, "PROVED", result.body["checks"])
            self.assertEqual(result.body["runtime"]["backend"], "julia")
            self.assertTrue(observed, "native internal progress was lost")
            with tempfile.TemporaryDirectory(prefix="autotqft-matrix-record-") as root:
                path = Path(root) / "proof.json"
                RECORD.retain(result, path)
                self.assertEqual(RECORD.reopen(path).input_bytes, result.input_bytes)

    def test_missing_native_runtime_is_unresolved(self):
        result = check(self.spec, environment={})
        self.assertEqual(result.outcome, "UNRESOLVED")

    def test_expired_native_deadline_does_not_launch(self):
        with mock.patch.object(subprocess, "Popen") as launch:
            result = direct(self.spec, deadline=time.monotonic() - 1)
        self.assertEqual(result.outcome, "UNRESOLVED")
        launch.assert_not_called()

    def test_nonrigid_matrix_and_degenerate_braiding_are_refuted(self):
        unit = self.spec["unit"]
        spec = copy.deepcopy(self.spec)
        spec["F"] = {key: value if unit in key.split("|")[:3] else {"rat": [0, 1]}
                     for key, value in spec["F"].items()}
        nonrigid = check(dict(spec, R={}), braided=False, deadline=time.monotonic() + 120)
        self.assertEqual(nonrigid.outcome, "DISPROVED", nonrigid.body["checks"])
        parent = check(dict(self.spec, R={}), braided=False, deadline=time.monotonic() + 120)
        self.assertEqual(parent.outcome, "PROVED", parent.body["checks"])
        spec = copy.deepcopy(self.spec)
        spec["R"] = {key: value if unit in key.split("|")[:2] else {"rat": [0, 1]}
                     for key, value in spec["R"].items()}
        degenerate = check(spec, fusion_parent=parent, deadline=time.monotonic() + 120)
        self.assertEqual(degenerate.outcome, "DISPROVED", degenerate.body["checks"])

    def test_fresh_matrix_producer_and_cold_reader_without_old_control(self):
        CategoryCoreTest.exercise_independent_products(self, self.spec)

    def test_matrix_parent_binding_and_conditional_hexagons(self):
        parent_spec = dict(self.spec, R={})
        parent = check(parent_spec, braided=False, deadline=time.monotonic() + 120)
        self.assertEqual(parent.outcome, "PROVED", parent.body["checks"])
        child = copy.deepcopy(self.spec)
        unit = child["unit"]
        label = next(a for a, b, c, n in child["N"] if a == b == c and n > 1)
        zero_key = "|".join([unit, label, label, label, label, label, "1", "1", "2", "1"])
        child["F"][zero_key] = {"rat": [0, 1]}
        observed = []
        result = check(child, fusion_parent=parent, deadline=time.monotonic() + 120, progress=observed.append)
        self.assertEqual(result.outcome, "PROVED", result.body["checks"])
        self.assertIn(b"MATRIX_HEXAGON", b"".join(observed))
        self.assertNotIn(b"MATRIX_PENTAGON", b"".join(observed))
        self.assertEqual(RECORD.CategoryRecord.load(result.raw).body["fusion_parent"].encode(), parent.raw)
        child["F"][zero_key] = {"rat": [1, 1]}
        self.assertEqual(check(child, fusion_parent=parent).outcome, "INPUT_INVALID")


class NativeMatrixWitnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
            raise RuntimeError("matrix witness qualification requires the configured exact environment")
        from autotqft.completion import representations
        cls.spec, cls.basis = representations.quantum_double(
            ["0:1", "0:1p", "0:1pp", "0:3"], group="A4", with_splitting_basis=True)

    def test_cli_retains_complete_splitting_parent_and_checks_child_r(self):
        from autotqft.evidence import category as PRODUCT
        self.assertGreater(max(row[3] for row in self.spec["N"]), 1)
        with tempfile.TemporaryDirectory(prefix="matrix-command-witness-") as directory:
            root = Path(directory)
            source, basis = root / "input.json", root / "basis.json"
            basis.write_bytes(input_bytes(self.basis))
            for scope, name, options in (("NF", "nf", ("--splitting-basis", basis)),
                    ("NFR", "nfr", ("--fusion-parent", root / "nf"))):
                source.write_bytes(input_bytes(dict(self.spec, R={}) if scope == "NF" else self.spec))
                with redirect_stdout(StringIO()) as output, redirect_stderr(StringIO()) as progress:
                    status = PRODUCT.main(list(map(str,
                        ("verify", source, root / name, "--scope", scope, "--seconds", 90, *options))))
                self.assertEqual(status, 0, output.getvalue() + progress.getvalue())
                record = RECORD.reopen(root / name / RECORD.FILE)
                self.assertEqual(record.input_bytes, source.read_bytes())
                if scope == "NF":
                    self.assertEqual(record.witnesses, {"splitting_basis": basis.read_bytes()})
                    self.assertIn("complete splitting basis", record.body["checks"][1]["detail"])
                    self.assertIn("COMPLETE_SPLITTING_BASIS", progress.getvalue())
                else:
                    self.assertEqual(record.fusion_parent.raw, (root / "nf" / RECORD.FILE).read_bytes())
                    self.assertEqual(record.witnesses, {})
                    self.assertIn("MATRIX_HEXAGON", progress.getvalue())
                self.assertNotIn('"phase":"MATRIX_PENTAGON"', progress.getvalue())

    def test_complete_splitting_and_generic_fallback(self):
        basis = JSON.canonical_bytes(self.basis)
        cases = (("complete", basis, "complete splitting basis"),
                 ("malformed", b'{"unfinished":', "multiplicity lane"),
                 ("false", b"{}", "multiplicity lane"))
        for name, witness, detail in cases:
            with self.subTest(case=name):
                progress = []
                result = check(self.spec, splitting_basis=witness,
                    deadline=time.monotonic() + 120, progress=progress.append)
                self.assertEqual(result.outcome, "PROVED", result.body["checks"])
                self.assertIn(detail, result.body["checks"][1]["detail"])
                self.assertEqual(result.witnesses, {"splitting_basis": witness})
                if name == "complete":
                    self.assertNotIn(b'"phase":"MATRIX_PENTAGON"', b"".join(progress))
                else:
                    self.assertNotIn("complete splitting basis", result.body["checks"][1]["detail"])
                with tempfile.TemporaryDirectory(prefix="autotqft-witness-record-") as root:
                    path = Path(root) / "proof.json"
                    RECORD.retain(result, path)
                    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("cold reader ran algebra")):
                        self.assertEqual(RECORD.reopen(path).witnesses, result.witnesses)

    def test_splitting_does_not_certify_wrong_f_or_r(self):
        basis = JSON.canonical_bytes(self.basis)
        for table in ("F", "R"):
            spec = copy.deepcopy(self.spec)
            key = next(key for key, value in spec[table].items()
                       if spec["unit"] not in key.split("|")[:(3 if table == "F" else 2)]
                       and value == {"rat": [1, 1]})
            spec[table][key] = {"rat": [2, 1]}
            result = check(spec, splitting_basis=basis, deadline=time.monotonic() + 120)
            self.assertEqual(result.outcome, "DISPROVED", (table, result.body["checks"]))
            if table == "R":
                self.assertEqual(result.body["checks"][1]["outcome"], "PROVED")
                self.assertIn("complete splitting basis", result.body["checks"][1]["detail"])

    def test_split_fusion_parent_reuse_keeps_original_witness(self):
        basis = JSON.canonical_bytes(self.basis)
        parent = check(dict(self.spec, R={}), braided=False, splitting_basis=basis,
            deadline=time.monotonic() + 120)
        self.assertEqual(parent.outcome, "PROVED", parent.body["checks"])
        self.assertIn("complete splitting basis", parent.body["checks"][1]["detail"])
        progress = []
        child = check(self.spec, fusion_parent=parent,
            deadline=time.monotonic() + 120, progress=progress.append)
        self.assertEqual(child.outcome, "PROVED", child.body["checks"])
        self.assertEqual(child.body["fusion_parent"].encode(), parent.raw)
        self.assertEqual(child.witnesses, {}, "child duplicated an unused fusion witness")
        self.assertNotIn(b"MATRIX_PENTAGON", b"".join(progress))
        self.assertNotIn(b"COMPLETE_SPLITTING_BASIS", b"".join(progress))
        self.assertIn(b"MATRIX_HEXAGON", b"".join(progress))
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("cold reader ran algebra")):
            reopened = RECORD.CategoryRecord.load(child.raw)
            original = RECORD.CategoryRecord.load(reopened.body["fusion_parent"].encode())
        self.assertEqual(original.witnesses, {"splitting_basis": basis})
        self.assertEqual(original.raw, parent.raw)

    def test_coefficient_coordinates_and_conditional_braiding(self):
        spec = matrix_c2()
        spec["F"]["x|x|x|x|1|1|1|1|1|1"] = {"rat": [-1, 1]}
        imaginary = dict(coeffs=[1, 0, 1], root_order="real_imag_lex_exact@v1", root_index=2)
        conjugate = dict(imaginary, root_index=1)
        spec["R"]["x|x|1|1|1"] = imaginary
        coordinates = dict(fields=[dict(root=imaginary, polynomial=["1/1", "0/1", "1/1"])],
                           values=[[imaginary, ["0/1", "1/1"]], [conjugate, ["0/1", "-1/1"]]])
        raw = JSON.canonical_bytes(coordinates)
        parent = check(dict(spec, R={}), braided=False, deadline=time.monotonic() + 120)
        self.assertEqual(parent.outcome, "PROVED", parent.body["checks"])
        for fusion_parent in (None, parent):
            progress = []
            result = check(spec, fusion_parent=fusion_parent, coefficient_coordinates=raw,
                deadline=time.monotonic() + 120, progress=progress.append)
            self.assertEqual(result.outcome, "PROVED", result.body["checks"])
            self.assertEqual(result.witnesses, {"coefficient_coordinates": raw})
            self.assertIn(b"COEFFICIENT_HOME_COORDINATE_FIELD_REPLAY", b"".join(progress))
            events = [json.loads(line) for line in b"".join(progress).splitlines()
                      if line.startswith(b"{")]
            received = [event for event in events
                        if event.get("phase") == "COEFFICIENT_HOME_COORDINATE_DECODE"
                        and event.get("state") == "RETURNED"][-1]
            # F=-1 and R=i were decoded on intake; the root and the value i
            # reuse it. Only the previously absent conjugate needs decoding.
            self.assertEqual((received["cache_misses"], received["cache_hits"]), (3, 2))
            if fusion_parent is not None:
                self.assertEqual(result.body["checks"][1]["stage"], "fusion_binding")
                self.assertNotIn(b'"phase":"MATRIX_PENTAGON"', b"".join(progress))
        changed = copy.deepcopy(coordinates)
        changed["values"][0][1] = ["0/1", "-1/1"]
        wrong_embedding = copy.deepcopy(coordinates)
        wrong_embedding["fields"][0]["root"] = {"rat": [1, 1]}
        duplicate = copy.deepcopy(coordinates)
        duplicate["values"].append(copy.deepcopy(duplicate["values"][0]))
        missing = copy.deepcopy(coordinates)
        missing["values"].pop()
        for bad in (b"not JSON", *(JSON.canonical_bytes(case) for case in
                    (changed, wrong_embedding, duplicate))):
            result = check(spec, fusion_parent=parent, coefficient_coordinates=bad,
                deadline=time.monotonic() + 120)
            self.assertEqual(result.outcome, "UNRESOLVED", result.body["checks"])
            self.assertEqual(result.body["checks"][-1]["stage"], "braiding")
            self.assertEqual(RECORD.CategoryRecord.load(result.raw).witnesses,
                             {"coefficient_coordinates": bad})
        # A valid F-only arithmetic proposal need not cover R. The existing
        # joint-field fallback checks all original hexagons, not fewer values.
        partial = input_bytes(missing)
        result = check(spec, fusion_parent=parent, coefficient_coordinates=partial,
            deadline=time.monotonic() + 120)
        self.assertEqual(result.outcome, "PROVED", result.body["checks"])
        self.assertEqual(RECORD.CategoryRecord.load(result.raw).witnesses,
                         {"coefficient_coordinates": partial})

    def test_shared_coefficient_intake_for_complete_multiplicity(self):
        self.assertGreater(max(row[3] for row in self.spec["N"]), 1)
        program = r'''
repo, path = ARGS
include(joinpath(repo,"prototype/jl/src/Verify.jl"))
import JSON
loaded=Verify._load_matrix_spec_envelope(path)
values=unique(vcat([v for table in loaded.data[4:5] for block in Base.values(table)
    for v in Base.values(block)], [Verify.QQBAR(0),Verify.QQBAR(1)]))
values=unique(vcat(values,conj.(values)))
home=Verify.CoefficientFields.relative_coefficient_home(values)
println(JSON.json(Verify.CoefficientFields.coefficient_home_coordinates(home;
    encode_scalar=Verify.Exact.serialize_qqbar)))
'''
        with tempfile.TemporaryDirectory(prefix="matrix-coefficient-intake-") as directory:
            root = Path(directory)
            source = root / "input.json"
            source.write_bytes(input_bytes(self.spec))
            runtime = EXECUTION.PROCESS.JuliaProcessRuntime.from_environment(os.environ)
            generated = subprocess.run(runtime.command("-e", program, EXECUTION._REPO, source),
                env=os.environ, capture_output=True, timeout=120)
            self.assertEqual(generated.returncode, 0, generated.stderr.decode())
            coordinates = json.loads(generated.stdout)
            witness = input_bytes(coordinates)
            auxiliary = [row["root"] for row in coordinates["fields"]]
            auxiliary += [row[0] for row in coordinates["values"]]
            parent = None
            for scope in ("NF", "NFR", "R"):
                spec = dict(self.spec, R={}) if scope == "NF" else self.spec
                observed = []
                record = check(spec, braided=scope != "NF",
                    fusion_parent=parent if scope == "R" else None,
                    coefficient_coordinates=witness, deadline=time.monotonic() + 120,
                    progress=observed.append)
                self.assertEqual(record.outcome, "PROVED", (scope, record.body["checks"]))
                events = [json.loads(line) for line in b"".join(observed).splitlines()
                          if line.startswith(b"{")]
                received = [event for event in events
                            if event.get("phase") == "COEFFICIENT_HOME_COORDINATE_DECODE"
                            and event.get("state") == "RETURNED"][-1]
                literals = list(spec["F"].values()) + list(spec["R"].values()) + auxiliary
                distinct = len({input_bytes(value) for value in literals})
                self.assertEqual(received["cache_misses"], distinct)
                self.assertEqual(received["cache_hits"], len(literals) - distinct)
                retained = root / scope / "record.json"
                retained.parent.mkdir()
                RECORD.retain(record, retained)
                with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("cold read ran math")):
                    reopened = RECORD.reopen(retained)
                self.assertEqual(reopened.input_bytes, input_bytes(spec))
                self.assertEqual(reopened.witnesses, {"coefficient_coordinates": witness})
                if scope == "NF":
                    parent = reopened
                if scope == "R":
                    self.assertEqual(reopened.fusion_parent.raw, parent.raw)
                    self.assertNotIn(b'"phase":"MATRIX_PENTAGON"', b"".join(observed))

    def test_complete_high_rank_double_uses_both_proof_routes(self):
        from autotqft.completion import representations
        started = time.monotonic()
        spec, basis = representations.quantum_double(group="A4", with_splitting_basis=True)
        construction_seconds = time.monotonic() - started
        self.assertEqual((len(spec["labels"]), max(row[3] for row in spec["N"])), (14, 2))
        self.assertEqual((len(spec["N"]), len(spec["F"]), len(spec["R"])), (497, 62317, 539))
        raw, basis_raw = JSON.canonical_bytes(spec), JSON.canonical_bytes(basis)
        times = {}
        for name, options in (("generic", {}), ("splitting", {"splitting_basis": basis_raw})):
            started = time.monotonic()
            result = EXECUTION.verify_record(raw, braided=True,
                deadline=started + 180, **options)
            times[name] = time.monotonic() - started
            self.assertEqual(result.outcome, "PROVED", result.body["checks"])
            self.assertEqual(result.input_bytes, raw)
            self.assertEqual(result.witnesses, options)
            self.assertEqual("complete splitting basis" in result.body["checks"][1]["detail"], name == "splitting")
            self.assertEqual([check["stage"] for check in result.body["checks"]], ["intake", "fusion", "braiding"])
            with tempfile.TemporaryDirectory(prefix="autotqft-high-rank-record-") as root:
                path = Path(root) / "proof.json"
                RECORD.retain(result, path)
                with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("cold reader ran algebra")):
                    self.assertEqual(RECORD.reopen(path).raw, result.raw)
        self.assertEqual(JSON.canonical_bytes(spec), raw)
        self.assertEqual(JSON.canonical_bytes(basis), basis_raw)
        print("D(A4) complete N/F/R: construction=%.3fs generic=%.3fs splitting=%.3fs" % (
            construction_seconds, times["generic"], times["splitting"]), flush=True)


class NativeNearGroupSourceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Generate complete controls through mathematics alone: no old artifact,
        # campaign, completion service, identity or retained-result protocol.
        program = r'''
repo = only(ARGS)
include(joinpath(repo,"prototype/jl/src/SpecIO.jl"))
include(joinpath(repo,"prototype/jl/src/CoefficientFields.jl"))
include(joinpath(repo,"prototype/jl/src/CyclicNearGroupCuntzCategory.jl"))
include(joinpath(repo,"prototype/jl/src/NearGroupSource.jl"))
import JSON
C=CyclicNearGroupCuntzCategory; Q=C.Q
delta=(Q(1)+sqrt(Q(5)))/2
trivial=(order=1,multiplicity=1,delta=delta,pairing=reshape([Q(1)],1,1),
    a=[Q(1)],b=[-inv(delta)],c=Q(1))
i=sqrt(Q(-1)); r=sqrt(Q(2)); coords=vec(collect(Iterators.product(0:1,0:1)))
v4=(order=4,multiplicity=4,group_orders=(2,2),delta=2+2r,
    pairing=[Q(-1)^sum(x.*y) for x in coords,y in coords],
    a=[i^(-x[1]^2-x[2]^2+2x[2]) for x in coords],
    b=[-inv(2+2r),(-1-i)/(2r),(-1+i)/(2r),Q(1)/2],c=Q(1))
cases=Dict{String,Any}(); encode=SpecIO.Exact.serialize_qqbar
for (name,invs,orders) in (("trivial",trivial,Int[]),
        ("z3",C.z3_plus_3_invariants(),[3]),("v4",v4,[2,2]))
    built=C.construct_cyclic_near_group_category(invs)
    source=Dict("group_orders"=>orders,
        "pairing"=>[[encode(invs.pairing[x,y]) for y in 1:invs.order] for x in 1:invs.order],
        "a"=>encode.(invs.a),"b"=>encode.(invs.b),"c"=>encode(invs.c))
    parameters=NearGroupSource.field_parameters(invs,nothing)
    # The source-document constructor reuses field arithmetic without an
    # artifact reader. Compare all entries with the direct QQBar control.
    events=Any[]
    constructed=NearGroupSource.construct_category(source;
        proposed_coefficient_home=parameters.home, progress=e -> push!(events,e))
    @assert constructed.fusion == built.fusion && constructed.F == built.F
    @assert count(e -> e.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
        e.state == "RETURNED", events) == 1
    cases[name]=Dict("spec"=>SpecIO.matrix_spec(built.labels,built.unit,built.fusion,built.F;
            ring=built.ring,cat=built.category), "source"=>source,
        "coordinates"=>CoefficientFields.coefficient_home_coordinates(parameters.home;encode_scalar=encode))
end
println(JSON.json(cases))
'''
        runtime = EXECUTION.PROCESS.JuliaProcessRuntime.from_environment(os.environ)
        result = subprocess.run(runtime.command("-e", program, EXECUTION._REPO),
            env=os.environ, capture_output=True, timeout=120)
        if result.returncode:
            raise RuntimeError(result.stderr.decode())
        cls.cases = json.loads(result.stdout)

    def verify_case(self, name, *, spec=None, source=None, braided=False, **options):
        case = self.cases[name]
        return check(case["spec"] if spec is None else spec, braided=braided,
            near_group_source=input_bytes(case["source"]) if source is None else source,
            deadline=time.monotonic() + 120, **options)

    def test_annotated_source_research_receiving_and_method_reuse(self):
        from autotqft.search.programs.method_development_test import (
            WORKER, PROGRAM, STATEMENT, VERBS, CONFINED_AVAILABLE, _propose, _call, _run_and_validate)
        from autotqft.evidence import category as PRODUCTS
        from autotqft.realization import category_handoff, category_input
        if not CONFINED_AVAILABLE:
            self.skipTest("real confined method execution is required")
        source = dict(self.cases["z3"]["source"], diagnostic_seconds=0.125,
            note={"rat": "an annotation, not a coefficient", "coeffs": [0] * 100,
                  "polynomial": [0] * 100, "counter": 1 << 1024})
        payload = dict(spec=self.cases["z3"]["spec"], near_group_source=source)
        self.assertEqual(max(row[3] for row in payload["spec"]["N"]), 3)
        statement = dict(STATEMENT, subject="Complete near-group data with inert annotations",
                         output_profile="complete-exact-nf-presentation@v1")
        method = '''import json
def construct(parameters):
    if parameters['n'] == 3:
        with open('parent.json') as stream:
            return json.load(stream)
    return %r
''' % payload
        with tempfile.TemporaryDirectory(prefix="autotqft-source-chain-") as temporary:
            producer = WORKER.Worker(Path(temporary)/"producer", PROGRAM)
            _propose(producer, method, name="annotated-source", statement=statement)
            run, validations = _run_and_validate(producer, "annotated-source", [{"n": 2}], identify=False)
            validation, = validations
            self.assertEqual(validation["verification_outcome"], "PROVED", validation)
            producer.checkpoint()  # Dispatch alone is not the server's durable checkpoint.
            proof_path = producer.run_root/validation["complete_verification_root"]/RECORD.FILE
            original = proof_path.read_bytes()
            with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("receiving reran mathematics")):
                proof = PRODUCTS.read(proof_path.parent)
                self.assertEqual(PRODUCTS.mathematical_inputs(proof), payload)
                self.assertEqual(PRODUCTS.near_group_source(proof), self.cases["z3"]["source"])
                self.assertEqual(category_handoff.inspect_category_run(producer.run_root)[
                    "complete_category_input_ordinals"], [1])
                exported = category_input.export_category_input(proof_path.parent)
                self.assertEqual(exported["complete_presentation"], payload["spec"])
                parent_input = {"parent.json": validation["retained_root_reference"]}
                self.assertEqual(json.loads(VERBS._input_files(producer, parent_input)["parent.json"]), payload)
            # A separate research occurrence consumes the selected original
            # data and proves its own output, not the producer's verdict.
            consumer = WORKER.Worker(Path(temporary)/"consumer", PROGRAM)
            with mock.patch.dict(os.environ, {"AUTOTQFT_METHOD_ROOTS": str(producer.run_root),
                    "AUTOTQFT_RETAINED_ROOTS": str(proof_path.parent.parent)}):
                applied = _call(consumer, "apply_method", dict(method_root=producer.run_root.name,
                    name="annotated-source", version=1, slots=1, parameters=[{"n": 3}], input_files=parent_input))
                reused = _call(consumer, "validate", {
                    "candidate_record_id": applied["candidates"][0]["candidate_record_id"]})
            self.assertEqual(reused["verification_outcome"], "PROVED", reused)
            consumer.checkpoint()
            self.assertEqual(category_handoff.inspect_category_run(consumer.run_root)[
                "complete_category_input_ordinals"], [1])
            reused_proof = PRODUCTS.read(consumer.run_root/reused["complete_verification_root"])
            self.assertEqual(PRODUCTS.mathematical_inputs(reused_proof), payload)
            # Preserving annotations does not relax the original-input join.
            candidate = producer.run_root/producer.ledger["candidates"][0]["artifact"]
            candidate_raw = candidate.read_bytes()
            changed = json.loads(candidate_raw)
            changed["near_group_source"]["a"][0] = {"rat": [-1, 1]}
            candidate.write_bytes(input_bytes(changed))
            with self.assertRaises(ValueError):
                category_handoff.inspect_category_run(producer.run_root)
            candidate.write_bytes(candidate_raw)
            self.assertEqual(category_handoff.inspect_category_run(producer.run_root)[
                "complete_category_input_ordinals"], [1])
            self.assertEqual(proof_path.read_bytes(), original)

    def test_source_partition_consumes_new_complete_products_without_algebra(self):
        from autotqft.evidence import category as PRODUCTS
        from autotqft.identity import cyclic_near_group as ORBIT
        first = self.verify_case("z3")
        annotated = dict(self.cases["z3"]["spec"], cat="different e\u0301 description")
        second_raw = json.dumps(annotated, ensure_ascii=False, indent=2).encode()
        source_raw = input_bytes(dict(self.cases["z3"]["source"],
            diagnostic_seconds=0.125, body={"note": "not historical packaging"})) + b"\n"
        second = EXECUTION.verify_record(second_raw, braided=False,
            near_group_source=source_raw,
            deadline=time.monotonic()+120)
        generic = check(annotated, braided=False, deadline=time.monotonic()+120)
        self.assertTrue(all(record.outcome == "PROVED" for record in (first, second, generic)))
        with tempfile.TemporaryDirectory() as temporary:
            roots = [Path(temporary)/str(i) for i in range(3)]
            for root, record in zip(roots, (first, second, generic)):
                root.mkdir(); RECORD.retain(record, root/RECORD.FILE)
            original = {root/RECORD.FILE: (root/RECORD.FILE).read_bytes() for root in roots}
            with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("partition reran algebra")), \
                    mock.patch.dict(sys.modules, {"autotqft.verification.closed_object": None,
                                                 "autotqft.verification.receipt": None}):
                parents = [PRODUCTS.read(root) for root in roots]
                partition = ORBIT.selected_category_partition(parents[:2])
                self.assertEqual(partition["plan"]["status"], "COMPLETE")
                self.assertEqual([fact[2] for fact in partition["pair_facts"]], ["EQUIVALENT"])
                self.assertEqual(ORBIT.selected_category_partition(parents[1::-1]), partition)
                with self.assertRaisesRegex(ValueError, "source-theorem"):
                    ORBIT.selected_category_partition([parents[0], parents[2]])
                for selected in (parents[:1], [parents[0], parents[0]]):
                    with self.assertRaises(ValueError):
                        ORBIT.selected_category_partition(selected)
                source = self.cases["z3"]["source"]
                expected = ORBIT.source_orbit(source)
                self.assertEqual(expected["automorphism_denominator"], 2)
                for root, parent in zip(roots[:2], parents[:2]):
                    view = ORBIT.inspect_source_parent(parent)
                    self.assertEqual(view["source"], source)
                    self.assertEqual(PRODUCTS.mathematical_inputs(parent)["near_group_source"],
                                     json.loads(parent["record"].witnesses["near_group_source"]))
                    self.assertEqual(view["source_orbit"], expected)
                    self.assertEqual(view["parent_proof"], parent["result_reference"])
                    self.assertEqual(view["invertible_objects"]["checks"][0]["checked_nonzero_rows"], 19)
                    output = StringIO()
                    with redirect_stdout(output):
                        ORBIT.main(["inspect", str(root)])
                    self.assertEqual(json.loads(output.getvalue()), view)
                    detached = ORBIT.inspect_source_parent(parent)
                    detached["source"]["group_orders"][0] = 99
                    self.assertEqual(ORBIT.inspect_source_parent(parent), view)
                output = StringIO()
                with redirect_stdout(output):
                    ORBIT.main(["partition", *map(str, roots[:2])])
                self.assertEqual(json.loads(output.getvalue()), json.loads(json.dumps(partition)))
                for arguments in (["inspect", str(roots[2])],
                                  ["partition", str(roots[0]), str(roots[2])]):
                    with self.assertRaisesRegex(ValueError, "source-theorem"):
                        ORBIT.main(arguments)
                for indices in ORBIT.abelian_automorphisms(source["group_orders"]):
                    pulled = dict(source, pairing=[[source["pairing"][i][j] for j in indices] for i in indices],
                        a=[source["a"][i] for i in indices], b=[source["b"][i] for i in indices])
                    self.assertEqual(ORBIT.source_orbit(pulled), expected)
                changed = dict(source, c={"rat": [-1, 1]})
                self.assertNotEqual(ORBIT.source_orbit(changed)["canonical_tuple"], expected["canonical_tuple"])
                # Mathematical source conversion is not a new source proof.
                converted = PRODUCTS.source_coordinates(dict(body=dict(order=3, pairing_parameter=1,
                    a=source["a"], b=source["b"], c=source["c"])))
                self.assertEqual(converted, source)
                self.assertEqual(parents[1]["record"].witnesses["near_group_source"], source_raw)
            program = '''
import sys, subprocess
for name in ("autotqft.search", "autotqft.completion", "autotqft.dshworker",
             "autotqft.verification.closed_object", "autotqft.verification.receipt",
             "autotqft.verification.category", "autotqft.backends.category_execution",
             "autotqft.backends.julia_process"):
    sys.modules[name] = None
def refuse(*args, **kwargs):
    raise AssertionError("source reader launched a process")
subprocess.Popen = refuse
from autotqft.identity.cyclic_near_group import main
main(sys.argv[1:])
'''
            for arguments in (["inspect", str(roots[1])], ["partition", *map(str, roots[:2])]):
                cold = subprocess.run([sys.executable, "-B", "-c", program, *arguments],
                    capture_output=True, timeout=20)
                self.assertEqual(cold.returncode, 0, cold.stderr.decode())
                self.assertIsInstance(json.loads(cold.stdout), dict)
            self.assertTrue(all(path.read_bytes() == raw for path, raw in original.items()))
            damaged = json.loads(first.raw)
            damaged["body"]["witnesses"]["near_group_source"] = "e30="
            (roots[0]/RECORD.FILE).write_bytes(json.dumps(damaged).encode())
            for arguments in (["inspect", str(roots[0])], ["partition", *map(str, roots[:2])]):
                with self.assertRaisesRegex(ValueError, "original binding"):
                    ORBIT.main(arguments)

    def test_constructor_uses_math_source_not_artifact_or_text_encoding(self):
        from autotqft.completion import cyclic_near_group as COMPLETION
        case = self.cases["trivial"]
        annotated = dict(case["source"], diagnostic_seconds=0.125,
                         body={"note": "not an artifact"}, artifact_id="ignored annotation")
        encodings = (input_bytes(case["source"]),
                     json.dumps(case["source"], indent=2).encode() + b"\n",
                     json.dumps(annotated, ensure_ascii=False, indent=2).encode())
        actual_run = subprocess.run
        calls = []
        def capture(*args, **kwargs):
            kwargs.update(stderr=subprocess.PIPE, timeout=120)
            result = actual_run(*args, **kwargs)
            calls.append(result)
            return result
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(
                COMPLETION.subprocess, "run", side_effect=capture):
            for index, source_raw in enumerate(encodings):
                source_path, output = Path(temporary)/"source.json", Path(temporary)/str(index)
                source_path.write_bytes(source_raw)
                raw = COMPLETION.complete(source_path, output,
                    coefficient_arithmetic="qqbar" if index == 0 else "relative_field",
                    coefficient_home_raw=input_bytes(case["coordinates"]) if index == 2 else None)
                document = JSON.loads_source_json(raw)
                self.assertEqual({key: document[key] for key in ("labels", "unit", "N", "F", "R")},
                                 {key: case["spec"][key] for key in ("labels", "unit", "N", "F", "R")})
                self.assertEqual(source_path.read_bytes(), source_raw)
                events = [json.loads(line.removeprefix(b"AUTOTQFT_PROGRESS "))
                          for line in calls[-1].stderr.splitlines() if line.startswith(b"AUTOTQFT_PROGRESS ")]
                for phase, count in (("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", 5),
                                     ("CUNTZ_F_COMPILER", 5), ("CUNTZ_SPEC_COORDINATE_SERIALIZATION", 6)):
                    rows = [event for event in events if event["phase"] == phase and event["state"] == "RETURNED"]
                    self.assertEqual(len(rows), 1, events)
                    self.assertEqual(rows[0]["unit_count"], count)
            self.assertFalse(list(Path(temporary).glob("*.partial-*")))

    def test_constructor_rejects_false_or_inexact_source_without_output(self):
        from autotqft.completion import cyclic_near_group as COMPLETION
        actual_run = subprocess.run
        def capture(*args, **kwargs):
            return actual_run(*args, **dict(kwargs, stderr=subprocess.PIPE, timeout=120))
        source = self.cases["trivial"]["source"]
        wrong_coordinates = copy.deepcopy(self.cases["trivial"]["coordinates"])
        wrong_coordinates["fields"][0]["root"] = {"rat": [0, 1]}
        cases = ((dict(source, b=[0.125]), None), (dict(source, b=[{"rat": [0, 1]}]), None),
                 (source, input_bytes(wrong_coordinates)))
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(
                COMPLETION.subprocess, "run", side_effect=capture):
            for proposed, coordinates in cases:
                source_path, output = Path(temporary)/"source.json", Path(temporary)/"category.json"
                source_path.write_bytes(input_bytes(proposed))
                with self.assertRaises(RuntimeError):
                    COMPLETION.complete(source_path, output, coefficient_home_raw=coordinates)
                self.assertFalse(output.exists())
                self.assertFalse(list(Path(temporary).glob("*.partial-*")))

    def test_complete_cyclic_and_noncyclic_sources_bind_every_f_entry(self):
        for name, counts in (("z3", (19, 263)), ("v4", (29, 698))):
            for supplied in (False, True) if name == "z3" else (False,):
                with self.subTest(name=name, supplied_coordinates=supplied):
                    case = self.cases[name]
                    self.assertEqual(tuple(len(case["spec"][key]) for key in ("N", "F")), counts)
                    progress = []
                    options = {"coefficient_coordinates": input_bytes(case["coordinates"])} if supplied else {}
                    result = self.verify_case(name, progress=progress.append, **options)
                    self.assertEqual(result.outcome, "PROVED", result.body["checks"])
                    self.assertIn("source theorem", result.body["checks"][1]["detail"])
                    events = [json.loads(line) for line in progress if line.startswith(b"{")]
                    bound = [e for e in events if e["phase"] == "NEAR_GROUP_COMPLETE_F_BINDING"
                             and e["state"] == "RETURNED"]
                    self.assertEqual([(e["completed"], e["total"]) for e in bound], [(counts[1], counts[1])])
                    self.assertNotIn(b'"phase":"MATRIX_PENTAGON"', b"".join(progress))
                    self.assertEqual(result.witnesses, dict(near_group_source=input_bytes(case["source"]), **options))
                    self.assertEqual(RECORD.CategoryRecord.load(result.raw).raw, result.raw)
                    native = {p for p in result.sources if p.startswith("prototype/jl/")}
                    self.assertEqual(native, set(EXECUTION._NATIVE_SOURCES + EXECUTION._NEAR_GROUP_SOURCES))
                    self.assertFalse(any("InvariantArtifact" in p or "InvariantTarget" in p for p in native))
        # Independent direct pentagons agree on this small complete category.
        generic = check(self.cases["z3"]["spec"], braided=False, deadline=time.monotonic() + 120)
        self.assertEqual(generic.outcome, "PROVED", generic.body["checks"])
        self.assertFalse(set(EXECUTION._NEAR_GROUP_SOURCES) & generic.sources.keys())

    def test_false_source_or_unbound_f_is_not_a_category_refutation(self):
        spec, source = self.cases["z3"]["spec"], self.cases["z3"]["source"]
        changed = copy.deepcopy(spec)
        key = next(key for key, value in changed["F"].items() if value == {"rat": [0, 1]})
        changed["F"][key] = {"rat": [1, 1]}
        missing = copy.deepcopy(spec)
        del missing["F"][key]
        unit = copy.deepcopy(spec)
        unit["F"]["|".join([unit["unit"]] * 6 + ["1"] * 4)] = {"rat": [2, 1]}
        false_source = copy.deepcopy(source)
        false_source["b"][0] = {"rat": [0, 1]}
        cases = ((changed, input_bytes(source), "UNRESOLVED"),
                 (missing, input_bytes(source), "INPUT_INCOMPLETE"),
                 (unit, input_bytes(source), "INPUT_INVALID"),
                 (spec, input_bytes(false_source), "UNRESOLVED"),
                 (spec, input_bytes(dict(source, c=0.125)), "UNRESOLVED"),
                 (spec, b'{"unfinished":', "UNRESOLVED"),
                 (spec, input_bytes(dict(schema="old-envelope", body=source)), "UNRESOLVED"))
        for proposed, raw_source, expected in cases:
            with self.subTest(expected=expected, source=raw_source[:60]):
                progress = []
                result = self.verify_case("z3", spec=proposed, source=raw_source, progress=progress.append)
                self.assertEqual(result.outcome, expected, result.body["checks"])
                self.assertEqual(result.witnesses, {"near_group_source": raw_source})
                self.assertNotIn(b'"phase":"MATRIX_PENTAGON"', b"".join(progress))
                with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("reopening ran algebra")):
                    self.assertEqual(RECORD.CategoryRecord.load(result.raw).witnesses, result.witnesses)

    def test_bad_source_coordinates_stay_unresolved(self):
        wrong = copy.deepcopy(self.cases["z3"]["coordinates"])
        wrong["fields"][0]["root"] = {"rat": [1, 1]}
        result = self.verify_case("z3", coefficient_coordinates=input_bytes(wrong))
        self.assertEqual(result.outcome, "UNRESOLVED", result.body["checks"])
        self.assertEqual(result.body["checks"][-1]["stage"], "fusion")
        self.assertEqual(result.witnesses["coefficient_coordinates"], input_bytes(wrong))

    def test_theorem_does_not_prove_braiding_or_replace_a_parent(self):
        spec = copy.deepcopy(self.cases["trivial"]["spec"])
        # Exact roots are generated from the existing rational root-of-unity codec.
        from autotqft.search.programs.method_development.kit import root_of_unity
        spec["R"] = {"rho|rho|" + output + "|1|1": root_of_unity(10, exponent)
                     for output, exponent in ((spec["unit"], 6), ("rho", 3))}
        result = self.verify_case("trivial", spec=spec, braided=True)
        self.assertEqual(result.outcome, "PROVED", result.body["checks"])
        parent = self.verify_case("trivial")
        self.assertEqual(parent.outcome, "PROVED", parent.body["checks"])
        progress = []
        child = check(spec, fusion_parent=parent, progress=progress.append, deadline=time.monotonic() + 120)
        self.assertEqual(child.outcome, "PROVED", child.body["checks"])
        self.assertEqual(child.body["fusion_parent"].encode(), parent.raw)
        self.assertEqual(child.witnesses, {})
        self.assertNotIn(b"NEAR_GROUP_COMPLETE_F_BINDING", b"".join(progress))
        wrong = dict(spec, R={key: {"rat": [1, 1]} for key in spec["R"]})
        rejected = self.verify_case("trivial", spec=wrong, braided=True)
        self.assertEqual(rejected.outcome, "DISPROVED", rejected.body["checks"])
        self.assertEqual(rejected.body["checks"][1]["outcome"], "PROVED")
        self.assertEqual(rejected.body["checks"][-1]["stage"], "braiding")
        unused = self.verify_case("trivial", spec=spec, braided=True, fusion_parent=parent)
        self.assertEqual(unused.outcome, "UNSUPPORTED", unused.body["checks"])

    def test_selected_source_survives_failure_and_unused_routes_are_refused(self):
        source = input_bytes(self.cases["z3"]["source"])
        both = self.verify_case("z3", splitting_basis=b"{}")
        self.assertEqual(both.outcome, "UNSUPPORTED", both.body["checks"])
        def interrupted(*args, **kwargs):
            raise subprocess.TimeoutExpired("native", 1)
        with mock.patch.object(EXECUTION.PROCESS, "capture_process", interrupted):
            result = direct(self.cases["z3"]["spec"], braided=False, near_group_source=source)
        self.assertEqual(result.outcome, "UNRESOLVED", result.checks)
        self.assertEqual(set(result.native_sources), set(EXECUTION._NATIVE_SOURCES + EXECUTION._NEAR_GROUP_SOURCES))

    def test_fresh_source_producer_and_cold_reader_exclude_old_owners(self):
        program = r'''
import importlib.abc, json, subprocess, sys, time
from pathlib import Path
blocked = ("autotqft.search", "autotqft.completion", "autotqft.identity",
    "autotqft.realization", "autotqft.dshworker", "autotqft.verification.closed_object",
    "autotqft.verification.local_batch", "autotqft.verification.receipt", "autotqft.evidence.category")
if sys.argv[1] == "read":
    blocked += ("autotqft.verification", "autotqft.backends")
    def forbidden(*args, **kwargs):
        raise AssertionError("cold reader launched a backend")
    subprocess.Popen = forbidden
class Exclude(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if any(fullname == name or fullname.startswith(name + ".") for name in blocked):
            raise AssertionError("old owner imported: " + fullname)
sys.meta_path.insert(0, Exclude())
from autotqft.evidence import category_record as record
root=Path(sys.argv[2]); raw=(root/"input.json").read_bytes(); witness=(root/"source.json").read_bytes()
if sys.argv[1] == "produce":
    from autotqft.backends.category_execution import verify_record
    result=verify_record(raw, braided=False, near_group_source=witness, deadline=time.monotonic()+120)
    assert result.outcome == "PROVED", result.body["checks"]
    record.retain(result,root/"proof.json")
else:
    result=record.reopen(root/"proof.json")
assert result.outcome == "PROVED" and result.input_bytes == raw
assert result.witnesses == {"near_group_source":witness}
assert not any("InvariantArtifact" in name or "InvariantTarget" in name for name in result.sources)
'''
        case = self.cases["v4"]
        source = dict(case["source"], description="untrusted e\u0301 annotation",
                      artifact_id="ignored-not-authority")
        with tempfile.TemporaryDirectory(prefix="autotqft-near-group-isolation-") as directory:
            root = Path(directory)
            RECORD.FILES.write_bytes_new(root / "input.json", input_bytes(case["spec"]))
            # Ordinary, noncanonical JSON formatting is not an artifact identity.
            RECORD.FILES.write_bytes_new(root / "source.json", json.dumps(source, indent=2).encode())
            for phase in ("produce", "read"):
                result = subprocess.run([sys.executable, "-B", "-c", program, phase, str(root)],
                    env=os.environ, capture_output=True, timeout=130)
                self.assertEqual(result.returncode, 0, result.stderr.decode())


if __name__ == "__main__":
    unittest.main()
