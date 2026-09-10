"""Bounded block residual expansion with thick Rayleigh--Ritz restarts.

This searches the complete physical space through an operator action. It
neither locks approximate eigenvectors nor supplies lowest-index coverage.
The caller checks every prescribed returned pair and independent starts.
"""

import math

import numpy as np
from scipy import linalg
from scipy.linalg.blas import get_blas_funcs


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
    dtype = np.result_type(np.asarray(initial).dtype, operator.dtype, np.float64)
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

    gemm = get_blas_funcs("gemm", (initial,))
    q = np.empty((n, basis_limit), dtype=dtype, order="F")
    aq = np.empty_like(q, order="F")
    projected = np.empty((basis_limit, basis_limit), dtype=dtype)
    q[:, :width] = linalg.qr(initial, mode="economic", check_finite=False)[0]
    aq[:, :width] = operator @ q[:, :width]
    projected[:width, :width] = gemm(1., q[:, :width], aq[:, :width], trans_a=2)
    columns, history = width, []
    for iteration in range(max_iterations):
        projected_view = projected[:columns, :columns]
        energies, y = linalg.eigh((projected_view + projected_view.conj().T)/2,
                                  subset_by_index=[0, width-1], driver="evr")
        states = gemm(1., q[:, :columns], y)
        actions = gemm(1., aq[:, :columns], y)
        residual = actions - states * energies
        norms = np.linalg.norm(residual, axis=0)
        relative = norms[:wanted] / ((1 + np.abs(energies[:wanted])) * np.linalg.norm(states[:, :wanted], axis=0))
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
            residual = preconditioner @ residual
            if residual.shape != states.shape or not np.all(np.isfinite(residual)):
                raise ValueError("Invalid preconditioned search directions.")
        if columns + width > basis_limit:
            q[:, :width] = linalg.qr(states, mode="economic", check_finite=False)[0]
            aq[:, :width] = operator @ q[:, :width]
            projected[:width, :width] = gemm(1., q[:, :width], aq[:, :width], trans_a=2)
            columns, record["restart"] = width, True
        for _ in range(2):
            residual -= gemm(1., q[:, :columns], gemm(1., q[:, :columns], residual, trans_a=2))
        u, singular, _ = linalg.svd(residual, full_matrices=False, check_finite=False)
        rank = int(np.count_nonzero(singular > 64*np.finfo(float).eps*max(n, width)*singular[0]))
        record["residual_rank"] = rank
        if rank == 0:
            record["stopped"] = "no_independent_residual_direction"
            break
        extension = np.asfortranarray(u[:, :rank])
        for _ in range(2):
            extension -= gemm(1., q[:, :columns], gemm(1., q[:, :columns], extension, trans_a=2))
        q[:, columns:columns+rank] = linalg.qr(extension, mode="economic", check_finite=False)[0]
        extension = q[:, columns:columns+rank]
        aq[:, columns:columns+rank] = operator @ extension
        aextension = aq[:, columns:columns+rank]
        cross = gemm(1., q[:, :columns], aextension, trans_a=2)
        projected[:columns, columns:columns+rank] = cross
        projected[columns:columns+rank, :columns] = cross.conj().T
        projected[columns:columns+rank, columns:columns+rank] = gemm(1., extension, aextension, trans_a=2)
        columns += rank
    return energies, states, history
