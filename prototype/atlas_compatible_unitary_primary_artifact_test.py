"""Adversarial controls for the scalar compatible-unitarity child slice.

Runtime measurements are diagnostics only.  No elapsed-time or memory budget
changes a mathematical outcome or admits an artifact.
"""

import copy
from fractions import Fraction
import subprocess
import time

import jsonschema

import atlas_balanced_primary_artifact as BALANCED
import atlas_balanced_primary_artifact_test as BALANCED_TEST
import atlas_balanced_scalar_subject as BALANCED_SUBJECT
import atlas_compatible_unitary_primary_artifact as UNITARY
import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as F_TEST
import atlas_r_primary_artifact as R
import atlas_r_primary_artifact_test as R_TEST
import atlas_subject_artifact_registry_v11 as CONTRACT
import atlas_validator_component_registry_v11 as COMPONENTS
import canonical_identity as CI
import identity_domain_registry_artifact_v7 as IDENTITIES
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError(
        "invalid compatible-unitarity behavior accepted: " + label)


def _same(left, right):
    return (
        left["id"] == right["id"] and
        CI.compare_identity_for_write(left, right))


def _timed(label, action):
    started = time.perf_counter()
    result = action()
    print("%s_seconds=%.2f" % (label, time.perf_counter() - started))
    return result


def _balanced_proposition(r_parent, r_proposition, theta):
    _document, _raw, decoding = BALANCED_TEST._balanced(r_parent, theta)
    proposition = BALANCED.build_validity_proposition(
        decoding["logical_presentation"], r_proposition)
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return proposition


def _metric_decoding(balanced_proposition, ribbon_subject, values):
    balanced = balanced_proposition["payload"]["logical_presentation"]
    document = UNITARY.blob_document_from_metric(
        balanced, ribbon_subject, values)
    raw = CI.canonical_bytes(document)
    decoding = UNITARY.decode_compatible_unitary_blob(raw)
    UNITARY.validate_decoding(raw, decoding)
    return document, raw, decoding


def _unit_metric(balanced_proposition):
    balanced = balanced_proposition["payload"]["logical_presentation"]
    return {
        key: F_TEST._rat(1)
        for key in UNITARY._metric_universe(balanced)
    }


def _rep_z2_parent():
    return BALANCED_TEST._pointed_r(
        2,
        lambda _a, _b, _c: F_TEST._rat(1),
        lambda _a, _b: F_TEST._rat(1))


def _nonunit_gauged_z3_parent():
    """Return the exact image of pointed Z3 under a non-unitary gauge."""
    def gauge(a, b, c):
        if 0 in (a, b):
            return Fraction(1)
        if {a, b} == {1, 2} and c == 0:
            return Fraction(2)
        return Fraction(1)

    def gauged_f(a, b, c):
        e = (a + b) % 3
        f = (b + c) % 3
        d = (a + b + c) % 3
        value = (
            gauge(a, b, e) * gauge(e, c, d) /
            (gauge(b, c, f) * gauge(a, f, d)))
        return R_TEST._rat(value)

    # This gauge is symmetric in its first two labels, so R is unchanged.
    parent, proposition = BALANCED_TEST._pointed_r(
        3, gauged_f, lambda a, b: F_TEST._zeta3(a * b))
    return parent, proposition, gauge


def _a4_balanced_logical_presentation():
    spec = F_TEST._a4_exact_spec()
    n_parent, _n_proposition = F_TEST._n_from_spec(spec)
    f_document = F.blob_document_from_spec_v3(spec, n_parent)
    f_decoding = F.decode_f_blob(CI.canonical_bytes(f_document))
    r_document = R.blob_document_from_spec_v3(
        spec, f_decoding["logical_presentation"])
    r_decoding = R.decode_r_blob(CI.canonical_bytes(r_document))
    labels = r_decoding["logical_presentation"]["payload"]["basis_labels"]
    balanced_document = BALANCED.blob_document_from_coordinates(
        r_decoding["logical_presentation"],
        {label: F_TEST._rat(1) for label in labels})
    return BALANCED.decode_balanced_blob(
        CI.canonical_bytes(balanced_document))["logical_presentation"]


def main():
    started = time.perf_counter()

    identities, _identity_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert IDENTITIES.registry_semantic_sha256() == (
        IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert identities["activation"] == "proposal-only"
    assert identities["product_authority"] is False
    assert len(identities["additional_entries"]) == 2
    rejects(
        lambda: IDENTITIES.load_registry(require_released=True),
        "candidate identity registry was treated as released")
    changed_identities = copy.deepcopy(identities)
    changed_identities["additional_entries"][0]["namespace"] = "WA"
    rejects(
        lambda: IDENTITIES.validate_registry(changed_identities),
        "compatible-unitarity identity semantics were mutable")

    contract, _contract_raw = CONTRACT.load_registry(
        expected_semantic_sha256=CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert CONTRACT.registry_semantic_sha256() == (
        CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert contract["activation"] == "proposal-only"
    assert contract["product_authority"] is False
    binding = contract["replacement_bindings"][0]
    assert binding["id"] == UNITARY.ARTIFACT_PROFILE
    scalar = binding["scalar_witness_profile"]
    assert scalar["metric_existence_search"] == (
        "not-computed-by-supplied-witness-validator")
    assert scalar["metric_orbit_quotient"] == (
        "not-required-for-category-subject-identity")
    assert binding["subject_remint_required"] is False
    rejects(
        lambda: CONTRACT.load_registry(require_released=True),
        "candidate artifact contract was treated as released")
    changed_contract = copy.deepcopy(contract)
    changed_contract["replacement_bindings"][0][
        "scalar_witness_profile"]["negative_semantics"] = "sampled"
    rejects(
        lambda: CONTRACT.validate_registry(changed_contract),
        "compatible-unitarity artifact semantics were mutable")

    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.registry_semantic_sha256() == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert component_registry["product_authority"] is False
    assert component_registry["partially_implemented_roles"] == [
        "artifact_parser", "primary_artifact_validator",
        "proposition_validator", "subject_and_parent_validator",
    ]
    role_scopes = (
        ("artifact_parser", "compatible_unitary_metric_scalar"),
        ("primary_artifact_validator", "compatible_unitary_metric_scalar"),
        ("proposition_validator",
         "compatible_unitary_ribbon_category_scalar"),
        ("subject_and_parent_validator",
         "compatible_unitary_ribbon_category_scalar"),
    )
    components = {
        role: COMPONENTS.resolve_component(
            role, scope=scope, registry=component_registry)
        for role, scope in role_scopes
    }
    bindings = [
        COMPONENTS.component_binding(
            role, scope=scope, registry=component_registry)
        for role, scope in role_scopes]
    assert len({identity["id"] for identity in bindings}) == 4
    for identity, (role, scope) in zip(bindings, role_scopes):
        COMPONENTS.validate_component_binding(
            identity, role, scope=scope, registry=component_registry)
    rejects(
        lambda: COMPONENTS.resolve_component(
            "additional_artifact_relation_validator",
            scope="compatible_unitary_ribbon_category_scalar",
            registry=component_registry),
        "proposition component was misregistered as a runtime relation role")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "artifact_parser", scope="compatible_unitary_metric",
            registry=component_registry),
        "scalar component accepted a broader unregistered scope")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "candidate compatible-unitarity components were treated as released")
    changed_components = copy.deepcopy(component_registry)
    changed_components["supplemental_components"][0][
        "semantic_contract"] = "sampled"
    rejects(
        lambda: COMPONENTS.validate_registry(changed_components),
        "compatible-unitarity component semantics were mutable")

    r_parent, r_proposition = _rep_z2_parent()
    positive_balanced = _timed(
        "rep_z2_positive_balanced",
        lambda: _balanced_proposition(
            r_parent, r_proposition,
            {"g0": F_TEST._rat(1), "g1": F_TEST._rat(1)}))
    positive_resolution = _timed(
        "rep_z2_positive_subject",
        lambda: BALANCED_SUBJECT.resolve_scalar_subject(positive_balanced))
    positive_ribbon = positive_resolution["ribbon_subject"]
    assert positive_ribbon is not None
    malformed_ribbon_payload = copy.deepcopy(positive_ribbon["payload"])
    malformed_ribbon_payload["balanced_child"] = copy.deepcopy(
        malformed_ribbon_payload["induced_spherical_child"])
    malformed_ribbon = UNITARY._mint(
        UNITARY._RIBBON_PROFILE, malformed_ribbon_payload)
    rejects(
        lambda: UNITARY.blob_document_from_metric(
            positive_balanced["payload"]["logical_presentation"],
            malformed_ribbon, _unit_metric(positive_balanced)),
        "ribbon wrapper carried a wrong-profile balanced-child reference")

    balanced_child = positive_ribbon["payload"]["balanced_child"][
        "canonical_identity"]
    malformed_balanced_payload = copy.deepcopy(balanced_child["payload"])
    malformed_balanced_payload["kind"] = "pivotal"
    malformed_balanced = UNITARY._mint(
        UNITARY._BALANCED_CHILD_PROFILE, malformed_balanced_payload)
    malformed_ribbon_payload = copy.deepcopy(positive_ribbon["payload"])
    malformed_ribbon_payload["balanced_child"] = (
        K2.canonical_identity_reference(malformed_balanced))
    malformed_ribbon = UNITARY._mint(
        UNITARY._RIBBON_PROFILE, malformed_ribbon_payload)
    rejects(
        lambda: UNITARY.blob_document_from_metric(
            positive_balanced["payload"]["logical_presentation"],
            malformed_ribbon, _unit_metric(positive_balanced)),
        "same-profile balanced child carried a malformed payload")

    spherical = positive_ribbon["payload"]["induced_spherical_child"][
        "canonical_identity"]
    pivotal = spherical["payload"]["pivotal_child"]["canonical_identity"]
    malformed_pivotal_payload = copy.deepcopy(pivotal["payload"])
    malformed_pivotal_payload["kind"] = "balanced"
    malformed_pivotal = UNITARY._mint(
        UNITARY._PIVOTAL_CHILD_PROFILE, malformed_pivotal_payload)
    malformed_spherical = UNITARY._mint(
        UNITARY._SPHERICAL_PROFILE, {
            "schema": UNITARY.BALANCED_SUBJECT.SPHERICAL_KEY_SCHEMA,
            "pivotal_child": K2.canonical_identity_reference(
                malformed_pivotal),
        })
    malformed_ribbon_payload = copy.deepcopy(positive_ribbon["payload"])
    malformed_ribbon_payload["induced_spherical_child"] = (
        K2.canonical_identity_reference(malformed_spherical))
    malformed_ribbon = UNITARY._mint(
        UNITARY._RIBBON_PROFILE, malformed_ribbon_payload)
    rejects(
        lambda: UNITARY.blob_document_from_metric(
            positive_balanced["payload"]["logical_presentation"],
            malformed_ribbon, _unit_metric(positive_balanced)),
        "same-profile pivotal child carried a malformed payload")
    positive_metric = _unit_metric(positive_balanced)
    positive_document, positive_raw, positive_decoding = _metric_decoding(
        positive_balanced, positive_ribbon, positive_metric)
    assert components["artifact_parser"](positive_raw) == positive_decoding
    components["primary_artifact_validator"](
        positive_raw, positive_decoding)
    assert positive_decoding["profile_validity_established"] is False
    assert positive_decoding["parent_unitarizability_established"] is False
    assert positive_decoding[
        "child_compatible_unitarity_established"] is False
    assert positive_decoding["metric_existence_search_computed"] is False
    assert positive_decoding["metric_orbit_quotient_computed"] is False
    assert positive_decoding["released_authority"] is False
    assert positive_decoding["product_authority"] is False

    rejects(
        lambda: UNITARY.decode_compatible_unitary_blob(positive_raw + b"\n"),
        "noncanonical physical bytes")
    missing = copy.deepcopy(positive_document)
    missing["entries"].pop()
    rejects(
        lambda: UNITARY.decode_compatible_unitary_blob(
            CI.canonical_bytes(missing)),
        "missing Gram coordinate")
    repeated = copy.deepcopy(positive_document)
    repeated["entries"][-1] = copy.deepcopy(repeated["entries"][0])
    rejects(
        lambda: UNITARY.decode_compatible_unitary_blob(
            CI.canonical_bytes(repeated)),
        "repeated Gram coordinate")
    extra = copy.deepcopy(positive_document)
    extra["entries"].append({
        "a": "g0", "b": "g0", "c": "g1",
        "value": F_TEST._rat(1),
    })
    rejects(
        lambda: UNITARY.decode_compatible_unitary_blob(
            CI.canonical_bytes(extra)),
        "extra unsupported Gram coordinate")
    reordered = copy.deepcopy(positive_document)
    reordered["entries"].reverse()
    rejects(
        lambda: UNITARY.decode_compatible_unitary_blob(
            CI.canonical_bytes(reordered)),
        "noncanonical Gram coordinate order")

    positive_proposition = _timed(
        "rep_z2_positive_compatible_unitary",
        lambda: UNITARY.build_validity_proposition(
            positive_decoding["logical_witness"], positive_balanced))
    positive_payload = positive_proposition["payload"]
    assert positive_payload["outcome"] == "PROVED_VALID"
    assert positive_payload["classification"] == {
        "parent_unitarizability": "PROVED",
        "child_compatible_unitarity": "PROVED",
        "unitary_ribbon_compatibility": True,
    }
    assert _same(positive_payload["semantic_subject"], positive_ribbon)
    assert positive_payload["metric_existence_search_computed"] is False
    assert positive_payload["metric_orbit_quotient_computed"] is False
    assert positive_payload["global_refinement_enumeration_computed"] is False
    assert positive_payload["independent_mathematical_replay"] is False
    assert positive_payload["released_authority"] is False
    assert positive_payload["product_authority"] is False
    resolved_positive = _timed(
        "rep_z2_positive_proposition_validation",
        lambda: components["subject_and_parent_validator"](
            positive_proposition))
    assert _same(resolved_positive, positive_ribbon)

    negative_balanced = _timed(
        "rep_z2_negative_balanced",
        lambda: _balanced_proposition(
            r_parent, r_proposition,
            {"g0": F_TEST._rat(1), "g1": F_TEST._rat(-1)}))
    negative_resolution = _timed(
        "rep_z2_negative_subject",
        lambda: BALANCED_SUBJECT.resolve_scalar_subject(negative_balanced))
    negative_ribbon = negative_resolution["ribbon_subject"]
    assert negative_ribbon is not None
    assert not _same(negative_ribbon, positive_ribbon)
    _negative_document, _negative_raw, negative_decoding = _metric_decoding(
        negative_balanced, negative_ribbon,
        _unit_metric(negative_balanced))
    negative_proposition = _timed(
        "rep_z2_negative_compatible_unitary",
        lambda: UNITARY.build_validity_proposition(
            negative_decoding["logical_witness"], negative_balanced))
    negative_payload = negative_proposition["payload"]
    assert negative_payload["outcome"] == "PROVED_INVALID"
    assert negative_payload["classification"] == {
        "parent_unitarizability": "PROVED",
        "child_compatible_unitarity": "DISPROVED",
        "unitary_ribbon_compatibility": False,
    }
    obstruction = negative_payload["exact_local_replay"][
        "unitary_ribbon_child"]["evidence"]
    assert obstruction["obstruction"] == (
        "exact_nonpositive_ribbon_quantum_dimension")
    assert obstruction["nonpositive_dimension_labels"] == ["g1"]
    assert _same(negative_payload["semantic_subject"], negative_ribbon)

    rejects(
        lambda: UNITARY.build_validity_proposition(
            positive_decoding["logical_witness"], negative_balanced),
        "metric witness changed its exact balanced parent")

    wrong_child_document = copy.deepcopy(positive_document)
    wrong_child_document["ribbon_subject"] = copy.deepcopy(negative_ribbon)
    wrong_child = UNITARY.decode_compatible_unitary_blob(
        CI.canonical_bytes(wrong_child_document))
    rejects(
        lambda: UNITARY.build_validity_proposition(
            wrong_child["logical_witness"], positive_balanced),
        "metric witness changed the exact ribbon endpoint")

    bad_metric = copy.deepcopy(positive_metric)
    bad_metric[("g0", "g1", "g1")] = R_TEST._rat(Fraction(1, 5))
    _bad_document, _bad_raw, bad_decoding = _metric_decoding(
        positive_balanced, positive_ribbon, bad_metric)
    bad_proposition = _timed(
        "rep_z2_rejected_metric",
        lambda: UNITARY.build_validity_proposition(
            bad_decoding["logical_witness"], positive_balanced))
    bad_payload = bad_proposition["payload"]
    assert bad_payload["outcome"] == "UNRESOLVED"
    assert bad_payload["classification"] == {
        "parent_unitarizability": "UNRESOLVED",
        "child_compatible_unitarity": "UNRESOLVED",
        "unitary_ribbon_compatibility": False,
    }
    bad_evidence = bad_payload["exact_local_replay"][
        "unitary_ribbon_child"]["evidence"]
    assert bad_evidence["negative_scope"] == (
        "rejected_candidate_metric_only")
    assert _same(bad_payload["semantic_subject"], positive_ribbon)
    assert bad_decoding["logical_witness"]["id"] != (
        positive_decoding["logical_witness"]["id"])

    gauged_parent, gauged_parent_proposition, gauge = (
        _nonunit_gauged_z3_parent())
    canonical_theta = {
        "g0": F_TEST._rat(1),
        "g1": F_TEST._zeta3(1),
        "g2": F_TEST._zeta3(1),
    }
    gauged_balanced = _timed(
        "gauged_z3_balanced",
        lambda: _balanced_proposition(
            gauged_parent, gauged_parent_proposition, canonical_theta))
    gauged_resolution = _timed(
        "gauged_z3_subject",
        lambda: BALANCED_SUBJECT.resolve_scalar_subject(gauged_balanced))
    gauged_metric = {}
    for key in UNITARY._metric_universe(
            gauged_balanced["payload"]["logical_presentation"]):
        a, b, c = (int(label[1:]) for label in key)
        gauged_metric[key] = R_TEST._rat(
            Fraction(1, 1) / gauge(a, b, c) ** 2)
    _gauged_document, _gauged_raw, gauged_decoding = _metric_decoding(
        gauged_balanced, gauged_resolution["ribbon_subject"], gauged_metric)
    gauged_proposition = _timed(
        "gauged_z3_compatible_unitary",
        lambda: UNITARY.build_validity_proposition(
            gauged_decoding["logical_witness"], gauged_balanced))
    assert gauged_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert gauged_proposition["payload"]["classification"][
        "unitary_ribbon_compatibility"] is True
    assert any(value != F_TEST._rat(1) for value in gauged_metric.values())

    nonribbon_parent, nonribbon_parent_proposition = (
        BALANCED_TEST._pointed_r(
            3,
            lambda _a, _b, _c: F_TEST._rat(1),
            lambda a, b: F_TEST._zeta3(a * b)))
    nonribbon_balanced = _timed(
        "z3_nonribbon_balanced",
        lambda: _balanced_proposition(
            nonribbon_parent, nonribbon_parent_proposition, {
                "g0": F_TEST._rat(1),
                "g1": F_TEST._zeta3(2),
                "g2": F_TEST._rat(1),
            }))
    assert nonribbon_balanced["payload"]["classification"] == {
        "balanced": True, "ribbon": False}
    nonribbon_document = UNITARY.blob_document_from_metric(
        nonribbon_balanced["payload"]["logical_presentation"],
        positive_ribbon, _unit_metric(nonribbon_balanced))
    nonribbon_decoding = UNITARY.decode_compatible_unitary_blob(
        CI.canonical_bytes(nonribbon_document))
    rejects(
        lambda: UNITARY.build_validity_proposition(
            nonribbon_decoding["logical_witness"], nonribbon_balanced),
        "balanced non-ribbon child entered the ribbon profile")

    a4_balanced = _a4_balanced_logical_presentation()
    rejects(
        lambda: UNITARY.blob_document_from_metric(
            a4_balanced, positive_ribbon, {}),
        "genuine multiplicity was projected to scalar metric data")

    changed_proposition = copy.deepcopy(positive_proposition)
    changed_proposition["payload"]["outcome"] = "UNRESOLVED"
    rejects(
        lambda: UNITARY.validate_validity_proposition(changed_proposition),
        "proposition body changed without reminting its identity")
    promoted_payload = copy.deepcopy(positive_proposition["payload"])
    promoted_payload["global_refinement_enumeration_computed"] = True
    promoted = UNITARY._mint(UNITARY._PROPOSITION_PROFILE, promoted_payload)
    rejects(
        lambda: UNITARY.validate_validity_proposition(promoted),
        "reminted local receipt promoted a global completeness claim")

    print(
        "atlas_compatible_unitary_primary_artifact_test: exact positive, "
        "theorem-negative, candidate-unresolved, non-unitary gauge, "
        "non-ribbon, and multiplicity boundaries passed; total_seconds=%.2f"
        % (time.perf_counter() - started))


if __name__ == "__main__":
    main()
