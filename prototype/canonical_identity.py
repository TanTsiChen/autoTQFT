"""Proposal-only collision-safe canonical scientific identities.

The digest is an address, never an equality oracle.  Every identity retains
the exact canonical payload, and a writer must compare canonical envelope
bytes before treating an equal identifier as idempotent.  An equal
identifier with different bytes is quarantined.

This module implements ADR 0023's proposed ``canonical-identity@v1``
contract.  It does not authorize a spine or validity-event migration.
"""

import hashlib
import json
import os
import re
import tempfile
import unicodedata
from functools import lru_cache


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


def _uncached_canonical_string(value):
    if unicodedata.normalize("NFC", value) != value:
        raise ValueError("canonical identity strings must already be NFC")
    out = ['"']
    escapes = {
        '"': '\\"',
        "\\": "\\\\",
        "\b": "\\b",
        "\f": "\\f",
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
    }
    for character in value:
        codepoint = ord(character)
        if 0xD800 <= codepoint <= 0xDFFF:
            raise ValueError("canonical identity strings cannot contain surrogates")
        if character in escapes:
            out.append(escapes[character])
        elif codepoint < 0x20:
            out.append("\\u%04x" % codepoint)
        else:
            out.append(character)
    out.append('"')
    return "".join(out)


_cached_canonical_string = lru_cache(maxsize=4096)(_uncached_canonical_string)


def _canonical_string(value):
    # Plain strings are immutable; repeated schema keys dominate large exact
    # SOS documents. Cache capacity affects recomputation only, never bytes.
    # Preserve the existing behavior for str subclasses with custom hashing.
    return (_cached_canonical_string(value) if type(value) is str
            else _uncached_canonical_string(value))


def canonical_json(value):
    """Return ``autotqft-exact-json@v1`` text.

    The admitted value language is deliberately smaller than general JSON:
    null, Boolean, arbitrary integers, NFC Unicode strings, arrays, and
    string-keyed objects.  Floating-point values are forbidden.
    """
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return _canonical_string(value)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(canonical_json(item) for item in value) + "]"
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise ValueError("canonical identity object keys must be strings")
        keys = sorted(value)
        return "{" + ",".join(
            _canonical_string(key) + ":" + canonical_json(value[key])
            for key in keys
        ) + "}"
    raise ValueError(
        "canonical identity payload contains unsupported type %s" %
        type(value).__name__)


def canonical_bytes(value):
    return canonical_json(value).encode("utf-8")


def iter_canonical_bytes(value):
    """Yield exact canonical bytes without a Python-recursive traversal.

    This is a proposal primitive for large DAG-aware validators.  The existing
    ``canonical_json`` remains the authority/oracle until differential and
    independent cross-language controls close.  Container cycles are rejected;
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
            yield _canonical_string(item).encode("utf-8")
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
                stack.append(("raw", _canonical_string(key).encode("utf-8")))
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


def mint_identity(domain, namespace, payload):
    envelope = canonical_envelope_bytes(domain, namespace, payload)
    digest = _identity_digest(envelope)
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


def validate_identity(identity, expected_domain=None, expected_namespace=None):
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
    envelope = canonical_envelope_bytes(
        domain, namespace, identity["payload"])
    digest = _identity_digest(envelope)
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


def compare_identity_for_write(existing, incoming):
    """Validate and collision-check two persisted identity envelopes."""
    validate_identity(existing)
    validate_identity(incoming)
    return check_equal_id_content(
        existing["id"],
        canonical_envelope_bytes(
            existing["domain"], existing["namespace"], existing["payload"]),
        incoming["id"],
        canonical_envelope_bytes(
            incoming["domain"], incoming["namespace"], incoming["payload"]),
    )


def loads_exact_json(text):
    """Parse JSON while rejecting duplicate keys, then enforce exact JSON."""
    if not isinstance(text, str):
        raise ValueError("canonical identity JSON input must be text")

    def object_pairs(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate JSON key in canonical identity input")
            out[key] = value
        return out

    value = json.loads(
        text,
        object_pairs_hook=object_pairs,
        parse_float=lambda _value: (
            (_ for _ in ()).throw(
                ValueError("floating-point JSON is forbidden in canonical identity"))),
        parse_constant=lambda _value: (
            (_ for _ in ()).throw(
                ValueError("non-finite JSON is forbidden in canonical identity"))),
    )
    canonical_json(value)
    return value


def _identity_document_bytes(identity):
    validate_identity(identity)
    return canonical_bytes(identity)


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


def _load_persisted_identity(raw, expected_id):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(
            "persisted canonical identity is not valid UTF-8") from exc
    identity = loads_exact_json(text)
    validate_identity(identity)
    if identity["id"] != expected_id:
        raise ValueError(
            "persisted canonical identity does not match its address")
    return identity


def publish_identity_batch(
        identities, target_directory, quarantine_directory=None):
    """Publish proposal identities without overwrite or digest-as-equality.

    The function is deliberately not wired into the current KB.  It is the
    temporary writer boundary required by ADR 0023 before rule release.
    Callers serialize a batch.  Every within-batch and existing-state
    comparison is completed before the first target file is created.
    """
    if quarantine_directory is None:
        quarantine_directory = os.path.join(
            os.path.dirname(os.path.abspath(target_directory)),
            "identity-collision-quarantine")

    planned = {}
    for identity in identities:
        document = _identity_document_bytes(identity)
        address = identity["id"]
        envelope = canonical_envelope_bytes(
            identity["domain"], identity["namespace"], identity["payload"])
        previous = planned.get(address)
        if previous is not None:
            try:
                check_equal_id_content(
                    address, previous["envelope"],
                    address, envelope)
            except IdentityCollisionError:
                _raise_quarantined_collision(
                    quarantine_directory,
                    address,
                    "within-batch equal address has different canonical envelopes",
                    [
                        ("incoming-first", previous["document"]),
                        ("incoming-second", document),
                    ])
            if previous["document"] != document:
                _raise_quarantined_collision(
                    quarantine_directory,
                    address,
                    "within-batch equal identity has different canonical documents",
                    [
                        ("incoming-first", previous["document"]),
                        ("incoming-second", document),
                    ])
            continue
        planned[address] = {
            "identity": identity,
            "envelope": envelope,
            "document": document,
        }

    publish = {}
    idempotent = 0
    for address, incoming in planned.items():
        target = os.path.join(target_directory, address + ".json")
        if not os.path.exists(target):
            publish[address] = incoming["document"]
            continue
        with open(target, "rb") as fh:
            raw = fh.read()
        try:
            existing = _load_persisted_identity(raw, address)
        except ValueError as exc:
            _raise_quarantined_collision(
                quarantine_directory,
                address,
                "existing identity document is malformed: %s" % exc,
                [
                    ("existing", raw),
                    ("incoming", incoming["document"]),
                ])
        existing_envelope = canonical_envelope_bytes(
            existing["domain"], existing["namespace"], existing["payload"])
        try:
            check_equal_id_content(
                address, existing_envelope,
                address, incoming["envelope"])
        except IdentityCollisionError:
            _raise_quarantined_collision(
                quarantine_directory,
                address,
                "existing equal address has different canonical envelopes",
                [
                    ("existing", raw),
                    ("incoming", incoming["document"]),
                ])
        if canonical_bytes(existing) != incoming["document"]:
            _raise_quarantined_collision(
                quarantine_directory,
                address,
                "existing equal identity has different canonical documents",
                [
                    ("existing", raw),
                    ("incoming", incoming["document"]),
                ])
        idempotent += 1

    if publish:
        os.makedirs(target_directory, exist_ok=True)
    published = 0
    for address, document in publish.items():
        target = os.path.join(target_directory, address + ".json")
        try:
            descriptor = os.open(
                target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        except FileExistsError:
            # A caller violated the serialized-writer precondition.  Never
            # overwrite: re-enter the same strict equality boundary.
            with open(target, "rb") as fh:
                raw = fh.read()
            try:
                existing = _load_persisted_identity(raw, address)
                incoming = planned[address]
                check_equal_id_content(
                    address,
                    canonical_envelope_bytes(
                        existing["domain"],
                        existing["namespace"],
                        existing["payload"]),
                    address,
                    incoming["envelope"])
                if canonical_bytes(existing) != document:
                    raise IdentityCollisionError(
                        "equal identity has different canonical documents")
            except (ValueError, IdentityCollisionError) as exc:
                _raise_quarantined_collision(
                    quarantine_directory,
                    address,
                    "concurrent existing identity conflicts with incoming: %s" %
                    exc,
                    [("existing", raw), ("incoming", document)])
            idempotent += 1
            continue
        with os.fdopen(descriptor, "wb") as fh:
            fh.write(document)
            fh.flush()
            os.fsync(fh.fileno())
        published += 1
    return {
        "planned": len(planned),
        "published": published,
        "idempotent": idempotent,
    }
