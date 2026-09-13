"""Proposal-only durable archive for an exact resolved artifact closure.

Objects are persisted before the manifest root.  Every target is created by
linking a fully written and fsynced staging inode without overwrite.  A stopped
transaction with no root is an incomplete non-verdict; exact retry fills or
reuses objects and publishes the root last.  Equal-address unequal-byte input
is durably quarantined and never selected by first/last-writer policy.
"""

import hashlib
import json
from functools import lru_cache
import os
import stat
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
import closed_artifact_closure as CLOSURE


RESULT_SCHEMA = "closed-artifact-durable-archive-result@v1-candidate"
QUARANTINE_SCHEMA = "closed-artifact-collision-quarantine@v1-candidate"
_LAYOUT_TAG = "autotqft-closed-artifact-archive-address@v1"
_HERE = os.path.dirname(os.path.abspath(__file__))
_RESULT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "closed_artifact_durable_archive_result_v1_candidate.schema.json")
_QUARANTINE_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "closed_artifact_collision_quarantine_v1_candidate.schema.json")


class DurableArchiveRejected(ValueError):
    """The requested durable closure operation failed closed."""


class DurableArchiveCollision(CI.IdentityCollisionError):
    """Conflicting exact bytes were retained in quarantine."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=2)
def _load_schema(path):
    with open(path, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def _layout_name(kind, address, suffix):
    digest = _sha256(CI.canonical_bytes([_LAYOUT_TAG, kind, address]))
    return digest + suffix


def _object_path(objects_directory, artifact_id):
    return os.path.join(
        objects_directory, _layout_name("artifact", artifact_id, ".bin"))


def _root_path(roots_directory, manifest_id):
    return os.path.join(
        roots_directory, _layout_name("manifest", manifest_id, ".json"))


def _fsync_directory(path):
    descriptor = os.open(
        path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _ensure_directory(path):
    path = os.path.abspath(path)
    if os.path.lexists(path):
        if os.path.islink(path) or not os.path.isdir(path):
            raise DurableArchiveRejected(
                "durable archive path is not a real directory")
        return path
    parent = os.path.dirname(path)
    if not parent or parent == path:
        raise DurableArchiveRejected(
            "durable archive directory has no safe parent")
    os.makedirs(parent, exist_ok=True)
    try:
        os.mkdir(path)
    except FileExistsError:
        if os.path.islink(path) or not os.path.isdir(path):
            raise DurableArchiveRejected(
                "durable archive path appeared as a non-directory")
    _fsync_directory(path)
    _fsync_directory(parent)
    return path


def _read_regular(path, label):
    try:
        metadata = os.lstat(path)
    except FileNotFoundError:
        raise
    if not stat.S_ISREG(metadata.st_mode):
        raise DurableArchiveRejected(label + " is not a regular file")
    with open(path, "rb") as handle:
        return handle.read()


def _write_new_fsynced(path, raw):
    with open(path, "xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())


def _quarantine_collision(
        quarantine_directory, kind, address, reason, byte_inputs):
    quarantine_directory = _ensure_directory(quarantine_directory)
    collision_directory = tempfile.mkdtemp(
        prefix="closed-artifact-collision-", dir=quarantine_directory)
    inputs = []
    for index, (role, raw) in enumerate(byte_inputs, start=1):
        if not isinstance(raw, bytes):
            raise DurableArchiveRejected(
                "collision quarantine input is not exact bytes")
        name = "input-%d.bin" % index
        _write_new_fsynced(os.path.join(collision_directory, name), raw)
        inputs.append({
            "role": role,
            "file": name,
            "sha256": _sha256(raw),
            "byte_count": len(raw),
        })
    manifest = {
        "schema": QUARANTINE_SCHEMA,
        "address_kind": kind,
        "address": address,
        "reason": reason,
        "inputs": inputs,
        "scientific_authority": False,
        "admission_authority": False,
        "product_writer_authority": False,
        "product_authority": False,
    }
    jsonschema.validate(manifest, _load_schema(_QUARANTINE_SCHEMA_PATH))
    _write_new_fsynced(
        os.path.join(collision_directory, "manifest.json"),
        CI.canonical_bytes(manifest))
    _fsync_directory(collision_directory)
    _fsync_directory(quarantine_directory)
    return os.path.basename(collision_directory)


def _raise_collision(
        quarantine_directory, kind, address, reason, byte_inputs):
    retained = _quarantine_collision(
        quarantine_directory, kind, address, reason, byte_inputs)
    raise DurableArchiveCollision(
        reason + "; exact inputs retained as " + retained)


def _publish_exact(path, raw, *, kind, address, quarantine_directory):
    """Atomically create one immutable address or prove exact idempotence."""
    if os.path.lexists(path):
        existing = _read_regular(path, "existing archive address")
        if existing != raw:
            _raise_collision(
                quarantine_directory, kind, address,
                "EXISTING_EQUAL_ADDRESS_HAS_DIFFERENT_BYTES",
                [("existing", existing), ("incoming", raw)])
        return False

    directory = os.path.dirname(path)
    descriptor, staged = tempfile.mkstemp(
        prefix=".closed-artifact-stage-", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(staged, path)
        except FileExistsError:
            existing = _read_regular(
                path, "concurrent archive address")
            if existing != raw:
                _raise_collision(
                    quarantine_directory, kind, address,
                    "CONCURRENT_EQUAL_ADDRESS_HAS_DIFFERENT_BYTES",
                    [("existing", existing), ("incoming", raw)])
            return False
        return True
    finally:
        try:
            os.unlink(staged)
        except FileNotFoundError:
            pass


def _publish_object(
        path, raw, *, artifact_id, quarantine_directory):
    return _publish_exact(
        path, raw, kind="artifact", address=artifact_id,
        quarantine_directory=quarantine_directory)


def _publish_root(
        path, raw, *, manifest_id, quarantine_directory):
    return _publish_exact(
        path, raw, kind="manifest", address=manifest_id,
        quarantine_directory=quarantine_directory)


def _validate_result(result):
    jsonschema.validate(result, _load_schema(_RESULT_SCHEMA_PATH))
    required = {
        "schema", "manifest_id", "artifact_count", "root_count",
        "objects_published", "objects_idempotent", "root_publication",
        "physical_closure_replayed", "category_algebra_recomputed",
        "archive_persistence_authority", "scientific_authority",
        "admission_authority", "product_writer_authority",
        "product_authority",
    }
    if (
            not isinstance(result, dict) or set(result) != required or
            result["schema"] != RESULT_SCHEMA or
            not isinstance(result["manifest_id"], str) or
            not all(isinstance(result[field], int) and result[field] >= 0
                    for field in (
                        "artifact_count", "root_count", "objects_published",
                        "objects_idempotent")) or
            result["objects_published"] + result["objects_idempotent"] !=
            result["artifact_count"] or
            result["root_publication"] not in {"PUBLISHED", "IDEMPOTENT"} or
            result["physical_closure_replayed"] is not True or
            result["category_algebra_recomputed"] is not False or
            result["archive_persistence_authority"] is not True or
            any(result[field] is not False for field in (
                "scientific_authority", "admission_authority",
                "product_writer_authority", "product_authority"))):
        raise DurableArchiveRejected("invalid durable archive result")
    return result


class DurableClosureArchiveSession:
    """Process-local persistence session for one compiled profile registry."""

    __slots__ = ("_registry", "_registry_id", "_sealed")

    def __init__(self, registry):
        if not isinstance(registry, CLOSURE.CompiledProfileRegistry):
            raise DurableArchiveRejected(
                "durable archive requires a compiled profile registry")
        object.__setattr__(self, "_registry", registry)
        object.__setattr__(
            self, "_registry_id", registry.document["registry_id"])
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("durable archive sessions are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("durable archive sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("durable archive sessions are process-local")

    @property
    def scientific_authority(self):
        return False

    @property
    def product_writer_authority(self):
        return False

    def _input_closure(self, resolved):
        if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
            raise DurableArchiveRejected(
                "durable archive input is not a resolved closure")
        manifest_raw = CI.canonical_bytes(resolved.manifest)
        assignments = tuple(
            (resolved.artifact_reference(artifact_id),
             resolved.artifact_bytes(artifact_id))
            for artifact_id in resolved.artifact_ids)
        replayed = CLOSURE.resolve_closure(
            manifest_raw, assignments, self._registry)
        if (
                replayed.manifest_id != resolved.manifest_id or
                replayed.root_ids != resolved.root_ids):
            raise DurableArchiveRejected(
                "durable archive input changed under fresh resolution")
        return replayed, manifest_raw, assignments

    def _layout(self, archive_directory, quarantine_directory):
        archive_directory = _ensure_directory(archive_directory)
        objects = _ensure_directory(os.path.join(archive_directory, "objects"))
        roots = _ensure_directory(os.path.join(archive_directory, "roots"))
        if quarantine_directory is None:
            quarantine_directory = os.path.join(
                os.path.dirname(archive_directory),
                os.path.basename(archive_directory) + "-quarantine")
        quarantine_directory = os.path.abspath(quarantine_directory)
        return archive_directory, objects, roots, quarantine_directory

    def _read_assignments(self, manifest, objects_directory):
        assignments = []
        for reference in manifest["body"]["artifact_index"]:
            artifact_id = reference["artifact_id"]
            path = _object_path(objects_directory, artifact_id)
            raw = _read_regular(path, "archived artifact")
            if (
                    reference["byte_count"] != len(raw) or
                    reference["sha256"] != _sha256(raw)):
                raise DurableArchiveRejected(
                    "archived artifact differs from its root reference")
            assignments.append((reference, raw))
        return tuple(assignments)

    def _load_from_layout(
            self, roots_directory, objects_directory, manifest_id):
        root_path = _root_path(roots_directory, manifest_id)
        root_raw = _read_regular(root_path, "archived manifest root")
        manifest = CLOSURE.loads_exact_closure_manifest(root_raw)
        if (
                manifest["manifest_id"] != manifest_id or
                manifest["body"]["profile_registry"]["artifact_id"] !=
                self._registry_id):
            raise DurableArchiveRejected(
                "archived manifest differs from the selected registry/root")
        assignments = self._read_assignments(manifest, objects_directory)
        return CLOSURE.resolve_closure(
            root_raw, assignments, self._registry)

    def load(self, archive_directory, manifest_id):
        archive = os.path.abspath(archive_directory)
        objects = os.path.join(archive, "objects")
        roots = os.path.join(archive, "roots")
        for path in (archive, objects, roots):
            if not os.path.isdir(path) or os.path.islink(path):
                raise DurableArchiveRejected(
                    "durable archive layout is unavailable")
        return self._load_from_layout(roots, objects, manifest_id)

    def archive(
            self, resolved, archive_directory, quarantine_directory=None):
        replayed, manifest_raw, assignments = self._input_closure(resolved)
        archive_directory, objects, roots, quarantine = self._layout(
            archive_directory, quarantine_directory)
        manifest_id = replayed.manifest_id
        root_path = _root_path(roots, manifest_id)
        expected_raw = {
            reference["artifact_id"]: raw for reference, raw in assignments}

        # A published root is authoritative only for this physical archive
        # transaction.  It must already flatten to the complete exact closure;
        # a missing/corrupt object cannot be silently repaired under it.
        if os.path.lexists(root_path):
            existing_root = _read_regular(
                root_path, "existing archived manifest root")
            if existing_root != manifest_raw:
                _raise_collision(
                    quarantine, "manifest", manifest_id,
                    "EXISTING_EQUAL_ROOT_ADDRESS_HAS_DIFFERENT_BYTES",
                    [("existing", existing_root), ("incoming", manifest_raw)])
            for artifact_id in sorted(expected_raw):
                path = _object_path(objects, artifact_id)
                if not os.path.lexists(path):
                    _raise_collision(
                        quarantine, "artifact", artifact_id,
                        "PUBLISHED_ROOT_IS_MISSING_REFERENCED_ARTIFACT",
                        [("published-root", existing_root),
                         ("expected-artifact", expected_raw[artifact_id])])
                existing = _read_regular(
                    path, "published-root archived artifact")
                if existing != expected_raw[artifact_id]:
                    _raise_collision(
                        quarantine, "artifact", artifact_id,
                        "PUBLISHED_ROOT_ARTIFACT_HAS_DIFFERENT_BYTES",
                        [("existing", existing),
                         ("incoming", expected_raw[artifact_id]),
                         ("published-root", existing_root)])
            try:
                loaded = self._load_from_layout(roots, objects, manifest_id)
            except (FileNotFoundError, DurableArchiveRejected, ValueError) as exc:
                _raise_collision(
                    quarantine, "manifest", manifest_id,
                    "PUBLISHED_ROOT_DOES_NOT_RESOLVE_COMPLETE_EXACT_CLOSURE",
                    [("published-root", existing_root),
                     ("incoming-root", manifest_raw),
                     ("diagnostic-code",
                      type(exc).__name__.encode("ascii"))])
            if loaded.root_ids != replayed.root_ids:
                raise DurableArchiveRejected(
                    "idempotent archive replay changed the root set")
            _fsync_directory(objects)
            _fsync_directory(roots)
            _fsync_directory(archive_directory)
            return _validate_result({
                "schema": RESULT_SCHEMA,
                "manifest_id": manifest_id,
                "artifact_count": len(assignments),
                "root_count": len(replayed.root_ids),
                "objects_published": 0,
                "objects_idempotent": len(assignments),
                "root_publication": "IDEMPOTENT",
                "physical_closure_replayed": True,
                "category_algebra_recomputed": False,
                "archive_persistence_authority": True,
                "scientific_authority": False,
                "admission_authority": False,
                "product_writer_authority": False,
                "product_authority": False,
            })

        # Complete every existing-address comparison before the first new
        # object is linked.  This prevents a known collision from leaving a
        # partially advanced transaction.
        missing = []
        idempotent = 0
        for artifact_id in sorted(expected_raw):
            path = _object_path(objects, artifact_id)
            if not os.path.lexists(path):
                missing.append(artifact_id)
                continue
            existing = _read_regular(path, "existing archived artifact")
            if existing != expected_raw[artifact_id]:
                _raise_collision(
                    quarantine, "artifact", artifact_id,
                    "EXISTING_EQUAL_ARTIFACT_ADDRESS_HAS_DIFFERENT_BYTES",
                    [("existing", existing),
                     ("incoming", expected_raw[artifact_id])])
            idempotent += 1

        published = 0
        for artifact_id in missing:
            path = _object_path(objects, artifact_id)
            created = _publish_object(
                path, expected_raw[artifact_id], artifact_id=artifact_id,
                quarantine_directory=quarantine)
            if created:
                published += 1
            else:
                idempotent += 1
        _fsync_directory(objects)

        # Replay from the persisted object files before making any root
        # visible.  This is structural/profile work only, never category
        # algebra or a scientific verdict.
        persisted_assignments = self._read_assignments(
            replayed.manifest, objects)
        physical = CLOSURE.resolve_closure(
            manifest_raw, persisted_assignments, self._registry)
        if physical.root_ids != replayed.root_ids:
            raise DurableArchiveRejected(
                "persisted object closure changed before root publication")

        root_created = _publish_root(
            root_path, manifest_raw, manifest_id=manifest_id,
            quarantine_directory=quarantine)
        _fsync_directory(roots)
        _fsync_directory(archive_directory)
        final = self._load_from_layout(roots, objects, manifest_id)
        if final.root_ids != replayed.root_ids:
            raise DurableArchiveRejected(
                "durable archive changed after root publication")
        return _validate_result({
            "schema": RESULT_SCHEMA,
            "manifest_id": manifest_id,
            "artifact_count": len(assignments),
            "root_count": len(replayed.root_ids),
            "objects_published": published,
            "objects_idempotent": idempotent,
            "root_publication": (
                "PUBLISHED" if root_created else "IDEMPOTENT"),
            "physical_closure_replayed": True,
            "category_algebra_recomputed": False,
            "archive_persistence_authority": True,
            "scientific_authority": False,
            "admission_authority": False,
            "product_writer_authority": False,
            "product_authority": False,
        })


def open_archive_session(registry):
    return DurableClosureArchiveSession(registry)
