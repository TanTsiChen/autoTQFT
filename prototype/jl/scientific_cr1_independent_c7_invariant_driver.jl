#!/usr/bin/env julia

"""Evaluate independently prepared scalar gauge-character monomials.

The Python/SymPy caller owns canonical-N enumeration, the complete minimizer
fibre, coordinate universes, character matrices, supports, and saturated
integer kernels.  This isolated evaluator owns only exact algebraic-number
reconstruction and evaluation of every supplied monomial.  It deliberately
does not import the primary C7 orbit implementation.
"""

include(joinpath(@__DIR__, "src", "Exact.jl"))
include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))

using .Exact
using .CanonicalIdentity
import SHA

const INPUT_SCHEMA =
    "scientific-cr1-independent-c7-invariant-input@v1-candidate"
const OUTPUT_SCHEMA =
    "scientific-cr1-independent-c7-invariant-output@v1-candidate"
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA =
    "scientific-operational-progress-event@v1-candidate"

function _emit_progress(candidate_id, ordinal, count, state)
    try
        event = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => "category_independent_c7",
            "context" => "JULIA_EVALUATOR",
            "phase" => "CANDIDATE",
            "unit_kind" => "INVARIANT_CANDIDATE",
            "unit_id" => String(candidate_id),
            "unit_ordinal" => ordinal,
            "unit_count" => count,
            "state" => String(state),
            "scientific_authority" => false,
            "execution_authority" => false,
            "resume_authority" => false,
            "standalone_authority" => false,
        )
        write(stderr, PROGRESS_PREFIX)
        write(stderr, CanonicalIdentity.canonical_bytes(event))
        write(stderr, "\n")
        flush(stderr)
    catch
        nothing
    end
end

function _reject(message)
    error("independent C7 invariant evaluator: " * String(message))
end

function _exact_integer(value, label)
    value isa Integer && !(value isa Bool) ||
        _reject(String(label) * " is not an exact integer")
    BigInt(value)
end

function _exact_value(document)
    document isa AbstractDict ||
        _reject("an exact value is not an object")
    fields = Set(String.(keys(document)))
    if fields == Set(["rat"])
        pair = document["rat"]
        pair isa AbstractVector && length(pair) == 2 ||
            _reject("an exact rational has the wrong shape")
        numerator = _exact_integer(pair[1], "rational numerator")
        denominator = _exact_integer(pair[2], "rational denominator")
        denominator > 0 && gcd(abs(numerator), denominator) == 1 ||
            _reject("an exact rational is not reduced")
        return Exact.QQb(numerator) / Exact.QQb(denominator)
    end
    fields == Set(["coeffs", "root_order", "root_index"]) ||
        _reject("an exact algebraic value has the wrong field set")
    coefficients = document["coeffs"]
    coefficients isa AbstractVector ||
        _reject("algebraic coefficients are not an array")
    Exact.qqbar_from_root_index(
        BigInt[
            _exact_integer(value, "algebraic coefficient")
            for value in coefficients
        ],
        String(document["root_order"]),
        _exact_integer(document["root_index"], "algebraic root index"),
    )
end

function _evaluate_candidate(candidate)
    candidate isa AbstractDict &&
        Set(String.(keys(candidate))) == Set([
            "candidate_id",
            "support_values",
            "saturated_kernel_basis",
        ]) || _reject("a candidate has the wrong exact shape")
    candidate_id = candidate["candidate_id"]
    candidate_id isa AbstractString && !isempty(candidate_id) ||
        _reject("a candidate ID is invalid")
    raw_values = candidate["support_values"]
    raw_values isa AbstractVector ||
        _reject("candidate support values are not an array")
    values = [_exact_value(value) for value in raw_values]
    all(!iszero(value) for value in values) ||
        _reject("candidate support contains an exact zero")
    basis = candidate["saturated_kernel_basis"]
    basis isa AbstractVector ||
        _reject("candidate kernel basis is not an array")
    invariants = Any[]
    for raw_row in basis
        raw_row isa AbstractVector && length(raw_row) == length(values) ||
            _reject("candidate kernel row has the wrong ambient dimension")
        row = BigInt[
            _exact_integer(value, "kernel exponent")
            for value in raw_row
        ]
        invariant = Exact.QQb(1)
        for (value, exponent) in zip(values, row)
            iszero(exponent) && continue
            invariant *= value ^ exponent
        end
        push!(invariants, Exact.serialize_qqbar(invariant))
    end
    Dict{String,Any}(
        "candidate_id" => String(candidate_id),
        "invariant_vector" => invariants,
    )
end

function main()
    length(ARGS) == 1 ||
        _reject("usage: scientific_cr1_independent_c7_invariant_driver.jl INPUT")
    raw = read(only(ARGS))
    document = try
        CanonicalIdentity.loads_exact_json(String(copy(raw)))
    catch error
        _reject("input is not exact JSON: " * sprint(showerror, error))
    end
    CanonicalIdentity.canonical_bytes(document) == raw ||
        _reject("input bytes are not canonical exact JSON")
    document isa AbstractDict &&
        Set(String.(keys(document))) == Set(["schema", "candidates"]) &&
        get(document, "schema", nothing) == INPUT_SCHEMA ||
        _reject("input document has the wrong exact profile")
    candidates = document["candidates"]
    candidates isa AbstractVector && !isempty(candidates) ||
        _reject("input candidate list is empty")
    candidate_ids = [
        get(candidate, "candidate_id", nothing)
        for candidate in candidates
    ]
    all(id -> id isa AbstractString, candidate_ids) &&
        candidate_ids == sort(unique(String.(candidate_ids))) ||
        _reject("candidate IDs are duplicated or unordered")
    results = Any[]
    for (ordinal, candidate) in enumerate(candidates)
        candidate_id = String(candidate["candidate_id"])
        _emit_progress(
            candidate_id, ordinal, length(candidates), "STARTED")
        push!(results, _evaluate_candidate(candidate))
        _emit_progress(
            candidate_id, ordinal, length(candidates), "RETURNED")
    end
    output = Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "input_sha256" => bytes2hex(SHA.sha256(raw)),
        "candidate_count" => length(results),
        "results" => results,
        "exact_algebraic_arithmetic" => true,
        "primary_c7_orbit_implementation_imported" => false,
        "category_identity_minted" => false,
        "category_verdict_issued" => false,
        "released_authority" => false,
        "product_authority" => false,
    )
    write(stdout, CanonicalIdentity.canonical_bytes(output))
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
