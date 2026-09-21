"""Exact strict-unit fusion scheme for arbitrary fusion multiplicities.

For fixed based-ring data, this module constructs the complete matrix
pentagon scheme over QQ.  Every non-unit associator entry is an independent
coordinate.  Associator invertibility is represented without determinant
expansion by adjoining a full inverse matrix and imposing both inverse
identities.  Rigidity is represented by adjoining the inverse of every
duality bubble.  These auxiliary coordinates are uniquely determined, so the
result is isomorphic to the determinant- and bubble-localized F-coordinate
scheme; they are not a truncation or a gauge slice.

This is a common exact foundation for the still-open D3.4 quotient
presentations.  Constructing this scheme neither solves it nor certifies its
geometric quotient.
"""
module MatrixFusionScheme

include(joinpath(@__DIR__, "Verify.jl"))
using .Verify
import Nemo

export MatrixFKey, MatrixInverseKey,
       matrix_f_keys, matrix_associator_blocks,
       matrix_fusion_scheme

const FBaseKey = NTuple{6,String}
const FIndexKey = NTuple{4,Int}
const MatrixFKey = Tuple{FBaseKey,FIndexKey}
const AssociatorKey = NTuple{4,String}
const PathKey = Tuple{String,Int,Int}
const MatrixInverseKey =
    Tuple{AssociatorKey,PathKey,PathKey}

function _validated_input(labels, unit, Nd)
    verdict = Verify.verify_based_ring(labels, unit, Nd)
    verdict[1] == :PROVED ||
        throw(ArgumentError(
            "matrix fusion scheme requires a proved based ring: " *
            verdict[2]))
    canonical_labels = String[label for label in labels]
    canonical_N = Dict{NTuple{3,String},Int}()
    for (raw_key, raw_value) in Nd
        raw_value <= typemax(Int) ||
            throw(Verify.VerifierCapabilityError(
                "fusion multiplicity at $(raw_key) is outside the " *
                "addressable matrix-index range; the scheme is unresolved, " *
                "not mathematically rejected"))
        key = (
            String(raw_key[1]), String(raw_key[2]),
            String(raw_key[3]))
        canonical_N[key] = Int(raw_value)
    end
    canonical_labels, String(unit), canonical_N
end

function _associator_blocks(labels, unit, Nd)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    nonunit = [label for label in labels if label != unit]
    blocks = NamedTuple[]
    for a in nonunit, b in nonunit, c in nonunit, d in labels
        rows = PathKey[
            (e, al, be)
            for e in labels
            for al in 1:Nv(a, b, e)
            for be in 1:Nv(e, c, d)]
        cols = PathKey[
            (f, ga, de)
            for f in labels
            for ga in 1:Nv(b, c, f)
            for de in 1:Nv(a, f, d)]
        length(rows) == length(cols) ||
            throw(ArgumentError(
                "fusion associativity gives unequal path-space dimensions " *
                "for F^{$a,$b,$c}_$d"))
        isempty(rows) && continue
        push!(
            blocks,
            (key = (a, b, c, d),
             rows = rows,
             cols = cols,
             dimension = length(rows)))
    end
    blocks
end

"""All non-unit matrix F-entry keys, in deterministic full-block order."""
function matrix_f_keys(labels, unit, Nd)
    canonical_labels, canonical_unit, canonical_N =
        _validated_input(labels, unit, Nd)
    blocks = _associator_blocks(
        canonical_labels, canonical_unit, canonical_N)
    MatrixFKey[
        ((block.key[1], block.key[2], block.key[3], block.key[4],
          row[1], col[1]),
         (row[2], row[3], col[2], col[3]))
        for block in blocks
        for row in block.rows
        for col in block.cols]
end

"""Every nonzero non-unit associator block and its complete path bases."""
function matrix_associator_blocks(labels, unit, Nd)
    canonical_labels, canonical_unit, canonical_N =
        _validated_input(labels, unit, Nd)
    _associator_blocks(
        canonical_labels, canonical_unit, canonical_N)
end

function _matrix_f_accessor(labels, unit, Nd, coordinates, Z, O)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 && Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 && Nv(a, f, d) > 0
    function FMel(
            a, b, c, d, e, f,
            al, be, ga, de)
        allowed(a, b, c, d, e, f) || return Z
        a == unit &&
            return (
                e == b && f == d && be == ga) ? O : Z
        b == unit &&
            return (
                e == a && f == c && be == de) ? O : Z
        c == unit &&
            return (
                e == d && f == b && al == de) ? O : Z
        key = (
            (a, b, c, d, e, f),
            (al, be, ga, de))
        haskey(coordinates, key) ||
            throw(ArgumentError(
                "missing non-unit matrix F coordinate $key"))
        coordinates[key]
    end
    FMel
end

"""Backend-generic complete matrix-pentagon contraction.

`coordinates`, `Z`, and `O` select the exact polynomial backend.  Exact
duplicate residuals and tautological zero residuals are removed; this changes
neither the generated ideal nor the equation locus.  The retained descriptor
is the first deterministic occurrence of each residual.
"""
function _matrix_pentagon_gens(
        labels, unit, Nd, coordinates, Z, O)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    Nc(a, b, c) = Nv(a, b, c) > 0
    FMel = _matrix_f_accessor(
        labels, unit, Nd, coordinates, Z, O)
    generators = typeof(Z)[]
    descriptors = Any[]
    seen = Set{typeof(Z)}()
    for a in labels, b in labels, c in labels,
        d in labels, e in labels, f in labels
        Nc(a, b, f) || continue
        for g in labels
            Nc(g, d, e) || continue
            for k in labels
                Nc(a, k, e) || continue
                for l in labels
                    Nc(c, d, l) || continue
                    for m1 in 1:Nv(a, b, f),
                        m2 in 1:Nv(f, c, g),
                        m3 in 1:Nv(g, d, e),
                        n1 in 1:Nv(c, d, l),
                        r1 in 1:Nv(b, l, k),
                        r2 in 1:Nv(a, k, e)
                        lhs = Z
                        for n2 in 1:Nv(f, l, e)
                            lhs +=
                                FMel(
                                    f, c, d, e, g, l,
                                    m2, m3, n1, n2) *
                                FMel(
                                    a, b, l, e, f, k,
                                    m1, n2, r1, r2)
                        end
                        rhs = Z
                        for h in labels
                            for s1 in 1:Nv(b, c, h),
                                s2 in 1:Nv(a, h, g),
                                t1 in 1:Nv(h, d, k)
                                rhs +=
                                    FMel(
                                        a, b, c, g, f, h,
                                        m1, m2, s1, s2) *
                                    FMel(
                                        a, h, d, e, g, k,
                                        s2, m3, t1, r2) *
                                    FMel(
                                        b, c, d, k, h, l,
                                        s1, t1, n1, r1)
                            end
                        end
                        residual = lhs - rhs
                        if !iszero(residual) &&
                           !(residual in seen)
                            push!(seen, residual)
                            push!(generators, residual)
                            push!(
                                descriptors,
                                (a = a, b = b, c = c,
                                 d = d, e = e, f = f,
                                 g = g, k = k, l = l,
                                 m1 = m1, m2 = m2,
                                 m3 = m3, n1 = n1,
                                 r1 = r1, r2 = r2))
                        end
                    end
                end
            end
        end
    end
    (f_element = FMel,
     generators = generators,
     descriptors = descriptors)
end

function _push_unique!(
        generators, descriptors, seen,
        residual, descriptor)
    iszero(residual) && return
    residual in seen && return
    push!(seen, residual)
    push!(generators, residual)
    push!(descriptors, descriptor)
end

"""Construct the complete strict-unit matrix fusion scheme over QQ.

The returned Nemo/FLINT generators are partitioned into pentagon, two-sided associator
inverse, rigidity-bubble inverse, and (only for the zero-coordinate trivial
case) algebraic-anchor equations.  No configured rank, multiplicity, degree,
term, equation, runtime, or memory cap is applied.  Fusion multiplicities
outside the host's addressable matrix-index type make construction unavailable
through an explicit capability residual; they are never clipped to a smaller
scheme and never receive a mathematical rejection.
"""
function matrix_fusion_scheme(
        labels, unit, Nd;
        ordering = :degrevlex)
    canonical_labels, canonical_unit, canonical_N =
        _validated_input(labels, unit, Nd)
    blocks = _associator_blocks(
        canonical_labels, canonical_unit, canonical_N)
    fkeys = MatrixFKey[
        ((block.key[1], block.key[2], block.key[3], block.key[4],
          row[1], col[1]),
         (row[2], row[3], col[2], col[3]))
        for block in blocks
        for row in block.rows
        for col in block.cols]
    inverse_keys = MatrixInverseKey[
        (block.key, col, row)
        for block in blocks
        for col in block.cols
        for row in block.rows]
    bubble_keys = String[
        label for label in canonical_labels
        if label != canonical_unit]

    scientific_variable_count =
        length(fkeys) + length(inverse_keys) +
        length(bubble_keys)
    uses_algebraic_anchor = scientific_variable_count == 0
    variable_names = String[]
    append!(
        variable_names,
        ["f$i" for i in eachindex(fkeys)])
    append!(
        variable_names,
        ["j$i" for i in eachindex(inverse_keys)])
    append!(
        variable_names,
        ["q$i" for i in eachindex(bubble_keys)])
    uses_algebraic_anchor && push!(
        variable_names, "algebraic_anchor")

    ring, variables = Nemo.polynomial_ring(
        Nemo.QQ, variable_names;
        internal_ordering = ordering)
    cursor = 1
    f_variables = Dict{MatrixFKey,Any}()
    for key in fkeys
        f_variables[key] = variables[cursor]
        cursor += 1
    end
    inverse_variables = Dict{MatrixInverseKey,Any}()
    for key in inverse_keys
        inverse_variables[key] = variables[cursor]
        cursor += 1
    end
    bubble_inverse_variables = Dict{String,Any}()
    for key in bubble_keys
        bubble_inverse_variables[key] =
            variables[cursor]
        cursor += 1
    end

    Z, O = zero(ring), one(ring)
    pentagon = _matrix_pentagon_gens(
        canonical_labels, canonical_unit, canonical_N,
        f_variables, Z, O)
    FMel = pentagon.f_element

    inverse_generators = typeof(Z)[]
    inverse_descriptors = Any[]
    inverse_seen = Set{typeof(Z)}()
    for block in blocks
        n = block.dimension
        a, b, c, d = block.key
        function A(row_index, col_index)
            row = block.rows[row_index]
            col = block.cols[col_index]
            FMel(
                a, b, c, d, row[1], col[1],
                row[2], row[3], col[2], col[3])
        end
        B(col_index, row_index) =
            inverse_variables[(
                block.key,
                block.cols[col_index],
                block.rows[row_index])]
        for row_index in 1:n, target_row in 1:n
            residual = Z
            for col_index in 1:n
                residual +=
                    A(row_index, col_index) *
                    B(col_index, target_row)
            end
            row_index == target_row &&
                (residual -= O)
            _push_unique!(
                inverse_generators,
                inverse_descriptors,
                inverse_seen,
                residual,
                (side = "F_times_inverse",
                 block = block.key,
                 row = block.rows[row_index],
                 target_row =
                    block.rows[target_row]))
        end
        for col_index in 1:n, target_col in 1:n
            residual = Z
            for row_index in 1:n
                residual +=
                    B(col_index, row_index) *
                    A(row_index, target_col)
            end
            col_index == target_col &&
                (residual -= O)
            _push_unique!(
                inverse_generators,
                inverse_descriptors,
                inverse_seen,
                residual,
                (side = "inverse_times_F",
                 block = block.key,
                 col = block.cols[col_index],
                 target_col =
                    block.cols[target_col]))
        end
    end

    Nv(a, b, c) =
        get(canonical_N, (a, b, c), 0)
    rigidity_generators = typeof(Z)[]
    rigidity_descriptors = Any[]
    for a in bubble_keys
        duals = String[
            b for b in canonical_labels
            if Nv(a, b, canonical_unit) == 1]
        length(duals) == 1 ||
            throw(ArgumentError(
                "proved based ring lost the unique dual of $a"))
        dual = only(duals)
        bubble = FMel(
            a, dual, a, a,
            canonical_unit, canonical_unit,
            1, 1, 1, 1)
        push!(
            rigidity_generators,
            bubble_inverse_variables[a] * bubble - O)
        push!(
            rigidity_descriptors,
            (label = a, dual = dual))
    end

    anchor_generators = typeof(Z)[]
    anchor_descriptors = Any[]
    if uses_algebraic_anchor
        push!(anchor_generators, variables[1])
        push!(
            anchor_descriptors,
            (meaning =
                 "zero-coordinate scheme anchor equals zero",))
    end

    generators = typeof(Z)[]
    append!(generators, pentagon.generators)
    append!(generators, inverse_generators)
    append!(generators, rigidity_generators)
    append!(generators, anchor_generators)

    coordinate_descriptors = Any[]
    append!(
        coordinate_descriptors,
        [(:F, key) for key in fkeys])
    append!(
        coordinate_descriptors,
        [(:inverse, key) for key in inverse_keys])
    append!(
        coordinate_descriptors,
        [(:bubble_inverse, key)
         for key in bubble_keys])
    uses_algebraic_anchor &&
        push!(
            coordinate_descriptors,
            (:algebraic_anchor, nothing))

    metadata = (
        base_field = "QQ",
        convention = "strict-unit matrix associator",
        localization_encoding =
            "two-sided explicit associator inverses and " *
            "explicit duality-bubble inverses",
        no_configured_truncation = true,
        addressability =
            "host Int path indices; unaddressable input is a capability residual, never a mathematical rejection",
        scientific_variable_count =
            scientific_variable_count,
        ambient_variable_count = length(variables),
        f_variable_count = length(fkeys),
        inverse_variable_count =
            length(inverse_keys),
        bubble_inverse_variable_count =
            length(bubble_keys),
        associator_block_count = length(blocks),
        pentagon_equation_count =
            length(pentagon.generators),
        inverse_equation_count =
            length(inverse_generators),
        rigidity_equation_count =
            length(rigidity_generators),
        algebraic_anchor_equation_count =
            length(anchor_generators))

    (
        ring = ring,
        variables = variables,
        coordinate_descriptors =
            coordinate_descriptors,
        f_keys = fkeys,
        f_variables = f_variables,
        inverse_keys = inverse_keys,
        inverse_variables = inverse_variables,
        bubble_inverse_variables =
            bubble_inverse_variables,
        associator_blocks = blocks,
        f_element = FMel,
        pentagon_generators =
            pentagon.generators,
        pentagon_descriptors =
            pentagon.descriptors,
        inverse_generators = inverse_generators,
        inverse_descriptors =
            inverse_descriptors,
        rigidity_generators =
            rigidity_generators,
        rigidity_descriptors =
            rigidity_descriptors,
        anchor_generators = anchor_generators,
        anchor_descriptors =
            anchor_descriptors,
        generators = generators,
        metadata = metadata)
end

end
