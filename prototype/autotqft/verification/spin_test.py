"""Original-proof controls for selected fermionic torus data, not phase tests."""

from copy import deepcopy
from itertools import product
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import category, category_record as RECORD, category_properties, tqft
from autotqft.verification import qualification as MATH
from autotqft.verification.category_test import c2, check
from autotqft.completion.subcategory import restrict_spec
from autotqft.realization.tqft_interpretation_test import (
    presentation, cyclic_four_presentation, ising_presentation, fibonacci_presentation,
    negative_indicator_presentation)


def matrix(spec):
    result = deepcopy(spec)
    if result["indexing"] == "scalar@v1":
        result["indexing"] = "multiplicity@v2"
        for table,width in (("F",4),("R",2)):
            result[table] = {key+"|1"*width:value for key,value in result[table].items()}
    return result


class SpinEmbeddingTest(unittest.TestCase):
    def setUp(self):
        self.extension = cyclic_four_presentation()
        self.parent = restrict_spec(self.extension,["0","2"],label_map={"0":" ","2":"\t"})
        self.embedding = {" ":"0","\t":"2"}

    def test_exact_coordinates_not_names_order_or_encoding_bind_the_embedding(self):
        parent = matrix(self.parent)
        parent["labels"].reverse()
        parent["cat"] = "unrelated descriptive wording"
        parent["N"].append([" "," ","\t",0])
        parent["R"][" |\t|\t|1|1"] = {"rat":[1,1]}
        parent["coefficient_field"] = {"coeffs":[1,0,1],"root_order":"real_imag_lex_exact@v1","root_index":2}
        for table in ("F","R"):
            for key,value in parent[table].items():
                if "rat" in value:
                    parent[table][key] = {"coordinates":[value["rat"],[0,1]]}
        self.assertEqual(MATH.check_spin_embedding(parent,self.extension,self.embedding),["2","0"])

    def test_bad_maps_missing_summands_and_changed_symbols_are_not_authenticated(self):
        for embedding in ({}, {" ":"0","\t":"0"}, {" ":"2","\t":"0"},
                          {" ":"0","\t":"missing"}, {" ":"0","\t":None}):
            with self.subTest(embedding=embedding), self.assertRaises(ValueError):
                MATH.check_spin_embedding(self.parent,self.extension,embedding)
        for key in ("N","F","R"):
            bad = deepcopy(self.parent)
            if key == "N":
                bad[key][-1][-1] += 1
            else:
                bad[key][next(iter(bad[key]))] = {"rat":[0,1]}
            with self.subTest(changed=key), self.assertRaises(ValueError):
                MATH.check_spin_embedding(bad,self.extension,self.embedding)
        with self.assertRaises(ValueError):
            MATH.check_spin_embedding(self.parent,self.extension,{" ":"0","\t":"1"})

    def test_unknown_gauge_is_not_silently_accepted_or_searched(self):
        extension = presentation("0010")
        # Same fusion ring does not mean the same embedded braided category.
        parent = c2()
        with patch("autotqft.identity.presentation_pair.compare_inputs",side_effect=AssertionError("no search")):
            with self.assertRaisesRegex(ValueError,"preserve R"):
                MATH.check_spin_embedding(parent,extension,{"1":extension["unit"],"x":"e12"})

    def test_selection_and_runtime_failures_keep_typed_nonresults(self):
        for fermion,labels in (("absent",["0","2"]),(2,["0","2"]),("2",["0","0"]),
                              ("2",["0",None]),("2",["absent"]),("2",[])):
            with self.subTest(fermion=fermion,labels=labels), self.assertRaises(ValueError):
                MATH.qualify_spin(self.extension,fermion=fermion,parent_labels=labels)
        with patch.object(MATH.julia_process,"configured_julia_command",side_effect=TimeoutError("expired")):
            for label in ("1", "2", "3"):
                result = MATH.qualify_spin(self.extension,fermion=label,parent_labels=["0","2"])
                self.assertEqual(result,{"status":"unresolved","scope":"selected_spin_torus",
                    "reason":"Julia qualification timed out.","data":None,"requested_fermion":label})
                index = tqft.report_index(result)["spin_torus"]
                self.assertEqual(index["fermion"], label)
                self.assertNotIn("observables", index)

    def test_public_entry_checks_original_proofs_and_association_before_dispatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            wrong = c2()
            invalid = c2()
            invalid["F"]["x|x|x|x|1|1"] = {"rat":[0,1]}
            fermionic = c2()
            fermionic["R"]["x|x|1"] = {"rat":[-1,1]}
            for name,spec,braided in (("nf",c2(braided=False),False),
                    ("wrong",wrong,True),("invalid",invalid,True),("parent",fermionic,True)):
                (root/name).mkdir()
                RECORD.retain(check(spec,braided=braided),root/name/RECORD.FILE)
            before = {str(p.relative_to(root)):p.read_bytes() for p in root.rglob("*") if p.is_file()}
            with patch.object(MATH,"qualify_spin",side_effect=AssertionError("must not dispatch")):
                for name in ("nf","wrong","invalid"):
                    with self.subTest(name=name), self.assertRaises(ValueError):
                        tqft.qualify_spin(root/"parent",root/name,fermion="x",embedding={"1":"1","x":"x"})
            self.assertEqual(before,{str(p.relative_to(root)):p.read_bytes() for p in root.rglob("*") if p.is_file()})


@unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                     "native runtime not configured")
class NativeSpinTest(unittest.TestCase):
    def receive(self,extension,fermion,labels,*,alter_parent=None,gram=None,candidate=None,seconds=180):
        parent = restrict_spec(extension,labels)
        embedding = {a:a for a in parent["labels"]}
        if alter_parent is not None:
            parent,embedding = alter_parent(parent,embedding)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name,spec in (("parent",parent),("extension",extension)):
                (root/name).mkdir()
                result = check(spec)
                self.assertEqual(result.outcome,"PROVED",result.checks)
                RECORD.retain(result,root/name/RECORD.FILE)
            properties = None if gram is None else category_properties.assess(root/"extension",gram=gram,seconds=180)
            before = {str(p.relative_to(root)):p.read_bytes() for p in root.rglob("*") if p.is_file()}
            events = []
            with patch.object(category,"read",wraps=category.read) as reader, patch(
                    "autotqft.completion.subcategory.restrict_spec",side_effect=AssertionError("receiving does not construct")), patch(
                    "autotqft.identity.presentation_pair.compare_inputs",side_effect=AssertionError("receiving does not search")):
                result = tqft.qualify_spin(root/"parent",root/"extension",fermion=fermion,
                    embedding=embedding,extension_properties=properties,extension_gram=candidate,
                    seconds=seconds,progress=events.append)
                self.assertEqual(reader.call_count,2)
            self.assertEqual(result["status"],"evaluated",result)
            self.assertEqual(result["scope"],"selected_spin_torus")
            self.assertEqual(result["requested_fermion"], fermion)
            self.assertEqual(result["data"]["fermion"], fermion)
            decision = result["extension_unitarizable"]
            self.assertIs(decision["value"], True)
            self.assertEqual(result["extension_modular_status"], "PROVED")
            self.assertEqual(tqft.report_index(result)["spin_torus"]["extension_unitarizable"], decision)
            if candidate is not None:
                self.assertEqual(result["extension_metric"]["outcome"], "DISPROVED")
                self.assertEqual(result["supplied_extension_gram"], candidate)
                self.assertIn("pointed", decision["reason"])
            if gram is not None:
                self.assertTrue(result["extension_checks"]["metric_reused"])
            self.assertEqual(result["embedding"],embedding)
            if result["data"]["fermion"] == "e12":
                from contextlib import redirect_stdout
                from io import StringIO
                with patch.object(tqft, "qualify_spin", return_value=result) as native, \
                        patch("autotqft.evidence.files.read_regular", return_value=json.dumps(
                            {"fermion": fermion, "embedding": embedding}).encode()), redirect_stdout(StringIO()) as out:
                    code = tqft.main([str(root/"parent"), "--spin-extension", str(root/"extension"),
                                      "--spin-selection", "selection.json", "--numerical"])
                self.assertEqual(code, 0)
                self.assertEqual(native.call_args.kwargs["embedding"], embedding)
                cli = json.loads(out.getvalue())
                self.assertEqual(cli["extension_result_reference"], result["extension_result_reference"])
                self.assertEqual(cli["requested_fermion"], fermion)
            self.assertNotEqual(result["retained_result_reference"],result["extension_result_reference"])
            self.assertEqual(before,{str(p.relative_to(root)):p.read_bytes() for p in root.rglob("*") if p.is_file()})
            self.assertTrue(any(e["phase"] == "SPIN_TORUS_MAPS" and e.get("state") == "RETURNED" for e in events),events)
            if result["data"]["fixed_vortices"]:
                self.assertTrue(any(e["phase"] == "SPIN_PUNCTURED_MAPS" and e.get("state") == "RETURNED" for e in events),events)
            # The derived report is ordinary JSON; no original source is rewritten.
            self.assertEqual(json.loads(json.dumps(result)),result)
            view = tqft.numerical_predictions(result)
            self.assertEqual(view["status"], "available", view.get("reason"))
            self.assertEqual(view["fermion"], fermion)
            self.assertEqual(view["maps"]["T"]["00"]["target_sector"], "01")
            for s, sector in result["data"]["sectors"].items():
                self.assertEqual(view["torus_ground_space"]["sectors"][s]["dimensions"], sector["dimensions"])
                for op in ("S", "T"):
                    for parity in ("even", "odd"):
                        block = view["maps"][op][s][parity]
                        self.assertEqual(block["status"], result["data"]["maps"][op][s][parity]["status"])
                        if block["status"] == "PROVED":
                            self.assertEqual(len(block["matrix"]["real"]), sector["dimensions"][parity])
                        else:
                            self.assertIsNone(block["matrix"])
            with patch("autotqft.backends.exact_algebraic.LiteralDecoder.__call__",
                       side_effect=AssertionError("No matrix conversion for a parity query")):
                counts = tqft.numerical_predictions(result, field="torus_ground_space")
                self.assertEqual(counts["torus_ground_space"], view["torus_ground_space"])
            return result["data"]

    def test_toric_extension_gives_four_even_lines_and_sector_changing_T(self):
        from autotqft.verification.properties_test import identity_gram
        extension = presentation("0010")
        rejected = identity_gram(extension)
        rejected["e12|e12|" + extension["unit"]] = [[{"rat": [-1, 1]}]]
        data = self.receive(extension,"e12",[extension["unit"],"e12"],candidate=rejected)
        self.assertTrue(data["mapping_class_actions_complete"])
        for key,row in data["sectors"].items():
            self.assertEqual(row["dimensions"],{"even":1,"odd":0,"total":1})
            self.assertEqual(data["maps"]["S"][key]["even"]["matrix"],[[{"rat":[1,1]}]])
        self.assertEqual(data["maps"]["T"]["00"]["target_sector"],"01")
        self.assertEqual(data["maps"]["T"]["01"]["target_sector"],"00")
        self.assertEqual(data["maps"]["T"]["10"]["target_sector"],"10")
        self.assertEqual(data["chiral_central_charge_mod_8"],{"rat":[0,1]})
        self.assertEqual(data["topological_entanglement_entropy"]["gamma_nats"]["argument"],{"rat":[1,1]})
        self.assertIsNone(data["absolute_chiral_central_charge"])

    def test_nonselfdual_extension_with_opaque_reordered_matrix_parent(self):
        extension = cyclic_four_presentation()
        def relabel(parent,embedding):
            child = matrix(restrict_spec(parent,parent["labels"],label_map={"0":" ","2":"\t"}))
            child["labels"].reverse()
            return child,{" ":"0","\t":"2"}
        data = self.receive(extension,"2",["0","2"],alter_parent=relabel)
        self.assertEqual(data["vortex_pairs"],[["1","3"]])
        self.assertTrue(data["mapping_class_actions_complete"])
        self.assertEqual(data["chiral_central_charge_mod_8"],{"rat":[1,1]})
        self.assertEqual(data["maps"]["T"]["11"]["even"]["matrix"],[[extension["R"]["1|1|2"]]])
        self.assertEqual(data["sectors"]["11"]["dimensions"]["total"],1)

    def test_ising_odd_RR_state_is_not_dropped_or_given_the_zero_S_block(self):
        extension = ising_presentation()
        data = self.receive(extension,"psi",["1","psi"])
        self.assertEqual(data["fixed_vortices"],["sigma"])
        self.assertTrue(data["mapping_class_actions_complete"])
        self.assertEqual(data["sectors"]["11"]["dimensions"],{"even":0,"odd":1,"total":1})
        self.assertEqual(data["sectors"]["10"]["dimensions"],{"even":1,"odd":0,"total":1})
        self.assertEqual(data["maps"]["S"]["11"]["odd"]["status"],"PROVED")
        self.assertEqual(data["maps"]["S"]["11"]["odd"]["matrix"],[[
            {"coeffs":[1,0,0,0,1],"root_order":"real_imag_lex_exact@v1","root_index":3}]])
        self.assertTrue(all(data["maps"]["S"]["11"]["odd"]["checks"].values()))
        self.assertEqual(data["maps"]["S"]["11"]["even"]["matrix"],[])
        self.assertEqual(data["maps"]["T"]["11"]["odd"]["status"],"PROVED")
        self.assertEqual(len(data["maps"]["T"]["11"]["odd"]["matrix"]),1)
        self.assertEqual(data["chiral_central_charge_mod_8"],{"rat":[1,2]})

    def test_negative_indicator_and_reverse_chirality_fix_the_punctured_phase(self):
        from autotqft.backends.exact_algebraic import decode, serialize
        spec = negative_indicator_presentation()
        for reverse,root in ((False,1),(True,2)):
            current = deepcopy(spec)
            if reverse:
                current["R"] = {key:serialize(decode(value).conjugate()) for key,value in spec["R"].items()}
            data = self.receive(current,"psi",["1","psi"])
            self.assertTrue(data["mapping_class_actions_complete"])
            self.assertEqual(data["maps"]["S"]["11"]["odd"]["matrix"],[[
                {"coeffs":[1,0,0,0,1],"root_order":"real_imag_lex_exact@v1","root_index":root}]])

    def test_two_fixed_nonabelian_vortices_have_the_full_product_S(self):
        import sympy as S
        from autotqft.backends.exact_algebraic import serialize
        from autotqft.completion.deligne import product_spec
        a,b = ising_presentation(),fibonacci_presentation()
        extension = product_spec(a,b)
        pairs = dict(zip(product(a["labels"],b["labels"]),extension["labels"]))
        data = self.receive(extension,pairs["psi","1"],
            [pairs[x,y] for x in ("1","psi") for y in b["labels"]])
        phi = (1+S.sqrt(5))/2
        phase = (1-S.I)/S.sqrt(2)
        expected = [[serialize(phase*x/S.sqrt(1+phi**2)) for x in row]
                    for row in ((1,phi),(phi,-1))]
        self.assertTrue(data["mapping_class_actions_complete"])
        self.assertEqual(data["maps"]["S"]["11"]["odd"]["matrix"],expected)
        self.assertEqual(data["sectors"]["11"]["dimensions"],{"even":0,"odd":2,"total":2})

    def test_nonselfdual_fixed_vortices_and_nonorthonormal_fusion_gauge(self):
        import sympy as S
        from autotqft.backends import algebraic_products as PRODUCTS
        from autotqft.backends.exact_algebraic import serialize
        from autotqft.completion.deligne import product_spec
        a,b = ising_presentation(),cyclic_four_presentation()
        extension = matrix(product_spec(a,b))
        pairs = dict(zip(product(a["labels"],b["labels"]),extension["labels"]))
        f = pairs["psi","0"]
        parent = [pairs[x,y] for x in ("1","psi") for y in b["labels"]]
        original = self.receive(extension,f,parent)
        phase = (1-S.I)/S.sqrt(2)
        self.assertEqual(original["maps"]["S"]["11"]["odd"]["matrix"],
            [[serialize(phase*S.I**(-i*j)/2) for j in range(4)] for i in range(4)])
        fixed = [pairs["sigma",y] for y in b["labels"]]
        # Distinct complex, non-unit scalings of each puncture channel. The
        # remaining channels also change, so a wrong local F index cannot
        # accidentally pass by cancelling just the visible basis phases.
        scales = {label:(i+1)*S.I**i for i,label in enumerate(fixed)}
        def u(x,y,z):
            if extension["unit"] in (x,y):
                return S.Integer(1)
            return scales[y] if x == f and y in scales else S.Integer(2)
        gauged = deepcopy(extension)
        for table in ("F","R"):
            factors = []
            for key,value in extension[table].items():
                labels = key.split("|")
                if table == "F":
                    x,y,z,t,e,h = labels[:6]
                    factor = u(x,y,e)*u(e,z,t)/(u(y,z,h)*u(x,h,t))
                else:
                    x,y,z = labels[:3]
                    factor = u(x,y,z)/u(y,x,z)
                factors.append((value,serialize(factor)))
            gauged[table] = dict(zip(extension[table],PRODUCTS.multiply(factors)))
        gram = {"|".join((x,y,z)):[[serialize(1/(u(x,y,z)*S.conjugate(u(x,y,z))))]]
                for x,y,z,n in extension["N"] if n}
        changed = self.receive(gauged,f,parent,gram=gram)
        recovered = MATH.qualify_spin(gauged, fermion=f, parent_labels=parent, seconds=180)
        self.assertEqual(recovered["status"], "evaluated", recovered.get("reason"))
        metric = recovered["extension_checks"]["diagonal_metric"]
        self.assertEqual(metric["outcome"], "PROVED")
        self.assertEqual(set(metric["gram"]), set(gram))
        self.assertIn("diagonal_metric", recovered["extension_unitarizable"]["reason"])
        self.assertEqual(recovered["data"], changed)
        self.assertTrue(changed["mapping_class_actions_complete"])
        self.assertIn("Hom(b,f tensor b) splitting",changed["sector_basis_convention"])
        self.assertEqual(changed["fixed_vortices"],fixed)
        old = original["maps"]["S"]["11"]["odd"]["matrix"]
        expected = PRODUCTS.multiply((old[i][j],serialize(scales[y]/scales[x]))
            for i,x in enumerate(fixed) for j,y in enumerate(fixed))
        self.assertEqual(changed["maps"]["S"]["11"]["odd"]["matrix"],
                         [expected[4*i:4*i+4] for i in range(4)])
        for label,basis in zip(fixed,changed["sectors"]["11"]["odd_basis"]):
            self.assertEqual(basis["fusion_channel"],[f,label,label])

    def test_nonabelian_product_retains_two_state_sectors(self):
        from autotqft.completion.deligne import product_spec
        extension = product_spec(fibonacci_presentation(),presentation("0010"))
        # Product labels are explicit mathematical coordinates, not family dispatch.
        pairs = list(product(fibonacci_presentation()["labels"],presentation("0010")["labels"]))
        by_pair = dict(zip(pairs,extension["labels"]))
        fermion = by_pair[("1","e12")]
        labels = [by_pair[(a,b)] for a in ("1","tau") for b in ("0","e12")]
        data = self.receive(extension,fermion,labels)
        self.assertTrue(data["mapping_class_actions_complete"])
        self.assertTrue(all(row["dimensions"] == {"even":2,"odd":0,"total":2} for row in data["sectors"].values()))
        self.assertEqual(data["chiral_central_charge_mod_8"],{"rat":[14,5]})

    def test_wrong_fermion_or_incomplete_centralizer_is_not_an_accepted_refinement(self):
        extension = presentation("0010")
        for fermion,labels in (("0",["0","e12"]),("e1",["0","e1"]),("e12",["0"]),("e12",extension["labels"])):
            with self.subTest(fermion=fermion,labels=labels):
                result = MATH.qualify_spin(extension,fermion=fermion,parent_labels=labels,seconds=180)
                self.assertEqual(result["status"],"unresolved",result)
                self.assertIsNone(result["data"])
        result = MATH.qualify_spin(c2(),fermion="x",parent_labels=["1","x"],seconds=180)
        self.assertEqual(result["status"],"unresolved",result)
        self.assertEqual(result["requested_fermion"], "x")

    def test_nonsplit_parent_retains_both_even_and_odd_RR_states(self):
        from autotqft.completion.quantum_group import generate_a1

        data = self.receive(generate_a1(6),"6",["0","2","4","6"])
        self.assertEqual(data["vortex_pairs"],[["1","5"]])
        self.assertEqual(data["fixed_vortices"],["3"])
        for key in ("00","01","10"):
            self.assertEqual(data["sectors"][key]["dimensions"],{"even":2,"odd":0,"total":2})
        self.assertEqual(data["sectors"]["11"]["dimensions"],{"even":1,"odd":1,"total":2})
        self.assertEqual(len(data["maps"]["S"]["01"]["even"]["matrix"]),2)
        self.assertEqual(len(data["maps"]["S"]["11"]["even"]["matrix"]),1)
        self.assertTrue(data["mapping_class_actions_complete"])
        self.assertEqual(data["maps"]["S"]["11"]["odd"]["matrix"],[[
            {"coeffs":[1,0,0,0,1],"root_order":"real_imag_lex_exact@v1","root_index":3}]])
        self.assertEqual(len(data["maps"]["T"]["11"]["odd"]["matrix"]),1)
        self.assertEqual(data["chiral_central_charge_mod_8"],{"rat":[9,4]})


if __name__ == "__main__":
    unittest.main()
