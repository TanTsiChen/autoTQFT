#!/usr/bin/env julia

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

@testset "cyclic near-group polar seed proposals" begin
    for branches in (
            enumerate_cyclic_near_group_branches(5),
            enumerate_cyclic_near_group_branches(14))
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

    branch = first(enumerate_cyclic_near_group_branches(5))
    first_direction = first(mechanical_polar_seed_directions(branch))
    @test first_direction.weights == fill(BigInt(1) // BigInt(1), 4)
    @test first_direction.phase_turns == Rational{BigInt}[
        0 // 1, 1 // 4, 1 // 2, 3 // 4]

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
