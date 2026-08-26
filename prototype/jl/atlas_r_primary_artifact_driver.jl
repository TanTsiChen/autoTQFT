#!/usr/bin/env julia

"""Ordinary plus separately implemented exact R-presentation replay."""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "AtlasRIndependent.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify
using .AtlasRIndependent
using .ScientificExactVerifierProgress
import JSON

length(ARGS) == 1 ||
    error("usage: atlas_r_primary_artifact_driver.jl SPEC_V3")

path = only(ARGS)
ordinary = Verify.verify_braided_v2(
    path; progress=verifier_progress_callback(
        "atlas_r_primary_dual_replay",
        "ATLAS_R_PRIMARY_ORDINARY_REPLAY", "ordinary-r-replay"))
independent = AtlasRIndependent.verify(
    path; progress=verifier_progress_callback(
        "atlas_r_primary_dual_replay",
        "ATLAS_R_PRIMARY_INDEPENDENT_REPLAY", "independent-r-replay"))

JSON.print(stdout, Dict{String,Any}(
    "schema" => "atlas-r-exact-dual-replay@v1-candidate",
    "ordinary" => Dict{String,Any}(
        "checker" => "Verify.verify_braided_v2@source-bound",
        "outcome" => String(ordinary[1]),
        "detail" => String(ordinary[2])),
    "independent" => Dict{String,Any}(
        "checker" => "AtlasRIndependent.verify@source-bound",
        "outcome" => String(independent[1]),
        "detail" => String(independent[2])),
    "semantic_equivalence_computed" => false,
    "released_authority" => false,
    "product_authority" => false,
))
