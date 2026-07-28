#!/usr/bin/env julia

"""Mint ordinary exact scalar F and joint-F/R spine identities for one spec@v3.

This is an integration adapter, not a symmetry-specific equivalence rule.  It
first invokes the general fusion and braided verifiers, then uses the same
canonical based-ring coordinates, saturated character lattice, Aut(N) sweep,
and registered identity domains as the ordinary scalar product-spine path.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Verify, .Spine
import JSON

function main(arguments)
    length(arguments) == 1 ||
        error("usage: symmetry_a1_s1_spine_identity.jl SPEC_V3")
    path = only(arguments)
    fusion = Verify.verify_fusion_category(path)
    fusion[1] == :PROVED ||
        error("ordinary spine integration requires a proved fusion category")
    braided = Verify.verify_braided(path)
    braided[1] == :PROVED ||
        error("ordinary spine integration requires a proved braiding")

    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        error("ordinary spine integration requires spec@v3")
    get(document, "indexing", nothing) == "scalar@v1" ||
        error("A1 S1 ordinary spine integration requires scalar indexing")
    _raw, labels, unit, Nd, unrecognised, multiplicity_free =
        Verify._load_common(
            path,
            "spec@v3";
            expected_fields = Verify.SPEC_V3_FIELDS,
            document = document)
    isempty(unrecognised) ||
        error("ordinary spine integration rejects unrecognised exact values")
    multiplicity_free ||
        error("A1 S1 ordinary spine integration is multiplicity-free")
    loaded_labels, loaded_unit, loaded_Nd, F, R = Verify.load_spec(path)
    loaded_labels == labels && loaded_unit == unit && loaded_Nd == Nd ||
        error("ordinary spine readers disagree on the based ring")

    Nrows = Any[
        Any[String(row[1]), String(row[2]), String(row[3]), BigInt(row[4])]
        for row in document["N"]
    ]
    context = Spine._canonical_orbit_context(labels, unit, Nrows)
    f_signature = Spine._canonical_f_orbit_signature_v2(F, context)
    joint_signature =
        Spine._canonical_joint_fr_orbit_signature_v2(F, R, context)
    f_identity = Spine._full_spine_identity(
        "F", labels, unit, Nrows;
        f_orbit_signature = f_signature)
    r_identity = Spine._full_spine_identity(
        "R", labels, unit, Nrows;
        f_orbit_signature = f_signature,
        joint_fr_orbit_signature = joint_signature)

    JSON.print(stdout, Dict{String,Any}(
        "schema" => "symmetry-a1-s1-spine-integration@v1",
        "fusion_verifier_outcome" => String(fusion[1]),
        "braided_verifier_outcome" => String(braided[1]),
        "fusion_equivalence_ruleset" => "equivalence@v1",
        "braided_equivalence_ruleset" =>
            "equivalence@v1-joint-fr-gauge@2",
        "canonical_f_orbit_signature" => f_signature,
        "canonical_joint_fr_orbit_signature" => joint_signature,
        "f_spine_identity" => f_identity,
        "r_spine_identity" => r_identity,
    ))
end

main(ARGS)
