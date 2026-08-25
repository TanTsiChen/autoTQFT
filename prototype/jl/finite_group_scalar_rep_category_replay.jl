#!/usr/bin/env julia
"""Fresh general-verifier replay for one generated finite-group scalar spec."""

using JSON

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .ScientificExactVerifierProgress

length(ARGS) == 2 || error(
    "usage: finite_group_scalar_rep_category_replay.jl FAMILY SPEC.json")

family_name = ARGS[1]
family_name in ("Rep(D20)", "Rep(D26)", "Rep(Dic5)") ||
    error("unsupported finite-group rank-eight family")
path = abspath(ARGS[2])
isfile(path) || error("finite-group scalar replay input is unavailable")

verification = Verify.verify_closed_scalar_object(
    path; progress = verifier_progress_callback(
        "finite_group_scalar_rep_category",
        "FRESH_GENERAL_REPLAY",
        family_name * "-closed-scalar"))
fusion = verification.fusion
braided = verification.braided
classification = verification.classification
positive = (
    fusion[1] == :PROVED &&
    braided !== nothing && braided[1] == :PROVED &&
    classification !== nothing && classification[1] == :symmetric)

document = Dict{String,Any}(
    "schema" => "finite-group-scalar-rep-category-replay@v1-candidate",
    "category_family" => family_name,
    "fusion_status" => String(fusion[1]),
    "fusion_message" => String(fusion[2]),
    "braided_status" => braided === nothing ? nothing : String(braided[1]),
    "braided_message" => braided === nothing ? nothing : String(braided[2]),
    "classification_status" =>
        classification === nothing ? nothing : String(classification[1]),
    "classification_message" =>
        classification === nothing ? nothing : String(classification[2]),
    "complete_positive_replay" => positive,
    "scientific_authority" => false,
    "execution_authority" => false,
    "category_identity_authority" => false,
    "general_solver_skip_authority" => false,
    "novelty_authority" => false,
    "release_authority" => false,
    "standalone_authority" => false,
)
JSON.print(stdout, document, 2)
println(stdout)
positive || exit(2)
