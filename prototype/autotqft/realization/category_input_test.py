"""Real retained-category controls for the proposal-facing consumer boundary."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import exact_json, finite_symmetry, reference
from autotqft.realization import category_input, lattice_task, tqft_interpretation
from autotqft.search import braided_ty, candidate, pointed_bicharacter, pointed_quadratic


class CategoryInputTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix="autotqft-category-input-test-")
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.parent = Path(cls.temporary.name)
        source = cls.parent / "source"
        source.mkdir()
        # Small complete categories; the actual public writer verifies and
        # retains each one. No synthetic positive receipts or expected roots.
        cases = (
            ("strict", pointed_bicharacter, pointed_bicharacter.all_parameters()[0],
             "deterministic_enumerator", (4, 16, 27, 9)),
            ("quadratic", pointed_quadratic.V4,
             pointed_quadratic.V4.build_parameter([1, 3], 1),
             "main_agent", (4, 16, 27, 9)),
            ("quadratic_modular", pointed_quadratic.V4,
             pointed_quadratic.V4.build_parameter([1, 3], 0),
             "human_proposal", (4, 16, 27, 9)),
            ("ty", braided_ty, braided_ty.all_parameters()[0],
             "human_proposal", (5, 28, 106, 19)),
        )
        cls.cases = {}
        for name, constructor, parameter, method, counts in cases:
            payload = name + "-parameter.json"
            (source / payload).write_bytes(exact_json.canonical_bytes(parameter))
            proposed = candidate.build_parameter_candidate(
                os.fspath(source), payload, constructor.PARAMETER_SCHEMA,
                "symmetry_coordinate", method, "category-input-control@v1")
            candidate_file = name + "-candidate.json"
            (source / candidate_file).write_bytes(exact_json.canonical_bytes(proposed))
            root = cls.parent / name
            completed = finite_symmetry.run_real(
                candidate_file, source_root=source, output_directory=root)
            cls.cases[name] = {
                "root": root, "parameter": parameter, "candidate": proposed,
                "spec": constructor.construct(parameter)["body"]["spec"],
                "counts": counts, "result_id": completed["result_id"],
                "files": {p.name: p.read_bytes() for p in root.iterdir()},
            }

    def test_complete_data_across_three_constructor_routes(self):
        routes = set()
        for case in self.cases.values():
            with self.subTest(root=case["root"].name):
                exported = category_input.export_category_input(case["root"])
                self.assertEqual(exported["complete_presentation"], case["spec"])
                self.assertEqual(exported["source_parameter"], case["parameter"])
                self.assertEqual(exported["source_candidate"], case["candidate"])
                result = exported["retained_result"]
                self.assertEqual(result["result_id"], case["result_id"])
                routes.add(result["body"]["constructor_route"])
                summary = exported["presentation_summary"]
                self.assertEqual((summary["rank"], *summary["stored_coordinate_counts"].values()),
                                 case["counts"])
        self.assertEqual(len(routes), 3)

    def test_nontrivial_associator_and_exact_algebraic_roots_survive(self):
        exported = category_input.export_category_input(self.cases["quadratic"]["root"])
        spec = exported["complete_presentation"]
        self.assertTrue(any(value != {"rat": [1, 1]} for value in spec["F"].values()))
        roots = [value for value in spec["R"].values() if "coeffs" in value]
        self.assertTrue(roots)
        self.assertTrue(all(value["root_order"] == "real_imag_lex_exact@v1" for value in roots))
        self.assertEqual(exact_json.loads_exact_json(exact_json.canonical_json(exported)), exported)

    def test_source_and_identity_scope_are_preserved_without_physical_promotion(self):
        for case in self.cases.values():
            exported = category_input.export_category_input(case["root"])
            self.assertEqual(exported["source_candidate"]["body"]["origin"],
                             case["candidate"]["body"]["origin"])
            retained = json.loads(case["files"][finite_symmetry.RESULT_FILE])
            self.assertEqual(exported["retained_result"], retained)
            self.assertEqual(exported["physical_interpretation"]["status"],
                             "not_assessed_by_this_export")
            self.assertNotIn("derived_data", exported["physical_interpretation"])
            self.assertNotIn("TQFTPresentation", exported)

    def test_nontrivial_associator_reaches_a_separate_interpreted_task(self):
        case = self.cases["quadratic_modular"]
        brief = self.parent / "nontrivial-brief.md"
        brief.write_text("Research a realization using the complete category and its qualified interpretation.\n")
        output = self.parent / "nontrivial-task"
        with patch.object(subprocess, "Popen", side_effect=AssertionError("backend on handoff")):
            lattice_task.prepare_lattice_task(output, category_root=case["root"], brief=brief,
                interpretation_profile=tqft_interpretation.FOURTH_ROOT_PROFILE)
        _, files, _ = lattice_task.read_task(output)
        category = json.loads(files["category.json"])
        target = json.loads(files["interpretation.json"])
        self.assertEqual(category["complete_presentation"], case["spec"])
        self.assertEqual(category["physical_interpretation"]["status"], "not_assessed_by_this_export")
        self.assertEqual(target["retained_result_reference"], category["retained_result_reference"])
        self.assertEqual(target["status"], "interpreted")
        self.assertTrue(target["checks"]["nontrivial_associator_in_supplied_gauge"])
        self.assertEqual(target["derived_data"]["chiral_central_charge_mod_8"], 0)
        self.assertEqual({p.name: p.read_bytes() for p in case["root"].iterdir()}, case["files"])
        for profile, selected in ((tqft_interpretation.PROFILE, case),
                                  (tqft_interpretation.FOURTH_ROOT_PROFILE, self.cases["quadratic"])):
            destination = self.parent / ("unavailable-" + profile)
            with self.assertRaises(tqft_interpretation.InterpretationUnavailable):
                lattice_task.prepare_lattice_task(destination, category_root=selected["root"], brief=brief,
                                                 interpretation_profile=profile)
            self.assertFalse(destination.exists())

    def test_exact_references_bind_original_bytes(self):
        case = self.cases["strict"]
        exported = category_input.export_category_input(case["root"])
        result = exported["retained_result"]
        self.assertEqual(exported["retained_result_reference"], reference.build(
            result["result_id"], result["schema"], case["files"][finite_symmetry.RESULT_FILE]))
        for field, role in (("complete_presentation", "complete_presentation"),
                            ("source_candidate", "source_candidate"),
                            ("source_parameter", "source_parameter")):
            ref = result["body"]["artifacts"][role]
            self.assertEqual(reference.build(ref["artifact_id"], ref["artifact_schema"],
                                            exact_json.canonical_bytes(exported[field])), ref)

    def test_reopen_needs_no_process_and_preserves_the_retained_root(self):
        for case in self.cases.values():
            with patch.object(subprocess, "Popen", side_effect=AssertionError("backend on export")):
                category_input.export_category_input(case["root"])
            self.assertEqual({p.name: p.read_bytes() for p in case["root"].iterdir()}, case["files"])

    def test_caller_mutation_cannot_change_a_later_export(self):
        root = self.cases["strict"]["root"]
        first = category_input.export_category_input(root)
        original = exact_json.canonical_bytes(first)
        first["complete_presentation"]["F"].clear()
        first["source_parameter"]["body"].clear()
        self.assertEqual(exact_json.canonical_bytes(category_input.export_category_input(root)), original)

    def test_missing_or_corrupt_evidence_is_not_exported(self):
        for name in ("SPEC.json", "VERIFICATION_RECEIPT.json", "IDENTITY_KERNEL.json"):
            for mutation in ("missing", "changed"):
                with self.subTest(file=name, mutation=mutation):
                    root = self.parent / ("corrupt-" + name + "-" + mutation)
                    shutil.copytree(self.cases["strict"]["root"], root)
                    if mutation == "missing":
                        (root / name).unlink()
                    else:
                        (root / name).write_bytes((root / name).read_bytes() + b"\n")
                    with self.assertRaises(finite_symmetry.FiniteSymmetryVerifiedCategoryRejected):
                        category_input.export_category_input(root)

    def test_cli_views_agree_and_existing_output_is_preserved(self):
        root = self.cases["ty"]["root"]
        output = self.parent / "category.json"
        category_input.main([str(root), "--output", str(output)])
        data = exact_json.loads_exact_json(output.read_text())
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            category_input.main([str(root), "--format", "markdown"])
        markdown = stream.getvalue()
        embedded = markdown.split("```json\n", 1)[1].rsplit("\n```", 1)[0]
        self.assertEqual(json.loads(embedded), data)
        original = output.read_bytes()
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as rejected:
            category_input.main([str(root), "--output", str(output)])
        self.assertEqual(rejected.exception.code, 2)
        self.assertEqual(output.read_bytes(), original)

    def test_invalid_input_leaves_no_success_output(self):
        output = self.parent / "must-not-exist.json"
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as rejected:
            category_input.main([str(self.parent / "absent"), "--output", str(output)])
        self.assertEqual(rejected.exception.code, 2)
        self.assertFalse(output.exists())

    def test_output_cannot_pollute_evidence_even_through_a_directory_alias(self):
        case = self.cases["strict"]
        root = case["root"]
        alias = self.parent / "evidence-alias"
        alias.symlink_to(root, target_is_directory=True)
        for destination in (root, alias):
            with self.subTest(destination=destination.name):
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as rejected:
                    category_input.main([str(root), "--output", str(destination / "view.json")])
                self.assertEqual(rejected.exception.code, 2)
        self.assertEqual({p.name: p.read_bytes() for p in root.iterdir()}, case["files"])


if __name__ == "__main__":
    unittest.main()
