"""Canonical exact JSON and collision-safe scientific identity values."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata


IDENTITY_SCHEMA = "canonical-identity@v1"
PROTOCOL = "autotqft-canonical-identity@v1"
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
_DOMAIN = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_NAMESPACE = re.compile(r"^[A-Z][A-Z0-9]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class IdentityCollisionError(ValueError):
    """One canonical address was presented with unequal exact envelopes."""


def _canonical_string(value):
    if unicodedata.normalize("NFC", value) != value:
        raise ValueError("exact JSON strings must already be NFC")
    out = ['"']
    escapes = {
        '"': '\\"', "\\": "\\\\", "\b": "\\b", "\f": "\\f",
        "\n": "\\n", "\r": "\\r", "\t": "\\t",
    }
    for character in value:
        codepoint = ord(character)
        if 0xD800 <= codepoint <= 0xDFFF:
            raise ValueError("exact JSON strings cannot contain surrogates")
        if character in escapes:
            out.append(escapes[character])
        elif codepoint < 0x20:
            out.append("\\u%04x" % codepoint)
        else:
            out.append(character)
    out.append('"')
    return "".join(out)


def canonical_json(value):
    """Return ``autotqft-exact-json@v1`` text without floating values."""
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
            raise ValueError("exact JSON object keys must be strings")
        return "{" + ",".join(
            _canonical_string(key) + ":" + canonical_json(value[key])
            for key in sorted(value)) + "}"
    raise ValueError(
        "exact JSON contains unsupported type %s" % type(value).__name__)


def canonical_bytes(value):
    return canonical_json(value).encode("utf-8")


def loads_canonical_document(raw, label="exact document"):
    """Require canonical exact JSON object bytes at a retained-data boundary."""
    if not isinstance(raw, bytes):
        raise ValueError(label + " is not bytes")
    document = loads_exact_json(raw.decode("utf-8"))
    if not isinstance(document, dict) or canonical_bytes(document) != raw:
        raise ValueError(label + " is not a canonical exact JSON object")
    return document


def loads_exact_json(text):
    """Parse JSON with duplicate, float, non-finite, and Unicode rejection."""
    if not isinstance(text, str):
        raise ValueError("exact JSON input must be text")

    def object_pairs(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate JSON key in exact JSON input")
            out[key] = value
        return out

    value = json.loads(
        text,
        object_pairs_hook=object_pairs,
        parse_float=lambda _value: (
            (_ for _ in ()).throw(
                ValueError("floating-point JSON is forbidden"))),
        parse_constant=lambda _value: (
            (_ for _ in ()).throw(
                ValueError("non-finite JSON is forbidden"))))
    canonical_json(value)
    return value


def _validate_domain_namespace(domain, namespace):
    if not isinstance(domain, str) or not _DOMAIN.fullmatch(domain):
        raise ValueError("canonical identity domain is invalid")
    if not isinstance(namespace, str) or not _NAMESPACE.fullmatch(namespace):
        raise ValueError("canonical identity namespace is invalid")


def _envelope_bytes(domain, namespace, payload):
    _validate_domain_namespace(domain, namespace)
    return canonical_bytes([
        PROTOCOL, domain, namespace, CANONICALIZER, payload])


def _identity_id(namespace, digest):
    if not isinstance(namespace, str) or not _NAMESPACE.fullmatch(namespace):
        raise ValueError("canonical identity namespace is invalid")
    if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
        raise ValueError("canonical identity digest is invalid")
    return "%s2-sha256-%s" % (namespace, digest)


def mint_identity(domain, namespace, payload):
    digest = hashlib.sha256(_envelope_bytes(
        domain, namespace, payload)).hexdigest()
    return {
        "schema": IDENTITY_SCHEMA,
        "domain": domain,
        "namespace": namespace,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "digest": digest,
        "id": _identity_id(namespace, digest),
        "payload": payload,
    }


def validate_identity(identity, expected_domain=None, expected_namespace=None):
    required = {
        "schema", "domain", "namespace", "canonicalizer",
        "digest_algorithm", "digest", "id", "payload",
    }
    if not isinstance(identity, dict) or set(identity) != required:
        raise ValueError("invalid canonical identity shape")
    if (
            identity["schema"] != IDENTITY_SCHEMA or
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
    digest = hashlib.sha256(_envelope_bytes(
        domain, namespace, identity["payload"])).hexdigest()
    if identity["digest"] != digest or identity["id"] != _identity_id(
            namespace, digest):
        raise ValueError("canonical identity address does not bind its payload")
    return identity


def compare_identity_for_write(existing, incoming):
    """Return equality, rejecting an equal address with unequal envelopes."""
    validate_identity(existing)
    validate_identity(incoming)
    if existing["id"] != incoming["id"]:
        return False
    if _envelope_bytes(
            existing["domain"], existing["namespace"], existing["payload"]) != \
            _envelope_bytes(
                incoming["domain"], incoming["namespace"],
                incoming["payload"]):
        raise IdentityCollisionError(
            "equal canonical identity has different canonical bytes")
    return True
