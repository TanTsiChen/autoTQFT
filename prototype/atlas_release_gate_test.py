"""Adversarial controls for proposal-only MC-4 post-admission gates."""

import copy
import json
import os
from dataclasses import replace

import jsonschema

import atlas_claim_bundle as BUNDLES
import atlas_claim_record as CLAIMS
import atlas_claim_state as STATE
import atlas_claim_state_test as STATE_TEST
import atlas_release_gate as GATES
import canonical_identity as CI
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (
            ValueError, jsonschema.ValidationError,
            CLAIMS.ProposalRecordConflict, STATE.ClaimStateConflict,
            GATES.ReleaseGateConflict):
        return
    raise AssertionError("invalid Atlas release gate accepted: " + label)


def _identity(domain, namespace, **payload):
    return CI.mint_identity(domain, namespace, payload)


def _claim_key(document):
    return document["canonical_identity"]["payload"]["assertion"][
        "claim_key"]["canonical_identity"]


def main():
    fixture = STATE_TEST.main()
    rank = fixture["rank"]
    commutative = fixture["commutative"]
    self_dual = fixture["self_dual"]
    state_fold = fixture["state_fold"]

    run_spec = _identity(
        "autotqft.test.expected-run-spec@v1", "TR",
        run="one-root-with-complete-logical-premise-closure")
    output_contract = _identity(
        "autotqft.test.expected-output-contract@v1", "TO",
        contract="exact-cl-v2-root-and-closure")
    resource_catalog = _identity(
        "autotqft.test.resource-catalog@v1", "TC",
        catalog="closed-test-resource-set")
    policy_input = _identity(
        "autotqft.test.current-policy-input@v1", "TI",
        policy="rank-and-self-dual-required-commutative-optional")

    component_roles = (
        "availability-observer", "availability-scope-replayer",
        "expected-run-replayer", "policy-coverage-replayer",
        "policy-manifest-replayer")
    components = {
        role: _identity(
            "autotqft.test.release-gate-component@v1", "GC",
            role=role, implementation="independent-exact-test-control")
        for role in component_roles
    }
    component_resolver = {
        identity["id"]: identity for identity in components.values()
    }
    dependencies = {
        identity["id"]: identity
        for identity in (
            run_spec, output_contract, resource_catalog, policy_input,
            fixture["subject"])
    }
    support = {}

    correct_roots = [self_dual]
    correct_logical = [rank, commutative, self_dual]
    correct_root_rows = None
    correct_logical_rows = None

    def expectation_validator(
            resolved_run_spec, *, output_contract, expected_roots,
            expected_logical_closure, component):
        if (
                resolved_run_spec != run_spec or
                output_contract != globals_output_contract or
                component != components["expected-run-replayer"] or
                expected_roots != correct_root_rows or
                expected_logical_closure != correct_logical_rows):
            raise ValueError("independent expected-run replay changed")
        return {
            "schema": GATES.EXPECTATION_VERDICT_SCHEMA,
            "expectation_profile": "synthetic-independent-expectation@v1",
            "outcome": "COMPLETE_EXPECTED_ITEM_COVER",
            "run_spec": K2.canonical_identity_reference(resolved_run_spec),
            "output_contract": K2.canonical_identity_reference(output_contract),
            "expectation_component": K2.canonical_identity_reference(component),
            "expected_roots": expected_roots,
            "expected_logical_closure": expected_logical_closure,
        }

    # Avoid shadowing the keyword argument in the exact test callback.
    globals_output_contract = output_contract
    gate_context = GATES.ValidationContext(
        claim_context=fixture["claim_context"],
        state_context=fixture["state_context"],
        dependency_resolver=dependencies,
        component_resolver=component_resolver,
        expectation_validators={
            "synthetic-independent-expectation@v1": expectation_validator},
        support_resolver=support,
        state_fold_resolver={
            state_fold["state_fold_id"]: state_fold["canonical_identity"]},
    )

    # Derive the canonical expected rows once through a provisional callback,
    # then require the independent callback above to reproduce exactly them.
    def capture_expectation(
            resolved_run_spec, *, output_contract, expected_roots,
            expected_logical_closure, component):
        nonlocal correct_root_rows, correct_logical_rows
        correct_root_rows = copy.deepcopy(expected_roots)
        correct_logical_rows = copy.deepcopy(expected_logical_closure)
        return {
            "schema": GATES.EXPECTATION_VERDICT_SCHEMA,
            "expectation_profile": "synthetic-capture-expectation@v1",
            "outcome": "COMPLETE_EXPECTED_ITEM_COVER",
            "run_spec": K2.canonical_identity_reference(resolved_run_spec),
            "output_contract": K2.canonical_identity_reference(output_contract),
            "expectation_component": K2.canonical_identity_reference(component),
            "expected_roots": expected_roots,
            "expected_logical_closure": expected_logical_closure,
        }

    capture_context = replace(
        gate_context,
        expectation_validators={
            "synthetic-capture-expectation@v1": capture_expectation})
    GATES.mint_expected_run_manifest(
        run_spec, output_contract, correct_roots, correct_logical,
        expectation_profile="synthetic-capture-expectation@v1",
        expectation_component=components["expected-run-replayer"],
        context=capture_context)
    expected_manifest = GATES.mint_expected_run_manifest(
        run_spec, output_contract, correct_roots, correct_logical,
        expectation_profile="synthetic-independent-expectation@v1",
        expectation_component=components["expected-run-replayer"],
        context=gate_context)
    expected_manifests = {
        expected_manifest["expected_manifest_id"]:
            expected_manifest["canonical_identity"]
    }
    bundle = BUNDLES.pack_documents([self_dual])
    bundles = {bundle["bundle_id"]: bundle["canonical_identity"]}
    gate_context = replace(
        gate_context,
        expected_manifest_resolver=expected_manifests,
        claim_bundle_resolver=bundles)
    receipt = GATES.mint_expected_run_receipt(
        expected_manifest, bundle, context=gate_context)
    receipt_body = receipt["canonical_identity"]["payload"]
    assert receipt_body["matched_root_count"] == 1
    assert receipt_body["matched_logical_count"] == 3
    assert receipt_body["product_authority"] is False

    wrong_roots_bundle = BUNDLES.pack_documents([rank, self_dual])
    bundles[wrong_roots_bundle["bundle_id"]] = wrong_roots_bundle[
        "canonical_identity"]
    rejects(
        lambda: GATES.mint_expected_run_receipt(
            expected_manifest, wrong_roots_bundle, context=gate_context),
        "logical closure matched but declared root set differed")
    rejects(
        lambda: GATES.mint_expected_run_manifest(
            run_spec, output_contract, correct_roots,
            [commutative, self_dual],
            expectation_profile="synthetic-independent-expectation@v1",
            expectation_component=components["expected-run-replayer"],
            context=gate_context),
        "independent expectation omitted a logical premise record")

    def scope_validator(catalog, *, component):
        if (
                catalog != resource_catalog or
                component != components["availability-scope-replayer"]):
            raise ValueError("availability scope changed")
        return {
            "schema": GATES.AVAILABILITY_SCOPE_VERDICT_SCHEMA,
            "scope_profile": "synthetic-closed-resource-catalog@v1",
            "outcome": "CLOSED_RESOURCE_CATALOG",
            "resource_catalog": K2.canonical_identity_reference(catalog),
            "scope_component": K2.canonical_identity_reference(component),
            "product_authority": False,
        }

    def claim_resource(claim):
        identity = claim["canonical_identity"]
        return GATES.availability_resource(
            "complete-claim-proof-closure",
            identity["payload"]["assurance_bundle"])

    expected_resources = {
        claim["claim_id"]: [claim_resource(claim)]
        for claim in (rank, commutative, self_dual)
    }

    def availability_validator(
            claim, *, availability_scope, to_state, resource_inventory,
            resolved_support, component):
        if (
                availability_scope != scope["canonical_identity"] or
                resource_inventory != expected_resources[claim["id"]] or
                component != components["availability-observer"] or
                not resolved_support or
                to_state not in {"AVAILABLE", "UNDER_REVIEW", "UNAVAILABLE"}):
            raise ValueError("availability observation changed")
        return {
            "schema": GATES.AVAILABILITY_VERDICT_SCHEMA,
            "validator_profile": "synthetic-exact-availability@v1",
            "outcome": "VALID",
            "target_claim": K2.canonical_identity_reference(claim),
            "availability_scope": K2.canonical_identity_reference(
                availability_scope),
            "to_state": to_state,
            "resource_inventory": resource_inventory,
            "validated_support": [
                K2.canonical_identity_reference(row)
                for row in resolved_support
            ],
            "validator_component": K2.canonical_identity_reference(component),
            "scientific_validity_effect": "NONE",
        }

    gate_context = replace(
        gate_context,
        availability_scope_validators={
            "synthetic-closed-resource-catalog@v1": scope_validator},
        availability_validators={
            "synthetic-exact-availability@v1": availability_validator})
    scope = GATES.mint_availability_scope(
        resource_catalog,
        scope_profile="synthetic-closed-resource-catalog@v1",
        scope_component=components["availability-scope-replayer"],
        context=gate_context)
    scopes = {scope["availability_scope_id"]: scope["canonical_identity"]}
    gate_context = replace(gate_context, availability_scope_resolver=scopes)

    availability_events = {}
    availability_documents = []
    for claim in (rank, commutative, self_dual):
        observation = _identity(
            "autotqft.test.availability-observation@v1", "AO",
            claim_id=claim["claim_id"], observation="exact-bytes-loaded")
        support[observation["id"]] = observation
        assertion = GATES.prepare_availability_transition(
            claim, scope, None, "AVAILABLE",
            validator_profile="synthetic-exact-availability@v1",
            validator_component=components["availability-observer"],
            resource_inventory=expected_resources[claim["claim_id"]],
            support=[observation], context=gate_context)
        event = GATES.mint_availability_event(
            assertion, context=gate_context)
        availability_events[event["event_id"]] = event["canonical_identity"]
        availability_documents.append(event)
    gate_context = replace(
        gate_context, availability_event_resolver=availability_events)
    unknown_availability = GATES.mint_availability_fold(
        state_fold, scope, context=gate_context)
    assert unknown_availability["canonical_identity"]["payload"][
        "availability_outcome"] == "NOT_ESTABLISHED"
    partial_availability = GATES.mint_availability_fold(
        state_fold, scope,
        availability_events=availability_documents[:2], context=gate_context)
    assert partial_availability["canonical_identity"]["payload"][
        "availability_outcome"] == "NOT_ESTABLISHED"
    available_fold = GATES.mint_availability_fold(
        state_fold, scope, availability_events=availability_documents,
        context=gate_context)
    available_body = available_fold["canonical_identity"]["payload"]
    assert available_body["availability_outcome"] == "AVAILABLE"
    assert available_body[
        "product_current_availability_established"] is False
    assert all(
        row["scientific_validity_effect"] == "NONE"
        for row in available_body["claim_availability"])

    rank_event = availability_documents[0]
    rejects(
        lambda: GATES.prepare_availability_transition(
            rank, scope, rank_event, "AVAILABLE",
            validator_profile="synthetic-exact-availability@v1",
            validator_component=components["availability-observer"],
            resource_inventory=expected_resources[rank["claim_id"]],
            support=[next(iter(support.values()))], context=gate_context),
        "no-op availability transition")
    unavailable_support = _identity(
        "autotqft.test.availability-observation@v1", "AO",
        claim_id=rank["claim_id"], observation="exact-resource-missing")
    support[unavailable_support["id"]] = unavailable_support
    unavailable_assertion = GATES.prepare_availability_transition(
        rank, scope, rank_event, "UNAVAILABLE",
        validator_profile="synthetic-exact-availability@v1",
        validator_component=components["availability-observer"],
        resource_inventory=expected_resources[rank["claim_id"]],
        support=[unavailable_support], context=gate_context)
    unavailable_event = GATES.mint_availability_event(
        unavailable_assertion, context=gate_context)
    availability_events[unavailable_event["event_id"]] = unavailable_event[
        "canonical_identity"]
    gate_context = replace(
        gate_context, availability_event_resolver=availability_events)
    blocked_availability = GATES.mint_availability_fold(
        state_fold, scope,
        availability_events=availability_documents + [unavailable_event],
        context=gate_context)
    assert blocked_availability["canonical_identity"]["payload"][
        "availability_outcome"] == "BLOCKED"

    sibling_support = _identity(
        "autotqft.test.availability-observation@v1", "AO",
        claim_id=rank["claim_id"], observation="needs-review")
    support[sibling_support["id"]] = sibling_support
    sibling_assertion = GATES.prepare_availability_transition(
        rank, scope, None, "UNDER_REVIEW",
        validator_profile="synthetic-exact-availability@v1",
        validator_component=components["availability-observer"],
        resource_inventory=expected_resources[rank["claim_id"]],
        support=[sibling_support], context=gate_context)
    sibling_event = GATES.mint_availability_event(
        sibling_assertion, context=gate_context)
    rejects(
        lambda: GATES.mint_availability_fold(
            state_fold, scope,
            availability_events=availability_documents + [sibling_event],
            context=gate_context),
        "sibling availability heads")

    required_keys = [_claim_key(rank), _claim_key(self_dual)]
    optional_keys = [_claim_key(commutative)]
    correct_required_refs = sorted(
        [K2.canonical_identity_reference(row) for row in required_keys],
        key=CI.canonical_json)
    correct_optional_refs = sorted(
        [K2.canonical_identity_reference(row) for row in optional_keys],
        key=CI.canonical_json)

    def policy_manifest_validator(
            target, *, validation_suite, required_claim_keys,
            optional_claim_keys, policy_inputs, component):
        if (
                target != fixture["subject"] or
                validation_suite != fixture["suite"]["canonical_identity"] or
                required_claim_keys != correct_required_refs or
                optional_claim_keys != correct_optional_refs or
                policy_inputs != [policy_input] or
                component != components["policy-manifest-replayer"]):
            raise ValueError("independent current-policy replay changed")
        return {
            "schema": GATES.POLICY_MANIFEST_VERDICT_SCHEMA,
            "policy_profile": "synthetic-current-object-policy@v1",
            "outcome": "COMPLETE_CURRENT_POLICY_SCOPE",
            "target_object": K2.canonical_identity_reference(target),
            "validation_suite": K2.canonical_identity_reference(
                validation_suite),
            "required_claim_keys": required_claim_keys,
            "optional_claim_keys": optional_claim_keys,
            "policy_inputs": [
                K2.canonical_identity_reference(row) for row in policy_inputs],
            "policy_component": K2.canonical_identity_reference(component),
            "product_authority": False,
        }

    def policy_coverage_validator(
            claim, *, policy_manifest, to_state, resolved_support, component):
        if (
                policy_manifest != policy["canonical_identity"] or
                component != components["policy-coverage-replayer"] or
                not resolved_support or
                to_state not in {"COVERED", "NOT_COVERED", "UNDER_REVIEW"}):
            raise ValueError("policy-coverage observation changed")
        return {
            "schema": GATES.POLICY_VERDICT_SCHEMA,
            "validator_profile": "synthetic-exact-policy-coverage@v1",
            "outcome": "VALID",
            "target_claim": K2.canonical_identity_reference(claim),
            "policy_manifest": K2.canonical_identity_reference(policy_manifest),
            "to_state": to_state,
            "validated_support": [
                K2.canonical_identity_reference(row)
                for row in resolved_support],
            "validator_component": K2.canonical_identity_reference(component),
            "scientific_validity_effect": "NONE",
        }

    gate_context = replace(
        gate_context,
        policy_manifest_validators={
            "synthetic-current-object-policy@v1": policy_manifest_validator},
        policy_coverage_validators={
            "synthetic-exact-policy-coverage@v1": policy_coverage_validator})
    policy = GATES.mint_policy_manifest(
        fixture["subject"], fixture["suite"],
        policy_profile="synthetic-current-object-policy@v1",
        policy_component=components["policy-manifest-replayer"],
        policy_inputs=[policy_input], required_claim_keys=required_keys,
        optional_claim_keys=optional_keys, context=gate_context)
    policies = {policy["policy_manifest_id"]: policy["canonical_identity"]}
    gate_context = replace(gate_context, policy_manifest_resolver=policies)
    rejects(
        lambda: GATES.mint_policy_manifest(
            fixture["subject"], fixture["suite"],
            policy_profile="synthetic-current-object-policy@v1",
            policy_component=components["policy-manifest-replayer"],
            policy_inputs=[policy_input], required_claim_keys=[_claim_key(rank)],
            optional_claim_keys=optional_keys, context=gate_context),
        "independent policy manifest omitted a required key")

    policy_events = {}
    policy_documents = []
    for claim in (rank, self_dual):
        observation = _identity(
            "autotqft.test.policy-coverage-observation@v1", "PO",
            claim_id=claim["claim_id"], observation="replayed-under-current-policy")
        support[observation["id"]] = observation
        assertion = GATES.prepare_policy_coverage_transition(
            claim, policy, None, "COVERED",
            validator_profile="synthetic-exact-policy-coverage@v1",
            validator_component=components["policy-coverage-replayer"],
            support=[observation], context=gate_context)
        event = GATES.mint_policy_coverage_event(
            assertion, context=gate_context)
        policy_events[event["event_id"]] = event["canonical_identity"]
        policy_documents.append(event)
    gate_context = replace(gate_context, policy_event_resolver=policy_events)
    unknown_policy = GATES.mint_policy_coverage_fold(
        state_fold, policy, context=gate_context)
    assert unknown_policy["canonical_identity"]["payload"][
        "policy_coverage_outcome"] == "NOT_ESTABLISHED"
    covered_policy = GATES.mint_policy_coverage_fold(
        state_fold, policy, policy_coverage_events=policy_documents,
        context=gate_context)
    covered_body = covered_policy["canonical_identity"]["payload"]
    assert covered_body["policy_coverage_outcome"] == "COVERED"
    assert {row["id"] for row in covered_body["current_claims"]} == {
        rank["claim_id"], self_dual["claim_id"]}
    assert commutative["claim_id"] not in {
        row["id"] for row in covered_body["current_claims"]}
    assert covered_body[
        "product_current_policy_coverage_established"] is False
    assert all(
        row["scientific_validity_effect"] == "NONE"
        for row in covered_body["claim_coverage"])

    rank_policy_event = policy_documents[0]
    rejects(
        lambda: GATES.prepare_policy_coverage_transition(
            rank, policy, rank_policy_event, "COVERED",
            validator_profile="synthetic-exact-policy-coverage@v1",
            validator_component=components["policy-coverage-replayer"],
            support=[next(iter(support.values()))], context=gate_context),
        "no-op policy-coverage transition")
    policy_failure_support = _identity(
        "autotqft.test.policy-coverage-observation@v1", "PO",
        claim_id=rank["claim_id"], observation="current-policy-replay-failed")
    support[policy_failure_support["id"]] = policy_failure_support
    not_covered_assertion = GATES.prepare_policy_coverage_transition(
        rank, policy, rank_policy_event, "NOT_COVERED",
        validator_profile="synthetic-exact-policy-coverage@v1",
        validator_component=components["policy-coverage-replayer"],
        support=[policy_failure_support], context=gate_context)
    not_covered_event = GATES.mint_policy_coverage_event(
        not_covered_assertion, context=gate_context)
    policy_events[not_covered_event["event_id"]] = not_covered_event[
        "canonical_identity"]
    gate_context = replace(gate_context, policy_event_resolver=policy_events)
    blocked_policy = GATES.mint_policy_coverage_fold(
        state_fold, policy,
        policy_coverage_events=policy_documents + [not_covered_event],
        context=gate_context)
    assert blocked_policy["canonical_identity"]["payload"][
        "policy_coverage_outcome"] == "BLOCKED"

    policy_sibling_support = _identity(
        "autotqft.test.policy-coverage-observation@v1", "PO",
        claim_id=rank["claim_id"], observation="policy-needs-review")
    support[policy_sibling_support["id"]] = policy_sibling_support
    policy_sibling_assertion = GATES.prepare_policy_coverage_transition(
        rank, policy, None, "UNDER_REVIEW",
        validator_profile="synthetic-exact-policy-coverage@v1",
        validator_component=components["policy-coverage-replayer"],
        support=[policy_sibling_support], context=gate_context)
    policy_sibling_event = GATES.mint_policy_coverage_event(
        policy_sibling_assertion, context=gate_context)
    rejects(
        lambda: GATES.mint_policy_coverage_fold(
            state_fold, policy,
            policy_coverage_events=policy_documents + [policy_sibling_event],
            context=gate_context),
        "sibling policy-coverage heads")

    schema = json.load(open(os.path.join(
        os.path.dirname(__file__), "schemas",
        "atlas_release_gate_v1_proposal.schema.json")))
    for document in (
            expected_manifest, receipt, scope, availability_documents[0],
            available_fold, policy, policy_documents[0], covered_policy):
        jsonschema.validate(document, schema)

    assert set(GATES.registered_domains()) == {
        "scientific_claim_availability_event",
        "scientific_claim_availability_fold",
        "scientific_claim_policy_coverage_event",
        "scientific_claim_policy_coverage_fold",
        "scientific_current_policy_manifest",
        "scientific_evidence_availability_scope",
        "scientific_expected_run_manifest",
        "scientific_expected_run_receipt",
    }
    print(
        "atlas_release_gate_test: independent expected roots plus logical "
        "closure, exact availability and policy chains, missing-event "
        "non-establishment, lifecycle separation, sibling/no-op rejection, "
        "and proposal non-authority controls pass")
    return {
        "fixture": fixture,
        "context": gate_context,
        "expected_manifest": expected_manifest,
        "expected_receipt": receipt,
        "claim_bundle": bundle,
        "availability_scope": scope,
        "availability_fold": available_fold,
        "policy_manifest": policy,
        "policy_fold": covered_policy,
        "components": components,
        "dependencies": dependencies,
        "support": support,
    }


if __name__ == "__main__":
    main()
