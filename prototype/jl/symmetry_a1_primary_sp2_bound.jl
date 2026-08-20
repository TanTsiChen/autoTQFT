#!/usr/bin/env julia

"""Compute scalar SP2 identities from exact, already-proved local evidence.

This is the primary (not independent-C7) symmetry-lane implementation.  It
loads the complete exact presentation only to compute its gauge-orbit
identities.  Fusion and braided validity are supplied by exact subject-bound
F/R receipts and are not recomputed here.  The result binds those dependencies
and the exact presentation bytes, and grants no category or release authority.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Verify, .Spine
import JSON
import SHA

# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1

const SCHEMA =
    "symmetry-a1-primary-sp2-receipt-bound-identity@v2-candidate"
const DEPENDENCY_SCHEMA =
    "symmetry-a1-primary-sp2-local-validity-dependency@v1-candidate"

function main(arguments)
    length(arguments) == 2 ||
        error(
            "usage: symmetry_a1_primary_sp2_bound.jl " *
            "SPEC_V3 LOCAL_VALIDITY_DEPENDENCY")
    path, dependency_path = arguments
    raw = read(path)
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, path)
    input_error === nothing || error("primary SP2 identity input failed")
    loaded.schema == "spec@v3" ||
        error("primary SP2 identity requires spec@v3")
    loaded.multiplicity_free === true ||
        error("primary SP2 identity requires scalar multiplicity-free input")
    isempty(loaded.unrecognised) ||
        error("primary SP2 identity rejects incomplete exact coordinates")
    labels, unit, Nd, F, R = loaded.data
    !isempty(F) && !isempty(R) ||
        error("primary SP2 identity requires complete F/R coordinates")

    dependency = JSON.parsefile(dependency_path)
    Set(keys(dependency)) == Set([
        "schema", "physical_subject", "fusion_subject",
        "fusion_validity_receipt", "braided_validity_receipt",
        "fusion_typed_kernel", "braided_typed_kernel",
        "fusion_validity_outcome", "braided_validity_outcome",
    ]) || error("primary SP2 local-validity dependency changed shape")
    dependency["schema"] == DEPENDENCY_SCHEMA ||
        error("primary SP2 local-validity dependency changed profile")
    dependency["fusion_validity_outcome"] == "PROVED" ||
        error("primary SP2 requires positive fusion-validity evidence")
    dependency["braided_validity_outcome"] == "PROVED" ||
        error("primary SP2 requires positive braided-validity evidence")
    physical = dependency["physical_subject"]
    get(physical, "byte_count", nothing) == length(raw) ||
        error("primary SP2 physical-subject byte count changed")
    get(physical, "sha256", nothing) ==
        bytes2hex(SHA.sha256(raw)) ||
        error("primary SP2 physical-subject bytes changed")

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
        "F", labels, unit, Nrows; f_orbit_signature = f_signature)
    r_identity = Spine._full_spine_identity(
        "R", labels, unit, Nrows;
        f_orbit_signature = f_signature,
        joint_fr_orbit_signature = joint_signature)

    JSON.print(stdout, Dict{String,Any}(
        "schema" => SCHEMA,
        "subject_binding" => Dict{String,Any}(
            "artifact_schema" => "complete-exact-nfr-presentation@v1",
            "byte_count" => length(raw),
            "sha256" => bytes2hex(SHA.sha256(raw))),
        "local_validity_dependency" => dependency,
        "identity_computation_only" => true,
        "fusion_validity_recomputed" => false,
        "braided_validity_recomputed" => false,
        "pentagon_replayed" => false,
        "hexagon_replayed" => false,
        "fusion_equivalence_ruleset" => "equivalence@v1",
        "braided_equivalence_ruleset" =>
            "equivalence@v1-joint-fr-gauge@2",
        "canonical_f_orbit_signature" => f_signature,
        "canonical_joint_fr_orbit_signature" => joint_signature,
        "f_spine_identity" => f_identity,
        "r_spine_identity" => r_identity,
        "category_identity_authority" => false,
        "independent_c7_authority" => false,
        "release_authority" => false))
end

main(ARGS)
