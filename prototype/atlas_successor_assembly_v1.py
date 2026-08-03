"""Conflict-preserving baseline assembly for successor Atlas records.

The adapter freshly validates a successor state fold and its exact admission
manifest, proves full support/claim cover, and requires a canonical physical
DAG packing to reconstruct that manifest exactly.  It retains every proof for
equal claim values and every conflicting value group.  The result is only a
candidate baseline assembly: event semantics, a current-view decision, the
single guarded writer, human release, and product authority all remain absent.
"""

import copy
import json
import os
from functools import lru_cache

import jsonschema

import atlas_claim_bundle as BUNDLE
import atlas_record_assembly_engine as ASSEMBLY_ENGINE
import atlas_record_engine as RECORD_ENGINE
import atlas_successor_admission_v3 as ADMISSION
import atlas_successor_claim_v1 as CLAIMS
import atlas_successor_state_v1 as STATE
import canonical_identity as CI
import identity_domain_registry_artifact_v13 as IDENTITIES
import kb_identity_v2 as K2


DOCUMENT_SCHEMA = "scientific-successor-record-assembly@v1-candidate"
BODY_SCHEMA = "scientific-successor-record-assembly-body@v1"
VALUE_GROUP_SCHEMA = "scientific-successor-claim-value-group@v1"
KEY_GROUP_SCHEMA = "scientific-successor-claim-key-group@v1"
REGISTRY_BINDING_SCHEMA = STATE.REGISTRY_BINDING_SCHEMA

_PROFILE = {
    "object_kind": "scientific_successor_record_assembly",
    "identity_profile": "scientific-successor-record-assembly-body@v1",
    "equivalence_ruleset": (
        "exact-successor-record-cover-conflict-assembly-body-equality@v1"),
}

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_successor_assembly_v1_candidate.schema.json")


def _copy_exact(value):
    # Take one isolated logical snapshot without first expanding a repeated
    # envelope DAG into a materialized JSON string.  Streaming minting still
    # hashes the complete exact value, and schema validation remains exact.
    return copy.deepcopy(value)


@lru_cache(maxsize=1)
def _schema_validator():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _validate_schema(document):
    _schema_validator().validate(document)


@lru_cache(maxsize=1)
def _profile_entry():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return IDENTITIES.resolve_profiles(
        registry, (_PROFILE,),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)[
                _PROFILE["identity_profile"]]


def _mint(payload):
    entry = _profile_entry()
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], _copy_exact(payload))


def _validate_profile_identity(identity):
    entry = _profile_entry()
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("successor assembly identity profile changed")
    return identity


def _reference(identity):
    return RECORD_ENGINE.identity_reference(
        identity, streaming=True, copy_identity=False)


def _reference_identity(reference, label):
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise ValueError(label + " is not an exact identity reference")
    identity = RECORD_ENGINE.validate_identity_streaming(
        reference["canonical_identity"])
    if reference["id"] != identity["id"]:
        raise ValueError(label + " address changed")
    return identity


def _same(left, right, label):
    return RECORD_ENGINE.same_identity(
        left, right, label, streaming=True)


def _document(identity):
    return {
        "schema": DOCUMENT_SCHEMA,
        "assembly_id": identity["id"],
        "canonical_identity": identity,
    }


def assembly_identity(value):
    if isinstance(value, dict) and value.get("schema") == DOCUMENT_SCHEMA:
        if set(value) != {"schema", "assembly_id", "canonical_identity"}:
            raise ValueError("invalid successor assembly document")
        identity = _validate_profile_identity(value["canonical_identity"])
        if value["assembly_id"] != identity["id"]:
            raise ValueError("successor assembly address changed")
        return identity
    return _validate_profile_identity(value)


def _state_record_map(state_identity):
    records = {}
    receipts = {}
    kinds = {}
    for row in state_identity["payload"]["state_rows"]:
        record = _reference_identity(row["record"], "assembly state record")
        receipt = _reference_identity(
            row["admission_receipt"], "assembly state receipt")
        if record["id"] in records or receipt["id"] in receipts:
            raise ValueError("assembly state repeats a record or receipt")
        records[record["id"]] = record
        receipts[receipt["id"]] = receipt
        kinds[record["id"]] = row["record_kind"]
        if (
                row["direct_validity"] != "VALID" or
                row["effective_validity"] != "VALID" or
                row["lifecycle"] != "ACTIVE" or
                row["record_is_product_row"] is not False):
            raise ValueError(
                "baseline assembly received a non-baseline state row")
    return records, receipts, kinds


def _manifest_receipt_map(manifest_identity):
    receipts = {}
    for reference in manifest_identity["payload"]["admission_receipts"]:
        identity = _reference_identity(reference, "assembly manifest receipt")
        if identity["id"] in receipts:
            raise ValueError("assembly manifest repeats a receipt")
        receipts[identity["id"]] = identity
    return receipts


def _claim_projection(record):
    claim = CLAIMS.claim_identity(record)
    assertion = claim["payload"]["assertion"]
    key = _reference_identity(
        assertion["claim_key"], "assembly claim key")
    return key, assertion["value"]


def _canonical_references(records):
    rows = [_reference(record) for record in records]
    RECORD_ENGINE.canonical_sort(rows, streaming=True)
    return rows


def _physical_manifest(manifest_document, records, receipts):
    bundle = BUNDLE.pack_documents([manifest_document])
    roots, logical_items = BUNDLE.validated_physical_documents(bundle)
    if (
            len(roots) != 1 or
            RECORD_ENGINE.iterative_canonical_compare(
                roots[0], manifest_document) != 0):
        raise ValueError(
            "successor assembly physical bundle changed the manifest")
    indexed = {}
    for item in logical_items:
        identity = item["canonical_identity"]
        prior = indexed.setdefault(identity["id"], identity)
        _same(prior, identity, "physical logical item")
    required = dict(records)
    required.update(receipts)
    manifest_identity = manifest_document["canonical_identity"]
    required[manifest_identity["id"]] = manifest_identity
    ASSEMBLY_ENGINE.require_exact_identity_cover(
        required, {key: indexed[key] for key in required if key in indexed},
        "physical record/receipt/manifest cover", streaming=True)
    return bundle, logical_items


def _assembly_document_from_validated(
        state_identity, manifest_identity, manifest_document):
    bound_manifest = _reference_identity(
        state_identity["payload"]["admission_manifest"],
        "assembly state manifest")
    _same(bound_manifest, manifest_identity, "assembly state manifest")
    records, state_receipts, kinds = _state_record_map(state_identity)
    manifest_records = ADMISSION._manifest_record_map(manifest_identity)
    manifest_receipts = _manifest_receipt_map(manifest_identity)
    ASSEMBLY_ENGINE.require_exact_identity_cover(
        manifest_records, records, "assembly admitted/state record cover",
        streaming=True)
    ASSEMBLY_ENGINE.require_exact_identity_cover(
        manifest_receipts, state_receipts,
        "assembly admitted/state receipt cover", streaming=True)

    support = [
        records[record_id] for record_id in sorted(records)
        if kinds[record_id] != "scientific_claim_record"]
    claims = [
        records[record_id] for record_id in sorted(records)
        if kinds[record_id] == "scientific_claim_record"]
    if not claims:
        raise ValueError("successor assembly contains no scientific claims")
    conflict_groups, conflict_count = (
        ASSEMBLY_ENGINE.exclusive_exact_value_groups(
            claims, projection=_claim_projection,
            reference_factory=_reference, copy_exact=_copy_exact,
            value_group_schema=VALUE_GROUP_SCHEMA,
            key_group_schema=KEY_GROUP_SCHEMA,
            record_references_field="claims",
            record_count_field="claim_count",
            key_reference_field="claim_key"))

    record_history = _canonical_references(records.values())
    support_history = _canonical_references(support)
    claim_history = _canonical_references(claims)
    physical_bundle, logical_items = _physical_manifest(
        manifest_document, records, manifest_receipts)
    bundle_identity = physical_bundle["canonical_identity"]
    bundle_body = bundle_identity["payload"]

    accounting = {
        "record_history": record_history,
        "support_history": support_history,
        "claim_history": claim_history,
        "baseline_active_valid_claims": claim_history,
        "claim_key_groups": conflict_groups,
    }
    payload = {
        "schema": BODY_SCHEMA,
        "activation": "release-candidate",
        "identity_registry_binding": STATE.identity_registry_binding(),
        "runtime_contract": _copy_exact(
            manifest_identity["payload"]["runtime_contract"]),
        "admission_manifest": _reference(manifest_identity),
        "state_fold": _reference(state_identity),
        "physical_manifest_bundle": _reference(bundle_identity),
        "physical_envelope_node_count": len(
            bundle_body["envelope_nodes"]),
        "physical_logical_item_count": len(logical_items),
        "physical_logical_item_accounting_sha256": bundle_body[
            "logical_item_accounting_sha256"],
        "assembly_status": "candidate_baseline_assembly_events_deferred",
        "record_history": record_history,
        "support_history": support_history,
        "claim_history": claim_history,
        "baseline_active_valid_claims": claim_history,
        "claim_key_groups": conflict_groups,
        "conflict_count": conflict_count,
        "conflict_status": (
            "CONFLICT_PRESENT" if conflict_count else "CONFLICT_FREE"),
        "record_count": len(record_history),
        "support_record_count": len(support_history),
        "claim_record_count": len(claim_history),
        "dependency_edge_index": _copy_exact(
            manifest_identity["payload"]["dependency_edge_index"]),
        "dependency_accounting_sha256": manifest_identity["payload"][
            "dependency_accounting_sha256"],
        "assembly_accounting_sha256": CI.iterative_canonical_sha256(
            accounting),
        "closed_record_cover": True,
        "complete_support_closure": True,
        "physical_manifest_roundtrip_complete": True,
        "event_semantics_complete": False,
        "current_view_authority": False,
        "single_guarded_writer_invoked": False,
        "released_assembly_established": False,
        "writer_authority": False,
        "product_authority": False,
    }
    identity = _mint(payload)
    document = _document(identity)
    _validate_schema(document)
    return document


def _mint_assembly(
        state_fold, admission_manifest, execution, transaction):
    """Mint inside one caller-owned, exact replay transaction."""
    if not isinstance(transaction, ADMISSION._ReplayTransaction):
        raise ValueError("successor assembly lacks an exact replay transaction")
    state = STATE._validate_state_fold(
        state_fold, admission_manifest, execution, transaction)
    manifest = ADMISSION._manifest_identity(admission_manifest)
    return _assembly_document_from_validated(
        state, manifest, admission_manifest)


def mint_assembly(state_fold, admission_manifest, *, execution):
    """Freshly replay one state/manifest pair and mint a baseline assembly."""
    return _mint_assembly(
        state_fold, admission_manifest, execution,
        ADMISSION._ReplayTransaction())


def _prevalidate_assembly_bindings(
        document, state, manifest, *, require_released=False):
    """Check local assembly bytes and parent edges before any replay."""
    if require_released:
        raise ValueError("successor assembly has no released authority")
    _validate_schema(document)
    identity = assembly_identity(document)
    state = STATE.state_identity(state)
    manifest = ADMISSION._manifest_identity(manifest)
    bound_state = _reference_identity(
        identity["payload"]["state_fold"], "assembly state fold")
    bound_manifest = _reference_identity(
        identity["payload"]["admission_manifest"],
        "assembly admission manifest")
    _same(bound_state, state, "assembly state fold")
    _same(bound_manifest, manifest, "assembly admission manifest")
    return identity, state, manifest


def _validate_assembly_from_validated(
        document, state, manifest, manifest_document, *, expected=None,
        require_released=False, prevalidated=None):
    """Validate assembly structure after state and admission validation.

    ``expected`` may be a transaction-local deterministic assembly minted by
    this module.  It removes repeated envelope construction only; the exact
    state and manifest bindings below are always rechecked.
    """
    state = STATE.state_identity(state)
    manifest = ADMISSION._manifest_identity(manifest)
    if prevalidated is None:
        identity, bound_state, bound_manifest = (
            _prevalidate_assembly_bindings(
                document, state, manifest,
                require_released=require_released))
    else:
        if require_released:
            raise ValueError("successor assembly has no released authority")
        identity, bound_state, bound_manifest = prevalidated
        identity = assembly_identity(identity)
        bound_state = STATE.state_identity(bound_state)
        bound_manifest = ADMISSION._manifest_identity(bound_manifest)
        _same(bound_state, state, "prevalidated assembly state")
        _same(bound_manifest, manifest, "prevalidated assembly manifest")
    if expected is None:
        expected = _assembly_document_from_validated(
            state, manifest, manifest_document)
    expected_identity = assembly_identity(expected)
    _same(
        _reference_identity(
            expected_identity["payload"]["state_fold"],
            "expected assembly state fold"),
        state, "expected assembly state fold")
    _same(
        _reference_identity(
            expected_identity["payload"]["admission_manifest"],
            "expected assembly admission manifest"),
        manifest, "expected assembly admission manifest")
    _same(identity, expected_identity, "successor assembly")
    return identity


def _validate_assembly(
        document, state_fold, admission_manifest, execution, transaction,
        *, require_released=False):
    if not isinstance(transaction, ADMISSION._ReplayTransaction):
        raise ValueError("successor assembly lacks an exact replay transaction")
    state_identity = STATE.state_identity(state_fold)
    manifest_identity = ADMISSION._manifest_identity(admission_manifest)
    prevalidated_assembly = _prevalidate_assembly_bindings(
        document, state_identity, manifest_identity,
        require_released=require_released)
    state = STATE._validate_state_fold(
        state_fold, admission_manifest, execution, transaction)
    manifest = ADMISSION._manifest_identity(admission_manifest)
    return _validate_assembly_from_validated(
        document, state, manifest, admission_manifest,
        require_released=require_released,
        prevalidated=prevalidated_assembly)


def validate_assembly(
        document, state_fold, admission_manifest, *, execution,
        require_released=False):
    _validate_assembly(
        document, state_fold, admission_manifest, execution,
        ADMISSION._ReplayTransaction(),
        require_released=require_released)
    return document
