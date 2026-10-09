"""Canonical exact JSON and collision-safe scientific identity values."""

from __future__ import annotations

import hashlib
import json
import math
import re


IDENTITY_SCHEMA = "canonical-identity@v1"
PROTOCOL = "autotqft-canonical-identity@v1"
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
_DOMAIN = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_NAMESPACE = re.compile(r"^[A-Z][A-Z0-9]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_STRING_ENCODER = json.JSONEncoder(ensure_ascii=False)
_EXACT_ENCODER = json.JSONEncoder(
    ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))


class IdentityCollisionError(ValueError):
    """One canonical address was presented with unequal exact envelopes."""


def _exact_string(value):
    # Strings are opaque identifiers/text, not approximate numbers. Preserve
    # their code points: normalization can merge distinct mathematical labels.
    # Previously admitted canonical bytes and identities are unchanged.
    if value.isascii():
        return value
    if _SURROGATE.search(value):
        raise ValueError("exact JSON strings cannot contain surrogates")
    return value


def canonical_json(value):
    """Return ``autotqft-exact-json@v1`` text without floating values."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return _STRING_ENCODER.encode(_exact_string(value))
    if type(value) in (list, tuple, dict):
        # Check the exact value language before handing the complete built-in
        # tree to the standard encoder. Shared containers need one check, but
        # every occurrence is still serialized; the encoder rejects cycles.
        # Subclasses retain the original recursive semantics below (notably
        # custom integer __str__ and container iteration).
        pending, seen = [value], set()
        while pending:
            item = pending.pop()
            kind = type(item)
            if item is None or kind in (bool, int):
                continue
            if kind is str:
                _exact_string(item)
            elif kind in (list, tuple, dict):
                if id(item) in seen:
                    continue
                seen.add(id(item))
                if kind is dict:
                    if not all(type(key) is str for key in item):
                        break
                    pending.extend(item.values())
                elif all(type(entry) is int for entry in item):
                    continue  # Keep dense integer-lattice checking inexpensive.
                pending.extend(item)
            else:
                break
        else:
            return _EXACT_ENCODER.encode(value)
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(canonical_json(item) for item in value) + "]"
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise ValueError("exact JSON object keys must be strings")
        return "{" + ",".join(
            _STRING_ENCODER.encode(_exact_string(key)) + ":" + canonical_json(value[key])
            for key in sorted(value)) + "}"
    raise ValueError(
        "exact JSON contains unsupported type %s" % type(value).__name__)


def canonical_bytes(value):
    return canonical_json(value).encode("utf-8")


def source_bytes(value):
    """Serialize ordinary JSON, including nonmathematical finite floats.

    Mathematical consumers validate exact number/coordinate types at intake.
    This also preserves diagnostic and descriptive strings in original records.
    """
    return json.dumps(value, ensure_ascii=True, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("ascii")


def same_source_value(left, right):
    """Compare decoded JSON without encoding two complete documents.

    Unlike Python equality, preserve boolean/integer/float distinctions and
    signed floating zero. Keys are unordered and Unicode stays opaque. This
    compares values only, not evidence bindings or mathematical equivalence.
    """
    kind = type(left)
    if kind is not type(right):
        return False
    if kind is dict:
        return (left.keys() == right.keys() and
                all(type(key) is str and same_source_value(value, right[key])
                    for key, value in left.items()))
    if kind is list:
        return len(left) == len(right) and all(map(same_source_value, left, right))
    if kind is float:
        return math.isfinite(left) and math.isfinite(right) and left.hex() == right.hex()
    return kind in (type(None), bool, int, str) and left == right


def copy_exact(value):
    """Detach an exact JSON value without encoding and reparsing a document.

    Match the canonical round trip: ordered string keys, tuples becoming
    lists, no shared mutable children, and the same exact scalar language.
    Nonbuiltin subclasses keep their prior encoder/decoder semantics.
    """
    kind = type(value)
    if value is None or kind is bool:
        return value
    if kind is int:
        str(value)  # Keep the runtime's existing integer encoding limit.
        return value
    if kind is str:
        return _exact_string(value)
    if kind in (list, tuple):
        return [copy_exact(item) for item in value]
    if kind is dict and all(type(key) is str for key in value):
        return {_exact_string(key): copy_exact(value[key]) for key in sorted(value)}
    return loads_exact_json(canonical_json(value))


def _source_json_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key in JSON input")
        out[key] = value
    return out


def _finite_float(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("source JSON contains a non-finite floating value")
    return value


def loads_source_json(raw, label="source JSON", *, allow_float=False):
    """Decode historical/source bytes, not canonical scientific evidence.

    Preserve source Unicode and decode optional finite floating metadata.
    Duplicate keys and non-finite JSON tokens are refused. The exact/canonical
    readers additionally reject floats; mathematical owners check coordinates.
    """
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("%s is not UTF-8" % label) from exc
    try:
        return _decode_json(text, allow_float=allow_float)
    except json.JSONDecodeError as exc:
        raise ValueError("%s is not valid JSON" % label) from exc


def reject_floats(value):
    if isinstance(value, float):
        raise ValueError("source JSON record contains a floating value")
    if isinstance(value, list):
        for item in value:
            reject_floats(item)
    elif isinstance(value, dict):
        for item in value.values():
            reject_floats(item)


def loads_canonical_document(raw, label="exact document"):
    """Require canonical exact JSON object bytes at a retained-data boundary."""
    if not isinstance(raw, bytes):
        raise ValueError(label + " is not bytes")
    document = loads_exact_json(raw.decode("utf-8"))
    if not isinstance(document, dict) or canonical_bytes(document) != raw:
        raise ValueError(label + " is not a canonical exact JSON object")
    return document


def loads_exact_json(text):
    """Parse exact-number JSON, preserving all valid Unicode code points."""
    if not isinstance(text, str):
        raise ValueError("exact JSON input must be text")
    value = _decode_json(text, allow_float=False)
    # UTF-8 canonical output requires scalar characters. Opaque source/diagnostic
    # JSON instead keeps escaped text, including original surrogate escapes.
    # Only decoded string/key validity remains. Do not allocate
    # and immediately discard a second serialization of the complete value.
    # Without non-ASCII input or Unicode escapes, every decoded string is
    # ASCII: there is no surrogate work in dense integer lattices.
    if type(text) is str and text.isascii() and "\\u" not in text:
        return value
    pending = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, str):
            _exact_string(item)
        elif isinstance(item, dict):
            pending.extend(item)
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)
    return value


def _decode_json(text, *, allow_float):
    """One JSON grammar; the consumer selects exact or finite numeric values."""
    return json.loads(
        text,
        object_pairs_hook=_source_json_object,
        parse_float=_finite_float if allow_float else lambda _value: (
            (_ for _ in ()).throw(ValueError("floating-point JSON is forbidden"))),
        parse_constant=lambda _value: (
            (_ for _ in ()).throw(ValueError("non-finite JSON is forbidden"))))


def iter_canonical_bytes(value):
    """Stream the same exact bytes, allowing deep DAGs but rejecting cycles."""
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
        if isinstance(item, (list, tuple, dict)):
            address = id(item)
            if address in active:
                raise ValueError("canonical identity value contains a cycle")
            active.add(address)
            stack.append(("exit", address))
            if isinstance(item, dict):
                if not all(isinstance(key, str) for key in item):
                    raise ValueError("exact JSON object keys must be strings")
                keys = sorted(item)
                stack.append(("raw", b"}"))
                for index in range(len(keys) - 1, -1, -1):
                    key = keys[index]
                    stack.append(("value", item[key]))
                    stack.append(("raw", b":"))
                    stack.append(("raw", canonical_bytes(key)))
                    if index:
                        stack.append(("raw", b","))
                stack.append(("raw", b"{"))
            else:
                stack.append(("raw", b"]"))
                for index in range(len(item) - 1, -1, -1):
                    stack.append(("value", item[index]))
                    if index:
                        stack.append(("raw", b","))
                stack.append(("raw", b"["))
        else:
            yield canonical_bytes(item)


def iterative_canonical_bytes(value):
    return b"".join(iter_canonical_bytes(value))


def iterative_canonical_sha256(value):
    digest = hashlib.sha256()
    for chunk in iter_canonical_bytes(value):
        digest.update(chunk)
    return digest.hexdigest()


def iterative_canonical_compare(left, right):
    """Compare full streams without retaining their complete byte strings."""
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


def _identity_digest(envelope):
    """Production SHA-256; a private seam for deterministic collision controls."""
    return hashlib.sha256(envelope).hexdigest()


def mint_identity(domain, namespace, payload, *, streaming=False):
    envelope = canonical_envelope(domain, namespace, payload)
    digest = (iterative_canonical_sha256(envelope) if streaming
              else _identity_digest(canonical_bytes(envelope)))
    return {
        "schema": IDENTITY_SCHEMA,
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
    envelope = canonical_envelope(domain, namespace, identity["payload"])
    digest = (iterative_canonical_sha256(envelope) if streaming
              else _identity_digest(canonical_bytes(envelope)))
    if identity["digest"] != digest:
        raise ValueError("canonical identity digest does not bind its payload")
    if identity["id"] != identity_id(namespace, digest):
        raise ValueError("canonical identity ID does not bind its digest")
    return identity


def check_equal_id_content(existing_id, existing_canonical_bytes,
                           incoming_id, incoming_canonical_bytes):
    """Equal addresses never replace comparison of the complete content."""
    if existing_id != incoming_id:
        return False
    if existing_canonical_bytes != incoming_canonical_bytes:
        raise IdentityCollisionError(
            "equal canonical identity has different canonical bytes")
    return True


def compare_identity_for_write(existing, incoming, *, streaming=False):
    """Validate addresses and compare full envelopes, including deep streams."""
    validate_identity(existing, streaming=streaming)
    validate_identity(incoming, streaming=streaming)
    if existing["id"] != incoming["id"]:
        return False
    left = canonical_envelope(existing["domain"], existing["namespace"], existing["payload"])
    right = canonical_envelope(incoming["domain"], incoming["namespace"], incoming["payload"])
    if streaming:
        if iterative_canonical_compare(left, right) != 0:
            raise IdentityCollisionError("equal canonical identity has different canonical bytes")
        return True
    return check_equal_id_content(existing["id"], canonical_bytes(left),
                                  incoming["id"], canonical_bytes(right))
