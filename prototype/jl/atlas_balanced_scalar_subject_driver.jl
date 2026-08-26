#!/usr/bin/env julia

"""Resolve one exact scalar balanced child and its Drinfeld lineage.

This proposal-only driver identifies a nominated child under the complete
joint-F/R parent stabilizer.  It checks the induced pivotal identity under the
complete F-parent stabilizer and every action in the former subgroup, but it
does not enumerate the set of balanced or pivotal children.
"""

include(joinpath(@__DIR__, "src", "RefinementArtifacts.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .RefinementArtifacts
using .ScientificExactVerifierProgress: verifier_progress_callback
import JSON

const RA = RefinementArtifacts
const Spine = RA.Spine
const Verify = RA.Verify
const GaugeClasses = RA.GaugeClasses
const CanonicalIdentity = RA.CanonicalIdentity

const OUTPUT_SCHEMA =
    "atlas-balanced-scalar-subject-kernel@v1-candidate"
const INPUT_SCHEMA =
    "atlas-balanced-scalar-subject-input@v1-candidate"
const ORBIT_LINEAGE_PROFILE =
    "nominated-balanced-parent-stabilizer-orbit-drinfeld-descent@v1"

same_identity(left, right) =
    left["id"] == right["id"] &&
    CanonicalIdentity.compare_identity_for_write(left, right)

serialize_vector(values, labels) = [
    Verify.Exact.serialize_qqbar(values[label])
    for label in labels]

function main()
    length(ARGS) == 2 ||
        error(
            "usage: atlas_balanced_scalar_subject_driver.jl " *
            "SCALAR_FR_SPEC TWIST_COORDINATES")
    spec_path, child_path = ARGS

    document = Verify.load_spec_document(spec_path)
    get(document, "schema", nothing) == "spec@v3" &&
        get(document, "indexing", nothing) == "scalar@v1" &&
        get(document, "multiplicity_free", nothing) === true &&
        isempty(get(document, "unrecognised", Any[])) ||
        error(
            "scalar balanced identity requires a complete recognized " *
            "multiplicity-free spec@v3 parent")
    parent_result = Verify.verify_braided(
        spec_path;
        progress = verifier_progress_callback(
            "atlas_balanced_scalar_subject",
            "ATLAS_BALANCED_SCALAR_SUBJECT_PARENT_REPLAY",
            "braided-parent-replay"))
    parent_result[1] == :PROVED ||
        error("scalar balanced identity requires a proved braided parent")
    labels, unit, Nd, F, R = Verify.load_spec(spec_path)
    all(value <= 1 for value in values(Nd)) ||
        error("scalar balanced identity refuses genuine fusion multiplicity")

    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    length(F) == length(fkeys) && Set(keys(F)) == Set(fkeys) ||
        error("scalar balanced identity parent has an incomplete F universe")
    length(R) == length(rkeys) && Set(keys(R)) == Set(rkeys) ||
        error("scalar balanced identity parent has an incomplete R universe")

    child_document = Verify.load_spec_document(child_path)
    child_document isa AbstractDict &&
        Set(String.(keys(child_document))) ==
            Set(["schema", "coordinates"]) &&
        get(child_document, "schema", nothing) == INPUT_SCHEMA &&
        child_document["coordinates"] isa AbstractDict &&
        Set(String.(keys(child_document["coordinates"]))) == Set(labels) ||
        error(
            "scalar balanced identity input is not complete on the parent labels")
    theta = Dict{String,Any}(
        label => Verify.rebuild_algnum(
            child_document["coordinates"][label])
        for label in labels)

    local_result = Verify.verify_balanced_pivotal_lineage(
        labels, unit, Nd, F, R, theta)
    local_result[1] == :PROVED ||
        error(
            "scalar balanced identity requires a proved local balanced and " *
            "Drinfeld-lineage proposition")
    local_evidence = local_result[3]
    gamma = local_evidence["induced_pivotal_coordinates"]

    context = Spine._canonical_orbit_context(
        labels, unit, document["N"])
    f_signature = Spine._canonical_f_orbit_signature_v2(F, context)
    joint_signature =
        Spine._canonical_joint_fr_orbit_signature_v2(F, R, context)
    f_signature_document = JSON.parse(f_signature)
    joint_signature_document = JSON.parse(joint_signature)
    fusion_parent = Spine._full_spine_identity(
        "F", labels, unit, document["N"];
        f_orbit_signature = f_signature)
    braided_parent = Spine._full_spine_identity(
        "R", labels, unit, document["N"];
        f_orbit_signature = f_signature,
        joint_fr_orbit_signature = joint_signature)

    balanced_child = RA.canonical_scalar_refinement_child_identity(
        :balanced, theta, labels, unit, Nd, F; R = R)
    pivotal_child = RA.canonical_scalar_refinement_child_identity(
        :pivotal, gamma, labels, unit, Nd, F)
    same_identity(
        balanced_child["payload"]["parent"]["canonical_identity"],
        braided_parent) ||
        error("balanced child changed its exact braided parent")
    same_identity(
        pivotal_child["payload"]["parent"]["canonical_identity"],
        fusion_parent) ||
        error("induced pivotal child changed its exact fusion parent")

    # The forgetful classifier exhausts every based-ring automorphism and
    # retains exactly the label actions returning F/R, respectively F, to the
    # same scalar-gauge orbit.  Pure vertex gauge acts trivially on the simple
    # theta and gamma coordinates.
    forgetful = GaugeClasses.classify_refinement_stabilizer_forgetful_map(
        F, R, fkeys, rkeys, labels, unit, Nd)
    get(forgetful, "certified", false) === true ||
        error(
            "scalar balanced identity lacks an exact braided-to-fusion " *
            "parent-stabilizer inclusion")
    isempty(forgetful["missing_fusion_images"]) ||
        error("one braided-parent action is absent from the fusion stabilizer")

    braided_actions = forgetful["braided_stabilizer_label_actions"]
    fusion_actions = forgetful["fusion_stabilizer_label_actions"]
    action_witnesses = Dict{String,Any}[]
    for action in braided_actions
        length(action) == length(labels) && Set(String.(action)) == Set(labels) ||
            error("balanced parent stabilizer emitted a malformed label action")
        sigma = Dict(
            labels[index] => String(action[index])
            for index in eachindex(labels))
        theta_image = Dict(
            label => theta[sigma[label]]
            for label in labels)
        image_lineage = Verify.verify_balanced_pivotal_lineage(
            labels, unit, Nd, F, R, theta_image)
        image_lineage[1] == :PROVED ||
            error(
                "one exact braided-parent action failed local Drinfeld replay")
        image_evidence = image_lineage[3]
        all(
            image_evidence["drinfeld_scalars"][label] ==
                local_evidence["drinfeld_scalars"][sigma[label]]
            for label in labels) ||
            error("Drinfeld scalars are not equivariant under a parent action")
        all(
            image_evidence["induced_pivotal_coordinates"][label] ==
                gamma[sigma[label]]
            for label in labels) ||
            error("induced pivotal coordinates are not parent-action equivariant")

        image_balanced = RA.canonical_scalar_refinement_child_identity(
            :balanced, theta_image, labels, unit, Nd, F; R = R)
        image_pivotal = RA.canonical_scalar_refinement_child_identity(
            :pivotal,
            image_evidence["induced_pivotal_coordinates"],
            labels, unit, Nd, F)
        same_identity(image_balanced, balanced_child) ||
            error("one balanced parent action left the nominated child orbit")
        same_identity(image_pivotal, pivotal_child) ||
            error("Drinfeld descent changed the induced pivotal child orbit")

        push!(action_witnesses, Dict{String,Any}(
            "action" => String.(action),
            "twist_coordinate_vector" =>
                serialize_vector(theta_image, labels),
            "drinfeld_scalar_vector" =>
                serialize_vector(
                    image_evidence["drinfeld_scalars"], labels),
            "induced_pivotal_coordinate_vector" =>
                serialize_vector(
                    image_evidence["induced_pivotal_coordinates"], labels),
            "balanced_child_id" => String(balanced_child["id"]),
            "induced_pivotal_child_id" => String(pivotal_child["id"]),
            "drinfeld_equivariance" => true))
    end
    length(action_witnesses) == length(braided_actions) ||
        error("not every braided-parent stabilizer action was replayed")

    ribbon = Bool(local_evidence["ribbon"])
    spherical = Bool(local_evidence["induced_pivotal_spherical"])
    ribbon == spherical ||
        error("local ribbon and induced-pivotal classifications disagree")
    lineage_payload = Dict{String,Any}(
        "schema" => RA.LINEAGE_BODY_SCHEMA,
        "drinfeld_lineage_convention" =>
            Verify.DRINFELD_LINEAGE_CONVENTION,
        "fusion_parent" => RA._identity_reference(fusion_parent),
        "braided_parent" => RA._identity_reference(braided_parent),
        "balanced_child" => RA._identity_reference(balanced_child),
        "induced_pivotal_child" => RA._identity_reference(pivotal_child),
        "balanced_ribbon" => ribbon,
        "induced_pivotal_spherical" => spherical,
        "ribbon_spherical_agreement" => true)
    lineage_identity =
        RA.IdentityDomainRegistry.mint_registered_identity(
            Spine.IDENTITY_DOMAIN_REGISTRY,
            RA.LINEAGE_PROFILE,
            lineage_payload;
            expected_registry_sha256 =
                Spine.IDENTITY_DOMAIN_REGISTRY_SHA256)

    nonunit = [label for label in labels if label != unit]
    scalar_gauge_vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if get(Nd, (a, b, c), 0) > 0]
    braided_parent_kernel = Dict{String,Any}(
        "schema" => "atlas-r-scalar-subject-kernel@v1-candidate",
        "profile_outcome" => "PROVED",
        "equivalence_ruleset" => GaugeClasses.JOINT_GAUGE_RULESET,
        "fusion_parent_equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1",
        "gauge_signature_schema" => Spine.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "complete_f_coordinate_universe" => true,
        "complete_r_coordinate_universe" => true,
        "complete_joint_coordinate_universe" => true,
        "scalar_f_coordinate_count" => length(fkeys),
        "scalar_r_coordinate_count" => length(rkeys),
        "joint_coordinate_count" => length(fkeys) + length(rkeys),
        "scalar_gauge_vertex_count" => length(scalar_gauge_vertices),
        "f_character_lattice_rank" =>
            length(f_signature_document["saturated_kernel_basis"]),
        "joint_character_lattice_rank" =>
            length(joint_signature_document["saturated_kernel_basis"]),
        "based_ring_automorphism_order" => length(context.automorphisms),
        "fusion_semantic_parent" => fusion_parent,
        "semantic_subject" => braided_parent,
        "semantic_orbit_identity_computed" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "released_authority" => false,
        "product_authority" => false)
    pivotal_kernel = Dict{String,Any}(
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
        "parent_stabilizer_coordinate_orbit_size" =>
            length(pivotal_child["payload"][
                "canonical_parent_minimizer_coordinate_orbit"]),
        "fusion_parent_subject" => fusion_parent,
        "semantic_subject" => pivotal_child,
        "global_refinement_enumeration_computed" => false,
        "independent_mathematical_replay" => false,
        "released_authority" => false,
        "product_authority" => false)

    JSON.print(stdout, Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "profile_outcome" => "PROVED",
        "balanced_local_outcome" => "PROVED",
        "balanced_equivalence_ruleset" =>
            "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1",
        "pivotal_equivalence_ruleset" =>
            "equivalence@v1-parent-stabilizer@v1",
        "canonicalization" =>
            "canonical-parent-signature-minimizer-orbit@v1",
        "label_order" => labels,
        "complete_balanced_coordinate_universe" => true,
        "simple_coordinate_count" => length(labels),
        "fusion_parent_stabilizer_action_count" => length(fusion_actions),
        "braided_parent_stabilizer_action_count" => length(braided_actions),
        "balanced_child_coordinate_orbit_size" =>
            length(balanced_child["payload"][
                "canonical_parent_minimizer_coordinate_orbit"]),
        "induced_pivotal_coordinate_orbit_size" =>
            length(pivotal_child["payload"][
                "canonical_parent_minimizer_coordinate_orbit"]),
        "classification" => Dict(
            "balanced" => true,
            "ribbon" => ribbon,
            "induced_pivotal_spherical" => spherical),
        "braided_parent_kernel" => braided_parent_kernel,
        "induced_pivotal_kernel" => pivotal_kernel,
        "balanced_semantic_subject" => balanced_child,
        "induced_pivotal_semantic_subject" => pivotal_child,
        "lineage_identity" => lineage_identity,
        "lineage_orbit_evidence" => Dict{String,Any}(
            "profile" => ORBIT_LINEAGE_PROFILE,
            "pure_vertex_gauge_action_on_simple_coordinates" => "trivial",
            "drinfeld_lineage_convention" =>
                Verify.DRINFELD_LINEAGE_CONVENTION,
            "fusion_parent_stabilizer_label_actions" => fusion_actions,
            "braided_parent_stabilizer_label_actions" => braided_actions,
            "forgetful_membership_witnesses" =>
                forgetful["forgetful_membership_witnesses"],
            "checked_action_witnesses" => action_witnesses,
            "every_braided_action_descends_to_one_pivotal_orbit" => true),
        "semantic_orbit_identity_computed" => true,
        "lineage_orbit_descent_computed" => true,
        "global_refinement_enumeration_computed" => false,
        "global_refinement_quotient_computed" => false,
        "independent_mathematical_replay" => false,
        "released_authority" => false,
        "product_authority" => false))
end

main()
