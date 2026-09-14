#!/usr/bin/env julia

# Independent reconstruction of every A1 q-6j F/R coordinate, monodromy,
# canonical twist and full general verifier/classification checks.
# The formula implementation does not import A1WZW or the primary materializer.
# This is per-presentation qualification, not an origin/manifest/release writer.
# scientific-ref: Bonderson_SU2k_q6j_FR@caltech_thesis_2007
using JSON
using Nemo
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
const QQBAR = QQBarField()

_require(condition, message) =
    condition || throw(ArgumentError(message))

function _integer(value, label)
    _require(
        value isa Integer && !(value isa Bool),
        "$label must be an integer")
    value <= typemax(Int) && value >= typemin(Int) ||
        throw(ArgumentError("$label is outside the addressable integer range"))
    Int(value)
end

function _standard_root(order::Int)
    Zx, x = polynomial_ring(ZZ, "x")
    candidates = roots(QQBAR, cyclotomic(order, x))
    positive_imaginary = [root for root in candidates if imag(root) > 0]
    _require(!isempty(positive_imaginary), "no positive-imaginary cyclotomic root")
    best_real = maximum(real(root) for root in positive_imaginary)
    selected = [
        root for root in positive_imaginary
        if real(root) == best_real
    ]
    _require(length(selected) == 1, "standard cyclotomic root is ambiguous")
    only(selected)
end

function _fusion_outputs(level::Int, left::Int, right::Int)
    top = min(left + right, 2 * level - left - right)
    collect(abs(left - right):2:top)
end

function _expected_values(level::Int)
    _require(level >= 1, "A1 level must be positive")
    _require(
        level <= typemax(Int) ÷ 8 - 2,
        "A1 level makes the exact cyclotomic order unaddressable")
    zeta = _standard_root(8 * (level + 2))
    q = zeta^4
    q_denominator = q - inv(q)
    _require(!iszero(q_denominator), "q-integer denominator vanishes")
    qinteger(n::Int) = begin
        _require(n >= 1, "q-integer index must be positive")
        (q^n - q^(-n)) / q_denominator
    end
    qfactorial_max = 2 * level + 1
    qfactorials = QQBarFieldElem[QQBAR(1)]
    for n in 1:qfactorial_max
        value = qinteger(n)
        if n <= level + 1
            _require(
                isreal(value) && value > 0,
                "triangle q-integer is not positive")
        end
        push!(qfactorials, qfactorials[end] * value)
    end
    qfactorial(n::Int) = begin
        _require(0 <= n <= qfactorial_max, "q-factorial index is outside the formula domain")
        qfactorials[n + 1]
    end
    outputs = Dict{Tuple{Int,Int},Vector{Int}}(
        (a, b) => _fusion_outputs(level, a, b)
        for a in 0:level for b in 0:level)
    allowed(a, b, c) = c in outputs[(a, b)]

    function triangle(a::Int, b::Int, c::Int)
        _require(allowed(a, b, c), "inadmissible triangle in independent replay")
        numerator = qfactorial((a + b - c) ÷ 2) *
            qfactorial((a - b + c) ÷ 2) *
            qfactorial((-a + b + c) ÷ 2)
        denominator = qfactorial((a + b + c) ÷ 2 + 1)
        radicand = numerator / denominator
        _require(
            isreal(radicand) && radicand > 0,
            "independent triangle radicand is not positive")
        sqrt(radicand)
    end

    function six_j(a::Int, b::Int, e::Int, c::Int, d::Int, f::Int)
        alpha = [
            (a + b + e) ÷ 2,
            (a + d + f) ÷ 2,
            (b + c + f) ÷ 2,
            (e + c + d) ÷ 2,
        ]
        beta = [
            (a + b + c + d) ÷ 2,
            (a + e + c + f) ÷ 2,
            (b + e + d + f) ÷ 2,
        ]
        terms = QQBarFieldElem[]
        for index in maximum(alpha):minimum(beta)
            denominator = prod(
                qfactorial(index - bound)
                for bound in alpha;
                init = QQBAR(1)) * prod(
                qfactorial(bound - index)
                for bound in beta;
                init = QQBAR(1))
            _require(
                !iszero(denominator),
                "independent q-6j denominator vanishes")
            term = qfactorial(index + 1) / denominator
            push!(terms, isodd(index) ? -term : term)
        end
        triangle(a, b, e) * triangle(a, d, f) *
            triangle(b, c, f) * triangle(e, c, d) *
            sum(terms; init = QQBAR(0))
    end

    fusion = Dict{NTuple{3,Int},Int}(
        (a, b, c) => 1
        for a in 0:level for b in 0:level for c in outputs[(a, b)])
    f_values = Dict{NTuple{6,Int},QQBarFieldElem}()
    for a in 1:level, b in 1:level, c in 1:level
        for e in outputs[(a, b)], f in outputs[(b, c)]
            shared_targets = intersect(outputs[(e, c)], outputs[(a, f)])
            for d in shared_targets
                phase = isodd((a + b + c + d) ÷ 2) ? -QQBAR(1) : QQBAR(1)
                f_values[(a, b, c, d, e, f)] =
                    phase * sqrt(qinteger(e + 1) * qinteger(f + 1)) *
                    six_j(a, b, e, c, d, f)
            end
        end
    end
    r_values = Dict{NTuple{3,Int},QQBarFieldElem}()
    for a in 1:level, b in 1:level, c in outputs[(a, b)]
        phase = isodd((a + b - c) ÷ 2) ? -QQBAR(1) : QQBAR(1)
        exponent = c * (c + 2) - a * (a + 2) - b * (b + 2)
        r_values[(a, b, c)] = phase * zeta^exponent
    end
    return (
        zeta = zeta,
        qinteger = qinteger,
        fusion = fusion,
        f_values = f_values,
        r_values = r_values,
    )
end

function _write_spec(action, spec)
    path, stream = mktemp()
    try
        JSON.print(stream, spec)
        close(stream)
        action(path)
    finally
        isopen(stream) && close(stream)
        isfile(path) && rm(path)
    end
end

function check_primary(candidate)
    _require(candidate isa Dict && Set(keys(candidate)) == Set([
        "schema", "level", "standard_zeta", "qfactorial_index_max",
        "spec", "coverage", "producer_checks"]),
        "expected one complete A1 primary output")
    _require(candidate["schema"] == "symmetry-a1-s1-primary-output@v1",
        "input is not the exact A1 primary profile")
    level = _integer(candidate["level"], "A1 level")
    _require(level >= 1 && candidate["qfactorial_index_max"] == 2 * level + 1,
        "A1 level or q-factorial domain changed")
    expected = _expected_values(level)
    _require(
        Verify.rebuild_algnum(candidate["standard_zeta"]) == expected.zeta,
        "serialized standard root is not exp(2*pi*i/(8*(level+2)))")
    spec = candidate["spec"]
    _require(
        spec isa Dict &&
        spec["schema"] == "spec@v3" &&
        spec["indexing"] == "scalar@v1" &&
        spec["ring"] == "A1-level-$(level)-fusion-ring" &&
        spec["cat"] == "A1-level-$(level)-positive-q6j-gauge" &&
        spec["labels"] == [string(label) for label in 0:level] &&
        spec["unit"] == "0" &&
        spec["unrecognised"] == Any[] &&
        spec["multiplicity_free"] === true,
        "A1 S1 spec envelope changed")

    result = _write_spec(spec) do path
        labels, unit, fusion_raw, f_raw, r_raw = Verify.load_spec(path)
        fusion_actual = Dict{NTuple{3,Int},Int}(
            Tuple(parse(Int, label) for label in key) => value
            for (key, value) in fusion_raw)
        f_actual = Dict{NTuple{6,Int},QQBarFieldElem}(
            Tuple(parse(Int, label) for label in key) => value
            for (key, value) in f_raw)
        r_actual = Dict{NTuple{3,Int},QQBarFieldElem}(
            Tuple(parse(Int, label) for label in key) => value
            for (key, value) in r_raw)
        _require(
            labels == [string(label) for label in 0:level] && unit == "0",
            "loaded A1 basis changed")
        _require(fusion_actual == expected.fusion, "A1 fusion table differs from the exact rule")
        _require(f_actual == expected.f_values, "A1 F table differs from the independent q-6j formula")
        _require(r_actual == expected.r_values, "A1 R table differs from the independent ribbon formula")

        for ((a, b, c), r_ab) in r_actual
            r_ba = get(r_actual, (b, a, c), nothing)
            _require(r_ba !== nothing, "opposite A1 braiding channel is absent")
            theta_a = expected.zeta^(2 * a * (a + 2))
            theta_b = expected.zeta^(2 * b * (b + 2))
            theta_c = expected.zeta^(2 * c * (c + 2))
            _require(
                r_ab * r_ba == theta_c / (theta_a * theta_b),
                "A1 monodromy disagrees with the declared twist")
        end
        for a in 0:level
            dimension_a = expected.qinteger(a + 1)
            canonical_twist = sum(
                expected.qinteger(c + 1) *
                    (a == 0 ? QQBAR(1) : r_actual[(a, a, c)])
                for c in _fusion_outputs(level, a, a);
                init = QQBAR(0)) / dimension_a
            _require(
                canonical_twist == expected.zeta^(2 * a * (a + 2)),
                "canonical A1 twist reconstructed from R is inconsistent")
        end

        closed = Verify.verify_closed_scalar_object(path)
        pentagon = closed.fusion
        hexagon = closed.braided
        modular = closed.classification
        _require(
            pentagon[1] == :PROVED,
            "general verifier did not prove the A1 pentagon: $(pentagon)")
        _require(
            hexagon !== nothing,
            "general verifier did not execute the A1 braided rung")
        _require(
            hexagon[1] == :PROVED,
            "general verifier did not prove both A1 hexagons: $(hexagon)")
        _require(
            modular !== nothing,
            "general verifier did not execute the A1 classification rung")
        _require(
            modular[1] == :MTC_pseudounitary,
            "general verifier did not recover the expected A1 modular class: $(modular[1])")
        (
            f_count = length(f_actual),
            r_count = length(r_actual),
            modular_class = String(modular[1]),
        )
    end

    coverage = candidate["coverage"]
    _require(
        coverage == Dict{String,Any}(
            "fusion_nonzero_row_count" => length(expected.fusion),
            "required_all_nonunit_F_key_count" => result.f_count,
            "emitted_all_nonunit_F_key_count" => result.f_count,
            "required_all_nonunit_R_key_count" => result.r_count,
            "emitted_all_nonunit_R_key_count" => result.r_count,
        ),
        "A1 S1 coverage statement is not exact")
    _require(
        candidate["producer_checks"] == Dict{String,Any}(
            "exact_level_fusion_rule" => true,
            "complete_allowed_nonunit_F_key_universe" => true,
            "complete_allowed_nonunit_R_key_universe" => true,
            "positive_qfactorials_fix_square_root_gauge" => true,
            "pentagon_or_hexagon_authority_claimed" => false,
        ),
        "primary producer-check boundary changed")
    return (
        level = level,
        f_count = result.f_count,
        r_count = result.r_count,
        modular_class = result.modular_class,
    )
end

function main(arguments)
    length(arguments) == 1 ||
        throw(ArgumentError("usage: a1_formula_check.jl PRIMARY.json"))
    result = check_primary(JSON.parsefile(arguments[1]; dicttype=Dict{String,Any}))
    JSON.print(stdout, Dict{String,Any}(
        "level" => result.level, "F_key_count" => result.f_count,
        "R_key_count" => result.r_count, "modular_class" => result.modular_class,
        "formula_reconstruction_passed" => true, "pentagon_passed" => true,
        "both_hexagons_passed" => true, "fresh_general_verifier_replay_passed" => true))
    println()
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(ARGS)
end
