#!/usr/bin/env julia
"""Fresh-process replay of the Z5 plan and mechanical seed denominator."""

using SHA

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedProposal.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExperimentArtifact.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedExperimentArtifact
using .ScientificExactVerifierProgress
using .Verify

length(ARGS) == 3 || error(
    "usage: cyclic_near_group_seed_calibration_replay.jl " *
    "TARGET.json PLAN.json MECHANICAL.json")

target_path, plan_path, mechanical_path = abspath.(ARGS)
all(isfile, (target_path, plan_path, mechanical_path)) ||
    error("seed calibration replay input is unavailable")
target_progress = verifier_progress_callback(
    "cyclic_near_group_seed_calibration",
    "FRESH_PROCESS_TARGET_REDERIVATION",
    basename(target_path);
    unit_kind="PAIRING_PARAMETER")
target = load_equation_target_artifact(
    target_path; progress=target_progress).document
plan = load_seed_calibration_plan(plan_path, target)
mechanical = load_seed_proposal_artifact(
    mechanical_path, plan, target).document
build_z5_seed_calibration_plan(target) == plan ||
    error("fresh process did not reproduce the calibration plan")
build_mechanical_seed_proposal_artifact(plan, target) == mechanical ||
    error("fresh process did not reproduce the mechanical denominator")

plan_raw = read(plan_path)
mechanical_raw = read(mechanical_path)
summary = Dict{String,Any}(
    "schema" => "cyclic-near-group-seed-calibration-replay@v1-candidate",
    "target_artifact_id" => target["artifact_id"],
    "plan_id" => plan["plan_id"],
    "mechanical_proposal_id" => mechanical["proposal_id"],
    "seed_slots_per_arm" => plan["body"]["total_seed_slots_per_arm"],
    "plan_byte_count" => length(plan_raw),
    "plan_sha256" => bytes2hex(SHA.sha256(plan_raw)),
    "mechanical_byte_count" => length(mechanical_raw),
    "mechanical_sha256" => bytes2hex(SHA.sha256(mechanical_raw)),
    "fresh_process_same_implementation_rederivation_passed" => true,
    "independent_implementation_replay_executed" => false,
    "llm_response_present" => false,
    "complete_category_outcomes_executed" => false,
    "scientific_authority" => false,
    "negative_authority" => false,
    "proposal_method_advantage_authority" => false,
    "permanent_proposer_share_authority" => false,
    "novelty_authority" => false,
    "release_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
)
print(stdout, Verify.SpecIO.canonical_json(summary), "\n")
