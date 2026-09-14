#!/usr/bin/env julia
"""Durable L0 subtree, resume, cover, and replay controls."""

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))

using .CanonicalIdentity
using .Enumerate
using .L0Exhaustion
using Test
import SHA

snapshot = repeat("0", 40)
work = mktempdir()
root = joinpath(work, "depth-eight")
plan = build_plan(
    3;
    prefix_depth = Enumerate.PREFIX_DEPTH,
    code_snapshot = snapshot)
@test canonical_json(validate_plan(plan)) ==
    canonical_json(plan)
@test plan["fusion_multiplicity_window_max"] == 1
@test all(
    layout["subtree_count"] == length(layout["subtrees"])
    for layout in plan["layouts"])
@test length(Set(
    subtree["subtree_id"]
    for layout in plan["layouts"]
    for subtree in layout["subtrees"])) ==
    sum(layout["subtree_count"] for layout in plan["layouts"])

partial = run_campaign(
    plan,
    root;
    operational_max_new_subtrees = 1)
@test partial["campaign_state"] == "PARTIAL_NONTERMINAL"
@test partial["completed_subtrees"] == 1
@test partial["pending_subtrees"] ==
    partial["total_subtrees"] - 1
@test partial["scientific_exhaustion_claim"] === false
@test_throws L0Exhaustion.ExhaustionIntegrityError replay_exhaustion(
    plan, root)

first_relative =
    plan["layouts"][1]["subtrees"][1]["artifact"]
first_path = joinpath(root, split(first_relative, '/')...)
first_hash = bytes2hex(SHA.sha256(read(first_path)))

complete = run_campaign(plan, root)
@test complete["campaign_state"] == "COMPLETE_UNREPLAYED"
@test complete["completed_subtrees"] ==
    complete["total_subtrees"]
@test complete["pending_subtrees"] == 0
@test complete["scientific_exhaustion_claim"] === false
@test bytes2hex(SHA.sha256(read(first_path))) == first_hash

# A completed campaign remains byte-idempotent on resume.
artifact_hashes = Dict(
    item["artifact"] => item["artifact_sha256"]
    for item in complete["items"])
repeat_index = run_campaign(plan, root)
@test Dict(
    item["artifact"] => item["artifact_sha256"]
    for item in repeat_index["items"]) == artifact_hashes

replayed = replay_exhaustion(plan, root)
@test replayed["claim_grade"] == "REPLAYED_EXHAUSTION"
@test replayed["scientific_exhaustion_claim"] === true
@test replayed["accepted_ring_count"] == 4
@test replayed["checks"]["prefix_cover_exact"] === true
@test replayed["checks"]["all_subtrees_freshly_replayed"] === true
@test replayed["checks"]["all_accepted_rings_rung0_proved"] === true
replay_path = joinpath(root, "replay.json")
@test write_replay(replay_path, replayed)
@test !write_replay(replay_path, replayed)

# Prefix depth repartitions the tree but cannot change the exact ring union.
depth_zero_root = joinpath(work, "depth-zero")
depth_zero_plan = build_plan(
    3;
    prefix_depth = 0,
    code_snapshot = snapshot)
depth_zero_index = run_campaign(depth_zero_plan, depth_zero_root)
@test depth_zero_index["campaign_state"] ==
    "COMPLETE_UNREPLAYED"
depth_zero_replay = replay_exhaustion(
    depth_zero_plan, depth_zero_root)
@test depth_zero_replay["accepted_ring_count"] == 4
@test depth_zero_replay["accepted_ring_list_sha256"] ==
    replayed["accepted_ring_list_sha256"]
@test canonical_json(depth_zero_replay["rings"]) ==
    canonical_json(replayed["rings"])

# Rank one follows the same generic artifact/replay contract.
rank_one_root = joinpath(work, "rank-one")
rank_one_plan = build_plan(
    1;
    code_snapshot = snapshot)
run_campaign(rank_one_plan, rank_one_root)
rank_one_replay = replay_exhaustion(
    rank_one_plan, rank_one_root)
@test rank_one_replay["accepted_ring_count"] == 1

# A fresh process loads rank one's empty prefix as an untyped JSON array.  The
# persisted-plan path must reconstruct a typed empty integer prefix rather than
# work only while the original in-memory plan remains available.
persisted_rank_one_plan = load_canonical_document(
    joinpath(rank_one_root, "plan.json"))
persisted_rank_one_replay = replay_exhaustion(
    persisted_rank_one_plan, rank_one_root)
@test canonical_json(persisted_rank_one_replay) ==
    canonical_json(rank_one_replay)

# Boolean/float lookalikes are not exact integer evidence, even where Julia
# equality would identify them with zero or one. Reject before unit reuse.
for mutate in (
        leaf -> (leaf["rank"] = true),
        leaf -> (leaf["dual"][1] = true),
        leaf -> (leaf["aut_order"] = true),
        leaf -> (leaf["pair_count"] = false),
        leaf -> (leaf["N"][1][4] = true),
        leaf -> (leaf["N"][1][4] = 1.0))
    leaf = CanonicalIdentity.loads_exact_json(canonical_json(only(rank_one_replay["rings"])))
    # Use an untyped list so this test cannot coerce a Boolean back to Int.
    leaf["dual"] = Any[leaf["dual"]...]
    mutate(leaf)
    @test_throws L0Exhaustion.ExhaustionIntegrityError L0Exhaustion._decode_ring(leaf, 1, [1])
end

# One counter mutation is rejected both during resume and during replay.
tamper_root = joinpath(work, "tamper")
tamper_plan = build_plan(
    2;
    prefix_depth = 1,
    code_snapshot = snapshot)
run_campaign(tamper_plan, tamper_root)
tamper_relative =
    tamper_plan["layouts"][1]["subtrees"][1]["artifact"]
tamper_path = joinpath(
    tamper_root, split(tamper_relative, '/')...)
tampered = load_canonical_document(tamper_path)
tampered["counters"]["nodes"] += 1
open(tamper_path, "w") do io
    write(io, canonical_json(tampered))
end
@test_throws L0Exhaustion.ExhaustionIntegrityError run_campaign(
    tamper_plan, tamper_root)
@test_throws L0Exhaustion.ExhaustionIntegrityError replay_exhaustion(
    tamper_plan, tamper_root)

# Duplicate keys are rejected before materialization.
duplicate_path = joinpath(work, "duplicate.json")
open(duplicate_path, "w") do io
    write(io, """{"schema":"x","schema":"y"}""")
end
@test_throws L0Exhaustion.ExhaustionIntegrityError load_canonical_document(
    duplicate_path)

bad_plan = deepcopy(plan)
bad_plan["layouts"][1]["subtrees"][1]["prefix"][1] =
    1 - bad_plan["layouts"][1]["subtrees"][1]["prefix"][1]
@test_throws L0Exhaustion.ExhaustionIntegrityError validate_plan(
    bad_plan)

println(
    "l0_exhaustion_test: durable partial state, lossless resume, "
    * "prefix-cover replay, rung-0 union, and tamper controls pass")

# The same owner is qualified for the partial-canonical and incremental
# algorithms. These tests still assert their different claim/counter contracts.
include(joinpath(@__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(@__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))
include(joinpath(@__DIR__, "l0_exhaustion_campaign.jl"))

const EXHAUSTION = L0Exhaustion
const CLI = L0ExhaustionCampaign

function rejects(action)
    try
        action()
    catch
        return
    end
    error("invalid v2 candidate exhaustion state was accepted")
end

function partial_and_incremental_controls()
    snapshot = repeat("a", 40)
    plan = EXHAUSTION.build_plan(3; prefix_depth = 2, code_snapshot = snapshot,
        execution_profile=EXHAUSTION.PARTIAL_EXECUTION_PROFILE)
    @test canonical_json(EXHAUSTION.validate_plan(plan)) == canonical_json(plan)
    @test plan["enumerator_ruleset"] == EXHAUSTION.PARTIAL_ENUMERATOR_RULESET
    @test plan["authorities"] == EXHAUSTION._FALSE_AUTHORITIES
    @test any(
        row["path"] ==
            "prototype/jl/src/L0PartialCanonicalPruningCandidate.jl"
        for row in plan["implementation_sources"])
    @test any(
        row["path"] ==
            "prototype/jl/l0_exhaustion_campaign.jl"
        for row in plan["implementation_sources"])
    @test plan["runtime_profile"] == EXHAUSTION._runtime_profile()
    @test plan["runtime_profile"]["julia_threads"] == Threads.nthreads()

    if Threads.nthreads() > 1
        # A blocked first item must not strand the next item in the same
        # static chunk.  The timer is only a deadlock guard: the assertion is
        # the causal observation that item 2 itself released item 1.
        release_first = Base.Event()
        second_released_first = Ref(false)
        fallback = Timer(_timer -> notify(release_first), 2.0)
        EXHAUSTION._parallel_each!(collect(1:8)) do index
            if index == 1
                wait(release_first)
            elseif index == 2
                second_released_first[] = true
                notify(release_first)
            end
        end
        close(fallback)
        @test second_released_first[]
    end

    progress_line = mktemp() do _path, io
        redirect_stderr(io) do
            CLI._progress_callback()((
                phase = "L0_PARTIAL_CANONICAL_SUBTREE",
                state = "OBSERVED",
                nodes = 100,
                associativity_prunes = 2,
                canonical_prunes = 3,
                leaves = 4,
                accepts = 1,
                percentage = nothing,
                eta = nothing,
                scientific_authority = false,
                execution_authority = false,
                resume_authority = false,
                standalone_authority = false,
                context = "RUN",
                unit_kind = "subtree",
                unit_id = "L0PC2S-sha256-" * repeat("a", 64),
                unit_ordinal = 2,
                unit_count = 7,
                layout_index = 1,
                subtree_index = 2,
            ))
        end
        flush(io)
        seekstart(io)
        read(io, String)
    end
    @test startswith(progress_line, CLI.PROGRESS_PREFIX)
    progress_document = CanonicalIdentity.loads_exact_json(chomp(
        progress_line[length(CLI.PROGRESS_PREFIX) + 1:end]))
    @test progress_document["schema"] == CLI.PROGRESS_SCHEMA
    @test progress_document["unit_ordinal"] == 2
    @test progress_document["unit_count"] == 7
    @test progress_document["scientific_authority"] === false
    rejects(() -> CLI._parse_options(["--unknown", "1"], ("--known",)))
    rejects(() -> CLI._parse_options(
        ["--known", "1", "--known", "2"], ("--known",)))
    rejects(() -> CLI._require_external_target(CLI.REPO))
    @test CLI._require_runtime() === nothing

    # Reference v1 permits Julia's ordinary multi-depot layout. All declared
    # depots remain protected, even absent descendants of a symbolic parent.
    mktempdir() do root
        original_depots = copy(DEPOT_PATH)
        first_depot = mkdir(joinpath(root, "first"))
        second_depot = mkdir(joinpath(root, "second"))
        link = joinpath(root, "alias")
        symlink(second_depot, link)
        try
            empty!(DEPOT_PATH)
            append!(DEPOT_PATH, [first_depot, joinpath(link, "future", "depot")])
            outside = joinpath(root, "result")
            @test CLI._require_external_target(outside) == joinpath(realpath(root), "result")
            rejects(() -> CLI._require_external_target(first_depot))
            rejects(() -> CLI._require_external_target(joinpath(first_depot, "result")))
            rejects(() -> CLI._require_external_target(second_depot))
            rejects(() -> CLI._require_external_target(root))
            rejects(() -> CLI._require_runtime()) # Candidate profiles still require one depot.
        finally
            empty!(DEPOT_PATH)
            append!(DEPOT_PATH, original_depots)
        end
    end

    mktempdir() do root
        partial = EXHAUSTION.run_campaign(
            plan, root; operational_max_new_subtrees = 1)
        @test partial["completed_subtrees"] == 1
        @test partial["pending_subtrees"] ==
            partial["total_subtrees"] - 1
        @test partial["candidate_replay_complete"] === false
        @test partial["authorities"] == EXHAUSTION._FALSE_AUTHORITIES

        # Simulate a crash after a complete immutable subtree artifact was
        # published but before the derived index was replaced.  The next run
        # must deep-validate and reuse that whole subtree, not recompute it.
        rows = L0Exhaustion._expected_subtrees(plan)
        crash_row = rows[2]
        crash_artifact = EXHAUSTION._build_subtree_artifact(
            plan, crash_row.layout, crash_row.subtree)
        crash_path = joinpath(
            root, split(String(crash_row.subtree["artifact"]), '/')...)
        @test EXHAUSTION._write_new_canonical(crash_path, crash_artifact) === true
        stale_index = EXHAUSTION.load_canonical_document(joinpath(root, "index.json"))
        @test stale_index["items"][2]["state"] == "PENDING"
        crash_bytes = read(crash_path)
        observed = Any[]
        recovered = EXHAUSTION.run_campaign(
            plan,
            root;
            operational_max_new_subtrees = 1,
            progress_callback = event -> push!(observed, event))
        @test recovered["completed_subtrees"] == 3
        @test read(crash_path) == crash_bytes
        @test count(event -> event.state == "STARTED", observed) == 1
        @test all(event.context == "RUN" for event in observed)
        @test all(event.unit_kind == "subtree" for event in observed)
        @test all(event.unit_count == length(rows) for event in observed)
        @test length(unique(event.unit_id for event in observed)) == 1

        complete = EXHAUSTION.run_campaign(plan, root)
        @test complete["completed_subtrees"] == complete["total_subtrees"]
        @test complete["pending_subtrees"] == 0
        @test EXHAUSTION.run_campaign(plan, root) == complete

        replay_events = Any[]
        replay = EXHAUSTION.replay_exhaustion(
            plan,
            root;
            progress_callback = event -> push!(replay_events, event))
        @test replay["accepted_ring_count"] == 4
        @test replay["candidate_replay_complete"] === true
        @test replay["claim_grade"] ==
            "NONAUTHORITATIVE_CANDIDATE_REPLAY"
        @test replay["authorities"] == EXHAUSTION._FALSE_AUTHORITIES
        @test replay["checks"]["partial_canonical_rule_replayed"] === true
        @test count(event -> event.state == "STARTED", replay_events) ==
            replay["replayed_subtrees"]
        @test all(event.context == "REPLAY" for event in replay_events)
        @test sort(unique(event.unit_ordinal for event in replay_events)) ==
            collect(1:replay["replayed_subtrees"])
        EXHAUSTION.write_replay(joinpath(root, "replay.json"), replay)
        @test EXHAUSTION.load_canonical_document(joinpath(root, "replay.json")) ==
            replay

        v1_plan = L0Exhaustion.build_plan(
            3; prefix_depth = 2, code_snapshot = snapshot)
        v1_root = joinpath(root, "v1-control")
        L0Exhaustion.run_campaign(v1_plan, v1_root)
        v1_replay = L0Exhaustion.replay_exhaustion(v1_plan, v1_root)
        @test canonical_json(replay["rings"]) ==
            canonical_json(v1_replay["rings"])

        first_row = first(L0Exhaustion._expected_subtrees(plan))
        artifact_path = joinpath(
            root, split(String(first_row.subtree["artifact"]), '/')...)
        artifact = EXHAUSTION.load_canonical_document(artifact_path)
        artifact["counters"]["canonical_prunes"] += 1
        open(artifact_path, "w") do io
            write(io, canonical_json(artifact))
        end
        rejects(() -> EXHAUSTION.run_campaign(plan, root))
        rejects(() -> EXHAUSTION.replay_exhaustion(plan, root))
    end

    mktempdir() do parent
        root = joinpath(parent, "fresh", "nested", "campaign")
        index = EXHAUSTION.run_campaign(
            plan, root; operational_max_new_subtrees = 1)
        @test index["completed_subtrees"] == 1
        @test isfile(joinpath(root, "plan.json"))
        @test isfile(joinpath(root, "index.json"))
        @test !islink(root)
    end

    mktempdir() do parent
        real_root = joinpath(parent, "real")
        mkdir(real_root)
        linked_root = joinpath(parent, "linked")
        symlink(real_root, linked_root)
        rejects(() -> EXHAUSTION.run_campaign(plan, linked_root))
    end

    mktempdir() do root
        EXHAUSTION.run_campaign(plan, root; operational_max_new_subtrees = 1)
        index_path = joinpath(root, "index.json")
        bad_index = EXHAUSTION.load_canonical_document(index_path)
        bad_index["completed_subtrees"] = true
        open(index_path, "w") do io
            write(io, L0Exhaustion._canonical_bytes(bad_index))
        end
        rejects(() -> EXHAUSTION.run_campaign(plan, root))
    end

    mktempdir() do root
        observer_calls = Ref(0)
        index = EXHAUSTION.run_campaign(
            plan,
            root;
            operational_max_new_subtrees = 2,
            progress_callback = _event -> begin
                observer_calls[] += 1
                error("focused campaign observer failure")
            end)
        @test index["completed_subtrees"] == 2
        @test observer_calls[] == 1
    end

    bad_authority = deepcopy(plan)
    bad_authority["authorities"]["scientific_authority"] = true
    rejects(() -> EXHAUSTION.validate_plan(bad_authority))

    incremental_plan = EXHAUSTION.build_plan(
        3; prefix_depth=2, code_snapshot=snapshot,
        execution_profile=EXHAUSTION.INCREMENTAL_EXECUTION_PROFILE)
    @test EXHAUSTION.validate_plan(incremental_plan) == incremental_plan
    @test incremental_plan["schema"] == EXHAUSTION.INCREMENTAL_PLAN_SCHEMA
    @test startswith(incremental_plan["plan_id"], "L0PC3P-sha256-")
    @test all(
        startswith(subtree["subtree_id"], "L0PC3S-sha256-")
        for layout in incremental_plan["layouts"]
        for subtree in layout["subtrees"])
    @test incremental_plan["execution_profile"] ==
        EXHAUSTION.INCREMENTAL_EXECUTION_PROFILE
    @test incremental_plan["incremental_associativity_activated"] === true
    @test incremental_plan["enumerator_ruleset"] ==
        EXHAUSTION.INCREMENTAL_ENUMERATOR_RULESET
    @test incremental_plan["activation_evidence"] ==
        EXHAUSTION._activation_reference()
    @test incremental_plan["activation_evidence"][
        "separate_versioned_activation_change_implemented"] === true
    @test any(
        row["path"] ==
            "prototype/jl/src/L0IncrementalAssociativityCandidate.jl"
        for row in incremental_plan["implementation_sources"])
    changed_activation = deepcopy(incremental_plan)
    changed_activation["activation_evidence"][
        "candidate_faster_observed"] = false
    rejects(() -> EXHAUSTION.validate_plan(changed_activation))

    mktempdir() do parent
        baseline_root = joinpath(parent, "baseline")
        root = joinpath(parent, "incremental")
        baseline_index = EXHAUSTION.run_campaign(plan, baseline_root)
        partial_incremental = EXHAUSTION.run_campaign(
            incremental_plan, root; operational_max_new_subtrees=1)
        @test partial_incremental["completed_subtrees"] == 1
        @test partial_incremental["pending_subtrees"] ==
            partial_incremental["total_subtrees"] - 1
        index = EXHAUSTION.run_campaign(incremental_plan, root)
        @test index["schema"] == EXHAUSTION.INCREMENTAL_INDEX_SCHEMA
        @test index["completed_subtrees"] == index["total_subtrees"]
        @test index["total_subtrees"] == baseline_index["total_subtrees"]
        baseline_rows = L0Exhaustion._expected_subtrees(plan)
        rows = L0Exhaustion._expected_subtrees(incremental_plan)
        @test length(rows) == length(baseline_rows)
        for (baseline_row, row) in zip(baseline_rows, rows)
            baseline_artifact = EXHAUSTION.load_canonical_document(joinpath(
                baseline_root,
                split(String(baseline_row.subtree["artifact"]), '/')...))
            artifact = EXHAUSTION.load_canonical_document(joinpath(
                root, split(String(row.subtree["artifact"]), '/')...))
            @test artifact["counters"]["nodes"] ==
                baseline_artifact["counters"]["nodes"]
            @test artifact["counters"]["associativity_prunes"] ==
                baseline_artifact["counters"]["associativity_prunes"]
            @test artifact["counters"]["canonical_prunes"] ==
                baseline_artifact["counters"]["canonical_prunes"]
            @test artifact["counters"]["leaves"] ==
                baseline_artifact["counters"]["leaves"]
            @test artifact["counters"]["accepts"] ==
                baseline_artifact["counters"]["accepts"]
            @test canonical_json(artifact["accepted_leaves"]) ==
                canonical_json(baseline_artifact["accepted_leaves"])
        end
        first_artifact = EXHAUSTION.load_canonical_document(joinpath(
            root, split(String(first(rows).subtree["artifact"]), '/')...))
        @test first_artifact["schema"] == EXHAUSTION.INCREMENTAL_SUBTREE_SCHEMA
        @test first_artifact["counters"][
            "incremental_associativity_equation_checks"] > 0
        replay = EXHAUSTION.replay_exhaustion(incremental_plan, root)
        baseline_replay = EXHAUSTION.replay_exhaustion(plan, baseline_root)
        @test replay["schema"] == EXHAUSTION.INCREMENTAL_REPLAY_SCHEMA
        @test replay["incremental_associativity_activated"] === true
        @test replay["accepted_ring_count"] == 4
        @test canonical_json(replay["rings"]) ==
            canonical_json(baseline_replay["rings"])
        @test replay["checks"][
            "incremental_associativity_profile_replayed"] === true
        @test replay["checks"][
            "full_associativity_rechecked_at_every_leaf"] === true
        @test replay["authorities"] == EXHAUSTION._FALSE_AUTHORITIES
        EXHAUSTION.write_replay(joinpath(root, "replay.json"), replay)
    end

    println(
        "l0_exhaustion_test: partial/incremental PASS ",
        "rank=3 rings=4 partial_resume=true fresh_replay=true ",
        "v1_ring_bytes_equal=true incremental_v3=true ",
        "all_authorities=false")
end

partial_and_incremental_controls()
