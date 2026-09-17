"""Mandatory binary64 arithmetic at numerical array and kernel boundaries.

Real data use float64; complex data use two binary64 components (complex128).
Reject other floating formats before conversion: widening an already rounded
single-precision result cannot restore its scientific information. Exact
integer/rational algebra, dimensions, indices and Boolean masks remain exact.
"""

import numpy as np


class PrecisionError(ValueError):
    """A numerical producer or consumer violates the double-precision contract."""


def require_double_dtype(dtype, name, *, real=False):
    """Check a declared/operator/native dtype without allocating or casting."""
    if dtype is None:
        raise PrecisionError(f"{name} must declare its double-precision dtype.")
    dtype = np.dtype(dtype)
    if not ((dtype.kind == 'f' and dtype.itemsize == 8) or
            (not real and dtype.kind == 'c' and dtype.itemsize == 16)):
        expected = 'float64' if real else 'float64 or complex128'
        raise PrecisionError(f"{name} requires {expected}; received {dtype}. No precision conversion is permitted.")


def double_array(value, name, *, real=False):
    """Read numerical values; preserve double buffers and convert exact integers.

    Python float/complex literals are already double precision. Integer-valued
    literal arrays may enter floating arithmetic, but floating arrays/scalars
    in any other format are refused, including those nested in Python lists.
    """
    if isinstance(value, (list, tuple)):
        for part in value:
            if isinstance(part, (list, tuple)) or hasattr(part, 'dtype'):
                double_array(part, name, real=real)
    result = np.asarray(value)
    if result.dtype.kind in 'iu':
        result = result.astype(np.float64)
    require_double_dtype(result.dtype, name, real=real)
    return result


def double_action(operator, vectors):
    """Check an operator's actual output before another kernel can upcast it."""
    require_double_dtype(getattr(operator, 'dtype', None), 'Numerical operator')
    require_double_dtype(vectors.dtype, 'Operator input')
    result = operator @ vectors
    require_double_dtype(result.dtype, 'Operator output')
    return result
