"""Candidate partial-canonical pruning for the multiplicity-free L0 tree.

This module is an algorithm experiment, not an activated enumerator.  It uses
the existing ``Enumerate`` state, orbit order, associativity predicate, and
leaf acceptance rule.  The only added branch rule is the following sound
lexicographic test: a partial table may be rejected under a relabeling only
when every earlier cell on both sides is already fixed and equal, and the
first fixed unequal cell is larger on the unrelabelled side.  Unknown earlier
cells always leave the comparison undecided.

The focused qualification exhausts complete small-rank trees with both the
current and candidate recursions and requires exact equality of every accepted
ring and automorphism count.  Nothing here grants exhaustion, release,
activation, writer, or product authority.
"""
module L0PartialCanonicalPruningCandidate

using ..Enumerate

export enumerate_candidate_subtree, partial_canonical_ok

struct PartialCanonicalPlan
    lexical_indices::Vector{Int}
    relabelled_indices::Vector{Vector{Int}}
end

mutable struct CandidateCounters
    canonical_prunes::Int
end

mutable struct ProgressState
    callback
    next_node_milestone::Int
end

function _progress_event(state, st, counters)
    (
        phase = "L0_PARTIAL_CANONICAL_SUBTREE",
        state = state,
        nodes = st.nodes,
        associativity_prunes = st.prunes,
        canonical_prunes = counters.canonical_prunes,
        leaves = st.leaves,
        accepts = st.accepts,
        percentage = nothing,
        eta = nothing,
        scientific_authority = false,
        execution_authority = false,
        resume_authority = false,
        standalone_authority = false,
    )
end

function _emit_progress!(progress::ProgressState, event)
    progress.callback === nothing && return
    try
        progress.callback(event)
    catch error
        if error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        end
        # Operational observation is best effort.  Disable the failed callback
        # for the rest of this subtree and leave the scientific recursion alone.
        progress.callback = nothing
    end
end

function _node_progress!(progress, st, counters)
    progress.callback === nothing && return
    st.nodes == progress.next_node_milestone || return
    _emit_progress!(progress, _progress_event("OBSERVED", st, counters))
    progress.next_node_milestone = Base.Checked.checked_mul(
        progress.next_node_milestone, 10)
end

function _partial_canonical_plan(n::Int, stabilizer)
    linear(a, b, c) = a + (b - 1) * n + (c - 1) * n * n
    lexical = Int[
        linear(a, b, c) for a in 2:n for b in 2:n for c in 2:n]
    relabelled = Vector{Vector{Int}}()
    for sigma in stabilizer
        all(sigma[index] == index for index in 1:n) && continue
        inverse = zeros(Int, n)
        for index in 1:n
            inverse[sigma[index]] = index
        end
        push!(relabelled, Int[
            linear(inverse[a], inverse[b], inverse[c])
            for a in 2:n for b in 2:n for c in 2:n])
    end
    PartialCanonicalPlan(lexical, relabelled)
end

"""Return false only when every completion is lexicographically noncanonical."""
function partial_canonical_ok(
        st::Enumerate.SState,
        plan::PartialCanonicalPlan = _partial_canonical_plan(st.n, st.stab))
    Nv = st.Nv
    for relabelled in plan.relabelled_indices
        for index in eachindex(plan.lexical_indices)
            left = Nv[plan.lexical_indices[index]]
            right = Nv[relabelled[index]]
            if left < 0 || right < 0
                break
            elseif left < right
                break
            elseif left > right
                return false
            end
        end
    end
    true
end

function _enumerate_candidate_subtree(
        n::Int,
        dual::Vector{Int},
        orbits,
        stabilizer,
        prefix::Vector{Int8},
        plan::PartialCanonicalPlan;
        progress_callback = nothing)
    state = Enumerate.fresh_state(n, dual, orbits, stabilizer)
    for (index, value) in enumerate(prefix)
        for triple in orbits[index]
            state.Nv[triple...] = value
        end
    end
    counters = CandidateCounters(0)
    progress = ProgressState(progress_callback, 1)
    _emit_progress!(progress, _progress_event("STARTED", state, counters))
    if partial_canonical_ok(state, plan)
        _candidate_recurse!(
            state, counters, plan, progress, length(prefix) + 1)
    else
        counters.canonical_prunes = 1
    end
    _emit_progress!(progress, _progress_event("RETURNED", state, counters))
    (state = state, canonical_prunes = counters.canonical_prunes)
end

function _candidate_recurse!(
        st::Enumerate.SState,
        counters::CandidateCounters,
        plan::PartialCanonicalPlan,
        progress::ProgressState,
        orbit_index::Int)
    st.nodes = Base.Checked.checked_add(st.nodes, 1)
    _node_progress!(progress, st, counters)
    if orbit_index > length(st.orbits)
        st.leaves = Base.Checked.checked_add(st.leaves, 1)
        Enumerate.assoc_ok_full(st) || return
        vector = Enumerate.cellvec(st)
        automorphisms = 0
        for sigma in st.stab
            relabelled = Enumerate.relabeled_vec(st, sigma)
            relabelled < vector && return
            relabelled == vector && (automorphisms += 1)
        end
        st.accepts = Base.Checked.checked_add(st.accepts, 1)
        tensor = Dict{NTuple{3,Int},Int}()
        for a in 1:st.n, b in 1:st.n, c in 1:st.n
            st.Nv[a, b, c] == 1 && (tensor[(a, b, c)] = 1)
        end
        push!(st.rings, (copy(st.dual), tensor, automorphisms))
        return
    end
    for value in (Int8(0), Int8(1))
        for triple in st.orbits[orbit_index]
            st.Nv[triple...] = value
        end
        if !Enumerate.assoc_ok_partial(st)
            st.prunes = Base.Checked.checked_add(st.prunes, 1)
        elseif !partial_canonical_ok(st, plan)
            counters.canonical_prunes = Base.Checked.checked_add(
                counters.canonical_prunes, 1)
        else
            _candidate_recurse!(
                st, counters, plan, progress, orbit_index + 1)
        end
    end
    for triple in st.orbits[orbit_index]
        st.Nv[triple...] = Int8(-1)
    end
end

"""Exhaust one existing deterministic subtree with candidate pruning enabled."""
function enumerate_candidate_subtree(
        n::Int,
        dual::Vector{Int},
        prefix::AbstractVector{<:Integer};
        prefix_depth::Int = length(prefix),
        progress_callback = nothing)
    partition = Enumerate.layout_partition(
        n, dual; prefix_depth = prefix_depth)
    values = Int8[]
    for value in prefix
        value in (0, 1) || error("subtree prefix values must be binary")
        push!(values, Int8(value))
    end
    length(values) == partition.prefix_depth ||
        error("subtree prefix length does not match the effective depth")
    values in partition.prefixes ||
        error("subtree prefix is inconsistent or absent from the partition")

    plan = _partial_canonical_plan(n, partition.stabilizer)
    result = _enumerate_candidate_subtree(
        n, dual, partition.orbits, partition.stabilizer, values, plan;
        progress_callback = progress_callback)
    (
        state = result.state,
        canonical_prunes = result.canonical_prunes,
        activated = false,
        scientific_authority = false,
        exhaustion_authority = false,
        release_authority = false,
        writer_authority = false,
        product_authority = false,
    )
end

end
