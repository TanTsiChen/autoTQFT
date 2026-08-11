"""ADR 0038 successor assurance and generic record-admission candidate.

Assurance performs a fresh, runtime-bound E3 replay and then revalidates the
complete typed support record.  Receipts and manifests use the shared generic
record engine.  Typed operational failures propagate without being converted
to scientific rejection.  No object in this module has released admission,
state, writer, migration, or product authority.
"""

import copy
import hashlib
import json
import os
from collections.abc import Mapping
from dataclasses import dataclass
from functools import lru_cache

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import atlas_runtime_contract_v1 as RUNTIME
import atlas_support_record_v1 as SUPPORT
import atlas_validator_component_registry_v12 as COMPONENTS
import based_ring_canonical_evidence_package as PACKAGE
import based_ring_canonical_release_candidate as BASED_RING
import canonical_identity as CI
import identity_domain_registry_artifact_v10 as IDENTITIES
import kb_identity_v2 as K2


ASSURANCE_DOCUMENT_SCHEMA = (
    "scientific-successor-assurance-bundle@v1-candidate")
ASSURANCE_BODY_SCHEMA = "scientific-successor-assurance-bundle-body@v1"
RECEIPT_DOCUMENT_SCHEMA = (
    "scientific-record-admission-receipt@v1-candidate")
RECEIPT_BODY_SCHEMA = "scientific-record-admission-receipt-body@v1"
MANIFEST_DOCUMENT_SCHEMA = (
    "scientific-record-admission-manifest@v1-candidate")
MANIFEST_BODY_SCHEMA = "scientific-record-admission-manifest-body@v1"
SUPPORT_ITEM_SCHEMA = "scientific-successor-assurance-support-item@v1"
DEPENDENCY_EDGE_SCHEMA = "scientific-record-dependency-edge@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_successor_admission_v1_candidate.schema.json")

_ASSURANCE_PROFILE = {
    "object_kind": "scientific_successor_assurance_bundle",
    "identity_profile": "scientific-successor-assurance-bundle-body@v1",
    "equivalence_ruleset": (
        "exact-target-package-e3-proposition-component-support-"
        "accounting-body-equality@v1"),
}
_RECEIPT_PROFILE = {
    "object_kind": "scientific_record_admission_receipt",
    "identity_profile": "scientific-record-admission-receipt-body@v1",
    "equivalence_ruleset": (
        "exact-record-assurance-runtime-admission-body-equality@v1"),
}
_MANIFEST_PROFILE = {
    "object_kind": "scientific_record_admission_manifest",
    "identity_profile": "scientific-record-admission-manifest-body@v1",
    "equivalence_ruleset": (
        "exact-closed-record-receipt-dependency-manifest-body-equality@v1"),
}

_RECORD_KIND_BY_SCHEMA = {
    SUPPORT.RELATION_DOCUMENT_SCHEMA:
        "scientific_artifact_relation_record",
    SUPPORT.SUBJECT_DOCUMENT_SCHEMA:
        "scientific_subject_resolution_record",
}
_DOCUMENT_SCHEMA_BY_BODY = {
    SUPPORT.RELATION_BODY_SCHEMA: SUPPORT.RELATION_DOCUMENT_SCHEMA,
    SUPPORT.SUBJECT_BODY_SCHEMA: SUPPORT.SUBJECT_DOCUMENT_SCHEMA,
}


@dataclass(frozen=True)
class AdmissionExecutionContext:
    """Operational-only locations and exact checker executables."""

    package_roots: object
    julia_bin: str
    julia_project: str
    reference_checker: str

    def package_root(self, package_identity):
        if not isinstance(self.package_roots, Mapping):
            raise BASED_RING.ReleaseCandidateUnresolved(
                "admission has no closed package-root mapping")
        root = self.package_roots.get(package_identity["id"])
        if not isinstance(root, (str, os.PathLike)):
            raise BASED_RING.ReleaseCandidateUnresolved(
                "admission package is operationally unavailable")
        return os.fspath(root)

    def validate_tools(self):
        for value in (
                self.julia_bin, self.julia_project,
                self.reference_checker):
            if not isinstance(value, str) or not value:
                raise BASED_RING.ReleaseCandidateUnresolved(
                    "admission checker runtime is unavailable")
        return self


class _ReplayTransaction:
    """Private exact-replay reuse; never serializable or authoritative."""

    __slots__ = ("e3", "validated_runtime_contracts")

    def __init__(self):
        self.e3 = {}
        self.validated_runtime_contracts = {}


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _sha256(value):
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def _profile_entries():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return IDENTITIES.resolve_profiles(
        registry,
        (_ASSURANCE_PROFILE, _RECEIPT_PROFILE, _MANIFEST_PROFILE),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)


def _profile(profile):
    return _profile_entries()[profile["identity_profile"]]


def _mint(profile, payload):
    entry = _profile(profile)
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _validate_profile_identity(profile, identity):
    entry = _profile(profile)
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("successor admission identity profile changed")
    return identity


def _reference(identity):
    return RECORD_ENGINE.identity_reference(identity)


def _identity_from_reference(reference, label):
    K2.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    if reference["id"] != identity["id"]:
        raise ValueError(label + " address changed")
    return identity


def _same_identity(left, right, label):
    return RECORD_ENGINE.same_identity(left, right, label)


def _document(schema, address_field, identity):
    return {
        "schema": schema,
        address_field: identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(
        document, schema, address_field, profile):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", address_field, "canonical_identity"} or
            document.get("schema") != schema):
        raise ValueError("invalid successor admission document")
    identity = _validate_profile_identity(
        profile, document["canonical_identity"])
    if document[address_field] != identity["id"]:
        raise ValueError("successor admission address changed")
    return identity


def _support_document(identity):
    CI.validate_identity(identity)
    body = identity.get("payload")
    schema = (
        _DOCUMENT_SCHEMA_BY_BODY.get(body.get("schema"))
        if isinstance(body, dict) else None)
    if schema is None:
        raise ValueError("successor admission target is not a support record")
    return {
        "schema": schema,
        "support_record_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _support_identity(value):
    if isinstance(value, dict) and value.get("schema") in _RECORD_KIND_BY_SCHEMA:
        if set(value) != {
                "schema", "support_record_id", "canonical_identity"}:
            raise ValueError("invalid support-record document")
        identity = value["canonical_identity"]
        if value["support_record_id"] != identity.get("id"):
            raise ValueError("support-record address changed")
        return _support_document(identity)["canonical_identity"]
    return _support_document(value)["canonical_identity"]


def _record_kind(identity):
    document = _support_document(identity)
    return _RECORD_KIND_BY_SCHEMA[document["schema"]]


def _record_runtime(identity):
    body = identity.get("payload")
    if not isinstance(body, dict) or "runtime_contract" not in body:
        raise ValueError("support record has no runtime binding")
    return _identity_from_reference(
        body["runtime_contract"], "support runtime")


def _record_package(identity):
    return _identity_from_reference(
        identity["payload"]["evidence_package"], "support package")


def _record_e3(identity):
    values = identity["payload"]["evidence_replay_results"]
    if not isinstance(values, list) or len(values) != 1:
        raise ValueError("support record does not retain one complete E3 result")
    return _identity_from_reference(values[0], "support E3")


def _manifest_from_identity(identity):
    return {
        "schema": PACKAGE.MANIFEST_SCHEMA,
        "authority": PACKAGE.MANIFEST_AUTHORITY,
        "package_identity": _copy_exact(identity),
        "released_authority": False,
        "product_authority": False,
    }


def _runtime_components(runtime_identity, transaction):
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("runtime validation lacks an exact replay transaction")
    prior = transaction.validated_runtime_contracts.get(
        runtime_identity.get("id") if isinstance(runtime_identity, dict)
        else None)
    if prior is None:
        contract = RUNTIME.validate_runtime_contract_identity(
            runtime_identity)
        transaction.validated_runtime_contracts[runtime_identity["id"]] = {
            "identity": copy.deepcopy(runtime_identity),
            "document": contract,
        }
    else:
        _same_identity(
            prior["identity"], runtime_identity,
            "cached admission runtime contract")
        contract = prior["document"]
    result = {}
    for row in contract["required_component_scopes"]:
        key = (row["role"], row["scope"])
        if key in result:
            raise ValueError("runtime contract repeats a component scope")
        result[key] = row["component"]
    return contract, result


def _execution_reuse_key(execution):
    """Return one transaction-local, never-serialized execution binding."""
    execution.validate_tools()
    if not isinstance(execution.package_roots, Mapping):
        raise BASED_RING.ReleaseCandidateUnresolved(
            "admission has no closed package-root mapping")
    roots = []
    for package_id, root in execution.package_roots.items():
        if not isinstance(package_id, str) or not package_id:
            raise BASED_RING.ReleaseCandidateUnresolved(
                "admission package-root mapping has an invalid address")
        if not isinstance(root, (str, os.PathLike)):
            raise BASED_RING.ReleaseCandidateUnresolved(
                "admission package-root mapping has an invalid location")
        roots.append((package_id, os.path.abspath(os.fspath(root))))
    roots.sort()
    return (
        execution.julia_bin, execution.julia_project,
        execution.reference_checker, tuple(roots))


def _replay_key(
        runtime_identity, package_identity, expected_e3, component,
        execution):
    scientific_key = _sha256({
        "runtime_contract": _reference(runtime_identity),
        "evidence_package": _reference(package_identity),
        "expected_e3": _reference(expected_e3),
        "evidence_replayer_component": _reference(component),
        "route": BASED_RING.E3_ROUTE,
        "assurance_profile": BASED_RING.E3_PROFILE,
    })
    return scientific_key, _execution_reuse_key(execution)


def _validate_e3_artifact_stability(replay, execution):
    manifest = replay["manifest"]
    package_identity = manifest["package_identity"]
    package_root = execution.package_root(package_identity)
    try:
        PACKAGE.validate_package_members(manifest, package_root)
    except PACKAGE.PackageEvidenceRejected as exc:
        raise BASED_RING.ReleaseCandidateEvidenceRejected(
            "admission package changed after exact replay") from exc
    except PACKAGE.PackageLocatorUnresolved as exc:
        raise BASED_RING.ReleaseCandidateUnresolved(
            "admission package stability is unresolved") from exc


def _validate_cached_e3_artifacts(execution, transaction):
    """Recheck exact external bytes without rerunning category algebra."""
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("artifact stability lacks an exact replay transaction")
    for replay in transaction.e3.values():
        _validate_e3_artifact_stability(replay, execution)


def _fresh_e3(record_identity, execution, transaction):
    execution.validate_tools()
    runtime_identity = _record_runtime(record_identity)
    _contract, components = _runtime_components(runtime_identity, transaction)
    evidence_component = components[
        ("evidence_replayer", "based_ring_canonicalization_e3")]
    package_identity = _record_package(record_identity)
    expected_e3 = _record_e3(record_identity)
    manifest = _manifest_from_identity(package_identity)
    package_root = execution.package_root(package_identity)
    key = _replay_key(
        runtime_identity, package_identity, expected_e3, evidence_component,
        execution)
    cached = transaction.e3.get(key)
    if cached is not None:
        _validate_e3_artifact_stability(cached, execution)
        return cached

    registry, _raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    locator = COMPONENTS.resolve_component(
        "artifact_locator", scope="based_ring_canonical_evidence_package",
        registry=registry)
    parser = COMPONENTS.resolve_component(
        "artifact_parser", scope="based_ring_canonical_evidence_package",
        registry=registry)
    replayer = COMPONENTS.resolve_component(
        "evidence_replayer", scope="based_ring_canonicalization_e3",
        registry=registry)
    location = locator(manifest, package_root)
    parsed = parser(location, manifest, package_root)
    fresh_e3 = replayer(
        parsed, manifest, package_root,
        evidence_replayer_component_binding=evidence_component,
        julia_bin=execution.julia_bin,
        julia_project=execution.julia_project,
        reference_checker=execution.reference_checker)
    _same_identity(fresh_e3, expected_e3, "fresh admission E3")
    result = {
        "runtime_identity": runtime_identity,
        "components": components,
        "manifest": manifest,
        "parsed": parsed,
        "e3": fresh_e3,
        "evidence_component": evidence_component,
    }
    transaction.e3[key] = result
    return result


def _proposition_map(body):
    result = {}
    for row in body["propositions"]:
        role = row["role"]
        if role in result:
            raise ValueError("support record repeats a proposition role")
        result[role] = _identity_from_reference(
            row["proposition"], "support proposition")
    return result


def _subject_inputs(subject_identity, replay):
    body = subject_identity["payload"]
    artifacts = body["primary_artifacts"]
    if len(artifacts) != 1:
        raise ValueError("subject support does not have one complete logical N")
    logical = _identity_from_reference(
        artifacts[0]["artifact"], "subject logical N")
    propositions = _proposition_map(body)
    n_validity = propositions["n_based_ring_validity_v2"]
    canonical = propositions["based_ring_canonical_identity"]
    resolution = BASED_RING.resolve_based_ring_subject(
        n_validity, canonical, parsed=replay["parsed"],
        e3_result=replay["e3"], manifest=replay["manifest"],
        evidence_replayer_component_binding=replay["evidence_component"])
    return {
        "logical_identity": logical,
        "n_validity": n_validity,
        "canonical_proposition": canonical,
        "subject_resolution": resolution,
        "parsed": replay["parsed"],
        "e3_result": replay["e3"],
        "manifest": replay["manifest"],
    }


def _validate_target_support(record_identity, replay):
    document = _support_document(record_identity)
    if document["schema"] == SUPPORT.SUBJECT_DOCUMENT_SCHEMA:
        SUPPORT.validate_subject_resolution_record(
            document, **_subject_inputs(record_identity, replay))
        return
    body = record_identity["payload"]
    dependencies = body["support_dependencies"]
    if len(dependencies) != 1:
        raise ValueError("artifact relation lacks exact subject support")
    subject_identity = _identity_from_reference(
        dependencies[0], "artifact-relation subject support")
    subject_document = _support_document(subject_identity)
    inputs = _subject_inputs(subject_identity, replay)
    context = _identity_from_reference(
        body["artifact"], "artifact-relation context")
    SUPPORT.validate_artifact_relation_record(
        document, subject_record=subject_document,
        equivalence_context=context, **inputs)


def _perform_replay(record_identity, execution, transaction):
    replay = _fresh_e3(record_identity, execution, transaction)
    _validate_target_support(record_identity, replay)
    return replay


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
    add("evidence_package", body["evidence_package"])
    add("composite_e3_result", body["evidence_replay_results"][0])
    for index, row in enumerate(body["propositions"]):
        add("proposition_%02d_%s" % (index, row["role"]), row["proposition"])
    for index, row in enumerate(body["component_bindings"]):
        add(
            "component_%02d_%s_%s" %
            (index, row["role"], row["scope"]), row["component"])
    for index, reference in enumerate(body["support_dependencies"]):
        add("support_dependency_%02d" % index, reference)
    e3_body = replay["e3"]["payload"]
    add(
        "checker_python",
        e3_body["python_full_reconstruction_and_replay"])
    add(
        "checker_julia",
        e3_body["julia_full_reconstruction_and_replay"])
    for index, result in enumerate(e3_body["third_party_reference_replays"]):
        add("checker_reference_%02d" % index, result)
    rows.sort(key=CI.canonical_json)
    if len({row["role"] for row in rows}) != len(rows):
        raise ValueError("assurance support-item roles collide")
    return rows


def _assurance_from_replay(record_identity, replay):
    body = record_identity["payload"]
    e3_body = replay["e3"]["payload"]
    support_index = _support_item_index(record_identity, replay)
    payload = {
        "schema": ASSURANCE_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": _copy_exact(body["runtime_contract"]),
        "target_record_kind": _record_kind(record_identity),
        "target_record": _reference(record_identity),
        "asserted_outcome": body["outcome"],
        "evidence_package": _copy_exact(body["evidence_package"]),
        "composite_e3_result": _copy_exact(
            body["evidence_replay_results"][0]),
        "checker_results": {
            "python_full_reconstruction_and_replay": _copy_exact(
                e3_body["python_full_reconstruction_and_replay"]),
            "julia_full_reconstruction_and_replay": _copy_exact(
                e3_body["julia_full_reconstruction_and_replay"]),
            "third_party_reference_replays": _copy_exact(
                e3_body["third_party_reference_replays"]),
        },
        "propositions": [
            _copy_exact(row["proposition"])
            for row in body["propositions"]],
        "component_bindings": _copy_exact(body["component_bindings"]),
        "support_dependencies": _copy_exact(body["support_dependencies"]),
        "support_item_index": support_index,
        "support_item_accounting_sha256": _sha256(support_index),
        "fresh_replay": {
            "profile": (
                "fresh-runtime-bound-support-admission-replay@candidate-v1"),
            "completed": True,
            "composite_e3_identity_matches_target": True,
            "target_support_replayed": True,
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
        record_identity, execution, _ReplayTransaction())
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
        identity, expected["canonical_identity"], "successor assurance")
    return identity


def validate_assurance_bundle(document, record, *, execution):
    record_identity = _support_identity(record)
    _validate_assurance_bundle(
        document, record_identity, execution, _ReplayTransaction())
    return document


def _receipt_from_assurance(record_identity, assurance_identity):
    body = record_identity.get("payload")
    if (
            not isinstance(body, dict) or
            "runtime_contract" not in body or
            not isinstance(body.get("support_dependencies"), list)):
        raise ValueError(
            "admission receipt record lacks deterministic support fields")
    record_kind = _record_kind(record_identity)
    payload = {
        "schema": RECEIPT_BODY_SCHEMA,
        "activation": "release-candidate",
        "runtime_contract": _copy_exact(body["runtime_contract"]),
        "record_kind": record_kind,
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
    """Replay once and mint the matching assurance plus candidate receipt."""
    record_identity = _support_identity(record)
    replay = _perform_replay(
        record_identity, execution, _ReplayTransaction())
    assurance = _assurance_from_replay(record_identity, replay)
    receipt = _receipt_from_assurance(
        record_identity, assurance["canonical_identity"])
    return assurance, receipt


def mint_admission_receipt(record, assurance, *, execution):
    record_identity = _support_identity(record)
    assurance_identity = _validate_assurance_bundle(
        assurance, record_identity, execution, _ReplayTransaction())
    return _receipt_from_assurance(record_identity, assurance_identity)


def _receipt_record(identity):
    _validate_profile_identity(_RECEIPT_PROFILE, identity)
    body = identity["payload"]
    if not isinstance(body, dict) or "record" not in body:
        raise ValueError("admission receipt does not contain a record")
    return _identity_from_reference(body["record"], "admitted record")


def _validate_admission_receipt(
        document, execution, transaction):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, RECEIPT_DOCUMENT_SCHEMA, "receipt_id", _RECEIPT_PROFILE)
    record_identity = _receipt_record(identity)
    assurance_identity = _identity_from_reference(
        identity["payload"]["assurance_bundle"], "admission assurance")
    # The receipt body is a deterministic join of the record and assurance.
    # Reject a changed receipt before the assurance performs its expensive E3
    # replay; the replay remains mandatory immediately afterward.
    expected = _receipt_from_assurance(record_identity, assurance_identity)
    _same_identity(
        identity, expected["canonical_identity"], "record admission receipt")
    assurance_document = _document(
        ASSURANCE_DOCUMENT_SCHEMA, "assurance_bundle_id", assurance_identity)
    _validate_assurance_bundle(
        assurance_document, record_identity, execution, transaction)
    return identity


def validate_admission_receipt(document, *, execution):
    _validate_admission_receipt(
        document, execution, _ReplayTransaction())
    return document


def _record_dependencies(record_identity):
    body = record_identity.get("payload")
    if (
            not isinstance(body, dict) or
            not isinstance(body.get("support_dependencies"), list)):
        raise ValueError("support record has no dependency array")
    return [
        ("support_dependency", _identity_from_reference(
            reference, "support dependency"))
        for reference in body["support_dependencies"]
    ]


def _canonical_receipt_references(receipts):
    result = []
    for value in receipts:
        if (
                isinstance(value, dict) and
                value.get("schema") == RECEIPT_DOCUMENT_SCHEMA):
            identity = _document_identity(
                value, RECEIPT_DOCUMENT_SCHEMA, "receipt_id",
                _RECEIPT_PROFILE)
        else:
            identity = _validate_profile_identity(_RECEIPT_PROFILE, value)
        result.append(_reference(identity))
    result.sort(key=CI.canonical_json)
    if len({CI.canonical_json(row) for row in result}) != len(result):
        raise ValueError("admission manifest repeats a receipt")
    return result


def _manifest_from_receipts(receipt_references):
    graph = RECORD_ENGINE.build_admission_graph(
        receipt_references, _receipt_record, _record_dependencies,
        edge_schema=DEPENDENCY_EDGE_SCHEMA,
        dependency_field="dependency_record",
        dependent_field="dependent_record")
    runtime_identity = None
    counts = {}
    for record in graph["records"].values():
        current_runtime = _record_runtime(record)
        if runtime_identity is None:
            runtime_identity = current_runtime
        else:
            _same_identity(
                runtime_identity, current_runtime,
                "admission-manifest runtime")
        kind = _record_kind(record)
        counts[kind] = counts.get(kind, 0) + 1
    return graph, runtime_identity, [
        {"record_kind": kind, "count": counts[kind]}
        for kind in sorted(counts)]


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
        "record_kind_counts": counts,
        "dependency_edge_index": graph["dependency_edges"],
        "receipt_accounting_sha256": graph[
            "receipt_accounting_sha256"],
        "dependency_accounting_sha256": graph[
            "dependency_accounting_sha256"],
        "released_admission_established": False,
        "product_authority": False,
    }
    identity = _mint(_MANIFEST_PROFILE, payload)
    document = _document(MANIFEST_DOCUMENT_SCHEMA, "manifest_id", identity)
    jsonschema.validate(document, _load_schema())
    return document


def mint_admission_manifest(receipts, *, execution):
    references = _canonical_receipt_references(receipts)
    transaction = _ReplayTransaction()
    for reference in references:
        receipt = reference["canonical_identity"]
        document = _document(
            RECEIPT_DOCUMENT_SCHEMA, "receipt_id", receipt)
        _validate_admission_receipt(document, execution, transaction)
    return _manifest_document(references)


def _validate_admission_manifest(document, execution, transaction):
    """Validate one manifest inside an existing exact replay transaction.

    The private transaction may reuse only ``_fresh_e3`` entries whose key
    binds the identical runtime, package, expected E3, component, route, and
    assurance profile.  Cache hits still revalidate package-member bytes.
    """
    if not isinstance(transaction, _ReplayTransaction):
        raise ValueError("admission manifest lacks an exact replay transaction")
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, MANIFEST_DOCUMENT_SCHEMA, "manifest_id",
        _MANIFEST_PROFILE)
    body = identity["payload"]
    references = body["admission_receipts"]
    if references != sorted(references, key=CI.canonical_json):
        raise ValueError("admission receipts are not canonically ordered")
    for reference in references:
        receipt = _identity_from_reference(
            reference, "manifest admission receipt")
        receipt_document = _document(
            RECEIPT_DOCUMENT_SCHEMA, "receipt_id", receipt)
        _validate_admission_receipt(
            receipt_document, execution, transaction)
    expected = _manifest_document(references)
    _same_identity(
        identity, expected["canonical_identity"], "record admission manifest")
    return document


def validate_admission_manifest(document, *, execution):
    return _validate_admission_manifest(
        document, execution, _ReplayTransaction())
