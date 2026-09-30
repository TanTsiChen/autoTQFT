"""Partial-canonical subtree search with exact incremental associativity.

Check equations touched by the newly assigned Frobenius orbit. Untouched
equations have the same inputs as at the accepted parent. Keep the original
lexical equation order and complete leaf check. Canonical pruning
rejects only a fixed first unequal cell after a completely fixed equal prefix;
an earlier unknown cell leaves the comparison undecided.

One current kernel owns the duality/orbit partition and complete subtree search.
These operations propose rings; Python checks each full ring independently and
owns recovery, fresh cover replay and finite-release assembly.
"""
module PrunedRingSearch

const PREFIX_DEPTH = 8

function duality_layouts(n::Int)
    outs = Vector{Vector{Int}}()
    for p in 0:div(n - 1, 2)
        s = (n - 1) - 2p
        d = collect(1:n)
        base = 1 + s
        for k in 1:p
            i = base + 2k - 1; j = base + 2k
            d[i], d[j] = j, i
        end
        push!(outs, d)
    end
    outs
end

function _all_perms(v::Vector{T}) where {T}
    isempty(v) && return [T[]]
    outs = Vector{Vector{T}}()
    for (i, x) in enumerate(v)
        rest = vcat(v[1:i-1], v[i+1:end])
        for p in _all_perms(rest)
            push!(outs, vcat([x], p))
        end
    end
    outs
end

function duality_stabilizer(n::Int, dual::Vector{Int})
    selfd = [a for a in 2:n if dual[a] == a]
    pairs = [(a, dual[a]) for a in 2:n if dual[a] > a]
    perms = Vector{Vector{Int}}()
    for sp in _all_perms(selfd), pp in _all_perms(collect(1:length(pairs)))
        for mask in 0:(2^length(pairs) - 1)
            σ = collect(1:n)
            for (i, a) in enumerate(selfd)
                σ[a] = sp[i]
            end
            for (i, (a, b)) in enumerate(pairs)
                (ta, tb) = pairs[pp[i]]
                if (mask >> (i - 1)) & 1 == 1
                    ta, tb = tb, ta
                end
                σ[a] = ta; σ[b] = tb
            end
            push!(perms, σ)
        end
    end
    perms
end

function frobenius_orbit(t::NTuple{3,Int}, dual::Vector{Int})
    seen = Set{NTuple{3,Int}}()
    stack = [t]
    while !isempty(stack)
        x = pop!(stack)
        x in seen && continue
        push!(seen, x)
        (a, b, c) = x
        push!(stack, (dual[a], c, b))
        push!(stack, (c, dual[b], a))
    end
    sort!(collect(seen))
end

# ---- per-subtree search state (thread-local by construction: one state per task) ----

mutable struct SState
    n::Int
    dual::Vector{Int}
    orbits::Vector{Vector{NTuple{3,Int}}}
    stab::Vector{Vector{Int}}
    Nv::Array{Int8,3}
    nodes::Int
    prunes::Int
    leaves::Int
    accepts::Int
    rings::Vector{Tuple{Vector{Int},Dict{NTuple{3,Int},Int},Int}}
end

function fresh_state(n, dual, orbits, stab)
    Nv = fill(Int8(-1), n, n, n)
    for b in 1:n, c in 1:n
        Nv[1, b, c] = (b == c) ? 1 : 0
        Nv[b, 1, c] = (b == c) ? 1 : 0
    end
    for a in 2:n, b in 2:n
        Nv[a, b, 1] = (b == dual[a]) ? 1 : 0
    end
    SState(n, dual, orbits, stab, Nv, 0, 0, 0, 0,
           Vector{Tuple{Vector{Int},Dict{NTuple{3,Int},Int},Int}}())
end

function assoc_ok_full(st::SState)
    n = st.n; Nv = st.Nv
    for a in 1:n, b in 1:n, c in 1:n, d in 1:n
        lhs = sum(Int(Nv[a, b, e]) * Int(Nv[e, c, d]) for e in 1:n)
        rhs = sum(Int(Nv[b, c, e]) * Int(Nv[a, e, d]) for e in 1:n)
        lhs == rhs || return false
    end
    true
end

cellvec(st::SState) = Int8[st.Nv[a, b, c] for a in 2:st.n for b in 2:st.n for c in 2:st.n]

function relabeled_vec(st::SState, σ)
    n = st.n
    inv = zeros(Int, n)
    for a in 1:n
        inv[σ[a]] = a
    end
    Int8[st.Nv[inv[a], inv[b], inv[c]] for a in 2:n for b in 2:n for c in 2:n]
end

export duality_layouts, enumerate_subtree, prepare_layout, partial_canonical_ok

struct PartialCanonicalPlan
    lexical_indices::Vector{Int}
    relabelled_indices::Vector{Vector{Int}}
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
        st::SState,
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

struct AssociativityWatchPlan
    equations::Vector{NTuple{4,Int}}
    watched_by_orbit::Vector{Vector{Int}}
end

struct PrunedLayout
    n::Int
    dual::Vector{Int}
    orbits::Vector{Vector{NTuple{3,Int}}}
    stabilizer::Vector{Vector{Int}}
    prefix_depth::Int
    prefixes::Vector{Vector{Int8}}
    associativity::AssociativityWatchPlan
    canonical
    prefix_equation_checks::Int
end

mutable struct SearchCounters
    canonical_prunes::Int
    associativity_equation_checks::Int
end

mutable struct SearchProgress
    callback
    next_node_milestone::Int
    next_clock_sample_node::Int
    started_nanoseconds::UInt64
    next_elapsed_observation_nanoseconds::UInt64
    wall_interval_index::Int
    phase::String
end

const _PROGRESS_CLOCK_SAMPLE_NODES = 1_000_000
const _PROGRESS_WALL_INTERVAL_NANOSECONDS = UInt64[
    10 * 60 * 1_000_000_000,
    30 * 60 * 1_000_000_000,
    60 * 60 * 1_000_000_000,
]

"""Build the exact orbit-to-equation incidence relation for partial checks."""
function build_associativity_watch_plan(n::Int, orbits)
    orbit_of = Dict{NTuple{3,Int},Int}()
    for (orbit_index, orbit) in enumerate(orbits), coordinate in orbit
        haskey(orbit_of, coordinate) &&
            error("Frobenius coordinate occurs in two orbit cells")
        orbit_of[coordinate] = orbit_index
    end
    equations = NTuple{4,Int}[]
    watched_by_orbit = [Int[] for _ in eachindex(orbits)]
    for a in 2:n, b in 2:n, c in 2:n, d in 1:n
        equation_index = length(equations) + 1
        push!(equations, (a, b, c, d))
        touched = Set{Int}()
        for e in 1:n
            for coordinate in (
                    (a, b, e), (e, c, d),
                    (b, c, e), (a, e, d))
                orbit_index = get(orbit_of, coordinate, 0)
                orbit_index == 0 || push!(touched, orbit_index)
            end
        end
        for orbit_index in sort!(collect(touched))
            push!(watched_by_orbit[orbit_index], equation_index)
        end
    end
    AssociativityWatchPlan(equations, watched_by_orbit)
end

function _equation_ok(Nv, n::Int, equation::NTuple{4,Int})
    a, b, c, d = equation
    lhs = 0
    determined = true
    for e in 1:n
        x = Nv[a, b, e]
        if x < 0
            determined = false
            break
        end
        if x > 0
            y = Nv[e, c, d]
            if y < 0
                determined = false
                break
            end
            lhs += Int(y)
        end
    end
    determined || return true
    rhs = 0
    for e in 1:n
        x = Nv[b, c, e]
        if x < 0
            determined = false
            break
        end
        if x > 0
            y = Nv[a, e, d]
            if y < 0
                determined = false
                break
            end
            rhs += Int(y)
        end
    end
    determined || return true
    lhs == rhs
end

function _assoc_ok_after_orbit!(
        state::SState,
        plan::AssociativityWatchPlan,
        orbit_index::Int,
        counters::SearchCounters)
    for equation_index in plan.watched_by_orbit[orbit_index]
        counters.associativity_equation_checks = Base.Checked.checked_add(
            counters.associativity_equation_checks, 1)
        _equation_ok(
            state.Nv, state.n, plan.equations[equation_index]) || return false
    end
    true
end

function _orbit_cells(n::Int, dual::Vector{Int})
    seen = Set{NTuple{3,Int}}()
    orbits = Vector{Vector{NTuple{3,Int}}}()
    for a in 2:n, b in 2:n, c in 2:n
        (a, b, c) in seen && continue
        orbit = frobenius_orbit((a, b, c), dual)
        union!(seen, orbit)
        push!(orbits, orbit)
    end
    sort!(orbits; by = first)
    orbits
end

function _incremental_prefixes(
        n::Int,
        dual::Vector{Int},
        orbits,
        stabilizer,
        depth::Int,
        associativity::AssociativityWatchPlan)
    state = fresh_state(n, dual, orbits, stabilizer)
    all(eq -> _equation_ok(state.Nv, n, eq), associativity.equations) ||
        error("fixed-unit root fails associativity")
    counters = SearchCounters(0, 0)
    prefixes = Vector{Vector{Int8}}()
    function walk(orbit_index, prefix)
        if orbit_index > depth
            push!(prefixes, copy(prefix))
            return
        end
        for value in (Int8(0), Int8(1))
            for coordinate in orbits[orbit_index]
                state.Nv[coordinate...] = value
            end
            push!(prefix, value)
            _assoc_ok_after_orbit!(
                state, associativity, orbit_index, counters) &&
                walk(orbit_index + 1, prefix)
            pop!(prefix)
        end
        for coordinate in orbits[orbit_index]
            state.Nv[coordinate...] = Int8(-1)
        end
    end
    walk(1, Int8[])
    prefixes, counters.associativity_equation_checks
end

"""Prepare one reusable layout plan and its exact consistent-prefix cover."""
function prepare_layout(
        n::Int,
        dual::Vector{Int};
        prefix_depth::Int = PREFIX_DEPTH)
    n >= 1 || error("categorical rank must be positive")
    prefix_depth >= 0 || error("prefix depth must be nonnegative")
    dual in duality_layouts(n) ||
        error("duality layout is not canonical for this rank")
    orbits = _orbit_cells(n, dual)
    stabilizer = duality_stabilizer(n, dual)
    depth = min(length(orbits), prefix_depth)
    associativity = build_associativity_watch_plan(n, orbits)
    prefixes, prefix_equation_checks = _incremental_prefixes(
        n, dual, orbits, stabilizer, depth, associativity)
    canonical = _partial_canonical_plan(n, stabilizer)
    PrunedLayout(
        n, copy(dual), orbits, stabilizer, depth, prefixes,
        associativity, canonical, prefix_equation_checks)
end

function _progress_event(state, search, counters, phase)
    (
        phase = phase,
        state = state,
        nodes = search.nodes,
        associativity_prunes = search.prunes,
        canonical_prunes = counters.canonical_prunes,
        associativity_equation_checks =
            counters.associativity_equation_checks,
        leaves = search.leaves,
        accepts = search.accepts,
        percentage = nothing,
        eta = nothing,
        scientific_authority = false,
        execution_authority = false,
        resume_authority = false,
        standalone_authority = false,
    )
end

function _emit!(progress::SearchProgress, event)
    progress.callback === nothing && return nothing
    try
        progress.callback(event)
    catch error
        if error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        end
        progress.callback = nothing
    end
    nothing
end

function _wall_observation_due!(
        progress::SearchProgress,
        node_count::Int,
        observed_nanoseconds::UInt64)
    node_count >= progress.next_clock_sample_node || return false
    progress.next_clock_sample_node = Base.Checked.checked_add(
        node_count, _PROGRESS_CLOCK_SAMPLE_NODES)
    elapsed = observed_nanoseconds - progress.started_nanoseconds
    elapsed >= progress.next_elapsed_observation_nanoseconds || return false
    interval_index = min(
        progress.wall_interval_index,
        length(_PROGRESS_WALL_INTERVAL_NANOSECONDS))
    progress.next_elapsed_observation_nanoseconds +=
        _PROGRESS_WALL_INTERVAL_NANOSECONDS[interval_index]
    progress.wall_interval_index = Base.Checked.checked_add(
        progress.wall_interval_index, 1)
    true
end

function _node_progress!(progress, search, counters)
    progress.callback === nothing && return nothing
    node_due = search.nodes == progress.next_node_milestone
    wall_due = false
    if search.nodes >= progress.next_clock_sample_node
        wall_due = _wall_observation_due!(
            progress, search.nodes, time_ns())
    end
    (node_due || wall_due) || return nothing
    _emit!(progress, _progress_event("OBSERVED", search, counters, progress.phase))
    if node_due
        progress.next_node_milestone = Base.Checked.checked_mul(
            progress.next_node_milestone, 10)
    end
    nothing
end

function _recurse!(
        state::SState,
        orbit_index::Int,
        canonical_plan,
        associativity_plan::AssociativityWatchPlan,
        counters::SearchCounters,
        progress::SearchProgress)
    state.nodes = Base.Checked.checked_add(state.nodes, 1)
    _node_progress!(progress, state, counters)
    if orbit_index > length(state.orbits)
        state.leaves = Base.Checked.checked_add(state.leaves, 1)
        assoc_ok_full(state) || return
        vector = cellvec(state)
        automorphisms = 0
        for permutation in state.stab
            relabelled = relabeled_vec(state, permutation)
            relabelled < vector && return
            relabelled == vector && (automorphisms += 1)
        end
        state.accepts = Base.Checked.checked_add(state.accepts, 1)
        tensor = Dict{NTuple{3,Int},Int}()
        for a in 1:state.n, b in 1:state.n, c in 1:state.n
            state.Nv[a, b, c] == 1 && (tensor[(a, b, c)] = 1)
        end
        push!(state.rings, (copy(state.dual), tensor, automorphisms))
        return
    end
    for value in (Int8(0), Int8(1))
        for coordinate in state.orbits[orbit_index]
            state.Nv[coordinate...] = value
        end
        consistent = _assoc_ok_after_orbit!(
            state, associativity_plan, orbit_index, counters)
        if !consistent
            state.prunes = Base.Checked.checked_add(state.prunes, 1)
        elseif !partial_canonical_ok(state, canonical_plan)
            counters.canonical_prunes = Base.Checked.checked_add(
                counters.canonical_prunes, 1)
        else
            _recurse!(
                state, orbit_index + 1, canonical_plan,
                associativity_plan, counters, progress)
        end
    end
    for coordinate in state.orbits[orbit_index]
        state.Nv[coordinate...] = Int8(-1)
    end
end

"""Exhaust one deterministic subtree with orbit-affected associativity checks."""
function enumerate_subtree(
        layout::PrunedLayout,
        prefix::AbstractVector{<:Integer};
        progress_callback = nothing)
    values = Int8[]
    for value in prefix
        value in (0, 1) || error("subtree prefix values must be binary")
        push!(values, Int8(value))
    end
    length(values) == layout.prefix_depth ||
        error("subtree prefix length does not match the effective depth")
    values in layout.prefixes ||
        error("subtree prefix is inconsistent or absent from the partition")

    state = fresh_state(
        layout.n, layout.dual, layout.orbits, layout.stabilizer)
    for (orbit_index, value) in enumerate(values)
        for coordinate in layout.orbits[orbit_index]
            state.Nv[coordinate...] = value
        end
    end
    counters = SearchCounters(0, 0)
    started_nanoseconds = time_ns()
    progress = SearchProgress(
        progress_callback,
        1,
        _PROGRESS_CLOCK_SAMPLE_NODES,
        started_nanoseconds,
        _PROGRESS_WALL_INTERVAL_NANOSECONDS[1],
        2,
        "L0_INCREMENTAL_ASSOCIATIVITY_SUBTREE",
    )
    _emit!(progress, _progress_event("STARTED", state, counters, progress.phase))
    if partial_canonical_ok(state, layout.canonical)
        _recurse!(
            state, length(values) + 1, layout.canonical,
            layout.associativity, counters, progress)
    else
        counters.canonical_prunes = 1
    end
    _emit!(progress, _progress_event("RETURNED", state, counters, progress.phase))
    (
        state = state,
        canonical_prunes = counters.canonical_prunes,
        associativity_equation_checks =
            counters.associativity_equation_checks,
    )
end

end
