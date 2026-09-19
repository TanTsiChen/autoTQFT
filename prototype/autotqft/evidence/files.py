"""Small filesystem primitives shared by retained-evidence writers."""

from __future__ import annotations

import os
import stat
import hashlib
import tempfile

from autotqft.evidence import exact_json as CI


GUARDED_REPOSITORY_ROOTS = (
    "kb", "rings", "symmetry", "prototype/fixtures", "tasks",
)


def _within(parent, child):
    try:
        return os.path.commonpath((parent, child)) == parent
    except ValueError:
        return False


def resolve_output_path(path, repo, label):
    """Resolve an evidence output without crossing protected state trees."""
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    repo_direct = os.path.abspath(repo)
    repo_resolved = os.path.realpath(repo)
    for relative in GUARDED_REPOSITORY_ROOTS:
        for guarded in {
                os.path.abspath(os.path.join(repo_direct, relative)),
                os.path.realpath(os.path.join(repo_resolved, relative))}:
            if _within(guarded, direct) or _within(guarded, resolved):
                raise ValueError(label + " cannot enter guarded scientific state")
    if _within(repo_direct, direct):
        expected = os.path.join(
            repo_resolved, os.path.relpath(direct, repo_direct))
        if resolved != expected:
            raise ValueError(label + " may not traverse a repository symlink")
    return direct, resolved


def write_bytes_new(path, raw):
    """Create one new file, write all frozen bytes, and fsync the file."""
    if not isinstance(raw, bytes):
        raise TypeError("retained evidence must be frozen bytes")
    with open(path, "xb", buffering=0) as handle:
        offset = 0
        while offset < len(raw):
            written = handle.write(raw[offset:])
            if not written:
                raise OSError("retained-evidence write made no progress")
            offset += written
        os.fsync(handle.fileno())
    return raw


def fsync_directory(path):
    """Flush one directory after publishing or renaming its children."""
    descriptor = os.open(
        os.fspath(path), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def read_regular(path, label="retained evidence"):
    """Read a stable ordinary file, refusing symlinks and special leaves."""
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError(label + " is not a regular file")
    raw = path.read_bytes()
    after = path.lstat()
    if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError(label + " changed during read")
    return raw


def raise_identity_collision(quarantine_directory, address, reason, byte_inputs):
    """Preserve the conflicting input bytes, then refuse the affected write."""
    os.makedirs(quarantine_directory, exist_ok=True)
    collision_directory = tempfile.mkdtemp(
        prefix="identity-collision-", dir=quarantine_directory)
    inputs = []
    for index, (role, raw) in enumerate(byte_inputs, start=1):
        if not isinstance(raw, bytes):
            raise ValueError("collision quarantine input must be exact bytes")
        filename = "input-%d.bin" % index
        write_bytes_new(os.path.join(collision_directory, filename), raw)
        inputs.append({"role": role, "file": filename,
                       "sha256": hashlib.sha256(raw).hexdigest(), "size_bytes": len(raw)})
    manifest = {"schema": "canonical-identity-collision@v1", "address": address,
                "reason": reason, "inputs": inputs}
    write_bytes_new(os.path.join(collision_directory, "manifest.json"), CI.canonical_bytes(manifest))
    fsync_directory(collision_directory)
    fsync_directory(quarantine_directory)
    raise CI.IdentityCollisionError(
        "%s; preserved as %s" % (reason, os.path.basename(collision_directory)))
