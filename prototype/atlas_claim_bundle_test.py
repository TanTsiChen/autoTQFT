"""Adversarial round-trip controls for canonical Atlas claim DAG packing."""

import copy

import jsonschema

import atlas_claim_bundle as BUNDLE
import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI
import kb_identity_v2 as K2


CLAIM_PROFILE = {
    "object_kind": "scientific_claim_record",
    "identity_profile": "scientific-claim-record-body@v1",
    "equivalence_ruleset": "exact-claim-record-body-equality@v1",
}


def rejects(action, label):
    try:
        action()
    except (ValueError, CI.IdentityCollisionError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid canonical claim bundle accepted: " + label)


def _identity(name, **payload):
    return CI.mint_identity(
        "autotqft.test.claim-bundle-node@v1", "TN",
        {"name": name, **payload})


def _synthetic_registered_record(
        name, root, document_schema="scientific-claim-record@v1"):
    """Mint a domain-valid ledger envelope for physical-codec tests only.

    Its payload deliberately is not a scientific claim body.  The bundle must
    preserve it exactly but must never claim to have scientifically validated
    it.
    """
    address_field, profile = BUNDLE._ITEM_PROFILES[document_schema]
    identity = BUNDLE._mint_registered_identity(
        profile,
        {
            "schema": profile["identity_profile"],
            "name": name,
            "root": K2.canonical_identity_reference(root),
        })
    return {
        "schema": document_schema,
        address_field: identity["id"],
        "canonical_identity": identity,
    }


def _remint_bundle(document):
    identity = BUNDLE._mint_registered_identity(
        BUNDLE.BUNDLE_PROFILE, document["canonical_identity"]["payload"])
    document["bundle_id"] = identity["id"]
    document["canonical_identity"] = identity
    return document


def main():
    old_sentinel_literal = {
        "schema": "atlas-bundle-identity-reference@v1",
        "id": "literal",
        "node": 0,
    }
    new_tag_literal = {
        "wire_type": BUNDLE.WIRE_NODE_TYPE,
        "id": "literal",
        "node": 0,
    }
    reserved_reference_literal = {
        "schema": K2.IDENTITY_REFERENCE_SCHEMA,
        "id": "literal",
        "canonical_identity": {"not": "an identity envelope"},
    }
    reserved_identity_literal = {
        "schema": CI.SCHEMA,
        "meaning": "ordinary exact-JSON data",
    }
    leaf = _identity(
        "leaf",
        exact=[None, False, True, 1, "one", old_sentinel_literal,
               new_tag_literal, reserved_reference_literal,
               reserved_identity_literal])
    left = _identity(
        "left", shared=K2.canonical_identity_reference(leaf))
    right = _identity(
        "right", shared=K2.canonical_identity_reference(leaf))
    root = _identity(
        "root",
        left=K2.canonical_identity_reference(left),
        right=K2.canonical_identity_reference(right))
    first = _synthetic_registered_record("first", root)
    second = _synthetic_registered_record("second", right)

    bundle = BUNDLE.pack_documents([first, second])
    assert BUNDLE.validate_physical_bundle(bundle) is bundle
    one_pass_roots, one_pass_items = (
        BUNDLE.validated_physical_documents(bundle))
    assert {row["claim_id"] for row in one_pass_roots} == {
        first["claim_id"], second["claim_id"]}
    assert {row["claim_id"] for row in one_pass_items} >= {
        first["claim_id"], second["claim_id"]}
    unpacked = BUNDLE.unpack_documents(bundle)
    assert unpacked == sorted(
        [first, second], key=lambda row: CI.canonical_json({
            "document_schema": row["schema"],
            "address_field": "claim_id",
            "item_id": row["claim_id"],
            "node": next(
                item["node"] for item in bundle["canonical_identity"][
                    "payload"]["root_index"]
                if item["item_id"] == row["claim_id"]),
        }))
    nodes = bundle["canonical_identity"]["payload"]["envelope_nodes"]
    assert len(nodes) == 6  # leaf, left, right, root, and two claim records
    assert sum(
        row["identity_id"] == leaf["id"] for row in nodes) == 1

    reversed_bundle = BUNDLE.pack_documents([second, first])
    assert reversed_bundle == bundle
    collided_buckets = BUNDLE.pack_documents(
        [first, second], _test_bucket_function=lambda _raw: "one-bucket")
    assert collided_buckets == bundle
    rejects(
        lambda: BUNDLE.pack_documents(
            [first, second],
            _test_address_function=lambda _identity: "forced-address"),
        "unequal full envelopes merged under one address")

    duplicate = copy.deepcopy(bundle)
    duplicate["canonical_identity"]["payload"]["root_index"].append(
        copy.deepcopy(duplicate["canonical_identity"]["payload"][
            "root_index"][0]))
    _remint_bundle(duplicate)
    rejects(
        lambda: BUNDLE.validate_physical_bundle(duplicate),
        "duplicate exactly-once item")

    missing_node = copy.deepcopy(bundle)
    missing_node["canonical_identity"]["payload"]["envelope_nodes"].pop()
    _remint_bundle(missing_node)
    rejects(
        lambda: BUNDLE.validate_physical_bundle(missing_node),
        "wire graph omitted a reachable envelope")

    tampered_wire = copy.deepcopy(bundle)
    packed = tampered_wire["canonical_identity"]["payload"][
        "envelope_nodes"][-1]["packed_identity"]
    # Find one bundle-local wire link without assuming a scientific payload path.
    def first_wire(value):
        if isinstance(value, dict):
            if value.get("wire_type") in {
                    BUNDLE.WIRE_REFERENCE_TYPE, BUNDLE.WIRE_NODE_TYPE}:
                return value
            for item in value.values():
                found = first_wire(item)
                if found is not None:
                    return found
        elif isinstance(value, list):
            for item in value:
                found = first_wire(item)
                if found is not None:
                    return found
        return None
    wire = first_wire(packed)
    assert wire is not None
    wire["id"] = "TN2-sha256-" + "0" * 64
    _remint_bundle(tampered_wire)
    rejects(
        lambda: BUNDLE.validate_physical_bundle(tampered_wire),
        "wire address changed without logical envelope change")

    cyclic = copy.deepcopy(bundle)
    node_row = next(
        row for row in cyclic["canonical_identity"]["payload"][
            "envelope_nodes"]
        if first_wire(row["packed_identity"]) is not None)
    cycle_wire = first_wire(node_row["packed_identity"])
    cycle_wire["node"] = node_row["ordinal"]
    cycle_wire["id"] = node_row["identity_id"]
    _remint_bundle(cyclic)
    rejects(
        lambda: BUNDLE.validate_physical_bundle(cyclic),
        "bundle-local wire graph cycle")

    body = copy.deepcopy(bundle["canonical_identity"]["payload"])
    body["activation"] = "released"
    promoted_identity = BUNDLE._mint_registered_identity(
        BUNDLE.BUNDLE_PROFILE, body)
    promoted = {
        "schema": BUNDLE.BUNDLE_SCHEMA,
        "bundle_id": promoted_identity["id"],
        "canonical_identity": promoted_identity,
    }
    rejects(
        lambda: BUNDLE.validate_physical_bundle(promoted),
        "proposal DAG pack self-released")

    # Shared-envelope growth is linear in the number of logical DAG nodes.
    prior = leaf
    for depth in range(8):
        prior = _identity(
            "diamond-%d" % depth,
            a=K2.canonical_identity_reference(prior),
            b=K2.canonical_identity_reference(prior))
    deep = _synthetic_registered_record("deep", prior)
    original_validator = RECORD_ENGINE.validate_identity_streaming
    validation_calls = {}

    def counted_validator(identity, *args, **kwargs):
        key = id(identity)
        validation_calls[key] = validation_calls.get(key, 0) + 1
        return original_validator(identity, *args, **kwargs)

    RECORD_ENGINE.validate_identity_streaming = counted_validator
    try:
        deep_bundle = BUNDLE.pack_documents([deep])
    finally:
        RECORD_ENGINE.validate_identity_streaming = original_validator
    assert validation_calls and max(validation_calls.values()) == 1
    assert len(deep_bundle["canonical_identity"]["payload"][
        "envelope_nodes"]) == 10
    assert len(CI.canonical_bytes(deep_bundle)) < len(CI.canonical_bytes(deep))
    assert BUNDLE.unpack_documents(deep_bundle) == [deep]

    # Every reachable CL/AS/AT is a logical item even when only a descendant
    # record is a declared physical root.
    parent = _synthetic_registered_record("parent", leaf)
    child = _synthetic_registered_record(
        "child", parent["canonical_identity"])
    nested_bundle = BUNDLE.pack_documents([child])
    nested_body = nested_bundle["canonical_identity"]["payload"]
    assert len(nested_body["root_index"]) == 1
    assert len(nested_body["logical_item_index"]) == 2
    assert {
        row["claim_id"] for row in BUNDLE.unpack_logical_items(nested_bundle)
    } == {parent["claim_id"], child["claim_id"]}

    mixed = BUNDLE.pack_documents([
        _synthetic_registered_record(
            "assessment", leaf, "scientific-assessment-record@v1"),
        _synthetic_registered_record(
            "attempt", leaf, "scientific-attempt-record@v1"),
    ])
    assert {
        row["schema"] for row in BUNDLE.unpack_logical_items(mixed)
    } == {
        "scientific-assessment-record@v1",
        "scientific-attempt-record@v1",
    }

    successor_schemas = [
        "scientific-subject-resolution-record@v1-candidate",
        "scientific-artifact-relation-record@v1-candidate",
        "scientific-subject-resolution-record@v2-candidate",
        "scientific-successor-assurance-bundle@v1-candidate",
        "scientific-successor-assurance-bundle@v2-candidate",
        "scientific-record-admission-receipt@v1-candidate",
        "scientific-record-admission-manifest@v1-candidate",
        "scientific-successor-claim-record@v1-candidate",
        "scientific-successor-claim-assurance-bundle@v1-candidate",
        "scientific-successor-record-admission-receipt@v2-candidate",
        "scientific-successor-record-admission-manifest@v2-candidate",
    ]
    successor_bundle = BUNDLE.pack_documents([
        _synthetic_registered_record(schema, leaf, schema)
        for schema in successor_schemas])
    assert {
        row["schema"]
        for row in BUNDLE.unpack_logical_items(successor_bundle)
    } == set(successor_schemas)

    changed_accounting = copy.deepcopy(nested_bundle)
    changed_accounting["canonical_identity"]["payload"][
        "logical_item_accounting_sha256"] = "0" * 64
    _remint_bundle(changed_accounting)
    rejects(
        lambda: BUNDLE.validate_physical_bundle(changed_accounting),
        "layout-neutral logical item accounting digest changed")

    # Public unpack is not a permissive partial decoder: an otherwise valid
    # but unreachable node fails the same fresh canonical-packing audit.
    unreachable = copy.deepcopy(bundle)
    extra = copy.deepcopy(unreachable["canonical_identity"]["payload"][
        "envelope_nodes"][0])
    extra["ordinal"] = len(unreachable["canonical_identity"]["payload"][
        "envelope_nodes"])
    unreachable["canonical_identity"]["payload"][
        "envelope_nodes"].append(extra)
    _remint_bundle(unreachable)
    rejects(
        lambda: BUNDLE.unpack_documents(unreachable),
        "public unpack ignored an unreachable physical node")

    # Persisted exact JSON has arrays, not Python-only tuple containers.
    tuple_identity = BUNDLE._mint_registered_identity(
        CLAIM_PROFILE,
        {
            "schema": "scientific-claim-record-body@v1",
            "name": "tuple",
            "python_only": (1, 2),
        })
    tuple_record = {
        "schema": "scientific-claim-record@v1",
        "claim_id": tuple_identity["id"],
        "canonical_identity": tuple_identity,
    }
    rejects(
        lambda: BUNDLE.pack_documents([tuple_record]),
        "Python tuple entered the persisted exact-JSON wire domain")

    cyclic_container_record = copy.deepcopy(first)
    cyclic_container = []
    cyclic_container.append(cyclic_container)
    cyclic_container_record["canonical_identity"]["payload"][
        "python_cycle"] = cyclic_container
    rejects(
        lambda: BUNDLE.pack_documents([cyclic_container_record]),
        "cyclic Python container entered the exact-JSON wire domain")

    shared_container = [1, 2]
    shared_identity = BUNDLE._mint_registered_identity(
        CLAIM_PROFILE,
        {
            "schema": "scientific-claim-record-body@v1",
            "name": "shared-container",
            "left": shared_container,
            "right": shared_container,
        })
    shared_record = {
        "schema": "scientific-claim-record@v1",
        "claim_id": shared_identity["id"],
        "canonical_identity": shared_identity,
    }
    assert BUNDLE.unpack_documents(
        BUNDLE.pack_documents([shared_record])) == [shared_record]

    print(
        "atlas_claim_bundle_test: exact logical round trip, deterministic "
        "DAG interning, tagged-wire literal safety, forced bucket/address "
        "collision controls, legacy/successor item accounting, closed public "
        "unpack, and proposal authority boundary pass")


if __name__ == "__main__":
    main()
