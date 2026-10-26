"""Property supplements never narrow the independently verified FC/BFC path."""

from contextlib import redirect_stdout
from copy import deepcopy
from fractions import Fraction
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import category as CATEGORY, category_record as RECORD, category_properties as PRODUCT
from autotqft.evidence.category_contract import category_property_tags, category_property_summary
from autotqft.verification import properties as MATH
from autotqft.verification.category_test import c2, check, field_gauged_z3


def identity_gram(spec):
    return {"|".join((a,b,c)): [[{"rat": [int(i == j), 1]} for j in range(n)]
                                for i in range(n)] for a,b,c,n in spec["N"] if n}


def semion():
    spec = c2()
    spec["F"]["x|x|x|x|1|1"] = {"rat": [-1, 1]}
    spec["R"]["x|x|1"] = {"coeffs": [1,0,1], "root_order": "real_imag_lex_exact@v1", "root_index": 2}
    return spec


def gauged_c3():
    from autotqft.identity.independent_scalar_test import _braided
    def u(a,b):
        return 2 if (a,b) == (1,2) else 1
    def q(a,b):
        value = Fraction(a,b)
        return {"rat": [value.numerator, value.denominator]}
    spec = _braided(3,
        lambda a,b,c: q(u(a,b)*u((a+b)%3,c), u(b,c)*u(a,(b+c)%3)),
        lambda a,b: q(u(a,b), u(b,a)))
    gram = {"|".join((a,b,c)): [[q(1, u(int(a[1:]), int(b[1:]))**2)]]
            for a,b,c,n in spec["N"] if n}
    return spec, gram


class PropertyBoundaryTest(unittest.TestCase):
    def test_property_record_display_neither_expands_nor_interprets_evidence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(c2(braided=False), braided=False), root / RECORD.FILE)
            record = PRODUCT.assess(root)
            original = record.raw
            with patch.object(PRODUCT.JSON, "loads_source_json", side_effect=AssertionError("display decoded evidence")):
                shown = repr(record)
                self.assertLess(len(shown), 256)
                self.assertIn("PropertyRecord", shown)
                self.assertIn(str(len(original)), shown)
                self.assertEqual(str(record), shown)
                self.assertLess(len(repr({"supplement": record})), 300)
            self.assertEqual(record.raw, original)
            PRODUCT.retain(record, root / "properties.json")
            self.assertEqual(PRODUCT.read(root / "properties.json", root)["tags"], ["FC"])
            self.assertEqual((root / "properties.json").read_bytes(), original)

    def test_nf_without_witnesses_does_not_import_or_run_native_properties(self):
        with patch.object(MATH, "_native_structures", side_effect=AssertionError("not optional")):
            result = MATH.assess(c2(braided=False), braided=False)
        self.assertTrue(all(row["value"] is None for row in result["properties"].values()))
        self.assertEqual(category_property_tags(result["properties"], braided=False), ["FC"])

    def test_symmetric_center_is_not_category_failure(self):
        result = MATH.assess(c2(), braided=True)
        p = result["properties"]
        self.assertIs(p["symmetric"]["value"], True)
        self.assertIs(p["nondegenerate"]["value"], False)
        self.assertIs(p["modular"]["value"], False)
        self.assertIsNone(p["unitarizable"]["value"])
        self.assertEqual(category_property_tags(p, braided=True), ["FC", "BFC", "symmetric"])

    def test_nontrivial_transparent_fermion_is_not_inferred_from_twist(self):
        boson, fermion = c2(), c2()
        fermion["R"]["x|x|1"] = {"rat": [-1,1]}
        self.assertIs(MATH.assess(boson, braided=True)["properties"]["center_is_svec"]["value"], False)
        self.assertIs(MATH.assess(fermion, braided=True)["properties"]["center_is_svec"]["value"], True)

    def test_non_degenerate_braiding_alone_does_not_supply_ribbon_or_unitarity(self):
        result = MATH.assess(semion(), braided=True)
        self.assertIs(result["properties"]["nondegenerate"]["value"], True)
        self.assertIsNone(result["properties"]["modular"]["value"])
        self.assertIsNone(result["properties"]["unitary_modular"]["value"])
        self.assertEqual(category_property_tags(result["properties"], braided=True), ["FC", "BFC"])

    def test_dense_zero_rows_and_opaque_labels_preserve_the_properties(self):
        spec = c2()
        spec["R"]["x|x|1"] = {"rat": [-1,1]}
        expected = MATH.assess(spec, braided=True)["properties"]
        N = {(a,b,c): n for a,b,c,n in spec["N"]}
        rename = {"1": " ", "x": "\t"}
        spec["N"] = [[rename[a],rename[b],rename[c],N.get((a,b,c),0)]
                     for a in spec["labels"] for b in spec["labels"] for c in spec["labels"]]
        for table in ("F", "R"):
            spec[table] = {"|".join(rename[a] for a in key.split("|")): value
                           for key,value in spec[table].items()}
        spec["labels"] = [rename[a] for a in spec["labels"]]
        spec["unit"] = rename[spec["unit"]]
        self.assertEqual(MATH.assess(spec, braided=True)["properties"], expected)

    def test_native_timeout_preserves_independent_center(self):
        with patch.object(MATH, "_native_structures", side_effect=TimeoutError("bounded operation")):
            result = MATH.assess(c2(), braided=True, gram=identity_gram(c2()), seconds=1)
        self.assertIsNone(result["properties"]["unitarizable"]["value"])
        self.assertIs(result["properties"]["symmetric"]["value"], True)
        self.assertEqual(result["checks"]["structure_execution"]["outcome"], "UNRESOLVED")

    def test_failed_native_process_retains_diagnostics_without_category_rejection(self):
        from autotqft.backends import julia_process
        with patch.object(julia_process, "configured_julia_command", return_value=["unavailable-native"]), \
                patch.object(julia_process, "capture_process", return_value=subprocess.CompletedProcess(
                    ["unavailable-native"], 1, b"", b"native dependency unavailable\n")):
            result = MATH.assess(c2(), braided=True, gram=identity_gram(c2()))
        failure = result["checks"]["structure_execution"]
        self.assertEqual(failure["outcome"], "UNRESOLVED")
        self.assertEqual(failure["exit_code"], 1)
        self.assertEqual(failure["stderr_tail"], "native dependency unavailable\n")
        self.assertIsNone(result["properties"]["unitarizable"]["value"])
        self.assertIs(result["properties"]["symmetric"]["value"], True)

    def test_rejected_metric_is_not_negative_existential_evidence(self):
        with patch.object(MATH, "_native_structures", return_value={
                "metric": {"outcome": "DISPROVED", "reason": "bad witness", "data": None}}):
            result = MATH.assess(c2(), braided=True, gram={})
        self.assertIsNone(result["properties"]["unitarizable"]["value"])
        self.assertIs(result["properties"]["symmetric"]["value"], True)

    def test_cold_record_reuses_original_proof_without_new_algebra(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            record = check(c2())
            self.assertEqual(record.outcome, "PROVED")
            RECORD.retain(record, root/RECORD.FILE)
            original = (root/RECORD.FILE).read_bytes()
            assessment = PRODUCT.assess(root)
            output = root/"properties.json"
            PRODUCT.retain(assessment, output)
            with patch.object(MATH, "assess", side_effect=AssertionError("cold read computed")), \
                    patch("subprocess.Popen", side_effect=AssertionError("cold read started process")):
                received = PRODUCT.read(output, root)
                self.assertEqual({k:v for k,v in received["assessment"].items() if k != "properties"}, assessment.document)
                self.assertNotIn("properties", assessment.document)
                self.assertIn("BFC", received["tags"])
                self.assertEqual(CATEGORY.read(root)["record"].input_bytes, record.input_bytes)
            self.assertEqual((root/RECORD.FILE).read_bytes(), original)
            with self.assertRaises(ValueError):
                PRODUCT.retain(assessment, output)

    def test_changed_supplement_or_another_category_does_not_change_parent(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first, other = root/"first", root/"other"
            first.mkdir()
            other.mkdir()
            RECORD.retain(check(c2()), first/RECORD.FILE)
            negative = c2()
            negative["R"]["x|x|1"] = {"rat": [-1,1]}
            RECORD.retain(check(negative), other/RECORD.FILE)
            output = root/"properties.json"
            PRODUCT.retain(PRODUCT.assess(first), output)
            with self.assertRaisesRegex(ValueError, "different original"):
                PRODUCT.read(output, other)
            changed = json.loads(output.read_bytes())
            changed["document"]["witnesses"]["gram"] = {}
            output.write_text(json.dumps(changed))
            with self.assertRaisesRegex(ValueError, "retained bytes"):
                PRODUCT.read(output, first)
            self.assertEqual(CATEGORY.read(first)["record"].outcome, "PROVED")
            self.assertEqual(CATEGORY.read(other)["record"].outcome, "PROVED")

    def test_nf_summary_cannot_be_promoted_before_retention(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(c2(braided=False), braided=False), root/RECORD.FILE)
            result = PRODUCT.assess(root)
            PRODUCT.retain(result, root/"original.json")
            received = PRODUCT.read(root/"original.json", root)
            received["assessment"]["properties"]["unitarizable"]["value"] = True
            with self.assertRaisesRegex(TypeError, "original PropertyRecord"):
                PRODUCT.retain(received["assessment"], root/"false.json")
            self.assertFalse((root/"false.json").exists())
            # A fresh retained view of the same immutable result stays unknown.
            PRODUCT.retain(result, root/"second.json")
            self.assertEqual(PRODUCT.read(root/"second.json", root)["tags"], ["FC"])
            self.assertEqual((root/"original.json").read_bytes(), (root/"second.json").read_bytes())

    def test_cold_derivation_rejects_missing_or_conflicting_positive_premises(self):
        positive = {"outcome": "PROVED", "data": {"compatible_unitarity": True}}
        cases = [
            ({}, {"metric": positive}),
            ({"gram": {}}, {"metric": positive}),
            ({"twists": {a: {"rat": [1,1]} for a in c2()["labels"]}},
             {"unitary_ribbon": {"outcome": "PROVED", "data": {"unitary_ribbon_compatibility": True}}}),
            ({}, {"central_exchange": {"outcome": "PROVED", "object": "x", "exchange": {"rat": [-1,1]}}}),
            ({}, {"structure_execution": {"outcome": "PROVED"}}),
        ]
        for witnesses, checks in cases:
            with self.subTest(checks=checks), self.assertRaises(ValueError):
                category_property_summary(c2(), braided=True, witnesses=witnesses, checks=checks)

    def test_summary_is_not_a_stored_truth_even_with_a_new_envelope(self):
        from autotqft.evidence import exact_json as JSON, reference as REFERENCE
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(c2(braided=False), braided=False), root/RECORD.FILE)
            record = PRODUCT.assess(root)
            document = record.document
            document["properties"] = {"unitarizable": {"value": True}}
            envelope = {"document": document, "reference": REFERENCE.build(
                "category-properties", PRODUCT.SCHEMA, JSON.source_bytes(document))}
            with self.assertRaisesRegex(ValueError, "summaries are derived"):
                PRODUCT.PropertyRecord.load(JSON.source_bytes(envelope))

    def test_cli_unknown_properties_still_succeeds(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(c2(braided=False), braided=False), root/RECORD.FILE)
            output = root/"properties.json"
            with redirect_stdout(StringIO()) as stream:
                self.assertEqual(PRODUCT.main(["assess", str(root), str(output)]), 0)
            self.assertEqual(json.loads(stream.getvalue())["tags"], ["FC"])
            with redirect_stdout(StringIO()) as stream:
                self.assertEqual(PRODUCT.main(["read", str(root), str(output)]), 0)
            self.assertEqual(json.loads(stream.getvalue())["tags"], ["FC"])

    def test_cold_reader_has_no_verifier_import(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            RECORD.retain(check(c2()), root/RECORD.FILE)
            PRODUCT.retain(PRODUCT.assess(root), root/"properties.json")
            code = '''
import importlib.abc, sys
class NoVerification(importlib.abc.MetaPathFinder):
    def find_spec(self, name, *args):
        if name.startswith('autotqft.verification'):
            raise AssertionError(name)
sys.meta_path.insert(0, NoVerification())
from autotqft.evidence.category_properties import read
result = read(sys.argv[1], sys.argv[2])
assert result['tags'] == ['FC', 'BFC', 'symmetric']
'''
            completed = subprocess.run([sys.executable, "-B", "-c", code,
                str(root/"properties.json"), str(root)], capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)


@unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"), "native runtime not configured")
class NativePropertyTest(unittest.TestCase):
    def assess(self, spec, *, braided=True, gram=None, twists=None):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            record = check(spec, braided=braided)
            self.assertEqual(record.outcome, "PROVED", record.body["checks"])
            RECORD.retain(record, root/RECORD.FILE)
            original = (root/RECORD.FILE).read_bytes()
            result = PRODUCT.assess(root, gram=gram, twists=twists, seconds=90)
            PRODUCT.retain(result, root/"properties.json")
            received = PRODUCT.read(root/"properties.json", root)
            self.assertEqual({k:v for k,v in received["assessment"].items() if k != "properties"}, result.document)
            self.assertEqual((root/RECORD.FILE).read_bytes(), original)
            return received

    def test_nf_unitarity_needs_no_braiding_or_twists(self):
        spec = c2(braided=False)
        result = self.assess(spec, braided=False, gram=identity_gram(spec))
        self.assertEqual(result["tags"], ["FC", "UFC"], result)
        self.assertIsNone(result["assessment"]["properties"]["modular"]["value"])

    def test_nonunitary_yang_lee_parent_remains_a_complete_category(self):
        # Same Yang-Lee control as jl/refinement_checker_test.jl:
        # d=(1-sqrt(5))/2, F=[[1/d,sqrt(1/d)],[sqrt(1/d),-1/d]].
        def root(coeffs, index):
            return {"coeffs": coeffs, "root_order": "real_imag_lex_exact@v1", "root_index": index}
        spec = dict(schema="spec@v3", indexing="scalar@v1", labels=["1", "t"], unit="1",
            N=[["1","1","1",1], ["1","t","t",1], ["t","1","t",1],
               ["t","t","1",1], ["t","t","t",1]],
            F={"t|t|t|1|t|t": {"rat": [1,1]},
               "t|t|t|t|1|1": root([-1,1,1],1),
               "t|t|t|t|1|t": root([-1,0,1,0,1],3),
               "t|t|t|t|t|1": root([-1,0,1,0,1],3),
               "t|t|t|t|t|t": root([-1,-1,1],2)},
            R={}, unrecognised=[], multiplicity_free=True)
        result = self.assess(spec, braided=False, gram=identity_gram(spec))
        self.assertEqual(result["tags"], ["FC"], result)
        self.assertEqual(result["assessment"]["checks"]["metric"]["outcome"], "DISPROVED", result)
        # This rejected candidate metric is not itself a no-unitarization proof.
        self.assertIsNone(result["assessment"]["properties"]["unitarizable"]["value"])

    def test_semion_is_modular_with_matching_positive_structure(self):
        spec = semion()
        result = self.assess(spec, gram=identity_gram(spec),
            twists={"1": {"rat": [1,1]}, "x": spec["R"]["x|x|1"]})
        self.assertIn("UMTC", result["tags"], result)
        self.assertNotIn("symmetric", result["tags"])

    def test_svec_is_unitary_super_modular_not_umtc(self):
        spec = c2()
        spec["R"]["x|x|1"] = {"rat": [-1,1]}
        result = self.assess(spec, gram=identity_gram(spec),
            twists={"1": {"rat": [1,1]}, "x": {"rat": [-1,1]}})
        self.assertIn("unitary_super_modular", result["tags"], result)
        self.assertIn("UBFC", result["tags"])
        self.assertIs(result["assessment"]["properties"]["modular"]["value"], False)

    def test_negative_ribbon_child_does_not_refute_unitary_parent(self):
        spec = c2()
        result = self.assess(spec, gram=identity_gram(spec),
            twists={"1": {"rat": [1,1]}, "x": {"rat": [-1,1]}})
        p = result["assessment"]["properties"]
        self.assertIs(p["unitarizable"]["value"], True, result)
        self.assertIs(p["ribbon"]["value"], True)
        self.assertIs(p["unitary_ribbon"]["value"], False)
        self.assertIs(p["center_is_svec"]["value"], False)

    def test_nonorthonormal_gauge_has_compatible_metric(self):
        spec, gram = gauged_c3()
        twists = {a: {"rat": [1,1]} for a in spec["labels"]}
        result = self.assess(spec, gram=gram, twists=twists)
        self.assertIs(result["assessment"]["properties"]["unitary_ribbon"]["value"], True, result)
        rejected = self.assess(spec, gram=identity_gram(spec), twists=twists)
        self.assertIsNone(rejected["assessment"]["properties"]["unitarizable"]["value"])
        self.assertIs(rejected["assessment"]["properties"]["ribbon"]["value"], True)

    def test_bad_gram_does_not_block_independent_ribbon_check(self):
        spec = semion()
        result = self.assess(spec, gram={"1|1|1": [[{"rat": [1.0,1]}]]},
            twists={"1": {"rat": [1,1]}, "x": spec["R"]["x|x|1"]})
        p = result["assessment"]["properties"]
        self.assertIs(p["modular"]["value"], True, result)
        self.assertIsNone(p["unitarizable"]["value"])
        self.assertNotIn("UMTC", result["tags"])

    def test_bad_twists_do_not_erase_positive_metric(self):
        spec = c2()
        result = self.assess(spec, gram=identity_gram(spec), twists={"1": {"rat": [1,1]}})
        self.assertIn("UBFC", result["tags"], result)
        self.assertIsNone(result["assessment"]["properties"]["ribbon"]["value"])

    def test_coefficient_field_applies_to_the_supplied_witness(self):
        spec = field_gauged_z3()
        gram = {key: [[{"coordinates": [[1,1]]}]] for key in identity_gram(spec)}
        result = self.assess(spec, gram=gram,
            twists={a: {"coordinates": [[1,1]]} for a in spec["labels"]})
        self.assertIs(result["assessment"]["properties"]["unitary_ribbon"]["value"], True, result)

    def test_genuine_multiplicity_preserves_unitarity_and_symmetric_class(self):
        fixture = Path(__file__).resolve().parents[2]/"fixtures/mult_control_a4.spec.json"
        spec = json.loads(fixture.read_bytes())
        gram = {"|".join((a,b,c)): [[{"rat": [
            (1 if spec["unit"] in (a,b) or c != "3" else 3) * int(i == j), 1]}
            for j in range(n)] for i in range(n)] for a,b,c,n in spec["N"] if n}
        self.assertEqual(len(gram["3|3|3"]), 2)
        result = self.assess(spec, gram=gram, twists={a: {"rat": [1,1]} for a in spec["labels"]})
        p = result["assessment"]["properties"]
        self.assertIs(p["unitary_ribbon"]["value"], True, result)
        self.assertIs(p["symmetric"]["value"], True)
        self.assertIs(p["modular"]["value"], False)
        self.assertNotIn("UMTC", result["tags"])

    def test_original_checks_cannot_be_reassigned_to_another_witness_or_summary(self):
        from autotqft.evidence import exact_json as JSON
        cases = []
        sv = c2()
        sv["R"]["x|x|1"] = {"rat": [-1,1]}
        cases.append((sv, {"1": {"rat": [1,1]}, "x": {"rat": [-1,1]}}, "svec"))
        cases.append((c2(), {"1": {"rat": [1,1]}, "x": {"rat": [1,1]}}, "positive"))
        cases.append((c2(), {"1": {"rat": [1,1]}, "x": {"rat": [-1,1]}}, "negative"))
        cases.append((semion(), {"1": {"rat": [1,1]}, "x": semion()["R"]["x|x|1"]}, "semion"))
        with tempfile.TemporaryDirectory() as temporary:
            for spec, twists, name in cases:
                root = Path(temporary)/name
                root.mkdir()
                RECORD.retain(check(spec), root/RECORD.FILE)
                original_parent = (root/RECORD.FILE).read_bytes()
                gram = identity_gram(spec)
                original_witnesses = deepcopy({"gram": gram, "twists": twists})
                # Reentrant observer mutation cannot change the check's inputs.
                def mutate_caller(_):
                    gram.clear()
                    twists.clear()
                record = PRODUCT.assess(root, gram=gram, twists=twists, progress=mutate_caller, seconds=90)
                PRODUCT.retain(record, root/"original.json")
                original = PRODUCT.read(root/"original.json", root)
                self.assertEqual(original["assessment"]["witnesses"], original_witnesses)
                with patch("subprocess.Popen", side_effect=AssertionError("cold read computed")):
                    edited = deepcopy(original["assessment"])
                    for property_name in ("unitarizable", "nondegenerate", "modular", "unitary_ribbon", "unitary_modular"):
                        edited["properties"][property_name]["value"] = True
                    with self.assertRaises(TypeError):
                        PRODUCT.retain(edited, root/"promoted.json")
                    for witness, replacement in (("gram", {}), ("twists", {"1": {"rat": [1,1]}, "x": {"rat": [-1,1]}})):
                        document = record.document
                        document["witnesses"][witness] = replacement
                        with self.assertRaises(TypeError):
                            PRODUCT.retain(document, root/(witness+".json"))
                        if document != record.document:
                            envelope = {"document": document, "reference": record.reference}
                            with self.assertRaisesRegex(ValueError, "witnesses differ"):
                                PRODUCT.PropertyRecord.load(JSON.source_bytes(envelope))
                    PRODUCT.retain(record, root/"unchanged.json")
                    self.assertEqual(PRODUCT.read(root/"unchanged.json", root), original)
                p = original["assessment"]["properties"]
                if name == "svec":
                    self.assertFalse(p["unitary_modular"]["value"])
                elif name == "negative":
                    self.assertFalse(p["unitary_ribbon"]["value"])
                    self.assertEqual(original["assessment"]["checks"]["unitary_ribbon"]["outcome"], "DISPROVED")
                else:
                    self.assertTrue(p["unitary_ribbon"]["value"])
                self.assertEqual((root/RECORD.FILE).read_bytes(), original_parent)
                self.assertEqual((root/"original.json").read_bytes(), record.raw)


if __name__ == "__main__":
    unittest.main()
