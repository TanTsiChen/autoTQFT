"""Self-contained current identity-domain registry candidate.

The exact flat artifact contains the complete effective v19 entry set but its
ordinary loader imports no numbered predecessor.  A successful load grants
identity resolution only.  It does not release an identity rule and carries
no scientific-verdict, writer, product, migration, or compatibility authority.
"""

import functools
import hashlib
import os
import types

import canonical_identity as CI
import identity_domain_registry as ROOT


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


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _entry_key(entry):
    return ROOT.profile_key(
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
        return ROOT.profile_key(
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
        ROOT.validate_registry(document)
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CurrentIdentityRegistryRejected(
            "current identity registry bytes are invalid") from exc
    if raw != ROOT.registry_file_bytes(document):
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
    document = loads_current_identity_registry(raw)
    return document, raw


_FACTORY_TOKEN = object()


class ValidatedCurrentIdentityRegistry:
    """Immutable process-local resolver opened from the exact flat artifact."""

    __slots__ = ("_raw", "_entries", "_sealed")

    def __init__(self, document, raw, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CurrentIdentityRegistryRejected(
                "current identity registry capability lacks its loader")
        entries = {
            _entry_key(entry): CI.canonical_bytes(entry)
            for entry in document["entries"]}
        if len(entries) != ENTRY_COUNT:
            raise CurrentIdentityRegistryRejected(
                "current identity registry entry index changed")
        object.__setattr__(self, "_raw", bytes(raw))
        object.__setattr__(
            self, "_entries", types.MappingProxyType(entries))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("current identity registry capability is immutable")

    def __reduce__(self):
        raise TypeError("current identity registry capability is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("current identity registry capability is process-local")

    def __copy__(self):
        raise TypeError("current identity registry capability cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("current identity registry capability cannot be copied")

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
            ROOT.SCHEMA, self._raw, media_type="application/json")

    @property
    def effective_entries(self):
        """Return detached exact copies in the artifact's canonical order."""
        return tuple(_copy_exact(row) for row in self.document["entries"])

    @property
    def scientific_authority(self):
        return False

    @property
    def release_authority(self):
        return False

    @property
    def writer_authority(self):
        return False

    @property
    def product_authority(self):
        return False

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
    document, raw = _load_exact(path)
    return ValidatedCurrentIdentityRegistry(
        document, raw, _factory_token=_FACTORY_TOKEN)


@functools.lru_cache(maxsize=1)
def open_default_current_identity_registry():
    """Open one immutable exact-byte snapshot for ordinary current consumers.

    Arbitrary paths deliberately remain on ``open_current_identity_registry``
    and are never admitted to this process-local shared snapshot.
    """
    return open_current_identity_registry(DEFAULT_REGISTRY)
