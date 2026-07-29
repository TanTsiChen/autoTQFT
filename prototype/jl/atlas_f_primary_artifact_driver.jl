#!/usr/bin/env julia

"""Ordinary plus separately implemented exact F-presentation replay."""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "AtlasFIndependent.jl"))
using .Verify
using .AtlasFIndependent
import JSON

length(ARGS) == 1 ||
    error("usage: atlas_f_primary_artifact_driver.jl SPEC_V3")

path = only(ARGS)
ordinary = Verify.verify_fusion_category_v2(path)
independent = AtlasFIndependent.verify(path)

JSON.print(stdout, Dict{String,Any}(
    "schema" => "atlas-f-exact-dual-replay@v1-candidate",
    "ordinary" => Dict{String,Any}(
        "checker" => "Verify.verify_fusion_category_v2@source-bound",
        "outcome" => String(ordinary[1]),
        "detail" => String(ordinary[2])),
    "independent" => Dict{String,Any}(
        "checker" => "AtlasFIndependent.verify@source-bound",
        "outcome" => String(independent[1]),
        "detail" => String(independent[2])),
    "semantic_equivalence_computed" => false,
    "released_authority" => false,
    "product_authority" => false,
))
