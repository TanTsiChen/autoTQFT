"""Proposal-only identity-domain registry for accepted ADR 0023.

The registry removes domain and namespace selection from scientific callers.
It is content-bound and independently replayed here, but it has no product
authority until a human-reviewed release manifest binds a registry whose
activation is ``released``.
"""
module IdentityDomainRegistry

using ..CanonicalIdentity
import SHA

export profile_key, validate_registry, registry_file_bytes,
       load_registry, registry_sha256, validate_registry_binding,
       resolve_profile,
       mint_registered_identity, validate_registered_identity

const SCHEMA = "identity-domain-registry@v1"
const FILE_ENCODING = "autotqft-exact-json-line@v1"
const PROFILE_SET =
    "autotqft-theory-successor-identity-surfaces@v1"
const VALUE_LANGUAGE = "autotqft-exact-json-values@v1"

const DOMAIN = r"\A[a-z0-9][a-z0-9._@/-]*\z"
const NAMESPACE = r"\A[A-Z][A-Z0-9]*\z"
const OBJECT_KIND = r"\A[a-z][a-z0-9_]*\z"
const SHA256 = r"\A[0-9a-f]{64}\z"

const DOCUMENT_FIELDS = Set([
    "activation",
    "entries",
    "file_encoding",
    "profile_set",
    "registry_version",
    "schema",
])
const ENTRY_FIELDS = Set([
    "canonicalizer",
    "digest_algorithm",
    "domain",
    "equivalence_ruleset",
    "identity_profile",
    "namespace",
    "object_kind",
    "value_language",
])

function profile_key(
        object_kind,
        identity_profile,
        equivalence_ruleset,
        canonicalizer = CanonicalIdentity.CANONICALIZER)
    values = (
        object_kind,
        identity_profile,
        equivalence_ruleset,
        canonicalizer,
    )
    all(value -> value isa AbstractString && !isempty(value), values) ||
        error("identity-domain profile key is invalid")
    Tuple(String(value) for value in values)
end

function validate_registry(registry; require_released = false)
    registry isa AbstractDict ||
        error("invalid identity-domain registry document")
    Set(String.(keys(registry))) == DOCUMENT_FIELDS &&
        get(registry, "schema", nothing) == SCHEMA &&
        get(registry, "file_encoding", nothing) == FILE_ENCODING &&
        get(registry, "profile_set", nothing) == PROFILE_SET &&
        get(registry, "registry_version", nothing) isa AbstractString &&
        occursin(
            r"\Aautotqft-identity-domains@[a-z0-9.-]+\z",
            String(registry["registry_version"])) &&
        get(registry, "activation", nothing) in
            ("proposal-only", "released") &&
        get(registry, "entries", nothing) isa AbstractVector &&
        !isempty(registry["entries"]) ||
        error("invalid identity-domain registry document")
    require_released &&
        registry["activation"] != "released" &&
        error("proposal identity-domain registry has no product authority")

    keys_seen = Tuple{String,String,String,String}[]
    domains = String[]
    for entry in registry["entries"]
        entry isa AbstractDict &&
            Set(String.(keys(entry))) == ENTRY_FIELDS &&
            get(entry, "canonicalizer", nothing) ==
                CanonicalIdentity.CANONICALIZER &&
            get(entry, "digest_algorithm", nothing) ==
                CanonicalIdentity.DIGEST_ALGORITHM &&
            get(entry, "value_language", nothing) == VALUE_LANGUAGE &&
            get(entry, "domain", nothing) isa AbstractString &&
            occursin(DOMAIN, String(entry["domain"])) &&
            get(entry, "namespace", nothing) isa AbstractString &&
            occursin(NAMESPACE, String(entry["namespace"])) &&
            get(entry, "object_kind", nothing) isa AbstractString &&
            occursin(OBJECT_KIND, String(entry["object_kind"])) &&
            get(entry, "identity_profile", nothing) isa AbstractString &&
            !isempty(entry["identity_profile"]) &&
            get(entry, "equivalence_ruleset", nothing) isa AbstractString &&
            !isempty(entry["equivalence_ruleset"]) ||
            error("invalid identity-domain registry entry")
        push!(
            keys_seen,
            profile_key(
                entry["object_kind"],
                entry["identity_profile"],
                entry["equivalence_ruleset"],
                entry["canonicalizer"]))
        push!(domains, String(entry["domain"]))
    end
    keys_seen == sort(keys_seen) &&
        length(Set(keys_seen)) == length(keys_seen) ||
        error(
            "identity-domain registry profile keys are duplicated or unordered")
    length(Set(domains)) == length(domains) ||
        error(
            "one identity domain is assigned to multiple scientific profiles")
    CanonicalIdentity.canonical_bytes(registry)
    registry
end

function registry_file_bytes(registry)
    validate_registry(registry)
    vcat(CanonicalIdentity.canonical_bytes(registry), UInt8('\n'))
end

function load_registry(
        path::AbstractString;
        expected_sha256 = nothing,
        require_released = false)
    raw = read(path)
    registry = CanonicalIdentity.loads_exact_json(String(copy(raw)))
    validate_registry(
        registry; require_released = require_released)
    raw == registry_file_bytes(registry) ||
        error(
            "identity-domain registry file is not canonical exact JSON line")
    digest = SHA.bytes2hex(SHA.sha256(raw))
    if expected_sha256 !== nothing
        expected_sha256 isa AbstractString &&
            occursin(SHA256, String(expected_sha256)) &&
            digest == String(expected_sha256) ||
            error(
                "identity-domain registry bytes differ from the bound digest")
    end
    registry
end

registry_sha256(registry) =
    SHA.bytes2hex(SHA.sha256(registry_file_bytes(registry)))

function validate_registry_binding(registry, expected_sha256)
    expected_sha256 isa AbstractString &&
        occursin(SHA256, String(expected_sha256)) &&
        registry_sha256(registry) == String(expected_sha256) ||
        error(
            "in-memory identity-domain registry differs from " *
            "the bound digest")
    registry
end

function resolve_profile(
        registry;
        object_kind,
        identity_profile,
        equivalence_ruleset,
        canonicalizer = CanonicalIdentity.CANONICALIZER,
        expected_registry_sha256 = nothing)
    validate_registry(registry)
    expected_registry_sha256 === nothing ||
        validate_registry_binding(
            registry, expected_registry_sha256)
    key = profile_key(
        object_kind,
        identity_profile,
        equivalence_ruleset,
        canonicalizer)
    matches = [
        entry
        for entry in registry["entries"]
        if profile_key(
            entry["object_kind"],
            entry["identity_profile"],
            entry["equivalence_ruleset"],
            entry["canonicalizer"]) == key
    ]
    length(matches) == 1 ||
        error("scientific identity profile does not resolve exactly once")
    CanonicalIdentity.loads_exact_json(
        CanonicalIdentity.canonical_json(only(matches)))
end

function _resolve_named_profile(
        registry,
        profile::NamedTuple;
        expected_registry_sha256 = nothing)
    required = Set([
        :object_kind,
        :identity_profile,
        :equivalence_ruleset,
        :canonicalizer,
    ])
    Set(keys(profile)) == required ||
        error("identity-domain profile selector shape is invalid")
    resolve_profile(
        registry;
        object_kind = profile.object_kind,
        identity_profile = profile.identity_profile,
        equivalence_ruleset = profile.equivalence_ruleset,
        canonicalizer = profile.canonicalizer,
        expected_registry_sha256 = expected_registry_sha256)
end

function mint_registered_identity(
        registry, profile::NamedTuple, payload;
        expected_registry_sha256 = nothing)
    entry = _resolve_named_profile(
        registry,
        profile;
        expected_registry_sha256 = expected_registry_sha256)
    CanonicalIdentity.mint_identity(
        entry["domain"], entry["namespace"], payload)
end

function validate_registered_identity(
        registry, profile::NamedTuple, identity;
        expected_registry_sha256 = nothing)
    entry = _resolve_named_profile(
        registry,
        profile;
        expected_registry_sha256 = expected_registry_sha256)
    CanonicalIdentity.validate_identity(
        identity;
        expected_domain = entry["domain"],
        expected_namespace = entry["namespace"])
    identity["canonicalizer"] == entry["canonicalizer"] &&
        identity["digest_algorithm"] == entry["digest_algorithm"] ||
        error("identity envelope differs from its registered profile")
    identity
end

end
