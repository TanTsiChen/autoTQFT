#!/usr/bin/env julia

"""Exact local pivotal/spherical replay for one complete child presentation."""

include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON

length(ARGS) == 2 ||
    error(
        "usage: atlas_pivotal_primary_artifact_driver.jl " *
        "F_SPEC_V3 PIVOTAL_COORDINATES")

labels, unit, Nd, FM, _RM = Verify.load_spec_v2(ARGS[1])
document = Verify.load_spec_document(ARGS[2])
document isa AbstractDict &&
    Set(String.(keys(document))) == Set(["schema", "coordinates"]) &&
    get(document, "schema", nothing) ==
        "atlas-pivotal-replay-input@v1-candidate" &&
    document["coordinates"] isa AbstractDict &&
    Set(String.(keys(document["coordinates"]))) == Set(labels) ||
    error("pivotal replay input does not contain exactly the parent labels")

gamma = Dict{String,Any}(
    label => Verify.rebuild_algnum(document["coordinates"][label])
    for label in labels)
result = Verify.verify_pivotal_refinement_v2(
    labels, unit, Nd, FM, gamma)

complete_channel_count = count(>(0), values(Nd))
reconstructed_count = nothing
spherical = nothing
if result[1] == :PROVED
    evidence = result[3]
    reconstructed_count = length(evidence["pivotal_operator_scalars"])
    reconstructed_count == complete_channel_count ||
        error("pivotal replay did not reconstruct every admissible channel")
    spherical = Bool(evidence["spherical"])
end

JSON.print(stdout, Dict{String,Any}(
    "schema" => "atlas-pivotal-exact-local-replay@v1-candidate",
    "ordinary" => Dict{String,Any}(
        "checker" => "Verify.verify_pivotal_refinement_v2@source-bound",
        "outcome" => String(result[1]),
        "detail" => String(result[2]),
        "complete_channel_count" => complete_channel_count,
        "reconstructed_operator_scalar_count" => reconstructed_count,
        "spherical" => spherical),
    "semantic_equivalence_computed" => false,
    "global_refinement_enumeration_computed" => false,
    "independent_mathematical_replay" => false,
    "released_authority" => false,
    "product_authority" => false,
))
