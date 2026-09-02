#!/usr/bin/env julia
"""Fresh general matrix-pentagon replay for one generated cyclic spec.

This is the exact Julia kernel control, not the qualified retained receipt.
"""

using JSON
using SHA

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .ScientificExactVerifierProgress

length(ARGS) == 2 || error(
    "usage: cyclic_near_group_cuntz_category_replay.jl LABEL SPEC.json")

system_name = ARGS[1]
!isempty(system_name) && ncodeunits(system_name) <= 200 &&
    !occursin('\0', system_name) ||
    error("cyclic near-group replay label is invalid")
path = abspath(ARGS[2])
isfile(path) && !islink(path) ||
    error("cyclic near-group replay input is unavailable")
raw = read(path)

verdict = Verify.verify_fusion_category_v2(
    path; progress=verifier_progress_callback(
        "cyclic_near_group_cuntz_category",
        "FRESH_GENERAL_REPLAY",
        system_name * "-closed-fusion"))
positive = verdict[1] == :PROVED

document = Dict{String,Any}(
    "schema" => "cyclic-near-group-cuntz-replay@v2-candidate",
    "system" => system_name,
    "categorical_profile" => "fusion_category",
    "spec_byte_count" => length(raw),
    "spec_sha256" => bytes2hex(SHA.sha256(raw)),
    "closed_fusion_status" => String(verdict[1]),
    "closed_fusion_message" => String(verdict[2]),
    "complete_positive_replay" => positive,
    "unknown_coordinates_selected" => false,
    "general_solver_invoked" => false,
    "general_matrix_pentagon_verifier_executed" => true,
    "qualified_verification_receipt_minted" => false,
    "braiding_verified" => false,
    "scientific_authority" => false,
    "execution_authority" => false,
    "category_identity_authority" => false,
    "novelty_authority" => false,
    "release_authority" => false,
    "standalone_authority" => false,
)
JSON.print(stdout, document, 2)
println(stdout)
positive || exit(2)
