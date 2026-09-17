"""Adversarial controls for the ADR 0040 CR-1 candidate boundary."""

import copy
from dataclasses import replace
import hashlib
from functools import partial
import json
import os
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
import closed_artifact_closure as CLOSURE
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import scalar_quotient as QUOTIENT


NODE_SCHEMA = "cr1-test-node@v1"
PROOF_SCHEMA = "cr1-test-opaque-proof@v1"


def rejects(action, label, expected=(ValueError, RuntimeError, TypeError)):
    try:
        action()
    except expected as exc:
        return exc
    raise AssertionError("invalid CR-1 closure accepted: " + label)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _node_document(name, dependencies):
    body = {
        "name": name,
        "dependencies": copy.deepcopy(dependencies),
    }
    node_id = "cr1-test-node-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-cr1-test-node@v1", body]))
    return {
        "schema": NODE_SCHEMA,
        "node_id": node_id,
        "body": body,
    }


def _node_assignment(name, dependencies):
    document = _node_document(name, dependencies)
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build(
        document["node_id"], NODE_SCHEMA, raw)
    return reference, raw, document


def _proof_assignment(name, raw):
    reference = REFERENCE.build(
        name, PROOF_SCHEMA, raw, media_type="text/plain")
    return reference, raw


def _profiles(counters, reverse=False):
    def node_validator(raw):
        counters["node_validate"] = counters.get("node_validate", 0) + 1
        document = CLOSURE.parse_canonical_exact_json(raw)
        if (not isinstance(document, dict) or
                set(document) != {"schema", "node_id", "body"} or
                document.get("schema") != NODE_SCHEMA or
                not isinstance(document.get("node_id"), str) or
                not isinstance(document.get("body"), dict) or
                set(document["body"]) != {"name", "dependencies"} or
                not isinstance(document["body"]["name"], str) or
                not isinstance(document["body"]["dependencies"], list)):
            raise ValueError("invalid CR-1 test node")
        for row in document["body"]["dependencies"]:
            if (not isinstance(row, dict) or
                    set(row) != {"role", "occurrence", "artifact"}):
                raise ValueError("invalid CR-1 test dependency")
            REFERENCE.validate(row["artifact"])
        expected = "cr1-test-node-sha256-" + _sha256(CI.canonical_bytes([
            "autotqft-cr1-test-node@v1", document["body"]]))
        if document["node_id"] != expected:
            raise ValueError("CR-1 test node internal identity changed")
        return document

    def node_dependencies(document):
        counters["node_extract"] = counters.get("node_extract", 0) + 1
        return [
            CLOSURE.DependencyOccurrence(
                role=row["role"], occurrence=row["occurrence"],
                reference=row["artifact"])
            for row in document["body"]["dependencies"]]

    def proof_validator(raw):
        counters["proof_validate"] = counters.get("proof_validate", 0) + 1
        if not isinstance(raw, bytes) or not raw.startswith(b"proof:"):
            raise ValueError("invalid opaque proof bytes")
        return raw

    def proof_dependencies(_raw):
        counters["proof_extract"] = counters.get("proof_extract", 0) + 1
        return ()

    node_rules = (
        ("child", (NODE_SCHEMA,)),
        ("evidence", (PROOF_SCHEMA,)),
    )
    if reverse:
        node_rules = tuple(reversed(node_rules))
    values = [
        CLOSURE.ArtifactProfile(
            artifact_schema=NODE_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile="cr1-test-node-identity@v1",
            dependency_extraction_profile="cr1-test-node-dependencies@v1",
            dependency_rules=node_rules,
            validator=node_validator,
            dependency_extractor=node_dependencies),
        CLOSURE.ArtifactProfile(
            artifact_schema=PROOF_SCHEMA,
            media_type="text/plain",
            byte_validation_profile="exact-opaque-bytes@v1",
            identity_validation_profile="cr1-test-external-identity@v1",
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=proof_validator,
            dependency_extractor=proof_dependencies),
    ]
    if reverse:
        values.reverse()
    return values


def _fixture(counters=None, reverse=False):
    if counters is None:
        counters = {}
    registry = CLOSURE.compile_candidate_profile_registry(
        _profiles(counters, reverse=reverse))

    proof_raw = b"proof:opaque-not-json"
    proof_left, _ = _proof_assignment("proof-left", proof_raw)
    proof_right, _ = _proof_assignment("proof-right", proof_raw)

    child, child_raw, _ = _node_assignment("child", [
        {
            "role": "evidence",
            "occurrence": "child_evidence",
            "artifact": proof_left,
        },
    ])
    root_a, root_a_raw, _ = _node_assignment("root-a", [
        {
            "role": "child",
            "occurrence": "child",
            "artifact": child,
        },
        {
            "role": "evidence",
            "occurrence": "direct_evidence",
            "artifact": proof_left,
        },
    ])
    root_b, root_b_raw, _ = _node_assignment("root-b", [
        {
            "role": "evidence",
            "occurrence": "independent_evidence",
            "artifact": proof_right,
        },
        {
            "role": "child",
            "occurrence": "shared_child",
            "artifact": child,
        },
    ])
    assignments = [
        (root_a, root_a_raw),
        (proof_left, proof_raw),
        (child, child_raw),
        (proof_right, proof_raw),
        (root_b, root_b_raw),
    ]
    roots = [root_a, root_b]
    if reverse:
        assignments.reverse()
        roots.reverse()
    manifest, complete_assignments = CLOSURE.build_closure_manifest(
        roots, assignments, registry)
    return {
        "registry": registry,
        "manifest": manifest,
        "manifest_raw": CI.canonical_bytes(manifest),
        "assignments": complete_assignments,
        "roots": roots,
        "root_a": root_a,
        "root_b": root_b,
        "child": child,
        "proof_left": proof_left,
        "proof_right": proof_right,
        "proof_raw": proof_raw,
        "counters": counters,
    }


def _remint_manifest(manifest, mutation):
    body = copy.deepcopy(manifest["body"])
    mutation(body)
    return CLOSURE._mint_manifest_document(body)


def _canonical_edges(body):
    body["dependency_occurrences"].sort(key=CLOSURE._edge_key)
    body["dependency_occurrence_count"] = len(
        body["dependency_occurrences"])


def main():
    counters = {}
    fixture = _fixture(counters)
    manifest = fixture["manifest"]
    body = manifest["body"]

    # The logical closure retains two equal-byte proof identities, every
    # occurrence, and two roots.  Physical byte equality erases no role.
    assert fixture["proof_left"]["sha256"] == fixture["proof_right"]["sha256"]
    assert fixture["proof_left"]["artifact_id"] != fixture["proof_right"][
        "artifact_id"]
    assert body["artifact_count"] == 6  # registry + 5 scientific artifacts
    assert body["dependency_occurrence_count"] == 5
    assert len({
        (row["dependent_artifact_id"], row["occurrence"])
        for row in body["dependency_occurrences"]}) == 5
    assert body["scientific_authority"] is False
    assert body["category_identity_authority"] is False
    assert body["writer_authority"] is False
    assert body["product_authority"] is False

    # Input order, profile order, and dependency-rule order have no manifest
    # identity effect.
    reverse_fixture = _fixture({}, reverse=True)
    assert reverse_fixture["manifest_raw"] == fixture["manifest_raw"]
    assert reverse_fixture["assignments"] == fixture["assignments"]

    # One resolver validates each distinct artifact once.  A second resolver
    # repeats the checks and cannot consume the first process-local cache.
    counters.clear()
    resolved = CLOSURE.resolve_closure(
        fixture["manifest_raw"], fixture["assignments"], fixture["registry"])
    assert counters == {
        "node_validate": 3,
        "node_extract": 3,
        "proof_validate": 2,
        "proof_extract": 2,
    }
    assert resolved.manifest_id == manifest["manifest_id"]
    assert resolved.root_ids == tuple(body["roots"])
    assert resolved.artifact_bytes(
        fixture["proof_left"]["artifact_id"]) == fixture["proof_raw"]
    assert resolved.artifact_reference(
        fixture["proof_right"]["artifact_id"]) == fixture["proof_right"]
    assert resolved.scientific_authority is False
    assert resolved.independent_evidence is False
    root_id = resolved.root_ids[0]
    document = resolved.artifact_document(root_id)
    original = CI.canonical_bytes(document)
    document.clear()
    assert CI.canonical_bytes(resolved.artifact_document(root_id)) == original
    rejects(lambda: resolved.artifact_document(fixture["proof_left"]["artifact_id"]),
            "opaque member decoded as JSON", CLOSURE.ArtifactClosureRejected)
    assert counters == {"node_validate": 3, "node_extract": 3,
                        "proof_validate": 2, "proof_extract": 2}

    CLOSURE.resolve_closure(
        fixture["manifest_raw"], fixture["assignments"], fixture["registry"])
    assert counters == {
        "node_validate": 6,
        "node_extract": 6,
        "proof_validate": 4,
        "proof_extract": 4,
    }

    # The atomic build+resolve path validates the exact immutable transaction
    # once.  A later explicit resolver remains fresh and repeats all checks.
    scientific_assignments = tuple(
        assignment for assignment in fixture["assignments"]
        if assignment[0]["artifact_id"] != fixture["registry"].reference[
            "artifact_id"])
    counters.clear()
    atomic_resolved, atomic_assignments = (
        CLOSURE.build_and_resolve_closure(
            fixture["roots"], scientific_assignments,
            fixture["registry"]))
    assert counters == {
        "node_validate": 3,
        "node_extract": 3,
        "proof_validate": 2,
        "proof_extract": 2,
    }
    assert atomic_resolved.manifest_id == fixture["manifest"]["manifest_id"]
    assert atomic_assignments == fixture["assignments"]
    CLOSURE.resolve_closure(
        CI.canonical_bytes(atomic_resolved.manifest), atomic_assignments,
        fixture["registry"])
    assert counters == {
        "node_validate": 6,
        "node_extract": 6,
        "proof_validate": 4,
        "proof_extract": 4,
    }
    # Copying immutable transaction data does not create a validity proof.
    # Public reads/publication still consume the full recorded/raw inputs.
    assert copy.copy(resolved).manifest == resolved.manifest
    assert copy.copy(fixture["registry"]).raw == fixture["registry"].raw

    def mutate_registry_profile_map():
        fixture["registry"]._profiles[NODE_SCHEMA] = None

    def mutate_registry_descriptor():
        fixture["registry"]._descriptors[NODE_SCHEMA][
            "dependency_rules"] = ()

    def mutate_resolved_bytes():
        resolved._artifact_bytes[
            fixture["proof_left"]["artifact_id"]] = b"proof:replacement"

    rejects(
        mutate_registry_profile_map,
        "mutable compiled profile map", TypeError)
    rejects(
        mutate_registry_descriptor,
        "mutable compiled profile descriptor", TypeError)
    rejects(
        lambda: setattr(fixture["registry"], "_raw", b"replacement"),
        "replaceable compiled registry state", AttributeError)
    rejects(
        mutate_resolved_bytes,
        "mutable resolved artifact bytes", TypeError)
    rejects(
        lambda: setattr(resolved, "_manifest_id", "replacement"),
        "replaceable resolved closure state", AttributeError)

    # Missing, corrupt, extra, and duplicate assignments never publish a root
    # or create a scientific verdict.
    missing = tuple(
        assignment for assignment in fixture["assignments"]
        if assignment[0]["artifact_id"] !=
        fixture["proof_right"]["artifact_id"])
    rejects(
        lambda: CLOSURE.resolve_closure(
            fixture["manifest_raw"], missing, fixture["registry"]),
        "missing exact bytes", CLOSURE.ArtifactClosureUnresolved)

    corrupt = list(fixture["assignments"])
    corrupt_index = next(
        index for index, assignment in enumerate(corrupt)
        if assignment[0]["artifact_id"] ==
        fixture["proof_right"]["artifact_id"])
    corrupt[corrupt_index] = (corrupt[corrupt_index][0], b"proof:corrupt")
    rejects(
        lambda: CLOSURE.resolve_closure(
            fixture["manifest_raw"], corrupt, fixture["registry"]),
        "corrupt exact bytes", CLOSURE.ArtifactClosureUnresolved)

    extra_reference, extra_raw = _proof_assignment(
        "unmanifested-proof", b"proof:extra")
    rejects(
        lambda: CLOSURE.resolve_closure(
            fixture["manifest_raw"],
            fixture["assignments"] + ((extra_reference, extra_raw),),
            fixture["registry"]),
        "unmanifested extra artifact", CLOSURE.ArtifactClosureRejected)
    rejects(
        lambda: CLOSURE.resolve_closure(
            fixture["manifest_raw"],
            fixture["assignments"] + (fixture["assignments"][1],),
            fixture["registry"]),
        "duplicate artifact assignment", CLOSURE.ArtifactClosureRejected)

    # Equal-address unequal-byte collisions retain both immutable byte inputs
    # in the exception and explicitly deny root publication.
    collision_reference = REFERENCE.build(
        fixture["proof_left"]["artifact_id"], PROOF_SCHEMA,
        b"proof:collision", media_type="text/plain")
    collision = rejects(
        lambda: CLOSURE.resolve_closure(
            fixture["manifest_raw"],
            fixture["assignments"] + (
                (collision_reference, b"proof:collision"),),
            fixture["registry"]),
        "equal-address unequal-byte collision",
        CLOSURE.ArtifactIdentityCollision)
    assert collision.first_bytes == fixture["proof_raw"]
    assert collision.second_bytes == b"proof:collision"
    assert collision.publishable_root is False
    assert collision.scientific_verdict is None

    # A manifest graph is an accounting projection of validated artifacts, not
    # a second caller-controlled source of dependency semantics.
    edge_to_remove = next(
        edge for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] == fixture["root_a"]["artifact_id"]
        and edge["occurrence"] == "direct_evidence")

    def remove_redundantly_reachable_edge(value):
        value["dependency_occurrences"].remove(edge_to_remove)
        _canonical_edges(value)

    missing_edge = _remint_manifest(
        manifest, remove_redundantly_reachable_edge)
    CLOSURE.validate_closure_manifest(missing_edge)
    rejects(
        lambda: CLOSURE.resolve_closure(
            CI.canonical_bytes(missing_edge), fixture["assignments"],
            fixture["registry"]),
        "manifest omitted an artifact-declared occurrence",
        CLOSURE.ArtifactClosureRejected)

    def add_cycle(value):
        value["dependency_occurrences"].append({
            "dependent_artifact_id": fixture["child"]["artifact_id"],
            "occurrence": "cycle",
            "role": "child",
            "dependency_artifact_id": fixture["root_a"]["artifact_id"],
        })
        _canonical_edges(value)

    cyclic = _remint_manifest(manifest, add_cycle)
    rejects(
        lambda: CLOSURE.validate_closure_manifest(cyclic),
        "cyclic dependency graph", CLOSURE.ArtifactClosureRejected)

    # Closure depth is a data property, not a Python recursion-limit bound.
    chain_length = 2000
    chain_ids = ["long-chain-%04d" % index for index in range(chain_length)]
    long_body = {
        "profile_registry": {"artifact_id": "long-chain-registry"},
        "roots": [chain_ids[0]],
        "artifact_index": [
            {"artifact_id": "long-chain-registry"},
        ] + [{"artifact_id": artifact_id} for artifact_id in chain_ids],
        "dependency_occurrences": [
            {
                "dependent_artifact_id": chain_ids[index],
                "occurrence": "next",
                "role": "child",
                "dependency_artifact_id": chain_ids[index + 1],
            }
            for index in range(chain_length - 1)],
    }
    CLOSURE._validate_graph(long_body)

    def add_unreachable(value):
        value["artifact_index"].append(extra_reference)
        value["artifact_index"].sort(key=lambda row: row["artifact_id"])
        value["artifact_count"] = len(value["artifact_index"])

    unreachable = _remint_manifest(manifest, add_unreachable)
    rejects(
        lambda: CLOSURE.validate_closure_manifest(unreachable),
        "unreachable extra artifact", CLOSURE.ArtifactClosureRejected)

    def repeat_occurrence(value):
        repeated = copy.deepcopy(value["dependency_occurrences"][0])
        repeated["dependency_artifact_id"] = fixture["proof_right"][
            "artifact_id"]
        value["dependency_occurrences"].append(repeated)
        _canonical_edges(value)

    duplicate_occurrence = _remint_manifest(manifest, repeat_occurrence)
    rejects(
        lambda: CLOSURE.validate_closure_manifest(duplicate_occurrence),
        "duplicate dependency occurrence", CLOSURE.ArtifactClosureRejected)

    def reverse_artifact_index(value):
        value["artifact_index"].reverse()

    noncanonical_index = _remint_manifest(manifest, reverse_artifact_index)
    rejects(
        lambda: CLOSURE.validate_closure_manifest(noncanonical_index),
        "noncanonical artifact order", CLOSURE.ArtifactClosureRejected)

    # Profile-specific validation accepts opaque non-JSON proof bytes while
    # exact-JSON profiles reject noncanonical spelling, duplicate keys, wrong
    # internal identities, unknown schemas, media changes, and mistyped roles.
    leaf, _leaf_raw, leaf_document = _node_assignment("leaf", [])
    pretty_raw = json.dumps(leaf_document, indent=2).encode("utf-8")
    pretty_reference = REFERENCE.build(
        leaf["artifact_id"], NODE_SCHEMA, pretty_raw)
    rejects(
        lambda: CLOSURE.build_closure_manifest(
            [pretty_reference], [(pretty_reference, pretty_raw)],
            fixture["registry"]),
        "noncanonical exact-JSON artifact", CLOSURE.ArtifactClosureRejected)

    canonical_leaf_raw = CI.canonical_bytes(leaf_document)
    duplicate_key_raw = (
        b'{"schema":"cr1-test-node@v1",' + canonical_leaf_raw[1:])
    duplicate_key_reference = REFERENCE.build(
        leaf["artifact_id"], NODE_SCHEMA, duplicate_key_raw)
    rejects(
        lambda: CLOSURE.build_closure_manifest(
            [duplicate_key_reference],
            [(duplicate_key_reference, duplicate_key_raw)],
            fixture["registry"]),
        "duplicate exact-JSON key", CLOSURE.ArtifactClosureRejected)

    changed_identity = copy.deepcopy(leaf_document)
    changed_identity["body"]["name"] = "changed-with-stale-id"
    changed_raw = CI.canonical_bytes(changed_identity)
    changed_reference = REFERENCE.build(
        leaf["artifact_id"], NODE_SCHEMA, changed_raw)
    rejects(
        lambda: CLOSURE.build_closure_manifest(
            [changed_reference], [(changed_reference, changed_raw)],
            fixture["registry"]),
        "outer digest with stale internal identity",
        CLOSURE.ArtifactClosureRejected)

    wrong_media = REFERENCE.build(
        leaf["artifact_id"], NODE_SCHEMA, canonical_leaf_raw,
        media_type="text/plain")
    rejects(
        lambda: CLOSURE.build_closure_manifest(
            [wrong_media], [(wrong_media, canonical_leaf_raw)],
            fixture["registry"]),
        "profile media substitution", CLOSURE.ArtifactClosureRejected)

    unknown_reference = REFERENCE.build(
        "unknown-artifact", "unknown-artifact@v1", b"proof:unknown",
        media_type="text/plain")
    unsupported = rejects(
        lambda: CLOSURE.build_closure_manifest(
            [unknown_reference],
            [(unknown_reference, b"proof:unknown")],
            fixture["registry"]),
        "unknown artifact profile", CLOSURE.ArtifactProfileUnsupported)
    assert unsupported.artifact_schema == "unknown-artifact@v1"
    assert unsupported.media_type == "text/plain"
    assert unsupported.publishable_root is False
    assert unsupported.scientific_verdict is None

    mistyped, mistyped_raw, _ = _node_assignment("mistyped", [{
        "role": "child",
        "occurrence": "wrong_target",
        "artifact": fixture["proof_left"],
    }])
    rejects(
        lambda: CLOSURE.build_closure_manifest(
            [mistyped], [
                (mistyped, mistyped_raw),
                (fixture["proof_left"], fixture["proof_raw"]),
            ], fixture["registry"]),
        "mistyped dependency target", CLOSURE.ArtifactClosureRejected)

    repeated, repeated_raw, _ = _node_assignment("repeated", [
        {
            "role": "evidence",
            "occurrence": "same_slot",
            "artifact": fixture["proof_left"],
        },
        {
            "role": "evidence",
            "occurrence": "same_slot",
            "artifact": fixture["proof_right"],
        },
    ])
    rejects(
        lambda: CLOSURE.build_closure_manifest(
            [repeated], [
                (repeated, repeated_raw),
                (fixture["proof_left"], fixture["proof_raw"]),
                (fixture["proof_right"], fixture["proof_raw"]),
            ], fixture["registry"]),
        "artifact repeated a semantic occurrence",
        CLOSURE.ArtifactClosureRejected)

    # Detached or noncanonical manifest bytes remain structural data only and
    # cannot resolve a closure.
    pretty_manifest = json.dumps(manifest, indent=2).encode("utf-8")
    rejects(
        lambda: CLOSURE.loads_exact_closure_manifest(pretty_manifest),
        "noncanonical manifest bytes", CLOSURE.ArtifactClosureRejected)
    duplicate_manifest_key = (
        b'{"schema":"closed-artifact-closure-manifest@v1-candidate",' +
        fixture["manifest_raw"][1:])
    rejects(
        lambda: CLOSURE.loads_exact_closure_manifest(duplicate_manifest_key),
        "duplicate manifest key", CLOSURE.ArtifactClosureRejected)

    assert CLOSURE.manifest_reference(manifest)["artifact_id"] == manifest[
        "manifest_id"]
    print("closed artifact closure tests: PASS")


class SimulatedCrash(RuntimeError):
    pass


def archive_quotient_fixture(candidate, directory, *, kind):
    """Use the ordinary archive for a complete untrusted quotient candidate."""
    assert kind in {"fusion", "braiding"}
    raw = CI.canonical_bytes(candidate)
    reference = REFERENCE.build(
        candidate["candidate_id"], candidate["schema"], raw)
    profile = CLOSURE.ArtifactProfile(
        artifact_schema=QUOTIENT.CANDIDATE_SCHEMAS[kind],
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            kind + "-quotient-candidate-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "external-capability-dependencies-rebound-by-quotient-executor@v1"),
        dependency_rules=(), validator=lambda raw: QUOTIENT.loads_candidate(kind, raw),
        dependency_extractor=lambda _document: ())
    registry = CLOSURE.compile_candidate_profile_registry((profile,))
    result, _ = CLOSURE.publish_archive(
        [reference], [(reference, raw)], registry, directory)
    assert result["root_publication"] == "PUBLISHED"
    assert result["scientific_authority"] is False
    return registry, result["manifest_id"], reference


def _root_files(archive):
    roots = os.path.join(archive, "roots")
    if not os.path.isdir(roots):
        return []
    return sorted(name for name in os.listdir(roots) if not name.startswith("."))


def _object_files(archive):
    objects = os.path.join(archive, "objects")
    if not os.path.isdir(objects):
        return []
    return sorted(name for name in os.listdir(objects) if not name.startswith("."))


def _quarantine_manifests(quarantine):
    if not os.path.isdir(quarantine):
        return []
    documents = []
    for name in sorted(os.listdir(quarantine)):
        path = os.path.join(quarantine, name, "manifest.json")
        if not os.path.isfile(path):
            continue
        raw = open(path, "rb").read()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        assert CI.canonical_bytes(document) == raw
        documents.append((os.path.dirname(path), document))
    return documents


def check_archive():
    fixture = _fixture({})
    registry = fixture["registry"]
    resolved = CLOSURE.resolve_closure(
        fixture["manifest_raw"], fixture["assignments"], registry)
    supplied = tuple((ref, raw) for ref, raw in fixture["assignments"]
        if ref["artifact_id"] != registry.reference["artifact_id"])
    publish = partial(CLOSURE.publish_archive, fixture["roots"], supplied, registry)
    load = partial(CLOSURE.load_archive, registry=registry)

    # Publication checks raw inputs once, including an idempotent retry.
    # Later reads repeat every profile/graph check; no session caches proof.
    with tempfile.TemporaryDirectory() as archive:
        for operation in (
                lambda: publish(archive),
                lambda: publish(archive),
                lambda: load(archive, resolved.manifest_id)):
            fixture["counters"].clear()
            operation()
            assert fixture["counters"] == {
                "node_validate": 3, "node_extract": 3,
                "proof_validate": 2, "proof_extract": 2}

        # One fresh archive read checks its complete manifest once and each
        # physical payload once, then interprets every profile/dependency.
        # No root/version cache is reused by the next public read.
        with patch.object(CLOSURE, "loads_exact_closure_manifest",
                          wraps=CLOSURE.loads_exact_closure_manifest) as parse, \
                patch.object(CLOSURE, "_sha256", wraps=CLOSURE._sha256) as digest:
            for count in (1, 2):
                assert load(archive, resolved.manifest_id).manifest == resolved.manifest
                assert parse.call_count == count
                # Root address, complete manifest body, and one address plus
                # one raw-content digest for every physical object.
                assert digest.call_count == count * (2 + 2 * len(resolved.artifact_ids))

    # Every publication consumes raw materials, never a caller-supplied seal.
    # Missing, corrupt and contradictory inputs fail before a layout appears.
    for assignments in (
            supplied[:-1],
            ((supplied[0][0], b"corrupt"), *supplied[1:]),
            (*supplied, (supplied[0][0], b"conflicting"))):
        with tempfile.TemporaryDirectory() as parent:
            output = os.path.join(parent, "absent")
            rejects(lambda: CLOSURE.publish_archive(
                fixture["roots"], assignments, registry, output), "bad publication input")
            assert not os.path.exists(output)

    # Exhaustion in either profile operation stays operational, not a verdict
    # that the supplied evidence is wrong; it leaves no published layout.
    for operation in ("validator", "dependency_extractor"):
        def exhausted(_value):
            raise MemoryError("profile exhausted its memory")
        profiles = _profiles({})
        profiles[0] = replace(profiles[0], **{operation: exhausted})
        limited = CLOSURE.compile_candidate_profile_registry(profiles)
        with tempfile.TemporaryDirectory() as parent:
            output = os.path.join(parent, "absent")
            rejects(lambda: CLOSURE.publish_archive(
                fixture["roots"], supplied, limited, output),
                "exhaustion classified as rejection", expected=(MemoryError,))
            assert not os.path.exists(output)

    # Equality is an actual disk check, not trust in a successful write call.
    # Both pre-root and post-root changes still prevent a successful return.
    for phase in ("_publish_object", "_publish_root"):
        with tempfile.TemporaryDirectory() as archive:
            original = getattr(CLOSURE, phase)
            def corrupt(*args, **kwargs):
                result = original(*args, **kwargs)
                target = (args[0] if phase == "_publish_object" else
                          CLOSURE._object_path(os.path.join(archive, "objects"), resolved.artifact_ids[0]))
                with open(target, "wb") as handle:
                    handle.write(b"changed-after-write")
                return result
            with patch.object(CLOSURE, phase, side_effect=corrupt):
                rejects(lambda: publish(archive), "changed persisted bytes")
            assert bool(_root_files(archive)) == (phase == "_publish_root")

    # Objects are linked first, the root is linked last, physical bytes are
    # replayed, and an exact retry is fully idempotent.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        quarantine = os.path.join(temporary, "quarantine")
        events = []
        real_object = CLOSURE._publish_object
        real_root = CLOSURE._publish_root

        def traced_object(*args, **kwargs):
            result = real_object(*args, **kwargs)
            events.append(("object", kwargs["artifact_id"]))
            return result

        def traced_root(*args, **kwargs):
            events.append(("root", kwargs["manifest_id"]))
            return real_root(*args, **kwargs)

        CLOSURE._publish_object = traced_object
        CLOSURE._publish_root = traced_root
        try:
            first, snapshot = publish(archive, quarantine)
        finally:
            CLOSURE._publish_object = real_object
            CLOSURE._publish_root = real_root
        assert first["objects_published"] == first["artifact_count"]
        assert first["objects_idempotent"] == 0
        assert first["root_publication"] == "PUBLISHED"
        assert first["physical_closure_replayed"] is True
        assert first["category_algebra_recomputed"] is False
        assert first["archive_persistence_authority"] is True
        assert first["scientific_authority"] is False
        assert first["product_writer_authority"] is False
        assert events[-1][0] == "root"
        assert all(role == "object" for role, _address in events[:-1])
        assert len(_root_files(archive)) == 1
        assert len(_object_files(archive)) == first["artifact_count"]
        # Only the schema definition is reused; every result is still checked.
        with patch.object(CLOSURE.jsonschema.Draft202012Validator, "check_schema",
                          side_effect=AssertionError("schema definition rechecked")):
            assert CLOSURE._validate_result(first) == first
            for key in first:
                for value in (None, False, True, -1, 0, 1, 1.0, "", [], {}):
                    changed = dict(first, **{key: value})
                    try:
                        checked = CLOSURE._validate_result(changed)
                    except (CLOSURE.DurableArchiveRejected, CLOSURE.jsonschema.ValidationError):
                        continue
                    assert checked == changed and type(value) is type(first[key])

        loaded = load(archive, resolved.manifest_id)
        assert loaded.root_ids == snapshot.root_ids == resolved.root_ids
        assert loaded.manifest == snapshot.manifest == resolved.manifest
        for artifact_id in resolved.artifact_ids:
            assert loaded.artifact_reference(artifact_id) == (
                resolved.artifact_reference(artifact_id))
            assert loaded.artifact_bytes(artifact_id) == (
                resolved.artifact_bytes(artifact_id))
        repeated, _ = publish(archive, quarantine)
        assert repeated["objects_published"] == 0
        assert repeated["objects_idempotent"] == repeated["artifact_count"]
        assert repeated["root_publication"] == "IDEMPOTENT"
        assert _quarantine_manifests(quarantine) == []

    # A process stop after one durable object leaves no root.  Exact retry
    # reuses that object, completes the closure, and publishes the root.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        real_object = CLOSURE._publish_object
        calls = []

        def crash_after_first(*args, **kwargs):
            result = real_object(*args, **kwargs)
            calls.append(kwargs["artifact_id"])
            if len(calls) == 1:
                raise SimulatedCrash("after first object")
            return result

        CLOSURE._publish_object = crash_after_first
        try:
            rejects(
                lambda: publish(archive),
                "mid-object crash published a root",
                expected=(SimulatedCrash,))
        finally:
            CLOSURE._publish_object = real_object
        assert _root_files(archive) == []
        assert len(_object_files(archive)) == 1
        resumed, _ = publish(archive)
        assert resumed["objects_idempotent"] >= 1
        assert resumed["root_publication"] == "PUBLISHED"

    # A stop after all objects and physical replay but before root publication
    # also leaves no closed transaction; retry publishes only the root.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        real_root = CLOSURE._publish_root

        def crash_before_root(*_args, **_kwargs):
            raise SimulatedCrash("before root")

        CLOSURE._publish_root = crash_before_root
        try:
            rejects(
                lambda: publish(archive),
                "pre-root crash published a root",
                expected=(SimulatedCrash,))
        finally:
            CLOSURE._publish_root = real_root
        assert _root_files(archive) == []
        assert len(_object_files(archive)) == len(resolved.artifact_ids)
        resumed, _ = publish(archive)
        assert resumed["objects_published"] == 0
        assert resumed["objects_idempotent"] == resumed["artifact_count"]
        assert resumed["root_publication"] == "PUBLISHED"

    # A stop after the root link but before its directory fsync returns no
    # success.  Exact retry revalidates the complete published closure, fsyncs
    # the directories, and reports idempotence.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        real_fsync = CLOSURE.EVIDENCE_FILES.fsync_directory
        failed = []

        def crash_before_root_directory_fsync(path):
            if (
                    os.path.basename(path) == "roots" and
                    _root_files(archive) and not failed):
                failed.append(True)
                raise SimulatedCrash("before root-directory fsync")
            return real_fsync(path)

        CLOSURE.EVIDENCE_FILES.fsync_directory = crash_before_root_directory_fsync
        try:
            rejects(
                lambda: publish(archive),
                "root-link crash returned success",
                expected=(SimulatedCrash,))
        finally:
            CLOSURE.EVIDENCE_FILES.fsync_directory = real_fsync
        assert len(_root_files(archive)) == 1
        resumed, _ = publish(archive)
        assert resumed["root_publication"] == "IDEMPOTENT"
        assert resumed["objects_idempotent"] == resumed["artifact_count"]

    # An existing object at the same address with unequal bytes is preserved
    # together with the incoming bytes; no root is published.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        objects = os.path.join(archive, "objects")
        os.makedirs(objects)
        quarantine = os.path.join(temporary, "quarantine")
        artifact_id = resolved.artifact_ids[0]
        incoming = resolved.artifact_bytes(artifact_id)
        conflicting = b"forced-existing-object-collision"
        object_path = CLOSURE._object_path(objects, artifact_id)
        with open(object_path, "wb") as handle:
            handle.write(conflicting)
        rejects(
            lambda: publish(archive, quarantine),
            "unequal object address",
            expected=(CLOSURE.DurableArchiveCollision,))
        assert _root_files(archive) == []
        manifests = _quarantine_manifests(quarantine)
        assert len(manifests) == 1
        collision_directory, manifest = manifests[0]
        assert manifest["address_kind"] == "artifact"
        assert manifest["address"] == artifact_id
        assert manifest["scientific_authority"] is False
        assert manifest["product_writer_authority"] is False
        assert [row["role"] for row in manifest["inputs"]] == [
            "existing", "incoming"]
        retained = [
            open(os.path.join(collision_directory, row["file"]), "rb").read()
            for row in manifest["inputs"]]
        assert retained == [conflicting, incoming]
        assert [row["sha256"] for row in manifest["inputs"]] == [
            hashlib.sha256(raw).hexdigest() for raw in retained]

    # A conflicting root is rejected before any incoming object is linked.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        roots = os.path.join(archive, "roots")
        os.makedirs(roots)
        quarantine = os.path.join(temporary, "quarantine")
        root_path = CLOSURE._root_path(roots, resolved.manifest_id)
        with open(root_path, "wb") as handle:
            handle.write(b"forced-existing-root-collision")
        rejects(
            lambda: publish(archive, quarantine),
            "unequal root address",
            expected=(CLOSURE.DurableArchiveCollision,))
        assert _object_files(archive) == []
        manifests = _quarantine_manifests(quarantine)
        assert len(manifests) == 1
        assert manifests[0][1]["address_kind"] == "manifest"

    # A previously published root with a missing member is corruption, not a
    # repair opportunity or an idempotent success.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        quarantine = os.path.join(temporary, "quarantine")
        publish(archive, quarantine)
        artifact_id = resolved.artifact_ids[0]
        os.unlink(CLOSURE._object_path(
            os.path.join(archive, "objects"), artifact_id))
        rejects(
            lambda: publish(archive, quarantine),
            "published incomplete root",
            expected=(CLOSURE.DurableArchiveCollision,))
        assert len(_root_files(archive)) == 1
        manifests = _quarantine_manifests(quarantine)
        assert len(manifests) == 1
        assert manifests[0][1]["reason"] == (
            "PUBLISHED_ROOT_IS_MISSING_REFERENCED_ARTIFACT")
        assert [row["role"] for row in manifests[0][1]["inputs"]] == [
            "published-root", "expected-artifact"]

    # Read-only load of an absent archive does not create a physical layout.
    with tempfile.TemporaryDirectory() as temporary:
        absent = os.path.join(temporary, "absent")
        rejects(
            lambda: load(absent, resolved.manifest_id),
            "absent read created an archive")
        assert not os.path.exists(absent)

    print(
        "closed artifact persistence: root-last publication, exact "
        "physical replay, retry idempotence, mid-object/pre-root/root-fsync "
        "crash recovery, unequal-byte quarantine, published-root corruption "
        "rejection, and no-scientific/product-writer authority passed")


if __name__ == "__main__":
    main()
    check_archive()
