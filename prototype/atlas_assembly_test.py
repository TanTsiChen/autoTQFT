"""Adversarial integration controls for proposal-only Atlas assembly."""

import copy
import json
import os
from dataclasses import replace

import jsonschema

import atlas_assembly as ASSEMBLY
import atlas_claim_record as CLAIMS
import atlas_claim_state as STATE
import atlas_release_gate as GATES
import atlas_release_gate_test as GATE_TEST
import canonical_identity as CI
import kb_identity_v2 as K2
import spine_record as SPINES
import spine_record_test as SPINE_TEST


def rejects(action, label):
    try:
        action()
    except (
            ValueError, jsonschema.ValidationError,
            ASSEMBLY.AtlasAssemblyConflict,
            CLAIMS.ProposalRecordConflict,
            STATE.ClaimStateConflict,
            GATES.ReleaseGateConflict,
            SPINES.ScientificRecordConflict):
        return
    raise AssertionError("invalid Atlas assembly accepted: " + label)


def _identity(domain, namespace, **payload):
    return CI.mint_identity(domain, namespace, payload)


def _claim_key(document):
    return document["canonical_identity"]["payload"]["assertion"][
        "claim_key"]["canonical_identity"]


def main():
    gates = GATE_TEST.main()
    spine_fixture = SPINE_TEST.main()
    fixture = gates["fixture"]
    spine = spine_fixture["spine"]
    rank = fixture["rank"]
    commutative = fixture["commutative"]
    self_dual = fixture["self_dual"]

    old_policy_body = gates["policy_manifest"]["canonical_identity"]["payload"]
    required_keys = [
        row["canonical_identity"]
        for row in old_policy_body["required_claim_keys"]
    ]
    optional_keys = [
        row["canonical_identity"]
        for row in old_policy_body["optional_claim_keys"]
    ]
    required_refs = sorted(
        [K2.canonical_identity_reference(row) for row in required_keys],
        key=CI.canonical_json)
    optional_refs = sorted(
        [K2.canonical_identity_reference(row) for row in optional_keys],
        key=CI.canonical_json)
    policy_input = old_policy_body["policy_inputs"][0]["canonical_identity"]
    components = gates["components"]
    dependencies = dict(gates["dependencies"])
    dependencies[spine["id"]] = spine
    component_resolver = {
        row["id"]: row for row in components.values()
    }

    def z2_policy_validator(
            target, *, validation_suite, required_claim_keys,
            optional_claim_keys, policy_inputs, component):
        if (
                target != spine or
                validation_suite != fixture["suite"]["canonical_identity"] or
                required_claim_keys != required_refs or
                optional_claim_keys != optional_refs or
                policy_inputs != [policy_input] or
                component != components["policy-manifest-replayer"]):
            raise ValueError("independent z2 current-policy replay changed")
        return {
            "schema": GATES.POLICY_MANIFEST_VERDICT_SCHEMA,
            "policy_profile": "synthetic-z2-current-policy@v1",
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

    gate_context = replace(
        gates["context"], dependency_resolver=dependencies,
        component_resolver=component_resolver,
        policy_manifest_validators={
            "synthetic-z2-current-policy@v1": z2_policy_validator})
    z2_policy = GATES.mint_policy_manifest(
        spine, fixture["suite"],
        policy_profile="synthetic-z2-current-policy@v1",
        policy_component=components["policy-manifest-replayer"],
        policy_inputs=[policy_input], required_claim_keys=required_keys,
        optional_claim_keys=optional_keys, context=gate_context)

    def z2_coverage_validator(
            claim, *, policy_manifest, to_state, resolved_support,
            component):
        if (
                policy_manifest != z2_policy["canonical_identity"] or
                component != components["policy-coverage-replayer"] or
                not resolved_support or to_state != "COVERED"):
            raise ValueError("z2 policy-coverage replay changed")
        return {
            "schema": GATES.POLICY_VERDICT_SCHEMA,
            "validator_profile": "synthetic-z2-policy-coverage@v1",
            "outcome": "VALID",
            "target_claim": K2.canonical_identity_reference(claim),
            "policy_manifest": K2.canonical_identity_reference(
                policy_manifest),
            "to_state": to_state,
            "validated_support": [
                K2.canonical_identity_reference(row)
                for row in resolved_support],
            "validator_component": K2.canonical_identity_reference(component),
            "scientific_validity_effect": "NONE",
        }

    policies = dict(gate_context.policy_manifest_resolver or {})
    policies[z2_policy["policy_manifest_id"]] = z2_policy["canonical_identity"]
    support = dict(gates["support"])
    gate_context = replace(
        gate_context, policy_manifest_resolver=policies,
        policy_coverage_validators={
            "synthetic-z2-policy-coverage@v1": z2_coverage_validator},
        support_resolver=support)

    z2_policy_events = []
    event_resolver = {}
    for claim in (rank, self_dual):
        observation = _identity(
            "autotqft.test.z2-policy-observation@v1", "ZO",
            claim_id=claim["claim_id"],
            observation="replayed-under-z2-current-policy")
        support[observation["id"]] = observation
        gate_context = replace(gate_context, support_resolver=support)
        assertion = GATES.prepare_policy_coverage_transition(
            claim, z2_policy, None, "COVERED",
            validator_profile="synthetic-z2-policy-coverage@v1",
            validator_component=components["policy-coverage-replayer"],
            support=[observation], context=gate_context)
        event = GATES.mint_policy_coverage_event(
            assertion, context=gate_context)
        event_resolver[event["event_id"]] = event["canonical_identity"]
        z2_policy_events.append(event)
    gate_context = replace(
        gate_context, policy_event_resolver=event_resolver,
        support_resolver=support)
    z2_policy_fold = GATES.mint_policy_coverage_fold(
        fixture["state_fold"], z2_policy,
        policy_coverage_events=z2_policy_events, context=gate_context)
    assert z2_policy_fold["canonical_identity"]["payload"][
        "policy_coverage_outcome"] == "COVERED"

    normalized_records = {
        row["record_id"]: row["canonical_identity"]
        for row in spine_fixture["record_history"]
    }
    assembly_context = ASSEMBLY.ValidationContext(
        gate_context=gate_context,
        spine_record_context=spine_fixture["context"],
        normalized_record_resolver=normalized_records,
        dependency_resolver=dependencies,
        component_resolver=component_resolver)
    conflict_report = ASSEMBLY.mint_current_claim_conflict_report(
        z2_policy_fold, context=assembly_context)
    conflict_body = conflict_report["canonical_identity"]["payload"]
    assert conflict_body["conflict_outcome"] == "CONFLICT_FREE"
    assert conflict_body["current_claim_count"] == 2
    assert conflict_body["scientific_validity_effect"] == "NONE"
    conflict_resolver = {
        conflict_report["conflict_report_id"]:
            conflict_report["canonical_identity"]}
    assembly_context = replace(
        assembly_context, conflict_report_resolver=conflict_resolver)

    revision = ASSEMBLY.mint_atlas_assembled_revision(
        spine,
        normalized_edge_record_history=spine_fixture["record_history"],
        claim_state_fold=fixture["state_fold"],
        availability_fold=gates["availability_fold"],
        policy_fold=z2_policy_fold,
        conflict_report=conflict_report,
        expected_run_receipts=[gates["expected_receipt"]],
        context=assembly_context)
    revision_body = revision["canonical_identity"]["payload"]
    assert revision_body["normalized_edge_record_head"]["id"] == (
        spine_fixture["active_record"]["record_id"])
    assert revision_body["accounting"]["admitted_claim_count"] == 3
    assert revision_body["accounting"]["current_claim_count"] == 2
    assert {row["id"] for row in revision_body["current_claims"]} == {
        rank["claim_id"], self_dual["claim_id"]}
    assert commutative["claim_id"] in {
        row["id"] for row in revision_body["admitted_claim_history"]}
    assert revision_body["product_current_view_established"] is False
    assert revision_body["product_authority"] is False

    # Build a real admitted state containing both an independent equal-value
    # proof and an independently replayed unequal-value proof under one exact
    # key.  Policy coverage must retain and cover all of them; the separate
    # conflict fold, not policy coverage, types and blocks the disagreement.
    rank_identity = rank["canonical_identity"]
    equal_record = CLAIMS.mint_claim_record(
        rank_identity["payload"]["assertion"],
        rank_identity["payload"]["assurance_bundle"]["canonical_identity"],
        augments=[rank], context=fixture["claim_context"])
    fixture["claims"][equal_record["claim_id"]] = equal_record[
        "canonical_identity"]
    unequal_assertion = CLAIMS.prepare_claim_assertion(
        _claim_key(rank), 2, method_identity=fixture["method"],
        required_profile_claims={}, premise_claims=(),
        primary_artifacts=[fixture["n_artifact"]],
        context=fixture["claim_context"])
    unequal_record = CLAIMS.mint_claim_record(
        unequal_assertion, fixture["proof_bundle_factory"](
            unequal_assertion), context=fixture["claim_context"])
    fixture["claims"][unequal_record["claim_id"]] = unequal_record[
        "canonical_identity"]

    conflict_state_context = fixture["state_context"]
    equal_receipt = STATE.mint_admission_receipt(
        equal_record, fixture["suite"], context=conflict_state_context)
    unequal_receipt = STATE.mint_admission_receipt(
        unequal_record, fixture["suite"], context=conflict_state_context)
    conflict_receipts = dict(conflict_state_context.admission_resolver or {})
    for receipt in (equal_receipt, unequal_receipt):
        conflict_receipts[receipt["receipt_id"]] = receipt[
            "canonical_identity"]
    conflict_state_context = replace(
        conflict_state_context, admission_resolver=conflict_receipts)
    conflict_manifest = STATE.mint_admission_manifest(
        list(conflict_receipts.values()), extends=[fixture["manifest"]],
        context=conflict_state_context)
    conflict_manifests = dict(
        conflict_state_context.admission_manifest_resolver or {})
    conflict_manifests[conflict_manifest["manifest_id"]] = conflict_manifest[
        "canonical_identity"]
    conflict_state_context = replace(
        conflict_state_context,
        admission_manifest_resolver=conflict_manifests,
        validity_event_resolver={}, lifecycle_event_resolver={},
        impact_proof_resolver={})
    conflicting_state_fold = STATE.mint_state_fold(
        conflict_manifest, context=conflict_state_context)
    conflict_state_folds = dict(gate_context.state_fold_resolver or {})
    conflict_state_folds[conflicting_state_fold["state_fold_id"]] = (
        conflicting_state_fold["canonical_identity"])
    conflict_gate_context = replace(
        gate_context, state_context=conflict_state_context,
        state_fold_resolver=conflict_state_folds)

    conflict_policy_events = []
    conflict_event_resolver = {}
    all_current_claims = (
        rank, commutative, self_dual, equal_record, unequal_record)
    for claim in all_current_claims:
        observation = _identity(
            "autotqft.test.z2-conflict-policy-observation@v1", "ZC",
            claim_id=claim["claim_id"],
            observation="covered-before-independent-conflict-fold")
        support[observation["id"]] = observation
        conflict_gate_context = replace(
            conflict_gate_context, support_resolver=support)
        assertion = GATES.prepare_policy_coverage_transition(
            claim, z2_policy, None, "COVERED",
            validator_profile="synthetic-z2-policy-coverage@v1",
            validator_component=components["policy-coverage-replayer"],
            support=[observation], context=conflict_gate_context)
        event = GATES.mint_policy_coverage_event(
            assertion, context=conflict_gate_context)
        conflict_event_resolver[event["event_id"]] = event[
            "canonical_identity"]
        conflict_policy_events.append(event)
    conflict_gate_context = replace(
        conflict_gate_context,
        policy_event_resolver=conflict_event_resolver,
        support_resolver=support)
    conflicting_policy_fold = GATES.mint_policy_coverage_fold(
        conflicting_state_fold, z2_policy,
        policy_coverage_events=conflict_policy_events,
        context=conflict_gate_context)
    conflicting_policy_body = conflicting_policy_fold[
        "canonical_identity"]["payload"]
    assert conflicting_policy_body["policy_coverage_outcome"] == "COVERED"
    assert len(conflicting_policy_body["current_claims"]) == 5
    conflict_assembly_context = replace(
        assembly_context, gate_context=conflict_gate_context,
        conflict_report_resolver=None)
    typed_conflict_report = ASSEMBLY.mint_current_claim_conflict_report(
        conflicting_policy_fold, context=conflict_assembly_context)
    typed_conflict_body = typed_conflict_report[
        "canonical_identity"]["payload"]
    assert typed_conflict_body["conflict_outcome"] == "CONFLICTS_PRESENT"
    assert typed_conflict_body["conflicting_key_count"] == 1
    rank_key_id = _claim_key(rank)["id"]
    rank_group = next(
        row for row in typed_conflict_body["claim_key_groups"]
        if row["claim_key"]["id"] == rank_key_id)
    assert rank_group["outcome"] == "CONFLICT"
    assert rank_group["distinct_value_count"] == 2
    assert sorted(
        row["claim_count"] for row in rank_group["value_groups"]) == [1, 2]

    rejects(
        lambda: ASSEMBLY.mint_atlas_assembled_revision(
            spine,
            normalized_edge_record_history=[spine_fixture["active_record"]],
            claim_state_fold=fixture["state_fold"],
            availability_fold=gates["availability_fold"],
            policy_fold=z2_policy_fold,
            conflict_report=conflict_report,
            expected_run_receipts=[gates["expected_receipt"]],
            context=assembly_context),
        "normalized edge history omitted a superseded revision")
    rejects(
        lambda: ASSEMBLY.mint_atlas_assembled_revision(
            spine,
            normalized_edge_record_history=spine_fixture["record_history"],
            claim_state_fold=fixture["state_fold"],
            availability_fold=gates["availability_fold"],
            policy_fold=z2_policy_fold,
            conflict_report=conflict_report,
            expected_run_receipts=[], context=assembly_context),
        "assembled revision omitted expected-run receipts")

    scope_specification = _identity(
        "autotqft.test.atlas-release-scope-specification@v1", "SX",
        scope="one-exact-z2-spine")
    scope_input = _identity(
        "autotqft.test.atlas-release-scope-input@v1", "SI",
        input="closed-synthetic-census")
    scope_component = _identity(
        "autotqft.test.atlas-release-scope-component@v1", "SC",
        implementation="independent-exact-synthetic-control")
    dependencies.update({
        scope_specification["id"]: scope_specification,
        scope_input["id"]: scope_input,
    })
    component_resolver[scope_component["id"]] = scope_component

    def scope_validator(
            specification, *, scope_inputs, expected_spines, component):
        if (
                specification != scope_specification or
                scope_inputs != [scope_input] or
                expected_spines != [spine] or
                component != scope_component):
            raise ValueError("independent Atlas release scope changed")
        return {
            "schema": ASSEMBLY.RELEASE_SCOPE_VERDICT_SCHEMA,
            "scope_profile": "synthetic-exact-atlas-scope@v1",
            "outcome": "COMPLETE_EXACT_SPINE_SCOPE",
            "scope_specification": K2.canonical_identity_reference(
                specification),
            "scope_inputs": [
                K2.canonical_identity_reference(row) for row in scope_inputs],
            "scope_component": K2.canonical_identity_reference(component),
            "expected_spines": [
                K2.canonical_identity_reference(row)
                for row in expected_spines],
            "product_authority": False,
        }

    assembly_context = replace(
        assembly_context, dependency_resolver=dependencies,
        component_resolver=component_resolver,
        release_scope_validators={
            "synthetic-exact-atlas-scope@v1": scope_validator})
    release_scope = ASSEMBLY.mint_atlas_release_scope_manifest(
        scope_specification,
        scope_profile="synthetic-exact-atlas-scope@v1",
        scope_component=scope_component, scope_inputs=[scope_input],
        expected_spines=[spine], context=assembly_context)
    rejects(
        lambda: ASSEMBLY.mint_atlas_release_scope_manifest(
            scope_specification,
            scope_profile="synthetic-exact-atlas-scope@v1",
            scope_component=scope_component, scope_inputs=[scope_input],
            expected_spines=[], context=assembly_context),
        "producer selected a smaller Atlas release scope")

    revision_resolver = {
        revision["assembled_revision_id"]: revision["canonical_identity"]}
    scope_resolver = {
        release_scope["release_scope_id"]:
            release_scope["canonical_identity"]}
    writer_context = replace(
        assembly_context, assembled_revision_resolver=revision_resolver,
        release_scope_resolver=scope_resolver)
    writer = ASSEMBLY.mint_guarded_writer_proposal(
        release_scope, [revision], context=writer_context)
    writer_body = writer["canonical_identity"]["payload"]
    assert writer_body["scope_bijection_outcome"] == (
        "EXACT_ONE_ACTIVE_REVISION_PER_EXPECTED_SPINE")
    assert writer_body["writer_decision"] == "NO_WRITE_PROPOSAL_ONLY"
    assert writer_body["product_mutation_performed"] is False
    assert writer_body["product_authority"] is False
    rejects(
        lambda: ASSEMBLY.mint_guarded_writer_proposal(
            release_scope, [], context=writer_context),
        "guarded writer omitted an expected spine")

    tampered_writer_body = copy.deepcopy(writer_body)
    tampered_writer_body["product_mutation_performed"] = True
    tampered_writer = CI.mint_identity(
        writer["canonical_identity"]["domain"],
        writer["canonical_identity"]["namespace"], tampered_writer_body)
    rejects(
        lambda: ASSEMBLY.validate_guarded_writer_proposal({
            "schema": ASSEMBLY.GUARDED_WRITER_SCHEMA,
            "writer_proposal_id": tampered_writer["id"],
            "canonical_identity": tampered_writer,
        }, writer_context),
        "proposal writer claimed a product mutation")

    schema = json.load(open(os.path.join(
        os.path.dirname(__file__), "schemas",
        "atlas_assembly_v1_proposal.schema.json")))
    for document in (conflict_report, revision, release_scope, writer):
        jsonschema.validate(document, schema)
    assert set(ASSEMBLY.registered_domains()) == {
        "atlas_assembled_revision",
        "scientific_atlas_release_scope_manifest",
        "scientific_current_claim_conflict_report",
        "scientific_guarded_writer_proposal",
    }
    print(
        "atlas_assembly_test: typed exact-value conflicts, complete Atlas "
        "revisions, independent blind scope, exact active-head bijection, "
        "and nonmutating proposal-writer controls pass")
    return {
        "gates": gates,
        "spine": spine_fixture,
        "context": writer_context,
        "conflict_report": conflict_report,
        "assembled_revision": revision,
        "release_scope": release_scope,
        "writer_proposal": writer,
    }


if __name__ == "__main__":
    main()
