"""Focused controls for the Deligne-product constructor."""

from __future__ import annotations

import unittest

from autotqft.search import pointed_bicharacter as POINTED
from autotqft.search import stacked_scalar as STACKED
from autotqft.verification import scalar_spec as SPEC


def _v4(index):
    return POINTED.construct(POINTED.all_parameters()[index])["body"]["spec"]


class StackedScalarTest(unittest.TestCase):
    def test_product_of_two_pointed_v4_is_complete_rank_sixteen(self):
        left, right = _v4(0), _v4(1)
        parameter = STACKED.build_parameter("finite-symmetry-verified-category-sha256-" + "a" * 64, left,
                                            "finite-symmetry-verified-category-sha256-" + "b" * 64, right)
        construction = STACKED.construct(parameter)
        spec = construction["body"]["spec"]
        SPEC.validate_complete(spec)
        self.assertEqual(len(spec["labels"]), 16)
        self.assertEqual(spec["unit"], "0*0")
        self.assertEqual(len(spec["N"]), 256)
        self.assertEqual(len(spec["F"]), 15 ** 3)
        self.assertEqual(len(spec["R"]), 15 ** 2)
        # A braiding coordinate is the product of the factor coordinates.
        self.assertEqual(spec["R"]["e12*e12|e12*e12|0*0"]["rat"][0], left["R"]["e12|e12|0"]["rat"][0] * right["R"]["e12|e12|0"]["rat"][0])
        # Deterministic: same inputs give the same construction id.
        self.assertEqual(STACKED.construct(parameter)["construction_id"], construction["construction_id"])
        STACKED.validate_construction(construction, parameter=parameter)

    def test_non_rational_or_incomplete_factor_is_refused(self):
        left = _v4(0)
        broken = dict(left); broken["R"] = dict(left["R"]); broken["R"]["e12|e12|0"] = {"root": {"poly": [1, 0, 1], "index": 0}}
        with self.assertRaises(ValueError):
            STACKED.build_parameter("finite-symmetry-verified-category-sha256-" + "a" * 64, broken,
                                    "finite-symmetry-verified-category-sha256-" + "b" * 64, left)
        incomplete = dict(left); incomplete["F"] = dict(list(left["F"].items())[:-1])
        with self.assertRaises(ValueError):
            STACKED.build_parameter("finite-symmetry-verified-category-sha256-" + "a" * 64, incomplete,
                                    "finite-symmetry-verified-category-sha256-" + "b" * 64, left)

    def test_tampered_parameter_identity_is_refused(self):
        parameter = STACKED.build_parameter("finite-symmetry-verified-category-sha256-" + "a" * 64, _v4(0),
                                            "finite-symmetry-verified-category-sha256-" + "b" * 64, _v4(0))
        tampered = dict(parameter); tampered["body"] = dict(parameter["body"]); tampered["body"]["pair_code"] = "0" * 64
        with self.assertRaises(ValueError):
            STACKED.validate_parameter(tampered)


if __name__ == "__main__":
    unittest.main()
