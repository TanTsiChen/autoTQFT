module MESMinimaClustering

using LinearAlgebra

export MESRestart, coordinate_distance, cluster_mes_minima

struct MESRestart
    restart_index::Int
    objective::Float64
    coordinates::Vector{Float64}
    converged::Bool
    payload_reference::String
    phase_fixed_coordinates::Union{Nothing,Vector{ComplexF64}}
    phase_fix_pivot_index::Union{Nothing,Int}
    phase_fix_rotation::Union{Nothing,ComplexF64}
    phase_fix_replay_residual::Union{Nothing,Float64}
    entropy::Union{Nothing,Float64}
    purity::Union{Nothing,Float64}
    local_curvature::Union{Nothing,Vector{Float64}}
    reproduction_error::Union{Nothing,Float64}

    function MESRestart(
        restart_index::Integer,
        objective::Real,
        coordinates;
        converged::Bool = true,
        payload_reference::AbstractString,
        phase_fixed_coordinates = nothing,
        entropy::Union{Nothing,Real} = nothing,
        purity::Union{Nothing,Real} = nothing,
        local_curvature = nothing,
        reproduction_error::Union{Nothing,Real} = nothing,
    )
        restart_index >= 0 || throw(ArgumentError("restart_index must be nonnegative"))
        isfinite(objective) || throw(ArgumentError("objective must be finite"))
        values = Float64.(coordinates)
        isempty(values) && throw(ArgumentError("coordinates must be nonempty"))
        all(isfinite, values) || throw(ArgumentError("coordinates must be finite"))
        isempty(payload_reference) && throw(ArgumentError("payload_reference must bind the external restart record"))
        phase_values = phase_fixed_coordinates === nothing ? nothing : ComplexF64.(phase_fixed_coordinates)
        phase_values === nothing || !isempty(phase_values) ||
            throw(ArgumentError("phase_fixed_coordinates must be nonempty when supplied"))
        phase_values === nothing ||
            (all(isfinite, real.(phase_values)) && all(isfinite, imag.(phase_values)) && norm(phase_values) > 0) ||
            throw(ArgumentError("phase_fixed_coordinates must be finite and nonzero"))
        phase_fix = if phase_values === nothing
            (coordinates = nothing, pivot_index = nothing, rotation = nothing, replay_residual = nothing)
        else
            pivot_tolerance = sqrt(eps(Float64)) * norm(phase_values)
            pivot_index = findfirst(value -> abs(value) > pivot_tolerance, phase_values)
            pivot_index === nothing && throw(ArgumentError("phase-fixed coordinates have no stable pivot"))
            rotation = conj(phase_values[pivot_index] / abs(phase_values[pivot_index]))
            fixed = phase_values .* rotation
            fixed[pivot_index] = ComplexF64(abs(phase_values[pivot_index]), 0.0)
            (
                coordinates = fixed,
                pivot_index = pivot_index,
                rotation = rotation,
                replay_residual = norm(phase_values .* rotation - fixed),
            )
        end
        entropy === nothing || (isfinite(entropy) && entropy >= 0) ||
            throw(ArgumentError("entropy must be finite and nonnegative when supplied"))
        purity === nothing || (isfinite(purity) && purity >= 0) ||
            throw(ArgumentError("purity must be finite and nonnegative when supplied"))
        curvature_values = local_curvature === nothing ? nothing : Float64.(local_curvature)
        curvature_values === nothing || !isempty(curvature_values) ||
            throw(ArgumentError("local_curvature must be nonempty when supplied"))
        curvature_values === nothing || all(isfinite, curvature_values) ||
            throw(ArgumentError("local_curvature must be finite"))
        reproduction_error === nothing || (isfinite(reproduction_error) && reproduction_error >= 0) ||
            throw(ArgumentError("reproduction_error must be finite and nonnegative when supplied"))
        new(
            Int(restart_index),
            Float64(objective),
            values,
            converged,
            String(payload_reference),
            phase_fix.coordinates,
            phase_fix.pivot_index,
            phase_fix.rotation,
            phase_fix.replay_residual,
            entropy === nothing ? nothing : Float64(entropy),
            purity === nothing ? nothing : Float64(purity),
            curvature_values,
            reproduction_error === nothing ? nothing : Float64(reproduction_error),
        )
    end
end

"""Euclidean distance with optional per-coordinate periods (`nothing` means nonperiodic)."""
function coordinate_distance(left, right; periods = fill(nothing, length(left)))
    length(left) == length(right) == length(periods) || throw(DimensionMismatch("coordinate dimensions differ"))
    squared = 0.0
    for index in eachindex(left)
        delta = abs(Float64(left[index]) - Float64(right[index]))
        period = periods[index]
        if period !== nothing
            isfinite(period) && period > 0 || throw(ArgumentError("coordinate periods must be positive"))
            delta = mod(delta, period)
            delta = min(delta, period - delta)
        end
        squared += delta^2
    end
    return sqrt(squared)
end

function _find(parent, index)
    while parent[index] != index
        parent[index] = parent[parent[index]]
        index = parent[index]
    end
    return index
end

function _union!(parent, left, right)
    left_root = _find(parent, left)
    right_root = _find(parent, right)
    left_root == right_root && return
    if left_root < right_root
        parent[right_root] = left_root
    else
        parent[left_root] = right_root
    end
end

const _FULL_FEATURE_SET = (
    :phase_fixed_coordinates,
    :entropy,
    :purity,
    :mutual_overlap,
    :local_curvature,
    :reproduction_error,
)

function _missing_features(record::MESRestart)
    missing = Symbol[]
    record.phase_fixed_coordinates === nothing && push!(missing, :phase_fixed_coordinates)
    record.entropy === nothing && push!(missing, :entropy)
    record.purity === nothing && push!(missing, :purity)
    record.phase_fixed_coordinates === nothing && push!(missing, :mutual_overlap)
    record.local_curvature === nothing && push!(missing, :local_curvature)
    record.reproduction_error === nothing && push!(missing, :reproduction_error)
    return missing
end

function _require_threshold(name, value; upper_bound = nothing)
    value === nothing && throw(ArgumentError("$name is required for full-feature MES clustering"))
    isfinite(value) && value >= 0 || throw(ArgumentError("$name must be finite and nonnegative"))
    upper_bound === nothing || value <= upper_bound ||
        throw(ArgumentError("$name must not exceed $upper_bound"))
    return Float64(value)
end

function _pair_features(left::MESRestart, right::MESRestart, thresholds)
    phase_dimension_match = length(left.phase_fixed_coordinates) == length(right.phase_fixed_coordinates)
    phase_coordinate_distance = phase_dimension_match ?
        norm(left.phase_fixed_coordinates - right.phase_fixed_coordinates) : nothing
    mutual_overlap = phase_dimension_match ?
        abs(dot(left.phase_fixed_coordinates, right.phase_fixed_coordinates)) /
        (norm(left.phase_fixed_coordinates) * norm(right.phase_fixed_coordinates)) : nothing
    curvature_dimension_match = length(left.local_curvature) == length(right.local_curvature)
    curvature_distance = curvature_dimension_match ?
        norm(left.local_curvature - right.local_curvature) : nothing
    entropy_difference = abs(left.entropy - right.entropy)
    purity_difference = abs(left.purity - right.purity)
    reproduction_error_difference = abs(left.reproduction_error - right.reproduction_error)
    reasons = Symbol[]
    phase_dimension_match || push!(reasons, :phase_fixed_coordinate_dimension_mismatch)
    phase_coordinate_distance === nothing ||
        phase_coordinate_distance <= thresholds.phase_fixed_coordinate_tolerance ||
        push!(reasons, :phase_fixed_coordinates_differ)
    entropy_difference <= thresholds.entropy_tolerance || push!(reasons, :entropy_differs)
    purity_difference <= thresholds.purity_tolerance || push!(reasons, :purity_differs)
    mutual_overlap === nothing || mutual_overlap >= thresholds.minimum_mutual_overlap ||
        push!(reasons, :mutual_overlap_too_small)
    curvature_dimension_match || push!(reasons, :local_curvature_dimension_mismatch)
    curvature_distance === nothing || curvature_distance <= thresholds.local_curvature_tolerance ||
        push!(reasons, :local_curvature_differs)
    reproduction_error_difference <= thresholds.reproduction_error_tolerance ||
        push!(reasons, :reproduction_error_differs)
    return (
        phase_fixed_coordinate_distance = phase_coordinate_distance,
        entropy_difference = entropy_difference,
        purity_difference = purity_difference,
        mutual_overlap = mutual_overlap,
        local_curvature_distance = curvature_distance,
        reproduction_error_difference = reproduction_error_difference,
        reasons = reasons,
    )
end

"""Cluster converged restart minima with deterministic full-feature replay receipts."""
function cluster_mes_minima(
    records::AbstractVector{MESRestart};
    objective_tolerance::Real,
    coordinate_tolerance::Real,
    periods = nothing,
    phase_fixed_coordinate_tolerance::Union{Nothing,Real} = nothing,
    entropy_tolerance::Union{Nothing,Real} = nothing,
    purity_tolerance::Union{Nothing,Real} = nothing,
    minimum_mutual_overlap::Union{Nothing,Real} = nothing,
    local_curvature_tolerance::Union{Nothing,Real} = nothing,
    reproduction_error_tolerance::Union{Nothing,Real} = nothing,
    maximum_reproduction_error::Union{Nothing,Real} = nothing,
    require_complete_features::Bool = true,
    allow_legacy_coordinate_only::Bool = false,
)
    isfinite(objective_tolerance) && objective_tolerance >= 0 ||
        throw(ArgumentError("objective_tolerance must be finite and nonnegative"))
    isfinite(coordinate_tolerance) && coordinate_tolerance >= 0 ||
        throw(ArgumentError("coordinate_tolerance must be finite and nonnegative"))
    isempty(records) && throw(ArgumentError("at least one restart record is required"))
    indices = [record.restart_index for record in records]
    length(indices) == length(unique(indices)) || throw(ArgumentError("restart indices must be unique"))
    dimensions = unique(length(record.coordinates) for record in records)
    length(dimensions) == 1 || throw(DimensionMismatch("all restart coordinates must have equal dimension"))
    dimension = only(dimensions)
    periods === nothing && (periods = fill(nothing, dimension))
    length(periods) == dimension || throw(DimensionMismatch("period vector has the wrong dimension"))
    require_complete_features || allow_legacy_coordinate_only ||
        throw(ArgumentError("disabling the full MES feature set requires allow_legacy_coordinate_only=true"))
    feature_thresholds = if require_complete_features
        (
            phase_fixed_coordinate_tolerance = _require_threshold(
                "phase_fixed_coordinate_tolerance", phase_fixed_coordinate_tolerance),
            entropy_tolerance = _require_threshold("entropy_tolerance", entropy_tolerance),
            purity_tolerance = _require_threshold("purity_tolerance", purity_tolerance),
            minimum_mutual_overlap = _require_threshold(
                "minimum_mutual_overlap", minimum_mutual_overlap; upper_bound = 1.0),
            local_curvature_tolerance = _require_threshold(
                "local_curvature_tolerance", local_curvature_tolerance),
            reproduction_error_tolerance = _require_threshold(
                "reproduction_error_tolerance", reproduction_error_tolerance),
            maximum_reproduction_error = _require_threshold(
                "maximum_reproduction_error", maximum_reproduction_error),
        )
    else
        nothing
    end
    thresholds = if feature_thresholds === nothing
        (
            objective_tolerance = Float64(objective_tolerance),
            coordinate_tolerance = Float64(coordinate_tolerance),
            coordinate_periods = collect(periods),
            phase_fixed_coordinate_tolerance = nothing,
            entropy_tolerance = nothing,
            purity_tolerance = nothing,
            minimum_mutual_overlap = nothing,
            local_curvature_tolerance = nothing,
            reproduction_error_tolerance = nothing,
            maximum_reproduction_error = nothing,
        )
    else
        merge((
            objective_tolerance = Float64(objective_tolerance),
            coordinate_tolerance = Float64(coordinate_tolerance),
            coordinate_periods = collect(periods),
        ), feature_thresholds)
    end
    excluded = NamedTuple[]
    admitted = MESRestart[]
    record_receipts = NamedTuple[]
    for record in sort!(collect(records); by = record -> record.restart_index)
        missing = _missing_features(record)
        reasons = Symbol[]
        record.converged || push!(reasons, :not_converged)
        require_complete_features && !isempty(missing) && push!(reasons, :missing_clustering_feature)
        if require_complete_features && record.reproduction_error !== nothing &&
           record.reproduction_error > thresholds.maximum_reproduction_error
            push!(reasons, :reproduction_error_exceeded)
        end
        receipt = (
            restart_index = record.restart_index,
            payload_reference = record.payload_reference,
            converged = record.converged,
            missing_features = missing,
            reproduction_error = record.reproduction_error,
            phase_fix_pivot_index = record.phase_fix_pivot_index,
            phase_fix_rotation = record.phase_fix_rotation,
            phase_fix_replay_residual = record.phase_fix_replay_residual,
            admitted = isempty(reasons),
            reasons = unique(reasons),
        )
        push!(record_receipts, receipt)
        if isempty(reasons)
            push!(admitted, record)
        else
            push!(excluded, (
                restart_index = record.restart_index,
                reason = first(reasons),
                reasons = unique(reasons),
                missing_features = missing,
                payload_reference = record.payload_reference,
            ))
        end
    end
    converged = sort!(admitted; by = record -> (record.objective, record.restart_index))
    receipt_base = (
        feature_set = collect(_FULL_FEATURE_SET),
        validation_mode = require_complete_features ? :full_feature_fail_closed : :legacy_coordinate_only,
        scientifically_verified = require_complete_features,
        thresholds = thresholds,
        ordered_restart_indices = [record.restart_index for record in converged],
        record_receipts = record_receipts,
    )
    if isempty(converged)
        return (
            clusters = NamedTuple[],
            assignments = NamedTuple[],
            excluded = excluded,
            clustering_receipt = merge(receipt_base, (pairwise_decisions = NamedTuple[],)),
        )
    end

    parent = collect(eachindex(converged))
    pairwise_decisions = NamedTuple[]
    for left in eachindex(converged), right in (left + 1):length(converged)
        right > length(converged) && continue
        objective_difference = abs(converged[left].objective - converged[right].objective)
        legacy_coordinate_distance = coordinate_distance(
            converged[left].coordinates, converged[right].coordinates; periods,
        )
        reasons = Symbol[]
        objective_difference <= objective_tolerance || push!(reasons, :objective_differs)
        legacy_coordinate_distance <= coordinate_tolerance || push!(reasons, :coordinate_differs)
        features = require_complete_features ?
            _pair_features(converged[left], converged[right], thresholds) : nothing
        features === nothing || append!(reasons, features.reasons)
        linked = isempty(reasons)
        linked && _union!(parent, left, right)
        push!(pairwise_decisions, (
            left_restart_index = converged[left].restart_index,
            right_restart_index = converged[right].restart_index,
            objective_difference = objective_difference,
            coordinate_distance = legacy_coordinate_distance,
            phase_fixed_coordinate_distance = features === nothing ? nothing :
                features.phase_fixed_coordinate_distance,
            entropy_difference = features === nothing ? nothing : features.entropy_difference,
            purity_difference = features === nothing ? nothing : features.purity_difference,
            mutual_overlap = features === nothing ? nothing : features.mutual_overlap,
            local_curvature_distance = features === nothing ? nothing :
                features.local_curvature_distance,
            reproduction_error_difference = features === nothing ? nothing :
                features.reproduction_error_difference,
            linked = linked,
            reasons = unique(reasons),
        ))
    end
    components = Dict{Int,Vector{Int}}()
    for index in eachindex(converged)
        push!(get!(components, _find(parent, index), Int[]), index)
    end
    ordered_components = sort!(collect(values(components)); by = component -> begin
        representative = first(sort!(copy(component); by = index ->
            (converged[index].objective, converged[index].restart_index)))
        (converged[representative].objective, converged[representative].restart_index)
    end)
    clusters = NamedTuple[]
    assignments = NamedTuple[]
    for (cluster_number, component) in enumerate(ordered_components)
        member_records = sort!([converged[index] for index in component]; by = record -> record.restart_index)
        representative = first(sort!(copy(member_records); by = record -> (record.objective, record.restart_index)))
        cluster_id = "cluster-" * lpad(string(cluster_number), 4, '0')
        centroid = [sum(record.coordinates[index] for record in member_records) / length(member_records)
                    for index in 1:dimension]
        push!(clusters, (
            cluster_id = cluster_id,
            representative_restart_index = representative.restart_index,
            representative_objective = representative.objective,
            representative_coordinates = copy(representative.coordinates),
            member_restart_indices = [record.restart_index for record in member_records],
            member_payload_references = [record.payload_reference for record in member_records],
            member_count = length(member_records),
            objective_range = (
                minimum = minimum(record.objective for record in member_records),
                maximum = maximum(record.objective for record in member_records),
            ),
            coordinate_centroid = centroid,
            representative_features = (
                phase_fixed_coordinates = representative.phase_fixed_coordinates === nothing ? nothing :
                    copy(representative.phase_fixed_coordinates),
                phase_fix_pivot_index = representative.phase_fix_pivot_index,
                phase_fix_rotation = representative.phase_fix_rotation,
                phase_fix_replay_residual = representative.phase_fix_replay_residual,
                entropy = representative.entropy,
                purity = representative.purity,
                local_curvature = representative.local_curvature === nothing ? nothing :
                    copy(representative.local_curvature),
                reproduction_error = representative.reproduction_error,
            ),
        ))
        append!(assignments, [(
            restart_index = record.restart_index,
            cluster_id = cluster_id,
        ) for record in member_records])
    end
    sort!(assignments; by = assignment -> assignment.restart_index)
    return (
        clusters = clusters,
        assignments = assignments,
        excluded = excluded,
        clustering_receipt = merge(receipt_base, (pairwise_decisions = pairwise_decisions,)),
    )
end

end # module
