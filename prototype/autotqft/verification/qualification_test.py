"""Public complete-proof -> topological qualification -> cold CLI controls."""

from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from jsonschema import ValidationError

from autotqft.evidence import category, category_record as RECORD, category_properties as PROPERTIES, tqft
from autotqft.verification import qualification as MATH
from autotqft.verification.category_test import c2, check
from autotqft.verification.properties_test import semion, gauged_c3, identity_gram


class QualificationBoundaryTest(unittest.TestCase):
    def test_operation_failure_is_not_a_negative_mathematical_decision(self):
        for braided in (False, True):
            spec = c2(braided=braided)
            with tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                RECORD.retain(check(spec, braided=braided), root / RECORD.FILE)
                original = (root / RECORD.FILE).read_bytes()
                for error in (OSError("runtime missing"), TimeoutError("allowance exhausted"),
                              RuntimeError("native failure"), subprocess.TimeoutExpired("native", 1)):
                    with self.subTest(braided=braided, error=error), patch.object(MATH.julia_process,
                            "configured_julia_command", side_effect=error):
                        results = (MATH.qualify(spec, braided=braided), tqft.qualify(root))
                        for result in results:
                            self.assertEqual(result["status"], "unresolved")
                            self.assertEqual(result["physical"]["status"],
                                             "unresolved" if braided else "unsupported")
                            if not braided:
                                self.assertIn("requires a supplied braiding", result["physical"]["reason"])
                            self.assertTrue(result["reason"])
                            self.assertEqual(result["interpretations"], {})
                            self.assertNotIn("unitarizable", result)
                self.assertEqual((root / RECORD.FILE).read_bytes(), original)

    def test_native_failure_keeps_the_status_and_leaves_tracebacks_local(self):
        process = subprocess.CompletedProcess(["unused"], 1, b"", b"Stacktrace: local-source.jl")
        for braided in (False, True):
            with self.subTest(braided=braided), patch.object(MATH.julia_process,
                    "configured_julia_command", return_value=["unused"]), patch.object(
                    MATH.julia_process, "capture_process", return_value=process):
                result = MATH.qualify(c2(braided=braided), braided=braided)
                self.assertEqual(result["status"], "unresolved")
                self.assertEqual(result["physical"]["status"], "unresolved" if braided else "unsupported")
                self.assertIn("returncode=1", result["reason"])
                self.assertNotIn("local-source", json.dumps(result))

    def test_invalid_nf_input_is_rejected_before_execution(self):
        spec = c2(braided=False)
        spec["N"][0][3] = -1
        with patch.object(MATH.julia_process, "configured_julia_command") as command:
            with self.assertRaises(ValidationError):
                MATH.qualify(spec, braided=False)
        command.assert_not_called()

    def test_allowance_and_scope_are_not_guessed(self):
        for seconds in (0, -1, True, float("nan"), float("inf")):
            with self.subTest(seconds=seconds), self.assertRaises(ValueError):
                MATH.qualify(c2(), braided=True, seconds=seconds)
        with self.assertRaises(TypeError):
            MATH.qualify(c2(), braided="NFR")

    def test_metric_reuse_requires_a_positive_predicate_not_a_summary(self):
        for metric in (True, {}, {"unitarizable": True}, {"outcome": "PROVED"},
                       {"outcome": "DISPROVED", "data": {"compatible_unitarity": True}}):
            with self.subTest(metric=metric), self.assertRaises(ValueError):
                MATH.qualify(c2(), braided=True, metric_check=metric)

    def test_native_bad_output_remains_an_operational_nonresult(self):
        for braided in (False, True):
            incomplete = {"scope": "fixed_NF_and_given_braiding" if braided else "fixed_NF",
                          "status": "evaluated", "checks": {}, "interpretations": {k: {} for k in
                              ("state_sum", "bosonic_modular", "fermionic_anyon")}}
            for output in (b"not json", b'{"status":"evaluated"}', b'{"status":"PROVED"}',
                           json.dumps(incomplete).encode()):
                with self.subTest(braided=braided, output=output), patch.object(MATH.julia_process,
                        "configured_julia_command", return_value=["unused"]), patch.object(
                        MATH.julia_process, "capture_process", return_value=subprocess.CompletedProcess(
                            ["unused"], 0, output, b"")):
                    result = MATH.qualify(c2(braided=braided), braided=braided)
                    self.assertEqual(result["status"], "unresolved")
                    self.assertEqual(result["interpretations"], {})
                    self.assertEqual(result["physical"]["status"], "unresolved" if braided else "unsupported")

    def test_unfinished_modular_check_has_its_own_reason(self):
        result = dict(scope="fixed_NF_and_given_braiding", status="evaluated",
            unitarizable=dict(value=True, reason="pointed"), spherical=dict(value=True, reason="positive"),
            checks={}, interpretations=dict(
                state_sum=dict(status="PROVED", subject="Drinfeld_center_of_input", reason="spherical"),
                bosonic_modular=dict(status="UNRESOLVED", subject="given_braiding",
                                     reason="Verlinde checks unfinished"),
                fermionic_anyon=dict(status="DISPROVED", subject="given_braiding", reason="trivial centre")))
        with patch.object(MATH.julia_process, "configured_julia_command", return_value=["unused"]), patch.object(
                MATH.julia_process, "capture_process", return_value=subprocess.CompletedProcess(
                    ["unused"], 0, json.dumps(result).encode(), b"")):
            report = MATH.qualify(semion(), braided=True)
        self.assertEqual(report["physical"], {"status":"unresolved","reason":"Verlinde checks unfinished"})

    def test_original_reader_owns_proof_and_scope(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(c2(braided=False), braided=False), root / RECORD.FILE)
            original = category.read(root, include_construction=False)
            before = {p.name: p.read_bytes() for p in root.iterdir() if p.is_file()}
            with patch.object(MATH, "qualify", return_value={"status":"unresolved",
                    "interpretations":{}}) as mathematics:
                result = tqft.qualify(root)
            self.assertFalse(mathematics.call_args.kwargs["braided"])
            self.assertIsNone(mathematics.call_args.kwargs["seconds"])
            self.assertEqual(result["retained_result_reference"], original["result_reference"])
            self.assertEqual(result["complete_presentation_reference"], original["complete_presentation_reference"])
            self.assertEqual(before, {p.name:p.read_bytes() for p in root.iterdir() if p.is_file()})

    def test_no_qualification_of_an_unverified_or_rejected_proposal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            invalid = c2()
            invalid["F"]["x|x|x|x|1|1"] = {"rat":[0,1]}
            RECORD.retain(check(invalid),root/RECORD.FILE)
            with patch.object(MATH, "qualify", side_effect=AssertionError("must read proof first")):
                with self.assertRaises(ValueError):
                    tqft.qualify(root)


@unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                     "native runtime not configured")
class NativeQualificationTest(unittest.TestCase):
    def test_nf_input_limit_survives_real_deadline_and_cold_cli(self):
        for braided, spec in ((False, c2(braided=False)), (True, semion())):
            with self.subTest(braided=braided), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                RECORD.retain(check(spec, braided=braided), root / RECORD.FILE)
                original = (root / RECORD.FILE).read_bytes()
                normal = tqft.qualify(root, seconds=180)
                self.assertEqual(normal["status"], "evaluated", normal)
                self.assertEqual(normal["physical"]["status"], "interpreted" if braided else "unsupported")
                self.assertEqual(normal["interpretations"]["state_sum"]["status"], "PROVED")
                reports = [MATH.qualify(spec, braided=braided, seconds=1e-6),
                           tqft.qualify(root, seconds=1e-6)]
                completed = subprocess.run([sys.executable, "-B", "-m", "autotqft.evidence.tqft",
                    str(root), "--seconds", "0.000001"], capture_output=True, timeout=30)
                self.assertEqual(completed.returncode, 2, completed.stderr[-4000:])
                reports.append(json.loads(completed.stdout))
                for report in reports:
                    self.assertEqual(report["status"], "unresolved", report)
                    self.assertEqual(report["interpretations"], {})
                    self.assertEqual(report["physical"]["status"], "unresolved" if braided else "unsupported")
                    self.assertNotIn("unitarizable", report)
                if not braided:
                    self.assertTrue(all(report["physical"] == normal["physical"] for report in reports))
                self.assertEqual((root / RECORD.FILE).read_bytes(), original)

    def test_original_positive_metric_is_reused_without_native_metric_replay(self):
        spec = json.loads((Path(__file__).resolve().parents[2] /
                           "fixtures/mult_control_a4.spec.json").read_bytes())
        gram = {"|".join((a,b,c)): [[{"rat": [
            (1 if spec["unit"] in (a,b) or c != "3" else 3) * int(i == j), 1]}
            for j in range(n)] for i in range(n)] for a,b,c,n in spec["N"] if n}
        self.assertEqual(len(gram["3|3|3"]), 2)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(spec),root/RECORD.FILE)
            default = tqft.qualify(root,seconds=180)
            self.assertTrue(default["unitarizable"]["value"],default)
            self.assertEqual(default["checks"]["diagonal_metric"]["outcome"], "PROVED")
            self.assertEqual(default["physical"]["status"], "inapplicable")
            self._check_native_classification(spec, root, default)
            properties = PROPERTIES.assess(root,gram=gram,seconds=180)
            self.assertEqual(properties.document["checks"]["metric"]["outcome"],"PROVED")
            PROPERTIES.retain(properties,root/"properties.json")
            before = {p.name:p.read_bytes() for p in root.iterdir() if p.is_file()}
            events = []
            with patch.object(category,"read",wraps=category.read) as reader:
                result = tqft.qualify(root,properties=properties,seconds=180,progress=events.append)
                self.assertEqual(reader.call_count,1)
            self.assertEqual(result["status"],"evaluated",result)
            self.assertIs(result["unitarizable"]["value"],True)
            self.assertEqual(result["physical"], default["physical"])
            self.assertEqual(result["metric_property_reference"],properties.reference)
            self.assertTrue(result["checks"]["metric_reused"])
            self.assertNotIn("identity_metric",result["checks"])
            self.assertEqual(result["interpretations"]["state_sum"]["status"],"PROVED")
            self.assertIs(result["interpretations"]["state_sum"]["unitary"],True)
            self.assertEqual(result["interpretations"]["bosonic_modular"]["status"],"DISPROVED")
            self.assertTrue(any(e["phase"] == "PIVOTAL_OPERATORS" for e in events))
            forbidden = {"UNITARY_METRIC_POSITIVITY", "UNITARY_ASSOCIATOR_ISOMETRY", "UNITARY_BRAIDING_ISOMETRY"}
            self.assertFalse(any(e["phase"] in forbidden for e in events))
            completed = subprocess.run([sys.executable,"-m","autotqft.evidence.tqft",
                str(root),"--properties",str(root/"properties.json"),"--seconds","180"],
                capture_output=True,timeout=210)
            self.assertEqual(completed.returncode,0,completed.stderr[-4000:])
            self.assertEqual(json.loads(completed.stdout),result)
            self.assertEqual(before,{p.name:p.read_bytes() for p in root.iterdir() if p.is_file()})

    def test_metric_receiving_rejects_other_subjects_and_edited_views(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name,spec,braided in (("original",c2(),True),
                    ("other",semion(),True),("nf",c2(braided=False),False)):
                (root/name).mkdir()
                RECORD.retain(check(spec,braided=braided),root/name/RECORD.FILE)
            properties = PROPERTIES.assess(root/"original",gram=identity_gram(c2()),seconds=180)
            with patch.object(MATH,"qualify",side_effect=AssertionError("rejected evidence must not dispatch")):
                for name in ("other","nf"):
                    with self.subTest(name=name), self.assertRaisesRegex(ValueError,"different original category"):
                        tqft.qualify(root/name,properties=properties)
                with self.assertRaises(TypeError):
                    tqft.qualify(root/"original",properties=properties.document)
            edited = properties.document
            edited["witnesses"]["gram"] = {}
            with self.assertRaisesRegex(ValueError,"witnesses differ"):
                PROPERTIES.PropertyRecord.load(json.dumps({"document":edited,
                    "reference":properties.reference}).encode())

    def test_missing_or_failed_metric_is_optional_and_negative_twists_are_not_selected(self):
        spec = c2()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(spec),root/RECORD.FILE)
            for gram in (None,{}):
                properties = PROPERTIES.assess(root,gram=gram,seconds=180)
                with patch.object(MATH,"qualify",return_value={"status":"unresolved","interpretations":{}}) as mathematics:
                    result = tqft.qualify(root,properties=properties)
                self.assertIsNone(mathematics.call_args.kwargs["metric_check"])
                self.assertNotIn("metric_property_reference",result)
            properties = PROPERTIES.assess(root,gram=identity_gram(spec),
                twists={"1":{"rat":[1,1]},"x":{"rat":[-1,1]}},seconds=180)
            self.assertEqual(properties.document["checks"]["unitary_ribbon"]["outcome"],"DISPROVED")
            original = properties.raw
            result = tqft.qualify(root,properties=properties,seconds=180)
            self.assertEqual(result["status"],"evaluated",result)
            self.assertTrue(result["unitarizable"]["value"])
            self.assertEqual(result["checks"]["ribbon"]["twists"],
                             {"1":{"rat":[1,1]},"x":{"rat":[1,1]}})
            self.assertEqual(properties.raw,original)

    def test_rejected_metric_does_not_override_the_pointed_theorem(self):
        spec = semion()
        gram = identity_gram(spec)
        gram["x|x|1"] = [[{"rat":[-1,1]}]]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(spec), root / RECORD.FILE)
            properties = PROPERTIES.assess(root, gram=gram, seconds=180)
            result = tqft.qualify(root, properties=properties, seconds=180)
        self.assertEqual(result["supplied_metric"]["outcome"], "DISPROVED")
        self.assertEqual(result["supplied_metric"]["reference"], properties.reference)
        self.assertNotIn("metric_property_reference", result)
        self.assertEqual(result["checks"]["pointed_unitarity"]["outcome"], "PROVED")
        self.assertTrue(result["unitarizable"]["value"])
        self.assertEqual(result["physical"]["type"], "bosonic_unitary_modular")

    def test_fermionic_exchange_alone_does_not_make_a_local_fermion(self):
        from autotqft.realization.tqft_interpretation_test import presentation, semion_fermion_presentation

        # Both targets have four invertible simples. In three-fermion theory
        # all three nontrivial spins are -1 but none is transparent.
        cases = [(presentation("1011"), "bosonic_modular", 3),
                 (semion_fermion_presentation(), "fermionic_anyon", 1)]
        for spec, branch, minus_signs in cases:
            with self.subTest(branch=branch), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                RECORD.retain(check(spec), root / RECORD.FILE)
                report = tqft.qualify(root, seconds=180)
                self.assertEqual(report["physical"]["branch"], branch)
                twists = report["checks"]["ribbon"]["twists"]
                self.assertEqual(list(twists.values()).count({"rat": [-1, 1]}), minus_signs)
                centre = set(report["checks"]["transparent_simple_objects"])
                expected = {spec["unit"]} if branch == "bosonic_modular" else {"00","01"}
                self.assertEqual(centre, expected)

    def test_rank_six_nonselfdual_modular_product_has_encoding_independent_data(self):
        from autotqft.completion.deligne import product_spec
        from autotqft.realization.tqft_interpretation_test import (
            fibonacci_presentation, cyclic_sixth_root_presentation)

        left = fibonacci_presentation()
        self.assertEqual(left["R"]["tau|tau|1"]["root_index"],1)
        self.assertEqual(left["R"]["tau|tau|tau"]["root_index"],2)
        left["R"]["tau|tau|1"]["root_index"] = 2
        left["R"]["tau|tau|tau"]["root_index"] = 1
        scalar = product_spec(left,cyclic_sixth_root_presentation(n=3,k=2))
        matrix = deepcopy(scalar)
        matrix["indexing"] = "multiplicity@v2"
        matrix["F"] = {key+"|1|1|1|1":value for key,value in matrix["F"].items()}
        matrix["R"] = {key+"|1|1":value for key,value in matrix["R"].items()}
        results = []
        with tempfile.TemporaryDirectory() as temporary:
            for name,spec in (("scalar",scalar),("matrix",matrix)):
                root = Path(temporary)/name
                root.mkdir()
                RECORD.retain(check(spec),root/RECORD.FILE)
                before = {p.name:p.read_bytes() for p in root.iterdir() if p.is_file()}
                result = tqft.qualify(root,seconds=180)
                self.assertEqual(result["status"],"evaluated",result)
                self.assertTrue(result["unitarizable"]["value"])
                branch = result["interpretations"]["bosonic_modular"]
                self.assertEqual(branch["status"],"PROVED",branch)
                self.assertEqual(branch["data"]["chiral_central_charge_mod_8"],{"rat":[16,5]})
                self.assertEqual(branch["data"]["closed_surface_dimensions"],
                                 [{"rat":[n,1]} for n in (1,6,45,405)])
                self.assertEqual(len(branch["data"]["normalized_S"]),6)
                self.assertEqual(branch["data"]["topological_entanglement_entropy"]["gamma_nats"],
                                 {"log_base":"e","argument":branch["data"]["total_quantum_dimension"]})
                self.assertIsNone(branch["data"]["absolute_chiral_central_charge"])
                self.assertEqual(len(branch["data"]["topological_spins_mod_1"]),6)
                self.assertEqual(before,{p.name:p.read_bytes() for p in root.iterdir() if p.is_file()})
                results.append(result)
        self.assertNotEqual(results[0]["complete_presentation_reference"],results[1]["complete_presentation_reference"])
        self.assertEqual(results[0]["physical"]["type"], "bosonic_unitary_modular")
        for field in ("spherical","unitarizable","checks","interpretations","physical"):
            self.assertEqual(results[0][field],results[1][field],field)

    def test_nonpointed_fermionic_product_is_not_a_modular_or_spin_certificate(self):
        from autotqft.completion.deligne import product_spec
        from autotqft.realization.tqft_interpretation_test import fibonacci_presentation

        fermion = c2()
        fermion["R"]["x|x|1"] = {"rat":[-1,1]}
        spec = product_spec(fibonacci_presentation(),fermion)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(spec),root/RECORD.FILE)
            result = tqft.qualify(root,seconds=180)
            factor = root/"factor"; factor.mkdir()
            RECORD.retain(check(fibonacci_presentation()),factor/RECORD.FILE)
            reference = tqft.qualify(factor,seconds=180)
        self.assertEqual(result["status"],"evaluated",result)
        self.assertTrue(result["unitarizable"]["value"])
        self.assertEqual(result["interpretations"]["bosonic_modular"]["status"],"DISPROVED")
        branch = result["interpretations"]["fermionic_anyon"]
        self.assertEqual(branch["status"],"PROVED",branch)
        self.assertEqual(result["physical"]["type"], "fermionic_super_modular")
        self.assertEqual(len(branch["data"]["labels"]),4)
        self.assertEqual(len(branch["data"]["normalized_premodular_S"]),4)
        self.assertEqual(branch["data"]["spin_TQFT"],"not_selected")
        self.assertNotIn("closed_surface_dimensions",branch["data"])
        self.assertNotIn("chiral_central_charge_mod_8",branch["data"])
        reduced = branch["data"]["reduced"]
        self.assertEqual(len(reduced["representatives"]),2)
        self.assertEqual(reduced["checks"]["Verlinde_coefficients"],8)
        self.assertTrue(reduced["checks"]["S_unitarity"])
        self.assertEqual(branch["data"]["topological_entanglement_entropy"]["gamma_nats"]["argument"],
                         reduced["total_quantum_dimension"])
        # Independent modular factor, not agreement with a second copy of
        # the new orbit formula. Full product data remain unquotiented.
        modular = reference["interpretations"]["bosonic_modular"]["data"]
        self.assertEqual(reduced["normalized_S"],modular["normalized_S"])
        self.assertEqual(reduced["quantum_dimensions"],modular["quantum_dimensions"])
        self.assertEqual(reduced["total_quantum_dimension"],modular["total_quantum_dimension"])

    def test_pointed_orbits_agree_with_existing_independent_interpreter(self):
        from autotqft.realization.category_input import export_category_input
        from autotqft.realization.tqft_interpretation import interpret_category_input
        from autotqft.verification.tqft import FERMIONIC_POINTED_PROFILE
        from autotqft.realization.tqft_interpretation_test import cyclic_sixth_root_presentation

        spec = cyclic_sixth_root_presentation(n=6,k=1)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(spec),root/RECORD.FILE)
            before = (root/RECORD.FILE).read_bytes()
            old = interpret_category_input(export_category_input(root),profile=FERMIONIC_POINTED_PROFILE)
            result = tqft.qualify(root,seconds=180)
            self.assertEqual((root/RECORD.FILE).read_bytes(),before)
        self.assertEqual(old["status"],"interpreted",old)
        data = result["interpretations"]["fermionic_anyon"]["data"]
        self.assertEqual(data["fermion_pairs"],old["derived_data"]["fermion_pairs"])
        for key in ("representatives","duals","quantum_dimensions","total_quantum_dimension",
                    "normalized_S","twist_squares","vacuum_index"):
            self.assertEqual(data["reduced"][key],old["derived_data"]["reduced"][key],key)

    def test_nonunitary_input_does_not_force_a_fermion_compatible_ribbon_or_entropy(self):
        from autotqft.completion.deligne import product_spec
        from autotqft.realization.tqft_interpretation_test import fibonacci_presentation

        # The same exact Yang-Lee Galois control used by native qualification;
        # tensor sVec, then verify the whole new N/F/R before interpretation.
        nonunitary = fibonacci_presentation()
        for key,index in (("tau|tau|tau|tau|1|1",1),("tau|tau|tau|tau|tau|tau",2),
                          ("tau|tau|tau|tau|1|tau",3),("tau|tau|tau|tau|tau|1",3)):
            nonunitary["F"][key]["root_index"] = index
        for value in nonunitary["R"].values():
            value["root_index"] = 3
        fermion = c2()
        fermion["R"]["x|x|1"] = {"rat":[-1,1]}
        spec = product_spec(nonunitary,fermion)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(spec),root/RECORD.FILE)
            before = (root/RECORD.FILE).read_bytes()
            result = tqft.qualify(root,seconds=180)
            self.assertEqual((root/RECORD.FILE).read_bytes(),before)
            self._check_native_classification(spec, root, result)
        self.assertEqual(result["status"],"evaluated",result)
        self.assertEqual(result["physical"], dict(status="inapplicable",
                         reason=result["unitarizable"]["reason"]))
        self.assertIs(result["unitarizable"]["value"],False)
        branch = result["interpretations"]["fermionic_anyon"]
        # The existing F2 solver selects a spherical witness, not every
        # spherical structure. Here its local-fermion sign is incompatible.
        # This is unresolved, not nonexistence of a compatible alternative.
        self.assertEqual(branch["status"],"UNRESOLVED",branch)
        self.assertIs(branch["unitary"],False)
        self.assertIsNone(branch["data"])
        self.assertIn("other spherical structures were not excluded",branch["reason"])
        self.assertEqual(result["interpretations"]["state_sum"]["status"],"PROVED")
        self.assertNotIn("topological_entanglement_entropy",result["interpretations"]["state_sum"]["data"])

    def test_nonsplit_psu2_six_orbit_fusion_is_not_a_modular_category(self):
        from autotqft.completion.quantum_group import generate_a1
        from autotqft.completion.subcategory import restrict_spec
        from autotqft.backends.exact_algebraic import decode
        from sympy import sqrt

        # An independent construction of a non-split, nonpointed example.
        # Opaque labels and a noninitial vacuum must survive both encodings.
        scalar = restrict_spec(generate_a1(6),["0","2","4","6"],
            label_map={"0":" ","2":"tau","4":"\t","6":"f"})
        scalar["labels"] = ["f","tau"," ","\t"]
        matrix = deepcopy(scalar)
        matrix["indexing"] = "multiplicity@v2"
        matrix["F"] = {k+"|1|1|1|1":v for k,v in matrix["F"].items()}
        matrix["R"] = {k+"|1|1":v for k,v in matrix["R"].items()}
        results = []
        with tempfile.TemporaryDirectory() as temporary:
            for name,spec in (("scalar",scalar),("matrix",matrix)):
                root = Path(temporary)/name
                root.mkdir()
                RECORD.retain(check(spec),root/RECORD.FILE)
                before = (root/RECORD.FILE).read_bytes()
                result = tqft.qualify(root,seconds=180)
                self.assertEqual(result["status"],"evaluated",result)
                branch = result["interpretations"]["fermionic_anyon"]
                self.assertEqual(branch["status"],"PROVED",branch)
                self.assertEqual(result["physical"]["type"], "fermionic_super_modular")
                self.assertTrue(branch["unitary"])
                data = branch["data"]
                self.assertEqual(data["labels"],spec["labels"])
                self.assertEqual(data["fermion_pairs"],[[" ","f"],["tau","\t"]])
                reduced = data["reduced"]
                self.assertEqual(reduced["representatives"],[" ","tau"])
                self.assertIn(["tau","tau","tau",2],reduced["N"])
                self.assertEqual(decode(reduced["quantum_dimensions"][1]),1+sqrt(2))
                self.assertEqual(reduced["twist_squares"],[{"rat":[1,1]},{"rat":[-1,1]}])
                self.assertEqual(reduced["topological_spins_mod_half"],[{"rat":[0,1]},{"rat":[1,4]}])
                self.assertEqual(data["spin_TQFT"],"not_selected")
                self.assertNotIn("closed_surface_dimensions",data)
                self.assertNotIn("chiral_central_charge_mod_8",data)
                self.assertEqual((root/RECORD.FILE).read_bytes(),before)
                results.append(data)
        self.assertEqual(results[0],results[1])

    def _check_native_classification(self, spec, root, report):
        """Replay the actual native payload through the direct and retained entries."""
        native = deepcopy(report)
        branch = native.pop("physical").get("branch")
        native.pop("retained_result_reference")
        native.pop("complete_presentation_reference")
        checks = native["checks"]
        if branch:
            data = native["interpretations"][branch]["data"]
            # Optional observables are not prerequisites for a bulk classification.
            data.pop("topological_entanglement_entropy", None)
            data.pop("reduced", None)
            cases = [(data, None), (data, "labels"), (data, "unit"), (checks, "pointed_unitarity"),
                     (checks["ribbon"], "twists"), (checks, "transparent_simple_objects"),
                     (checks["spherical"], "quantum_dimensions")]
            if branch == "fermionic_anyon":
                cases.append((data, "local_fermion"))
        elif native["unitarizable"]["value"] is False:
            cases = [(checks, "pseudo_unitary")]
        else:
            cases = [(checks, "transparent_simple_objects")]

        def responses(payload):
            process = subprocess.CompletedProcess(["unused"], 0, json.dumps(payload).encode(), b"")
            with patch.object(MATH.julia_process, "configured_julia_command", return_value=["unused"]), \
                    patch.object(MATH.julia_process, "capture_process", return_value=process):
                return MATH.qualify(spec, braided=True), tqft.qualify(root)

        def assert_unresolved(payload):
            for result in responses(payload):
                self.assertEqual(result["status"], "unresolved")
                self.assertEqual(result["physical"]["status"], "unresolved")
                self.assertTrue(result["physical"]["reason"])
                self.assertEqual(result["interpretations"], {})

        for result in responses(native):
            self.assertEqual(result["physical"], report["physical"])
        for obj, field in cases:
            with self.subTest(missing=field or "all branch data"), patch.dict(obj):
                if field is None:
                    obj.clear()
                else:
                    del obj[field]
                assert_unresolved(native)
        if "ribbon" in checks and native["unitarizable"]["value"]:
            unit_index = spec["labels"].index(spec["unit"])
            for source, field in (("ribbon", "twists"), ("spherical", "quantum_dimensions")):
                with self.subTest(malformed=field):
                    # Both copies agree, but neither is an exact scalar.
                    invalid = deepcopy(native)
                    invalid["checks"][source][field][spec["unit"]] = {"rat": []}
                    if branch:
                        values = invalid["interpretations"][branch]["data"][field]
                        values[unit_index] = {"rat": []}
                    assert_unresolved(invalid)
                    if branch:
                        invalid["checks"][source][field][spec["unit"]] = {"rat": [1, 1]}
                        values[unit_index] = {"rat": [True, 1]}
                        assert_unresolved(invalid)

    def test_full_public_proof_to_qualification_and_cold_cli(self):
        fermion = c2(label=" ")
        fermion["R"][" | |1"] = {"rat":[-1,1]}
        cases = (("semion",semion(),True,"PROVED","DISPROVED"),
                 ("svec",fermion,True,"DISPROVED","PROVED"),
                 ("fusion_only",c2(braided=False),False,"UNRESOLVED","UNRESOLVED"))
        with tempfile.TemporaryDirectory() as temporary:
            for name,spec,braided,bosonic,fermionic in cases:
                with self.subTest(name=name):
                    root = Path(temporary)/name
                    root.mkdir()
                    RECORD.retain(check(spec,braided=braided),root/RECORD.FILE)
                    before = {p.name:p.read_bytes() for p in root.iterdir() if p.is_file()}
                    # A cold public consumer, with no profile, twists or Gram
                    # argument. This is a scripted E2E, not a live-agent test.
                    completed = subprocess.run([sys.executable,"-m","autotqft.evidence.tqft",
                        str(root),"--seconds","180"],capture_output=True,timeout=210)
                    self.assertEqual(completed.returncode,0,completed.stderr[-4000:])
                    result = json.loads(completed.stdout)
                    self.assertEqual(result["status"],"evaluated",result)
                    self.assertTrue(result["unitarizable"]["value"])
                    branches = result["interpretations"]
                    self.assertEqual(branches["bosonic_modular"]["status"],bosonic)
                    if not braided:
                        self.assertEqual(result["physical"]["status"], "unsupported")
                    else:
                        self.assertEqual(result["physical"]["status"], "interpreted")
                        self.assertEqual(result["physical"]["branch"],
                                         "bosonic_modular" if name == "semion" else "fermionic_anyon")
                        self._check_native_classification(spec, root, result)
                    self.assertEqual(branches["fermionic_anyon"]["status"],fermionic)
                    self.assertEqual(branches["state_sum"]["subject"],"Drinfeld_center_of_input")
                    self.assertEqual(branches["state_sum"]["data"]["topological_entanglement_entropy"]["gamma_nats"],
                                     {"log_base":"e","argument":{"rat":[2,1]}})
                    if name == "semion":
                        from math import log
                        from autotqft.realization.comparison_program import finite_quantity_comparison

                        data = branches["bosonic_modular"]["data"]
                        self.assertEqual(data["topological_spins_mod_1"],[{"rat":[0,1]},{"rat":[1,4]}])
                        self.assertEqual(data["topological_entanglement_entropy"]["gamma_nats"]["argument"],
                                         data["total_quantum_dimension"])
                        # Exercise the unchanged actual receiving function;
                        # a scripted finite number is not a phase measurement.
                        observation = {"status":"computed","request":{"kind":"tee"},
                            "result":{"status":"computed","states":[{"state_index":0,
                                "gamma_estimate_nats":log(2)/2}]}}
                        comparison = finite_quantity_comparison("tee_gamma",result,observation,{},
                            qualification_branch="bosonic_modular")
                        self.assertEqual(comparison["status"],"compared")
                        self.assertAlmostEqual(comparison["states"][0]["difference_nats"],0)
                        self.assertEqual(comparison["physical_regime"],"not_established_by_this_comparison")
                    elif name == "svec":
                        data = branches["fermionic_anyon"]["data"]
                        self.assertEqual(data["fermion_pairs"],[["1"," "]])
                        self.assertEqual(data["topological_entanglement_entropy"]["gamma_nats"],
                                         {"log_base":"e","argument":{"rat":[1,1]}})
                    self.assertFalse(result["checks"]["coherence_reverified"])
                    self.assertEqual(before,{p.name:p.read_bytes() for p in root.iterdir() if p.is_file()})
                    observed = [json.loads(line) for line in completed.stderr.splitlines()]
                    self.assertTrue(any(e["phase"] == "PIVOTAL_OPERATORS" for e in observed))

    def test_nonorthonormal_pointed_gauge_is_intrinsically_unitarizable(self):
        spec,_ = gauged_c3()
        events = []
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(spec),root/RECORD.FILE)
            result = tqft.qualify(root,seconds=180,progress=events.append)
        self.assertEqual(result["status"],"evaluated",result)
        self.assertIs(result["unitarizable"]["value"],True)
        self.assertEqual(result["interpretations"]["state_sum"]["status"],"PROVED")
        self.assertEqual(result["interpretations"]["bosonic_modular"]["status"],"DISPROVED")
        self.assertEqual(len(result["checks"]["transparent_simple_objects"]),3)
        self.assertTrue(events)


if __name__ == "__main__":
    unittest.main()
