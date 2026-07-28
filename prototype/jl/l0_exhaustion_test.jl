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
