"""Optional compiled action of qualified local products on explicit support.

Each worker owns output rows. Local row tables come from local_products;
charge conservation/support and momentum coordinates belong to their existing
constructors. Binary fixed-population ranking keeps its faster specialized path.
This fallback uses binary search on the selected support, never an ambient
Hilbert-space lookup or a stored many-body Hamiltonian/transition table.
"""

import math

import numpy as np

_compiled = None


def _compile():
    from numba import njit, prange

    @njit(cache=True, parallel=True, fastmath=False)
    def apply(values, indices, representatives, sizes, columns, amplitudes,
              coefficients, terms, strides, factors, inputs, weights):
        out = np.empty(values.shape, dtype=values.dtype)
        for i in prange(len(representatives)):
            for j in range(values.shape[1]):
                out[i, j] = 0
            row = representatives[i]
            for t in range(len(coefficients)):
                destination = row
                weight = coefficients[t]
                for f in range(terms[t], terms[t+1]):
                    first = factors[f]
                    digit = (row // strides[f]) % (factors[f+1]-first)
                    weight *= weights[first+digit]
                    if weight == 0:
                        break
                    destination += (inputs[first+digit]-digit)*strides[f]
                if weight == 0:
                    continue
                position = np.searchsorted(indices, destination)
                if columns is None:
                    column = position
                else:
                    column = columns[position]
                    if column < 0:
                        continue
                    weight *= math.sqrt(sizes[i])*amplitudes[position]
                for j in range(values.shape[1]):
                    out[i, j] += weight*values[column, j]
        return out

    return apply


def compile_action(products, indices, strides, dtype, *, coordinates=None):
    """Compile existing row products, or return None for unsupported indices.

    Sorted complete physical support and conserved products are established by
    the caller. Optional coordinates are its existing MomentumBasis, not a new
    physical representation. Empty/wide-index inputs and absent Numba keep the
    ordinary NumPy action. Compilation does not enumerate physical support.
    """
    if (not products or not len(indices) or indices.dtype != np.dtype('int64')
            or any(s > np.iinfo(np.int64).max for s in strides)):
        return None
    global _compiled
    if _compiled is None:
        try:
            _compiled = _compile()
        except ModuleNotFoundError as error:
            if error.name != 'numba':
                raise
            return None
    coefficients, terms, local_strides = [], [0], []
    factors, inputs, weights = [0], [], []
    for coefficient, local in products:
        coefficients.append(coefficient)
        for site, columns, elements in local:
            local_strides.append(strides[site])
            inputs.extend(columns)
            weights.extend(elements)
            factors.append(len(inputs))
        terms.append(len(local_strides))
    coefficients = np.asarray(coefficients, dtype=dtype)
    terms, local_strides, factors, inputs = (
        np.asarray(x, dtype=np.int64) for x in (terms, local_strides, factors, inputs))
    weights = np.asarray(weights, dtype=dtype)
    if coordinates is None:
        representatives = indices
        sizes = columns = amplitudes = None
    else:
        representatives, sizes = coordinates.representatives, coordinates.sizes
        columns, amplitudes = coordinates.columns, coordinates.amplitudes

    def apply(values):
        values = np.asarray(values, dtype=np.result_type(values.dtype, dtype))
        return _compiled(values, indices, representatives, sizes, columns, amplitudes,
                         coefficients, terms, local_strides, factors, inputs, weights)

    return apply
