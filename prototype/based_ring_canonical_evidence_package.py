"""Closed release-candidate package for based-ring canonical evidence.

The manifest binds portable logical member names and exact content.  The
operational package root is supplied separately and never enters scientific
identity.  This module validates package closure and byte availability only;
it does not parse a certificate, replay a proposition, mint an admission, or
grant writer/product authority.
"""

from contextlib import contextmanager
import errno
import hashlib
import json
import os
import stat

import jsonschema

import canonical_identity as CI


MANIFEST_SCHEMA = (
    "based-ring-canonicalization-evidence-package-manifest@candidate-v1")
MANIFEST_BODY_SCHEMA = (
    "based-ring-canonicalization-evidence-package-body@v1")
MANIFEST_DOMAIN = (
    "autotqft.evidence-package.based-ring-canonicalization@candidate-v1")
MANIFEST_NAMESPACE = "EP"
MANIFEST_AUTHORITY = "release_candidate_only_no_verdict_no_writer"
PACKAGE_PROFILE = "based-ring-canonicalization-lrat-e3-package@candidate-v1"
MEMBER_ADDRESSING = "safe-logical-basename-plus-sha256@v1"
DIGEST_ALGORITHM = "sha256"

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "based_ring_canonical_evidence_package_v1_candidate.schema.json")
_CHUNK_SIZE = 8 * 1024 * 1024

_MEMBER_SPECS = (
    {
        "role": "canonicalization_certificate",
        "logical_name": "certificate.json",
        "media_type": "application/vnd.autotqft.canonicalization+json",
        "encoding_profile": "autotqft-exact-json@v1",
    },
    {
        "role": "lex_minimality_cnf",
        "logical_name": "lex-minimality.cnf",
        "media_type": "application/dimacs",
        "encoding_profile": "dimacs-cnf-text@v1",
    },
    {
        "role": "lex_minimality_lrat",
        "logical_name": "lex-minimality.lrat",
        "media_type": "text/plain",
        "encoding_profile": "lrat-ascii-rup-only@v1",
    },
    {
        "role": "minimizer_completeness_cnf",
        "logical_name": "minimizer-completeness.cnf",
        "media_type": "application/dimacs",
        "encoding_profile": "dimacs-cnf-text@v1",
    },
    {
        "role": "minimizer_completeness_lrat",
        "logical_name": "minimizer-completeness.lrat",
        "media_type": "text/plain",
        "encoding_profile": "lrat-ascii-rup-only@v1",
    },
)
_SPECS_BY_ROLE = {row["role"]: row for row in _MEMBER_SPECS}
_SPECS_BY_NAME = {row["logical_name"]: row for row in _MEMBER_SPECS}


class PackageEvidenceRejected(ValueError):
    """A completed package validator rejected the supplied evidence."""


class PackageLocatorUnresolved(RuntimeError):
    """The operational locator could not complete; no evidence verdict."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _safe_logical_name(value):
    if (
            not isinstance(value, str) or not value or len(value) > 128 or
            value in {".", ".."} or value.startswith(".") or
            any(character not in
                "abcdefghijklmnopqrstuvwxyz0123456789._-"
                for character in value) or
            "/" in value or "\\" in value or ":" in value):
        raise PackageEvidenceRejected(
            "package member logical name is not a safe portable basename")
    return value


def _normalize_member_rows(rows):
    if not isinstance(rows, (list, tuple)):
        raise PackageEvidenceRejected("package members are not an array")
    if len(rows) != len(_MEMBER_SPECS):
        raise PackageEvidenceRejected(
            "package does not contain exactly the required member roles")
    normalized = []
    roles = set()
    names = set()
    for raw in rows:
        if not isinstance(raw, dict) or set(raw) != {
                "role", "logical_name", "media_type", "encoding_profile",
                "sha256", "byte_count"}:
            raise PackageEvidenceRejected(
                "package member binding has an invalid shape")
        role = raw["role"]
        spec = _SPECS_BY_ROLE.get(role)
        name = _safe_logical_name(raw["logical_name"])
        if spec is None or any(
                raw[field] != spec[field]
                for field in (
                    "logical_name", "media_type", "encoding_profile")):
            raise PackageEvidenceRejected(
                "package member differs from its required semantic role")
        if role in roles or name in names:
            raise PackageEvidenceRejected(
                "package contains a duplicate role or logical name")
        digest = raw["sha256"]
        byte_count = raw["byte_count"]
        if (
                not isinstance(digest, str) or len(digest) != 64 or
                any(character not in "0123456789abcdef"
                    for character in digest) or
                not _is_int(byte_count) or byte_count <= 0):
            raise PackageEvidenceRejected(
                "package member content binding is invalid")
        roles.add(role)
        names.add(name)
        normalized.append(_copy_exact(raw))
    if roles != set(_SPECS_BY_ROLE) or names != set(_SPECS_BY_NAME):
        raise PackageEvidenceRejected(
            "package member role/name closure is incomplete")
    return sorted(normalized, key=lambda row: row["role"])


def _manifest_body(rows):
    members = _normalize_member_rows(rows)
    return {
        "schema": MANIFEST_BODY_SCHEMA,
        "package_profile": PACKAGE_PROFILE,
        "digest_algorithm": DIGEST_ALGORITHM,
        "member_addressing": MEMBER_ADDRESSING,
        "required_roles": sorted(_SPECS_BY_ROLE),
        "member_count": len(members),
        "members": members,
        "operational_root_in_identity": False,
        "manifest_address_is_proof_verdict": False,
    }


def mint_manifest(rows):
    """Mint a non-authoritative manifest from exact member bindings."""
    identity = CI.mint_identity(
        MANIFEST_DOMAIN, MANIFEST_NAMESPACE, _manifest_body(rows))
    return {
        "schema": MANIFEST_SCHEMA,
        "authority": MANIFEST_AUTHORITY,
        "package_identity": identity,
        "released_authority": False,
        "product_authority": False,
    }


def validate_manifest(document):
    """Validate manifest shape, closure, and collision-safe identity."""
    try:
        document = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise PackageEvidenceRejected(
            "package manifest is not exact JSON") from exc
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    try:
        jsonschema.validate(document, schema)
    except jsonschema.ValidationError as exc:
        raise PackageEvidenceRejected(
            "package manifest does not satisfy its strict schema") from exc
    if (
            document["authority"] != MANIFEST_AUTHORITY or
            document["released_authority"] is not False or
            document["product_authority"] is not False):
        raise PackageEvidenceRejected(
            "package manifest acquired unsupported authority")
    identity = document["package_identity"]
    try:
        CI.validate_identity(
            identity, expected_domain=MANIFEST_DOMAIN,
            expected_namespace=MANIFEST_NAMESPACE)
    except ValueError as exc:
        raise PackageEvidenceRejected(
            "package identity does not validate") from exc
    expected = mint_manifest(identity["payload"]["members"])
    if (
            identity["payload"] != expected["package_identity"]["payload"] or
            not CI.compare_identity_for_write(
                identity, expected["package_identity"])):
        raise PackageEvidenceRejected(
            "package identity differs from the closed manifest semantics")
    return document


def _locator_primitives_available():
    return (
        hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY") and
        os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd and
        os.stat in os.supports_follow_symlinks)


@contextmanager
def _open_root(package_root):
    if not _locator_primitives_available():
        raise PackageLocatorUnresolved(
            "safe directory-relative no-follow locator is unavailable")
    root = os.fspath(package_root)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    try:
        descriptor = os.open(root, flags)
    except OSError as exc:
        raise PackageLocatorUnresolved(
            "operational evidence-package root is unavailable") from exc
    try:
        if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
            raise PackageLocatorUnresolved(
                "operational evidence-package root is not a directory")
        yield descriptor
    finally:
        os.close(descriptor)


def _open_member_descriptor(root_descriptor, logical_name):
    _safe_logical_name(logical_name)
    flags = os.O_RDONLY | os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    try:
        descriptor = os.open(
            logical_name, flags, dir_fd=root_descriptor)
    except FileNotFoundError as exc:
        raise PackageEvidenceRejected(
            "declared package member is missing") from exc
    except OSError as exc:
        if exc.errno in {errno.ELOOP, errno.EISDIR}:
            raise PackageEvidenceRejected(
                "declared package member is not a no-follow regular file") \
                from exc
        raise PackageLocatorUnresolved(
            "declared package member could not be opened") from exc
    metadata = os.fstat(descriptor)
    if not stat.S_ISREG(metadata.st_mode):
        os.close(descriptor)
        raise PackageEvidenceRejected(
            "declared package member is not a regular file")
    return descriptor, metadata


def _metadata_signature(metadata):
    return (
        metadata.st_dev, metadata.st_ino, metadata.st_mode,
        metadata.st_size, metadata.st_mtime_ns, metadata.st_ctime_ns)


def _stream_binding(handle):
    digest = hashlib.sha256()
    byte_count = 0
    try:
        while True:
            chunk = handle.read(_CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
            byte_count += len(chunk)
    except OSError as exc:
        raise PackageLocatorUnresolved(
            "package member could not be read to completion") from exc
    return digest.hexdigest(), byte_count


def _path_still_names_open_file(root_descriptor, name, opened_metadata):
    try:
        current = os.stat(
            name, dir_fd=root_descriptor, follow_symlinks=False)
    except FileNotFoundError as exc:
        raise PackageEvidenceRejected(
            "package member was removed during validation") from exc
    except OSError as exc:
        raise PackageLocatorUnresolved(
            "package member stability could not be checked") from exc
    if (
            not stat.S_ISREG(current.st_mode) or
            (current.st_dev, current.st_ino) !=
                (opened_metadata.st_dev, opened_metadata.st_ino)):
        raise PackageEvidenceRejected(
            "package member path was replaced during validation")


def _member_by_role(manifest, role):
    manifest = validate_manifest(manifest)
    matches = [
        row for row in manifest["package_identity"]["payload"]["members"]
        if row["role"] == role]
    if len(matches) != 1:
        raise PackageEvidenceRejected(
            "requested package role is not uniquely bound")
    return manifest, matches[0]


@contextmanager
def open_verified_member(manifest, package_root, role):
    """Yield one seekable member after streaming content verification.

    The descriptor and its current directory entry are checked again when the
    consumer exits.  The operational root and descriptor metadata are not
    persisted in the manifest or returned as scientific evidence.
    """
    _manifest, member = _member_by_role(manifest, role)
    with _open_root(package_root) as root_descriptor:
        descriptor, initial = _open_member_descriptor(
            root_descriptor, member["logical_name"])
        try:
            with os.fdopen(descriptor, "rb", closefd=False) as handle:
                digest, byte_count = _stream_binding(handle)
                if (
                        digest != member["sha256"] or
                        byte_count != member["byte_count"]):
                    raise PackageEvidenceRejected(
                        "package member differs from its manifest binding")
                after_digest = os.fstat(descriptor)
                if _metadata_signature(initial) != _metadata_signature(
                        after_digest):
                    raise PackageEvidenceRejected(
                        "package member changed while its digest was read")
                _path_still_names_open_file(
                    root_descriptor, member["logical_name"], initial)
                handle.seek(0)
                yield handle
                after_consumer = os.fstat(descriptor)
                if _metadata_signature(initial) != _metadata_signature(
                        after_consumer):
                    raise PackageEvidenceRejected(
                        "package member changed while it was consumed")
                _path_still_names_open_file(
                    root_descriptor, member["logical_name"], initial)
        finally:
            os.close(descriptor)


def validate_package_members(manifest, package_root):
    """Stream-validate every required member without returning local paths."""
    manifest = validate_manifest(manifest)
    rows = manifest["package_identity"]["payload"]["members"]
    for row in rows:
        with open_verified_member(manifest, package_root, row["role"]):
            pass
    return _copy_exact(rows)


def build_manifest(package_root):
    """Construct a proposal manifest by streaming the five fixed members."""
    rows = []
    with _open_root(package_root) as root_descriptor:
        for spec in _MEMBER_SPECS:
            descriptor, initial = _open_member_descriptor(
                root_descriptor, spec["logical_name"])
            try:
                with os.fdopen(descriptor, "rb", closefd=False) as handle:
                    digest, byte_count = _stream_binding(handle)
                after = os.fstat(descriptor)
                if _metadata_signature(initial) != _metadata_signature(after):
                    raise PackageEvidenceRejected(
                        "package member changed while manifest was built")
                _path_still_names_open_file(
                    root_descriptor, spec["logical_name"], initial)
            finally:
                os.close(descriptor)
            rows.append({
                **spec,
                "sha256": digest,
                "byte_count": byte_count,
            })
    return mint_manifest(rows)


def required_member_specs():
    return _copy_exact(list(_MEMBER_SPECS))
