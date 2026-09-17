"""Proposal-only implementation of ADR 0023 canonical identities.

The SHA-256 digest is an address, not an equality oracle.  Persisted writers
must retain the canonical payload and compare complete canonical envelope
bytes before treating an equal identifier as idempotent.
"""
module CanonicalIdentity

import SHA
import Unicode

export canonical_json, canonical_bytes, canonical_envelope,
       canonical_envelope_bytes, identity_id, mint_identity,
       validate_identity, check_equal_id_content,
       compare_identity_for_write, loads_exact_json, load_exact_json,
       IdentityCollisionError, load_identity_domains,
       mint_registered_identity, validate_registered_identity

const SCHEMA = "canonical-identity@v1"
const PROTOCOL = "autotqft-canonical-identity@v1"
const CANONICALIZER = "autotqft-exact-json@v1"
const DIGEST_ALGORITHM = "sha256"
const DOMAIN = r"\A[a-z0-9][a-z0-9._@/-]*\z"
const NAMESPACE = r"\A[A-Z][A-Z0-9]*\z"
const SHA256 = r"\A[0-9a-f]{64}\z"

struct IdentityCollisionError <: Exception
    message::String
end
Base.showerror(io::IO, error::IdentityCollisionError) =
    print(io, error.message)

function _canonical_string(value::AbstractString)
    text = String(value)
    Unicode.normalize(text, :NFC) == text ||
        error("canonical identity strings must already be NFC")
    io = IOBuffer()
    write(io, '"')
    for character in text
        codepoint = Int(character)
        if character == '"'
            write(io, "\\\"")
        elseif character == '\\'
            write(io, "\\\\")
        elseif character == '\b'
            write(io, "\\b")
        elseif character == '\f'
            write(io, "\\f")
        elseif character == '\n'
            write(io, "\\n")
        elseif character == '\r'
            write(io, "\\r")
        elseif character == '\t'
            write(io, "\\t")
        elseif codepoint < 0x20
            write(io, "\\u", lpad(string(codepoint; base = 16), 4, '0'))
        else
            write(io, character)
        end
    end
    write(io, '"')
    String(take!(io))
end

canonical_json(::Nothing) = "null"
canonical_json(value::Bool) = value ? "true" : "false"
canonical_json(value::Integer) = string(value)
canonical_json(value::AbstractString) = _canonical_string(value)
canonical_json(value::Tuple) = canonical_json(collect(value))
canonical_json(value::AbstractVector) =
    "[" * join((canonical_json(item) for item in value), ",") * "]"
function canonical_json(value::AbstractDict)
    all(key -> key isa AbstractString, keys(value)) ||
        error("canonical identity object keys must be strings")
    pairs = [(String(key), value[key]) for key in keys(value)]
    length(Set(first(pair) for pair in pairs)) == length(pairs) ||
        error("canonical identity object keys must be unique strings")
    sort!(pairs; by = first)
    "{" * join(
        (_canonical_string(key) * ":" * canonical_json(item)
         for (key, item) in pairs),
        ",") * "}"
end
canonical_json(value) =
    error(
        "canonical identity payload contains unsupported type " *
        string(typeof(value)))

canonical_bytes(value) =
    Vector{UInt8}(codeunits(canonical_json(value)))

# JSON.jl materializes an object into a Dict by overwriting a repeated key.
# Identity-bearing input therefore cannot use that parser.  This small
# recursive-descent parser recognizes exactly the admitted value language and
# rejects a duplicate before object materialization.
mutable struct _ExactJSONParser
    bytes::Vector{UInt8}
    position::Int
end

_at_end(parser::_ExactJSONParser) =
    parser.position > length(parser.bytes)

function _skip_json_space!(parser::_ExactJSONParser)
    while !_at_end(parser) &&
            parser.bytes[parser.position] in
                (UInt8(0x20), UInt8(0x09), UInt8(0x0a), UInt8(0x0d))
        parser.position += 1
    end
end

function _hex_digit(byte::UInt8)
    UInt8('0') <= byte <= UInt8('9') &&
        return Int(byte - UInt8('0'))
    UInt8('a') <= byte <= UInt8('f') &&
        return 10 + Int(byte - UInt8('a'))
    UInt8('A') <= byte <= UInt8('F') &&
        return 10 + Int(byte - UInt8('A'))
    error("invalid hexadecimal digit in JSON Unicode escape")
end

function _read_hex4!(parser::_ExactJSONParser)
    parser.position + 3 <= length(parser.bytes) ||
        error("truncated JSON Unicode escape")
    value = 0
    for _ in 1:4
        value = 16 * value + _hex_digit(parser.bytes[parser.position])
        parser.position += 1
    end
    value
end

function _parse_json_string!(parser::_ExactJSONParser)
    !_at_end(parser) && parser.bytes[parser.position] == UInt8('"') ||
        error("JSON object key or string must begin with a quote")
    parser.position += 1
    io = IOBuffer()
    while !_at_end(parser)
        byte = parser.bytes[parser.position]
        parser.position += 1
        if byte == UInt8('"')
            text = String(take!(io))
            Unicode.normalize(text, :NFC) == text ||
                error("canonical identity strings must already be NFC")
            return text
        elseif byte == UInt8('\\')
            _at_end(parser) && error("truncated JSON escape")
            escaped = parser.bytes[parser.position]
            parser.position += 1
            if escaped == UInt8('"')
                write(io, '"')
            elseif escaped == UInt8('\\')
                write(io, '\\')
            elseif escaped == UInt8('/')
                write(io, '/')
            elseif escaped == UInt8('b')
                write(io, '\b')
            elseif escaped == UInt8('f')
                write(io, '\f')
            elseif escaped == UInt8('n')
                write(io, '\n')
            elseif escaped == UInt8('r')
                write(io, '\r')
            elseif escaped == UInt8('t')
                write(io, '\t')
            elseif escaped == UInt8('u')
                first_unit = _read_hex4!(parser)
                codepoint = first_unit
                if 0xd800 <= first_unit <= 0xdbff
                    parser.position + 1 <= length(parser.bytes) &&
                        parser.bytes[parser.position] == UInt8('\\') &&
                        parser.bytes[parser.position + 1] == UInt8('u') ||
                        error("high surrogate lacks a low-surrogate JSON escape")
                    parser.position += 2
                    second_unit = _read_hex4!(parser)
                    0xdc00 <= second_unit <= 0xdfff ||
                        error("high surrogate is followed by an invalid low surrogate")
                    codepoint =
                        0x10000 +
                        ((first_unit - 0xd800) << 10) +
                        (second_unit - 0xdc00)
                elseif 0xdc00 <= first_unit <= 0xdfff
                    error("lone low surrogate in JSON string")
                end
                write(io, Char(codepoint))
            else
                error("invalid JSON escape")
            end
        elseif byte < UInt8(0x20)
            error("unescaped control character in JSON string")
        else
            # The input is already a valid Julia String.  Copying every raw
            # UTF-8 byte preserves its scalar sequence exactly.
            write(io, byte)
        end
    end
    error("unterminated JSON string")
end

function _expect_literal!(parser::_ExactJSONParser, literal::String, value)
    bytes = Vector{UInt8}(codeunits(literal))
    stop = parser.position + length(bytes) - 1
    stop <= length(parser.bytes) &&
        parser.bytes[parser.position:stop] == bytes ||
        error("invalid JSON literal")
    parser.position = stop + 1
    value
end

function _parse_json_integer!(parser::_ExactJSONParser)
    start = parser.position
    if parser.bytes[parser.position] == UInt8('-')
        parser.position += 1
        _at_end(parser) && error("truncated JSON integer")
    end
    first_digit = parser.bytes[parser.position]
    if first_digit == UInt8('0')
        parser.position += 1
        !_at_end(parser) &&
            UInt8('0') <= parser.bytes[parser.position] <= UInt8('9') &&
            error("JSON integer has a leading zero")
    elseif UInt8('1') <= first_digit <= UInt8('9')
        parser.position += 1
        while !_at_end(parser) &&
                UInt8('0') <= parser.bytes[parser.position] <= UInt8('9')
            parser.position += 1
        end
    else
        error("invalid JSON integer")
    end
    if !_at_end(parser) &&
            parser.bytes[parser.position] in
                (UInt8('.'), UInt8('e'), UInt8('E'))
        error("floating-point JSON is forbidden in canonical identity")
    end
    parse(
        BigInt,
        String(parser.bytes[start:(parser.position - 1)]))
end

function _parse_json_value!(parser::_ExactJSONParser)
    _skip_json_space!(parser)
    _at_end(parser) && error("missing JSON value")
    byte = parser.bytes[parser.position]
    if byte == UInt8('"')
        return _parse_json_string!(parser)
    elseif byte == UInt8('n')
        return _expect_literal!(parser, "null", nothing)
    elseif byte == UInt8('t')
        return _expect_literal!(parser, "true", true)
    elseif byte == UInt8('f')
        return _expect_literal!(parser, "false", false)
    elseif byte == UInt8('[')
        parser.position += 1
        values = Any[]
        _skip_json_space!(parser)
        if !_at_end(parser) && parser.bytes[parser.position] == UInt8(']')
            parser.position += 1
            return values
        end
        while true
            push!(values, _parse_json_value!(parser))
            _skip_json_space!(parser)
            _at_end(parser) && error("unterminated JSON array")
            delimiter = parser.bytes[parser.position]
            parser.position += 1
            delimiter == UInt8(']') && return values
            delimiter == UInt8(',') ||
                error("JSON array requires a comma or closing bracket")
        end
    elseif byte == UInt8('{')
        parser.position += 1
        values = Dict{String,Any}()
        _skip_json_space!(parser)
        if !_at_end(parser) && parser.bytes[parser.position] == UInt8('}')
            parser.position += 1
            return values
        end
        while true
            _skip_json_space!(parser)
            key = _parse_json_string!(parser)
            haskey(values, key) &&
                error("duplicate JSON key in canonical identity input")
            _skip_json_space!(parser)
            !_at_end(parser) &&
                parser.bytes[parser.position] == UInt8(':') ||
                error("JSON object key lacks a colon")
            parser.position += 1
            values[key] = _parse_json_value!(parser)
            _skip_json_space!(parser)
            _at_end(parser) && error("unterminated JSON object")
            delimiter = parser.bytes[parser.position]
            parser.position += 1
            delimiter == UInt8('}') && return values
            delimiter == UInt8(',') ||
                error("JSON object requires a comma or closing brace")
        end
    elseif byte == UInt8('-') || UInt8('0') <= byte <= UInt8('9')
        return _parse_json_integer!(parser)
    end
    error("unsupported JSON value in canonical identity input")
end

function loads_exact_json(text::AbstractString)
    source = String(text)
    isvalid(source) || error("canonical identity JSON must be valid UTF-8")
    parser = _ExactJSONParser(
        Vector{UInt8}(codeunits(source)), 1)
    value = _parse_json_value!(parser)
    _skip_json_space!(parser)
    _at_end(parser) || error("trailing content after canonical identity JSON")
    # Re-run the value-language serializer so this parsing boundary and direct
    # programmatic construction have exactly the same admitted subset.
    canonical_json(value)
    value
end

load_exact_json(path::AbstractString) =
    loads_exact_json(read(path, String))

function _validate_domain_namespace(domain, namespace)
    domain isa AbstractString && occursin(DOMAIN, String(domain)) ||
        error("canonical identity domain is invalid")
    namespace isa AbstractString &&
        occursin(NAMESPACE, String(namespace)) ||
        error("canonical identity namespace is invalid")
    nothing
end

function canonical_envelope(domain, namespace, payload)
    _validate_domain_namespace(domain, namespace)
    Any[
        PROTOCOL,
        String(domain),
        String(namespace),
        CANONICALIZER,
        payload,
    ]
end

canonical_envelope_bytes(domain, namespace, payload) =
    canonical_bytes(canonical_envelope(domain, namespace, payload))

function identity_id(namespace, digest)
    namespace isa AbstractString &&
        occursin(NAMESPACE, String(namespace)) ||
        error("canonical identity namespace is invalid")
    digest isa AbstractString && occursin(SHA256, String(digest)) ||
        error("canonical identity digest is invalid")
    String(namespace) * "2-sha256-" * String(digest)
end

function mint_identity(domain, namespace, payload)
    envelope = canonical_envelope_bytes(domain, namespace, payload)
    digest = SHA.bytes2hex(SHA.sha256(envelope))
    Dict{String,Any}(
        "schema" => SCHEMA,
        "domain" => String(domain),
        "namespace" => String(namespace),
        "canonicalizer" => CANONICALIZER,
        "digest_algorithm" => DIGEST_ALGORITHM,
        "digest" => digest,
        "id" => identity_id(namespace, digest),
        "payload" => payload,
    )
end

function validate_identity(
        identity;
        expected_domain = nothing,
        expected_namespace = nothing)
    identity isa AbstractDict ||
        error("invalid canonical identity shape")
    required = Set([
        "schema", "domain", "namespace", "canonicalizer",
        "digest_algorithm", "digest", "id", "payload"])
    Set(String.(keys(identity))) == required ||
        error("invalid canonical identity shape")
    get(identity, "schema", nothing) == SCHEMA &&
        get(identity, "canonicalizer", nothing) == CANONICALIZER &&
        get(identity, "digest_algorithm", nothing) == DIGEST_ALGORITHM ||
        error("unsupported canonical identity contract")
    domain = identity["domain"]
    namespace = identity["namespace"]
    _validate_domain_namespace(domain, namespace)
    expected_domain === nothing ||
        String(domain) == String(expected_domain) ||
        error("canonical identity domain mismatch")
    expected_namespace === nothing ||
        String(namespace) == String(expected_namespace) ||
        error("canonical identity namespace mismatch")
    envelope =
        canonical_envelope_bytes(domain, namespace, identity["payload"])
    digest = SHA.bytes2hex(SHA.sha256(envelope))
    identity["digest"] == digest ||
        error("canonical identity digest does not bind its payload")
    identity["id"] == identity_id(namespace, digest) ||
        error("canonical identity ID does not bind its digest")
    identity
end

function check_equal_id_content(
        existing_id, existing_canonical_bytes,
        incoming_id, incoming_canonical_bytes)
    existing_id == incoming_id || return false
    existing_canonical_bytes == incoming_canonical_bytes ||
        throw(IdentityCollisionError(
            "equal canonical identity has different canonical bytes"))
    true
end

function compare_identity_for_write(existing, incoming)
    validate_identity(existing)
    validate_identity(incoming)
    check_equal_id_content(
        existing["id"],
        canonical_envelope_bytes(
            existing["domain"],
            existing["namespace"],
            existing["payload"]),
        incoming["id"],
        canonical_envelope_bytes(
            incoming["domain"],
            incoming["namespace"],
            incoming["payload"]))
end

const DOMAIN_PROFILE_FIELDS =
    (:object_kind, :identity_profile, :equivalence_ruleset, :canonicalizer)

"""An immutable, once-checked table of proposal-only identity domains.

The binding identifies data, not current code or category validity. Scientific
callers select a profile from this value; no mutable registry, registration or
product-activation API crosses into ordinary identity computation.
"""
struct IdentityDomains
    entries::Tuple
    registry_sha256::String
    registry_version::String

    function IdentityDomains(raw::Vector{UInt8}, expected_sha256::AbstractString)
        document = loads_exact_json(String(copy(raw)))
        document isa AbstractDict && Set(keys(document)) == Set([
            "activation", "entries", "file_encoding", "profile_set",
            "registry_version", "schema"]) &&
            document["schema"] == "identity-domain-registry@v1" &&
            document["file_encoding"] == "autotqft-exact-json-line@v1" &&
            document["profile_set"] == "autotqft-theory-successor-identity-surfaces@v1" &&
            document["activation"] == "proposal-only" &&
            document["registry_version"] isa AbstractString &&
            occursin(r"\Aautotqft-identity-domains@[a-z0-9.-]+\z", document["registry_version"]) &&
            document["entries"] isa AbstractVector && !isempty(document["entries"]) ||
            error("invalid proposal-only identity-domain table")
        fields = (:canonicalizer, :digest_algorithm, :domain, :equivalence_ruleset,
                  :identity_profile, :namespace, :object_kind, :value_language)
        entries, profile_keys, domains = NamedTuple[], NTuple{4,String}[], String[]
        for row in document["entries"]
            row isa AbstractDict && Set(keys(row)) == Set(String.(fields)) &&
                all(value -> value isa AbstractString && !isempty(value), values(row)) ||
                error("invalid identity-domain entry")
            entry = NamedTuple{fields}(Tuple(String(row[String(key)]) for key in fields))
            entry.canonicalizer == CANONICALIZER &&
                entry.digest_algorithm == DIGEST_ALGORITHM &&
                entry.value_language == "autotqft-exact-json-values@v1" &&
                occursin(DOMAIN, entry.domain) && occursin(NAMESPACE, entry.namespace) &&
                occursin(r"\A[a-z][a-z0-9_]*\z", entry.object_kind) ||
                error("invalid identity-domain entry")
            push!(entries, entry)
            push!(profile_keys, Tuple(getproperty(entry, key) for key in DOMAIN_PROFILE_FIELDS))
            push!(domains, entry.domain)
        end
        issorted(profile_keys) && length(Set(profile_keys)) == length(profile_keys) ||
            error("identity-domain profile keys are duplicated or unordered")
        length(Set(domains)) == length(domains) ||
            error("one identity domain is assigned to multiple scientific profiles")
        raw == vcat(canonical_bytes(document), UInt8('\n')) ||
            error("identity-domain table is not canonical exact JSON line")
        occursin(SHA256, expected_sha256) &&
            SHA.bytes2hex(SHA.sha256(raw)) == expected_sha256 ||
            error("identity-domain table differs from the bound digest")
        new(Tuple(entries), String(expected_sha256), String(document["registry_version"]))
    end
end

load_identity_domains(path::AbstractString; expected_sha256) =
    IdentityDomains(read(path), expected_sha256)

function _registered_profile(domains::IdentityDomains, profile::NamedTuple)
    Set(keys(profile)) == Set(DOMAIN_PROFILE_FIELDS) &&
        all(value -> value isa AbstractString && !isempty(value), values(profile)) ||
        error("identity-domain profile selector shape is invalid")
    key = Tuple(getproperty(profile, field) for field in DOMAIN_PROFILE_FIELDS)
    index = findfirst(domains.entries) do entry
        Tuple(getproperty(entry, field) for field in DOMAIN_PROFILE_FIELDS) == key
    end
    index === nothing && error("scientific identity profile does not resolve exactly once")
    domains.entries[index]
end

function mint_registered_identity(domains::IdentityDomains, profile::NamedTuple, payload)
    entry = _registered_profile(domains, profile)
    mint_identity(entry.domain, entry.namespace, payload)
end

function validate_registered_identity(domains::IdentityDomains, profile::NamedTuple, identity)
    entry = _registered_profile(domains, profile)
    # Recompute the entire identity preimage on every use. Only the immutable
    # data table is already checked; a new identity is never a cached proof.
    validate_identity(identity; expected_domain=entry.domain, expected_namespace=entry.namespace)
end

end
