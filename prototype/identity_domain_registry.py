"""Pre-activation identity-domain registry for accepted ADR 0023.

The registry removes domain and namespace selection from scientific callers.
It is content-bound and independently replayed, but remains proposal-only
until a human-reviewed release manifest binds a registry whose activation is
``released``.  Loading this module does not activate a product identity rule.
"""

import hashlib
import functools
from dataclasses import dataclass
import types
from typing import Mapping
import os
import re

from autotqft.evidence import exact_json as CI


SCHEMA = "identity-domain-registry@v1"
FILE_ENCODING = "autotqft-exact-json-line@v1"
PROFILE_SET = "autotqft-theory-successor-identity-surfaces@v1"
VALUE_LANGUAGE = "autotqft-exact-json-values@v1"

_DOMAIN = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_NAMESPACE = re.compile(r"^[A-Z][A-Z0-9]*$")
_OBJECT_KIND = re.compile(r"^[a-z][a-z0-9_]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_DOCUMENT_FIELDS = {
    "activation",
    "entries",
    "file_encoding",
    "profile_set",
    "registry_version",
    "schema",
}
_ENTRY_FIELDS = {
    "canonicalizer",
    "digest_algorithm",
    "domain",
    "equivalence_ruleset",
    "identity_profile",
    "namespace",
    "object_kind",
    "value_language",
}


def profile_key(
        object_kind, identity_profile,
        equivalence_ruleset, canonicalizer=CI.CANONICALIZER):
    values = (
        object_kind, identity_profile,
        equivalence_ruleset, canonicalizer,
    )
    if any(not isinstance(value, str) or not value for value in values):
        raise ValueError("identity-domain profile key is invalid")
    return values


def validate_registry(document, *, require_released=False):
    if (
            not isinstance(document, dict) or
            set(document) != _DOCUMENT_FIELDS or
            document.get("schema") != SCHEMA or
            document.get("file_encoding") != FILE_ENCODING or
            document.get("profile_set") != PROFILE_SET or
            not isinstance(document.get("registry_version"), str) or
            not re.fullmatch(
                r"autotqft-identity-domains@[a-z0-9.-]+",
                document["registry_version"]) or
            document.get("activation") not in {
                "proposal-only", "released"} or
            not isinstance(document.get("entries"), list) or
            not document["entries"]):
        raise ValueError("invalid identity-domain registry document")
    if require_released and document["activation"] != "released":
        raise ValueError(
            "proposal identity-domain registry has no product authority")

    keys = []
    domains = []
    entries = document["entries"]
    for entry in entries:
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
                not _OBJECT_KIND.fullmatch(entry["object_kind"]) or
                not isinstance(entry.get("identity_profile"), str) or
                not entry["identity_profile"] or
                not isinstance(entry.get("equivalence_ruleset"), str) or
                not entry["equivalence_ruleset"]):
            raise ValueError("invalid identity-domain registry entry")
        keys.append(profile_key(
            entry["object_kind"],
            entry["identity_profile"],
            entry["equivalence_ruleset"],
            entry["canonicalizer"]))
        domains.append(entry["domain"])
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        raise ValueError(
            "identity-domain registry profile keys are duplicated or unordered")
    if len(set(domains)) != len(domains):
        raise ValueError(
            "one identity domain is assigned to multiple scientific profiles")
    CI.canonical_bytes(document)
    return document


def registry_file_bytes(document):
    validate_registry(document)
    return CI.canonical_bytes(document) + b"\n"


def load_registry(
        path, *, expected_sha256=None, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "identity-domain registry is not valid UTF-8") from exc
    validate_registry(
        document, require_released=require_released)
    if raw != CI.canonical_bytes(document) + b"\n":
        raise ValueError(
            "identity-domain registry file is not canonical exact JSON line")
    digest = hashlib.sha256(raw).hexdigest()
    if (
            expected_sha256 is not None and
            (
                not isinstance(expected_sha256, str) or
                not _SHA256.fullmatch(expected_sha256) or
                digest != expected_sha256)):
        raise ValueError(
            "identity-domain registry bytes differ from the bound digest")
    return document


def registry_sha256(document):
    return hashlib.sha256(registry_file_bytes(document)).hexdigest()


def validate_registry_binding(document, expected_sha256):
    if (
            not isinstance(expected_sha256, str) or
            not _SHA256.fullmatch(expected_sha256) or
            registry_sha256(document) != expected_sha256):
        raise ValueError(
            "in-memory identity-domain registry differs from "
            "the bound digest")
    return document


def resolve_profile(
        registry, *, object_kind, identity_profile,
        equivalence_ruleset, canonicalizer=CI.CANONICALIZER,
        expected_registry_sha256=None):
    validate_registry(registry)
    if expected_registry_sha256 is not None:
        validate_registry_binding(
            registry, expected_registry_sha256)
    key = profile_key(
        object_kind, identity_profile,
        equivalence_ruleset, canonicalizer)
    matches = [
        entry for entry in registry["entries"]
        if profile_key(
            entry["object_kind"],
            entry["identity_profile"],
            entry["equivalence_ruleset"],
            entry["canonicalizer"]) == key
    ]
    if len(matches) != 1:
        raise ValueError(
            "scientific identity profile does not resolve exactly once")
    return CI.loads_exact_json(CI.canonical_json(matches[0]))


def mint_registered_identity(
        registry, profile, payload, *,
        expected_registry_sha256=None):
    entry = resolve_profile(
        registry,
        expected_registry_sha256=expected_registry_sha256,
        **profile)
    return CI.mint_identity(
        entry["domain"], entry["namespace"], payload)


def validate_registered_identity(
        registry, profile, identity, *,
        expected_registry_sha256=None):
    entry = resolve_profile(
        registry,
        expected_registry_sha256=expected_registry_sha256,
        **profile)
    CI.validate_identity(
        identity,
        expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError(
            "identity envelope differs from its registered profile")
    return identity


def proposal_registry_path():
    return os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "identity_domain_registry_proposal.json")


# The current indexed view uses this same registry contract. Its fixed data
# binding selects identity domains, not current-code or mathematical validity.
REGISTRY_VERSION = "autotqft-identity-domains@current-candidate-1"
REGISTRY_SHA256 = (
    "696021679b18967047b9a53cefe379a0df094558882462cd79bc3ef7f7dd41d7")
ENTRY_COUNT = 125
ARTIFACT_ID_PREFIX = "identity-domain-registry-current-sha256-"
DEFAULT_REGISTRY = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "identity_domain_registry_current_candidate.json")


class CurrentIdentityRegistryRejected(ValueError):
    """The self-contained current registry failed closed."""


def _entry_key(entry):
    return profile_key(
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
    try:
        return profile_key(
            selector["object_kind"], selector["identity_profile"],
            selector["equivalence_ruleset"],
            selector.get("canonicalizer", CI.CANONICALIZER))
    except (KeyError, TypeError, ValueError) as exc:
        raise CurrentIdentityRegistryRejected(
            "current identity profile selector is invalid") from exc


def loads_current_identity_registry(raw):
    """Validate the one fixed current artifact directly from exact bytes."""
    if not isinstance(raw, bytes):
        raise CurrentIdentityRegistryRejected(
            "current identity registry input is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        validate_registry(document)
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CurrentIdentityRegistryRejected(
            "current identity registry bytes are invalid") from exc
    if raw != CI.canonical_bytes(document) + b"\n":
        raise CurrentIdentityRegistryRejected(
            "current identity registry is not canonical exact JSON line")
    if (
            document["registry_version"] != REGISTRY_VERSION or
            document["activation"] != "proposal-only" or
            len(document["entries"]) != ENTRY_COUNT or
            hashlib.sha256(raw).hexdigest() != REGISTRY_SHA256):
        raise CurrentIdentityRegistryRejected(
            "current identity registry differs from its reviewed binding")
    return document


def _load_exact(path):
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
    return raw


@dataclass(frozen=True, slots=True, repr=False, eq=False)
class ValidatedCurrentIdentityRegistry:
    """Read-only indexed data; construction checks the complete flat artifact."""

    _raw: bytes
    _entries: Mapping[tuple, bytes]

    def __init__(self, raw):
        document = loads_current_identity_registry(raw)
        entries = {
            _entry_key(entry): CI.canonical_bytes(entry)
            for entry in document["entries"]}
        if len(entries) != ENTRY_COUNT:
            raise CurrentIdentityRegistryRejected(
                "current identity registry entry index changed")
        object.__setattr__(self, "_raw", bytes(raw))
        object.__setattr__(
            self, "_entries", types.MappingProxyType(entries))

    @property
    def registry_sha256(self):
        return hashlib.sha256(self._raw).hexdigest()

    @property
    def entry_count(self):
        return len(self._entries)

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def raw(self):
        return self._raw

    @property
    def artifact_reference(self):
        """Bind the exact flat file bytes for Runtime/package consumers."""
        import solver_verifier_contract as CONTRACT

        return CONTRACT.artifact_reference(
            ARTIFACT_ID_PREFIX + self.registry_sha256,
            SCHEMA, self._raw, media_type="application/json")

    @property
    def effective_entries(self):
        """Return detached exact copies in the artifact's canonical order."""
        return tuple(self.document["entries"])

    scientific_authority = release_authority = writer_authority = product_authority = False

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
                "current identity profile does not resolve exactly once") \
                from exc

    def resolve_profile(self, selector):
        return self.resolve_profiles([selector])[0]

    def resolve_profile_map(self, selectors):
        """Resolve distinct selectors into a complete-keyed detached map."""
        entries = self.resolve_profiles(selectors)
        return {
            _entry_key(entry): entry for entry in entries
        }

    def mint_identity(self, selector, payload):
        entry = self.resolve_profile(selector)
        return CI.mint_identity(
            entry["domain"], entry["namespace"], payload)

    def validate_identity(self, selector, identity):
        entry = self.resolve_profile(selector)
        try:
            CI.validate_identity(
                identity, expected_domain=entry["domain"],
                expected_namespace=entry["namespace"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CurrentIdentityRegistryRejected(
                "identity differs from its current registered profile") \
                from exc
        if (
                identity["canonicalizer"] != entry["canonicalizer"] or
                identity["digest_algorithm"] != entry["digest_algorithm"]):
            raise CurrentIdentityRegistryRejected(
                "identity envelope differs from its current profile")
        return identity


def open_current_identity_registry(path=DEFAULT_REGISTRY):
    return ValidatedCurrentIdentityRegistry(_load_exact(path))


@functools.lru_cache(maxsize=1)
def open_default_current_identity_registry():
    """Open one immutable exact-byte snapshot for ordinary current consumers.

    Arbitrary paths deliberately remain on ``open_current_identity_registry``
    and are never admitted to this process-local shared snapshot.
    """
    return open_current_identity_registry(DEFAULT_REGISTRY)
