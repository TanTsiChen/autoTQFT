#!/usr/bin/env julia

"""Replay one complete scalar metric witness on one exact ribbon child.

The driver checks the braided parent independently, checks the supplied parent
Gram witness, and applies the exact same-child unitary-ribbon theorem path.  It
does not search over metrics or compute a metric quotient.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify
using .ScientificExactVerifierProgress
import JSON
import Nemo

const OUTPUT_SCHEMA =
    "atlas-compatible-unitary-exact-replay@v1-candidate"
const INPUT_SCHEMA =
    "atlas-compatible-unitary-replay-input@v1-candidate"

function serialize_child_evidence(value)
    value === nothing && return nothing
    value isa AbstractDict ||
        error("compatible-unitarity child evidence is not a dictionary")
    result = Dict{String,Any}(
        String(key) => item for (key, item) in value)
    for field in ("induced_pivotal_coordinates", "quantum_dimensions")
        haskey(result, field) || continue
        coordinates = result[field]
        coordinates isa AbstractDict ||
            error("compatible-unitarity exact evidence map is malformed")
        result[field] = Dict(
            String(label) => Verify.Exact.serialize_qqbar(item)
            for (label, item) in coordinates)
    end
    result
end

function result_row(checker, result; child = false)
    length(result) >= 2 ||
        error("compatible-unitarity checker returned a malformed result")
    Dict{String,Any}(
        "checker" => checker,
        "outcome" => String(result[1]),
        "detail" => String(result[2]),
        "evidence" => length(result) >= 3 ?
            (child ? serialize_child_evidence(result[3]) : result[3]) :
            nothing)
end

function main()
    length(ARGS) == 2 ||
        error(
            "usage: atlas_compatible_unitary_primary_artifact_driver.jl " *
            "SCALAR_FR_SPEC METRIC_AND_TWIST")
    spec_path, witness_path = ARGS

    document = Verify.load_spec_document(spec_path)
    get(document, "schema", nothing) == "spec@v3" &&
        get(document, "indexing", nothing) == "multiplicity@v2" &&
        get(document, "multiplicity_free", nothing) === true &&
        isempty(get(document, "unrecognised", Any[])) ||
        error(
            "compatible-unitarity content-bound replay requires a complete " *
            "recognized multiplicity-free spec@v3 parent")
    braided = Verify.verify_braided_v2(
        spec_path; progress=verifier_progress_callback(
            "atlas_compatible_unitary_primary_replay",
            "ATLAS_COMPATIBLE_UNITARY_BRAIDED_PARENT_REPLAY",
            "braided-parent-replay"))
    braided[1] == :PROVED ||
        error(
            "compatible-unitarity content-bound replay requires a proved " *
            "braided parent")
    labels, unit, Nd, F, R = Verify.load_spec_v2(spec_path)
    all(value <= 1 for value in values(Nd)) ||
        error(
            "scalar compatible-unitarity artifact refuses genuine " *
            "multiplicity")

    witness = Verify.load_spec_document(witness_path)
    witness isa AbstractDict &&
        Set(String.(keys(witness))) ==
            Set(["schema", "theta", "gram_entries"]) &&
        get(witness, "schema", nothing) == INPUT_SCHEMA &&
        witness["theta"] isa AbstractDict &&
        Set(String.(keys(witness["theta"]))) == Set(labels) &&
        witness["gram_entries"] isa AbstractVector ||
        error("compatible-unitarity replay input is malformed")

    theta = Dict{String,Any}(
        label => Verify.rebuild_algnum(witness["theta"][label])
        for label in labels)
    expected_channels = Set(
        (a, b, c) for a in labels for b in labels for c in labels
        if get(Nd, (a, b, c), 0) > 0)
    G = Dict{Tuple{String,String,String},Nemo.MatElem}()
    for row in witness["gram_entries"]
        row isa AbstractDict &&
            Set(String.(keys(row))) == Set(["a", "b", "c", "value"]) ||
            error("one compatible-unitarity Gram row is malformed")
        key = (String(row["a"]), String(row["b"]), String(row["c"]))
        key in expected_channels ||
            error("compatible-unitarity Gram row is outside parent support")
        haskey(G, key) &&
            error("compatible-unitarity replay repeats one Gram coordinate")
        G[key] = Nemo.matrix(
            Verify.QQBAR, 1, 1,
            [Verify.rebuild_algnum(row["value"])])
    end
    Set(keys(G)) == expected_channels ||
        error("compatible-unitarity replay omitted a Gram coordinate")

    parent = Verify.verify_compatible_unitary_witness_v2(
        labels, unit, Nd, F, G; RM = R)
    lineage = Verify.verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, F, R, theta)
    # Reuse the exact parent result computed immediately above.  Calling the
    # public convenience wrapper here would deterministically recompute the
    # same complete metric equations; that is not an independent replay.
    child = Verify._classify_unitary_ribbon_child(
        lineage, () -> parent)

    JSON.print(stdout, Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "braided_parent_replayed" => true,
        "complete_scalar_metric_coordinate_universe" => true,
        "metric_coordinate_count" => length(expected_channels),
        "parent_metric_witness" => result_row(
            "Verify.verify_compatible_unitary_witness_v2", parent),
        "unitary_ribbon_child" => result_row(
            "Verify.verify_balanced_pivotal_lineage_v2+Verify._classify_" *
            "unitary_ribbon_child@reuse-exact-parent-v1",
            child; child = true),
        "metric_existence_search_computed" => false,
        "metric_orbit_quotient_computed" => false,
        "global_refinement_enumeration_computed" => false,
        "independent_mathematical_replay" => false,
        "released_authority" => false,
        "product_authority" => false))
end

main()
