#!/usr/bin/env julia

using Test

include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantTarget

const Cuntz = CyclicNearGroupCuntzCategory
const Target = CyclicNearGroupInvariantTarget

function matches_base(branch, invariants)
    branch.order == invariants.order &&
        branch.multiplicity == invariants.multiplicity &&
        branch.delta == invariants.delta &&
        branch.pairing == invariants.pairing &&
        branch.a == invariants.a &&
        branch.c == invariants.c
end

function branch_signature(branch)
    (
        branch_key(branch),
        branch.order,
        branch.multiplicity,
        branch.pairing_parameter,
        branch.quadratic_exponent,
        branch.cubic_root_index,
        branch.delta,
        branch.pairing,
        branch.a,
        branch.c,
    )
end

@testset "source-blind cyclic near-group invariant targets" begin
    @test b_equation_denominator(1) == 5
    @test b_equation_denominator(3) == 19
    @test b_equation_denominator(5) == 41
    @test b_equation_denominator(14) == 239
    @test_throws ErrorException b_equation_denominator(true)

    n1 = enumerate_cyclic_near_group_branches(1)
    branch_progress = Any[]
    n3 = enumerate_cyclic_near_group_branches(
        3; progress=event -> push!(branch_progress, event))
    n5 = enumerate_cyclic_near_group_branches(5)
    n14 = enumerate_cyclic_near_group_branches(14)
    @test length(n1) == 3
    @test length(n3) == 6
    @test length(n5) == 12
    @test length(n14) == 36
    @test [(event.state, event.completed, event.total)
           for event in branch_progress] == [
        ("STARTED", 0, 2),
        ("OBSERVED", 1, 2),
        ("OBSERVED", 2, 2),
        ("RETURNED", 2, 2),
    ]
    @test all(
        event.phase == "CYCLIC_NEAR_GROUP_BASE_BRANCH_ENUMERATION" &&
        event.scientific_authority === false &&
        event.execution_authority === false &&
        event.resume_authority === false &&
        event.standalone_authority === false
        for event in branch_progress)
    @test Set(branch.pairing_parameter for branch in n1) == Set([0])
    @test Set(branch.pairing_parameter for branch in n3) == Set([1, 2])
    @test Set(branch.pairing_parameter for branch in n5) == Set([1, 2, 3, 4])
    @test Set(branch.pairing_parameter for branch in n14) ==
          Set([1, 3, 5, 9, 11, 13])
    @test all(
        count(row -> row.pairing_parameter == parameter, n5) == 3
        for parameter in (1, 2, 3, 4))
    @test all(
        count(row -> row.pairing_parameter == parameter, n14) == 6
        for parameter in (1, 3, 5, 9, 11, 13))
    @test length(unique(branch_key.(n14))) == length(n14)

    repeated_n5 = enumerate_cyclic_near_group_branches(5)
    @test branch_signature.(repeated_n5) == branch_signature.(n5)
    for branch in vcat(n1, n3, n5, n14)
        @test Cuntz.validate_cyclic_near_group_base(
            branch.order, branch.multiplicity, branch.delta,
            branch.pairing, branch.a, branch.c) === nothing
        @test !hasfield(typeof(branch), :b)
    end

    @test_throws ErrorException enumerate_cyclic_near_group_branches(
        5; pairing_parameters=[2, 1])
    @test_throws ErrorException enumerate_cyclic_near_group_branches(
        5; pairing_parameters=[1, 1])
    @test_throws ErrorException enumerate_cyclic_near_group_branches(
        5; pairing_parameters=[0])

    for system in (
            z3_plus_3_invariants(),
            z3_plus_3_invariants(conjugate_system=true))
        branch = only(filter(row -> matches_base(row, system), n3))
        residuals = b_equation_residuals(branch, system.b)
        @test length(residuals) == 19
        @test count(row -> row.equation == "B_ZERO", residuals) == 1
        @test count(row -> row.equation == "FOURIER", residuals) == 3
        @test count(row -> row.equation == "CONJUGATION", residuals) == 3
        @test count(row -> row.equation == "AUTOCORRELATION", residuals) == 3
        @test count(row -> row.equation == "CUBIC", residuals) == 9
        @test all(row -> iszero(row.residual), residuals)
        @test complete_invariants(
            branch, system.b; source_branch=system.source_branch) == system

        mutated = copy(system.b)
        mutated[1] += Cuntz.Q(1)
        @test any(
            row -> !iszero(row.residual),
            b_equation_residuals(branch, mutated))
        @test_throws ErrorException complete_invariants(branch, mutated)
    end
end

println(
    "cyclic_near_group_invariant_target_test: PASS " *
    "branches=3/6/12/36 residuals=5/19/41/239")
