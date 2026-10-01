"""Mandatory binary64 arithmetic at numerical array and kernel boundaries.

Real data use float64; complex data use two binary64 components (complex128).
Reject other floating formats before conversion: widening an already rounded
single-precision result cannot restore its scientific information. Exact
integer/rational algebra, dimensions, indices and Boolean masks remain exact.
"""

import numpy as np


# Consistency of independently contracted normalized physical overlaps. This
# is separate from a solver tolerance or an empirical observable difference.
OVERLAP_CONSISTENCY_TOLERANCE = 1e-10

# Existing default for normalized MES input frames and small overlap solves.
# A requested finite-overlap diagnostic cannot loosen source validity/rank.
MODULAR_INPUT_TOLERANCE = 1e-7

# Absolute scales in the supplied Hamiltonian's energy units. They describe
# construction, not eigensolver residuals or physical agreement. No extensive
# real background enters either decision.
CONSTRUCTION_TOLERANCE = 1e-10
REALNESS_TOLERANCE = 1e-12


def real_numeric_matrix(matrix, *, physical_imaginary=False):
    """Use real double for entrywise negligible imaginary residue.

    Return the discarded Frobenius norm for operator-error accounting. Already
    real arrays take no scan or copy. A known imaginary physical definition is
    preserved, regardless of units or background energy. The threshold concerns
    numerical residue; this helper does not assert Hermiticity.
    """
    from scipy import sparse
    require_double_dtype(matrix.dtype, 'Numerical matrix')
    if matrix.dtype.kind == 'f' or physical_imaginary:
        return matrix, 0.
    data = matrix.data if sparse.issparse(matrix) else matrix
    if not np.all(np.isfinite(data)):
        raise PrecisionError('Numerical matrix must have finite entries before arithmetic selection.')
    if float(np.max(np.abs(data.imag), initial=0.)) > REALNESS_TOLERANCE:
        return matrix, 0.
    error = float(np.linalg.norm(data.imag.ravel()))
    return matrix.real.astype(np.float64), error


def product_imaginary_bound(terms):
    """Cheap operator-norm bound for Im(sum c tensor A), using local factors.

    Row/column absolute sums bound each real/imaginary factor's spectral norm;
    identities on untouched sites cost one. Re/Im multiplication retains the
    distinction between a real YY product and a genuinely imaginary Y term.
    Canonical term cancellation belongs to the preceding exact compiler. An
    inconclusive bound leaves complex arithmetic in place.
    """
    total = 0.
    for coefficient, factors in terms:
        real, imaginary = abs(np.real(coefficient)), abs(np.imag(coefficient))
        for _, matrix in factors:
            def bound(part):
                absolute = np.abs(part)
                return float(np.sqrt(absolute.sum(axis=0).max()*absolute.sum(axis=1).max()))
            r = bound(matrix.real)
            i = bound(matrix.imag) if matrix.dtype.kind == 'c' else 0.
            real, imaginary = real*r+imaginary*i, real*i+imaginary*r
        total += imaginary
    return float(total)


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


def coordinate_overlap_roundoff(left, right):
    """Floating overlap allowance in normalized candidate coordinates.

    For C* G D, entry errors in G and cancellation in the two products scale
    with the coefficient magnitudes, not the final nearly unit Gram matrix.
    Entry estimates use column one-norms and a binary64 contraction/multiply margin.
    It is not a certified tensor-contraction or physical-state error bound.
    """
    left, right = [double_array(v, 'Candidate coefficients') for v in (left, right)]
    if any(v.ndim != 2 or not all(v.shape) or not np.all(np.isfinite(v)) for v in (left, right)):
        raise ValueError('Use finite nonempty candidate-coordinate matrices.')
    scale = np.outer(np.abs(left).sum(axis=0), np.abs(right).sum(axis=0))
    return 32*np.finfo(np.float64).eps*max(len(left), len(right))*scale
