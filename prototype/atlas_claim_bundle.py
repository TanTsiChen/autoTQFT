"""Collision-safe canonical DAG packing for proposal-only Atlas records.

Logical scientific identities continue to contain complete canonical
envelopes.  This module changes only physical serialization: every reachable
envelope is stored once, bundle-local ordinals replace repeated embedded
copies, and unpacking reconstructs and revalidates the original bytes.  Hashes
are lookup aids only; complete canonical bytes decide interning and equality.
The bundle is only a physical codec for registered Atlas claim, assessment,
attempt, support, assurance, receipt, and admission-manifest envelopes.  Every
other referenced identity is still retained as a reachable node.  This codec
does not run typed scientific validators, prove that a producer supplied every
expected run output, replay a proposition, admit a claim, or write the
product.  Those obligations belong to the future manifest-bound guarded
writer.
"""

import copy
import hashlib
import json
import os

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI
import identity_domain_registry_artifact_v12 as IDENTITY
import kb_identity_v2 as K2


BUNDLE_SCHEMA = "atlas-claim-bundle@v1"
BUNDLE_BODY_SCHEMA = "canonical-envelope-dag-pack-body@v1"
WIRE_REFERENCE_TYPE = "identity_reference"
WIRE_NODE_TYPE = "identity_node"
WIRE_NULL_TYPE = "null"
WIRE_BOOLEAN_TYPE = "boolean"
WIRE_INTEGER_TYPE = "integer"
WIRE_STRING_TYPE = "string"
WIRE_ARRAY_TYPE = "array"
WIRE_OBJECT_TYPE = "object"
BUNDLE_PROFILE = {
    "object_kind": "atlas_claim_bundle",
    "identity_profile": BUNDLE_BODY_SCHEMA,
    "equivalence_ruleset": "exact-canonical-envelope-dag-pack-equality@v1",
}

_ITEM_PROFILES = {
    "scientific-assessment-record@v1": (
        "assessment_id", {
            "object_kind": "scientific_assessment_record",
            "identity_profile": "scientific-assessment-record-body@v1",
            "equivalence_ruleset": "exact-assessment-record-body-equality@v1",
        }),
    "scientific-assessment-record@v2": (
        "assessment_id", {
            "object_kind": "scientific_assessment_record",
            "identity_profile": "scientific-assessment-record-body@v2",
            "equivalence_ruleset": "exact-assessment-record-body-equality@v2",
        }),
    "scientific-attempt-record@v1": (
        "attempt_id", {
            "object_kind": "scientific_attempt_record",
            "identity_profile": "scientific-attempt-record-body@v1",
            "equivalence_ruleset": "exact-attempt-record-body-equality@v1",
        }),
    "scientific-attempt-record@v2": (
        "attempt_id", {
            "object_kind": "scientific_attempt_record",
            "identity_profile": "scientific-attempt-record-body@v2",
            "equivalence_ruleset": "exact-attempt-record-body-equality@v2",
        }),
    "scientific-claim-record@v1": (
        "claim_id", {
            "object_kind": "scientific_claim_record",
            "identity_profile": "scientific-claim-record-body@v1",
            "equivalence_ruleset": "exact-claim-record-body-equality@v1",
        }),
    "scientific-claim-record@v2": (
        "claim_id", {
            "object_kind": "scientific_claim_record",
            "identity_profile": "scientific-claim-record-body@v2",
            "equivalence_ruleset": "exact-claim-record-body-equality@v2",
        }),
    "scientific-subject-resolution-record@v1-candidate": (
        "support_record_id", {
            "object_kind": "scientific_subject_resolution_record",
            "identity_profile": "scientific-subject-resolution-record-body@v1",
            "equivalence_ruleset": (
                "exact-subject-artifact-proposition-evidence-component-"
                "support-body-equality@v1"),
        }),
    "scientific-artifact-relation-record@v1-candidate": (
        "support_record_id", {
            "object_kind": "scientific_artifact_relation_record",
            "identity_profile": "scientific-artifact-relation-record-body@v1",
            "equivalence_ruleset": (
                "exact-artifact-subject-endpoint-scope-support-body-"
                "equality@v1"),
        }),
    "scientific-subject-resolution-record@v2-candidate": (
        "support_record_id", {
            "object_kind": "scientific_subject_resolution_record",
            "identity_profile": "scientific-subject-resolution-record-body@v2",
            "equivalence_ruleset": (
                "exact-subject-parent-artifact-proposition-direct-result-"
                "dependency-body-equality@v2"),
        }),
    "scientific-successor-assurance-bundle@v1-candidate": (
        "assurance_bundle_id", {
            "object_kind": "scientific_successor_assurance_bundle",
            "identity_profile": "scientific-successor-assurance-bundle-body@v1",
            "equivalence_ruleset": (
                "exact-target-package-e3-proposition-component-support-"
                "accounting-body-equality@v1"),
        }),
    "scientific-successor-assurance-bundle@v2-candidate": (
        "assurance_bundle_id", {
            "object_kind": "scientific_successor_assurance_bundle",
            "identity_profile": "scientific-successor-assurance-bundle-body@v2",
            "equivalence_ruleset": (
                "exact-target-direct-validation-dependency-support-"
                "accounting-body-equality@v2"),
        }),
    "scientific-record-admission-receipt@v1-candidate": (
        "receipt_id", {
            "object_kind": "scientific_record_admission_receipt",
            "identity_profile": "scientific-record-admission-receipt-body@v1",
            "equivalence_ruleset": (
                "exact-record-assurance-runtime-admission-body-equality@v1"),
        }),
    "scientific-record-admission-manifest@v1-candidate": (
        "manifest_id", {
            "object_kind": "scientific_record_admission_manifest",
            "identity_profile": "scientific-record-admission-manifest-body@v1",
            "equivalence_ruleset": (
                "exact-closed-record-receipt-dependency-manifest-body-"
                "equality@v1"),
        }),
    "scientific-successor-claim-record@v1-candidate": (
        "claim_id", {
            "object_kind": "scientific_claim_record",
            "identity_profile": "scientific-successor-claim-record-body@v1",
            "equivalence_ruleset": (
                "exact-key-value-artifact-proposition-support-dependency-"
                "body-equality@v1"),
        }),
    "scientific-successor-claim-assurance-bundle@v1-candidate": (
        "assurance_bundle_id", {
            "object_kind": "scientific_successor_claim_assurance_bundle",
            "identity_profile": "scientific-successor-claim-assurance-body@v1",
            "equivalence_ruleset": (
                "exact-claim-target-admitted-dependency-replay-accounting-"
                "body-equality@v1"),
        }),
    "scientific-successor-record-admission-receipt@v2-candidate": (
        "receipt_id", {
            "object_kind": "scientific_successor_record_admission_receipt",
            "identity_profile": (
                "scientific-successor-record-admission-receipt-body@v2"),
            "equivalence_ruleset": (
                "exact-record-assurance-typed-dependency-receipt-body-"
                "equality@v2"),
        }),
    "scientific-successor-record-admission-manifest@v2-candidate": (
        "manifest_id", {
            "object_kind": "scientific_successor_record_admission_manifest",
            "identity_profile": (
                "scientific-successor-record-admission-manifest-body@v2"),
            "equivalence_ruleset": (
                "exact-mixed-version-record-receipt-typed-dependency-manifest-"
                "body-equality@v2"),
        }),
}

_WIRE_PROFILE = {
    "digest_role": "lookup_bucket_only_full_bytes_decide_equality",
    "exact_json_encoding": "fully_tagged_exact_json_ast@v1",
    "interning_key": "complete_canonical_identity_envelope_bytes",
    "logical_semantics": "expanded_complete_envelope_bytes",
    "node_order": "identity_id_after_full_envelope_collision_check@v1",
    "ordinal_semantics": "bundle_local_non_scientific_locator",
    "reconstruction": "expand_remint_and_complete_byte_compare",
}

_IDENTITY_REGISTRY_SHA256 = IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256
_IDENTITY_REGISTRY, _IDENTITY_RAW = IDENTITY.load_registry(
    expected_semantic_sha256=_IDENTITY_REGISTRY_SHA256)
_RESOLVED_PROFILES = IDENTITY.resolve_profiles(
    _IDENTITY_REGISTRY,
    (BUNDLE_PROFILE,) + tuple(
        profile for _address, profile in _ITEM_PROFILES.values()),
    expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)
_ITEM_PROFILE_ENTRIES = {
    document_schema: _RESOLVED_PROFILES[profile["identity_profile"]]
    for document_schema, (_address_field, profile) in _ITEM_PROFILES.items()
}
_SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "schemas",
    "atlas_claim_bundle_v1_proposal.schema.json")


def _load_schema():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _mint_registered_identity(profile, payload):
    entry = _RESOLVED_PROFILES[profile["identity_profile"]]
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], payload)


def _validate_registered_identity(profile, identity):
    entry = _RESOLVED_PROFILES[profile["identity_profile"]]
    RECORD_ENGINE.validate_identity_streaming(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("claim-bundle registered identity profile changed")
    return identity


def _validate_item_identity(
        document_schema, identity, *, identity_prevalidated=False):
    entry = _ITEM_PROFILE_ENTRIES[document_schema]
    if identity_prevalidated:
        if (
                identity.get("domain") != entry["domain"] or
                identity.get("namespace") != entry["namespace"]):
            raise ValueError("claim-bundle item identity profile changed")
    else:
        RECORD_ENGINE.validate_identity_streaming(
            identity, expected_domain=entry["domain"],
            expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("claim-bundle item identity profile changed")
    return identity


class _EnvelopeInterner:
    def __init__(self, bucket_function=None, address_function=None):
        self.bucket_function = bucket_function or (
            lambda compact: hashlib.sha256(compact).hexdigest())
        self.address_function = address_function or (lambda identity: identity["id"])
        self.by_address = {}
        self.buckets = {}
        # These caches are confined to one synchronous pack operation and
        # retain the object itself, not only ``id(value)``, so Python address
        # reuse cannot create a false hit.  Every distinct envelope is still
        # fully validated, and equal logical addresses still undergo a full
        # canonical-stream collision comparison.
        self._validated_identities = {}
        self._classifications = {}

    def validate_identity(self, identity):
        address = id(identity)
        prior = self._validated_identities.get(address)
        if prior is identity:
            return identity
        RECORD_ENGINE.validate_identity_streaming(identity)
        self._validated_identities[address] = identity
        return identity

    def classify(self, value):
        if not isinstance(value, dict):
            return "literal"
        address = id(value)
        prior = self._classifications.get(address)
        if prior is not None and prior[0] is value:
            return prior[1]
        kind = "literal"
        if value.get("schema") == K2.IDENTITY_REFERENCE_SCHEMA:
            try:
                if set(value) != {"schema", "id", "canonical_identity"}:
                    raise ValueError("invalid canonical identity reference")
                identity = self.validate_identity(value["canonical_identity"])
                if value["id"] != identity["id"]:
                    raise ValueError(
                        "identity reference address/envelope mismatch")
            except ValueError:
                pass
            else:
                kind = "identity_reference"
        elif value.get("schema") == CI.SCHEMA:
            try:
                self.validate_identity(value)
            except ValueError:
                pass
            else:
                kind = "identity"
        self._classifications[address] = (value, kind)
        return kind

    def add(self, identity):
        pending_identities = [identity]
        scanned_containers = set()
        while pending_identities:
            current = pending_identities.pop()
            self.validate_identity(current)
            address = self.address_function(current)
            prior = self.by_address.get(address)
            if prior is not None:
                if (
                        prior["id"] != current["id"] or
                        RECORD_ENGINE.iterative_canonical_compare(
                            CI.canonical_envelope(
                                prior["domain"], prior["namespace"],
                                prior["payload"]),
                            CI.canonical_envelope(
                                current["domain"], current["namespace"],
                                current["payload"])) != 0):
                    raise CI.IdentityCollisionError(
                        "one identity address names unequal complete "
                        "envelopes")
                continue
            self.by_address[address] = current
            # Buckets are lookup diagnostics only.  Full canonical streams,
            # above, decide every equal-address comparison.
            compact = current["id"].encode("ascii")
            bucket = self.bucket_function(compact)
            self.buckets.setdefault(bucket, []).append(address)

            pending_values = [current["payload"]]
            while pending_values:
                value = pending_values.pop()
                kind = self.classify(value)
                if kind == "identity_reference":
                    pending_identities.append(value["canonical_identity"])
                elif kind == "identity":
                    pending_identities.append(value)
                elif isinstance(value, dict):
                    container = id(value)
                    if container in scanned_containers:
                        continue
                    scanned_containers.add(container)
                    pending_values.extend(value.values())
                elif isinstance(value, list):
                    container = id(value)
                    if container in scanned_containers:
                        continue
                    scanned_containers.add(container)
                    pending_values.extend(value)


def _validate_json_native(value):
    """Reject cycles/Python-only values without duplicating a logical tree."""
    pending = [(False, value)]
    active = set()
    validated = set()
    while pending:
        leaving, item = pending.pop()
        if isinstance(item, tuple):
            raise ValueError("claim-bundle input must use JSON arrays, not tuples")
        if not isinstance(item, (dict, list)):
            # Scalar validation reuses the one exact canonicalizer without
            # recursing into the containing scientific object.
            CI.canonical_json(item)
            continue
        address = id(item)
        if leaving:
            active.remove(address)
            validated.add(address)
            continue
        if address in validated:
            continue
        if address in active:
            raise ValueError("claim-bundle exact-JSON input contains a cycle")
        active.add(address)
        pending.append((True, item))
        if isinstance(item, dict):
            for key in item:
                if not isinstance(key, str):
                    raise ValueError(
                        "claim-bundle exact-JSON object key is not a string")
                CI.canonical_json(key)
            children = item.values()
        else:
            children = item
        pending.extend((False, child) for child in children)
    return value


def _validate_item_document(
        document, *, identity_validator=None, identity_prevalidated=False):
    if not isinstance(document, dict) or document.get("schema") not in _ITEM_PROFILES:
        raise ValueError("claim bundle contains an unsupported top-level item")
    address_field, _profile = _ITEM_PROFILES[document["schema"]]
    if set(document) != {"schema", address_field, "canonical_identity"}:
        raise ValueError("invalid Atlas record document shape")
    identity = document["canonical_identity"]
    if identity_validator is not None:
        identity_validator(identity)
        identity_prevalidated = True
    _validate_item_identity(
        document["schema"], identity,
        identity_prevalidated=identity_prevalidated)
    if document[address_field] != identity["id"]:
        raise ValueError("Atlas record address differs from its full identity")
    return address_field, identity


def _pack_value(value, ordinals, classifier, *, root=False):
    kind = classifier(value) if isinstance(value, dict) else "literal"
    if kind == "identity_reference":
        identity = value["canonical_identity"]
        return {
            "wire_type": WIRE_REFERENCE_TYPE,
            "id": identity["id"],
            "node": ordinals[identity["id"]],
        }
    if kind == "identity" and not root:
        return {
            "wire_type": WIRE_NODE_TYPE,
            "id": value["id"],
            "node": ordinals[value["id"]],
        }
    if value is None:
        return {"wire_type": WIRE_NULL_TYPE}
    if isinstance(value, bool):
        return {"wire_type": WIRE_BOOLEAN_TYPE, "value": value}
    if isinstance(value, int):
        return {"wire_type": WIRE_INTEGER_TYPE, "value": value}
    if isinstance(value, str):
        return {"wire_type": WIRE_STRING_TYPE, "value": value}
    if isinstance(value, dict):
        return {
            "wire_type": WIRE_OBJECT_TYPE,
            "members": [
                {"key": key, "value": _pack_value(
                    value[key], ordinals, classifier)}
                for key in sorted(value)
            ],
        }
    if isinstance(value, list):
        return {
            "wire_type": WIRE_ARRAY_TYPE,
            "items": [
                _pack_value(item, ordinals, classifier) for item in value],
        }
    raise ValueError("claim-bundle wire encoder received non-exact JSON")


def _item_descriptor(identity, *, identity_prevalidated=False):
    """Return the registered Atlas document shape for one record identity."""
    for document_schema, (address_field, _profile) in _ITEM_PROFILES.items():
        entry = _ITEM_PROFILE_ENTRIES[document_schema]
        if (
                identity.get("domain") == entry["domain"] and
                identity.get("namespace") == entry["namespace"]):
            _validate_item_identity(
                document_schema, identity,
                identity_prevalidated=identity_prevalidated)
            return document_schema, address_field
    return None


def _index_row(document_schema, address_field, identity, node):
    return {
        "document_schema": document_schema,
        "address_field": address_field,
        "item_id": identity["id"],
        "node": node,
    }


def _item_document(
        document_schema, address_field, identity, *, copy_identity=True):
    return {
        "schema": document_schema,
        address_field: identity["id"],
        "canonical_identity": (
            copy.deepcopy(identity) if copy_identity else identity),
    }


def _accounting_sha256(index_rows):
    # The complete logical rows remain in logical_item_index and resolve to
    # fully validated nodes.  This layout-neutral digest commits only their
    # typed addresses; it is an integrity aid, never an equality oracle.
    ordered = sorted(
        ({
            "document_schema": row["document_schema"],
            "address_field": row["address_field"],
            "item_id": row["item_id"],
        } for row in index_rows),
        key=CI.canonical_json)
    return hashlib.sha256(CI.canonical_bytes(ordered)).hexdigest()


def pack_documents(
        documents, *, _test_bucket_function=None,
        _test_address_function=None):
    if not isinstance(documents, (list, tuple)) or not documents:
        raise ValueError("claim bundle requires at least one Atlas record")
    normalized_documents = [_validate_json_native(row) for row in documents]
    interner = _EnvelopeInterner(
        bucket_function=_test_bucket_function,
        address_function=_test_address_function)
    items = []
    seen_items = set()
    for document in normalized_documents:
        address_field, identity = _validate_item_document(
            document, identity_validator=interner.validate_identity)
        # Collision comparison precedes ordinary duplicate-root detection.
        interner.add(identity)
        item_key = (document["schema"], address_field, identity["id"])
        if item_key in seen_items:
            raise ValueError("claim bundle contains a duplicate top-level item")
        seen_items.add(item_key)
        items.append((document["schema"], address_field, identity))

    identities = sorted(
        interner.by_address.values(), key=lambda identity: identity["id"])
    ordinals = {
        identity["id"]: ordinal
        for ordinal, identity in enumerate(identities)}
    nodes = []
    for ordinal, identity in enumerate(identities):
        nodes.append({
            "ordinal": ordinal,
            "identity_id": identity["id"],
            "packed_identity": _pack_value(
                identity, ordinals, interner.classify, root=True),
        })
    root_index = [
        _index_row(
            schema, address_field, identity,
            ordinals[identity["id"]])
        for schema, address_field, identity in items
    ]
    root_index.sort(key=CI.canonical_json)

    logical_item_index = []
    for identity in identities:
        descriptor = _item_descriptor(
            identity, identity_prevalidated=True)
        if descriptor is None:
            continue
        document_schema, address_field = descriptor
        logical_item_index.append(_index_row(
            document_schema, address_field, identity,
            ordinals[identity["id"]]))
    logical_item_index.sort(key=CI.canonical_json)
    body = {
        "schema": BUNDLE_BODY_SCHEMA,
        "activation": "proposal-only",
        "authority": "physical_dag_pack_only_no_verdict_no_writer",
        "product_authority": False,
        "wire_profile": copy.deepcopy(_WIRE_PROFILE),
        "envelope_nodes": nodes,
        "root_index": root_index,
        "logical_item_index": logical_item_index,
        "logical_item_accounting_sha256": _accounting_sha256(
            logical_item_index),
    }
    identity = _mint_registered_identity(BUNDLE_PROFILE, body)
    return {
        "schema": BUNDLE_SCHEMA,
        "bundle_id": identity["id"],
        "canonical_identity": identity,
    }


def _bundle_identity(document):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "bundle_id", "canonical_identity"} or
            document.get("schema") != BUNDLE_SCHEMA or
            not isinstance(document.get("bundle_id"), str)):
        raise ValueError("invalid Atlas claim-bundle document")
    identity = document["canonical_identity"]
    _validate_registered_identity(BUNDLE_PROFILE, identity)
    if document["bundle_id"] != identity["id"]:
        raise ValueError("claim-bundle address differs from its identity")
    body = identity["payload"]
    if (
            not isinstance(body, dict) or
            set(body) != {
                "schema", "activation", "authority", "product_authority",
                "wire_profile", "envelope_nodes", "root_index",
                "logical_item_index", "logical_item_accounting_sha256"} or
            body.get("schema") != BUNDLE_BODY_SCHEMA or
            body.get("activation") != "proposal-only" or
            body.get("authority") !=
                "physical_dag_pack_only_no_verdict_no_writer" or
            body.get("product_authority") is not False or
            body.get("wire_profile") != _WIRE_PROFILE or
            not isinstance(body.get("envelope_nodes"), list) or
            not body["envelope_nodes"] or
            not isinstance(body.get("root_index"), list) or
            not body["root_index"] or
            not isinstance(body.get("logical_item_index"), list) or
            not body["logical_item_index"] or
            not isinstance(
                body.get("logical_item_accounting_sha256"), str) or
            len(body["logical_item_accounting_sha256"]) != 64):
        raise ValueError("invalid canonical claim-bundle body")
    return identity


def _expand_documents(document):
    identity = _bundle_identity(document)
    body = identity["payload"]
    nodes = {}
    for expected_ordinal, row in enumerate(body["envelope_nodes"]):
        if (
                not isinstance(row, dict) or
                set(row) != {"ordinal", "identity_id", "packed_identity"} or
                row.get("ordinal") != expected_ordinal or
                not isinstance(row.get("identity_id"), str) or
                not isinstance(row.get("packed_identity"), dict)):
            raise ValueError("claim-bundle envelope nodes are not canonical")
        nodes[expected_ordinal] = row

    memo = {}
    state = set()

    def expand_node(ordinal):
        if ordinal in memo:
            return memo[ordinal]
        if ordinal not in nodes:
            raise ValueError("claim-bundle wire reference names no node")
        if ordinal in state:
            raise ValueError("claim-bundle envelope graph contains a cycle")
        state.add(ordinal)
        row = nodes[ordinal]
        expanded = expand_value(row["packed_identity"])
        RECORD_ENGINE.validate_identity_streaming(expanded)
        if expanded["id"] != row["identity_id"]:
            raise ValueError("expanded envelope differs from its node address")
        memo[ordinal] = expanded
        state.remove(ordinal)
        return expanded

    def expand_value(value):
        if not isinstance(value, dict) or not isinstance(
                value.get("wire_type"), str):
            raise ValueError("invalid tagged claim-bundle wire value")
        wire_type = value["wire_type"]
        if wire_type in {WIRE_REFERENCE_TYPE, WIRE_NODE_TYPE}:
            if (
                    set(value) != {"wire_type", "id", "node"} or
                    not isinstance(value["id"], str) or
                    not isinstance(value["node"], int) or
                    isinstance(value["node"], bool) or
                    value["node"] < 0):
                raise ValueError("invalid claim-bundle wire link")
            target = expand_node(value["node"])
            if target["id"] != value["id"]:
                raise ValueError("wire reference address differs from target")
            if wire_type == WIRE_REFERENCE_TYPE:
                return {
                    "schema": K2.IDENTITY_REFERENCE_SCHEMA,
                    "id": target["id"],
                    "canonical_identity": target,
                }
            return target
        if wire_type == WIRE_NULL_TYPE:
            if set(value) != {"wire_type"}:
                raise ValueError("invalid null wire value")
            return None
        if wire_type == WIRE_BOOLEAN_TYPE:
            if set(value) != {"wire_type", "value"} or not isinstance(
                    value["value"], bool):
                raise ValueError("invalid Boolean wire value")
            return value["value"]
        if wire_type == WIRE_INTEGER_TYPE:
            if (
                    set(value) != {"wire_type", "value"} or
                    not isinstance(value["value"], int) or
                    isinstance(value["value"], bool)):
                raise ValueError("invalid integer wire value")
            return value["value"]
        if wire_type == WIRE_STRING_TYPE:
            if set(value) != {"wire_type", "value"} or not isinstance(
                    value["value"], str):
                raise ValueError("invalid string wire value")
            return value["value"]
        if wire_type == WIRE_ARRAY_TYPE:
            if set(value) != {"wire_type", "items"} or not isinstance(
                    value["items"], list):
                raise ValueError("invalid array wire value")
            return [expand_value(item) for item in value["items"]]
        if wire_type == WIRE_OBJECT_TYPE:
            if set(value) != {"wire_type", "members"} or not isinstance(
                    value["members"], list):
                raise ValueError("invalid object wire value")
            result = {}
            prior_key = None
            for member in value["members"]:
                if (
                        not isinstance(member, dict) or
                        set(member) != {"key", "value"} or
                        not isinstance(member["key"], str) or
                        (prior_key is not None and member["key"] <= prior_key)):
                    raise ValueError(
                        "claim-bundle object members are not canonical")
                prior_key = member["key"]
                result[member["key"]] = expand_value(member["value"])
            return result
        raise ValueError("unknown claim-bundle wire type")

    def expand_index(rows, label):
        documents = []
        prior_item = None
        seen_items = set()
        for row in rows:
            if (
                    not isinstance(row, dict) or
                    set(row) != {
                        "document_schema", "address_field", "item_id", "node"} or
                    row.get("document_schema") not in _ITEM_PROFILES or
                    not isinstance(row.get("item_id"), str) or
                    not isinstance(row.get("node"), int) or
                    isinstance(row.get("node"), bool) or
                    row["node"] < 0):
                raise ValueError("invalid claim-bundle %s" % label)
            canonical_row = CI.canonical_json(row)
            if prior_item is not None and canonical_row <= prior_item:
                raise ValueError("claim-bundle %s is not canonical" % label)
            prior_item = canonical_row
            expected_field, _profile = _ITEM_PROFILES[row["document_schema"]]
            if row["address_field"] != expected_field:
                raise ValueError(
                    "claim-bundle item uses the wrong address field")
            item_key = (
                row["document_schema"], row["address_field"], row["item_id"])
            if item_key in seen_items:
                raise ValueError("claim-bundle %s contains a duplicate" % label)
            seen_items.add(item_key)
            item_identity = expand_node(row["node"])
            if item_identity["id"] != row["item_id"]:
                raise ValueError(
                    "claim-bundle item address differs from its node")
            item = _item_document(
                row["document_schema"], row["address_field"], item_identity,
                copy_identity=False)
            _validate_item_document(item, identity_prevalidated=True)
            documents.append(item)
        return documents

    root_documents = expand_index(body["root_index"], "root index")
    logical_documents = expand_index(
        body["logical_item_index"], "logical item index")

    # Validate every physical node, not only those reached while reconstructing
    # an index.  Fresh repacking below then proves reachability and canonical
    # closure from the declared roots.
    all_identities = [expand_node(ordinal) for ordinal in nodes]
    expected_logical = []
    for item_identity in all_identities:
        descriptor = _item_descriptor(
            item_identity, identity_prevalidated=True)
        if descriptor is not None:
            expected_logical.append(_item_document(
                descriptor[0], descriptor[1], item_identity,
                copy_identity=False))
    def logical_key(item):
        address_field, _profile = _ITEM_PROFILES[item["schema"]]
        return item["schema"], address_field, item[address_field]

    if sorted(map(logical_key, logical_documents)) != sorted(
            map(logical_key, expected_logical)):
        raise ValueError(
            "logical item index does not account for every contained record")
    if body["logical_item_accounting_sha256"] != _accounting_sha256(
            body["logical_item_index"]):
        raise ValueError("logical item-accounting digest differs from items")
    return root_documents, logical_documents


def _validated_physical_documents(document):
    roots, logical_items = _expand_documents(document)
    expected = pack_documents(roots)
    if document != expected:
        raise ValueError(
            "claim bundle differs from canonical fresh physical packing")
    # Complete exact-JSON traversal remains mandatory, but materializing the
    # expanded bundle as one giant intermediate string adds no validation.
    # The streaming canonicalizer has byte-for-byte differential coverage
    # against ``canonical_bytes`` and preserves the exact logical semantics.
    for _chunk in CI.iter_canonical_bytes(document):
        pass
    return roots, logical_items


def unpack_documents(document):
    """Reconstruct declared roots after a complete physical-closure audit.

    Returned envelopes have not passed CL/AS/AT scientific replay.
    """
    roots, _logical_items = _validated_physical_documents(document)
    return copy.deepcopy(roots)


def validated_physical_documents(document):
    """Return roots and logical items after one complete physical audit.

    This is the one-pass API for callers that need both views.  It performs
    the same expansion, full-envelope validation, reachability accounting,
    and canonical fresh repack as the separate public validation/unpack
    methods; it grants no scientific admission or writer authority.
    """
    roots, logical_items = _validated_physical_documents(document)
    return copy.deepcopy(roots), copy.deepcopy(logical_items)


def unpack_logical_items(document):
    """Resolve every indexed Atlas item after physical-closure validation."""
    _roots, logical_items = _validated_physical_documents(document)
    return copy.deepcopy(logical_items)


def validate_physical_bundle(document):
    """Validate canonical physical packing, never scientific admission."""
    _validated_physical_documents(document)
    return document
