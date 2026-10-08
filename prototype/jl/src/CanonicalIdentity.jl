"""Proposal-only implementation of ADR 0023 canonical identities.

The SHA-256 digest is an address, not an equality oracle.  Persisted writers
must retain the canonical payload and compare complete canonical envelope
bytes before treating an equal identifier as idempotent.
"""
module CanonicalIdentity

import SHA

export canonical_json, canonical_bytes, canonical_envelope,
       canonical_envelope_bytes, identity_id, mint_identity,
       validate_identity, check_equal_id_content,
       compare_identity_for_write, loads_exact_json, load_exact_json,
       IdentityCollisionError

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
    # Preserve opaque text and mathematical labels, including decomposed
    # Unicode. Deterministic serialization is not Unicode normalization.
    isvalid(text) || error("canonical identity strings must be valid UTF-8")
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
            isvalid(text) || error("canonical identity strings must be valid UTF-8")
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

end
