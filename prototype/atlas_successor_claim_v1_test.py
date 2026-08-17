"""Structural and adversarial controls for successor N/F/R claims.

The synthetic support envelopes below exercise only the claim projection.
The separate native A1 vertical supplies scientific support replay before
claim admission.
"""

import copy

import jsonschema

import atlas_runtime_contract_current_candidate as RUNTIME
import atlas_successor_claim_v1 as CLAIMS
import atlas_support_record_v1 as SUPPORT_V1
import atlas_support_record_v2 as SUPPORT_V2
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid successor claim accepted: " + label)


def _one_runtime_validation(action, label):
    """Count the real validator without replacing its scientific work."""
    original = RUNTIME.validate_runtime_contract_identity
    calls = {"count": 0}

    def counted(*args, **kwargs):
        calls["count"] += 1
        return original(*args, **kwargs)

    RUNTIME.validate_runtime_contract_identity = counted
    try:
        result = action()
    finally:
        RUNTIME.validate_runtime_contract_identity = original
    if calls["count"] != 1:
        raise AssertionError(
            label + " repeated static RuntimeContract validation")
    return result


def _identity(namespace, label, payload=None):
    return CI.mint_identity(
        "autotqft.test.successor-claim.%s@v1" % label,
        namespace, payload if payload is not None else {"label": label})


def _reference(identity):
    return {
        "schema": "canonical-identity-reference@v1",
        "id": identity["id"],
        "canonical_identity": identity,
    }


def _mint_support(profile, payload):
    entry = SUPPORT_V1._profile(profile)
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _mint_support_v2(payload):
    entry = SUPPORT_V2._profile_entry()
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _document(identity, schema):
    return {
        "schema": schema,
        "support_record_id": identity["id"],
        "canonical_identity": identity,
    }


def _component_rows(scopes, prefix):
    return [
        {
            "role": role,
            "scope": scope,
            "component": _reference(_identity(
                "VC", "%s-component-%d" % (prefix, index))),
        }
        for index, (role, scope) in enumerate(scopes)
    ]


def _remint_claim(document, change):
    old = document["canonical_identity"]
    payload = copy.deepcopy(old["payload"])
    change(payload)
    identity = CI.mint_identity(old["domain"], old["namespace"], payload)
    return {
        "schema": CLAIMS.DOCUMENT_SCHEMA,
        "claim_id": identity["id"],
        "canonical_identity": identity,
    }


def _remint_support(document, change):
    old = document["canonical_identity"]
    payload = copy.deepcopy(old["payload"])
    change(payload)
    identity = CI.mint_identity(old["domain"], old["namespace"], payload)
    return _document(identity, SUPPORT_V2.DOCUMENT_SCHEMA)


def main():
    runtime_document, _raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    runtime = RUNTIME.runtime_contract_identity(runtime_document)
    runtime_ref = _reference(runtime)

    based_ring = _identity("BR", "based-ring")
    fusion = _identity("SP", "fusion")
    braided = _identity("SP", "braided")
    n_artifact = _identity("NP", "n-artifact")
    f_artifact = _identity("FP", "f-artifact")
    r_artifact = _identity("RP", "r-artifact")
    n_validity = _identity("VP", "n-validity")
    canonical = _identity("CP", "n-canonical")
    f_validity = _identity("VP", "f-validity")
    r_validity = _identity("VP", "r-validity")
    evidence_package = _identity("EP", "evidence-package")
    e3_result = _identity("ER", "e3-result")
    equivalence_context = _identity("EC", "equivalence-context")

    n_support_identity = _mint_support(
        SUPPORT_V1._SUBJECT_PROFILE, {
            "schema": SUPPORT_V1.SUBJECT_BODY_SCHEMA,
            "runtime_contract": runtime_ref,
            "support_profile": SUPPORT_V1.SUBJECT_SUPPORT_PROFILE,
            "subject_kind": "based_ring",
            "subject": _reference(based_ring),
            "primary_artifacts": [{
                "role": "subject_coordinates",
                "artifact_profile": "n_coordinates",
                "artifact": _reference(n_artifact),
            }],
            "propositions": [
                {"role": "based_ring_canonical_identity",
                 "proposition": _reference(canonical)},
                {"role": "n_based_ring_validity_v2",
                 "proposition": _reference(n_validity)},
            ],
            "evidence_package": _reference(evidence_package),
            "evidence_replay_results": [_reference(e3_result)],
            "component_bindings": _component_rows(
                SUPPORT_V1._SUBJECT_COMPONENT_SCOPES, "n"),
            "support_dependencies": [],
            "outcome": "PROVED_RESOLVED",
            "equivalence_context_consumed": False,
            "complete_support_accounting": True,
            "released_authority": False,
            "product_authority": False,
        })
    n_support = _document(
        n_support_identity, SUPPORT_V1.SUBJECT_DOCUMENT_SCHEMA)

    relation_identity = _mint_support(
        SUPPORT_V1._RELATION_PROFILE, {
            "schema": SUPPORT_V1.RELATION_BODY_SCHEMA,
            "runtime_contract": runtime_ref,
            "relation_profile": SUPPORT_V1.RELATION_SUPPORT_PROFILE,
            "artifact_class": "equivalence_context",
            "artifact": _reference(equivalence_context),
            "subject_kind": "based_ring",
            "subject": _reference(based_ring),
            "primary_artifact": _reference(n_artifact),
            "propositions": [{
                "role": "based_ring_canonical_identity",
                "proposition": _reference(canonical),
            }],
            "evidence_package": _reference(evidence_package),
            "evidence_replay_results": [_reference(e3_result)],
            "component_bindings": _component_rows(
                SUPPORT_V1._RELATION_COMPONENT_SCOPES, "relation"),
            "support_dependencies": [_reference(n_support_identity)],
            "endpoints": {
                "logical_presentation": _reference(n_artifact),
                "based_ring_subject": _reference(based_ring),
            },
            "allowed_consumer_scopes": [
                SUPPORT_V1.RELATION_CONSUMER_SCOPE],
            "outcome": "PROVED_RELATED",
            "required_for_n_subject": False,
            "context_is_category_identity": False,
            "complete_support_accounting": True,
            "released_authority": False,
            "product_authority": False,
        })

    f_support_identity = _mint_support_v2({
        "schema": SUPPORT_V2.BODY_SCHEMA,
        "runtime_contract": runtime_ref,
        "support_profile": SUPPORT_V2.F_SUPPORT_PROFILE,
        "resolution_level": "F",
        "subject_kind": "fusion_parent",
        "subject": _reference(fusion),
        "semantic_parent_kind": "based_ring",
        "semantic_parent": _reference(based_ring),
        "primary_artifact": {
            "role": "subject_coordinates",
            "artifact_profile": "f_coordinates",
            "artifact": _reference(f_artifact),
        },
        "validity_proposition": {
            "role": "fusion_category_validity",
            "proposition": _reference(f_validity),
        },
        "direct_validation_result": _reference(
            _identity("XR", "f-direct-result")),
        "component_binding": {
            "role": "subject_and_parent_validator",
            "scope": "fusion_category_scalar_with_based_ring_context",
            "component": _reference(_identity("VC", "f-component")),
        },
        "support_dependencies": [
            _reference(n_support_identity), _reference(relation_identity)],
        "outcome": "PROVED_RESOLVED",
        "complete_primary_artifact": True,
        "complete_direct_validation_result": True,
        "context_consumed": True,
        "complete_support_accounting": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "released_authority": False,
        "product_authority": False,
    })
    f_support = _document(
        f_support_identity, SUPPORT_V2.DOCUMENT_SCHEMA)

    r_support_identity = _mint_support_v2({
        "schema": SUPPORT_V2.BODY_SCHEMA,
        "runtime_contract": runtime_ref,
        "support_profile": SUPPORT_V2.R_SUPPORT_PROFILE,
        "resolution_level": "R",
        "subject_kind": "braided_parent",
        "subject": _reference(braided),
        "semantic_parent_kind": "fusion_parent",
        "semantic_parent": _reference(fusion),
        "primary_artifact": {
            "role": "subject_coordinates",
            "artifact_profile": "r_coordinates",
            "artifact": _reference(r_artifact),
        },
        "validity_proposition": {
            "role": "braided_fusion_category_validity",
            "proposition": _reference(r_validity),
        },
        "direct_validation_result": _reference(
            _identity("XR", "r-direct-result")),
        "component_binding": {
            "role": "subject_and_parent_validator",
            "scope": (
                "braided_fusion_category_scalar_with_based_ring_context"),
            "component": _reference(_identity("VC", "r-component")),
        },
        "support_dependencies": [
            _reference(f_support_identity), _reference(relation_identity)],
        "outcome": "PROVED_RESOLVED",
        "complete_primary_artifact": True,
        "complete_direct_validation_result": True,
        "context_consumed": True,
        "complete_support_accounting": True,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "released_authority": False,
        "product_authority": False,
    })
    r_support = _document(
        r_support_identity, SUPPORT_V2.DOCUMENT_SCHEMA)

    n_projection = CLAIMS._v1_subject_projection(n_support)
    relation_projection = CLAIMS._v1_relation_projection(
        relation_identity, n_projection)
    assert relation_projection["record"]["id"] == relation_identity["id"]

    different_based_ring = _identity("BR", "different-based-ring")
    bad_relation_payload = copy.deepcopy(relation_identity["payload"])
    bad_relation_payload["subject"] = _reference(different_based_ring)
    bad_relation_payload["endpoints"]["based_ring_subject"] = _reference(
        different_based_ring)
    bad_relation = _mint_support(
        SUPPORT_V1._RELATION_PROFILE, bad_relation_payload)
    rejects(
        lambda: CLAIMS._v1_relation_projection(
            bad_relation, n_projection),
        "schema-valid relation substituted another based-ring subject")

    alternate_relation_payload = copy.deepcopy(relation_identity["payload"])
    alternate_relation_payload["artifact"] = _reference(
        _identity("EC", "alternate-equivalence-context"))
    alternate_relation = _mint_support(
        SUPPORT_V1._RELATION_PROFILE, alternate_relation_payload)
    r_with_substituted_relation = _remint_support(
        r_support,
        lambda body: body["support_dependencies"].__setitem__(
            1, _reference(alternate_relation)))
    rejects(
        lambda: CLAIMS._fr_projection(
            "R", r_with_substituted_relation),
        "R support substituted the F-bound equivalence context relation")

    n_claim = CLAIMS.build_n_claim(runtime, n_support)
    f_claim = CLAIMS.build_f_claim(runtime, f_support, n_claim)
    r_claim = _one_runtime_validation(
        lambda: CLAIMS.build_r_claim(runtime, r_support, f_claim),
        "R claim construction")
    for document in (n_claim, f_claim):
        CLAIMS.validate_claim_record(document)
        body = document["canonical_identity"]["payload"]
        assert body["released_authority"] is False
        assert body["product_authority"] is False
        assert body["assertion"]["claim_scope"] == CLAIMS._scope_boundary()
        key = body["assertion"]["claim_key"]["canonical_identity"]
        assert "runtime_contract" not in key["payload"]
    _one_runtime_validation(
        lambda: CLAIMS.validate_claim_record(r_claim),
        "R claim validation")
    r_body = r_claim["canonical_identity"]["payload"]
    assert r_body["released_authority"] is False
    assert r_body["product_authority"] is False
    assert r_body["assertion"]["claim_scope"] == CLAIMS._scope_boundary()
    assert "runtime_contract" not in r_body["assertion"]["claim_key"][
        "canonical_identity"]["payload"]

    n_assertion = n_claim["canonical_identity"]["payload"]["assertion"]
    assert n_assertion["value"]["exact_value"]["id"] == based_ring["id"]
    assert n_assertion["required_claims"] == []
    assert len(n_assertion["support_dependencies"]) == 1

    f_assertion = f_claim["canonical_identity"]["payload"]["assertion"]
    assert f_assertion["value"]["exact_value"] is True
    assert f_assertion["required_claims"][0]["claim"]["id"] == (
        n_claim["claim_id"])
    assert {row["id"] for row in f_assertion["support_dependencies"]} == {
        n_support_identity["id"], relation_identity["id"],
        f_support_identity["id"],
    }

    r_assertion = r_claim["canonical_identity"]["payload"]["assertion"]
    assert r_assertion["required_claims"][0]["claim"]["id"] == (
        f_claim["claim_id"])
    assert {row["id"] for row in r_assertion["support_dependencies"]} == {
        n_support_identity["id"], relation_identity["id"],
        f_support_identity["id"], r_support_identity["id"],
    }
    assert [len(CLAIMS.record_dependencies(row)) for row in (
        n_claim, f_claim, r_claim)] == [1, 4, 5]

    rejects(
        lambda: CLAIMS.build_r_claim(runtime, r_support, n_claim),
        "N claim substituted for the required F claim")
    rejects(
        lambda: CLAIMS.build_f_claim(
            runtime,
            _remint_support(
                f_support,
                lambda body: body["primary_artifact"].__setitem__(
                    "artifact_profile", "f_coordinates_scalar")),
            n_claim),
        "scalar equivalence lane renamed the complete F artifact")
    rejects(
        lambda: CLAIMS.build_r_claim(
            runtime,
            _remint_support(
                r_support,
                lambda body: body.__setitem__(
                    "subject_kind", "braided_fusion_category_scalar")),
            f_claim),
        "scalar equivalence lane weakened the braided subject kind")
    rejects(
        lambda: CLAIMS.validate_claim_record(_remint_claim(
            f_claim, lambda body: body["assertion"]["claim_scope"].__setitem__(
                "solution_family_exhaustion_computed", True))),
        "one-orbit F claim widened to family exhaustion")
    rejects(
        lambda: CLAIMS.validate_claim_record(_remint_claim(
            r_claim,
            lambda body: body["assertion"]["support_dependencies"].pop())),
        "R claim lost an admitted support dependency")
    rejects(
        lambda: CLAIMS.validate_claim_record(_remint_claim(
            n_claim,
            lambda body: body["assertion"]["value"].__setitem__(
                "exact_value", _reference(fusion)))),
        "N claim value changed away from its resolved subject")

    print(
        "atlas_successor_claim_v1_test: disjoint N/F/R claims, exact parent "
        "claim chain, complete typed-support closure, runtime-independent "
        "scientific keys, one-validation outer transactions, scope-boundary "
        "mutations, and no-authority "
        "controls passed")


if __name__ == "__main__":
    main()
