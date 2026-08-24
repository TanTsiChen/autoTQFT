"""Complete-tree differential for incremental associativity checking."""

include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))

using Test
using .Enumerate
using .L0PartialCanonicalPruningCandidate
using .L0IncrementalAssociativityCandidate

function ring_key(ring)
    dual, tensor, automorphisms = ring
    rows = sort!(collect(tensor); by = first)
    (Tuple(dual), Tuple((key..., value) for (key, value) in rows),
     automorphisms)
end

function main()
    maximum_rank = isempty(ARGS) ? 5 :
        ARGS == ["--rank7"] ? 7 :
        error("supported test argument is --rank7")
    subtree_count = 0
    node_count = 0
    equation_checks = 0
    accepted_count = 0

    for rank in 2:maximum_rank
        for dual in Enumerate.duality_layouts(rank)
            partition = Enumerate.layout_partition(rank, dual)
            layout = build_incremental_layout_plan(rank, dual)
            @test layout.prefixes == partition.prefixes
            @test layout.prefix_depth == partition.prefix_depth
            @test layout.orbits == partition.orbits
            @test layout.stabilizer == partition.stabilizer
            watch = layout.associativity
            @test length(watch.equations) == (rank - 1)^3 * rank
            @test length(watch.watched_by_orbit) == length(partition.orbits)
            @test all(issorted, watch.watched_by_orbit)
            for (subtree_index, prefix) in enumerate(partition.prefixes)
                baseline = enumerate_candidate_subtree(
                    rank, dual, prefix;
                    prefix_depth = partition.prefix_depth)
                events = Any[]
                candidate = enumerate_incremental_subtree(
                    layout, prefix;
                    progress_callback = event -> push!(events, event))
                @test candidate.state.nodes == baseline.state.nodes
                @test candidate.state.prunes == baseline.state.prunes
                @test candidate.state.leaves == baseline.state.leaves
                @test candidate.state.accepts == baseline.state.accepts
                @test candidate.canonical_prunes == baseline.canonical_prunes
                @test ring_key.(candidate.state.rings) ==
                    ring_key.(baseline.state.rings)
                @test first(events).state == "STARTED"
                @test last(events).state == "RETURNED"
                @test all(
                    event.percentage === nothing && event.eta === nothing &&
                    event.scientific_authority === false &&
                    event.execution_authority === false &&
                    event.resume_authority === false &&
                    event.standalone_authority === false
                    for event in events)
                @test candidate.candidate_activated === false
                @test candidate.scientific_authority === false
                @test candidate.exhaustion_authority === false
                subtree_count += 1
                node_count += candidate.state.nodes
                equation_checks += candidate.associativity_equation_checks
                accepted_count += candidate.state.accepts
                subtree_index > 0 || error("unreachable subtree ordinal")
            end
        end
    end

    broken_calls = Ref(0)
    dual = only(Enumerate.duality_layouts(2))
    layout = build_incremental_layout_plan(2, dual)
    prefix = first(layout.prefixes)
    ordinary = enumerate_incremental_subtree(layout, prefix)
    broken = enumerate_incremental_subtree(
        layout, prefix;
        progress_callback = _event -> begin
            broken_calls[] += 1
            error("focused operational callback failure")
        end)
    @test broken_calls[] == 1
    @test ring_key.(broken.state.rings) == ring_key.(ordinary.state.rings)
    @test broken.state.nodes == ordinary.state.nodes

    println(
        "l0_incremental_associativity_candidate_test: PASS ranks=2:",
        maximum_rank,
        " subtrees=", subtree_count,
        " nodes=", node_count,
        " accepted=", accepted_count,
        " incremental_equation_checks=", equation_checks,
        " activated=false authorities=false")
end

main()
