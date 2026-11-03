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
            self.assertIsNone(default["unitarizable"]["value"],default)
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
        self.assertEqual(result["status"],"evaluated",result)
        self.assertTrue(result["unitarizable"]["value"])
        self.assertEqual(result["interpretations"]["bosonic_modular"]["status"],"DISPROVED")
        branch = result["interpretations"]["fermionic_anyon"]
        self.assertEqual(branch["status"],"PROVED",branch)
        self.assertEqual(len(branch["data"]["labels"]),4)
        self.assertEqual(len(branch["data"]["normalized_premodular_S"]),4)
        self.assertEqual(branch["data"]["spin_TQFT"],"not_selected")
        self.assertNotIn("closed_surface_dimensions",branch["data"])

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
