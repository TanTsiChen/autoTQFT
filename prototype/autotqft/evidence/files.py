"""Small filesystem primitives shared by retained-evidence writers."""

from __future__ import annotations

import os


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
