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
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, path)
    input_error === nothing ||
        error("ordinary spine integration input failed")
    loaded.schema == "spec@v3" ||
        error("ordinary spine integration requires spec@v3")
    prepared = Verify._certify_scalar_braided_loaded(loaded)
    fusion = prepared.fusion
    fusion[1] == :PROVED ||
        error("ordinary spine integration requires a proved fusion category")
    braided = prepared.braided
    braided === nothing &&
        error("ordinary spine integration requires supplied braiding data")
    braided[1] == :PROVED ||
        error("ordinary spine integration requires a proved braiding")
    prepared.object === nothing &&
        error("proved braided presentation has no process-local proof state")
    labels, unit, Nd, F, R = prepared.object.loaded.data
    Nrows = Any[
        Any[a, b, c, get(Nd, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(Nd, (a, b, c), 0) > 0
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
