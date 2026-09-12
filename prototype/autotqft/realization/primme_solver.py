"""Optional standard Hermitian solver; its outputs remain untrusted candidates.

PRIMME 3.2.3's Python ``maxiter`` limits matrix-vector products, not outer
iterations. ``k`` requests physical pairs; ``ncv`` bounds its internal basis.
Native partial returns are preserved without padding, truncation or claims
about lowest indices. The low-energy consumer owns all scientific checks.
"""

from importlib.metadata import version
import math

import numpy as np
from scipy.sparse.linalg import LinearOperator

from autotqft.realization.numerical_precision import require_double_dtype


def runtime():
    """Load the explicitly selected optional runtime, never substitute a solver."""
    try:
        import primme
    except ImportError as exc:
        raise ValueError("The selected PRIMME solver requires requirements-primme.txt.") from exc
    actual = version("primme")
    if actual != "3.2.3":
        raise ValueError(f"Unqualified PRIMME version {actual}; this boundary requires 3.2.3.")
    return primme


def basis_size(dimension, count, working_count, maximum):
    """Declared native basis allocation, independent of the requested pair count."""
    size = min(3 * working_count, maximum, dimension - 1)
    if size < count + 2:
        raise ValueError("PRIMME basis allocation must hold the requested window plus two search columns.")
    return size


def solve(operator, initial, count, *, absolute_tolerance, max_matvecs,
          basis_limit, preconditioner=None, observer=None):
    """Return every native converged candidate and native work statistics.

    Do not infer completeness from the native convergence flag. Even a full
    return needs residual, orthogonality and independent coverage checks. A
    partial return can seed continuation of this same start; it earns no new
    independent-start evidence. PRIMME's Python wrapper does not expose its
    exit code, so completion below describes array count, not native success.
    """
    # scientific-ref:PRIMME_Python_Hermitian_interface@3.2.3
    primme = runtime()
    require_double_dtype(operator.dtype, "PRIMME Hamiltonian")
    require_double_dtype(initial.dtype, "PRIMME initial vectors")
    real = operator.dtype.kind == "f"
    if initial.dtype != operator.dtype:
        raise ValueError("PRIMME initial vectors must use the Hamiltonian's real/complex arithmetic.")
    n = operator.shape[0]
    if (operator.shape != (n, n) or type(count) is not int or not 1 <= count < n
            or initial.ndim != 2 or initial.shape[0] != n or not 1 <= initial.shape[1] <= count
            or not np.all(np.isfinite(initial))
            or type(basis_limit) is not int or not count + 2 <= basis_limit < n
            or type(max_matvecs) is not int or max_matvecs < 1
            or not math.isfinite(absolute_tolerance) or absolute_tolerance <= 0):
        raise ValueError("Invalid requested-count PRIMME allocation or initial vectors.")
    if preconditioner is not None:
        require_double_dtype(preconditioner.dtype, "PRIMME preconditioner", real=real)
    precision, last_columns = set(), -1

    def checked_action(source):
        def apply(vectors):
            require_double_dtype(vectors.dtype, "PRIMME action input", real=real)
            values = source @ vectors
            require_double_dtype(values.dtype, "PRIMME action output", real=real)
            return values
        return LinearOperator(source.shape, dtype=source.dtype, matvec=apply, matmat=apply)

    def converged(value, vector, residual):
        nonlocal last_columns
        current = primme.get_eigsh_param("internalPrecision")
        # primme_op_double is enum value 3 in the pinned, unmodified source.
        if current != 3:
            raise ValueError("PRIMME internal arithmetic is not double precision.")
        precision.add(current)
        if vector is not None:
            require_double_dtype(np.asarray(vector).dtype, "PRIMME native vector", real=real)
        columns = primme.get_eigsh_param("stats_numMatvecs")
        if observer is not None and columns >= last_columns + 128:
            last_columns = columns
            try:
                observer({"phase": "native_solver_progress", "kernel": "primme",
                          "requested": count, "matvecs": columns, "max_matvecs": max_matvecs,
                          "candidate_energy": float(value), "candidate_residual_norm": float(residual),
                          "absolute_residual_target": absolute_tolerance})
            except Exception:
                pass
        return bool(math.isfinite(value) and math.isfinite(residual)
                    and 0 <= residual <= absolute_tolerance)

    try:
        energies, states, stats = primme.eigsh(checked_action(operator), k=count, which="SA",
            v0=initial, ncv=basis_limit, maxBlockSize=min(8, count),
            maxiter=max_matvecs, method="PRIMME_DEFAULT_MIN_TIME",
            tol=absolute_tolerance, convtest=converged,
            internalPrecision="primme_op_double", OPinv=checked_action(preconditioner) if preconditioner is not None else None,
            return_stats=True, return_history=True, return_unconverged=False,
            raise_for_unconverged=False)
    except primme.PrimmeError as exc:
        raise ValueError(f"PRIMME native solve failed: {exc}") from exc
    require_double_dtype(energies.dtype, "PRIMME eigenvalues", real=True)
    require_double_dtype(states.dtype, "PRIMME eigenvectors", real=real)
    require_double_dtype(stats["rnorms"].dtype, "PRIMME native residuals", real=True)
    if (energies.ndim != 1 or not 0 <= len(energies) <= count
            or states.shape != (n, len(energies)) or stats["rnorms"].shape != energies.shape
            or not all(np.all(np.isfinite(a)) for a in (energies, states, stats["rnorms"]))
            or stats["numMatvecs"] < 1 or (len(energies) and precision != {3})):
        raise ValueError("PRIMME returned invalid candidates or unobserved native arithmetic.")

    def diagnostic(value):
        if isinstance(value, dict):
            return {key: diagnostic(part) for key, part in value.items()}
        if isinstance(value, (list, tuple, np.ndarray)):
            return [diagnostic(part) for part in value]
        if isinstance(value, (np.integer, int)):
            return int(value)
        return float(value) if math.isfinite(value) else None

    record = diagnostic(stats)
    record.update(library="primme", version="3.2.3", native_driver="dprimme" if real else "zprimme",
                  method="PRIMME_DEFAULT_MIN_TIME", requested_count=count, returned_count=len(energies),
                  completion="full_count" if len(energies) == count else "partial_count",
                  internal_precision_observed=sorted(precision), max_basis_size=basis_limit,
                  max_block_size=min(8, count), max_matvecs=max_matvecs,
                  matvecs_above_stopping_limit=max(0, stats["numMatvecs"]-max_matvecs),
                  work_limit_unit="Hamiltonian vector columns; native block calls can cross the stopping limit",
                  absolute_residual_target=absolute_tolerance)
    return energies, states, record
