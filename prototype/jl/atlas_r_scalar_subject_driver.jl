#!/usr/bin/env julia

"""Mint one proposal-only scalar joint F/R semantic subject.

The driver accepts a complete multiplicity-free ``spec@v3`` presentation,
rechecks braided-fusion validity, reconstructs the exact F and R universes from
N, and computes the existing canonical ``Aut(N) semidirect Gauge`` orbit key.
It identifies one valid presentation's orbit only; it does not enumerate the
braidings or partition an exhaustively supplied solution set.
"""

include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Spine
import JSON

const Verify = Spine.Solve.Verify
const GaugeClasses = Spine.GaugeClasses
const OUTPUT_SCHEMA = "atlas-r-scalar-subject-kernel@v1-candidate"

# Section 4.1 of Davidovich--Hagge--Wang supplies the simultaneous
# F/R gauge and based-ring relabeling action and identifies its orbits with
# equivalence classes.  The multiplicity-free diagonal action is classified
# by the saturated character lattice, extending the Hagge--Titsworth scalar
# construction to the concatenated F/R character matrix.
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1

function main()
    length(ARGS) == 1 ||
        error("usage: atlas_r_scalar_subject_driver.jl SPEC_V3")
    path = only(ARGS)
    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        error("scalar joint F/R subject requires spec@v3")
    get(document, "indexing", nothing) == "scalar@v1" ||
        error("scalar joint F/R subject refuses matrix indexing")
    get(document, "multiplicity_free", nothing) === true ||
        error("scalar joint F/R subject requires declared multiplicity freedom")
    isempty(get(document, "unrecognised", Any[])) ||
        error("scalar joint F/R subject refuses unrecognised exact values")

    profile = Verify.verify_braided(path)
    profile[1] == :PROVED ||
        error("scalar joint F/R subject requires a proved braided presentation")
    labels, unit, Nd, F, R = Verify.load_spec(path)
    all(value <= 1 for value in values(Nd)) ||
        error("scalar joint F/R subject refuses genuine fusion multiplicity")

    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("scalar joint F/R subject has an incomplete F universe")
    length(R) == length(rkeys) && Set(keys(R)) == Set(rkeys) ||
        error("scalar joint F/R subject has an incomplete R universe")

    context = Spine._canonical_orbit_context(
        labels, unit, document["N"])
    f_signature = Spine._canonical_f_orbit_signature_v2(F, context)
    joint_signature =
        Spine._canonical_joint_fr_orbit_signature_v2(F, R, context)
    f_document = JSON.parse(f_signature)
    joint_document = JSON.parse(joint_signature)
    for signature_document in (f_document, joint_document)
        get(signature_document, "schema", nothing) ==
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA ||
            error("scalar joint F/R signature schema changed")
        get(signature_document, "lattice_canonicalization", nothing) ==
            Spine.CanonicalGaugeLattice.CANONICALIZATION ||
            error("scalar joint F/R canonical lattice rule changed")
    end

    fusion_parent = Spine._full_spine_identity(
        "F", labels, unit, document["N"];
        f_orbit_signature = f_signature)
    subject = Spine._full_spine_identity(
        "R", labels, unit, document["N"];
        f_orbit_signature = f_signature,
        joint_fr_orbit_signature = joint_signature)
    nonunit = [label for label in labels if label != unit]
    scalar_gauge_vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]

    JSON.print(stdout, Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "profile_outcome" => "PROVED",
        "equivalence_ruleset" =>
            GaugeClasses.JOINT_GAUGE_RULESET,
        "fusion_parent_equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1",
        "gauge_signature_schema" =>
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "complete_f_coordinate_universe" => true,
        "complete_r_coordinate_universe" => true,
        "complete_joint_coordinate_universe" => true,
        "scalar_f_coordinate_count" => length(fkeys),
        "scalar_r_coordinate_count" => length(rkeys),
        "joint_coordinate_count" => length(fkeys) + length(rkeys),
        "scalar_gauge_vertex_count" => length(scalar_gauge_vertices),
        "f_character_lattice_rank" =>
            length(f_document["saturated_kernel_basis"]),
        "joint_character_lattice_rank" =>
            length(joint_document["saturated_kernel_basis"]),
        "based_ring_automorphism_order" =>
            length(context.automorphisms),
        "fusion_semantic_parent" => fusion_parent,
        "semantic_subject" => subject,
        "semantic_orbit_identity_computed" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "released_authority" => false,
        "product_authority" => false,
    ))
end

main()
