#!/usr/bin/env julia

"""Ordinary plus separately implemented exact R-presentation replay."""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "AtlasRIndependent.jl"))
using .Verify
using .AtlasRIndependent
import JSON

length(ARGS) == 1 ||
    error("usage: atlas_r_primary_artifact_driver.jl SPEC_V3")

path = only(ARGS)
ordinary = Verify.verify_braided_v2(path)
independent = AtlasRIndependent.verify(path)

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
