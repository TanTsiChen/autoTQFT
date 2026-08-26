#!/usr/bin/env julia

"""Mint one proposal-only scalar pivotal-child subject from exact data."""

include(joinpath(@__DIR__, "src", "RefinementArtifacts.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .RefinementArtifacts
using .ScientificExactVerifierProgress: verifier_progress_callback
import JSON

const RA = RefinementArtifacts
const Verify = RA.Verify
const GaugeClasses = RA.GaugeClasses

length(ARGS) == 2 ||
    error(
        "usage: atlas_pivotal_scalar_subject_driver.jl " *
        "SCALAR_F_SPEC PIVOTAL_COORDINATES")

document = Verify.load_spec_document(ARGS[1])
get(document, "schema", nothing) == "spec@v3" &&
    get(document, "indexing", nothing) == "scalar@v1" &&
    get(document, "multiplicity_free", nothing) === true &&
    isempty(get(document, "unrecognised", Any[])) &&
    isempty(get(document, "R", Dict())) ||
    error("scalar pivotal identity requires a complete scalar F-only spec@v3")

fusion = Verify.verify_fusion_category(
    ARGS[1];
    progress = verifier_progress_callback(
        "atlas_pivotal_scalar_subject",
        "ATLAS_PIVOTAL_SCALAR_SUBJECT_PARENT_REPLAY",
        "fusion-parent-replay"))
fusion[1] == :PROVED ||
    error("scalar pivotal identity requires a proved fusion parent")
labels, unit, Nd, F, R = Verify.load_spec(ARGS[1])
isempty(R) || error("scalar pivotal identity input retained R coordinates")
all(value <= 1 for value in values(Nd)) ||
    error("scalar pivotal identity refuses genuine fusion multiplicity")

fkeys, _rkeys = GaugeClasses._scalar_parent_key_universe(
    labels, unit, Nd)
length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
    error("scalar pivotal identity parent is not the complete F universe")

child_document = Verify.load_spec_document(ARGS[2])
child_document isa AbstractDict &&
    Set(String.(keys(child_document))) == Set(["schema", "coordinates"]) &&
    get(child_document, "schema", nothing) ==
        "atlas-pivotal-scalar-subject-input@v1-candidate" &&
    child_document["coordinates"] isa AbstractDict &&
    Set(String.(keys(child_document["coordinates"]))) == Set(labels) ||
    error("scalar pivotal identity input is not complete on the parent labels")
gamma = Dict{String,Any}(
    label => Verify.rebuild_algnum(
        child_document["coordinates"][label])
    for label in labels)

local_result = Verify.verify_pivotal_refinement(
    labels, unit, Nd, F, gamma)
local_result[1] == :PROVED ||
    error("scalar pivotal identity requires a proved local pivotal child")

# The child key uses every based-ring relabelling that returns the complete F
# parent to its same exact scalar-gauge orbit.  It does not use all Aut(N), and
# it does not enumerate the set of pivotal children.
child = RA.canonical_scalar_refinement_child_identity(
    :pivotal, gamma, labels, unit, Nd, F)
parent_reference = child["payload"]["parent"]
RA._validate_identity_reference(parent_reference)
parent = parent_reference["canonical_identity"]
orbit = child["payload"][
    "canonical_parent_minimizer_coordinate_orbit"]

JSON.print(stdout, Dict{String,Any}(
    "schema" => "atlas-pivotal-scalar-subject-kernel@v1-candidate",
    "profile_outcome" => "PROVED",
    "pivotal_local_outcome" => "PROVED",
    "equivalence_ruleset" =>
        "equivalence@v1-parent-stabilizer@v1",
    "parent_equivalence_ruleset" => "equivalence@v1",
    "canonicalization" =>
        "canonical-parent-signature-minimizer-orbit@v1",
    "complete_f_coordinate_universe" => true,
    "complete_pivotal_coordinate_universe" => true,
    "scalar_f_coordinate_count" => length(fkeys),
    "simple_coordinate_count" => length(labels),
    "parent_stabilizer_coordinate_orbit_size" => length(orbit),
    "fusion_parent_subject" => parent,
    "semantic_subject" => child,
    "global_refinement_enumeration_computed" => false,
    "independent_mathematical_replay" => false,
    "released_authority" => false,
    "product_authority" => false,
))
