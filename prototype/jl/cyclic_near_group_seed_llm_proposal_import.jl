#!/usr/bin/env julia
"""Import one bounded clean-context Z5 seed response as an untrusted arm."""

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

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedExperimentArtifact
using .Verify

length(ARGS) == 4 || error(
    "usage: cyclic_near_group_seed_llm_proposal_import.jl " *
    "TARGET.json PLAN.json RESPONSE.json FRESH_PROPOSAL.json")

target_path, plan_path, response_path, output_path = abspath.(ARGS)
all(isfile, (target_path, plan_path, response_path)) ||
    error("seed LLM import input is unavailable")
ispath(output_path) && error("seed LLM proposal output must be fresh")
isdir(dirname(output_path)) ||
    error("seed LLM proposal output parent is unavailable")
output_path in (target_path, plan_path, response_path) &&
    error("seed LLM proposal output overlaps an exact input")

target = load_equation_target_artifact(target_path).document
plan = load_seed_calibration_plan(plan_path, target)
response = CyclicNearGroupInvariantArtifact._load_canonical_document(
    response_path)
proposal = build_llm_seed_proposal_artifact(response, plan, target)
proposal_raw = write_seed_proposal_artifact(
    output_path, proposal, plan, target)
response_raw = read(response_path)

summary = Dict{String,Any}(
    "schema" =>
        "cyclic-near-group-seed-llm-proposal-import@v1-candidate",
    "plan_id" => plan["plan_id"],
    "target_artifact_id" => target["artifact_id"],
    "proposal_id" => proposal["proposal_id"],
    "proposal_slot_count" => proposal["body"]["proposal_slot_count"],
    "response_byte_count" => length(response_raw),
    "response_sha256" => bytes2hex(SHA.sha256(response_raw)),
    "proposal_byte_count" => length(proposal_raw),
    "proposal_sha256" => bytes2hex(SHA.sha256(proposal_raw)),
    "clean_context_requested" => true,
    "clean_context_mechanically_attested" => false,
    "solver_or_verifier_feedback_consumed_by_importer" => false,
    "complete_category_outcomes_executed" => false,
    "scientific_authority" => false,
    "negative_authority" => false,
    "equivalence_authority" => false,
    "proposal_method_advantage_authority" => false,
    "permanent_proposer_share_authority" => false,
    "novelty_authority" => false,
    "release_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
)
print(stdout, Verify.SpecIO.canonical_json(summary), "\n")
