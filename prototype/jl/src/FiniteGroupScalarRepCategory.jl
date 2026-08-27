"""Exact F/R construction from explicit finite-group irreducibles.

This module is a construction primitive, not a category validator.  It derives
fusion multiplicities as exact intertwiner-space dimensions, fixes a
deterministic basis in every channel, obtains F symbols by the exact change of
basis between the two triple-tensor decompositions, and obtains the symmetric
R symbols from the ordinary tensor flip.  The scalar entrypoint remains
restricted to multiplicity-free rings.  The matrix entrypoint retains every
intertwiner basis vector and emits the accepted source-row/target-column
coordinate convention.  Both outputs still require the independent general
verifier.
"""
module FiniteGroupScalarRepCategory

using LinearAlgebra
using Nemo

export construct_scalar_category, construct_matrix_category,
       dihedral_irreducibles, dicyclic_irreducibles,
       a4_irreducibles, affine_prime_irreducibles

const Q = Nemo.QQBarField()

reject(message) = error("finite-group representation construction: " * message)

eye_exact(n) = [row == column ? Q(1) : Q(0)
                for row in 1:n, column in 1:n]

function _swap_rows!(matrix, first, second)
    first == second && return
    temporary = copy(matrix[first, :])
    matrix[first, :] = matrix[second, :]
    matrix[second, :] = temporary
end

"""Return a deterministic exact basis for the nullspace of `input`."""
function _nullspace_basis(input)
    matrix = copy(input)
    row_count, column_count = size(matrix)
    pivot_columns = Int[]
    pivot_row = 1
    for column in 1:column_count
        selected = findfirst(
            row -> !iszero(matrix[row, column]),
            pivot_row:row_count)
        selected === nothing && continue
        selected_row = pivot_row - 1 + selected
        _swap_rows!(matrix, pivot_row, selected_row)
        pivot = matrix[pivot_row, column]
        for cursor in column:column_count
            matrix[pivot_row, cursor] /= pivot
        end
        for row in 1:row_count
            row == pivot_row && continue
            coefficient = matrix[row, column]
            iszero(coefficient) && continue
            for cursor in column:column_count
                matrix[row, cursor] -=
                    coefficient * matrix[pivot_row, cursor]
            end
        end
        push!(pivot_columns, column)
        pivot_row += 1
        pivot_row > row_count && break
    end
    free_columns = [column for column in 1:column_count
                    if column ∉ pivot_columns]
    basis = Vector{Vector{Nemo.QQBarFieldElem}}()
    for free in free_columns
        vector = [Q(0) for _ in 1:column_count]
        vector[free] = Q(1)
        for (row, column) in enumerate(pivot_columns)
            vector[column] = -matrix[row, free]
        end
        push!(basis, vector)
    end
    basis
end

"""Compute Hom(target, left tensor right) from generator intertwining."""
function _intertwiner_basis(left, right, target, generators)
    left_dimension = size(first(values(left)), 1)
    right_dimension = size(first(values(right)), 1)
    target_dimension = size(first(values(target)), 1)
    output_dimension = left_dimension * right_dimension
    equation_count = length(generators) * output_dimension * target_dimension
    unknown_count = output_dimension * target_dimension
    equations = fill(Q(0), equation_count, unknown_count)
    equation = 0
    for generator in generators
        action = kron(left[generator], right[generator])
        target_action = target[generator]
        for output_row in 1:output_dimension
            for target_column in 1:target_dimension
                equation += 1
                for output_column in 1:output_dimension
                    unknown = output_column +
                        (target_column - 1) * output_dimension
                    equations[equation, unknown] +=
                        action[output_row, output_column]
                end
                for target_row in 1:target_dimension
                    unknown = output_row +
                        (target_row - 1) * output_dimension
                    equations[equation, unknown] -=
                        target_action[target_row, target_column]
                end
            end
        end
    end
    [reshape(copy(vector), output_dimension, target_dimension)
     for vector in _nullspace_basis(equations)]
end

"""Solve a full-column-rank exact system `basis * x = value`."""
function _solve_columns(basis, value)
    row_count, column_count = size(basis)
    length(value) == row_count || reject("change-of-basis shape changed")
    augmented = hcat(copy(basis), collect(value))
    pivot_row = 1
    for column in 1:column_count
        selected = findfirst(
            row -> !iszero(augmented[row, column]),
            pivot_row:row_count)
        selected === nothing && reject("triple-tensor basis lost rank")
        selected_row = pivot_row - 1 + selected
        _swap_rows!(augmented, pivot_row, selected_row)
        pivot = augmented[pivot_row, column]
        for cursor in column:(column_count + 1)
            augmented[pivot_row, cursor] /= pivot
        end
        for row in 1:row_count
            row == pivot_row && continue
            coefficient = augmented[row, column]
            iszero(coefficient) && continue
            for cursor in column:(column_count + 1)
                augmented[row, cursor] -=
                    coefficient * augmented[pivot_row, cursor]
            end
        end
        pivot_row += 1
    end
    for row in pivot_row:row_count
        all(iszero(augmented[row, column])
            for column in 1:column_count) ||
            reject("change-of-basis elimination changed rank")
        iszero(augmented[row, column_count + 1]) ||
            reject("triple-tensor decompositions do not span the same map")
    end
    [augmented[column, column_count + 1]
     for column in 1:column_count]
end

function _proportional_coefficient(reference, value)
    length(reference) == length(value) || reject("braiding shape changed")
    pivot = findfirst(entry -> !iszero(entry), reference)
    pivot === nothing && reject("zero channel intertwiner")
    coefficient = value[pivot] / reference[pivot]
    all(value[index] == coefficient * reference[index]
        for index in eachindex(reference)) ||
        reject("tensor flip left the expected simple channel")
    coefficient
end

function _flip_matrix(left_dimension, right_dimension)
    flip = fill(
        Q(0), left_dimension * right_dimension,
        left_dimension * right_dimension)
    for left in 1:left_dimension, right in 1:right_dimension
        source = (left - 1) * right_dimension + right
        target = (right - 1) * left_dimension + left
        flip[target, source] = Q(1)
    end
    flip
end

function _validate_representation_family(
        labels, unit, representations, generators, group_order)
    isempty(generators) && reject("generator list is empty")
    group_order > 0 || reject("group order is not positive")
    length(labels) == length(unique(labels)) ||
        reject("simple labels are not unique")
    unit in labels || reject("unit label is absent")
    Set(keys(representations)) == Set(labels) ||
        reject("representation labels changed")
    for label in labels
        representation = representations[label]
        Set(keys(representation)) == Set(generators) ||
            reject("representation generator set changed")
        dimensions = Set(size(representation[g]) for g in generators)
        length(dimensions) == 1 || reject("generator matrix shapes differ")
        rows, columns = only(dimensions)
        rows == columns && rows > 0 ||
            reject("generator action is not a positive square matrix")
    end
    sum(size(representations[label][first(generators)], 1)^2
        for label in labels) == group_order ||
        reject("irreducible dimension squares changed group order")
end

"""Construct complete multiplicity-free scalar N/F/R tables."""
function construct_scalar_category(
        family;
        ring = "finite-group-representation-ring",
        category = "finite-group-representation-category")
    labels = family.labels
    unit = family.unit
    representations = family.representations
    generators = family.generators
    _validate_representation_family(
        labels, unit, representations, generators, family.group_order)

    fusion = Dict{NTuple{3,String},Int}()
    intertwiners = Dict{NTuple{3,String},Matrix{Nemo.QQBarFieldElem}}()
    for left in labels, right in labels, target in labels
        basis = _intertwiner_basis(
            representations[left], representations[right],
            representations[target], generators)
        multiplicity = length(basis)
        multiplicity == 0 && continue
        multiplicity == 1 ||
            reject("representation ring is not multiplicity-free")
        fusion[(left, right, target)] = multiplicity
        intertwiners[(left, right, target)] = only(basis)
    end
    for left in labels, right in labels
        left_dimension = size(
            representations[left][first(generators)], 1)
        right_dimension = size(
            representations[right][first(generators)], 1)
        sum(get(fusion, (left, right, target), 0) * size(
                representations[target][first(generators)], 1)
            for target in labels) == left_dimension * right_dimension ||
            reject("fusion dimensions do not close")
        get(fusion, (unit, left, right), 0) == (left == right ? 1 : 0) ||
            reject("left unit fusion changed")
        get(fusion, (left, unit, right), 0) == (left == right ? 1 : 0) ||
            reject("right unit fusion changed")
    end

    ftable = Dict{NTuple{6,String},Nemo.QQBarFieldElem}()
    nonunit = [label for label in labels if label != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels
        left_channels = [e for e in labels
            if haskey(fusion, (a, b, e)) && haskey(fusion, (e, c, d))]
        right_channels = [f for f in labels
            if haskey(fusion, (b, c, f)) && haskey(fusion, (a, f, d))]
        isempty(left_channels) && isempty(right_channels) && continue
        length(left_channels) == length(right_channels) ||
            reject("triple-tensor channel dimensions differ")
        right_maps = Matrix{Nemo.QQBarFieldElem}[]
        for f in right_channels
            push!(right_maps,
                kron(
                    eye_exact(size(
                        representations[a][first(generators)], 1)),
                    intertwiners[(b, c, f)]) *
                intertwiners[(a, f, d)])
        end
        basis = hcat([vec(map) for map in right_maps]...)
        for e in left_channels
            left_map = kron(
                intertwiners[(a, b, e)],
                eye_exact(size(
                    representations[c][first(generators)], 1))) *
                intertwiners[(e, c, d)]
            coefficients = _solve_columns(basis, vec(left_map))
            for (index, f) in enumerate(right_channels)
                ftable[(a, b, c, d, e, f)] = coefficients[index]
            end
        end
    end

    rtable = Dict{NTuple{3,String},Nemo.QQBarFieldElem}()
    for a in nonunit, b in nonunit, c in labels
        haskey(fusion, (a, b, c)) || continue
        left_dimension = size(
            representations[a][first(generators)], 1)
        right_dimension = size(
            representations[b][first(generators)], 1)
        flipped = _flip_matrix(left_dimension, right_dimension) *
            intertwiners[(a, b, c)]
        rtable[(a, b, c)] = _proportional_coefficient(
            vec(intertwiners[(b, a, c)]), vec(flipped))
    end
    (
        labels = labels,
        unit = unit,
        fusion = fusion,
        F = ftable,
        R = rtable,
        ring = ring,
        category = category,
    )
end

"""Invert one exact square matrix by deterministic Gauss--Jordan reduction."""
function _inverse_exact(input)
    row_count, column_count = size(input)
    row_count == column_count || reject("decomposition matrix is not square")
    augmented = hcat(copy(input), eye_exact(row_count))
    for column in 1:column_count
        selected = findfirst(
            row -> !iszero(augmented[row, column]),
            column:row_count)
        selected === nothing && reject("decomposition matrix is singular")
        selected_row = column - 1 + selected
        _swap_rows!(augmented, column, selected_row)
        pivot = augmented[column, column]
        for cursor in column:(2 * column_count)
            augmented[column, cursor] /= pivot
        end
        for row in 1:row_count
            row == column && continue
            coefficient = augmented[row, column]
            iszero(coefficient) && continue
            for cursor in column:(2 * column_count)
                augmented[row, cursor] -=
                    coefficient * augmented[column, cursor]
            end
        end
    end
    inverse = augmented[:, (column_count + 1):(2 * column_count)]
    input * inverse == eye_exact(row_count) ||
        reject("decomposition inverse failed exact replay")
    inverse
end

"""Build complete inclusion and dual-projection bases for every channel."""
function _matrix_channel_bases(
        labels, unit, representations, generators)
    unit_representation = representations[unit]
    all(size(unit_representation[generator]) == (1, 1) &&
        unit_representation[generator][1, 1] == Q(1)
        for generator in generators) ||
        reject("declared unit representation is not strictly trivial")

    fusion = Dict{NTuple{3,String},Int}()
    inclusions = Dict{
        NTuple{3,String},Vector{Matrix{Nemo.QQBarFieldElem}}}()
    for left in labels, right in labels, target in labels
        basis = if left == unit || right == unit
            expected = left == unit ? right : left
            target == expected ? [eye_exact(size(
                representations[target][first(generators)], 1))] :
                Matrix{Nemo.QQBarFieldElem}[]
        else
            _intertwiner_basis(
                representations[left], representations[right],
                representations[target], generators)
        end
        isempty(basis) && continue
        fusion[(left, right, target)] = length(basis)
        inclusions[(left, right, target)] = basis
    end

    projections = Dict{
        NTuple{3,String},Vector{Matrix{Nemo.QQBarFieldElem}}}()
    for left in labels, right in labels
        left_dimension = size(
            representations[left][first(generators)], 1)
        right_dimension = size(
            representations[right][first(generators)], 1)
        tensor_dimension = left_dimension * right_dimension
        columns = Matrix{Nemo.QQBarFieldElem}[]
        channel_order = Tuple{String,Int,Int}[]
        for target in labels
            target_dimension = size(
                representations[target][first(generators)], 1)
            for (alpha, inclusion) in enumerate(
                    get(inclusions, (left, right, target),
                        Matrix{Nemo.QQBarFieldElem}[]))
                push!(columns, inclusion)
                push!(channel_order, (target, alpha, target_dimension))
            end
        end
        sum(size(column, 2) for column in columns) == tensor_dimension ||
            reject("fusion dimensions do not close")
        decomposition = hcat(columns...)
        size(decomposition) == (tensor_dimension, tensor_dimension) ||
            reject("channel decomposition shape changed")
        inverse = _inverse_exact(decomposition)
        offset = 1
        for (target, alpha, target_dimension) in channel_order
            key = (left, right, target)
            blocks = get!(
                projections, key,
                Matrix{Nemo.QQBarFieldElem}[])
            length(blocks) == alpha - 1 ||
                reject("projection basis order changed")
            push!(blocks, inverse[
                offset:(offset + target_dimension - 1), :])
            offset += target_dimension
        end
        offset == tensor_dimension + 1 ||
            reject("projection channel accounting changed")
    end

    for left in labels, right in labels, target in labels
        multiplicity = get(fusion, (left, right, target), 0)
        length(get(
            projections, (left, right, target),
            Matrix{Nemo.QQBarFieldElem}[])) == multiplicity ||
            reject("inclusion/projection multiplicities differ")
        get(fusion, (unit, left, target), 0) ==
            (left == target ? 1 : 0) ||
            reject("left unit fusion changed")
        get(fusion, (left, unit, target), 0) ==
            (left == target ? 1 : 0) ||
            reject("right unit fusion changed")
    end
    fusion, inclusions, projections
end

"""Construct complete matrix-valued N/F/R tables without dropping multiplicity."""
function construct_matrix_category(
        family;
        ring = "finite-group-representation-ring",
        category = "finite-group-representation-category")
    labels = family.labels
    unit = family.unit
    representations = family.representations
    generators = family.generators
    _validate_representation_family(
        labels, unit, representations, generators, family.group_order)
    fusion, _inclusions, projections = _matrix_channel_bases(
        labels, unit, representations, generators)

    fblocks = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},Nemo.QQBarFieldElem}}()
    nonunit = [label for label in labels if label != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels
        left_paths = Tuple{
            String,Int,Int,Matrix{Nemo.QQBarFieldElem}}[]
        right_paths = Tuple{
            String,Int,Int,Matrix{Nemo.QQBarFieldElem}}[]
        c_dimension = size(
            representations[c][first(generators)], 1)
        a_dimension = size(
            representations[a][first(generators)], 1)
        for e in labels
            for (alpha, first_map) in enumerate(get(
                    projections, (a, b, e),
                    Matrix{Nemo.QQBarFieldElem}[]))
                for (beta, second_map) in enumerate(get(
                        projections, (e, c, d),
                        Matrix{Nemo.QQBarFieldElem}[]))
                    push!(left_paths, (
                        e, alpha, beta,
                        second_map * kron(
                            first_map, eye_exact(c_dimension))))
                end
            end
        end
        for f in labels
            for (gamma, first_map) in enumerate(get(
                    projections, (b, c, f),
                    Matrix{Nemo.QQBarFieldElem}[]))
                for (delta, second_map) in enumerate(get(
                        projections, (a, f, d),
                        Matrix{Nemo.QQBarFieldElem}[]))
                    push!(right_paths, (
                        f, gamma, delta,
                        second_map * kron(
                            eye_exact(a_dimension), first_map)))
                end
            end
        end
        isempty(left_paths) && isempty(right_paths) && continue
        length(left_paths) == length(right_paths) ||
            reject("triple-tensor path dimensions differ")
        right_basis = hcat([vec(path[4]) for path in right_paths]...)
        for (e, alpha, beta, left_map) in left_paths
            coefficients = _solve_columns(right_basis, vec(left_map))
            for (index, (f, gamma, delta, _right_map)) in
                    enumerate(right_paths)
                block = get!(
                    fblocks, (a, b, c, d, e, f),
                    Dict{NTuple{4,Int},Nemo.QQBarFieldElem}())
                key = (alpha, beta, gamma, delta)
                haskey(block, key) &&
                    reject("matrix F coordinate was emitted twice")
                block[key] = coefficients[index]
            end
        end
    end

    rblocks = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},Nemo.QQBarFieldElem}}()
    for a in nonunit, b in nonunit, c in labels
        multiplicity = get(fusion, (a, b, c), 0)
        multiplicity == 0 && continue
        get(fusion, (b, a, c), 0) == multiplicity ||
            reject("symmetric channel multiplicities differ")
        a_dimension = size(
            representations[a][first(generators)], 1)
        b_dimension = size(
            representations[b][first(generators)], 1)
        flip = _flip_matrix(a_dimension, b_dimension)
        target_maps = [
            projection * flip
            for projection in projections[(b, a, c)]]
        target_basis = hcat([vec(map) for map in target_maps]...)
        block = Dict{NTuple{2,Int},Nemo.QQBarFieldElem}()
        for (alpha, source_map) in enumerate(projections[(a, b, c)])
            coefficients = _solve_columns(target_basis, vec(source_map))
            for beta in 1:multiplicity
                block[(alpha, beta)] = coefficients[beta]
            end
        end
        rblocks[(a, b, c)] = block
    end
    for ((a, b, c), block) in rblocks
        multiplicity = get(fusion, (a, b, c), 0)
        forward = [block[(alpha, beta)]
                   for alpha in 1:multiplicity, beta in 1:multiplicity]
        reverse_block = rblocks[(b, a, c)]
        reverse = [reverse_block[(alpha, beta)]
                   for alpha in 1:multiplicity, beta in 1:multiplicity]
        forward * reverse == eye_exact(multiplicity) ||
            reject("symmetric double braiding failed exact replay")
    end

    (
        labels = labels,
        unit = unit,
        fusion = fusion,
        F = fblocks,
        R = rblocks,
        ring = ring,
        category = category,
        maximum_multiplicity = maximum(values(fusion)),
    )
end

function _check_a4_relations(representations)
    for representation in values(representations)
        r = representation[:r]
        s = representation[:s]
        identity = eye_exact(size(r, 1))
        r^3 == identity || reject("A4 order-three relation failed")
        s^2 == identity || reject("A4 order-two relation failed")
        (r * s)^3 == identity || reject("A4 product relation failed")
    end
end

"""The four exact irreducibles of A4 in one deterministic generator basis."""
function a4_irreducibles()
    omega = root_of_unity(Q, 3)
    labels = ["1", "1p", "1pp", "3"]
    representations = Dict{
        String,Dict{Symbol,Matrix{Nemo.QQBarFieldElem}}}(
        "1" => Dict(
            :r => fill(Q(1), 1, 1),
            :s => fill(Q(1), 1, 1)),
        "1p" => Dict(
            :r => fill(omega, 1, 1),
            :s => fill(Q(1), 1, 1)),
        "1pp" => Dict(
            :r => fill(omega^2, 1, 1),
            :s => fill(Q(1), 1, 1)),
        "3" => Dict(
            :r => [Q(0) Q(0) Q(1);
                   Q(1) Q(0) Q(0);
                   Q(0) Q(1) Q(0)],
            :s => [Q(1) Q(0) Q(0);
                   Q(0) Q(-1) Q(0);
                   Q(0) Q(0) Q(-1)]))
    _check_a4_relations(representations)
    (
        labels = labels,
        unit = "1",
        representations = representations,
        generators = [:r, :s],
        group_order = 12,
    )
end

function _is_prime_integer(value::Int)
    value >= 2 || return false
    divisor = 2
    while divisor <= div(value, divisor)
        value % divisor == 0 && return false
        divisor += 1
    end
    true
end

function _modular_power(base::Int, exponent::Int, modulus::Int)
    result = 1
    factor = mod(base, modulus)
    remaining = exponent
    while remaining > 0
        isodd(remaining) && (result = mod(result * factor, modulus))
        factor = mod(factor * factor, modulus)
        remaining = div(remaining, 2)
    end
    result
end

function _primitive_root_prime(prime::Int)
    for candidate in 2:(prime - 1)
        Set(_modular_power(candidate, exponent, prime)
            for exponent in 0:(prime - 2)) == Set(1:(prime - 1)) &&
            return candidate
    end
    reject("prime field has no selected multiplicative generator")
end

function _affine_standard_action(prime::Int, multiplier::Int, shift::Int)
    dimension = prime - 1
    action = fill(Q(0), dimension, dimension)
    base_image = mod(shift, prime)
    for source in 1:dimension
        image = mod(multiplier * source + shift, prime)
        image != 0 && (action[image, source] += Q(1))
        base_image != 0 && (action[base_image, source] -= Q(1))
    end
    action
end

function _check_affine_prime_relations(representations, prime, generator)
    for representation in values(representations)
        translation = representation[:t]
        dilation = representation[:d]
        identity = eye_exact(size(translation, 1))
        translation^prime == identity ||
            reject("affine translation relation failed")
        dilation^(prime - 1) == identity ||
            reject("affine dilation relation failed")
        dilation * translation * dilation^(prime - 2) ==
            translation^generator ||
            reject("affine semidirect relation failed")
    end
end

"""Explicit irreducibles of Aff_1(F_p) for one odd prime `p`."""
function affine_prime_irreducibles(prime::Int)
    prime >= 3 && _is_prime_integer(prime) ||
        reject("affine constructor requires an odd prime")
    generator = _primitive_root_prime(prime)
    root = root_of_unity(Q, prime - 1)
    labels = ["x$index" for index in 0:(prime - 2)]
    representations = Dict{
        String,Dict{Symbol,Matrix{Nemo.QQBarFieldElem}}}()
    for index in 0:(prime - 2)
        representations["x$index"] = Dict(
            :t => fill(Q(1), 1, 1),
            :d => fill(root^index, 1, 1))
    end
    push!(labels, "rho")
    representations["rho"] = Dict(
        :t => _affine_standard_action(prime, 1, 1),
        :d => _affine_standard_action(prime, generator, 0))
    _check_affine_prime_relations(representations, prime, generator)
    (
        labels = labels,
        unit = "x0",
        representations = representations,
        generators = [:t, :d],
        group_order = prime * (prime - 1),
        field_order = prime,
        multiplicative_generator = generator,
    )
end

function _check_dihedral_relations(representations, n)
    for representation in values(representations)
        r = representation[:r]
        s = representation[:s]
        identity = eye_exact(size(r, 1))
        r^n == identity || reject("dihedral rotation relation failed")
        s^2 == identity || reject("dihedral reflection relation failed")
        s * r * s * r == identity ||
            reject("dihedral conjugation relation failed")
    end
end

"""Explicit irreducibles of the order-`2n` dihedral group."""
function dihedral_irreducibles(n::Int)
    n >= 3 || reject("dihedral rotation order is too small")
    zeta = root_of_unity(Q, n)
    representations = Dict{String,Dict{Symbol,Matrix{Nemo.QQBarFieldElem}}}()
    labels = String[]
    if isodd(n)
        append!(labels, ["1", "e"])
        representations["1"] = Dict(:r => fill(Q(1), 1, 1),
                                    :s => fill(Q(1), 1, 1))
        representations["e"] = Dict(:r => fill(Q(1), 1, 1),
                                    :s => fill(Q(-1), 1, 1))
        indices = 1:div(n - 1, 2)
    else
        append!(labels, ["x00", "x01", "x10", "x11"])
        for a in 0:1, b in 0:1
            label = "x$(a)$(b)"
            representations[label] = Dict(
                :r => fill(Q((-1)^a), 1, 1),
                :s => fill(Q((-1)^b), 1, 1))
        end
        indices = 1:(div(n, 2) - 1)
    end
    for index in indices
        label = "r$index"
        push!(labels, label)
        value = zeta^index
        representations[label] = Dict(
            :r => [value Q(0); Q(0) inv(value)],
            :s => [Q(0) Q(1); Q(1) Q(0)])
    end
    _check_dihedral_relations(representations, n)
    (
        labels = labels,
        unit = isodd(n) ? "1" : "x00",
        representations = representations,
        generators = [:r, :s],
        group_order = 2 * n,
    )
end

function _check_dicyclic_relations(representations, n)
    for representation in values(representations)
        a = representation[:a]
        x = representation[:x]
        identity = eye_exact(size(a, 1))
        a^(2 * n) == identity || reject("dicyclic rotation relation failed")
        x^2 == a^n || reject("dicyclic square relation failed")
        x * a == a^(2 * n - 1) * x ||
            reject("dicyclic conjugation relation failed")
    end
end

"""Explicit irreducibles of the order-`4n` dicyclic group."""
function dicyclic_irreducibles(n::Int)
    n >= 2 || reject("dicyclic parameter is too small")
    zeta = root_of_unity(Q, 2 * n)
    imaginary = root_of_unity(Q, 4)
    labels = ["x$index" for index in 0:3]
    representations = Dict{String,Dict{Symbol,Matrix{Nemo.QQBarFieldElem}}}()
    for index in 0:3
        representations["x$index"] = Dict(
            :a => fill(Q((-1)^index), 1, 1),
            :x => fill(imaginary^index, 1, 1))
    end
    for index in 1:(n - 1)
        label = "r$index"
        push!(labels, label)
        value = zeta^index
        representations[label] = Dict(
            :a => [value Q(0); Q(0) inv(value)],
            :x => [Q(0) Q((-1)^index); Q(1) Q(0)])
    end
    _check_dicyclic_relations(representations, n)
    (
        labels = labels,
        unit = "x0",
        representations = representations,
        generators = [:a, :x],
        group_order = 4 * n,
    )
end

end
