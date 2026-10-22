"""Optional compiled local-product action on a fixed-occupation binary support.

Numba parallelizes independent output rows, not the eigensolver. The small binomial
table ranks product coordinates; no Hamiltonian entries or transitions are
stored. Other local spaces and charge supports use the explicit-support action,
with the ordinary NumPy fallback when compilation is unavailable.
"""

import math

import numpy as np

_compiled = None


def _compile():
    from numba import njit, prange

    @njit(cache=True, parallel=True, fastmath=False)
    def apply(values, representatives, sizes, columns, amplitudes,
              flips, signs, masks, required, phases, ranks, populations):
        out = np.empty(values.shape, dtype=values.dtype)
        # A worker owns whole output rows. Inputs and coordinate maps are
        # shared read-only; term accumulation order within each row is unchanged.
        for i in prange(len(representatives)):
            for j in range(values.shape[1]):
                out[i, j] = 0
            row = representatives[i]
            scale = math.sqrt(sizes[i])
            for t in range(len(flips)):
                if row & masks[t] != required[t]:
                    continue
                bits = row ^ flips[t]
                position = used = 0
                for chunk in range(ranks.shape[0]):
                    byte = int(bits & np.uint64(255))
                    position += ranks[chunk, used, byte]
                    used += populations[byte]
                    bits >>= np.uint64(8)
                destination = columns[position]
                if destination < 0:
                    continue
                parity = row & signs[t]
                sign = 1
                while parity:
                    sign = -sign
                    parity &= parity-np.uint64(1)
                weight = scale*sign*phases[t]*amplitudes[position]
                for j in range(values.shape[1]):
                    out[i, j] += weight*values[destination, j]
        return out

    return apply


def compile_action(terms, indices, representatives, sizes, columns, amplitudes,
                   *, sites, dtype):
    """Return a local-row callable, or None for a different representation.

    ``terms`` are the qualified masked bit products, including fermionic signs.
    Sorted unique indices come from the physical support constructor. Constant
    population plus the binomial cardinality establish the entire support on
    which this coordinate ranking is valid; parity-only and joint restricted
    supports do not accidentally enter this path.
    """
    if (not terms or not len(indices) or indices.dtype.kind == 'O' or sites > 63
            or any(t is None for t in terms)):
        return None
    population = int(indices[0]).bit_count()
    if (len(indices) != math.comb(sites, population)
            or np.any(np.bitwise_count(indices) != population)):
        return None
    # Do not load a compiler for an inapplicable support. Share its dispatcher
    # across momentum blocks; only native code, not scientific data, is cached.
    global _compiled
    if _compiled is None:
        try:
            _compiled = _compile()
        except ModuleNotFoundError as error:
            if error.name != 'numba':
                raise
            return None
    chunks = (sites+7)//8
    populations = np.array([x.bit_count() for x in range(256)], np.int64)
    ranks = np.zeros((chunks, population+1, 256), np.int64)
    for chunk in range(chunks):
        for used in range(population+1):
            for byte in range(256):
                order, value = used, 0
                for bit in range(8):
                    if byte & (1 << bit):
                        order += 1
                        position = 8*chunk+bit
                        value += math.comb(position, order) if position >= order else 0
                ranks[chunk, used, byte] = value
    flips, signs, masks, required = (np.array([t[i] for t in terms], np.uint64)
                                    for i in range(4))
    phases = np.array([t[4] for t in terms], dtype=dtype)
    representatives = representatives.astype(np.uint64)

    def apply(values):
        # A real physical action can have complex local factors. Preserve that
        # workspace, and also complex vectors supplied to a real operator.
        values = np.asarray(values, dtype=np.result_type(values.dtype, dtype))
        return _compiled(values, representatives, sizes, columns, amplitudes,
                      flips, signs, masks, required, phases, ranks, populations)

    return apply
