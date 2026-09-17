"""Bounded block residual expansion with thick Rayleigh--Ritz restarts.

This searches the complete physical space through an operator action. It
neither locks approximate eigenvectors nor supplies lowest-index coverage.
The caller checks every prescribed returned pair and independent starts.
"""

import math

import numpy as np
from scipy import linalg
from scipy.linalg.blas import get_blas_funcs
from autotqft.realization.numerical_precision import double_array, double_action, require_double_dtype


def solve(operator, initial, *, wanted, basis_limit, max_iterations, tolerance, observer=None,
          preconditioner=None):
    """Retain a working Ritz block and grow its residual search space.

    scientific-ref:SLEPc_block_Rayleigh_Ritz@3.25.1
    Use the ordinary Hermitian Ritz projection, optional positive preconditioning,
    two-pass block orthogonalization and thick restart. Rank filtering removes
    dependent *search directions*, never physical sectors or requested states.
    Fixed Fortran buffers and conjugate BLAS products avoid repeated copies of
    the entire tall basis. Only the small projected matrix is diagonalized.
    """
    require_double_dtype(operator.dtype, "Residual-search operator")
    initial = double_array(initial, "Residual-search initial block")
    dtype = np.result_type(initial.dtype, operator.dtype, np.float64)
    initial = np.asarray(initial, dtype=dtype)
    if initial.ndim != 2:
        raise ValueError("A full physical starting block is required.")
    n, width = initial.shape
    if (operator.shape != (n, n) or not np.all(np.isfinite(initial)) or
            any(type(x) is not int for x in (wanted, basis_limit, max_iterations)) or
            not 1 <= wanted <= width or not 2*width <= basis_limit < n or
            max_iterations < 1 or not math.isfinite(tolerance) or tolerance <= 0):
        raise ValueError("Invalid block residual search allocation.")

    def emit(phase, **values):
        if observer is not None:
            try:
                observer({"phase": phase, **values})
            except Exception:
                pass

    gemm, axpy, nrm2 = get_blas_funcs(("gemm", "axpy", "nrm2"), (initial,))
    q = np.empty((n, basis_limit), dtype=dtype, order="F")
    aq = np.empty_like(q, order="F")
    projected = np.empty((basis_limit, basis_limit), dtype=dtype)
    q[:, :width] = linalg.qr(initial, mode="economic", check_finite=False)[0]
    aq[:, :width] = double_action(operator, q[:, :width])
    projected[:width, :width] = gemm(1., q[:, :width], aq[:, :width], trans_a=2)
    columns, history = width, []
    for iteration in range(max_iterations):
        projected_view = projected[:columns, :columns]
        energies, y = linalg.eigh((projected_view + projected_view.conj().T)/2,
                                  subset_by_index=[0, width-1], driver="evr")
        require_double_dtype(energies.dtype, "Projected eigenvalues", real=True)
        require_double_dtype(y.dtype, "Projected eigenvectors")
        states = gemm(1., q[:, :columns], y)
        residual = gemm(1., aq[:, :columns], y)
        # BLAS updates the owned Fortran action buffer in place. Broadcasting
        # A V - V E and array-wide squared norms would each create another
        # full physical working block. No search direction or precision check
        # is removed to save that storage.
        for j in range(width):
            residual[:, j] = axpy(states[:, j], residual[:, j], a=-energies[j])
        norms = np.array([nrm2(residual[:, j]) for j in range(width)])
        state_norms = np.array([nrm2(states[:, j]) for j in range(wanted)])
        relative = norms[:wanted] / ((1 + np.abs(energies[:wanted])) * state_norms)
        record = {"iteration": iteration+1, "basis_columns": columns, "residuals": norms.tolist()}
        history.append(record)
        emit("block_ritz_iteration", iteration=iteration+1, max_iterations=max_iterations,
             basis_columns=columns, basis_limit=basis_limit, relative_residuals=relative.tolist())
        if not np.all(np.isfinite(relative)):
            raise ValueError("Nonfinite block residuals.")
        if np.max(relative) <= tolerance or iteration + 1 == max_iterations:
            break
        if preconditioner is not None:
            # Modify search directions only. The original operator supplies
            # every Ritz projection and all residual convergence checks.
            residual = np.asfortranarray(double_action(preconditioner, residual))
            if residual.shape != states.shape or not np.all(np.isfinite(residual)):
                raise ValueError("Invalid preconditioned search directions.")
        if columns + width > basis_limit:
            q[:, :width] = linalg.qr(states, mode="economic", check_finite=False)[0]
            aq[:, :width] = double_action(operator, q[:, :width])
            projected[:width, :width] = gemm(1., q[:, :width], aq[:, :width], trans_a=2)
            columns, record["restart"] = width, True
        for _ in range(2):
            coefficients = gemm(1., q[:, :columns], residual, trans_a=2)
            residual = gemm(-1., q[:, :columns], coefficients, beta=1., c=residual, overwrite_c=1)
        u, singular, _ = linalg.svd(residual, full_matrices=False, check_finite=False, overwrite_a=True)
        del residual
        rank = int(np.count_nonzero(singular > 64*np.finfo(float).eps*max(n, width)*singular[0]))
        record["residual_rank"] = rank
        if rank == 0:
            record["stopped"] = "no_independent_residual_direction"
            break
        extension = np.asfortranarray(u[:, :rank])
        for _ in range(2):
            coefficients = gemm(1., q[:, :columns], extension, trans_a=2)
            extension = gemm(-1., q[:, :columns], coefficients, beta=1., c=extension, overwrite_c=1)
        q[:, columns:columns+rank] = linalg.qr(extension, mode="economic", check_finite=False)[0]
        extension = q[:, columns:columns+rank]
        aq[:, columns:columns+rank] = double_action(operator, extension)
        aextension = aq[:, columns:columns+rank]
        cross = gemm(1., q[:, :columns], aextension, trans_a=2)
        projected[:columns, columns:columns+rank] = cross
        projected[columns:columns+rank, :columns] = cross.conj().T
        projected[columns:columns+rank, columns:columns+rank] = gemm(1., extension, aextension, trans_a=2)
        columns += rank
        # SVD output from the previous iteration must not survive allocation
        # of the next full Ritz frame. The two fixed bases retain its action.
        del u, extension, aextension
    return energies, states, history
