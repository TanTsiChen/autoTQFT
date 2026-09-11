"""Independent polynomial challenge of an entire retained matrix-free frame.

The only deflation is its represented span. No physical sector is excluded.
The kernel tests a spectral threshold without converging exterior eigenpairs.
See spectral_window.polynomial_evidence for the conditional probability and
the distinction between an arithmetic estimate and certified index coverage.
"""

import math

import numpy as np
from scipy import linalg

from autotqft.realization import spectral_window
from autotqft.realization.numerical_precision import double_array, double_action

# Extreme Ritz residuals alone do not qualify an extreme spectral index.
# scientific-ref:vanDorsselaer_Hochstenbach_vanderVorst_extreme_bounds@SIMAX_2000


def storage_estimate(operator, count, *, probe_count=8, reference_bytes=0, retained_workspace_bytes=0):
    """Bound the polynomial recurrence's buffers, not an eigensolver basis.

    Eight retained-frame copies cover QR, H Q, coupling/residual work and
    real-to-complex contractions. Sixteen probe blocks cover the two recurrence
    states, projections, transformed action and the Hamiltonian action's six
    block allowance. The Gaussian probe uses complex128 by construction.
    Parallel row scratch is split across workers, not replicated per worker.
    """
    n = operator.shape[0]
    if (type(count) is not int or not 1 <= count <= n or
            type(probe_count) is not int or probe_count < 1 or
            any(type(x) is not int or x < 0 for x in (reference_bytes, retained_workspace_bytes))):
        raise ValueError("Invalid complementary-probe memory dimensions.")
    columns = 8*count + 16*probe_count
    arrays = 16*n*columns + 128*(count + probe_count)**2
    chunks = min(getattr(operator, "chunk_rows", n), n)*(48*probe_count + 128)
    local = getattr(operator, "local_matrix_bytes", 0)
    return {"dimension": n, "deflated_count": count, "probe_count": probe_count,
            "vector_dtype": "complex128", "live_vector_columns_estimate": columns,
            "array_workspace_bytes": arrays, "chunk_workspace_bytes": chunks,
            "local_matrix_bytes": local, "reference_storage_bytes": reference_bytes,
            "retained_workspace_bytes": retained_workspace_bytes, "runtime_allowance_bytes": 128*2**20,
            "estimated_peak_bytes": arrays + chunks + local + reference_bytes + retained_workspace_bytes + 128*2**20,
            "scope": "conservative frame, polynomial recurrence and retained-workspace upper estimate"}


def probe(operator, vectors, *, boundary_energy, boundary_residual, conversion,
          seed, max_degree, failure_probability, tolerance, observer=None,
          probe_count=8, workspace_available=True):
    """Return bounded empirical evidence; no probe column becomes an eigenstate."""
    def emit(phase, **values):
        if observer is not None:
            try:
                observer({"phase": phase, **values})
            except Exception:
                pass

    q = double_array(vectors, "Complementary-probe state columns")
    if q.ndim != 2 or q.shape[0] != operator.shape[0] or not np.all(np.isfinite(q)):
        raise ValueError("Invalid retained frame for the complementary probe.")
    orthogonality = float(np.linalg.norm(q.conj().T @ q-np.eye(q.shape[1]), "fro"))
    # Reorthogonalize only a frame that passed the producer's original check.
    # Rank-deficient or corrupted inputs never define a smaller search domain.
    if workspace_available and orthogonality <= tolerance:
        q = linalg.qr(q, mode="economic", check_finite=False)[0]
    retained, coupling = [boundary_energy, boundary_energy], 0.
    termination = "degree_allocation" if workspace_available else "workspace_unavailable"
    if workspace_available and orthogonality <= tolerance:
        try:
            hq = double_action(operator, q)
            hqq = q.conj().T @ hq
            retained = linalg.eigvalsh((hqq+hqq.conj().T)/2, check_finite=True)
            coupling = float(np.linalg.norm(hq-q @ hqq, "fro"))
            if not math.isfinite(coupling):
                raise FloatingPointError("Nonfinite retained-frame coupling.")
        except (FloatingPointError, ValueError, linalg.LinAlgError):
            retained, coupling = [boundary_energy, boundary_energy], 0.
            termination = "numerical_failure"
    parameters = dict(dimension=q.shape[0], deflated_count=q.shape[1], probe_count=probe_count,
        max_degree=max_degree, seed=list(seed), failure_probability=failure_probability,
        tolerance=tolerance, operator_scale=float(operator.norm_bound), conversion=conversion,
        boundary_energy=boundary_energy, boundary_residual=boundary_residual,
        retained_lower=float(retained[0]), retained_upper=float(retained[-1]),
        coupling_frobenius=coupling, orthogonality_frobenius=orthogonality)
    observations = []
    result = spectral_window.polynomial_evidence(parameters, observations, termination)
    emit("complement_search_start", method=result["method"], deflated_count=q.shape[1],
         probe_count=probe_count, max_degree=max_degree, seed=seed)
    if (termination != "degree_allocation" or orthogonality > tolerance or
            not result["filter_threshold"] < result["filter_upper"]):
        emit("complement_search_return", status=result["status"], completed_degree=0)
        return result
    upper, anchor = result["filter_upper"], result["filter_threshold"]

    def project(v):
        return v-q @ (q.conj().T @ v)

    def transformed(v):
        represented = q @ (q.conj().T @ v)
        action = project(double_action(operator, v-represented)) + upper*represented
        return (2*action-(upper+anchor)*v)/(upper-anchor)

    rng = np.random.default_rng(np.random.SeedSequence(seed))
    previous = (rng.standard_normal((q.shape[0], probe_count)) +
                1j*rng.standard_normal((q.shape[0], probe_count)))/math.sqrt(2)
    log_scale = 0.
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            current = transformed(previous)
            for degree in range(1, max_degree+1):
                largest = float(np.max(np.abs(current)))
                if not math.isfinite(largest) or largest == 0:
                    raise FloatingPointError("Invalid polynomial action.")
                if largest > 1e100:
                    previous /= largest
                    current /= largest
                    log_scale += math.log(largest)
                if degree % 16 == 0 or degree == max_degree:
                    log_norm = math.log(float(np.max(np.linalg.norm(current, axis=0)))) + log_scale
                    trial = project(current)
                    trial /= np.linalg.norm(trial, axis=0)
                    rayleigh = np.real(np.sum(trial.conj()*(operator @ trial), axis=0))
                    overlap = float(np.linalg.norm(q.conj().T @ trial, "fro"))
                    pending = dict(degree=degree, log_max_polynomial_norm=log_norm,
                        rayleigh_upper=float(np.min(rayleigh)), constraint_overlap=overlap)
                    result = spectral_window.polynomial_evidence(parameters, observations+[pending], "degree_allocation")
                    observations.append(pending)
                    emit("complement_polynomial_check", **result["history"][-1], max_degree=max_degree)
                    if result["status"] != "complement_search_unresolved":
                        termination = "decision"
                        break
                if degree < max_degree:
                    following = 2*transformed(current)-previous
                    previous, current = current, following
    except (FloatingPointError, ValueError, OverflowError, linalg.LinAlgError):
        termination = "numerical_failure"
    result = spectral_window.polynomial_evidence(parameters, observations, termination)
    emit("complement_search_return", status=result["status"],
         completed_degree=observations[-1]["degree"] if observations else 0)
    return result
