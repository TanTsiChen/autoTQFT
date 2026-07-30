"""Adversarial controls for the ADR 0034 proposal-only balanced slice."""

import copy
import subprocess

import jsonschema

import atlas_balanced_primary_artifact as B
import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as F_TEST
import atlas_r_primary_artifact as R
import atlas_r_primary_artifact_test as R_TEST
import atlas_subject_artifact_registry_v9 as SUBJECTS
import atlas_validator_component_registry_v9 as COMPONENTS
import canonical_identity as CI
import identity_domain_registry_artifact_v6 as IDENTITIES


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError("invalid balanced artifact behavior accepted: " + label)


def _raw(document):
    return CI.canonical_bytes(document)


def _pointed_f(order, f_value):
    n_parent, n_proposition = F_TEST._pointed_n(order)
    document = F_TEST._compact_blob(
        n_parent, F_TEST._pointed_entries(order, f_value))
    decoding = F.decode_f_blob(_raw(document))
    proposition = F.build_validity_proposition(
        decoding["logical_presentation"], n_proposition)
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return decoding["logical_presentation"], proposition


def _pointed_r(order, f_value, r_value):
    f_parent, f_proposition = _pointed_f(order, f_value)
    document = R_TEST._compact_blob(
        f_parent, R_TEST._pointed_r_entries(order, r_value))
    decoding = R.decode_r_blob(_raw(document))
    proposition = R.build_validity_proposition(
        decoding["logical_presentation"], f_proposition)
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return decoding["logical_presentation"], proposition


def _balanced(parent, coordinates):
    document = B.blob_document_from_coordinates(parent, coordinates)
    raw = _raw(document)
    decoding = B.decode_balanced_blob(raw)
    B.validate_decoding(raw, decoding)
    return document, raw, decoding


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
    assert "independent_balanced_mathematical_replay" in (
        identity_registry["open_requirements"])
    rejects(
        lambda: IDENTITIES.load_registry(require_released=True),
        "candidate balanced identity overlay was treated as released")
    changed_identity_registry = copy.deepcopy(identity_registry)
    changed_identity_registry["additional_entries"][0]["namespace"] = "PB"
    rejects(
        lambda: IDENTITIES.validate_registry(changed_identity_registry),
        "registered balanced identity semantics were mutable")

    subject_registry, _subject_raw = SUBJECTS.load_registry(
        expected_semantic_sha256=SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert SUBJECTS.registry_semantic_sha256() == (
        SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    binding = SUBJECTS.balanced_binding(subject_registry)
    assert binding["artifact_subject_binding_profile"] == (
        "local-balanced-lineage-validity-precedes-parent-stabilizer-"
        "equivalence@v1")
    assert binding["drinfeld_lineage_convention"] == (
        B.DRINFELD_LINEAGE_CONVENTION)
    assert binding["semantic_subject_resolution"][0]["status"] == (
        "pending_content_bound_balanced_and_induced_pivotal_parent_"
        "stabilizer_component")
    assert binding["semantic_subject_resolution"][1]["status"] == (
        "unresolved_general_matrix_equivalence_v2")
    rejects(
        lambda: SUBJECTS.load_registry(require_released=True),
        "candidate balanced subject/artifact overlay was treated as released")

    # Semion locks the pivotal-indicator-sensitive Drinfeld formula.  The
    # displayed R scalar is i, but the accepted fair duality factor is -1, so
    # u_s=-i and theta_s=i induces the trivial pivotal coordinate.
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    negative_i = copy.deepcopy(positive_i)
    negative_i["root_index"] = 1
    semion_r, semion_r_proposition = _pointed_r(
        2, lambda _a, _b, _c: F_TEST._rat(-1),
        lambda _a, _b: positive_i)
    semion_document, semion_raw, semion = _balanced(
        semion_r, {"g0": F_TEST._rat(1), "g1": positive_i})
    assert semion["profile_validity_established"] is False
    assert semion["drinfeld_lineage_established"] is False
    assert semion["semantic_subject_minted"] is False
    assert semion["global_refinement_enumeration_computed"] is False
    assert semion["released_authority"] is False
    assert semion["product_authority"] is False

    reordered_document = copy.deepcopy(semion_document)
    reordered_document["entries"].reverse()
    reordered = B.decode_balanced_blob(_raw(reordered_document))
    assert reordered["physical_blob"]["id"] != semion["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        reordered["logical_presentation"], semion["logical_presentation"])

    semion_proposition = B.build_validity_proposition(
        semion["logical_presentation"], semion_r_proposition)
    payload = semion_proposition["payload"]
    assert payload["outcome"] == "PROVED_VALID"
    assert payload["classification"] == {"balanced": True, "ribbon": True}
    evidence = payload["exact_local_replay"]["ordinary"]["lineage_evidence"]
    assert evidence["reconstructed_balancing_block_count"] == 4
    assert evidence["drinfeld_duality_factors"]["g1"] == F_TEST._rat(-1)
    assert evidence["fair_unit_channel_braidings"]["g1"] == positive_i
    assert evidence["drinfeld_scalars"]["g1"] == negative_i
    assert evidence["induced_pivotal_coordinates"] == {
        "g0": F_TEST._rat(1), "g1": F_TEST._rat(1)}
    assert evidence["ribbon_spherical_agreement"] is True
    derived = payload["derived_pivotal"]
    assert derived["derivation"] == (
        "verifier-derived-from-exact-f-r-theta-no-producer-premise@v1")
    assert derived["semantic_subject"] is None
    assert derived["validity_proposition"]["payload"]["classification"] == {
        "pivotal": True, "spherical": True}
    derived_coordinates = {
        row["label"]: row["value"]
        for row in derived["decoding"]["logical_presentation"]["payload"][
            "coordinates"]}
    assert derived_coordinates == evidence["induced_pivotal_coordinates"]
    assert payload["semantic_subject"] is None
    assert payload["ribbon_subject"] is None
    assert payload["global_refinement_enumeration_computed"] is False
    rejects(
        lambda: B.semantic_subject_from_proposition(semion_proposition),
        "local balanced validity minted a child without equivalence")

    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.registry_semantic_sha256() == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert component_registry["product_authority"] is False
    assert "independent_balanced_mathematical_replay" in (
        component_registry["release_blockers"])
    assert {
        row["role"] for row in component_registry["supplemental_components"]
    } == {
        "artifact_parser", "primary_artifact_validator",
        "proposition_validator",
    }
    parser = COMPONENTS.resolve_component(
        "artifact_parser", scope="balanced_coordinates")
    primary_validator = COMPONENTS.resolve_component(
        "primary_artifact_validator", scope="balanced_coordinates")
    proposition_validator = COMPONENTS.resolve_component(
        "proposition_validator",
        scope="balanced_braided_fusion_category_local_validity")
    component_decoding = parser(semion_raw)
    primary_validator(semion_raw, component_decoding)
    proposition_validator(semion_proposition)
    role_scopes = (
        ("artifact_parser", "balanced_coordinates"),
        ("primary_artifact_validator", "balanced_coordinates"),
        ("proposition_validator",
         "balanced_braided_fusion_category_local_validity"),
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
            "subject_and_parent_validator", scope="balanced_coordinates"),
        "unimplemented balanced semantic-subject component was resolved")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "candidate balanced component overlay was treated as released")

    # A complete twist can be mathematically invalid.  This is an exact
    # negative local proposition, not missing input and not a derived child.
    invalid_document, _invalid_raw, invalid = _balanced(
        semion_r, {"g0": F_TEST._rat(1), "g1": F_TEST._rat(1)})
    invalid_proposition = B.build_validity_proposition(
        invalid["logical_presentation"], semion_r_proposition)
    assert invalid_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert invalid_proposition["payload"]["classification"] is None
    assert invalid_proposition["payload"]["derived_pivotal"] is None

    # Pointed Z3 has balanced non-ribbon children.  The child must survive,
    # and its verifier-derived pivotal structure must be nonspherical.
    z3_r, z3_r_proposition = _pointed_r(
        3, lambda _a, _b, _c: F_TEST._rat(1),
        lambda a, b: F_TEST._zeta3(a * b))
    _z3_document, _z3_raw, z3 = _balanced(z3_r, {
        "g0": F_TEST._rat(1),
        "g1": F_TEST._zeta3(2),
        "g2": F_TEST._rat(1),
    })
    z3_proposition = B.build_validity_proposition(
        z3["logical_presentation"], z3_r_proposition)
    z3_payload = z3_proposition["payload"]
    assert z3_payload["outcome"] == "PROVED_VALID"
    assert z3_payload["classification"] == {
        "balanced": True, "ribbon": False}
    z3_evidence = z3_payload["exact_local_replay"]["ordinary"][
        "lineage_evidence"]
    assert set(z3_evidence["ribbon_failure_labels"]) == {"g1", "g2"}
    assert z3_evidence["induced_pivotal_spherical"] is False
    assert z3_payload["derived_pivotal"]["validity_proposition"]["payload"][
        "classification"] == {"pivotal": True, "spherical": False}

    # The independently constructed Rep(A4) parent exercises a genuine
    # N^{3,3}_3=2 double-braiding block and the complete induced pivotal path.
    # Local validity closes, while semantic child equivalence stays unresolved.
    a4_spec = F_TEST._a4_exact_spec()
    a4_n_parent, a4_n_proposition = F_TEST._n_from_spec(a4_spec)
    a4_f_document = F.blob_document_from_spec_v3(a4_spec, a4_n_parent)
    a4_f = F.decode_f_blob(_raw(a4_f_document))
    a4_f_proposition = F.build_validity_proposition(
        a4_f["logical_presentation"], a4_n_proposition)
    assert a4_f_proposition["payload"]["outcome"] == "PROVED_VALID"
    a4_r_document = R.blob_document_from_spec_v3(
        a4_spec, a4_f["logical_presentation"])
    a4_r = R.decode_r_blob(_raw(a4_r_document))
    a4_r_proposition = R.build_validity_proposition(
        a4_r["logical_presentation"], a4_f_proposition)
    assert a4_r_proposition["payload"]["outcome"] == "PROVED_VALID"
    a4_labels = a4_r["logical_presentation"]["payload"]["basis_labels"]
    _a4_document, _a4_raw, a4 = _balanced(
        a4_r["logical_presentation"],
        {label: F_TEST._rat(1) for label in a4_labels})
    a4_proposition = B.build_validity_proposition(
        a4["logical_presentation"], a4_r_proposition)
    a4_payload = a4_proposition["payload"]
    assert a4_payload["outcome"] == "PROVED_VALID"
    assert a4_payload["classification"] == {"balanced": True, "ribbon": True}
    assert a4_payload["semantic_identity_resolution"] == {
        "required": True,
        "computed": False,
        "genuine_multiplicity": True,
        "status": "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2",
    }
    assert a4_payload["derived_pivotal"]["validity_proposition"]["payload"][
        "classification"] == {"pivotal": True, "spherical": True}

    incomplete = copy.deepcopy(semion_document)
    incomplete["entries"].pop()
    rejects(
        lambda: B.decode_balanced_blob(_raw(incomplete)),
        "one simple-object twist coordinate was omitted")
    duplicate = copy.deepcopy(semion_document)
    duplicate["entries"].append(copy.deepcopy(duplicate["entries"][0]))
    rejects(
        lambda: B.decode_balanced_blob(_raw(duplicate)),
        "one simple-object twist coordinate was repeated")
    outside = copy.deepcopy(semion_document)
    outside["entries"][0]["label"] = "outside"
    rejects(
        lambda: B.decode_balanced_blob(_raw(outside)),
        "twist coordinate outside the R parent was accepted")
    producer_pivotal = copy.deepcopy(semion_document)
    producer_pivotal["induced_pivotal_coordinates"] = {}
    rejects(
        lambda: B.decode_balanced_blob(_raw(producer_pivotal)),
        "producer-supplied induced pivotal coordinates were accepted")
    reducible_root = copy.deepcopy(semion_document)
    reducible_root["entries"][0]["value"] = {
        "coeffs": [-1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }
    rejects(
        lambda: B.decode_balanced_blob(_raw(reducible_root)),
        "reducible polynomial was accepted as an exact twist value")
    rejects(
        lambda: B.decode_balanced_blob(b'{\n  "schema": "x"\n}'),
        "noncanonical physical JSON bytes were accepted")
    rejects(
        lambda: B.decode_balanced_blob(
            b'{"schema":"atlas-balanced-coordinate-blob@v1-candidate",'
            b'"schema":"atlas-balanced-coordinate-blob@v1-candidate"}'),
        "duplicate JSON key was accepted")

    rejects(
        lambda: B.build_validity_proposition(
            semion["logical_presentation"], z3_r_proposition),
        "balanced validity used a different R proposition")
    tampered_logical = copy.deepcopy(semion["logical_presentation"])
    tampered_logical["payload"]["coordinates"][1]["value"] = negative_i
    rejects(
        lambda: B.validate_logical_presentation_identity(tampered_logical),
        "logical balanced payload changed without remint")
    tampered_payload = copy.deepcopy(semion_proposition["payload"])
    tampered_payload["classification"]["ribbon"] = False
    reminted_tamper = CI.mint_identity(
        semion_proposition["domain"], semion_proposition["namespace"],
        tampered_payload)
    rejects(
        lambda: B.validate_validity_proposition(reminted_tamper),
        "self-consistent hash bypassed exact balanced proposition replay")

    print(
        "atlas_balanced_primary_artifact_test: complete dense twist "
        "presentation, exact R-parent and Drinfeld-derived pivotal binding, "
        "semion sign, retained balanced non-ribbon Z3 child, genuine-"
        "multiplicity Rep(A4), authority separation, and adversarial controls "
        "pass")


if __name__ == "__main__":
    main()
