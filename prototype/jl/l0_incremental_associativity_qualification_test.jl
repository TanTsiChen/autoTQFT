"""Focused checks for the incremental-associativity qualification."""

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningQualification.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityQualification.jl"))

using Test
using .Enumerate
using .L0IncrementalAssociativityQualification

members = [rank_differential(rank) for rank in 2:5]
@test [member["rank"] for member in members] == collect(2:5)
@test [member["accepted_ring_count"] for member in members] == [2, 4, 10, 16]
@test all(member["complete_subtree_counter_differential"] for member in members)
@test all(member["complete_subtree_ring_differential"] for member in members)
@test all(member["watch_support_independently_reconstructed"] for member in members)
@test all(member["fixed_unit_root_reference_check"] for member in members)
@test all(member["full_leaf_associativity_check_retained"] for member in members)
@test all(
    member["associativity_equations_per_layout"] ==
        (member["rank"] - 1)^3 * member["rank"]
    for member in members)
@test all(
    member["associativity_equation_count_across_layouts"] ==
        member["layout_count"] * member["associativity_equations_per_layout"]
    for member in members)
@test all(member["watch_support_edge_count"] > 0 for member in members)
@test all(
    member["incremental_associativity_equation_checks"] > 0
    for member in members)
@test all(
    member["incremental_prefix_associativity_equation_checks"] > 0
    for member in members)

broken_calls = Ref(0)
events = Any[]
member = rank_differential(2; progress_callback=event -> begin
    push!(events, event)
    broken_calls[] += 1
    error("focused progress failure")
end)
@test broken_calls[] > 0
@test member == members[1]
@test isempty(events) == false

for rank in 2:5
    for dual in Enumerate.duality_layouts(rank)
        partition = Enumerate.layout_partition(rank, dual)
        @test Enumerate.assoc_ok_partial(Enumerate.fresh_state(
            rank, dual, partition.orbits, partition.stabilizer))
    end
end

lean = get(ENV, "AUTOTQFT_LEAN", "")
if !isempty(lean)
    formal = L0IncrementalAssociativityQualification._run_lean(lean)
    @test formal["version"] == "4.32.0"
    @test formal["typecheck_exit_zero"] === true
end

subtrees = sum(member["subtree_count"] for member in members)
nodes = sum(member["node_count"] for member in members)
accepted = sum(member["accepted_ring_count"] for member in members)
println(
    "l0_incremental_associativity_qualification_test: PASS ranks=2:5 " *
    "subtrees=$(subtrees) nodes=$(nodes) accepted=$(accepted) " *
    "candidate_activated=false authorities=false")
