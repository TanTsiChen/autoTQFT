"""Graded translation coordinates and matrix-free representative-row action.

Reuse the qualified orbit/character and local-transition mathematics. SciPy
owns LinearOperator and the selected eigensolver remains in ed. No many-body
matrix, solve policy, memory gate, old sector contract or result envelope.
Hamiltonian.translations establishes the physical symmetry before constructing
this representation. This is ordinary finite translation, not magnetic
translation or an inference of a physical ground-state sector.
"""

from itertools import product
import math
from numbers import Integral

import numpy as np
from scipy.sparse.linalg import LinearOperator

from autotqft.numerical.basis import reordered_indices
from autotqft.numerical.precision import double_array
from autotqft.numerical import product_indices
from autotqft.numerical.local_products import row_products, binary_row_product


class TranslationSpace:
    """Shared physical support, translation orbits and compiled local rows.

    Obtain this through Hamiltonian.translations(), which checks conservation
    and Hamiltonian/label invariance. The existing generator maps below check
    closure of the actual physical support, including permuted local equations.
    sector(k) selects a character, not a ground sector.
    A legitimate empty momentum block has dimension zero and is not solved.
    """

    def __init__(self, basis, indices, periods, orders, products, dtype):
        self.basis, self.indices, self.periods = basis, indices, periods
        self.dtype = dtype
        self._terms = row_products(products)
        self._product_dtype = np.result_type(dtype, *(np.result_type(c, *(m.dtype for _, _, m in f))
                                                    for c, f in self._terms))
        self._strides = [math.prod(basis.dimensions[i+1:]) for i in range(len(basis.factors))]
        self._binary = ([binary_row_product(c, f, self._strides) for c, f in self._terms]
                        if indices.dtype.kind != 'O' and all(d == 2 for d in basis.dimensions)
                        else [None]*len(self._terms))
        representative = np.arange(len(indices), dtype=np.int64)
        for order, period in zip(orders, periods):
            moved, _ = reordered_indices(basis.dimensions, basis.parities, indices, order, graded=False)
            positions = np.searchsorted(indices, moved)
            if np.any(positions == len(indices)) or not np.array_equal(indices[positions], moved):
                raise ValueError('Translation does not preserve the selected physical support.')
            for _ in range(period-1):
                representative = np.minimum(representative, representative[positions])
        reps, self._inverse, self._sizes = np.unique(representative, return_inverse=True, return_counts=True)
        self._reps = reps
        # Share physical maps across characters; these are basis coordinates,
        # not Hamiltonian transitions or eigenvectors.
        self._maps = []
        for g in product(*(range(n) for n in periods)):
            order = np.arange(len(basis.factors))
            for generator, power in zip(orders, g):
                for _ in range(power):
                    order = order[np.asarray(generator)]
            moved, signs = reordered_indices(basis.dimensions, basis.parities, indices[reps], order)
            self._maps.append((g, np.searchsorted(indices, moved), signs))
        indices.setflags(write=False)

    def sector(self, momenta):
        """Return (matrix-free Hermitian action, MomentumBasis) for explicit k.

        k contains Python or NumPy integers in [0, period), ordered like the
        selected axes. Boolean and floating-point entries are rejected. Characters
        include exact fermionic stabilizer signs. Real characters use float64
        when H is real; a nonreal character is an explicit complex basis change.
        No physical-space expansion or global H occurs inside its matvec.
        """
        momenta = tuple(momenta)
        if (len(momenta) != len(self.periods) or
                any(not isinstance(k, Integral) or isinstance(k, bool) or not 0 <= k < p
                    for k, p in zip(momenta, self.periods))):
            raise ValueError('Supply one integer momentum modulo each selected period.')
        momenta = tuple(int(k) for k in momenta)
        modulus = math.lcm(2, *self.periods)
        codes = np.full(len(self.indices), -1, np.int64)
        valid = np.ones(len(self._reps), np.bool_)
        for g, positions, signs in self._maps:
            power = -sum(k*x*(modulus//p) for k, x, p in zip(momenta, g, self.periods))
            proposed = (power+(signs == -1)*(modulus//2)) % modulus
            valid &= (codes[positions] == -1) | (codes[positions] == proposed)
            codes[positions] = proposed
        lookup = np.full(len(valid), -1, np.int64)
        lookup[valid] = np.arange(np.count_nonzero(valid))
        real = all(2*k % p == 0 for k, p in zip(momenta, self.periods))
        roots = (np.where(np.arange(modulus) == 0, 1., -1.) if real else
                 np.exp(2j*np.pi*np.arange(modulus, dtype=np.float64)/modulus))
        roots[0], roots[modulus//2] = 1., -1.
        if not real and modulus % 4 == 0:
            roots[modulus//4], roots[3*modulus//4] = 1j, -1j
        columns = lookup[self._inverse]
        amplitudes = roots[codes]/np.sqrt(self._sizes[self._inverse].astype(np.float64))
        amplitudes[columns < 0] = 0
        coordinates = MomentumBasis(self.indices, columns, amplitudes,
                                    self.indices[self._reps[valid]], self._sizes[valid], momenta)
        dtype = np.result_type(self.dtype, amplitudes.dtype)
        compiled = None
        # Compilation has a real startup/runtime cost. Keep small operations
        # on NumPy; qualified repeated actions in larger blocks benefit from
        # compiling the same local products. This does not restrict a solve.
        if len(coordinates.sizes) >= 1024 and all(t is not None for t in self._binary):
            from autotqft.numerical.binary_rows import compile_action
            compiled = compile_action(self._binary, self.indices,
                coordinates.representatives, coordinates.sizes, columns, amplitudes,
                sites=len(self.basis.factors),
                dtype=np.result_type(self._product_dtype, dtype))
        if (compiled is None and len(coordinates.sizes) >= 1024
                and any(d != 2 for d in self.basis.dimensions)):
            from autotqft.numerical.product_rows import compile_action
            compiled = compile_action(self._terms, self.indices, self._strides,
                np.result_type(self._product_dtype, dtype), coordinates=coordinates)

        def apply(states):
            states = double_array(states, 'Momentum Hamiltonian input')
            if not len(coordinates.sizes):
                return np.zeros(states.shape, np.result_type(states.dtype, dtype))
            values = states.reshape(len(coordinates.sizes), -1)
            if compiled is not None:
                result = compiled(values)
                if dtype.kind == states.dtype.kind == 'f':
                    result = result.real
                return result.reshape(states.shape)
            result = np.zeros(values.shape, np.result_type(states.dtype, self._product_dtype, dtype))
            for first in range(0, len(coordinates.sizes), 8192):
                rows = coordinates.representatives[first:first+8192]
                scale = np.sqrt(coordinates.sizes[first:first+len(rows)].astype(np.float64))
                for (coefficient, factors), binary in zip(self._terms, self._binary):
                    if binary is not None:
                        flip, sign, mask, required, phase = binary
                        selected = np.flatnonzero((rows & mask) == required)
                        inputs = rows[selected]
                        weights = np.full(len(selected), phase, dtype=self._product_dtype)
                        if sign:
                            weights *= 1-2*(np.bitwise_count(inputs & sign) & 1).astype(np.int8)
                        inputs = inputs ^ flip
                    else:
                        inputs = rows.copy()
                        weights = np.full(len(rows), coefficient, dtype=self._product_dtype)
                        for site, table, elements in factors:
                            digit = product_indices.digits(rows, self._strides[site], len(table))
                            inputs += (table[digit]-digit).astype(rows.dtype)*self._strides[site]
                            weights *= elements[digit]
                        selected = np.flatnonzero(weights != 0)
                        inputs, weights = inputs[selected], weights[selected]
                    positions = np.searchsorted(self.indices, inputs)
                    destination = columns[positions]
                    inside = destination >= 0
                    weights = weights[inside]
                    selected, positions, destination = selected[inside], positions[inside], destination[inside]
                    result[first+selected] += (scale[selected]*weights*amplitudes[positions])[:, None]*values[destination]
            if dtype.kind == states.dtype.kind == 'f':
                result = result.real
            return result.reshape(states.shape)

        return LinearOperator((len(coordinates.sizes),)*2, dtype=dtype, matvec=apply, matmat=apply), coordinates


class MomentumBasis:
    """An isometric orbit basis Q on explicit product indices, independent of H.

    The minimum product index of each retained orbit has positive amplitude.
    Expand for physical measurements/storage; compress applies Q†, including
    for a warm start. Compression is a projection, not a membership assertion.
    Save physical arrays with the ordinary vectors tool; no extra archive type.
    """

    def __init__(self, indices, columns, amplitudes, representatives, sizes, momenta):
        self.indices, self.columns, self.amplitudes = indices, columns, amplitudes
        self.representatives, self.sizes, self.momenta = representatives, sizes, momenta
        for a in (indices, columns, amplitudes, representatives, sizes):
            a.setflags(write=False)

    def expand(self, states):
        states = double_array(states, 'Momentum state coordinates')
        if states.ndim != 2 or len(states) != len(self.sizes) or not np.all(np.isfinite(states)):
            raise ValueError('Supply finite columns in this momentum basis.')
        result = np.zeros((len(self.indices), states.shape[1]), np.result_type(states.dtype, self.amplitudes.dtype))
        for first in range(0, len(self.indices), 8192):
            last = min(len(self.indices), first+8192)
            columns = self.columns[first:last]
            valid = columns >= 0
            result[first:last][valid] = self.amplitudes[first:last][valid, None]*states[columns[valid]]
        return result

    def compress(self, states):
        """Apply Q-dagger on exactly self.indices in their recorded row order.

        expand(compress(V)) is the unnormalized momentum component of V,
        not a statement that V belongs to this sector or spans its low states.
        Inspect its norm and recheck H after normalizing a selected component;
        projection can amplify state error. No solve or normalization occurs.
        """
        states = double_array(states, 'Physical state coordinates')
        if states.ndim != 2 or len(states) != len(self.indices) or not np.all(np.isfinite(states)):
            raise ValueError('Supply finite columns on this physical product support.')
        result = np.zeros((len(self.sizes), states.shape[1]), np.result_type(states.dtype, self.amplitudes.dtype))
        valid = self.columns >= 0
        for column in range(states.shape[1]):
            np.add.at(result[:, column], self.columns[valid], self.amplitudes[valid].conj()*states[valid, column])
        return result
