"""Complete finite-window, independent small-tree and pruning controls."""

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "PrunedRingSearch.jl"))

using Test
using .CanonicalIdentity: canonical_json
using .PrunedRingSearch
import JSON

function ring_key(ring)
    dual, tensor, automorphisms = ring
    rows = sort!(collect(tensor); by = first)
    (Tuple(dual), Tuple((key..., value) for (key, value) in rows),
     automorphisms)
end

function original_rings(rank, dual)
    document = JSON.parsefile(joinpath(@__DIR__, "..", "..", "rings", "rings_rank$(rank).json"))
    [ring_key((Int.(row["dual"]),
        Dict(Tuple(parse.(Int, entry[1:3])) => Int(entry[4]) for entry in row["N"]),
        Int(row["aut_order"]))) for row in document["replay"]["rings"] if row["dual"] == dual]
end

"""Independent exhaustive binary tensors, without orbit or pruning helpers."""
function literal_rings(rank, dual)
    keys = [(a,b,c) for a in 2:rank for b in 2:rank for c in 2:rank]
    permutations = Vector{Vector{Int}}()
    for images in Iterators.product(ntuple(_ -> 2:rank, rank-1)...)
        p = [1; collect(images)]
        length(unique(p)) == rank || continue
        all(p[dual[a]] == dual[p[a]] for a in 1:rank) && push!(permutations, p)
    end
    rows = Any[]
    for assignment in Iterators.product(ntuple(_ -> 0:1, length(keys))...)
        N = Dict((a,b,c) => (a == 1 ? Int(b == c) : b == 1 ? Int(a == c) :
                            c == 1 ? Int(b == dual[a]) : 0)
                 for a in 1:rank for b in 1:rank for c in 1:rank)
        for (key, value) in zip(keys, assignment); N[key] = value; end
        all(N[a,b,c] == N[dual[a],c,b] == N[c,dual[b],a]
            for a in 1:rank for b in 1:rank for c in 1:rank) || continue
        all(sum(N[a,b,e]*N[e,c,d] for e in 1:rank) ==
            sum(N[b,c,e]*N[a,e,d] for e in 1:rank)
            for a in 1:rank for b in 1:rank for c in 1:rank for d in 1:rank) || continue
        vector = [N[key] for key in keys]
        images = [[N[p[a],p[b],p[c]] for (a,b,c) in keys] for p in permutations]
        all(vector <= image for image in images) || continue
        push!(rows, ring_key((dual, Dict(k=>v for (k,v) in N if v == 1), count(==(vector), images))))
    end
    rows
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
        length(duality_layouts(rank)) for rank in 1:maximum_rank)
    layout_ordinal = 0

    for rank in 1:maximum_rank
        layouts = duality_layouts(rank)
        for (rank_layout_index, dual) in enumerate(layouts)
            layout_ordinal += 1
            emit_progress(
                "STARTED", layout_ordinal, total_layouts,
                rank, rank_layout_index,
                "rank=$(rank) layout=$(rank_layout_index) started")
            layout = prepare_layout(rank, dual)
            @test length(Set(Tuple.(layout.prefixes))) == length(layout.prefixes)
            @test all(length(prefix) == layout.prefix_depth for prefix in layout.prefixes)
            watch = layout.associativity
            @test length(watch.equations) == (rank - 1)^3 * rank
            @test length(watch.watched_by_orbit) == length(layout.orbits)
            @test all(issorted, watch.watched_by_orbit)
            independently_check_watch_support(rank, layout, watch)
            observed_rings = Any[]
            for (subtree_index, prefix) in enumerate(layout.prefixes)
                events = Any[]
                candidate = enumerate_subtree(
                    layout, prefix;
                    progress_callback = event -> push!(events, event))
                @test candidate.state.accepts == length(candidate.state.rings)
                for (d, N, _) in candidate.state.rings
                    @test d == dual
                    @test all(get(N, triple, 0) == value
                        for (orbit, value) in zip(layout.orbits, prefix) for triple in orbit)
                end
                append!(observed_rings, ring_key.(candidate.state.rings))
                @test first(events).state == "STARTED"
                @test last(events).state == "RETURNED"
                @test all(
                    event.percentage === nothing && event.eta === nothing &&
                    event.scientific_authority === false &&
                    event.execution_authority === false &&
                    event.resume_authority === false &&
                    event.standalone_authority === false
                    for event in events)
                subtree_count += 1
                node_count += candidate.state.nodes
                equation_checks += candidate.associativity_equation_checks
                accepted_count += candidate.state.accepts
                subtree_index > 0 || error("unreachable subtree ordinal")
            end
            @test length(observed_rings) == length(Set(observed_rings))
            @test Set(observed_rings) == Set(original_rings(rank, dual))
            if rank <= 3
                @test Set(observed_rings) == Set(literal_rings(rank, dual))
            end
            emit_progress(
                "RETURNED", layout_ordinal, total_layouts,
                rank, rank_layout_index,
                "rank=$(rank) layout=$(rank_layout_index) " *
                "subtrees=$(length(layout.prefixes)) returned")
        end
    end

    dual = only(duality_layouts(2))
    layout = prepare_layout(2, dual)
    prefix = first(layout.prefixes)
    broken_calls = Ref(0)
    ordinary = enumerate_subtree(layout, prefix)
    broken = enumerate_subtree(layout, prefix,
        progress_callback = _event -> begin
            broken_calls[] += 1
            error("focused operational callback failure")
        end)
    @test broken_calls[] == 1
    @test ring_key.(broken.state.rings) == ring_key.(ordinary.state.rings)
    @test broken.state.nodes == ordinary.state.nodes
    @test_throws ErrorException enumerate_subtree(layout, Int8[2])
    @test_throws ErrorException enumerate_subtree(layout, Int8[])
    @test_throws MethodError enumerate_subtree(layout, prefix; incremental=false)

    # Pure first-difference control, not a proposed based ring: an unknown
    # earlier entry defeats pruning even if a later fixed entry is larger.
    state = PrunedRingSearch.fresh_state(2, dual, layout.orbits, layout.stabilizer)
    comparison = PrunedRingSearch.PartialCanonicalPlan([1,2], [[3,4]])
    state.Nv[1:4] = Int8[-1,1,0,0]
    @test partial_canonical_ok(state, comparison)
    state.Nv[1] = 0
    @test !partial_canonical_ok(state, comparison)
    state.Nv[3] = 1
    @test partial_canonical_ok(state, comparison)

    minute = UInt64(60 * 1_000_000_000)
    clock_start = UInt64(100)
    wall_probe = PrunedRingSearch.SearchProgress(
        _event -> nothing,
        typemax(Int),
        PrunedRingSearch._PROGRESS_CLOCK_SAMPLE_NODES,
        clock_start,
        10 * minute,
        2,
        "L0_INCREMENTAL_ASSOCIATIVITY_SUBTREE",
    )
    @test !PrunedRingSearch._wall_observation_due!(
        wall_probe, 999_999, clock_start + 20 * minute)
    @test !PrunedRingSearch._wall_observation_due!(
        wall_probe, 1_000_000, clock_start + 9 * minute)
    @test PrunedRingSearch._wall_observation_due!(
        wall_probe, 2_000_000, clock_start + 10 * minute)
    @test wall_probe.next_elapsed_observation_nanoseconds == 40 * minute
    @test !PrunedRingSearch._wall_observation_due!(
        wall_probe, 3_000_000, clock_start + 39 * minute)
    @test PrunedRingSearch._wall_observation_due!(
        wall_probe, 4_000_000, clock_start + 40 * minute)
    @test wall_probe.next_elapsed_observation_nanoseconds == 100 * minute
    @test PrunedRingSearch._wall_observation_due!(
        wall_probe, 5_000_000, clock_start + 100 * minute)
    @test wall_probe.next_elapsed_observation_nanoseconds == 160 * minute

    println(
        "pruned_ring_search_test: PASS ranks=1:",
        maximum_rank,
        " subtrees=", subtree_count,
        " nodes=", node_count,
        " accepted=", accepted_count,
        " incremental_equation_checks=", equation_checks,
        " kernel outputs are untrusted proposals")
end

main()
