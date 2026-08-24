"""Complete-tree differential for incremental associativity checking."""

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))

using Test
using .CanonicalIdentity: canonical_json
using .Enumerate
using .L0PartialCanonicalPruningCandidate
using .L0IncrementalAssociativityCandidate

function ring_key(ring)
    dual, tensor, automorphisms = ring
    rows = sort!(collect(tensor); by = first)
    (Tuple(dual), Tuple((key..., value) for (key, value) in rows),
     automorphisms)
end

function independently_check_watch_support(rank, layout, watch)
    orbit_of = Dict{NTuple{3,Int},Int}()
    for (orbit_index, orbit) in enumerate(layout.orbits), coordinate in orbit
        @test !haskey(orbit_of, coordinate)
        orbit_of[coordinate] = orbit_index
    end
    for (equation_index, equation) in enumerate(watch.equations)
        a, b, c, d = equation
        expected = Set{Int}()
        for e in 1:rank
            for coordinate in (
                    (a, b, e), (e, c, d),
                    (b, c, e), (a, e, d))
                orbit_index = get(orbit_of, coordinate, 0)
                orbit_index == 0 || push!(expected, orbit_index)
            end
        end
        observed = Set(
            orbit_index for orbit_index in eachindex(layout.orbits)
            if equation_index in watch.watched_by_orbit[orbit_index])
        @test observed == expected
    end
end

function emit_progress(state, ordinal, total, rank, layout, message)
    document = Dict{String,Any}(
        "schema" => "scientific-operational-progress-event@v1-candidate",
        "lane" => "category_l0",
        "context" => "L0_INCREMENTAL_ASSOCIATIVITY_DIFFERENTIAL",
        "phase" => "COMPLETE_LAYOUT_TREE_DIFFERENTIAL",
        "unit_kind" => "duality_layout",
        "unit_id" => "rank-$(rank)-layout-$(layout)",
        "unit_ordinal" => ordinal,
        "unit_count" => total,
        "state" => state,
        "message" => message,
        "scientific_authority" => false,
        "execution_authority" => false,
        "resume_authority" => false,
        "standalone_authority" => false,
    )
    println(stderr, "AUTOTQFT_PROGRESS ", canonical_json(document))
    flush(stderr)
end

function main()
    maximum_rank = isempty(ARGS) ? 5 :
        ARGS == ["--rank7"] ? 7 :
        error("supported test argument is --rank7")
    subtree_count = 0
    node_count = 0
    equation_checks = 0
    accepted_count = 0
    total_layouts = sum(
        length(Enumerate.duality_layouts(rank)) for rank in 2:maximum_rank)
    layout_ordinal = 0

    for rank in 2:maximum_rank
        layouts = Enumerate.duality_layouts(rank)
        for (rank_layout_index, dual) in enumerate(layouts)
            layout_ordinal += 1
            emit_progress(
                "STARTED", layout_ordinal, total_layouts,
                rank, rank_layout_index,
                "rank=$(rank) layout=$(rank_layout_index) started")
            partition = Enumerate.layout_partition(rank, dual)
            layout = build_incremental_layout_plan(rank, dual)
            @test layout.prefixes == partition.prefixes
            @test layout.prefix_depth == partition.prefix_depth
            @test layout.orbits == partition.orbits
            @test layout.stabilizer == partition.stabilizer
            @test Enumerate.assoc_ok_partial(Enumerate.fresh_state(
                rank, dual, layout.orbits, layout.stabilizer))
            watch = layout.associativity
            @test length(watch.equations) == (rank - 1)^3 * rank
            @test length(watch.watched_by_orbit) == length(partition.orbits)
            @test all(issorted, watch.watched_by_orbit)
            independently_check_watch_support(rank, layout, watch)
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
            emit_progress(
                "RETURNED", layout_ordinal, total_layouts,
                rank, rank_layout_index,
                "rank=$(rank) layout=$(rank_layout_index) " *
                "subtrees=$(length(partition.prefixes)) returned")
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

    minute = UInt64(60 * 1_000_000_000)
    clock_start = UInt64(100)
    wall_probe = L0IncrementalAssociativityCandidate.IncrementalProgress(
        _event -> nothing,
        typemax(Int),
        L0IncrementalAssociativityCandidate._PROGRESS_CLOCK_SAMPLE_NODES,
        clock_start,
        10 * minute,
        2,
    )
    @test !L0IncrementalAssociativityCandidate._wall_observation_due!(
        wall_probe, 999_999, clock_start + 20 * minute)
    @test !L0IncrementalAssociativityCandidate._wall_observation_due!(
        wall_probe, 1_000_000, clock_start + 9 * minute)
    @test L0IncrementalAssociativityCandidate._wall_observation_due!(
        wall_probe, 2_000_000, clock_start + 10 * minute)
    @test wall_probe.next_elapsed_observation_nanoseconds == 40 * minute
    @test !L0IncrementalAssociativityCandidate._wall_observation_due!(
        wall_probe, 3_000_000, clock_start + 39 * minute)
    @test L0IncrementalAssociativityCandidate._wall_observation_due!(
        wall_probe, 4_000_000, clock_start + 40 * minute)
    @test wall_probe.next_elapsed_observation_nanoseconds == 100 * minute
    @test L0IncrementalAssociativityCandidate._wall_observation_due!(
        wall_probe, 5_000_000, clock_start + 100 * minute)
    @test wall_probe.next_elapsed_observation_nanoseconds == 160 * minute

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
