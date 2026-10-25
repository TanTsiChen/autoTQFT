"""Scientific reconstruction controls on the independent mathematical/product path."""

import copy
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import category as MATH
from autotqft.backends import category_execution as EXECUTION, julia_process as PROCESS
from autotqft.evidence import category_record as RECORD
from autotqft.completion import representations as REPRESENTATIONS
from autotqft.realization import category_input as CATEGORY_INPUT
from autotqft.evidence import category as CATEGORY_PROOF


HERE = os.path.dirname(os.path.abspath(__file__))


def _reconstruction_input(*, braided=True):
    """Exact Vec(C2), specified without using the producer under examination."""
    return dict(schema="spec@v3", indexing="scalar@v1", labels=["1", "x"], unit="1",
                ring="C2", cat="control",
                N=[["1", "1", "1", 1], ["1", "x", "x", 1],
                   ["x", "1", "x", 1], ["x", "x", "1", 1]],
                F={"x|x|x|x|1|1": {"rat": [1, 1]}},
                R={"x|x|1": {"rat": [1, 1]}} if braided else {},
                unrecognised=[], multiplicity_free=True)


def _reconstruction_verify(spec, *, braided=True):
    """Actual retained-proof operation, not a receipt compatibility adapter."""
    return EXECUTION.verify_record(CI.source_bytes(spec), braided=braided)


class ReconstructionBoundaryTest(unittest.TestCase):
    """Opt-in target obligations; unmet boundaries fail, never xfail or skip.

    These cases exposed the audited implementation's semantic coupling. They
    are selected explicitly for complete-path qualification. Adapt
    call wiring when an owner changes; do not add compatibility code to keep
    these names. See the execution plan's semantic reconstruction acceptance.
    """

    def test_supplied_data_need_no_descriptive_names(self):
        import jsonschema
        from autotqft.evidence import category_contract as contract
        for braided in (False, True):
            for matrix in (False, True):
                with self.subTest(braided=braided, matrix=matrix):
                    spec = (REPRESENTATIONS.alternating_four() if matrix else
                            _reconstruction_input())
                    if matrix:
                        self.assertGreater(max(row[3] for row in spec["N"]), 1)
                    if not braided:
                        spec["R"] = {}
                    del spec["ring"], spec["cat"]
                    before = CI.canonical_bytes(spec)
                    try:
                        contract.complete_input(spec, braided=braided)
                    except jsonschema.ValidationError as exc:
                        raise AssertionError(exc.message) from None
                    execution = _reconstruction_verify(spec, braided=braided)
                    self.assertEqual(execution.outcome, "PROVED")
                    self.assertEqual(CI.loads_source_json(execution.input_bytes), spec)
                    self.assertEqual(CI.canonical_bytes(spec), before)

    def test_completion_binding_ignores_descriptions(self):
        from autotqft.completion import scalar
        child = dict(_reconstruction_input(), ring="another name", cat="another description")
        scalar.validate_presentation(child, "braiding", _reconstruction_input(braided=False))

    def test_completion_binding_uses_fusion_coefficients(self):
        from autotqft.completion import scalar
        parent = _reconstruction_input(braided=False)
        for rows in (list(reversed(parent["N"])), parent["N"] + [["x", "x", "x", 0]]):
            with self.subTest(rows=rows):
                child = dict(_reconstruction_input(), N=rows)
                scalar.validate_presentation(child, "braiding", parent)

    def test_restriction_binding_uses_fusion_coefficients(self):
        from autotqft.completion import subcategory
        parent = _reconstruction_input()
        for rows in (list(reversed(parent["N"])), parent["N"] + [["x", "x", "x", 0]]):
            with self.subTest(rows=rows):
                subcategory.check_restriction(parent, parent["labels"], dict(parent, N=rows))

    def test_composition_needs_no_synthetic_descriptions(self):
        from autotqft.completion import deligne, subcategory
        parent = _reconstruction_input()
        del parent["ring"], parent["cat"]
        unit = dict(schema="spec@v3", indexing="scalar@v1", labels=["u"], unit="u",
                    N=[["u", "u", "u", 1]], F={}, R={},
                    unrecognised=[], multiplicity_free=True)
        for braided in (False, True):
            selected = parent if braided else dict(parent, R={})
            for result in (subcategory.restrict_spec(selected, selected["labels"], braided=braided),
                           deligne.product_spec(selected, unit, braided=braided)):
                with self.subTest(braided=braided, labels=result["labels"]):
                    self.assertNotIn("ring", result)
                    self.assertNotIn("cat", result)
                    self.assertEqual(_reconstruction_verify(result, braided=braided).outcome, "PROVED")

    def test_quantum_group_boundary_ignores_descriptions(self):
        from autotqft.completion import quantum_group
        # Complete A1 level-1 (semion) data. The stub isolates output acceptance,
        # not the correctness or execution of the native q6j construction.
        spec = dict(_reconstruction_input(), labels=["0", "1"], unit="0",
                    ring="independent description", cat="independent description",
                    N=quantum_group.fusion_rows(1),
                    F={"1|1|1|1|0|0": {"rat": [-1, 1]}},
                    R={"1|1|0": {"coeffs": [1, 0, 1],
                       "root_order": "real_imag_lex_exact@v1", "root_index": 2}})
        self.assertEqual(_reconstruction_verify(spec).outcome, "PROVED")
        with mock.patch.object(quantum_group, "_native_spec", return_value=spec):
            self.assertEqual(quantum_group.generate_a1(1), spec)


class ReconstructionScientificControls(unittest.TestCase):
    """Passing preservation controls do not close the target obligations above."""

    def test_exact_positive_and_refuted_associator(self):
        for braided in (False, True):
            spec = _reconstruction_input(braided=braided)
            for named in (spec, dict(spec, ring="renamed", cat="renamed")):
                self.assertEqual(_reconstruction_verify(named, braided=braided).outcome, "PROVED")
            wrong = dict(spec, F={"x|x|x|x|1|1": {"rat": [2, 1]}})
            self.assertEqual(_reconstruction_verify(wrong, braided=braided).outcome, "DISPROVED")

    def test_coordinate_errors_remain_errors(self):
        import jsonschema
        from autotqft.evidence import category_contract as contract
        spec = _reconstruction_input()
        for changed in (dict(spec, F={}),
                        dict(spec, N=spec["N"] + [["x", "x", "x", 0]] * 2),
                        dict(spec, N=spec["N"] + [["unknown", "x", "x", 0]])):
            with self.subTest(changed=changed), self.assertRaises((ValueError, jsonschema.ValidationError)):
                contract.complete_input(changed, braided=True)

    def test_changed_parent_is_not_an_encoding_change(self):
        from autotqft.completion import scalar, subcategory
        parent = _reconstruction_input()
        for changed in (dict(parent, N=parent["N"][:-1]),
                        dict(parent, F={"x|x|x|x|1|1": {"rat": [2, 1]}})):
            with self.subTest(changed=changed):
                with self.assertRaises(ValueError):
                    scalar.validate_presentation(changed, "braiding", dict(parent, R={}))
                with self.assertRaises(ValueError):
                    subcategory.check_restriction(parent, parent["labels"], changed)

    def test_operational_failure_is_not_a_mathematical_verdict(self):
        with mock.patch.object(MATH.SCALAR, "check_fusion_data", side_effect=OSError("control failure")):
            result = MATH.verify(CI.source_bytes(_reconstruction_input()), braided=True)
        self.assertEqual(result.outcome, "UNRESOLVED")

    def test_original_subject_binding_is_not_relaxed(self):
        original = _reconstruction_verify(_reconstruction_input())
        changed = CI.loads_source_json(original.raw)
        changed["body"]["input"] = "e30="
        with self.assertRaisesRegex(ValueError, "original binding"):
            RECORD.CategoryRecord.load(CI.source_bytes(changed))

    def test_product_read_is_independent_of_the_producer(self):
        _exercise_independent_math_and_proof("scalar")


class ReconstructionNativeControls(unittest.TestCase):
    def test_unicode_coordinates_survive_actual_f_and_r_completion(self):
        from autotqft.completion import scalar
        from autotqft.backends.category_execution import verify_record
        self.assertTrue(os.environ.get('JULIA_BIN') and os.environ.get('JULIA_VERIFY_PROJECT'))
        spec = dict(_reconstruction_input(braided=False), F={}, cat='cafe\u0301')
        names = {'1': 'é', 'x': 'e\u0301'}
        spec.update(labels=list(names.values()), unit=names['1'])
        spec['N'] = [[names[a], names[b], names[c], n] for a,b,c,n in spec['N']]
        for mode in ('fusion', 'braiding'):
            output = scalar.run_category_driver(mode, CI.source_bytes(spec), dict(os.environ))
            scalar.validate_category_output(output, mode, spec)
            self.assertTrue(output['complete_presentations'])
            for row in output['complete_presentations']:
                completed = row['spec']
                self.assertEqual(completed['labels'], list(names.values()))
                self.assertEqual(completed['unit'], names['1'])
                result = verify_record(CI.source_bytes(completed), braided=mode == 'braiding')
                self.assertEqual(result.outcome, 'PROVED', result.body['checks'])
            spec = output['complete_presentations'][0]['spec']

    def test_independent_replay_needs_no_transport_descriptions(self):
        from autotqft.verification import independent_scalar_c6 as independent
        self.assertTrue(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                        "select the qualified native environment for this control")
        spec = _reconstruction_input()
        del spec["ring"], spec["cat"]
        parent = dict(spec, R={})
        source = REFERENCE.build("complete-fusion", "spec@v3", CI.canonical_bytes(parent))
        child = dict(spec, N=list(reversed(spec["N"])) + [["x", "x", "x", 0]])
        target = REFERENCE.build("complete-braided", "spec@v3", CI.canonical_bytes(child))
        request = independent.build_input("nameless-independent-replay",
            [{"spec": parent, "presentation": source}],
            [{"spec": child, "presentation": target, "parent_fusion_presentation": source}])
        environment = independent.scrubbed_environment()
        kernel, _ = independent.run_kernel(request, independent.observe_runtime(environment), environment)
        self.assertEqual(kernel["fusion_results"][0]["fusion"]["outcome"], "PROVED")
        self.assertEqual(independent.braided_outcome(kernel["braided_results"][0]), "PROVED")

    def test_nameless_scalar_completion(self):
        from autotqft.completion import scalar
        self.assertTrue(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                        "select the qualified native environment for this control")
        spec = dict(_reconstruction_input(braided=False), F={})
        del spec["ring"], spec["cat"]
        for mode in ("fusion", "braiding"):
            output = scalar.run_category_driver(mode, CI.canonical_bytes(spec), dict(os.environ))
            scalar.validate_category_output(output, mode, spec)
            self.assertTrue(output["complete_presentations"])
            for row in output["complete_presentations"]:
                self.assertNotIn("ring", row["spec"])
                self.assertNotIn("cat", row["spec"])
                self.assertEqual(_reconstruction_verify(row["spec"], braided=mode == "braiding").outcome, "PROVED")
            spec = output["complete_presentations"][0]["spec"]

    def test_genuine_multiplicity_nf_and_nfr(self):
        # This explicitly selected qualification must fail for a missing runtime,
        # not turn its unexercised matrix obligation into a passing skip.
        self.assertTrue(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                        "select the qualified native environment for this control")
        for kind in ("matrix", "subcategory-nf"):
            with self.subTest(kind=kind):
                _exercise_independent_math_and_proof(kind)


class ReconstructionProductBoundaryTest(unittest.TestCase):
    """A complete parent-bound proof needs the ordinary independent product path.

    Opt-in acceptance, not a mandate to retain the current receipt classes.
    Exercise actual inventory, selected-proof and task consumers as well as
    the cold mathematical/product boundary; formal owner receiving is separate.
    """

    def test_complete_parent_bound_products(self):
        self.assertTrue(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                        "select the qualified native environment for this control")
        for kind in ("parent-scalar", "parent-matrix"):
            with self.subTest(kind=kind):
                _exercise_independent_math_and_proof(kind)


def rejects(action, label):
    try:
        action()
    except (OSError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("closed-object executor accepted " + label)


def _exercise_independent_math_and_proof(kind="scalar"):
    """Qualify selected mathematical reuse, not the whole research mainline."""
    # Fresh interpreters matter: an import guard in this test process would
    # miss dependencies already loaded by the ordinary consumer tests above.
    program = r'''
import importlib.abc
import subprocess
import sys
from unittest import mock

phase, kind, destination = sys.argv[1:]
blocked = ("autotqft.search", "autotqft.dshworker", "autotqft.realization",
           "autotqft.evidence.finite_symmetry", "autotqft.verification.closed_object",
           "autotqft.verification.local_batch", "autotqft.verification.receipt")
if phase == "read":
    blocked += ("autotqft.completion", "autotqft.verification.category",
                "autotqft.backends.category_execution")

def forbidden(name):
    return any(name == prefix or name.startswith(prefix + ".") for prefix in blocked)

class WithoutResearchHost(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if forbidden(fullname):
            raise AssertionError("mathematical boundary imported " + fullname)

assert not any(forbidden(name) for name in sys.modules)
sys.meta_path.insert(0, WithoutResearchHost())
from autotqft.evidence import category_record as RECORD
from autotqft.evidence import category as CATEGORY_PROOF
from autotqft.evidence import exact_json as canonical
from autotqft.evidence import reference

profile = "fusion_category" if kind in ("subcategory-nf", "deligne-nf") else "braided_fusion_category"
sizes = {"scalar": (3, 1), "matrix": (4, 2), "pointed-v4": (4, 1),
         "pointed-z2-z4": (8, 1), "pointed-z3-z3": (9, 1), "bicharacter": (4, 1),
         "ty-v4": (5, 1), "ty-e3": (9, 1), "subcategory-scalar": (3, 1),
         "subcategory-matrix": (4, 2), "subcategory-nf": (4, 2), "a1": (2, 1),
         "deligne-scalar": (4, 1), "deligne-matrix": (4, 2),
         "deligne-nf": (4, 2), "deligne-selected": (4, 2),
         "parent-scalar": (3, 1), "parent-matrix": (4, 2)}
if phase == "produce":
    from autotqft.completion import representations, pointed, tambara_yamagami, subcategory, quantum_group
    if kind.startswith("deligne-"):
        from autotqft.completion import deligne
        factor = (pointed.V4.construct([1, 0], 0)["spec"] if kind == "deligne-scalar"
                  else representations.group_representation("a4"))
        unit = dict(schema="spec@v3", indexing="scalar@v1", labels=["u"], unit="u",
                    ring="Vec", cat="Vec", N=[["u", "u", "u", 1]], F={}, R={},
                    multiplicity_free=True, unrecognised=[])
        other = pointed.BICHARACTER.construct([[0, 0], [1, 0]])["spec"] if kind == "deligne-selected" else unit
        selected = [[a, other["unit"]] for a in factor["labels"]] if kind == "deligne-selected" else None
        spec = deligne.product_spec(factor, other, simple_pairs=selected, braided=profile != "fusion_category")
    elif kind in ("scalar", "matrix", "parent-scalar", "parent-matrix") or kind.startswith("subcategory-"):
        spec = (representations.group_representation("dihedral", 3)
                if kind in ("scalar", "subcategory-scalar", "parent-scalar")
                else representations.group_representation("a4"))
        if kind.startswith("subcategory-"):
            if profile == "fusion_category":
                spec["R"] = {}
            spec = subcategory.restrict_spec(spec, spec["labels"], braided=profile != "fusion_category")
    elif kind.startswith("pointed-"):
        operation = {"pointed-v4": pointed.V4, "pointed-z2-z4": pointed.Z2_Z4,
                     "pointed-z3-z3": pointed.Z3_Z3}[kind]
        spec = operation.construct([1, 1], 1)["spec"]
    elif kind == "bicharacter":
        spec = pointed.BICHARACTER.construct([[0, 0], [1, 0]])["spec"]
    elif kind.startswith("ty-"):
        group = tambara_yamagami.V4 if kind == "ty-v4" else tambara_yamagami.E3
        matrix = [[int(i == j) for i in range(group.dimension)] for j in range(group.dimension)]
        spec = tambara_yamagami.braided_elementary_two(
            group, matrix, 1, [1] * group.dimension, 1)["spec"]
    else:
        assert kind == "a1"
        spec = quantum_group.generate_a1(1)
    if profile == "fusion_category":
        spec["R"] = {}
    raw = canonical.source_bytes(spec)
    from autotqft.backends.category_execution import verify_record
    from pathlib import Path
    parent = None
    if kind.startswith("parent-"):
        parent = verify_record(canonical.source_bytes(dict(spec, R={})), braided=False)
        assert parent.outcome == "PROVED"
    record = verify_record(raw, braided=profile != "fusion_category", fusion_parent=parent)
    assert record.outcome == "PROVED", record.body["checks"]
    assert record.input_bytes == raw
    if parent is not None:
        assert record.fusion_parent.raw == parent.raw
    Path(destination).mkdir()
    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("retention launched backend")):
        RECORD.retain(record, Path(destination)/RECORD.FILE)
else:
    from pathlib import Path
    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("reader launched backend")):
        record = RECORD.reopen(Path(destination)/RECORD.FILE)
        product = CATEGORY_PROOF.read(destination)
        assert product["record"].raw == record.raw
spec = canonical.loads_source_json(record.input_bytes)
assert record.outcome == "PROVED"
assert record.scope == ("NF" if profile == "fusion_category" else "NFR")
assert (len(spec["labels"]), max(row[3] for row in spec["N"])) == sizes[kind]
assert not any(forbidden(name) for name in sys.modules)
print(phase + ": " + kind + " independent complete proof PASS")
'''
    with tempfile.TemporaryDirectory(prefix="independent-complete-proof-") as temporary:
        destination = Path(temporary) / "proof"
        for phase in ("produce", "read"):
            before = ({p.name: p.read_bytes() for p in destination.iterdir()}
                      if phase == "read" else None)
            # This bounds a small regression control, not scientific execution.
            result = subprocess.run([sys.executable, "-B", "-c", program,
                                     phase, kind, str(destination)],
                                    capture_output=True, text=True, timeout=180)
            assert result.returncode == 0, result.stdout + result.stderr
            assert f"{phase}: {kind} independent complete proof PASS" in result.stdout
            if before is not None:
                assert before == {p.name: p.read_bytes() for p in destination.iterdir()}
        if kind.startswith("parent-"):
            _exercise_parent_product_consumers(destination)
    print("INDEPENDENT_MATH_AND_PROOF_" + kind.upper() + "_PASS")


def _exercise_parent_product_consumers(destination):
    """The actual consumers read the full child/parent proof, not a new proof."""
    from autotqft.dshworker import Worker
    from autotqft.realization import lattice_task
    from autotqft.search.programs import validate

    original = {p.name: p.read_bytes() for p in destination.iterdir()}
    consumers = destination.parent / "consumers"
    consumers.mkdir()
    brief = consumers / "brief.md"
    brief.write_text("Read complete category data; no physical realization claim.\n")
    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("product consumer launched backend")), \
            mock.patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": str(destination.parent)}):
        product = CATEGORY_PROOF.read(destination)
        proof = product["record"]
        assert proof.fusion_parent is not None
        result_id = product["result_reference"]["artifact_id"]
        refs = list(product["artifact_references"].values())
        assert CATEGORY_PROOF.read_artifacts(destination, refs + refs[:1]) == [
            product["artifact_bytes"][ref["artifact_id"]] for ref in refs + refs[:1]]
        spec = CI.loads_source_json(product["complete_spec_raw"])
        exported = CATEGORY_INPUT.export_category_input(destination)
        assert exported["complete_presentation"] == spec
        assert exported["presentation_summary"]["completeness"] == "complete_N_F_R"
        assert exported["retained_result"] == product["result"]
        worker = Worker(consumers / "inventory", "stacking")
        try:
            inventory = worker.dispatch("stacking.list_retained", {})
            assert inventory["unavailable_inputs"] == []
            assert [r["result_id"] for r in inventory["retained"]] == [result_id]
            if spec["indexing"] == "multiplicity@v2":
                selected = validate._retained_matrix_parent(worker, result_id, "braided_fusion_category")
                assert selected["record"].raw == proof.raw
                comparison = worker.dispatch("stacking.compare_matrix", {
                    "presentation_ids": [result_id] * 2,
                    "categorical_profile": "braided_fusion_category", "seconds": 1})
                assert comparison["outcome"] == "EQUIVALENT", comparison
                worker.checkpoint()
                assert validate.read_matrix_comparison(worker.run_root, comparison)["outcome"] == "EQUIVALENT"
            task = consumers / "task"
            lattice_task.prepare_lattice_task(task, category_root=destination, brief=brief)
            reader = Worker(consumers / "lattice", "lattice-proposal", task)
            try:
                text, offset = [], 0
                while offset is not None:
                    answer = reader.dispatch("lattice-proposal.read", {"resource": "inputs/category.json",
                        "json_path": ["complete_presentation"], "offset": offset})
                    text.append(answer["text"])
                    offset = answer["next_offset"]
                assert CI.loads_exact_json("".join(text)) == spec
            finally:
                reader.close()
            path = destination / RECORD.FILE
            raw = path.read_bytes()
            for damage in ("missing", "changed"):
                try:
                    changed = CI.loads_source_json(raw)
                    if damage == "missing":
                        changed["body"]["fusion_parent"] = None
                    else:
                        parent = CI.loads_source_json(changed["body"]["fusion_parent"].encode())
                        parent["body"]["input"] = "e30="
                        changed["body"]["fusion_parent"] = CI.source_bytes(parent).decode()
                    path.write_bytes(CI.source_bytes(changed))
                    rejects(lambda: CATEGORY_INPUT.export_category_input(destination), damage + " retained parent")
                    damaged = worker.dispatch("stacking.list_retained", {})
                    assert damaged["retained"] == [] and len(damaged["unavailable_inputs"]) == 1, damaged
                    if spec["indexing"] == "multiplicity@v2":
                        rejects(lambda: validate.read_matrix_comparison(worker.run_root, comparison),
                                damage + " selected comparison parent")
                finally:
                    path.write_bytes(raw)
        finally:
            worker.close()
    assert original == {p.name: p.read_bytes() for p in destination.iterdir()}


def _exercise_python_scalar():
    scalar = MATH.SCALAR
    spec = REPRESENTATIONS.group_representation("dihedral", 3)
    raw = CI.source_bytes(spec)
    parsed = scalar.selected_presentation(raw)
    def run(value):
        encoded = CI.canonical_bytes(value)
        return {"outcome": MATH.verify(encoded, braided=True, environment={}).outcome}
    with mock.patch.object(PROCESS, "resolve_configured_julia_process",
            side_effect=AssertionError("selected Python math invoked native")), \
            mock.patch.object(scalar, "check_fusion_data", wraps=scalar.check_fusion_data) as fusion:
        kernel = run(spec)
        assert fusion.call_count == 1 and kernel["outcome"] == "PROVED"
        for table in ("F", "R"):
            broken = copy.deepcopy(spec)
            if table == "F":
                a = next(x for x in spec["labels"] if x != spec["unit"])
                key = "|".join((a,parsed["dual"][a],a,a,spec["unit"],spec["unit"]))
            else:
                key = next(iter(spec["R"]))
            broken[table][key] = {"rat": [0,1]}
            assert run(broken)["outcome"] == "DISPROVED"
            missing = copy.deepcopy(spec)
            del missing[table][key]
            assert scalar.selected_presentation(CI.canonical_bytes(missing)) is None
        dense = copy.deepcopy(spec)
        n = {(a,b,c):value for a,b,c,value in spec["N"]}
        dense["N"] = [[a,b,c,n.get((a,b,c),0)] for a in spec["labels"]
                      for b in spec["labels"] for c in spec["labels"]]
        assert run(dense) == kernel
        with mock.patch.object(scalar.NF, "Field", side_effect=scalar.NF.FieldConstructionError("injected")):
            assert run(spec)["outcome"] == "UNRESOLVED"
        with mock.patch.object(scalar, "check_fusion_data", side_effect=ValueError("injected")):
            assert run(spec)["outcome"] == "UNRESOLVED"
        with mock.patch.object(scalar, "check_fusion_data", side_effect=MemoryError("injected")):
            assert run(spec)["outcome"] == "UNRESOLVED"
    assert CI.canonical_bytes(spec) == raw
    double = REPRESENTATIONS.quantum_double()
    parsed = scalar.selected_presentation(CI.canonical_bytes(double))
    assert parsed is not None
    with mock.patch("subprocess.Popen", side_effect=AssertionError("quadratic primary invoked native")):
        assert run(double)["outcome"] == "PROVED"
        for table in ("F", "R"):
            broken = copy.deepcopy(double)
            a = next(x for x in double["labels"] if x != double["unit"])
            key = ("|".join((a,parsed["dual"][a],a,a,double["unit"],double["unit"]))
                   if table == "F" else next(iter(double["R"])))
            broken[table][key] = {"rat": [0,1]}
            assert run(broken)["outcome"] == "DISPROVED"
            del broken[table][key]
            assert scalar.selected_presentation(CI.canonical_bytes(broken)) is None
    changed_phase = copy.deepcopy(double)
    changed_phase["R"][next(iter(changed_phase["R"]))] = scalar.NF.serialize(scalar.sympy.I)
    # Q(sqrt(-3), i) is inside the qualified Q(zeta_24) arithmetic domain.
    # Arithmetic selection is not scientific acceptance of the changed R.
    assert scalar.selected_presentation(CI.canonical_bytes(changed_phase)) is not None
    with mock.patch.object(PROCESS, "resolve_configured_julia_process",
            side_effect=AssertionError("admitted phase invoked native")):
        assert run(changed_phase)["outcome"] == "DISPROVED"
    outside = copy.deepcopy(double)
    outside["R"][next(iter(outside["R"]))] = scalar.NF.serialize(scalar.sympy.sqrt(5))
    assert scalar.selected_presentation(CI.canonical_bytes(outside)) is None
    with mock.patch.object(PROCESS, "resolve_configured_julia_process",
            side_effect=AssertionError("selected rational rank 7--9 math invoked native")):
        for order in (8, 10, 11, 12):
            rational = REPRESENTATIONS.group_representation("dihedral", order)
            parsed = scalar.selected_presentation(CI.canonical_bytes(rational))
            assert parsed is not None and run(rational)["outcome"] == "PROVED"
            for table in ("F", "R"):
                broken = copy.deepcopy(rational)
                a = next(x for x in rational["labels"] if x != rational["unit"])
                key = ("|".join((a,parsed["dual"][a],a,a,rational["unit"],rational["unit"]))
                       if table == "F" else next(iter(rational["R"])))
                broken[table][key] = {"rat": [0,1]}
                assert run(broken)["outcome"] == "DISPROVED"
                del broken[table][key]
                assert scalar.selected_presentation(CI.canonical_bytes(broken)) is None
    for invalid in (b"{}", b"not json", b'{} {"extra":true}', b"\xff"):
        assert scalar.selected_presentation(invalid) is None
    from autotqft.search import pointed_quadratic as Q
    with mock.patch.object(PROCESS, "resolve_configured_julia_process",
            side_effect=AssertionError("selected pointed math invoked native")):
        for constructor in (Q.V4, Q.Z2_Z4, Q.Z3_Z3):
            pointed = constructor.construct(constructor.all_parameters()[-1])["body"]["spec"]
            assert scalar.selected_presentation(CI.canonical_bytes(pointed)) is not None
            assert run(pointed)["outcome"] == "PROVED"
            for table in ("F", "R"):
                broken = copy.deepcopy(pointed)
                key = next(iter(broken[table]))
                broken[table][key] = scalar.NF.serialize(-scalar.NF.decode(broken[table][key]))
                assert scalar.selected_presentation(CI.canonical_bytes(broken)) is not None
                assert run(broken)["outcome"] == "DISPROVED"
        # A different exact field is native input, never a negative category.
        outside = copy.deepcopy(pointed)
        outside["R"][next(iter(outside["R"]))] = scalar.NF.serialize(
            scalar.sympy.exp(2 * scalar.sympy.pi * scalar.sympy.I / 5))
        assert scalar.selected_presentation(CI.canonical_bytes(outside)) is None
    print("PYTHON_SCALAR_COMPLETE_NEGATIVE_AND_FAILURE_CONTROLS_PASS")


def _exercise_matrix_cli():
    from autotqft.evidence import category_record as RECORD
    with tempfile.TemporaryDirectory(prefix="closed-matrix-cli-") as temporary:
        root = Path(temporary)
        spec = root / "a4.spec.json"
        spec.write_bytes(CI.canonical_bytes(REPRESENTATIONS.group_representation("a4")))
        raw = spec.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        assert document["indexing"] == "multiplicity@v2"
        assert max(row[3] for row in document["N"]) == 2
        assert (len(document["N"]), len(document["F"]), len(document["R"])) == (19, 123, 15)
        nf_spec = root / "a4.nf.json"
        nf_spec.write_bytes(CI.source_bytes(dict(document, R={})))
        command = [sys.executable, "-B", "-m", "autotqft.evidence.category"]
        complete = subprocess.run(command + ["verify", str(nf_spec), str(root / "verified"), "--scope", "NF"],
                                  check=False, capture_output=True)
        assert complete.returncode == 0, complete.stdout + complete.stderr
        summary = CI.loads_exact_json(complete.stdout.decode("utf-8"))
        assert summary == {"category_record": RECORD.FILE, "verification_outcome": "PROVED", "scope": "NF",
                           "checks": RECORD.reopen(root / "verified" / RECORD.FILE).checks}
        events = [CI.loads_source_json(line)
                  for line in complete.stderr.splitlines()
                  if line.startswith(b"{")]
        assert any(event["phase"] == "MATRIX_PENTAGON" and event["state"] == "RETURNED"
                   and event["completed"] == event["total"] == 1846 for event in events)
        replay = subprocess.run(command + ["reopen", str(root / "verified")],
                                check=True, capture_output=True)
        replayed = CI.loads_exact_json(replay.stdout.decode("utf-8"))
        assert replayed == summary
        assert not replay.stderr and spec.read_bytes() == raw
        assert RECORD.reopen(root / "verified" / RECORD.FILE).scope == "NF"
        braided = subprocess.run(command + ["verify", str(spec), str(root / "braided"),
            "--scope", "NFR", "--fusion-parent", str(root / "verified")], check=True, capture_output=True)
        record = RECORD.reopen(root / "braided" / RECORD.FILE)
        assert CI.loads_exact_json(braided.stdout.decode("utf-8")) == {
            "category_record": RECORD.FILE, "verification_outcome": "PROVED", "scope": "NFR",
            "checks": record.checks}
        assert record.scope == "NFR" and len(record.checks) == 3
        assert record.fusion_parent.raw == (root / "verified" / RECORD.FILE).read_bytes()
        spec.unlink()
        nf_spec.unlink()
        # The actual consumer needs only the original proof, not a candidate,
        # Worker, constructor, source input, current implementation or backend.
        with mock.patch("subprocess.Popen", side_effect=AssertionError("matrix reader ran a process")), \
                mock.patch.dict(sys.modules, {"autotqft.verification.closed_object": None}):
            for name, completeness in (("verified", "complete_N_F"), ("braided", "complete_N_F_R")):
                archive = root / name
                original = {p.name: p.read_bytes() for p in archive.iterdir()}
                view = CATEGORY_INPUT.export_category_input(archive)
                assert view["complete_presentation"] == (dict(document, R={}) if name == "verified" else document)
                assert view["presentation_summary"]["completeness"] == completeness
                assert original == {p.name: p.read_bytes() for p in archive.iterdir()}
        malformed = root / "malformed.json"
        malformed.write_bytes(b"{}")
        failure = subprocess.run(command + ["verify", str(malformed), str(root / "invalid"), "--scope", "NF"],
                                 check=False, capture_output=True)
        assert failure.returncode == 2
        invalid = RECORD.reopen(root / "invalid" / RECORD.FILE)
        assert invalid.outcome == "INPUT_INVALID"
        assert CI.loads_exact_json(failure.stdout.decode("utf-8"))["checks"] == invalid.checks
        rejects(lambda: CATEGORY_INPUT.export_category_input(root / "invalid"), "nonproof as a category")


def main():
    for kind in ("scalar", "pointed-v4", "bicharacter", "subcategory-scalar", "deligne-scalar"):
        _exercise_independent_math_and_proof(kind)
    _exercise_python_scalar()
    print("CURRENT_COMPLETE_MATH_AND_PRODUCT_CONTROLS_PASS")


if __name__ == "__main__":
    main()
