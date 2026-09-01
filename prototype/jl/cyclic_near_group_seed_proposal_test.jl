#!/usr/bin/env julia

using JSON
using Nemo
using Test

include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedProposal.jl"))

using .CyclicNearGroupInvariantTarget
using .CyclicNearGroupSeedProposal

function approximate_real(value, precision_bits)
    BigFloat(real(AcbField(precision_bits)(value)))
end

function signature(direction)
    (direction.seed_key, direction.weights, direction.phase_turns)
end

decode_rationals(values) = Rational{BigInt}[
    BigInt(value[1]) // BigInt(value[2]) for value in values]

@testset "cyclic near-group polar seed proposals" begin
    z5_branches = enumerate_cyclic_near_group_branches(5)
    z14_branches = enumerate_cyclic_near_group_branches(14)
    for branches in (z5_branches, z14_branches)
        for branch in branches
            first_pass = mechanical_polar_seed_directions(branch)
            repeated = mechanical_polar_seed_directions(branch)
            @test length(first_pass) == 4
            @test signature.(first_pass) == signature.(repeated)
            @test length(unique(signature.(first_pass))) == 4
            for direction in first_pass
                @test validate_polar_seed_direction(branch, direction) ==
                      direction
                seed = materialize_b_seed(
                    branch, direction; precision_bits=256)
                delta = approximate_real(branch.delta, 256)
                @test length(seed) == branch.order
                @test abs(seed[1] + inv(delta)) < big"1e-70"
                @test abs(sum(abs2, seed) -
                    (one(BigFloat) - inv(delta))) < big"1e-70"
            end
        end
    end

    branch = first(z5_branches)
    first_direction = first(mechanical_polar_seed_directions(branch))
    @test first_direction.weights == fill(BigInt(1) // BigInt(1), 4)
    @test first_direction.phase_turns == Rational{BigInt}[
        0 // 1, 1 // 4, 1 // 2, 3 // 4]

    frozen = JSON.parsefile(joinpath(
        @__DIR__, "..", "campaigns",
        "cyclic_near_group_z14_mechanical_seed_proposals_v1.json"))
    @test frozen["body"]["proposal_slot_count"] == 144
    branches = Dict(
        branch_key(candidate) => candidate
        for candidate in z14_branches)
    sets = frozen["body"]["branch_seed_sets"]
    @test length(sets) == length(branches) == 36
    @test Set(row["branch_key"] for row in sets) == Set(keys(branches))
    for row in sets
        candidate = branches[row["branch_key"]]
        expected = mechanical_polar_seed_directions(candidate)
        @test length(row["seeds"]) == length(expected) == 4
        for (ordinal, encoded) in enumerate(row["seeds"])
            decoded = PolarSeedDirection(
                encoded["seed_key"],
                decode_rationals(encoded["weights"]),
                decode_rationals(encoded["phase_turns"]))
            @test encoded["slot_ordinal"] == ordinal
            @test validate_polar_seed_direction(candidate, decoded) ==
                  expected[ordinal]
        end
    end

    malformed = PolarSeedDirection(
        "malformed", Rational{BigInt}[1 // 1], Rational{BigInt}[0 // 1])
    @test_throws ErrorException materialize_b_seed(branch, malformed)
    malformed_key = PolarSeedDirection(
        "-malformed", fill(BigInt(1) // BigInt(1), 4),
        Rational{BigInt}[0 // 1, 1 // 4, 1 // 2, 3 // 4])
    @test_throws ErrorException materialize_b_seed(branch, malformed_key)
    @test_throws ErrorException mechanical_polar_seed_directions(
        enumerate_cyclic_near_group_branches(1)[1])
end

println("cyclic_near_group_seed_proposal_test: PASS")
