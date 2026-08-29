"""Fusion-category (pentagon), braided (hexagon) and modular (S/T, central charge) checkers for the
Julia/Oscar verifier. Exact over Nemo QQBar (Calcium): every residual is decided by `iszero` -- no
primitive-element field build, and QQBar's native sqrt / conj / det carry the modular data directly.
Faithful ports of the Python verify_* checkers. A missing / unrecognised symbol -> INPUT_INCOMPLETE."""
module Verify
include(joinpath(@__DIR__, "Exact.jl"))
using .Exact, Nemo
import JSON
export verify_based_ring, verify_fusion_category, verify_braided,
       verify_braided_v2,
       verify_modular, verify_modular_children,
       verify_closed_scalar_object,
       verify_pivotal_refinement,
       verify_pivotal_refinement_v2, pivotal_character_system,
       pivotal_character_system_v2, verify_balanced_refinement,
       verify_balanced_refinement_v2, balancing_character_system,
       balancing_character_system_v2,
       verify_balanced_pivotal_lineage,
       verify_balanced_pivotal_lineage_v2,
       verify_balanced_pivotal_action_equivariance,
       verify_balanced_pivotal_action_equivariance_v2,
       verify_compatible_unitary_witness,
       verify_compatible_unitary_witness_v2,
       verify_unitary_ribbon_child,
       verify_unitary_ribbon_child_v2,
       verify_refinement_character_solution_list, rebuild_algnum,
       load_spec_document

const QQBAR = QQBarField()
const DRINFELD_LINEAGE_CONVENTION =
    "egno-8.30__bartlett-pairing-fair__source-row-r@v1"
const UNITARY_RIBBON_IDENTIFICATION_PROFILE =
    "galindo-3.2-3.4-3.5__positive-dimension-child-identification@v1"
const SPEC_FIELDS = Set([
    "schema", "ring", "cat", "labels", "unit", "N", "F", "R",
    "unrecognised", "multiplicity_free"])
const SPEC_V3_FIELDS = union(SPEC_FIELDS, Set(["indexing"]))

_is_json_integer(x) = x isa Integer && !(x isa Bool)
_is_json_number(x) = x isa Real && !(x isa Bool) && isfinite(x)

"""A proved violation of the specification byte or value contract.

Unexpected parser, backend, resource, or implementation failures must not use
this type: the public verifier conservatively reports those as ``UNRESOLVED``.
"""
struct SpecificationInputError <: Exception
    message::String
end
Base.showerror(io::IO, error::SpecificationInputError) =
    print(io, error.message)

struct VerifierCapabilityError <: Exception
    message::String
end
Base.showerror(io::IO, error::VerifierCapabilityError) =
    print(io, error.message)

"""Dictionary used only while materializing a scientific JSON specification.

`JSON.jl` normally overwrites an earlier member with the same key.  That makes
the mathematical input depend on parser policy before the exact checker sees
it.  This type rejects the second occurrence during materialization, including
inside nested F/R algebraic-value objects.  It deliberately accepts the full
ordinary JSON number grammar because frozen spec@v1/v2 compatibility inputs
still contain finite-decimal selectors; their existing field validators remain
responsible for the legacy numeric contract.
"""
mutable struct _UniqueJSONDict <: AbstractDict{String,Any}
    data::Dict{String,Any}
end
_UniqueJSONDict() =
    _UniqueJSONDict(Dict{String,Any}())
Base.length(document::_UniqueJSONDict) =
    length(document.data)
Base.iterate(document::_UniqueJSONDict, state...) =
    iterate(document.data, state...)
Base.getindex(document::_UniqueJSONDict, key) =
    document.data[String(key)]
Base.haskey(document::_UniqueJSONDict, key) =
    haskey(document.data, String(key))
function Base.setindex!(
        document::_UniqueJSONDict, value, key)
    canonical_key = String(key)
    haskey(document.data, canonical_key) &&
        throw(SpecificationInputError(
            "duplicate JSON key '$canonical_key' in exact specification"))
    document.data[canonical_key] = value
    document
end

_plain_json(value::_UniqueJSONDict) =
    Dict{String,Any}(
        key => _plain_json(item)
        for (key, item) in value)
_plain_json(value::AbstractVector) =
    Any[_plain_json(item) for item in value]
_plain_json(value) = value

"""Parse one spec document without silently overwriting duplicate JSON keys.

Reading the file is deliberately outside the syntax-error adapter: a missing
or unreadable file is an operational failure, not proof that its intended
scientific contents are invalid. Known JSON syntax exceptions are converted
to the typed input-contract error; unexpected failures propagate.
"""
function load_spec_document(path)
    bytes = read(path, String)
    parsed = try
        JSON.parse(bytes; dicttype = _UniqueJSONDict)
    catch error
        error isa SpecificationInputError &&
            rethrow()
        (error isa ArgumentError || error isa BoundsError) ||
            rethrow()
        throw(SpecificationInputError(
            "invalid JSON specification: " *
            sprint(showerror, error)))
    end
    _plain_json(parsed)
end

"""Canonical JSON rational syntax used for exact phase invariants."""
function _rational_string(q)
    p, d = numerator(q), denominator(q)
    d == 1 ? string(p) : string(p) * "/" * string(d)
end

"""Exact phase h in [0,1) for a QQBar root of unity z = exp(2πih)."""
function _root_of_unity_phase(z)
    n, k = root_of_unity_as_args(z)
    Nemo.QQ(k, n)
end

function _exact_fields(x, expected, what)
    x isa AbstractDict || throw(SpecificationInputError("$what must be an object"))
    actual = Set(keys(x))
    actual == Set(expected) ||
        throw(SpecificationInputError("$what has fields $(sort!(collect(actual))); expected $(sort!(collect(expected)))"))
end

function _machine_integer(x, what)
    _is_json_integer(x) || throw(SpecificationInputError("$what must be an integer (booleans are not integers)"))
    typemin(Int) <= x <= typemax(Int) ||
        throw(VerifierCapabilityError(
            "$what is mathematically valid but outside this verifier's " *
            "addressable integer range"))
    Int(x)
end

function rebuild(x)
    x isa AbstractDict || throw(SpecificationInputError("algebraic number must be an object"))
    fields = Set(keys(x))
    if fields == Set(["rat"])
        rat = x["rat"]
        rat isa AbstractVector && length(rat) == 2 ||
            throw(SpecificationInputError("rational value must be {rat:[numerator,denominator]}"))
        all(_is_json_integer, rat) ||
            throw(SpecificationInputError("rational numerator and denominator must be integers (not booleans)"))
        rat[2] != 0 || throw(SpecificationInputError("rational denominator must be nonzero"))
        return QQb(Nemo.QQ(rat[1], rat[2]))
    elseif fields == Set(["coeffs", "re", "im"])
        raw = x["coeffs"]
        raw isa AbstractVector && length(raw) >= 2 ||
            throw(SpecificationInputError("algebraic polynomial must contain at least two coefficients"))
        all(_is_json_integer, raw) ||
            throw(SpecificationInputError("algebraic polynomial coefficients must be integers (not booleans)"))
        raw[end] != 0 || throw(SpecificationInputError("algebraic polynomial has zero leading coefficient"))
        _is_json_number(x["re"]) && _is_json_number(x["im"]) ||
            throw(SpecificationInputError("algebraic root selector must contain finite real numbers"))
        return qqbar_from(BigInt.(raw), x["re"], x["im"])
    end
    throw(SpecificationInputError(
        "algebraic number must use exactly one of {rat} or {coeffs,re,im}"))
end

"""Rebuild an algebraic value under the exact-root `spec@v3` contract."""
function rebuild_exact(x)
    x isa AbstractDict ||
        throw(SpecificationInputError("algebraic number must be an object"))
    fields = Set(keys(x))
    if fields == Set(["rat"])
        rat = x["rat"]
        rat isa AbstractVector && length(rat) == 2 ||
            throw(SpecificationInputError(
                "rational value must be {rat:[numerator,denominator]}"))
        all(_is_json_integer, rat) ||
            throw(SpecificationInputError(
                "rational numerator and denominator must be integers (not booleans)"))
        rat[2] > 0 ||
            throw(SpecificationInputError(
                "exact rational denominator must be positive"))
        gcd(abs(BigInt(rat[1])), BigInt(rat[2])) == 1 ||
            throw(SpecificationInputError(
                "exact rational value must be reduced"))
        return QQb(Nemo.QQ(rat[1], rat[2]))
    elseif fields ==
           Set(["coeffs", "root_order", "root_index"])
        raw = x["coeffs"]
        raw isa AbstractVector && length(raw) >= 3 ||
            throw(SpecificationInputError(
                "indexed algebraic polynomial must contain at least three coefficients"))
        all(_is_json_integer, raw) ||
            throw(SpecificationInputError(
                "indexed algebraic polynomial coefficients must be integers (not booleans)"))
        _is_json_integer(x["root_index"]) ||
            throw(SpecificationInputError(
                "algebraic root index must be an integer (not a boolean)"))
        x["root_order"] isa String ||
            throw(SpecificationInputError(
                "algebraic root order must be a string"))
        return qqbar_from_root_index(
            BigInt.(raw), x["root_order"],
            BigInt(x["root_index"]))
    end
    throw(SpecificationInputError(
        "exact algebraic number must use exactly one of {rat} or " *
        "{coeffs,root_order,root_index}"))
end

"""Per-spec decoder for repeated exact algebraic literals.

The cache key preserves the complete parsed JSON structure, including scalar
types.  A miss still passes through `rebuild_exact`, so schema, canonicality,
irreducibility, root enumeration, and exact root selection remain unchanged.
Only a structurally identical complete value literal already admitted in this
same load may reuse its reconstruction as a private copy source; each loaded
coordinate still receives an independent mutable QQBar element. JSON object
key order is not part of the literal identity.
"""
mutable struct _ExactSpecValueDecoder
    values::Dict{Any,QQBarFieldElem}
    tokens::Dict{Any,Int}
    token_values::Vector{QQBarFieldElem}
    hits::Int
    misses::Int
end

_ExactSpecValueDecoder() =
    _ExactSpecValueDecoder(
        Dict{Any,QQBarFieldElem}(), Dict{Any,Int}(),
        QQBarFieldElem[QQb(0), QQb(1)], 0, 0)

function _exact_literal_key(value)
    if value isa AbstractDict
        entries = [
            (String(key), _exact_literal_key(item))
            for (key, item) in value]
        sort!(entries; by = first)
        return (:object, Tuple(entries))
    elseif value isa AbstractVector
        return (
            :array,
            Tuple(_exact_literal_key(item) for item in value))
    end
    (:scalar, typeof(value), value)
end

function _decode_exact_spec_value_and_token!(
        decoder::_ExactSpecValueDecoder, value)
    key = _exact_literal_key(value)
    if haskey(decoder.values, key)
        decoder.hits += 1
        # QQBarFieldElem is mutable.  Cache the expensive exact-root
        # reconstruction, not object identity: every loaded coordinate keeps
        # the independent element semantics of a fresh rebuild.
        return deepcopy(decoder.values[key]), decoder.tokens[key]
    end
    decoded = rebuild_exact(value)
    # Keep a private source for subsequent copies so the first returned
    # coordinate can never mutate the cached representative.
    decoder.values[key] = deepcopy(decoded)
    token = if iszero(decoded)
        1
    elseif isone(decoded)
        2
    else
        push!(decoder.token_values, deepcopy(decoded))
        length(decoder.token_values)
    end
    decoder.tokens[key] = token
    decoder.misses += 1
    decoded, token
end

function _decode_exact_spec_value!(decoder::_ExactSpecValueDecoder, value)
    decoded, _ = _decode_exact_spec_value_and_token!(decoder, value)
    decoded
end

function _decode_exact_spec_value!(
        decoder::_ExactSpecValueDecoder, value,
        progress, coordinate; orientation)
    try
        decoded = _decode_exact_spec_value!(decoder, value)
        _advance_equation_progress!(
            progress, coordinate; orientation = orientation)
        decoded
    catch
        _fail_equation_progress!(
            progress, coordinate; orientation = orientation)
        rethrow()
    end
end

function _decode_exact_spec_value_and_token!(
        decoder::_ExactSpecValueDecoder, value,
        progress, coordinate; orientation)
    try
        decoded = _decode_exact_spec_value_and_token!(decoder, value)
        _advance_equation_progress!(
            progress, coordinate; orientation = orientation)
        decoded
    catch
        _fail_equation_progress!(
            progress, coordinate; orientation = orientation)
        rethrow()
    end
end

"""Rebuild an algebraic value carried outside a versioned spec envelope.

Knowledge-base payloads and spine inputs preserve the value object but do not
repeat the enclosing spec version. Dispatch is therefore by the two disjoint
field sets. Legacy finite-decimal selectors remain readable; new exact-root
values never pass through the legacy selector.
"""
function rebuild_algnum(x)
    x isa AbstractDict ||
        throw(SpecificationInputError("algebraic number must be an object"))
    fields = Set(keys(x))
    if fields == Set(["rat"])
        # The exact reader is stricter (reduced pair, positive denominator) and
        # every new serializer emits that form. A noncanonical historical
        # rational remains a legacy compatibility input.
        rat = x["rat"]
        if (rat isa AbstractVector && length(rat) == 2 &&
                all(_is_json_integer, rat) && rat[2] > 0 &&
                gcd(abs(BigInt(rat[1])), BigInt(rat[2])) == 1)
            return rebuild_exact(x)
        end
        return rebuild(x)
    elseif fields == Set(["coeffs", "root_order", "root_index"])
        return rebuild_exact(x)
    elseif fields == Set(["coeffs", "re", "im"])
        return rebuild(x)
    end
    throw(SpecificationInputError(
        "unsupported algebraic-number field set outside a spec envelope"))
end

function _load_common(path, expected_schema;
                      expected_fields = SPEC_FIELDS,
                      document = nothing)
    j = document === nothing ?
        load_spec_document(path) :
        document
    _exact_fields(
        j, expected_fields, "$expected_schema document")
    j["schema"] == expected_schema ||
        throw(SpecificationInputError("expected a $expected_schema document"))
    j["ring"] isa String || throw(SpecificationInputError("ring must be a string"))
    j["cat"] isa String || throw(SpecificationInputError("cat must be a string"))

    raw_labels = j["labels"]
    raw_labels isa AbstractVector && !isempty(raw_labels) ||
        throw(SpecificationInputError("labels must be a non-empty array"))
    all(x -> x isa String && !isempty(x) && !occursin("|", x), raw_labels) ||
        throw(SpecificationInputError("every label must be a non-empty string without '|'"))
    labels = Vector{String}(raw_labels)
    length(Set(labels)) == length(labels) ||
        throw(SpecificationInputError("basis labels must be unique"))
    j["unit"] isa String || throw(SpecificationInputError("unit must be a string"))
    unit = j["unit"]
    unit in labels || throw(SpecificationInputError("unit must be one of the basis labels"))

    raw_N = j["N"]
    raw_N isa AbstractVector || throw(SpecificationInputError("N must be an array"))
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in raw_N
        t isa AbstractVector && length(t) == 4 ||
            throw(SpecificationInputError("fusion coefficient row is not a 4-tuple"))
        all(x -> x isa String, t[1:3]) ||
            throw(SpecificationInputError("fusion coefficient labels must be strings"))
        key = (t[1], t[2], t[3])
        all(x -> x in labels, key) ||
            throw(SpecificationInputError("fusion coefficient $(join(key, '|')) uses a label outside the basis"))
        haskey(Nd, key) && throw(SpecificationInputError("duplicate fusion coefficient $(join(key, '|'))"))
        n = _machine_integer(t[4], "fusion multiplicity N[$(join(key, ','))]")
        n >= 0 || throw(SpecificationInputError("fusion multiplicity N[$(join(key, ','))] must be nonnegative"))
        Nd[key] = n
    end

    j["F"] isa AbstractDict || throw(SpecificationInputError("F must be an object"))
    j["R"] isa AbstractDict || throw(SpecificationInputError("R must be an object"))
    raw_unrecognised = j["unrecognised"]
    raw_unrecognised isa AbstractVector && all(x -> x isa String, raw_unrecognised) ||
        throw(SpecificationInputError("unrecognised must be an array of strings"))
    j["multiplicity_free"] isa Bool ||
        throw(SpecificationInputError("multiplicity_free must be a boolean"))
    multiplicity_free = j["multiplicity_free"]
    multiplicity_free && any(n > 1 for n in values(Nd)) &&
        throw(SpecificationInputError(
            "multiplicity_free=true contradicts a fusion coefficient greater than one"))
    return j, labels, unit, Nd, Vector{String}(raw_unrecognised), multiplicity_free
end

function _load_spec_envelope(path; document = nothing)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(
            path, "spec@v1";
            document = document)
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 6 || throw(SpecificationInputError("F-symbol key $k does not have 6 segments"))
        all(a -> a in labels, p) ||
            throw(SpecificationInputError("F-symbol key $k contains a label outside the basis"))
        key = NTuple{6,String}(p)
        haskey(F, key) && throw(SpecificationInputError("duplicate logical F-symbol key $k"))
        F[key] = rebuild(x)
    end
    R = Dict{NTuple{3,String},QQBarFieldElem}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 3 || throw(SpecificationInputError("R-symbol key $k does not have 3 segments"))
        all(a -> a in labels, p) ||
            throw(SpecificationInputError("R-symbol key $k contains a label outside the basis"))
        key = NTuple{3,String}(p)
        haskey(R, key) && throw(SpecificationInputError("duplicate logical R-symbol key $k"))
        R[key] = rebuild(x)
    end
    return (data = (labels, unit, Nd, F, R),
            unrecognised = unrecognised,
            multiplicity_free = multiplicity_free)
end

function _load_spec_v3_scalar_envelope(
        path; document = nothing, progress = nothing)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(
            path, "spec@v3";
            expected_fields = SPEC_V3_FIELDS,
            document = document)
    j["indexing"] == "scalar@v1" ||
        throw(SpecificationInputError(
            "scalar checker requires spec@v3 indexing=scalar@v1"))
    multiplicity_free ||
        throw(SpecificationInputError(
            "spec@v3 scalar indexing requires multiplicity_free=true"))
    any(n > 1 for n in values(Nd)) &&
        throw(SpecificationInputError(
            "spec@v3 scalar indexing cannot carry fusion multiplicity N>1"))
    exact_progress = _start_equation_progress(
        progress, "EXACT_SPEC_VALUE_RECONSTRUCTION",
        () -> length(j["F"]) + length(j["R"]))
    decoder = _ExactSpecValueDecoder()
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 6 ||
            throw(SpecificationInputError(
                "F-symbol key $k does not have 6 segments"))
        all(a -> a in labels, p) ||
            throw(SpecificationInputError(
                "F-symbol key $k contains a label outside the basis"))
        key = NTuple{6,String}(p)
        haskey(F, key) &&
            throw(SpecificationInputError(
                "duplicate logical F-symbol key $k"))
        F[key] = _decode_exact_spec_value!(
            decoder, x, exact_progress, k;
            orientation = "F")
    end
    R = Dict{NTuple{3,String},QQBarFieldElem}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 3 ||
            throw(SpecificationInputError(
                "R-symbol key $k does not have 3 segments"))
        all(a -> a in labels, p) ||
            throw(SpecificationInputError(
                "R-symbol key $k contains a label outside the basis"))
        key = NTuple{3,String}(p)
        haskey(R, key) &&
            throw(SpecificationInputError(
                "duplicate logical R-symbol key $k"))
        R[key] = _decode_exact_spec_value!(
            decoder, x, exact_progress, k;
            orientation = "R")
    end
    _finish_equation_progress!(
        exact_progress;
        unique_values = length(decoder.values),
        cache_hits = decoder.hits,
        cache_misses = decoder.misses)
    (
        data = (labels, unit, Nd, F, R),
        unrecognised = unrecognised,
        multiplicity_free = multiplicity_free)
end

function _spec_schema(doc)
    schema = get(doc, "schema", nothing)
    schema isa String ||
        throw(SpecificationInputError(
            "exact specification has no string schema"))
    schema
end

function _load_scalar_spec_envelope(path; progress = nothing)
    document = load_spec_document(path)
    schema = _spec_schema(document)
    loaded = if schema == "spec@v1"
        _load_spec_envelope(
            path; document = document)
    elseif schema == "spec@v3"
        _load_spec_v3_scalar_envelope(
            path; document = document, progress = progress)
    else
        throw(SpecificationInputError(
            "scalar checker supports spec@v1 and scalar spec@v3"))
    end
    # Retain only the validated envelope kind, not a second raw JSON tree.
    # Strict fresh replay can therefore enforce its spec@v3 boundary without
    # parsing the same scientific artifact again.
    merge(loaded, (schema = schema,))
end

load_spec(path) = _load_scalar_spec_envelope(path).data

function _safe_load(loader, path)
    try
        return loader(path), nothing
    catch e
        # User cancellation and process-level memory exhaustion belong to the
        # operational supervisor. Do not convert either into a verifier row.
        (e isa InterruptException || e isa OutOfMemoryError) &&
            rethrow()
        # Verdict detail is persisted by the batch drivers. Keep the useful
        # validation message, but never leak a machine-local absolute path.
        msg = replace(sprint(showerror, e), path => basename(path))
        e isa VerifierCapabilityError &&
            return nothing, (
                :UNRESOLVED,
                "exact-verifier capability boundary: " * msg)
        (e isa SpecificationInputError ||
         e isa Exact.ExactInputError) &&
            return nothing, (
                :INPUT_INVALID,
                "invalid exact specification: " * msg)
        return nothing, (
            :UNRESOLVED,
            "exact-verifier implementation failure (" *
            String(nameof(typeof(e))) * "): " * msg)
    end
end

# ---- Rung 0: based-ring axioms (faithful port of the Python BasedRingProfile@v1 checker). ----
# THE intake gate: every N entering the system -- from the search enumerator, an external-DB adapter,
# or a human -- is an UNTRUSTED proposal until this passes (propose/verify at every layer, layer 0
# included). The dual is DERIVED from the pairing (search proposes only N), so a broken pairing is a
# DISPROVED here, not a missing input. Arbitrary-precision integer arithmetic
# throughout; first violated predicate reported.  In particular, associativity
# must never be evaluated modulo the machine word size.
function verify_based_ring(labels, unit, Nd)
    labels isa AbstractVector ||
        return (:INPUT_INVALID, "based_ring/shape: labels must be an array")
    isempty(labels) && return (:INPUT_INVALID, "based_ring/shape: empty basis")
    all(a -> a isa String && !isempty(a) && !occursin("|", a), labels) ||
        return (:INPUT_INVALID,
                "based_ring/shape: labels must be non-empty strings without '|'")
    length(Set(labels)) == length(labels) || return (:INPUT_INVALID, "based_ring/shape: duplicate basis labels")
    unit isa String || return (:INPUT_INVALID, "based_ring/shape: unit must be a string")
    unit in labels || return (:INPUT_INVALID, "based_ring/shape: unit not in basis")
    Nd isa AbstractDict ||
        return (:INPUT_INVALID, "based_ring/shape: N must be a dictionary")
    exact_N = Dict{Tuple{String,String,String},BigInt}()
    for (key, n) in Nd
        key isa Tuple && length(key) == 3 && all(a -> a isa String, key) ||
            return (:INPUT_INVALID,
                    "based_ring/shape: every N key must be a triple of string labels")
        a, b, c = key
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID, "based_ring/index_closure: ($a,$b,$c) outside basis")
        _is_json_integer(n) ||
            return (:INPUT_INVALID,
                    "based_ring/integrality: N[$a,$b,$c] must be an integer, not $(typeof(n))")
        n >= 0 || return (:INPUT_INVALID, "based_ring/integrality: N[$a,$b,$c]=$n < 0")
        exact_N[(a, b, c)] = BigInt(n)
    end
    zero_N = BigInt(0)
    Nv(a, b, c) = get(exact_N, (a, b, c), zero_N)
    for a in labels, b in labels                       # unit equations N[1,a,b] = N[a,1,b] = delta_ab
        want = a == b ? 1 : 0
        Nv(unit, a, b) == want || return (:DISPROVED, "based_ring/unit: N[1,$a,$b]=$(Nv(unit,a,b)) != $want")
        Nv(a, unit, b) == want || return (:DISPROVED, "based_ring/unit: N[$a,1,$b]=$(Nv(a,unit,b)) != $want")
    end
    dual = Dict{String,String}()                       # simple-unit pairing N[a,b,1] = delta_{b,a*}
    for a in labels
        st = String[]
        for b in labels
            v = Nv(a, b, unit)
            v in (0, 1) || return (:DISPROVED, "based_ring/pairing: N[$a,$b,1]=$v not in {0,1}")
            v == 1 && push!(st, b)
        end
        length(st) == 1 || return (:DISPROVED, "based_ring/pairing: $a has $(length(st)) duals (want exactly 1)")
        dual[a] = st[1]
    end
    dual[unit] == unit || return (:DISPROVED, "based_ring/duality: dual(1)=$(dual[unit]) != 1")
    for a in labels
        dual[dual[a]] == a || return (:DISPROVED, "based_ring/duality: dual(dual($a))=$(dual[dual[a]]) != $a")
    end
    for a in labels, b in labels, c in labels, d in labels   # associativity
        lhs = sum(Nv(a, b, e) * Nv(e, c, d) for e in labels)
        rhs = sum(Nv(b, c, e) * Nv(a, e, d) for e in labels)
        lhs == rhs || return (:DISPROVED, "based_ring/associativity: (a,b,c,d)=($a,$b,$c,$d) LHS=$lhs != RHS=$rhs")
    end
    for a in labels, b in labels, c in labels
        v = Nv(a, b, c)
        v == Nv(dual[b], dual[a], dual[c]) ||          # dual anti-involution vs multiplication
            return (:DISPROVED, "based_ring/dual_anti_mult: N[$a,$b,$c]=$v != N[$(dual[b]),$(dual[a]),$(dual[c])]")
        v == Nv(dual[a], c, b) ||                      # Frobenius reciprocity
            return (:DISPROVED, "based_ring/frobenius: N[$a,$b,$c]=$v != N[$(dual[a]),$c,$b]")
        v == Nv(c, dual[b], a) ||
            return (:DISPROVED, "based_ring/frobenius: N[$a,$b,$c]=$v != N[$c,$(dual[b]),$a]")
    end
    return (:PROVED, "all BasedRingProfile@v1 predicates hold")
end

fk_closure(labels, unit, Nc, Ftab) = begin
    Z = QQb(0); O = QQb(1)
    allowed(a, b, c, d, e, f) = Nc(a, b, e) && Nc(e, c, d) && Nc(b, c, f) && Nc(a, f, d)
    function FK(a, b, c, d, e, f)
        allowed(a, b, c, d, e, f) || return Z
        a == unit && return (e == b && f == d) ? O : Z
        b == unit && return (e == a && f == c) ? O : Z
        c == unit && return (e == d && f == b) ? O : Z
        return get(Ftab, (a, b, c, d, e, f), Z)
    end
    (FK, allowed, Z, O)
end

# ---- spec@v2 multiplicity lane: the matrix-valued pentagon rung (D3.2, docs/design/
# multiplicity.md).  Index convention IS the spec@v2 contract's (db_schema.validate_spec_v2
# is the authoritative bounds judge): F key a|b|c|d|e|f|al|be|ga|de addresses
# [F^{abc}_d]_{(e,al,be),(f,ga,de)} with al<=N^{ab}_e, be<=N^{ec}_d, ga<=N^{bc}_f,
# de<=N^{af}_d.  At all-indices-1 every formula below degenerates EXACTLY to the scalar
# checker (the embedding regression in jl/v2_checker_test.jl locks this).

function load_spec_v2(path)
    _load_matrix_spec_envelope(path).data
end

function _canonical_index(s, key)
    occursin(r"^[1-9][0-9]*$", s) ||
        throw(SpecificationInputError(
            "multiplicity index '$s' in key $key is not a canonical positive decimal integer"))
    v = tryparse(Int, s)
    v === nothing &&
        throw(SpecificationInputError("multiplicity index '$s' in key $key is outside the addressable range"))
    v
end

function _load_spec_v2_envelope(path; document = nothing)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(
            path, "spec@v2";
            document = document)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    FM = Dict{NTuple{6,String},Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 10 || throw(SpecificationInputError("F-symbol key $k does not have 10 segments"))
        all(a -> a in labels, p[1:6]) ||
            throw(SpecificationInputError("F-symbol key $k contains a label outside the basis"))
        a, b, c, d, e, f = p[1:6]
        idx = NTuple{4,Int}(_canonical_index(s, k) for s in p[7:10])
        al, be, ga, de = idx
        (al <= Nv(a, b, e) && be <= Nv(e, c, d) &&
         ga <= Nv(b, c, f) && de <= Nv(a, f, d)) ||
            throw(SpecificationInputError("F-symbol key $k has an out-of-range multiplicity index"))
        block = get!(FM, NTuple{6,String}(p[1:6]),
                     Dict{NTuple{4,Int},QQBarFieldElem}())
        haskey(block, idx) && throw(SpecificationInputError("duplicate logical F-symbol key $k"))
        block[idx] = rebuild(x)
    end
    RM = Dict{NTuple{3,String},Dict{NTuple{2,Int},QQBarFieldElem}}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 5 || throw(SpecificationInputError("R-symbol key $k does not have 5 segments"))
        all(a -> a in labels, p[1:3]) ||
            throw(SpecificationInputError("R-symbol key $k contains a label outside the basis"))
        a, b, c = p[1:3]
        idx = NTuple{2,Int}(_canonical_index(s, k) for s in p[4:5])
        row, col = idx
        (row <= Nv(a, b, c) && col <= Nv(b, a, c)) ||
            throw(SpecificationInputError(
                "R-symbol key $k has an out-of-range source-row or target-column index"))
        block = get!(RM, NTuple{3,String}(p[1:3]),
                     Dict{NTuple{2,Int},QQBarFieldElem}())
        haskey(block, idx) && throw(SpecificationInputError("duplicate logical R-symbol key $k"))
        block[idx] = rebuild(x)
    end
    return (data = (labels, unit, Nd, FM, RM),
            unrecognised = unrecognised,
            multiplicity_free = multiplicity_free)
end

function _load_spec_v3_matrix_envelope(
        path; document = nothing, progress = nothing)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(
            path, "spec@v3";
            expected_fields = SPEC_V3_FIELDS,
            document = document)
    j["indexing"] == "multiplicity@v2" ||
        throw(SpecificationInputError(
            "matrix checker requires spec@v3 indexing=multiplicity@v2"))
    exact_progress = _start_equation_progress(
        progress, "EXACT_SPEC_VALUE_RECONSTRUCTION",
        () -> length(j["F"]) + length(j["R"]))
    decoder = _ExactSpecValueDecoder()
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    F_tokens = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},Int}}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 10 ||
            throw(SpecificationInputError(
                "F-symbol key $k does not have 10 segments"))
        all(a -> a in labels, p[1:6]) ||
            throw(SpecificationInputError(
                "F-symbol key $k contains a label outside the basis"))
        a, b, c, d, e, f = p[1:6]
        idx = NTuple{4,Int}(
            _canonical_index(s, k)
            for s in p[7:10])
        al, be, ga, de = idx
        (al <= Nv(a, b, e) &&
         be <= Nv(e, c, d) &&
         ga <= Nv(b, c, f) &&
         de <= Nv(a, f, d)) ||
            throw(SpecificationInputError(
                "F-symbol key $k has an out-of-range multiplicity index"))
        block = get!(
            FM, NTuple{6,String}(p[1:6]),
            Dict{NTuple{4,Int},QQBarFieldElem}())
        haskey(block, idx) &&
            throw(SpecificationInputError(
                "duplicate logical F-symbol key $k"))
        decoded, token = _decode_exact_spec_value_and_token!(
            decoder, x, exact_progress, k;
            orientation = "F")
        block[idx] = decoded
        get!(
            F_tokens, NTuple{6,String}(p[1:6]),
            Dict{NTuple{4,Int},Int}())[idx] = token
    end
    RM = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},QQBarFieldElem}}()
    R_tokens = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},Int}}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 5 ||
            throw(SpecificationInputError(
                "R-symbol key $k does not have 5 segments"))
        all(a -> a in labels, p[1:3]) ||
            throw(SpecificationInputError(
                "R-symbol key $k contains a label outside the basis"))
        a, b, c = p[1:3]
        idx = NTuple{2,Int}(
            _canonical_index(s, k)
            for s in p[4:5])
        row, col = idx
        (row <= Nv(a, b, c) && col <= Nv(b, a, c)) ||
            throw(SpecificationInputError(
                "R-symbol key $k has an out-of-range source-row or target-column index"))
        block = get!(
            RM, NTuple{3,String}(p[1:3]),
            Dict{NTuple{2,Int},QQBarFieldElem}())
        haskey(block, idx) &&
            throw(SpecificationInputError(
                "duplicate logical R-symbol key $k"))
        decoded, token = _decode_exact_spec_value_and_token!(
            decoder, x, exact_progress, k;
            orientation = "R")
        block[idx] = decoded
        get!(
            R_tokens, NTuple{3,String}(p[1:3]),
            Dict{NTuple{2,Int},Int}())[idx] = token
    end
    _finish_equation_progress!(
        exact_progress;
        unique_values = length(decoder.values),
        cache_hits = decoder.hits,
        cache_misses = decoder.misses)
    (
        data = (labels, unit, Nd, FM, RM),
        unrecognised = unrecognised,
        multiplicity_free = multiplicity_free,
        exact_literal_tokens = (
            F = F_tokens,
            R = R_tokens,
            values = QQBarFieldElem[
                deepcopy(value) for value in decoder.token_values]))
end

function _load_matrix_spec_envelope(path; progress = nothing)
    document = load_spec_document(path)
    schema = _spec_schema(document)
    schema == "spec@v2" &&
        return _load_spec_v2_envelope(
            path; document = document)
    schema == "spec@v3" &&
        return _load_spec_v3_matrix_envelope(
            path; document = document, progress = progress)
    throw(SpecificationInputError(
        "matrix checker supports spec@v2 and multiplicity spec@v3"))
end

function _scalar_metadata_gate(envelope)
    envelope.multiplicity_free ||
        return (:UNSUPPORTED,
                "scalar specification declares matrix-valued/non-scalar data")
    isempty(envelope.unrecognised) ||
        return (:INPUT_INCOMPLETE,
                "exact specification has $(length(envelope.unrecognised)) unrecognised symbols")
    nothing
end

"""Process-local proof state for one exact, basis-labelled N domain.

The key contains the label order, unit, and complete parsed fusion-coefficient
dictionary.  It deliberately omits F/R coordinates and presentation metadata.
Only ``_certify_based_ring_domain_loaded`` can construct a positive state, and
the fusion verifiers below recompare the complete key before consuming it.
This permits one C1 evaluation for several closed presentations over exactly
the same N domain without caching any C3/C4/C5 conclusion.
"""
struct _VerifiedBasedRingDomain
    key::Tuple
end

function _based_ring_domain_key(loaded)
    labels, unit, Nd, _, _ = loaded.data
    # Canonicalise the *complete* coefficient function, rather than the
    # storage convention used by one presentation.  An omitted coefficient
    # and an explicitly supplied zero are the same exact N datum throughout
    # the verifier, so they must name the same reusable C1 domain.
    rows = [
        (a, b, c, BigInt(get(Nd, (a, b, c), 0)))
        for a in labels for b in labels for c in labels]
    (Tuple(labels), unit, Tuple(rows))
end

function _certify_based_ring_domain_loaded(loaded)
    labels, unit, Nd, _, _ = loaded.data
    verdict = verify_based_ring(labels, unit, Nd)
    domain = verdict[1] == :PROVED ?
        _VerifiedBasedRingDomain(_based_ring_domain_key(loaded)) : nothing
    (verdict = verdict, domain = domain)
end

function _consume_based_ring_domain(loaded, domain::_VerifiedBasedRingDomain)
    domain.key == _based_ring_domain_key(loaded) ||
        error("based-ring proof state belongs to another exact N domain")
    nothing
end

# Operational progress for exact verifier phases is deliberately a callback
# rather than verifier output.  The exact verifier owns neither a terminal
# stream nor a persisted progress protocol.  Callers may translate these
# immutable payloads to stderr; callback failure and return values are ignored
# and can never change a verdict.
const _EQUATION_PROGRESS_TARGET_CHECKS = 10_000
const _EQUATION_PROGRESS_MIN_INTERVAL_NS = 900_000_000_000

mutable struct _EquationProgressTracker
    callback::Any
    phase::String
    total::Int
    completed::Int
    check_stride::Int
    next_check::Int
    started_ns::UInt64
    last_report_ns::UInt64
end

function _emit_equation_progress(
        tracker::_EquationProgressTracker, state::String;
        coordinate = nothing, orientation = nothing,
        details...)
    tracker.callback === nothing && return nothing
    try
        now = time_ns()
        payload = (;
            phase = tracker.phase,
            state = state,
            completed = tracker.completed,
            total = tracker.total,
            coordinate = coordinate,
            orientation = orientation,
            elapsed_nanoseconds = Int(now - tracker.started_ns),
            scientific_authority = false,
            execution_authority = false,
            resume_authority = false,
            standalone_authority = false,
            details...,
        )
        tracker.callback(payload)
        tracker.last_report_ns = now
    catch
        tracker.callback = nothing
    end
    nothing
end

function _start_equation_progress(progress, phase, total_builder)
    progress === nothing && return nothing
    total = try
        exact_total = total_builder()
        0 <= exact_total <= typemax(Int) || return nothing
        Int(exact_total)
    catch
        return nothing
    end
    now = time_ns()
    tracker = _EquationProgressTracker(
        progress, String(phase), total, 0,
        max(1, cld(max(total, 1), _EQUATION_PROGRESS_TARGET_CHECKS)),
        total == 0 ? 0 : max(
            1, cld(total, _EQUATION_PROGRESS_TARGET_CHECKS)),
        now, now)
    _emit_equation_progress(tracker, "STARTED")
    tracker
end

@inline function _advance_equation_progress!(
        tracker::Union{Nothing,_EquationProgressTracker}, coordinate;
        orientation = nothing, details...)
    tracker === nothing && return nothing
    tracker.callback === nothing && return nothing
    tracker.completed += 1
    if tracker.completed >= tracker.next_check
        try
            now = time_ns()
            if (now - tracker.last_report_ns >=
                    _EQUATION_PROGRESS_MIN_INTERVAL_NS ||
                    tracker.completed == tracker.total)
                _emit_equation_progress(
                    tracker, "OBSERVED";
                    coordinate = coordinate, orientation = orientation,
                    details...)
            end
        catch
            nothing
        end
        tracker.next_check = min(
            tracker.total,
            tracker.next_check + tracker.check_stride)
    end
    nothing
end

function _fail_equation_progress!(
        tracker::Union{Nothing,_EquationProgressTracker}, coordinate;
        orientation = nothing, details...)
    tracker === nothing && return nothing
    _emit_equation_progress(
        tracker, "FAILED";
        coordinate = coordinate, orientation = orientation,
        details...)
end

function _finish_equation_progress!(
        tracker::Union{Nothing,_EquationProgressTracker};
        details...)
    tracker === nothing && return nothing
    _emit_equation_progress(
        tracker, "RETURNED"; details...)
end

"""Count the exact dense scalar pentagon rows without evaluating F symbols.

This factorized O(rank^5) count is equal to the existing dense traversal's
nine-label support predicate.  It runs only when a caller requests progress;
the ordinary verifier performs no denominator prepass.
"""
function _scalar_pentagon_equation_count(labels, Nc)
    left_output_count = Dict(
        (a, b) => count(f -> Nc(a, b, f), labels)
        for a in labels, b in labels)
    right_input_count = Dict(
        (d, e) => count(g -> Nc(g, d, e), labels)
        for d in labels, e in labels)
    middle_input_count = Dict(
        (a, e) => count(k -> Nc(a, k, e), labels)
        for a in labels, e in labels)
    right_output_count = Dict(
        (c, d) => count(l -> Nc(c, d, l), labels)
        for c in labels, d in labels)
    total = BigInt(0)
    for a in labels, b in labels, c in labels, d in labels, e in labels
        total += (
            BigInt(left_output_count[(a, b)]) *
            right_input_count[(d, e)] *
            middle_input_count[(a, e)] *
            right_output_count[(c, d)])
    end
    total
end

"""Count both exact dense scalar hexagon predicates.

The existing loop evaluates two orientations for every admitted six-label
row.  The free middle label contributes one factor of the categorical rank.
"""
function _scalar_hexagon_predicate_count(labels, Nc)
    row_count = BigInt(0)
    for d in labels
        left_count = count(
            pair -> Nc(pair[1], pair[2], d),
            Iterators.product(labels, labels))
        right_count = count(
            pair -> Nc(pair[1], pair[2], d),
            Iterators.product(labels, labels))
        row_count += BigInt(length(labels)) * left_count * right_count
    end
    2 * row_count
end

"""Count exact matrix-pentagon predicates by sparse fusion-path convolution.

For fixed external labels, the left and right fusion-path multiplicities are
independent. Their dot product over the common output is exactly the number of
external index tuples in the established matrix-pentagon traversal. Precomputing
the nonzero binary products avoids the former dense seven-label scan; progress
observation therefore does not create a large silent prepass of its own.
"""
function _matrix_pentagon_equation_count(labels, Nv)
    rank = length(labels)
    outputs = [Tuple{Int,Int}[] for _ in 1:rank, _ in 1:rank]
    for left in 1:rank, right in 1:rank, target in 1:rank
        multiplicity = Nv(
            labels[left], labels[right], labels[target])
        multiplicity > 0 &&
            push!(outputs[left, right], (target, Int(multiplicity)))
    end

    total = BigInt(0)
    left_paths = zeros(BigInt, rank)
    right_paths = zeros(BigInt, rank)
    for a in 1:rank, b in 1:rank, c in 1:rank, d in 1:rank
        fill!(left_paths, 0)
        fill!(right_paths, 0)
        for (f, first) in outputs[a, b]
            for (g, second) in outputs[f, c]
                for (e, third) in outputs[g, d]
                    left_paths[e] += BigInt(first) * second * third
                end
            end
        end
        for (l, first) in outputs[c, d]
            for (k, second) in outputs[b, l]
                for (e, third) in outputs[a, k]
                    right_paths[e] += BigInt(first) * second * third
                end
            end
        end
        total += sum(
            left_paths[e] * right_paths[e]
            for e in 1:rank)
    end
    total
end

"""Count nonempty square associator blocks checked for exact invertibility."""
function _matrix_associator_invertibility_block_count(labels, Nv)
    total = BigInt(0)
    for a in labels, b in labels, c in labels, d in labels
        row_dimension = sum(
            BigInt(Nv(a, b, e)) * Nv(e, c, d)
            for e in labels)
        column_dimension = sum(
            BigInt(Nv(b, c, f)) * Nv(a, f, d)
            for f in labels)
        row_dimension > 0 && row_dimension == column_dimension &&
            (total += 1)
    end
    total
end

"""Count both matrix-hexagon entry predicates over exact path spaces."""
function _matrix_hexagon_predicate_count(labels, Nv)
    total = BigInt(0)
    for a in labels, b in labels, c in labels, d in labels
        initial_dimension = sum(
            BigInt(Nv(c, a, e)) * Nv(e, b, d)
            for e in labels)
        final_dimension = sum(
            BigInt(Nv(b, c, f)) * Nv(a, f, d)
            for f in labels)
        total += 2 * initial_dimension * final_dimension
    end
    total
end

function _observe_equation_progress_if_due!(
        tracker::Union{Nothing,_EquationProgressTracker}, coordinate;
        orientation = nothing, details...)
    tracker === nothing && return nothing
    tracker.callback === nothing && return nothing
    try
        now = time_ns()
        if (
                tracker.completed == 0 ||
                now - tracker.last_report_ns >=
                    _EQUATION_PROGRESS_MIN_INTERVAL_NS)
            _emit_equation_progress(
                tracker, "OBSERVED";
                coordinate = coordinate, orientation = orientation,
                details...)
        end
    catch
        nothing
    end
    nothing
end

"""Observe one indivisible exact operation without changing its result.

This is the shared boundary for exact algebra calls that do not expose an
internal work counter.  A caller sees the named operation start and return;
if the underlying package call is long, an external liveness monitor can then
attribute that interval to a precise mathematical operation rather than to an
unlabelled verifier black box.  Observer failures remain verdict-inert.
"""
@inline function _observed_exact_operation(
        operation, progress, phase::AbstractString)
    progress === nothing && return operation()
    tracker = _start_equation_progress(progress, phase, () -> 1)
    result = try
        operation()
    catch
        _fail_equation_progress!(
            tracker, (String(phase),); orientation = "EXCEPTION")
        rethrow()
    end
    _advance_equation_progress!(
        tracker, (String(phase),); orientation = "RETURNED")
    _finish_equation_progress!(tracker)
    result
end

# A spec@v3 literal is a canonical exact-root selector, not a floating-point
# approximation.  Equal literal tokens therefore denote equal scalar field
# elements.  Matrix-pentagon products may be collected in the free
# commutative ring on those tokens before the remaining residual is evaluated
# in QQBar.  This removes repeated algebraic operations without weakening the
# predicate: only syntactically identical exact literals cancel formally, and
# every distinct nonempty residual signature still reaches exact QQBar
# arithmetic and `iszero`.
const _EXACT_LITERAL_ZERO_TOKEN = 1
const _EXACT_LITERAL_ONE_TOKEN = 2
const _EXACT_LITERAL_MONOMIAL_CACHE_LIMIT = 100_000
const _EXACT_LITERAL_RESIDUAL_CACHE_LIMIT = 100_000
# Exact row-isometry is an invertibility certificate for a square matrix.  It
# is attempted only at dimensions where the QQBar determinant has already
# shown a material cost; a non-isometry is never a negative verdict and falls
# through to the unchanged exact determinant test.
const _EXACT_LITERAL_ISOMETRY_MIN_DIMENSION = 16
const _ExactLiteralMonomial = NTuple{3,Int}

mutable struct _ExactLiteralResidualReplay
    token_values::Vector{QQBarFieldElem}
    terms::Dict{_ExactLiteralMonomial,BigInt}
    monomial_values::Dict{_ExactLiteralMonomial,QQBarFieldElem}
    residual_verdicts::Dict{Any,Bool}
    formal_zero_predicates::Int
    exact_residual_evaluations::Int
    exact_residual_cache_hits::Int
    monomial_evaluations::Int
    monomial_cache_hits::Int
end

function _ExactLiteralResidualReplay(values)
    length(values) >= 2 ||
        error("exact literal token table omits zero/one representatives")
    iszero(values[_EXACT_LITERAL_ZERO_TOKEN]) ||
        error("exact literal zero token is not zero")
    isone(values[_EXACT_LITERAL_ONE_TOKEN]) ||
        error("exact literal one token is not one")
    _ExactLiteralResidualReplay(
        QQBarFieldElem[deepcopy(value) for value in values],
        Dict{_ExactLiteralMonomial,BigInt}(),
        Dict{_ExactLiteralMonomial,QQBarFieldElem}(),
        Dict{Any,Bool}(), 0, 0, 0, 0, 0)
end

@inline function _exact_literal_pair(left::Int, right::Int)
    (left == _EXACT_LITERAL_ZERO_TOKEN ||
     right == _EXACT_LITERAL_ZERO_TOKEN) && return nothing
    left == _EXACT_LITERAL_ONE_TOKEN &&
        return right == _EXACT_LITERAL_ONE_TOKEN ?
            (0, 0, 0) : (right, 0, 0)
    right == _EXACT_LITERAL_ONE_TOKEN && return (left, 0, 0)
    left <= right ? (left, right, 0) : (right, left, 0)
end

@inline function _exact_literal_monomial(
        first::Int, second::Int,
        third::Int = _EXACT_LITERAL_ONE_TOKEN)
    (first == _EXACT_LITERAL_ZERO_TOKEN ||
     second == _EXACT_LITERAL_ZERO_TOKEN ||
     third == _EXACT_LITERAL_ZERO_TOKEN) && return nothing
    first == _EXACT_LITERAL_ONE_TOKEN &&
        return _exact_literal_pair(second, third)
    second == _EXACT_LITERAL_ONE_TOKEN &&
        return _exact_literal_pair(first, third)
    third == _EXACT_LITERAL_ONE_TOKEN &&
        return _exact_literal_pair(first, second)
    a, b, c = first, second, third
    a > b && ((a, b) = (b, a))
    b > c && ((b, c) = (c, b))
    a > b && ((a, b) = (b, a))
    (a, b, c)
end

@inline function _add_exact_literal_term!(
        replay::_ExactLiteralResidualReplay, coefficient::Int,
        first::Int, second::Int,
        third::Int = _EXACT_LITERAL_ONE_TOKEN)
    monomial = _exact_literal_monomial(first, second, third)
    monomial === nothing && return nothing
    updated = get(replay.terms, monomial, BigInt(0)) + coefficient
    if updated == 0
        delete!(replay.terms, monomial)
    else
        replay.terms[monomial] = updated
    end
    nothing
end

function _exact_literal_monomial_value!(
        replay::_ExactLiteralResidualReplay,
        monomial::_ExactLiteralMonomial)
    if haskey(replay.monomial_values, monomial)
        replay.monomial_cache_hits += 1
        return replay.monomial_values[monomial]
    end
    value = QQb(1)
    for token in monomial
        token == 0 && break
        value = value * replay.token_values[token]
    end
    replay.monomial_evaluations += 1
    length(replay.monomial_values) <
        _EXACT_LITERAL_MONOMIAL_CACHE_LIMIT &&
        (replay.monomial_values[monomial] = value)
    value
end

function _finish_exact_literal_residual!(
        replay::_ExactLiteralResidualReplay)
    if isempty(replay.terms)
        replay.formal_zero_predicates += 1
        return true
    end
    entries = [
        (monomial, coefficient)
        for (monomial, coefficient) in replay.terms]
    sort!(entries; by = first)
    signature = Tuple(entries)
    empty!(replay.terms)
    if haskey(replay.residual_verdicts, signature)
        replay.exact_residual_cache_hits += 1
        return replay.residual_verdicts[signature]
    end
    residual = QQb(0)
    for (monomial, coefficient) in entries
        residual = residual +
            coefficient * _exact_literal_monomial_value!(replay, monomial)
    end
    verdict = iszero(residual)
    replay.exact_residual_evaluations += 1
    length(replay.residual_verdicts) >=
        _EXACT_LITERAL_RESIDUAL_CACHE_LIMIT ||
        (replay.residual_verdicts[signature] = verdict)
    verdict
end

function _exact_literal_replay_stats(
        replay::_ExactLiteralResidualReplay)
    (
        formal_zero_predicates = replay.formal_zero_predicates,
        exact_residual_evaluations = replay.exact_residual_evaluations,
        exact_residual_cache_hits = replay.exact_residual_cache_hits,
        monomial_evaluations = replay.monomial_evaluations,
        monomial_cache_hits = replay.monomial_cache_hits,
        monomial_cache_entries = length(replay.monomial_values),
        monomial_cache_saturated = length(replay.monomial_values) >=
            _EXACT_LITERAL_MONOMIAL_CACHE_LIMIT,
        residual_cache_entries = length(replay.residual_verdicts),
        residual_cache_saturated = length(replay.residual_verdicts) >=
            _EXACT_LITERAL_RESIDUAL_CACHE_LIMIT,
    )
end

"""Build one process-local replay table for exact row-isometry residuals.

Conjugates are appended as private derived tokens.  The existing commutative
literal-polynomial replay can then collect `x * conj(y)` products without
assuming that a conjugate has a structurally identical literal elsewhere in
the input.  Every nonempty residual still reaches exact QQBar arithmetic.
"""
function _exact_literal_isometry_replay(values)
    replay_values = QQBarFieldElem[
        deepcopy(value) for value in values]
    conjugate_tokens = Vector{Int}(undef, length(values))
    for token in eachindex(values)
        if token == _EXACT_LITERAL_ZERO_TOKEN ||
                token == _EXACT_LITERAL_ONE_TOKEN
            conjugate_tokens[token] = token
        else
            push!(
                replay_values,
                conj(deepcopy(values[token])))
            conjugate_tokens[token] = length(replay_values)
        end
    end
    (
        replay = _ExactLiteralResidualReplay(replay_values),
        conjugate_tokens = conjugate_tokens,
    )
end

"""Prove a square exact-literal matrix has orthonormal rows.

`true` is an exact certificate that the matrix inverse is its conjugate
transpose.  `false` only means this sufficient certificate was not obtained;
callers must retain their independent exact invertibility test.
"""
function _prove_exact_literal_row_isometry!(
        replay::_ExactLiteralResidualReplay,
        conjugate_tokens::Vector{Int},
        token_matrix::AbstractMatrix{Int})
    row_count, column_count = size(token_matrix)
    row_count == column_count || return false
    for row in 1:row_count, other_row in row:row_count
        for column in 1:column_count
            left = token_matrix[row, column]
            right = token_matrix[other_row, column]
            (1 <= left <= length(conjugate_tokens) &&
             1 <= right <= length(conjugate_tokens)) ||
                error("exact isometry token is outside its literal table")
            _add_exact_literal_term!(
                replay, 1, left, conjugate_tokens[right])
        end
        row == other_row &&
            _add_exact_literal_term!(
                replay, -1,
                _EXACT_LITERAL_ONE_TOKEN,
                _EXACT_LITERAL_ONE_TOKEN)
        _finish_exact_literal_residual!(replay) || return false
    end
    true
end

function _exact_literal_isometry_stats(
        replay::_ExactLiteralResidualReplay)
    stats = _exact_literal_replay_stats(replay)
    (
        isometry_formal_zero_predicates =
            stats.formal_zero_predicates,
        isometry_exact_residual_evaluations =
            stats.exact_residual_evaluations,
        isometry_exact_residual_cache_hits =
            stats.exact_residual_cache_hits,
        isometry_monomial_evaluations =
            stats.monomial_evaluations,
        isometry_monomial_cache_hits =
            stats.monomial_cache_hits,
        isometry_monomial_cache_entries =
            stats.monomial_cache_entries,
        isometry_monomial_cache_saturated =
            stats.monomial_cache_saturated,
        isometry_residual_cache_entries =
            stats.residual_cache_entries,
        isometry_residual_cache_saturated =
            stats.residual_cache_saturated,
    )
end

_empty_exact_literal_isometry_stats() = (
    isometry_formal_zero_predicates = 0,
    isometry_exact_residual_evaluations = 0,
    isometry_exact_residual_cache_hits = 0,
    isometry_monomial_evaluations = 0,
    isometry_monomial_cache_hits = 0,
    isometry_monomial_cache_entries = 0,
    isometry_monomial_cache_saturated = false,
    isometry_residual_cache_entries = 0,
    isometry_residual_cache_saturated = false,
)

function _verify_fusion_category_v2_loaded(
        loaded,
        based_ring::Union{Nothing,_VerifiedBasedRingDomain} = nothing;
        progress = nothing)
    isempty(loaded.unrecognised) ||
        return (:INPUT_INCOMPLETE,
                "exact specification has $(length(loaded.unrecognised)) unrecognised symbols")
    labels, unit, Nd, FM, _ = loaded.data
    if based_ring === nothing
        br = verify_based_ring(labels, unit, Nd)       # rung 0 handles N>1 natively
        br[1] == :PROVED || return br
    else
        _consume_based_ring_domain(loaded, based_ring)
    end
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    Nc(a, b, c) = Nv(a, b, c) > 0
    positive_outputs = Dict(
        (a, b) => [c for c in labels if Nc(a, b, c)]
        for a in labels, b in labels)
    positive_right_inputs = Dict(
        (a, e) => [k for k in labels if Nc(a, k, e)]
        for a in labels, e in labels)
    Z = QQb(0); O = QQb(1)
    allowed(a, b, c, d, e, f) = Nc(a, b, e) && Nc(e, c, d) && Nc(b, c, f) && Nc(a, f, d)
    # unit-slot identities in matrix form (bounds force the unit-adjacent index to 1;
    # the surviving pair must be EQUAL for the associator to be the identity map):
    function FMel(a, b, c, d, e, f, al, be, ga, de)
        allowed(a, b, c, d, e, f) || return Z
        a == unit && return (e == b && f == d && be == ga) ? O : Z
        b == unit && return (e == a && f == c && be == de) ? O : Z
        c == unit && return (e == d && f == b && al == de) ? O : Z
        blk = get(FM, (a, b, c, d, e, f), nothing)
        blk === nothing && return Z
        get(blk, (al, be, ga, de), Z)
    end
    # Convention-fixed entries may be omitted, but a supplied redundant entry
    # must agree exactly. Otherwise FMel would silently certify a different
    # table from the one stated by the input.
    for (base, blk) in FM
        a, b, c, d, e, f = base
        all(x in labels for x in base) ||
            return (:INPUT_INVALID, "F-symbol key $(join(base, '|')) contains a label outside the basis")
        for ((al, be, ga, de), value) in blk
            (1 <= al <= Nv(a, b, e) && 1 <= be <= Nv(e, c, d) &&
             1 <= ga <= Nv(b, c, f) && 1 <= de <= Nv(a, f, d)) ||
                return (:INPUT_INVALID,
                        "F-symbol $(join(base, '|'))|$al|$be|$ga|$de has an out-of-range index")
            expected = !allowed(a, b, c, d, e, f) ? Z :
                       a == unit ? ((e == b && f == d && be == ga) ? O : Z) :
                       b == unit ? ((e == a && f == c && be == de) ? O : Z) :
                       c == unit ? ((e == d && f == b && al == de) ? O : Z) : nothing
            expected === nothing && continue
            value == expected ||
                return (:INPUT_INVALID,
                        "redundant F-symbol $(join(base, '|'))|$al|$be|$ga|$de " *
                        "contradicts its canonical value")
        end
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels, e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        blk = get(FM, (a, b, c, d, e, f), nothing)
        blk === nothing &&
            return (:INPUT_INCOMPLETE, "missing F block ($a|$b|$c|$d|$e|$f)")
        for al in 1:Nv(a, b, e), be in 1:Nv(e, c, d),
            ga in 1:Nv(b, c, f), de in 1:Nv(a, f, d)
            haskey(blk, (al, be, ga, de)) ||
                return (:INPUT_INCOMPLETE,
                        "missing F entry ($a|$b|$c|$d|$e|$f|$al|$be|$ga|$de)")
        end
    end
    # Every pentagon factor below is selected by fusion-path loops that already
    # establish `allowed`, and the preceding pass has established every
    # nonunit block and coordinate.  Avoid repeating four N-table lookups at
    # each hot-path F access while retaining the canonical unit-slot values.
    function FMel_known_supported(a, b, c, d, e, f, al, be, ga, de)
        a == unit && return (e == b && f == d && be == ga) ? O : Z
        b == unit && return (e == a && f == c && be == de) ? O : Z
        c == unit && return (e == d && f == b && al == de) ? O : Z
        FM[(a, b, c, d, e, f)][(al, be, ga, de)]
    end
    exact_literal_tokens = hasproperty(loaded, :exact_literal_tokens) ?
        loaded.exact_literal_tokens : nothing
    # Literal tokens are retained for the sufficient large-block row-isometry
    # certificate below.  The pentagon stays on the canonical QQBar predicate:
    # constructing and normalizing one token residual per equation added a
    # measured hot-path cost without changing the exact equality being tested.
    # Conjugating the literal table is unnecessary for the overwhelmingly
    # common small-block path.  Build this private replay only when the first
    # threshold-sized block actually requests the sufficient certificate.
    exact_isometry = nothing
    function FMtoken_known_supported(a, b, c, d, e, f, al, be, ga, de)
        a == unit && return (e == b && f == d && be == ga) ?
            _EXACT_LITERAL_ONE_TOKEN : _EXACT_LITERAL_ZERO_TOKEN
        b == unit && return (e == a && f == c && be == de) ?
            _EXACT_LITERAL_ONE_TOKEN : _EXACT_LITERAL_ZERO_TOKEN
        c == unit && return (e == d && f == b && al == de) ?
            _EXACT_LITERAL_ONE_TOKEN : _EXACT_LITERAL_ZERO_TOKEN
        exact_literal_tokens.F[(a, b, c, d, e, f)][
            (al, be, ga, de)]
    end
    # Rigidity is not implied by pentagon plus invertible associator blocks.
    # With the simple-unit pairing already certified at rung 0, the standard
    # skeletal rigidity criterion is the non-vanishing of the unit-to-unit
    # bubble entry [F^{a,a*,a}_a]_{(1,1,1),(1,1,1)} for every simple a.
    for a in labels
        a == unit && continue
        duals = [b for b in labels if Nv(a, b, unit) == 1]
        length(duals) == 1 ||
            return (:DISPROVED, "rigidity: $a does not have a unique simple dual")
        da = only(duals)
        iszero(FMel(a, da, a, a, unit, unit, 1, 1, 1, 1)) &&
            return (:DISPROVED, "rigidity: zero F-bubble for $a")
    end
    # M1 lift: the FULL associator matrix (rows (e,al,be), cols (f,ga,de)) invertible
    associator_progress = _start_equation_progress(
        progress, "MATRIX_ASSOCIATOR_INVERTIBILITY",
        () -> _matrix_associator_invertibility_block_count(labels, Nv))
    exact_isometry_attempts = 0
    exact_isometry_certificates = 0
    determinant_evaluations = 0
    function associator_progress_stats()
        replay_stats = exact_isometry === nothing ?
            _empty_exact_literal_isometry_stats() :
            _exact_literal_isometry_stats(exact_isometry.replay)
        (
            exact_isometry_attempts = exact_isometry_attempts,
            exact_isometry_certificates = exact_isometry_certificates,
            determinant_evaluations = determinant_evaluations,
            replay_stats...,
        )
    end
    for a in labels, b in labels, c in labels, d in labels
        rows = [(e, al, be) for e in labels for al in 1:Nv(a, b, e) for be in 1:Nv(e, c, d)]
        cols = [(f, ga, de) for f in labels for ga in 1:Nv(b, c, f) for de in 1:Nv(a, f, d)]
        (isempty(rows) || length(rows) != length(cols)) && continue
        coordinate = (a, b, c, d)
        _observe_equation_progress_if_due!(
            associator_progress, coordinate;
            orientation = "matrix-block-start",
            block_dimension = length(rows),
            associator_progress_stats()...)
        if exact_literal_tokens !== nothing &&
                length(rows) >=
                    _EXACT_LITERAL_ISOMETRY_MIN_DIMENSION
            exact_isometry === nothing &&
                (exact_isometry = _exact_literal_isometry_replay(
                    exact_literal_tokens.values))
            exact_isometry_attempts += 1
            token_matrix = Int[
                FMtoken_known_supported(
                    a, b, c, d, r[1], cc[1],
                    r[2], r[3], cc[2], cc[3])
                for r in rows, cc in cols]
            if _prove_exact_literal_row_isometry!(
                    exact_isometry.replay,
                    exact_isometry.conjugate_tokens,
                    token_matrix)
                exact_isometry_certificates += 1
                _advance_equation_progress!(
                    associator_progress, coordinate;
                    orientation = "exact-row-isometry",
                    block_dimension = length(rows),
                    associator_progress_stats()...)
                continue
            end
        end
        Mx = matrix(QQBAR, [FMel(a, b, c, d, r[1], cc[1], r[2], r[3], cc[2], cc[3])
                            for r in rows, cc in cols])
        determinant_evaluations += 1
        if iszero(det(Mx))
            _fail_equation_progress!(
                associator_progress, coordinate;
                orientation = "matrix-block",
                block_dimension = length(rows),
                associator_progress_stats()...)
            return (:DISPROVED, "associator not invertible: [F^{$a,$b,$c}_$d] singular")
        end
        _advance_equation_progress!(
            associator_progress, coordinate;
            orientation = "matrix-block",
            block_dimension = length(rows),
            associator_progress_stats()...)
    end
    _finish_equation_progress!(
        associator_progress; associator_progress_stats()...)
    # pentagon with multiplicity contractions: for every block (a,b,c,d,e,f|g,k,l) and
    # every external index tuple (m1,m2,m3; n1,r1,r2),
    #   sum_{n2} [F^{fcd}_e]_{(g,m2,m3),(l,n1,n2)} [F^{abl}_e]_{(f,m1,n2),(k,r1,r2)}
    # = sum_{h,s1,s2,t1} [F^{abc}_g]_{(f,m1,m2),(h,s1,s2)} [F^{ahd}_e]_{(g,s2,m3),(k,t1,r2)}
    #                    [F^{bcd}_k]_{(h,s1,t1),(l,n1,r1)}
    pentagon_progress = _start_equation_progress(
        progress, "MATRIX_PENTAGON",
        () -> _matrix_pentagon_equation_count(labels, Nv))
    for a in labels, b in labels, c in labels, d in labels, e in labels
        for f in positive_outputs[(a, b)]
            for g in positive_outputs[(f, c)]
                Nc(g, d, e) || continue
                for k in positive_right_inputs[(a, e)]
                    # In every RHS term the first two F factors are
                    # independent of (l,n1,r1).  Preserve the established
                    # s1/s2/t1 summation and equation order, but form that
                    # exact left-associated product only once when more than
                    # one right path will request it.  The cache is local to
                    # this fixed (a,b,c,d,e,f,g,k) block and is never returned.
                    rhs_prefix_reuse = sum(
                        Nv(c, d, l) * Nv(b, l, k)
                        for l in positive_outputs[(c, d)]; init=0)
                    rhs_prefix_cache = rhs_prefix_reuse > 1 ?
                        Dict{
                            Tuple{
                                String,Int,Int,Int,Int,Int,Int,Int},
                            typeof(Z)}() : nothing
                    for l in positive_outputs[(c, d)]
                        Nc(b, l, k) || continue
                        for m1 in 1:Nv(a, b, f),
                            m2 in 1:Nv(f, c, g),
                            m3 in 1:Nv(g, d, e),
                            n1 in 1:Nv(c, d, l),
                            r1 in 1:Nv(b, l, k),
                            r2 in 1:Nv(a, k, e)
                            lhs = Z
                            rhs = Z
                            for n2 in 1:Nv(f, l, e)
                                lhs += FMel_known_supported(
                                           f, c, d, e, g, l,
                                           m2, m3, n1, n2) *
                                       FMel_known_supported(
                                           a, b, l, e, f, k,
                                           m1, n2, r1, r2)
                            end
                            for h in positive_outputs[(b, c)]
                                (Nc(a, h, g) && Nc(h, d, k)) || continue
                                for s1 in 1:Nv(b, c, h),
                                    s2 in 1:Nv(a, h, g),
                                    t1 in 1:Nv(h, d, k)
                                    prefix = if rhs_prefix_cache === nothing
                                        FMel_known_supported(
                                            a, b, c, g, f, h,
                                            m1, m2, s1, s2) *
                                        FMel_known_supported(
                                            a, h, d, e, g, k,
                                            s2, m3, t1, r2)
                                    else
                                        cache_key = (
                                            h, m1, m2, s1, s2,
                                            m3, t1, r2)
                                        get!(rhs_prefix_cache, cache_key) do
                                            FMel_known_supported(
                                                a, b, c, g, f, h,
                                                m1, m2, s1, s2) *
                                            FMel_known_supported(
                                                a, h, d, e, g, k,
                                                s2, m3, t1, r2)
                                        end
                                    end
                                    rhs += prefix *
                                           FMel_known_supported(
                                               b, c, d, k, h, l,
                                               s1, t1, n1, r1)
                                end
                            end
                            coordinate = (
                                a, b, c, d, e, f, g, k, l,
                                m1, m2, m3, n1, r1, r2)
                            holds = iszero(lhs - rhs)
                            if !holds
                                pentagon_progress === nothing ||
                                    _fail_equation_progress!(
                                        pentagon_progress, coordinate)
                                return (
                                    :DISPROVED,
                                    "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l) " *
                                    "idx ($m1,$m2,$m3;$n1,$r1,$r2)")
                            end
                            pentagon_progress === nothing ||
                                _advance_equation_progress!(
                                    pentagon_progress, coordinate)
                        end
                    end
                end
            end
        end
    end
    _finish_equation_progress!(pentagon_progress)
    return (:PROVED, "all pentagon equations hold (multiplicity lane)")
end

function verify_fusion_category_v2(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_matrix_spec_envelope(
                input_path; progress = progress),
            path)
    input_error === nothing || return input_error
    _verify_fusion_category_v2_loaded(
        loaded; progress = progress)
end

"""Process-local binding of one loaded scalar envelope to a proved based ring."""
struct _VerifiedScalarBasedRingEnvelope{T}
    loaded::T
end

function _certify_scalar_based_ring_loaded(loaded)
    labels, unit, Nd, _, _ = loaded.data
    verdict = verify_based_ring(labels, unit, Nd)
    object = verdict[1] == :PROVED ?
        _VerifiedScalarBasedRingEnvelope(loaded) : nothing
    (verdict = verdict, object = object)
end

function _verify_fusion_category_loaded(
        loaded,
        based_ring::Union{
            Nothing,_VerifiedScalarBasedRingEnvelope,
            _VerifiedBasedRingDomain} = nothing;
        progress = nothing)
    metadata_error = _scalar_metadata_gate(loaded)
    metadata_error === nothing || return metadata_error
    labels, unit, Nd, Ftab, _ = loaded.data
    if based_ring === nothing
        certified = _certify_scalar_based_ring_loaded(loaded)
        certified.object === nothing && return certified.verdict
    elseif based_ring isa _VerifiedScalarBasedRingEnvelope
        based_ring.loaded === loaded ||
            error(
                "based-ring proof state belongs to another loaded " *
                "scalar presentation")
    else
        _consume_based_ring_domain(loaded, based_ring)
    end
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED, "scalar checker does not support fusion multiplicity N>1")
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, allowed, Z, O = fk_closure(labels, unit, Nc, Ftab)
    # The compact table omits convention-fixed unit-leg and forbidden entries.
    # If one is supplied redundantly, require exact agreement rather than
    # silently replacing it inside FK.
    for (key, value) in Ftab
        a, b, c, d, e, f = key
        all(x in labels for x in key) ||
            return (:INPUT_INVALID, "F-symbol key $(join(key, '|')) contains a label outside the basis")
        expected = !allowed(a, b, c, d, e, f) ? Z :
                   a == unit ? ((e == b && f == d) ? O : Z) :
                   b == unit ? ((e == a && f == c) ? O : Z) :
                   c == unit ? ((e == d && f == b) ? O : Z) : nothing
        expected === nothing && continue
        value == expected ||
            return (:INPUT_INVALID,
                    "redundant F-symbol $(join(key, '|')) contradicts its canonical value")
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels, e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        haskey(Ftab, (a, b, c, d, e, f)) || return (:INPUT_INCOMPLETE, "missing F-symbol ($a|$b|$c|$d|$e|$f)")
    end
    # A pentagon solution with a vanishing duality bubble is a semisimple
    # monoidal presentation, not a rigid fusion-category presentation.
    for a in labels
        a == unit && continue
        duals = [b for b in labels if Nc(a, b, unit)]
        length(duals) == 1 ||
            return (:DISPROVED, "rigidity: $a does not have a unique simple dual")
        iszero(FK(a, only(duals), a, a, unit, unit)) &&
            return (:DISPROVED, "rigidity: zero F-bubble for $a")
    end
    # M1: associator non-degeneracy -- every F-matrix [F^{abc}_d]_{e,f} must be INVERTIBLE (a
    # degenerate pentagon solution with vanishing blocks is NOT a fusion category; the Python checker
    # has this check, and without it the solver's degenerate branches certify falsely).
    for a in labels, b in labels, c in labels, d in labels
        es = [e for e in labels if Nc(a, b, e) && Nc(e, c, d)]
        fs = [f for f in labels if Nc(b, c, f) && Nc(a, f, d)]
        (isempty(es) || length(es) != length(fs)) && continue
        Mx = matrix(QQBAR, [FK(a, b, c, d, e, f) for e in es, f in fs])
        iszero(det(Mx)) && return (:DISPROVED, "associator not invertible: [F^{$a,$b,$c}_$d] singular")
    end
    pentagon_progress = _start_equation_progress(
        progress, "SCALAR_PENTAGON",
        () -> _scalar_pentagon_equation_count(labels, Nc))
    for a in labels, b in labels, c in labels, d in labels, e in labels, f in labels
        Nc(a, b, f) || continue
        for g in labels; Nc(g, d, e) || continue
            for k in labels; Nc(a, k, e) || continue
                for l in labels; Nc(c, d, l) || continue
                    lhs = FK(f, c, d, e, g, l) * FK(a, b, l, e, f, k)
                    rhs = Z
                    for h in labels
                        rhs += FK(a, b, c, g, f, h) * FK(a, h, d, e, g, k) * FK(b, c, d, k, h, l)
                    end
                    if !iszero(lhs - rhs)
                        pentagon_progress === nothing ||
                            _fail_equation_progress!(
                                pentagon_progress,
                                (a, b, c, d, e, f, g, k, l))
                        return (
                            :DISPROVED,
                            "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)")
                    end
                    pentagon_progress === nothing ||
                        _advance_equation_progress!(
                            pentagon_progress,
                            (a, b, c, d, e, f, g, k, l))
                end
            end
        end
    end
    _finish_equation_progress!(pentagon_progress)
    return (:PROVED, "all pentagon equations hold")
end

"""In-memory proof state created only by the exact scalar fusion verifier.

This object is process-local and deliberately has no serializer.  It carries
the exact parsed parent used by the successful pentagon check so a batch of R
children can be bound to that same N/F presentation without trusting a
caller-supplied boolean or a persisted cache token.  A fresh process always
rebuilds it from the parent specification.
"""
struct _VerifiedScalarFusionParent{T}
    loaded::T
end

"""Process-local proof state for one exact scalar braided presentation.

Only the exact fusion-plus-hexagon ladder below can construct this value.  It
has no serializer and no persisted-receipt authority; it exists solely so a
same-process deterministic consumer can use the exact table that was just
checked without parsing or checking the presentation again.
"""
struct _VerifiedScalarBraidedObject{T}
    loaded::T
end

function _certify_scalar_fusion_loaded(loaded; progress = nothing)
    verdict = _verify_fusion_category_loaded(
        loaded; progress = progress)
    parent = verdict[1] == :PROVED ?
        _VerifiedScalarFusionParent(loaded) : nothing
    (verdict = verdict, parent = parent)
end

function _prepare_scalar_fusion_parent(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_scalar_spec_envelope(
                input_path; progress = progress),
            path)
    if input_error !== nothing
        return (verdict = input_error, parent = nothing)
    end
    _certify_scalar_fusion_loaded(loaded; progress = progress)
end

verify_fusion_category(path; progress = nothing) =
    _prepare_scalar_fusion_parent(
        path; progress = progress).verdict

function _verify_braided_after_fusion_loaded(
        loaded; progress = nothing)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, allowed, Z, O = fk_closure(labels, unit, Nc, Ftab)
    for a in labels, b in labels, c in labels
        get(Nd, (a, b, c), 0) == get(Nd, (b, a, c), 0) ||
            return (:DISPROVED,
                    "braided commutativity: N[$a,$b,$c]=$(get(Nd,(a,b,c),0)) != " *
                    "N[$b,$a,$c]=$(get(Nd,(b,a,c),0))")
    end
    R(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)
    Rinv(a, b, c) = (v = R(a, b, c); iszero(v) ? Z : O / v)
    for (key, value) in Rtab
        a, b, c = key
        all(x in labels for x in key) ||
            return (:INPUT_INVALID, "R-symbol key $(join(key, '|')) contains a label outside the basis")
        expected = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : nothing
        expected === nothing && continue
        value == expected ||
            return (:INPUT_INVALID,
                    "redundant R-symbol $(join(key, '|')) contradicts its canonical value")
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in labels
        Nc(a, b, c) || continue
        haskey(Rtab, (a, b, c)) || return (:INPUT_INCOMPLETE, "missing R-symbol ($a|$b|$c)")
        iszero(Rtab[(a, b, c)]) && return (:DISPROVED, "degenerate R-symbol ($a|$b|$c)")
    end
    hexagon_progress = _start_equation_progress(
        progress, "SCALAR_HEXAGON",
        () -> _scalar_hexagon_predicate_count(labels, Nc))
    for a in labels, b in labels, c in labels, d in labels, e in labels
        Nc(e, b, d) || continue
        for g in labels; Nc(a, g, d) || continue
            F0 = FK(a, c, b, d, e, g)
            lhs1 = R(c, a, e) * F0 * R(c, b, g)
            lhs2 = Rinv(a, c, e) * F0 * Rinv(b, c, g)
            rhs1 = Z; rhs2 = Z
            for f in labels
                fac = FK(c, a, b, d, e, f) * FK(a, b, c, d, f, g)
                iszero(fac) && continue
                rhs1 += fac * R(c, f, d)
                rhs2 += fac * Rinv(f, c, d)
            end
            if !iszero(lhs1 - rhs1)
                hexagon_progress === nothing ||
                    _fail_equation_progress!(
                        hexagon_progress, (a, b, c, d, e, g);
                        orientation = "hexR")
                return (:DISPROVED, "hexR ($a,$b,$c,$d,$e,$g)")
            end
            hexagon_progress === nothing ||
                _advance_equation_progress!(
                    hexagon_progress, (a, b, c, d, e, g);
                    orientation = "hexR")
            if !iszero(lhs2 - rhs2)
                hexagon_progress === nothing ||
                    _fail_equation_progress!(
                        hexagon_progress, (a, b, c, d, e, g);
                        orientation = "hexRinv")
                return (:DISPROVED, "hexRinv ($a,$b,$c,$d,$e,$g)")
            end
            hexagon_progress === nothing ||
                _advance_equation_progress!(
                    hexagon_progress, (a, b, c, d, e, g);
                    orientation = "hexRinv")
        end
    end
    _finish_equation_progress!(hexagon_progress)
    return (:PROVED, "both hexagon equations hold")
end

function _verify_braided_loaded(loaded; progress = nothing)
    pentagon = _verify_fusion_category_loaded(
        loaded; progress = progress)
    pentagon[1] == :PROVED || return pentagon
    _verify_braided_after_fusion_loaded(
        loaded; progress = progress)
end

function _certify_scalar_braided_loaded(
        loaded; progress = nothing)
    fusion = _certify_scalar_fusion_loaded(
        loaded; progress = progress)
    if fusion.parent === nothing
        return (
            fusion = fusion.verdict,
            braided = nothing,
            verdict = fusion.verdict,
            object = nothing)
    end
    braided = _verify_braided_after_fusion_loaded(
        fusion.parent.loaded; progress = progress)
    object = braided[1] == :PROVED ?
        _VerifiedScalarBraidedObject(fusion.parent.loaded) : nothing
    (
        fusion = fusion.verdict,
        braided = braided,
        verdict = braided,
        object = object)
end

function _prepare_scalar_braided_object(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_scalar_spec_envelope(
                input_path; progress = progress),
            path)
    if input_error !== nothing
        return (
            fusion = input_error,
            braided = nothing,
            verdict = input_error,
            object = nothing)
    end
    _certify_scalar_braided_loaded(
        loaded; progress = progress)
end

verify_braided(path; progress = nothing) =
    _prepare_scalar_braided_object(
        path; progress = progress).verdict

"""Exact matrix hexagon checker for `spec@v2` and multiplicity `spec@v3`.

The F convention is

    L_(e,alpha,beta) =
        sum_(f,gamma,delta) F[(e,alpha,beta),(f,gamma,delta)]
                               Rtree_(f,gamma,delta),

and the source-row/target-column braiding convention is

    T^{ab}_alpha =
        sum_beta R^{ab}_c[alpha,beta] T^{ba}_beta compose flip_(a,b).

Consequently a vertex-basis change gives
`F' = U_left F U_right^-1` and `R' = U_ab R U_ba^-1`.
The two block equations below reduce entry-for-entry to `verify_braided` when
every fusion multiplicity is one.
"""
function _verify_braided_after_fusion_v2_loaded(
        loaded; progress = nothing)
    labels, unit, Nd, FM, RM = loaded.data
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    Z = QQb(0)
    O = QQb(1)

    for a in labels, b in labels, c in labels
        Nv(a, b, c) == Nv(b, a, c) ||
            return (
                :DISPROVED,
                "braided commutativity: N[$a,$b,$c]=" *
                "$(Nv(a,b,c)) != N[$b,$a,$c]=$(Nv(b,a,c))")
    end

    # Convention-fixed unit blocks may be omitted. If supplied, every entry
    # must equal the exact canonical identity rather than being ignored.
    for ((a, b, c), block) in RM
        for ((row, col), value) in block
            expected =
                (a == unit || b == unit) ?
                (row == col ? O : Z) : nothing
            expected === nothing && continue
            value == expected ||
                return (
                    :INPUT_INVALID,
                    "redundant R-symbol $a|$b|$c|$row|$col " *
                    "contradicts its canonical value")
        end
    end

    Rblocks = Dict{NTuple{3,String},Any}()
    Rinvblocks = Dict{NTuple{3,String},Any}()
    for a in labels, b in labels, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        block = if a == unit || b == unit
            identity_matrix(QQBAR, n)
        else
            raw = get(RM, (a, b, c), nothing)
            raw === nothing &&
                return (
                    :INPUT_INCOMPLETE,
                    "missing R block ($a|$b|$c)")
            for row in 1:n, col in 1:n
                haskey(raw, (row, col)) ||
                    return (
                        :INPUT_INCOMPLETE,
                        "missing R entry ($a|$b|$c|$row|$col)")
            end
            matrix(
                QQBAR,
                [raw[(row, col)]
                 for row in 1:n, col in 1:n])
        end
        iszero(det(block)) &&
            return (
                :DISPROVED,
                "degenerate R block ($a|$b|$c)")
        Rblocks[(a, b, c)] = block
        Rinvblocks[(a, b, c)] = inv(block)
    end
    Rblock(a, b, c) = Rblocks[(a, b, c)]
    Rinvblock(a, b, c) = Rinvblocks[(a, b, c)]

    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 &&
        Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 &&
        Nv(a, f, d) > 0
    function Fentry(a, b, c, d, e, f, al, be, ga, de)
        allowed(a, b, c, d, e, f) || return Z
        a == unit &&
            return (e == b && f == d && be == ga) ? O : Z
        b == unit &&
            return (e == a && f == c && be == de) ? O : Z
        c == unit &&
            return (e == d && f == b && al == de) ? O : Z
        get(
            get(
                FM, (a, b, c, d, e, f),
                Dict{NTuple{4,Int},QQBarFieldElem}()),
            (al, be, ga, de), Z)
    end
    left_paths(a, b, c, d) = [
        (e, al, be)
        for e in labels
        for al in 1:Nv(a, b, e)
        for be in 1:Nv(e, c, d)]
    right_paths(a, b, c, d) = [
        (f, ga, de)
        for f in labels
        for ga in 1:Nv(b, c, f)
        for de in 1:Nv(a, f, d)]
    function Fblock(a, b, c, d, rows, cols)
        matrix(
            QQBAR,
            [Fentry(
                 a, b, c, d,
                 row[1], col[1],
                 row[2], row[3],
                 col[2], col[3])
             for row in rows, col in cols])
    end

    # A channel operator acting on the first multiplicity coordinate of each
    # path, with the second (outer) coordinate held fixed.
    function inner_channel_map(from, to, operator)
        matrix(
            QQBAR,
            [fr[1] == dest[1] && fr[3] == dest[3] ?
                 operator(fr[1])[fr[2], dest[2]] : Z
             for fr in from, dest in to])
    end
    # The middle leg of the hexagon holds the first coordinate fixed and acts
    # on the second multiplicity coordinate.
    function outer_channel_map(from, to, operator)
        matrix(
            QQBAR,
            [fr[1] == dest[1] && fr[2] == dest[2] ?
                 operator(fr[1])[fr[3], dest[3]] : Z
             for fr in from, dest in to])
    end
    function first_difference(
            lhs, rhs, tracker, coordinate, orientation)
        for row in 1:nrows(lhs), col in 1:ncols(lhs)
            entry_coordinate = (coordinate..., row, col)
            if !iszero(lhs[row, col] - rhs[row, col])
                tracker === nothing ||
                    _fail_equation_progress!(
                        tracker, entry_coordinate;
                        orientation = orientation)
                return (row, col)
            end
            tracker === nothing ||
                _advance_equation_progress!(
                    tracker, entry_coordinate;
                    orientation = orientation)
        end
        nothing
    end

    hexagon_progress = _start_equation_progress(
        progress, "MATRIX_HEXAGON",
        () -> _matrix_hexagon_predicate_count(labels, Nv))
    checked = 0
    for a in labels, b in labels, c in labels, d in labels
        # Both equations are matrices from the ((c a) b) path basis to the
        # (a (b c)) path basis.
        initial = left_paths(c, a, b, d)
        isempty(initial) && continue
        ac_rows = left_paths(a, c, b, d)
        ac_cols = right_paths(a, c, b, d)
        final = right_paths(a, b, c, d)
        cab_cols = right_paths(c, a, b, d)
        abc_rows = left_paths(a, b, c, d)
        coordinate = (a, b, c, d)
        if !(
            length(initial) == length(ac_rows) &&
            length(ac_cols) == length(final) &&
            length(cab_cols) == length(abc_rows)
        )
            hexagon_progress === nothing ||
                _fail_equation_progress!(
                    hexagon_progress, coordinate;
                    orientation = "path-space-dimensions")
            return (
                :DISPROVED,
                "matrix hexagon path-space dimensions disagree for " *
                "($a,$b,$c,$d)")
        end

        _observe_equation_progress_if_due!(
            hexagon_progress, coordinate;
            orientation = "matrix-block-start")

        F_acb = Fblock(a, c, b, d, ac_rows, ac_cols)
        F_cab = Fblock(c, a, b, d, initial, cab_cols)
        F_abc = Fblock(a, b, c, d, abc_rows, final)

        lhs = inner_channel_map(
                  initial, ac_rows,
                  e -> Rblock(c, a, e)) *
              F_acb *
              inner_channel_map(
                  ac_cols, final,
                  g -> Rblock(c, b, g))
        rhs = F_cab *
              outer_channel_map(
                  cab_cols, abc_rows,
                  f -> Rblock(c, f, d)) *
              F_abc
        mismatch = first_difference(
            lhs, rhs, hexagon_progress, coordinate, "hexR")
        mismatch === nothing ||
            return (
                :DISPROVED,
                "matrix hexR ($a,$b,$c,$d) entry " *
                "($(mismatch[1]),$(mismatch[2]))")

        lhs_inv = inner_channel_map(
                      initial, ac_rows,
                      e -> Rinvblock(a, c, e)) *
                  F_acb *
                  inner_channel_map(
                      ac_cols, final,
                      g -> Rinvblock(b, c, g))
        rhs_inv = F_cab *
                  outer_channel_map(
                      cab_cols, abc_rows,
                      f -> Rinvblock(f, c, d)) *
                  F_abc
        mismatch = first_difference(
            lhs_inv, rhs_inv, hexagon_progress, coordinate, "hexRinv")
        mismatch === nothing ||
            return (
                :DISPROVED,
                "matrix hexRinv ($a,$b,$c,$d) entry " *
                "($(mismatch[1]),$(mismatch[2]))")
        checked += 1
    end
    _finish_equation_progress!(hexagon_progress)
    (
        :PROVED,
        "both matrix hexagon equations hold on $checked path-space blocks")
end

function verify_braided_v2(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_matrix_spec_envelope(
                input_path; progress = progress),
            path)
    input_error === nothing || return input_error
    pentagon = _verify_fusion_category_v2_loaded(
        loaded; progress = progress)
    pentagon[1] == :PROVED || return pentagon
    _verify_braided_after_fusion_v2_loaded(
        loaded; progress = progress)
end

# ---- Exact pivotal/spherical refinement predicates (proposal implementation).
#
# scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2
# Bartlett's pairing-convention formula expresses T^i_{jk}, up to the
# irrelevant yanking conjugation, as the product of pivotal indicators and
# the three-apex-associator monodromy in a fair duality basis.  Scalarity and
# the scalar value are invariant under that conjugation, which is exactly what
# the pivotal-structure equation needs.  As with the balancing checker below,
# this predicate is relative to supplied exact F data and must be bound to a
# separately PROVED fusion-parent artifact before product admission.

function _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, gamma)
    br = verify_based_ring(labels, unit, Nd)
    br[1] == :PROVED || return br

    if gamma !== nothing
        gamma isa AbstractDict ||
            return (:INPUT_INVALID,
                    "pivotal/shape: gamma must be a label-indexed dictionary")
        Set(keys(gamma)) == Set(labels) ||
            return (:INPUT_INVALID,
                    "pivotal/shape: gamma must contain exactly one value for every simple label")
        all(v -> v isa QQBarFieldElem, values(gamma)) ||
            return (:INPUT_INVALID,
                    "pivotal/exactness: every gamma value must be an exact QQBar element")
        any(iszero(gamma[a]) for a in labels) &&
            return (:DISPROVED,
                    "pivotal/automorphism: every simple pivotal scalar must be nonzero")
        isone(gamma[unit]) ||
            return (:DISPROVED,
                    "pivotal/unit: the tensor-unit pivotal scalar is not one")
    end

    FM isa AbstractDict ||
        return (:INPUT_INVALID,
                "pivotal/shape: matrix F data must be a block dictionary")
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 && Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 && Nv(a, f, d) > 0

    for (key, block) in FM
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "pivotal/F_shape: every F-block key must be a six-tuple of string labels")
        a, b, c, d, e, f = key
        all(x -> x in labels, key) ||
            return (:INPUT_INVALID,
                    "pivotal/F_index_closure: F[$(join(key, ','))] uses a label outside the basis")
        allowed(a, b, c, d, e, f) ||
            return (:INPUT_INVALID,
                    "pivotal/F_support: F[$(join(key, ','))] is supplied on a forbidden block")
        block isa AbstractDict ||
            return (:INPUT_INVALID,
                    "pivotal/F_shape: F[$(join(key, ','))] must be an entry dictionary")
        for (idx, value) in block
            (idx isa Tuple && length(idx) == 4 &&
             all(i -> i isa Integer && !(i isa Bool), idx)) ||
                return (:INPUT_INVALID,
                        "pivotal/F_shape: every F entry index must be an integer four-tuple")
            al, be, ga, de = idx
            (1 <= al <= Nv(a, b, e) &&
             1 <= be <= Nv(e, c, d) &&
             1 <= ga <= Nv(b, c, f) &&
             1 <= de <= Nv(a, f, d)) ||
                return (:INPUT_INVALID,
                        "pivotal/F_bounds: F[$(join(key, ','))][$al,$be,$ga,$de] is out of range")
            value isa QQBarFieldElem ||
                return (:INPUT_INVALID,
                        "pivotal/exactness: every F entry must be an exact QQBar element")
            expected =
                a == unit ?
                    ((e == b && f == d && be == ga) ? QQb(1) : QQb(0)) :
                b == unit ?
                    ((e == a && f == c && be == de) ? QQb(1) : QQb(0)) :
                c == unit ?
                    ((e == d && f == b && al == de) ? QQb(1) : QQb(0)) :
                nothing
            expected === nothing && continue
            value == expected ||
                return (:INPUT_INVALID,
                        "pivotal/F_unit: redundant unit-leg F entry contradicts the canonical identity")
        end
    end

    function fentry(a, b, c, d, e, f, al, be, ga, de)
        allowed(a, b, c, d, e, f) || return QQb(0)
        a == unit &&
            return (e == b && f == d && be == ga) ? QQb(1) : QQb(0)
        b == unit &&
            return (e == a && f == c && be == de) ? QQb(1) : QQb(0)
        c == unit &&
            return (e == d && f == b && al == de) ? QQb(1) : QQb(0)
        block = get(FM, (a, b, c, d, e, f), nothing)
        block === nothing && return nothing
        get(block, (al, be, ga, de), nothing)
    end

    dual = Dict(
        a => only([b for b in labels if Nv(a, b, unit) == 1])
        for a in labels)

    # In the current skeletal convention the associator bubble
    # F^{a,a*,a}_a[1,1;1,1] is Bartlett's a_a.  Its product with the dual
    # bubble is the inverse paired dimension.  This reconstructs the canonical
    # positive root choice without assuming pseudo-unitarity.
    bubble = Dict{String,QQBarFieldElem}()
    for a in labels
        value = fentry(
            a, dual[a], a, a, unit, unit, 1, 1, 1, 1)
        value === nothing &&
            return (:INPUT_INCOMPLETE,
                    "pivotal/F_complete: missing duality bubble for $a")
        iszero(value) &&
            return (:DISPROVED,
                    "pivotal/rigidity: zero duality bubble for $a")
        bubble[a] = value
    end
    paired_dimension = Dict(
        a => QQb(1) / (bubble[a] * bubble[dual[a]])
        for a in labels)
    all(isreal(paired_dimension[a]) && paired_dimension[a] > 0
        for a in labels) ||
        return (:UNRESOLVED,
                "pivotal/pairing_convention: reconstructed paired dimensions are not positive real")
    fusion_dimension = Dict(
        a => sqrt(paired_dimension[a]) for a in labels)

    # Re-gauge only the one-dimensional duality vertices
    # eta_a : 1 -> a* tensor a.  For each non-self-dual pair, choose the
    # exact ratio that makes both fair-basis associator coefficients +1/d_a.
    # Self-dual coefficients cannot be changed this way; their signs are the
    # pivotal indicators.
    eta_scale = Dict(a => QQb(1) for a in labels)
    seen = Set{String}()
    for a in labels
        a in seen && continue
        b = dual[a]
        push!(seen, a); push!(seen, b)
        a == b && continue
        eta_scale[b] = QQb(1) / (fusion_dimension[a] * bubble[a])
    end
    vertex_scale(a, b, c) =
        c == unit && a == dual[b] ? eta_scale[b] : QQb(1)
    fair_value(a, b, c, d, e, f, al, be, ga, de) = begin
        value = fentry(a, b, c, d, e, f, al, be, ga, de)
        value === nothing && return nothing
        value *
        vertex_scale(a, b, e) * vertex_scale(e, c, d) /
        (vertex_scale(b, c, f) * vertex_scale(a, f, d))
    end
    fair_bubble = Dict(
        a => fair_value(
            a, dual[a], a, a, unit, unit, 1, 1, 1, 1)
        for a in labels)
    all(v -> v !== nothing, values(fair_bubble)) ||
        return (:INPUT_INCOMPLETE,
                "pivotal/F_complete: fair-basis duality bubble is missing")
    for a in labels
        fair_bubble[a] == fair_bubble[dual[a]] ||
            return (:UNRESOLVED,
                    "pivotal/fair_basis: dual associator coefficients did not agree")
        if a != dual[a]
            (isreal(fair_bubble[a]) && fair_bubble[a] > 0 &&
             fair_bubble[a] * fusion_dimension[a] == 1) ||
                return (:UNRESOLVED,
                        "pivotal/fair_basis: non-self-dual coefficient is not the positive reciprocal fusion dimension")
        end
    end

    pivotal_indicator = Dict{String,Int}()
    for a in labels
        if a != dual[a]
            pivotal_indicator[a] = 1
            continue
        end
        sign_value = fair_bubble[a] * fusion_dimension[a]
        if sign_value == 1
            pivotal_indicator[a] = 1
        elseif sign_value == -1
            pivotal_indicator[a] = -1
        else
            return (:UNRESOLVED,
                    "pivotal/indicator: self-dual fair-basis coefficient is not an exact sign")
        end
    end

    missing_apex = Ref("")
    function apex(i, j, k)
        nsource = Nv(j, k, dual[i])
        ntarget = Nv(i, j, dual[k])
        nsource == ntarget ||
            return nothing
        values = QQBarFieldElem[]
        sizehint!(values, ntarget * nsource)
        for beta in 1:ntarget, alpha in 1:nsource
            value = fair_value(
                i, j, k, unit, dual[k], dual[i],
                beta, 1, alpha, 1)
            if value === nothing
                missing_apex[] =
                    "($i|$j|$k|$(dual[k])|$(dual[i])|$beta|$alpha)"
                return nothing
            end
            push!(values, value)
        end
        matrix(QQBAR, ntarget, nsource, values)
    end

    operator_scalar = Dict{
        Tuple{String,String,String},QQBarFieldElem}()
    for j in labels, k in labels, i in labels
        n = Nv(j, k, i)
        n == 0 && continue
        # A_{i*,j,k} = S_{j,k,i*} S_{k,i*,j} S_{i*,j,k}.
        S1 = apex(dual[i], j, k)
        S2 = apex(k, dual[i], j)
        S3 = apex(j, k, dual[i])
        if S1 === nothing || S2 === nothing || S3 === nothing
            if isempty(missing_apex[])
                return (:UNRESOLVED,
                        "pivotal/apex: incompatible apex-associator dimensions")
            else
                return (:INPUT_INCOMPLETE,
                        "pivotal/F_complete: missing apex associator " *
                        missing_apex[])
            end
        end
        A = S3 * S2 * S1
        sign = pivotal_indicator[i] *
               pivotal_indicator[j] *
               pivotal_indicator[k]
        Tconjugate = sign * A
        Iblock = identity_matrix(QQBAR, n)
        Tconjugate * Tconjugate == Iblock ||
            return (:UNRESOLVED,
                    "pivotal/operator_reconstruction: reconstructed block is not an involution on channel ($j|$k|$i)")
        scalar = Tconjugate[1, 1]
        Tconjugate == scalar * Iblock ||
            return (:DISPROVED,
                    "pivotal/coherence: canonical pivotal operator is nonscalar on channel ($j|$k|$i)")
        if gamma !== nothing
            gamma[j] * gamma[k] == gamma[i] * scalar ||
                return (:DISPROVED,
                        "pivotal/coherence: pivotal scalar equation fails on channel ($j|$k|$i)")
        end
        operator_scalar[(j, k, i)] = scalar
    end

    gamma === nothing &&
        return (
            :PROVED,
            "all canonical pivotal-operator blocks were reconstructed exactly",
            Dict{String,Any}(
                "fusion_dimensions" => fusion_dimension,
                "fair_duality_bubbles" => fair_bubble,
                "duality_vertex_fair_gauge" => eta_scale,
                "pivotal_indicators" => pivotal_indicator,
                "pivotal_operator_scalars" => operator_scalar))

    quantum_dimension = Dict(
        a => gamma[a] * fusion_dimension[a] for a in labels)
    spherical = all(
        quantum_dimension[a] == quantum_dimension[dual[a]]
        for a in labels)
    spherical_sign_test = all(
        gamma[a] == 1 || gamma[a] == -1 for a in labels)
    spherical == spherical_sign_test ||
        return (:UNRESOLVED,
                "pivotal/spherical_crosscheck: trace and exact-sign criteria disagree")
    return (
        :PROVED,
        spherical ?
            "all pivotal equations and spherical trace equalities hold" :
            "all pivotal equations hold; left/right simple traces are not equal",
        Dict{String,Any}(
            "pivotal" => true,
            "spherical" => spherical,
            "fusion_dimensions" => fusion_dimension,
            "fair_duality_bubbles" => fair_bubble,
            "duality_vertex_fair_gauge" => eta_scale,
            "quantum_dimensions" => quantum_dimension,
            "pivotal_indicators" => pivotal_indicator,
            "pivotal_operator_scalars" => operator_scalar))
end

"""Verify pivotal/spherical coordinates against matrix-valued exact F data.

This checker reconstructs complete pivotal-operator blocks but does not replace
the independent parent pentagon, invertibility, or rigidity proof.
"""
function verify_pivotal_refinement_v2(labels, unit, Nd, FM, gamma)
    _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, gamma)
end

function _character_rows(
        labels, unit, channel_scalars;
        kind::Symbol)
    equations = NamedTuple[]
    for (channel, constant) in sort!(
            collect(channel_scalars); by = first)
        a, b, c = channel
        row = Dict(label => 0 for label in labels)
        if kind == :pivotal
            row[a] += 1
            row[b] += 1
            row[c] -= 1
        elseif kind == :balancing
            row[c] += 1
            row[a] -= 1
            row[b] -= 1
        else
            error("unsupported refinement character kind")
        end
        filter!(pair -> last(pair) != 0, row)
        push!(
            equations,
            (row = row, constant = constant, channel = channel))
    end
    push!(
        equations,
        (
            row = Dict(unit => 1),
            constant = QQb(1),
            channel = (unit, unit, unit)))
    equations
end

function _refinement_character_matrix(labels, equations)
    labels isa AbstractVector &&
        !isempty(labels) &&
        all(a -> a isa String, labels) &&
        length(Set(labels)) == length(labels) ||
        return (
            nothing, nothing,
            (:INPUT_INVALID,
             "refinement_character/shape: labels must be unique strings"))
    equations isa AbstractVector ||
        return (
            nothing, nothing,
            (:INPUT_INVALID,
             "refinement_character/shape: equations must be an array"))
    isempty(equations) &&
        return (
            nothing, nothing,
            (:INPUT_INCOMPLETE,
             "refinement_character/complete: equation list is empty"))
    label_index = Dict(a => i for (i, a) in enumerate(labels))
    A = Nemo.zero_matrix(
        Nemo.ZZ, length(equations), length(labels))
    constants = QQBarFieldElem[]
    for (i, equation) in enumerate(equations)
        hasproperty(equation, :row) &&
            hasproperty(equation, :constant) ||
            return (
                nothing, nothing,
                (:INPUT_INVALID,
                 "refinement_character/shape: every equation needs row and constant fields"))
        row = equation.row
        row isa AbstractDict ||
            return (
                nothing, nothing,
                (:INPUT_INVALID,
                 "refinement_character/shape: every character row must be a dictionary"))
        for (label, exponent) in row
            label isa String && haskey(label_index, label) ||
                return (
                    nothing, nothing,
                    (:INPUT_INVALID,
                     "refinement_character/index_closure: row uses an unknown label"))
            exponent isa Integer && !(exponent isa Bool) ||
                return (
                    nothing, nothing,
                    (:INPUT_INVALID,
                     "refinement_character/integrality: exponents must be integers"))
            A[i, label_index[label]] += BigInt(exponent)
        end
        equation.constant isa QQBarFieldElem ||
            return (
                nothing, nothing,
                (:INPUT_INVALID,
                 "refinement_character/exactness: constants must be exact QQBar elements"))
        iszero(equation.constant) &&
            return (
                nothing, nothing,
                (:INPUT_INVALID,
                 "refinement_character/torus: character constants must be nonzero"))
        push!(constants, equation.constant)
    end
    A, constants, nothing
end

function _character_relation_constant(constants, relation)
    value = QQb(1)
    for j in eachindex(constants)
        exponent = BigInt(relation[j])
        exponent == 0 ||
            (value *= constants[j]^exponent)
    end
    value
end

"""Independently certify a complete finite list of refinement-character solutions.

The checker never trusts an extractor's Smith transformations. It reconstructs
the full integer row lattice, verifies a complete left-kernel relation basis,
computes the Smith lattice index independently, checks every exact nonzero
assignment against every equation, and compares the distinct assignment count
with that index. A positive-dimensional system remains `UNRESOLVED`.
"""
function verify_refinement_character_solution_list(
        labels, equations, solutions)
    A, constants, input_error =
        _refinement_character_matrix(labels, equations)
    input_error === nothing || return input_error
    solutions isa AbstractVector ||
        return (
            :INPUT_INVALID,
            "refinement_character/shape: solutions must be an array")

    rank = Int(Nemo.rank(A))
    relations = Nemo.kernel(A; side = :left)
    relations * A ==
        Nemo.zero_matrix(
            Nemo.ZZ, Nemo.nrows(relations), Nemo.ncols(A)) ||
        return (
            :UNRESOLVED,
            "refinement_character/replay: integer relation basis failed its kernel identity")
    Nemo.nrows(relations) == Nemo.nrows(A) - rank ||
        return (
            :UNRESOLVED,
            "refinement_character/replay: integer relation basis is incomplete")
    consistent = true
    for i in 1:Nemo.nrows(relations)
        relation = [
            BigInt(relations[i, j])
            for j in 1:length(constants)]
        if _character_relation_constant(constants, relation) != 1
            consistent = false
            break
        end
    end

    if !consistent
        isempty(solutions) ||
            return (
                :DISPROVED,
                "refinement_character/count: inconsistent character relations have supplied solutions")
        return (
            :PROVED,
            "complete exact character relation proves the refinement set empty",
            Dict{String,Any}(
                "dimension" => -1,
                "distinct_points" => BigInt(0),
                "relation_consistency" => "violated"))
    end

    nvariables = length(labels)
    rank == nvariables ||
        return (
            :UNRESOLVED,
            "refinement_character/dimension: exact character system has positive dimension $(nvariables - rank)")
    smith = Nemo.snf(A)
    invariants = [
        abs(BigInt(smith[i, i]))
        for i in 1:nvariables]
    all(>(0), invariants) ||
        return (
            :UNRESOLVED,
            "refinement_character/smith: nonpositive invariant in a full-rank lattice")
    point_count = prod(invariants; init = BigInt(1))

    exact_tuples = Tuple[]
    for (solution_index, solution) in enumerate(solutions)
        solution isa AbstractDict ||
            return (
                :INPUT_INVALID,
                "refinement_character/shape: solution $solution_index is not a dictionary")
        Set(keys(solution)) == Set(labels) ||
            return (
                :INPUT_INVALID,
                "refinement_character/shape: solution $solution_index does not contain exactly the declared labels")
        all(v -> v isa QQBarFieldElem, values(solution)) ||
            return (
                :INPUT_INVALID,
                "refinement_character/exactness: solution $solution_index contains a non-QQBar value")
        any(iszero(solution[a]) for a in labels) &&
            return (
                :DISPROVED,
                "refinement_character/torus: solution $solution_index contains zero")
        for equation in equations
            lhs = QQb(1)
            for (label, exponent) in equation.row
                lhs *= solution[label]^BigInt(exponent)
            end
            lhs == equation.constant ||
                return (
                    :DISPROVED,
                    "refinement_character/equation: solution $solution_index fails an exact character row")
        end
        push!(exact_tuples, Tuple(solution[a] for a in labels))
    end
    length(Set(exact_tuples)) == length(exact_tuples) ||
        return (
            :DISPROVED,
            "refinement_character/distinctness: duplicate exact assignments were supplied")
    BigInt(length(solutions)) == point_count ||
        return (
            :DISPROVED,
            "refinement_character/count: supplied $(length(solutions)) distinct assignments but exact Smith index is $point_count")
    (
        :PROVED,
        "every exact refinement assignment verified and the Smith lattice index proves completeness",
        Dict{String,Any}(
            "dimension" => 0,
            "distinct_points" => point_count,
            "smith_invariants" => invariants,
            "relation_consistency" => "all_trivial"))
end

"""Reconstruct the complete pivotal Laurent-character system from matrix F data."""
function pivotal_character_system_v2(labels, unit, Nd, FM)
    reconstructed =
        _verify_pivotal_refinement_blocks(
            labels, unit, Nd, FM, nothing)
    reconstructed[1] == :PROVED || return reconstructed
    equations = _character_rows(
        labels, unit,
        reconstructed[3]["pivotal_operator_scalars"];
        kind = :pivotal)
    (
        :PROVED,
        "complete pivotal Laurent-character system reconstructed",
        Dict{String,Any}(
            "labels" => copy(labels),
            "equations" => equations,
            "pivotal_indicators" =>
                reconstructed[3]["pivotal_indicators"],
            "fusion_dimensions" =>
                reconstructed[3]["fusion_dimensions"]))
end

"""Scalar multiplicity-free wrapper for `verify_pivotal_refinement_v2`."""
function verify_pivotal_refinement(labels, unit, Nd, Ftab, gamma)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar pivotal checker does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (:INPUT_INVALID,
                "pivotal/shape: scalar F data must be a dictionary")
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "pivotal/F_shape: every scalar F key must be a six-tuple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "pivotal/exactness: every scalar F value must be an exact QQBar element")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, gamma)
end

"""Scalar multiplicity-free pivotal Laurent-character reconstruction."""
function pivotal_character_system(labels, unit, Nd, Ftab)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar pivotal system does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (:INPUT_INVALID,
                "pivotal/shape: scalar F data must be a dictionary")
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "pivotal/F_shape: every scalar F key must be a six-tuple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "pivotal/exactness: every scalar F value must be an exact QQBar element")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    pivotal_character_system_v2(labels, unit, Nd, FM)
end

# ---- Exact balancing/ribbon refinement predicates (proposal implementation).
#
# These functions verify refinement coordinates RELATIVE TO supplied exact
# based-ring and R data.  They do not verify F or the hexagons and therefore
# cannot by themselves promote an unverified proposal to a braided parent.
# A product caller must bind their result to a separately PROVED braided-parent
# artifact.  Keeping that boundary explicit prevents a cheap refinement check
# from silently replacing the full parent checker.

function _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta)
    br = verify_based_ring(labels, unit, Nd)
    br[1] == :PROVED || return br

    if theta !== nothing
        theta isa AbstractDict ||
            return (:INPUT_INVALID,
                    "balancing/shape: theta must be a label-indexed dictionary")
        Set(keys(theta)) == Set(labels) ||
            return (:INPUT_INVALID,
                    "balancing/shape: theta must contain exactly one value for every simple label")
        all(v -> v isa QQBarFieldElem, values(theta)) ||
            return (:INPUT_INVALID,
                    "balancing/exactness: every theta value must be an exact QQBar element")
        any(iszero(theta[a]) for a in labels) &&
            return (:DISPROVED,
                    "balancing/automorphism: every simple twist scalar must be nonzero")
        isone(theta[unit]) ||
            return (:DISPROVED,
                    "balancing/unit: the tensor-unit twist is not one")
    end

    RM isa AbstractDict ||
        return (:INPUT_INVALID,
                "balancing/shape: matrix R data must be a block dictionary")
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    for a in labels, b in labels, c in labels
        Nv(a, b, c) == Nv(b, a, c) ||
            return (:DISPROVED,
                    "balancing/braided_commutativity: N[$a,$b,$c] != N[$b,$a,$c]")
    end

    # The accepted joint-gauge convention writes the braiding as the basis
    # expansion
    #
    #   c_ab(B_ab) = R^{ab}_c B_ba,
    #
    # so the first stored index is the source-basis row and the second is the
    # target-basis column.  This is the unique matrix lift of
    # R' = u_ab R u_ba^-1 from equivalence@v1.  On an admitted braided parent
    # the two dimensions agree, but validating the rectangular orientation
    # first keeps the contract meaningful even for a rejected proposal.
    for (key, block) in RM
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "balancing/R_shape: every R-block key must be a triple of string labels")
        a, b, c = key
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID,
                    "balancing/R_index_closure: R[$a,$b,$c] uses a label outside the basis")
        nsource = Nv(a, b, c)
        ntarget = Nv(b, a, c)
        nsource > 0 ||
            return (:INPUT_INVALID,
                    "balancing/R_support: R[$a,$b,$c] is supplied on a forbidden channel")
        block isa AbstractDict ||
            return (:INPUT_INVALID,
                    "balancing/R_shape: R[$a,$b,$c] must be an entry dictionary")
        for (idx, value) in block
            (idx isa Tuple && length(idx) == 2 &&
             all(i -> i isa Integer && !(i isa Bool), idx)) ||
                return (:INPUT_INVALID,
                        "balancing/R_shape: every R entry index must be an integer pair")
            row, col = idx
            (1 <= row <= nsource && 1 <= col <= ntarget) ||
                return (:INPUT_INVALID,
                        "balancing/R_bounds: R[$a,$b,$c][$row,$col] is outside its source-row/target-column block")
            value isa QQBarFieldElem ||
                return (:INPUT_INVALID,
                        "balancing/exactness: every R entry must be an exact QQBar element")
            if a == unit || b == unit
                expected = row == col ? QQb(1) : QQb(0)
                value == expected ||
                    return (:INPUT_INVALID,
                            "balancing/R_unit: redundant unit-leg R[$a,$b,$c][$row,$col] contradicts the canonical identity")
            end
        end
    end

    function rblock(a, b, c)
        nsource = Nv(a, b, c)
        ntarget = Nv(b, a, c)
        if a == unit || b == unit
            return identity_matrix(QQBAR, nsource)
        end
        block = get(RM, (a, b, c), nothing)
        block === nothing && return nothing
        for row in 1:nsource, col in 1:ntarget
            haskey(block, (row, col)) || return nothing
        end
        matrix(QQBAR, [
            block[(row, col)]
            for row in 1:nsource, col in 1:ntarget])
    end

    monodromy_scalar = Dict{
        Tuple{String,String,String},QQBarFieldElem}()
    for a in labels, b in labels, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        Rab = rblock(a, b, c)
        Rab === nothing &&
            return (:INPUT_INCOMPLETE,
                    "balancing/R_complete: missing R block or entry for ($a|$b|$c)")
        Rba = rblock(b, a, c)
        Rba === nothing &&
            return (:INPUT_INCOMPLETE,
                    "balancing/R_complete: missing reverse R block or entry for ($b|$a|$c)")
        iszero(det(Rab)) &&
            return (:DISPROVED,
                    "balancing/R_invertibility: R[$a,$b,$c] is singular")

        # On the source basis Hom(c,a tensor b), naturality and the balancing identity are the
        # complete matrix equation
        #   theta[c] I = theta[a] theta[b] R^{ab}_c R^{ba}_c.
        # No trace, determinant, or selected entry is a substitute.
        B = Rab * Rba
        Iblock = identity_matrix(QQBAR, n)
        scalar = B[1, 1]
        B == scalar * Iblock ||
            return (:DISPROVED,
                    "balancing/coherence: double braiding is nonscalar on channel ($a|$b|$c)")
        if theta !== nothing
            lhs = theta[c] * Iblock
            rhs = (theta[a] * theta[b]) * B
            lhs == rhs ||
                return (:DISPROVED,
                        "balancing/coherence: twist equation fails on channel ($a|$b|$c)")
        end
        monodromy_scalar[(a, b, c)] = scalar
    end

    theta === nothing &&
        return (
            :PROVED,
            "all exact double-braiding blocks are scalar",
            Dict{String,Any}(
                "monodromy_scalars" => monodromy_scalar))

    dual = Dict(
        a => only([b for b in labels if Nv(a, b, unit) == 1])
        for a in labels)
    ribbon_failures = [
        a for a in labels if theta[dual[a]] != theta[a]]
    ribbon = isempty(ribbon_failures)
    return (
        :PROVED,
        ribbon ?
            "all balancing equations and ribbon duality hold" :
            "all balancing equations hold; ribbon duality fails",
        Dict{String,Any}(
            "balanced" => true,
            "ribbon" => ribbon,
            "ribbon_failure_labels" => ribbon_failures))
end

"""Verify exact matrix-valued balancing data relative to a supplied R table.

`RM[(a,b,c)][(source_row,target_col)]` is the basis-expansion matrix
of `R^{ab}_c`, fixed by the accepted joint gauge law
`R' = U_ab R U_ba^-1`.  This checker owns the complete double-braiding
equation and ribbon duality predicate, but not the parent pentagon or
hexagons.
"""
function verify_balanced_refinement_v2(labels, unit, Nd, RM, theta)
    _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta)
end

"""Reconstruct the complete balancing Laurent-character system from matrix R data."""
function balancing_character_system_v2(labels, unit, Nd, RM)
    reconstructed =
        _verify_balanced_refinement_blocks(
            labels, unit, Nd, RM, nothing)
    reconstructed[1] == :PROVED || return reconstructed
    equations = _character_rows(
        labels, unit,
        reconstructed[3]["monodromy_scalars"];
        kind = :balancing)
    (
        :PROVED,
        "complete balancing Laurent-character system reconstructed",
        Dict{String,Any}(
            "labels" => copy(labels),
            "equations" => equations))
end

"""Scalar multiplicity-free wrapper for `verify_balanced_refinement_v2`."""
function verify_balanced_refinement(labels, unit, Nd, Rtab, theta)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar balancing checker does not support fusion multiplicity N>1")
    Rtab isa AbstractDict ||
        return (:INPUT_INVALID,
                "balancing/shape: scalar R data must be a dictionary")
    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for (key, value) in Rtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "balancing/R_shape: every scalar R key must be a triple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "balancing/exactness: every scalar R value must be an exact QQBar element")
        RM[key] = Dict((1, 1) => value)
    end
    _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta)
end

"""Scalar multiplicity-free balancing Laurent-character reconstruction."""
function balancing_character_system(labels, unit, Nd, Rtab)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar balancing system does not support fusion multiplicity N>1")
    Rtab isa AbstractDict ||
        return (:INPUT_INVALID,
                "balancing/shape: scalar R data must be a dictionary")
    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for (key, value) in Rtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "balancing/R_shape: every scalar R key must be a triple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "balancing/exactness: every scalar R value must be an exact QQBar element")
        RM[key] = Dict((1, 1) => value)
    end
    balancing_character_system_v2(labels, unit, Nd, RM)
end

# ---- Exact balanced-to-Drinfeld-induced-pivotal lineage.
#
# scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30
# EGNO (8.30) fixes
#
#   u_X = (ev_X tensor id) (c_{X,X*} tensor id)
#         (id_X tensor coev_{X*})
#
# with associators inserted coherently.  In the repository's F convention,
# Bartlett pairing convention, and fair duality basis, its simple component is
#
#   u_a = d_a F^{a,a*,a}_{a;1,1} R^{a,a*}_1
#       = p_a R^{a,a*}_1.
#
# The displayed F and R factors are first moved to the same reconstructed fair
# duality basis.  Omitting p_a is wrong on self-dual objects (the exact semion
# control has p_s = -1).  A twist then induces gamma_a = u_a theta_a.  This
# checker derives gamma rather than accepting it from a producer, replays all
# pivotal blocks, and fails closed if ribbon duality and induced sphericality
# disagree.

function verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, RM, theta)
    theta === nothing &&
        return (
            :INPUT_INCOMPLETE,
            "drinfeld/theta_complete: a balanced child must supply every twist coordinate")
    pivotal_base =
        _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, nothing)
    pivotal_base[1] == :PROVED || return pivotal_base

    balanced =
        _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta)
    balanced[1] == :PROVED || return balanced

    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    dual = Dict(
        a => only([b for b in labels if Nv(a, b, unit) == 1])
        for a in labels)
    fusion_dimension = pivotal_base[3]["fusion_dimensions"]
    fair_bubble = pivotal_base[3]["fair_duality_bubbles"]
    fair_gauge = pivotal_base[3]["duality_vertex_fair_gauge"]
    pivotal_indicator = pivotal_base[3]["pivotal_indicators"]

    vertex_scale(a, b, c) =
        c == unit && a == dual[b] ? fair_gauge[b] : QQb(1)
    function presented_unit_braiding(a)
        b = dual[a]
        (a == unit || b == unit) && return QQb(1)
        block = get(RM, (a, b, unit), nothing)
        block === nothing && return nothing
        get(block, (1, 1), nothing)
    end

    fair_unit_braiding = Dict{String,QQBarFieldElem}()
    drinfeld_duality_factor = Dict{String,QQBarFieldElem}()
    drinfeld_scalar = Dict{String,QQBarFieldElem}()
    for a in labels
        b = dual[a]
        raw_braiding = presented_unit_braiding(a)
        raw_braiding === nothing &&
            return (
                :INPUT_INCOMPLETE,
                "drinfeld/R_complete: missing unit-channel braiding for ($a|$b|$unit)")
        fair_braiding =
            vertex_scale(a, b, unit) * raw_braiding /
            vertex_scale(b, a, unit)
        fair_unit_braiding[a] = fair_braiding

        # Keep the full diagrammatic factor in evidence and independently
        # compare it with the pivotal indicator.  This makes a future change
        # to either the F or duality convention fail closed instead of
        # silently changing the induced child.
        duality_factor = fusion_dimension[a] * fair_bubble[a]
        drinfeld_duality_factor[a] = duality_factor
        duality_factor == QQb(pivotal_indicator[a]) ||
            return (
                :UNRESOLVED,
                "drinfeld/convention: fair duality factor and pivotal indicator disagree for $a")
        drinfeld_scalar[a] = duality_factor * fair_braiding
    end

    induced_gamma = Dict(
        a => drinfeld_scalar[a] * theta[a] for a in labels)
    induced_pivotal =
        _verify_pivotal_refinement_blocks(
            labels, unit, Nd, FM, induced_gamma)
    induced_pivotal[1] == :PROVED ||
        return (
            :UNRESOLVED,
            "drinfeld/induced_pivotal: reconstructed coordinates did not replay through the pivotal blocks",
            Dict{String,Any}(
                "drinfeld_lineage_convention" =>
                    DRINFELD_LINEAGE_CONVENTION,
                "lower_pivotal_status" => string(induced_pivotal[1]),
                "lower_pivotal_message" => induced_pivotal[2]))

    ribbon = balanced[3]["ribbon"]
    spherical = induced_pivotal[3]["spherical"]
    ribbon == spherical ||
        return (
            :UNRESOLVED,
            "drinfeld/ribbon_spherical_crosscheck: dual-twist and induced-pivotal predicates disagree",
            Dict{String,Any}(
                "drinfeld_lineage_convention" =>
                    DRINFELD_LINEAGE_CONVENTION,
                "ribbon" => ribbon,
                "induced_pivotal_spherical" => spherical))

    (
        :PROVED,
        ribbon ?
            "balanced child and its Drinfeld-induced spherical pivotal child replay exactly" :
            "balanced non-ribbon child and its Drinfeld-induced nonspherical pivotal child replay exactly",
        Dict{String,Any}(
            "drinfeld_lineage_convention" =>
                DRINFELD_LINEAGE_CONVENTION,
            "authority_scope" =>
                "proposal_only_relative_to_supplied_parent_data",
            "product_authority" => false,
            "balanced" => true,
            "ribbon" => ribbon,
            "induced_pivotal_spherical" => spherical,
            "ribbon_spherical_agreement" => true,
            "fair_unit_channel_braidings" => fair_unit_braiding,
            "drinfeld_duality_factors" => drinfeld_duality_factor,
            "drinfeld_scalars" => drinfeld_scalar,
            "induced_pivotal_coordinates" => induced_gamma,
            "induced_pivotal_quantum_dimensions" =>
                induced_pivotal[3]["quantum_dimensions"],
            "ribbon_failure_labels" =>
                balanced[3]["ribbon_failure_labels"]))
end

"""Multiplicity-free wrapper for exact balanced-to-pivotal lineage replay."""
function verify_balanced_pivotal_lineage(
        labels, unit, Nd, Ftab, Rtab, theta)
    any(n > 1 for n in values(Nd)) &&
        return (
            :UNSUPPORTED,
            "scalar balanced-to-pivotal lineage does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "drinfeld/F_shape: scalar F data must be a dictionary")
    Rtab isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "drinfeld/R_shape: scalar R data must be a dictionary")

    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (
                :INPUT_INVALID,
                "drinfeld/F_shape: every scalar F key must be a six-tuple of string labels")
        value isa QQBarFieldElem ||
            return (
                :INPUT_INVALID,
                "drinfeld/exactness: every scalar F value must be an exact QQBar element")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for (key, value) in Rtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (
                :INPUT_INVALID,
                "drinfeld/R_shape: every scalar R key must be a triple of string labels")
        value isa QQBarFieldElem ||
            return (
                :INPUT_INVALID,
                "drinfeld/exactness: every scalar R value must be an exact QQBar element")
        RM[key] = Dict((1, 1) => value)
    end
    verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, RM, theta)
end

function _normalize_refinement_label_action_group(
        labels, unit, Nd, declared_actions)
    declared_actions isa AbstractVector ||
        return (
            nothing,
            (:INPUT_INVALID,
             "refinement_action/shape: label actions must be an array"))
    isempty(declared_actions) &&
        return (
            nothing,
            (:INPUT_INVALID,
             "refinement_action/group: the declared action group is empty"))
    signatures = Tuple[]
    for (index, action) in enumerate(declared_actions)
        values = if action isa AbstractDict
            Set(keys(action)) == Set(labels) ||
                return (
                    nothing,
                    (:INPUT_INVALID,
                     "refinement_action/shape: action $index does not contain exactly the declared labels"))
            [action[a] for a in labels]
        elseif action isa AbstractVector
            length(action) == length(labels) ||
                return (
                    nothing,
                    (:INPUT_INVALID,
                     "refinement_action/shape: action $index has the wrong length"))
            collect(action)
        else
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/shape: every action must be a label dictionary or ordered image array"))
        end
        all(value -> value isa String, values) ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/shape: every action image must be a string label"))
        Set(values) == Set(labels) ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/permutation: action $index is not a label permutation"))
        values[findfirst(==(unit), labels)] == unit ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/unit: action $index does not fix the tensor unit"))
        sigma = Dict(labels[i] => values[i] for i in eachindex(labels))
        all(
            get(Nd, (a, b, c), 0) ==
            get(Nd, (sigma[a], sigma[b], sigma[c]), 0)
            for a in labels for b in labels for c in labels) ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/fusion: action $index does not preserve the complete fusion tensor"))
        push!(signatures, Tuple(values))
    end
    length(Set(signatures)) == length(signatures) ||
        return (
            nothing,
            (:INPUT_INVALID,
             "refinement_action/distinctness: duplicate label actions were supplied"))

    sort!(signatures)
    signature_set = Set(signatures)
    identity = Tuple(labels)
    identity in signature_set ||
        return (
            nothing,
            (:INPUT_INVALID,
             "refinement_action/group: the identity action is absent"))
    label_index = Dict(a => i for (i, a) in enumerate(labels))
    for sigma in signatures
        inverse_found = false
        for tau in signatures
            product = Tuple(
                sigma[label_index[tau[i]]]
                for i in eachindex(labels))
            product in signature_set ||
                return (
                    nothing,
                    (:INPUT_INVALID,
                     "refinement_action/group: the declared actions are not closed under composition"))
            if product == identity
                reverse_product = Tuple(
                    tau[label_index[sigma[i]]]
                    for i in eachindex(labels))
                reverse_product == identity &&
                    (inverse_found = true)
            end
        end
        inverse_found ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/group: an action has no declared two-sided inverse"))
    end
    (
        [
            Dict(labels[i] => signature[i]
                 for i in eachindex(labels))
            for signature in signatures
        ],
        nothing)
end

"""Verify exact Drinfeld-lineage equivariance for a declared label-action group.

The function reconstructs both complete raw refinement sets from their exact
character systems: the supplied balanced list must attain its Smith count,
and the independently induced pivotal list must attain the pivotal Smith
count.  Every induced coordinate is derived by the convention-locked
Drinfeld checker.  It then checks the complete action graph and the commuting
square on both `u` and `gamma`.

This function deliberately does not decide whether the declared actions are
the parent stabilizer.  Compose it with
`GaugeClasses.classify_refinement_stabilizer_forgetful_map`; absent that
binding, its evidence is only relative to a declared based-ring action.
"""
function verify_balanced_pivotal_action_equivariance_v2(
        labels, unit, Nd, FM, RM,
        balanced_children, declared_actions)
    actions, action_error =
        _normalize_refinement_label_action_group(
            labels, unit, Nd, declared_actions)
    action_error === nothing || return action_error

    balancing_system =
        balancing_character_system_v2(
            labels, unit, Nd, RM)
    balancing_system[1] == :PROVED ||
        return balancing_system
    balanced_completeness =
        verify_refinement_character_solution_list(
            labels,
            balancing_system[3]["equations"],
            balanced_children)
    balanced_completeness[1] == :PROVED ||
        return balanced_completeness

    lineages = Any[]
    induced_pivotal_children = Any[]
    for (index, theta) in enumerate(balanced_children)
        lineage =
            verify_balanced_pivotal_lineage_v2(
                labels, unit, Nd, FM, RM, theta)
        lineage[1] == :PROVED ||
            return (
                :UNRESOLVED,
                "refinement_action/lineage: balanced child $index did not produce a replayed Drinfeld lineage",
                Dict{String,Any}(
                    "lower_status" => string(lineage[1]),
                    "lower_message" => lineage[2]))
        push!(lineages, lineage[3])
        push!(
            induced_pivotal_children,
            lineage[3]["induced_pivotal_coordinates"])
    end

    pivotal_system =
        pivotal_character_system_v2(
            labels, unit, Nd, FM)
    pivotal_system[1] == :PROVED ||
        return pivotal_system
    pivotal_completeness =
        verify_refinement_character_solution_list(
            labels,
            pivotal_system[3]["equations"],
            induced_pivotal_children)
    pivotal_completeness[1] == :PROVED ||
        return (
            :UNRESOLVED,
            "refinement_action/lineage_completeness: induced pivotal children do not replay as the complete pivotal set",
            Dict{String,Any}(
                "lower_status" =>
                    string(pivotal_completeness[1]),
                "lower_message" =>
                    pivotal_completeness[2]))

    balanced_signatures = Dict(
        Tuple(theta[a] for a in labels) => index
        for (index, theta) in enumerate(balanced_children))
    pivotal_signatures = Dict(
        Tuple(gamma[a] for a in labels) => index
        for (index, gamma) in
            enumerate(induced_pivotal_children))
    length(balanced_signatures) == length(balanced_children) ||
        return (
            :UNRESOLVED,
            "refinement_action/internal: balanced signatures lost exact distinctness")
    length(pivotal_signatures) ==
        length(induced_pivotal_children) ||
        return (
            :UNRESOLVED,
            "refinement_action/internal: induced pivotal signatures lost exact distinctness")

    action_edges = Dict{String,Any}[]
    for (action_index, sigma) in enumerate(actions)
        action_values = [sigma[a] for a in labels]
        for (source, theta) in enumerate(balanced_children)
            theta_image =
                Dict(a => theta[sigma[a]] for a in labels)
            target = get(
                balanced_signatures,
                Tuple(theta_image[a] for a in labels), 0)
            target != 0 ||
                return (
                    :DISPROVED,
                    "refinement_action/closure: the complete balanced set is not preserved by declared action $action_index",
                    Dict{String,Any}(
                        "action" => action_values,
                        "source_balanced_child" => source))

            source_u =
                lineages[source]["drinfeld_scalars"]
            target_u =
                lineages[target]["drinfeld_scalars"]
            u_equivariant = all(
                target_u[a] == source_u[sigma[a]]
                for a in labels)
            u_equivariant ||
                return (
                    :UNRESOLVED,
                    "refinement_action/drinfeld_equivariance: reconstructed Drinfeld scalars do not commute with a declared parent action",
                    Dict{String,Any}(
                        "action" => action_values,
                        "source_balanced_child" => source,
                        "target_balanced_child" => target))

            source_gamma =
                induced_pivotal_children[source]
            target_gamma =
                induced_pivotal_children[target]
            expected_gamma =
                Dict(a => source_gamma[sigma[a]]
                     for a in labels)
            gamma_equivariant = all(
                target_gamma[a] == expected_gamma[a]
                for a in labels)
            gamma_equivariant ||
                return (
                    :UNRESOLVED,
                    "refinement_action/pivotal_equivariance: induced pivotal coordinates do not commute with a declared parent action",
                    Dict{String,Any}(
                        "action" => action_values,
                        "source_balanced_child" => source,
                        "target_balanced_child" => target))
            pivotal_target = get(
                pivotal_signatures,
                Tuple(expected_gamma[a] for a in labels),
                0)
            pivotal_target == target ||
                return (
                    :UNRESOLVED,
                    "refinement_action/commuting_square: exact pivotal target lookup disagrees with the balanced target")
            push!(
                action_edges,
                Dict{String,Any}(
                    "action" => action_values,
                    "source_balanced_child" => source,
                    "target_balanced_child" => target,
                    "source_induced_pivotal_child" =>
                        source,
                    "target_induced_pivotal_child" =>
                        pivotal_target))
        end
    end

    (
        :PROVED,
        "complete balanced-to-induced-pivotal set and every declared action square replay exactly",
        Dict{String,Any}(
            "drinfeld_lineage_convention" =>
                DRINFELD_LINEAGE_CONVENTION,
            "authority_scope" =>
                "proposal_only_relative_to_supplied_parent_data_and_declared_based_ring_actions",
            "parent_stabilizer_verified_here" => false,
            "product_authority" => false,
            "complete_balanced_child_count" =>
                length(balanced_children),
            "complete_induced_pivotal_child_count" =>
                length(induced_pivotal_children),
            "balanced_completeness" =>
                balanced_completeness[3],
            "induced_pivotal_completeness" =>
                pivotal_completeness[3],
            "declared_label_actions" => [
                [sigma[a] for a in labels]
                for sigma in actions],
            "induced_pivotal_coordinates" =>
                induced_pivotal_children,
            "raw_balanced_to_induced_pivotal_witnesses" => [
                Dict{String,Any}(
                    "balanced_child" => index,
                    "induced_pivotal_child" => index)
                for index in eachindex(balanced_children)],
            "complete_action_lineage_witnesses" =>
                action_edges))
end

"""Multiplicity-free wrapper for complete Drinfeld action-equivariance replay."""
function verify_balanced_pivotal_action_equivariance(
        labels, unit, Nd, Ftab, Rtab,
        balanced_children, declared_actions)
    any(n > 1 for n in values(Nd)) &&
        return (
            :UNSUPPORTED,
            "scalar Drinfeld action-equivariance does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "refinement_action/F_shape: scalar F data must be a dictionary")
    Rtab isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "refinement_action/R_shape: scalar R data must be a dictionary")

    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key) &&
         value isa QQBarFieldElem) ||
            return (
                :INPUT_INVALID,
                "refinement_action/F_shape: every scalar F entry must be an exact value on a six-label key")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for (key, value) in Rtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key) &&
         value isa QQBarFieldElem) ||
            return (
                :INPUT_INVALID,
                "refinement_action/R_shape: every scalar R entry must be an exact value on a three-label key")
        RM[key] = Dict((1, 1) => value)
    end
    verify_balanced_pivotal_action_equivariance_v2(
        labels, unit, Nd, FM, RM,
        balanced_children, declared_actions)
end

# ---- Exact compatible-unitary metric witness (proposal implementation).
#
# scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955
# scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3
# Yamagami Section 4 is the primary source for the unitary polygonal/F-matrix
# criterion; Galindo Remark 2.2(ii) records the same criterion.  It says that a
# fusion category is unitarizable
# exactly when bases can be chosen in which every associator matrix is
# unitary.  A positive Gram matrix on every fusion space is the
# basis-independent coordinate form of that criterion.  This checker verifies
# a SUPPLIED witness; failure rejects only that witness and is never a proof
# that no compatible unitary structure exists.
#
# The spec@v2 convention writes F rows in the left-associated tree basis and
# columns in the right-associated tree basis, so F maps right coordinates to
# left coordinates.  With
#
#   H_L = direct_sum_e G_ab^e tensor G_ec^d
#   H_R = direct_sum_f G_bc^f tensor G_af^d,
#
# exact isometry is F^dagger H_L F = H_R.  The accepted R gauge convention
# stores source-basis rows and target-basis columns, hence
# R^dagger G_ab^c R = G_ba^c.

_metric_dagger(M) = transpose(map_entries(conj, M))

function _metric_positive_definite(M)
    M == _metric_dagger(M) || return false
    for k in 1:nrows(M)
        minor = det(M[1:k, 1:k])
        isreal(minor) && minor > 0 || return false
    end
    true
end

function _verify_compatible_unitary_witness_blocks(
        labels, unit, Nd, FM, GM; RM = nothing)
    br = verify_based_ring(labels, unit, Nd)
    br[1] == :PROVED || return br
    Nv(a, b, c) = get(Nd, (a, b, c), 0)

    GM isa AbstractDict ||
        return (:INPUT_INVALID,
                "unitarity/metric_shape: fusion-space Gram data must be a block dictionary")
    expected_channels = Set(
        (a, b, c) for a in labels for b in labels for c in labels
        if Nv(a, b, c) > 0)
    actual_channels = Set{Tuple{String,String,String}}()
    for (key, block) in GM
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "unitarity/metric_shape: every Gram key must be a triple of string labels")
        a, b, c = key
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID,
                    "unitarity/metric_index_closure: G[$a,$b,$c] uses a label outside the basis")
        Nv(a, b, c) > 0 ||
            return (:INPUT_INVALID,
                    "unitarity/metric_support: G[$a,$b,$c] is supplied on a forbidden channel")
        push!(actual_channels, (a, b, c))
        block isa MatElem ||
            return (:INPUT_INVALID,
                    "unitarity/metric_shape: G[$a,$b,$c] must be an exact matrix")
        n = Nv(a, b, c)
        (nrows(block) == n && ncols(block) == n) ||
            return (:INPUT_INVALID,
                    "unitarity/metric_bounds: G[$a,$b,$c] must be a $n-by-$n matrix")
        all(block[row, col] isa QQBarFieldElem
            for row in 1:n for col in 1:n) ||
            return (:INPUT_INVALID,
                    "unitarity/exactness: every Gram entry must be an exact QQBar element")
        block == _metric_dagger(block) ||
            return (:DISPROVED,
                    "unitarity/metric_hermitian: proposed G[$a,$b,$c] is not Hermitian")
        _metric_positive_definite(block) ||
            return (:DISPROVED,
                    "unitarity/metric_positivity: proposed G[$a,$b,$c] is not positive definite")
    end
    missing_channels = setdiff(expected_channels, actual_channels)
    isempty(missing_channels) ||
        return (:INPUT_INCOMPLETE,
                "unitarity/metric_complete: missing Gram block " *
                join(first(sort!(collect(missing_channels))), "|"))

    # The unit-slot bases are fixed by the spec contract, so their metric is
    # fixed as well.  This is a harmless normalization of a positive witness,
    # not a restriction on unitarizability.
    for a in labels
        for key in ((unit, a, a), (a, unit, a))
            GM[key] == identity_matrix(QQBAR, 1) ||
                return (:DISPROVED,
                        "unitarity/unit_normalization: G[$(join(key, ','))] is not the canonical identity")
        end
    end

    FM isa AbstractDict ||
        return (:INPUT_INVALID,
                "unitarity/F_shape: matrix F data must be a block dictionary")
    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 && Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 && Nv(a, f, d) > 0
    for (key, block) in FM
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "unitarity/F_shape: every F-block key must be a six-tuple of string labels")
        a, b, c, d, e, f = key
        all(x -> x in labels, key) ||
            return (:INPUT_INVALID,
                    "unitarity/F_index_closure: F[$(join(key, ','))] uses a label outside the basis")
        allowed(a, b, c, d, e, f) ||
            return (:INPUT_INVALID,
                    "unitarity/F_support: F[$(join(key, ','))] is supplied on a forbidden block")
        block isa AbstractDict ||
            return (:INPUT_INVALID,
                    "unitarity/F_shape: F[$(join(key, ','))] must be an entry dictionary")
        for (idx, value) in block
            (idx isa Tuple && length(idx) == 4 &&
             all(i -> i isa Integer && !(i isa Bool), idx)) ||
                return (:INPUT_INVALID,
                        "unitarity/F_shape: every F entry index must be an integer four-tuple")
            al, be, ga, de = idx
            (1 <= al <= Nv(a, b, e) &&
             1 <= be <= Nv(e, c, d) &&
             1 <= ga <= Nv(b, c, f) &&
             1 <= de <= Nv(a, f, d)) ||
                return (:INPUT_INVALID,
                        "unitarity/F_bounds: F[$(join(key, ','))][$al,$be,$ga,$de] is out of range")
            value isa QQBarFieldElem ||
                return (:INPUT_INVALID,
                        "unitarity/exactness: every F entry must be an exact QQBar element")
            expected =
                a == unit ?
                    ((e == b && f == d && be == ga) ? QQb(1) : QQb(0)) :
                b == unit ?
                    ((e == a && f == c && be == de) ? QQb(1) : QQb(0)) :
                c == unit ?
                    ((e == d && f == b && al == de) ? QQb(1) : QQb(0)) :
                nothing
            expected === nothing && continue
            value == expected ||
                return (:INPUT_INVALID,
                        "unitarity/F_unit: redundant unit-leg F entry contradicts the canonical identity")
        end
    end

    function fentry(a, b, c, d, e, f, al, be, ga, de)
        allowed(a, b, c, d, e, f) || return QQb(0)
        a == unit &&
            return (e == b && f == d && be == ga) ? QQb(1) : QQb(0)
        b == unit &&
            return (e == a && f == c && be == de) ? QQb(1) : QQb(0)
        c == unit &&
            return (e == d && f == b && al == de) ? QQb(1) : QQb(0)
        block = get(FM, (a, b, c, d, e, f), nothing)
        block === nothing && return nothing
        get(block, (al, be, ga, de), nothing)
    end

    associator_blocks = 0
    for a in labels, b in labels, c in labels, d in labels
        left = [
            (e, al, be)
            for e in labels
            for al in 1:Nv(a, b, e)
            for be in 1:Nv(e, c, d)]
        right = [
            (f, ga, de)
            for f in labels
            for ga in 1:Nv(b, c, f)
            for de in 1:Nv(a, f, d)]
        isempty(left) && continue
        length(left) == length(right) ||
            return (:DISPROVED,
                    "unitarity/F_dimension: associator block ($a|$b|$c|$d) is not square")

        values = QQBarFieldElem[]
        sizehint!(values, length(left) * length(right))
        for (e, al, be) in left, (f, ga, de) in right
            value = fentry(
                a, b, c, d, e, f, al, be, ga, de)
            value === nothing &&
                return (:INPUT_INCOMPLETE,
                        "unitarity/F_complete: missing F entry " *
                        "($a|$b|$c|$d|$e|$f|$al|$be|$ga|$de)")
            push!(values, value)
        end
        Fblock = matrix(
            QQBAR, length(left), length(right), values)
        Hleft = zero_matrix(QQBAR, length(left), length(left))
        for i in eachindex(left), j in eachindex(left)
            ei, ali, bei = left[i]
            ej, alj, bej = left[j]
            ei == ej || continue
            Hleft[i, j] =
                GM[(a, b, ei)][ali, alj] *
                GM[(ei, c, d)][bei, bej]
        end
        Hright = zero_matrix(QQBAR, length(right), length(right))
        for i in eachindex(right), j in eachindex(right)
            fi, gai, dei = right[i]
            fj, gaj, dej = right[j]
            fi == fj || continue
            Hright[i, j] =
                GM[(b, c, fi)][gai, gaj] *
                GM[(a, fi, d)][dei, dej]
        end
        _metric_dagger(Fblock) * Hleft * Fblock == Hright ||
            return (:DISPROVED,
                    "unitarity/F_isometry: proposed metric is not compatible with associator ($a|$b|$c|$d)")
        associator_blocks += 1
    end

    braiding_blocks = 0
    if RM !== nothing
        RM isa AbstractDict ||
            return (:INPUT_INVALID,
                    "unitarity/R_shape: matrix R data must be a block dictionary")
        for a in labels, b in labels, c in labels
            Nv(a, b, c) == Nv(b, a, c) ||
                return (:DISPROVED,
                        "unitarity/braided_commutativity: N[$a,$b,$c] != N[$b,$a,$c]")
        end
        for (key, block) in RM
            (key isa Tuple && length(key) == 3 &&
             all(x -> x isa String, key)) ||
                return (:INPUT_INVALID,
                        "unitarity/R_shape: every R-block key must be a triple of string labels")
            a, b, c = key
            (a in labels && b in labels && c in labels) ||
                return (:INPUT_INVALID,
                        "unitarity/R_index_closure: R[$a,$b,$c] uses a label outside the basis")
            nsource = Nv(a, b, c)
            ntarget = Nv(b, a, c)
            nsource > 0 ||
                return (:INPUT_INVALID,
                        "unitarity/R_support: R[$a,$b,$c] is supplied on a forbidden channel")
            block isa AbstractDict ||
                return (:INPUT_INVALID,
                        "unitarity/R_shape: R[$a,$b,$c] must be an entry dictionary")
            for (idx, value) in block
                (idx isa Tuple && length(idx) == 2 &&
                 all(i -> i isa Integer && !(i isa Bool), idx)) ||
                    return (:INPUT_INVALID,
                            "unitarity/R_shape: every R entry index must be an integer pair")
                row, col = idx
                (1 <= row <= nsource && 1 <= col <= ntarget) ||
                    return (:INPUT_INVALID,
                            "unitarity/R_bounds: R[$a,$b,$c][$row,$col] is outside its source-row/target-column block")
                value isa QQBarFieldElem ||
                    return (:INPUT_INVALID,
                            "unitarity/exactness: every R entry must be an exact QQBar element")
                if a == unit || b == unit
                    expected = row == col ? QQb(1) : QQb(0)
                    value == expected ||
                        return (:INPUT_INVALID,
                                "unitarity/R_unit: redundant unit-leg R entry contradicts the canonical identity")
                end
            end
        end

        function rblock(a, b, c)
            nsource = Nv(a, b, c)
            ntarget = Nv(b, a, c)
            if a == unit || b == unit
                return identity_matrix(QQBAR, nsource)
            end
            block = get(RM, (a, b, c), nothing)
            block === nothing && return nothing
            for row in 1:nsource, col in 1:ntarget
                haskey(block, (row, col)) || return nothing
            end
            matrix(QQBAR, [
                block[(row, col)]
                for row in 1:nsource, col in 1:ntarget])
        end

        for a in labels, b in labels, c in labels
            Nv(a, b, c) == 0 && continue
            Rblock = rblock(a, b, c)
            Rblock === nothing &&
                return (:INPUT_INCOMPLETE,
                        "unitarity/R_complete: missing R block or entry for ($a|$b|$c)")
            _metric_dagger(Rblock) * GM[(a, b, c)] * Rblock ==
                GM[(b, a, c)] ||
                return (:DISPROVED,
                        "unitarity/R_isometry: proposed metric is not compatible with braiding ($a|$b|$c)")
            braiding_blocks += 1
        end
    end

    (
        :PROVED,
        RM === nothing ?
            "complete positive fusion-space metric makes every associator an exact isometry" :
            "complete positive fusion-space metric makes every associator and braiding block an exact isometry",
        Dict{String,Any}(
            "compatible_unitarity" => true,
            "metric_model" => "fusion_space_gram@v1",
            "conjugation" =>
                "qqbar_standard_complex_conjugation@v1",
            "associator_blocks_checked" => associator_blocks,
            "braiding_blocks_checked" => braiding_blocks,
            "braiding_isometry_checked" => RM !== nothing,
            "negative_scope" =>
                "candidate_witness_only"))
end

"""Verify a complete exact positive metric witness for matrix-valued F/R data.

This is a proposal-only parent witness relative to supplied exact data.  A
PROVED result establishes parent unitarizability only after binding to a
separately verified fusion or braided parent.  Any failure rejects the supplied
metric; it does not prove that no other compatible metric exists and says
nothing by itself about a refinement child.
"""
function verify_compatible_unitary_witness_v2(
        labels, unit, Nd, FM, GM; RM = nothing)
    _verify_compatible_unitary_witness_blocks(
        labels, unit, Nd, FM, GM; RM = RM)
end

"""Multiplicity-free wrapper for `verify_compatible_unitary_witness_v2`."""
function verify_compatible_unitary_witness(
        labels, unit, Nd, Ftab, Gtab; Rtab = nothing)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar compatible-unitary checker does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (:INPUT_INVALID,
                "unitarity/F_shape: scalar F data must be a dictionary")
    Gtab isa AbstractDict ||
        return (:INPUT_INVALID,
                "unitarity/metric_shape: scalar Gram data must be a dictionary")
    FM = Dict{
        Tuple{String,String,String,String,String,String},
        Dict{Tuple{Int,Int,Int,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "unitarity/F_shape: every scalar F key must be a six-tuple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "unitarity/exactness: every scalar F value must be an exact QQBar element")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    GM = Dict{
        Tuple{String,String,String},
        MatElem}()
    for (key, value) in Gtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "unitarity/metric_shape: every scalar Gram key must be a triple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "unitarity/exactness: every scalar Gram value must be an exact QQBar element")
        GM[key] = matrix(QQBAR, 1, 1, [value])
    end
    RM = if Rtab === nothing
        nothing
    else
        Rtab isa AbstractDict ||
            return (:INPUT_INVALID,
                    "unitarity/R_shape: scalar R data must be a dictionary")
        blocks = Dict{
            Tuple{String,String,String},
            Dict{Tuple{Int,Int},QQBarFieldElem}}()
        for (key, value) in Rtab
            (key isa Tuple && length(key) == 3 &&
             all(x -> x isa String, key)) ||
                return (:INPUT_INVALID,
                        "unitarity/R_shape: every scalar R key must be a triple of string labels")
            value isa QQBarFieldElem ||
                return (:INPUT_INVALID,
                        "unitarity/exactness: every scalar R value must be an exact QQBar element")
            blocks[key] = Dict((1, 1) => value)
        end
        blocks
    end
    _verify_compatible_unitary_witness_blocks(
        labels, unit, Nd, FM, GM; RM = RM)
end

function _classify_unitary_ribbon_child(
        lineage, parent_metric_check::Function)
    lineage[1] == :PROVED || return lineage
    data = lineage[3]
    data["ribbon"] ||
        return (
            :DISPROVED,
            "unitary-ribbon/child_kind: the exact balanced child is not ribbon",
            Dict{String,Any}(
                "child_compatible_unitarity" => "DISPROVED",
                "authority_scope" =>
                    "proposal_only_relative_to_supplied_parent_data",
                "product_authority" => false,
                "obstruction" => "not_a_ribbon_child",
                "drinfeld_lineage_convention" =>
                    data["drinfeld_lineage_convention"]))

    dimensions = data["induced_pivotal_quantum_dimensions"]
    nonreal = sort!([
        label for (label, value) in dimensions if !isreal(value)])
    isempty(nonreal) ||
        return (
            :DISPROVED,
            "unitary-ribbon/nonreal_dimension_obstruction: a unitary ribbon structure cannot have a nonreal simple quantum dimension",
            Dict{String,Any}(
                "child_compatible_unitarity" => "DISPROVED",
                "authority_scope" =>
                    "proposal_only_relative_to_supplied_parent_data",
                "product_authority" => false,
                "obstruction" =>
                    "exact_nonreal_ribbon_quantum_dimension",
                "nonreal_dimension_labels" => nonreal,
                "quantum_dimensions" => dimensions,
                "identification_profile" =>
                    UNITARY_RIBBON_IDENTIFICATION_PROFILE))
    nonpositive = sort!([
        label for (label, value) in dimensions if !(value > 0)])
    isempty(nonpositive) ||
        return (
            :DISPROVED,
            "unitary-ribbon/positive_dimension_obstruction: a unitary ribbon structure cannot have a nonpositive simple quantum dimension",
            Dict{String,Any}(
                "child_compatible_unitarity" => "DISPROVED",
                "authority_scope" =>
                    "proposal_only_relative_to_supplied_parent_data",
                "product_authority" => false,
                "obstruction" =>
                    "exact_nonpositive_ribbon_quantum_dimension",
                "nonpositive_dimension_labels" => nonpositive,
                "quantum_dimensions" => dimensions,
                "identification_profile" =>
                    UNITARY_RIBBON_IDENTIFICATION_PROFILE))

    parent_metric = parent_metric_check()
    if parent_metric[1] in (
            :INPUT_INVALID, :INPUT_INCOMPLETE, :UNSUPPORTED)
        return parent_metric
    elseif parent_metric[1] != :PROVED
        # A rejected candidate metric is not a negative existential result.
        return (
            :UNRESOLVED,
            "unitary-ribbon/parent_metric_witness: the supplied parent metric was rejected, so child compatibility remains unresolved",
            Dict{String,Any}(
                "child_compatible_unitarity" => "UNRESOLVED",
                "authority_scope" =>
                    "proposal_only_relative_to_supplied_parent_data",
                "product_authority" => false,
                "candidate_parent_metric_status" =>
                    string(parent_metric[1]),
                "candidate_parent_metric_message" =>
                    parent_metric[2],
                "negative_scope" =>
                    "rejected_candidate_metric_only"))
    end

    # scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3
    # Galindo Theorem 3.2 makes the verified braiding unitary for the proved
    # unitary parent.  Proposition 3.4 says ribbon structures form a torsor
    # under simple-object signs, and Theorem 3.5 supplies the unique unitary
    # ribbon child.  Exact positivity of every dimension fixes every sign to
    # +1 and therefore identifies this exact enumerated child, rather than
    # merely asserting that some compatible child exists.
    (
        :PROVED,
        "the exact positive-dimensional ribbon child is identified as the unique unitary ribbon child of the supplied unitary parent",
        Dict{String,Any}(
            "parent_unitarizability" => "PROVED",
            "child_compatible_unitarity" => "PROVED",
            "unitary_ribbon_compatibility" => true,
            "authority_scope" =>
                "proposal_only_relative_to_supplied_parent_data",
            "product_authority" => false,
            "identification_profile" =>
                UNITARY_RIBBON_IDENTIFICATION_PROFILE,
            "drinfeld_lineage_convention" =>
                data["drinfeld_lineage_convention"],
            "induced_pivotal_coordinates" =>
                data["induced_pivotal_coordinates"],
            "quantum_dimensions" => dimensions,
            "parent_metric_model" =>
                parent_metric[3]["metric_model"],
            "parent_associator_blocks_checked" =>
                parent_metric[3]["associator_blocks_checked"],
            "parent_braiding_blocks_checked" =>
                parent_metric[3]["braiding_blocks_checked"]))
end

"""Classify one exact ribbon child's compatibility with a supplied parent metric.

The positive path is a theorem-application witness: complete exact parent
metric/F/R isometries plus exact Drinfeld lineage and positive ribbon quantum
dimensions identify the unique unitary ribbon child.  A nonpositive exact
dimension is a child-level obstruction.  Rejection of the supplied metric
leaves the existential compatibility proposition UNRESOLVED.

This remains relative to supplied parent data and has no product identity,
parent-artifact binding, persistent certificate, or release authority.
"""
function verify_unitary_ribbon_child_v2(
        labels, unit, Nd, FM, RM, GM, theta)
    lineage = verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, RM, theta)
    _classify_unitary_ribbon_child(
        lineage,
        () -> verify_compatible_unitary_witness_v2(
            labels, unit, Nd, FM, GM; RM = RM))
end

"""Multiplicity-free wrapper for `verify_unitary_ribbon_child_v2`."""
function verify_unitary_ribbon_child(
        labels, unit, Nd, Ftab, Rtab, Gtab, theta)
    lineage = verify_balanced_pivotal_lineage(
        labels, unit, Nd, Ftab, Rtab, theta)
    _classify_unitary_ribbon_child(
        lineage,
        () -> verify_compatible_unitary_witness(
            labels, unit, Nd, Ftab, Gtab; Rtab = Rtab))
end

"Frobenius-Perron dimension of `a`: the largest real root of the fusion matrix N_a's charpoly."
function perron_dims(labels, unit, Nd; progress = nothing)
    Zx, _ = polynomial_ring(Nemo.ZZ, "x")
    n = length(labels)
    d = Dict{String,QQBarFieldElem}()
    perron_progress = _start_equation_progress(
        progress, "MODULAR_CLASSIFICATION_PERRON_ROOTS",
        () -> length(labels))
    for a in labels
        perron_progress === nothing || _emit_equation_progress(
            perron_progress, "OBSERVED";
            coordinate = (a,), orientation = "ROOT_STARTED",
            subject_role = "fusion_matrix")
        Na = zero_matrix(Nemo.ZZ, n, n)
        for (j, b) in enumerate(labels), (k, c) in enumerate(labels)
            Na[j, k] = get(Nd, (a, b, c), 0)
        end
        reals = [r for r in roots(QQBAR, charpoly(Zx, Na)) if isreal(r)]
        if isempty(reals)
            _fail_equation_progress!(
                perron_progress, (a,); orientation = "NO_REAL_ROOT",
                subject_role = "fusion_matrix")
            return nothing
        end
        d[a] = maximum(reals)
        _advance_equation_progress!(
            perron_progress, (a,); orientation = "ROOT_RETURNED",
            subject_role = "fusion_matrix")
    end
    _finish_equation_progress!(perron_progress)
    du = d[unit]
    return Dict(a => d[a] / du for a in labels)
end

# ---- The modular-rung CLASSIFIER (ADR 0011). Returns a TYPE tag, not a yes/no. `DISPROVED`
# is reserved for INCONSISTENT data (fails a universal axiom); every self-consistent object is
# classified in the lattice fusion -> braided -> {symmetric | pre-modular | modular}, together
# with the gauge-invariant pseudo-unitarity predicate
# dim(C) == FPdim(C). Pseudo-unitarity is not a
# proof of existence of a compatible positive dagger structure, so this verifier never promotes
# it to a UnitaryModularTensorCategoryProfile claim.
function _classify_modular_after_lower_loaded(
        loaded; progress = nothing)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    n = length(labels)
    has_nonunit = any(a != unit for a in labels)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    Nv(a, b, c) = QQb(get(Nd, (a, b, c), 0))
    FK, _, Z, O = fk_closure(labels, unit, Nc, Ftab)
    dual = Dict{String,String}()                                    # a* : the unique b with N(a,b,1)=1
    for a in labels
        st = [b for b in labels if get(Nd, (a, b, unit), 0) == 1]
        dual[a] = length(st) == 1 ? st[1] : a
    end
    dFP = perron_dims(labels, unit, Nd; progress = progress)
    dFP === nothing && return (:UNRESOLVED, "no positive Perron eigenvector")
    # The individual reciprocal bubble 1/F^{a,a*,a}_a is NOT gauge invariant
    # when a != a*: a general vertex-basis change rescales the a and a*
    # bubbles inversely. The gauge-invariant squared norm is their reciprocal
    # product. Pseudo-unitarity is DEFINED by equality of global and FP
    # dimensions, not by an arbitrary presented pivotal dimension.
    norm_progress = _start_equation_progress(
        progress, "MODULAR_CLASSIFICATION_NORMS", () -> 1)
    bub = Dict(a => FK(a, dual[a], a, a, unit, unit) for a in labels)
    if any(iszero(bub[a]) for a in labels)
        _fail_equation_progress!(
            norm_progress, ("simple_object_norms",);
            orientation = "ZERO_F_BUBBLE")
        return (:DISPROVED, "rigidity: zero F-bubble")
    end
    norm2 = Dict(a => O / (bub[a] * bub[dual[a]]) for a in labels)
    if !all(isreal(norm2[a]) && norm2[a] > 0 for a in labels)
        _fail_equation_progress!(
            norm_progress, ("simple_object_norms",);
            orientation = "NONPOSITIVE_OR_NONREAL")
        return (:UNRESOLVED,
                "the reconstructed simple-object squared norms are not positive real; " *
                "the declared F convention is insufficient for this profile")
    end
    global_dim = sum(norm2[a] for a in labels)
    fp_global_dim = sum(dFP[a]^2 for a in labels)
    pseudo_unitary = global_dim == fp_global_dim
    _advance_equation_progress!(
        norm_progress, ("simple_object_norms",);
        orientation = "RETURNED")
    _finish_equation_progress!(norm_progress)
    su(tag) = pseudo_unitary ? tag : Symbol(string(tag) * "_nonunitary")
    base_data = Dict{String,Any}(
        "rank" => n,
        "pseudo_unitary" => pseudo_unitary,
        "unitarizability" => pseudo_unitary ? "UNRESOLVED" :
                                                "DISPROVED_BY_NON_PSEUDOUNITARITY",
        "spherical_structure" => pseudo_unitary ? "PROVED" : "NOT_SUPPLIED",
        "spherical_structure_origin" => pseudo_unitary ?
            "canonical_from_pseudounitarity" : "none",
        "global_dimension" => string(global_dim),
        "fp_global_dimension" => string(fp_global_dim))

    # ---- fusion rung: no braiding data -> a fusion category (not braided) ----
    if isempty(Rtab) && has_nonunit
        return (su(:fusion),
                "rank=$n fusion category (no braiding data); " *
                "pseudo_unitary=$pseudo_unitary; full unitarizability " *
                (pseudo_unitary ? "unresolved" : "excluded by non-pseudo-unitarity"),
                base_data)
    end

    # ---- braided rung: pentagon + hexagon already verified above ----
    R(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)
    transparent = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_MUGER_CENTER") do
        [
            a for a in labels
            if all(!Nc(a, b, c) || isone(R(a, b, c) * R(b, a, c))
                   for b in labels, c in labels)
        ]
    end
    center_kind = length(transparent) == 1 && only(transparent) == unit ? "trivial" :
                  length(transparent) == n ? "symmetric" : "nontrivial"
    merge!(base_data, Dict{String,Any}(
        "muger_center_simple_labels" => transparent,
        "muger_center_kind" => center_kind,
        "ribbon_structure" => pseudo_unitary ? "PROVED" : "NOT_SUPPLIED",
        "ribbon_structure_origin" => pseudo_unitary ?
            "canonical_spherical_structure_plus_braiding" : "none"))

    # The N/F/R contract contains no pivotal, spherical, or ribbon witness.
    # For a pseudo-unitary fusion category ENO's canonical spherical structure
    # supplies that missing structure and makes the trace formulas below
    # meaningful. Outside the pseudo-unitary branch, N/F/R alone certifies the
    # braided and Müger-centre rungs, but not an MTC or modular data.
    if !pseudo_unitary
        tag = center_kind == "trivial" ? :nondegenerate_braided_nonunitary :
              center_kind == "symmetric" ? :symmetric_nonunitary :
                                           :degenerate_braided_nonunitary
        return (tag,
                "rank=$n braided fusion category; Müger center=$center_kind; " *
                "non-pseudo-unitary, so unitarizability is excluded; " *
                "no pivotal/spherical/ribbon witness was supplied, hence no MTC claim",
                base_data)
    end

    # On the pseudo-unitary branch the canonical spherical dimensions are the
    # positive Frobenius-Perron dimensions.
    d = dFP
    theta = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_CANONICAL_TWISTS") do
        Dict(
            a => (
                sum(Nv(a, a, c) * d[c] * R(a, a, c)
                    for c in labels) / d[a])
            for a in labels)
    end
    # Failure of the derived canonical twist to have finite order cannot refute
    # the already-proved braided category. It signals a convention/checker
    # mismatch in this stronger derived profile and therefore fails closed.
    twists_have_finite_order = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_TWIST_ORDERS") do
        all(is_root_of_unity(theta[a]) for a in labels)
    end
    twists_have_finite_order ||
        return (:UNRESOLVED,
                "pseudo-unitary braided category proved, but the reconstructed " *
                "canonical twist was not certified as finite order",
                merge(base_data, Dict("lower_rung" => "braided_pseudounitary")))

    D2, Dtot = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_TOTAL_DIMENSION") do
        exact_squared_dimension = sum(d[a]^2 for a in labels)
        (exact_squared_dimension, sqrt(exact_squared_dimension))
    end
    iszero(Dtot) &&
        return (:UNRESOLVED, "canonical total quantum dimension D^2 = 0", base_data)
    Sij(a, b) = sum(
        Nv(dual[a], b, c) * theta[c] /
            (theta[a] * theta[b]) * d[c]
        for c in labels) / Dtot
    S, Cmat, Tv, cc = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_MODULAR_DATA") do
        exact_s = matrix(
            QQBAR,
            [Sij(labels[i], labels[j]) for i in 1:n, j in 1:n])
        exact_c = matrix(
            QQBAR,
            [labels[j] == dual[labels[i]] ? O : Z
             for i in 1:n, j in 1:n])
        exact_t = [theta[labels[i]] for i in 1:n]
        # e^{2πic/8} (Gauss sum)
        exact_cc = sum(d[a]^2 * theta[a] for a in labels) / Dtot
        (exact_s, exact_c, exact_t, exact_cc)
    end
    # Exact root-of-unity phases are available directly from Calcium.  Preserve
    # both the label-indexed T data and its sorted relabelling-invariant
    # fingerprint as canonical rational strings.  `twist_h` remains a numeric
    # compatibility/display field for verdicts@v1; no scientific equality or
    # catalogue identity decision may depend on it.
    twist_phase, twist_h_exact = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_TWIST_PHASES") do
        exact_phases = Dict(
            a => _root_of_unity_phase(theta[a]) for a in labels)
        (exact_phases, sort(collect(values(exact_phases))))
    end
    twist_h_by_label_exact = Dict(
        a => _rational_string(twist_phase[a]) for a in labels)
    braided_data = merge(copy(base_data), Dict{String,Any}(
        "twist_h" => Float64.(twist_h_exact),
        "twist_h_exact" => _rational_string.(twist_h_exact),
        "twist_h_by_label_exact" => twist_h_by_label_exact))

    # Müger degeneracy is checked directly from the exact double braiding; the
    # derived S determinant is an independent consistency check, not the sole
    # classification oracle.
    s_degenerate = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_S_DETERMINANT") do
        iszero(det(S))
    end
    center_degenerate = center_kind != "trivial"
    s_degenerate == center_degenerate ||
        return (:UNRESOLVED,
                "direct Müger-center and reconstructed S-determinant tests disagree",
                merge(braided_data, Dict("lower_rung" => "braided_pseudounitary")))
    if center_degenerate
        symmetric = center_kind == "symmetric"
        return (symmetric ? :symmetric : :premodular,
                "rank=$n $(symmetric ? "symmetric" : "pre-modular") " *
                "(nontrivial Müger center); pseudo_unitary=true; " *
                "full unitarizability unresolved",
                braided_data)
    end
    # ---- modular consistency: S symmetric, S^2 = C, (ST)^3 = cc S^2, |Gauss|=1 ----
    # These identities cross-check the canonical spherical/ribbon derivation.
    # Their failure cannot refute the lower braided category and, after direct
    # triviality of the Müger center has been proved, is treated as an
    # unresolved verifier/convention defect rather than a new mathematical
    # "non-modular" type.
    ST = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_ST_MATRIX") do
        S * diagonal_matrix(Tv)
    end
    s_sym = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_S_SYMMETRY") do
        S == transpose(S)
    end
    s2c = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_S_SQUARED") do
        S * S == Cmat
    end
    st3 = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_ST_CUBED") do
        ST * ST * ST == cc * (S * S)
    end
    gok = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_GAUSS_NORM") do
        iszero(cc * conj(cc) - O)
    end
    if !(s_sym && s2c && st3 && gok)
        why = !s_sym ? "S not symmetric" : !s2c ? "S^2 != charge conjugation" :
              !st3 ? "(ST)^3 != e^{2πic/8} S^2" : "|Gauss| != 1"
        return (:UNRESOLVED,
                "pseudo-unitary nondegenerate braided category proved, but the " *
                "reconstructed canonical modular data failed an internal identity: $why",
                merge(braided_data,
                      Dict("lower_rung" => "nondegenerate_braided_pseudounitary")))
    end
    # A numeric complex pair is retained for plots and legacy reports, while
    # the scientific invariant is the exact root-of-unity phase.  Failure to
    # establish finite order cannot be replaced by a floating argument.
    gauss_has_finite_order = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_GAUSS_ORDER") do
        is_root_of_unity(cc)
    end
    gauss_has_finite_order ||
        return (:UNRESOLVED,
                "the exact modular identities hold, but the Gauss anomaly was " *
                "not certified as a root of unity",
                merge(braided_data,
                      Dict("lower_rung" => "nondegenerate_braided_pseudounitary")))
    gauss_phase = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_GAUSS_PHASE") do
        _root_of_unity_phase(cc)
    end
    central_charge_mod_8 = 8 * gauss_phase
    gz = cnum(cc)
    return (:MTC_pseudounitary,
            "rank=$n e^{2πic/8}=$(cc) pseudo_unitary=true; " *
            "full unitarizability unresolved",
            merge(braided_data, Dict{String,Any}(
                "gauss" => [real(gz), imag(gz)],
                "gauss_phase_exact" => _rational_string(gauss_phase),
                "central_charge_mod_8_exact" =>
                    _rational_string(central_charge_mod_8))))
end

"""Verify one exact scalar presentation through its applicable object rungs.

The specification is parsed once.  The based-ring, rigidity, invertibility,
and pentagon predicates run once; if the presentation supplies a braiding (or
is rank one, where the trivial braiding is forced), both hexagons run once;
classification then consumes that already verified lower rung.  ``nothing``
means that a higher rung was not executed after an earlier failure or because
no braiding was supplied.  It is never a scientific verdict.

This entry point certifies only the supplied closed presentation.  It performs
no solution-family exhaustion, equivalence quotient, or category-census
claim.  The standalone public rung functions remain independent differential
and fresh-replay oracles.
"""
function _verify_closed_scalar_loaded(
        loaded; progress = nothing)
    fusion = _verify_fusion_category_loaded(
        loaded; progress = progress)
    fusion[1] == :PROVED || return (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = nothing,
        classification = nothing)

    labels, unit, _, _, Rtab = loaded.data
    has_nonunit = any(label != unit for label in labels)
    braided_applicable = !(isempty(Rtab) && has_nonunit)
    braided = braided_applicable ?
        _verify_braided_after_fusion_loaded(
            loaded; progress = progress) : nothing
    braided !== nothing && braided[1] != :PROVED && return (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = braided,
        classification = nothing)

    (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = braided,
        classification = _classify_modular_after_lower_loaded(
            loaded; progress = progress))
end

function _prepare_closed_scalar_object(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_scalar_spec_envelope(
                input_path; progress = progress),
            path)
    if input_error !== nothing
        return (
            verification = (
                scope = "single_exact_scalar_presentation",
                fusion = input_error,
                braided = nothing,
                classification = nothing),
            loaded = nothing)
    end
    (
        verification = _verify_closed_scalar_loaded(
            loaded; progress = progress),
        loaded = loaded)
end

verify_closed_scalar_object(path; progress = nothing) =
    _prepare_closed_scalar_object(
        path; progress = progress).verification

function _verify_modular_loaded(loaded; progress = nothing)
    labels, unit, _, _, Rtab = loaded.data
    # Verify the complete lower rung before deriving any dimensions or modular
    # data. An invalid presentation must not be masked by a stronger-rung
    # pre-check failure. Rank one has a unique trivial braiding even though its
    # compact R table is empty; for higher rank an empty R table supplies only
    # fusion data.
    has_nonunit = any(a != unit for a in labels)
    lower = if isempty(Rtab) && has_nonunit
        _verify_fusion_category_loaded(loaded; progress = progress)
    else
        _verify_braided_loaded(loaded; progress = progress)
    end
    lower[1] == :PROVED || return lower
    _classify_modular_after_lower_loaded(loaded; progress = progress)
end

function verify_modular(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_scalar_spec_envelope(
                input_path; progress = progress),
            path)
    input_error === nothing || return input_error
    _verify_modular_loaded(loaded; progress = progress)
end

function _scalar_child_matches_parent(
        parent::_VerifiedScalarFusionParent, child_loaded)
    parent_labels, parent_unit, parent_N, parent_F, _ =
        parent.loaded.data
    child_labels, child_unit, child_N, child_F, _ =
        child_loaded.data
    child_labels == parent_labels &&
        child_unit == parent_unit &&
        child_N == parent_N &&
        child_F == parent_F
end

function _verify_modular_child(
        parent::_VerifiedScalarFusionParent, path)
    child_loaded, input_error =
        _safe_load(_load_scalar_spec_envelope, path)
    input_error === nothing ||
        return (verdict = input_error, loaded = nothing)
    metadata_error = _scalar_metadata_gate(child_loaded)
    metadata_error === nothing ||
        return (verdict = metadata_error, loaded = nothing)
    _scalar_child_matches_parent(parent, child_loaded) ||
        return (
            verdict = (
                :INPUT_INVALID,
                "modular child N/F presentation does not exactly match " *
                "its verified fusion parent"),
            loaded = nothing)

    labels, unit, _, _, Rtab = child_loaded.data
    has_nonunit = any(a != unit for a in labels)
    if !(isempty(Rtab) && has_nonunit)
        braided =
            _verify_braided_after_fusion_loaded(child_loaded)
        braided[1] == :PROVED ||
            return (verdict = braided, loaded = child_loaded)
    end
    (
        verdict =
            _classify_modular_after_lower_loaded(child_loaded),
        loaded = child_loaded)
end

function _verify_modular_children(
        parent::_VerifiedScalarFusionParent,
        child_paths::AbstractVector)
    [_verify_modular_child(parent, path) for path in child_paths]
end

"""Verify a batch of scalar R children against one exact fusion parent.

The parent is parsed and its complete based-ring, rigidity, invertibility, and
pentagon ladder is verified once. Each child is then parsed once, required to
carry exactly the same labels, unit, N, and F values, and independently checked
for complete/nondegenerate R data, both hexagons, and every requested modular
classification predicate. Parent failure returns no child verdicts because no
verified reuse boundary exists. The process-local parent proof state is never
serialized; fresh replay reconstructs it from `parent_path`.
"""
function verify_modular_children(
        parent_path, child_paths::AbstractVector)
    prepared = _prepare_scalar_fusion_parent(parent_path)
    prepared.parent === nothing &&
        return (parent = prepared.verdict, children = Any[])
    results =
        _verify_modular_children(prepared.parent, child_paths)
    (
        parent = prepared.verdict,
        children = [result.verdict for result in results])
end
end
