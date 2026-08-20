#!/usr/bin/env julia

"""
Independent Julia/Nemo evaluator for the complete AnyonWiki ``S+h``
source-datum proposition.

The kernel consumes only an independently reconstructed exact parse
projection and independently derived complete ``N``/FP projection.  It never
imports the Python primary checker or a primary result.  Every result remains
candidate-only and grants no source, category, reproduction, mapping, error,
disposition, admission, release, writer, product, novelty, census, or union
authority.
"""

import JSON
using Nemo
using Hecke

include(joinpath(@__DIR__, "anyonwiki_fp_dimensions_independent.jl"))
include(joinpath(@__DIR__, "anyonwiki_sl2_exact_source_parse_independent.jl"))

const Q = QQBarField()
const REQUEST_SCHEMA =
    "anyonwiki-sl2-source-datum-validity-independent-request@v1-candidate"
const RESULT_SCHEMA =
    "anyonwiki-sl2-source-datum-validity-independent-result@v1-candidate"
const PROPOSITION =
    "anyonwiki-fusion-ring-s-h-datum-validity@v2-candidate"
const EQUATIONS = [
    "COMPLETE_EXACT_UNITAL_BASED_RING_WITH_DUALITY",
    "S_AW_COMPLETE_RANK_BY_RANK_MATRIX",
    "S_AW_SYMMETRIC",
    "S_AW_UNITARY",
    "S_AW_POSITIVE_FP_FIRST_ROW",
    "S_AW_SQUARED_EQUALS_CHARGE_CONJUGATION",
    "S_AW_SIMULTANEOUSLY_DIAGONALIZES_ALL_LABELLED_FUSION_MATRICES",
    "S_AW_EXACT_VERLINDE_REPRODUCES_LABELLED_N",
    "H_RATIONAL_MOD_ONE_WITH_UNIT_ZERO",
    "THETA_FINITE_ORDER",
    "THETA_DUAL_CONSISTENCY",
    "DUAL_FIRST_INDEX_SOURCE_BALANCING",
    "SOURCE_PROJECTIVE_ST_CUBED_EQUALS_POSITIVE_GAUSS_ANOMALY_TIMES_S_SQUARED",
    "POSITIVE_GAUSS_ANOMALY_EXACT_UNIT_MODULUS",
]

struct IndependentValidityRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::IndependentValidityRejected) =
    print(io, error.message)
reject(message) = throw(IndependentValidityRejected(message))

is_integer(value) = value isa Integer && !(value isa Bool)

function exact_keys(document, expected, label)
    document isa AbstractDict || reject(label * " is not an object")
    Set(String.(keys(document))) == Set(expected) || reject(
        label * " has the wrong exact field set")
end

function failure(kind, location...)
    return Dict("kind" => kind, "location" => String.(collect(location)))
end

failure_key(row) = String(row["kind"]) * "\0" *
    join(String.(row["location"]), "\0")

function equation(name, total, checked, failures; unresolved=String[])
    is_integer(total) && is_integer(checked) &&
        total >= 0 && 0 <= checked <= total || reject(
            "independent equation quantifier accounting is malformed")
    sort!(failures; by=failure_key)
    length(unique(failure_key.(failures))) == length(failures) || reject(
        "independent equation repeated a failure witness")
    unresolved = sort!(unique(String.(unresolved)))
    unresolved_count = total - checked
    (unresolved_count == 0) == isempty(unresolved) || reject(
        "independent equation unresolved accounting is malformed")
    length(failures) <= checked || reject(
        "independent equation has more failures than checked coordinates")
    state = !isempty(failures) && unresolved_count > 0 ?
        "DISPROVED_WITH_TYPED_UNRESOLVED" :
        !isempty(failures) ? "DISPROVED" :
        unresolved_count > 0 ? "TYPED_UNRESOLVED" : "PROVED"
    return Dict(
        "equation" => name,
        "state" => state,
        "quantifier_total" => total,
        "quantifier_checked" => checked,
        "quantifier_unresolved" => unresolved_count,
        "failure_count" => length(failures),
        "failures" => failures,
        "unresolved_reasons" => unresolved,
    )
end

unresolved_equation(name, total, reason) =
    equation(name, total, 0, Any[]; unresolved=[reason])

function based_total(rank)
    return rank^3 + 2rank^2 + (rank + 1) + rank^2 + rank^4 +
        rank^3 + 2rank^3
end

function parse_fusion(fp)
    expected = Set([
        "authority", "source_id", "source_record_id", "ring_source_key",
        "rank", "bindings", "labels", "unit_label", "fusion_coefficients",
        "zero_coefficients_implicit", "page_fusion_tensor_equals_multtab",
        "based_ring_axioms_proved", "fp_dimensions",
        "total_fp_dimension_squared", "derivation_state",
        "authority_boundaries",
    ])
    Set(String.(keys(fp))) == expected || reject(
        "independent exact N/FP projection has the wrong field set")
    fp["labels"] isa Vector || reject(
        "independent exact N labels are not a list")
    is_integer(fp["rank"]) || reject(
        "independent exact N rank is not an integer")
    labels = String.(fp["labels"])
    rank = Int(fp["rank"])
    labels == string.(1:rank) || reject(
        "independent exact N labels or rank are stale")
    unit = String(fp["unit_label"])
    unit == "1" || reject("independent exact N unit changed")
    tensor = Dict{Tuple{String,String,String},BigInt}()
    coefficient_keys = Tuple{Int,Int,Int}[]
    for row in fp["fusion_coefficients"]
        row isa Vector && length(row) == 4 || reject(
            "independent fusion coefficient is malformed")
        key = (String(row[1]), String(row[2]), String(row[3]))
        all(value -> value in labels, key) || reject(
            "independent fusion coefficient escapes labels")
        haskey(tensor, key) && reject(
            "independent fusion coefficient is repeated")
        is_integer(row[4]) || reject(
            "independent fusion coefficient is not an integer")
        value = BigInt(row[4])
        value > 0 || reject(
            "independent fusion coefficient is not positive")
        tensor[key] = value
        push!(coefficient_keys, Tuple(parse.(Int, collect(key))))
    end
    coefficient_keys == sort(unique(coefficient_keys)) || reject(
        "independent fusion coefficients are not canonical and unique")
    fp["zero_coefficients_implicit"] === true || reject(
        "independent exact N zero convention changed")
    Verify.verify_based_ring(labels, unit, tensor)[1] == :PROVED || reject(
        "independent exact N is not a proved based ring")
    dimensions = Verify.perron_dims(labels, unit, tensor)
    dimensions === nothing && reject(
        "independent exact FP dimensions are unavailable")
    rows = fp["fp_dimensions"]
    rows isa Vector && length(rows) == rank || reject(
        "independent exact FP rows are incomplete")
    for (index, label) in enumerate(labels)
        row = rows[index]
        exact_keys(row, ["object_ordinal", "basis_label", "exact_value"],
            "independent exact FP row")
        is_integer(row["object_ordinal"]) &&
            row["object_ordinal"] == index && row["basis_label"] == label || reject(
            "independent exact FP row identity changed")
        row["exact_value"] == real_root_identity(dimensions[label]) || reject(
            "independent exact FP row differs from fresh N replay")
    end
    total_squared = sum(dimensions[label]^2 for label in labels)
    fp["total_fp_dimension_squared"] == real_root_identity(total_squared) ||
        reject("independent total FP dimension differs from fresh N replay")
    total_dimension = sqrt(total_squared)
    dual = Dict{String,String}()
    for a in labels
        partners = [b for b in labels
            if get(tensor, (a, b, unit), BigInt(0)) == 1]
        length(partners) == 1 || reject(
            "independent exact N does not determine one simple dual")
        dual[a] = only(partners)
    end
    return labels, unit, tensor, dual, dimensions, total_dimension
end

function parse_h(vector, rank)
    vector isa AbstractDict || reject("independent h vector is not an object")
    coordinates = vector["coordinates"]
    coordinates isa Vector && length(coordinates) == rank || reject(
        "independent h vector is not rank-complete")
    ready = true
    phases = Union{Nothing,Rational{BigInt}}[]
    for coordinate in coordinates
        state = String(coordinate["parse_state"])
        if state != "PARSED_EXACT"
            state == "TYPED_UNRESOLVED" || reject(
                "independent h coordinate has an unknown state")
            ready = false
            push!(phases, nothing)
            continue
        end
        value = coordinate["exact_value"]
        exact_keys(value,
            ["numerator", "denominator", "normalization"],
            "independent h exact value")
        numerator_value = BigInt(value["numerator"])
        denominator_value = BigInt(value["denominator"])
        denominator_value > 0 &&
            0 <= numerator_value < denominator_value &&
            gcd(numerator_value, denominator_value) == 1 &&
            value["normalization"] ==
                "unique_representative_in_[0,1)@v1" || reject(
                    "independent h exact value is not canonical Q/Z")
        push!(phases, numerator_value // denominator_value)
    end
    return ready, phases
end

function map_to_exact_cyclotomic_field(value, K, zeta_qbar, polynomial_ring)
    polynomial = minpoly(polynomial_ring, value)
    if is_rational(value)
        return K(-coeff(polynomial, 0) / coeff(polynomial, 1))
    end
    candidates = roots(K, polynomial)
    matches = [candidate for candidate in candidates
        if evaluate(lift(polynomial_ring, candidate), zeta_qbar) == value]
    length(matches) == 1 || error(
        "exact value has no unique preimage at the selected cyclotomic embedding")
    return only(matches)
end

function exact_value_key(document)
    keys_set = Set(keys(document))
    if keys_set == Set(["rat"])
        row = document["rat"]
        return ("rat", BigInt(row[1]), BigInt(row[2]))
    end
    keys_set == Set(["coeffs", "root_order", "root_index"]) || reject(
        "independent cyclotomic projection received a malformed exact value")
    return (
        "algebraic", Tuple(BigInt.(document["coeffs"])),
        String(document["root_order"]), Int(document["root_index"]))
end

function build_exact_cyclotomic_context(
        fusion_data, block, S; enabled=true)
    enabled || return nothing
    labels, unit, tensor, dual, dimensions, total_dimension = fusion_data
    rank = length(labels)
    exact_phase_vectors = Vector{Vector{Rational{BigInt}}}()
    for vector in block["h_vectors"]
        ready, phases = parse_h(vector, rank)
        ready || return nothing
        push!(exact_phase_vectors, Rational{BigInt}[
            value::Rational{BigInt} for value in phases])
    end
    isempty(exact_phase_vectors) && return nothing
    twist_conductor = foldl(
        lcm,
        (denominator(value) for phases in exact_phase_vectors for value in phases);
        init=BigInt(1))
    # The source S is normalized by the positive total dimension.  Trying the
    # exact fourth-root extension covers that normalization when it is
    # cyclotomic; every actual value is still embedded and checked below, and
    # failure retains the complete QQBar route.
    exact_conductor = lcm(twist_conductor, BigInt(4))
    1 <= exact_conductor <= typemax(Int) || return nothing
    conductor = Int(exact_conductor)
    try
        K, zeta = cyclotomic_field(conductor, "z", cached=false)
        zeta_qbar = root_of_unity(Q, conductor)
        polynomial_ring = parent(defining_polynomial(K))
        evaluate(lift(polynomial_ring, zeta), zeta_qbar) == zeta_qbar || error(
            "cyclotomic generator changed its selected exact embedding")
        evaluate(lift(polynomial_ring, inv(zeta)), zeta_qbar) ==
            conj(zeta_qbar) || error(
            "cyclotomic conjugation changed its selected exact embedding")
        s_cache = Dict{Any,Any}()
        entries = fill(K(0), rank, rank)
        observed = Tuple{Int,Int}[]
        for coordinate in block["s_coordinates"]
            row = Int(coordinate["row_ordinal"])
            column = Int(coordinate["column_ordinal"])
            push!(observed, (row, column))
            key = exact_value_key(coordinate["s_exact_value"])
            entries[row, column] = get!(s_cache, key) do
                map_to_exact_cyclotomic_field(
                    S[row, column], K, zeta_qbar, polynomial_ring)
            end
        end
        observed == [
            (row, column) for row in 1:rank for column in 1:rank] || reject(
            "independent cyclotomic S projection changed coordinate order")
        mapped_S = matrix(K, entries)
        mapped_dimensions = Dict{String,Any}()
        for label in labels
            mapped_dimensions[label] = map_to_exact_cyclotomic_field(
                dimensions[label], K, zeta_qbar, polynomial_ring)
        end
        mapped_total_dimension = map_to_exact_cyclotomic_field(
            total_dimension, K, zeta_qbar, polynomial_ring)
        mapped_conjugate_S = matrix(K, [
            evaluate(lift(polynomial_ring, mapped_S[row, column]), inv(zeta))
            for row in 1:rank, column in 1:rank])
        return (
            field=K,
            zeta=zeta,
            zeta_qbar=zeta_qbar,
            polynomial_ring=polynomial_ring,
            conductor=conductor,
            S=mapped_S,
            conjugate_S=mapped_conjugate_S,
            S2=mapped_S * mapped_S,
            dimensions=mapped_dimensions,
            total_dimension=mapped_total_dimension,
            total_squared=mapped_total_dimension^2,
        )
    catch error
        error isa InterruptException && rethrow()
        error isa OutOfMemoryError && rethrow()
        return nothing
    end
end

function build_exact_gauss_context(fusion_data, block; enabled=true)
    enabled || return nothing
    labels, unit, tensor, dual, dimensions, total_dimension = fusion_data
    rank = length(labels)
    exact_phase_vectors = Vector{Vector{Rational{BigInt}}}()
    for vector in block["h_vectors"]
        ready, phases = parse_h(vector, rank)
        ready || return nothing
        push!(exact_phase_vectors, Rational{BigInt}[
            value::Rational{BigInt} for value in phases])
    end
    isempty(exact_phase_vectors) && return nothing
    twist_conductor = foldl(
        lcm,
        (denominator(value) for phases in exact_phase_vectors for value in phases);
        init=BigInt(1))
    # The h-only equation needs dimensions and D^2, not S or the positive
    # square root D.  The fourth-root extension gives a uniform exact field
    # for trivial/small twist conductors; every mapped value is still checked
    # at the standard embedding, and any failure retains complete QQBar.
    exact_conductor = lcm(twist_conductor, BigInt(4))
    1 <= exact_conductor <= typemax(Int) || return nothing
    conductor = Int(exact_conductor)
    try
        K, zeta = cyclotomic_field(conductor, "z", cached=false)
        zeta_qbar = root_of_unity(Q, conductor)
        polynomial_ring = parent(defining_polynomial(K))
        evaluate(lift(polynomial_ring, zeta), zeta_qbar) == zeta_qbar || error(
            "h-only cyclotomic generator changed its selected embedding")
        evaluate(lift(polynomial_ring, inv(zeta)), zeta_qbar) ==
            conj(zeta_qbar) || error(
            "h-only cyclotomic conjugation changed its selected embedding")
        mapped_dimensions = Dict{String,Any}()
        for label in labels
            mapped_dimensions[label] = map_to_exact_cyclotomic_field(
                dimensions[label], K, zeta_qbar, polynomial_ring)
        end
        total_squared = total_dimension^2
        mapped_total_squared = map_to_exact_cyclotomic_field(
            total_squared, K, zeta_qbar, polynomial_ring)
        return (
            field=K,
            zeta=zeta,
            zeta_qbar=zeta_qbar,
            polynomial_ring=polynomial_ring,
            conductor=conductor,
            dimensions=mapped_dimensions,
            total_squared=mapped_total_squared,
        )
    catch error
        error isa InterruptException && rethrow()
        error isa OutOfMemoryError && rethrow()
        return nothing
    end
end

function cyclotomic_theta(context, exact_phases)
    values = [
        context.zeta^Int(
            context.conductor * numerator(value) ÷ denominator(value))
        for value in exact_phases]
    qbar_values = [
        root_of_unity(Q, Int(denominator(value)))^Int(numerator(value))
        for value in exact_phases]
    all(evaluate(
        lift(context.polynomial_ring, values[index]), context.zeta_qbar) ==
            qbar_values[index] for index in eachindex(values)) || reject(
        "cyclotomic theta projection changed an exact rational phase")
    return values
end

function cyclotomic_conjugate(context, value)
    return evaluate(
        lift(context.polynomial_ring, value), inv(context.zeta))
end

function evaluate_pair(
        fusion_data, block, vector; block_context=nothing,
        cyclotomic_projection_enabled=true)
    labels, unit, tensor, dual, dimensions, total_dimension = fusion_data
    rank = length(labels)
    unit_index = findfirst(==(unit), labels)
    Nv(a, b, c) = Q(get(tensor, (a, b, c), BigInt(0)))
    equations = Any[]
    total = based_total(rank)
    push!(equations, equation(EQUATIONS[1], total, total, Any[]))

    s_coordinates = block["s_coordinates"]
    s_coordinates isa Vector || reject(
        "independent S coordinates are not a list")
    matrix_checked = count(
        row -> row["s_parse_state"] == "PARSED_EXACT", s_coordinates)
    shape_ready = block["declared_shape_matches_physical_shape"] === true &&
        isempty(block["residuals"]) && length(s_coordinates) == rank^2
    matrix_checked += shape_ready ? 1 : 0
    matrix_total = rank^2 + 1
    matrix_unresolved = matrix_checked == matrix_total ? String[] :
        ["SOURCE_S_MATRIX_SHAPE_OR_EXACT_TOKEN_UNRESOLVED"]
    push!(equations, equation(
        EQUATIONS[2], matrix_total, matrix_checked, Any[];
        unresolved=matrix_unresolved))
    s_ready = equations[end]["state"] == "PROVED"

    h_ready, phases = parse_h(vector, rank)
    exact_h_count = count(!isnothing, phases)
    h_failures = Any[]
    unit_checked = 0
    if phases[unit_index] !== nothing
        unit_checked = 1
        phases[unit_index] == 0 || push!(h_failures,
            failure("UNIT_H_CLASS_IS_NONZERO", "a=" * unit))
    end
    h_checked = exact_h_count + unit_checked
    h_unresolved = h_checked == rank + 1 ? String[] :
        ["SOURCE_H_COORDINATE_UNRESOLVED"]
    h_equation = equation(
        EQUATIONS[9], rank + 1, h_checked, h_failures;
        unresolved=h_unresolved)

    S = nothing
    S2 = nothing
    exact_context = nothing
    if block_context !== nothing
        block_context.source_block_id == block["source_block_id"] &&
            block_context.rank == rank &&
            block_context.s_ready == s_ready || reject(
                "independent block context changed its exact S subject")
        S = block_context.S
        S2 = block_context.S2
        exact_context = block_context.exact_cyclotomic_context
    end
    if !s_ready
        if block_context === nothing
            append!(equations, [
                unresolved_equation(
                    EQUATIONS[3], rank^2, "COMPLETE_EXACT_S_REQUIRED"),
                unresolved_equation(
                    EQUATIONS[4], rank^2, "COMPLETE_EXACT_S_REQUIRED"),
                unresolved_equation(
                    EQUATIONS[5], 2rank, "COMPLETE_EXACT_S_REQUIRED"),
                unresolved_equation(
                    EQUATIONS[6], rank^2, "COMPLETE_EXACT_S_REQUIRED"),
                unresolved_equation(
                    EQUATIONS[7], rank^3, "COMPLETE_EXACT_S_REQUIRED"),
                unresolved_equation(
                    EQUATIONS[8], rank^3, "COMPLETE_EXACT_S_REQUIRED"),
            ])
        else
            append!(equations, deepcopy(block_context.static_s_equations))
        end
    else
        if block_context === nothing
            entries = fill(Q(0), rank, rank)
            observed = Tuple{Int,Int}[]
            for coordinate in s_coordinates
                row = Int(coordinate["row_ordinal"])
                column = Int(coordinate["column_ordinal"])
                push!(observed, (row, column))
                1 <= row <= rank && 1 <= column <= rank || reject(
                    "independent S coordinate escapes rank")
                entries[row, column] =
                    AnyonWikiSL2ExactIndependent.deserialize_exact(
                        coordinate["s_exact_value"])
            end
            observed == [
                (row, column) for row in 1:rank for column in 1:rank] ||
                reject("independent S coordinates are incomplete or reordered")
            S = matrix(Q, entries)
            exact_context = build_exact_cyclotomic_context(
                fusion_data, block, S;
                enabled=cyclotomic_projection_enabled)
        else
            S === nothing && reject(
                "independent exact S block context lost its matrix")
        end

        if block_context !== nothing
            block_context.static_s_equations isa Vector &&
                [row["equation"] for row in
                    block_context.static_s_equations] ==
                    EQUATIONS[3:8] || reject(
                        "independent cached S equations are malformed")
            append!(equations, deepcopy(block_context.static_s_equations))
        else
            use_cyclotomic_static = exact_context !== nothing
            arithmetic_field = use_cyclotomic_static ? exact_context.field : Q
            arithmetic_S = use_cyclotomic_static ? exact_context.S : S
            arithmetic_conjugate_S = use_cyclotomic_static ?
                exact_context.conjugate_S : conj.(S)
            arithmetic_dimensions = use_cyclotomic_static ?
                exact_context.dimensions : dimensions
            arithmetic_total_dimension = use_cyclotomic_static ?
                exact_context.total_dimension : total_dimension
            arithmetic_N(a, b, c) = use_cyclotomic_static ?
                exact_context.field(get(tensor, (a, b, c), BigInt(0))) :
                Nv(a, b, c)
            failures = Any[]
            for a in 1:rank, b in 1:rank
                arithmetic_S[a, b] == arithmetic_S[b, a] ||
                    push!(failures, failure(
                    "EXACT_SYMMETRY_EQUALITY_FALSE",
                    "a=" * labels[a], "b=" * labels[b]))
            end
            push!(equations, equation(EQUATIONS[3], rank^2, rank^2, failures))

            failures = Any[]
            for a in 1:rank, b in 1:rank
                lhs = sum(
                    arithmetic_S[a, x] * arithmetic_conjugate_S[b, x]
                    for x in 1:rank)
                rhs = arithmetic_field(a == b ? 1 : 0)
                lhs == rhs || push!(failures, failure(
                    "EXACT_UNITARITY_EQUALITY_FALSE",
                    "a=" * labels[a], "b=" * labels[b]))
            end
            push!(equations, equation(EQUATIONS[4], rank^2, rank^2, failures))

            failures = Any[]
            for a in 1:rank
                arithmetic_S[unit_index, a] ==
                    arithmetic_dimensions[labels[a]] /
                        arithmetic_total_dimension ||
                    push!(failures, failure(
                        "FIRST_ROW_DIFFERS_FROM_FP_DIMENSION_OVER_TOTAL_DIMENSION",
                        "a=" * labels[a]))
                isreal(S[unit_index, a]) && S[unit_index, a] > 0 ||
                    push!(failures, failure(
                        "FIRST_ROW_ENTRY_NOT_EXACTLY_POSITIVE",
                        "a=" * labels[a]))
            end
            push!(equations, equation(EQUATIONS[5], 2rank, 2rank, failures))

            S2 = use_cyclotomic_static ? nothing : S * S
            arithmetic_S2 = use_cyclotomic_static ? exact_context.S2 : S2
            failures = Any[]
            for a in 1:rank, b in 1:rank
                rhs = arithmetic_field(
                    labels[b] == dual[labels[a]] ? 1 : 0)
                arithmetic_S2[a, b] == rhs || push!(failures, failure(
                    "S_SQUARED_DIFFERS_FROM_CHARGE_CONJUGATION",
                    "a=" * labels[a], "b=" * labels[b]))
            end
            push!(equations, equation(EQUATIONS[6], rank^2, rank^2, failures))

            unit_row_inverses = [
                iszero(arithmetic_S[unit_index, x]) ? nothing :
                    inv(arithmetic_S[unit_index, x])
                for x in 1:rank]
            labelled_eigenvalues = [
                unit_row_inverses[x] === nothing ? nothing :
                    arithmetic_S[a, x] * unit_row_inverses[x]
                for a in 1:rank, x in 1:rank]

            failures = Any[]
            for a in 1:rank, x in 1:rank, b in 1:rank
                if unit_row_inverses[x] === nothing
                    push!(failures, failure(
                        "ZERO_UNIT_ROW_EIGENVALUE_DENOMINATOR",
                        "a=" * labels[a], "x=" * labels[x],
                        "b=" * labels[b]))
                    continue
                end
                lhs = sum(
                    arithmetic_N(labels[a], labels[b], labels[c]) *
                        arithmetic_S[c, x] for c in 1:rank)
                rhs = labelled_eigenvalues[a, x] * arithmetic_S[b, x]
                lhs == rhs || push!(failures, failure(
                    "FUSION_MATRIX_COLUMN_EIGENVECTOR_EQUALITY_FALSE",
                    "a=" * labels[a], "x=" * labels[x],
                    "b=" * labels[b]))
            end
            push!(equations, equation(EQUATIONS[7], rank^3, rank^3, failures))

            failures = Any[]
            zero_denominator = any(isnothing, unit_row_inverses)
            verlinde_conjugate_factors = zero_denominator ? nothing : [
                arithmetic_conjugate_S[c, x] * unit_row_inverses[x]
                for c in 1:rank, x in 1:rank]
            for a in 1:rank, b in 1:rank, c in 1:rank
                if zero_denominator
                    push!(failures, failure(
                        "VERLINDE_HAS_ZERO_UNIT_ROW_DENOMINATOR",
                        "a=" * labels[a], "b=" * labels[b],
                        "c=" * labels[c]))
                    continue
                end
                lhs = sum(
                    arithmetic_S[a, x] * arithmetic_S[b, x] *
                        verlinde_conjugate_factors[c, x]
                    for x in 1:rank)
                lhs == arithmetic_N(
                    labels[a], labels[b], labels[c]) ||
                    push!(failures, failure(
                        "VERLINDE_COEFFICIENT_DIFFERS_FROM_LABELLED_N",
                        "a=" * labels[a], "b=" * labels[b],
                        "c=" * labels[c]))
            end
            push!(equations, equation(EQUATIONS[8], rank^3, rank^3, failures))
        end
    end

    if block_context === nothing
        gauss_context = exact_context === nothing ?
            build_exact_gauss_context(
                fusion_data, block;
                enabled=cyclotomic_projection_enabled) : exact_context
        block_context = (
            source_block_id=block["source_block_id"],
            rank=rank,
            s_ready=s_ready,
            S=S,
            S2=S2,
            static_s_equations=deepcopy(equations[3:8]),
            exact_cyclotomic_context=exact_context,
            exact_gauss_context=gauss_context,
        )
    end

    push!(equations, h_equation)
    theta = nothing
    theta_orders = nothing
    common_order = nothing
    if !h_ready
        push!(equations, unresolved_equation(
            EQUATIONS[10], rank + 1, "COMPLETE_EXACT_H_REQUIRED"))
        push!(equations, unresolved_equation(
            EQUATIONS[11], rank, "COMPLETE_EXACT_H_REQUIRED"))
    else
        exact_phases = Rational{BigInt}[
            value::Rational{BigInt} for value in phases]
        theta_orders = Int[denominator(value) for value in exact_phases]
        theta = [
            root_of_unity(Q, theta_orders[index]) ^
                numerator(exact_phases[index])
            for index in 1:rank]
        for index in 1:rank
            theta[index]^theta_orders[index] == Q(1) || reject(
                "independent rational h theta order is inconsistent")
        end
        common_order = foldl(lcm, theta_orders; init=1)
        all(value^common_order == Q(1) for value in theta) || reject(
            "independent common theta order is inconsistent")
        push!(equations, equation(
            EQUATIONS[10], rank + 1, rank + 1, Any[]))

        failures = Any[]
        for a in 1:rank
            theta[a] == theta[findfirst(==(dual[labels[a]]), labels)] ||
                push!(failures, failure(
                    "THETA_DIFFERS_ON_DUAL_LABEL", "a=" * labels[a]))
        end
        push!(equations, equation(EQUATIONS[11], rank, rank, failures))
    end

    exact_context = block_context.exact_cyclotomic_context
    gauss_context = block_context.exact_gauss_context
    use_cyclotomic = h_ready && exact_context !== nothing
    use_cyclotomic_gauss = h_ready && gauss_context !== nothing
    cyclotomic_theta_values = use_cyclotomic ?
        cyclotomic_theta(exact_context, Rational{BigInt}[
            value::Rational{BigInt} for value in phases]) : nothing
    xi_plus = !(s_ready && h_ready) ? nothing : use_cyclotomic ? sum(
        exact_context.dimensions[labels[a]]^2 *
            cyclotomic_theta_values[a] for a in 1:rank) /
                exact_context.total_dimension : sum(
        dimensions[labels[a]]^2 * theta[a] for a in 1:rank) /
            total_dimension
    if !(s_ready && h_ready)
        push!(equations, unresolved_equation(
            EQUATIONS[12], rank^2, "COMPLETE_EXACT_S_AND_H_REQUIRED"))
        push!(equations, unresolved_equation(
            EQUATIONS[13], rank^2, "COMPLETE_EXACT_S_AND_H_REQUIRED"))
    else
        failures = Any[]
        if use_cyclotomic
            K = exact_context.field
            mapped_S = exact_context.S
            mapped_dimensions = exact_context.dimensions
            mapped_total_dimension = exact_context.total_dimension
            for a in 1:rank, b in 1:rank
                numerator_value = sum(
                    K(get(tensor,
                        (dual[labels[a]], labels[b], labels[c]), BigInt(0))) *
                        cyclotomic_theta_values[c] *
                        mapped_dimensions[labels[c]]
                    for c in 1:rank)
                rhs = numerator_value /
                    (mapped_total_dimension * cyclotomic_theta_values[a] *
                        cyclotomic_theta_values[b])
                mapped_S[a, b] == rhs || push!(failures, failure(
                    "DUAL_FIRST_BALANCING_EQUALITY_FALSE",
                    "a=" * labels[a], "b=" * labels[b]))
            end
        else
            for a in 1:rank, b in 1:rank
                numerator_value = sum(
                    Nv(dual[labels[a]], labels[b], labels[c]) *
                        theta[c] * dimensions[labels[c]]
                    for c in 1:rank)
                rhs = numerator_value /
                    (total_dimension * theta[a] * theta[b])
                S[a, b] == rhs || push!(failures, failure(
                    "DUAL_FIRST_BALANCING_EQUALITY_FALSE",
                    "a=" * labels[a], "b=" * labels[b]))
            end
        end
        push!(equations, equation(EQUATIONS[12], rank^2, rank^2, failures))

        arithmetic_field = use_cyclotomic ? exact_context.field : Q
        arithmetic_S = use_cyclotomic ? exact_context.S : S
        arithmetic_S2 = use_cyclotomic ? exact_context.S2 : S2
        arithmetic_theta = use_cyclotomic ? cyclotomic_theta_values : theta
        ST = matrix(arithmetic_field, [
            arithmetic_S[a, b] * arithmetic_theta[b]
            for a in 1:rank, b in 1:rank])
        ST3 = (ST * ST) * ST
        failures = Any[]
        for a in 1:rank, b in 1:rank
            ST3[a, b] == xi_plus * arithmetic_S2[a, b] || push!(
                failures, failure(
                "SOURCE_PROJECTIVE_ST_CUBED_EQUALITY_FALSE",
                "a=" * labels[a], "b=" * labels[b]))
        end
        push!(equations, equation(EQUATIONS[13], rank^2, rank^2, failures))
    end

    if !h_ready
        push!(equations, unresolved_equation(
            EQUATIONS[14], 1, "COMPLETE_EXACT_H_REQUIRED"))
    else
        failures = Any[]
        if use_cyclotomic_gauss
            exact_phases = Rational{BigInt}[
                value::Rational{BigInt} for value in phases]
            gauss_theta = cyclotomic_theta(gauss_context, exact_phases)
            gauss_plus = sum(
                gauss_context.dimensions[labels[a]]^2 * gauss_theta[a]
                for a in 1:rank)
            gauss_minus = sum(
                gauss_context.dimensions[labels[a]]^2 / gauss_theta[a]
                for a in 1:rank)
            gauss_plus * gauss_minus == gauss_context.total_squared || push!(
                failures, failure(
                    "POSITIVE_GAUSS_ANOMALY_UNIT_MODULUS_EQUALITY_FALSE",
                    "all-labels"))
        else
            gauss_xi = sum(
                dimensions[labels[a]]^2 * theta[a] for a in 1:rank) /
                    total_dimension
            iszero(gauss_xi * conj(gauss_xi) - Q(1)) || push!(
                failures, failure(
                    "POSITIVE_GAUSS_ANOMALY_UNIT_MODULUS_EQUALITY_FALSE",
                    "all-labels"))
        end
        push!(equations, equation(EQUATIONS[14], 1, 1, failures))
    end

    [row["equation"] for row in equations] == EQUATIONS || reject(
        "independent evaluator omitted or reordered an equation")
    failure_count = sum(Int(row["failure_count"]) for row in equations)
    unresolved_count = sum(
        Int(row["quantifier_unresolved"]) for row in equations)
    state = failure_count > 0 ?
        "REFUTED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE" :
        unresolved_count > 0 ? "TYPED_UNRESOLVED_SOURCE_DATUM" :
        "PROVED_SOURCE_DATUM_SELF_CONSISTENCY_CANDIDATE"
    summary = Dict(
        "state" => state,
        "equation_count" => length(equations),
        "proved_equation_count" => count(
            row -> row["state"] == "PROVED", equations),
        "disproved_equation_count" => count(
            row -> row["state"] in [
                "DISPROVED", "DISPROVED_WITH_TYPED_UNRESOLVED"], equations),
        "typed_unresolved_equation_count" => count(
            row -> row["state"] in [
                "TYPED_UNRESOLVED", "DISPROVED_WITH_TYPED_UNRESOLVED"],
            equations),
        "failure_count" => failure_count,
        "quantifier_total" => sum(
            Int(row["quantifier_total"]) for row in equations),
        "quantifier_checked" => sum(
            Int(row["quantifier_checked"]) for row in equations),
        "quantifier_unresolved" => unresolved_count,
        "derived" => Dict(
            "dual_object_ordinals" => [
                findfirst(==(dual[label]), labels) for label in labels],
            "theta_orders" => theta_orders,
            "common_theta_order" => common_order,
            "all_equations_retained" => true,
            "first_error_stop_used" => false,
        ),
    )
    return equations, summary, block_context
end

function execute_with_projection_policy(
        request; cyclotomic_projection_enabled=true)
    exact_keys(request,
        ["schema", "proposition_id", "source_id", "source_record_id",
         "ring_source_key", "rank", "fp_body", "blocks"],
        "independent validity request")
    request["schema"] == REQUEST_SCHEMA || reject(
        "independent validity request schema changed")
    request["proposition_id"] == PROPOSITION || reject(
        "independent validity proposition changed")
    request["source_id"] == "anyonwiki" || reject(
        "independent validity source changed")
    fp = request["fp_body"]
    fp["source_record_id"] == request["source_record_id"] &&
        fp["ring_source_key"] == request["ring_source_key"] &&
    fp["rank"] == request["rank"] || reject(
            "independent validity request is detached from exact N")
    fusion_data = parse_fusion(fp)
    results = Any[]
    cyclotomic_block_count = 0
    cyclotomic_gauss_only_block_count = 0
    qqbar_fallback_block_count = 0
    for block in request["blocks"]
        block_context = nothing
        for vector in block["h_vectors"]
            equations, summary, block_context = evaluate_pair(
                fusion_data, block, vector;
                block_context=block_context,
                cyclotomic_projection_enabled=
                    cyclotomic_projection_enabled)
            push!(results, Dict(
                "pair_identity" => Dict(
                    "source_block_id" => block["source_block_id"],
                    "block_ordinal" => block["block_ordinal"],
                    "pair_ordinal_within_block" =>
                        vector["pair_ordinal_within_block"],
                ),
                "equation_results" => equations,
                "summary" => summary,
            ))
        end
        block_context === nothing && reject(
            "independent validity block has no physical S+h pairing")
        if block_context.exact_cyclotomic_context !== nothing
            cyclotomic_block_count += 1
        elseif block_context.exact_gauss_context !== nothing
            cyclotomic_gauss_only_block_count += 1
        else
            qqbar_fallback_block_count += 1
        end
    end
    return Dict(
        "schema" => RESULT_SCHEMA,
        "status" => "PASS",
        "source_id" => request["source_id"],
        "source_record_id" => request["source_record_id"],
        "ring_source_key" => request["ring_source_key"],
        "rank" => request["rank"],
        "julia_version" => string(VERSION),
        "nemo_version" => string(pkgversion(Nemo)),
        "results" => results,
        "implementation_observations" => Dict(
            "block_count" => length(request["blocks"]),
            "exact_cyclotomic_block_count" => cyclotomic_block_count,
            "exact_cyclotomic_gauss_only_block_count" =>
                cyclotomic_gauss_only_block_count,
            "complete_qqbar_fallback_block_count" =>
                qqbar_fallback_block_count,
            "cyclotomic_projection_enabled" =>
                cyclotomic_projection_enabled,
            "numerical_tolerance_used" => false,
            "equation_omission_used" => false,
            "rank_or_record_cap_used" => false,
        ),
        "source_truth_authority" => false,
        "categorifiability_authority" => false,
        "reproduction_authority" => false,
        "mapping_authority" => false,
        "external_error_authority" => false,
        "record_disposition_authority" => false,
        "admission_authority" => false,
        "release_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
        "novelty_authority" => false,
        "census_authority" => false,
        "union_authority" => false,
    )
end

execute(request) = execute_with_projection_policy(
    request; cyclotomic_projection_enabled=true)

function wire_result(raw)
    try
        request = JSON.parse(raw)
        return execute(request)
    catch error
        if error isa IndependentValidityRejected ||
                error isa IndependentFPRejected ||
                error isa AnyonWikiSL2ExactIndependent.IndependentRejected
            return Dict(
                "schema" => RESULT_SCHEMA,
                "status" => "REJECTED",
                "message" => sprint(showerror, error),
            )
        end
        rethrow()
    end
end

function main()
    if ARGS == ["--stream"]
        for raw in eachline(stdin)
            println(JSON.json(wire_result(raw)))
            flush(stdout)
        end
        return
    end
    isempty(ARGS) || error("unsupported independent validity kernel mode")
    println(JSON.json(wire_result(read(stdin, String))))
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main()
