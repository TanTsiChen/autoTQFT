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
from fractions import Fraction
import hashlib
import json
import math
import time
import warnings

import numpy as np
import scipy
from scipy import linalg, sparse
from scipy.sparse.linalg import LinearOperator, lobpcg
import sympy as sp

from autotqft.lattice.model import interpret
from autotqft.realization import dense_reference, observables, spectral_window
from autotqft.realization.numerical_input import prepare_numerical_input
from autotqft.realization.matrix_free import Hamiltonian, compile_hamiltonian
from autotqft.realization.numerical_precision import double_array, require_double_dtype, PrecisionError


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
    """Assemble every exact action entry before real/complex double conversion."""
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
    real = all(value.is_real is True for value in exact.values())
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
        rows.append(i); columns.append(j); values.append(number.real if real else number); error_squares.append(error)
    matrix = sparse.csr_array((np.asarray(values, dtype=np.float64 if real else np.complex128), (rows, columns)),
                              shape=(model.dimension, model.dimension))
    conversion = math.hypot(*error_squares)
    _observe(observer, "assembly_return", entries=matrix.nnz, dimension=model.dimension,
             elapsed_seconds=time.monotonic() - started)
    return model, matrix, conversion, estimate


def _pair_metrics(matrix, energies, states):
    norms = np.linalg.norm(states, axis=0)
    residuals = np.linalg.norm(matrix @ states - states * energies, axis=0)
    defect = states.conj().T @ states - np.eye(len(energies))
    with np.errstate(divide="ignore", invalid="ignore"):
        relative = residuals / ((1 + np.abs(energies)) * norms)
    return norms, residuals, relative, defect


def validate_pairs(matrix, energies, states, *, tolerance):
    """Check the entire returned frame; no conclusion about omitted eigenpairs."""
    _positive(tolerance, "tolerance")
    operator = isinstance(matrix, LinearOperator)
    if operator or sparse.issparse(matrix):
        require_double_dtype(matrix.dtype, "Hamiltonian")
        h = matrix if operator else sparse.csr_array(matrix)
    else:
        h = sparse.csr_array(double_array(matrix, "Hamiltonian"))
    e, v = double_array(energies, "Eigenvalues", real=True), double_array(states, "Eigenvectors")
    dimension = h.shape[0]
    if (h.shape != (dimension, dimension) or dimension < 1 or
            e.ndim != 1 or not 1 <= len(e) <= dimension or np.iscomplexobj(e) or
            v.shape != (dimension, len(e)) or
            not all(np.all(np.isfinite(x)) for x in (e, v)) or
            (not operator and not np.all(np.isfinite(h.data))) or
            np.any(np.diff(e) < 0)):
        raise dense_reference.NumericalQualityFailed("Invalid ordered low-energy frame or Hamiltonian.")
    hermiticity = None if operator else float(sparse.linalg.norm(h - h.conj().T))
    norms, residuals, relative, defect = _pair_metrics(h, e, v)
    orthogonality = float(np.linalg.norm(defect, "fro"))
    if np.any(norms == 0):
        raise dense_reference.NumericalQualityFailed("Zero state column.")
    if (not all(np.all(np.isfinite(x)) for x in (residuals, relative, orthogonality))
            or (operator and h.hermiticity["status"] != "exact")
            or (not operator and (not math.isfinite(hermiticity) or hermiticity > tolerance))
            or orthogonality >= 1 or orthogonality > tolerance or np.max(relative) > tolerance):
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
    require_double_dtype(matrix.dtype, "Index-guard Hamiltonian")
    energies = double_array(energies, "Index-guard eigenvalues", real=True)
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
        require_double_dtype(reference.dtype, "Index-guard eigenvalues", real=True)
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
    physical_indices: object = None
    sector: object = None

    def summary(self):
        result = {"method": self.costs["method"], **self.producer_versions,
                "dimension": self.model.dimension if self.physical_indices is None else len(self.physical_indices),
                "returned_count": len(self.energies),
                "basis": {"kind": "model_reference_product_basis", "last_factor_varies_fastest": True,
                          "factors": self.model.geometry.factors,
                          "local_dimensions": [self.model.spaces[s].dimension for s in self.model.assignment]},
                "energies": self.energies.tolist(), "quality": self.quality,
                "costs": self.costs, "attempts": self.attempts, "window": self.window,
                "target_data_consumed": []}
        if self.physical_indices is not None:
            result['basis'].update(kind='selected_sector_product_basis', sector=self.sector,
                                   physical_indices='states.npz:physical_indices')
        return result


def solve_sector_dense(document, *, sector, memory_bytes, tolerance=1e-8, subspace_tolerance=1e-5, observer=None):
    """Complete standard Hermitian ED within an explicitly selected sector."""
    from autotqft.realization import conserved_sectors
    _integer(memory_bytes, 'memory_bytes')
    _positive(tolerance, 'tolerance')
    _positive(subspace_tolerance, 'subspace_tolerance')
    document = prepare_numerical_input(document)
    started = time.monotonic()
    parent = compile_hamiltonian(document, memory_bytes=memory_bytes, observer=observer)
    operator = conserved_sectors.prepare(parent, sector, memory_bytes=memory_bytes)
    n = operator.shape[0]
    estimate = operator.assembly_cost['estimated_peak_bytes'] + operator.parent.local_matrix_bytes + 16*(12*n*n+16*n)
    if estimate > memory_bytes:
        raise dense_reference.ReferenceUnavailable('Complete sector ED exceeds its dense workspace allocation.')
    _observe(observer, 'eigensolve_start', representation='dense', kernel='scipy_eigh', dimension=n, requested=n)
    matrix = operator.matrix.toarray()
    origin = float(np.mean(matrix.diagonal().real))
    centered = matrix.copy()
    centered.flat[::n+1] -= origin
    if abs(origin) > float(np.max(np.sum(np.abs(centered), axis=1))):
        matrix = centered
    else:
        origin = 0.
    e, v = linalg.eigh(matrix, driver='evd')
    e += origin
    quality = validate_pairs(operator, e, v, tolerance=tolerance)
    quality['complete_selected_sector'] = {'dimension': n, 'method': 'scipy.linalg.eigh_evd',
        'scope': 'all eigenpairs of this invariant block; no global ground-sector ordering'}
    quality['coefficient_conversion_operator_norm_error_estimate'] = operator.conversion_error
    _observe(observer, 'eigensolve_return', representation='dense', kernel='scipy_eigh',
             returned_count=n, dtype=v.dtype.name, elapsed_seconds=time.monotonic()-started)
    return LowEnergyResult(parent.model, operator, e, v, quality,
        {'method': 'scipy.linalg.eigh_complete_sector', 'operator': operator.statistics(),
         'estimate': {'estimated_peak_bytes': estimate}, 'memory_budget_bytes': memory_bytes,
         'wall_seconds': time.monotonic()-started, 'native_energy_shift': origin}, [],
        {'status': 'complete_selected_sector', 'requested_count': n, 'max_count': n,
         'subspace_tolerance': subspace_tolerance,
         'reason': 'complete_selected_sector_diagonalization', 'diagnostic_candidates': [],
         'full_physical_dimension': parent.model.dimension},
        physical_indices=operator.physical_indices, sector=operator.sector)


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
    # not call the complete-spectrum prefix screen.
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
    from autotqft.realization.spectral_window import screen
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
    empirical = allow_empirical and isinstance(result.matrix, Hamiltonian)
    if empirical:
        candidates = [row["q"] for row in empirical_prefixes(result.summary(), ratio_limit=ratio_limit)
                      if row["empirical_eligible"]]
    if not candidates:
        return {"spectrum": spectrum, "status": "no_qualified_probe_prefix"}
    if max(candidates) > result.states.shape[1]:
        raise dense_reference.NumericalQualityFailed("Probe requests an unavailable state column.")
    elements = observables.probe_elements(result.model, candidates)
    deferred = lambda name: {"status": "resource_unavailable", "required_elements": elements[name]}
    local = (observables.local_diagnostics(result, candidates)
             if elements["local"] <= max_probe_elements else deferred("local"))
    entanglement = (observables.ordinary_entanglement(result, candidates)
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
                    initial = rng.standard_normal((model.dimension, count), dtype=np.float64)
                    if matrix.dtype.kind == "c":
                        initial = initial + 1j * rng.standard_normal(initial.shape, dtype=np.float64)
                    initial, _ = np.linalg.qr(initial, mode="reduced")
                    energies, states, history = lobpcg(
                        matrix, initial, largest=False, tol=tolerance / 20,
                        maxiter=max_iterations, verbosityLevel=int(verbose), retResidualNormsHistory=True)
                require_double_dtype(energies.dtype, "Native eigenvalues", real=True)
                require_double_dtype(states.dtype, "Native eigenvectors")
            except (linalg.LinAlgError, PrecisionError) as exc:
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


def iterative_working_count(requested, *, block_padding=0, solver="lobpcg"):
    """Shared preflight/solver rule for auxiliary iterative columns."""
    _integer(requested, "requested")
    _integer(block_padding, "block_padding", 0)
    if solver not in {"lobpcg", "adaptive"}:
        raise ValueError("Unknown matrix-free block solver policy.")
    return max(requested + block_padding, 2 * requested) if solver == "adaptive" else requested + block_padding


def iterative_storage_estimate(model, count, *, previous_count=0, chunk_rows=65536,
                                 local_matrix_bytes=0, max_iterations=200, working_count=None,
                                 basis_limit=None, reference_bytes=0, dtype=np.complex128,
                                 retained_workspace_bytes=0, dimension=None, matrix_bytes=0):
    """Block-solver, comparison and action workspace, plus retained matrices.

    Includes the previous block and a second independent start. This is a
    planning proxy plus runtime allowance, not a measured peak or reservation.
    Before action compilation the default reserves complex double vectors.
    Afterwards use the compiler-proved action dtype. Reference transforms and
    chunk/index temporaries keep their separate conservative allowances.
    """
    _integer(count, "count")
    working_count = count if working_count is None else working_count
    _integer(working_count, "working_count")
    _integer(previous_count, "previous_count", 0)
    _integer(chunk_rows, "chunk_rows")
    _integer(max_iterations, "max_iterations")
    _integer(reference_bytes, "reference_bytes", 0)
    _integer(retained_workspace_bytes, "retained_workspace_bytes", 0)
    _integer(matrix_bytes, "matrix_bytes", 0)
    n = model.dimension if dimension is None else dimension
    if n is None:
        raise dense_reference.ReferenceUnavailable("Infinite local space needs an explicit physical projection.")
    if count > n:
        raise ValueError("Requested window exceeds the complete finite dimension.")
    if not count <= working_count <= n:
        raise ValueError("Working block must contain the requested window within the finite dimension.")
    require_double_dtype(dtype, "Matrix-free storage estimate")
    vector = np.dtype(dtype).itemsize * n
    # Difficult 18-qubit starts keep more native columns active than the
    # earlier controls: 32*k underestimated a 2.49 GiB measured peak. Keep
    # 40*k for LOBPCG; the separate fixed-buffer residual kernel needs two
    # tall bases plus a conservative copy/work margin. C measures actual RSS.
    live_columns = 40 * working_count + previous_count + 4
    if basis_limit is not None:
        _integer(basis_limit, "basis_limit")
        if not 2 * working_count <= basis_limit < n:
            raise ValueError("Residual search basis must hold two working blocks and stay below dimension.")
        live_columns = 4 * basis_limit + 16 * working_count + previous_count + 4
    chunks = min(chunk_rows, n) * (48 * working_count + 128)
    solver = (vector * live_columns + 128 * max(3 * working_count, basis_limit or 0)**2
              + 16 * working_count * (max_iterations + 4))
    reference_workspace = 16*n*(4*working_count+2) if reference_bytes else 0
    return {"dimension": n, "vector_dtype": np.dtype(dtype).name,
            "vector_bytes": vector, "returned_state_bytes": vector * count,
            "requested_count": count, "working_count": working_count,
            "basis_limit": basis_limit,
            "live_vector_columns_estimate": live_columns, "solver_bytes": solver,
            "chunk_workspace_bytes": chunks, "local_matrix_bytes": local_matrix_bytes,
            "reference_storage_bytes": reference_bytes, "reference_action_workspace_bytes": reference_workspace,
            "global_matrix_bytes": matrix_bytes, "runtime_allowance_bytes": RUNTIME_ALLOWANCE_BYTES,
            "retained_workspace_bytes": retained_workspace_bytes,
            "estimated_peak_bytes": (solver + chunks + local_matrix_bytes + RUNTIME_ALLOWANCE_BYTES +
                                     reference_bytes + reference_workspace + retained_workspace_bytes + matrix_bytes),
            "meaning": "full-state and working-block planning proxy; not measured peak or a reservation"}


def representation_plan(operator, *, representation, memory_bytes, max_count, solver,
                        native_solver, block_padding, subspace_max_basis, max_iterations,
                        chunk_rows, tolerance):
    """Choose a full action by allocation, independently of model identities.

    Keep native work through the requested ceiling and a possible centered
    matrix. Assembly temporaries and resident CSR storage have different
    lifetimes. This is a planning upper estimate, never an RSS kill threshold.
    """
    if representation not in {'auto', 'matrix_free', 'sparse'}:
        raise ValueError('Choose auto, matrix_free or sparse Hamiltonian representation.')
    if representation == 'matrix_free':
        return {'requested': representation, 'selected': representation,
                'memory_bytes': memory_bytes, 'reason': 'explicit_representation'}
    n = operator.shape[0]
    limit = n//5-block_padding
    if solver == 'adaptive':
        limit = min(limit, n//10)
    if native_solver == 'primme':
        limit = min(n-3, subspace_max_basis-2, n//2, n-block_padding)
    elif native_solver == 'arpack':
        limit = min(n-3, subspace_max_basis-2)
    if native_solver == 'arpack' and operator.dtype.kind != 'f':
        raise dense_reference.ReferenceUnavailable('ARPACK requires a proved real symmetric Hamiltonian; no complex Arnoldi substitution is selected.')
    count = min(max_count, limit)
    if count < 1:
        raise dense_reference.ReferenceUnavailable('The iterative native block requires a larger physical dimension.')
    working = iterative_working_count(count, block_padding=block_padding, solver=solver)
    if native_solver == 'arpack':
        working = min(working, n)  # Conservative storage proxy, not an auxiliary orthonormal block.
    args = dict(previous_count=count, working_count=working, chunk_rows=chunk_rows,
                local_matrix_bytes=operator.local_matrix_bytes, max_iterations=2*max_iterations,
                dtype=operator.dtype)
    workspace = iterative_storage_estimate(operator.model, count, **args)['estimated_peak_bytes']
    basis = min(subspace_max_basis, n-1)
    if solver == 'adaptive' and 2*working <= basis:
        workspace = max(workspace, iterative_storage_estimate(operator.model, count,
            **args, basis_limit=basis)['estimated_peak_bytes'])
    # A clipped final expansion can follow any previous width < count;
    # earlier widths grow by at least two. Bound each earlier native buffer
    # shape once, as the runtime's native_workspaces accounting does.
    previous_native = 0
    if native_solver in {'primme', 'arpack'}:
        width = count-1
        while width:
            earlier_working = iterative_working_count(width, block_padding=block_padding, solver=solver)
            if native_solver == 'arpack':
                earlier_working = min(earlier_working, n)
            earlier = iterative_storage_estimate(operator.model, width,
                **{**args, 'previous_count': width, 'working_count': earlier_working})
            previous_native += earlier['solver_bytes']+earlier['chunk_workspace_bytes']
            width //= 2
    assembly = operator.sparse_storage_estimate()
    resident = assembly['matrix_bytes_upper_bound']
    peak = max(workspace+resident, assembly['estimated_peak_bytes'])
    centered_assembly, centered = None, None
    if np.finfo(np.float64).eps*abs(operator.energy_origin()) > tolerance/20:
        # Use the actual exact centered tensor sum: its pre-cancellation COO
        # transitions can exceed the parent even when the final CSR is small.
        centered, _ = operator.centered()
        centered_assembly = centered.sparse_storage_estimate()
        resident += centered_assembly['matrix_bytes_upper_bound']+centered.local_matrix_bytes
        peak = max(workspace+resident, centered_assembly['estimated_peak_bytes']+
                   assembly['matrix_bytes_upper_bound']+operator.local_matrix_bytes)
    # Released COO/CSR-conversion arrays need not immediately leave the
    # process allocator. Retaining this bounded assembly workspace avoids
    # treating logical deallocation as proof of an RSS decrease.
    assembly_retained = 0
    for action, record in ((operator, assembly), (centered, centered_assembly)):
        if record is not None:
            assembly_retained += max(0, record['estimated_peak_bytes']-RUNTIME_ALLOWANCE_BYTES-
                                     action.local_matrix_bytes-record['matrix_bytes_upper_bound'])
    peak = max(peak, workspace+resident+assembly_retained+previous_native)
    selected = ('sparse' if peak <= memory_bytes else 'matrix_free') if representation == 'auto' else representation
    return {'requested': representation, 'selected': selected, 'sparse_assembly': assembly,
            'centered_assembly': centered_assembly,
            'sparse_peak_upper_estimate': peak, 'sparse_resident_upper_estimate': resident,
            'native_workspace_upper_estimate': workspace, 'workspace_count': count,
            'prior_native_workspace_upper_estimate': previous_native,
            'assembly_allocator_reserve_bytes': assembly_retained,
            'memory_bytes': memory_bytes,
            'reason': 'explicit_representation' if representation != 'auto' else
                      'sparse_assembly_and_native_workspace_fit' if selected == 'sparse' else
                      'sparse_upper_estimate_exceeds_allocation'}


def _finite_diagnostic(values):
    if isinstance(values, list):
        return [_finite_diagnostic(value) for value in values]
    return values if math.isfinite(values) else None


def _history_diagnostic(history):
    return [{"real": _finite_diagnostic(np.asarray(row).real.tolist()),
             "imaginary": _finite_diagnostic(np.asarray(row).imag.tolist())} for row in history]


def _iterative_frame(operator, count, *, seed, tolerance, max_iterations, observer, working_count=None,
                       reference=None, subspace_tolerance=1e-5, exterior_levels=2,
                       kernel="lobpcg", basis_limit=None, initial_state=None, working_state=None,
                       explore_enlargement=False, preconditioner_shift=None, reference_preconditioner=None,
                       absolute_residual_target=None, native_max_matvecs=None, use_preconditioner=True):
    # scientific-ref:SciPy_low_energy_algorithms@1.18.0
    # Guard 5*k <= n before invoking SciPy: this route never uses its fallback.
    working_count = count if working_count is None else working_count
    if kernel == "lobpcg" and 5 * working_count > operator.shape[0]:
        raise dense_reference.ReferenceUnavailable("Matrix-free LOBPCG requires 5 * working_count <= dimension.")
    started = time.monotonic()
    action = 'sparse' if getattr(operator, 'matrix_storage_bytes', 0) or getattr(operator, 'sector', None) else 'matrix_free'
    _observe(observer, "eigensolve_start", dimension=operator.shape[0], requested=count, seed=seed,
             working_count=working_count, representation=action, kernel=kernel)
    attempt = {"requested_count": count, "working_count": working_count,
               "seed": seed, "max_iterations": max_iterations,
               "method": {"lobpcg": "scipy.sparse.linalg.lobpcg_"+action+"_block",
                          "arpack": "scipy.sparse.linalg.eigsh_real_symmetric",
                          "primme": "primme.eigsh_requested_count", "block_ritz": "block_residual_rayleigh_ritz"}[kernel],
               "basis_limit": basis_limit}
    if absolute_residual_target is not None:
        _positive(absolute_residual_target, "absolute_residual_target")
        attempt["absolute_residual_target"] = absolute_residual_target
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            if initial_state is None:
                require_double_dtype(operator.dtype, "Eigensolver Hamiltonian")
                rng = np.random.default_rng(seed)
                initial_columns = 1 if kernel == 'arpack' else count if kernel == 'primme' else working_count
                initial = rng.standard_normal((operator.shape[0], initial_columns), dtype=np.float64)
                if operator.dtype.kind == "c":
                    initial = initial + 1j * rng.standard_normal(initial.shape)
                initial, _ = np.linalg.qr(initial, mode="reduced")
            else:
                # In-memory continuation of the declared candidate block.
                # It supplies no accepted states or independent-start evidence.
                initial = double_array(initial_state, "Continuation working block")
                valid_shape = (initial.ndim == 2 and initial.shape[0] == operator.shape[0]
                               and 1 <= initial.shape[1] <= count) if kernel == "primme" else (
                                   initial.shape == (operator.shape[0], working_count))
                if not valid_shape or not np.all(np.isfinite(initial)):
                    raise dense_reference.NumericalQualityFailed("Invalid continuation working block.")
                attempt["initial_state_scope"] = "previous_native_candidates; no independent-start credit"
                attempt["initial_state_count"] = initial.shape[1]
            preconditioner = reference_preconditioner if use_preconditioner and kernel != 'arpack' else None
            if preconditioner is not None:
                attempt["preconditioner"] = preconditioner.statistics()
            elif use_preconditioner and kernel != 'arpack' and preconditioner_shift is not None:
                diagonal = operator.diagonal()
                denominators = diagonal-preconditioner_shift
                smallest = float(np.min(denominators))
                floor = 64*np.finfo(float).eps*max(float(np.max(np.abs(diagonal))),
                                                 abs(preconditioner_shift), np.finfo(float).tiny)
                if np.all(np.isfinite(denominators)) and smallest > floor:
                    scaling = smallest/denominators
                    preconditioner = LinearOperator(operator.shape, dtype=np.float64,
                        matvec=lambda v: scaling*v.reshape(-1),
                        matmat=lambda v: scaling[:, None]*v)
                    attempt["preconditioner"] = {"method": "positive_shifted_diagonal",
                        "shift": preconditioner_shift, "diagonal_minimum": float(np.min(diagonal)),
                        "minimum_scale": float(np.min(scaling)), "maximum_scale": 1.,
                        "scope": "positive iterative scaling; shift is not a spectral lower bound"}
            # Native absolute stopping criteria otherwise accept arbitrary
            # directions when the entire Hamiltonian is smaller than tol.
            # Change energy units only; every physical pair is checked below
            # with the original action. Zero H needs no division.
            native_operator, native_shift = operator, 0.
            origin = operator.energy_origin()
            # Center when rounding the scalar origin is already material to
            # the requested native residual. Exact local subtraction avoids
            # computing two large, nearly equal action vectors.
            if np.finfo(np.float64).eps*abs(origin) > tolerance/20:
                centered, shift = operator.centered()
                # A large bandwidth is not a large scalar origin. Subtracting
                # a comparable trace can instead lose accuracy when restoring
                # eigenvalues near zero, without improving the action scale.
                if abs(shift) > centered.norm_bound:
                    native_operator, native_shift = centered, shift
                    attempt["native_energy_shift"] = native_shift
            centered_operator = native_operator
            native_scale = min(1., centered_operator.norm_bound) if centered_operator.norm_bound > 0 else 1.
            if native_scale != 1. or native_shift != 0.:
                def normalized_action(vectors):
                    return (centered_operator @ vectors) / native_scale
                native_operator = LinearOperator(operator.shape, dtype=operator.dtype,
                    matvec=normalized_action, matmat=normalized_action)
                native_operator.physical_energy_scale = native_scale
                native_operator.physical_energy_shift = native_shift
                attempt["native_energy_scale"] = native_scale
            native_target = min(tolerance/20,
                absolute_residual_target/native_scale if absolute_residual_target is not None else tolerance/20)
            def native_observer(event):
                if observer is None:
                    return
                physical = dict(event)
                if native_scale != 1. or native_shift != 0.:
                    physical["native_energy_scale"] = native_scale
                    physical["native_energy_shift"] = native_shift
                    for key in ("candidate_energy", "candidate_residual_norm", "absolute_residual_target"):
                        if key in physical:
                            physical[key] *= native_scale
                            if key == "candidate_energy":
                                physical[key] += native_shift
                observer(physical)
            if kernel == "arpack":
                from autotqft.realization import arpack_solver
                energies, states, native = arpack_solver.solve(native_operator, initial, count,
                    basis_limit=basis_limit, max_iterations=max_iterations, seed=seed, observer=native_observer)
                attempt['native'] = native
                history = []  # The native interface exposes no paired Ritz residual history.
            elif kernel == "lobpcg":
                energies, states, history = lobpcg(native_operator, initial, largest=False,
                    tol=native_target,
                    maxiter=max_iterations, retResidualNormsHistory=True, M=preconditioner)
            elif kernel == "primme":
                from autotqft.realization import primme_solver
                energies, states, native = primme_solver.solve(native_operator, initial, count,
                    absolute_tolerance=native_target,
                    max_matvecs=native_max_matvecs, basis_limit=basis_limit,
                    preconditioner=preconditioner, observer=native_observer)
                history = [native["rnorms"]]
                if native_scale != 1. or native_shift != 0.:
                    native["physical_energy_scale"] = native_scale
                    native["physical_energy_shift"] = native_shift
                attempt["native"] = native
                # Iteration budgets of different libraries have different units.
                attempt.pop("max_iterations")
            else:
                from autotqft.realization import block_ritz
                energies, states, records = block_ritz.solve(native_operator, initial, wanted=count,
                    basis_limit=basis_limit, max_iterations=max_iterations,
                    tolerance=min(tolerance/2, absolute_residual_target/(native_scale+centered_operator.norm_bound)
                                  if absolute_residual_target is not None else tolerance/2),
                    observer=native_observer, preconditioner=preconditioner)
                history = [row["residuals"] for row in records]
                if native_scale != 1. or native_shift != 0.:
                    for row in records:
                        row["physical_energy_scale"] = native_scale
                        row["physical_energy_shift"] = native_shift
                attempt["subspace_history"] = records
            energies, states = np.asarray(energies), np.asarray(states)
            require_double_dtype(energies.dtype, "Native eigenvalues", real=True)
            require_double_dtype(states.dtype, "Native eigenvectors", real=operator.dtype.kind == "f")
            if native_scale != 1.:
                energies = energies * native_scale
                history = [np.asarray(row)*native_scale for row in history]
            if native_shift != 0.:
                energies = energies + native_shift
            attempt["returned_count"] = len(energies) if energies.ndim == 1 else 0
            attempt["returned_working_count"] = attempt["returned_count"]
            valid_count = (energies.ndim == 1 and 0 <= len(energies) <= count) if kernel in {"primme", "arpack"} else (
                energies.shape == (working_count,))
            if (not valid_count or states.shape != (operator.shape[0], len(energies))
                    or np.iscomplexobj(energies) or not np.all(np.isfinite(energies))
                    or not np.all(np.isfinite(states))):
                raise dense_reference.NumericalQualityFailed("Eigensolver returned an invalid working block.")
            order = np.argsort(energies, kind="stable")
            energies, states = energies[order], states[:, order]
            if working_state is not None and len(energies):
                working_state["states"] = states
                working_state["energies"] = energies
            if kernel not in {"primme", "arpack"} and working_count > count:
                residuals = np.linalg.norm(operator @ states - states * energies, axis=0)
                attempt.update(working_energies=energies.tolist(),
                               working_residuals=_finite_diagnostic(residuals.tolist()),
                               auxiliary_scope="iterative workspace only; not accepted states or index coverage")
                # This prefix is prescribed before the solve. Never remove a
                # failed requested column or fill its place from auxiliary ones.
                energies, states = energies[:count].copy(), states[:, :count].copy()
            # Preserve the qualified real/complex double result. Archive
            # compatibility must not force a real eigensolve into complex work.
            if reference is not None and len(reference.energies):
                # Prefixes belong to an already accepted frame, fixed before
                # this solve. A failed larger block can compare those prefixes
                # without contributing any accepted state or exterior column.
                comparison = compare_frames(reference.energies, reference.states, energies, states,
                    range(1, len(reference.energies) + 1), tolerance=tolerance,
                    subspace_tolerance=subspace_tolerance, exterior_levels=exterior_levels,
                    explore_enlargement=explore_enlargement)
                norms, residuals, relative, defect = _pair_metrics(operator, energies, states)
                errors = np.sqrt(np.diag(np.cumsum(np.cumsum(np.abs(defect)**2, axis=0), axis=1)))
                pair_checks = [bool(np.all(norms[:q] > 0) and np.all(np.isfinite(relative[:q]))
                                    and np.max(relative[:q]) <= tolerance and errors[q-1] <= tolerance and errors[q-1] < 1)
                               for q in range(1, len(energies) + 1)]
                for row in comparison["prefixes"] + comparison.get("enlarged_prefixes", []):
                    q = row["q"]
                    row["returned_pair_checks"] = bool(q <= len(pair_checks) and pair_checks[q-1])
                    row["passed"] &= row["returned_pair_checks"]
                    end = q + row["exterior_energy_count"]
                    if row["exterior_energy_count"] and not pair_checks[end-1]:
                        row["exterior_spectrum_agrees"] = False
                comparison.update(reference_count=len(reference.energies), requested_count=count,
                                  working_count=working_count, seed=seed,
                                  scope="retained-prefix comparison only; no new accepted states")
                attempt["retained_prefix_comparison"] = comparison
            quality = validate_pairs(operator, energies, states, tolerance=tolerance)
            attempt.update(status="passed_returned_pair_checks", returned_count=len(energies), energies=energies.tolist(),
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
            energies, states = np.empty(0, dtype=np.float64), np.empty((operator.shape[0], 0), dtype=operator.dtype)
            quality = {"status": "failed_returned_pair_checks", "coverage": "unresolved",
                       "ordered_energy_error_estimate": None, "tolerance": tolerance,
                       "returned_count": 0, "reason": str(exc)}
            _observe(observer, "eigensolve_quality_failure", requested=count, seed=seed, reason=str(exc))
    attempt.update(warnings=[str(w.message) for w in caught], solve_seconds=time.monotonic() - started)
    _observe(observer, "eigensolve_return", requested=count, working_count=working_count,
             returned_count=quality["returned_count"], seed=seed, status=quality["status"],
             elapsed_seconds=attempt["solve_seconds"])
    return energies, states, quality, attempt


def observed_prefixes(energies, quality, conversion, ratio_limit, *, residual_scope="returned_window"):
    """Describe every returned prefix; margins do not identify missing indices."""
    # These margins describe the returned frame only: residuals do not bound
    # errors against the true ordered spectrum, including its multiplicities.
    if residual_scope not in {"returned_window", "prefix_and_first_exterior"}:
        raise ValueError("Unknown returned-frame residual scope.")
    rows = []
    for q in range(1, len(energies) + 1):
        residuals = (quality["residuals"][:q+1] if residual_scope == "prefix_and_first_exterior"
                     else quality["residuals"])
        radius = max(residuals, default=0) + conversion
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
                   tolerance, subspace_tolerance, exterior_levels=2, explore_enlargement=False):
    """Empirical energy/subspace agreement; does not establish omitted indices."""
    energies = double_array(energies, "Reference energies", real=True)
    other_energies = double_array(other_energies, "Compared energies", real=True)
    states = double_array(states, "Reference states")
    other_states = double_array(other_states, "Compared states")
    count = min(len(energies), len(other_energies))
    differences = np.abs(energies[:count] - other_energies[:count])
    allowance = tolerance * (1 + np.maximum(np.abs(energies[:count]), np.abs(other_energies[:count])))
    spectrum_agrees = bool(count and np.all(differences <= allowance))
    rows = []
    for q in candidates:
        available = q <= count
        prefix_agrees = bool(available and np.all(differences[:q] <= allowance[:q]))
        exterior_count = min(exterior_levels, max(0, count - q))
        exterior_agrees = (bool(np.all(differences[q:q+exterior_count] <= allowance[q:q+exterior_count]))
                          if exterior_count else None)
        leakage = None
        if available:
            a, b = states[:, :q], other_states[:, :q]
            overlap = a.conj().T @ b
            # No N-by-N projector; compare whole subspaces, not individual
            # vectors whose bases can rotate inside a degenerate manifold.
            leakage = float(max(np.linalg.norm(b - a @ overlap, "fro"),
                                np.linalg.norm(a - b @ overlap.conj().T, "fro")))
        rows.append({"q": q, "available": available, "subspace_leakage_frobenius": leakage,
                     "spectrum_agrees": prefix_agrees,
                     "exterior_energy_count": exterior_count,
                     "exterior_spectrum_agrees": exterior_agrees,
                     "passed": bool(available and prefix_agrees and leakage <= subspace_tolerance)})
    result = {"compared_energy_count": count, "spectrum_agrees": spectrum_agrees,
            "maximum_energy_difference": float(np.max(differences)) if count else None,
            "subspace_tolerance": subspace_tolerance, "prefixes": rows,
            "meaning": "stability under this start/block change; no lowest-index or multiplicity certificate"}
    if explore_enlargement and len(other_energies) > len(energies):
        # Compare inclusion, not equality, when the old boundary cut a cluster.
        # Incremental projections need one N-by-old_count buffer, never N-by-N.
        old_count = len(energies)
        overlap = other_states.conj().T @ states
        remainder = states - other_states[:, :old_count] @ overlap[:old_count]
        enlarged = []
        for q in range(old_count+1, len(other_energies)+1):
            remainder -= other_states[:, q-1:q] @ overlap[q-1:q]
            leakage = float(np.linalg.norm(remainder, "fro"))
            enlarged.append({"q": q, "available": True, "retained_count": old_count,
                "relation": "retained_subspace_inclusion", "subspace_leakage_frobenius": leakage,
                "spectrum_agrees": spectrum_agrees, "exterior_energy_count": 0,
                "exterior_spectrum_agrees": None,
                "passed": bool(spectrum_agrees and leakage <= subspace_tolerance)})
        result["enlarged_prefixes"] = enlarged
    return result


def _record_stability(result, comparisons, expanded, *, independent_starts, exterior_levels, ratio_limit,
                      candidate_rule="splitting_gap_ratio"):
    """Keep each prefix's evidence separate from the requested whole window."""
    rows = observed_prefixes(result.energies, result.quality, result.matrix.conversion_error, ratio_limit,
                             residual_scope="prefix_and_first_exterior")
    if candidate_rule == "all_resolved_boundaries":
        cuts, _ = spectral_window.boundaries(result.energies.tolist(), result.quality["residuals"],
                                             result.matrix.conversion_error)
        for i, row in enumerate(rows):
            row["ratio_candidate"] = row["diagnostic_candidate"]
            row["diagnostic_candidate"] = i < len(cuts) and cuts[i]["resolved_in_returned_frame"]
    for row in rows:
        q = row["q"]
        starts = [next((r for r in check["prefixes"] if r["q"] == q), {}) for check in comparisons]
        expansion = next((r for r in expanded["prefixes"] if r["q"] == q), {}) if expanded else {}
        if not expansion and expanded and candidate_rule == "all_resolved_boundaries":
            expansion = next((r for r in expanded.get("enlarged_prefixes", []) if r["q"] == q), {})
        starts_pass = len(starts) == independent_starts - 1 and all(r.get("passed", False) for r in starts)
        expanded_pass = expansion.get("passed", False)
        exterior_count = min(exterior_levels, len(result.energies) - q)
        exterior_starts = (len(starts) == independent_starts - 1 and
                           all(r.get("exterior_energy_count", 0) == exterior_levels and
                               r.get("exterior_spectrum_agrees") is True for r in starts))
        expanded_exterior = expansion.get("exterior_spectrum_agrees")
        eligible = bool(row["diagnostic_candidate"] and starts_pass and expanded_pass and
                        exterior_count == exterior_levels and exterior_starts and expanded_exterior is not False)
        separated = spectral_window.prefix_separated(result.energies, result.quality["residuals"],
                                                      result.matrix.conversion_error, q)
        if candidate_rule == "all_resolved_boundaries":
            eligible &= separated
        row["evidence"] = {
            "returned_pair_status": "passed_returned_pair_checks",
            "independent_start_status": "passed" if starts_pass else "unresolved",
            "expanded_block_status": ("passed" if expanded_pass else "unresolved" if expansion.get("available")
                                      else "unavailable"),
            "expanded_block_relation": expansion.get("relation", "equal_dimension_subspaces"),
            "subspace_status": "empirically_stable" if starts_pass and expanded_pass else "unresolved",
            "exterior_levels_observed": exterior_count, "exterior_levels_required": exterior_levels,
            "exterior_status": ("missing_exterior_level" if row["returned_exterior_gap"] is None else
                                "observed_candidate_gap" if row["diagnostic_candidate"] else "unresolved_isolation"),
            "exterior_start_status": "passed" if exterior_starts else "unresolved",
            "exterior_expansion_status": ("unavailable" if expanded_exterior is None else
                                          "passed" if expanded_exterior else "unresolved"),
            "empirical_candidate": eligible, "lowest_index_coverage": "unresolved"}
        if candidate_rule == "all_resolved_boundaries":
            row["evidence"]["prefix_residual_separation_passed"] = bool(separated)
    candidates = [r["q"] for r in rows if r["diagnostic_candidate"]]
    qualified = [r["q"] for r in rows if r["evidence"]["empirical_candidate"]]
    stable = [r["q"] for r in rows if r["evidence"]["subspace_status"] == "empirically_stable"]
    passed = bool(candidates and candidates == qualified)
    result.quality["stability"] = {
        "status": "passed" if passed else "unresolved", "comparison_scope": "per_prefix",
        "residual_scope": "prefix_and_first_exterior", "ratio_limit": ratio_limit,
        "candidate_rule": candidate_rule,
        "method": "independent_starts_and_expanded_block",
        "independent_starts": independent_starts, "start_comparisons": comparisons,
        "expanded_block_comparison": expanded, "observed_prefixes": rows,
        "stable_prefixes": stable, "stable_candidates": [q for q in candidates if q in stable],
        "candidates_with_exterior_levels": [q for q in candidates if q + exterior_levels <= len(rows)],
        "meaning": "per-prefix empirical evidence; omitted lowest indices and multiplicities remain unresolved"}
    result.quality["coefficient_conversion_operator_norm_error_estimate"] = result.matrix.conversion_error
    result.window["diagnostic_candidates"] = qualified
    return passed, candidates


def empirical_prefixes(summary, *, ratio_limit):
    """Project the original producer's evidence without upgrading old archives."""
    quality = summary["quality"]
    if quality["status"] != "passed_returned_pair_checks":
        return []
    stability = quality.get("stability", {})
    rows = observed_prefixes(summary["energies"], quality,
        summary["costs"]["operator"]["conversion_operator_norm_error_estimate"], ratio_limit,
        residual_scope=stability.get("residual_scope", "returned_window"))
    legacy_ready = (summary["window"]["status"] == "empirically_stable" and stability.get("status") == "passed")
    for row in rows:
        if stability.get("comparison_scope") == "per_prefix":
            row["evidence"] = deepcopy(stability["observed_prefixes"][row["q"]-1]["evidence"])
            if stability.get("candidate_rule") == "all_resolved_boundaries":
                row["ratio_candidate"] = row["diagnostic_candidate"]
                row["diagnostic_candidate"] = stability["observed_prefixes"][row["q"]-1]["diagnostic_candidate"]
            eligible = row["evidence"]["empirical_candidate"]
        else:
            eligible = legacy_ready and row["q"] in summary["window"]["diagnostic_candidates"]
        row["empirical_eligible"] = bool(eligible and row["diagnostic_candidate"])
    return rows


def counted_frame_checks(energies, quality, conversion, intervals, *, subspace_tolerance):
    """Join independently counted intervals to a checked floating frame.

    The exact assertion is the number of physical eigenvalues below a named
    rational threshold. Residual/separation leakage is a floating estimate,
    not a rigorous interval bound. No assertion covers every returned index.
    """
    checks, conflict = [], False
    if quality["status"] == "passed_returned_pair_checks":
        e = np.asarray(energies)
        defect = quality["orthonormality_frobenius_error"]
        factor = 1/math.sqrt(1-defect) if 0 <= defect < 1 else None
        for interval in intervals:
            q = interval["count"]
            threshold = float(Fraction(*interval["threshold"]["rational"]))
            # Include conversion and pair residuals in the interval assignment.
            margin = (np.asarray(quality["residuals"])*factor + conversion if factor is not None
                      else np.full(len(e), float("inf")))
            below = int(np.count_nonzero(e + margin < threshold))
            above = int(np.count_nonzero(e - margin > threshold))
            ambiguous = len(e) - below - above
            mismatch = bool(not ambiguous and (below > q or (above and below < q)))
            conflict |= mismatch
            check = {"count": q, "threshold": interval["threshold"],
                     "returned_below": below, "returned_above": above, "ambiguous": ambiguous,
                     "status": "count_conflict" if mismatch else "unresolved",
                     "leakage_frobenius_estimate": None, "subspace_tolerance": subspace_tolerance,
                     "span_orthonormalization_factor": factor,
                     "meaning": "exact interval count plus floating residual/separation estimate"}
            if not mismatch and not ambiguous and below == q:
                separation = float(Fraction(*interval["outside_lower_bound"]["rational"])) - e[q-1] - conversion
                check["exterior_separation_lower_estimate"] = float(separation)
                if separation > 0:
                    leakage = float(np.linalg.norm(np.asarray(quality["residuals"][:q]) +
                        conversion*math.sqrt(1+defect)) * factor / separation)
                    check["leakage_frobenius_estimate"] = leakage
                    if leakage <= subspace_tolerance:
                        check["status"] = "counted_subspace_numerically_checked"
            elif factor is not None and not mismatch and below < q and not above:
                check["status"] = "returned_window_ends_inside_counted_interval"
            checks.append(check)
    return checks, conflict


def _record_counts(result, counts, *, subspace_tolerance):
    evidence = deepcopy(counts)
    checks, conflict = counted_frame_checks(result.energies, result.quality,
        result.matrix.conversion_error, counts["intervals"], subspace_tolerance=subspace_tolerance)
    evidence.update(frame_checks=checks, frame_conflict=conflict)
    result.quality["interval_count_evidence"] = evidence
    rows = result.quality.get("stability", {}).get("observed_prefixes", [])
    counted_stop = result.costs.get("solver") == "adaptive"
    if counted_stop and rows:
        result.quality["stability"]["counted_interval_stop_rule"] = "count_and_independent_start"
    by_q = {row["count"]: row for row in checks}
    for row in rows:
        e = row["evidence"]
        e["interval_count_status"] = by_q.get(row["q"], {}).get("status", "unresolved")
        e["count_conflict"] = conflict
        # A complete independent count and a checked subspace already control
        # missing directions at this boundary. Expansion remains separate
        # evidence; it is unnecessary for this specifically counted prefix.
        if counted_stop and not conflict:
            e["empirical_candidate"] |= bool(row["diagnostic_candidate"] and
                e["interval_count_status"] == "counted_subspace_numerically_checked" and
                e["independent_start_status"] == "passed" and e["exterior_start_status"] == "passed" and
                e["exterior_levels_observed"] == e["exterior_levels_required"] and
                e.get("prefix_residual_separation_passed", False))
            if row["q"] in by_q and e["interval_count_status"] != "counted_subspace_numerically_checked":
                e["empirical_candidate"] = False
        if conflict:
            e["empirical_candidate"] = False
    if conflict:
        result.window["diagnostic_candidates"] = []
        result.quality["stability"]["status"] = "unresolved"
    return conflict


def solve_iterative(document, *, initial_count, max_count, memory_bytes, tolerance=1e-8,
                      max_iterations=200, seed=0, exterior_levels=2, ratio_limit=0.1,
                      independent_starts=2, subspace_tolerance=1e-5, chunk_rows=65536,
                      minimum_count=None, block_padding=0, count_max_sectors=0,
                      solver="lobpcg", subspace_max_basis=128, native_solver="lobpcg",
                      native_max_matvecs=None, preconditioner="auto", observer=None, sector=None,
                      representation="matrix_free"):
    """Adaptive ED with shared native solvers and sparse/tensor actions.

    Every round uses independent full random blocks. Diagnostic candidates need
    agreement across starts and the requested exterior levels. An independent
    exact interval count with a checked subspace can replace expansion for that
    specific boundary. Coverage of other lowest indices remains unresolved.
    Representation selection changes neither the physical Hilbert space nor
    the requested pairs. There is no hidden sector or target multiplicity.
    Failed solves may expand the block within the same explicit allocation;
    their states are never accepted. ``minimum_count`` optionally requires a
    larger observed window before stopping at a stable smaller candidate. It
    is a study request, not an inferred multiplicity or a coverage certificate.
    ``block_padding`` adds declared auxiliary working columns at every round.
    Only the prescribed first ``count`` ordered columns are returned and all
    must pass quality checks. Auxiliary diagnostics never count as accepted
    states, exterior evidence or an independent spectral guard.
    ``solver="adaptive"`` checks the first native block after at most 40
    iterations, then tries a short native continuation and bounded
    block residual expansion, when pair or counted-subspace accuracy is unmet.
    The total allocation per start is at most twice
    ``max_iterations``; continuation uses at most min(8, max_iterations//5)
    iterations from the second allocation. The residual search uses at most
    ``subspace_max_basis`` vectors. Only starts
    needed at the observation floor are compared. An enlarged solve must
    reproduce the whole observed window, extending through an unresolved
    boundary cluster. Independent Gaussian polynomial probes challenge missing
    directions in the complementary space before an empirical stop; their
    degree allocation is twice max_iterations. This does not choose a unique
    manifold or certify a floating-point missing-state probability. A nonzero
    ``count_max_sectors`` enables exact commuting-Pauli interval counts and
    separate numerical subspace joins; zero disables that exact counter.

    ``native_solver="primme"`` is an optional adaptive-policy implementation:
    it requests exactly ``count`` eigenpairs, with an internal basis bounded
    by ``subspace_max_basis``. Its per-start Hamiltonian-column allocation is
    ``native_max_matvecs`` or, by default, ``2*max_iterations*working_count``.
    At most one continuation can spend the remaining allocation; native block
    iterations can cross this stopping limit and their actual cost is retained.
    There is no custom-kernel fallback. Checked partial returns retain their actual
    count and cannot complete the requested window. ``preconditioner="none"``
    disables iterative preconditioning without disabling independent counts.

    ``native_solver="arpack"`` requests standard real-symmetric ``eigsh``
    candidates with machine-precision native stopping and a seeded native RNG.
    Each start uses at most ``max_iterations`` Arnoldi updates; a preconditioner
    and a custom recovery kernel are not used. Physical precision and coverage
    remain the same common checks. Complex Hermitian actions are refused.
    """
    for name, value in (("initial_count", initial_count), ("max_count", max_count),
                        ("memory_bytes", memory_bytes), ("max_iterations", max_iterations),
                        ("exterior_levels", exterior_levels), ("chunk_rows", chunk_rows)):
        _integer(value, name)
    _integer(independent_starts, "independent_starts", 2)
    _integer(block_padding, "block_padding", 0)
    _integer(count_max_sectors, "count_max_sectors", 0)
    _integer(subspace_max_basis, "subspace_max_basis", 2)
    if solver not in {"lobpcg", "adaptive"}:
        raise ValueError("Unknown matrix-free block solver policy.")
    if native_solver not in {"lobpcg", "primme", "arpack"} or preconditioner not in {"auto", "none"}:
        raise ValueError("Unknown native eigensolver or preconditioner policy.")
    if representation not in {'matrix_free', 'sparse', 'auto'}:
        raise ValueError('Unknown Hamiltonian representation.')
    if native_solver in {"primme", "arpack"} and solver != "adaptive":
        raise ValueError("Requested-count native options require the adaptive policy.")
    if native_max_matvecs is not None:
        _integer(native_max_matvecs, "native_max_matvecs")
        if native_solver != "primme":
            raise ValueError("native_max_matvecs is a PRIMME allocation, not a LOBPCG iteration limit.")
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
    run_started = time.monotonic()
    document = prepare_numerical_input(document)
    model = interpret(document)
    operator, compilation_seconds = None, 0.
    dimension = model.dimension
    if sector is not None:
        from autotqft.realization import conserved_sectors
        started = time.monotonic()
        parent = compile_hamiltonian(document, memory_bytes=memory_bytes, chunk_rows=chunk_rows, observer=observer)
        operator = conserved_sectors.prepare(parent, sector, memory_bytes=memory_bytes)
        dimension = operator.shape[0]
        compilation_seconds = time.monotonic()-started
    def working_size(requested):
        allocated = iterative_working_count(requested, block_padding=block_padding, solver=solver)
        return min(allocated, dimension) if native_solver == 'arpack' and dimension is not None else allocated

    native_workspaces = {}
    representation_choice = None

    def window_estimate(requested, **options):
        # Requested-count native calls fit the workspace allowance, but
        # a sequence of different widths can retain freed native buffers in
        # the allocator. Keep each earlier allocation shape once instead of
        # treating those consecutive native calls as a single cold process.
        retained = sum(value for width, value in native_workspaces.items() if width != requested)
        if getattr(operator, 'matrix_storage_bytes', 0):
            retained += representation_choice['assembly_allocator_reserve_bytes']
        options.setdefault('matrix_bytes', (representation_choice or {}).get('sparse_resident_upper_estimate', 0)
                           if getattr(operator, 'matrix_storage_bytes', 0) else 0)
        return iterative_storage_estimate(model, requested, dimension=dimension, retained_workspace_bytes=retained, **options)

    # A valid physical window may need an unsupported auxiliary block. Keep
    # that method refusal distinct from invalid input before estimating storage.
    if dimension is not None:
        if max_count > dimension:
            raise ValueError("Requested window exceeds the complete finite dimension.")
        if native_solver == "lobpcg" and 5 * working_size(initial_count) > dimension:
            raise dense_reference.ReferenceUnavailable("Requested initial block requires SciPy's dense fallback.")
        if native_solver == 'arpack':
            from autotqft.realization import arpack_solver
            try:
                arpack_solver.runtime()
                arpack_solver.basis_size(dimension, initial_count, subspace_max_basis)
            except ValueError as exc:
                raise dense_reference.ReferenceUnavailable(str(exc)) from exc
        if native_solver == "primme":
            from autotqft.realization import primme_solver
            if working_size(initial_count) > dimension:
                raise dense_reference.ReferenceUnavailable("Requested PRIMME working allocation exceeds the finite dimension.")
            try:
                primme_solver.runtime()
                primme_solver.basis_size(dimension, initial_count, working_size(initial_count), subspace_max_basis)
            except ValueError as exc:
                raise dense_reference.ReferenceUnavailable(str(exc)) from exc
    started = run_started
    if operator is None:
        compile_started = time.monotonic()
        operator = compile_hamiltonian(document, memory_bytes=memory_bytes, chunk_rows=chunk_rows, observer=observer)
        compilation_seconds = time.monotonic() - compile_started
    # Local compilation proves the action dtype without allocating state
    # blocks or a global matrix. Charge the actual real/complex arithmetic
    # before the first large allocation, as the public preflight does.
    if native_solver == 'arpack' and operator.dtype.kind != 'f':
        raise dense_reference.ReferenceUnavailable('ARPACK requires a proved real symmetric Hamiltonian; no complex Arnoldi substitution is selected.')
    estimate = window_estimate(initial_count, chunk_rows=chunk_rows,
        max_iterations=max_iterations, working_count=working_size(initial_count),
        local_matrix_bytes=operator.local_matrix_bytes, dtype=operator.dtype)
    if estimate["estimated_peak_bytes"] > memory_bytes:
        raise dense_reference.ReferenceUnavailable("Matrix-free block estimate exceeds the numerical allocation.")
    representation_started = time.monotonic()
    if sector is None:
        representation_choice = representation_plan(operator, representation=representation,
            memory_bytes=memory_bytes, max_count=max_count, solver=solver, native_solver=native_solver,
            block_padding=block_padding, subspace_max_basis=subspace_max_basis,
            max_iterations=max_iterations, chunk_rows=chunk_rows, tolerance=tolerance)
        if representation_choice['selected'] == 'sparse':
            if representation_choice['sparse_peak_upper_estimate'] > memory_bytes:
                raise dense_reference.ReferenceUnavailable('Sparse representation and native workspace exceed the allocation.')
            operator.materialize()
    else:
        representation_choice = {'requested': representation, 'selected': 'sparse_verified_sector',
            'reason': 'explicit_verified_charge_restriction'}
    representation_seconds = time.monotonic()-representation_started
    estimate = window_estimate(initial_count, chunk_rows=chunk_rows,
        max_iterations=max_iterations, working_count=working_size(initial_count),
        local_matrix_bytes=operator.local_matrix_bytes, dtype=operator.dtype)
    counts = None
    if count_max_sectors and sector is None:
        from autotqft.realization import majorana_reference
        from autotqft.realization.pauli_count import interval_counts
        counts = majorana_reference.interval_counts(document, memory_bytes=memory_bytes,
            max_sectors=count_max_sectors, requested_count=max_count, observer=observer)
        if not counts['intervals']:
            majorana_attempt = counts
            counts = interval_counts(document, memory_bytes=memory_bytes, max_sectors=count_max_sectors,
                                     requested_count=max_count, observer=observer)
            counts['majorana_reference_attempt'] = majorana_attempt
    reference_preconditioner, reference_bytes = None, 0
    reference_record = {"status": "not_requested", "minimum_dimension": 4096,
                        "max_block_dimension": 256, "max_sectors": 4096,
                        "iterative_application": ('not_applicable_arpack' if native_solver == 'arpack' else preconditioner),
                        "budget_fraction": "1/4", "maximum_remainder_over_smallest_reference_term": "1/16"}
    if (sector is None and solver == "adaptive" and dimension >= reference_record["minimum_dimension"]
            and ((preconditioner == "auto" and native_solver != 'arpack')
                 or (counts is not None and not counts['intervals']))):
        from autotqft.realization import pauli_reference
        reference_started = time.monotonic()
        reference_budget = min(memory_bytes//4, memory_bytes-estimate["estimated_peak_bytes"]-
                               16*dimension*(4*working_size(initial_count)+2))
        try:
            reference_preconditioner = pauli_reference.prepare(document, dtype=operator.dtype,
                memory_bytes=reference_budget, observer=observer,
                max_block_dimension=reference_record["max_block_dimension"],
                max_sectors=reference_record["max_sectors"])
            reference_bytes = reference_preconditioner.storage_bytes
            reference_record["status"] = "prepared"
        except dense_reference.ReferenceUnavailable as exc:
            reference_record.update(status="unavailable", reason=str(exc))
            _observe(observer, "reference_preconditioner_failure", dimension=dimension,
                     status="unavailable")
        except (ValueError, FloatingPointError, linalg.LinAlgError) as exc:
            reference_record.update(status="numerical_failure", reason=str(exc))
            _observe(observer, "reference_preconditioner_failure", dimension=dimension,
                     status="numerical_failure")
        reference_record.update(seconds=time.monotonic()-reference_started, memory_bytes=reference_budget)
    if counts is not None and reference_preconditioner is not None and not counts['intervals']:
        from autotqft.realization import pauli_block_counts
        block_counts = pauli_block_counts.interval_counts(reference_preconditioner,
            requested_count=max_count, max_sectors=count_max_sectors, observer=observer)
        block_counts['commuting_reference_attempt'] = counts
        counts = block_counts
    method_limit = dimension // 5 - block_padding
    if solver == "adaptive":
        method_limit = min(method_limit, dimension // 10)
    if native_solver == 'primme':
        method_limit = min(dimension - 3, subspace_max_basis - 2,
                           dimension // 2, dimension - block_padding)
    elif native_solver == 'arpack':
        method_limit = min(dimension - 3, subspace_max_basis - 2)
    limit = min(max_count, method_limit)
    counted_floor = (counts["intervals"][0]["count"] + exterior_levels
                     if solver == "adaptive" and counts is not None and counts["intervals"] else None)
    # A coarse reference may isolate a much larger band than this request can
    # recover. Keep its exact evidence, but do not let that optional allocation
    # hint suppress independent starts and complement checks for finer cuts.
    usable_count_hint = counted_floor is not None and counted_floor <= limit
    observation_floor = max(minimum_count, counted_floor) if usable_count_hint else minimum_count
    count, attempts, previous = initial_count, [], None
    complement_attempts = []
    round_index = 0
    initial_allocation = {"configured_count": initial_count, "effective_count": initial_count,
                          "reason": "configured_initial_window"}
    if counted_floor is not None and not usable_count_hint:
        initial_allocation["unused_count_hint"] = {"observation_count": counted_floor,
            "available_count": limit, "reason": "reference_band_exceeds_window_allocation"}
    if usable_count_hint:
        required = max(initial_count, min(limit, observation_floor))
        preferred = initial_count
        previous_width = initial_count
        while preferred < required:
            previous_width = preferred
            preferred = min(limit, 2*preferred)
        reserve_comparison = (counts["intervals"][0]["count"] < minimum_count and
                              preferred == limit and previous_width < limit)
        if reserve_comparison:
            # A small exact interval cannot close the broader observation.
            # Jumping directly to the ceiling would discard its last chance
            # to obtain a checked expansion reference for other prefixes.
            preferred = previous_width
        # Preserve the existing growth ladder: narrow blocks can cut a nearby
        # cluster and cost more despite having fewer requested columns. Admit
        # the broader start only when its complete workspace fits; otherwise
        # try the count floor, then retain the configured diagnostic start.
        for candidate in dict.fromkeys((preferred, required, initial_count)):
            candidate_estimate = window_estimate(candidate,
                chunk_rows=chunk_rows, local_matrix_bytes=operator.local_matrix_bytes,
                max_iterations=max_iterations, working_count=working_size(candidate),
                reference_bytes=reference_bytes, dtype=operator.dtype)
            if candidate_estimate["estimated_peak_bytes"] <= memory_bytes:
                count = candidate
                break
        initial_allocation.update(effective_count=count, counted_floor=counted_floor,
                                  preferred_count=preferred,
                                  reason=("exact_count_with_reserved_comparison_width" if reserve_comparison
                                          else "exact_lowest_interval_count_on_growth_ladder"))
        _observe(observer, "window_count_allocation", previous=initial_count, requested=count,
                 counted_count=counts["intervals"][0]["count"])

    def frame(reference, frame_seed):
        args = dict(seed=frame_seed, tolerance=tolerance, max_iterations=max_iterations, observer=observer,
                    working_count=working_size(count), reference=reference,
                    subspace_tolerance=subspace_tolerance, exterior_levels=exterior_levels,
                    explore_enlargement=solver == "adaptive", reference_preconditioner=reference_preconditioner,
                    use_preconditioner=preconditioner == "auto")
        working = {}
        counted_goal = next((row for row in counts["intervals"]
                             if row["count"] + exterior_levels <= count), None) if counts else None
        best = None

        def complete(candidate):
            nonlocal best
            if candidate[2]["status"] != "passed_returned_pair_checks":
                return False
            score = float(np.linalg.norm(candidate[2]["residuals"]))
            precision_needed = False
            precise_prefixes = set()
            if solver == "adaptive" and counted_goal is not None:
                checks, _ = counted_frame_checks(candidate[0], candidate[2], operator.conversion_error,
                    [counted_goal], subspace_tolerance=subspace_tolerance)
                check = checks[0]
                candidate[-1]["counted_subspace_precision"] = check
                if check["status"] == "counted_subspace_numerically_checked":
                    precise_prefixes.add(check["count"])
                score = check["leakage_frobenius_estimate"]
                score = float("inf") if score is None else score
                precision_needed = bool(check["status"] == "unresolved" and
                    check["returned_below"] == counted_goal["count"] and not check["ambiguous"])
                if precision_needed:
                    gap = float(Fraction(*counted_goal["gap_lower_bound"]["rational"]))
                    target = subspace_tolerance*gap/(4*np.sqrt(counted_goal["count"])) - operator.conversion_error
                    if target > 0:
                        args["absolute_residual_target"] = float(target)
            if solver == "adaptive":
                # Stopping at a fixed pair tolerance can leave a narrow
                # internal subspace inaccurate even when its containing band
                # is complete. Returned gaps may nominate tighter work; they
                # confer no index/coverage evidence. Reuse the public scalar
                # uncertainty calculation with its default indexed_count=0.
                uncertainty = spectral_window.gap_intervals(candidate[0].tolist(), candidate[2]["residuals"],
                    conversion=operator.conversion_error,
                    orthogonality=candidate[2]["orthonormality_frobenius_error"])
                defect = candidate[2]["orthonormality_frobenius_error"]
                factor = 1/math.sqrt(1-defect)
                residuals = np.asarray(candidate[2]["residuals"], dtype=np.float64)
                # An automatic tightening below machine epsilon times the
                # action norm is not a reliable general-purpose allocation.
                # This is a work heuristic, not an impossibility theorem or
                # an acceptance tolerance. Such fine subspaces stay unresolved
                # unless their actually returned vectors already qualify.
                action_scale = float(np.finfo(np.float64).eps * operator.norm_bound)
                checked_extent = 0
                if counts:
                    precision_checks, _ = counted_frame_checks(candidate[0], candidate[2],
                        operator.conversion_error, counts["intervals"], subspace_tolerance=subspace_tolerance)
                    checked_extent = max((row["count"] for row in precision_checks
                        if row["status"] == "counted_subspace_numerically_checked"), default=0)
                hints, below_action_scale, deferred = [], [], []
                for row in uncertainty[:max(0, len(candidate[0])-exterior_levels)]:
                    q = row["q"]
                    separation = row["returned_gap_interval_estimate"][0]
                    bound = float(np.linalg.norm(residuals[:q] + operator.conversion_error*math.sqrt(1+defect))*factor)
                    if separation > 0 and bound <= subspace_tolerance*separation:
                        precise_prefixes.add(q)
                    target = subspace_tolerance*separation/(4*math.sqrt(q)) - operator.conversion_error
                    if separation > 0 and bound > subspace_tolerance*separation and target > 0:
                        record = {"q": q, "returned_frame_gap_floor": separation,
                                  "absolute_residual_target": target}
                        if checked_extent and q > checked_extent:
                            # Broader states and gaps remain observable, but
                            # their spectral coverage is the next obligation.
                            # Do not exhaust precision work on an unindexed
                            # extension of an already checked counted band.
                            deferred.append(record)
                        else:
                            (hints if target >= action_scale else below_action_scale).append(record)
                if hints:
                    args["absolute_residual_target"] = min(args.get("absolute_residual_target", tolerance/20),
                                                           *(row["absolute_residual_target"] for row in hints))
                    precision_needed = True
                candidate[-1]["returned_gap_precision"] = {
                    "scope": "work nomination from the returned frame only; no coverage or accepted subspace",
                    "automatic_target_floor": action_scale,
                    "checked_counted_extent": checked_extent,
                    "deferred_beyond_counted_coverage": deferred,
                    "declined_below_action_scale": below_action_scale,
                    "refinement_candidates": hints}
                target = args.get("absolute_residual_target")
                if target is not None:
                    # A gap nominates a target for the complete requested
                    # frame. Refining its first few columns does not release
                    # that target while the other returned columns remain
                    # inaccurate, especially inside a cut degenerate cluster.
                    reached = max(candidate[2]["residuals"], default=0.) <= target
                    precision_needed |= not reached
                    candidate[-1]["returned_frame_precision_target"] = {
                        "absolute_residual_target": target, "reached": reached,
                        "scope": "work stopping criterion; no spectral coverage evidence"}
            rank = (-len(candidate[0]), score)
            lost_precision = (best[2]-precise_prefixes if best is not None and
                              len(candidate[0]) == len(best[1][0]) else set())
            # A smaller whole-frame residual must not trade away a previously
            # resolved low-energy cut. Retain one complete frame; never splice
            # columns from different solves or give continuation start credit.
            if best is None or (not lost_precision and rank < best[0]):
                best = rank, candidate, precise_prefixes
            elif lost_precision:
                candidate[-1]["retained_previous_precision_counts"] = sorted(lost_precision)
            return len(candidate[0]) == count and not precision_needed

        def retain(candidate):
            complete(candidate)
            return best[1] if best is not None else candidate

        if native_solver == 'arpack':
            from autotqft.realization import arpack_solver
            basis = arpack_solver.basis_size(dimension, count, subspace_max_basis)
            native_workspaces[count] = max(native_workspaces.get(count, 0),
                estimate['solver_bytes'] + estimate['chunk_workspace_bytes'])
            candidate = _iterative_frame(operator, count, **{**args, 'kernel': 'arpack', 'basis_limit': basis,
                'max_iterations': max_iterations, 'use_preconditioner': False})
            candidate[-1].update(estimate=estimate)
            attempts.append(candidate[-1])
            return retain(candidate)

        if native_solver == "primme":
            from autotqft.realization import primme_solver
            budget = native_max_matvecs or 2*max_iterations*working_size(count)
            basis = primme_solver.basis_size(dimension, count, working_size(count), subspace_max_basis)
            native_args = {**args, "kernel": "primme", "basis_limit": basis}
            native_workspaces[count] = max(native_workspaces.get(count, 0),
                estimate["solver_bytes"] + estimate["chunk_workspace_bytes"] +
                estimate["reference_action_workspace_bytes"])
            first = _iterative_frame(operator, count, **native_args,
                native_max_matvecs=budget, working_state=working)
            first[-1].update(estimate=estimate, native_stopping_limit_per_start=budget)
            attempts.append(first[-1])
            if complete(first):
                return best[1]
            if len(first[0]) == count and "absolute_residual_target" not in args:
                first[-1]["refinement"] = "coefficient_resolution_unavailable"
                return first
            native = first[-1].get("native")
            remaining = budget - native["numMatvecs"] if native is not None else 0
            # Refining an already complete candidate is exploratory work.
            # Allocate at most the initial solve's measured H-column cost;
            # do not spend a large unused solve allocation chasing a tiny
            # observed gap. Completing partial output or the independently
            # counted band can still use the whole remaining allocation.
            counted_precision = first[-1].get("counted_subspace_precision", {})
            if (remaining > 0 and len(first[0]) == count
                    and counted_precision.get("status") != "unresolved"):
                remaining = min(remaining, native["numMatvecs"])
                first[-1]["precision_refinement_work_limit"] = remaining
            if remaining > 0 and "states" in working:
                _observe(observer, "solver_continuation", requested=count, kernel="primme",
                         max_matvecs=remaining, initial_state_count=working["states"].shape[1])
                retry = _iterative_frame(operator, count,
                    **{**native_args, **({"absolute_residual_target": args["absolute_residual_target"]}
                                        if "absolute_residual_target" in args else {})},
                    native_max_matvecs=remaining, initial_state=working["states"])
                retry[-1].update(estimate=estimate, follows_attempt=len(attempts)-1,
                                 native_stopping_limit_per_start=budget)
                attempts.append(retry[-1])
                if complete(retry):
                    return best[1]
                return retain(retry)
            return retain(first)

        native_allocation = min(40, max_iterations) if solver == "adaptive" else max_iterations
        first = _iterative_frame(operator, count, **{**args, "max_iterations": native_allocation},
                                   working_state=working if solver == "adaptive" else None)
        first[-1]["estimate"] = estimate
        attempts.append(first[-1])
        if solver == "lobpcg":
            return first
        if complete(first):
            return best[1]
        refinement_reason = ("subspace_precision_unresolved" if best is not None
                             else "lobpcg_returned_pair_checks_failed")
        if best is not None and "absolute_residual_target" not in args:
            first[-1]["refinement"] = "coefficient_resolution_unavailable"
            return first
        refinement = min(8, max_iterations//5) if "states" in working else 0
        if refinement:
            _observe(observer, "solver_continuation", requested=count, working_count=working_size(count),
                     iteration_allocation=refinement, reason=refinement_reason)
            first = _iterative_frame(operator, count, **{**args, "max_iterations": refinement},
                                        initial_state=working.pop("states"), working_state=working,
                                        preconditioner_shift=float(working["energies"][0]))
            first[-1].update(estimate=estimate, follows_attempt=len(attempts)-1)
            attempts.append(first[-1])
            if complete(first):
                return best[1]
        if count < observation_floor and 2*count < limit:
            # A failed coarse window cannot meet this study's observation
            # requirement. Spend the next allocation on a larger full-space
            # block when another comparison width will remain. At the last
            # width before the ceiling, try recovery: skipping every coarse
            # frame can leave the first checked frame at the ceiling with no
            # valid expansion reference, even for a well-isolated ground state.
            first[-1]["fallback"] = "expand_toward_observation_floor"
            _observe(observer, "solver_expand_after_failure", requested=count,
                     observation_floor=observation_floor, reason="failed_coarse_window")
            return retain(first)
        # This is an iterative workspace cap. No physical sector or requested
        # state is removed when memory limits the auxiliary search basis.
        lower, upper = 2*working_size(count), min(subspace_max_basis, dimension-1)
        selected, fallback_estimate = None, None
        while lower <= upper:
            middle = (lower+upper)//2
            candidate = window_estimate(count,
                previous_count=len(reference.energies) if reference is not None else 0,
                chunk_rows=chunk_rows, local_matrix_bytes=operator.local_matrix_bytes,
                max_iterations=2*max_iterations, working_count=working_size(count), basis_limit=middle,
                reference_bytes=reference_bytes, dtype=operator.dtype)
            if candidate["estimated_peak_bytes"] <= memory_bytes:
                selected, fallback_estimate, lower = middle, candidate, middle+1
            else:
                upper = middle-1
        if selected is None:
            first[-1]["fallback"] = "residual_search_workspace_unavailable"
            return retain(first)
        _observe(observer, "solver_fallback", requested=count, working_count=working_size(count),
                 basis_limit=selected, reason=refinement_reason)
        remaining = 2*max_iterations-native_allocation-refinement
        # When a physical frame already needs tighter precision, reserve part
        # of this same allocation for the standard native solver. Spending
        # every remaining iteration in residual recovery can strand a nearly
        # converged degenerate block before native polishing can run.
        recovery_allocation = min(max_iterations, remaining) if "absolute_residual_target" in args else remaining
        retry = _iterative_frame(operator, count, **{**args, "max_iterations": recovery_allocation},
                                   kernel="block_ritz", basis_limit=selected,
                                   initial_state=working.pop("states", None),
                                   working_state=working,
                                   preconditioner_shift=float(working["energies"][0]) if "energies" in working else None)
        retry[-1].update(estimate=fallback_estimate, follows_attempt=len(attempts)-1,
                         subspace_max_basis=subspace_max_basis)
        attempts.append(retry[-1])
        if complete(retry):
            return best[1]
        # Pair convergence can precede convergence of a narrow internal
        # subspace. Residual recovery often stops after only a few iterations;
        # use its unspent allocation for a standard native continuation at the
        # nominated precision. The full working block remains a starting guess,
        # never a locked subspace or an independent-start comparison.
        unused = remaining-len(retry[-1].get('subspace_history', []))
        if (len(retry[0]) == count and 'absolute_residual_target' in args
                and unused > 0 and 'states' in working):
            allocation = min(max_iterations, unused)
            # Recovery has already produced every requested column. Keep the
            # requested frame plus exterior workspace for precision polishing;
            # poorly converged distant auxiliary states can otherwise dominate
            # the standard solver's whole-block convergence objective.
            polish_width = min(working_size(count), count+exterior_levels)
            _observe(observer, 'solver_continuation', requested=count,
                     working_count=polish_width, iteration_allocation=allocation,
                     reason='returned_subspace_precision_after_residual_recovery')
            polished = _iterative_frame(operator, count,
                **{**args, 'max_iterations': allocation, 'working_count': polish_width},
                initial_state=working.pop('states')[:, :polish_width].copy(),
                preconditioner_shift=float(working['energies'][0]))
            polished[-1].update(estimate=estimate, follows_attempt=len(attempts)-1,
                               precision_refinement_iteration_allocation=allocation)
            attempts.append(polished[-1])
            return retain(polished)
        return retain(retry)

    def finish(result, status, reason):
        if counts is not None and _record_counts(result, counts, subspace_tolerance=subspace_tolerance):
            status, reason = "unresolved", "independent_interval_count_conflict"
        if solver == "adaptive":
            assess_search(result, result.window.get("search_assessment", {}).get("complement_search"))
            assessment = result.window["search_assessment"]
            complement = assessment.get("complement_search")
            if (assessment["status"] == "empirically_checked" and complement is not None and
                    complement.get("method") == spectral_window.POLYNOMIAL_METHOD):
                # Reuse this exact fixed-frame probe event for all larger
                # supported boundaries. It is not another random draw or an
                # independence credit. The original probe remains retained.
                for row in reversed(result.quality.get("stability", {}).get("observed_prefixes", [])):
                    q, evidence = row["q"], row["evidence"]
                    if (q <= assessment["checked_prefix_count"] or
                            q+exterior_levels > len(result.energies) or
                            evidence["independent_start_status"] != "passed" or
                            evidence["expanded_block_status"] != "passed" or
                            evidence["exterior_start_status"] != "passed" or
                            not evidence.get("prefix_residual_separation_passed", True)):
                        continue
                    checked = spectral_window.reassess_polynomial(complement,
                        boundary_energy=float(result.energies[q-1]),
                        boundary_residual=result.quality["residuals"][q-1])
                    if checked is not None and checked["status"] == "checked_no_missing_state_observed":
                        candidate = assess_search(result, checked)
                        if candidate["status"] == "empirically_checked" and candidate["checked_prefix_count"] == q:
                            assessment, complement = candidate, checked
                            break
                result.window["search_assessment"] = assessment
            if (status == "unresolved" and assessment["status"] == "unresolved" and
                    not (complement and complement["status"] == "additional_low_direction_observed")):
                assessment = assess_search(result, at_allocation_limit=True)
                if assessment["reason"] == "allocation_limited_complement_required":
                    outcome = None
                    # Reassess a retained probe on this unchanged frame before
                    # spending another random draw. This uses its existing
                    # threshold bound, never independent-start credit.
                    if complement is not None:
                        for q in reversed(assessment["eligible_prefixes_at_limit"]):
                            checked = spectral_window.reassess_polynomial(complement,
                                boundary_energy=float(result.energies[q-1]),
                                boundary_residual=result.quality["residuals"][q-1])
                            if checked is not None and checked["status"] == "checked_no_missing_state_observed":
                                verified = assess_search(result, checked, at_allocation_limit=True)
                                if verified["status"] == "partially_checked":
                                    outcome = checked
                                    break
                    if outcome is None:
                        outcome = challenge_complement(result, assessment)
                    if outcome["status"] != "checked_no_missing_state_observed":
                        for q in reversed(assessment["eligible_prefixes_at_limit"]):
                            checked = spectral_window.reassess_polynomial(outcome,
                                boundary_energy=float(result.energies[q-1]),
                                boundary_residual=result.quality["residuals"][q-1])
                            if checked is not None and checked["status"] == "checked_no_missing_state_observed":
                                outcome = checked
                                break
                    assessment = assess_search(result, outcome, at_allocation_limit=True)
                    if assessment["status"] == "partially_checked":
                        status, reason = "partially_stable", assessment["reason"]
            rows = result.quality.get("stability", {}).get("observed_prefixes", [])
            for row in rows:
                evidence = row["evidence"]
                evidence["window_search_status"] = assessment["status"]
                # Finalization may run again if a precision-recovery growth
                # cannot obtain a new frame. Preserve the pre-precision
                # spectral claim instead of erasing it on that second pass.
                evidence["empirical_candidate"] = evidence.get(
                    "spectral_candidate", evidence["empirical_candidate"]) and (
                    (assessment["status"] in {"empirically_checked", "counted_interval_checked", "partially_checked"} and
                     row["q"] <= assessment["checked_prefix_count"]) or
                    evidence.get("interval_count_status") == "counted_subspace_numerically_checked")
                evidence["spectral_candidate"] = evidence["empirical_candidate"]
            if rows:
                result.window["subspace_precision_rule"] = "covered_gap_residual_estimate"
                result.window["subspace_tolerance"] = subspace_tolerance
                snapshot = result.summary()
                snapshot["costs"] = {**snapshot["costs"], "operator": operator.statistics()}
                precision = spectral_window.prefix_precision_checks(snapshot,
                    subspace_tolerance=subspace_tolerance)
                result.quality["prefix_precision"] = precision
                for row, check in zip(rows, precision["checks"]):
                    evidence = row["evidence"]
                    evidence["subspace_precision_status"] = check["status"]
                    evidence["empirical_candidate"] &= check["status"] == "passed"
            result.window["diagnostic_candidates"] = [r["q"] for r in rows if r["evidence"]["empirical_candidate"]]
            if (rows and any(r["evidence"]["spectral_candidate"] for r in rows) and
                    not result.window["diagnostic_candidates"]):
                status, reason = "unresolved", "subspace_precision_unresolved"
            if rows:
                result.quality["stability"]["status"] = ("passed" if result.window["diagnostic_candidates"] and
                    all(not r["diagnostic_candidate"] or r["evidence"]["empirical_candidate"] for r in rows)
                    else "unresolved")
        if native_solver in {"primme", "arpack"}:
            full_count = len(result.energies) == result.window["requested_count"]
            result.window["native_request_completion"] = "full_count" if full_count else "partial_count"
            if not full_count:
                status, reason = "unresolved", "native_requested_count_incomplete"
        result.window.update(status=status, reason=reason)
        result.costs.update(total_seconds=time.monotonic() - started, operator=operator.statistics(),
                            reference_preconditioner={**reference_record,
                                **({"evidence": reference_preconditioner.statistics()} if reference_preconditioner is not None else {})},
                            complement_searches=complement_attempts,
                            maximum_executed_estimate_bytes=max(
                                (a["estimate"]["estimated_peak_bytes"] for a in attempts + complement_attempts
                                 if "estimate" in a and a.get("status") != "resource_refused" and
                                 a.get("evidence", {}).get("termination") != "workspace_unavailable"), default=0),
                            maximum_attempt_estimate_bytes=max(
                                (a["estimate"]["estimated_peak_bytes"] for a in attempts + complement_attempts if "estimate" in a), default=0))
        return result

    def assess_search(result, complement=None, *, at_allocation_limit=False):
        stability = result.quality.get("stability", {})
        assessment = spectral_window.assess(result.energies.tolist(), result.quality,
            conversion=operator.conversion_error, minimum_count=observation_floor,
            independent_starts=independent_starts, exterior_levels=exterior_levels,
            expanded=stability.get("expanded_block_comparison"),
            comparisons=stability.get("start_comparisons", []), complement=complement, align_clusters=True,
            at_allocation_limit=at_allocation_limit, counted_minimum_count=minimum_count,
            reassess_boundaries=True)
        result.window["search_assessment"] = assessment
        return assessment

    def challenge_complement(result, assessment):
        from autotqft.realization.spectral_guard import probe, storage_estimate as probe_storage
        q = assessment["checked_prefix_count"]
        probe_estimate = probe_storage(operator, len(result.energies), reference_bytes=reference_bytes,
            retained_workspace_bytes=sum(native_workspaces.values())+
                (representation_choice.get('assembly_allocator_reserve_bytes', 0)
                 if getattr(operator, 'matrix_storage_bytes', 0) else 0))
        matrix_bytes = window_estimate(count)['global_matrix_bytes']
        probe_estimate['global_matrix_bytes'] = matrix_bytes
        probe_estimate['estimated_peak_bytes'] += matrix_bytes
        probe_seed = [seed, spectral_window.PROBE_DOMAIN,
                      round_index + (max_count+1 if assessment.get("at_allocation_limit") else 0)]
        started_probe = time.monotonic()
        outcome = probe(operator, result.states, boundary_energy=float(result.energies[q-1]),
            boundary_residual=result.quality["residuals"][q-1], conversion=operator.conversion_error,
            seed=probe_seed, max_degree=2*max_iterations, tolerance=tolerance,
            failure_probability=spectral_window.PROBE_FAILURE_BUDGET/max_count,
            observer=observer, workspace_available=probe_estimate["estimated_peak_bytes"] <= memory_bytes)
        complement_attempts.append({"role": "complement_search", "method": outcome["method"],
            "seed": probe_seed, "status": outcome["status"], "estimate": probe_estimate,
            "evidence": outcome,
            "deflated_count": len(result.energies), "returned_count": 0,
            "solve_seconds": time.monotonic()-started_probe,
            "completed_degree": outcome["history"][-1]["degree"] if outcome["history"] else 0,
            "max_degree": 2*max_iterations, "probe_count": 8,
            "scope": "spectral threshold diagnostic; no accepted state or physical sector removal"})
        return outcome

    def grow(result, reason, candidates=()):
        nonlocal round_index
        desired = max([count + 1] + [q + exterior_levels for q in candidates])
        next_count = min(limit, max(desired, 2 * count))
        result.window.update(next_count=next_count, reason=reason)
        attempts[-1]["next_count"] = next_count
        _observe(observer, "window_expand", previous=count, requested=next_count, reason=reason)
        round_index += 1
        return next_count

    while True:
        estimate = window_estimate(count,
            previous_count=len(previous.energies) if previous is not None else 0,
            chunk_rows=chunk_rows, local_matrix_bytes=operator.local_matrix_bytes, max_iterations=max_iterations,
            working_count=working_size(count), reference_bytes=reference_bytes, dtype=operator.dtype)
        if estimate["estimated_peak_bytes"] > memory_bytes:
            if previous is None:
                raise dense_reference.ReferenceUnavailable("Compiled matrix-free block exceeds the numerical allocation.")
            attempts.append({"requested_count": count, "working_count": working_size(count),
                             "status": "resource_refused", "estimate": estimate})
            previous.window["next_count"] = count
            return finish(previous, "unresolved", "window_growth_memory_unavailable")
        # Optional comparisons and retries must not consume another round's
        # random stream. Preserve the single-kernel historical seed schedule.
        frame_seed = seed + round_index * independent_starts if solver == "adaptive" else seed + len(attempts)
        energies, states, quality, attempt = frame(previous, frame_seed)
        result = LowEnergyResult(model, operator, energies, states, quality,
            {"method": (("scipy.sparse.linalg.lobpcg_matrix_free_block" if solver == "lobpcg" else "adaptive_matrix_free_block")
                        if representation_choice['selected'] == 'matrix_free' else
                        ("scipy.sparse.linalg.lobpcg_sparse_block" if solver == "lobpcg" else "adaptive_sparse_block")),
             "estimate": attempt["estimate"], "solver": solver,
             "native_solver": native_solver, "preconditioner_policy": preconditioner,
             "compilation_seconds": compilation_seconds, "representation_seconds": representation_seconds,
             "representation_choice": representation_choice, "memory_budget_bytes": memory_bytes}, attempts,
            {"status": "unresolved", "requested_count": count, "max_count": max_count,
             "minimum_count": minimum_count, "block_padding": block_padding,
             "complement_rule": spectral_window.POLYNOMIAL_METHOD if solver == "adaptive" else None,
             "prefix_residual_rule": "whole_prefix_and_first_exterior" if solver == "adaptive" else None,
             "complement_failure_probability_budget": spectral_window.PROBE_FAILURE_BUDGET if solver == "adaptive" else None,
             "complement_max_degree": 2*max_iterations if solver == "adaptive" else None,
             "count_max_sectors": count_max_sectors,
             "initial_allocation": initial_allocation,
             "observation_floor": observation_floor, "subspace_max_basis": subspace_max_basis,
             "counted_minimum_count": minimum_count if solver == "adaptive" else 1,
             "kernels_per_start_max": 2 if solver == "adaptive" else 1,
             "native_calls_per_start_max": (3 if max_iterations >= 5 else 2) if solver == "adaptive" else 1,
             "native_initial_iteration_allocation": min(40, max_iterations) if solver == "adaptive" else max_iterations,
             "native_continuation_iteration_allocation_max": min(8, max_iterations//5) if solver == "adaptive" else 0,
             "native_precision_continuation_iteration_allocation_max": max_iterations if solver == "adaptive" else 0,
             "iteration_allocation_per_start_max": (2 if solver == "adaptive" else 1) * max_iterations,
             "working_count_rule": "max(requested + block_padding, 2 * requested)" if solver == "adaptive" else "requested + block_padding",
             "seed_rule": "seed + round_index * independent_starts + start_index" if solver == "adaptive" else "seed + attempt_index",
             "method_max_count": method_limit, "exterior_levels": exterior_levels,
             "full_physical_dimension": model.dimension, "allocated_candidates": [],
             "diagnostic_candidates": [], "selection": ("all numerically resolved boundaries; no selected manifold count"
                 if solver == "adaptive" else "observed spectral prefixes; no target q")},
            physical_indices=getattr(operator, "physical_indices", None), sector=getattr(operator, "sector", None))
        if solver == "adaptive" and native_solver == "lobpcg":
            result.window["precision_continuation_working_count_rule"] = "min(initial working count, requested + exterior_levels)"
        if native_solver in {"primme", "arpack"}:
            # These native allocations have no LOBPCG/custom iteration meaning.
            for name in ("native_initial_iteration_allocation", "native_continuation_iteration_allocation_max",
                         "native_precision_continuation_iteration_allocation_max",
                         "iteration_allocation_per_start_max"):
                result.window.pop(name)
        if native_solver == 'arpack':
            result.window.update(native_solver='arpack', kernels_per_start_max=1, native_calls_per_start_max=1,
                native_max_iterations=max_iterations, native_basis_rule='min(max(20, 6 * requested), subspace_max_basis, dimension - 1)',
                native_return_rule='all native converged candidates; no auxiliary eigenpairs',
                native_preconditioner='not_applicable_to_standard_eigsh')
        if native_solver == 'primme':
            result.window.update(native_solver="primme", kernels_per_start_max=1,
                native_calls_per_start_max=2, native_max_matvecs=native_max_matvecs,
                native_matvec_allocation_rule="explicit per-start limit or 2 * max_iterations * working_count",
                native_basis_rule="min(3 * working_count, subspace_max_basis, dimension - 1)",
                native_precision_refinement_rule="checked counted extent when available; exploratory continuation at most initial H-column cost within remaining allocation",
                native_return_rule="all native converged candidates; actual returned count; no auxiliary eigenpairs")
        shorter_partial = (native_solver in {"primme", "arpack"} and previous is not None
                           and len(energies) < len(previous.energies))
        if quality["status"] != "passed_returned_pair_checks" or shorter_partial:
            retained = (previous if previous is not None and
                        previous.quality["status"] == "passed_returned_pair_checks" else result)
            if solver == "lobpcg" and retained is previous and attempt.get("retained_prefix_comparison"):
                prior_checks = retained.quality.get("stability", {}).get("start_comparisons", [])
                _record_stability(retained, prior_checks, attempt["retained_prefix_comparison"],
                    independent_starts=independent_starts, exterior_levels=exterior_levels, ratio_limit=ratio_limit,
                    candidate_rule="all_resolved_boundaries" if solver == "adaptive" else "splitting_gap_ratio")
            failure = "native_partial_shorter_than_retained_window" if shorter_partial else "eigensolver_quality_failed"
            if count == limit:
                return finish(retained, "unresolved", failure)
            previous, count = retained, grow(retained, failure)
            continue
        comparisons = []
        other_quality = {"status": "not_requested"}
        observed = observed_prefixes(energies, quality, operator.conversion_error, ratio_limit,
                                     residual_scope="prefix_and_first_exterior")
        compare_now = solver == "lobpcg" or count >= observation_floor
        result.window["independent_start_decision"] = "compare" if compare_now else "await_observation_floor"
        for restart in range(1, independent_starts):
            if not compare_now:
                break
            other_seed = frame_seed + restart if solver == "adaptive" else seed + len(attempts)
            other_e, other_v, other_quality, other_attempt = frame(result, other_seed)
            if other_attempt.get("retained_prefix_comparison"):
                comparisons.append(other_attempt["retained_prefix_comparison"])
            del other_e, other_v
            if other_quality["status"] != "passed_returned_pair_checks":
                break
        expanded = attempt.get("retained_prefix_comparison")
        if expanded is not None:
            expanded["previous_count"] = len(previous.energies)
        passed, candidates = _record_stability(result, comparisons, expanded,
            independent_starts=independent_starts, exterior_levels=exterior_levels, ratio_limit=ratio_limit,
            candidate_rule="all_resolved_boundaries" if solver == "adaptive" else "splitting_gap_ratio")
        if counts is not None and _record_counts(result, counts, subspace_tolerance=subspace_tolerance):
            passed = False
        if solver == "adaptive":
            assessment = assess_search(result)
            if assessment["reason"] == "complement_search_required":
                assessment = assess_search(result, challenge_complement(result, assessment))
            if assessment["status"] in {"empirically_checked", "counted_interval_checked"}:
                completed = finish(result, "empirically_stable" if passed else "partially_stable",
                                   assessment["reason"])
                if completed.window["reason"] == "subspace_precision_unresolved" and count < limit:
                    # Checked ordered energies need not resolve the state
                    # frame. A larger comparison can qualify a containing
                    # low-energy band without tightening or relaxing the
                    # declared accuracy, or selecting a preferred gap ratio.
                    previous, count = completed, grow(completed, "subspace_precision_unresolved")
                    continue
                return completed
        if other_quality["status"] == "failed_returned_pair_checks":
            if count == limit:
                return finish(result, "unresolved", "independent_start_quality_failed")
            previous, count = result, grow(result, "independent_start_quality_failed")
            continue
        _observe(observer, "window_stability", requested=count, candidates=candidates,
                 stable_candidates=result.quality["stability"]["stable_candidates"], passed=passed)
        if solver == "lobpcg" and passed and count >= observation_floor:
            return finish(result, "empirically_stable", "starts_expansion_subspaces_and_exterior_agree")
        if count == limit:
            reason = "matrix_free_method_window_limit" if limit < max_count else "window_allocation_exhausted"
            return finish(result, "unresolved", reason)
        reason = "minimum_study_window_not_reached" if count < observation_floor else "window_stability_unresolved"
        previous, count = result, grow(result, reason, candidates)
