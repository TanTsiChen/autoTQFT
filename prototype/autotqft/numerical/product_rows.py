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
_blocks_compiled = None


def _block_tables(products, strides, dtype):
    """Sum repeated small supports before applying them to many-body rows.

    This is a compiler representation choice, not a physical truncation. Large
    supports (including long Jordan-Wigner strings) keep the product path.
    Sparse elementary interactions do not pay for local dense construction.
    The existing caller has already established conserved physical support.
    """
    groups = {}
    for coefficient, factors in products:
        key = tuple((site, len(columns)) for site, columns, _ in factors)
        groups.setdefault(key, []).append((coefficient, factors))
    # A dense local block has at most its local dimension many destinations
    # per row. Fuse only if some support has more product rows than that bound.
    if not any(len(group) > math.prod(d for _, d in key)
               for key, group in groups.items()):
        return None
    for key in groups:
        # Bound an individual temporary local matrix to <= 1 MiB in complex128.
        # Falling back changes only execution, never coefficients or support.
        if (math.prod(d for _, d in key)**2 > 65536 or
                sum((d-1)*int(strides[site]) for site, d in key) > np.iinfo(np.int64).max):
            return None
    from scipy.sparse import csr_matrix

    sites, dimensions, starts, row_starts = [], [], [0], []
    pointers, changes, weights = [0], [], []
    for key, terms in groups.items():
        dims = tuple(d for _, d in key)
        size = math.prod(dims)
        digits = np.array(list(np.ndindex(dims)), dtype=np.int64).reshape(size, len(dims))
        offsets = sum((digits[:, i]*strides[site] for i, (site, _) in enumerate(key)),
                      np.zeros(size, np.int64))
        matrix = np.zeros((size, size), dtype=dtype)
        for coefficient, factors in terms:
            columns = np.zeros(size, np.int64)
            values = np.full(size, coefficient, dtype=dtype)
            for i, (_, local_columns, elements) in enumerate(factors):
                columns = columns*len(local_columns)+local_columns[digits[:, i]]
                values *= elements[digits[:, i]]
            matrix[np.arange(size), columns] += values
        # Native sparse storage removes exact zeros only. Tiny genuine terms
        # survive; no dropped-entry tolerance is inherited from experiments.
        block = csr_matrix(matrix)
        row_starts.append(len(pointers)-1)
        pointers.extend((block.indptr[1:]+len(weights)).tolist())
        rows = np.repeat(np.arange(size), np.diff(block.indptr))
        changes.extend((offsets[block.indices]-offsets[rows]).tolist())
        weights.extend(block.data.tolist())
        sites.extend(site for site, _ in key)
        dimensions.extend(dims)
        starts.append(len(sites))
    return (*[np.asarray(x, dtype=np.int64) for x in
              (sites, dimensions, starts, row_starts, pointers, changes)],
            np.asarray(weights, dtype=dtype))


def _compile_blocks():
    from numba import njit, prange

    @njit(cache=True, parallel=True, fastmath=False)
    def apply(values, indices, representatives, sizes, columns, amplitudes,
              strides, sites, dimensions, starts, row_starts, pointers, changes,
              weights, directory, shift):
        out = np.zeros(values.shape, dtype=values.dtype)
        for rr in prange(len(representatives)):
            # prange may infer an unsigned loop index; physical coordinates
            # and negative local transition offsets require signed arithmetic.
            i = np.int64(rr)
            row = representatives[i]
            for group in range(len(row_starts)):
                local = 0
                for f in range(starts[group], starts[group+1]):
                    digit = (row//strides[sites[f]]) % dimensions[f]
                    local = local*dimensions[f]+digit
                p = row_starts[group]+local
                for z in range(pointers[p], pointers[p+1]):
                    destination = row+changes[z]
                    bucket = destination >> shift
                    lo, hi = directory[bucket], directory[bucket+1]
                    position = lo+np.searchsorted(indices[lo:hi], destination)
                    weight = weights[z]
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
    global _compiled, _blocks_compiled
    if _compiled is None:
        try:
            _compiled = _compile()
        except ModuleNotFoundError as error:
            if error.name != 'numba':
                raise
            return None
    # Prepare only the selected representation; do not also compile/retain
    # every individual product after successfully fusing its local supports.
    blocks = _block_tables(products, strides, dtype)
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
    if blocks is not None:
        if _blocks_compiled is None:
            _blocks_compiled = _compile_blocks()
        physical_strides = np.asarray(strides, dtype=np.int64)

        def apply(values):
            values = np.asarray(values, dtype=np.result_type(values.dtype, dtype))
            return _blocks_compiled(values, indices, representatives, sizes, columns, amplitudes,
                                    physical_strides, *blocks, directory, shift)

        return apply
    coefficients, terms, local_strides = [], [0], []
    factors, inputs, weights = [0], [], []
    digit_map, digit_axes = {}, []
    for coefficient, local in products:
        coefficients.append(coefficient)
        for site, local_columns, elements in local:
            local_strides.append(strides[site])
            key = (strides[site], len(local_columns))
            digit_axes.append(digit_map.setdefault(key, len(digit_map)))
            inputs.extend(local_columns)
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
    def apply(values):
        values = np.asarray(values, dtype=np.result_type(values.dtype, dtype))
        return _compiled(values, indices, representatives, sizes, columns, amplitudes,
                         coefficients, terms, local_strides, factors, inputs, weights,
                         directory, shift, digit_strides, digit_dimensions, digit_axes)

    return apply
