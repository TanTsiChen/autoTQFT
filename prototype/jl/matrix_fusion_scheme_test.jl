#!/usr/bin/env julia
# Exact controls for the complete strict-unit matrix fusion scheme.  The
# Rep(A4) point is produced independently from finite-group representations
# and is first admitted by the matrix verifier; this suite then evaluates
# every symbolic pentagon, invertibility, and rigidity generator at that
# point.

include(joinpath(
    @__DIR__, "src", "MatrixFusionScheme.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .MatrixFusionScheme
using .Verify
using Nemo
using Test
import Singular, JSON

const Q = Nemo.QQBarField()
const FIXTURE = joinpath(
    @__DIR__, "..", "fixtures",
    "mult_control_a4.spec.json")

function evaluate_polynomial(polynomial, values)
    result = Q(0)
    for (exponents, raw_coefficient) in zip(
            Singular.exponent_vectors(polynomial),
            Singular.coefficients(polynomial))
        coefficient = Q(Nemo.QQ(
            Rational{BigInt}(
                Singular.QQ(raw_coefficient))))
        term = coefficient
        for (index, exponent) in enumerate(exponents)
            exponent == 0 && continue
            term *= values[index]^exponent
        end
        result += term
    end
    result
end

function exact_parent_assignment(
        scheme, labels, unit, Nd, FM)
    f_values = Dict{MatrixFKey,QQBarFieldElem}(
        key => FM[key[1]][key[2]]
        for key in scheme.f_keys)
    inverse_values =
        Dict{MatrixInverseKey,QQBarFieldElem}()
    for block in scheme.associator_blocks
        a, b, c, d = block.key
        associator = matrix(
            Q,
            [FM[(a, b, c, d, row[1], col[1])][
                 (row[2], row[3], col[2], col[3])]
             for row in block.rows,
                 col in block.cols])
        inverse = inv(associator)
        for (col_index, col) in
                enumerate(block.cols),
            (row_index, row) in
                enumerate(block.rows)
            inverse_values[(block.key, col, row)] =
                inverse[col_index, row_index]
        end
    end

    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    bubble_inverse_values =
        Dict{String,QQBarFieldElem}()
    for a in labels
        a == unit && continue
        dual = only(
            b for b in labels
            if Nv(a, b, unit) == 1)
        bubble = FM[(
            a, dual, a, a, unit, unit)][
            (1, 1, 1, 1)]
        bubble_inverse_values[a] = inv(bubble)
    end

    values = QQBarFieldElem[]
    for descriptor in
            scheme.coordinate_descriptors
        kind, key = descriptor
        if kind == :F
            push!(values, f_values[key])
        elseif kind == :inverse
            push!(values, inverse_values[key])
        elseif kind == :bubble_inverse
            push!(
                values,
                bubble_inverse_values[key])
        elseif kind == :algebraic_anchor
            push!(values, Q(0))
        else
            error("unknown scheme coordinate kind $kind")
        end
    end
    (
        values = values,
        f_values = f_values,
        inverse_values = inverse_values,
        bubble_inverse_values =
            bubble_inverse_values)
end

function all_zero(generators, values)
    all(
        iszero(evaluate_polynomial(generator, values))
        for generator in generators)
end

@testset "multiplicity-free contraction embedding" for rank in 1:4,
    row in JSON.parsefile(joinpath(@__DIR__, "../../rings/rings_rank$rank.json"))["replay"]["rings"],
    labels in (string.(1:rank), reverse(string.(1:rank)))
    # Compare the entire scalar ideal with the independent matrix contraction,
    # including unit relocation in the ordered labels and all retained rings.
    # This is equation generation, not a rank-four categorification search.
    unit = "1"
    Nd = Dict((string(r[1]), string(r[2]), string(r[3])) => Int(r[4]) for r in row["N"])
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    scalar_keys =
        Solve.pentagon_keys(labels, unit, Nc)
    matrix_keys =
        MatrixFusionScheme.matrix_f_keys(
            labels, unit, Nd)
    @test matrix_keys == [
        (key, (1, 1, 1, 1))
        for key in scalar_keys]

    ring, variables = Singular.polynomial_ring(
        Singular.QQ,
        ["x$i" for i in 1:max(length(scalar_keys), 1)])
    matrix_coordinates = Dict(
        matrix_keys[index] => variables[index]
        for index in eachindex(matrix_keys))
    matrix_system =
        MatrixFusionScheme._matrix_pentagon_gens(
            labels, unit, Nd, matrix_coordinates,
            zero(ring), one(ring))
    _, scalar_generators = Solve._pentagon_gens(
        labels, unit, Nc, scalar_keys, Int[],
        variables, zero(ring), one(ring))
    @test Set(matrix_system.generators) ==
          Set(scalar_generators)
end

@testset "zero-coordinate fusion scheme is a point" begin
    labels = ["1"]
    Nd = Dict(("1", "1", "1") => 1)
    scheme = MatrixFusionScheme.matrix_fusion_scheme(
        labels, "1", Nd)
    @test scheme.metadata.no_configured_truncation
    @test scheme.metadata.scientific_variable_count == 0
    @test scheme.metadata.ambient_variable_count == 1
    @test scheme.metadata.algebraic_anchor_equation_count ==
          1
    @test all_zero(scheme.generators, [Q(0)])
    @test !all_zero(scheme.generators, [Q(1)])
end

@testset "complete Rep(A4) fusion scheme" begin
    @test Verify.verify_fusion_category_v2(FIXTURE)[1] ==
          :PROVED
    labels, unit, Nd, FM, _ =
        Verify.load_spec_v2(FIXTURE)
    scheme = MatrixFusionScheme.matrix_fusion_scheme(
        labels, unit, Nd)

    fixture_f_keys = Set(
        (base, indices)
        for (base, block) in FM
        for indices in keys(block))
    @test Set(scheme.f_keys) == fixture_f_keys
    @test scheme.metadata.no_configured_truncation
    @test scheme.metadata.f_variable_count == 123
    @test scheme.metadata.inverse_variable_count == 123
    @test scheme.metadata.bubble_inverse_variable_count == 3
    @test scheme.metadata.scientific_variable_count == 249
    @test scheme.metadata.associator_block_count == 48
    @test scheme.metadata.pentagon_equation_count == 1250
    @test scheme.metadata.inverse_equation_count == 208
    @test scheme.metadata.rigidity_equation_count == 3
    @test length(scheme.pentagon_descriptors) ==
          length(scheme.pentagon_generators)
    @test length(scheme.inverse_descriptors) ==
          length(scheme.inverse_generators)

    assignment = exact_parent_assignment(
        scheme, labels, unit, Nd, FM)
    @test length(assignment.values) ==
          length(scheme.variables)
    @test all_zero(
        scheme.pentagon_generators,
        assignment.values)
    @test all_zero(
        scheme.inverse_generators,
        assignment.values)
    @test all_zero(
        scheme.rigidity_generators,
        assignment.values)
    @test all_zero(
        scheme.generators, assignment.values)

    # A known nontrivial multiplicity-two coordinate participates in the
    # pentagon ideal.  Perturbing it must be visible before any quotient or
    # gauge choice is considered.
    mutated = copy(assignment.values)
    sensitive_key = (
        ("3", "3", "3", "3", "3", "3"),
        (1, 1, 1, 1))
    sensitive_index = findfirst(
        ==((:F, sensitive_key)),
        scheme.coordinate_descriptors)
    @test sensitive_index !== nothing
    mutated[sensitive_index] += Q(1)
    @test !all_zero(
        scheme.pentagon_generators, mutated)

    # Destroying a complete associator block cannot survive the explicit
    # inverse equations, including for the largest path space in this control.
    largest_block = scheme.associator_blocks[
        argmax([
            block.dimension
            for block in scheme.associator_blocks])]
    @test largest_block.dimension == 7
    singular = copy(assignment.values)
    for (index, descriptor) in enumerate(
            scheme.coordinate_descriptors)
        kind, key = descriptor
        if kind == :F && key[1][1:4] ==
                         largest_block.key
            singular[index] = Q(0)
        end
    end
    @test !all_zero(
        scheme.inverse_generators, singular)

    # Rigidity is a separate open condition.  It remains mechanically present
    # even though this exact parent already has invertible associators.
    no_rigidity = copy(assignment.values)
    bubble_inverse_index = findfirst(
        ==((:bubble_inverse, "3")),
        scheme.coordinate_descriptors)
    @test bubble_inverse_index !== nothing
    no_rigidity[bubble_inverse_index] = Q(0)
    @test !all_zero(
        scheme.rigidity_generators, no_rigidity)
end

@testset "untrusted ring input fails before construction" begin
    bad_N = Dict(
        ("1", "1", "1") => 1,
        ("1", "x", "x") => 1,
        ("x", "1", "x") => 1)
    @test_throws ArgumentError MatrixFusionScheme.matrix_fusion_scheme(
        ["1", "x"], "1", bad_N)
end

@testset "unaddressable multiplicity is capability-only" begin
    n = BigInt(typemax(Int)) + 1
    valid_but_unaddressable = Dict(
        ("1", "1", "1") => BigInt(1),
        ("1", "x", "x") => BigInt(1),
        ("x", "1", "x") => BigInt(1),
        ("x", "x", "1") => BigInt(1),
        ("x", "x", "x") => n)
    @test Verify.verify_based_ring(
              ["1", "x"], "1",
              valid_but_unaddressable)[1] == :PROVED
    @test_throws MatrixFusionScheme.Verify.VerifierCapabilityError MatrixFusionScheme.matrix_fusion_scheme(
        ["1", "x"], "1",
        valid_but_unaddressable)
end

function artifact_coordinate(row)
    kind = row["kind"]
    kind == "F" && return (:F, (Tuple(row["base"]), Tuple(row["indices"])))
    kind == "associator_inverse" && return (:inverse, (
        Tuple(row["block"]), Tuple(row["column_path"]), Tuple(row["row_path"])))
    kind == "duality_bubble_inverse" && return (:bubble_inverse, row["label"])
    kind == "zero_coordinate_anchor" && return (:algebraic_anchor, nothing)
    error("unknown artifact coordinate")
end

function artifact_polynomial(row, scheme)
    result = zero(scheme.ring)
    for term in row["terms"]
        numerator, denominator = BigInt.(term["coefficient"])
        value = scheme.ring(Singular.QQ(numerator) / Singular.QQ(denominator))
        for (index, exponent) in term["monomial"]
            value *= scheme.variables[Int(index)]^Int(exponent)
        end
        result += value
    end
    result
end

# This is a direct independent mathematical comparison, not another artifact
# producer or same-code replay. The pure-Python owner checks the exact JSON,
# digests and proposal-only envelope; the native kernel reconstructs every
# coordinate, polynomial and finite path from N alone.
function test_common_source(artifact; ordering=:degrevlex)
    payload = artifact["based_ring"]["canonical_identity"]["payload"]
    labels, unit = String.(payload["labels"]), String(payload["unit"])
    Nd = Dict((String(a), String(b), String(c)) => BigInt(n)
        for (a, b, c, n) in payload["N"])
    scheme = MatrixFusionScheme.matrix_fusion_scheme(labels, unit, Nd; ordering)
    source, gauge = artifact["source_scheme"], artifact["gauge_action"]
    @test artifact["product_authority"] === false
    @test source["rules"]["configured_truncation"] === false
    @test artifact_coordinate.(source["coordinates"]) == scheme.coordinate_descriptors
    metadata = Dict(String(k) => v for (k, v) in pairs(scheme.metadata))
    metadata["configured_truncation"] = !pop!(metadata, "no_configured_truncation")
    @test source["metadata"] == metadata
    families = source["equation_families"]
    @test [row["name"] for row in families] ==
        ["pentagon", "associator_inverse", "rigidity", "algebraic_anchor"]
    @test source["complete_equation_count"] == length(scheme.generators)
    for (family, prefix) in zip(families, (:pentagon, :inverse, :rigidity, :anchor))
        generators = getproperty(scheme, Symbol(prefix, :_generators))
        descriptors = getproperty(scheme, Symbol(prefix, :_descriptors))
        @test family["count"] == length(generators) == length(descriptors)
        @test length(family["polynomials"]) == length(generators)
        @test length(family["descriptors"]) == length(descriptors)
        @test [artifact_polynomial(row, scheme) for row in family["polynomials"]] == generators
        for (row, descriptor) in zip(family["descriptors"], descriptors)
            expected = Dict(String(k) => (v isa Tuple ? collect(v) : v)
                for (k, v) in pairs(descriptor))
            actual = if prefix == :pentagon
                merge(row["labels"], row["indices"])
            elseif prefix == :inverse
                renamed = Dict("row_path" => "row", "target_row_path" => "target_row",
                    "column_path" => "col", "target_column_path" => "target_col")
                Dict(get(renamed, k, k) => v for (k, v) in row)
            else
                row
            end
            @test actual == expected
        end
    end
    blocks = [Dict("block" => collect(block.key), "dimension" => block.dimension,
        "left_paths" => collect.(block.rows), "right_paths" => collect.(block.cols))
        for block in scheme.associator_blocks]
    @test source["associator_blocks"] == blocks
    @test gauge["associator_action_blocks"] == blocks
    factors = [Dict("vertex" => [a, b, c], "dimension" => Nd[(a, b, c)])
        for a in labels for b in labels for c in labels if get(Nd, (a, b, c), 0) > 0]
    @test gauge["full_product_gl_factors"] == factors
    @test gauge["strict_unit_variable_factors"] ==
        filter(f -> !(unit in f["vertex"][1:2]), factors)
    @test gauge["strict_unit_fixed_identity_factors"] ==
        filter(f -> unit in f["vertex"][1:2], factors)
    @test gauge["theorem_hypotheses_verified_by_this_artifact"] === false
    @test gauge["negative_orbit_decision_available"] === false
    @test "NO_STRICT_UNIT_FULL_G_THEOREM_BRIDGE_VERIFIED" in artifact["limitations"]
    nothing
end

@testset "independent complete common-source artifact" begin
    artifact = Verify.SpecIO.parse_exact_json(read(joinpath(
        @__DIR__, "..", "fixtures", "matrix_fusion_scheme_a4.artifact.proposal.json"), String))
    test_common_source(artifact)
    test_common_source(artifact; ordering=:lex)
    # Additional complete Python-produced inputs can exercise this same check
    # during an explicitly selected qualification, without a second CLI owner.
    for filename in ARGS
        println("MATRIX_COMMON_SOURCE_STARTED ", basename(filename)); flush(stdout)
        test_common_source(Verify.SpecIO.parse_exact_json(read(filename, String)))
        println("MATRIX_COMMON_SOURCE_RETURNED ", basename(filename)); flush(stdout)
    end
end

println("MATRIX FUSION SCHEME TESTS PASS")
