"""Standard real-symmetric ARPACK candidates; the consumer owns coverage."""

import numpy as np
import scipy
from scipy.sparse.linalg import ArpackError, ArpackNoConvergence, LinearOperator, eigsh

from autotqft.realization.numerical_precision import require_double_dtype


def runtime():
    """Use the qualified SciPy interface, including its explicit native RNG."""
    if scipy.__version__ != '1.18.0':
        raise ValueError('This ARPACK boundary requires the qualified SciPy 1.18.0 interface.')
    return eigsh


def basis_size(dimension, count, maximum):
    """Allocate Krylov vectors from numerical parameters, never a target GSD."""
    size = min(max(20, 6*count), maximum, dimension-1)
    if size < count+2:
        raise ValueError('ARPACK needs the requested window plus two Krylov vectors.')
    return size


def solve(operator, initial, count, *, basis_limit, max_iterations, seed, observer=None):
    """Retain a complete or native partial return without inferring lowest ranks.

    Machine-precision native stopping does not prove multiplicity coverage or
    forward state accuracy. The surrounding common policy checks all physical
    residuals, independent starts, expansion and complement evidence. A fresh
    seeded native RNG also controls Lanczos breakdown/restart randomness.
    """
    native = runtime()
    require_double_dtype(operator.dtype, 'ARPACK Hamiltonian', real=True)
    require_double_dtype(initial.dtype, 'ARPACK initial vector', real=True)
    n = operator.shape[0]
    if (operator.shape != (n, n) or type(count) is not int or not 1 <= count < n or
            initial.shape != (n, 1) or not np.all(np.isfinite(initial)) or not np.any(initial) or
            type(basis_limit) is not int or not count+2 <= basis_limit < n or
            type(max_iterations) is not int or max_iterations < 1 or type(seed) is not int or seed < 0):
        raise ValueError('Invalid real-symmetric ARPACK search allocation.')
    calls, observation_failures = 0, 0

    def action(vector):
        nonlocal calls, observation_failures
        require_double_dtype(vector.dtype, 'ARPACK action input', real=True)
        value = operator @ vector
        require_double_dtype(value.dtype, 'ARPACK action output', real=True)
        calls += 1
        if observer is not None and (calls == 1 or calls % 128 == 0):
            try:
                observer({'phase': 'native_solver_progress', 'kernel': 'arpack',
                          'requested': count, 'matvecs': calls, 'basis_limit': basis_limit})
            except Exception:
                observation_failures += 1
        return value

    native_seed = [seed, 0x415250, count]
    status = 'returned'
    try:
        # scientific-ref:SciPy_low_energy_algorithms@1.18.0
        energies, states = native(LinearOperator(operator.shape, dtype=np.float64, matvec=action),
            k=count, which='SA', ncv=basis_limit, maxiter=max_iterations, tol=0.,
            v0=initial[:, 0].copy(), rng=np.random.default_rng(native_seed))
    except ArpackNoConvergence as exc:
        energies, states = exc.eigenvalues, exc.eigenvectors
        status = 'native_partial_return'
    except ArpackError as exc:
        raise ValueError(f'ARPACK native solve failed: {exc}') from exc
    require_double_dtype(energies.dtype, 'ARPACK eigenvalues', real=True)
    require_double_dtype(states.dtype, 'ARPACK eigenvectors', real=True)
    return energies, states, {'library': 'scipy', 'version': scipy.__version__,
        'algorithm': 'real_symmetric_ARPACK', 'status': status, 'requested_count': count,
        'returned_count': len(energies), 'basis_limit': basis_limit,
        'max_iterations': max_iterations, 'native_tolerance': 0., 'native_rng_seed': native_seed,
        'numMatvecs': calls, 'observation_failures': observation_failures,
        'scope': 'native candidate eigenpairs; residual and lowest-index coverage remain consumer checks'}
