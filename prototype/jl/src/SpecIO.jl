"""Exact specification input/output and finite operational progress.

One byte/value boundary serves scalar and matrix consumers. The narrow scalar
loader accepts spec@v3 envelopes; the kernels still check completeness. General
and legacy interpretation stays in Verify. Writers emit proposals, never
validity, identity or catalogue verdicts. Native values need no solver to encode.
"""
module SpecIO


include(joinpath(@__DIR__, "Exact.jl"))
using .Exact, Nemo
import JSON

export SpecificationInputError, VerifierCapabilityError,
       load, is_json_integer, start_progress, advance_progress!,
       fail_progress!, finish_progress!, parse_exact_json, load_spec_document,
       rebuild_exact,
       canonical_json, emit_spec, matrix_spec, emit_matrix_spec


const SPEC_FIELDS = Set([
    "schema", "ring", "cat", "labels", "unit", "N", "F", "R",
    "unrecognised", "multiplicity_free"])
const SPEC_V3_FIELDS = union(setdiff(SPEC_FIELDS,
    Set(["ring", "cat", "unrecognised", "multiplicity_free"])), Set(["indexing"]))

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

function _plain_json(value::_UniqueJSONDict)
    # The parser owns this tree. Unwrap its duplicate-checking dictionaries
    # in place instead of allocating a second complete scientific document.
    for (key, item) in value.data
        value.data[key] = _plain_json(item)
    end
    value.data
end
_plain_json(value::AbstractVector) = map!(_plain_json, value, value)
_plain_json(value) = value

"""Parse already-bound JSON bytes without overwriting duplicate object keys.

Known syntax failures become typed input-contract errors; unexpected failures
propagate. Callers supply context for the diagnostic, not a parsing policy.
"""
function parse_exact_json(bytes; description = "JSON specification")
    parsed = try
        JSON.parse(bytes; dicttype = _UniqueJSONDict)
    catch error
        error isa SpecificationInputError &&
            rethrow()
        (error isa ArgumentError || error isa BoundsError) ||
            rethrow()
        throw(SpecificationInputError(
            "invalid $description: " *
            sprint(showerror, error)))
    end
    _plain_json(parsed)
end

"""Read outside the syntax-error adapter: missing bytes are not invalid data."""
load_spec_document(path) = parse_exact_json(read(path, String))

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
same load may reuse its reconstruction. Ordinary readers receive independent
mutable elements. A private read-only verifier load may borrow representatives
for the lifetime of that call; it must never mutate them or expose them as an
editable input. JSON object key order is not part of the literal identity.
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
        decoder::_ExactSpecValueDecoder, value; read_only::Bool=false)
    key = _exact_literal_key(value)
    if haskey(decoder.values, key)
        decoder.hits += 1
        # QQBarFieldElem is mutable. Ordinary readers copy the cached root;
        # only the private read-only verifier load may share its identity.
        stored = decoder.values[key]
        return (read_only ? stored : deepcopy(stored)), decoder.tokens[key]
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
    (read_only ? decoder.values[key] : decoded), token
end

function _decode_exact_spec_value!(decoder::_ExactSpecValueDecoder, value;
        read_only::Bool=false)
    decoded, _ = _decode_exact_spec_value_and_token!(decoder, value; read_only=read_only)
    decoded
end

function _decode_exact_spec_value!(
        decoder::_ExactSpecValueDecoder, value,
        progress, coordinate; orientation, read_only::Bool=false)
    try
        decoded = _decode_exact_spec_value!(decoder, value; read_only=read_only)
        advance_progress!(
            progress, coordinate; orientation = orientation)
        decoded
    catch
        fail_progress!(
            progress, coordinate; orientation = orientation)
        rethrow()
    end
end

function _decode_exact_spec_value_and_token!(
        decoder::_ExactSpecValueDecoder, value,
        progress, coordinate; orientation)
    try
        decoded = _decode_exact_spec_value_and_token!(decoder, value)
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
    fields = expected_schema == "spec@v3" && j isa AbstractDict ?
        union(expected_fields, intersect(Set(keys(j)),
            Set(["ring", "cat", "unrecognised", "multiplicity_free"]))) : expected_fields
    _exact_fields(j, fields, "$expected_schema document")
    j["schema"] == expected_schema ||
        throw(SpecificationInputError("expected a $expected_schema document"))
    for name in ("ring", "cat")
        !haskey(j, name) || j[name] isa String ||
            throw(SpecificationInputError("$name must be a string when supplied"))
    end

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
    # Validate every supplied row before taking the mathematical sparse view;
    # filtering inside the loop would hide repeated zero coordinates. Raw
    # documents and retained evidence keep their original encoding.
    filter!(entry -> !iszero(last(entry)), Nd)

    j["F"] isa AbstractDict || throw(SpecificationInputError("F must be an object"))
    j["R"] isa AbstractDict || throw(SpecificationInputError("R must be an object"))
    raw_unrecognised = get(j, "unrecognised", String[])
    raw_unrecognised isa AbstractVector && all(x -> x isa String, raw_unrecognised) ||
        throw(SpecificationInputError("unrecognised must be an array of strings"))
    multiplicity_free = get(j, "multiplicity_free", all(n <= 1 for n in values(Nd)))
    multiplicity_free isa Bool ||
        throw(SpecificationInputError("multiplicity_free must be a boolean"))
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

# Operational progress for exact input/verifier phases is deliberately a callback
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
            timed = now - tracker.last_report_ns >=
                _EQUATION_PROGRESS_MIN_INTERVAL_NS
            if timed || tracker.completed == tracker.total
                _emit_equation_progress(
                    tracker, "OBSERVED";
                    coordinate = coordinate, orientation = orientation,
                    observation_paced = timed,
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


"""CANONICAL JSON (sorted object keys, deterministic element order) -- artifact bytes must be a
pure function of content, independent of Dict iteration order (the e2e byte-determinism debt)."""
canonical_json(x::AbstractString) = JSON.json(x)
canonical_json(x::Bool) = x ? "true" : "false"
canonical_json(x::Real) = JSON.json(x)
canonical_json(::Nothing) = "null"
canonical_json(x::Tuple) = canonical_json(collect(x))
canonical_json(x::AbstractVector) = "[" * join((canonical_json(v) for v in x), ",") * "]"
canonical_json(d::AbstractDict) = "{" * join(("$(JSON.json(String(k))):$(canonical_json(v))"
                                      for (k, v) in sort!(collect(d); by = p -> String(first(p)))), ",") * "}"

"""Write a proposed categorification (labels, unit, N, F-table, optional R-table) as a scalar `spec@v3`
JSON for the exact checkers.  The SOLVER proposes; `Verify.verify_fusion_category` /
`Verify.verify_modular` on this file certify.  CANONICAL serialization: byte-identical output
for identical content (N rows sorted, object keys sorted)."""
function emit_spec(labels, unit, Nd, ftab, path;
                   rtab = Dict{NTuple{3,String},Nemo.QQBarFieldElem}(),
                   ring = nothing, cat = nothing)
    N = [Any[a, b, c, n] for ((a, b, c), n) in sort(collect(Nd))]
    F = Dict(join(k, "|") => serialize_qqbar(v) for (k, v) in ftab)
    Rr = Dict(join(k, "|") => serialize_qqbar(v) for (k, v) in rtab)
    o = Dict("schema" => "spec@v3", "indexing" => "scalar@v1",
             "labels" => labels,
             "unit" => unit, "N" => N, "F" => F, "R" => Rr,
             "unrecognised" => String[], "multiplicity_free" => true)
    ring === nothing || (o["ring"] = ring)
    cat === nothing || (o["cat"] = cat)
    open(path, "w") do fh; write(fh, canonical_json(o)); end
    path
end

"""Assemble a complete matrix-valued `(N,F,R)` proposal as a `spec@v3` document.

The caller supplies exact QQBar block dictionaries under the accepted
source-row/target-column convention. Every coordinate is serialized through
the exact root-index identity; this assembler performs no numerical recognition,
gauge quotient, or completeness inference. The independent matrix checker
must still admit the output. An optional `coordinate_advance` callback
observes each serialized F/R coordinate; emit_matrix_spec also reports its
final write. It is an operational counting hook and has no scientific authority. Equal exact values
share one encoding only within this invocation; every coordinate is emitted.
"""
function matrix_spec(
        labels, unit, Nd, fblocks;
        rblocks = Dict(),
        ring = nothing,
        cat = nothing,
        coordinate_advance = nothing)
    fusion_rows = [
        Any[a, b, c, multiplicity]
        for ((a, b, c), multiplicity) in
            sort(collect(Nd); by = pair -> pair[1])]
    encoded_values = Dict{Any,Any}()
    ftable = Dict{String,Any}()
    for (base, block) in fblocks, (indices, value) in block
        key = join(
            vcat(collect(base), string.(collect(indices))), "|")
        haskey(ftable, key) && error("matrix F coordinate emitted twice")
        ftable[key] = get!(encoded_values, value) do
            serialize_qqbar(value)
        end
        coordinate_advance === nothing ||
            coordinate_advance(("F", base..., indices...))
    end
    rtable = Dict{String,Any}()
    for (base, block) in rblocks, (indices, value) in block
        key = join(
            vcat(collect(base), string.(collect(indices))), "|")
        haskey(rtable, key) && error("matrix R coordinate emitted twice")
        rtable[key] = get!(encoded_values, value) do
            serialize_qqbar(value)
        end
        coordinate_advance === nothing ||
            coordinate_advance(("R", base..., indices...))
    end
    document = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "labels" => labels,
        "unit" => unit,
        "N" => fusion_rows,
        "F" => ftable,
        "R" => rtable,
        "unrecognised" => String[],
        "multiplicity_free" =>
            all(multiplicity <= 1
                for multiplicity in values(Nd)))
    ring === nothing || (document["ring"] = ring)
    cat === nothing || (document["cat"] = cat)
    document
end

"""Write the same complete matrix proposal assembled by matrix_spec."""
function emit_matrix_spec(labels, unit, Nd, fblocks, path;
        coordinate_advance=nothing, kwargs...)
    document = matrix_spec(labels, unit, Nd, fblocks;
        coordinate_advance=coordinate_advance, kwargs...)
    open(path, "w") do io
        write(io, canonical_json(document))
    end
    coordinate_advance === nothing ||
        coordinate_advance(("DOCUMENT_WRITE",))
    path
end

end
