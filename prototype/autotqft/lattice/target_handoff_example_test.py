"""Boundary controls for the selected category-to-lattice design example."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

import sympy as sp

from .expressions import load
from .model import interpret
from autotqft.realization.reference_study import bit_action, derive_pointed_data, require
from .expressions import constant


EXAMPLES = Path(__file__).resolve().parents[3] / "docs/design/examples"


def region_binding(model, region):
    """Resolve one finite-factor region for the study request; no state extraction."""
    require(isinstance(region, list), "Region factors must be an explicit list.")
    members = []
    for item in region:
        require(isinstance(item, list) and len(item) == 2 and isinstance(item[0], list)
                and len(item[0]) == model.geometry.dimension
                and all(type(x) is int for x in item[0]) and isinstance(item[1], str),
                "Malformed region factor key.")
        factor = (tuple(item[0]), item[1])
        require(factor in model.geometry.index, "Unknown region factor; use representative keys.")
        members.append(model.geometry.index[factor])
    require(len(members) == len(set(members)), "Duplicate region factor.")
    region_indices = sorted(members)
    complement_indices = [i for i in range(len(model.assignment)) if i not in members]
    dimensions = [model.spaces[name].dimension for name in model.assignment]
    require(all(d is not None for d in dimensions), "This state-output example requires finite local dimensions.")
    return {"reference_factor_order": model.geometry.factors, "local_dimensions": dimensions,
            "region_reference_indices": region_indices, "complement_reference_indices": complement_indices,
            "coefficient_matrix_shape": [int(sp.prod(dimensions[i] for i in indices))
                                         for indices in (region_indices, complement_indices)],
            "product_dimension": model.dimension}


def check_model_and_request(model_document, request):
    require(request["numerical_input_policy"]["target_data_available_to_solver"] == [], "Target predictions entered numerical input.")
    require(request["numerical_input_policy"]["implementation"] is None, "This design example must not claim a selected solver.")
    output = request["numerical_input_policy"]["state_output"]
    require(output["kind"] == "pure_state_columns" and output["basis"] == "model_reference_product_basis"
            and output["axes"] == ["basis_row", "state"], "Wrong state-output convention for this example.")
    counts = []
    for point, parameters in request["parameter_points"].items():
        document = deepcopy(model_document)
        document["instance"]["parameters"] = parameters
        model = interpret(document)
        for ket in model.full_basis():
            expected = bit_action(ket, model.geometry.shape, {k: constant(v) for k, v in parameters.items()}, model.geometry.factors)
            require(model.column(ket) == expected, f"Source action mismatch at {point}.")
        counts.append({"point": point, "complete_columns_checked": model.dimension, "shape": model.geometry.shape})
    stages = set()
    stage_specs = {}
    instances = []
    regions = []
    for stage in request["stages"]:
        require(set(stage["depends_on"]) <= stages and stage["id"] not in stages, "Invalid stage dependency.")
        stages.add(stage["id"])
        for instance in stage.get("instances", []):
            document = deepcopy(model_document)
            document["instance"]["shape"] = instance["shape"]
            document["instance"]["parameters"] = request["parameter_points"][instance["point"]]
            model = interpret(document)  # Count only; no larger basis/matrix construction.
            instances.append({"stage": stage["id"], **instance, "dimension": model.dimension})
        if stage["kind"] == "ordinary_region_entropy_conformance":
            require(stage["source_stage"] in stage["depends_on"] and stage["source_stage"] in stage_specs,
                    "Region request lacks its source-stage dependency.")
            require(stage["states"] == "all_returned_individually" and stage["complement"] == "all_other_model_factors",
                    "Wrong state or complement convention for this example.")
            require(stage["entropy_definition"] == {"type": "von_Neumann", "log_base": "e", "unit": "nat",
                                                    "normalization": "total_subsystem_entropy"},
                    "Wrong ordinary entropy definition for this example.")
            for instance in stage_specs[stage["source_stage"]]["instances"]:
                document = deepcopy(model_document)
                document["instance"]["shape"] = instance["shape"]
                document["instance"]["parameters"] = request["parameter_points"][instance["point"]]
                binding = region_binding(interpret(document), stage["region_factors"])
                regions.append({"stage": stage["id"], "source_stage": stage["source_stage"], **instance, **binding})
        stage_specs[stage["id"]] = stage
    return {"action_comparisons": counts, "planned_instances": instances, "region_bindings": regions,
            "eigensolves": 0, "entropies_measured": 0}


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
