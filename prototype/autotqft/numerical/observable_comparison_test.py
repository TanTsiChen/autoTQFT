"""Physical comparison controls, not a production observable classifier.

The small reference is a benchmark-set Hamiltonian. Dense diagonalization and
conversion to native MPS only qualify measurements; they do not qualify DMRG
state preparation or infer a phase from a chosen two-column frame.
"""

from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import unittest

import numpy as np
from scipy.linalg import eigh
import sympy as sp

from autotqft.lattice import interpret
from autotqft.lattice.couplings import Placement, Term
from autotqft.numerical import vectors
from autotqft.numerical.basis import ProductBasis, reorder_factors
from autotqft.numerical.hamiltonian import Hamiltonian, mpo


def measured_case(shape):
    """Produce independent exact-ket, matrix-free and native-MPS observations."""
    from tenpy.linalg import np_conserved as npc
    from tenpy.networks.mpo import MPOEnvironment
    from tenpy.networks.mps import MPS

    source = Path(__file__).resolve().parents[3]
    path = source/'harness/benchmarks/numerical/set-1/case-102/model.json'
    document = json.loads(path.read_text())
    document['instance']['shape'] = list(shape)
    model = interpret(document)
    h = Hamiltonian(model)
    basis = h.basis
    particles = int(np.prod(shape))//2
    action, rows = h.sector([[0, 1]]*len(basis.factors), [particles])
    matrix = action @ np.eye(len(rows), dtype=action.dtype)
    # Interpreter applies the original ordered operators to product kets;
    # it does not use the numerical tensor-product compiler.
    kets = list(model.full_basis())
    reference = np.asarray(model.matrix([kets[i] for i in rows]), np.complex128)
    np.testing.assert_allclose(matrix, reference, atol=2e-12, rtol=0)
    energy, columns = eigh(reference, subset_by_index=(0, 2))
    full = np.zeros((basis.dimension, 2), dtype=np.complex128)
    full[rows] = columns[:, :2]
    native = mpo(model)

    def as_mps(ray, sites):
        tensor = npc.Array.from_ndarray(
            ray.reshape(basis.dimensions), [s.leg for s in sites],
            labels=[f'p{i}' for i in range(len(sites))], cutoff=0.)
        return MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=1)

    states = [as_mps(full[:, j], native.H_MPO.sites) for j in range(2)]
    # Same operators at two translated positions; extra density probes are
    # absent from this Hamiltonian. IDs intentionally carry no physics.
    originals = [t for t in model.terms if t.source[0] == 't0'
                 and t.source[2][0] == 'r0' and not t.generated_adjoint]
    probes = []
    expected = {}
    for position, term in enumerate(originals[:2]):
        adjoint = next(t for t in model.terms
                       if t.source == term.source and t.generated_adjoint)
        hop = (term, adjoint)
        placements = tuple(Placement(p.factor, p.space, 'o2', p.winding)
                           for p in term.operators)
        density = Term(sp.Integer(1), placements, ('probe', 'density', position))
        for label, terms, family, scale in (
                ('a', hop, 'hamiltonian_hopping', 1),
                ('b', (density,), 'density_product', 1),
                ('c', (replace(density, coefficient=sp.Integer(4)),), 'density_product', 4),
                ('d', hop, 'hamiltonian_hopping', 1)):
            key = f'bond_{position}_{label}'
            probes.append((key, terms))
            expected[key] = {'family': family, 'scale': scale, 'position': position}

    changed = deepcopy(document)
    changed['reference_order']['axes'] = list(reversed(document['reference_order']['axes']))
    changed['reference_order']['basis'] = list(reversed(document['reference_order']['basis']))
    other = interpret(changed)
    other_basis = ProductBasis.from_model(other)
    order = [basis.factors.index(f) for f in other_basis.factors]
    # This changes tensor coordinates. vectors.permute instead describes an
    # active physical operation while retaining the original basis.
    permuted = reorder_factors(full, basis.dimensions, basis.parities, order)
    other_native = mpo(other)
    other_states = [as_mps(permuted[:, j], other_native.H_MPO.sites) for j in range(2)]
    observations = []
    for key, terms in probes:
        operator = replace(model, terms=tuple(terms))
        compiled = Hamiltonian(operator)
        projected = vectors.project(full, compiled.action() @ full, basis)['matrix']
        exact = np.asarray(operator.matrix([kets[i] for i in rows]), np.complex128)
        np.testing.assert_allclose(projected, columns[:, :2].conj().T @ exact @ columns[:, :2],
                                   atol=2e-12, rtol=0)
        native_operator = mpo(operator).H_MPO
        contracted = np.array([[MPOEnvironment(a, native_operator, b).full_contraction(0)
                                for b in states] for a in states])
        np.testing.assert_allclose(contracted, projected, atol=2e-12, rtol=0)
        remapped = tuple(replace(t, operators=tuple(replace(p, factor=order.index(p.factor))
                                                   for p in t.operators)) for t in terms)
        changed_operator = replace(other, terms=remapped)
        changed_native_operator = mpo(changed_operator).H_MPO
        changed_matrix = np.array([
            [MPOEnvironment(a, changed_native_operator, b).full_contraction(0)
             for b in other_states] for a in other_states])
        np.testing.assert_allclose(changed_matrix, projected, atol=2e-12, rtol=0)

        def record(selected, factors, result, representation):
            return {'id': key, 'representation': representation,
                    'terms': [{'coefficient': [float(complex(t.coefficient).real),
                                               float(complex(t.coefficient).imag)],
                               'source': t.source,
                               'operators': [{'factor': p.factor, 'space': p.space,
                                              'operator': p.operator, 'winding': p.winding,
                                              'adjoint': p.adjoint} for p in t.operators]}
                              for t in selected],
                    'physical_factors': factors,
                    'matrix': {'real': result.real.tolist(), 'imag': result.imag.tolist()}}

        observations += [record(terms, basis.factors, projected, 'ED'),
                         record(terms, basis.factors, contracted, 'native_MPS'),
                         record(remapped, other_basis.factors, changed_matrix, 'native_MPS_reordered')]
    return {'model': document, 'changed_order_model': changed, 'particles': particles,
            'energies': energy.tolist(), 'selected_columns': [0, 1],
            'observations': observations}, expected


class ObservableComparison(unittest.TestCase):
    def test_actual_operators_survive_size_order_and_native_representation(self):
        for shape in ((2, 2), (2, 3)):
            with self.subTest(shape=shape):
                measured, expected = measured_case(shape)
                records = {r['id']: r for r in measured['observations'] if r['representation'] == 'ED'}
                def matrix(key):
                    m = records[key]['matrix']
                    return np.array(m['real']) + 1j*np.array(m['imag'])
                for position in range(2):
                    a, b, c, d = [f'bond_{position}_{s}' for s in 'abcd']
                    np.testing.assert_allclose(matrix(a), matrix(d), atol=2e-12, rtol=0)
                    np.testing.assert_allclose(matrix(c), 4*matrix(b), atol=2e-12, rtol=0)
                    self.assertGreater(np.linalg.norm(matrix(a)-matrix(b)), 1e-3)
                    self.assertNotEqual(expected[a]['family'], expected[b]['family'])
                self.assertEqual(len(records), 8)
                self.assertEqual({len(t['operators']) for r in records.values() for t in r['terms']}, {2})


if __name__ == '__main__':
    unittest.main()
