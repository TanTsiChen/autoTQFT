"""Proposal-only conflict, assembly, blind-scope, and writer controls.

This module closes the MC-4 proposal path without acquiring product authority.
It keeps the normalized ``spine_record`` history as an independently validated
edge-aggregation component and assembles the complete Atlas view around it.

The four immutable outputs are deliberately separate:

* a current-claim conflict report partitions every ACTIVE, effectively VALID
  policy-fold claim by exact claim key and exact value, retaining every proof;
* an Atlas assembled revision binds the exact spine, normalized-edge history,
  admission/state/availability/policy folds, expected-run receipts, complete
  admitted history, current claims, operational records, artifacts, and prior
  assembled revisions;
* a release-scope manifest requires an independent callback to replay the
  complete expected spine set, so a producer cannot certify a chosen subset;
* a guarded-writer proposal validates a closed assembled history and an exact
  scope bijection, then records ``NO_WRITE_PROPOSAL_ONLY``.  It performs no
  filesystem or database mutation.

Availability, policy coverage, conflict detection, and release eligibility do
not alter scientific validity.  Unequal exclusive values become a typed
conflict and block assembly; no source priority or last-writer rule resolves
them.  Runtime callbacks remain proposal controls.  Released, content-bound
validators and the product writer remain explicit open requirements.
"""

import hashlib
import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

import atlas_claim_bundle as BUNDLES
import atlas_claim_contract_registry as CONTRACTS
import atlas_claim_record as CLAIMS
import atlas_claim_state as STATE
import atlas_release_gate as GATES
import canonical_identity as CI
import kb_identity_v2 as K2
import spine_record as SPINES


CONFLICT_REPORT_SCHEMA = "scientific-current-claim-conflict-report@v1"
CONFLICT_REPORT_BODY_SCHEMA = (
    "scientific-current-claim-conflict-report-body@v1")
CONFLICT_KEY_GROUP_SCHEMA = "scientific-current-claim-key-group@v1"
CONFLICT_VALUE_GROUP_SCHEMA = "scientific-current-exact-value-group@v1"

ASSEMBLED_REVISION_SCHEMA = "atlas-assembled-spine-revision@v1"
ASSEMBLED_REVISION_BODY_SCHEMA = "atlas-assembled-spine-revision-body@v1"

RELEASE_SCOPE_SCHEMA = "scientific-atlas-release-scope-manifest@v1"
RELEASE_SCOPE_BODY_SCHEMA = (
    "scientific-atlas-release-scope-manifest-body@v1")
RELEASE_SCOPE_VERDICT_SCHEMA = "scientific-atlas-release-scope-verdict@v1"

GUARDED_WRITER_SCHEMA = "scientific-guarded-writer-proposal@v1"
GUARDED_WRITER_BODY_SCHEMA = "scientific-guarded-writer-proposal-body@v1"

_ACTIVATION = "proposal-only"
_PROFILE_NAME = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_CONTRACT_REGISTRY, _CONTRACT_RAW = CONTRACTS.load_registry(
    expected_semantic_sha256=CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_PROFILE_IDS = (
    "atlas_assembled_revision",
    "scientific_atlas_release_scope_manifest",
    "scientific_current_claim_conflict_report",
    "scientific_guarded_writer_proposal",
)
_PROFILES = MappingProxyType({
    profile_id: CONTRACTS.identity_profile(_CONTRACT_REGISTRY, profile_id)
    for profile_id in _PROFILE_IDS
})
_DOCUMENT_SPECS = MappingProxyType({
    "atlas_assembled_revision": (
        ASSEMBLED_REVISION_SCHEMA, "assembled_revision_id"),
    "scientific_atlas_release_scope_manifest": (
        RELEASE_SCOPE_SCHEMA, "release_scope_id"),
    "scientific_current_claim_conflict_report": (
        CONFLICT_REPORT_SCHEMA, "conflict_report_id"),
    "scientific_guarded_writer_proposal": (
        GUARDED_WRITER_SCHEMA, "writer_proposal_id"),
})
_LOGICAL_RECORD_SPECS = MappingProxyType({
    CLAIMS.CLAIM_SCHEMA: (
        "claim_id", "scientific_claim_record", "claim"),
    CLAIMS.ASSESSMENT_SCHEMA: (
        "assessment_id", "scientific_assessment_record", "assessment"),
    CLAIMS.ATTEMPT_SCHEMA: (
        "attempt_id", "scientific_attempt_record", "attempt"),
})


class AtlasAssemblyConflict(ValueError):
    """A closed Atlas view is incomplete, ambiguous, or conflicting."""


@dataclass(frozen=True)
class ValidationContext:
    """Runtime-only proposal validators and exact closed resolvers."""

    gate_context: object = None
    spine_record_context: object = None
    normalized_record_resolver: object = None
    conflict_report_resolver: object = None
    assembled_revision_resolver: object = None
    release_scope_resolver: object = None
    dependency_resolver: object = None
    component_resolver: object = None
    release_scope_validators: object = None


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _profile(profile_id):
    try:
        return _PROFILES[profile_id]
    except KeyError as exc:
        raise ValueError("unknown Atlas assembly identity profile") from exc


def _validate_profile_identity(profile_id, identity):
    if not isinstance(identity, dict):
        raise ValueError("Atlas assembly identity must be an object")
    profile = _profile(profile_id)
    CI.validate_identity(
        identity,
        expected_domain=profile["domain"],
        expected_namespace=profile["namespace"])
    if (
            identity["canonicalizer"] != profile["canonicalizer"] or
            identity["digest_algorithm"] != profile["digest_algorithm"]):
        raise ValueError("Atlas assembly identity differs from its profile")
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
        raise ValueError("Atlas assembly address differs from its identity")
    return identity


def _identity_from_value(value, profile_id):
    schema, _address = _DOCUMENT_SPECS[profile_id]
    if isinstance(value, dict) and value.get("schema") == schema:
        return _validate_document(value, profile_id)
    return _validate_profile_identity(profile_id, value)


def _reference(identity):
    return K2.canonical_identity_reference(identity)


def _same_identity(left, right, label):
    try:
        CI.compare_identity_for_write(left, right)
    except CI.IdentityCollisionError as exc:
        raise CI.IdentityCollisionError(
            "%s address names unequal complete identities" % label) from exc
    if left["id"] != right["id"]:
        raise ValueError("%s identities differ" % label)
    return left


def _resolved(reference, resolver, label, *, profile_id=None):
    K2.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    if resolver is None:
        raise ValueError("%s has no closed resolver" % label)
    try:
        stored = resolver(reference["id"]) if callable(resolver) else resolver[
            reference["id"]]
    except (KeyError, TypeError):
        raise ValueError("%s does not resolve in the closed set" % label)
    if (
            isinstance(stored, dict) and
            stored.get("schema") in {
                spec[0] for spec in _DOCUMENT_SPECS.values()}):
        if profile_id is None:
            raise ValueError("%s document resolver lacks a profile" % label)
        stored = _identity_from_value(stored, profile_id)
    CI.validate_identity(stored)
    _same_identity(identity, stored, label)
    if profile_id is not None:
        _validate_profile_identity(profile_id, identity)
    return identity


def _canonical_references(values, label, *, identity_function=None):
    if not isinstance(values, (list, tuple)):
        raise ValueError("%s must be an array" % label)
    result = []
    seen = {}
    for value in values:
        identity = (
            identity_function(value) if identity_function is not None
            else value)
        CI.validate_identity(identity)
        previous = seen.get(identity["id"])
        if previous is not None:
            _same_identity(previous, identity, label)
            raise ValueError("%s contains a duplicate identity" % label)
        seen[identity["id"]] = identity
        result.append(_reference(identity))
    result.sort(key=CI.canonical_json)
    return result


def _validate_reference_set(values, label, *, allow_empty=True):
    if not isinstance(values, list) or (not allow_empty and not values):
        raise ValueError("invalid %s" % label)
    prior = None
    seen = set()
    for row in values:
        K2.validate_identity_reference(row)
        encoded = CI.canonical_json(row)
        if prior is not None and encoded <= prior:
            raise ValueError("%s is duplicated or not canonical" % label)
        prior = encoded
        if row["id"] in seen:
            raise ValueError("%s contains a duplicate address" % label)
        seen.add(row["id"])
    return values


def _profile_name(value, label):
    if not isinstance(value, str) or not _PROFILE_NAME.fullmatch(value):
        raise ValueError("invalid %s" % label)
    return value


def _gate_document(identity, schema, address):
    return {
        "schema": schema,
        address: identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _claim_document(identity):
    return {
        "schema": CLAIMS.CLAIM_SCHEMA,
        "claim_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _normalized_record_document(identity):
    return {
        "schema": SPINES.RECORD_SCHEMA,
        "record_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _bundle_document(identity):
    return {
        "schema": BUNDLES.BUNDLE_SCHEMA,
        "bundle_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _logical_document_identity(document):
    if not isinstance(document, dict) or document.get("schema") not in (
            _LOGICAL_RECORD_SPECS):
        raise ValueError("unsupported Atlas logical record")
    address, _profile_id, kind = _LOGICAL_RECORD_SPECS[document["schema"]]
    if set(document) != {"schema", address, "canonical_identity"}:
        raise ValueError("invalid Atlas logical record document")
    identity = document["canonical_identity"]
    CI.validate_identity(identity)
    if document[address] != identity["id"]:
        raise ValueError("logical record address differs from its identity")
    return kind, identity


def _current_conflict_groups(current_claims):
    """Pure exact-value partition used after a policy fold has validated.

    This function deliberately does not replay claim proofs by itself.  Its
    public caller first validates the complete policy fold, which in turn
    replays the admitted claim/state closure.
    """
    by_key = {}
    for claim in current_claims:
        CI.validate_identity(claim)
        assertion = claim.get("payload", {}).get("assertion")
        if not isinstance(assertion, dict):
            raise ValueError("current claim lacks an exact assertion")
        key_reference = assertion.get("claim_key")
        K2.validate_identity_reference(key_reference)
        key = key_reference["canonical_identity"]
        value = assertion.get("value")
        CI.canonical_bytes(value)
        group = by_key.setdefault(key["id"], {
            "key": key,
            "values": {},
        })
        _same_identity(group["key"], key, "current claim key")
        value_bytes = CI.canonical_json(value)
        group["values"].setdefault(value_bytes, {
            "value": _copy_exact(value), "claims": []})["claims"].append(
                claim)

    rows = []
    conflict_count = 0
    for key_id in sorted(by_key):
        entry = by_key[key_id]
        value_rows = []
        for value_key in sorted(entry["values"]):
            value_entry = entry["values"][value_key]
            claims = [_reference(row) for row in value_entry["claims"]]
            claims.sort(key=CI.canonical_json)
            value_rows.append({
                "schema": CONFLICT_VALUE_GROUP_SCHEMA,
                "value": value_entry["value"],
                "claims": claims,
                "claim_count": len(claims),
            })
        outcome = "CONFLICT" if len(value_rows) > 1 else "COMPATIBLE"
        if outcome == "CONFLICT":
            conflict_count += 1
        rows.append({
            "schema": CONFLICT_KEY_GROUP_SCHEMA,
            "claim_key": _reference(entry["key"]),
            "relation_profile": "exclusive_exact_value@v1",
            "value_groups": value_rows,
            "distinct_value_count": len(value_rows),
            "outcome": outcome,
        })
    rows.sort(key=CI.canonical_json)
    return rows, conflict_count


def _validated_policy_fold(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            GATES.POLICY_FOLD_SCHEMA
        else value)
    document = _gate_document(
        identity, GATES.POLICY_FOLD_SCHEMA, "policy_fold_id")
    GATES.validate_policy_coverage_fold(document, context.gate_context)
    return identity


def _conflict_report_body(policy_fold, context):
    policy = _validated_policy_fold(policy_fold, context)
    policy_body = policy["payload"]
    claims = [
        row["canonical_identity"] for row in policy_body["current_claims"]
    ]
    for reference in policy_body["current_claims"]:
        K2.validate_identity_reference(reference)
    groups, conflict_count = _current_conflict_groups(claims)
    manifest = policy_body["policy_manifest"]["canonical_identity"]
    K2.validate_identity_reference(policy_body["policy_manifest"])
    body = {
        "schema": CONFLICT_REPORT_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "policy_fold": _reference(policy),
        "target_object": _copy_exact(manifest["payload"]["target_object"]),
        "current_claims": _copy_exact(policy_body["current_claims"]),
        "claim_key_groups": groups,
        "current_claim_count": len(claims),
        "conflicting_key_count": conflict_count,
        "conflict_outcome": (
            "CONFLICTS_PRESENT" if conflict_count else "CONFLICT_FREE"),
        "conflict_accounting_sha256": _sha256(groups),
        "scientific_validity_effect": "NONE",
        "product_current_conflict_status_established": False,
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_current_claim_conflict_report(policy_fold, *, context):
    body = _conflict_report_body(policy_fold, context)
    identity = _mint("scientific_current_claim_conflict_report", body)
    document = _document(
        "scientific_current_claim_conflict_report", identity)
    _validate_document(document, "scientific_current_claim_conflict_report")
    return document


def _validate_conflict_report_identity(identity, context):
    _validate_profile_identity(
        "scientific_current_claim_conflict_report", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "policy_fold", "target_object",
                "current_claims", "claim_key_groups", "current_claim_count",
                "conflicting_key_count", "conflict_outcome",
                "conflict_accounting_sha256", "scientific_validity_effect",
                "product_current_conflict_status_established",
                "product_authority"} or
            body.get("schema") != CONFLICT_REPORT_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("conflict_outcome") not in {
                "CONFLICT_FREE", "CONFLICTS_PRESENT"} or
            body.get("scientific_validity_effect") != "NONE" or
            body.get("product_current_conflict_status_established") is not
                False or
            body.get("product_authority") is not False or
            not isinstance(body.get("conflict_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["conflict_accounting_sha256"])):
        raise ValueError("invalid current-claim conflict report")
    policy = body["policy_fold"]["canonical_identity"]
    K2.validate_identity_reference(body["policy_fold"])
    expected = _conflict_report_body(policy, context)
    if body != expected:
        raise ValueError("stored conflict report differs from fresh fold")
    return identity


def validate_current_claim_conflict_report(document, context):
    identity = _validate_document(
        document, "scientific_current_claim_conflict_report")
    _validate_conflict_report_identity(identity, context)
    return document


def _validated_state_fold(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            STATE.STATE_FOLD_SCHEMA
        else value)
    document = _gate_document(
        identity, STATE.STATE_FOLD_SCHEMA, "state_fold_id")
    STATE.validate_state_fold(document, context.gate_context.state_context)
    return identity


def _validated_availability_fold(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            GATES.AVAILABILITY_FOLD_SCHEMA
        else value)
    document = _gate_document(
        identity, GATES.AVAILABILITY_FOLD_SCHEMA, "availability_fold_id")
    GATES.validate_availability_fold(document, context.gate_context)
    return identity


def _expected_receipt_identity(value, context):
    identity = (
        value["canonical_identity"]
        if isinstance(value, dict) and value.get("schema") ==
            GATES.EXPECTED_RECEIPT_SCHEMA
        else value)
    document = _gate_document(
        identity, GATES.EXPECTED_RECEIPT_SCHEMA, "completion_receipt_id")
    GATES.validate_expected_run_receipt(document, context.gate_context)
    return identity


def _normalized_record_identity(value):
    if isinstance(value, dict) and value.get("schema") == SPINES.RECORD_SCHEMA:
        if set(value) != {"schema", "record_id", "canonical_identity"}:
            raise ValueError("invalid normalized spine-record document")
        identity = value["canonical_identity"]
        CI.validate_identity(identity)
        if value["record_id"] != identity["id"]:
            raise ValueError("normalized record address differs from identity")
        return identity
    CI.validate_identity(value)
    return value


def _claim_identity_set_from_state(state):
    references = state["payload"]["claim_states"]
    result = {}
    for row in references:
        reference = row["claim"]
        K2.validate_identity_reference(reference)
        identity = reference["canonical_identity"]
        previous = result.get(identity["id"])
        if previous is not None:
            _same_identity(previous, identity, "state-fold claim")
            raise ValueError("state fold repeats one admitted claim")
        result[identity["id"]] = identity
    return result


def _logical_closure_from_receipts(receipts, context):
    logical = {}
    receipt_identities = []
    seen_receipts = set()
    for value in receipts:
        receipt = _expected_receipt_identity(value, context)
        if receipt["id"] in seen_receipts:
            raise ValueError("expected-run receipts contain a duplicate")
        seen_receipts.add(receipt["id"])
        receipt_identities.append(receipt)
        bundle_reference = receipt["payload"]["claim_bundle"]
        K2.validate_identity_reference(bundle_reference)
        bundle = bundle_reference["canonical_identity"]
        resolver = context.gate_context.claim_bundle_resolver
        if resolver is None:
            raise ValueError("expected-run receipt has no closed bundle resolver")
        try:
            stored = resolver[bundle["id"]] if not callable(resolver) else resolver(
                bundle["id"])
        except (KeyError, TypeError):
            raise ValueError("expected-run claim bundle does not resolve")
        _same_identity(bundle, stored, "expected-run claim bundle")
        for document in BUNDLES.unpack_logical_items(
                _bundle_document(bundle)):
            kind, identity = _logical_document_identity(document)
            previous = logical.get(identity["id"])
            if previous is not None:
                _same_identity(previous[1], identity, "logical record")
                if previous[0] != kind:
                    raise CI.IdentityCollisionError(
                        "one logical record address has two record kinds")
                continue
            logical[identity["id"]] = (kind, identity)
    receipt_identities.sort(key=lambda row: row["id"])
    return receipt_identities, logical


def _exact_identity_maps_equal(left, right, label):
    if set(left) != set(right):
        missing = sorted(set(left) - set(right))
        extra = sorted(set(right) - set(left))
        raise AtlasAssemblyConflict(
            "%s exact cover differs (missing=%s, extra=%s)" %
            (label, missing, extra))
    for item_id in sorted(left):
        _same_identity(left[item_id], right[item_id], label)


def _union_artifact_references(records):
    artifacts = {}
    for kind, identity in records.values():
        if kind not in {"claim", "attempt"}:
            continue
        assertion = identity["payload"]["assertion"]
        for reference in assertion["primary_artifacts"]:
            K2.validate_identity_reference(reference)
            artifact = reference["canonical_identity"]
            previous = artifacts.get(artifact["id"])
            if previous is not None:
                _same_identity(previous, artifact, "primary artifact")
            else:
                artifacts[artifact["id"]] = artifact
    references = [_reference(row) for row in artifacts.values()]
    references.sort(key=CI.canonical_json)
    return references


def _logical_references(records, kind):
    references = [
        _reference(identity)
        for record_kind, identity in records.values()
        if record_kind == kind
    ]
    references.sort(key=CI.canonical_json)
    return references


def _normalized_history(values, spine, context):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("normalized edge history must be nonempty")
    identities = []
    by_id = {}
    for value in values:
        identity = _normalized_record_identity(value)
        previous = by_id.get(identity["id"])
        if previous is not None:
            _same_identity(previous, identity, "normalized record")
            raise ValueError("normalized edge history contains a duplicate")
        if context.normalized_record_resolver is not None:
            try:
                stored = (
                    context.normalized_record_resolver(identity["id"])
                    if callable(context.normalized_record_resolver)
                    else context.normalized_record_resolver[identity["id"]])
            except (KeyError, TypeError):
                raise ValueError("normalized record does not resolve")
            _same_identity(identity, stored, "normalized record")
        by_id[identity["id"]] = identity
        identities.append(identity)
    documents = [_normalized_record_document(row) for row in identities]
    result = SPINES.validate_record_set(
        documents, context.spine_record_context, require_single_head=True)
    if set(result["active_heads"]) != {spine["id"]}:
        raise AtlasAssemblyConflict(
            "normalized history is not exactly for the assembled spine")
    head_ids = result["active_heads"][spine["id"]]
    if len(head_ids) != 1:
        raise AtlasAssemblyConflict(
            "normalized history lacks one exact active head")
    for identity in identities:
        record_spine = identity["payload"]["spine_object"][
            "canonical_identity"]
        _same_identity(spine, record_spine, "normalized record spine")
    references = [_reference(row) for row in identities]
    references.sort(key=CI.canonical_json)
    return references, by_id[head_ids[0]]


def _validated_conflict_report(value, context):
    identity = _identity_from_value(
        value, "scientific_current_claim_conflict_report")
    if context.conflict_report_resolver is not None:
        _resolved(
            _reference(identity), context.conflict_report_resolver,
            "current-claim conflict report",
            profile_id="scientific_current_claim_conflict_report")
    document = _document(
        "scientific_current_claim_conflict_report", identity)
    validate_current_claim_conflict_report(document, context)
    return identity


def _assembled_predecessors(values, spine, context, *, seen=None):
    if not isinstance(values, (list, tuple)):
        raise ValueError("assembled supersedes must be an array")
    result = []
    seen_ids = set()
    for value in values:
        identity = _identity_from_value(value, "atlas_assembled_revision")
        if identity["id"] in seen_ids:
            raise ValueError("assembled supersedes contains a duplicate")
        seen_ids.add(identity["id"])
        if context.assembled_revision_resolver is None:
            raise ValueError("assembled predecessor has no closed resolver")
        _resolved(
            _reference(identity), context.assembled_revision_resolver,
            "assembled predecessor", profile_id="atlas_assembled_revision")
        if seen is not None and identity["id"] in seen:
            raise AtlasAssemblyConflict(
                "assembled revision supersession contains a cycle")
        _validate_assembled_revision_identity(
            identity, context, seen=set(seen or ()))
        previous_spine = identity["payload"]["spine_object"][
            "canonical_identity"]
        _same_identity(spine, previous_spine, "assembled predecessor spine")
        result.append(identity)
    references = [_reference(row) for row in result]
    references.sort(key=CI.canonical_json)
    return references


def _assembly_body(
        spine, normalized_edge_record_history, claim_state_fold,
        availability_fold, policy_fold, conflict_report,
        expected_run_receipts, supersedes, context, *, seen=None):
    K2.validate_spine_identity(spine)
    normalized_refs, normalized_head = _normalized_history(
        normalized_edge_record_history, spine, context)
    state = _validated_state_fold(claim_state_fold, context)
    availability = _validated_availability_fold(availability_fold, context)
    policy = _validated_policy_fold(policy_fold, context)
    report = _validated_conflict_report(conflict_report, context)

    _same_identity(
        state,
        availability["payload"]["claim_state_fold"]["canonical_identity"],
        "availability/state fold")
    _same_identity(
        state, policy["payload"]["claim_state_fold"]["canonical_identity"],
        "policy/state fold")
    _same_identity(
        policy, report["payload"]["policy_fold"]["canonical_identity"],
        "conflict/policy fold")
    if availability["payload"]["availability_outcome"] != "AVAILABLE":
        raise AtlasAssemblyConflict(
            "evidence availability is not exactly established")
    if policy["payload"]["policy_coverage_outcome"] != "COVERED":
        raise AtlasAssemblyConflict(
            "current-policy coverage is not exactly established")
    if report["payload"]["conflict_outcome"] != "CONFLICT_FREE":
        raise AtlasAssemblyConflict(
            "current scientific claims contain an exact-value conflict")

    manifest = policy["payload"]["policy_manifest"]["canonical_identity"]
    policy_target = manifest["payload"]["target_object"][
        "canonical_identity"]
    _same_identity(spine, policy_target, "policy target spine")
    _same_identity(
        spine, report["payload"]["target_object"]["canonical_identity"],
        "conflict-report target spine")
    policy_keys = {}
    for field in ("required_claim_keys", "optional_claim_keys"):
        for reference in manifest["payload"][field]:
            K2.validate_identity_reference(reference)
            key = reference["canonical_identity"]
            previous = policy_keys.get(key["id"])
            if previous is not None:
                _same_identity(previous, key, "current-policy claim key")
                raise ValueError(
                    "current-policy manifest repeats one claim key")
            policy_keys[key["id"]] = key

    receipt_identities, logical = _logical_closure_from_receipts(
        expected_run_receipts, context)
    if not receipt_identities:
        raise AtlasAssemblyConflict(
            "assembled revision has no expected-run completion receipt")
    admitted = _claim_identity_set_from_state(state)
    logical_claims = {
        item_id: identity
        for item_id, (kind, identity) in logical.items()
        if kind == "claim"
    }
    _exact_identity_maps_equal(
        admitted, logical_claims,
        "expected-run receipts versus admitted claim history")

    for claim in admitted.values():
        key_reference = claim["payload"]["assertion"]["claim_key"]
        K2.validate_identity_reference(key_reference)
        key = key_reference["canonical_identity"]
        if key["id"] not in policy_keys:
            raise AtlasAssemblyConflict(
                "admitted claim key is absent from current-policy scope")
        _same_identity(
            policy_keys[key["id"]], key, "admitted policy-scoped claim key")
    for kind, record in logical.values():
        if kind not in {"assessment", "attempt"}:
            continue
        key_reference = record["payload"]["assertion"]["claim_key"]
        K2.validate_identity_reference(key_reference)
        key = key_reference["canonical_identity"]
        if key["id"] not in policy_keys:
            raise AtlasAssemblyConflict(
                "operational record claim key is absent from policy scope")
        _same_identity(
            policy_keys[key["id"]], key,
            "operational policy-scoped claim key")

    current = {
        row["id"]: row["canonical_identity"]
        for row in policy["payload"]["current_claims"]
    }
    state_rows = {
        row["claim"]["id"]: row
        for row in state["payload"]["claim_states"]
    }
    expected_current = {
        claim_id: admitted[claim_id]
        for claim_id, row in state_rows.items()
        if (
            row["effective_validity"] == "VALID" and
            row["lifecycle_state"] == "ACTIVE")
    }
    _exact_identity_maps_equal(
        expected_current, current,
        "state-fold active valid claims versus policy current claims")
    for claim_id, claim in current.items():
        if claim_id not in admitted:
            raise AtlasAssemblyConflict(
                "policy fold contains a non-admitted current claim")
        _same_identity(admitted[claim_id], claim, "current admitted claim")
        row = state_rows[claim_id]
        if not (
                row["effective_validity"] == "VALID" and
                row["lifecycle_state"] == "ACTIVE"):
            raise AtlasAssemblyConflict(
                "policy current claim is not active and effectively valid")

    availability_rows = {
        row["claim"]["id"]: row
        for row in availability["payload"]["claim_availability"]
    }
    if set(availability_rows) != set(admitted):
        raise AtlasAssemblyConflict(
            "availability fold does not cover the complete admitted history")
    if any(
            row["availability_state"] != "AVAILABLE"
            for row in availability_rows.values()):
        raise AtlasAssemblyConflict(
            "one admitted historical claim lacks exact availability")

    current_refs = [_reference(row) for row in current.values()]
    current_refs.sort(key=CI.canonical_json)
    admitted_refs = [_reference(row) for row in admitted.values()]
    admitted_refs.sort(key=CI.canonical_json)
    assessment_refs = _logical_references(logical, "assessment")
    attempt_refs = _logical_references(logical, "attempt")
    artifact_refs = _union_artifact_references(logical)
    receipt_refs = [_reference(row) for row in receipt_identities]
    receipt_refs.sort(key=CI.canonical_json)
    supersedes_refs = _assembled_predecessors(
        supersedes, spine, context, seen=seen)

    accounting_subject = {
        "normalized_edge_record_history": normalized_refs,
        "expected_run_receipts": receipt_refs,
        "admitted_claim_history": admitted_refs,
        "current_claims": current_refs,
        "in_scope_assessments": assessment_refs,
        "in_scope_attempts": attempt_refs,
        "primary_artifacts": artifact_refs,
        "supersedes": supersedes_refs,
    }
    body = {
        "schema": ASSEMBLED_REVISION_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "spine_object": _reference(spine),
        "normalized_edge_record_head": _reference(normalized_head),
        "normalized_edge_record_history": normalized_refs,
        "claim_state_fold": _reference(state),
        "availability_fold": _reference(availability),
        "policy_fold": _reference(policy),
        "conflict_report": _reference(report),
        "expected_run_receipts": receipt_refs,
        "admitted_claim_history": admitted_refs,
        "current_claims": current_refs,
        "in_scope_assessments": assessment_refs,
        "in_scope_attempts": attempt_refs,
        "primary_artifacts": artifact_refs,
        "supersedes": supersedes_refs,
        "accounting": {
            "normalized_edge_record_count": len(normalized_refs),
            "expected_run_receipt_count": len(receipt_refs),
            "admitted_claim_count": len(admitted_refs),
            "current_claim_count": len(current_refs),
            "assessment_count": len(assessment_refs),
            "attempt_count": len(attempt_refs),
            "primary_artifact_count": len(artifact_refs),
            "superseded_revision_count": len(supersedes_refs),
            "content_accounting_sha256": _sha256(accounting_subject),
        },
        "assembly_outcome": "PROPOSAL_CONFLICT_FREE_GATES_SATISFIED",
        "product_current_view_established": False,
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_atlas_assembled_revision(
        spine, *, normalized_edge_record_history, claim_state_fold,
        availability_fold, policy_fold, conflict_report,
        expected_run_receipts, supersedes=(), context):
    body = _assembly_body(
        spine, normalized_edge_record_history, claim_state_fold,
        availability_fold, policy_fold, conflict_report,
        expected_run_receipts, supersedes, context)
    identity = _mint("atlas_assembled_revision", body)
    document = _document("atlas_assembled_revision", identity)
    _validate_document(document, "atlas_assembled_revision")
    return document


def _validate_assembled_revision_identity(identity, context, *, seen=None):
    _validate_profile_identity("atlas_assembled_revision", identity)
    if seen is None:
        seen = set()
    if identity["id"] in seen:
        raise AtlasAssemblyConflict(
            "assembled revision supersession contains a cycle")
    seen.add(identity["id"])
    body = identity["payload"]
    required = {
        "schema", "activation", "spine_object",
        "normalized_edge_record_head", "normalized_edge_record_history",
        "claim_state_fold", "availability_fold", "policy_fold",
        "conflict_report", "expected_run_receipts",
        "admitted_claim_history", "current_claims",
        "in_scope_assessments", "in_scope_attempts", "primary_artifacts",
        "supersedes", "accounting", "assembly_outcome",
        "product_current_view_established", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required or
            body.get("schema") != ASSEMBLED_REVISION_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("assembly_outcome") !=
                "PROPOSAL_CONFLICT_FREE_GATES_SATISFIED" or
            body.get("product_current_view_established") is not False or
            body.get("product_authority") is not False):
        raise ValueError("invalid Atlas assembled revision body")
    spine = body["spine_object"]["canonical_identity"]
    K2.validate_identity_reference(body["spine_object"])
    expected = _assembly_body(
        spine,
        [row["canonical_identity"]
         for row in body["normalized_edge_record_history"]],
        body["claim_state_fold"]["canonical_identity"],
        body["availability_fold"]["canonical_identity"],
        body["policy_fold"]["canonical_identity"],
        body["conflict_report"]["canonical_identity"],
        [row["canonical_identity"]
         for row in body["expected_run_receipts"]],
        [row["canonical_identity"] for row in body["supersedes"]],
        context, seen=seen)
    if body != expected:
        raise ValueError("stored Atlas revision differs from fresh assembly")
    seen.remove(identity["id"])
    return identity


def validate_atlas_assembled_revision(document, context):
    identity = _validate_document(document, "atlas_assembled_revision")
    _validate_assembled_revision_identity(identity, context)
    return document


def _resolved_generic(identity, resolver, label):
    CI.validate_identity(identity)
    if resolver is None:
        raise ValueError("%s has no closed resolver" % label)
    try:
        stored = resolver(identity["id"]) if callable(resolver) else resolver[
            identity["id"]]
    except (KeyError, TypeError):
        raise ValueError("%s does not resolve in the closed set" % label)
    CI.validate_identity(stored)
    _same_identity(identity, stored, label)
    return identity


def _release_scope_body(
        scope_specification, *, scope_profile, scope_component, scope_inputs,
        expected_spines, context):
    specification = _resolved_generic(
        scope_specification, context.dependency_resolver,
        "Atlas release-scope specification")
    component = _resolved_generic(
        scope_component, context.component_resolver,
        "Atlas release-scope component")
    profile = _profile_name(scope_profile, "Atlas release-scope profile")

    input_refs = _canonical_references(
        scope_inputs, "Atlas release-scope inputs")
    if not input_refs:
        raise ValueError("Atlas release-scope inputs must be nonempty")
    resolved_inputs = [
        _resolved_generic(
            row["canonical_identity"], context.dependency_resolver,
            "Atlas release-scope input")
        for row in input_refs
    ]
    spine_refs = _canonical_references(
        expected_spines, "expected Atlas spines")
    for row in spine_refs:
        K2.validate_spine_identity(row["canonical_identity"])

    validator = (
        context.release_scope_validators.get(profile)
        if isinstance(context.release_scope_validators, Mapping)
        else None)
    if not callable(validator):
        raise ValueError("Atlas release scope has no proposal validator")
    verdict = validator(
        _copy_exact(specification),
        scope_inputs=[_copy_exact(row) for row in resolved_inputs],
        expected_spines=[
            _copy_exact(row["canonical_identity"]) for row in spine_refs],
        component=_copy_exact(component))
    expected_verdict = {
        "schema": RELEASE_SCOPE_VERDICT_SCHEMA,
        "scope_profile": profile,
        "outcome": "COMPLETE_EXACT_SPINE_SCOPE",
        "scope_specification": _reference(specification),
        "scope_inputs": input_refs,
        "scope_component": _reference(component),
        "expected_spines": spine_refs,
        "product_authority": False,
    }
    if verdict != expected_verdict:
        raise ValueError(
            "independent Atlas release-scope replay changed the exact cover")
    body = {
        "schema": RELEASE_SCOPE_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "scope_profile": profile,
        "scope_specification": _reference(specification),
        "scope_inputs": input_refs,
        "scope_component": _reference(component),
        "expected_spines": spine_refs,
        "expected_spine_count": len(spine_refs),
        "spine_accounting_sha256": _sha256(spine_refs),
        "scope_outcome": "INDEPENDENT_EXACT_SPINE_SCOPE_REPLAYED",
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_atlas_release_scope_manifest(
        scope_specification, *, scope_profile, scope_component, scope_inputs,
        expected_spines, context):
    body = _release_scope_body(
        scope_specification, scope_profile=scope_profile,
        scope_component=scope_component, scope_inputs=scope_inputs,
        expected_spines=expected_spines, context=context)
    identity = _mint("scientific_atlas_release_scope_manifest", body)
    document = _document(
        "scientific_atlas_release_scope_manifest", identity)
    _validate_document(document, "scientific_atlas_release_scope_manifest")
    return document


def _validate_release_scope_identity(identity, context):
    _validate_profile_identity(
        "scientific_atlas_release_scope_manifest", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "scope_profile",
                "scope_specification", "scope_inputs", "scope_component",
                "expected_spines", "expected_spine_count",
                "spine_accounting_sha256", "scope_outcome",
                "product_authority"} or
            body.get("schema") != RELEASE_SCOPE_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("scope_outcome") !=
                "INDEPENDENT_EXACT_SPINE_SCOPE_REPLAYED" or
            body.get("product_authority") is not False or
            not isinstance(body.get("expected_spine_count"), int) or
            isinstance(body.get("expected_spine_count"), bool) or
            not isinstance(body.get("spine_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["spine_accounting_sha256"])):
        raise ValueError("invalid Atlas release-scope manifest")
    _validate_reference_set(
        body["scope_inputs"], "Atlas release-scope inputs",
        allow_empty=False)
    _validate_reference_set(
        body["expected_spines"], "expected Atlas spines")
    specification = body["scope_specification"]["canonical_identity"]
    component = body["scope_component"]["canonical_identity"]
    K2.validate_identity_reference(body["scope_specification"])
    K2.validate_identity_reference(body["scope_component"])
    expected = _release_scope_body(
        specification, scope_profile=body["scope_profile"],
        scope_component=component,
        scope_inputs=[
            row["canonical_identity"] for row in body["scope_inputs"]],
        expected_spines=[
            row["canonical_identity"] for row in body["expected_spines"]],
        context=context)
    if body != expected:
        raise ValueError(
            "stored Atlas release scope differs from independent replay")
    return identity


def validate_atlas_release_scope_manifest(document, context):
    identity = _validate_document(
        document, "scientific_atlas_release_scope_manifest")
    _validate_release_scope_identity(identity, context)
    return document


def _validated_release_scope(value, context):
    identity = _identity_from_value(
        value, "scientific_atlas_release_scope_manifest")
    _resolved(
        _reference(identity), context.release_scope_resolver,
        "Atlas release-scope manifest",
        profile_id="scientific_atlas_release_scope_manifest")
    _validate_release_scope_identity(identity, context)
    return identity


def _assembled_graph_is_acyclic(records):
    graph = {
        revision_id: [
            row["id"] for row in identity["payload"]["supersedes"]]
        for revision_id, identity in records.items()
    }
    state = {}

    def visit(revision_id):
        status = state.get(revision_id)
        if status == "visiting":
            raise AtlasAssemblyConflict(
                "assembled revision history contains a cycle")
        if status == "done":
            return
        state[revision_id] = "visiting"
        for predecessor in graph[revision_id]:
            if predecessor not in graph:
                raise AtlasAssemblyConflict(
                    "assembled revision history is not supersession-closed")
            visit(predecessor)
        state[revision_id] = "done"

    for revision_id in graph:
        visit(revision_id)


def validate_assembled_revision_set(values, context):
    """Validate one exact, closed assembled-revision history."""
    if not isinstance(values, (list, tuple)):
        raise ValueError("assembled revision history must be an array")
    records = {}
    for value in values:
        identity = _identity_from_value(value, "atlas_assembled_revision")
        previous = records.get(identity["id"])
        if previous is not None:
            _same_identity(previous, identity, "assembled revision")
            raise ValueError("assembled revision history contains a duplicate")
        records[identity["id"]] = identity
    closed_context = replace(context, assembled_revision_resolver=records)
    for identity in records.values():
        _validate_assembled_revision_identity(identity, closed_context)
    _assembled_graph_is_acyclic(records)
    superseded = {
        row["id"]
        for identity in records.values()
        for row in identity["payload"]["supersedes"]
    }
    heads = {}
    for identity in records.values():
        if identity["id"] in superseded:
            continue
        spine = identity["payload"]["spine_object"]["canonical_identity"]
        heads.setdefault(spine["id"], []).append(identity)
    for spine_id, revisions in heads.items():
        if len(revisions) != 1:
            raise AtlasAssemblyConflict(
                "one spine has multiple active assembled revisions: " +
                spine_id)
    return {"records": records, "active_heads": heads}


def _guarded_writer_body(release_scope, assembled_revisions, context):
    scope = _validated_release_scope(release_scope, context)
    history = validate_assembled_revision_set(assembled_revisions, context)
    expected = {
        row["id"]: row["canonical_identity"]
        for row in scope["payload"]["expected_spines"]
    }
    active = {}
    for spine_id, rows in history["active_heads"].items():
        identity = rows[0]
        spine = identity["payload"]["spine_object"]["canonical_identity"]
        active[spine_id] = (spine, identity)
    if set(expected) != set(active):
        missing = sorted(set(expected) - set(active))
        extra = sorted(set(active) - set(expected))
        raise AtlasAssemblyConflict(
            "guarded writer scope differs from active Atlas heads "
            "(missing=%s, extra=%s)" % (missing, extra))
    for spine_id in sorted(expected):
        _same_identity(
            expected[spine_id], active[spine_id][0],
            "guarded writer expected spine")
    for identity in history["records"].values():
        spine_id = identity["payload"]["spine_object"]["id"]
        if spine_id not in expected:
            raise AtlasAssemblyConflict(
                "assembled history contains a spine outside release scope")

    history_refs = [
        _reference(row) for row in history["records"].values()]
    history_refs.sort(key=CI.canonical_json)
    active_refs = [
        _reference(row[1]) for row in active.values()]
    active_refs.sort(key=CI.canonical_json)
    expected_refs = [_reference(row) for row in expected.values()]
    expected_refs.sort(key=CI.canonical_json)
    accounting_subject = {
        "release_scope_manifest": _reference(scope),
        "expected_spines": expected_refs,
        "assembled_revision_history": history_refs,
        "active_revisions": active_refs,
    }
    body = {
        "schema": GUARDED_WRITER_BODY_SCHEMA,
        "activation": _ACTIVATION,
        "release_scope_manifest": _reference(scope),
        "expected_spines": expected_refs,
        "assembled_revision_history": history_refs,
        "active_revisions": active_refs,
        "expected_spine_count": len(expected_refs),
        "assembled_revision_count": len(history_refs),
        "active_revision_count": len(active_refs),
        "scope_bijection_outcome": "EXACT_ONE_ACTIVE_REVISION_PER_EXPECTED_SPINE",
        "writer_decision": "NO_WRITE_PROPOSAL_ONLY",
        "writer_accounting_sha256": _sha256(accounting_subject),
        "product_mutation_performed": False,
        "product_authority": False,
    }
    CI.canonical_bytes(body)
    return body


def mint_guarded_writer_proposal(
        release_scope, assembled_revisions, *, context):
    """Return a nonmutating proposal after all exact writer guards pass."""
    body = _guarded_writer_body(
        release_scope, assembled_revisions, context)
    identity = _mint("scientific_guarded_writer_proposal", body)
    document = _document("scientific_guarded_writer_proposal", identity)
    _validate_document(document, "scientific_guarded_writer_proposal")
    return document


def _validate_guarded_writer_identity(identity, context):
    _validate_profile_identity("scientific_guarded_writer_proposal", identity)
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "release_scope_manifest",
                "expected_spines", "assembled_revision_history",
                "active_revisions", "expected_spine_count",
                "assembled_revision_count", "active_revision_count",
                "scope_bijection_outcome", "writer_decision",
                "writer_accounting_sha256", "product_mutation_performed",
                "product_authority"} or
            body.get("schema") != GUARDED_WRITER_BODY_SCHEMA or
            body.get("activation") != _ACTIVATION or
            body.get("scope_bijection_outcome") !=
                "EXACT_ONE_ACTIVE_REVISION_PER_EXPECTED_SPINE" or
            body.get("writer_decision") != "NO_WRITE_PROPOSAL_ONLY" or
            body.get("product_mutation_performed") is not False or
            body.get("product_authority") is not False or
            not isinstance(body.get("writer_accounting_sha256"), str) or
            not _SHA256.fullmatch(body["writer_accounting_sha256"])):
        raise ValueError("invalid guarded-writer proposal body")
    _validate_reference_set(
        body["expected_spines"], "guarded-writer expected spines")
    _validate_reference_set(
        body["assembled_revision_history"],
        "guarded-writer assembled history")
    _validate_reference_set(
        body["active_revisions"], "guarded-writer active revisions")
    scope = body["release_scope_manifest"]["canonical_identity"]
    K2.validate_identity_reference(body["release_scope_manifest"])
    expected = _guarded_writer_body(
        scope,
        [row["canonical_identity"]
         for row in body["assembled_revision_history"]],
        context)
    if body != expected:
        raise ValueError(
            "stored guarded-writer proposal differs from fresh guards")
    return identity


def validate_guarded_writer_proposal(document, context):
    identity = _validate_document(
        document, "scientific_guarded_writer_proposal")
    _validate_guarded_writer_identity(identity, context)
    return document


def registered_domains():
    return {
        profile_id: _PROFILES[profile_id]["domain"]
        for profile_id in _PROFILE_IDS
    }
