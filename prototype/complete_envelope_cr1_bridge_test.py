"""Adversarial exact-roundtrip controls for the CR-1 envelope bridge."""

import copy

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import complete_envelope_cr1_bridge as BRIDGE
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, TypeError, CI.IdentityCollisionError,
            jsonschema.ValidationError):
        return
    raise AssertionError("complete-envelope bridge accepted " + label)


def _identity(name, **payload):
    return CI.mint_identity(
        "autotqft.test.complete-envelope@v1", "CE",
        {"name": name, **payload})


def _root_document(order="ordinary"):
    leaf = _identity("leaf", exact=[None, False, True, 1, "one"])
    left = _identity(
        "left", shared=K2.canonical_identity_reference(leaf))
    right = _identity(
        "right", shared=K2.canonical_identity_reference(leaf))
    root = _identity(
        "root",
        left=K2.canonical_identity_reference(left),
        right=K2.canonical_identity_reference(right))
    values = [
        ("schema", "synthetic-complete-envelope-root@v1"),
        ("primary", root),
        ("repeated_references", [
            K2.canonical_identity_reference(leaf),
            K2.canonical_identity_reference(leaf),
        ]),
        ("reserved_literals", [
            {
                "schema": K2.IDENTITY_REFERENCE_SCHEMA,
                "id": "not-an-identity",
                "canonical_identity": {"invalid": True},
            },
            {
                "wire_type": BRIDGE.WIRE_IDENTITY,
                "occurrence": "identity-00000000",
                "original_identity_id": "literal",
                "artifact": {"literal": True},
            },
        ]),
    ]
    if order == "reversed":
        values.reverse()
    return dict(values)


def _registry():
    return CLOSURE.compile_candidate_profile_registry(
        BRIDGE.artifact_profiles())


def _resolved(graph, registry):
    return CLOSURE.build_and_resolve_closure(
        [graph.root_reference], graph.assignments, registry)


def _root_assignment(graph):
    return next(
        (reference, raw) for reference, raw in graph.assignments
        if reference["artifact_schema"] == BRIDGE.ROOT_SCHEMA)


def _node_assignments(graph):
    return [
        (reference, raw) for reference, raw in graph.assignments
        if reference["artifact_schema"] == BRIDGE.IDENTITY_NODE_SCHEMA]


def _first_links(wire):
    links = []

    def visit(value):
        if value["wire_type"] in {
                BRIDGE.WIRE_IDENTITY, BRIDGE.WIRE_IDENTITY_REFERENCE}:
            links.append(value)
        elif value["wire_type"] == BRIDGE.WIRE_ARRAY:
            for item in value["items"]:
                visit(item)
        elif value["wire_type"] == BRIDGE.WIRE_OBJECT:
            for member in value["members"]:
                visit(member["value"])

    visit(wire)
    return links


def _remint_root(document):
    return BRIDGE._mint_root(copy.deepcopy(document["body"]))


def main():
    original = _root_document()
    graph = BRIDGE.pack_root_document(
        original, root_profile="synthetic-complete-envelope-differential@v1")
    assert graph.identity_count == 4
    assert graph.identity_occurrence_count == 7
    assert graph.scientific_authority is False
    assert graph.independent_evidence is False
    assert len(graph.assignments) == 5

    registry = _registry()
    resolved, canonical_assignments = _resolved(graph, registry)
    expanded = BRIDGE.validate_exact_roundtrip(
        original, resolved, graph.root_reference)
    assert expanded == original
    assert expanded["reserved_literals"] == original["reserved_literals"]
    assert resolved.scientific_authority is False
    assert resolved.independent_evidence is False

    manifest = resolved.manifest
    schemas = [
        row["artifact_schema"] for row in manifest["body"]["artifact_index"]]
    assert schemas.count(BRIDGE.IDENTITY_NODE_SCHEMA) == 4
    assert schemas.count(BRIDGE.ROOT_SCHEMA) == 1
    assert manifest["body"]["dependency_occurrence_count"] == 7
    assert manifest["body"]["artifact_count"] == 6  # five artifacts + registry
    assert all(
        edge["role"] in {"identity_dependency", "root_identity"}
        for edge in manifest["body"]["dependency_occurrences"])

    # A fresh resolver gets only canonical manifest/artifact bytes.  It still
    # reconstructs the exact complete logical stream and receives no authority.
    fresh = CLOSURE.resolve_closure(
        CI.canonical_bytes(manifest), canonical_assignments, registry)
    BRIDGE.validate_exact_roundtrip(original, fresh, graph.root_reference)

    reversed_graph = BRIDGE.pack_root_document(
        _root_document("reversed"),
        root_profile="synthetic-complete-envelope-differential@v1")
    assert reversed_graph.root_reference == graph.root_reference
    assert reversed_graph.assignments == graph.assignments

    rejects(
        lambda: BRIDGE.pack_root_document(
            original,
            root_profile="synthetic-complete-envelope-differential@v1",
            _test_address_function=lambda _identity: "forced-address"),
        "unequal complete identities under one logical address")
    rejects(
        lambda: BRIDGE.pack_root_document(
            {"schema": "no-identities@v1", "value": 1},
            root_profile="synthetic-complete-envelope-differential@v1"),
        "a root with no complete identity")
    cyclic = {"schema": "cyclic-root@v1"}
    cyclic["self"] = cyclic
    rejects(
        lambda: BRIDGE.pack_root_document(
            cyclic,
            root_profile="synthetic-complete-envelope-differential@v1"),
        "a cyclic exact-JSON container")
    rejects(lambda: copy.copy(graph), "a copyable process-local pack result")

    root_reference, root_raw = _root_assignment(graph)
    root_document = BRIDGE.loads_logical_root(root_raw)
    root_links = _first_links(root_document["body"]["packed_root"])
    assert len(root_links) == 3

    root_alias = copy.deepcopy(root_reference)
    root_alias["artifact_id"] = "complete-envelope-root-alias"
    root_alias_resolved, _assignments = CLOSURE.build_and_resolve_closure(
        [root_alias], _node_assignments(graph) + [(root_alias, root_raw)],
        registry)
    rejects(
        lambda: BRIDGE.unpack_root_document(root_alias_resolved, root_alias),
        "a logical root stored under an alias instead of its content address")

    single_graph = BRIDGE.pack_root_document(
        {
            "schema": "synthetic-complete-envelope-single@v1",
            "identity": _identity("single"),
        },
        root_profile="synthetic-complete-envelope-differential@v1")
    single_node_reference, single_node_raw = _node_assignments(single_graph)[0]
    single_root_reference, single_root_raw = _root_assignment(single_graph)
    single_root = BRIDGE.loads_logical_root(single_root_raw)
    single_node_alias = copy.deepcopy(single_node_reference)
    single_node_alias["artifact_id"] = "complete-envelope-node-alias"
    _first_links(single_root["body"]["packed_root"])[0]["artifact"] = (
        single_node_alias)
    single_root = _remint_root(single_root)
    single_root_reference, single_root_raw = BRIDGE._artifact_reference(
        single_root)
    node_alias_resolved, _assignments = CLOSURE.build_and_resolve_closure(
        [single_root_reference],
        [(single_node_alias, single_node_raw),
         (single_root_reference, single_root_raw)],
        registry)
    rejects(
        lambda: BRIDGE.unpack_root_document(
            node_alias_resolved, single_root_reference),
        "an identity node stored under an alias instead of its content "
        "address")

    duplicate_occurrence = copy.deepcopy(root_document)
    duplicate_links = _first_links(
        duplicate_occurrence["body"]["packed_root"])
    duplicate_links[1]["occurrence"] = duplicate_links[0]["occurrence"]
    duplicate_occurrence = _remint_root(duplicate_occurrence)
    rejects(
        lambda: BRIDGE.validate_logical_root(duplicate_occurrence),
        "a duplicate dependency occurrence")

    mistyped = copy.deepcopy(root_document)
    _first_links(mistyped["body"]["packed_root"])[0]["artifact"][
        "artifact_schema"] = BRIDGE.ROOT_SCHEMA
    mistyped = _remint_root(mistyped)
    rejects(
        lambda: BRIDGE.validate_logical_root(mistyped),
        "a mistyped identity dependency")

    promoted = copy.deepcopy(root_document)
    promoted["body"]["scientific_authority"] = True
    promoted = _remint_root(promoted)
    rejects(
        lambda: BRIDGE.validate_logical_root(promoted),
        "self-granted scientific authority")

    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [graph.root_reference],
            [
                assignment for assignment in graph.assignments
                if assignment[0]["artifact_id"] !=
                    root_links[0]["artifact"]["artifact_id"]
            ],
            registry),
        "a missing identity-node assignment")
    rejects(
        lambda: BRIDGE.loads_logical_root(root_raw + b"\n"),
        "noncanonical root bytes")

    # The transport root commits an expected expanded digest for integrity,
    # but exact stream comparison remains the differential authority.  A
    # self-consistent transport document with a false expected digest can enter
    # structural closure and must fail during logical reconstruction.
    false_digest = copy.deepcopy(root_document)
    false_digest["body"]["expanded_root_sha256"] = "0" * 64
    false_digest = _remint_root(false_digest)
    false_reference, false_raw = BRIDGE._artifact_reference(false_digest)
    false_resolved, _assignments = CLOSURE.build_and_resolve_closure(
        [false_reference],
        _node_assignments(graph) + [(false_reference, false_raw)], registry)
    rejects(
        lambda: BRIDGE.unpack_root_document(
            false_resolved, false_reference),
        "an expanded logical value that differs from its committed bytes")

    # Equal artifact addresses with unequal bytes remain a CR-1 collision,
    # independent of the bridge's logical-identity collision control.
    first_node = _node_assignments(graph)[0]
    unequal_raw = first_node[1] + b" "
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [root_reference],
            list(graph.assignments) + [(first_node[0], unequal_raw)], registry),
        "equal artifact IDs carrying unequal exact bytes")

    print(
        "complete_envelope_cr1_bridge_test: each distinct complete identity is "
        "stored once, every identity/reference occurrence is retained, exact "
        "logical bytes roundtrip through fresh CR-1 resolution, malformed/"
        "missing/mistyped/colliding inputs fail closed, and no scientific or "
        "product authority leaked")


if __name__ == "__main__":
    main()
