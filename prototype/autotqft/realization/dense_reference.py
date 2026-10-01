"""Small finite-instance reference consumer of lattice v2 and NumPy eigh.

This qualification tool consumes no target predictions. It uses the existing
exact column action and a standard dense solver, not a production ED adapter.
It neither infers the phase nor assumes translation or charge conservation.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import time

import numpy as np
import sympy as sp

from autotqft.lattice.model import interpret
from autotqft.realization.numerical_precision import double_array, require_double_dtype


class ReferenceUnavailable(ValueError):
    """The requested reference calculation is unsupported or over its budget."""


class PhysicalCheckFailed(ValueError):
    """The supplied instance fails the chosen Hermitian-equilibrium check."""


class NumericalQualityFailed(ValueError):
    """Numerical data cannot support the requested finite-instance comparison."""


def _positive(value, name):
    double_array(value, name, real=True)
    if isinstance(value, bool) or not math.isfinite(value) or value <= 0:
        raise ValueError(name + " must be finite and positive")


def storage_estimate(model):
    """Plan exact-column assembly and full-spectrum work without allocating H.

    Python/exact-object sizes and native workspaces are approximations. Runtime
    measurements and the compute allocation remain separate controls.
    """
    n = model.dimension
    if n is None:
        raise ReferenceUnavailable("Infinite local spaces need an explicit numerical projection.")
    branching = sum(math.prod(model.spaces[o.space].dimension for o in t.operators)
                    for t in model.terms)
    entries = n * min(n, branching)
    matrix = 16 * n * n
    assembly = n * (240 + 40 * len(model.assignment)) + 384 * entries + matrix
    # H, all eigenvectors, native workspace and full-eigensystem validation.
    solver = 12 * matrix + 8 * n
    return {"dimension": n, "entry_upper_estimate": entries,
            "matrix_bytes": matrix, "returned_state_bytes": matrix,
            "assembly_bytes": assembly, "solver_bytes": solver,
            "estimated_peak_bytes": max(assembly, solver) + 128 * 2**20,
            "meaning": "assembly/array planning proxy plus runtime allowance; excludes later observables; not a measured peak or reservation"}


def check_numeric_hermiticity(matrix, *, roundoff_allowance, exact_real=False):
    """Check the raw explicit matrix before a Hermitian driver or correction.

    Exact physical validity is a separate compiler responsibility. Acceptance
    uses the maximum absolute entry of H-H† at 1e-10 in input energy units.
    Norms and estimated rounding allowances remain evidence, not solver goals;
    any applied correction must enter the caller's operator-error accounting.
    """
    from scipy import sparse
    from autotqft.realization.numerical_precision import CONSTRUCTION_TOLERANCE
    require_double_dtype(matrix.dtype, 'Hamiltonian')
    values = matrix.data if sparse.issparse(matrix) else matrix
    if (matrix.ndim != 2 or matrix.shape[0] != matrix.shape[1] or not matrix.shape[0]
            or not np.all(np.isfinite(values))):
        raise NumericalQualityFailed('Expected a finite nonempty square Hamiltonian.')
    norm = sparse.linalg.norm if sparse.issparse(matrix) else np.linalg.norm
    scale = float(norm(matrix, 'fro'))
    difference = matrix-matrix.conj().T
    skew = float(norm(difference, 'fro'))
    entries = difference.data if sparse.issparse(difference) else difference
    maximum_skew = float(np.max(np.abs(entries), initial=0.))
    imaginary = float(norm(matrix.imag, 'fro')) if np.iscomplexobj(values) else 0.
    if (not all(math.isfinite(x) for x in (scale, skew, imaginary, roundoff_allowance))
            or roundoff_allowance < 0):
        raise NumericalQualityFailed('Nonfinite explicit-matrix diagnostic.')
    if maximum_skew > CONSTRUCTION_TOLERANCE:
        raise NumericalQualityFailed('Raw Hamiltonian defect exceeds the absolute construction tolerance.')
    if exact_real and float(np.max(np.abs(values.imag), initial=0.)) > CONSTRUCTION_TOLERANCE:
        raise NumericalQualityFailed('Raw Hamiltonian imaginary residue exceeds the absolute construction tolerance.')
    return {'matrix_frobenius_norm': scale, 'hermiticity_frobenius_error': skew,
            'hermiticity_max_entry_error': maximum_skew, 'construction_tolerance': CONSTRUCTION_TOLERANCE,
            'imaginary_frobenius_norm': imaginary, 'roundoff_allowance': roundoff_allowance,
            'exact_real_definition': exact_real,
            'scope': 'raw double matrix before correction; separate from exact physical validity'}


def assemble(document, *, max_dimension):
    """Check the complete exact H, then use real or complex double arithmetic."""
    if type(max_dimension) is not int or max_dimension < 1:
        raise ValueError("Supply an explicit positive reference dimension budget.")
    model = interpret(document)
    if model.dimension is None:
        raise ReferenceUnavailable("Infinite local spaces need an explicit numerical projection; none is selected here.")
    if model.dimension > max_dimension:
        raise ReferenceUnavailable("Full dimension exceeds this reference run's budget; no matrix was allocated.")
    basis = list(model.full_basis())
    # Reuse the authoritative whole-product action, including graded signs.
    columns = [model.column(ket) for ket in basis]
    rows = {ket: i for i, ket in enumerate(basis)}
    for j, column in enumerate(columns):
        for ket, value in column.items():
            i = rows[ket]
            difference = sp.simplify(value - sp.conjugate(columns[i].get(basis[j], 0)))
            if difference.is_zero is False:
                raise PhysicalCheckFailed("The selected finite Hamiltonian is not Hermitian.")
            if difference.is_zero is not True:
                raise ReferenceUnavailable("Exact finite-instance Hermiticity was not resolved.")
    real = all(value.is_real is True for column in columns for value in column.values())
    matrix = np.zeros((model.dimension, model.dimension), dtype=np.float64 if real else np.complex128)
    conversion_errors = []
    for j, column in enumerate(columns):
        for ket, value in column.items():
            try:
                number = complex(value.evalf(18))
            except (OverflowError, ValueError, TypeError) as exc:
                raise ReferenceUnavailable("complex128 conversion failed.") from exc
            if not np.isfinite(number) or (number == 0 and value != 0):
                raise ReferenceUnavailable("complex128 overflow or nonzero-to-zero underflow.")
            matrix[rows[ket], j] = number.real if real else number
            represented = sp.Rational(number.real) + sp.I * sp.Rational(number.imag)
            conversion_errors.append(float(abs(sp.N(value - represented, 30))))
    from autotqft.realization.numerical_precision import real_numeric_matrix
    physical_imaginary = any(value.is_real is False for column in columns for value in column.values())
    matrix, imaginary_error = real_numeric_matrix(matrix, physical_imaginary=physical_imaginary)
    return model, matrix, math.hypot(*conversion_errors) + imaginary_error


def validate_eigensystem(matrix, energies, states, *, tolerance):
    """Check all columns and complete dimension, including duplicate-state failures."""
    _positive(tolerance, "Quality tolerance")
    h = double_array(matrix, "Hamiltonian")
    e = double_array(energies, "Eigenvalues", real=True)
    v = double_array(states, "Eigenvectors")
    if h.ndim != 2 or h.shape[0] != h.shape[1] or h.shape[0] == 0:
        raise NumericalQualityFailed("Hamiltonian must be a nonempty square matrix.")
    dimension = h.shape[0]
    if (e.shape != (dimension,) or np.iscomplexobj(e) or
            v.shape != h.shape or not all(np.all(np.isfinite(x)) for x in (h, e, v))):
        raise NumericalQualityFailed("Full finite-space energies and state columns are required.")
    if np.any(np.diff(e) < 0):
        raise NumericalQualityFailed("Energies must be ordered without detaching their columns.")
    hermiticity_error = float(np.linalg.norm(h - h.conj().T, "fro"))
    residual_matrix = h @ v - v * e
    residuals = np.linalg.norm(residual_matrix, axis=0)
    norms = np.linalg.norm(v, axis=0)
    orthonormality = float(np.linalg.norm(v.conj().T @ v - np.eye(dimension), "fro"))
    if np.any(norms == 0):
        raise NumericalQualityFailed("Zero eigenvector column.")
    relative = residuals / ((1 + np.abs(e)) * norms)
    if (hermiticity_error > tolerance or orthonormality > tolerance or
            np.max(relative) > tolerance):
        raise NumericalQualityFailed("Hermiticity, complete-state orthonormality or residual check failed.")
    # Full-basis backward error also catches a missed/duplicated eigenstate.
    # This is a floating-point diagnostic, not outward-rounded interval proof.
    reconstruction = float(np.linalg.norm(h - (v * e) @ v.conj().T, "fro"))
    radius = reconstruction + 2 * float(np.max(np.abs(e))) * orthonormality
    if not all(np.all(np.isfinite(x)) for x in (residuals, relative, norms, hermiticity_error,
                                               orthonormality, reconstruction, radius)):
        raise NumericalQualityFailed("Nonfinite numerical quality diagnostic.")
    return {
        "status": "passed_finite_matrix_checks",
        "coverage": "complete_unreduced_finite_product_space",
        "residuals": residuals.tolist(), "relative_residuals": relative.tolist(),
        "relative_residual_definition": "norm(Hv-Ev)/((1+abs(E))*norm(v)); energies in the declared model energy unit",
        "hermiticity_frobenius_error": hermiticity_error,
        "orthonormality_frobenius_error": orthonormality,
        "reconstruction_frobenius_error": reconstruction,
        "ordered_energy_error_estimate": radius,
        "error_scope": "floating-point complete-basis diagnostic; not a rigorous interval certificate",
        "tolerance": tolerance,
    }


@dataclass
class DenseResult:
    model: object
    matrix: np.ndarray
    energies: np.ndarray
    states: np.ndarray
    quality: dict
    costs: dict
    method: str = "numpy.linalg.eigh_complete_dense_reference"

    def summary(self):
        return {
            "method": self.method,
            "numpy_version": np.__version__,
            "dimension": self.model.dimension,
            "basis": {"kind": "model_reference_product_basis", "last_factor_varies_fastest": True,
                      "factors": self.model.geometry.factors,
                      "local_dimensions": [self.model.spaces[s].dimension for s in self.model.assignment]},
            "energies": self.energies.tolist(), "quality": self.quality, "costs": self.costs,
            "target_data_consumed": [],
        }


def solve(document, *, max_dimension, tolerance):
    _positive(tolerance, "Quality tolerance")
    started = time.monotonic()
    model, matrix, conversion = assemble(document, max_dimension=max_dimension)
    assembled = time.monotonic()
    # eigh reads one triangle and discards imaginary diagonals. Exact
    # Hermiticity must have passed before calling it; never silently repair H.
    raw_checks = check_numeric_hermiticity(matrix,
        roundoff_allowance=2*conversion + 32*np.finfo(np.float64).eps*float(np.linalg.norm(matrix, 'fro')),
        exact_real=matrix.dtype.kind == 'f')
    correction = raw_checks['hermiticity_frobenius_error']/2
    if correction:
        matrix = (matrix+matrix.conj().T)*.5
        conversion += correction
    energies, states = np.linalg.eigh(matrix)
    solved = time.monotonic()
    quality = validate_eigensystem(matrix, energies, states, tolerance=tolerance)
    quality['raw_matrix_checks'] = raw_checks
    quality["coefficient_conversion_frobenius_error_estimate"] = conversion
    quality["ordered_energy_error_estimate"] += conversion
    if quality["ordered_energy_error_estimate"] > tolerance:
        raise NumericalQualityFailed("Complete-spectrum error estimate exceeds the requested energy tolerance.")
    return DenseResult(model, matrix, energies, states, quality,
                       {"assembly_seconds": assembled-started, "solve_seconds": solved-assembled,
                        "quality_seconds": time.monotonic()-solved, "max_dimension": max_dimension},
                       "numpy.linalg.eigh_complete_dense_reference")


def spectral_prefixes(summary):
    """Describe every ordered low-energy prefix, without a target rank or screen.

    The error radius is the existing floating-point diagnostic, not certified
    interval arithmetic. A finite isolation gap does not prove a bulk gap or
    select a topological manifold. The final prefix lacks an exterior level.
    """
    energies = summary["energies"]
    radius = summary["quality"]["ordered_energy_error_estimate"]
    return {"scope": "complete finite spectrum; diagnostic error margins, not rigorous bounds or a phase classifier",
            "prefixes": [{"q": q, "splitting": energies[q-1] - energies[0],
                          "splitting_plus_error": 0 if q == 1 else energies[q-1] - energies[0] + 2*radius,
                          "exterior_gap": energies[q] - energies[q-1] if q < len(energies) else None,
                          "exterior_gap_minus_error": energies[q] - energies[q-1] - 2*radius if q < len(energies) else None,
                          "exterior_covered": q < len(energies)} for q in range(1, len(energies)+1)]}


def local_projection(result, factor, operator, *, q):
    """Project a declared onsite action into a measured prefix, including JW signs."""
    if type(q) is not int or not 1 <= q <= result.model.dimension:
        raise ValueError("Invalid measured prefix dimension.")
    model = result.model
    physical = (tuple(factor[0]), factor[1])
    index = model.geometry.index[physical]
    space = model.spaces[model.assignment[index]]
    vectors = double_array(result.states, "Observable state columns")[:, :q]
    # A complex observable may act on real eigenvectors. Its own action then
    # uses complex128; this does not change the Hamiltonian eigensolve dtype.
    action = np.zeros(vectors.shape, dtype=np.complex128)
    basis = list(model.full_basis())
    rows = {ket: i for i, ket in enumerate(basis)}
    for j, ket in enumerate(basis):
        for new, coefficient in space.action(operator, ket[index], (0,)*model.geometry.dimension, False).items():
            sign = 1
            if space.parity(new) != space.parity(ket[index]):
                sign = math.prod(model.spaces[model.assignment[k]].parity(ket[k]) for k in range(index))
            changed = ket[:index] + (new,) + ket[index+1:]
            action[rows[changed]] += complex(coefficient) * sign * vectors[j]
    projected = vectors.conj().T @ action
    deviation = projected - np.trace(projected)/q * np.eye(q)
    return projected, float(np.linalg.norm(deviation, 2))
