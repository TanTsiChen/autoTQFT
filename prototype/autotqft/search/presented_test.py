"""Complete untrusted scalar/matrix N/F(/R) through existing stage owners.

The two profiles bind complete N/F or N/F/R independently of scalar/matrix
indexing. These controls check exact input accounting and the shared scientific
chain: a semion reaches retained identity, an incorrect associator is DISPROVED,
and operational failures remain nonresults.
"""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.completion import ConstructionUnsupported, finite_symmetry as COMPLETION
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


class PresentedScalarTest(unittest.TestCase):
    def test_parameter_contract_round_trip(self):
        parameter = BRAIDED.build_parameter(METHOD, {"n": 2, "semion": True}, z2(semion=True))
        self.assertEqual(parameter["schema"], BRAIDED.PARAMETER_SCHEMA)
        self.assertEqual(BRAIDED.validate_parameter(parameter), parameter)
        self.assertNotIn("parameter_id", parameter)
        self.assertNotIn("stratum_id", parameter["body"])
        construction = BRAIDED.construct(parameter)
        self.assertEqual(construction["schema"], BRAIDED.CONSTRUCTION_SCHEMA)
        self.assertEqual(construction["body"]["spec"], z2(semion=True))
        self.assertEqual(construction["body"]["constructor_route"], BRAIDED.CONSTRUCTOR_ROUTE)
        self.assertTrue(construction["body"]["structural_checks"]["passthrough"])
        # The completion table binds the family exactly once, by its parameter schema.
        family = COMPLETION.FAMILIES[BRAIDED.PARAMETER_SCHEMA]
        self.assertIs(family["constructor"], BRAIDED)
        self.assertEqual(family["route"], BRAIDED.CONSTRUCTOR_ROUTE)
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
        """The unchanged bridge decides a presented spec: retained identity or DISPROVED."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "candidates"
            root.mkdir()
            write_candidate(root, "semion", BRAIDED.build_parameter(METHOD, {"n": 2, "semion": True}, z2(semion=True)))
            output = Path(tmp) / "semion-output"
            summary = RESULT.run_real("semion-candidate.json", source_root=os.fspath(root),
                                      output_directory=os.fspath(output))
            self.assertEqual(summary["disposition"], "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
            self.assertEqual(RESULT.reopen(output), summary)
            inspected = RESULT.inspect_retained_result(output, summary)
            self.assertEqual(inspected["result"]["body"]["constructor_route"], BRAIDED.CONSTRUCTOR_ROUTE)
            self.assertEqual(inspected["result"]["body"]["parameter_schema"], BRAIDED.PARAMETER_SCHEMA)
            self.assertEqual(inspected["complete_spec_raw"], CI.canonical_bytes(z2(semion=True)))
            write_candidate(root, "wrong", BRAIDED.build_parameter(METHOD, {"n": 2, "wrong": True}, z2(wrong_associator=True)))
            with self.assertRaises(RESULT.FiniteSymmetryVerifiedCategoryRejected) as caught:
                RESULT.run_real("wrong-candidate.json", source_root=os.fspath(root),
                                output_directory=os.fspath(Path(tmp) / "wrong-output"))
            outcome, reason = VALIDATE.classify(caught.exception)
            self.assertEqual(outcome, "verifier_rejection")
            self.assertIn("DISPROVED", reason)
            self.assertEqual(VALIDATE.stage_of(caught.exception), "verification")
            self.assertFalse((Path(tmp) / "wrong-output").exists())


class PresentedMatrixTest(unittest.TestCase):
    @staticmethod
    def fusion_spec():
        path = Path(__file__).resolve().parents[2] / "fixtures" / "a4_neargroup_classification_certificate.json"
        return CI.loads_exact_json(path.read_text())["classes"][0]["representative_spec"]

    def test_complete_profiles_and_exact_completion(self):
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
                construction = COMPLETION.complete_parameter(parameter)
                self.assertEqual(construction["body"]["spec"], spec)
                self.assertEqual(set(construction), {"schema", "body"})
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
        self.assertEqual(FUSION.construct(parameter)["body"]["spec"], nf)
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
            self.assertEqual(FUSION.construct(parameter)["body"]["spec"], nf)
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
        self.assertEqual(FUSION.construct(parameter)["body"]["spec"], nf)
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
                        with self.assertRaises(RESULT.FiniteSymmetryVerifiedCategoryRejected) as caught:
                            RESULT.run_real("input-candidate.json", source_root=root,
                                            output_directory=root / "category",
                                            verification_output_directory=root / "verification")
                    self.assertEqual(VALIDATE.classify(caught.exception)[0], "unresolved")
                    self.assertEqual(VALIDATE.stage_of(caught.exception), "verification")
                    self.assertFalse((root / "category").exists())
                    self.assertFalse(list(root.glob(".autotqft-finite-symmetry-*")))
                    if error is MemoryError:
                        # The evidence owner adds stage context without losing
                        # the original resource failure or fabricating a receipt.
                        self.assertIs(caught.exception.__cause__, failure)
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
            summary = RESULT.run_real("input-candidate.json", source_root=root, output_directory=output)
            view = export_category_input(output)
            original = {p.name: p.read_bytes() for p in output.iterdir()}
            for families in ({}, {**COMPLETION.FAMILIES, BRAIDED.PARAMETER_SCHEMA:
                                 dict(COMPLETION.FAMILIES[BRAIDED.PARAMETER_SCHEMA], route="renamed")}):
                with patch.object(COMPLETION, "FAMILIES", families), \
                     patch.object(BRAIDED, "CONSTRUCTION_SCHEMA", "retired"), \
                     patch.object(BRAIDED, "PRESENTATION_PROFILE", "retired"), \
                     patch("subprocess.Popen", side_effect=AssertionError("recorded read launched backend")):
                    self.assertEqual(RESULT.reopen(output), summary)
                    self.assertEqual(export_category_input(output), view)
            self.assertEqual({p.name: p.read_bytes() for p in output.iterdir()}, original)

    def test_all_routes_use_coordinates_without_hash_or_catalogue_admission(self):
        # One point from every served route; no expensive double construction.
        parameters = []
        for family in COMPLETION.FAMILIES.values():
            c = family["constructor"]
            spec = z2() if getattr(c, "braided", True) else dict(z2(), R={})
            kwargs = {}
            if c in (FUSION, BRAIDED):
                args = (METHOD, {}, spec)
            elif c in (COMPLETION.SUBCATEGORY.SCALAR, COMPLETION.SUBCATEGORY.FUSION,
                        COMPLETION.SUBCATEGORY.BRAIDED):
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
        self.assertEqual(len(parameters), 20)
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
                if c in (FUSION, BRAIDED):
                    self.assertEqual(COMPLETION.complete_parameter(old)["body"]["spec"],
                                     p["body"]["spec"])
                for malformed in (dict(p["body"], requested_output="partial"),
                                  {key: p["body"][key] for key in ("family", "requested_output")}):
                    wrong = dict(p, body=malformed)
                    with self.assertRaises(CANDIDATE.ParameterRejected) as caught:
                        COMPLETION.complete_parameter(wrong)
                    self.assertEqual(VALIDATE.classify(caught.exception)[0], "verifier_rejection")
                    self.assertEqual(VALIDATE.stage_of(caught.exception), "completion")

    def test_internal_constructor_errors_are_not_input_refutations(self):
        from autotqft.search import representation as REP

        pointed = COMPLETION.POINTED_QUADRATIC.V4
        ty = COMPLETION.BRAIDED_TY.V4
        child = COMPLETION.SUBCATEGORY.SCALAR
        # Faults occur after the real parameter checks, including inside the
        # matrix-capable representation path; no costly double is constructed.
        cases = (
            (pointed.build_parameter([0, 0], 0), pointed, "_f_value"),
            (ty.all_parameters()[0], COMPLETION.BRAIDED_TY, "_constructed_spec_for"),
            (REP.DIHEDRAL.build_parameter(3), REP.REP, "group_representation"),
            (REP.A4_DOUBLE.build_parameter(), REP.REP, "quantum_double"),
            (child.build_parameter("parent", z2(), ["1", "x"]),
             COMPLETION.SUBCATEGORY, "_restrict_complete_spec"),
        )
        for parameter, owner, operation in cases:
            for error in (ValueError, KeyError, TypeError):
                failure = error("generated data is malformed")
                with self.subTest(schema=parameter["schema"], error=error.__name__):
                    with patch.object(owner, operation, side_effect=failure), \
                            self.assertRaises(COMPLETION.FiniteSymmetryCompletionUnavailable) as caught:
                        COMPLETION.complete_parameter(parameter)
                    self.assertEqual(VALIDATE.classify(caught.exception)[0], "unresolved")
                    self.assertEqual(VALIDATE.stage_of(caught.exception), "completion")
                    self.assertIs(caught.exception.__cause__, failure)

    def test_construction_domain_stops_have_no_message_or_refutation_authority(self):
        from dataclasses import replace
        from itertools import product
        from autotqft.completion import representations as REP

        ty = COMPLETION.BRAIDED_TY
        for operation, arguments in ((ty._root_of_unity, (1, 3)),
                                     (ty._inverse_sqrt_value, (3, 0, 1))):
            with self.assertRaises(ConstructionUnsupported) as caught:
                operation(*arguments)
            self.assertEqual(VALIDATE.classify(caught.exception)[0], "unsupported")
            self.assertEqual(VALIDATE.stage_of(caught.exception), "completion")

        coordinates = tuple(product(range(5), repeat=2))
        profile = replace(COMPLETION.POINTED_QUADRATIC.V4._profile, moduli=(5, 5),
                          labels=tuple(map(str, range(25))), coordinates=coordinates)
        with self.assertRaises(ConstructionUnsupported):
            COMPLETION.POINTED_QUADRATIC.PointedQuadraticConstructor(profile)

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
        self.assertEqual(VALIDATE.stage_of(caught.exception), "completion")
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
        c = COMPLETION.SUBCATEGORY.SCALAR
        spec = z2()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parameter = c.build_parameter("parent", spec, spec["labels"])
            from autotqft.evidence.finite_symmetry_test import _write_source
            name, _ = _write_source(root, "input", parameter, c,
                                    "deterministic_constructor", "subcategory-control")
            output = root / "category"
            result = RESULT.run_real(name, source_root=root, output_directory=output,
                                     environment=dict(os.environ, AUTOTQFT_DISPLAY_NOTE="unused"))
            child = c.construct(parameter)["body"]["spec"]
            with patch.object(c, "validate_parameter", side_effect=AssertionError("current validator")), \
                 patch.object(c, "construct", side_effect=AssertionError("current constructor")), \
                 patch.object(COMPLETION, "FAMILIES", {}), \
                 patch.object(COMPLETION.SUBCATEGORY, "_validate_complete", side_effect=AssertionError("current input schema")), \
                 patch("subprocess.Popen", side_effect=AssertionError("read launched a backend")):
                self.assertEqual(RESULT.reopen(output), result)
                check = COMPLETION.SUBCATEGORY.check_restriction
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

        for c in (COMPLETION.SUBCATEGORY.SCALAR, COMPLETION.SUBCATEGORY.FUSION,
                  COMPLETION.SUBCATEGORY.BRAIDED):
            for reverse_parent in (False, True):
                parent = z2() if c.braided else dict(z2(), R={})
                if reverse_parent:
                    parent["labels"].reverse()
                canonical = c.build_parameter("parent", parent, parent["labels"])
                supplied = CI.copy_exact(canonical)
                supplied["body"]["simple_labels"].reverse()
                original = CI.canonical_bytes(supplied)
                with self.subTest(profile=c.name, reverse_parent=reverse_parent), \
                        tempfile.TemporaryDirectory() as tmp:
                    self.assertEqual(c.validate_parameter(supplied), canonical)
                    expected = c.construct(canonical)["body"]["spec"]
                    root = Path(tmp)
                    name, _ = _write_source(root, "input", supplied, c,
                                            "untrusted_worker", "selection-order-control")
                    output = root / "category"
                    summary = RESULT.run_real(name, source_root=root, output_directory=output)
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
                summary = RESULT.run_real("input-candidate.json", source_root=root, output_directory=output)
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
                summary = RESULT.run_real("input-candidate.json", source_root=root, output_directory=output)
            before = {p.name: p.read_bytes() for p in output.iterdir()}
            with patch.object(FUSION, "construct", side_effect=AssertionError("read constructed")), \
                    patch("subprocess.Popen", side_effect=AssertionError("read launched backend")):
                inspected = RESULT.inspect_retained_result(output, summary)
            self.assertEqual(inspected["parameter_reference"]["artifact_id"], "recorded-parameter-address")
            self.assertEqual({p.name: p.read_bytes() for p in output.iterdir()}, before)

if __name__ == "__main__":
    unittest.main()
