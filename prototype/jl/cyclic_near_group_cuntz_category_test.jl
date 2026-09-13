#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

using .Solve
using .CyclicNearGroupCuntzCategory
using SHA
import Nemo
import JSON

const Cuntz = CyclicNearGroupCuntzCategory

# Independent finite matrix-unit expansion; production contracts full sibling
# families instead. No full-word cache remains in the constructor.
function control_words(alphabet, depth)
    words = Cuntz._Word[()]
    for _ in 1:depth
        words = Cuntz._Word[(prefix..., token) for prefix in words for token in 1:alphabet]
    end
    words
end

function control_expansion(raw, alphabet, degree)
    selected = [(key, value) for (key,value) in raw
                if length(key[1])-length(key[2]) == degree]
    isempty(selected) && return empty(raw)
    target = maximum(length(key[1]) for (key, _) in selected)
    result = empty(raw)
    for ((left,right), value) in selected
        for suffix in control_words(alphabet, target-length(left))
            Cuntz._insert!(result, ((left...,suffix...), (right...,suffix...)), value)
        end
    end
    result
end

# All 177,390 coefficient vectors in four complete bounded word domains,
# including off-diagonal and nonzero-degree elements, not only known zeros.
for (alphabet, degree) in ((2,0), (2,1), (2,-1), (3,0))
    coordinates = Cuntz._Monomial[]
    for depth in 0:1
        append!(coordinates, [(l,r)
            for l in control_words(alphabet,depth+max(degree,0))
            for r in control_words(alphabet,depth+max(-degree,0))])
    end
    for encoded in 0:(3^length(coordinates)-1)
        raw, rest = Dict{Cuntz._Monomial,Int}(), encoded
        for key in coordinates
            rest, digit = divrem(rest,3)
            digit == 1 || (raw[key] = digit-1)
        end
        expanded = control_expansion(raw, alphabet, degree)
        compact = Cuntz._compact_cuntz_terms(raw, alphabet)
        isempty(expanded) == isempty(compact.terms) || error("Cuntz zero decisions differ")
        difference = copy(raw)
        for (key,id) in compact.terms
            Cuntz._insert!(difference, key, -compact.values[id])
        end
        isempty(control_expansion(difference, alphabet, degree)) ||
            error("compact Cuntz quotient changed the whole element")
        scalar = isempty(expanded) || (degree == 0 &&
            length(expanded) == alphabet^length(first(keys(expanded))[1]) &&
            all(l == r && value == first(values(expanded))
                for ((l,r),value) in expanded))
        actual = try
            (:scalar, Cuntz._scalar_value_terms(raw, alphabet, 0))
        catch error
            occursin("not scalar", sprint(showerror,error)) ||
                occursin("not a scalar identity", sprint(showerror,error)) || rethrow()
            (:nonscalar, 0)
        end
        expected = scalar ? (:scalar, isempty(expanded) ? 0 : first(values(expanded))) :
                            (:nonscalar, 0)
        actual == expected || error("Cuntz scalar value decisions differ")
    end
end

function rejected_with(builder, fragment)
    try
        builder()
        false
    catch error
        occursin(fragment, sprint(showerror, error))
    end
end

let
    words = [Cuntz._generator(1), Cuntz._generator(2)]
    left_paths = [(0, index, 1, words[index]) for index in 1:2]
    weight = inv(sqrt(Cuntz.Q(2)))
    right = [Cuntz._scale(weight, Cuntz._add(words...)),
             Cuntz._scale(weight, Cuntz._subtract(words...))]
    pair_events = Tuple{Int,Int}[]
    Cuntz._multiply(right...; pair_advance=(completed, total) ->
        push!(pair_events, (completed, total))).terms ==
        Cuntz._multiply(right...).terms || error("product observation changed exact terms")
    pair_events == [(0, 4), (4, 4)] || error("examined word-pair denominator changed")
    action_events = Any[]
    action_input = Cuntz._rank_one((1,), (2,))
    Cuntz._apply_images(action_input, right;
        advance=coordinate -> push!(action_events, coordinate)).terms ==
        Cuntz._apply_images(action_input, right).terms ||
        error("rho action observation changed exact terms")
    length(action_events) == 3 && action_events[end][end-2:end] ==
        (4, "total_word_pairs", 4) || error("rho action lost internal pair progress")
    span = Cuntz._pure_word_span(left_paths, right)
    context = (alphabet_size=2,)
    adjoints = Cuntz._star.(right)
    for index in 1:2
        events = Any[]
        reference = Cuntz._path_coordinates(context, right, adjoints, words[index],
            _ -> nothing, ("control", index))
        actual = Cuntz._path_coordinates(context, right, adjoints, words[index],
            coordinate -> push!(events, coordinate), ("control", index);
            orthonormal_word_span=span)
        actual == reference && length(events) == 3 ||
            error("pure-word coordinates or complete path replay changed")
        last(events)[end] == "PATH_REPLAY_DERIVED_FROM_ORTHONORMAL_SPAN" ||
            error("derived path replay was reported as explicit multiplication")
    end
    # Span is not an orthogonality certificate. Such a perturbed family
    # violates the upstream premise and the explicit generic replay rejects it.
    changed = [Cuntz._scale(Cuntz.Q(2), right[1]), right[2]]
    rejected_with(() -> Cuntz._path_coordinates(context, changed,
        Cuntz._star.(changed), words[1], _ -> nothing, ("control", 1)),
        "do not span") || error("nonorthonormal path family passed full replay")
    rejected_with(() -> Cuntz._path_coordinates(context, right, adjoints,
        Cuntz._generator(3), _ -> nothing, ("control", 1);
        orthonormal_word_span=span), "changed") ||
        error("out-of-span coordinate request was accepted")
    rejected_with(() -> Cuntz._pure_word_span(left_paths, right[1:1]),
        "dimensions differ") || error("rectangular path family was accepted")
    rejected_with(() -> Cuntz._pure_word_span([left_paths[1], left_paths[1]], right),
        "not prefix-free") || error("repeated left path was accepted")
    overlapping = [left_paths[1], (0, 2, 1, Cuntz._rank_one((1, 1), ()))]
    rejected_with(() -> Cuntz._pure_word_span(overlapping, right), "not prefix-free") ||
        error("overlapping pure-word paths were accepted")
    outside = [right[1], Cuntz._generator(3)]
    rejected_with(() -> Cuntz._pure_word_span(left_paths, outside), "outside") ||
        error("an incomplete pure-word span was accepted")
end

alphabet_size = 6
generators = [Cuntz._generator(token) for token in 1:alphabet_size]
for left in 1:alphabet_size, right in 1:alphabet_size
    value = Cuntz._scalar_value(
        Cuntz._multiply(Cuntz._star(generators[left]), generators[right]),
        alphabet_size)
    value == (left == right ? Cuntz.Q(1) : Cuntz.Q(0)) ||
        error("Cuntz generator orthogonality changed")
end
range_sum = Cuntz._sum_elements(
    Cuntz._multiply(generator, Cuntz._star(generator))
    for generator in generators)
Cuntz._iszero_element(
    Cuntz._subtract(range_sum, Cuntz._one_element()), alphabet_size) ||
    error("complete Cuntz range sum changed")
partial_range_sum = Cuntz._sum_elements(
    Cuntz._multiply(generator, Cuntz._star(generator))
    for generator in generators[1:end - 1])
!Cuntz._iszero_element(
    Cuntz._subtract(partial_range_sum, Cuntz._one_element()),
    alphabet_size) || error("incomplete Cuntz range sum was accepted")

first_prefix = Cuntz._multiply(
    Cuntz._rank_one((1, 2), (3,)),
    Cuntz._rank_one((3, 4), (5,)))
Cuntz._iszero_element(Cuntz._subtract(
    first_prefix, Cuntz._rank_one((1, 2, 4), (5,))),
    alphabet_size) || error("Cuntz right-prefix reduction changed")
second_prefix = Cuntz._multiply(
    Cuntz._rank_one((1,), (2, 3)),
    Cuntz._rank_one((2,), (4,)))
Cuntz._iszero_element(Cuntz._subtract(
    second_prefix, Cuntz._rank_one((1,), (4, 3))),
    alphabet_size) || error("Cuntz left-prefix reduction changed")

matrix_unit = Cuntz._sum_elements([
    Cuntz._rank_one((2,), (1,), Cuntz.Q(1)),
    Cuntz._rank_one((3,), (2,), sqrt(Cuntz.Q(-1))),
    Cuntz._rank_one((1,), (3,), -Cuntz.Q(1)),
])
matrix_action = Cuntz._matrix_unit_action(matrix_unit, 3)
matrix_unit_adjoint = Cuntz._star(matrix_unit)
matrix_words = [(), ((i,) for i in 1:3)...,
                ((i, j) for i in 1:3 for j in 1:3)...]
for left in matrix_words, right in matrix_words
    element = Cuntz._rank_one(left, right, sqrt(Cuntz.Q(2)))
    original_terms = deepcopy(element.terms)
    generic = Cuntz._multiply(
        Cuntz._multiply(matrix_unit, element), matrix_unit_adjoint)
    mapped = Cuntz._conjugate_matrix_unit_terms(element, matrix_action)
    Cuntz._assert_equal(generic, mapped, 3, "matrix-unit conjugation differs") ||
        error("matrix-unit conjugation changed an empty/prefix word")
    element.terms == original_terms ||
        error("matrix-unit conjugation mutated its input")
end
matrix_range_zero = Cuntz._subtract(
    Cuntz._sum_elements(Cuntz._rank_one((i,), (i,)) for i in 1:3),
    Cuntz._one_element())
isempty(Cuntz._conjugate_matrix_unit_terms(
    matrix_range_zero, matrix_action)) ||
    error("matrix-unit range expansion failed to combine cancellations")
isempty(Cuntz._conjugate_matrix_unit_terms(
    Cuntz._zero_element(), matrix_action)) ||
    error("matrix-unit conjugation changed zero")
for malformed in (
        Cuntz._one_element(),
        Cuntz._rank_one((1,), (1,)),
        Cuntz._sum_elements([
            Cuntz._rank_one((1,), (1,)),
            Cuntz._rank_one((2,), (1,))]),
        Cuntz._sum_elements([
            Cuntz._rank_one((1,), (1,)),
            Cuntz._rank_one((1,), (2,))]),
        Cuntz._sum_elements([
            Cuntz._rank_one((1,), (1,)),
            Cuntz._rank_one((3,), (2,))]),
        Cuntz._sum_elements([
            Cuntz._rank_one((1,), (0,)),
            Cuntz._rank_one((2,), (2,))]),
        Cuntz._sum_elements([
            Cuntz._rank_one((1, 1), (1,)),
            Cuntz._rank_one((2,), (2,))]),
        Cuntz._sum_elements([
            Cuntz._rank_one((), (1,)),
            Cuntz._rank_one((2,), (2,))]),
        Cuntz._sum_elements([
            Cuntz._rank_one((1,), (1,), Cuntz.Q(2)),
            Cuntz._rank_one((2,), (2,))]))
    rejected_with(() -> Cuntz._matrix_unit_action(malformed, 2),
        "matrix-unit action") || error("malformed matrix unit was accepted")
end
rejected_with(() -> Cuntz._matrix_unit_action(Cuntz._zero_element(), 0),
    "matrix-unit action") || error("empty matrix-unit alphabet was accepted")
matrix_observations = Any[]
matrix_batch = Cuntz._sum_elements(
    Cuntz._rank_one(word, (1,)) for word in control_words(3, 4))
matrix_replay = Cuntz._conjugate_matrix_unit_terms(
    matrix_batch, matrix_action;
    advance=function(coordinate; observe_only=false, periodic_only=false)
        observe_only && periodic_only ||
            error("matrix-unit observations changed scientific counting")
        push!(matrix_observations, coordinate)
    end)
[coordinate[3] for coordinate in matrix_observations] == [64, 81] ||
    error("matrix-unit input-term observations changed")
Cuntz._run_counted_progress_stage(
        _event -> error("broken observer"), "MATRIX_UNIT_CONTROL", 1;
        minimum_interval_ns=0, maximum_interval_ns=0) do advance
    replay = Cuntz._conjugate_matrix_unit_terms(
        matrix_batch, matrix_action; advance=advance)
    replay == matrix_replay ||
        error("matrix-unit observer failure changed exact output")
    advance(("CONTROL_RETURNED",))
end

batch_source = Cuntz._sum_elements(
    Cuntz._rank_one(word, ()) for word in control_words(2, 6))
grouped_batch_observations = Int[]
grouped_batch_stages = Any[]
grouped_batch_replay = Cuntz._multiply_grouped_exact(
    batch_source, Cuntz._one_element();
    matched_contribution_advance=
        count -> push!(grouped_batch_observations, count),
    grouped_stage_advance=
        coordinate -> push!(grouped_batch_stages, coordinate))
grouped_batch_observations == [64] ||
    error("grouped Cuntz matched-contribution observation changed")
Cuntz._iszero_element(
    Cuntz._subtract(grouped_batch_replay, batch_source), 2) ||
    error("grouped Cuntz multiplication changed exact output")
last(grouped_batch_stages) == (
    "GROUPED_EXACT_MULTIPLY_RETURNED",
    "matched_contributions", 64,
    "unique_operand_coefficients", 1,
    "unique_operand_pairs", 1,
    "unique_signatures", 1,
    "output_keys", 64,
    "retained_output_keys", 64) ||
    error("grouped Cuntz multiplication accounting changed")

sqrt_two = sqrt(Cuntz.Q(2))
cancelling_left = Cuntz._sum_elements([
    Cuntz._rank_one((1,), (2,), sqrt_two),
    Cuntz._rank_one((1,), (4,), Cuntz.Q(1)),
])
cancelling_right = Cuntz._sum_elements([
    Cuntz._rank_one((2,), (3,), Cuntz.Q(1)),
    Cuntz._rank_one((4,), (3,), -sqrt_two),
])
cancelling_baseline = Cuntz._multiply(
    cancelling_left, cancelling_right)
cancelling_grouped = Cuntz._multiply_grouped_exact(
    cancelling_left, cancelling_right)
isempty(cancelling_baseline.terms) && isempty(cancelling_grouped.terms) ||
    error("grouped Cuntz multiplication changed exact cancellation")

_, field_x = Nemo.polynomial_ring(Nemo.QQ, "field_x")
field, field_sqrt_two = Nemo.number_field(
    field_x^2 - 2, "field_sqrt_two"; cached=false)
field_zero = field(0)
field_coordinates = Dict{Cuntz.Exact,typeof(field_zero)}(
    Cuntz.Q(1) => field(1),
    sqrt_two => field_sqrt_two,
    -sqrt_two => -field_sqrt_two,
)
field_cancellation = Cuntz._multiply_grouped_coefficients(
    cancelling_left, cancelling_right;
    coefficient_image=value -> field_coordinates[value],
    zero_value=field_zero)
isempty(field_cancellation) ||
    error("number-field grouped Cuntz cancellation changed")
field_generator_product = Cuntz._multiply_grouped_coefficients(
    Cuntz._star(generators[1]), generators[1];
    coefficient_image=value -> field_coordinates[value],
    zero_value=field_zero)
Cuntz._scalar_value_terms(
    field_generator_product, alphabet_size, field_zero) == field(1) ||
    error("number-field grouped Cuntz scalar changed")

stream_signatures = [
    ((1, 1, 2), (2, 2, 1)),
    ((1, 2, 1), (1, 3, 1)),
    ((2, 2, 1), (2, 3, 2)),
    ((1, 1, 4), (2, 2, 1)),
]
stream_words = [((ordinal,), (ordinal,)) for ordinal in 1:4]
stream_grouped = (
    coefficients=[Cuntz.Q(1), sqrt_two, -sqrt_two],
    ordered_pairs=[(1, 1), (1, 2), (1, 3), (2, 2), (2, 3)],
    ordered_signatures=stream_signatures,
    signatures=Dict(
        signature => [word]
        for (signature, word) in zip(stream_signatures, stream_words)),
)
stream_events = Any[]
stream_compact = Cuntz._stream_compact_coefficient_signatures(
    stream_grouped;
    coefficient_image=value -> field_coordinates[value],
    zero_value=field_zero,
    grouped_stage_advance=coordinate -> push!(stream_events, coordinate))
stream_direct_values = map(stream_signatures) do signature
    value = field_zero
    for (left_id, right_id, multiplicity) in signature
        value += multiplicity *
            field_coordinates[stream_grouped.coefficients[left_id]] *
            field_coordinates[stream_grouped.coefficients[right_id]]
    end
    value
end
for (word, direct_value) in zip(stream_words, stream_direct_values)
    if iszero(direct_value)
        !haskey(stream_compact.terms, word) ||
            error("streamed compact signature retained an exact zero")
    else
        haskey(stream_compact.terms, word) &&
            stream_compact.values[stream_compact.terms[word]] == direct_value ||
            error("streamed compact signature changed an exact value")
    end
end
stream_compact.signature_entries == 8 ||
    error("streamed compact signature-entry denominator changed")
stream_returned_events = [
    event for event in stream_events
    if event[1] == "UNIQUE_COEFFICIENT_SIGNATURE_RETURNED"]
[event[2] for event in stream_returned_events] == collect(1:4) &&
    [event[8] for event in stream_returned_events] == [2, 4, 6, 8] &&
    all(event -> event[10] == 8, stream_returned_events) ||
    error("streamed compact signature progress accounting changed")
all(event -> event[1] != "ACTIVE_UNIQUE_COEFFICIENT_PRODUCT", stream_events) ||
    error("streamed compact path retained a product-table stage")
rejected_with(
    () -> Cuntz._stream_compact_coefficient_signatures(
        (; stream_grouped...,
         ordered_pairs=stream_grouped.ordered_pairs[1:end - 1]);
        coefficient_image=value -> field_coordinates[value],
        zero_value=field_zero),
    "pair accounting changed") ||
    error("streamed compact path accepted an incomplete pair plan")
rejected_with(
    () -> Cuntz._stream_compact_coefficient_signatures(
        (; stream_grouped...,
         ordered_signatures=[((1, 1, 0),)],
         signatures=Dict(((1, 1, 0),) => [stream_words[1]]));
        coefficient_image=value -> field_coordinates[value],
        zero_value=field_zero),
    "multiplicity changed") ||
    error("streamed compact path accepted nonpositive multiplicity")
perturbed_signature = ((1, 1, 5), (2, 2, 1))
perturbed_compact = Cuntz._stream_compact_coefficient_signatures(
    (; stream_grouped...,
     ordered_signatures=[perturbed_signature],
     signatures=Dict(perturbed_signature => [stream_words[1]]));
    coefficient_image=value -> field_coordinates[value],
    zero_value=field_zero)
perturbed_compact.values[perturbed_compact.terms[stream_words[1]]] !=
    stream_direct_values[1] ||
    error("streamed compact path ignored a multiplicity perturbation")

field_compact_stages = Any[]
Cuntz._scalar_value_grouped_coefficients(
    ((Cuntz._star(generators[1]), generators[1]),), alphabet_size;
    coefficient_image=value -> field_coordinates[value],
    zero_value=field_zero,
    grouped_stage_advance=
        coordinate -> push!(field_compact_stages, coordinate)) == field(1) ||
    error("compact number-field grouped Cuntz scalar changed")
last(field_compact_stages) == (
    "GROUPED_EXACT_QUOTIENT_REDUCTION_RETURNED",
    "initial_nonzero_output_keys", 1,
    "reduction_rounds", 0,
    "collapsed_families", 0,
    "retained_keys", 1,
    "retained_degrees", (0,)) ||
    error("compact grouped Cuntz terminal accounting changed")

global_products = (
    (Cuntz._star(generators[1]), generators[1]),
    (Cuntz._star(generators[2]), generators[2]),
    (Cuntz._scale(Cuntz.Q(-1), Cuntz._star(generators[1])),
     generators[1]),
)
global_materialized = Cuntz._sum_elements(
    Cuntz._multiply_grouped_exact(left, right)
    for (left, right) in global_products)
global_product_stages = Any[]
global_compact = Cuntz._scalar_value_grouped_coefficients(
    global_products, alphabet_size;
    product_stage_advance=stage -> push!(global_product_stages, stage))
global_compact == Cuntz._scalar_value(global_materialized, alphabet_size) ==
    Cuntz.Q(1) ||
    error("compact global product aggregation changed exact scalar")
length(global_product_stages) == 6 &&
    [stage.state for stage in global_product_stages] ==
        ["STARTED", "RETURNED", "STARTED", "RETURNED",
         "STARTED", "RETURNED"] &&
    [stage.matched_contributions
     for stage in global_product_stages if stage.state == "RETURNED"] ==
        [1, 1, 1] &&
    [stage.accumulated_output_keys for stage in global_product_stages] ==
        [0, 1, 1, 1, 1, 1] ||
    error("compact global product-boundary accounting changed")

depth_two_identity = Cuntz._sum_elements(
    Cuntz._rank_one((left, right), (left, right))
    for left in 1:alphabet_size, right in 1:alphabet_size)
Cuntz._scalar_value(depth_two_identity, alphabet_size) == Cuntz.Q(1) ||
    error("sparse fixed-depth scalar identity recognition changed")
Cuntz._scalar_value_grouped_coefficients(
    ((depth_two_identity, Cuntz._one_element()),), alphabet_size) ==
    Cuntz.Q(1) ||
    error("compact fixed-depth scalar identity recognition changed")
parent_cancellation = Cuntz._subtract(
    Cuntz._one_element(),
    Cuntz._sum_elements(
        Cuntz._rank_one((token,), (token,))
        for token in 1:alphabet_size))
Cuntz._scalar_value_grouped_coefficients(
    ((parent_cancellation, Cuntz._one_element()),), alphabet_size) ==
    Cuntz._scalar_value(parent_cancellation, alphabet_size) == Cuntz.Q(0) ||
    error("compact sibling-to-parent coefficient addition changed")
let
    # Mathematical equality must not depend on a backend's hash method.
    # Exercise the actual nested relative type and explicit duplicate IDs,
    # so the control remains useful if the dependency later fixes hashing.
    tower = field
    for radicand in (3, 5)
        P, x = Nemo.polynomial_ring(tower, "x")
        tower, root = Nemo.number_field(x^2-radicand, "r$radicand"; cached=false)
        coefficients = [tower(1), root^2-(radicand-1), tower(-1)]
        coefficients[1] == coefficients[2] || error("tower equality control changed")
        for cancel_parent in (false, true)
            terms = Dict{Cuntz._Monomial,Int}(((1,), (1,))=>1, ((2,), (2,))=>2)
            cancel_parent && (terms[((), ())] = 3)
            original = Dict(key=>coefficients[id] for (key,id) in terms)
            ids = Dict(value=>i for (i,value) in enumerate(coefficients))
            values = copy(coefficients)
            Cuntz._reduce_compact_cuntz_terms!(terms, values, ids, 2)
            expected = Cuntz._scalar_value_terms(original, 2, tower(0))
            (cancel_parent ? isempty(terms) && iszero(expected) :
                length(terms)==1 && haskey(terms,((),())) &&
                    values[terms[((),())]]==expected==tower(1)) ||
                error("compact Cuntz equality depended on coefficient IDs")
        end
        unequal = [tower(1), root]
        terms = Dict{Cuntz._Monomial,Int}(((1,), (1,))=>1, ((2,), (2,))=>2)
        Cuntz._reduce_compact_cuntz_terms!(terms, unequal,
            Dict(value=>i for (i,value) in enumerate(unequal)), 2)
        length(terms)==2 && !haskey(terms,((),())) ||
            error("compact Cuntz reduction identified unequal tower values")
        rejected_with(() -> Cuntz._scalar_value_terms(
            Dict(key=>unequal[id] for (key,id) in terms), 2, tower(0)),
            "not a scalar identity") || error("unequal tower control was accepted")
    end
end
incomplete_depth_two_identity = Cuntz._subtract(
    depth_two_identity, Cuntz._rank_one((1, 1), (1, 1)))
rejected_with(
    () -> Cuntz._scalar_value(incomplete_depth_two_identity, alphabet_size),
    "not a scalar identity") ||
    error("incomplete fixed-depth scalar identity was accepted")
rejected_with(
    () -> Cuntz._scalar_value_grouped_coefficients(
        ((incomplete_depth_two_identity, Cuntz._one_element()),),
        alphabet_size),
    "not a scalar identity") ||
    error("compact scalar check accepted altered contribution data")
off_diagonal_depth_two = Cuntz._add(
    depth_two_identity, Cuntz._rank_one((1, 1), (1, 2)))
rejected_with(
    () -> Cuntz._scalar_value(off_diagonal_depth_two, alphabet_size),
    "not a scalar identity") ||
    error("off-diagonal fixed-depth scalar identity was accepted")
rejected_with(
    () -> Cuntz._scalar_value_grouped_coefficients(
        ((Cuntz._rank_one((1,), ()), Cuntz._one_element()),),
        alphabet_size),
    "not scalar") ||
    error("compact scalar check accepted a nonzero Cuntz degree")

function entry_counts(category)
    (
        length(category.fusion),
        sum((length(block) for block in values(category.F)); init=0),
        sum((length(block) for block in values(category.R)); init=0),
    )
end

function expected_f_count(category)
    labels = category.labels
    nonunit = [label for label in labels if label != category.unit]
    Nv(a, b, c) = get(category.fusion, (a, b, c), 0)
    sum(
        Nv(a, b, e) * Nv(e, c, d) *
        Nv(b, c, f) * Nv(a, f, d)
        for a in nonunit, b in nonunit, c in nonunit,
            d in labels, e in labels, f in labels)
end

counted_progress = Any[]
counted_value = Cuntz._run_counted_progress_stage(
        event -> push!(counted_progress, event),
        "COUNTED_PROGRESS_CONTROL", 5;
        target_reports=2, minimum_interval_ns=0) do advance
    for coordinate in 1:5
        advance((coordinate,))
    end
    :counted_value
end
counted_value == :counted_value ||
    error("counted progress changed the builder result")
all(event.observation_paced == (event.state == "OBSERVED")
    for event in counted_progress) || error("counted pacing ownership changed")
broken_output = Cuntz._run_counted_progress_stage(
        _ -> error("unavailable output"), "BROKEN_PACED_OUTPUT", 2;
        minimum_interval_ns=0) do advance
    advance((1,))
    advance((2,))
    :unchanged_result
end
broken_output == :unchanged_result || error("output failure changed counted work")
[(event.state, event.completed, event.total, event.coordinate)
 for event in counted_progress] == [
    ("STARTED", 0, 5, nothing),
    ("OBSERVED", 3, 5, (3,)),
    ("RETURNED", 5, 5, nothing),
] || error("counted progress observation boundary changed")

active_progress = Any[]
Cuntz._run_counted_progress_stage(
        event -> push!(active_progress, event),
        "COUNTED_PROGRESS_ACTIVE_CONTROL", 2;
        target_reports=24, minimum_interval_ns=0) do advance
    advance(("first-work-unit",); observe_only=true)
    advance((1,))
    advance(("second-work-unit",); observe_only=true)
    advance((2,))
end
[(event.state, event.completed, event.total, event.coordinate)
 for event in active_progress] == [
    ("STARTED", 0, 2, nothing),
    ("PROGRESS", 0, 2, ("first-work-unit",)),
    ("OBSERVED", 1, 2, (1,)),
    ("PROGRESS", 1, 2, ("second-work-unit",)),
    ("RETURNED", 2, 2, nothing),
] || error("counted active-coordinate observation changed the denominator")

periodic_clock_values = UInt64[0, 10, 60, 70, 80]
periodic_clock_index = Ref(0)
periodic_clock = function()
    periodic_clock_index[] += 1
    periodic_clock_values[periodic_clock_index[]]
end
periodic_progress = Any[]
Cuntz._run_counted_progress_stage(
        event -> push!(periodic_progress, event),
        "COUNTED_PROGRESS_PERIODIC_CONTROL", 1;
        minimum_interval_ns=60, maximum_interval_ns=240,
        clock_ns=periodic_clock) do advance
    advance(("inner", 0); observe_only=true, periodic_only=true)
    advance(("inner", 64); observe_only=true, periodic_only=true)
    advance((1,))
end
[(event.state, event.completed, event.elapsed_nanoseconds, event.coordinate)
 for event in periodic_progress] == [
    ("STARTED", 0, 0, nothing),
    ("OBSERVED", 0, 60, ("inner", 64)),
    ("RETURNED", 1, 80, nothing),
] || error("counted periodic inner observation changed")

# Exercise the actual composition, not each pacer in isolation. Raw events
# from other producers still need the output pacer; counted Cuntz events do not.
mktemp() do _path, io
    clock = Ref(UInt64(0))
    ticks = [60, 180, 420, 900, 1800, 2700, 3600, 4500, 5400, 6300]
    callback = ScientificExactVerifierProgress._verifier_progress_callback(
        "test", "COUNTED_COMPOSITION", "unit"; clock=() -> clock[])
    internal = Int[]
    forward = event -> begin
        event.state == "OBSERVED" && push!(internal, event.elapsed_nanoseconds)
        callback(event)
    end
    value = redirect_stderr(io) do
        result = Cuntz._run_counted_progress_stage(forward, "PACED", length(ticks);
                clock_ns=() -> clock[]) do advance
            for tick in ticks
                clock[] = UInt64(tick) * 1_000_000_000
                advance(("inner", tick); observe_only=true, periodic_only=true)
                advance(("complete", tick))
            end
            :unchanged_result
        end
        # A raw event in the same callback still takes the output-owned route.
        for (state, count) in (("STARTED", 0), ("OBSERVED", 1), ("RETURNED", 2))
            Cuntz._emit_progress(callback, "RAW", state, count, 2, clock[];
                observed_ns=clock[])
        end
        rejected_with(() -> Cuntz._run_counted_progress_stage(
                forward, "PACED_FAILURE", 2; clock_ns=() -> clock[]) do advance
            advance(("partial",))
        end, "work denominator was not completed") ||
            error("composed output accepted an incomplete work denominator")
        result
    end
    value == :unchanged_result || error("composed observer changed the result")
    seekstart(io)
    documents = [JSON.parse(line[length("AUTOTQFT_PROGRESS ") + 1:end])
                 for line in eachline(io)]
    internal == ticks .* 1_000_000_000 == [d["elapsed_nanoseconds"]
        for d in documents if d["state"] == "OBSERVED"] ||
        error("output pacer discarded an already-paced observation")
    all(!haskey(d, "observation_paced") for d in documents) ||
        error("internal pacing hint leaked into the wire format")
    completed = only(d for d in documents
        if d["phase"] == "PACED" && d["state"] == "RETURNED")
    completed["unit_count"] == length(ticks) ||
        error("composed pacing changed the work denominator")
    [d["state"] for d in documents if d["phase"] == "RAW"] ==
        ["STARTED", "RETURNED"] || error("raw observations lost output pacing")
    documents[end]["state"] == "FAILED" &&
        occursin("completed=1/2", documents[end]["message"]) ||
        error("composed output suppressed the partial failure")
end

rejected_with(
    () -> Cuntz._run_counted_progress_stage(
            _event -> nothing, "COUNTED_PROGRESS_PERIODIC_MISUSE", 1;
            minimum_interval_ns=0) do advance
        advance(("invalid",); periodic_only=true)
    end,
    "must be non-counting") ||
    error("counted periodic observation was allowed to change the denominator")

wall_clock_values = UInt64[
    0, 10, 20, 30, 40, 60, 180, 190, 200, 210, 220, 230]
wall_clock_index = Ref(0)
wall_clock = function()
    wall_clock_index[] += 1
    wall_clock_values[wall_clock_index[]]
end
wall_progress = Any[]
Cuntz._run_counted_progress_stage(
        event -> push!(wall_progress, event),
        "COUNTED_PROGRESS_WALL_FALLBACK_CONTROL", 10;
        target_reports=2, minimum_interval_ns=60, maximum_interval_ns=240,
        clock_ns=wall_clock) do advance
    for coordinate in 1:10
        advance((coordinate,))
    end
end
[(event.state, event.completed, event.elapsed_nanoseconds)
 for event in wall_progress] == [
    ("STARTED", 0, 0),
    ("OBSERVED", 5, 60),
    ("OBSERVED", 6, 180),
    ("RETURNED", 10, 230),
] || error("counted progress wall-time fallback changed")
counted_failure_progress = Any[]
rejected_with(
    () -> Cuntz._run_counted_progress_stage(
            event -> push!(counted_failure_progress, event),
            "COUNTED_PROGRESS_FAILURE_CONTROL", 2;
            minimum_interval_ns=0) do advance
        advance((1,))
    end,
    "work denominator was not completed") ||
    error("incomplete counted progress denominator was accepted")
last(counted_failure_progress).state == "FAILED" &&
    last(counted_failure_progress).completed == 1 &&
    last(counted_failure_progress).coordinate == (1,) ||
    error("counted progress failure location changed")

primary_progress = Any[]
primary = construct_z3_plus_3_category(
    progress=event -> push!(primary_progress, event))
conjugate_category = construct_z3_plus_3_category(
    z3_plus_3_invariants(conjugate_system=true);
    category="Z3+3-Cuntz-exact-conjugate-gauge")

for orientation in (false, true)
    invariants = z3_plus_3_invariants(conjugate_system=orientation)
    context = Cuntz._build_context(
        invariants, (_args...; _kwargs...) -> nothing, nothing)
    alpha_events = Any[]
    alpha_replay = Cuntz._alpha_terms(context, 1, matrix_batch;
        advance=function(coordinate; observe_only=false, periodic_only=false)
            observe_only && periodic_only || error("alpha changed scientific counting")
            push!(alpha_events, coordinate)
        end)
    [row[3] for row in alpha_events] == [64, 81] || error("alpha term progress changed")
    Cuntz._run_counted_progress_stage(
            _ -> error("broken alpha observer"), "ALPHA_CONTROL", 1;
            minimum_interval_ns=0, maximum_interval_ns=0) do advance
        Cuntz._alpha_terms(context, 1, matrix_batch; advance=advance) == alpha_replay ||
            error("alpha observer failure changed exact output")
        advance(("CONTROL_RETURNED",))
    end
    alpha_controls = [Cuntz._one_element(), Cuntz._generator(4),
        Cuntz._star(Cuntz._generator(4)),
        Cuntz._rank_one((4, 5), (6,), sqrt(Cuntz.Q(2))),
        Cuntz._rank_one((4, 5, 6), (5, 4, 6), sqrt(Cuntz.Q(2))),
        Cuntz._rank_one((1, 5), (4, 2)),
        Cuntz._rank_one((1,), (4, 2))]
    for g in 0:2
        alpha_images = vcat(
            [Cuntz._generator(mod(index + g, 3) + 1) for index in 0:2],
            [Cuntz._scale(invariants.pairing[index + 1, g + 1],
                Cuntz._generator(4 + index)) for index in 0:2])
        for element in vcat(context.rho_images, alpha_controls)
            generic = Cuntz._apply_images(element, alpha_images)
            Cuntz._alpha_terms(context, g, element) == generic.terms ||
                error("combined alpha phase changed exact coefficients")
        end
    end
    for unitary in context.unitaries
        action = Cuntz._matrix_unit_action(unitary, context.alphabet_size)
        adjoint = Cuntz._star(unitary)
        for rho in context.rho_images
            generic = Cuntz._multiply(Cuntz._multiply(unitary, rho), adjoint)
            mapped = Cuntz._conjugate_matrix_unit_terms(rho, action)
            generic.terms == mapped ||
                error("Z3 matrix-unit conjugation changed exact coefficients")
        end
    end
end

primary.labels == ["g0", "g1", "g2", "rho"] ||
    error("Z3+3 label order changed")
primary.maximum_multiplicity == 3 ||
    error("Z3+3 maximum multiplicity changed")
get(primary.fusion, ("rho", "rho", "rho"), 0) == 3 ||
    error("Z3+3 rho multiplicity changed")
all(get(primary.fusion, ("rho", "rho", "g$g"), 0) == 1
    for g in 0:2) || error("Z3+3 invertible rho-square sector changed")
isempty(primary.R) || error("fusion-only Z3+3 unexpectedly gained R data")
entry_counts(primary) == entry_counts(conjugate_category) == (19, 263, 0) ||
    error("Z3+3 N/F/R coordinate denominator changed")
expected_f_count(primary) == expected_f_count(conjugate_category) == 263 ||
    error("Z3+3 complete F-coordinate denominator changed")
[(event.phase, event.state, event.completed, event.total)
 for event in primary_progress if event.state in ("STARTED", "RETURNED")] == [
    ("CUNTZ_INVARIANT_REPLAY", "STARTED", 0, 1),
    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", "STARTED", 0, 19),
    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", "RETURNED", 19, 19),
    ("CUNTZ_INVARIANT_REPLAY", "RETURNED", 1, 1),
    ("CUNTZ_ENDOMORPHISM_REPLAY", "STARTED", 0, 49),
    ("CUNTZ_ENDOMORPHISM_REPLAY", "RETURNED", 49, 49),
    ("CUNTZ_FUSION_BASIS", "STARTED", 0, 64),
    ("CUNTZ_FUSION_BASIS", "RETURNED", 64, 64),
    ("CUNTZ_FUSION_FAMILY_ORTHONORMALITY", "STARTED", 0, 51),
    ("CUNTZ_FUSION_FAMILY_ORTHONORMALITY", "RETURNED", 51, 51),
    ("CUNTZ_F_COMPILER", "STARTED", 0, 108),
    ("CUNTZ_F_EXACT_OPERATIONS", "STARTED", 0, 340),
    ("CUNTZ_F_EXACT_OPERATIONS", "RETURNED", 340, 340),
    ("CUNTZ_F_COMPILER", "RETURNED", 108, 108),
] || error("Z3+3 compiler progress boundary changed")
primary_exact_blocks = [
    event.coordinate for event in primary_progress
    if event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
        event.state == "PROGRESS"]
primary_exact_blocks == [
    ("SOURCE_CONSTANTS",),
    ("X_EQUATION_BLOCK", 0, "equation_count", 6),
    ("X_EQUATION_BLOCK", 1, "equation_count", 6),
    ("X_EQUATION_BLOCK", 2, "equation_count", 6),
] || error("Z3+3 exact residual active-block observations changed")
primary_active_endomorphism = [
    event.coordinate for event in primary_progress
    if event.phase == "CUNTZ_ENDOMORPHISM_REPLAY" &&
        event.state == "PROGRESS" &&
        event.coordinate isa Tuple &&
        !isempty(event.coordinate) &&
        event.coordinate[1] in (
            "ACTIVE_UNITARY_RELATION_BLOCK",
            "ACTIVE_RHO_IMAGE_CONSTRUCTION",
            "ACTIVE_RHO_ORTHOGONALITY_BLOCK",
            "ACTIVE_RHO_RANGE_SUM",
            "ACTIVE_RHO_COVARIANCE_BLOCK")]
primary_active_endomorphism == [
    ("ACTIVE_UNITARY_RELATION_BLOCK", "relation_checks", 15,
     "cached_unitary_adjoint_count", 3),
    ("ACTIVE_RHO_IMAGE_CONSTRUCTION", "image_count", 6,
     "cached_unitary_adjoint_count", 3),
    ("ACTIVE_RHO_ORTHOGONALITY_BLOCK", "pair_checks", 21,
     "cached_rho_adjoint_count", 6,
     "cached_unitary_adjoint_count", 3),
    ("ACTIVE_RHO_RANGE_SUM", "image_count", 6,
     "cached_rho_adjoint_count", 6),
    ("ACTIVE_RHO_COVARIANCE_BLOCK",
     "pair_checks", 6,
     "relation_checks", 12,
     "unitary_max_terms", 6,
     "rho_min_terms", 27,
     "rho_max_terms", 36),
] || error("Z3+3 active endomorphism observations changed")
primary_active_blocks = [
    event for event in primary_progress
    if event.phase == "CUNTZ_F_EXACT_OPERATIONS" &&
        event.state == "PROGRESS" &&
        length(event.coordinate) >= 5 &&
        event.coordinate[5] == "ACTIVE_HIGH_COST_BLOCK"]
length(primary_active_blocks) == 10 ||
    error("Z3+3 high-cost F-block observation count changed")
sort([event.coordinate[7] for event in primary_active_blocks]) ==
    vcat(fill(3, 9), [12]) ||
    error("Z3+3 high-cost F-block path dimensions changed")
all(
    event.coordinate[5] == "ACTIVE_HIGH_COST_BLOCK" &&
    event.coordinate[6] == "path_dimension" &&
    event.coordinate[8] == "exact_operations" &&
    event.coordinate[9] ==
        event.coordinate[7]^2 + event.coordinate[7] &&
    event.coordinate[10] == "derived_right_gram_entries" &&
    event.coordinate[11] == event.coordinate[7]^2
    for event in primary_active_blocks) ||
    error("Z3+3 high-cost F-block operation accounting changed")
primary_action_groups = [
    event for event in primary_progress
    if event.phase == "CUNTZ_F_EXACT_OPERATIONS" &&
        event.state == "PROGRESS" &&
        length(event.coordinate) >= 4 &&
        event.coordinate[4] == "ACTIVE_RIGHT_ACTION_GROUP"]
length(primary_action_groups) == 9 ||
    error("Z3+3 right-action group observation count changed")
sort([event.coordinate[6] for event in primary_action_groups]) ==
    vcat(fill(1, 8), [6]) ||
    error("Z3+3 right-action group accounting changed")
all(
    event.coordinate[5] == "object_action_count"
    for event in primary_action_groups) ||
    error("Z3+3 right-action group coordinate changed")
all(
    event.scientific_authority === false &&
    event.execution_authority === false &&
    event.resume_authority === false &&
    event.standalone_authority === false
    for event in primary_progress) ||
    error("Z3+3 compiler progress gained authority")

n1_delta = (Cuntz.Q(1) + sqrt(Cuntz.Q(5))) / Cuntz.Q(2)
n1_invariants = (
    order = 1,
    multiplicity = 1,
    delta = n1_delta,
    pairing = reshape(Cuntz.Exact[Cuntz.Q(1)], 1, 1),
    a = Cuntz.Exact[Cuntz.Q(1)],
    b = Cuntz.Exact[-inv(n1_delta)],
    c = Cuntz.Q(1),
    source_branch = "Z1+1-exact-generic-control",
)
validate_cyclic_near_group_invariants(n1_invariants)
n1_progress = Any[]
n1_category = construct_cyclic_near_group_category(
    n1_invariants; progress=event -> push!(n1_progress, event))
n1_image_events = Tuple{String,Int,Int}[]
n1_image_rows = Int[]
n1_image_occurrences = Ref(0)
n1_image_values = Set{Cuntz.Exact}()
n1_sqrt_delta = sqrt(n1_delta)
n1_sqrt_n = sqrt(Cuntz.Q(1))
n1_image = (
    invariants=n1_invariants,
    inverse_delta=inv(n1_delta),
    inverse_sqrt_delta=inv(n1_sqrt_delta),
    inverse_sqrt_n=inv(n1_sqrt_n),
    inverse_sqrt_n_sqrt_delta=inv(n1_sqrt_n * n1_sqrt_delta),
    conjugate_a_c=[conj(n1_invariants.a[1] * n1_invariants.c)],
    source=identity,
    register_source=_value -> nothing,
    register_derived=value -> push!(n1_image_values, value),
    source_lookup=identity,
    source_zero=Cuntz.Q(0),
    lookup=identity,
    zero=Cuntz.Q(0),
    advance=(state, ordinal, count) ->
        push!(n1_image_events, (state, ordinal, count)),
    finish=count -> (n1_image_occurrences[] = count),
    row_advance=(row, _count) -> push!(n1_image_rows, row),
)
n1_image_progress = Any[]
n1_image_category = Cuntz._construct_validated_cyclic_near_group_category(
    n1_invariants;
    coefficient_image=n1_image,
    progress=event -> push!(n1_image_progress, event))
n1_image_category.fusion == n1_category.fusion &&
    n1_image_category.F == n1_category.F ||
    error("generic coefficient image changed the Z1 category")
n1_image_events == [
    (state, ordinal, 2)
    for ordinal in 1:2 for state in ("STARTED", "RETURNED")] ||
    error("generic coefficient-image progress changed")
n1_image_occurrences[] > 0 && !isempty(n1_image_values) ||
    error("generic coefficient-image accounting is empty")
n1_image_rows == [1, 2] ||
    error("generic coefficient-image row progress changed")
n1_range_boundaries = [
    event.coordinate for event in n1_image_progress
    if event.phase == "CUNTZ_ENDOMORPHISM_REPLAY" &&
        event.state == "PROGRESS" && event.coordinate isa Tuple &&
        !isempty(event.coordinate) && event.coordinate[1] in (
            "ACTIVE_RHO_RANGE_PRODUCT_CONTRIBUTIONS",
            "RHO_RANGE_PRODUCT_CONTRIBUTIONS_RETURNED",
            "RHO_RANGE_GLOBAL_STAGE_RETURNED")]
[coordinate[1] for coordinate in n1_range_boundaries] == [
    "ACTIVE_RHO_RANGE_PRODUCT_CONTRIBUTIONS",
    "RHO_RANGE_PRODUCT_CONTRIBUTIONS_RETURNED",
    "ACTIVE_RHO_RANGE_PRODUCT_CONTRIBUTIONS",
    "RHO_RANGE_PRODUCT_CONTRIBUTIONS_RETURNED",
    "RHO_RANGE_GLOBAL_STAGE_RETURNED",
    "RHO_RANGE_GLOBAL_STAGE_RETURNED",
    "RHO_RANGE_GLOBAL_STAGE_RETURNED",
] || error("generic range progress boundaries changed")
[coordinate[2] for coordinate in n1_range_boundaries[1:4]] == [1, 1, 2, 2] ||
    error("generic range product ordinals changed")
[coordinate[2] for coordinate in n1_range_boundaries[5:7]] == [
    "GROUPED_EXACT_CLASSIFICATION_RETURNED",
    "GROUPED_EXACT_VALUE_INTERNING_RETURNED",
    "GROUPED_EXACT_QUOTIENT_REDUCTION_RETURNED",
] || error("generic range terminal stages changed")
n1_category.labels == ["g0", "rho"] ||
    error("generic Z1+1 label order changed")
entry_counts(n1_category) == (5, 5, 0) ||
    error("generic Z1+1 N/F/R denominator changed")
expected_f_count(n1_category) == 5 ||
    error("generic Z1+1 complete F-coordinate denominator changed")
[(event.phase, event.state, event.completed, event.total)
 for event in n1_progress if event.state in ("STARTED", "RETURNED")] == [
    ("CUNTZ_INVARIANT_REPLAY", "STARTED", 0, 1),
    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", "STARTED", 0, 5),
    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", "RETURNED", 5, 5),
    ("CUNTZ_INVARIANT_REPLAY", "RETURNED", 1, 1),
    ("CUNTZ_ENDOMORPHISM_REPLAY", "STARTED", 0, 7),
    ("CUNTZ_ENDOMORPHISM_REPLAY", "RETURNED", 7, 7),
    ("CUNTZ_FUSION_BASIS", "STARTED", 0, 8),
    ("CUNTZ_FUSION_BASIS", "RETURNED", 8, 8),
    ("CUNTZ_FUSION_FAMILY_ORTHONORMALITY", "STARTED", 0, 7),
    ("CUNTZ_FUSION_FAMILY_ORTHONORMALITY", "RETURNED", 7, 7),
    ("CUNTZ_F_COMPILER", "STARTED", 0, 2),
    ("CUNTZ_F_EXACT_OPERATIONS", "STARTED", 0, 8),
    ("CUNTZ_F_EXACT_OPERATIONS", "RETURNED", 8, 8),
    ("CUNTZ_F_COMPILER", "RETURNED", 2, 2),
] || error("generic progress denominators changed")
n1_active_endomorphism = [
    event.coordinate for event in n1_progress
    if event.phase == "CUNTZ_ENDOMORPHISM_REPLAY" &&
        event.state == "PROGRESS" &&
        event.coordinate isa Tuple &&
        !isempty(event.coordinate) &&
        event.coordinate[1] in (
            "ACTIVE_UNITARY_RELATION_BLOCK",
            "ACTIVE_RHO_IMAGE_CONSTRUCTION",
            "ACTIVE_RHO_ORTHOGONALITY_BLOCK",
            "ACTIVE_RHO_RANGE_SUM",
            "ACTIVE_RHO_COVARIANCE_BLOCK")]
n1_active_endomorphism == [
    ("ACTIVE_UNITARY_RELATION_BLOCK", "relation_checks", 3,
     "cached_unitary_adjoint_count", 1),
    ("ACTIVE_RHO_IMAGE_CONSTRUCTION", "image_count", 2,
     "cached_unitary_adjoint_count", 1),
    ("ACTIVE_RHO_ORTHOGONALITY_BLOCK", "pair_checks", 3,
     "cached_rho_adjoint_count", 2,
     "cached_unitary_adjoint_count", 1),
    ("ACTIVE_RHO_RANGE_SUM", "image_count", 2,
     "cached_rho_adjoint_count", 2),
    ("ACTIVE_RHO_COVARIANCE_BLOCK",
     "pair_checks", 0,
     "relation_checks", 0,
     "unitary_max_terms", 2,
     "rho_min_terms", 3,
     "rho_max_terms", 4),
] || error("generic active endomorphism observations changed")
for (events, generators, direct, covered) in (
        (primary_progress, (1,), 12, 36), (n1_progress, (), 0, 4))
    any(e.phase == "CUNTZ_ENDOMORPHISM_REPLAY" && e.state == "PROGRESS" &&
        e.coordinate == ("RHO_COVARIANCE_DERIVED_BY_GROUP_LAW",
            "group_generators", generators, "direct_relations", direct,
            "covered_relations", covered) for e in events) ||
        error("direct and group-law-derived covariance accounting were conflated")
end

n1_covariance_observations = Tuple{Any,Bool}[]
n1_context_count = Ref(0)
Cuntz._build_context(
        n1_invariants,
        function(coordinate;
                observe_only::Bool=false,
                periodic_only::Bool=false)
            if observe_only
                coordinate isa Tuple && !isempty(coordinate) &&
                    coordinate[1] == "ACTIVE_RHO_COVARIANCE_BLOCK" &&
                    push!(n1_covariance_observations,
                        (coordinate, periodic_only))
            else
                n1_context_count[] += 1
            end
            nothing
        end,
        _event -> nothing)
n1_context_count[] == 7 ||
    error("generic covariance observation changed the context denominator")
n1_covariance_observations == [(
    ("ACTIVE_RHO_COVARIANCE_BLOCK",
     "pair_checks", 0,
     "relation_checks", 0,
     "unitary_max_terms", 2,
     "rho_min_terms", 3,
     "rho_max_terms", 4), false)] ||
    error("generic covariance block observation changed")
n1_active_blocks = [
    event for event in n1_progress
    if event.phase == "CUNTZ_F_EXACT_OPERATIONS" &&
        event.state == "PROGRESS" &&
        length(event.coordinate) >= 5 &&
        event.coordinate[5] == "ACTIVE_HIGH_COST_BLOCK"]
length(n1_active_blocks) == 1 &&
    only(n1_active_blocks).coordinate[7] == 2 &&
    only(n1_active_blocks).coordinate[9] == 6 &&
    only(n1_active_blocks).coordinate[10] ==
        "derived_right_gram_entries" &&
    only(n1_active_blocks).coordinate[11] == 4 ||
    error("generic high-cost F-block observation changed")
n1_action_groups = [
    event for event in n1_progress
    if event.phase == "CUNTZ_F_EXACT_OPERATIONS" &&
        event.state == "PROGRESS" &&
        length(event.coordinate) >= 4 &&
        event.coordinate[4] == "ACTIVE_RIGHT_ACTION_GROUP"]
length(n1_action_groups) == 1 &&
    only(n1_action_groups).coordinate[6] == 2 ||
    error("generic right-action group observation changed")
rejected_with(
    () -> construct_z3_plus_3_category(n1_invariants),
    "requires order and multiplicity three") ||
    error("Z3+3 wrapper accepted a generic cyclic system")
floating_invariants = (; n1_invariants..., delta=Float64(n1_delta))
rejected_with(
    () -> validate_cyclic_near_group_invariants(floating_invariants),
    "not an exact QQBar value") ||
    error("inexact floating-point invariants were accepted")

invalid_invariants = z3_plus_3_invariants()
invalid_b = copy(invalid_invariants.b)
invalid_b[1] += 1
invalid_invariants = (; invalid_invariants..., b=invalid_b)
invalid_progress = Any[]
invalid_rejected = Ref(false)
try
    construct_z3_plus_3_category(
        invalid_invariants;
        progress=event -> push!(invalid_progress, event))
catch
    invalid_rejected[] = true
end
invalid_rejected[] || error("invalid Z3+3 invariants were accepted")
[(event.phase, event.state, event.completed, event.coordinate)
 for event in invalid_progress] == [
    ("CUNTZ_INVARIANT_REPLAY", "STARTED", 0, nothing),
    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", "STARTED", 0, nothing),
    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", "PROGRESS", 0, ("SOURCE_CONSTANTS",)),
    ("CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS", "FAILED", 1, ("B_ZERO", 0, -1)),
    ("CUNTZ_INVARIANT_REPLAY", "FAILED", 0, nothing),
] || error("invalid Z3+3 progress did not fail at the invariant boundary")

for (base, block) in primary.F
    conjugate_block = get(conjugate_category.F, base, nothing)
    conjugate_block === nothing && error("conjugate F block is absent")
    keys(conjugate_block) == keys(block) ||
        error("conjugate F coordinate support changed")
    all(conjugate_block[key] == conj(value)
        for (key, value) in block) ||
        error("conjugate F values changed")
end

mktempdir() do directory
    observations = String[]
    cases = (
        (
            name="primary",
            category=primary,
            exact_bytes=(
                20520,
                "fff1aa6b47943bc0c03e1e60d1c56d8b5a5c7b6bc36726b176069deebc4fe5bc"),
        ),
        (
            name="conjugate",
            category=conjugate_category,
            exact_bytes=(
                20530,
                "2689d2a3b82af7405ab34af482cc6433b5cb34b5679c088b764339862f2db351"),
        ),
    )
    for case in cases
        name = case.name
        category = case.category
        path = joinpath(directory, "$name.spec.json")
        serialization_events = Any[]
        Solve.emit_matrix_spec(
            category.labels, category.unit, category.fusion,
            category.F, path;
            rblocks=category.R,
            ring=category.ring,
            cat=category.category,
            coordinate_advance=coordinate -> push!(serialization_events, coordinate))
        expected_coordinate_count = sum(length, values(category.F)) +
            sum(length, values(category.R); init=0)
        length(serialization_events) == expected_coordinate_count + 1 ||
            error("$name serialization coordinate denominator changed")
        length(unique(serialization_events)) == length(serialization_events) ||
            error("$name serialization coordinate repeated")
        last(serialization_events) == ("DOCUMENT_WRITE",) ||
            error("$name serialization final write was not observed")
        uncached_F = Dict(join(vcat(collect(base), string.(collect(indices))), "|") =>
            Solve.Verify.Exact.serialize_qqbar(value)
            for (base, block) in category.F for (indices, value) in block)
        Solve.Verify.load_spec_document(path)["F"] == uncached_F ||
            error("$name exact coefficient encodings differ from uncached values")
        events = Any[]
        verdict = Solve.Verify.verify_fusion_category_v2(
            path; progress=event -> push!(events, event))
        verdict[1] == :PROVED ||
            error("$name Z3+3 failed the general matrix pentagon verifier")
        started = only(event for event in events
            if event.phase == "MATRIX_PENTAGON" && event.state == "STARTED")
        returned = only(event for event in events
            if event.phase == "MATRIX_PENTAGON" && event.state == "RETURNED")
        returned.completed == returned.total == started.total ||
            error("$name Z3+3 progress did not close")
        started.total == 5346 ||
            error("$name Z3+3 pentagon denominator changed")
        raw = read(path)
        (length(raw), bytes2hex(SHA.sha256(raw))) == case.exact_bytes ||
            error("$name Z3+3 canonical exact bytes changed")
        push!(observations,
            "$name:$(join(entry_counts(category), '/')):" *
            "$(length(raw)):$(bytes2hex(SHA.sha256(raw))):" *
            "$(started.total)")
    end

    replay_path = joinpath(directory, "primary-reemit.spec.json")
    Solve.emit_matrix_spec(
        primary.labels, primary.unit, primary.fusion,
        primary.F, replay_path;
        rblocks=primary.R,
        ring=primary.ring,
        cat=primary.category)
    read(replay_path) == read(joinpath(directory, "primary.spec.json")) ||
        error("Z3+3 canonical emission is not deterministic")

    mutated_F = deepcopy(primary.F)
    mutated_base = first(sort(collect(keys(mutated_F))))
    mutated_coordinate = first(sort(collect(keys(mutated_F[mutated_base]))))
    mutated_F[mutated_base][mutated_coordinate] += 1
    mutated_path = joinpath(directory, "mutated.spec.json")
    Solve.emit_matrix_spec(
        primary.labels, primary.unit, primary.fusion,
        mutated_F, mutated_path;
        rblocks=primary.R,
        ring=primary.ring,
        cat=primary.category)
    mutated_verdict = Solve.Verify.verify_fusion_category_v2(mutated_path)
    mutated_verdict[1] == :DISPROVED ||
        error("mutated Z3+3 F coordinate was not exactly disproved")

    n1_path = joinpath(directory, "z1-plus-1.spec.json")
    Solve.emit_matrix_spec(
        n1_category.labels, n1_category.unit, n1_category.fusion,
        n1_category.F, n1_path;
        rblocks=n1_category.R,
        ring=n1_category.ring,
        cat=n1_category.category)
    n1_verdict = Solve.Verify.verify_fusion_category_v2(n1_path)
    n1_verdict[1] == :PROVED ||
        error("generic Z1+1 failed the general matrix pentagon verifier")

    println(
        "cyclic_near_group_cuntz_category_test: PASS ",
        join(observations, " "))
end
