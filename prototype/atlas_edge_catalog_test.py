"""Adversarial integration controls for the global MC-5 edge catalog."""

import copy
import json
import os
import sys
from dataclasses import replace

import jsonschema

import atlas_assembly as ASSEMBLY
import atlas_claim_bundle as BUNDLES
import atlas_claim_state as STATE
import atlas_claim_state_test as STATE_TEST
import atlas_edge_catalog as CATALOG
import atlas_edge_record_test as EDGE_TEST
import atlas_release_gate as GATES
import canonical_identity as CI
import kb_identity_v2 as K2


def progress(phase, state):
    print(
        "ATLAS_EDGE_CATALOG_TEST phase=%s state=%s authority=false" % (
            phase, state), file=sys.stderr, flush=True)


def rejects(action, label):
    try:
        action()
    except (
            ValueError, jsonschema.ValidationError,
            CATALOG.EdgeCatalogConflict,
            ASSEMBLY.AtlasAssemblyConflict,
            STATE.ClaimStateConflict,
            GATES.ReleaseGateConflict):
        return
    raise AssertionError("invalid global edge catalog accepted: " + label)


def _identity(domain, namespace, **payload):
    return CI.mint_identity(domain, namespace, payload)


def _key(document):
    return document["canonical_identity"]["payload"]["assertion"][
        "claim_key"]["canonical_identity"]


def main():
    progress("edge-record-fixture", "STARTED")
    edges = EDGE_TEST.main()
    progress("edge-record-fixture", "RETURNED")
    progress("claim-state-fixture", "STARTED")
    state_fixture = STATE_TEST.main()
    progress("claim-state-fixture", "RETURNED")
    suite = state_fixture["suite"]

    construction = edges["construction_claim"]
    equal = edges["equal_claim"]
    conflicting = edges["conflicting_claim"]
    mapping = edges["mapping_claim"]
    failed_attempt = edges["failed_attempt"]
    construction_key = edges["construction_claim_key"]
    mapping_key = edges["mapping_claim_key"]

    catalog_scope_specification = _identity(
        "autotqft.test.edge-catalog-scope-specification@v1", "XS",
        scope="all-selected-mc5-control-candidates")
    catalog_scope_input = _identity(
        "autotqft.test.edge-catalog-scope-input@v1", "XI",
        input="closed-selected-edge-run")
    run_components = {
        role: _identity(
            "autotqft.test.edge-catalog-component@v1", "XC",
            role=role, implementation="independent-exact-test-control")
        for role in (
            "availability-observer", "availability-scope-replayer",
            "edge-catalog-scope-replayer", "expected-run-replayer",
            "policy-coverage-replayer", "policy-manifest-replayer")
    }
    component_resolver = {
        row["id"]: row for row in run_components.values()
    }
    dependencies = {
        row["id"]: row for row in (
            catalog_scope_specification, catalog_scope_input)
    }

    required_edge_refs = sorted(
        [
            K2.canonical_identity_reference(construction_key),
            K2.canonical_identity_reference(mapping_key),
        ], key=CI.canonical_json)

    def catalog_scope_validator(
            specification, *, scope_inputs, required_edge_claim_keys,
            optional_edge_claim_keys, support_claim_keys, component):
        if (
                specification != catalog_scope_specification or
                scope_inputs != [catalog_scope_input] or
                required_edge_claim_keys != required_edge_refs or
                optional_edge_claim_keys != [] or
                support_claim_keys != [] or
                component != run_components["edge-catalog-scope-replayer"]):
            raise ValueError("independent selected edge scope changed")
        return {
            "schema": CATALOG.EDGE_CATALOG_SCOPE_VERDICT_SCHEMA,
            "scope_profile": "synthetic-selected-edge-run@v1",
            "outcome": "COMPLETE_EXACT_SELECTED_EDGE_KEY_SCOPE",
            "scope_specification": K2.canonical_identity_reference(
                specification),
            "scope_inputs": [
                K2.canonical_identity_reference(row) for row in scope_inputs],
            "scope_component": K2.canonical_identity_reference(component),
            "required_edge_claim_keys": required_edge_claim_keys,
            "optional_edge_claim_keys": optional_edge_claim_keys,
            "support_claim_keys": support_claim_keys,
            "scope_semantics":
                "closed_selected_run_not_universal_relation_completeness",
            "product_authority": False,
        }

    bootstrap_context = CATALOG.ValidationContext(
        claim_context=edges["claim_context"],
        edge_context=edges["edge_context"],
        gate_context=None,
        assembly_context=None,
        dependency_resolver=dependencies,
        component_resolver=component_resolver,
        scope_validators={
            "synthetic-selected-edge-run@v1": catalog_scope_validator},
    )
    progress("selected-scope-manifest", "STARTED")
    scope = CATALOG.mint_edge_catalog_scope_manifest(
        catalog_scope_specification,
        scope_profile="synthetic-selected-edge-run@v1",
        scope_component=run_components["edge-catalog-scope-replayer"],
        scope_inputs=[catalog_scope_input],
        required_edge_claim_keys=[construction_key, mapping_key],
        context=bootstrap_context)
    progress("selected-scope-manifest", "RETURNED")
    assert scope["canonical_identity"]["payload"]["scope_semantics"] == (
        "closed_selected_run_not_universal_relation_completeness")
    rejects(
        lambda: CATALOG.mint_edge_catalog_scope_manifest(
            catalog_scope_specification,
            scope_profile="synthetic-selected-edge-run@v1",
            scope_component=run_components["edge-catalog-scope-replayer"],
            scope_inputs=[catalog_scope_input],
            required_edge_claim_keys=[construction_key],
            context=bootstrap_context),
        "producer omitted one selected edge key")
    dependencies[scope["edge_catalog_scope_id"]] = scope[
        "canonical_identity"]
    scope_resolver = {
        scope["edge_catalog_scope_id"]: scope["canonical_identity"]}

    def build_closed_run(label, admitted_claims, roots):
        progress(label + "-claim-state", "STARTED")
        template = state_fixture["state_context"]
        state_context = replace(
            template,
            claim_context=edges["claim_context"],
            admission_resolver={}, admission_manifest_resolver={},
            impact_proof_resolver={}, validity_event_resolver={},
            lifecycle_event_resolver={})
        receipts = []
        receipt_resolver = {}
        for claim in admitted_claims:
            receipt = STATE.mint_admission_receipt(
                claim, suite, context=state_context)
            receipts.append(receipt)
            receipt_resolver[receipt["receipt_id"]] = receipt[
                "canonical_identity"]
        state_context = replace(
            state_context, admission_resolver=receipt_resolver)
        manifest = STATE.mint_admission_manifest(
            receipts, context=state_context)
        state_context = replace(
            state_context,
            admission_manifest_resolver={
                manifest["manifest_id"]: manifest["canonical_identity"]})
        state_fold = STATE.mint_state_fold(
            manifest, context=state_context)
        progress(label + "-claim-state", "RETURNED")

        run_spec = _identity(
            "autotqft.test.edge-catalog-run-spec@v1", "XR",
            run=label)
        output_contract = _identity(
            "autotqft.test.edge-catalog-output-contract@v1", "XO",
            contract="exact-selected-cl-as-at-closure", run=label)
        resource_catalog = _identity(
            "autotqft.test.edge-catalog-resource-set@v1", "XQ",
            catalog="closed-edge-proof-resources", run=label)
        policy_input = _identity(
            "autotqft.test.edge-catalog-policy-input@v1", "XP",
            policy="selected-edge-key-partition", run=label)
        for row in (run_spec, output_contract, resource_catalog, policy_input):
            dependencies[row["id"]] = row

        support = {}

        def expectation_validator(
                resolved_run_spec, *, output_contract, expected_roots,
                expected_logical_closure, component):
            if (
                    resolved_run_spec != run_spec or
                    output_contract != output_contract_identity or
                    component != run_components["expected-run-replayer"]):
                raise ValueError("selected edge-run expectation changed")
            return {
                "schema": GATES.EXPECTATION_VERDICT_SCHEMA,
                "expectation_profile": "synthetic-edge-run-expectation@v1",
                "outcome": "COMPLETE_EXPECTED_ITEM_COVER",
                "run_spec": K2.canonical_identity_reference(
                    resolved_run_spec),
                "output_contract": K2.canonical_identity_reference(
                    output_contract),
                "expectation_component": K2.canonical_identity_reference(
                    component),
                "expected_roots": expected_roots,
                "expected_logical_closure": expected_logical_closure,
            }

        output_contract_identity = output_contract
        gate_context = GATES.ValidationContext(
            claim_context=edges["claim_context"],
            state_context=state_context,
            dependency_resolver=dependencies,
            component_resolver=component_resolver,
            expectation_validators={
                "synthetic-edge-run-expectation@v1": expectation_validator},
            support_resolver=support,
            state_fold_resolver={
                state_fold["state_fold_id"]: state_fold[
                    "canonical_identity"]},
        )

        progress(label + "-expected-run", "STARTED")
        bundle = BUNDLES.pack_documents(roots)
        logical = BUNDLES.unpack_logical_items(bundle)
        expected_manifest = GATES.mint_expected_run_manifest(
            run_spec, output_contract, roots, logical,
            expectation_profile="synthetic-edge-run-expectation@v1",
            expectation_component=run_components["expected-run-replayer"],
            context=gate_context)
        gate_context = replace(
            gate_context,
            expected_manifest_resolver={
                expected_manifest["expected_manifest_id"]:
                    expected_manifest["canonical_identity"]},
            claim_bundle_resolver={
                bundle["bundle_id"]: bundle["canonical_identity"]})
        expected_receipt = GATES.mint_expected_run_receipt(
            expected_manifest, bundle, context=gate_context)
        progress(label + "-expected-run", "RETURNED")

        def availability_scope_validator(catalog, *, component):
            if (
                    catalog != resource_catalog or
                    component !=
                        run_components["availability-scope-replayer"]):
                raise ValueError("edge availability scope changed")
            return {
                "schema": GATES.AVAILABILITY_SCOPE_VERDICT_SCHEMA,
                "scope_profile": "synthetic-edge-resource-closure@v1",
                "outcome": "CLOSED_RESOURCE_CATALOG",
                "resource_catalog": K2.canonical_identity_reference(catalog),
                "scope_component": K2.canonical_identity_reference(component),
                "product_authority": False,
            }

        expected_resources = {
            claim["claim_id"]: [GATES.availability_resource(
                "complete-edge-claim-proof-closure",
                claim["canonical_identity"]["payload"]["assurance_bundle"])]
            for claim in admitted_claims
        }
        availability_scope = None

        def availability_validator(
                claim, *, availability_scope, to_state, resource_inventory,
                resolved_support, component):
            if (
                    availability_scope !=
                        availability_scope_identity or
                    resource_inventory != expected_resources[claim["id"]] or
                    component != run_components["availability-observer"] or
                    not resolved_support or to_state != "AVAILABLE"):
                raise ValueError("edge availability replay changed")
            return {
                "schema": GATES.AVAILABILITY_VERDICT_SCHEMA,
                "validator_profile": "synthetic-edge-availability@v1",
                "outcome": "VALID",
                "target_claim": K2.canonical_identity_reference(claim),
                "availability_scope": K2.canonical_identity_reference(
                    availability_scope),
                "to_state": to_state,
                "resource_inventory": resource_inventory,
                "validated_support": [
                    K2.canonical_identity_reference(row)
                    for row in resolved_support],
                "validator_component": K2.canonical_identity_reference(
                    component),
                "scientific_validity_effect": "NONE",
            }

        gate_context = replace(
            gate_context,
            availability_scope_validators={
                "synthetic-edge-resource-closure@v1":
                    availability_scope_validator},
            availability_validators={
                "synthetic-edge-availability@v1": availability_validator})
        progress(label + "-availability", "STARTED")
        availability_scope = GATES.mint_availability_scope(
            resource_catalog,
            scope_profile="synthetic-edge-resource-closure@v1",
            scope_component=run_components["availability-scope-replayer"],
            context=gate_context)
        availability_scope_identity = availability_scope[
            "canonical_identity"]
        gate_context = replace(
            gate_context,
            availability_scope_resolver={
                availability_scope["availability_scope_id"]:
                    availability_scope_identity})
        availability_documents = []
        availability_events = {}
        for claim in admitted_claims:
            observation = _identity(
                "autotqft.test.edge-catalog-availability-observation@v1",
                "XA", claim_id=claim["claim_id"], run=label)
            support[observation["id"]] = observation
            assertion = GATES.prepare_availability_transition(
                claim, availability_scope, None, "AVAILABLE",
                validator_profile="synthetic-edge-availability@v1",
                validator_component=run_components["availability-observer"],
                resource_inventory=expected_resources[claim["claim_id"]],
                support=[observation], context=gate_context)
            event = GATES.mint_availability_event(
                assertion, context=gate_context)
            availability_documents.append(event)
            availability_events[event["event_id"]] = event[
                "canonical_identity"]
        gate_context = replace(
            gate_context, availability_event_resolver=availability_events,
            support_resolver=support)
        availability_fold = GATES.mint_availability_fold(
            state_fold, availability_scope,
            availability_events=availability_documents,
            context=gate_context)
        progress(label + "-availability", "RETURNED")

        required_policy_refs = required_edge_refs

        def policy_manifest_validator(
                target, *, validation_suite, required_claim_keys,
                optional_claim_keys, policy_inputs, component):
            if (
                    target != scope["canonical_identity"] or
                    validation_suite != suite["canonical_identity"] or
                    required_claim_keys != required_policy_refs or
                    optional_claim_keys != [] or
                    policy_inputs != [policy_input] or
                    component != run_components["policy-manifest-replayer"]):
                raise ValueError("edge-catalog current policy changed")
            return {
                "schema": GATES.POLICY_MANIFEST_VERDICT_SCHEMA,
                "policy_profile": "synthetic-edge-catalog-policy@v1",
                "outcome": "COMPLETE_CURRENT_POLICY_SCOPE",
                "target_object": K2.canonical_identity_reference(target),
                "validation_suite": K2.canonical_identity_reference(
                    validation_suite),
                "required_claim_keys": required_claim_keys,
                "optional_claim_keys": optional_claim_keys,
                "policy_inputs": [
                    K2.canonical_identity_reference(row)
                    for row in policy_inputs],
                "policy_component": K2.canonical_identity_reference(
                    component),
                "product_authority": False,
            }

        policy = None

        def policy_coverage_validator(
                claim, *, policy_manifest, to_state, resolved_support,
                component):
            if (
                    policy_manifest != policy_identity or
                    component != run_components["policy-coverage-replayer"] or
                    not resolved_support or to_state != "COVERED"):
                raise ValueError("edge-catalog policy coverage changed")
            return {
                "schema": GATES.POLICY_VERDICT_SCHEMA,
                "validator_profile": "synthetic-edge-policy-coverage@v1",
                "outcome": "VALID",
                "target_claim": K2.canonical_identity_reference(claim),
                "policy_manifest": K2.canonical_identity_reference(
                    policy_manifest),
                "to_state": to_state,
                "validated_support": [
                    K2.canonical_identity_reference(row)
                    for row in resolved_support],
                "validator_component": K2.canonical_identity_reference(
                    component),
                "scientific_validity_effect": "NONE",
            }

        gate_context = replace(
            gate_context,
            policy_manifest_validators={
                "synthetic-edge-catalog-policy@v1":
                    policy_manifest_validator},
            policy_coverage_validators={
                "synthetic-edge-policy-coverage@v1":
                    policy_coverage_validator})
        progress(label + "-policy", "STARTED")
        policy = GATES.mint_policy_manifest(
            scope["canonical_identity"], suite,
            policy_profile="synthetic-edge-catalog-policy@v1",
            policy_component=run_components["policy-manifest-replayer"],
            policy_inputs=[policy_input],
            required_claim_keys=[construction_key, mapping_key],
            context=gate_context)
        policy_identity = policy["canonical_identity"]
        gate_context = replace(
            gate_context,
            policy_manifest_resolver={
                policy["policy_manifest_id"]: policy_identity})
        policy_documents = []
        policy_events = {}
        for claim in admitted_claims:
            observation = _identity(
                "autotqft.test.edge-catalog-policy-observation@v1", "XY",
                claim_id=claim["claim_id"], run=label)
            support[observation["id"]] = observation
            assertion = GATES.prepare_policy_coverage_transition(
                claim, policy, None, "COVERED",
                validator_profile="synthetic-edge-policy-coverage@v1",
                validator_component=run_components[
                    "policy-coverage-replayer"],
                support=[observation], context=gate_context)
            event = GATES.mint_policy_coverage_event(
                assertion, context=gate_context)
            policy_documents.append(event)
            policy_events[event["event_id"]] = event["canonical_identity"]
        gate_context = replace(
            gate_context, policy_event_resolver=policy_events,
            support_resolver=support)
        policy_fold = GATES.mint_policy_coverage_fold(
            state_fold, policy, policy_coverage_events=policy_documents,
            context=gate_context)
        progress(label + "-policy", "RETURNED")
        progress(label + "-conflict-fold", "STARTED")
        assembly_context = ASSEMBLY.ValidationContext(
            gate_context=gate_context,
            dependency_resolver=dependencies,
            component_resolver=component_resolver)
        conflict_report = ASSEMBLY.mint_current_claim_conflict_report(
            policy_fold, context=assembly_context)
        progress(label + "-conflict-fold", "RETURNED")
        return {
            "state_fold": state_fold,
            "availability_fold": availability_fold,
            "policy_fold": policy_fold,
            "conflict_report": conflict_report,
            "expected_receipt": expected_receipt,
            "gate_context": gate_context,
            "assembly_context": assembly_context,
        }

    # The physical bundle does not infer the complete admitted set from an
    # ``augments`` reference: every selected logical record is item-accounted
    # explicitly at the run boundary.
    good_roots = [construction, equal, mapping, failed_attempt]
    good = build_closed_run(
        "good-global-edge-run", [construction, equal, mapping], good_roots)
    good_context = replace(
        bootstrap_context,
        gate_context=good["gate_context"],
        assembly_context=good["assembly_context"],
        edge_catalog_scope_resolver=scope_resolver)
    progress("good-revision-and-writer", "STARTED")
    revision = CATALOG.mint_edge_catalog_revision(
        scope,
        claim_state_fold=good["state_fold"],
        availability_fold=good["availability_fold"],
        policy_fold=good["policy_fold"],
        conflict_report=good["conflict_report"],
        expected_run_receipts=[good["expected_receipt"]],
        context=good_context)
    revision_body = revision["canonical_identity"]["payload"]
    assert revision_body["accounting"]["product_current_edge_count"] == 2
    assert revision_body["accounting"][
        "validation_annex_current_edge_count"] == 1
    assert revision_body["accounting"]["attempt_count"] == 1
    assert {row["id"] for row in revision_body["product_current_edges"]} == {
        construction["claim_id"], equal["claim_id"]}
    assert {row["id"] for row in revision_body[
        "validation_annex_current_edges"]} == {mapping["claim_id"]}
    assert revision_body["product_current_edge_catalog_established"] is False

    writer = CATALOG.mint_edge_catalog_writer_proposal(
        scope, [revision], context=good_context)
    writer_body = writer["canonical_identity"]["payload"]
    assert writer_body["global_active_head_outcome"] == (
        "EXACTLY_ONE_ACTIVE_EDGE_CATALOG_REVISION")
    assert writer_body["external_annex_product_leakage_count"] == 0
    assert writer_body["writer_decision"] == "NO_WRITE_PROPOSAL_ONLY"
    progress("good-revision-and-writer", "RETURNED")

    # An independently admitted unequal output for the same construction key
    # reaches the same global fold and blocks the catalog, irrespective of any
    # output-spine anchoring choice.
    conflict_roots = [
        construction, equal, conflicting, mapping, failed_attempt]
    conflict = build_closed_run(
        "conflicting-global-edge-run",
        [construction, equal, conflicting, mapping], conflict_roots)
    assert conflict["conflict_report"]["canonical_identity"]["payload"][
        "conflict_outcome"] == "CONFLICTS_PRESENT"
    conflict_context = replace(
        bootstrap_context,
        gate_context=conflict["gate_context"],
        assembly_context=conflict["assembly_context"],
        edge_catalog_scope_resolver=scope_resolver)
    progress("conflict-revision-rejection", "STARTED")
    rejects(
        lambda: CATALOG.mint_edge_catalog_revision(
            scope,
            claim_state_fold=conflict["state_fold"],
            availability_fold=conflict["availability_fold"],
            policy_fold=conflict["policy_fold"],
            conflict_report=conflict["conflict_report"],
            expected_run_receipts=[conflict["expected_receipt"]],
            context=conflict_context),
        "same edge key with unequal outputs escaped through different spines")
    progress("conflict-revision-rejection", "RETURNED")

    # Two independently valid unsuperseded global revisions are ambiguous.
    second = build_closed_run(
        "second-good-global-edge-run",
        [construction, equal, mapping], good_roots)
    second_context = replace(
        bootstrap_context,
        gate_context=second["gate_context"],
        assembly_context=second["assembly_context"],
        edge_catalog_scope_resolver=scope_resolver)
    progress("revision-lineage-controls", "STARTED")
    second_revision = CATALOG.mint_edge_catalog_revision(
        scope,
        claim_state_fold=second["state_fold"],
        availability_fold=second["availability_fold"],
        policy_fold=second["policy_fold"],
        conflict_report=second["conflict_report"],
        expected_run_receipts=[second["expected_receipt"]],
        context=second_context)
    two_head_context = replace(
        second_context,
        revision_validation_context_resolver={
            revision["edge_catalog_revision_id"]: good_context,
            second_revision["edge_catalog_revision_id"]: second_context,
        })
    rejects(
        lambda: CATALOG.mint_edge_catalog_writer_proposal(
            scope, [revision, second_revision], context=two_head_context),
        "writer accepted two global active edge-catalog heads")
    predecessor_context = replace(
        second_context,
        edge_catalog_revision_resolver={
            revision["edge_catalog_revision_id"]:
                revision["canonical_identity"]},
        revision_validation_context_resolver={
            revision["edge_catalog_revision_id"]: good_context})
    successor = CATALOG.mint_edge_catalog_revision(
        scope,
        claim_state_fold=second["state_fold"],
        availability_fold=second["availability_fold"],
        policy_fold=second["policy_fold"],
        conflict_report=second["conflict_report"],
        expected_run_receipts=[second["expected_receipt"]],
        supersedes=[revision], context=predecessor_context)
    successor_context = replace(
        second_context,
        edge_catalog_revision_resolver={
            revision["edge_catalog_revision_id"]:
                revision["canonical_identity"],
            successor["edge_catalog_revision_id"]:
                successor["canonical_identity"],
        },
        revision_validation_context_resolver={
            revision["edge_catalog_revision_id"]: good_context,
            successor["edge_catalog_revision_id"]: second_context,
        })
    CATALOG.mint_edge_catalog_writer_proposal(
        scope, [revision, successor], context=successor_context)
    progress("revision-lineage-controls", "RETURNED")

    progress("writer-tamper-and-schema-controls", "STARTED")
    tampered_body = copy.deepcopy(writer_body)
    tampered_body["external_annex_product_leakage_count"] = 1
    tampered = CI.mint_identity(
        writer["canonical_identity"]["domain"],
        writer["canonical_identity"]["namespace"], tampered_body)
    rejects(
        lambda: CATALOG.validate_edge_catalog_writer_proposal({
            "schema": CATALOG.EDGE_CATALOG_WRITER_SCHEMA,
            "edge_catalog_writer_proposal_id": tampered["id"],
            "canonical_identity": tampered,
        }, good_context),
        "external validation-annex edge leaked into product")

    schema = json.load(open(os.path.join(
        os.path.dirname(__file__), "schemas",
        "atlas_edge_catalog_v1_proposal.schema.json"), encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    for document in (scope, revision, writer):
        jsonschema.validate(document, schema)
    assert set(CATALOG.registered_domains()) == {
        "atlas_edge_catalog_revision",
        "scientific_edge_catalog_scope_manifest",
        "scientific_edge_catalog_writer_proposal",
    }
    progress("writer-tamper-and-schema-controls", "RETURNED")
    print(
        "atlas_edge_catalog_test: complete selected-run key accounting, "
        "global cross-spine edge conflicts, retained equal proofs, strict "
        "product/annex partition, one global active head, and nonmutating "
        "writer controls pass")


if __name__ == "__main__":
    main()
