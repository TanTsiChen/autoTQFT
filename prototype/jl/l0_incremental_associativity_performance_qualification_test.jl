#!/usr/bin/env julia

using Test

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalExhaustionCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningQualification.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityQualification.jl"))
include(joinpath(
    @__DIR__, "src",
    "L0IncrementalAssociativityPerformanceQualification.jl"))

using .Enumerate
using .L0IncrementalAssociativityCandidate
using .L0IncrementalAssociativityPerformanceQualification

@test L0IncrementalAssociativityPerformanceQualification._strict_keys(
    Dict{String,Any}("field" => 1), ["field"], "focused shape") ==
    Dict{String,Any}("field" => 1)
@test_throws L0IncrementalAssociativityPerformanceQualification.PerformanceQualificationError begin
    L0IncrementalAssociativityPerformanceQualification._strict_keys(
        Dict{String,Any}("field" => 1, "extra" => 2),
        ["field"], "focused shape")
end

layout = build_incremental_layout_plan(2, [1, 2]; prefix_depth=1)
artifact = Dict{String,Any}(
    "rank" => 2,
    "dual" => [1, 2],
    "prefix" => Int.(first(layout.prefixes)),
    "effective_prefix_depth" => layout.prefix_depth,
)
events = Any[]
comparison = compare_subtree(artifact; progress_callback=(arm, ordinal, event) ->
    push!(events, (arm=arm, ordinal=ordinal, state=event.state)))
@test comparison["nodes_exact_equal"] === true
@test comparison["prunes_exact_equal"] === true
@test comparison["retained_ring_bytes_exact_equal"] === true
@test comparison["incremental_total_wall_nanoseconds"] ==
    comparison["incremental_plan_wall_nanoseconds"] +
    comparison["incremental_search_wall_nanoseconds"]
@test comparison["wall_nanoseconds_saved"] ==
    comparison["baseline_wall_nanoseconds"] -
    comparison["incremental_total_wall_nanoseconds"]
@test [(event.arm, event.ordinal, event.state) for event in events if
       event.state in ("STARTED", "RETURNED")] == [
    ("BASELINE", 1, "STARTED"),
    ("BASELINE", 1, "RETURNED"),
    ("INCREMENTAL", 2, "STARTED"),
    ("INCREMENTAL", 2, "RETURNED"),
]

broken_calls = Ref(0)
broken = compare_subtree(artifact; progress_callback=(args...) -> begin
    broken_calls[] += 1
    error("operational observer failure")
end)
@test broken_calls[] == 2
for key in [
        "nodes", "associativity_prunes", "canonical_prunes", "leaves",
        "accepted_rings", "incremental_associativity_equation_checks",
        "nodes_exact_equal", "prunes_exact_equal", "leaves_exact_equal",
        "accepted_rings_exact_equal", "retained_ring_bytes_exact_equal"]
    @test broken[key] == comparison[key]
end
@test all(value === false for value in values(FALSE_AUTHORITIES))
@test length(L0IncrementalAssociativityPerformanceQualification.SOURCE_FILES) == 14

println("L0 incremental-associativity performance qualification focused tests: PASS")
