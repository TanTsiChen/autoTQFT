"""Boundary controls for the selected category-to-lattice design example."""

from copy import deepcopy
import json
import unittest

import sympy as sp

from .expressions import load
from .model import interpret
from .target_handoff_example import EXAMPLES, check_model_and_request, derive_pointed_data, region_binding


class TargetHandoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.targets = json.loads((EXAMPLES / "pointed-target-proposal-input.json").read_text())["targets"]
        cls.model = load(EXAMPLES / "toric-code-lattice-model.json")
        cls.request = json.loads((EXAMPLES / "pointed-target-study-request.json").read_text())

    def inputs(self, index=0):
        target = self.targets[index]
        return deepcopy(target["complete_presentation"]), {
            "body": {"matrix": target["construction_coordinates"]["sign_bicharacter_matrix"]}}

    def test_same_s_does_not_determine_twists_or_constructor(self):
        a, b = [derive_pointed_data(*self.inputs(i)) for i in range(2)]
        self.assertEqual(a["normalized_S"], b["normalized_S"])
        self.assertEqual(a["fusion_table"], b["fusion_table"])
        self.assertNotEqual(sorted(a["twists"]), sorted(b["twists"]))
        self.assertEqual([a["chiral_central_charge_mod_8"], b["chiral_central_charge_mod_8"]], [0, 4])
        self.assertEqual([len(a["lagrangian_subgroups_in_this_pointed_profile"]),
                          len(b["lagrangian_subgroups_in_this_pointed_profile"])], [2, 0])

    def test_complete_braided_input_can_lack_modularity(self):
        spec, parameter = self.inputs()
        spec["R"] = {key: {"rat": [1, 1]} for key in spec["R"]}
        parameter["body"]["matrix"] = [[0, 0], [0, 0]]
        with self.assertRaisesRegex(ValueError, "not nondegenerate"):
            derive_pointed_data(spec, parameter)

    def test_tee_uses_output_dimension_and_does_not_discriminate_pair(self):
        data = [derive_pointed_data(*self.inputs(i)) for i in range(2)]
        for item in data:
            gamma = item["topological_entanglement_entropy"]["gamma_nats"]
            self.assertEqual(gamma, {"log_base": "e", "argument": 2})
            self.assertEqual(gamma["argument"]**2, sum(d*d for d in item["quantum_dimensions"]))
        self.assertEqual(data[0]["topological_entanglement_entropy"], data[1]["topological_entanglement_entropy"])
        self.assertNotEqual(data[0]["twists"], data[1]["twists"])

    def test_entropy_request_remains_valid_without_modular_followup(self):
        request = deepcopy(self.request)
        request["stages"] = [stage for stage in request["stages"] if stage["id"] != "target_discrimination"]
        entropy = next(stage for stage in request["stages"] if stage["id"] == "topological_entanglement")
        self.assertIsNone(entropy["method"])
        self.assertEqual(entropy["execution_status"], "REQUEST_NOT_RUN")
        result = check_model_and_request(self.model, request)
        self.assertEqual([item["coefficient_matrix_shape"] for item in result["region_bindings"]], [[4, 64], [4, 64]])
        self.assertEqual(result["entropies_measured"], 0)

    def test_model_handoff_does_not_require_an_entropy_request(self):
        request = deepcopy(self.request)
        request["stages"] = [stage for stage in request["stages"]
                             if stage["id"] not in {"region_entropy_conformance", "topological_entanglement"}]
        result = check_model_and_request(self.model, request)
        self.assertEqual(result["region_bindings"], [])
        self.assertEqual(result["eigensolves"], 0)

    def test_region_keys_are_literal_sets_of_physical_factors(self):
        model = interpret(self.model)
        region = [[[0, 0], "h"], [[1, 0], "h"]]
        binding = region_binding(model, region)
        self.assertEqual(binding["region_reference_indices"], [0, 2])
        self.assertEqual(binding, region_binding(model, list(reversed(region))))
        for invalid in ([region[0], region[0]], [[[2, 0], "h"]], [[[0, 0], "unknown"]],
                        [[[False, 0], "h"]], ["first_two_sites"]):
            with self.subTest(region=invalid), self.assertRaises(ValueError):
                region_binding(model, invalid)

    def test_physical_region_survives_backend_order_change(self):
        model = interpret(self.model)
        region = [[[0, 0], "h"], [[0, 0], "v"]]
        binding = region_binding(model, region)
        # Synthetic pure state entangling two horizontal edges; no eigenproblem or target input.
        zero = (0,)*8
        pair = (1, 0, 1, 0, 0, 0, 0, 0)
        coefficients = {zero: sp.Integer(1), pair: sp.I}

        def reduced_state(entries, indices):
            complement = [i for i in range(8) if i not in indices]
            matrix = sp.zeros(4, 64)
            for ket, value in entries.items():
                row = sum(ket[i]*2**(len(indices)-j-1) for j, i in enumerate(indices))
                column = sum(ket[i]*2**(len(complement)-j-1) for j, i in enumerate(complement))
                matrix[row, column] = value
            return matrix*matrix.H/2

        expected = reduced_state(coefficients, binding["region_reference_indices"])
        permutation = [i for direction in ("h", "v") for i, factor in enumerate(model.geometry.factors)
                       if factor[1] == direction]
        native = {tuple(ket[i] for i in permutation): value for ket, value in coefficients.items()}
        native_region = [permutation.index(i) for i in binding["region_reference_indices"]]
        self.assertEqual(native_region, [0, 4])
        self.assertEqual(reduced_state(native, native_region), expected)
        self.assertEqual(expected, sp.diag(sp.Rational(1, 2), 0, sp.Rational(1, 2), 0))
        wrong = reduced_state(native, [0, 1])
        self.assertEqual((expected.rank(), wrong.rank()), (2, 1))

    def test_state_batch_and_entropy_conventions_are_explicit(self):
        for field, value in (("kind", "density_matrix"), ("axes", ["state", "basis_row"]),
                             ("basis", "unspecified_consumer_basis")):
            with self.subTest(field=field):
                request = deepcopy(self.request)
                request["numerical_input_policy"]["state_output"][field] = value
                with self.assertRaisesRegex(ValueError, "state-output convention"):
                    check_model_and_request(self.model, request)
        request = deepcopy(self.request)
        stage = next(item for item in request["stages"] if item["id"] == "region_entropy_conformance")
        stage["entropy_definition"]["normalization"] = "per_factor"
        with self.assertRaisesRegex(ValueError, "entropy definition"):
            check_model_and_request(self.model, request)

    def test_archived_coordinates_cannot_override_actual_r(self):
        spec, parameter = self.inputs()
        _, wrong_parameter = self.inputs(1)
        with self.assertRaisesRegex(ValueError, "Stored R disagrees"):
            derive_pointed_data(spec, wrong_parameter)

    def test_labels_have_no_reserved_scientific_meaning(self):
        spec, parameter = self.inputs()
        original = derive_pointed_data(spec, parameter)
        names = dict(zip(spec["labels"], ["vac", "u", "v", "uv"]))
        spec["labels"] = [names[x] for x in spec["labels"]]
        spec["unit"] = names[spec["unit"]]
        spec["N"] = [[names[a], names[b], names[c], n] for a, b, c, n in spec["N"]]
        for kind in ("F", "R"):
            spec[kind] = {"|".join(names[x] for x in key.split("|")): value for key, value in spec[kind].items()}
        renamed = derive_pointed_data(spec, parameter)
        for key in ("normalized_S", "twists", "R_table", "z_vec_z2_matches_complete_nfr_in_declared_gauge"):
            self.assertEqual(original[key], renamed[key])

    def test_model_operator_mutation_is_detected(self):
        model = deepcopy(self.model)
        model["terms"][0]["operators"][0][1] = "Z"
        with self.assertRaisesRegex(ValueError, "Source action mismatch"):
            check_model_and_request(model, self.request)

    def test_target_dependent_solver_input_is_rejected(self):
        for prediction in ("expected_ground_space_dimension", "gamma_nats"):
            with self.subTest(prediction=prediction):
                request = deepcopy(self.request)
                request["numerical_input_policy"]["target_data_available_to_solver"] = [prediction]
                with self.assertRaisesRegex(ValueError, "Target predictions entered"):
                    check_model_and_request(self.model, request)


if __name__ == "__main__":
    unittest.main()
