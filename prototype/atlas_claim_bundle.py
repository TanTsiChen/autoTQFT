"""Collision-safe canonical DAG packing for proposal-only Atlas records.

Logical scientific identities continue to contain complete canonical
envelopes.  This module changes only physical serialization: every reachable
envelope is stored once, bundle-local ordinals replace repeated embedded
copies, and unpacking reconstructs and revalidates the original bytes.  Hashes
are lookup aids only; complete canonical bytes decide interning and equality.
The bundle is only a physical codec for registered CL/AS/AT envelopes.  A v2
record's AB is retained as a reachable identity node, but AB is not a separate
logical CL/AS/AT root.  This codec does not run typed scientific validators,
prove that a producer supplied every expected run output, replay a
proposition, admit a claim, or write the product.  Those obligations belong to
the future manifest-bound guarded writer.
"""

import copy
import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY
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
_ITEM_PROFILE_ENTRIES = {
    document_schema: IDENTITY.resolve_profile(
        _IDENTITY_REGISTRY, **profile,
        expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)
    for document_schema, (_address_field, profile) in _ITEM_PROFILES.items()
}
_SCHEMA_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "schemas",
    "atlas_claim_bundle_v1_proposal.schema.json")


def _load_schema():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _is_identity(value):
    if not isinstance(value, dict) or value.get("schema") != CI.SCHEMA:
        return False
    try:
        CI.validate_identity(value)
    except ValueError:
        # ``schema`` is ordinary exact-JSON data outside a typed record
        # position.  A reserved-looking but invalid envelope must therefore
        # remain a literal object rather than narrowing the codec's value
        # domain.  Typed CL/AS/AT validation owns malformed-reference errors.
        return False
    return True


def _is_identity_reference(value):
    if (
            not isinstance(value, dict) or
            value.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA):
        return False
    try:
        K2.validate_identity_reference(value)
    except ValueError:
        # Preserve reserved-looking literal objects losslessly; physical DAG
        # packing does not acquire the typed record validator's authority.
        return False
    return True


class _EnvelopeInterner:
    def __init__(self, bucket_function=None, address_function=None):
        self.bucket_function = bucket_function or (
            lambda raw: hashlib.sha256(raw).hexdigest())
        self.address_function = address_function or (lambda identity: identity["id"])
        self.by_bytes = {}
        self.by_address = {}
        self.buckets = {}

    def add(self, identity):
        pending_identities = [identity]
        while pending_identities:
            current = pending_identities.pop()
            CI.validate_identity(current)
            raw = CI.canonical_bytes(current)
            address = self.address_function(current)
            prior = self.by_address.get(address)
            if prior is not None and prior != raw:
                raise CI.IdentityCollisionError(
                    "one identity address names unequal complete envelopes")
            self.by_address[address] = raw
            if raw in self.by_bytes:
                continue
            bucket = self.bucket_function(raw)
            for existing in self.buckets.setdefault(bucket, []):
                if existing == raw:
                    break
            else:
                self.buckets[bucket].append(raw)
            self.by_bytes[raw] = copy.deepcopy(current)

            pending_values = [current["payload"]]
            while pending_values:
                value = pending_values.pop()
                if _is_identity_reference(value):
                    K2.validate_identity_reference(value)
                    pending_identities.append(value["canonical_identity"])
                elif _is_identity(value):
                    pending_identities.append(value)
                elif isinstance(value, dict):
                    pending_values.extend(value.values())
                elif isinstance(value, list):
                    pending_values.extend(value)


def _validate_json_native(value):
    """Reject cycles/Python-only values without duplicating a logical tree."""
    pending = [(False, value)]
    active = set()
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


def _validate_item_document(document):
    if not isinstance(document, dict) or document.get("schema") not in _ITEM_PROFILES:
        raise ValueError("claim bundle contains an unsupported top-level item")
    address_field, profile = _ITEM_PROFILES[document["schema"]]
    if set(document) != {"schema", address_field, "canonical_identity"}:
        raise ValueError("invalid Atlas record document shape")
    identity = document["canonical_identity"]
    IDENTITY.validate_registered_identity(
        _IDENTITY_REGISTRY, profile, identity,
        expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)
    if document[address_field] != identity["id"]:
        raise ValueError("Atlas record address differs from its full identity")
    return address_field, identity


def _pack_value(value, ordinals, *, root=False):
    if _is_identity_reference(value):
        K2.validate_identity_reference(value)
        identity = value["canonical_identity"]
        return {
            "wire_type": WIRE_REFERENCE_TYPE,
            "id": identity["id"],
            "node": ordinals[CI.canonical_bytes(identity)],
        }
    if _is_identity(value) and not root:
        CI.validate_identity(value)
        return {
            "wire_type": WIRE_NODE_TYPE,
            "id": value["id"],
            "node": ordinals[CI.canonical_bytes(value)],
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
                {"key": key, "value": _pack_value(value[key], ordinals)}
                for key in sorted(value)
            ],
        }
    if isinstance(value, list):
        return {
            "wire_type": WIRE_ARRAY_TYPE,
            "items": [_pack_value(item, ordinals) for item in value],
        }
    raise ValueError("claim-bundle wire encoder received non-exact JSON")


def _item_descriptor(identity):
    """Return the CL/AS/AT document shape for a registered record identity."""
    for document_schema, (address_field, profile) in _ITEM_PROFILES.items():
        entry = _ITEM_PROFILE_ENTRIES[document_schema]
        if (
                identity.get("domain") == entry["domain"] and
                identity.get("namespace") == entry["namespace"]):
            IDENTITY.validate_registered_identity(
                _IDENTITY_REGISTRY, profile, identity,
                expected_registry_semantic_sha256=
                    _IDENTITY_REGISTRY_SHA256)
            return document_schema, address_field
    return None


def _index_row(document_schema, address_field, identity, node):
    return {
        "document_schema": document_schema,
        "address_field": address_field,
        "item_id": identity["id"],
        "node": node,
    }


def _item_document(document_schema, address_field, identity):
    return {
        "schema": document_schema,
        address_field: identity["id"],
        "canonical_identity": copy.deepcopy(identity),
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
        address_field, identity = _validate_item_document(document)
        # Collision comparison precedes ordinary duplicate-root detection.
        interner.add(identity)
        item_key = (document["schema"], address_field, identity["id"])
        if item_key in seen_items:
            raise ValueError("claim bundle contains a duplicate top-level item")
        seen_items.add(item_key)
        items.append((document["schema"], address_field, identity))

    raw_nodes = sorted(
        interner.by_bytes,
        key=lambda raw: interner.by_bytes[raw]["id"])
    ordinals = {raw: ordinal for ordinal, raw in enumerate(raw_nodes)}
    nodes = []
    for ordinal, raw in enumerate(raw_nodes):
        identity = interner.by_bytes[raw]
        nodes.append({
            "ordinal": ordinal,
            "identity_id": identity["id"],
            "packed_identity": _pack_value(identity, ordinals, root=True),
        })
    root_index = [
        _index_row(
            schema, address_field, identity,
            ordinals[CI.canonical_bytes(identity)])
        for schema, address_field, identity in items
    ]
    root_index.sort(key=CI.canonical_json)

    logical_item_index = []
    for raw in raw_nodes:
        identity = interner.by_bytes[raw]
        descriptor = _item_descriptor(identity)
        if descriptor is None:
            continue
        document_schema, address_field = descriptor
        logical_item_index.append(_index_row(
            document_schema, address_field, identity, ordinals[raw]))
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
    identity = IDENTITY.mint_registered_identity(
        _IDENTITY_REGISTRY, BUNDLE_PROFILE, body,
        expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)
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
    IDENTITY.validate_registered_identity(
        _IDENTITY_REGISTRY, BUNDLE_PROFILE, identity,
        expected_registry_semantic_sha256=_IDENTITY_REGISTRY_SHA256)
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
            return copy.deepcopy(memo[ordinal])
        if ordinal not in nodes:
            raise ValueError("claim-bundle wire reference names no node")
        if ordinal in state:
            raise ValueError("claim-bundle envelope graph contains a cycle")
        state.add(ordinal)
        row = nodes[ordinal]
        expanded = expand_value(row["packed_identity"])
        CI.validate_identity(expanded)
        if expanded["id"] != row["identity_id"]:
            raise ValueError("expanded envelope differs from its node address")
        memo[ordinal] = expanded
        state.remove(ordinal)
        return copy.deepcopy(expanded)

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
                return K2.canonical_identity_reference(target)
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
                row["document_schema"], row["address_field"], item_identity)
            _validate_item_document(item)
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
        descriptor = _item_descriptor(item_identity)
        if descriptor is not None:
            expected_logical.append(_item_document(
                descriptor[0], descriptor[1], item_identity))
    if sorted(map(CI.canonical_json, logical_documents)) != sorted(
            map(CI.canonical_json, expected_logical)):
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
    CI.canonical_bytes(document)
    return roots, logical_items


def unpack_documents(document):
    """Reconstruct declared roots after a complete physical-closure audit.

    Returned envelopes have not passed CL/AS/AT scientific replay.
    """
    roots, _logical_items = _validated_physical_documents(document)
    return roots


def unpack_logical_items(document):
    """Resolve every contained CL/AS/AT after physical-closure validation."""
    _roots, logical_items = _validated_physical_documents(document)
    return logical_items


def validate_physical_bundle(document):
    """Validate canonical physical packing, never scientific admission."""
    _validated_physical_documents(document)
    return document
