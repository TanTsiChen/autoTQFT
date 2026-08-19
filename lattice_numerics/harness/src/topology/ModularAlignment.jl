module ModularAlignment

using LinearAlgebra

export blind_modular_alignment, replay_blind_alignment

function _validate_labels(labels, dimension, name)
    length(labels) == dimension || throw(DimensionMismatch("$name label count does not match matrix dimension"))
    strings = String.(labels)
    length(strings) == length(unique(strings)) || throw(ArgumentError("$name labels must be unique"))
    return strings
end

function _phase_to_positive(value, tolerance)
    abs(value) <= tolerance && return 1.0 + 0.0im
    return conj(value) / abs(value)
end

function _lowdin(matrix, singular_tolerance)
    gram = Hermitian(adjoint(matrix) * matrix)
    decomposition = eigen(gram)
    minimum(decomposition.values) > singular_tolerance^2 || return nothing
    inverse_root = decomposition.vectors *
                   Diagonal(1.0 ./ sqrt.(decomposition.values)) *
                   adjoint(decomposition.vectors)
    return matrix * inverse_root
end

"""Replay only the recorded permutations and unit-modulus row/column phases."""
function replay_blind_alignment(raw_matrix::AbstractMatrix, receipt)
    raw = ComplexF64.(raw_matrix)
    size(raw, 1) == length(receipt.row_permutation) || throw(DimensionMismatch("row permutation mismatch"))
    size(raw, 2) == length(receipt.column_permutation) || throw(DimensionMismatch("column permutation mismatch"))
    length(receipt.row_phases) == size(raw, 1) || throw(DimensionMismatch("row phase mismatch"))
    length(receipt.column_phases) == size(raw, 2) || throw(DimensionMismatch("column phase mismatch"))
    return Diagonal(receipt.row_phases) *
           raw[receipt.row_permutation, receipt.column_permutation] *
           Diagonal(receipt.column_phases)
end

"""
Blindly align a measured overlap using only its own labels and declared vacuum
labels. No target or oracle matrix is accepted. Raw, permuted, phase-aligned,
Lowdin, and polar matrices remain distinct outputs.
"""
function blind_modular_alignment(
    raw_matrix::AbstractMatrix;
    row_labels,
    column_labels,
    vacuum_row_label,
    vacuum_column_label,
    singular_tolerance::Real = 1e-12,
    phase_tolerance::Real = 1e-14,
)
    size(raw_matrix, 1) == size(raw_matrix, 2) || throw(DimensionMismatch("modular overlap must be square"))
    dimension = size(raw_matrix, 1)
    dimension > 0 || throw(ArgumentError("modular overlap must be nonempty"))
    singular_tolerance > 0 || throw(ArgumentError("singular_tolerance must be positive"))
    phase_tolerance >= 0 || throw(ArgumentError("phase_tolerance must be nonnegative"))
    raw = ComplexF64.(raw_matrix)
    all(isfinite, real.(raw)) && all(isfinite, imag.(raw)) ||
        throw(ArgumentError("raw overlap entries must be finite"))
    rows = _validate_labels(row_labels, dimension, "row")
    columns = _validate_labels(column_labels, dimension, "column")
    vacuum_row = String(vacuum_row_label)
    vacuum_column = String(vacuum_column_label)
    vacuum_row in rows || throw(ArgumentError("vacuum_row_label is not present"))
    vacuum_column in columns || throw(ArgumentError("vacuum_column_label is not present"))

    row_permutation = sortperm(rows)
    column_permutation = sortperm(columns)
    sorted_rows = rows[row_permutation]
    sorted_columns = columns[column_permutation]
    vacuum_row_index = only(findall(==(vacuum_row), sorted_rows))
    vacuum_column_index = only(findall(==(vacuum_column), sorted_columns))
    permuted = raw[row_permutation, column_permutation]
    column_phases = [_phase_to_positive(permuted[vacuum_row_index, column], phase_tolerance)
                     for column in 1:dimension]
    columns_aligned = permuted * Diagonal(column_phases)
    row_phases = [_phase_to_positive(columns_aligned[row, vacuum_column_index], phase_tolerance)
                  for row in 1:dimension]
    blind_aligned = Diagonal(row_phases) * columns_aligned
    decomposition = svd(blind_aligned)
    polar = decomposition.U * decomposition.Vt
    lowdin = _lowdin(blind_aligned, singular_tolerance)
    receipt = (
        method = :label_sort_and_vacuum_phase,
        row_labels_input = rows,
        column_labels_input = columns,
        row_labels_aligned = sorted_rows,
        column_labels_aligned = sorted_columns,
        vacuum_row_label = vacuum_row,
        vacuum_column_label = vacuum_column,
        row_permutation = row_permutation,
        column_permutation = column_permutation,
        row_phases = row_phases,
        column_phases = column_phases,
        target_used = false,
    )
    return (
        raw = copy(raw),
        label_permuted = copy(permuted),
        blind_aligned = blind_aligned,
        lowdin = lowdin,
        polar = polar,
        singular_values = collect(decomposition.S),
        blind_receipt = receipt,
        postseal_benchmark_aligned = nothing,
    )
end

end # module
