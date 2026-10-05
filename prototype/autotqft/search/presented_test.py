"""Complete untrusted scalar/matrix N/F(/R) through existing stage owners.

The two profiles bind complete N/F or N/F/R independently of scalar/matrix
indexing. These controls check exact input accounting and the shared scientific
chain: a semion reaches retained identity, an incorrect associator is DISPROVED,
and operational failures remain nonresults.
"""

from __future__ import annotations

import contextlib
import io
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

from autotqft.search import execution as EXECUTION
from autotqft.evidence import finite_symmetry_test as ARCHIVE
from autotqft.verification import closed_object as CLOSED
from autotqft.completion import ConstructionUnsupported
from autotqft.search import execution as COMPLETION
from autotqft.evidence import category_contract as CONTRACT
from autotqft.evidence import exact_json as CI
from autotqft.evidence import finite_symmetry as RESULT
from autotqft.search import candidate as CANDIDATE
from autotqft.search.presented import FUSION, BRAIDED
from autotqft.search.programs import validate as VALIDATE

METHOD = {"method_id": "cyclic-pointed", "version_id": "method-version-sha256-" + "a" * 64,
          "source_sha256": "b" * 64, "statement_sha256": "c" * 64, "origin": "generated-method"}


def z2(*, semion=False, wrong_associator=False):
    unit, x = "1", "x"
    return {"schema": "spec@v3", "indexing": "scalar@v1", "labels": [unit, x], "unit": unit,
            "ring": "Z2", "cat": "Z2-presented",
            "N": [[unit, unit, unit, 1], [unit, x, x, 1], [x, unit, x, 1], [x, x, unit, 1]],
            "F": {"|".join((x,) * 4 + (unit,) * 2): {"rat": [-1 if (semion or wrong_associator) else 1, 1]}},
            "R": {"|".join((x, x, unit)): (
                {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2}
                if semion else {"rat": [1, 1]})},
            "unrecognised": [], "multiplicity_free": True}


def cyclic_trivial(n):
    """The complete pointed presentation of Z_n with trivial associator and braiding."""
    labels = [str(i) for i in range(n)]
    nonunit = labels[1:]
    F = {"|".join((a, b, c, str((int(a) + int(b) + int(c)) % n), str((int(a) + int(b)) % n), str((int(b) + int(c)) % n))): {"rat": [1, 1]}
         for a in nonunit for b in nonunit for c in nonunit}
    R = {"|".join((a, b, str((int(a) + int(b)) % n))): {"rat": [1, 1]} for a in nonunit for b in nonunit}
    return {"schema": "spec@v3", "indexing": "scalar@v1", "labels": labels, "unit": "0", "ring": "Z%d" % n,
            "cat": "cyclic-trivial", "N": [[a, b, str((int(a) + int(b)) % n), 1] for a in labels for b in labels],
            "F": F, "R": R, "unrecognised": [], "multiplicity_free": True}


def write_candidate(root, stem, parameter, ruleset="dsh-generated-method@v1:test"):
    (root / (stem + "-parameter.json")).write_bytes(CI.canonical_bytes(parameter))
    envelope = CANDIDATE.build_parameter_candidate(
        os.fspath(root), stem + "-parameter.json", parameter["schema"],
        "symmetry_coordinate", "untrusted_worker", ruleset,
        presentation_profile=parameter["body"]["spec"]["indexing"],
        blocking_profile=("fusion_category" if parameter["body"]["requested_output"] ==
                          FUSION.PRESENTATION_PROFILE else "braided_fusion_category"))
    (root / (stem + "-candidate.json")).write_bytes(CI.canonical_bytes(envelope))
    return envelope


def run_cli(parameter, output):
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
        status = EXECUTION.main([os.fspath(parameter), os.fspath(output)])
    return status, CI.loads_exact_json(stdout.getvalue())


def matrix_subcategory_parameter():
    """A complete Vec(Z2) matrix presentation with untrusted basis data."""
    spec = z2()
    spec.update(indexing="multiplicity@v2",
                F={key + "|1|1|1|1": value for key, value in spec["F"].items()},
                R={key + "|1|1": value for key, value in spec["R"].items()})
    one = {"rat": [1, 1]}
    data = {"group": {}, "simple_modules": [
        {"label": a, "vector_space_dimension": 1} for a in spec["labels"]],
        "fusion_basis": {"indexing": "multiplicity@v2", "channels": [
            {"labels": [a, b, c], "injections": [[[one]]], "coordinate_metric": [[one]]}
            for a, b, c, _ in spec["N"]],
            "object_gram_matrices": {a: [[one]] for a in spec["labels"]}}}
    return COMPLETION.SUBCATEGORY.BRAIDED.build_parameter(
        "parent", spec, spec["labels"], representation_data=data)


class StructuredProofCLITest(unittest.TestCase):
    def test_null_optional_witnesses_reach_complete_proof_and_export(self):
        from autotqft.realization.category_input import export_category_input
        names = ("splitting_basis", "coefficient_coordinates", "near_group_source")
        for presentation, spec in ((FUSION, dict(z2(), R={})), (BRAIDED, z2(semion=True))):
            for fields in tuple((name,) for name in names) + (names,):
                with self.subTest(profile=presentation.name, fields=fields), tempfile.TemporaryDirectory() as tmp:
                    parameter = presentation.build_parameter(METHOD, {}, spec)
                    parameter["body"].update(dict.fromkeys(fields))
                    presentation.validate_parameter(parameter)
                    original = CI.canonical_bytes(parameter)
                    source, output = Path(tmp) / "parameter.json", Path(tmp) / "proof"
                    source.write_bytes(original)
                    status, result = run_cli(source, output)
                    self.assertEqual((status, result["verification_outcome"]), (0, "PROVED"))
                    proof = CLOSED.reopen_closed_execution(output)
                    self.assertEqual(CLOSED.read_presentation_inputs(proof), {"spec": spec})
                    self.assertEqual(export_category_input(output)["complete_presentation"], spec)
                    self.assertEqual(source.read_bytes(), original)

    def test_optional_shape_preserves_actual_witnesses_and_refuses_conflicts(self):
        spec = matrix_subcategory_parameter()["body"]["parent"]["spec"]
        for name in ("splitting_basis", "coefficient_coordinates", "near_group_source"):
            with self.subTest(name=name):
                self.assertEqual(CONTRACT.complete_input({"spec": z2(), name: None}, braided=True), (z2(), {}))
                self.assertEqual(CONTRACT.complete_input({"spec": spec, name: {}}, braided=True), (spec, {name: {}}))
                for value in (False, 0, "", [], [None]):
                    with self.assertRaises(ValueError):
                        CONTRACT.complete_input({"spec": spec, name: value}, braided=True)
                with self.assertRaises(ValueError):
                    CONTRACT.complete_input({"spec": z2(), name: {}}, braided=True)
        for extra in ({"unknown": None}, {"splitting_basis": {}, "near_group_source": {}}):
            with self.assertRaises(ValueError):
                CONTRACT.complete_input({"spec": spec, **extra}, braided=True)

    def test_explicit_coherence_input_precedes_optional_constructed_basis(self):
        parameter = matrix_subcategory_parameter()
        spec, _, construction, original = EXECUTION.resolve_parameter(parameter)
        basis = original["splitting_basis"]
        self.assertIsInstance(basis, dict)
        # Resolution selects inputs; deliberately untrusted objects below
        # must still be checked by the verifier, not accepted as proofs here.
        for supplied, expected in (({"splitting_basis": None}, original),
                ({"splitting_basis": {}}, {"splitting_basis": {}}),
                ({"near_group_source": {}, "splitting_basis": None}, {"near_group_source": {}})):
            changed = CI.copy_exact(parameter)
            changed["body"].update(supplied)
            self.assertEqual(EXECUTION.resolve_parameter(changed)[3], expected)
        information = dict(construction["body"], splitting_basis=None)
        self.assertEqual(EXECUTION.CONSTRUCTION.splitting_basis(spec, information), basis)
        with self.assertRaisesRegex(ValueError, "one complete coherence witness"):
            EXECUTION.resolve_parameter(dict(parameter, body={**parameter["body"],
                "splitting_basis": {}, "near_group_source": {}}))

    @unittest.skipUnless(os.environ.get("AUTOTQFT_TEST_NATIVE_OBJECT_VERIFY") == "1",
                         "requires the configured native exact-verifier control")
    def test_constructed_basis_and_null_source_reopen_without_reselection(self):
        parameter = matrix_subcategory_parameter()
        parameter["body"].update(splitting_basis=None, coefficient_coordinates=None, near_group_source=None)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            name, envelope = ARCHIVE._write_source(root, "input", parameter,
                COMPLETION.SUBCATEGORY.BRAIDED, "untrusted_worker", "optional-input-control")
            record = {"artifact": name, "candidate_record_id": envelope["candidate_record_id"]}
            attempt = SimpleNamespace()
            output = root / "verification/0001"
            output.parent.mkdir()
            VALIDATE._verify_input(record, root, output, attempt)
            self.assertEqual(attempt.execution.receipt["body"]["outcome"], "PROVED")
            validation = {"complete_verification_root": "verification/0001",
                          "parameter_reference": attempt.parameter_reference}
            original = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            with patch.object(EXECUTION, "resolve_parameter", side_effect=AssertionError("reselected input")), \
                    patch.object(CONTRACT, "validate_complete_spec_v3", side_effect=AssertionError("fresh intake")), \
                    patch("subprocess.Popen", side_effect=AssertionError("reexecuted proof")):
                proof = CLOSED.reopen_closed_execution(output)
                inputs = VALIDATE.read_validation_input(record, validation, root, proof)
                self.assertIn("splitting_basis", inputs)
                self.assertNotIn("near_group_source", inputs)
            self.assertEqual(original, {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()})

    def test_construct_once_and_read_without_archive_or_research_host(self):
        from autotqft.search.pointed_quadratic import BICHARACTER
        from autotqft.evidence import construction
        parameter = BICHARACTER.all_parameters()[0]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root / "parameter.json", root / "proof"
            source.write_bytes(CI.canonical_bytes(parameter))
            # A fresh interpreter establishes that this producer does not need
            # the retired archive or Worker, independently of test imports.
            cold = subprocess.run([sys.executable, "-B", "-c", """
import sys
from autotqft.search import execution
assert execution.main(sys.argv[1:]) == 0
assert not any(name in sys.modules for name in (
    'autotqft.evidence.finite_symmetry', 'autotqft.evidence.finite_symmetry_test',
    'autotqft.dshworker'))
""", str(source), str(output)], capture_output=True, text=True, timeout=60)
            self.assertEqual(cold.returncode, 0, cold.stderr)
            summary = CI.loads_exact_json(cold.stdout)
            self.assertEqual(summary["verification_outcome"], "PROVED")
            self.assertFalse(summary["category_identity_computed"])
            proof = CLOSED.reopen_closed_execution(output)
            spec = CLOSED.read_presentation_inputs(proof)["spec"]
            self.assertEqual(spec, BICHARACTER.construct(parameter)["body"]["spec"])
            information, _ref, _raw = construction.read(output, proof)
            self.assertNotIn("spec", information["information"])
            self.assertFalse((output / "RESULT.json").exists())
            source.unlink()  # This proof does not require the research input.
            original = {p.name: p.read_bytes() for p in output.iterdir()}
            read = subprocess.run([sys.executable, "-B", "-c", """
import sys
from autotqft.realization.category_input import export_category_input
view = export_category_input(sys.argv[1])
assert view['presentation_summary']['completeness'] == 'complete_N_F_R'
assert not any(name in sys.modules for name in (
    'autotqft.search.execution', 'autotqft.search.candidate',
    'autotqft.evidence.finite_symmetry', 'autotqft.dshworker'))
""", str(output)], capture_output=True, text=True, timeout=30)
            self.assertEqual(read.returncode, 0, read.stderr)
            self.assertEqual(original, {p.name: p.read_bytes() for p in output.iterdir()})

    def test_supplied_profiles_and_original_auxiliary_inputs(self):
        from autotqft.realization.category_input import export_category_input
        for presentation, spec, completeness in (
                (FUSION, dict(z2(), R={}), "complete_N_F"),
                (BRAIDED, z2(semion=True), "complete_N_F_R")):
            with self.subTest(profile=completeness), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source, output = root / "parameter.json", root / "proof"
                source.write_bytes(CI.canonical_bytes(presentation.build_parameter(METHOD, {}, spec)))
                with patch.object(EXECUTION, "complete_parameter", side_effect=AssertionError("constructor")), \
                        patch.object(CLOSED, "execute_closed_presentation", wraps=CLOSED.execute_closed_presentation) as verify:
                    status, summary = run_cli(source, output)
                self.assertEqual(status, 0, summary)
                self.assertEqual(verify.call_count, 1)
                proof = CLOSED.reopen_closed_execution(output)
                self.assertEqual(CLOSED.read_presentation_inputs(proof), {"spec": spec})
                self.assertEqual(export_category_input(output)["presentation_summary"]["completeness"], completeness)
                self.assertFalse((output / "CONSTRUCTION.json").exists())

    def test_auxiliary_routing_does_not_turn_untrusted_witnesses_into_proof(self):
        spec = PresentedMatrixTest.fusion_spec()
        # Isolate the caller boundary, not a mathematical verdict. Each
        # witness still has to be checked by the real complete verifier.
        for auxiliary in (
                {"splitting_basis": {"simple_modules": [], "fusion_basis": {}},
                 "coefficient_coordinates": {"fields": [], "values": []}},
                {"near_group_source": {"schema": CLOSED.NEAR_GROUP_SOURCE_SCHEMAS[0]},
                 "coefficient_coordinates": {"fields": [], "values": []}}):
            with self.subTest(auxiliary=tuple(auxiliary)), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source, output = root / "parameter.json", root / "proof"
                source.write_bytes(CI.canonical_bytes(FUSION.build_parameter(METHOD, {}, spec, **auxiliary)))
                error = RuntimeError("boundary-only sentinel")
                with patch.object(CLOSED, "execute_closed_presentation", side_effect=error) as execute, \
                        self.assertRaises(RuntimeError) as caught:
                    run_cli(source, output)
                self.assertIs(caught.exception, error)
                call = execute.call_args
                self.assertEqual(call.args[1], CI.canonical_bytes(spec))
                self.assertEqual(call.args[2], "fusion_category")
                for key, argument in (("splitting_basis", "splitting_basis_raw"),
                                      ("coefficient_coordinates", "coefficient_home_raw"),
                                      ("near_group_source", "near_group_source_raw")):
                    if key in auxiliary:
                        self.assertEqual(call.kwargs[argument], CI.canonical_bytes(auxiliary[key]))
                    else:
                        self.assertNotIn(argument, call.kwargs)
                self.assertFalse(output.exists())

    @unittest.skipUnless(os.environ.get("AUTOTQFT_TEST_NATIVE_OBJECT_VERIFY") == "1",
                         "requires the configured native exact-verifier control")
    def test_native_genuine_multiplicity_complete_product(self):
        spec = PresentedMatrixTest.fusion_spec()
        self.assertGreater(max(row[3] for row in spec["N"]), 1)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root / "parameter.json", root / "proof"
            source.write_bytes(CI.canonical_bytes(FUSION.build_parameter(METHOD, {}, spec)))
            status, summary = run_cli(source, output)
            self.assertEqual(status, 0, summary)
            proof = CLOSED.reopen_closed_execution(output)
            self.assertEqual(proof.receipt["body"]["proposition_profile"], "fusion-category-validity@v1")
            self.assertEqual(CLOSED.read_presentation_inputs(proof), {"spec": spec})
            self.assertFalse(summary["category_identity_computed"])

    def test_output_refusal_precedes_construction(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "existing").mkdir()
            (root / "alias").symlink_to(root / "existing", target_is_directory=True)
            targets = (root / "existing", root / "missing" / "proof", root / "alias" / "proof",
                       Path(__file__).resolve().parents[3] / "kb" / "must-not-write-cli-proof")
            for output in targets:
                with self.subTest(output=output.name), \
                        patch.object(EXECUTION, "resolve_parameter", side_effect=AssertionError("construction")), \
                        self.assertRaises(ValueError):
                    run_cli(root / "unread-parameter.json", output)

    def test_operational_failures_and_interruptions_are_not_refutations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "parameter.json"
            source.write_bytes(CI.canonical_bytes(BRAIDED.build_parameter(METHOD, {}, z2())))
            for failure in (MemoryError("resource"), RuntimeError("backend"), KeyboardInterrupt(), SystemExit(2)):
                with self.subTest(failure=type(failure).__name__), \
                        patch.object(CLOSED, "execute_closed_presentation", side_effect=failure), \
                        self.assertRaises(type(failure)) as caught:
                    run_cli(source, root / "proof")
                self.assertIs(caught.exception, failure)
                self.assertFalse((root / "proof").exists())

    def test_optional_construction_failure_leaves_complete_proof(self):
        from autotqft.evidence import construction
        from autotqft.search.pointed_quadratic import BICHARACTER
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root / "parameter.json", root / "proof"
            source.write_bytes(CI.canonical_bytes(BICHARACTER.all_parameters()[0]))
            with patch.object(construction, "retain", side_effect=OSError("optional record failed")), \
                    self.assertRaises(OSError):
                run_cli(source, output)
            self.assertEqual(CLOSED.reopen_closed_execution(output).receipt["body"]["outcome"], "PROVED")
            self.assertFalse((output / "CONSTRUCTION.json").exists())

    def test_progress_is_operational_and_best_effort(self):
        stream = io.StringIO()
        with contextlib.redirect_stderr(stream):
            self.assertEqual(EXECUTION._observed("TEST", "test operation", lambda: 3), 3)
        events = [CI.loads_exact_json(line.removeprefix("AUTOTQFT_PROGRESS "))
                  for line in stream.getvalue().splitlines()]
        self.assertEqual([row["state"] for row in events], ["STARTED", "RETURNED"])
        self.assertTrue(all(not row["scientific_authority"] for row in events))
        with patch.object(EXECUTION.sys.stderr, "write", side_effect=OSError("closed observer")):
            self.assertEqual(EXECUTION._observed("TEST", "test operation", lambda: 3), 3)


class PresentedScalarTest(unittest.TestCase):
    def test_parameter_contract_round_trip(self):
        parameter = BRAIDED.build_parameter(METHOD, {"n": 2, "semion": True}, z2(semion=True))
        self.assertEqual(parameter["schema"], BRAIDED.PARAMETER_SCHEMA)
        self.assertEqual(BRAIDED.validate_parameter(parameter), parameter)
        self.assertNotIn("parameter_id", parameter)
        self.assertNotIn("stratum_id", parameter["body"])
        # Complete inputs are not mathematical constructors or catalogue routes.
        for presentation in (FUSION, BRAIDED):
            self.assertNotIn(presentation.PARAMETER_SCHEMA, COMPLETION.FAMILIES)
            self.assertFalse(hasattr(presentation, "construct"))
        # Method input is untrusted data, not a self-sealed experiment record.
        altered = CI.loads_canonical_document(CI.canonical_bytes(parameter))
        altered["body"]["input_parameters"]["n"] = 3
        self.assertEqual(BRAIDED.validate_parameter(altered), altered)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            envelope = write_candidate(root, "bound", parameter)
            (root / "bound-parameter.json").write_bytes(CI.canonical_bytes(altered))
            with self.assertRaisesRegex(ValueError, "bytes changed"):
                CANDIDATE.load_parameter_candidate(envelope, root=root)

    def test_refusals_precede_any_candidate(self):
        with self.assertRaises(CANDIDATE.ParameterRejected) as rejected:
            incomplete = z2()
            incomplete["F"] = {}
            BRAIDED.build_parameter(METHOD, {}, incomplete)
        failure = rejected.exception.__cause__
        self.assertIsInstance(failure, CONTRACT.IncompletePresentation)
        self.assertEqual(failure.coordinate_diagnostics, {
            "F": {"missing_count": 1, "missing_examples": ["x|x|x|x|1|1"]}})
        with self.assertRaisesRegex(ValueError, "must be a JSON object"):
            BRAIDED.build_parameter(METHOD, {}, [1, 2])
        for broken in (dict(METHOD, origin="human"), {k: v for k, v in METHOD.items() if k != "origin"},
                       dict(METHOD, method_id="")):
            with self.assertRaises(ValueError):
                BRAIDED.build_parameter(broken, {}, z2())
        with self.assertRaisesRegex(ValueError, "JSON object"):
            BRAIDED.build_parameter(METHOD, ["not", "an", "object"], z2())
        BRAIDED.build_parameter(METHOD, {"pad": "x" * 20000}, z2())

    def test_real_vertical_and_mathematical_counterexample(self):
        """The shared operations return a complete category or a bound DISPROVED result."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "candidates"
            root.mkdir()
            write_candidate(root, "semion", BRAIDED.build_parameter(METHOD, {"n": 2, "semion": True}, z2(semion=True)))
            output = Path(tmp) / "semion-output"
            with patch.object(COMPLETION, "complete_parameter", side_effect=AssertionError("complete data invoked constructor")):
                summary = ARCHIVE.write_archive("semion-candidate.json", source_root=os.fspath(root),
                                          output_directory=os.fspath(output))
            self.assertEqual(summary["disposition"], "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
            self.assertEqual(RESULT.reopen(output), summary)
            inspected = RESULT.inspect_retained_result(output, summary)
            self.assertNotIn("constructor_route", inspected["result"]["body"])
            self.assertNotIn("construction", inspected["result"]["body"]["artifacts"])
            self.assertNotIn("construction_data", inspected)
            self.assertFalse((output / "CONSTRUCTION.json").exists())
            self.assertEqual(inspected["construction_artifacts"]["availability"], "not_recorded")
            self.assertEqual(inspected["result"]["body"]["parameter_schema"], BRAIDED.PARAMETER_SCHEMA)
            self.assertEqual(CI.loads_canonical_document(inspected["source_parameter_raw"])["body"]["method"], METHOD)
            self.assertEqual(inspected["complete_spec_raw"], CI.canonical_bytes(z2(semion=True)))
            write_candidate(root, "wrong", BRAIDED.build_parameter(METHOD, {"n": 2, "wrong": True}, z2(wrong_associator=True)))
            status, summary = run_cli(root / "wrong-parameter.json", Path(tmp) / "wrong-output")
            self.assertEqual(status, 2)
            self.assertEqual(summary["verification_outcome"], "DISPROVED")
            self.assertEqual(CLOSED.reopen_closed_execution(Path(tmp) / "wrong-output").receipt["body"]["outcome"], "DISPROVED")

    def test_original_presented_construction_reads_without_producer(self):
        """Old recorded provenance is readable; new output does not recreate it."""
        from autotqft.realization.category_input import export_category_input

        def recorded_construction(source, mode):
            spec = source["parameter"]["body"]["spec"]
            return ARCHIVE.prepare_presentation(source, spec, BRAIDED.PRESENTATION_PROFILE, mode,
                construction={"schema": "symmetry-presented-braided-construction@v1-candidate", "body": {
                    "constructor_route": "presented-braided-passthrough-constructor@v1",
                    "structural_checks": {"rank": len(spec["labels"]), "passthrough": True}, "spec": spec}})

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_candidate(root, "input", BRAIDED.build_parameter(METHOD, {}, z2()))
            old, current = root / "original", root / "current"
            with patch.object(ARCHIVE, "complete", side_effect=recorded_construction):
                previous = ARCHIVE.write_archive("input-candidate.json", source_root=root, output_directory=old)
            original = {p.name: p.read_bytes() for p in old.iterdir()}
            self.assertIn("CONSTRUCTION.json", original)
            ARCHIVE.write_archive("input-candidate.json", source_root=root, output_directory=current)
            with patch.object(BRAIDED, "validate_parameter", side_effect=AssertionError("read uses current intake")), \
                    patch("subprocess.Popen", side_effect=AssertionError("read reexecutes algebra")):
                self.assertEqual(RESULT.reopen(old), previous)
                old_view, new_view = export_category_input(old), export_category_input(current)
                for field in ("complete_presentation", "source_candidate", "source_parameter", "presentation_summary"):
                    self.assertEqual(old_view[field], new_view[field])
                self.assertEqual(old_view["retained_result"]["body"]["artifacts"]["verification_receipt"],
                                 new_view["retained_result"]["body"]["artifacts"]["verification_receipt"])
            self.assertFalse((current / "CONSTRUCTION.json").exists())
            self.assertEqual(original, {p.name: p.read_bytes() for p in old.iterdir()})

    def test_fresh_incomplete_input_stops_before_verification(self):
        parameter = BRAIDED.build_parameter(METHOD, {}, z2())
        parameter["body"]["spec"]["F"] = {}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_candidate(root, "input", parameter)
            with patch.object(CLOSED, "execute_closed_presentation", side_effect=AssertionError("incomplete data reached verifier")), \
                    patch.object(COMPLETION, "complete_parameter", side_effect=AssertionError("incomplete data invoked solver")), \
                    self.assertRaises(CANDIDATE.ParameterRejected):
                run_cli(root / "input-parameter.json", root / "category")
            self.assertFalse((root / "category").exists())

    def test_task_attachments_follow_result_type_not_construction_or_identity(self):
        from autotqft.realization import lattice_task
        from autotqft.verification import closed_object as CLOSED

        for presentation, spec in ((FUSION, dict(z2(), R={})), (BRAIDED, z2(semion=True))):
            with self.subTest(profile=presentation.PRESENTATION_PROFILE), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                write_candidate(root, "input", presentation.build_parameter(METHOD, {}, spec))
                category, proof = root / "category", root / "proof"
                ARCHIVE.write_archive("input-candidate.json", source_root=root, output_directory=category,
                            verification_output_directory=proof)
                inspected = RESULT.inspect_retained_result(category)
                direct = CLOSED.execute_closed_presentation(
                    inspected["complete_presentation_reference"], CI.canonical_bytes(spec),
                    "braided_fusion_category" if presentation.braided else "fusion_category",
                    scalar_only=presentation.braided)
                self.assertEqual(direct.receipt, CLOSED.reopen_closed_execution(proof).receipt)
                original = {p: p.read_bytes() for folder in (category, proof) for p in folder.iterdir()}
                brief = root / "brief.md"
                brief.write_text("Inspect the complete data; no physical target is assumed.")
                with patch("subprocess.Popen", side_effect=AssertionError("task preparation launched algebra")):
                    for archive in (category, proof):
                        task = root / (archive.name + "-task")
                        lattice_task.prepare_lattice_task(task, category_root=archive, brief=brief)
                        _, files, _ = lattice_task.read_task(task)
                        self.assertEqual(CI.loads_exact_json(files["retained-verification_receipt.json"].decode("utf-8")), direct.receipt)
                        self.assertNotIn("retained-construction.json", files)
                        if archive == category:
                            self.assertEqual(CI.loads_exact_json(files["retained-result.json"].decode("utf-8")), inspected["result"])
                            self.assertEqual(CI.loads_exact_json(files["retained-source_parameter.json"].decode("utf-8"))["body"]["method"], METHOD)
                        else:
                            self.assertNotIn("retained-result.json", files)
                self.assertEqual(original, {p: p.read_bytes() for p in original})


class PresentedMatrixTest(unittest.TestCase):
    @staticmethod
    def fusion_spec():
        path = Path(__file__).resolve().parents[2] / "fixtures" / "a4_neargroup_classification_certificate.json"
        return CI.loads_exact_json(path.read_text())["classes"][0]["representative_spec"]

    def test_complete_profiles_bypass_construction(self):
        nf = self.fusion_spec()
        self.assertGreater(max(row[3] for row in nf["N"]), 1)
        self.assertEqual(nf["indexing"], "multiplicity@v2")
        for constructor, spec in ((FUSION, nf), (BRAIDED, z2()), (FUSION, dict(z2(), R={}))):
            with self.subTest(profile=constructor.PRESENTATION_PROFILE, indexing=spec["indexing"]), tempfile.TemporaryDirectory() as tmp:
                parameter = constructor.build_parameter(METHOD, {}, spec)
                envelope = write_candidate(Path(tmp), "input", parameter)
                self.assertEqual(envelope["body"]["requested_claim"]["presentation_profile"], spec["indexing"])
                self.assertEqual(envelope["body"]["requested_claim"]["blocking_profile"],
                                 "braided_fusion_category" if constructor.braided else "fusion_category")
                with patch.object(COMPLETION, "complete_parameter", side_effect=AssertionError("supplied input needs no completion")):
                    resolved, profile, construction, auxiliary = EXECUTION.resolve_parameter(parameter)
                self.assertEqual(resolved, spec)
                self.assertEqual(profile, constructor.PRESENTATION_PROFILE)
                self.assertIsNone(construction)
                self.assertEqual(auxiliary, {})
                # Caller mutation cannot change a later candidate's claim scope.
                envelope["body"]["requested_claim"]["blocking_claims"].append("family_coverage")
                envelope["candidate_record_id"] = CANDIDATE._candidate_id(envelope["body"])
                with self.assertRaises(ValueError):
                    CANDIDATE.load_parameter_candidate(envelope, root=tmp)
                fresh = write_candidate(Path(tmp), "fresh", parameter)
                self.assertEqual(fresh["body"]["requested_claim"]["blocking_claims"], ["object_existence"])
        with self.assertRaises(ValueError):
            BRAIDED.build_parameter(METHOD, {}, nf)  # Missing R never becomes complete N/F/R.
        with self.assertRaises(ValueError):
            FUSION.build_parameter(METHOD, {}, z2())  # No silently discarded braiding.
        missing = CI.copy_exact(nf)
        missing["F"].pop(next(iter(missing["F"])))
        with self.assertRaises(ValueError):
            FUSION.build_parameter(METHOD, {}, missing)
        basis = {"simple_modules": [], "fusion_basis": {}}
        parameter = FUSION.build_parameter(METHOD, {}, nf, splitting_basis=basis)
        self.assertEqual(FUSION.validate_parameter(parameter), parameter)
        self.assertEqual(parameter["body"]["splitting_basis"], basis)
        self.assertEqual(FUSION.validate_parameter(parameter)["body"]["spec"], nf)
        basis["fusion_basis"]["changed"] = True
        self.assertNotEqual(parameter["body"]["splitting_basis"], basis)
        with self.assertRaises(ValueError):
            FUSION.build_parameter(METHOD, {}, nf, splitting_basis=[])
        with self.assertRaises(ValueError):
            BRAIDED.build_parameter(METHOD, {}, z2(), splitting_basis={})
        coordinates = {"fields": [], "values": []}
        for auxiliary in ({"coefficient_coordinates": coordinates},
                          {"coefficient_coordinates": coordinates, "splitting_basis": basis}):
            parameter = FUSION.build_parameter(METHOD, {}, nf, **auxiliary)
            self.assertEqual(FUSION.validate_parameter(parameter)["body"]["spec"], nf)
            self.assertEqual(parameter["body"]["coefficient_coordinates"], coordinates)
        coordinates["values"].append([{"rat": [1, 1]}, "1/1"])
        self.assertNotEqual(parameter["body"]["coefficient_coordinates"], coordinates)
        with self.assertRaises(ValueError):
            FUSION.build_parameter(METHOD, {}, nf, coefficient_coordinates=[])
        with self.assertRaises(ValueError):
            BRAIDED.build_parameter(METHOD, {}, z2(), coefficient_coordinates={})
        # Intake preserves an untrusted source; it does not prove its equations.
        source = {"schema": "cyclic-near-group-exact-invariants@v1-candidate", "body": {}}
        parameter = FUSION.build_parameter(METHOD, {}, nf, near_group_source=source,
                                           coefficient_coordinates=coordinates)
        self.assertEqual(parameter["body"]["near_group_source"], source)
        self.assertEqual(FUSION.validate_parameter(parameter)["body"]["spec"], nf)
        source["body"]["changed"] = True
        self.assertNotEqual(parameter["body"]["near_group_source"], source)
        for kwargs in ({"near_group_source": []},
                       {"near_group_source": source, "splitting_basis": basis}):
            with self.assertRaises(ValueError):
                FUSION.build_parameter(METHOD, {}, nf, **kwargs)
        with self.assertRaises(ValueError):
            BRAIDED.build_parameter(METHOD, {}, z2(), near_group_source=source)

    def test_no_global_rank_ceiling_on_complete_profile(self):
        spec = cyclic_trivial(17)
        self.assertEqual(len(BRAIDED.build_parameter(METHOD, {}, spec)["body"]["spec"]["labels"]), 17)

class StructuredBoundaryTest(unittest.TestCase):
    def test_mathematical_operations_reject_bad_inputs_without_proposal_documents(self):
        from autotqft.completion import pointed, tambara_yamagami as ty, subcategory

        with patch("subprocess.Popen", side_effect=AssertionError("invalid input launched backend")):
            for operation, arguments in (
                    (pointed.V4.construct, ([True, 0], 0)),
                    (pointed.Z2_Z4.construct, ([1, 8], 0)),
                    (pointed.BICHARACTER.construct, ([[0, 0], [0, 0]],)),
                    (ty.braided_elementary_two, (ty.V4, [[1, 0], [0, 0]], 1, [1, 1], 1)),
                    (ty.braided_elementary_two, (ty.V4, [[1, 1], [0, 1]], 1, [1, 1], 1)),
                    (ty.braided_elementary_two, (ty.V4, [[1, 0], [0, 1]], True, [1, 1], 1)),
                    (ty.braided_elementary_two, (ty.E3, [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 1, [1, 1], 1))):
                with self.subTest(operation=operation.__qualname__, arguments=arguments):
                    with self.assertRaises(ValueError):
                        operation(*arguments)
            parent = z2()
            for source, labels in ((parent, ["x"]), (dict(parent, F={}), ["1", "x"])):
                with self.assertRaises(subcategory.SubcategoryInputRejected):
                    subcategory.restrict_spec(source, labels)
            with patch.object(subcategory, "_restrict_complete_spec", side_effect=ValueError("internal")):
                with self.assertRaises(ValueError) as caught:
                    subcategory.restrict_spec(parent, ["1", "x"])
                self.assertNotIsInstance(caught.exception, subcategory.SubcategoryInputRejected)

    def test_scalar_decoder_failures_are_nonresults_at_f_and_r(self):
        from autotqft.verification import scalar as SCALAR, closed_object as CLOSED

        spec = z2()
        spec["R"]["x|x|1"] = {"rat": [-1, 1]}
        selected = SCALAR.selected_presentation(CI.canonical_bytes(spec))
        self.assertEqual(SCALAR.check_stages(selected)[1]["outcome"], "PROVED")
        decode = SCALAR.exact_value
        for stage, value in (("F", 1), ("R", -1)):
            malformed = CI.copy_exact(spec)
            legacy = SCALAR.selected_presentation(CI.canonical_bytes(malformed))
            field = "f_symbols" if stage == "F" else "r_symbols"
            legacy[field][next(iter(legacy[field]))] = "("
            predicate = SCALAR.check if stage == "F" else SCALAR.check_braiding_after_fusion
            self.assertEqual(predicate(legacy)["outcome"], "INPUT_INVALID")
            for error in (MemoryError, ArithmeticError, RuntimeError):
                with self.subTest(stage=stage, error=error.__name__), tempfile.TemporaryDirectory() as tmp:
                    failure = error("injected exact decoder failure")
                    def fail_at_selected_value(item):
                        if item == value:
                            raise failure
                        return decode(item)
                    root = Path(tmp)
                    parameter = BRAIDED.build_parameter(METHOD, {}, spec)
                    write_candidate(root, "input", parameter)
                    with patch.object(SCALAR, "exact_value", side_effect=fail_at_selected_value):
                        def run():
                            return run_cli(root / "input-parameter.json", root / "verification")
                        if error is MemoryError:
                            with self.assertRaises(MemoryError) as caught:
                                run()
                            self.assertIs(caught.exception, failure)
                            self.assertEqual(VALIDATE.classify(caught.exception)[0], "unresolved")
                        else:
                            status, summary = run()
                            self.assertEqual(status, 2)
                            self.assertEqual(summary["verification_outcome"], "IMPLEMENTATION_FAILURE")
                    self.assertFalse((root / "category").exists())
                    self.assertFalse(list(root.glob(".autotqft-finite-symmetry-*")))
                    if error is MemoryError:
                        # The caller does not wrap the resource failure or
                        # fabricate a receipt for an interrupted execution.
                        self.assertFalse((root / "verification").exists())
                    else:
                        receipt = CLOSED.reopen_closed_execution(root / "verification").receipt
                        self.assertEqual(receipt["body"]["outcome"], "IMPLEMENTATION_FAILURE")

    def test_presented_result_survives_catalogue_retirement(self):
        from autotqft.realization.category_input import export_category_input

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parameter = BRAIDED.build_parameter(METHOD, {}, z2())
            write_candidate(root, "input", parameter)
            output = root / "category"
            summary = ARCHIVE.write_archive("input-candidate.json", source_root=root, output_directory=output)
            view = export_category_input(output)
            original = {p.name: p.read_bytes() for p in output.iterdir()}
            for families in ({}, {BRAIDED.PARAMETER_SCHEMA: {"route": "not-a-constructor"}}):
                with patch.object(COMPLETION, "FAMILIES", families), \
                     patch.object(BRAIDED, "validate_parameter", side_effect=AssertionError("current validator")), \
                     patch.object(BRAIDED, "PRESENTATION_PROFILE", "retired"), \
                     patch("subprocess.Popen", side_effect=AssertionError("recorded read launched backend")):
                    self.assertEqual(RESULT.reopen(output), summary)
                    self.assertEqual(export_category_input(output), view)
            self.assertEqual({p.name: p.read_bytes() for p in output.iterdir()}, original)

    def test_all_routes_use_coordinates_without_hash_or_catalogue_admission(self):
        # One point from every served route; no expensive double construction.
        parameters = []
        for c in [*(row["constructor"] for row in COMPLETION.FAMILIES.values()), FUSION, BRAIDED]:
            spec = z2() if getattr(c, "braided", True) else dict(z2(), R={})
            kwargs = {}
            if c in (FUSION, BRAIDED):
                args = (METHOD, {}, spec)
            elif c in (COMPLETION.SUBCATEGORY.FUSION, COMPLETION.SUBCATEGORY.BRAIDED):
                args = ("parent", spec, spec["labels"])
            elif c is COMPLETION.A4_QUOTIENT_GAUGING:
                # This only checks the parameter boundary. The constructor
                # separately checks the actual A4 parent and its full gauge.
                args = ("parent", spec, [1, 0, 2, 3])
            else:
                row = c.stratum_document()["body"]["parameter_points"][0]
                keys = (c.INPUT_KEYS if hasattr(c, "INPUT_KEYS") else
                        ("matrix", "tau_sign", "generator_delta_signs", "epsilon_sign")
                        if c in (COMPLETION.BRAIDED_TY.V4, COMPLETION.BRAIDED_TY.E3) else
                        ("matrix",) if c is COMPLETION.POINTED_BICHARACTER else
                        ("p_parameters", "q01_parameter"))
                args, kwargs = (), {key: row[key] for key in keys}
            with patch.object(c, "stratum_document", create=True, side_effect=AssertionError("builder loads catalogue")), \
                 patch("hashlib.sha256", side_effect=AssertionError("builder hashes input")):
                p = c.build_parameter(*args, **kwargs)
            parameters.append((c, p))
        self.assertEqual(len(parameters), 19)
        for c, p in parameters:
            with self.subTest(schema=p["schema"]):
                self.assertNotIn("parameter_id", p)
                self.assertNotIn("stratum_id", p["body"])
                old = CI.copy_exact(p)
                old["parameter_id"] = "previous-experiment"
                old["body"]["stratum_id"] = "previous-description"
                with patch.object(c, "stratum_document", create=True, side_effect=AssertionError("catalogue admission")), \
                     patch("hashlib.sha256", side_effect=AssertionError("parameter hashing")):
                    self.assertEqual(c.validate_parameter(p), p)
                    # Parent-bound gauging never had these historical fields;
                    # do not invent a legacy contract for the new operation.
                    if c is not COMPLETION.A4_QUOTIENT_GAUGING:
                        self.assertEqual(c.validate_parameter(old), old)
                for malformed in (dict(p["body"], requested_output="partial"),
                                  {key: p["body"][key] for key in ("family", "requested_output")}):
                    wrong = dict(p, body=malformed)
                    with self.assertRaises(CANDIDATE.ParameterRejected) as caught:
                        (c.validate_parameter if c in (FUSION, BRAIDED) else COMPLETION.complete_parameter)(wrong)
                    self.assertEqual(VALIDATE.classify(caught.exception)[0], "verifier_rejection")

    def test_internal_constructor_errors_are_not_input_refutations(self):
        from autotqft.search import representation as REP

        pointed = COMPLETION.POINTED_QUADRATIC.V4
        ty = COMPLETION.BRAIDED_TY.V4
        child = COMPLETION.SUBCATEGORY.BRAIDED
        # Faults occur after the real parameter checks, including inside the
        # matrix-capable representation path; no costly double is constructed.
        cases = (
            (pointed.build_parameter([0, 0], 0), pointed.math, "_f_value"),
            (ty.all_parameters()[0], COMPLETION.BRAIDED_TY.MATH, "_constructed_spec_for"),
            (REP.DIHEDRAL.build_parameter(3), REP.REP, "group_representation"),
            (REP.A4_DOUBLE.build_parameter(), REP.REP, "quantum_double"),
            (child.build_parameter("parent", z2(), ["1", "x"]),
             COMPLETION.SUBCATEGORY.MATH, "_restrict_complete_spec"),
        )
        for parameter, owner, operation in cases:
            for error in (ValueError, KeyError, TypeError):
                failure = error("generated data is malformed")
                with self.subTest(schema=parameter["schema"], error=error.__name__):
                    with patch.object(owner, operation, side_effect=failure), \
                            self.assertRaises(COMPLETION.FiniteSymmetryCompletionUnavailable) as caught:
                        COMPLETION.complete_parameter(parameter)
                    self.assertEqual(VALIDATE.classify(caught.exception)[0], "unresolved")
                    self.assertIs(caught.exception.__cause__, failure)

    def test_construction_domain_stops_have_no_message_or_refutation_authority(self):
        from itertools import product
        from autotqft.completion import representations as REP

        ty = COMPLETION.BRAIDED_TY.MATH
        for operation, arguments in ((ty._root_of_unity, (1, 3)),
                                     (ty._inverse_sqrt_value, (3, 0, 1))):
            with self.assertRaises(ConstructionUnsupported) as caught:
                operation(*arguments)
            self.assertEqual(VALIDATE.classify(caught.exception)[0], "unsupported")

        coordinates = tuple(product(range(5), repeat=2))
        from autotqft.completion import pointed
        with self.assertRaises(ConstructionUnsupported):
            pointed.Quadratic((5, 5), tuple(map(str, range(25))), coordinates,
                              "z5-z5", "quadratic-")

        # Only the parent-domain guard is isolated, not a fake proof of gauging.
        # A valid complete but different parent must stop before child construction.
        parent = z2(semion=True)
        request = COMPLETION.A4_QUOTIENT_GAUGING.build_parameter(
            "parent", parent, [0, 1, 3, 2])
        with patch.object(REP, "_double_modules", return_value="original-parent") as modules, \
                patch.object(REP, "_cyclic_double_twist", return_value=("original-parent", None)), \
                patch.object(REP, "_complete_double", return_value=z2()), \
                self.assertRaises(ConstructionUnsupported) as caught:
            COMPLETION.complete_parameter(request)
        modules.assert_called_once_with("A4")
        self.assertEqual(VALIDATE.classify(caught.exception)[0], "unsupported")
        self.assertEqual(parent, z2(semion=True))

    def test_malformed_native_payload_is_not_parameter_input(self):
        quantum = COMPLETION.QUANTUM_GROUP
        for parameter in (quantum.A1.build_parameter(level=1), quantum.SO5.build_parameter()):
            with self.subTest(schema=parameter["schema"]):
                with patch.object(quantum.MATERIALIZER, "_native_spec", return_value={}), \
                        self.assertRaises(COMPLETION.FiniteSymmetryCompletionUnavailable) as caught:
                    COMPLETION.complete_parameter(parameter)
                self.assertEqual(VALIDATE.classify(caught.exception)[0], "unresolved")
                self.assertFalse(isinstance(caught.exception.__cause__, CANDIDATE.ParameterRejected))

    def test_subcategory_read_is_independent_of_current_proposal_code(self):
        c = COMPLETION.SUBCATEGORY.BRAIDED
        spec = z2()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parameter = c.build_parameter("parent", spec, spec["labels"])
            from autotqft.evidence.finite_symmetry_test import _write_source
            name, _ = _write_source(root, "input", parameter, c,
                                    "deterministic_constructor", "subcategory-control")
            output = root / "category"
            result = ARCHIVE.write_archive(name, source_root=root, output_directory=output,
                                     environment=dict(os.environ, AUTOTQFT_DISPLAY_NOTE="unused"))
            child = c.construct(parameter)["body"]["spec"]
            with patch.object(c, "validate_parameter", side_effect=AssertionError("current validator")), \
                 patch.object(c, "construct", side_effect=AssertionError("current constructor")), \
                 patch.object(COMPLETION, "FAMILIES", {}), \
                 patch.object(COMPLETION.SUBCATEGORY.MATH, "validate_complete", side_effect=AssertionError("current input schema")), \
                 patch("subprocess.Popen", side_effect=AssertionError("read launched a backend")):
                self.assertEqual(RESULT.reopen(output), result)
                check = COMPLETION.SUBCATEGORY.MATH.check_restriction
                check(spec, parameter["body"]["simple_labels"], child)
                wrong = CI.copy_exact(child)
                wrong["F"][next(iter(wrong["F"]))] = {"rat": [-1, 1]}
                with self.assertRaises(ValueError):
                    check(spec, parameter["body"]["simple_labels"], wrong)
                reordered = CI.copy_exact(parameter)
                reordered["body"]["simple_labels"].reverse()
                check(spec, reordered["body"]["simple_labels"], child)
                reordered["body"]["simple_labels"] = [spec["unit"]]
                with self.assertRaises(ValueError):
                    check(spec, reordered["body"]["simple_labels"], child)
                wrong = CI.copy_exact(child)
                wrong["labels"].reverse()
                with self.assertRaises(ValueError):
                    check(spec, parameter["body"]["simple_labels"], wrong)
            stored = CI.loads_canonical_document((output / "CONSTRUCTION.json").read_bytes())
            self.assertNotIn("spec", stored["body"])
            self.assertNotIn("stratum", stored["body"])
            self.assertNotIn("ruleset", stored["body"])

    def test_subcategory_selection_order_reaches_retained_public_input(self):
        from autotqft.evidence.finite_symmetry_test import _write_source
        from autotqft.realization.category_input import export_category_input

        for c in (COMPLETION.SUBCATEGORY.FUSION, COMPLETION.SUBCATEGORY.BRAIDED):
            for reverse_parent in (False, True):
                parent = z2() if c.braided else dict(z2(), R={})
                if reverse_parent:
                    parent["labels"].reverse()
                canonical = c.build_parameter("parent", parent, parent["labels"])
                supplied = CI.copy_exact(canonical)
                supplied["body"]["simple_labels"].reverse()
                original = CI.canonical_bytes(supplied)
                with self.subTest(profile=c.PRESENTATION_PROFILE, reverse_parent=reverse_parent), \
                        tempfile.TemporaryDirectory() as tmp:
                    self.assertEqual(c.validate_parameter(supplied), canonical)
                    expected = c.construct(canonical)["body"]["spec"]
                    root = Path(tmp)
                    name, _ = _write_source(root, "input", supplied, c,
                                            "untrusted_worker", "selection-order-control")
                    output = root / "category"
                    summary = ARCHIVE.write_archive(name, source_root=root, output_directory=output)
                    with patch.object(c, "construct", side_effect=AssertionError("read constructed")), \
                            patch("subprocess.Popen", side_effect=AssertionError("read launched backend")):
                        self.assertEqual(RESULT.reopen(output), summary)
                        view = export_category_input(output)
                    self.assertEqual(view["complete_presentation"], expected)
                    self.assertEqual(CI.canonical_bytes(view["source_parameter"]), original)
                    self.assertEqual(CI.canonical_bytes(supplied), original)
                    self.assertEqual(view["presentation_summary"]["completeness"],
                                     "complete_N_F_R" if c.braided else "complete_N_F")

    def test_proposal_notes_never_name_retained_artifacts(self):
        for note in ("construction", "previous-experiment", None, ["unused"], {"note": True}):
            parameter = FUSION.build_parameter(METHOD, {}, dict(z2(), R={}))
            parameter["parameter_id"] = note
            original = CI.canonical_bytes(parameter)
            with self.subTest(note=note), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                write_candidate(root, "input", parameter)
                output = root / "category"
                summary = ARCHIVE.write_archive("input-candidate.json", source_root=root, output_directory=output)
                inspected = RESULT.inspect_retained_result(output, summary)
                self.assertEqual(inspected["source_parameter_raw"], original)
                self.assertEqual(inspected["complete_spec_raw"], CI.canonical_bytes(parameter["body"]["spec"]))
                self.assertNotEqual(inspected["parameter_reference"]["artifact_id"], note)

    def test_retained_parameter_address_is_read_not_regenerated(self):
        parameter = FUSION.build_parameter(METHOD, {}, dict(z2(), R={}))
        original_parse = RESULT._parse_source

        def named_input(*args, **kwargs):
            source = original_parse(*args, **kwargs)
            source["parameter_reference"]["artifact_id"] = "recorded-parameter-address"
            return source

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_candidate(root, "input", parameter)
            output = root / "category"
            # Use the ordinary writer with a different producing address rule.
            with patch.object(RESULT, "_parse_source", side_effect=named_input):
                summary = ARCHIVE.write_archive("input-candidate.json", source_root=root, output_directory=output)
            before = {p.name: p.read_bytes() for p in output.iterdir()}
            with patch.object(COMPLETION, "complete_parameter", side_effect=AssertionError("read constructed")), \
                    patch("subprocess.Popen", side_effect=AssertionError("read launched backend")):
                inspected = RESULT.inspect_retained_result(output, summary)
            self.assertEqual(inspected["parameter_reference"]["artifact_id"], "recorded-parameter-address")
            self.assertEqual({p.name: p.read_bytes() for p in output.iterdir()}, before)

if __name__ == "__main__":
    unittest.main()
