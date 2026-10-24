"""Optional compiled action of qualified local products on explicit support.

Each worker owns output rows. Local row tables come from local_products;
charge conservation/support and momentum coordinates belong to their existing
constructors. Binary fixed-population ranking keeps its faster specialized path.
This fallback searches the selected support through a bounded coarse directory,
never an ambient Hilbert-space lookup or a stored many-body transition table.
"""

import math

import numpy as np

_compiled = None


def _compile():
    from numba import njit, prange

    @njit(cache=True, parallel=True, fastmath=False)
    def apply(values, indices, representatives, sizes, columns, amplitudes,
              coefficients, terms, strides, factors, inputs, weights,
              directory, shift, digit_strides, digit_dimensions, digit_axes):
        out = np.empty(values.shape, dtype=values.dtype)
        for i in prange(len(representatives)):
            for j in range(values.shape[1]):
                out[i, j] = 0
            row = representatives[i]
            # Many products use the same site. Decode its integer coordinate
            # once per output row, without a support-by-sites cache.
            digits = np.empty(len(digit_strides), np.int64)
            for d in range(len(digits)):
                digits[d] = (row // digit_strides[d]) % digit_dimensions[d]
            for t in range(len(coefficients)):
                destination = row
                weight = coefficients[t]
                for f in range(terms[t], terms[t+1]):
                    first = factors[f]
                    digit = digits[digit_axes[f]]
                    weight *= weights[first+digit]
                    if weight == 0:
                        break
                    destination += (inputs[first+digit]-digit)*strides[f]
                if weight == 0:
                    continue
                bucket = destination >> shift
                lo, hi = directory[bucket], directory[bucket+1]
                position = lo + np.searchsorted(indices[lo:hi], destination)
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
    digit_map, digit_axes = {}, []
    for coefficient, local in products:
        coefficients.append(coefficient)
        for site, columns, elements in local:
            local_strides.append(strides[site])
            key = (strides[site], len(columns))
            digit_axes.append(digit_map.setdefault(key, len(digit_map)))
            inputs.extend(columns)
            weights.extend(elements)
            factors.append(len(inputs))
        terms.append(len(local_strides))
    digit_strides = np.asarray([key[0] for key in digit_map], dtype=np.int64)
    digit_dimensions = np.asarray([key[1] for key in digit_map], dtype=np.int64)
    digit_axes = np.asarray(digit_axes, dtype=np.int64)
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

    # At most 2**16+1 int64 entries, independent of the ambient dimension.
    # Append the support length rather than forming a possibly overflowing
    # upper endpoint when the largest coordinate is int64's maximum.
    maximum = int(indices[-1])
    shift = max(0, maximum.bit_length()-16)
    edges = np.arange((maximum >> shift)+1, dtype=np.int64) << shift
    directory = np.append(np.searchsorted(indices, edges), len(indices))

    def apply(values):
        values = np.asarray(values, dtype=np.result_type(values.dtype, dtype))
        return _compiled(values, indices, representatives, sizes, columns, amplitudes,
                         coefficients, terms, local_strides, factors, inputs, weights,
                         directory, shift, digit_strides, digit_dimensions, digit_axes)

    return apply
