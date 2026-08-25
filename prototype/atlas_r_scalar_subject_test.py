"""Scientific and adversarial controls for the scalar joint-F/R subject."""

import copy
from fractions import Fraction
import jsonschema
import subprocess

import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as F_TEST
import atlas_f_scalar_subject_test as F_SUBJECT_TEST
import atlas_r_primary_artifact as R
import atlas_r_primary_artifact_test as R_TEST
import atlas_r_scalar_subject as SUBJECT
import atlas_subject_artifact_current_candidate as SUBJECTS
import atlas_validator_component_current_candidate as COMPONENT_DESCRIPTORS
import atlas_validator_component_current_runtime as COMPONENTS
import canonical_identity as CI
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError(
        "invalid scalar joint F/R subject behavior accepted: " + label)


def _r_presentation(f_parent, entries, *, dense=False):
    document = R_TEST._compact_blob(f_parent, entries)
    if dense:
        document = R_TEST._dense_blob(document)
    decoding = R.decode_r_blob(CI.canonical_bytes(document))
    return document, decoding


def _r_proposition(f_parent, f_proposition, entries):
    document, decoding = _r_presentation(f_parent, entries)
    proposition = R.build_validity_proposition(
        decoding["logical_presentation"], f_proposition)
    return document, decoding, proposition


def _named_r_entries(order, names, value):
    entries = R_TEST._pointed_r_entries(order, value)
    standard = {"g%d" % index: names[index] for index in range(order)}
    for entry in entries:
        for field in ("a", "b", "c"):
            entry[field] = standard[entry[field]]
    return entries


def _remint_with_joint_signature(kernel, signature_document):
    changed = copy.deepcopy(kernel)
    old = kernel["semantic_subject"]
    parent = old["payload"]["based_ring_identity"]["payload"]
    changed["semantic_subject"] = K2.mint_spine_identity(
        "R", parent["labels"], parent["unit"], parent["N"],
        canonical_f_orbit_signature=old["payload"][
            "canonical_f_orbit_signature"],
        canonical_joint_fr_orbit_signature=CI.canonical_json(
            signature_document))
    return changed


def main():
    subject_registry = (
        SUBJECTS.open_default_current_subject_artifact_registry())
    assert subject_registry.registry_sha256 == SUBJECTS.REGISTRY_SHA256
    binding = subject_registry.resolve_artifact_binding("r_coordinates")
    scalar, matrix = binding["semantic_subject_resolution"]
    assert scalar["status"] == (
        "content_bound_candidate_available_not_released")
    assert scalar["identity_profile"] == {
        "object_kind": "categorical_spine",
        "identity_profile": "spine-canonical-key@v3",
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
    }
    assert binding["scalar_joint_equivalence_profile"]["claim_scope"] == (
        "one-valid-presentation-orbit-identity-no-solution-set-partition-or-"
        "exhaustion@v1")
    assert matrix == {
        "applicability": "genuine-multiplicity-matrix-presentation",
        "status": "unresolved_general_matrix_equivalence_v2",
        "identity_profile": None,
    }
    assert subject_registry.release_authority is False
    changed_subject_registry = subject_registry.document
    r_binding = next(
        row for row in changed_subject_registry["artifact_bindings"]
        if row["id"] == "r_coordinates")
    r_binding["scalar_joint_equivalence_profile"]["claim_scope"] = (
            "all-solutions-classified")
    rejects(
        lambda: SUBJECTS.loads_current_subject_artifact_registry(
            CI.canonical_bytes(changed_subject_registry) + b"\n"),
        "single-presentation identity was widened to global completeness")

    # Dense and compact physical encodings close to the same exact logical R
    # function before semantic identity is considered.  The semion also
    # exercises a non-rational exact root in the joint character lattice.
    semion_f, semion_f_proposition = R_TEST._pointed_f(
        2, lambda _a, _b, _c: R_TEST._rat(-1))
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    negative_i = dict(positive_i, root_index=1)
    compact_document, compact = _r_presentation(
        semion_f,
        R_TEST._pointed_r_entries(2, lambda _a, _b: positive_i))
    dense_document, dense = _r_presentation(
        semion_f,
        R_TEST._pointed_r_entries(2, lambda _a, _b: positive_i),
        dense=True)
    assert compact["physical_blob"]["id"] != dense["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        compact["logical_presentation"], dense["logical_presentation"])
    semion_proposition = R.build_validity_proposition(
        compact["logical_presentation"], semion_f_proposition)
    assert semion_proposition["payload"]["outcome"] == "PROVED_VALID"
    semion_resolution = SUBJECT.resolve_scalar_subject(semion_proposition)
    semion_subject = semion_resolution["semantic_subject"]
    semion_f_parent = semion_resolution["fusion_semantic_parent"]
    K2.validate_spine_identity(semion_subject, expected_level="R")
    K2.validate_spine_identity(semion_f_parent, expected_level="F")
    assert CI.compare_identity_for_write(
        K2.expected_f_parent_identity(semion_subject), semion_f_parent)
    assert semion_resolution["semantic_orbit_identity_computed"] is True
    assert semion_resolution["solution_family_exhaustion_computed"] is False
    assert semion_resolution[
        "solution_set_orbit_partition_computed"] is False
    assert semion_resolution["global_braiding_enumeration_computed"] is False
    assert semion_resolution["released_authority"] is False
    assert semion_resolution["product_authority"] is False

    # Semion and anti-semion have the same exact fusion-category parent but
    # distinct braided-category subjects.
    _anti_document, _anti, anti_proposition = _r_proposition(
        semion_f, semion_f_proposition,
        R_TEST._pointed_r_entries(2, lambda _a, _b: negative_i))
    assert anti_proposition["payload"]["outcome"] == "PROVED_VALID"
    anti_resolution = SUBJECT.resolve_scalar_subject(anti_proposition)
    assert CI.compare_identity_for_write(
        semion_f_parent, anti_resolution["fusion_semantic_parent"])
    assert semion_subject["id"] != anti_resolution["semantic_subject"]["id"]

    # A normalized asymmetric vertex-basis change modifies both F and R.  It
    # is the convention-sensitive positive control for the relative R gauge
    # row, not merely an F-only or symmetric-gauge test.
    def cochain(a, b):
        if a == 0 or b == 0:
            return Fraction(1)
        return Fraction(2) if (a, b) == (1, 2) else Fraction(1)

    def gauged_f(a, b, c):
        return R_TEST._rat(
            cochain(a, b) * cochain((a + b) % 3, c) /
            (cochain(b, c) * cochain(a, (b + c) % 3)))

    def gauged_r(a, b):
        return R_TEST._rat(cochain(a, b) / cochain(b, a))

    z3_source_f, z3_source_f_proposition = R_TEST._pointed_f(
        3, lambda _a, _b, _c: R_TEST._rat(1))
    z3_gauged_f, z3_gauged_f_proposition = R_TEST._pointed_f(3, gauged_f)
    _z3_source_document, _z3_source, z3_source_proposition = _r_proposition(
        z3_source_f, z3_source_f_proposition,
        R_TEST._pointed_r_entries(
            3, lambda _a, _b: R_TEST._rat(1)))
    _z3_gauged_document, _z3_gauged, z3_gauged_proposition = _r_proposition(
        z3_gauged_f, z3_gauged_f_proposition,
        R_TEST._pointed_r_entries(3, gauged_r))
    z3_source_subject = SUBJECT.semantic_subject_from_proposition(
        z3_source_proposition)
    z3_gauged_subject = SUBJECT.semantic_subject_from_proposition(
        z3_gauged_proposition)
    assert CI.compare_identity_for_write(
        z3_source_subject, z3_gauged_subject)

    # Simultaneous label renaming and incoming order change is the Aut(N)
    # control and is logically independent of the gauge control above.
    names = {0: "unit", 1: "right", 2: "left"}
    relabeled_n, relabeled_n_proposition = (
        F_SUBJECT_TEST._pointed_n_presentation(3, [2, 0, 1], names))
    relabeled_f_entries = F_SUBJECT_TEST._pointed_entries_named(
        3, names, lambda _a, _b, _c: F_TEST._rat(1))
    _relabeled_f_document, relabeled_f, relabeled_f_proposition = (
        F_SUBJECT_TEST._proposition(
            relabeled_n, relabeled_n_proposition, relabeled_f_entries))
    _relabeled_r_document, _relabeled_r, relabeled_r_proposition = (
        _r_proposition(
            relabeled_f["logical_presentation"], relabeled_f_proposition,
            _named_r_entries(
                3, names, lambda _a, _b: R_TEST._rat(1))))
    relabeled_subject = SUBJECT.semantic_subject_from_proposition(
        relabeled_r_proposition)
    assert CI.compare_identity_for_write(
        z3_source_subject, relabeled_subject)

    # Rank one has genuinely empty independent F and R coordinate universes;
    # this is complete data, not missing data.
    rank_one_f, rank_one_f_proposition = R_TEST._pointed_f(
        1, lambda _a, _b, _c: R_TEST._rat(1))
    _rank_one_document, _rank_one, rank_one_proposition = _r_proposition(
        rank_one_f, rank_one_f_proposition, [])
    rank_one_resolution = SUBJECT.resolve_scalar_subject(
        rank_one_proposition)
    rank_one_kernel = rank_one_resolution["kernel_receipt"]
    assert rank_one_kernel["scalar_f_coordinate_count"] == 0
    assert rank_one_kernel["scalar_r_coordinate_count"] == 0
    rank_one_signature = CI.loads_exact_json(
        rank_one_resolution["semantic_subject"]["payload"][
            "canonical_joint_fr_orbit_signature"])
    assert rank_one_signature["support_pattern"] == []
    assert rank_one_signature["saturated_kernel_basis"] == []
    assert rank_one_signature["invariant_vector"] == []

    # Local invalidity never enters semantic identity.
    _invalid_document, _invalid, invalid_proposition = _r_proposition(
        semion_f, semion_f_proposition,
        R_TEST._pointed_r_entries(2, lambda _a, _b: R_TEST._rat(2)))
    assert invalid_proposition["payload"]["outcome"] == "PROVED_INVALID"
    rejects(
        lambda: SUBJECT.resolve_scalar_subject(invalid_proposition),
        "proved-invalid R presentation acquired a semantic subject")

    # Genuine multiplicity fails closed before the scalar joint kernel.  The
    # R local-validity suite separately proves this complete Rep(A4) control.
    a4_spec = R_TEST._a4_gauged_exact_spec()
    a4_n, _a4_n_proposition = F_TEST._n_from_spec(a4_spec)
    a4_f_document = F.blob_document_from_spec_v3(a4_spec, a4_n)
    a4_f = F.decode_f_blob(CI.canonical_bytes(a4_f_document))
    a4_r_document = R.blob_document_from_spec_v3(
        a4_spec, a4_f["logical_presentation"])
    a4_r = R.decode_r_blob(CI.canonical_bytes(a4_r_document))
    rejects(
        lambda: SUBJECT._scalar_transport(a4_r["logical_presentation"]),
        "genuine-multiplicity R data entered scalar equivalence")

    # Every semantic field emitted by the Julia kernel is re-bound or
    # independently reconstructed in Python.
    kernel = semion_resolution["kernel_receipt"]
    changed_count = copy.deepcopy(kernel)
    changed_count["scalar_r_coordinate_count"] += 1
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_count, semion_proposition, semion_f_parent),
        "kernel changed the complete R-coordinate count")
    changed_automorphisms = copy.deepcopy(kernel)
    changed_automorphisms["based_ring_automorphism_order"] += 1
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_automorphisms, semion_proposition, semion_f_parent),
        "kernel changed the based-ring automorphism census")
    changed_parent = copy.deepcopy(kernel)
    changed_parent["fusion_semantic_parent"]["id"] = (
        "SP2-sha256-" + "0" * 64)
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_parent, semion_proposition, semion_f_parent),
        "kernel changed the fusion-parent address")
    changed_address = copy.deepcopy(kernel)
    changed_address["semantic_subject"]["id"] = (
        "SP2-sha256-" + "0" * 64)
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_address, semion_proposition, semion_f_parent),
        "kernel changed the braided-subject address")
    changed_global_claim = copy.deepcopy(kernel)
    changed_global_claim["global_braiding_enumeration_computed"] = True
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_global_claim, semion_proposition, semion_f_parent),
        "single-object kernel claimed global braiding enumeration")

    joint_signature = CI.loads_exact_json(
        kernel["semantic_subject"]["payload"][
            "canonical_joint_fr_orbit_signature"])
    malformed_basis = copy.deepcopy(joint_signature)
    malformed_basis["saturated_kernel_basis"][0][0] += 1
    rejects(
        lambda: SUBJECT._validate_kernel(
            _remint_with_joint_signature(kernel, malformed_basis),
            semion_proposition, semion_f_parent),
        "Julia joint lattice differed from independent Python reconstruction")

    # A supplied canonical lattice is proved directly rather than rebuilt by
    # a second Smith decomposition.  Direct validation still rejects a
    # same-shape, full-rank lattice that does not annihilate the exponent
    # matrix, so this is a performance change rather than a weaker contract.
    lattice_matrix = [[1, 0], [0, 1], [1, 1]]
    lattice_basis = SUBJECT.GAUGE_LATTICE.canonical_saturated_left_kernel(
        lattice_matrix)
    lattice_signature = {
        "schema": SUBJECT.GAUGE_SIGNATURE_SCHEMA,
        "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
        "support_pattern": [1, 1, 1],
        "saturated_kernel_basis": lattice_basis,
        "invariant_vector": [F_TEST._rat(1) for _row in lattice_basis],
    }
    original_reconstruct = (
        SUBJECT.GAUGE_LATTICE.canonical_saturated_left_kernel)

    def forbidden_reconstruction(_matrix):
        raise AssertionError("lattice validation reconstructed the kernel")

    SUBJECT.GAUGE_LATTICE.canonical_saturated_left_kernel = (
        forbidden_reconstruction)
    try:
        assert SUBJECT._validate_lattice_signature(
            CI.canonical_json(lattice_signature), 3,
            lattice_matrix) == lattice_signature
        invalid_lattice = copy.deepcopy(lattice_signature)
        invalid_lattice["saturated_kernel_basis"][0][0] += 1
        rejects(
            lambda: SUBJECT._validate_lattice_signature(
                CI.canonical_json(invalid_lattice), 3, lattice_matrix),
            "direct lattice proof accepted a non-kernel basis")
    finally:
        SUBJECT.GAUGE_LATTICE.canonical_saturated_left_kernel = (
            original_reconstruct)

    components = COMPONENTS.open_default_current_validator_callbacks()
    component_registry = components.component_registry.document
    assert components.product_authority is False
    assert component_registry["global_role_completion_claimed"] is False
    resolver = components.resolve_component(
        "subject_and_parent_validator", scope="r_coordinates_scalar")
    assert resolver is SUBJECT.semantic_subject_from_proposition
    component_binding = components.callback_binding(
        "subject_and_parent_validator",
        scope="braided_fusion_category_scalar")
    components.validate_callback_binding(
        component_binding, "subject_and_parent_validator",
        scope="braided_fusion_category_scalar")
    rejects(
        lambda: components.resolve_component(
            "subject_and_parent_validator", scope="r_coordinates_matrix"),
        "scalar joint subject component was resolved for matrix equivalence")
    rejects(
        lambda: components.resolve_component(
            "subject_and_parent_validator", scope="global_braiding_census"),
        "single-subject component was resolved for global completeness")
    f_resolver = components.resolve_component(
        "subject_and_parent_validator", scope="f_coordinates_scalar")
    assert f_resolver is not resolver
    assert f_resolver.__module__ == "atlas_f_scalar_subject"
    changed_component_registry = copy.deepcopy(component_registry)
    changed_component_registry["scope_index"].pop()
    rejects(
        lambda: COMPONENT_DESCRIPTORS.
            loads_current_validator_component_registry(
                CI.canonical_bytes(changed_component_registry) + b"\n"),
        "component semantics were widened beyond one presentation orbit")

    print(
        "atlas_r_scalar_subject_test: exact joint Aut(N)-by-gauge identity, "
        "semion separation, asymmetric gauge and relabel invariance, empty "
        "universe, matrix fail-closure, no-global-claim boundary, content "
        "binding, and tamper controls pass")


if __name__ == "__main__":
    main()
