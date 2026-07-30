"""Adversarial controls for the ADR 0034 proposal-only pivotal slice."""

import copy
import subprocess

import jsonschema

import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as F_TEST
import atlas_pivotal_primary_artifact as P
import atlas_subject_artifact_registry_v7 as SUBJECTS
import atlas_validator_component_registry_v7 as COMPONENTS
import canonical_identity as CI
import identity_domain_registry_artifact_v5 as IDENTITIES


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError("invalid pivotal artifact behavior accepted: " + label)


def _raw(document):
    return CI.canonical_bytes(document)


def _pointed_f(order):
    n_parent, n_proposition = F_TEST._pointed_n(order)
    document = F_TEST._compact_blob(
        n_parent,
        F_TEST._pointed_entries(
            order, lambda _a, _b, _c: F_TEST._rat(1)))
    decoding = F.decode_f_blob(_raw(document))
    proposition = F.build_validity_proposition(
        decoding["logical_presentation"], n_proposition)
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return decoding["logical_presentation"], proposition


def _pivotal_blob(parent, coordinates):
    return P.blob_document_from_coordinates(parent, coordinates)


def main():
    identity_registry, _identity_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert IDENTITIES.registry_semantic_sha256() == (
        IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert identity_registry["activation"] == "proposal-only"
    assert identity_registry["product_authority"] is False
    assert identity_registry["compatibility_dispositions"][0]["status"] == (
        "compatibility_only_pending_item_accounted_migration")
    assert "independent_pivotal_mathematical_replay" in (
        identity_registry["open_requirements"])
    rejects(
        lambda: IDENTITIES.load_registry(require_released=True),
        "candidate pivotal identity overlay was treated as released")
    changed_identity_registry = copy.deepcopy(identity_registry)
    changed_identity_registry["additional_entries"][0]["namespace"] = "PB"
    rejects(
        lambda: IDENTITIES.validate_registry(changed_identity_registry),
        "registered pivotal identity semantics were mutable")

    subject_registry, _subject_raw = SUBJECTS.load_registry(
        expected_semantic_sha256=SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert SUBJECTS.registry_semantic_sha256() == (
        SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    binding = SUBJECTS.pivotal_binding(subject_registry)
    assert binding["artifact_subject_binding_profile"] == (
        "local-pivotal-validity-precedes-parent-stabilizer-equivalence@v1")
    assert binding["semantic_subject_resolution"][0]["status"] == (
        "pending_content_bound_pivotal_parent_stabilizer_equivalence_component")
    assert binding["semantic_subject_resolution"][1]["status"] == (
        "unresolved_general_matrix_equivalence_v2")
    rejects(
        lambda: SUBJECTS.load_registry(require_released=True),
        "candidate pivotal subject/artifact overlay was treated as released")

    z2_parent, z2_f_proposition = _pointed_f(2)
    positive_document = _pivotal_blob(
        z2_parent, {"g0": F_TEST._rat(1), "g1": F_TEST._rat(1)})
    positive_raw = _raw(positive_document)
    positive = P.decode_pivotal_blob(positive_raw)
    P.validate_decoding(positive_raw, positive)
    assert positive["profile_validity_established"] is False
    assert positive["semantic_subject_minted"] is False
    assert positive["global_refinement_enumeration_computed"] is False
    assert positive["released_authority"] is False
    assert positive["product_authority"] is False

    reordered_document = copy.deepcopy(positive_document)
    reordered_document["entries"].reverse()
    reordered = P.decode_pivotal_blob(_raw(reordered_document))
    assert reordered["physical_blob"]["id"] != positive["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        reordered["logical_presentation"], positive["logical_presentation"])

    positive_proposition = P.build_validity_proposition(
        positive["logical_presentation"], z2_f_proposition)
    P.validate_validity_proposition(positive_proposition)
    payload = positive_proposition["payload"]
    assert payload["outcome"] == "PROVED_VALID"
    assert payload["classification"] == {"pivotal": True, "spherical": True}
    replay = payload["exact_local_replay"]
    assert replay["ordinary"]["outcome"] == "PROVED"
    assert replay["ordinary"]["complete_channel_count"] == 4
    assert replay["ordinary"]["reconstructed_operator_scalar_count"] == 4
    assert replay["semantic_equivalence_computed"] is False
    assert replay["global_refinement_enumeration_computed"] is False
    assert replay["independent_mathematical_replay"] is False
    assert payload["semantic_subject"] is None
    assert payload["spherical_subject"] is None
    assert payload["global_refinement_enumeration_computed"] is False
    assert payload["semantic_identity_resolution"]["status"] == (
        "PENDING_CONTENT_BOUND_PIVOTAL_PARENT_STABILIZER_EQUIVALENCE_COMPONENT")
    rejects(
        lambda: P.semantic_subject_from_proposition(positive_proposition),
        "local pivotal validity minted a child without equivalence")

    negative_document = _pivotal_blob(
        z2_parent, {"g0": F_TEST._rat(1), "g1": F_TEST._rat(-1)})
    negative = P.decode_pivotal_blob(_raw(negative_document))
    negative_proposition = P.build_validity_proposition(
        negative["logical_presentation"], z2_f_proposition)
    assert negative_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert negative_proposition["payload"]["classification"] == {
        "pivotal": True, "spherical": True}
    assert negative["logical_presentation"]["id"] != (
        positive["logical_presentation"]["id"])

    # A non-real Z3 character is a valid pivotal structure but not spherical.
    # This locks sphericality as a separate exact classification rather than a
    # precondition silently deleting a valid pivotal child.
    z3_parent, z3_f_proposition = _pointed_f(3)
    nonspherical_document = _pivotal_blob(z3_parent, {
        "g0": F_TEST._rat(1),
        "g1": F_TEST._zeta3(1),
        "g2": F_TEST._zeta3(2),
    })
    nonspherical = P.decode_pivotal_blob(_raw(nonspherical_document))
    nonspherical_proposition = P.build_validity_proposition(
        nonspherical["logical_presentation"], z3_f_proposition)
    assert nonspherical_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert nonspherical_proposition["payload"]["classification"] == {
        "pivotal": True, "spherical": False}

    invalid_document = _pivotal_blob(z2_parent, {
        "g0": F_TEST._rat(1), "g1": F_TEST._rat(2)})
    invalid = P.decode_pivotal_blob(_raw(invalid_document))
    invalid_proposition = P.build_validity_proposition(
        invalid["logical_presentation"], z2_f_proposition)
    assert invalid_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert invalid_proposition["payload"]["classification"] is None
    assert invalid_proposition["payload"]["exact_local_replay"][
        "ordinary"]["outcome"] == "DISPROVED"

    # The independently constructed Rep(A4) parent exercises the complete
    # matrix-valued pivotal operator on a genuine N^{3,3}_3=2 channel.  Local
    # validity closes, while semantic child equivalence remains unresolved.
    a4_spec = F_TEST._a4_exact_spec()
    a4_n_parent, a4_n_proposition = F_TEST._n_from_spec(a4_spec)
    a4_f_document = F.blob_document_from_spec_v3(a4_spec, a4_n_parent)
    a4_f = F.decode_f_blob(_raw(a4_f_document))
    a4_f_proposition = F.build_validity_proposition(
        a4_f["logical_presentation"], a4_n_proposition)
    assert a4_f_proposition["payload"]["outcome"] == "PROVED_VALID"
    a4_labels = a4_f["logical_presentation"]["payload"]["basis_labels"]
    a4_document = _pivotal_blob(
        a4_f["logical_presentation"],
        {label: F_TEST._rat(1) for label in a4_labels})
    a4 = P.decode_pivotal_blob(_raw(a4_document))
    a4_proposition = P.build_validity_proposition(
        a4["logical_presentation"], a4_f_proposition)
    assert a4_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert a4_proposition["payload"]["classification"] == {
        "pivotal": True, "spherical": True}
    a4_resolution = a4_proposition["payload"]["semantic_identity_resolution"]
    assert a4_resolution["genuine_multiplicity"] is True
    assert a4_resolution["computed"] is False
    assert a4_resolution["status"] == (
        "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2")

    incomplete = copy.deepcopy(positive_document)
    incomplete["entries"].pop()
    rejects(
        lambda: P.decode_pivotal_blob(_raw(incomplete)),
        "one simple-object coordinate was omitted")
    duplicate = copy.deepcopy(positive_document)
    duplicate["entries"].append(copy.deepcopy(duplicate["entries"][0]))
    rejects(
        lambda: P.decode_pivotal_blob(_raw(duplicate)),
        "one simple-object coordinate was repeated")
    outside = copy.deepcopy(positive_document)
    outside["entries"][0]["label"] = "outside"
    rejects(
        lambda: P.decode_pivotal_blob(_raw(outside)),
        "coordinate outside the F parent was accepted")
    reducible_root = copy.deepcopy(positive_document)
    reducible_root["entries"][0]["value"] = {
        "coeffs": [-1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }
    rejects(
        lambda: P.decode_pivotal_blob(_raw(reducible_root)),
        "reducible polynomial was accepted as an exact pivotal value")
    rejects(
        lambda: P.decode_pivotal_blob(b'{\n  "schema": "x"\n}'),
        "noncanonical physical JSON bytes were accepted")
    rejects(
        lambda: P.decode_pivotal_blob(
            b'{"schema":"atlas-pivotal-coordinate-blob@v1-candidate",'
            b'"schema":"atlas-pivotal-coordinate-blob@v1-candidate"}'),
        "duplicate JSON key was accepted")

    rejects(
        lambda: P.build_validity_proposition(
            positive["logical_presentation"], z3_f_proposition),
        "pivotal validity used a different F proposition")
    tampered_logical = copy.deepcopy(positive["logical_presentation"])
    tampered_logical["payload"]["coordinates"][1]["value"] = F_TEST._rat(-1)
    rejects(
        lambda: P.validate_logical_presentation_identity(tampered_logical),
        "logical pivotal payload changed without remint")
    tampered_payload = copy.deepcopy(positive_proposition["payload"])
    tampered_payload["classification"]["spherical"] = False
    reminted_tamper = CI.mint_identity(
        positive_proposition["domain"], positive_proposition["namespace"],
        tampered_payload)
    rejects(
        lambda: P.validate_validity_proposition(reminted_tamper),
        "self-consistent hash bypassed exact pivotal proposition replay")

    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.registry_semantic_sha256() == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert component_registry["product_authority"] is False
    assert "independent_pivotal_mathematical_replay" in (
        component_registry["release_blockers"])
    assert {
        row["role"] for row in component_registry["supplemental_components"]
    } == {
        "artifact_parser", "primary_artifact_validator",
        "proposition_validator",
    }
    parser = COMPONENTS.resolve_component(
        "artifact_parser", scope="pivotal_coordinates")
    primary_validator = COMPONENTS.resolve_component(
        "primary_artifact_validator", scope="pivotal_coordinates")
    proposition_validator = COMPONENTS.resolve_component(
        "proposition_validator",
        scope="pivotal_fusion_category_local_validity")
    component_decoding = parser(positive_raw)
    primary_validator(positive_raw, component_decoding)
    proposition_validator(positive_proposition)
    role_scopes = (
        ("artifact_parser", "pivotal_coordinates"),
        ("primary_artifact_validator", "pivotal_coordinates"),
        ("proposition_validator", "pivotal_fusion_category_local_validity"),
    )
    bindings = [
        COMPONENTS.component_binding(role, scope=scope)
        for role, scope in role_scopes]
    assert len({identity["id"] for identity in bindings}) == 3
    for identity, (role, scope) in zip(bindings, role_scopes):
        COMPONENTS.validate_component_binding(
            identity, role, scope=scope)
    rejects(
        lambda: COMPONENTS.resolve_component(
            "subject_and_parent_validator", scope="pivotal_coordinates"),
        "unimplemented pivotal semantic-subject component was resolved")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "candidate pivotal component overlay was treated as released")

    print(
        "atlas_pivotal_primary_artifact_test: complete dense physical/logical "
        "pivotal coordinates, exact local pivotal/spherical replay, retained "
        "nonspherical child, genuine-multiplicity block, authority separation, "
        "and adversarial controls pass")


if __name__ == "__main__":
    main()
