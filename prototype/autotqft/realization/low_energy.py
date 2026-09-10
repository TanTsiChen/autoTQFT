"""Low-energy ED with explicit sparse/reference and matrix-free evidence routes.

The lattice interpreter owns the physical action. SciPy supplies eigensolvers;
returned Ritz residuals never supply lowest-state or multiplicity coverage.
The optional dense indexed guard has an explicit budget and scalability limit.
Matrix-free block stability is empirical and does not certify lowest indices.
This consumer owns no job scheduler, target comparison, or numerical writer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from copy import deepcopy
import hashlib
import json
import math
import time
import warnings

import numpy as np
import scipy
from scipy import linalg, sparse
from scipy.sparse.linalg import lobpcg
import sympy as sp

from autotqft.lattice.model import interpret
from autotqft.realization import dense_reference, first_round_observables
from autotqft.realization.numerical_input import prepare_numerical_input
from autotqft.realization.matrix_free import Hamiltonian, compile_hamiltonian


# Pinned small-control process baselines exceeded 64 MiB before array work.
# This calibrated planning allowance is still not a portable upper bound.
RUNTIME_ALLOWANCE_BYTES = 128 * 2**20


def _integer(value, name, minimum=1):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}.")


def _positive(value, name):
    if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive.")


def _observe(observer, phase, **values):
    if observer is not None:
        try:
            observer({"phase": phase, **values})
        except Exception:
            pass


def storage_estimate(model, count, *, nnz=None, max_iterations=200):
    """Representation-specific planning estimates, not a reservation or RAM bound.

    Account for exact assembly maps, sparse copies, block work/returned vectors,
    history and projected solves. Peak phases share the retained sparse matrix.
    Hu Feasibility's mandatory vector/state floor is preserved; no total-host
    capacity is substituted for the execution allocation.
    """
    _integer(count, "count")
    _integer(max_iterations, "max_iterations")
    dimension = model.dimension
    if dimension is None:
        raise dense_reference.ReferenceUnavailable("Infinite local space needs an explicit physical projection.")
    if count > dimension:
        raise ValueError("Requested window exceeds the complete finite dimension.")
    # Each operand produces at most its complete local dimension destinations.
    branching = sum(math.prod(model.spaces[o.space].dimension for o in t.operators)
                    for t in model.terms)
    entry_bound = dimension * min(dimension, branching)
    entries = entry_bound if nnz is None else nnz
    _integer(entries, "sparse entry count", 0)
    if entries > dimension * dimension:
        raise ValueError("Sparse entry count exceeds the finite matrix.")
    sparse_bytes = 24 * entries + 8 * (dimension + 1)
    basis_bytes = dimension * (240 + 40 * len(model.assignment))
    vector_bytes = 16 * dimension
    state_bytes = vector_bytes * count
    assembly = basis_bytes + 384 * entry_bound + sparse_bytes
    solver = (2 * sparse_bytes + vector_bytes * (24 * count + 4)
              + 128 * (3 * count)**2 + 16 * count * (max_iterations + 4))
    return {"dimension": dimension, "entries": entries, "entry_upper_estimate": entry_bound,
            "scalar_bytes": 16, "index_bytes": 8, "vector_bytes": vector_bytes,
            "returned_state_bytes": state_bytes, "sparse_bytes": sparse_bytes,
            "assembly_bytes": assembly, "solver_bytes": solver,
            "runtime_allowance_bytes": RUNTIME_ALLOWANCE_BYTES,
            "estimated_peak_bytes": max(assembly, solver) + RUNTIME_ALLOWANCE_BYTES,
            "meaning": "array/map planning proxy plus 128 MiB runtime allowance; not measured peak or resource reservation"}


def assemble(document, *, count, memory_bytes, max_iterations=200, observer=None):
    """Assemble every exact action entry before a sparse complex128 conversion."""
    _integer(memory_bytes, "memory_bytes")
    model = interpret(document)
    estimate = storage_estimate(model, count, max_iterations=max_iterations)
    if estimate["estimated_peak_bytes"] > memory_bytes:
        raise dense_reference.ReferenceUnavailable("Sparse assembly/solve estimate exceeds the granted numerical memory budget.")
    started = time.monotonic()
    basis = list(model.full_basis())
    positions = {state: i for i, state in enumerate(basis)}
    exact = {}
    _observe(observer, "assembly_start", total=model.dimension)
    for j, state in enumerate(basis):
        for destination, coefficient in model.column(state).items():
            exact[positions[destination], j] = coefficient
        if j == 0 or j + 1 == model.dimension or (j + 1) % max(1, model.dimension // 20) == 0:
            _observe(observer, "assembly_columns", completed=j + 1, total=model.dimension,
                     entries=len(exact))
    for (i, j), value in exact.items():
        difference = sp.simplify(value - sp.conjugate(exact.get((j, i), 0)))
        if difference.is_zero is False:
            raise dense_reference.PhysicalCheckFailed("The complete finite Hamiltonian is not Hermitian.")
        if difference.is_zero is not True:
            raise dense_reference.ReferenceUnavailable("Exact finite Hermiticity is unresolved.")
    # Cache by exact value: homogeneous couplings need not be converted D times.
    converted = {}
    rows, columns, values, error_squares = [], [], [], []
    for (i, j), value in exact.items():
        if value not in converted:
            number = complex(value.evalf(18))
            if not np.isfinite(number) or (number == 0 and value != 0):
                raise dense_reference.ReferenceUnavailable("complex128 overflow or nonzero-to-zero underflow.")
            represented = sp.Rational(number.real) + sp.I * sp.Rational(number.imag)
            error = float(abs(sp.N(value - represented, 30)))
            if not math.isfinite(error):
                raise dense_reference.ReferenceUnavailable("Nonfinite coefficient conversion diagnostic.")
            converted[value] = number, error
        number, error = converted[value]
        rows.append(i); columns.append(j); values.append(number); error_squares.append(error)
    matrix = sparse.csr_array((np.asarray(values, dtype=np.complex128), (rows, columns)),
                              shape=(model.dimension, model.dimension))
    conversion = math.hypot(*error_squares)
    _observe(observer, "assembly_return", entries=matrix.nnz, dimension=model.dimension,
             elapsed_seconds=time.monotonic() - started)
    return model, matrix, conversion, estimate


def validate_pairs(matrix, energies, states, *, tolerance):
    """Check the entire returned frame; no conclusion about omitted eigenpairs."""
    _positive(tolerance, "tolerance")
    operator = isinstance(matrix, Hamiltonian)
    h = matrix if operator else sparse.csr_array(matrix, dtype=np.complex128)
    e, v = np.asarray(energies), np.asarray(states, dtype=np.complex128)
    dimension = h.shape[0]
    if (h.shape != (dimension, dimension) or dimension < 1 or
            e.ndim != 1 or not 1 <= len(e) <= dimension or np.iscomplexobj(e) or
            v.shape != (dimension, len(e)) or
            not all(np.all(np.isfinite(x)) for x in (e, v)) or
            (not operator and not np.all(np.isfinite(h.data))) or
            np.any(np.diff(e) < 0)):
        raise dense_reference.NumericalQualityFailed("Invalid ordered low-energy frame or Hamiltonian.")
    hermiticity = None if operator else float(sparse.linalg.norm(h - h.conj().T))
    norms = np.linalg.norm(v, axis=0)
    residuals = np.linalg.norm(h @ v - v * e, axis=0)
    orthogonality = float(np.linalg.norm(v.conj().T @ v - np.eye(len(e)), "fro"))
    if np.any(norms == 0):
        raise dense_reference.NumericalQualityFailed("Zero state column.")
    relative = residuals / ((1 + np.abs(e)) * norms)
    if (not all(np.all(np.isfinite(x)) for x in (residuals, relative, orthogonality))
            or (operator and h.hermiticity["status"] != "exact")
            or (not operator and (not math.isfinite(hermiticity) or hermiticity > tolerance))
            or orthogonality > tolerance or np.max(relative) > tolerance):
        raise dense_reference.NumericalQualityFailed("Returned-frame residual, Hermiticity or orthogonality check failed.")
    return {"status": "passed_returned_pair_checks", "returned_count": len(e),
            "residuals": residuals.tolist(), "relative_residuals": relative.tolist(),
            "orthonormality_frobenius_error": orthogonality,
            "hermiticity_frobenius_error": hermiticity,
            "hermiticity_evidence": h.hermiticity if operator else {"method": "explicit_sparse_frobenius_check"},
            "tolerance": tolerance, "coverage": "unresolved",
            "ordered_energy_error_estimate": None,
            "error_scope": "Ritz residuals alone do not identify ordered eigenvalues or multiplicities"}


def index_coverage(matrix, energies, quality, *, conversion_error, memory_bytes, observer=None):
    """Compare every index to a separate budgeted LAPACK Hermitian calculation.

    scientific-ref:SciPy_low_energy_algorithms@1.18.0
    EVR returns requested ascending indices with multiplicity. The comparison
    and roundoff allowance remain numerical diagnostics, never exact intervals.
    Dense workspace limits applicability; unavailable checking stays unresolved.
    """
    _integer(memory_bytes, "coverage memory_bytes", 0)
    _positive(quality["tolerance"], "quality tolerance")
    if not math.isfinite(conversion_error) or conversion_error < 0:
        raise ValueError("Conversion diagnostic must be finite and nonnegative.")
    dimension, count = matrix.shape[0], len(energies)
    required = 4 * 16 * dimension**2 + 16 * dimension * (count + 8)
    result = {"status": "unresolved", "method": "scipy.linalg.eigh_evr_indexed_eigenvalues",
              "workspace_estimate_bytes": required, "workspace_budget_bytes": memory_bytes,
              "checked_indices": [], "next_energy": None,
              "meaning": "floating-point index/multiplicity check; no rigorous interval certificate"}
    if required > memory_bytes:
        return {**result, "reason": "index_guard_workspace_unavailable"}
    started = time.monotonic()
    _observe(observer, "index_guard_start", dimension=dimension, requested=count)
    # One extra eigenvalue observes a possibly cut boundary cluster. It carries
    # no state vector and is not counted as a returned/converged Ritz pair.
    last = min(count, dimension - 1)
    try:
        reference = linalg.eigh(matrix.toarray(), eigvals_only=True,
                               subset_by_index=[0, last], driver="evr", check_finite=True)
    except linalg.LinAlgError as exc:
        _observe(observer, "index_guard_failure", dimension=dimension, requested=count)
        return {**result, "reason": "index_guard_solver_failed", "detail": str(exc),
                "elapsed_seconds": time.monotonic() - started}
    scale = float(sparse.linalg.norm(matrix))
    guard_roundoff = float(64 * np.finfo(float).eps * dimension * max(1., scale))
    allowance = float(guard_roundoff + conversion_error + max(quality["residuals"])
                      + scale * quality["orthonormality_frobenius_error"])
    deviations = np.abs(reference[:count] - energies)
    result.update(checked_indices=list(range(count)), reference_energies=reference.tolist(),
                  next_energy=float(reference[count]) if count < dimension else None,
                  maximum_index_difference=float(np.max(deviations)),
                  ordered_energy_error_estimate=allowance,
                  guard_roundoff_estimate=guard_roundoff,
                  elapsed_seconds=time.monotonic() - started)
    _observe(observer, "index_guard_return", dimension=dimension, requested=count,
             elapsed_seconds=result["elapsed_seconds"])
    if not np.all(np.isfinite(reference)) or not math.isfinite(allowance) or allowance > quality["tolerance"]:
        return {**result, "reason": "index_guard_accuracy_unresolved"}
    if np.any(deviations > allowance):
        return {**result, "status": "failed", "reason": "returned_frame_misses_lowest_indices"}
    return {**result, "status": "passed", "reason": "all_returned_indices_agree"}


@dataclass
class LowEnergyResult:
    model: object
    matrix: object
    energies: np.ndarray
    states: np.ndarray
    quality: dict
    costs: dict
    attempts: list
    window: dict
    producer_versions: dict = field(default_factory=lambda: {
        "scipy_version": scipy.__version__, "numpy_version": np.__version__})

    def summary(self):
        return {"method": self.costs["method"], **self.producer_versions,
                "dimension": self.model.dimension,
                "returned_count": len(self.energies),
                "basis": {"kind": "model_reference_product_basis", "last_factor_varies_fastest": True,
                          "factors": self.model.geometry.factors,
                          "local_dimensions": [self.model.spaces[s].dimension for s in self.model.assignment]},
                "energies": self.energies.tolist(), "quality": self.quality,
                "costs": self.costs, "attempts": self.attempts, "window": self.window,
                "target_data_consumed": []}


def prefixes(summary, *, ratio_limit):
    """All prefixes within the returned window; omitted physical states stay open."""
    _positive(ratio_limit, "ratio_limit")
    if ratio_limit >= 1:
        raise ValueError("ratio_limit must be below one.")
    quality = summary["quality"]
    if quality["coverage"] != "numerically_checked_lowest_prefix":
        return {"scope": "returned low-energy frame", "prefixes": [],
                "status": "unresolved_coverage", "omitted_prefixes": "not assessed"}
    # Reuse the existing splitting/exterior-gap formulas. This function does
    # not call the complete-spectrum first-round acceptance rule.
    rows = dense_reference.spectral_prefixes(summary)["prefixes"]
    for row in rows:
        gap = row["exterior_gap_minus_error"]
        ratio = row["splitting_plus_error"] / gap if gap is not None and gap > 0 else None
        row["splitting_gap_ratio_with_error"] = ratio
        row["probe_allocation"] = bool(ratio is not None and (row["q"] == 1 or ratio <= ratio_limit))
    return {"scope": "all prefixes of this numerically checked low-energy window only",
            "status": "described", "prefixes": rows,
            "omitted_prefixes": {"first": len(rows) + 1, "last": summary["dimension"]}
            if len(rows) < summary["dimension"] else None,
            "bulk_gap": None, "topological_GSD": None}


def pilot_plan(pilots, document, *, max_count, exterior_levels=2, ratio_limit=0.1):
    """Plan an allocation from complete physical pilots; reassess at the new size.

    This local heuristic transfers competing prefix counts only between the
    same normalized physical definitions/couplings/boundaries and shape parity.
    It makes no commensurability theorem or finite-size extrapolation claim.
    """
    records = []
    for pilot in pilots:
        if pilot.quality["coverage"] != "complete_unreduced_finite_product_space":
            raise ValueError("This planner requires complete dense pilot coverage.")
        dense_reference.validate_eigensystem(pilot.matrix, pilot.energies, pilot.states,
                                             tolerance=pilot.quality["tolerance"])
        records.append({"physical": prepare_numerical_input(pilot.model.document), "summary": pilot.summary()})
    return pilot_plan_from_summaries(records, document, max_count=max_count,
                                    exterior_levels=exterior_levels, ratio_limit=ratio_limit)


def pilot_plan_from_summaries(pilots, document, *, max_count, exterior_levels=2, ratio_limit=0.1):
    """Use bound complete producer summaries for an allocation, not new validation.

    The numerical study/history reader owns their original file bindings.
    Reusing this heuristic does not rerun old matrices or qualify their states.
    """
    from autotqft.realization.first_round import screen
    _integer(max_count, "max_count")
    _integer(exterior_levels, "exterior_levels")
    _positive(ratio_limit, "ratio_limit")
    if not pilots or ratio_limit >= 1:
        raise ValueError("Complete pilots and a ratio below one are required.")
    target = prepare_numerical_input(document)
    dimension = interpret(target).dimension
    if dimension is None or max_count > dimension:
        raise ValueError("Planning requires a finite instance and an admissible maximum count.")

    def family(physical):
        value = deepcopy(physical)
        del value["instance"]["shape"]
        return value

    records, candidates = [], set()
    for pilot in pilots:
        source = prepare_numerical_input(pilot["physical"])
        summary = pilot["summary"]
        if family(source) != family(target):
            raise ValueError("Pilot and planned instance differ beyond shape; counts are not transferred.")
        shape, next_shape = source["instance"]["shape"], target["instance"]["shape"]
        if [n % 2 for n in shape] != [n % 2 for n in next_shape]:
            raise ValueError("Shape parity changes require a compatible pilot before count transfer.")
        if summary["quality"]["coverage"] != "complete_unreduced_finite_product_space":
            raise ValueError("This planner requires complete dense pilot coverage.")
        if summary["dimension"] != interpret(source).dimension:
            raise ValueError("Pilot dimensions differ from its physical input.")
        screen(summary, {"multiplet_ratio_max": ratio_limit})
        rows = dense_reference.spectral_prefixes(summary)["prefixes"]
        selected = [row["q"] for row in rows if row["exterior_gap_minus_error"] is not None
                    and row["exterior_gap_minus_error"] > 0
                    and (row["q"] == 1 or row["splitting_plus_error"] /
                         row["exterior_gap_minus_error"] <= ratio_limit)]
        candidates.update(selected)
        encoded = json.dumps(source, sort_keys=True, separators=(",", ":")).encode()
        records.append({"physical_input_sha256": hashlib.sha256(encoded).hexdigest(),
                        "shape": shape, "dimension": summary["dimension"],
                        "candidate_q": selected, "prefixes": rows})
    desired = max(candidates) + exterior_levels if candidates else None
    ready = desired is not None and desired <= max_count
    return {"status": "planned" if ready else "unresolved",
            "initial_count": desired if ready else None, "desired_count": desired,
            "max_count": max_count, "exterior_levels": exterior_levels,
            "ratio_limit": ratio_limit, "pilots": records,
            "planned_shape": target["instance"]["shape"],
            "reason": "pilot_prefixes_plus_exterior_levels" if ready else
                      "pilot_has_no_isolated_prefix" if desired is None else "pilot_window_exceeds_allocation",
            "scope": "initial allocation heuristic; reassess the new spectrum and unresolved geometry effects",
            "target_data_consumed": []}


def observe(result, *, max_probe_elements, ratio_limit=0.1, allow_empirical=False):
    """Connect checked partial frames to the existing local and EE/ES consumers."""
    _integer(max_probe_elements, "max_probe_elements")
    if type(allow_empirical) is not bool:
        raise ValueError("allow_empirical must be an explicit Boolean.")
    spectrum = prefixes(result.summary(), ratio_limit=ratio_limit)
    candidates = [row["q"] for row in spectrum["prefixes"] if row["probe_allocation"]]
    empirical = (allow_empirical and result.window.get("status") == "empirically_stable"
                 and result.quality.get("stability", {}).get("status") == "passed")
    if empirical:
        candidates = [row["q"] for row in result.quality["stability"]["observed_prefixes"]
                      if row["q"] in result.window["diagnostic_candidates"] and
                      (row["q"] == 1 or row["splitting_gap_ratio_with_margin"] <= ratio_limit)]
    if not candidates:
        return {"spectrum": spectrum, "status": "no_qualified_probe_prefix"}
    if max(candidates) > result.states.shape[1]:
        raise dense_reference.NumericalQualityFailed("Probe requests an unavailable state column.")
    elements = first_round_observables.probe_elements(result.model, candidates)
    deferred = lambda name: {"status": "resource_unavailable", "required_elements": elements[name]}
    local = (first_round_observables.local_diagnostics(result, candidates)
             if elements["local"] <= max_probe_elements else deferred("local"))
    entanglement = (first_round_observables.ordinary_entanglement(result, candidates)
                   if elements["entanglement"] <= max_probe_elements else deferred("entanglement"))
    return {"spectrum": spectrum, "status": "scoped_probes", "candidate_q": candidates,
            "coverage": result.quality["coverage"],
            "prefix_basis": "empirical_block_stability_only" if empirical else "numerically_checked_lowest_indices",
            "window": result.window, "probe_elements": elements,
            "local": local, "entanglement": entanglement}


def solve(document, *, initial_count, max_count, memory_bytes, coverage_memory_bytes,
          tolerance=1e-8, max_iterations=200, seed=0, exterior_levels=2,
          ratio_limit=0.1, observer=None, verbose=False):
    """Whole-attempt window growth; operational stops preserve returned diagnostics.

    scientific-ref:SciPy_low_energy_algorithms@1.18.0
    A full starting block handles repeated eigenvalues up to its dimension.
    The independent index guard, not a random start, decides prefix coverage.
    No partial iterative state is persisted or used as a resume checkpoint.
    """
    for name, value in (("initial_count", initial_count), ("max_count", max_count),
                        ("memory_bytes", memory_bytes), ("max_iterations", max_iterations),
                        ("exterior_levels", exterior_levels)):
        _integer(value, name)
    _integer(coverage_memory_bytes, "coverage_memory_bytes", 0)
    _integer(seed, "seed", 0)
    _positive(tolerance, "tolerance")
    _positive(ratio_limit, "ratio_limit")
    if initial_count > max_count or ratio_limit >= 1:
        raise ValueError("Invalid window or allocation ratio.")
    dimension = interpret(document).dimension
    if dimension is not None and max_count > dimension:
        raise ValueError("Requested window exceeds the complete finite dimension.")
    started = time.monotonic()
    model, matrix, conversion, estimate = assemble(
        document, count=initial_count, memory_bytes=memory_bytes,
        max_iterations=max_iterations, observer=observer)
    count, attempts, previous = initial_count, [], None
    assembly_seconds = time.monotonic() - started
    while True:
        estimate = storage_estimate(model, count, nnz=matrix.nnz, max_iterations=max_iterations)
        if estimate["estimated_peak_bytes"] > memory_bytes:
            if previous is None:
                raise dense_reference.ReferenceUnavailable("Low-energy block estimate exceeds the numerical allocation.")
            previous.window.update(status="unresolved", reason="window_growth_memory_unavailable", next_count=count)
            previous.attempts.append({"requested_count": count, "status": "resource_refused", "estimate": estimate})
            previous.costs["total_seconds"] = time.monotonic() - started
            return previous
        call_started = time.monotonic()
        method = "scipy.sparse.linalg.lobpcg_block"
        # SciPy otherwise silently falls back to dense eigh when 5k > D.
        # Expose and budget that distinct small-problem method before calling it.
        small_dense = 5 * count > model.dimension
        dense_workspace = 4 * 16 * model.dimension**2 + 16 * model.dimension * count
        if small_dense and dense_workspace + estimate["sparse_bytes"] + RUNTIME_ALLOWANCE_BYTES > memory_bytes:
            if previous is None:
                raise dense_reference.ReferenceUnavailable("Small-problem indexed eigensolve exceeds the numerical allocation.")
            previous.window.update(status="unresolved", reason="small_problem_workspace_unavailable", next_count=count)
            previous.attempts.append({"requested_count": count, "status": "resource_refused",
                                      "dense_workspace_estimate_bytes": dense_workspace})
            previous.costs["total_seconds"] = time.monotonic() - started
            return previous
        _observe(observer, "eigensolve_start", dimension=model.dimension, requested=count, small_dense=small_dense)
        native_failure = None
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                if small_dense:
                    method = "scipy.linalg.eigh_evr_indexed_small_problem"
                    energies, states = linalg.eigh(matrix.toarray(), subset_by_index=[0, count - 1], driver="evr")
                    history = []
                else:
                    rng = np.random.default_rng(seed + len(attempts))
                    initial = rng.standard_normal((model.dimension, count)) + 1j * rng.standard_normal((model.dimension, count))
                    initial, _ = np.linalg.qr(initial, mode="reduced")
                    energies, states, history = lobpcg(
                        matrix, initial, largest=False, tol=tolerance / 20,
                        maxiter=max_iterations, verbosityLevel=int(verbose), retResidualNormsHistory=True)
            except linalg.LinAlgError as exc:
                native_failure = str(exc)
                energies, states = np.empty(0), np.empty((model.dimension, 0), dtype=complex)
                history = []
        order = np.argsort(energies, kind="stable")
        energies, states = energies[order], states[:, order]
        attempt = {"requested_count": count, "returned_count": len(energies), "method": method,
                   "seed": seed + len(attempts), "max_iterations": max_iterations,
                   "warnings": [str(w.message) for w in caught],
                   "residual_history": _history_diagnostic(history),
                   "solve_seconds": time.monotonic() - call_started, "estimate": estimate}
        # Retain residual diagnostics even when the whole frame fails quality.
        residuals = np.linalg.norm(matrix @ states - states * energies, axis=0)
        norms = np.linalg.norm(states, axis=0)
        converged = (norms > 0) & (residuals <= tolerance * (1 + np.abs(energies)) * norms)
        attempt.update(residuals=_finite_diagnostic(residuals.tolist()),
                       residual_converged_count=int(np.count_nonzero(converged)))
        _observe(observer, "eigensolve_return", requested=count, elapsed_seconds=attempt["solve_seconds"])
        try:
            quality = validate_pairs(matrix, energies, states, tolerance=tolerance)
        except dense_reference.NumericalQualityFailed as exc:
            attempt.update(status="solver_failed" if native_failure is not None else "quality_failed",
                           reason=native_failure or str(exc),
                           returned_energy_diagnostic=_history_diagnostic([energies])[0])
            attempts.append(attempt)
            _observe(observer, "eigensolve_quality_failure", requested=count, reason=str(exc))
            if previous is not None:
                previous.window.update(status="unresolved", reason="window_growth_quality_failed", next_count=count)
                previous.costs["total_seconds"] = time.monotonic() - started
                return previous
            quality = {"status": "failed_returned_pair_checks", "coverage": "unresolved",
                       "ordered_energy_error_estimate": None, "reason": native_failure or str(exc),
                       "tolerance": tolerance, "returned_count": 0}
            # Failed native outputs stay in the attempt diagnostics. They are
            # not a usable state frame, including when only some pairs fail.
            energies, states = np.empty(0), np.empty((model.dimension, 0), dtype=complex)
            return LowEnergyResult(model, matrix, energies, states, quality,
                {"method": method, "assembly_seconds": assembly_seconds, "total_seconds": time.monotonic() - started},
                attempts, {"status": "unresolved", "reason": "eigensolver_quality_failed", "max_count": max_count})
        # Coverage storage and persistent states must both fit the allocation.
        guard_budget = min(coverage_memory_bytes,
                           max(0, memory_bytes - estimate["sparse_bytes"] - estimate["returned_state_bytes"] - RUNTIME_ALLOWANCE_BYTES))
        guard = index_coverage(matrix, energies, quality, conversion_error=conversion,
                               memory_bytes=guard_budget, observer=observer)
        guard["algorithm_independent_of_eigenvectors"] = not small_dense
        quality.update(index_guard=guard, coefficient_conversion_frobenius_error_estimate=conversion)
        if guard["status"] == "passed":
            quality.update(status="passed_low_energy_checks", coverage="numerically_checked_lowest_prefix",
                           ordered_energy_error_estimate=guard["ordered_energy_error_estimate"],
                           error_scope="floating-point indexed-prefix diagnostic; not rigorous interval proof")
        attempt.update(status=quality["status"], energies=energies.tolist(),
                       residuals=quality["residuals"], coverage=quality["coverage"], index_guard=guard)
        attempts.append(attempt)
        result = LowEnergyResult(model, matrix, energies, states, quality,
            {"method": method, "assembly_seconds": assembly_seconds, "total_seconds": time.monotonic() - started,
             "memory_budget_bytes": memory_bytes, "estimate": estimate}, attempts,
            {"status": "unresolved", "max_count": max_count, "exterior_levels": exterior_levels,
             "requested_count": count, "full_physical_dimension": model.dimension})
        if guard["status"] != "passed":
            if previous is not None:
                previous.window.update(status="unresolved", reason="window_growth_coverage_unresolved", next_count=count)
                previous.costs["total_seconds"] = time.monotonic() - started
                return previous
            result.window["reason"] = guard["reason"]
            return result
        rows = prefixes(result.summary(), ratio_limit=ratio_limit)["prefixes"]
        allocated = [row["q"] for row in rows if row["probe_allocation"]]
        radius = quality["ordered_energy_error_estimate"]
        next_energy = guard["next_energy"]
        edge_gap = next_energy - energies[-1] - 2 * radius if next_energy is not None else None
        edge_splitting = energies[-1] - energies[0] + 2 * radius
        # A flat window may cut the ground cluster. A resolved next index can
        # also reveal a whole candidate at q=count, whose vectors need expansion.
        edge_candidate = bool(next_energy is not None and
                          (energies[-1] - energies[0] <= 2 * radius or
                           (edge_gap > 0 and edge_splitting / edge_gap <= ratio_limit)))
        desired = max([initial_count] + [q + exterior_levels for q in allocated])
        if edge_candidate:
            desired = max(desired, count + exterior_levels)
        result.window.update(allocated_candidates=allocated, boundary_candidate=edge_candidate,
                             desired_count=desired, selection="numerical prefixes and exterior coverage; no target q")
        if count == model.dimension and desired > count:
            result.window.update(status="unresolved", reason="complete_spectrum_has_insufficient_exterior_levels")
            return result
        if desired <= count or count == model.dimension:
            result.window.update(status="ready" if allocated else "no_isolated_candidate_in_window",
                                 reason="declared_window_and_exterior_levels_checked" if allocated else "no_selected_prefix")
            return result
        if count == max_count:
            result.window.update(status="unresolved", reason="window_allocation_exhausted")
            return result
        next_count = min(max_count, max(desired, 2 * count))
        attempt["next_count"] = next_count
        _observe(observer, "window_expand", previous=count, requested=next_count)
        previous, count = result, next_count


def matrix_free_storage_estimate(model, count, *, previous_count=0, chunk_rows=65536,
                                 local_matrix_bytes=0, max_iterations=200, working_count=None):
    """Block-solver, comparison and action workspace; no global-matrix storage.

    Includes the previous block and a second independent start. This is a
    planning proxy plus runtime allowance, not a measured peak or reservation.
    """
    _integer(count, "count")
    working_count = count if working_count is None else working_count
    _integer(working_count, "working_count")
    _integer(previous_count, "previous_count", 0)
    _integer(chunk_rows, "chunk_rows")
    _integer(max_iterations, "max_iterations")
    n = model.dimension
    if n is None:
        raise dense_reference.ReferenceUnavailable("Infinite local space needs an explicit physical projection.")
    if count > n:
        raise ValueError("Requested window exceeds the complete finite dimension.")
    if not count <= working_count <= n:
        raise ValueError("Working block must contain the requested window within the finite dimension.")
    vector = 16 * n
    # The 18-qubit control exceeded the 26*k proxy by about 7.5%, including
    # native copies/allocator retention. Keep a measured planning margin;
    # C still samples actual process-group RSS against the execution budget.
    live_columns = 32 * working_count + previous_count + 4
    chunks = min(chunk_rows, n) * (48 * working_count + 128)
    solver = (vector * live_columns + 128 * (3 * working_count)**2
              + 16 * working_count * (max_iterations + 4))
    return {"dimension": n, "vector_bytes": vector, "returned_state_bytes": vector * count,
            "requested_count": count, "working_count": working_count,
            "live_vector_columns_estimate": live_columns, "solver_bytes": solver,
            "chunk_workspace_bytes": chunks, "local_matrix_bytes": local_matrix_bytes,
            "global_matrix_bytes": 0, "runtime_allowance_bytes": RUNTIME_ALLOWANCE_BYTES,
            "estimated_peak_bytes": solver + chunks + local_matrix_bytes + RUNTIME_ALLOWANCE_BYTES,
            "meaning": "full-state and working-block planning proxy; not measured peak or a reservation"}


def _finite_diagnostic(values):
    if isinstance(values, list):
        return [_finite_diagnostic(value) for value in values]
    return values if math.isfinite(values) else None


def _history_diagnostic(history):
    return [{"real": _finite_diagnostic(np.asarray(row).real.tolist()),
             "imaginary": _finite_diagnostic(np.asarray(row).imag.tolist())} for row in history]


def _matrix_free_frame(operator, count, *, seed, tolerance, max_iterations, observer, working_count=None):
    # scientific-ref:SciPy_low_energy_algorithms@1.18.0
    # Guard 5*k <= n before invoking SciPy: this route never uses its fallback.
    working_count = count if working_count is None else working_count
    if 5 * working_count > operator.shape[0]:
        raise dense_reference.ReferenceUnavailable("Matrix-free LOBPCG requires 5 * working_count <= dimension.")
    started = time.monotonic()
    _observe(observer, "eigensolve_start", dimension=operator.shape[0], requested=count, seed=seed,
             working_count=working_count, representation="matrix_free")
    attempt = {"requested_count": count, "working_count": working_count,
               "seed": seed, "max_iterations": max_iterations,
               "method": "scipy.sparse.linalg.lobpcg_matrix_free_block"}
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            rng = np.random.default_rng(seed)
            initial = (rng.standard_normal((operator.shape[0], working_count))
                       + 1j * rng.standard_normal((operator.shape[0], working_count)))
            initial, _ = np.linalg.qr(initial, mode="reduced")
            energies, states, history = lobpcg(operator, initial, largest=False,
                tol=tolerance / 20, maxiter=max_iterations, retResidualNormsHistory=True)
            energies, states = np.asarray(energies), np.asarray(states)
            attempt["returned_count"] = len(energies) if energies.ndim == 1 else 0
            attempt["returned_working_count"] = attempt["returned_count"]
            if (energies.shape != (working_count,) or states.shape != (operator.shape[0], working_count)
                    or np.iscomplexobj(energies) or not np.all(np.isfinite(energies))
                    or not np.all(np.isfinite(states))):
                raise dense_reference.NumericalQualityFailed("Eigensolver returned an invalid working block.")
            order = np.argsort(energies, kind="stable")
            energies, states = energies[order], states[:, order]
            if working_count > count:
                residuals = np.linalg.norm(operator @ states - states * energies, axis=0)
                attempt.update(working_energies=energies.tolist(),
                               working_residuals=_finite_diagnostic(residuals.tolist()),
                               auxiliary_scope="iterative workspace only; not accepted states or index coverage")
                # This prefix is prescribed before the solve. Never remove a
                # failed requested column or fill its place from auxiliary ones.
                energies, states = energies[:count].copy(), states[:, :count].copy()
            quality = validate_pairs(operator, energies, states, tolerance=tolerance)
            attempt.update(status="passed_returned_pair_checks", returned_count=count, energies=energies.tolist(),
                           residuals=quality["residuals"],
                           residual_history=_history_diagnostic(history))
        except (linalg.LinAlgError, FloatingPointError, ValueError) as exc:
            # Failure diagnostics remain a failed attempt, never a shorter
            # accepted frame. The caller retains the preceding valid frame.
            attempt.update(status="failed_returned_pair_checks", reason=str(exc))
            attempt.setdefault("returned_count", 0)
            if "energies" in locals():
                attempt["returned_energy_diagnostic"] = _history_diagnostic([energies])[0]
            if "history" in locals():
                attempt["residual_history"] = _history_diagnostic(history)
            energies, states = np.empty(0), np.empty((operator.shape[0], 0), dtype=complex)
            quality = {"status": "failed_returned_pair_checks", "coverage": "unresolved",
                       "ordered_energy_error_estimate": None, "tolerance": tolerance,
                       "returned_count": 0, "reason": str(exc)}
            _observe(observer, "eigensolve_quality_failure", requested=count, seed=seed, reason=str(exc))
    attempt.update(warnings=[str(w.message) for w in caught], solve_seconds=time.monotonic() - started)
    _observe(observer, "eigensolve_return", requested=count, seed=seed, status=quality["status"],
             elapsed_seconds=attempt["solve_seconds"])
    return energies, states, quality, attempt


def observed_prefixes(energies, quality, conversion, ratio_limit):
    """Describe every returned prefix; margins do not identify missing indices."""
    # These margins describe the returned frame only: residuals do not bound
    # errors against the true ordered spectrum, including its multiplicities.
    radius = max(quality["residuals"], default=0) + conversion
    rows = []
    for q in range(1, len(energies) + 1):
        splitting = float(energies[q-1] - energies[0])
        gap = float(energies[q] - energies[q-1]) if q < len(energies) else None
        lower = gap - 2 * radius if gap is not None else None
        ratio = (0 if q == 1 else splitting + 2 * radius) / lower if lower is not None and lower > 0 else None
        rows.append({"q": q, "returned_splitting": splitting, "returned_exterior_gap": gap,
                     "residual_conversion_margin": radius,
                     "splitting_gap_ratio_with_margin": ratio,
                     "diagnostic_candidate": bool(ratio is not None and (q == 1 or ratio <= ratio_limit))})
    return rows


def compare_frames(energies, states, other_energies, other_states, candidates, *,
                   tolerance, subspace_tolerance):
    """Empirical energy/subspace agreement; does not establish omitted indices."""
    count = min(len(energies), len(other_energies))
    differences = np.abs(energies[:count] - other_energies[:count])
    allowance = tolerance * (1 + np.maximum(np.abs(energies[:count]), np.abs(other_energies[:count])))
    spectrum_agrees = bool(count and np.all(differences <= allowance))
    rows = []
    for q in candidates:
        available = q <= count
        leakage = None
        if available:
            a, b = states[:, :q], other_states[:, :q]
            overlap = a.conj().T @ b
            # No N-by-N projector; compare whole subspaces, not individual
            # vectors whose bases can rotate inside a degenerate manifold.
            leakage = float(max(np.linalg.norm(b - a @ overlap, "fro"),
                                np.linalg.norm(a - b @ overlap.conj().T, "fro")))
        rows.append({"q": q, "available": available, "subspace_leakage_frobenius": leakage,
                     "passed": bool(available and spectrum_agrees and leakage <= subspace_tolerance)})
    return {"compared_energy_count": count, "spectrum_agrees": spectrum_agrees,
            "maximum_energy_difference": float(np.max(differences)) if count else None,
            "subspace_tolerance": subspace_tolerance, "prefixes": rows,
            "meaning": "stability under this start/block change; no lowest-index or multiplicity certificate"}


def solve_matrix_free(document, *, initial_count, max_count, memory_bytes, tolerance=1e-8,
                      max_iterations=200, seed=0, exterior_levels=2, ratio_limit=0.1,
                      independent_starts=2, subspace_tolerance=1e-5, chunk_rows=65536,
                      minimum_count=None, block_padding=0, observer=None):
    """Adaptive matrix-free ED with declared empirical start/block comparisons.

    Every round uses independent full random blocks. Diagnostic candidates need
    agreement across starts, an expanded block, and the requested exterior
    levels. Coverage of the true lowest indices remains unresolved. No global
    Hamiltonian, dense guard, hidden sector, or target multiplicity is used.
    Failed solves may expand the block within the same explicit allocation;
    their states are never accepted. ``minimum_count`` optionally requires a
    larger observed window before stopping at a stable smaller candidate. It
    is a study request, not an inferred multiplicity or a coverage certificate.
    ``block_padding`` adds declared auxiliary working columns at every round.
    Only the prescribed first ``count`` ordered columns are returned and all
    must pass quality checks. Auxiliary diagnostics never count as accepted
    states, exterior evidence or an independent spectral guard.
    """
    for name, value in (("initial_count", initial_count), ("max_count", max_count),
                        ("memory_bytes", memory_bytes), ("max_iterations", max_iterations),
                        ("exterior_levels", exterior_levels), ("chunk_rows", chunk_rows)):
        _integer(value, name)
    _integer(independent_starts, "independent_starts", 2)
    _integer(block_padding, "block_padding", 0)
    _integer(seed, "seed", 0)
    for name, value in (("tolerance", tolerance), ("ratio_limit", ratio_limit),
                        ("subspace_tolerance", subspace_tolerance)):
        _positive(value, name)
    if initial_count > max_count or ratio_limit >= 1:
        raise ValueError("Invalid window or allocation ratio.")
    minimum_count = initial_count if minimum_count is None else minimum_count
    _integer(minimum_count, "minimum_count")
    if not initial_count <= minimum_count <= max_count:
        raise ValueError("Minimum study window must lie within the requested count allocation.")
    document = prepare_numerical_input(document)
    model = interpret(document)
    estimate = matrix_free_storage_estimate(model, initial_count, chunk_rows=chunk_rows,
                                            max_iterations=max_iterations,
                                            working_count=initial_count + block_padding)
    if max_count > model.dimension:
        raise ValueError("Requested window exceeds the complete finite dimension.")
    if 5 * (initial_count + block_padding) > model.dimension:
        raise dense_reference.ReferenceUnavailable("Requested initial block requires SciPy's dense fallback.")
    if estimate["estimated_peak_bytes"] > memory_bytes:
        raise dense_reference.ReferenceUnavailable("Matrix-free block estimate exceeds the numerical allocation.")
    started = time.monotonic()
    operator = compile_hamiltonian(document, memory_bytes=memory_bytes, chunk_rows=chunk_rows, observer=observer)
    compilation_seconds = time.monotonic() - started
    count, attempts, previous = initial_count, [], None
    limit = min(max_count, model.dimension // 5 - block_padding)

    def finish(result, status, reason):
        result.window.update(status=status, reason=reason)
        result.costs.update(total_seconds=time.monotonic() - started, operator=operator.statistics())
        return result

    def grow(result, reason, candidates=()):
        desired = max([count + 1] + [q + exterior_levels for q in candidates])
        next_count = min(limit, max(desired, 2 * count))
        result.window.update(next_count=next_count, reason=reason)
        attempts[-1]["next_count"] = next_count
        _observe(observer, "window_expand", previous=count, requested=next_count, reason=reason)
        return next_count

    while True:
        estimate = matrix_free_storage_estimate(model, count,
            previous_count=len(previous.energies) if previous is not None else 0,
            chunk_rows=chunk_rows, local_matrix_bytes=operator.local_matrix_bytes, max_iterations=max_iterations,
            working_count=count + block_padding)
        if estimate["estimated_peak_bytes"] > memory_bytes:
            if previous is None:
                raise dense_reference.ReferenceUnavailable("Compiled matrix-free block exceeds the numerical allocation.")
            attempts.append({"requested_count": count, "working_count": count + block_padding,
                             "status": "resource_refused", "estimate": estimate})
            previous.window["next_count"] = count
            return finish(previous, "unresolved", "window_growth_memory_unavailable")
        energies, states, quality, attempt = _matrix_free_frame(operator, count,
            seed=seed + len(attempts), tolerance=tolerance, max_iterations=max_iterations, observer=observer,
            working_count=count + block_padding)
        attempt["estimate"] = estimate
        attempts.append(attempt)
        result = LowEnergyResult(model, operator, energies, states, quality,
            {"method": "scipy.sparse.linalg.lobpcg_matrix_free_block", "estimate": estimate,
             "compilation_seconds": compilation_seconds, "memory_budget_bytes": memory_bytes}, attempts,
            {"status": "unresolved", "requested_count": count, "max_count": max_count,
             "minimum_count": minimum_count, "block_padding": block_padding,
             "method_max_count": model.dimension // 5 - block_padding, "exterior_levels": exterior_levels,
             "full_physical_dimension": model.dimension, "allocated_candidates": [],
             "diagnostic_candidates": [], "selection": "observed spectral prefixes; no target q"})
        if quality["status"] != "passed_returned_pair_checks":
            retained = (previous if previous is not None and
                        previous.quality["status"] == "passed_returned_pair_checks" else result)
            if count == limit:
                return finish(retained, "unresolved", "eigensolver_quality_failed")
            previous, count = retained, grow(retained, "eigensolver_quality_failed")
            continue
        rows = observed_prefixes(energies, quality, operator.conversion_error, ratio_limit)
        candidates = [r["q"] for r in rows if r["diagnostic_candidate"]]
        comparisons = []
        for restart in range(1, independent_starts):
            other_e, other_v, other_quality, other_attempt = _matrix_free_frame(operator, count,
                seed=seed + len(attempts), tolerance=tolerance, max_iterations=max_iterations, observer=observer,
                working_count=count + block_padding)
            attempts.append(other_attempt)
            if other_quality["status"] != "passed_returned_pair_checks":
                break
            comparison = compare_frames(energies, states, other_e, other_v, candidates,
                                       tolerance=tolerance, subspace_tolerance=subspace_tolerance)
            comparison["seed"] = other_attempt["seed"]
            comparisons.append(comparison)
            del other_e, other_v
        if other_quality["status"] != "passed_returned_pair_checks":
            if count == limit:
                return finish(result, "unresolved", "independent_start_quality_failed")
            previous, count = result, grow(result, "independent_start_quality_failed")
            continue
        expanded = None
        if previous is not None and len(previous.energies):
            expanded = compare_frames(energies, states, previous.energies, previous.states, candidates,
                                      tolerance=tolerance, subspace_tolerance=subspace_tolerance)
            expanded["previous_count"] = len(previous.energies)
        stable = set(candidates)
        for check in [*comparisons, expanded]:
            stable &= {row["q"] for row in check["prefixes"] if row["passed"]} if check is not None else set()
        exterior = [q for q in candidates if q + exterior_levels <= count]
        passed = bool(candidates and stable == set(candidates) and exterior == candidates)
        quality["stability"] = {"status": "passed" if passed else "unresolved",
            "method": "independent_starts_and_expanded_block", "independent_starts": independent_starts,
            "start_comparisons": comparisons, "expanded_block_comparison": expanded,
            "observed_prefixes": rows, "stable_candidates": sorted(stable),
            "candidates_with_exterior_levels": exterior,
            "meaning": "empirical returned-window evidence; omitted lower states and multiplicities remain unresolved"}
        quality["coefficient_conversion_operator_norm_error_estimate"] = operator.conversion_error
        result.window["diagnostic_candidates"] = sorted(stable) if passed else []
        _observe(observer, "window_stability", requested=count, candidates=candidates,
                 stable_candidates=sorted(stable), passed=passed)
        if passed and count >= minimum_count:
            return finish(result, "empirically_stable", "starts_expansion_subspaces_and_exterior_agree")
        if count == limit:
            reason = "matrix_free_method_window_limit" if limit < max_count else "window_allocation_exhausted"
            return finish(result, "unresolved", reason)
        reason = "minimum_study_window_not_reached" if passed else "window_stability_unresolved"
        previous, count = result, grow(result, reason, candidates)
