"""Exact materialization of one complete scalar spec@v3 presentation.

This shared boundary rejects ambiguous JSON and reconstructs every algebraic
coordinate exactly.  It does not check based-ring, pentagon, hexagon, identity,
or catalogue propositions.
"""
module ScalarSpec


include(joinpath(@__DIR__, "Exact.jl"))
using .Exact, Nemo
import JSON

export SpecificationInputError, VerifierCapabilityError,
       load, is_json_integer, start_progress, advance_progress!,
       fail_progress!, finish_progress!


const SPEC_FIELDS = Set([
    "schema", "ring", "cat", "labels", "unit", "N", "F", "R",
    "unrecognised", "multiplicity_free"])
const SPEC_V3_FIELDS = union(SPEC_FIELDS, Set(["indexing"]))

is_json_integer(x) = x isa Integer && !(x isa Bool)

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
inside nested F/R algebraic-value objects.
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

function _exact_fields(x, expected, what)
    x isa AbstractDict || throw(SpecificationInputError("$what must be an object"))
    actual = Set(keys(x))
    actual == Set(expected) ||
        throw(SpecificationInputError("$what has fields $(sort!(collect(actual))); expected $(sort!(collect(expected)))"))
end

function _machine_integer(x, what)
    is_json_integer(x) || throw(SpecificationInputError("$what must be an integer (booleans are not integers)"))
    typemin(Int) <= x <= typemax(Int) ||
        throw(VerifierCapabilityError(
            "$what is mathematically valid but outside this verifier's " *
            "addressable integer range"))
    Int(x)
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
        all(is_json_integer, rat) ||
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
        all(is_json_integer, raw) ||
            throw(SpecificationInputError(
                "indexed algebraic polynomial coefficients must be integers (not booleans)"))
        is_json_integer(x["root_index"]) ||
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
    hits::Int
    misses::Int
end

_ExactSpecValueDecoder() =
    _ExactSpecValueDecoder(Dict{Any,QQBarFieldElem}(), 0, 0)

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

function _decode_exact_spec_value!(decoder::_ExactSpecValueDecoder, value)
    key = _exact_literal_key(value)
    if haskey(decoder.values, key)
        decoder.hits += 1
        # QQBarFieldElem is mutable.  Cache the expensive exact-root
        # reconstruction, not object identity: every loaded coordinate keeps
        # the independent element semantics of a fresh rebuild.
        return deepcopy(decoder.values[key])
    end
    decoded = rebuild_exact(value)
    # Keep a private source for subsequent copies so the first returned
    # coordinate can never mutate the cached representative.
    decoder.values[key] = deepcopy(decoded)
    decoder.misses += 1
    decoded
end

function _decode_exact_spec_value!(
        decoder::_ExactSpecValueDecoder, value,
        progress, coordinate; orientation)
    try
        decoded = _decode_exact_spec_value!(decoder, value)
        advance_progress!(
            progress, coordinate; orientation = orientation)
        decoded
    catch
        fail_progress!(
            progress, coordinate; orientation = orientation)
        rethrow()
    end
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
    exact_progress = start_progress(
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
    finish_progress!(
        exact_progress;
        unique_values = length(decoder.values),
        cache_hits = decoder.hits,
        cache_misses = decoder.misses)
    (
        data = (labels, unit, Nd, F, R),
        unrecognised = unrecognised,
        multiplicity_free = multiplicity_free)
end

function load(path; progress = nothing)
    document = load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(SpecificationInputError(
            "closed scalar verifier requires spec@v3"))
    _load_spec_v3_scalar_envelope(
        path; document = document, progress = progress)
end

# Operational progress for exact scalar phases is deliberately a callback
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

function start_progress(progress, phase, total_builder)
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

@inline function advance_progress!(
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

function fail_progress!(
        tracker::Union{Nothing,_EquationProgressTracker}, coordinate;
        orientation = nothing, details...)
    tracker === nothing && return nothing
    _emit_equation_progress(
        tracker, "FAILED";
        coordinate = coordinate, orientation = orientation,
        details...)
end

function finish_progress!(
        tracker::Union{Nothing,_EquationProgressTracker};
        details...)
    tracker === nothing && return nothing
    _emit_equation_progress(
        tracker, "RETURNED"; details...)
end

end
