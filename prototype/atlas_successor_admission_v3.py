"""Typed assurance and mixed admission for successor N/F/R claims.

Claim receipts use a v2 body with role-preserving record dependencies.  One
v2 manifest may contain legacy support-receipt v1, F/R support assurance v2,
and successor claim-receipt v2 identities without reinterpreting any older
record.  Claim assurance freshly validates an exact dependency-only manifest
and requires it to equal the complete transitive dependency closure of the
target claim.

Exact replay reuse is transaction-local and collision-safe.  It never changes
the scientific universe or turns an operational failure into a verdict.  No
record here has released admission, state, writer, migration, or product
authority.
"""

import copy
import json
import os
from functools import cmp_to_key, lru_cache

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import atlas_successor_admission_v1 as ADMISSION_V1
import atlas_successor_admission_v2 as ADMISSION_V2
import atlas_successor_claim_v1 as CLAIMS
import atlas_support_record_v1 as SUPPORT_V1
import atlas_support_record_v2 as SUPPORT_V2
import canonical_identity as CI
import identity_domain_registry_artifact_v12 as IDENTITIES
import kb_identity_v2 as K2


ASSURANCE_DOCUMENT_SCHEMA = (
    "scientific-successor-claim-assurance-bundle@v1-candidate")
ASSURANCE_BODY_SCHEMA = "scientific-successor-claim-assurance-body@v1"
RECEIPT_DOCUMENT_SCHEMA = (
    "scientific-successor-record-admission-receipt@v2-candidate")
RECEIPT_BODY_SCHEMA = (
    "scientific-successor-record-admission-receipt-body@v2")
MANIFEST_DOCUMENT_SCHEMA = (
    "scientific-successor-record-admission-manifest@v2-candidate")
MANIFEST_BODY_SCHEMA = (
    "scientific-successor-record-admission-manifest-body@v2")
DEPENDENCY_ROW_SCHEMA = "scientific-successor-record-dependency@v2"
DEPENDENCY_EDGE_SCHEMA = "scientific-successor-record-dependency-edge@v2"
SUPPORT_ITEM_SCHEMA = "scientific-successor-claim-assurance-support-item@v1"

AdmissionExecutionContext = ADMISSION_V1.AdmissionExecutionContext

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_successor_admission_v3_candidate.schema.json")

_ASSURANCE_PROFILE = {
    "object_kind": "scientific_successor_claim_assurance_bundle",
    "identity_profile": "scientific-successor-claim-assurance-body@v1",
    "equivalence_ruleset": (
        "exact-claim-target-admitted-dependency-replay-accounting-"
        "body-equality@v1"),
}
_RECEIPT_PROFILE = {
    "object_kind": "scientific_successor_record_admission_receipt",
    "identity_profile": (
        "scientific-successor-record-admission-receipt-body@v2"),
    "equivalence_ruleset": (
        "exact-record-assurance-typed-dependency-receipt-body-"
        "equality@v2"),
}
_MANIFEST_PROFILE = {
    "object_kind": "scientific_successor_record_admission_manifest",
    "identity_profile": (
        "scientific-successor-record-admission-manifest-body@v2"),
    "equivalence_ruleset": (
        "exact-mixed-version-record-receipt-typed-dependency-manifest-"
        "body-equality@v2"),
}


class _ReplayTransaction(ADMISSION_V1._ReplayTransaction):
    """One exact outer admission transaction; never serialized."""

    __slots__ = (
        "validated_receipts", "validated_manifests", "validated_claims",
        "execution_reuse_key")

    def __init__(self):
        super().__init__()
        self.validated_receipts = {}
        self.validated_manifests = {}
        self.validated_claims = {}
        self.execution_reuse_key = None


def _bind_execution(transaction, execution):
    """Forbid one private replay transaction from crossing executions."""
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("admission-v3 lacks an exact replay transaction")
    key = ADMISSION_V1._execution_reuse_key(execution)
    if transaction.execution_reuse_key is None:
        transaction.execution_reuse_key = key
    elif transaction.execution_reuse_key != key:
        raise ValueError(
            "one admission replay transaction crossed execution contexts")


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def _profile_entries():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return IDENTITIES.resolve_profiles(
        registry, (_ASSURANCE_PROFILE, _RECEIPT_PROFILE, _MANIFEST_PROFILE),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)


def _profile(profile):
    return _profile_entries()[profile["identity_profile"]]


def _mint(profile, payload):
    entry = _profile(profile)
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], copy.deepcopy(payload))


def _validate_profile_identity(profile, identity):
    entry = _profile(profile)
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("successor admission-v3 identity profile changed")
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
    identity = reference["canonical_identity"]
    RECORD_ENGINE.validate_identity_streaming(identity)
    if reference["id"] != identity["id"]:
        raise ValueError(label + " address changed")
    return identity


def _same(left, right, label):
    return RECORD_ENGINE.same_identity(
        left, right, label, streaming=True)


def _document(schema, address_field, identity):
    return {
        "schema": schema,
        address_field: identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document, schema, address_field, profile):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", address_field, "canonical_identity"} or
            document.get("schema") != schema):
        raise ValueError("invalid successor admission-v3 document")
    identity = _validate_profile_identity(
        profile, document["canonical_identity"])
    if document[address_field] != identity["id"]:
        raise ValueError("successor admission-v3 address changed")
    return identity


def _memo_hit(bucket, identity, label):
    prior = bucket.get(identity["id"])
    if prior is None:
        return False
    _same(prior, identity, label)
    return True


def _record_runtime(identity):
    body = identity.get("payload")
    if not isinstance(body, dict) or "runtime_contract" not in body:
        raise ValueError("admitted record has no runtime binding")
    return _reference_identity(body["runtime_contract"], "record runtime")


def _old_receipt_identity(value):
    if (
            isinstance(value, dict) and
            value.get("schema") == ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA):
        if set(value) != {"schema", "receipt_id", "canonical_identity"}:
            raise ValueError("invalid v1 admission receipt document")
        identity = value["canonical_identity"]
        if value["receipt_id"] != identity.get("id"):
            raise ValueError("v1 admission receipt address changed")
    else:
        identity = value
    return ADMISSION_V1._validate_profile_identity(
        ADMISSION_V1._RECEIPT_PROFILE, identity)


def _receipt_identity(value):
    if (
            isinstance(value, dict) and
            value.get("schema") == RECEIPT_DOCUMENT_SCHEMA):
        return _document_identity(
            value, RECEIPT_DOCUMENT_SCHEMA, "receipt_id", _RECEIPT_PROFILE)
    if (
            isinstance(value, dict) and
            value.get("schema") == ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA):
        return _old_receipt_identity(value)
    body_schema = value.get("payload", {}).get("schema") if isinstance(
        value, dict) else None
    if body_schema == RECEIPT_BODY_SCHEMA:
        return _validate_profile_identity(_RECEIPT_PROFILE, value)
    return _old_receipt_identity(value)


def _receipt_record(identity):
    body = identity.get("payload")
    if not isinstance(body, dict):
        raise ValueError("admission receipt has no body")
    if body.get("schema") == RECEIPT_BODY_SCHEMA:
        _validate_profile_identity(_RECEIPT_PROFILE, identity)
        if "record" not in body:
            raise ValueError("claim receipt does not contain a record")
        return _reference_identity(body["record"], "claim receipt record")
    if body.get("schema") == ADMISSION_V1.RECEIPT_BODY_SCHEMA:
        return ADMISSION_V1._receipt_record(identity)
    raise ValueError("mixed manifest contains an unknown receipt version")


def _record_kind(identity):
    body_schema = identity.get("payload", {}).get("schema")
    if body_schema == CLAIMS.BODY_SCHEMA:
        return "scientific_claim_record"
    if body_schema in (
            SUPPORT_V1.SUBJECT_BODY_SCHEMA, SUPPORT_V2.BODY_SCHEMA):
        return "scientific_subject_resolution_record"
    if body_schema == SUPPORT_V1.RELATION_BODY_SCHEMA:
        return "scientific_artifact_relation_record"
    raise ValueError("admission-v3 graph contains an unknown record family")


def _claim_dependency_fields(identity):
    body = identity.get("payload")
    assertion = body.get("assertion") if isinstance(body, dict) else None
    if (
            not isinstance(body, dict) or
            not isinstance(assertion, dict) or
            not isinstance(assertion.get("support_dependencies"), list) or
            not isinstance(assertion.get("required_claims"), list) or
            any(
                not isinstance(row, dict) or "claim" not in row
                for row in assertion.get("required_claims", []))):
        raise ValueError("claim has no deterministic dependency arrays")
    return body, assertion


def _record_dependencies(identity):
    body_schema = identity.get("payload", {}).get("schema")
    if body_schema == CLAIMS.BODY_SCHEMA:
        _claim_dependency_fields(identity)
        return CLAIMS.record_dependencies(identity)
    if body_schema == SUPPORT_V2.BODY_SCHEMA:
        return ADMISSION_V2._record_dependencies(identity)
    if body_schema in (
            SUPPORT_V1.SUBJECT_BODY_SCHEMA, SUPPORT_V1.RELATION_BODY_SCHEMA):
        return ADMISSION_V1._record_dependencies(identity)
    raise ValueError("record dependency adapter received an unknown family")


def _canonical_dependency_rows(identity):
    rows = [{
        "schema": DEPENDENCY_ROW_SCHEMA,
        "role": role,
        "record": _reference(dependency),
    } for role, dependency in _record_dependencies(identity)]
    rows.sort(key=cmp_to_key(RECORD_ENGINE.iterative_canonical_compare))
    keys = {(row["role"], row["record"]["id"]) for row in rows}
    if len(keys) != len(rows):
        raise ValueError("claim receipt repeats a typed dependency")
    return rows


def _canonical_receipt_references(receipts):
    if not isinstance(receipts, (list, tuple)) or not receipts:
        raise ValueError("admission-v3 manifest requires receipts")
    rows = [_reference(_receipt_identity(value)) for value in receipts]
    rows.sort(key=cmp_to_key(RECORD_ENGINE.iterative_canonical_compare))
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("admission-v3 manifest repeats a receipt")
    return rows


def _manifest_from_receipts(receipt_references, runtime_cache=None):
    runtime_cache = {} if runtime_cache is None else runtime_cache
    graph = RECORD_ENGINE.build_admission_graph(
        receipt_references, _receipt_record, _record_dependencies,
        edge_schema=DEPENDENCY_EDGE_SCHEMA,
        dependency_field="dependency_record",
        dependent_field="dependent_record", streaming=True)
    runtime = None
    counts = {}
    for record in graph["records"].values():
        candidate = _record_runtime(record)
        CLAIMS._runtime_binding(candidate, runtime_cache)
        if runtime is None:
            runtime = candidate
        else:
            _same(runtime, candidate, "admission-v3 manifest runtime")
        kind = _record_kind(record)
        counts[kind] = counts.get(kind, 0) + 1
    if runtime is None:
        raise ValueError("admission-v3 manifest has no records")
    return graph, runtime, counts


def _manifest_document(receipt_references, runtime_cache=None):
    graph, runtime, counts = _manifest_from_receipts(
        receipt_references, runtime_cache)
    payload = {
        "schema": MANIFEST_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": _reference(runtime),
        "lineage_status": (
            "single-revision-candidate-state-lineage-deferred"),
        "extends": [],
        "admission_receipts": list(receipt_references),
        "record_count": len(graph["records"]),
        "record_kind_counts": [
            {"record_kind": kind, "count": counts[kind]}
            for kind in sorted(counts)],
        "dependency_edge_index": graph["dependency_edges"],
        "receipt_accounting_sha256": graph["receipt_accounting_sha256"],
        "dependency_accounting_sha256": graph[
            "dependency_accounting_sha256"],
        "released_admission_established": False,
        "product_authority": False,
    }
    identity = _mint(_MANIFEST_PROFILE, payload)
    return _document(MANIFEST_DOCUMENT_SCHEMA, "manifest_id", identity)


def _manifest_identity(value):
    if (
            isinstance(value, dict) and
            value.get("schema") == MANIFEST_DOCUMENT_SCHEMA):
        return _document_identity(
            value, MANIFEST_DOCUMENT_SCHEMA, "manifest_id",
            _MANIFEST_PROFILE)
    return _validate_profile_identity(_MANIFEST_PROFILE, value)


def _manifest_record_map(identity):
    records = {}
    for reference in identity["payload"]["admission_receipts"]:
        receipt = _reference_identity(reference, "manifest receipt")
        record = _receipt_record(receipt)
        prior = records.setdefault(record["id"], record)
        _same(prior, record, "manifest record")
    return records


def _transitive_claim_dependencies(claim_identity):
    records = {}
    visiting = set()

    def visit(identity):
        if identity["id"] in visiting:
            raise RECORD_ENGINE.RecordGraphConflict(
                "claim dependency closure contains a cycle")
        prior = records.get(identity["id"])
        if prior is not None:
            _same(prior, identity, "claim dependency closure")
            return
        visiting.add(identity["id"])
        for _role, dependency in _record_dependencies(identity):
            visit(dependency)
        visiting.remove(identity["id"])
        records[identity["id"]] = identity

    for _role, dependency in CLAIMS.record_dependencies(claim_identity):
        visit(dependency)
    if claim_identity["id"] in records:
        raise RECORD_ENGINE.RecordGraphConflict(
            "claim dependency manifest contains its target")
    return records


def _exact_record_maps(left, right, label):
    if set(left) != set(right):
        raise ValueError(
            "%s differs (missing=%s, extra=%s)" % (
                label, sorted(set(left) - set(right)),
                sorted(set(right) - set(left))))
    for record_id in sorted(left):
        _same(left[record_id], right[record_id], label)


def _validate_any_receipt(document, execution, transaction):
    identity = _receipt_identity(document)
    if _memo_hit(
            transaction.validated_receipts, identity,
            "transaction admission receipt"):
        return identity
    body = identity["payload"]
    if body.get("schema") == RECEIPT_BODY_SCHEMA:
        result = _validate_claim_receipt(
            document, execution, transaction, identity_validated=True)
    elif body.get("schema") == ADMISSION_V1.RECEIPT_BODY_SCHEMA:
        if "assurance_bundle" not in body:
            raise ValueError("mixed receipt has no assurance")
        assurance = _reference_identity(
            body["assurance_bundle"], "mixed admission assurance")
        assurance_schema = assurance.get("payload", {}).get("schema")
        old_document = _document(
            ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA, "receipt_id", identity)
        if assurance_schema == ADMISSION_V2.ASSURANCE_BODY_SCHEMA:
            result = ADMISSION_V2._validate_admission_receipt(
                old_document, execution, transaction)
        elif assurance_schema == ADMISSION_V1.ASSURANCE_BODY_SCHEMA:
            result = ADMISSION_V1._validate_admission_receipt(
                old_document, execution, transaction)
        else:
            raise ValueError("mixed receipt has an unknown assurance version")
    else:
        raise ValueError("mixed receipt has an unknown body version")
    transaction.validated_receipts[identity["id"]] = identity
    return result


def _validate_admission_manifest(document, execution, transaction):
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("admission-v3 lacks an exact replay transaction")
    _bind_execution(transaction, execution)
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, MANIFEST_DOCUMENT_SCHEMA, "manifest_id", _MANIFEST_PROFILE)
    if _memo_hit(
            transaction.validated_manifests, identity,
            "transaction admission manifest"):
        ADMISSION_V1._validate_cached_e3_artifacts(
            execution, transaction)
        return identity
    references = identity["payload"]["admission_receipts"]
    expected_references = list(references)
    RECORD_ENGINE.canonical_sort(expected_references, streaming=True)
    if references != expected_references:
        raise ValueError("admission-v3 receipts are not canonical")

    # Reconstruct and compare the complete deterministic graph/accounting
    # body before any receipt performs scientific replay.  This is not a
    # substitute for the receipt replays below: it is a cheap, exact
    # fail-closed boundary that prevents an already malformed manifest from
    # spending time in E3 or claim validation before its own immutable bytes
    # are rejected.  Runtime validation performed by the reconstruction is
    # transaction-local and is reused by the later scientific checks.
    expected = _manifest_document(
        references, transaction.validated_runtime_contracts)
    _same(identity, expected["canonical_identity"], "admission-v3 manifest")

    for reference in references:
        receipt = _reference_identity(reference, "manifest receipt")
        receipt_schema = (
            RECEIPT_DOCUMENT_SCHEMA
            if receipt["payload"].get("schema") == RECEIPT_BODY_SCHEMA
            else ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA)
        receipt_document = _document(receipt_schema, "receipt_id", receipt)
        _validate_any_receipt(receipt_document, execution, transaction)
    transaction.validated_manifests[identity["id"]] = identity
    return identity


def _mint_admission_manifest(receipts, execution, transaction):
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("admission-v3 lacks an exact replay transaction")
    _bind_execution(transaction, execution)
    references = _canonical_receipt_references(receipts)
    for reference in references:
        receipt = reference["canonical_identity"]
        schema = (
            RECEIPT_DOCUMENT_SCHEMA
            if receipt["payload"].get("schema") == RECEIPT_BODY_SCHEMA
            else ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA)
        _validate_any_receipt(
            _document(schema, "receipt_id", receipt), execution, transaction)
    result = _manifest_document(
        references, transaction.validated_runtime_contracts)
    jsonschema.validate(result, _load_schema())
    return result


def mint_admission_manifest(receipts, *, execution):
    return _mint_admission_manifest(
        receipts, execution, _ReplayTransaction())


def validate_admission_manifest(document, *, execution):
    _validate_admission_manifest(document, execution, _ReplayTransaction())
    return document


def _prevalidate_claim_replay(
        claim_identity, dependency_manifest, transaction):
    """Close every deterministic claim/dependency join before replay."""
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("claim prevalidation lacks an exact outer transaction")
    CLAIMS.validate_claim_identity(
        claim_identity, validated=transaction.validated_claims,
        runtime_cache=transaction.validated_runtime_contracts)
    runtime = _record_runtime(claim_identity)
    CLAIMS._runtime_binding(
        runtime, transaction.validated_runtime_contracts)
    manifest = _manifest_identity(dependency_manifest)
    _same(
        runtime,
        _reference_identity(
            manifest["payload"]["runtime_contract"],
            "claim dependency manifest runtime"),
        "claim/dependency-manifest runtime")
    expected = _transitive_claim_dependencies(claim_identity)
    actual = _manifest_record_map(manifest)
    _exact_record_maps(
        expected, actual, "claim exact admitted dependency closure")
    return manifest, actual


def _claim_replay(claim_identity, dependency_manifest, execution, transaction):
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("claim replay lacks an exact outer transaction")
    manifest, actual = _prevalidate_claim_replay(
        claim_identity, dependency_manifest, transaction)
    manifest_document = _document(
        MANIFEST_DOCUMENT_SCHEMA, "manifest_id", manifest)
    _validate_admission_manifest(manifest_document, execution, transaction)
    return manifest, actual


def _support_item_index(claim_identity, manifest, records):
    assertion = claim_identity["payload"]["assertion"]
    rows = [
        {"schema": SUPPORT_ITEM_SCHEMA, "role": "target_claim",
         "value": _reference(claim_identity)},
        {"schema": SUPPORT_ITEM_SCHEMA, "role": "claim_key",
         "value": assertion["claim_key"]},
        {"schema": SUPPORT_ITEM_SCHEMA, "role": "asserted_value",
         "value": assertion["value"]},
        {"schema": SUPPORT_ITEM_SCHEMA, "role": "validity_proposition",
         "value": assertion["validity_proposition"]},
        {"schema": SUPPORT_ITEM_SCHEMA, "role": "primary_artifacts",
         "value": assertion["primary_artifacts"]},
        {"schema": SUPPORT_ITEM_SCHEMA, "role": "dependency_manifest",
         "value": _reference(manifest)},
        {"schema": SUPPORT_ITEM_SCHEMA, "role": "dependency_records",
         "value": [_reference(records[key]) for key in sorted(records)]},
    ]
    rows.sort(key=lambda row: row["role"])
    return rows


def _assurance_from_replay(claim_identity, manifest, records):
    assertion = claim_identity["payload"]["assertion"]
    index = _support_item_index(claim_identity, manifest, records)
    payload = {
        "schema": ASSURANCE_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": claim_identity["payload"]["runtime_contract"],
        "target_record_kind": "scientific_claim_record",
        "target_record": _reference(claim_identity),
        "claim_level": claim_identity["payload"]["claim_level"],
        "claim_key": assertion["claim_key"],
        "asserted_value": assertion["value"],
        "primary_artifacts": assertion["primary_artifacts"],
        "validity_proposition": assertion["validity_proposition"],
        "dependency_admission_manifest": _reference(manifest),
        "dependency_receipts": list(
            manifest["payload"]["admission_receipts"]),
        "support_dependencies": assertion["support_dependencies"],
        "required_claims": assertion["required_claims"],
        "support_item_index": index,
        "support_item_accounting_sha256":
            CI.iterative_canonical_sha256(index),
        "fresh_replay": {
            "profile": (
                "fresh-runtime-bound-claim-and-admitted-dependency-"
                "replay@candidate-v1"),
            "completed": True,
            "claim_projection_revalidated": True,
            "dependency_manifest_freshly_validated": True,
            "dependency_closure_exact": True,
            "typed_failure_policy": (
                "validator-rejection-only-other-failures-are-"
                "nonverdicts@v1"),
        },
        "complete_support_accounting": True,
        "released_authority": False,
        "product_authority": False,
    }
    identity = _mint(_ASSURANCE_PROFILE, payload)
    document = _document(
        ASSURANCE_DOCUMENT_SCHEMA, "assurance_bundle_id", identity)
    jsonschema.validate(document, _load_schema())
    return document


def _validate_assurance(
        document, claim_identity, execution, transaction):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, ASSURANCE_DOCUMENT_SCHEMA, "assurance_bundle_id",
        _ASSURANCE_PROFILE)
    target = _reference_identity(
        identity["payload"]["target_record"], "claim assurance target")
    _same(target, claim_identity, "claim assurance target")
    manifest = _reference_identity(
        identity["payload"]["dependency_admission_manifest"],
        "claim dependency manifest")
    # The v3 assurance is fully determined by the claim and exact dependency
    # graph.  Compare that complete body before any dependency receipt runs
    # scientific replay, then perform the still-mandatory replay once.
    manifest, records = _prevalidate_claim_replay(
        claim_identity, manifest, transaction)
    expected = _assurance_from_replay(claim_identity, manifest, records)
    _same(identity, expected["canonical_identity"], "claim assurance")
    manifest_document = _document(
        MANIFEST_DOCUMENT_SCHEMA, "manifest_id", manifest)
    _validate_admission_manifest(manifest_document, execution, transaction)
    return identity


def mint_claim_assurance(
        claim, dependency_manifest, *, execution):
    identity = CLAIMS.claim_identity(claim)
    transaction = _ReplayTransaction()
    manifest, records = _claim_replay(
        identity, dependency_manifest, execution, transaction)
    return _assurance_from_replay(identity, manifest, records)


def validate_claim_assurance(document, claim, *, execution):
    _validate_assurance(
        document, CLAIMS.claim_identity(claim), execution,
        _ReplayTransaction())
    return document


def _receipt_from_assurance(claim_identity, assurance_identity):
    assurance_body = assurance_identity.get("payload")
    if (
            not isinstance(assurance_body, dict) or
            "target_record" not in assurance_body):
        raise ValueError(
            "claim assurance lacks its deterministic target")
    claim_body, _assertion = _claim_dependency_fields(claim_identity)
    if "runtime_contract" not in claim_body:
        raise ValueError(
            "claim lacks deterministic receipt dependency fields")
    _same(
        _reference_identity(
            assurance_body["target_record"],
            "claim receipt assurance target"),
        claim_identity, "claim receipt assurance target")
    payload = {
        "schema": RECEIPT_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": claim_body["runtime_contract"],
        "record_kind": "scientific_claim_record",
        "record": _reference(claim_identity),
        "assurance_bundle": _reference(assurance_identity),
        "record_dependencies": _canonical_dependency_rows(claim_identity),
        "decision": "CANDIDATE_VALIDATED_NOT_RELEASED",
        "baseline_validity": "VALID",
        "baseline_lifecycle": "ACTIVE",
        "record_is_product_row": False,
        "released_authority": False,
        "product_authority": False,
    }
    identity = _mint(_RECEIPT_PROFILE, payload)
    document = _document(RECEIPT_DOCUMENT_SCHEMA, "receipt_id", identity)
    jsonschema.validate(document, _load_schema())
    return document


def _mint_assured_admission(
        claim, dependency_manifest, execution, transaction):
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("claim admission lacks an exact replay transaction")
    identity = CLAIMS.claim_identity(claim)
    manifest, records = _claim_replay(
        identity, dependency_manifest, execution, transaction)
    assurance = _assurance_from_replay(identity, manifest, records)
    receipt = _receipt_from_assurance(
        identity, assurance["canonical_identity"])
    return assurance, receipt


def mint_assured_admission(
        claim, dependency_manifest, *, execution):
    return _mint_assured_admission(
        claim, dependency_manifest, execution, _ReplayTransaction())


def _validate_claim_receipt(
        document, execution, transaction, *, identity_validated=False):
    jsonschema.validate(document, _load_schema())
    identity = (
        document["canonical_identity"] if identity_validated else
        _document_identity(
            document, RECEIPT_DOCUMENT_SCHEMA, "receipt_id",
            _RECEIPT_PROFILE))
    claim = CLAIMS.claim_identity(_reference_identity(
        identity["payload"]["record"], "claim receipt record"))
    assurance = _reference_identity(
        identity["payload"]["assurance_bundle"], "claim receipt assurance")
    # Reject a changed deterministic receipt before its assurance replays the
    # complete admitted dependency graph.
    expected = _receipt_from_assurance(claim, assurance)
    _same(identity, expected["canonical_identity"], "claim receipt")
    assurance_document = _document(
        ASSURANCE_DOCUMENT_SCHEMA, "assurance_bundle_id", assurance)
    _validate_assurance(
        assurance_document, claim, execution, transaction)
    return identity


def validate_admission_receipt(document, *, execution):
    _validate_claim_receipt(document, execution, _ReplayTransaction())
    return document
