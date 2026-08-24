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
        plan::PartialCanonicalPlan)
    state = Enumerate.fresh_state(n, dual, orbits, stabilizer)
    for (index, value) in enumerate(prefix)
        for triple in orbits[index]
            state.Nv[triple...] = value
        end
    end
    counters = CandidateCounters(0)
    if partial_canonical_ok(state, plan)
        _candidate_recurse!(
            state, counters, plan, length(prefix) + 1)
    else
        counters.canonical_prunes = 1
    end
    (state = state, canonical_prunes = counters.canonical_prunes)
end

function _candidate_recurse!(
        st::Enumerate.SState,
        counters::CandidateCounters,
        plan::PartialCanonicalPlan,
        orbit_index::Int)
    st.nodes = Base.Checked.checked_add(st.nodes, 1)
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
            _candidate_recurse!(st, counters, plan, orbit_index + 1)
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
        prefix_depth::Int = length(prefix))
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
        n, dual, partition.orbits, partition.stabilizer, values, plan)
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
