#!/usr/bin/env julia

"""Exact balanced/ribbon and Drinfeld-induced-pivotal replay for one child."""

include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON

length(ARGS) == 2 ||
    error(
        "usage: atlas_balanced_primary_artifact_driver.jl " *
        "R_SPEC_V3 TWIST_COORDINATES")

labels, unit, Nd, FM, RM = Verify.load_spec_v2(ARGS[1])
document = Verify.load_spec_document(ARGS[2])
document isa AbstractDict &&
    Set(String.(keys(document))) == Set(["schema", "coordinates"]) &&
    get(document, "schema", nothing) ==
        "atlas-balanced-replay-input@v1-candidate" &&
    document["coordinates"] isa AbstractDict &&
    Set(String.(keys(document["coordinates"]))) == Set(labels) ||
    error("balanced replay input does not contain exactly the parent labels")

theta = Dict{String,Any}(
    label => Verify.rebuild_algnum(document["coordinates"][label])
    for label in labels)
result = Verify.verify_balanced_pivotal_lineage_v2(
    labels, unit, Nd, FM, RM, theta)

complete_channel_count = count(>(0), values(Nd))
lineage_evidence = nothing
if result[1] == :PROVED
    evidence = result[3]
    Set(String.(keys(evidence["induced_pivotal_coordinates"]))) ==
        Set(labels) ||
        error("balanced replay omitted an induced pivotal coordinate")
    Set(String.(keys(evidence["drinfeld_scalars"]))) == Set(labels) ||
        error("balanced replay omitted a Drinfeld scalar")
    evidence["drinfeld_lineage_convention"] ==
        Verify.DRINFELD_LINEAGE_CONVENTION ||
        error("balanced replay changed the Drinfeld convention")
    evidence["balanced"] === true ||
        error("proved balanced replay lacks balanced classification")
    evidence["ribbon_spherical_agreement"] === true ||
        error("proved balanced replay lacks ribbon/spherical agreement")

    serialize_map(values) = Dict{String,Any}(
        label => Verify.Exact.serialize_qqbar(values[label])
        for label in labels)
    lineage_evidence = Dict{String,Any}(
        "reconstructed_balancing_block_count" => complete_channel_count,
        "balanced" => true,
        "ribbon" => Bool(evidence["ribbon"]),
        "ribbon_failure_labels" =>
            String.(evidence["ribbon_failure_labels"]),
        "drinfeld_lineage_convention" =>
            String(evidence["drinfeld_lineage_convention"]),
        "fair_unit_channel_braidings" =>
            serialize_map(evidence["fair_unit_channel_braidings"]),
        "drinfeld_duality_factors" =>
            serialize_map(evidence["drinfeld_duality_factors"]),
        "drinfeld_scalars" =>
            serialize_map(evidence["drinfeld_scalars"]),
        "induced_pivotal_coordinates" =>
            serialize_map(evidence["induced_pivotal_coordinates"]),
        "induced_pivotal_quantum_dimensions" =>
            serialize_map(evidence["induced_pivotal_quantum_dimensions"]),
        "induced_pivotal_spherical" =>
            Bool(evidence["induced_pivotal_spherical"]),
        "ribbon_spherical_agreement" => true)
end

JSON.print(stdout, Dict{String,Any}(
    "schema" => "atlas-balanced-exact-local-replay@v1-candidate",
    "ordinary" => Dict{String,Any}(
        "checker" =>
            "Verify.verify_balanced_pivotal_lineage_v2@source-bound",
        "outcome" => String(result[1]),
        "detail" => String(result[2]),
        "complete_balancing_channel_count" => complete_channel_count,
        "lineage_evidence" => lineage_evidence),
    "semantic_equivalence_computed" => false,
    "global_refinement_enumeration_computed" => false,
    "independent_mathematical_replay" => false,
    "released_authority" => false,
    "product_authority" => false,
))
