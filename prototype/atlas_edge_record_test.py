"""Adversarial MC-5 edge-record controls over the MC-4 claim ledger."""

import copy
import json
import os

import jsonschema

import atlas_claim_record as CLAIMS
import atlas_edge_profile_registry as PROFILE_REGISTRY
import atlas_edge_record as EDGES
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY


def rejects(action, label):
    try:
        action()
    except (ValueError, CLAIMS.ProposalRecordConflict):
        return
    raise AssertionError("invalid scientific edge accepted: " + label)


def main():
    profile_registry, _raw = PROFILE_REGISTRY.load_registry(
        expected_semantic_sha256=
            PROFILE_REGISTRY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    identity_registry, _identity_raw = IDENTITY.load_registry(
        expected_semantic_sha256=
            IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    endpoint_profiles = {
        row["id"]: row for row in profile_registry["endpoint_profiles"]}

    endpoints = {}
    dependencies = {}
    subjects = {}
    claims = {}
    attempts = {}
    assessments = {}
    proof_artifacts = {}

    def endpoint_identity(profile_id, name):
        profile = PROFILE_REGISTRY.endpoint_profile(
            profile_registry, profile_id)
        identity = IDENTITY.mint_registered_identity(
            identity_registry, profile["identity_profile"], {
                "schema": "mc5-test-endpoint@v1",
                "endpoint_profile": profile_id,
                "name": name,
            }, expected_registry_semantic_sha256=
                IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
        endpoints[identity["id"]] = identity
        return identity

    construction = endpoint_identity(
        "construction_presentation", "A1-level-1-positive-q6j")
    braided_a = endpoint_identity("braided_parent", "semion-positive")
    braided_b = endpoint_identity("braided_parent", "semion-alternative")
    fusion_a = endpoint_identity("fusion_parent", "factor-a")
    fusion_b = endpoint_identity("fusion_parent", "factor-b")
    fusion_product = endpoint_identity("fusion_parent", "factor-product")
    captured_external = CI.mint_identity(
        "autotqft.test.external-capture@v1", "XC", {
            "schema": "captured-external-record@v1",
            "source": "external-control",
            "source_record_id": "row-1",
            "available_fields": ["rank", "modular_data"],
        })
    external_record = EDGES.external_source_record_identity(
        "external-control", captured_external)
    endpoints[external_record["id"]] = external_record

    def endpoint_validator(identity, *, endpoint_profile, subject_kind):
        if endpoint_profile == "external_source_record":
            if (
                    identity["payload"].get("source_local_only") is not True or
                    identity["payload"].get("product_origin_authority") is not
                        False):
                raise ValueError("external endpoint escaped source-local scope")
        elif identity["payload"].get("endpoint_profile") != endpoint_profile:
            raise ValueError("test endpoint profile mismatch")
        profile = endpoint_profiles[endpoint_profile]
        if profile["subject_kind"] != subject_kind:
            raise ValueError("test endpoint subject mismatch")
        return {
            "schema": EDGES.EDGE_ENDPOINT_VERDICT_SCHEMA,
            "endpoint_profile": endpoint_profile,
            "subject_kind": subject_kind,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    method = CI.mint_identity(
        "autotqft.test.edge-method@v1", "EM",
        {"schema": "mc5-test-method@v1", "method": "exact-replay"})
    complete_nfr = CI.mint_identity(
        "autotqft.test.edge-support@v1", "ES",
        {
            "schema": "mc5-test-complete-category-artifact@v1",
            "layers": ["N", "F", "R"],
            "shortcut_inputs_used": False,
        })
    second_nfr = CI.mint_identity(
        "autotqft.test.edge-support@v1", "ES",
        {
            "schema": "mc5-test-complete-category-artifact@v1",
            "layers": ["N", "F", "R"],
            "independent_path": 2,
            "shortcut_inputs_used": False,
        })
    product_support = CI.mint_identity(
        "autotqft.test.edge-support@v1", "ES",
        {
            "schema": "mc5-test-complete-product-artifact@v1",
            "layers": ["N", "F"],
            "factor_embeddings_complete": True,
            "exact_equivalence_replayed": True,
        })
    external_support = CI.mint_identity(
        "autotqft.test.edge-support@v1", "ES", {
            "schema": "mc5-test-external-validation-artifact@v1",
            "authenticated_source_record": True,
            "complete_exact_category_reconstruction": True,
            "source_supplied_fields_preserved_exactly": True,
            "product_origin_minted": False,
        })
    for identity in (
            method, complete_nfr, second_nfr, product_support,
            external_support):
        dependencies[identity["id"]] = identity

    def edge_dependency_validator(identity, *, role):
        if role == "edge_method" and identity["id"] != method["id"]:
            raise ValueError("wrong edge method")
        if role == "edge_supporting_artifact" and (
                identity["domain"] != "autotqft.test.edge-support@v1"):
            raise ValueError("wrong edge support")
        return {
            "schema": EDGES.EDGE_DEPENDENCY_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    expected_controls = {
        "internal_category_construction@v1": {
            "complete_exact_layers": ["N", "F", "R"],
            "general_verifier_replayed": True,
            "identity_resolution_replayed": True,
            "shortcut_inputs_used": False,
        },
        "monoidal_deligne_product_equivalence@v1": {
            "complete_product_coordinates": True,
            "factor_embeddings_complete": True,
            "exact_equivalence_replayed": True,
        },
        "braided_reverse_operation@v1": {
            "complete_f_r_transformation": True,
            "general_verifier_replayed": True,
            "second_application_replayed": True,
        },
        "external_record_exact_category_mapping@v1": {
            "authenticated_source_record": True,
            "complete_exact_category_reconstruction": True,
            "general_verifier_replayed": True,
            "exact_equivalence_replayed": True,
            "product_origin_minted": False,
        },
        "external_record_invariant_agreement@v1": {
            "authenticated_source_record": True,
            "named_invariant_replayed": True,
            "comparison_conventions_replayed": True,
            "category_identity_claimed": False,
            "product_origin_minted": False,
        },
    }

    def witness_validator(
            identity, *, edge_profile, evidence_policy):
        body = identity["payload"]
        expected = expected_controls.get(edge_profile["id"])
        if expected is None or body["validation_controls"] != expected:
            raise ValueError("test witness omitted a profile obligation")
        supports = [
            row["canonical_identity"]["payload"]
            for row in body["supporting_artifacts"]]
        if edge_profile["id"] == "internal_category_construction@v1":
            if not any(
                    support.get("layers") == ["N", "F", "R"] and
                    support.get("shortcut_inputs_used") is False
                    for support in supports):
                raise ValueError("construction shortcut lacks complete N/F/R")
        if edge_profile["id"] == (
                "monoidal_deligne_product_equivalence@v1") and not any(
                    support.get("factor_embeddings_complete") is True and
                    support.get("exact_equivalence_replayed") is True
                    for support in supports):
                raise ValueError("product shortcut lacks exact equivalence")
        if edge_profile["authority_scope"] == "validation_annex_only" and not any(
                support.get("authenticated_source_record") is True and
                support.get("product_origin_minted") is False
                for support in supports):
            raise ValueError("external edge leaked into product authority")
        return {
            "schema": EDGES.EDGE_WITNESS_VERDICT_SCHEMA,
            "edge_profile": edge_profile["id"],
            "evidence_policy": evidence_policy,
            "outcome": "VALID",
            "validated_witness_identity": identity,
            "validated_edge_key": body["edge_key"],
            "validated_edge_result": body["edge_result"],
            "validated_method": body["method"],
            "validated_supporting_artifacts": body["supporting_artifacts"],
            "validation_controls": body["validation_controls"],
        }

    edge_context = EDGES.EdgeValidationContext(
        endpoint_resolver=endpoints,
        endpoint_validators={
            row["id"]: endpoint_validator
            for row in profile_registry["endpoint_profiles"]},
        dependency_resolver=dependencies,
        dependency_validators={
            method["domain"]: edge_dependency_validator,
            complete_nfr["domain"]: edge_dependency_validator,
        },
        witness_validators={
            profile_id: witness_validator for profile_id in expected_controls},
    )

    construction_key = EDGES.mint_edge_key(
        "internal_category_construction@v1",
        [EDGES.edge_endpoint(
            "construction_presentation", "construction_presentation",
            construction)],
        equivalence_profile="equivalence@v1-joint-fr-gauge@2",
        parameters=[{
            "schema": "a1-wzw-construction-parameter@v1", "level": 1}],
        conventions=[{
            "schema": "a1-wzw-q6j-convention@v1",
            "orientation": "positive"}],
        context=edge_context)
    subjects[construction_key["id"]] = construction_key
    construction_result = EDGES.edge_result(
        construction_key,
        [EDGES.edge_endpoint(
            "category_output", "braided_parent", braided_a)],
        assertion_payload={}, context=edge_context)
    construction_witness = EDGES.mint_edge_witness(
        construction_key, construction_result, method_identity=method,
        supporting_artifacts=[complete_nfr],
        validation_controls=expected_controls[
            "internal_category_construction@v1"],
        context=edge_context)
    dependencies[construction_witness["id"]] = construction_witness

    def claim_dependency_validator(identity, *, role):
        if role == "method" and identity["id"] != method["id"]:
            raise ValueError("claim uses a different method")
        if role == "primary_artifact" and (
                identity["domain"] != complete_nfr["domain"]):
            raise ValueError("attempt references a non-support artifact")
        return {
            "schema": CLAIMS.DEPENDENCY_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    def parse_exact(raw, *, artifact_profile):
        if artifact_profile != "complete-edge-proof-package@v1":
            raise ValueError("wrong edge proof package")
        return CI.loads_exact_json(raw.decode("utf-8"))

    def replay_exact(parsed):
        return parsed

    claim_context = CLAIMS.ValidationContext(
        subject_resolver=subjects,
        subject_validators={
            EDGES.EDGE_SUBJECT_KIND:
                EDGES.claim_subject_validator(edge_context)},
        dependency_resolver=dependencies,
        dependency_validators={
            method["domain"]: claim_dependency_validator,
            complete_nfr["domain"]: claim_dependency_validator,
        },
        artifact_loaders={
            "claim-bundle-relative-artifact@v1":
                lambda path: proof_artifacts[path]},
        artifact_parsers={"exact-json-parser@v1": parse_exact},
        evidence_replayers={"exact-edge-assertion-replay@v1": replay_exact},
        proposition_validators={
            (EDGES.EDGE_PROPOSITION_SECTION, EDGES.EDGE_PROPOSITION_ID):
                EDGES.claim_proposition_validator(edge_context)},
        assessment_validators={},
        primary_artifact_validators={
            EDGES.EDGE_ARTIFACT_PROFILE:
                EDGES.claim_primary_artifact_validator(edge_context)},
        claim_resolver=claims,
        attempt_resolver=attempts,
        assessment_resolver=assessments,
    )

    evidence_index = 0

    def assurance(assertion, outcome="PROVED_EXACT_VALUE"):
        nonlocal evidence_index
        evidence_index += 1
        path = "mc5/edge-proof-%04d.json" % evidence_index
        verdict = {
            "schema": CLAIMS.EVIDENCE_REPLAY_VERDICT_SCHEMA,
            "locator_profile": "claim-bundle-relative-artifact@v1",
            "artifact_profile": "complete-edge-proof-package@v1",
            "parser_profile": "exact-json-parser@v1",
            "replay_validator_profile": "exact-edge-assertion-replay@v1",
            "asserted_outcome": outcome,
            "replay_target": CLAIMS.evidence_replay_target(assertion),
        }
        raw = CI.canonical_bytes(verdict)
        proof_artifacts[path] = raw
        reference = CLAIMS.canonical_evidence_reference(
            path, raw,
            locator_profile="claim-bundle-relative-artifact@v1",
            artifact_profile="complete-edge-proof-package@v1",
            parser_profile="exact-json-parser@v1",
            replay_validator_profile="exact-edge-assertion-replay@v1",
            asserted_outcome=outcome)
        return CLAIMS.mint_assurance_bundle(
            assertion, [reference], context=claim_context)

    claim_key = EDGES.mint_edge_claim_key(
        construction_key, claim_context=claim_context,
        edge_context=edge_context)
    assertion = EDGES.prepare_edge_claim_assertion(
        claim_key, construction_result, method_identity=method,
        edge_witnesses=[construction_witness],
        claim_context=claim_context, edge_context=edge_context)
    construction_claim = CLAIMS.mint_claim_record(
        assertion, assurance(assertion), context=claim_context)
    claims[construction_claim["claim_id"]] = construction_claim[
        "canonical_identity"]
    projection = EDGES.project_edge_claim(
        construction_claim, claim_context=claim_context,
        edge_context=edge_context)
    assert projection["edge_record_id"] == construction_claim["claim_id"]
    assert projection["product_authority"] is False
    assert projection["edge_profile"]["id"] == (
        "internal_category_construction@v1")
    schema_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "schemas",
        "atlas_edge_records_v1_proposal.schema.json")
    shape = json.load(open(schema_path, encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(shape)
    for document in (construction_key, construction_witness, projection):
        jsonschema.validate(document, shape)

    # A second independent complete proof of the same exact result remains a
    # distinct compatible CL; it is not collapsed into the first bundle.
    second_witness = EDGES.mint_edge_witness(
        construction_key, construction_result, method_identity=method,
        supporting_artifacts=[second_nfr],
        validation_controls=expected_controls[
            "internal_category_construction@v1"],
        context=edge_context)
    dependencies[second_witness["id"]] = second_witness
    equal_assertion = EDGES.prepare_edge_claim_assertion(
        claim_key, construction_result, method_identity=method,
        edge_witnesses=[second_witness],
        claim_context=claim_context, edge_context=edge_context)
    equal_claim = CLAIMS.mint_claim_record(
        equal_assertion, assurance(equal_assertion), context=claim_context)
    claims[equal_claim["claim_id"]] = equal_claim["canonical_identity"]
    CLAIMS.validate_claim_set(
        [construction_claim, equal_claim], claim_context)
    assert construction_claim["claim_id"] != equal_claim["claim_id"]

    # The same logical construction key with a different exact category
    # output is a typed value conflict.  No source-priority rule chooses one.
    conflicting_result = EDGES.edge_result(
        construction_key,
        [EDGES.edge_endpoint(
            "category_output", "braided_parent", braided_b)],
        assertion_payload={}, context=edge_context)
    conflicting_witness = EDGES.mint_edge_witness(
        construction_key, conflicting_result, method_identity=method,
        supporting_artifacts=[complete_nfr],
        validation_controls=expected_controls[
            "internal_category_construction@v1"],
        context=edge_context)
    dependencies[conflicting_witness["id"]] = conflicting_witness
    conflicting_assertion = EDGES.prepare_edge_claim_assertion(
        claim_key, conflicting_result, method_identity=method,
        edge_witnesses=[conflicting_witness],
        claim_context=claim_context, edge_context=edge_context)
    conflicting_claim = CLAIMS.mint_claim_record(
        conflicting_assertion, assurance(conflicting_assertion),
        context=claim_context)
    claims[conflicting_claim["claim_id"]] = conflicting_claim[
        "canonical_identity"]
    rejects(
        lambda: CLAIMS.validate_claim_set(
            [construction_claim, conflicting_claim], claim_context),
        "unequal construction outputs were silently resolved")

    # A label/ring/modular-data shortcut cannot mint a positive construction
    # witness.  A failed candidate is an AT outcome, never a false edge.
    rejects(
        lambda: EDGES.mint_edge_witness(
            construction_key, construction_result, method_identity=method,
            supporting_artifacts=[complete_nfr],
            validation_controls={
                "family_label_match": True,
                "general_verifier_replayed": False,
            }, context=edge_context),
        "family-label shortcut became a construction edge")
    failed_assertion = CLAIMS.prepare_attempt_assertion(
        claim_key, "REJECTED_CANDIDATE_WITNESS", method_identity=method,
        primary_artifacts=[complete_nfr],
        operational_controls={"resource_budget_is_scientific_boundary": False},
        details={"reason": "incomplete exact category witness"},
        context=claim_context)
    failed_attempt = CLAIMS.mint_attempt_record(
        failed_assertion,
        assurance(failed_assertion, "REJECTED_CANDIDATE_WITNESS"),
        context=claim_context)
    attempts[failed_attempt["attempt_id"]] = failed_attempt[
        "canonical_identity"]
    assert "value" not in failed_assertion

    # Deligne factor order canonicalizes, while repeated identical factors
    # remain twice in the key and therefore are not deduplicated.
    factors_ab = [
        EDGES.edge_endpoint("factor", "fusion_parent", fusion_a),
        EDGES.edge_endpoint("factor", "fusion_parent", fusion_b),
    ]
    product_key_ab = EDGES.mint_edge_key(
        "monoidal_deligne_product_equivalence@v1", factors_ab,
        equivalence_profile="equivalence@v1", context=edge_context)
    product_key_ba = EDGES.mint_edge_key(
        "monoidal_deligne_product_equivalence@v1", list(reversed(factors_ab)),
        equivalence_profile="equivalence@v1", context=edge_context)
    assert CI.compare_identity_for_write(product_key_ab, product_key_ba)
    product_key_aa = EDGES.mint_edge_key(
        "monoidal_deligne_product_equivalence@v1", [
            EDGES.edge_endpoint("factor", "fusion_parent", fusion_a),
            EDGES.edge_endpoint("factor", "fusion_parent", fusion_a),
        ], equivalence_profile="equivalence@v1", context=edge_context)
    assert len(product_key_aa["payload"]["key_endpoints"]) == 2
    assert product_key_aa["id"] != product_key_ab["id"]
    product_result = EDGES.edge_result(
        product_key_ab,
        [EDGES.edge_endpoint("product", "fusion_parent", fusion_product)],
        assertion_payload={}, context=edge_context)
    EDGES.mint_edge_witness(
        product_key_ab, product_result, method_identity=method,
        supporting_artifacts=[product_support],
        validation_controls=expected_controls[
            "monoidal_deligne_product_equivalence@v1"],
        context=edge_context)

    # A reverse profile is directed, permits a proved self-reverse endpoint,
    # and requires the independently replayed second application.
    reverse_key = EDGES.mint_edge_key(
        "braided_reverse_operation@v1",
        [EDGES.edge_endpoint("input", "braided_parent", braided_a)],
        equivalence_profile="equivalence@v1-joint-fr-gauge@2",
        context=edge_context)
    reverse_result = EDGES.edge_result(
        reverse_key,
        [EDGES.edge_endpoint("output", "braided_parent", braided_a)],
        assertion_payload={}, context=edge_context)
    EDGES.mint_edge_witness(
        reverse_key, reverse_result, method_identity=method,
        supporting_artifacts=[complete_nfr],
        validation_controls=expected_controls[
            "braided_reverse_operation@v1"], context=edge_context)
    weakened_reverse = copy.deepcopy(expected_controls[
        "braided_reverse_operation@v1"])
    weakened_reverse["second_application_replayed"] = False
    rejects(
        lambda: EDGES.mint_edge_witness(
            reverse_key, reverse_result, method_identity=method,
            supporting_artifacts=[complete_nfr],
            validation_controls=weakened_reverse, context=edge_context),
        "reverse edge inferred involution from its name")

    # External exact mappings and invariant agreements remain in a validation
    # annex.  Only the former may assert exact category equivalence, and only
    # after complete reconstruction; neither can mint product provenance or
    # fill a field absent from the captured source record.
    mapping_key = EDGES.mint_edge_key(
        "external_record_exact_category_mapping@v1",
        [EDGES.edge_endpoint(
            "external_record", "external_source_record", external_record)],
        equivalence_profile="equivalence@v1-joint-fr-gauge@2",
        conventions=[{
            "schema": "external-record-convention@v1",
            "source_record_fields_are_immutable": True}],
        context=edge_context)
    subjects[mapping_key["id"]] = mapping_key
    mapping_result = EDGES.edge_result(
        mapping_key,
        [EDGES.edge_endpoint(
            "category_output", "braided_parent", braided_a)],
        assertion_payload={}, context=edge_context)
    mapping_witness = EDGES.mint_edge_witness(
        mapping_key, mapping_result, method_identity=method,
        supporting_artifacts=[external_support],
        validation_controls=expected_controls[
            "external_record_exact_category_mapping@v1"],
        context=edge_context)
    dependencies[mapping_witness["id"]] = mapping_witness
    mapping_claim_key = EDGES.mint_edge_claim_key(
        mapping_key, claim_context=claim_context, edge_context=edge_context)
    mapping_assertion = EDGES.prepare_edge_claim_assertion(
        mapping_claim_key, mapping_result, method_identity=method,
        edge_witnesses=[mapping_witness], claim_context=claim_context,
        edge_context=edge_context)
    mapping_claim = CLAIMS.mint_claim_record(
        mapping_assertion, assurance(mapping_assertion),
        context=claim_context)
    claims[mapping_claim["claim_id"]] = mapping_claim["canonical_identity"]
    mapping_projection = EDGES.project_edge_claim(
        mapping_claim, claim_context=claim_context,
        edge_context=edge_context)
    assert mapping_projection["edge_profile"]["authority_scope"] == (
        "validation_annex_only")
    assert mapping_projection["product_authority"] is False
    assert external_record["payload"]["product_origin_authority"] is False

    weakened_mapping = copy.deepcopy(expected_controls[
        "external_record_exact_category_mapping@v1"])
    weakened_mapping["complete_exact_category_reconstruction"] = False
    rejects(
        lambda: EDGES.mint_edge_witness(
            mapping_key, mapping_result, method_identity=method,
            supporting_artifacts=[external_support],
            validation_controls=weakened_mapping, context=edge_context),
        "partial external fields became exact category identity")

    invariant_context = EDGES.invariant_comparison_context(
        "modular-data@v1", "exact-equality@v1", {
            "basis_convention": "captured-source-order"})
    agreement_key = EDGES.mint_edge_key(
        "external_record_invariant_agreement@v1", [
            EDGES.edge_endpoint(
                "external_record", "external_source_record", external_record),
            EDGES.edge_endpoint(
                "category_candidate", "braided_parent", braided_a),
        ], equivalence_profile=
            "comparison-conventions-only-no-category-equivalence@v1",
        parameters=[invariant_context], context=edge_context)
    agreement_result = EDGES.edge_result(
        agreement_key, [], assertion_payload=EDGES.invariant_agreement_result(
            "modular-data@v1", "exact-equality@v1",
            {"S": "exact-control", "T": "exact-control"},
            {"S": "exact-control", "T": "exact-control"}),
        context=edge_context)
    EDGES.mint_edge_witness(
        agreement_key, agreement_result, method_identity=method,
        supporting_artifacts=[external_support],
        validation_controls=expected_controls[
            "external_record_invariant_agreement@v1"],
        context=edge_context)
    assert agreement_key["payload"]["edge_profile"]["authority_scope"] == (
        "validation_annex_only")
    assert agreement_result["result_endpoints"] == []

    # Wrong output-level equivalence and a negative Boolean edge both fail.
    rejects(
        lambda: EDGES.edge_result(
            construction_key,
            [EDGES.edge_endpoint(
                "category_output", "fusion_parent", fusion_a)],
            assertion_payload={}, context=edge_context),
        "cross-profile equivalence substituted for the target scope")
    false_assertion = CLAIMS.prepare_claim_assertion(
        claim_key, False, method_identity=method,
        required_profile_claims={},
        primary_artifacts=[construction_witness], context=claim_context)
    rejects(
        lambda: CLAIMS.mint_assurance_bundle(
            false_assertion, [], context=claim_context),
        "negative Boolean edge entered the positive-edge proposition")

    print(
        "atlas_edge_record_test: MC-4-backed edge identity, exact endpoint "
        "roles, retained equal proofs, unequal-output conflicts, failed-attempt "
        "separation, Deligne multiplicity, reverse involution controls, "
        "external-annex isolation, and shortcut/cross-profile rejection pass")
    return {
        "edge_context": edge_context,
        "claim_context": claim_context,
        "claims": claims,
        "attempts": attempts,
        "assessments": assessments,
        "dependencies": dependencies,
        "proof_artifacts": proof_artifacts,
        "method": method,
        "construction_claim_key": claim_key,
        "mapping_claim_key": mapping_claim_key,
        "construction_claim": construction_claim,
        "equal_claim": equal_claim,
        "conflicting_claim": conflicting_claim,
        "mapping_claim": mapping_claim,
        "failed_attempt": failed_attempt,
    }


if __name__ == "__main__":
    main()
