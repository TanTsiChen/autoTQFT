"""The ordered product basis of vectors or native MPS, without a Hamiltonian.

Factor coordinates follow the lattice contract's quasi-1D order. Local labels
give the meaning of each tensor index; parities specify fermionic grading.
Equal bases permit contractions, not an assertion that two states are equal.
"""

from dataclasses import dataclass
import math
import operator
from itertools import combinations

import numpy as np

from autotqft.numerical.precision import double_array
from autotqft.numerical import product_indices


def _factor_indices(values):
    """Exact integer scalars, preserving order; physical validity stays with the caller."""
    values = tuple(values)
    if any(isinstance(value, (bool, np.bool_)) for value in values):
        raise ValueError('Use integer physical factor indices, not booleans.')
    try:
        return tuple(map(operator.index, values))
    except TypeError as error:
        raise ValueError('Use exact integer positions in the current ProductBasis. '
                         'Convert physical (cell, site_name) labels with basis.indices(factors).') from error


def charge_parity_weights(tables, moduli, parities):
    """Express declared local grading as a character of the supplied charges.

    Native generic sites need not retain charge-to-parity metadata. These small
    exact local equations establish it without examining a many-body state or
    choosing a symmetry sector. None means no such linear map was established;
    it is not evidence of parity mixing.
    Odd-order cyclic charges cannot contribute to this Z2 character.
    """
    import sympy as sp
    from sympy.polys.matrices import DomainMatrix
    count = len(moduli)
    if (len(tables) != len(parities) or len(tables) == 0
            or any(len(table) != len(signs) for table, signs in zip(tables, parities))
            or any(len(q) != count for table in tables for q in table)
            or any(not isinstance(m, (int, np.integer)) or m < 1 for m in moduli)
            or any(not isinstance(v, (int, np.integer)) for table in tables for q in table for v in q)
            or any(sign not in (-1, 1) for signs in parities for sign in signs)):
        raise ValueError('Supply matching local charge coordinates and physical parities.')
    rows = [[*q, int(sign == -1)] for table, signs in zip(tables, parities)
            for q, sign in zip(table, signs)]
    rows += [[int(i == j) for j in range(count)]+[0]
             for i, modulus in enumerate(moduli) if modulus > 1 and modulus % 2]
    reduced, pivots = DomainMatrix.from_Matrix(sp.Matrix(rows)).convert_to(sp.GF(2)).rref()
    if count in pivots:
        return None
    values = reduced.to_Matrix()
    weights = np.zeros(count, dtype=int)
    for row, column in enumerate(pivots):
        weights[column] = int(values[row, count])
    return weights


@dataclass(frozen=True)
class ProductBasis:
    factors: tuple
    states: tuple
    parities: tuple

    def __post_init__(self):
        factors = tuple((tuple(cell), name) for cell, name in self.factors)
        # JSON represents occupation tuples as lists. Keep the physical
        # coordinates themselves, rather than replacing them by cutoff labels.
        states = tuple(tuple(tuple(q) if isinstance(q, (list, tuple)) else q
                             for q in row) for row in self.states)
        parities = tuple(tuple(row) for row in self.parities)
        if (not factors or len(states) != len(factors) or len(parities) != len(factors)
                or any(not cell or any(type(x) is not int for x in cell)
                       or not isinstance(name, str) or not name for cell, name in factors)
                or len({len(cell) for cell, _ in factors}) != 1
                or len(set(factors)) != len(factors)):
            raise ValueError('Supply distinct ordered physical factors and one local basis per factor.')
        for labels, signs in zip(states, parities):
            if (not labels or any(type(x) not in (str, int) and not (
                    isinstance(x, tuple) and x and all(type(n) is int and n >= 0 for n in x))
                    for x in labels)
                    or len(set(labels)) != len(labels) or len(signs) != len(labels)
                    or any(type(p) is not int or p not in (-1, 1) for p in signs)):
                raise ValueError('Local basis labels must be distinct, with explicit +1/-1 parity.')
        object.__setattr__(self, 'factors', factors)
        object.__setattr__(self, 'states', states)
        object.__setattr__(self, 'parities', parities)

    @property
    def dimensions(self):
        return tuple(map(len, self.states))

    @property
    def dimension(self):
        return math.prod(self.dimensions)

    @classmethod
    def from_model(cls, model, *, occupations=None):
        """Extract coordinates, with explicit retained states for occupation spaces.

        ``occupations`` maps each unbounded assigned space ID to an ordered
        sequence of nonnegative integer tuples, one entry per component in its
        declared order. These are numerical coordinates, not a change to the
        physical local space or a claim that the retained space is invariant.
        Finite spaces retain all of their existing states and grading.
        """
        occupations = {} if occupations is None else occupations
        required = {name for name in model.assignment if model.spaces[name].dimension is None}
        if not isinstance(occupations, dict) or set(occupations) != required:
            raise ValueError(f'Supply explicit occupations for the unbounded local spaces {sorted(required)}, '
                             'with no additional space IDs.')
        retained = {}
        for name, values in occupations.items():
            try:
                states = tuple(tuple(q) for q in values)
            except TypeError as error:
                raise ValueError('Supply occupation tuples in the declared component order.') from error
            if (not states or any(not model.spaces[name].valid_state(q) for q in states)
                    or len(set(states)) != len(states)):
                raise ValueError('Supply distinct valid occupation tuples in the declared component order.')
            retained[name] = states
        local = [model.spaces[name] for name in model.assignment]
        labels = [space.labels if space.dimension is not None else retained[name]
                  for name, space in zip(model.assignment, local)]
        parities = [space.parities if space.dimension is not None else (1,)*len(states)
                    for space, states in zip(local, labels)]
        return cls(model.geometry.factors, labels, parities)

    def record(self):
        """Ordinary JSON data, with no solve, experiment or session identity."""
        return {'factors': self.factors, 'states': self.states, 'parities': self.parities}

    def indices(self, factors):
        """Look up physical ``(cell, site_name)`` factors in this state's order.

        Preserve the supplied order; an unknown factor raises KeyError. Select
        the physical region using the lattice geometry, then perform this
        lookup on the basis returned with the actual vectors or native MPS.
        Repeat the lookup after rearrangement instead of reusing old indices.
        This is coordinate conversion, not a region/topology assessment.
        """
        positions = {factor: i for i, factor in enumerate(self.factors)}
        return tuple(positions[(tuple(cell), name)] for cell, name in factors)

    def partition(self, region):
        """A physical set; each side preserves the original chain order."""
        region = _factor_indices(region)
        if (not region or len(region) >= len(self.factors)
                or any(not 0 <= i < len(self.factors) for i in region)
                or len(set(region)) != len(region)):
            raise ValueError('Select a nonempty proper region of distinct physical factor indices.')
        selected = set(region)
        return tuple(sorted(selected)), tuple(i for i in range(len(self.factors)) if i not in selected)


def _graded_inversions(parities, order):
    if all(i == site for i, site in enumerate(order)):
        return []
    position = {site: i for i, site in enumerate(order)}
    odd_sites = [i for i, signs in enumerate(parities) if -1 in signs]
    return [(i, j) for i, j in combinations(odd_sites, 2) if position[i] > position[j]]


def reorder_factors(states, dimensions, parities, order):
    """Change the ordered tensor coordinates, including fermionic signs.

    Output axes are the input factors listed in ``order``. This same graded
    permutation serves subsystem cuts and explicitly supplied physical gates.
    It does not change which order defines the Hamiltonian's JW convention.
    Like NumPy reshape/transpose, an unsigned permutation may return a view;
    copy explicitly if independent writable amplitudes are needed.
    """
    states = double_array(states, 'Ordered physical states')
    count = len(dimensions)
    order = _factor_indices(order)
    if (sorted(order) != list(range(count)) or
            states.ndim != 2 or states.shape[0] != math.prod(dimensions) or
            len(parities) != count or
            any(len(p) != d or any(v not in (-1, 1) for v in p) for d, p in zip(dimensions, parities))):
        raise ValueError('Use a complete factor permutation and matching graded state coordinates.')
    tensor = states.reshape(*dimensions, states.shape[1])
    inversions = _graded_inversions(parities, order)
    if inversions:
        signs = np.ones(dimensions, dtype=np.int8)
        for i, j in inversions:
            si, sj = [1]*count, [1]*count
            si[i], sj[j] = dimensions[i], dimensions[j]
            odd_i = np.array(parities[i]).reshape(si) == -1
            odd_j = np.array(parities[j]).reshape(sj) == -1
            signs *= 1 - 2*(odd_i & odd_j)
        tensor = tensor * signs[..., None]
    return tensor.transpose(*order, len(dimensions)).reshape(states.shape)


def reordered_indices(dimensions, parities, rows, order, *, graded=True):
    """Validated product coordinates in a new tensor order, with O(rows) work.

    Subsystem reshapes can reorder unequal local spaces. Physical symmetry
    actions impose their additional space-preservation check at their owner.
    Both use precisely the same graded coordinate arithmetic here.
    Identity order returns the supplied rows without copying; callers must not
    mutate that view. Nonidentity orders allocate new coordinates.
    """
    if all(i == axis for i, axis in enumerate(order)):
        return rows, np.ones(len(rows), np.int8)
    strides = [math.prod(dimensions[i+1:]) for i in range(len(dimensions))]
    destinations = np.zeros(len(rows), product_indices.dtype(math.prod(dimensions)))
    for axis in order:
        destinations *= dimensions[axis]
        destinations += rows//strides[axis] % dimensions[axis]
    signs = np.ones(len(rows), np.int8)
    if graded:
        # Group inversions by their first endpoint, keeping only O(rows)
        # workspace even for long chains with large local spaces.
        inversions = {}
        for i, j in _graded_inversions(parities, order):
            inversions.setdefault(i, []).append(j)
        for i, following in inversions.items():
            crossing = np.zeros(len(rows), np.bool_)
            for j in following:
                crossing ^= np.asarray(parities[j], np.int8)[product_indices.digits(rows, strides[j], dimensions[j])] == -1
            odd = np.asarray(parities[i], np.int8)[product_indices.digits(rows, strides[i], dimensions[i])] == -1
            signs *= 1-2*(odd & crossing)
    return destinations, signs
