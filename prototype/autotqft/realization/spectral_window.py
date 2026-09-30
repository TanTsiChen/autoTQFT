"""Finite-window exploration decisions, separate from manifold interpretation.

Every numerically resolved boundary is retained. A splitting/gap ratio may
describe a candidate elsewhere, but cannot close this search. These checks
are empirical; they supply neither an index count nor a probability bound.
This module uses only retained numbers and comparison records, never states.
"""

from copy import deepcopy
import math
import sys
from fractions import Fraction


METHOD = "whole_window_lookahead_and_complement"
POLYNOMIAL_METHOD = "gaussian_chebyshev_complement"
PROBE_DOMAIN = 0x435047
PROBE_FAILURE_BUDGET = 1e-12
COMPLEMENT_PREFIX_RULE = "reassess_supported_returned_boundaries"


def gap_intervals(energies, residuals, *, conversion, orthogonality,
                  complement_lower_estimate=None, indexed_count=0, counted_exteriors=None, qs=None):
    """Conditional finite-spectrum intervals, including unobserved excitations.

    The caller supplies the coverage evidence separately. A returned exterior
    level alone supplies no positive lower gap estimate. In particular, a
    complement challenge just above the retained prefix need not cover the
    apparent gap to the next returned level. All bounds here use measured
    floating residuals, not certified arithmetic enclosures.
    """
    values = [*energies, *residuals, conversion, orthogonality]
    if (not energies or len(energies) != len(residuals) or
            any(type(x) not in (float, int) or not math.isfinite(x) for x in values) or
            any(b < a for a, b in zip(energies, energies[1:])) or
            min([conversion, *residuals]) < 0 or not 0 <= orthogonality < 1 or
            type(indexed_count) is not int or not 0 <= indexed_count <= len(energies) or
            (complement_lower_estimate is not None and not math.isfinite(complement_lower_estimate))):
        raise ValueError("Invalid finite-spectrum uncertainty evidence.")
    counted_exteriors = counted_exteriors or {}
    if any(type(q) is not int or not 1 <= q <= len(energies) or not math.isfinite(x)
           for q, x in counted_exteriors.items()):
        raise ValueError("Invalid counted exterior estimate.")
    selected = range(1, len(energies)+1) if qs is None else qs
    if (qs is not None and (not isinstance(qs, list) or not qs or
            any(type(q) is not int or not 1 <= q <= len(energies) for q in qs) or len(set(qs)) != len(qs))):
        raise ValueError('Select distinct available prefix counts; uncertainty still uses the entire supplied frame.')
    # scientific-ref:Li_Hermitian_perturbation@LAWN84_1996
    # Polar-orthonormalize V in the bound, without loading its vectors. For
    # G=V*V and d >= ||G-I||, ||G^-1/2|| <= 1/sqrt(1-d). The commutator with
    # diag(E), after subtracting an arbitrary scalar origin, uses the energy
    # span. A Hermitian correction of norm <= 2||HQ-Q diag(E)|| makes the
    # orthonormal Q an exact invariant frame. Its eigenvalues still need an
    # independent index/coverage join; this construction cannot count states.
    root = math.sqrt(1-orthogonality)
    polar = orthogonality/(root*(1+root))
    radius = 2*(math.hypot(*residuals)/root +
                (energies[-1]-energies[0])*math.sqrt(1+orthogonality)*polar) + conversion
    if not math.isfinite(radius):
        raise ValueError("Nonfinite collective residual radius.")
    rows = []
    for q in selected:
        inside = energies[q-1]
        splitting = inside-energies[0]
        outside = energies[q] if q < len(energies) else None
        rounding = 16*sys.float_info.epsilon*max(abs(energies[0]), abs(inside), abs(outside or 0.))
        margin = 2*radius+rounding
        raw_gap = outside-inside if outside is not None else None
        observed = [max(0., raw_gap-margin), raw_gap+margin] if raw_gap is not None else None
        lower, source = 0., "no_exterior_coverage"
        if q < indexed_count and observed is not None:
            lower, source = observed[0], "inside_counted_subspace"
        elif q in counted_exteriors:
            lower = max(0., counted_exteriors[q]-inside-radius-rounding)
            source = "counted_interval_exterior"
        if complement_lower_estimate is not None and outside is not None:
            challenged = max(0., min(outside, complement_lower_estimate)-inside-margin)
            if challenged > lower:
                lower, source = challenged, ("complement_covers_returned_exterior" if
                    complement_lower_estimate >= outside else "complement_limits_gap")
        if observed is not None:
            # A conflict is evidence of incompatible inputs, never a negative
            # width interval or a silently clipped positive result.
            if lower > observed[1]:
                raise ValueError("Exterior evidence conflicts with the returned spectrum.")
        rows.append({"q": q, "returned_splitting": splitting, "returned_exterior_gap": raw_gap,
            "splitting_interval_estimate": [0., 0.] if q == 1 else
                [max(0., splitting-margin), splitting+margin],
            "returned_gap_interval_estimate": observed,
            "gap_interval_estimate": [lower, observed[1]] if observed is not None else None,
            "gap_lower_estimate": lower,
            "gap_lower_evidence": source, "collective_residual_radius_estimate": radius,
            "subtraction_roundoff_allowance": rounding,
            "exterior_level_returned": outside is not None})
    return rows


def gap_report(summary):
    """Assess an already validated D summary without rerunning numerical work.

    Public archive readers own byte and frame validation. Old evidence retains
    its original scope; reading it here cannot acquire a complementary bound.
    """
    quality = summary["quality"]
    report = {"status": "unavailable", "prefixes": [], "selected_manifold_count": None,
        "bulk_gap": None, "floating_point_certified": False,
        "meaning": "finite-size estimates conditional on retained subspace and coverage evidence; no thermodynamic extrapolation"}
    if quality["status"] != "passed_returned_pair_checks":
        return report
    assessment = summary["window"].get("search_assessment", {})
    complement = assessment.get("complement_search")
    lower = None
    if (complement and complement.get("method") == POLYNOMIAL_METHOD and
            complement["status"] == "checked_no_missing_state_observed"):
        lower = max(r["lower_estimate"]-r["uncertainty_margin"] for r in complement["history"]
                    if r["constraint_overlap"] <= complement["parameters"]["tolerance"])
    counts = quality.get("interval_count_evidence", {})
    checked = {r["count"] for r in counts.get("frame_checks", [])
               if r["status"] == "counted_subspace_numerically_checked"}
    counted_exteriors = {r["count"]: float(Fraction(*r["outside_lower_bound"]["rational"]))
                         for r in counts.get("intervals", []) if r["count"] in checked}
    conversion = summary["costs"]["operator"]["conversion_operator_norm_error_estimate"]
    complete_sector = quality.get('complete_selected_sector') is not None
    if complete_sector and (summary.get('method') != 'scipy.linalg.eigh_complete_sector' or
                            len(summary['energies']) != summary['dimension'] or
                            not summary.get('basis', {}).get('sector')):
        raise ValueError('A complete sector spectrum lost its physical restriction.')
    rows = gap_intervals(summary["energies"], quality["residuals"], conversion=conversion,
        orthogonality=quality["orthonormality_frobenius_error"],
        complement_lower_estimate=lower, indexed_count=len(summary['energies']) if complete_sector else max(checked, default=0),
        counted_exteriors=counted_exteriors)
    prefixes = quality.get("stability", {}).get("observed_prefixes", [])
    empirical = {r["q"] for r in prefixes if r.get("evidence", {}).get("empirical_candidate", False)}
    spectral = {r["q"] for r in prefixes if r.get("evidence", {}).get("spectral_candidate",
                                                 r.get("evidence", {}).get("empirical_candidate", False))}
    for row in rows:
        supported = complete_sector or not counts.get("frame_conflict", False) and (
            row["q"] <= max(checked, default=0) or row["q"] in spectral)
        row["spectral_prefix_supported"] = supported
        # A complete counted band also identifies its interior ordered
        # energies. It does not give every smaller eigenvector subspace the
        # band's leakage accuracy: small internal gaps can amplify rotations.
        row["subspace_supported"] = bool(not counts.get("frame_conflict", False) and
                                         (row["q"] in checked or row["q"] in empirical))
        if complete_sector:
            q = row['q']
            gap = row['gap_lower_estimate']
            root = math.sqrt(1-quality['orthonormality_frobenius_error'])
            leakage = (math.hypot(*(r+conversion for r in quality['residuals'][:q]))/(root*gap)
                       if gap > 0 else 0. if q == len(rows) else None)
            row['subspace_leakage_estimate'] = leakage
            row['subspace_supported'] = leakage is not None and leakage <= summary['window']['subspace_tolerance']
        row["subspace_evidence"] = ("unresolved" if not row["subspace_supported"] else
            'complete_selected_sector_and_gap' if complete_sector else
            "counted_subspace_numerically_checked" if row["q"] in checked else "empirical_stability")
        row["conditional_gap_interval_estimate"] = row["gap_interval_estimate"]
        row["conditional_gap_lower_estimate"] = row["gap_lower_estimate"]
        if not supported:
            row["gap_interval_estimate"] = None
            row["gap_lower_estimate"] = None
        interval = row["gap_interval_estimate"]
        row["gap_status"] = ("subspace_unresolved" if not supported else
            "lower_estimate_only" if not row["exterior_level_returned"] and row["gap_lower_estimate"] > 0 else
            "missing_exterior_level" if not row["exterior_level_returned"] else
            "positive_lower_estimate" if interval[0] > 0 else "exterior_coverage_or_resolution_unresolved")
    report.update(status="assessed", prefixes=rows, complement_lower_estimate=lower,
                  window_search_status=assessment.get("status", "unavailable"))
    if summary.get('basis', {}).get('sector'):
        report['sector'] = deepcopy(summary['basis']['sector'])
        report['meaning'] = 'finite spectrum inside the explicitly selected invariant sector; other sectors remain unsolved'
    return report


def subspace_leakage_estimate(residuals, *, conversion, orthogonality, gap):
    """Floating residual/separation estimate; the caller owns gap coverage."""
    if gap is None or gap <= 0 or not 0 <= orthogonality < 1:
        return None
    if not all(math.isfinite(v) and v >= 0 for v in [gap, conversion, orthogonality, *residuals]):
        return None
    root = math.sqrt(1-orthogonality)
    residual = math.hypot(*(r+conversion*math.sqrt(1+orthogonality) for r in residuals))
    if root*gap == 0:
        return None
    estimate = residual/(root*gap)
    return estimate if math.isfinite(estimate) else None


def prefix_precision_checks(summary, *, subspace_tolerance):
    """Estimate each span's leakage using its independently supported gap.

    In the exterior eigenbasis, (lambda_j-theta_i) <u_j,v_i> = <u_j,r_i>.
    Thus the Frobenius leakage is bounded by the residual Frobenius norm
    divided by an exterior separation. Replacing V by an orthonormal basis
    of its span adds 1/sqrt(1-||V*V-I||). This numerical estimate remains
    conditional on the coverage and floating-point gap evidence. It supplies
    neither an independent count nor an implementation-wide miss probability.
    """
    if type(subspace_tolerance) not in (int, float) or not math.isfinite(subspace_tolerance) or subspace_tolerance <= 0:
        raise ValueError("A positive subspace tolerance is required.")
    quality = summary["quality"]
    result = {"method": "covered_gap_residual_estimate", "subspace_tolerance": subspace_tolerance,
              "checks": [], "meaning": "floating subspace estimate conditional on retained coverage evidence"}
    if quality["status"] != "passed_returned_pair_checks":
        return result
    counts = {r["count"]: r for r in quality.get("interval_count_evidence", {}).get("frame_checks", [])}
    conversion = summary["costs"]["operator"]["conversion_operator_norm_error_estimate"]
    defect = quality["orthonormality_frobenius_error"]
    root = math.sqrt(1-defect) if 0 <= defect < 1 else 0.
    for gap in gap_report(summary)["prefixes"]:
        q = gap["q"]
        row = {"q": q, "status": "unresolved", "leakage_frobenius_estimate": None,
               "exterior_separation_lower_estimate": gap["conditional_gap_lower_estimate"],
               "evidence": "covered_gap_and_collective_residual"}
        counted = counts.get(q, {})
        if counted.get("status") == "counted_subspace_numerically_checked":
            row.update(status="passed", leakage_frobenius_estimate=counted["leakage_frobenius_estimate"],
                exterior_separation_lower_estimate=counted["exterior_separation_lower_estimate"],
                evidence="independent_interval_count_and_residual")
        elif root and row["exterior_separation_lower_estimate"] > 0:
            leakage = subspace_leakage_estimate(quality['residuals'][:q], conversion=conversion,
                orthogonality=defect, gap=row['exterior_separation_lower_estimate'])
            row["leakage_frobenius_estimate"] = leakage
            if leakage is not None and leakage <= subspace_tolerance:
                row["status"] = "passed"
        result["checks"].append(row)
    return result


def interval_change(before, after):
    """Compare two uncertainty intervals at already justified comparable sizes.

    This labels only the sampled difference. An overlapping interval does not
    establish a plateau; a falling gap does not establish a gapless limit.
    """
    if before is None or after is None:
        return {"status": "unavailable", "difference_interval": None}
    for row in (before, after):
        if (len(row) != 2 or any(type(v) not in (float, int) or not math.isfinite(v) for v in row)
                or row[0] > row[1]):
            raise ValueError("Expected finite ordered uncertainty intervals.")
    difference = [after[0]-before[1], after[1]-before[0]]
    if not all(math.isfinite(x) for x in difference):
        raise ValueError("Nonfinite interval difference.")
    return {"status": "resolved_decrease" if difference[1] < 0 else
                      "resolved_increase" if difference[0] > 0 else "unresolved_change",
            "difference_interval": difference}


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
        if (observation["constraint_overlap"] < 0 or
                status != "complement_search_unresolved" and termination != "retained_probe_reassessment"):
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
            elif (lower - margin > p["boundary_energy"] and
                  status != "additional_low_direction_observed"):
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
    """Use the same fixed-operator norm event at another retained threshold.

    The event holds for all degrees and thresholds simultaneously. This is
    scalar reuse of one probe, never an independent-start credit or new draw.
    Keep the entire retained history: a later degree can improve the lower
    estimate even though roundoff eventually weakens it. An observed low
    direction takes precedence over positive estimates at other degrees.
    Numerical failures cannot supply a positive reassessment.
    """
    if evidence["termination"] in {"numerical_failure", "workspace_unavailable"}:
        return None
    parameters = {**evidence["parameters"], "boundary_energy": boundary_energy,
                  "boundary_residual": boundary_residual}
    result = polynomial_evidence(parameters, evidence["observations"],
                                 "retained_probe_reassessment")
    return result if result["status"] != "complement_search_unresolved" else None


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
           at_allocation_limit=False, counted_minimum_count=1, reassess_boundaries=False):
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
    if reassess_boundaries:
        result["complement_prefix_rule"] = COMPLEMENT_PREFIX_RULE
    if at_allocation_limit:
        result["at_allocation_limit"] = True
    if quality["status"] != "passed_returned_pair_checks":
        return result
    if quality.get("interval_count_evidence", {}).get("frame_conflict", False):
        result["reason"] = "independent_interval_count_conflict"
        return result
    if quality.get("stability", {}).get("counted_interval_stop_rule") == "count_and_independent_start":
        goal = next((r for r in quality.get("interval_count_evidence", {}).get("frame_checks", [])
                     if r["count"]+exterior_levels <= len(energies)), None)
        if goal is not None and goal["status"] != "counted_subspace_numerically_checked":
            # Repeatedly finding the same biased frame cannot override its
            # declared counted-subspace accuracy requirement.
            result["reason"] = "counted_subspace_precision_unresolved"
            return result
    original_count = expanded.get("reference_count", 0) if expanded else 0
    result["reference_count"] = original_count or None
    if align_clusters and len(energies) >= minimum_count:
        counts = quality.get("interval_count_evidence", {})
        stable = {r["q"] for r in quality.get("stability", {}).get("observed_prefixes", [])
                  if r["evidence"]["empirical_candidate"]}
        counted = [r["count"] for r in counts.get("frame_checks", [])
                   if r["status"] == "counted_subspace_numerically_checked" and
                   r["count"] >= counted_minimum_count and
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
    if reassess_boundaries and complement is not None and complement.get("method") == POLYNOMIAL_METHOD:
        # A fixed full-frame complement may support a larger retained
        # boundary. Its threshold must be explicitly reassessed and bound;
        # expansion, independent starts and exteriors are checked below for
        # that larger prefix too. No gap-ratio or manifold choice enters.
        q = next((r["q"] for r in cuts if r["q"] >= q and r["resolved_in_returned_frame"] and
                  r["q"]+exterior_levels <= len(energies) and
                  energies[r["q"]-1] == complement["boundary_energy"] and
                  quality["residuals"][r["q"]-1] == complement["boundary_residual"]), q)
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
    if assessment.get("complement_prefix_rule") not in {None, COMPLEMENT_PREFIX_RULE}:
        raise ValueError("Unknown retained complement-prefix policy.")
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
                p["dimension"] != summary["dimension"] or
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
                selected = complement["observations"]
                if not selected or selected != original["observations"][:len(selected)]:
                    continue
                full = reassess_polynomial(original, boundary_energy=p["boundary_energy"],
                                           boundary_residual=p["boundary_residual"])
                # Earlier archives retained the first deciding prefix. Bind
                # its actual evidence, not today's choice of a stronger bound;
                # a positive prefix must not hide contrary retained evidence.
                if full is not None and full["status"] == complement["status"]:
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
        at_allocation_limit=assessment.get("at_allocation_limit", False),
        counted_minimum_count=summary["window"].get("counted_minimum_count", 1),
        reassess_boundaries=assessment.get("complement_prefix_rule") == COMPLEMENT_PREFIX_RULE)
    if assessment != expected:
        raise ValueError("Window exploration evidence changed its retained decision.")


def complete_spectrum_prefixes(summary):
    """Derive finite spectral intervals, without allocating probes or assessing states.

    This also reads retained complete dense spectra predating gap_assessment.
    Coverage and error estimates come from the bound numerical summary; an
    absent state-precision policy is never supplied retrospectively.
    """
    e, quality = summary["energies"], summary["quality"]
    radius = quality["ordered_energy_error_estimate"]
    if (not e or not all(type(x) in (int, float) and math.isfinite(x) for x in e) or
            any(b < a for a, b in zip(e, e[1:])) or
            type(radius) not in (int, float) or not math.isfinite(radius) or radius < 0 or
            quality["status"] != "passed_finite_matrix_checks" or
            quality["coverage"] != "complete_unreduced_finite_product_space" or
            len(e) != summary["dimension"]):
        raise ValueError("First-round screening requires qualified complete-spectrum diagnostics.")
    from autotqft.realization.dense_reference import spectral_prefixes
    result = spectral_prefixes(summary)
    for row in result["prefixes"]:
        gap, q = row["exterior_gap_minus_error"], row["q"]
        rounding = 16*math.ulp(max(abs(e[0]), abs(e[q-1]), abs(e[q]) if q < len(e) else 0.))
        interval = ([max(0., gap-rounding), row["exterior_gap"]+2*radius+rounding]
                    if gap is not None else None)
        row["gap_assessment"] = {
            "q": q, "spectral_prefix_supported": True, "subspace_supported": False,
            "splitting_interval_estimate": ([0., 0.] if q == 1 else
                [max(0., e[q-1]-e[0]-2*radius-rounding), e[q-1]-e[0]+2*radius+rounding]),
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
    return result


def screen(summary, policy, *, allow_empirical=False):
    """Deterministic allocation, with every prefix and its reason retained."""
    ratio_limit = policy["multiplet_ratio_max"]
    if type(ratio_limit) not in (int, float) or not math.isfinite(ratio_limit) or not 0 < ratio_limit < 1:
        raise ValueError("A finite allocation ratio strictly between zero and one is required.")
    e = summary["energies"]
    quality = summary["quality"]
    from autotqft.realization.low_energy_run import ARCHIVED_METHODS
    if summary.get("method") in ARCHIVED_METHODS:
        from autotqft.realization.low_energy import empirical_prefixes
        passed = quality["status"] == "passed_returned_pair_checks"
        if quality["coverage"] != "unresolved" or quality["ordered_energy_error_estimate"] is not None:
            raise ValueError("Matrix-free observations cannot claim indexed coverage.")
        rows = empirical_prefixes(summary, ratio_limit=ratio_limit) if passed else []
        gaps = gap_report(summary)
        complete_sector = summary.get('method') == 'scipy.linalg.eigh_complete_sector'
        if complete_sector:
            rows = [{'q': g['q'], 'returned_splitting': g['returned_splitting'],
                     'returned_exterior_gap': g['returned_exterior_gap'],
                     'diagnostic_candidate': g['subspace_supported'] and g['exterior_level_returned'],
                     'empirical_eligible': False, 'sector_subspace_supported': g['subspace_supported']}
                    for g in gaps['prefixes']]
        by_q = {row["q"]: row for row in gaps["prefixes"]}
        stable = any(row["empirical_eligible"] for row in rows)
        for row in rows:
            row.update(splitting=row["returned_splitting"], exterior_gap=row["returned_exterior_gap"],
                       probe_allocation=bool(row.get('sector_subspace_supported') or allow_empirical and row["empirical_eligible"]),
                       gap_assessment=by_q[row["q"]])
        return {"status": ('complete_selected_sector' if complete_sector else "partial_spectrum") if passed else "failed_returned_pair_checks",
                "policy": deepcopy(policy), "prefixes": rows,
                "candidate_q": [row["q"] for row in rows if row["diagnostic_candidate"]],
                "stable_subspace_q": [row["q"] for row in rows
                                      if row.get("evidence", {}).get("subspace_status") == "empirically_stable"],
                "coverage": "unresolved", "states_qualified": passed, "lowest_indices_checked": False,
                **({'sector': deepcopy(summary['basis']['sector']),
                    'coverage_scope': 'explicit_selected_sector',
                    'sector_lowest_indices_checked': complete_sector} if summary.get('basis', {}).get('sector') else {}),
                "interval_count_evidence": quality.get("interval_count_evidence"),
                "gap_assessment": {k: v for k, v in gaps.items() if k != "prefixes"},
                "prefix_basis": 'complete_selected_sector' if complete_sector else
                    "empirical_block_stability_only" if stable else "returned_eigenpairs_only",
                "window": summary["window"], "ground_state_degeneracy": None,
                "scope": "returned-frame diagnostics and separately scoped finite counts/gap estimates; no whole-window coverage or GSD selection"}
    rows = complete_spectrum_prefixes(summary)["prefixes"]
    radius = quality["ordered_energy_error_estimate"]
    # An explicit retained policy opts into state precision assessment. Older
    # catalogues keep their original unassessed semantics when reopened.
    if "subspace_tolerance" in policy:
        tolerance = policy["subspace_tolerance"]
        residuals = quality.get("residuals")
        conversion = quality.get("coefficient_conversion_frobenius_error_estimate")
        orthogonality = quality.get("orthonormality_frobenius_error")
        if (type(tolerance) not in (int, float) or not math.isfinite(tolerance) or tolerance <= 0 or
                not isinstance(residuals, list) or len(residuals) != len(e) or
                not all(type(v) in (int, float) and math.isfinite(v) and v >= 0
                        for v in [conversion, orthogonality, *residuals]) or orthogonality >= 1):
            raise ValueError("Complete-prefix precision requires finite residual, conversion and orthogonality evidence and a positive tolerance.")
    for row in rows:
        # Keep the original serialized row order for existing screen consumers.
        assessment = row.pop("gap_assessment")
        gap = row["exterior_gap_minus_error"]
        ratio = row["splitting_plus_error"]/gap if gap is not None and gap > 0 else None
        eligible = ratio is not None and (row["q"] == 1 or ratio <= ratio_limit)
        row.update(probe_allocation=eligible, splitting_gap_ratio_with_error=ratio,
                   reason=("allocated_resolved_single_state" if row["q"] == 1 else "allocated_by_declared_ratio") if eligible else
                   "missing_exterior_level" if gap is None else
                   "exterior_gap_not_resolved" if gap <= 0 else "broad_prefix_under_declared_ratio")
        q = row["q"]
        row["gap_assessment"] = assessment
        interval = assessment["gap_interval_estimate"]
        if "subspace_tolerance" in policy:
            # A full-rank frame of dimension N already spans the whole finite
            # product space. There is no exterior into which it can leak.
            leakage = (0. if q == len(e) else subspace_leakage_estimate(residuals[:q], conversion=conversion,
                orthogonality=orthogonality, gap=interval[0]))
            supported = leakage is not None and leakage <= tolerance
            row["gap_assessment"].update(subspace_supported=supported,
                subspace_leakage_estimate=leakage, subspace_tolerance=tolerance,
                subspace_evidence="complete_finite_product_space" if q == len(e) else
                    "complete_finite_spectrum_and_residual_separation" if supported else "unresolved",
                scope="complete finite spectrum and residual/separation estimates; no certified rounding, GSD selection or bulk inference")
    return {"status": "computed", "policy": deepcopy(policy), "prefixes": rows,
            "coverage": quality["coverage"], "states_qualified": True, "lowest_indices_checked": True,
            "prefix_basis": "complete_finite_spectrum",
            "candidate_q": [row["q"] for row in rows if row["probe_allocation"]],
            "ground_cluster_at_diagnostic_resolution": sum(value-e[0] <= 2*radius for value in e),
            "ground_state_degeneracy": None,
            "scope": "finite spectral candidates; floating-point error estimates, no topological or thermodynamic decision"}
