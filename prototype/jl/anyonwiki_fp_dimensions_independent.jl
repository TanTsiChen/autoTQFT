#!/usr/bin/env julia

"""
Independent exact replay of the AnyonWiki Frobenius--Perron tables.

This file deliberately does not consume the Python parser, Python Perron
roots, or a primary result.  It reparses the pinned Markdown/CSV bytes, proves
the based-ring axioms with the Julia verifier, derives exact QQBar Perron
roots, interprets the closed source TeX grammar independently, and checks
finite decimals by exact open half-ULP intervals.

Passing is process-local validation evidence.  It grants no source,
disposition, reproduction, release, writer, product, census, or novelty
authority.
"""

import JSON
using Nemo

include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify

# scientific-ref: EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3
const PROFILE = "anyonwiki-exact-fp-dimensions-independent@candidate-v1"
const RING_RE = r"^FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+$"
const PHI_PROSE = Set([
    "The Frobenius-Perron dimension of the non-trivial element equals the " *
    "golden ratio \$\$\\phi = \\frac{1+\\sqrt{5}}{2}\$\$ and appears in a lot " *
    "of the formulas. To save space we will keep using the abbreviation " *
    "\$\$\\phi\$\$ in what follows.",
    "Here \$\$\\phi= \\frac{1}{2} \\left(1+\\sqrt{5}\\right) \$\$ stands for " *
    "the golden ratio.",
    "here \$\$\\phi = \\frac{1 + \\sqrt{5}}{2}\$\$ is the golden ratio.",
    "Here \$\\phi = \\frac{1 + \\sqrt{5}}{2}\$ is the golden ratio.",
    "Here \$\\phi = \\frac{1+\\sqrt{5}}{2}\$ is the golden ratio.",
])

struct IndependentFPRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::IndependentFPRejected) = print(io, error.message)

fail(message) = throw(IndependentFPRejected(message))

mutable struct TexParser
    bytes::Vector{UInt8}
    index::Int
    kval::Union{Nothing,Int}
end

function TexParser(text::AbstractString; kval=nothing)
    text = String(text)
    all(byte -> byte < 0x80, codeunits(text)) ||
        fail("independent FP token is not ASCII source TeX")
    normalized = replace(
        replace(replace(text, "\\left" => ""), "\\right" => ""),
        "\\limits" => "")
    isempty(normalized) && fail("independent FP token is empty")
    return TexParser(Vector{UInt8}(codeunits(normalized)), 1, kval)
end

function skip!(parser::TexParser)
    while parser.index <= length(parser.bytes) &&
            parser.bytes[parser.index] in UInt8.([' ', '\t', '\n', '\r'])
        parser.index += 1
    end
end

function starts(parser::TexParser, token::String)
    skip!(parser)
    raw = Vector{UInt8}(codeunits(token))
    last = parser.index + length(raw) - 1
    return last <= length(parser.bytes) &&
        parser.bytes[parser.index:last] == raw
end

function take!(parser::TexParser, token::String)
    starts(parser, token) || fail(
        "independent FP token escaped the expected grammar")
    parser.index += ncodeunits(token)
end

function peek(parser::TexParser)
    skip!(parser)
    return parser.index <= length(parser.bytes) ?
        Char(parser.bytes[parser.index]) : '\0'
end

function atom_starts(parser::TexParser)
    character = peek(parser)
    return isdigit(character) || character in ('(', '{', 'x', 'k', '\\')
end

function integer!(parser::TexParser)
    skip!(parser)
    start = parser.index
    while parser.index <= length(parser.bytes) &&
            isdigit(Char(parser.bytes[parser.index]))
        parser.index += 1
    end
    start < parser.index || fail("independent FP token expected an integer")
    return parse(BigInt, String(parser.bytes[start:parser.index - 1]))
end

function command!(parser::TexParser)
    take!(parser, "\\")
    start = parser.index
    while parser.index <= length(parser.bytes) &&
            isletter(Char(parser.bytes[parser.index]))
        parser.index += 1
    end
    start < parser.index || fail("independent FP token has an empty command")
    return String(parser.bytes[start:parser.index - 1])
end

function group!(parser::TexParser, opening::String, closing::String)
    take!(parser, opening)
    value = expression!(parser, Set([closing]))
    take!(parser, closing)
    return value
end

function capture_balanced!(parser::TexParser, opening::Char, closing::Char)
    skip!(parser)
    peek(parser) == opening || fail("independent sin argument lacks a group")
    start = parser.index + 1
    depth = 0
    while parser.index <= length(parser.bytes)
        character = Char(parser.bytes[parser.index])
        if character == opening
            depth += 1
        elseif character == closing
            depth -= 1
            if depth == 0
                stop = parser.index - 1
                parser.index += 1
                return String(parser.bytes[start:stop])
            end
        end
        parser.index += 1
    end
    fail("independent sin argument has an unterminated group")
end

function compact(text::AbstractString)
    return replace(text, r"\s+" => "")
end

function integer_linear_k(text::AbstractString, kval)
    token = compact(text)
    if occursin("k", token)
        kval === nothing && fail("independent angle uses k outside a sum")
        match_result = match(r"^\(([0-9]+)k([+-][0-9]+)\)$", token)
        match_result === nothing && fail(
            "independent angle has an unregistered k coefficient")
        return parse(BigInt, match_result.captures[1]) * kval +
            parse(BigInt, match_result.captures[2])
    end
    isempty(token) && return BigInt(1)
    occursin(r"^[0-9]+$", token) || fail(
        "independent angle coefficient is not integral")
    return parse(BigInt, token)
end

function angle_ratio(text::AbstractString, kval)
    token = compact(text)
    if startswith(token, "\\frac{")
        parser = TexParser(token; kval=kval)
        take!(parser, "\\frac")
        numerator = capture_balanced!(parser, '{', '}')
        denominator = capture_balanced!(parser, '{', '}')
        skip!(parser)
        parser.index > length(parser.bytes) || fail(
            "independent angle fraction has a suffix")
        endswith(numerator, "\\pi") || fail(
            "independent angle numerator lacks pi")
        coefficient = integer_linear_k(
            numerator[1:end - ncodeunits("\\pi")], kval)
        occursin(r"^[0-9]+$", denominator) || fail(
            "independent angle denominator is not positive integral")
        divisor = parse(BigInt, denominator)
        divisor > 0 || fail("independent angle denominator is zero")
        return coefficient // divisor
    end
    pieces = split(token, "\\pi/"; limit=2)
    length(pieces) == 2 || fail(
        "independent sin argument is not a rational multiple of pi")
    coefficient = integer_linear_k(pieces[1], kval)
    occursin(r"^[0-9]+$", pieces[2]) || fail(
        "independent angle denominator is not positive integral")
    divisor = parse(BigInt, pieces[2])
    divisor > 0 || fail("independent angle denominator is zero")
    return coefficient // divisor
end

function sin_argument!(parser::TexParser)
    skip!(parser)
    if peek(parser) == '('
        return capture_balanced!(parser, '(', ')')
    elseif peek(parser) == '{'
        return capture_balanced!(parser, '{', '}')
    elseif starts(parser, "\\frac")
        start = parser.index
        take!(parser, "\\frac")
        capture_balanced!(parser, '{', '}')
        capture_balanced!(parser, '{', '}')
        return String(parser.bytes[start:parser.index - 1])
    end
    fail("independent sin command lacks one registered argument")
end

function root_polynomial(text::AbstractString)
    token = compact(text)
    occursin(r"^[0-9x+\-\^]+$", token) || fail(
        "independent Root polynomial escaped its grammar")
    Zx, x = polynomial_ring(Nemo.ZZ, "x")
    polynomial = zero(Zx)
    for matched in eachmatch(r"[+\-]?[^+\-]+", token)
        term = matched.match
        sign = startswith(term, "-") ? -BigInt(1) : BigInt(1)
        body = startswith(term, "+") || startswith(term, "-") ? term[2:end] : term
        if occursin("x", body)
            match_result = match(r"^([0-9]*)x(?:\^([0-9]+))?$", body)
            match_result === nothing && fail(
                "independent Root polynomial term is malformed")
            coefficient = isempty(match_result.captures[1]) ?
                BigInt(1) : parse(BigInt, match_result.captures[1])
            exponent = match_result.captures[2] === nothing ?
                1 : parse(Int, match_result.captures[2])
            polynomial += sign * coefficient * x^exponent
        else
            occursin(r"^[0-9]+$", body) || fail(
                "independent Root constant is malformed")
            polynomial += sign * parse(BigInt, body)
        end
    end
    degree(polynomial) >= 1 || fail(
        "independent Root polynomial is constant")
    leading_coefficient(polynomial) > 0 || fail(
        "independent Root polynomial is not positive-leading")
    return polynomial
end

function source_root!(parser::TexParser)
    take!(parser, "[")
    start = parser.index
    while parser.index <= length(parser.bytes) &&
            Char(parser.bytes[parser.index]) != ','
        parser.index += 1
    end
    parser.index <= length(parser.bytes) || fail(
        "independent Root lacks an index separator")
    polynomial = root_polynomial(String(parser.bytes[start:parser.index - 1]))
    parser.index += 1
    index = integer!(parser)
    take!(parser, "]")
    reals = sort([
        value for value in roots(Verify.QQBAR, polynomial) if isreal(value)])
    length(reals) == degree(polynomial) || fail(
        "independent Root escaped the all-real source profile")
    1 <= index <= length(reals) || fail(
        "independent Root index is out of range")
    return reals[Int(index)]
end

function finite_sum!(parser::TexParser)
    take!(parser, "_")
    take!(parser, "{")
    take!(parser, "k")
    take!(parser, "=")
    lower = integer!(parser)
    take!(parser, "}")
    take!(parser, "^")
    upper = starts(parser, "{") ? group!(parser, "{", "}") : QQBar(integer!(parser))
    is_rational(upper) || fail("independent sum upper bound is not integral")
    upper_rational = QQBar(upper)
    denominator(upper_rational) == 1 || fail(
        "independent sum upper bound is not integral")
    upper_integer = BigInt(numerator(upper_rational))
    0 <= lower <= upper_integer || fail("independent sum bounds are invalid")
    start = parser.index
    old = parser.kval
    parser.kval = Int(lower)
    first = power!(parser)
    stop = parser.index - 1
    parser.kval = old
    summand = String(parser.bytes[start:stop])
    value = first
    for kval in Int(lower + 1):Int(upper_integer)
        replay = TexParser(summand; kval=kval)
        value += parse_tex!(replay)
    end
    return value
end

function atom!(parser::TexParser)
    character = peek(parser)
    if isdigit(character)
        return QQBar(integer!(parser))
    elseif character == '('
        return group!(parser, "(", ")")
    elseif character == '{'
        return group!(parser, "{", "}")
    elseif character == 'k'
        parser.kval === nothing && fail("independent k appears outside a sum")
        take!(parser, "k")
        return QQBar(parser.kval)
    elseif character != '\\'
        fail("independent FP atom escaped the registered grammar")
    end
    name = command!(parser)
    if name == "frac"
        numerator_value = group!(parser, "{", "}")
        denominator_value = group!(parser, "{", "}")
        iszero(denominator_value) && fail("independent FP fraction divides by zero")
        return numerator_value / denominator_value
    elseif name == "sqrt"
        degree_value = BigInt(2)
        if starts(parser, "[")
            degree_qqbar = group!(parser, "[", "]")
            is_rational(degree_qqbar) || fail(
                "independent radical degree is not integral")
            degree_value = BigInt(numerator(degree_qqbar))
            denominator(degree_qqbar) == 1 || fail(
                "independent radical degree is not integral")
        end
        degree_value >= 2 || fail("independent radical degree is too small")
        radicand = group!(parser, "{", "}")
        radicand > 0 || fail("independent radical radicand is not positive")
        return root(radicand, Int(degree_value))
    elseif name == "phi"
        return (QQBar(1) + root(QQBar(5), 2)) / 2
    elseif name == "sin"
        return sinpi(QQBar(angle_ratio(sin_argument!(parser), parser.kval)))
    elseif name == "text"
        take!(parser, "{")
        take!(parser, "Root")
        take!(parser, "}")
        return source_root!(parser)
    elseif name == "sum"
        return finite_sum!(parser)
    elseif name == "pi"
        fail("independent pi is only permitted inside a registered sin argument")
    end
    fail("independent FP token uses an unregistered command: " * name)
end

function power!(parser::TexParser)
    base = atom!(parser)
    starts(parser, "^") || return base
    take!(parser, "^")
    exponent = starts(parser, "{") ?
        group!(parser, "{", "}") : atom!(parser)
    is_rational(exponent) || fail("independent FP exponent is not rational")
    exponent_rational = QQBar(exponent)
    numerator_value = BigInt(numerator(exponent_rational))
    denominator_value = BigInt(denominator(exponent_rational))
    if denominator_value == 1
        return base^Int(numerator_value)
    end
    base > 0 || fail("independent fractional power has a nonpositive base")
    return root(base, Int(denominator_value))^Int(numerator_value)
end

function product!(parser::TexParser, stops::Set{String})
    value = power!(parser)
    while true
        skip!(parser)
        parser.index > length(parser.bytes) && return value
        any(starts(parser, stop) for stop in stops) && return value
        if starts(parser, "/")
            take!(parser, "/")
            denominator_value = power!(parser)
            iszero(denominator_value) && fail("independent FP division by zero")
            value /= denominator_value
        elseif starts(parser, "*")
            take!(parser, "*")
            value *= power!(parser)
        elseif atom_starts(parser)
            value *= power!(parser)
        else
            return value
        end
    end
end

function expression!(parser::TexParser, stops::Set{String})
    sign = QQBar(1)
    if starts(parser, "+")
        take!(parser, "+")
    elseif starts(parser, "-")
        take!(parser, "-")
        sign = -sign
    end
    local_stops = union(stops, Set(["+", "-"]))
    value = sign * product!(parser, local_stops)
    while true
        skip!(parser)
        parser.index > length(parser.bytes) && return value
        any(starts(parser, stop) for stop in stops) && return value
        if starts(parser, "+")
            take!(parser, "+")
            value += product!(parser, local_stops)
        elseif starts(parser, "-")
            take!(parser, "-")
            value -= product!(parser, local_stops)
        else
            return value
        end
    end
end

function parse_tex!(parser::TexParser)
    value = expression!(parser, Set{String}())
    skip!(parser)
    parser.index > length(parser.bytes) || fail(
        "independent FP token has an unconsumed suffix")
    return value
end

parse_tex(text::AbstractString) = parse_tex!(TexParser(text))

function unwrap_math(cell::AbstractString)
    value = strip(cell)
    if startswith(value, "\$\$") && endswith(value, "\$\$")
        return strip(value[3:end - 2])
    elseif startswith(value, "\$") && endswith(value, "\$")
        return strip(value[2:end - 1])
    end
    fail("independent FP table cell lacks a math wrapper")
end

function fp_section(page::String, rank::Int)
    matched = match(
        r"(?ms)^# Frobenius-Perron Dimensions\s*\n(.*?)(?=^# Characters\s*$)",
        page)
    matched === nothing && fail("independent page lacks one FP section")
    rows = Vector{NTuple{3,String}}()
    prose = String[]
    for line in split(matched.captures[1], '\n')
        isempty(strip(line)) && continue
        if !startswith(strip(line), "|")
            push!(prose, strip(line))
            continue
        end
        cells = strip.(split(strip(strip(line), '|'), '|'))
        cells == ["Particle", "Numeric", "Symbolic"] && continue
        cells == [":------", ":------", ":------"] && continue
        length(cells) == 3 || fail("independent FP row is not three-cell")
        push!(rows, Tuple(unwrap_math.(cells)))
    end
    length(rows) == rank + 1 || fail(
        "independent FP table does not contain rank plus total rows")
    for index in 1:rank
        rows[index][1] == "\\mathbf{$index}" || fail(
            "independent FP object rows changed canonical order")
    end
    rows[end][1] == "\\mathcal{D}_{FP}^2" || fail(
        "independent FP total row is absent")
    prose_text = join(prose, " ")
    if !isempty(prose_text)
        prose_text in PHI_PROSE || fail(
            "independent FP prose escaped the registered branch")
        equations = collect(eachmatch(r"\\phi\s*=\s*([^\$]+)", prose_text))
        length(equations) == 1 || fail(
            "independent phi prose lacks one equation")
        parse_tex(strip(equations[1].captures[1])) ==
            (QQBar(1) + root(QQBar(5), 2)) / 2 || fail(
                "independent phi abbreviation is not exact")
    end
    return rows, !isempty(prose_text)
end

function parse_decimal(token::AbstractString)
    token = String(token)
    occursin(r"^(?:0|[1-9][0-9]*)\.[0-9]*$", token) || fail(
        "independent FP decimal escaped its grammar")
    pieces = split(token, '.'; keepempty=true)
    places = ncodeunits(pieces[2])
    coefficient = parse(BigInt, pieces[1] * pieces[2])
    denominator_value = BigInt(10)^places
    return QQBar(coefficient) / denominator_value,
        QQBar(1) / denominator_value, places
end

function nearest_decimal(exact, token::AbstractString)
    value, unit, places = parse_decimal(token)
    value - unit / 2 < exact < value + unit / 2 || fail(
        "independent FP decimal is not uniquely nearest")
    return places
end

function real_root_identity(value)
    ring, _ = polynomial_ring(ZZ, "_fp_compare")
    polynomial = minpoly(ring, value)
    leading_coefficient(polynomial) > 0 ||
        (polynomial = -polynomial)
    reals = sort([
        root_value for root_value in roots(Verify.QQBAR, polynomial)
        if isreal(root_value)])
    matches = findall(root_value -> root_value == value, reals)
    length(matches) == 1 || fail(
        "independent algebraic value lacks one isolated real root")
    return Dict(
        "minimal_polynomial_coefficients" => [
            Int(coeff(polynomial, index))
            for index in degree(polynomial):-1:0],
        "root_index" => matches[1],
        "root_order" => "ascending_real_roots_exact@v1",
    )
end

function parse_multtab(raw::String, ring::String)
    occursin(RING_RE, ring) || fail("independent ring key is malformed")
    rank = parse(Int, split(ring, '_')[2])
    labels = string.(1:rank)
    tensor = Dict{Tuple{String,String,String},BigInt}()
    for line in split(raw, '\n')
        isempty(strip(line)) && continue
        tokens = strip.(split(line, ','))
        length(tokens) == 4 && all(token -> occursin(r"^[0-9]+$", token), tokens) ||
            fail("independent multtab row is malformed")
        a, b, c, value = parse.(BigInt, tokens)
        1 <= a <= rank && 1 <= b <= rank && 1 <= c <= rank && value >= 1 ||
            fail("independent multtab coordinate is outside the ring")
        key = (string(a), string(b), string(c))
        haskey(tensor, key) && fail("independent multtab repeats a coordinate")
        tensor[key] = value
    end
    isempty(tensor) && fail("independent multtab is empty")
    return labels, "1", tensor
end

function parse_page_fusion(page::String, ring::String)
    rank = parse(Int, split(ring, '_')[2])
    section_match = match(
        r"(?ms)^# Fusion Rules\s*\n(.*?)(?=^# Frobenius-Perron Dimensions\s*$)",
        page)
    section_match === nothing && fail(
        "independent page lacks one fusion-rules section")
    section = section_match.captures[1]
    opening = "\\begin{array}{|" * repeat("l", rank) * "|}\n\\hline\n"
    closing = "\\hline\n\\end{array}"
    starts_found = findall(opening, section)
    length(starts_found) == 1 || fail(
        "independent page fusion table is not uniquely rank-shaped")
    body_start = last(starts_found[1]) + 1
    close_range = findnext(closing, section, body_start)
    close_range === nothing && fail(
        "independent page fusion table lacks its exact terminator")
    findnext(opening, section, body_start) === nothing || fail(
        "independent page repeats a rank-shaped fusion table")
    body = section[body_start:first(close_range) - 1]
    rows = [strip(row) for row in split(body, "\\\\\n") if !isempty(strip(row))]
    length(rows) == rank || fail(
        "independent page fusion table has the wrong row count")
    tensor = Dict{Tuple{String,String,String},BigInt}()
    object_pattern = r"\\mathbf\{([0-9]+)\}"
    for (a, row) in enumerate(rows)
        cells = strip.(split(row, '&'))
        length(cells) == rank || fail(
            "independent page fusion table has the wrong column count")
        for (b, cell) in enumerate(cells)
            token = compact(cell)
            objects = [matched.captures[1] for matched in eachmatch(
                object_pattern, token)]
            isempty(objects) && fail(
                "independent page fusion cell has no objects")
            join(["\\mathbf{" * label * "}" for label in objects], "+") ==
                token || fail(
                    "independent page fusion cell escaped the object-sum grammar")
            for object in objects
                c = parse(Int, object)
                1 <= c <= rank || fail(
                    "independent page fusion object is outside the basis")
                key = (string(a), string(b), string(c))
                tensor[key] = get(tensor, key, BigInt(0)) + 1
            end
        end
    end
    return tensor
end

function listed_rings(root::String)
    list_path = joinpath(root, "pages", "Lists", "losmffr.md")
    isfile(list_path) || fail("independent AnyonWiki membership list is absent")
    raw = read(list_path, String)
    rings = [String(matched.captures[1]) for matched in eachmatch(
        r"\{%\s*link\s+pages/FRPages/(FR_[0-9]+_[0-9]+_[0-9]+_[0-9]+)\.md\s*%\}", raw)]
    isempty(rings) && fail("independent AnyonWiki membership is empty")
    length(Set(rings)) == length(rings) || fail(
        "independent AnyonWiki membership repeats a ring")
    sort!(rings)
    pages = sort([replace(name, ".md" => "") for name in
        readdir(joinpath(root, "pages", "FRPages"))])
    pages == rings || fail("independent page tree differs from membership")
    return rings
end

function validate_record(root::String, ring::String)
    rank = parse(Int, split(ring, '_')[2])
    page = read(joinpath(root, "pages", "FRPages", ring * ".md"), String)
    base = joinpath(root, "data", "FusionRings", ring)
    labels, unit, tensor = parse_multtab(
        read(joinpath(base, "multtab.csv"), String), ring)
    parse_page_fusion(page, ring) == tensor || fail(
        "independent page fusion table differs from multtab.csv")
    Verify.verify_based_ring(labels, unit, tensor)[1] == :PROVED || fail(
        "independent FP input is not a proved based ring")
    dimensions = Verify.perron_dims(labels, unit, tensor)
    dimensions === nothing && fail("independent FP roots were unresolved")
    rows, phi_prose = fp_section(page, rank)
    qdim_raw = read(joinpath(base, "qdims.csv"), String)
    qdim_raw == strip(qdim_raw) && !occursin('\n', qdim_raw) &&
        !occursin('\r', qdim_raw) || fail(
            "independent qdims.csv is not one canonical row")
    qdims = strip.(split(qdim_raw, ','))
    length(qdims) == rank + 1 || fail(
        "independent qdims.csv does not contain rank plus total")
    residuals = Vector{Dict{String,Any}}()
    page_places = Dict{Int,Int}()
    csv_places = Dict{Int,Int}()
    symbolic_equal = 0
    for index in 1:rank
        source_value = parse_tex(rows[index][3])
        if source_value == dimensions[labels[index]]
            symbolic_equal += 1
        else
            push!(residuals, Dict(
                "kind" => "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE",
                "object_label" => labels[index],
                "source_token" => rows[index][3],
                "source_exact_identity" => real_root_identity(source_value),
                "derived_exact_identity" => real_root_identity(
                    dimensions[labels[index]]),
            ))
        end
        places = nearest_decimal(dimensions[labels[index]], rows[index][2])
        page_places[places] = get(page_places, places, 0) + 1
        places = nearest_decimal(dimensions[labels[index]], qdims[index])
        csv_places[places] = get(csv_places, places, 0) + 1
    end
    total = sum(dimensions[label]^2 for label in labels)
    total_equal = parse_tex(rows[end][3]) == total
    total_equal || push!(residuals, Dict(
        "kind" => "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE",
        "source_token" => rows[end][3],
        "source_exact_identity" => real_root_identity(
            parse_tex(rows[end][3])),
        "derived_exact_identity" => real_root_identity(total),
    ))
    places = nearest_decimal(total, rows[end][2])
    page_places[places] = get(page_places, places, 0) + 1
    places = nearest_decimal(total, qdims[end])
    csv_places[places] = get(csv_places, places, 0) + 1
    return Dict(
        "ring" => ring,
        "rank" => rank,
        "source_record_id" => "anyonwiki:based-ring:" * ring,
        "source_locator" => "pages/Lists/losmffr.md#" * ring,
        "object_count" => rank,
        "exact_symbolic_equality_count" => symbolic_equal + Int(total_equal),
        "golden_ratio_definition_proved" => phi_prose,
        "page_decimal_unique_nearest_count" => rank + 1,
        "csv_decimal_unique_nearest_count" => rank + 1,
        "page_decimal_places" => Dict(
            string(key) => value for (key, value) in page_places),
        "csv_decimal_places" => Dict(
            string(key) => value for (key, value) in csv_places),
        "scientific_residuals" => residuals,
    )
end

function resolve_root(configured::String)
    for candidate in (configured, joinpath(configured, "anyonwiki.github.io"))
        isdir(joinpath(candidate, "pages", "FRPages")) && return realpath(candidate)
    end
    fail("independent AnyonWiki root cannot be resolved")
end

function main()
    isempty(ARGS) && fail(
        "usage: anyonwiki_fp_dimensions_independent.jl ROOT [RECORD ...]")
    root = resolve_root(ARGS[1])
    records = listed_rings(root)
    selected = length(ARGS) > 1
    if selected
        requested = ARGS[2:end]
        length(unique(requested)) == length(requested) &&
            all(ring -> ring in records, requested) || fail(
                "selected records must be distinct listed rings")
        records = sort(requested)
    end
    function report(completed, ring="none")
        selected || return
        try
            println(stderr, "fp_independent completed=", completed,
                "/", length(records), " next=", ring)
            flush(stderr)
        catch error
            error isa Base.IOError || error isa EOFError || rethrow()
        end
    end
    counts = Dict(
        "records" => 0, "objects" => 0, "symbolic" => 0,
        "page_decimals" => 0, "csv_decimals" => 0,
        "phi_definitions" => 0)
    page_places = Dict{Int,Int}()
    csv_places = Dict{Int,Int}()
    residuals = Vector{Dict{String,Any}}()
    record_results = Vector{Dict{String,Any}}()
    for ring in records
        report(counts["records"], ring)
        result = validate_record(root, ring)
        counts["records"] += 1
        counts["objects"] += result["object_count"]
        counts["symbolic"] += result["exact_symbolic_equality_count"]
        counts["page_decimals"] += result[
            "page_decimal_unique_nearest_count"]
        counts["csv_decimals"] += result[
            "csv_decimal_unique_nearest_count"]
        counts["phi_definitions"] += Int(result[
            "golden_ratio_definition_proved"])
        for (places, count) in result["page_decimal_places"]
            place = parse(Int, places)
            page_places[place] = get(page_places, place, 0) + count
        end
        for (places, count) in result["csv_decimal_places"]
            place = parse(Int, places)
            csv_places[place] = get(csv_places, place, 0) + count
        end
        for residual in result["scientific_residuals"]
            push!(residuals, Dict("ring" => ring, residual...))
        end
        push!(record_results, result)
    end
    kinds = Dict{String,Int}()
    for residual in residuals
        kind = residual["kind"]
        kinds[kind] = get(kinds, kind, 0) + 1
    end
    output = Dict(
        "profile" => PROFILE,
        "pinned_snapshot_record_count" => counts["records"],
        "pinned_snapshot_object_count" => counts["objects"],
        "exact_symbolic_equality_count" => counts["symbolic"],
        "golden_ratio_definition_count" => counts["phi_definitions"],
        "page_decimal_unique_nearest_count" => counts["page_decimals"],
        "csv_decimal_unique_nearest_count" => counts["csv_decimals"],
        "page_decimal_places" => Dict(string(k) => v for (k, v) in page_places),
        "csv_decimal_places" => Dict(string(k) => v for (k, v) in csv_places),
        "scientific_residual_candidate_count" => length(residuals),
        "scientific_residual_candidate_kinds" => kinds,
        "scientific_residual_candidates" => residuals,
        "record_results" => record_results,
        "all_selected_records_processed" => true,
        "pinned_counts_are_capability_limits" => false,
        "decimal_values_are_exact_claims" => false,
        "source_correctness_authority_granted" => false,
        "record_disposition_granted" => false,
        "external_error_claimed" => false,
        "external_reproduction_authority_granted" => false,
        "release_authority_granted" => false,
        "writer_authority_granted" => false,
        "product_authority_granted" => false,
    )
    if selected
        output["selected_records"] = records
    end
    report(counts["records"])
    println(JSON.json(output))
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main()
