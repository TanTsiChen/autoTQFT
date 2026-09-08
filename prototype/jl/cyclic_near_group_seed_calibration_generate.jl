#!/usr/bin/env julia
"""Freeze the Z5 equal-slot seed plan and deterministic control payload."""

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
    "usage: cyclic_near_group_seed_calibration_generate.jl " *
    "TARGET.json PLAN.json MECHANICAL.json")

target_path = abspath(ARGS[1])
plan_path = abspath(ARGS[2])
mechanical_path = abspath(ARGS[3])
isfile(target_path) || error("seed calibration target is unavailable")
for output in (plan_path, mechanical_path)
    ispath(output) && error("seed calibration outputs must be fresh")
    isdir(dirname(output)) ||
        error("seed calibration output parent is unavailable")
end
dirname(plan_path) == dirname(mechanical_path) ||
    error("seed calibration outputs must share one parent")

target_progress = verifier_progress_callback(
    "cyclic_near_group_seed_calibration",
    "FRESH_TARGET_BINDING",
    basename(target_path);
    unit_kind="PAIRING_PARAMETER")
target = load_equation_target_artifact(
    target_path; progress=target_progress).document
plan = build_z5_seed_calibration_plan(target)
mechanical = build_mechanical_seed_proposal_artifact(plan, target)
plan_raw = write_seed_calibration_plan(plan_path, plan, target)
mechanical_raw = write_seed_proposal_artifact(
    mechanical_path, mechanical, plan, target)

summary = Dict{String,Any}(
    "schema" => "cyclic-near-group-seed-calibration-generation@v1-candidate",
    "experiment_key" => plan["body"]["experiment_key"],
    "target_artifact_id" => target["artifact_id"],
    "plan_id" => plan["plan_id"],
    "mechanical_proposal_id" => mechanical["proposal_id"],
    "branch_count" => target["body"]["base_branch_count"],
    "seed_slots_per_branch_per_arm" =>
        plan["body"]["equal_seed_slots_per_branch"],
    "seed_slots_per_arm" => plan["body"]["total_seed_slots_per_arm"],
    "feedback_round_count" => plan["body"]["feedback_round_count"],
    "plan_byte_count" => length(plan_raw),
    "plan_sha256" => bytes2hex(SHA.sha256(plan_raw)),
    "mechanical_byte_count" => length(mechanical_raw),
    "mechanical_sha256" => bytes2hex(SHA.sha256(mechanical_raw)),
    "llm_response_present" => false,
    "complete_category_outcomes_executed" => false,
    "equivalence_executed" => false,
    "external_comparison_executed" => false,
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
