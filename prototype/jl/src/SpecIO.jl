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
       rebuild_exact, ExactValueDecoder, decode_exact_value!,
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

function _exact_rational(rat)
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
    Nemo.QQ(rat[1], rat[2])
end

"""Rebuild an algebraic value under the exact-root `spec@v3` contract."""
function rebuild_exact(x)
    x isa AbstractDict ||
        throw(SpecificationInputError("algebraic number must be an object"))
    fields = Set(keys(x))
    if fields == Set(["rat"])
        return QQb(_exact_rational(x["rat"]))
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

"""Operation-local decoder for repeated exact algebraic literals.

The cache key preserves the complete parsed JSON structure, including scalar
types. Independent literals pass through `rebuild_exact`. Contextual power
coordinates use the once-checked generator and exact reduced rational pairs;
they do not reconstruct an independent polynomial/root for each coefficient.
Only a structurally identical complete value literal already admitted in this
same input preparation may reuse its reconstruction. Ordinary readers receive independent
mutable elements. A private read-only verifier load may borrow representatives
for the lifetime of that call; it must never mutate them or expose them as an
editable input. JSON object key order is not part of the literal identity.
"""
mutable struct ExactValueDecoder{T}
    values::Dict{Any,T}
    hits::Int
    misses::Int
    field::Any
    root::Union{Nothing,QQBarFieldElem}
end

ExactValueDecoder() = ExactValueDecoder(Dict{Any,QQBarFieldElem}(), 0, 0, nothing, nothing)

"""One exact embedding for contextual power coordinates, never a category proof.

Pass only the optional exact generator, not a category or task envelope.
Ordinary readers request embedded QQBar values. A consumer selecting
`native_field=true` must supply only rational/power coordinates in that field;
otherwise use the ordinary reader, which also accepts independent root literals.
No conjugation closure is required. This reader checks coefficient semantics,
not category domains or equations, including for independent replay kernels.
"""
function ExactValueDecoder(raw; native_field=false, progress=nothing)
    raw === nothing && return ExactValueDecoder()
    tracker = start_progress(progress, "EXACT_INPUT_FIELD", () -> 1)
    root = rebuild_exact(raw)
    haskey(raw, "coeffs") || throw(SpecificationInputError(
        "coefficient_field must select a nonrational algebraic generator"))
    field = if native_field
        P, _ = polynomial_ring(Nemo.QQ, "t"; cached=false)
        polynomial = P(BigInt.(raw["coeffs"]))
        # rebuild_exact already proved irreducibility and the selected root.
        first(number_field(divexact(polynomial, leading_coefficient(polynomial)), "theta";
                           cached=false, check=false))
    else
        nothing
    end
    T = field === nothing ? QQBarFieldElem : typeof(field(0))
    advance_progress!(tracker, "generator")
    finish_progress!(tracker)
    ExactValueDecoder(Dict{Any,T}(), 0, 0, field, root)
end

function _decode_field_coordinate(decoder, value)
    if value isa AbstractDict && Set(keys(value)) == Set(["coordinates"])
        decoder.root === nothing && throw(SpecificationInputError(
            "power coordinates require an exact coefficient_field"))
        raw = value["coordinates"]
        raw isa AbstractVector && 1 <= length(raw) <= Nemo.degree(decoder.root) ||
            throw(SpecificationInputError("power coordinates are empty or exceed the field degree"))
        coefficients = map(_exact_rational, raw)
        K = decoder.field
        P = K === nothing ? first(polynomial_ring(Nemo.QQ, "coordinate")) :
                            parent(defining_polynomial(K))
        polynomial = P(coefficients)
        # Use the same exact polynomial-evaluation primitive as embedded_value
        # in CoefficientFields. QQBar binary Horner steps repeatedly reconstruct
        # intermediate algebraic values and are prohibitively costly here.
        return K === nothing ? evaluate(polynomial, decoder.root) : K(polynomial)
    end
    decoder.field === nothing && return rebuild_exact(value)
    _exact_fields(value, ["rat"], "field rational")
    decoder.field(_exact_rational(value["rat"]))
end

function _exact_literal_key(value)
    # Private structural snapshots: tuple arity encodes vector lengths in Julia
    # types and made long field-coordinate inputs pay repeated JIT compilation.
    if value isa AbstractDict
        entries = [
            (String(key), _exact_literal_key(item))
            for (key, item) in value]
        sort!(entries; by = first)
        return (:object, entries)
    elseif value isa AbstractVector
        return (
            :array,
            Any[_exact_literal_key(item) for item in value])
    end
    (:scalar, typeof(value), value)
end

function decode_exact_value!(decoder::ExactValueDecoder, value;
        read_only::Bool=false)
    key = _exact_literal_key(value)
    stored = if haskey(decoder.values, key)
        decoder.hits += 1
        decoder.values[key]
    else
        decoded = _decode_field_coordinate(decoder, value)
        decoder.values[key] = decoded
        decoder.misses += 1
        decoded
    end
    # QQBarFieldElem is mutable. Keep one representative: ordinary readers
    # receive independent copies; a private read-only verifier borrows it.
    read_only ? stored : deepcopy(stored)
end

"""Decode a proposed fusion-space metric in the exact field of its parent.
The metric predicate separately checks completeness, positivity and isometries."""
function decode_gram!(decoder::ExactValueDecoder, N, blocks)
    blocks isa AbstractDict || throw(SpecificationInputError("Gram data must be an object"))
    G = Dict{NTuple{3,String},MatElem}()
    for (key, rows) in blocks
        parts = split(key,"|")
        length(parts) == 3 || throw(SpecificationInputError("invalid Gram channel"))
        channel = NTuple{3,String}(parts)
        m = get(N,channel,0)
        rows isa AbstractVector && length(rows) == m && m > 0 &&
            all(row -> row isa AbstractVector && length(row) == m, rows) ||
            throw(SpecificationInputError("Gram shape differs from its fusion channel"))
        G[channel] = matrix(QQb, [decode_exact_value!(decoder, rows[i][j]) for i in 1:m, j in 1:m])
    end
    G
end

function decode_exact_value!(
        decoder::ExactValueDecoder, value,
        progress, coordinate; orientation, read_only::Bool=false)
    try
        decoded = decode_exact_value!(decoder, value; read_only=read_only)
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
            Set(["ring", "cat", "unrecognised", "multiplicity_free", "coefficient_field"]))) : expected_fields
    _exact_fields(j, fields, "$expected_schema document")
    j["schema"] == expected_schema ||
        throw(SpecificationInputError("expected a $expected_schema document"))
    !haskey(j, "coefficient_field") || j["coefficient_field"] isa AbstractDict ||
        throw(SpecificationInputError("coefficient_field must be an exact generator object"))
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
        path; document = nothing, progress = nothing, native_field=false)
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
    decoder = ExactValueDecoder(get(j, "coefficient_field", nothing);
        native_field=native_field && all(v isa AbstractDict && !haskey(v, "coeffs")
            for name in ("F", "R") for v in values(j[name])), progress=progress)
    T = valtype(decoder.values)
    F = Dict{NTuple{6,String},T}()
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
        F[key] = decode_exact_value!(
            decoder, x, exact_progress, k;
            orientation = "F")
    end
    R = Dict{NTuple{3,String},T}()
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
        R[key] = decode_exact_value!(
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
        coefficient_field = decoder.field,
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

The caller supplies exact block dictionaries under the accepted
source-row/target-column convention: QQBar values use independent root literals;
native number-field values use `coefficient_field=(K, exact_generator)` and
rational power coordinates in that embedding. This assembler performs no numerical recognition,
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
        coefficient_field = nothing,
        coordinate_advance = nothing)
    # Native K-valued matrices need no per-entry minimal-polynomial encoding.
    # The exact root fixes the interpretation of every power coordinate once.
    generator = nothing
    encode = serialize_qqbar
    if coefficient_field !== nothing
        K, root = coefficient_field
        generator = serialize_qqbar(root)
        haskey(generator, "coeffs") && length(generator["coeffs"])-1 == degree(K) &&
            iszero(evaluate(defining_polynomial(K), root)) ||
            throw(SpecificationInputError("coefficient field and exact generator do not agree"))
        encode = function(value)
            parent(value) === K || throw(SpecificationInputError(
                "a field-coordinate value belongs to another field"))
            terms = [[BigInt(numerator(coeff(value,i))), BigInt(denominator(coeff(value,i)))]
                     for i in 0:degree(K)-1]
            while length(terms)>1 && last(terms)==[0,1]
                pop!(terms)
            end
            length(terms)==1 ? Dict("rat"=>only(terms)) : Dict("coordinates"=>terms)
        end
    end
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
            encode(value)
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
            encode(value)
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
    generator === nothing || (document["coefficient_field"] = generator)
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
