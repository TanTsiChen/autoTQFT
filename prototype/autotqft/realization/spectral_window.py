"""Finite-window exploration decisions, separate from manifold interpretation.

Every numerically resolved boundary is retained. A splitting/gap ratio may
describe a candidate elsewhere, but cannot close this search. These checks
are empirical; they supply neither an index count nor a probability bound.
This module uses only retained numbers and comparison records, never states.
"""

import math
import sys


METHOD = "whole_window_lookahead_and_complement"
POLYNOMIAL_METHOD = "gaussian_chebyshev_complement"
PROBE_DOMAIN = 0x435047
PROBE_FAILURE_BUDGET = 1e-12


def polynomial_evidence(parameters, observations, termination):
    """Recompute a conditional Gaussian/Chebyshev estimate from retained scalars.

    For a fixed eigenvector and r independent CN(0,I) columns,
    P(max |u* g_j| < alpha) = (1-exp(-alpha**2))**r. The complementary
    event bounds every polynomial degree simultaneously. Inversion of T_m
    below the filter interval gives a lower spectral estimate. Floating
    actions and the explicit roundoff proxy are NOT a certified enclosure.
    """
    # scientific-ref:Halko_Martinsson_Tropp_randomized_norm@arxiv_0909.4061v2
    p = parameters
    for key in ("dimension", "deflated_count", "probe_count", "max_degree"):
        if type(p[key]) is not int or p[key] < 1:
            raise ValueError("Invalid polynomial probe allocation.")
    if p["deflated_count"] >= p["dimension"]:
        raise ValueError("The complementary search needs an exterior dimension.")
    for key in ("operator_scale", "boundary_energy", "boundary_residual", "conversion",
                "retained_lower", "retained_upper", "coupling_frobenius",
                "orthogonality_frobenius", "tolerance", "failure_probability"):
        if type(p[key]) not in (float, int) or not math.isfinite(p[key]):
            raise ValueError("Nonfinite polynomial evidence.")
    if (not 0 < p["failure_probability"] < 1 or p["tolerance"] <= 0 or
            min(p[k] for k in ("operator_scale", "boundary_residual", "conversion",
                               "coupling_frobenius", "orthogonality_frobenius")) < 0):
        raise ValueError("Invalid polynomial uncertainty or probability.")
    if (not isinstance(p["seed"], list) or len(p["seed"]) != 3 or
            any(type(v) is not int or v < 0 for v in p["seed"])):
        raise ValueError("Invalid independent probe stream.")
    scale = max(sys.float_info.min, p["operator_scale"], abs(p["retained_lower"]), abs(p["retained_upper"]))
    rounding = 32 * sys.float_info.epsilon * scale * p["dimension"]
    upper = min(sys.float_info.max, max(p["operator_scale"], p["retained_upper"] + scale))
    anchor = min(upper - sys.float_info.epsilon*scale,
                 p["retained_upper"] + max(p["retained_upper"]-p["retained_lower"], rounding))
    alpha = math.sqrt(-math.log1p(-p["failure_probability"]**(1/p["probe_count"])))
    status, history = "complement_search_unresolved", []
    valid = p["orthogonality_frobenius"] <= p["tolerance"] and anchor < upper
    last = 0
    for observation in observations:
        degree = observation["degree"]
        if type(degree) is not int or not last < degree <= p["max_degree"]:
            raise ValueError("Invalid polynomial degree history.")
        last = degree
        for key in ("log_max_polynomial_norm", "rayleigh_upper", "constraint_overlap"):
            if type(observation[key]) not in (int, float) or not math.isfinite(observation[key]):
                raise ValueError("Nonfinite polynomial observation.")
        if observation["constraint_overlap"] < 0 or status != "complement_search_unresolved":
            raise ValueError("Invalid polynomial observation after a terminal decision.")
        logarithm = observation["log_max_polynomial_norm"] - math.log(alpha)
        inverse = (0. if logarithm <= 0 else math.acosh(math.exp(logarithm))
                   if logarithm < 700 else logarithm + math.log(2))
        lower = anchor - (upper-anchor) * math.sinh(inverse/(2*degree))**2
        # This deliberately grows with degree. It is a sensitivity allowance,
        # not a proved forward-error bound for arbitrary matrix-free actions.
        margin = (2*p["coupling_frobenius"] + p["boundary_residual"] +
                  2*p["conversion"] + rounding*(degree+1)**2)
        if not math.isfinite(lower) or not math.isfinite(margin):
            raise ValueError("Nonfinite polynomial estimate or sensitivity allowance.")
        history.append({**observation, "lower_estimate": lower, "uncertainty_margin": margin})
        if valid and observation["constraint_overlap"] <= p["tolerance"]:
            if observation["rayleigh_upper"] + margin < p["boundary_energy"]:
                status = "additional_low_direction_observed"
            elif lower - margin > p["boundary_energy"]:
                status = "checked_no_missing_state_observed"
    if termination not in {"degree_allocation", "decision", "numerical_failure", "workspace_unavailable",
                           "retained_probe_reassessment"}:
        raise ValueError("Unknown polynomial termination.")
    if termination in {"numerical_failure", "workspace_unavailable"}:
        status = "complement_search_unresolved"
    return {"method": POLYNOMIAL_METHOD, "status": status, "parameters": dict(p),
            "observations": list(observations), "termination": termination, "history": history,
            "filter_threshold": anchor, "filter_upper": upper, "gaussian_alpha": alpha,
            "deflated_count": p["deflated_count"], "boundary_energy": p["boundary_energy"],
            "boundary_residual": p["boundary_residual"], "seed": p["seed"],
            "floating_point_certified": False, "lowest_index_coverage": "unresolved",
            "meaning": "conditional ideal-Gaussian exact-arithmetic estimate; floating check has no certified miss probability"}


def reassess_polynomial(evidence, *, boundary_energy, boundary_residual):
    """Use the same fixed-operator norm event at a smaller threshold.

    The event holds for all degrees and thresholds simultaneously. This is
    scalar reuse of one probe, never an independent-start credit or new draw.
    Numerical failures cannot supply a positive reassessment.
    """
    if evidence["termination"] in {"numerical_failure", "workspace_unavailable"}:
        return None
    parameters = {**evidence["parameters"], "boundary_energy": boundary_energy,
                  "boundary_residual": boundary_residual}
    for count in range(1, len(evidence["observations"])+1):
        result = polynomial_evidence(parameters, evidence["observations"][:count],
                                     "retained_probe_reassessment")
        if result["status"] != "complement_search_unresolved":
            return result
    return None


def complement_tolerance(energies, *, q, tolerance, norm_bound):
    """Allocate probe accuracy from the retained lookahead energy buffer.

    Probe vectors are diagnostics, not accepted states. Their physical
    residuals still enter the separation test, and their orthogonality uses
    the original tolerance. Dividing by the operator norm converts an absolute
    residual allowance into the producer's relative-residual convention.
    """
    return max(tolerance, float(energies[-1]-energies[q-1]) / (32*(1+norm_bound)))


def boundaries(energies, residuals, conversion):
    """Describe all cuts and resolution-connected clusters, without choosing q.

    A positive separation concerns the returned Ritz frame only. Residual
    intervals do not identify its position or multiplicity in the true spectrum.
    Roundoff from a large energy offset must not manufacture a resolved gap.
    """
    cuts, clusters, start = [], [], 0
    for i in range(len(energies) - 1):
        left, right = energies[i:i+2]
        rounding = 16 * sys.float_info.epsilon * max(abs(left), abs(right))
        margin = residuals[i] + residuals[i+1] + 2 * conversion + rounding
        gap = right - left
        resolved = gap > margin
        cuts.append({"q": i+1, "returned_gap": gap,
                     "uncertainty_margin": margin, "resolved_in_returned_frame": resolved,
                     "returned_splitting": left - energies[0]})
        if resolved:
            clusters.append({"first_index": start, "last_index": i,
                             "count": i+1-start, "touches_upper_edge": False})
            start = i+1
    if energies:
        clusters.append({"first_index": start, "last_index": len(energies)-1,
                         "count": len(energies)-start, "touches_upper_edge": True})
    return cuts, clusters


def prefix_separated(energies, residuals, conversion, q):
    """A good boundary pair cannot hide a poorly resolved vector inside Q."""
    if q >= len(energies):
        return False
    rounding = 16 * sys.float_info.epsilon * max(abs(energies[q-1]), abs(energies[q]))
    return bool(energies[q]-energies[q-1] > 2*(max(residuals[:q+1])+conversion) + rounding)


def assess(energies, quality, *, conversion, minimum_count, independent_starts,
           exterior_levels, expanded, comparisons, complement=None, align_clusters=False,
           at_allocation_limit=False):
    """Require a larger solve to check a whole previously observed window.

    The prior window must reach the declared observation floor. Its full
    subspace, including its upper boundary and exterior states, must agree
    across fresh starts. A complement search then challenges consistent
    omissions. This does not select a unique low-energy manifold.
    """
    cuts, clusters = boundaries(energies, quality.get("residuals", []), conversion)
    result = {"method": METHOD, "status": "unresolved", "reason": "awaiting_checked_window",
              "minimum_count": minimum_count, "returned_count": len(energies),
              "boundaries": cuts, "resolution_clusters": clusters,
              "candidate_counts": [r["q"] for r in cuts if r["resolved_in_returned_frame"]],
              "selected_manifold_count": None, "upper_edge_open": True,
              "lowest_index_coverage": "unresolved", "complement_search": complement,
              "reference_count": None, "checked_prefix_count": 0,
              "meaning": "bounded empirical exploration; no GSD selection or missing-state probability guarantee"}
    if align_clusters:
        result["boundary_rule"] = "extend_through_boundary_cluster"
    if at_allocation_limit:
        result["at_allocation_limit"] = True
    if quality["status"] != "passed_returned_pair_checks":
        return result
    if quality.get("interval_count_evidence", {}).get("frame_conflict", False):
        result["reason"] = "independent_interval_count_conflict"
        return result
    original_count = expanded.get("reference_count", 0) if expanded else 0
    result["reference_count"] = original_count or None
    if align_clusters and len(energies) >= minimum_count:
        counts = quality.get("interval_count_evidence", {})
        stable = {r["q"] for r in quality.get("stability", {}).get("observed_prefixes", [])
                  if r["evidence"]["empirical_candidate"]}
        counted = [r["count"] for r in counts.get("frame_checks", [])
                   if r["status"] == "counted_subspace_numerically_checked" and
                   r["count"] in stable and r["count"]+exterior_levels <= len(energies)]
        if counted and not counts.get("frame_conflict", False):
            result.update(status="counted_interval_checked", reason="independent_finite_interval_count",
                          checked_prefix_count=max(counted), counted_prefixes=counted)
            return result
    if at_allocation_limit and len(energies) >= minimum_count:
        eligible = []
        for row in quality.get("stability", {}).get("observed_prefixes", []):
            evidence = row["evidence"]
            if (row["diagnostic_candidate"] and
                    evidence["independent_start_status"] == "passed" and
                    evidence["expanded_block_status"] == "passed" and
                    evidence["exterior_levels_observed"] == exterior_levels and
                    evidence["exterior_start_status"] == "passed" and
                    evidence.get("prefix_residual_separation_passed", True) and
                    evidence["exterior_expansion_status"] != "unresolved"):
                eligible.append(row["q"])
        if eligible:
            q = max(eligible)
            if complement is not None:
                q = next((q for q in eligible if energies[q-1] == complement["boundary_energy"] and
                          quality["residuals"][q-1] == complement["boundary_residual"]), q)
            result.update(checked_prefix_count=q, eligible_prefixes_at_limit=eligible,
                          reason="allocation_limited_complement_required",
                          whole_observation_window_checked=False)
            if complement is not None:
                result["reason"] = complement["status"]
                if complement["status"] == "checked_no_missing_state_observed":
                    result.update(status="partially_checked",
                                  reason="allocation_limited_prefix_and_complement_checked")
            return result
    if original_count < minimum_count or original_count + exterior_levels > len(energies):
        result["reason"] = "whole_observation_window_needs_lookahead"
        return result
    q = original_count
    if align_clusters:
        q = next((r["q"] for r in cuts if r["q"] >= original_count and r["resolved_in_returned_frame"]), None)
        if q is None or q + exterior_levels > len(energies):
            result["reason"] = "boundary_cluster_needs_more_exterior_states"
            return result
    records = expanded["prefixes"] + (expanded.get("enlarged_prefixes", []) if align_clusters else [])
    expansion = next((r for r in records if r["q"] == q), {})
    starts = [next((r for r in c["prefixes"] if r["q"] == q), {}) for c in comparisons]
    if not cuts[q-1]["resolved_in_returned_frame"]:
        result["reason"] = "observation_boundary_cuts_an_unresolved_cluster"
        return result
    prefix = next((r for r in quality.get("stability", {}).get("observed_prefixes", []) if r["q"] == q), {})
    if not prefix.get("evidence", {}).get("prefix_residual_separation_passed", True):
        result["reason"] = "observation_prefix_residuals_do_not_resolve_its_boundary"
        return result
    if not expansion.get("passed", False):
        result["reason"] = "whole_observation_subspace_changed_on_expansion"
        return result
    if (len(starts) != independent_starts - 1 or
            not all(r.get("passed", False) and r.get("exterior_energy_count", 0) == exterior_levels
                    and r.get("exterior_spectrum_agrees") is True for r in starts)):
        result["reason"] = "whole_observation_window_not_reproduced_across_starts"
        return result
    result["checked_prefix_count"] = q
    if complement is None:
        result["reason"] = "complement_search_required"
    elif complement["status"] == "checked_no_missing_state_observed":
        result.update(status="empirically_checked", reason="whole_window_and_complement_checked")
    else:
        result["reason"] = complement["status"]
    return result


def complement_result(energies, quality, *, boundary_energy, boundary_residual, conversion,
                      deflated_count, seed, constraint_overlap=None):
    """Compare a checked orthogonal search to the original window boundary.

    Even a passing search could miss an eigenvalue; no exact lower spectral
    bound or independence from the solver implementation is inferred.
    """
    result = {"status": "complement_search_unresolved", "seed": seed,
              "deflated_count": deflated_count, "boundary_energy": boundary_energy,
              "boundary_residual": boundary_residual, "energies": list(energies),
              "quality": quality, "constraint_overlap_frobenius": constraint_overlap,
              "meaning": "orthogonal full-space search; not an exact count or index certificate"}
    if quality["status"] != "passed_returned_pair_checks":
        return result
    rounding = 16 * sys.float_info.epsilon * max(abs(energies[0]), abs(boundary_energy))
    margin = quality["residuals"][0] + boundary_residual + 2 * conversion + rounding
    separation = energies[0] - boundary_energy
    result.update(returned_separation=separation, uncertainty_margin=margin)
    result["status"] = ("checked_no_missing_state_observed" if separation > margin
                        else "additional_low_direction_observed")
    return result


def validate(summary):
    """Recompute metadata decisions only; old archives keep their old policy."""
    assessment = summary["window"].get("search_assessment")
    if assessment is None:
        if summary["quality"].get("stability", {}).get("candidate_rule") == "all_resolved_boundaries":
            raise ValueError("The current candidate rule lost its window exploration evidence.")
        return
    quality = summary["quality"]
    stability = quality.get("stability", {})
    conversion = quality.get("coefficient_conversion_operator_norm_error_estimate",
                             summary["costs"]["operator"]["conversion_operator_norm_error_estimate"])
    complement = assessment["complement_search"]
    if complement is not None and complement.get("method") == POLYNOMIAL_METHOD:
        p = complement["parameters"]
        expected = polynomial_evidence(p, complement["observations"], complement["termination"])
        q = assessment["checked_prefix_count"]
        if (complement != expected or q < 1 or
                p["deflated_count"] != len(summary["energies"]) or
                p["boundary_energy"] != summary["energies"][q-1] or
                p["boundary_residual"] != quality["residuals"][q-1] or
                p["dimension"] != summary["window"]["full_physical_dimension"] or
                p["conversion"] != conversion or p["tolerance"] != quality["tolerance"] or
                p["operator_scale"] != summary["costs"]["operator"]["operator_norm_upper_estimate"] or
                summary["window"].get("complement_rule") != POLYNOMIAL_METHOD or
                summary["window"]["complement_failure_probability_budget"] != PROBE_FAILURE_BUDGET or
                p["probe_count"] != 8 or p["seed"][1] != PROBE_DOMAIN or
                p["seed"][0] != summary["attempts"][0]["seed"] or
                p["max_degree"] != summary["window"]["complement_max_degree"] or
                p["failure_probability"] != summary["window"]["complement_failure_probability_budget"]/summary["window"]["max_count"]):
            raise ValueError("Polynomial evidence lost its bound frame, allocation or numerical meaning.")
        if complement["termination"] == "retained_probe_reassessment":
            bound = False
            for attempt in summary["costs"].get("complement_searches", []):
                original = attempt.get("evidence")
                if original is None or original.get("method") != POLYNOMIAL_METHOD:
                    continue
                parameters = {**p, "boundary_energy": original["boundary_energy"],
                              "boundary_residual": original["boundary_residual"]}
                if parameters != original["parameters"]:
                    continue
                if reassess_polynomial(original, boundary_energy=p["boundary_energy"],
                                       boundary_residual=p["boundary_residual"]) == complement:
                    bound = True
                    break
            if not bound:
                raise ValueError("Reassessed prefix lost its original fixed-operator probe.")
    elif complement is not None:
        expected = complement_result(complement["energies"], complement["quality"],
            boundary_energy=complement["boundary_energy"], boundary_residual=complement["boundary_residual"],
            conversion=conversion, deflated_count=complement["deflated_count"], seed=complement["seed"],
            constraint_overlap=complement["constraint_overlap_frobenius"])
        if complement != expected:
            raise ValueError("Complement evidence changed its numerical meaning.")
        q = assessment["checked_prefix_count"]
        overlap = complement["constraint_overlap_frobenius"]
        if (complement["boundary_energy"] != summary["energies"][q-1] or
                complement["boundary_residual"] != quality["residuals"][q-1] or
                complement["deflated_count"] != len(summary["energies"]) or
                (complement["quality"]["status"] == "passed_returned_pair_checks" and
                 (type(overlap) not in (float, int) or not math.isfinite(overlap) or
                  not 0 <= overlap <= quality["tolerance"]))):
            raise ValueError("Complement search lost its original boundary or orthogonality check.")
        if (summary["window"].get("complement_tolerance_rule") == "retained_buffer_over_32_norm_bound" and
                complement["quality"]["status"] == "passed_returned_pair_checks"):
            expected_tolerance = complement_tolerance(summary["energies"], q=q,
                tolerance=quality["tolerance"], norm_bound=summary["costs"]["operator"]["operator_norm_upper_estimate"])
            if complement["quality"]["tolerance"] != expected_tolerance:
                raise ValueError("Complement search changed its declared residual allocation.")
    expected = assess(summary["energies"], quality, conversion=conversion,
        minimum_count=summary["window"]["observation_floor"],
        independent_starts=stability.get("independent_starts", 2),
        exterior_levels=summary["window"]["exterior_levels"],
        expanded=stability.get("expanded_block_comparison"),
        comparisons=stability.get("start_comparisons", []), complement=complement,
        align_clusters=assessment.get("boundary_rule") == "extend_through_boundary_cluster",
        at_allocation_limit=assessment.get("at_allocation_limit", False))
    if assessment != expected:
        raise ValueError("Window exploration evidence changed its retained decision.")
