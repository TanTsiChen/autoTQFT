"""Small semantic and failure controls for proposal and reference numerics."""

from copy import deepcopy
from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.lattice.expressions import load
from autotqft.lattice.interpretation_test import square_source
from autotqft.lattice.model import InterpretedModel
from autotqft.realization import dense_reference as dense, proposal, reference_study as study
from autotqft.lattice.numerical_input import prepare_numerical_input
from autotqft.backends import category_execution as EXECUTION


EXAMPLES = study.ROOT / "harness/contracts/examples/lattice-v2"


class ProposalTest(unittest.TestCase):
    def test_source_is_bound_but_fidelity_and_construction_are_not_inferred(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.md"
            source.write_text("H = 0. This deliberately disagrees with the supplied physical model.\n")
            relation = {"suggested_output": "unverified category"}
            result = proposal.prepare_proposal(
                EXAMPLES / "binary-cell.json", source, method="human_proposal",
                assembly_notes=["Source/model mismatch still needs review."], construction_relation=relation)
            relation.clear()
            self.assertIsNone(result["category_input"])
            self.assertEqual(result["instance"]["full_dimension"], 16)
            self.assertEqual(result["source"]["text"], source.read_text())
            self.assertEqual(result["model"]["binding"], proposal.file_binding(EXAMPLES / "binary-cell.json"))
            self.assertEqual(result["assembly"]["source_fidelity"], "requires_separate_conformance_or_review")
            self.assertEqual(result["construction_relation"]["declaration"], {"suggested_output": "unverified category"})
            self.assertIn("unverified", result["construction_relation"]["status"])


class KnownCategoryInputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory(prefix="known-category-input-")
        cls.addClassCleanup(directory.cleanup)
        cls.root = Path(directory.name)
        cls.targets, cls.categories = study.known_categories(cls.root)
        cls.original = {p.relative_to(cls.root): p.read_bytes()
                        for p in cls.root.rglob("*") if p.is_file()}

    def tearDown(self):
        self.assertEqual({p.relative_to(self.root): p.read_bytes()
                          for p in self.root.rglob("*") if p.is_file()}, self.original)

    def test_theory_interpretation_keeps_field_values_and_checks_units(self):
        from jsonschema import ValidationError
        directory = tempfile.TemporaryDirectory(prefix="field-known-category-")
        self.addCleanup(directory.cleanup)
        parent = Path(directory.name)
        for target in self.targets:
            spec = deepcopy(target["category_input"]["complete_presentation"])
            matrix = target["input_selection"]["construction_coordinates"]["sign_bicharacter_matrix"]
            expected = study.derive_pointed_data(spec,matrix)
            spec["coefficient_field"] = dict(coeffs=[1,0,1],root_order="real_imag_lex_exact@v1",root_index=2)
            for table in ("F","R"):
                spec[table] = {k:{"coordinates":[v["rat"],[0,1]]} for k,v in spec[table].items()}
            unit,a = spec["labels"][:2]
            spec["R"][f"{unit}|{a}|{a}"] = {"coordinates":[[1,1],[0,1]]}
            before = deepcopy(spec)
            self.assertEqual(study.derive_pointed_data(spec,matrix),expected)
            self.assertEqual(spec,before)
            destination = parent / ("category-" + target["id"])
            destination.mkdir()
            proof = EXECUTION.verify_record(study.exact_json.source_bytes(spec),braided=True)
            self.assertEqual(proof.outcome,"PROVED")
            study.RECORD.retain(proof,destination / study.RECORD.FILE)
            spec["R"][f"{unit}|{a}|{a}"] = {"coordinates":[[0,1],[1,1]]}
            with self.assertRaises(ValidationError):
                study.derive_pointed_data(spec,matrix)
        original = {p.relative_to(parent):p.read_bytes() for p in parent.rglob("*") if p.is_file()}
        with patch.object(study.BICHARACTER,"construct",side_effect=AssertionError("read constructed input")), \
                patch.object(EXECUTION,"verify_record",side_effect=AssertionError("read reverified")), \
                patch.object(subprocess,"Popen",side_effect=AssertionError("read launched native algebra")):
            for _ in range(2):
                with tempfile.TemporaryDirectory(prefix="field-known-view-") as output:
                    reopened, _ = study.known_categories(Path(output),parent)
                self.assertEqual([row["interpretation"] for row in reopened],
                                 [row["interpretation"] for row in self.targets])
                self.assertTrue(all("coefficient_field" in row["category_input"]["complete_presentation"]
                                    for row in reopened))
        self.assertEqual({p.relative_to(parent):p.read_bytes() for p in parent.rglob("*") if p.is_file()},original)

    def test_fresh_inputs_keep_complete_data_without_research_or_identity(self):
        seeds = json.loads((study.ROOT / study.SEED_PATH).read_text())["targets"]
        self.assertEqual({p.name for p in self.root.iterdir()},
                         {"targets.json", "category-toric_code", "category-three_fermion"})
        for target, seed in zip(self.targets, seeds, strict=True):
            exported = target["category_input"]
            for key in ("indexing", "labels", "unit", "N", "F", "R"):
                self.assertEqual(exported["complete_presentation"][key], seed["complete_presentation"][key])
            self.assertIsNone(exported["source_parameter"])
            self.assertIsNone(exported["source_candidate"])
            self.assertEqual(exported["identity_status"], "not_computed")
            self.assertEqual(exported["retained_result"]["outcome"], "PROVED")
            self.assertEqual(study.RECORD.reopen(self.categories[target["id"]] / study.RECORD.FILE).scope, "NFR")
            self.assertEqual(exported["construction_context"]["recorded_construction"]["availability"], "retained")
            self.assertFalse((self.categories[target["id"]] / "RESULT.json").exists())
            self.assertFalse((self.categories[target["id"]] / "RECEIPT.json").exists())
        self.assertEqual([t["interpretation"]["data"]["chiral_central_charge_mod_8"] for t in self.targets], [0, 4])

    def test_reopen_needs_only_complete_proof_not_constructor_or_source_parameter(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            output = parent / "study"
            output.mkdir()
            # Publish only the original proof bytes; optional construction
            # information and producer research state are not prerequisites.
            for name, root in self.categories.items():
                destination = parent / ("category-" + name)
                destination.mkdir()
                study.RECORD.retain(study.RECORD.reopen(root / study.RECORD.FILE), destination / study.RECORD.FILE)
            with patch.object(study.BICHARACTER, "construct", side_effect=AssertionError("read constructed input")), \
                    patch.object(EXECUTION, "verify_record", side_effect=AssertionError("read reverified")), \
                    patch.object(subprocess, "Popen", side_effect=AssertionError("read launched a process")):
                reopened, _roots = study.known_categories(output, parent)
            self.assertEqual([t["interpretation"] for t in reopened], [t["interpretation"] for t in self.targets])
            self.assertTrue(all(t["input_selection"]["category_execution"] == "read_only_completed_input" for t in reopened))
            self.assertTrue(all(t["category_input"]["construction_context"]["recorded_construction"]["availability"]
                                == "not_recorded_by_complete_verification" for t in reopened))

    def test_another_valid_category_cannot_be_selected_by_directory_name(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            output = parent / "study"
            output.mkdir()
            other = study.RECORD.reopen(self.categories["three_fermion"] / study.RECORD.FILE)
            destination = parent / "category-toric_code"
            destination.mkdir()
            study.RECORD.retain(other, destination / study.RECORD.FILE)
            with self.assertRaisesRegex(ValueError, "Stored R disagrees"):
                study.known_categories(output, parent)
            self.assertFalse((output / "targets.json").exists())

    def test_actual_proposal_consumer_reads_the_independent_category(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.md"
            source.write_text(study.SOURCE, encoding="utf-8")
            with patch.object(study.BICHARACTER, "construct", side_effect=AssertionError("consumer constructed input")), \
                    patch.object(EXECUTION, "verify_record", side_effect=AssertionError("consumer reverified")):
                received = proposal.prepare_proposal(EXAMPLES / "edge-qubits.json", source,
                    method="known_control", assembly_notes=["Existing known-control input only."],
                    category_root=self.categories["toric_code"])
        self.assertEqual(received["category_input"], self.targets[0]["category_input"])
        self.assertEqual(received["construction_relation"]["status"], "unverified_proposal_declaration")
        self.assertEqual(received["assembly"]["source_fidelity"], "requires_separate_conformance_or_review")

    def test_complete_dense_fusion_encoding_keeps_the_same_known_controls(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            output = parent / "study"
            output.mkdir()
            for target in self.targets:
                spec = deepcopy(target["category_input"]["complete_presentation"])
                fusion = {tuple(row[:3]): row[3] for row in spec["N"]}
                spec["N"] = [[a, b, c, fusion.get((a, b, c), 0)]
                             for a in spec["labels"] for b in spec["labels"] for c in spec["labels"]]
                raw = study.exact_json.canonical_bytes(spec)
                record = EXECUTION.verify_record(raw, braided=True)
                self.assertEqual(record.outcome, "PROVED")
                destination = parent / ("category-" + target["id"])
                destination.mkdir()
                study.RECORD.retain(record, destination / study.RECORD.FILE)
            reopened, _roots = study.known_categories(output, parent)
            self.assertEqual([t["interpretation"] for t in reopened], [t["interpretation"] for t in self.targets])
            self.assertTrue(all(len(t["category_input"]["complete_presentation"]["N"]) == 64 for t in reopened))

    def test_failed_verification_is_retained_without_becoming_a_target(self):
        broken = study.BICHARACTER.construct([[0, 0], [1, 0]])
        broken["spec"]["F"][next(iter(broken["spec"]["F"]))] = {"rat": [0, 1]}
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(study.BICHARACTER, "construct", return_value=broken):
            parent = Path(directory)
            with self.assertRaisesRegex(RuntimeError, "verification returned DISPROVED"):
                study.known_categories(parent)
            root = parent / "category-toric_code"
            self.assertEqual(study.RECORD.reopen(root / study.RECORD.FILE).outcome, "DISPROVED")
            self.assertFalse((root / "CONSTRUCTION.json").exists())
            self.assertFalse((parent / "targets.json").exists())
            with self.assertRaisesRegex(ValueError, "complete positive proof"):
                study.export_category_input(root)

    def test_fusion_proof_is_not_a_complete_braided_control(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            output = parent / "study"
            output.mkdir()
            for target in self.targets:
                spec = dict(target["category_input"]["complete_presentation"], R={})
                raw = study.exact_json.source_bytes(spec)
                record = EXECUTION.verify_record(raw, braided=False)
                self.assertEqual(record.outcome, "PROVED")
                destination = parent / ("category-" + target["id"])
                destination.mkdir()
                study.RECORD.retain(record, destination / study.RECORD.FILE)
            with self.assertRaisesRegex(ValueError, "complete braided proof"):
                study.known_categories(output, parent)
            self.assertFalse((output / "targets.json").exists())

    def test_existing_output_refuses_before_mathematics(self):
        with patch.object(study.BICHARACTER, "construct", side_effect=AssertionError("existing output computed")), \
                self.assertRaises(FileExistsError):
            study.known_categories(self.root)

    def test_protected_output_refuses_before_mathematics(self):
        with patch.object(study.BICHARACTER, "construct", side_effect=AssertionError("protected output computed")), \
                self.assertRaisesRegex(ValueError, "guarded scientific state"):
            study.known_categories(study.ROOT / "kb")

    def test_cold_reference_path_with_research_and_old_archive_unavailable(self):
        program = """import importlib.abc, pathlib, sys
from unittest.mock import patch
class ExcludeResearch(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(('autotqft.search', 'autotqft.dsh', 'autotqft.evidence.finite_symmetry',
                'autotqft.verification.closed_object', 'autotqft.verification.local_batch',
                'autotqft.verification.receipt', 'autotqft.backends.confined')):
            raise AssertionError('Excluded dependency: ' + fullname)
sys.meta_path.insert(0, ExcludeResearch())
from autotqft.realization.reference_study import known_categories
targets, roots = known_categories(pathlib.Path(sys.argv[1]))
from autotqft.evidence import category_record as record
for root in roots.values():
    proof = record.reopen(root / record.FILE)
    assert proof.body['runtime']['backend'] == 'python'
    assert not any(name.endswith('.jl') for name in proof.sources)
assert len(targets) == 2 and len(roots) == 2
"""
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run([sys.executable, "-B", "-c", program, directory], cwd=directory,
                env={**{key: value for key, value in os.environ.items() if not key.startswith('JULIA')},
                     "PYTHONPATH": str(study.ROOT / "prototype")},
                capture_output=True, text=True, timeout=30)
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)


class DenseReferenceTest(unittest.TestCase):
    def test_transferred_input_in_a_fresh_numerical_process(self):
        source = load(EXAMPLES / "edge-qubits.json")
        original = deepcopy(source)
        physical_input = prepare_numerical_input(source)
        # Integration qualification: the numerical process gets the physical
        # view only. Calibration expectations are checked after it terminates.
        # This tests payload/import separation, not an OS filesystem sandbox.
        worker = """import json, sys
from autotqft.realization.dense_reference import solve
result = solve(json.load(sys.stdin), max_dimension=256, tolerance=1e-9)
modules = [name for name in sys.modules if name.startswith('autotqft.')]
print(json.dumps({'numerical_result': result.summary(), 'loaded_modules': modules}))
"""
        environment = {"PATH": os.defpath, "PYTHONPATH": str(study.ROOT / "prototype"),
                       "OPENBLAS_NUM_THREADS": "4", "OMP_NUM_THREADS": "4", "VECLIB_MAXIMUM_THREADS": "4"}
        with tempfile.TemporaryDirectory() as directory:
            completed = subprocess.run([sys.executable, "-B", "-c", worker], cwd=directory,
                                       env=environment, input=json.dumps(physical_input),
                                       capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        output = json.loads(completed.stdout)
        self.assertFalse(any(name.startswith(("autotqft.evidence", "autotqft.search",
                            "autotqft.realization.category_input", "autotqft.realization.proposal",
                            "autotqft.realization.reference_study")) for name in output["loaded_modules"]))
        result = output["numerical_result"]
        self.assertEqual(source, original)
        self.assertEqual(result["dimension"], 256)
        self.assertEqual(result["quality"]["status"], "passed_finite_matrix_checks")
        np.testing.assert_allclose(result["energies"][:4], -8, atol=1e-10, rtol=0)
        self.assertAlmostEqual(result["energies"][4] - result["energies"][3], 4)
        for text in (source["id"], "source_map", "toric-code", "category_input"):
            self.assertNotIn(text, completed.stdout)

    def test_numerical_applicability_checks_remain_with_the_consumer(self):
        source = load(EXAMPLES / "binary-cell.json")
        source["local_spaces"]["Q"]["operators"]["n"]["matrix"] = [[0, 1], [0, 0]]
        view = prepare_numerical_input(source)
        with patch.object(np.linalg, "eigh", side_effect=AssertionError("unvalidated H")):
            with self.assertRaises(dense.PhysicalCheckFailed):
                dense.solve(view, max_dimension=16, tolerance=1e-10)
            # An unbounded physical space remains a valid model. The selected
            # finite consumer is responsible for reporting its projection need.
            view = prepare_numerical_input(load(EXAMPLES / "ordinary-boson.json"))
            with self.assertRaises(dense.ReferenceUnavailable):
                dense.solve(view, max_dimension=256, tolerance=1e-10)

    def test_complete_diagonal_spectrum_including_multiplicities(self):
        result = dense.solve(load(EXAMPLES / "binary-cell.json"), max_dimension=16, tolerance=1e-10)
        single_cell = [0, 2, 5, 10]
        expected = sorted(a+b for a in single_cell for b in single_cell)
        np.testing.assert_allclose(result.energies, expected, atol=1e-12)
        self.assertEqual(result.quality["coverage"], "complete_unreduced_finite_product_space")
        self.assertEqual(result.summary()["target_data_consumed"], [])

    def test_nonuniform_complex_fermion_and_exception_against_source_formula(self):
        document = load(EXAMPLES / "square-fermion.json")
        original = deepcopy(document)
        result = dense.solve(document, max_dimension=64, tolerance=1e-9)
        basis = list(result.model.full_basis())
        rows = {ket: i for i, ket in enumerate(basis)}
        expected = np.zeros((64, 64), dtype=complex)
        for j, ket in enumerate(basis):
            for bra, value in square_source(ket).items():
                expected[rows[bra], j] = complex(value)
        np.testing.assert_allclose(result.matrix, expected, atol=1e-14)
        self.assertEqual(document, original)
        self.assertGreater(result.quality["coefficient_conversion_frobenius_error_estimate"], 0)

    def test_nonhermitian_and_imaginary_diagonal_never_reach_eigh(self):
        for operator in ([[0, 1], [0, 0]], [[0, 0], [0, {"complex": [0, 1]}]]):
            document = load(EXAMPLES / "binary-cell.json")
            document["local_spaces"]["Q"]["operators"]["n"]["matrix"] = operator
            with patch.object(np.linalg, "eigh", side_effect=AssertionError("unvalidated H")):
                with self.assertRaises(dense.PhysicalCheckFailed):
                    dense.solve(document, max_dimension=16, tolerance=1e-10)

    def test_budget_and_infinite_space_do_not_enumerate_basis(self):
        with patch.object(InterpretedModel, "full_basis", side_effect=AssertionError("basis allocated")):
            for filename, budget in (("binary-cell.json", 8), ("ordinary-boson.json", 100)):
                with self.subTest(model=filename), self.assertRaises(dense.ReferenceUnavailable):
                    dense.solve(load(EXAMPLES / filename), max_dimension=budget, tolerance=1e-10)

    def test_zero_residual_does_not_excuse_missing_or_duplicate_states(self):
        h, e, v = np.diag([0., 0., 1.]), np.array([0., 0., 1.]), np.eye(3)
        duplicate = v.copy()
        duplicate[:, 1] = duplicate[:, 0]
        zero = v.copy()
        zero[:, 1] = 0
        bad_cases = [(e, duplicate), (e, zero), (e[:2], v[:, :2]),
                     (e[[2, 0, 1]], v[:, [2, 0, 1]]), (np.array([0, 0, np.nan]), v)]
        for energies, states in bad_cases:
            with self.subTest(energies=energies), self.assertRaises(dense.NumericalQualityFailed):
                dense.validate_eigensystem(h, energies, states, tolerance=1e-10)
        with np.errstate(over="ignore", invalid="ignore"), self.assertRaises(dense.NumericalQualityFailed):
            dense.validate_eigensystem(np.eye(2)*1e308, np.array([1e308, 1e308]), np.eye(2), tolerance=1e-10)

    def test_onsite_fermion_embedding_keeps_jw_string(self):
        document = load(EXAMPLES / "square-fermion.json")
        document["terms"] = []
        result = dense.solve(document, max_dimension=64, tolerance=1e-10)
        result = replace(result, states=np.eye(64, dtype=complex))
        factor = result.model.geometry.factors[1]
        projected, _ = dense.local_projection(result, factor, "c", q=64)
        identity = np.eye(2)
        expected = np.diag([1, -1])
        expected = np.kron(expected, [[0, 1], [0, 0]])
        for _ in range(4):
            expected = np.kron(expected, identity)
        np.testing.assert_allclose(projected, expected, atol=1e-14)

    def test_projected_deviation_is_invariant_under_subspace_basis_rotation(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["terms"] = []
        result = dense.solve(document, max_dimension=16, tolerance=1e-10)
        factor = result.model.geometry.factors[-1]
        projected, deviation = dense.local_projection(result, factor, "n", q=2)
        unitary = np.array([[1, 1j], [1j, 1]]) / np.sqrt(2)
        # This control deliberately chooses a complex basis of a real
        # degenerate eigenspace; allocate that representation before rotation.
        states = result.states.astype(np.complex128)
        states[:, :2] = states[:, :2] @ unitary
        changed, changed_deviation = dense.local_projection(replace(result, states=states), factor, "n", q=2)
        np.testing.assert_allclose(changed, unitary.conj().T @ projected @ unitary, atol=1e-14)
        self.assertAlmostEqual(deviation, changed_deviation)


class StudySemanticsTest(unittest.TestCase):
    def test_output_cannot_pollute_reused_category_or_existing_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            retained = parent / "category-toric_code"
            retained.mkdir()
            (retained / "evidence").write_text("unchanged")
            alias = parent / "alias"
            alias.symlink_to(retained, target_is_directory=True)
            for destination in (parent, retained / "new", alias / "new"):
                with self.subTest(destination=destination.name), self.assertRaises(ValueError):
                    study.check_output(destination, parent)
            self.assertEqual([p.name for p in retained.iterdir()], ["evidence"])
            self.assertEqual((retained / "evidence").read_text(), "unchanged")
            study.check_output(parent / "new-study", parent)

    def test_source_mismatch_cannot_hide_behind_an_isospectral_change(self):
        document = load(EXAMPLES / "edge-qubits.json")
        document["instance"]["parameters"] = deepcopy(study.POINTS["product_control"])
        self.assertEqual(study.source_conformance(document, study.POINTS["product_control"])["column_count"], 256)
        # H=-sum Z is isospectral to H=-sum X, but it is not this source action.
        document["terms"][2]["operators"][0][1] = "Z"
        with self.assertRaisesRegex(ValueError, "source formula"):
            study.source_conformance(document, study.POINTS["product_control"])

    def test_coverage_tail_and_q_one_are_not_multiplet_evidence(self):
        def record(q, gap, ratio, complete=True):
            return {"raw": {"q": q, "coverage": {"complete": complete}},
                    "ordered_bounds": {"gap_lower": gap, "ratio_upper": ratio}}
        rows = [record(1, 0.001, None), record(4, 3.9, 0.02), record(8, 2, 0.01, False), record(16, None, None)]
        selected = study.selected_prefixes(rows, {"energy_resolution": 1e-8, "multiplet_ratio_max": .1})
        self.assertEqual([row["q"] for row in selected], [1, 4])
        self.assertEqual(len(rows), 4)

    def test_spectral_agreement_does_not_promote_construction_or_discriminate_targets(self):
        toric = {"id": "toric", "interpretation": {"data": {"labels": list(range(4)),
                 "z_vec_z2_matches_complete_nfr_in_declared_gauge": True}}}
        other = deepcopy(toric)
        other["id"] = "different_ribbon_data"
        other["interpretation"]["data"]["z_vec_z2_matches_complete_nfr_in_declared_gauge"] = False
        for target in (toric, other):
            observed = study.compare_target(target, [{"q": 1}, {"q": 4}])
            self.assertEqual(observed["spectral_status"], "compatible_prefix_present")
            self.assertIn("unresolved", observed["target_discrimination"])
        self.assertEqual(study.construction_choice(other)["status"], "no_matching_construction_in_this_rule")
        self.assertIn("not nonrealizability", study.construction_choice(other)["fallback"])
        self.assertEqual(study.compare_target(toric, [{"q": 1}])["spectral_status"], "no_compatible_prefix_under_selected_policy")


if __name__ == "__main__":
    unittest.main()
