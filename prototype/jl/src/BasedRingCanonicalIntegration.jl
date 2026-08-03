"""Independent Julia normalization for the proposal-only ADR 0036 context.

The complete minimizer list is already evidence for the exact automorphism
order in the unchanged based-ring payload.  This module independently derives
the legacy coordinate pullback and complete canonical fusion-rule
automorphism action.  It mints no identity and has no admission, writer, or
product authority.
"""
module BasedRingCanonicalIntegration

using ..BasedRingCanonicalSAT

export legacy_primary, canonical_automorphisms, normalized_context

const LEGACY_PRIMARY_SELECTOR = "legacy-exhaustive-primary@v1"
const AUTOMORPHISM_REPRESENTATION =
    "complete-canonical-label-image-permutations@v1"

function _legacy_mapping_key(problem::RelabelingProblem, mapping)
    mapping = Int.(mapping)
    admissible(problem, mapping) ||
        error("legacy primary candidate is inadmissible")
    ring_rank = length(problem.labels)
    source_to_target = zeros(Int, ring_rank)
    for (target, source) in enumerate(mapping)
        source_to_target[source] == 0 ||
            error("legacy primary candidate is not injective")
        source_to_target[source] = target
    end
    all(source_to_target .> 0) ||
        error("legacy primary candidate is not surjective")

    nonunit = Int[
        source for source in 1:ring_rank
        if source != problem.unit_index
    ]
    self_dual = Int[
        source for source in nonunit
        if problem.dual[source] == source
    ]
    dual_pairs = Tuple{Int,Int}[
        (source, problem.dual[source])
        for source in nonunit
        if source < problem.dual[source]
    ]
    first_pair = 2 + length(self_dual)
    target_pairs = Tuple{Int,Int}[
        (first_pair + 2index, first_pair + 2index + 1)
        for index in 0:(length(dual_pairs) - 1)
    ]
    target_pair_position = Dict(
        Set(pair) => index
        for (index, pair) in enumerate(target_pairs))
    pair_order = Int[]
    orientation = 0
    for (index, (left, right)) in enumerate(dual_pairs)
        images = (source_to_target[left], source_to_target[right])
        pair_index = get(target_pair_position, Set(images), 0)
        pair_index > 0 ||
            error("mapping does not preserve the target dual layout")
        push!(pair_order, pair_index)
        images[1] == target_pairs[pair_index][2] &&
            (orientation |= 1 << (index - 1))
    end
    (
        Tuple(source_to_target[source] for source in self_dual),
        Tuple(pair_order),
        orientation,
    )
end

function _checked_minimizers(problem, candidate, minimizers)
    candidate = BigInt.(candidate)
    normalized = [Int.(mapping) for mapping in minimizers]
    tuples = Tuple.(normalized)
    tuples == sort(unique(tuples)) && !isempty(tuples) &&
        all(cell_vector(problem, mapping) == candidate
            for mapping in normalized) ||
        error("invalid complete minimizer set")
    normalized
end

function legacy_primary(problem, candidate, minimizers)
    checked = _checked_minimizers(problem, candidate, minimizers)
    checked[argmin([_legacy_mapping_key(problem, mapping)
                    for mapping in checked])]
end

function _inverse_permutation(mapping)
    inverse = zeros(Int, length(mapping))
    for (source, target) in enumerate(mapping)
        1 <= target <= length(mapping) && inverse[target] == 0 ||
            error("invalid permutation")
        inverse[target] = source
    end
    all(inverse .> 0) || error("permutation is not surjective")
    inverse
end

_compose(left, right) = Int[
    left[right[index]] for index in eachindex(right)]

function canonical_automorphisms(
        problem, candidate, minimizers, primary;
        canonical_payload)
    checked = _checked_minimizers(problem, candidate, minimizers)
    primary = Int.(primary)
    primary in checked || error("primary is not a complete minimizer")
    primary_inverse = zeros(Int, length(primary))
    for (target, source) in enumerate(primary)
        primary_inverse[source] = target
    end
    all(primary_inverse .> 0) || error("primary has no inverse")
    automorphisms = [
        Int[primary_inverse[source] for source in mapping]
        for mapping in checked
    ]
    tuples = sort(unique(Tuple.(automorphisms)))
    automorphisms = [collect(tuple) for tuple in tuples]
    length(automorphisms) == canonical_payload["automorphism_order"] ||
        error("derived automorphism set has the wrong order")

    canonical_problem = prepare_problem(
        String.(canonical_payload["labels"]),
        String(canonical_payload["unit"]),
        canonical_payload["N"])
    expected = BigInt.(candidate)
    identity = collect(1:length(problem.labels))
    identity in automorphisms ||
        error("derived automorphism set omits the identity")
    all(
        admissible(canonical_problem, mapping) &&
        cell_vector(canonical_problem, mapping) == expected
        for mapping in automorphisms) ||
        error("derived permutation does not preserve canonical N")
    automorphism_set = Set(Tuple.(automorphisms))
    all(
        Tuple(_compose(left, right)) in automorphism_set
        for left in automorphisms for right in automorphisms) ||
        error("derived automorphism set is not closed")
    all(
        Tuple(_inverse_permutation(mapping)) in automorphism_set
        for mapping in automorphisms) ||
        error("derived automorphism set omits an inverse")
    automorphisms
end

function normalized_context(
        problem, candidate, minimizers;
        canonical_payload)
    primary = legacy_primary(problem, candidate, minimizers)
    automorphisms = canonical_automorphisms(
        problem, candidate, minimizers, primary;
        canonical_payload = canonical_payload)
    canonical_labels = String.(canonical_payload["labels"])
    Dict{String,Any}(
        "selector" => LEGACY_PRIMARY_SELECTOR,
        "canonical_to_source_labels" => String[
            problem.labels[source] for source in primary],
        "automorphism_representation" => AUTOMORPHISM_REPRESENTATION,
        "canonical_label_image_permutations" => [
            String[canonical_labels[index] for index in mapping]
            for mapping in automorphisms
        ],
    )
end

end

