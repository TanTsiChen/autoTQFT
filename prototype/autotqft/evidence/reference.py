"""Path-free content binding for exact scientific artifacts."""

from __future__ import annotations

import hashlib
import re

from autotqft.evidence import exact_json as CI


SCHEMA = "scientific-artifact-reference@v1"
_ARTIFACT_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@/-]*$")
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_MEDIA_TYPE = re.compile(
    r"^[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class ArtifactReferenceRejected(ValueError):
    """An artifact reference is malformed or does not bind exact bytes."""


def copy_exact(value):
    """Return a detached value in the admitted exact-JSON language."""
    return CI.loads_exact_json(CI.canonical_json(value))


def validate(reference):
    required = {
        "schema", "artifact_id", "artifact_schema", "media_type",
        "byte_count", "sha256",
    }
    if not isinstance(reference, dict) or set(reference) != required:
        raise ArtifactReferenceRejected("invalid path-free artifact reference")
    if (
            reference["schema"] != SCHEMA or
            not isinstance(reference["artifact_id"], str) or
            not _ARTIFACT_ID.fullmatch(reference["artifact_id"]) or
            not isinstance(reference["artifact_schema"], str) or
            not _PROFILE.fullmatch(reference["artifact_schema"]) or
            not isinstance(reference["media_type"], str) or
            not _MEDIA_TYPE.fullmatch(reference["media_type"]) or
            isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] < 0 or
            not isinstance(reference["sha256"], str) or
            not _SHA256.fullmatch(reference["sha256"])):
        raise ArtifactReferenceRejected("invalid artifact reference field")
    return reference


def build(artifact_id, artifact_schema, raw, media_type="application/json"):
    """Bind one identifier and schema to immutable exact bytes."""
    if not isinstance(raw, bytes):
        raise ArtifactReferenceRejected("artifact reference requires exact bytes")
    return validate({
        "schema": SCHEMA,
        "artifact_id": artifact_id,
        "artifact_schema": artifact_schema,
        "media_type": media_type,
        "byte_count": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
    })
