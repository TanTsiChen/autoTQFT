#!/usr/bin/env julia

using Test
using Nemo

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

    @test cyclic_automorphism_multipliers(14) == [1, 3, 5, 9, 11, 13]
    @test cyclic_automorphism_indices(5, 2) == [0, 2, 4, 1, 3]
    @test_throws ErrorException cyclic_automorphism_indices(14, 2)
    n14_orbits = cyclic_branch_automorphism_orbits(n14)
    @test length(n14_orbits) == 12
    @test all(length(orbit) == 3 for orbit in n14_orbits)
    @test sort(branch_key.(vcat(n14_orbits...))) ==
          sort(branch_key.(n14))
    for orbit in n14_orbits
        representative = first(orbit)
        @test all(
            branch_automorphism_multiplier(representative, member) in
                cyclic_automorphism_multipliers(14)
            for member in orbit)
    end
    @test branch_automorphism_multiplier(n14[1], n14[2]) === nothing
    @test_throws ErrorException cyclic_branch_automorphism_orbits(
        CyclicNearGroupBranch[])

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
        rejection_progress = Any[]
        @test_throws ErrorException complete_invariants(
            branch, mutated;
            progress=event -> push!(rejection_progress, event))
        failed = only(event for event in rejection_progress
            if event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
               event.state == "FAILED")
        @test failed.completed == 1
        @test failed.coordinate == ("B_ZERO", 0, -1)
    end
end

@testset "complete Z14 source branch, not category verification" begin
    branches = enumerate_cyclic_near_group_branches(14; pairing_parameters=[1])
    branch = only(row for row in branches if branch_key(row) == "z14-plus-14-p1-q27-c1")
    unchanged = branch_signature(branch)
    events = Any[]
    solutions = complete_z14_branch(branch; progress=event -> push!(events, event))
    @test length(solutions) == 2
    @test all(length(values) == 14 for values in solutions)
    @test imag(solutions[1][13]) < imag(solutions[2][13])
    @test all(values[1] == -inv(branch.delta) for values in solutions)
    @test all(values[8] == -root_of_unity(Cuntz.Q, 56)^49/sqrt(Cuntz.Q(14)) for values in solutions)
    @test all(branch.a[x+1]*values[mod(-x, 14)+1] == conj(values[x+1])
        for values in solutions for x in 0:13)
    @test branch_signature(branch) == unchanged
    @test any(event.phase == "CYCLIC_Z14_BRANCH_COMPLETION" &&
        event.state == "RETURNED" && event.completed == event.total == 2 for event in events)
    @test any(event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
        event.state == "RETURNED" && event.completed == event.total == 239 for event in events)
    @test all(event.scientific_authority === false && event.resume_authority === false for event in events)
    @test complete_z14_branch(branch; progress=_ -> error("observer unavailable")) == solutions
    @test_throws ErrorException complete_z14_branch(first(enumerate_cyclic_near_group_branches(3)))
    changed_a = copy(branch.a); changed_a[2] += Cuntz.Q(1)
    changed = CyclicNearGroupBranch(branch.order, branch.multiplicity,
        branch.pairing_parameter, branch.quadratic_exponent, branch.cubic_root_index,
        branch.delta, copy(branch.pairing), changed_a, branch.c)
    @test_throws ErrorException complete_z14_branch(changed)

    # Complete norm-row reconstruction must distinguish a valid reduction,
    # an unresolved zero denominator, and an inconsistent third constraint.
    K, _ = cyclotomic_field(56)
    norms = matrix(K, [[1, 0, 0, 0, 0, -1], [0, 1, 0, 0, 0, -1], [0, 0, 1, 0, 0, -1]])
    f, coordinates = Target._z14_norm_parameterization(norms, 2)
    @test f == gen(parent(f))^2-1
    @test coordinates == [gen(parent(f)), gen(parent(f))]
    changed_norms = deepcopy(norms); changed_norms[3, 6] = 2
    @test_throws ErrorException Target._z14_norm_parameterization(changed_norms, 2)
    @test Target._z14_norm_parameterization(matrix(K, [[0,0,0,0,0,1]]), 2) === nothing
    zero_denominator = hcat(identity_matrix(K, 3), zero_matrix(K, 3, 3))
    @test_throws ErrorException Target._z14_norm_parameterization(zero_denominator, 2)
    @test_throws ErrorException Target._z14_norm_parameterization(zero_matrix(K, 3, 6), 2)
    three = matrix(K, [
        [1,0,0,0,0,0,0,0,0,-1], [0,1,0,0,0,0,0,0,0,-1],
        [0,0,1,0,0,0,0,0,0,-1], [0,0,0,1,0,0,0,0,0,-1],
        [0,0,0,0,0,1,0,0,0,-1]])
    f3, coordinates3 = Target._z14_norm_parameterization(three, 3)
    @test f3 == gen(parent(f3))^2-1
    @test coordinates3 == fill(gen(parent(f3)), 3)
end

@testset "complete necessary screening of all Z14 branch orbits" begin
    branches = enumerate_cyclic_near_group_branches(14)
    orbits = cyclic_branch_automorphism_orbits(branches)
    surviving = String[]
    excluded_signs = 0
    for orbit in orbits
        branch = first(orbit)
        before = branch_signature(branch)
        events = Any[]
        rows = screen_z14_branch(branch; progress=e -> push!(events,e))
        @test [r.sign for r in rows] == [0,1]
        @test rows[1].outcome == :EXCLUDED_NORM_ROW_SPACE
        q = branch.quadratic_exponent
        @test rows[2].outcome == (q in (27,25) ? :UNRESOLVED : :EXCLUDED_NORM_ROW_SPACE)
        @test branch_signature(branch) == before
        @test last(events).state == "RETURNED" && last(events).completed == last(events).total == 2
        @test all(e.scientific_authority === false for e in events)
        excluded_signs += count(r -> r.outcome != :UNRESOLVED,rows)
        any(r -> r.outcome == :UNRESOLVED,rows) && push!(surviving,branch_key(branch))
        println("Z14_SCREEN ",branch_key(branch)," ",rows); flush(stdout)
        completion_events = Any[]
        solutions = complete_z14_branch(branch; progress=e -> begin
            push!(completion_events, e)
            if e.phase == "CYCLIC_Z14_BRANCH_COMPLETION"
                println("Z14_COMPLETION ",branch_key(branch)," ",e.state," ",e.coordinate)
                flush(stdout)
            end
        end)
        @test length(solutions) == (q in (27,25) ? 2 : 0)
        @test all(length(values)==14 && values[1]==-inv(branch.delta) for values in solutions)
        @test all(branch.a[x+1]*values[mod(-x,14)+1]==conj(values[x+1])
            for values in solutions for x in 0:13)
        @test branch_signature(branch) == before
        @test last(completion_events).state == "RETURNED" &&
            last(completion_events).completed == last(completion_events).total == 2
        println("Z14_COMPLETE ",branch_key(branch)," source_vectors=",length(solutions)); flush(stdout)
    end
    @test excluded_signs == 18
    @test length(surviving) == 6 # Necessary screen alone grants no source solution.
    @test screen_z14_branch(first(branches); progress=_ -> error("observer unavailable")) ==
        screen_z14_branch(first(branches))
    @test_throws ErrorException screen_z14_branch(first(enumerate_cyclic_near_group_branches(3)))
    b = first(branches)
    @test_throws ErrorException screen_z14_branch(CyclicNearGroupBranch(
        14,14,b.pairing_parameter,b.quadratic_exponent,b.cubic_root_index,
        b.delta,b.pairing,b.a,b.c+1))
end

println(
    "cyclic_near_group_invariant_target_test: PASS " *
    "branches=3/6/12/36 residuals=5/19/41/239")
