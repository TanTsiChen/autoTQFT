"""Exact fusion-only F construction for finite abelian `G+|G|` systems.

The low-dimensional Cuntz invariants are not F-symbols.  This module first
checks their exact source equations, reconstructs the Cuntz endomorphism, and
then computes the complete associator from orthonormal fusion-path
intertwiners in the strict endomorphism category.  The result remains a
proposal until the independent general matrix verifier proves every pentagon.

The historical cyclic entrypoints retain their default group law. Explicit
`group_orders` gives cyclic factors with the first coordinate varying fastest;
all source equations and the same complete compiler use that group law.
This is a forward construction, not classification of all categories over G.
The compiler accepts only the exact `n'=n` invariant profile.
The `Z3+3` constructor is a calibrated convenience wrapper, not a separate
implementation.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""
module CyclicNearGroupCuntzCategory

using Nemo

export validate_cyclic_near_group_base,
       visit_cyclic_near_group_b_residuals,
       cyclic_near_group_b_equation_residuals,
       validate_cyclic_near_group_invariants,
       construct_cyclic_near_group_category,
       z3_plus_3_invariants,
       construct_z3_plus_3_category

const Q = Nemo.QQBarField()
const Exact = Nemo.QQBarFieldElem
const _Word = Tuple{Vararg{Int}}
const _Monomial = Tuple{_Word,_Word}

reject(message) = error("cyclic near-group Cuntz construction: " * message)

function _emit_progress(
        progress, phase, state, completed, total, started_ns;
        coordinate=nothing, orientation=nothing, observed_ns=nothing,
        observation_paced::Bool=false)
    progress === nothing && return nothing
    try
        now_ns = observed_ns === nothing ? time_ns() : observed_ns
        progress((
            phase = String(phase),
            state = String(state),
            completed = completed,
            total = total,
            coordinate = coordinate,
            orientation = orientation,
            elapsed_nanoseconds = Int(now_ns - started_ns),
            observation_paced = observation_paced,
            scientific_authority = false,
            execution_authority = false,
            category_authority = false,
            resume_authority = false,
            standalone_authority = false,
        ))
    catch
        nothing
    end
    nothing
end

"""Run a phase with bounded, work-unit-based internal observations.

The builder receives an `advance(coordinate)` callback and must call it once
for each declared work unit.  It may additionally call
`advance(coordinate; observe_only=true)` immediately before a known coarse
work unit; that emits the active coordinate without increasing the completed
denominator or delaying later counted reports.  Intermediate counted
observations are capped by a task-relative stride and an exponentially
backed-off wall interval, so short controls do not flood logs while long phases
expose both exact progress and the current coordinate without reporting every
minute indefinitely.
An inner loop may additionally set `periodic_only=true`; its coordinate is
then emitted only when that same wall interval is due and remains non-counting.
Callback behavior is verdict-inert; the work-unit count assertion is not.
"""
function _run_counted_progress_stage(
        builder, progress, phase, total;
        target_reports=24,
        minimum_interval_ns=60_000_000_000,
        maximum_interval_ns=900_000_000_000,
        clock_ns=time_ns)
    total isa Int && !(total isa Bool) && total >= 0 ||
        reject("progress work denominator must be a nonnegative Int")
    target_reports isa Int && !(target_reports isa Bool) &&
        target_reports >= 1 ||
        reject("progress target report count must be a positive Int")
    minimum_interval_ns isa Int && !(minimum_interval_ns isa Bool) &&
        minimum_interval_ns >= 0 ||
        reject("progress minimum interval must be a nonnegative Int")
    maximum_interval_ns isa Int && !(maximum_interval_ns isa Bool) &&
        maximum_interval_ns >= minimum_interval_ns ||
        reject("progress maximum interval must cover the minimum interval")
    clock_ns isa Function || reject("progress clock must be callable")
    started_ns = clock_ns()
    started_ns isa UInt64 || reject("progress clock must return UInt64")
    completed = Ref(0)
    active_coordinate = Ref{Any}(nothing)
    stride = max(1, cld(max(total, 1), target_reports))
    next_report = Ref(stride)
    last_report_ns = Ref(started_ns)
    current_interval_ns = Ref(minimum_interval_ns)
    _emit_progress(
        progress, phase, "STARTED", 0, total, started_ns;
        observed_ns=started_ns)
    record_observation = function(now, coordinate)
        _emit_progress(
            progress, phase, "OBSERVED", completed[], total,
            started_ns; coordinate=coordinate, observed_ns=now,
            observation_paced=true)
        last_report_ns[] = now
        next_report[] = min(total, completed[] + stride)
        if current_interval_ns[] > 0
            current_interval_ns[] = min(
                maximum_interval_ns,
                current_interval_ns[] <= div(maximum_interval_ns, 2) ?
                    2 * current_interval_ns[] : maximum_interval_ns)
        end
        nothing
    end
    advance = function(
            coordinate;
            observe_only::Bool=false,
            periodic_only::Bool=false)
        periodic_only && !observe_only &&
            reject("periodic progress observation must be non-counting")
        active_coordinate[] = coordinate
        if observe_only
            progress === nothing && return nothing
            now = clock_ns()
            now isa UInt64 || reject("progress clock must return UInt64")
            now >= last_report_ns[] || reject("progress clock moved backwards")
            if periodic_only
                now - last_report_ns[] >= current_interval_ns[] ||
                    return nothing
                record_observation(now, coordinate)
                return nothing
            end
            _emit_progress(
                progress, phase, "PROGRESS", completed[], total,
                started_ns; coordinate=coordinate, observed_ns=now)
            return nothing
        end
        completed[] < total ||
            reject("progress work denominator was exceeded")
        completed[] += 1
        progress === nothing && return nothing
        now = clock_ns()
        now isa UInt64 || reject("progress clock must return UInt64")
        now >= last_report_ns[] || reject("progress clock moved backwards")
        interval_due =
            now - last_report_ns[] >= current_interval_ns[]
        stride_due = completed[] >= next_report[]
        wall_fallback_due = minimum_interval_ns > 0 && interval_due
        if completed[] < total && interval_due &&
                (stride_due || wall_fallback_due)
            record_observation(now, coordinate)
        end
        nothing
    end
    try
        result = builder(advance)
        completed[] == total ||
            reject("progress work denominator was not completed")
        returned_ns = clock_ns()
        returned_ns isa UInt64 ||
            reject("progress clock must return UInt64")
        returned_ns >= last_report_ns[] ||
            reject("progress clock moved backwards")
        _emit_progress(
            progress, phase, "RETURNED", total, total, started_ns;
            observed_ns=returned_ns)
        result
    catch error
        failed_ns = clock_ns()
        failed_ns isa UInt64 ||
            reject("progress clock must return UInt64")
        failed_ns >= started_ns || reject("progress clock moved backwards")
        _emit_progress(
            progress, phase, "FAILED", completed[], total, started_ns;
            coordinate=active_coordinate[],
            observed_ns=failed_ns)
        rethrow(error)
    end
end

function _run_progress_stage(builder, progress, phase, total)
    started_ns = time_ns()
    _emit_progress(progress, phase, "STARTED", 0, total, started_ns)
    try
        result = builder()
        _emit_progress(
            progress, phase, "RETURNED", total, total, started_ns)
        result
    catch error
        _emit_progress(progress, phase, "FAILED", 0, total, started_ns)
        rethrow(error)
    end
end

struct _CuntzElement
    terms::Dict{_Monomial,Exact}
end

_zero_element() = _CuntzElement(Dict{_Monomial,Exact}())
_one_element() = _CuntzElement(Dict{_Monomial,Exact}(((), ()) => Q(1)))

function _insert!(terms, key, value)
    iszero(value) && return terms
    combined = get(terms, key, zero(value)) + value
    iszero(combined) ? delete!(terms, key) : (terms[key] = combined)
    terms
end

function _monomial(value, left::_Word, right::_Word)
    terms = Dict{_Monomial,Exact}()
    _insert!(terms, (left, right), value)
    _CuntzElement(terms)
end

function _add(first::_CuntzElement, second::_CuntzElement)
    terms = copy(first.terms)
    for (key, value) in second.terms
        _insert!(terms, key, value)
    end
    _CuntzElement(terms)
end

function _scale(value, element::_CuntzElement)
    iszero(value) && return _zero_element()
    terms = Dict{_Monomial,Exact}()
    for (key, coefficient) in element.terms
        scaled = value * coefficient
        iszero(scaled) || (terms[key] = scaled)
    end
    _CuntzElement(terms)
end

_subtract(first, second) = _add(first, _scale(Q(-1), second))

function _star(element::_CuntzElement)
    _CuntzElement(Dict{_Monomial,Exact}(
        (right, left) => conj(value)
        for ((left, right), value) in element.terms))
end

function _suffix(word::_Word, consumed::Int)
    ntuple(index -> word[consumed + index], length(word) - consumed)
end

function _matching_prefix(first::_Word, second::_Word)
    length(first) <= length(second) || return false
    all(first[index] == second[index] for index in eachindex(first))
end

function _multiply(first::_CuntzElement, second::_CuntzElement; pair_advance=nothing)
    terms = Dict{_Monomial,Exact}()
    examined = 0
    total = length(first.terms) * length(second.terms)
    pair_advance === nothing || pair_advance(0, total)
    for ((u, v), left_value) in first.terms
        for ((x, y), right_value) in second.terms
            examined += 1
            pair_advance === nothing || examined % 4096 != 0 ||
                pair_advance(examined, total)
            if _matching_prefix(v, x)
                tail = _suffix(x, length(v))
                key = ((u..., tail...), y)
            elseif _matching_prefix(x, v)
                tail = _suffix(v, length(x))
                key = (u, (y..., tail...))
            else
                continue
            end
            _insert!(terms, key, left_value * right_value)
        end
    end
    pair_advance === nothing || pair_advance(total, total)
    _CuntzElement(terms)
end

function _matrix_unit_action(
        unitary::_CuntzElement, alphabet_size::Int; coefficient_image=identity)
    alphabet_size > 0 && length(unitary.terms) == alphabet_size ||
        reject("matrix-unit action requires a complete positive alphabet")
    permutation = zeros(Int, alphabet_size)
    weights = Vector{Exact}(undef, alphabet_size)
    for ((left, right), weight) in unitary.terms
        length(left) == length(right) == 1 ||
            reject("matrix-unit action requires length-one words")
        source, target = only(right), only(left)
        1 <= source <= alphabet_size && 1 <= target <= alphabet_size ||
            reject("matrix-unit action token is outside the alphabet")
        permutation[source] == 0 ||
            reject("matrix-unit action has a repeated source")
        isone(weight * conj(weight)) ||
            reject("matrix-unit action requires unit-modulus weights")
        permutation[source] = target
        weights[source] = weight
    end
    sort(permutation) == collect(1:alphabet_size) ||
        reject("matrix-unit action must be a permutation")
    conjugate_weights = coefficient_image.(conj.(weights))
    mapped_weights = coefficient_image.(weights)
    # Combine phases before touching potentially high-degree coefficients;
    # the same factors serve every rho image for this unitary.
    factors = [mapped_weights[i] * conjugate_weights[j]
               for i in 1:alphabet_size, j in 1:alphabet_size]
    (permutation=permutation, factors=factors)
end

function _conjugate_matrix_unit_terms(
        element::_CuntzElement, action; advance=nothing, coordinate=(),
        coefficient_image=identity, zero_value=Q(0))
    # U = sum_i w_i S_{p(i)} S_i*: for nonempty L,R, conjugation
    # replaces their first letters and multiplies by w_{L1} conj(w_{R1}).
    # An empty word first needs the exact range identity
    # S_L S_R* = sum_j S_{Lj} S_{Rj}*; this also covers the identity.
    alphabet_size = length(action.permutation)
    terms = Dict{_Monomial,typeof(zero_value)}()
    total = length(element.terms)
    for (completed, ((left, right), coefficient)) in enumerate(element.terms)
        mapped_coefficient = coefficient_image(coefficient)
        expand_range = isempty(left) || isempty(right)
        for token in 1:(expand_range ? alphabet_size : 1)
            u = expand_range ? (left..., token) : left
            v = expand_range ? (right..., token) : right
            key = (
                (action.permutation[first(u)], _suffix(u, 1)...),
                (action.permutation[first(v)], _suffix(v, 1)...))
            factor = action.factors[first(u), first(v)]
            _insert!(terms, key,
                isone(factor) ? mapped_coefficient : mapped_coefficient * factor)
        end
        if advance !== nothing && (completed % 64 == 0 || completed == total)
            advance((coordinate..., "MATRIX_UNIT_CONJUGATION",
                "input_terms", completed, "total_input_terms", total,
                "output_terms", length(terms));
                observe_only=true, periodic_only=true)
        end
    end
    terms
end

const _CoefficientPair = Tuple{Int,Int}
const _CoefficientSignature = Tuple{Vararg{NTuple{3,Int}}}

function _group_coefficient_signatures(
        element_pairs;
        matched_contribution_advance=nothing,
        grouped_stage_advance=nothing,
        product_stage_advance=nothing)
    report(coordinate) = grouped_stage_advance === nothing ?
        nothing : grouped_stage_advance(coordinate)
    coefficient_ids = Dict{Exact,Int}()
    coefficients = Exact[]
    coefficient_id = function(value)
        identifier = get(coefficient_ids, value, 0)
        if identifier == 0
            push!(coefficients, value)
            identifier = length(coefficients)
            coefficient_ids[value] = identifier
        end
        identifier
    end

    contributions = Dict{_Monomial,Dict{_CoefficientPair,Int}}()
    matched_count = 0
    product_count = length(element_pairs)
    for (product_index, (first, second)) in enumerate(element_pairs)
        left_term_count = length(first.terms)
        right_term_count = length(second.terms)
        product_stage_advance === nothing || product_stage_advance((
            state="STARTED",
            ordinal=product_index,
            count=product_count,
            left_terms=left_term_count,
            right_terms=right_term_count,
            matched_contributions=0,
            accumulated_output_keys=length(contributions),
        ))
        left_terms = [
            (key, coefficient_id(value)) for (key, value) in first.terms]
        right_terms = [
            (key, coefficient_id(value)) for (key, value) in second.terms]
        product_matched_count = 0
        for ((u, v), left_id) in left_terms
            for ((x, y), right_id) in right_terms
                if _matching_prefix(v, x)
                    tail = _suffix(x, length(v))
                    key = ((u..., tail...), y)
                elseif _matching_prefix(x, v)
                    tail = _suffix(v, length(x))
                    key = (u, (y..., tail...))
                else
                    continue
                end
                pair = (left_id, right_id)
                counts = get!(contributions, key) do
                    Dict{_CoefficientPair,Int}()
                end
                counts[pair] = get(counts, pair, 0) + 1
                matched_count += 1
                product_matched_count += 1
                if matched_contribution_advance !== nothing &&
                        matched_count % 64 == 0
                    matched_contribution_advance(matched_count)
                end
            end
        end
        product_stage_advance === nothing || product_stage_advance((
            state="RETURNED",
            ordinal=product_index,
            count=product_count,
            left_terms=left_term_count,
            right_terms=right_term_count,
            matched_contributions=product_matched_count,
            accumulated_output_keys=length(contributions),
        ))
    end

    signatures = Dict{_CoefficientSignature,Vector{_Monomial}}()
    product_pairs = Set{_CoefficientPair}()
    for (key, counts) in contributions
        signature = Tuple(sort!(NTuple{3,Int}[
            (pair[1], pair[2], count) for (pair, count) in counts]))
        push!(get!(signatures, signature) do
            _Monomial[]
        end, key)
        union!(product_pairs, keys(counts))
    end
    report((
        "GROUPED_EXACT_CLASSIFICATION_RETURNED",
        "matched_contributions", matched_count,
        "unique_operand_coefficients", length(coefficients),
        "unique_operand_pairs", length(product_pairs),
        "unique_signatures", length(signatures),
        "output_keys", length(contributions)))

    (
        coefficients=coefficients,
        signatures=signatures,
        ordered_pairs=sort!(collect(product_pairs)),
        ordered_signatures=sort!(collect(keys(signatures))),
        matched_contributions=matched_count,
        output_keys=length(contributions),
    )
end

function _evaluate_coefficient_signatures(
        grouped;
        coefficient_image=identity,
        coefficient_product=nothing,
        zero_value=Q(0),
        grouped_stage_advance=nothing)
    report(coordinate) = grouped_stage_advance === nothing ?
        nothing : grouped_stage_advance(coordinate)
    image_coefficients = map(coefficient_image, grouped.coefficients)
    T = typeof(zero_value)
    all(value -> value isa T, image_coefficients) ||
        reject("grouped coefficient image changed its value type")
    products = Dict{_CoefficientPair,T}()
    for (ordinal, pair) in enumerate(grouped.ordered_pairs)
        report((
            "ACTIVE_UNIQUE_COEFFICIENT_PRODUCT", ordinal,
            "product_count", length(grouped.ordered_pairs)))
        products[pair] = coefficient_product === nothing ?
            image_coefficients[pair[1]] * image_coefficients[pair[2]] :
            coefficient_product(grouped.coefficients[pair[1]],
                grouped.coefficients[pair[2]])
        report((
            "UNIQUE_COEFFICIENT_PRODUCT_RETURNED", ordinal,
            "product_count", length(grouped.ordered_pairs)))
    end

    weighted_products = Dict{NTuple{3,Int},T}()
    values = T[]
    for (ordinal, signature) in enumerate(grouped.ordered_signatures)
        report((
            "ACTIVE_UNIQUE_COEFFICIENT_SIGNATURE", ordinal,
            "signature_count", length(grouped.ordered_signatures),
            "signature_terms", length(signature)))
        value = zero_value
        for entry in signature
            left_id, right_id, multiplicity = entry
            weighted = get!(weighted_products, entry) do
                product = products[(left_id, right_id)]
                multiplicity == 1 ? product : multiplicity * product
            end
            value += weighted
        end
        push!(values, value)
        report((
            "UNIQUE_COEFFICIENT_SIGNATURE_RETURNED", ordinal,
            "signature_count", length(grouped.ordered_signatures)))
    end
    values
end

"""Evaluate grouped Cuntz word reduction in one exact coefficient image.

The ordinary Cuntz word reduction is unchanged.  Instead of normalizing one
`QQBar` sum after every matched term pair, this path first records the exact
coefficient-pair multiset for each output word.  Equal multisets are evaluated
once in the image selected by `coefficient_image`.  Classification always uses
the source `QQBar` coefficients and exact algebraic-number equality, so this
function does not infer or identify coordinates.  Its caller must supply an
exact coefficient map and independently validate that map.
"""
function _multiply_grouped_coefficients(
        first::_CuntzElement,
        second::_CuntzElement;
        coefficient_image=identity,
        coefficient_product=nothing,
        zero_value=Q(0),
        matched_contribution_advance=nothing,
        grouped_stage_advance=nothing)
    report(coordinate) = grouped_stage_advance === nothing ?
        nothing : grouped_stage_advance(coordinate)
    grouped = _group_coefficient_signatures(
        ((first, second),);
        matched_contribution_advance=matched_contribution_advance,
        grouped_stage_advance=grouped_stage_advance)
    values = _evaluate_coefficient_signatures(
        grouped;
        coefficient_image=coefficient_image,
        coefficient_product=coefficient_product,
        zero_value=zero_value,
        grouped_stage_advance=grouped_stage_advance)
    T = typeof(zero_value)
    terms = Dict{_Monomial,T}()
    for (signature, value) in zip(grouped.ordered_signatures, values)
        if !iszero(value)
            for key in grouped.signatures[signature]
                terms[key] = value
            end
        end
    end
    report((
        "GROUPED_EXACT_MULTIPLY_RETURNED",
        "matched_contributions", grouped.matched_contributions,
        "unique_operand_coefficients", length(grouped.coefficients),
        "unique_operand_pairs", length(grouped.ordered_pairs),
        "unique_signatures", length(grouped.ordered_signatures),
        "output_keys", grouped.output_keys,
        "retained_output_keys", length(terms)))
    terms
end

function _intern_compact_value!(identifiers::Dict{T,Int}, values::Vector{T},
        value::T) where T
    iszero(value) && return 0
    identifier = get(identifiers, value, 0)
    if identifier == 0
        push!(values, value)
        identifier = length(values)
        identifiers[value] = identifier
    end
    identifier
end

function _stream_compact_coefficient_signatures(
        grouped;
        coefficient_image=identity,
        coefficient_product=nothing,
        zero_value=Q(0),
        grouped_stage_advance=nothing)
    report(coordinate) = grouped_stage_advance === nothing ?
        nothing : grouped_stage_advance(coordinate)
    image_coefficients = map(coefficient_image, grouped.coefficients)
    T = typeof(zero_value)
    all(value -> value isa T, image_coefficients) ||
        reject("grouped coefficient image changed its value type")

    value_ids = Dict{T,Int}()
    values = T[]
    terms = Dict{_Monomial,Int}()
    nonzero_signatures = 0
    evaluated_entries = 0
    signature_count = length(grouped.ordered_signatures)
    signature_entries = sum(length, grouped.ordered_signatures; init=0)
    for (ordinal, signature) in enumerate(grouped.ordered_signatures)
        report((
            "ACTIVE_UNIQUE_COEFFICIENT_SIGNATURE", ordinal,
            "signature_count", signature_count,
            "signature_terms", length(signature),
            "evaluated_signature_entries", evaluated_entries,
            "signature_entries", signature_entries))
        value = zero_value
        for entry in signature
            left_id, right_id, multiplicity = entry
            multiplicity >= 1 ||
                reject("grouped coefficient signature multiplicity changed")
            1 <= left_id <= length(image_coefficients) &&
                1 <= right_id <= length(image_coefficients) ||
                reject("grouped coefficient identifier changed")
            pair = (left_id, right_id)
            pair_index = searchsortedfirst(grouped.ordered_pairs, pair)
            pair_index <= length(grouped.ordered_pairs) &&
                grouped.ordered_pairs[pair_index] == pair ||
                reject("grouped coefficient pair accounting changed")
            product = coefficient_product === nothing ?
                image_coefficients[left_id] * image_coefficients[right_id] :
                coefficient_product(grouped.coefficients[left_id],
                    grouped.coefficients[right_id])
            product isa T ||
                reject("grouped coefficient product changed its value type")
            value += multiplicity == 1 ? product : multiplicity * product
            evaluated_entries += 1
        end
        identifier = _intern_compact_value!(value_ids, values, value)
        if identifier != 0
            nonzero_signatures += 1
            for key in grouped.signatures[signature]
                haskey(terms, key) &&
                    reject("compact signature output accounting changed")
                terms[key] = identifier
            end
        end
        report((
            "UNIQUE_COEFFICIENT_SIGNATURE_RETURNED", ordinal,
            "signature_count", signature_count,
            "signature_terms", length(signature),
            "evaluated_signature_entries", evaluated_entries,
            "signature_entries", signature_entries))
    end
    evaluated_entries == signature_entries ||
        reject("grouped coefficient signature entry accounting changed")
    (
        value_ids=value_ids,
        values=values,
        terms=terms,
        nonzero_signatures=nonzero_signatures,
        signature_entries=signature_entries,
    )
end

"""Use the complete range relation in its contracting direction.

Each complete equal-coefficient sibling family contracts to its parent.
For a zero homogeneous element, the deepest nonzero words must occur in such
families: expansion of any shorter ancestor contributes equally to siblings.
Induction on word depth therefore detects every zero without materializing
the common-depth matrix units. Every individual contraction is an exact
Cuntz identity. Coefficient IDs are only an optimization of exact equality.
"""
function _reduce_compact_cuntz_terms!(terms, values, value_ids,
        alphabet_size::Int;
        grouped_stage_advance=nothing)
    report(coordinate) = grouped_stage_advance === nothing ?
        nothing : grouped_stage_advance(coordinate)
    initial_terms = length(terms)
    rounds = 0
    collapsed_families = 0
    while true
        families = Dict{_Monomial,Tuple{Int,Int,Bool}}()
        for ((left, right), identifier) in terms
            isempty(left) && continue
            isempty(right) && continue
            token = last(left)
            token == last(right) || continue
            1 <= token <= alphabet_size || continue
            parent = (left[1:(end - 1)], right[1:(end - 1)])
            prior_identifier, child_count, consistent =
                get(families, parent, (identifier, 0, true))
            families[parent] = (
                prior_identifier,
                child_count + 1,
                # Nested coefficient towers may assign different hash-table
                # IDs to equal values. IDs accelerate equality; they cannot
                # establish inequality or a failed Cuntz relation.
                consistent && (prior_identifier == identifier ||
                    values[prior_identifier] == values[identifier]))
        end
        complete = [
            (parent, state[1])
            for (parent, state) in families
            if state[2] == alphabet_size && state[3]]
        isempty(complete) && break
        deepest = maximum(
            length(parent[1]) + length(parent[2])
            for (parent, _identifier) in complete)
        selected = [
            (parent, identifier)
            for (parent, identifier) in complete
            if length(parent[1]) + length(parent[2]) == deepest]
        for (parent, child_identifier) in selected
            for token in 1:alphabet_size
                child = ((parent[1]..., token), (parent[2]..., token))
                haskey(terms, child) ||
                    reject("compact Cuntz sibling accounting changed")
                delete!(terms, child)
            end
            parent_identifier = get(terms, parent, 0)
            combined_identifier = if parent_identifier == 0
                child_identifier
            else
                _intern_compact_value!(
                    value_ids, values,
                    values[parent_identifier] + values[child_identifier])
            end
            if combined_identifier == 0
                delete!(terms, parent)
            else
                terms[parent] = combined_identifier
            end
        end
        rounds += 1
        collapsed_families += length(selected)
        report((
            "COMPACT_CUNTZ_REDUCTION_PROGRESS",
            "round", rounds,
            "collapsed_families", length(selected),
            "remaining_keys", length(terms)))
    end
    degrees = sort!(unique(
        length(left) - length(right) for (left, right) in keys(terms)))
    report((
        "GROUPED_EXACT_QUOTIENT_REDUCTION_RETURNED",
        "initial_nonzero_output_keys", initial_terms,
        "reduction_rounds", rounds,
        "collapsed_families", collapsed_families,
        "retained_keys", length(terms),
        "retained_degrees", Tuple(degrees)))
    degrees
end

function _scalar_value_grouped_coefficients(
        element_pairs, alphabet_size::Int;
        coefficient_image=identity,
        coefficient_product=nothing,
        zero_value=Q(0),
        matched_contribution_advance=nothing,
        grouped_stage_advance=nothing,
        product_stage_advance=nothing)
    report(coordinate) = grouped_stage_advance === nothing ?
        nothing : grouped_stage_advance(coordinate)
    grouped = _group_coefficient_signatures(
        element_pairs;
        matched_contribution_advance=matched_contribution_advance,
        grouped_stage_advance=grouped_stage_advance,
        product_stage_advance=product_stage_advance)
    # Reclaim the completed contribution dictionaries before exact evaluation.
    GC.gc(true)
    compact = _stream_compact_coefficient_signatures(
        grouped;
        coefficient_image=coefficient_image,
        coefficient_product=coefficient_product,
        zero_value=zero_value,
        grouped_stage_advance=grouped_stage_advance)
    report((
        "GROUPED_EXACT_VALUE_INTERNING_RETURNED",
        "matched_contributions", grouped.matched_contributions,
        "unique_operand_coefficients", length(grouped.coefficients),
        "unique_operand_pairs", length(grouped.ordered_pairs),
        "unique_signatures", length(grouped.ordered_signatures),
        "signature_entries", compact.signature_entries,
        "nonzero_signatures", compact.nonzero_signatures,
        "unique_nonzero_values", length(compact.values),
        "output_keys", grouped.output_keys,
        "nonzero_output_keys", length(compact.terms)))
    # Only compact word labels and their exact intern table survive this point.
    value_ids = compact.value_ids
    values = compact.values
    terms = compact.terms
    grouped = nothing
    compact = nothing
    GC.gc(true)
    degrees = _reduce_compact_cuntz_terms!(
        terms, values, value_ids, alphabet_size;
        grouped_stage_advance=grouped_stage_advance)
    all(iszero, degrees) ||
        reject("path inner product is not scalar")
    isempty(terms) && return zero_value
    length(terms) == 1 && haskey(terms, ((), ())) ||
        reject("path inner product is not a scalar identity")
    values[terms[((), ())]]
end

"""Multiply after grouping exactly repeated `QQBar` coefficient sums."""
function _multiply_grouped_exact(
        first::_CuntzElement,
        second::_CuntzElement;
        matched_contribution_advance=nothing,
        grouped_stage_advance=nothing)
    _CuntzElement(_multiply_grouped_coefficients(
        first, second;
        matched_contribution_advance=matched_contribution_advance,
        grouped_stage_advance=grouped_stage_advance))
end

function _sum_elements(elements)
    terms = Dict{_Monomial,Exact}()
    for element in elements
        for (key, value) in element.terms
            _insert!(terms, key, value)
        end
    end
    _CuntzElement(terms)
end

function _compact_cuntz_terms(raw::AbstractDict{<:_Monomial,T}, alphabet_size::Int) where T
    value_ids, values = Dict{T,Int}(), T[]
    terms = Dict{_Monomial,Int}()
    for (key, value) in raw
        identifier = _intern_compact_value!(value_ids, values, value)
        identifier == 0 || (terms[key] = identifier)
    end
    _reduce_compact_cuntz_terms!(terms, values, value_ids, alphabet_size)
    (terms=terms, values=values)
end

function _iszero_element(element::_CuntzElement, alphabet_size::Int)
    isempty(_compact_cuntz_terms(element.terms, alphabet_size).terms)
end

function _assert_equal(first, second, alphabet_size, message)
    left = first isa _CuntzElement ? first.terms : first
    right = second isa _CuntzElement ? second.terms : second
    difference = copy(left)
    for (key, value) in right
        _insert!(difference, key, -value)
    end
    isempty(_compact_cuntz_terms(difference, alphabet_size).terms) || reject(message)
end

function _scalar_value_terms(terms, alphabet_size::Int, zero_value)
    compact = _compact_cuntz_terms(terms, alphabet_size)
    all(length(left) == length(right) for (left, right) in keys(compact.terms)) ||
        reject("path inner product is not scalar")
    isempty(compact.terms) && return zero_value
    length(compact.terms) == 1 && haskey(compact.terms, ((), ())) ||
        reject("path inner product is not a scalar identity")
    compact.values[compact.terms[((), ())]]
end

function _scalar_value(element::_CuntzElement, alphabet_size::Int)
    _scalar_value_terms(element.terms, alphabet_size, Q(0))
end

function _rank_one(left::_Word, right::_Word, value=Q(1))
    _monomial(value, left, right)
end

_generator(token::Int) = _rank_one((token,), ())

function _sum_exact(values, initial=Q(0))
    result = initial
    for value in values
        result += value
    end
    result
end

function _require_invariant_fields(invariants)
    required = (:order, :multiplicity, :delta, :pairing, :a, :b, :c,
                :source_branch)
    for field in required
        hasproperty(invariants, field) ||
            reject("invariant payload is missing $(String(field))")
    end
    nothing
end

function _require_exact(value, label)
    value isa Exact || reject("$label is not an exact QQBar value")
    value
end

"""Finite product coordinates, not an untrusted caller-supplied group table.

The mixed-radix index is a bijection from the Cartesian product of the cyclic
factors. Componentwise addition supplies the group laws; the radix strides
are a generating set because every coordinate is an integer multiple of its
own stride. No cyclic single-generator assumption is made for a product.
"""
struct _FiniteAbelianGroup
    addition::Matrix{Int}
    inverses::Vector{Int}
    generators::Vector{Int}
end

function _group(n, orders)
    orders === nothing && return n
    orders isa Union{Tuple,AbstractVector} &&
        all(q -> q isa Int && !(q isa Bool) && q >= 2, orders) ||
        reject("group orders must be cyclic factors at least two")
    prod(BigInt(q) for q in orders; init=BigInt(1)) == n ||
        reject("group factors do not have the declared order")
    strides = Int[]
    stride = 1
    for q in orders
        push!(strides, stride)
        stride *= q
    end
    coordinates = [[div(x, s) % q for (s, q) in zip(strides, orders)]
                   for x in 0:(n - 1)]
    addition = [sum(s * mod(a + b, q)
        for (s, q, a, b) in zip(strides, orders, coordinates[x + 1], coordinates[y + 1]);
        init=0) for x in 0:(n - 1), y in 0:(n - 1)]
    inverses = [sum(s * mod(-a, q)
        for (s, q, a) in zip(strides, orders, coordinates[x + 1]); init=0)
        for x in 0:(n - 1)]
    _FiniteAbelianGroup(addition, inverses, strides)
end

_group_orders(invariants) = hasproperty(invariants, :group_orders) ?
    invariants.group_orders : nothing
_group(invariants) = _group(invariants.order, _group_orders(invariants))
_context_group(context) = hasproperty(context, :group) ? context.group : _group(context.invariants)
_group_add(n::Int, x, y) = mod(x + y, n)
_group_add(group::_FiniteAbelianGroup, x, y) = group.addition[x + 1, y + 1]
_group_neg(n::Int, x) = mod(-x, n)
_group_neg(group::_FiniteAbelianGroup, x) = group.inverses[x + 1]
_group_sub(group, x, y) = _group_add(group, x, _group_neg(group, y))
_group_generators(n::Int) = n == 1 ? Int[] : [1]
_group_generators(group::_FiniteAbelianGroup) = group.generators

"""Check the exact pairing, dimension, quadratic, and Gauss-sum equations.

This is the source-blind branch boundary before the still-unknown `b` vector.
It proves no solution of the remaining equations and no category statement.
"""
function validate_cyclic_near_group_base(
        n, multiplicity, delta, pairing, a, c; group_orders=nothing)
    n isa Int && !(n isa Bool) && n >= 1 ||
        reject("cyclic group order must be a positive Int")
    multiplicity == n ||
        reject("only the exact n'=n near-group profile is supported")
    group = _group(n, group_orders)
    size(pairing) == (n, n) || reject("pairing shape changed")
    length(a) == n || reject("quadratic invariant vector shape changed")
    _require_exact(delta, "delta")
    _require_exact(c, "c")
    for (label, values) in (("pairing", pairing), ("a", a))
        for value in values
            _require_exact(value, "$label entry")
        end
    end
    delta^2 == Q(n) * delta + Q(n) ||
        reject("near-group dimension equation failed")
    c * conj(c) == Q(1) || reject("c is not unit modulus")

    for x in 0:(n - 1), y in 0:(n - 1), z in 0:(n - 1)
        pairing[x + 1, y + 1] == pairing[y + 1, x + 1] ||
            reject("pairing is not symmetric")
        pairing[x + 1, y + 1] * conj(pairing[x + 1, y + 1]) == Q(1) ||
            reject("pairing is not unit modulus")
        pairing[x + 1, _group_add(group, y, z) + 1] ==
            pairing[x + 1, y + 1] * pairing[x + 1, z + 1] ||
            reject("pairing character law failed")
    end
    length(unique([Tuple(pairing[row, :]) for row in 1:n])) == n ||
        reject("pairing is degenerate")

    a[1] == Q(1) || reject("equation 3.2 unit failed")
    for x in 0:(n - 1), y in 0:(n - 1)
        a[x + 1] == a[_group_neg(group, x) + 1] ||
            reject("equation 3.2 inversion failed")
        a[_group_add(group, x, y) + 1] * pairing[x + 1, y + 1] ==
            a[x + 1] * a[y + 1] ||
            reject("equation 3.2 product failed")
    end
    _sum_exact(a) == sqrt(Q(n)) * c^(-3) ||
        reject("equation 3.2 Gauss sum failed")
    nothing
end

function _visit_cyclic_near_group_b_equations(
        visit, n, multiplicity, delta, pairing, a, b, c;
        progress=nothing, group_orders=nothing)
    validate_cyclic_near_group_base(
        n, multiplicity, delta, pairing, a, c; group_orders=group_orders)
    length(b) == n || reject("b invariant vector shape changed")
    for value in b
        _require_exact(value, "b entry")
    end
    visit_cyclic_near_group_b_residuals(
        visit, n, delta, pairing, a, b, c, sqrt(Q(n)),
        conj.(pairing), conj.(b); progress=progress, group_orders=group_orders)
end

"""Visit the complete common equations in one exact coefficient algebra.

This is an algebra-only stream, not a validator. Callers must establish the
base premises and, when transporting coefficients, an injective embedding
and exact images of every input and its actual conjugate. In particular the
conjugation equation under test must not supply its own conjugate inputs.
"""
function visit_cyclic_near_group_b_residuals(
        visit, n, delta, pairing, a, b, c, sqrt_order,
        conjugate_pairing, conjugate_b; progress=nothing, group_orders=nothing)
    group = _group(n, group_orders)
    total = 1 + 3 * n + n^2
    phase = "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS"
    _run_counted_progress_stage(progress, phase, total) do advance
        advance(("SOURCE_CONSTANTS",); observe_only=true)
        zero_value, one_value = zero(delta), one(delta)
        # Use the checked quadratic identities instead of a large absolute-
        # field xgcd. Arbitrary diagnostic inputs keep the general formula.
        inverse_delta = !iszero(n) && delta * (delta - n) == n ?
            (delta - n) / n : inv(delta)
        cubic_constant = !iszero(n) && sqrt_order^2 == n ?
            c * inverse_delta * sqrt_order / n : c * inverse_delta / sqrt_order
        record = function(row)
            coordinate = (row.equation, row.x, row.y)
            advance(coordinate)
            visit(row)
        end
        record((
            equation = "B_ZERO", x = 0, y = -1,
            residual = b[1] + inverse_delta))
        for x in 0:(n - 1)
            # Exact QQBar arithmetic can spend a long time inside one native
            # operation.  Announce the bounded x-block before entering it so
            # that a blocked residual is not mistaken for an unknown phase.
            advance((
                "X_EQUATION_BLOCK", x, "equation_count", n + 3);
                observe_only=true)
            record((
                equation = "FOURIER", x = x, y = -1,
                residual = _sum_exact((
                    conjugate_pairing[x + 1, y + 1] * b[y + 1]
                    for y in 0:(n - 1)), zero_value) -
                    sqrt_order * c * conjugate_b[x + 1]))
            record((
                equation = "CONJUGATION", x = x, y = -1,
                residual = a[x + 1] * b[_group_neg(group, x) + 1] -
                    conjugate_b[x + 1]))
            record((
                equation = "AUTOCORRELATION", x = x, y = -1,
                residual = _sum_exact((
                    b[_group_add(group, t, x) + 1] * conjugate_b[t + 1]
                    for t in 0:(n - 1)), zero_value) -
                    (x == 0 ? one_value : zero_value) + inverse_delta))
            for y in 0:(n - 1)
                record((
                    equation = "CUBIC", x = x, y = y,
                    residual = _sum_exact((
                        b[_group_add(group, t, x) + 1] *
                        b[_group_add(group, t, y) + 1] * conjugate_b[t + 1]
                        for t in 0:(n - 1)), zero_value) -
                        conjugate_pairing[x + 1, y + 1] *
                        b[x + 1] * b[y + 1] +
                        cubic_constant))
            end
        end
    end
    nothing
end

"""Return every exact residual in the remaining `b` equation system.

The stable denominator is `1 + 3n + n^2`: one fixed `b(0)` equation, `n`
Fourier equations, `n` conjugation equations, `n` autocorrelations, and `n^2`
cubic equations. Returning residuals rather than a verdict lets proposal and
solver methods share exactly the same target while the full validator remains
the only consumer that accepts a zero-residual solution.
"""
function cyclic_near_group_b_equation_residuals(
        n, multiplicity, delta, pairing, a, b, c; progress=nothing, group_orders=nothing)
    residuals = NamedTuple{
        (:equation, :x, :y, :residual),
        Tuple{String,Int,Int,Exact}}[]
    _visit_cyclic_near_group_b_equations(
        row -> push!(residuals, row),
        n, multiplicity, delta, pairing, a, b, c;
        progress=progress, group_orders=group_orders)
    residuals
end

cyclic_near_group_b_equation_residuals(invariants; progress=nothing) =
    cyclic_near_group_b_equation_residuals(
        invariants.order, invariants.multiplicity, invariants.delta,
        invariants.pairing, invariants.a, invariants.b, invariants.c;
        progress=progress, group_orders=_group_orders(invariants))

"""Check the exact Evans--Gannon `n'=n` finite abelian source invariants.

This proves only that the supplied low-dimensional invariant tuple satisfies
the compiler's exact source equations.  It does not prove the emitted F data;
that remains the job of the general matrix pentagon verifier.
"""
function validate_cyclic_near_group_invariants(invariants; progress=nothing)
    _require_invariant_fields(invariants)
    n = invariants.order
    delta = invariants.delta
    pairing = invariants.pairing
    a = invariants.a
    b = invariants.b
    c = invariants.c
    invariants.source_branch isa AbstractString &&
        !isempty(invariants.source_branch) ||
        reject("source branch must be a nonempty string")
    equation_errors = Dict(
        "B_ZERO" => "equation 3.3 b(0) failed",
        "FOURIER" => "equation 3.3 Fourier relation failed",
        "CONJUGATION" => "equation 3.3 conjugation relation failed",
        "AUTOCORRELATION" => "equation 3.4 autocorrelation failed",
        "CUBIC" => "equation 3.4 cubic relation failed",
    )
    _visit_cyclic_near_group_b_equations(
            n, invariants.multiplicity, delta, pairing, a, b, c;
            progress=progress, group_orders=_group_orders(invariants)) do equation
        iszero(equation.residual) ||
            reject(equation_errors[equation.equation])
    end
    nothing
end

_validate_invariants(invariants) =
    validate_cyclic_near_group_invariants(invariants)

"""Return one of the two exact conjugate `Z3+3` invariant systems."""
function z3_plus_3_invariants(; conjugate_system::Bool=false)
    n = 3
    delta = (Q(3) + sqrt(Q(21))) / Q(2)
    omega = root_of_unity(Q, 3)
    c = root_of_unity(Q, 12)^(-1)
    pairing = [omega^(mod(x * y, n))
               for x in 0:(n - 1), y in 0:(n - 1)]
    a = [pairing[x + 1, x + 1] for x in 0:(n - 1)]
    b0 = -inv(delta)
    kappa = b0 * (sqrt(Q(n)) * c - Q(1))
    discriminant = kappa^2 - Q(4) * omega^2 / Q(3)
    roots = [(kappa + sqrt(discriminant)) / Q(2),
             (kappa - sqrt(discriminant)) / Q(2)]
    selected = only([root for root in roots if real(root) < 0])
    b = [b0, selected, conj(selected) / a[2]]
    primary = (
        order = n,
        multiplicity = n,
        delta = delta,
        pairing = pairing,
        a = a,
        b = b,
        c = c,
        source_branch = "Z3+3-c-minus-exact-negative-real-b1",
    )
    validate_cyclic_near_group_invariants(primary)
    conjugate_system || return primary
    conjugated = (
        order = n,
        multiplicity = n,
        delta = delta,
        pairing = conj.(pairing),
        a = conj.(a),
        b = conj.(b),
        c = conj(c),
        source_branch = "Z3+3-c-plus-exact-conjugate",
    )
    validate_cyclic_near_group_invariants(conjugated)
    conjugated
end

function _token_s(n, index)
    0 <= index < n || reject("S generator index changed")
    index + 1
end

function _token_t(n, index)
    0 <= index < n || reject("T generator index changed")
    n + index + 1
end

function _unitary(invariants, s_generators, t_generators, g; group=_group(invariants))
    n = invariants.order
    terms = _CuntzElement[]
    for h in 0:(n - 1)
        push!(terms, _multiply(
            _scale(invariants.pairing[g + 1, h + 1], s_generators[h + 1]),
            _star(s_generators[h + 1])))
    end
    for z in 0:(n - 1)
        push!(terms, _multiply(
            t_generators[z + 1],
            _star(t_generators[_group_add(group, g, z) + 1])))
    end
    _sum_elements(terms)
end

struct _PairedCoefficient{T}
    source::Exact
    image::T
    conjugate_source::Exact
    conjugate_image::T
end

Base.:+(a::_PairedCoefficient, b::_PairedCoefficient) = _PairedCoefficient(
    a.source + b.source, a.image + b.image,
    a.conjugate_source + b.conjugate_source,
    a.conjugate_image + b.conjugate_image)
Base.:-(a::_PairedCoefficient) = _PairedCoefficient(
    -a.source, -a.image, -a.conjugate_source, -a.conjugate_image)
Base.:*(a::_PairedCoefficient, b::_PairedCoefficient) = _PairedCoefficient(
    a.source * b.source, a.image * b.image,
    a.conjugate_source * b.conjugate_source,
    a.conjugate_image * b.conjugate_image)
Base.:*(m::Integer, a::_PairedCoefficient) = _PairedCoefficient(
    m * a.source, m * a.image, m * a.conjugate_source, m * a.conjugate_image)
Base.conj(a::_PairedCoefficient) = _PairedCoefficient(
    a.conjugate_source, a.conjugate_image, a.source, a.image)
Base.zero(a::_PairedCoefficient) = _PairedCoefficient(
    Q(0), zero(a.image), Q(0), zero(a.conjugate_image))
function Base.iszero(a::_PairedCoefficient)
    result = iszero(a.source)
    all(value -> iszero(value) == result,
        (a.image, a.conjugate_source, a.conjugate_image)) ||
        reject("coefficient image changed an exact zero disposition")
    result
end

"""Prepare one checked coefficient image for the existing rho constructor.

The caller supplies complete source coordinates and exact embedded equality,
not a verdict. Every original and derived coordinate is checked against QQBar.
This local arithmetic state is never persisted or accepted as a partial context.
"""
function _rho_coefficient_image(invariants, coordinates, image_equals; progress=nothing)
    n = invariants.order
    group = _group(invariants)
    delta = invariants.delta
    sqrt_delta, sqrt_n = sqrt(delta), sqrt(Q(n))
    field = parent(coordinates[delta])
    sources = Dict{Exact,_PairedCoefficient{typeof(field(0))}}()
    derived = empty(sources)
    occurrences = Ref(0)
    function register!(table, value)
        if haskey(table, value.source)
            prior = table[value.source]
            prior.image == value.image &&
                prior.conjugate_source == value.conjugate_source &&
                prior.conjugate_image == value.conjugate_image ||
                reject("one source coefficient acquired inconsistent coordinates")
        else
            table[value.source] = value
        end
        value
    end
    function pair(value, conjugate_image)
        result = _PairedCoefficient(
            value, coordinates[value], conj(value), conjugate_image)
        register!(sources, result)
        register!(sources, conj(result))
        result
    end
    # For a certified order-q root of unity, u^-1=u^(q-1). This avoids
    # expensive number-field xgcd, and each distinct phase is prepared once.
    # Arbitrary unit-modulus diagnostic inputs retain exact inversion.
    phases = unique(vcat(invariants.a, vec(invariants.pairing), [invariants.c]))
    _run_counted_progress_stage(progress, "CUNTZ_PHASE_CONJUGATE_COORDINATES",
            length(phases)) do advance
        for (ordinal, value) in enumerate(phases)
            advance(("PHASE", ordinal); observe_only=true)
            value * conj(value) == Q(1) || reject("coefficient phase is not unitary")
            if haskey(sources, value)
                sources[value].image == coordinates[value] ||
                    reject("phase coordinate differs from its conjugate image")
            else
                inverse = if Nemo.is_root_of_unity(value)
                    order, _ = Nemo.root_of_unity_as_args(value)
                    coordinates[value]^(order - 1)
                else
                    inv(coordinates[value])
                end
                coordinates[value] * inverse == field(1) ||
                    reject("coefficient phase inverse identity changed")
                pair(value, inverse)
            end
            advance(("PHASE", ordinal))
        end
    end
    a = [sources[value] for value in invariants.a]
    pairing = map(value -> sources[value], invariants.pairing)
    c = sources[invariants.c]
    b = [begin
        reflected = invariants.b[_group_neg(group, x) + 1]
        conj(invariants.b[x + 1]) == invariants.a[x + 1] * reflected ||
            reject("coefficient image b conjugation changed")
        pair(invariants.b[x + 1], a[x + 1].image * coordinates[reflected])
    end for x in 0:(n - 1)]
    real_pair(value) = begin
        conj(value) == value || reject("coefficient radical is not real")
        pair(value, coordinates[value])
    end
    delta_pair, sqrt_delta_pair, sqrt_n_pair =
        real_pair(delta), real_pair(sqrt_delta), real_pair(sqrt_n)
    rational(value) = _PairedCoefficient(Q(value), field(value), Q(value), field(value))
    inverse_delta = (delta_pair + -rational(n)) * rational(Nemo.QQ(1) / n)
    inverse_sqrt_delta = sqrt_delta_pair * inverse_delta
    inverse_sqrt_n = sqrt_n_pair * rational(Nemo.QQ(1) / n)
    inverse_joint = inverse_sqrt_n * inverse_sqrt_delta
    for value in (inverse_delta * delta_pair,
            inverse_sqrt_delta * sqrt_delta_pair,
            inverse_sqrt_n * sqrt_n_pair,
            inverse_joint * (sqrt_n_pair * sqrt_delta_pair))
        value.source == value.conjugate_source == Q(1) &&
            value.image == value.conjugate_image == field(1) ||
            reject("coefficient image inverse identity changed")
    end
    _run_counted_progress_stage(progress, "CUNTZ_SOURCE_COEFFICIENT_REPLAY",
            length(sources)) do advance
        for (ordinal, value) in enumerate(values(sources))
            advance(("SOURCE_COEFFICIENT", ordinal); observe_only=true)
            image_equals(value.image, value.source) ||
                reject("source coefficient image failed exact replay")
            advance(("SOURCE_COEFFICIENT", ordinal))
        end
    end
    started = time_ns()
    (
        invariants=(a=a, b=b, c=c, pairing=pairing),
        inverse_delta=inverse_delta,
        inverse_sqrt_delta=inverse_sqrt_delta,
        inverse_sqrt_n=inverse_sqrt_n,
        inverse_sqrt_n_sqrt_delta=inverse_joint,
        conjugate_a_c=conj.(a .* Ref(c)),
        source=value -> value.source,
        register_source=value -> begin
            register!(sources, value)
            register!(sources, conj(value))
        end,
        register_derived=value -> begin
            occurrences[] += 1
            register!(derived, value)
        end,
        source_lookup=value -> sources[value],
        source_zero=rational(0),
        lookup=value -> derived[value].image,
        path_lookup=value -> iszero(value) ? field(0) :
            (haskey(derived, value) ? derived[value] : sources[value]).image,
        zero=field(0),
        advance=(state, ordinal, count) -> _emit_progress(
            progress, "CUNTZ_COEFFICIENT_PROPAGATION", state,
            state == "RETURNED" ? ordinal : ordinal - 1, count, started;
            coordinate=("RHO_IMAGE", ordinal)),
        finish=count -> begin
            count == occurrences[] || reject("rho coefficient occurrence count changed")
            _run_counted_progress_stage(progress, "CUNTZ_DERIVED_COEFFICIENT_REPLAY",
                    length(derived)) do advance
                for (ordinal, value) in enumerate(values(derived))
                    advance(("DERIVED_COEFFICIENT", ordinal); observe_only=true)
                    image_equals(value.image, value.source) ||
                        reject("derived coefficient image failed exact replay")
                    advance(("DERIVED_COEFFICIENT", ordinal))
                end
            end
        end,
        row_advance=(_row, _count) -> nothing,
    )
end

function _record_rho_coefficient_image!(state, canonical, mapped, label)
    length(canonical.terms) == length(mapped) ||
        reject("$label coefficient-image term count changed")
    keys(canonical.terms) == keys(mapped) ||
        reject("$label coefficient-image support changed")
    for (key, value) in mapped
        state.source(value) == canonical.terms[key] ||
            reject("$label source term changed")
        state.register_derived(value)
    end
    nothing
end

function _rho_generator_images(
        invariants, s_generators, t_generators, unitary_adjoints;
        coefficient_image=nothing, s_prefixes=nothing, group=_group(invariants))
    n = invariants.order
    delta = invariants.delta
    sqrt_delta = sqrt(delta)
    sqrt_n = sqrt(Q(n))
    inverse_delta = inv(delta)
    inverse_sqrt_delta = inv(sqrt_delta)
    inverse_sqrt_n = inv(sqrt_n)
    inverse_sqrt_n_sqrt_delta = inv(sqrt_n * sqrt_delta)
    conjugate_a_c = [
        conj(invariants.a[z + 1] * invariants.c)
        for z in 0:(n - 1)]
    # One formula owner for QQBar and the checked paired representation.
    # Match the complete source parameters once, not after every repeated
    # high-degree coefficient product. Exact image replay remains mandatory.
    parameters = coefficient_image === nothing ? (;
        invariants, inverse_delta, inverse_sqrt_delta, inverse_sqrt_n,
        inverse_sqrt_n_sqrt_delta, conjugate_a_c) : coefficient_image
    source = coefficient_image === nothing ? identity : coefficient_image.source
    if coefficient_image !== nothing
        for name in (:a, :b, :pairing)
            map(source, getproperty(parameters.invariants, name)) ==
                getproperty(invariants, name) || reject("rho source parameters changed")
        end
        source(parameters.invariants.c) == invariants.c &&
            map(source, parameters.conjugate_a_c) == conjugate_a_c ||
            reject("rho source phases changed")
        for (name, expected) in ((:inverse_delta, inverse_delta),
                (:inverse_sqrt_delta, inverse_sqrt_delta),
                (:inverse_sqrt_n, inverse_sqrt_n),
                (:inverse_sqrt_n_sqrt_delta, inverse_sqrt_n_sqrt_delta))
            source(getproperty(parameters, name)) == expected ||
                reject("rho source constant changed")
        end
    end
    mapped_images = coefficient_image === nothing ? nothing : Any[]
    # Combine the low-degree phases before multiplying a high-degree radical
    # or b value. The same (fixed factor, exact phase) recurs across T images;
    # reuse its product, not its occurrence or any Cuntz/equation check.
    factors = [parameters.inverse_sqrt_n_sqrt_delta;
        parameters.inverse_sqrt_n; parameters.invariants.b]
    products = Dict{Tuple{Int,Exact},Tuple{eltype(factors),eltype(factors)}}()
    function phase_product(index, phase)
        key = (index, source(phase))
        if haskey(products, key)
            prior, product = products[key]
            if coefficient_image !== nothing
                prior.image == phase.image &&
                    prior.conjugate_source == phase.conjugate_source &&
                    prior.conjugate_image == phase.conjugate_image ||
                    reject("rho phase acquired inconsistent coefficient coordinates")
            end
            return product
        end
        product = phase * factors[index]
        products[key] = (phase, product)
        product
    end
    images = _CuntzElement[]
    for g in 0:(n - 1)
        coefficient_image === nothing ||
            coefficient_image.advance("STARTED", g + 1, 2n)
        summands = _CuntzElement[]
        for h in 0:(n - 1)
            coefficient = parameters.inverse_delta * parameters.invariants.pairing[g + 1, h + 1]
            push!(summands, _scale(
                source(coefficient), s_generators[h + 1]))
            if coefficient_image !== nothing
                coefficient_image.register_source(coefficient)
            end
        end
        for x in 0:(n - 1)
            gx = _group_add(group, g, x)
            y = _group_neg(group, gx)
            coefficient = parameters.inverse_sqrt_delta *
                parameters.invariants.a[gx + 1]
            push!(summands, _scale(
                source(coefficient),
                _multiply(t_generators[x + 1], t_generators[y + 1])))
            if coefficient_image !== nothing
                coefficient_image.register_source(coefficient)
            end
        end
        source_sum = _sum_elements(summands)
        s_prefixes === nothing || push!(s_prefixes, source_sum)
        image = _multiply(source_sum, unitary_adjoints[g + 1])
        push!(images, image)
        if coefficient_image !== nothing
            mapped = _multiply_grouped_coefficients(
                source_sum, unitary_adjoints[g + 1];
                coefficient_image=coefficient_image.source_lookup,
                zero_value=coefficient_image.source_zero)
            _record_rho_coefficient_image!(
                coefficient_image, image, mapped, "rho image $(g + 1)")
            push!(mapped_images, mapped)
            coefficient_image.advance("RETURNED", g + 1, 2n)
        end
    end
    for z in 0:(n - 1)
        image_index = n + z + 1
        coefficient_image === nothing ||
            coefficient_image.advance("STARTED", image_index, 2n)
        summands = _CuntzElement[]
        mapped_terms = coefficient_image === nothing ? nothing :
            Dict{_Monomial,typeof(coefficient_image.source_zero)}()
        for h in 0:(n - 1), x in 0:(n - 1)
            phase =
                conj(parameters.invariants.pairing[x + 1, h + 1]) *
                parameters.invariants.c *
                parameters.invariants.pairing[z + 1, x + 1]
            coefficient = phase_product(1, phase)
            push!(summands, _rank_one(
                (_token_s(n, h),), (_token_t(n, x),), source(coefficient)))
            if coefficient_image !== nothing
                _insert!(mapped_terms,
                    ((_token_s(n, h),), (_token_t(n, x),)), coefficient)
            end
        end
        for x in 0:(n - 1)
            bprime_phase = parameters.conjugate_a_c[z + 1] *
                parameters.invariants.pairing[z + 1, x + 1]
            for h in 0:(n - 1)
                phase = parameters.invariants.pairing[x + 1, h + 1] * bprime_phase
                coefficient = phase_product(2, phase)
                push!(summands, _rank_one(
                    (_token_t(n, x), _token_s(n, h)),
                    (_token_s(n, h),), source(coefficient)))
                if coefficient_image !== nothing
                    _insert!(mapped_terms,
                        ((_token_t(n, x), _token_s(n, h)),
                         (_token_s(n, h),)), coefficient)
                end
            end
        end
        for w in 0:(n - 1), x in 0:(n - 1)
            y = _group_add(group, w, x)
            phase =
                parameters.invariants.a[x + 1] *
                parameters.invariants.pairing[z + 1, y + 1]
            coefficient = phase_product(_group_sub(group, z, x) + 3, phase)
            push!(summands, _rank_one(
                (_token_t(n, w), _token_t(n, x)),
                (_token_t(n, y),), source(coefficient)))
            if coefficient_image !== nothing
                _insert!(mapped_terms,
                    ((_token_t(n, w), _token_t(n, x)),
                     (_token_t(n, y),)), coefficient)
            end
        end
        image = _sum_elements(summands)
        push!(images, image)
        if coefficient_image !== nothing
            _record_rho_coefficient_image!(
                coefficient_image, image, mapped_terms,
                "rho image $image_index")
            push!(mapped_images, mapped_terms)
            coefficient_image.advance("RETURNED", image_index, 2n)
        end
    end
    if coefficient_image !== nothing
        for (image_index, (source_image, mapped)) in enumerate(
                zip(_star.(images), mapped_images))
            mapped_adjoint = Dict(
                (right, left) => conj(value)
                for ((left, right), value) in mapped)
            _record_rho_coefficient_image!(
                coefficient_image, source_image, mapped_adjoint,
                "rho adjoint $image_index")
        end
        coefficient_image.finish(
            2 * sum(length(mapped) for mapped in mapped_images; init=0))
    end
    images
end

function _alpha_terms(context, g, element::_CuntzElement;
        coefficient_image=identity, zero_value=Q(0), advance=nothing, coordinate=())
    n = context.invariants.order
    group = _context_group(context)
    terms = Dict{_Monomial,typeof(zero_value)}()
    total = length(element.terms)
    for (completed, ((left, right), value)) in enumerate(element.terms)
        # Accumulate the word's low-degree phase before touching its exact
        # coefficient. In particular, a cancelling phase needs no QQBar
        # multiplication of the potentially high-degree rho coefficient.
        phase = one(zero_value)
        mapped_left = Int[]
        mapped_right = Int[]
        for token in left
            if token <= n
                push!(mapped_left, _token_s(n, _group_add(group, token - 1, g)))
            else
                z = token - n - 1
                phase *= coefficient_image(context.invariants.pairing[z + 1, g + 1])
                push!(mapped_left, token)
            end
        end
        for token in right
            if token <= n
                push!(mapped_right, _token_s(n, _group_add(group, token - 1, g)))
            else
                z = token - n - 1
                phase *= coefficient_image(conj(context.invariants.pairing[z + 1, g + 1]))
                push!(mapped_right, token)
            end
        end
        mapped = coefficient_image(value)
        _insert!(terms, (Tuple(mapped_left), Tuple(mapped_right)),
            isone(phase) ? mapped : mapped * phase)
        if advance !== nothing && (completed % 64 == 0 || completed == total)
            advance((coordinate..., "ALPHA_ACTION", "input_terms", completed,
                "total_input_terms", total, "output_terms", length(terms));
                observe_only=true, periodic_only=true)
        end
    end
    terms
end

function _apply_images(element::_CuntzElement, images; advance=nothing)
    cache = Dict{_Word,_CuntzElement}(() => _one_element())
    function word_image(word)
        get!(cache, word) do
            result = _one_element()
            for token in word
                result = _multiply(result, images[token])
            end
            result
        end
    end
    terms = _CuntzElement[]
    for (ordinal, ((left, right), value)) in enumerate(element.terms)
        advance === nothing || advance(("RHO_ACTION_TERM", ordinal,
            "input_terms", length(element.terms)))
        pair_advance = advance === nothing ? nothing :
            (completed, total) -> advance(("RHO_ACTION_TERM", ordinal,
                "input_terms", length(element.terms), "examined_word_pairs", completed,
                "total_word_pairs", total))
        push!(terms, _scale(value, _multiply(
            word_image(left), _star(word_image(right)); pair_advance=pair_advance)))
    end
    _sum_elements(terms)
end

function _check_rho_orthogonality_and_range(
        rho_images, alphabet_size, unitary_adjoint_count,
        advance, progress, coefficient_image)
    length(rho_images) == alphabet_size && alphabet_size > 0 ||
        reject("rho image family has the wrong complete generator domain")
    rho_adjoints = _star.(rho_images)
    # The checked coefficient image is fixed throughout this phase. Scalars
    # commute; Cuntz words do not. Only coefficient operands are canonicalized.
    # No product table escapes into covariance, F construction or persistence.
    zero_value = coefficient_image === nothing ? Q(0) : coefficient_image.zero
    coefficient_ids = Dict{Exact,Int}()
    products = Dict{_CoefficientPair,typeof(zero_value)}()
    product_requests = Ref(0)
    coefficient_id(value) = get!(coefficient_ids, value) do
        length(coefficient_ids) + 1
    end
    coefficient_product = coefficient_image === nothing ? nothing :
        function(left, right)
            product_requests[] += 1
            key = minmax(coefficient_id(left), coefficient_id(right))
            get!(products, key) do
                coefficient_image.lookup(left) * coefficient_image.lookup(right)
            end
        end
    advance((
        "ACTIVE_RHO_ORTHOGONALITY_BLOCK",
        "pair_checks", alphabet_size * (alphabet_size + 1) ÷ 2,
        "cached_rho_adjoint_count", length(rho_adjoints),
        "cached_unitary_adjoint_count", unitary_adjoint_count);
        observe_only=true)
    # These are actual adjoints, not caller-supplied inverse candidates.
    # (x_i^* x_j)^* = x_j^* x_i and delta_ij is real, so the checked
    # upper triangle proves the lower triangle. Every diagonal remains.
    # Field arithmetic is permitted only through the constructor's faithful
    # image; the inference is in the original exact Cuntz star algebra.
    for left in 1:alphabet_size, right in left:alphabet_size
        pair_profile = (
            "ACTIVE_RHO_ORTHOGONALITY_PAIR", left, right,
            "left_terms", length(rho_adjoints[left].terms),
            "right_terms", length(rho_images[right].terms))
        progress === nothing || advance((
            pair_profile..., "GROUPED_EXACT_MULTIPLY",
            "matched_contributions_classified", 0);
            observe_only=true, periodic_only=true)
        matched_advance = progress === nothing ? nothing :
            completed -> advance((
                pair_profile..., "GROUPED_EXACT_MULTIPLY",
                "matched_contributions_classified", completed);
                observe_only=true, periodic_only=true)
        grouped_advance = progress === nothing ? nothing :
            coordinate -> advance((pair_profile..., coordinate...);
                observe_only=true, periodic_only=true)
        scalar, term_count = if coefficient_image === nothing
            product = _multiply_grouped_exact(
                rho_adjoints[left], rho_images[right];
                matched_contribution_advance=matched_advance,
                grouped_stage_advance=grouped_advance)
            (_scalar_value(product, alphabet_size), length(product.terms))
        else
            terms = _multiply_grouped_coefficients(
                rho_adjoints[left], rho_images[right];
                coefficient_image=coefficient_image.lookup,
                coefficient_product=coefficient_product,
                zero_value=coefficient_image.zero,
                matched_contribution_advance=matched_advance,
                grouped_stage_advance=grouped_advance)
            (_scalar_value_terms(terms, alphabet_size, coefficient_image.zero),
             length(terms))
        end
        progress === nothing || advance((
            pair_profile..., "SCALAR_REDUCTION", "product_terms", term_count);
            observe_only=true, periodic_only=true)
        expected = coefficient_image === nothing ?
            (left == right ? Q(1) : Q(0)) :
            (left == right ? one(coefficient_image.zero) : coefficient_image.zero)
        scalar == expected ||
            reject("rho images do not preserve Cuntz orthogonality")
        advance(("RHO_ORTHOGONALITY", left, right))
        if coefficient_image !== nothing && right == alphabet_size
            GC.gc(true)
            coefficient_image.row_advance(left, alphabet_size)
        end
    end
    advance(("RHO_ORTHOGONALITY_DERIVED_BY_ADJOINT",
        "direct_relations", alphabet_size * (alphabet_size + 1) ÷ 2,
        "covered_relations", alphabet_size^2); observe_only=true)
    advance((
        "ACTIVE_RHO_RANGE_SUM",
        "image_count", length(rho_images),
        "cached_rho_adjoint_count", length(rho_adjoints));
        observe_only=true)
    if coefficient_image === nothing
        range_sum = _sum_elements(
            _multiply(rho_images[index], rho_adjoints[index])
            for index in eachindex(rho_images))
        _assert_equal(range_sum, _one_element(), alphabet_size,
            "rho images do not preserve the Cuntz range sum")
    else
        product_advance = progress === nothing ? nothing :
            function(stage)
                coordinate = if stage.state == "STARTED"
                    (
                        "ACTIVE_RHO_RANGE_PRODUCT_CONTRIBUTIONS",
                        stage.ordinal,
                        "image_count", stage.count,
                        "image_terms", stage.left_terms,
                        "adjoint_terms", stage.right_terms,
                    )
                elseif stage.state == "RETURNED"
                    (
                        "RHO_RANGE_PRODUCT_CONTRIBUTIONS_RETURNED",
                        stage.ordinal,
                        "image_count", stage.count,
                        "matched_contributions",
                        stage.matched_contributions,
                        "accumulated_output_keys",
                        stage.accumulated_output_keys,
                    )
                else
                    reject("grouped range product state changed")
                end
                advance(coordinate; observe_only=true)
            end
        terminal_stages = Set((
            "GROUPED_EXACT_CLASSIFICATION_RETURNED",
            "GROUPED_EXACT_VALUE_INTERNING_RETURNED",
            "GROUPED_EXACT_QUOTIENT_REDUCTION_RETURNED",
        ))
        grouped_advance = progress === nothing ? nothing :
            function(coordinate)
                terminal = coordinate[1] in terminal_stages
                tag = terminal ?
                    "RHO_RANGE_GLOBAL_STAGE_RETURNED" :
                    "ACTIVE_RHO_RANGE_GLOBAL_STAGE"
                advance((tag, coordinate...);
                    observe_only=true, periodic_only=!terminal)
            end
        range_scalar = _scalar_value_grouped_coefficients(
            collect(zip(rho_images, rho_adjoints)), alphabet_size;
            coefficient_image=coefficient_image.lookup,
            coefficient_product=coefficient_product,
            zero_value=coefficient_image.zero,
            grouped_stage_advance=grouped_advance,
            product_stage_advance=product_advance)
        range_scalar == one(coefficient_image.zero) ||
            reject("rho images do not preserve the Cuntz range sum")
        advance(("RHO_COEFFICIENT_PRODUCTS_RETURNED",
            "product_requests", product_requests[],
            "unique_products", length(products),
            "operand_coefficients", length(coefficient_ids)); observe_only=true)
    end
    advance(("RHO_RANGE_SUM",))
    nothing
end

"""Check both covariance relations on the specified elements (all by default).

This is a relation evaluator, not a group-closure certificate. Only the
validated constructor below infers full covariance from group generators.
"""
function _check_rho_covariance(context, advance; coefficient_image=nothing,
        group_elements=0:(context.invariants.order - 1))
    n = context.invariants.order
    elements = collect(group_elements)
    all(g -> g isa Int && 0 <= g < n, elements) &&
        length(unique(elements)) == length(elements) &&
        (n == 1 || !isempty(elements)) || reject("invalid covariance element selection")
    alphabet_size = context.alphabet_size
    unitaries = context.unitaries
    rho_images = context.rho_images
    generators = vcat(context.s_generators, context.t_generators)
    lookup = coefficient_image === nothing ? identity :
        (hasproperty(coefficient_image, :path_lookup) ?
            coefficient_image.path_lookup : coefficient_image.lookup)
    zero_value = coefficient_image === nothing ? Q(0) : coefficient_image.zero
    advance((
        "ACTIVE_RHO_COVARIANCE_BLOCK",
        "pair_checks", length(elements) * alphabet_size,
        "relation_checks", 2 * length(elements) * alphabet_size,
        "unitary_max_terms",
        maximum(length(unitary.terms) for unitary in unitaries),
        "rho_min_terms",
        minimum(length(image.terms) for image in rho_images),
        "rho_max_terms",
        maximum(length(image.terms) for image in rho_images));
        observe_only=true)
    # The source and derived coefficients already crossed exact embedded
    # replay. Apply the same word operations in that fixed faithful image;
    # conjugate source phases before mapping, never via a field's default conj.
    mapped_images = [Dict{_Monomial,typeof(zero_value)}(
        key => lookup(value) for (key, value) in image.terms) for image in rho_images]
    for g in elements
        action = _matrix_unit_action(unitaries[g + 1], alphabet_size;
            coefficient_image=lookup)
        for token in 1:alphabet_size
            _assert_equal(
                _alpha_terms(context, g, rho_images[token];
                    coefficient_image=lookup, zero_value=zero_value, advance=advance,
                    coordinate=("ALPHA_RHO_COVARIANCE", g, token)), mapped_images[token],
                alphabet_size, "alpha_g rho = rho covariance failed")
            advance(("ALPHA_RHO_COVARIANCE", g, token))
            # Alpha of this input is one weighted generator, so its complete
            # rho image is a scalar multiple of the corresponding checked image.
            (left, right), weight = only(_alpha_terms(context, g, generators[token]))
            length(left) == 1 && isempty(right) ||
                reject("covariance alpha input is not one weighted generator")
            mapped_weight = lookup(weight)
            rho_after_alpha = Dict{_Monomial,typeof(zero_value)}()
            for (key, value) in mapped_images[only(left)]
                _insert!(rho_after_alpha, key,
                    isone(mapped_weight) ? value : mapped_weight * value)
            end
            conjugated_rho = _conjugate_matrix_unit_terms(
                rho_images[token], action; advance=advance,
                coefficient_image=lookup, zero_value=zero_value,
                coordinate=("RHO_ALPHA_COVARIANCE", g, token))
            _assert_equal(
                rho_after_alpha, conjugated_rho, alphabet_size,
                "rho alpha_g = Ad(U_g) rho covariance failed")
            advance(("RHO_ALPHA_COVARIANCE", g, token))
        end
    end
    nothing
end

function _build_context(
        invariants, advance, progress; coefficient_image=nothing)
    n = invariants.order
    group = _group(invariants)
    alphabet_size = 2 * n
    s_generators = [_generator(_token_s(n, g)) for g in 0:(n - 1)]
    t_generators = [_generator(_token_t(n, z)) for z in 0:(n - 1)]
    unitaries = [_unitary(
        invariants, s_generators, t_generators, g; group=group)
        for g in 0:(n - 1)]
    # Adjoint construction conjugates every exact coefficient.  These
    # elements are not mutated during one construction context, so compute
    # each adjoint once and reuse it in every retained equation.
    unitary_adjoints = _star.(unitaries)

    advance((
        "ACTIVE_UNITARY_RELATION_BLOCK",
        "relation_checks", n^2 + 2 * n,
        "cached_unitary_adjoint_count", length(unitary_adjoints));
        observe_only=true)
    for g in 0:(n - 1)
        _assert_equal(
            _multiply(unitary_adjoints[g + 1], unitaries[g + 1]),
            _one_element(), alphabet_size,
            "U representation left unitarity failed")
        advance(("U_LEFT_UNITARITY", g))
        _assert_equal(
            _multiply(unitaries[g + 1], unitary_adjoints[g + 1]),
            _one_element(), alphabet_size,
            "U representation right unitarity failed")
        advance(("U_RIGHT_UNITARITY", g))
    end
    for g in 0:(n - 1), h in 0:(n - 1)
        _assert_equal(
            _multiply(unitaries[g + 1], unitaries[h + 1]),
            unitaries[_group_add(group, g, h) + 1], alphabet_size,
            "U representation product failed")
        advance(("U_PRODUCT", g, h))
    end

    # Fail closed on the complete U relations before constructing the larger
    # rho images.  The next non-counting landmark separates this setup from
    # the retained rho equations without changing their denominator.
    advance((
        "ACTIVE_RHO_IMAGE_CONSTRUCTION",
        "image_count", alphabet_size,
        "cached_unitary_adjoint_count", length(unitary_adjoints));
        observe_only=true)
    rho_s_prefixes = _CuntzElement[]
    rho_images = _rho_generator_images(
        invariants, s_generators, t_generators, unitary_adjoints;
        coefficient_image=coefficient_image, s_prefixes=rho_s_prefixes, group=group)
    context = (
        invariants = invariants,
        group = group,
        alphabet_size = alphabet_size,
        s_generators = s_generators,
        t_generators = t_generators,
        unitaries = unitaries,
        rho_images = rho_images,
        rho_s_prefixes = rho_s_prefixes,
    )

    _check_rho_orthogonality_and_range(
        rho_images, alphabet_size, length(unitary_adjoints),
        advance, progress, coefficient_image)
    # Range-only adjoints and product tables have left their private phase.
    # The checked coefficient image remains available for covariance.
    GC.gc(true)

    # Base validation proves alpha is a group action. The complete U product
    # table and rho Cuntz relations above are retained, including nongenerators.
    # On this locus alpha_g*rho=rho and rho*alpha_g=Ad(U_g)*rho extend from
    # every factor generator by composition. No arbitrary context gets this
    # inference through the relation evaluator's default all-element call.
    group_generators = _group_generators(group)
    _check_rho_covariance(context, advance; coefficient_image=coefficient_image,
        group_elements=group_generators)
    advance(("RHO_COVARIANCE_DERIVED_BY_GROUP_LAW",
        "group_generators", Tuple(group_generators),
        "direct_relations", 2 * alphabet_size * length(group_generators),
        "covered_relations", 2 * alphabet_size * n); observe_only=true)
    context
end

function _inclusion_basis(context, left, right, target)
    n = context.invariants.order
    rho = n
    if left == 0
        return target == right ? [_one_element()] : _CuntzElement[]
    elseif right == 0
        return target == left ? [_one_element()] : _CuntzElement[]
    elseif left < n && right < n
        return target == _group_add(_context_group(context), left, right) ?
            [_one_element()] : _CuntzElement[]
    elseif left < n && right == rho
        return target == rho ? [_one_element()] : _CuntzElement[]
    elseif left == rho && right < n
        return target == rho ?
            [context.unitaries[right + 1]] : _CuntzElement[]
    elseif left == rho && right == rho && target < n
        return [context.s_generators[target + 1]]
    elseif left == rho && right == rho && target == rho
        return copy(context.t_generators)
    end
    _CuntzElement[]
end

function _object_action(context, object, element; advance=nothing)
    object < context.invariants.order ?
        _CuntzElement(_alpha_terms(context, object, element)) :
        _apply_images(element, context.rho_images; advance=advance)
end

function _rho_unitary_image(context, g)
    invariants = context.invariants
    n = invariants.order
    0 <= g < n || reject("rho unitary index changed")
    group = _context_group(context)
    s, t, u = context.s_generators, context.t_generators, context.unitaries
    pieces = [_multiply(s[_group_sub(group, h, g) + 1], _star(s[h + 1]))
              for h in 0:(n - 1)]
    for w in 0:(n - 1)
        phase = invariants.a[g + 1] * conj(invariants.pairing[g + 1, w + 1])
        push!(pieces, _scale(phase, _multiply(
            _multiply(t[_group_add(group, w, g) + 1], u[g + 1]), _star(t[w + 1]))))
    end
    _sum_elements(pieces)
end

function _check_rho_unitary_generator(context, expected, image, advance; g=1)
    n = context.invariants.order
    0 < g < n || reject("nontrivial group generator required")
    # All source and rho coefficients already have exactly replayed images.
    # Extend that same map by products/signs, rejecting inconsistent collisions;
    # neither new algebraic roots nor an approximate embedding are introduced.
    lookup = Dict{Exact,typeof(image.zero)}(Q(0) => image.zero, Q(1) => one(image.zero))
    function remember(raw, value)
        haskey(lookup, raw) && lookup[raw] != value &&
            reject("rho unitary acquired inconsistent coefficient coordinates")
        lookup[raw] = value
    end
    for element in context.rho_images, value in values(element.terms)
        remember(value, image.path_lookup(value))
        remember(conj(value), image.path_lookup(conj(value)))
    end
    pairs = Tuple{_CuntzElement,_CuntzElement}[]
    for (ordinal, ((left, right), weight)) in enumerate(context.unitaries[g + 1].terms)
        length(left) == length(right) == 1 ||
            reject("unitary matrix-unit support changed")
        source = context.rho_images[only(left)]
        weight_image = image.path_lookup(weight)
        for value in values(source.terms)
            remember(weight * value, weight_image * image.path_lookup(value))
        end
        push!(pairs, (_scale(weight, source), _star(context.rho_images[only(right)])))
        advance(("RHO_UNITARY_PRODUCT", ordinal, "total", 2n);
            observe_only=true, periodic_only=true)
    end
    for w in 0:(n - 1)
        weight = context.invariants.a[g + 1] * conj(context.invariants.pairing[g + 1, w + 1])
        weight_image = image.invariants.a[g + 1].image *
            image.invariants.pairing[g + 1, w + 1].conjugate_image
        for value in values(context.unitaries[g + 1].terms)
            remember(weight * value, weight_image * image.path_lookup(value))
        end
    end
    for value in values(expected.terms)
        haskey(lookup, value) || reject("unmapped rho unitary coefficient")
        remember(-value, -lookup[value])
    end
    push!(pairs, (_scale(Q(-1), expected), _one_element()))
    value = _scalar_value_grouped_coefficients(pairs, context.alphabet_size;
        coefficient_image=value -> lookup[value], zero_value=image.zero,
        grouped_stage_advance=coordinate -> advance(coordinate; observe_only=true,
            periodic_only=!startswith(first(coordinate), "GROUPED_")))
    iszero(value) || reject("complete rho unitary generator identity failed")
    nothing
end

"""Check every generating relation before replacing expanded rho(U_g).

The complete context has established the U group law and that rho is a unital
*-homomorphism. The explicit W_g above acts on every Cuntz generator as
W_g S_h = S_(h-g) and W_g T_w = p(g,w) T_(w+g) U_g, where
p(g,w) = a(g) conjugate(pairing(g,w)). Complete range and the checked phase
recurrences give W_s W_h = W_(h+s) for each coordinate generator s and every h.
Thus W_0 = 1 and the full identities W_s = rho(U_s) imply W_g = rho(U_g)
for all g by generation, including wrapped coordinates and group relations.
The cyclic default uses s=1; a product requires all its radix generators.
No F equation is sampled or omitted.
"""
function _checked_rho_unitary_images(context, image, progress)
    n = context.invariants.order
    n > 1 || reject("nontrivial cyclic generator required")
    group = _context_group(context)
    generators = _group_generators(group)
    total = 1 + length(generators) * (1 + n^2)
    _run_counted_progress_stage(progress, "CUNTZ_RHO_UNITARY_REPLAY", total) do advance
        images = [_rho_unitary_image(context, g) for g in 0:(n - 1)]
        _assert_equal(images[1], _one_element(), context.alphabet_size,
            "rho unitary identity element changed")
        advance(("RHO_UNITARY_IDENTITY", 0))
        invariants = context.invariants
        phase(g, w) = invariants.a[g + 1] * conj(invariants.pairing[g + 1, w + 1])
        for s in generators
            advance(("RHO_UNITARY_GENERATOR", s); observe_only=true)
            _check_rho_unitary_generator(context, images[s + 1], image, advance; g=s)
            advance(("RHO_UNITARY_GENERATOR", s))
            for h in 0:(n - 1), w in 0:(n - 1)
                phase(_group_add(group, h, s), w) ==
                    phase(h, w) * phase(s, _group_add(group, w, h)) ||
                    reject("rho unitary group phase recurrence failed")
                advance(("RHO_UNITARY_PHASE_RECURRENCE", s, h, w))
            end
        end
        images
    end
end

"""Check the complete word span of an already orthonormal right path family.

The compiler first proves the Cuntz action is a unital *-homomorphism and
checks every inclusion-family inner product. Hence its composed right paths
are orthonormal. Prefix-free unit left words are an orthonormal family too.
Equal cardinality and complete right-support containment then give a square
coefficient matrix V with V*V = I, so VV* = I. Every left path is therefore
reconstructed by its right-path coordinates without multiplying out VV*.
This helper checks span and dimension, NOT the upstream orthogonality premise.
"""
function _pure_word_span(left_paths, right_basis)
    length(left_paths) == length(right_basis) ||
        reject("pure-word path dimensions differ")
    words = _Word[]
    for path in left_paths
        length(path[4].terms) == 1 || reject("left path is not one pure word")
        (left, right), coefficient = only(path[4].terms)
        isempty(right) && isone(coefficient) || reject("left path is not a unit word")
        push!(words, left)
    end
    for i in eachindex(words), j in eachindex(words)
        i == j && continue
        _matching_prefix(words[i], words[j]) &&
            reject("pure left paths are not prefix-free")
    end
    allowed = Set(words)
    for vector in right_basis, ((left, right), _coefficient) in vector.terms
        isempty(right) && left in allowed ||
            reject("right path is outside the complete pure-word span")
    end
    allowed
end

function _path_coordinates(
        context, basis, adjoint_basis, value, advance, prefix;
        orthonormal_word_span=nothing)
    alphabet_size = context.alphabet_size
    length(adjoint_basis) == length(basis) ||
        reject("fusion path adjoint-basis dimension changed")
    if orthonormal_word_span !== nothing
        length(value.terms) == 1 || reject("pure-word path changed")
        (word, right), weight = only(value.terms)
        isempty(right) && isone(weight) && word in orthonormal_word_span ||
            reject("pure-word coordinate request changed")
        coefficients = Exact[]
        for index in eachindex(basis)
            push!(coefficients, conj(get(basis[index].terms, (word, ()), Q(0))))
            advance((prefix..., "PATH_COORDINATE", index))
        end
        advance((prefix..., "PATH_REPLAY_DERIVED_FROM_ORTHONORMAL_SPAN"))
        return coefficients
    end
    coefficients = Exact[]
    for (index, adjoint) in enumerate(adjoint_basis)
        push!(coefficients, _scalar_value(
            _multiply(adjoint, value), alphabet_size))
        advance((prefix..., "PATH_COORDINATE", index))
    end
    replay = _sum_elements(
        _scale(coefficients[index], basis[index])
        for index in eachindex(basis))
    _assert_equal(replay, value, alphabet_size,
        "fusion paths do not span the same exact intertwiner")
    advance((prefix..., "PATH_REPLAY"))
    coefficients
end

"""Compile complete fusion N/F, with explicit group factors or cyclic default."""
function construct_cyclic_near_group_category(
        invariants;
        ring=nothing,
        category=nothing,
        progress=nothing)
    _run_progress_stage(
        () -> validate_cyclic_near_group_invariants(
            invariants; progress=progress), progress,
        "CUNTZ_INVARIANT_REPLAY", 1)
    _construct_validated_cyclic_near_group_category(
        invariants; ring=ring, category=category, progress=progress)
end

"""Internal construction worker for an invariant checked by the caller.

Only strict artifact consumers should call this after
`validate_cyclic_near_group_invariants` has returned in the same process.
Ordinary callers must use `construct_cyclic_near_group_category`, which owns
the exact source-equation replay.
"""
function _construct_validated_cyclic_near_group_category(
        invariants;
        ring=nothing,
        category=nothing,
        progress=nothing,
        coefficient_image=nothing)
    _require_invariant_fields(invariants)
    n = invariants.order
    # Count directly evaluated predicates, not adjoint/group-law derivations.
    context_checks = 3 * n^2 + 3 * n + 1 +
        4 * n * length(_group_generators(_group(invariants)))
    context = _run_counted_progress_stage(
        advance -> _build_context(
            invariants, advance, progress;
            coefficient_image=coefficient_image),
        progress,
        "CUNTZ_ENDOMORPHISM_REPLAY", context_checks)
    rho_unitary_images = n > 1 && coefficient_image !== nothing &&
            hasproperty(coefficient_image, :path_lookup) ?
        _checked_rho_unitary_images(context, coefficient_image, progress) : nothing
    objects = collect(0:n)
    rho = n
    labels = [object == rho ? "rho" : "g$object" for object in objects]
    unit = "g0"
    group_name = _group_orders(invariants) === nothing ? "Z$(n)" :
        (isempty(invariants.group_orders) ? "Z1" : join(("Z$q" for q in invariants.group_orders), "x"))
    ring_name = ring === nothing ? "$(group_name)+$(n)-near-group-ring" : String(ring)
    category_name = category === nothing ?
        "$(group_name)+$(n)-Cuntz-exact-gauge" : String(category)
    isempty(ring_name) && reject("ring label must be nonempty")
    isempty(category_name) && reject("category label must be nonempty")
    bases = Dict{NTuple{3,Int},Vector{_CuntzElement}}()
    fusion = Dict{NTuple{3,String},Int}()
    _run_counted_progress_stage(
            progress, "CUNTZ_FUSION_BASIS", (n + 1)^3) do advance
        for left in objects, right in objects, target in objects
            basis = _inclusion_basis(context, left, right, target)
            bases[(left, right, target)] = basis
            if !isempty(basis)
                fusion[(labels[left + 1], labels[right + 1],
                        labels[target + 1])] = length(basis)
            end
            advance((left, right, target))
        end
    end

    # Check each complete inclusion family once, including orthogonality across
    # distinct simple targets.  Later right-associated path families are
    # orthonormal without another Cuntz Gram calculation: their vectors have
    # the form a(u[f,gamma]) * v[f,delta], the checked Cuntz action a is a
    # unital *-homomorphism, and hence their inner products reduce to the two
    # inclusion-family Kronecker deltas.  This moves a repeated block-local
    # theorem consequence to one explicit exact premise check.
    fusion_family_orthonormality_count = 0
    for left in objects, right in objects
        family_dimension = sum(
            length(bases[(left, right, target)])
            for target in objects; init=0)
        fusion_family_orthonormality_count += family_dimension^2
    end
    _run_counted_progress_stage(
            progress, "CUNTZ_FUSION_FAMILY_ORTHONORMALITY",
            fusion_family_orthonormality_count) do advance
        for left in objects, right in objects
            family = Tuple{Int,Int,_CuntzElement}[]
            for target in objects
                for (ordinal, vector) in
                        enumerate(bases[(left, right, target)])
                    push!(family, (target, ordinal, vector))
                end
            end
            adjoints = [_star(row[3]) for row in family]
            for first in eachindex(family), second in eachindex(family)
                inner = _scalar_value(
                    _multiply(adjoints[first], family[second][3]),
                    context.alphabet_size)
                inner == (first == second ? Q(1) : Q(0)) ||
                    reject("complete fusion inclusion family is not orthonormal")
                advance((
                    left, right,
                    family[first][1], family[first][2],
                    family[second][1], family[second][2]))
            end
        end
    end

    fblocks = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},Exact}}()
    nonunit = [object for object in objects if object != 0]
    # A path-dimension cutoff can hide algebraically expensive smaller blocks.
    # One aggregate denominator exposes every exact Gram/path operation without
    # emitting a STARTED/RETURNED pair for each of the outer blocks.
    exact_operation_count = 0
    for a in nonunit, b in nonunit, c in nonunit, d in objects
        path_dimension = sum(
            length(bases[(a, b, e)]) * length(bases[(e, c, d)])
            for e in objects; init=0)
        exact_operation_count += path_dimension^2 + path_dimension
    end
    compile_blocks = function(advance)
        compile_exact_operations = function(exact_advance)
            for a in nonunit, b in nonunit, c in nonunit
                right_action_plan = Tuple{Int,Vector{_CuntzElement}}[]
                for f in objects
                    first_basis = bases[(b, c, f)]
                    isempty(first_basis) && continue
                    any(!isempty(bases[(a, f, d)]) for d in objects) ||
                        continue
                    push!(right_action_plan, (f, first_basis))
                end
                right_action_count = sum(
                    length(first_basis)
                    for (_f, first_basis) in right_action_plan; init=0)
                if progress !== nothing && a == rho && right_action_count > 0
                    exact_advance((
                        a, b, c, "ACTIVE_RIGHT_ACTION_GROUP",
                        "object_action_count", right_action_count);
                        observe_only=true)
                end
                acted_first_bases = Dict{Int,Vector{_CuntzElement}}()
                for (f, first_basis) in right_action_plan
                    action_advance = progress === nothing ? nothing :
                        coordinate -> exact_advance((a, b, c, f, coordinate...);
                            observe_only=true, periodic_only=true)
                    acted_first_bases[f] = if a == b == rho && c < rho &&
                            rho_unitary_images !== nothing
                        f == rho && length(first_basis) == 1 &&
                            only(first_basis).terms == context.unitaries[c + 1].terms ||
                            reject("rho unitary inclusion basis changed")
                        [rho_unitary_images[c + 1]]
                    else
                        [_object_action(context, a, first_map; advance=action_advance)
                         for first_map in first_basis]
                    end
                end
                for d in objects
                    left_path_dimension = sum(
                        length(bases[(a, b, e)]) * length(bases[(e, c, d)])
                        for e in objects; init=0)
                    right_path_dimension = sum(
                        length(bases[(b, c, f)]) * length(bases[(a, f, d)])
                        for f in objects; init=0)
                    if left_path_dimension == 0 && right_path_dimension == 0
                        advance((a, b, c, d))
                        continue
                    end
                    left_path_dimension == right_path_dimension ||
                        reject("left and right fusion-path dimensions differ")
                    block_prefix = (a, b, c, d)
                    path_dimension = left_path_dimension
                    if progress !== nothing && path_dimension > 1
                        exact_advance((
                            block_prefix..., "ACTIVE_HIGH_COST_BLOCK",
                            "path_dimension", path_dimension,
                            "exact_operations",
                            path_dimension^2 + path_dimension,
                            "derived_right_gram_entries",
                            path_dimension^2);
                        observe_only=true)
                    end
                    left_paths = Tuple{Int,Int,Int,_CuntzElement}[]
                    right_paths = Tuple{Int,Int,Int,_CuntzElement}[]
                    for e in objects
                        for (alpha, first_map) in enumerate(bases[(a, b, e)])
                            for (beta, second_map) in enumerate(
                                    bases[(e, c, d)])
                                push!(left_paths, (
                                    e, alpha, beta,
                                    _multiply(first_map, second_map)))
                            end
                        end
                    end
                    for (f, _first_basis) in right_action_plan
                        acted_first_basis = acted_first_bases[f]
                        second_basis = bases[(a, f, d)]
                        isempty(second_basis) && continue
                        for (gamma, acted_first_map) in
                                enumerate(acted_first_basis)
                            for (delta, second_map) in enumerate(second_basis)
                                push!(right_paths, (
                                    f, gamma, delta,
                                    # rho(S_g) = prefix_g U_g*. The context
                                    # already checked U_g* U_g = 1 exactly.
                                    a == b == c == d == rho && f < rho ?
                                        context.rho_s_prefixes[f + 1] :
                                        _multiply(acted_first_map, second_map)))
                            end
                        end
                    end
                    length(left_paths) == length(right_paths) ==
                        path_dimension ||
                        reject("fusion-path construction dimension changed")
                    right_basis = [path[4] for path in right_paths]
                    right_adjoint_basis = [
                        _star(vector) for vector in right_basis]
                    orthonormal_word_span = if a == b == c == d == rho &&
                            coefficient_image !== nothing &&
                            hasproperty(coefficient_image, :path_lookup)
                        _pure_word_span(left_paths, right_basis)
                    else
                        nothing
                    end
                    if orthonormal_word_span !== nothing && progress !== nothing
                        exact_advance((block_prefix..., "ORTHONORMAL_WORD_SPAN",
                            "path_dimension", path_dimension,
                            "complete_coordinates", path_dimension^2,
                            "derived_left_replays", path_dimension,
                            "reconstruction_coefficient_products", 0); observe_only=true)
                    end
                    for (left_ordinal, (e, alpha, beta, left_map)) in
                            enumerate(left_paths)
                        coefficients = _path_coordinates(
                            context, right_basis, right_adjoint_basis,
                            left_map, exact_advance,
                            (block_prefix..., "LEFT_PATH", left_ordinal);
                            orthonormal_word_span=orthonormal_word_span)
                        for (index, (f, gamma, delta, _right_map)) in
                                enumerate(right_paths)
                            block = get!(
                                fblocks,
                                (labels[a + 1], labels[b + 1], labels[c + 1],
                                 labels[d + 1], labels[e + 1], labels[f + 1]),
                                Dict{NTuple{4,Int},Exact}())
                            key = (alpha, beta, gamma, delta)
                            haskey(block, key) &&
                                reject("F coordinate emitted twice")
                            block[key] = coefficients[index]
                        end
                    end
                    advance((a, b, c, d))
                end
            end
        end
        if progress === nothing
            compile_exact_operations(_coordinate -> nothing)
        else
            _run_counted_progress_stage(
                compile_exact_operations, progress,
                "CUNTZ_F_EXACT_OPERATIONS", exact_operation_count)
        end
    end
    _run_counted_progress_stage(
        compile_blocks, progress, "CUNTZ_F_COMPILER", n^3 * (n + 1))

    (
        labels = labels,
        unit = unit,
        fusion = fusion,
        F = fblocks,
        R = Dict{
            NTuple{3,String},Dict{NTuple{2,Int},Exact}}(),
        ring = ring_name,
        category = category_name,
        maximum_multiplicity = maximum(values(fusion)),
        categorical_profile = "fusion_category",
        source_branch = invariants.source_branch,
    )
end

"""Compile the calibrated exact `Z3+3` system through the generic compiler."""
function construct_z3_plus_3_category(
        invariants=z3_plus_3_invariants();
        ring="Z3+3-near-group-ring",
        category="Z3+3-Cuntz-exact-gauge",
        progress=nothing)
    _require_invariant_fields(invariants)
    invariants.order == 3 && invariants.multiplicity == 3 ||
        reject("the Z3+3 wrapper requires order and multiplicity three")
    construct_cyclic_near_group_category(
        invariants; ring=ring, category=category, progress=progress)
end

end
