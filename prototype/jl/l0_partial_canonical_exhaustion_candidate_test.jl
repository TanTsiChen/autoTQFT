"""Durable resume/replay controls for the no-authority enum@v2 candidate."""

using Test

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalExhaustionCandidate.jl"))
include(joinpath(
    @__DIR__, "l0_partial_canonical_exhaustion_candidate_campaign.jl"))

using .CanonicalIdentity: canonical_json
using .L0Exhaustion
using .L0PartialCanonicalExhaustionCandidate

const V2 = L0PartialCanonicalExhaustionCandidate
const CLI = L0PartialCanonicalExhaustionCandidateCampaign

function rejects(action)
    try
        action()
    catch
        return
    end
    error("invalid v2 candidate exhaustion state was accepted")
end

function main()
    snapshot = repeat("a", 40)
    plan = V2.build_plan(3; prefix_depth = 2, code_snapshot = snapshot)
    @test canonical_json(V2.validate_plan(plan)) == canonical_json(plan)
    @test plan["enumerator_ruleset"] == V2.ENUMERATOR_RULESET
    @test plan["authorities"] == V2._FALSE_AUTHORITIES
    @test any(
        row["path"] ==
            "prototype/jl/src/L0PartialCanonicalPruningCandidate.jl"
        for row in plan["implementation_sources"])
    @test any(
        row["path"] ==
            "prototype/jl/l0_partial_canonical_exhaustion_candidate_campaign.jl"
        for row in plan["implementation_sources"])
    @test plan["runtime_profile"] == V2._runtime_profile()
    @test plan["runtime_profile"]["julia_threads"] == Threads.nthreads()

    if Threads.nthreads() > 1
        # A blocked first item must not strand the next item in the same
        # static chunk.  The timer is only a deadlock guard: the assertion is
        # the causal observation that item 2 itself released item 1.
        release_first = Base.Event()
        second_released_first = Ref(false)
        fallback = Timer(_timer -> notify(release_first), 2.0)
        V2._parallel_each!(collect(1:8)) do index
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

    mktempdir() do root
        partial = V2.run_campaign(
            plan, root; operational_max_new_subtrees = 1)
        @test partial["completed_subtrees"] == 1
        @test partial["pending_subtrees"] ==
            partial["total_subtrees"] - 1
        @test partial["candidate_replay_complete"] === false
        @test partial["authorities"] == V2._FALSE_AUTHORITIES

        # Simulate a crash after a complete immutable subtree artifact was
        # published but before the derived index was replaced.  The next run
        # must deep-validate and reuse that whole subtree, not recompute it.
        rows = L0Exhaustion._expected_subtrees(plan)
        crash_row = rows[2]
        crash_artifact = V2._build_subtree_artifact(
            plan, crash_row.layout, crash_row.subtree)
        crash_path = joinpath(
            root, split(String(crash_row.subtree["artifact"]), '/')...)
        @test V2._write_new_canonical(crash_path, crash_artifact) === true
        stale_index = V2.load_canonical_document(joinpath(root, "index.json"))
        @test stale_index["items"][2]["state"] == "PENDING"
        crash_bytes = read(crash_path)
        observed = Any[]
        recovered = V2.run_campaign(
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

        complete = V2.run_campaign(plan, root)
        @test complete["completed_subtrees"] == complete["total_subtrees"]
        @test complete["pending_subtrees"] == 0
        @test V2.run_campaign(plan, root) == complete

        replay_events = Any[]
        replay = V2.replay_candidate(
            plan,
            root;
            progress_callback = event -> push!(replay_events, event))
        @test replay["accepted_ring_count"] == 4
        @test replay["candidate_replay_complete"] === true
        @test replay["claim_grade"] ==
            "NONAUTHORITATIVE_CANDIDATE_REPLAY"
        @test replay["authorities"] == V2._FALSE_AUTHORITIES
        @test replay["checks"]["partial_canonical_rule_replayed"] === true
        @test count(event -> event.state == "STARTED", replay_events) ==
            replay["replayed_subtrees"]
        @test all(event.context == "REPLAY" for event in replay_events)
        @test sort(unique(event.unit_ordinal for event in replay_events)) ==
            collect(1:replay["replayed_subtrees"])
        V2.write_replay(joinpath(root, "replay.json"), replay)
        @test V2.load_canonical_document(joinpath(root, "replay.json")) ==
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
        artifact = V2.load_canonical_document(artifact_path)
        artifact["counters"]["canonical_prunes"] += 1
        open(artifact_path, "w") do io
            write(io, canonical_json(artifact))
        end
        rejects(() -> V2.run_campaign(plan, root))
        rejects(() -> V2.replay_candidate(plan, root))
    end

    mktempdir() do parent
        root = joinpath(parent, "fresh", "nested", "campaign")
        index = V2.run_campaign(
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
        rejects(() -> V2.run_campaign(plan, linked_root))
    end

    mktempdir() do root
        V2.run_campaign(plan, root; operational_max_new_subtrees = 1)
        index_path = joinpath(root, "index.json")
        bad_index = V2.load_canonical_document(index_path)
        bad_index["completed_subtrees"] = true
        open(index_path, "w") do io
            write(io, L0Exhaustion._canonical_bytes(bad_index))
        end
        rejects(() -> V2.run_campaign(plan, root))
    end

    mktempdir() do root
        observer_calls = Ref(0)
        index = V2.run_campaign(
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
    rejects(() -> V2.validate_plan(bad_authority))

    incremental_plan = V2.build_incremental_plan(
        3; prefix_depth=2, code_snapshot=snapshot)
    @test V2.validate_plan(incremental_plan) == incremental_plan
    @test incremental_plan["schema"] == V2.INCREMENTAL_PLAN_SCHEMA
    @test startswith(incremental_plan["plan_id"], "L0PC3P-sha256-")
    @test all(
        startswith(subtree["subtree_id"], "L0PC3S-sha256-")
        for layout in incremental_plan["layouts"]
        for subtree in layout["subtrees"])
    @test incremental_plan["execution_profile"] ==
        V2.INCREMENTAL_EXECUTION_PROFILE
    @test incremental_plan["incremental_associativity_activated"] === true
    @test incremental_plan["enumerator_ruleset"] ==
        V2.INCREMENTAL_ENUMERATOR_RULESET
    @test incremental_plan["activation_evidence"] ==
        V2._activation_reference()
    @test incremental_plan["activation_evidence"][
        "separate_versioned_activation_change_implemented"] === true
    @test any(
        row["path"] ==
            "prototype/jl/src/L0IncrementalAssociativityCandidate.jl"
        for row in incremental_plan["implementation_sources"])
    changed_activation = deepcopy(incremental_plan)
    changed_activation["activation_evidence"][
        "candidate_faster_observed"] = false
    rejects(() -> V2.validate_plan(changed_activation))

    mktempdir() do parent
        baseline_root = joinpath(parent, "baseline")
        root = joinpath(parent, "incremental")
        baseline_index = V2.run_campaign(plan, baseline_root)
        partial_incremental = V2.run_campaign(
            incremental_plan, root; operational_max_new_subtrees=1)
        @test partial_incremental["completed_subtrees"] == 1
        @test partial_incremental["pending_subtrees"] ==
            partial_incremental["total_subtrees"] - 1
        index = V2.run_campaign(incremental_plan, root)
        @test index["schema"] == V2.INCREMENTAL_INDEX_SCHEMA
        @test index["completed_subtrees"] == index["total_subtrees"]
        @test index["total_subtrees"] == baseline_index["total_subtrees"]
        baseline_rows = L0Exhaustion._expected_subtrees(plan)
        rows = L0Exhaustion._expected_subtrees(incremental_plan)
        @test length(rows) == length(baseline_rows)
        for (baseline_row, row) in zip(baseline_rows, rows)
            baseline_artifact = V2.load_canonical_document(joinpath(
                baseline_root,
                split(String(baseline_row.subtree["artifact"]), '/')...))
            artifact = V2.load_canonical_document(joinpath(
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
        first_artifact = V2.load_canonical_document(joinpath(
            root, split(String(first(rows).subtree["artifact"]), '/')...))
        @test first_artifact["schema"] == V2.INCREMENTAL_SUBTREE_SCHEMA
        @test first_artifact["counters"][
            "incremental_associativity_equation_checks"] > 0
        replay = V2.replay_candidate(incremental_plan, root)
        baseline_replay = V2.replay_candidate(plan, baseline_root)
        @test replay["schema"] == V2.INCREMENTAL_REPLAY_SCHEMA
        @test replay["incremental_associativity_activated"] === true
        @test replay["accepted_ring_count"] == 4
        @test canonical_json(replay["rings"]) ==
            canonical_json(baseline_replay["rings"])
        @test replay["checks"][
            "incremental_associativity_profile_replayed"] === true
        @test replay["checks"][
            "full_associativity_rechecked_at_every_leaf"] === true
        @test replay["authorities"] == V2._FALSE_AUTHORITIES
        V2.write_replay(joinpath(root, "replay.json"), replay)
    end

    println(
        "l0_partial_canonical_exhaustion_candidate_test: PASS ",
        "rank=3 rings=4 partial_resume=true fresh_replay=true ",
        "v1_ring_bytes_equal=true incremental_v3=true ",
        "all_authorities=false")
end

main()
