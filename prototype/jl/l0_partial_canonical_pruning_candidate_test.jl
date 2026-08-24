"""Small-rank exhaustive differential for candidate L0 canonical pruning."""

include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))

using Test
using .Enumerate
using .L0PartialCanonicalPruningCandidate

function ring_key(ring)
    dual, tensor, automorphisms = ring
    rows = sort!(collect(tensor); by = first)
    (Tuple(dual), Tuple((key..., value) for (key, value) in rows),
     automorphisms)
end

function exhaust_partial_canonical_soundness_rank3()
    dual = [1, 2, 3]
    swap = [1, 3, 2]
    stabilizer = [collect(1:3), swap]
    state = Enumerate.fresh_state(
        3, dual, Vector{Vector{NTuple{3,Int}}}(), stabilizer)
    plan = L0PartialCanonicalPruningCandidate._partial_canonical_plan(
        3, stabilizer)
    cells = collect(Iterators.product(2:3, 2:3, 2:3))[:]
    rejected_partial_states = 0
    checked_completions = 0
    for encoded in 0:(3^length(cells) - 1)
        remaining = encoded
        unknown = Int[]
        for (index, cell) in enumerate(cells)
            digit = remaining % 3
            remaining ÷= 3
            value = Int8(digit - 1)
            state.Nv[cell...] = value
            value == -1 && push!(unknown, index)
        end
        partial_canonical_ok(state, plan) && continue
        rejected_partial_states += 1
        for completion in 0:(2^length(unknown) - 1)
            for (bit, cell_index) in enumerate(unknown)
                state.Nv[cells[cell_index]...] =
                    Int8((completion >> (bit - 1)) & 1)
            end
            vector = Enumerate.cellvec(state)
            @test any(
                Enumerate.relabeled_vec(state, sigma) < vector
                for sigma in stabilizer)
            checked_completions += 1
        end
        for cell_index in unknown
            state.Nv[cells[cell_index]...] = Int8(-1)
        end
    end
    @test rejected_partial_states > 0
    @test checked_completions > rejected_partial_states
    (rejected_partial_states, checked_completions)
end

function main()
    maximum_rank = if isempty(ARGS)
        5
    elseif ARGS == ["--rank6"]
        6
    elseif ARGS == ["--rank7"]
        7
    else
        error("supported test arguments are --rank6 and --rank7")
    end
    ranks = 2:maximum_rank
    total_baseline_nodes = 0
    total_candidate_nodes = 0
    total_canonical_prunes = 0
    total_rings = 0

    # An unequal later coordinate is not actionable while an earlier pair is
    # unknown.  Once the earlier pair is fixed equal, the same state is
    # correctly rejected.  This is the essential fail-open boundary of the
    # partial lexicographic rule.
    dual = [1, 2, 3]
    swap = [1, 3, 2]
    probe = Enumerate.fresh_state(
        3, dual, Vector{Vector{NTuple{3,Int}}}(),
        [collect(1:3), swap])
    probe.Nv[2, 2, 3] = 1
    probe.Nv[3, 3, 2] = 0
    @test partial_canonical_ok(probe)
    probe.Nv[2, 2, 2] = 0
    probe.Nv[3, 3, 3] = 0
    @test !partial_canonical_ok(probe)
    rejected_partial_states, checked_completions =
        exhaust_partial_canonical_soundness_rank3()

    for rank in ranks
        for dual in Enumerate.duality_layouts(rank)
            layout_baseline_nodes = 0
            layout_candidate_nodes = 0
            layout_canonical_prunes = 0
            partition = Enumerate.layout_partition(rank, dual)
            candidate_plan =
                L0PartialCanonicalPruningCandidate._partial_canonical_plan(
                    rank, partition.stabilizer)
            baseline_rings = Any[]
            candidate_rings = Any[]
            for (prefix_index, prefix) in enumerate(partition.prefixes)
                baseline = Enumerate._enumerate_subtree(
                    rank, dual, partition.orbits, partition.stabilizer, prefix)
                candidate =
                    L0PartialCanonicalPruningCandidate.
                        _enumerate_candidate_subtree(
                            rank, dual, partition.orbits,
                            partition.stabilizer, prefix, candidate_plan)
                append!(baseline_rings, baseline.rings)
                append!(candidate_rings, candidate.state.rings)
                total_baseline_nodes += baseline.nodes
                total_candidate_nodes += candidate.state.nodes
                total_canonical_prunes += candidate.canonical_prunes
                layout_baseline_nodes += baseline.nodes
                layout_candidate_nodes += candidate.state.nodes
                layout_canonical_prunes += candidate.canonical_prunes
                @test candidate.state.nodes <= baseline.nodes
                @test candidate.state.accepts == baseline.accepts
                if ispow2(prefix_index) ||
                        prefix_index == length(partition.prefixes)
                    println(
                        "l0_partial_canonical_subtrees_observed ",
                        "rank=", rank,
                        " dual=", join(dual, ","),
                        " completed_subtrees=", prefix_index, "/",
                        length(partition.prefixes),
                        " baseline_nodes=", layout_baseline_nodes,
                        " candidate_nodes=", layout_candidate_nodes,
                        " canonical_prunes=", layout_canonical_prunes)
                end
            end
            baseline_keys = sort!(ring_key.(baseline_rings))
            candidate_keys = sort!(ring_key.(candidate_rings))
            @test candidate_keys == baseline_keys
            total_rings += length(candidate_keys)
            println(
                "l0_partial_canonical_layout_returned ",
                "rank=", rank,
                " dual=", join(dual, ","),
                " subtrees=", length(partition.prefixes),
                " rings=", length(candidate_keys),
                " baseline_nodes=", layout_baseline_nodes,
                " candidate_nodes=", layout_candidate_nodes,
                " canonical_prunes=", layout_canonical_prunes)
        end
    end

    @test total_canonical_prunes > 0
    @test total_candidate_nodes < total_baseline_nodes

    boundary = enumerate_candidate_subtree(
        2, [1, 2], Int8[]; prefix_depth = 0)
    @test boundary.activated === false
    @test boundary.scientific_authority === false
    @test boundary.exhaustion_authority === false
    @test boundary.release_authority === false
    @test boundary.writer_authority === false
    @test boundary.product_authority === false

    events = Any[]
    observed = enumerate_candidate_subtree(
        5, [1, 2, 3, 4, 5], Int8[];
        prefix_depth = 0,
        progress_callback = event -> push!(events, event))
    broken_calls = Ref(0)
    broken = enumerate_candidate_subtree(
        5, [1, 2, 3, 4, 5], Int8[];
        prefix_depth = 0,
        progress_callback = _event -> begin
            broken_calls[] += 1
            error("focused operational observer failure")
        end)
    @test ring_key.(observed.state.rings) == ring_key.(broken.state.rings)
    @test observed.state.nodes == broken.state.nodes
    @test observed.canonical_prunes == broken.canonical_prunes
    @test broken_calls[] == 1
    @test first(events).state == "STARTED"
    @test last(events).state == "RETURNED"
    expected_milestones = Int[]
    milestone = 1
    while milestone <= observed.state.nodes
        push!(expected_milestones, milestone)
        milestone *= 10
    end
    @test [event.nodes for event in events if event.state == "OBSERVED"] ==
        expected_milestones
    @test all(
        event.percentage === nothing && event.eta === nothing &&
        event.scientific_authority === false &&
        event.execution_authority === false &&
        event.resume_authority === false &&
        event.standalone_authority === false
        for event in events)

    println(
        "l0_partial_canonical_pruning_candidate_test: PASS ",
        "ranks=", first(ranks), ":", last(ranks),
        " rings=", total_rings,
        " baseline_nodes=", total_baseline_nodes,
        " candidate_nodes=", total_candidate_nodes,
        " canonical_prunes=", total_canonical_prunes,
        " rejected_partial_states=", rejected_partial_states,
        " checked_completions=", checked_completions,
        " activated=false authorities=false")
end

main()
