"""A restricted numerical role over complete pilots and qualified partial frames.

The agent receives a physical model, numeric resource policy, optional explicit
research hypotheses, and retained evidence. No arbitrary files or supplied code
are accessible. This tool boundary is not an operating-system sandbox.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import traceback
from types import SimpleNamespace
import zipfile

import jsonschema
import numpy as np

from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.lattice.render import render
from autotqft.realization import dense_reference, spectral_window, finite_size
from autotqft.realization.numerical_input import prepare_numerical_input
from autotqft.realization.resource_read import JSON_SELECTION, JSON_SELECTIONS, JSON_KEYS, text_page
from autotqft.realization import numerical_storage as storage


TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}
POSITIVE_INT = {"type": "integer", "minimum": 1}
MEMORY_ESTIMATE = {**POSITIVE_INT, 'description':
    'Optional prior memory-requirement estimate in bytes, not an execution limit or remaining allowance. '
    'Selected work returns its own requirements. Execution capacity is handled separately for persistent jobs.'}
# Keep even JSON-escaped pages below the pinned host's 50,000-byte spill limit.
# The full resource is retained; next_offset exposes the continuation.
PAGE_CHARACTERS = 8000
LOW_ENERGY_DEFAULTS = {"max_iterations": 200, "seed": 0, "exterior_levels": 2,
                       "independent_starts": 2, "subspace_tolerance": 1e-5,
                       "chunk_rows": 65536, "solver": "default", "preconditioner": "auto",
                       "count_max_sectors": 262144,
                       "allow_empirical_observables": False, "ratio_limit": 0.1}


LOW_ENERGY_SCHEMA = {"type": "object", "additionalProperties": False,
    "required": ["dense_pilot_max_dimension", "initial_count", "max_count", "memory_bytes"],
    "properties": {**{name: {"type": "integer", "minimum": 1} for name in
        ("dense_pilot_max_dimension", "initial_count", "max_count", "memory_bytes",
         "max_iterations", "exterior_levels", "chunk_rows", "minimum_count")},
        "seed": {"type": "integer", "minimum": 0},
        "solver": {"enum": ["default", "robust"], "type": "string"},
        "preconditioner": {"enum": ["auto", "none"], "type": "string"},
        "count_max_sectors": {"type": "integer", "minimum": 0, 'description':
            'Maximum reference configurations enumerated by independent interval-count checks; '
            'the shared default is 262144 and zero disables them. For the commuting Pauli route '
            'these are all 2^r joint characters of r independent reference generators, not '
            'product-basis connected components, requested eigenvectors or selected physical charge sectors. '
            'Eligible Majorana references instead count their gauge sectors. A smaller limit can leave '
            'count evidence unavailable without saving eigensolver work. Omit unless a change is justified; '
            'enabled checks can still be inapplicable or inconclusive.'},
        "independent_starts": {"type": "integer", "minimum": 2},
        "subspace_tolerance": {"type": "number", "exclusiveMinimum": 0, 'description':
            'Numerical retained-prefix/subspace accuracy diagnostic, default 1e-5; '
            'not a physical degeneracy splitting or bulk-gap cutoff.'},
        "allow_empirical_observables": {"type": "boolean"},
        "ratio_limit": {"type": "number", "exclusiveMinimum": 0, "exclusiveMaximum": 1, 'description':
            'Candidate screening ratio of internal splitting to exterior gap, default 0.1. '
            'All retained prefixes remain available; this does not select physical GSD or establish a bulk gap.'}}}


SECTOR_SCHEMA = {'type': 'object', 'additionalProperties': False, 'required': ['charges', 'label'],
    'properties': {'label': {'type': 'array', 'items': {'type': 'integer'}},
        'translation': {'type': 'object', 'additionalProperties': False, 'required': ['axes', 'momenta'],
            'properties': {'axes': {'type': 'array', 'minItems': 1, 'uniqueItems': True,
                                   'items': {'type': 'integer', 'minimum': 0}},
                           'momenta': {'type': 'array', 'minItems': 1, 'items': {'type': 'integer', 'minimum': 0}}}},
        'charges': {'type': 'array', 'items': {'type': 'object',
            'additionalProperties': False, 'required': ['kind', 'local_values'],
            'properties': {'kind': {'type': 'string', 'enum': ['sum', 'product']},
                'local_values': {'type': 'array', 'minItems': 1,
                    'description': 'One row per physical factor in the instantiated geometry-owned chain order, not per unit-cell species. Each row supplies one integer charge per local basis state; the number of rows changes with system size.',
                    'items': {'type': 'array',
                    'minItems': 1, 'items': {'type': 'integer'}}}}}}}}


MPS_OPTIONS_SCHEMA = {'type': 'object', 'additionalProperties': False,
    'required': ['max_sweeps', 'trunc_params'], 'properties': {
        'max_sweeps': POSITIVE_INT, 'min_sweeps': {'type': 'integer', 'minimum': 0},
        'N_sweeps_check': POSITIVE_INT, 'mixer': {'type': 'boolean'}, 'combine': {'type': 'boolean'},
        'diag_method': {'type': 'string', 'enum': ['default', 'lanczos', 'ED_block'],
            'description': 'Native default uses Hermitian dense ED in the current charge block '
                'when the effective dimension is below max_N_for_ED, and Lanczos otherwise. '
                'lanczos forces iteration even for tiny local problems; ED_block forces '
                'dense diagonalization in the current charge block.'},
        'max_N_for_ED': {'type': 'integer', 'minimum': 0},
        'max_E_err': {'type': 'number', 'exclusiveMinimum': 0},
        'max_S_err': {'type': 'number', 'exclusiveMinimum': 0},
        'P_tol_to_trunc': {'oneOf': [{'type': 'number', 'minimum': 0}, {'type': 'null'}]},
        'trunc_params': {'type': 'object', 'additionalProperties': False, 'required': ['chi_max'],
            'properties': {'chi_max': POSITIVE_INT, 'svd_min': {'type': 'number', 'minimum': 0},
                           'trunc_cut': {'type': 'number', 'minimum': 0}}},
        'lanczos_params': {'type': 'object', 'additionalProperties': False, 'properties': {
            'N_min': {'type': 'integer', 'minimum': 2}, 'N_max': {'type': 'integer', 'minimum': 2},
            'N_cache': {'type': 'integer', 'minimum': 2}, 'reortho': {'type': 'boolean'},
            'E_tol': {'type': 'number', 'exclusiveMinimum': 0},
            'P_tol': {'type': 'number', 'exclusiveMinimum': 0}}}}}


def method_request(document, numeric_policy, pilots=(), *, method="auto", sector=None, mps_options=None, seed=0, initial=None, orthogonal_to=(), observer=None):
    """Select a method and estimate requirements for the scientific request."""
    model = interpret(document)
    dimension = model.dimension
    if method == 'dmrg':
        if mps_options is None or not jsonschema.Draft202012Validator(MPS_OPTIONS_SCHEMA).is_valid(mps_options):
            raise ValueError('DMRG requires explicit supported native MPS options, including bond cap and sweeps.')
        memory = numeric_policy.get('memory_bytes')
        options = {'options': deepcopy(mps_options), 'memory_bytes': memory,
                   'sector': deepcopy(sector), 'seed': seed}
        result = {'method': 'finite_mps', 'dimension': dimension, 'sector': deepcopy(sector),
                  'solver_options': options, 'state_count': 1}
        try:
            from autotqft.realization import mps
            estimate = mps.storage_estimate(document, initial=initial, orthogonal_to=orthogonal_to, observer=observer,
                **{k: v for k, v in options.items() if k != 'seed'})
            result['resource_estimate'] = estimate
        except ImportError:
            result['availability'] = 'optional_mps_runtime_unavailable'
        except dense_reference.ReferenceUnavailable as exc:
            result.update(availability='mps_representation_unavailable', detail=str(exc))
        return result
    configured = numeric_policy.get("low_energy") if method != "dense" else None
    subspace_tolerance = (numeric_policy.get("low_energy") or {}).get(
        "subspace_tolerance", LOW_ENERGY_DEFAULTS["subspace_tolerance"])
    if method in {"matrix_free", "sparse"} and configured is None:
        raise ValueError("An iterative request requires explicit low-energy allocations.")
    memory = numeric_policy.get("memory_bytes") or (configured or {}).get('memory_bytes')
    dense_estimate = None
    sector_info = None
    counted = None
    if sector is not None:
        from autotqft.realization import conserved_sectors, matrix_free
        memory = memory or (configured or {}).get('memory_bytes')
        try:
            parent = matrix_free.compile_hamiltonian(document, memory_bytes=memory)
            if 'translation' in sector:
                from autotqft.realization import translation_sectors
                counted = translation_sectors.count(parent, sector)
                selected = {'selected_dimension': counted['dimension'], 'charges': counted['invariance']}
            else:
                selected = conserved_sectors.select(parent, sector['charges'], sector['label'],
                    memory_bytes=memory, enumerate_indices=False)
        except dense_reference.ReferenceUnavailable as exc:
            return {'method': 'complete_sector_reference', 'availability': 'sector_representation_unavailable',
                    'detail': str(exc), 'sector': deepcopy(sector)}
        dimension = selected['selected_dimension']
        sector_info = {'dimension': dimension, 'full_dimension': model.dimension,
                       'sector': deepcopy(sector), 'sector_invariance': selected['charges']}
        pilots = ()  # Full-space pilots do not select a sector study's window.
    if configured is None or (method == "auto" and dimension is not None and dimension <= configured["dense_pilot_max_dimension"]):
        if sector is not None:
            from autotqft.realization.low_energy import complete_sector_storage_estimate
            try:
                sector_storage = (translation_sectors.storage_estimate(parent, sector, counted=counted)
                                  if counted is not None else parent.sparse_storage_estimate(dimension, sector=sector))
            except dense_reference.ReferenceUnavailable as exc:
                return {'method': 'complete_sector_reference', 'availability': 'sector_representation_unavailable',
                        'detail': str(exc), 'sector': deepcopy(sector)}
            dtype = parent.dtype
            if ('translation' in sector and not all(2*k % period == 0 for k, period in
                    zip(sector['translation']['momenta'], counted['periods']))):
                dtype = np.dtype(np.complex128)
            estimate = complete_sector_storage_estimate(dimension, dtype=dtype,
                assembly_bytes=sector_storage['estimated_peak_bytes'],
                resident_bytes=parent.local_matrix_bytes+sector_storage['matrix_bytes_upper_bound']+
                    sector_storage.get('basis_workspace_bytes', 8*dimension),
                reconstruction_bytes=sector_storage.get('reconstruction_bytes_per_state', 0)*dimension)
            result = {'method': 'complete_sector_reference', **sector_info,
                'solver_options': {'sector': deepcopy(sector), 'memory_bytes': memory,
                                   'tolerance': numeric_policy['quality_tolerance'],
                                   'subspace_tolerance': subspace_tolerance},
                'resource_estimate': estimate}
            return result
        dense_request = {"method": "complete_dense_reference", "subspace_tolerance": subspace_tolerance}
        if dimension is None:
            return dense_request
        from autotqft.realization.dense_reference import storage_estimate
        dense_estimate = storage_estimate(model)
        dense_request["resource_estimate"] = dense_estimate
        return dense_request
    options = {**LOW_ENERGY_DEFAULTS, **configured}
    for name in ("dense_pilot_max_dimension", "allow_empirical_observables"):
        options.pop(name)
    options.update(tolerance=numeric_policy["quality_tolerance"], representation=method if method in {"matrix_free", "sparse"} else "auto")
    if sector is not None:
        options['sector'] = deepcopy(sector)
    if dimension is None:
        return {"method": "iterative_low_energy", "solver_options": options,
                "availability": "infinite_local_space_requires_projection"}
    # The numerical policy, never a target multiplicity, supplies this cap.
    options["max_count"] = min(options["max_count"], dimension)
    parity = [n % 2 for n in document["instance"]["shape"]]
    family = deepcopy(document)
    del family["instance"]["shape"]
    compatible = []
    for pilot in pilots:
        source = deepcopy(pilot["physical"])
        shape = source["instance"].pop("shape")
        if source == family and [n % 2 for n in shape] == parity:
            compatible.append(pilot)
    planning = {"status": "explicit_initial_allocation", "reason": "no_compatible_complete_pilot",
                "initial_count": options["initial_count"], "target_data_consumed": []}
    if compatible:
        try:
            from autotqft.realization import low_energy
        except ImportError:
            return {"method": "iterative_low_energy", "solver_options": options,
                    "availability": "optional_low_energy_runtime_unavailable",
                    "pilot_inputs": [pilot["references"] for pilot in compatible]}
        planning = low_energy.pilot_plan_from_summaries(compatible, document, max_count=options["max_count"],
            exterior_levels=options["exterior_levels"], ratio_limit=options["ratio_limit"])
        if planning["status"] == "planned":
            options["initial_count"] = max(options["initial_count"], planning["initial_count"])
    if "minimum_count" in options:
        # A pilot can request a larger first block than the declared horizon.
        # That already meets the smaller horizon; retain both choices.
        options["minimum_count"] = max(options["minimum_count"], options["initial_count"])
    result = {"method": "iterative_low_energy", "solver_options": options,
              "configured_max_count": configured["max_count"], "pilot_allocation": planning,
              "pilot_inputs": [pilot["references"] for pilot in compatible],
              "incompatible_pilots": len(pilots) - len(compatible)}
    if sector_info is not None:
        result.update(sector_info)
    if "minimum_count" in configured:
        result["configured_minimum_count"] = configured["minimum_count"]
    if planning["status"] == "unresolved":
        result["availability"] = planning["reason"]
    elif options["initial_count"] > options["max_count"]:
        result["availability"] = "initial_window_exceeds_allocation"
    elif options.get("minimum_count", options["initial_count"]) > options["max_count"]:
        result["availability"] = "minimum_window_exceeds_allocation"
    if memory is not None and "availability" not in result:
        try:
            from autotqft.realization.low_energy import iterative_working_count
        except ImportError:
            result["availability"] = "optional_low_energy_runtime_unavailable"
            return result
        working = iterative_working_count(options["initial_count"])
        if working >= dimension:
            result["availability"] = "complete_spectrum_requires_dense_reference"
            return result
        from autotqft.realization import low_energy, matrix_free
        try:
            if sector is None:
                parent = matrix_free.compile_hamiltonian(document, memory_bytes=options['memory_bytes'])
            choice = low_energy.representation_plan(parent, dimension=dimension, sector=sector, counted=counted,
                **{k: options[k] for k in ('representation', 'memory_bytes', 'initial_count', 'max_count',
                    'solver', 'max_iterations', 'chunk_rows', 'tolerance', 'preconditioner', 'count_max_sectors',
                    'exterior_levels')})
        except dense_reference.ReferenceUnavailable as exc:
            result.update(availability='operator_representation_unavailable', detail=str(exc))
            return result
        result['representation_choice'] = choice
        estimate = {**choice['adaptive'], 'representation': choice,
                    'estimated_peak_bytes': choice['estimated_peak_bytes']}
        if sector is not None:
            estimate['sector_representation'] = choice['sparse_assembly']
        result.update(resource_estimate=estimate,
                      resource_scope="complete configured adaptive path: native recovery, retained widths, reference/count setup and complement checks; observables checked separately")
    return result


POLICY = {"type": "object", "additionalProperties": False,
          "required": ["max_dimension", "max_cells", "max_runs", "quality_tolerance"],
          "properties": {"max_dimension": POSITIVE_INT, "max_cells": POSITIVE_INT,
                         "max_runs": {"type": "integer", "minimum": 0},
                         "memory_bytes": MEMORY_ESTIMATE,
                         "quality_tolerance": {"type": "number", "exclusiveMinimum": 0},
                         "low_energy": LOW_ENERGY_SCHEMA}}


def binding(raw):
    return {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}


def file_binding(path):
    """Stream a known numerical binary without importing the research handoff."""
    path = Path(path)
    if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError('Numerical artifact path is not private.')
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            digest.update(block)
    return {'sha256': digest.hexdigest(), 'byte_count': path.stat().st_size}


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + "\n").encode("utf-8")


def progress_event(event):
    """Expose finite solver counters, excluding native exception text and paths."""
    phases = {"operator_compile_start", "operator_compile_terms", "operator_compile_return", "operator_compile_failure",
              "hermiticity_gram_start", "hermiticity_gram_pairs", "hermiticity_gram_return",
              "reality_gram_start", "reality_gram_pairs", "reality_gram_return",
              "eigensolve_start", "eigensolve_return", "eigensolve_quality_failure", "eigensolve_failure",
              "window_stability", "window_expand", "solver_fallback", "block_ritz_iteration",
              "count_start", "count_characters", "count_return", "matrix_free_action_return", "solver_continuation",
              "solver_expand_after_failure", "complement_search_start", "complement_search_return",
              "complement_polynomial_check", "reference_preconditioner_start",
              "reference_preconditioner_blocks", "reference_preconditioner_return",
              "reference_preconditioner_failure", "block_count_start", "block_count_blocks", "block_count_return",
              "majorana_count_start", "majorana_count_sectors", "majorana_count_return", "majorana_count_failure",
              "window_count_allocation", "native_solver_progress", "matrix_free_action_rows",
              "sparse_assembly_start", "sparse_assembly_progress", "sparse_assembly_return", "sparse_assembly_failure", "sparse_action_return",
              "sparse_hermiticity_start", "sparse_hermiticity_return", "sparse_hermiticity_failure",
              "sector_indices_start", "sector_indices_progress", "sector_indices_return",
              "translation_basis_start", "translation_basis_orbits", "translation_basis_characters", "translation_basis_return",
              "translation_matrix_start", "translation_matrix_rows", "translation_matrix_return", "translation_preparation_failure",
              "mes_contraction_start", "mes_contraction_progress", "mes_contraction_return", "mes_contraction_failure",
              "mes_search_start", "mes_search_progress", "mes_search_return", "mes_search_failure",
              "mes_refinement_start", "mes_refinement_progress", "mes_refinement_return", "mes_refinement_failure",
              "transport_frame_start", "transport_frame_return", "transport_frame_failure",
              "transport_link_start", "transport_link_return", "transport_link_failure",
              "chern_link_start", "chern_link_return", "chern_link_failure",
              "chern_boundary_start", "chern_boundary_return", "chern_boundary_failure",
              'mpo_compile_start', 'mpo_compile_return', 'mpo_compile_failure',
              'mpo_terms_start', 'mpo_terms_return', 'mpo_graph_start', 'mpo_graph_return',
              'mpo_build_start', 'mpo_build_return',
              'dmrg_resource_estimate', 'dmrg_initialize_start', 'dmrg_initialize_return',
              'dmrg_solve_start', 'dmrg_sweep', 'dmrg_krylov_warning', 'dmrg_stop_requested', 'dmrg_return', 'dmrg_failure',
              'dmrg_orthogonality_start', 'dmrg_orthogonality_progress', 'dmrg_orthogonality_return',
              'mps_persist_start', 'mps_persist_return', 'mps_persist_failure',
              'mps_measurement_start', 'mps_measurement_return', 'mps_measurement_failure',
              'measurement_start', 'measurement_return', 'measurement_failure',
              'mps_variance_start', 'mps_variance_center_start', 'mps_variance_center_return',
              'mps_variance_second_moment_start', 'mps_variance_second_moment_return',
              'mps_variance_return', 'mps_variance_failure',
              'mps_region_start', 'mps_region_progress', 'mps_region_return', 'mps_region_failure',
              'mps_operator_start', 'mps_operator_progress', 'mps_operator_return', 'mps_operator_failure',
              'mps_gram_start', 'mps_gram_progress', 'mps_gram_return', 'mps_gram_failure',
              'mps_gate_start', 'mps_gate_return', 'mps_gate_failure'}
    if not isinstance(event, dict) or event.get("phase") not in phases:
        return None
    result = {"phase": event["phase"]}
    invalid = []
    counters = ("requested", "working_count", "previous", "dimension", "elapsed_seconds", "completed", "total",
                 "iteration", "iteration_allocation", "max_iterations", "basis_columns", "basis_limit", "counted_sectors", "max_sectors", "call", "columns", "returned_count",
                 "degree", "max_degree", "completed_degree", "deflated_count", "probe_count",
                 "physical_dimension", "block_dimension", "single_particle_dimension", "blocks", "setup_seconds", "counted_count",
                 "matvecs", "max_matvecs", "initial_state_count", "action_threads", "nnz",
                 "native_converged", "block_actions", "residual_prefix_count", "transition_entries",
                 'sweep', 'N_updates', 'max_chi', 'time', 'native_ram_estimate_MB', 'estimated_peak_bytes',
                 'byte_count', 'maximum_bond', 'tensor_terms', 'local_operators', 'grid_entries',
                 'occupied_grid_entries', 'allocation_bytes', 'warning_count', 'function_evaluations')
    for name in counters:
        value = event.get(name)
        if type(value) in (int, float) and math.isfinite(value) and value >= 0:
            result[name] = value
        elif name in event:
            invalid.append(name)
    diagnostics = ("candidate_residual_norm", "absolute_residual_target", "maximum_relative_residual",
                   "orthonormality_frobenius_error", "gradient_norm", 'max_trunc_err', 'norm_err',
                   'canonical_norm_defect', 'discarded_weight_sum', 'krylov_vector_norm')
    for name in diagnostics:
        value = event.get(name)
        if type(value) in (int, float) and math.isfinite(value) and value >= 0:
            result[name] = value
        elif name in event:
            invalid.append(name)
    if 'seed' in event:
        seed = event['seed']
        if type(seed) is int and seed >= 0 or isinstance(seed, list) and seed and all(type(v) is int and v >= 0 for v in seed):
            result['seed'] = deepcopy(seed)
        else:
            invalid.append('seed')
    # Entropy can be slightly negative from ordinary rounding of purity near
    # one. Preserve that evidence just as for energies, without clipping it.
    for name in ('candidate_energy', 'renyi2_nats', 'E', 'energy', 'Delta_E', 'Delta_S', 'S', 'max_S', 'max_E_trunc'):
        value = event.get(name)
        if type(value) in (int, float) and math.isfinite(value):
            result[name] = value
        elif name == 'Delta_E' and value is None and event.get('phase') == 'dmrg_sweep' and event.get('sweep') == 1:
            result[name] = None  # No preceding sweep energy exists.
        elif name in event:
            invalid.append(name)
    if type(event.get('native_sweep_stable')) is bool:
        result['native_sweep_stable'] = event['native_sweep_stable']
    for name in ("relative_residuals", "candidates", "stable_candidates", "estimated_residuals"):
        values = event.get(name)
        if isinstance(values, list) and all(type(v) in (int, float) and math.isfinite(v) and v >= 0 for v in values):
            result[name] = values
        elif name in event:
            invalid.append(name)
    values = event.get('candidate_energies')
    if isinstance(values, list) and all(type(v) in (int, float) and math.isfinite(v) for v in values):
        result['candidate_energies'] = values
    elif 'candidate_energies' in event:
        invalid.append('candidate_energies')
    for name, allowed in (("kernel", {"primme", "arpack", "lobpcg", "block_ritz", "numpy_eigh", "scipy_eigh", "slepc_lobpcg", "slepc_gd"}),
                          ("representation", {"matrix_free", "sparse", "dense"}),
                          ("dtype", {"float64", "complex128"}),
                          ("coverage", {"complete_unreduced_finite_product_space"}),
                          ("status", {"passed_returned_pair_checks", "failed_returned_pair_checks", "passed_finite_matrix_checks",
                                      "returned", "native_partial_return", "native_numerical_failure"})):
        if isinstance(event.get(name), str) and event[name] in allowed:
            result[name] = event[name]
    if type(event.get("passed")) is bool:
        result["passed"] = event["passed"]
    # Producer and blind-reader projections compose without hiding an earlier
    # invalid number, or relaying arbitrary native error text as a field name.
    numeric_fields = (*counters, *diagnostics, "candidate_energy",
                      "relative_residuals", "candidates", "stable_candidates", "candidate_energies", "estimated_residuals")
    if isinstance(event.get("invalid_numeric_fields"), list):
        invalid.extend(name for name in event["invalid_numeric_fields"] if isinstance(name, str) and name in numeric_fields)
    if invalid:
        result["invalid_numeric_fields"] = sorted(set(invalid))
    return result


def _progress_line(text):
    try:
        print(text, flush=True)
    except OSError:
        pass


def numerical_progress(experiment_id, event):
    record = progress_event(event)
    if record is not None:
        _progress_line("numerical-progress " + json.dumps({"experiment_id": experiment_id, **record}, allow_nan=False))


def log_failure():
    """Keep the current exception in trusted stderr without changing science."""
    try:
        traceback.print_exc(file=sys.stderr)
    except Exception:
        pass


def validate_policy(policy):
    if isinstance(policy, dict) and "first_round" in policy:
        raise ValueError("first_round execution is retired; use individual experiments, measure and compare_sizes. Historical results remain readable.")
    jsonschema.Draft202012Validator(POLICY).validate(policy)
    if "memory_bytes" in policy and type(policy["memory_bytes"]) is not int:
        raise ValueError("A supplied memory estimate must be an integer.")
    if not math.isfinite(policy["quality_tolerance"]):
        raise ValueError("Quality tolerance must be finite.")
    if "low_energy" in policy:
        options = {**LOW_ENERGY_DEFAULTS, **policy["low_energy"]}
        initial, maximum = options["initial_count"], options["max_count"]
        minimum = options.get("minimum_count", initial)
        if not initial <= minimum <= maximum:
            raise ValueError("Low-energy counts require initial_count <= minimum_count <= max_count; "
                             f"received {initial}, {minimum}, {maximum}.")
        for name in ("subspace_tolerance", "ratio_limit"):
            if not math.isfinite(options[name]):
                raise ValueError(f"Low-energy {name} must be finite.")


def read_result(record, read, physical, request=None):
    """Reopen bound result metadata for both a study and its original history.

    The reader checks referenced bytes, including arrays; it does not load
    states or rerun numerical checks. Their original producer evidence remains
    distinct from the source/physical correspondence checked here.
    """
    values = {field: read(record[field]) for field in ("arrays", "summary", "prefixes", "first_round")
              if record.get(field) is not None}
    spectrum = values.get("first_round", {}).get("spectrum")
    if isinstance(spectrum, dict) and "resource" in spectrum:
        if spectrum != record.get("prefixes"):
            raise ValueError("Batch observations refer to a different spectral result.")
        values["first_round"]["spectrum"] = values["prefixes"]
    summary = values.get("summary")
    if summary and summary.get('method') == 'finite_mps':
        if (record.get('prefixes') is not None or record.get('low_energy_archive') is not None or
                record.get('arrays', {}).get('resource') != 'runs/'+record['plan']+'/state.h5' or
                summary.get('physical_binding') != binding(encoded(physical)) or
                summary.get('quality', {}).get('status') != 'variational_state_returned' or
                record.get('quality') != 'variational_state_returned' or record['status'] != 'computed' or
                request is not None and (request['method'] != 'finite_mps' or
                    summary.get('sector') != request.get('sector') or
                    summary.get('sector') != request['solver_options'].get('sector') or
                    ('initial_state' in request) !=
                        (summary.get('diagnostics', {}).get('initial_state') == 'retained_mps_copy') or
                    len(request.get('orthogonal_states', [])) !=
                        summary.get('diagnostics', {}).get('orthogonality', {}).get('reference_count', 0))):
            raise ValueError('The MPS result changed its physical experiment or variational scope.')
        return values
    if request is not None and request['method'] == 'finite_mps' and record['status'] == 'computed':
        raise ValueError('A completed MPS request lost its variational result.')
    archive_ref = record.get("low_energy_archive")
    from autotqft.realization.low_energy_run import ARCHIVED_METHODS
    if archive_ref is None:
        if summary and summary.get("method") in ARCHIVED_METHODS:
            raise ValueError("A partial numerical frame lost its original archive.")
        return values
    from autotqft.realization.low_energy_run import validate_metadata
    prefix = "runs/" + record["plan"] + "/low-energy/"
    if archive_ref["resource"] != prefix + "manifest.json":
        raise ValueError("Unexpected low-energy archive location.")
    manifest = read(archive_ref)
    for field, name in (("arrays", "states.npz"), ("summary", "summary.json")):
        if record.get(field) != {"resource": prefix + name, **manifest["files"][name]}:
            raise ValueError("The study differs from the original low-energy archive.")
    archived_physical = read({"resource": prefix + "physical.json", **manifest["files"]["physical.json"]})
    if archived_physical != physical:
        raise ValueError("The partial numerical archive belongs to a different physical experiment.")
    validate_metadata(archived_physical, summary, manifest)
    if request is not None:
        selection = summary['basis'].get('sector', {}).get('selection')
        if (selection != request.get('sector') or
                selection != request.get('solver_options', {}).get('sector')):
            raise ValueError('The archived frame changed its planned conserved sector.')
        representation = request.get('solver_options', {}).get('representation')
        choice = summary['costs'].get('representation_choice')
        if representation is not None and (choice is None or choice.get('requested') != representation):
            raise ValueError('The archived frame changed its planned Hamiltonian representation.')
    passed = summary["quality"]["status"] == "passed_returned_pair_checks"
    if record["status"] != ("computed" if passed else "quality_failed"):
        raise ValueError("The study changed the returned frame's quality outcome.")
    for view in (values.get("prefixes"), values.get("first_round", {}).get("spectrum")):
        if view is not None and (view.get("coverage") != "unresolved" or
                                 view.get("lowest_indices_checked") is not False):
            raise ValueError("Partial-spectrum observations changed their coverage scope.")
    return values


def validate_research(research, *, for_research=False):
    """Validate explicit research text, without asserting its scientific claims.

    Reuse the realization resource kinds. The entire input is bound once;
    nested citations grant no filesystem or other-role access. Historical
    readers preserve exposure; new research excludes target-aware inputs.
    """
    if (not isinstance(research, dict) or set(research) - {'target_answers', 'selection_context'} != {'question', 'resources'} or
            not isinstance(research['question'], str) or not research['question'].strip() or
            not isinstance(research['resources'], dict)):
        raise ValueError('Research requires a question and explicit text resources.')
    if 'target_answers' in research and research['target_answers'] not in ('not_supplied', 'supplied'):
        raise ValueError('Declare target_answers as not_supplied or supplied; omission retains unknown exposure.')
    if for_research and research.get('target_answers') != 'not_supplied':
        raise ValueError('New numerical research requires target_answers=not_supplied; supplied or unknown target context remains comparison evidence only.')
    if ('selection_context' in research and
            research['selection_context'] != 'target_aware_lattice_proposer'):
        raise ValueError('Unknown research-question selection context.')
    seen = set()
    for name, resource in research['resources'].items():
        # Keep this transport check local: detached numerical jobs do not
        # load category readers or lattice-proposal preparation code.
        if not isinstance(name, str) or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]*\.(json|md|txt)', name):
            raise ValueError('Use a flat .json, .md or .txt research resource name.')
        if (name.casefold() in seen or not isinstance(resource, dict) or
                set(resource) != {'kind', 'text'} or
                resource['kind'] not in {'category', 'physical_interpretation', 'reference', 'target_aware_analysis'} or
                not isinstance(resource['text'], str) or not resource['text'].strip()):
            raise ValueError('Invalid or ambiguous research resource.')
        if for_research and resource['kind'] != 'reference':
            raise ValueError('Category, physical-interpretation and target-aware resources belong to independent comparison, not numerical research.')
        seen.add(name.casefold())


def research_context(inputs, history=None, *, research=None):
    """Report recorded input exposure, not inferred model knowledge or validity."""
    current = ({'resource': 'inputs/research.json', **inputs['research.json'],
                'target_answers': (research or {}).get('target_answers', 'unknown'),
                **({'selection_context': research['selection_context']} if research and 'selection_context' in research else {})}
               if 'research.json' in inputs else None)
    previous = [{'resource': 'history/s%04d/inputs/research.json' % ordinal,
                 **study['input_bindings']['research.json'],
                 'target_answers': json.loads(study['files']['inputs/research.json']).get('target_answers', 'unknown'),
                 **{key: value for key, value in json.loads(study['files']['inputs/research.json']).items()
                    if key == 'selection_context'}}
                for ordinal, study in enumerate((history or {}).get('studies', []), 1)
                if 'research.json' in study['input_bindings']]
    return {'current': current, 'history': previous,
            'scope': 'Bound research inputs and supplier declarations, not a content or independence certification. An omitted declaration remains unknown. Absence of a packet is not proof of complete target ignorance; supplied hypotheses are not measured evidence.'}


def validate_history(history, document, *, for_research=False):
    """Check a closed catalogue exported from frozen numerical studies.

    The trusted handoff must reopen the original studies before supplying this
    input. Structural checks and hashes cannot retrospectively prove that their
    agents were blind or that their interpretations were scientifically sound.
    """
    if (not isinstance(history, dict) or set(history) != {"model_binding", "studies"} or
            history["model_binding"] != binding(encoded(document)) or
            not isinstance(history["studies"], list) or not history["studies"]):
        raise ValueError("Numerical history must bind this physical model and complete prior studies.")
    kinds = {"files", "raw_arrays", "ledger_binding", "input_bindings", "plans",
             "analysis", "runs", "attempts", "request_errors"}
    seen = set()
    for ordinal, study in enumerate(history["studies"]):
        if (not isinstance(study, dict) or set(study) - {"source_computation", "measurements", "size_analyses", "sector_analyses", "jobs"} != kinds or
                not isinstance(study["files"], dict)):
            raise ValueError("Numerical history has unexpected fields.")
        digest = json.dumps(study["ledger_binding"], sort_keys=True)
        if digest in seen:
            raise ValueError("Numerical history repeats a study.")
        seen.add(digest)
        files = study["files"]
        for name, text in files.items():
            if (not isinstance(text, str) or not re.fullmatch(
                    r"(?:inputs/(?:model\.(?:json|md)|policy\.json|research\.json|first-round\.json)|"
                    r"plans/p[0-9]+/(?:model|request)\.json|"
                    r"runs/p[0-9]+/(?:record|spectrum|prefixes|first-round)\.json|"
                    r"runs/p[0-9]+/low-energy/(?:physical|summary|manifest)\.json|"
                    r"measurements/m[0-9]+\.json|size-analyses/f[0-9]+\.json|sector-analyses/s[0-9]+\.json|jobs/(?:p[0-9]+|nexec-[0-9a-f]{32})\.json|"
                    r"analysis\.json|first-round\.json|computation\.json|source-computation\.json)", name)):
                raise ValueError("Numerical history contains a resource outside the numerical catalogue.")
        used = set()

        def read(ref):
            name = ref["resource"]
            if name.startswith('history/'):
                matched = re.fullmatch(r'history/s([0-9]{4})/(.+)', name)
                if not matched or not 1 <= int(matched[1]) <= ordinal:
                    raise ValueError('Historical evidence must refer to an earlier numerical study.')
                if name.endswith(('.npz', '.h5')):
                    return None  # Bound raw arrays are not part of the text export.
                text = history['studies'][int(matched[1])-1]['files'].get(matched[2])
                if text is None or binding(text.encode()) != {k: ref[k] for k in ('sha256', 'byte_count')}:
                    raise ValueError('Historical derived evidence changed its original source.')
                return json.loads(text)
            if name not in files or binding(files[name].encode()) != {k: ref[k] for k in ("sha256", "byte_count")}:
                raise ValueError("Numerical history has a missing or changed resource.")
            used.add(name)
            return json.loads(files[name])

        inputs = study["input_bindings"]
        if (not {"model.json", "policy.json"} <= set(inputs) or
                set(inputs) - {"model.json", "policy.json", "research.json", "first-round.json", "history.json"}):
            raise ValueError("Numerical history has non-numerical inputs.")
        for name, ref in inputs.items():
            if name == "history.json":
                prefix = {"model_binding": history["model_binding"], "studies": history["studies"][:ordinal]}
                if not ordinal or ref != binding(encoded(prefix)):
                    raise ValueError("Numerical history dropped or changed its earlier studies.")
            else:
                read({"resource": "inputs/" + name, **ref})
        if 'research.json' in inputs:
            validate_research(json.loads(files['inputs/research.json']), for_research=for_research)
        if ordinal and "history.json" not in inputs:
            raise ValueError("A numerical continuation must bind its prior history.")
        if json.loads(files["inputs/model.json"]) != document:
            raise ValueError("Numerical history belongs to a different physical model.")
        analysis = read(study["analysis"])
        if (analysis["role"] != "numerical_initial_analysis" or
                analysis["input_bindings"] != inputs or analysis["runs"] != study["runs"]):
            raise ValueError("Numerical history must retain the original frozen analysis and all attempts.")
        if analysis.get("first_round"):
            read(analysis["first_round"])
        if study.get("source_computation"):
            provenance = read(study["source_computation"])
            if set(provenance) - {"execution_request_binding"} != {"ledger_binding", "completion_binding", "execution_result_binding"}:
                raise ValueError("Unexpected numerical computation provenance.")
            computation = read(provenance["completion_binding"])
            if (computation["role"] != "numerical_computation" or
                    computation["input_bindings"] != inputs or computation["runs"] != study["runs"]):
                raise ValueError("The history changed its original computation.")
        experiments, requests = {}, {}
        for ref in study["plans"]:
            request = read(ref)
            experiments[request["plan"]] = read(request["model"])
            requests[request['plan']] = request
        attempts, arrays = [], []
        for ref in study["runs"]:
            record = read(ref)
            attempts.append({"plan": record["plan"], "status": record["status"]})
            if record.get("arrays") is not None:
                arrays.append(record["arrays"])
            # Raw arrays stay bound references in history, outside model text.
            def read_history(ref):
                return None if ref["resource"].endswith((".npz", ".h5")) else read(ref)
            read_result(record, read_history, experiments[record["plan"]], requests[record['plan']])
        if ((not attempts and not any(study.get(k) for k in ('measurements', 'size_analyses', 'sector_analyses'))
                and 'history.json' not in inputs) or
                attempts != study["attempts"] or arrays != study["raw_arrays"]):
            raise ValueError("Numerical history must preserve failed attempts and raw-array references.")
        read_derived(analysis, study, read, inputs,
                     history={'studies': history['studies'][:ordinal]})
        if analysis.get("jobs", {}) != study.get("jobs", {}):
            raise ValueError("Numerical history changed its submitted experiments.")
        for job in study.get("jobs", {}).values():
            read(job["source"])
        if set(files) - used - {"inputs/model.md"}:
            raise ValueError("Numerical history contains unbound additional resources.")


def prepare_task(model_path, output, policy, *, history=None, history_run=None, research=None):
    """Prepare the physical model and explicitly selected research inputs."""
    from autotqft.realization.resource_read import checked_reader
    read_file = checked_reader()
    root = Path(output)
    owners = storage.input_owners(model_path)
    if history_run is not None:
        owners.update(storage.study_owners(history_run))
    if root.resolve() == Path(model_path).resolve().parent:
        raise ValueError("Prepare a fresh directory, separate from the source.")
    storage.require_external_output(root, owners)
    validate_policy(policy)
    if research is not None:
        validate_research(research, for_research=True)
    document = prepare_numerical_input(load(model_path))
    if history is not None:
        validate_history(history, document, for_research=True)
    previous = None
    if history_run is not None:
        from autotqft.realization.study_handoff import study_history, reopen_numerical
        previous = reopen_numerical(history_run, document, reader=read_file)
        if history != study_history(previous, document):
            raise ValueError("Retained frames require the complete original study history.")
    with storage.directory(root) as root:
        root.mkdir(parents=True, exist_ok=False)
        files = {"model.json": encoded(document), "policy.json": encoded(policy)}
        if history is not None:
            files["history.json"] = encoded(history)
        if research is not None:
            files['research.json'] = encoded(research)
        for name, raw in files.items():
            (root / name).write_bytes(raw)
        if previous is not None:
            source = storage.study_root(history_run)
            inherited = storage.frame_sources(source, history)
            frames = {}
            for ordinal, study in enumerate(history['studies'], 1):
                for ref in study['raw_arrays']:
                    experiment_id = ref['resource'].split('/')[1]
                    key = 'history/s%04d/' % ordinal + experiment_id
                    if ordinal == len(history['studies']):
                        owner = (source / 'computation/numerical' if previous.get('source_computation') else
                                 storage.collection(source, experiment_id)[0] / 'numerical' if previous.get('jobs', {}).get(experiment_id, {}).get('collection') else source)
                    elif key not in inherited:
                        # Omitted states remain text-only. A supplied state that
                        # later goes missing must fail its bound read below.
                        continue
                    else:
                        owner = inherited[key]
                    if not storage.check_array(owner, ref, reader=read_file):
                        continue
                    frames[key] = str(owner.absolute())
            storage.write_json(root/'frames.json', frames)
    return {name: binding(raw) for name, raw in files.items()}


# The retained study format predates the experiment terminology. Keep its
# original field names and byte bindings; the live tool surface has one name
# per concept and accepts no deprecated tool/argument aliases.
EXPERIMENT_FIELDS = {'plan': 'experiment_id', 'plans': 'experiment_ids',
    'initial_plan': 'initial_experiment_id', 'orthogonal_plans': 'orthogonal_experiment_ids',
    'other_plan': 'other_experiment_id', 'candidate_plans': 'candidate_experiment_ids',
    'path_plans': 'path_experiment_ids', 'grid_plans': 'grid_experiment_ids',
    'source_plans': 'source_experiment_ids', 'pending_plans': 'pending_experiment_ids',
    'plan_count': 'experiment_count'}


def experiment_fields(record):
    """Expose experiment names in control records, never alter physical data."""
    if isinstance(record, list):
        return [experiment_fields(row) for row in record]
    if not isinstance(record, dict):
        return record
    # These are the defined nested control records on the tool surface.
    # Model/instance parameters, operator labels, file bytes and JSON reads
    # are deliberately opaque, including any physical parameter named plan.
    nested = {'request', 'run', 'history', 'frames', 'attempts', 'solver_progress',
              'events', 'initial_state', 'orthogonal_states', 'plans',
              'calculation_resource_estimate', 'resource_estimate', 'calculation', 'stages', 'measurement_request'}
    result = {EXPERIMENT_FIELDS.get(key, key): experiment_fields(value) if key in nested else value
              for key, value in record.items()}
    if 'jobs' in record:
        result['jobs'] = {key: experiment_fields(value) for key, value in record['jobs'].items()}
    if 'plan_count' in record:  # A create_experiment scan returns records, not IDs.
        result['experiments'] = result.pop('experiment_ids')
    return result


def verb(properties=None, required=()):
    def decorate(function):
        schema = {"type": "object", "properties": {EXPERIMENT_FIELDS.get(k, k): v for k, v in (properties or {}).items()},
                  "required": [EXPERIMENT_FIELDS.get(k, k) for k in required], "additionalProperties": False}

        def call(params, worker, program):
            from autotqft.dshworker import AUTHORITY, WorkerRefused
            if not jsonschema.Draft202012Validator(schema).is_valid(params):
                raise WorkerRefused("invalid_request", "Invalid numerical tool arguments.")
            try:
                fields = {v: k for k, v in EXPERIMENT_FIELDS.items()}
                params = {fields.get(k, k): v for k, v in params.items()}
                if isinstance(params.get('measurement'), dict):
                    params['measurement'] = {fields.get(k, k): v for k, v in params['measurement'].items()}
                return {"authority": AUTHORITY, **experiment_fields(function(params, worker.numerical_session))}
            except (ValueError, KeyError) as exc:
                # Do not echo caller paths or arbitrary exception data.
                raise WorkerRefused("invalid_request", "Numerical request refused: " + str(exc)) from exc
            except OSError as exc:
                raise WorkerRefused("implementation_failure", "Numerical artifact operation failed.") from exc
        call.__doc__ = function.__doc__
        call.parameters = schema
        call.retained_parameters = {**schema, "properties": properties or {}, "required": list(required)}
        return call
    return decorate


def task_inputs(task_root, *, check_frames=True, reader=None):
    """Read model/research inputs; validate frame payloads only when accepting them.

    Continuation already owns its frames. C connection/planning also consumes
    only these text inputs, not the optional initial-state staging locations.
    """
    from autotqft.realization.resource_read import checked_reader
    read_file = reader or checked_reader()
    task = Path(task_root)
    names = {"model.json", "policy.json"}
    if (task / "history.json").exists() or (task / "history.json").is_symlink():
        names.add("history.json")
    if (task / 'research.json').exists() or (task / 'research.json').is_symlink():
        names.add('research.json')
    present = {p.name for p in task.iterdir()}
    if (task.is_symlink() or present - {'frames', 'frames.json'} != names or
            (present & {'frames', 'frames.json'} and 'history.json' not in names) or
            {'frames', 'frames.json'} <= present):
        raise ValueError("Numerical inputs allow only physical model, policy, explicit research, history and its retained frames.")
    files = {}
    for name in sorted(names):
        path = task / name
        if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError("Numerical inputs must be private regular files.")
        files[name] = path.read_bytes()
    document = load(task / "model.json")
    if prepare_numerical_input(document) != document:
        raise ValueError("Numerical input must already be the physical-only view.")
    policy = json.loads(files["policy.json"])
    validate_policy(policy)
    if 'research.json' in files:
        validate_research(json.loads(files['research.json']), for_research=True)
    if "history.json" in files:
        history = json.loads(files["history.json"])
        validate_history(history, document, for_research=True)
        if check_frames and 'frames.json' in present:
            frames = json.loads(read_file(task, 'frames.json'))
            expected = storage.frame_references(history)
            if not isinstance(frames, dict) or set(frames) - set(expected):
                raise ValueError('A retained frame is outside the bound original history.')
            for key, owner in frames.items():
                for ref in expected[key]:
                    read_file(owner, ref['resource'], ref, check_only=True)
        if check_frames and 'frames' in present:
            if (task / 'frames').is_symlink() or not (task / 'frames').is_dir():
                raise ValueError('Historical frames must be a private directory.')
            expected = {'s%04d/' % ordinal + ref['resource']: ref
                        for ordinal, study in enumerate(history['studies'], 1) for ref in study['raw_arrays']}
            for path in (task / 'frames').rglob('*'):
                if path.is_symlink() or not (path.is_dir() or path.is_file()) or path.is_file() and path.stat().st_nlink != 1:
                    raise ValueError('Historical frames must be private regular files.')
                if path.is_file():
                    name = path.relative_to(task / 'frames').as_posix()
                    if name not in expected:
                        raise ValueError('A retained frame is outside the bound original history.')
                    read_file(task / 'frames', name, expected[name], check_only=True)
    return files


def check_invocation_root(run_root, task_root, execution=None, context=None, *, extra_outputs=()):
    """Shared host/worker preflight before either creates invocation files.

    Only location metadata is needed. The worker performs the ordinary task,
    checkpoint and scientific-byte checks when it actually consumes them.
    """
    if not run_root or not task_root:
        raise ValueError("A fresh numerical run and prepared input are required.")
    for relative in ('numerical', 'worker/ledger.json', 'worker/numerical-root.json'):
        destination = Path(run_root)/relative
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
    owners = storage.task_owners(task_root, frames=context is None)
    if context is not None:
        owners.update(storage.study_owners(context))
    if execution is not None:
        from autotqft.realization.numerical_jobs import connection_owners
        owners.update(connection_owners(execution))
    for output in (run_root, *extra_outputs):
        storage.require_external_output(output, owners)


class Session:
    """Fresh, finite resource catalogue; outputs are append-only until freezing."""

    def __init__(self, run_root, task_root, execution=None, context=None):
        from autotqft.realization.resource_read import checked_reader
        read_file = checked_reader()
        # A continuation shares scientific data, never another invocation's
        # ledger or context. Reject collisions before acquiring or writing it.
        check_invocation_root(run_root, task_root, execution=execution, context=context)
        inputs = task_inputs(task_root, check_frames=context is None, reader=read_file)
        Path(run_root).mkdir(parents=True, exist_ok=True)
        self.document = load(Path(task_root) / "model.json")
        self.policy = json.loads(inputs["policy.json"])
        self.history = json.loads(inputs["history.json"]) if "history.json" in inputs else None
        self.root = Path(run_root) / "numerical"
        self.mps_inputs = {}  # Frozen compute inputs, never model-supplied paths.
        self.retained_roots = {}  # Compute-side frozen archives; no new physical identifiers.
        restored = None
        if context is not None:
            from autotqft.realization.study_handoff import reopen_numerical
            self.root = storage.study_root(context)
            self._writer = storage.writer(self.root)
            try:
                checkpoint = read_file(context, 'worker/ledger.json')
                storage.check_current(self.root, checkpoint)
                restored = reopen_numerical(context, self.document, stage="research", reader=read_file)
                if restored['ledger_binding'] != binding(checkpoint):
                    raise ValueError('The research checkpoint changed during continuation.')
                if restored["input_bindings"] != {name: binding(raw) for name, raw in inputs.items()}:
                    raise ValueError("Research continuation requires the original physical task and policy.")
                prior = json.loads(checkpoint)["numerical_study"]
                if any(not job.get("collection") for job in prior.get("jobs", {}).values()) and execution is None:
                    raise ValueError("Uncollected experiments need their original C connection for continuation.")
                storage.recover(self.root, prior)
                storage.write_json(Path(run_root)/'worker/numerical-root.json', str(self.root))
            except BaseException:
                self.close()
                raise
        else:
            self.root.mkdir(exist_ok=False)
            self._writer = storage.writer(self.root)
        self.resources = {}
        self.experiments = {}
        self.runs = {}
        # Process-local allocation history, not retained numerical states or a
        # research checkpoint. Fresh/C analysis workers start with no solver
        # workspace, even when they consume original completed archives.
        self.frozen = False
        self.ledger = {"input_bindings": {}, "plans": [], "runs": [], "analysis": None}
        self.executor = None
        self.jobs = {}
        for name, raw in inputs.items():
            if restored is None:
                self.store("inputs/" + name, raw)
            self.ledger["input_bindings"][name] = binding(raw)
        if self.history:
            # These read-only views come from the bound history input. They are
            # not new numerical outputs and do not follow upstream paths.
            for ordinal, study in enumerate(self.history["studies"], 1):
                for name, text in study["files"].items():
                    self.resources["history/s%04d/" % ordinal + name] = text.encode()
            if restored is None:
                if (Path(task_root)/'frames.json').exists():
                    storage.write_json(self.root/'storage.json', {'frames': json.loads((Path(task_root)/'frames.json').read_bytes())})
                else:
                    sources = storage.frame_sources(task_root, self.history, directory='frames')
                    storage.retain_frames(self.root, self.history, sources, reader=read_file)
        if restored is not None:
            self.resources.update(restored["files"])
            self.ledger = deepcopy(prior)
            # A pause ends an invocation, not the study or its durable jobs.
            # The original invocation retains its reason in its checkpoint.
            self.ledger.pop("research_pause", None)
            if restored["request_errors"]:
                # Keep inherited request failures separate from this worker's
                # new errors. Repeated continuation must not recount them.
                self.ledger["prior_request_errors"] = deepcopy(restored["request_errors"])
            for ref in prior["plans"]:
                request = json.loads(self.resources[ref["resource"]])
                document = json.loads(self.resources[request["model"]["resource"]])
                self.experiments[request["plan"]] = (document, request)
            self.runs = {row["plan"]: row for row in self.ledger["runs"]}
        if execution is not None:
            from autotqft.realization.numerical_jobs import connect
            connect(self, execution, inputs)
        if "inputs/model.md" not in self.resources:
            self.store("inputs/model.md", render(interpret(self.document), resolved=True).encode("utf-8"))

    def store(self, key, raw):
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        # Model tools cannot create links. This also refuses a replaced output
        # directory; deployment permissions still protect against host writers.
        if any(p.is_symlink() for p in (self.root, path.parent, path)):
            raise ValueError("Numerical artifact path is not private.")
        if key in self.resources:
            raise ValueError('A retained numerical resource cannot be overwritten.')
        storage.preserve_uncommitted(self.root, key)
        with storage.writing(path) as temporary:
            temporary.write_bytes(raw)
        self.resources[key] = bytes(raw)
        return {"resource": key, **binding(raw)}

    def store_arrays(self, key, **arrays):
        """Stream original arrays to disk; the text catalogue retains no NPZ bytes."""
        from autotqft.realization.numerical_precision import require_double_dtype
        for name, array in arrays.items():
            require_double_dtype(array.dtype, "Archived " + name, real=name == "energies")
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        if any(p.is_symlink() for p in (self.root, path.parent, path)):
            raise ValueError("Numerical artifact path is not private.")
        if path.exists():
            raise ValueError('A retained state array cannot be overwritten.')
        with storage.writing(path) as temporary:
            with temporary.open('wb') as stream:
                np.savez(stream, **arrays)
        return self.file_reference(key)

    def file_reference(self, key):
        """Bind a generated binary artifact without loading it into the text catalogue."""
        if self.root.is_symlink():
            raise ValueError('Numerical artifact root is not private.')
        return {'resource': key, **file_binding(self.root / key)}

    def mutable(self):
        if getattr(self, '_writer', None) is not None and self._writer.closed:
            raise ValueError('The numerical writer has been released.')
        if self.frozen:
            raise ValueError("Analysis is frozen; further studies require a fresh session.")
        if self.ledger.get("research_pause") is not None:
            raise ValueError("Research is paused; continue from this invocation's checkpoint.")

    def close(self):
        if getattr(self, '_writer', None) is not None:
            self._writer.close()

    def measurement_key(self):
        # A detached calculation carries a sparse subset of original source
        # IDs. Allocate after those IDs, not after the subset's length.
        indices = [int(m[1]) for name in self.resources
                   if (m := re.fullmatch(r'measurements/m([0-9]+)\.json', name))]
        return 'measurements/m%04d.json' % (max(indices, default=0)+1)

    def __del__(self):
        self.close()

    def experiment_budget(self):
        """Derive solve commitments from frozen requests, not outcome labels.

        An unavailable preflight never enters a solver. A ready experiment
        reserves one slot on run/submission, including while C awaits resources;
        otherwise concurrent submissions could exceed the authorized count.
        Runtime failures remain charged. Reconnection and collection reuse the
        same slot without adding a mutable counter or rewriting old records.
        """
        selected = set(self.runs) | (set(self.jobs) & set(self.experiments))
        committed = sum(self.experiments[key][1]['availability'] == 'ready' for key in selected)
        return {'max_runs': self.policy['max_runs'], 'committed_runs': committed,
                'remaining_runs': max(0, self.policy['max_runs'] - committed),
                'preflight_nonresults': len(selected) - committed,
                'scope': 'Ready runs and submitted ready jobs each commit one solve slot, including waiting jobs and runtime failures. Preflight nonresults consume none; resubmission and collection reuse the same slot.'}


@verb()
def describe(params, session):
    """List physical inputs, numerical policy, resources and selected capabilities."""
    from autotqft.realization.numerical_jobs import authorization
    research = json.loads(session.resources.get('inputs/research.json', b'null'))
    frames = {}
    if session.history:
        references = storage.frame_references(session.history)
        sources = storage.frame_sources(session.root, session.history)
        for key, refs in references.items():
            supplied = key in sources
            available = supplied and all((sources[key]/ref['resource']).is_file() for ref in refs)
            frames[key] = {'states_available': available,
                **({} if available else {'unavailable_reason':
                   'supplied_state_files_missing' if supplied else 'states_not_supplied'})}
            if supplied and any(ref['resource'] in storage.omitted_arrays(sources[key]) for ref in refs):
                frames[key] = storage.state_availability(sources[key], refs[0])
    return {"role": "numerical", "policy": deepcopy(session.policy),
            "execution_authorization": authorization(session),
            'frames': [{'plan': key, **storage.state_availability(experiment(session, key).root, row['arrays'])}
                       for key, row in session.runs.items() if row.get('arrays')],
            "experiment_budget": session.experiment_budget(),
            "research": research_context(session.ledger['input_bindings'], session.history, research=research),
            'research_question': research['question'] if research else None,
            'research_resources': [{'resource': 'inputs/research.json', 'json_path': ['resources', name],
                                    'kind': row['kind'], 'text_characters': len(row['text'])}
                                   for name, row in research['resources'].items()] if research else [],
            "resources": ([{"resource": key, **binding(raw), "readable_as_text": True}
                           for key, raw in session.resources.items()] +
                          [{**deepcopy(row["arrays"]), "readable_as_text": False}
                           for row in session.runs.values() if row.get("arrays")]),
            "capability": {"method": "dense_iterative_ed_and_finite_mps", "local_spaces": "finite",
                           'dmrg': 'Explicit method=dmrg with native mps_options and a product seed or initial_experiment_id from a retained MPS of the identical physical model/sector; optional orthogonal_experiment_ids supplies explicit retained MPS constraints for native projected DMRG, with final overlaps and no level-index guarantee. measure supports products (with candidate_experiment_ids for full operator matrices and connected contrasts), prefix or explicit-region entanglement, KP/LW tee, candidate_experiment_ids for MES or physical actions, mes_bases alone for products, entropy, TEE or overlap/action reuse, plus mps_comparison without qs. Each measurement declares exactly one source selector. Candidates must share the physical model/native sector; they do not certify multiplicity. Physical actions accept explicit graded permutations and contiguous parity-even charge-preserving unitary gates. Memory requirements include increased MPS bonds. No ground-space, gap or TQFT certification.',
                           "basis": "geometry-owned product order; full or explicit conserved-sector coordinates",
                           "symmetry_reduction": "verified additive integer charges, product parity and ordinary translations along declared periodic lattice axes; invariance of the actual Hamiltonian is checked",
                           "sector_selection": "create_experiment.sector supplies charges (kind and local_values in physical factor order), one label per charge, and optional translation axes/momenta; charges and label may be empty for momentum alone; all other sectors remain unsolved",
                           "sector_comparison": "compare_sectors joins saved spectra of one physical Hamiltonian and accounts for every nonempty joint sector; optional charge_label restricts the claim to those fixed charges; it does not solve omitted sectors or select a manifold",
                           "measurements": ["local", "local_regions", "products", "entanglement", "tee", "mes", "modular_s", "mapping_class", "transport", "chern", "mps_comparison", "ed_overlap", "energy_variance"],
                           "modular_routes": "Complementary noncontractible MES cuts can supply finite S overlap data without a square torus or a rotation symmetry. Three-cut extraction needs explicitly justified cycle relations and correspondence. A physical mapping-class action needs an implemented lattice operation, its homology and subspace leakage checks. A rotation supplying S does not by itself supply T. Assess these routes on retained states before requiring a new size; supported geometry does not guarantee an accurate state or result.",
                           "mps_energy_variance": "Optional native centered double-MPO contraction with a cost estimate and signed roundoff diagnostics. No full ket. Small variance also occurs for excited states and does not certify target-observable convergence; energy and selected-observable refinement comparisons remain separate.",
                           "state_selection": "Explicit orthonormal coefficients in one retained ED prefix, or a saved MES basis for products, entanglement, TEE and modular measurements. MES reuse preserves original coordinates and finite nonorthogonality; ordinary products and entropy need no boundary-cycle claim.",
                           "quality": "exact Hamiltonian Hermiticity; ED returned-pair checks and complete/partial spectral coverage; DMRG variational, sweep/truncation and canonical-form diagnostics without a ground-space certificate",
                           "limits": "Empirical partial-window stability does not establish lowest-index coverage; no infinite-space projection, supplied-code execution or phase classifier"},
            "history": [{"study": "s%04d" % ordinal,
                         "analysis_resource": "history/s%04d/" % ordinal + study["analysis"]["resource"],
                         "attempts": deepcopy(study["attempts"]),
                         "frames": [{"plan": "history/s%04d/" % ordinal + row['plan'],
                                     **frames.get('history/s%04d/' % ordinal + row['plan'],
                                         {'states_available': False, 'unavailable_reason': 'states_not_supplied'})}
                                    for row in study['attempts'] if row['status'] == 'computed']}
                        for ordinal, study in enumerate(session.history["studies"] if session.history else [], 1)],
            "jobs": deepcopy(session.ledger.get("jobs", {})),
            "prior_request_errors": deepcopy(session.ledger.get("prior_request_errors", [])),
            "persistent_experiments": session.executor is not None,
            "research_pause": deepcopy(session.ledger.get("research_pause")),
            "analysis_frozen": session.frozen}


@verb({"reason": TEXT, "resources": {"type": "array", "items": TEXT, "uniqueItems": True}}, ("reason",))
def pause(params, session):
    """End this research invocation without a completed analysis or changing jobs.

    Use for a justified pause, including no useful executable experiment.
    Pending computations retain their executor, request and collection state.
    Continue through the existing numerical-context interface when warranted.
    This is an operational disposition, never a phase or feasibility verdict.
    """
    session.mutable()
    if not params["reason"].strip():
        raise ValueError("State why research is paused and what would warrant continuation.")
    references = []
    for index, key in enumerate(params.get("resources", [])):
        if key not in session.resources:
            raise ValueError("Pause evidence must name an available retained text resource; "
                             + f"resources[{index}] is not registered. Use describe.resources entries with "
                             "readable_as_text=true; live jobs remain available through inspect/progress.")
        references.append({"resource": key, **binding(session.resources[key])})
    record = {"reason": params["reason"], "evidence": references}
    session.ledger["research_pause"] = record
    return {"status": "research_paused", **deepcopy(record),
            "scope": "No completed analysis or scientific verdict; existing jobs are unchanged."}


@verb()
def guide(params, session):
    """Describe available operations without selecting the next experiment."""
    return {"next": None, "analysis_frozen": session.frozen,
            "experiment_budget": session.experiment_budget(),
            "pending_plans": [p for p in session.experiments if p not in session.runs],
            "attempts": [{"plan": p, "status": r["status"]} for p, r in session.runs.items()],
            "operations": [] if session.frozen else ["create_experiment", "run", "submit", "estimate_measurement", "measure", "analyze_correlations", "compare_measurements", "compare_sizes", "compare_sectors", "analyze"],
            "scope": "The numerical agent selects experiments and observations; a nonresult does not end independent research."}


def execution_job(session, experiment_id=None, job=None):
    if job is not None:
        if experiment_id is not None:
            raise ValueError('Select a submitted experiment or a job, not both.')
        found = next((item for item in session.jobs.values() if item.job == job), None)
        if found is None:
            raise ValueError('Select a job submitted by this numerical study.')
        return found
    if experiment_id is None and len(session.jobs) == 1:
        return next(iter(session.jobs.values()))
    if experiment_id in session.jobs:
        return session.jobs[experiment_id]
    raise ValueError("Select one submitted experiment for this operation.")


@verb({"plan": TEXT, "job": TEXT, "threads": POSITIVE_INT, "memory_bytes": MEMORY_ESTIMATE,
       "wall_seconds": {"type": "number", "exclusiveMinimum": 0},
       "review_after_seconds": {"type": "number", "exclusiveMinimum": 0}})
def submit(params, session):
    """Submit a solve experiment or retained measurement; reuse a job identity for retries."""
    session.mutable()
    from autotqft.realization.numerical_jobs import submit_experiment, submit_measurement
    if len({'plan', 'job', 'measurement'} & set(params)) != 1:
        raise ValueError('Select one experiment, measurement request, or previously submitted job.')
    if 'job' in params:
        if set(params)-{'job', 'memory_bytes'}:
            raise ValueError('A submitted job only accepts a revised memory requirement before dispatch.')
        return execution_job(session, job=params['job']).submit(memory_bytes=params.get('memory_bytes'))
    if 'measurement' in params:
        return submit_measurement(session, params['measurement'], {k: v for k, v in params.items() if k != 'measurement'})
    return submit_experiment(session, params["plan"], {k: v for k, v in params.items() if k != "plan"})


@verb({"plan": TEXT, "job": TEXT, "include_control_history": {
    "type": "boolean", "description": "Include all earlier applied reviews; default returns the latest review, all interventions and unresolved or failed reviews."}})
def inspect(params, session):
    """Read job progress and control outcomes; observation failure does not stop computation."""
    history = params.get("include_control_history", False)
    if session.executor is not None and not ({"plan", "job"} & params.keys()):
        from autotqft.realization.numerical_execution import LocalExecution
        from autotqft.realization.numerical_jobs import authorization
        jobs = {key: job.inspect(include_control_history=history) for key, job in session.jobs.items()}
        try:
            resources = LocalExecution(session.executor["config"]["pool"]).resources()
        except (OSError, ValueError, subprocess.SubprocessError):
            resources = {'status': 'unavailable', 'reason': 'execution_resources_unavailable',
                         'scope': 'Job observations remain usable. Submission still checks current capacity; no free resources are inferred.'}
        return {"jobs": jobs, "resources": resources, "execution_authorization": authorization(session)}
    return execution_job(session, params.get("plan"), params.get('job')).inspect(include_control_history=history)


@verb({"plan": TEXT, "job": TEXT, "stage": {"type": "integer", "minimum": 0},
       "offset": {"type": "integer", "minimum": 0, 'description':
           'Start at 0, then use the previous progress.next_offset for the same job and stage. '
           'This is a complete-line byte cursor, not read.offset or inspect.logs.byte_count.'}})
def progress(params, session):
    """Read numerical log events with byte pagination; resume at next_offset.

    Inspect all new pages, including initialization and earlier stages, when
    reviewing a job. Native candidate residual samples are not full-frame
    convergence or coverage checks. An unparsed line is explicitly counted;
    raw operator logs remain retained, without exposing host paths to this role.
    """
    return execution_job(session, params.get("plan"), params.get('job')).progress(stage=params.get("stage", 0), offset=params.get("offset", 0))


@verb({"plan": TEXT, "job": TEXT, "action": {"type": "string", "enum": ["stop", "cancel", "review"],
       "description": "review records observations and schedules the next review without changing computation. Before dispatch, stop withdraws the unstarted attempt and retains a collectible operational nonresult. For running work, stop requests a safe return: a cooperating finite-DMRG worker returns its current MPS after the next completed native sweep check and ordinary cleanup; other workers finish their stage. Collect and inspect termination_reason and state quality before a warm start. cancel terminates the owned process group without promising a recoverable current MPS. Neither action establishes convergence or partial-iteration resume."},
       "observed_at": {"type": "number"},
       "review_notes": TEXT,
       "review_after_seconds": {"type": "number", "exclusiveMinimum": 0}}, ("action", "observed_at"))
def control(params, session):
    """Review, stop safely (DMRG can retain its current MPS), or cancel; bind observed_at.

    Repeating the same action and observed_at reconciles the same intervention.
    A review records evidence and the next decision in review_notes, including
    elapsed waiting time, requirements and independent work for prepared jobs.
    It may choose the next interval (otherwise the prepared cadence), even without
    new output, and never changes computation. Confirm producer initialization after dispatch;
    process launch alone does not establish successful numerical initialization.
    Exceeding memory/time estimates does not itself justify stop/cancel. Assess
    actual numerical progress and configuration; elapsed time is not convergence.
    Before dispatch, stop withdraws the attempt without running a solver. Record
    the reason in review_notes, collect the operational nonresult, and retain the
    unresolved question for later research; existing scientific results remain.
    Stop lets a cooperating finite-DMRG worker finish the next native sweep
    check, perform ordinary cleanup and retain its current MPS; other workers
    finish their current stage. Inspect the producer's termination_reason and
    collected state before requesting a warm-start experiment. Cancel terminates
    the owned process group and does not promise a recoverable current MPS.
    No control establishes convergence or supports partial-iteration resume.
    """
    return execution_job(session, params.get("plan"), params.get('job')).control(params["action"], params["observed_at"],
                                          params.get("review_after_seconds"), params.get("review_notes"))


@verb({"plan": TEXT, "job": TEXT})
def collect(params, session):
    """Collect original computation and return its registered scientific references.

    Read record.resource for a solve's summary and state references, or
    measurement.resource for an observation. Repeated collection and restored
    collections expose the same references without recomputing science.
    Execution completion is separate from numerical quality or interpretation.
    """
    job = execution_job(session, params.get("plan"), params.get('job'))
    result = job.collect(session)
    if job.experiment_id is not None:
        record = session.runs[job.experiment_id]
        result.update(status=record['status'],
                      record={key: record[key] for key in ('resource', 'sha256', 'byte_count')})
    else:
        provenance = json.loads(session.resources[job.ledger['source']['resource']])
        if ref := provenance.get('measurement'):
            result['measurement'] = deepcopy(ref)
    return result


@verb({"resource": TEXT, "offset": {"type": "integer", "minimum": 0},
       "characters": POSITIVE_INT,
       "keys_only": JSON_KEYS, "json_path": JSON_SELECTION,
       "json_paths": {**JSON_SELECTIONS, "description": JSON_SELECTIONS['description'] +
           " The numerical response shares an 8000-character page allowance across the selected paths, reusing unused space from short values; follow each next_offset for the complete value."}}, ("resource",))
def read(params, session):
    """Read registered text or exact JSON fields, with complete pagination.

    json_path selects one value; json_paths selects up to eight values in one
    resource. Each selection retains its original binding and continuation.
    Selection is navigation, not a summary of omitted evidence. Filesystem
    paths and indirect links are never followed. Select exact resource IDs from
    returned references or describe.resources with readable_as_text=true.
    Binary states are inputs to measurements, not text resources.
    """
    key = params["resource"]
    if key not in session.resources or key.endswith((".npz", ".h5")):
        raise ValueError("Unknown or non-text resource; select an exact resource with readable_as_text=true from describe. "
                         "Binary states are used through measure; live jobs through inspect/progress.")
    # Keep one shared text budget without wasting short selections' unused space.
    # Every shortened selection exposes its own continuation; none is sampled.
    return {"resource": key, **text_page(session.resources[key], params,
        default_characters=PAGE_CHARACTERS, max_characters=PAGE_CHARACTERS,
        total_characters=PAGE_CHARACTERS)}


def normalize_instance(base, instance, max_cells):
    """Bind an instance without expanding a shape refused by cell preflight.

    A refused shape is research intent, not a claim that the model is defined
    on that geometry. Its parameters are checked on the supplied input shape;
    no finite operator, dimension or successful execution is attributed to it.
    """
    shape = instance.get("shape")
    if (not isinstance(shape, list) or len(shape) != len(base["instance"]["shape"]) or
            any(type(n) is not int or n < 1 for n in shape) or
            set(instance) != set(base["instance"]) or
            set(instance.get("parameters", {})) != set(base["instance"].get("parameters", {}))):
        raise ValueError("The numerical instance changed its spatial or parameter declaration.")
    refused = math.prod(shape) > max_cells
    document = deepcopy(base)
    document["instance"] = deepcopy(instance)
    if refused:
        document["instance"]["shape"] = base["instance"]["shape"]
    document = prepare_numerical_input(document)
    if refused:
        document["instance"]["shape"] = deepcopy(shape)
    return document, refused


@verb({"shape": {"type": "array", "minItems": 1, "items": POSITIVE_INT},
       "periodic": {"type": "array", "minItems": 1, "items": {"type": "boolean"}},
       "instances": {"type": "array", "minItems": 1, "uniqueItems": True, "items": {
           "type": "object", "additionalProperties": False, "required": ["shape"],
           "properties": {"shape": {"type": "array", "minItems": 1, "items": POSITIVE_INT},
                          "periodic": {"type": "array", "minItems": 1, "items": {"type": "boolean"}}}}},
       "parameters": {"type": "object", "additionalProperties": True},
       "method": {"type": "string", "enum": ["auto", "dense", "matrix_free", "sparse", "dmrg"]},
       "mps_options": MPS_OPTIONS_SCHEMA, "seed": {'type': 'integer', 'minimum': 0},
       "initial_plan": TEXT,
       "orthogonal_plans": {'type': 'array', 'minItems': 1, 'uniqueItems': True, 'items': TEXT},
       "sector": SECTOR_SCHEMA,
       "memory_bytes": MEMORY_ESTIMATE,
       "quality_tolerance": {"type": "number", "exclusiveMinimum": 0, 'description':
           'ED numerical accuracy requirement for returned-pair residual and Gram checks. '
           'An experiment override can tighten the supplied study requirement. '
           'It is not a physical multiplet splitting, observable difference or TQFT comparison tolerance.'},
       "low_energy": LOW_ENERGY_SCHEMA,
       "reason": TEXT})
def create_experiment(params, session):
    """Create one experiment or a scan sharing parameters and solver policy.

    A scan expands into ordinary independent experiments. It neither executes jobs
    nor freezes subsequent experiment choices or requires every size to finish.
    """
    session.mutable()
    if "instances" in params:
        if "shape" in params or "periodic" in params:
            raise ValueError("Use instances or a single shape/periodic declaration.")
        shared = {k: v for k, v in params.items() if k != "instances"}
        instances, seen = [], set()
        # Validate the complete input before retaining any experiment. Equivalent
        # omitted/explicit boundary declarations are duplicate instances too.
        for item in params["instances"]:
            instance = deepcopy(session.document["instance"])
            instance.update(item)
            instance["parameters"].update(shared.get("parameters", {}))
            normalized, _ = normalize_instance(session.document, instance, session.policy["max_cells"])
            identity = encoded(normalized["instance"])
            if identity in seen:
                raise ValueError("A shared scan must contain distinct physical instances.")
            seen.add(identity)
            instances.append(item)
        records = [_create_experiment({**shared, **item}, session) for item in instances]
        return {"plans": records, "plan_count": len(records),
                "scope": "shared numerical policy; independent ordinary experiments"}
    return _create_experiment(params, session)


def _create_experiment(params, session):
    dmrg = params.get('method') == 'dmrg'
    if (dmrg and any(k in params for k in ('low_energy', 'quality_tolerance')) or
            not dmrg and any(k in params for k in ('mps_options', 'seed', 'initial_plan', 'orthogonal_plans'))):
        raise ValueError('Use ED spectral options or explicit native DMRG options for the selected method.')
    if 'initial_plan' in params and 'seed' in params:
        raise ValueError('Select a retained MPS or a new product-start seed.')
    if params.get('initial_plan') in params.get('orthogonal_plans', []):
        raise ValueError('The initial MPS must differ from every explicitly excluded reference.')
    document = deepcopy(session.document)
    for key in ("shape", "periodic"):
        if key in params:
            document["instance"][key] = params[key]
    if "parameters" in params:
        known = set(document["instance"].get("parameters", {}))
        if not set(params["parameters"]) <= known:
            raise ValueError("Only declared physical parameters may be changed.")
        document["instance"].setdefault("parameters", {}).update(params["parameters"])
    document, refused = normalize_instance(session.document, document["instance"], session.policy["max_cells"])
    dimension = None if refused else interpret(document).dimension
    availability = ("cell_budget_exceeded_before_expansion" if refused else
                    "infinite_local_space_requires_projection" if dimension is None else
                    "dimension_budget_exceeded" if not dmrg and dimension > session.policy["max_dimension"] and 'sector' not in params else "ready")
    key = "p%04d" % (max((int(k[1:]) for k in session.experiments), default=0) + 1)
    model_ref = {"resource": "plans/" + key + "/model.json", **binding(encoded(document))}
    record = {"plan": key, "model": model_ref, "instance": document["instance"],
              "dimension": dimension, "method": "complete_dense_reference",
              "availability": availability, "reason": params.get("reason", "Evaluate the declared physical instance."),
              "policy_binding": session.ledger["input_bindings"]["policy.json"]}
    effective = deepcopy(session.policy)
    if "low_energy" in params:
        effective["low_energy"] = params["low_energy"]
    if 'quality_tolerance' in params:
        quality = params['quality_tolerance']
        if quality > session.policy['quality_tolerance']:
            raise ValueError('The experiment quality tolerance may only tighten the study requirement.')
        effective['quality_tolerance'] = record['quality_tolerance'] = quality
    if 'memory_bytes' in params:
        memory = params.get('memory_bytes')
        effective['memory_bytes'] = record['memory_bytes'] = memory
        if 'low_energy' in effective and 'low_energy' not in params:
            effective['low_energy']['memory_bytes'] = memory
    validate_policy(effective)
    if availability == "ready":
        initial = None
        constraints = []
        if 'initial_plan' in params:
            initial = retained_mps(session, params['initial_plan'], effective.get('memory_bytes'))
            source = experiment(session, params['initial_plan']).record
            record['initial_state'] = {'plan': params['initial_plan'],
                'source_run': experiment_reference(params['initial_plan'],
                    {k: source[k] for k in ('resource', 'sha256', 'byte_count')}),
                'arrays': experiment_reference(params['initial_plan'], source['arrays'])}
        if 'orthogonal_plans' in params:
            record['orthogonal_states'] = []
            for previous in params['orthogonal_plans']:
                constraints.append(retained_mps(session, previous, effective.get('memory_bytes')))
                source = experiment(session, previous).record
                record['orthogonal_states'].append({'plan': previous,
                    'source_run': experiment_reference(previous,
                        {k: source[k] for k in ('resource', 'sha256', 'byte_count')}),
                    'arrays': experiment_reference(previous, source['arrays'])})
        pilots = []
        if not dmrg and "low_energy" in effective and params.get("method") != "dense":
            for previous, result in session.runs.items():
                if result["status"] != "computed" or result.get("low_energy_archive") or not result.get('prefixes'):
                    continue
                summary = json.loads(session.resources[result["summary"]["resource"]])
                pilots.append({"physical": session.experiments[previous][0], "summary": summary,
                               "references": {field: result[field] for field in ("model", "summary")}})
            for ordinal, study in enumerate(session.history["studies"] if session.history else [], 1):
                for ref in study["runs"]:
                    result = json.loads(study["files"][ref["resource"]])
                    if result["status"] != "computed" or result.get("low_energy_archive") or not result.get('prefixes'):
                        continue
                    references = {field: {**result[field], "resource": "history/s%04d/" % ordinal + result[field]["resource"]}
                                  for field in ("model", "summary")}
                    pilots.append({"physical": json.loads(study["files"][result["model"]["resource"]]),
                                   "summary": json.loads(study["files"][result["summary"]["resource"]]),
                                   "references": references})
        record.update(method_request(document, effective, pilots, method=params.get("method", "auto"),
            sector=params.get('sector'), mps_options=params.get('mps_options'), seed=params.get('seed', 0),
            initial=initial, orthogonal_to=constraints, observer=lambda event: numerical_progress(key, event)))
        # The unreduced dimension was checked before expensive compilation.
        # Only an explicit sector changes the dimension to check here.
        if not dmrg and 'sector' in params and record['dimension'] is not None and record['dimension'] > session.policy['max_dimension'] and record['availability'] == 'ready':
            record['availability'] = 'dimension_budget_exceeded'
        if record["method"] in {"matrix_free_low_energy", "iterative_low_energy"}:
            record["allow_empirical_observables"] = effective["low_energy"].get("allow_empirical_observables", False)
    if session.executor is not None:
        from autotqft.realization.numerical_jobs import execution_estimate, computation_inputs
        estimate = execution_estimate(record, computation_inputs(session.executor['inputs']))
        if estimate is not None:
            record['execution_resource_estimate'] = estimate
    session.store(model_ref["resource"], encoded(document))
    ref = session.store("plans/" + key + "/request.json", encoded(record))
    session.experiments[key] = (document, record)
    session.ledger["plans"].append(ref)
    return {**record, **ref}


@verb({"plan": TEXT}, ("plan",))
def run(params, session):
    """Execute one frozen experiment and retain its states, spectral scope and all attempts."""
    session.mutable()
    if params["plan"] in session.jobs:
        raise ValueError("This experiment belongs to its persistent job; inspect or collect it.")
    key = params["plan"]
    if key not in session.experiments or key in session.runs:
        raise ValueError("Unknown or already executed experiment.")
    document, request = session.experiments[key]
    if request['availability'] == 'ready' and not session.experiment_budget()['remaining_runs']:
        raise ValueError("The session's authorized solve count is exhausted.")
    prefix = "runs/" + key + "/"
    storage.preserve_uncommitted(session.root, prefix)
    record = {"plan": key, "model": request["model"], "arrays": None}
    partial = request["method"] in {"matrix_free_low_energy", "iterative_low_energy", 'complete_sector_reference'}
    _progress_line("numerical " + key + ": starting " + request['method'])
    if request["availability"] != "ready":
        record.update(status="unavailable", reason=request["availability"])
    else:
        try:
            if request['method'] == 'finite_mps':
                from autotqft.realization import mps
                from autotqft.realization.numerical_execution import stop_requested
                loaded = {}
                for name, reference in mps_input_references(request).items():
                    path = mps_input_path(session, request, name, reference)
                    expected = reference['arrays']
                    if file_binding(path) != {k: expected[k] for k in ('sha256', 'byte_count')}:
                        raise ValueError('The experiment changed its frozen MPS input.')
                    loaded[name] = mps.load_result(path)
                result = mps.solve(document, initial=loaded.pop('initial-state.h5', None),
                    orthogonal_to=list(loaded.values()), **request['solver_options'],
                    stop_requested=stop_requested,
                    observer=lambda event: numerical_progress(key, event))
                path = session.root / prefix / 'state.h5'
                path.parent.mkdir(parents=True, exist_ok=True)
                with storage.writing(path) as temporary:
                    temporary.unlink()  # Native HDF5 creates its file exclusively.
                    result.save(temporary, observer=lambda event: numerical_progress(key, event))
                record['arrays'] = session.file_reference(prefix+'state.h5')
                summary = {**result.summary(), 'physical_binding': binding(encoded(document))}
                record.update(status='computed', summary=session.store(prefix+'spectrum.json', encoded(summary)))
            elif partial:
                from autotqft.realization import low_energy, low_energy_run
                solve = low_energy.solve_sector_dense if request['method'] == 'complete_sector_reference' else low_energy.solve_iterative
                result = solve(document, **request["solver_options"],
                    observer=lambda event: numerical_progress(key, event))
                archive_prefix = prefix + "low-energy/"
                digest = low_energy_run.save(result, session.root / archive_prefix)
                raw = (session.root / archive_prefix / "manifest.json").read_bytes()
                manifest = json.loads(raw)
                record["low_energy_archive"] = {"resource": archive_prefix + "manifest.json", **digest}
                session.resources[archive_prefix + "manifest.json"] = raw
                for name in ("physical.json", "summary.json"):
                    session.resources[archive_prefix + name] = (session.root / archive_prefix / name).read_bytes()
                record["arrays"] = {"resource": archive_prefix + "states.npz", **manifest["files"]["states.npz"]}
                record["summary"] = {"resource": archive_prefix + "summary.json", **manifest["files"]["summary.json"]}
                summary = result.summary()
                spectral = spectral_window.screen(summary, {"multiplet_ratio_max": request["solver_options"].get("ratio_limit", .1)},
                    allow_empirical=request.get("allow_empirical_observables", False))
                record.update(status="computed" if summary["quality"]["status"] == "passed_returned_pair_checks" else "quality_failed",
                              prefixes=session.store(prefix + "prefixes.json", encoded(spectral)))
            else:
                numerical_progress(key, {"phase": "eigensolve_start", "kernel": "numpy_eigh",
                    "representation": "dense", "dimension": request['dimension'], "requested": request['dimension']})
                result = dense_reference.solve(document, max_dimension=session.policy["max_dimension"],
                                               tolerance=request.get('quality_tolerance', session.policy["quality_tolerance"]))
                numerical_progress(key, {"phase": "eigensolve_return", "kernel": "numpy_eigh",
                    "representation": "dense", "returned_count": len(result.energies), "dtype": result.states.dtype.name,
                    "status": result.quality['status'], "coverage": result.quality['coverage'],
                    "maximum_relative_residual": max(result.quality['relative_residuals'], default=0.),
                    "orthonormality_frobenius_error": result.quality['orthonormality_frobenius_error']})
                record["arrays"] = session.store_arrays(prefix + "arrays.npz", hamiltonian=result.matrix,
                                                       energies=result.energies, states=result.states)
                result.costs["estimate"] = dense_reference.storage_estimate(result.model)
                summary = result.summary()
                spectral = spectral_window.screen(summary, {"multiplet_ratio_max": 0.1,
                    **({"subspace_tolerance": request["subspace_tolerance"]} if "subspace_tolerance" in request else {})})
                record.update(status="computed", summary=session.store(prefix + "spectrum.json", encoded(summary)),
                              prefixes=session.store(prefix + "prefixes.json", encoded(spectral)))
            record.update(dimension=summary["dimension"], quality=summary["quality"]["status"], costs=summary["costs"])
        except dense_reference.ReferenceUnavailable as exc:
            record.update(status="unavailable", reason=str(exc))
        except dense_reference.PhysicalCheckFailed as exc:
            record.update(status="physical_check_failed", reason=str(exc))
        except dense_reference.NumericalQualityFailed as exc:
            record.update(status="quality_failed", reason=str(exc))
        except ImportError:
            log_failure()
            record.update(status="unavailable", reason="The selected numerical runtime lacks its optional solver dependency.")
        except Exception:
            # Preserve the admitted attempt, but never return arbitrary backend
            # diagnostics or paths to the model as physical counterevidence.
            log_failure()
            record.update(status="implementation_failure", reason="Finite reference execution failed; inspect the trusted worker log.")
    _progress_line("numerical " + key + ": " + record["status"])
    ref = session.store(prefix + "record.json", encoded(record))
    session.runs[key] = {**record, **ref}
    session.ledger["runs"].append(session.runs[key])
    return session.runs[key]


def experiment(session, key):
    """Resolve a current experiment or a bound history/sNNNN/pNNNN identifier."""
    if key in session.experiments:
        document, request = session.experiments[key]
        root = (storage.collection(session.root, key)[0] / 'numerical' if
                session.ledger.get('jobs', {}).get(key, {}).get('collection') else session.root)
        return SimpleNamespace(document=document, request=request, record=session.runs.get(key),
                               root=session.retained_roots.get(key, root))
    matched = re.fullmatch(r'history/s([0-9]{4})/(p[0-9]+)', key)
    if matched and session.history and 1 <= int(matched[1]) <= len(session.history['studies']):
        study = session.history['studies'][int(matched[1])-1]
        resource = 'plans/' + matched[2] + '/request.json'
        if resource in study['files']:
            request = json.loads(study['files'][resource])
            document = json.loads(study['files'][request['model']['resource']])
            ref = next((r for r in study['runs'] if r['resource'] == 'runs/'+matched[2]+'/record.json'), None)
            record = {**json.loads(study['files'][ref['resource']]), **ref} if ref else None
            return SimpleNamespace(document=document, request=request, record=record,
                                   root=(session.retained_roots[key] if key in session.retained_roots
                                         else storage.frame_root(session.root, key)))
    raise ValueError('Select a current plan or a declared history/sNNNN/pNNNN plan.')


def experiment_reference(key, ref):
    """Qualify an original reference without changing its bytes or hash."""
    if ref['resource'].startswith('history/'):
        return deepcopy(ref)
    matched = re.match(r'history/s[0-9]{4}/', key)
    prefix = matched[0] if matched else ''
    return {**ref, 'resource': prefix+ref['resource']}


def retained_path(session, experiment_id):
    """Resolve only a known run's own physical archive, never a caller path."""
    return experiment(session, experiment_id).root


def retained_state_path(session, experiment_id):
    """Resolve supplied states, distinguishing text-only history from lost evidence."""
    selected = experiment(session, experiment_id)
    if (experiment_id.startswith('history/') and experiment_id not in session.retained_roots and
            experiment_id not in storage.frame_sources(session.root, session.history)):
        raise ValueError('The historical spectrum is readable, but its retained states were not supplied.')
    return storage.state_path(selected.root, selected.record['arrays'], required=True)


def mps_input_references(request):
    """Names of frozen native inputs, preserving the original warm-start path."""
    result = {'initial-state.h5': request['initial_state']} if 'initial_state' in request else {}
    result.update({f'orthogonal-state-{i:04d}.h5': ref
                   for i, ref in enumerate(request.get('orthogonal_states', []))})
    return result


def mps_input_path(session, request, name, reference):
    """Resolve a bound prior result or the compute-side frozen copy, never caller paths."""
    if request['method'] != 'finite_mps':
        raise ValueError('Only finite DMRG accepts retained native MPS inputs.')
    if mps_input_references(request).get(name) != reference:
        raise ValueError('Unknown retained MPS input.')
    initial = reference
    key = request['plan'], name
    if key in session.mps_inputs:
        return session.mps_inputs[key]
    selected = experiment(session, initial['plan'])
    record = selected.record
    if (record is None or record['status'] != 'computed' or selected.request['method'] != 'finite_mps' or
            initial['source_run'] != experiment_reference(initial['plan'],
                {k: record[k] for k in ('resource', 'sha256', 'byte_count')}) or
            initial['arrays'] != experiment_reference(initial['plan'], record['arrays'])):
        raise ValueError('The experiment lost its original retained MPS source.')
    return selected.root / record['arrays']['resource']


def mps_source(session, experiment_id, *, reader=None):
    """Read the scoped metadata and load estimate of a declared MPS artifact."""
    from autotqft.realization import mps
    from autotqft.realization.resource_read import checked_reader
    read_file = reader or checked_reader()
    selected = experiment(session, experiment_id)
    record = selected.record
    if selected.request['method'] != 'finite_mps' or record is None or record['status'] != 'computed':
        raise ValueError('Select a computed finite MPS result.')
    path = retained_state_path(session, experiment_id)
    summary = json.loads(read_file(selected.root, record['summary']['resource'], record['summary']))
    storage = mps.retained_storage(path)
    # Transient planning metadata only; the original scientific summary stays
    # unchanged on disk and is still validated by the existing owning reader.
    summary['_retained_charge_layout'] = storage['charge_layout']
    return selected, summary, 3*storage['retained_bytes']


def resident_overhead(session, runtime_bytes, *, observe_process=True):
    """Count the live worker once, not the sum of previous solver estimates."""
    catalogue = sum(len(raw) for raw in session.resources.values())
    resident = None
    if observe_process:
        try:
            import psutil
            resident = int(psutil.Process().memory_info().rss)
        except Exception:
            pass
    return {'resident_catalogue_bytes': catalogue, 'observed_worker_rss_bytes': resident,
            'resident_overhead_bytes': max(catalogue, (resident or 0)-runtime_bytes)}


def calculation_estimate(session, estimate, experiments):
    """Extend source solves with a selected later stage, without adding peaks."""
    stages = []
    for key in dict.fromkeys(experiments):
        selected = experiment(session, key)
        requirement = selected.request.get('execution_resource_estimate') or selected.request.get('resource_estimate') or {}
        stages.append({'plan': key, 'estimated_peak_bytes': requirement.get('estimated_peak_bytes')})
    estimate['calculation'] = {
        'estimated_peak_bytes': max([estimate['estimated_peak_bytes']] +
            [s['estimated_peak_bytes'] for s in stages if s['estimated_peak_bytes'] is not None]),
        'source_solve_estimates': stages,
        'source_estimates_complete': all(s['estimated_peak_bytes'] is not None for s in stages),
        'aggregation': 'maximum_of_sequential_stage_peaks',
        'scope': 'Source solves followed by this selected measurement/analysis, including its live retained inputs. '
                 'Unknown historical source estimates remain unknown. Concurrent jobs are accounted for by the executor; '
                 'this is not an observed peak or execution limit.'}


def retained_mps(session, experiment_id, memory_bytes, *, reader=None):
    """Load a bound variational result; a prior estimate is not a load limit."""
    from autotqft.realization import mps
    from autotqft.realization.resource_read import checked_reader
    read_file = reader or checked_reader()
    selected = experiment(session, experiment_id)
    record = selected.record
    if selected.request['method'] != 'finite_mps' or record is None or record['status'] != 'computed':
        raise ValueError('Select a computed finite MPS result.')
    path = retained_state_path(session, experiment_id)
    read_file(selected.root, record['summary']['resource'], record['summary'], check_only=True)
    read_file(selected.root, record['arrays']['resource'], record['arrays'], check_only=True)
    result = mps.load_result(path)
    if result.model.document != selected.document or result.diagnostics.get('sector') != selected.request.get('sector'):
        raise ValueError('The retained MPS changed its physical model or sector.')
    return result


def _retained_frame_bytes(session, experiment_id):
    selected = experiment(session, experiment_id)
    if selected.request['method'] == 'finite_mps':
        raise ValueError('Select an ED frame for spectral-prefix measurements; one MPS is not a lowest-k spectrum.')
    path = retained_state_path(session, experiment_id)
    with zipfile.ZipFile(path) as archive:
        return sum(info.file_size for info in archive.infolist()
                   if info.filename in {'energies.npy', 'states.npy', 'physical_indices.npy'})


def retained_frame(session, experiment_id, memory_bytes):
    """Load bound qualified states; explicit physical revalidation is separate."""
    from autotqft.realization.resource_read import read_file
    from autotqft.realization.numerical_precision import require_double_dtype
    selected = experiment(session, experiment_id)
    if selected.request['method'] == 'finite_mps':
        raise ValueError('An MPS is not an ED spectral frame.')
    record, root = selected.record, selected.root
    ref = record["arrays"]
    path = retained_state_path(session, experiment_id)
    if record.get("low_energy_archive"):
        from autotqft.realization.low_energy_run import load_frame
        manifest = json.loads(read_file(root, record["low_energy_archive"]["resource"], record["low_energy_archive"]))
        prefix = record["low_energy_archive"]["resource"].removesuffix("manifest.json")
        if any(record[field] != {"resource": prefix + name, **manifest["files"][name]}
               for field, name in (("arrays", "states.npz"), ("summary", "summary.json"))):
            raise ValueError("The frame differs from its bound producer archive.")
        result, _ = load_frame(path.parent, expected_manifest_sha256=record["low_energy_archive"]["sha256"],
                               memory_bytes=memory_bytes)
        if result.model.document != selected.document:
            raise ValueError("The frame belongs to a different physical experiment.")
        if (result.sector or {}).get('selection') != selected.request.get('sector'):
            raise ValueError('The frame belongs to a different planned conserved sector.')
        return result
    read_file(root, ref["resource"], ref, check_only=True)
    summary = json.loads(read_file(root, record["summary"]["resource"], record["summary"]))
    with np.load(path, allow_pickle=False) as archive:
        if set(archive.files) != {"hamiltonian", "energies", "states"}:
            raise ValueError("Unexpected dense array inventory.")
        energies, states = archive["energies"], archive["states"]
        require_double_dtype(energies.dtype, "Retained energies", real=True)
        require_double_dtype(states.dtype, "Retained states")
    model = interpret(selected.document)
    basis = {"kind": "model_reference_product_basis", "last_factor_varies_fastest": True,
             "factors": model.geometry.factors,
             "local_dimensions": [model.spaces[s].dimension for s in model.assignment]}
    if (energies.ndim != 1 or len(energies) != model.dimension or summary["dimension"] != model.dimension or
            energies.tolist() != summary["energies"] or states.shape != (model.dimension, len(energies)) or
            not np.all(np.isfinite(energies)) or not np.all(np.isfinite(states)) or
            summary["basis"] != json.loads(encoded(basis)) or
            summary["quality"]["status"] != "passed_finite_matrix_checks" or
            summary["quality"]["coverage"] != "complete_unreduced_finite_product_space"):
        raise ValueError("Retained state shape, energy or quality differs from its source.")
    return SimpleNamespace(model=model, energies=energies, states=states, quality=summary["quality"])


COUNTS = {"type": "array", "minItems": 1, "uniqueItems": True, "items": POSITIVE_INT}
FACTORS = {"type": "array", "uniqueItems": True, "items": {"type": "integer", "minimum": 0}}
PRODUCTS = {"type": "array", "minItems": 1, "items": {
    "type": "object", "additionalProperties": False, "required": ["operators"], "properties": {
        "operators": {"type": "array", "minItems": 1, "items": {
            "type": "object", "additionalProperties": False, "required": ["factor_index", "operator"],
            "properties": {"factor_index": {"type": "integer", "minimum": 0}, "operator": TEXT}}},
        "connected_split": {"type": "integer", "minimum": 1}}}}
STATE_COEFFICIENTS = {"type": "object", "additionalProperties": False, "required": ["real", "imaginary"],
    "properties": {k: {"type": "array", "minItems": 1, "items": {"type": "array", "minItems": 1,
        "items": {"type": "number"}}} for k in ("real", "imaginary")}}


ACTION_CONVENTION = ("Apply steps to ket columns in listed order. For factor_permutation, "
                     "destination factor i receives source factor order[i]; invert an old-to-new site map before supplying it.")


MEASUREMENT_PROPERTIES = {"plan": TEXT, "kind": {"type": "string", "enum": ["local", "local_regions", "entanglement", "products", "tee", "mes", "modular_s", "mapping_class", "transport", "chern", "mps_comparison", "ed_overlap", "energy_variance"]}, "qs": {
           **COUNTS, "description": "Retained ED prefix sizes, not individual state indices. TEE, MES, modular/action, transport and Chern requests select exactly one q; compare different q in separate requests. Native MPS and saved MES source selectors determine their own span; omit qs there, except for an ED-overlap comparison."},
       "other_plan": TEXT,
       "candidate_plans": {'type': 'array', 'minItems': 1, 'uniqueItems': True, 'items': TEXT},
       "energy_tolerance": {'type': 'number', 'exclusiveMinimum': 0, 'description':
           'For mps_comparison: empirical absolute energy difference in the model energy unit, '
           'not per-site energy or a native DMRG stopping criterion.'},
       "observable_tolerance": {'type': 'number', 'exclusiveMinimum': 0, 'description':
           'For mps_comparison: empirical absolute difference of selected product expectations '
           'in their supplied operator normalization; not a state or observable error bound.'},
       "sector_analysis": TEXT,
       "factor_indices": FACTORS,
       "pairs": {"type": "array", "items": {**FACTORS, "minItems": 2, "maxItems": 2}},
       "regions": {"type": "array", "minItems": 1, "items": {**FACTORS, "minItems": 1},
           "description": "Physical factor sets; members are canonicalized in chain order. Outer region order is preserved, including A/B/C for TEE. This does not reorder operator words or gate supports."},
       "products": PRODUCTS,
       "correlation_operators": {'type': 'array', 'minItems': 1, 'items': PRODUCTS['items']['properties']['operators']['items']},
       "state_coefficients": STATE_COEFFICIENTS,
       "construction": {'type': 'string', 'enum': ['kitaev_preskill', 'levin_wen']},
       "mes_options": {'type': 'object', 'additionalProperties': False, 'required': ['starts', 'seed'],
           'properties': {'starts': {'type': 'integer', 'minimum': 2}, 'seed': {'type': 'integer', 'minimum': 0},
               'max_iterations': POSITIVE_INT, 'tolerance': {'type': 'number', 'exclusiveMinimum': 0, 'exclusiveMaximum': 1,
                   'description': 'MES optimizer stopping and normalized-gradient tolerance; does not relax input-state, direct-purity, curvature, rank or orthogonality checks.'}}},
       "boundary_cycle": {'type': 'array', 'minItems': 2, 'maxItems': 2, 'items': {'type': 'integer'},
           'description': 'Oriented primitive winding of the entanglement boundary in the torus period-generator basis. '
               'A strip restricted along x and wrapping y has cycle [0,1] or [0,-1]. '
               'The ordered pair for modular_s must have intersection +1. '
               'Correspondence between the region and the declared cycle is a physical input, not verified by this field.'},
       "mes_bases": {'type': 'array', 'minItems': 1, 'maxItems': 3,
           'description': 'Select one saved MES basis for products, entanglement, TEE or a physical mapping action; modular_s uses two or three. Omit other source selectors and qs. Products and entropy need no torus boundary cycle. Original normalized rays and finite nonorthogonality are preserved.', 'items': {
           'type': 'object', 'additionalProperties': False, 'required': ['measurement', 'basis_index', 'column_order'],
           'properties': {'measurement': TEXT, 'basis_index': {'type': 'integer', 'minimum': 0},
                          'column_order': {**FACTORS, 'minItems': 1}}}},
       "action": {'type': 'array', 'minItems': 1, 'description': ACTION_CONVENTION +
           ' Gate factor_indices must be strictly increasing, and the matrix uses that tensor-factor order; '
           'native MPS gates additionally require contiguous support. Sorting gate indices alone changes the operation.',
           'items': {'type': 'object', 'additionalProperties': False,
           'properties': {'factor_permutation': FACTORS, 'factor_indices': {**FACTORS, 'minItems': 1},
                          'matrix': STATE_COEFFICIENTS}}},
       "mapping_class": TEXT,
       "permutation_max_bond": {**POSITIVE_INT,
           'description': 'Optional native MPS SVD bond cap for physical-action permutations only. '
               'Omit for untruncated measurements. This changes measurement accuracy, not solver precision or resource admission. '
               'Refine the measured complex action and leakage; normalized images and discarded weights do not certify error.'},
       "generator_product": {'type': 'string', 'enum': ['S', 'U*S^-1']},
       "cycle_action": {'type': 'array', 'minItems': 2, 'maxItems': 2, 'items': {
           'type': 'array', 'minItems': 2, 'maxItems': 2, 'items': {'type': 'integer'}}},
       "framing": TEXT,
       "path_plans": {'type': 'array', 'minItems': 2, 'items': TEXT},
       "grid_plans": {'type': 'array', 'minItems': 2, 'items': {
           'type': 'array', 'minItems': 2, 'items': TEXT}},
       "grid_parameters": {'type': 'array', 'minItems': 2, 'maxItems': 2, 'uniqueItems': True, 'items': TEXT},
       "periods": {'type': 'array', 'minItems': 2, 'maxItems': 2, 'items': {'oneOf': [
           {'type': 'number'}, {'type': 'object', 'additionalProperties': True}]}},
       "tolerance": {'type': 'number', 'exclusiveMinimum': 0, 'exclusiveMaximum': 1, 'description':
           'Kind-specific measurement check, not solver precision or an overall physical error bound. '
           'mapping_class uses projection diagnostics (ED default 1e-7, MPS 1e-6); '
           'Native candidate products use span conditioning (default 1e-8); transport/chern use link and '
           'sampled-precision checks (default 1e-7). MES optimizer precision is mes_options.tolerance. '
           'No tolerance option for ed_overlap, energy_variance, entanglement or tee; interpret their returned diagnostics separately.'},
       "overlap_tolerance": {'type': 'number', 'exclusiveMinimum': 0, 'exclusiveMaximum': 1, 'description':
           'For modular_s only: Frobenius Gram-defect diagnostic for finite MES nonorthogonality (default 1e-7). '
           'Changes the reported overlap qualification, not input normalization/rank, anchor resolution, '
           'overlap inversion or the raw complex matrices. It is not a state error or TQFT acceptance bound.'},
       "memory_bytes": MEMORY_ESTIMATE, "reason": TEXT}


@verb(MEASUREMENT_PROPERTIES, ("kind", "reason"))
def measure(params, session):
    """Measure retained states with exactly one source selector.

    Supply experiment_id for one ED/MPS run, sector_analysis for an ED union,
    candidate_experiment_ids for an ordered MPS span, or mes_bases for MES reuse.
    MES references already bind their source count; omit qs for that route.
    Options depend on kind and backend, not every schema field applies to every
    measurement. ed_overlap uses a native MPS experiment_id, other_experiment_id
    for retained ED, and qs; it returns distances without a tolerance option.
    Physical supports/actions remain explicit and uncertainty is retained.
    """
    return _measure(params, session)


@verb(MEASUREMENT_PROPERTIES, ("kind", "reason"))
def estimate_measurement(params, session):
    """Estimate ED frames or native MPS measurements before loading states.

    Requirements arrange concurrent work; they neither change the requested
    science nor impose an admission/termination limit. The original measure
    parameters can be passed unchanged to submit(measurement=...). For native
    MPS, entanglement, tee, mes, mapping_class and energy_variance use this route.
    Variance planning compiles the physical MPO without contracting a state.
    Use measure directly for MPS products, mps_comparison,
    ed_overlap and saved-MES matrix postprocessing.
    """
    return _measure(params, session, estimate_only=True)


submit.parameters['properties']['measurement'] = estimate_measurement.parameters


def measurement_source(session, key, read):
    """Reopen one original experiment and its complete measurement input files.

    Preparation and collection share this inventory. The operation's reader
    checks each selected artifact once, streaming binary states without loading
    them; historical text retains its original container-backed ownership.
    """
    selected = experiment(session, key)
    if selected.record is None:
        raise ValueError('Retain or reconnect the original source experiments before collecting their measurement.')
    qualify = lambda ref: experiment_reference(key, ref)
    known = evidence_sources(session.ledger, session.history)
    request_ref = qualify({'resource': 'plans/' + key.rsplit('/', 1)[-1] + '/request.json'})
    request = read(known[request_ref['resource']])
    document = read(qualify(request['model']))
    record_ref = {k: selected.record[k] for k in ('resource', 'sha256', 'byte_count')}
    record = {**read(qualify(record_ref)), **record_ref}
    original = {'document': document, 'request': request, 'record': record}
    if any(value != getattr(selected, field) for field, value in original.items()):
        raise ValueError('The selected experiment differs from its original retained evidence.')
    files = {ref['resource']: {k: ref[k] for k in ('sha256', 'byte_count')}
             for field in ('arrays', 'summary', 'prefixes', 'low_energy_archive')
             if (ref := record.get(field)) is not None}
    archive = record.get('low_energy_archive')
    if archive is not None:
        manifest = read(qualify(archive))
        directory = archive['resource'].removesuffix('manifest.json')
        files.update({directory + name: ref for name, ref in manifest['files'].items()})
    for name, ref in files.items():
        read(qualify({'resource': name, **ref}))
    return {**original, 'files': files}


def prepare_measurement(session, params):
    """Bind an existing measurement and its original inputs for C execution.

    Freeze the dependency closure of this calculation, including the original
    sector/MES evidence. The research catalogue is not a calculation input.
    """
    selected_refs, resources = {}, {}
    original_read = evidence_reader(session, raw_records=resources)

    def read(ref):
        value = original_read(ref)
        selected_refs[ref['resource']] = {k: ref[k] for k in ('resource', 'sha256', 'byte_count')}
        return value
    preview = _measure(params, session, estimate_only=True, read=read)
    inputs, sources = {}, {}
    # A physical path may revisit a state. Stage its archive only once;
    # the original ordered measurement request retains every occurrence.
    for i, key in enumerate(dict.fromkeys(preview['source_plans'])):
        source = measurement_source(session, key, read)
        prefix = f'frames/{i}/'
        root = experiment(session, key).root
        inputs.update({prefix + name: root / name for name in source['files']})
        sources[key] = {**source, 'directory': prefix.rstrip('/')}
    measurement_dependencies(preview['request'], session.ledger, read, history=session.history)
    ledger = {'input_bindings': deepcopy(session.ledger['input_bindings'])}
    for field, prefix in (('plans', 'plans/'), ('runs', 'runs/'),
                          ('measurements', 'measurements/'), ('sector_analyses', 'sector-analyses/')):
        ledger[field] = [ref for name, ref in sorted(selected_refs.items())
                         if re.sub(r'^history/s[0-9]{4}/', '', name).startswith(prefix)
                         and (field != 'runs' or name.endswith('/record.json'))
                         and (field != 'plans' or name.endswith('/request.json'))]
    payload = {'request': preview['request'], 'sources': sources, 'ledger': ledger,
               'document': session.document, 'policy': session.policy, 'resources': resources}
    inputs['measurement.json'] = encoded(payload)
    return preview, inputs


def _check_measurement_options(params, common, selections, backend):
    """The operation owns its options; errors use the live public vocabulary."""
    kind = params['kind']
    label = f"Measurement kind='{kind}' on {backend}"
    if kind not in selections:
        raise ValueError(label + ' is unsupported. Supported kinds: ' + ', '.join(sorted(selections)) + '.')
    allowed = common | selections[kind]
    unsupported = set(params) - allowed
    if unsupported:
        def names(fields):
            return ', '.join(sorted(EXPERIMENT_FIELDS.get(k, k) for k in fields))
        raise ValueError(label + ' does not accept: ' + names(unsupported)
                         + '. Supported fields: ' + names(allowed) + '.')


def _measure(params, session, *, estimate_only=False, read=None):
    from autotqft.realization import observables as obs
    from autotqft.realization.resource_read import read_file
    session.mutable()
    if 'correlation_operators' in params:
        if params['kind'] != 'products' or 'products' in params:
            raise ValueError('Use correlation_operators only as the compact selector for products.')
        params = deepcopy(params)
        params['products'] = obs.correlation_products(params.pop('correlation_operators'))
    request = deepcopy(params)
    known = evidence_sources(session.ledger, session.history)
    known.update({r['resource']: r for r in session.ledger.get('measurements', [])})
    read = evidence_reader(session) if read is None else read
    params, mes = _measurement_request(params, known, read)
    # Source resolution preserves physical coordinates. The chosen operation
    # owns its supported source count and geometric interpretation premises.
    if mes is not None:
        kind = params['kind']
        if kind not in {'products', 'entanglement', 'tee', 'modular_s', 'mapping_class'}:
            raise ValueError('Retained MES sources support products, entanglement, TEE, modular_s and mapping_class.')
        if kind != 'modular_s' and len(mes[0]) != 1:
            raise ValueError('Select exactly one MES basis for this measurement; only modular_s compares multiple bases.')
        if kind in {'modular_s', 'mapping_class'} and any(c is None for c in mes[1]):
            raise ValueError('A modular interpretation requires retained MES boundary cycles; ordinary products and entropy do not.')
    key = params["plan"]
    selected = experiment(session, key)
    if selected.record is None or selected.record['status'] != 'computed':
        raise ValueError("Select a computed numerical frame, including its coverage limitations.")
    if 'regions' in params:
        params['regions'] = [r['factor_indices'] for r in obs.selected_regions(
            interpret(selected.document), params['regions'], require_exterior=params['kind'] != 'local_regions')]
        request['regions'] = deepcopy(params['regions'])
    for i, step in enumerate(params.get('action', [])):
        if 'factor_indices' in step:
            support = step['factor_indices']
            if sorted(set(support)) != support:
                raise ValueError(f'action[{i}].factor_indices must be strictly increasing; express the gate matrix in that same tensor-factor order. Do not sort indices alone.')
            if selected.request['method'] == 'finite_mps' and support != list(range(support[0], support[-1]+1)):
                raise ValueError(f'action[{i}].factor_indices: native MPS gates require contiguous support; use explicit physical factor permutations for other supports.')
    if params['kind'] == 'modular_s':
        _check_measurement_options(request, {'kind', 'memory_bytes', 'reason'},
            {'modular_s': {'mes_bases', 'overlap_tolerance'}}, 'retained MES bases')
        if estimate_only:
            raise ValueError('Retained MES matrix overlap is lightweight; use measure directly.')
        if mes is None or len(mes[0]) not in (2, 3):
            raise ValueError('MES overlap needs two or three retained bases, optional overlap_tolerance, and no repeated state source.')
        return _mes_overlap(params, request, session, mes, read)
    if selected.request['method'] == 'finite_mps':
        if estimate_only:
            return _mps_measurement_estimate(params, session, request)
        return _measure_mps(params, session, request, mes)
    kind = params["kind"]
    selections = {'local': {'pairs', 'factor_indices'}, 'local_regions': {'regions'}, 'entanglement': {'regions', 'mes_bases'}, 'products': {'products', 'mes_bases'},
                  'tee': {'regions', 'construction', 'mes_bases'}, 'mes': {'regions', 'mes_options', 'boundary_cycle'},
                  'modular_s': {'mes_bases', 'overlap_tolerance'}, 'mapping_class': {'action', 'mapping_class', 'cycle_action', 'framing', 'mes_bases', 'generator_product', 'tolerance'},
                  'transport': {'path_plans', 'action', 'mapping_class', 'cycle_action', 'framing', 'tolerance'},
                  'chern': {'grid_plans', 'grid_parameters', 'periods', 'tolerance'}}
    _check_measurement_options(params, {'plan', 'kind', 'memory_bytes', 'reason', 'qs',
                                       'state_coefficients', 'sector_analysis'}, selections, 'ED')
    if 'qs' not in params:
        raise ValueError(f"Measurement kind='{kind}' on ED requires qs: explicit retained spectral prefix sizes.")
    if (kind == 'products' and 'products' not in params or
            kind == 'local_regions' and 'regions' not in params or
            kind == 'tee' and not {'regions', 'construction'} <= set(params) or
            kind == 'mes' and not {'regions', 'mes_options'} <= set(params) or
            kind == 'modular_s' and (len(params.get('mes_bases', [])) not in (2, 3) or 'state_coefficients' in params) or
            kind == 'mapping_class' and not {'action', 'mapping_class', 'cycle_action', 'framing'} <= set(params) or
            kind == 'mapping_class' and ('mes_bases' in params or 'generator_product' in params) and
                (len(params.get('mes_bases', [])) != 1 or 'state_coefficients' in params) or
            kind == 'transport' and 'path_plans' not in params or
            kind == 'chern' and (not {'grid_plans', 'grid_parameters', 'periods'} <= set(params) or 'state_coefficients' in params)):
        raise ValueError("Use the support selection appropriate to this observable.")
    record, root = selected.record, selected.root
    _retained_frame_bytes(session, key)
    summary = json.loads(read_file(root, record["summary"]["resource"], record["summary"]))
    read_file(root, record["prefixes"]["resource"], record["prefixes"], check_only=True)
    qs = sorted(params["qs"])
    sector_source = None
    if 'sector_analysis' in params:
        if kind in {'transport', 'chern'}:
            raise ValueError('An ordered parameter path/grid currently requires individual retained frames.')
        sector_source = _sector_measurement_source(params, session, read=read)
        summary = {**summary, 'energies': [v['energy'] for v in sector_source['levels']],
            'basis': {'sector': {'physical_coordinate_count': sector_source['coordinate_count'],
                                'selection': sector_source['diagonal_selection']}},
            'dimension': sector_source['coordinate_count']}
    if 'state_coefficients' in params and len(qs) != 1:
        raise ValueError("Explicit state coefficients require one source prefix count.")
    if kind in {'tee', 'mes', 'modular_s', 'mapping_class', 'transport', 'chern'} and len(qs) != 1:
        raise ValueError('A topological measurement uses one explicitly chosen source span: supply qs=[q], a prefix size. Compare different q in separate requests; use state_coefficients to select states inside a prefix.')
    if max(qs) > len(summary["energies"]):
        raise ValueError("A requested prefix extends beyond the retained frame.")
    if kind == 'transport' and 'state_coefficients' in params and any(
            len(part) != qs[0] or any(len(row) != qs[0] for row in part)
            for part in params['state_coefficients'].values()):
        raise ValueError('Transport coefficients must be a complete square change of initial basis.')
    options = {k: params[k] for k in ("factor_indices", "pairs", "regions", "products", "action") if k in params}
    model = interpret(selected.document)
    if 'boundary_cycle' in params and (len(model.document['instance']['shape']) != 2 or
                                     not all(model.document['instance']['periodic'])):
        raise ValueError('A torus boundary cycle requires a two-dimensional periodic geometry.')
    declared_mapping = {'mapping_class', 'cycle_action', 'framing'} & set(params)
    if declared_mapping and declared_mapping != {'mapping_class', 'cycle_action', 'framing'}:
        raise ValueError('A mapping-class interpretation needs its label, cycle action and framing together.')
    if declared_mapping:
        cycle = params['cycle_action']
        if (len(model.document['instance']['shape']) != 2 or not all(model.document['instance']['periodic']) or
                cycle[0][0]*cycle[1][1]-cycle[0][1]*cycle[1][0] != 1):
            raise ValueError('Declare an oriented unimodular cycle action on a two-dimensional torus.')
    memory_hint = params.get("memory_bytes")
    path_sources, path_evidence = _transport_sources(params, session, model) if kind == 'transport' else (None, None)
    grid = None
    if kind == 'chern':
        path_sources, path_evidence, grid = _chern_sources(params, session, model)
    frame_bytes = max(_retained_frame_bytes(session, s['plan']) for s in path_sources) if path_sources else _retained_frame_bytes(session, key)
    if sector_source is not None:
        frame_bytes = sum(_retained_frame_bytes(session, p) for p in sector_source['loaded_plans'])
    if path_sources:
        options['path_length'] = len(path_sources)
    sector_basis = summary.get('basis', {}).get('sector')
    coordinate_count = sector_basis.get('physical_coordinate_count', summary['dimension']) if sector_basis else None
    estimate = obs.storage_estimate(model, qs, kind, frame_bytes=frame_bytes,
        coordinate_count=coordinate_count,
        sector=summary.get('basis', {}).get('sector', {}).get('selection'), memory_bytes=memory_hint, **options)
    if kind == 'mes':
        estimate['estimated_peak_bytes'] += params['mes_options']['starts']*(3072+512*qs[0])
    if 'generator_product' in params:
        # Every possible vacuum retains several q-by-q arrays and JSON values.
        estimate['estimated_peak_bytes'] += 2048*qs[0]**3
    estimate.update(resident_overhead(session, estimate.get("runtime_allowance_bytes", 128*2**20),
                                     observe_process=not estimate_only))
    estimate["estimated_peak_bytes"] += estimate["resident_overhead_bytes"]
    if estimate_only:
        keys = (sector_source['loaded_plans'] if sector_source is not None else
                [s['plan'] for s in path_sources] if path_sources else [key])
        return {'request': request, 'source_plans': keys, 'resource_estimate': estimate}
    source = experiment_reference(key, {k: record[k] for k in ("resource", "sha256", "byte_count")})
    output = {"request": request, "source_run": source,
              "input_bindings": deepcopy(session.ledger["input_bindings"]),
              "resource_estimate": {**estimate, "initial_estimate_bytes": memory_hint},
              "spectral_evidence_reference": experiment_reference(key, record["prefixes"]),
              "scope": "observations of the requested numerical prefixes; no assumption of exact ground-state multiplicity or phase"}
    if path_sources:
        output['source_grid' if kind == 'chern' else 'source_path'] = path_sources
    if sector_source is not None:
        del output['source_run'], output['spectral_evidence_reference']
        output.update(source_sector_analysis=sector_source['reference'],
                      source_sectors=sector_source['sources'], sector_levels=sector_source['levels'],
                      sector_prefix_evidence=sector_source['prefixes'])
    if mes is not None and kind in {'products', 'entanglement', 'tee'}:
        output['state_selection'] = _mes_selection(mes)
        output['source_measurements'] = mes[2]
    coefficients = None
    if kind == 'transport' and 'state_coefficients' in params:
        coefficients = obs.matrix_from_record(params['state_coefficients'])
        if coefficients.shape != (qs[0], qs[0]) or np.linalg.norm(coefficients.conj().T @ coefficients-np.eye(qs[0]), 'fro') > 1e-9:
            raise ValueError('Transport coefficients must be a complete unitary change of initial basis; no truncation or orthogonalization.')
    try:
        if kind == 'transport':
            measured = _transport_measurement(params, session, model, path_evidence, coefficients)
            output.update(status='computed', result=measured)
        elif kind == 'chern':
            measured = _chern_measurement(params, session, path_evidence, grid)
            output.update(status='computed', result=measured)
        else:
            _measure_frame(params, session, model, qs, memory_hint, options, output, sector_source=sector_source, mes=mes)
    except dense_reference.ReferenceUnavailable as exc:
        output.update(status="unavailable", reason=str(exc))
    except Exception:
        log_failure()
        output.update(status="implementation_failure", reason="Observation failed; inspect the trusted worker log.")
    calculation_estimate(session, output['resource_estimate'],
        sector_source['loaded_plans'] if sector_source is not None else
        [item['plan'] for item in path_sources] if path_sources else [key])
    ref = session.store(session.measurement_key(), encoded(output))
    session.ledger.setdefault("measurements", []).append(ref)
    return {**ref, "status": output["status"], "request": request,
            **{k: output[k] for k in ('source_run', 'source_sector_analysis') if k in output},
            "resource_estimate": output["resource_estimate"]}


def _mps_measurement_request(params):
    common = {'plan', 'kind', 'memory_bytes', 'reason'}
    selections = {'energy_variance': set(), 'products': {'products', 'candidate_plans', 'mes_bases', 'tolerance'},
                  'entanglement': {'regions', 'candidate_plans', 'mes_bases'}, 'ed_overlap': {'other_plan', 'qs'},
                  'tee': {'regions', 'construction', 'candidate_plans', 'mes_bases'},
                  'mes': {'candidate_plans', 'regions', 'mes_options', 'boundary_cycle'},
                  'modular_s': {'candidate_plans', 'mes_bases', 'overlap_tolerance'},
                  'mapping_class': {'candidate_plans', 'action', 'mapping_class', 'cycle_action', 'framing',
                                    'state_coefficients', 'mes_bases', 'generator_product', 'tolerance', 'permutation_max_bond'},
                  'mps_comparison': {'other_plan', 'products', 'energy_tolerance', 'observable_tolerance'}}
    kind = params['kind']
    _check_measurement_options(params, common, selections, 'native MPS')
    if kind in {'entanglement', 'tee'} and 'candidate_plans' in params and 'mes_bases' not in params:
        raise ValueError('An MPS entropy request selects one experiment or one retained MES basis, not an unspecified ensemble of candidates.')
    if (kind == 'tee' and not {'regions', 'construction'} <= set(params) or
            kind == 'mes' and (not {'regions', 'mes_options', 'candidate_plans'} <= set(params) or len(params['regions']) != 1) or
            kind == 'modular_s' and (not {'mes_bases', 'candidate_plans'} <= set(params) or len(params['mes_bases']) not in (2, 3)) or
            kind == 'mapping_class' and not {'action', 'mapping_class', 'cycle_action', 'framing'} <= set(params)):
        raise ValueError('Declare the physical regions, candidate MPS trials or explicit modular action for this measurement.')
    if 'candidate_plans' in params and (not params['candidate_plans'] or
                                      len(set(params['candidate_plans'])) != len(params['candidate_plans'])):
        raise ValueError('Declare distinct ordered MPS candidates.')
    if kind == 'mapping_class' and ('mes_bases' in params or 'generator_product' in params) and (
            len(params.get('mes_bases', [])) != 1 or 'state_coefficients' in params):
        raise ValueError('A generator extraction needs one retained MES basis with the same MPS candidates.')
    if kind == 'products' and 'products' not in params or kind == 'mps_comparison' and not {
            'other_plan', 'energy_tolerance', 'observable_tolerance'} <= set(params):
        raise ValueError('Declare the selected MPS products or comparison state and tolerances.')
    if kind == 'ed_overlap' and not {'other_plan', 'qs'} <= set(params):
        raise ValueError('ED overlap needs the retained ED experiment and its selected prefixes.')
    if any('connected_split' in word for word in params.get('products', [])) and 'candidate_plans' not in params:
        raise ValueError('Select candidate_experiment_ids for a connected MPS contrast, or request the factors separately.')
    if kind == 'products' and 'tolerance' in params and 'candidate_plans' not in params:
        raise ValueError('The product tolerance qualifies an explicitly selected MPS candidate span.')
    if params.get('other_plan') == params['plan']:
        raise ValueError('Compare two distinct finite trials.')


def _mps_measurement_estimate(params, session, request):
    """Pre-load requirements for an existing native measurement."""
    from autotqft.realization import mps, mps_observables as native, observables as obs, topological_observables as topo
    _mps_measurement_request(params)
    kind = params['kind']
    if kind not in {'entanglement', 'tee', 'mes', 'mapping_class', 'energy_variance'}:
        raise ValueError('Persistent native measurement supports entanglement, TEE, MES, physical mapping actions and energy variance. Use measure directly for products, mps_comparison and ed_overlap.')
    keys = params.get('candidate_plans', [params['plan']])
    metadata = [mps_source(session, key) for key in keys]
    selected = metadata[0][0]
    if any(row[0].document != selected.document or row[0].request.get('sector') != selected.request.get('sector') for row in metadata):
        raise ValueError('MPS candidate measurements require identical physical model, geometry and native sector.')
    model = interpret(selected.document)
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    bonds = [row[1]['diagnostics']['mps_bonds'] for row in metadata]
    retained = sum(row[2]//3 for row in metadata)
    if kind == 'energy_variance':
        cost = mps.energy_variance_estimate(selected.document, bonds=bonds[0], resident=retained,
            dtype=metadata[0][1]['diagnostics']['scalar_dtype'], sector=selected.request.get('sector'),
            charge_layout=metadata[0][1]['_retained_charge_layout'], memory_bytes=params.get('memory_bytes'),
            observer=lambda event: numerical_progress(params['plan'], event))
    elif kind == 'mapping_class':
        operations = [{**step, 'matrix': obs.matrix_from_record(step['matrix'])} if 'matrix' in step else step
                      for step in params['action']]
        cost = native.action_estimate_layouts(model, bonds, retained, operations, sector=selected.request.get('sector'),
                                             permutation_max_bond=params.get('permutation_max_bond'),
                                             charge_layouts=[row[1]['_retained_charge_layout'] for row in metadata])
    else:
        regions = params.get('regions', [list(range(i)) for i in range(1, len(dimensions))])
        if kind == 'tee':
            regions = [region for region, sign in topo.subtraction_regions(model, regions, params['construction'])]
        obs.selected_regions(model, regions)
        orders = [native.schmidt_partition(model, region)[0] for region in regions]
        # Total parity is checked after loading. If unresolved, entropy keeps
        # the requested side's Schmidt diagnostic; estimate that route too.
        if kind != 'mes' and any(len(set(model.spaces[s].parities)) > 1 for s in model.assignment):
            original = [native.schmidt_partition(model, region, allow_complement=False)[0] for region in regions]
            orders.extend(order for order in original if order not in orders)
        cost = native.estimate_layouts(dimensions, bonds, retained, orders=orders, superpositions=kind == 'mes' or 'mes_bases' in params,
            sector=selected.request.get('sector'),
            charge_layouts=[row[1]['_retained_charge_layout'] for row in metadata])
    # A new C process does not inherit the research worker's allocator/cache
    # history. Its serialized context expansion is counted by execution_estimate.
    overhead = resident_overhead(session, mps.RUNTIME_ALLOWANCE_BYTES, observe_process=False)['resident_overhead_bytes']
    cost['estimated_peak_bytes'] = max(cost['estimated_peak_bytes'], mps.RUNTIME_ALLOWANCE_BYTES+3*retained)+overhead
    cost.update(retained_load_bytes=3*retained, resident_overhead_bytes=overhead,
                initial_estimate_bytes=params.get('memory_bytes'))
    if kind == 'mes':
        cost['estimated_peak_bytes'] += params['mes_options']['starts']*(3072+512*len(keys))
    if 'generator_product' in params:
        cost['estimated_peak_bytes'] += 2048*len(keys)**3
    return {'request': request, 'source_plans': keys, 'resource_estimate': cost}


def _measure_mps(params, session, request, mes):
    started = time.monotonic()
    numerical_progress(params['plan'], {'phase': 'mps_measurement_start'})
    try:
        result = _mps_contractions(params, session, request, mes)
    except Exception:
        numerical_progress(params['plan'], {'phase': 'mps_measurement_failure', 'elapsed_seconds': time.monotonic()-started})
        raise
    phase = 'mps_measurement_failure' if result['status'] == 'implementation_failure' else 'mps_measurement_return'
    numerical_progress(params['plan'], {'phase': phase, 'elapsed_seconds': time.monotonic()-started})
    return result


def _mps_contractions(params, session, request, mes):
    """Contract retained variational states; never construct an ED frame."""
    from autotqft.realization import mps, observables
    from autotqft.realization.resource_read import checked_reader
    read_file = checked_reader()
    _mps_measurement_request(params)
    if params['kind'] == 'ed_overlap':
        return _mps_ed_overlap(params, session)
    memory_hint, kind = params.get('memory_bytes'), params['kind']
    keys = params.get('candidate_plans', [params['plan']] + ([params['other_plan']] if kind == 'mps_comparison' else []))
    metadata = [mps_source(session, key, reader=read_file) for key in keys]
    if any(row[0].document != metadata[0][0].document or
           row[0].request.get('sector') != metadata[0][0].request.get('sector') for row in metadata):
        raise ValueError('MPS trial comparisons require identical physical model, geometry and sector.')
    if params.get('products'):
        observables.selected_products(interpret(metadata[0][0].document), params['products'])
    sources = []
    for key, (selected, _, _) in zip(keys, metadata):
        record = selected.record
        sources.append({'plan': key, 'source_run': experiment_reference(key,
            {k: record[k] for k in ('resource', 'sha256', 'byte_count')}),
            'state_reference': experiment_reference(key, record['arrays']),
            'summary_reference': experiment_reference(key, record['summary'])})
    overhead = resident_overhead(session, mps.RUNTIME_ALLOWANCE_BYTES)['resident_overhead_bytes']
    estimate = {'estimated_peak_bytes': mps.RUNTIME_ALLOWANCE_BYTES + sum(row[2] for row in metadata) + overhead,
                'retained_load_bytes': sum(row[2] for row in metadata), 'resident_overhead_bytes': overhead,
                'initial_estimate_bytes': memory_hint}
    output = {'method': 'finite_mps', 'request': request,
              'source_trials': sources, 'input_bindings': deepcopy(session.ledger['input_bindings']),
              'resource_estimate': estimate,
              'scope': 'Selected finite variational state contractions and trial comparisons; no ground-space, gap or phase certificate.'}
    if 'plan' in request:
        output['source_run'] = sources[0]['source_run']
    if mes is not None and kind in {'products', 'entanglement', 'tee'}:
        output['state_selection'] = _mes_selection(mes)
        output['source_measurements'] = mes[2]
    try:
        results = [retained_mps(session, key, memory_hint, reader=read_file) for key in keys]
        if kind == 'energy_variance':
            measured = mps.energy_variance(results[0], memory_bytes=memory_hint,
                observer=lambda event: numerical_progress(params['plan'], event))
            estimate['contractions'] = [measured['resource_estimate']]
            estimate['estimated_peak_bytes'] = max(estimate['estimated_peak_bytes'],
                measured['resource_estimate']['estimated_peak_bytes']+overhead)
            output.update(status='computed', result=measured)
        elif (kind in {'tee', 'mes', 'mapping_class', 'entanglement'}
                or kind == 'products' and 'candidate_plans' in params):
            measured = _mps_topology(params, results, memory_hint, mes=mes)
            estimate['contractions'] = [measured['resource_estimate']]
            estimate['estimated_peak_bytes'] = max(estimate['estimated_peak_bytes'],
                measured['resource_estimate']['estimated_peak_bytes']+overhead)
            if 'source_measurements' in measured:
                output['source_measurements'] = measured.pop('source_measurements')
            if 'state_selection' in measured:
                output['state_selection'] = measured.pop('state_selection')
            output.update(status='computed', result=measured)
        else:
            _mps_basic_contractions(params, results, metadata, estimate, output, memory_hint, overhead)
    except dense_reference.ReferenceUnavailable as exc:
        output.update(status='unavailable', reason=str(exc))
    except Exception:
        log_failure()
        output.update(status='implementation_failure', reason='MPS observation failed; inspect the trusted worker log.')
    calculation_estimate(session, estimate, keys)
    ref = session.store(session.measurement_key(), encoded(output))
    session.ledger.setdefault('measurements', []).append(ref)
    return {**ref, 'status': output['status'], 'request': request, 'resource_estimate': estimate,
            **{k: output[k] for k in ('source_run', 'source_trials') if k in output}}


def _mps_basic_contractions(params, results, metadata, estimate, output, memory_hint, overhead):
    from autotqft.realization import mps, observables
    kind = params['kind']
    words = {str(i): item['operators'] for i, item in enumerate(params.get('products', []))}
    # Loading is a separate peak already checked above. During contraction,
    # the native batch estimate includes all input tensors/operators once.
    # Diagnostic histories and the caller's text/workspace remain resident.
    statistics = sum(row[1]['costs']['estimate']['native_statistics_bytes'] for row in metadata)
    estimate['retained_statistics_bytes'] = statistics
    allocation = memory_hint
    if kind == 'mps_comparison':
        measured = mps.compare_results(results, observables=words,
            energy_tolerance=params['energy_tolerance'], observable_tolerance=params['observable_tolerance'],
            memory_bytes=allocation)
        cost = measured.pop('resource_estimate')
    else:
        expectations, cost = mps.product_expectations(results, words, memory_bytes=allocation)
        values = np.asarray(list(expectations.values()), dtype=np.complex128)
        measured = {'expectations': observables.matrix_record(values)}
    estimate['contractions'] = cost['contractions']
    estimate['estimated_peak_bytes'] = max(estimate['estimated_peak_bytes'],
        cost['estimated_peak_bytes'] + overhead + statistics)
    output.update(status='computed', result=measured)



def _mps_topology(params, results, memory_hint, *, mes=None):
    """Representation-specific contractions behind the existing measure verb."""
    from autotqft.realization import mps_observables as native, observables as obs, topological_observables as topo
    kind = params['kind']
    observer = lambda event: numerical_progress(params['plan'], event)
    common = {'memory_bytes': memory_hint, 'observer': observer}
    model = results[0].model
    torus = len(model.geometry.shape) == 2 and all(model.geometry.periodic)
    if ('boundary_cycle' in params or kind in {'modular_s', 'mapping_class'}) and not torus:
        raise ValueError('A modular/cycle interpretation requires a two-dimensional periodic geometry.')
    if mes is not None and kind in {'entanglement', 'tee', 'products'}:
        if kind == 'products':
            measured = native.product_diagnostics(results, products=params['products'], coefficients=mes[0][0],
                tolerance=params.get('tolerance', 1e-8), **common)
        else:
            regions = params.get('regions', [list(range(i)) for i in range(1, results[0].state.L)])
            measured = native.selected_entanglement(results, mes[0][0], regions=regions,
                construction=params.get('construction'), **common)
        measured['source_measurements'] = mes[2]
        return measured
    if kind == 'entanglement':
        regions = params.get('regions', [list(range(i)) for i in range(1, results[0].state.L)])
        return native.entanglement(results[0], regions=regions, **common)
    if kind == 'products':
        return native.product_diagnostics(results, products=params['products'],
            tolerance=params.get('tolerance', 1e-8), **common)
    if kind == 'tee':
        return native.tee(results[0], regions=params['regions'], construction=params['construction'], **common)
    if kind == 'mes':
        measured = native.mes(results, region=params['regions'][0], **params['mes_options'], **common)
        measured['resource_estimate'] = {'estimated_peak_bytes': measured['estimated_peak_bytes']}
        if 'boundary_cycle' in params:
            measured['boundary_cycle'] = params['boundary_cycle']
        return measured
    bases, cycles, refs = mes[:3] if mes is not None else ([], [], [])
    cycle = params['cycle_action']
    if cycle[0][0]*cycle[1][1]-cycle[0][1]*cycle[1][0] != 1:
        raise ValueError('Declare an oriented unimodular torus cycle action.')
    operations = [{**step, 'matrix': obs.matrix_from_record(step['matrix'])} if 'matrix' in step else step
                  for step in params['action']]
    coefficients = bases[0] if bases else obs.matrix_from_record(params['state_coefficients']) if 'state_coefficients' in params else None
    measured = native.mapping_class(results, operations=operations, coefficients=coefficients,
                                    tolerance=params.get('tolerance', 1e-6),
                                    permutation_max_bond=params.get('permutation_max_bond'), **common)
    measured.update(action_convention=ACTION_CONVENTION, declared_mapping_class=params['mapping_class'],
                    cycle_action=cycle, framing=params['framing'],
                    interpretation='supplied physical operation and cycle/framing hypothesis; not inferred from overlap or model name')
    if bases:
        measured['mes_boundary_cycle'] = cycles[0]
    if 'generator_product' in params:
        cost = measured['resource_estimate']
        measured = topo.modular_generator_candidates(measured, word=params['generator_product'], tolerance=params.get('tolerance', 1e-6))
        measured['resource_estimate'] = cost
    if refs:
        measured['source_measurements'] = refs
    return measured


def _mps_ed_overlap(params, session):
    """Compare retained MPS/ED states on the original physical ED coordinates."""
    from autotqft.realization import mps
    from autotqft.realization.resource_read import checked_reader
    read_file = checked_reader()
    memory_hint = params.get('memory_bytes')
    selected, _, load_bytes = mps_source(session, params['plan'], reader=read_file)
    reference = experiment(session, params['other_plan'])
    if (reference.request['method'] == 'finite_mps' or reference.record is None or
            reference.record['status'] != 'computed' or reference.document != selected.document):
        raise ValueError('Select a computed ED frame of the identical Hamiltonian and geometry.')
    ed_summary = json.loads(read_file(reference.root, reference.record['summary']['resource'], reference.record['summary']))
    if max(params['qs']) > len(ed_summary['energies']):
        raise ValueError('ED overlap prefixes exceed the retained frame.')
    sources = []
    for key, experiment_value in ((params['plan'], selected), (params['other_plan'], reference)):
        record = experiment_value.record
        row = {'plan': key, 'source_run': experiment_reference(key,
            {k: record[k] for k in ('resource', 'sha256', 'byte_count')}),
            'state_reference': experiment_reference(key, record['arrays']),
            'summary_reference': experiment_reference(key, record['summary'])}
        if key == params['other_plan']:
            row['spectral_evidence_reference'] = experiment_reference(key, record['prefixes'])
        sources.append(row)
    overhead = resident_overhead(session, mps.RUNTIME_ALLOWANCE_BYTES)['resident_overhead_bytes']
    loaded = load_bytes + 3*_retained_frame_bytes(session, params['other_plan'])
    estimate = {'estimated_peak_bytes': mps.RUNTIME_ALLOWANCE_BYTES+loaded+overhead,
                'retained_load_bytes': loaded, 'resident_overhead_bytes': overhead, 'initial_estimate_bytes': memory_hint}
    output = {'method': 'finite_mps', 'request': deepcopy(params), 'source_run': sources[0]['source_run'],
              'source_trials': sources[:1], 'reference_ed': sources[1],
              'input_bindings': deepcopy(session.ledger['input_bindings']), 'resource_estimate': estimate,
              'scope': 'Selected ED-span overlaps of one variational MPS; original ED spectral coverage and sector scope remain separate.'}
    try:
        sector = ed_summary.get('basis', {}).get('sector') or {}
        coordinate_count = sector.get('physical_coordinate_count', ed_summary['dimension'])
        if coordinate_count > session.policy['max_dimension']:
            raise dense_reference.ReferenceUnavailable(
                'ED/MPS overlap exceeds the declared max_dimension in retained ED coordinates; '
                'select a larger explicit comparison scope.')
        state = retained_mps(session, params['plan'], memory_hint, reader=read_file)
        frame = retained_frame(session, params['other_plan'], memory_hint)
        contraction = mps.ed_overlap_estimate(state, frame, params['qs'])
        estimate['contraction'] = contraction
        estimate['estimated_peak_bytes'] = max(estimate['estimated_peak_bytes'], contraction['estimated_peak_bytes']+overhead)
        measured = mps.ed_overlap(state, frame, qs=params['qs'], memory_bytes=memory_hint)
        output.update(status='computed', result=measured)
    except dense_reference.ReferenceUnavailable as exc:
        output.update(status='unavailable', reason=str(exc))
    except Exception:
        log_failure()
        output.update(status='implementation_failure', reason='ED/MPS comparison failed; inspect the trusted worker log.')
    calculation_estimate(session, estimate, [params['plan'], params['other_plan']])
    ref = session.store(session.measurement_key(), encoded(output))
    session.ledger.setdefault('measurements', []).append(ref)
    return {**ref, 'status': output['status'], 'request': deepcopy(params),
            'source_run': sources[0]['source_run'], 'resource_estimate': estimate}


def _measure_frame(params, session, model, qs, memory_hint, options, output, *, sector_source=None, mes=None):
    from autotqft.realization import observables as obs
    key, kind = params['plan'], params['kind']
    result = (_sector_measurement_frame(sector_source, session, memory_hint) if sector_source is not None else
              retained_frame(session, key, memory_hint))
    # MES coefficients may later be mapped back through state_selection.
    # Retain the metric in those original source coordinates, as for MPS.
    source_gram = (result.states[:, :qs[0]].conj().T @ result.states[:, :qs[0]]
                   if kind == 'mes' else None)
    measured_counts = qs
    selected_mes = mes is not None and kind in {'products', 'entanglement', 'tee'}
    if 'state_coefficients' in params or selected_mes:
        coefficients = mes[0][0] if selected_mes else obs.matrix_from_record(params['state_coefficients'])
        result, selection = obs.selected_states(result, qs[0], coefficients, orthonormal=not selected_mes)
        measured_counts = [selection['selected_count']]
        output['state_selection'] = selection
        if selected_mes:
            output['source_measurements'] = mes[2]
    if kind in {'tee', 'mes', 'mapping_class'}:
        from autotqft.realization import topological_observables as topo
        if kind == 'tee':
            measured = topo.tee(result, measured_counts[0], regions=options['regions'],
                construction=params['construction'], memory_bytes=memory_hint)
        elif kind == 'mes':
            measured = topo.mes(result, measured_counts[0], region=options['regions'][0],
                memory_bytes=memory_hint, observer=lambda event: numerical_progress(key, event), **params['mes_options'])
            measured['candidate_gram_matrix'] = obs.matrix_record(source_gram)
            if 'boundary_cycle' in params:
                measured['boundary_cycle'] = params['boundary_cycle']
        else:
            operations = [{**step, 'matrix': obs.matrix_from_record(step['matrix'])}
                          if 'matrix' in step else step for step in options['action']]
            states = result.states[:, :measured_counts[0]]
            if 'mes_bases' in params:
                bases, cycles, refs = mes[:3]
                output['source_measurements'] = refs
                output['mes_boundary_cycle'] = cycles[0]
                states = states @ bases[0]
            indices = getattr(result, 'physical_indices', None)
            if indices is None:
                changed = obs.unitary_action(model, states, operations, memory_bytes=memory_hint)
            else:
                changed, transformed_indices = obs.compressed_unitary_action(
                    model, states, indices, operations, memory_bytes=memory_hint)
                (states, changed), _ = obs.align_physical_frames(
                    [states, changed], [indices, transformed_indices], memory_bytes=memory_hint)
            measured = topo.mapping_class_matrix(states, changed, tolerance=params.get('tolerance', 1e-7))
            measured['action_convention'] = ACTION_CONVENTION
            measured.update(declared_mapping_class=params['mapping_class'],
                            cycle_action=params['cycle_action'], framing=params['framing'],
                            interpretation='supplied label or generator product, cycle action and framing; not inferred from the projected matrix')
            if 'generator_product' in params:
                measured = topo.modular_generator_candidates(measured, word=params['generator_product'],
                    tolerance=params.get('tolerance', 1e-7))
        output.update(status='computed', result=measured)
    else:
        estimator = {'local': obs.local_diagnostics, 'local_regions': obs.region_distinguishability, 'entanglement': obs.ordinary_entanglement,
                     'products': obs.product_diagnostics}[kind]
        if kind in {'products', 'entanglement', 'local', 'local_regions'}:
            options['memory_bytes'] = memory_hint
        output.update(status='computed', result=estimator(result, measured_counts, **options))


def _transport_sources(params, session, model):
    """Bind the ordered physical path before loading any numerical frame."""
    experiments, q = params['path_plans'], params['qs'][0]
    if experiments[0] != params['plan']:
        raise ValueError('The transport path must start with the declared source experiment.')
    if 'action' not in params and experiment(session, experiments[-1]).document != experiment(session, experiments[0]).document:
        raise ValueError('Identity endpoint identification requires the same physical model at both ends; otherwise supply its physical action.')
    return _parameter_sources(experiments, q, session, model, params.get('tolerance', 1e-7))


def _parameter_sources(experiments, q, session, model, tolerance):
    """One retained physical basis and spectral evidence for a path or grid."""
    from autotqft.realization.resource_read import read_file
    selected = {p: experiment(session, p) for p in experiments}
    if any(s.record is None or s.record['status'] != 'computed' for s in selected.values()):
        raise ValueError('Every parameter point requires a computed retained frame.')

    def basis(m):
        g = m.geometry
        return (g.factors, g.vectors, g.origin, g.positions, g.shape, g.periodic, m.assignment,
                [(m.spaces[s].labels, m.spaces[s].parities) for s in m.assignment])

    initial_basis, sector = basis(model), selected[experiments[0]].request.get('sector')
    sources, evidence = [], []
    for p in experiments:
        if (basis(interpret(selected[p].document)) != initial_basis or
                selected[p].request.get('sector') != sector):
            raise ValueError('Transport requires the same geometry, physical factor basis and selected sector at every point.')
        record, root = selected[p].record, selected[p].root
        summary = json.loads(read_file(root, record['summary']['resource'], record['summary']))
        prefixes = json.loads(read_file(root, record['prefixes']['resource'], record['prefixes']))
        if q > len(summary['energies']):
            raise ValueError('The transport prefix exceeds a retained path frame.')
        gap = next((r.get('gap_assessment') for r in prefixes['prefixes'] if r['q'] == q), None)
        quality = summary['quality']
        lower = (gap or {}).get('gap_lower_estimate')
        conversion = (quality.get('coefficient_conversion_frobenius_error_estimate', 0.) if
            quality['coverage'] == 'complete_unreduced_finite_product_space' else
            summary['costs']['operator']['conversion_operator_norm_error_estimate'])
        leakage = spectral_window.subspace_leakage_estimate(quality['residuals'][:q],
            conversion=conversion, orthogonality=quality['orthonormality_frobenius_error'], gap=lower)
        supported = bool((gap or {}).get('spectral_prefix_supported'))
        sources.append({'plan': p, 'source_run': experiment_reference(p, {k: record[k] for k in ('resource', 'sha256', 'byte_count')}),
                        'spectral_evidence_reference': experiment_reference(p, record['prefixes'])})
        evidence.append({'plan': p, 'q': q, 'gap_assessment': deepcopy(gap),
            'coverage': prefixes['coverage'], 'coverage_scope': prefixes.get('coverage_scope', 'full_physical_space'),
            'state_precision': {'status': 'conditional_estimate_satisfied' if supported and leakage is not None and
                               leakage <= tolerance else 'unresolved',
                'leakage_frobenius_estimate': leakage, 'tolerance': tolerance,
                'meaning': 'residual over covered exterior separation; floating estimate, not a spectral count'}})
    return sources, evidence


def _chern_sources(params, session, model):
    """A rectangular grid within one physical two-parameter family.

    The last point is not a duplicated endpoint. Periodic seams are checked
    against H(parameter + period) before any frame overlaps are evaluated.
    """
    from autotqft.lattice.expressions import evaluate
    grid, names = params['grid_plans'], params['grid_parameters']
    nx, ny = len(grid), len(grid[0])
    if any(len(row) != ny for row in grid) or grid[0][0] != params['plan']:
        raise ValueError('Use a rectangular parameter grid starting with the declared experiment.')
    experiments = [p for row in grid for p in row]
    documents = [[experiment(session, p).document for p in row] for row in grid]
    if not set(names) <= set(model.document['instance']['parameters']):
        raise ValueError('Grid parameters must be declared physical Hamiltonian parameters.')
    periods = [evaluate(value) for value in params['periods']]
    if any(p.is_real is not True or p.is_positive is not True for p in periods):
        raise ValueError('Grid periods must be positive real physical expressions.')
    coordinates = [[evaluate(documents[i][0]['instance']['parameters'][names[0]]) for i in range(nx)],
                   [evaluate(documents[0][j]['instance']['parameters'][names[1]]) for j in range(ny)]]
    for values, period in zip(coordinates, periods):
        if (any(v.is_real is not True for v in values) or
                any((b-a).is_positive is not True for a, b in zip(values, values[1:])) or
                (period-values[-1]+values[0]).is_positive is not True):
            raise ValueError('Use increasing distinct grid coordinates covering less than one declared period.')
    def family(document):
        result = deepcopy(document)
        for name in names:
            result['instance']['parameters'].pop(name)
        return result
    base = family(documents[0][0])
    for i, row in enumerate(documents):
        for j, doc in enumerate(row):
            if (family(doc) != base or any(evaluate(doc['instance']['parameters'][name]) != coordinates[a][v]
                    for a, (name, v) in enumerate(zip(names, (i, j))))):
                raise ValueError('Chern grids vary only their two ordered parameters within one physical family.')
    sources, evidence = _parameter_sources(experiments, params['qs'][0], session, model, params.get('tolerance', 1e-7))
    return sources, evidence, {'shape': [nx, ny], 'documents': documents,
        'coordinates': [[documents[i][0]['instance']['parameters'][names[0]] for i in range(nx)],
                        [documents[0][j]['instance']['parameters'][names[1]] for j in range(ny)]]}


def _parameter_frames(experiments, q, session, memory_hint):
    """Load each archive once, retaining selected columns in the requested order."""
    selected, indices = {}, None
    sources = list(dict.fromkeys(experiments))
    for ordinal, p in enumerate(sources):
        numerical_progress(p, {'phase': 'transport_frame_start', 'completed': ordinal, 'total': len(sources), 'columns': q})
        try:
            result = retained_frame(session, p, memory_hint)
            current = getattr(result, 'physical_indices', None)
            if ordinal == 0:
                indices = None if current is None else current.copy()
            elif (current is None) != (indices is None) or current is not None and not np.array_equal(current, indices):
                raise ValueError('Transport frames changed their retained physical coordinates.')
            # A slice view would keep every full source spectrum resident.
            selected[p] = result.states[:, :q].copy()
            del result, current
        except Exception:
            numerical_progress(p, {'phase': 'transport_frame_failure', 'completed': ordinal, 'total': len(sources)})
            raise
        numerical_progress(p, {'phase': 'transport_frame_return', 'completed': ordinal+1, 'total': len(sources), 'columns': q})
    return [selected[p] for p in experiments], indices


def _chern_measurement(params, session, evidence, grid):
    from autotqft.realization import matrix_free, topological_observables as topo
    memory_hint, q, tolerance = params.get('memory_bytes'), params['qs'][0], params.get('tolerance', 1e-7)
    nx, ny = grid['shape']
    boundaries = []
    for axis, length in ((0, ny), (1, nx)):
        for point in range(length):
            document = grid['documents'][0][point] if axis == 0 else grid['documents'][point][0]
            shifted = deepcopy(document)
            name = params['grid_parameters'][axis]
            shifted['instance']['parameters'][name] = {'add': [document['instance']['parameters'][name], params['periods'][axis]]}
            observer = lambda event: numerical_progress(params['plan'], event)
            numerical_progress(params['plan'], {'phase': 'chern_boundary_start', 'completed': len(boundaries), 'total': nx+ny})
            try:
                operator = matrix_free.compile_hamiltonian(document, memory_bytes=memory_hint, observer=observer)
                checked = operator.check_same_action(shifted)
                del operator
            except Exception:
                numerical_progress(params['plan'], {'phase': 'chern_boundary_failure', 'completed': len(boundaries), 'total': nx+ny})
                raise
            boundaries.append({'axis': axis, 'point': point, **checked})
            numerical_progress(params['plan'], {'phase': 'chern_boundary_return', 'completed': len(boundaries), 'total': nx+ny})
    experiments = [p for row in params['grid_plans'] for p in row]
    frames, _ = _parameter_frames(experiments, q, session, memory_hint)
    value = topo.chern_grid([frames[i*ny:(i+1)*ny] for i in range(nx)], tolerance=tolerance,
                           observer=lambda event: numerical_progress(params['plan'], event))
    value.update(sampled_evidence=evidence,
        sampled_subspace_status='conditional_estimates_satisfied' if
            all(p['state_precision']['status'] == 'conditional_estimate_satisfied' for p in evidence) else 'unresolved',
        grid_parameters=params['grid_parameters'], periods=params['periods'], coordinates=grid['coordinates'],
        periodic_identification={'status': 'exact_sampled_seams', 'checks': boundaries,
            'meaning': 'identical physical H and factor basis under each declared parameter period at the sampled seams'},
        intervening_gap_status='unassessed; sampled gaps do not bound unsampled parameter points',
        tolerance=tolerance)
    return value


def _transport_measurement(params, session, model, evidence, coefficients):
    from autotqft.realization import observables as obs, topological_observables as topo
    q, memory_hint, tolerance = params['qs'][0], params.get('memory_bytes'), params.get('tolerance', 1e-7)
    frames, indices = _parameter_frames(params['path_plans'], q, session, memory_hint)
    if coefficients is not None:
        frames[0] = frames[0] @ coefficients
    endpoint = None
    if 'action' in params:
        operations = [{**step, 'matrix': obs.matrix_from_record(step['matrix'])}
                      if 'matrix' in step else step for step in params['action']]
        if indices is None:
            endpoint = obs.unitary_action(model, frames[-1], operations, memory_bytes=memory_hint)
        else:
            endpoint, transformed_indices = obs.compressed_unitary_action(
                model, frames[-1], indices, operations, memory_bytes=memory_hint)
            aligned, _ = obs.align_physical_frames([*frames, endpoint],
                [indices]*len(frames)+[transformed_indices], memory_bytes=memory_hint)
            frames, endpoint = aligned[:-1], aligned[-1]
    gaps = [(point['gap_assessment'] or {}).get('gap_lower_estimate') for point in evidence]
    measured = topo.parallel_transport(frames, endpoint_image=endpoint, tolerance=tolerance,
        gap_lower_estimates=gaps if all(g is not None for g in gaps) else None,
        observer=lambda event: numerical_progress(params['plan'], event))
    measured.update(sampled_evidence=evidence, tolerance=tolerance,
        basis='supplied complete unitary coefficients at the initial point' if 'state_coefficients' in params else 'initial retained eigenvector frame',
        sampled_subspace_status='conditional_estimates_satisfied' if
            all(p['state_precision']['status'] == 'conditional_estimate_satisfied' for p in evidence) else 'unresolved',
        endpoint_identification=('declared_physical_unitary; full Hamiltonian intertwining not checked' if
            'action' in params else 'identity; identical physical endpoint model'),
        path_convergence='unassessed; compare independently refined ordered paths',
        intervening_gap_status='unassessed; sampled gaps do not bound intervals between points')
    if 'mapping_class' in params:
        measured.update(declared_mapping_class=params['mapping_class'], cycle_action=params['cycle_action'], framing=params['framing'])
    if 'action' in params:
        measured['action_convention'] = ACTION_CONVENTION
    return measured


def _mes_selection(mes):
    """Declared physical columns remain identifiable even if contraction fails."""
    from autotqft.realization import observables as obs
    coefficients = mes[0][0]
    return {'source_count': coefficients.shape[0], 'selected_count': coefficients.shape[1],
            'coefficients': obs.matrix_record(coefficients)}


def _retained_mes_bases(selections, known, read):
    """Read chosen MES branches with their original physical-frame bindings."""
    from autotqft.realization import observables as obs
    bases, cycles, refs, grams = [], [], [], []
    coordinates, physical, method, options = None, None, None, None
    for selection in selections:
        ref = known.get(selection['measurement'])
        if ref is None:
            raise ValueError('Select a retained MES measurement from this numerical study or its bound history.')
        measured = read(ref)
        request, value = measured['request'], measured.get('result', {})
        mps_frame = measured.get('method') == 'finite_mps'
        if (measured['status'] != 'computed' or request['kind'] != 'mes' or
                value.get('status') not in {'candidate_bases_found', 'finite_overlap_bases_found'}):
            raise ValueError('Select a computed retained MES basis, including its finite-overlap qualifications.')
        sources = measurement_sources(measured, known, read, resource=ref['resource'])
        columns = _measurement_columns(measured, sources, resource=ref['resource'])
        if coordinates is not None and (columns != coordinates or sources[0]['document'] != physical or
                                        mps_frame != method):
            raise ValueError('MES bases require the same ordered original state coordinates and physical model.')
        if coordinates is None:
            coordinates, physical, method = columns, sources[0]['document'], mps_frame
            if mps_frame:
                options = {'candidate_plans': [s['plan'] for s in sources]}
            elif 'source_sector_analysis' in measured:
                options = {'sector_analysis': experiment_reference(ref['resource'], measured['source_sector_analysis'])['resource'],
                           'qs': [len(columns)]}
            else:
                options = {'plan': sources[0]['plan'], 'qs': [len(columns)]}
        chosen = selection['basis_index']
        if chosen >= len(value['bases']):
            raise ValueError('The selected MES basis was not found by the retained search.')
        coefficients = obs.matrix_from_record(value['bases'][chosen]['coefficients'])
        order = selection['column_order']
        if sorted(order) != list(range(coefficients.shape[1])):
            raise ValueError('Declare a complete column permutation, including the Abelian anchor convention.')
        coefficients = coefficients[:, order]
        if 'state_selection' in measured:
            coefficients = obs.matrix_from_record(measured['state_selection']['coefficients']) @ coefficients
        if coefficients.shape[0] != len(columns):
            raise ValueError('MES coefficients changed their original source coordinates.')
        bases.append(coefficients)
        cycles.append(value.get('boundary_cycle'))
        refs.append({k: ref[k] for k in ('resource', 'sha256', 'byte_count')})
        grams.append(value.get('candidate_gram_matrix'))
    return bases, cycles, refs, options, grams


def _correlation_evidence(params, known, read, *, recorded=None):
    historical_view = recorded is not None and 'source_frames' not in recorded
    ref = known.get(params['measurement'])
    if ref is None or not re.fullmatch(r'(history/s[0-9]{4}/)?measurements/m[0-9]+\.json', ref['resource']):
        raise ValueError('Select an original retained product measurement.')
    measured = read(ref)
    if not historical_view:
        bound = measurement_sources(measured, known, read, resource=ref['resource'])
        document = bound[0]['document']
        context = {'measurement': ref, 'instance': document['instance'],
            'selected_state': deepcopy(params['state']),
            'state_selection': measured.get('state_selection'),
            'frame_columns': [{'source_run': run, 'column': column} for run, column in
                              _measurement_columns(measured, bound, resource=ref['resource'])],
            'source_frames': [{**{k: row[k] for k in ('plan', 'source_run', 'source_plan', 'summary_reference')},
                               'method': row['request']['method'], 'sector': row['request'].get('sector'),
                               'quality': row['summary'].get('quality')}
                              for row in bound],
            'quality_scope': 'per-source evidence for the original measurement frame; selected_state and state_selection identify the analyzed column or projector; no combined precision or stronger certification'}
        if recorded is not None and all('method' not in row for row in recorded['source_frames']):
            # Reopen the original frame-wide attribution without rewriting it
            # or using it for a new selected-state or projector analysis.
            context['method'] = bound[0]['request']['method']
            for row in context['source_frames']:
                row.pop('method')
        for field in ('spectral_evidence_reference', 'source_sector_analysis'):
            if field in measured:
                name = ('historical_anchor_'+field if field == 'spectral_evidence_reference' and
                        'source_sector_analysis' in measured else field)
                context[name] = experiment_reference(ref['resource'], measured[field])
        sources = [ref]
        for row in bound:
            sources.extend(row[k] for k in ('source_run', 'source_plan') if row[k] not in sources)
        return document, measured, context, sources
    # Completed analyses retain the single-anchor view originally recorded.
    # It is never used for a new correlation analysis or written back to history.
    source = experiment_reference(ref['resource'], measured['source_run'])
    if known.get(source['resource']) != source:
        raise ValueError('The correlation measurement lost its original run.')
    run = read(source)
    key = experiment_reference(source['resource'], {'resource': run['plan']})['resource']
    experiment_ref = known.get(experiment_reference(key, {'resource': 'plans/'+run['plan']+'/request.json'})['resource'])
    if (experiment_ref is None or run['status'] != 'computed' or
            experiment_reference(ref['resource'], {'resource': measured['request']['plan']})['resource'] != key):
        raise ValueError('The correlation source must retain its original computed experiment.')
    experiment_id = read(experiment_ref)
    document = read(experiment_reference(source['resource'], experiment_id['model']))
    context = {'measurement': ref, 'source_run': source, 'source_plan': experiment_ref,
        'summary_reference': experiment_reference(source['resource'], run['summary']),
        'method': experiment_id['method'], 'sector': experiment_id.get('sector'),
        'instance': document['instance'], 'state_selection': measured.get('state_selection'),
        'quality_scope': 'original bound measurement, summary and spectral/variational evidence; no stronger certification'}
    for field in ('spectral_evidence_reference', 'source_sector_analysis'):
        if field in measured:
            context[field] = experiment_reference(ref['resource'], measured[field])
    if 'candidate_plans' in measured['request']:
        context['candidate_plans'] = [experiment_reference(ref['resource'], {'resource': p})['resource']
                                      for p in measured['request']['candidate_plans']]
    return document, measured, context, [ref, source, experiment_ref]


def _correlation_record_memory(session, reference):
    """Estimate a source before decoding it; existing text needs no new load.

    Include JSON text/copies, scalar objects, containers and conversion work.
    Counting punctuation inside strings only adds spare capacity. These are
    conservative representation allowances, not an exact peak prediction.
    A bound source outside the text catalogue uses a larger per-byte allowance.
    """
    size = reference['byte_count']
    raw = session.resources.get(reference['resource'])
    if raw is None:
        return 256 + 64*size
    return 256 + 8*size + 128*sum(raw.count(mark) for mark in (b'{', b'[', b',', b':'))


@verb({'measurement': TEXT,
       'operators': {'type': 'array', 'minItems': 1, 'items': PRODUCTS['items']['properties']['operators']['items']},
       'state': {'oneOf': [
           {'type': 'object', 'additionalProperties': False, 'required': [key], 'properties': {key: POSITIVE_INT}}
           for key in ('state_index', 'q')]},
       'momenta': {'type': 'array', 'minItems': 1, 'items': {'type': 'array', 'minItems': 1, 'items': {'type': 'number'}}},
       'second_moment': {'type': 'object', 'additionalProperties': False,
           'required': ['peak', 'axes', 'channel', 'assumptions'], 'properties': {
               'peak': {'type': 'array', 'minItems': 1, 'items': {'type': 'number'}},
               'axes': {**FACTORS, 'minItems': 1}, 'channel': {'type': 'string', 'enum': ['raw', 'connected']},
               'assumptions': TEXT}},
       'memory_bytes': {**POSITIVE_INT,
           'description': 'Optional prior memory estimate in bytes; not an execution limit. The analysis estimates its actual source and output requirements.'},
       'reason': TEXT},
      ('measurement', 'operators', 'state', 'momenta', 'reason'))
def analyze_correlations(params, session):
    """Analyze saved finite correlations without loading states or fitting a phase."""
    from autotqft.lattice.geometry import Geometry
    from autotqft.lattice.model import resolve_spaces, assign_spaces
    from autotqft.realization import observables
    from types import SimpleNamespace
    session.mutable()
    known = evidence_sources(session.ledger, session.history)
    known.update({r['resource']: r for r in session.ledger.get('measurements', [])})
    n = len(params['operators'])
    dimension = max(len(session.document['lattice']['vectors']), max(map(len, params['momenta'])))
    second = params.get('second_moment', {})
    axes = len(second.get('axes', []))
    # Retained Python records and JSON text/bytes grow with the requested
    # momentum grid, even for a one-site moment matrix. Include the request
    # copies, repeated peak/shift records and serialization in the estimate.
    request_storage = 8*len(encoded(params))
    output_storage = ((len(params['momenta'])+3*axes)*(2048+1024*dimension) +
                      axes*(2048+4*len(second.get('assumptions', '').encode('utf-8'))))
    retained = sum(len(raw) for raw in session.resources.values())
    source_storage, source_bytes = 0, 0
    read = evidence_reader(session)

    def read_source(reference):
        nonlocal source_storage, source_bytes
        # Account for each retained decoded object before the JSON reader.
        # Repeated source reads may coexist in the original multi-frame context.
        source_storage += _correlation_record_memory(session, reference)
        source_bytes += reference['byte_count']
        return read(reference)

    document, measured, context, sources = _correlation_evidence(params, known, read_source)
    # Local definitions and physical coordinates suffice; never compile H
    # or deserialize a saved state just to Fourier-transform its moments.
    geometry = Geometry(document['lattice'], document['instance'], document.get('reference_order'))
    spaces = resolve_spaces(document)
    assignment = assign_spaces(geometry, spaces, document['assignment'])
    selected = {(assignment[o['factor_index']], o['operator']) for o in params['operators']
                if 0 <= o['factor_index'] < len(assignment)}
    estimate = (5*(2**20 + 2048*n*n + retained + source_storage +
        request_storage + output_storage + sum(512*spaces[s].dimension**2 for s, _ in selected))+3)//4
    result = observables.correlation_analysis(SimpleNamespace(document=document, geometry=geometry,
        spaces=spaces, assignment=assignment), measured, **{k: params[k]
        for k in ('operators', 'state', 'momenta', 'second_moment') if k in params})
    output = {'request': deepcopy(params), 'sources': sources, 'source_context': context,
              'result': result, 'resource_estimate': {'estimated_peak_bytes': estimate,
                  'initial_estimate_bytes': params.get('memory_bytes'),
                  'serialized_source_bytes': source_bytes, 'source_storage_bytes_upper': source_storage,
                  'scope': 'memory requirements with spare capacity for concurrent execution; not an execution limit',
                  'request_storage_bytes_upper': request_storage, 'output_storage_bytes_upper': output_storage},
              'input_bindings': deepcopy(session.ledger['input_bindings'])}
    calculation_estimate(session, output['resource_estimate'], [row['plan'] for row in context['source_frames']])
    ref = session.store('size-analyses/f%04d.json' % (len(session.ledger.get('size_analyses', []))+1), encoded(output))
    session.ledger.setdefault('size_analyses', []).append(ref)
    return {**ref, 'status': result['status'], 'reason': result.get('reason'),
            'resource_estimate': output['resource_estimate'],
            'missing_product_count': result.get('missing_product_count', 0)}


def _measurement_request(params, known, read, *, historical=False):
    """Resolve the one declared source; inferred fields are never a new request."""
    selectors = {'plan', 'sector_analysis', 'candidate_plans', 'mes_bases'} & set(params)
    if not selectors or not historical and len(selectors) != 1:
        raise ValueError('Declare exactly one source: experiment_id, sector_analysis, candidate_experiment_ids or mes_bases.')
    resolved, mes = deepcopy(params), None
    if historical and 'mes_bases' in params and 'plan' in params:
        # Old attempts already declared all frame selectors, including failed
        # reuse attempts. Reading one must not retry today's MES analysis.
        return resolved, None
    if 'mes_bases' in params:
        if not historical and 'qs' in params:
            raise ValueError('Retained MES bases already bind their source count; do not repeat qs.')
        mes = _retained_mes_bases(params['mes_bases'], known, read)
        if not historical and 'state_coefficients' in params:
            raise ValueError('The MES basis already selects its physical coefficients; do not supply state_coefficients as well.')
        resolved.update(mes[3])
    if 'sector_analysis' in resolved:
        reference = known.get(resolved['sector_analysis'])
        if reference is None:
            raise ValueError('Select a retained sector comparison.')
        comparison = read(reference)
        if not comparison['result']['levels']:
            raise ValueError('A measured union needs retained physical columns.')
        if historical and params.get('plan') and params['plan'] not in [
                experiment_reference(reference['resource'], {'resource': p})['resource'] for p in comparison['request']['plans']]:
            raise ValueError('The historical anchor is not a member of its sector comparison.')
        resolved['plan'] = experiment_reference(reference['resource'],
            {'resource': comparison['result']['levels'][0]['source']})['resource']
    elif 'candidate_plans' in resolved:
        if not resolved['candidate_plans']:
            raise ValueError('Select a nonempty ordered MPS candidate list.')
        resolved['plan'] = resolved['candidate_plans'][0]
    return resolved, mes


def retained_measurement_view(value):
    """Convert the retired MES-overlap option after checking original bytes.

    This small JSON view never rewrites, reruns or requalifies the observation.
    The old option controlled input checks as well as finite-overlap labels;
    retain that precision rather than assigning today's fixed input default.
    Live calls continue to accept only `overlap_tolerance` for this kind.
    """
    request = value.get('request', {})
    if request.get('kind') != 'modular_s' or 'tolerance' not in request:
        return value
    if 'overlap_tolerance' in request:
        raise ValueError('A retained MES overlap declares conflicting tolerance options.')
    request = deepcopy(request)
    tolerance = request.pop('tolerance')
    request['overlap_tolerance'] = tolerance
    result = deepcopy(value.get('result', {}))
    if result:
        result.setdefault('input_consistency_tolerance', tolerance)
        result.setdefault('overlap_tolerance', tolerance)
    return {**value, 'request': request, **({'result': result} if 'result' in value else {})}


def measurement_dependencies(params, ledger, read, *, history=None):
    """Bind the selected MES/sector evidence through the ordinary source resolver.

    A resource name is not its scientific identity. Capture the original
    bindings actually read, including a MES basis's underlying sector snapshot;
    unrelated catalogue additions do not change the calculation.
    """
    known = evidence_sources(ledger, history)
    known.update({r['resource']: r for r in ledger.get('measurements', [])})
    dependencies = {}
    def bound_read(ref):
        value = read(ref)
        dependencies[ref['resource']] = {k: ref[k] for k in ('resource', 'sha256', 'byte_count')}
        return value
    resolved, _ = _measurement_request(params, known, bound_read)
    if 'sector_analysis' in resolved:
        _sector_comparison_source(resolved['sector_analysis'], known, bound_read)
    return [dependencies[name] for name in sorted(dependencies)]


def _mes_overlap(params, request, session, mes, read):
    """Interferometry of saved small matrices; no state load or contraction."""
    from autotqft.realization import observables as obs, topological_observables as topo, mps_observables as native
    bases, cycles, refs, _, metrics = mes
    from autotqft.realization.numerical_precision import MODULAR_INPUT_TOLERANCE
    memory_hint, overlap_tolerance = params.get('memory_bytes'), params.get('overlap_tolerance', 1e-7)
    selected = experiment(session, params['plan'])
    document = selected.document
    if len(document['instance']['shape']) != 2 or not all(document['instance']['periodic']):
        raise ValueError('A modular interpretation requires a two-dimensional periodic geometry.')
    peak = (128*2**20 + resident_overhead(session, 128*2**20)['resident_overhead_bytes'] +
            8192*sum(b.size for b in bases))
    output = {'request': request, 'source_measurements': refs,
              'input_bindings': deepcopy(session.ledger['input_bindings']),
              'resource_estimate': {'estimated_peak_bytes': peak, 'initial_estimate_bytes': memory_hint,
                  'retained_state_load_bytes': 0, 'scope': 'Retained coefficient/metric matrices and interpreter allowance.'},
              'scope': 'Finite MES overlap in original saved coordinates; physical interpretation remains conditional.'}
    if selected.request['method'] == 'finite_mps':
        output['method'] = 'finite_mps'
        output['source_trials'] = []
        for key in params['candidate_plans']:
            record = experiment(session, key).record
            output['source_trials'].append({'plan': key,
                'source_run': experiment_reference(key, {k: record[k] for k in ('resource', 'sha256', 'byte_count')}),
                'state_reference': experiment_reference(key, record['arrays']),
                'summary_reference': experiment_reference(key, record['summary'])})
    elif 'sector_analysis' in params:
        source = _sector_measurement_source(params, session, read=read)
        output.update(source_sector_analysis=source['reference'], source_sectors=source['sources'],
                      sector_levels=source['levels'], sector_prefix_evidence=source['prefixes'])
    else:
        output['source_run'] = experiment_reference(params['plan'],
            {k: selected.record[k] for k in ('resource', 'sha256', 'byte_count')})
        output['spectral_evidence_reference'] = experiment_reference(params['plan'], selected.record['prefixes'])
    if output.get('method') == 'finite_mps' and any(g is None for g in metrics):
        output.update(status='unavailable', reason='retained_MES_candidate_metric_not_recorded')
    else:
        try:
            recorded_metrics = [g for g in metrics if g is not None]
            if recorded_metrics:
                # All cuts have the same original coordinate bindings. One
                # retained metric also serves an older cut of those same states.
                grams = [obs.matrix_from_record(g) for g in recorded_metrics]
                if any(g.shape != grams[0].shape or np.linalg.norm(g-grams[0], 'fro') >
                       MODULAR_INPUT_TOLERANCE*max(1., float(np.linalg.norm(grams[0], 'fro'))) for g in grams[1:]):
                    raise ValueError('Retained MES metrics disagree in their common original coordinates.')
                measured = native.modular_s_from_gram(grams[0], bases, cycles, overlap_tolerance=overlap_tolerance)
            else:
                evaluator = topo.modular_s_two_bases if len(bases) == 2 else topo.modular_s_three_bases
                measured = evaluator(bases, cycles, overlap_tolerance=overlap_tolerance)
            output.update(status='computed', result=measured)
        except dense_reference.ReferenceUnavailable as exc:
            output.update(status='unavailable', reason=str(exc))
        except ValueError:
            raise
        except Exception:
            log_failure()
            output.update(status='implementation_failure', reason='MES overlap failed; inspect the trusted worker log.')
    calculation_estimate(session, output['resource_estimate'],
        params.get('candidate_plans', [r['plan'] for r in output.get('source_sectors', [])] or [params['plan']]))
    ref = session.store(session.measurement_key(), encoded(output))
    session.ledger.setdefault('measurements', []).append(ref)
    return {**ref, 'request': request, 'status': output['status'], 'resource_estimate': output['resource_estimate']}


def measurement_sources(measured, known, read, *, resource=''):
    """Resolve original saved runs, without loading states or choosing an anchor.

    The ordered columns of a union are already recorded in sector_levels;
    MPS candidates are already ordered in source_trials. Keep those bindings
    and their individual diagnostics instead of inventing a combined quality.
    """
    qualify = lambda r: experiment_reference(resource, r)
    if 'source_sector_analysis' in measured:
        selected = {qualify({'resource': level['source']})['resource']
                    for level in measured['sector_levels']}
        references = [qualify(row['source_run']) for row in measured['source_sectors']
                      if qualify({'resource': row['plan']})['resource'] in selected]
    elif 'source_trials' in measured:
        references = [qualify(row['source_run']) for row in measured['source_trials']]
    else:
        references = [qualify(measured['source_run'])]
    rows = []
    for reference in references:
        if known.get(reference['resource']) != reference:
            raise ValueError('The measurement lost an original source run.')
        run = read(reference)
        scoped = lambda r: experiment_reference(reference['resource'], r)
        key = scoped({'resource': run['plan']})['resource']
        experiment_ref = known.get(scoped({'resource': 'plans/'+run['plan']+'/request.json'})['resource'])
        if run['status'] != 'computed' or experiment_ref is None:
            raise ValueError('The measurement needs its original computed sources.')
        experiment_id = read(experiment_ref)
        summary_ref = scoped(run['summary'])
        rows.append({'plan': key, 'source_run': reference, 'source_plan': experiment_ref,
                     'summary_reference': summary_ref, 'request': experiment_id,
                     'summary': read(summary_ref), 'document': read(scoped(experiment_id['model']))})
    if not rows or any(row['document'] != rows[0]['document'] for row in rows):
        raise ValueError('Measurement sources must describe one identical physical Hamiltonian.')
    return rows


def _measurement_columns(measured, sources, *, resource=''):
    """The original run/column coordinates; energy ordering is not identity."""
    by_experiment = {s['plan']: s['source_run'] for s in sources}
    if 'sector_levels' in measured:
        return [(by_experiment[experiment_reference(resource, {'resource': v['source']})['resource']],
                 v['sector_index']) for v in measured['sector_levels']]
    if measured.get('method') == 'finite_mps':
        return [(s['source_run'], 1) for s in sources]
    count = measured.get('state_selection', {}).get('source_count') or max(measured['request']['qs'])
    return [(sources[0]['source_run'], i+1) for i in range(count)]


def _entropy_sample(sample, quantity, known, read, *, recorded=None):
    """Select an original scalar and its physical context without loading a state."""
    if 'state_index' not in sample:
        raise ValueError('Select the original state index for an entropy comparison.')
    historical_view = recorded is not None and 'state_sources' not in recorded
    ref = known.get(sample['measurement'])
    if ref is None or not re.fullmatch(r'(history/s[0-9]{4}/)?measurements/m[0-9]+\.json', ref['resource']):
        raise ValueError('Select a retained measurement from this study or its bound history.')
    measured = read(ref)
    qualify = lambda r: experiment_reference(ref['resource'], r)
    request = measured['request']
    region_entropy = quantity in {'entropy_nats', 'renyi2_nats'}
    expected_kind = 'entanglement' if region_entropy else 'tee'
    if request['kind'] != expected_kind or region_entropy != ('region_index' in sample):
        raise ValueError('Select an entropy region or a TEE state with the matching quantity.')
    bound = measurement_sources(measured, known, read, resource=ref['resource'])
    # Historical comparison files recorded the arbitrary anchor's context.
    # Reopen that original view only when validating such a completed file;
    # every new analysis uses the actual contributing columns below.
    context = (measurement_sources({'source_run': measured['source_run']}, known, read,
                                   resource=ref['resource'])[0] if historical_view else bound[0])
    source = context['source_run']
    key, experiment_ref, experiment_id = context['plan'], context['source_plan'], context['request']
    qualify_run = lambda r: experiment_reference(source['resource'], r)
    document, summary_ref, summary = context['document'], context['summary_reference'], context['summary']
    mps = experiment_id['method'] == 'finite_mps'
    if mps and 'state_selection' not in measured and sample['state_index'] != 1:
        raise ValueError('A single retained MPS has only state_index=1.')
    state_count = (measured.get('state_selection', {}).get('selected_count') or max(request.get('qs', [1])))
    if sample['state_index'] > state_count:
        raise ValueError('Select an actually measured pure state, not an unmeasured prefix or ensemble.')
    data = measured.get('result', {})
    regions = request.get('regions')
    if region_entropy:
        # Default native prefix entropies and ED default cuts are resolved from
        # the original output, never from today's geometry or contraction code.
        if 'regions' in data:
            rows = data['regions']
            if sample['region_index'] >= len(rows):
                raise ValueError('Select an original measured region index.')
            region = rows[sample['region_index']]
            regions = [region['factor_indices']]
            row = region if mps and 'states' not in region else region['states'][sample['state_index']-1]
        elif mps and 'entropy' in data:
            i = sample['region_index']
            if i >= len(data['entropy']):
                raise ValueError('Select an original measured chain prefix.')
            regions, row = [list(range(data['prefix_lengths'][i]))], {'entropy_nats': data['entropy'][i]}
        else:
            if regions is None or sample['region_index'] >= len(regions):
                raise ValueError('An unavailable measurement needs an explicitly requested region.')
            regions, row = [regions[sample['region_index']]], {}
    else:
        rows = data.get('states', [])
        row = rows[sample['state_index']-1] if rows else {}
    status = row.get('status', measured['status'])
    prefix_canonicality = None
    if (mps and region_entropy and 'entropy' in data and
            (recorded is None or 'prefix_canonicality' in recorded)):
        # Stored S values of a noncanonical native mixer return need not be
        # physical Schmidt values. New diagnostics measure a canonicalized
        # copy; older ones can only use their original state's norm test.
        # Reopening a completed comparison preserves its original view.
        defect = data.get('canonical_norm_defect', summary.get('quality', {}).get('canonical_norm_defect'))
        if defect is not None and (type(defect) not in {int, float} or
                                   not math.isfinite(defect) or defect < 0):
            raise ValueError('A retained canonical norm defect must be a finite nonnegative scalar.')
        # The same norm-test tolerance as the physical MPS entropy measurement;
        # this checks canonical form, not ground-state or entropy convergence.
        prefix_canonicality = {'norm_defect': defect, 'tolerance': 1e-8}
        if status == 'computed':
            if defect is None:
                status = 'canonical_form_not_recorded'
            elif defect > prefix_canonicality['tolerance']:
                status = 'diagnostic_only_noncanonical'
    if mps and data.get('parity', {}).get('status') == 'mixed':
        status = 'diagnostic_only_parity_mixed'
    assignment = document['assignment']
    spaces = set(assignment.values()) if isinstance(assignment, dict) else {r['space'] for r in assignment}
    if mps and region_entropy and 'entropy' in data and any(
            -1 in document['local_spaces'][s].get('parity', []) for s in spaces):
        # Historical chain-prefix diagnostics do not record a physical parity
        # check. Do not silently strengthen them into qualified fermion EE.
        status = 'physical_parity_not_recorded'
    if quantity == 'renyi2_nats' and status == 'computed' and row.get(quantity) is None:
        status = 'quantity_not_recorded'
    value = row.get(quantity) if measured['status'] == 'computed' and status == 'computed' else None
    if value is not None and (type(value) not in {float, int} or not math.isfinite(value)):
        raise ValueError('A retained entropy value must be a finite double-precision scalar.')
    scope = {k: deepcopy(measured[k]) for k in ('state_selection', 'spectral_evidence', 'sector_prefix_evidence') if k in measured}
    for k in ('spectral_evidence_reference', 'source_sector_analysis'):
        if k in measured:
            scope[k] = qualify(measured[k])
    if not historical_view and 'source_sector_analysis' in scope:
        for field in ('spectral_evidence', 'spectral_evidence_reference'):
            if field in scope:
                scope['historical_anchor_'+field] = scope.pop(field)
    sector = deepcopy(experiment_id.get('sector'))
    refs = [ref, source, experiment_ref]
    if 'source_sector_analysis' in scope:
        union_ref = scope['source_sector_analysis']
        if known.get(union_ref['resource']) != union_ref:
            raise ValueError('The entropy measurement lost its original sector union.')
        union = read(union_ref)['result']
        # A union's search space is not its anchor momentum block. Compare a
        # fully accounted partition with the same unsplit physical domain;
        # returned-state coverage/precision remain in the original evidence.
        if union['observed_sector_dimension'] == union['full_dimension']:
            label = union.get('charge_label')
            sector = {'charges': sector['charges'], 'label': label} if label else None
        else:
            sector = {'selected_sector_union': union_ref}
    diagnostic = row.get(quantity) if value is None else None
    nested_diagnostic = (value is None and 'schmidt_diagnostic' in row and
                         (recorded is None or 'diagnostic_source' in recorded))
    if nested_diagnostic:
        diagnostic = row['schmidt_diagnostic'].get(quantity)
    point = {'selection': deepcopy(sample), 'measurement': ref, 'plan': key,
        'source_run': source, 'source_plan': experiment_ref, 'summary_reference': summary_ref,
        'instance': document['instance'], 'sector': sector,
        'source_plan_sector': experiment_id.get('sector'),
        'state_index': sample['state_index'], 'state_context': scope,
        'regions': regions, 'construction': request.get('construction'),
        'status': status, 'value_nats': value, 'quality': summary.get('quality'),
        'energy': None if mps and 'mes_bases' in request else summary.get('energy', row.get('energy')),
        'mps_options': experiment_id.get('solver_options', {}).get('options') if mps else None,
        'initial_plan': qualify_run({'resource': experiment_id['initial_state']['plan']})['resource'] if experiment_id.get('initial_state') else None,
        'diagnostic_value_nats': diagnostic}
    if nested_diagnostic:
        point['diagnostic_source'] = 'schmidt_diagnostic'
    if prefix_canonicality is not None:
        point['prefix_canonicality'] = prefix_canonicality
    # Completed comparisons without diagnostic_source retain their original
    # top-level diagnostic, including a null value from the older consumer.
    # Identity is the selected column in its original bound frame, not the
    # coverage/precision diagnostics or the other columns measured alongside it.
    # Declared coefficients also distinguish unavailable transformed requests.
    coefficients = request.get('state_coefficients')
    if 'mes_bases' in request:
        _, selected_mes = _measurement_request(request, known, read, historical=True)
        coefficients = measured.get('state_selection', {}).get('coefficients')
        from autotqft.realization import observables as obs
        if coefficients != obs.matrix_record(selected_mes[0][0]):
            raise ValueError('The measured entropy changed its retained MES coefficients.')
    column = [(sample['state_index'], 1., 0.)]
    if coefficients is not None:
        real, imaginary = coefficients['real'], coefficients['imaginary']
        index = sample['state_index']-1
        if len(real) != len(imaginary) or any(index >= len(row) for row in real+imaginary):
            raise ValueError('Select an actually declared coefficient column.')
        column = [(i+1, r[index], c[index]) for i, (r, c) in enumerate(zip(real, imaginary))
                  if r[index] != 0 or c[index] != 0]
    coordinates = _measurement_columns(measured, bound, resource=ref['resource'])
    if not column or any(i > len(coordinates) for i, _, _ in column):
        raise ValueError('A coefficient column extends beyond its saved physical frame.')
    identity = [(coordinates[i-1][0], coordinates[i-1][1], real, imaginary)
                for i, real, imaginary in column]
    identity.sort(key=lambda v: (v[0]['resource'], v[1]))
    if not historical_view:
        state_sources = []
        for original in bound:
            contributions = [(index, real, imaginary) for run_ref, index, real, imaginary in identity
                             if run_ref == original['source_run']]
            if not contributions:
                continue
            summary, experiment_id = original['summary'], original['request']
            residuals = summary.get('quality', {}).get('residuals', [])
            columns = [{'column': index, 'coefficient': {'real': real, 'imaginary': imaginary},
                        'energy': summary.get('energies', [summary.get('energy')])[index-1],
                        'residual_norm': residuals[index-1] if index <= len(residuals) else None}
                       for index, real, imaginary in contributions]
            state_sources.append({**{k: original[k] for k in ('plan', 'source_run', 'source_plan', 'summary_reference')},
                'method': experiment_id['method'], 'sector': experiment_id.get('sector'),
                'columns': columns, 'quality': summary.get('quality'),
                'mps_options': experiment_id.get('solver_options', {}).get('options') if mps else None,
                'initial_plan': experiment_reference(original['source_run']['resource'],
                    {'resource': experiment_id['initial_state']['plan']})['resource'] if experiment_id.get('initial_state') else None})
        # One common physical context, plus each contributing source's evidence.
        for k in ('plan', 'source_run', 'source_plan', 'summary_reference', 'source_plan_sector',
                  'quality', 'mps_options', 'initial_plan'):
            point.pop(k)
        point['state_sources'] = state_sources
        refs = [ref]
        for original in state_sources:
            refs.extend(original[k] for k in ('source_run', 'source_plan') if original[k] not in refs)
    if recorded is not None and (historical_view or
            all('method' not in source for source in recorded['state_sources'])):
        # Earlier completed points attributed the first/anchor method to the
        # whole state. Validate that recorded view, never emit it for new work.
        point['method'] = context['request']['method']
        for source in point.get('state_sources', []):
            source.pop('method')
    if historical_view and 'source_plan_sector' not in recorded:
        point['sector'] = point.pop('source_plan_sector')
    return point, document, refs, identity


def _action_comparison_evidence(params, known, read):
    """Resolve original MES actions or cut overlaps and their correspondence."""
    from autotqft.realization import observables as obs
    from autotqft.realization.numerical_precision import OVERLAP_CONSISTENCY_TOLERANCE
    sizes = params['comparison'] == 'size' and params['quantity'] in {'relative_twists', 'modular_s'}
    if sizes:
        if ('overlaps' in params or set(params['samples'][0]) != {'measurement'} or
                any(set(s) not in ({'measurement', 'column_order'}, {'measurement', 'basis_column_orders'})
                    for s in params['samples'][1:])):
            raise ValueError('Size comparisons need explicit column orders for every later sample and no cross-size overlaps.')
    elif (params['comparison'] != 'refinement' or len(params['samples']) != 2 or
            any(set(s) != {'measurement'} for s in params['samples']) or 'sector_sequence' in params):
        raise ValueError('Compare two saved MES actions at the same physical instance.')
    frames, sources, documents = [], [], []
    def selected(resource):
        ref = known.get(resource)
        if ref is None or not re.fullmatch(r'(history/s[0-9]{4}/)?measurements/m[0-9]+\.json', resource):
            raise ValueError('Select an original retained measurement.')
        value = retained_measurement_view(read(ref))
        if value['status'] != 'computed':
            raise ValueError('An action comparison requires computed measurements.')
        if ref not in sources:
            sources.append(ref)
        return ref, value
    def column_key(run, column):
        return run['resource'], run['sha256'], run['byte_count'], column
    for sample in params['samples']:
        ref, value = selected(sample['measurement'])
        request = value['request']
        if params['quantity'] == 'modular_s' and request['kind'] == 'modular_s':
            selections = deepcopy(request['mes_bases'])
            if len(selections) not in (2, 3):
                raise ValueError('Select an original two- or three-cut MES measurement.')
            for selection in selections:
                selection['measurement'] = experiment_reference(ref['resource'], {'resource': selection['measurement']})['resource']
            coefficients, cycles, mes_refs, _, metrics = _retained_mes_bases(selections, known, read)
            if ([experiment_reference(ref['resource'], v) for v in value.get('source_measurements', [])] != mes_refs or
                    value['result'].get('cycles') != cycles):
                raise ValueError('The cut overlap lost its original MES measurement bindings.')
            mes = read(mes_refs[0])
            bound = measurement_sources(mes, known, read, resource=mes_refs[0]['resource'])
            columns = _measurement_columns(mes, bound, resource=mes_refs[0]['resource'])
            if [b['source_run'] for b in measurement_sources(value, known, read, resource=ref['resource'])] != [b['source_run'] for b in bound]:
                raise ValueError('The cut overlaps and MES lost their common original state coordinates.')
            documents.append(bound[0]['document'])
            frames.append({'measurement': ref, 'value': value, 'projection': value['result'],
                'columns': columns, 'keys': [column_key(*v) for v in columns],
                'coefficients': coefficients, 'metrics': metrics,
                'regions': [read(r)['result']['factor_indices'] for r in mes_refs],
                'cycle': cycles, 'document': bound[0]['document'],
                'sectors': [b['request'].get('sector') for b in bound],
                'mes_bases': [{**selection, 'measurement': original} for selection, original in zip(selections, mes_refs)]})
            continue
        if request['kind'] != 'mapping_class' or len(request.get('mes_bases', [])) != 1:
            raise ValueError('Select physical-action measurements in one retained MES basis each.')
        selection = deepcopy(request['mes_bases'][0])
        selection['measurement'] = experiment_reference(ref['resource'], {'resource': selection['measurement']})['resource']
        coefficients, cycles, mes_refs, _, metrics = _retained_mes_bases([selection], known, read)
        if [experiment_reference(ref['resource'], v) for v in value.get('source_measurements', [])] != mes_refs:
            raise ValueError('The action lost its original MES measurement binding.')
        mes = read(mes_refs[0])
        bound = measurement_sources(mes, known, read, resource=mes_refs[0]['resource'])
        columns = _measurement_columns(mes, bound, resource=mes_refs[0]['resource'])
        action_sources = measurement_sources(value, known, read, resource=ref['resource'])
        if [b['source_run'] for b in action_sources] != [b['source_run'] for b in bound]:
            raise ValueError('The action and MES lost their common original state coordinates.')
        documents.append(bound[0]['document'])
        frames.append({'measurement': ref, 'value': value,
            'projection': value['result'].get('projection', value['result']), 'coefficients': coefficients[0],
            'columns': columns, 'keys': [column_key(*v) for v in columns],
            'metric': metrics[0], 'cycle': cycles[0], 'region': mes['result']['factor_indices'],
            'document': bound[0]['document'],
            'sectors': [b['request'].get('sector') for b in bound],
            'mes_basis': {**selection, 'measurement': mes_refs[0]}})
    context = {'frames': [{'measurement': f['measurement'],
        **({'mes_bases': f['mes_bases']} if 'mes_bases' in f else {'mes_basis': f['mes_basis']}),
        'columns': [{'source_run': run, 'column': column} for run, column in f['columns']]}
        for f in frames], 'overlaps': [],
        'scope': 'Original physical-state coordinates and MES selections; no inferred anyon labels.'}
    cuts = 'mes_bases' in frames[0]
    if any(('mes_bases' in f) != cuts for f in frames):
        raise ValueError('Keep one extraction convention: generator actions or MES cut overlaps.')
    if sizes:
        field = 'basis_column_orders' if cuts else 'column_order'
        if any(set(sample) != {'measurement', field} for sample in params['samples'][1:]):
            raise ValueError('Keep one extraction convention: column_order for generators, basis_column_orders for cut overlaps.')
        families = []
        for document in documents:
            family = deepcopy(document)
            family['instance'].pop('shape')
            families.append(family)
        if any(f != families[0] for f in families[1:]):
            raise ValueError('Hold the Hamiltonian, couplings and boundary family fixed across sizes.')
        if any(f['cycle'] != frames[0]['cycle'] or
               f['value']['request'].get('cycle_action') != frames[0]['value']['request'].get('cycle_action') or
               f['projection'].get('action_convention') != frames[0]['projection'].get('action_convention')
               for f in frames[1:]):
            raise ValueError('Cross-size modular comparisons require consistent MES cycles and physical-action directions.')
        if any(any(s is not None for s in f['sectors']) or f['value'].get('source_sector_analysis')
               for f in frames) and not params.get('sector_sequence'):
            raise ValueError('Declare sector_sequence, including charge/filling and sector correspondence across sizes.')
        context.update(physical_instances=[d['instance'] for d in documents],
                       source_sectors=[f['sectors'] for f in frames],
                       physical_correspondence='caller_declared_not_verified')
        return frames, {}, context, sources
    if (documents[0] != documents[1] or frames[0]['cycle'] != frames[1]['cycle'] or
            frames[0]['regions' if cuts else 'region'] != frames[1]['regions' if cuts else 'region'] or any(
            frames[0]['value']['request'].get(k) != frames[1]['value']['request'].get(k)
            for k in ('action', 'cycle_action')) or
            frames[0]['projection'].get('action_convention') != frames[1]['projection'].get('action_convention')):
        raise ValueError('Hold the physical Hamiltonian, geometry, MES cut and ket action fixed.')
    entries = {}
    def insert(a, b, z):
        if (a, b) in entries and abs(entries[a, b]-z) > OVERLAP_CONSISTENCY_TOLERANCE*max(1., abs(z)):
            raise ValueError('Retained physical overlap measurements disagree.')
        entries[a, b], entries[b, a] = z, np.conjugate(z)
    for frame in frames:
        for metric in frame['metrics'] if cuts else [frame['metric']]:
            if metric is None:
                continue
            gram = obs.matrix_from_record(metric)
            if gram.shape != (len(frame['keys']),)*2:
                raise ValueError('The candidate Gram matrix changed its original coordinates.')
            for i, a in enumerate(frame['keys']):
                for j, b in enumerate(frame['keys']):
                    insert(a, b, gram[i, j])
    for resource in params.get('overlaps', []):
        ref, measured = selected(resource)
        bound = measurement_sources(measured, known, read, resource=ref['resource'])
        if bound[0]['document'] != documents[0]:
            raise ValueError('Overlap measurements must use the same physical Hamiltonian.')
        kind = measured['request']['kind']
        if kind == 'ed_overlap':
            original = experiment_reference(ref['resource'], measured['reference_ed']['source_run'])
            reference = measurement_sources({'source_run': original}, known, read)
            if reference[0]['document'] != documents[0] or len(bound) != 1:
                raise ValueError('ED/MPS overlaps changed their original physical sources.')
            row = max(measured['result']['prefixes'], key=lambda p: p['q'])
            cross = obs.matrix_from_record(row['overlaps'])
            if cross.shape != (row['q'], 1):
                raise ValueError('ED/MPS overlaps changed their recorded prefix.')
            for i, z in enumerate(cross[:, 0], 1):
                insert(column_key(original, i), column_key(bound[0]['source_run'], 1), z)
        elif kind == 'mps_comparison':
            for pair in measured['result']['pairs']:
                i, j = pair['indices']
                z = pair['normalized_overlap']
                insert(column_key(bound[i]['source_run'], 1), column_key(bound[j]['source_run'], 1),
                       complex(z['real'], z['imaginary']))
        elif kind == 'mapping_class' and not (measured['request'].get('mes_bases') or
                                             measured['request'].get('state_coefficients')):
            # A plain physical-action measurement already contains its source
            # Gram matrix, independently of whether the image preserves the span.
            # Do not invert a selected MES basis to manufacture missing entries.
            value = measured['result'].get('projection', measured['result'])
            gram = obs.matrix_from_record(value['source_gram_matrix'])
            columns = _measurement_columns(measured, bound, resource=ref['resource'])
            if gram.shape != (len(columns),)*2:
                raise ValueError('The action source Gram changed its original frame coordinates.')
            for i, a in enumerate(columns):
                for j, b in enumerate(columns):
                    insert(column_key(*a), column_key(*b), gram[i, j])
        else:
            raise ValueError('Use retained ED/MPS or MPS/MPS overlaps, or an action Gram in untransformed source coordinates.')
    context['overlaps'] = [known[r] for r in params.get('overlaps', [])]
    return frames, entries, context, sources


def _compare_actions(params, session, known, read):
    from autotqft.realization.numerical_precision import coordinate_overlap_roundoff
    from autotqft.realization import observables as obs, topological_observables as topo
    frames, entries, context, sources = _action_comparison_evidence(params, known, read)
    values = [f['projection'] for f in frames]
    cuts = 'mes_bases' in frames[0]
    if not cuts and any(not {'matrix', 'source_gram_matrix'} <= set(v) for v in values):
        raise ValueError('The original actions must retain their complex matrices and physical Gram metrics.')
    if params['comparison'] == 'size':
        twists = params['quantity'] == 'relative_twists'
        if cuts:
            comparisons = [topo.compare_mes_overlaps(values[0], value,
                basis_column_orders=sample['basis_column_orders'], tolerance=params.get('tolerance'),
                source_tolerances=(frames[0]['value']['request'].get('overlap_tolerance', 1e-7),
                                   frame['value']['request'].get('overlap_tolerance', 1e-7)))
                for value, frame, sample in zip(values[1:], frames[1:], params['samples'][1:])]
        else:
            compare = topo.compare_relative_twists if twists else topo.compare_generator_s
            comparisons = [compare(frames[0]['value']['result'], frame['value']['result'],
                column_order=sample['column_order'], tolerance=params.get('tolerance'))
                for frame, sample in zip(frames[1:], params['samples'][1:])]
        schedule = {tuple(f['document']['instance']['shape']): {
            'instance': f['document']['instance'], 'size_role': 'measurement', 'availability': 'retained_measurement'}
            for f in frames}
        result = {'status': 'retained_relative_twist_size_comparison' if twists else 'retained_modular_s_size_comparison',
            'comparison': 'size',
            'comparisons_to_first': comparisons, 'reference_sample_index': 0,
            'geometry': finite_size.geometry_comparison(frames[0]['document'], list(schedule.values()),
                set(schedule), observation='measurement'),
            'sector_sequence': params.get('sector_sequence'), 'physical_correspondence': 'caller_declared_not_verified',
            'tolerance': params.get('tolerance'),
            'within_tolerance': (all(c['within_tolerance'] for c in comparisons)
                if all(c['within_tolerance'] is not None for c in comparisons) else None),
            'convergence': 'not_certified', 'thermodynamic_twists' if twists else 'thermodynamic_S': None,
            'scope': ('Finite complex MES cut-overlap differences in explicitly corresponding first-MES conventions' if cuts else
                      'Finite relative-twist differences' if twists else 'Finite complex S differences in the saved generator vacuum gauges')+
                ' across declared corresponding sectors and oriented cycles. '+
                ('Original cut ambiguities and finite source defects remain; two-cut data is not an identified S. ' if cuts else
                 'All vacuum branches and original source limitations remain. ')+
                'No cross-Hilbert-space overlap, automatic label matching or thermodynamic extrapolation.'}
    else:
        left, right = frames
        if any((a, b) not in entries for a in left['keys'] for b in right['keys']):
            raise ValueError('Supply measured overlaps for every pair of original frame columns; missing overlaps are not zero.')
        cross = np.asarray([[entries[a, b] for b in right['keys']] for a in left['keys']], dtype=np.complex128)
        def roundoff(a, b):
            return [float(np.linalg.norm(coordinate_overlap_roundoff(x, y), 'fro'))
                    for x, y in ((a, a), (b, b), (a, b))]
        if cuts:
            matches = [topo.match_physical_rays(obs.matrix_from_record(ga), obs.matrix_from_record(gb),
                a.conj().T @ cross @ b, overlap_errors=roundoff(a, b))
                for a, b, ga, gb in zip(left['coefficients'], right['coefficients'],
                    values[0]['basis_gram_matrices'], values[1]['basis_gram_matrices'])]
            if any(row['status'] != 'aligned' for row in matches):
                result = {'status': 'unresolved_mes_ray_matching', 'within_tolerance': None,
                    'compared_quantity': 'phase_fixed_two_cut_overlap' if len(matches) == 2 else 'three_cut_S',
                    'max_entry_error': None, 'frobenius_error': None,
                    'scope': 'A cut has unresolved physical-ray correspondence; no final matrix agreement is inferred.'}
            else:
                result = topo.compare_mes_overlaps(*values,
                    basis_column_orders=[row['candidate_column_order'] for row in matches],
                    source_tolerances=[f['value']['request'].get('overlap_tolerance', 1e-7) for f in frames],
                    tolerance=params.get('tolerance'))
            result.update(comparison='refinement', frame_comparisons=matches,
                physical_correspondence='measured_ray_overlaps', convergence='not_certified', thermodynamic_S=None)
        else:
            overlap = left['coefficients'].conj().T @ cross @ right['coefficients']
            modular = params['quantity'] in {'relative_twists', 'modular_s'}
            result = topo.compare_action_frames(*(obs.matrix_from_record(v[k]) for k in ('matrix', 'source_gram_matrix')
                for v in values), overlap, tolerance=None if modular else params.get('tolerance'),
                overlap_errors=roundoff(left['coefficients'], right['coefficients']))
            if modular:
                compare = topo.compare_relative_twists if params['quantity'] == 'relative_twists' else topo.compare_generator_s
                result = compare(*(f['value']['result'] for f in frames), result, tolerance=params.get('tolerance'))
    result.update(quantity=params['quantity'], source_diagnostics=[{k: v[k] for k in (
        'status', 'leakage_frobenius', 'leakage_central_estimate', 'leakage_lower_estimate', 'leakage_squared_roundoff_allowance',
        'coordinate_overlap_roundoff_frobenius', 'unitarity_error', 'normalization_error',
        'gram_condition_number', 'tolerance', 'scope',
        'basis_orthogonality_errors', 'orthogonality_status', 'raw_overlap_unitarity_error',
        'symmetry_error', 'overlap_solve', 'anchor_status', 'input_consistency_tolerance', 'overlap_tolerance',
        'action_approximation', 'compressed_image_checks_status') if k in v}
        for v in values], source_interpretation_statuses=[f['value']['result']['status'] for f in frames],
        correspondence=params['correspondence'])
    output = {'request': deepcopy(params), 'sources': sources, 'source_context': context,
              'result': result, 'input_bindings': deepcopy(session.ledger['input_bindings'])}
    ref = session.store('size-analyses/f%04d.json' % (len(session.ledger.get('size_analyses', []))+1), encoded(output))
    session.ledger.setdefault('size_analyses', []).append(ref)
    return {**ref, 'status': result['status'], 'within_tolerance': result['within_tolerance']}


@verb({'samples': {'type': 'array', 'minItems': 2, 'uniqueItems': True, 'items': {
           'type': 'object', 'additionalProperties': False, 'required': ['measurement'],
           'properties': {'measurement': TEXT, 'state_index': POSITIVE_INT,
                          'region_index': {'type': 'integer', 'minimum': 0},
                          'column_order': {'type': 'array', 'minItems': 1, 'uniqueItems': True,
                              'items': {'type': 'integer', 'minimum': 0}},
                          'basis_column_orders': {'type': 'array', 'minItems': 2, 'maxItems': 3,
                              'items': {'type': 'array', 'minItems': 1, 'uniqueItems': True,
                                  'items': {'type': 'integer', 'minimum': 0}}}}}},
       'quantity': {'type': 'string', 'enum': ['entropy_nats', 'renyi2_nats', 'gamma_estimate_nats', 'action_matrix', 'relative_twists', 'modular_s']},
       'overlaps': {'type': 'array', 'minItems': 1, 'uniqueItems': True, 'items': TEXT},
       'comparison': {'type': 'string', 'enum': ['refinement', 'region', 'size']},
       'correspondence': TEXT, 'sector_sequence': TEXT,
       'area_law': finite_size.AREA_LAW_SCHEMA,
       'tolerance': {'type': 'number', 'exclusiveMinimum': 0, 'description':
           'Optional empirical agreement threshold: entropy/gamma spread in nats, maximum absolute '
           'complex matrix-entry discrepancy, or relative-twist chord distance. '
           'Omit to retain differences without an agreement label. Does not change source quality '
           'checks or supply an error bound, convergence certificate or phase verdict.'}, 'reason': TEXT},
      ('samples', 'quantity', 'comparison', 'correspondence', 'reason'))
def compare_measurements(params, session):
    """Compare retained EE/TEE, physical actions, MES overlaps or modular data.

    entropy_nats selects von Neumann entropy; renyi2_nats selects Renyi-2.
    Missing historical quantities remain unknown; no state-error allowance is inferred.
    Refinement holds model, sector and regions fixed. A region contrast holds
    the actual source state fixed. A size contrast preserves geometry families
    and declared region/state/sector correspondence. Optional area_law fits
    entropy versus declared boundary lengths, retaining intercept/range
    sensitivity without asserting TEE. No state is deserialized.
    """
    session.mutable()
    known = evidence_sources(session.ledger, session.history)
    known.update({r['resource']: r for r in session.ledger.get('measurements', [])})
    points, documents, sources, identities = [], [], [], []
    read = evidence_reader(session)
    if 'area_law' in params and (params['quantity'] not in {'entropy_nats', 'renyi2_nats'} or params['comparison'] == 'refinement'):
        raise ValueError('Area-law analysis needs entropy_nats or renyi2_nats with a region or size comparison.')
    if params['quantity'] in {'action_matrix', 'relative_twists', 'modular_s'}:
        return _compare_actions(params, session, known, read)
    if 'overlaps' in params or any('state_index' not in sample or {'column_order', 'basis_column_orders'} & set(sample)
                                 for sample in params['samples']):
        raise ValueError('Entropy comparisons need selected state indices and no action-overlap inputs.')
    for sample in params['samples']:
        point, document, refs, identity = _entropy_sample(sample, params['quantity'], known, read)
        points.append(point)
        documents.append(document)
        identities.append(identity)
        sources.extend(r for r in refs if r not in sources)
    family = []
    for document in documents:
        current = deepcopy(document)
        current['instance'].pop('shape')
        current['instance'].pop('periodic')
        family.append(current)
    if any(d != family[0] for d in family[1:]) or any(p['construction'] != points[0]['construction'] for p in points[1:]):
        raise ValueError('Compare the same physical definition, couplings and entropy construction.')
    mode = params['comparison']
    if mode != 'size' and any(d != documents[0] for d in documents[1:]):
        raise ValueError('Refinement and region comparisons require the identical physical geometry.')
    if mode == 'refinement':
        def domain(point):
            sector = point['sector']
            if sector is None:
                return None
            if 'selected_sector_union' in sector:
                union = read(sector['selected_sector_union'])['result']
                # Match the actual retained blocks, not the identity of their
                # comparison file. Keep original coverage and provenance in
                # the points; this does not complete an incomplete partition.
                labels = [r['label'] for r in union['sectors'] if r['returned_count'] and
                          r['status'] in {'passed_returned_pair_checks', 'passed_low_energy_checks'}]
                return (point['state_sources'][0]['sector']['charges'], union.get('translation_axes'), sorted(labels))
            translation = sector.get('translation', {})
            return (sector['charges'], translation.get('axes'),
                    [sector['label']+translation.get('momenta', [])])
        domains = [domain(p) for p in points]
        if any(d != domains[0] or p['regions'] != points[0]['regions'] for d, p in zip(domains[1:], points[1:])):
            raise ValueError('Refinement must hold the physical regions and sector fixed.')
    if mode == 'region' and any(identity != identities[0] for identity in identities[1:]):
        raise ValueError('A region comparison must hold the actual measured state fixed.')
    if mode == 'size' and any(p['sector'] is not None or 'source_sector_analysis' in p['state_context'] for p in points):
        if not params.get('sector_sequence'):
            raise ValueError('Declare sector_sequence, including charge/filling and sector correspondence across sizes.')
    tolerance = params.get('tolerance')
    if tolerance is not None and not math.isfinite(tolerance):
        raise ValueError('The empirical comparison tolerance must be finite.')
    # Distinct boundaries never enter a common spread. Repeated shapes remain
    # distinct trials in the points but count only once as a geometric size.
    groups = {}
    for point, document in zip(points, documents):
        boundary = tuple(document['instance']['periodic'])
        group = groups.setdefault(boundary, {'points': [], 'document': document, 'schedule': {}})
        group['points'].append(point)
        shape = tuple(document['instance']['shape'])
        group['schedule'][shape] = {'instance': document['instance'], 'size_role': 'measurement', 'availability': 'retained_measurement'}
    families = []
    for boundary, group in groups.items():
        rows = group['points']
        values = [p['value_nats'] for p in rows if p['value_nats'] is not None]
        spread = float(max(values)-min(values)) if len(values) >= 2 else None
        families.append({'periodic': list(boundary), 'points': rows,
            'observed_spread_nats': spread, 'complete_selected_values': len(values) == len(rows),
            'within_tolerance': spread <= tolerance if tolerance is not None and spread is not None and len(values) == len(rows) else None,
            'geometry': finite_size.geometry_comparison(group['document'], list(group['schedule'].values()),
                {tuple(p['instance']['shape']) for p in rows if p['value_nats'] is not None}, observation='measurement')})
    result = {'status': 'retained_measurements_compared', 'quantity': params['quantity'],
        'comparison': mode, 'families': families, 'tolerance': tolerance,
        'correspondence': params['correspondence'], 'sector_sequence': params.get('sector_sequence'),
        'physical_correspondence': 'caller_declared_not_verified', 'filling_and_sector_correspondence': 'not_verified',
        'convergence': 'not_certified',
        'thermodynamic_gamma': None, 'scaling_assessment': 'not_performed',
        'scope': 'Finite empirical differences only. Same state index is not state or anyon-sector identification; numerical agreement does not establish ground selection, region/width convergence or separation from correlation lengths.'}
    if 'area_law' in params:
        if len(families) != 1:
            raise ValueError('Area-law analysis needs one boundary family; compare other boundaries separately.')
        result['area_law'] = finite_size.entropy_area_law(points, **params['area_law'])
        result['scaling_assessment'] = result['area_law']['status']
    output = {'request': deepcopy(params), 'sources': sources, 'result': result,
              'input_bindings': deepcopy(session.ledger['input_bindings'])}
    ref = session.store('size-analyses/f%04d.json' % (len(session.ledger.get('size_analyses', []))+1), encoded(output))
    session.ledger.setdefault('size_analyses', []).append(ref)
    return {**ref, 'status': result['status'], 'scaling_assessment': result['scaling_assessment']}


@verb({"plans": {"type": "array", "minItems": 1, "uniqueItems": True, "items": TEXT},
       "qs": COUNTS, "finite_size": finite_size.FINITE_SIZE_SCHEMA,
       'sector_analyses': {'type': 'array', 'minItems': 1, 'uniqueItems': True, 'items': TEXT},
       'sector_sequence': TEXT, "reason": TEXT}, ("reason",))
def compare_sizes(params, session):
    """Compare retained spectra, keeping distinct boundaries in separate series.

    A conditional fit selects one boundary family. A multi-geometry comparison
    retains all families without equating their low manifolds or fitting them
    together. Couplings and the microscopic definition must remain identical.
    """
    session.mutable()
    sources, family, groups, identities, union_sources, selections = [], None, {}, set(), [], []
    read = evidence_reader(session)
    inputs = [(key, False) for key in params.get('plans', [])]
    inputs.extend((key, True) for key in params.get('sector_analyses', []))
    if not inputs:
        raise ValueError('Select experiments, sector_analyses, or both at distinct instances.')
    for key, union in inputs:
        if union:
            ref, comparison, document, _, _ = _sector_comparison_source(key,
                evidence_sources(session.ledger, session.history), read)
            request = {'method': 'sector_union', 'instance': document['instance'],
                       'size_role': 'spectrum', 'availability': 'retained_sector_union'}
        else:
            selected = experiment(session, key)
            document, request = selected.document, selected.request
        if request['method'] == 'finite_mps':
            raise ValueError('ED gap/GSD scaling cannot use a single variational MPS energy as a spectrum.')
        shape = tuple(document["instance"]["shape"])
        current = deepcopy(document)
        del current["instance"]["shape"]
        boundary = tuple(current["instance"].pop("periodic"))
        if (shape, boundary) in identities or (family is not None and current != family):
            raise ValueError("Select distinct instances with identical physical definitions and parameters.")
        family = current
        identities.add((shape, boundary))
        group = groups.setdefault(boundary, {"document": document, "attempts": [], "schedule": []})
        if not union:
            sources.append(experiment_reference(key, {"resource": "plans/" + request['plan'] + "/request.json", **binding(encoded(request))}))
        group["schedule"].append({"instance": request["instance"], "size_role": request.get("size_role", "spectrum"),
                         "availability": request["availability"]})
        if union:
            from autotqft.realization import conserved_sectors
            sources.append(ref)
            union_sources.append(ref)
            label = comparison['result'].get('charge_label')
            selections.append({'plan': key, 'sector': {'charge_label': label, 'comparison': ref} if label is not None else None})
            group['attempts'].append({'plan': key, 'shape': list(shape), 'size_role': request.get('size_role', 'spectrum'),
                'status': 'computed', 'screen': conserved_sectors.spectral_screen(comparison['result'])})
            continue
        selections.append({'plan': key, 'sector': deepcopy(request.get('sector'))})
        run_record = selected.record
        if run_record:
            sources.append(experiment_reference(key, {k: run_record[k] for k in ("resource", "sha256", "byte_count")}))
            # Preserve original precision and coverage for current and historical runs.
            prefix_ref = experiment_reference(key, run_record['prefixes']) if run_record.get('prefixes') else None
            screen = (json.loads(session.resources[prefix_ref['resource']])
                      if run_record["status"] == "computed" else None)
            if screen is not None and 'coverage' not in screen:
                # Compact complete-spectrum histories recorded coverage in the
                # bound summary. Do not re-screen them or invent newer precision
                # assessments, selection decisions or prefix-basis declarations.
                summary_ref = experiment_reference(key, run_record['summary'])
                summary = json.loads(session.resources[summary_ref['resource']])
                screen['coverage'] = summary.get('quality', {}).get('coverage')
            group["attempts"].append({"plan": key, "shape": list(shape), "size_role": request.get("size_role", "spectrum"),
                             "status": run_record["status"], "screen": screen})
    declared = params.get("finite_size")
    selected = [r['sector'] is not None for r in selections]
    if declared and any(selected):
        if not all(selected):
            raise ValueError('A sector scaling fit cannot mix restricted and unrestricted spectra.')
        if not params.get('sector_sequence'):
            raise ValueError('Declare sector_sequence for a sector fit: explain the filling or charge labels across sizes.')
    if declared and len(groups) != 1:
        raise ValueError("Select one boundary family for a conditional fit; compare geometries without a joint fit.")
    if declared and any(tuple(row["shape"]) not in {s for s, _ in identities} for row in declared["coordinates"]):
        raise ValueError("Scaling coordinates must name the selected size family.")
    comparisons = []
    for boundary, group in groups.items():
        candidates = params.get("qs", sorted({row["q"] for a in group["attempts"] if a["screen"]
                                              for row in a["screen"]["prefixes"]}))
        comparisons.append({"periodic": list(boundary), "result": finite_size.size_comparison(
            group["attempts"], group["schedule"], group["document"], finite_size=declared, candidates=candidates)})
    result = comparisons[0]["result"] if len(comparisons) == 1 else {
        "status": "geometry_families_available", "families": comparisons,
        "scaling_assessment": "not_performed", "bulk_gap": None, "topological_GSD": None,
        "scope": "separate boundary families; boundary excitations and manifold correspondence require physical analysis"}
    if any(selected):
        result['sector_sequence'] = {'selections': selections, 'assumption': params.get('sector_sequence'),
            'scope': 'declared restricted spectra; no full-space ground-sector or fixed-density inference'}
    output = {"request": deepcopy(params), "sources": sources, "result": result,
              "input_bindings": deepcopy(session.ledger["input_bindings"])}
    if union_sources:
        output['source_sector_analyses'] = union_sources
    ref = session.store("size-analyses/f%04d.json" % (len(session.ledger.get("size_analyses", [])) + 1), encoded(output))
    session.ledger.setdefault("size_analyses", []).append(ref)
    return {**ref, "status": result["status"], "scaling_assessment": result["scaling_assessment"]}


def _sector_inputs(params, known, read):
    """Resolve every original experiment/run once for creation or immutable reading."""
    document, charges, entries, sources, spectra, source_bytes = None, None, [], [], [], 0
    labels, translation_axes = set(), None
    for key in params['plans']:
        original = key.rsplit('/', 1)[-1]
        experiment_name = experiment_reference(key, {'resource': 'plans/'+original+'/request.json'})['resource']
        experiment_ref = known.get(experiment_name)
        if experiment_ref is None:
            raise ValueError('Every compared sector needs its original experiment.')
        request = read(experiment_ref)
        if request['method'] == 'finite_mps':
            raise ValueError('ED sector spectrum coverage cannot be inferred from single variational MPS states.')
        physical = read(experiment_reference(key, request['model']))
        selection = request.get('sector')
        axes = (selection or {}).get('translation', {}).get('axes')
        if (request['plan'] != original or selection is None or
                document is not None and (physical != document or selection['charges'] != charges or axes != translation_axes)):
            raise ValueError('Compare sectors of one identical physical Hamiltonian and one common charge definition.')
        document, charges = physical, selection['charges']
        translation_axes = axes
        label = tuple(selection['label'])+tuple(selection.get('translation', {}).get('momenta', []))
        if 'charge_label' in params and selection['label'] != params['charge_label']:
            raise ValueError('All source sectors must belong to the explicit fixed-charge comparison.')
        if label in labels:
            raise ValueError('Source sectors must have distinct nonempty charge labels.')
        labels.add(label)
        sources.append(experiment_ref)
        source_bytes += experiment_ref['byte_count']+request['model']['byte_count']
        entry = {'id': key, 'label': list(label), 'summary': None}
        if axes is not None:
            entry['translation_axes'] = axes
        run_ref = known.get(experiment_reference(key, {'resource': 'runs/'+original+'/record.json'})['resource'])
        if run_ref:
            record = read(run_ref)
            if record['plan'] != original:
                raise ValueError('Sector result changed its original experiment.')
            sources.append(run_ref)
            point = {'plan': key, 'source_run': run_ref,
                     **{output: experiment_reference(key, record[field]) if record.get(field) else None
                        for output, field in (('summary', 'summary'), ('spectral_evidence_reference', 'prefixes'))}}
            spectra.append(point)
            source_bytes += run_ref['byte_count']
            entry['source_status'] = record['status']
            if point['summary']:
                entry['summary'] = read(point['summary'])
                source_bytes += point['summary']['byte_count']
            if point['spectral_evidence_reference']:
                read(point['spectral_evidence_reference'])
        entries.append(entry)
    return document, charges, entries, sources, spectra, source_bytes


def evidence_reader(session, *, frozen_inputs=None, raw_records=None):
    """Read original evidence once per operation, never trust a live-session cache.

    Current files must still match their bindings at first consumption. Virtual
    history is backed by its bound input container. Only the detached compute
    entrypoint supplies already frozen text inputs instead of current files.
    Binary archives are streamed for their bindings, never deserialized.
    Keep this reader within the operation that owns it.
    """
    from functools import cache
    from autotqft.realization.resource_read import read_file

    @cache
    def check_history():
        read_file(session.root, 'inputs/history.json', session.ledger['input_bindings']['history.json'], check_only=True)

    @cache
    def contents(name, sha256, byte_count):
        expected = {'sha256': sha256, 'byte_count': byte_count}
        binary = name.endswith(('.npz', '.h5'))
        if frozen_inputs is not None:
            if binary:
                prefix, relative = (name.rsplit('/runs/', 1) if name.startswith('history/') else ('', name.removeprefix('runs/')))
                key = (prefix+'/' if prefix else '') + relative.split('/')[0]
                return read_file(retained_path(session, key), 'runs/'+relative, expected, check_only=True)
            raw = frozen_inputs[name].encode('utf-8')
        elif name.startswith('history/'):
            check_history()
            if binary:
                history, study, relative = name.split('/', 2)
                key = history + '/' + study + '/' + relative.split('/')[1]
                storage.check_array(retained_path(session, key), {'resource': relative, **expected})
                return None
            raw = session.resources[name]
        else:
            root = retained_path(session, name.split('/')[1]) if name.startswith('runs/') else session.root
            if binary:
                storage.check_array(root, {'resource': name, **expected})
                return None
            return read_file(root, name, expected, check_only=binary)
        if binding(raw) != expected:
            raise ValueError('Retained evidence changed its original binding.')
        return raw

    def read(ref):
        raw = contents(ref['resource'], ref['sha256'], ref['byte_count'])
        if raw_records is not None and raw is not None:
            raw_records[ref['resource']] = raw.decode('utf-8')
        return json.loads(raw) if raw is not None else None
    return read


def _sector_comparison_source(resource, known, read):
    """Resolve one original physical comparison for measurements or scaling."""
    ref = known.get(resource)
    if ref is None or not re.fullmatch(r'(history/s[0-9]{4}/)?sector-analyses/s[0-9]+\.json', ref['resource']):
        raise ValueError('Select a retained sector comparison from this study or its bound history.')
    comparison = read(ref)
    request = deepcopy(comparison['request'])
    request['plans'] = [experiment_reference(ref['resource'], {'resource': p})['resource'] for p in request['plans']]
    expected = [experiment_reference(ref['resource'], r) for r in comparison['sources']]
    if any(known.get(r['resource']) != r for r in expected):
        raise ValueError('The comparison lost an original sector source.')
    # An earlier comparison remains a snapshot, including then-pending runs.
    # Later spectra belong to a new comparison, never to this saved result.
    snapshot = {r['resource']: r for r in expected}
    document, charges, entries, sources, spectra, _ = _sector_inputs(request, snapshot, read)
    expected_spectra = [{**row, 'plan': experiment_reference(ref['resource'], {'resource': row['plan']})['resource'],
        **{k: experiment_reference(ref['resource'], row[k]) if row[k] else None
           for k in ('source_run', 'summary', 'spectral_evidence_reference')}} for row in comparison['source_spectra']]
    if sources != expected or spectra != expected_spectra:
        raise ValueError('Sector comparison dropped or changed an original experiment or spectral source.')
    return ref, comparison, document, entries, spectra


def _sector_measurement_source(params, session, *, read=None):
    """Select already compared levels, binding every contributing physical frame."""
    ref, comparison, document, entries, spectra = _sector_comparison_source(params['sector_analysis'],
        evidence_sources(session.ledger, session.history), evidence_reader(session) if read is None else read)
    qs = sorted(params['qs'])
    levels = deepcopy(comparison['result']['levels'][:max(qs)])
    if len(levels) < max(qs):
        raise ValueError('The sector comparison did not retain the requested number of levels.')
    prefixes = [r for r in comparison['result']['prefixes'] if r['q'] in qs]
    if len(prefixes) != len(qs):
        raise ValueError('Compare the requested union prefixes before measuring them.')
    for level in levels:
        level['source'] = experiment_reference(ref['resource'], {'resource': level['source']})['resource']
    loaded = list(dict.fromkeys(level['source'] for level in levels))
    grouped, selected = {}, None
    for entry in entries:
        if entry['id'] not in loaded:
            continue
        summary = entry['summary']
        if summary is None or summary['quality']['status'] not in {'passed_returned_pair_checks', 'passed_low_energy_checks'}:
            raise ValueError('Every contributing sector needs a qualified returned frame.')
        sector = summary['basis']['sector']
        selected = {k: sector['selection'][k] for k in ('charges', 'label')}
        coordinate_count = sector.get('physical_coordinate_count', sector['dimension'])
        grouped[json.dumps(selected, sort_keys=True)] = coordinate_count
    return {'reference': ref, 'document': document, 'levels': levels, 'prefixes': prefixes,
        'sources': spectra, 'loaded_plans': loaded, 'coordinate_count': sum(grouped.values()),
        'diagonal_selection': selected if len(grouped) == 1 and selected['charges'] else None}


def _sector_measurement_frame(source, session, memory_bytes):
    """Restore selected columns without an ED call or a new spectral assertion."""
    from types import SimpleNamespace
    from autotqft.realization import observables
    frames, indices, positions, tolerances = [], [], [], []
    for experiment_id in source['loaded_plans']:
        result = retained_frame(session, experiment_id, memory_bytes)
        selected = [(i, level) for i, level in enumerate(source['levels']) if level['source'] == experiment_id]
        if any(level['energy'] != float(result.energies[level['sector_index']-1]) for _, level in selected):
            raise ValueError('The selected sector levels changed their physical archive energies.')
        frames.append(result.states[:, [level['sector_index']-1 for _, level in selected]])
        indices.append(result.physical_indices)
        positions.extend(i for i, _ in selected)
        tolerances.append(result.quality['tolerance'])
    frames, union = observables.align_physical_frames(frames, indices, memory_bytes=memory_bytes)
    states = np.column_stack(frames)[:, np.argsort(positions)]
    tolerance = max(tolerances)
    defect = float(np.linalg.norm(states.conj().T @ states - np.eye(states.shape[1]), 'fro'))
    if defect > 2*tolerance:
        raise ValueError('Physical states from distinct sectors fail joint orthonormality.')
    return SimpleNamespace(model=interpret(source['document']), states=states, physical_indices=union,
        energies=np.array([r['energy'] for r in source['levels']], np.float64),
        quality={'tolerance': tolerance, 'orthonormality_frobenius_error': defect})


@verb({'plans': {'type': 'array', 'minItems': 1, 'uniqueItems': True, 'items': TEXT},
       'charge_label': {'type': 'array', 'items': {'type': 'integer'}},
       'qs': COUNTS, 'memory_bytes': MEMORY_ESTIMATE,
       'subspace_tolerance': {'type': 'number', 'exclusiveMinimum': 0, 'exclusiveMaximum': 1},
       'reason': TEXT}, ('plans', 'qs', 'reason'))
def compare_sectors(params, session):
    """Combine retained sectors of one Hamiltonian, preserving every coverage gap.

    Exact charge dimensions and each sector's qualified prefix/exterior
    evidence determine the covered energy range. Independent index/count
    checks and empirical window checks retain distinct scopes. Missing/failed
    sectors stay unresolved; follow-ups name the limiting sectors. No ED or
    vector loading occurs, and no manifold dimension or phase is chosen.
    """
    from autotqft.realization import conserved_sectors
    session.mutable()
    memory_hint = params.get('memory_bytes')
    known = evidence_sources(session.ledger, session.history)
    read = evidence_reader(session)
    document, charges, entries, sources, spectra, source_bytes = _sector_inputs(params, known, read)
    model = interpret(document)
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    catalogue = sum(len(raw) for raw in session.resources.values())
    baseline = resident_overhead(session, 128*2**20)
    retained = baseline['resident_overhead_bytes']+16*source_bytes
    result = conserved_sectors.combine_spectra(dimensions, charges, entries, qs=params['qs'],
        memory_bytes=memory_hint, subspace_tolerance=params.get('subspace_tolerance', 1e-7),
        model=document, translation_axes=entries[0].get('translation_axes'), charge_label=params.get('charge_label'))
    estimate = result['resource_estimate']
    estimate.update(**baseline, parsed_source_upper_estimate_bytes=16*source_bytes)
    estimate['estimated_peak_bytes'] += retained
    output = {'request': deepcopy(params), 'sources': sources, 'source_spectra': spectra, 'result': result,
              'input_bindings': deepcopy(session.ledger['input_bindings'])}
    calculation_estimate(session, estimate, params['plans'])
    ref = session.store('sector-analyses/s%04d.json' % (len(session.ledger.get('sector_analyses', []))+1), encoded(output))
    session.ledger.setdefault('sector_analyses', []).append(ref)
    return {**ref, 'status': result['status'], 'lowest_indices_checked': result['lowest_indices_checked'],
            'lowest_indices_checked_through_count': result['lowest_indices_checked_through_count'],
            'empirically_supported_through_count': result['empirically_supported_through_count'],
            'unresolved_dimension': result['unresolved_dimension'], 'resource_estimate': estimate}


def evidence_sources(ledger, history=None):
    """List experiment/run and earlier measurement bindings without reminting records.

    Current measurements enter read_derived in their original order. Historical
    measurements already passed that owning boundary and can be reused by a
    later study, including measurements of an even earlier physical frame.
    """
    known = {ref['resource']: {k: ref[k] for k in ('resource', 'sha256', 'byte_count')}
             for field in ('runs', 'plans', 'sector_analyses') for ref in ledger.get(field, [])}
    for ordinal, study in enumerate(history['studies'] if history else [], 1):
        for field in ('runs', 'plans', 'measurements', 'sector_analyses'):
            for ref in study.get(field, []):
                qualified = experiment_reference('history/s%04d/' % ordinal, ref)
                known[qualified['resource']] = qualified
    return known


def read_derived(analysis, ledger, read, inputs, *, history=None):
    """Bind every separately requested observation/fit to its original evidence."""
    known = evidence_sources(ledger, history)
    for field, prefix in (("measurements", "measurements/m"), ("size_analyses", "size-analyses/f"),
                          ('sector_analyses', 'sector-analyses/s')):
        refs = ledger.get(field, [])
        if analysis is not None and analysis.get(field, []) != refs:
            raise ValueError("Analysis dropped or changed a separately requested numerical result.")
        for ordinal, ref in enumerate(refs, 1):
            if ref["resource"] != prefix + "%04d.json" % ordinal:
                raise ValueError("Unexpected numerical observation/analysis resource.")
            result = retained_measurement_view(read(ref)) if field == 'measurements' else read(ref)
            if result["input_bindings"] != inputs:
                raise ValueError("Derived numerical evidence belongs to a different input.")
            sources = ([row['source_run'] for row in measurement_sources(result, known, read)]
                       if field == 'measurements' else result['sources'])
            if not sources or any(known.get(r["resource"]) != r for r in sources):
                raise ValueError("Derived numerical evidence changed a source binding.")
            if field == 'sector_analyses':
                if not jsonschema.Draft202012Validator(compare_sectors.retained_parameters).is_valid(result['request']):
                    raise ValueError('Sector comparison changed its declared request.')
                _sector_comparison_source(ref['resource'], known, read)
            if field == 'size_analyses' and 'samples' in result['request']:
                if not jsonschema.Draft202012Validator(compare_measurements.retained_parameters).is_valid(result['request']):
                    raise ValueError('Retained measurement comparison changed its declared selection.')
                if result['request']['quantity'] in {'action_matrix', 'relative_twists', 'modular_s'}:
                    _, _, context, expected = _action_comparison_evidence(result['request'], known, read)
                    if sources != expected or result.get('source_context') != context:
                        raise ValueError('Action comparison changed its original physical frames or overlap sources.')
                else:
                    expected, points = [], []
                    retained = [p for family in result['result']['families'] for p in family['points']]
                    for sample in result['request']['samples']:
                        point, _, refs, _ = _entropy_sample(sample, result['request']['quantity'], known, read,
                            recorded=next((p for p in retained if p['selection'] == sample), None))
                        points.append(point)
                        expected.extend(r for r in refs if r not in expected)
                    # Ignore retired allowance metadata without changing the
                    # bound record or weakening checks of its measured values.
                    retained = [{k: v for k, v in p.items() if k != 'state_error_allowance_nats'} for p in retained]
                    if sources != expected or sorted(retained, key=lambda p: encoded(p['selection'])) != sorted(points, key=lambda p: encoded(p['selection'])):
                        raise ValueError('Retained measurement comparison changed its original values or physical context.')
            if field == 'size_analyses' and 'measurement' in result['request']:
                if not jsonschema.Draft202012Validator(analyze_correlations.retained_parameters).is_valid(result['request']):
                    raise ValueError('Correlation analysis changed its declared source or selection.')
                _, _, context, expected = _correlation_evidence(result['request'], known, read,
                    recorded=result.get('source_context'))
                if sources != expected or result.get('source_context') != context:
                    raise ValueError('Correlation analysis changed its original physical/state context.')
            if field == 'size_analyses' and 'sector_analyses' in result['request']:
                selected = result['request']['sector_analyses']
                retained = result.get('source_sector_analyses')
                if isinstance(selected, dict):
                    # Original completed size studies used an anchor-to-union
                    # map. Validate those bytes without reproducing that API.
                    if set(selected) != set(result['request']['plans']) or set(selected) != set(retained):
                        raise ValueError('Size comparison dropped a physical sector union.')
                    for anchor, resource in selected.items():
                        reference, comparison, physical, _, _ = _sector_comparison_source(resource, known, read)
                        experiment_id = read(known[experiment_reference(anchor, {'resource': 'plans/'+anchor.rsplit('/', 1)[-1]+'/request.json'})['resource']])
                        members = [experiment_reference(reference['resource'], {'resource': p})['resource']
                                   for p in comparison['request']['plans']]
                        if (anchor not in members or retained[anchor] != reference or reference not in sources or
                                physical != read(experiment_reference(anchor, experiment_id['model']))):
                            raise ValueError('Size comparison changed its original sector union or physical input.')
                else:
                    expected = [_sector_comparison_source(resource, known, read)[0] for resource in selected]
                    ordinary = []
                    for key in result['request'].get('plans', []):
                        original = key.rsplit('/', 1)[-1]
                        name = experiment_reference(key, {'resource': 'plans/'+original+'/request.json'})['resource']
                        if name not in known:
                            raise ValueError('Size comparison lost an original experiment.')
                        ordinary.append(known[name])
                        name = experiment_reference(key, {'resource': 'runs/'+original+'/record.json'})['resource']
                        # A pending experiment may finish after this comparison.
                        # Preserve the recorded evidence, not today's run set.
                        ordinary.extend(ref for ref in sources if ref['resource'] == name)
                    if retained != expected or sources != ordinary+expected:
                        raise ValueError('Size comparison changed its original sector unions.')
            if field == "measurements":
                request, mes = _measurement_request(result['request'], known, read, historical=True)
                if mes is not None and request['kind'] in {'products', 'entanglement', 'tee'} and result['status'] == 'computed':
                    from autotqft.realization import observables as obs
                    selection = result.get('state_selection', {})
                    if (selection.get('coefficients') != obs.matrix_record(mes[0][0]) or
                            selection.get('source_count') != mes[0][0].shape[0] or
                            selection.get('selected_count') != mes[0][0].shape[1]):
                        raise ValueError('The measurement changed its retained MES state selection.')
                matrix_reuse = request['kind'] == 'modular_s' and mes is not None
                source_ref = result.get('source_run', sources[0])
                if known.get(source_ref['resource']) != source_ref:
                    raise ValueError('Measurement changed its original source binding.')
                source = read(source_ref)
                def source_reference(ref):
                    return experiment_reference(source_ref['resource'], ref)
                source_plan = source_reference({'resource': source['plan']})['resource']
                if source['status'] != 'computed' or (result['request'].get('plan') is not None and
                                                     result['request']['plan'] != source_plan):
                    raise ValueError("Measurement does not belong to its computed source experiment.")
                if sources[0]['resource'].startswith('history/') and not matrix_reuse:
                    read(source_reference(source['arrays']))
                if result.get('method') == 'finite_mps':
                    if not jsonschema.Draft202012Validator(measure.retained_parameters).is_valid(result['request']):
                        raise ValueError('MPS measurement changed its declared request.')
                    _mps_measurement_request(request)
                    keys = request.get('candidate_plans', [source_plan] + ([request['other_plan']]
                        if result['request']['kind'] == 'mps_comparison' else []))
                    trials = result.get('source_trials', [])
                    if len(trials) != len(keys) or trials[0]['source_run'] != sources[0] or any(
                            k in result for k in ('spectral_evidence', 'spectral_evidence_reference', 'source_sector_analysis')):
                        raise ValueError('MPS measurements changed their retained trials or variational scope.')
                    summaries = []
                    for key, trial in zip(keys, trials):
                        trial_ref = trial['source_run']
                        if known.get(trial_ref['resource']) != trial_ref:
                            raise ValueError('MPS comparison lost an original source run.')
                        original = read(trial_ref)
                        if (original['status'] != 'computed' or trial['plan'] != key or
                                experiment_reference(trial_ref['resource'], {'resource': original['plan']})['resource'] != key or
                                trial['state_reference'] != experiment_reference(trial_ref['resource'], original['arrays']) or
                                trial['summary_reference'] != experiment_reference(trial_ref['resource'], original['summary'])):
                            raise ValueError('MPS measurement changed its source state or summary.')
                        if trial_ref['resource'].startswith('history/') and not matrix_reuse:
                            read(trial['state_reference'])
                        summaries.append(read(trial['summary_reference']))
                    if any(s.get('method') != 'finite_mps' or
                           s.get('physical_binding') != summaries[0].get('physical_binding') or
                           s.get('sector') != summaries[0].get('sector') for s in summaries):
                        raise ValueError('MPS trials changed their physical subject or sector.')
                    if result['request']['kind'] == 'ed_overlap':
                        if not jsonschema.Draft202012Validator(measure.retained_parameters).is_valid(result['request']):
                            raise ValueError('ED/MPS overlap changed its declared request.')
                        ed = result.get('reference_ed', {})
                        ed_ref = ed.get('source_run', {})
                        key = result['request']['other_plan']
                        if known.get(ed_ref.get('resource')) != ed_ref:
                            raise ValueError('ED/MPS overlap lost its original ED source.')
                        original = read(ed_ref)
                        qualify = lambda ref: experiment_reference(ed_ref['resource'], ref)
                        if (original['status'] != 'computed' or 'prefixes' not in original or ed.get('plan') != key or
                                qualify({'resource': original['plan']})['resource'] != key or
                                ed.get('state_reference') != qualify(original['arrays']) or
                                ed.get('summary_reference') != qualify(original['summary']) or
                                ed.get('spectral_evidence_reference') != qualify(original['prefixes'])):
                            raise ValueError('ED/MPS overlap changed its original ED state, summary or coverage.')
                        ed_plan = read(known[qualify({'resource': 'plans/'+original['plan']+'/request.json'})['resource']])
                        mps_plan = read(known[source_reference({'resource': 'plans/'+source['plan']+'/request.json'})['resource']])
                        if (ed_plan['method'] == 'finite_mps' or
                                read(qualify(ed_plan['model'])) != read(source_reference(mps_plan['model']))):
                            raise ValueError('ED/MPS overlap changed its physical subject.')
                        if ed_ref['resource'].startswith('history/'):
                            read(ed['state_reference'])
                        ed_summary = read(ed['summary_reference'])
                        read(ed['spectral_evidence_reference'])
                        if max(result['request']['qs']) > len(ed_summary['energies']):
                            raise ValueError('ED/MPS overlap changed its selected prefix count.')
                    elif 'reference_ed' in result:
                        raise ValueError('Only an ED-overlap measurement may bind an ED reference.')
                    dependencies = result.get('source_measurements', [])
                    selections = result['request'].get('mes_bases', [])
                    if any(known.get(r['resource']) != r for r in dependencies):
                        raise ValueError('MPS analysis lost a retained MES measurement.')
                    if result['status'] == 'computed' and [r['resource'] for r in dependencies] != [s['measurement'] for s in selections]:
                        raise ValueError('MPS analysis changed its ordered MES dependencies.')
                    for dependency, selection in zip(dependencies, selections):
                        original = read(dependency)
                        candidates = [experiment_reference(dependency['resource'], {'resource': p})['resource']
                                      for p in original['request'].get('candidate_plans', [])]
                        bases = original.get('result', {}).get('bases', [])
                        if (original.get('method') != 'finite_mps' or original['request']['kind'] != 'mes' or
                                original['status'] != 'computed' or candidates != keys or
                                selection['basis_index'] >= len(bases) or
                                sorted(selection['column_order']) != list(range(len(keys)))):
                            raise ValueError('MPS MES analysis changed its source candidate span or selected basis.')
                    known[ref['resource']] = {k: ref[k] for k in ('resource', 'sha256', 'byte_count')}
                    continue
                if "spectral_evidence_reference" in result:
                    reference = result["spectral_evidence_reference"]
                    if "spectral_evidence" in result or reference != source_reference(source["prefixes"]):
                        raise ValueError("Measurement changed its original spectral evidence reference.")
                    read(reference)
                elif 'spectral_evidence' not in result and 'source_sector_analysis' not in result:
                    raise ValueError("Measurement is missing its original spectral evidence.")
                if 'sector_analysis' in request:
                    reference = result.get('source_sector_analysis', {})
                    if known.get(reference.get('resource')) != reference or reference.get('resource') != request['sector_analysis']:
                        raise ValueError('A union measurement changed its original sector comparison.')
                    comparison = read(reference)
                    request = deepcopy(comparison['request'])
                    request['plans'] = [experiment_reference(reference['resource'], {'resource': p})['resource'] for p in request['plans']]
                    if result['request'].get('plan') and result['request']['plan'] not in request['plans']:
                        raise ValueError('The union measurement anchor is not a compared sector.')
                    _, _, _, entries, spectra = _sector_comparison_source(reference['resource'], known, read)
                    qs = mes[3]['qs'] if mes is not None else result['request']['qs']
                    levels = deepcopy(comparison['result']['levels'][:max(qs)])
                    for level in levels:
                        level['source'] = experiment_reference(reference['resource'], {'resource': level['source']})['resource']
                    prefixes = [p for p in comparison['result']['prefixes'] if p['q'] in qs]
                    if (result.get('source_sectors') != spectra or result.get('sector_levels') != levels or
                            len(levels) != max(qs) or len(prefixes) != len(qs) or result.get('sector_prefix_evidence') != prefixes):
                        raise ValueError('A union measurement changed its physical columns or coverage evidence.')
                    summaries = {entry['id']: entry['summary'] for entry in entries}
                    for level in levels:
                        if summaries[level['source']]['energies'][level['sector_index']-1] != level['energy']:
                            raise ValueError('A union level differs from its original physical spectrum.')
                elif any(k in result for k in ('source_sector_analysis', 'source_sectors', 'sector_levels', 'sector_prefix_evidence')):
                    raise ValueError('A sector union requires its explicit comparison selection.')
                # Historical inline evidence remains byte-bound by its original
                # measurement. Reading it neither regenerates nor upgrades it.
                if result['request']['kind'] in {'transport', 'chern'}:
                    is_grid = result['request']['kind'] == 'chern'
                    points = result.get('source_grid' if is_grid else 'source_path', [])
                    experiments = ([p for row in result['request'].get('grid_plans', []) for p in row] if is_grid else
                             result['request'].get('path_plans', []))
                    qs = result['request']['qs']
                    if (len(points) < 2 or len(points) != len(experiments) or len(qs) != 1 or
                            experiments[0] != source_plan or points[0].get('source_run') != sources[0]):
                        raise ValueError('Transport must retain its complete ordered source path and common prefix.')
                    sampled = result.get('result', {}).get('sampled_evidence', [])
                    if result['status'] == 'computed' and len(sampled) != len(points):
                        raise ValueError('Transport dropped a sampled spectral assessment.')
                    if is_grid:
                        grid = result['request']['grid_plans']
                        if len(grid) < 2 or len(grid[0]) < 2 or any(len(row) != len(grid[0]) for row in grid):
                            raise ValueError('Chern measurement changed its rectangular physical grid.')
                        if result['status'] == 'computed' and (
                                result['result']['grid_shape'] != [len(grid), len(grid[0])] or
                                result['result']['grid_parameters'] != result['request']['grid_parameters'] or
                                result['result']['periods'] != result['request']['periods']):
                            raise ValueError('Chern measurement changed its ordered parameter convention.')
                    for ordinal, (point, experiment_id) in enumerate(zip(points, experiments)):
                        if set(point) != {'plan', 'source_run', 'spectral_evidence_reference'}:
                            raise ValueError('Transport has an invalid path source binding.')
                        reference = point['source_run']
                        if known.get(reference['resource']) != reference:
                            raise ValueError('Transport changed a path source binding.')
                        record = read(reference)
                        source_plan = experiment_reference(reference['resource'], {'resource': record['plan']})['resource']
                        if record['status'] != 'computed' or source_plan != experiment_id or point['plan'] != experiment_id:
                            raise ValueError('Transport changed its computed path order.')
                        if point['spectral_evidence_reference'] != experiment_reference(reference['resource'], record['prefixes']):
                            raise ValueError('Transport changed a path spectral evidence reference.')
                        spectral = read(point['spectral_evidence_reference'])
                        if reference['resource'].startswith('history/'):
                            read(experiment_reference(reference['resource'], record['arrays']))
                        if qs[0] > len(read(experiment_reference(reference['resource'], record['summary']))['energies']):
                            raise ValueError('Transport changed its common source prefix.')
                        if sampled:
                            gap = next((r.get('gap_assessment') for r in spectral['prefixes'] if r['q'] == qs[0]), None)
                            if (sampled[ordinal]['plan'] != experiment_id or sampled[ordinal]['q'] != qs[0] or
                                    sampled[ordinal]['gap_assessment'] != gap):
                                raise ValueError('Transport changed an original sampled spectral assessment.')
                if ('source_path' in result and result['request']['kind'] != 'transport' or
                        'source_grid' in result and result['request']['kind'] != 'chern'):
                    raise ValueError('Only the matching parameter measurement may reference an ordered path or grid.')
            dependencies = result.get('source_measurements', [])
            if any(known.get(r['resource']) != r for r in dependencies):
                raise ValueError('Derived numerical evidence changed a prior measurement binding.')
            if result.get('request', {}).get('kind') == 'modular_s' and result.get('status') == 'computed':
                selections = result['request'].get('mes_bases', [])
                if (len(selections) not in (2, 3) or
                        [d['resource'] for d in dependencies] != [s['measurement'] for s in selections]):
                    raise ValueError('MES overlap analysis must retain its two or three ordered source measurement bindings.')
            if (result.get('request', {}).get('kind') != 'modular_s' and
                    'mes_bases' in result.get('request', {}) and result.get('status') == 'computed'):
                selections = result['request'].get('mes_bases', [])
                if (len(selections) != 1 or
                        [d['resource'] for d in dependencies] != [s['measurement'] for s in selections]):
                    raise ValueError('A measurement in a MES frame must retain its source measurement binding.')
            known[ref['resource']] = {k: ref[k] for k in ('resource', 'sha256', 'byte_count')}
    if analysis is not None and 'modular_interpretations' in analysis:
        try:
            selections = [{'measurement': row['measurement']['resource'],
                           'vacuum_column': row['vacuum_column'], 'reason': row['reason']}
                          for row in analysis['modular_interpretations']]
        except (KeyError, TypeError) as exc:
            raise ValueError('The analysis lost its modular measurement selection.') from exc
        expected = interpreted_modular_data(selections, known, read)
        for retained, original in zip(analysis['modular_interpretations'], expected):
            # Check the selected science, not today's explanatory wording.
            if any(retained.get(k) != original[k] for k in
                   ('measurement', 'vacuum_column', 'S', 'relative_twist', 'source_status')):
                raise ValueError('The analysis changed its selected modular data or source binding.')
            dimension_values = lambda row: {k: v for k, v in row.get('dimensions', {}).items()
                                            if k not in {'scope', 'error_scope'}}
            if dimension_values(retained) != dimension_values(original):
                raise ValueError('The analysis changed its selected S-derived dimensions.')


MODULAR_INTERPRETATIONS = {'type': 'array', 'minItems': 1, 'items': {
    'type': 'object', 'additionalProperties': False,
    'required': ['measurement', 'vacuum_column', 'reason'],
    'properties': {'measurement': TEXT, 'vacuum_column': {'type': 'integer', 'minimum': 0}, 'reason': TEXT}},
    'description': 'Optional physical interpretations of retained modular measurements. Identify the vacuum '
        'column and explain the physical evidence for the basis, action and vacuum convention, independently '
        'of expected TQFT data. Leave unresolved choices unselected. Selection does not certify source quality.'}


def interpreted_modular_data(selections, known, read):
    """Deliver selected finite matrices without recalculation or target fitting.

    The agent owns the physical interpretation. This function only selects an
    existing matrix and binds it to its measurement; every candidate, original
    defect and convention stays readable in that measurement. In particular,
    selecting a diagnostic decomposition does not make its projection valid.
    """
    error = next(jsonschema.Draft202012Validator(MODULAR_INTERPRETATIONS).iter_errors(selections), None)
    if error is not None:
        raise ValueError('Invalid modular interpretations: ' + error.message)
    answer, seen = [], set()
    for selection in selections:
        key, vacuum = selection['measurement'], selection['vacuum_column']
        if key in seen or key not in known:
            raise ValueError('Select each retained modular measurement at most once.')
        seen.add(key)
        ref = known[key]
        observation = read(ref)
        request, result = observation.get('request', {}), observation.get('result', {})
        if observation.get('status') != 'computed':
            raise ValueError('A modular interpretation requires a computed measurement.')
        if (request.get('kind') == 'mapping_class' and result.get('word') in {'S', 'U*S^-1'}
                and request.get('generator_product') == result['word']):
            branch = next((c for c in result.get('candidates', []) if c['vacuum_column'] == vacuum), {})
            dimensions = branch.get('dimensions')
        elif request.get('kind') == 'modular_s':
            branch = result
            dimensions = next((c for c in result.get('dimension_candidates', [])
                               if c['vacuum_column'] == vacuum), None)
        else:
            raise ValueError('Select extracted S or a retained S/U*S^-1 interpretation, not an arbitrary action.')
        if branch.get('S') is None:
            raise ValueError('This measurement has no extracted S with the selected vacuum column.')
        if dimensions is None:
            from autotqft.realization.observables import matrix_from_record
            from autotqft.realization.topological_observables import dimensions_from_s
            dimensions = dimensions_from_s(matrix_from_record(branch['S']), vacuum_column=vacuum)
        answer.append({'measurement': deepcopy(ref), 'vacuum_column': vacuum, 'reason': selection['reason'],
            'S': deepcopy(branch['S']), 'relative_twist': deepcopy(branch.get('relative_twist')),
            'dimensions': deepcopy(dimensions), 'source_status': branch['status'],
            'scope': 'Agent physical interpretation of finite measured data. Original source quality, '
                'projection defects, basis/action assumptions and finite-size limits remain. '
                'Relative twists remove a common phase; no absolute framing phase or central charge is inferred.'})
    return answer


@verb({"observations": TEXT, "limitations": TEXT, "next_questions": TEXT,
       "modular_interpretations": MODULAR_INTERPRETATIONS},
      ("observations", "limitations", "next_questions"))
def analyze(params, session):
    """Freeze analysis with all attempts and original history; a new computation is optional."""
    session.mutable()
    if any(not job.collected for job in session.jobs.values()):
        raise ValueError("Collect every submitted job's result or operational nonresult before freezing analysis. "
                         "An explicitly deferred unstarted attempt can be reviewed, stopped and collected; "
                         "retain its missing evidence and continuation in the analysis.")
    if (not session.runs and not session.history and
            not any(session.ledger.get(k) for k in ('measurements', 'size_analyses', 'sector_analyses'))):
        raise ValueError("At least one attempted run, observation or complete bound study history is required.")
    record = {"role": "numerical_initial_analysis", "input_bindings": session.ledger["input_bindings"],
              "runs": [{"resource": r["resource"], "sha256": r["sha256"], "byte_count": r["byte_count"]}
                       for r in session.runs.values()], **params,
              "authority": "agent_physical_assessment_of_finite_evidence_not_exact_verification"}
    if 'modular_interpretations' in params:
        known = evidence_sources(session.ledger, session.history)
        known.update((r['resource'], r) for r in session.ledger.get('measurements', []))
        record['modular_interpretations'] = interpreted_modular_data(
            params['modular_interpretations'], known, evidence_reader(session))
    for name in ("measurements", "size_analyses", "sector_analyses", "jobs"):
        if name in session.ledger:
            record[name] = deepcopy(session.ledger[name])
    ref = session.store("analysis.json", encoded(record))
    session.ledger["analysis"] = ref
    session.frozen = True
    return {**ref, "status": "frozen", "run_count": len(session.runs)}


def install_experiment(session, document, request):
    """Restore an immutable submitted experiment in its physical research context."""
    if 'quality_tolerance' in request:
        quality = request['quality_tolerance']
        effective = {**session.policy, 'quality_tolerance': quality}
        validate_policy(effective)
        if quality > session.policy['quality_tolerance'] or (
                'solver_options' in request and request['solver_options'].get('tolerance') != quality):
            raise ValueError('The submitted quality tolerance differs from its study requirement or native request.')
    key = request["plan"]
    expected, refused = normalize_instance(session.document, document["instance"], session.policy["max_cells"])
    ref = {"resource": "plans/" + key + "/model.json", **binding(encoded(document))}
    if (not re.fullmatch(r"p[0-9]+", key) or expected != document or
            set(document["instance"].get("parameters", {})) != set(session.document["instance"].get("parameters", {})) or
            (refused and (request["availability"] != "cell_budget_exceeded_before_expansion" or request["dimension"] is not None)) or
            request["instance"] != document["instance"] or request["model"] != ref or
            request["policy_binding"] != session.ledger["input_bindings"]["policy.json"] or
            request["method"] not in {"complete_dense_reference", "matrix_free_low_energy", "iterative_low_energy", 'complete_sector_reference', 'finite_mps'}):
        raise ValueError("The submitted experiment changed its physical definition or numerical binding.")
    if key in session.experiments:
        if session.experiments[key] != (document, request):
            raise ValueError("Conflicting numerical experiment identity.")
        return
    session.store(ref["resource"], encoded(document))
    experiment_ref = session.store("plans/" + key + "/request.json", encoded(request))
    session.experiments[key] = (document, request)
    session.ledger["plans"].append(experiment_ref)


def execute():
    """Compute one already bound experiment; no research strategy is selected here."""
    parser = argparse.ArgumentParser(description=execute.__doc__)
    parser.add_argument("--task", required=True)
    parser.add_argument("--plan", dest="experiment_id", required=True)  # Retained C stage argv.
    parser.add_argument("--output", required=True)
    args = parser.parse_args(sys.argv[2:])
    root = Path(args.output).resolve()
    storage.require_external_output(root, storage.input_owners(args.task, args.experiment_id, calculation=True))
    if root.exists() or root.is_relative_to(Path(__file__).resolve().parents[3]):
        raise ValueError("Use a fresh output outside the source checkout.")
    from autotqft.dshworker import Worker
    from autotqft.realization.numerical_execution import observe_worker_memory
    worker = Worker(root, "numerical-study", numerical_task=args.task)
    experiment = json.loads(Path(args.experiment_id).read_bytes())
    install_experiment(worker.numerical_session, **experiment)
    for name in mps_input_references(experiment['request']):
        worker.numerical_session.mps_inputs[experiment['request']['plan'], name] = Path(args.experiment_id).parent/name
    worker.checkpoint()
    with observe_worker_memory():
        worker.dispatch("numerical-study.run", {"experiment_id": experiment["request"]["plan"]})
    session = worker.numerical_session
    record = {"role": "numerical_computation", "input_bindings": session.ledger["input_bindings"],
              "runs": [{k: r[k] for k in ("resource", "sha256", "byte_count")} for r in session.runs.values()]}
    session.ledger["computation"] = session.store("computation.json", encoded(record))
    worker.checkpoint()


def execute_measurement():
    """Run one frozen retained-state measurement using the ordinary implementation."""
    parser = argparse.ArgumentParser(description=execute_measurement.__doc__)
    parser.add_argument('--measurement', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args(sys.argv[2:])
    root, source = Path(args.output).resolve(), Path(args.measurement).resolve()
    payload = json.loads(source.read_bytes())
    owners = storage.input_owners(source, *(source.parent/selected['directory']
                                          for selected in payload['sources'].values()), calculation=True)
    storage.require_external_output(root, owners)
    if root.exists() or root.is_relative_to(Path(__file__).resolve().parents[3]):
        raise ValueError('Use a fresh measurement output outside the source checkout.')
    root.mkdir()
    # One detached calculation has no researcher, conversation or complete
    # historical catalogue. Its selected sources retain their original IDs.
    session = Session.__new__(Session)
    session.root = root/'numerical'
    session.root.mkdir()
    session.document, session.policy = payload['document'], payload['policy']
    session.history, session.executor, session.frozen = None, None, False
    session.mps_inputs, session.retained_roots, session.experiments, session.runs, session.jobs = {}, {}, {}, {}, {}
    session.resources = {name: text.encode('utf-8') for name, text in payload['resources'].items()}
    session.ledger = payload['ledger']
    for key, selected in payload['sources'].items():
        session.experiments[key] = selected['document'], selected['request']
        session.runs[key] = selected['record']
        session.retained_roots[key] = source.parent/selected['directory']
    key = next(iter(payload['sources']))
    started = time.monotonic()
    from autotqft.realization.numerical_execution import observe_worker_memory
    numerical_progress(key, {'phase': 'measurement_start'})
    try:
        with observe_worker_memory():
            result = _measure(payload['request'], session,
                              read=evidence_reader(session, frozen_inputs=payload['resources']))
    except Exception:
        numerical_progress(key, {'phase': 'measurement_failure', 'elapsed_seconds': time.monotonic()-started})
        raise
    (root/'result.json').write_bytes(encoded(result))
    numerical_progress(key, {'phase': 'measurement_return', 'elapsed_seconds': time.monotonic()-started})


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "execute":
        return execute()
    if len(sys.argv) > 1 and sys.argv[1] == 'execute-measurement':
        return execute_measurement()
    parser = argparse.ArgumentParser(description="Prepare a physical model, explicit study limits and optional research inputs for a numerical session.")
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    for name in ("max-dimension", "max-cells", "max-runs"):
        parser.add_argument("--" + name, type=int, required=True)
    parser.add_argument("--quality-tolerance", type=float, required=True)
    parser.add_argument("--memory-bytes", type=int, help="Optional prior memory requirement estimate, including dense preflight; not a limit.")
    parser.add_argument("--low-energy-options", help="Default low-energy allocations; individual experiments may select their method and options.")
    parser.add_argument("--research", help="Explicit JSON question and typed text resources; hypotheses remain separate from the physical model.")
    args = parser.parse_args()
    policy = {name: getattr(args, name) for name in POLICY["required"]}
    if args.memory_bytes is not None:
        policy["memory_bytes"] = args.memory_bytes
    if args.low_energy_options:
        policy["low_energy"] = json.loads(Path(args.low_energy_options).read_bytes())
    research = json.loads(Path(args.research).read_bytes()) if args.research else None
    print(json.dumps(prepare_task(args.model, args.output, policy, research=research), indent=2))


if __name__ == "__main__":
    main()
