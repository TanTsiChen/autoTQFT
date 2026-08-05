"""Differential-only complete-envelope transport through ADR 0040 CR-1.

The old Atlas successor candidates use recursively expanded
``canonical-identity@v1`` envelopes.  This bridge changes only their physical
representation: every distinct complete identity is stored as one typed
artifact, while every direct-identity and identity-reference occurrence stays
explicit in a fully tagged exact-JSON wire value.  A resolved CR-1 closure can
therefore reconstruct and freshly validate the original exact logical value.

This module does not reinterpret an old identity and grants no scientific,
equivalence, admission, writer, database, release, product, or independent-
evidence authority.  It is a differential bridge, not the released successor
record format.
"""

import functools
import hashlib
import json
import os
import re

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT


IDENTITY_NODE_SCHEMA = "complete-envelope-identity-node@v1-candidate"
ROOT_SCHEMA = "complete-envelope-logical-root@v1-candidate"
PROFILE_SCHEMAS = (IDENTITY_NODE_SCHEMA, ROOT_SCHEMA)

IDENTITY_NODE_AUTHORITY = (
    "differential_transport_of_one_complete_identity_no_scientific_authority")
ROOT_AUTHORITY = (
    "differential_transport_of_exact_logical_root_no_scientific_authority")

WIRE_IDENTITY = "identity"
WIRE_IDENTITY_REFERENCE = "identity_reference"
WIRE_NULL = "null"
WIRE_BOOLEAN = "boolean"
WIRE_INTEGER = "integer"
WIRE_STRING = "string"
WIRE_ARRAY = "array"
WIRE_OBJECT = "object"

_NODE_PREFIX = "complete-envelope-node-sha256-"
_ROOT_PREFIX = "complete-envelope-root-sha256-"
_NODE_TAG = "autotqft-complete-envelope-identity-node@v1"
_ROOT_TAG = "autotqft-complete-envelope-logical-root@v1"
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_OCCURRENCE = re.compile(r"^identity-[0-9]{8,}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "complete_envelope_cr1_bridge_v1_candidate.schema.json")


class CompleteEnvelopeBridgeRejected(ValueError):
    """The proposed differential transport is not exact and closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _document_digest(tag, schema_name, body):
    return _sha256(CI.canonical_bytes([tag, schema_name, body]))


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _validate_json_native(value):
    """Validate the exact-JSON value language without copying a logical DAG."""
    pending = [(False, value)]
    active = set()
    validated = set()
    while pending:
        leaving, item = pending.pop()
        if isinstance(item, tuple):
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope input uses a tuple instead of a JSON array")
        if not isinstance(item, (dict, list)):
            try:
                CI.canonical_json(item)
            except ValueError as exc:
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope input is outside exact JSON") from exc
            continue
        address = id(item)
        if leaving:
            active.remove(address)
            validated.add(address)
            continue
        if address in validated:
            continue
        if address in active:
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope exact-JSON input contains a cycle")
        active.add(address)
        pending.append((True, item))
        if isinstance(item, dict):
            for key in item:
                if not isinstance(key, str):
                    raise CompleteEnvelopeBridgeRejected(
                        "complete-envelope object key is not a string")
                try:
                    CI.canonical_json(key)
                except ValueError as exc:
                    raise CompleteEnvelopeBridgeRejected(
                        "complete-envelope object key is not canonical") from exc
            children = item.values()
        else:
            children = item
        pending.extend((False, child) for child in children)
    return value


def _measure_exact(value):
    digest = hashlib.sha256()
    count = 0
    try:
        for chunk in CI.iter_canonical_bytes(value):
            digest.update(chunk)
            count += len(chunk)
    except ValueError as exc:
        raise CompleteEnvelopeBridgeRejected(
            "expanded complete-envelope value is not exact JSON") from exc
    return count, digest.hexdigest()


class _IdentityCollector:
    """Intern valid complete identities after full-envelope qualification."""

    def __init__(self, address_function=None):
        self._address_function = address_function or (
            lambda identity: identity["id"])
        self.by_identity_id = {}
        self.by_address = {}
        self._validated = {}
        self._classified = {}

    def validate_identity(self, identity):
        address = id(identity)
        prior = self._validated.get(address)
        if prior is identity:
            return identity
        try:
            RECORD_ENGINE.validate_identity_streaming(identity)
        except ValueError as exc:
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope node is not a valid canonical identity") from exc
        self._validated[address] = identity
        return identity

    def classify(self, value):
        if not isinstance(value, dict):
            return "literal"
        address = id(value)
        prior = self._classified.get(address)
        if prior is not None and prior[0] is value:
            return prior[1]
        kind = "literal"
        if value.get("schema") == K2.IDENTITY_REFERENCE_SCHEMA:
            try:
                if set(value) != {"schema", "id", "canonical_identity"}:
                    raise ValueError("invalid identity-reference shape")
                identity = self.validate_identity(value["canonical_identity"])
                if value["id"] != identity["id"]:
                    raise ValueError("identity-reference address changed")
            except (KeyError, TypeError, ValueError,
                    CompleteEnvelopeBridgeRejected):
                pass
            else:
                kind = WIRE_IDENTITY_REFERENCE
        elif value.get("schema") == CI.SCHEMA:
            try:
                self.validate_identity(value)
            except CompleteEnvelopeBridgeRejected:
                pass
            else:
                kind = WIRE_IDENTITY
        self._classified[address] = (value, kind)
        return kind

    def _intern_one(self, identity):
        self.validate_identity(identity)
        logical_address = self._address_function(identity)
        if not isinstance(logical_address, str) or not logical_address:
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope logical address is invalid")
        prior = self.by_address.get(logical_address)
        if prior is not None:
            left = CI.canonical_envelope(
                prior["domain"], prior["namespace"], prior["payload"])
            right = CI.canonical_envelope(
                identity["domain"], identity["namespace"], identity["payload"])
            if (
                    prior["id"] != identity["id"] or
                    RECORD_ENGINE.iterative_canonical_compare(left, right) != 0):
                raise CI.IdentityCollisionError(
                    "one complete-envelope address names unequal exact envelopes")
            return False
        self.by_address[logical_address] = identity
        prior_id = self.by_identity_id.get(identity["id"])
        if prior_id is not None:
            left = CI.canonical_envelope(
                prior_id["domain"], prior_id["namespace"], prior_id["payload"])
            right = CI.canonical_envelope(
                identity["domain"], identity["namespace"], identity["payload"])
            if RECORD_ENGINE.iterative_canonical_compare(left, right) != 0:
                raise CI.IdentityCollisionError(
                    "one canonical identity ID names unequal exact envelopes")
            return False
        self.by_identity_id[identity["id"]] = identity
        return True

    def collect(self, root):
        pending_values = [root]
        pending_identities = []
        scanned_containers = set()
        while pending_values or pending_identities:
            if pending_identities:
                identity = pending_identities.pop()
                if self._intern_one(identity):
                    pending_values.append(identity["payload"])
                continue
            value = pending_values.pop()
            kind = self.classify(value)
            if kind == WIRE_IDENTITY_REFERENCE:
                pending_identities.append(value["canonical_identity"])
            elif kind == WIRE_IDENTITY:
                pending_identities.append(value)
            elif isinstance(value, dict):
                address = id(value)
                if address in scanned_containers:
                    continue
                scanned_containers.add(address)
                pending_values.extend(value.values())
            elif isinstance(value, list):
                address = id(value)
                if address in scanned_containers:
                    continue
                scanned_containers.add(address)
                pending_values.extend(value)
        return self.by_identity_id


def _wire_link(kind, occurrence, identity_id, reference):
    return {
        "wire_type": kind,
        "occurrence": occurrence,
        "original_identity_id": identity_id,
        "artifact": _copy_exact(reference),
    }


def _pack_wire(value, collector, link_factory, *, identity_root=False):
    kind = collector.classify(value) if isinstance(value, dict) else "literal"
    if kind == WIRE_IDENTITY_REFERENCE:
        return link_factory(kind, value["canonical_identity"])
    if kind == WIRE_IDENTITY and not identity_root:
        return link_factory(kind, value)
    if value is None:
        return {"wire_type": WIRE_NULL}
    if isinstance(value, bool):
        return {"wire_type": WIRE_BOOLEAN, "value": value}
    if isinstance(value, int):
        return {"wire_type": WIRE_INTEGER, "value": value}
    if isinstance(value, str):
        return {"wire_type": WIRE_STRING, "value": value}
    if isinstance(value, dict):
        return {
            "wire_type": WIRE_OBJECT,
            "members": [
                {
                    "key": key,
                    "value": _pack_wire(
                        value[key], collector, link_factory,
                        identity_root=False),
                }
                for key in sorted(value)
            ],
        }
    if isinstance(value, list):
        return {
            "wire_type": WIRE_ARRAY,
            "items": [
                _pack_wire(item, collector, link_factory, identity_root=False)
                for item in value
            ],
        }
    raise CompleteEnvelopeBridgeRejected(
        "complete-envelope wire packer received non-exact JSON")


def _mint_node(body):
    exact = _copy_exact(body)
    return {
        "schema": IDENTITY_NODE_SCHEMA,
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
        "node_id": _NODE_PREFIX + _document_digest(
            _NODE_TAG, IDENTITY_NODE_SCHEMA, exact),
        "body": exact,
    }


def _mint_root(body):
    exact = _copy_exact(body)
    return {
        "schema": ROOT_SCHEMA,
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
        "root_id": _ROOT_PREFIX + _document_digest(
            _ROOT_TAG, ROOT_SCHEMA, exact),
        "body": exact,
    }


def _artifact_reference(document):
    raw = CI.canonical_bytes(document)
    address_field = (
        "node_id" if document["schema"] == IDENTITY_NODE_SCHEMA else "root_id")
    return (
        CONTRACT.artifact_reference(
            document[address_field], document["schema"], raw),
        raw,
    )


class PackedCompleteEnvelopeGraph:
    """Immutable-access result of one no-authority differential packing."""

    __slots__ = (
        "_root_reference_raw", "_assignments", "_identity_count",
        "_identity_occurrence_count")

    def __init__(self, root_reference, assignments, identity_count,
                 identity_occurrence_count):
        self._root_reference_raw = CI.canonical_bytes(root_reference)
        self._assignments = tuple(
            (CI.canonical_bytes(reference), raw)
            for reference, raw in assignments)
        self._identity_count = identity_count
        self._identity_occurrence_count = identity_occurrence_count

    def __reduce__(self):
        raise TypeError("complete-envelope pack results are process-local")

    def __copy__(self):
        raise TypeError("complete-envelope pack results cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("complete-envelope pack results cannot be copied")

    @property
    def root_reference(self):
        return CI.loads_exact_json(self._root_reference_raw.decode("utf-8"))

    @property
    def assignments(self):
        return tuple(
            (CI.loads_exact_json(reference.decode("utf-8")), raw)
            for reference, raw in self._assignments)

    @property
    def identity_count(self):
        return self._identity_count

    @property
    def identity_occurrence_count(self):
        return self._identity_occurrence_count

    @property
    def scientific_authority(self):
        return False

    @property
    def independent_evidence(self):
        return False


def pack_root_document(document, *, root_profile,
                       _test_address_function=None):
    """Pack one exact logical document into a CR-1-ready identity DAG."""
    _validate_json_native(document)
    if (
            not isinstance(document, dict) or
            not isinstance(document.get("schema"), str) or
            not _PROFILE.fullmatch(document["schema"]) or
            not isinstance(root_profile, str) or
            not _PROFILE.fullmatch(root_profile)):
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope root lacks a typed exact profile")

    collector = _IdentityCollector(_test_address_function)
    collector.collect(document)
    if not collector.by_identity_id:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope root contains no canonical identity")

    built = {}
    active = set()
    total_occurrences = 0

    def build_node(identity_id):
        nonlocal total_occurrences
        if identity_id in built:
            return built[identity_id][0]
        if identity_id in active:
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope identity dependency graph contains a cycle")
        try:
            identity = collector.by_identity_id[identity_id]
        except KeyError as exc:
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope wire names an uncollected identity") from exc
        active.add(identity_id)
        occurrences = []

        def link(kind, nested_identity):
            occurrence = "identity-%08d" % len(occurrences)
            target_id = nested_identity["id"]
            target = collector.by_identity_id.get(target_id)
            if target is None:
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope nested identity is not in the closure")
            left = CI.canonical_envelope(
                target["domain"], target["namespace"], target["payload"])
            right = CI.canonical_envelope(
                nested_identity["domain"], nested_identity["namespace"],
                nested_identity["payload"])
            if RECORD_ENGINE.iterative_canonical_compare(left, right) != 0:
                raise CI.IdentityCollisionError(
                    "nested identity differs from its interned complete envelope")
            reference = build_node(target_id)
            marker = _wire_link(kind, occurrence, target_id, reference)
            occurrences.append(marker)
            return marker

        packed = _pack_wire(
            identity, collector, link, identity_root=True)
        body = {
            "activation": "differential-only",
            "authority": IDENTITY_NODE_AUTHORITY,
            "original_identity_id": identity_id,
            "packed_identity": packed,
            "identity_dependency_occurrence_count": len(occurrences),
            "complete_envelope_semantics_preserved": True,
            "scientific_authority": False,
            "category_identity_authority": False,
            "equivalence_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }
        node = _mint_node(body)
        validate_identity_node(node)
        reference, raw = _artifact_reference(node)
        built[identity_id] = (reference, raw)
        active.remove(identity_id)
        total_occurrences += len(occurrences)
        return reference

    root_occurrences = []

    def root_link(kind, identity):
        occurrence = "identity-%08d" % len(root_occurrences)
        reference = build_node(identity["id"])
        marker = _wire_link(kind, occurrence, identity["id"], reference)
        root_occurrences.append(marker)
        return marker

    packed_root = _pack_wire(document, collector, root_link)
    byte_count, digest = _measure_exact(document)
    root_body = {
        "activation": "differential-only",
        "authority": ROOT_AUTHORITY,
        "root_profile": root_profile,
        "expanded_root_schema": document["schema"],
        "expanded_root_byte_count": byte_count,
        "expanded_root_sha256": digest,
        "packed_root": packed_root,
        "identity_occurrence_count": len(root_occurrences),
        "exact_expanded_bytes_required": True,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    root = _mint_root(root_body)
    validate_logical_root(root)
    root_reference, root_raw = _artifact_reference(root)
    assignments = [*built.values(), (root_reference, root_raw)]
    assignments.sort(key=lambda row: row[0]["artifact_id"])
    return PackedCompleteEnvelopeGraph(
        root_reference, assignments, len(built),
        total_occurrences + len(root_occurrences))


def _validate_wire(value):
    """Validate one fully tagged wire tree and return links in wire order."""
    links = []

    def visit(item):
        if not isinstance(item, dict) or not isinstance(
                item.get("wire_type"), str):
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope wire value is not fully tagged")
        wire_type = item["wire_type"]
        if wire_type in {WIRE_IDENTITY, WIRE_IDENTITY_REFERENCE}:
            if set(item) != {
                    "wire_type", "occurrence", "original_identity_id",
                    "artifact"}:
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope wire link has the wrong shape")
            if (
                    not isinstance(item["occurrence"], str) or
                    not _OCCURRENCE.fullmatch(item["occurrence"]) or
                    not isinstance(item["original_identity_id"], str)):
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope wire link metadata is invalid")
            try:
                CONTRACT._validate_artifact_reference(item["artifact"])
            except (KeyError, TypeError, ValueError) as exc:
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope wire link has an invalid artifact") from exc
            if (
                    item["artifact"]["artifact_schema"] !=
                        IDENTITY_NODE_SCHEMA or
                    item["artifact"]["media_type"] != "application/json"):
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope wire link has a mistyped target")
            links.append(item)
            return
        if wire_type == WIRE_NULL:
            if set(item) != {"wire_type"}:
                raise CompleteEnvelopeBridgeRejected("invalid null wire value")
            return
        if wire_type == WIRE_BOOLEAN:
            if set(item) != {"wire_type", "value"} or not isinstance(
                    item["value"], bool):
                raise CompleteEnvelopeBridgeRejected(
                    "invalid Boolean wire value")
            return
        if wire_type == WIRE_INTEGER:
            if (
                    set(item) != {"wire_type", "value"} or
                    not isinstance(item["value"], int) or
                    isinstance(item["value"], bool)):
                raise CompleteEnvelopeBridgeRejected(
                    "invalid integer wire value")
            return
        if wire_type == WIRE_STRING:
            if set(item) != {"wire_type", "value"} or not isinstance(
                    item["value"], str):
                raise CompleteEnvelopeBridgeRejected(
                    "invalid string wire value")
            try:
                CI.canonical_json(item["value"])
            except ValueError as exc:
                raise CompleteEnvelopeBridgeRejected(
                    "wire string is not canonical exact JSON") from exc
            return
        if wire_type == WIRE_ARRAY:
            if set(item) != {"wire_type", "items"} or not isinstance(
                    item["items"], list):
                raise CompleteEnvelopeBridgeRejected("invalid array wire value")
            for child in item["items"]:
                visit(child)
            return
        if wire_type == WIRE_OBJECT:
            if set(item) != {"wire_type", "members"} or not isinstance(
                    item["members"], list):
                raise CompleteEnvelopeBridgeRejected("invalid object wire value")
            prior = None
            for member in item["members"]:
                if (
                        not isinstance(member, dict) or
                        set(member) != {"key", "value"} or
                        not isinstance(member["key"], str) or
                        (prior is not None and member["key"] <= prior)):
                    raise CompleteEnvelopeBridgeRejected(
                        "wire object members are not canonical")
                prior = member["key"]
                visit(member["value"])
            return
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope wire value has an unknown tag")

    visit(value)
    expected = ["identity-%08d" % index for index in range(len(links))]
    if [row["occurrence"] for row in links] != expected:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope dependency occurrences are not canonical")
    return links


def _object_members(wire, label):
    if not isinstance(wire, dict) or wire.get("wire_type") != WIRE_OBJECT:
        raise CompleteEnvelopeBridgeRejected(label + " is not a wire object")
    return {row["key"]: row["value"] for row in wire["members"]}


def _link_free_value(wire, label):
    wire_type = wire.get("wire_type") if isinstance(wire, dict) else None
    if wire_type in {WIRE_IDENTITY, WIRE_IDENTITY_REFERENCE}:
        raise CompleteEnvelopeBridgeRejected(label + " contains an identity link")
    if wire_type == WIRE_NULL:
        return None
    if wire_type in {WIRE_BOOLEAN, WIRE_INTEGER, WIRE_STRING}:
        return wire["value"]
    if wire_type == WIRE_ARRAY:
        return [
            _link_free_value(item, label) for item in wire["items"]]
    if wire_type == WIRE_OBJECT:
        return {
            row["key"]: _link_free_value(row["value"], label)
            for row in wire["members"]}
    raise CompleteEnvelopeBridgeRejected(label + " has an invalid wire value")


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope bridge schema rejected the document") from exc


def validate_identity_node(document):
    _schema_validate(document)
    if document.get("schema") != IDENTITY_NODE_SCHEMA:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope artifact is not an identity node")
    body = document["body"]
    expected = _NODE_PREFIX + _document_digest(
        _NODE_TAG, IDENTITY_NODE_SCHEMA, body)
    if document["node_id"] != expected:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope node ID does not bind its body")
    links = _validate_wire(body["packed_identity"])
    if len(links) != body["identity_dependency_occurrence_count"]:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope node dependency count changed")
    members = _object_members(body["packed_identity"], "packed identity")
    required = {
        "schema", "domain", "namespace", "canonicalizer",
        "digest_algorithm", "digest", "id", "payload",
    }
    if set(members) != required:
        raise CompleteEnvelopeBridgeRejected(
            "packed identity has the wrong complete-envelope fields")
    metadata = {
        key: _link_free_value(members[key], "packed identity metadata")
        for key in required - {"payload"}}
    if (
            metadata["schema"] != CI.SCHEMA or
            metadata["canonicalizer"] != CI.CANONICALIZER or
            metadata["digest_algorithm"] != CI.DIGEST_ALGORITHM or
            not isinstance(metadata["digest"], str) or
            not _SHA256.fullmatch(metadata["digest"]) or
            metadata["id"] != body["original_identity_id"]):
        raise CompleteEnvelopeBridgeRejected(
            "packed identity metadata changed")
    try:
        if metadata["id"] != CI.identity_id(
                metadata["namespace"], metadata["digest"]):
            raise CompleteEnvelopeBridgeRejected(
                "packed identity ID does not bind namespace and digest")
        CI.canonical_envelope(
            metadata["domain"], metadata["namespace"], {})
    except ValueError as exc:
        if isinstance(exc, CompleteEnvelopeBridgeRejected):
            raise
        raise CompleteEnvelopeBridgeRejected(
            "packed identity domain or namespace is invalid") from exc
    return document


def validate_logical_root(document):
    _schema_validate(document)
    if document.get("schema") != ROOT_SCHEMA:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope artifact is not a logical root")
    body = document["body"]
    expected = _ROOT_PREFIX + _document_digest(
        _ROOT_TAG, ROOT_SCHEMA, body)
    if document["root_id"] != expected:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope root ID does not bind its body")
    links = _validate_wire(body["packed_root"])
    if len(links) != body["identity_occurrence_count"]:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope root occurrence count changed")
    members = _object_members(body["packed_root"], "packed logical root")
    if "schema" not in members or _link_free_value(
            members["schema"], "expanded root schema") != body[
                "expanded_root_schema"]:
        raise CompleteEnvelopeBridgeRejected(
            "packed logical root changed its expanded schema")
    return document


def _loads_exact(raw, expected_schema):
    if not isinstance(raw, bytes):
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope bridge artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope bridge artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope bridge artifact is not canonical")
    if expected_schema == IDENTITY_NODE_SCHEMA:
        return validate_identity_node(document)
    if expected_schema == ROOT_SCHEMA:
        return validate_logical_root(document)
    raise CompleteEnvelopeBridgeRejected(
        "unknown complete-envelope bridge artifact schema")


def loads_identity_node(raw):
    return _loads_exact(raw, IDENTITY_NODE_SCHEMA)


def loads_logical_root(raw):
    return _loads_exact(raw, ROOT_SCHEMA)


def dependency_occurrences(document):
    """Return every exact CR-1 dependency occurrence in wire order."""
    if document.get("schema") == IDENTITY_NODE_SCHEMA:
        validate_identity_node(document)
        role = "identity_dependency"
        wire = document["body"]["packed_identity"]
    elif document.get("schema") == ROOT_SCHEMA:
        validate_logical_root(document)
        role = "root_identity"
        wire = document["body"]["packed_root"]
    else:
        raise CompleteEnvelopeBridgeRejected(
            "dependency extraction received an unknown bridge document")
    return tuple(
        CLOSURE.DependencyOccurrence(
            role=role, occurrence=row["occurrence"],
            reference=_copy_exact(row["artifact"]))
        for row in _validate_wire(wire))


def artifact_profiles():
    """Return the fixed candidate profiles for the CR-1 differential bridge."""
    return (
        CLOSURE.ArtifactProfile(
            artifact_schema=IDENTITY_NODE_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "complete-envelope-identity-node-content-address@v1"),
            dependency_extraction_profile=(
                "complete-envelope-identity-occurrences@v1"),
            dependency_rules=((
                "identity_dependency", (IDENTITY_NODE_SCHEMA,)),),
            validator=loads_identity_node,
            dependency_extractor=dependency_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=ROOT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "complete-envelope-logical-root-content-address@v1"),
            dependency_extraction_profile=(
                "complete-envelope-root-identity-occurrences@v1"),
            dependency_rules=(("root_identity", (IDENTITY_NODE_SCHEMA,)),),
            validator=loads_logical_root,
            dependency_extractor=dependency_occurrences),
    )


def _expand_wire(value, link_resolver):
    wire_type = value["wire_type"]
    if wire_type in {WIRE_IDENTITY, WIRE_IDENTITY_REFERENCE}:
        identity = link_resolver(value)
        if wire_type == WIRE_IDENTITY:
            return identity
        return {
            "schema": K2.IDENTITY_REFERENCE_SCHEMA,
            "id": identity["id"],
            "canonical_identity": identity,
        }
    if wire_type == WIRE_NULL:
        return None
    if wire_type in {WIRE_BOOLEAN, WIRE_INTEGER, WIRE_STRING}:
        return value["value"]
    if wire_type == WIRE_ARRAY:
        return [_expand_wire(item, link_resolver) for item in value["items"]]
    if wire_type == WIRE_OBJECT:
        return {
            row["key"]: _expand_wire(row["value"], link_resolver)
            for row in value["members"]}
    raise CompleteEnvelopeBridgeRejected(
        "cannot expand an unknown complete-envelope wire tag")


def unpack_root_document(resolved, root_reference):
    """Reconstruct one exact logical root from a resolved CR-1 closure."""
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope replay requires a resolved CR-1 closure")
    try:
        CONTRACT._validate_artifact_reference(root_reference)
        if (
                root_reference["artifact_schema"] != ROOT_SCHEMA or
                resolved.artifact_reference(
                    root_reference["artifact_id"]) != root_reference):
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope root reference changed")
        root = loads_logical_root(
            resolved.artifact_bytes(root_reference["artifact_id"]))
        if root["root_id"] != root_reference["artifact_id"]:
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope root outer address differs from its "
                "content address")
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved) as exc:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope root is outside the exact closure") from exc

    memo = {}
    active = set()

    def expand_node(reference):
        artifact_id = reference["artifact_id"]
        if artifact_id in memo:
            return memo[artifact_id]
        if artifact_id in active:
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope artifact graph contains a cycle")
        active.add(artifact_id)
        try:
            if resolved.artifact_reference(artifact_id) != reference:
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope node reference changed")
            node = loads_identity_node(resolved.artifact_bytes(artifact_id))
            if node["node_id"] != artifact_id:
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope node outer address differs from its "
                    "content address")
        except (CLOSURE.ArtifactClosureRejected,
                CLOSURE.ArtifactClosureUnresolved) as exc:
            raise CompleteEnvelopeBridgeRejected(
                "complete-envelope node is outside the exact closure") from exc

        def resolve_link(marker):
            identity = expand_node(marker["artifact"])
            if identity["id"] != marker["original_identity_id"]:
                raise CompleteEnvelopeBridgeRejected(
                    "complete-envelope wire address differs from its node")
            return identity

        identity = _expand_wire(node["body"]["packed_identity"], resolve_link)
        try:
            RECORD_ENGINE.validate_identity_streaming(identity)
        except ValueError as exc:
            raise CompleteEnvelopeBridgeRejected(
                "reconstructed complete identity failed exact validation") from exc
        if identity["id"] != node["body"]["original_identity_id"]:
            raise CompleteEnvelopeBridgeRejected(
                "reconstructed identity differs from its declared address")
        memo[artifact_id] = identity
        active.remove(artifact_id)
        return identity

    def resolve_root_link(marker):
        identity = expand_node(marker["artifact"])
        if identity["id"] != marker["original_identity_id"]:
            raise CompleteEnvelopeBridgeRejected(
                "logical-root wire address differs from its identity")
        return identity

    expanded = _expand_wire(root["body"]["packed_root"], resolve_root_link)
    body = root["body"]
    if (
            not isinstance(expanded, dict) or
            expanded.get("schema") != body["expanded_root_schema"]):
        raise CompleteEnvelopeBridgeRejected(
            "expanded logical root changed its schema")
    count, digest = _measure_exact(expanded)
    if (
            count != body["expanded_root_byte_count"] or
            digest != body["expanded_root_sha256"]):
        raise CompleteEnvelopeBridgeRejected(
            "expanded logical root differs from the packed exact bytes")
    return expanded


def validate_exact_roundtrip(original, resolved, root_reference):
    """Compare the complete canonical streams, never only their digests."""
    _validate_json_native(original)
    expanded = unpack_root_document(resolved, root_reference)
    if RECORD_ENGINE.iterative_canonical_compare(original, expanded) != 0:
        raise CompleteEnvelopeBridgeRejected(
            "complete-envelope logical roundtrip changed exact bytes")
    return expanded
