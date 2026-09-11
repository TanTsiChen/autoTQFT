"""Executable, target-blind first-round policy and its finite reference driver.

The guide fixes computation order and resource routing, not scientific phase
admission. Its optional observations use the existing numerical consumer.
The CLI exercises exactly the same plan/run/guide boundary without an LLM.
"""

from copy import deepcopy
import argparse
import json
import math
import os
from pathlib import Path

import sympy as sp

from autotqft.lattice.expressions import constant
from autotqft.lattice.model import interpret
from autotqft.realization.dense_reference import spectral_prefixes


DEFAULT = {"version": 1, "multiplet_ratio_max": 0.1, "max_probe_elements": 1_000_000}
LOW_ENERGY_DEFAULTS = {"max_iterations": 200, "seed": 0, "exterior_levels": 2,
                       "independent_starts": 2, "subspace_tolerance": 1e-5,
                       "chunk_rows": 65536, "block_padding": 0, "solver": "adaptive",
                       "native_solver": "lobpcg", "preconditioner": "auto",
                       "subspace_max_basis": 128, "count_max_sectors": 262144,
                       "allow_empirical_observables": False}
LOW_ENERGY_SCHEMA = {"type": "object", "additionalProperties": False,
    "required": ["dense_pilot_max_dimension", "initial_count", "max_count", "memory_bytes"],
    "properties": {**{name: {"type": "integer", "minimum": 1} for name in
        ("dense_pilot_max_dimension", "initial_count", "max_count", "memory_bytes",
         "max_iterations", "exterior_levels", "chunk_rows", "minimum_count")},
        "seed": {"type": "integer", "minimum": 0},
        "block_padding": {"type": "integer", "minimum": 0},
        "solver": {"enum": ["lobpcg", "adaptive"], "type": "string"},
        "native_solver": {"enum": ["lobpcg", "primme"], "type": "string"},
        "preconditioner": {"enum": ["auto", "none"], "type": "string"},
        "native_max_matvecs": {"type": "integer", "minimum": 1},
        "subspace_max_basis": {"type": "integer", "minimum": 2},
        "count_max_sectors": {"type": "integer", "minimum": 0},
        "independent_starts": {"type": "integer", "minimum": 2},
        "subspace_tolerance": {"type": "number", "exclusiveMinimum": 0},
        "allow_empirical_observables": {"type": "boolean"}}}
FINITE_SIZE_SCALAR = {"oneOf": [{"type": "number"}, {
    "type": "object", "additionalProperties": False, "required": ["rational"],
    "properties": {"rational": {"type": "array", "minItems": 2, "maxItems": 2,
        "prefixItems": [{"type": "integer"}, {"type": "integer", "minimum": 1}]}}}]}
FINITE_SIZE_SCHEMA = {"type": "object", "additionalProperties": False,
    "required": ["coordinates", "models"], "properties": {
        "coordinates": {"type": "array", "minItems": 1, "items": {
            "type": "object", "additionalProperties": False, "required": ["shape", "length"],
            "properties": {"shape": {"type": "array", "minItems": 1,
                "items": {"type": "integer", "minimum": 1}}, "length": FINITE_SIZE_SCALAR}}},
        "models": {"type": "array", "minItems": 1, "items": {
            "type": "object", "additionalProperties": False,
            "required": ["id", "powers", "remainder_amplitude", "remainder_power"],
            "properties": {"id": {"type": "string", "minLength": 1},
                "powers": {"type": "array", "maxItems": 2, "uniqueItems": True,
                    "items": {"type": "integer", "minimum": 1}},
                "remainder_amplitude": FINITE_SIZE_SCALAR,
                "remainder_power": {"type": "integer", "minimum": 1}}}},
        "drop_smallest": {"type": "array", "minItems": 1,
            "items": {"type": "integer", "minimum": 0}},
        "minimum_points": {"type": "integer", "minimum": 2},
        "max_vertices": {"type": "integer", "minimum": 0}}}
SCHEMA = {"type": "object", "additionalProperties": False,
          "required": list(DEFAULT),
          "properties": {"version": {"const": 1, "type": "integer"},
                         "multiplet_ratio_max": {"type": "number", "exclusiveMinimum": 0,
                                                 "exclusiveMaximum": 1},
                         "max_probe_elements": {"type": "integer", "minimum": 1},
                         "finite_size": FINITE_SIZE_SCHEMA,
                         "size_plan": {"type": "array", "minItems": 1, "items": {
                             "type": "object", "additionalProperties": False, "required": ["shape", "role"],
                             "properties": {"shape": {"type": "array", "minItems": 1,
                                                      "items": {"type": "integer", "minimum": 1}},
                                            "role": {"enum": ["smoke", "spectrum"], "type": "string"}}}}}}
ORDER = ["finite_problem_and_resources", "eigensystem_and_quality", "spectral_manifolds",
         "local_diagnostics", "ordinary_EE_and_ES", "size_comparison",
         "TEE_applicability", "modular_applicability", "chiral_applicability", "freeze"]


def definition(policy, low_energy=None):
    """The actual declared rules, also serialized with each new study."""
    result = {"policy": deepcopy(policy), "order": list(ORDER),
            "instance_sequence": "explicit size_plan with smoke/spectrum roles; without one, supplied shape and +1/+2 on each axis are smoke checks only; retain boundaries and all couplings",
            "size_plan_source": "explicit_numerical_policy" if "size_plan" in policy else "reference_smoke_default",
            "spectral_rule": "retain every prefix; allocate probes to every prefix with a positive error-adjusted exterior gap and splitting/gap <= multiplet_ratio_max; include q=1 when resolved",
            "ratio_role": "resource allocation heuristic from the earlier reference study; neither a degeneracy tolerance nor a phase threshold",
            "per_instance": ["exact Hermiticity and complete eigensystem quality",
                             "all spectral prefixes, including competing bands and missing exterior",
                             "all parity-even onsite basis projections and their pair correlations",
                             "ordinary EE/ES on half-cell slabs for all eigenvectors in the allocated prefixes"],
            "size_rule": "preflight every declared shape and retain refusals; execute ready shapes in order within budget; stop growth after a failed/unavailable execution; never substitute a narrower geometry",
            "stability": "parameter/perturbation scans are a subsequent round; first-round couplings are fixed",
            "probe_budget": "preflight declared dense-work/output element estimates separately for local and entanglement diagnostics; defer a whole diagnostic above max_probe_elements, without pruning its q values or operators",
            "inference": "no unconditional bulk gap, exact GSD, TEE, edge CFT, modular matrix or phase is inferred from an ordinary spectrum/entropy",
            "target_data_consumed": []}
    if "finite_size" in policy:
        result["order"].insert(result["order"].index("size_comparison")+1, "conditional_gap_assessment")
        result["finite_size_rule"] = "apply only the declared coordinates/models/ranges to retained spectrum-role gaps; preserve every q, failed fit and missing size; assumptions and geometry remain caller-declared"
    if low_energy is not None:
        result["low_energy"] = {**LOW_ENERGY_DEFAULTS, **deepcopy(low_energy)}
        result["per_instance"][:2] = [
            "complete dense pilot within its declared dimension; otherwise matrix-free returned-pair checks",
            "all returned prefixes; independent-start and expanded-block stability leaves lowest-index coverage unresolved"]
        result["pilot_rule"] = "compatible earlier complete pilots can increase the declared initial count, including exterior levels; no compatible pilot uses the explicit initial allocation; an unaffordable pilot window is retained as unavailable"
        result["spectral_rule"] = "retain complete-pilot prefixes and every returned partial prefix with method and coverage; empirical probe allocation requires the explicit policy and stable returned subspaces"
    return result


def method_request(document, numeric_policy, pilots=()):
    """Select one method and initial allocation before solving this instance."""
    model = interpret(document)
    dimension = model.dimension
    configured = numeric_policy.get("low_energy")
    memory = numeric_policy.get("memory_bytes")
    dense_estimate = None
    if configured is None or (dimension is not None and dimension <= configured["dense_pilot_max_dimension"]):
        dense_request = {"method": "complete_dense_reference"}
        if memory is None or dimension is None:
            return dense_request
        from autotqft.realization.dense_reference import storage_estimate
        dense_estimate = storage_estimate(model)
        dense_request["resource_estimate"] = dense_estimate
        if dense_estimate["estimated_peak_bytes"] <= memory:
            return dense_request
        if configured is None:
            return {**dense_request, "availability": "dense_memory_estimate_exceeds_allocation"}
    options = {**LOW_ENERGY_DEFAULTS, **configured}
    for name in ("dense_pilot_max_dimension", "allow_empirical_observables"):
        options.pop(name)
    options.update(tolerance=numeric_policy["quality_tolerance"],
                   ratio_limit=numeric_policy["first_round"]["multiplet_ratio_max"])
    if dimension is None:
        return {"method": "matrix_free_low_energy", "solver_options": options,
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
            return {"method": "matrix_free_low_energy", "solver_options": options,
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
    result = {"method": "matrix_free_low_energy", "solver_options": options,
              "configured_max_count": configured["max_count"], "pilot_allocation": planning,
              "pilot_inputs": [pilot["references"] for pilot in compatible],
              "incompatible_pilots": len(pilots) - len(compatible)}
    if dense_estimate is not None:
        result.update(method_selection_reason="dense_pilot_memory_unavailable",
                      dense_resource_estimate=dense_estimate)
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
            from autotqft.realization.low_energy import matrix_free_storage_estimate, matrix_free_working_count
        except ImportError:
            result["availability"] = "optional_low_energy_runtime_unavailable"
            return result
        working = matrix_free_working_count(options["initial_count"],
            block_padding=options["block_padding"], solver=options["solver"])
        if options["native_solver"] == "lobpcg" and "native_max_matvecs" in options:
            result["availability"] = "native_matvec_limit_requires_primme"
            return result
        if options["native_solver"] == "primme":
            from autotqft.realization import primme_solver
            if working > dimension:
                result["availability"] = "initial_primme_working_allocation_exceeds_dimension"
                return result
            if options["solver"] != "adaptive":
                result["availability"] = "primme_requires_adaptive_policy"
                return result
            try:
                primme_solver.runtime()
                basis = primme_solver.basis_size(dimension, options["initial_count"], working, options["subspace_max_basis"])
            except ValueError as exc:
                result.update(availability="primme_runtime_or_basis_unavailable", detail=str(exc))
                return result
            result["native_basis_size"] = basis
        elif 5 * working > dimension:
            result["availability"] = "initial_working_block_requires_dense_fallback"
            return result
        estimate = matrix_free_storage_estimate(model, options["initial_count"],
            working_count=working, chunk_rows=options["chunk_rows"],
            max_iterations=options["max_iterations"])
        result.update(resource_estimate=estimate,
                      resource_scope="initial block only; compiled local storage, window growth and observables are checked separately")
        if estimate["estimated_peak_bytes"] > options["memory_bytes"]:
            result["availability"] = "initial_block_memory_estimate_exceeds_allocation"
    return result


def size_plan(document, numeric_policy):
    """Separate implementation controls from requested scientific sizes.

    A spectrum role is a requested use, not a certificate of scaling adequacy.
    Budget filtering must never replace the requested sequence with smoke data.
    """
    plan = deepcopy(numeric_policy["first_round"].get("size_plan", [
        {"shape": [n + offset for n in document["instance"]["shape"]], "role": "smoke"}
        for offset in range(3)]))
    shapes = [tuple(row["shape"]) for row in plan]
    if any(len(shape) != len(document["instance"]["shape"]) for shape in shapes):
        raise ValueError("Every planned shape must have the model's spatial dimension.")
    if len(set(shapes)) != len(shapes):
        raise ValueError("A size plan must not count the same shape twice.")
    spectrum_seen = False
    for row in plan:
        if row["role"] == "spectrum":
            spectrum_seen = True
        elif spectrum_seen:
            raise ValueError("Smoke checks must precede spectrum sizes.")
    if "finite_size" in numeric_policy["first_round"]:
        spectra = {tuple(row["shape"]) for row in plan if row["role"] == "spectrum"}
        coordinates = numeric_policy["first_round"]["finite_size"]["coordinates"]
        if any(tuple(row["shape"]) not in spectra for row in coordinates):
            raise ValueError("Finite-size coordinates must refer to explicitly planned spectrum shapes.")
    return plan


def instance_schedule(document, numeric_policy):
    """Resolve every requested size before allocation; retain roles and refusals."""
    records = []
    for offset, requested in enumerate(size_plan(document, numeric_policy)):
        instance = deepcopy(document["instance"])
        instance["shape"] = requested["shape"]
        dimension = None
        if math.prod(instance["shape"]) > numeric_policy["max_cells"]:
            status = "cell_budget_exceeded_before_expansion"
        else:
            try:
                model = interpret({**document, "instance": instance})
                dimension = model.dimension
                status = ("infinite_local_space_requires_projection" if dimension is None else
                          "dimension_budget_exceeded" if dimension > numeric_policy["max_dimension"] else "ready")
            except (ValueError, KeyError):
                status = "model_not_defined_on_this_shape"
        preflight = {}
        if status == "ready" and "memory_bytes" in numeric_policy:
            preflight = method_request({**document, "instance": instance}, numeric_policy)
            status = preflight.get("availability", status)
        records.append({"sequence_index": offset, "size_role": requested["role"],
                        "instance": instance, "dimension": dimension,
                        "availability": status,
                        **({"resource_preflight": preflight} if preflight else {})})
    return records


def screen(summary, policy, *, allow_empirical=False):
    """Deterministic allocation, with every prefix and its reason retained."""
    ratio_limit = policy["multiplet_ratio_max"]
    if type(ratio_limit) not in (int, float) or not math.isfinite(ratio_limit) or not 0 < ratio_limit < 1:
        raise ValueError("A finite allocation ratio strictly between zero and one is required.")
    e = summary["energies"]
    quality = summary["quality"]
    from autotqft.realization.low_energy_run import MATRIX_FREE_METHODS
    if summary.get("method") in MATRIX_FREE_METHODS:
        from autotqft.realization.low_energy import empirical_prefixes
        from autotqft.realization.spectral_window import gap_report
        passed = quality["status"] == "passed_returned_pair_checks"
        if quality["coverage"] != "unresolved" or quality["ordered_energy_error_estimate"] is not None:
            raise ValueError("Matrix-free observations cannot claim indexed coverage.")
        rows = empirical_prefixes(summary, ratio_limit=ratio_limit) if passed else []
        gaps = gap_report(summary)
        by_q = {row["q"]: row for row in gaps["prefixes"]}
        stable = any(row["empirical_eligible"] for row in rows)
        for row in rows:
            row.update(splitting=row["returned_splitting"], exterior_gap=row["returned_exterior_gap"],
                       probe_allocation=bool(allow_empirical and row["empirical_eligible"]),
                       gap_assessment=by_q[row["q"]])
        return {"status": "partial_spectrum" if passed else "failed_returned_pair_checks",
                "policy": deepcopy(policy), "prefixes": rows,
                "candidate_q": [row["q"] for row in rows if row["diagnostic_candidate"]],
                "stable_subspace_q": [row["q"] for row in rows
                                      if row.get("evidence", {}).get("subspace_status") == "empirically_stable"],
                "coverage": "unresolved", "states_qualified": passed, "lowest_indices_checked": False,
                "interval_count_evidence": quality.get("interval_count_evidence"),
                "gap_assessment": {k: v for k, v in gaps.items() if k != "prefixes"},
                "prefix_basis": "empirical_block_stability_only" if stable else "returned_eigenpairs_only",
                "window": summary["window"], "ground_state_degeneracy": None,
                "scope": "returned-frame diagnostics and separately scoped finite counts/gap estimates; no whole-window coverage or GSD selection"}
    radius = quality["ordered_energy_error_estimate"]
    if (not e or not all(type(x) in (int, float) and math.isfinite(x) for x in e) or
            any(b < a for a, b in zip(e, e[1:])) or
            type(radius) not in (int, float) or not math.isfinite(radius) or radius < 0 or
            quality["status"] != "passed_finite_matrix_checks" or
            quality["coverage"] != "complete_unreduced_finite_product_space" or
            len(e) != summary["dimension"]):
        raise ValueError("First-round screening requires qualified complete-spectrum diagnostics.")
    rows = spectral_prefixes(summary)["prefixes"]
    for row in rows:
        gap = row["exterior_gap_minus_error"]
        ratio = row["splitting_plus_error"]/gap if gap is not None and gap > 0 else None
        eligible = ratio is not None and (row["q"] == 1 or ratio <= ratio_limit)
        row.update(probe_allocation=eligible, splitting_gap_ratio_with_error=ratio,
                   reason=("allocated_resolved_single_state" if row["q"] == 1 else "allocated_by_declared_ratio") if eligible else
                   "missing_exterior_level" if gap is None else
                   "exterior_gap_not_resolved" if gap <= 0 else "broad_prefix_under_declared_ratio")
        # Reuse the complete-spectrum radius, including coefficient conversion.
        # Coverage of ordered energies does not qualify a prefix's state leakage.
        q = row["q"]
        rounding = 16*math.ulp(max(abs(e[0]), abs(e[q-1]), abs(e[q]) if q < len(e) else 0.))
        interval = ([max(0., gap-rounding), row["exterior_gap"]+2*radius+rounding]
                    if gap is not None else None)
        row["gap_assessment"] = {
            "q": q, "spectral_prefix_supported": True, "subspace_supported": False,
            "subspace_evidence": "per_prefix_leakage_not_assessed_by_complete_spectrum_adapter",
            "gap_interval_estimate": interval,
            "gap_lower_estimate": interval[0] if interval is not None else None,
            "gap_lower_evidence": "complete_finite_spectrum" if interval is not None else "missing_exterior_level",
            "exterior_level_returned": interval is not None,
            "gap_status": "missing_exterior_level" if interval is None else
                          "positive_lower_estimate" if interval[0] > 0 else "exterior_coverage_or_resolution_unresolved",
            "ordered_energy_error_estimate": radius, "subtraction_roundoff_allowance": rounding,
            "floating_point_certified": False,
            "scope": "complete finite spectrum with floating error estimates; no prefix-state precision or bulk inference"}
    return {"status": "computed", "policy": deepcopy(policy), "prefixes": rows,
            "coverage": quality["coverage"], "states_qualified": True, "lowest_indices_checked": True,
            "prefix_basis": "complete_finite_spectrum",
            "candidate_q": [row["q"] for row in rows if row["probe_allocation"]],
            "ground_cluster_at_diagnostic_resolution": sum(value-e[0] <= 2*radius for value in e),
            "ground_state_degeneracy": None,
            "scope": "finite spectral candidates; floating-point error estimates, no topological or thermodynamic decision"}


def conditional_requests(facts):
    """Interpret qualified numerical-method facts for later consumers.

These predicates establish readiness to attempt a measurement, never the
validity of an estimate. Host/consumer qualification supplies the facts; an
LLM assertion does not qualify a method. Unknown facts remain missing.
"""
    requirements = {
        "TEE": ("two_spatial_dimensions", "qualified_states", "qualified_TEE_estimator",
                "physical_region_or_width_sequence", "state_sector_and_boundary_convention",
                "correlation_length_and_scale_checks"),
        "S": ("two_spatial_dimensions", "qualified_states", "covered_candidate_subspace",
              "qualified_S_method", "oriented_cycles", "qualified_MES_or_microscopic_action",
              "phase_and_label_conventions"),
        "T_or_modular_word": ("two_spatial_dimensions", "qualified_states", "covered_candidate_subspace",
                              "qualified_T_method", "microscopic_action_or_isolated_path",
                              "endpoint_homology_identification", "phase_framing_and_nonuniversal_correction"),
        "chiral_response": ("two_spatial_dimensions", "qualified_chiral_method",
                            "physical_response_or_partial_translation", "state_geometry_and_scale_checks",
                            "phase_or_response_normalization_and_lift_scope"),
        "derived_c_mod_8": ("measured_modular_data", "qualified_unitary_modular_interpretation",
                            "dimension_twist_and_orientation_conventions"),
    }
    names = {name for values in requirements.values() for name in values}
    if set(facts)-names or any(type(value) is not bool for value in facts.values()):
        raise ValueError("Use only declared Boolean numerical-method facts.")
    return [{"quantity": quantity, "status": "ready_to_attempt" if not missing else "deferred",
             "missing": missing,
             "result_kind": "derived_from_modular_observations" if quantity == "derived_c_mod_8" else "measurement_required"}
            for quantity, needed in requirements.items()
            for missing in [[name for name in needed if not facts.get(name, False)]]]


def geometry_comparison(document, schedule, computed_shapes):
    """Describe oriented shape families without assuming a Hamiltonian symmetry.

    Cell-domain spans use L_i a_i; on an open axis they are not the diameter
    of the finite site set. Periodic entries are lengths of the declared
    generating cycles, not a shortest winding cycle or correlation length.
    """
    vectors = [[constant(x) for x in v] for v in document["lattice"]["vectors"]]
    lengths = [sp.sqrt(sum(x*x for x in v)) for v in vectors]
    points, families, strips = [], {}, {}
    for row in schedule:
        if row["size_role"] != "spectrum":
            continue
        shape = tuple(row["instance"]["shape"])
        scale = math.gcd(*shape)
        ratio = tuple(n // scale for n in shape)
        parity = tuple(n % 2 for n in shape)
        # A failed geometric conversion cannot invalidate an existing spectrum.
        try:
            spans = [float(n * length) for n, length in zip(shape, lengths)]
            spans = spans if all(math.isfinite(x) and x > 0 for x in spans) else None
        except (OverflowError, TypeError, ValueError):
            spans = None
        points.append({"shape": list(shape), "cell_shape_ratio": list(ratio),
                       "uniform_cell_scale": scale, "parity": list(parity),
                       "cell_domain_axis_spans": spans,
                       "computed_spectrum": shape in computed_shapes,
                       "preflight_availability": row["availability"]})
        family = families.setdefault(ratio, {"cell_shape_ratio": list(ratio),
            "requested_shapes": [], "computed_shapes": [], "computed_scales": [],
            "computed_parities": []})
        family["requested_shapes"].append(list(shape))
        if shape in computed_shapes:
            family["computed_shapes"].append(list(shape))
            family["computed_scales"].append(scale)
            if list(parity) not in family["computed_parities"]:
                family["computed_parities"].append(list(parity))
        if len(shape) > 1:
            for axis in range(len(shape)):
                key = (axis, tuple(n for i, n in enumerate(shape) if i != axis))
                strip = strips.setdefault(key, {"varying_axis": axis,
                    "fixed_extents": [{"axis": i, "cells": n} for i, n in enumerate(shape) if i != axis],
                    "requested_shapes": [], "computed_shapes": []})
                strip["requested_shapes"].append(list(shape))
                if shape in computed_shapes:
                    strip["computed_shapes"].append(list(shape))
    return {"spatial_dimension": len(vectors), "periodic_axes": document["instance"]["periodic"],
            "length_unit": document["units"]["length"], "points": points,
            "uniform_growth_families": list(families.values()),
            "fixed_transverse_extent_families": [s for s in strips.values() if len(s["requested_shapes"]) > 1],
            "hamiltonian_symmetry_assessment": "not_performed",
            "commensurability_assessment": "not_performed",
            "correlation_length_separation": "not_assessed",
            "scope": "oriented geometric grouping only; fixed-width growth is not an all-direction bulk limit; parity is recorded, not a proof of compatibility"}


def size_comparison(attempts, schedule, document=None, *, finite_size=None):
    """Keep smoke data out of scientific series; completing sizes is not scaling."""
    computed = [item for item in attempts if item.get("screen") is not None and
                item["status"] == "computed" and item["size_role"] == "spectrum"]
    requested = [row for row in schedule if row["size_role"] == "spectrum"]
    qs = sorted({q for item in computed for q in
                 [*item["screen"]["candidate_q"], *item["screen"].get("stable_subspace_q", []),
                  *[row["q"] for row in item["screen"]["prefixes"]
                    if row.get("gap_assessment", {}).get("spectral_prefix_supported", False)]]})
    result = {"status": "raw_series_available" if len(computed) > 1 else "insufficient_spectrum_sizes",
            "requested_spectrum_sizes": len(requested), "computed_spectrum_sizes": len(computed),
            "size_coverage": ("not_requested" if not requested else "declared_sizes_completed"
                              if len(computed) == len(requested) else "incomplete"),
            "excluded_smoke_plans": [item["plan"] for item in attempts if item["size_role"] == "smoke"],
            "scaling_assessment": "not_performed",
            **({"geometry": geometry_comparison(document, schedule,
                 {tuple(item["shape"]) for item in computed})} if document is not None else {}),
            "series": [{"q": q, "points": [
                {"plan": item["plan"], "shape": item["shape"],
                 "candidate_at_this_size": q in item["screen"]["candidate_q"],
                 "coverage": item["screen"].get("coverage", "complete_unreduced_finite_product_space"),
                 "prefix_basis": item["screen"].get("prefix_basis", "complete_finite_spectrum"),
                 "window_status": item["screen"].get("window", {}).get("status"),
                 **{key: item["screen"]["prefixes"][q-1][key]
                    for key in ("splitting", "exterior_gap", "splitting_gap_ratio_with_error",
                                "splitting_plus_error", "exterior_gap_minus_error",
                                "splitting_gap_ratio_with_margin", "residual_conversion_margin", "probe_allocation",
                                "evidence", "gap_assessment")
                    if key in item["screen"]["prefixes"][q-1]}}
                for item in computed if q <= len(item["screen"]["prefixes"])],
                "missing_points": [{"shape": row["instance"]["shape"],
                    "reason": "returned_window_does_not_reach_prefix" if any(
                        item["shape"] == row["instance"]["shape"] for item in computed) else
                        "spectrum_not_computed", "preflight_availability": row["availability"]}
                    for row in requested if not any(item["shape"] == row["instance"]["shape"] and
                        q <= len(item["screen"]["prefixes"]) for item in computed)]} for q in qs],
            "bulk_gap": None, "topological_GSD": None,
            "limitations": ["a spectrum role or completed size count does not establish scaling adequacy",
                            "physical cycle lengths, correlation-length separation and shape/commensurability families need assessment",
                            "parity and aspect ratio can change under cell growth",
                            "no controlled thermodynamic extrapolation or perturbation scan",
                            "failed and unaffordable sizes remain nonresults"]}
    if finite_size is not None:
        from autotqft.realization.finite_size import assess
        result["finite_size_assessment"] = assess(result, **finite_size)
        result["scaling_assessment"] = "conditional_on_declared_models_and_geometry"
    return result


def guide(session):
    """Return the next allowed command and the ordered accumulated observations."""
    policy = session.policy.get("first_round")
    if policy is None:
        raise ValueError("This task did not select the deterministic first-round policy.")
    attempts = []
    roles = {tuple(row["instance"]["shape"]): row["size_role"] for row in session.first_round_schedule}
    for key, result in session.runs.items():
        item = {"plan": key, "shape": session.plans[key][1]["instance"]["shape"], "status": result["status"]}
        item["size_role"] = roles[tuple(item["shape"])]
        item["screen"] = (json.loads(session.resources[result["first_round"]["resource"]])["spectrum"]
                          if result.get("first_round") else None)
        if result.get("first_round"):
            item["observations"] = result["first_round"]
        attempts.append(item)
    pending = [key for key in session.plans if key not in session.runs]
    next_action, reason = None, None
    scheduled = deepcopy(session.first_round_schedule)
    attempted_shapes = [item["shape"] for item in attempts]
    for row in scheduled:
        row["execution"] = "attempted" if row["instance"]["shape"] in attempted_shapes else "not_attempted"
    remaining = [row for row in scheduled if row["execution"] == "not_attempted" and row["availability"] == "ready"]
    if session.frozen:
        reason = "analysis_already_frozen"
    elif pending:
        next_action = {"verb": "run", "arguments": {"plan": pending[0]}}
    elif attempts and attempts[-1]["status"] != "computed":
        reason = "last_attempt_unavailable_or_failed; repair the consumer or resource policy in a subsequent study"
    elif attempts and attempts[-1].get("screen") and attempts[-1]["screen"].get("window", {}).get("status") == "unresolved":
        reason = "partial_window_unresolved; retain the returned frame and qualify a subsequent allocation"
    elif len(session.runs) >= session.policy["max_runs"]:
        reason = "declared_run_budget_exhausted"
    elif not remaining:
        reason = "declared_shape_sequence_accounted; inspect each preflight refusal"
    else:
        next_action = {"verb": "plan", "arguments": {
            "shape": remaining[0]["instance"]["shape"],
            "reason": "Deterministic first-round %s instance %d: declared shape, fixed couplings/boundaries." %
                      (remaining[0]["size_role"], remaining[0]["sequence_index"]+1)}}
    latest = attempts[-1]["screen"] if attempts else None
    qualified = bool(latest and latest.get("states_qualified", True))
    facts = {"two_spatial_dimensions": len(session.document["instance"]["shape"]) == 2, "qualified_states": qualified,
             "covered_candidate_subspace": bool(latest and latest["candidate_q"] and
                                                   latest.get("lowest_indices_checked", True))}
    compact = [{**item, "screen": {**{k: v for k, v in item["screen"].items() if k != "prefixes"},
                                  "prefix_evidence": [{"q": r["q"], **r.get("evidence", {}),
                                                       **({"gap_assessment": r["gap_assessment"]}
                                                          if "gap_assessment" in r else {})}
                                                      for r in item["screen"]["prefixes"]
                                                      if "evidence" in r or "gap_assessment" in r]}
                if item["screen"] else None} for item in attempts]
    report = {"definition": definition(policy, session.policy.get("low_energy")), "instance_schedule": scheduled, "attempts": compact,
              "size_comparison": size_comparison(attempts, scheduled, session.document,
                  finite_size=policy.get("finite_size") if next_action is None else None),
              "conditional_observations": conditional_requests(facts),
              "conditional_observations_plan": attempts[-1]["plan"] if attempts else None,
              "stop_reason": reason, "next": next_action,
              "scope": "deterministic measurement order and follow-up guide; no scientific admission"}
    if next_action is None and not session.frozen and attempts:
        report["next"] = {"verb": "analyze", "arguments": {
            "observations": "The bound first-round report contains every requested size, its role, attempted outcome and computed observations. Smoke checks are excluded from the scientific size series; unfulfilled spectrum sizes remain explicit.",
            "limitations": "Finite reference measurements only. No bulk gap extrapolation, topological GSD, TEE, S/T, absolute chiral response or phase identification.",
            "next_questions": "Use the recorded missing prerequisites to qualify subsequent size, stability and discriminating measurements."}}
    return report


def observe(result, policy, *, allow_empirical=False):
    """Execute the declared within-instance order after eigensystem quality passes."""
    from autotqft.realization.first_round_observables import local_diagnostics, ordinary_entanglement, probe_elements
    spectrum = screen(result.summary(), policy, allow_empirical=allow_empirical)
    qs = [row["q"] for row in spectrum["prefixes"] if row["probe_allocation"]]
    quality_step = ("eigensystem_quality_passed" if spectrum["lowest_indices_checked"] else
                    "returned_pair_quality_passed" if spectrum["states_qualified"] else "returned_pair_quality_failed")
    result_document = {"spectrum": spectrum, "steps": [quality_step, "spectral_manifolds"]}
    if not qs:
        reason = ("deferred_no_isolated_prefix" if spectrum["lowest_indices_checked"] else
                  "deferred_no_authorized_empirical_prefix")
        result_document.update(local={"status": reason}, entanglement={"status": reason})
        return result_document
    estimates = probe_elements(result.model, qs)
    result_document["probe_allocation"] = {"estimated_elements": estimates, "limit": policy["max_probe_elements"],
                                          "scope": "dense-work/output proxy, not a peak-byte or time guarantee"}
    # A failed estimator must not discard the already qualified spectrum.
    for name, estimator, step in (("local", local_diagnostics, "local_diagnostics"),
                                  ("entanglement", ordinary_entanglement, "ordinary_EE_and_ES")):
        if estimates[name] > policy["max_probe_elements"]:
            result_document[name] = {"status": "deferred_probe_budget"}
            result_document["steps"].append(step + "_deferred_probe_budget")
            continue
        try:
            result_document[name] = estimator(result, qs)
            result_document["steps"].append(step)
        except Exception:
            result_document[name] = {"status": "implementation_failure", "reason": "Finite reference estimator failed."}
            result_document["steps"].append(step + "_failed")
    return result_document


def main():
    parser = argparse.ArgumentParser(description="Execute the declared first numerical round without an LLM.")
    parser.add_argument("--task", required=True, help="Prepared physical-only numerical task with first_round policy.")
    parser.add_argument("--output", required=True, help="Fresh external run directory.")
    parser.add_argument("--compute-only", action="store_true",
                        help="Freeze computation before the separate blind agent's interpretation.")
    args = parser.parse_args()
    root = Path(args.output).resolve()
    checkout = Path(__file__).resolve().parents[3]
    if root.exists() or root == checkout or checkout in root.parents:
        raise ValueError("Use a fresh output directory outside the checkout.")
    from autotqft.dshworker import Worker
    worker = Worker(root, "numerical-study", numerical_task=args.task)
    while True:
        report = worker.dispatch("numerical-study.guide", {})
        action = report["next"]
        if action is None:
            break
        if args.compute_only and action["verb"] == "analyze":
            break
        worker.dispatch("numerical-study." + action["verb"], action["arguments"])
        worker.checkpoint()
        if action["verb"] == "analyze":
            break
    if args.compute_only:
        session = worker.numerical_session
        from autotqft.realization.numerical_program import encoded
        record = {"role": "numerical_computation", "input_bindings": session.ledger["input_bindings"],
                  "runs": [{k: row[k] for k in ("resource", "sha256", "byte_count")}
                           for row in session.runs.values()], "first_round": report}
        session.ledger["computation"] = session.store("computation.json", encoded(record))
    worker.checkpoint()
    if not worker.numerical_session.frozen and not args.compute_only:
        worker.numerical_session.store("first-round-unavailable.json", (json.dumps(report, indent=2) + "\n").encode())
    summary = {"status": "computation_frozen" if args.compute_only else
               "frozen" if worker.numerical_session.frozen else "not_started",
               "run_count": len(worker.numerical_session.runs), "stop_reason": report["stop_reason"],
               **{key: report["size_comparison"][key] for key in
                  ("size_coverage", "requested_spectrum_sizes", "computed_spectrum_sizes", "scaling_assessment")}}
    try:
        print(json.dumps(summary), flush=True)
    except OSError:
        pass  # The retained computation does not depend on a stdout consumer.


if __name__ == "__main__":
    if os.environ.get("AUTOTQFT_EXECUTION_OBSERVATIONS") is not None:
        from autotqft.realization.numerical_execution import observe_worker_memory
        with observe_worker_memory():
            main()
    else:
        main()
