#!/usr/bin/env julia
"""Reopen one completed survivor compilation under the current checker."""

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
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedSurvivorCompilation.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .CyclicNearGroupSeedSurvivorCompilation
using .ScientificExactVerifierProgress
using .Verify

length(ARGS) == 3 || error(
    "usage: cyclic_near_group_seed_survivor_compilation_replay.jl " *
    "COMPILATION_ROOT INVENTORY.json SURVIVOR_ORDINAL")

root_argument, inventory_argument, ordinal_argument = ARGS
inventory_path = abspath(inventory_argument)
isfile(inventory_path) || error("seed survivor inventory is unavailable")
survivor_ordinal = try
    parse(Int, ordinal_argument)
catch caught
    error("survivor ordinal is not an integer: " * sprint(showerror, caught))
end
survivor_ordinal >= 1 || error("survivor ordinal must be positive")
repository_root = realpath(normpath(joinpath(@__DIR__, "..", "..")))
progress = verifier_progress_callback(
    "cyclic_near_group_seed_survivor_compilation",
    "CURRENT_COMPILATION_REOPEN",
    "z5-survivor-$survivor_ordinal";
    unit_kind="EXACT_CONSTRUCTION_CHECK")

receipt = reopen_seed_survivor_compilation(
    root_argument, inventory_path, survivor_ordinal;
    repository_root=repository_root, progress=progress)
body = receipt["body"]
summary = Dict{String,Any}(
    "schema" =>
        "cyclic-near-group-seed-survivor-compilation-replay@v1-candidate",
    "compilation_id" => receipt["compilation_id"],
    "inventory_id" => body["inventory_id"],
    "survivor_ordinal" => body["survivor_ordinal"],
    "exact_invariant_coordinate_key" =>
        body["exact_invariant_coordinate_key"],
    "spec_byte_count" => body["spec_byte_count"],
    "spec_sha256" => body["spec_sha256"],
    "fusion_nonzero_row_count" => body["fusion_nonzero_row_count"],
    "F_coordinate_count" => body["F_coordinate_count"],
    "R_coordinate_count" => body["R_coordinate_count"],
    "current_exact_survivor_replay" => true,
    "complete_fusion_table_replayed" => true,
    "complete_F_coordinate_coverage_replayed" => true,
    "general_matrix_pentagon_verification_executed" => false,
    "category_validity_authority" => false,
    "category_identity_authority" => false,
    "resume_authority" => false,
    "scientific_authority" => false,
)
print(stdout, Verify.SpecIO.canonical_json(summary), "\n")
