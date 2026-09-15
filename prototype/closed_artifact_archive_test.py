"""Crash, idempotence, and quarantine controls for the CR-1 archive."""

import hashlib
import os
import pickle
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.identity import scalar_quotient as QUOTIENT
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import closed_artifact_closure_test as FIX


class SimulatedCrash(RuntimeError):
    pass


def rejects(action, label, expected=(ValueError, RuntimeError, TypeError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("invalid durable archive accepted: " + label)


def _resolved_fixture():
    fixture = FIX._fixture({})
    resolved = CLOSURE.resolve_closure(
        fixture["manifest_raw"], fixture["assignments"], fixture["registry"])
    return fixture, resolved, ARCHIVE.open_archive_session(fixture["registry"])


def archive_quotient_fixture(candidate, directory, *, kind):
    """Use the ordinary archive for a complete untrusted quotient candidate."""
    assert kind in {"fusion", "braiding"}
    raw = CI.canonical_bytes(candidate)
    reference = REFERENCE.build(candidate["candidate_id"], candidate["schema"], raw)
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
    resolved, _ = CLOSURE.build_and_resolve_closure(
        [reference], [(reference, raw)], registry)
    session = ARCHIVE.open_archive_session(registry)
    result = session.archive(resolved, directory)
    assert result["root_publication"] == "PUBLISHED"
    return session, result["manifest_id"], reference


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


def main():
    fixture, resolved, session = _resolved_fixture()
    assert session.scientific_authority is False
    assert session.product_writer_authority is False
    rejects(lambda: pickle.dumps(session), "serialized archive session")

    # Objects are linked first, the root is linked last, physical bytes are
    # replayed, and an exact retry is fully idempotent.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        quarantine = os.path.join(temporary, "quarantine")
        events = []
        real_object = ARCHIVE._publish_object
        real_root = ARCHIVE._publish_root

        def traced_object(*args, **kwargs):
            result = real_object(*args, **kwargs)
            events.append(("object", kwargs["artifact_id"]))
            return result

        def traced_root(*args, **kwargs):
            events.append(("root", kwargs["manifest_id"]))
            return real_root(*args, **kwargs)

        ARCHIVE._publish_object = traced_object
        ARCHIVE._publish_root = traced_root
        try:
            first = session.archive(resolved, archive, quarantine)
        finally:
            ARCHIVE._publish_object = real_object
            ARCHIVE._publish_root = real_root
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
        with patch.object(ARCHIVE.jsonschema.Draft202012Validator, "check_schema",
                          side_effect=AssertionError("schema definition rechecked")):
            assert ARCHIVE._validate_result(first) == first
            for key in first:
                for value in (None, False, True, -1, 0, 1, 1.0, "", [], {}):
                    changed = dict(first, **{key: value})
                    try:
                        checked = ARCHIVE._validate_result(changed)
                    except (ARCHIVE.DurableArchiveRejected, ARCHIVE.jsonschema.ValidationError):
                        continue
                    assert checked == changed and type(value) is type(first[key])

        loaded = session.load(archive, resolved.manifest_id)
        assert loaded.root_ids == resolved.root_ids
        for artifact_id in resolved.artifact_ids:
            assert loaded.artifact_reference(artifact_id) == (
                resolved.artifact_reference(artifact_id))
            assert loaded.artifact_bytes(artifact_id) == (
                resolved.artifact_bytes(artifact_id))
        repeated = session.archive(resolved, archive, quarantine)
        assert repeated["objects_published"] == 0
        assert repeated["objects_idempotent"] == repeated["artifact_count"]
        assert repeated["root_publication"] == "IDEMPOTENT"
        assert _quarantine_manifests(quarantine) == []

    # A process stop after one durable object leaves no root.  Exact retry
    # reuses that object, completes the closure, and publishes the root.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        real_object = ARCHIVE._publish_object
        calls = []

        def crash_after_first(*args, **kwargs):
            result = real_object(*args, **kwargs)
            calls.append(kwargs["artifact_id"])
            if len(calls) == 1:
                raise SimulatedCrash("after first object")
            return result

        ARCHIVE._publish_object = crash_after_first
        try:
            rejects(
                lambda: session.archive(resolved, archive),
                "mid-object crash published a root",
                expected=(SimulatedCrash,))
        finally:
            ARCHIVE._publish_object = real_object
        assert _root_files(archive) == []
        assert len(_object_files(archive)) == 1
        resumed = session.archive(resolved, archive)
        assert resumed["objects_idempotent"] >= 1
        assert resumed["root_publication"] == "PUBLISHED"

    # A stop after all objects and physical replay but before root publication
    # also leaves no closed transaction; retry publishes only the root.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        real_root = ARCHIVE._publish_root

        def crash_before_root(*_args, **_kwargs):
            raise SimulatedCrash("before root")

        ARCHIVE._publish_root = crash_before_root
        try:
            rejects(
                lambda: session.archive(resolved, archive),
                "pre-root crash published a root",
                expected=(SimulatedCrash,))
        finally:
            ARCHIVE._publish_root = real_root
        assert _root_files(archive) == []
        assert len(_object_files(archive)) == len(resolved.artifact_ids)
        resumed = session.archive(resolved, archive)
        assert resumed["objects_published"] == 0
        assert resumed["objects_idempotent"] == resumed["artifact_count"]
        assert resumed["root_publication"] == "PUBLISHED"

    # A stop after the root link but before its directory fsync returns no
    # success.  Exact retry revalidates the complete published closure, fsyncs
    # the directories, and reports idempotence.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        real_fsync = ARCHIVE._fsync_directory
        failed = []

        def crash_before_root_directory_fsync(path):
            if (
                    os.path.basename(path) == "roots" and
                    _root_files(archive) and not failed):
                failed.append(True)
                raise SimulatedCrash("before root-directory fsync")
            return real_fsync(path)

        ARCHIVE._fsync_directory = crash_before_root_directory_fsync
        try:
            rejects(
                lambda: session.archive(resolved, archive),
                "root-link crash returned success",
                expected=(SimulatedCrash,))
        finally:
            ARCHIVE._fsync_directory = real_fsync
        assert len(_root_files(archive)) == 1
        resumed = session.archive(resolved, archive)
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
        object_path = ARCHIVE._object_path(objects, artifact_id)
        with open(object_path, "wb") as handle:
            handle.write(conflicting)
        rejects(
            lambda: session.archive(resolved, archive, quarantine),
            "unequal object address",
            expected=(ARCHIVE.DurableArchiveCollision,))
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
        root_path = ARCHIVE._root_path(roots, resolved.manifest_id)
        with open(root_path, "wb") as handle:
            handle.write(b"forced-existing-root-collision")
        rejects(
            lambda: session.archive(resolved, archive, quarantine),
            "unequal root address",
            expected=(ARCHIVE.DurableArchiveCollision,))
        assert _object_files(archive) == []
        manifests = _quarantine_manifests(quarantine)
        assert len(manifests) == 1
        assert manifests[0][1]["address_kind"] == "manifest"

    # A previously published root with a missing member is corruption, not a
    # repair opportunity or an idempotent success.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        quarantine = os.path.join(temporary, "quarantine")
        session.archive(resolved, archive, quarantine)
        artifact_id = resolved.artifact_ids[0]
        os.unlink(ARCHIVE._object_path(
            os.path.join(archive, "objects"), artifact_id))
        rejects(
            lambda: session.archive(resolved, archive, quarantine),
            "published incomplete root",
            expected=(ARCHIVE.DurableArchiveCollision,))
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
            lambda: session.load(absent, resolved.manifest_id),
            "absent read created an archive")
        assert not os.path.exists(absent)

    print(
        "closed_artifact_archive_test: root-last durable publication, exact "
        "physical replay, retry idempotence, mid-object/pre-root/root-fsync "
        "crash recovery, unequal-byte quarantine, published-root corruption "
        "rejection, and no-scientific/product-writer authority passed")


if __name__ == "__main__":
    main()
