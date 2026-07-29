"""Proposal-only MC-4 post-admission completeness and release gates.

Scientific validity is only one axis of a publishable Atlas record.  This
module adds three orthogonal mechanism checks without granting product
authority:

* an independently replayed expected-run manifest is compared with both the
  declared roots and the complete logical CL/AS/AT closure of one physical
  claim bundle;
* availability events form exact scope-specific chains, with no-event meaning
  ``NOT_ESTABLISHED`` rather than available or unavailable; and
* current-policy coverage events form exact policy-specific chains, while a
  deterministic fold checks required claim keys and retains every active,
  effectively valid record, including records whose exact values may later
  form a typed scientific conflict.

Availability and policy coverage never change scientific validity.  Negative,
inconclusive, missing, no-op, sibling, or unclosed event histories block a
proposal gate; they do not refute a mathematical claim.  Exact components are
bound in every manifest/assertion, but all callbacks remain proposal-only.
Released content-bound components and the guarded product writer are separate
obligations.
"""

import copy
import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

import atlas_claim_bundle as BUNDLES
import atlas_claim_contract_registry as CONTRACTS
import atlas_claim_record as CLAIMS
import atlas_claim_state as STATE
import canonical_identity as CI
import kb_identity_v2 as K2


EXPECTED_MANIFEST_SCHEMA = "scientific-expected-run-item-manifest@v1"
EXPECTED_MANIFEST_BODY_SCHEMA = "scientific-expected-run-item-manifest-body@v1"
EXPECTED_ITEM_SCHEMA = "scientific-expected-run-item@v1"
EXPECTATION_VERDICT_SCHEMA = "scientific-expected-run-expectation-verdict@v1"
EXPECTED_RECEIPT_SCHEMA = "scientific-expected-run-completion-receipt@v1"
EXPECTED_RECEIPT_BODY_SCHEMA = (
    "scientific-expected-run-completion-receipt-body@v1")

AVAILABILITY_SCOPE_SCHEMA = "scientific-evidence-availability-scope@v1"
AVAILABILITY_SCOPE_BODY_SCHEMA = (
    "scientific-evidence-availability-scope-body@v1")
AVAILABILITY_SCOPE_VERDICT_SCHEMA = (
    "scientific-evidence-availability-scope-verdict@v1")
AVAILABILITY_EVENT_SCHEMA = "scientific-claim-availability-event@v1"
AVAILABILITY_EVENT_BODY_SCHEMA = (
    "scientific-claim-availability-event-body@v1")
AVAILABILITY_ASSERTION_SCHEMA = "scientific-claim-availability-transition@v1"
AVAILABILITY_VERDICT_SCHEMA = "scientific-claim-availability-verdict@v1"
AVAILABILITY_RESOURCE_SCHEMA = (
    "scientific-availability-resource-binding@v1")
AVAILABILITY_FOLD_SCHEMA = "scientific-claim-availability-fold@v1"
AVAILABILITY_FOLD_BODY_SCHEMA = (
    "scientific-claim-availability-fold-body@v1")
AVAILABILITY_ROW_SCHEMA = "scientific-claim-current-availability@v1"

POLICY_MANIFEST_SCHEMA = "scientific-current-policy-manifest@v1"
POLICY_MANIFEST_BODY_SCHEMA = "scientific-current-policy-manifest-body@v1"
POLICY_MANIFEST_VERDICT_SCHEMA = "scientific-current-policy-manifest-verdict@v1"
POLICY_EVENT_SCHEMA = "scientific-claim-policy-coverage-event@v1"
POLICY_EVENT_BODY_SCHEMA = "scientific-claim-policy-coverage-event-body@v1"
POLICY_ASSERTION_SCHEMA = "scientific-claim-policy-coverage-transition@v1"
POLICY_VERDICT_SCHEMA = "scientific-claim-policy-coverage-verdict@v1"
POLICY_FOLD_SCHEMA = "scientific-claim-policy-coverage-fold@v1"
POLICY_FOLD_BODY_SCHEMA = "scientific-claim-policy-coverage-fold-body@v1"
POLICY_CLAIM_ROW_SCHEMA = "scientific-claim-current-policy-coverage@v1"
POLICY_KEY_ROW_SCHEMA = "scientific-claim-key-policy-coverage@v1"

EVENT_PREDECESSOR_SCHEMA = "scientific-post-admission-event-predecessor@v1"

_ACTIVATION = "proposal-only"
_PROFILE_NAME = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_AVAILABILITY_STATES = frozenset({
    "AVAILABLE", "UNDER_REVIEW", "UNAVAILABLE"})
_POLICY_STATES = frozenset({
    "COVERED", "NOT_COVERED", "UNDER_REVIEW"})

_CONTRACT_REGISTRY, _CONTRACT_RAW = CONTRACTS.load_registry(
    expected_semantic_sha256=CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)

_PROFILE_IDS = (
    "scientific_claim_availability_event",
    "scientific_claim_availability_fold",
    "scientific_claim_policy_coverage_event",
    "scientific_claim_policy_coverage_fold",
    "scientific_current_policy_manifest",
    "scientific_evidence_availability_scope",
    "scientific_expected_run_manifest",
    "scientific_expected_run_receipt",
)
_PROFILES = MappingProxyType({
    profile_id: CONTRACTS.identity_profile(_CONTRACT_REGISTRY, profile_id)
    for profile_id in _PROFILE_IDS
})

_DOCUMENT_SPECS = MappingProxyType({
    "scientific_claim_availability_event": (
        AVAILABILITY_EVENT_SCHEMA, "event_id"),
    "scientific_claim_availability_fold": (
        AVAILABILITY_FOLD_SCHEMA, "availability_fold_id"),
    "scientific_claim_policy_coverage_event": (
        POLICY_EVENT_SCHEMA, "event_id"),
    "scientific_claim_policy_coverage_fold": (
        POLICY_FOLD_SCHEMA, "policy_fold_id"),
    "scientific_current_policy_manifest": (
        POLICY_MANIFEST_SCHEMA, "policy_manifest_id"),
    "scientific_evidence_availability_scope": (
        AVAILABILITY_SCOPE_SCHEMA, "availability_scope_id"),
    "scientific_expected_run_manifest": (
        EXPECTED_MANIFEST_SCHEMA, "expected_manifest_id"),
    "scientific_expected_run_receipt": (
        EXPECTED_RECEIPT_SCHEMA, "completion_receipt_id"),
})

_RECORD_SPECS = MappingProxyType({
    "assessment": (
        CLAIMS.ASSESSMENT_SCHEMA, "assessment_id",
        "scientific_assessment_record"),
    "attempt": (
        CLAIMS.ATTEMPT_SCHEMA, "attempt_id", "scientific_attempt_record"),
    "claim": (
        CLAIMS.CLAIM_SCHEMA, "claim_id", "scientific_claim_record"),
})
_RECORD_BY_DOMAIN = MappingProxyType({
    CONTRACTS.identity_profile(
        _CONTRACT_REGISTRY, profile_id)["domain"]: kind
    for kind, (_schema, _address, profile_id) in _RECORD_SPECS.items()
})


class ReleaseGateConflict(ValueError):
    """A closed post-admission history or current value set conflicts."""


@dataclass(frozen=True)
class ValidationContext:
    """Runtime-only proposal components and exact closed resolvers."""

    claim_context: object = None
    state_context: object = None
    dependency_resolver: object = None
    component_resolver: object = None
    expectation_validators: object = None
    claim_bundle_resolver: object = None
    expected_manifest_resolver: object = None
    availability_scope_resolver: object = None
    availability_scope_validators: object = None
    availability_event_resolver: object = None
    availability_validators: object = None
    policy_manifest_resolver: object = None
    policy_manifest_validators: object = None
    policy_event_resolver: object = None
    policy_coverage_validators: object = None
    state_fold_resolver: object = None
    support_resolver: object = None


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _profile(profile_id):
    try:
        return _PROFILES[profile_id]
    except KeyError as exc:
        raise ValueError("unknown post-admission identity profile") from exc


def _mint(profile_id, body):
    profile = _profile(profile_id)
    return CI.mint_identity(profile["domain"], profile["namespace"], body)


def _validate_profile_identity(profile_id, identity):
    if not isinstance(identity, dict):
        raise ValueError("post-admission identity must be an object")
    profile = _profile(profile_id)
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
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
        raise ValueError("post-admission address differs from its identity")
    return identity


def _identity_from_value(value, profile_id):
    schema, _id_field = _DOCUMENT_SPECS[profile_id]
    if isinstance(value, dict) and value.get("schema") == schema:
        return _validate_document(value, profile_id)
    return _validate_profile_identity(profile_id, value)


def _reference(identity):
    return K2.canonical_identity_reference(identity)


def _same_identity(left, right, label):
    CI.validate_identity(left)
    CI.validate_identity(right)
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise ValueError("%s binds a different exact identity" % label)


def _sha256(value):
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _profile_name(value, label):
    if not isinstance(value, str) or not _PROFILE_NAME.fullmatch(value):
        raise ValueError("%s is not a registered profile name" % label)
    return value


def _resolved(reference, resolver, label, *, profile_id=None):
    if resolver is None:
        raise ValueError("%s requires a closed resolver" % label)
    K2.validate_identity_reference(reference, resolver=resolver)
    identity = reference["canonical_identity"]
    if profile_id is not None:
        _validate_profile_identity(profile_id, identity)
    return identity


def _resolved_embedded(reference, resolver, label, *, profile_id=None):
    K2.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    if profile_id is not None:
        _validate_profile_identity(profile_id, identity)
    if resolver is not None:
        K2.validate_identity_reference(reference, resolver=resolver)
    return identity


def _canonical_references(values, label):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    rows = []
    for value in values:
        CI.validate_identity(value)
        rows.append(_reference(value))
    rows.sort(key=CI.canonical_json)
    if len({CI.canonical_json(row) for row in rows}) != len(rows):
        raise ValueError("%s contains a duplicate" % label)
    return rows


def _validate_reference_set(values, label, *, allow_empty=True):
    if not isinstance(values, list):
        raise ValueError("%s must be an array" % label)
    if not allow_empty and not values:
        raise ValueError("%s must be nonempty" % label)
    for value in values:
        K2.validate_identity_reference(value)
    if values != sorted(values, key=CI.canonical_json):
        raise ValueError("%s is not canonically ordered" % label)
    if len({CI.canonical_json(row) for row in values}) != len(values):
        raise ValueError("%s contains a duplicate" % label)
    return values


def _component(value, context, label):
    CI.validate_identity(value)
    return _resolved(
        _reference(value), context.component_resolver, label)


def _record_identity(value):
    if isinstance(value, dict) and value.get("schema") in {
            spec[0] for spec in _RECORD_SPECS.values()}:
        matches = [
            (kind, spec) for kind, spec in _RECORD_SPECS.items()
            if value.get("schema") == spec[0]
        ]
        kind, (_schema, address_field, _profile_id) = matches[0]
        identity = value.get("canonical_identity")
        if not isinstance(identity, dict) or value.get(address_field) != identity.get(
                "id"):
            raise ValueError("expected-run record document changed identity")
    else:
        identity = value
        if not isinstance(identity, dict):
            raise ValueError("expected-run item identity must be an object")
        kind = _RECORD_BY_DOMAIN.get(identity.get("domain"))
    if kind is None:
        raise ValueError("expected-run item has an unsupported record profile")
    _schema, _address_field, profile_id = _RECORD_SPECS[kind]
    profile = CONTRACTS.identity_profile(_CONTRACT_REGISTRY, profile_id)
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    return kind, identity


def _record_document(kind, identity):
    schema, address_field, _profile_id = _RECORD_SPECS[kind]
    return {
        "schema": schema,
        address_field: identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _expected_item_rows(values, label):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("%s must be a nonempty record array" % label)
    rows = []
    for value in values:
        kind, identity = _record_identity(value)
        rows.append({
            "schema": EXPECTED_ITEM_SCHEMA,
            "record_kind": kind,
            "record": _reference(identity),
        })
    rows.sort(key=CI.canonical_json)
    if len({CI.canonical_json(row) for row in rows}) != len(rows):
        raise ValueError("%s contains a duplicate logical record" % label)
    return rows


def _validate_expected_item_rows(values, label):
    if not isinstance(values, list) or not values:
        raise ValueError("%s must be a nonempty item array" % label)
    for row in values:
        if (
                not isinstance(row, dict) or
                set(row) != {"schema", "record_kind", "record"} or
                row.get("schema") != EXPECTED_ITEM_SCHEMA or
                row.get("record_kind") not in _RECORD_SPECS):
            raise ValueError("invalid expected-run item row")
        kind, identity = _record_identity(row["record"]["canonical_identity"])
        K2.validate_identity_reference(row["record"])
        if kind != row["record_kind"]:
            raise ValueError("expected-run record kind differs from identity")
    if values != sorted(values, key=CI.canonical_json):
        raise ValueError("%s is not canonically ordered" % label)
    if len({CI.canonical_json(row) for row in values}) != len(values):
        raise ValueError("%s contains a duplicate" % label)
    return values


def _validate_record_identity(identity, context):
    kind, identity = _record_identity(identity)
    if context.claim_context is None:
        raise ValueError("record replay requires a claim validation context")
    document = _record_document(kind, identity)
    if kind == "claim":
        CLAIMS.validate_claim_record(document, context.claim_context)
    elif kind == "assessment":
        CLAIMS.validate_assessment_record(document, context.claim_context)
    else:
        CLAIMS.validate_attempt_record(document, context.claim_context)
    return kind, identity


def _validate_expected_manifest_identity(identity, context):
    _validate_profile_identity("scientific_expected_run_manifest", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "run_spec", "output_contract",
                "expectation_profile", "expectation_component",
                "expected_roots", "expected_logical_closure",
                "expected_root_count", "expected_logical_count",
                "root_accounting_sha256", "logical_accounting_sha256",
                "product_authority"} or
            body.get("schema") != EXPECTED_MANIFEST_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False or
            not isinstance(body.get("expected_root_count"), int) or
            isinstance(body.get("expected_root_count"), bool) or
            not isinstance(body.get("expected_logical_count"), int) or
            isinstance(body.get("expected_logical_count"), bool) or
            not isinstance(body.get("root_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["root_accounting_sha256"]) or
            not isinstance(body.get("logical_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["logical_accounting_sha256"])):
        raise ValueError("invalid expected-run manifest body")
    run_spec = _resolved(
        body["run_spec"], context.dependency_resolver, "expected-run spec")
    output_contract = _resolved(
        body["output_contract"], context.dependency_resolver,
        "expected-run output contract")
    component = _resolved(
        body["expectation_component"], context.component_resolver,
        "expected-run component")
    profile = _profile_name(
        body["expectation_profile"], "expectation profile")
    roots = _validate_expected_item_rows(
        body["expected_roots"], "expected roots")
    closure = _validate_expected_item_rows(
        body["expected_logical_closure"], "expected logical closure")
    root_keys = {CI.canonical_json(row) for row in roots}
    closure_keys = {CI.canonical_json(row) for row in closure}
    if not root_keys.issubset(closure_keys):
        raise ValueError("expected roots are outside expected logical closure")
    if (
            body["expected_root_count"] != len(roots) or
            body["expected_logical_count"] != len(closure) or
            body["root_accounting_sha256"] != _sha256(roots) or
            body["logical_accounting_sha256"] != _sha256(closure)):
        raise ValueError("expected-run item accounting changed")
    validator = (
        context.expectation_validators.get(profile)
        if isinstance(context.expectation_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("expected-run profile has no proposal validator")
    verdict = validator(
        _copy_exact(run_spec),
        output_contract=_copy_exact(output_contract),
        expected_roots=_copy_exact(roots),
        expected_logical_closure=_copy_exact(closure),
        component=_copy_exact(component))
    expected = {
        "schema": EXPECTATION_VERDICT_SCHEMA,
        "expectation_profile": profile,
        "outcome": "COMPLETE_EXPECTED_ITEM_COVER",
        "run_spec": _reference(run_spec),
        "output_contract": _reference(output_contract),
        "expectation_component": _reference(component),
        "expected_roots": roots,
        "expected_logical_closure": closure,
    }
    if verdict != expected:
        raise ValueError("expected-run replay did not establish exact coverage")
    CI.canonical_bytes(body)
    return identity


def mint_expected_run_manifest(
        run_spec, output_contract, expected_roots, expected_logical_closure,
        *, expectation_profile, expectation_component, context):
    CI.validate_identity(run_spec)
    CI.validate_identity(output_contract)
    roots = _expected_item_rows(expected_roots, "expected roots")
    closure = _expected_item_rows(
        expected_logical_closure, "expected logical closure")
    body = {
        "schema": EXPECTED_MANIFEST_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "run_spec": _reference(run_spec),
        "output_contract": _reference(output_contract),
        "expectation_profile": _profile_name(
            expectation_profile, "expectation profile"),
        "expectation_component": _reference(
            _component(
                expectation_component, context, "expected-run component")),
        "expected_roots": roots,
        "expected_logical_closure": closure,
        "expected_root_count": len(roots),
        "expected_logical_count": len(closure),
        "root_accounting_sha256": _sha256(roots),
        "logical_accounting_sha256": _sha256(closure),
        "product_authority": False,
    }
    identity = _mint("scientific_expected_run_manifest", body)
    document = _document("scientific_expected_run_manifest", identity)
    _validate_expected_manifest_identity(identity, context)
    return document


def validate_expected_run_manifest(document, context):
    identity = _validate_document(
        document, "scientific_expected_run_manifest")
    _validate_expected_manifest_identity(identity, context)
    return document


def _bundle_document(identity):
    return {
        "schema": BUNDLES.BUNDLE_SCHEMA,
        "bundle_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _bundle_identity(value):
    if isinstance(value, dict) and value.get("schema") == BUNDLES.BUNDLE_SCHEMA:
        BUNDLES.validate_physical_bundle(value)
        return value["canonical_identity"]
    identity = value
    CI.validate_identity(identity)
    BUNDLES.validate_physical_bundle(_bundle_document(identity))
    return identity


def _closed_record_context(logical_documents, context):
    records = {kind: {} for kind in _RECORD_SPECS}
    for document in logical_documents:
        kind, identity = _record_identity(document)
        prior = records[kind].setdefault(identity["id"], identity)
        _same_identity(prior, identity, "claim-bundle logical item")
    if context.claim_context is None:
        raise ValueError("expected-run receipt requires a claim context")
    claim_context = replace(
        context.claim_context,
        claim_resolver=records["claim"],
        assessment_resolver=records["assessment"],
        attempt_resolver=records["attempt"])
    return replace(context, claim_context=claim_context)


def _validate_expected_receipt_identity(identity, context):
    _validate_profile_identity("scientific_expected_run_receipt", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "expected_manifest", "claim_bundle",
                "matched_root_count", "matched_logical_count",
                "root_accounting_sha256", "logical_accounting_sha256",
                "comparison_outcome", "product_authority"} or
            body.get("schema") != EXPECTED_RECEIPT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("comparison_outcome") != "EXACT_ROOT_AND_LOGICAL_CLOSURE_MATCH" or
            body.get("product_authority") is not False):
        raise ValueError("invalid expected-run completion receipt")
    manifest = _resolved_embedded(
        body["expected_manifest"], context.expected_manifest_resolver,
        "expected-run manifest", profile_id="scientific_expected_run_manifest")
    _validate_expected_manifest_identity(manifest, context)
    bundle = _resolved(
        body["claim_bundle"], context.claim_bundle_resolver,
        "expected-run claim bundle")
    bundle_document = _bundle_document(bundle)
    roots = BUNDLES.unpack_documents(bundle_document)
    logical = BUNDLES.unpack_logical_items(bundle_document)
    actual_roots = _expected_item_rows(roots, "produced roots")
    actual_logical = _expected_item_rows(logical, "produced logical closure")
    manifest_body = manifest["payload"]
    if (
            actual_roots != manifest_body["expected_roots"] or
            actual_logical != manifest_body["expected_logical_closure"]):
        raise ReleaseGateConflict(
            "produced claim bundle differs from independently expected items")
    closed_context = _closed_record_context(logical, context)
    for document in logical:
        _kind, record = _record_identity(document)
        _validate_record_identity(record, closed_context)
    if (
            body.get("matched_root_count") != len(actual_roots) or
            body.get("matched_logical_count") != len(actual_logical) or
            body.get("root_accounting_sha256") != _sha256(actual_roots) or
            body.get("logical_accounting_sha256") != _sha256(actual_logical)):
        raise ValueError("expected-run completion accounting changed")
    CI.canonical_bytes(body)
    return identity


def mint_expected_run_receipt(expected_manifest, claim_bundle, *, context):
    manifest = _identity_from_value(
        expected_manifest, "scientific_expected_run_manifest")
    _validate_expected_manifest_identity(manifest, context)
    bundle = _bundle_identity(claim_bundle)
    if context.claim_bundle_resolver is not None:
        _resolved(
            _reference(bundle), context.claim_bundle_resolver,
            "expected-run claim bundle")
    bundle_document = _bundle_document(bundle)
    roots = _expected_item_rows(
        BUNDLES.unpack_documents(bundle_document), "produced roots")
    logical = _expected_item_rows(
        BUNDLES.unpack_logical_items(bundle_document),
        "produced logical closure")
    body = {
        "schema": EXPECTED_RECEIPT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "expected_manifest": _reference(manifest),
        "claim_bundle": _reference(bundle),
        "matched_root_count": len(roots),
        "matched_logical_count": len(logical),
        "root_accounting_sha256": _sha256(roots),
        "logical_accounting_sha256": _sha256(logical),
        "comparison_outcome": "EXACT_ROOT_AND_LOGICAL_CLOSURE_MATCH",
        "product_authority": False,
    }
    identity = _mint("scientific_expected_run_receipt", body)
    document = _document("scientific_expected_run_receipt", identity)
    _validate_expected_receipt_identity(identity, context)
    return document


def validate_expected_run_receipt(document, context):
    identity = _validate_document(
        document, "scientific_expected_run_receipt")
    _validate_expected_receipt_identity(identity, context)
    return document


def _state_fold_document(identity):
    return {
        "schema": STATE.STATE_FOLD_SCHEMA,
        "state_fold_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _validated_state_fold(value, context):
    if context.state_context is None:
        raise ValueError("post-admission fold requires a claim-state context")
    if isinstance(value, dict) and value.get("schema") == STATE.STATE_FOLD_SCHEMA:
        identity = value.get("canonical_identity")
        if value.get("state_fold_id") != identity.get("id"):
            raise ValueError("claim-state fold document changed identity")
    else:
        identity = value
    state_profile = CONTRACTS.identity_profile(
        _CONTRACT_REGISTRY, "scientific_claim_state_fold")
    CI.validate_identity(
        identity,
        expected_domain=state_profile["domain"],
        expected_namespace=state_profile["namespace"])
    if context.state_fold_resolver is not None:
        try:
            resolved = (
                context.state_fold_resolver(identity["id"])
                if callable(context.state_fold_resolver)
                else context.state_fold_resolver[identity["id"]])
        except (KeyError, TypeError) as exc:
            raise ValueError(
                "claim-state fold does not resolve in the closed registry") from exc
        if resolved is not identity:
            _same_identity(identity, resolved, "claim-state fold")
    STATE.validate_state_fold(
        _state_fold_document(identity), context.state_context)
    return identity


def _claim_from_value(value):
    kind, identity = _record_identity(value)
    if kind != "claim":
        raise ValueError("post-admission event target must be a claim record")
    return identity


def _validate_availability_scope_identity(identity, context):
    _validate_profile_identity(
        "scientific_evidence_availability_scope", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "scope_profile", "resource_catalog",
                "scope_component", "product_authority"} or
            body.get("schema") != AVAILABILITY_SCOPE_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False):
        raise ValueError("invalid evidence-availability scope body")
    profile = _profile_name(body["scope_profile"], "availability scope profile")
    catalog = _resolved(
        body["resource_catalog"], context.dependency_resolver,
        "availability resource catalog")
    component = _resolved(
        body["scope_component"], context.component_resolver,
        "availability-scope component")
    validator = (
        context.availability_scope_validators.get(profile)
        if isinstance(context.availability_scope_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("availability scope has no proposal validator")
    verdict = validator(
        _copy_exact(catalog), component=_copy_exact(component))
    expected = {
        "schema": AVAILABILITY_SCOPE_VERDICT_SCHEMA,
        "scope_profile": profile,
        "outcome": "CLOSED_RESOURCE_CATALOG",
        "resource_catalog": _reference(catalog),
        "scope_component": _reference(component),
        "product_authority": False,
    }
    if verdict != expected:
        raise ValueError("availability scope is not a closed resource catalog")
    CI.canonical_bytes(body)
    return identity


def mint_availability_scope(
        resource_catalog, *, scope_profile, scope_component, context):
    CI.validate_identity(resource_catalog)
    body = {
        "schema": AVAILABILITY_SCOPE_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "scope_profile": _profile_name(
            scope_profile, "availability scope profile"),
        "resource_catalog": _reference(resource_catalog),
        "scope_component": _reference(_component(
            scope_component, context, "availability-scope component")),
        "product_authority": False,
    }
    identity = _mint("scientific_evidence_availability_scope", body)
    document = _document(
        "scientific_evidence_availability_scope", identity)
    _validate_availability_scope_identity(identity, context)
    return document


def validate_availability_scope(document, context):
    identity = _validate_document(
        document, "scientific_evidence_availability_scope")
    _validate_availability_scope_identity(identity, context)
    return document


def _availability_resources(values):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("availability resource inventory must be nonempty")
    rows = []
    for value in values:
        if (
                not isinstance(value, dict) or
                set(value) != {"schema", "role", "resource"} or
                value.get("schema") != AVAILABILITY_RESOURCE_SCHEMA):
            raise ValueError("invalid availability resource binding")
        role = _profile_name(value["role"], "availability resource role")
        CI.canonical_bytes(value["resource"])
        rows.append({
            "schema": AVAILABILITY_RESOURCE_SCHEMA,
            "role": role,
            "resource": _copy_exact(value["resource"]),
        })
    rows.sort(key=CI.canonical_json)
    if len({CI.canonical_json(row) for row in rows}) != len(rows):
        raise ValueError("availability resource inventory contains a duplicate")
    return rows


def availability_resource(role, resource):
    return _availability_resources([{
        "schema": AVAILABILITY_RESOURCE_SCHEMA,
        "role": role,
        "resource": resource,
    }])[0]


def _event_predecessor(value, profile_id, event_schema):
    if value is None:
        return {
            "schema": EVENT_PREDECESSOR_SCHEMA,
            "kind": "none",
        }
    identity = _identity_from_value(value, profile_id)
    return {
        "schema": EVENT_PREDECESSOR_SCHEMA,
        "kind": "event",
        "reference": _reference(identity),
    }


def _validate_event_predecessor(predecessor):
    if not isinstance(predecessor, dict):
        raise ValueError("invalid post-admission event predecessor")
    if predecessor.get("kind") == "none":
        if set(predecessor) != {"schema", "kind"}:
            raise ValueError("invalid initial event predecessor")
    elif predecessor.get("kind") == "event":
        if set(predecessor) != {"schema", "kind", "reference"}:
            raise ValueError("invalid event predecessor reference")
        K2.validate_identity_reference(predecessor["reference"])
    else:
        raise ValueError("unknown post-admission event predecessor kind")
    if predecessor.get("schema") != EVENT_PREDECESSOR_SCHEMA:
        raise ValueError("invalid post-admission predecessor schema")
    return predecessor


def _support_rows(values, context, label):
    rows = _canonical_references(values, label)
    if not rows:
        raise ValueError("%s must be nonempty" % label)
    for row in rows:
        _resolved(row, context.support_resolver, label)
    return rows


def _availability_predecessor_state(
        predecessor, target, scope, context, *, seen=None):
    _validate_event_predecessor(predecessor)
    if predecessor["kind"] == "none":
        return "NOT_ESTABLISHED", None
    event = _resolved(
        predecessor["reference"], context.availability_event_resolver,
        "availability predecessor",
        profile_id="scientific_claim_availability_event")
    _validate_availability_event_identity(event, context, seen=seen)
    assertion = event["payload"]["assertion"]
    _same_identity(
        target, assertion["target_claim"]["canonical_identity"],
        "availability predecessor target")
    _same_identity(
        scope, assertion["availability_scope"]["canonical_identity"],
        "availability predecessor scope")
    return assertion["to_state"], event


def _validate_availability_assertion(assertion, context, *, seen=None):
    if (
            not isinstance(assertion, dict) or
            set(assertion) != {
                "schema", "target_claim", "availability_scope", "predecessor",
                "from_state", "to_state", "validator_profile",
                "validator_component", "resource_inventory", "support",
                "scientific_validity_effect"} or
            assertion.get("schema") != AVAILABILITY_ASSERTION_SCHEMA or
            assertion.get("from_state") not in
                _AVAILABILITY_STATES.union({"NOT_ESTABLISHED"}) or
            assertion.get("to_state") not in _AVAILABILITY_STATES or
            assertion["from_state"] == assertion["to_state"] or
            assertion.get("scientific_validity_effect") != "NONE"):
        raise ValueError("invalid or no-op availability transition")
    target = assertion["target_claim"]["canonical_identity"]
    K2.validate_identity_reference(assertion["target_claim"])
    target = _claim_from_value(target)
    _validate_record_identity(target, context)
    scope = _resolved_embedded(
        assertion["availability_scope"], context.availability_scope_resolver,
        "availability scope",
        profile_id="scientific_evidence_availability_scope")
    _validate_availability_scope_identity(scope, context)
    prior_state, _prior = _availability_predecessor_state(
        assertion["predecessor"], target, scope, context, seen=seen)
    if prior_state != assertion["from_state"]:
        raise ValueError("availability predecessor state changed")
    profile = _profile_name(
        assertion["validator_profile"], "availability validator profile")
    component = _resolved(
        assertion["validator_component"], context.component_resolver,
        "availability validator component")
    resources = _availability_resources(assertion["resource_inventory"])
    if resources != assertion["resource_inventory"]:
        raise ValueError("availability resource inventory is not canonical")
    _validate_reference_set(
        assertion["support"], "availability support", allow_empty=False)
    support = [
        _resolved(row, context.support_resolver, "availability support")
        for row in assertion["support"]
    ]
    validator = (
        context.availability_validators.get(profile)
        if isinstance(context.availability_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("availability transition has no proposal validator")
    verdict = validator(
        _copy_exact(target),
        availability_scope=_copy_exact(scope),
        to_state=assertion["to_state"],
        resource_inventory=_copy_exact(resources),
        resolved_support=[_copy_exact(row) for row in support],
        component=_copy_exact(component))
    expected = {
        "schema": AVAILABILITY_VERDICT_SCHEMA,
        "validator_profile": profile,
        "outcome": "VALID",
        "target_claim": _reference(target),
        "availability_scope": _reference(scope),
        "to_state": assertion["to_state"],
        "resource_inventory": resources,
        "validated_support": [_reference(row) for row in support],
        "validator_component": _reference(component),
        "scientific_validity_effect": "NONE",
    }
    if verdict != expected:
        raise ValueError("availability evidence did not establish transition")
    CI.canonical_bytes(assertion)
    return assertion


def prepare_availability_transition(
        claim, availability_scope, predecessor, to_state, *,
        validator_profile, validator_component, resource_inventory, support,
        context):
    target = _claim_from_value(claim)
    scope = _identity_from_value(
        availability_scope, "scientific_evidence_availability_scope")
    predecessor_row = _event_predecessor(
        predecessor, "scientific_claim_availability_event",
        AVAILABILITY_EVENT_SCHEMA)
    from_state, _prior = _availability_predecessor_state(
        predecessor_row, target, scope, context)
    assertion = {
        "schema": AVAILABILITY_ASSERTION_SCHEMA,
        "target_claim": _reference(target),
        "availability_scope": _reference(scope),
        "predecessor": predecessor_row,
        "from_state": from_state,
        "to_state": to_state,
        "validator_profile": _profile_name(
            validator_profile, "availability validator profile"),
        "validator_component": _reference(_component(
            validator_component, context, "availability validator component")),
        "resource_inventory": _availability_resources(resource_inventory),
        "support": _support_rows(
            support, context, "availability support"),
        "scientific_validity_effect": "NONE",
    }
    _validate_availability_assertion(assertion, context)
    return assertion


def _validate_availability_event_identity(identity, context, *, seen=None):
    _validate_profile_identity("scientific_claim_availability_event", identity)
    seen = set() if seen is None else set(seen)
    if identity["id"] in seen:
        raise ReleaseGateConflict("availability event chain contains a cycle")
    seen.add(identity["id"])
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "assertion", "product_authority"} or
            body.get("schema") != AVAILABILITY_EVENT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False):
        raise ValueError("invalid claim-availability event body")
    _validate_availability_assertion(body["assertion"], context, seen=seen)
    CI.canonical_bytes(body)
    return identity


def mint_availability_event(transition_assertion, *, context):
    body = {
        "schema": AVAILABILITY_EVENT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "assertion": _copy_exact(transition_assertion),
        "product_authority": False,
    }
    identity = _mint("scientific_claim_availability_event", body)
    document = _document("scientific_claim_availability_event", identity)
    _validate_availability_event_identity(identity, context)
    return document


def validate_availability_event(document, context):
    identity = _validate_document(
        document, "scientific_claim_availability_event")
    _validate_availability_event_identity(identity, context)
    return document


def _collect_events(values, profile_id, label):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    result = {}
    for value in values:
        identity = _identity_from_value(value, profile_id)
        if identity["id"] in result:
            _same_identity(result[identity["id"]], identity, label)
            raise ValueError("%s contains a duplicate" % label)
        result[identity["id"]] = identity
    return result


def _closed_heads(events, claims, *, scope_id, axis):
    by_claim = {claim_id: [] for claim_id in claims}
    consumed = set()
    for event in events.values():
        assertion = event["payload"]["assertion"]
        claim_id = assertion["target_claim"]["id"]
        if claim_id not in by_claim:
            raise ValueError("post-admission event targets an unadmitted claim")
        bound_scope = (
            assertion["availability_scope"]["id"]
            if axis == "availability" else assertion["policy_manifest"]["id"])
        if bound_scope != scope_id:
            raise ReleaseGateConflict(
                "post-admission event belongs to a different exact scope")
        by_claim[claim_id].append(event)
        predecessor = assertion["predecessor"]
        if predecessor["kind"] == "event":
            prior_id = predecessor["reference"]["id"]
            if prior_id not in events:
                raise ValueError("post-admission event history is not closed")
            if prior_id in consumed:
                raise ReleaseGateConflict(
                    "post-admission event history has sibling heads")
            consumed.add(prior_id)
    heads = {}
    for claim_id, rows in by_claim.items():
        candidates = [row for row in rows if row["id"] not in consumed]
        if len(candidates) > 1:
            raise ReleaseGateConflict(
                "one claim has sibling post-admission event heads")
        if rows and len(candidates) != 1:
            raise ReleaseGateConflict(
                "post-admission event history has no exact head")
        heads[claim_id] = candidates[0] if candidates else None
    return heads


def _availability_fold_body(state_fold, scope, events, context):
    state = _validated_state_fold(state_fold, context)
    _validate_availability_scope_identity(scope, context)
    event_map = _collect_events(
        events, "scientific_claim_availability_event",
        "availability events")
    closed_context = replace(
        context, availability_event_resolver=event_map)
    for event in event_map.values():
        _validate_availability_event_identity(event, closed_context)
    state_rows = state["payload"]["claim_states"]
    claims = {
        row["claim"]["id"]: row["claim"]["canonical_identity"]
        for row in state_rows
    }
    heads = _closed_heads(
        event_map, claims, scope_id=scope["id"], axis="availability")
    current = []
    missing = False
    blocked = False
    for state_row in state_rows:
        claim_id = state_row["claim"]["id"]
        head = heads[claim_id]
        availability = (
            head["payload"]["assertion"]["to_state"]
            if head is not None else "NOT_ESTABLISHED")
        if availability == "NOT_ESTABLISHED":
            missing = True
        elif availability != "AVAILABLE":
            blocked = True
        current.append({
            "schema": AVAILABILITY_ROW_SCHEMA,
            "claim": _reference(claims[claim_id]),
            "direct_validity": state_row["direct_validity"],
            "effective_validity": state_row["effective_validity"],
            "lifecycle_state": state_row["lifecycle_state"],
            "availability_head": (
                _reference(head) if head is not None else None),
            "availability_state": availability,
            "scientific_validity_effect": "NONE",
        })
    current.sort(key=CI.canonical_json)
    if blocked:
        outcome = "BLOCKED"
    elif missing:
        outcome = "NOT_ESTABLISHED"
    else:
        outcome = "AVAILABLE"
    event_refs = [_reference(row) for row in event_map.values()]
    event_refs.sort(key=CI.canonical_json)
    body = {
        "schema": AVAILABILITY_FOLD_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "claim_state_fold": _reference(state),
        "availability_scope": _reference(scope),
        "availability_events": event_refs,
        "claim_availability": current,
        "availability_outcome": outcome,
        "availability_accounting_sha256": _sha256(current),
        "scientific_validity_effect": "NONE",
        "product_current_availability_established": False,
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_availability_fold(
        claim_state_fold, availability_scope, *, availability_events=(),
        context):
    scope = _identity_from_value(
        availability_scope, "scientific_evidence_availability_scope")
    body = _availability_fold_body(
        claim_state_fold, scope, availability_events, context)
    identity = _mint("scientific_claim_availability_fold", body)
    document = _document("scientific_claim_availability_fold", identity)
    _validate_document(document, "scientific_claim_availability_fold")
    return document


def _validate_availability_fold_identity(identity, context):
    _validate_profile_identity("scientific_claim_availability_fold", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "claim_state_fold",
                "availability_scope", "availability_events",
                "claim_availability", "availability_outcome",
                "availability_accounting_sha256",
                "scientific_validity_effect",
                "product_current_availability_established",
                "product_authority"} or
            body.get("schema") != AVAILABILITY_FOLD_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("scientific_validity_effect") != "NONE" or
            body.get("product_current_availability_established") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid claim-availability fold body")
    state = body["claim_state_fold"]["canonical_identity"]
    K2.validate_identity_reference(body["claim_state_fold"])
    scope = _resolved_embedded(
        body["availability_scope"], context.availability_scope_resolver,
        "availability scope",
        profile_id="scientific_evidence_availability_scope")
    expected = _availability_fold_body(
        state, scope,
        [row["canonical_identity"] for row in body["availability_events"]],
        context)
    if body != expected:
        raise ValueError("stored availability fold differs from fresh fold")
    return identity


def validate_availability_fold(document, context):
    identity = _validate_document(
        document, "scientific_claim_availability_fold")
    _validate_availability_fold_identity(identity, context)
    return document


def _claim_key_identity(value):
    identity = value
    profile = CONTRACTS.identity_profile(
        _CONTRACT_REGISTRY, "scientific_claim_key")
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    return identity


def _claim_key_references(values, label, *, allow_empty):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    if not allow_empty and not values:
        raise ValueError("%s must be nonempty" % label)
    rows = [_reference(_claim_key_identity(value)) for value in values]
    rows.sort(key=CI.canonical_json)
    if len({CI.canonical_json(row) for row in rows}) != len(rows):
        raise ValueError("%s contains a duplicate claim key" % label)
    return rows


def _validate_claim_key_references(values, label, context, *, allow_empty):
    _validate_reference_set(values, label, allow_empty=allow_empty)
    for row in values:
        identity = _claim_key_identity(row["canonical_identity"])
        if context.claim_context is None:
            raise ValueError("policy manifest requires a claim context")
        CLAIMS.validate_claim_key(identity, context.claim_context)
    return values


def _suite_document(identity):
    return {
        "schema": STATE.VALIDATION_SUITE_SCHEMA,
        "validation_suite_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _validated_suite(value, context):
    if context.state_context is None:
        raise ValueError("policy manifest requires a state context")
    if isinstance(value, dict) and value.get("schema") == STATE.VALIDATION_SUITE_SCHEMA:
        identity = value.get("canonical_identity")
        if value.get("validation_suite_id") != identity.get("id"):
            raise ValueError("validation-suite document changed identity")
    else:
        identity = value
    profile = CONTRACTS.identity_profile(
        _CONTRACT_REGISTRY, "scientific_claim_validation_suite_manifest")
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    STATE.validate_validation_suite(
        _suite_document(identity), context.state_context)
    return identity


def _validate_policy_manifest_identity(identity, context):
    _validate_profile_identity("scientific_current_policy_manifest", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "target_object", "validation_suite",
                "policy_profile", "policy_component", "policy_inputs",
                "required_claim_keys", "optional_claim_keys",
                "required_key_count", "optional_key_count",
                "claim_key_accounting_sha256", "product_authority"} or
            body.get("schema") != POLICY_MANIFEST_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False or
            not isinstance(body.get("required_key_count"), int) or
            isinstance(body.get("required_key_count"), bool) or
            not isinstance(body.get("optional_key_count"), int) or
            isinstance(body.get("optional_key_count"), bool) or
            not isinstance(body.get("claim_key_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["claim_key_accounting_sha256"])):
        raise ValueError("invalid current-policy manifest body")
    target = _resolved(
        body["target_object"], context.dependency_resolver,
        "policy target object")
    suite = _validated_suite(
        body["validation_suite"]["canonical_identity"], context)
    if context.state_context.validation_suite_resolver is not None:
        _resolved(
            body["validation_suite"],
            context.state_context.validation_suite_resolver,
            "policy validation suite")
    profile = _profile_name(body["policy_profile"], "current policy profile")
    component = _resolved(
        body["policy_component"], context.component_resolver,
        "current-policy component")
    _validate_reference_set(
        body["policy_inputs"], "current-policy inputs", allow_empty=False)
    inputs = [
        _resolved(row, context.dependency_resolver, "current-policy input")
        for row in body["policy_inputs"]
    ]
    required = _validate_claim_key_references(
        body["required_claim_keys"], "required claim keys", context,
        allow_empty=False)
    optional = _validate_claim_key_references(
        body["optional_claim_keys"], "optional claim keys", context,
        allow_empty=True)
    if (
            {row["id"] for row in required} &
            {row["id"] for row in optional}):
        raise ValueError("one claim key is both required and optional")
    if (
            body["required_key_count"] != len(required) or
            body["optional_key_count"] != len(optional) or
            body["claim_key_accounting_sha256"] != _sha256({
                "required": required, "optional": optional})):
        raise ValueError("current-policy claim-key accounting changed")
    validator = (
        context.policy_manifest_validators.get(profile)
        if isinstance(context.policy_manifest_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("current policy has no proposal manifest validator")
    verdict = validator(
        _copy_exact(target),
        validation_suite=_copy_exact(suite),
        required_claim_keys=_copy_exact(required),
        optional_claim_keys=_copy_exact(optional),
        policy_inputs=[_copy_exact(row) for row in inputs],
        component=_copy_exact(component))
    expected = {
        "schema": POLICY_MANIFEST_VERDICT_SCHEMA,
        "policy_profile": profile,
        "outcome": "COMPLETE_CURRENT_POLICY_SCOPE",
        "target_object": _reference(target),
        "validation_suite": _reference(suite),
        "required_claim_keys": required,
        "optional_claim_keys": optional,
        "policy_inputs": [_reference(row) for row in inputs],
        "policy_component": _reference(component),
        "product_authority": False,
    }
    if verdict != expected:
        raise ValueError("current-policy replay did not establish exact scope")
    CI.canonical_bytes(body)
    return identity


def mint_policy_manifest(
        target_object, validation_suite, *, policy_profile, policy_component,
        policy_inputs, required_claim_keys, optional_claim_keys=(), context):
    CI.validate_identity(target_object)
    suite = _validated_suite(validation_suite, context)
    required = _claim_key_references(
        required_claim_keys, "required claim keys", allow_empty=False)
    optional = _claim_key_references(
        optional_claim_keys, "optional claim keys", allow_empty=True)
    inputs = _canonical_references(policy_inputs, "current-policy inputs")
    if not inputs:
        raise ValueError("current-policy inputs must be nonempty")
    body = {
        "schema": POLICY_MANIFEST_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "target_object": _reference(target_object),
        "validation_suite": _reference(suite),
        "policy_profile": _profile_name(
            policy_profile, "current policy profile"),
        "policy_component": _reference(_component(
            policy_component, context, "current-policy component")),
        "policy_inputs": inputs,
        "required_claim_keys": required,
        "optional_claim_keys": optional,
        "required_key_count": len(required),
        "optional_key_count": len(optional),
        "claim_key_accounting_sha256": _sha256({
            "required": required, "optional": optional}),
        "product_authority": False,
    }
    identity = _mint("scientific_current_policy_manifest", body)
    document = _document("scientific_current_policy_manifest", identity)
    _validate_policy_manifest_identity(identity, context)
    return document


def validate_policy_manifest(document, context):
    identity = _validate_document(
        document, "scientific_current_policy_manifest")
    _validate_policy_manifest_identity(identity, context)
    return document


def _policy_predecessor_state(
        predecessor, target, policy, context, *, seen=None):
    _validate_event_predecessor(predecessor)
    if predecessor["kind"] == "none":
        return "NOT_ESTABLISHED", None
    event = _resolved(
        predecessor["reference"], context.policy_event_resolver,
        "policy-coverage predecessor",
        profile_id="scientific_claim_policy_coverage_event")
    _validate_policy_event_identity(event, context, seen=seen)
    assertion = event["payload"]["assertion"]
    _same_identity(
        target, assertion["target_claim"]["canonical_identity"],
        "policy predecessor target")
    _same_identity(
        policy, assertion["policy_manifest"]["canonical_identity"],
        "policy predecessor manifest")
    return assertion["to_state"], event


def _validate_policy_assertion(assertion, context, *, seen=None):
    if (
            not isinstance(assertion, dict) or
            set(assertion) != {
                "schema", "target_claim", "policy_manifest", "predecessor",
                "from_state", "to_state", "validator_profile",
                "validator_component", "support", "scientific_validity_effect"} or
            assertion.get("schema") != POLICY_ASSERTION_SCHEMA or
            assertion.get("from_state") not in
                _POLICY_STATES.union({"NOT_ESTABLISHED"}) or
            assertion.get("to_state") not in _POLICY_STATES or
            assertion["from_state"] == assertion["to_state"] or
            assertion.get("scientific_validity_effect") != "NONE"):
        raise ValueError("invalid or no-op policy-coverage transition")
    target = assertion["target_claim"]["canonical_identity"]
    K2.validate_identity_reference(assertion["target_claim"])
    target = _claim_from_value(target)
    _validate_record_identity(target, context)
    policy = _resolved_embedded(
        assertion["policy_manifest"], context.policy_manifest_resolver,
        "current-policy manifest",
        profile_id="scientific_current_policy_manifest")
    _validate_policy_manifest_identity(policy, context)
    claim_key = target["payload"]["assertion"]["claim_key"]
    policy_key_ids = {
        row["id"] for field in ("required_claim_keys", "optional_claim_keys")
        for row in policy["payload"][field]
    }
    if claim_key["id"] not in policy_key_ids:
        raise ValueError("policy event targets a claim outside policy scope")
    prior_state, _prior = _policy_predecessor_state(
        assertion["predecessor"], target, policy, context, seen=seen)
    if prior_state != assertion["from_state"]:
        raise ValueError("policy-coverage predecessor state changed")
    profile = _profile_name(
        assertion["validator_profile"], "policy-coverage validator profile")
    component = _resolved(
        assertion["validator_component"], context.component_resolver,
        "policy-coverage validator component")
    _validate_reference_set(
        assertion["support"], "policy-coverage support", allow_empty=False)
    support = [
        _resolved(row, context.support_resolver, "policy-coverage support")
        for row in assertion["support"]
    ]
    validator = (
        context.policy_coverage_validators.get(profile)
        if isinstance(context.policy_coverage_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("policy coverage has no proposal validator")
    verdict = validator(
        _copy_exact(target),
        policy_manifest=_copy_exact(policy),
        to_state=assertion["to_state"],
        resolved_support=[_copy_exact(row) for row in support],
        component=_copy_exact(component))
    expected = {
        "schema": POLICY_VERDICT_SCHEMA,
        "validator_profile": profile,
        "outcome": "VALID",
        "target_claim": _reference(target),
        "policy_manifest": _reference(policy),
        "to_state": assertion["to_state"],
        "validated_support": [_reference(row) for row in support],
        "validator_component": _reference(component),
        "scientific_validity_effect": "NONE",
    }
    if verdict != expected:
        raise ValueError("policy evidence did not establish transition")
    CI.canonical_bytes(assertion)
    return assertion


def prepare_policy_coverage_transition(
        claim, policy_manifest, predecessor, to_state, *, validator_profile,
        validator_component, support, context):
    target = _claim_from_value(claim)
    policy = _identity_from_value(
        policy_manifest, "scientific_current_policy_manifest")
    predecessor_row = _event_predecessor(
        predecessor, "scientific_claim_policy_coverage_event",
        POLICY_EVENT_SCHEMA)
    from_state, _prior = _policy_predecessor_state(
        predecessor_row, target, policy, context)
    assertion = {
        "schema": POLICY_ASSERTION_SCHEMA,
        "target_claim": _reference(target),
        "policy_manifest": _reference(policy),
        "predecessor": predecessor_row,
        "from_state": from_state,
        "to_state": to_state,
        "validator_profile": _profile_name(
            validator_profile, "policy-coverage validator profile"),
        "validator_component": _reference(_component(
            validator_component, context,
            "policy-coverage validator component")),
        "support": _support_rows(
            support, context, "policy-coverage support"),
        "scientific_validity_effect": "NONE",
    }
    _validate_policy_assertion(assertion, context)
    return assertion


def _validate_policy_event_identity(identity, context, *, seen=None):
    _validate_profile_identity(
        "scientific_claim_policy_coverage_event", identity)
    seen = set() if seen is None else set(seen)
    if identity["id"] in seen:
        raise ReleaseGateConflict("policy-coverage event chain contains a cycle")
    seen.add(identity["id"])
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "assertion", "product_authority"} or
            body.get("schema") != POLICY_EVENT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("product_authority") is not False):
        raise ValueError("invalid policy-coverage event body")
    _validate_policy_assertion(body["assertion"], context, seen=seen)
    CI.canonical_bytes(body)
    return identity


def mint_policy_coverage_event(transition_assertion, *, context):
    body = {
        "schema": POLICY_EVENT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "assertion": _copy_exact(transition_assertion),
        "product_authority": False,
    }
    identity = _mint("scientific_claim_policy_coverage_event", body)
    document = _document(
        "scientific_claim_policy_coverage_event", identity)
    _validate_policy_event_identity(identity, context)
    return document


def validate_policy_coverage_event(document, context):
    identity = _validate_document(
        document, "scientific_claim_policy_coverage_event")
    _validate_policy_event_identity(identity, context)
    return document


def _policy_fold_body(state_fold, policy, events, context):
    state = _validated_state_fold(state_fold, context)
    _validate_policy_manifest_identity(policy, context)
    event_map = _collect_events(
        events, "scientific_claim_policy_coverage_event",
        "policy-coverage events")
    closed_context = replace(context, policy_event_resolver=event_map)
    for event in event_map.values():
        _validate_policy_event_identity(event, closed_context)
    state_rows = state["payload"]["claim_states"]
    claims = {
        row["claim"]["id"]: row["claim"]["canonical_identity"]
        for row in state_rows
    }
    heads = _closed_heads(
        event_map, claims, scope_id=policy["id"], axis="policy")
    policy_body = policy["payload"]
    required = {
        row["id"]: row["canonical_identity"]
        for row in policy_body["required_claim_keys"]
    }
    optional = {
        row["id"]: row["canonical_identity"]
        for row in policy_body["optional_claim_keys"]
    }
    all_keys = {**required, **optional}
    by_key = {key_id: [] for key_id in all_keys}
    state_by_claim = {}
    for row in state_rows:
        claim = row["claim"]["canonical_identity"]
        key = claim["payload"]["assertion"]["claim_key"]
        state_by_claim[claim["id"]] = row
        if key["id"] in by_key:
            _same_identity(
                all_keys[key["id"]], key["canonical_identity"],
                "policy-scoped claim key")
            by_key[key["id"]].append(claim)
    claim_rows = []
    missing = False
    blocked = False
    current_by_key = {key_id: [] for key_id in all_keys}
    for key_id in sorted(by_key):
        for claim in sorted(by_key[key_id], key=lambda row: row["id"]):
            state_row = state_by_claim[claim["id"]]
            eligible = (
                state_row["effective_validity"] == "VALID" and
                state_row["lifecycle_state"] == "ACTIVE")
            head = heads[claim["id"]]
            coverage = (
                head["payload"]["assertion"]["to_state"]
                if head is not None else "NOT_ESTABLISHED")
            if eligible:
                current_by_key[key_id].append(claim)
                if coverage == "NOT_ESTABLISHED":
                    missing = True
                elif coverage != "COVERED":
                    blocked = True
            claim_rows.append({
                "schema": POLICY_CLAIM_ROW_SCHEMA,
                "claim": _reference(claim),
                "claim_key": _reference(all_keys[key_id]),
                "direct_validity": state_row["direct_validity"],
                "effective_validity": state_row["effective_validity"],
                "lifecycle_state": state_row["lifecycle_state"],
                "eligible_current_claim": eligible,
                "policy_coverage_head": (
                    _reference(head) if head is not None else None),
                "policy_coverage_state": coverage,
                "scientific_validity_effect": "NONE",
            })
    key_rows = []
    for key_id in sorted(all_keys):
        current = current_by_key[key_id]
        covered = [
            claim for claim in current
            if heads[claim["id"]] is not None and
            heads[claim["id"]]["payload"]["assertion"]["to_state"] ==
                "COVERED"
        ]
        requirement = "REQUIRED" if key_id in required else "OPTIONAL"
        if requirement == "REQUIRED" and not current:
            status = "NOT_ESTABLISHED"
            missing = True
        elif current and len(covered) != len(current):
            if any(
                    heads[claim["id"]] is not None and
                    heads[claim["id"]]["payload"]["assertion"]["to_state"] !=
                        "COVERED"
                    for claim in current):
                status = "BLOCKED"
                blocked = True
            else:
                status = "NOT_ESTABLISHED"
                missing = True
        elif current:
            status = "SATISFIED"
        else:
            status = "OPTIONAL_ABSENT_ACCEPTED"
        current_refs = [_reference(row) for row in current]
        current_refs.sort(key=CI.canonical_json)
        covered_refs = [_reference(row) for row in covered]
        covered_refs.sort(key=CI.canonical_json)
        key_rows.append({
            "schema": POLICY_KEY_ROW_SCHEMA,
            "claim_key": _reference(all_keys[key_id]),
            "requirement": requirement,
            "current_claims": current_refs,
            "covered_current_claims": covered_refs,
            "status": status,
        })
    claim_rows.sort(key=CI.canonical_json)
    key_rows.sort(key=CI.canonical_json)
    if blocked:
        outcome = "BLOCKED"
    elif missing:
        outcome = "NOT_ESTABLISHED"
    else:
        outcome = "COVERED"
    event_refs = [_reference(row) for row in event_map.values()]
    event_refs.sort(key=CI.canonical_json)
    current_claims = [
        row for values in current_by_key.values() for row in values
    ]
    current_refs = [_reference(row) for row in current_claims]
    current_refs.sort(key=CI.canonical_json)
    body = {
        "schema": POLICY_FOLD_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "claim_state_fold": _reference(state),
        "policy_manifest": _reference(policy),
        "policy_coverage_events": event_refs,
        "claim_coverage": claim_rows,
        "claim_key_coverage": key_rows,
        "current_claims": current_refs,
        "policy_coverage_outcome": outcome,
        "coverage_accounting_sha256": _sha256({
            "claims": claim_rows, "keys": key_rows}),
        "scientific_validity_effect": "NONE",
        "product_current_policy_coverage_established": False,
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_policy_coverage_fold(
        claim_state_fold, policy_manifest, *, policy_coverage_events=(),
        context):
    policy = _identity_from_value(
        policy_manifest, "scientific_current_policy_manifest")
    body = _policy_fold_body(
        claim_state_fold, policy, policy_coverage_events, context)
    identity = _mint("scientific_claim_policy_coverage_fold", body)
    document = _document(
        "scientific_claim_policy_coverage_fold", identity)
    _validate_document(document, "scientific_claim_policy_coverage_fold")
    return document


def _validate_policy_fold_identity(identity, context):
    _validate_profile_identity(
        "scientific_claim_policy_coverage_fold", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "claim_state_fold", "policy_manifest",
                "policy_coverage_events", "claim_coverage",
                "claim_key_coverage", "current_claims",
                "policy_coverage_outcome", "coverage_accounting_sha256",
                "scientific_validity_effect",
                "product_current_policy_coverage_established",
                "product_authority"} or
            body.get("schema") != POLICY_FOLD_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("scientific_validity_effect") != "NONE" or
            body.get("product_current_policy_coverage_established") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid policy-coverage fold body")
    state = body["claim_state_fold"]["canonical_identity"]
    K2.validate_identity_reference(body["claim_state_fold"])
    policy = _resolved_embedded(
        body["policy_manifest"], context.policy_manifest_resolver,
        "current-policy manifest",
        profile_id="scientific_current_policy_manifest")
    expected = _policy_fold_body(
        state, policy,
        [row["canonical_identity"] for row in body["policy_coverage_events"]],
        context)
    if body != expected:
        raise ValueError("stored policy-coverage fold differs from fresh fold")
    return identity


def validate_policy_coverage_fold(document, context):
    identity = _validate_document(
        document, "scientific_claim_policy_coverage_fold")
    _validate_policy_fold_identity(identity, context)
    return document


def registered_domains():
    return {
        profile_id: row["domain"] for profile_id, row in _PROFILES.items()
    }
