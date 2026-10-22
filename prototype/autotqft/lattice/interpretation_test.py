"""Independent source-action and adversarial checks of the lattice interpreter.

The source oracles below implement the displayed formulas in the square
example and the pinned hu honeycomb/Bose-Hubbard examples. They do not consume
resolved terms, geometry records or the interpreter's local actions.
"""

from collections import defaultdict
from copy import deepcopy
from itertools import combinations, product
import json
from pathlib import Path
import tempfile
import unittest

import sympy as sp

from autotqft.lattice.expressions import DefinitionError, check, constant, evaluate, load
from autotqft.lattice.geometry import Geometry, expand_domain, resolve_domains
from autotqft.lattice.couplings import resolve_fields, resolve_terms
from autotqft.lattice.model import interpret, resolve_spaces, assign_spaces
from autotqft.lattice.operators import LocalSpace, matrix_equal, standard_local_space
from autotqft.lattice.render import render


EXAMPLES = Path(__file__).resolve().parents[3] / "docs/design/examples"


def cleaned(values):
    return {ket: sp.expand(value) for ket, value in values.items() if sp.expand(value) != 0}


def bit_action(bits, site, creation):
    occupied = bool(bits & (1 << site))
    if occupied == creation:
        return None
    sign = (-1)**((bits & ((1 << site)-1)).bit_count())
    return bits ^ (1 << site), sign


def fermion_source(state, monomials, diagonal):
    bits = sum(value << site for site, value in enumerate(state))
    result = defaultdict(lambda: sp.Integer(0))
    result[state] += diagonal(state)
    for coefficient, operators in monomials:
        current, amplitude = bits, coefficient
        for site, creation in reversed(operators):
            step = bit_action(current, site, creation)
            if step is None:
                amplitude = 0
                break
            current, sign = step
            amplitude *= sign
        if amplitude != 0:
            ket = tuple((current >> site) & 1 for site in range(len(state)))
            result[ket] += amplitude
    return cleaned(result)


def square_source(state, twist=False):
    terms = []
    for y in range(2):
        for x in range(3):
            u = x+3*y
            tx = 1+sp.Rational(x, 5)+sp.Rational(y, 7)+sp.I*sp.Rational(1+x+2*y, 13)
            ty = 2+sp.Rational(x, 11)+sp.Rational(y, 17)+sp.I*sp.Rational(2+2*x+y, 19)
            for v, coefficient, crosses in [((x+1) % 3+3*y, -tx, x == 2), (x+3*((y+1) % 2), -ty, False)]:
                if twist and crosses:
                    coefficient *= -sp.I
                terms += [(coefficient, [(u, True), (v, False)]),
                          (sp.conjugate(coefficient), [(v, True), (u, False)])]
    xi = [sp.Rational(-1, 2), sp.Rational(1, 3), sp.Rational(-1, 5),
          sp.Rational(2, 5), sp.Rational(-1, 7), sp.Rational(1, 11)]

    def diagonal(q):
        return sum((sp.Rational(1, 5)+sp.Rational(2, 3)*xi[i])*q[i] for i in range(6))+sp.Rational(3, 7)*q[0]*q[5]

    return fermion_source(state, terms, diagonal)


def honeycomb_source(state):
    def index(x, y, a):
        return 2*((x % 3)+3*(y % 3))+a

    terms = []
    for x in range(3):
        for y in range(3):
            for (dx, dy), weight in zip([(0, 0), (-1, 0), (0, -1)], [1, 2, 3]):
                u, v = index(x, y, 0), index(x+dx, y+dy, 1)
                terms += [(-weight, [(v, True), (u, False)]), (-weight, [(u, True), (v, False)])]
            for a, offsets, weights, denominators in [
                (0, [(1, 0), (0, -1), (-1, 1)], [1, 2, 3], [5, 7, 11]),
                (1, [(1, -1), (-1, 0), (0, 1)], [5, 7, 11], [13, 17, 19]),
            ]:
                for (dx, dy), weight, denominator in zip(offsets, weights, denominators):
                    u, v = index(x, y, a), index(x+dx, y+dy, a)
                    coefficient = sp.Rational(weight, 5)*sp.exp(sp.I*sp.pi/denominator)
                    terms += [(coefficient, [(v, True), (u, False)]),
                              (sp.conjugate(coefficient), [(u, True), (v, False)])]
    return fermion_source(state, terms, lambda q: sp.Rational(2, 7)*sum((-1)**i*n for i, n in enumerate(q)))


def boson_source(state, interaction):
    q = tuple(n[0] for n in state)
    result = defaultdict(lambda: sp.Integer(0))
    result[state] = sum(sp.Rational(interaction, 2)*n*(n-1)-sp.Rational(1, 4)*n for n in q)
    for x in range(3):
        for y in range(3):
            source = x+3*y
            for destination, t in [((x+1) % 3+3*y, 1), (x+3*((y+1) % 3), 2)]:
                for u, v in [(source, destination), (destination, source)]:
                    if q[u]:
                        new = list(q)
                        new[u] -= 1
                        new[v] += 1
                        result[tuple((n,) for n in new)] -= t*sp.sqrt(q[u]*(q[v]+1))
    return cleaned(result)


def finite_occupations(modes, particles):
    if modes == 1:
        yield (particles,)
    else:
        for n in range(particles, -1, -1):
            for tail in finite_occupations(modes-1, particles-n):
                yield (n, *tail)


class SourceActions(unittest.TestCase):
    def test_xiao_edge_qubits_and_hu_diagonal_worker(self):
        # Source formulas: xiao 956ebb0e dmrg_toric_code.jl and hu
        # 7c6329ed planned_execution_summary.jl; see the consumer review.
        document = {
            "format": "lattice-model-candidate-1", "units": {"energy": "E0", "length": "a"},
            "lattice": {"vectors": [[1, 0], [0, 1]], "basis": [
                {"id": "h", "position": [0.5, 0]}, {"id": "v", "position": [0, 0.5]}]},
            "local_spaces": {"Q": {"basis": {"states": [0, 1]}, "operators": {
                "X": {"matrix": [[0, 1], [1, 0]]}, "Z": {"matrix": [[1, 0], [0, -1]]},
                "n": {"matrix": [[0, 0], [0, 1]]}}}},
            "assignment": {"h": "Q", "v": "Q"}, "domains": {}, "terms": [],
            "instance": {"shape": [2, 2], "periodic": [True, True]},
        }
        for name, op, coefficient, members in [
            ("star", "X", -2, [("h", [0, 0]), ("h", [-1, 0]), ("v", [0, 0]), ("v", [0, -1])]),
            ("face", "Z", -3, [("h", [0, 0]), ("v", [1, 0]), ("h", [0, 1]), ("v", [0, 0])]),
        ]:
            slots = [str(i) for i in range(4)]
            document["domains"][name] = {"members": slots, "patterns": [{"id": "row", "members": {
                slot: {"basis": basis, "offset": offset} for slot, (basis, offset) in zip(slots, members)}}]}
            document["terms"].append({"id": name, "domain": name, "coefficient": coefficient,
                                      "operators": [["Q", op, slot] for slot in slots]})
        model = interpret(document)
        self.assertEqual((model.dimension, len(model.terms)), (256, 8))

        def index(x, y, edge):
            return 2*((x % 2)+2*(y % 2))+edge

        # Bit flips and Pauli eigenvalues, independent of local matrices and
        # expanded records. The edge orientation is part of the definition.
        for state in model.full_basis():
            reference = defaultdict(lambda: 0)
            for x, y in product(range(2), repeat=2):
                flipped = list(state)
                for i in [index(x, y, 0), index(x-1, y, 0), index(x, y, 1), index(x, y-1, 1)]:
                    flipped[i] ^= 1
                reference[tuple(flipped)] -= 2
                reference[state] -= 3*(-1)**sum(state[i] for i in [
                    index(x, y, 0), index(x+1, y, 1), index(x, y+1, 0), index(x, y, 1)])
            self.assertEqual(model.column(state), cleaned(reference))

        document["domains"] = {"cell": {"members": ["a", "b"], "patterns": [{"id": "row", "members": {
            "a": {"basis": "h", "offset": [0, 0]}, "b": {"basis": "v", "offset": [0, 0]}}}]}}
        document["terms"] = [{"id": str(i), "domain": "cell", "coefficient": coefficient,
                              "operators": [["Q", "n", slot] for slot in slots]}
                             for i, (coefficient, slots) in enumerate([(2, ["a"]), (5, ["b"]), (3, ["a", "b"])])]
        model = interpret(document)
        for state in model.full_basis():
            energy = sum(2*state[2*c]+5*state[2*c+1]+3*state[2*c]*state[2*c+1] for c in range(4))
            self.assertEqual(model.column(state), {state: energy} if energy else {})

    def test_square_all_64_columns_and_twist(self):
        document = load(EXAMPLES/"square-lattice-model.json")
        for twist in [False, True]:
            if twist:
                document["boundary"] = {"F": [{"unitary": [[1, 0], [0, {"complex": [0, 1]}]]}, {"unitary": [[1, 0], [0, 1]]}]}
            model = interpret(document)
            self.assertEqual(len(model.terms), 31)
            for state in model.full_basis():
                self.assertEqual(model.column(state), square_source(state, twist))

    def test_honeycomb_all_one_and_two_particle_columns(self):
        model = interpret(load(EXAMPLES/"honeycomb-lattice-model.json"))
        self.assertEqual((len(model.geometry.factors), len(model.terms)), (18, 180))
        for number in [1, 2]:
            for occupied in combinations(range(18), number):
                state = tuple(int(i in occupied) for i in range(18))
                self.assertEqual(model.column(state), honeycomb_source(state))

    def test_boson_all_two_particle_columns_both_signs_of_U(self):
        document = load(EXAMPLES/"square-boson-model.json")
        for interaction in [1, -1]:
            document["instance"]["parameters"]["U"] = interaction
            model = interpret(document)
            self.assertIsNone(model.dimension)
            for state in finite_occupations(9, 2):
                ket = tuple((n,) for n in state)
                self.assertEqual(model.column(ket), boson_source(ket, interaction))


class GeometryDefinitions(unittest.TestCase):
    def test_exact_numpy_lifted_cells_and_band_normals(self):
        import numpy as np
        for vectors in ([[1, 0], [0, 1]], [[2, 0], [1, 2]], [[18, 0], [7, 1]]):
            geometry = Geometry({'vectors': vectors, 'basis': [
                {'id': 'a', 'position': [0, 0]}, {'id': 'b', 'position': [0.5, 0.5]}]},
                {'shape': [4, 3], 'periodic': [True, True]})
            for scalar in (np.int16, np.int64, np.uint64):
                cell = [-7, 5] if scalar is not np.uint64 else [2**63+123, 5]
                with self.subTest(vectors=vectors, scalar=scalar):
                    result = geometry.member(tuple(map(scalar, cell)), 'a')
                    self.assertEqual(result, geometry.member(cell, 'a'))
                    self.assertTrue(all(type(x) is int for key in ('cell', 'winding') for x in result[key]))
                    self.assertTrue(all(type(x) is int for x in result['factor'][0]))
            for normal in [(0, -1), (1, 0), (-1, -7)]:
                actual = geometry.torus_band(tuple(np.asarray(normal, dtype=np.int64)))
                self.assertEqual(actual, geometry.torus_band(normal))
                self.assertTrue(all(type(x) is int for x in actual['boundary_cycle']))

    def test_numpy_lifted_edges_preserve_exact_winding_and_open_boundaries(self):
        import numpy as np
        geometry = Geometry({'vectors': [[2, 0], [1, 2]],
                             'basis': [{'id': 's', 'position': [0, 0]}]},
                            {'shape': [4, 3], 'periodic': [True, True]})
        factors = [((0, 0), 's'), ((1, 1), 's')]
        edges = [(factors[0], ((8, 0), 's')), (factors[0], ((0, 9), 's'))]
        def converted(factor):
            cell, basis = factor
            return tuple(np.asarray(cell, dtype=np.int64)), basis
        result = geometry.support_components(list(map(converted, factors)),
                                             [tuple(map(converted, edge)) for edge in edges])
        self.assertEqual(result, geometry.support_components(factors, edges))
        self.assertEqual(result[0]['winding_basis'], [[2, 0], [0, 3]])
        self.assertEqual(result[1]['winding_basis'], [])
        cylinder = Geometry({'vectors': [[1, 0], [0, 1]],
                             'basis': [{'id': 's', 'position': [0, 0]}]},
                            {'shape': [3, 2], 'periodic': [True, False]})
        ring = [converted(((x, 0), 's')) for x in range(3)]
        ring_edges = [(converted(((x, 0), 's')), converted(((x+1, 0), 's'))) for x in range(3)]
        self.assertEqual(cylinder.support_components(ring, ring_edges)[0]['winding_basis'], [[1, 0]])
        with self.assertRaises(DefinitionError):
            cylinder.support_components(ring, [(ring[0], converted(((0, 2), 's')))])

    def test_spatial_integer_normalization_keeps_invalid_inputs_invalid(self):
        import numpy as np
        lattice = {'vectors': [[1, 0], [0, 1]], 'basis': [{'id': 's', 'position': [0, 0]}]}
        geometry = Geometry(lattice, {'shape': [4, 3], 'periodic': [True, True]})
        for value in (True, np.bool_(False), 1., np.float64(1.), '1'):
            with self.subTest(value=value):
                with self.assertRaises(DefinitionError): geometry.member((value, 0), 's')
                with self.assertRaises(DefinitionError): geometry.torus_band((value, 0))
                with self.assertRaises(DefinitionError): geometry.support_components([((value, 0), 's')], [])
        for normal in [(0, 0), (2, 0), (1,), (1, 0, 0)]:
            with self.assertRaises(DefinitionError): geometry.torus_band(tuple(np.int64(x) for x in normal))
        with self.assertRaises(DefinitionError): geometry.member((np.int64(1),), 's')
        with self.assertRaises(DefinitionError): geometry.member((np.int64(1), np.int64(0)), 'missing')
        # The serialized lattice contract remains separate from these operation inputs.
        with self.assertRaises(DefinitionError):
            Geometry(lattice, {'shape': [np.int64(4), 3], 'periodic': [True, True]})

    def test_physical_windows_match_lifted_images_including_basis_offsets(self):
        from fractions import Fraction
        from itertools import product
        lattice = {'vectors': [[2, 1], [0, 3]], 'origin': [7, -11], 'basis': [
            {'id': 'a', 'position': [0, 0]},
            {'id': 'b', 'position': [{'rational': [2, 3]}, {'rational': [4, 3]}]}]}
        instance = {'shape': [4, 3], 'periodic': [True, True]}
        bounds = [[3.5, 5.25], [-.5, 1.25]]
        for order in (None, {'axes': [0, 1], 'basis': ['b', 'a']}):
            geometry = Geometry(lattice, instance, order)
            for dx, dy in [(0, 0), (400, -300)]:
                selected = geometry.window([[a+dx, b+dx] if i == 0 else [a+dy, b+dy]
                                            for i, (a, b) in enumerate(bounds)])
                actual = {geometry.factors[i]: tuple(c) for i, c in
                          zip(selected['factor_indices'], selected['image_cells'])}
                expected = {}
                for x, y, basis, sx, sy in product(range(4), range(3), ('a', 'b'), range(-2, 3), range(-2, 3)):
                    delta = Fraction(1, 3) if basis == 'b' else 0
                    ux, uy = x+4*sx+delta, y+3*sy+delta
                    if 3.5 <= ux < 5.25 and -.5 <= uy < 1.25:
                        expected[((x, y), basis)] = (x+4*sx+dx, y+3*sy+dy)
                self.assertEqual(actual, expected)
                self.assertEqual(selected['periodic_full_axes'], [])
                self.assertEqual(selected['open_cell_boundary_axes'], [])
                # Lifted cells give the same physical point up to whole periods.
                for factor, cell in actual.items():
                    point = geometry.position(cell, factor[1])
                    original = geometry.position(*factor)
                    self.assertEqual(point, tuple(original[j]+sum(
                        (cell[a]-factor[0][a])*geometry.vectors[a][j] for a in range(2)) for j in range(2)))

    def test_windows_distinguish_coordinate_seams_full_cycles_and_open_edges(self):
        definition = {'vectors': [[1, 0], [0, 1]], 'basis': [{'id': 'a', 'position': [0, 0]}]}
        geometry = Geometry(definition, {'shape': [4, 4], 'periodic': [True, True]})
        patch = geometry.window([[3.5, 5.5], [.5, 2.5]])
        self.assertEqual({tuple(c) for c in patch['image_cells']}, {(4, 1), (5, 1), (4, 2), (5, 2)})
        self.assertEqual(patch['periodic_full_axes'], [])
        strip = geometry.window([[3.5, 7.5], [.5, 2.5]])
        self.assertEqual(strip['periodic_full_axes'], [0])
        self.assertEqual(len(strip['factor_indices']), 8)
        cylinder = Geometry(definition, {'shape': [4, 4], 'periodic': [True, False]})
        interior = cylinder.window([[3.5, 5.5], [.5, 2.5]])
        self.assertEqual(interior, patch)
        edge = cylinder.window([[3.5, 5.5], [-.5, 1.5]])
        self.assertEqual(edge['open_cell_boundary_axes'], [1])
        self.assertEqual({c[1] for c in edge['image_cells']}, {0, 1})
        self.assertEqual(geometry.window([[.1, .2], [.1, .2]])['factor_indices'], [])
        for bounds in ([[0, 5], [0, 1]], [[0, 0], [0, 1]], [[1, 0], [0, 1]],
                       [[0, 1]], [[0, float('nan')], [0, 1]]):
            with self.subTest(bounds=bounds), self.assertRaises(DefinitionError):
                geometry.window(bounds)

    def test_torus_band_uses_positions_and_survives_affine_and_chain_changes(self):
        from fractions import Fraction
        lattice = {'vectors': [[1, 0], [0, 1]], 'origin': [7, -3], 'basis': [
            {'id': 'a', 'position': [0, 0]},
            {'id': 'b', 'position': [{'rational': [1, 3]}, {'rational': [1, 3]}]}]}
        instance = {'shape': [4, 3], 'periodic': [True, True]}
        # Independent rational coordinate oracle includes the intra-cell site.
        expected = {(tuple([x, y]), basis) for x in range(4) for y in range(3)
                    for basis, s in [('a', 0), ('b', 1)]
                    if ((Fraction(x, 4)+Fraction(s, 12)+Fraction(y, 3)+Fraction(s, 9)) % 1) < Fraction(1, 2)}
        naive = {((x, y), basis) for x in range(4) for y in range(3) for basis in ('a', 'b')
                 if (Fraction(x, 4)+Fraction(y, 3)) % 1 < Fraction(1, 2)}
        self.assertNotEqual(expected, naive)
        skew = deepcopy(lattice)
        skew['vectors'] = [[2, 1], [0, 3]]
        skew['basis'][1]['position'] = [{'rational': [2, 3]}, {'rational': [4, 3]}]
        for definition in (lattice, skew):
            for order in (None, {'axes': [0, 1], 'basis': ['b', 'a']}):
                geometry = Geometry(definition, instance, order)
                result = geometry.torus_band([1, 1])
                self.assertEqual({geometry.factors[i] for i in result['factor_indices']}, expected)
                self.assertEqual(result['boundary_cycle'], [-1, 1])
                other = geometry.torus_band([1, 1], offset=0.5)
                self.assertEqual(result['complement_factor_indices'], other['factor_indices'])
                self.assertEqual(result, geometry.torus_band([1, 1], offset=-2))

    def test_torus_band_seams_orientation_and_invalid_continuum_choices(self):
        lattice = {'vectors': [[1, 0], [0, 1]], 'basis': [{'id': 'a', 'position': [0, 0]}]}
        instance = {'shape': [4, 4], 'periodic': [True, True]}
        geometry = Geometry(lattice, instance)
        band = geometry.torus_band([1, 0], offset=0.75, width=0.5)
        self.assertEqual({geometry.factors[i][0][0] for i in band['factor_indices']}, {3, 0})
        self.assertEqual(band['boundary_cycle'], [0, 1])
        reverse = geometry.torus_band([-1, 0], offset=0.25)
        self.assertEqual(reverse['boundary_cycle'], [0, -1])
        self.assertEqual({geometry.factors[i][0][0] for i in reverse['factor_indices']}, {2, 3})
        for normal, options in [([0, 0], {}), ([2, 2], {}), ([True, 1], {}),
                ([1], {}), ([1, 0], {'width': 1}), ([1, 0], {'width': 0}),
                ([1, 0], {'offset': float('nan')}),
                ([1, 0], {'offset': 0.01, 'width': 0.01})]:
            with self.assertRaises(DefinitionError):
                geometry.torus_band(normal, **options)
        instance['periodic'] = [True, False]
        with self.assertRaises(DefinitionError):
            Geometry(lattice, instance).torus_band([1, 0])

    def test_spatial_support_reproduces_honeycomb_cut_failure(self):
        from fractions import Fraction
        # Explicit geometric nearest-neighbour mesh, independent of H terms.
        lattice = {'vectors': [[2, 1], [0, 3]], 'origin': [7, -3], 'basis': [
            {'id': 'a', 'position': [0, 0]},
            {'id': 'b', 'position': [{'rational': [2, 3]}, {'rational': [4, 3]}]}]}
        for order in (None, {'axes': [0, 1], 'basis': ['b', 'a']}):
            geometry = Geometry(lattice, {'shape': [4, 3], 'periodic': [True, True]}, order)
            edges = [(((x, y), 'a'), ((x+dx, y+dy), 'b'))
                     for x in range(4) for y in range(3) for dx, dy in [(0, 0), (-1, 0), (0, -1)]]
            old = {((x, y), b) for x in range(4) for y in range(3) for b in ('a', 'b')
                   if (Fraction(x, 4)+Fraction(y, 3)) % 1 < Fraction(1, 2)}
            band = geometry.torus_band([1, 1])
            fixed = {geometry.factors[i] for i in band['factor_indices']}
            for region, expected in [(old, []), (fixed, [[-1, 1]])]:
                for selected in (region, set(geometry.factors)-region):
                    result = geometry.support_components(selected, edges)
                    self.assertEqual(len(result), 1)
                    self.assertEqual(len(result[0]['factor_indices']), 12)
                    self.assertEqual(result[0]['winding_basis'], expected)
                    # Reversal and a large common image shift change no graph fact.
                    shifted = [(((v[0][0]+400, v[0][1]-300), v[1]),
                                ((u[0][0]+400, u[0][1]-300), u[1])) for u, v in edges]
                    self.assertEqual(geometry.support_components(selected, shifted), result)

    def test_closed_walks_not_seam_crossings_and_individual_patches(self):
        geometry = Geometry({'vectors': [[1, 0], [0, 1]],
                             'basis': [{'id': 's', 'position': [0, 0]}]},
                            {'shape': [6, 4], 'periodic': [True, True]})
        edges = [(((x, 1), 's'), ((x+1, 1), 's')) for x in range(6)]
        first = [((x, 1), 's') for x in range(3)]
        second = [((x, 1), 's') for x in range(3, 6)]
        seam_patch = [((5, 1), 's'), ((6, 1), 's')]
        for region in (first, second, seam_patch):
            result = geometry.support_components(region, edges)
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]['winding_basis'], [])
        union = geometry.support_components(first+second, edges)
        self.assertEqual(union[0]['winding_basis'], [[1, 0]])
        # A graph loop around a hole inside the sample has no torus winding;
        # an empty basis is deliberately not an assertion of a physical disk.
        loop = [((1, 1), 's'), ((2, 1), 's'), ((2, 2), 's'), ((1, 2), 's')]
        local = geometry.support_components(loop, list(zip(loop, loop[1:]+loop[:1])))
        self.assertEqual(len(local), 1)
        self.assertEqual(local[0]['winding_basis'], [])
        self.assertEqual(set(local[0]), {'factor_indices', 'winding_basis'})

    def test_support_components_keep_isolated_factors_and_integer_windings(self):
        geometry = Geometry({'vectors': [[1, 0], [0, 1]],
                             'basis': [{'id': 's', 'position': [0, 0]}]},
                            {'shape': [4, 3], 'periodic': [True, True]})
        root, isolated = ((0, 0), 's'), ((1, 1), 's')
        # Parallel lifted edges/self-loops cannot be collapsed to an ordinary
        # unlabelled simple graph. Integer subgroup, not just real-vector rank.
        edges = [(root, ((8, 0), 's')), (root, ((0, 9), 's'))]
        result = geometry.support_components([root, isolated], edges)
        self.assertEqual(result[0]['winding_basis'], [[2, 0], [0, 3]])
        self.assertEqual(result[1], {'factor_indices': [geometry.index[isolated]], 'winding_basis': []})
        self.assertEqual(geometry.support_components([root], edges+edges)[0], result[0])
        self.assertEqual(geometry.support_components([], edges), [])
        edges.append((root, ((12, 0), 's')))
        self.assertEqual(geometry.support_components([root], edges)[0]['winding_basis'], [[1, 0], [0, 3]])

    def test_support_cylinder_open_edges_and_invalid_descriptions(self):
        geometry = Geometry({'vectors': [[1, 0], [0, 1]],
                             'basis': [{'id': 's', 'position': [0, 0]}]},
                            {'shape': [3, 2], 'periodic': [True, False]})
        edges = [(((x, 0), 's'), ((x+1, 0), 's')) for x in range(3)]
        result = geometry.support_components([((x, 0), 's') for x in range(3)], edges)
        self.assertEqual(result[0]['winding_basis'], [[1, 0]])
        for factors, bad_edges in [([((0, 2), 's')], []),
                ([((0, 0), 's')], [(((0, 0), 's'), ((0, 2), 's'))]),
                ([((0, 0), 'unknown')], []), ([0], []),
                ([((0, 0), 's')], [(0, 1)]),
                ([((0, 0), 's')], [(((0, 0), 's'),)])]:
            with self.subTest(factors=factors, edges=bad_edges), self.assertRaises(DefinitionError):
                geometry.support_components(factors, bad_edges)

    def test_support_windings_match_independent_simple_cycle_enumeration(self):
        import random
        from sympy.matrices.normalforms import hermite_normal_form
        geometry = Geometry({'vectors': [[1, 0], [0, 1]],
                             'basis': [{'id': 's', 'position': [0, 0]}]},
                            {'shape': [4, 2], 'periodic': [True, True]})
        factors = [((i, 0), 's') for i in range(4)]
        rng = random.Random(61)
        for trial in range(40):
            adjacency = {i: [] for i in range(4)}
            edges = []
            for _ in range(7):
                i, j = rng.randrange(4), rng.randrange(4)
                dx, dy = rng.randrange(-1, 2), rng.randrange(-1, 2)
                edges.append((factors[i], ((j+4*dx, 2*dy), 's')))
                adjacency[i].append((j, dx, dy))
                adjacency[j].append((i, -dx, -dy))
            # Enumerate all simple closed paths independently of the production
            # spanning-tree lifts, including parallel edges and self-loops.
            for component in geometry.support_components(factors, edges):
                nodes = component['factor_indices']
                cycles = set()

                def paths(start, node, visited, x, y):
                    for other, dx, dy in adjacency[node]:
                        if other == start:
                            if x+dx or y+dy:
                                cycles.add((x+dx, y+dy))
                        elif other not in visited:
                            paths(start, other, visited | {other}, x+dx, y+dy)

                for node in nodes:
                    paths(node, node, {node}, 0, 0)
                expected = (hermite_normal_form(sp.Matrix(sorted(cycles)).T).T.tolist()
                            if cycles else [])
                self.assertEqual(component['winding_basis'], expected, (trial, edges))

    def test_six_existing_geometries_and_all_selected_patterns(self):
        data = load(EXAMPLES/"reference-cell-supports.json")

        def scalar_form(node):
            if isinstance(node, list):
                return [scalar_form(x) for x in node]
            if not isinstance(node, dict):
                return node
            if "product" in node:
                return {"multiply": scalar_form(node["product"])}
            if "negate" in node:
                return {"multiply": [-1, scalar_form(node["negate"])]}
            return {k: scalar_form(v) for k, v in node.items()}

        for name, support in data["support_sets"].items():
            source = data["geometries"][support["geometry"]]
            lattice = {"vectors": scalar_form(source["translation_vectors"]), "origin": source["origin"],
                       "basis": [{"id": k, "position": scalar_form(v)} for k, v in source["basis"].items()]}
            definition = {"members": support["member_slots"], "patterns": [
                {"id": row["id"], "members": {role: {"basis": m["basis"], "offset": m["cell_offset"]}
                 for role, m in row["members"].items()}} for row in support["patterns"]]}
            for periodic in [[True, True], [False, False], [True, False]]:
                geometry = Geometry(lattice, {"shape": [3, 4], "periodic": periodic})
                records, omitted = expand_domain(geometry, definition)
                expected = 0
                for row in definition["patterns"]:
                    allowed = 1
                    for axis, (length, wraps) in enumerate(zip([3, 4], periodic)):
                        offsets = [m["offset"][axis] for m in row["members"].values()]+[0]
                        allowed *= length if wraps else max(0, length-max(offsets)+min(offsets))
                    expected += allowed
                self.assertEqual(len(records), expected, name)
                self.assertEqual(len(records)+len(omitted), 12*len(definition["patterns"]))
                for row in records:
                    for member in row["members"].values():
                        for j in range(2):
                            delta = sum(member["winding"][k]*geometry.shape[k]*geometry.vectors[k][j] for k in range(2))
                            self.assertEqual(sp.simplify(member["raw_position"][j]-member["representative_position"][j]-delta), 0)

    def test_empty_anchors_unknown_basis_and_multiplicity(self):
        document = load(EXAMPLES/"square-lattice-model.json")
        geometry = Geometry(document["lattice"], document["instance"])
        domain = deepcopy(document["domains"]["hops"])
        domain["anchors"] = []
        domain["patterns"][0]["members"]["from"]["basis"] = "missing"
        with self.assertRaises(DefinitionError):
            expand_domain(geometry, domain)
        domain = deepcopy(document["domains"]["hops"])
        duplicate = deepcopy(domain["patterns"][0]); duplicate["id"] = "separate_channel"
        domain["patterns"].append(duplicate)
        records, _ = expand_domain(geometry, domain)
        self.assertEqual(len(records), 18)

    def test_explicit_negative_multiple_winding_and_open_policy(self):
        document = load(EXAMPLES/"square-lattice-model.json")
        geometry = Geometry(document["lattice"], document["instance"])
        member = geometry.member([-7, 5], "A")
        self.assertEqual(member["factor"], ((2, 1), "A"))
        self.assertEqual(member["winding"], (-3, 2))
        document["instance"]["periodic"] = [False, False]
        geometry = Geometry(document["lattice"], document["instance"])
        domain = deepcopy(document["domains"]["hops"])
        self.assertEqual(tuple(map(len, expand_domain(geometry, domain))), (7, 5))
        domain["outside"] = "error"
        with self.assertRaises(DefinitionError):
            expand_domain(geometry, domain)


class LocalDefinitions(unittest.TestCase):
    def test_general_spin_has_exact_ladders_casimir_and_rotation(self):
        for twice in (0, 1, 2, 3, 4, 5, 8, 15):
            with self.subTest(twice_spin=twice):
                space = LocalSpace(standard_local_space('spin', twice_spin=twice))
                plus, minus, z = [space.matrix(k) for k in ('plus', 'minus', 'z')]
                spin = sp.Rational(twice, 2)
                self.assertEqual(space.dimension, twice+1)
                self.assertTrue(matrix_equal(plus*minus-minus*plus, 2*z))
                self.assertTrue(matrix_equal(z*plus-plus*z, plus))
                self.assertTrue(matrix_equal(z*z+(plus*minus+minus*plus)/2,
                                              spin*(spin+1)*sp.eye(twice+1)))
                self.assertTrue(matrix_equal(space.matrix('rz'), (sp.I*sp.pi*z).exp()))
        for family, twice in [('spin_half', 1), ('spin_one', 2), ('spin_three_half', 3)]:
            self.assertEqual(standard_local_space(family), standard_local_space('spin', twice_spin=twice))
        for twice in (None, -1, True, 1.5, '3'):
            with self.assertRaises(ValueError):
                standard_local_space('spin', twice_spin=twice)
        with self.assertRaises(ValueError):
            standard_local_space('spin_one', twice_spin=2)

    def test_standard_spaces_have_exact_algebra_and_explicit_cutoffs(self):
        for family in ("spin_half", "spin_one", "spin_three_half"):
            space = LocalSpace(standard_local_space(family))
            x, y, z = [space.matrix(k) for k in ("x", "y", "z")]
            spin = sp.Rational(space.dimension-1, 2)
            self.assertTrue(matrix_equal(x*y-y*x, sp.I*z))
            self.assertTrue(matrix_equal(x*x+y*y+z*z, spin*(spin+1)*sp.eye(space.dimension)))
            self.assertTrue(matrix_equal(space.matrix("rz"), (sp.I*sp.pi*z).exp()))
            self.assertEqual(space.parities, (1,)*space.dimension)
        f = LocalSpace(standard_local_space("spinful_fermion"))
        for a in (f.matrix("u"), f.matrix("d")):
            self.assertEqual(a*a, sp.zeros(4))
            self.assertEqual(a*a.H+a.H*a, sp.eye(4))
        self.assertEqual(f.matrix("u")*f.matrix("d")+f.matrix("d")*f.matrix("u"), sp.zeros(4))
        self.assertEqual(f.matrix("d")[1, 3], -1)
        for family, options in [("spinless_fermion", {}), ("hardcore_boson", {}),
                                *[("boson", {"cutoff": c}) for c in (0, 1, 2, 3)]]:
            space = LocalSpace(standard_local_space(family, **options))
            a, ad = space.matrix("a"), space.matrix("ad")
            expected = sp.eye(space.dimension)
            expected[-1, -1] -= space.dimension
            self.assertEqual(a*ad-ad*a, expected)
            self.assertEqual(space.matrix("p")**2, sp.eye(space.dimension))
            self.assertEqual(-1 in space.parities, family == "spinless_fermion")
        for family, cutoff in [("boson", None), ("boson", -1), ("boson", True),
                               ("boson", 2.), ("spin_one", 2), ("unknown", None)]:
            with self.assertRaises(ValueError):
                standard_local_space(family, cutoff=cutoff)

    def boson(self):
        return LocalSpace(load(EXAMPLES/"square-boson-model.json")["local_spaces"]["B"])

    def test_exact_adjoint_and_whole_compound_projection(self):
        space = self.boson()
        for n in range(9):
            self.assertEqual(space.action("b0", (n,), adjoint=True), {(n+1,): sp.sqrt(n+1)})
            self.assertEqual(space.action("d0", (n,), adjoint=True), {(n-1,): sp.sqrt(n)} if n else {})
        definition = deepcopy(load(EXAMPLES/"square-boson-model.json")["local_spaces"]["B"])
        definition["operators"]["bd"] = {"expression": {"product": [{"operator": "b0"}, {"operator": "d0"}]}}
        space = LocalSpace(definition)
        states = [(0,), (1,), (2,)]
        self.assertEqual(space.project("bd", states), sp.diag(1, 2, 3))
        self.assertEqual(space.project("b0", states)*space.project("d0", states), sp.diag(1, 2, 0))

    def test_boson_boundary_phase_and_unguarded_action(self):
        definition = deepcopy(load(EXAMPLES/"square-boson-model.json")["local_spaces"]["B"])
        space = LocalSpace(definition, cycles=[{"occupation_phases_pi": [{"rational": [1, 2]}]}])
        self.assertEqual(space.action("b0", (2,), (1,)), {(1,): -sp.I*sp.sqrt(2)})
        self.assertEqual(space.action("b0", (2,), (-3,), adjoint=True), {(3,): sp.I*sp.sqrt(3)})
        definition["operators"]["b0"]["basis_action"]["result"] = definition["operators"]["b0"]["basis_action"]["result"]["if"][2]
        space = LocalSpace(definition)
        with self.assertRaises(DefinitionError):
            space.action("b0", (0,))

    def test_projective_corner_and_invalid_transport(self):
        definition = {"basis": {"states": [0, 1]}, "operators": {"a": {"matrix": [[0, 1], [0, 0]]}}}
        x, z = [[0, 1], [1, 0]], [[1, 0], [0, -1]]
        space = LocalSpace(definition, cycles=[{"unitary": x}, {"unitary": z}])
        self.assertEqual(space.action("a", 0, (1, 1)), {1: -1})
        with self.assertRaises(DefinitionError):
            LocalSpace(definition, cycles=[{"unitary": x}, {"unitary": [[1, 0], [0, {"complex": [0, 1]}]]}])
        with self.assertRaises(DefinitionError):
            LocalSpace(definition, cycles=[{"unitary": [[1, 1], [0, 1]]}])

    def test_all_occupation_components_from_existing_actions(self):
        examples = load(EXAMPLES/"local-action-boundary-cases.json")
        for name in ["B1", "B2", "B3"]:
            old = examples["local_spaces"][name]
            operators = deepcopy(old["operators"])
            for definition in operators.values():
                if "basis_action" in definition:
                    rule = definition["basis_action"]
                    if isinstance(rule["result"], list):
                        rule["result"] = {"transitions": rule["result"]}
                    else:
                        rule["result"]["if"][1:] = [{"transitions": x} for x in rule["result"]["if"][1:]]
            space = LocalSpace({"basis": {"occupations": old["basis"]["occupation_tuples"]}, "operators": operators})
            for total in range(5):
                for ket in finite_occupations(len(space.components), total):
                    for i in range(len(space.components)):
                        up = list(ket); up[i] += 1
                        self.assertEqual(space.action(f"b{i}", ket, adjoint=True), {tuple(up): sp.sqrt(ket[i]+1)})
                        self.assertEqual(space.action(f"n{i}", ket), {ket: sp.Integer(ket[i])} if ket[i] else {})


class Composition(unittest.TestCase):
    def mixed_model(self):
        fermion = deepcopy(load(EXAMPLES/"square-lattice-model.json")["local_spaces"]["F"])
        return {"format": "lattice-model-candidate-1", "units": {"energy": "E", "length": "a"},
                "lattice": {"vectors": [[1]], "basis": [{"id": k, "position": [i]} for i, k in enumerate(["left", "middle", "right"])]},
                "local_spaces": {"F": fermion, "Q": {"basis": {"states": [0, 1, 2]}, "operators": {"X": {"matrix": [[0, 1, 0], [1, 0, 1], [0, 1, 0]]}}}},
                "assignment": {"left": "F", "middle": "Q", "right": "F"},
                "domains": {"d": {"members": ["l", "m", "r"], "records": [{"id": "one", "members": {role: {"basis": basis, "cell": [0]} for role, basis in zip(["l", "m", "r"], ["left", "middle", "right"])}}]}},
                "terms": [{"id": "pair", "domain": "d", "coefficient": {"complex": [1, 2]}, "operators": [["F", "c_dag", "l"], ["F", "c_dag", "r"]], "hc": True},
                          {"id": "three_body", "domain": "d", "coefficient": 3, "operators": [["F", "n", "l"], ["Q", "X", "m"], ["F", "n", "r"]]}],
                "instance": {"shape": [1], "periodic": [False]}}

    def test_pairing_mixed_dimensions_and_three_body_against_kronecker(self):
        model = interpret(self.mixed_model())
        c = sp.Matrix([[0, 1], [0, 0]]); n = c.H*c; p = sp.diag(1, -1)
        x = sp.Matrix([[0, 1, 0], [1, 0, 1], [0, 1, 0]])
        left = sp.kronecker_product(c.H, sp.eye(3), sp.eye(2))
        right = sp.kronecker_product(p, sp.eye(3), c.H)
        pair = (1+2*sp.I)*left*right
        expected = pair+pair.H+3*sp.kronecker_product(n, x, n)
        self.assertEqual(model.matrix(model.full_basis()), expected)

    def test_reference_reordering_carries_fermionic_sign(self):
        document = self.mixed_model()
        old = interpret(document)
        document["reference_order"] = {"axes": [0], "basis": ["right", "middle", "left"]}
        new = interpret(document)
        old_basis, new_basis = list(old.full_basis()), list(new.full_basis())
        signed, unsigned = sp.zeros(12), sp.zeros(12)
        for j, (left, middle, right) in enumerate(old_basis):
            i = new_basis.index((right, middle, left))
            signed[i, j] = (-1)**(left*right)
            unsigned[i, j] = 1
        before, after = old.matrix(old_basis), new.matrix(new_basis)
        self.assertEqual(after, signed*before*signed.H)
        self.assertNotEqual(after, unsigned*before*unsigned.H)

    def test_same_factor_product_and_mixed_operator_parity(self):
        document = self.mixed_model()
        document["local_spaces"]["F"]["operators"]["mixed"] = {"expression": {"sum": [{"operator": "c"}, {"operator": "n"}]}}
        document["terms"] = [{"id": "operator", "domain": "d", "coefficient": 1, "operators": [["F", "mixed", "r"]]},
                             {"id": "same_factor", "domain": "d", "coefficient": 2, "operators": [["F", "c", "l"], ["F", "c_dag", "l"]]}]
        model = interpret(document)
        c = sp.Matrix([[0, 1], [0, 0]]); n = c.H*c
        expected = sp.kronecker_product(sp.diag(1, -1), sp.eye(3), c)+sp.kronecker_product(sp.eye(2), sp.eye(3), n)+2*sp.kronecker_product(c*c.H, sp.eye(3), sp.eye(2))
        self.assertEqual(model.matrix(model.full_basis()), expected)

    def test_components_and_unified_result_agree(self):
        document = load(EXAMPLES/"square-lattice-model.json")
        parameters = {k: constant(v) for k, v in document["instance"]["parameters"].items()}
        geometry = Geometry(document["lattice"], document["instance"])
        domains = resolve_domains(geometry, document["domains"], parameters)
        spaces = resolve_spaces(document)
        assignment = assign_spaces(geometry, spaces, document["assignment"])
        fields = resolve_fields(document["fields"], document["instance"]["fields"], geometry, domains, parameters)
        separate = resolve_terms(document["terms"], domains, fields, geometry, spaces, assignment, parameters)
        model = interpret(document)
        self.assertEqual(separate, model.terms)
        text = render(model)
        self.assertIn("31", text)
        self.assertIn("F/c_dag@from", text)

    def test_opaque_names(self):
        document = load(EXAMPLES/"square-lattice-model.json")
        mapping = {name: "label_"+str(i) for i, name in enumerate(["A", "F", "c", "c_dag", "n", "hops", "sites", "extra", "tau", "xi", "mu", "W", "g", "from", "to", "site", "x", "y"])}

        def rename(node):
            if isinstance(node, dict):
                return {mapping.get(k, k): rename(v) for k, v in node.items()}
            if isinstance(node, list):
                return [rename(x) for x in node]
            return mapping.get(node, node) if isinstance(node, str) else node

        before, after = interpret(document), interpret(rename(document))
        for ket in before.full_basis():
            self.assertEqual(before.column(ket), after.column(ket))


class DefinitionFailures(unittest.TestCase):
    def test_inactive_and_zero_definitions_still_checked(self):
        document = load(EXAMPLES/"square-lattice-model.json")
        document["terms"][0]["coefficient"] = 0
        document["terms"][0]["operators"][0][1] = "undefined"
        with self.assertRaises(DefinitionError):
            interpret(document)
        document["domains"]["hops"]["anchors"] = []
        document["instance"]["fields"]["tau"] = []
        with self.assertRaises(DefinitionError):
            interpret(document)
        with self.assertRaises(DefinitionError):
            check({"if": [{"equal": [0, 0]}, 1, {"unregistered": 2}]})

    def test_field_keys_bindings_and_assignment(self):
        original = load(EXAMPLES/"square-lattice-model.json")
        for mutation in ["missing_field_key", "duplicate_field_key", "wrong_field_domain", "missing_assignment", "wrong_space"]:
            document = deepcopy(original)
            if mutation == "missing_field_key":
                document["instance"]["fields"]["xi"].pop()
            elif mutation == "duplicate_field_key":
                document["instance"]["fields"]["xi"].append(document["instance"]["fields"]["xi"][0])
            elif mutation == "wrong_field_domain":
                document["fields"]["tau"]["domain"] = "sites"
            elif mutation == "missing_assignment":
                document["assignment"].clear()
            else:
                document["local_spaces"]["Q"] = deepcopy(document["local_spaces"]["F"])
                document["terms"][0]["operators"][0][0] = "Q"
            with self.subTest(mutation=mutation), self.assertRaises(DefinitionError):
                interpret(document)

    def test_invalid_json_and_exact_decimals(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"input.json"
            for text in ['{"a":1,"a":2}', '{"value":NaN}', '{"value":Infinity}']:
                path.write_text(text)
                with self.assertRaises(DefinitionError):
                    load(path)
            path.write_text('{"value":0.12345678901234567890123456789}')
            self.assertEqual(constant(load(path)["value"]), sp.Rational("0.12345678901234567890123456789"))
            path.write_text('{"large":1e400,"small":1e-400}')
            values = load(path)
            self.assertEqual(constant(values["large"]), sp.Integer(10)**400)
            self.assertEqual(constant(values["small"]), sp.Rational(1, 10**400))
        with self.assertRaises(DefinitionError):
            constant(True)


if __name__ == "__main__":
    unittest.main()
