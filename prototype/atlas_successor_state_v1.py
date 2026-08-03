"""Baseline state fold for freshly admitted successor records.

This candidate adapter freshly validates one admission-v3 manifest and folds
all of its support and claim records through the version-neutral state engine.
It intentionally implements only the admission baseline (VALID/ACTIVE).  No
validity or lifecycle event identity has been approved yet, so event arrays
must remain empty and the resulting fold has no writer, release, current-view,
or product authority.
"""

import copy
import json
import os
from functools import lru_cache

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import atlas_record_state_engine as STATE_ENGINE
import atlas_successor_admission_v1 as ADMISSION_V1
import atlas_successor_admission_v3 as ADMISSION
import canonical_identity as CI
import identity_domain_registry_artifact_v13 as IDENTITIES
import kb_identity_v2 as K2


DOCUMENT_SCHEMA = "scientific-successor-record-state-fold@v1-candidate"
BODY_SCHEMA = "scientific-successor-record-state-fold-body@v1"
STATE_ROW_SCHEMA = "scientific-successor-record-current-state@v1"
BLOCKER_SCHEMA = "scientific-successor-record-state-blocker@v1"
REGISTRY_BINDING_SCHEMA = (
    "scientific-successor-identity-registry-binding@v1")

_PROFILE = {
    "object_kind": "scientific_successor_record_state_fold",
    "identity_profile": "scientific-successor-record-state-fold-body@v1",
    "equivalence_ruleset": (
        "exact-admitted-record-baseline-state-dependency-fold-body-"
        "equality@v1"),
}

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_successor_state_v1_candidate.schema.json")


def _copy_exact(value):
    # Preserve the already validated logical value while taking one isolated
    # snapshot.  deepcopy retains repeated envelopes as an in-memory DAG;
    # the streaming mint below still traverses and hashes the complete exact
    # JSON value, so this changes no identity or validation semantics.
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
        raise ValueError("successor state identity profile changed")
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
        "state_fold_id": identity["id"],
        "canonical_identity": identity,
    }


def state_identity(value):
    if isinstance(value, dict) and value.get("schema") == DOCUMENT_SCHEMA:
        if set(value) != {
                "schema", "state_fold_id", "canonical_identity"}:
            raise ValueError("invalid successor state-fold document")
        identity = _validate_profile_identity(value["canonical_identity"])
        if value["state_fold_id"] != identity["id"]:
            raise ValueError("successor state-fold address changed")
        return identity
    return _validate_profile_identity(value)


def identity_registry_binding():
    """Return the exact candidate identity registry bound by this adapter."""
    return {
        "schema": REGISTRY_BINDING_SCHEMA,
        "registry_schema": IDENTITIES.SCHEMA,
        "registry_version": IDENTITIES.REGISTRY_VERSION,
        "semantic_sha256": IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    }


def _manifest_identity_from_document(document, execution, transaction):
    return ADMISSION._validate_admission_manifest(
        document, execution, transaction)


def _receipt_rows(manifest_identity):
    rows = {}
    for receipt_reference in manifest_identity["payload"][
            "admission_receipts"]:
        receipt = ADMISSION._receipt_identity(
            _reference_identity(receipt_reference, "state admission receipt"))
        receipt_body = receipt["payload"]
        record = ADMISSION._receipt_record(receipt)
        record_kind = ADMISSION._record_kind(record)
        if receipt_body.get("record_kind") != record_kind:
            raise ValueError("state receipt record kind changed")
        if (
                receipt_body.get("decision") !=
                "CANDIDATE_VALIDATED_NOT_RELEASED" or
                receipt_body.get("baseline_validity") != "VALID" or
                receipt_body.get("baseline_lifecycle") != "ACTIVE" or
                receipt_body.get("record_is_product_row") is not False or
                receipt_body.get("released_authority") is not False or
                receipt_body.get("product_authority") is not False):
            raise ValueError(
                "state receipt does not establish the exact candidate "
                "baseline")
        dependency_rows = ADMISSION._canonical_dependency_rows(record)
        if receipt_body.get("schema") == ADMISSION.RECEIPT_BODY_SCHEMA:
            if receipt_body.get("record_dependencies") != dependency_rows:
                raise ValueError("claim receipt typed dependencies changed")
        elif receipt_body.get("schema") == ADMISSION_V1.RECEIPT_BODY_SCHEMA:
            legacy_dependencies = [
                row["record"] for row in dependency_rows]
            if (
                    any(row["role"] != "support_dependency"
                        for row in dependency_rows) or
                    receipt_body.get("support_dependencies") !=
                    legacy_dependencies):
                raise ValueError(
                    "legacy support receipt dependencies changed")
        else:
            raise ValueError("state received an unknown receipt version")
        if record["id"] in rows:
            raise ValueError("state has multiple receipts for one record")
        rows[record["id"]] = {
            "record": record,
            "record_kind": record_kind,
            "receipt": receipt,
            "dependency_rows": dependency_rows,
            "baseline_validity": receipt_body["baseline_validity"],
            "baseline_lifecycle": receipt_body["baseline_lifecycle"],
        }
    return rows


def _kind_counts(rows):
    counts = {}
    for row in rows.values():
        kind = row["record_kind"]
        counts[kind] = counts.get(kind, 0) + 1
    return [
        {"record_kind": kind, "count": counts[kind]}
        for kind in sorted(counts)]


def _state_document_from_validated_manifest(manifest_identity):
    manifest_body = manifest_identity["payload"]
    receipt_rows = _receipt_rows(manifest_identity)
    records = {
        record_id: row["record"] for record_id, row in receipt_rows.items()}
    if len(records) != manifest_body["record_count"]:
        raise ValueError("state record cover differs from admission manifest")
    counts = _kind_counts(receipt_rows)
    if counts != manifest_body["record_kind_counts"]:
        raise ValueError("state record-kind cover differs from manifest")

    dependencies = RECORD_ENGINE.dependency_sets(
        records, manifest_body["dependency_edge_index"],
        dependency_field="dependency_record",
        dependent_field="dependent_record", streaming=True)
    direct_states = {
        record_id: row["baseline_validity"]
        for record_id, row in receipt_rows.items()}
    folded = STATE_ENGINE.fold_effective_validity(
        records, dependencies, direct_states,
        reference_factory=_reference, blocker_schema=BLOCKER_SCHEMA,
        blocker_record_field="record", streaming=True)

    state_rows = []
    for record_id in sorted(records):
        source = receipt_rows[record_id]
        result = folded[record_id]
        if (
                result["effective"] != "VALID" or
                result["basis"] !=
                "ADMISSION_OR_EXPLICIT_REVALIDATION" or
                result["blockers"]):
            raise ValueError(
                "baseline-only state unexpectedly changed scientific "
                "validity")
        state_rows.append({
            "schema": STATE_ROW_SCHEMA,
            "record_kind": source["record_kind"],
            "record": _reference(source["record"]),
            "admission_receipt": _reference(source["receipt"]),
            "record_dependencies": _copy_exact(
                source["dependency_rows"]),
            "direct_validity": source["baseline_validity"],
            "effective_validity": result["effective"],
            "validity_basis": result["basis"],
            "dependency_blockers": result["blockers"],
            "lifecycle": source["baseline_lifecycle"],
            "validity_event_head": None,
            "lifecycle_event_head": None,
            "record_is_product_row": False,
        })
    RECORD_ENGINE.canonical_sort(state_rows, streaming=True)

    runtime = _reference_identity(
        manifest_body["runtime_contract"], "state runtime contract")
    payload = {
        "schema": BODY_SCHEMA,
        "activation": "release-candidate",
        "identity_registry_binding": identity_registry_binding(),
        "runtime_contract": _reference(runtime),
        "admission_manifest": _reference(manifest_identity),
        "lineage_status": "single-revision-candidate-events-deferred",
        "validity_events": [],
        "lifecycle_events": [],
        "state_event_status": "candidate_baseline_only_events_deferred",
        "state_rows": state_rows,
        "record_count": len(state_rows),
        "record_kind_counts": counts,
        "dependency_edge_index": _copy_exact(
            manifest_body["dependency_edge_index"]),
        "dependency_accounting_sha256": manifest_body[
            "dependency_accounting_sha256"],
        "state_accounting_sha256": CI.iterative_canonical_sha256(
            state_rows),
        "closed_admitted_record_cover": True,
        "event_semantics_complete": False,
        "released_state_established": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    identity = _mint(payload)
    document = _document(identity)
    _validate_schema(document)
    return document


def _mint_state_fold(admission_manifest, execution, transaction):
    """Mint inside one caller-owned, exact replay transaction."""
    if not isinstance(transaction, ADMISSION._ReplayTransaction):
        raise ValueError("successor state lacks an exact replay transaction")
    manifest = _manifest_identity_from_document(
        admission_manifest, execution, transaction)
    return _state_document_from_validated_manifest(manifest)


def mint_state_fold(admission_manifest, *, execution):
    """Freshly validate one exact admission manifest and mint its baseline."""
    return _mint_state_fold(
        admission_manifest, execution, ADMISSION._ReplayTransaction())


def _prevalidate_state_fold_binding(
        document, manifest, *, require_released=False):
    """Check local state bytes and its manifest edge before any replay."""
    if require_released:
        raise ValueError("successor baseline state has no released authority")
    _validate_schema(document)
    identity = state_identity(document)
    manifest = ADMISSION._manifest_identity(manifest)
    bound_manifest = _reference_identity(
        identity["payload"]["admission_manifest"],
        "state admission manifest")
    _same(bound_manifest, manifest, "state admission manifest")
    return identity, manifest


def _validate_state_fold_from_validated_manifest(
        document, manifest, *, expected=None, require_released=False,
        prevalidated=None):
    """Validate state structure after admission replay already succeeded.

    ``expected`` is an optional transaction-local deterministic fold minted by
    this module.  Supplying it avoids rebuilding the same immutable state DAG;
    it never substitutes for admission validation, which remains the caller's
    responsibility.
    """
    manifest = ADMISSION._manifest_identity(manifest)
    if prevalidated is None:
        identity, bound_manifest = _prevalidate_state_fold_binding(
            document, manifest, require_released=require_released)
    else:
        if require_released:
            raise ValueError(
                "successor baseline state has no released authority")
        identity, bound_manifest = prevalidated
        identity = state_identity(identity)
        bound_manifest = ADMISSION._manifest_identity(bound_manifest)
        _same(bound_manifest, manifest, "prevalidated state manifest")
    if expected is None:
        expected = _state_document_from_validated_manifest(manifest)
    expected_identity = state_identity(expected)
    expected_manifest = _reference_identity(
        expected_identity["payload"]["admission_manifest"],
        "expected state admission manifest")
    _same(expected_manifest, manifest, "expected state admission manifest")
    _same(identity, expected_identity, "successor state fold")
    return identity


def _validate_state_fold(
        document, admission_manifest, execution, transaction,
        *, require_released=False):
    if not isinstance(transaction, ADMISSION._ReplayTransaction):
        raise ValueError("successor state lacks an exact replay transaction")
    prevalidated = _prevalidate_state_fold_binding(
        document, ADMISSION._manifest_identity(admission_manifest),
        require_released=require_released)
    manifest = _manifest_identity_from_document(
        admission_manifest, execution, transaction)
    return _validate_state_fold_from_validated_manifest(
        document, manifest, require_released=require_released,
        prevalidated=prevalidated)


def validate_state_fold(
        document, admission_manifest, *, execution, require_released=False):
    _validate_state_fold(
        document, admission_manifest, execution,
        ADMISSION._ReplayTransaction(), require_released=require_released)
    return document
