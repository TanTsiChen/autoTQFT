"""Real retained-category controls for the proposal-facing consumer boundary."""

from __future__ import annotations

import contextlib
import copy
import io
from itertools import permutations, product
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import exact_json, finite_symmetry, reference
from autotqft.completion import contract as completion_contract
from autotqft.realization import category_input
from autotqft.search import braided_ty, candidate, pointed_bicharacter, pointed_quadratic
from autotqft.verification import closed_object, scalar_spec


class FusionGroupMapTest(unittest.TestCase):
    """N-only mathematical controls, not substitute category-verifier tests."""

    def setUp(self):
        self.spec = pointed_quadratic.V4.construct(
            pointed_quadratic.V4.build_parameter([1, 3], 1))["body"]["spec"]
        self.data = {"cyclic_orders": [2, 2], "label_coordinates": {
            "0": [0, 0], "e1": [1, 0], "e2": [0, 1], "e12": [1, 1]}}

    def check(self, spec=None, data=None, subject=None):
        raw = exact_json.canonical_bytes(self.spec if spec is None else spec)
        if subject is None:
            subject = completion_contract.presentation_reference(raw, "complete-exact-nfr-presentation@v1")
        return scalar_spec.check_finite_abelian_fusion_labels(
            raw, subject, self.data if data is None else data)

    def test_all_six_v4_coordinate_maps_and_every_fusion_coefficient(self):
        original = exact_json.canonical_bytes(self.spec)
        self.assertTrue(any(x != {"rat": [1, 1]} for x in self.spec["F"].values()))
        fusion = {(a, b, c): n for a, b, c, n in self.spec["N"]}
        for coords in permutations(([1, 0], [0, 1], [1, 1])):
            data = {"cyclic_orders": [2, 2], "label_coordinates": {
                "0": [0, 0], **dict(zip(("e1", "e2", "e12"), coords))}}
            checked = self.check(data=data)
            self.assertEqual(checked["status"], "passed")
            self.assertEqual(checked["checked_products"], 16)
            mapping = data["label_coordinates"]
            for a, b, c in product(self.spec["labels"], repeat=3):
                self.assertEqual(fusion.get((a, b, c), 0), int(mapping[c] == [
                    (x + y) % 2 for x, y in zip(mapping[a], mapping[b])]))
        self.assertEqual(exact_json.canonical_bytes(self.spec), original)

    def test_wrong_maps_and_exact_types_are_rejected(self):
        variants = []
        for label, value in (("0", [1, 0]), ("e1", [0, 0]), ("e1", [2, 0]),
                             ("e1", [True, 0]), ("e1", [1.0, 0]), ("e1", [1])):
            data = copy.deepcopy(self.data)
            data["label_coordinates"][label] = value
            variants.append(data)
        for orders in ([4], [0, 2], [True, 4], [], [2, 3]):
            variants.append(dict(self.data, cyclic_orders=orders))
        missing = copy.deepcopy(self.data)
        del missing["label_coordinates"]["e12"]
        variants.append(missing)
        for data in variants:
            with self.subTest(data=data), self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
                self.check(data=data)

    def test_complete_sparse_accounting_rejects_changed_N(self):
        for mutation in ("missing", "extra", "duplicate", "wrong-output", "bool", "two", "zero"):
            spec = copy.deepcopy(self.spec)
            if mutation == "missing":
                spec["N"].pop()
            elif mutation == "extra":
                spec["N"].append(["0", "0", "e1", 1])
            elif mutation == "duplicate":
                spec["N"][-1] = list(spec["N"][0])
            elif mutation == "wrong-output":
                spec["N"][0][2] = "e1" if spec["N"][0][2] != "e1" else "0"
            else:
                spec["N"][0][3] = {"bool": True, "two": 2, "zero": 0}[mutation]
            with self.subTest(mutation=mutation), self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
                self.check(spec=spec)

    def test_wrong_subject_rejected_and_report_copies_both_inputs(self):
        checked = self.check()
        subject = checked["subject"]
        spec = copy.deepcopy(self.spec)
        spec["F"][next(iter(spec["F"]))] = {"rat": [7, 1]}
        with self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
            self.check(spec=spec, subject=subject)
        checked["subject"]["byte_count"] = 0
        checked["data"]["label_coordinates"]["e1"] = [0, 0]
        self.assertEqual(self.check()["data"], self.data)

    def test_document_schema_and_mathematical_profile_remain_distinct(self):
        raw = exact_json.canonical_bytes(self.spec)
        direct = reference.build("fusion-label-control", "spec@v3", raw)
        typed = completion_contract.presentation_reference(raw, "complete-exact-nfr-presentation@v1")
        for subject in (direct, typed):
            self.assertEqual(self.check(subject=subject)["subject"], subject)
        with self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
            self.check(subject=reference.build("wrong-profile", "wrong@v1", raw))

    def test_renamed_labels_and_unit_position_are_not_constructor_names(self):
        names = {"0": "vacuum", "e1": "b", "e2": "a", "e12": "c"}
        spec = copy.deepcopy(self.spec)
        spec["labels"] = [names[a] for a in reversed(spec["labels"])]
        spec["unit"] = names[spec["unit"]]
        spec["N"] = [[names[a], names[b], names[c], n] for a, b, c, n in spec["N"]]
        for field in ("F", "R"):
            spec[field] = {"|".join(names[a] for a in key.split("|")): value
                           for key, value in spec[field].items()}
        data = dict(self.data, label_coordinates={names[a]: x for a, x in
                                                  self.data["label_coordinates"].items()})
        self.assertEqual(self.check(spec, data)["checked_products"], 16)

    def test_cyclic_four_and_TY_do_not_inherit_the_all_label_v4_claim(self):
        # Synthetic N-only C4 control; no F/R validity is claimed for this edit.
        spec = copy.deepcopy(self.spec)
        labels = spec["labels"]
        spec["N"] = [[a, b, labels[(i+j) % 4], 1] for i, a in enumerate(labels)
                     for j, b in enumerate(labels)]
        data = {"cyclic_orders": [4], "label_coordinates": {a: [i] for i, a in enumerate(labels)}}
        self.assertEqual(self.check(spec, data)["checked_products"], 16)
        with self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
            self.check(spec)
        ty = braided_ty.construct(braided_ty.all_parameters()[0])["body"]["spec"]
        with self.assertRaises(scalar_spec.CompleteScalarSpecRejected):
            self.check(ty)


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
            ("z2_z4", pointed_quadratic.Z2_Z4,
             pointed_quadratic.Z2_Z4.build_parameter([1, 1], 1),
             "deterministic_enumerator", (8, 64, 343, 49)),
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
            proof_root = cls.parent / (name + "-complete-proof") if name == "z2_z4" else None
            with patch.object(finite_symmetry.VERIFICATION, "verify_complete_presentation",
                              wraps=finite_symmetry.VERIFICATION.verify_complete_presentation) as verifier:
                completed = finite_symmetry.run_real(
                    candidate_file, source_root=source, output_directory=root,
                    verification_output_directory=proof_root)
                assert verifier.call_count == 1
            cls.cases[name] = {
                "root": root, "proof_root": proof_root, "parameter": parameter, "candidate": proposed,
                "spec": constructor.construct(parameter)["body"]["spec"],
                "counts": counts, "result_id": completed["result_id"],
                "files": {p.name: p.read_bytes() for p in root.iterdir()},
            }

    def test_complete_data_across_constructor_routes(self):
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
        self.assertEqual(len(routes), 4)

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

    def test_group_context_and_original_construction_artifacts(self):
        for name, case in self.cases.items():
            exported = category_input.export_category_input(case["root"])
            context = exported["construction_context"]
            self.assertEqual(context["subject"], exported["retained_result"]["body"]["artifacts"][
                "complete_presentation"])
            self.assertEqual(exported["presentation_summary"]["completeness"], "complete_N_F_R")
            self.assertEqual(context["relations"], [])
            structures = context["structures"]
            self.assertEqual(len(structures), 0 if name == "ty" else 1)
            for structure in structures:
                self.assertEqual(structure["role"], "fusion_labels")
                self.assertEqual(structure["checks"], [scalar_spec.check_finite_abelian_fusion_labels(
                    case["files"]["SPEC.json"], context["subject"], structure["data"])])
            construction = context["recorded_construction"]
            self.assertEqual(construction["availability"], "retained_v3")
            self.assertEqual(finite_symmetry.read_retained_artifact(
                case["root"], exported["retained_result_reference"]),
                case["files"][finite_symmetry.RESULT_FILE])
            for ref in construction["references"].values():
                raw = finite_symmetry.read_retained_artifact(case["root"], ref)
                self.assertIn(raw, case["files"].values())
            constructor = json.loads(finite_symmetry.read_retained_artifact(
                case["root"], construction["references"]["construction"]))
            self.assertEqual(constructor["body"]["spec"], exported["complete_presentation"])

    def test_recorded_group_coordinates_are_checked_not_trusted(self):
        case = self.cases["z2_z4"]
        exported = category_input.export_category_input(case["root"])
        context = exported["construction_context"]
        stratum = context["recorded_construction"]["references"]["stratum"]
        structure, = context["structures"]
        self.assertEqual(structure["sources"], [context["subject"], stratum])
        self.assertEqual(structure["data"]["cyclic_orders"], [2, 4])
        self.assertEqual(structure["checks"][0]["checked_products"], 64)
        self.assertTrue(any(x != {"rat": [1, 1]} for x in exported["complete_presentation"]["F"].values()))
        raw = finite_symmetry.read_retained_artifact(case["root"], stratum)
        for mutation in ("wrong-coordinate", "duplicate-label", "wrong-order", "missing", "bool"):
            body = json.loads(raw)["body"]
            if mutation == "wrong-coordinate":
                body["label_coordinates"][0]["coordinate"] = [1, 0]
            elif mutation == "duplicate-label":
                body["label_coordinates"].append(body["label_coordinates"][0])
            elif mutation == "wrong-order":
                body["group_decomposition"] = ["Z/2", "Z/3"]
            elif mutation == "missing":
                body.pop("label_coordinates")
            else:
                body["label_coordinates"][0]["coordinate"] = [False, 0]
            # Only the optional group hint is adversarial here. The unchanged
            # category still has its actual complete positive retained proof.
            with self.subTest(mutation=mutation), patch.object(
                    category_input, "read_retained_artifact",
                    return_value=exact_json.canonical_bytes({"body": body})):
                changed = category_input.export_category_input(case["root"])
                self.assertEqual(changed["construction_context"]["structures"], [])
                self.assertEqual(changed["complete_presentation"], exported["complete_presentation"])
                self.assertEqual(changed["retained_result"], exported["retained_result"])

    def test_optional_complete_verification_reuses_the_same_execution(self):
        case = self.cases["z2_z4"]
        root = case["proof_root"]
        original = {p.name: p.read_bytes() for p in root.iterdir()}
        with patch.object(subprocess, "Popen", side_effect=AssertionError("proof reopen ran a process")):
            execution = closed_object.reopen_closed_execution(root)
        self.assertEqual(exact_json.canonical_bytes(execution.receipt), case["files"]["VERIFICATION_RECEIPT.json"])
        self.assertEqual(execution.artifact_bytes(execution.receipt["body"]["subject"]["artifact_id"]),
                         case["files"]["SPEC.json"])
        self.assertEqual({p.name: p.read_bytes() for p in root.iterdir()}, original)
        self.assertEqual({p.name: p.read_bytes() for p in case["root"].iterdir()}, case["files"])
        self.assertTrue(all(self.cases[name]["proof_root"] is None for name in ("strict", "quadratic", "ty")))

    def test_invalid_verification_destinations_refuse_before_computation(self):
        category = self.parent / "must-not-start-category"
        existing = self.cases["z2_z4"]["proof_root"]
        for proof in (category, existing, self.parent / "missing-parent" / "proof"):
            with self.subTest(proof=proof.name), patch.object(subprocess, "Popen",
                    side_effect=AssertionError("invalid output started a process")), \
                    self.assertRaises(finite_symmetry.FiniteSymmetryVerifiedCategoryRejected):
                finite_symmetry.run_real("not-read.json", source_root=self.parent,
                                         output_directory=category, verification_output_directory=proof)
            self.assertFalse(category.exists())

    def test_complete_proof_survives_a_later_identity_failure(self):
        case = self.cases["z2_z4"]
        execution = closed_object.reopen_closed_execution(case["proof_root"])
        proof = finite_symmetry.VERIFICATION.freeze_proof(
            execution, execution.receipt["body"]["subject"])
        operations = dict(finite_symmetry._PRODUCTION_OPERATIONS)
        # Reuse only this already real, complete proof to isolate the failure
        # boundary. No synthetic or mocked mathematical verdict is supplied.
        operations["verify"] = lambda *_args: dict(proof, execution=execution)
        operations["identity_compute"] = lambda *_args: (_ for _ in ()).throw(RuntimeError("identity failure control"))
        category, saved = self.parent / "failed-identity-category", self.parent / "saved-complete-proof"
        with patch.object(subprocess, "Popen", side_effect=AssertionError("persistence control ran a process")), \
                self.assertRaises(finite_symmetry.FiniteSymmetryVerifiedCategoryRejected):
            finite_symmetry._execute(
                "z2_z4-candidate.json", self.parent / "source", category,
                finite_symmetry.DEFAULT_REPO, os.environ.copy(), operations,
                verification_output_directory=saved, _test_token=finite_symmetry._TEST_TOKEN)
        self.assertFalse(category.exists())
        self.assertEqual(closed_object.reopen_closed_execution(saved).receipt, execution.receipt)
        self.assertEqual({p.name: p.read_bytes() for p in case["root"].iterdir()}, case["files"])

    def test_cli_routes_the_optional_complete_proof_output(self):
        with patch.object(finite_symmetry, "run_real", return_value={}) as run, \
                contextlib.redirect_stdout(io.StringIO()):
            finite_symmetry.main(["--run-real", "--source-root", "source", "--source-candidate", "candidate.json",
                                  "--output", "category", "--verification-output", "proof"])
        self.assertEqual(run.call_args.kwargs["verification_output_directory"], "proof")

    def test_v2_storage_control_discloses_replay_without_fabricating_artifacts(self):
        # Same real positive evidence in the historical storage layout. This
        # is a format control, not a newly claimed historical computation.
        root = self.parent / "legacy-layout"
        shutil.copytree(self.cases["strict"]["root"], root)
        result_path = root / finite_symmetry.RESULT_FILE
        result = json.loads(result_path.read_bytes())
        result["schema"] = finite_symmetry.LEGACY_SCHEMA
        result["result_id"] = finite_symmetry._content_id(result["body"], result["schema"])
        result_path.write_bytes(exact_json.canonical_bytes(result))
        for path in root.glob("*.bin"):
            path.unlink()
        original = {path.name: path.read_bytes() for path in root.iterdir()}
        with patch.object(finite_symmetry, "_source_replay", wraps=finite_symmetry._source_replay) as replay:
            exported = category_input.export_category_input(root)
        self.assertEqual(replay.call_count, 1)
        self.assertEqual(exported["read_boundary"]["construction"], "historical_constructor_replay")
        self.assertEqual(exported["construction_context"]["recorded_construction"], {
            "availability": "not_retained_in_v2", "references": {}, "provenance_only": []})
        with patch.object(finite_symmetry, "_source_replay", side_effect=AssertionError("legacy replay")):
            with self.assertRaises(finite_symmetry.FiniteSymmetryVerifiedCategoryRejected):
                finite_symmetry.read_retained_artifact(root, result["body"]["artifacts"]["complete_presentation"])
        self.assertEqual({path.name: path.read_bytes() for path in root.iterdir()}, original)

    def test_explicit_resource_handoff_preserves_original_bytes_and_role_boundary(self):
        from autotqft.dshworker import Worker
        from autotqft.realization import lattice_task
        case = self.cases["z2_z4"]
        exported = category_input.export_category_input(case["root"])
        refs = {**exported["retained_result"]["body"]["artifacts"],
                **exported["construction_context"]["recorded_construction"]["references"],
                "result": exported["retained_result_reference"]}
        resources = [("retained-" + role + ".json", "reference",
                      finite_symmetry.read_retained_artifact(case["root"], ref))
                     for role, ref in refs.items()]
        brief = self.parent / "construction-brief.md"
        brief.write_text("Inspect the supplied mathematical construction; no physical claim is assumed.\n")
        task = self.parent / "construction-task"
        with patch.object(subprocess, "Popen", side_effect=AssertionError("native handoff")):
            lattice_task.prepare_lattice_task(task, category_root=case["root"], brief=brief,
                                             resources=resources)
            worker = Worker(self.parent / "construction-reader", "lattice-proposal", task)
            for name, _kind, expected in resources:
                chunks, offset = [], 0
                while offset is not None:
                    page = worker.dispatch("lattice-proposal.read", {
                        "resource": "inputs/" + name, "offset": offset, "characters": 997})
                    chunks.append(page["text"])
                    offset = page["next_offset"]
                self.assertEqual("".join(chunks).encode("utf-8"), expected)
        with self.assertRaises(ValueError):
            Worker(self.parent / "denied-numerical-reader", "numerical-study", numerical_task=task)
        self.assertEqual({path.name: path.read_bytes() for path in case["root"].iterdir()}, case["files"])

    def test_reopen_needs_no_process_and_preserves_the_retained_root(self):
        for case in self.cases.values():
            with patch.object(subprocess, "Popen", side_effect=AssertionError("backend on export")), \
                    patch.object(finite_symmetry, "_resolve", side_effect=AssertionError("constructor on export")):
                exported = category_input.export_category_input(case["root"])
                for ref in exported["construction_context"]["recorded_construction"]["references"].values():
                    finite_symmetry.read_retained_artifact(case["root"], ref)
            self.assertEqual({p.name: p.read_bytes() for p in case["root"].iterdir()}, case["files"])

    def test_caller_mutation_cannot_change_a_later_export(self):
        root = self.cases["strict"]["root"]
        first = category_input.export_category_input(root)
        original = exact_json.canonical_bytes(first)
        first["complete_presentation"]["F"].clear()
        first["source_parameter"]["body"].clear()
        first["construction_context"]["structures"][0]["data"]["cyclic_orders"].clear()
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
        self.assertIn("## Construction context", markdown)
        embedded = markdown.split("```json\n", 1)[1].rsplit("\n```", 1)[0]
        self.assertEqual(json.loads(embedded), data)
        original = output.read_bytes()
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as rejected:
            category_input.main([str(root), "--output", str(output)])
        self.assertEqual(rejected.exception.code, 2)
        self.assertEqual(output.read_bytes(), original)

    def test_group_summary_and_historical_rendering_keep_the_same_scope(self):
        exported = category_input.export_category_input(self.cases["quadratic"]["root"])
        rendered = category_input.render_category_input(exported)
        self.assertTrue('Group role: "fusion_labels"' in rendered)
        self.assertTrue('"cyclic_orders": [2, 2]' in rendered)
        self.assertTrue("no F/R, action or physical claim" in rendered)
        del exported["construction_context"]
        self.assertNotIn("## Construction context", category_input.render_category_input(exported))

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
