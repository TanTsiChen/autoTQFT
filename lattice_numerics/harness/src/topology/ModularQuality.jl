module ModularQuality

using LinearAlgebra

export ReversibleGauge, apply_reversible_gauge, evaluate_modular_quality,
       compare_modular_sizes

struct ReversibleGauge
    row_permutation::Vector{Int}
    column_permutation::Vector{Int}
    row_phases::Vector{ComplexF64}
    column_phases::Vector{ComplexF64}

    function ReversibleGauge(row_permutation, column_permutation, row_phases, column_phases)
        n = length(row_permutation)
        length(column_permutation) == length(row_phases) == length(column_phases) == n ||
            throw(DimensionMismatch("all reversible-gauge components must have equal dimension"))
        sort(Int.(row_permutation)) == collect(1:n) || throw(ArgumentError("row_permutation is not a permutation"))
        sort(Int.(column_permutation)) == collect(1:n) || throw(ArgumentError("column_permutation is not a permutation"))
        rows = ComplexF64.(row_phases)
        columns = ComplexF64.(column_phases)
        all(phase -> abs(abs(phase) - 1) <= 1e-12, rows) ||
            throw(ArgumentError("row phases must have unit modulus"))
        all(phase -> abs(abs(phase) - 1) <= 1e-12, columns) ||
            throw(ArgumentError("column phases must have unit modulus"))
        new(Int.(row_permutation), Int.(column_permutation), rows, columns)
    end
end

function apply_reversible_gauge(matrix::AbstractMatrix, gauge::ReversibleGauge)
    size(matrix, 1) == size(matrix, 2) == length(gauge.row_permutation) ||
        throw(DimensionMismatch("matrix and reversible gauge dimensions differ"))
    return Diagonal(gauge.row_phases) *
           ComplexF64.(matrix)[gauge.row_permutation, gauge.column_permutation] *
           Diagonal(gauge.column_phases)
end

function _raw_metrics(matrix)
    n = size(matrix, 1)
    singular_values = collect(svdvals(matrix))
    return (
        unitarity_residual = norm(adjoint(matrix) * matrix - Matrix{ComplexF64}(I, n, n)) / sqrt(n),
        singular_values = singular_values,
        minimum_singular_value = minimum(singular_values),
        condition_number = minimum(singular_values) == 0 ? Inf : maximum(singular_values) / minimum(singular_values),
    )
end

function _aligned_metrics(matrix)
    raw = _raw_metrics(matrix)
    denominator = max(norm(matrix), eps(Float64))
    return merge(raw, (
        symmetry_residual = norm(matrix - transpose(matrix)) / denominator,
    ))
end

function _grade(ratios)
    ratio = maximum(ratios)
    ratio <= 1 && return :A
    ratio <= 5 && return :B
    ratio <= 20 && return :C
    return :D
end

function _finite_square(matrix, n, name)
    size(matrix) == (n, n) || throw(DimensionMismatch("$name and aligned matrix differ in size"))
    values = ComplexF64.(matrix)
    all(isfinite, real.(values)) && all(isfinite, imag.(values)) ||
        throw(ArgumentError("$name must be finite"))
    return values
end

_normalized_residual(observed, target) =
    norm(observed - target) / max(norm(target), sqrt(length(target)) * eps(Float64))

function _validate_charge_conjugation(target)
    n = size(target, 1)
    identity_n = Matrix{ComplexF64}(I, n, n)
    entry_residual = maximum(min(abs(value), abs(value - 1)) for value in target)
    row_sum_residual = maximum(abs.(vec(sum(target; dims = 2)) .- 1))
    column_sum_residual = maximum(abs.(vec(sum(target; dims = 1)) .- 1))
    involution_residual = norm(target * target - identity_n) / sqrt(n)
    structure_tolerance = max(1e-10, 64eps(Float64) * n)
    max(entry_residual, row_sum_residual, column_sum_residual, involution_residual) <=
        structure_tolerance ||
        throw(ArgumentError("charge_conjugation_matrix must be an involutive permutation matrix"))
    return (
        entry_residual = entry_residual,
        row_sum_residual = row_sum_residual,
        column_sum_residual = column_sum_residual,
        involution_residual = involution_residual,
        tolerance = structure_tolerance,
    )
end

function _evaluate_modular_word(aligned_s, aligned_t, factors)
    n = size(aligned_s, 1)
    value = Matrix{ComplexF64}(I, n, n)
    for factor in factors
        if factor == :S
            value = value * aligned_s
        elseif factor == :T
            aligned_t === nothing && throw(ArgumentError("Modular word uses T but aligned_t_matrix was not supplied"))
            value = value * aligned_t
        elseif factor == :S_inverse
            value = value * inv(aligned_s)
        elseif factor == :T_inverse
            aligned_t === nothing && throw(ArgumentError("Modular word uses T_inverse but aligned_t_matrix was not supplied"))
            value = value * inv(aligned_t)
        else
            throw(ArgumentError("unsupported Modular-word factor: $factor"))
        end
    end
    return value
end

"""Evaluate raw and blind-aligned evidence separately; symmetry is aligned-only."""
function evaluate_modular_quality(
    raw_matrix::AbstractMatrix,
    blind_aligned_matrix::AbstractMatrix;
    lowdin_matrix = nothing,
    polar_matrix = nothing,
    charge_conjugation_matrix = nothing,
    aligned_t_matrix = nothing,
    modular_word_factors = nothing,
    modular_word_target = nothing,
    unitarity_tolerance::Real = 1e-8,
    symmetry_tolerance::Real = 1e-8,
    charge_conjugation_tolerance::Real = 1e-8,
    modular_word_tolerance::Real = 1e-8,
)
    size(raw_matrix, 1) == size(raw_matrix, 2) || throw(DimensionMismatch("raw matrix must be square"))
    size(blind_aligned_matrix) == size(raw_matrix) || throw(DimensionMismatch("raw and aligned matrices differ in size"))
    unitarity_tolerance > 0 && symmetry_tolerance > 0 &&
        charge_conjugation_tolerance > 0 && modular_word_tolerance > 0 ||
        throw(ArgumentError("quality tolerances must be positive"))
    raw = ComplexF64.(raw_matrix)
    aligned = ComplexF64.(blind_aligned_matrix)
    all(isfinite, real.(raw)) && all(isfinite, imag.(raw)) ||
        throw(ArgumentError("raw matrix must be finite"))
    all(isfinite, real.(aligned)) && all(isfinite, imag.(aligned)) ||
        throw(ArgumentError("blind-aligned matrix must be finite"))
    n = size(aligned, 1)
    raw_metrics = _raw_metrics(raw)
    base_aligned_metrics = _aligned_metrics(aligned)
    observed_charge_conjugation = aligned * aligned
    expected_charge_conjugation = charge_conjugation_matrix === nothing ? nothing :
        _finite_square(charge_conjugation_matrix, n, "charge_conjugation_matrix")
    charge_conjugation_target_validation = expected_charge_conjugation === nothing ? nothing :
        _validate_charge_conjugation(expected_charge_conjugation)
    charge_conjugation_residual = expected_charge_conjugation === nothing ? nothing :
        _normalized_residual(observed_charge_conjugation, expected_charge_conjugation)
    aligned_t = aligned_t_matrix === nothing ? nothing :
        _finite_square(aligned_t_matrix, n, "aligned_t_matrix")
    factors = if modular_word_factors === nothing
        aligned_t === nothing ? nothing : [:S, :T, :S, :T, :S, :T]
    else
        Symbol.(collect(modular_word_factors))
    end
    factors === nothing || !isempty(factors) ||
        throw(ArgumentError("modular_word_factors must be nonempty when supplied"))
    observed_modular_word = factors === nothing ? nothing :
        _evaluate_modular_word(aligned, aligned_t, factors)
    expected_modular_word = if observed_modular_word === nothing
        modular_word_target === nothing ||
            throw(ArgumentError("modular_word_target requires modular_word_factors or aligned_t_matrix"))
        nothing
    elseif modular_word_target === nothing
        observed_charge_conjugation
    else
        _finite_square(modular_word_target, n, "modular_word_target")
    end
    modular_word_residual = observed_modular_word === nothing ? nothing :
        _normalized_residual(observed_modular_word, expected_modular_word)
    aligned_metrics = merge(base_aligned_metrics, (
        charge_conjugation_residual = charge_conjugation_residual,
        modular_word_residual = modular_word_residual,
    ))
    quality_ratios = Float64[
        aligned_metrics.unitarity_residual / unitarity_tolerance,
        aligned_metrics.symmetry_residual / symmetry_tolerance,
    ]
    charge_conjugation_residual === nothing ||
        push!(quality_ratios, charge_conjugation_residual / charge_conjugation_tolerance)
    modular_word_residual === nothing ||
        push!(quality_ratios, modular_word_residual / modular_word_tolerance)
    grade = _grade(quality_ratios)
    aligned_checks = (
        charge_conjugation = (
            evaluated = expected_charge_conjugation !== nothing,
            observed = observed_charge_conjugation,
            expected = expected_charge_conjugation,
            expected_structure_validation = charge_conjugation_target_validation,
            normalized_frobenius_residual = charge_conjugation_residual,
            tolerance = Float64(charge_conjugation_tolerance),
            passed = charge_conjugation_residual === nothing ? nothing :
                charge_conjugation_residual <= charge_conjugation_tolerance,
            object_role = :blind_aligned,
        ),
        modular_word = (
            evaluated = observed_modular_word !== nothing,
            factors = factors,
            observed = observed_modular_word,
            expected = expected_modular_word,
            normalized_frobenius_residual = modular_word_residual,
            tolerance = Float64(modular_word_tolerance),
            passed = modular_word_residual === nothing ? nothing :
                modular_word_residual <= modular_word_tolerance,
            object_role = :blind_aligned,
        ),
    )
    return (
        raw_metrics = raw_metrics,
        aligned_metrics = aligned_metrics,
        aligned_checks = aligned_checks,
        lowdin_metrics = lowdin_matrix === nothing ? nothing : _aligned_metrics(ComplexF64.(lowdin_matrix)),
        polar_metrics = polar_matrix === nothing ? nothing : _aligned_metrics(ComplexF64.(polar_matrix)),
        finite_size_grade = grade,
        status = grade == :A ? :pass : :fail,
        tolerances = (
            unitarity = Float64(unitarity_tolerance),
            symmetry = Float64(symmetry_tolerance),
            charge_conjugation = Float64(charge_conjugation_tolerance),
            modular_word = Float64(modular_word_tolerance),
        ),
    )
end

"""Compare sizes only after callers provide typed, reversible gauges."""
function compare_modular_sizes(records::AbstractVector)
    length(records) >= 2 || throw(ArgumentError("at least two size records are required"))
    ordered = sort!(collect(records); by = record -> string(record.size_id))
    transformed = [(size_id = record.size_id,
                    matrix = apply_reversible_gauge(record.matrix, record.gauge)) for record in ordered]
    dimensions = unique(size(record.matrix) for record in transformed)
    length(dimensions) == 1 || throw(DimensionMismatch("cross-size modular matrices differ in size"))
    comparisons = NamedTuple[]
    for left in 1:(length(transformed) - 1), right in (left + 1):length(transformed)
        denominator = max(norm(transformed[left].matrix), norm(transformed[right].matrix), eps(Float64))
        push!(comparisons, (
            left_size_id = transformed[left].size_id,
            right_size_id = transformed[right].size_id,
            normalized_frobenius_distance = norm(transformed[left].matrix - transformed[right].matrix) / denominator,
            gauge_class = :reversible_permutations_and_phases,
        ))
    end
    return (transformed = transformed, comparisons = comparisons)
end

end # module
