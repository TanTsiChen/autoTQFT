#!/usr/bin/env julia

"""Mint one proposal-only scalar F semantic subject from complete exact data.

The driver accepts only multiplicity-free ``spec@v3`` input, replays the
fusion-category predicates, reconstructs the complete scalar coordinate
universe from N, and then computes the canonical ``Aut(N) ⋉ Gauge`` orbit key
with the accepted saturated character lattice.  It has no matrix, admission,
writer, product, or census authority.
"""

include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Spine
import JSON

const Verify = Spine.Solve.Verify
const GaugeClasses = Spine.GaugeClasses
const OUTPUT_SCHEMA = "atlas-f-scalar-subject-kernel@v1-candidate"

# Hagge--Titsworth Theorems 1.2--1.3 and Corollary 1.4 justify
# support-pattern plus complete character-lattice invariants followed by the
# based-ring automorphism sweep in the multiplicity-free valid locus.  This
# driver rechecks those applicability conditions and makes no matrix claim.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

function main()
    length(ARGS) == 1 ||
        error("usage: atlas_f_scalar_subject_driver.jl SPEC_V3")
    path = only(ARGS)
    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        error("scalar F subject requires spec@v3")
    get(document, "indexing", nothing) == "scalar@v1" ||
        error("scalar F subject refuses matrix indexing")
    get(document, "multiplicity_free", nothing) === true ||
        error("scalar F subject requires declared multiplicity freedom")
    isempty(get(document, "unrecognised", Any[])) ||
        error("scalar F subject refuses unrecognised exact values")
    isempty(get(document, "R", Dict())) ||
        error("fusion-category subject input must not smuggle R coordinates")

    profile = Verify.verify_fusion_category(path)
    profile[1] == :PROVED ||
        error("scalar F subject requires a proved fusion presentation")
    labels, unit, Nd, F, R = Verify.load_spec(path)
    isempty(R) || error("scalar F loader retained unexpected R data")
    all(value <= 1 for value in values(Nd)) ||
        error("scalar F subject refuses genuine fusion multiplicity")

    fkeys, _rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("scalar F subject input is not the complete N-derived universe")

    context = Spine._canonical_orbit_context(
        labels, unit, document["N"])
    signature = Spine._canonical_f_orbit_signature_v2(F, context)
    signature_document = JSON.parse(signature)
    get(signature_document, "schema", nothing) ==
        Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA ||
        error("scalar F canonical signature schema changed")
    get(signature_document, "lattice_canonicalization", nothing) ==
        Spine.CanonicalGaugeLattice.CANONICALIZATION ||
        error("scalar F canonical lattice rule changed")

    subject = Spine._full_spine_identity(
        "F", labels, unit, document["N"];
        f_orbit_signature = signature)
    JSON.print(stdout, Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "profile_outcome" => "PROVED",
        "equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-character-lattice@v1",
        "gauge_signature_schema" =>
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "complete_coordinate_universe" => true,
        "scalar_coordinate_count" => length(fkeys),
        "based_ring_automorphism_order" =>
            length(context.automorphisms),
        "semantic_subject" => subject,
        "released_authority" => false,
        "product_authority" => false,
    ))
end

main()
