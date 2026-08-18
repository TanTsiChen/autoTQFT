#!/usr/bin/env julia

"""
Independent closed exact-expression kernel for AnyonWiki ``S+h`` tokens.

The implementation does not import the Python grammar, AST, algebraic values,
or primary receipt.  It uses Nemo ``QQBar`` exact arithmetic and emits a
transport result that the Python adapter content-addresses.  It grants no
source truth, datum validity, reproduction, mapping, error, disposition,
release, writer, product, or union authority.
"""

module AnyonWikiSL2ExactIndependent

import JSON
using Nemo

const ZZx, X = polynomial_ring(ZZ, "_anyonwiki_source_root_x")
const PROOF_SCHEMA = "anyonwiki-exact-nonnegative-branch-proof@v1-candidate"

struct IndependentRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::IndependentRejected) = print(io, error.message)

struct IndependentTypedUnresolved <: Exception
    code::String
    detail::String
end
Base.showerror(io::IO, error::IndependentTypedUnresolved) =
    print(io, error.code, ": ", error.detail)

struct IndependentOperationalUnavailable <: Exception
    message::String
end
Base.showerror(io::IO, error::IndependentOperationalUnavailable) =
    print(io, error.message)

reject(message) = throw(IndependentRejected(message))
unresolved(code, detail) = throw(IndependentTypedUnresolved(code, detail))
operational(message) = throw(IndependentOperationalUnavailable(message))

function machine_index(value::BigInt, label::String)
    try
        return Int(value)
    catch error
        error isa InexactError || rethrow()
        operational(label * " exceeds this exact runtime's addressable index")
    end
end

struct FormalPi
    coefficient::QQBarFieldElem
end
struct FormalE end

struct Node
    value::Any
    instructions::Vector{Any}
    proofs::Vector{Any}
end

function canonical_roots(polynomial)
    values = collect(roots(QQBar, polynomial))
    length(values) == degree(polynomial) || reject(
        "independent exact root enumeration is incomplete")
    sort!(values; lt=(left, right) ->
        real(left) < real(right) ||
        (real(left) == real(right) && imag(left) < imag(right)))
    return values
end

function primitive_positive(polynomial)
    content_value = content(polynomial)
    iszero(content_value) && reject("independent polynomial is zero")
    polynomial = divexact(polynomial, content_value)
    leading_coefficient(polynomial) < 0 && (polynomial = -polynomial)
    return polynomial
end

function serialize_exact(value::QQBarFieldElem)
    if is_rational(value)
        return Dict(
            "rat" => [BigInt(numerator(value)), BigInt(denominator(value))])
    end
    polynomial = primitive_positive(minpoly(ZZx, value))
    values = canonical_roots(polynomial)
    matches = findall(root_value -> root_value == value, values)
    length(matches) == 1 || reject(
        "independent exact value lacks one canonical root identity")
    return Dict(
        "coeffs" => [
            BigInt(coeff(polynomial, index)) for index in 0:degree(polynomial)],
        "root_order" => "real_imag_lex_exact@v1",
        "root_index" => matches[1],
    )
end

function deserialize_exact(document)
    document isa AbstractDict || reject(
        "independent exact value is not an object")
    keys_set = Set(keys(document))
    if keys_set == Set(["rat"])
        row = document["rat"]
        row isa Vector && length(row) == 2 || reject(
            "independent rational exact value is malformed")
        denominator_value = BigInt(row[2])
        denominator_value > 0 || reject(
            "independent rational exact denominator is not positive")
        return QQBar(BigInt(row[1])) / denominator_value
    end
    keys_set == Set(["coeffs", "root_order", "root_index"]) || reject(
        "independent algebraic exact value has the wrong field set")
    document["root_order"] == "real_imag_lex_exact@v1" || reject(
        "independent algebraic exact value changed root order")
    coefficients = document["coeffs"]
    coefficients isa Vector && length(coefficients) >= 3 || reject(
        "independent algebraic polynomial is malformed")
    polynomial = sum(
        ZZ(BigInt(value)) * X^(index - 1)
        for (index, value) in enumerate(coefficients))
    polynomial == primitive_positive(polynomial) || reject(
        "independent algebraic polynomial is not primitive positive")
    is_irreducible(polynomial) || reject(
        "independent algebraic polynomial is not irreducible")
    values = canonical_roots(polynomial)
    index = Int(document["root_index"])
    1 <= index <= length(values) || reject(
        "independent algebraic root index is out of range")
    return values[index]
end

function proof_document(operation, operand, result)
    isreal(operand) && operand >= 0 || unresolved(
        "AMBIGUOUS_EXACT_BRANCH",
        operation * " operand is not exactly proved nonnegative")
    return Dict(
        "schema" => PROOF_SCHEMA,
        "operation" => operation,
        "operand_exact_value" => serialize_exact(operand),
        "result_exact_value" => serialize_exact(result),
        "proof_route" => (
            is_rational(operand) ? "EXACT_NONNEGATIVE_RATIONAL" :
            "EXACT_ALGEBRAIC_ORDER_CERTIFICATE"),
        "operand_real_and_nonnegative_proved" => true,
        "source_truth_authority" => false,
        "source_datum_validity_authority" => false,
    )
end

mutable struct Parser
    bytes::Vector{UInt8}
    index::Int
    aliases::Dict{String,Any}
end

function Parser(text::String, aliases::Dict{String,Any})
    isempty(text) && reject("independent source expression token is empty")
    all(value -> value < 0x80, codeunits(text)) || reject(
        "independent source expression is not ASCII")
    normalized = replace(replace(text, "\\left" => ""), "\\right" => "")
    return Parser(Vector{UInt8}(codeunits(normalized)), 1, aliases)
end

function skip!(parser::Parser)
    while parser.index <= length(parser.bytes) &&
            parser.bytes[parser.index] in UInt8.([' ', '\t', '\n', '\r'])
        parser.index += 1
    end
end

function starts(parser::Parser, token::String)
    skip!(parser)
    raw = Vector{UInt8}(codeunits(token))
    last = parser.index + length(raw) - 1
    return last <= length(parser.bytes) && parser.bytes[parser.index:last] == raw
end

function take!(parser::Parser, token::String)
    starts(parser, token) || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN",
        "source expression escaped the independent closed grammar")
    parser.index += ncodeunits(token)
end

function peek(parser::Parser)
    skip!(parser)
    return parser.index <= length(parser.bytes) ?
        Char(parser.bytes[parser.index]) : '\0'
end

function atom_starts(parser::Parser)
    character = peek(parser)
    return isdigit(character) || character in ('(', '{', '\\', 'i', 'e', 'D', 'd')
end

function natural!(parser::Parser)
    skip!(parser)
    start = parser.index
    while parser.index <= length(parser.bytes) &&
            isdigit(Char(parser.bytes[parser.index]))
        parser.index += 1
    end
    start < parser.index || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN", "source expression expected a natural number")
    return parse(BigInt, String(parser.bytes[start:parser.index - 1]))
end

function command!(parser::Parser)
    take!(parser, "\\")
    start = parser.index
    while parser.index <= length(parser.bytes) &&
            isletter(Char(parser.bytes[parser.index]))
        parser.index += 1
    end
    start < parser.index || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN", "source TeX command is empty")
    return String(parser.bytes[start:parser.index - 1])
end

function group!(parser::Parser, opening::String, closing::String)
    take!(parser, opening)
    value = expression!(parser, Set([closing]))
    take!(parser, closing)
    return value
end

function add_values(left, right)
    left isa QQBarFieldElem && right isa QQBarFieldElem && return left + right
    left isa FormalPi && right isa FormalPi && return FormalPi(
        left.coefficient + right.coefficient)
    unresolved("UNSUPPORTED_SOURCE_TOKEN",
        "source formal pi escaped an exact registered construct")
end

function multiply_values(left, right)
    left isa QQBarFieldElem && right isa QQBarFieldElem && return left * right
    left isa FormalPi && right isa QQBarFieldElem && return FormalPi(
        left.coefficient * right)
    left isa QQBarFieldElem && right isa FormalPi && return FormalPi(
        left * right.coefficient)
    unresolved("UNSUPPORTED_SOURCE_TOKEN",
        "source formal constant product escaped a registered construct")
end

function divide_values(left, right)
    right isa QQBarFieldElem && iszero(right) && unresolved(
        "AMBIGUOUS_EXACT_BRANCH", "source expression divides by exact zero")
    left isa QQBarFieldElem && right isa QQBarFieldElem && return left / right
    left isa FormalPi && right isa QQBarFieldElem && return FormalPi(
        left.coefficient / right)
    unresolved("UNSUPPORTED_SOURCE_TOKEN",
        "source formal constant division escaped a registered construct")
end

function negate_value(value)
    value isa QQBarFieldElem && return -value
    value isa FormalPi && return FormalPi(-value.coefficient)
    unresolved("UNSUPPORTED_SOURCE_TOKEN",
        "source formal constant cannot be negated here")
end

function merge_proofs(nodes::Node...)
    result = Any[]
    for node in nodes, proof in node.proofs
        push!(result, proof)
    end
    return result
end

function parse_polynomial(text::String)
    token = replace(text, r"\s+" => "")
    occursin("^{}", token) && unresolved(
        "UNSUPPORTED_SOURCE_TOKEN",
        "source Root polynomial exponent is not natural")
    token = replace(token, r"\^\{([0-9]+)\}" => s"^\1")
    occursin(r"^[0-9x+\-\^]+$", token) || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN",
        "source Root polynomial escaped its integer grammar")
    polynomial = zero(ZZx)
    matched_terms = collect(eachmatch(r"[+\-]?[^+\-]+", token))
    isempty(matched_terms) && unresolved(
        "UNSUPPORTED_SOURCE_TOKEN", "source Root polynomial is empty")
    for matched in matched_terms
        term = matched.match
        sign = startswith(term, "-") ? -ZZ(1) : ZZ(1)
        body = startswith(term, "+") || startswith(term, "-") ? term[2:end] : term
        if occursin("x", body)
            parsed = match(r"^([0-9]*)x(?:\^([0-9]+))?$", body)
            parsed === nothing && unresolved(
                "UNSUPPORTED_SOURCE_TOKEN", "source Root term is malformed")
            coefficient_value = isempty(parsed.captures[1]) ?
                ZZ(1) : ZZ(parse(BigInt, parsed.captures[1]))
            exponent = parsed.captures[2] === nothing ? 1 : machine_index(
                parse(BigInt, parsed.captures[2]),
                "source Root polynomial exponent")
            polynomial += sign * coefficient_value * X^exponent
        else
            occursin(r"^[0-9]+$", body) || unresolved(
                "UNSUPPORTED_SOURCE_TOKEN", "source Root constant is malformed")
            polynomial += sign * ZZ(parse(BigInt, body))
        end
    end
    degree(polynomial) >= 1 && leading_coefficient(polynomial) > 0 || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN",
        "source Root polynomial degree or leading sign is invalid")
    polynomial == primitive_positive(polynomial) && is_irreducible(polynomial) ||
        unresolved("UNSUPPORTED_SOURCE_TOKEN",
            "source Root polynomial is not primitive and irreducible")
    gcd(polynomial, derivative(polynomial)) == one(ZZx) || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN", "source Root polynomial is not square-free")
    return polynomial
end

function source_root!(parser::Parser)
    take!(parser, "[")
    start = parser.index
    depth = 0
    separator = 0
    while parser.index <= length(parser.bytes)
        character = Char(parser.bytes[parser.index])
        character in ('(', '{') && (depth += 1)
        character in (')', '}') && (depth -= 1)
        if character == ',' && depth == 0
            separator = parser.index
            break
        end
        parser.index += 1
    end
    separator > 0 || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN", "source Root lacks one index separator")
    polynomial = parse_polynomial(String(parser.bytes[start:separator - 1]))
    parser.index += 1
    source_index_value = natural!(parser)
    take!(parser, "]")
    values = collect(roots(QQBar, polynomial))
    reals = sort([value for value in values if isreal(value)])
    nonreal = [value for value in values if !isreal(value)]
    length(values) == degree(polynomial) && iseven(length(nonreal)) || reject(
        "independent source Root accounting is incomplete")
    pair_count = length(nonreal) ÷ 2
    pair_count > 1 && unresolved(
        "UNRESOLVED_SOURCE_ROOT_ORDER",
        "source does not order multiple complex-conjugate pairs")
    source_values = copy(reals)
    state = "EXACT_ALL_REAL"
    if pair_count == 1
        negative = [value for value in nonreal if imag(value) < 0]
        positive = [value for value in nonreal if imag(value) > 0]
        length(negative) == 1 && length(positive) == 1 || reject(
            "independent complex source Root signs are incomplete")
        append!(source_values, [negative[1], positive[1]])
        state = "EXACT_SINGLE_COMPLEX_CONJUGATE_PAIR"
    end
    1 <= source_index_value <= length(source_values) || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN", "source Root index is out of range")
    source_index = machine_index(source_index_value, "source Root index")
    value = source_values[source_index]
    canonical = serialize_exact(value)
    return Node(value, Any[Dict(
        "opcode" => "SOURCE_ROOT",
        "polynomial_coefficients" => [
            BigInt(coeff(polynomial, index)) for index in 0:degree(polynomial)],
        "source_index" => source_index,
        "source_order_state" => state,
        "source_to_canonical_root_index" => canonical["root_index"],
        "canonical_value" => canonical,
    )], Any[])
end

function alias_node(parser::Parser, alias::String)
    haskey(parser.aliases, alias) || unresolved(
        "UNDEFINED_FP_ALIAS", "source FP alias lacks an exact same-record binding")
    binding = parser.aliases[alias]
    Set(keys(binding)) == Set([
        "object_ordinal", "exact_value", "definition_reference"]) || reject(
        "independent FP alias binding has the wrong field set")
    ordinal = Int(binding["object_ordinal"])
    alias in ("D_" * string(ordinal), "d_" * string(ordinal)) || reject(
        "independent FP alias ordinal is stale")
    value = deserialize_exact(binding["exact_value"])
    return Node(value, Any[Dict(
        "opcode" => "FP_DIMENSION_ALIAS",
        "alias" => alias,
        "object_ordinal" => ordinal,
        "definition_reference" => binding["definition_reference"],
        "canonical_value" => serialize_exact(value),
    )], Any[])
end

function atom!(parser::Parser)
    character = peek(parser)
    if isdigit(character)
        value = natural!(parser)
        return Node(QQBar(value), Any[Dict(
            "opcode" => "INTEGER", "integer" => value)], Any[])
    elseif character == '('
        return group!(parser, "(", ")")
    elseif character == '{'
        return group!(parser, "{", "}")
    elseif character == 'i'
        take!(parser, "i")
        return Node(root_of_unity(QQBar, 4), Any[Dict(
            "opcode" => "CONSTANT_I")], Any[])
    elseif character == 'e'
        take!(parser, "e")
        return Node(FormalE(), Any[], Any[])
    end
    remaining = String(parser.bytes[parser.index:end])
    matched = match(r"^[Dd]_[1-9][0-9]*", remaining)
    if matched !== nothing
        alias = String(matched.match)
        parser.index += ncodeunits(alias)
        return alias_node(parser, alias)
    elseif character in ('D', 'd')
        unresolved("UNDEFINED_FP_ALIAS",
            "source FP alias spelling is not registered")
    end
    character == '\\' || unresolved(
        "UNSUPPORTED_SOURCE_TOKEN",
        "source expression contains an unregistered atom")
    name = command!(parser)
    if name == "frac"
        numerator_node = group!(parser, "{", "}")
        denominator_node = group!(parser, "{", "}")
        value = divide_values(numerator_node.value, denominator_node.value)
        return Node(value, vcat(
            numerator_node.instructions, denominator_node.instructions,
            Any[Dict("opcode" => "DIVIDE")]),
            merge_proofs(numerator_node, denominator_node))
    elseif name == "sqrt"
        radicand = group!(parser, "{", "}")
        radicand.value isa QQBarFieldElem || unresolved(
            "UNSUPPORTED_SOURCE_TOKEN", "source square root contains formal pi")
        isreal(radicand.value) && radicand.value >= 0 || unresolved(
            "AMBIGUOUS_EXACT_BRANCH",
            "NONNEGATIVE_SQUARE_ROOT operand is not exactly proved nonnegative")
        result = root(radicand.value, 2)
        proof = proof_document("NONNEGATIVE_SQUARE_ROOT", radicand.value, result)
        instruction = Dict(
            "opcode" => "NONNEGATIVE_SQUARE_ROOT",
            "proof_route" => proof["proof_route"],
            "proof_document" => proof)
        return Node(result, vcat(radicand.instructions, Any[instruction]),
            vcat(radicand.proofs, Any[proof]))
    elseif name == "pi"
        return Node(FormalPi(QQBar(1)), Any[Dict(
            "opcode" => "_FORMAL_PI")], Any[])
    elseif name == "phi"
        return Node((QQBar(1) + root(QQBar(5), 2)) / 2,
            Any[Dict("opcode" => "CONSTANT_PHI")], Any[])
    elseif name == "sin" || name == "cos"
        argument = atom!(parser)
        argument.value isa FormalPi || unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source trigonometric angle is not rational*pi")
        coefficient = argument.value.coefficient
        is_rational(coefficient) && isreal(coefficient) || unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source trigonometric angle is not rational*pi")
        numerator_value = BigInt(numerator(coefficient))
        denominator_value = BigInt(denominator(coefficient))
        value = name == "sin" ? sinpi(coefficient) : cospi(coefficient)
        return Node(value, Any[Dict(
            "opcode" => (name == "sin" ?
                "SIN_PI_RATIONAL" : "COS_PI_RATIONAL"),
            "numerator" => numerator_value,
            "denominator" => denominator_value,
        )], Any[])
    elseif name == "text"
        take!(parser, "{")
        take!(parser, "Root")
        take!(parser, "}")
        return source_root!(parser)
    end
    unresolved("UNSUPPORTED_SOURCE_TOKEN",
        "source expression uses an unregistered TeX command")
end

function power!(parser::Parser)
    base = atom!(parser)
    if !starts(parser, "^")
        base.value isa FormalE && unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source e constant lacks its registered exact phase exponent")
        return base
    end
    take!(parser, "^")
    exponent = starts(parser, "{") ?
        group!(parser, "{", "}") : atom!(parser)
    if base.value isa FormalE
        exponent.value isa FormalPi || unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source exponential is not exp(i*pi*q) for rational q")
        quotient = exponent.value.coefficient / root_of_unity(QQBar, 4)
        is_rational(quotient) && isreal(quotient) || unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source exponential is not exp(i*pi*q) for rational q")
        numerator_value = BigInt(numerator(quotient))
        denominator_value = BigInt(denominator(quotient))
        value = cospi(quotient) +
            root_of_unity(QQBar, 4) * sinpi(quotient)
        return Node(value, Any[Dict(
            "opcode" => "EXP_I_PI_RATIONAL",
            "numerator" => numerator_value,
            "denominator" => denominator_value,
        )], Any[])
    end
    base.value isa QQBarFieldElem && exponent.value isa QQBarFieldElem ||
        unresolved("UNSUPPORTED_SOURCE_TOKEN",
            "source exponent contains an unregistered formal value")
    if is_integer(exponent.value)
        integer = BigInt(exponent.value)
        return Node(base.value^integer, vcat(base.instructions, Any[Dict(
            "opcode" => "INTEGER_POWER", "exponent" => integer)]),
            base.proofs)
    end
    if is_rational(exponent.value) && exponent.value == QQBar(2) / 3
        isreal(base.value) && base.value >= 0 || unresolved(
            "AMBIGUOUS_EXACT_BRANCH",
            "NONNEGATIVE_POWER_2_OVER_3 operand is not exactly proved nonnegative")
        result = root(base.value^2, 3)
        proof = proof_document(
            "NONNEGATIVE_POWER_2_OVER_3", base.value, result)
        instruction = Dict(
            "opcode" => "NONNEGATIVE_POWER_2_OVER_3",
            "proof_route" => proof["proof_route"],
            "proof_document" => proof)
        return Node(result, vcat(base.instructions, Any[instruction]),
            vcat(base.proofs, Any[proof]))
    end
    unresolved("UNSUPPORTED_SOURCE_TOKEN",
        "source exponent escaped the integer or exact 2/3 grammar")
end

function product!(parser::Parser, stops::Set{String})
    node = power!(parser)
    while true
        skip!(parser)
        parser.index > length(parser.bytes) && return node
        any(starts(parser, stop) for stop in stops) && return node
        if starts(parser, "/")
            take!(parser, "/")
            right = power!(parser)
            node = Node(
                divide_values(node.value, right.value),
                vcat(node.instructions, right.instructions,
                    Any[Dict("opcode" => "DIVIDE")]),
                merge_proofs(node, right))
        elseif starts(parser, "*")
            take!(parser, "*")
            right = power!(parser)
            node = Node(
                multiply_values(node.value, right.value),
                vcat(node.instructions, right.instructions,
                    Any[Dict("opcode" => "MULTIPLY", "arity" => 2)]),
                merge_proofs(node, right))
        elseif atom_starts(parser)
            right = power!(parser)
            node = Node(
                multiply_values(node.value, right.value),
                vcat(node.instructions, right.instructions,
                    Any[Dict("opcode" => "MULTIPLY", "arity" => 2)]),
                merge_proofs(node, right))
        else
            return node
        end
    end
end

function expression!(parser::Parser, stops::Set{String})
    sign = 1
    if starts(parser, "+")
        take!(parser, "+")
    elseif starts(parser, "-")
        take!(parser, "-")
        sign = -1
    end
    local_stops = union(stops, Set(["+", "-"]))
    node = product!(parser, local_stops)
    if sign == -1
        node = Node(negate_value(node.value),
            vcat(node.instructions, Any[Dict("opcode" => "NEGATE")]),
            node.proofs)
    end
    while true
        skip!(parser)
        parser.index > length(parser.bytes) && return node
        any(starts(parser, stop) for stop in stops) && return node
        right = nothing
        if starts(parser, "+")
            take!(parser, "+")
            right = product!(parser, local_stops)
        elseif starts(parser, "-")
            take!(parser, "-")
            selected = product!(parser, local_stops)
            right = Node(negate_value(selected.value),
                vcat(selected.instructions, Any[Dict("opcode" => "NEGATE")]),
                selected.proofs)
        else
            return node
        end
        node = Node(add_values(node.value, right.value),
            vcat(node.instructions, right.instructions,
                Any[Dict("opcode" => "ADD", "arity" => 2)]),
            merge_proofs(node, right))
    end
end

function parse_expression(task)
    Set(keys(task)) == Set(["token", "source_span", "aliases"]) || reject(
        "independent expression task has the wrong field set")
    token = String(task["token"])
    try
        parser = Parser(token, Dict{String,Any}(task["aliases"]))
        node = expression!(parser, Set{String}())
        skip!(parser)
        parser.index > length(parser.bytes) || unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "source expression has an unconsumed suffix")
        node.value isa QQBarFieldElem || unresolved(
            "UNSUPPORTED_SOURCE_TOKEN",
            "formal constant escaped its registered source construct")
        return Dict(
            "source_token" => token,
            "source_span" => task["source_span"],
            "parse_state" => "PARSED_EXACT",
            "postfix_instructions" => node.instructions,
            "exact_value" => serialize_exact(node.value),
            "proof_documents" => node.proofs,
        )
    catch error
        if error isa IndependentTypedUnresolved
            return Dict(
                "source_token" => token,
                "source_span" => task["source_span"],
                "parse_state" => "TYPED_UNRESOLVED",
                "residuals" => Any[Dict(
                    "code" => error.code,
                    "detail" => error.detail,
                    "verdict_consequence" =>
                        "TYPED_UNRESOLVED_NO_SOURCE_FALSE_NO_ERROR_NO_DISPOSITION",
                )],
                "proof_documents" => Any[],
            )
        end
        rethrow()
    end
end

function parse_h(task)
    Set(keys(task)) == Set(["token", "source_span"]) || reject(
        "independent h task has the wrong field set")
    token = String(task["token"])
    stripped = strip(token)
    matched = match(r"^([+\-]?[0-9]+)(?:/([1-9][0-9]*))?$", stripped)
    numerator_value = nothing
    denominator_value = nothing
    if matched !== nothing
        numerator_value = parse(BigInt, matched.captures[1])
        denominator_value = matched.captures[2] === nothing ?
            BigInt(1) : parse(BigInt, matched.captures[2])
    else
        latex = match(
            r"^([+\-]?)\s*\\frac\{([0-9]+)\}\{([1-9][0-9]*)\}$",
            stripped)
        if latex !== nothing
            numerator_value = parse(BigInt, latex.captures[2])
            latex.captures[1] == "-" && (numerator_value = -numerator_value)
            denominator_value = parse(BigInt, latex.captures[3])
        end
    end
    if numerator_value === nothing
        return Dict(
            "source_token" => token,
            "source_span" => task["source_span"],
            "parse_state" => "TYPED_UNRESOLVED",
            "residuals" => Any[Dict(
                "code" => "NONRATIONAL_H_TOKEN",
                "detail" => "source h token is not a signed integer or rational",
                "verdict_consequence" =>
                    "TYPED_UNRESOLVED_NO_SOURCE_FALSE_NO_ERROR_NO_DISPOSITION",
            )],
        )
    end
    representative = mod(numerator_value, denominator_value)
    common = gcd(representative, denominator_value)
    return Dict(
        "source_token" => token,
        "source_span" => task["source_span"],
        "parse_state" => "PARSED_EXACT",
        "exact_value" => Dict(
            "numerator" => div(representative, common),
            "denominator" => div(denominator_value, common),
            "normalization" => "unique_representative_in_[0,1)@v1",
        ),
    )
end

function execute(document)
    Set(keys(document)) == Set(["schema", "expression_tasks", "h_tasks"]) ||
        reject("independent exact-parse request has the wrong field set")
    document["schema"] ==
        "anyonwiki-sl2-exact-independent-kernel-request@v1-candidate" || reject(
            "independent exact-parse request schema is wrong")
    return Dict(
        "schema" => "anyonwiki-sl2-exact-independent-kernel-result@v1-candidate",
        "status" => "PASS",
        "expressions" => [parse_expression(task)
            for task in document["expression_tasks"]],
        "h_coordinates" => [parse_h(task) for task in document["h_tasks"]],
        "source_truth_authority" => false,
        "source_datum_validity_result_authority" => false,
        "blind_product_reproduction_authority" => false,
        "record_disposition_authority" => false,
        "release_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
        "union_authority" => false,
    )
end

function main()
    try
        request = JSON.parse(read(stdin, String))
        println(JSON.json(execute(request)))
    catch error
        if error isa IndependentRejected
            println(JSON.json(Dict(
                "schema" =>
                    "anyonwiki-sl2-exact-independent-kernel-result@v1-candidate",
                "status" => "REJECTED",
                "message" => error.message,
            )))
            return
        end
        rethrow()
    end
end

end # module

abspath(PROGRAM_FILE) == abspath(@__FILE__) &&
    AnyonWikiSL2ExactIndependent.main()
