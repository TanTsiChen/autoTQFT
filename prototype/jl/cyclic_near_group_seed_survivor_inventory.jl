#!/usr/bin/env julia
"""Reopen one complete Z5 seed arm and emit its exact survivor inventory."""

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
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedEvaluation.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedSurvivorInventory.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedExperimentArtifact
using .CyclicNearGroupSeedSurvivorInventory
using .ScientificExactVerifierProgress
using .Verify

length(ARGS) == 5 || error(
    "usage: cyclic_near_group_seed_survivor_inventory.jl " *
    "TARGET.json PLAN.json PROPOSAL.json COMPLETED_EVALUATION_ROOT " *
    "FRESH_INVENTORY.json")

target_argument, plan_argument, proposal_argument,
evaluation_argument, output_argument = ARGS
repository_root = realpath(normpath(joinpath(@__DIR__, "..", "..")))
target_path = abspath(target_argument)
plan_path = abspath(plan_argument)
proposal_path = abspath(proposal_argument)
all(isfile, (target_path, plan_path, proposal_path)) ||
    error("seed survivor inventory input is unavailable")
target = load_equation_target_artifact(target_path).document
plan = load_seed_calibration_plan(plan_path, target)
proposal = load_seed_proposal_artifact(
    proposal_path, plan, target).document
arm = proposal["body"]["arm"]
progress = verifier_progress_callback(
    "cyclic_near_group_seed_survivor_inventory",
    "COMPLETED_SEED_HANDOFF_CURRENT_EXACT_REPLAY",
    arm * "-z5-calibration"; unit_kind="SEED_SLOT")

inventory = build_seed_survivor_inventory(
    evaluation_argument, plan, target, proposal;
    repository_root=repository_root, progress=progress)
# The document was constructed from the complete current-checker handoff in
# this process.  Write those exact bytes directly; the public arbitrary-input
# writer retains standalone revalidation for every other caller.
CyclicNearGroupInvariantArtifact._write_canonical_document(
    output_argument, inventory)
body = inventory["body"]
summary = Dict{String,Any}(
    "schema" => "cyclic-near-group-seed-survivor-inventory-summary@v1-candidate",
    "inventory_id" => inventory["inventory_id"],
    "arm" => body["arm"],
    "slot_denominator" => body["slot_denominator"],
    "terminal_state_counts" => body["terminal_state_counts"],
    "total_residual_evaluations" => body["total_residual_evaluations"],
    "exact_invariant_occurrence_count" =>
        body["exact_invariant_occurrence_count"],
    "distinct_exact_invariant_coordinate_key_count" =>
        body["distinct_exact_invariant_coordinate_key_count"],
    "coordinate_keys_are_category_identities" => false,
    "complete_f_compilation_executed" => false,
    "general_matrix_pentagon_verification_executed" => false,
    "scientific_authority" => false,
    "category_validity_authority" => false,
    "category_identity_authority" => false,
    "negative_authority" => false,
)
print(stdout, Verify.SpecIO.canonical_json(summary), "\n")
