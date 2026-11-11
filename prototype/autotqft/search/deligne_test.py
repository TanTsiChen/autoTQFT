"""Exact category structure and complete scalar Deligne/subcategory controls."""

from __future__ import annotations

from autotqft.identity import spine as FUSION

import unittest
import copy
import io
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch

from autotqft.search.pointed_quadratic import BICHARACTER as POINTED
from autotqft.completion import deligne as STACKED
from autotqft.search import subcategory as SUBCATEGORY
from autotqft.completion import subcategory as SUBCATEGORY_MATH
from autotqft.search.candidate import ParameterRejected
from autotqft.verification import scalar_spec as SPEC
from autotqft.verification import scalar as SCALAR
from autotqft.backends import algebraic_products as PRODUCTS
from autotqft.backends import julia_process as JULIA
from autotqft.evidence import exact_json as CI


def _v4(index):
    return POINTED.construct(POINTED.all_parameters()[index])["body"]["spec"]


def _z2(*, semion=False, label="x", unit="1"):
    return {"schema": "spec@v3", "indexing": "scalar@v1", "labels": [unit, label],
            "unit": unit, "ring": "Z2", "cat": "Z2-control",
            "N": [[unit, unit, unit, 1], [unit, label, label, 1],
                  [label, unit, label, 1], [label, label, unit, 1]],
            "F": {"|".join((label,) * 4 + (unit,) * 2): {"rat": [-1 if semion else 1, 1]}},
            "R": {"|".join((label, label, unit)): (
                {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2}
                if semion else {"rat": [1, 1]})},
            "unrecognised": [], "multiplicity_free": True}


class StackedScalarTest(unittest.TestCase):
    def test_construction_preserves_strings_without_identity_encoding(self):
        from autotqft.search.presented import BRAIDED
        from autotqft.verification import category
        method = {"method_id": "direct-control", "origin": "generated-method"}
        # Distinct exact simple names must not be Unicode-normalized or conflated.
        parent = _z2(label="e\u0301*", unit="é*")
        parent["cat"] = "cafe\u0301"
        for name in ("multiplicity_free", "unrecognised", "ring"):
            parent.pop(name)
        original = copy.deepcopy(parent)
        proposal = BRAIDED.build_parameter(method, {"note": "e\u0301"}, parent)
        child = SUBCATEGORY_MATH.restrict_spec(parent, parent["labels"])
        selected = SUBCATEGORY.BRAIDED.build_parameter("parent", parent, parent["labels"])
        self.assertEqual(selected["body"]["parent"]["spec"], parent)
        self.assertEqual(proposal["body"]["spec"], parent)
        SUBCATEGORY_MATH.check_restriction(parent, parent["labels"], child)
        product = STACKED.product_spec(parent, parent)
        self.assertEqual(len(set(product["labels"])), 4)
        self.assertEqual([json.loads(label) for label in product["labels"]],
                         [list(pair) for pair in itertools.product(parent["labels"], repeat=2)])
        self.assertEqual(category.verify(CI.source_bytes(product), braided=True).outcome, "PROVED")
        proposal["body"]["spec"]["N"][0][3] = 7
        child["N"][0][3] = 8
        selected["body"]["parent"]["spec"]["N"][0][3] = 9
        self.assertEqual(parent, original)

    def test_restriction_relation_compares_coordinates_not_storage_choices(self):
        import jsonschema
        from autotqft.evidence import category_contract as CONTRACT
        from autotqft.completion import representations as REP
        for parent in (_z2(), REP.alternating_four()):
            original = copy.deepcopy(parent)
            labels = parent["labels"]
            child = SUBCATEGORY_MATH.restrict_spec(parent, labels)
            for name in ("cat", "ring", "multiplicity_free", "unrecognised"):
                parent.pop(name, None)
                child.pop(name, None)
            child["N"].reverse()
            child["N"].append([labels[0], labels[0], labels[1], 0])
            scalar = parent["indexing"] == "scalar@v1"
            units = ({"F": {"1|x|x|1|x|1": {"rat": [1, 1]}},
                      "R": {"1|x|x": {"rat": [1, 1]}}} if scalar else
                     {"F": {"1|3|3|3|3|3|1|1|1|1": {"rat": [1, 1]},
                            "1|3|3|3|3|3|1|1|2|1": {"rat": [0, 1]}},
                      "R": {"1|3|3|1|1": {"rat": [1, 1]}}})
            for table, entries in units.items():
                child[table].update(entries)
            CONTRACT.validate_complete_spec_v3(child, braided=True)
            # Both directions allow optional explicit identities, but preserve
            # the exact nonunit coordinates and the ordered simple basis.
            SUBCATEGORY_MATH.check_restriction(parent, labels, child)
            SUBCATEGORY_MATH.check_restriction(child, labels, parent)
            self.assertTrue(CONTRACT.same_fusion_coordinates(parent, child))
            for table, entries in units.items():
                for key, value in entries.items():
                    wrong = copy.deepcopy(child)
                    wrong[table][key] = {"rat": [1 - value["rat"][0], 1]}
                    with self.assertRaises(jsonschema.ValidationError):
                        SUBCATEGORY_MATH.check_restriction(parent, labels, wrong)
                    with self.assertRaises(STACKED.DeligneProductRejected):
                        STACKED.product_spec(wrong, _z2())
                wrong = copy.deepcopy(child)
                key = next(iter(original[table]))
                wrong[table][key] = {"rat": [7, 1]}
                with self.assertRaises(ValueError):
                    SUBCATEGORY_MATH.check_restriction(parent, labels, wrong)
            duplicate = copy.deepcopy(child)
            duplicate["N"].append(duplicate["N"][-1])
            with self.assertRaises(ValueError):
                SUBCATEGORY_MATH.check_restriction(parent, labels, duplicate)
            suffix = "" if scalar else "|1|1"
            malformed_keys = ["1|absent|absent" + suffix, "1|1|" + labels[1] + suffix,
                              "1|1|1|extra" if scalar else "1|1|1|2|2"]
            if not scalar:
                malformed_keys.append("1|1|1|01|01")
            for key in malformed_keys:
                malformed = copy.deepcopy(child)
                malformed["R"][key] = {"rat": [1, 1]}
                with self.assertRaises(jsonschema.ValidationError):
                    SUBCATEGORY_MATH.check_restriction(parent, labels, malformed)

    def test_explicit_units_do_not_narrow_complete_consumers(self):
        import jsonschema
        from autotqft.evidence import category_contract as CONTRACT

        for indexing in ("scalar@v1", "multiplicity@v2"):
            implicit = _z2(semion=True)
            implicit["indexing"] = indexing
            suffix = {"F": "|1|1|1|1", "R": "|1|1"} if indexing == "multiplicity@v2" else {"F": "", "R": ""}
            for table in suffix:
                implicit[table] = {key + suffix[table]: value for key, value in implicit[table].items()}
            explicit = copy.deepcopy(implicit)
            explicit["F"]["1|x|x|1|x|1" + suffix["F"]] = {"rat": [1, 1]}
            explicit["R"]["1|x|x" + suffix["R"]] = {"rat": [1, 1]}
            original = copy.deepcopy(explicit)
            with self.subTest(indexing=indexing):
                CONTRACT.validate_complete_spec_v3(explicit, braided=True)
                self.assertEqual(FUSION.braiding_transparency(explicit), FUSION.braiding_transparency(implicit))
                self.assertEqual(STACKED.product_spec(explicit, explicit), STACKED.product_spec(implicit, implicit))
                child = SUBCATEGORY_MATH.restrict_spec(explicit, ["1", "x"])
                self.assertEqual(child["F"], explicit["F"])
                self.assertEqual(child["R"], explicit["R"])
                for table in ("F", "R"):
                    incomplete = copy.deepcopy(explicit)
                    incomplete[table].pop(next(iter(implicit[table])))
                    with self.assertRaises(jsonschema.ValidationError):
                        CONTRACT.validate_complete_spec_v3(incomplete, braided=True)
                with self.assertRaises(jsonschema.ValidationError):
                    CONTRACT.validate_complete_spec_v3(dict(explicit, R={"1|x|x" + suffix["R"]: {"rat": [1, 1]}}), braided=False)
                self.assertEqual(explicit, original)

    def test_grading_matches_complete_independent_low_rank_profiles(self):
        import based_ring_exact_structure_independent as INDEPENDENT
        cases = []
        root = Path(__file__).resolve().parents[3]
        for rank in range(1, 8):
            for ring in json.loads((root / "rings" / ("rings_rank%d.json" % rank)).read_bytes())["replay"]["rings"]:
                cases.append(dict(labels=[str(i) for i in range(1, rank+1)], unit="1", N=ring["N"]))
        self.assertEqual(len(cases), 115)
        from autotqft.completion import representations as REP
        cases.append(REP.alternating_four())  # genuine multiplicity two
        permutations = list(itertools.permutations(range(3)))
        cases.append(dict(labels=[str(p) for p in permutations], unit=str((0, 1, 2)),
            N=[[str(p), str(q), str(tuple(p[q[i]] for i in range(3))), 1]
               for p in permutations for q in permutations]))
        for spec in cases:
            original = copy.deepcopy(spec)
            tensor = dict(rank=len(spec["labels"]), labels=spec["labels"], unit_label=spec["unit"],
                          coefficients=spec["N"], zero_coefficients_implicit=True)
            expected = INDEPENDENT.reconstruct(tensor)
            with patch.object(FUSION, "fusion_subrings", side_effect=AssertionError("unrequested subring census")), \
                    patch.object(SPEC, "validate_complete", side_effect=AssertionError("N-only query inspected F/R")), \
                    patch("subprocess.Popen", side_effect=AssertionError("N-only query launched native work")):
                actual = FUSION.fusion_grading(dict(spec, F=None, R=None))
            self.assertEqual(actual["adjoint_simple_labels"], expected["adjoint_subring"])
            self.assertEqual(FUSION.full_fusion_subcategories(spec), expected["fusion_subrings"])
            streamed = list(FUSION.iter_full_fusion_subcategories(spec))
            self.assertEqual({tuple(row) for row in streamed}, {tuple(row) for row in expected["fusion_subrings"]})
            self.assertEqual(len(streamed), len(expected["fusion_subrings"]))
            self.assertEqual(streamed, sorted(streamed, key=lambda row: tuple(a in row for a in spec["labels"])))
            self.assertEqual(actual["universal_grading"], expected["universal_grading"])
            self.assertEqual(actual["universal_grading"]["components"][0]["basis_labels"], actual["adjoint_simple_labels"])
            self.assertIn("conditional", actual["scope"])
            self.assertEqual(spec, original)
        table = actual["universal_grading"]["multiplication_table"]
        self.assertTrue(any(table[i][j] != table[j][i] for i in range(6) for j in range(6)))

    def test_subcategory_pages_do_not_require_complete_census(self):
        # This N-only structural query is conditional on a proved parent; it
        # does not claim that the truncated fixture below is a complete category.
        labels = [str(i) for i in range(64)]
        parent = {"labels": labels, "unit": "0",
                  "N": [[str(a), str(b), str(a ^ b), 1] for a in range(64) for b in range(64)]}
        with patch.object(FUSION, "fusion_subrings", side_effect=AssertionError("eager census")), \
                patch.object(FUSION, "generated_subring", wraps=FUSION.generated_subring) as closure:
            page = SUBCATEGORY_MATH.subcategory_structure(parent, braided=False, limit=2)
        self.assertEqual(page["subcategories"], [
            {"simple_labels": ["0"], "rank": 1}, {"simple_labels": ["0", "63"], "rank": 2}])
        self.assertEqual(closure.call_count, 3)  # empty closure, second set, one lookahead
        self.assertIsNone(page["total_subcategory_count"])
        self.assertEqual(page["next_ordinal"], 3)
        self.assertFalse(page["complete_list"])
        self.assertEqual(page["enumeration_order"], "lectic_parent_basis")
        self.assertNotIn("braiding_transparency", page)
        small = _v4(0)
        whole = SUBCATEGORY_MATH.subcategory_structure(small)
        rows, start = [], 1
        while start is not None:
            part = SUBCATEGORY_MATH.subcategory_structure(small, start_ordinal=start, limit=2)
            rows.extend(part["subcategories"])
            start = part["next_ordinal"]
            self.assertEqual(part["total_subcategory_count"], None if start else len(whole["subcategories"]))
        self.assertEqual(rows, whole["subcategories"])
        self.assertTrue(whole["complete_list"])
        exhausted = SUBCATEGORY_MATH.subcategory_structure(small, start_ordinal=100, limit=2)
        self.assertEqual(exhausted["subcategories"], [])
        self.assertEqual(exhausted["total_subcategory_count"], len(rows))
        self.assertIsNone(exhausted["next_ordinal"])
        self.assertFalse(exhausted["complete_list"])
        for params in ({"start_ordinal": 0}, {"start_ordinal": True}, {"limit": 0}, {"limit": True}):
            with self.assertRaises(ValueError):
                SUBCATEGORY_MATH.subcategory_structure(small, **params)

    def test_grading_distinguishes_invertibles_and_keeps_whole_adjoint_children(self):
        from autotqft.completion import representations as REP
        from autotqft.search.braided_ty import V4 as TY
        parents = [REP.group_representation("dihedral", 3), REP.group_representation("dihedral", 6),
                   TY.construct(TY.all_parameters()[0])["body"]["spec"]]
        for parent, adjoint_rank, group_order, invertibles in zip(parents, (3, 3, 4), (1, 2, 2), (2, 4, 4)):
            view = FUSION.fusion_grading(parent)
            selected = view["adjoint_simple_labels"]
            self.assertEqual(len(selected), adjoint_rank)
            self.assertEqual(len(view["universal_grading"]["components"]), group_order)
            self.assertEqual(len(FUSION.invertible_fusion_group(parent)["simple_labels"]), invertibles)
            self.assertEqual(FUSION.fusion_grading(dict(parent, N=list(reversed(parent["N"])), F={}, R={})), view)
            child = SUBCATEGORY_MATH.restrict_spec(parent, selected)
            SPEC.validate_complete(child)
            for component in view["universal_grading"]["components"][1:]:
                with self.assertRaisesRegex(ValueError, "contain the parent unit"):
                    SUBCATEGORY_MATH.restrict_spec(parent, component["basis_labels"])
            reordered = dict(parent, labels=list(reversed(parent["labels"])))
            changed = FUSION.fusion_grading(reordered)
            self.assertEqual(changed["adjoint_simple_labels"], list(reversed(selected)))
            self.assertEqual(changed["universal_grading"]["components"][0]["degree"], "1")

    def test_grading_refuses_incomplete_unit_dual_and_product_data(self):
        parent = _v4(0)
        for rows in (parent["N"] + [parent["N"][0]], parent["N"][1:],
                     [row for row in parent["N"] if row[0] != row[1] or row[0] == parent["unit"]],
                     [row for row in parent["N"] if row[:2] != parent["labels"][1:3]]):
            with self.assertRaises(ValueError):
                FUSION.fusion_grading(dict(parent, N=rows))
        for n in (True, -1, 1.5, 2):
            with self.assertRaises(ValueError):
                FUSION.fusion_grading(dict(parent, N=[parent["N"][0][:3] + [n]] + parent["N"][1:]))

    def test_invertible_group_equals_independent_dense_fusion_action(self):
        from autotqft.completion import representations as REP
        from autotqft.search.braided_ty import V4 as TY
        subjects = [_z2(), _z2(semion=True), _v4(0),
                    REP.group_representation("dihedral", 3), REP.group_representation("dihedral", 6),
                    TY.construct(TY.all_parameters()[0])["body"]["spec"]]
        # An independent finite group law also exercises noncommutative N.
        permutations = list(itertools.permutations(range(3)))
        subjects.append(dict(labels=[str(p) for p in permutations], unit=str((0, 1, 2)),
            N=[[str(p), str(q), str(tuple(p[q[i]] for i in range(3))), 1]
               for p in permutations for q in permutations]))
        for spec in subjects:
            original = copy.deepcopy(spec)
            for labels in (spec["labels"], list(reversed(spec["labels"]))):
                view = FUSION.invertible_fusion_group(dict(spec, labels=labels))
                dense = [[[sum(n for x, y, z, n in spec["N"] if (x, y, z) == (a, b, c))
                           for c in labels] for b in labels] for a in labels]
                # Left multiplication by an invertible simple is a permutation
                # matrix. This oracle does not search for an inverse-to-unit row.
                expected = [a for a, matrix in zip(labels, dense)
                            if all(sum(row) == 1 for row in matrix) and
                            all(sum(col) == 1 for col in zip(*matrix))]
                self.assertEqual(view["simple_labels"], expected)
                expected_table = [[a, b, c] for a in expected for b in expected for c in labels
                                  if dense[labels.index(a)][labels.index(b)][labels.index(c)]]
                self.assertEqual(view["multiplication_table"], expected_table)
                self.assertEqual(view["inverses"], {
                    a: b for a, b, c in expected_table if c == spec["unit"]})
                self.assertEqual(view["abelian"], spec is not subjects[-1])
                self.assertIn("conditional", view["scope"])
                self.assertNotIn("F", view)
                self.assertNotIn("R", view)
                if "F" in spec:
                    child = SUBCATEGORY_MATH.restrict_spec(spec, expected)
                    SPEC.validate_complete(child)
            self.assertEqual(spec, original)
        self.assertEqual([len(FUSION.invertible_fusion_group(s)["simple_labels"])
                          for s in subjects], [2, 2, 4, 2, 4, 4, 6])
        # Same fusion group does not imply the same braiding or physical role.
        self.assertEqual(FUSION.invertible_fusion_group(_z2()),
                         FUSION.invertible_fusion_group(_z2(semion=True)))

    def test_invertible_group_rejects_invalid_tables_without_native_or_fr_work(self):
        parent = _z2()
        expected = FUSION.invertible_fusion_group(parent)
        with patch("subprocess.Popen", side_effect=AssertionError("N-only query launched native code")), \
                patch.object(SPEC, "validate_complete", side_effect=AssertionError("repeated full spec check")):
            self.assertEqual(FUSION.invertible_fusion_group(dict(parent, F=None, R=None)), expected)
            self.assertEqual(FUSION.invertible_fusion_group(dict(parent, N=parent["N"] + [["x", "x", "x", 0]])), expected)
            bad_rows = [parent["N"] + [parent["N"][0]], parent["N"][1:]]
            for value in (-1, True, 1.0, 2):
                bad_rows.append([["1", "1", "1", value]] + parent["N"][1:])
            for rows in bad_rows:
                with self.assertRaises(ValueError):
                    FUSION.invertible_fusion_group(dict(parent, N=rows))
            for labels in ([], ["1", "1"], ["1", False]):
                with self.assertRaises(ValueError):
                    FUSION.invertible_fusion_group(dict(parent, labels=labels))
            # Two-sided inverses alone do not prove a group on unverified N.
            labels = ["u", "a", "b"]
            loop = [["u", "a", "b"], ["a", "u", "a"], ["b", "a", "u"]]
            with self.assertRaisesRegex(ValueError, "not associative"):
                FUSION.invertible_fusion_group(dict(labels=labels, unit="u",
                    N=[[a, b, loop[i][j], 1] for i, a in enumerate(labels) for j, b in enumerate(labels)]))

    def test_transparency_has_complete_channels_and_exact_witnesses(self):
        from autotqft.completion import representations as REP
        from autotqft.search.braided_ty import V4 as TY
        from autotqft.search.pointed_quadratic import V4
        from autotqft.backends import exact_algebraic as EXACT
        import sympy
        subjects = [_z2(), _z2(semion=True),
                    *[POINTED.construct(p)["body"]["spec"] for p in POINTED.all_parameters()],
                    *[V4.construct(p)["body"]["spec"] for p in V4.all_parameters()],
                    REP.group_representation("dihedral", 3), REP.quantum_double(), TY.construct(TY.all_parameters()[0])["body"]["spec"]]
        for spec in subjects:
            before = CI.canonical_bytes(spec)
            result = FUSION.braiding_transparency(spec)
            # Independent exact SymPy arithmetic covers every ordered channel,
            # including unit channels; no shared unordered-support shortcut.
            decoded = {key: EXACT.decode(value) for key, value in spec["R"].items()}
            expected, channel_count = set(spec["labels"]), 0
            centralizers = {a: set(spec["labels"]) for a in spec["labels"]}
            for a, b, c, n in spec["N"]:
                if not n:
                    continue
                channel_count += 1
                value = sympy.simplify(decoded.get("|".join((a, b, c)), 1) *
                                       decoded.get("|".join((b, a, c)), 1))
                if value != 1:
                    expected.discard(a)
                    centralizers[a].discard(b)
            self.assertEqual(result["transparent_simple_objects"], [a for a in spec["labels"] if a in expected])
            self.assertEqual(result["nonzero_fusion_channel_count"], channel_count)
            self.assertEqual(result["centralizing_simple_objects"], {
                a: [b for b in spec["labels"] if b in centralizers[a]]
                for a in spec["labels"]})
            for a, witness in result["nontransparent_witnesses"].items():
                b, c = witness["partner"], witness["fusion_channel"]
                self.assertIn([a, b, c, 1], spec["N"])
                actual = decoded["|".join((a, b, c))] * decoded["|".join((b, a, c))]
                self.assertEqual(sympy.simplify(actual - EXACT.decode(witness["double_braiding"])), 0)
                self.assertNotEqual(witness["double_braiding"], {"rat": [1, 1]})
            self.assertEqual(CI.canonical_bytes(spec), before)
        self.assertEqual(FUSION.braiding_transparency(_z2())["transparent_simple_objects"], ["1", "x"])
        self.assertEqual(FUSION.braiding_transparency(_z2(semion=True))["transparent_simple_objects"], ["1"])
        # R = -1 is symmetric, not semionic: it squares to one. Transparency
        # alone therefore cannot identify a bosonic rather than fermionic sector.
        fermion = _z2()
        fermion["R"]["x|x|1"] = {"rat": [-1, 1]}
        self.assertEqual(FUSION.braiding_transparency(fermion)["transparent_simple_objects"], ["1", "x"])

    def test_full_subcategory_label_transport_preserves_all_coordinates(self):
        parent = _v4(1)
        before = copy.deepcopy(parent)
        for images in itertools.permutations(["unit-image", "a", "b", "c"]):
            mapping = dict(zip(parent["labels"], images, strict=True))
            child = SUBCATEGORY_MATH.restrict_spec(parent, parent["labels"], label_map=mapping)
            self.assertEqual(child["unit"], mapping[parent["unit"]])
            self.assertEqual(child["labels"], list(images))
            self.assertEqual(child["N"], [[mapping[a], mapping[b], mapping[c], n] for a, b, c, n in parent["N"]])
            for name in ("F", "R"):
                self.assertEqual(child[name], {"|".join(mapping[a] for a in key.split("|")): value
                                               for key, value in parent[name].items()})
            SPEC.validate_complete(child)
        self.assertEqual(parent, before)
        for mapping in ({}, {a: "same" for a in parent["labels"]},
                        {a: (None if a == parent["unit"] else a) for a in parent["labels"]}):
            with self.assertRaises(ValueError):
                SUBCATEGORY_MATH.restrict_spec(parent, parent["labels"], label_map=mapping)

    def test_complete_subcategory_selection_uses_one_ambient_monodromy(self):
        from autotqft.completion import representations as REP
        parents = [_v4(i) for i in range(len(POINTED.all_parameters()))]
        parents += [_z2(), _z2(semion=True),
                    STACKED.product_spec(_z2(semion=True), _z2(semion=True)), REP.quantum_double()]
        for parent in parents:
            with patch.object(PRODUCTS, "multiply", wraps=PRODUCTS.multiply) as products:
                view = SUBCATEGORY_MATH.subcategory_structure(parent)
            self.assertEqual(products.call_count, 1)
            expected = []
            for mask in range(1 << len(parent["labels"])):
                labels = [a for i, a in enumerate(parent["labels"]) if mask & (1 << i)]
                try:
                    child = SUBCATEGORY_MATH.restrict_spec(parent, labels)
                except ValueError:
                    continue
                expected.append((labels, FUSION.braiding_transparency(child)["transparent_simple_objects"]))
            expected.sort(key=lambda row: tuple(a in row[0] for a in parent["labels"]))
            self.assertEqual(view["total_subcategory_count"], len(expected))
            for row, (labels, center) in zip(view["subcategories"], expected, strict=True):
                self.assertEqual(row["simple_labels"], labels)
                self.assertEqual(row["transparent_simple_labels"], center)
                self.assertEqual(row["nondegenerate"], center == [parent["unit"]])
                SUBCATEGORY_MATH.restrict_spec(parent, row["centralizer_simple_labels"])
            changed = copy.deepcopy(parent)
            changed["labels"] = list(reversed(parent["labels"]))
            reordered = SUBCATEGORY_MATH.subcategory_structure(changed)
            def unordered(rows):
                return {frozenset(r["simple_labels"]): (frozenset(r["centralizer_simple_labels"]),
                        frozenset(r["transparent_simple_labels"]), r["nondegenerate"]) for r in rows}
            self.assertEqual(unordered(view["subcategories"]), unordered(reordered["subcategories"]))
            self.assertEqual(parent["labels"], list(reversed(changed["labels"])))
        # D(S3): two symmetric self-centralizing embeddings, not two asserted
        # category identities. The complete public/C6/identity receiving run
        # qualifies that separate claim; this control keeps the whole lattice.
        self.assertEqual(view["total_subcategory_count"], 8)
        self.assertEqual(view["ambient_transparent_simple_labels"], ["A"])
        self_centralizing = [row["simple_labels"] for row in view["subcategories"]
                            if row["simple_labels"] == row["centralizer_simple_labels"]]
        self.assertEqual({tuple(row) for row in self_centralizing}, {("A", "B", "C"), ("A", "B", "F")})
        dimensions = dict(zip(parent["labels"], (1, 1, 2, 3, 3, 2, 2, 2)))
        dimension = lambda labels: sum(dimensions[a] ** 2 for a in labels)
        for row in view["subcategories"]:
            self.assertEqual(dimension(row["simple_labels"]) * dimension(row["centralizer_simple_labels"]), 36)
        for labels in self_centralizing:
            child = SUBCATEGORY_MATH.restrict_spec(parent, labels)
            self.assertEqual(tuple(len(child[key]) for key in ("N", "F", "R")), (11, 24, 6))
            self.assertEqual(SCALAR.check_braided(SCALAR.selected_presentation(CI.canonical_bytes(child)))["outcome"], "PROVED")

    def test_centralizer_selection_is_not_ambient_transparency(self):
        parent = STACKED.product_spec(_z2(semion=True), _z2(semion=True))
        with patch.object(PRODUCTS, "multiply", wraps=PRODUCTS.multiply) as products:
            view = FUSION.braiding_transparency(parent)
        self.assertEqual(products.call_count, 1)
        self.assertEqual(view["transparent_simple_objects"], [parent["unit"]])
        factor = ["1*1", "x*1"]
        selected = set.intersection(*(set(view["centralizing_simple_objects"][a]) for a in factor))
        self.assertEqual(selected, {"1*1", "1*x"})
        child = SUBCATEGORY_MATH.restrict_spec(parent, list(reversed(sorted(selected))))
        self.assertEqual(child["labels"], ["1*1", "1*x"])
        self.assertEqual((len(child["N"]), len(child["F"]), len(child["R"])), (4, 1, 1))
        self.assertEqual(next(iter(child["F"].values())), {"rat": [-1, 1]})
        self.assertEqual(FUSION.braiding_transparency(child)["transparent_simple_objects"], [child["unit"]])
        # All closed subsets use the same relation: the result must remain
        # unit/dual/tensor closed, even for degenerate pointed parents.
        for parameter in POINTED.all_parameters():
            spec = POINTED.construct(parameter)["body"]["spec"]
            relation = FUSION.braiding_transparency(spec)["centralizing_simple_objects"]
            for mask in range(1 << len(spec["labels"])):
                subset = [a for i, a in enumerate(spec["labels"]) if mask & (1 << i)]
                try:
                    SUBCATEGORY_MATH.restrict_spec(spec, subset)
                except ValueError:
                    continue
                centralizer = set.intersection(*(set(relation[a]) for a in subset))
                SUBCATEGORY_MATH.restrict_spec(spec, sorted(centralizer))
        self.assertEqual(len(products.call_args.args[0]), view["evaluated_nonunit_channel_products"])

    def test_transparency_refuses_missing_coordinates_and_keeps_failures_nonterminal(self):
        parent = _z2(semion=True)
        incomplete = copy.deepcopy(parent)
        incomplete["R"].clear()
        with self.assertRaises(ValueError):
            FUSION.braiding_transparency(incomplete)
        with patch.object(PRODUCTS, "multiply", side_effect=ValueError("exact arithmetic unavailable")):
            with self.assertRaisesRegex(ValueError, "unavailable"):
                FUSION.braiding_transparency(parent)

    def test_matrix_transparency_honors_native_permission_for_unrecognized_fields(self):
        from autotqft.backends import scalar_alphabets
        parent=_z2(semion=True)
        expected=FUSION.braiding_transparency(parent)
        parent['indexing']='multiplicity@v2'
        parent['F']={k+'|1|1|1|1':v for k,v in parent['F'].items()}
        parent['R']={k+'|1|1':v for k,v in parent['R'].items()}
        with patch.object(scalar_alphabets,'scalar_field_values',return_value=None), \
                patch.object(PRODUCTS,'sum_products',return_value=[{'rat':[-1,1]}]) as sums:
            with self.assertRaises(PRODUCTS.ExactProductRequiresNative):
                FUSION.braiding_transparency(parent,allow_native=False)
            sums.assert_not_called()
            environment={'JULIA_BIN':'selected-julia','JULIA_VERIFY_PROJECT':'selected-project'}
            deadline=time.monotonic()+30
            result=FUSION.braiding_transparency(parent,allow_native=True,
                                               environment=environment,deadline=deadline,native_new_session=True)
        self.assertEqual(result['transparent_simple_objects'],expected['transparent_simple_objects'])
        self.assertEqual(result['centralizing_simple_objects'],expected['centralizing_simple_objects'])
        self.assertEqual(result['evaluated_nonunit_matrix_entries'],1)
        value=parent['R']['x|x|1|1|1']
        self.assertEqual(sums.call_args.args[0],[[[value,value]]])
        self.assertEqual(sums.call_args.kwargs['environment'],environment)
        self.assertEqual(sums.call_args.kwargs['deadline'],deadline)
        self.assertIs(sums.call_args.kwargs['new_session'],True)

    def test_transparency_checks_deadline_even_for_local_matrix_arithmetic(self):
        parent=_z2()
        parent['indexing']='multiplicity@v2'
        parent['F']={k+'|1|1|1|1':v for k,v in parent['F'].items()}
        parent['R']={k+'|1|1':v for k,v in parent['R'].items()}
        with patch.object(JULIA,'capture_process',side_effect=AssertionError('local arithmetic launched Julia')):
            with self.assertRaises(TimeoutError):
                FUSION.braiding_transparency(parent,allow_native=False,deadline=time.monotonic()-1)
            self.assertEqual(FUSION.braiding_transparency(parent,allow_native=False,
                deadline=time.monotonic()+30)['transparent_simple_objects'],['1','x'])

    def test_exact_sum_products_preserves_cancellation_empty_sums_and_slots(self):
        a={'rat':[3,2]};b={'rat':[-2,3]}
        self.assertEqual(PRODUCTS.sum_products([[],[[a,b]],[[a,b],[a,{'rat':[2,3]}]]],allow_native=False),
                         [{'rat':[0,1]},{'rat':[-1,1]},{'rat':[0,1]}])
        with self.assertRaises(ValueError):
            PRODUCTS.sum_products([[[{'rat':[True,1]},a]]])

    def test_scalar_transparency_never_reads_f_but_checks_all_nr(self):
        parent = _v4(1)
        expected = FUSION.braiding_transparency(parent)
        for unrelated in ({}, None, {"not-an-F-coordinate": object()}):
            with self.subTest(F=type(unrelated).__name__), \
                    patch.object(SPEC, "validate_complete", side_effect=AssertionError("N/R query read F")):
                self.assertEqual(FUSION.braiding_transparency(dict(parent, F=unrelated)), expected)
        for kind in ("missing", "outside", "unit-outside", "duplicate-N", "multiplicity", "literal"):
            changed = copy.deepcopy(parent)
            if kind == "missing":
                changed["R"].pop(next(iter(changed["R"])))
            elif kind == "outside":
                a, b, c = next(iter(changed["R"])).split("|")
                changed["R"]["|".join((a, b, next(x for x in parent["labels"] if x != c)))] = {"rat": [1, 1]}
            elif kind == "unit-outside":
                changed["R"]["|".join((parent["unit"], parent["unit"], parent["labels"][1]))] = {"rat": [1, 1]}
            elif kind == "duplicate-N":
                changed["N"].append(changed["N"][0])
            elif kind == "multiplicity":
                changed["N"][0][3] = 2
            else:
                changed["R"][next(iter(changed["R"]))] = {"rat": [True, 1]}
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                FUSION.braiding_transparency(changed)

    def test_every_z2_product_subset_equals_complete_ambient_restriction(self):
        for left_phase, right_phase in itertools.product((False, True), repeat=2):
            left, right = _z2(semion=left_phase), _z2(semion=right_phase)
            whole = STACKED.product_spec(left, right)
            pairs = list(itertools.product(left["labels"], right["labels"]))
            accepted = 0
            for mask in range(1 << len(pairs)):
                chosen = [pair for i, pair in enumerate(pairs) if mask & (1 << i)]
                selected = {a + "*" + b for a, b in chosen}
                closed = (whole["unit"] in selected and all(
                    c in selected for a, b, c, m in whole["N"]
                    if m and a in selected and b in selected))
                if not closed:
                    with patch.object(PRODUCTS, "multiply", side_effect=AssertionError("unclosed arithmetic")):
                        with self.assertRaises(STACKED.DeligneProductRejected):
                            STACKED.product_spec(left, right, simple_pairs=chosen)
                    continue
                actual = STACKED.product_spec(left, right, simple_pairs=list(reversed(chosen)))
                expected = copy.deepcopy(whole)
                expected["labels"] = [a for a in whole["labels"] if a in selected]
                expected["N"] = [row for row in whole["N"] if row[0] in selected and row[1] in selected]
                for table in ("F", "R"):
                    expected[table] = {key: value for key, value in whole[table].items()
                                       if set(key.split("|")).issubset(selected)}
                if len(selected) != len(pairs):
                    for field in ("ring", "cat"):
                        expected[field] = "tensor-closed(" + expected[field] + ")"
                self.assertEqual(CI.canonical_bytes(actual), CI.canonical_bytes(expected))
                with patch.object(SPEC, "validate_complete", wraps=SPEC.validate_complete) as checks:
                    selected_spec = STACKED.product_spec(left, right, simple_pairs=list(reversed(chosen)))
                self.assertEqual([c.args[0] for c in checks.call_args_list], [left, right, expected])
                self.assertEqual(selected_spec, expected)
                # The public parent-restriction constructor retains the very
                # same complete child, including unit-output coordinates.
                restricted = SUBCATEGORY_MATH.restrict_spec(whole, list(reversed(expected["labels"])))
                self.assertEqual({k: v for k, v in restricted.items() if k not in {"ring", "cat"}},
                                 {k: v for k, v in expected.items() if k not in {"ring", "cat"}})
                parameter = SUBCATEGORY.BRAIDED.build_parameter("retained-control", whole, expected["labels"])
                construction = SUBCATEGORY.BRAIDED.construct(parameter)
                self.assertEqual(construction["body"]["spec"], restricted)
                accepted += 1
            self.assertEqual(accepted, 5)

    def test_selected_fusion_never_builds_unselected_simple_pairs(self):
        # Fusion-only arithmetic control: the diagonal C16 in C16 x C16.
        # The existing complete-product controls separately cover all F/R.
        labels = [str(i) for i in range(16)]
        factor = dict(labels=labels, unit="0", N=[
            [str(a), str(b), str((a+b) % 16), 1]
            for a, b in itertools.product(range(16), repeat=2)])
        factor["N"].append(["0", "0", "1", 0])
        selected = [(a, a) for a in reversed(labels)]
        objects, unit, rows, components, restricted = STACKED._product_structure(factor, factor, selected)
        self.assertEqual(objects, [a+"*"+a for a in labels])
        self.assertEqual(unit, "0*0")
        self.assertTrue(restricted)
        self.assertEqual(components, {a+"*"+a: (a, a) for a in labels})
        self.assertEqual(rows, sorted([[a+"*"+a, b+"*"+b, c+"*"+c, m]
                                      for a, b, c, m in factor["N"] if m]))

    def test_full_subcategory_refuses_partial_parents_unclosed_sets_and_tampering(self):
        parent = STACKED.product_spec(_z2(), _z2(semion=True))
        original = copy.deepcopy(parent)
        labels = parent["labels"]
        for selected in ([], [labels[1]], [parent["unit"], "missing"],
                         [parent["unit"]] * 2, labels[:3], [True]):
            with self.assertRaises(ValueError):
                SUBCATEGORY.BRAIDED.build_parameter("retained-control", parent, selected)
        for table in ("F", "R"):
            incomplete = copy.deepcopy(parent)
            incomplete[table].pop(next(iter(incomplete[table])))
            # Even selecting only the unit does not accept a partial parent.
            with self.assertRaises(ValueError):
                SUBCATEGORY_MATH.restrict_spec(incomplete, [parent["unit"]])
        parameter = SUBCATEGORY.BRAIDED.build_parameter("retained-control", parent, labels)
        for key, value in (("scientific_verdict", "PROVED"), ("unexpected", False)):
            changed = copy.deepcopy(parameter)
            changed["body"][key] = value
            self.assertEqual(SUBCATEGORY.BRAIDED.construct(changed), SUBCATEGORY.BRAIDED.construct(parameter))
        changed = copy.deepcopy(parameter)
        changed["body"]["simple_labels"] = [parent["unit"]]
        self.assertEqual(SUBCATEGORY.BRAIDED.construct(changed)["body"]["spec"]["labels"], [parent["unit"]])
        self.assertEqual(parent, original)
        # Duality is checked even for a tensor-closed finite monoid.
        monoid = _z2()
        monoid["N"][-1][2] = "x"
        monoid["F"] = {"x|x|x|x|x|x": {"rat": [1, 1]}}
        monoid["R"] = {"x|x|x": {"rat": [1, 1]}}
        with self.assertRaisesRegex(ValueError, "dual"):
            SUBCATEGORY_MATH.restrict_spec(monoid, monoid["labels"])

    def test_subcategory_retains_only_supplied_original_gauge_representation_data(self):
        from autotqft.completion import representations as REP
        parent, data = REP.quantum_double(with_construction_data=True)
        data["group"]["description"] = "cafe\u0301"
        original = CI.source_bytes(data)
        for labels in FUSION.full_fusion_subcategories(parent):
            parameter = SUBCATEGORY.BRAIDED.build_parameter("parent", parent, labels, representation_data=data)
            parameter["body"]["simple_labels"].reverse()  # direct selection, not builder-normalized
            original_parameter = CI.source_bytes(parameter)
            with patch.object(SPEC, "validate_complete", wraps=SPEC.validate_complete) as checks:
                body = SUBCATEGORY.BRAIDED.construct(parameter)["body"]
            self.assertEqual(checks.call_count, 2)  # whole parent, then whole child
            self.assertEqual(checks.call_args_list[0].args[0], parent)
            self.assertEqual(checks.call_args_list[1].args[0], body["spec"])
            self.assertEqual(body["spec"], SUBCATEGORY_MATH.restrict_spec(parent, labels))
            child = body["representation_data"]
            self.assertEqual(child["group"], data["group"])
            self.assertEqual(child["simple_modules"], [row for row in data["simple_modules"] if row["label"] in labels])
            expected = copy.deepcopy(data["fusion_basis"])
            expected["channels"] = [row for row in expected["channels"] if set(row["labels"]) <= set(labels)]
            expected["object_gram_matrices"] = {a: expected["object_gram_matrices"][a] for a in labels}
            self.assertEqual(child["fusion_basis"], expected)
            self.assertEqual(len(expected["channels"]), len(body["spec"]["N"]))
            self.assertIn("not identified", child["scope"])
            self.assertEqual(CI.source_bytes(parameter), original_parameter)
        selected = ["A", "B", "C"]
        # An omitted unselected channel cannot become a valid child witness.
        # It must not prevent the independent complete category construction.
        for mutation in ("missing_channel", "duplicate_channel", "missing_module", "wrong_gram", "wrong_injection", "inexact_injection"):
            broken = copy.deepcopy(data)
            if mutation == "missing_channel":
                broken["fusion_basis"]["channels"].pop()
            elif mutation == "duplicate_channel":
                broken["fusion_basis"]["channels"].append(broken["fusion_basis"]["channels"][0])
            elif mutation == "missing_module":
                broken["simple_modules"].pop()
            elif mutation == "wrong_gram":
                broken["fusion_basis"]["object_gram_matrices"]["H"] = []
            elif mutation == "wrong_injection":
                broken["fusion_basis"]["channels"][-1]["injection"] = []
            else:
                broken["fusion_basis"]["channels"][-1]["injection"][0][0] = 0.1
            with self.subTest(mutation=mutation):
                parameter = SUBCATEGORY.BRAIDED.build_parameter("parent", parent, selected, representation_data=broken)
                self.assertEqual(parameter["body"]["parent"]["representation_data"], broken)
                body = SUBCATEGORY.BRAIDED.construct(parameter)["body"]
                self.assertEqual(body["spec"], SUBCATEGORY_MATH.restrict_spec(parent, selected))
                self.assertNotIn("representation_data", body)
                self.assertIn("representation_data_unavailable", body)
        old = SUBCATEGORY.BRAIDED.build_parameter("parent", parent, selected)
        self.assertNotIn("representation_data", SUBCATEGORY.BRAIDED.construct(old)["body"])
        module_only = copy.deepcopy(data)
        module_only.pop("fusion_basis")
        parameter = SUBCATEGORY.BRAIDED.build_parameter("parent", parent, selected, representation_data=module_only)
        self.assertNotIn("fusion_basis", SUBCATEGORY.BRAIDED.construct(parameter)["body"]["representation_data"])
        # Representation notes are ordinary JSON, not exact coefficients.
        # A malformed optional representation must not block category work or
        # become a qualified child witness. Actual coefficient floats are
        # refused by the inexact_injection control above.
        parameter = SUBCATEGORY.BRAIDED.build_parameter("parent", parent, selected,
                                                        representation_data={"elapsed_seconds": 0.1})
        self.assertEqual(parameter["body"]["parent"]["representation_data"], {"elapsed_seconds": 0.1})
        body = SUBCATEGORY.BRAIDED.construct(parameter)["body"]
        self.assertEqual(body["spec"], SUBCATEGORY_MATH.restrict_spec(parent, selected))
        self.assertNotIn("representation_data", body)
        self.assertIn("representation_data_unavailable", body)
        self.assertEqual(CI.source_bytes(data), original)

    def test_restriction_validates_pairs_full_factors_and_duals(self):
        z2 = _z2()
        for selection in (["1", "x"], [["1", "1", "1"]], [["1", 1]],
                          [["1", "1"], ["1", "1"]], [["unknown", "1"]]):
            with self.assertRaises(STACKED.DeligneProductRejected):
                STACKED.product_spec(z2, z2, simple_pairs=selection)
        incomplete = copy.deepcopy(z2)
        incomplete["F"].clear()
        with self.assertRaises(STACKED.DeligneProductRejected):
            STACKED.product_spec(incomplete, z2, simple_pairs=[("1", "1")])
        # Structurally complete monoid input, but x has no dual: no arithmetic
        # or inherited-category assertion is allowed for its closed subset.
        monoid = copy.deepcopy(z2)
        monoid["N"][-1][2] = "x"
        monoid["F"] = {"x|x|x|x|x|x": {"rat": [1, 1]}}
        monoid["R"] = {"x|x|x": {"rat": [1, 1]}}
        SPEC.validate_complete(monoid)
        with self.assertRaisesRegex(STACKED.DeligneProductRejected, "dual closed"):
            STACKED.product_spec(monoid, z2, simple_pairs=[("1", "1"), ("x", "1")])
        nested = STACKED.product_spec(z2, z2)
        selected = [(a, "1") for a in nested["labels"]]
        actual = STACKED.product_spec(nested, z2, simple_pairs=selected)
        self.assertEqual(actual["labels"], [CI.canonical_json(pair) for pair in selected])
        self.assertEqual((len(actual["N"]), len(actual["F"]), len(actual["R"])), (16, 27, 9))

    def test_product_of_two_pointed_v4_is_complete_rank_sixteen(self):
        left, right = _v4(0), _v4(1)
        spec = STACKED.product_spec(left, right)
        SPEC.validate_complete(spec)
        self.assertEqual(len(spec["labels"]), 16)
        self.assertEqual(spec["unit"], "0*0")
        self.assertEqual(len(spec["N"]), 256)
        self.assertEqual(len(spec["F"]), 15 ** 3)
        self.assertEqual(len(spec["R"]), 15 ** 2)
        # A braiding coordinate is the product of the factor coordinates.
        self.assertEqual(spec["R"]["e12*e12|e12*e12|0*0"]["rat"][0], left["R"]["e12|e12|0"]["rat"][0] * right["R"]["e12|e12|0"]["rat"][0])
        self.assertEqual(STACKED.product_spec(left, right), spec)

    def test_malformed_or_incomplete_factor_is_refused(self):
        left = _v4(0)
        broken = dict(left); broken["R"] = dict(left["R"]); broken["R"]["e12|e12|0"] = {"root": {"poly": [1, 0, 1], "index": 0}}
        with self.assertRaises(ValueError):
            STACKED.product_spec(broken, left)
        incomplete = dict(left); incomplete["F"] = dict(list(left["F"].items())[:-1])
        with self.assertRaises(ValueError):
            STACKED.product_spec(incomplete, left)

    def test_nested_products_and_delimiter_collisions_keep_all_objects(self):
        z2 = _z2()
        two = STACKED.product_spec(z2, z2)
        three = STACKED.product_spec(two, z2)
        SPEC.validate_complete(three)
        self.assertEqual((len(three["labels"]), len(three["N"]), len(three["F"]), len(three["R"])),
                         (8, 64, 343, 49))
        self.assertEqual(len(set(three["labels"])), 8)
        tricky = STACKED.product_spec(_z2(unit="a", label="a*b"), _z2(unit="b*c", label="c"))
        self.assertEqual(len(set(tricky["labels"])), 4)
        SPEC.validate_complete(tricky)

    def test_rational_products_need_no_native_backend(self):
        with patch.object(PRODUCTS, "_native_products", side_effect=AssertionError("native rational multiplication")):
            self.assertEqual(PRODUCTS.multiply([[{"rat": [-2, 3]}, {"rat": [3, 4]}]]),
                             [{"rat": [-1, 2]}])
            STACKED.product_spec(_z2(), _z2())
            self.assertEqual(PRODUCTS.multiply(iter([[{"rat": [2, 1]}, {"rat": [3, 1]}]])),
                             [{"rat": [6, 1]}])

    def test_native_product_failure_is_visible_and_observer_is_inert(self):
        root = {"coeffs": [-7, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2}
        pair = [[root, root]]
        with patch.object(PRODUCTS, "_native_products", side_effect=AssertionError("native forbidden")):
            with self.assertRaises(PRODUCTS.ExactProductRequiresNative):
                PRODUCTS.multiply([[{"rat": [1, 1]}, {"rat": [2, 1]}], *pair], allow_native=False)
        PRODUCTS._cached_native_products.cache_clear()
        progress = io.StringIO()
        with patch.object(PRODUCTS.sys, "stderr", progress):
            expected = PRODUCTS.multiply(pair)
        events = [CI.loads_exact_json(line.removeprefix("AUTOTQFT_PROGRESS "))
                  for line in progress.getvalue().splitlines() if line.startswith("AUTOTQFT_PROGRESS ")]
        self.assertEqual([e["state"] for e in events], ["STARTED", "RETURNED"])
        self.assertEqual(expected, [{"rat": [7, 1]}])
        self.assertEqual(events[-1]["unit_count"], 1)
        PRODUCTS._cached_native_products.cache_clear()
        with patch.object(PRODUCTS.sys, "stderr") as broken:
            broken.write.side_effect = OSError("observer unavailable")
            self.assertEqual(PRODUCTS.multiply(pair), expected)
        malformed = copy.deepcopy(root)
        malformed["root_index"] = 99
        progress = io.StringIO()
        with patch.object(PRODUCTS.sys, "stderr", progress):
            with self.assertRaisesRegex(RuntimeError, "did not complete"):
                PRODUCTS.multiply([[malformed, root]])
        events = [CI.loads_exact_json(line.removeprefix("AUTOTQFT_PROGRESS "))
                  for line in progress.getvalue().splitlines() if line.startswith("AUTOTQFT_PROGRESS ")]
        self.assertEqual([e["state"] for e in events], ["STARTED", "FAILED"])
        self.assertEqual(PRODUCTS._cached_native_products.cache_info().currsize, 1)

    def test_cyclotomic_products_equal_native_codec_without_native_work(self):
        import sympy
        from autotqft.backends import exact_algebraic as EXACT
        # Independently encode every phase; do not build the oracle from the
        # integer root-order table under test. All 48^2 products are checked.
        phases = [EXACT.serialize(sympy.expand_complex(sympy.exp(
            2 * sympy.pi * sympy.I * sympy.Rational(k, 48)))) for k in range(48)]
        pairs = [[a, b] for a in phases for b in phases]
        expected = CI.loads_exact_json(PRODUCTS._native_products(
            CI.canonical_bytes(pairs)).decode("utf-8"))
        self.assertEqual(expected, [phases[(i+j) % 48] for i in range(48) for j in range(48)])
        original = copy.deepcopy(pairs)
        with patch.object(PRODUCTS, "_native_products", side_effect=AssertionError("phase CAS call")):
            self.assertEqual(PRODUCTS.multiply(pairs), expected)
            self.assertEqual(PRODUCTS.multiply(pairs, allow_native=False), expected)
            product = STACKED.product_spec(_z2(semion=True), _z2(semion=True))
            SPEC.validate_complete(product)
        self.assertEqual(pairs, original)
        result = PRODUCTS.multiply(pairs)
        result[0]["rat"][0] = 99
        self.assertEqual(PRODUCTS.multiply(pairs), expected)

    def test_exact_algebraic_products_and_complete_semion_product(self):
        root = lambda n: {"coeffs": [-n, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2}
        i = {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2}
        pairs = [[i, i], [root(2), root(3)], [root(2), root(2)],
                 [{"rat": [0, 1]}, i], [i, i]]
        values = PRODUCTS.multiply(pairs)
        self.assertEqual(values, [{"rat": [-1, 1]}, root(6), {"rat": [2, 1]},
                                  {"rat": [0, 1]}, {"rat": [-1, 1]}])
        self.assertIsNot(values[0], values[-1])
        spec = STACKED.product_spec(_z2(semion=True), _z2(semion=True))
        SPEC.validate_complete(spec)
        self.assertEqual((len(spec["N"]), len(spec["F"]), len(spec["R"])), (16, 27, 9))
        self.assertEqual(spec["R"]["x*x|x*x|1*1"], {"rat": [-1, 1]})
        self.assertTrue(any("rat" not in value for table in ("F", "R") for value in spec[table].values()))
        changed = copy.deepcopy(spec)
        changed["R"]["x*x|x*x|1*1"] = {"rat": [1, 1]}
        for value, expected in ((spec, "PROVED"), (changed, "DISPROVED")):
            selected = SCALAR.selected_presentation(CI.canonical_bytes(value))
            self.assertIsNotNone(selected)
            self.assertEqual(SCALAR.check_braided(selected)["outcome"], expected)

class MatrixDeligneTest(unittest.TestCase):
    @staticmethod
    def _rational_control():
        # Associative nonrigid based algebra: an arithmetic oracle, not a category.
        # Every nonunit matrix entry is explicit and distinguishable.
        n = [["1", "1", "1", 1], ["1", "x", "x", 1],
             ["x", "1", "x", 1], ["x", "x", "x", 2]]
        indices = list(itertools.product((1, 2), repeat=4))
        return dict(schema="spec@v3", indexing="multiplicity@v2", labels=["1", "x"],
            unit="1", ring="arithmetic-only", cat="not-a-category", N=n,
            F={"|".join(["x"] * 6 + list(map(str, row))): {"rat": [i, 1]}
               for i, row in enumerate(indices)},
            R={"x|x|x|1|1": {"rat": [2, 1]}, "x|x|x|1|2": {"rat": [3, 1]},
               "x|x|x|2|1": {"rat": [5, 1]}, "x|x|x|2|2": {"rat": [7, 1]}},
            multiplicity_free=False, unrecognised=[])

    def test_dense_kronecker_blocks_retain_all_indices_and_unit_identities(self):
        import sympy
        from autotqft.evidence import category_contract as CONTRACT
        factor = self._rational_control()
        CONTRACT.validate_complete_spec_v3(factor, braided=True)
        whole = STACKED.product_spec(factor, factor)
        self.assertEqual(max(row[3] for row in whole["N"]), 4)
        tensor = {(a, b, c): m for a, b, c, m in factor["N"]}

        def paths(a, b, c, d, left):
            return [(e, i, j) for e in factor["labels"]
                    for i in range(1, tensor.get((a, b, e) if left else (b, c, e), 0) + 1)
                    for j in range(1, tensor.get((e, c, d) if left else (a, e, d), 0) + 1)]

        def block(labels):
            a, b, c, d = labels
            rows, columns = paths(a, b, c, d, True), paths(a, b, c, d, False)
            if "1" in labels[:3]:
                return rows, columns, sympy.eye(len(rows))
            matrix = sympy.Matrix([[factor["F"]["|".join(
                [a, b, c, d, e, f] + list(map(str, (i, j, k, l))))]["rat"][0]
                for f, k, l in columns] for e, i, j in rows])
            return rows, columns, matrix

        expected = {}
        pairs = [(a, b) for a in factor["labels"] for b in factor["labels"]]
        for objects in itertools.product(pairs, repeat=4):
            labels = tuple("*".join(p) for p in objects)
            if "1*1" in labels[:3]:
                continue
            factors = [tuple(p[side] for p in objects) for side in (0, 1)]
            lr, lc, lm = block(factors[0])
            rr, rc, rm = block(factors[1])
            if not lr or not lc or not rr or not rc:
                continue
            combined = sympy.kronecker_product(lm, rm)

            def join_paths(first, second, left):
                a, b, c, d = factors[1]
                joined = []
                for e1, i1, j1 in first:
                    for e2, i2, j2 in second:
                        width_i = tensor[(a, b, e2) if left else (b, c, e2)]
                        width_j = tensor[(e2, c, d) if left else (a, e2, d)]
                        joined.append((e1 + "*" + e2,
                                       (i1 - 1) * width_i + i2, (j1 - 1) * width_j + j2))
                return joined

            for ri, (e, i, j) in enumerate(join_paths(lr, rr, True)):
                for ci, (f, k, l) in enumerate(join_paths(lc, rc, False)):
                    key = "|".join(labels + (e, f) + tuple(map(str, (i, j, k, l))))
                    expected[key] = {"rat": [int(combined[ri, ci]), 1]}
        self.assertEqual(whole["F"], expected)
        rblock = sympy.kronecker_product(sympy.Matrix([[2, 3], [5, 7]]),
                                        sympy.Matrix([[2, 3], [5, 7]]))
        for i in range(4):
            for j in range(4):
                self.assertEqual(whole["R"][f"x*x|x*x|x*x|{i+1}|{j+1}"],
                                 {"rat": [int(rblock[i, j]), 1]})
        # Unit in one factor is an identity matrix, not an all-ones matrix.
        self.assertEqual(whole["F"]["x*1|x*x|1*x|x*x|x*x|x*x|1|1|2|1"], {"rat": [0, 1]})

    def test_complete_matrix_product_with_unit_and_explicit_nf_profile(self):
        from autotqft.completion import representations as REP
        from autotqft.evidence import category_contract as CONTRACT
        matrix = REP.alternating_four()
        original = CI.canonical_bytes(matrix)
        unit = dict(schema="spec@v3", indexing="scalar@v1", labels=["u"], unit="u",
                    ring="Vec", cat="Vec", N=[["u", "u", "u", 1]], F={}, R={},
                    multiplicity_free=True, unrecognised=[])
        for braided in (False, True):
            for left_unit in (False, True):
                left, right = (unit, matrix) if left_unit else (matrix, unit)
                actual = STACKED.product_spec(left, right, braided=braided)
                mapping = {a: "u*" + a if left_unit else a + "*u" for a in matrix["labels"]}
                expected = SUBCATEGORY_MATH.restrict_spec(matrix if braided else dict(matrix, R={}),
                    matrix["labels"], label_map=mapping, braided=braided)
                for name in ("labels", "unit", "N", "F", "R", "indexing", "multiplicity_free"):
                    self.assertEqual(actual[name], expected[name])
                CONTRACT.validate_complete_spec_v3(actual, braided=braided)
        child = STACKED.product_spec(matrix, _z2(), simple_pairs=[[a, "1"] for a in matrix["labels"]])
        self.assertEqual(len(child["labels"]), 4)
        self.assertEqual((len(child["F"]), len(child["R"])), (len(matrix["F"]), len(matrix["R"])))
        self.assertEqual(CI.canonical_bytes(matrix), original)
        # A proper child must not conceal a missing ambient factor coordinate.
        for table in ("F", "R"):
            broken = copy.deepcopy(matrix)
            broken[table].pop(next(iter(broken[table])))
            with self.assertRaises(ValueError):
                STACKED.product_spec(broken, unit)


class MatrixBraidingStructureTest(unittest.TestCase):
    @staticmethod
    def _algebra_control(left, right):
        """Complete matrix accounting, deliberately not a fusion category.

        Distinct a,b channels isolate orientation and gauge arithmetic. Their
        N has no simple duals; no validity or physical claim follows.
        """
        from autotqft.backends import exact_algebraic as EXACT
        labels, unit = ["1", "a", "b", "c"], "1"
        n = len(left)
        fusion = [[unit, a, a, 1] for a in labels] + [[a, unit, a, 1] for a in labels[1:]]
        fusion += [["a", "b", "c", n], ["b", "a", "c", n]]
        r = {f"{a}|{b}|c|{i+1}|{j+1}": EXACT.serialize(value)
             for a, b, block in (("a", "b", left), ("b", "a", right))
             for i, row in enumerate(block) for j, value in enumerate(row)}
        return {"schema": "spec@v3", "indexing": "multiplicity@v2",
                "labels": labels, "unit": unit, "N": fusion, "F": {}, "R": r,
                "multiplicity_free": False, "unrecognised": [],
                "ring": "nonrigid-matrix-arithmetic-control", "cat": "no-validity-claim"}

    def _check_dense_oracle(self, spec):
        import sympy
        from autotqft.backends import exact_algebraic as EXACT
        original = CI.canonical_bytes(spec)
        with patch("subprocess.Popen", side_effect=AssertionError("structural read launched a process")):
            actual = FUSION.braiding_transparency(spec, allow_native=False)
        centralizers = {a: set(spec["labels"]) for a in spec["labels"]}
        products = {}
        for a, b, c, n in spec["N"]:
            if not n or spec["unit"] in (a, b):
                continue
            matrices = [sympy.Matrix([[EXACT.decode(spec["R"][f"{x}|{y}|{c}|{i+1}|{j+1}"])
                                      for j in range(n)] for i in range(n)])
                        for x, y in ((a, b), (b, a))]
            value = (matrices[0] * matrices[1]).applyfunc(sympy.simplify)
            products[a, b, c] = value
            if value != sympy.eye(n):
                centralizers[a].discard(b)
        self.assertEqual(actual["centralizing_simple_objects"], {
            a: [b for b in spec["labels"] if b in centralizers[a]] for a in spec["labels"]})
        self.assertEqual(actual["transparent_simple_objects"], [
            a for a in spec["labels"] if len(centralizers[a]) == len(spec["labels"])])
        self.assertEqual(actual["evaluated_nonunit_channel_products"], len(products))
        self.assertEqual(actual["evaluated_nonunit_matrix_entries"], sum(m.rows**2 for m in products.values()))
        self.assertEqual(actual["nonzero_fusion_channel_count"], sum(n > 0 for *_, n in spec["N"]))
        for a, witness in actual["nontransparent_witnesses"].items():
            b, c = witness["partner"], witness["fusion_channel"]
            i, j = witness["source_basis_index"]-1, witness["target_basis_index"]-1
            self.assertEqual(sympy.simplify(products[a, b, c][i, j] - EXACT.decode(
                witness["double_braiding_entry"])), 0)
            self.assertEqual(witness["identity_entry"], {"rat": [int(i == j), 1]})
            self.assertNotEqual(products[a, b, c][i, j], int(i == j))
        self.assertEqual(CI.canonical_bytes(spec), original)
        return actual

    def test_ordered_bases_and_every_off_diagonal_predicate(self):
        # Trace=dimension and determinant=1 do not imply identity. Nor can the
        # same counterexample entry be copied into the reverse channel's basis.
        for left, right in (([[1, 1], [0, 1]], [[1, 0], [0, 1]]),
                            ([[1, 1], [1, 0]], [[1, 2], [0, 1]]),
                            ([[1, 1], [0, 1]], [[1, -1], [0, 1]]),
                            ([[0, 0], [0, 0]], [[0, 0], [0, 0]])):
            actual = self._check_dense_oracle(self._algebra_control(left, right))
        self.assertEqual(actual["transparent_simple_objects"], ["1", "c"])
        actual = self._check_dense_oracle(self._algebra_control([[1, 1], [1, 0]], [[1, 2], [0, 1]]))
        self.assertNotEqual(actual["nontransparent_witnesses"]["a"]["target_basis_index"],
                            actual["nontransparent_witnesses"]["b"]["target_basis_index"])

    def test_exact_rational_and_algebraic_basis_covariance(self):
        import sympy as s
        a = s.Matrix([[1, 1], [0, 1]])
        for b in (a.inv(), s.eye(2)):
            original = self._check_dense_oracle(self._algebra_control(a.tolist(), b.tolist()))
            for p, q in ((s.Matrix([[1, 2], [0, 1]]), s.Matrix([[2, 0], [1, 1]])),
                         (s.Matrix([[1, s.sqrt(2)], [0, 1]]), s.diag(2, 1)),
                         (s.Matrix([[1, 1+s.I], [0, 1]]), s.diag(s.I, 1))):
                # A' B' = P^-1 A B P; reverse lives in Q, not P.
                changed = self._algebra_control((p.inv()*a*q).tolist(), (q.inv()*b*p).tolist())
                actual = self._check_dense_oracle(changed)
                self.assertEqual(actual["centralizing_simple_objects"], original["centralizing_simple_objects"])

    def test_complete_a4_braidings_and_subcategory_profiles(self):
        from autotqft.completion import representations as REP
        for bits in ((0, 0, 0, 0), (0, 1, 1, 0), (1, 0, 1, 1), (1, 1, 0, 1)):
            spec = REP.alternating_four(bicharacter=bits)
            self.assertEqual(max(row[3] for row in spec["N"]), 2)
            actual = self._check_dense_oracle(spec)
            self.assertEqual(actual["transparent_simple_objects"],
                             spec["labels"] if bits[1] == bits[2] else spec["labels"][:3])
            # F does not enter this conditional query; its complete proof is
            # required separately by the public category consumer.
            self.assertEqual(FUSION.braiding_transparency(dict(spec, F=None)), actual)
            selected = SUBCATEGORY_MATH.subcategory_structure(spec)
            self.assertEqual(selected["ambient_transparent_simple_labels"], actual["transparent_simple_objects"])
            self.assertEqual([row["simple_labels"] for row in selected["subcategories"]],
                             FUSION.full_fusion_subcategories(spec))
            parameter = SUBCATEGORY.BRAIDED.build_parameter("parent", spec, spec["labels"])
            self.assertEqual(SUBCATEGORY.BRAIDED.construct(parameter)["body"]["spec"],
                             SUBCATEGORY_MATH.restrict_spec(spec, spec["labels"]))

    def test_matrix_restriction_preserves_each_index_and_explicit_profile(self):
        from autotqft.completion import representations as REP
        from autotqft.evidence import category_contract as CONTRACT
        parent = REP.alternating_four(bicharacter=(1, 0, 1, 1))
        original = CI.canonical_bytes(parent)
        for constructor in (SUBCATEGORY.FUSION, SUBCATEGORY.BRAIDED):
            source = parent if constructor.braided else dict(parent, R={})
            for labels in FUSION.full_fusion_subcategories(source):
                selected = set(labels)
                # Independent direct-index oracle, not the restriction helper.
                expected = copy.deepcopy(source)
                expected["labels"] = labels
                expected["N"] = [[a, b, c, n] for a, b, c, n in source["N"]
                                 if a in selected and b in selected and c in selected]
                for name, arity in (("F", 6), ("R", 3)):
                    expected[name] = {key: value for key, value in source[name].items()
                                      if all(a in selected for a in key.split("|")[:arity])}
                for name in ("ring", "cat"):
                    expected[name] = "full-subcategory(" + source[name] + ")"
                parameter = constructor.build_parameter("parent", source, list(reversed(labels)))
                self.assertEqual(constructor.validate_parameter(parameter), parameter)
                canonical = copy.deepcopy(parameter)
                parameter["body"]["simple_labels"].reverse()
                original_parameter = CI.canonical_bytes(parameter)
                self.assertEqual(constructor.validate_parameter(parameter), canonical)
                child = constructor.construct(parameter)["body"]["spec"]
                self.assertEqual(child, expected)
                self.assertEqual(CI.canonical_bytes(parameter), original_parameter)
                CONTRACT.validate_complete_spec_v3(child, braided=constructor.braided)
                with patch.object(constructor, "construct", side_effect=AssertionError("provenance read constructed data")):
                    SUBCATEGORY_MATH.check_restriction(source, parameter["body"]["simple_labels"], child)
                    SUBCATEGORY_MATH.check_restriction(source, parameter["body"]["simple_labels"],
                                                 dict(child, ring="renamed", cat="renamed"))
                    for field in ("unit", "N", "F", "R"):
                        changed = copy.deepcopy(child)
                        if field in ("F", "R"):
                            changed[field][next(iter(changed[field]), "unselected")] = {"rat": [17, 1]}
                        elif field == "N":
                            changed[field][0][3] += 1
                        else:
                            changed[field] = "wrong-parent-coordinate"
                        with self.subTest(field=field), self.assertRaises(ValueError):
                            SUBCATEGORY_MATH.check_restriction(source, parameter["body"]["simple_labels"], changed)
                # Numeric simple labels must never be confused with Hom indices.
                mapping = {a: str(i + 2) for i, a in enumerate(labels)}
                transported = SUBCATEGORY_MATH.restrict_spec(source, labels, label_map=mapping,
                                                        braided=constructor.braided)
                self.assertEqual(transported["N"], [[mapping[a], mapping[b], mapping[c], n]
                                                    for a, b, c, n in expected["N"]])
                for name, arity in (("F", 6), ("R", 3)):
                    for key, value in expected[name].items():
                        parts = key.split("|")
                        target = "|".join([mapping[a] for a in parts[:arity]] + parts[arity:])
                        self.assertEqual(transported[name][target], value)
                view = SUBCATEGORY_MATH.subcategory_structure(source, braided=constructor.braided)
                if not constructor.braided:
                    self.assertNotIn("ambient_transparent_simple_labels", view)
                    self.assertTrue(all("nondegenerate" not in row for row in view["subcategories"]))
        self.assertEqual(CI.canonical_bytes(parent), original)

    def test_matrix_subcategory_refuses_hidden_loss_before_restriction(self):
        from autotqft.completion import representations as REP
        parent = REP.alternating_four()
        for constructor in (SUBCATEGORY.FUSION, SUBCATEGORY.BRAIDED):
            source = parent if constructor.braided else dict(parent, R={})
            # Even a trivial child cannot hide an incomplete ambient input.
            for table in (("F", "R") if constructor.braided else ("F",)):
                broken = copy.deepcopy(source)
                broken[table].pop(next(iter(broken[table])))
                with self.assertRaises(ValueError):
                    constructor.build_parameter("parent", broken, [source["unit"]])
            for labels in ([], ["1", "3"], ["1p", "1pp"], ["1", "1p"], ["1", "1"]):
                with self.assertRaises(ValueError):
                    constructor.build_parameter("parent", source, labels)
        with self.assertRaises(ValueError):
            SUBCATEGORY.FUSION.build_parameter("parent", parent, parent["labels"])
        with self.assertRaises(ValueError):
            SUBCATEGORY.BRAIDED.build_parameter("parent", dict(parent, R={}), parent["labels"])

    def test_unavailable_transparency_preserves_fusion_subcategories(self):
        from autotqft.realization.tqft_interpretation_test import fibonacci_presentation
        scalar = fibonacci_presentation()
        spec = dict(scalar, indexing="multiplicity@v2",
                    F={key + "|1|1|1|1": value for key, value in scalar["F"].items()},
                    R={key + "|1|1": value for key, value in scalar["R"].items()})
        original = CI.canonical_bytes(spec)
        with patch("subprocess.Popen", side_effect=AssertionError("optional query launched a process")):
            with self.assertRaises(PRODUCTS.ExactProductRequiresNative):
                FUSION.braiding_transparency(spec, allow_native=False)
            view = SUBCATEGORY_MATH.subcategory_structure(spec)
        self.assertEqual(view["subcategories"], [
            {"simple_labels": ["1"], "rank": 1}, {"simple_labels": ["1", "tau"], "rank": 2}])
        self.assertEqual(view["total_subcategory_count"], 2)
        self.assertEqual(view["braiding_transparency"]["status"], "not_computed")
        self.assertIn("exact fields", view["braiding_transparency"]["reason"])
        self.assertNotIn("ambient_transparent_simple_labels", view)
        self.assertNotIn("evaluated_nonunit_channel_products", view)
        self.assertEqual(CI.canonical_bytes(spec), original)
        # Only unsupported arithmetic is optional; malformed input and bugs stay visible.
        for failure in (ValueError("bad coordinates"), RuntimeError("internal error")):
            with patch.object(FUSION, "braiding_transparency", side_effect=failure), \
                    self.assertRaises(type(failure)):
                SUBCATEGORY_MATH.subcategory_structure(spec)
        broken = copy.deepcopy(spec)
        broken["R"].pop(next(iter(broken["R"])))
        with self.assertRaisesRegex(ValueError, "complete strict-unit N/R accounting"):
            SUBCATEGORY_MATH.subcategory_structure(broken)

    def test_unsupported_field_and_incomplete_data_do_not_claim_a_relation(self):
        import sympy
        import jsonschema
        # Selection is sufficient, not full field-membership recognition:
        # i*(sqrt(2)-1) is also unselected despite lying in Q(zeta_8).
        for value in (2**sympy.Rational(1, 3), sympy.I*(sympy.sqrt(2)-1)):
            unselected = self._algebra_control([[value, 0], [0, 1]], [[1, 0], [0, 1]])
            with patch("subprocess.Popen", side_effect=AssertionError("optional query launched a process")), \
                    self.assertRaises(PRODUCTS.ExactProductRequiresNative):
                FUSION.braiding_transparency(unselected, allow_native=False)
        original = self._algebra_control([[1, 0], [0, 1]], [[1, 0], [0, 1]])
        for change in ("missing-zero", "out-of-range", "boolean", "asymmetric-N", "inadmissible-unit-entry"):
            spec = copy.deepcopy(original)
            if change == "missing-zero":
                del spec["R"]["a|b|c|1|2"]
            elif change == "out-of-range":
                spec["R"]["a|b|c|3|1"] = {"rat": [0, 1]}
            elif change == "boolean":
                spec["N"][-1][3] = True
            elif change == "asymmetric-N":
                spec["N"][-1][3] = 3
            else:
                spec["R"]["1|a|b|1|1"] = {"rat": [1, 1]}
            with self.subTest(change=change), self.assertRaises((ValueError, jsonschema.ValidationError)):
                FUSION.braiding_transparency(spec, allow_native=False)


class NativeProductContextTest(unittest.TestCase):
    def setUp(self):
        PRODUCTS._cached_native_products.cache_clear()
        self.addCleanup(PRODUCTS._cached_native_products.cache_clear)
        self.root={'coeffs':[-7,0,1],'root_order':'real_imag_lex_exact@v1','root_index':2}

    def test_all_native_payload_forms_receive_context(self):
        from autotqft.backends import scalar_alphabets
        environment={'JULIA_BIN':'selected-julia','JULIA_VERIFY_PROJECT':'selected-project'}
        deadline=time.monotonic()+30
        with patch.object(PRODUCTS,'_native_products',return_value=b'[{"rat":[7,1]}]') as native, \
                patch.object(scalar_alphabets,'scalar_field_values',return_value=None):
            PRODUCTS.multiply([[self.root,self.root]],environment=environment,deadline=deadline)
            PRODUCTS.multiply([[self.root,self.root]],coefficient_fields=(self.root,self.root),
                              environment=environment,deadline=deadline)
            PRODUCTS.sum_products([[[self.root,self.root]]],environment=environment,deadline=deadline)
        self.assertEqual(native.call_count,3)
        for call in native.call_args_list:
            self.assertEqual(call.kwargs,{'environment':environment,'deadline':deadline,'new_session':False})

    def test_cache_cannot_hide_changed_environment_or_expired_deadline(self):
        environment=dict(os.environ,EXECUTION_CONTEXT_CONTROL='first')
        deadline=time.monotonic()+30
        def resolve(selected,*,repo,deadline,new_session):
            self.assertNotIn('ANYONWIKI_DIR',selected)
            return SimpleNamespace(command=lambda *args:[sys.executable,'-c',
                'from pathlib import Path; import sys; Path(sys.argv[1]).write_text(\'[{"rat":[7,1]}]\')',
                str(args[-1])])
        with patch.object(JULIA,'resolve_configured_julia_process',side_effect=resolve) as resolver, \
                patch.object(JULIA,'capture_process',wraps=JULIA.capture_process) as process:
            for _ in range(2):
                self.assertEqual(PRODUCTS.multiply([[self.root,self.root]],
                    environment=environment,deadline=deadline),[{'rat':[7,1]}])
            self.assertEqual(process.call_count,1)
            PRODUCTS.multiply([[self.root,self.root]],
                environment=dict(environment,ANYONWIKI_DIR='excluded',EXECUTION_CONTEXT_CONTROL='second'),
                deadline=deadline)
            self.assertEqual(process.call_count,2)
            self.assertEqual(process.call_args.kwargs['environment']['EXECUTION_CONTEXT_CONTROL'],'second')
            self.assertEqual(resolver.call_args.kwargs['deadline'],deadline)
            self.assertEqual(process.call_args.kwargs['deadline'],deadline)
            self.assertIs(process.call_args.kwargs['new_session'],False)
            PRODUCTS.multiply([[self.root,self.root]],environment=environment,deadline=deadline,new_session=True)
            self.assertEqual(process.call_count,3)
            self.assertIs(resolver.call_args.kwargs['new_session'],True)
            self.assertIs(process.call_args.kwargs['new_session'],True)
            with patch.object(JULIA.time,'monotonic',return_value=deadline+1):
                with self.assertRaises(TimeoutError):
                    PRODUCTS.multiply([[self.root,self.root]],environment=environment,deadline=deadline)
            self.assertEqual(process.call_count,3)

    def test_native_product_timeout_joins_silent_child(self):
        child_command=[sys.executable,'-c','import time; time.sleep(10)']
        resolved=SimpleNamespace(command=lambda *args:child_command)
        children=[]
        popen=subprocess.Popen
        def launch(*args,**kwargs):
            child=popen(*args,**kwargs);children.append(child);return child
        started=time.monotonic()
        with patch.object(JULIA,'resolve_configured_julia_process',return_value=resolved), \
                patch.object(JULIA.subprocess,'Popen',side_effect=launch):
            with self.assertRaises((TimeoutError,subprocess.TimeoutExpired)):
                PRODUCTS.multiply([[self.root,self.root]],environment=dict(os.environ),deadline=started+0.3)
        self.assertEqual(len(children),1)
        self.assertIsNotNone(children[0].poll())
        self.assertLess(time.monotonic()-started,3)


if __name__ == "__main__":
    unittest.main()
