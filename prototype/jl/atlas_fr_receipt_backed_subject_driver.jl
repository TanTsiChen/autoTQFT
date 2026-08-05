#!/usr/bin/env julia

"""Compute scalar F or joint F/R orbit data after receipt validation.

The Python caller has already joined an exact positive CR-1 presentation
receipt to the complete logical coordinates supplied here.  This kernel parses
those coordinates and computes only the context-bound C7 orbit.  It does not
run the fusion or braided certification ladder, select unknown coordinates,
enumerate a solution family, admit a claim, or write product state.
"""

include(joinpath(@__DIR__, "src", "BasedRingCanonicalSAT.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalIntegration.jl"))
include(joinpath(@__DIR__, "src", "Spine.jl"))
include(joinpath(
    @__DIR__, "src", "BasedRingCanonicalSpineAdapter.jl"))

using .BasedRingCanonicalSAT
using .BasedRingCanonicalIntegration
using .Spine
using .BasedRingCanonicalSpineAdapter
import SHA

const Verify = Spine.Solve.Verify
const GaugeClasses = Spine.GaugeClasses
const OUTPUT_SCHEMA =
    "atlas-receipt-backed-fr-subject-kernel@v1-candidate"
const INPUT_SCHEMA =
    "atlas-context-bound-fr-equivalence-context-input@v1-candidate"

# The orbit semantics and scalar character-lattice applicability are unchanged
# from the exhaustive subject resolver.  Receipt consumption changes only the
# execution DAG: local validity is an exact parent receipt rather than a
# predicate rerun inside this process.
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1

function load_exact_context(path)
    raw = read(path)
    document = try
        Spine.CanonicalIdentity.loads_exact_json(String(copy(raw)))
    catch error
        throw(ErrorException(
            "context input is not exact UTF-8 JSON: " *
            sprint(showerror, error)))
    end
    Spine.CanonicalIdentity.canonical_bytes(document) == raw ||
        error("context input is not canonical exact JSON bytes")
    document isa AbstractDict &&
        Set(keys(document)) == Set([
            "schema",
            "canonical_payload",
            "selector",
            "canonical_to_source_labels",
            "automorphism_representation",
            "canonical_label_image_permutations",
            "source_context_semantic_sha256",
        ]) &&
        get(document, "schema", nothing) == INPUT_SCHEMA &&
        get(document, "selector", nothing) ==
            "legacy-exhaustive-primary@v1" &&
        get(document, "automorphism_representation", nothing) ==
            "complete-canonical-label-image-permutations@v1" ||
        error("context input has the wrong exact profile")
    digest = get(document, "source_context_semantic_sha256", nothing)
    digest isa AbstractString &&
        occursin(r"^[0-9a-f]{64}$", String(digest)) ||
        error("context input has an invalid source semantic digest")
    document
end

function context_material(document)
    Dict{String,Any}(
        "canonical_payload" => document["canonical_payload"],
        "selector" => document["selector"],
        "canonical_to_source_labels" =>
            document["canonical_to_source_labels"],
        "automorphism_representation" =>
            document["automorphism_representation"],
        "canonical_label_image_permutations" =>
            document["canonical_label_image_permutations"],
    )
end

semantic_sha256(document) = bytes2hex(SHA.sha256(
    Spine.CanonicalIdentity.canonical_bytes(document)))

function common_output(mode, context_document, context)
    Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "level" => mode,
        "profile_outcome" => "PROVED",
        "context_profile" =>
            "admitted-based-ring-equivalence-context@candidate-v1",
        "source_context_semantic_sha256" =>
            context_document["source_context_semantic_sha256"],
        "transported_context_semantic_sha256" =>
            semantic_sha256(context_material(context_document)),
        "context_reconstruction_completed" => true,
        "complete_automorphism_action_consumed" => true,
        "exhaustive_based_ring_reenumeration_performed" => false,
        "based_ring_automorphism_order" => length(context.automorphisms),
        "gauge_signature_schema" =>
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "receipt_validation_performed_in_kernel" => false,
        "local_category_algebra_recomputed" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "released_authority" => false,
        "product_authority" => false,
    )
end

function resolve_f(context_document, context, loaded, Nrows)
    labels, unit, Nd, F, R = loaded.data
    isempty(R) || error("F receipt-backed consumer refuses R coordinates")
    all(value <= 1 for value in values(Nd)) ||
        error("F receipt-backed consumer refuses genuine fusion multiplicity")
    fkeys, _rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("F receipt-backed consumer input is not coordinate-complete")

    signature = Spine._canonical_f_orbit_signature_v2(F, context)
    signature_document =
        Spine.CanonicalIdentity.loads_exact_json(signature)
    get(signature_document, "schema", nothing) ==
        Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA ||
        error("F receipt-backed signature schema changed")
    get(signature_document, "lattice_canonicalization", nothing) ==
        Spine.CanonicalGaugeLattice.CANONICALIZATION ||
        error("F receipt-backed lattice rule changed")
    subject = Spine._full_spine_identity(
        "F", labels, unit, Nrows; f_orbit_signature = signature)

    output = common_output("F", context_document, context)
    merge!(output, Dict{String,Any}(
        "equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-character-lattice@v1",
        "complete_coordinate_universe" => true,
        "scalar_coordinate_count" => length(fkeys),
        "semantic_subject" => subject,
        "semantic_orbit_identity_computed" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
    ))
    output
end

function resolve_r(context_document, context, loaded, Nrows)
    labels, unit, Nd, F, R = loaded.data
    all(value <= 1 for value in values(Nd)) ||
        error(
            "joint F/R receipt-backed consumer refuses genuine fusion " *
            "multiplicity")
    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("joint F/R receipt-backed consumer has an incomplete F universe")
    length(R) == length(rkeys) && Set(keys(R)) == Set(rkeys) ||
        error("joint F/R receipt-backed consumer has an incomplete R universe")

    f_signature = Spine._canonical_f_orbit_signature_v2(F, context)
    joint_signature =
        Spine._canonical_joint_fr_orbit_signature_v2(F, R, context)
    f_document = Spine.CanonicalIdentity.loads_exact_json(f_signature)
    joint_document = Spine.CanonicalIdentity.loads_exact_json(joint_signature)
    for signature_document in (f_document, joint_document)
        get(signature_document, "schema", nothing) ==
            Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA ||
            error("joint F/R receipt-backed signature schema changed")
        get(signature_document, "lattice_canonicalization", nothing) ==
            Spine.CanonicalGaugeLattice.CANONICALIZATION ||
            error("joint F/R receipt-backed lattice rule changed")
    end

    fusion_parent = Spine._full_spine_identity(
        "F", labels, unit, Nrows; f_orbit_signature = f_signature)
    subject = Spine._full_spine_identity(
        "R", labels, unit, Nrows;
        f_orbit_signature = f_signature,
        joint_fr_orbit_signature = joint_signature)
    nonunit = [label for label in labels if label != unit]
    scalar_gauge_vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]

    output = common_output("R", context_document, context)
    merge!(output, Dict{String,Any}(
        "equivalence_ruleset" => GaugeClasses.JOINT_GAUGE_RULESET,
        "fusion_parent_equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1",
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
        "fusion_semantic_parent" => fusion_parent,
        "semantic_subject" => subject,
        "semantic_orbit_identity_computed" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
    ))
    output
end

function main()
    length(ARGS) == 3 ||
        error(
            "usage: atlas_fr_receipt_backed_subject_driver.jl " *
            "F|R SPEC CONTEXT")
    mode, path, context_path = ARGS
    mode in ("F", "R") ||
        error("receipt-backed context consumer level must be F or R")
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, path)
    input_error === nothing ||
        error(
            "receipt-backed context consumer input failed: " *
            String(input_error[1]))
    loaded.schema == "spec@v3" ||
        error("receipt-backed context consumer requires scalar spec@v3")
    labels, unit, Nd, _F, R = loaded.data
    mode == "F" && !isempty(R) &&
        error("F receipt-backed context consumer refuses R coordinates")

    # Receipt validation and the exact receipt-to-coordinate join occur in the
    # bound Python caller.  Deliberately do not call
    # `_certify_scalar_fusion_loaded` or `_certify_scalar_braided_loaded` here.
    Nrows = Any[
        Any[a, b, c, get(Nd, (a, b, c), 0)]
        for a in labels for b in labels for c in labels
        if get(Nd, (a, b, c), 0) > 0
    ]
    context_document = load_exact_context(context_path)
    context =
        BasedRingCanonicalSpineAdapter.canonical_orbit_context_from_normalized(
            labels,
            unit,
            Nrows,
            context_document["canonical_payload"],
            context_document["canonical_to_source_labels"],
            context_document["canonical_label_image_permutations"],
        )
    output = if mode == "F"
        resolve_f(context_document, context, loaded, Nrows)
    else
        resolve_r(context_document, context, loaded, Nrows)
    end
    write(stdout, Spine.CanonicalIdentity.canonical_bytes(output))
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
