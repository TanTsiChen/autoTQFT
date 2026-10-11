"""Mandatory binary64 arithmetic at numerical array and kernel boundaries.

Real data use float64; complex data use two binary64 components (complex128).
Reject other floating formats before conversion: widening an already rounded
single-precision result cannot restore its scientific information. Exact
integer/rational algebra, dimensions, indices and Boolean masks remain exact.
"""

import math

import numpy as np


# Absolute scales in the supplied Hamiltonian's energy units. They describe
# construction, not eigensolver residuals or physical agreement. No extensive
# real background enters either decision.
CONSTRUCTION_TOLERANCE = 1e-10
REALNESS_TOLERANCE = 1e-12


def local_matrix_norm_bound(matrix):
    """Bound the spectral norm without SVD, also for nonnormal local factors."""
    return min(float(np.linalg.norm(matrix, 'fro')),
               math.sqrt(float(np.linalg.norm(matrix, 1)))*
               math.sqrt(float(np.linalg.norm(matrix, np.inf))))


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
