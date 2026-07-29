"""Scientific and adversarial controls for the scalar-F subject candidate."""

import copy
import json
import os
import subprocess

import jsonschema

import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as FIXTURES
import atlas_f_scalar_subject as SUBJECT
import atlas_n_primary_artifact as N
import atlas_subject_artifact_registry_v4 as SUBJECTS
import atlas_validator_component_registry_v4 as COMPONENTS
import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2


HERE = os.path.dirname(os.path.abspath(__file__))
ZERO_SUPPORT_FIXTURE = os.path.join(
    HERE, "fixtures", "fusion_category",
    "r6_026_solver_counterexample.json")
A4_CERTIFICATE = os.path.join(
    HERE, "fixtures", "a4_neargroup_classification_certificate.json")


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError("invalid scalar F subject behavior accepted: " + label)


def _proposition(parent, parent_proposition, entries, *, dense=False):
    document = FIXTURES._compact_blob(parent, entries)
    if dense:
        document = FIXTURES._dense_blob(document)
    decoding = F.decode_f_blob(CI.canonical_bytes(document))
    proposition = F.build_validity_proposition(
        decoding["logical_presentation"], parent_proposition)
    return document, decoding, proposition


def _pointed_n_presentation(order, source_order, names):
    labels = [names[value] for value in source_order]
    coefficients = []
    for a_label in labels:
        a = next(value for value, name in names.items() if name == a_label)
        for b_label in labels:
            b = next(value for value, name in names.items() if name == b_label)
            for c_label in labels:
                c = next(
                    value for value, name in names.items()
                    if name == c_label)
                coefficients.append(int(c == (a + b) % order))
    document = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": labels,
        "unit_label": names[0],
        "dual_labels": [
            names[(-next(
                value for value, name in names.items()
                if name == label)) % order]
            for label in labels
        ],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": coefficients,
    }
    decoding = N.decode_n_blob(CI.canonical_bytes(document))
    proposition = N.build_validity_proposition(
        decoding["logical_presentation"])
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return decoding["logical_presentation"], proposition


def _pointed_entries_named(order, names, value):
    entries = FIXTURES._pointed_entries(order, value)
    standard = {"g%d" % index: names[index] for index in range(order)}
    for entry in entries:
        for field in ("a", "b", "c", "d", "e", "f"):
            entry[field] = standard[entry[field]]
    return entries


def _exact_zero_support_spec():
    with open(ZERO_SUPPORT_FIXTURE, encoding="utf-8") as handle:
        document = json.load(handle)
    document["schema"] = "spec@v3"
    document["indexing"] = "scalar@v1"
    return DBS.validate_spec_v3(document)


def _matrix_logical_presentation():
    with open(A4_CERTIFICATE, encoding="utf-8") as handle:
        certificate = json.load(handle)
    spec = certificate["classes"][0]["representative_spec"]
    DBS.validate_spec_v3(spec)
    parent, _parent_proposition = FIXTURES._n_from_spec(spec)
    document = F.blob_document_from_spec_v3(spec, parent)
    return F.decode_f_blob(
        CI.canonical_bytes(document))["logical_presentation"]


def _remint_with_signature(kernel, signature_document):
    changed = copy.deepcopy(kernel)
    old = kernel["semantic_subject"]
    parent = old["payload"]["based_ring_identity"]["payload"]
    changed["semantic_subject"] = K2.mint_spine_identity(
        "F", parent["labels"], parent["unit"], parent["N"],
        canonical_f_orbit_signature=CI.canonical_json(signature_document))
    return changed


def main():
    subject_registry, _subject_raw = SUBJECTS.load_registry(
        expected_semantic_sha256=
            SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert SUBJECTS.registry_semantic_sha256() == (
        SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    binding = SUBJECTS.f_binding(subject_registry)
    scalar, matrix = binding["semantic_subject_resolution"]
    assert scalar["status"] == (
        "content_bound_candidate_available_not_released")
    assert scalar["identity_profile"] == {
        "object_kind": "categorical_spine",
        "identity_profile": "spine-canonical-key@v3",
        "equivalence_ruleset": "equivalence@v1",
    }
    assert matrix == {
        "applicability": "genuine-multiplicity-matrix-presentation",
        "status": "unresolved_general_equivalence_v2",
        "identity_profile": None,
    }
    assert subject_registry["product_authority"] is False
    rejects(
        lambda: SUBJECTS.load_registry(require_released=True),
        "proposal subject registry was treated as released")
    mutated_subject_registry = copy.deepcopy(subject_registry)
    mutated_subject_registry["replacement_bindings"][0][
        "scalar_equivalence_profile"]["ruleset"] = "presentation-equality"
    rejects(
        lambda: SUBJECTS.validate_registry(mutated_subject_registry),
        "scalar equivalence ruleset was caller-mutable")

    z2_parent, z2_parent_proposition = FIXTURES._pointed_n(2)
    z2_entries = FIXTURES._pointed_entries(
        2, lambda _a, _b, _c: FIXTURES._rat(1))
    _compact_document, compact, compact_proposition = _proposition(
        z2_parent, z2_parent_proposition, z2_entries)
    _dense_document, dense, dense_proposition = _proposition(
        z2_parent, z2_parent_proposition, z2_entries, dense=True)
    assert compact["physical_blob"]["id"] != dense["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        compact["logical_presentation"], dense["logical_presentation"])
    assert CI.compare_identity_for_write(
        compact_proposition, dense_proposition)

    z2_resolution = SUBJECT.resolve_scalar_subject(compact_proposition)
    z2_subject = z2_resolution["semantic_subject"]
    K2.validate_spine_identity(z2_subject, expected_level="F")
    assert z2_resolution["equivalence_computed"] is True
    assert z2_resolution["released_authority"] is False
    assert z2_resolution["product_authority"] is False
    assert CI.compare_identity_for_write(
        z2_subject["payload"]["based_ring_identity"],
        compact_proposition["payload"]["based_ring_semantic_parent"])

    # Empty coordinate space is a genuine exact case, not missing data.
    rank_one_parent, rank_one_parent_proposition = FIXTURES._pointed_n(1)
    _rank_one_document, _rank_one_decoding, rank_one_proposition = (
        _proposition(rank_one_parent, rank_one_parent_proposition, []))
    rank_one_subject = SUBJECT.semantic_subject_from_proposition(
        rank_one_proposition)
    rank_one_signature = CI.loads_exact_json(
        rank_one_subject["payload"]["canonical_f_orbit_signature"])
    assert rank_one_signature["support_pattern"] == []
    assert rank_one_signature["saturated_kernel_basis"] == []
    assert rank_one_signature["invariant_vector"] == []

    z3_parent, z3_parent_proposition = FIXTURES._pointed_n(3)
    trivial_entries = FIXTURES._pointed_entries(
        3, lambda _a, _b, _c: FIXTURES._rat(1))
    _trivial_document, _trivial_decoding, trivial_proposition = _proposition(
        z3_parent, z3_parent_proposition, trivial_entries)
    gauged_entries = FIXTURES._pointed_entries(
        3, lambda a, b, c: FIXTURES._coboundary_value(3, a, b, c))
    _gauged_document, _gauged_decoding, gauged_proposition = _proposition(
        z3_parent, z3_parent_proposition, gauged_entries)
    cocycle_entries = FIXTURES._pointed_entries(
        3,
        lambda a, b, c: FIXTURES._zeta3(a * ((b + c) // 3)))
    _cocycle_document, _cocycle_decoding, cocycle_proposition = _proposition(
        z3_parent, z3_parent_proposition, cocycle_entries)

    trivial_subject = SUBJECT.semantic_subject_from_proposition(
        trivial_proposition)
    gauged_subject = SUBJECT.semantic_subject_from_proposition(
        gauged_proposition)
    cocycle_subject = SUBJECT.semantic_subject_from_proposition(
        cocycle_proposition)
    assert CI.compare_identity_for_write(trivial_subject, gauged_subject)
    assert trivial_subject["id"] != cocycle_subject["id"]

    # Simultaneous label renaming and incoming-order change do not change the
    # category.  This is separate from the nontrivial gauge control above.
    names = {0: "unit", 1: "right", 2: "left"}
    relabeled_parent, relabeled_parent_proposition = (
        _pointed_n_presentation(3, [2, 0, 1], names))
    relabeled_entries = _pointed_entries_named(
        3, names, lambda _a, _b, _c: FIXTURES._rat(1))
    _relabeled_document, _relabeled_decoding, relabeled_proposition = (
        _proposition(
            relabeled_parent, relabeled_parent_proposition,
            relabeled_entries))
    relabeled_subject = SUBJECT.semantic_subject_from_proposition(
        relabeled_proposition)
    assert CI.compare_identity_for_write(
        trivial_subject, relabeled_subject)

    # A real exact multiplicity-free fusion category with zero F entries
    # exercises the support-restricted saturated lattice.  Basis rows have
    # one column per nonzero support coordinate, not one per ambient F slot.
    zero_spec = _exact_zero_support_spec()
    zero_parent, zero_parent_proposition = FIXTURES._n_from_spec(zero_spec)
    zero_blob = F.blob_document_from_spec_v3(zero_spec, zero_parent)
    zero_decoding = F.decode_f_blob(CI.canonical_bytes(zero_blob))
    zero_proposition = F.build_validity_proposition(
        zero_decoding["logical_presentation"], zero_parent_proposition)
    assert zero_proposition["payload"]["outcome"] == "PROVED_VALID"
    zero_subject = SUBJECT.semantic_subject_from_proposition(zero_proposition)
    zero_signature = CI.loads_exact_json(
        zero_subject["payload"]["canonical_f_orbit_signature"])
    assert 0 in zero_signature["support_pattern"]
    support_size = sum(zero_signature["support_pattern"])
    assert all(
        len(row) == support_size
        for row in zero_signature["saturated_kernel_basis"])

    invalid_entries = FIXTURES._pointed_entries(
        3, lambda _a, _b, _c: FIXTURES._rat(1))
    invalid_entries[0]["value"] = FIXTURES._rat(2)
    _invalid_document, _invalid_decoding, invalid_proposition = _proposition(
        z3_parent, z3_parent_proposition, invalid_entries)
    assert invalid_proposition["payload"]["outcome"] == "PROVED_INVALID"
    rejects(
        lambda: SUBJECT.resolve_scalar_subject(invalid_proposition),
        "proved-invalid F presentation acquired a semantic subject")

    # Genuine multiplicity never enters the scalar kernel.  The existing F
    # validity suite separately checks the complete Rep(A4) matrix positive.
    matrix_logical = _matrix_logical_presentation()
    rejects(
        lambda: SUBJECT._scalar_transport(matrix_logical),
        "genuine-multiplicity F data entered scalar equivalence")

    kernel = z2_resolution["kernel_receipt"]
    changed_count = copy.deepcopy(kernel)
    changed_count["scalar_coordinate_count"] += 1
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_count, compact_proposition),
        "kernel changed the complete coordinate count")
    changed_automorphisms = copy.deepcopy(kernel)
    changed_automorphisms["based_ring_automorphism_order"] += 1
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_automorphisms, compact_proposition),
        "kernel changed the based-ring automorphism census")
    changed_address = copy.deepcopy(kernel)
    changed_address["semantic_subject"]["id"] = (
        "SP2-sha256-" + "0" * 64)
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_address, compact_proposition),
        "kernel changed a full identity address without its payload")

    signature = CI.loads_exact_json(
        kernel["semantic_subject"]["payload"][
            "canonical_f_orbit_signature"])
    boolean_support = copy.deepcopy(signature)
    boolean_support["support_pattern"][0] = True
    rejects(
        lambda: SUBJECT._validate_kernel(
            _remint_with_signature(kernel, boolean_support),
            compact_proposition),
        "boolean support marker was accepted as exact 0/1")
    malformed_basis = copy.deepcopy(signature)
    malformed_basis["saturated_kernel_basis"][0].append(0)
    rejects(
        lambda: SUBJECT._validate_kernel(
            _remint_with_signature(kernel, malformed_basis),
            compact_proposition),
        "lattice basis used the ambient rather than support dimension")

    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.registry_semantic_sha256() == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert component_registry["product_authority"] is False
    assert component_registry["partially_implemented_roles"] == [
        "subject_and_parent_validator"]
    resolver = COMPONENTS.resolve_component(
        "subject_and_parent_validator", scope="f_coordinates_scalar")
    assert resolver is SUBJECT.semantic_subject_from_proposition
    component_binding = COMPONENTS.component_binding(
        "subject_and_parent_validator", scope="fusion_category_scalar")
    COMPONENTS.validate_component_binding(
        component_binding, "subject_and_parent_validator",
        scope="fusion_category_scalar")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "subject_and_parent_validator", scope="f_coordinates_matrix"),
        "scalar subject component was resolved for matrix equivalence")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "subject_and_parent_validator", scope="r_coordinates"),
        "scalar subject component was resolved for R")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "candidate scalar component was treated as released")
    mutated_component_registry = copy.deepcopy(component_registry)
    mutated_component_registry["supplemental_components"][0][
        "semantic_contract"] = "presentation-equality"
    rejects(
        lambda: COMPONENTS.validate_registry(mutated_component_registry),
        "component equivalence semantics were caller-mutable")

    print(
        "atlas_f_scalar_subject_test: exact Aut(N)-by-gauge identity, "
        "dense/compact equality, gauge and relabel invariance, inequivalent "
        "cocycle separation, empty and zero-support cases, matrix "
        "fail-closure, content binding, and tamper controls pass")


if __name__ == "__main__":
    main()
