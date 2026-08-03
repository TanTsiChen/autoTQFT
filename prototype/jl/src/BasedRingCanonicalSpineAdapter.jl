"""Proposal-only bridge from ADR 0036 evidence to the current Spine context.

This module is intentionally outside ``Spine.jl``.  It lets differential tests
compare normalized exact evidence with the current exhaustive F/R context
without changing any product load path or entrypoint.  It mints no identity
and has no admission, writer, or product authority.
"""
module BasedRingCanonicalSpineAdapter

using ..BasedRingCanonicalSAT
using ..BasedRingCanonicalIntegration
using ..Spine

export canonical_orbit_context_from_normalized

function canonical_orbit_context_from_normalized(
        labels, unit, Nrows, canonical_payload,
        canonical_to_source_labels,
        canonical_label_image_permutations)
    problem = BasedRingCanonicalSAT.prepare_problem(labels, unit, Nrows)
    canonical_payload isa AbstractDict &&
        get(canonical_payload, "schema", "") ==
            Spine.BASED_RING_KEY_SCHEMA &&
        get(canonical_payload, "canonicalization", "") ==
            Spine.BASED_RING_CANONICALIZATION ||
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
    Spine.CanonicalIdentity.canonical_bytes(reconstructed_payload) ==
        Spine.CanonicalIdentity.canonical_bytes(canonical_payload) ||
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

    canonical_Nd = Dict{Tuple{String,String,String},BigInt}()
    for row in canonical_payload["N"]
        canonical_Nd[(
            String(row[1]), String(row[2]), String(row[3]))] =
                BigInt(row[4])
    end
    canonical_Nc(a, b, c) = get(canonical_Nd, (a, b, c), 0) > 0
    fkeys = Spine.Solve.pentagon_keys(canonical_labels, "1", canonical_Nc)
    rkeys = NTuple{3,String}[
        (a, b, c)
        for a in canonical_labels if a != "1"
        for b in canonical_labels if b != "1"
        for c in canonical_labels
        if canonical_Nc(a, b, c)
    ]
    commutative = all(
        get(canonical_Nd, (a, b, c), 0) ==
            get(canonical_Nd, (b, a, c), 0)
        for a in canonical_labels,
            b in canonical_labels,
            c in canonical_labels)
    automorphisms = [
        Dict(
            canonical_labels[index] => canonical_labels[sigma[index]]
            for index in eachindex(canonical_labels))
        for sigma in numeric_automorphisms
    ]
    (
        layout = nothing,
        labels = canonical_labels,
        unit = "1",
        Nd = canonical_Nd,
        fkeys = fkeys,
        rkeys = rkeys,
        fmatrix = Spine.GaugeClasses.gauge_matrix(
            fkeys, canonical_labels, "1", canonical_Nc),
        joint_matrix =
            commutative ?
                Spine.GaugeClasses.joint_gauge_matrix(
                    fkeys, rkeys, canonical_labels, "1", canonical_Nc) :
                nothing,
        automorphisms = automorphisms,
        canonical_to_source = Dict(
            canonical_labels[index] =>
                String(canonical_to_source_labels[index])
            for index in eachindex(canonical_labels)),
    )
end

end
