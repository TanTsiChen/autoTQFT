module LocalIndistinguishability

using LinearAlgebra
using Statistics

export ProjectedOperator, StructureFactorPoint, projection_metrics,
       analyze_local_indistinguishability, analyze_structure_factor

struct ProjectedOperator
    operator_id::String
    family::String
    support::String
    size_id::String
    linear_size::Float64
    projected_matrix::Matrix{ComplexF64}
    analysis_role::Symbol

    function ProjectedOperator(
        operator_id::AbstractString,
        family::AbstractString,
        support::AbstractString,
        size_id::AbstractString,
        linear_size::Real,
        projected_matrix::AbstractMatrix;
        analysis_role::Symbol = :local_projection,
    )
        isempty(operator_id) && throw(ArgumentError("operator_id must be nonempty"))
        isempty(family) && throw(ArgumentError("family must be nonempty"))
        isempty(support) && throw(ArgumentError("support must be nonempty"))
        isfinite(linear_size) && linear_size > 0 || throw(ArgumentError("linear_size must be finite and positive"))
        size(projected_matrix, 1) == size(projected_matrix, 2) ||
            throw(DimensionMismatch("projected operator must be square"))
        size(projected_matrix, 1) > 0 || throw(ArgumentError("projected operator must be nonempty"))
        analysis_role in (:local_projection, :structure_factor) ||
            throw(ArgumentError("unsupported analysis role: $analysis_role"))
        matrix = ComplexF64.(projected_matrix)
        all(isfinite, real.(matrix)) && all(isfinite, imag.(matrix)) ||
            throw(ArgumentError("projected matrix entries must be finite"))
        new(
            String(operator_id), String(family), String(support), String(size_id),
            Float64(linear_size), matrix, analysis_role,
        )
    end
end

struct StructureFactorPoint
    measurement_id::String
    size_id::String
    linear_size::Float64
    wavevector::String
    value::Float64
    normalization::String

    function StructureFactorPoint(
        measurement_id::AbstractString,
        size_id::AbstractString,
        linear_size::Real,
        wavevector::AbstractString,
        value::Real;
        normalization::AbstractString,
    )
        isempty(measurement_id) && throw(ArgumentError("measurement_id must be nonempty"))
        isfinite(linear_size) && linear_size > 0 || throw(ArgumentError("linear_size must be finite and positive"))
        isfinite(value) || throw(ArgumentError("structure factor must be finite"))
        isempty(normalization) && throw(ArgumentError("normalization must be explicit"))
        new(
            String(measurement_id), String(size_id), Float64(linear_size),
            String(wavevector), Float64(value), String(normalization),
        )
    end
end

"""Compute basis-resolved and norm-normalized deviations from a scalar projection."""
function projection_metrics(operator::ProjectedOperator)
    operator.analysis_role == :local_projection ||
        throw(ArgumentError("structure-factor evidence cannot be relabeled as a local projection"))
    matrix = operator.projected_matrix
    q = size(matrix, 1)
    scalar = tr(matrix) / q
    deviation = matrix - scalar * Matrix{ComplexF64}(I, q, q)
    diagonal = diag(matrix)
    diagonal_spread = maximum(abs(diagonal[i] - diagonal[j]) for i in 1:q for j in 1:q)
    off_diagonal_maximum = q == 1 ? 0.0 : maximum(
        abs(matrix[i, j]) for i in 1:q for j in 1:q if i != j
    )
    matrix_norm = opnorm(matrix)
    deviation_norm = opnorm(deviation)
    normalized_error = matrix_norm == 0 ? deviation_norm : deviation_norm / matrix_norm
    return (
        operator_id = operator.operator_id,
        family = operator.family,
        support = operator.support,
        size_id = operator.size_id,
        linear_size = operator.linear_size,
        ground_dimension = q,
        scalar_component = scalar,
        projected_matrix = copy(matrix),
        diagonal_spread = diagonal_spread,
        off_diagonal_maximum = off_diagonal_maximum,
        projected_norm = matrix_norm,
        deviation_norm = deviation_norm,
        normalized_error = normalized_error,
    )
end

function _worst(records)
    return first(sort!(collect(records); by = record -> (-record.normalized_error, record.operator_id)))
end

"""Analyze all supplied local projections and retain family, size, and global worst cases."""
function analyze_local_indistinguishability(operators::AbstractVector{ProjectedOperator})
    isempty(operators) && throw(ArgumentError("at least one projected operator is required"))
    ids = [operator.operator_id for operator in operators]
    length(ids) == length(unique(ids)) || throw(ArgumentError("operator identifiers must be unique"))
    all(operator -> operator.analysis_role == :local_projection, operators) ||
        throw(ArgumentError("structure-factor evidence must use analyze_structure_factor"))
    dimensions = unique(size(operator.projected_matrix, 1) for operator in operators)
    length(dimensions) == 1 || throw(DimensionMismatch("all projections must use the same ground-space dimension"))
    records = sort!([projection_metrics(operator) for operator in operators];
                    by = record -> (record.family, record.linear_size, record.operator_id))
    families = NamedTuple[]
    for family in sort!(unique(record.family for record in records))
        members = [record for record in records if record.family == family]
        worst = _worst(members)
        push!(families, (
            family = family,
            operator_count = length(members),
            support_set = sort!(unique(record.support for record in members)),
            worst_operator_id = worst.operator_id,
            worst_normalized_error = worst.normalized_error,
            maximum_diagonal_spread = maximum(record.diagonal_spread for record in members),
            maximum_off_diagonal = maximum(record.off_diagonal_maximum for record in members),
        ))
    end
    size_series = NamedTuple[]
    for size_id in sort!(unique(record.size_id for record in records))
        members = [record for record in records if record.size_id == size_id]
        worst = _worst(members)
        push!(size_series, (
            size_id = size_id,
            linear_size = only(unique(record.linear_size for record in members)),
            operator_count = length(members),
            worst_operator_id = worst.operator_id,
            worst_normalized_error = worst.normalized_error,
        ))
    end
    sort!(size_series; by = record -> (record.linear_size, record.size_id))
    global_worst = _worst(records)
    return (
        ground_dimension = only(dimensions),
        operators = records,
        families = families,
        size_series = size_series,
        worst_operator_id = global_worst.operator_id,
        worst_normalized_error = global_worst.normalized_error,
    )
end

"""Keep conventional-order/structure-factor evidence on a separate analysis path."""
function analyze_structure_factor(points::AbstractVector{StructureFactorPoint})
    isempty(points) && throw(ArgumentError("at least one structure-factor point is required"))
    ids = [point.measurement_id for point in points]
    length(ids) == length(unique(ids)) || throw(ArgumentError("measurement identifiers must be unique"))
    normalizations = unique(point.normalization for point in points)
    length(normalizations) == 1 || throw(ArgumentError("structure-factor normalizations cannot be mixed"))
    ordered = sort!(collect(points); by = point -> (point.wavevector, point.linear_size, point.measurement_id))
    series = NamedTuple[]
    for wavevector in sort!(unique(point.wavevector for point in ordered))
        members = [point for point in ordered if point.wavevector == wavevector]
        deltas = [(
            left_size_id = members[index].size_id,
            right_size_id = members[index + 1].size_id,
            delta_value = members[index + 1].value - members[index].value,
        ) for index in 1:max(0, length(members) - 1)]
        push!(series, (
            wavevector = wavevector,
            points = members,
            deltas = deltas,
            maximum_value = maximum(point.value for point in members),
        ))
    end
    return (
        analysis_role = :structure_factor,
        normalization = only(normalizations),
        series = series,
    )
end

end # module
