module SpectrumMetrics

export analyze_spectrum, conservative_bounds, coverage_receipt, residual_role_summary

"""Build a decomposed, replayable coverage receipt for one spectrum."""
function coverage_receipt(;
    enumerated_sectors,
    expected_sectors,
    global_guard_passed::Bool,
    requested_state_count::Integer,
    available_state_count::Integer,
    converged_state_count::Integer,
    q::Integer,
    coverage_role::Symbol = :isolation,
)
    q >= 1 || throw(ArgumentError("q must be positive"))
    requested_state_count >= 0 || throw(ArgumentError("requested_state_count must be nonnegative"))
    available_state_count >= 0 || throw(ArgumentError("available_state_count must be nonnegative"))
    0 <= converged_state_count <= available_state_count ||
        throw(ArgumentError("converged_state_count must lie between zero and available_state_count"))
    coverage_role in (:ground_group, :isolation, :descriptive_tail) ||
        throw(ArgumentError("unsupported coverage role: $coverage_role"))

    enumerated = sort!(unique!(collect(enumerated_sectors)); by = string)
    expected = sort!(unique!(collect(expected_sectors)); by = string)
    missing = [sector for sector in expected if !(sector in enumerated)]
    sector_enumeration_complete = isempty(missing)
    first_excluded_required = coverage_role != :ground_group
    first_excluded_present = available_state_count >= q + 1
    first_excluded_converged = converged_state_count >= q + 1
    requested_count_satisfied = available_state_count >= requested_state_count
    ground_group_converged = converged_state_count >= q
    complete = sector_enumeration_complete && global_guard_passed &&
               requested_count_satisfied && ground_group_converged &&
               (!first_excluded_required || (first_excluded_present && first_excluded_converged))

    return (
        role = coverage_role,
        enumerated_sectors = enumerated,
        expected_sectors = expected,
        missing_sectors = missing,
        sector_enumeration_complete = sector_enumeration_complete,
        global_guard_passed = global_guard_passed,
        requested_state_count = Int(requested_state_count),
        available_state_count = Int(available_state_count),
        requested_count_satisfied = requested_count_satisfied,
        ground_group_converged = ground_group_converged,
        first_excluded_required = first_excluded_required,
        first_excluded_present = first_excluded_present,
        first_excluded_converged = first_excluded_converged,
        complete = complete,
    )
end

"""Conservative interval bounds obtained by treating residuals as energy error radii."""
function conservative_bounds(energies::AbstractVector, residuals::AbstractVector, q::Integer)
    length(energies) == length(residuals) || throw(DimensionMismatch("energies and residuals differ in length"))
    1 <= q <= length(energies) || throw(ArgumentError("q is outside the available spectrum"))
    e = Float64.(energies)
    r = Float64.(residuals)
    all(isfinite, e) || throw(ArgumentError("energies must be finite"))
    all(x -> isfinite(x) && x >= 0, r) || throw(ArgumentError("residuals must be finite and nonnegative"))
    issorted(e) || throw(ArgumentError("energies must be sorted in nondecreasing order"))

    ground_lower = minimum(e[1:q] .- r[1:q])
    ground_upper = maximum(e[1:q] .+ r[1:q])
    delta = maximum(e[1:q]) - minimum(e[1:q])
    delta_upper = ground_upper - ground_lower

    if length(e) > q
        gap = e[q + 1] - maximum(e[1:q])
        gap_lower = (e[q + 1] - r[q + 1]) - ground_upper
    else
        gap = nothing
        gap_lower = nothing
    end

    ratio = q == 1 || gap === nothing || gap <= 0 ? nothing : delta / gap
    ratio_upper = q == 1 || gap_lower === nothing || gap_lower <= 0 ? nothing : delta_upper / gap_lower
    return (
        splitting = delta,
        gap = gap,
        ratio = ratio,
        ground_energy_interval = (lower = ground_lower, upper = ground_upper),
        delta_upper = delta_upper,
        gap_lower = gap_lower,
        ratio_upper = ratio_upper,
    )
end

function _relative(value, scale)
    value === nothing && return nothing
    scale === nothing && return nothing
    scale > 0 || return nothing
    return value / scale
end

"""Separate solver residuals by scientific role; the full maximum remains descriptive."""
function residual_role_summary(
    residuals::AbstractVector,
    q::Integer;
    splitting = nothing,
    gap = nothing,
)
    1 <= q <= length(residuals) || throw(ArgumentError("q is outside the residual vector"))
    r = Float64.(residuals)
    all(x -> isfinite(x) && x >= 0, r) || throw(ArgumentError("residuals must be finite and nonnegative"))
    ground_max = maximum(r[1:q])
    first_excluded = length(r) >= q + 1 ? r[q + 1] : nothing
    tail_max = length(r) >= q + 2 ? maximum(r[(q + 2):end]) : nothing
    full_max = maximum(r)
    by_role = (
        ground_group = ground_max,
        first_excluded = first_excluded,
        auxiliary_tail = tail_max,
    )
    relative_to_splitting = (
        ground_group = _relative(ground_max, splitting),
        first_excluded = _relative(first_excluded, splitting),
        auxiliary_tail = _relative(tail_max, splitting),
    )
    relative_to_gap = (
        ground_group = _relative(ground_max, gap),
        first_excluded = _relative(first_excluded, gap),
        auxiliary_tail = _relative(tail_max, gap),
    )
    return (
        by_role = by_role,
        relative_to_splitting = relative_to_splitting,
        relative_to_gap = relative_to_gap,
        full_maximum_descriptive = full_max,
    )
end

"""Analyze one ordered spectrum without collapsing q=1 into a multiplet-ratio test."""
function analyze_spectrum(
    energies::AbstractVector,
    residuals::AbstractVector;
    q::Integer,
    enumerated_sectors = String[],
    expected_sectors = String[],
    global_guard_passed::Bool = true,
    requested_state_count::Integer = length(energies),
    converged_state_count::Integer = length(energies),
    coverage_role::Symbol = :isolation,
)
    bounds = conservative_bounds(energies, residuals, q)
    coverage = coverage_receipt(
        ; enumerated_sectors,
        expected_sectors,
        global_guard_passed,
        requested_state_count,
        available_state_count = length(energies),
        converged_state_count,
        q,
        coverage_role,
    )
    residuals_by_role = residual_role_summary(
        residuals,
        q;
        splitting = bounds.splitting,
        gap = bounds.gap,
    )

    ratio_criterion = if q == 1
        (applicable = false, status = :not_applicable, value = nothing,
         upper_bound = nothing, reason = :unique_ground_state)
    elseif bounds.ratio_upper === nothing
        (applicable = true, status = :indeterminate, value = bounds.ratio,
         upper_bound = nothing, reason = :nonpositive_conservative_gap)
    else
        (applicable = true, status = :measured, value = bounds.ratio,
         upper_bound = bounds.ratio_upper, reason = nothing)
    end

    unique_ground_state_isolation = if q == 1
        conservatively_isolated = bounds.gap_lower !== nothing && bounds.gap_lower > 0
        (
            applicable = true,
            status = coverage.complete && conservatively_isolated ? :pass : :fail,
            gap = bounds.gap,
            gap_lower = bounds.gap_lower,
            coverage_complete = coverage.complete,
        )
    else
        (applicable = false, status = :not_applicable, gap = nothing,
         gap_lower = nothing, coverage_complete = coverage.complete)
    end

    return (
        q = Int(q),
        bounds = bounds,
        residuals = residuals_by_role,
        coverage = coverage,
        ratio_criterion = ratio_criterion,
        unique_ground_state_isolation = unique_ground_state_isolation,
    )
end

end # module
