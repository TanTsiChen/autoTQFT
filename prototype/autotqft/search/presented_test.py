"""Complete untrusted scalar/matrix N/F(/R) through existing stage owners.

The two profiles bind complete N/F or N/F/R independently of scalar/matrix
indexing. These controls check exact input accounting and the shared scientific
chain: a semion reaches retained identity, an incorrect associator is DISPROVED,
and operational failures remain nonresults.
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.search import execution as EXECUTION
from autotqft.completion import ConstructionUnsupported
from autotqft.search import execution as COMPLETION
from autotqft.evidence import category_contract as CONTRACT
from autotqft.evidence import exact_json as CI
from autotqft.search import candidate as CANDIDATE
from autotqft.search.presented import FUSION, BRAIDED
from autotqft.search.programs import validate as VALIDATE
from autotqft.evidence import category as CATEGORY_PROOF
from autotqft.evidence import category_record as RECORD
from autotqft.identity import complete_scalar as IDENTITY
from autotqft.backends import category_execution as VERIFICATION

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
    (root / (stem + "-parameter.json")).write_bytes(CI.source_bytes(parameter))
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
    return status, json.loads(stdout.getvalue())


@unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                     "exact native verifier is required; no scientific verdict")
class ConstructedWitnessConsumerTest(unittest.TestCase):
    """Actual matrix proof -> occurrence, handoff and reusable method inputs."""

    @staticmethod
    def parameter(*, braided):
        from autotqft.search import subcategory
        from autotqft.verification.category_test import matrix_c2

        spec = matrix_c2(braided=braided)
        one = {"rat": [1, 1]}
        note = {"seconds": 0.5, "rat": "annotation, not a coefficient"}
        data = dict(group={"order": 2}, research_note=note,
            simple_modules=[dict(label=a, vector_space_dimension=1, note=note) for a in spec["labels"]],
            fusion_basis=dict(indexing="multiplicity@v2", note=note,
                object_gram_matrices={a: [[one]] for a in spec["labels"]},
                channels=[dict(labels=row[:3], injections=[[[one]]], coordinate_metric=[[one]], note=note)
                          for row in spec["N"]]))
        owner = subcategory.BRAIDED if braided else subcategory.FUSION
        return owner.build_parameter("explicit-matrix-parent", spec, spec["labels"], representation_data=data)

    def run_parameter(self, root, parameter):
        from autotqft.dshworker import Worker

        worker = Worker(root, "finite-symmetry")
        self.addCleanup(worker.close)
        (root / "parameter.json").write_bytes(CI.source_bytes(parameter))
        envelope = CANDIDATE.build_parameter_candidate(root, "parameter.json", parameter["schema"],
            "symmetry_coordinate", "deterministic_constructor", "construction-consumer-control")
        (root / "candidate.json").write_bytes(CI.canonical_bytes(envelope))
        candidate = dict(ordinal=1, program="finite-symmetry", outcome="proposed",
            candidate_record_id=envelope["candidate_record_id"], artifact="candidate.json")
        worker.ledger["candidates"].append(candidate)
        result = worker.dispatch("finite-symmetry.validate", {"candidate_record_id": envelope["candidate_record_id"]})
        self.assertEqual(result["verification_outcome"], "PROVED", result)
        worker.checkpoint()
        return worker, candidate, worker.ledger["validations"][0]

    def test_inferred_and_supplied_witnesses_survive_all_consumers(self):
        from autotqft.evidence import construction
        from autotqft.realization import category_handoff
        from autotqft.search.programs.method_development import verbs

        for braided in (False, True):
            for mode in ("omitted", "null", "supplied"):
                with self.subTest(braided=braided, mode=mode), tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary)
                    parameter = self.parameter(braided=braided)
                    if mode == "null":
                        parameter["body"].update(dict.fromkeys(CONTRACT.WITNESS_NAMES))
                    elif mode == "supplied":
                        _spec, _profile, _construction, witnesses = EXECUTION.resolve_parameter(parameter)
                        parameter["body"].update(witnesses)
                    worker, candidate, validation = self.run_parameter(root, parameter)
                    proof_root = root / validation["retained_root"]
                    proof = RECORD.reopen(proof_root / RECORD.FILE)
                    self.assertIn("complete splitting basis", proof.body["checks"][1]["detail"])
                    self.assertIn("splitting_basis", proof.witnesses)
                    before = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
                    with patch.object(subprocess, "Popen", side_effect=AssertionError("consumer ran mathematics")), \
                            patch.object(construction, "read", wraps=construction.read) as context:
                        inspected = VALIDATE.read_validation_proof(root, validation)
                        context.assert_not_called()
                        inputs = VALIDATE.read_validation_input(candidate, validation, root, inspected)
                        # Required inferred/supplied witnesses belong to the
                        # original proof, not optional constructor context.
                        context.assert_not_called()
                        self.assertEqual(inputs, {
                            "spec": CI.loads_source_json(proof.input_bytes),
                            **{name: CI.loads_source_json(raw, allow_float=True)
                               for name, raw in proof.witnesses.items()}})
                        feedback = category_handoff.inspect_category_run(root)
                        self.assertEqual(feedback["complete_category_input_ordinals"], [1])
                        self.assertEqual(category_handoff.select_category(category_run=root, validation=1)[1], proof_root.resolve())
                        profile = "braided_fusion_category" if braided else "fusion_category"
                        VALIDATE._matrix_parent(root, candidate, validation, profile)
                        files = verbs._input_files(worker, {"parent.json": inspected["result_reference"]["artifact_id"]})
                        self.assertEqual(CI.loads_source_json(files["parent.json"], allow_float=True), inputs)
                        if mode == "supplied":
                            # Isolate the occurrence join's own non-null check;
                            # original proof corruption has separate controls.
                            with patch.object(CATEGORY_PROOF, "mathematical_inputs",
                                    return_value={**inputs, "splitting_basis": {}}):
                                with self.assertRaisesRegex(ValueError, "supplied mathematical witness"):
                                    VALIDATE.read_validation_input(candidate, validation, root, inspected)
                    self.assertEqual({p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}, before)

    def test_optional_representation_cannot_hide_original_method_inputs(self):
        from types import SimpleNamespace
        from autotqft.evidence import construction
        from autotqft.realization.category_input import export_category_input
        from autotqft.search.programs import retained
        from autotqft.search.programs.method_development import verbs
        from autotqft.verification.category_test import matrix_c2

        spec = matrix_c2()
        proof = VERIFICATION.verify_record(CI.source_bytes(spec), braided=True)
        self.assertEqual(proof.outcome, "PROVED")
        information_cases = [{"representation_data": data} for data in (
            None, [], {"fusion_basis": {}}, {"fusion_basis": {}, "simple_modules": [None]},
            {"fusion_basis": None}, {"fusion_basis": {}, "simple_modules": [{}]})]
        information_cases += [{"splitting_basis": value} for value in ([], False, 0.5)]
        for information in information_cases:
            with self.subTest(information=information), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                RECORD.retain(proof, root / RECORD.FILE)
                construction.retain(root, RECORD.input_reference(proof), information)
                worker = SimpleNamespace(run_root=root, ledger={})
                identifier = RECORD.reference(proof)["artifact_id"]
                with patch.object(retained, "_roots", return_value=iter([root])), \
                        patch.object(subprocess, "Popen", side_effect=AssertionError("consumer ran mathematics")):
                    self.assertEqual(export_category_input(root)["presentation_summary"]["completeness"], "complete_N_F_R")
                    files = verbs._input_files(worker, {"parent.json": identifier})
                    self.assertEqual(CI.loads_source_json(files["parent.json"]), {"spec": spec})

    def test_restriction_checks_coefficients_not_opaque_annotations(self):
        from autotqft.completion import subcategory
        from autotqft.evidence import construction

        parameter = self.parameter(braided=True)
        parent = parameter["body"]["parent"]
        data, spec = parent["representation_data"], parent["spec"]
        restricted = subcategory.restrict_representation(spec, spec["labels"], data)
        self.assertEqual(restricted["fusion_basis"], data["fusion_basis"])
        inferred = construction.splitting_basis(spec, {"splitting_basis": None, "representation_data": restricted})
        self.assertEqual(inferred["fusion_basis"], data["fusion_basis"])
        self.assertEqual(construction.splitting_basis(spec, {"splitting_basis": {}, "representation_data": restricted}), {})
        for field in ("gram", "injection", "metric"):
            changed = copy.deepcopy(data)
            basis = changed["fusion_basis"]
            matrix = (basis["object_gram_matrices"][spec["unit"]] if field == "gram" else
                      basis["channels"][0]["injections"][0] if field == "injection" else
                      basis["channels"][0]["coordinate_metric"])
            matrix[0][0] = {"rat": [1.0, 1]}
            with self.subTest(field=field), self.assertRaises(ValueError):
                subcategory.restrict_representation(spec, spec["labels"], changed)
        self.assertEqual(parameter["body"]["parent"]["representation_data"], data)


class StructuredProofCLITest(unittest.TestCase):
    def test_optional_absence_and_finite_parameters_reach_cli_and_worker(self):
        from autotqft.dshworker import Worker

        variants = ({}, *({name: None} for name in CONTRACT.WITNESS_NAMES),
                    dict.fromkeys(CONTRACT.WITNESS_NAMES))
        for owner in (FUSION, BRAIDED):
            spec = z2() if owner.braided else dict(z2(), R={})
            for auxiliary in variants:
                with self.subTest(profile=owner.PRESENTATION_PROFILE, auxiliary=auxiliary), \
                        tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    parameter = owner.build_parameter(METHOD, {"tolerance": 0.5}, spec)
                    parameter["body"].update(auxiliary)
                    original = CI.source_bytes(parameter)
                    self.assertEqual(owner.validate_parameter(parameter), parameter)
                    resolved, profile, construction, witnesses = EXECUTION.resolve_parameter(parameter)
                    self.assertEqual((resolved, profile, construction, witnesses),
                                     (spec, owner.PRESENTATION_PROFILE, None, {}))
                    worker = Worker(root / "worker", "finite-symmetry")
                    self.addCleanup(worker.close)
                    envelope = write_candidate(worker.run_root, "input", parameter)
                    candidate = {"ordinal": 1, "program": "finite-symmetry", "outcome": "proposed",
                                 "candidate_record_id": envelope["candidate_record_id"],
                                 "artifact": "input-candidate.json"}
                    worker.ledger["candidates"].append(candidate)
                    source = worker.run_root / "input-parameter.json"
                    with patch.object(EXECUTION, "complete_parameter", side_effect=AssertionError("constructor")):
                        status, reply = run_cli(source, root / "cli")
                        result = worker.dispatch("finite-symmetry.validate", {
                            "candidate_record_id": candidate["candidate_record_id"]})
                    self.assertEqual((status, reply["verification_outcome"]), (0, "PROVED"))
                    self.assertEqual(result["verification_outcome"], "PROVED", result)
                    for destination in (root / "cli", worker.run_root / result["retained_root"]):
                        proof = RECORD.reopen(destination / RECORD.FILE)
                        self.assertEqual(proof.witnesses, {})
                        self.assertEqual(CI.loads_source_json(proof.input_bytes), spec)
                    self.assertEqual(source.read_bytes(), original)
                    self.assertEqual(CI.source_bytes(parameter), original)

    def test_null_absence_does_not_relax_nonnull_witnesses_or_exact_coefficients(self):
        for name in CONTRACT.WITNESS_NAMES:
            for value in ({}, [], 0, False, "absent"):
                parameter = BRAIDED.build_parameter(METHOD, {}, z2())
                parameter["body"][name] = value
                with self.subTest(name=name, value=value), self.assertRaises(CANDIDATE.ParameterRejected):
                    EXECUTION.resolve_parameter(parameter)
        with self.assertRaises(ValueError):
            CONTRACT.split_input({"spec": z2(), "unknown": None})
        for table in ("F", "R"):
            spec = z2()
            spec[table][next(iter(spec[table]))] = {"rat": [1.0, 1]}
            with self.subTest(table=table), self.assertRaises(CANDIDATE.ParameterRejected):
                BRAIDED.build_parameter(METHOD, {"tolerance": 0.5}, spec)
        for value in (float("nan"), float("inf"), -float("inf")):
            with self.subTest(value=value), self.assertRaises(CANDIDATE.ParameterRejected):
                BRAIDED.build_parameter(METHOD, {"tolerance": value}, z2())

    def test_optional_subcategory_metadata_is_not_an_exact_coefficient(self):
        from autotqft.search import subcategory

        parameter = subcategory.BRAIDED.build_parameter("parent", z2(), ["1", "x"],
            representation_data={"research_note": {"tolerance": 0.5}})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "input.json"
            source.write_bytes(CI.source_bytes(parameter))
            status, reply = run_cli(source, root / "category")
            self.assertEqual((status, reply["verification_outcome"]), (0, "PROVED"))
            proof = RECORD.reopen(root / "category" / RECORD.FILE)
            self.assertEqual(CI.loads_source_json(proof.input_bytes)["F"], z2()["F"])

    def test_descriptions_do_not_gate_the_actual_cli(self):
        from autotqft.realization.category_input import export_category_input
        parameter = BRAIDED.build_parameter(METHOD, {}, z2(semion=True))
        parameter["body"]["spec"]["cat"] = "e\u0301"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root / "parameter.json", root / "proof"
            source.write_text(json.dumps(parameter, ensure_ascii=False, indent=2))
            with patch.dict(sys.modules, {"autotqft.verification.closed_object": None,
                                          "autotqft.verification.local_batch": None}):
                status, summary = run_cli(source, output)
            self.assertEqual(status, 0, summary)
            self.assertEqual(export_category_input(output)["complete_presentation"], parameter["body"]["spec"])

    def test_negative_is_retained_and_process_failure_is_not_refutation(self):
        from autotqft.realization.category_input import export_category_input
        parameter = BRAIDED.build_parameter(METHOD, {}, z2(wrong_associator=True))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root / "parameter.json", root / "proof"
            source.write_bytes(CI.canonical_bytes(parameter))
            status, summary = run_cli(source, output)
            self.assertEqual(status, 2, summary)
            self.assertEqual(summary["verification_outcome"], "DISPROVED")
            record = RECORD.reopen(output / RECORD.FILE)
            self.assertEqual(record.outcome, "DISPROVED")
            self.assertEqual(summary["checks"], record.checks)
            with self.assertRaises(ValueError):
                export_category_input(output)
            with patch.object(VERIFICATION, "verify_record", side_effect=TimeoutError("operational limit")), \
                    self.assertRaises(TimeoutError):
                run_cli(source, root / "unfinished")
            self.assertFalse((root / "unfinished").exists())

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
    'autotqft.dshworker', 'autotqft.verification.closed_object',
    'autotqft.verification.receipt', 'autotqft.verification.local_batch'))
""", str(source), str(output)], capture_output=True, text=True, timeout=60)
            self.assertEqual(cold.returncode, 0, cold.stderr)
            summary = json.loads(cold.stdout)
            self.assertEqual(summary["verification_outcome"], "PROVED")
            self.assertFalse(summary["category_identity_computed"])
            proof = RECORD.reopen(output / RECORD.FILE)
            self.assertEqual(summary["checks"], proof.checks)
            spec = CI.loads_source_json(proof.input_bytes)
            self.assertEqual(spec, BICHARACTER.construct(parameter)["body"]["spec"])
            information, _ref, _raw = construction.read(output, CATEGORY_PROOF.read(output)["complete_presentation_reference"])
            self.assertNotIn("spec", information["information"])
            self.assertFalse((output / "RESULT.json").exists())
            self.assertFalse((output / "RECEIPT.json").exists())
            source.unlink()  # This proof does not require the research input.
            original = {p.name: p.read_bytes() for p in output.iterdir()}
            read = subprocess.run([sys.executable, "-B", "-c", """
import sys
from autotqft.realization.category_input import export_category_input
view = export_category_input(sys.argv[1])
assert view['presentation_summary']['completeness'] == 'complete_N_F_R'
assert not any(name in sys.modules for name in (
    'autotqft.search.execution', 'autotqft.search.candidate',
    'autotqft.evidence.finite_symmetry', 'autotqft.dshworker',
    'autotqft.verification.closed_object', 'autotqft.verification.receipt',
    'autotqft.verification.local_batch'))
""", str(output)], capture_output=True, text=True, timeout=30)
            self.assertEqual(read.returncode, 0, read.stderr)
            self.assertEqual(original, {p.name: p.read_bytes() for p in output.iterdir()})

    def test_actual_cli_preserves_surrogate_diagnostics(self):
        from autotqft.verification.category_test import c2
        for label in ("\udcff", "e\u0301\ud800"):
            with self.subTest(label=ascii(label)), tempfile.TemporaryDirectory() as tmp:
                spec = c2(label=label)
                spec["F"]["|".join(("1", label, label, "1", label, "1"))] = {"rat": [2, 1]}
                root = Path(tmp)
                source, output = root / "parameter.json", root / "proof"
                parameter = CI.source_bytes(BRAIDED.build_parameter(METHOD, {}, spec))
                source.write_bytes(parameter)
                result = subprocess.run([sys.executable, "-B", "-m", "autotqft.search.execution",
                    str(source), str(output)], capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 2, result.stderr)
                record = RECORD.reopen(output / RECORD.FILE)
                summary = json.loads(result.stdout)
                self.assertEqual(summary["verification_outcome"], "INPUT_INVALID")
                self.assertEqual(summary["checks"], record.checks)
                self.assertIn(label, summary["checks"][-1]["detail"])
                self.assertTrue(result.stdout.isascii())
                self.assertEqual(record.input_bytes, CI.source_bytes(spec))
                self.assertEqual(source.read_bytes(), parameter)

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
                        patch.object(VERIFICATION, "verify_record", wraps=VERIFICATION.verify_record) as verify:
                    status, summary = run_cli(source, output)
                self.assertEqual(status, 0, summary)
                self.assertEqual(verify.call_count, 1)
                proof = RECORD.reopen(output / RECORD.FILE)
                self.assertEqual(CI.loads_source_json(proof.input_bytes), spec)
                self.assertEqual(export_category_input(output)["presentation_summary"]["completeness"], completeness)
                self.assertFalse((output / "CONSTRUCTION.json").exists())

    def test_optional_construction_basis_has_the_same_absence_semantics(self):
        from autotqft.evidence import construction

        spec = {"indexing": "multiplicity@v2"}
        modules = [{"label": "1", "vector_space_dimension": 1}]
        basis = {"1|1|1|1": [[{"rat": [1, 1]}]]}
        data = {"simple_modules": modules, "fusion_basis": basis}
        for supplied in ({}, {"splitting_basis": None}):
            information = {**supplied, "representation_data": data}
            before = copy.deepcopy(information)
            self.assertEqual(construction.splitting_basis(spec, information),
                             {"simple_modules": modules, "fusion_basis": basis})
            self.assertEqual(information, before)
        self.assertIsNone(construction.splitting_basis(spec,
            {"representation_data": {"fusion_basis": None}}))
        # A malformed non-null witness stays supplied; selection cannot repair it.
        self.assertEqual(construction.splitting_basis(spec,
            {"splitting_basis": {}, "representation_data": data}), {})

    def test_auxiliary_routing_does_not_turn_untrusted_witnesses_into_proof(self):
        spec = PresentedMatrixTest.fusion_spec()
        # Isolate the caller boundary, not a mathematical verdict. Each
        # witness still has to be checked by the real complete verifier.
        for auxiliary in (
                {"splitting_basis": {"simple_modules": [], "fusion_basis": {}},
                 "coefficient_coordinates": {"fields": [], "values": []}},
                {"near_group_source": {"group_orders": [3], "pairing": [], "a": [], "b": [], "c": {"rat": [1, 1]}},
                 "coefficient_coordinates": {"fields": [], "values": []}}):
            with self.subTest(auxiliary=tuple(auxiliary)), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source, output = root / "parameter.json", root / "proof"
                source.write_bytes(CI.canonical_bytes(FUSION.build_parameter(METHOD, {}, spec, **auxiliary)))
                error = RuntimeError("boundary-only sentinel")
                with patch.object(VERIFICATION, "verify_record", side_effect=error) as execute, \
                        self.assertRaises(RuntimeError) as caught:
                    run_cli(source, output)
                self.assertIs(caught.exception, error)
                call = execute.call_args
                self.assertEqual(CI.loads_source_json(call.args[0]), spec)
                self.assertFalse(call.kwargs["braided"])
                for key in ("splitting_basis", "coefficient_coordinates", "near_group_source"):
                    if key in auxiliary:
                        self.assertEqual(CI.loads_source_json(call.kwargs[key]), auxiliary[key])
                    else:
                        self.assertNotIn(key, call.kwargs)
                self.assertFalse(output.exists())

    @unittest.skipUnless(os.environ.get("AUTOTQFT_TEST_NATIVE_OBJECT_VERIFY") == "1",
                         "requires the configured native exact-verifier control")
    def test_native_genuine_multiplicity_complete_product(self):
        from autotqft.realization import category_input, lattice_task
        from autotqft.dshworker import Worker
        spec = PresentedMatrixTest.fusion_spec()
        spec["cat"] = "cafe\u0301"
        spec.pop("multiplicity_free", None)
        spec.pop("unrecognised", None)
        self.assertGreater(max(row[3] for row in spec["N"]), 1)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root / "parameter.json", root / "proof"
            source.write_bytes(CI.source_bytes(FUSION.build_parameter(METHOD, {}, spec)))
            status, summary = run_cli(source, output)
            self.assertEqual(status, 0, summary)
            proof = RECORD.reopen(output / RECORD.FILE)
            self.assertEqual(proof.scope, "NF")
            self.assertEqual(summary["checks"], proof.checks)
            self.assertEqual(CI.loads_source_json(proof.input_bytes), spec)
            self.assertFalse(summary["category_identity_computed"])
            original = {p.name: p.read_bytes() for p in output.iterdir()}
            brief = root / "brief.md"
            brief.write_text("Complete fusion input; no braiding or physical target is asserted.")
            with patch.object(subprocess, "Popen", side_effect=AssertionError("read invoked algebra")):
                view = category_input.export_category_input(output)
                self.assertEqual(view["presentation_summary"]["completeness"], "complete_N_F")
                lattice_task.prepare_lattice_task(root / "task", category_root=output, brief=brief)
                worker = Worker(root / "run", "lattice-proposal", root / "task")
                try:
                    pages, offset = [], 0
                    while offset is not None:
                        observed = worker.dispatch("lattice-proposal.read", {
                            "resource": "inputs/retained-complete_presentation.json", "offset": offset})
                        pages.append(observed["text"])
                        offset = observed["next_offset"]
                    self.assertEqual(json.loads("".join(pages)), spec)
                finally:
                    worker.close()
            self.assertEqual(original, {p.name: p.read_bytes() for p in output.iterdir()})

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
                        patch.object(VERIFICATION, "verify_record", side_effect=failure), \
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
            self.assertEqual(RECORD.reopen(output / RECORD.FILE).outcome, "PROVED")
            self.assertFalse((output / "CONSTRUCTION.json").exists())

    def test_progress_is_operational_and_best_effort(self):
        stream = io.StringIO()
        label = "test operation e\u0301 \udcff"
        with contextlib.redirect_stderr(stream):
            self.assertEqual(EXECUTION._observed("TEST", label, lambda: 3), 3)
        events = [json.loads(line.removeprefix("AUTOTQFT_PROGRESS "))
                  for line in stream.getvalue().splitlines()]
        self.assertEqual([row["state"] for row in events], ["STARTED", "RETURNED"])
        self.assertTrue(all(row["message"].startswith(label) for row in events))
        self.assertTrue(all(not row["scientific_authority"] for row in events))
        with patch.object(EXECUTION.sys.stderr, "write", side_effect=OSError("closed observer")):
            self.assertEqual(EXECUTION._observed("TEST", "test operation", lambda: 3), 3)


class PresentedScalarTest(unittest.TestCase):
    def test_parameter_payload_is_exact_data_not_an_identity_encoding(self):
        parameter = BRAIDED.build_parameter(METHOD, {"description": "cafe\u0301"},
                                            dict(z2(), cat="e\u0301"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = json.dumps(parameter, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
            for source, accepted in ((raw, True),
                    (raw.replace(b'"schema":', b'"schema": "duplicate", "schema":', 1), False),
                    (raw.replace(b'"description":', b'"tolerance": 0.1, "description":', 1), True),
                    (raw.replace(b'"description":', b'"invalid": NaN, "description":', 1), False)):
                (root / "input.json").write_bytes(source)
                if not accepted:
                    with self.assertRaises(ValueError):
                        CANDIDATE.build_parameter_candidate(
                            root, "input.json", parameter["schema"], "symmetry_coordinate",
                            "untrusted_worker", "data-reader-control")
                    continue
                envelope = CANDIDATE.build_parameter_candidate(
                    root, "input.json", parameter["schema"], "symmetry_coordinate",
                    "untrusted_worker", "data-reader-control")
                _, parsed, original = CANDIDATE.load_parameter_candidate(envelope, root=root)
                self.assertEqual(parsed, json.loads(source))
                self.assertEqual(original, source)
                # Equivalent JSON is still not the original bound file.
                (root / "input.json").write_bytes(CI.source_bytes(parameter))
                with self.assertRaisesRegex(ValueError, "bytes changed"):
                    CANDIDATE.load_parameter_candidate(envelope, root=root)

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
        """Verify and retain first; identity is a separate read-only operation."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parameter = BRAIDED.build_parameter(METHOD, {"n": 2, "semion": True}, z2(semion=True))
            write_candidate(root, "semion", parameter)
            output = root / "semion-output"
            with patch.object(COMPLETION, "complete_parameter", side_effect=AssertionError("complete data invoked constructor")):
                status, summary = run_cli(root / "semion-parameter.json", output)
            self.assertEqual(status, 0, summary)
            self.assertFalse(summary["category_identity_computed"])
            proof = RECORD.reopen(output / RECORD.FILE)
            inspected = CATEGORY_PROOF.read(output)
            self.assertEqual(proof.raw, inspected["record"].raw)
            self.assertEqual(CI.loads_source_json(proof.input_bytes), parameter["body"]["spec"])
            self.assertNotIn("construction", inspected)
            self.assertEqual(inspected["construction_artifacts"]["references"], {})
            self.assertFalse((output / "CONSTRUCTION.json").exists())
            original = {p.name: p.read_bytes() for p in output.iterdir()}
            with patch.object(VERIFICATION, "verify_record", side_effect=AssertionError("identity reverified category")):
                identity = IDENTITY.compute_complete_scalar_braided_identity_kernel(proof.input_bytes)
            self.assertTrue(identity["semantic_subject"])
            self.assertEqual(original, {p.name: p.read_bytes() for p in output.iterdir()})
            write_candidate(root, "wrong", BRAIDED.build_parameter(METHOD, {"n": 2, "wrong": True}, z2(wrong_associator=True)))
            status, summary = run_cli(root / "wrong-parameter.json", root / "wrong-output")
            self.assertEqual(status, 2)
            self.assertEqual(summary["verification_outcome"], "DISPROVED")
            self.assertEqual(RECORD.reopen(root / "wrong-output" / RECORD.FILE).outcome, "DISPROVED")

    def test_fresh_incomplete_input_stops_before_verification(self):
        parameter = BRAIDED.build_parameter(METHOD, {}, z2())
        parameter["body"]["spec"]["F"] = {}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_candidate(root, "input", parameter)
            with patch.object(VERIFICATION, "verify_record", side_effect=AssertionError("incomplete data reached verifier")), \
                    patch.object(COMPLETION, "complete_parameter", side_effect=AssertionError("incomplete data invoked solver")), \
                    self.assertRaises(CANDIDATE.ParameterRejected):
                run_cli(root / "input-parameter.json", root / "category")
            self.assertFalse((root / "category").exists())

    def test_task_attachments_follow_result_type_not_construction_or_identity(self):
        from autotqft.realization import lattice_task

        for presentation, spec in ((FUSION, dict(z2(), R={})), (BRAIDED, z2(semion=True))):
            with self.subTest(profile=presentation.PRESENTATION_PROFILE), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                write_candidate(root, "input", presentation.build_parameter(METHOD, {}, spec))
                category = root / "category"
                status, summary = run_cli(root / "input-parameter.json", category)
                self.assertEqual(status, 0, summary)
                proof = RECORD.reopen(category / RECORD.FILE)
                self.assertEqual(proof.scope, "NFR" if presentation.braided else "NF")
                self.assertEqual(CI.loads_source_json(proof.input_bytes), spec)
                original = {p: p.read_bytes() for p in category.iterdir()}
                brief = root / "brief.md"
                brief.write_text("Inspect the complete data; no physical target is assumed.")
                with patch("subprocess.Popen", side_effect=AssertionError("task preparation launched algebra")):
                    task = root / "category-task"
                    lattice_task.prepare_lattice_task(task, category_root=category, brief=brief)
                    _, files, _ = lattice_task.read_task(task)
                    self.assertEqual(files["retained-verification_record.json"], proof.raw)
                    self.assertEqual(files["retained-complete_presentation.json"], proof.input_bytes)
                    self.assertNotIn("retained-construction.json", files)
                    self.assertNotIn("retained-verification_receipt.json", files)
                    self.assertNotIn("retained-result.json", files)
                    self.assertNotIn("retained-source_parameter.json", files)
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
    def test_scoped_gauging_parent_uses_same_coordinates_not_serialization(self):
        from copy import deepcopy
        from autotqft.completion import representations as REP

        parent = REP.quantum_double(group="A4")
        original = deepcopy(parent)
        unit = parent["unit"]
        child = dict(deepcopy(parent), cat="cafe\u0301")
        child.pop("multiplicity_free", None)
        child.pop("unrecognised", None)
        child["N"].reverse()
        child["N"].append([unit, unit, child["labels"][1], 0])
        fkey = "|".join([unit] * 6 + ["1"] * 4)
        rkey = "|".join([unit] * 3 + ["1"] * 2)
        child["F"][fkey] = child["R"][rkey] = {"rat": [1, 1]}
        CONTRACT.validate_complete_spec_v3(child, braided=True)
        request = COMPLETION.A4_QUOTIENT_GAUGING.build_parameter("parent", child, [0, 1, 3, 2])
        self.assertEqual(request["body"]["parent"]["spec"], child)

        class ParentAccepted(Exception):
            pass

        def modules(group):
            if group == "S4":
                raise ParentAccepted
            self.assertEqual(group, "A4")
            return "parent-source"

        # The real complete parent above is the reference. Isolate this guard
        # from repeating its constructor or materializing the larger child;
        # this proves admission semantics, not a complete gauging computation.
        with patch.object(REP, "_double_modules", side_effect=modules), \
                patch.object(REP, "_cyclic_double_twist", return_value=("parent-source", None)), \
                patch.object(REP, "_complete_double", return_value=parent):
            with self.assertRaises(ParentAccepted):
                REP.a4_quotient_gauging(child, [0, 1, 3, 2])
            wrong = deepcopy(child)
            wrong["F"][fkey] = {"rat": [0, 1]}
            with self.assertRaises(ConstructionUnsupported) as stopped:
                REP.a4_quotient_gauging(wrong, [0, 1, 3, 2])
            self.assertEqual(VALIDATE.classify(stopped.exception)[0], "unsupported")
            wrong = deepcopy(child)
            wrong["R"][next(iter(parent["R"]))] = {"rat": [7, 1]}
            with self.assertRaises(ConstructionUnsupported):
                REP.a4_quotient_gauging(wrong, [0, 1, 3, 2])
        request["body"]["parent"]["spec"]["N"][0][3] = 99
        self.assertNotEqual(request["body"]["parent"]["spec"], child)
        self.assertEqual(parent, original)

    def test_subcategory_worker_write_proof_and_actual_receiving(self):
        from autotqft.dshworker import Worker
        from autotqft.realization import category_handoff, category_input
        from autotqft.completion import subcategory
        for braided in (False, True):
            parent = dict(z2(), cat="cafe\u0301")
            for name in ("ring", "multiplicity_free", "unrecognised"):
                parent.pop(name)
            if not braided:
                parent["R"] = {}
            profile = "braided_fusion_category" if braided else "fusion_category"
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as tmp:
                worker = Worker(Path(tmp), "stacking")
                self.addCleanup(worker.close)
                seed = {"ordinal": 1, "program": "stacking", "outcome": "proposed",
                        **CANDIDATE.write_complete_input(worker.run_root, 1, parent, profile)}
                worker.ledger["candidates"].append(seed)
                first = worker.dispatch("stacking.validate", {"candidate_record_id": seed["candidate_record_id"]})
                self.assertTrue(first["verification_proved"], first)
                proposed = worker.dispatch("stacking.propose", {"slots": 1, "subcategories": [{
                    "parent_id": first["retained_root_reference"], "simple_labels": parent["labels"]}]})
                candidate = proposed["candidates"][0]
                self.assertEqual(candidate["outcome"], "proposed", proposed)
                parameter, reference = VALIDATE.parameter_input(candidate, worker.run_root)
                self.assertEqual(parameter["body"]["parent"]["spec"], parent)
                proved = worker.dispatch("stacking.validate", {"candidate_record_id": candidate["candidate_record_id"]})
                self.assertTrue(proved["verification_proved"], proved)
                self.assertEqual(worker.ledger["validations"][1]["parameter_reference"], reference)
                originals = {p: p.read_bytes() for p in Path(tmp).rglob("*") if p.is_file()}
                with patch.object(subcategory, "restrict_spec", side_effect=AssertionError("read constructed")), \
                        patch.object(subcategory, "validate_complete", side_effect=AssertionError("read validated schema")), \
                        patch("subprocess.Popen", side_effect=AssertionError("read ran a backend")):
                    category_handoff.inspect_category_run(worker.run_root)
                    view = category_input.export_category_input(worker.run_root / proved["retained_root"])
                self.assertEqual(view["complete_presentation"]["cat"], "full-subcategory(cafe\u0301)")
                self.assertEqual(view["complete_presentation"]["F"], parent["F"])
                self.assertEqual({p: p.read_bytes() for p in originals}, originals)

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
        from autotqft.verification import scalar as SCALAR

        spec = z2()
        spec["R"]["x|x|1"] = {"rat": [-1, 1]}
        selected = SCALAR.selected_presentation(CI.canonical_bytes(spec))
        self.assertEqual(SCALAR.check_stages(selected)[1]["outcome"], "PROVED")
        source_name = "prototype/autotqft/verification/scalar.py"
        read_bytes = Path.read_bytes
        for stage, value in (("F", 1), ("R", -1)):
            malformed = CI.copy_exact(spec)
            legacy = SCALAR.selected_presentation(CI.canonical_bytes(malformed))
            field = "f_symbols" if stage == "F" else "r_symbols"
            legacy[field][next(iter(legacy[field]))] = "("
            predicate = SCALAR.check if stage == "F" else SCALAR.check_braiding_after_fusion
            self.assertEqual(predicate(legacy)["outcome"], "INPUT_INVALID")
            for error in (MemoryError, ArithmeticError, RuntimeError):
                with self.subTest(stage=stage, error=error.__name__), tempfile.TemporaryDirectory() as tmp:
                    fault = (f'    if s == {value}:\n'
                             f'        raise {error.__name__}("injected exact decoder failure")\n').encode()
                    def inject_decoder_failure(path, *args, **kwargs):
                        raw = read_bytes(path, *args, **kwargs)
                        if path == VERIFICATION._REPO / source_name:
                            anchor = b"def exact_value(s):\n"
                            self.assertEqual(raw.count(anchor), 1)
                            return raw.replace(anchor, anchor + fault, 1)
                        return raw
                    root = Path(tmp)
                    parameter = BRAIDED.build_parameter(METHOD, {}, spec)
                    write_candidate(root, "input", parameter)
                    # Inject into the source actually run by the retained-proof
                    # process, not the unused parent interpreter's imported code.
                    with patch.object(Path, "read_bytes", inject_decoder_failure):
                        status, summary = run_cli(root / "input-parameter.json", root / "verification")
                    self.assertEqual(status, 2)
                    self.assertEqual(summary["verification_outcome"], "UNRESOLVED")
                    self.assertFalse((root / "category").exists())
                    record = RECORD.reopen(root / "verification" / RECORD.FILE)
                    self.assertEqual(record.outcome, "UNRESOLVED")
                    self.assertIn(fault, record.sources[source_name])
                    failed = record.body["checks"][-1]
                    self.assertEqual(failed["stage"], "fusion" if stage == "F" else "braiding")
                    self.assertIn("injected exact decoder failure", failed["detail"])
                    if stage == "R":
                        self.assertEqual(record.body["checks"][1]["outcome"], "PROVED")
                    with self.assertRaisesRegex(ValueError, "complete positive proof"):
                        CATEGORY_PROOF.read(root / "verification")

    def test_presented_result_survives_catalogue_retirement(self):
        from autotqft.realization.category_input import export_category_input

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parameter = BRAIDED.build_parameter(METHOD, {}, z2())
            write_candidate(root, "input", parameter)
            output = root / "category"
            status, summary = run_cli(root / "input-parameter.json", output)
            self.assertEqual(status, 0, summary)
            proof = RECORD.reopen(output / RECORD.FILE)
            view = export_category_input(output)
            original = {p.name: p.read_bytes() for p in output.iterdir()}
            for families in ({}, {BRAIDED.PARAMETER_SCHEMA: {"route": "not-a-constructor"}}):
                with patch.object(COMPLETION, "FAMILIES", families), \
                     patch.object(BRAIDED, "validate_parameter", side_effect=AssertionError("current validator")), \
                     patch.object(BRAIDED, "PRESENTATION_PROFILE", "retired"), \
                     patch("subprocess.Popen", side_effect=AssertionError("recorded read launched backend")):
                    self.assertEqual(RECORD.reopen(output / RECORD.FILE).raw, proof.raw)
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
            (root / "input.json").write_bytes(CI.source_bytes(parameter))
            output = root / "category"
            status, summary = run_cli(root / "input.json", output)
            self.assertEqual(status, 0, summary)
            proof = RECORD.reopen(output / RECORD.FILE)
            child = c.construct(parameter)["body"]["spec"]
            with patch.object(c, "validate_parameter", side_effect=AssertionError("current validator")), \
                 patch.object(c, "construct", side_effect=AssertionError("current constructor")), \
                 patch.object(COMPLETION, "FAMILIES", {}), \
                 patch.object(COMPLETION.SUBCATEGORY.MATH, "validate_complete", side_effect=AssertionError("current input schema")), \
                 patch("subprocess.Popen", side_effect=AssertionError("read launched a backend")):
                self.assertEqual(RECORD.reopen(output / RECORD.FILE).raw, proof.raw)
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
            self.assertNotIn("spec", stored["information"])
            self.assertNotIn("stratum", stored["information"])
            self.assertNotIn("ruleset", stored["information"])
            self.assertEqual(stored["subject"], CATEGORY_PROOF.read(output)["complete_presentation_reference"])

    def test_subcategory_selection_order_reaches_retained_public_input(self):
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
                    source = root / "input.json"
                    source.write_bytes(original)
                    output = root / "category"
                    status, summary = run_cli(source, output)
                    self.assertEqual(status, 0, summary)
                    proof = RECORD.reopen(output / RECORD.FILE)
                    with patch.object(c, "construct", side_effect=AssertionError("read constructed")), \
                            patch("subprocess.Popen", side_effect=AssertionError("read launched backend")):
                        self.assertEqual(RECORD.reopen(output / RECORD.FILE).raw, proof.raw)
                        view = export_category_input(output)
                    self.assertEqual(view["complete_presentation"], expected)
                    self.assertEqual(source.read_bytes(), original)
                    self.assertIsNone(view["source_parameter"])
                    self.assertEqual(CI.canonical_bytes(supplied), original)
                    self.assertEqual(view["presentation_summary"]["completeness"],
                                     "complete_N_F_R" if c.braided else "complete_N_F")

    def test_proposal_notes_never_name_retained_artifacts(self):
        for note in ("construction", "previous-experiment", None, ["unused"], {"note": True}):
            parameter = FUSION.build_parameter(METHOD, {}, dict(z2(), R={}))
            parameter["parameter_id"] = note
            original = CI.source_bytes(parameter)
            with self.subTest(note=note), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                write_candidate(root, "input", parameter)
                output = root / "category"
                status, summary = run_cli(root / "input-parameter.json", output)
                self.assertEqual(status, 0, summary)
                proof = RECORD.reopen(output / RECORD.FILE)
                self.assertEqual((root / "input-parameter.json").read_bytes(), original)
                self.assertEqual(CI.loads_source_json(proof.input_bytes), parameter["body"]["spec"])
                self.assertEqual(set(p.name for p in output.iterdir()), {RECORD.FILE, RECORD.FILE + ".id"})
                self.assertEqual((output / (RECORD.FILE + ".id")).read_text(),
                                 RECORD.reference(proof)["artifact_id"])


class OriginalPresentedArchiveTest(unittest.TestCase):
    """Only original archive semantics; not the producer for current science."""

    def test_original_presented_construction_reads_without_producer(self):
        """Old recorded provenance is readable; new output does not recreate it."""
        from autotqft.evidence import finite_symmetry_test as ARCHIVE, finite_symmetry as RESULT
        from autotqft.realization.category_input import export_category_input

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old, current = root / "original", root / "current"
            ARCHIVE.original_archive("presented", old)
            parameter = CI.loads_source_json(RESULT.read_retained_artifact(old, RESULT.inspect_retained_result(old)["parameter_reference"]))
            write_candidate(root, "input", parameter)
            previous = RESULT.reopen(old)
            original = {p.name: p.read_bytes() for p in old.iterdir()}
            self.assertIn("CONSTRUCTION.json", original)
            status, summary = run_cli(root / "input-parameter.json", current)
            self.assertEqual(status, 0, summary)
            with patch.object(BRAIDED, "validate_parameter", side_effect=AssertionError("read uses current intake")), \
                    patch("subprocess.Popen", side_effect=AssertionError("read reexecutes algebra")):
                self.assertEqual(RESULT.reopen(old), previous)
                old_view, new_view = export_category_input(old), export_category_input(current)
                for field in ("complete_presentation", "presentation_summary"):
                    self.assertEqual(old_view[field], new_view[field])
                self.assertEqual(old_view["source_parameter"],
                                 CI.loads_source_json((root / "input-parameter.json").read_bytes()))
                self.assertIsNone(new_view["source_parameter"])
                self.assertEqual(new_view["retained_result"]["format"], "exact-category-record@1")
            self.assertFalse((current / "CONSTRUCTION.json").exists())
            self.assertEqual(original, {p.name: p.read_bytes() for p in old.iterdir()})

    def test_retained_parameter_address_is_read_not_regenerated(self):
        from autotqft.evidence import finite_symmetry_test as ARCHIVE, finite_symmetry as RESULT
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = ARCHIVE.original_archive("named-nf", root / "category")
            summary = RESULT.reopen(output)
            before = {p.name: p.read_bytes() for p in output.iterdir()}
            with patch.object(COMPLETION, "complete_parameter", side_effect=AssertionError("read constructed")), \
                    patch("subprocess.Popen", side_effect=AssertionError("read launched backend")):
                inspected = RESULT.inspect_retained_result(output, summary)
            self.assertEqual(inspected["parameter_reference"]["artifact_id"], "recorded-parameter-address")
            self.assertEqual({p.name: p.read_bytes() for p in output.iterdir()}, before)

if __name__ == "__main__":
    unittest.main()
