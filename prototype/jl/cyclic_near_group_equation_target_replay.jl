#!/usr/bin/env julia
"""Fresh-process exact re-derivation of one cyclic near-group target."""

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

length(ARGS) == 1 || error(
    "usage: cyclic_near_group_equation_target_replay.jl TARGET.json")

path = abspath(ARGS[1])
isfile(path) || error("cyclic near-group target input is unavailable")
raw = read(path)
progress = verifier_progress_callback(
    "cyclic_near_group_equation_target",
    "FRESH_PROCESS_TARGET_REDERIVATION",
    basename(path);
    unit_kind="PAIRING_PARAMETER")
validated = load_equation_target_artifact(path; progress=progress)
body = validated.document["body"]

summary = Dict{String,Any}(
    "schema" => "cyclic-near-group-equation-target-replay@v1-candidate",
    "artifact_id" => validated.document["artifact_id"],
    "target_role" => body["target_role"],
    "target_key" => body["target_key"],
    "order" => body["order"],
    "base_branch_count" => length(validated.branches),
    "per_branch_residual_count" =>
        body["equation_denominator"]["per_branch_residual_count"],
    "all_branch_residual_slot_count" =>
        body["equation_denominator"]["all_branch_residual_slot_count"],
    "target_byte_count" => length(raw),
    "target_sha256" => bytes2hex(SHA.sha256(raw)),
    "fresh_process_same_implementation_rederivation_passed" => true,
    "independent_implementation_replay_executed" => false,
    "b_values_present" => false,
    "category_coordinates_present" => false,
    "category_verdict_present" => false,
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
