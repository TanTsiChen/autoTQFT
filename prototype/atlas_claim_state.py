"""Proposal-only MC-4 admission, validity, dependency, and lifecycle state.

This module closes a mechanism boundary; it does not admit product data.  A
proposal admission receipt binds one exact v2 scientific claim record, its
assurance bundle, and one exact validation-suite manifest.  A closed admission
manifest accounts every receipt and is closed under the claim-to-claim proof
dependencies carried by required-profile and premise references.

Validity and lifecycle are independent append-only event chains.  No event is
not a validity baseline: the exact admission receipt supplies the baseline.
Validity transitions reject no-ops and sibling heads, require typed support,
and bind a complete dependency-impact proof relative to an exact admission
manifest.  A later state fold recomputes impact against its current manifest,
so newly admitted dependents cannot escape an older invalidation.  Lifecycle
retraction is reported but never changes scientific validity.  Nominal claim
supersession and operational outcomes have no implicit invalidation authority.

All validators and identities below remain proposal-only.  Released,
content-bound validators and the guarded writer are separate obligations.
"""

import copy
import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

import atlas_claim_contract_registry as CONTRACTS
import atlas_claim_record as CLAIMS
import atlas_profile_registry as ATLAS
import atlas_subject_artifact_registry as SUBJECTS
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY
import kb_identity_v2 as K2


VALIDATION_SUITE_SCHEMA = "scientific-claim-validation-suite@v1"
VALIDATION_SUITE_BODY_SCHEMA = "scientific-claim-validation-suite-body@v1"
VALIDATOR_COMPONENT_BINDING_SCHEMA = (
    "scientific-validator-component-binding@v1")
VALIDATOR_COMPONENT_VERDICT_SCHEMA = (
    "scientific-validator-component-verdict@v1")
ADMISSION_RECEIPT_SCHEMA = "scientific-claim-admission-receipt@v1"
ADMISSION_RECEIPT_BODY_SCHEMA = (
    "scientific-claim-admission-receipt-body@v1")
ADMISSION_VERDICT_SCHEMA = "scientific-claim-admission-verdict@v1"
ADMISSION_MANIFEST_SCHEMA = "scientific-claim-admission-manifest@v1"
ADMISSION_MANIFEST_BODY_SCHEMA = (
    "scientific-claim-admission-manifest-body@v1")
DEPENDENCY_EDGE_SCHEMA = "scientific-claim-dependency-edge@v1"
DEPENDENCY_IMPACT_SCHEMA = "scientific-claim-dependency-impact-proof@v1"
DEPENDENCY_IMPACT_BODY_SCHEMA = (
    "scientific-claim-dependency-impact-proof-body@v1")
VALIDITY_EVENT_SCHEMA = "scientific-claim-validity-event@v1"
VALIDITY_EVENT_BODY_SCHEMA = "scientific-claim-validity-event-body@v1"
VALIDITY_ASSERTION_SCHEMA = "scientific-claim-validity-transition@v1"
LIFECYCLE_EVENT_SCHEMA = "scientific-claim-lifecycle-event@v1"
LIFECYCLE_EVENT_BODY_SCHEMA = "scientific-claim-lifecycle-event-body@v1"
LIFECYCLE_ASSERTION_SCHEMA = "scientific-claim-lifecycle-transition@v1"
PREDECESSOR_SCHEMA = "scientific-claim-state-predecessor@v1"
TRANSITION_CAUSE_SCHEMA = "scientific-claim-state-transition-cause@v1"
VALIDITY_CAUSE_VERDICT_SCHEMA = (
    "scientific-claim-validity-cause-verdict@v1")
LIFECYCLE_CAUSE_VERDICT_SCHEMA = (
    "scientific-claim-lifecycle-cause-verdict@v1")
STATE_FOLD_SCHEMA = "scientific-claim-state-fold@v1"
STATE_FOLD_BODY_SCHEMA = "scientific-claim-state-fold-body@v1"
CLAIM_STATE_ROW_SCHEMA = "scientific-claim-current-state@v1"
DEPENDENCY_BLOCKER_SCHEMA = "scientific-claim-dependency-blocker@v1"

_ACTIVATION = "proposal-only"
_ADMISSION_DECISION = "PROPOSAL_VALIDATED_NOT_RELEASED"
_DIRECT_VALIDITY_STATES = frozenset({
    "VALID", "UNDER_REVIEW", "INVALIDATED"})
_LIFECYCLE_STATES = frozenset({"ACTIVE", "RETRACTED"})
_PROFILE_NAME = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_VALIDATION_SUITE_ROLES = (
    "additional_artifact_relation_validator",
    "artifact_locator",
    "artifact_parser",
    "atlas_profile_registry_validator",
    "assurance_bundle_validator",
    "claim_admission_validator",
    "claim_contract_registry_validator",
    "claim_record_validator",
    "evidence_replayer",
    "identity_domain_registry_validator",
    "primary_artifact_validator",
    "proposition_validator",
    "subject_artifact_registry_validator",
    "subject_and_parent_validator",
)

_CONTRACT_REGISTRY, _CONTRACT_RAW = CONTRACTS.load_registry(
    expected_semantic_sha256=CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITY.load_registry(
    expected_semantic_sha256=IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_ATLAS_REGISTRY, _ATLAS_RAW = ATLAS.load_registry()
_SUBJECT_REGISTRY, _SUBJECT_RAW = SUBJECTS.load_registry(
    expected_semantic_sha256=SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)

_PROFILE_IDS = (
    "scientific_claim_admission_manifest",
    "scientific_claim_admission_receipt",
    "scientific_claim_dependency_impact_proof",
    "scientific_claim_lifecycle_event",
    "scientific_claim_state_fold",
    "scientific_claim_validation_suite_manifest",
    "scientific_claim_validity_event",
)
_PROFILES = MappingProxyType({
    profile_id: CONTRACTS.identity_profile(_CONTRACT_REGISTRY, profile_id)
    for profile_id in _PROFILE_IDS
})

_DOCUMENT_SPECS = MappingProxyType({
    "scientific_claim_admission_manifest": (
        ADMISSION_MANIFEST_SCHEMA, "manifest_id"),
    "scientific_claim_admission_receipt": (
        ADMISSION_RECEIPT_SCHEMA, "receipt_id"),
    "scientific_claim_dependency_impact_proof": (
        DEPENDENCY_IMPACT_SCHEMA, "impact_proof_id"),
    "scientific_claim_lifecycle_event": (
        LIFECYCLE_EVENT_SCHEMA, "event_id"),
    "scientific_claim_state_fold": (STATE_FOLD_SCHEMA, "state_fold_id"),
    "scientific_claim_validation_suite_manifest": (
        VALIDATION_SUITE_SCHEMA, "validation_suite_id"),
    "scientific_claim_validity_event": (
        VALIDITY_EVENT_SCHEMA, "event_id"),
})


class ClaimStateConflict(ValueError):
    """The closed event/dependency state has incompatible exact heads."""


@dataclass(frozen=True)
class ValidationContext:
    """Runtime-only proposal validators and closed identity resolvers."""

    claim_context: object = None
    component_resolver: object = None
    component_validators: object = None
    validation_suite_resolver: object = None
    admission_validator: object = None
    admission_resolver: object = None
    admission_manifest_resolver: object = None
    impact_proof_resolver: object = None
    validity_event_resolver: object = None
    lifecycle_event_resolver: object = None
    support_resolver: object = None
    validity_cause_validators: object = None
    lifecycle_cause_validators: object = None
    _transaction_memo: object = None


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _fresh_transaction(context):
    if not isinstance(context, ValidationContext):
        raise ValueError("claim-state validation requires a typed context")
    return replace(context, _transaction_memo={})


def _memo_identity(context, kind, identity):
    memo = context._transaction_memo
    if memo is None:
        return None
    bucket = memo.setdefault(kind, {})
    exact = CI.canonical_bytes(identity)
    prior = bucket.get(identity["id"])
    if prior is None:
        return None
    prior_exact, result = prior
    if prior_exact != exact:
        raise CI.IdentityCollisionError(
            "one claim-state address names unequal complete identities")
    return result


def _memo_identity_store(context, kind, identity, result):
    memo = context._transaction_memo
    if memo is not None:
        memo.setdefault(kind, {})[identity["id"]] = (
            CI.canonical_bytes(identity), result)
    return result


def _memo_value(context, kind, value):
    memo = context._transaction_memo
    if memo is None:
        return None
    return memo.setdefault(kind, {}).get(CI.canonical_bytes(value))


def _memo_value_store(context, kind, value, result):
    memo = context._transaction_memo
    if memo is not None:
        memo.setdefault(kind, {})[CI.canonical_bytes(value)] = result
    return result


def _profile(profile_id):
    try:
        return _PROFILES[profile_id]
    except KeyError as exc:
        raise ValueError("unknown claim-state identity profile") from exc


def _mint(profile_id, body):
    profile = _profile(profile_id)
    return CI.mint_identity(profile["domain"], profile["namespace"], body)


def _validate_profile_identity(profile_id, identity):
    profile = _profile(profile_id)
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    if (
            identity["canonicalizer"] != profile["canonicalizer"] or
            identity["digest_algorithm"] != profile["digest_algorithm"]):
        raise ValueError("claim-state identity differs from its profile")
    return identity


def _document(profile_id, identity):
    schema, id_field = _DOCUMENT_SPECS[profile_id]
    return {
        "schema": schema,
        id_field: identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _validate_document(document, profile_id):
    schema, id_field = _DOCUMENT_SPECS[profile_id]
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", id_field, "canonical_identity"} or
            document.get("schema") != schema or
            not isinstance(document.get(id_field), str)):
        raise ValueError("invalid %s document" % schema)
    identity = _validate_profile_identity(
        profile_id, document["canonical_identity"])
    if document[id_field] != identity["id"]:
        raise ValueError("claim-state address does not bind its identity")
    return identity


def _identity_from_value(value, profile_id):
    schema, _id_field = _DOCUMENT_SPECS[profile_id]
    if isinstance(value, dict) and value.get("schema") == schema:
        return _validate_document(value, profile_id)
    return _validate_profile_identity(profile_id, value)


def _claim_identity(value):
    if (
            isinstance(value, dict) and
            value.get("schema") == CLAIMS.CLAIM_SCHEMA):
        identity = value.get("canonical_identity")
        if not isinstance(identity, dict):
            raise ValueError("claim document lacks an exact identity")
        if value.get("claim_id") != identity.get("id"):
            raise ValueError("claim document does not bind its exact identity")
    else:
        identity = value
    if not isinstance(identity, dict):
        raise ValueError("claim identity must be an object")
    profile = CONTRACTS.identity_profile(
        _CONTRACT_REGISTRY, "scientific_claim_record")
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    return identity


def _claim_document(identity):
    return {
        "schema": CLAIMS.CLAIM_SCHEMA,
        "claim_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _reference(identity):
    return K2.canonical_identity_reference(identity)


def _canonical_reference_set(values, label, *, profile_id=None):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    identities = []
    for value in values:
        if profile_id is None:
            CI.validate_identity(value)
            identity = value
        else:
            identity = _identity_from_value(value, profile_id)
        identities.append(_reference(identity))
    identities.sort(key=CI.canonical_json)
    if len({CI.canonical_json(row) for row in identities}) != len(identities):
        raise ValueError("%s contains a duplicate" % label)
    return identities


def _validate_reference_set(values, label):
    if not isinstance(values, list):
        raise ValueError("%s must be an array" % label)
    for value in values:
        K2.validate_identity_reference(value)
    if values != sorted(values, key=CI.canonical_json):
        raise ValueError("%s is not canonically ordered" % label)
    if len({CI.canonical_json(row) for row in values}) != len(values):
        raise ValueError("%s contains a duplicate" % label)
    return values


def _resolved(reference, resolver, label, *, profile_id=None):
    if resolver is None:
        raise ValueError("%s requires a closed resolver" % label)
    K2.validate_identity_reference(reference, resolver=resolver)
    identity = reference["canonical_identity"]
    if profile_id is not None:
        _validate_profile_identity(profile_id, identity)
    return identity


def _resolved_embedded(reference, resolver, label, *, profile_id=None):
    """Validate a complete embedded envelope and compare a resolver if given."""
    K2.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    if profile_id is not None:
        _validate_profile_identity(profile_id, identity)
    if resolver is not None:
        K2.validate_identity_reference(reference, resolver=resolver)
    return identity


def _same_identity(left, right, label):
    CI.validate_identity(left)
    CI.validate_identity(right)
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise ValueError("%s binds a different exact identity" % label)


def _sha256(value):
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _registry_bindings():
    return {
        "atlas_profile_registry": {
            "schema": _ATLAS_REGISTRY["schema"],
            "registry_version": _ATLAS_REGISTRY["registry_version"],
            "semantic_sha256": CONTRACTS.atlas_semantic_sha256(
                _ATLAS_REGISTRY),
        },
        "claim_contract_registry": {
            "schema": _CONTRACT_REGISTRY["schema"],
            "registry_version": _CONTRACT_REGISTRY["registry_version"],
            "semantic_sha256":
                CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
        },
        "identity_domain_registry": {
            "schema": _IDENTITY_REGISTRY["schema"],
            "registry_version": _IDENTITY_REGISTRY["registry_version"],
            "semantic_sha256":
                IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
        },
        "subject_artifact_registry": {
            "schema": _SUBJECT_REGISTRY["schema"],
            "registry_version": _SUBJECT_REGISTRY["registry_version"],
            "semantic_sha256": SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
        },
    }


def _component_bindings(values):
    if not isinstance(values, Mapping) or set(values) != set(
            _VALIDATION_SUITE_ROLES):
        raise ValueError("validation suite component roles are incomplete")
    rows = []
    for role in _VALIDATION_SUITE_ROLES:
        identity = values[role]
        CI.validate_identity(identity)
        rows.append({
            "schema": VALIDATOR_COMPONENT_BINDING_SCHEMA,
            "role": role,
            "component": _reference(identity),
        })
    return rows


def _validate_validation_suite_identity(identity, context):
    _validate_profile_identity(
        "scientific_claim_validation_suite_manifest", identity)
    cached = _memo_identity(context, "validation_suites", identity)
    if cached is not None:
        return cached
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "registry_bindings",
                "component_bindings", "released_content_bound_components",
                "product_authority"} or
            body.get("schema") != VALIDATION_SUITE_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("registry_bindings") != _registry_bindings() or
            body.get("released_content_bound_components") is not False or
            body.get("product_authority") is not False or
            not isinstance(body.get("component_bindings"), list)):
        raise ValueError("invalid scientific validation-suite body")
    rows = body["component_bindings"]
    roles = [row.get("role") for row in rows if isinstance(row, dict)]
    if roles != list(_VALIDATION_SUITE_ROLES):
        raise ValueError("validation-suite roles are missing or unordered")
    for row in rows:
        if set(row) != {"schema", "role", "component"} or row.get(
                "schema") != VALIDATOR_COMPONENT_BINDING_SCHEMA:
            raise ValueError("invalid validation-suite component binding")
        component = _resolved(
            row["component"], context.component_resolver,
            "validation-suite component")
        validator = (
            context.component_validators.get(row["role"])
            if isinstance(context.component_validators, Mapping)
            else None)
        if not callable(validator):
            raise ValueError("validation-suite role has no proposal validator")
        verdict = validator(_copy_exact(component), role=row["role"])
        expected = {
            "schema": VALIDATOR_COMPONENT_VERDICT_SCHEMA,
            "role": row["role"],
            "outcome": "VALID",
            "validated_component": component,
        }
        if verdict != expected:
            raise ValueError("validation-suite component was not established")
    CI.canonical_bytes(body)
    return _memo_identity_store(
        context, "validation_suites", identity, identity)


def mint_validation_suite(component_bindings, *, context):
    context = _fresh_transaction(context)
    body = {
        "schema": VALIDATION_SUITE_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "registry_bindings": _registry_bindings(),
        "component_bindings": _component_bindings(component_bindings),
        "released_content_bound_components": False,
        "product_authority": False,
    }
    identity = _mint("scientific_claim_validation_suite_manifest", body)
    document = _document(
        "scientific_claim_validation_suite_manifest", identity)
    _validate_validation_suite_identity(identity, context)
    return document


def validate_validation_suite(document, context):
    context = _fresh_transaction(context)
    identity = _validate_document(
        document, "scientific_claim_validation_suite_manifest")
    _validate_validation_suite_identity(identity, context)
    return document


def _validate_claim(identity, claim_context, state_context=None):
    if claim_context is None:
        raise ValueError("claim-state validation requires a claim context")
    if state_context is not None:
        cached = _memo_identity(state_context, "claims", identity)
        if cached is not None:
            return cached
    CLAIMS.validate_claim_record(_claim_document(identity), claim_context)
    if state_context is not None:
        return _memo_identity_store(
            state_context, "claims", identity, identity)
    return identity


def _validate_admission_receipt_identity(
        identity, context, *, claim_context=None):
    _validate_profile_identity("scientific_claim_admission_receipt", identity)
    cached = _memo_identity(context, "admission_receipts", identity)
    if cached is not None:
        return cached
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "claim", "assurance_bundle",
                "validation_suite", "decision", "baseline_validity",
                "baseline_lifecycle", "product_authority"} or
            body.get("schema") != ADMISSION_RECEIPT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("decision") != _ADMISSION_DECISION or
            body.get("baseline_validity") != "VALID" or
            body.get("baseline_lifecycle") != "ACTIVE" or
            body.get("product_authority") is not False):
        raise ValueError("invalid scientific claim-admission receipt")
    claim = body["claim"]["canonical_identity"]
    K2.validate_identity_reference(body["claim"])
    _claim_identity(claim)
    _validate_claim(
        claim, claim_context if claim_context is not None
        else context.claim_context, context)
    assurance = claim["payload"]["assurance_bundle"]
    if body["assurance_bundle"] != assurance:
        raise ValueError("admission receipt binds a different assurance bundle")
    suite = _resolved_embedded(
        body["validation_suite"], context.validation_suite_resolver,
        "claim validation suite",
        profile_id="scientific_claim_validation_suite_manifest")
    _validate_validation_suite_identity(suite, context)
    if not callable(context.admission_validator):
        raise ValueError("claim admission has no proposal validator")
    verdict = context.admission_validator(
        _copy_exact(claim),
        assurance_bundle=_copy_exact(assurance["canonical_identity"]),
        validation_suite=_copy_exact(suite))
    expected = {
        "schema": ADMISSION_VERDICT_SCHEMA,
        "claim": _reference(claim),
        "assurance_bundle": _copy_exact(assurance),
        "validation_suite": _reference(suite),
        "outcome": _ADMISSION_DECISION,
        "product_authority": False,
    }
    if verdict != expected:
        raise ValueError("proposal admission validator did not bind the claim")
    CI.canonical_bytes(body)
    return _memo_identity_store(
        context, "admission_receipts", identity, identity)


def mint_admission_receipt(claim, validation_suite, *, context):
    context = _fresh_transaction(context)
    claim_identity = _claim_identity(claim)
    _validate_claim(claim_identity, context.claim_context, context)
    suite_identity = _identity_from_value(
        validation_suite, "scientific_claim_validation_suite_manifest")
    _validate_validation_suite_identity(suite_identity, context)
    body = {
        "schema": ADMISSION_RECEIPT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "claim": _reference(claim_identity),
        "assurance_bundle": _copy_exact(
            claim_identity["payload"]["assurance_bundle"]),
        "validation_suite": _reference(suite_identity),
        "decision": _ADMISSION_DECISION,
        "baseline_validity": "VALID",
        "baseline_lifecycle": "ACTIVE",
        "product_authority": False,
    }
    identity = _mint("scientific_claim_admission_receipt", body)
    document = _document("scientific_claim_admission_receipt", identity)
    _validate_admission_receipt_identity(identity, context)
    return document


def validate_admission_receipt(document, context):
    context = _fresh_transaction(context)
    identity = _validate_document(
        document, "scientific_claim_admission_receipt")
    _validate_admission_receipt_identity(identity, context)
    return document


def _claim_assertion(identity):
    body = identity.get("payload") if isinstance(identity, dict) else None
    if (
            not isinstance(body, dict) or
            body.get("schema") != CLAIMS.CLAIM_BODY_SCHEMA or
            not isinstance(body.get("assertion"), dict)):
        raise ValueError("admission manifest contains a malformed claim record")
    assertion = body["assertion"]
    if (
            not isinstance(assertion.get("required_profile_claims"), list) or
            not isinstance(assertion.get("premise_claims"), list)):
        raise ValueError("admitted claim has malformed dependency references")
    return assertion


def _claim_dependency_edges(claims):
    rows = []
    for dependent in claims.values():
        assertion = _claim_assertion(dependent)
        references = []
        references.extend(
            ("required_profile", row["claim"])
            for row in assertion["required_profile_claims"])
        references.extend(
            ("premise", row) for row in assertion["premise_claims"])
        for role, reference in references:
            dependency = reference["canonical_identity"]
            if dependency["id"] not in claims:
                raise ValueError(
                    "admission manifest is not closed under claim dependencies")
            _same_identity(
                dependency, claims[dependency["id"]],
                "admission-manifest dependency")
            rows.append({
                "schema": DEPENDENCY_EDGE_SCHEMA,
                "role": role,
                "dependency_claim": _reference(dependency),
                "dependent_claim": _reference(dependent),
            })
    rows.sort(key=CI.canonical_json)
    if len({CI.canonical_json(row) for row in rows}) != len(rows):
        raise ValueError("admission manifest has duplicate dependency edges")
    return rows


def _validate_dependency_acyclic(claims, edges):
    dependencies = {claim_id: set() for claim_id in claims}
    for edge in edges:
        dependencies[edge["dependent_claim"]["id"]].add(
            edge["dependency_claim"]["id"])
    state = {}

    def visit(claim_id):
        if state.get(claim_id) == "visiting":
            raise ClaimStateConflict("admitted claim dependency graph has a cycle")
        if state.get(claim_id) == "done":
            return
        state[claim_id] = "visiting"
        for dependency_id in sorted(dependencies[claim_id]):
            visit(dependency_id)
        state[claim_id] = "done"

    for claim_id in sorted(claims):
        visit(claim_id)


def _manifest_projection(identity, context, *, seen=None):
    _validate_profile_identity("scientific_claim_admission_manifest", identity)
    seen = set() if seen is None else set(seen)
    if identity["id"] in seen:
        raise ClaimStateConflict("admission-manifest lineage contains a cycle")
    cached = _memo_identity(context, "admission_manifests", identity)
    if cached is not None:
        return cached
    seen.add(identity["id"])
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "extends", "admission_receipts", "claim_count",
                "dependency_edge_index", "receipt_accounting_sha256",
                "dependency_accounting_sha256", "product_authority"} or
            body.get("schema") != ADMISSION_MANIFEST_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False or
            not isinstance(body.get("claim_count"), int) or
            isinstance(body.get("claim_count"), bool) or
            body["claim_count"] < 0 or
            not isinstance(body.get("receipt_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["receipt_accounting_sha256"]) or
            not isinstance(body.get("dependency_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["dependency_accounting_sha256"])):
        raise ValueError("invalid claim-admission manifest body")
    _validate_reference_set(body["extends"], "prior admission manifests")
    _validate_reference_set(body["admission_receipts"], "admission receipts")
    parent_projections = []
    ancestor_manifest_ids = set()
    for reference in body["extends"]:
        parent = _resolved_embedded(
            reference, context.admission_manifest_resolver,
            "prior admission manifest",
            profile_id="scientific_claim_admission_manifest")
        parent_projection = _manifest_projection(
            parent, context, seen=seen)
        parent_projections.append(parent_projection)
        ancestor_manifest_ids.add(parent["id"])
        ancestor_manifest_ids.update(
            parent_projection["ancestor_manifest_ids"])
    receipts = {}
    claims = {}
    for reference in body["admission_receipts"]:
        receipt = _resolved_embedded(
            reference, None, "admission receipt",
            profile_id="scientific_claim_admission_receipt")
        previous = receipts.setdefault(receipt["id"], receipt)
        _same_identity(previous, receipt, "admission receipt")
        receipt_body = receipt.get("payload")
        if (
                not isinstance(receipt_body, dict) or
                not isinstance(receipt_body.get("claim"), dict) or
                not isinstance(
                    receipt_body["claim"].get("canonical_identity"), dict)):
            raise ValueError("admission manifest contains a malformed receipt")
        claim = receipt_body["claim"]["canonical_identity"]
        _claim_identity(claim)
        if claim["id"] in claims:
            raise ValueError("one claim has multiple admission receipts")
        claims[claim["id"]] = claim
    if body["claim_count"] != len(claims):
        raise ValueError("admission-manifest claim count changed")
    current_receipt_ids = set(receipts)
    inherited_receipt_ids = {
        receipt_id
        for parent in parent_projections
        for receipt_id in parent["receipts"]
    }
    if not inherited_receipt_ids.issubset(current_receipt_ids):
        raise ValueError("admission-manifest lineage removed a prior receipt")
    if (
            len(parent_projections) == 1 and
            current_receipt_ids == inherited_receipt_ids):
        raise ValueError("admission-manifest lineage contains a no-op revision")
    if context.claim_context is None:
        raise ValueError("admission manifest requires a claim context")
    closed_claim_context = replace(
        context.claim_context, claim_resolver=claims)
    closed_context = replace(
        context, claim_context=closed_claim_context,
        admission_resolver=receipts)
    for receipt in receipts.values():
        _validate_admission_receipt_identity(
            receipt, closed_context, claim_context=closed_claim_context)
    expected_edges = _claim_dependency_edges(claims)
    if body["dependency_edge_index"] != expected_edges:
        raise ValueError("admission-manifest dependency index is incomplete")
    _validate_dependency_acyclic(claims, expected_edges)
    if body["receipt_accounting_sha256"] != _sha256(
            body["admission_receipts"]):
        raise ValueError("admission-receipt accounting changed")
    if body["dependency_accounting_sha256"] != _sha256(expected_edges):
        raise ValueError("claim-dependency accounting changed")
    CI.canonical_bytes(body)
    result = {
        "identity": identity,
        "receipts": receipts,
        "claims": claims,
        "dependency_edges": expected_edges,
        "ancestor_manifest_ids": frozenset(ancestor_manifest_ids),
        "context": closed_context,
    }
    return _memo_identity_store(
        context, "admission_manifests", identity, result)


def mint_admission_manifest(receipts, *, extends=(), context):
    context = _fresh_transaction(context)
    prior_refs = _canonical_reference_set(
        extends, "prior admission manifests",
        profile_id="scientific_claim_admission_manifest")
    receipt_refs = _canonical_reference_set(
        receipts, "admission receipts",
        profile_id="scientific_claim_admission_receipt")
    claims = {}
    for reference in receipt_refs:
        receipt_body = reference["canonical_identity"].get("payload")
        if (
                not isinstance(receipt_body, dict) or
                not isinstance(receipt_body.get("claim"), dict) or
                not isinstance(
                    receipt_body["claim"].get("canonical_identity"), dict)):
            raise ValueError("admission manifest contains a malformed receipt")
        claim = receipt_body["claim"]["canonical_identity"]
        if claim["id"] in claims:
            raise ValueError("one claim has multiple admission receipts")
        claims[claim["id"]] = claim
    edges = _claim_dependency_edges(claims)
    _validate_dependency_acyclic(claims, edges)
    body = {
        "schema": ADMISSION_MANIFEST_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "extends": prior_refs,
        "admission_receipts": receipt_refs,
        "claim_count": len(claims),
        "dependency_edge_index": edges,
        "receipt_accounting_sha256": _sha256(receipt_refs),
        "dependency_accounting_sha256": _sha256(edges),
        "product_authority": False,
    }
    identity = _mint("scientific_claim_admission_manifest", body)
    document = _document("scientific_claim_admission_manifest", identity)
    _manifest_projection(identity, context)
    return document


def validate_admission_manifest(document, context):
    context = _fresh_transaction(context)
    identity = _validate_document(
        document, "scientific_claim_admission_manifest")
    _manifest_projection(identity, context)
    return document


def _operational_record(identity):
    profiles = (
        CONTRACTS.identity_profile(
            _CONTRACT_REGISTRY, "scientific_attempt_record"),
        CONTRACTS.identity_profile(
            _CONTRACT_REGISTRY, "scientific_assessment_record"),
    )
    return any(
        identity["domain"] == profile["domain"] and
        identity["namespace"] == profile["namespace"]
        for profile in profiles)


def _transition_support(cause, context, *, axis, assertion):
    if (
            not isinstance(cause, dict) or
            set(cause) != {"schema", "reason_profile", "support"} or
            cause.get("schema") != TRANSITION_CAUSE_SCHEMA or
            not isinstance(cause.get("reason_profile"), str) or
            not _PROFILE_NAME.fullmatch(cause["reason_profile"])):
        raise ValueError("invalid claim-state transition cause")
    _validate_reference_set(cause["support"], "transition support")
    if not cause["support"]:
        raise ValueError("claim-state transition requires exact support")
    resolved = [
        _resolved(reference, context.support_resolver, "transition support")
        for reference in cause["support"]
    ]
    validators = (
        context.validity_cause_validators
        if axis == "validity"
        else context.lifecycle_cause_validators)
    validator = (
        validators.get(cause["reason_profile"])
        if isinstance(validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("transition cause has no proposal validator")
    verdict = validator(
        _copy_exact(assertion),
        resolved_support=[_copy_exact(value) for value in resolved])
    expected = {
        "schema": (
            VALIDITY_CAUSE_VERDICT_SCHEMA
            if axis == "validity"
            else LIFECYCLE_CAUSE_VERDICT_SCHEMA),
        "reason_profile": cause["reason_profile"],
        "outcome": "VALID",
        "validated_assertion": assertion,
        "validated_support": [_reference(value) for value in resolved],
        "scientific_validity_effect": (
            "EXPLICIT_TRANSITION_ONLY"
            if axis == "validity"
            else "NONE"),
    }
    if verdict != expected:
        raise ValueError("transition support did not establish the assertion")
    return resolved


def _predecessor(value, axis):
    if axis == "validity":
        event_profile = "scientific_claim_validity_event"
        event_schema = VALIDITY_EVENT_SCHEMA
    else:
        event_profile = "scientific_claim_lifecycle_event"
        event_schema = LIFECYCLE_EVENT_SCHEMA
    if isinstance(value, dict) and value.get("schema") == ADMISSION_RECEIPT_SCHEMA:
        identity = _identity_from_value(
            value, "scientific_claim_admission_receipt")
        kind = "admission_receipt"
    elif isinstance(value, dict) and value.get("schema") == event_schema:
        identity = _identity_from_value(value, event_profile)
        kind = axis + "_event"
    else:
        try:
            identity = _validate_profile_identity(
                "scientific_claim_admission_receipt", value)
            kind = "admission_receipt"
        except (KeyError, TypeError, ValueError):
            identity = _validate_profile_identity(event_profile, value)
            kind = axis + "_event"
    return {
        "schema": PREDECESSOR_SCHEMA,
        "kind": kind,
        "reference": _reference(identity),
    }


def _predecessor_state(predecessor, target, context, *, axis, seen=None):
    expected_kinds = {"admission_receipt", axis + "_event"}
    if (
            not isinstance(predecessor, dict) or
            set(predecessor) != {"schema", "kind", "reference"} or
            predecessor.get("schema") != PREDECESSOR_SCHEMA or
            predecessor.get("kind") not in expected_kinds):
        raise ValueError("invalid claim-state predecessor")
    if predecessor["kind"] == "admission_receipt":
        receipt = _resolved(
            predecessor["reference"], context.admission_resolver,
            "claim-state admission predecessor",
            profile_id="scientific_claim_admission_receipt")
        _validate_admission_receipt_identity(receipt, context)
        _same_identity(
            target, receipt["payload"]["claim"]["canonical_identity"],
            "claim-state predecessor")
        return (
            receipt["payload"][
                "baseline_validity" if axis == "validity"
                else "baseline_lifecycle"],
            receipt)
    profile_id = "scientific_claim_%s_event" % axis
    resolver = (
        context.validity_event_resolver
        if axis == "validity"
        else context.lifecycle_event_resolver)
    event = _resolved(
        predecessor["reference"], resolver, axis + " event predecessor",
        profile_id=profile_id)
    if axis == "validity":
        _validate_validity_event_identity(event, context, seen=seen)
    else:
        _validate_lifecycle_event_identity(event, context, seen=seen)
    assertion = event["payload"]["assertion"]
    _same_identity(
        target, assertion["target_claim"]["canonical_identity"],
        "claim-state predecessor")
    return assertion["to_state"], event


def _transition_cause(reason_profile, support):
    if (
            not isinstance(reason_profile, str) or
            not _PROFILE_NAME.fullmatch(reason_profile)):
        raise ValueError("invalid transition reason profile")
    return {
        "schema": TRANSITION_CAUSE_SCHEMA,
        "reason_profile": reason_profile,
        "support": _canonical_reference_set(
            support, "transition support"),
    }


def prepare_validity_transition(
        claim, predecessor, to_state, *, reason_profile, support, context):
    context = _fresh_transaction(context)
    target = _claim_identity(claim)
    _validate_claim(target, context.claim_context, context)
    predecessor_row = _predecessor(predecessor, "validity")
    from_state, _prior = _predecessor_state(
        predecessor_row, target, context, axis="validity")
    assertion = {
        "schema": VALIDITY_ASSERTION_SCHEMA,
        "target_claim": _reference(target),
        "predecessor": predecessor_row,
        "from_state": from_state,
        "to_state": to_state,
        "cause": _transition_cause(reason_profile, support),
    }
    _validate_validity_assertion(assertion, context)
    return assertion


def _validate_validity_assertion(assertion, context, *, seen=None):
    if (
            not isinstance(assertion, dict) or
            set(assertion) != {
                "schema", "target_claim", "predecessor", "from_state",
                "to_state", "cause"} or
            assertion.get("schema") != VALIDITY_ASSERTION_SCHEMA or
            assertion.get("from_state") not in _DIRECT_VALIDITY_STATES or
            assertion.get("to_state") not in _DIRECT_VALIDITY_STATES or
            assertion["from_state"] == assertion["to_state"]):
        raise ValueError("invalid or no-op claim-validity transition")
    cached = _memo_value(context, "validity_assertions", assertion)
    if cached is not None:
        return cached
    target = assertion["target_claim"]["canonical_identity"]
    K2.validate_identity_reference(assertion["target_claim"])
    _claim_identity(target)
    _validate_claim(target, context.claim_context, context)
    predecessor_state, _prior = _predecessor_state(
        assertion["predecessor"], target, context,
        axis="validity", seen=seen)
    if predecessor_state != assertion["from_state"]:
        raise ValueError("claim-validity predecessor state changed")
    supports = _transition_support(
        assertion["cause"], context, axis="validity", assertion=assertion)
    if (
            assertion["to_state"] in {"VALID", "INVALIDATED"} and
            all(_operational_record(identity) for identity in supports)):
        raise ValueError(
            "operational records alone cannot establish terminal validity")
    CI.canonical_bytes(assertion)
    return _memo_value_store(
        context, "validity_assertions", assertion, assertion)


def _manifest_identity(value):
    return _identity_from_value(
        value, "scientific_claim_admission_manifest")


def _dependency_descendants(target_id, projection):
    dependents = {claim_id: set() for claim_id in projection["claims"]}
    for edge in projection["dependency_edges"]:
        dependents[edge["dependency_claim"]["id"]].add(
            edge["dependent_claim"]["id"])
    affected = set()
    frontier = list(sorted(dependents[target_id]))
    while frontier:
        claim_id = frontier.pop(0)
        if claim_id in affected:
            continue
        affected.add(claim_id)
        frontier.extend(sorted(dependents[claim_id] - affected))
    return [projection["claims"][claim_id] for claim_id in sorted(affected)]


def _validate_impact_identity(identity, context):
    _validate_profile_identity(
        "scientific_claim_dependency_impact_proof", identity)
    cached = _memo_identity(context, "dependency_impacts", identity)
    if cached is not None:
        return cached
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "transition_assertion",
                "admission_manifest", "affected_claims", "affected_count",
                "affected_accounting_sha256", "product_authority"} or
            body.get("schema") != DEPENDENCY_IMPACT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False or
            not isinstance(body.get("affected_count"), int) or
            isinstance(body.get("affected_count"), bool) or
            body["affected_count"] < 0 or
            not isinstance(body.get("affected_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["affected_accounting_sha256"])):
        raise ValueError("invalid dependency-impact proof body")
    _validate_validity_assertion(body["transition_assertion"], context)
    manifest = _resolved_embedded(
        body["admission_manifest"], context.admission_manifest_resolver,
        "dependency-impact admission manifest",
        profile_id="scientific_claim_admission_manifest")
    projection = _manifest_projection(manifest, context)
    target = body["transition_assertion"]["target_claim"][
        "canonical_identity"]
    if target["id"] not in projection["claims"]:
        raise ValueError("dependency-impact target is not admitted")
    _same_identity(
        target, projection["claims"][target["id"]],
        "dependency-impact target")
    expected = [
        _reference(claim)
        for claim in _dependency_descendants(target["id"], projection)
    ]
    expected.sort(key=CI.canonical_json)
    if body["affected_claims"] != expected:
        raise ValueError("dependency-impact proof omits or adds a claim")
    if body["affected_count"] != len(expected):
        raise ValueError("dependency-impact count changed")
    if body["affected_accounting_sha256"] != _sha256(expected):
        raise ValueError("dependency-impact accounting changed")
    CI.canonical_bytes(body)
    return _memo_identity_store(
        context, "dependency_impacts", identity, identity)


def mint_dependency_impact_proof(
        transition_assertion, admission_manifest, *, context):
    context = _fresh_transaction(context)
    _validate_validity_assertion(transition_assertion, context)
    manifest = _manifest_identity(admission_manifest)
    projection = _manifest_projection(manifest, context)
    target = transition_assertion["target_claim"]["canonical_identity"]
    if target["id"] not in projection["claims"]:
        raise ValueError("dependency-impact target is not admitted")
    affected = [
        _reference(claim)
        for claim in _dependency_descendants(target["id"], projection)
    ]
    affected.sort(key=CI.canonical_json)
    body = {
        "schema": DEPENDENCY_IMPACT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "transition_assertion": _copy_exact(transition_assertion),
        "admission_manifest": _reference(manifest),
        "affected_claims": affected,
        "affected_count": len(affected),
        "affected_accounting_sha256": _sha256(affected),
        "product_authority": False,
    }
    identity = _mint("scientific_claim_dependency_impact_proof", body)
    document = _document(
        "scientific_claim_dependency_impact_proof", identity)
    _validate_impact_identity(identity, context)
    return document


def validate_dependency_impact_proof(document, context):
    context = _fresh_transaction(context)
    identity = _validate_document(
        document, "scientific_claim_dependency_impact_proof")
    _validate_impact_identity(identity, context)
    return document


def _validate_validity_event_identity(identity, context, *, seen=None):
    _validate_profile_identity("scientific_claim_validity_event", identity)
    cached = _memo_identity(context, "validity_events", identity)
    if cached is not None:
        return cached
    seen = set() if seen is None else set(seen)
    if identity["id"] in seen:
        raise ClaimStateConflict("claim-validity event chain contains a cycle")
    seen.add(identity["id"])
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "assertion", "initial_impact_proof",
                "product_authority"} or
            body.get("schema") != VALIDITY_EVENT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False):
        raise ValueError("invalid claim-validity event body")
    _validate_validity_assertion(body["assertion"], context, seen=seen)
    impact = _resolved_embedded(
        body["initial_impact_proof"], context.impact_proof_resolver,
        "claim-validity impact proof",
        profile_id="scientific_claim_dependency_impact_proof")
    _validate_impact_identity(impact, context)
    if impact["payload"]["transition_assertion"] != body["assertion"]:
        raise ValueError("claim-validity event binds a different impact proof")
    CI.canonical_bytes(body)
    return _memo_identity_store(
        context, "validity_events", identity, identity)


def mint_validity_event(transition_assertion, impact_proof, *, context):
    context = _fresh_transaction(context)
    _validate_validity_assertion(transition_assertion, context)
    impact = _identity_from_value(
        impact_proof, "scientific_claim_dependency_impact_proof")
    _validate_impact_identity(impact, context)
    if impact["payload"]["transition_assertion"] != transition_assertion:
        raise ValueError("validity event impact proof targets another transition")
    body = {
        "schema": VALIDITY_EVENT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "assertion": _copy_exact(transition_assertion),
        "initial_impact_proof": _reference(impact),
        "product_authority": False,
    }
    identity = _mint("scientific_claim_validity_event", body)
    document = _document("scientific_claim_validity_event", identity)
    _validate_validity_event_identity(identity, context)
    return document


def validate_validity_event(document, context):
    context = _fresh_transaction(context)
    identity = _validate_document(document, "scientific_claim_validity_event")
    _validate_validity_event_identity(identity, context)
    return document


def prepare_lifecycle_transition(
        claim, predecessor, to_state, *, reason_profile, support, context):
    context = _fresh_transaction(context)
    target = _claim_identity(claim)
    _validate_claim(target, context.claim_context, context)
    predecessor_row = _predecessor(predecessor, "lifecycle")
    from_state, _prior = _predecessor_state(
        predecessor_row, target, context, axis="lifecycle")
    assertion = {
        "schema": LIFECYCLE_ASSERTION_SCHEMA,
        "target_claim": _reference(target),
        "predecessor": predecessor_row,
        "from_state": from_state,
        "to_state": to_state,
        "cause": _transition_cause(reason_profile, support),
        "scientific_validity_effect": "NONE",
    }
    _validate_lifecycle_assertion(assertion, context)
    return assertion


def _validate_lifecycle_assertion(assertion, context, *, seen=None):
    if (
            not isinstance(assertion, dict) or
            set(assertion) != {
                "schema", "target_claim", "predecessor", "from_state",
                "to_state", "cause", "scientific_validity_effect"} or
            assertion.get("schema") != LIFECYCLE_ASSERTION_SCHEMA or
            assertion.get("from_state") not in _LIFECYCLE_STATES or
            assertion.get("to_state") not in _LIFECYCLE_STATES or
            assertion["from_state"] == assertion["to_state"] or
            assertion.get("scientific_validity_effect") != "NONE"):
        raise ValueError("invalid or no-op claim-lifecycle transition")
    cached = _memo_value(context, "lifecycle_assertions", assertion)
    if cached is not None:
        return cached
    target = assertion["target_claim"]["canonical_identity"]
    K2.validate_identity_reference(assertion["target_claim"])
    _claim_identity(target)
    _validate_claim(target, context.claim_context, context)
    predecessor_state, _prior = _predecessor_state(
        assertion["predecessor"], target, context,
        axis="lifecycle", seen=seen)
    if predecessor_state != assertion["from_state"]:
        raise ValueError("claim-lifecycle predecessor state changed")
    _transition_support(
        assertion["cause"], context, axis="lifecycle", assertion=assertion)
    CI.canonical_bytes(assertion)
    return _memo_value_store(
        context, "lifecycle_assertions", assertion, assertion)


def _validate_lifecycle_event_identity(identity, context, *, seen=None):
    _validate_profile_identity("scientific_claim_lifecycle_event", identity)
    cached = _memo_identity(context, "lifecycle_events", identity)
    if cached is not None:
        return cached
    seen = set() if seen is None else set(seen)
    if identity["id"] in seen:
        raise ClaimStateConflict("claim-lifecycle event chain contains a cycle")
    seen.add(identity["id"])
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "assertion", "product_authority"} or
            body.get("schema") != LIFECYCLE_EVENT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False):
        raise ValueError("invalid claim-lifecycle event body")
    _validate_lifecycle_assertion(body["assertion"], context, seen=seen)
    CI.canonical_bytes(body)
    return _memo_identity_store(
        context, "lifecycle_events", identity, identity)


def mint_lifecycle_event(transition_assertion, *, context):
    context = _fresh_transaction(context)
    _validate_lifecycle_assertion(transition_assertion, context)
    body = {
        "schema": LIFECYCLE_EVENT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "assertion": _copy_exact(transition_assertion),
        "product_authority": False,
    }
    identity = _mint("scientific_claim_lifecycle_event", body)
    document = _document("scientific_claim_lifecycle_event", identity)
    _validate_lifecycle_event_identity(identity, context)
    return document


def validate_lifecycle_event(document, context):
    context = _fresh_transaction(context)
    identity = _validate_document(document, "scientific_claim_lifecycle_event")
    _validate_lifecycle_event_identity(identity, context)
    return document


def _collect_unique(values, profile_id, label):
    identities = {}
    for value in values:
        identity = _identity_from_value(value, profile_id)
        previous = identities.setdefault(identity["id"], identity)
        if previous is not identity:
            _same_identity(previous, identity, label)
            raise ValueError("%s contains a duplicate" % label)
    return identities


def _closed_event_heads(events, projection, axis):
    by_claim = {claim_id: [] for claim_id in projection["claims"]}
    consumed = set()
    for event in events.values():
        assertion = event["payload"]["assertion"]
        claim_id = assertion["target_claim"]["id"]
        if claim_id not in by_claim:
            raise ValueError("claim-state event targets an unadmitted claim")
        by_claim[claim_id].append(event)
        predecessor = assertion["predecessor"]
        if predecessor["kind"] == axis + "_event":
            predecessor_id = predecessor["reference"]["id"]
            if predecessor_id not in events:
                raise ValueError("claim-state event history is not closed")
            if predecessor_id in consumed:
                raise ClaimStateConflict("claim-state event has sibling heads")
            consumed.add(predecessor_id)
        else:
            receipt = projection["receipts"].get(
                predecessor["reference"]["id"])
            if receipt is None:
                raise ValueError("event baseline receipt is outside the manifest")
            target = receipt["payload"]["claim"]["id"]
            if target != claim_id:
                raise ValueError("event baseline receipt targets another claim")
    heads = {}
    for claim_id, claim_events in by_claim.items():
        candidates = [
            event for event in claim_events if event["id"] not in consumed]
        if len(candidates) > 1:
            raise ClaimStateConflict("one claim has sibling state-event heads")
        if claim_events and len(candidates) != 1:
            raise ClaimStateConflict("claim-state event history has no head")
        heads[claim_id] = candidates[0] if candidates else None
    return heads


def _dependencies_by_claim(projection):
    result = {claim_id: set() for claim_id in projection["claims"]}
    for edge in projection["dependency_edges"]:
        result[edge["dependent_claim"]["id"]].add(
            edge["dependency_claim"]["id"])
    return result


def _effective_states(projection, direct_states):
    dependencies = _dependencies_by_claim(projection)
    memo = {}

    def fold(claim_id):
        if claim_id in memo:
            return memo[claim_id]
        dependency_rows = [fold(value) for value in sorted(dependencies[claim_id])]
        blockers = [
            {
                "schema": DEPENDENCY_BLOCKER_SCHEMA,
                "claim": _reference(projection["claims"][dependency_id]),
                "effective_validity": dependency_state["effective"],
            }
            for dependency_id, dependency_state in zip(
                sorted(dependencies[claim_id]), dependency_rows)
            if dependency_state["effective"] != "VALID"
        ]
        direct = direct_states[claim_id]
        if direct == "INVALIDATED":
            effective, basis = "INVALIDATED", "DIRECT_INVALIDATION"
        elif any(
                row["effective_validity"] == "INVALIDATED"
                for row in blockers):
            effective, basis = "INVALIDATED", "DEPENDENCY_INVALIDATION"
        elif direct == "UNDER_REVIEW":
            effective, basis = "UNDER_REVIEW", "DIRECT_UNDER_REVIEW"
        elif blockers:
            effective, basis = "UNDER_REVIEW", "DEPENDENCY_UNDER_REVIEW"
        else:
            effective, basis = "VALID", "ADMISSION_OR_EXPLICIT_REVALIDATION"
        memo[claim_id] = {
            "effective": effective,
            "basis": basis,
            "blockers": blockers,
        }
        return memo[claim_id]

    for claim_id in sorted(projection["claims"]):
        fold(claim_id)
    return memo


def _fold_body(
        manifest, validity_events, lifecycle_events,
        current_impact_proofs, context):
    projection = _manifest_projection(manifest, context)
    validity = _collect_unique(
        validity_events, "scientific_claim_validity_event",
        "validity events")
    lifecycle = _collect_unique(
        lifecycle_events, "scientific_claim_lifecycle_event",
        "lifecycle events")
    supplied_impacts = _collect_unique(
        current_impact_proofs, "scientific_claim_dependency_impact_proof",
        "current dependency-impact proofs")
    all_impacts = dict(supplied_impacts)
    for event in validity.values():
        identity = event["payload"]["initial_impact_proof"][
            "canonical_identity"]
        prior = all_impacts.setdefault(identity["id"], identity)
        _same_identity(prior, identity, "dependency-impact proof")

    manifest_resolver = {manifest["id"]: manifest}
    allowed_manifest_ids = {
        manifest["id"], *projection["ancestor_manifest_ids"]}
    for impact in all_impacts.values():
        referenced_manifest = impact["payload"]["admission_manifest"][
            "canonical_identity"]
        if referenced_manifest["id"] not in allowed_manifest_ids:
            raise ClaimStateConflict(
                "state event impact belongs to an unrelated admission universe")
        prior = manifest_resolver.setdefault(
            referenced_manifest["id"], referenced_manifest)
        _same_identity(
            prior, referenced_manifest, "dependency-impact admission manifest")

    closed_context = replace(
        projection["context"],
        admission_resolver=projection["receipts"],
        admission_manifest_resolver=manifest_resolver,
        impact_proof_resolver=all_impacts,
        validity_event_resolver=validity,
        lifecycle_event_resolver=lifecycle)
    for event in validity.values():
        _validate_validity_event_identity(event, closed_context)
    for event in lifecycle.values():
        _validate_lifecycle_event_identity(event, closed_context)
    for impact in all_impacts.values():
        _validate_impact_identity(impact, closed_context)

    validity_heads = _closed_event_heads(
        validity, projection, "validity")
    lifecycle_heads = _closed_event_heads(
        lifecycle, projection, "lifecycle")

    selected_impacts = []
    used_impact_ids = set()
    for claim_id, head in validity_heads.items():
        if head is None:
            continue
        matches = [
            impact for impact in all_impacts.values()
            if impact["payload"]["transition_assertion"] ==
                head["payload"]["assertion"] and
            impact["payload"]["admission_manifest"]["id"] == manifest["id"]
        ]
        if len(matches) != 1:
            raise ClaimStateConflict(
                "current validity head lacks one exact current-manifest "
                "dependency-impact proof")
        selected_impacts.append(_reference(matches[0]))
        used_impact_ids.add(matches[0]["id"])
    if set(supplied_impacts) - used_impact_ids:
        raise ValueError("state fold contains an unused current impact proof")
    selected_impacts.sort(key=CI.canonical_json)

    direct_states = {
        claim_id: (
            head["payload"]["assertion"]["to_state"]
            if head is not None else "VALID")
        for claim_id, head in validity_heads.items()
    }
    effective = _effective_states(projection, direct_states)

    receipt_by_claim = {
        receipt["payload"]["claim"]["id"]: receipt
        for receipt in projection["receipts"].values()
    }
    rows = []
    for claim_id in sorted(projection["claims"]):
        validity_head = validity_heads[claim_id]
        lifecycle_head = lifecycle_heads[claim_id]
        receipt = receipt_by_claim[claim_id]
        rows.append({
            "schema": CLAIM_STATE_ROW_SCHEMA,
            "claim": _reference(projection["claims"][claim_id]),
            "admission_receipt": _reference(receipt),
            "validity_head": _reference(
                validity_head if validity_head is not None else receipt),
            "direct_validity": direct_states[claim_id],
            "dependency_blockers": effective[claim_id]["blockers"],
            "effective_validity": effective[claim_id]["effective"],
            "effective_validity_basis": effective[claim_id]["basis"],
            "lifecycle_head": _reference(
                lifecycle_head if lifecycle_head is not None else receipt),
            "lifecycle_state": (
                lifecycle_head["payload"]["assertion"]["to_state"]
                if lifecycle_head is not None else "ACTIVE"),
        })
    rows.sort(key=CI.canonical_json)
    validity_refs = [_reference(value) for value in validity.values()]
    validity_refs.sort(key=CI.canonical_json)
    lifecycle_refs = [_reference(value) for value in lifecycle.values()]
    lifecycle_refs.sort(key=CI.canonical_json)
    body = {
        "schema": STATE_FOLD_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "admission_manifest": _reference(manifest),
        "validity_events": validity_refs,
        "lifecycle_events": lifecycle_refs,
        "current_dependency_impact_proofs": selected_impacts,
        "claim_states": rows,
        "state_accounting_sha256": _sha256(rows),
        "released_admission_established": False,
        "product_current_validity_established": False,
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_state_fold(
        admission_manifest, *, validity_events=(), lifecycle_events=(),
        current_impact_proofs=(), context):
    context = _fresh_transaction(context)
    manifest = _manifest_identity(admission_manifest)
    body = _fold_body(
        manifest, validity_events, lifecycle_events,
        current_impact_proofs, context)
    identity = _mint("scientific_claim_state_fold", body)
    document = _document("scientific_claim_state_fold", identity)
    _validate_document(document, "scientific_claim_state_fold")
    return document


def _validate_state_fold_identity(identity, context):
    _validate_profile_identity("scientific_claim_state_fold", identity)
    cached = _memo_identity(context, "state_folds", identity)
    if cached is not None:
        return cached
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "admission_manifest",
                "validity_events", "lifecycle_events",
                "current_dependency_impact_proofs", "claim_states",
                "state_accounting_sha256", "released_admission_established",
                "product_current_validity_established", "product_authority"} or
            body.get("schema") != STATE_FOLD_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("released_admission_established") is not False or
            body.get("product_current_validity_established") is not False or
            body.get("product_authority") is not False or
            not isinstance(body.get("state_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["state_accounting_sha256"])):
        raise ValueError("invalid scientific claim-state fold body")
    manifest = body["admission_manifest"]["canonical_identity"]
    K2.validate_identity_reference(body["admission_manifest"])
    expected = _fold_body(
        manifest,
        [row["canonical_identity"] for row in body["validity_events"]],
        [row["canonical_identity"] for row in body["lifecycle_events"]],
        [
            row["canonical_identity"]
            for row in body["current_dependency_impact_proofs"]
        ],
        context)
    if body != expected:
        raise ValueError("stored claim-state fold differs from fresh fold")
    return _memo_identity_store(context, "state_folds", identity, identity)


def validate_state_fold(document, context):
    context = _fresh_transaction(context)
    identity = _validate_document(document, "scientific_claim_state_fold")
    _validate_state_fold_identity(identity, context)
    return document


def registered_domains():
    return {
        profile_id: row["domain"] for profile_id, row in _PROFILES.items()
    }


def validation_suite_roles():
    return tuple(_VALIDATION_SUITE_ROLES)
