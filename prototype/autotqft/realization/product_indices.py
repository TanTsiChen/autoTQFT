"""Exact physical product coordinates, distinct from allocated array indices.

An affordable charge sector can live in a product space exceeding int64.
Keep the usual int64 path where possible; use Python integers only for
larger physical labels. Matrix/state row numbers remain native array indices,
and physical amplitudes remain double precision. No ambient ket is allocated.
"""

import sys

import numpy as np


def dtype(dimension):
    return np.int64 if dimension-1 <= np.iinfo(np.int64).max else object


def array(values, dimension=None, *, ordered=True):
    """Validate exact coordinates without an intermediate float conversion."""
    rows = values if isinstance(values, np.ndarray) else np.asarray(values, dtype=object)
    if (rows.ndim != 1 or not len(rows) or
            rows.dtype.kind not in 'iuO' or
            rows.dtype.kind == 'O' and any(
                isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, np.integer)) for v in rows)):
        raise ValueError('Use exact integer physical product indices.')
    bound = dimension if dimension is not None else int(max(rows))+1
    rows = rows.astype(dtype(bound), copy=False)
    if rows.dtype.kind == 'O' and any(type(v) is not int for v in rows):
        rows = np.asarray([int(v) for v in rows], dtype=object)
    if (np.any(rows < 0) or dimension is not None and np.any(rows >= dimension) or
            ordered and np.any(rows[1:] <= rows[:-1])):
        raise ValueError('Use in-range physical product indices, sorted and unique when ordered.')
    return rows


def digits(rows, stride, dimension):
    """Local digits fit native indices even when their product labels do not."""
    return (rows//stride % dimension).astype(np.intp, copy=False)


def storage_bytes(dimension, count):
    item = 8 if dtype(dimension) is np.int64 else np.dtype(object).itemsize+sys.getsizeof(dimension-1)
    return item*count


def encode(values, dimension):
    """Keep ordinary integer archives; save larger labels as decimal strings.

    NumPy object pickles are never written or enabled when reading an archive.
    """
    rows = array(values, dimension)
    return rows if rows.dtype.kind != 'O' else rows.astype(str)


def decode(values, dimension):
    if values.dtype.kind == 'U':
        if values.ndim != 1 or any(not s or any(c not in '0123456789' for c in s) for s in values):
            raise ValueError('Invalid exact physical coordinate encoding.')
        rows = np.asarray([int(s) for s in values], dtype=object)
        if any(str(i) != s for i, s in zip(rows, values)):
            raise ValueError('Physical coordinate strings must use canonical decimal integers.')
        return array(rows, dimension)
    return array(values, dimension)
