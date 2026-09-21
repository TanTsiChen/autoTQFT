"""One read-only identity-domain table for current scientific consumers.

The fixed data binding selects domain/namespace semantics, not current code
or mathematical validity. All entries remain proposal-only; loading or
resolving an identity does not activate a product rule.
"""

import functools
import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Mapping

from autotqft.evidence import exact_json as CI


SCHEMA = "identity-domain-registry@v1"
FILE_ENCODING = "autotqft-exact-json-line@v1"
PROFILE_SET = "autotqft-theory-successor-identity-surfaces@v1"
VALUE_LANGUAGE = "autotqft-exact-json-values@v1"
REGISTRY_VERSION = "autotqft-identity-domains@current-candidate-1"
REGISTRY_SHA256 = (
    "696021679b18967047b9a53cefe379a0df094558882462cd79bc3ef7f7dd41d7")
ENTRY_COUNT = 125
DEFAULT_REGISTRY = str(Path(__file__).resolve().parents[2] /
                       "identity_domain_registry_current_candidate.json")

_DOMAIN = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_NAMESPACE = re.compile(r"^[A-Z][A-Z0-9]*$")
_OBJECT_KIND = re.compile(r"^[a-z][a-z0-9_]*$")
_DOCUMENT_FIELDS = {
    "activation", "entries", "file_encoding",
    "profile_set", "registry_version", "schema",
}
_ENTRY_FIELDS = {
    "canonicalizer", "digest_algorithm", "domain", "equivalence_ruleset",
    "identity_profile", "namespace", "object_kind", "value_language",
}


class CurrentIdentityRegistryRejected(ValueError):
    """The selected identity data or profile failed validation."""


def _profile_key(object_kind, identity_profile, equivalence_ruleset,
                 canonicalizer=CI.CANONICALIZER):
    values = (object_kind, identity_profile, equivalence_ruleset, canonicalizer)
    if any(not isinstance(value, str) or not value for value in values):
        raise CurrentIdentityRegistryRejected("identity-domain profile key is invalid")
    return values


def _entry_key(entry):
    return _profile_key(
        entry["object_kind"], entry["identity_profile"],
        entry["equivalence_ruleset"], entry["canonicalizer"])


def _selector_key(selector):
    if (
            not isinstance(selector, dict) or
            set(selector) not in ({
                "object_kind", "identity_profile", "equivalence_ruleset",
            }, {
                "object_kind", "identity_profile", "equivalence_ruleset",
                "canonicalizer",
            })):
        raise CurrentIdentityRegistryRejected(
            "current identity profile selector has the wrong exact shape")
    return _profile_key(
        selector["object_kind"], selector["identity_profile"],
        selector["equivalence_ruleset"],
        selector.get("canonicalizer", CI.CANONICALIZER))


def loads_current_identity_registry(raw):
    """Validate the single fixed domain table from canonical exact bytes."""
    if not isinstance(raw, bytes):
        raise CurrentIdentityRegistryRejected(
            "current identity registry input is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CurrentIdentityRegistryRejected(
            "current identity registry bytes are invalid") from exc
    if (
            not isinstance(document, dict) or
            set(document) != _DOCUMENT_FIELDS or
            document.get("schema") != SCHEMA or
            document.get("file_encoding") != FILE_ENCODING or
            document.get("profile_set") != PROFILE_SET or
            document.get("registry_version") != REGISTRY_VERSION or
            document.get("activation") != "proposal-only" or
            not isinstance(document.get("entries"), list) or
            len(document["entries"]) != ENTRY_COUNT):
        raise CurrentIdentityRegistryRejected("invalid current identity-domain table")
    keys, domains = [], []
    for entry in document["entries"]:
        if (
                not isinstance(entry, dict) or
                set(entry) != _ENTRY_FIELDS or
                entry.get("canonicalizer") != CI.CANONICALIZER or
                entry.get("digest_algorithm") != CI.DIGEST_ALGORITHM or
                entry.get("value_language") != VALUE_LANGUAGE or
                not isinstance(entry.get("domain"), str) or
                not _DOMAIN.fullmatch(entry["domain"]) or
                not isinstance(entry.get("namespace"), str) or
                not _NAMESPACE.fullmatch(entry["namespace"]) or
                not isinstance(entry.get("object_kind"), str) or
                not _OBJECT_KIND.fullmatch(entry["object_kind"])):
            raise CurrentIdentityRegistryRejected("invalid identity-domain entry")
        keys.append(_entry_key(entry))
        domains.append(entry["domain"])
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        raise CurrentIdentityRegistryRejected(
            "identity-domain profiles are duplicated or unordered")
    if len(set(domains)) != len(domains):
        raise CurrentIdentityRegistryRejected(
            "one identity domain is assigned to multiple scientific profiles")
    if raw != CI.canonical_bytes(document) + b"\n":
        raise CurrentIdentityRegistryRejected(
            "current identity registry is not canonical exact JSON line")
    if hashlib.sha256(raw).hexdigest() != REGISTRY_SHA256:
        raise CurrentIdentityRegistryRejected(
            "current identity registry differs from its reviewed binding")
    return document


@dataclass(frozen=True, slots=True, repr=False, eq=False)
class ValidatedCurrentIdentityRegistry:
    """Immutable indexed entries; validate the domain table once on opening."""

    _entries: Mapping[tuple, bytes]

    def __init__(self, raw):
        document = loads_current_identity_registry(raw)
        object.__setattr__(self, "_entries", MappingProxyType({
            _entry_key(entry): CI.canonical_bytes(entry)
            for entry in document["entries"]}))

    def resolve_profiles(self, selectors):
        if not isinstance(selectors, (tuple, list)):
            raise CurrentIdentityRegistryRejected(
                "current identity profile selectors are not an exact list")
        keys = tuple(_selector_key(selector) for selector in selectors)
        if len(keys) != len(set(keys)):
            raise CurrentIdentityRegistryRejected(
                "current identity profile selector is repeated")
        try:
            return tuple(
                CI.loads_exact_json(self._entries[key].decode("utf-8"))
                for key in keys)
        except KeyError as exc:
            raise CurrentIdentityRegistryRejected(
                "current identity profile does not resolve exactly once") from exc

    def resolve_profile(self, selector):
        return self.resolve_profiles([selector])[0]

    def mint_identity(self, selector, payload):
        entry = self.resolve_profile(selector)
        return CI.mint_identity(entry["domain"], entry["namespace"], payload)

    def validate_identity(self, selector, identity):
        entry = self.resolve_profile(selector)
        try:
            # This also checks the exact canonicalizer/digest algorithm and
            # recomputes the complete identity preimage, not merely its ID.
            return CI.validate_identity(
                identity, expected_domain=entry["domain"],
                expected_namespace=entry["namespace"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CurrentIdentityRegistryRejected(
                "identity differs from its current registered profile") from exc


def open_current_identity_registry(path=DEFAULT_REGISTRY):
    if (
            not isinstance(path, str) or not path or
            os.path.islink(path) or not os.path.isfile(path)):
        raise CurrentIdentityRegistryRejected(
            "current identity registry path is not one real file")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CurrentIdentityRegistryRejected(
            "current identity registry bytes are unavailable") from exc
    return ValidatedCurrentIdentityRegistry(raw)


@functools.lru_cache(maxsize=1)
def open_default_current_identity_registry():
    """Share the immutable default table; arbitrary paths are never cached."""
    return open_current_identity_registry(DEFAULT_REGISTRY)
