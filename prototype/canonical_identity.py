"""Proposal-only collision-safe canonical scientific identities.

The digest is an address, never an equality oracle.  Every identity retains
the exact canonical payload, and a writer must compare canonical envelope
bytes before treating an equal identifier as idempotent.  An equal
identifier with different bytes is quarantined.

This module implements ADR 0023's proposed ``canonical-identity@v1``
contract. It does not authorize a spine or validity-event migration. The
exact-JSON codec is shared with the live evidence owner. The unused
staging batch publisher is retired; exact comparison and collision
evidence preservation remain separate from product publication.
"""

import hashlib
import os
import re
import tempfile

from autotqft.evidence.exact_json import canonical_bytes, canonical_json, loads_exact_json


SCHEMA = "canonical-identity@v1"
PROTOCOL = "autotqft-canonical-identity@v1"
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
COLLISION_SCHEMA = "canonical-identity-collision@v1"

_DOMAIN = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_NAMESPACE = re.compile(r"^[A-Z][A-Z0-9]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class IdentityCollisionError(ValueError):
    """An authoritative identifier names two different canonical envelopes."""


def _identity_digest(envelope):
    """The proposal's digest primitive.

    Tests replace this private function to exercise the logically possible
    equal-digest/different-content path.  Persisted quarantine hashes always
    use ordinary SHA-256 and are not routed through this injection point.
    """
    return hashlib.sha256(envelope).hexdigest()


def iter_canonical_bytes(value):
    """Yield exact canonical bytes without a Python-recursive traversal.

    This is a proposal primitive for large DAG-aware validators.  The shared exact-JSON
    codec defines scalar encoding; recursive/iterative and independent native
    controls qualify the complete byte contract.  Container cycles are rejected;
    shared acyclic containers retain ordinary exact-JSON value semantics.
    """
    stack = [("value", value)]
    active = set()
    while stack:
        operation, item = stack.pop()
        if operation == "raw":
            yield item
            continue
        if operation == "exit":
            active.remove(item)
            continue

        if item is None:
            yield b"null"
        elif isinstance(item, bool):
            yield b"true" if item else b"false"
        elif isinstance(item, int):
            yield str(item).encode("ascii")
        elif isinstance(item, str):
            yield canonical_json(item).encode("utf-8")
        elif isinstance(item, (list, tuple)):
            address = id(item)
            if address in active:
                raise ValueError("canonical identity value contains a cycle")
            active.add(address)
            stack.append(("exit", address))
            stack.append(("raw", b"]"))
            for index in range(len(item) - 1, -1, -1):
                stack.append(("value", item[index]))
                if index:
                    stack.append(("raw", b","))
            stack.append(("raw", b"["))
        elif isinstance(item, dict):
            if not all(isinstance(key, str) for key in item):
                raise ValueError(
                    "canonical identity object keys must be strings")
            address = id(item)
            if address in active:
                raise ValueError("canonical identity value contains a cycle")
            active.add(address)
            keys = sorted(item)
            stack.append(("exit", address))
            stack.append(("raw", b"}"))
            for index in range(len(keys) - 1, -1, -1):
                key = keys[index]
                stack.append(("value", item[key]))
                stack.append(("raw", b":"))
                stack.append(("raw", canonical_json(key).encode("utf-8")))
                if index:
                    stack.append(("raw", b","))
            stack.append(("raw", b"{"))
        else:
            raise ValueError(
                "canonical identity payload contains unsupported type %s" %
                type(item).__name__)


def iterative_canonical_bytes(value):
    """Materialize the proposal iterator for oracle/differential controls."""
    return b"".join(iter_canonical_bytes(value))


def iterative_canonical_sha256(value):
    """Hash the exact iterative stream without materializing its full bytes."""
    digest = hashlib.sha256()
    for chunk in iter_canonical_bytes(value):
        digest.update(chunk)
    return digest.hexdigest()


def iterative_canonical_compare(left, right):
    """Compare complete exact canonical streams without materializing them."""
    left_chunks = iter(iter_canonical_bytes(left))
    right_chunks = iter(iter_canonical_bytes(right))
    left_chunk = right_chunk = b""
    left_offset = right_offset = 0
    left_done = right_done = False
    while True:
        if left_offset == len(left_chunk) and not left_done:
            try:
                left_chunk = next(left_chunks)
                left_offset = 0
            except StopIteration:
                left_done = True
        if right_offset == len(right_chunk) and not right_done:
            try:
                right_chunk = next(right_chunks)
                right_offset = 0
            except StopIteration:
                right_done = True
        if left_done or right_done:
            if left_done and right_done:
                return 0
            return -1 if left_done else 1
        length = min(len(left_chunk) - left_offset, len(right_chunk) - right_offset)
        left_part = left_chunk[left_offset:left_offset + length]
        right_part = right_chunk[right_offset:right_offset + length]
        if left_part != right_part:
            return -1 if left_part < right_part else 1
        left_offset += length
        right_offset += length


def _validate_domain_namespace(domain, namespace):
    if not isinstance(domain, str) or not _DOMAIN.fullmatch(domain):
        raise ValueError("canonical identity domain is invalid")
    if not isinstance(namespace, str) or not _NAMESPACE.fullmatch(namespace):
        raise ValueError("canonical identity namespace is invalid")


def canonical_envelope(domain, namespace, payload):
    _validate_domain_namespace(domain, namespace)
    return [PROTOCOL, domain, namespace, CANONICALIZER, payload]


def canonical_envelope_bytes(domain, namespace, payload):
    return canonical_bytes(canonical_envelope(domain, namespace, payload))


def identity_id(namespace, digest):
    if not isinstance(namespace, str) or not _NAMESPACE.fullmatch(namespace):
        raise ValueError("canonical identity namespace is invalid")
    if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
        raise ValueError("canonical identity digest is invalid")
    return "%s2-sha256-%s" % (namespace, digest)


def mint_identity(domain, namespace, payload, *, streaming=False):
    envelope = canonical_envelope(domain, namespace, payload)
    digest = (iterative_canonical_sha256(envelope) if streaming
              else _identity_digest(canonical_bytes(envelope)))
    return {
        "schema": SCHEMA,
        "domain": domain,
        "namespace": namespace,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "digest": digest,
        "id": identity_id(namespace, digest),
        "payload": payload,
    }


def validate_identity(identity, expected_domain=None, expected_namespace=None, *, streaming=False):
    required = {
        "schema", "domain", "namespace", "canonicalizer",
        "digest_algorithm", "digest", "id", "payload",
    }
    if not isinstance(identity, dict) or set(identity) != required:
        raise ValueError("invalid canonical identity shape")
    if (identity["schema"] != SCHEMA or
            identity["canonicalizer"] != CANONICALIZER or
            identity["digest_algorithm"] != DIGEST_ALGORITHM):
        raise ValueError("unsupported canonical identity contract")
    domain = identity["domain"]
    namespace = identity["namespace"]
    _validate_domain_namespace(domain, namespace)
    if expected_domain is not None and domain != expected_domain:
        raise ValueError("canonical identity domain mismatch")
    if expected_namespace is not None and namespace != expected_namespace:
        raise ValueError("canonical identity namespace mismatch")
    envelope = canonical_envelope(
        domain, namespace, identity["payload"])
    digest = (iterative_canonical_sha256(envelope) if streaming
              else _identity_digest(canonical_bytes(envelope)))
    if identity["digest"] != digest:
        raise ValueError("canonical identity digest does not bind its payload")
    if identity["id"] != identity_id(namespace, digest):
        raise ValueError("canonical identity ID does not bind its digest")
    return identity


def check_equal_id_content(
        existing_id, existing_canonical_bytes,
        incoming_id, incoming_canonical_bytes):
    """Return whether two records are the same authoritative identity.

    Different IDs are different addresses.  Equal IDs are idempotent only
    when their complete canonical envelopes are byte-identical.
    """
    if existing_id != incoming_id:
        return False
    if existing_canonical_bytes != incoming_canonical_bytes:
        raise IdentityCollisionError(
            "equal canonical identity has different canonical bytes")
    return True


def compare_identity_for_write(existing, incoming, *, streaming=False):
    """Validate and collision-check two persisted identity envelopes."""
    validate_identity(existing, streaming=streaming)
    validate_identity(incoming, streaming=streaming)
    if streaming:
        if existing["id"] != incoming["id"]:
            return False
        left = canonical_envelope(existing["domain"], existing["namespace"], existing["payload"])
        right = canonical_envelope(incoming["domain"], incoming["namespace"], incoming["payload"])
        if iterative_canonical_compare(left, right) != 0:
            raise IdentityCollisionError("equal canonical identity has different canonical bytes")
        return True
    return check_equal_id_content(
        existing["id"],
        canonical_envelope_bytes(
            existing["domain"], existing["namespace"], existing["payload"]),
        incoming["id"],
        canonical_envelope_bytes(
            incoming["domain"], incoming["namespace"], incoming["payload"]),
    )


def _quarantine_collision(
        quarantine_directory, address, reason, byte_inputs):
    """Preserve exact conflicting bytes and a portable integrity manifest."""
    os.makedirs(quarantine_directory, exist_ok=True)
    collision_directory = tempfile.mkdtemp(
        prefix="identity-collision-", dir=quarantine_directory)
    inputs = []
    for index, (role, raw) in enumerate(byte_inputs, start=1):
        if not isinstance(raw, bytes):
            raise ValueError("collision quarantine input must be exact bytes")
        filename = "input-%d.bin" % index
        with open(os.path.join(collision_directory, filename), "wb") as fh:
            fh.write(raw)
        inputs.append({
            "role": role,
            "file": filename,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "size_bytes": len(raw),
        })
    manifest = {
        "schema": COLLISION_SCHEMA,
        "address": address,
        "reason": reason,
        "inputs": inputs,
    }
    with open(
            os.path.join(collision_directory, "manifest.json"), "wb") as fh:
        fh.write(canonical_bytes(manifest))
    return collision_directory


def _raise_quarantined_collision(
        quarantine_directory, address, reason, byte_inputs):
    collision_directory = _quarantine_collision(
        quarantine_directory, address, reason, byte_inputs)
    raise IdentityCollisionError(
        "%s; preserved as %s" %
        (reason, os.path.basename(collision_directory)))
