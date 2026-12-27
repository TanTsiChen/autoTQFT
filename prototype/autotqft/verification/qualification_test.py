"""Public complete-proof -> topological qualification -> cold CLI controls."""

from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import category, category_record as RECORD, category_properties as PROPERTIES, tqft
from autotqft.verification import qualification as MATH
from autotqft.verification.category_test import c2, check
from autotqft.verification.properties_test import semion, gauged_c3, identity_gram


class QualificationBoundaryTest(unittest.TestCase):
    def test_operation_failure_is_not_a_negative_mathematical_decision(self):
        for error in (OSError("runtime missing"), TimeoutError("allowance exhausted"),
                      RuntimeError("native failure")):
            with self.subTest(error=error), patch.object(MATH.julia_process,
                    "configured_julia_command", side_effect=error):
                result = MATH.qualify(c2(), braided=True)
            self.assertEqual(result["status"], "unresolved")
            self.assertEqual(result["interpretations"], {})
            self.assertNotIn("unitarizable", result)

    def test_allowance_and_scope_are_not_guessed(self):
        for seconds in (0, -1, True, float("nan"), float("inf")):
            with self.subTest(seconds=seconds), self.assertRaises(ValueError):
                MATH.qualify(c2(), braided=True, seconds=seconds)
        with self.assertRaises(TypeError):
            MATH.qualify(c2(), braided="NFR")

    def test_mathematical_entry_checks_the_original_spec_before_staging(self):
        import jsonschema
        with patch.object(MATH.julia_process, "staged_julia_inputs",
                          side_effect=AssertionError("invalid presentation reached Julia")):
            with self.assertRaises(jsonschema.ValidationError):
                MATH.qualify({**c2(), "F": {}}, braided=True)
            spec = c2()
            next(iter(spec["R"].values()))["rat"][0] = 1.0
            with self.assertRaises((ValueError, jsonschema.ValidationError)):
                MATH.qualify(spec, braided=True)

    def test_launch_and_output_failures_do_not_publish_machine_details(self):
        for failure in (OSError("local host /private/example"), RuntimeError("stack /private/example"),
                        subprocess.TimeoutExpired(["/private/example/julia"], 3)):
            with self.subTest(failure=failure), patch.object(MATH.julia_process,
                    "configured_julia_command", side_effect=failure):
                report = MATH.qualify(c2(), braided=True)
                self.assertEqual(report['status'], 'unresolved')
                self.assertNotIn('/private/', json.dumps(report))
        for line in (b'ERROR: LoadError: /private/example', b'Stacktrace:\n [1] @ /private/example'):
            with patch.object(MATH.julia_process, 'configured_julia_command', return_value=['unused']), \
                    patch.object(MATH.julia_process, 'capture_process',
                        return_value=subprocess.CompletedProcess(['unused'], -9, b'', line)):
                report = MATH.qualify(c2(), braided=True)
                self.assertIn('returncode=-9', report['reason'])
                self.assertNotIn('/private/', json.dumps(report))

    def test_metric_reuse_requires_a_positive_predicate_not_a_summary(self):
        for metric in (True, {}, {"unitarizable": True}, {"outcome": "PROVED"},
                       {"outcome": "DISPROVED", "data": {"compatible_unitarity": True}}):
            with self.subTest(metric=metric), self.assertRaises(ValueError):
                MATH.qualify(c2(), braided=True, metric_check=metric)

    def test_native_bad_output_remains_an_operational_nonresult(self):
        for output in (b"not json", b'{"status":"evaluated"}', b'{"status":"PROVED"}'):
            with self.subTest(output=output), patch.object(MATH.julia_process,
                    "configured_julia_command", return_value=["unused"]), patch.object(
                    MATH.julia_process, "capture_process", return_value=subprocess.CompletedProcess(
                        ["unused"], 0, output, b"")):
                result = MATH.qualify(c2(), braided=True)
            self.assertEqual(result["status"], "unresolved")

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
            with patch.object(MATH, "qualify", side_effect=AssertionError("NF does not specify braiding")):
                direct = tqft.interpret(root)
            self.assertEqual(direct["status"], "unsupported")
            self.assertIsNone(direct["derived_data"])
            self.assertEqual(before, {p.name:p.read_bytes() for p in root.iterdir() if p.is_file()})

    def test_direct_interpretation_does_not_substitute_a_center_or_guess_a_failed_decision(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(c2()), root/RECORD.FILE)
            report = {"scope":"fixed_NF_and_given_braiding", "status":"evaluated",
                      "unitarizable":{"value":True, "reason":"A positive metric"}, "reason":"Interrupted calculation", "interpretations":{
                "state_sum":{"status":"PROVED", "unitary":True, "data":{"bulk_total_quantum_dimension":2}},
                "bosonic_modular":{"status":"DISPROVED"}, "fermionic_anyon":{"status":"DISPROVED"}}}
            for raw, status in ((report, "inapplicable"), (dict(report, status="unresolved"), "unresolved")):
                raw = {**raw, "physical": MATH.physical_decision(raw)}
                with patch.object(MATH, "qualify", return_value=raw) as qualify:
                    result = tqft.interpret(root)
                qualify.assert_called_once()
                self.assertTrue(qualify.call_args.kwargs["braided"])
                self.assertEqual(result["status"], status)
                self.assertIsNone(result["derived_data"])
                self.assertNotIn("physical_scope", result)
                preview = tqft.numerical_predictions(raw)
                self.assertEqual(preview["status"], status)
                self.assertNotIn("normalized_S", preview)

    def test_no_qualification_of_an_unverified_or_rejected_proposal(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            invalid = c2()
            invalid["F"]["x|x|x|x|1|1"] = {"rat":[0,1]}
            RECORD.retain(check(invalid),root/RECORD.FILE)
            with patch.object(MATH, "qualify", side_effect=AssertionError("must read proof first")):
                with self.assertRaises(ValueError):
                    tqft.qualify(root)
                with self.assertRaises(ValueError):
                    tqft.interpret(root)

    def test_numerical_view_requires_unitarity_and_retains_the_exact_decision(self):
        value = {"rat": [1, 1]}
        data = {"labels": ["1"], "unit": "1", "checks": {"S_unitarity": True, "positive_dimensions": True},
                "transparent_simple_objects": ["1"],
                "normalized_S": [[value]], "twists": [value], "T_convention": "diag(twists)",
                "quantum_dimensions": [value], "total_quantum_dimension": value,
                "closed_surface_dimensions": [value, value],
                "topological_entanglement_entropy": {"gamma_nats": {"argument": value, "log_base": "e"}}}
        branch = {"subject": "given_braiding", "status": "PROVED", "unitary": None, "data": data}
        report = {"status": "evaluated", "scope": "fixed_NF_and_given_braiding",
                  "checks": {"ribbon": {"outcome": "PROVED"}, "pseudo_unitary": True,
                             "identity_metric": {"outcome": "PROVED"},
                             "transparent_simple_objects": ["1"]},
                  "unitarizable": {"value": True, "reason": "Positive metric arithmetic control."},
                  "interpretations": {"bosonic_modular": branch, "fermionic_anyon": {"status": "DISPROVED"}}}
        for metric, reason in ((None, "unresolved"), (False, "inapplicable")):
            report["unitarizable"]["value"] = metric
            report["physical"] = MATH.physical_decision(report)
            output = tqft.numerical_predictions(report)
            self.assertEqual(output["status"], reason)
            self.assertNotIn("normalized_S", output)
        report["unitarizable"]["value"] = True
        report["physical"] = MATH.physical_decision(report)
        with patch("autotqft.backends.exact_algebraic.decode", side_effect=OverflowError):
            failed = tqft.numerical_predictions(report)
        self.assertEqual(failed["status"], "unavailable")
        self.assertNotIn("normalized_S", failed)
        self.assertEqual(MATH.direct_interpretation(report)["status"], "interpreted")
        preview = tqft.numerical_predictions(report)
        self.assertEqual(preview["status"], "available")
        self.assertIn("dual(a)", preview["S_convention"])
        for absent in ("chiral_central_charge_mod_half", "topological_T_squared", "missing"):
            unavailable = tqft.numerical_predictions(report, field=absent)
            self.assertEqual(unavailable["status"], "unavailable")
            self.assertNotIn(absent, unavailable)
        for field, expected in preview.items():
            self.assertEqual(tqft.numerical_predictions(report, field=field)[field], expected)
        data["normalized_S"][0][0] = {"rat": [7, 19]}
        from autotqft.backends import exact_algebraic
        with patch.object(exact_algebraic, "decode", wraps=exact_algebraic.decode) as decode:
            entropy = tqft.numerical_predictions(report, field="topological_entanglement_entropy")
            decode.assert_called_once_with(value)
        self.assertEqual(entropy["topological_entanglement_entropy"]["gamma_nats"], 0.)
        self.assertNotIn("normalized_S", entropy)
        self.assertNotIn("topological_T", entropy)
        preview["labels"].clear()
        self.assertEqual(data["labels"], ["1"])

    def test_literal_order_is_shared_only_within_one_matrix_read(self):
        from autotqft.backends import exact_algebraic as alg
        literals = [{"coeffs": [1, 1, 1], "root_index": i, "root_order": alg.ROOT_ORDER} for i in (1, 2)]
        with patch.object(alg, "canonical_exact_roots", wraps=alg.canonical_exact_roots) as order:
            for count in (1, 2):
                decoder = alg.LiteralDecoder()
                low, high = map(decoder, literals)
                self.assertLess(complex(low).imag, 0)
                self.assertGreater(complex(high).imag, 0)
                self.assertEqual(order.call_count, count)
                with self.assertRaises(ValueError):
                    decoder({**literals[0], "root_index": 3})
        self.assertEqual([alg.serialize(v) for v in (low, high)], literals)


@unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                     "native runtime not configured")
class NativeQualificationTest(unittest.TestCase):
    def test_direct_pointed_theorem_survives_rejected_gram(self):
        spec = semion()
        gram = identity_gram(spec)
        gram['x|x|1'][0][0] = {'rat': [-1, 1]}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(spec, braided=True), root/RECORD.FILE)
            direct = tqft.interpret(root, gram=gram, seconds=180)
        self.assertEqual(direct['status'], 'interpreted')
        self.assertEqual(direct['checks']['supplied_metric']['outcome'], 'DISPROVED')
        self.assertIs(direct['unitarizable']['value'], True)
        self.assertIn('pointed', direct['unitarizable']['reason'])
        self.assertEqual(direct['supplied_witness']['gram'], gram)
        self.assertEqual(direct['physical_scope']['S'], tqft.numerical_predictions(direct)['S_convention'])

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
            self.assertIs(default["unitarizable"]["value"],True)
            self.assertEqual(default["checks"]["identity_metric"]["outcome"],"DISPROVED")
            self.assertEqual(default["checks"]["diagonal_metric"]["outcome"],"PROVED")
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
        for field in ("spherical","unitarizable","checks","interpretations"):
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
        self.assertEqual(modular["chiral_central_charge_mod_8"], {"rat":[14,5]})
        self.assertEqual(branch["data"]["chiral_central_charge_mod_half"], {"rat":[3,10]})
        self.assertEqual(branch["data"]["torus_ground_space"]["sectors"]["00"]["dimensions"]["total"], 2)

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
            rejected = identity_gram(spec)
            rejected[next(iter(rejected))] = [[{"rat": [-1, 1]}]]
            result = tqft.qualify(root,gram=rejected,seconds=180)
            self.assertEqual(result["checks"]["supplied_metric"]["outcome"], "DISPROVED")
            self.assertNotIn("identity_metric", result["checks"])
            self.assertEqual((root/RECORD.FILE).read_bytes(),before)
            for mode in ("--direct", "--numerical"):
                with patch.object(MATH, "qualify", return_value=result), redirect_stdout(StringIO()) as out:
                    self.assertEqual(tqft.main([str(root), mode]), 0)
                negative = json.loads(out.getvalue())
                self.assertEqual(negative["status"], "inapplicable")
                assessment = negative["mathematical_assessment"]
                self.assertIs(assessment["unitarizable"]["value"], False)
                self.assertEqual(assessment["branches"]["fermionic_anyon"]["status"], "UNRESOLVED")
        self.assertEqual(result["status"],"evaluated",result)
        self.assertIs(result["unitarizable"]["value"],False)
        direct = tqft.report_index(result)["direct"]
        self.assertEqual(direct["status"], "inapplicable")
        self.assertEqual(direct["reason"], result["unitarizable"]["reason"])
        self.assertNotIn("topological_entanglement_entropy", tqft.numerical_predictions(result))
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
                self.assertEqual(data["chiral_central_charge_mod_half"], {"rat":[1,4]})
                self.assertEqual(data["torus_ground_space"]["sectors"]["11"]["dimensions"], {"total":2})
                self.assertNotIn("closed_surface_dimensions",data)
                self.assertNotIn("chiral_central_charge_mod_8",data)
                self.assertEqual((root/RECORD.FILE).read_bytes(),before)
                results.append(data)
        self.assertEqual(results[0],results[1])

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
                    self.assertEqual(branches["fermionic_anyon"]["status"],fermionic)
                    self.assertEqual(branches["state_sum"]["subject"],"Drinfeld_center_of_input")
                    self.assertEqual(branches["state_sum"]["data"]["topological_entanglement_entropy"]["gamma_nats"],
                                     {"log_base":"e","argument":{"rat":[2,1]}})
                    original = deepcopy(result)
                    preview = tqft.numerical_predictions(result)
                    # Reuse the cold producer report to exercise both CLI views
                    # and the unsupported N/F path without rerunning the solver.
                    with patch.object(MATH, "qualify", return_value=result), redirect_stdout(StringIO()) as output:
                        code = tqft.main([str(root), "--numerical"])
                    self.assertEqual(code, 0 if braided else 2)
                    rendered = json.loads(output.getvalue())
                    for key in ("retained_result_reference", "complete_presentation_reference"):
                        self.assertEqual(rendered.pop(key), result[key])
                    self.assertEqual(rendered, preview)
                    self.assertEqual(result, original)
                    self.assertFalse(preview["floating_point_certified"])
                    if name == "semion":
                        from math import log
                        from autotqft.realization.comparison_program import finite_quantity_comparison
                        from autotqft.realization.observables import matrix_from_record

                        data = branches["bosonic_modular"]["data"]
                        self.assertEqual(preview["status"], "available")
                        self.assertEqual(preview["labels"], data["labels"])
                        self.assertEqual(preview["topological_spins_mod_1"], [0,0.25])
                        self.assertEqual(preview["chiral_central_charge_mod_8"], 1)
                        self.assertEqual(preview["closed_surface_ground_space"]["examples"][1]["dimension"], 2)
                        self.assertAlmostEqual(matrix_from_record(preview["normalized_S"])[1,1], -2**-0.5)
                        self.assertEqual(matrix_from_record(preview["topological_T"])[1,1], 1j)
                        self.assertAlmostEqual(preview["topological_entanglement_entropy"]["gamma_nats"], log(2)/2)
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
                        self.assertEqual(preview["status"], "available")
                        self.assertEqual(preview["topological_entanglement_entropy"]["gamma_nats"], 0)
                        self.assertEqual(preview["total_quantum_dimension"], 1)
                        self.assertEqual(preview["fermion_pairs"], [["1"," "]])
                        self.assertNotIn("topological_T", preview)
                        self.assertEqual(data["fermion_pairs"],[["1"," "]])
                        self.assertEqual(data["topological_entanglement_entropy"]["gamma_nats"],
                                         {"log_base":"e","argument":{"rat":[1,1]}})
                    else:
                        self.assertEqual(preview["status"], "unsupported")
                        self.assertNotIn("normalized_S", preview)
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
