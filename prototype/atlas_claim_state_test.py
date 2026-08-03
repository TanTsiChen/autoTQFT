"""Adversarial controls for proposal-only MC-4 claim state folds."""

import copy
import json
import os
from dataclasses import replace

import jsonschema

import atlas_claim_contract_registry as CONTRACTS
import atlas_claim_record as CLAIMS
import atlas_claim_state as STATE
import canonical_identity as CI
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (
            ValueError, jsonschema.ValidationError,
            CLAIMS.ProposalRecordConflict, STATE.ClaimStateConflict):
        return
    raise AssertionError("invalid Atlas claim state accepted: " + label)


def _identity(domain, namespace, **payload):
    return CI.mint_identity(domain, namespace, payload)


def _legacy_dependency_edge_reference(claims):
    """Frozen pre-engine algorithm for byte-exact differential control."""
    rows = []
    for dependent in claims.values():
        assertion = dependent["payload"]["assertion"]
        references = [
            *[("required_profile", row["claim"])
              for row in assertion["required_profile_claims"]],
            *[("premise", row) for row in assertion["premise_claims"]],
        ]
        for role, reference in references:
            dependency = reference["canonical_identity"]
            rows.append({
                "schema": STATE.DEPENDENCY_EDGE_SCHEMA,
                "role": role,
                "dependency_claim": K2.canonical_identity_reference(
                    dependency),
                "dependent_claim": K2.canonical_identity_reference(
                    dependent),
            })
    rows.sort(key=CI.canonical_json)
    return rows


def main():
    subjects = {}
    claims = {}
    dependencies = {}
    evidence_bytes = {}

    subject = _identity(
        "autotqft.test.claim-state-subject@v1", "TS",
        subject_kind="based_ring", name="state-ring")
    subjects[subject["id"]] = subject
    method = _identity(
        "autotqft.test.claim-state-method@v1", "TM",
        method="independent-exact-state-control")
    dependencies[method["id"]] = method

    def subject_validator(identity, *, subject_kind):
        if identity["payload"]["subject_kind"] != subject_kind:
            raise ValueError("synthetic claim-state subject kind changed")
        return {
            "schema": CLAIMS.SUBJECT_VERDICT_SCHEMA,
            "subject_kind": subject_kind,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    def dependency_validator(identity, *, role):
        if role != "method" or identity["id"] != method["id"]:
            raise ValueError("synthetic claim-state method changed")
        return {
            "schema": CLAIMS.DEPENDENCY_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    def primary_artifact_validator(
            identity, *, artifact_profile, artifact_binding):
        payload = identity["payload"]
        if (
                payload.get("schema") != "synthetic-state-primary-artifact@v1" or
                payload.get("artifact_profile") != artifact_profile or
                artifact_binding["id"] != artifact_profile):
            raise ValueError("synthetic state primary artifact changed")
        return {
            "schema": CLAIMS.PRIMARY_ARTIFACT_VERDICT_SCHEMA,
            "artifact_profile": artifact_profile,
            "artifact_subject_kind": artifact_binding["subject_kind"],
            "artifact_subject": payload["artifact_subject"],
            "outcome": "VALID",
            "validated_identity": identity,
        }

    def proposition_validator(section, proposition_id):
        def validate(assertion):
            return {
                "schema": CLAIMS.PROPOSITION_VERDICT_SCHEMA,
                "section": section,
                "proposition_id": proposition_id,
                "outcome": "VALID",
                "validated_assertion": assertion,
            }
        return validate

    def parse_exact(raw, *, artifact_profile):
        if artifact_profile != "exact-state-proof-package@v1":
            raise ValueError("synthetic state evidence profile changed")
        return CI.loads_exact_json(raw.decode("utf-8"))

    claim_context = CLAIMS.ValidationContext(
        subject_resolver=subjects,
        subject_validators={"based_ring": subject_validator},
        dependency_resolver=dependencies,
        dependency_validators={method["domain"]: dependency_validator},
        artifact_loaders={
            "claim-bundle-relative-artifact@v1":
                lambda path: evidence_bytes[path],
        },
        artifact_parsers={"exact-json-parser@v1": parse_exact},
        evidence_replayers={"exact-assertion-replay@v1": lambda value: value},
        proposition_validators={
            ("core_data", "rank"):
                proposition_validator("core_data", "rank"),
            ("core_predicates", "commutative_grothendieck_ring"):
                proposition_validator(
                    "core_predicates", "commutative_grothendieck_ring"),
            ("core_predicates", "all_simples_self_dual"):
                proposition_validator(
                    "core_predicates", "all_simples_self_dual"),
        },
        assessment_validators={},
        primary_artifact_validators={
            "n_coordinates": primary_artifact_validator},
        claim_resolver=claims,
    )

    artifact_profile = CLAIMS.artifact_identity_profile("n_coordinates")
    n_artifact = CI.mint_identity(
        artifact_profile["domain"], artifact_profile["namespace"], {
            "schema": "synthetic-state-primary-artifact@v1",
            "artifact_profile": "n_coordinates",
            "artifact_subject": K2.canonical_identity_reference(subject),
            "presentation": "complete-exact-n",
        })
    dependencies[n_artifact["id"]] = n_artifact

    evidence_index = 0

    def proof_bundle(assertion):
        nonlocal evidence_index
        evidence_index += 1
        path = "atlas-claim-state/evidence-%02d.json" % evidence_index
        verdict = {
            "schema": CLAIMS.EVIDENCE_REPLAY_VERDICT_SCHEMA,
            "locator_profile": "claim-bundle-relative-artifact@v1",
            "artifact_profile": "exact-state-proof-package@v1",
            "parser_profile": "exact-json-parser@v1",
            "replay_validator_profile": "exact-assertion-replay@v1",
            "asserted_outcome": "PROVED_EXACT_VALUE",
            "replay_target": CLAIMS.evidence_replay_target(assertion),
        }
        raw = CI.canonical_bytes(verdict)
        evidence_bytes[path] = raw
        evidence = CLAIMS.canonical_evidence_reference(
            path, raw,
            locator_profile="claim-bundle-relative-artifact@v1",
            artifact_profile="exact-state-proof-package@v1",
            parser_profile="exact-json-parser@v1",
            replay_validator_profile="exact-assertion-replay@v1",
            asserted_outcome="PROVED_EXACT_VALUE")
        return CLAIMS.mint_assurance_bundle(
            assertion, [evidence], context=claim_context)

    def claim(section, proposition_id, exact_value, *, premises=()):
        key = CLAIMS.mint_claim_key(
            subject, "based_ring", section, proposition_id,
            equivalence_profile="synthetic-based-ring-equivalence@v1",
            context=claim_context)
        assertion = CLAIMS.prepare_claim_assertion(
            key, exact_value,
            method_identity=method,
            required_profile_claims={},
            premise_claims=premises,
            primary_artifacts=[n_artifact],
            context=claim_context)
        document = CLAIMS.mint_claim_record(
            assertion, proof_bundle(assertion), context=claim_context)
        identity = document["canonical_identity"]
        claims[identity["id"]] = identity
        return document

    rank = claim("core_data", "rank", 1)
    commutative = claim(
        "core_predicates", "commutative_grothendieck_ring", True,
        premises=[rank])
    legacy_graph_fixture = {
        value["claim_id"]: value["canonical_identity"]
        for value in (rank, commutative)}
    assert STATE._claim_dependency_edges(legacy_graph_fixture) == (
        _legacy_dependency_edge_reference(legacy_graph_fixture))

    components = {}
    for role in STATE.validation_suite_roles():
        identity = _identity(
            "autotqft.test.claim-state-validator-component@v1", "VC",
            role=role, implementation="exact-test-control")
        components[identity["id"]] = identity
    component_bindings = {
        identity["payload"]["role"]: identity
        for identity in components.values()
    }

    def component_validator(identity, *, role):
        if identity["payload"]["role"] != role:
            raise ValueError("validator component role changed")
        return {
            "schema": STATE.VALIDATOR_COMPONENT_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_component": identity,
        }

    def admission_validator(
            claim_identity, *, assurance_bundle, validation_suite):
        return {
            "schema": STATE.ADMISSION_VERDICT_SCHEMA,
            "claim": K2.canonical_identity_reference(claim_identity),
            "assurance_bundle":
                K2.canonical_identity_reference(assurance_bundle),
            "validation_suite":
                K2.canonical_identity_reference(validation_suite),
            "outcome": "PROPOSAL_VALIDATED_NOT_RELEASED",
            "product_authority": False,
        }

    def validity_cause_validator(assertion, *, resolved_support):
        return {
            "schema": STATE.VALIDITY_CAUSE_VERDICT_SCHEMA,
            "reason_profile": assertion["cause"]["reason_profile"],
            "outcome": "VALID",
            "validated_assertion": assertion,
            "validated_support": [
                K2.canonical_identity_reference(value)
                for value in resolved_support
            ],
            "scientific_validity_effect": "EXPLICIT_TRANSITION_ONLY",
        }

    def lifecycle_cause_validator(assertion, *, resolved_support):
        return {
            "schema": STATE.LIFECYCLE_CAUSE_VERDICT_SCHEMA,
            "reason_profile": assertion["cause"]["reason_profile"],
            "outcome": "VALID",
            "validated_assertion": assertion,
            "validated_support": [
                K2.canonical_identity_reference(value)
                for value in resolved_support
            ],
            "scientific_validity_effect": "NONE",
        }

    support = {}
    state_context = STATE.ValidationContext(
        claim_context=claim_context,
        component_resolver=components,
        component_validators={
            role: component_validator for role in STATE.validation_suite_roles()
        },
        admission_validator=admission_validator,
        support_resolver=support,
        validity_cause_validators={
            "exact-evidence-path-invalidation@v1": validity_cause_validator,
            "exact-evidence-path-revalidation@v1": validity_cause_validator,
            "operational-timeout@v1": validity_cause_validator,
            "temporary-review@v1": validity_cause_validator,
        },
        lifecycle_cause_validators={
            "explicit-curatorial-retraction@v1": lifecycle_cause_validator},
    )

    suite = STATE.mint_validation_suite(
        component_bindings, context=state_context)
    suites = {suite["validation_suite_id"]: suite["canonical_identity"]}
    state_context = replace(state_context, validation_suite_resolver=suites)

    rank_receipt = STATE.mint_admission_receipt(
        rank, suite, context=state_context)
    commutative_receipt = STATE.mint_admission_receipt(
        commutative, suite, context=state_context)
    receipts = {
        row["receipt_id"]: row["canonical_identity"]
        for row in (rank_receipt, commutative_receipt)
    }
    state_context = replace(state_context, admission_resolver=receipts)
    manifest_two = STATE.mint_admission_manifest(
        [rank_receipt, commutative_receipt], context=state_context)
    manifests = {
        manifest_two["manifest_id"]: manifest_two["canonical_identity"]}
    state_context = replace(
        state_context, admission_manifest_resolver=manifests,
        impact_proof_resolver={}, validity_event_resolver={},
        lifecycle_event_resolver={})

    baseline = STATE.mint_state_fold(manifest_two, context=state_context)
    baseline_rows = {
        row["claim"]["id"]: row
        for row in baseline["canonical_identity"]["payload"]["claim_states"]
    }
    assert all(
        row["effective_validity"] == "VALID"
        for row in baseline_rows.values())
    assert all(row["lifecycle_state"] == "ACTIVE" for row in baseline_rows.values())
    assert baseline["canonical_identity"][
        "payload"]["released_admission_established"] is False
    assert baseline["canonical_identity"][
        "payload"]["product_current_validity_established"] is False

    lifecycle_support = _identity(
        "autotqft.test.claim-state-curatorial-support@v1", "TSU",
        conclusion="retract-from-current-display-without-validity-effect")
    support[lifecycle_support["id"]] = lifecycle_support
    retract_assertion = STATE.prepare_lifecycle_transition(
        commutative, commutative_receipt, "RETRACTED",
        reason_profile="explicit-curatorial-retraction@v1",
        support=[lifecycle_support], context=state_context)
    retract_event = STATE.mint_lifecycle_event(
        retract_assertion, context=state_context)
    lifecycle_events = {
        retract_event["event_id"]: retract_event["canonical_identity"]}
    state_context = replace(
        state_context, lifecycle_event_resolver=lifecycle_events)
    retracted_fold = STATE.mint_state_fold(
        manifest_two, lifecycle_events=[retract_event], context=state_context)
    retracted_rows = {
        row["claim"]["id"]: row
        for row in retracted_fold["canonical_identity"]["payload"][
            "claim_states"]
    }
    commutative_id = commutative["claim_id"]
    assert retracted_rows[commutative_id]["lifecycle_state"] == "RETRACTED"
    assert retracted_rows[commutative_id]["effective_validity"] == "VALID"

    invalidation_support = _identity(
        "autotqft.test.claim-state-proof@v1", "TP",
        conclusion="rank-proof-evidence-path-invalid")
    support[invalidation_support["id"]] = invalidation_support
    invalidation = STATE.prepare_validity_transition(
        rank, rank_receipt, "INVALIDATED",
        reason_profile="exact-evidence-path-invalidation@v1",
        support=[invalidation_support], context=state_context)
    impact_two = STATE.mint_dependency_impact_proof(
        invalidation, manifest_two, context=state_context)
    impacts = {impact_two["impact_proof_id"]: impact_two["canonical_identity"]}
    state_context = replace(state_context, impact_proof_resolver=impacts)
    invalidation_event = STATE.mint_validity_event(
        invalidation, impact_two, context=state_context)
    validity_events = {
        invalidation_event["event_id"]:
            invalidation_event["canonical_identity"]}
    state_context = replace(
        state_context, validity_event_resolver=validity_events)
    invalid_fold = STATE.mint_state_fold(
        manifest_two,
        validity_events=[invalidation_event],
        lifecycle_events=[retract_event],
        context=state_context)
    invalid_rows = {
        row["claim"]["id"]: row
        for row in invalid_fold["canonical_identity"]["payload"]["claim_states"]
    }
    rank_id = rank["claim_id"]
    assert invalid_rows[rank_id]["direct_validity"] == "INVALIDATED"
    assert invalid_rows[commutative_id]["direct_validity"] == "VALID"
    assert invalid_rows[commutative_id]["effective_validity"] == "INVALIDATED"
    assert invalid_rows[commutative_id]["effective_validity_basis"] == (
        "DEPENDENCY_INVALIDATION")
    assert invalid_rows[commutative_id]["lifecycle_state"] == "RETRACTED"

    # A later admitted dependent cannot escape an older event's original
    # impact universe.  The current fold requires a newly recomputed proof.
    self_dual = claim(
        "core_predicates", "all_simples_self_dual", True,
        premises=[commutative])
    self_dual_receipt = STATE.mint_admission_receipt(
        self_dual, suite, context=state_context)
    receipts[self_dual_receipt["receipt_id"]] = (
        self_dual_receipt["canonical_identity"])
    state_context = replace(state_context, admission_resolver=receipts)
    manifest_three = STATE.mint_admission_manifest(
        [rank_receipt, commutative_receipt, self_dual_receipt],
        extends=[manifest_two],
        context=state_context)
    manifests[manifest_three["manifest_id"]] = manifest_three[
        "canonical_identity"]
    state_context = replace(
        state_context, admission_manifest_resolver=manifests)
    rejects(
        lambda: STATE.mint_admission_manifest(
            [rank_receipt], extends=[manifest_two], context=state_context),
        "admission-manifest lineage removed a prior receipt")
    rejects(
        lambda: STATE.mint_state_fold(
            manifest_three,
            validity_events=[invalidation_event],
            lifecycle_events=[retract_event],
            context=state_context),
        "older impact proof omitted a newly admitted dependent")
    impact_three = STATE.mint_dependency_impact_proof(
        invalidation, manifest_three, context=state_context)
    impacts[impact_three["impact_proof_id"]] = impact_three[
        "canonical_identity"]
    state_context = replace(state_context, impact_proof_resolver=impacts)
    expanded_fold = STATE.mint_state_fold(
        manifest_three,
        validity_events=[invalidation_event],
        lifecycle_events=[retract_event],
        current_impact_proofs=[impact_three],
        context=state_context)
    expanded_rows = {
        row["claim"]["id"]: row
        for row in expanded_fold["canonical_identity"]["payload"]["claim_states"]
    }
    assert expanded_rows[self_dual["claim_id"]][
        "effective_validity"] == "INVALIDATED"
    assert impact_two["canonical_identity"]["payload"]["affected_count"] == 1
    assert impact_three["canonical_identity"]["payload"]["affected_count"] == 2

    # Exact revalidation is another explicit event.  It restores dependency
    # support; the unrelated lifecycle retraction remains visible.
    revalidation_support = _identity(
        "autotqft.test.claim-state-proof@v1", "TP",
        conclusion="rank-proof-evidence-path-restored")
    support[revalidation_support["id"]] = revalidation_support
    revalidation = STATE.prepare_validity_transition(
        rank, invalidation_event, "VALID",
        reason_profile="exact-evidence-path-revalidation@v1",
        support=[revalidation_support], context=state_context)
    revalidation_impact = STATE.mint_dependency_impact_proof(
        revalidation, manifest_three, context=state_context)
    impacts[revalidation_impact["impact_proof_id"]] = (
        revalidation_impact["canonical_identity"])
    state_context = replace(state_context, impact_proof_resolver=impacts)
    revalidation_event = STATE.mint_validity_event(
        revalidation, revalidation_impact, context=state_context)
    validity_events[revalidation_event["event_id"]] = (
        revalidation_event["canonical_identity"])
    state_context = replace(
        state_context, validity_event_resolver=validity_events)
    restored_fold = STATE.mint_state_fold(
        manifest_three,
        validity_events=[invalidation_event, revalidation_event],
        lifecycle_events=[retract_event],
        context=state_context)
    restored_rows = {
        row["claim"]["id"]: row
        for row in restored_fold["canonical_identity"]["payload"]["claim_states"]
    }
    assert all(
        row["effective_validity"] == "VALID"
        for row in restored_rows.values())
    assert restored_rows[commutative_id]["lifecycle_state"] == "RETRACTED"

    rejects(
        lambda: STATE.prepare_validity_transition(
            rank, rank_receipt, "VALID",
            reason_profile="temporary-review@v1",
            support=[invalidation_support], context=state_context),
        "no-op validity transition")

    contract_registry, _raw = CONTRACTS.load_registry(
        expected_semantic_sha256=CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    attempt_profile = CONTRACTS.identity_profile(
        contract_registry, "scientific_attempt_record")
    timeout = CI.mint_identity(
        attempt_profile["domain"], attempt_profile["namespace"], {
            "schema": CLAIMS.ATTEMPT_BODY_SCHEMA,
            "outcome": "TIMEOUT",
        })
    support[timeout["id"]] = timeout
    rejects(
        lambda: STATE.prepare_validity_transition(
            commutative, commutative_receipt, "INVALIDATED",
            reason_profile="operational-timeout@v1",
            support=[timeout], context=state_context),
        "operational timeout invalidated a scientific claim")

    sibling_support = _identity(
        "autotqft.test.claim-state-proof@v1", "TP",
        conclusion="rank-proof-needs-review")
    support[sibling_support["id"]] = sibling_support
    sibling_assertion = STATE.prepare_validity_transition(
        rank, invalidation_event, "UNDER_REVIEW",
        reason_profile="temporary-review@v1",
        support=[sibling_support], context=state_context)
    sibling_impact = STATE.mint_dependency_impact_proof(
        sibling_assertion, manifest_three, context=state_context)
    impacts[sibling_impact["impact_proof_id"]] = sibling_impact[
        "canonical_identity"]
    state_context = replace(state_context, impact_proof_resolver=impacts)
    sibling_event = STATE.mint_validity_event(
        sibling_assertion, sibling_impact, context=state_context)
    validity_events[sibling_event["event_id"]] = sibling_event[
        "canonical_identity"]
    state_context = replace(
        state_context, validity_event_resolver=validity_events)
    rejects(
        lambda: STATE.mint_state_fold(
            manifest_three,
            validity_events=[
                invalidation_event, revalidation_event, sibling_event],
            lifecycle_events=[retract_event],
            context=state_context),
        "sibling validity-event heads")

    tampered_body = copy.deepcopy(impact_two["canonical_identity"]["payload"])
    tampered_body["affected_claims"] = []
    tampered_body["affected_count"] = 0
    tampered_body["affected_accounting_sha256"] = __import__(
        "hashlib").sha256(CI.canonical_bytes([])).hexdigest()
    tampered_identity = CI.mint_identity(
        impact_two["canonical_identity"]["domain"],
        impact_two["canonical_identity"]["namespace"], tampered_body)
    tampered_document = {
        "schema": STATE.DEPENDENCY_IMPACT_SCHEMA,
        "impact_proof_id": tampered_identity["id"],
        "canonical_identity": tampered_identity,
    }
    rejects(
        lambda: STATE.validate_dependency_impact_proof(
            tampered_document, state_context),
        "self-consistent accounting omitted a real dependent")

    changed_lifecycle_body = copy.deepcopy(
        retract_event["canonical_identity"]["payload"])
    changed_lifecycle_body["assertion"]["scientific_validity_effect"] = (
        "INVALIDATED")
    changed_lifecycle_identity = CI.mint_identity(
        retract_event["canonical_identity"]["domain"],
        retract_event["canonical_identity"]["namespace"],
        changed_lifecycle_body)
    changed_lifecycle_document = {
        "schema": STATE.LIFECYCLE_EVENT_SCHEMA,
        "event_id": changed_lifecycle_identity["id"],
        "canonical_identity": changed_lifecycle_identity,
    }
    rejects(
        lambda: STATE.validate_lifecycle_event(
            changed_lifecycle_document, state_context),
        "lifecycle retraction changed scientific validity")

    schema = json.load(open(os.path.join(
        os.path.dirname(__file__), "schemas",
        "atlas_claim_state_v1_proposal.schema.json")))
    for document in (
            suite, rank_receipt, manifest_three, impact_three,
            invalidation_event, retract_event, restored_fold):
        jsonschema.validate(document, schema)

    assert set(STATE.registered_domains()) == {
        "scientific_claim_admission_manifest",
        "scientific_claim_admission_receipt",
        "scientific_claim_dependency_impact_proof",
        "scientific_claim_lifecycle_event",
        "scientific_claim_state_fold",
        "scientific_claim_validation_suite_manifest",
        "scientific_claim_validity_event",
    }
    print(
        "atlas_claim_state_test: exact proposal admission baseline, closed "
        "dependency manifests, current-universe impact recomputation, explicit "
        "validity chains, lifecycle independence, sibling/no-op rejection, "
        "and non-authority controls pass")
    return {
        "subject": subject,
        "method": method,
        "n_artifact": n_artifact,
        "rank": rank,
        "commutative": commutative,
        "self_dual": self_dual,
        "suite": suite,
        "manifest": manifest_three,
        "state_fold": restored_fold,
        "claim_context": claim_context,
        "state_context": state_context,
        "claims": claims,
        "dependencies": dependencies,
        "components": components,
        "support": support,
        "proof_bundle_factory": proof_bundle,
    }


if __name__ == "__main__":
    main()
