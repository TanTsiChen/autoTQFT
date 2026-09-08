#!/usr/bin/env julia
"""Freeze one method-neutral cyclic near-group equation target.

The target contains every mechanically derived pairing/a/c branch and the
finite b-equation denominator, but no b values, F/R coordinates, category
verdict, equivalence result, comparison answer, or proposal-method choice.
"""

using SHA

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .CyclicNearGroupInvariantArtifact
using .ScientificExactVerifierProgress
using .Verify

length(ARGS) == 4 || error(
    "usage: cyclic_near_group_equation_target_generate.jl " *
    "ROLE ORDER TARGET_KEY OUTPUT.json")

target_role = ARGS[1]
order = tryparse(Int, ARGS[2])
order === nothing && error("cyclic near-group target order is not an Int")
target_key = ARGS[3]
output = abspath(ARGS[4])
ispath(output) && error("cyclic near-group target output must be fresh")
isdir(dirname(output)) ||
    error("cyclic near-group target output parent is absent")

build_progress = verifier_progress_callback(
    "cyclic_near_group_equation_target",
    "EXACT_TARGET_DERIVATION",
    target_key * "-build";
    unit_kind="PAIRING_PARAMETER")
document = build_equation_target_artifact(
    order;
    target_role=target_role,
    target_key=target_key,
    progress=build_progress)

replay_progress = verifier_progress_callback(
    "cyclic_near_group_equation_target",
    "SAME_IMPLEMENTATION_TARGET_REDERIVATION",
    target_key * "-write-replay";
    unit_kind="PAIRING_PARAMETER")
raw = write_equation_target_artifact(
    output, document; progress=replay_progress)
body = document["body"]

summary = Dict{String,Any}(
    "schema" => "cyclic-near-group-equation-target-generation@v1-candidate",
    "artifact_id" => document["artifact_id"],
    "target_role" => target_role,
    "target_key" => target_key,
    "order" => order,
    "pairing_parameter_count" => length(body["pairing_parameters"]),
    "base_branch_count" => body["base_branch_count"],
    "b_coordinate_count_per_branch" =>
        body["b_coordinate_count_per_branch"],
    "per_branch_residual_count" =>
        body["equation_denominator"]["per_branch_residual_count"],
    "all_branch_residual_slot_count" =>
        body["equation_denominator"]["all_branch_residual_slot_count"],
    "target_byte_count" => length(raw),
    "target_sha256" => bytes2hex(SHA.sha256(raw)),
    "same_implementation_exact_rederivation_passed" => true,
    "independent_implementation_replay_executed" => false,
    "b_values_present" => false,
    "category_coordinates_present" => false,
    "category_verdict_present" => false,
    "proposal_method_selected" => false,
    "scientific_authority" => false,
    "category_existence_authority" => false,
    "candidate_search_completeness_authority" => false,
    "equivalence_authority" => false,
    "external_comparison_authority" => false,
    "novelty_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
)
print(stdout, Verify.SpecIO.canonical_json(summary), "\n")
