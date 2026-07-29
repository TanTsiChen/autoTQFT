"""Proposal-only global assembly for role-typed scientific edges.

An MC-5 edge is an MC-4 claim whose exact claim key contains one exact edge
key.  Per-spine assembly is therefore insufficient: two construction claims
with the same presentation key and unequal category outputs could otherwise be
placed under different output spines and never enter the same conflict fold.

This module closes that mechanism gap for one explicitly selected run.  It
binds every selected edge claim key, any non-edge claim keys needed as proof
support, the complete CL/AS/AT run closure, the MC-4 state and release gates,
and one global exact-value conflict report.  Current edge records are then
partitioned into product and external-validation-annex projections.  The scope
is deliberately not a claim that every mathematical relation has been
enumerated.  All callbacks and the writer remain proposal-only.
"""

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

import atlas_assembly as ASSEMBLY
import atlas_claim_bundle as BUNDLES
import atlas_claim_contract_registry as CONTRACTS
import atlas_claim_record as CLAIMS
import atlas_claim_state as STATE
import atlas_edge_profile_registry as EDGE_PROFILES
import atlas_edge_record as EDGES
import atlas_release_gate as GATES
import canonical_identity as CI
import kb_identity_v2 as K2


EDGE_CATALOG_SCOPE_SCHEMA = "scientific-edge-catalog-scope-manifest@v1"
EDGE_CATALOG_SCOPE_BODY_SCHEMA = (
    "scientific-edge-catalog-scope-manifest-body@v1")
EDGE_CATALOG_SCOPE_VERDICT_SCHEMA = (
    "scientific-edge-catalog-scope-verdict@v1")

EDGE_CATALOG_REVISION_SCHEMA = "atlas-edge-catalog-revision@v1"
EDGE_CATALOG_REVISION_BODY_SCHEMA = "atlas-edge-catalog-revision-body@v1"

EDGE_CATALOG_WRITER_SCHEMA = "scientific-edge-catalog-writer-proposal@v1"
EDGE_CATALOG_WRITER_BODY_SCHEMA = (
    "scientific-edge-catalog-writer-proposal-body@v1")

_ACTIVATION = "proposal-only"
_SCOPE_SEMANTICS = "closed_selected_run_not_universal_relation_completeness"
_PROFILE_NAME = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")

_CONTRACT_REGISTRY, _CONTRACT_RAW = CONTRACTS.load_registry(
    expected_semantic_sha256=CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_PROFILE_IDS = (
    "atlas_edge_catalog_revision",
    "scientific_edge_catalog_scope_manifest",
    "scientific_edge_catalog_writer_proposal",
)
_PROFILES = MappingProxyType({
    profile_id: CONTRACTS.identity_profile(_CONTRACT_REGISTRY, profile_id)
    for profile_id in _PROFILE_IDS
})
_DOCUMENT_SPECS = MappingProxyType({
    "atlas_edge_catalog_revision": (
        EDGE_CATALOG_REVISION_SCHEMA, "edge_catalog_revision_id"),
    "scientific_edge_catalog_scope_manifest": (
        EDGE_CATALOG_SCOPE_SCHEMA, "edge_catalog_scope_id"),
    "scientific_edge_catalog_writer_proposal": (
        EDGE_CATALOG_WRITER_SCHEMA, "edge_catalog_writer_proposal_id"),
})
_LOGICAL_RECORD_SPECS = MappingProxyType({
    CLAIMS.CLAIM_SCHEMA: (
        "claim_id", "scientific_claim_record", "claim"),
    CLAIMS.ASSESSMENT_SCHEMA: (
        "assessment_id", "scientific_assessment_record", "assessment"),
    CLAIMS.ATTEMPT_SCHEMA: (
        "attempt_id", "scientific_attempt_record", "attempt"),
})


class EdgeCatalogConflict(ValueError):
    """The selected edge run is incomplete, ambiguous, or conflicting."""


@dataclass(frozen=True)
class ValidationContext:
    """Runtime-only exact resolvers and proposal validators."""

    claim_context: object
    edge_context: object
    gate_context: object
    assembly_context: object
    dependency_resolver: object
    component_resolver: object
    scope_validators: object
    edge_catalog_scope_resolver: object = None
    edge_catalog_revision_resolver: object = None
    revision_validation_context_resolver: object = None


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _profile(profile_id):
    try:
        return _PROFILES[profile_id]
    except KeyError as exc:
        raise ValueError("unknown edge-catalog identity profile") from exc


def _validate_profile_identity(profile_id, identity):
    if not isinstance(identity, dict):
        raise ValueError("edge-catalog identity must be an object")
    profile = _profile(profile_id)
    CI.validate_identity(
        identity, expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    if (
            identity["canonicalizer"] != profile["canonicalizer"] or
            identity["digest_algorithm"] != profile["digest_algorithm"]):
        raise ValueError("edge-catalog identity differs from its profile")
    return identity


def _mint(profile_id, body):
    profile = _profile(profile_id)
    return CI.mint_identity(profile["domain"], profile["namespace"], body)


def _document(profile_id, identity):
    schema, address = _DOCUMENT_SPECS[profile_id]
    return {
        "schema": schema,
        address: identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _validate_document(document, profile_id):
    schema, address = _DOCUMENT_SPECS[profile_id]
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", address, "canonical_identity"} or
            document.get("schema") != schema or
            not isinstance(document.get(address), str)):
        raise ValueError("invalid %s document" % schema)
    identity = _validate_profile_identity(
        profile_id, document["canonical_identity"])
    if document[address] != identity["id"]:
        raise ValueError("edge-catalog address differs from its identity")
    return identity


def _identity_from_value(value, profile_id):
    schema, _address = _DOCUMENT_SPECS[profile_id]
    if isinstance(value, dict) and value.get("schema") == schema:
        return _validate_document(value, profile_id)
    return _validate_profile_identity(profile_id, value)


def _reference(identity):
    return K2.canonical_identity_reference(identity)


def _same_identity(left, right, label):
    CI.validate_identity(left)
    CI.validate_identity(right)
    try:
        same = CI.compare_identity_for_write(left, right)
    except CI.IdentityCollisionError as exc:
        raise CI.IdentityCollisionError(
            "%s address names unequal complete identities" % label) from exc
    if not same or left["id"] != right["id"]:
        raise ValueError("%s identities differ" % label)
    return left


def _resolved(reference, resolver, label, *, profile_id=None):
    K2.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    if resolver is None:
        raise ValueError("%s has no closed resolver" % label)
    try:
        stored = resolver(identity["id"]) if callable(resolver) else resolver[
            identity["id"]]
    except (KeyError, TypeError):
        raise ValueError("%s does not resolve in the closed set" % label)
    if (
            profile_id is not None and isinstance(stored, dict) and
            stored.get("schema") == _DOCUMENT_SPECS[profile_id][0]):
        stored = _validate_document(stored, profile_id)
    CI.validate_identity(stored)
    _same_identity(identity, stored, label)
    if profile_id is not None:
        _validate_profile_identity(profile_id, identity)
    return identity


def _resolved_identity(identity, resolver, label):
    CI.validate_identity(identity)
    return _resolved(_reference(identity), resolver, label)


def _profile_name(value, label):
    if not isinstance(value, str) or not _PROFILE_NAME.fullmatch(value):
        raise ValueError("invalid %s" % label)
    return value


def _canonical_references(values, label):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    references = []
    by_id = {}
    for identity in values:
        CI.validate_identity(identity)
        previous = by_id.get(identity["id"])
        if previous is not None:
            _same_identity(previous, identity, label)
            raise ValueError("%s contains a duplicate" % label)
        by_id[identity["id"]] = identity
        references.append(_reference(identity))
    references.sort(key=CI.canonical_json)
    return references


def _validate_reference_set(values, label, *, allow_empty=True):
    if not isinstance(values, list) or (not allow_empty and not values):
        raise ValueError("invalid %s" % label)
    prior = None
    seen = set()
    for reference in values:
        K2.validate_identity_reference(reference)
        encoded = CI.canonical_json(reference)
        if prior is not None and encoded <= prior:
            raise ValueError("%s is duplicated or not canonical" % label)
        prior = encoded
        if reference["id"] in seen:
            raise ValueError("%s contains a duplicate address" % label)
        seen.add(reference["id"])
    return values


def _edge_claim_key(identity, context, *, require_edge=True):
    CLAIMS.validate_claim_key(
        identity, context.claim_context, allow_not_applicable=True)
    body = identity["payload"]
    is_edge = (
        body["subject_kind"] == EDGES.EDGE_SUBJECT_KIND and
        body["proposition"]["section"] == EDGES.EDGE_PROPOSITION_SECTION and
        body["proposition"]["entry"]["id"] == EDGES.EDGE_PROPOSITION_ID)
    if require_edge and not is_edge:
        raise ValueError("edge-catalog edge key is not a typed edge claim key")
    if not require_edge and is_edge:
        raise ValueError("edge-catalog support key is itself an edge key")
    if is_edge:
        edge_key = body["subject"]["canonical_identity"]
        K2.validate_identity_reference(body["subject"])
        EDGES.validate_edge_key(edge_key, context.edge_context)
    return identity


def _claim_key_references(values, label, context, *, require_edge):
    references = _canonical_references(values, label)
    for reference in references:
        _edge_claim_key(
            reference["canonical_identity"], context,
            require_edge=require_edge)
    return references


def _edge_registry_binding():
    registry, _raw = EDGE_PROFILES.load_registry(
        expected_semantic_sha256=
            EDGE_PROFILES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return {
        "schema": registry["schema"],
        "registry_version": registry["registry_version"],
        "semantic_sha256": EDGE_PROFILES.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    }


def _scope_body(
        scope_specification, *, scope_profile, scope_component, scope_inputs,
        required_edge_claim_keys, optional_edge_claim_keys,
        support_claim_keys, context):
    specification = _resolved_identity(
        scope_specification, context.dependency_resolver,
        "edge-catalog scope specification")
    component = _resolved_identity(
        scope_component, context.component_resolver,
        "edge-catalog scope component")
    inputs = _canonical_references(scope_inputs, "edge-catalog scope inputs")
    if not inputs:
        raise ValueError("edge-catalog scope inputs must be nonempty")
    for reference in inputs:
        _resolved(
            reference, context.dependency_resolver,
            "edge-catalog scope input")
    required = _claim_key_references(
        required_edge_claim_keys, "required edge claim keys", context,
        require_edge=True)
    optional = _claim_key_references(
        optional_edge_claim_keys, "optional edge claim keys", context,
        require_edge=True)
    support = _claim_key_references(
        support_claim_keys, "support claim keys", context,
        require_edge=False)
    if not required and not optional:
        raise ValueError("edge-catalog scope has no selected edge key")
    sets = [
        {row["id"] for row in required},
        {row["id"] for row in optional},
        {row["id"] for row in support},
    ]
    if sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2]:
        raise ValueError("edge-catalog claim-key partitions overlap")
    profile = _profile_name(scope_profile, "edge-catalog scope profile")
    validator = (
        context.scope_validators.get(profile)
        if isinstance(context.scope_validators, Mapping) else None)
    if not callable(validator):
        raise ValueError("edge-catalog scope has no proposal validator")
    verdict = validator(
        _copy_exact(specification),
        scope_inputs=[
            _copy_exact(row["canonical_identity"]) for row in inputs],
        required_edge_claim_keys=_copy_exact(required),
        optional_edge_claim_keys=_copy_exact(optional),
        support_claim_keys=_copy_exact(support),
        component=_copy_exact(component))
    expected_verdict = {
        "schema": EDGE_CATALOG_SCOPE_VERDICT_SCHEMA,
        "scope_profile": profile,
        "outcome": "COMPLETE_EXACT_SELECTED_EDGE_KEY_SCOPE",
        "scope_specification": _reference(specification),
        "scope_inputs": inputs,
        "scope_component": _reference(component),
        "required_edge_claim_keys": required,
        "optional_edge_claim_keys": optional,
        "support_claim_keys": support,
        "scope_semantics": _SCOPE_SEMANTICS,
        "product_authority": False,
    }
    if verdict != expected_verdict:
        raise ValueError(
            "independent edge-catalog scope replay changed the selected run")
    accounting_subject = {
        "required_edge_claim_keys": required,
        "optional_edge_claim_keys": optional,
        "support_claim_keys": support,
    }
    body = {
        "schema": EDGE_CATALOG_SCOPE_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "edge_profile_registry": _edge_registry_binding(),
        "scope_profile": profile,
        "scope_specification": _reference(specification),
        "scope_inputs": inputs,
        "scope_component": _reference(component),
        "required_edge_claim_keys": required,
        "optional_edge_claim_keys": optional,
        "support_claim_keys": support,
        "expected_edge_claim_key_count": len(required) + len(optional),
        "support_claim_key_count": len(support),
        "claim_key_accounting_sha256": _sha256(accounting_subject),
        "scope_semantics": _SCOPE_SEMANTICS,
        "scope_outcome": "INDEPENDENT_EXACT_SELECTED_EDGE_KEY_SCOPE_REPLAYED",
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_edge_catalog_scope_manifest(
        scope_specification, *, scope_profile, scope_component, scope_inputs,
        required_edge_claim_keys=(), optional_edge_claim_keys=(),
        support_claim_keys=(), context):
    body = _scope_body(
        scope_specification, scope_profile=scope_profile,
        scope_component=scope_component, scope_inputs=scope_inputs,
        required_edge_claim_keys=required_edge_claim_keys,
        optional_edge_claim_keys=optional_edge_claim_keys,
        support_claim_keys=support_claim_keys, context=context)
    identity = _mint("scientific_edge_catalog_scope_manifest", body)
    return _document("scientific_edge_catalog_scope_manifest", identity)


def _validate_scope_identity(identity, context):
    _validate_profile_identity("scientific_edge_catalog_scope_manifest", identity)
    body = identity["payload"]
    required_fields = {
        "schema", "activation", "edge_profile_registry", "scope_profile",
        "scope_specification", "scope_inputs", "scope_component",
        "required_edge_claim_keys", "optional_edge_claim_keys",
        "support_claim_keys", "expected_edge_claim_key_count",
        "support_claim_key_count", "claim_key_accounting_sha256",
        "scope_semantics", "scope_outcome", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required_fields or
            body.get("schema") != EDGE_CATALOG_SCOPE_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("edge_profile_registry") != _edge_registry_binding() or
            body.get("scope_semantics") != _SCOPE_SEMANTICS or
            body.get("scope_outcome") !=
                "INDEPENDENT_EXACT_SELECTED_EDGE_KEY_SCOPE_REPLAYED" or
            body.get("product_authority") is not False):
        raise ValueError("invalid edge-catalog scope body")
    _validate_reference_set(
        body["scope_inputs"], "edge-catalog scope inputs", allow_empty=False)
    _validate_reference_set(
        body["required_edge_claim_keys"], "required edge claim keys")
    _validate_reference_set(
        body["optional_edge_claim_keys"], "optional edge claim keys")
    _validate_reference_set(
        body["support_claim_keys"], "support claim keys")
    expected = _scope_body(
        body["scope_specification"]["canonical_identity"],
        scope_profile=body["scope_profile"],
        scope_component=body["scope_component"]["canonical_identity"],
        scope_inputs=[
            row["canonical_identity"] for row in body["scope_inputs"]],
        required_edge_claim_keys=[
            row["canonical_identity"]
            for row in body["required_edge_claim_keys"]],
        optional_edge_claim_keys=[
            row["canonical_identity"]
            for row in body["optional_edge_claim_keys"]],
        support_claim_keys=[
            row["canonical_identity"] for row in body["support_claim_keys"]],
        context=context)
    if body != expected:
        raise ValueError("stored edge-catalog scope differs from fresh replay")
    return identity


def validate_edge_catalog_scope_manifest(document, context):
    identity = _validate_document(
        document, "scientific_edge_catalog_scope_manifest")
    _validate_scope_identity(identity, context)
    return document


def _validated_scope(value, context):
    identity = _identity_from_value(
        value, "scientific_edge_catalog_scope_manifest")
    _resolved(
        _reference(identity), context.edge_catalog_scope_resolver,
        "edge-catalog scope",
        profile_id="scientific_edge_catalog_scope_manifest")
    _validate_scope_identity(identity, context)
    return identity


def _state_document(identity):
    return {
        "schema": STATE.STATE_FOLD_SCHEMA,
        "state_fold_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _gate_document(identity, schema, address):
    return {
        "schema": schema,
        address: identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _validated_state(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            STATE.STATE_FOLD_SCHEMA else value)
    STATE.validate_state_fold(
        _state_document(identity), context.gate_context.state_context)
    return identity


def _validated_availability(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            GATES.AVAILABILITY_FOLD_SCHEMA else value)
    GATES.validate_availability_fold(
        _gate_document(
            identity, GATES.AVAILABILITY_FOLD_SCHEMA,
            "availability_fold_id"),
        context.gate_context)
    return identity


def _validated_policy(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            GATES.POLICY_FOLD_SCHEMA else value)
    GATES.validate_policy_coverage_fold(
        _gate_document(identity, GATES.POLICY_FOLD_SCHEMA, "policy_fold_id"),
        context.gate_context)
    return identity


def _validated_conflict_report(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            ASSEMBLY.CONFLICT_REPORT_SCHEMA else value)
    ASSEMBLY.validate_current_claim_conflict_report(
        _gate_document(
            identity, ASSEMBLY.CONFLICT_REPORT_SCHEMA, "conflict_report_id"),
        context.assembly_context)
    return identity


def _validated_receipt(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            GATES.EXPECTED_RECEIPT_SCHEMA else value)
    GATES.validate_expected_run_receipt(
        _gate_document(
            identity, GATES.EXPECTED_RECEIPT_SCHEMA,
            "completion_receipt_id"),
        context.gate_context)
    return identity


def _logical_document_identity(document):
    if not isinstance(document, dict) or document.get("schema") not in (
            _LOGICAL_RECORD_SPECS):
        raise ValueError("unsupported edge-catalog logical record")
    address, _profile_id, kind = _LOGICAL_RECORD_SPECS[document["schema"]]
    if set(document) != {"schema", address, "canonical_identity"}:
        raise ValueError("invalid edge-catalog logical record document")
    identity = document["canonical_identity"]
    CI.validate_identity(identity)
    if document[address] != identity["id"]:
        raise ValueError("logical record address differs from its identity")
    return kind, identity


def _bundle_document(identity):
    return {
        "schema": BUNDLES.BUNDLE_SCHEMA,
        "bundle_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _logical_closure_from_receipts(values, context):
    if not isinstance(values, (list, tuple)) or not values:
        raise EdgeCatalogConflict(
            "edge-catalog revision has no expected-run completion receipt")
    receipts = {}
    logical = {}
    for value in values:
        receipt = _validated_receipt(value, context)
        prior_receipt = receipts.get(receipt["id"])
        if prior_receipt is not None:
            _same_identity(prior_receipt, receipt, "expected-run receipt")
            raise ValueError("edge-catalog receipts contain a duplicate")
        receipts[receipt["id"]] = receipt
        bundle_reference = receipt["payload"]["claim_bundle"]
        bundle = _resolved(
            bundle_reference, context.gate_context.claim_bundle_resolver,
            "edge-catalog claim bundle")
        for document in BUNDLES.unpack_logical_items(
                _bundle_document(bundle)):
            kind, identity = _logical_document_identity(document)
            prior = logical.get(identity["id"])
            if prior is not None:
                _same_identity(prior[1], identity, "logical record")
                if prior[0] != kind:
                    raise CI.IdentityCollisionError(
                        "one logical record address has two record kinds")
                continue
            logical[identity["id"]] = (kind, identity)
    return receipts, logical


def _identity_map_equal(left, right, label):
    if set(left) != set(right):
        raise EdgeCatalogConflict(
            "%s exact cover differs (missing=%s, extra=%s)" % (
                label, sorted(set(left) - set(right)),
                sorted(set(right) - set(left))))
    for item_id in sorted(left):
        _same_identity(left[item_id], right[item_id], label)


def _record_claim_key(record, context):
    assertion = record.get("payload", {}).get("assertion")
    if not isinstance(assertion, dict):
        raise ValueError("edge-catalog logical record lacks an assertion")
    reference = assertion.get("claim_key")
    K2.validate_identity_reference(reference)
    key = reference["canonical_identity"]
    CLAIMS.validate_claim_key(
        key, context.claim_context, allow_not_applicable=True)
    return key


def _artifact_references(logical):
    artifacts = {}
    for kind, identity in logical.values():
        if kind not in {"claim", "attempt"}:
            continue
        for reference in identity["payload"]["assertion"]["primary_artifacts"]:
            K2.validate_identity_reference(reference)
            artifact = reference["canonical_identity"]
            prior = artifacts.get(artifact["id"])
            if prior is not None:
                _same_identity(prior, artifact, "edge-catalog artifact")
            else:
                artifacts[artifact["id"]] = artifact
    references = [_reference(row) for row in artifacts.values()]
    references.sort(key=CI.canonical_json)
    return references


def _logical_references(logical, kind):
    references = [
        _reference(identity)
        for record_kind, identity in logical.values()
        if record_kind == kind
    ]
    references.sort(key=CI.canonical_json)
    return references


def _scope_key_maps(scope):
    body = scope["payload"]
    return {
        field: {
            row["id"]: row["canonical_identity"] for row in body[field]
        }
        for field in (
            "required_edge_claim_keys", "optional_edge_claim_keys",
            "support_claim_keys")
    }


def _revision_predecessors(values, scope, context, *, seen=None):
    if not isinstance(values, (list, tuple)):
        raise ValueError("edge-catalog supersedes must be an array")
    result = []
    by_id = {}
    for value in values:
        identity = _identity_from_value(value, "atlas_edge_catalog_revision")
        prior = by_id.get(identity["id"])
        if prior is not None:
            _same_identity(prior, identity, "edge-catalog predecessor")
            raise ValueError("edge-catalog supersedes contains a duplicate")
        by_id[identity["id"]] = identity
        _resolved(
            _reference(identity), context.edge_catalog_revision_resolver,
            "edge-catalog predecessor",
            profile_id="atlas_edge_catalog_revision")
        if seen is not None and identity["id"] in seen:
            raise EdgeCatalogConflict(
                "edge-catalog revision supersession contains a cycle")
        prior_context = _revision_validation_context(identity, context)
        _validate_revision_identity(
            identity, prior_context, seen=set(seen or ()))
        prior_scope = identity["payload"]["edge_catalog_scope"][
            "canonical_identity"]
        if prior_scope["payload"]["scope_profile"] != (
                scope["payload"]["scope_profile"]):
            raise EdgeCatalogConflict(
                "edge-catalog predecessor belongs to another scope profile")
        result.append(identity)
    references = [_reference(row) for row in result]
    references.sort(key=CI.canonical_json)
    return references


def _revision_validation_context(identity, context):
    """Select the proposal replay context bound to one historical revision.

    Different immutable runs may use different exact gate components and
    callback profiles.  A current run's callbacks must never be silently
    applied to an older revision.  The selected historical context inherits
    only the caller's closed revision graph and context router; all scientific
    and gate resolvers remain those of the historical run itself.
    """
    resolver = context.revision_validation_context_resolver
    if resolver is None:
        return context
    try:
        selected = resolver(identity["id"]) if callable(resolver) else resolver[
            identity["id"]]
    except (KeyError, TypeError):
        raise ValueError(
            "edge-catalog revision has no exact historical validation context")
    if not isinstance(selected, ValidationContext):
        raise ValueError("invalid historical edge-catalog validation context")
    return replace(
        selected,
        edge_catalog_revision_resolver=context.edge_catalog_revision_resolver,
        revision_validation_context_resolver=resolver)


def _revision_body(
        scope, state_fold, availability_fold, policy_fold, conflict_report,
        expected_run_receipts, supersedes, context, *, seen=None):
    scope = _validated_scope(scope, context)
    state = _validated_state(state_fold, context)
    availability = _validated_availability(availability_fold, context)
    policy = _validated_policy(policy_fold, context)
    report = _validated_conflict_report(conflict_report, context)

    _same_identity(
        state,
        availability["payload"]["claim_state_fold"]["canonical_identity"],
        "edge-catalog availability/state fold")
    _same_identity(
        state, policy["payload"]["claim_state_fold"]["canonical_identity"],
        "edge-catalog policy/state fold")
    _same_identity(
        policy, report["payload"]["policy_fold"]["canonical_identity"],
        "edge-catalog conflict/policy fold")
    if availability["payload"]["availability_outcome"] != "AVAILABLE":
        raise EdgeCatalogConflict(
            "edge-catalog evidence availability is not established")
    if policy["payload"]["policy_coverage_outcome"] != "COVERED":
        raise EdgeCatalogConflict(
            "edge-catalog current-policy coverage is not established")
    if report["payload"]["conflict_outcome"] != "CONFLICT_FREE":
        raise EdgeCatalogConflict(
            "selected edge run contains an exact-value conflict")

    policy_manifest = policy["payload"]["policy_manifest"][
        "canonical_identity"]
    policy_target = policy_manifest["payload"]["target_object"][
        "canonical_identity"]
    _same_identity(scope, policy_target, "edge-catalog policy target")
    _same_identity(
        scope, report["payload"]["target_object"]["canonical_identity"],
        "edge-catalog conflict target")

    key_maps = _scope_key_maps(scope)
    required_policy = {
        **key_maps["required_edge_claim_keys"],
        **key_maps["support_claim_keys"],
    }
    optional_policy = key_maps["optional_edge_claim_keys"]
    actual_required = {
        row["id"]: row["canonical_identity"]
        for row in policy_manifest["payload"]["required_claim_keys"]
    }
    actual_optional = {
        row["id"]: row["canonical_identity"]
        for row in policy_manifest["payload"]["optional_claim_keys"]
    }
    _identity_map_equal(
        required_policy, actual_required,
        "edge-catalog scope versus required policy keys")
    _identity_map_equal(
        optional_policy, actual_optional,
        "edge-catalog scope versus optional policy keys")

    receipts, logical = _logical_closure_from_receipts(
        expected_run_receipts, context)
    admitted = {
        row["claim"]["id"]: row["claim"]["canonical_identity"]
        for row in state["payload"]["claim_states"]
    }
    logical_claims = {
        item_id: identity
        for item_id, (kind, identity) in logical.items()
        if kind == "claim"
    }
    _identity_map_equal(
        admitted, logical_claims,
        "edge-catalog receipts versus admitted claim history")

    selected_edge_keys = {
        **key_maps["required_edge_claim_keys"],
        **key_maps["optional_edge_claim_keys"],
    }
    all_scope_keys = {**selected_edge_keys, **key_maps["support_claim_keys"]}
    represented_edge_keys = set()
    for kind, record in logical.values():
        key = _record_claim_key(record, context)
        if key["id"] not in all_scope_keys:
            raise EdgeCatalogConflict(
                "logical record claim key is outside the selected edge run")
        _same_identity(
            all_scope_keys[key["id"]], key,
            "edge-catalog scoped logical record key")
        if key["id"] in selected_edge_keys:
            _edge_claim_key(key, context, require_edge=True)
            represented_edge_keys.add(key["id"])
        else:
            _edge_claim_key(key, context, require_edge=False)
            if kind != "claim":
                raise EdgeCatalogConflict(
                    "non-edge support key has an operational edge-catalog record")
    if represented_edge_keys != set(selected_edge_keys):
        raise EdgeCatalogConflict(
            "selected edge keys lack exact CL/AS/AT disposition "
            "(missing=%s)" % sorted(
                set(selected_edge_keys) - represented_edge_keys))

    current = {
        row["id"]: row["canonical_identity"]
        for row in policy["payload"]["current_claims"]
    }
    state_rows = {
        row["claim"]["id"]: row for row in state["payload"]["claim_states"]
    }
    expected_current = {
        claim_id: admitted[claim_id]
        for claim_id, row in state_rows.items()
        if (
            row["effective_validity"] == "VALID" and
            row["lifecycle_state"] == "ACTIVE")
    }
    _identity_map_equal(
        expected_current, current,
        "edge-catalog state fold versus current policy claims")

    product_edges = []
    annex_edges = []
    support_claims = []
    for claim in current.values():
        key = _record_claim_key(claim, context)
        if key["id"] in key_maps["support_claim_keys"]:
            support_claims.append(_reference(claim))
            continue
        projection = EDGES.project_edge_claim(
            {
                "schema": CLAIMS.CLAIM_SCHEMA,
                "claim_id": claim["id"],
                "canonical_identity": _copy_exact(claim),
            },
            claim_context=context.claim_context,
            edge_context=context.edge_context)
        authority = projection["edge_profile"]["authority_scope"]
        if authority == "validation_annex_only":
            annex_edges.append(_reference(claim))
        elif authority in {
                "product_categorical_relation",
                "product_construction_lineage"}:
            product_edges.append(_reference(claim))
        else:
            raise EdgeCatalogConflict(
                "edge profile has an unknown catalog authority partition")
    product_edges.sort(key=CI.canonical_json)
    annex_edges.sort(key=CI.canonical_json)
    support_claims.sort(key=CI.canonical_json)
    if {row["id"] for row in product_edges} & {
            row["id"] for row in annex_edges}:
        raise EdgeCatalogConflict(
            "one current edge entered product and validation annex")

    admitted_refs = [_reference(row) for row in admitted.values()]
    admitted_refs.sort(key=CI.canonical_json)
    current_refs = [_reference(row) for row in current.values()]
    current_refs.sort(key=CI.canonical_json)
    receipt_refs = [_reference(row) for row in receipts.values()]
    receipt_refs.sort(key=CI.canonical_json)
    assessment_refs = _logical_references(logical, "assessment")
    attempt_refs = _logical_references(logical, "attempt")
    artifact_refs = _artifact_references(logical)
    predecessor_refs = _revision_predecessors(
        supersedes, scope, context, seen=seen)
    accounting_subject = {
        "expected_run_receipts": receipt_refs,
        "admitted_claim_history": admitted_refs,
        "current_claims": current_refs,
        "product_current_edges": product_edges,
        "validation_annex_current_edges": annex_edges,
        "current_support_claims": support_claims,
        "in_scope_assessments": assessment_refs,
        "in_scope_attempts": attempt_refs,
        "primary_artifacts": artifact_refs,
        "supersedes": predecessor_refs,
    }
    body = {
        "schema": EDGE_CATALOG_REVISION_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "edge_catalog_scope": _reference(scope),
        "claim_state_fold": _reference(state),
        "availability_fold": _reference(availability),
        "policy_fold": _reference(policy),
        "conflict_report": _reference(report),
        "expected_run_receipts": receipt_refs,
        "admitted_claim_history": admitted_refs,
        "current_claims": current_refs,
        "product_current_edges": product_edges,
        "validation_annex_current_edges": annex_edges,
        "current_support_claims": support_claims,
        "in_scope_assessments": assessment_refs,
        "in_scope_attempts": attempt_refs,
        "primary_artifacts": artifact_refs,
        "supersedes": predecessor_refs,
        "accounting": {
            "expected_run_receipt_count": len(receipt_refs),
            "admitted_claim_count": len(admitted_refs),
            "current_claim_count": len(current_refs),
            "product_current_edge_count": len(product_edges),
            "validation_annex_current_edge_count": len(annex_edges),
            "current_support_claim_count": len(support_claims),
            "assessment_count": len(assessment_refs),
            "attempt_count": len(attempt_refs),
            "primary_artifact_count": len(artifact_refs),
            "superseded_revision_count": len(predecessor_refs),
            "content_accounting_sha256": _sha256(accounting_subject),
        },
        "assembly_outcome":
            "PROPOSAL_GLOBAL_CONFLICT_FREE_SELECTED_RUN_GATES_SATISFIED",
        "scope_completeness_claim": _SCOPE_SEMANTICS,
        "product_current_edge_catalog_established": False,
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_edge_catalog_revision(
        edge_catalog_scope, *, claim_state_fold, availability_fold,
        policy_fold, conflict_report, expected_run_receipts, supersedes=(),
        context):
    body = _revision_body(
        edge_catalog_scope, claim_state_fold, availability_fold, policy_fold,
        conflict_report, expected_run_receipts, supersedes, context)
    identity = _mint("atlas_edge_catalog_revision", body)
    return _document("atlas_edge_catalog_revision", identity)


def _validate_revision_identity(identity, context, *, seen=None):
    _validate_profile_identity("atlas_edge_catalog_revision", identity)
    if seen is None:
        seen = set()
    if identity["id"] in seen:
        raise EdgeCatalogConflict(
            "edge-catalog revision supersession contains a cycle")
    seen.add(identity["id"])
    body = identity["payload"]
    required_fields = {
        "schema", "activation", "edge_catalog_scope", "claim_state_fold",
        "availability_fold", "policy_fold", "conflict_report",
        "expected_run_receipts", "admitted_claim_history", "current_claims",
        "product_current_edges", "validation_annex_current_edges",
        "current_support_claims", "in_scope_assessments",
        "in_scope_attempts", "primary_artifacts", "supersedes",
        "accounting", "assembly_outcome", "scope_completeness_claim",
        "product_current_edge_catalog_established", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required_fields or
            body.get("schema") != EDGE_CATALOG_REVISION_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("assembly_outcome") !=
                "PROPOSAL_GLOBAL_CONFLICT_FREE_SELECTED_RUN_GATES_SATISFIED" or
            body.get("scope_completeness_claim") != _SCOPE_SEMANTICS or
            body.get("product_current_edge_catalog_established") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid edge-catalog revision body")
    for field in (
            "expected_run_receipts", "admitted_claim_history",
            "current_claims", "product_current_edges",
            "validation_annex_current_edges", "current_support_claims",
            "in_scope_assessments", "in_scope_attempts",
            "primary_artifacts", "supersedes"):
        _validate_reference_set(body[field], "edge-catalog " + field)
    expected = _revision_body(
        body["edge_catalog_scope"]["canonical_identity"],
        body["claim_state_fold"]["canonical_identity"],
        body["availability_fold"]["canonical_identity"],
        body["policy_fold"]["canonical_identity"],
        body["conflict_report"]["canonical_identity"],
        [
            row["canonical_identity"]
            for row in body["expected_run_receipts"]],
        [row["canonical_identity"] for row in body["supersedes"]],
        context, seen=seen)
    if body != expected:
        raise ValueError(
            "stored edge-catalog revision differs from fresh assembly")
    seen.remove(identity["id"])
    return identity


def validate_edge_catalog_revision(document, context):
    identity = _validate_document(document, "atlas_edge_catalog_revision")
    _validate_revision_identity(identity, context)
    return document


def _revision_graph_is_acyclic(records):
    graph = {
        revision_id: [
            row["id"] for row in identity["payload"]["supersedes"]]
        for revision_id, identity in records.items()
    }
    states = {}

    def visit(revision_id):
        state = states.get(revision_id)
        if state == "visiting":
            raise EdgeCatalogConflict(
                "edge-catalog revision history contains a cycle")
        if state == "done":
            return
        states[revision_id] = "visiting"
        for predecessor in graph[revision_id]:
            if predecessor not in graph:
                raise EdgeCatalogConflict(
                    "edge-catalog revision history is not supersession-closed")
            visit(predecessor)
        states[revision_id] = "done"

    for revision_id in graph:
        visit(revision_id)


def validate_edge_catalog_revision_set(values, context):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("edge-catalog revision history must be nonempty")
    records = {}
    for value in values:
        identity = _identity_from_value(value, "atlas_edge_catalog_revision")
        prior = records.get(identity["id"])
        if prior is not None:
            _same_identity(prior, identity, "edge-catalog revision")
            raise ValueError("edge-catalog revision history contains a duplicate")
        records[identity["id"]] = identity
    closed_context = replace(context, edge_catalog_revision_resolver=records)
    for identity in records.values():
        _validate_revision_identity(
            identity, _revision_validation_context(identity, closed_context))
    _revision_graph_is_acyclic(records)
    superseded = {
        row["id"]
        for identity in records.values()
        for row in identity["payload"]["supersedes"]
    }
    heads = [
        identity for identity in records.values()
        if identity["id"] not in superseded
    ]
    if len(heads) != 1:
        raise EdgeCatalogConflict(
            "edge-catalog history lacks one exact global active revision")
    return {"records": records, "active_head": heads[0]}


def _writer_body(scope, revisions, context):
    scope = _validated_scope(scope, context)
    history = validate_edge_catalog_revision_set(revisions, context)
    head = history["active_head"]
    head_scope = head["payload"]["edge_catalog_scope"]["canonical_identity"]
    _same_identity(scope, head_scope, "edge-catalog writer scope")
    history_refs = [_reference(row) for row in history["records"].values()]
    history_refs.sort(key=CI.canonical_json)
    product = _copy_exact(head["payload"]["product_current_edges"])
    annex = _copy_exact(head["payload"]["validation_annex_current_edges"])
    support = _copy_exact(head["payload"]["current_support_claims"])
    accounting_subject = {
        "edge_catalog_scope": _reference(scope),
        "revision_history": history_refs,
        "active_revision": _reference(head),
        "product_current_edges": product,
        "validation_annex_current_edges": annex,
        "current_support_claims": support,
    }
    body = {
        "schema": EDGE_CATALOG_WRITER_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "edge_catalog_scope": _reference(scope),
        "edge_catalog_revision_history": history_refs,
        "active_edge_catalog_revision": _reference(head),
        "product_current_edges": product,
        "validation_annex_current_edges": annex,
        "current_support_claims": support,
        "revision_count": len(history_refs),
        "product_current_edge_count": len(product),
        "validation_annex_current_edge_count": len(annex),
        "current_support_claim_count": len(support),
        "global_active_head_outcome": "EXACTLY_ONE_ACTIVE_EDGE_CATALOG_REVISION",
        "scope_bijection_outcome": "ACTIVE_REVISION_BINDS_EXACT_SELECTED_SCOPE",
        "external_annex_product_leakage_count": 0,
        "writer_decision": "NO_WRITE_PROPOSAL_ONLY",
        "writer_accounting_sha256": _sha256(accounting_subject),
        "product_mutation_performed": False,
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_edge_catalog_writer_proposal(
        edge_catalog_scope, edge_catalog_revisions, *, context):
    body = _writer_body(
        edge_catalog_scope, edge_catalog_revisions, context)
    identity = _mint("scientific_edge_catalog_writer_proposal", body)
    return _document("scientific_edge_catalog_writer_proposal", identity)


def _validate_writer_identity(identity, context):
    _validate_profile_identity(
        "scientific_edge_catalog_writer_proposal", identity)
    body = identity["payload"]
    required_fields = {
        "schema", "activation", "edge_catalog_scope",
        "edge_catalog_revision_history", "active_edge_catalog_revision",
        "product_current_edges", "validation_annex_current_edges",
        "current_support_claims", "revision_count",
        "product_current_edge_count", "validation_annex_current_edge_count",
        "current_support_claim_count", "global_active_head_outcome",
        "scope_bijection_outcome", "external_annex_product_leakage_count",
        "writer_decision", "writer_accounting_sha256",
        "product_mutation_performed", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required_fields or
            body.get("schema") != EDGE_CATALOG_WRITER_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("global_active_head_outcome") !=
                "EXACTLY_ONE_ACTIVE_EDGE_CATALOG_REVISION" or
            body.get("scope_bijection_outcome") !=
                "ACTIVE_REVISION_BINDS_EXACT_SELECTED_SCOPE" or
            body.get("external_annex_product_leakage_count") != 0 or
            body.get("writer_decision") != "NO_WRITE_PROPOSAL_ONLY" or
            body.get("product_mutation_performed") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid edge-catalog writer proposal body")
    for field in (
            "edge_catalog_revision_history", "product_current_edges",
            "validation_annex_current_edges", "current_support_claims"):
        _validate_reference_set(body[field], "edge-catalog writer " + field)
    expected = _writer_body(
        body["edge_catalog_scope"]["canonical_identity"],
        [
            row["canonical_identity"]
            for row in body["edge_catalog_revision_history"]],
        context)
    if body != expected:
        raise ValueError(
            "stored edge-catalog writer differs from fresh global guards")
    return identity


def validate_edge_catalog_writer_proposal(document, context):
    identity = _validate_document(
        document, "scientific_edge_catalog_writer_proposal")
    _validate_writer_identity(identity, context)
    return document


def registered_domains():
    return {
        profile_id: _PROFILES[profile_id]["domain"]
        for profile_id in _PROFILE_IDS
    }
