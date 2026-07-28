#!/usr/bin/env julia
# Exact parent and separating-invariant controls for the two categorifications
# of the Rep(A4) near-group fusion ring.  The classification upper bound is a
# literature theorem and is bound in the accompanying D3.4 report; this file
# supplies the independently replayed lower bound and theorem hypotheses.

length(ARGS) == 2 ||
    error(
        "usage: a4_neargroup_classification_test.jl " *
        "TWISTED_SPEC TAMPERED_SPEC")

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Verify
using .Solve
using Nemo
using Test
import JSON

const Q = Nemo.QQBarField()
const ORDINARY = joinpath(
    @__DIR__, "..", "fixtures",
    "mult_control_a4.spec.json")
const TWISTED = ARGS[1]
const TAMPERED = ARGS[2]

function all_permutations(values)
    isempty(values) && return [eltype(values)[]]
    result = Vector{Vector{eltype(values)}}()
    for index in eachindex(values)
        rest = [
            values[j]
            for j in eachindex(values)
            if j != index]
        for tail in all_permutations(rest)
            push!(result, [values[index]; tail])
        end
    end
    result
end

@testset "Rep(A4)-ring classification controls" begin
    @test Verify.verify_fusion_category_v2(
              ORDINARY)[1] == :PROVED
    @test Verify.verify_fusion_category_v2(
              TWISTED)[1] == :PROVED
    @test Verify.verify_fusion_category_v2(
              TAMPERED)[1] == :DISPROVED

    labels, unit, Nd, ordinary_F, ordinary_R =
        Verify.load_spec_v2(ORDINARY)
    twisted_labels, twisted_unit, twisted_Nd,
        twisted_F, twisted_R =
        Verify.load_spec_v2(TWISTED)
    @test twisted_labels == labels
    @test twisted_unit == unit
    @test twisted_Nd == Nd
    @test isempty(twisted_R)
    # The serialized table contains 63 blocks, including the convention-fixed
    # strict-unit blocks; 48 have three nonunit inputs and form the symbolic
    # source scheme's associator-block census.
    @test length(ordinary_F) == 63
    @test Set(keys(ordinary_F)) ==
          Set(keys(twisted_F))

    # The construction writer is a v2 compatibility proposal, but the
    # durable identities must be exact-root v3. Convert the admitted QQBar
    # parents without any floating selector and require deterministic bytes
    # plus a fresh exact matrix-checker replay.
    work = mktempdir()
    ordinary_v3 =
        joinpath(work, "ordinary-v3.json")
    ordinary_v3_repeat =
        joinpath(work, "ordinary-v3-repeat.json")
    twisted_v3 =
        joinpath(work, "twisted-v3.json")
    Solve.emit_matrix_spec(
        labels, unit, Nd, ordinary_F, ordinary_v3;
        rblocks = ordinary_R,
        ring = "A4_REP",
        cat = "trivial_v4_3cocycle_control")
    Solve.emit_matrix_spec(
        labels, unit, Nd, ordinary_F,
        ordinary_v3_repeat;
        rblocks = ordinary_R,
        ring = "A4_REP",
        cat = "trivial_v4_3cocycle_control")
    Solve.emit_matrix_spec(
        labels, unit, Nd, twisted_F, twisted_v3;
        rblocks = twisted_R,
        ring = "A4_NEARGROUP",
        cat = "nontrivial_v4_3cocycle_control")
    @test read(ordinary_v3) ==
          read(ordinary_v3_repeat)
    @test Verify.verify_fusion_category_v2(
              ordinary_v3)[1] == :PROVED
    @test Verify.verify_fusion_category_v2(
              twisted_v3)[1] == :PROVED
    for path in (ordinary_v3, twisted_v3)
        document = JSON.parsefile(path)
        @test document["schema"] == "spec@v3"
        @test document["indexing"] ==
              "multiplicity@v2"
        @test all(
            Set(keys(value)) == Set(["rat"]) ||
            Set(keys(value)) == Set([
                "coeffs",
                "root_order",
                "root_index"])
            for value in values(document["F"]))
    end

    ordinary_entries = Dict(
        (base, indices) => value
        for (base, block) in ordinary_F
        for (indices, value) in block)
    twisted_entries = Dict(
        (base, indices) => value
        for (base, block) in twisted_F
        for (indices, value) in block)
    @test length(ordinary_entries) == 123
    @test length(twisted_entries) == 123
    @test count(
        key -> ordinary_entries[key] !=
               twisted_entries[key],
        keys(ordinary_entries)) == 22

    # The ring hypotheses used by the characteristic-zero classification:
    # three cyclic invertibles and one dimension-three object, with
    # rho^2=sum_g g + 2 rho.
    invertibles = ["1", "1p", "1pp"]
    product(a, b) = only(
        c for c in labels
        if get(Nd, (a, b, c), 0) == 1)
    @test [
        product("1p", "1p"),
        product("1p", "1pp"),
    ] == ["1pp", "1"]
    @test all(
        get(Nd, ("3", "3", g), 0) == 1
        for g in invertibles)
    @test get(Nd, ("3", "3", "3"), 0) == 2
    @test sum(
        get(Nd, ("3", "3", c), 0)
        for c in labels) == 5

    # Enumerate the complete unit-fixing based-ring automorphism group.  Both
    # automorphisms fix the unique noninvertible object, so its canonical
    # indicator separates the two parents even after finite relabelling.
    automorphisms = Dict{String,String}[]
    for permutation in all_permutations(labels)
        sigma = Dict(
            labels[index] => permutation[index]
            for index in eachindex(labels))
        sigma[unit] == unit || continue
        all(
            get(Nd, (a, b, c), 0) ==
                get(
                    Nd,
                    (sigma[a], sigma[b], sigma[c]),
                    0)
            for a in labels,
                b in labels,
                c in labels) || continue
        push!(automorphisms, sigma)
    end
    @test length(automorphisms) == 2
    @test all(sigma["3"] == "3" for sigma in automorphisms)
    @test Set(
        (sigma["1p"], sigma["1pp"])
        for sigma in automorphisms) ==
          Set([("1p", "1pp"), ("1pp", "1p")])

    gamma = Dict(label => Q(1) for label in labels)
    ordinary_pivotal =
        Verify.verify_pivotal_refinement_v2(
            labels, unit, Nd, ordinary_F, gamma)
    twisted_pivotal =
        Verify.verify_pivotal_refinement_v2(
            labels, unit, Nd, twisted_F, gamma)
    @test ordinary_pivotal[1] == :PROVED
    @test twisted_pivotal[1] == :PROVED
    @test ordinary_pivotal[3]["spherical"] === true
    @test twisted_pivotal[3]["spherical"] === true
    @test ordinary_pivotal[3][
              "quantum_dimensions"]["3"] == Q(3)
    @test twisted_pivotal[3][
              "quantum_dimensions"]["3"] == Q(3)
    @test ordinary_pivotal[3][
              "pivotal_indicators"]["3"] == 1
    @test twisted_pivotal[3][
              "pivotal_indicators"]["3"] == -1

    ordinary_bubble =
        ordinary_F[(
            "3", "3", "3", "3", "1", "1")][
                (1, 1, 1, 1)]
    twisted_bubble =
        twisted_F[(
            "3", "3", "3", "3", "1", "1")][
                (1, 1, 1, 1)]
    @test ordinary_bubble == Q(1) / Q(3)
    @test twisted_bubble == -Q(1) / Q(3)
end

println("A4 NEAR-GROUP CLASSIFICATION CONTROLS PASS")
