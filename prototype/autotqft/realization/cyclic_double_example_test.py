"""Scoped controls for the proposed cyclic-double construction sample."""

from copy import deepcopy
from itertools import product
from pathlib import Path
import unittest

import sympy as sp

from autotqft.lattice.expressions import constant, load
from autotqft.lattice.model import interpret
from autotqft.realization import cyclic_double_example as example
from autotqft.search.pointed_quadratic import V4, Z3_Z3 as Z3


ROOT = Path(__file__).resolve().parents[3]
COORDINATES_3 = {
    "0": (0, 0), "e1": (1, 0), "2e1": (2, 0), "e2": (0, 1), "2e2": (0, 2),
    "e1+e2": (1, 1), "e1+2e2": (1, 2), "2e1+e2": (2, 1), "2e1+2e2": (2, 2),
}
COORDINATES_2 = {"0": (0, 0), "e1": (1, 0), "e2": (0, 1), "e12": (1, 1)}


class CategoryRelationTest(unittest.TestCase):
    def test_field_encoding_is_not_a_different_category_or_gauge(self):
        for constructor, coordinates, order in ((V4,COORDINATES_2,2),(Z3,COORDINATES_3,3)):
            spec = constructor.construct(constructor.build_parameter([0,0],1))["body"]["spec"]
            compact = deepcopy(spec)
            compact["coefficient_field"] = dict(coeffs=[1,1,1],root_order="real_imag_lex_exact@v1",root_index=2)
            for table in ("F","R"):
                for key,value in spec[table].items():
                    coefficients = ([value["rat"],[0,1]] if "rat" in value else
                                    [[0,1],[1,1]] if value["root_index"]==2 else [[-1,1],[-1,1]])
                    compact[table][key] = {"coordinates": coefficients}
            a = next(a for a in spec["labels"] if a != spec["unit"])
            compact["R"]["|".join((spec["unit"],a,a))] = {"coordinates": [[1,1],[0,1]]}
            compact["N"].append([spec["unit"],spec["unit"],a,0])
            before = deepcopy(compact)
            self.assertTrue(example.match_output(compact,coordinates,order))
            self.assertEqual(compact,before)
            if order==3:
                compact["coefficient_field"]["root_index"] = 1
                self.assertFalse(example.match_output(compact,coordinates,order))

    def test_complete_positive_relations_without_category_name_dispatch(self):
        for constructor, coordinates, order in ((V4, COORDINATES_2, 2), (Z3, COORDINATES_3, 3)):
            spec = constructor.construct(constructor.build_parameter([0, 0], 1))["body"]["spec"]
            self.assertTrue(example.match_output(spec, coordinates, order))
        # The witness, rather than any spelling, defines the target coordinates.
        renamed = {label: f"label-{i}" for i, label in enumerate(spec["labels"])}
        spec["labels"] = [renamed[x] for x in spec["labels"]]
        spec["unit"] = renamed[spec["unit"]]
        spec["N"] = [[renamed[a], renamed[b], renamed[c], m] for a, b, c, m in spec["N"]]
        for table in ("F", "R"):
            spec[table] = {"|".join(renamed[x] for x in key.split("|")): value
                           for key, value in spec[table].items()}
        self.assertTrue(example.match_output(spec, {renamed[a]: c for a, c in coordinates.items()}, order))

    def test_same_rank_and_fusion_do_not_establish_the_construction(self):
        hyperbolic = Z3.construct(Z3.build_parameter([0, 0], 1))["body"]["spec"]
        other = Z3.construct(Z3.build_parameter([1, 1], 0))["body"]["spec"]
        self.assertEqual(hyperbolic["N"], other["N"])
        self.assertFalse(example.match_output(other, COORDINATES_3, 3))
        semion = V4.construct(V4.build_parameter([1, 3], 0))["body"]["spec"]
        self.assertFalse(example.match_output(semion, COORDINATES_2, 2))

    def test_coordinate_witness_and_complete_input_are_required(self):
        spec = Z3.construct(Z3.build_parameter([0, 0], 1))["body"]["spec"]
        for coordinates in ({}, dict.fromkeys(spec["labels"], (0, 0)),
                            {**COORDINATES_3, "e1": (True, 0)}):
            with self.assertRaises(ValueError):
                example.match_output(spec, coordinates, 3)
        changed = deepcopy(spec)
        changed["R"].pop(next(iter(changed["R"])))
        with self.assertRaises(ValueError):
            example.match_output(changed, COORDINATES_3, 3)

    def test_complex_target_requires_paired_modular_conventions(self):
        # scientific-ref:EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17
        # EGNO positive-monodromy S pairs with inverse twists. A real V4
        # example cannot distinguish that convention from S* with twists.
        spec = Z3.construct(Z3.build_parameter([0, 0], 1))["body"]["spec"]
        labels, unit = spec["labels"], spec["unit"]
        fusion = {(a, b): c for a, b, c, _ in spec["N"]}
        def r(a, b):
            value = {"rat": [1, 1]} if unit in (a, b) else spec["R"]["|".join((a, b, fusion[a, b]))]
            exponent = 0 if "rat" in value else 1 if value["root_index"] == 2 else 2
            return constant(example.character_value(3, exponent))
        monodromy = sp.Matrix([[sp.expand(r(a, b)*r(b, a)/3) for b in labels] for a in labels])
        twists = sp.diag(*[r(a, a) for a in labels])
        conjugation = sp.Matrix([[int(fusion[a, b] == unit) for b in labels] for a in labels])
        self.assertNotEqual(conjugation, sp.eye(9))
        self.assertEqual((monodromy**2).applyfunc(sp.expand), conjugation)
        self.assertEqual(((monodromy*twists.H)**3).applyfunc(sp.expand), conjugation)
        self.assertEqual(((monodromy.conjugate()*twists)**3).applyfunc(sp.expand), conjugation)
        self.assertEqual(((monodromy*twists)**3).applyfunc(sp.expand), sp.eye(9))


class ModelGenerationTest(unittest.TestCase):
    def test_generated_clock_shift_algebra_and_full_group_average(self):
        for n in (2, 3):
            document = example.model_definition(n)
            model = interpret(document)
            self.assertEqual(model.dimension, n**8)
            x, z = model.spaces["Q"].matrix("X1"), model.spaces["Q"].matrix("Z1")
            omega = constant(example.character_value(n, 1))
            self.assertEqual((z*x-omega*x*z).applyfunc(sp.expand), sp.zeros(n))
            self.assertEqual((x**n).applyfunc(sp.expand), sp.eye(n))
            self.assertEqual((z**n).applyfunc(sp.expand), sp.eye(n))
            # Independently assembled local operators: outgoing/incoming edge
            # signs differ for the vertex; counterclockwise signs for the face.
            gauge = sp.kronecker_product(x, x.H, x, x.H)
            flux = sp.kronecker_product(z, z, z.H, z.H)
            for generator in (gauge, flux):
                projector = (sum((generator**k for k in range(n)), sp.zeros(n**4))/n).applyfunc(sp.expand)
                self.assertEqual((projector-projector.H).applyfunc(sp.expand), sp.zeros(n**4))
                self.assertEqual((projector*projector-projector).applyfunc(sp.expand), sp.zeros(n**4))

    def test_z2_normalization_matches_the_released_toric_definition(self):
        generated = interpret(example.model_definition(2))
        old = interpret(load(ROOT / "harness/contracts/examples/lattice-v2/edge-qubits.json"))
        self.assertEqual(generated.geometry.factors, old.geometry.factors)
        for ket in generated.full_basis():
            expected = {bra: value/2 for bra, value in old.column(ket).items()}
            expected[ket] = expected.get(ket, 0)-4
            actual = generated.column(ket)
            self.assertTrue(all(sp.expand(actual.get(bra, 0)-expected.get(bra, 0)) == 0
                                for bra in actual.keys() | expected.keys()))
        self.assertEqual(example.check_all_columns(example.model_definition(2), 2, (2, 2))["column_count"], 256)

    def test_z3_face_matches_zero_oriented_flux_on_every_local_state(self):
        model = interpret(example.model_definition(3))
        space = model.spaces["Q"]
        for state in product(range(3), repeat=4):
            value = sum(sp.prod(space.matrix(f"Z{(sign*k) % 3}")[q, q]
                                for sign, q in zip((1, 1, -1, -1), state)) for k in range(3))/3
            self.assertEqual(sp.expand(value), int((state[0]+state[1]-state[2]-state[3]) % 3 == 0))

    def test_vertex_face_commutation_from_every_generated_overlap(self):
        # For Weyl products the full-space commutator is the character of
        # the incidence pairing. Read exponents from matrices, not ID names.
        for shape in ((2, 2), (2, 3)):
            model = interpret(example.model_definition(3, shape))
            exponents = {constant(example.character_value(3, k)): k for k in range(3)}
            vertex, face = [], []
            for term in model.terms:
                if term.source[0] not in ("vertices_1", "faces_1"):
                    continue
                vector = [0]*len(model.geometry.factors)
                is_vertex = term.source[0] == "vertices_1"
                for placement in term.operators:
                    matrix = model.spaces[placement.space].matrix(placement.operator)
                    exponent = (next(row for row in range(3) if matrix[row, 0] == 1)
                                if is_vertex else exponents[matrix[1, 1]])
                    vector[placement.factor] += exponent
                (vertex if is_vertex else face).append(vector)
            self.assertEqual((len(vertex), len(face)), (shape[0]*shape[1],)*2)
            for u, v in product(vertex, face):
                self.assertEqual(sum(a*b for a, b in zip(u, v)) % 3, 0)

    def test_generated_z3_terms_against_group_action_on_boundary_and_bulk_states(self):
        # These are a declared finite subset; full 6561-column qualification is
        # an explicit review run, not silently inferred from these controls.
        model = interpret(example.model_definition(3))
        states = {(0,)*8, (1,)*8, (2,)*8, (0, 1, 2, 0, 2, 1, 0, 2)}
        states.update(tuple(value if i == j else 0 for i in range(8))
                      for j in range(8) for value in (1, 2))
        for state in states:
            expected, actual = example.group_action(state, 3, (2, 2)), model.column(state)
            self.assertTrue(all(sp.expand(actual.get(bra, 0)-expected.get(bra, 0)) == 0
                                for bra in actual.keys() | expected.keys()))

    def test_orientation_and_missing_average_term_are_detectable(self):
        original = example.model_definition(3)
        changes = []
        wrong = deepcopy(original)
        wrong["terms"][1]["operators"][1][1] = "X1"
        changes.append(wrong)
        wrong = deepcopy(original)
        wrong["terms"] = [t for t in wrong["terms"] if t["id"] != "faces_2"]
        changes.append(wrong)
        wrong = deepcopy(original)
        wrong["terms"][4]["operators"][2][1] = "Z1"
        changes.append(wrong)
        for document in changes:
            with self.assertRaisesRegex(ValueError, "integer-group formula"):
                example.check_all_columns(document, 3, (2, 2))

    def test_review_scope_and_geometry_are_explicit(self):
        for order in (True, 1, 4, 2.0):
            with self.assertRaises(ValueError):
                example.model_definition(order)
        for shape in ((1, 2), (2, True), (2,), "22"):
            with self.assertRaises(ValueError):
                example.model_definition(3, shape)
        model = interpret(example.model_definition(3, (2, 3)))
        self.assertEqual(model.dimension, 3**12)
        # Definition alone creates no basis or matrix and has no test-size cap.
        self.assertEqual(len(model.geometry.factors), 12)


if __name__ == "__main__":
    unittest.main()
