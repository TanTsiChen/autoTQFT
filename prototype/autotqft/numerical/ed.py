"""One explicit standard Hermitian solve, returning physical numerical arrays.

Hamiltonian construction owns Hermiticity and arithmetic selection. The action
is matrix-free; full diagonalization is a separate small reference calculation.
Selecting a low-energy manifold, increasing k and choosing recovery are research
decisions, not hidden work inside this function.

For a symmetry calculation, form h.translations(...).sector(momenta), solve
that action, expand its columns and save them with vectors.save(...,
indices=coordinates.indices). Solve real and complex actions in separate fresh
Python processes; PETSc has one scalar build per process. Ordinary physical
NPZ arrays can then be loaded/combined independently of either solver process.
No block is a ground sector merely because it was selected. Combine its energy
evidence with the relevant other sectors before interpreting a global spectrum.
"""

import numpy as np
from scipy.sparse.linalg import LinearOperator

from autotqft.numerical import slepc_solver
from autotqft.numerical.precision import (
    CONSTRUCTION_TOLERANCE, double_array, require_double_dtype)


def solver_workspace_bytes(dimension, count, dtype, *, method='lobpcg'):
    """Estimate this solve's extra workspace without constructing H or loading PETSc.

    Use the selected sector dimension, arithmetic and requested count. This
    includes the native workspace, returned columns/accuracy checks and spare
    allocator capacity. Add the command's resident data (including any initial
    columns), Hamiltonian/preconditioner action workspace and runtime separately.
    It is not a whole-process estimate or a resource admission decision.
    Later expansion, another method and measurements are separate operations.
    For this adapter's qualified native configuration, LOBPCG applies H to
    blocks up to 3*count columns; GD applies H columnwise. Final residual
    checks also apply H one column at a time. The native basis limit is not
    the callback width. Caller-written analyses may of course apply wider blocks.
    A one-dimensional block has only scalar-action/output workspace and needs
    no iterative runtime. Its operator callback and process remain excluded.
    """
    if (type(dimension) is int and dimension == 1 and type(count) is int
            and count == 1 and method in {'lobpcg', 'gd'}):
        require_double_dtype(dtype, 'Scalar ED workspace')
        return 16*np.dtype(dtype).itemsize+64
    return slepc_solver.workspace_bytes(dimension, count, dtype, method=method)


def solve(operator, count, *, initial=None, method='lobpcg', residual_tolerance=1e-8,
          max_iterations=800, seed=0, preconditioner=None, observer=None, stop_requested=None):
    """Return (energies, vectors, diagnostics) from one selected native solve.

    ``initial`` contains zero to k retained columns in the action's coordinates.
    They seed the full requested problem; no state is projected out. Remaining
    directions and orthogonalization are supplied by SLEPc. There is no claim of
    persisted Krylov work or a guaranteed speedup. Same-k refinement and explicit
    k expansion at fixed H use this same operation; cold solving is the default.
    Use a fresh cold solve for a changed H: a retained invariant excited space
    can satisfy residual convergence without finding the lowest states.
    ``gd`` selects the robust standard method explicitly.
    For a one-dimensional block the sole coordinate is already an eigenvector:
    read its scalar action without loading an iterative solver. This neither
    changes the requested count nor assembles a larger reference matrix.

    ``residual_tolerance`` is an absolute residual in the supplied energy units,
    both for the native normalized iterates and for the returned pairs checked
    by norm(Hv-Ev)/norm(v). The independent Frobenius Gram check uses 1e-8.
    Return these diagnostics separately: native convergence does not replace
    the final residual, and neither check determines physical usefulness.
    Finite candidates remain reusable even when a requested target is unmet.
    No check here proves lowest-k coverage, multiplicity or a physical gap.

    Optional ``stop_requested`` is a zero-argument caller control, for example
    ``Path('stop').exists``. A true value at a native iteration checkpoint
    returns the already native-converged candidates through the same accuracy
    checks. It does not save unconverged Ritz vectors or decide how many states
    are scientifically sufficient. Control errors propagate. Ordinary native
    completion/iteration limits take precedence; a scalar action has no
    iteration checkpoint. With no request the solve is unchanged.
    """
    if not isinstance(operator, LinearOperator):
        raise TypeError('Supply a matrix-free Hermitian LinearOperator.')
    if stop_requested is not None and not callable(stop_requested):
        raise TypeError('stop_requested must be a callable or None.')
    n = operator.shape[0]
    retained = None
    if initial is not None:
        retained = double_array(initial, 'ED initial vectors')
    if operator.shape == (1, 1) and type(count) is int and count == 1 and method in {'lobpcg', 'gd'}:
        require_double_dtype(operator.dtype, 'Scalar ED action')
        if (type(max_iterations) is not int or max_iterations < 1 or
                type(seed) is not int or seed < 0 or
                not np.isfinite(residual_tolerance) or residual_tolerance <= 0):
            raise ValueError('Invalid Hermitian solve input.')
        if retained is not None:
            require_double_dtype(retained.dtype, 'Scalar ED initial columns', real=operator.dtype.kind == 'f')
            if (retained.ndim != 2 or retained.shape[0] != 1 or retained.shape[1] > 1
                    or not np.all(np.isfinite(retained))):
                raise ValueError('Initial vectors must be finite columns in the action coordinates, at most k.')
        states = np.ones((1, 1), dtype=operator.dtype)
        value = operator @ states[:, 0]
        require_double_dtype(value.dtype, 'Scalar ED action output', real=operator.dtype.kind == 'f')
        if value.shape != (1,) or not np.all(np.isfinite(value)):
            raise FloatingPointError('Invalid scalar Hamiltonian action.')
        if 2*abs(value[0].imag) > CONSTRUCTION_TOLERANCE:
            raise ValueError('The scalar action is not Hermitian within the construction tolerance.')
        energies = np.array([value[0].real], dtype=np.float64)
        native = {'algorithm': 'scalar_action', 'status': 'returned',
                  'requested_count': 1, 'returned_count': 1, 'scalar_dtype': operator.dtype.name,
                  'iterations': 0, 'numMatvecs': 1, 'observation_failures': 0}
        if observer is not None:
            try:
                observer({'phase': 'scalar_solve', 'requested': 1, 'returned': 1, 'status': 'returned'})
            except Exception:
                native['observation_failures'] += 1
    else:
        energies, states, native = slepc_solver.solve(operator, retained, count, method=method,
            absolute_tolerance=residual_tolerance, max_iterations=max_iterations, seed=seed,
            preconditioner=preconditioner, observer=observer, stop_requested=stop_requested)
    require_double_dtype(energies.dtype, 'ED energies', real=True)
    require_double_dtype(states.dtype, 'ED vectors', real=operator.dtype.kind == 'f')
    if (energies.ndim != 1 or states.shape != (n, len(energies))
            or len(energies) > count or np.any(np.diff(energies) < 0)
            or not np.all(np.isfinite(energies)) or not np.all(np.isfinite(states))):
        raise FloatingPointError('Native solver returned invalid eigenpairs.')
    residuals = np.empty(len(energies), np.float64)
    # One extra physical vector at a time, rather than another full n-by-k block.
    for i, energy in enumerate(energies):
        applied = operator @ states[:, i]
        require_double_dtype(applied.dtype, 'ED residual action', real=operator.dtype.kind == 'f')
        residuals[i] = np.linalg.norm(applied-energy*states[:, i])
    gram = states.conj().T @ states
    norms = np.sqrt(gram.diagonal().real)
    gram_error = float(np.linalg.norm(gram-np.eye(len(energies)), 'fro'))
    if (np.any(norms == 0) or not np.all(np.isfinite(norms))
            or not np.all(np.isfinite(residuals)) or not np.isfinite(gram_error)):
        raise FloatingPointError('Invalid returned eigenpair norms or residuals.')
    absolute_residuals = residuals/norms
    return energies, states, {
        'native': native, 'retained_initial_columns': 0 if retained is None else retained.shape[1],
        'absolute_residual_norms': absolute_residuals.tolist(),
        'residual_tolerance_met': (absolute_residuals <= residual_tolerance).tolist(),
        'orthonormality_frobenius_error': gram_error,
        'orthonormality_tolerance_met': bool(gram_error <= 1e-8),
        'residual_tolerance': residual_tolerance, 'orthonormality_tolerance': 1e-8,
        'scope': 'Returned-pair accuracy only; native partial returns remain partial, with no spectral-coverage inference.'}
