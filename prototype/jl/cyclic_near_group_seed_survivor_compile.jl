#!/usr/bin/env julia
"""Compile one exact Z5 seed survivor into a complete fusion-only spec."""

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

using .CyclicNearGroupSeedEvaluation
using .CyclicNearGroupSeedSurvivorCompilation
using .ScientificExactVerifierProgress
using .Verify

length(ARGS) == 3 || error(
    "usage: cyclic_near_group_seed_survivor_compile.jl " *
    "INVENTORY.json SURVIVOR_ORDINAL FRESH_OUTPUT_ROOT")

inventory_argument, ordinal_argument, output_argument = ARGS
inventory_path = abspath(inventory_argument)
isfile(inventory_path) || error("seed survivor inventory is unavailable")
survivor_ordinal = try
    parse(Int, ordinal_argument)
catch caught
    error("survivor ordinal is not an integer: " * sprint(showerror, caught))
end
survivor_ordinal >= 1 || error("survivor ordinal must be positive")
repository_root = realpath(normpath(joinpath(@__DIR__, "..", "..")))
code_identity = build_repository_code_identity(repository_root, @__DIR__)
progress = verifier_progress_callback(
    "cyclic_near_group_seed_survivor_compilation",
    "EXACT_SURVIVOR_TO_COMPLETE_F",
    "z5-survivor-$survivor_ordinal";
    unit_kind="EXACT_CONSTRUCTION_CHECK")

receipt = compile_seed_survivor_to_complete_f(
    inventory_path, survivor_ordinal, output_argument;
    repository_root=repository_root,
    code_identity=code_identity,
    progress=progress)
body = receipt["body"]
summary = Dict{String,Any}(
    "schema" => "cyclic-near-group-seed-survivor-compilation-summary@v1-candidate",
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
    "maximum_fusion_multiplicity" => body["maximum_fusion_multiplicity"],
    "complete_F_coordinate_emission" => true,
    "general_matrix_pentagon_verification_executed" => false,
    "category_validity_authority" => false,
    "category_identity_authority" => false,
    "resume_authority" => false,
    "scientific_authority" => false,
)
print(stdout, Verify.SpecIO.canonical_json(summary), "\n")
