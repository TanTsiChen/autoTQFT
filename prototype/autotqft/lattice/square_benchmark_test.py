"""Independent finite-matrix controls for square magnetic benchmark inputs.

Only the evaluator reads phase labels or reference spectra. Autonomous studies
receive the prepared physical contract, not these checks or their answers.
"""

from copy import deepcopy
import importlib.util
import math
from pathlib import Path
import unittest

import numpy as np
from scipy.linalg import eigh

from autotqft.lattice import interpret, load
from autotqft.lattice.numerical_input import prepare_numerical_study
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical.hamiltonian import Hamiltonian


ROOT = Path(__file__).resolve().parents[3] / 'harness/benchmarks/numerical/set-2'
SPEC = importlib.util.spec_from_file_location('square_inputs', ROOT / 'square_inputs.py')
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)


def one_particle_reference(model):
    """Symmetric-gauge image sum, then a local gauge change; no contract bonds.

    Magnetic boundary phases include the rectangular translation cocycle.
    Their Landau-gauge image is ordinary periodicity for even physical Lx.
    """
    points = [tuple(map(int, model.geometry.position(*factor)))
              for factor in model.geometry.factors]
    lx, ly = 2*model.geometry.shape[0], model.geometry.shape[1]
    periodic = model.geometry.periodic
    matrix = np.zeros((len(points), len(points)), dtype=np.complex128)
    for j, (xj, yj) in enumerate(points):
        for k, (xk, yk) in enumerate(points):
            for nx in range(-4, 5) if periodic[0] else [0]:
                for ny in range(-4, 5) if periodic[1] else [0]:
                    rx, ry = nx*lx, ny*ly
                    dx, dy = xk + rx - xj, yk + ry - yj
                    if dx == 0 and dy == 0:
                        continue
                    radial = (-1)**(dx + dy + dx*dy)*math.exp(-math.pi*(dx*dx + dy*dy)/4)
                    symmetric_phase = yj*dx - xj*dy
                    boundary_phase = rx*yk - ry*xk - rx*ry
                    gauge_phase = xj*yj - xk*yk
                    phase = (1, 1j, -1, -1j)[(symmetric_phase + boundary_phase + gauge_phase) % 4]
                    matrix[j, k] += radial*phase
    return matrix


def one_particle_contract(model):
    n = len(model.assignment)
    matrix = np.zeros((n, n), dtype=np.complex128)
    for j in range(n):
        ket = tuple(int(i == j) for i in range(n))
        for dest, value in model.column(ket).items():
            matrix[dest.index(1), j] = complex(value)
    return matrix


def many_body_reference(one_body, indices, dimensions):
    """Second quantization in explicit occupation coordinates, including images."""
    lookup = {int(k): i for i, k in enumerate(indices)}
    result = np.zeros((len(indices), len(indices)), dtype=np.complex128)
    for column, index in enumerate(indices):
        state = list(np.unravel_index(index, dimensions))
        for k, nk in enumerate(state):
            if nk == 0:
                continue
            intermediate = state.copy()
            intermediate[k] -= 1
            for j, nj in enumerate(intermediate):
                if nj + 1 == dimensions[j]:
                    continue
                out = intermediate.copy()
                out[j] += 1
                row = lookup[np.ravel_multi_index(tuple(out), dimensions)]
                result[row, column] += one_body[j, k]*math.sqrt(nk*(nj + 1))
    return result


class SquareMagneticInputs(unittest.TestCase):
    def test_periodic_images_open_boundaries_and_flat_band(self):
        for shape, periodic in [([2, 2], [True, True]), ([2, 4], [True, True]),
                                ([2, 5], [True, True]), ([3, 3], [True, True]),
                                ([2, 3], [True, False]), ([2, 3], [False, True]),
                                ([2, 3], [False, False])]:
            with self.subTest(shape=shape, periodic=periodic):
                source = builder.model(1)
                source['instance'].update(shape=shape, periodic=periodic)
                m = interpret(source)
                actual = one_particle_contract(m)
                reference = one_particle_reference(m)
                np.testing.assert_allclose(actual, reference, atol=2e-15, rtol=0)
                np.testing.assert_allclose(actual, actual.conj().T, atol=2e-15, rtol=0)
                if all(periodic):
                    nflux = math.prod(shape)
                    energies = eigh(actual, eigvals_only=True)
                    np.testing.assert_allclose(energies[:nflux], -1, atol=4e-15, rtol=0)
                    self.assertGreater(energies[nflux] - energies[0], .5)

    def test_gaussian_range_and_magnetic_plaquette(self):
        short, long = builder.model(1), builder.model(1, hopping_radius=8)
        a, b = [one_particle_contract(interpret(m)) for m in (short, long)]
        self.assertLess(np.linalg.norm(a - b, ord=np.inf), 2e-15)
        # Gaussian tail union bound outside the retained square, independent of size.
        line = sum(math.exp(-math.pi*j*j/4) for j in range(-32, 33))
        tail = 2*sum(math.exp(-math.pi*j*j/4) for j in range(7, 33))
        self.assertLess(2*line*tail, 2e-16)
        open_model = builder.model(1)
        open_model['instance'].update(shape=[2, 4], periodic=[False, False])
        m = interpret(open_model)
        matrix = one_particle_contract(m)
        points = [tuple(map(int, m.geometry.position(*factor))) for factor in m.geometry.factors]
        loop = [points.index(p) for p in [(1, 1), (2, 1), (2, 2), (1, 2)]]
        product = np.prod([matrix[loop[i], loop[(i+1) % 4]] for i in range(4)])
        self.assertAlmostEqual((product / abs(product)).real, -1)

    def test_joint_contract_finite_ladders_and_many_body_action(self):
        for case, cutoff in [('case-003', 1), ('case-015', 3), ('case-018', 2)]:
            with self.subTest(case=case):
                source = load(ROOT / case / 'model.json')
                scope = load(ROOT / case / 'physical_conditions.json')
                packet = prepare_numerical_study(source, scope)
                self.assertEqual(prepare_numerical_study(packet['model'], packet['physical_conditions']), packet)
                initial = interpret(packet['model'])
                self.assertEqual(resolve_charges(initial, packet['physical_conditions'])['target'], [3*cutoff])
                tiny = deepcopy(packet['model'])
                tiny['instance']['shape'] = [2, 2]
                m = interpret(tiny)
                charges = resolve_charges(m, packet['physical_conditions'])
                self.assertEqual(charges['target'], [2*cutoff])
                h = Hamiltonian(m)
                action, rows = h.sector(**charges)
                reference = many_body_reference(one_particle_reference(m), rows, h.basis.dimensions)
                probes = np.random.default_rng(13).normal(size=(len(rows), 3))
                probes = probes + 1j*np.random.default_rng(14).normal(size=probes.shape)
                np.testing.assert_allclose(action @ probes, reference @ probes, atol=3e-14, rtol=0)
                # On this two-row torus opposite images cancel the imaginary
                # hoppings. Larger/open samples retain genuinely complex hops.
                self.assertEqual(action.dtype, np.float64)
                np.testing.assert_allclose(reference.imag, 0, atol=2e-15, rtol=0)
                np.testing.assert_allclose(reference, reference.conj().T, atol=2e-15, rtol=0)
                # Exact k+1-body hard constraint; no extra onsite interaction.
                energies = eigh(reference, eigvals_only=True, subset_by_index=[0, cutoff+1])
                np.testing.assert_allclose(energies[:cutoff+1], -2*cutoff, atol=2e-14, rtol=0)
                # The thin two-row instance has extra zero modes. It is an
                # input/action control, not a topological-degeneracy oracle.
                larger = deepcopy(packet['model'])
                larger['instance']['shape'] = [2, 4]
                self.assertEqual(resolve_charges(interpret(larger), packet['physical_conditions'])['target'], [4*cutoff])

    def test_published_hardcore_four_by_four_spectrum(self):
        source = builder.model(1)
        source['instance']['shape'] = [2, 4]
        m = interpret(source)
        h = Hamiltonian(m)
        action, rows = h.sector(**resolve_charges(m, builder.conditions(1)))
        reference = many_body_reference(one_particle_reference(m), rows, h.basis.dimensions)
        probe = np.random.default_rng(15).normal(size=len(rows))
        np.testing.assert_allclose(action @ probe, reference @ probe, atol=2e-14, rtol=0)
        energies = eigh(reference, eigvals_only=True, subset_by_index=[0, 3])
        np.testing.assert_allclose(energies[:2], -4, atol=2e-14, rtol=0)
        # Fig. 2's quoted 0.566 t_nn is close, but does not reproduce to its
        # last printed digit here (0.56393). Do not manufacture agreement by
        # changing hoppings or treating that printed value as an exact oracle.
        self.assertGreater(energies[2] - energies[0], .25)


if __name__ == '__main__':
    unittest.main()
