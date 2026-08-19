module TwistSubspaceTracking

using LinearAlgebra

export track_twist_path, adaptive_twist_tracking

function _lexless(left::Vector{Int}, right::Vector{Int})
    isempty(right) && return true
    for index in eachindex(left)
        left[index] < right[index] && return true
        left[index] > right[index] && return false
    end
    return false
end

function _best_permutation(weights::AbstractMatrix{<:Real})
    size(weights, 1) == size(weights, 2) || throw(DimensionMismatch("permutation weights must be square"))
    n = size(weights, 1)
    n <= 10 || throw(ArgumentError("exact deterministic permutation replay is limited to dimension 10"))
    used = falses(n)
    current = Int[]
    best = Int[]
    second = Int[]
    best_score = -Inf
    second_score = -Inf
    score_tolerance = 32eps(Float64)
    function update_ranked!(score::Float64)
        candidate = copy(current)
        if score > best_score + score_tolerance ||
           (abs(score - best_score) <= score_tolerance && _lexless(candidate, best))
            if !isempty(best)
                second_score = best_score
                second = copy(best)
            end
            best_score = score
            best = candidate
        elseif candidate != best &&
               (score > second_score + score_tolerance ||
                (abs(score - second_score) <= score_tolerance && _lexless(candidate, second)))
            second_score = score
            second = candidate
        end
    end
    function search(row::Int, score::Float64)
        if row > n
            update_ranked!(score)
            return
        end
        for column in 1:n
            used[column] && continue
            used[column] = true
            push!(current, column)
            search(row + 1, score + Float64(weights[row, column]))
            pop!(current)
            used[column] = false
        end
    end
    search(1, 0.0)
    has_runner_up = !isempty(second)
    return (
        permutation = best,
        score = best_score,
        runner_up_permutation = has_runner_up ? second : nothing,
        runner_up_score = has_runner_up ? second_score : nothing,
        score_margin = has_runner_up ? max(0.0, best_score - second_score) : nothing,
    )
end

function _validate_bases(bases, orthonormal_tolerance)
    isempty(bases) && throw(ArgumentError("at least one basis is required"))
    ambient = size(first(bases), 1)
    q = size(first(bases), 2)
    q > 0 || throw(ArgumentError("subspace dimension must be positive"))
    identity_q = Matrix{ComplexF64}(I, q, q)
    for basis in bases
        size(basis) == (ambient, q) || throw(DimensionMismatch("all bases must have the same shape"))
        matrix = ComplexF64.(basis)
        norm(adjoint(matrix) * matrix - identity_q) <= orthonormal_tolerance ||
            throw(ArgumentError("each supplied basis must have orthonormal columns"))
    end
    return (ambient = ambient, q = q)
end

function _edge_record(left, right, left_basis, right_basis, left_gap, right_gap)
    overlap = adjoint(left_basis) * right_basis
    decomposition = svd(overlap)
    singular_values = collect(decomposition.S)
    polar_unitary = decomposition.U * decomposition.Vt
    alignment = adjoint(polar_unitary)
    angles = acos.(clamp.(singular_values, 0.0, 1.0))
    permutation = _best_permutation(abs.(overlap))
    gap_change = if left_gap == right_gap
        0.0
    elseif isfinite(left_gap) && isfinite(right_gap)
        abs(right_gap - left_gap)
    else
        Inf
    end
    relative_gap_change = if gap_change == 0
        0.0
    elseif isfinite(gap_change)
        gap_change / max(min(abs(left_gap), abs(right_gap)), eps(Float64))
    else
        Inf
    end
    gap_change_rate = gap_change / (right - left)
    return (
        left_parameter = left,
        right_parameter = right,
        overlap = overlap,
        singular_values = singular_values,
        minimum_singular_value = minimum(singular_values),
        principal_angles = angles,
        maximum_principal_angle = maximum(angles),
        leakage = maximum(sqrt.(max.(0.0, 1 .- singular_values .^ 2))),
        polar_unitary = polar_unitary,
        alignment = alignment,
        permutation = permutation.permutation,
        permutation_score = permutation.score,
        runner_up_permutation = permutation.runner_up_permutation,
        runner_up_permutation_score = permutation.runner_up_score,
        permutation_score_margin = permutation.score_margin,
        minimum_endpoint_gap = min(left_gap, right_gap),
        isolation_gap_change = gap_change,
        relative_isolation_gap_change = relative_gap_change,
        isolation_gap_change_rate = gap_change_rate,
    )
end

"""Track an orthonormal ground subspace edge-by-edge using overlap polar factors."""
function track_twist_path(
    parameters::AbstractVector,
    bases::AbstractVector;
    gaps = fill(Inf, length(parameters)),
    orthonormal_tolerance::Real = 1e-10,
)
    length(parameters) == length(bases) == length(gaps) ||
        throw(DimensionMismatch("parameters, bases, and gaps must have equal length"))
    length(parameters) >= 2 || throw(ArgumentError("a twist path needs at least two vertices"))
    path = Float64.(parameters)
    all(isfinite, path) || throw(ArgumentError("path parameters must be finite"))
    all(diff(path) .> 0) || throw(ArgumentError("path parameters must be strictly increasing"))
    gap_values = Float64.(gaps)
    all(value -> isfinite(value) || value == Inf, gap_values) || throw(ArgumentError("gaps must be finite or Inf"))
    all(>=(0), gap_values) || throw(ArgumentError("gaps must be nonnegative"))
    dimensions = _validate_bases(bases, orthonormal_tolerance)
    matrices = [ComplexF64.(basis) for basis in bases]
    edges = [_edge_record(
        path[index], path[index + 1], matrices[index], matrices[index + 1],
        gap_values[index], gap_values[index + 1],
    ) for index in 1:(length(path) - 1)]
    holonomy = Matrix{ComplexF64}(I, dimensions.q, dimensions.q)
    for edge in edges
        holonomy = edge.alignment * holonomy
    end
    return (
        parameters = path,
        gaps = gap_values,
        ambient_dimension = dimensions.ambient,
        subspace_dimension = dimensions.q,
        edges = edges,
        holonomy = holonomy,
        return_permutation = _best_permutation(abs.(holonomy)).permutation,
        minimum_singular_value = minimum(edge.minimum_singular_value for edge in edges),
        maximum_principal_angle = maximum(edge.maximum_principal_angle for edge in edges),
        maximum_leakage = maximum(edge.leakage for edge in edges),
    )
end

function _refinement_reasons(
    edge;
    minimum_singular_value,
    maximum_principal_angle,
    maximum_leakage,
    minimum_gap,
    maximum_isolation_gap_relative_change,
    maximum_isolation_gap_change_rate,
    minimum_permutation_score_margin,
)
    reasons = Symbol[]
    edge.minimum_singular_value >= minimum_singular_value || push!(reasons, :small_overlap_singular_value)
    edge.maximum_principal_angle <= maximum_principal_angle || push!(reasons, :large_principal_angle)
    edge.leakage <= maximum_leakage || push!(reasons, :large_subspace_leakage)
    edge.minimum_endpoint_gap >= minimum_gap || push!(reasons, :small_gap)
    edge.relative_isolation_gap_change <= maximum_isolation_gap_relative_change ||
        push!(reasons, :rapid_isolation_gap_change)
    edge.isolation_gap_change_rate <= maximum_isolation_gap_change_rate ||
        push!(reasons, :rapid_isolation_gap_change)
    edge.permutation_score_margin === nothing ||
        edge.permutation_score_margin > minimum_permutation_score_margin ||
        push!(reasons, :ambiguous_state_permutation)
    return unique(reasons)
end

"""
Adaptively bisect every failing edge. `provider(t)` must return
`(basis = ..., gap = ...)`; the returned receipt stores the initial and final
paths, every inserted point, every reason, and the stopping condition.
"""
function adaptive_twist_tracking(
    initial_parameters::AbstractVector,
    provider::Function;
    minimum_singular_value::Real = 0.8,
    maximum_principal_angle::Real = 0.7,
    maximum_leakage::Real = Inf,
    minimum_gap::Real = 0.0,
    maximum_isolation_gap_relative_change::Real = Inf,
    maximum_isolation_gap_change_rate::Real = Inf,
    minimum_permutation_score_margin::Real = 0.0,
    maximum_refinement_rounds::Integer = 8,
    orthonormal_tolerance::Real = 1e-10,
)
    0 <= minimum_singular_value <= 1 || throw(ArgumentError("minimum_singular_value must lie in [0, 1]"))
    0 <= maximum_principal_angle <= pi / 2 || throw(ArgumentError("maximum_principal_angle must lie in [0, pi/2]"))
    maximum_leakage >= 0 && (isfinite(maximum_leakage) || maximum_leakage == Inf) ||
        throw(ArgumentError("maximum_leakage must be nonnegative or Inf"))
    minimum_gap >= 0 || throw(ArgumentError("minimum_gap must be nonnegative"))
    maximum_isolation_gap_relative_change >= 0 &&
        (isfinite(maximum_isolation_gap_relative_change) || maximum_isolation_gap_relative_change == Inf) ||
        throw(ArgumentError("maximum_isolation_gap_relative_change must be nonnegative or Inf"))
    maximum_isolation_gap_change_rate >= 0 &&
        (isfinite(maximum_isolation_gap_change_rate) || maximum_isolation_gap_change_rate == Inf) ||
        throw(ArgumentError("maximum_isolation_gap_change_rate must be nonnegative or Inf"))
    minimum_permutation_score_margin >= 0 && isfinite(minimum_permutation_score_margin) ||
        throw(ArgumentError("minimum_permutation_score_margin must be finite and nonnegative"))
    maximum_refinement_rounds >= 0 || throw(ArgumentError("maximum_refinement_rounds must be nonnegative"))
    initial = Float64.(initial_parameters)
    length(initial) >= 2 && all(diff(initial) .> 0) ||
        throw(ArgumentError("initial parameters must be strictly increasing"))
    path = copy(initial)
    cache = Dict{Float64,Any}()
    function sample(parameter)
        value = get!(cache, parameter) do
            provider(parameter)
        end
        hasproperty(value, :basis) && hasproperty(value, :gap) ||
            throw(ArgumentError("provider must return basis and gap fields"))
        return value
    end
    actions = NamedTuple[]
    final_tracking = nothing
    final_edge_evaluations = NamedTuple[]
    converged = false
    rounds_used = 0
    for round in 0:maximum_refinement_rounds
        samples = [sample(parameter) for parameter in path]
        final_tracking = track_twist_path(
            path,
            [value.basis for value in samples];
            gaps = [value.gap for value in samples],
            orthonormal_tolerance,
        )
        failing = NamedTuple[]
        empty!(final_edge_evaluations)
        for edge in final_tracking.edges
            reasons = _refinement_reasons(
                edge;
                minimum_singular_value,
                maximum_principal_angle,
                maximum_leakage,
                minimum_gap,
                maximum_isolation_gap_relative_change,
                maximum_isolation_gap_change_rate,
                minimum_permutation_score_margin,
            )
            push!(final_edge_evaluations, (
                left_parameter = edge.left_parameter,
                right_parameter = edge.right_parameter,
                reasons = reasons,
                minimum_singular_value = edge.minimum_singular_value,
                maximum_principal_angle = edge.maximum_principal_angle,
                leakage = edge.leakage,
                minimum_endpoint_gap = edge.minimum_endpoint_gap,
                relative_isolation_gap_change = edge.relative_isolation_gap_change,
                isolation_gap_relative_change = edge.relative_isolation_gap_change,
                isolation_gap_change_rate = edge.isolation_gap_change_rate,
                permutation_score_margin = edge.permutation_score_margin,
                permutation_ambiguous = edge.permutation_score_margin !== nothing &&
                    edge.permutation_score_margin <= minimum_permutation_score_margin,
            ))
            isempty(reasons) || push!(failing, (edge = edge, reasons = reasons))
        end
        if isempty(failing)
            converged = true
            rounds_used = round
            break
        end
        rounds_used = round
        round == maximum_refinement_rounds && break
        midpoints = Float64[]
        for failure in failing
            midpoint = (failure.edge.left_parameter + failure.edge.right_parameter) / 2
            push!(midpoints, midpoint)
            push!(actions, (
                round = round + 1,
                left_parameter = failure.edge.left_parameter,
                right_parameter = failure.edge.right_parameter,
                inserted_parameter = midpoint,
                reasons = failure.reasons,
                trigger_receipt = (
                    minimum_singular_value = failure.edge.minimum_singular_value,
                    maximum_principal_angle = failure.edge.maximum_principal_angle,
                    leakage = failure.edge.leakage,
                    minimum_endpoint_gap = failure.edge.minimum_endpoint_gap,
                    relative_isolation_gap_change = failure.edge.relative_isolation_gap_change,
                    isolation_gap_relative_change = failure.edge.relative_isolation_gap_change,
                    isolation_gap_change_rate = failure.edge.isolation_gap_change_rate,
                    permutation = copy(failure.edge.permutation),
                    runner_up_permutation = failure.edge.runner_up_permutation === nothing ? nothing :
                        copy(failure.edge.runner_up_permutation),
                    permutation_score = failure.edge.permutation_score,
                    runner_up_permutation_score = failure.edge.runner_up_permutation_score,
                    permutation_score_margin = failure.edge.permutation_score_margin,
                    permutation_ambiguous = failure.edge.permutation_score_margin !== nothing &&
                        failure.edge.permutation_score_margin <= minimum_permutation_score_margin,
                ),
            ))
        end
        path = sort!(unique!(vcat(path, midpoints)))
    end
    return (
        initial_parameters = initial,
        refined_parameters = path,
        refinement_actions = actions,
        refinement_rounds = rounds_used,
        convergence_receipt = (
            converged = converged,
            stopping_reason = converged ? :thresholds_satisfied : :maximum_refinement_rounds,
            minimum_singular_value = Float64(minimum_singular_value),
            maximum_principal_angle = Float64(maximum_principal_angle),
            maximum_leakage = isfinite(maximum_leakage) ? Float64(maximum_leakage) : nothing,
            minimum_gap = Float64(minimum_gap),
            maximum_isolation_gap_relative_change =
                isfinite(maximum_isolation_gap_relative_change) ?
                Float64(maximum_isolation_gap_relative_change) : nothing,
            maximum_isolation_gap_change_rate = isfinite(maximum_isolation_gap_change_rate) ?
                Float64(maximum_isolation_gap_change_rate) : nothing,
            minimum_permutation_score_margin = Float64(minimum_permutation_score_margin),
            evaluated_edge_count = length(final_tracking.edges),
            refinement_action_count = length(actions),
            final_edge_evaluations = final_edge_evaluations,
            remaining_refinement_reasons = sort!(unique!(reduce(
                vcat,
                [copy(evaluation.reasons) for evaluation in final_edge_evaluations];
                init = Symbol[],
            )); by = string),
        ),
        tracking = final_tracking,
    )
end

end # module
