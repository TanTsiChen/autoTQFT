"""Small-rank exhaustive differential for candidate L0 canonical pruning."""

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningQualification.jl"))

using Test
using .Enumerate
using .L0PartialCanonicalPruningCandidate
using .L0PartialCanonicalPruningQualification

const QUAL = L0PartialCanonicalPruningQualification
const FROZEN_QUALIFICATION = normpath(joinpath(
    @__DIR__, "..", "l0_partial_canonical_pruning_qualification_v1_candidate.json"))
const FROZEN_QUALIFICATION_ID =
    "l0-partial-canonical-pruning-qualification-sha256-" *
    "a374343f9907304f1ad40710042fc8a65ec32ab2dd6d5bfd51106375cbbd5558"

function ring_key(ring)
    dual, tensor, automorphisms = ring
    rows = sort!(collect(tensor); by = first)
    (Tuple(dual), Tuple((key..., value) for (key, value) in rows),
     automorphisms)
end

function exhaust_partial_canonical_soundness_rank3()
    evidence = QUAL._rank3_partial_soundness()
    @test evidence["ternary_partial_state_count"] == 6561
    @test evidence["rejected_partial_state_count"] == 935
    @test evidence["checked_completion_count"] == 4680
    (
        evidence["rejected_partial_state_count"],
        evidence["checked_completion_count"],
    )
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

    frozen = load_qualification(FROZEN_QUALIFICATION)
    @test frozen["qualification_id"] == FROZEN_QUALIFICATION_ID
    @test frozen["body"]["aggregate"] == Dict{String,Any}(
        "accepted_ring_count" => 114,
        "baseline_nodes" => 283488462,
        "candidate_nodes" => 3108072,
        "canonical_prunes" => 179159,
    )
    @test frozen["body"]["qualification"][
        "partial_canonical_rule_qualified"] === true
    @test frozen["body"]["qualification"]["candidate_activated"] === false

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

    members = Any[]
    for rank in ranks
        member = QUAL._rank_differential(rank, event -> println(
            "l0_partial_canonical_progress ",
            "state=", event.state,
            " rank=", event.rank,
            " layout=", event.layout_ordinal, "/", event.layout_count,
            " subtree=", event.subtree_ordinal, "/", event.subtree_count,
            " baseline_nodes=", event.baseline_nodes,
            " candidate_nodes=", event.candidate_nodes,
            " canonical_prunes=", event.canonical_prunes))
        push!(members, member)
        total_baseline_nodes += member["baseline_nodes"]
        total_candidate_nodes += member["candidate_nodes"]
        total_canonical_prunes += member["canonical_prunes"]
        total_rings += member["accepted_ring_count"]
        @test member["candidate_baseline_ring_bytes_equal"] === true
        @test member["candidate_released_ring_bytes_equal"] === true
    end

    @test total_canonical_prunes > 0
    @test total_candidate_nodes < total_baseline_nodes
    @test total_rings == sum((2, 4, 10, 16, 39, 43)[1:length(ranks)])
    if maximum_rank == 7
        @test total_rings == 114
        @test total_baseline_nodes == 283488462
        @test total_candidate_nodes == 3108072
        @test total_canonical_prunes == 179159
    end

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
