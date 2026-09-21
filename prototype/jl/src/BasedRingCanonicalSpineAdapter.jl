"""Proposal-only bridge from ADR 0036 evidence to the current scalar identity context.

This module is intentionally outside ``ScalarIdentity.jl``.  It lets differential tests
compare normalized exact evidence with the current complete F/R context
without changing any product load path or entrypoint.  Reconstructing an
existing based-ring identity does not certify a category; this bridge has no
admission, writer, or product authority.
"""
module BasedRingCanonicalSpineAdapter

using ..BasedRingCanonicalSAT
using ..BasedRingCanonicalIntegration
using ..ScalarIdentity

export canonical_orbit_context_from_normalized

function canonical_orbit_context_from_normalized(
        labels, unit, Nrows, canonical_payload,
        canonical_to_source_labels,
        canonical_label_image_permutations)
    problem = BasedRingCanonicalSAT.prepare_problem(labels, unit, Nrows)
    canonical_payload isa AbstractDict &&
        get(canonical_payload, "schema", "") ==
            ScalarIdentity.BASED_RING_KEY_SCHEMA &&
        get(canonical_payload, "canonicalization", "") ==
            ScalarIdentity.BASED_RING_CANONICALIZATION ||
        error("normalized context has the wrong canonical payload profile")
    canonical_labels = String.(canonical_payload["labels"])
    canonical_labels == string.(1:length(problem.labels)) &&
        String(canonical_payload["unit"]) == "1" ||
        error("normalized context changed the canonical label layout")
    canonical_to_source_labels isa AbstractVector &&
        length(canonical_to_source_labels) == length(problem.labels) ||
        error("normalized pullback has the wrong rank")
    source_position = Dict(
        label => index for (index, label) in enumerate(problem.labels))
    all(
        label isa AbstractString &&
            String(label) in keys(source_position)
        for label in canonical_to_source_labels) ||
        error("normalized pullback uses an unknown source label")
    primary = Int[
        source_position[String(label)]
        for label in canonical_to_source_labels]
    BasedRingCanonicalSAT.admissible(problem, primary) ||
        error("normalized pullback is not unit/duality compatible")
    candidate = BigInt.(canonical_payload["canonical_cell_vector"])
    BasedRingCanonicalSAT.cell_vector(problem, primary) == candidate ||
        error("normalized pullback does not realize canonical N")

    canonical_position = Dict(
        label => index for (index, label) in enumerate(canonical_labels))
    canonical_label_image_permutations isa AbstractVector &&
        !isempty(canonical_label_image_permutations) ||
        error("normalized context has no automorphism action")
    numeric_automorphisms = Vector{Vector{Int}}()
    for raw in canonical_label_image_permutations
        raw isa AbstractVector && length(raw) == length(canonical_labels) &&
            all(
                label isa AbstractString &&
                    String(label) in keys(canonical_position)
                for label in raw) ||
            error("normalized automorphism is not a canonical permutation")
        push!(numeric_automorphisms, Int[
            canonical_position[String(label)] for label in raw])
    end
    Tuple.(numeric_automorphisms) ==
        sort(unique(Tuple.(numeric_automorphisms))) ||
        error("normalized automorphism action is duplicated or unordered")

    # If sigma = p^-1 q, then q = p sigma.  Reconstructing every q from the
    # supplied action independently replays both the exact payload order and
    # the legacy-primary choice.
    minimizers = [
        Int[primary[sigma[index]] for index in eachindex(sigma)]
        for sigma in numeric_automorphisms
    ]
    sort!(minimizers; by = Tuple)
    reconstructed_payload = BasedRingCanonicalSAT.canonical_payload(
        problem, candidate, primary, minimizers)
    ScalarIdentity.CanonicalIdentity.canonical_bytes(reconstructed_payload) ==
        ScalarIdentity.CanonicalIdentity.canonical_bytes(canonical_payload) ||
        error("normalized context does not reproduce canonical payload")
    normalized = BasedRingCanonicalIntegration.normalized_context(
        problem, candidate, minimizers;
        canonical_payload = canonical_payload)
    normalized["canonical_to_source_labels"] ==
        String.(canonical_to_source_labels) ||
        error("normalized context does not use the legacy primary")
    normalized["canonical_label_image_permutations"] ==
        [String.(row) for row in canonical_label_image_permutations] ||
        error("normalized context does not contain complete Aut(N)")

    ScalarIdentity._orbit_context((
        payload = canonical_payload,
        canonical_to_source = String.(canonical_to_source_labels),
        canonical_automorphisms = numeric_automorphisms,
    ))
end

end
