"""Analytic local, entanglement and fermionic-partition controls."""

from dataclasses import replace
import math
from pathlib import Path
import unittest
import numpy as np
from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.realization import observables as obs, dense_reference as dense, spectral_window

ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"
SCREEN_POLICY = {"multiplet_ratio_max": 0.1}


def two_spins():
    document = load(EXAMPLES / "binary-cell.json")
    document["instance"]["shape"] = [1, 1]
    document["local_spaces"]["Q"]["operators"] = {
        "Z": {"matrix": [[1, 0], [0, -1]]}, "X": {"matrix": [[0, 1], [1, 0]]}}
    document["terms"] = [{"id": "zz", "domain": "cells", "coefficient": -1,
                          "operators": [["Q", "Z", "a"], ["Q", "Z", "b"]]}]
    return document



class ObservablesTest(unittest.TestCase):
    def test_symmetry_breaking_is_visible_under_subspace_rotation(self):
        result = dense.solve(two_spins(), max_dimension=4, tolerance=1e-9)
        self.assertEqual(spectral_window.screen(result.summary(), SCREEN_POLICY)["candidate_q"], [2])
        original = obs.local_diagnostics(result, [2])["manifolds"][0]
        states = result.states.copy()
        states[:, :2] = states[:, :2] @ (np.array([[1, 1], [1, -1]])/np.sqrt(2))
        rotated = obs.local_diagnostics(replace(result, states=states), [2])["manifolds"][0]
        self.assertAlmostEqual(original["maximum_onsite_scalar_deviation"], .5)
        self.assertAlmostEqual(rotated["maximum_onsite_scalar_deviation"], .5)
        # The GHZ basis has equal diagonal expectations; the full matrices
        # still expose the local operator through its off-diagonal entries.
        projected = rotated["onsite"][0]["projected_matrix"]["real"]
        self.assertAlmostEqual(projected[0][0], projected[1][1])
        self.assertGreater(abs(projected[0][1]), .49)
        self.assertTrue(any(abs(x["connected"]-.25) < 1e-12 for x in original["connected_correlations"]))


    def test_bell_entropy_is_total_and_not_TEE_or_a_chiral_estimate(self):
        document = two_spins()
        document["terms"].append({"id": "xx", "domain": "cells", "coefficient": -1,
                                  "operators": [["Q", "X", "a"], ["Q", "X", "b"]]})
        result = dense.solve(document, max_dimension=4, tolerance=1e-9)
        measured = obs.ordinary_entanglement(result, [1])
        record = measured["regions"][0]["states"][0]
        self.assertAlmostEqual(record["entropy_nats"], math.log(2))
        np.testing.assert_allclose(record["schmidt_probabilities"], [.5, .5])
        self.assertIsNone(measured["gamma"])
        self.assertIsNone(measured["chiral_central_charge"])
        self.assertFalse(obs.local_diagnostics(result, [1])["manifolds"][0]["local_indistinguishability_test_informative"])


    def test_graded_physical_region_differs_from_ungraded_axis_permutation(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["local_spaces"]["Q"]["parity"] = [1, -1]
        model = interpret(document)  # Four factors in physical order.
        state = np.zeros((16, 1), complex)
        for bits in ((0, 0, 0, 0), (0, 1, 0, 1), (1, 0, 1, 0), (1, 1, 1, 1)):
            state[int("".join(map(str, bits)), 2), 0] = .5
        actual = obs.subsystem_columns(model, state, [0, 2])[:, :, 0]
        expected = np.zeros((4, 4), complex)
        for index, amplitude in enumerate(state[:, 0]):
            b = tuple((index >> shift) & 1 for shift in (3, 2, 1, 0))
            expected[2*b[0]+b[2], 2*b[1]+b[3]] = amplitude*(-1)**(b[1]*b[2])
        np.testing.assert_array_equal(actual, expected)
        ungraded = state.reshape(2, 2, 2, 2).transpose(0, 2, 1, 3).reshape(4, 4)
        self.assertFalse(np.array_equal(actual, ungraded))
        self.assertEqual(np.linalg.matrix_rank(ungraded), 1)
        self.assertEqual(np.linalg.matrix_rank(actual), 2)
        self.assertEqual(len(obs.onsite_basis(model.spaces[model.assignment[0]])[0]), 2)


    def test_region_membership_uses_cell_coordinates_not_a_prefix_of_sites(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["instance"]["shape"] = [2, 2]
        model = interpret(document)
        regions = obs.entropy_regions(model)
        self.assertEqual(len(regions), 2)
        for region in regions:
            expected = [i for i, (cell, _) in enumerate(model.geometry.factors) if cell[region["axis"]] < 1]
            self.assertEqual(region["factor_indices"], expected)
        self.assertNotEqual(regions[0]["factor_indices"], regions[1]["factor_indices"])


    def test_toric_reference_is_locally_scalar_but_not_admitted_as_a_phase(self):
        document = load(EXAMPLES / "edge-qubits.json")
        result = dense.solve(document, max_dimension=256, tolerance=1e-9)
        measured = {"spectrum": spectral_window.screen(result.summary(), SCREEN_POLICY),
                    "local": obs.local_diagnostics(result, [4]),
                    "entanglement": obs.ordinary_entanglement(result, [4])}
        self.assertEqual(measured["spectrum"]["candidate_q"], [4])
        self.assertLess(measured["local"]["manifolds"][0]["maximum_onsite_scalar_deviation"], 1e-12)
        self.assertIsNone(measured["entanglement"]["gamma"])
