module SpectrumSeries

export COMMENSURABILITY_VARIABLES, SpectrumSizePoint, ShapeSelectionPolicy,
       SectorCorrespondenceBinding, select_shape_series, analyze_commensurability,
       analyze_dimension_consistency, analyze_sector_consistency,
       build_spectrum_series, build_candidate_spectrum_series

const COMMENSURABILITY_VARIABLES = (
    :L1_mod_p,
    :L2_mod_p,
    :N_particles_mod_p,
    :gcd_L1_L2,
)

"""One per-size binding between geometry, artifact identities, and SpectrumMetrics output."""
struct SpectrumSizePoint
    size_id::String
    lattice_size::Tuple{Int,Int}
    particle_count::Int
    site_count::Int
    shortest_noncontractible_cycle::Float64
    aspect_ratio::Float64
    shape_family::String
    spectrum_state_count::Int
    sector_signature::Vector{String}
    spectrum_artifact_id::String
    ground_space_artifact_id::String
    symmetry_fingerprint_artifact_id::String
    spectrum_result::Any

    function SpectrumSizePoint(
        size_id::AbstractString,
        lattice_size::Tuple{<:Integer,<:Integer},
        spectrum_result;
        particle_count::Integer,
        site_count::Integer = lattice_size[1] * lattice_size[2],
        shortest_noncontractible_cycle::Real,
        aspect_ratio::Real = max(lattice_size...) / min(lattice_size...),
        shape_family::AbstractString,
        spectrum_state_count::Integer,
        sector_signature = String[],
        spectrum_artifact_id::AbstractString,
        ground_space_artifact_id::AbstractString,
        symmetry_fingerprint_artifact_id::AbstractString,
    )
        isempty(size_id) && throw(ArgumentError("size_id must be nonempty"))
        all(>(0), lattice_size) || throw(ArgumentError("lattice dimensions must be positive"))
        particle_count >= 0 || throw(ArgumentError("particle_count must be nonnegative"))
        site_count >= 1 || throw(ArgumentError("site_count must be positive"))
        isfinite(shortest_noncontractible_cycle) && shortest_noncontractible_cycle > 0 ||
            throw(ArgumentError("shortest_noncontractible_cycle must be finite and positive"))
        isfinite(aspect_ratio) && aspect_ratio > 0 || throw(ArgumentError("aspect_ratio must be finite and positive"))
        isempty(shape_family) && throw(ArgumentError("shape_family must be nonempty"))
        all(identifier -> !isempty(identifier),
            (spectrum_artifact_id, ground_space_artifact_id, symmetry_fingerprint_artifact_id)) ||
            throw(ArgumentError("all per-size artifact bindings must be nonempty"))
        hasproperty(spectrum_result, :q) && hasproperty(spectrum_result, :bounds) &&
            hasproperty(spectrum_result, :coverage) ||
            throw(ArgumentError("spectrum_result must expose q, bounds, and coverage"))
        q = spectrum_result.q
        q isa Integer && q >= 1 || throw(ArgumentError("spectrum_result.q must be a positive integer"))
        spectrum_state_count >= q || throw(ArgumentError("spectrum_state_count cannot be smaller than q"))
        required_bounds = (:splitting, :gap, :ratio, :delta_upper, :gap_lower, :ratio_upper)
        all(field -> hasproperty(spectrum_result.bounds, field), required_bounds) ||
            throw(ArgumentError("spectrum_result.bounds is incomplete"))
        hasproperty(spectrum_result.coverage, :complete) ||
            throw(ArgumentError("spectrum_result.coverage must expose complete"))
        signatures = sort!(unique!(String.(collect(sector_signature))))
        new(
            String(size_id),
            (Int(lattice_size[1]), Int(lattice_size[2])),
            Int(particle_count),
            Int(site_count),
            Float64(shortest_noncontractible_cycle),
            Float64(aspect_ratio),
            String(shape_family),
            Int(spectrum_state_count),
            signatures,
            String(spectrum_artifact_id),
            String(ground_space_artifact_id),
            String(symmetry_fingerprint_artifact_id),
            spectrum_result,
        )
    end
end

struct ShapeSelectionPolicy
    shape_family::String
    maximum_aspect_ratio::Float64
    minimum_shortest_cycle::Float64
    minimum_point_count::Int
    require_strict_cycle_growth::Bool

    function ShapeSelectionPolicy(
        shape_family::AbstractString;
        maximum_aspect_ratio::Real,
        minimum_shortest_cycle::Real = 0.0,
        minimum_point_count::Integer = 2,
        require_strict_cycle_growth::Bool = true,
    )
        isempty(shape_family) && throw(ArgumentError("shape_family must be explicit"))
        isfinite(maximum_aspect_ratio) && maximum_aspect_ratio > 0 ||
            throw(ArgumentError("maximum_aspect_ratio must be finite and positive"))
        isfinite(minimum_shortest_cycle) && minimum_shortest_cycle >= 0 ||
            throw(ArgumentError("minimum_shortest_cycle must be finite and nonnegative"))
        minimum_point_count >= 1 || throw(ArgumentError("minimum_point_count must be positive"))
        new(
            String(shape_family), Float64(maximum_aspect_ratio),
            Float64(minimum_shortest_cycle), Int(minimum_point_count),
            require_strict_cycle_growth,
        )
    end
end

const ALLOWED_SECTOR_TRANSFORMATIONS = (
    :reciprocal_basis,
    :point_group,
    :boundary_convention,
    :affine_momentum_shift,
    :commensurability_map,
)

struct SectorCorrespondenceBinding
    from_size_id::String
    to_size_id::String
    transformation_kind::Symbol
    residual::Union{Nothing,Float64}
    status::Symbol
    derivation::String

    function SectorCorrespondenceBinding(
        from_size_id::AbstractString,
        to_size_id::AbstractString;
        transformation_kind::Symbol,
        residual,
        status::Symbol,
        derivation::AbstractString,
    )
        (isempty(from_size_id) || isempty(to_size_id)) &&
            throw(ArgumentError("sector correspondence size identifiers must be nonempty"))
        from_size_id != to_size_id || throw(ArgumentError("sector correspondence must connect distinct sizes"))
        transformation_kind in ALLOWED_SECTOR_TRANSFORMATIONS ||
            throw(ArgumentError("sector transformation is not replayable/allowlisted"))
        status in (:pass, :ambiguous, :unresolved, :fail) ||
            throw(ArgumentError("unsupported sector correspondence status: $status"))
        value = residual === nothing ? nothing : Float64(residual)
        value === nothing || (isfinite(value) && value >= 0) ||
            throw(ArgumentError("sector correspondence residual must be finite and nonnegative"))
        status == :pass && value === nothing &&
            throw(ArgumentError("a passing sector correspondence requires a residual"))
        isempty(derivation) && throw(ArgumentError("sector correspondence derivation must be recorded"))
        new(String(from_size_id), String(to_size_id), transformation_kind,
            value, status, String(derivation))
    end
end

_point_key(point::SpectrumSizePoint) =
    (point.shortest_noncontractible_cycle, point.lattice_size[1], point.lattice_size[2], point.size_id)

"""Select one explicit two-dimensional shape family and retain every rejection reason."""
function select_shape_series(points::AbstractVector{SpectrumSizePoint}, policy::ShapeSelectionPolicy)
    ids = [point.size_id for point in points]
    length(ids) == length(unique(ids)) || throw(ArgumentError("spectrum size identifiers must be unique"))
    ordered = sort!(collect(points); by = _point_key)
    selected = SpectrumSizePoint[]
    decisions = NamedTuple[]
    last_cycle = -Inf
    for point in ordered
        reasons = Symbol[]
        point.shape_family == policy.shape_family || push!(reasons, :shape_family_rejected)
        point.aspect_ratio <= policy.maximum_aspect_ratio || push!(reasons, :aspect_ratio_exceeded)
        point.shortest_noncontractible_cycle >= policy.minimum_shortest_cycle ||
            push!(reasons, :shortest_cycle_below_minimum)
        if isempty(reasons) && policy.require_strict_cycle_growth &&
           point.shortest_noncontractible_cycle <= last_cycle
            push!(reasons, :shortest_cycle_not_strictly_increasing)
        end
        accepted = isempty(reasons)
        if accepted
            push!(selected, point)
            last_cycle = point.shortest_noncontractible_cycle
        end
        push!(decisions, (
            size_id = point.size_id,
            accepted = accepted,
            reasons = reasons,
            shape_family = point.shape_family,
            aspect_ratio = point.aspect_ratio,
            shortest_noncontractible_cycle = point.shortest_noncontractible_cycle,
        ))
    end
    return (
        policy = (
            shape_family = policy.shape_family,
            maximum_aspect_ratio = policy.maximum_aspect_ratio,
            minimum_shortest_cycle = policy.minimum_shortest_cycle,
            minimum_point_count = policy.minimum_point_count,
            require_strict_cycle_growth = policy.require_strict_cycle_growth,
        ),
        geometry_metric = :shortest_noncontractible_cycle,
        selected = selected,
        selected_size_ids = [point.size_id for point in selected],
        shortest_cycle_sequence = [point.shortest_noncontractible_cycle for point in selected],
        decisions = decisions,
        satisfied = length(selected) >= policy.minimum_point_count,
    )
end

function _variable_value(point::SpectrumSizePoint, variable::Symbol, period::Int)
    variable == :L1_mod_p && return mod(point.lattice_size[1], period)
    variable == :L2_mod_p && return mod(point.lattice_size[2], period)
    variable == :N_particles_mod_p && return mod(point.particle_count, period)
    variable == :gcd_L1_L2 && return mod(gcd(point.lattice_size...), period)
    throw(ArgumentError("unsupported commensurability variable: $variable"))
end

function _commensurability_trial(points, period, variable)
    groups = Dict{Int,Vector{SpectrumSizePoint}}()
    for point in points
        value = _variable_value(point, variable, period)
        push!(get!(groups, value, SpectrumSizePoint[]), point)
    end
    group_records = NamedTuple[]
    supporting_ids = String[]
    unresolved_cases = NamedTuple[]
    for value in sort!(collect(keys(groups)))
        members = sort!(groups[value]; by = _point_key)
        dimensions = sort!(unique(Int(point.spectrum_result.q) for point in members))
        supported = length(members) >= 2 && length(dimensions) == 1
        supported && append!(supporting_ids, point.size_id for point in members)
        if !supported
            push!(unresolved_cases, (
                variable = variable,
                period = period,
                residue = value,
                size_ids = [point.size_id for point in members],
                dimensions = dimensions,
                reason = length(members) < 2 ? :singleton_residue_class : :mixed_dimensions,
            ))
        end
        push!(group_records, (
            residue = value,
            size_ids = [point.size_id for point in members],
            dimensions = dimensions,
            supported = supported,
        ))
    end
    supporting_ids = sort!(unique!(supporting_ids))
    full_explanation = length(supporting_ids) == length(points) && length(group_records) >= 2
    return (
        period = period,
        variable = variable,
        groups = group_records,
        support_count = length(supporting_ids),
        supporting_size_ids = supporting_ids,
        full_explanation = full_explanation,
        unresolved_cases = unresolved_cases,
    )
end

function _trial_key(trial)
    variable_order = something(findfirst(==(trial.variable), COMMENSURABILITY_VARIABLES), typemax(Int))
    return (-trial.support_count, !trial.full_explanation, trial.period, variable_order)
end

"""Test candidate periods against L1, L2, particle number, and gcd residue classes."""
function analyze_commensurability(
    points::AbstractVector{SpectrumSizePoint};
    candidate_periods,
    minimum_support_count::Integer = 4,
)
    minimum_support_count >= 2 || throw(ArgumentError("minimum_support_count must be at least two"))
    periods = sort!(unique!(Int.(collect(candidate_periods))))
    all(>=(2), periods) || throw(ArgumentError("candidate periods must be at least two"))
    isempty(periods) && throw(ArgumentError("at least one candidate period is required"))
    ordered = sort!(collect(points); by = _point_key)
    dimensions = sort!(unique(Int(point.spectrum_result.q) for point in ordered))
    trials = [_commensurability_trial(ordered, period, variable)
              for period in periods for variable in COMMENSURABILITY_VARIABLES]
    if isempty(ordered)
        return (
            status = :unresolved,
            tested_periods = periods,
            tested_variables = collect(COMMENSURABILITY_VARIABLES),
            selected_period = nothing,
            selected_variable = nothing,
            support_count = 0,
            supporting_size_ids = String[],
            competing_periods = Int[],
            unresolved_cases = NamedTuple[],
            trials = trials,
            derivation = "no shape-compatible size points were available",
        )
    end
    if length(dimensions) <= 1
        return (
            status = :not_applicable,
            tested_periods = periods,
            tested_variables = collect(COMMENSURABILITY_VARIABLES),
            selected_period = nothing,
            selected_variable = nothing,
            support_count = 0,
            supporting_size_ids = String[],
            competing_periods = Int[],
            unresolved_cases = NamedTuple[],
            trials = trials,
            derivation = "ground-group dimension is exact across selected sizes",
        )
    end
    period_best = NamedTuple[]
    for period in periods
        candidates = [trial for trial in trials if trial.period == period]
        sort!(candidates; by = _trial_key)
        push!(period_best, first(candidates))
    end
    sort!(period_best; by = _trial_key)
    selected = first(period_best)
    status = if selected.full_explanation && selected.support_count >= minimum_support_count
        :validated
    elseif selected.support_count >= 2
        :partial
    else
        :unresolved
    end
    competing_periods = sort!([
        trial.period for trial in period_best[2:end]
        if trial.support_count == selected.support_count &&
           trial.full_explanation == selected.full_explanation
    ])
    return (
        status = status,
        tested_periods = periods,
        tested_variables = collect(COMMENSURABILITY_VARIABLES),
        selected_period = status == :unresolved ? nothing : selected.period,
        selected_variable = status == :unresolved ? nothing : selected.variable,
        support_count = selected.support_count,
        supporting_size_ids = selected.supporting_size_ids,
        competing_periods = competing_periods,
        unresolved_cases = selected.unresolved_cases,
        trials = trials,
        derivation = "candidate periods were replayed against measured ground dimensions by residue class",
    )
end

"""Classify exact, commensurability-pattern, partial, or inconsistent dimensions."""
function analyze_dimension_consistency(points, commensurability)
    dimensions = sort!(unique(Int(point.spectrum_result.q) for point in points))
    counts = [(
        dimension = dimension,
        count = count(point -> point.spectrum_result.q == dimension, points),
        size_ids = sort!([point.size_id for point in points if point.spectrum_result.q == dimension]),
    ) for dimension in dimensions]
    if isempty(dimensions)
        return (status = :unresolved, candidate_dimensions = Int[], selected_dimension = nothing, counts = counts)
    elseif length(dimensions) == 1
        return (status = :exact_across_sizes, candidate_dimensions = dimensions,
                selected_dimension = only(dimensions), counts = counts)
    elseif commensurability.status == :validated
        return (status = :validated_commensurability_pattern, candidate_dimensions = dimensions,
                selected_dimension = nothing, counts = counts)
    end
    maximum_count = maximum(record.count for record in counts)
    leaders = [record.dimension for record in counts if record.count == maximum_count]
    status = maximum_count >= 2 ? :partially_consistent : :inconsistent
    return (
        status = status,
        candidate_dimensions = dimensions,
        selected_dimension = length(leaders) == 1 ? only(leaders) : nothing,
        counts = counts,
    )
end

function _expected_sector_edges(
    points;
    group_by_dimension,
    commensurability_period,
    commensurability_variable,
)
    commensurability_grouped = commensurability_period !== nothing ||
                               commensurability_variable !== nothing
    (commensurability_period === nothing) == (commensurability_variable === nothing) ||
        throw(ArgumentError("commensurability period and variable must be supplied together"))
    groups = if commensurability_grouped
        grouped = Dict{Int,Vector{SpectrumSizePoint}}()
        for point in points
            key = _variable_value(point, commensurability_variable, commensurability_period)
            push!(get!(grouped, key, SpectrumSizePoint[]), point)
        end
        [sort!(grouped[key]; by = _point_key) for key in sort!(collect(keys(grouped)))]
    elseif group_by_dimension
        [sort!([point for point in points if point.spectrum_result.q == dimension]; by = _point_key)
         for dimension in sort!(unique(Int(point.spectrum_result.q) for point in points))]
    else
        [sort!(collect(points); by = _point_key)]
    end
    edges = Tuple{String,String}[]
    for group in groups
        append!(edges, [(group[index].size_id, group[index + 1].size_id)
                        for index in 1:max(0, length(group) - 1)])
    end
    return edges
end

"""Validate exactly the required adjacent links, within commensurability classes when needed."""
function analyze_sector_consistency(
    points,
    bindings::AbstractVector{SectorCorrespondenceBinding};
    residual_tolerance::Real,
    group_by_dimension::Bool = false,
    commensurability_period = nothing,
    commensurability_variable = nothing,
)
    residual_tolerance >= 0 || throw(ArgumentError("residual_tolerance must be nonnegative"))
    keys = [(binding.from_size_id, binding.to_size_id) for binding in bindings]
    length(keys) == length(unique(keys)) || throw(ArgumentError("sector correspondence bindings must be unique by edge"))
    expected_edges = _expected_sector_edges(
        points;
        group_by_dimension,
        commensurability_period,
        commensurability_variable,
    )
    edge_records = NamedTuple[]
    for edge in expected_edges
        matches = [binding for binding in bindings
                   if (binding.from_size_id, binding.to_size_id) == edge]
        if isempty(matches)
            push!(edge_records, (
                from_size_id = edge[1], to_size_id = edge[2], status = :unresolved,
                residual = nothing, transformation_kind = nothing,
                reason = :missing_correspondence,
            ))
            continue
        end
        binding = only(matches)
        status = if binding.status == :pass && binding.residual <= residual_tolerance
            :pass
        elseif binding.status == :pass
            :fail
        else
            binding.status
        end
        push!(edge_records, (
            from_size_id = binding.from_size_id,
            to_size_id = binding.to_size_id,
            status = status,
            residual = binding.residual,
            transformation_kind = binding.transformation_kind,
            reason = status == :fail && binding.status == :pass ? :residual_exceeded : nothing,
        ))
    end
    expected_set = Set(expected_edges)
    unused = sort!([(
        from_size_id = binding.from_size_id,
        to_size_id = binding.to_size_id,
    ) for binding in bindings if !((binding.from_size_id, binding.to_size_id) in expected_set)];
    by = record -> (record.from_size_id, record.to_size_id))
    statuses = [record.status for record in edge_records]
    status = if isempty(expected_edges)
        length(points) <= 1 ? :not_applicable : :unresolved
    elseif any(==(:fail), statuses)
        :fail
    elseif any(==(:unresolved), statuses)
        :unresolved
    elseif any(==(:ambiguous), statuses)
        :partial
    else
        :pass
    end
    residuals = [record.residual for record in edge_records if record.residual !== nothing]
    return (
        status = status,
        grouping = commensurability_period !== nothing ? :commensurability_class :
                   group_by_dimension ? :dimension : :shape_sequence,
        grouped_by_dimension = group_by_dimension && commensurability_period === nothing,
        grouped_by_commensurability = commensurability_period !== nothing,
        commensurability_period = commensurability_period,
        commensurability_variable = commensurability_variable,
        expected_edges = expected_edges,
        edges = edge_records,
        unused_bindings = unused,
        maximum_residual = isempty(residuals) ? nothing : maximum(residuals),
    )
end

function _resolve_finite_size_analyzer(analyzer)
    analyzer !== nothing && return analyzer
    parent = parentmodule(@__MODULE__)
    isdefined(parent, :FiniteSizeScaling) ||
        throw(ArgumentError("FiniteSizeScaling must be included before SpectrumSeries or passed as finite_size_analyzer"))
    module_ref = getfield(parent, :FiniteSizeScaling)
    isdefined(module_ref, :finite_size_analysis) ||
        throw(ArgumentError("FiniteSizeScaling.finite_size_analysis is unavailable"))
    return getfield(module_ref, :finite_size_analysis)
end

function _metric_value(point, metric)
    return getproperty(point.spectrum_result.bounds, metric)
end

function _finite_size_analyses(points; analyzer, models)
    metrics = (:splitting, :delta_upper, :gap, :gap_lower, :ratio, :ratio_upper)
    records = NamedTuple[]
    for metric in metrics
        usable = [point for point in points if begin
            value = _metric_value(point, metric)
            value !== nothing && isfinite(value)
        end]
        length(usable) >= 2 || continue
        coordinate = [1 / point.shortest_noncontractible_cycle for point in usable]
        values = [Float64(_metric_value(point, metric)) for point in usable]
        result = analyzer(coordinate, values; models = models)
        push!(records, (
            metric = metric,
            size_ids = [point.size_id for point in usable],
            scaling_coordinate = :inverse_shortest_noncontractible_cycle,
            analysis = result,
        ))
    end
    return records
end

function _per_size_record(point)
    bounds = point.spectrum_result.bounds
    coverage = point.spectrum_result.coverage
    return (
        size_id = point.size_id,
        lattice_size = point.lattice_size,
        particle_count = point.particle_count,
        site_count = point.site_count,
        shortest_noncontractible_cycle = point.shortest_noncontractible_cycle,
        aspect_ratio = point.aspect_ratio,
        shape_family = point.shape_family,
        candidate_dimension = Int(point.spectrum_result.q),
        spectrum_state_count = point.spectrum_state_count,
        splitting = bounds.splitting,
        gap = bounds.gap,
        ratio = bounds.ratio,
        delta_upper = bounds.delta_upper,
        gap_lower = bounds.gap_lower,
        ratio_upper = bounds.ratio_upper,
        coverage_complete = coverage.complete,
        first_excluded_present = hasproperty(coverage, :first_excluded_present) ?
                                 coverage.first_excluded_present : nothing,
        sector_signature = copy(point.sector_signature),
        spectrum_artifact_id = point.spectrum_artifact_id,
        ground_space_artifact_id = point.ground_space_artifact_id,
        symmetry_fingerprint_artifact_id = point.symmetry_fingerprint_artifact_id,
    )
end

"""Compose shape, commensurability, dimension, sector, and finite-size receipts."""
function build_spectrum_series(
    points::AbstractVector{SpectrumSizePoint};
    shape_policy::ShapeSelectionPolicy,
    candidate_periods,
    sector_correspondences::AbstractVector{SectorCorrespondenceBinding},
    minimum_commensurability_support::Integer = 4,
    sector_residual_tolerance::Real = 1e-8,
    scaling_models = (:constant, :linear, :quadratic),
    finite_size_analyzer = nothing,
    candidate_manifold_dimension = nothing,
)
    if candidate_manifold_dimension !== nothing
        candidate_manifold_dimension >= 2 || throw(ArgumentError("candidate dimension must be at least two"))
        all(point -> point.spectrum_result.q == candidate_manifold_dimension,points) ||
            throw(ArgumentError("candidate spectrum series cannot mix manifold dimensions"))
        all(point -> point.shape_family == shape_policy.shape_family,points) ||
            throw(ArgumentError("candidate spectrum series cannot mix shape families"))
    end
    shape = select_shape_series(points, shape_policy)
    selected = shape.selected
    commensurability = analyze_commensurability(
        selected;
        candidate_periods,
        minimum_support_count = minimum_commensurability_support,
    )
    dimension = analyze_dimension_consistency(selected, commensurability)
    patterned = dimension.status == :validated_commensurability_pattern
    sector = analyze_sector_consistency(
        selected,
        sector_correspondences;
        residual_tolerance = sector_residual_tolerance,
        group_by_dimension = patterned,
        commensurability_period = patterned ? commensurability.selected_period : nothing,
        commensurability_variable = patterned ? commensurability.selected_variable : nothing,
    )
    scaling = if length(selected) >= 2 && (candidate_manifold_dimension === nothing || sector.status == :pass)
        analyzer = _resolve_finite_size_analyzer(finite_size_analyzer)
        _finite_size_analyses(selected; analyzer, models = scaling_models)
    else
        NamedTuple[]
    end
    per_size = [_per_size_record(point) for point in selected]
    coverage_complete = !isempty(per_size) && all(record.coverage_complete for record in per_size)
    dimension_stable = dimension.status in (:exact_across_sizes, :validated_commensurability_pattern)
    outcome = if !shape.satisfied
        :unresolved
    elseif dimension.status == :inconsistent || sector.status == :fail
        :inconsistent
    elseif sector.status in (:unresolved, :not_applicable)
        :unresolved
    elseif dimension_stable && sector.status == :pass && coverage_complete
        :stable
    else
        :ambiguous
    end
    quantitative = any(record.analysis.quantitative_ready for record in scaling)
    evidence_grade = if outcome == :stable && length(selected) >= 4 && quantitative
        :strong
    elseif outcome == :stable && length(selected) >= 3
        :moderate
    elseif length(selected) >= 2
        :weak
    else
        :inconclusive
    end
    return (
        size_points = per_size,
        selected_size_ids = [point.size_id for point in selected],
        shape_selection = shape,
        commensurability = commensurability,
        dimension_consistency = dimension,
        sector_consistency = sector,
        finite_size_analyses = scaling,
        coverage_complete = coverage_complete,
        outcome = outcome,
        evidence_grade = evidence_grade,
    )
end

"""Build one independent same-dimension series per compatible geometry family."""
function build_candidate_spectrum_series(points::AbstractVector{SpectrumSizePoint};shape_policies,kwargs...)
    groups=Dict{Tuple{String,Int},Vector{SpectrumSizePoint}}()
    for point in points
        q=Int(point.spectrum_result.q)
        q>=2 || throw(ArgumentError("candidate series cannot include an exact one-state eigenspace"))
        push!(get!(groups,(point.shape_family,q),SpectrumSizePoint[]),point)
    end
    result=NamedTuple[]
    for (family,q) in sort!(collect(keys(groups)))
        haskey(shape_policies,family) || throw(ArgumentError("candidate shape family lacks a declared policy"))
        branch=groups[(family,q)]
        series=build_spectrum_series(branch;shape_policy=shape_policies[family],candidate_manifold_dimension=q,kwargs...)
        push!(result,(candidate_manifold_dimension=q,shape_family=family,
            candidate_ground_space_artifact_ids=[p.ground_space_artifact_id for p in series.size_points],
            series=series))
    end
    return result
end

end # module
