"""Fresh assurance and mixed v1/v2 admission for F/R support records.

The v2 assurance freshly replays the admitted based-ring context and then the
record's direct context-bound F or R component.  Generic v1 receipt/manifest
identities are retained so one closed graph can contain the existing
based-ring subject/context support plus successor F/R support.  No object here
has released admission, state, writer, migration, or product authority.
"""

import copy
import json
import os
from functools import lru_cache

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import atlas_runtime_contract_v1 as RUNTIME
import atlas_successor_admission_v1 as ADMISSION_V1
import atlas_support_record_v1 as SUPPORT_V1
import atlas_support_record_v2 as SUPPORT_V2
import canonical_identity as CI
import identity_domain_registry_artifact_v11 as IDENTITIES
import kb_identity_v2 as K2


ASSURANCE_DOCUMENT_SCHEMA = (
    "scientific-successor-assurance-bundle@v2-candidate")
ASSURANCE_BODY_SCHEMA = "scientific-successor-assurance-bundle-body@v2"
RECEIPT_DOCUMENT_SCHEMA = ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA
RECEIPT_BODY_SCHEMA = ADMISSION_V1.RECEIPT_BODY_SCHEMA
MANIFEST_DOCUMENT_SCHEMA = ADMISSION_V1.MANIFEST_DOCUMENT_SCHEMA
MANIFEST_BODY_SCHEMA = ADMISSION_V1.MANIFEST_BODY_SCHEMA
SUPPORT_ITEM_SCHEMA = "scientific-successor-assurance-support-item@v2"
DEPENDENCY_EDGE_SCHEMA = ADMISSION_V1.DEPENDENCY_EDGE_SCHEMA

AdmissionExecutionContext = ADMISSION_V1.AdmissionExecutionContext

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_successor_admission_v2_candidate.schema.json")

_ASSURANCE_PROFILE = {
    "object_kind": "scientific_successor_assurance_bundle",
    "identity_profile": "scientific-successor-assurance-bundle-body@v2",
    "equivalence_ruleset": (
        "exact-target-direct-validation-dependency-support-accounting-"
        "body-equality@v2"),
}
_RECEIPT_PROFILE = ADMISSION_V1._RECEIPT_PROFILE
_MANIFEST_PROFILE = ADMISSION_V1._MANIFEST_PROFILE


def _copy_exact(value):
    # Keep the already validated exact value during construction.  ``_mint``
    # takes one isolated whole-payload snapshot, and deepcopy's memo preserves
    # repeated envelopes as a physical DAG without changing exact-JSON value
    # semantics.
    return value


def _sha256(value):
    return CI.iterative_canonical_sha256(value)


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
    snapshot = copy.deepcopy(payload)
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], snapshot)


def _validate_profile_identity(profile, identity):
    entry = _profile(profile)
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("successor admission-v2 identity profile changed")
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


def _same_identity(left, right, label):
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
            set(document) != {
                "schema", address_field, "canonical_identity"} or
            document.get("schema") != schema):
        raise ValueError("invalid successor admission-v2 document")
    identity = _validate_profile_identity(
        profile, document["canonical_identity"])
    if document[address_field] != identity["id"]:
        raise ValueError("successor admission-v2 address changed")
    return identity


def _support_identity(value):
    if isinstance(value, dict) and value.get("schema") == SUPPORT_V2.DOCUMENT_SCHEMA:
        identity = value.get("canonical_identity")
        if (
                not isinstance(identity, dict) or
                value.get("support_record_id") != identity.get("id")):
            raise ValueError("support-v2 record address changed")
    else:
        identity = value
    SUPPORT_V2._validate_profile_identity(identity)
    if identity["payload"].get("schema") != SUPPORT_V2.BODY_SCHEMA:
        raise ValueError("admission-v2 target is not a support-v2 record")
    return identity


def _support_document(identity):
    identity = _support_identity(identity)
    return {
        "schema": SUPPORT_V2.DOCUMENT_SCHEMA,
        "support_record_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _v1_support_document(identity, schema):
    RECORD_ENGINE.validate_identity_streaming(identity)
    return {
        "schema": schema,
        "support_record_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _record_runtime(identity):
    body = identity.get("payload")
    if not isinstance(body, dict) or "runtime_contract" not in body:
        raise ValueError("support-v2 record has no runtime binding")
    return _reference_identity(
        body["runtime_contract"], "support-v2 runtime")


def _record_dependencies(identity):
    body = identity.get("payload")
    if (
            not isinstance(body, dict) or
            not isinstance(body.get("support_dependencies"), list)):
        raise ValueError("support-v2 record has no dependency array")
    return [
        ("support_dependency", _reference_identity(
            reference, "support dependency"))
        for reference in body["support_dependencies"]
    ]


def _record_kind(identity):
    body_schema = identity.get("payload", {}).get("schema")
    if body_schema in (
            SUPPORT_V1.SUBJECT_BODY_SCHEMA, SUPPORT_V2.BODY_SCHEMA):
        return "scientific_subject_resolution_record"
    if body_schema == SUPPORT_V1.RELATION_BODY_SCHEMA:
        return "scientific_artifact_relation_record"
    raise ValueError("admission graph contains an unknown record family")


def _context_inputs(record_identity):
    body = record_identity["payload"]
    result = _reference_identity(
        body["direct_validation_result"], "direct validation result")
    result_body = result["payload"]
    subject_identity = _reference_identity(
        result_body["based_ring_subject_support"],
        "result based-ring subject support")
    relation_identity = _reference_identity(
        result_body["equivalence_context_relation"],
        "result context relation support")
    based_ring_logical = _reference_identity(
        relation_identity["payload"]["primary_artifact"],
        "result based-ring logical presentation")
    equivalence_context = _reference_identity(
        result_body["equivalence_context"], "result equivalence context")
    context_receipt = _reference_identity(
        result_body["context_relation_admission_receipt"],
        "result context admission receipt")
    context_manifest = _reference_identity(
        result_body["context_admission_manifest"],
        "result context admission manifest")
    proposition = _reference_identity(
        body["validity_proposition"]["proposition"],
        "support-v2 proposition")
    logical = _reference_identity(
        body["primary_artifact"]["artifact"],
        "support-v2 primary artifact")
    component = _reference_identity(
        body["component_binding"]["component"],
        "support-v2 component")
    _same_identity(
        _reference_identity(result_body["validity_proposition"],
                            "result proposition"),
        proposition, "support-v2 result proposition")
    _same_identity(
        _reference_identity(result_body["logical_presentation"],
                            "result logical presentation"),
        logical, "support-v2 result primary artifact")
    _same_identity(
        _reference_identity(result_body["component_binding"],
                            "result component"),
        component, "support-v2 result component")
    return {
        "result": result,
        "subject_identity": subject_identity,
        "relation_identity": relation_identity,
        "equivalence_context": equivalence_context,
        "context_receipt": context_receipt,
        "context_manifest": context_manifest,
        "proposition": proposition,
        "logical": logical,
        "based_ring_logical": based_ring_logical,
        "component": component,
    }


def _dependency_map(record_identity):
    result = {}
    for _role, identity in _record_dependencies(record_identity):
        key = identity["payload"].get("schema")
        if key in result:
            raise ValueError("support-v2 repeats one dependency family")
        result[key] = identity
    if len(result) != 2:
        raise ValueError("support-v2 lacks its exact two direct dependencies")
    return result


def _perform_replay(record_identity, execution, transaction):
    execution.validate_tools()
    runtime_identity = _record_runtime(record_identity)
    RUNTIME.validate_runtime_contract_identity(runtime_identity)
    values = _context_inputs(record_identity)
    dependencies = _dependency_map(record_identity)
    relation_identity = dependencies.get(SUPPORT_V1.RELATION_BODY_SCHEMA)
    if relation_identity is None:
        raise ValueError("support-v2 omits its context relation dependency")
    _same_identity(
        relation_identity, values["relation_identity"],
        "support-v2 context relation dependency")
    _same_identity(
        _record_runtime(relation_identity), runtime_identity,
        "support-v2 relation runtime")

    subject_document = _v1_support_document(
        values["subject_identity"], SUPPORT_V1.SUBJECT_DOCUMENT_SCHEMA)
    relation_document = _v1_support_document(
        relation_identity, SUPPORT_V1.RELATION_DOCUMENT_SCHEMA)
    receipt_document = _document(
        RECEIPT_DOCUMENT_SCHEMA, "receipt_id", values["context_receipt"])
    manifest_document = _document(
        MANIFEST_DOCUMENT_SCHEMA, "manifest_id", values["context_manifest"])
    # This is the outer fresh validation omitted deliberately by the pure
    # mathematical component.  Operational failures remain typed non-verdicts.
    ADMISSION_V1._validate_admission_manifest(
        manifest_document, execution, transaction)

    level = record_identity["payload"]["resolution_level"]
    common = {
        "proposition_identity": values["proposition"],
        "resolution_result": values["result"],
        "subject_record": subject_document,
        "context_relation_record": relation_document,
        "equivalence_context": values["equivalence_context"],
        "context_relation_admission_receipt": receipt_document,
        "context_admission_manifest": manifest_document,
        "logical_identity": values["based_ring_logical"],
        "julia_bin": execution.julia_bin,
        "julia_project": execution.julia_project,
    }
    document = _support_document(record_identity)
    if level == "F":
        subject_dependency = dependencies.get(SUPPORT_V1.SUBJECT_BODY_SCHEMA)
        if subject_dependency is None:
            raise ValueError("F support omits its based-ring subject dependency")
        _same_identity(
            subject_dependency, values["subject_identity"],
            "F based-ring subject dependency")
        SUPPORT_V2.validate_f_subject_resolution_record(
            document, **common)
    elif level == "R":
        fusion_identity = dependencies.get(SUPPORT_V2.BODY_SCHEMA)
        if fusion_identity is None:
            raise ValueError("R support omits its F support dependency")
        fusion_document = _support_document(fusion_identity)
        SUPPORT_V2.validate_r_subject_resolution_record(
            document, fusion_subject_record=fusion_document, **common)
    else:
        raise ValueError("support-v2 has an unsupported resolution level")
    return {
        **values,
        "runtime_identity": runtime_identity,
        "context_receipt_document": receipt_document,
        "context_manifest_document": manifest_document,
    }


def _support_item_index(record_identity, replay):
    body = record_identity["payload"]
    rows = []

    def add(role, value):
        rows.append({
            "schema": SUPPORT_ITEM_SCHEMA,
            "role": role,
            "value": _copy_exact(value),
        })

    add("runtime_contract", body["runtime_contract"])
    add("target_record", _reference(record_identity))
    add("primary_artifact", body["primary_artifact"])
    add("validity_proposition", body["validity_proposition"])
    add("direct_validation_result", body["direct_validation_result"])
    add("component_binding", body["component_binding"])
    add(
        "context_relation_admission_receipt",
        _reference(replay["context_receipt"]))
    add(
        "context_admission_manifest",
        _reference(replay["context_manifest"]))
    for index, dependency in enumerate(body["support_dependencies"]):
        add("support_dependency_%02d" % index, dependency)
    rows.sort(key=lambda row: row["role"])
    if len({row["role"] for row in rows}) != len(rows):
        raise ValueError("assurance-v2 support-item roles collide")
    return rows


def _assurance_from_replay(record_identity, replay):
    body = record_identity["payload"]
    support_index = _support_item_index(record_identity, replay)
    payload = {
        "schema": ASSURANCE_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": _copy_exact(body["runtime_contract"]),
        "target_record_kind": "scientific_subject_resolution_record",
        "target_record": _reference(record_identity),
        "resolution_level": body["resolution_level"],
        "asserted_outcome": body["outcome"],
        "primary_artifact": _copy_exact(body["primary_artifact"]),
        "validity_proposition": _copy_exact(body["validity_proposition"]),
        "direct_validation_result": _copy_exact(
            body["direct_validation_result"]),
        "component_binding": _copy_exact(body["component_binding"]),
        "context_relation_admission_receipt": _reference(
            replay["context_receipt"]),
        "context_admission_manifest": _reference(
            replay["context_manifest"]),
        "support_dependencies": _copy_exact(body["support_dependencies"]),
        "support_item_index": support_index,
        "support_item_accounting_sha256": _sha256(support_index),
        "fresh_replay": {
            "profile": (
                "fresh-runtime-bound-direct-support-replay@candidate-v2"),
            "completed": True,
            "context_admission_freshly_replayed": True,
            "direct_validation_result_identity_matches_target": True,
            "target_support_replayed": True,
            "dependency_admission_closed_by_manifest": True,
            "typed_failure_policy": (
                "validator-rejection-only-other-failures-are-nonverdicts@v1"),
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


def mint_assurance_bundle(record, *, execution):
    record_identity = _support_identity(record)
    replay = _perform_replay(
        record_identity, execution, ADMISSION_V1._ReplayTransaction())
    return _assurance_from_replay(record_identity, replay)


def _validate_assurance_bundle(
        document, record_identity, execution, transaction):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, ASSURANCE_DOCUMENT_SCHEMA, "assurance_bundle_id",
        _ASSURANCE_PROFILE)
    replay = _perform_replay(record_identity, execution, transaction)
    expected = _assurance_from_replay(record_identity, replay)
    _same_identity(
        identity, expected["canonical_identity"], "successor assurance-v2")
    return identity


def validate_assurance_bundle(document, record, *, execution):
    _validate_assurance_bundle(
        document, _support_identity(record), execution,
        ADMISSION_V1._ReplayTransaction())
    return document


def _receipt_from_assurance(record_identity, assurance_identity):
    assurance_body = assurance_identity.get("payload")
    if (
            not isinstance(assurance_body, dict) or
            "target_record" not in assurance_body):
        raise ValueError(
            "admission-v2 assurance lacks its deterministic target")
    assurance_record = _reference_identity(
        assurance_body["target_record"],
        "receipt assurance target")
    _same_identity(
        assurance_record, record_identity, "receipt assurance target")
    # Reuse the record already retained by the assurance.  The expanded
    # logical receipt is byte-identical; only the in-memory representation is
    # shared before the one whole-payload snapshot.
    record_identity = assurance_record
    body = record_identity.get("payload")
    if (
            not isinstance(body, dict) or
            "runtime_contract" not in body or
            not isinstance(body.get("support_dependencies"), list)):
        raise ValueError(
            "admission-v2 record lacks deterministic support fields")
    payload = {
        "schema": RECEIPT_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": _copy_exact(body["runtime_contract"]),
        "record_kind": "scientific_subject_resolution_record",
        "record": _reference(record_identity),
        "assurance_bundle": _reference(assurance_identity),
        "support_dependencies": _copy_exact(body["support_dependencies"]),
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


def mint_assured_admission(record, *, execution):
    record_identity = _support_identity(record)
    replay = _perform_replay(
        record_identity, execution, ADMISSION_V1._ReplayTransaction())
    assurance = _assurance_from_replay(record_identity, replay)
    receipt = _receipt_from_assurance(
        record_identity, assurance["canonical_identity"])
    return assurance, receipt


def _receipt_record(identity):
    _validate_profile_identity(_RECEIPT_PROFILE, identity)
    body = identity.get("payload")
    if not isinstance(body, dict) or "record" not in body:
        raise ValueError("admission-v2 receipt does not contain a record")
    return _reference_identity(body["record"], "receipt record")


def _validate_admission_receipt(document, execution, transaction):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, RECEIPT_DOCUMENT_SCHEMA, "receipt_id", _RECEIPT_PROFILE)
    record_identity = _support_identity(_receipt_record(identity))
    assurance_identity = _reference_identity(
        identity["payload"]["assurance_bundle"], "receipt assurance-v2")
    # Compare the complete deterministic receipt join before replaying the
    # assurance's E3/category-support path.  This changes only rejection
    # order, never which scientific checks are required for acceptance.
    expected = _receipt_from_assurance(record_identity, assurance_identity)
    _same_identity(
        identity, expected["canonical_identity"], "admission receipt-v2")
    assurance_document = _document(
        ASSURANCE_DOCUMENT_SCHEMA, "assurance_bundle_id",
        assurance_identity)
    _validate_assurance_bundle(
        assurance_document, record_identity, execution, transaction)
    return identity


def validate_admission_receipt(document, *, execution):
    _validate_admission_receipt(
        document, execution, ADMISSION_V1._ReplayTransaction())
    return document


def _canonical_receipt_references(receipts):
    result = []
    for value in receipts:
        if (
                isinstance(value, dict) and
                value.get("schema") == RECEIPT_DOCUMENT_SCHEMA):
            identity = value.get("canonical_identity")
            if (
                    not isinstance(identity, dict) or
                    value.get("receipt_id") != identity.get("id")):
                raise ValueError("manifest receipt address changed")
            _validate_profile_identity(_RECEIPT_PROFILE, identity)
        else:
            identity = _validate_profile_identity(_RECEIPT_PROFILE, value)
        result.append(_reference(identity))
    RECORD_ENGINE.canonical_sort(result, streaming=True)
    if len({row["id"] for row in result}) != len(result):
        raise ValueError("admission-v2 manifest repeats a receipt")
    return result


def _manifest_from_receipts(receipt_references):
    graph = RECORD_ENGINE.build_admission_graph(
        receipt_references, _receipt_record, _record_dependencies,
        edge_schema=DEPENDENCY_EDGE_SCHEMA,
        dependency_field="dependency_record",
        dependent_field="dependent_record", streaming=True)
    records = graph["records"]
    runtime_identity = None
    counts = {}
    for record in records.values():
        candidate = _record_runtime(record)
        if runtime_identity is None:
            runtime_identity = candidate
        else:
            _same_identity(
                candidate, runtime_identity, "admission-manifest runtime")
        kind = _record_kind(record)
        counts[kind] = counts.get(kind, 0) + 1
    if runtime_identity is None:
        raise ValueError("admission-v2 manifest has no records")
    return graph, runtime_identity, counts


def _manifest_document(receipt_references):
    graph, runtime_identity, counts = _manifest_from_receipts(
        receipt_references)
    payload = {
        "schema": MANIFEST_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": _reference(runtime_identity),
        "lineage_status": (
            "single-revision-candidate-state-lineage-deferred"),
        "extends": [],
        "admission_receipts": _copy_exact(receipt_references),
        "record_count": len(graph["records"]),
        "record_kind_counts": [
            {"record_kind": kind, "count": counts[kind]}
            for kind in sorted(counts)],
        "dependency_edge_index": _copy_exact(graph["dependency_edges"]),
        "receipt_accounting_sha256": graph[
            "receipt_accounting_sha256"],
        "dependency_accounting_sha256": graph[
            "dependency_accounting_sha256"],
        "released_admission_established": False,
        "product_authority": False,
    }
    identity = _mint(_MANIFEST_PROFILE, payload)
    return _document(MANIFEST_DOCUMENT_SCHEMA, "manifest_id", identity)


def _validate_any_receipt(document, execution, v1_transaction):
    identity = _validate_profile_identity(
        _RECEIPT_PROFILE, document["canonical_identity"])
    body = identity.get("payload")
    if not isinstance(body, dict) or "assurance_bundle" not in body:
        raise ValueError("mixed manifest receipt has no assurance")
    assurance = _reference_identity(
        body["assurance_bundle"], "mixed assurance")
    schema = assurance.get("payload", {}).get("schema")
    if schema == ASSURANCE_BODY_SCHEMA:
        return _validate_admission_receipt(
            document, execution, v1_transaction)
    if schema == ADMISSION_V1.ASSURANCE_BODY_SCHEMA:
        return ADMISSION_V1._validate_admission_receipt(
            document, execution, v1_transaction)
    raise ValueError("mixed manifest receipt has an unknown assurance version")


def mint_admission_manifest(receipts, *, execution):
    references = _canonical_receipt_references(receipts)
    transaction = ADMISSION_V1._ReplayTransaction()
    for reference in references:
        receipt = reference["canonical_identity"]
        document = _document(
            RECEIPT_DOCUMENT_SCHEMA, "receipt_id", receipt)
        _validate_any_receipt(document, execution, transaction)
    result = _manifest_document(references)
    jsonschema.validate(result, _load_schema())
    return result


def validate_admission_manifest(document, *, execution):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, MANIFEST_DOCUMENT_SCHEMA, "manifest_id",
        _MANIFEST_PROFILE)
    references = identity["payload"]["admission_receipts"]
    expected_references = list(references)
    RECORD_ENGINE.canonical_sort(expected_references, streaming=True)
    if references != expected_references:
        raise ValueError("mixed admission receipts are not canonical")
    transaction = ADMISSION_V1._ReplayTransaction()
    for reference in references:
        receipt = _reference_identity(reference, "manifest receipt")
        receipt_document = _document(
            RECEIPT_DOCUMENT_SCHEMA, "receipt_id", receipt)
        _validate_any_receipt(
            receipt_document, execution, transaction)
    expected = _manifest_document(references)
    _same_identity(
        identity, expected["canonical_identity"],
        "mixed record admission manifest")
    return document
