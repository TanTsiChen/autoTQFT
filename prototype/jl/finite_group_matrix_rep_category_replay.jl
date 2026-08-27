#!/usr/bin/env julia
"""Fresh general-verifier replay for a generated finite-group matrix spec."""

using JSON
using SHA

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .ScientificExactVerifierProgress

length(ARGS) == 2 || error(
    "usage: finite_group_matrix_rep_category_replay.jl FAMILY SPEC.json")

family_name = ARGS[1]
family_name in ("Rep(A4)", "Rep(Aff1(F5))") ||
    error("unsupported finite-group matrix calibration family")
path = abspath(ARGS[2])
isfile(path) || error("finite-group matrix replay input is unavailable")
raw = read(path)

verdict = Verify.verify_braided_v2(
    path; progress = verifier_progress_callback(
        "finite_group_matrix_rep_category",
        "FRESH_GENERAL_REPLAY",
        family_name * "-closed-matrix"))
positive = verdict[1] == :PROVED

document = Dict{String,Any}(
    "schema" => "finite-group-matrix-rep-category-replay@v1-candidate",
    "category_family" => family_name,
    "spec_byte_count" => length(raw),
    "spec_sha256" => bytes2hex(SHA.sha256(raw)),
    "closed_braided_status" => String(verdict[1]),
    "closed_braided_message" => String(verdict[2]),
    "complete_positive_replay" => positive,
    "unknown_coordinates_selected" => false,
    "general_solver_invoked" => false,
    "general_category_verifier_executed" => true,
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
