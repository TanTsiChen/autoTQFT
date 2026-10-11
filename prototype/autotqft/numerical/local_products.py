"""Small local-product transition tables, never a many-body matrix.

This preserves the qualified two-level masked-permutation lowering. It is
coordinate/compiler arithmetic using NumPy, not a solver or model-specific
optimization. General local matrices retain their complete row transitions.
"""

from itertools import product

import numpy as np


def binary_row_product(coefficient, monomial, strides):
    """A supported two-level product is a masked signed bit permutation.

    Local zero rows become predicates; equal/opposite nonzero row weights
    become one scalar and one parity mask. General row weights and repeated
    input columns keep their ordinary local-factor action.
    """
    if monomial is None:
        return None
    flip = sign = mask = required = 0
    phase = coefficient
    for axis, columns, elements in monomial:
        active = np.flatnonzero(elements != 0)
        if not len(active):
            return None
        bit = strides[axis]
        if len(active) == 1:
            row = int(active[0])
            mask |= bit
            required |= row*bit
            flip |= (int(columns[row]) ^ row)*bit
            phase *= elements[row]
        else:
            if columns[0] == columns[1] or elements[1] not in (elements[0], -elements[0]):
                return None
            flip |= int(columns[0])*bit
            if elements[1] == -elements[0]:
                sign |= bit
            phase *= elements[0]
    return flip, sign, mask, required, phase



def row_products(products):
    """Compile local input columns/weights of each output digit once."""
    terms = []
    for coefficient, factors in products:
        choices = []
        for site, matrix in factors:
            width = int(np.max(np.count_nonzero(matrix, axis=1)))
            columns = np.zeros((len(matrix), width), np.int64)
            weights = np.zeros(columns.shape, matrix.dtype)
            for i in range(len(matrix)):
                selected = np.flatnonzero(matrix[i])
                columns[i, :len(selected)] = selected
                weights[i, :len(selected)] = matrix[i, selected]
            choices.append([(site, columns[:, i], weights[:, i]) for i in range(width)])
        terms.extend((coefficient, parts) for parts in product(*choices))
    return terms
