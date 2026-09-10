"""Exact controls for the supported physical interpretation, without eigensolves."""

from copy import deepcopy
from fractions import Fraction
import unittest

from autotqft.realization.tqft_interpretation import derive_pointed_v4, pointed_v4_genus_dimension
from autotqft.search import pointed_bicharacter, pointed_quadratic


def presentation(code):
    parameter = next(p for p in pointed_bicharacter.all_parameters()
                     if p["body"]["matrix_code"] == code)
    return pointed_bicharacter.construct(parameter)["body"]["spec"]


class TQFTInterpretationTest(unittest.TestCase):
    def test_all_eight_supported_points_keep_distinct_twist_information(self):
        counts = {0: 0, 4: 0}
        for parameter in pointed_bicharacter.all_parameters():
            result = derive_pointed_v4(pointed_bicharacter.construct(parameter)["body"]["spec"])
            self.assertEqual(result["status"], "interpreted")
            data = result["derived_data"]
            matrix = parameter["body"]["matrix"]
            # Independent character evaluation from the constructor's explicit
            # F2 coordinates, rather than deriving twists from the stored R table.
            expected_twists = [(-1)**sum(((a >> i) & 1)*matrix[i][j]*((a >> j) & 1)
                                        for i in range(2) for j in range(2)) for a in range(4)]
            self.assertEqual(data["twists"], expected_twists)
            self.assertEqual(data["total_quantum_dimension"], 2)
            self.assertEqual(data["transparent_simple_objects"], [data["unit"]])
            self.assertIsNone(data["absolute_chiral_central_charge"])
            self.assertEqual(data["topological_entanglement_entropy"]["gamma_nats"],
                             {"log_base": "e", "argument": 2})
            counts[data["chiral_central_charge_mod_8"]] += 1
        self.assertEqual(counts, {0: 6, 4: 2})

    def test_toric_and_three_fermion_data_are_not_interchangeable(self):
        toric = derive_pointed_v4(presentation("0010"))["derived_data"]
        chiral = derive_pointed_v4(presentation("1011"))["derived_data"]
        self.assertEqual(toric["twists"], [1, 1, 1, -1])
        self.assertEqual(chiral["twists"], [1, -1, -1, -1])
        self.assertEqual(len(toric["lagrangian_subgroups_in_this_profile"]), 2)
        self.assertEqual(chiral["lagrangian_subgroups_in_this_profile"], [])
        self.assertEqual(toric["closed_surface_ground_space"], chiral["closed_surface_ground_space"])
        self.assertEqual(toric["normalized_S"], chiral["normalized_S"])
        expected_s = [[1, 1, 1, 1], [1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]]
        actual_s = [[Fraction(*x["rational"]) for x in row] for row in toric["normalized_S"]]
        self.assertEqual(actual_s, [[Fraction(x, 2) for x in row] for row in expected_s])

    def test_labels_and_unit_position_do_not_choose_the_interpretation(self):
        original = presentation("0010")
        old_labels = original["labels"]
        names = dict(zip(old_labels, ["vac", "alpha", "beta", "gamma"]))
        changed = deepcopy(original)
        order = [3, 0, 2, 1]
        changed["labels"] = [names[old_labels[i]] for i in order]
        changed["unit"] = names[original["unit"]]
        changed["N"] = [[names[a], names[b], names[c], n] for a, b, c, n in original["N"]]
        for kind in ("F", "R"):
            changed[kind] = {"|".join(names[x] for x in key.split("|")): value
                             for key, value in original[kind].items()}
        data = derive_pointed_v4(changed)["derived_data"]
        self.assertEqual(data["vacuum_index"], 1)
        self.assertEqual(data["twists"], [-1, 1, 1, 1])
        self.assertEqual(data["labels"], changed["labels"])

    def test_transparent_and_non_bicharacter_inputs_do_not_get_modular_predictions(self):
        trivial = presentation("0010")
        trivial["R"] = {k: {"rat": [1, 1]} for k in trivial["R"]}
        result = derive_pointed_v4(trivial)
        self.assertEqual(result["status"], "inapplicable")
        self.assertEqual(result["diagnostics"]["transparent_simple_objects"], trivial["labels"])
        self.assertIsNone(result["derived_data"])
        broken = presentation("0010")
        key = next(iter(broken["R"]))
        broken["R"][key] = {"rat": [-broken["R"][key]["rat"][0], 1]}
        result = derive_pointed_v4(broken)
        self.assertEqual(result["status"], "inapplicable")
        self.assertIn("bicharacter", result["reason"])

    def test_nontrivial_associator_remains_outside_the_selected_profile(self):
        parameter = pointed_quadratic.V4.build_parameter([1, 3], 1)
        spec = pointed_quadratic.V4.construct(parameter)["body"]["spec"]
        result = derive_pointed_v4(spec)
        self.assertEqual(result["status"], "unsupported")
        self.assertIsNone(result["derived_data"])
        self.assertIn("F=1", result["reason"])

    def test_general_genus_prediction_has_no_finite_lattice_exactness_claim(self):
        for genus, expected in ((0, 1), (1, 4), (2, 16), (5, 1024)):
            self.assertEqual(pointed_v4_genus_dimension(genus), expected)
        for invalid in (-1, True, 1.0, "1"):
            with self.assertRaises(ValueError):
                pointed_v4_genus_dimension(invalid)
        data = derive_pointed_v4(presentation("0010"))["derived_data"]
        self.assertEqual(data["closed_surface_ground_space"]["finite_lattice_exact_degeneracy"], "not_implied")


if __name__ == "__main__":
    unittest.main()
