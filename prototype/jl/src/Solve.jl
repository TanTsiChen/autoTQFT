"""The categorification SOLVER on the Julia exact core (ADR 0006 propose/verify; ADR 0012 D1).

Given a based ring (labels, unit, N) with NO F-symbols, PROPOSE F-symbols by solving the pentagon
equations -- untrusted (Singular Groebner `std` + Nemo QQBar root extraction) -- then CERTIFY each
candidate with the exact L0 pentagon checker (`Verify.verify_fusion_category`).  Trust rests on the
checker, not the solver.  All in-process and typed (Singular.jl, no subprocess) -- the banned
cross-stack-string pattern of ADR 0012 D2 is gone.  The exact-core dep set here is {Singular, Nemo,
Hecke} -- NOT full Oscar (Polymake, an unused polyhedral-geometry dep, fails to precompile on macOS
AND is pure trust-surface liability; cf. the post-verifier minimal-dependence review).

Pipeline:  pentagon_keys (unknowns) -> pentagon_system (Singular polys) + gauge_fixed_keys (-> 0-dim)
        -> Singular.std (lex GB) -> triangular QQBar extraction (with a triang.lib decomposition
           FALLBACK when the lex GB itself is not triangular) -> Verify each.
"""
module Solve
include(joinpath(@__DIR__, "Verify.jl"))
include(joinpath(@__DIR__, "SparsePoly.jl"))
include(joinpath(@__DIR__, "Presolve.jl"))
include(joinpath(@__DIR__, "MSolveEngine.jl"))
using .Verify
import .MSolveEngine
import .Presolve
import Singular, Nemo, Hecke, JSON

const QQBAR = Nemo.QQBarField()
const FTable = Dict{NTuple{6,String},Nemo.QQBarFieldElem}

# ---- typed pentagon outcomes (C4: no scientific meaning may hide in `nothing` / `[]`) ----

abstract type PentagonOutcome end

"""At least one proposed F-table was extracted.  Every table still passes through the exact
fusion-category checker; `evidence` describes only the untrusted synthesis path.
`proof_context` is an in-process handoff for completeness emission and is never serialized as
product evidence."""
struct PentagonSolved <: PentagonOutcome
    solutions::Vector{FTable}
    evidence::Dict{String,Any}
    proof_context::Dict{Symbol,Any}
end

PentagonSolved(solutions::Vector{FTable}, evidence::Dict{String,Any}) =
    PentagonSolved(solutions, evidence, Dict{Symbol,Any}())

"""An engine reported an empty (possibly localized / gauge-sliced) ideal.  This is NOT a theorem:
the ring runner must obtain and replay a globally scoped certificate before product admission."""
struct PentagonEmptyCandidate <: PentagonOutcome
    evidence::Dict{String,Any}
    proof_context::Dict{Symbol,Any}
end

"""A globally scoped no-categorification certificate was independently replayed."""
struct PentagonProvedEmpty <: PentagonOutcome
    proof::Dict{String,Any}
end

"""No theorem or checked solution was obtained.  The reason is operational and resumable."""
struct PentagonUnresolved <: PentagonOutcome
    reason::String
    evidence::Dict{String,Any}
end

"""The rung-0 based-ring gate rejected the solver input."""
struct PentagonInvalidRing <: PentagonOutcome
    outcome::Symbol
    detail::String
end

_unresolved(reason; evidence = Dict{String,Any}()) =
    PentagonUnresolved(reason, Dict{String,Any}(String(k) => v for (k, v) in evidence))

# ---- the pentagon system over QQ (the F-symbol number field appears only in the SOLUTIONS) ----

"""The all-non-unit F-symbol keys (a,b,c,d,e,f) of a based ring -- the pentagon unknowns."""
function pentagon_keys(labels, unit, Nc)
    non = [x for x in labels if x != unit]
    keys = NTuple{6,String}[]
    for a in non, b in non, c in non, d in labels, e in labels, f in labels
        (Nc(a, b, e) && Nc(e, c, d) && Nc(b, c, f) && Nc(a, f, d)) && push!(keys, (a, b, c, d, e, f))
    end
    keys
end

"""Exact gauge-character matrix over QQ (rows are F-symbol keys).

This is the theorem-side matrix used to choose and replay gauge slices.  Keeping basis
validation here makes an explicit C4 complement independently reconstructible from `N`, rather
than trusting a profiler's rank claim."""
function _gauge_action_matrix(keys, labels, unit, Nc)
    non = [x for x in labels if x != unit]
    verts = [(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
    vidx = Dict(v => i for (i, v) in enumerate(verts))
    M = Nemo.zero_matrix(Nemo.QQ, length(keys), max(length(verts), 1))
    for (r, (a, b, c, d, e, f)) in enumerate(keys)
        for (vv, s) in (((a, b, e), 1), ((e, c, d), 1),
                        ((b, c, f), -1), ((a, f, d), -1))
            if vv[1] != unit && vv[2] != unit && haskey(vidx, vv)
                M[r, vidx[vv]] += s
            end
        end
    end
    M
end

"""Indices of a maximal independent set of keys (pivot rows of the gauge action matrix); fixing those
F-symbols to 1 kills the gauge freedom so the pentagon ideal is 0-dimensional.  Among all such
bases, prefer M1-unit rows: their zero strata are already excluded by associator invertibility, so
this matroid-greedy order minimizes the number of explicit lower-stratum proof obligations without
changing the gauge slice.  (Uses Nemo rref; independent of the polynomial ring.)"""
function gauge_fixed_keys(keys, labels, unit, Nc)
    units = m1_unit_keys(keys)
    order = vcat([i for i in eachindex(keys) if i in units],
                 [i for i in eachindex(keys) if !(i in units)])
    M = _gauge_action_matrix(keys, labels, unit, Nc)
    rk, A = Nemo.rref(Nemo.transpose(M[order, :]))
    fixed = Int[]
    for i in 1:rk                                          # one pivot column per independent row of M
        for j in 1:size(A, 2)
            if !Nemo.iszero(A[i, j]); push!(fixed, order[j]); break; end # break INNER loop only
        end
    end
    sort!(fixed)                                           # stable generator/artifact order
end

"""The independent gauge-basis rows whose F-symbols are mathematical M1 units.  Fixing only
these rows to 1 is a globally covering partial gauge slice: every selected coordinate is nonzero
on a fusion category, and the corresponding independent torus characters are surjective on
algebraically closed points.  This is the safe amount of gauge fixing available on every
pivot-zero stratum."""
function m1_gauge_fixed_keys(keys, labels, unit, Nc)
    units = m1_unit_keys(keys)
    [i for i in gauge_fixed_keys(keys, labels, unit, Nc) if i in units]
end

"""Validate and reconstruct a C4 gauge basis from its non-M1 complement.

The M1 part is recomputed deterministically from `N`.  The supplied complement must contain
exactly the missing number of distinct non-M1 rows and raise the exact gauge-character rank to
the full rank.  Returning the sorted full basis is therefore a theorem-side operation, not trust
in profiler output."""
function c4_gauge_basis(keys, labels, unit, Nc, complement)
    declared = collect(Int, complement)
    selected = sort!(unique(copy(declared)))
    length(selected) == length(declared) ||
        error("C4 gauge complement contains duplicate rows")
    all(i -> i in eachindex(keys), selected) ||
        error("C4 gauge-complement index is out of range")
    units = m1_unit_keys(keys)
    all(i -> !(i in units), selected) ||
        error("C4 gauge complement must contain only non-M1 rows")
    fixed_m1 = m1_gauge_fixed_keys(keys, labels, unit, Nc)
    M = _gauge_action_matrix(keys, labels, unit, Nc)
    full_rank = Nemo.rank(M)
    m1_rank = isempty(fixed_m1) ? 0 : Nemo.rank(M[fixed_m1, :])
    length(selected) == full_rank - m1_rank ||
        error("C4 gauge complement has the wrong cardinality")
    full = sort!(vcat(fixed_m1, selected))
    Nemo.rank(M[full, :]) == full_rank ||
        error("C4 gauge complement does not span the full gauge rank")
    full
end

"""Select a low-cost C4 gauge complement from exact stratum candidates.

Starting from the globally valid M1 gauge rows, profile every non-M1 coordinate
that can extend their exact gauge-character span.  Structural exact identities
are scanned first and selected by deterministic linear-matroid greedy.  Only
when those rows fail to span the missing gauge directions does the selector run
the bounded Groebner fallback, and then only on rows that can still increase the
exact rank.  This avoids paying a Groebner miss for every coordinate merely to
select a chart.

`bounded_fallback=false` stops after the direct exact-identity scan.  It is a
structural diagnostic only: an incomplete scan still falls back to the
deterministic full-rank chart at the caller and cannot remove a chart.

This function selects a chart but proves no global theorem.  Candidate hits are
untrusted operational handoffs; every selected zero stratum must still emit an
exact cofactor identity and independently replay before C4 admission.
"""
function c4_cost_aware_gauge_complement(
        labels, unit, Nc; degree_bounds = (2, 3, 4, 6, 8),
        smax::Int = 16, gb_engine::String = "std", progress = nothing,
        bounded_fallback::Bool = true)
    smax > 0 || error("C4 gauge selector exponent bound must be positive")
    gb_engine in ("std", "slimgb") ||
        error("unsupported C4 gauge-selector Groebner engine")
    keys = pentagon_keys(labels, unit, Nc)
    units = m1_unit_keys(keys)
    fixed_m1 = m1_gauge_fixed_keys(keys, labels, unit, Nc)
    M = _gauge_action_matrix(keys, labels, unit, Nc)
    full_rank = Nemo.rank(M)
    m1_rank = isempty(fixed_m1) ? 0 : Nemo.rank(M[fixed_m1, :])
    length(fixed_m1) == m1_rank ||
        error("M1 gauge rows are not independent")
    required = full_rank - m1_rank
    required == 0 && return Dict{Symbol,Any}(
        :complete => true, :complement => Int[],
        :hints => Dict{Int,Dict{Symbol,Any}}(),
        :candidate_rows => 0, :candidate_hits => 0,
        :direct_candidate_hits => 0,
        :bounded_candidates_attempted => 0,
        :full_rank => full_rank, :m1_rank => m1_rank)

    candidates = Int[]
    for i in eachindex(keys)
        i in units && continue
        Nemo.rank(M[vcat(fixed_m1, [i]), :]) == m1_rank + 1 &&
            push!(candidates, i)
    end
    R, vars, U, gens = pentagon_system(
        labels, unit, Nc, keys, fixed_m1; ordering = :degrevlex)
    bubble = bubble_product(labels, unit, Nc, U, one(R))
    nbase = length(gens) - length(fixed_m1)
    structural = collect((nbase + 1):length(gens))

    # One exact incidence pass replaces a full generator scan per pivot.
    incidence = [Int[] for _ in eachindex(keys)]
    seen = falses(length(keys))
    touched = Int[]
    for (j, g) in enumerate(gens)
        empty!(touched)
        for exponents in Singular.exponent_vectors(g), i in eachindex(exponents)
            exponents[i] == 0 && continue
            if !seen[i]
                seen[i] = true
                push!(touched, i)
            end
        end
        for i in touched
            push!(incidence[i], j)
            seen[i] = false
        end
    end

    priorities = Dict{Int,Vector{Int}}()
    for i in candidates
        priorities[i] = sort!(unique(vcat(
            structural, incidence[i], [length(gens) + 1])))
    end

    hits = Dict{Int,Dict{Symbol,Any}}()
    function record_hit!(i, priority, hit)
        hit === nothing && return
        hits[i] = Dict{Symbol,Any}(
            :pivot_index => i, :degree_bound => hit.degBound,
            :power => hit.s, :core_indices => collect(Int, hit.indices),
            :method => hit.method, :selected_generators => hit.selected,
            :priority_generators => length(priority))
    end
    function local_candidate(i; direct_only::Bool)
        priority = priorities[i]
        pivot_generator = length(gens) + 1
        local_gens = [
            j == pivot_generator ? vars[i] : gens[j]
            for j in priority]
        local_hit = Witness.bounded_membership_candidate(
            R, local_gens; bub = bubble, smax = smax,
            degree_bounds = degree_bounds,
            core_priority = collect(eachindex(local_gens)),
            search_strategy = "priority_only", gb_engine = gb_engine,
            direct_only = direct_only)
        local_hit === nothing && return nothing
        merge(local_hit, (
            total = length(gens) + 1,
            indices = [priority[j] for j in local_hit.indices]))
    end

    # Phase one is deliberately structure-only.  In particular, a direct miss
    # cannot silently trigger one bounded standard-basis computation per chart
    # coordinate.
    for (position, i) in enumerate(candidates)
        priority = priorities[i]
        progress === nothing ||
            progress("gauge_candidate", "attempt";
                     phase = "direct",
                     position = position, total = length(candidates),
                     pivot = i, generators = length(priority))
        hit = local_candidate(i; direct_only = true)
        record_hit!(i, priority, hit)
        progress === nothing ||
            progress("gauge_candidate", "done";
                     phase = "direct",
                     position = position, total = length(candidates),
                     pivot = i, hit = hit !== nothing)
    end

    method_weight(method) =
        method == "direct_monomial" ? 0 :
        method == "direct_localized_pair" ? 1 : 2
    selected = Int[]
    active = copy(fixed_m1)
    active_rank = m1_rank
    function select_hits!(pool)
        ordered = sort!(collect(pool); by = hint -> (
            method_weight(String(hint[:method])),
            Int(hint[:selected_generators]),
            Int(hint[:degree_bound]),
            Int(hint[:power]),
            Int(hint[:priority_generators]),
            Int(hint[:pivot_index])))
        for hint in ordered
            i = Int(hint[:pivot_index])
            trial_rank = Nemo.rank(M[vcat(active, [i]), :])
            if trial_rank == active_rank + 1
                push!(selected, i)
                push!(active, i)
                active_rank = trial_rank
                active_rank == full_rank && break
            end
        end
    end
    select_hits!(values(hits))
    direct_hits = length(hits)

    # Phase two is a deterministic rank-closing fallback, not an exhaustive
    # benchmark of every bounded miss.  Once the active rows have full exact
    # rank, further probes cannot improve scientific correctness and are skipped.
    bounded_attempts = 0
    if bounded_fallback && active_rank < full_rank
        fallback = sort!([i for i in candidates if !haskey(hits, i)];
                         by = i -> (length(priorities[i]), i))
        for (position, i) in enumerate(fallback)
            Nemo.rank(M[vcat(active, [i]), :]) == active_rank + 1 || continue
            priority = priorities[i]
            progress === nothing ||
                progress("gauge_candidate", "attempt";
                         phase = "bounded",
                         position = position, total = length(fallback),
                         pivot = i, generators = length(priority))
            bounded_attempts += 1
            hit = local_candidate(i; direct_only = false)
            record_hit!(i, priority, hit)
            progress === nothing ||
                progress("gauge_candidate", "done";
                         phase = "bounded",
                         position = position, total = length(fallback),
                         pivot = i, hit = hit !== nothing)
            hit === nothing && continue
            select_hits!([hits[i]])
            active_rank == full_rank && break
        end
    end
    sort!(selected)
    complete = active_rank == full_rank
    complete && c4_gauge_basis(keys, labels, unit, Nc, selected)
    selected_hints = Dict(i => hits[i] for i in selected)
    GC.gc(true)
    Dict{Symbol,Any}(
        :complete => complete, :complement => selected,
        :hints => selected_hints, :candidate_rows => length(candidates),
        :candidate_hits => length(hits), :direct_candidate_hits => direct_hits,
        :bounded_candidates_attempted => bounded_attempts,
        :full_rank => full_rank,
        :m1_rank => m1_rank)
end

"""Complete a bounded cost-aware chart proposal with exact gauge semantics.

An incomplete proposal contains only cost information.  It cannot remove a
chart from the mathematical cover, so this boundary substitutes the
deterministic exact full-rank complement and discards proposal-only hints.
"""
function _c4_exact_chart_from_selection(
        keys, labels, unit, Nc, default_fixed, units_for_gauge, selection)
    if Bool(selection[:complete])
        fixed = c4_gauge_basis(
            keys, labels, unit, Nc, selection[:complement])
        selection[:source] = "cost_aware"
        return (fixed = fixed, selection = selection)
    end
    fallback_complement = sort!([
        i for i in default_fixed if !(i in units_for_gauge)])
    fixed = c4_gauge_basis(
        keys, labels, unit, Nc, fallback_complement)
    completed = Dict{Symbol,Any}(
        :complete => true,
        :complement => fallback_complement,
        :hints => Dict{Int,Dict{Symbol,Any}}(),
        :source => "cost_aware_fallback_default",
        :candidate_rows => selection[:candidate_rows],
        :candidate_hits => selection[:candidate_hits],
        :direct_candidate_hits => selection[:direct_candidate_hits],
        :bounded_candidates_attempted =>
            selection[:bounded_candidates_attempted],
        :full_rank => selection[:full_rank],
        :m1_rank => selection[:m1_rank])
    (fixed = fixed, selection = completed)
end

"""BACKEND-GENERIC pentagon generator builder -- the SINGLE SOURCE OF TRUTH for the ideal
generators f_1..f_r: the same body runs over the Singular backend (solver/witness emitter) and the
SparsePolys backend (the witness REPLAYER rebuilds the generators from N alone and hash-binds them,
cf. docs/design/replayable-witnesses.md).  `vars`, `Z`, `O` supply the backend; everything else is
exact ring arithmetic.  Returns (U, gens) in deterministic loop order."""
function _pentagon_gens(labels, unit, Nc, keys, fixed, vars, Z, O)
    U = Dict(k => vars[i] for (i, k) in enumerate(keys))
    function F(a, b, c, d, e, f)
        (Nc(a, b, e) && Nc(e, c, d) && Nc(b, c, f) && Nc(a, f, d)) || return Z
        a == unit && return (e == b && f == d) ? O : Z
        b == unit && return (e == a && f == c) ? O : Z
        c == unit && return (e == d && f == b) ? O : Z
        return get(U, (a, b, c, d, e, f), Z)
    end
    gens = typeof(Z)[]
    seen = Set{typeof(Z)}()
    for a in labels, b in labels, c in labels, d in labels, e in labels, f in labels
        Nc(a, b, f) || continue
        for g in labels
            Nc(g, d, e) || continue
            for k in labels
                Nc(a, k, e) || continue
                for l in labels
                    Nc(c, d, l) || continue
                    lhs = F(f, c, d, e, g, l) * F(a, b, l, e, f, k)
                    rhs = Z
                    for h in labels
                        rhs += F(a, b, c, g, f, h) * F(a, h, d, e, g, k) * F(b, c, d, k, h, l)
                    end
                    res = lhs - rhs
                    if !iszero(res) && !(res in seen)
                        push!(seen, res); push!(gens, res)
                    end
                end
            end
        end
    end
    for i in fixed
        push!(gens, vars[i] - O)                          # gauge-fix: x_fixed = 1
    end
    U, gens
end

"""The pentagon residues as Singular polynomials in a fresh QQ[x_1..x_k]. Returns (R, vars, U, gens):
the ring, the key-indexed variables, and the ideal generators (pentagon residues + the gauge-fix)."""
function pentagon_system(labels, unit, Nc, keys, fixed; ordering = :lex)
    n = max(length(keys), 1)
    R, vars = Singular.polynomial_ring(Singular.QQ, ["x$i" for i in 1:n]; ordering = ordering)
    U, gens = _pentagon_gens(labels, unit, Nc, keys, fixed, vars, zero(R), one(R))
    R, vars, U, gens
end

"""The bubble product Prod_a F^{a a* a}_a over `U` (each factor's vanishing is gauge-invariant;
the product is the conservative nondegeneracy denominator for strata saturation).  Backend-generic:
`O` supplies the backend's one."""
function bubble_product(labels, unit, Nc, U, O)
    bub = O
    for a in labels
        a == unit && continue
        da = nothing
        for b in labels
            if Nc(a, b, unit); da = b; break; end
        end
        da === nothing && continue
        k = (a, da, a, a, unit, unit)
        haskey(U, k) && (bub *= U[k])
    end
    bub
end

# ---- msolve engine lane (UNTRUSTED alternative 0-dim solver; W1 knife candidate) ----

"""evaluate an SPoly (original variable indexing) at a QQBar assignment Dict{Int,QQBar}.
Negative exponents (Laurent trace expressions from the unit-monomial binomial rule)
invert the value; a ZERO value under a negative exponent returns `nothing` -- the
candidate is spurious (unit variables are provably nonzero on every true solution, so
only engine-side spurious solutions of the denominator-cleared system land here)."""
function _sp_eval(p, vals)
    acc = QQBAR(0)
    for (e, c) in p.terms
        t = QQBAR(Nemo.QQ(c))
        for (i, k) in enumerate(e)
            k == 0 && continue
            v = vals[i]
            if k < 0
                Nemo.iszero(v) && return nothing
                t *= inv(v)^(-k)
            else
                t *= v^k
            end
        end
        acc += t
    end
    acc
end

"""Read presolve controls as proposer-only operational limits.

Zero disables either limit. A stopped presolve still returns an exact partial
transformation and the caller continues with the complete exact solver, so
these controls never bound the mathematical proposition.
"""
function _presolve_limits(pop_env::String)
    raw_budget = parse(
        Float64, get(ENV, "AUTOTQFT_PRESOLVE_BUDGET", "Inf"))
    raw_budget >= 0 ||
        error("presolve watchdog must be nonnegative")
    raw_pops = parse(Int, get(ENV, pop_env, string(typemax(Int))))
    raw_pops >= 0 ||
        error("presolve queue-pop control must be nonnegative")
    (
        budget = iszero(raw_budget) ? Inf : raw_budget,
        max_pops = iszero(raw_pops) ? typemax(Int) : raw_pops)
end

"""Convert the Singular generators to SparsePolys, run the presolve knife (staged,
flushed progress -- probe #1 on R6_012 burned its budget in silence, so every stage
must be legible from runner.log even when a cap fires), print the reduction stats.
Returns (red_sparse, trace_dense, inconsistent, finished)."""
function _presolve_reduce(
        gens, nvv; units::Set{Int} = Set{Int}(),
        localized_monomial_zeros::Bool = true)
    t0 = time()
    sps = Vector{Presolve.SP}(undef, length(gens))
    for (k, g) in enumerate(gens)
        sps[k] = Presolve.sp_from_sparse_terms(
            zip(Singular.exponent_vectors(g),
                (Rational{BigInt}(Singular.QQ(c))
                 for c in Singular.coefficients(g))))
        k % 20000 == 0 && (println("presolve: converted ", k, "/", length(gens),
                                   " gens  t=", round(time() - t0; digits = 1),
                                   "s"); flush(stdout))
    end
    println("presolve: conversion done, ", length(gens), " gens  t=",
            round(time() - t0; digits = 1), "s"); flush(stdout)
    limits = _presolve_limits("AUTOTQFT_PRESOLVE_MAX_POPS")
    red, trace, inc, fin, _passes = Presolve.presolve_sparse_fixedpoint(
        sps, nvv;
        budget_s = limits.budget,
        max_pops = limits.max_pops,
        units = units,
        localized_monomial_zeros = localized_monomial_zeros,
        progress = (pass, kind, pops, elims) ->
            (println(
                 pass == 1 ? "presolve: " :
                     "presolve: closure pass $pass ",
                 kind, " pops=", pops, " elims=", elims,
                     "  t=", round(time() - t0; digits = 1), "s");
             flush(stdout)),
        pass_complete = (pass, summary) -> begin
            if pass > 1
                println(
                    "presolve: closure pass ", pass,
                    " vars ", nvv - summary.total_eliminations,
                    " gens ", summary.generators,
                    " terms ", summary.terms,
                    " new_elims ", summary.new_eliminations)
                flush(stdout)
            end
        end)
    println("presolve: vars ", nvv, " -> ", nvv - length(trace),
            ", gens ", length(gens), " -> ", length(red),
            ", terms ", sum(length(p) for p in red; init = 0),
            fin ? "" : "  BUDGET-STOP(partial, exact)",
            inc ? "  INCONSISTENT-FLAG" : ""); flush(stdout)
    (red, trace, inc, fin)
end

"""Continue exact presolve from an already sparse, original-indexed system.

The full-determinant toric proposer initially leaves localized monomial-zero equations
uneliminated because their zero/nonzero coordinates are useful branch information.  If that
proposer does not close every branch, this second pass restores the ordinary presolve policy
without rebuilding the original Singular generators.  Appending its trace to the first trace
preserves the usual reverse-order back-substitution semantics.
"""
function _presolve_continue(red, nvv; units::Set{Int} = Set{Int}())
    t0 = time()
    limits = _presolve_limits(
        "AUTOTQFT_PRESOLVE_FALLBACK_MAX_POPS")
    reduced, trace, inconsistent, finished, _passes =
        Presolve.presolve_sparse_fixedpoint(
        red, nvv;
        budget_s = limits.budget,
        max_pops = limits.max_pops,
        units = units,
        localized_monomial_zeros = true,
        progress = (pass, kind, pops, elims) ->
            (println(
                 pass == 1 ? "presolve: fallback " :
                     "presolve: fallback closure pass $pass ",
                 kind, " pops=", pops,
                     " elims=", elims, "  t=",
                     round(time() - t0; digits = 1), "s");
             flush(stdout)),
        pass_complete = (pass, summary) -> begin
            if pass > 1
                println(
                    "presolve: fallback closure pass ", pass,
                    " vars ", nvv - summary.total_eliminations,
                    " gens ", summary.generators,
                    " terms ", summary.terms,
                    " new_elims ", summary.new_eliminations)
                flush(stdout)
            end
        end)
    println("presolve: fallback vars ", nvv, " -> ",
            nvv - length(trace), ", gens ", length(red), " -> ",
            length(reduced), ", terms ",
            sum(length(p) for p in reduced; init = 0),
            finished ? "" : "  BUDGET-STOP(partial, exact)",
            inconsistent ? "  INCONSISTENT-FLAG" : "")
    flush(stdout)
    (reduced, trace, inconsistent, finished)
end

"""Exact variable-incidence decomposition of a reduced generator list.  Generators in different
groups share no variables, so over an algebraically closed coefficient field their affine variety
is a Cartesian product.  Consequently the full ideal is empty iff at least one component ideal is
empty.  This is useful for C4 certificate discovery and does not weaken the final full-generator
hash binding."""
function _generator_components(gens)
    vars = sort!(unique(v for p in gens for (m, _) in p for (v, _) in m))
    parent = Dict(v => v for v in vars)
    function root(v)
        r = v
        while parent[r] != r
            r = parent[r]
        end
        while parent[v] != v
            next = parent[v]
            parent[v] = r
            v = next
        end
        r
    end
    function unite(a, b)
        ra = root(a)
        rb = root(b)
        ra == rb || (parent[max(ra, rb)] = min(ra, rb))
    end
    genvars = Vector{Vector{Int}}(undef, length(gens))
    for (gi, p) in enumerate(gens)
        vs = sort!(unique(v for (m, _) in p for (v, _) in m))
        genvars[gi] = vs
        for v in Iterators.drop(vs, 1)
            unite(vs[1], v)
        end
    end
    groups = Dict{Int,Vector{Int}}()
    constants = Int[]
    for (gi, vs) in enumerate(genvars)
        if isempty(vs)
            push!(constants, gi)
        else
            push!(get!(groups, root(vs[1]), Int[]), gi)
        end
    end
    isempty(constants) || (groups[0] = constants)
    sort!(collect(values(groups)); by = g -> (length(g), first(g)))
end

"""Describe deterministic scalar-class prefixes without entering Singular.

This mirrors either initial order accepted by `_c4_incremental_std` on the
reduced sparse presentation.  It is an operational performance diagnostic:
the returned counts choose no generator and carry no solver or verdict force.
"""
function _c4_sparse_prefix_shapes(
        gens, requested_sizes; ordering::Symbol = :term_count)
    ordering in (
        :term_count, :variable_coverage, :term_count_coverage) ||
        error("unsupported sparse-prefix ordering")
    seen = Set{String}()
    representatives = Int[]
    for (index, generator) in enumerate(gens)
        signature = _toric_generator_signature(generator)
        signature in seen && continue
        push!(seen, signature)
        push!(representatives, index)
    end
    sizes = sort!(unique(
        min(length(representatives), Int(size))
        for size in requested_sizes if Int(size) > 0))
    isempty(sizes) && return NamedTuple[]
    sort!(representatives; by = index -> (length(gens[index]), index))
    if ordering in (:variable_coverage, :term_count_coverage)
        supports = Dict(
            index => BitSet(
                variable for (monomial, _) in gens[index]
                for (variable, _) in monomial)
            for index in representatives)
        available = copy(representatives)
        ordered = Int[]
        covered = BitSet()
        while length(ordered) < maximum(sizes)
            sort!(available; by = index -> begin
                support = supports[index]
                new_support = length(setdiff(support, covered))
                score = ordering == :variable_coverage ?
                    (-new_support, length(gens[index])) :
                    (length(gens[index]), -new_support)
                (isempty(support) ? 0 : 1, score..., index)
            end)
            index = popfirst!(available)
            push!(ordered, index)
            union!(covered, supports[index])
        end
        append!(ordered, available)
        representatives = ordered
    end
    [
        begin
            selected = representatives[1:size]
            term_counts = [length(gens[index]) for index in selected]
            variables = unique(
                variable for index in selected
                for (monomial, _) in gens[index]
                for (variable, _) in monomial)
            (
                generators = size,
                variables = length(variables),
                terms = sum(term_counts),
                min_terms = minimum(term_counts),
                max_terms = maximum(term_counts))
        end
        for size in sizes
    ]
end

"""Measure deterministic symbolic fill for variable orders on a sparse system.

Each generator contributes a clique on the variables occurring in it.  The
reported fill and induced width are exact for that primal graph and the named
heuristic, but no polynomial elimination is performed and the result is not a
Groebner-runtime prediction.  Prefix accounting reports the original
generators and monomial terms touched by the chosen variables so a later
bounded experiment can select one fixed, inspectable order.
"""
function _c4_variable_order_shape(
        gens; strategy::Symbol = :natural,
        requested_sizes = (16, 32, 64))
    strategy in (:natural, :minimum_degree, :minimum_fill) ||
        error("unsupported sparse variable-order strategy")
    generator_supports = BitSet[]
    term_supports = Tuple{BitSet,Int}[]
    for generator in gens
        support = BitSet()
        for (monomial, _) in generator
            term_support = BitSet(first(pair) for pair in monomial)
            union!(support, term_support)
            isempty(term_support) || push!(
                term_supports,
                (term_support, sum(last(pair) for pair in monomial; init = 0)))
        end
        push!(generator_supports, support)
    end
    variables = sort!(unique(
        variable for support in generator_supports for variable in support))
    adjacency = Dict(variable => BitSet() for variable in variables)
    for support in generator_supports
        members = collect(support)
        for left_index in eachindex(members)
            left = members[left_index]
            for right_index in (left_index + 1):length(members)
                right = members[right_index]
                push!(adjacency[left], right)
                push!(adjacency[right], left)
            end
        end
    end
    initial_edges = sum(length(adjacency[v]) for v in variables; init = 0) ÷ 2
    sizes = sort!(unique(
        min(length(variables), Int(size))
        for size in requested_sizes if Int(size) > 0))
    isempty(variables) || push!(sizes, length(variables))
    unique!(sort!(sizes))

    active = BitSet(variables)
    eliminated = BitSet()
    order = Int[]
    fill_edges = 0
    induced_width = 0
    prefix_shapes = NamedTuple[]
    function active_neighbors(variable)
        sort!(collect(intersect(adjacency[variable], active)))
    end
    function missing_edges(neighbors)
        missing = 0
        for left_index in eachindex(neighbors)
            left = neighbors[left_index]
            for right_index in (left_index + 1):length(neighbors)
                neighbors[right_index] in adjacency[left] || (missing += 1)
            end
        end
        missing
    end
    function candidate_score(variable)
        neighbors = active_neighbors(variable)
        degree = length(neighbors)
        missing = missing_edges(neighbors)
        strategy == :minimum_degree ?
            (degree, missing, variable) : (missing, degree, variable)
    end
    for step in eachindex(variables)
        variable = if strategy == :natural
            first(active)
        else
            scored = sort!([
                (candidate_score(candidate), candidate)
                for candidate in active])
            last(first(scored))
        end
        neighbors = active_neighbors(variable)
        induced_width = max(induced_width, length(neighbors))
        added = missing_edges(neighbors)
        for left_index in eachindex(neighbors)
            left = neighbors[left_index]
            for right_index in (left_index + 1):length(neighbors)
                right = neighbors[right_index]
                push!(adjacency[left], right)
                push!(adjacency[right], left)
            end
        end
        fill_edges += added
        for neighbor in neighbors
            delete!(adjacency[neighbor], variable)
        end
        delete!(active, variable)
        push!(eliminated, variable)
        push!(order, variable)
        if step in sizes
            touched_generators = count(
                support -> !isdisjoint(support, eliminated),
                generator_supports)
            closed_generators = count(
                support -> !isempty(support) && issubset(support, eliminated),
                generator_supports)
            touched_terms = [
                degree for (support, degree) in term_supports
                if !isdisjoint(support, eliminated)]
            remaining_max_degree = isempty(active) ? 0 : maximum(
                length(intersect(adjacency[v], active)) for v in active)
            push!(prefix_shapes, (
                variables = step,
                touched_generators = touched_generators,
                closed_generators = closed_generators,
                touched_terms = length(touched_terms),
                maximum_monomial_degree =
                    isempty(touched_terms) ? 0 : maximum(touched_terms),
                total_monomial_degree = sum(touched_terms; init = 0),
                cumulative_fill_edges = fill_edges,
                remaining_max_degree = remaining_max_degree))
        end
    end
    (
        strategy = string(strategy),
        variables = length(variables),
        initial_edges = initial_edges,
        fill_edges = fill_edges,
        induced_width = induced_width,
        first_variables = order[1:min(end, 16)],
        prefix_shapes = prefix_shapes)
end

"""Mathematical M1 units: indices of keys living in 1x1 F-blocks.  This function is
environment-independent because certificate replay must reconstruct the theorem scope from N."""
function m1_unit_keys(keys)
    cnt = Dict{NTuple{4,String},Int}()
    for k in keys
        b = (k[1], k[2], k[3], k[4])
        cnt[b] = get(cnt, b, 0) + 1
    end
    Set{Int}(i for (i, k) in enumerate(keys) if cnt[(k[1], k[2], k[3], k[4])] == 1)
end

"""Operational presolve unit set.  The kill switch changes only the proposer algorithm; it
cannot change `m1_unit_keys`, which is the independently rebuilt proof premise."""
function _unit_keys(keys)
    get(ENV, "AUTOTQFT_PRESOLVE_UNITS", "1") == "0" && return Set{Int}()
    m1_unit_keys(keys)
end

"""Parse a strictly positive, comma-separated operational ladder.  Invalid campaign
configuration fails closed instead of silently selecting a different exact-algebra path."""
function _env_positive_ints(name, default)
    raw = strip(get(ENV, name, ""))
    isempty(raw) && return collect(Int, default)
    vals = parse.(Int, split(raw, ","))
    (isempty(vals) || any(v -> v <= 0, vals) || length(vals) != length(unique(vals))) &&
        error("$name must be a nonempty list of distinct positive integers")
    vals
end

"""extend reduced-system solutions to the full key space by reverse-trace
back-substitution; a `nothing` from _sp_eval (zero under a negative exponent) marks
the candidate SPURIOUS -- dropped, with a count printed for the run log."""
function _extend_by_trace(raw0, trace, keys, nvv)
    full = Dict{Int,Nemo.QQBarFieldElem}[]
    spurious = 0
    for sol in raw0
        s = copy(sol)
        ok = true
        for (i, expr) in reverse(trace)
            v = _sp_eval(expr, s)
            v === nothing && (ok = false; break)
            s[i] = v
        end
        ok ? push!(full, s) : (spurious += 1)
    end
    spurious > 0 && (println("presolve: dropped ", spurious,
                             " spurious candidate(s) (unit=0)"); flush(stdout))
    [Dict(keys[i] => get(sol, i, QQBAR(0)) for i in 1:nvv) for sol in full]
end

"""Restrict a presolve proposal to the open set used by localized completeness.

Every 1x1 associator block is invertible in a fusion category, hence its sole coordinate is
nonzero.  Dropping a proposal outside this open set cannot remove a category; it only aligns the
enumerated set with the independently certified localization.  Larger-block determinants remain
the exact checker's responsibility."""
function _filter_m1_unit_tables(tables, keys)
    units = m1_unit_keys(keys)
    kept = FTable[]
    dropped = 0
    for table in tables
        if all(i -> !Nemo.iszero(get(table, keys[i], QQBAR(0))), units)
            push!(kept, table)
        else
            dropped += 1
        end
    end
    dropped > 0 && (println("presolve: dropped ", dropped,
                            " proposal(s) outside the all-M1-unit open set");
                    flush(stdout))
    kept
end

_sm_exp(m, i::Int) = begin
    for (v, k) in m
        v == i && return k
        v > i && break
    end
    0
end

"""Canonical signature for a sparse rational polynomial, used only after coefficient
normalization.  Immutable tuple keys avoid a quadratic exact-equality scan."""
function _sparse_poly_signature(p::Presolve.SP)
    Tuple((Tuple(m), numerator(c), denominator(c))
          for (m, c) in sort!(collect(p); by = t -> t[1]))
end

"""Factor the common monomial from a nonzero sparse polynomial and normalize its first
coefficient to one.  The common monomial contributes only coordinate nonvanishing conditions;
the residual contributes at most one Rabinowitsch factor."""
function _normalize_nonzero_condition(p::Presolve.SP)
    isempty(p) && return (Int[], p)
    terms = sort!(collect(p); by = t -> t[1])
    common = Dict{Int,Int}(v => k for (v, k) in terms[1][1])
    for (m, _) in Iterators.drop(terms, 1)
        md = Dict{Int,Int}(m)
        for v in collect(keys(common))
            k = min(common[v], get(md, v, 0))
            k == 0 ? delete!(common, v) : (common[v] = k)
        end
    end
    residual = Presolve.SP()
    for (m, c) in terms
        mr = Tuple{Int,Int}[]
        for (v, k) in m
            r = k - get(common, v, 0)
            r == 0 || push!(mr, (v, r))
        end
        Presolve._padd!(residual, mr, c)
    end
    first_coeff = sort!(collect(residual); by = t -> t[1])[1][2]
    normalized = Presolve.SP(
        copy(m) => c / first_coeff for (m, c) in residual)
    (sort!(collect(keys(common))), normalized)
end

"""Propagate the nonvanishing of every original M1-backed 1x1 coordinate through an exact
presolve trace.

At each substitution, Laurent denominators are cleared immediately.  Such denominators are
independently restricted to M1 units, all of whose nonvanishing conditions are propagated in
parallel, so clearing them preserves the open set.  The final result is a deterministic list of
polynomials in compact kept-variable indexing.  A zero polynomial is retained: its inverse
equation is `-1`, correctly proving that the localized variety is empty."""
function _localized_m1_conditions(trace, kept::Vector{Int}, nvv::Int,
                                  mathematical_units::Set{Int})
    factors = Union{Nothing,Presolve.SP}[]
    occ = [Set{Int}() for _ in 1:nvv]
    for i in sort!(collect(mathematical_units))
        p = Presolve.SP(Presolve.SM([(i, 1)]) => one(Presolve.Q))
        push!(factors, p)
        push!(occ[i], length(factors))
    end
    for (i, dense_expr) in trace
        expr = Presolve._to_sparse(dense_expr)
        for (m, _) in expr, (v, k) in m
            k < 0 && !(v in mathematical_units) &&
                error("presolve trace denominator is not an M1 unit")
        end
        affected = sort!(collect(occ[i]))
        for fi in affected
            p = factors[fi]
            p === nothing && continue
            oldvars = Presolve._vars_of(p)
            # Factors are denominator-cleared after every step, so x_i occurs only with
            # nonnegative powers and Presolve._subst is an exact polynomial substitution.
            any(m -> _sm_exp(m, i) < 0, keys(p)) &&
                error("localization factor retained a negative exponent")
            q = Presolve._clear_denoms(Presolve._subst(p, i, expr))
            newvars = Presolve._vars_of(q)
            for v in setdiff(oldvars, newvars)
                delete!(occ[v], fi)
            end
            for v in setdiff(newvars, oldvars)
                push!(occ[v], fi)
            end
            factors[fi] = q
        end
        empty!(occ[i])
    end

    remap = Dict{Int,Int}(old => new for (new, old) in enumerate(kept))
    monomial_support = Set{Int}()
    residuals = Dict{Any,Presolve.SP}()
    for p0 in factors
        p0 === nothing && continue
        compact = Presolve.SP()
        for (m, c) in p0
            all(haskey(remap, v) for (v, _) in m) ||
                error("localization factor still contains an eliminated variable")
            Presolve._padd!(
                compact, Presolve.SM([(remap[v], k) for (v, k) in m]), c)
        end
        isempty(compact) && return Presolve.SP[compact]
        support, residual = _normalize_nonzero_condition(compact)
        union!(monomial_support, support)
        # A nonzero constant residual adds no condition.
        if !(length(residual) == 1 && isempty(first(keys(residual))))
            sig = _sparse_poly_signature(residual)
            residuals[sig] = residual
        end
    end
    out = Presolve.SP[]
    if !isempty(monomial_support)
        push!(out, Presolve.SP(
            Presolve.SM([(i, 1) for i in sort!(collect(monomial_support))]) =>
                one(Presolve.Q)))
    end
    for sig in sort!(collect(keys(residuals)); by = repr)
        push!(out, residuals[sig])
    end
    out
end

function _compact_reduced_generators(red, kept::Vector{Int})
    remap = Dict{Int,Int}(old => new for (new, old) in enumerate(kept))
    out = Presolve.SP[]
    for p in red
        q = Presolve.SP()
        for (m, c) in p
            all(haskey(remap, v) for (v, _) in m) ||
                error("reduced generator still contains an eliminated variable")
            Presolve._padd!(q, Presolve.SM([(remap[v], k) for (v, k) in m]), c)
        end
        isempty(q) || push!(out, q)
    end
    out
end

function _singular_sparse_poly(R, p::Presolve.SP, total_nvars::Int)
    B = Singular.MPolyBuildCtx(R)
    buf = zeros(Int, total_nvars)
    for (m, c) in p
        fill!(buf, 0)
        for (v, e) in m
            buf[v] = e
        end
        Singular.push_term!(B, Singular.QQ(c), buf)
    end
    Singular.finish(B)
end

const C4_LOCALIZED_GENERATOR_NORMALIZATIONS = (
    "none@v1",
    "m1_unit_content_scalar_dedup@v1",
)

"""Build the reduced all-M1-unit localization as a polynomial ideal.

For conditions `p_j != 0`, append independent variables `z_j` and equations
`z_j*p_j - 1`.  Projection to the kept coordinates is a bijection onto the localized variety,
including scheme multiplicity, so `vdim` of this Rabinowitsch ideal is the required localized
count.  Separate inverse variables avoid expanding a potentially exponential product of sparse
factors.

The versioned unit-content normalization divides each reduced generator only by a common
monomial supported on the same independently propagated M1 units, then removes scalar-equal
rows.  These elements are invertible in the Rabinowitsch presentation, so this changes only its
presentation, not the localized ideal.  The selected normalization is persisted in the witness
context and independently reconstructed by replay."""
function _localized_presolve_system(red, trace, kept::Vector{Int}, nvv::Int,
                                    mathematical_units::Set{Int};
                                    ordering::Symbol = :degrevlex,
                                    generator_normalization::String =
                                        "none@v1")
    generator_normalization in C4_LOCALIZED_GENERATOR_NORMALIZATIONS ||
        error("unsupported localized-generator normalization")
    compact = _compact_reduced_generators(red, kept)
    if generator_normalization ==
       "m1_unit_content_scalar_dedup@v1"
        remap = Dict(old => new for (new, old) in enumerate(kept))
        compact_units = Set(
            remap[old]
            for old in intersect(Set(kept), mathematical_units))
        compact = _toric_compact_localized_generators(
            compact, compact_units)
    end
    conditions = _localized_m1_conditions(trace, kept, nvv, mathematical_units)
    reduced_nvars = length(kept)
    factor_count = length(conditions)
    anchor = reduced_nvars == 0 && factor_count == 0
    total_nvars = reduced_nvars + factor_count + (anchor ? 1 : 0)
    names = vcat(["y$j" for j in 1:reduced_nvars],
                 ["z$j" for j in 1:factor_count],
                 anchor ? ["anchor"] : String[])
    R, vars = Singular.polynomial_ring(
        Singular.QQ, names; ordering = ordering)
    gens = [_singular_sparse_poly(R, p, total_nvars) for p in compact]
    for (j, p) in enumerate(conditions)
        pp = _singular_sparse_poly(R, p, total_nvars)
        push!(gens, vars[reduced_nvars + j] * pp - one(R))
    end
    anchor && push!(gens, vars[end])
    (ring = R, vars = vars, gens = gens, reduced_nvars = reduced_nvars,
     factor_count = factor_count, anchor = anchor, conditions = conditions,
     generator_normalization = generator_normalization)
end

include(joinpath(@__DIR__, "Toric.jl"))

function _c4_certificate_probe_config()
    try
        db = _env_positive_ints(
            "AUTOTQFT_C4_SLICE_DEGREE_BOUNDS", (2, 3, 4, 6, 8))
        sm = parse(Int, get(ENV, "AUTOTQFT_C4_WITNESS_SMAX", "16"))
        sm > 0 || error("C4 witness smax must be positive")
        strategy = get(
            ENV, "AUTOTQFT_C4_GENERATOR_CORE",
            "term_count_geometric_prefix")
        strategy == "term_count_geometric_prefix" ||
            error("unsupported C4 generator-core strategy")
        generator_core_threshold = parse(
            Int, get(ENV, "AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD", "4096"))
        generator_core_threshold > 0 ||
            error("C4 generator-core threshold must be positive")
        bounded_gb = get(ENV, "AUTOTQFT_C4_BOUNDED_GB", "std")
        bounded_gb in ("std", "slimgb") ||
            error("unsupported C4 bounded Groebner engine")
        stage_budget = parse(
            Int, get(ENV, "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET", "0"))
        stage_budget >= 0 ||
            error("C4 bounded stage budget must be nonnegative")
        search = get(
            ENV, "AUTOTQFT_C4_CANDIDATE_SEARCH", "geometric_prefix")
        search in (
            "geometric_prefix", "term_count_windows",
            "adaptive_term_count") ||
            error("unsupported C4 candidate search")
        window = parse(
            Int, get(ENV, "AUTOTQFT_C4_CANDIDATE_WINDOW", "4096"))
        window > 0 || error("C4 candidate window must be positive")
        window_min = parse(
            Int,
            get(
                ENV, "AUTOTQFT_C4_CANDIDATE_WINDOW_MIN_GENERATORS",
                "32768"))
        window_min > 0 ||
            error("C4 candidate window switch must be positive")
        (
            db = db, smax = sm, strategy = strategy,
            generator_core_threshold = generator_core_threshold,
            bounded_gb = bounded_gb,
            stage_budget = stage_budget,
            search = search, window = window,
            window_min = window_min)
    catch
        nothing
    end
end

"""Build the exact reduced Singular presentation without constructing an ideal."""
function _c4_reduced_singular_system(
        red, kept::Vector{Int}, units::Set{Int};
        ordering::Symbol = :lex)
    ordering in (:lex, :degrevlex) ||
        error("unsupported reduced C4 ring ordering")
    S, ys = Singular.polynomial_ring(
        Singular.QQ, ["y$j" for j in eachindex(kept)];
        ordering = ordering)
    remap = Dict{Int,Int}(i => j for (j, i) in enumerate(kept))
    buf = zeros(Int, length(kept))
    sgens = Vector{typeof(zero(S))}(undef, length(red))
    for (k, p) in enumerate(red)
        B = Singular.MPolyBuildCtx(S)
        for (m, c) in p
            fill!(buf, 0)
            for (v, e) in m
                buf[remap[v]] = e
            end
            Singular.push_term!(B, Singular.QQ(c), buf)
        end
        sgens[k] = Singular.finish(B)
        k % 20000 == 0 &&
            (println("presolve: built ", k, "/", length(red));
             flush(stdout))
    end
    lambda = one(S)
    for (j, i) in enumerate(kept)
        i in units && (lambda *= ys[j])
    end
    # Scalar multiples generate exactly the same polynomial ideal.  Keep the
    # complete list for witness hashes and replay, while handing one canonical
    # representative of each scalar class to the untrusted discovery engine.
    # `solver_indices` maps every compact entry back to the complete list.
    seen = Set{String}()
    solver_indices = Int[]
    for (i, generator) in enumerate(red)
        signature = _toric_generator_signature(generator)
        signature in seen && continue
        push!(seen, signature)
        push!(solver_indices, i)
    end
    (
        ring = S,
        variables = ys,
        generators = sgens,
        solver_generators = sgens[solver_indices],
        solver_indices = solver_indices,
        lambda = lambda)
end

const C4_INCREMENTAL_GB_MIN_INITIAL_BATCH = 64
const C4_INCREMENTAL_GB_GENERATORS_PER_VARIABLE = 16
const C4_INCREMENTAL_GB_MAX_BATCH = 4096
const C4_INCREMENTAL_GB_PRODUCTION_BATCH = 16
const C4_INCREMENTAL_GB_EXPERIMENTAL_BATCH8 = 8
const C4_INCREMENTAL_GB_EXPERIMENTAL_BATCH4 = 4
const C4_LOCALIZED_M1_INCREMENTAL_STRATEGY =
    "localized_m1_incremental_std_v7"
const C4_EXACT_GB_STRATEGIES = (
    "std", "slimgb", "incremental_std_v1",
    "incremental_coverage_std_v2",
    "incremental_term_coverage_std_v3",
    "incremental_batch8_std_v4",
    "incremental_batch8_mstd_v5",
    "incremental_batch4_mstd_v6",
    C4_LOCALIZED_M1_INCREMENTAL_STRATEGY,
    "subset_unit_then_std_v1")

_c4_localized_first_strategy(strategy::String) =
    strategy == C4_LOCALIZED_M1_INCREMENTAL_STRATEGY

_c4_basis_strategy(strategy::String) =
    _c4_localized_first_strategy(strategy) ?
        "incremental_std_v1" : strategy
const C4_EXACT_GB_PROGRESS_SCHEMA =
    "singular-exact-gb-stage@v1-candidate"
const C4_EXACT_GB_PROGRESS_PREFIX = "AUTOTQFT_SINGULAR_PROGRESS "
# One-shot science drivers reserve stdout for their single canonical result.
# A persistent multiplex driver may explicitly bind this process-local sink to
# its controlled stdout protocol before accepting requests.
const C4_EXACT_GB_PROGRESS_IO = Ref{IO}(stderr)
const C4_NATIVE_PROTOCOL_ENABLED = Ref(false)

"""Emit verdict-inert exact-GB operational progress.

The callback is an optional observation sink, never part of the solver
contract.  A broken sink therefore cannot change the selected generators,
the ideal, the returned basis, or any downstream scientific result.
"""
function _c4_emit_progress(progress, event, iteration, selected,
                           basis_size, remaining; details...)
    progress === nothing && return nothing
    try
        progress(
            event, iteration, selected, basis_size, remaining; details...)
    catch
        nothing
    end
    nothing
end

"""Render one exact-GB phase event without constraining future detail keys."""
function _c4_exact_gb_progress_message(
        event, iteration, selected, basis_size, remaining; details...)
    detail(key) = get(details, key, nothing)
    system = detail(:system)
    added = detail(:added)
    processed_count = detail(:processed_count)
    input_count = detail(:input_count)
    candidate_count = detail(:candidate_count)
    added_term_count = detail(:added_term_count)
    added_min_terms = detail(:added_min_terms)
    added_max_terms = detail(:added_max_terms)
    added_variable_count = detail(:added_variable_count)
    selected_variable_count = detail(:selected_variable_count)
    candidate_ordering = detail(:candidate_ordering)
    basis_engine = detail(:basis_engine)
    carrier_size = detail(:carrier_size)
    dimension = detail(:dimension)
    presentation_generator_count =
        detail(:presentation_generator_count)
    presentation_variable_count =
        detail(:presentation_variable_count)
    presentation_term_count = detail(:presentation_term_count)
    presentation_min_terms = detail(:presentation_min_terms)
    presentation_max_terms = detail(:presentation_max_terms)
    presentation_max_monomial_degree =
        detail(:presentation_max_monomial_degree)
    presentation_total_monomial_degree =
        detail(:presentation_total_monomial_degree)
    decomposition_method = detail(:decomposition_method)
    decomposition_method_count = detail(:decomposition_method_count)
    component_count = detail(:component_count)
    unit_ideal_component = detail(:unit_ideal_component)
    duration_nanoseconds = detail(:duration_nanoseconds)
    string(
        system === nothing ? "pentagon" : String(system),
        ": exact GB ", event,
        " iteration=", iteration,
        " selected=", selected,
        " basis=", basis_size,
        " remaining=", remaining,
        added === nothing ? "" : " added=$(added)",
        processed_count === nothing ?
            "" : " processed=$(processed_count)",
        input_count === nothing ? "" : " inputs=$(input_count)",
        candidate_count === nothing ?
            "" : " candidates=$(candidate_count)",
        added_term_count === nothing ?
            "" : " added_terms=$(added_term_count)",
        added_min_terms === nothing ?
            "" : " added_term_range=$(added_min_terms)-$(added_max_terms)",
        added_variable_count === nothing ?
            "" : " added_variables=$(added_variable_count)",
        selected_variable_count === nothing ?
            "" : " selected_variables=$(selected_variable_count)",
        candidate_ordering === nothing ?
            "" : " candidate_ordering=$(candidate_ordering)",
        basis_engine === nothing ?
            "" : " basis_engine=$(basis_engine)",
        carrier_size === nothing ?
            "" : " carrier=$(carrier_size)",
        dimension === nothing ? "" : " dim=$(dimension)",
        presentation_generator_count === nothing ?
            "" : " presentation_generators=$(presentation_generator_count)",
        presentation_variable_count === nothing ?
            "" : " presentation_variables=$(presentation_variable_count)",
        presentation_term_count === nothing ?
            "" : " presentation_terms=$(presentation_term_count)",
        presentation_min_terms === nothing ?
            "" : " presentation_term_range=$(presentation_min_terms)-$(presentation_max_terms)",
        presentation_max_monomial_degree === nothing ?
            "" : " presentation_max_degree=$(presentation_max_monomial_degree)",
        presentation_total_monomial_degree === nothing ?
            "" : " presentation_total_degree=$(presentation_total_monomial_degree)",
        decomposition_method === nothing ?
            "" : " decomposition_method=$(decomposition_method)",
        decomposition_method_count === nothing ?
            "" : " decomposition_methods=$(decomposition_method_count)",
        component_count === nothing ?
            "" : " components=$(component_count)",
        unit_ideal_component === nothing ?
            "" : " unit_ideal_component=$(unit_ideal_component)",
        duration_nanoseconds === nothing ?
            "" : " t=$(round(duration_nanoseconds / 1_000_000_000; digits=3))s")
end

"""Return a verdict-inert structured/human exact-GB output sink."""
function _c4_exact_gb_progress_sink(system::String)
    (event, iteration, selected, basis_size, remaining; details...) -> begin
        progress_io = C4_EXACT_GB_PROGRESS_IO[]
        println(
            progress_io,
            C4_EXACT_GB_PROGRESS_PREFIX,
            _cjson(_c4_exact_gb_progress_document(
                event, iteration, selected, basis_size, remaining;
                system = system, details...)))
        println(progress_io, _c4_exact_gb_progress_message(
            event, iteration, selected, basis_size, remaining;
            system = system, details...))
        flush(progress_io)
    end
end

"""Build one structured, verdict-inert exact-GB stage observation."""
function _c4_exact_gb_progress_document(
        event, iteration, selected, basis_size, remaining; details...)
    normalized_details = Dict{String,Any}()
    for (key, value) in pairs(details)
        normalized_details[String(key)] =
            value isa Symbol ? String(value) : value
    end
    Dict{String,Any}(
        "schema" => C4_EXACT_GB_PROGRESS_SCHEMA,
        "stage" => String(event),
        "iteration" => iteration,
        "selected" => selected,
        "basis_size" => basis_size,
        "remaining" => remaining,
        "details" => normalized_details,
        "scientific_authority" => false,
        "execution_authority" => false,
        "resume_authority" => false,
        "standalone_authority" => false)
end

"""Run Singular's exact standard basis with native protocol visibility.

`with_prot` changes only libSingular's operational output and restores the
global option in a `finally` block.  It is enabled only when the caller has
already requested progress, so ordinary result-only routes retain their prior
stdout behavior.
"""
function _c4_observed_std(ideal, progress)
    (progress === nothing || !C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return Singular.std(ideal)
    Singular.with_prot(() -> Singular.std(ideal), true)
end

function _c4_observed_slimgb(ideal, progress)
    (progress === nothing || !C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return Singular.slimgb(ideal)
    Singular.with_prot(() -> Singular.slimgb(ideal), true)
end

function _c4_observed_mstd(ideal, progress)
    (progress === nothing || !C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return Singular.mstd(ideal)
    Singular.with_prot(() -> Singular.mstd(ideal), true)
end

function _c4_observed_stdfglm(ideal, progress)
    (progress === nothing || !C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return Singular.LibStandard.stdfglm(ideal)
    Singular.with_prot(
        () -> Singular.LibStandard.stdfglm(ideal), true)
end

function _c4_observed_saturation(ideal, denominator_ideal, progress)
    (progress === nothing || !C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return Singular.saturation(ideal, denominator_ideal)
    Singular.with_prot(
        () -> Singular.saturation(ideal, denominator_ideal), true)
end

function _c4_observed_radical(ideal, progress)
    (progress === nothing || !C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return Singular.LibPrimdec.radical(ideal)
    Singular.with_prot(
        () -> Singular.LibPrimdec.radical(ideal), true)
end

function _c4_observed_triangular_decomposition(decompose, ideal, progress)
    (progress === nothing || !C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return decompose(ideal)
    Singular.with_prot(() -> decompose(ideal), true)
end

"""Run one exact standard basis with explicit, verdict-inert phase bounds."""
function _c4_progress_std(
        ideal, progress, stage::String, selected::Int; details...)
    _c4_emit_progress(
        progress, stage * "_start", 1, selected, 0, 0;
        added = selected, input_count = selected,
        basis_engine = "std", details...)
    started = time_ns()
    basis = _c4_observed_std(ideal, progress)
    _c4_emit_progress(
        progress, stage * "_returned", 1, selected,
        Singular.ngens(basis), 0;
        added = selected, input_count = selected,
        basis_engine = "std",
        duration_nanoseconds = time_ns() - started,
        details...)
    basis
end

"""Expose radical construction separately from its following standard basis."""
function _c4_progress_radical(ideal, progress, selected::Int)
    _c4_emit_progress(
        progress, "completeness_radical_start", 1, selected, 0, 0;
        added = selected, input_count = selected)
    started = time_ns()
    radical = _c4_observed_radical(ideal, progress)
    _c4_emit_progress(
        progress, "completeness_radical_returned", 1, selected,
        Singular.ngens(radical), 0;
        added = selected, input_count = selected,
        duration_nanoseconds = time_ns() - started)
    radical
end

"""Adapt Witness membership phases to the common exact-GB progress shape."""
function _c4_witness_core_progress(progress)
    progress === nothing && return nothing
    (event, db, generators, power, seconds) ->
        _c4_emit_progress(
            progress, "witness_" * String(event), 1,
            Int(generators), 0, 0;
            degree_bound = db,
            membership_power = power,
            duration_nanoseconds =
                round(Int, Float64(seconds) * 1_000_000_000))
end

function _c4_generator_variable_count(generators)
    isempty(generators) && return 0
    exponent_vectors =
        collect(Singular.exponent_vectors(generators[1]))
    isempty(exponent_vectors) &&
        error("exact C4 Groebner input contains a zero generator")
    length(exponent_vectors[1])
end

function _c4_generator_support(generator)
    support = BitSet()
    for exponents in Singular.exponent_vectors(generator)
        for (index, exponent) in enumerate(exponents)
            iszero(exponent) || push!(support, index)
        end
    end
    support
end

"""Summarize the exact Singular presentation before a long basis call.

The summary is an operational linear scan.  It neither changes the ideal nor
selects a solver route, and callers must treat an unavailable summary as a
missing observation rather than a scientific failure.
"""
function _c4_singular_presentation_shape(generators)
    generator_count = length(generators)
    generator_count == 0 && return (
        generators = 0, variables = 0, terms = 0,
        min_terms = 0, max_terms = 0,
        max_monomial_degree = 0, total_monomial_degree = 0)
    variable_count = _c4_generator_variable_count(generators)
    term_counts = Int[]
    max_monomial_degree = 0
    total_monomial_degree = 0
    for generator in generators
        exponents = collect(Singular.exponent_vectors(generator))
        push!(term_counts, length(exponents))
        for vector in exponents
            degree = 0
            for exponent in vector
                value = Int(exponent)
                degree += value
            end
            max_monomial_degree = max(max_monomial_degree, degree)
            total_monomial_degree += degree
        end
    end
    (
        generators = generator_count,
        variables = variable_count,
        terms = sum(term_counts),
        min_terms = minimum(term_counts),
        max_terms = maximum(term_counts),
        max_monomial_degree = max_monomial_degree,
        total_monomial_degree = total_monomial_degree)
end

"""Choose one deterministic exact-GB batch with broad variable coverage.

The return value partitions `candidates`: every row occurs exactly once in
either `chosen` or `remaining`.  A nonzero constant is selected first because
it already generates the unit ideal.  Otherwise the greedy score maximizes
new variable support, then prefers fewer terms and the stable original input
ordinal.  This changes only the order in which the complete finite generator
list enters the incremental exact calculation; it never drops a row.
"""
function _c4_select_candidate_batch(
        candidates, original_indices::Vector{Int}, take::Int;
        ordering::Symbol = :term_count)
    0 <= take <= length(candidates) ||
        error("invalid exact C4 candidate batch size")
    ordering in (
        :term_count, :variable_coverage, :term_count_coverage) ||
        error("unsupported exact C4 candidate ordering")
    base_order = sort!(
        collect(eachindex(candidates));
        by = position -> begin
            local_index, generator = candidates[position]
            (
                length(Singular.coefficients(generator)),
                original_indices[local_index])
        end)
    if ordering == :term_count || take == 0
        chosen_positions = base_order[1:take]
        remaining_positions = base_order[take + 1:end]
        return (
            chosen = candidates[chosen_positions],
            remaining = candidates[remaining_positions])
    end

    supports = [_c4_generator_support(row[2]) for row in candidates]
    available = copy(base_order)
    chosen_positions = Int[]
    covered = BitSet()
    while length(chosen_positions) < take
        sort!(available; by = position -> begin
            local_index, generator = candidates[position]
            support = supports[position]
            new_support = length(setdiff(support, covered))
            term_count = length(Singular.coefficients(generator))
            score = ordering == :variable_coverage ?
                (-new_support, term_count) :
                (term_count, -new_support)
            (
                isempty(support) ? 0 : 1,
                score...,
                original_indices[local_index])
        end)
        position = popfirst!(available)
        push!(chosen_positions, position)
        union!(covered, supports[position])
    end
    sort!(available; by = position -> begin
        local_index, generator = candidates[position]
        (
            length(Singular.coefficients(generator)),
            original_indices[local_index])
    end)
    (
        chosen = candidates[chosen_positions],
        remaining = candidates[available])
end

function _c4_adaptive_initial_count(generators, maximum::Int)
    maximum > 0 || error("exact C4 Groebner batch maximum must be positive")
    min(
        length(generators),
        maximum,
        max(
            C4_INCREMENTAL_GB_MIN_INITIAL_BATCH,
            C4_INCREMENTAL_GB_GENERATORS_PER_VARIABLE *
                _c4_generator_variable_count(generators)))
end

"""Move exact QQ generators to the polynomial subring of their support.

If `S = QQ[x_i : i in support]`, `R` is the ambient polynomial ring, and `J`
is the ideal generated by these polynomials in `S`, then `R` is a faithfully
flat polynomial extension of `S`.  Hence `J = S` if and only if `J*R = R`.
This projection is exact for the prefix unit-ideal question; it is not an
equation selection, approximation, or reusable partial basis.
"""
function _c4_exact_support_projection(
        R, generators; ordering::Symbol = :degrevlex)
    isempty(generators) &&
        error("exact C4 support projection requires generators")
    ordering in (:lex, :degrevlex) ||
        error("unsupported exact C4 support-projection ordering")
    ambient_variables = Singular.nvars(R)
    active = BitSet()
    for generator in generators
        union!(active, _c4_generator_support(generator))
    end
    active_variables = collect(Int, active)
    if isempty(active_variables) || length(active_variables) == ambient_variables
        return (
            ring = R, generators = generators,
            active_variables = active_variables,
            ambient_variables = ambient_variables,
            applied = false)
    end

    S, _ = Singular.polynomial_ring(
        Singular.QQ, ["sp$i" for i in active_variables];
        ordering = ordering)
    projected = Vector{typeof(zero(S))}(undef, length(generators))
    exponents = zeros(Int, length(active_variables))
    for (generator_index, generator) in enumerate(generators)
        builder = Singular.MPolyBuildCtx(S)
        for (ambient_exponents, coefficient) in zip(
                Singular.exponent_vectors(generator),
                Singular.coefficients(generator))
            for (target, source) in enumerate(active_variables)
                exponents[target] = Int(ambient_exponents[source])
            end
            Singular.push_term!(
                builder, Singular.QQ(coefficient), exponents)
        end
        projected[generator_index] = Singular.finish(builder)
    end
    (
        ring = S, generators = projected,
        active_variables = active_variables,
        ambient_variables = ambient_variables,
        applied = true)
end

"""Measure a deterministic ladder of exact prefix ideals in killable children.

Every returned `proper_subideal` or `unit_ideal_candidate` is the exact result
for only the named generator prefix.  A timeout is operational, and no row is
a basis, completeness result, category verdict, or resume unit.  This helper
exists solely to choose between already constructed C4 presentations before a
full run is admitted.
"""
function _c4_exact_prefix_probe(
        R, generators, original_indices::Vector{Int}, prefix_sizes::Vector{Int};
        stage_budget_seconds::Int, engine::String = "std",
        known_unit_variables::Vector{Int} = Int[])
    length(original_indices) == length(generators) ||
        error("exact prefix probe generator-index map has the wrong length")
    isempty(generators) && error("exact prefix probe requires generators")
    (!isempty(prefix_sizes) &&
     issorted(prefix_sizes) &&
     length(prefix_sizes) == length(unique(prefix_sizes)) &&
     all(>(0), prefix_sizes) &&
     last(prefix_sizes) <= length(generators)) ||
        error("exact prefix probe sizes must be unique increasing input prefixes")
    stage_budget_seconds > 0 ||
        error("exact prefix probe stage budget must be positive")
    engine in ("std", "slimgb") ||
        error("exact prefix probe requires std or slimgb")
    ambient_variables = Singular.nvars(R)
    all(i -> 1 <= i <= ambient_variables, known_unit_variables) ||
        error("exact prefix probe known unit is outside the ambient ring")
    length(known_unit_variables) == length(unique(known_unit_variables)) ||
        error("exact prefix probe known units must be unique")
    known_units = Set(known_unit_variables)

    candidates = [(i, generators[i]) for i in eachindex(generators)]
    rows = Dict{String,Any}[]
    for size in prefix_sizes
        partition = _c4_select_candidate_batch(
            candidates, original_indices, size; ordering = :term_count)
        selected = last.(partition.chosen)
        selected_indices = sort!(original_indices[first.(partition.chosen)])
        shape = _c4_singular_presentation_shape(selected)
        projection = _c4_exact_support_projection(R, selected)
        selected_supports = _c4_generator_support.(selected)
        selected_term_supports = map(selected) do generator
            sort!([
                [
                    variable for variable in 1:ambient_variables
                    if ambient_exponents[variable] > 0
                ]
                for ambient_exponents in
                    Singular.exponent_vectors(generator)
            ])
        end
        active_known_units = sort!(collect(Int, intersect(
            Set(projection.active_variables), known_units)))
        active_nonunits = sort!(collect(Int, setdiff(
            Set(projection.active_variables), known_units)))
        unit_only_generators = count(
            support -> issubset(support, known_units), selected_supports)
        binomial_generators = count(
            generator -> length(Singular.coefficients(generator)) == 2,
            selected)
        common_factor_supports = map(selected) do generator
            exponent_rows = collect(Singular.exponent_vectors(generator))
            BitSet(
                variable for variable in 1:ambient_variables
                if minimum(row[variable] for row in exponent_rows) > 0)
        end
        opposite_coefficient_binomials = count(selected) do generator
            coefficients = collect(Singular.coefficients(generator))
            length(coefficients) == 2 && iszero(sum(coefficients))
        end
        coprime_toric_binomials = count(eachindex(selected)) do index
            coefficients = collect(Singular.coefficients(selected[index]))
            length(coefficients) == 2 && iszero(sum(coefficients)) &&
                isempty(common_factor_supports[index])
        end
        println(
            "presolve: exact prefix probe start (selected=", size,
            ", terms=", shape.terms,
            ", variables=", length(projection.active_variables),
            "/", projection.ambient_variables,
            ", known_units=", length(active_known_units),
            ", nonunits=", length(active_nonunits),
            ", engine=", engine,
            ", budget=", stage_budget_seconds, "s)")
        flush(stdout)
        started = time_ns()
        outcome = try
            Witness._unit_ideal_probe_isolated(
                projection.ring, projection.generators,
                engine, stage_budget_seconds) ?
                "unit_ideal_candidate" : "proper_subideal"
        catch err
            err isa Witness.ExactProbeBudgetExceeded ? "timeout" : rethrow()
        end
        duration_nanoseconds = time_ns() - started
        println(
            "presolve: exact prefix probe returned (selected=", size,
            ", outcome=", outcome,
            ", t=", round(duration_nanoseconds / 1_000_000_000; digits = 3),
            "s)")
        flush(stdout)
        push!(rows, Dict{String,Any}(
            "selected_generators" => size,
            "selected_original_indices" => selected_indices,
            "terms" => shape.terms,
            "min_terms" => shape.min_terms,
            "max_terms" => shape.max_terms,
            "max_monomial_degree" => shape.max_monomial_degree,
            "total_monomial_degree" => shape.total_monomial_degree,
            "ambient_variables" => projection.ambient_variables,
            "active_variables" => length(projection.active_variables),
            "active_variable_indices" => projection.active_variables,
            "known_unit_variables" => length(active_known_units),
            "known_unit_variable_indices" => active_known_units,
            "nonunit_variables" => length(active_nonunits),
            "nonunit_variable_indices" => active_nonunits,
            "unit_only_generators" => unit_only_generators,
            "binomial_generators" => binomial_generators,
            "generator_support_indices" =>
                [collect(Int, support) for support in selected_supports],
            "generator_term_support_indices" => selected_term_supports,
            "common_factor_generators" =>
                count(support -> !isempty(support), common_factor_supports),
            "common_factor_variable_indices" =>
                [collect(Int, support) for support in common_factor_supports],
            "opposite_coefficient_binomials" =>
                opposite_coefficient_binomials,
            "coprime_toric_binomials" => coprime_toric_binomials,
            "support_projection" => "exact_polynomial_subring@v1",
            "outcome" => outcome,
            "duration_nanoseconds" => duration_nanoseconds,
            "scientific_authority" => false,
            "resume_authority" => false))
        outcome == "unit_ideal_candidate" && break
    end
    rows
end

"""Probe the same selected prefix after complete propagated M1 localization.

`compact_source_indices` maps the unchanged compact generators at the front of
`localized.gens` back to the reduced system.  Every remaining generator is an
existing Rabinowitsch condition from `_localized_presolve_system`.  Thus this
diagnostic changes only the open set, not the selected Pentagon equations, and
never treats a prefix result as a complete-ideal or category verdict.
"""
function _c4_exact_localized_prefix_probe(
        localized, compact_source_indices::Vector{Int},
        selected_source_index_rows::Vector{Vector{Int}};
        stage_budget_seconds::Int, engine::String = "std")
    stage_budget_seconds > 0 ||
        error("localized exact prefix stage budget must be positive")
    engine in ("std", "slimgb") ||
        error("localized exact prefix probe requires std or slimgb")
    length(compact_source_indices) == length(unique(compact_source_indices)) ||
        error("localized compact-source indices must be unique")
    compact_count = length(compact_source_indices)
    compact_count <= length(localized.gens) ||
        error("localized compact-source map exceeds its presentation")
    source_to_compact = Dict(
        source => position
        for (position, source) in enumerate(compact_source_indices))
    localization_generators = localized.gens[(compact_count + 1):end]
    expected_localization_generators =
        localized.factor_count + (localized.anchor ? 1 : 0)
    length(localization_generators) == expected_localization_generators ||
        error("localized Rabinowitsch generator count changed")

    rows = Dict{String,Any}[]
    for selected_source_indices in selected_source_index_rows
        all(haskey(source_to_compact, index)
            for index in selected_source_indices) ||
            error("localized exact prefix references an absent source generator")
        selected = [
            localized.gens[source_to_compact[index]]
            for index in selected_source_indices]
        generators = vcat(selected, localization_generators)
        projection = _c4_exact_support_projection(
            localized.ring, generators)
        shape = _c4_singular_presentation_shape(projection.generators)
        println(
            "presolve: localized exact prefix probe start (selected=",
            length(selected), ", localization=",
            length(localization_generators), ", terms=", shape.terms,
            ", variables=", length(projection.active_variables),
            "/", projection.ambient_variables, ", engine=", engine,
            ", budget=", stage_budget_seconds, "s)")
        flush(stdout)
        started = time_ns()
        outcome = try
            Witness._unit_ideal_probe_isolated(
                projection.ring, projection.generators,
                engine, stage_budget_seconds) ?
                "unit_ideal_candidate" : "proper_subideal"
        catch err
            err isa Witness.ExactProbeBudgetExceeded ?
                "timeout" : rethrow()
        end
        duration_nanoseconds = time_ns() - started
        println(
            "presolve: localized exact prefix probe returned (selected=",
            length(selected), ", outcome=", outcome, ", t=",
            round(duration_nanoseconds / 1_000_000_000; digits = 3),
            "s)")
        flush(stdout)
        push!(rows, Dict{String,Any}(
            "selected_generators" => length(selected),
            "selected_original_indices" => selected_source_indices,
            "localization_generators" => length(localization_generators),
            "localization_factor_count" => localized.factor_count,
            "total_generators" => length(generators),
            "terms" => shape.terms,
            "min_terms" => shape.min_terms,
            "max_terms" => shape.max_terms,
            "max_monomial_degree" => shape.max_monomial_degree,
            "total_monomial_degree" => shape.total_monomial_degree,
            "ambient_variables" => projection.ambient_variables,
            "active_variables" => length(projection.active_variables),
            "active_variable_indices" => projection.active_variables,
            "localization_model" => "rabinowitsch_factors@v1",
            "localization_unit_scope" => "all_m1_1x1",
            "support_projection" => "exact_polynomial_subring@v1",
            "outcome" => outcome,
            "duration_nanoseconds" => duration_nanoseconds,
            "scientific_authority" => false,
            "resume_authority" => false))
        outcome == "unit_ideal_candidate" && break
    end
    rows
end

"""Compute a complete exact standard basis by deterministic ideal growth.

Let `G_k` be a Groebner basis of the ideal generated by the already selected
original generators.  Every pending original generator is reduced exactly
modulo `G_k`.  A zero remainder is already in that ideal and can be discarded
permanently; a deterministic batch of nonzero remainders is added and a new
exact basis is computed.  Since

    <G_k, remainder(g, G_k)> = <G_k, g>,

each iteration preserves the ideal generated by its selected original
generators.  Every nonterminal iteration strictly enlarges that ideal and adds
at least one member of the finite input list.  Termination therefore returns a
Groebner basis of the complete input ideal, not a bounded approximation.

With `basis_engine=:mstd`, Singular additionally returns a minimal generating
set `M_k` for exactly the same ideal as `G_k`.  Pending rows are still reduced
against the full Groebner basis; only the next presentation is formed from
`M_k` plus the new exact remainders.  Thus this option changes representation
size, never the ideal, the finite denominator, or the terminal criterion.

`original_indices` binds compact scalar-class representatives back to the
complete generator list.  If the unit ideal appears early, the returned
`core_indices` are a sound candidate core for later exact cofactor extraction;
they are never themselves admission evidence.
"""
function _c4_incremental_std(
        R, generators;
        original_indices::Vector{Int} = collect(eachindex(generators)),
        initial_batch::Int = 0,
        max_batch::Int = C4_INCREMENTAL_GB_MAX_BATCH,
        candidate_ordering::Symbol = :term_count,
        basis_engine::Symbol = :std,
        progress = nothing)
    length(original_indices) == length(generators) ||
        error("incremental Groebner generator-index map has the wrong length")
    initial_batch >= 0 ||
        error("incremental Groebner initial batch must be nonnegative")
    max_batch > 0 ||
        error("incremental Groebner maximum batch must be positive")
    candidate_ordering in (
        :term_count, :variable_coverage, :term_count_coverage) ||
        error("unsupported incremental Groebner candidate ordering")
    basis_engine in (:std, :mstd) ||
        error("unsupported incremental Groebner basis engine")
    if progress !== nothing
        outer_progress = progress
        input_total = length(generators)
        progress = (
                event, iteration, selected, basis_size, remaining;
                details...) ->
            outer_progress(
                event, iteration, selected, basis_size, remaining;
                input_total = input_total,
                resolved_count = input_total - selected - remaining,
                details...)
    end
    isempty(generators) &&
        return (
            basis = Singular.std(Singular.Ideal(R, [zero(R)])),
            core_indices = Int[],
            selected = 0,
            iterations = 0)
    effective_initial = initial_batch == 0 ?
        _c4_adaptive_initial_count(generators, max_batch) :
        initial_batch
    max_batch >= effective_initial ||
        error("incremental Groebner maximum batch is below its initial batch")

    # `_c4_select_candidate_batch` owns the one canonical ordering pass.  A
    # pre-sort here and a second sort of the reconstructed candidate rows used
    # to repeat the same potentially expensive Singular coefficient walk
    # without changing the chosen or remaining rows.
    pending = collect(eachindex(generators))
    selected = Int[]
    selected_variable_support = BitSet()
    basis = nothing
    basis_carrier = nothing
    iteration = 0
    batch_size = effective_initial

    while true
        iteration += 1
        prior_basis_size = basis === nothing ? 0 : Singular.ngens(basis)
        _c4_emit_progress(
            progress, "scan_start", iteration, length(selected),
            prior_basis_size, length(pending);
            input_count = length(pending))
        scan_started = time_ns()
        candidates = Tuple{Int,typeof(generators[1])}[]
        scan_total = length(pending)
        scan_cadence = max(1, cld(scan_total, 20))
        if basis === nothing
            for (processed, i) in enumerate(pending)
                push!(candidates, (i, generators[i]))
                if processed == scan_total || processed % scan_cadence == 0
                    _c4_emit_progress(
                        progress, "scan_progress", iteration,
                        length(selected), prior_basis_size,
                        scan_total - processed;
                        processed_count = processed,
                        input_count = scan_total,
                        candidate_count = length(candidates))
                end
            end
        else
            for (processed, i) in enumerate(pending)
                remainder = Singular.reduce(generators[i], basis)
                iszero(remainder) ||
                    push!(candidates, (i, remainder))
                if processed == scan_total || processed % scan_cadence == 0
                    _c4_emit_progress(
                        progress, "scan_progress", iteration,
                        length(selected), prior_basis_size,
                        scan_total - processed;
                        processed_count = processed,
                        input_count = scan_total,
                        candidate_count = length(candidates))
                end
            end
        end
        _c4_emit_progress(
            progress, "scan_returned", iteration, length(selected),
            prior_basis_size, length(pending);
            candidate_count = length(candidates),
            duration_nanoseconds = time_ns() - scan_started)

        if isempty(candidates)
            _c4_emit_progress(
                progress, "complete", iteration, length(selected),
                Singular.ngens(basis), 0)
            return (
                basis = basis,
                core_indices = sort!(original_indices[selected]),
                selected = length(selected),
                iterations = iteration - 1)
        end

        take = min(batch_size, length(candidates))
        _c4_emit_progress(
            progress, "selection_start", iteration, length(selected),
            prior_basis_size, length(pending);
            added = take, candidate_count = length(candidates),
            candidate_ordering = String(candidate_ordering))
        selection_started = time_ns()
        partition = _c4_select_candidate_batch(
            candidates, original_indices, take;
            ordering = candidate_ordering)
        _c4_emit_progress(
            progress, "selection_returned", iteration, length(selected),
            prior_basis_size, length(pending);
            added = take, candidate_count = length(candidates),
            candidate_ordering = String(candidate_ordering),
            duration_nanoseconds = time_ns() - selection_started)
        chosen = partition.chosen
        chosen_local = first.(chosen)
        chosen_generators = last.(chosen)
        batch_shape = nothing
        if progress !== nothing
            try
                chosen_term_counts = [
                    length(Singular.coefficients(generator))
                    for generator in chosen_generators]
                chosen_variable_support = BitSet()
                for generator in chosen_generators
                    union!(
                        chosen_variable_support,
                        _c4_generator_support(generator))
                end
                union!(
                    selected_variable_support,
                    chosen_variable_support)
                batch_shape = (
                    added_term_count = sum(chosen_term_counts),
                    added_min_terms = minimum(chosen_term_counts),
                    added_max_terms = maximum(chosen_term_counts),
                    added_variable_count = length(chosen_variable_support),
                    selected_variable_count =
                        length(selected_variable_support))
            catch err
                (err isa InterruptException || err isa OutOfMemoryError) &&
                    rethrow()
                # Shape reporting is operational only.  If libSingular cannot
                # expose one support summary, retain the exact computation and
                # its ordinary progress events without the optional fields.
                batch_shape = nothing
            end
        end
        append!(selected, chosen_local)
        pending = first.(partition.remaining)
        inputs = basis === nothing ?
            chosen_generators :
            vcat(
                [basis_carrier[i]
                 for i in 1:Singular.ngens(basis_carrier)],
                chosen_generators)
        _c4_emit_progress(
            progress, "ideal_start", iteration, length(selected),
            prior_basis_size, length(pending);
            added = take, input_count = length(inputs))
        ideal_started = time_ns()
        ideal = Singular.Ideal(R, inputs)
        _c4_emit_progress(
            progress, "ideal_returned", iteration, length(selected),
            prior_basis_size, length(pending);
            added = take, input_count = length(inputs),
            duration_nanoseconds = time_ns() - ideal_started)
        if batch_shape === nothing
            _c4_emit_progress(
                progress, "basis_start", iteration, length(selected),
                prior_basis_size, length(pending);
                added = take, input_count = length(inputs),
                basis_engine = String(basis_engine),
                candidate_ordering = String(candidate_ordering))
        else
            _c4_emit_progress(
                progress, "basis_start", iteration, length(selected),
                prior_basis_size, length(pending);
                added = take, input_count = length(inputs),
                basis_engine = String(basis_engine),
                candidate_ordering = String(candidate_ordering),
                batch_shape...)
        end
        started = time_ns()
        if basis_engine == :mstd
            mstd_started = time_ns()
            mstd_basis, basis_carrier =
                _c4_observed_mstd(ideal, progress)
            _c4_emit_progress(
                progress, "basis_mstd_returned", iteration,
                length(selected), Singular.ngens(mstd_basis),
                length(pending);
                carrier_size = Singular.ngens(basis_carrier),
                duration_nanoseconds = time_ns() - mstd_started)
            _c4_emit_progress(
                progress, "basis_normalize_start", iteration,
                length(selected), Singular.ngens(mstd_basis),
                length(pending);
                carrier_size = Singular.ngens(basis_carrier))
            normalize_started = time_ns()
            # Singular.mstd documents its first result as a Groebner basis,
            # but Singular.jl does not mark the returned sideal as `isGB`.
            # Re-entering the public std route normalizes that wrapper state;
            # no private flag is forged and the represented ideal is unchanged.
            basis = _c4_observed_std(mstd_basis, progress)
            _c4_emit_progress(
                progress, "basis_normalize_returned", iteration,
                length(selected), Singular.ngens(basis),
                length(pending);
                carrier_size = Singular.ngens(basis_carrier),
                duration_nanoseconds = time_ns() - normalize_started)
        else
            basis = _c4_observed_std(ideal, progress)
            basis_carrier = basis
        end
        duration_nanoseconds = time_ns() - started
        _c4_emit_progress(
            progress, "basis_returned", iteration, length(selected),
            Singular.ngens(basis), length(pending);
            duration_nanoseconds = duration_nanoseconds,
            basis_engine = String(basis_engine),
            carrier_size = Singular.ngens(basis_carrier))
        _c4_emit_progress(
            progress, "dimension_start", iteration, length(selected),
            Singular.ngens(basis), length(pending))
        dimension_started = time_ns()
        dimension = Singular.dimension(basis)
        _c4_emit_progress(
            progress, "dimension_returned", iteration, length(selected),
            Singular.ngens(basis), length(pending);
            dimension = dimension,
            duration_nanoseconds = time_ns() - dimension_started)
        if dimension == -1 || isempty(pending)
            return (
                basis = basis,
                core_indices = sort!(original_indices[selected]),
                selected = length(selected),
                iterations = iteration)
        end
        batch_size = min(max_batch, 2 * batch_size)
    end
end

"""Select the exact degree-order standard-basis implementation.

All accepted implementations compute over the complete ideal.  This switch is
an operational algorithm choice only; certificate admission remains unchanged.
"""
function _c4_exact_standard_basis(
        R, generators, original_indices::Vector{Int};
        strategy::String = "std",
        probe_budget_seconds::Int = 300,
        progress = nothing)
    strategy in C4_EXACT_GB_STRATEGIES ||
        error("unsupported exact C4 Groebner strategy")
    strategy = _c4_basis_strategy(strategy)
    probe_budget_seconds >= 0 ||
        error("exact C4 proposer budget must be nonnegative")
    if strategy == "incremental_std_v1"
        return _c4_incremental_std(
            R, generators;
            original_indices = original_indices,
            initial_batch = C4_INCREMENTAL_GB_PRODUCTION_BATCH,
            max_batch = C4_INCREMENTAL_GB_PRODUCTION_BATCH,
            progress = progress)
    end
    if strategy == "incremental_coverage_std_v2"
        return _c4_incremental_std(
            R, generators;
            original_indices = original_indices,
            initial_batch = C4_INCREMENTAL_GB_PRODUCTION_BATCH,
            max_batch = C4_INCREMENTAL_GB_PRODUCTION_BATCH,
            candidate_ordering = :variable_coverage,
            progress = progress)
    end
    if strategy == "incremental_term_coverage_std_v3"
        return _c4_incremental_std(
            R, generators;
            original_indices = original_indices,
            initial_batch = C4_INCREMENTAL_GB_PRODUCTION_BATCH,
            max_batch = C4_INCREMENTAL_GB_PRODUCTION_BATCH,
            candidate_ordering = :term_count_coverage,
            progress = progress)
    end
    if strategy == "incremental_batch8_std_v4"
        return _c4_incremental_std(
            R, generators;
            original_indices = original_indices,
            initial_batch = C4_INCREMENTAL_GB_EXPERIMENTAL_BATCH8,
            max_batch = C4_INCREMENTAL_GB_EXPERIMENTAL_BATCH8,
            progress = progress)
    end
    if strategy == "incremental_batch8_mstd_v5"
        return _c4_incremental_std(
            R, generators;
            original_indices = original_indices,
            initial_batch = C4_INCREMENTAL_GB_EXPERIMENTAL_BATCH8,
            max_batch = C4_INCREMENTAL_GB_EXPERIMENTAL_BATCH8,
            basis_engine = :mstd,
            progress = progress)
    end
    if strategy == "incremental_batch4_mstd_v6"
        return _c4_incremental_std(
            R, generators;
            original_indices = original_indices,
            initial_batch = C4_INCREMENTAL_GB_EXPERIMENTAL_BATCH4,
            max_batch = C4_INCREMENTAL_GB_EXPERIMENTAL_BATCH4,
            basis_engine = :mstd,
            progress = progress)
    end
    if strategy == "subset_unit_then_std_v1" &&
       length(generators) >
           _c4_adaptive_initial_count(
               generators, C4_INCREMENTAL_GB_MAX_BATCH) &&
       probe_budget_seconds > 0
        order = sort!(
            collect(eachindex(generators));
            by = i -> (
                length(Singular.coefficients(generators[i])),
                original_indices[i]))
        selected_count = _c4_adaptive_initial_count(
            generators, C4_INCREMENTAL_GB_MAX_BATCH)
        selected = order[1:selected_count]
        _c4_emit_progress(
            progress, "subset_probe_start", 0, selected_count, 0,
            length(generators) - selected_count)
        started = time_ns()
        unit_hit = try
            Witness._unit_ideal_probe_isolated(
                R, generators[selected], "std",
                probe_budget_seconds)
        catch err
            if err isa Witness.ExactProbeBudgetExceeded
                _c4_emit_progress(
                    progress, "subset_probe_timeout", 0,
                    selected_count, 0,
                    length(generators) - selected_count;
                    duration_nanoseconds = time_ns() - started)
                false
            else
                rethrow()
            end
        end
        if unit_hit
            _c4_emit_progress(
                progress, "subset_probe_unit", 0, selected_count, 1,
                length(generators) - selected_count;
                dimension = -1,
                duration_nanoseconds = time_ns() - started)
            return (
                basis = Singular.std(
                    Singular.Ideal(R, [one(R)])),
                core_indices =
                    sort!(original_indices[selected]),
                selected = selected_count,
                iterations = 1)
        end
        _c4_emit_progress(
            progress, "subset_probe_fallback", 0, selected_count, 0,
            length(generators) - selected_count;
            duration_nanoseconds = time_ns() - started)
    end
    _c4_emit_progress(
        progress, "ideal_start", 1, length(generators), 0, 0;
        added = length(generators), input_count = length(generators))
    ideal_started = time_ns()
    ideal = Singular.Ideal(R, generators)
    _c4_emit_progress(
        progress, "ideal_returned", 1, length(generators), 0, 0;
        added = length(generators), input_count = length(generators),
        duration_nanoseconds = time_ns() - ideal_started)
    _c4_emit_progress(
        progress, "basis_start", 1, length(generators), 0, 0;
        added = length(generators), input_count = length(generators))
    started = time_ns()
    basis = strategy == "std" ?
        _c4_observed_std(ideal, progress) :
        strategy == "slimgb" ?
        _c4_observed_slimgb(ideal, progress) :
        _c4_observed_std(ideal, progress)
    _c4_emit_progress(
        progress, "basis_returned", 1, length(generators),
        Singular.ngens(basis), 0;
        duration_nanoseconds = time_ns() - started)
    (
        basis = basis,
        core_indices = nothing,
        selected = length(generators),
        iterations = 1)
end

"""Support-indexed sparse recognizer for the exact direct C4 identity patterns.

This is a routing hint, not proof evidence.  A hit is reconstructed and checked
again over Singular before it becomes a candidate, and the durable cofactor
identity is still independently replayed.  A miss merely proceeds to the exact
full-determinant route.
"""
function _c4_sparse_direct_possible(
        red, kept::Vector{Int}, units::Set{Int}, smax::Int)
    smax >= 0 || error("C4 direct exponent bound must be nonnegative")
    localized = intersect(Set(kept), units)
    valid_monomial(m) = all(exponent >= 0 for (_, exponent) in m)
    unit_monomial(m) =
        valid_monomial(m) && all(v in localized for (v, _) in m)

    # b is the squarefree product of localized coordinates.  A one-term
    # generator supported on those coordinates divides b^s exactly.
    for p in red
        length(p) == 1 || continue
        monomial = first(keys(p))
        unit_monomial(monomial) || continue
        minimum_s = isempty(monomial) ? 0 :
                    maximum(exponent for (_, exponent) in monomial)
        minimum_s <= smax && return true
    end
    isempty(localized) && return false

    # Index monomial pivots g = u*x, with u supported on localized units.
    pivots = Dict{Int,Vector{Presolve.SM}}()
    for p in red
        length(p) == 1 || continue
        monomial = first(keys(p))
        valid_monomial(monomial) || continue
        outside = [
            (v, exponent) for (v, exponent) in monomial
            if exponent > 0 && !(v in localized)]
        length(outside) == 1 || continue
        variable, exponent = only(outside)
        exponent == 1 || continue
        push!(get!(pivots, variable, Presolve.SM[]), monomial)
    end
    isempty(pivots) && return false

    for p in red
        length(p) >= 2 || continue
        terms = collect(p)
        unit_terms = [
            i for i in eachindex(terms)
            if unit_monomial(terms[i][1])]
        length(unit_terms) == 1 || continue
        unit_term = terms[only(unit_terms)][1]
        residuals = [
            terms[i][1] for i in eachindex(terms)
            if i != only(unit_terms)]
        common = Set(
            v for (v, exponent) in first(residuals)
            if exponent > 0 && !(v in localized))
        for monomial in Iterators.drop(residuals, 1)
            intersect!(
                common,
                Set(
                    v for (v, exponent) in monomial
                    if exponent > 0 && !(v in localized)))
        end
        unit_exponent =
            Dict(v => exponent for (v, exponent) in unit_term)
        for variable in common
            haskey(pivots, variable) || continue
            for pivot in pivots[variable]
                pivot_exponent =
                    Dict(v => exponent for (v, exponent) in pivot)
                minimum_s = maximum(
                    [0; collect(values(unit_exponent))])
                divisible = true
                for monomial in residuals
                    exponent = Dict(
                        v => power for (v, power) in monomial)
                    for (v, power) in pivot_exponent
                        if v in localized
                            minimum_s = max(
                                minimum_s,
                                get(unit_exponent, v, 0) +
                                power - get(exponent, v, 0))
                        elseif get(exponent, v, 0) < power
                            divisible = false
                            break
                        end
                    end
                    divisible || break
                end
                divisible && minimum_s <= smax && return true
            end
        end
    end
    false
end

"""Try only support-recognized exact C4 identities before toric analysis.

The Singular presentation is built only after the sparse recognizer finds a
possible hit, then retained because the ordinary cofactor emitter consumes it.
A sparse miss reaches the full-determinant route without a CAS allocation.
"""
function _c4_direct_reduced_candidate(
        red, kept::Vector{Int}, units::Set{Int}, config)
    _c4_sparse_direct_possible(
        red, kept, units, config.smax) || return nothing
    system = _c4_reduced_singular_system(red, kept, units)
    hit = Witness.bounded_membership_candidate(
        system.ring, system.generators;
        bub = system.lambda,
        smax = config.smax,
        degree_bounds = config.db,
        generator_core_strategy = config.strategy,
        generator_core_threshold = config.generator_core_threshold,
        search_strategy = config.search,
        window_size = config.window,
        window_min_generators = config.window_min,
        gb_engine = config.bounded_gb,
        direct_only = true,
        progress = (event, db, k, s, seconds) -> begin
            println(
                "presolve: C4 direct ", event, " db=", db,
                " generators=", k, " s=", s)
            flush(stdout)
        end)
    if hit === nothing
        println(
            "presolve: sparse direct hint did not reproduce; exact fallback")
        flush(stdout)
        return nothing
    end
    merge(system, (hit = hit,))
end

function _localized_positive_context(
        red, trace, kept, trace_units, fixed, finished, nvv;
        gauge_complement = Int[],
        strata_candidates = Dict{Int,Dict{Symbol,Any}}(),
        gauge_basis_source::String = "default",
        generator_normalization::String = "none@v1")
    generator_normalization in C4_LOCALIZED_GENERATOR_NORMALIZATIONS ||
        error("unsupported localized-generator normalization")
    Dict{Symbol,Any}(
        :kind => :localized_positive, :red => red, :trace => trace,
        :kept => kept, :trace_units => trace_units, :fixed => fixed,
        :finished => finished, :original_nvars => nvv,
        :gauge_complement => collect(Int, gauge_complement),
        :strata_candidates => strata_candidates,
        :gauge_basis_source => gauge_basis_source,
        :generator_normalization => generator_normalization)
end

"evaluate an ascending-coefficient (Int/Rational/String) vector as a polynomial at a QQBar point"
function _eval_coeffs_at(coeffs, tau)
    acc = QQBAR(0); pw = QQBAR(1)
    for c in coeffs
        acc += QQBAR(Nemo.QQ(c isa String ? parse(Rational{BigInt}, c) : Rational{BigInt}(c)))* pw
        pw *= tau
    end
    acc
end

"""Exact distinct-assignment filter with expected linear lookup.

Hashing is only an index: every occupied bucket is checked with exact QQBar tuple equality, so a
hash collision cannot merge distinct algebraic points.  Missing coordinates are canonically zero,
matching every downstream table conversion."""
function _dedup_assignments(solutions, nvars::Int)
    buckets = Dict{UInt,Vector{Any}}()
    out = Dict{Int,Nemo.QQBarFieldElem}[]
    for solution in solutions
        signature = Tuple(get(solution, i, QQBAR(0)) for i in 1:nvars)
        bucket = get!(buckets, hash(signature), Any[])
        any(prior -> prior == signature, bucket) && continue
        push!(bucket, signature)
        push!(out, solution)
    end
    out
end

"""Exact solutions from msolve's rational parametrization: roots of w(t) in QQBar, then
x_i = -v_i(tau)/(den_i * w'(tau)).  Returns Vector{Dict{Int,QQBarFieldElem}} or `nothing`
(any surprise, a posdim report, an emptiness CLAIM -- an untrusted engine's "no solutions"
is NEVER promoted to the EMPTY theorem)."""
function _msolve_solutions(varnames::Vector{String}, polys::Vector{String})
    r = MSolveEngine.solve_zero_dim(varnames, polys)
    r.kind == :param || return nothing
    n = length(varnames)
    # msolve echoes the variables in ITS OWN order -- build the permutation back to the
    # input positions.  Two legal shapes: (a) same SET as declared; (b) declared set
    # plus ONE extra variable msolve appended for a GENERIC linear form parameter (the
    # not-in-shape-position case, seen on the Ising reduced system: linform all-ones,
    # every declared variable gets its own param entry).  Anything else bails.
    perm = Union{Nothing,Int}[findfirst(==(v), varnames) for v in r.vars]
    extras = findall(isnothing, perm)
    j = 0                       # echoed index of the parameter variable (0 = none)
    assign_tau = false          # does tau itself assign to a declared variable?
    if isempty(extras) && length(perm) == n
        if length(r.params) == n - 1
            # parameter is one of the declared variables: linform must be a unit vector
            nz = [i for (i, c) in enumerate(r.linform) if c != 0]
            (length(nz) == 1 && r.linform[nz[1]] == 1) || return nothing
            j = nz[1]; assign_tau = true
        elseif length(r.params) != n
            return nothing
        end
    elseif length(extras) == 1 && length(r.vars) == n + 1 && length(r.params) == n
        j = extras[1]           # the appended generic-linform variable IS tau
    else
        return nothing
    end
    Ry, y = Nemo.polynomial_ring(QQBAR, "y")
    wpoly = sum(_eval_coeffs_at([c], QQBAR(0)) * y^(k - 1) for (k, c) in enumerate(r.w))
    sols = Dict{Int,Nemo.QQBarFieldElem}[]
    for tau in Nemo.roots(wpoly)
        wp_tau = _eval_coeffs_at(r.wp, tau)
        iszero(wp_tau) && return nothing                   # non-squarefree surprise: bail
        vals = Dict{Int,Nemo.QQBarFieldElem}()
        pos = 0
        for i in 1:length(r.vars)                          # i indexes the ECHOED order
            if i == j
                assign_tau && (vals[perm[i]] = tau)
                continue
            end
            pos += 1
            coeffs, den = r.params[pos]
            vals[perm[i]] = -_eval_coeffs_at(coeffs, tau) /
                            (QQBAR(Nemo.QQ(Rational{BigInt}(den))) * wp_tau)
        end
        push!(sols, vals)
    end
    _dedup_assignments(sols, n)
end

# ---- shape-position extraction: Singular lex GB -> Nemo QQ univariate -> QQBar roots -> back-subst ----

_qq(c) = Nemo.QQ(Rational{BigInt}(Singular.QQ(c)))         # Singular n_Q -> Nemo QQ

"variables (1-based indices) actually present in a Singular polynomial `p`."
function _vars_in(p)
    s = Set{Int}()
    for ev in Singular.exponent_vectors(p), (i, e) in enumerate(ev)
        e > 0 && push!(s, i)
    end
    s
end

"degree of `p` in variable index `vi` (computed from exponent vectors, API-independent)."
_deg(p, vi) = maximum((ev[vi] for ev in Singular.exponent_vectors(p)); init = 0)

"""Enumerate a 0-dim ideal's solutions from its lex GB `G` by a general TRIANGULAR (regular-chain)
solve.  Each variable x_i has exactly one generator leading it (lex leading variable = the smallest
present index), and its other variables are all > i (triangular).  Process i = n..1: substitute the
already-solved higher variables into x_i's generator to get a univariate over QQBar (algebraically
closed) and BRANCH on its roots -- so a degree>1 generator at ANY level (e.g. Ising's √2 at a middle
variable, not just x_n) multiplies the solution set.  `nothing` if `G` is not in triangular form."""
function solutions_from_gb(G, nvars; conv = c -> QQBAR(_qq(c)))
    bylead = Dict{Int,Vector{Any}}()                       # var-index i -> ALL generators leading x_i
    for i in 1:Singular.ngens(G)
        p = G[i]; vs = _vars_in(p)
        isempty(vs) && continue
        li = minimum(vs)
        all(j > li for j in vs if j != li) || return nothing   # a generator spans two non-lead vars
        push!(get!(bylead, li, Any[]), p)
    end
    for i in 1:nvars
        haskey(bylead, i) || return nothing                # some variable is undetermined
    end
    Ry, y = Nemo.polynomial_ring(QQBAR, "y")
    # specialize p at `sub` (all vars > i known) to a univariate in x_i over QQBar; `conv` maps a
    # Singular coefficient to QQBar (QQ by default; a number-field embedding for the hexagon solve)
    function _specialize(p, i, sub)
        coeffs = Dict{Int,Nemo.QQBarFieldElem}()
        for (ev, c) in zip(Singular.exponent_vectors(p), Singular.coefficients(p))
            monval = QQBAR(1)
            for (j, e) in enumerate(ev)
                (j == i || e == 0) && continue
                monval *= sub[j]^e                         # j > i: already solved
            end
            coeffs[ev[i]] = get(coeffs, ev[i], QQBAR(0)) + conv(c) * monval
        end
        sum((get(coeffs, k, QQBAR(0)) * y^k for k in 0:maximum(keys(coeffs))); init = zero(Ry))
    end
    sols = [Dict{Int,Nemo.QQBarFieldElem}()]
    for i in nvars:-1:1
        gens_i = sort(bylead[i]; by = p -> _deg(p, i))     # branch on the LOWEST-degree generator;
        next = Dict{Int,Nemo.QQBarFieldElem}[]             # the rest act as FILTERS (all must vanish)
        for sub in sols
            poly = _specialize(gens_i[1], i, sub)
            iszero(poly) && return nothing                 # degenerate specialization: not triangular here
            for rho in Nemo.roots(poly)
                ok = true
                for q in gens_i[2:end]
                    qq = _specialize(q, i, sub)
                    if !iszero(Nemo.evaluate(qq, rho))
                        ok = false; break
                    end
                end
                if ok
                    s2 = copy(sub); s2[i] = rho; push!(next, s2)
                end
            end
        end
        sols = next
    end
    _dedup_assignments(sols, nvars)
end

"""FALLBACK extraction for a 0-dim lex GB that is NOT triangular (some variable led by no generator
alone, or the branch generator specializing to zero -- e.g. FR_4_1_0_5 / FR_5_1_0_1): decompose the
variety into TRIANGULAR components with Singular's triang.lib (Lazard's `triangL` on the REDUCED lex
GB is the standard entry; `triangLfak` / `triangM` are backups), run the regular-chain extractor on
each component, and UNION the solutions with exact QQBar dedup (components may share points).
All-or-nothing: if ANY component resists extraction the whole call returns `nothing` -- a partial
union would silently break the enumeration-completeness accounting -- so UNRESOLVED stays honest.
Runs only on the fallback path; the fast path never pays for the decomposition."""
function solutions_via_triang(
        G, nvars; conv = c -> QQBAR(_qq(c)), progress = nothing)
    input_count = Singular.ngens(G)
    _c4_emit_progress(
        progress, "triangular_reduced_basis_start", 1,
        input_count, 0, 0;
        input_count = input_count,
        basis_engine = "std_complete_reduction")
    reduced_started = time_ns()
    Gr = try
        progress === nothing ?
        Singular.std(G; complete_reduction = true) :
        Singular.with_prot(
            () -> Singular.std(G; complete_reduction = true), true)
        # triang.lib REQUIRES a reduced lex GB
    catch
        return nothing
    end
    _c4_emit_progress(
        progress, "triangular_reduced_basis_returned", 1,
        input_count, Singular.ngens(Gr), 0;
        input_count = input_count,
        basis_engine = "std_complete_reduction",
        duration_nanoseconds = time_ns() - reduced_started)
    comps = nothing
    decompositions = (
        ("triangL", Singular.LibTriang.triangL),
        ("triangLfak", Singular.LibTriang.triangLfak),
        ("triangM", Singular.LibTriang.triangM))
    for (ordinal, (method, decomp)) in enumerate(decompositions)
        _c4_emit_progress(
            progress, "triangular_decomposition_start", ordinal,
            Singular.ngens(Gr), 0, length(decompositions) - ordinal;
            input_count = Singular.ngens(Gr),
            decomposition_method = method,
            decomposition_method_count = length(decompositions))
        decomposition_started = time_ns()
        comps = try
            _c4_observed_triangular_decomposition(
                decomp, Gr, progress)
        catch
            nothing
        end
        returned_count = comps isa Vector ? length(comps) : 0
        _c4_emit_progress(
            progress,
            comps isa Vector && !isempty(comps) ?
                "triangular_decomposition_returned" :
                "triangular_decomposition_unresolved",
            ordinal, Singular.ngens(Gr), returned_count,
            length(decompositions) - ordinal;
            input_count = Singular.ngens(Gr),
            candidate_count = returned_count,
            decomposition_method = method,
            decomposition_method_count = length(decompositions),
            duration_nanoseconds = time_ns() - decomposition_started)
        comps isa Vector && !isempty(comps) && break
        comps = nothing
    end
    comps === nothing && return nothing
    sols = Dict{Int,Nemo.QQBarFieldElem}[]
    for (ordinal, T) in enumerate(comps)
        T isa Singular.sideal || return nothing
        component_count = length(comps)
        _c4_emit_progress(
            progress, "triangular_component_start", ordinal,
            Singular.ngens(T), length(sols), component_count - ordinal;
            input_count = Singular.ngens(T),
            component_count = component_count)
        # a unit-ideal component (nonzero constant generator) has an EMPTY variety: contributes nothing
        if any(
                i -> !iszero(T[i]) && isempty(_vars_in(T[i])),
                1:Singular.ngens(T))
            _c4_emit_progress(
                progress, "triangular_component_returned", ordinal,
                Singular.ngens(T), length(sols), component_count - ordinal;
                input_count = Singular.ngens(T),
                candidate_count = 0,
                component_count = component_count,
                unit_ideal_component = true)
            continue
        end
        s = solutions_from_gb(T, nvars; conv = conv)
        s === nothing && return nothing                    # non-extractable component: stay honest
        append!(sols, s)
        _c4_emit_progress(
            progress, "triangular_component_returned", ordinal,
            Singular.ngens(T), length(sols), component_count - ordinal;
            input_count = Singular.ngens(T),
            candidate_count = length(s),
            component_count = component_count,
            unit_ideal_component = false)
    end
    _dedup_assignments(sols, nvars)
end

# ---- top level ----

"""Propose pentagon completions with a TYPED outcome.

`PentagonSolved` contains tables that still require exact checking.  An engine-side empty ideal is
only `PentagonEmptyCandidate`; it cannot become `PentagonProvedEmpty` until
`certify_no_categorification` emits and independently replays a GLOBAL certificate.  Operational
failures are `PentagonUnresolved`, never encoded as an empty solution vector."""
function solve_pentagon(labels, unit, Nc)
    # Rung-0 gate, fail-closed at the trust boundary: the solver refuses any N the checker has not
    # certified as a based ring (the search enumerator is an untrusted proposer like everything else;
    # verify the PRESENT layers before solving the missing ones).  The 0/1 reconstruction is exact in
    # the solver's multiplicity-free domain (drivers reject N>1 upstream as UNSUPPORTED).
    Nd01 = Dict{Tuple{String,String,String},Int}()
    for a in labels, b in labels, c in labels
        Nc(a, b, c) && (Nd01[(a, b, c)] = 1)
    end
    br = Verify.verify_based_ring(labels, unit, Nd01)
    br[1] == :PROVED || return PentagonInvalidRing(br[1], br[2])
    keys = pentagon_keys(labels, unit, Nc)
    isempty(keys) && return PentagonSolved(FTable[FTable()],
        Dict{String,Any}("engine" => "none", "method" => "trivial ring"))
    units_for_gauge = m1_unit_keys(keys)
    default_fixed = gauge_fixed_keys(keys, labels, unit, Nc)
    gauge_policy_default =
        get(ENV, "AUTOTQFT_C4_CERTIFICATE_FIRST", "0") == "1" ?
        "cost_aware" : "default"
    gauge_policy = get(
        ENV, "AUTOTQFT_C4_GAUGE_BASIS", gauge_policy_default)
    gauge_policy in ("default", "cost_aware") ||
        return _unresolved("invalid C4 gauge-basis policy";
            evidence = Dict("stage" => "C4.config"))
    explicit_raw = strip(get(ENV, "AUTOTQFT_C4_GAUGE_COMPLEMENT", ""))
    gauge_selection = Dict{Symbol,Any}(
        :complete => false, :complement => Int[],
        :hints => Dict{Int,Dict{Symbol,Any}}(), :source => "default")
    fixed = default_fixed
    if !isempty(explicit_raw)
        declared_complement = try
            parse.(Int, split(explicit_raw, ","))
        catch
            return _unresolved("invalid explicit C4 gauge complement";
                evidence = Dict("stage" => "C4.config"))
        end
        fixed = try
            c4_gauge_basis(
                keys, labels, unit, Nc, declared_complement)
        catch
            return _unresolved("explicit C4 gauge complement failed exact rank validation";
                evidence = Dict("stage" => "C4.config"))
        end
        complement = sort!(declared_complement)
        gauge_selection = Dict{Symbol,Any}(
            :complete => true, :complement => complement,
            :hints => Dict{Int,Dict{Symbol,Any}}(), :source => "explicit")
    elseif gauge_policy == "cost_aware"
        selector_failure = nothing
        selection = try
            selector_db = _env_positive_ints(
                "AUTOTQFT_C4_STRATA_DEGREE_BOUNDS", (2, 3, 4, 6, 8))
            selector_smax = parse(
                Int, get(ENV, "AUTOTQFT_C4_WITNESS_SMAX", "16"))
            selector_smax > 0 || error("C4 selector smax must be positive")
            selector_engine = get(ENV, "AUTOTQFT_C4_BOUNDED_GB", "std")
            selector_engine in ("std", "slimgb") ||
                error("unsupported C4 selector engine")
            println("C4 gauge selector: exact candidate scan start")
            flush(stdout)
            function selector_progress(stage, event; extra...)
                event == "done" || return
                position = Int(get(extra, :position, 0))
                total = Int(get(extra, :total, 0))
                if position == 1 || position == total || position % 25 == 0
                    println("C4 gauge selector: ",
                            get(extra, :phase, "candidate"), " ",
                            position, "/", total, " hit=",
                            get(extra, :hit, false))
                    flush(stdout)
                end
            end
            c4_cost_aware_gauge_complement(
                labels, unit, Nc; degree_bounds = selector_db,
                smax = selector_smax, gb_engine = selector_engine,
                progress = selector_progress,
                bounded_fallback =
                    get(ENV, "AUTOTQFT_PRESOLVE_STATS_ONLY", "") != "1")
        catch err
            selector_failure = String(nameof(typeof(err)))
            nothing
        end
        selection === nothing &&
            return _unresolved("C4 cost-aware gauge selector failed";
                evidence = Dict(
                    "stage" => "C4.gauge_selector",
                    "error_class" => selector_failure))
        chart = _c4_exact_chart_from_selection(
            keys, labels, unit, Nc, default_fixed, units_for_gauge,
            selection)
        fixed = chart.fixed
        gauge_selection = chart.selection
        if gauge_selection[:source] == "cost_aware"
            println("C4 gauge selector: selected complement=",
                    gauge_selection[:complement], " hits=",
                    gauge_selection[:candidate_hits], "/",
                    gauge_selection[:candidate_rows], " direct=",
                    gauge_selection[:direct_candidate_hits],
                    " bounded_attempts=",
                    gauge_selection[:bounded_candidates_attempted])
        else
            println(
                "C4 gauge selector: structural hints incomplete; exact default ",
                "complement=", gauge_selection[:complement])
        end
        flush(stdout)
    end
    gauge_complement =
        sort!([i for i in fixed if !(i in units_for_gauge)])
    strata_candidates = get(
        gauge_selection, :hints, Dict{Int,Dict{Symbol,Any}}())
    gauge_basis_source = String(get(gauge_selection, :source, "default"))
    R, vars, U, gens = pentagon_system(labels, unit, Nc, keys, fixed)
    plain_positive_context() = Dict{Symbol,Any}(
        :kind => :plain_positive, :fixed => fixed,
        :gauge_complement => gauge_complement,
        :strata_candidates => strata_candidates,
        :gauge_basis_source => gauge_basis_source)
    # stdfglm = degrevlex std + FGLM conversion to the ring's lex ordering -- orders of magnitude
    # faster than a direct lex std on the larger pentagon systems (e.g. FR_3_1_0_3's 64 variables:
    # lex-direct grinds >15 min, stdfglm is seconds -- same escalation the Python Singular path used).
    # Fall back to direct std if it errors (stdfglm requires 0-dim).
    function _gb(I; progress = nothing)
        try
            Gf = _c4_observed_stdfglm(I, progress)
            Gf.isGB = true   # library procs return plain ideals; the result IS a lex GB -- mark it
            Gf
        catch
            _c4_observed_std(I, progress)
        end
    end
    exact_gb_progress = _c4_exact_gb_progress_sink("pentagon")
    # msolve engine lane (opt-in via AUTOTQFT_PENTAGON_ENGINE=msolve): the UNTRUSTED
    # proposer path -- solutions reconstructed exactly and individually checker-verified
    # downstream like every proposal; STRICT (no silent Singular fallback, so benches
    # measure the engine, not a blend); its emptiness/failure claims -> UNRESOLVED.
    if get(ENV, "AUTOTQFT_PENTAGON_ENGINE", "singular") == "msolve"
        nvv = length(keys)
        if get(ENV, "AUTOTQFT_PENTAGON_PRESOLVE", "") == "1"
            # W1 structural-elimination knife (Presolve.jl): exact bijective variable
            # elimination BEFORE the engine; solutions extend by reverse trace.
            red, trace, inc, fin = _presolve_reduce(gens, nvv; units = _unit_keys(keys))
            # survey mode: the wall-tail floor sweep needs ONLY the stats line --
            # rendering a rank-6 reduced system writes ~270 MB and costs a minute,
            # pure waste times 75 rings.
            get(ENV, "AUTOTQFT_PRESOLVE_STATS_ONLY", "") == "1" &&
                return _unresolved("presolve statistics-only mode";
                    evidence = Dict("engine" => "msolve", "presolve" => true,
                                    "finished" => fin, "n_eliminated" => length(trace)))
            # an untrusted-free but engine-unconfirmed emptiness: never the EMPTY theorem
            inc && return _unresolved("presolve contradiction flag has no replayed certificate";
                evidence = Dict("engine" => "presolve", "presolve" => true,
                                "finished" => fin, "n_eliminated" => length(trace)))
            kept = sort(collect(setdiff(Set(1:nvv), Set(t[1] for t in trace))))
            raw0 = nothing
            if isempty(kept)
                raw0 = isempty(red) ? [Dict{Int,Nemo.QQBarFieldElem}()] : nothing
            else
                name = Dict(i => "y$j" for (j, i) in enumerate(kept))
                println("presolve: rendering + handing off to msolve (vars=",
                        length(kept), ", gens=", length(red), ")"); flush(stdout)
                # probe decoupling: AUTOTQFT_MSOLVE_DRYRUN=<path> writes the exact
                # msolve input file (same format as MSolveEngine.solve_zero_dim) and
                # stops -- lets the engine stage run separately under an external
                # memory watchdog after probe #5's whole process group died silently.
                rendered = Vector{String}(undef, length(red))
                for (k, p) in enumerate(red)
                    rendered[k] = Presolve.sp_to_string(p, name)
                    k % 20000 == 0 && (println("presolve: rendered ", k, "/",
                                               length(red)); flush(stdout))
                end
                dry = get(ENV, "AUTOTQFT_MSOLVE_DRYRUN", "")
                if dry != ""
                    open(dry, "w") do fh
                        write(fh, join(["y$j" for j in 1:length(kept)], ","), "\n0\n",
                              join(rendered, ",\n"), "\n")
                    end
                    println("presolve: DRYRUN msolve input written (vars=",
                            length(kept), ", gens=", length(red), ")"); flush(stdout)
                    return _unresolved("msolve dry-run mode";
                        evidence = Dict("engine" => "msolve", "presolve" => true,
                                        "finished" => fin, "n_eliminated" => length(trace)))
                end
                r2 = _msolve_solutions(["y$j" for j in 1:length(kept)], rendered)
                r2 === nothing && return _unresolved(
                    "msolve did not provide a checkable zero-dimensional parametrization";
                    evidence = Dict("engine" => "msolve", "presolve" => true,
                                    "finished" => fin, "n_eliminated" => length(trace)))
                isempty(r2) && return _unresolved(
                    "msolve reported no solutions without an independently replayable certificate";
                    evidence = Dict("engine" => "msolve", "presolve" => true,
                                    "empty_candidate" => true))
                raw0 = [Dict(kept[j] => sol[j] for j in 1:length(kept)) for sol in r2]
            end
            raw0 === nothing && return _unresolved("reduced system could not be extracted";
                evidence = Dict("engine" => "msolve", "presolve" => true))
            tables = _filter_m1_unit_tables(
                _extend_by_trace(raw0, trace, keys, nvv), keys)
            isempty(tables) && return _unresolved(
                "all denominator-cleared candidates lie outside the all-M1-unit open set; " *
                "localized emptiness unproved";
                evidence = Dict("engine" => "msolve", "presolve" => true,
                                "empty_candidate" => true))
            return PentagonSolved(tables,
                Dict{String,Any}("engine" => "msolve", "presolve" => true,
                                 "finished" => fin, "n_eliminated" => length(trace)),
                _localized_positive_context(
                    red, trace, kept, _unit_keys(keys), fixed, fin, nvv;
                    gauge_complement = gauge_complement,
                    strata_candidates = strata_candidates,
                    gauge_basis_source = gauge_basis_source))
        end
        raw = _msolve_solutions(["x$i" for i in 1:nvv], string.(gens))
        raw === nothing && return _unresolved(
            "msolve did not provide a checkable zero-dimensional parametrization";
            evidence = Dict("engine" => "msolve", "presolve" => false))
        isempty(raw) && return _unresolved(
            "msolve reported no solutions without an independently replayable certificate";
            evidence = Dict("engine" => "msolve", "presolve" => false,
                            "empty_candidate" => true))
        tables = FTable[Dict(keys[i] => get(sol, i, QQBAR(0)) for i in 1:nvv) for sol in raw]
        return PentagonSolved(tables,
            Dict{String,Any}("engine" => "msolve", "presolve" => false),
            plain_positive_context())
    end
    # Singular reduced lane (AUTOTQFT_PENTAGON_PRESOLVE=1 on the default engine):
    # presolve -> rebuild the reduced ideal in a fresh lex ring -> stdfglm -> extract
    # -> extend by trace.  Reads whether the knife moves Singular's TIME wall (the
    # engine is memory-light where msolve's F4 is memory-bound).  No saturation retry
    # on this lane: a non-0-dim reduced ideal returns nothing (operational, never a
    # verdict).  An engine `dimension == -1` is only an EmptyCandidate: C4 requires
    # knife-trace replay, a localized membership witness, and global slice coverage.
    if get(ENV, "AUTOTQFT_PENTAGON_PRESOLVE", "") == "1"
        nvv = length(keys)
        units = _unit_keys(keys)
        toric_config = try
            enabled_raw = get(
                ENV, "AUTOTQFT_C4_TORIC_FULL_DETERMINANT", "0")
            enabled_raw in ("0", "1") ||
                error("AUTOTQFT_C4_TORIC_FULL_DETERMINANT must be 0 or 1")
            max_branches = parse(
                Int,
                get(ENV, "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES",
                    string(TORIC_MAX_BRANCH_VARIABLES)))
            1 <= max_branches <= TORIC_MAX_BRANCH_VARIABLES ||
                error(
                    "C4 toric proposer branch control is outside the " *
                    "current implementation range; exact fallback remains available")
            (enabled = enabled_raw == "1",
             max_branch_variables = max_branches)
        catch
            nothing
        end
        toric_config === nothing &&
            return _unresolved("invalid C4 toric configuration";
                evidence = Dict("stage" => "C4.config"))
        exact_gb_strategy = get(ENV, "AUTOTQFT_C4_EXACT_GB", "std")
        exact_gb_strategy in C4_EXACT_GB_STRATEGIES ||
            return _unresolved("invalid exact C4 Groebner strategy";
                evidence = Dict("stage" => "C4.config"))
        exact_gb_probe_budget = tryparse(
            Int,
            get(ENV, "AUTOTQFT_C4_EXACT_PROBE_BUDGET", "300"))
        (exact_gb_probe_budget === nothing ||
         exact_gb_probe_budget < 0) &&
            return _unresolved("invalid exact C4 proposer budget";
                evidence = Dict("stage" => "C4.config"))
        exact_prefix_raw = strip(get(
            ENV, "AUTOTQFT_C4_EXACT_PREFIX_PROBE", ""))
        stats_only =
            get(ENV, "AUTOTQFT_PRESOLVE_STATS_ONLY", "") == "1"
        !isempty(exact_prefix_raw) && !stats_only &&
            return _unresolved(
                "exact C4 prefix probe requires statistics-only mode";
                evidence = Dict("stage" => "C4.config"))
        exact_prefix_sizes = try
            _env_positive_ints("AUTOTQFT_C4_EXACT_PREFIX_PROBE", ())
        catch
            nothing
        end
        exact_prefix_sizes === nothing &&
            return _unresolved("invalid exact C4 prefix probe ladder";
                evidence = Dict("stage" => "C4.config"))
        !isempty(exact_prefix_sizes) && exact_gb_probe_budget == 0 &&
            return _unresolved("invalid exact C4 prefix probe budget";
                evidence = Dict("stage" => "C4.config"))
        toric_exact_probe_budget = tryparse(
            Int,
            get(
                ENV,
                "AUTOTQFT_C4_TORIC_EXACT_PROBE_BUDGET",
                "0"))
        (toric_exact_probe_budget === nothing ||
         toric_exact_probe_budget < 0) &&
            return _unresolved("invalid toric exact proposer budget";
                evidence = Dict("stage" => "C4.config"))
        red, trace, inc, fin = _presolve_reduce(
            gens, nvv; units = units,
            localized_monomial_zeros = !toric_config.enabled)
        kept = sort(collect(setdiff(Set(1:nvv), Set(t[1] for t in trace))))
        if get(ENV, "AUTOTQFT_PRESOLVE_COMPONENTS", "0") == "1"
            components = _generator_components(red)
            variable_count = length(unique(
                v for generator in red
                for (monomial, _) in generator
                for (v, _) in monomial))
            component_shapes = sort!(
                [
                    (
                        generators = length(component),
                        variables = length(unique(
                            v for gi in component
                            for (monomial, _) in red[gi]
                            for (v, _) in monomial)),
                    )
                    for component in components
                ];
                by = shape -> (shape.generators, shape.variables),
                rev = true)
            scalar_classes = length(Set(
                _toric_generator_signature(generator)
                for generator in red))
            prefix_shapes = _c4_sparse_prefix_shapes(
                red, (16, 64, 16 * variable_count))
            coverage_prefix_shapes = _c4_sparse_prefix_shapes(
                red, (16, 64); ordering = :variable_coverage)
            term_coverage_prefix_shapes = _c4_sparse_prefix_shapes(
                red, (16, 64); ordering = :term_count_coverage)
            variable_order_shapes = [
                _c4_variable_order_shape(
                    red; strategy = strategy,
                    requested_sizes = (16, 32, 64, variable_count))
                for strategy in (:natural, :minimum_degree, :minimum_fill)]
            remap = Dict(old => new for (new, old) in enumerate(kept))
            compact_units = Set(
                remap[old]
                for old in intersect(Set(kept), m1_unit_keys(keys)))
            normalized_base = _toric_compact_localized_generators(
                _compact_reduced_generators(red, kept), compact_units)
            normalized_base_shape = (
                generators = length(normalized_base),
                variables = length(kept),
                terms = sum(length(p) for p in normalized_base; init = 0),
                maximum_monomial_degree = isempty(normalized_base) ? 0 :
                    maximum(
                        sum(exponent for (_, exponent) in monomial; init = 0)
                        for polynomial in normalized_base
                        for (monomial, _) in polynomial))
            normalized_variable_order_shapes = [
                _c4_variable_order_shape(
                    normalized_base; strategy = strategy,
                    requested_sizes = (16, 32, 64, length(kept)))
                for strategy in (:natural, :minimum_degree, :minimum_fill)]
            println("presolve: incidence components=", length(components),
                    " top_shapes=",
                    component_shapes[1:min(end, 8)],
                    " scalar_classes=", scalar_classes,
                    " scalar_duplicates=", length(red) - scalar_classes,
                    " term_ordered_prefix_shapes=", prefix_shapes,
                    " coverage_prefix_shapes=", coverage_prefix_shapes,
                    " term_coverage_prefix_shapes=",
                    term_coverage_prefix_shapes,
                    " variable_order_shapes=", variable_order_shapes,
                    " normalized_base_shape=", normalized_base_shape,
                    " normalized_variable_order_shapes=",
                    normalized_variable_order_shapes)
            flush(stdout)
        end
        if stats_only
            stats_evidence = Dict{String,Any}(
                "engine" => "singular", "presolve" => true,
                "finished" => fin, "n_eliminated" => length(trace))
            probe_failure = nothing
            if !isempty(exact_prefix_sizes)
                try
                    prefix_engine = exact_gb_strategy in ("std", "slimgb") ?
                        exact_gb_strategy : "std"
                    reduced_system =
                        _c4_reduced_singular_system(
                            red, kept, units; ordering = :degrevlex)
                    length(reduced_system.solver_generators) >=
                        last(exact_prefix_sizes) ||
                        error("exact C4 prefix ladder exceeds its input")
                    prefix_rows =
                        _c4_exact_prefix_probe(
                            reduced_system.ring,
                            reduced_system.solver_generators,
                            reduced_system.solver_indices,
                            exact_prefix_sizes;
                            stage_budget_seconds = exact_gb_probe_budget,
                            engine = prefix_engine,
                            known_unit_variables = collect(Int,
                                _c4_generator_support(
                                    reduced_system.lambda)))
                    mathematical_units = m1_unit_keys(keys)
                    localized_system = _localized_presolve_system(
                        red, trace, kept, nvv, mathematical_units;
                        ordering = :degrevlex,
                        generator_normalization = "none@v1")
                    compact_source_indices = [
                        index for index in eachindex(red)
                        if !isempty(red[index])]
                    localized_rows =
                        _c4_exact_localized_prefix_probe(
                            localized_system, compact_source_indices,
                            [Vector{Int}(row["selected_original_indices"])
                             for row in prefix_rows];
                            stage_budget_seconds = exact_gb_probe_budget,
                            engine = prefix_engine)
                    stats_evidence["exact_prefix_probe"] = Dict{String,Any}(
                        "scope" => "deterministic_term_count_prefixes_only",
                        "presentation" =>
                            "scalar_deduplicated_reduced_degrevlex@v1",
                        "stage_budget_seconds" => exact_gb_probe_budget,
                        "engine" => prefix_engine,
                        "input_generators" =>
                            length(reduced_system.solver_generators),
                        "gauge_basis_source" => gauge_basis_source,
                        "gauge_complement" => gauge_complement,
                        "rows" => prefix_rows,
                        "m1_localized_differential" => Dict{String,Any}(
                            "scope" =>
                                "same_selected_generators_plus_complete_m1_localization",
                            "localization_model" =>
                                "rabinowitsch_factors@v1",
                            "rows" => localized_rows,
                            "scientific_authority" => false,
                            "execution_authority" => false,
                            "resume_authority" => false),
                        "scientific_authority" => false,
                        "execution_authority" => false,
                        "resume_authority" => false)
                catch err
                    (err isa InterruptException ||
                     err isa OutOfMemoryError) && rethrow()
                    probe_failure = String(nameof(typeof(err)))
                    stats_evidence["exact_prefix_probe"] = Dict{String,Any}(
                        "error_class" => probe_failure,
                        "scientific_authority" => false,
                        "execution_authority" => false,
                        "resume_authority" => false)
                end
            end
            return _unresolved(
                probe_failure === nothing ?
                    "presolve statistics-only mode" :
                    "exact C4 prefix probe failed";
                evidence = stats_evidence)
        end
        if inc
            # A nonzero reduced constant is an exact empty-ideal candidate, but
            # the flag alone is not admission evidence.  Continue through the
            # ordinary reduced-system candidate and witness/replay path, which
            # independently validates the trace and cofactor identity.
            println(
                "presolve: contradiction candidate; continuing to exact ",
                "certificate construction")
            flush(stdout)
        end
        certificate_first = get(
            ENV, "AUTOTQFT_C4_CERTIFICATE_FIRST", "0")
        certificate_first in ("0", "1") ||
            return _unresolved(
                "invalid C4 certificate-first configuration";
                evidence = Dict("stage" => "C4.config"))
        probe_config =
            certificate_first == "1" ?
            _c4_certificate_probe_config() : nothing
        certificate_first == "1" && probe_config === nothing &&
            return _unresolved(
                "invalid C4 certificate-first configuration";
                evidence = Dict("stage" => "C4.config"))

        # Structural one- and two-generator identities are exact and cheap to
        # recognize from sparse supports.  Try them before the more general
        # determinant reconstruction: on rings they close, toric-first was a
        # measured 4x slowdown with no stronger admitted theorem.
        direct_precheck_seconds = 0.0
        if certificate_first == "1" && !isempty(kept)
            println(
                "presolve: C4 exact direct precheck (vars=",
                length(kept), ", gens=", length(red), ")")
            flush(stdout)
            direct_started = time()
            direct = _c4_direct_reduced_candidate(
                red, kept, units, probe_config)
            direct_precheck_seconds = time() - direct_started
            if direct !== nothing
                hit = direct.hit
                println(
                    "presolve: C4 direct precheck closed s=", hit.s,
                    " generators=", hit.selected,
                    " t=", round(
                        direct_precheck_seconds; digits = 3), "s")
                flush(stdout)
                saturation =
                    hit.s > 0 ? :localization : :none
                return PentagonEmptyCandidate(
                    Dict{String,Any}(
                        "engine" => "bounded_membership_proposer",
                        "method" => "certificate_first",
                        "presolve" => true,
                        "finished" => fin,
                        "n_eliminated" => length(trace),
                        "degBound" => hit.degBound,
                        "s" => hit.s,
                        "selected_generators" => hit.selected,
                        "total_generators" => hit.total,
                        "candidate_method" => hit.method,
                        "candidate_search" => probe_config.search,
                        "direct_precheck_seconds" =>
                            direct_precheck_seconds,
                        "gauge_basis_source" => gauge_basis_source,
                        "gauge_complement" => gauge_complement),
                    Dict{Symbol,Any}(
                        :kind => :localized_slice,
                        :ring => direct.ring,
                        :gens => direct.generators,
                        :trace => trace,
                        :kept => kept,
                        :units => units,
                        :lambda => direct.lambda,
                        :saturation => saturation,
                        :fixed => fixed,
                        :finished => fin,
                        :core_indices => hit.indices,
                        :core_power => hit.s,
                        :gauge_complement => gauge_complement,
                        :strata_candidates => strata_candidates,
                        :gauge_basis_source => gauge_basis_source))
            end
            println(
                "presolve: C4 direct precheck missed t=",
                round(direct_precheck_seconds; digits = 3), "s")
            flush(stdout)
        end
        if toric_config.enabled
            mathematical_units = m1_unit_keys(keys)
            println("presolve: exact full-determinant toric branch probe (vars=",
                    length(kept), ", gens=", length(red), ")")
            flush(stdout)
            toric_started = time()
            toric_analysis = try
                _toric_full_determinant_analysis(
                    red, trace, kept, nvv, mathematical_units,
                    keys, labels, unit, Nc;
                    full_snf_entry_limit =
                        TORIC_SNF_FULL_ENTRY_LIMIT,
                    max_branch_variables =
                        toric_config.max_branch_variables,
                    progress = (event, details) -> begin
                        println(
                            "presolve: toric stage ", event, " ",
                            details)
                        flush(stdout)
                    end)
            catch err
                println("presolve: toric probe unavailable (",
                        nameof(typeof(err)), "); exact fallback")
                flush(stdout)
                nothing
            end
            toric_seconds = time() - toric_started
            toric_membership = nothing
            toric_membership_seconds = 0.0
            toric_global_membership = nothing
            toric_global_membership_seconds = 0.0
            if toric_analysis !== nothing
                survivor_shapes = [
                    begin
                        presentation = _toric_branch_presentation(
                            toric_analysis.toric,
                            branch.zero_variables,
                            branch.nonzero_variables)
                        (
                            mask = branch.mask,
                            generators = length(presentation.gens),
                            variables = presentation.nvars,
                            units = length(presentation.units))
                    end
                    for branch in toric_analysis.branches.branches
                    if !branch.closed
                ]
                println(
                    "presolve: toric shape localized=(",
                    toric_analysis.localized.nvars, " vars, ",
                    length(toric_analysis.localized.gens), " gens) ",
                    "transformed=(",
                    toric_analysis.toric.nvars, " vars, ",
                    length(toric_analysis.toric.gens), " gens, ",
                    toric_analysis.toric.nonunit_variables,
                    " nonunits) declared_survivors=",
                    toric_analysis.branches.survivors,
                    " materialized_survivor_count=",
                    length(survivor_shapes),
                    " branch_partition_materialized=",
                    BigInt(length(toric_analysis.branches.branches)) ==
                    (toric_analysis.toric.inconsistent ? big(1) :
                     big(1) << length(
                         toric_analysis.branches.branch_variables)))
                isempty(survivor_shapes) || println(
                    "presolve: toric materialized survivor shapes ",
                    survivor_shapes)
                flush(stdout)
            end
            if toric_analysis !== nothing &&
               !toric_analysis.certified
                branch_probe_config =
                    probe_config === nothing ?
                    _c4_certificate_probe_config() :
                    probe_config
                if branch_probe_config !== nothing
                    branch_started = time()
                    toric_membership = try
                        Witness.toric_branch_membership_candidates(
                            toric_analysis;
                            degree_bounds = branch_probe_config.db,
                            smax = branch_probe_config.smax,
                            generator_core_strategy =
                                branch_probe_config.strategy,
                            generator_core_threshold =
                                branch_probe_config.generator_core_threshold,
                            search_strategy =
                                branch_probe_config.search,
                            window_size =
                                branch_probe_config.window,
                            window_min_generators =
                                branch_probe_config.window_min,
                            gb_engine =
                                branch_probe_config.bounded_gb,
                            stage_budget_seconds =
                                branch_probe_config.stage_budget,
                            exact_stage_budget_seconds =
                                toric_exact_probe_budget)
                    catch err
                        println(
                            "presolve: toric survivor membership probe unavailable (",
                            nameof(typeof(err)), "); exact fallback")
                        flush(stdout)
                        nothing
                    end
                    toric_membership_seconds =
                        time() - branch_started
                    if toric_membership === nothing ||
                       !toric_membership.certified
                        println(
                            "presolve: complete transformed toric-localized ",
                            "membership probe")
                        flush(stdout)
                        global_started = time()
                        toric_global_membership = try
                            Witness.toric_global_membership_candidate(
                                toric_analysis;
                                degree_bounds =
                                    branch_probe_config.db,
                                smax = branch_probe_config.smax,
                                generator_core_strategy =
                                    branch_probe_config.strategy,
                                generator_core_threshold =
                                    branch_probe_config.generator_core_threshold,
                                search_strategy =
                                    branch_probe_config.search,
                                window_size =
                                    branch_probe_config.window,
                                window_min_generators =
                                    branch_probe_config.window_min,
                                gb_engine =
                                    branch_probe_config.bounded_gb,
                                stage_budget_seconds =
                                    branch_probe_config.stage_budget,
                                exact_stage_budget_seconds =
                                    toric_exact_probe_budget,
                                modular_support_prime =
                                    Witness.MODULAR_SUPPORT_PRIME,
                                modular_support_min_generators =
                                    1024,
                                progress = (
                                    event, db, k, s, seconds) -> begin
                                    println(
                                        "presolve: global toric core ",
                                        event, " db=", db,
                                        " generators=", k,
                                        startswith(event, "done") ?
                                            " s=$(s) t=$(round(
                                                seconds; digits=3))s" :
                                            "")
                                    flush(stdout)
                                end)
                        catch err
                            println(
                                "presolve: global toric membership probe ",
                                "unavailable (", nameof(typeof(err)),
                                "); exact fallback")
                            flush(stdout)
                            nothing
                        end
                        toric_global_membership_seconds =
                            time() - global_started
                        if toric_global_membership !== nothing &&
                           toric_global_membership.certified
                            global_hit =
                                toric_global_membership.hit
                            println(
                                "presolve: global toric membership hit ",
                                "method=", global_hit.method,
                                " db=", global_hit.degBound,
                                " s=", global_hit.s,
                                " selected=", global_hit.selected,
                                "/", global_hit.total,
                                " compaction=",
                                global_hit.core_compaction,
                                " probes=",
                                global_hit.core_compaction_probes)
                            flush(stdout)
                        end
                    end
                end
            end
            global_toric_closed =
                toric_global_membership !== nothing &&
                toric_global_membership.certified
            toric_closed =
                toric_analysis !== nothing &&
                (toric_analysis.certified ||
                 (toric_membership !== nothing &&
                  toric_membership.certified) ||
                 global_toric_closed)
            if toric_closed
                structural_closed =
                    toric_analysis.branches.closed
                membership_closed =
                    toric_membership !== nothing &&
                    toric_membership.certified ?
                    toric_analysis.branches.survivors : 0
                if global_toric_closed
                    println(
                        "presolve: toric probe closed the complete ",
                        "transformed localized ideal globally t=",
                        round(
                            toric_seconds +
                            toric_membership_seconds +
                            toric_global_membership_seconds;
                            digits = 3), "s")
                else
                    println(
                        "presolve: toric probe closed ",
                        structural_closed,
                        " structural branch(es) and ",
                        membership_closed,
                        " exact localized-membership branch(es) t=",
                        round(
                            toric_seconds +
                            toric_membership_seconds;
                            digits = 3), "s")
                end
                flush(stdout)
                return PentagonEmptyCandidate(
                    Dict{String,Any}(
                        "engine" => "exact_toric_proposer",
                        "method" =>
                            global_toric_closed ?
                            "full_associator_determinant_global_membership" :
                            membership_closed == 0 ?
                            "full_associator_determinant_branch_cover" :
                            "full_associator_determinant_hybrid_branch_cover",
                        "presolve" => true,
                        "finished" => fin,
                        "n_eliminated" => length(trace),
                        "reduced_variables" => length(kept),
                        "total_generators" => length(red),
                        "determinant_blocks" =>
                            length(toric_analysis.determinants.polynomials),
                        "branch_variables" =>
                            length(toric_analysis.branches.branch_variables),
                        "branches_closed" =>
                            structural_closed + membership_closed,
                        "branches_closed_structurally" =>
                            structural_closed,
                        "branches_closed_by_membership" =>
                            membership_closed,
                        "complete_transformed_localization_closed" =>
                            global_toric_closed,
                        "direct_precheck_seconds" =>
                            direct_precheck_seconds,
                        "toric_seconds" => toric_seconds,
                        "toric_membership_seconds" =>
                            toric_membership_seconds,
                        "toric_global_membership_seconds" =>
                            toric_global_membership_seconds,
                        "gauge_basis_source" => gauge_basis_source,
                        "gauge_complement" => gauge_complement),
                    Dict{Symbol,Any}(
                        :kind => :toric_branch_slice,
                        :red => red,
                        :trace => trace,
                        :kept => kept,
                        :units => mathematical_units,
                        :fixed => fixed,
                        :finished => fin,
                        :gauge_complement => gauge_complement,
                        :strata_candidates => strata_candidates,
                        :gauge_basis_source => gauge_basis_source,
                        :toric_transform_limit =>
                            TORIC_SNF_TRANSFORM_LIMIT,
                        :toric_full_snf_entry_limit =>
                            TORIC_SNF_FULL_ENTRY_LIMIT,
                        :toric_max_branch_variables =>
                            toric_config.max_branch_variables,
                        # This is proposer state only.  The emitted artifact remains
                        # untrusted, and Witness independently rebuilds the entire
                        # analysis from N during the mandatory replay.
                        :toric_analysis => toric_analysis,
                        :toric_membership_candidates =>
                            toric_membership,
                        :toric_global_membership_candidate =>
                            toric_global_membership))
            end
            println(
                "presolve: toric probe left an unproved branch t=",
                round(toric_seconds; digits = 3), "s; exact fallback")
            flush(stdout)
            red2, trace2, inc2, fin2 =
                _presolve_continue(red, nvv; units = units)
            red = red2
            append!(trace, trace2)
            inc = inc2
            fin = fin2
            if inc
                println(
                    "presolve: fallback contradiction candidate; continuing ",
                    "to exact certificate construction")
                flush(stdout)
            end
            kept = sort(collect(
                setdiff(Set(1:nvv), Set(t[1] for t in trace))))
        end
        raw0 = nothing
        if isempty(kept)
            raw0 = isempty(red) ? [Dict{Int,Nemo.QQBarFieldElem}()] : nothing
            raw0 === nothing && return _unresolved("reduced system has no kept variables but is nontrivial";
                evidence = Dict("engine" => "singular", "presolve" => true))
        else
            localized_first =
                _c4_localized_first_strategy(exact_gb_strategy)
            S = nothing
            ys = nothing
            sgens = nothing
            solver_gens = nothing
            solver_indices = nothing
            lambda = nothing
            if !localized_first || certificate_first == "1"
                println(
                    "presolve: building reduced Singular presentation (vars=",
                    length(kept), ", gens=", length(red), ")")
                flush(stdout)
                reduced_system =
                    _c4_reduced_singular_system(
                        red, kept, units; ordering = :degrevlex)
                S = reduced_system.ring
                ys = reduced_system.variables
                sgens = reduced_system.generators
                solver_gens = reduced_system.solver_generators
                solver_indices = reduced_system.solver_indices
                lambda = reduced_system.lambda
                println(
                    "presolve: reduced Singular presentation ready (vars=",
                    length(kept), ", complete_gens=", length(sgens),
                    ", solver_gens=", length(solver_gens), ")")
                flush(stdout)
            else
                println(
                    "presolve: localized-first strategy skips affine ",
                    "Singular presentation")
                flush(stdout)
            end
            context(saturation; core_indices = nothing,
                    core_power = nothing) = Dict{Symbol,Any}(
                :kind => :localized_slice, :ring => S, :gens => sgens,
                :trace => trace, :kept => kept, :units => units,
                :lambda => lambda, :saturation => saturation,
                :fixed => fixed, :finished => fin,
                :core_indices => core_indices,
                :core_power => core_power,
                :gauge_complement => gauge_complement,
                :strata_candidates => strata_candidates,
                :gauge_basis_source => gauge_basis_source)
            localized_context(localized; core_indices = nothing) =
                Dict{Symbol,Any}(
                    :kind => :localized_rabinowitsch_slice,
                    :ring => localized.ring,
                    :gens => localized.gens,
                    :trace => trace,
                    :kept => kept,
                    :units => m1_unit_keys(keys),
                    :fixed => fixed,
                    :finished => fin,
                    :reduced_nvars => localized.reduced_nvars,
                    :localization_factor_count =>
                        localized.factor_count,
                    :anchor => localized.anchor,
                    :generator_normalization =>
                        localized.generator_normalization,
                    :core_indices => core_indices,
                    :gauge_complement => gauge_complement,
                    :strata_candidates => strata_candidates,
                    :gauge_basis_source => gauge_basis_source)
            if certificate_first == "1"
                println("presolve: C4 bounded certificate-first probe"); flush(stdout)
                # The presolver works in the localization at M1 units and clears Laurent
                # denominators before handing generators to Singular.  Search lambda^s directly:
                # s=0 is the stronger plain-unit claim, while s>0 removes exactly the spurious
                # unit=0 branches introduced by denominator clearing.  A separate plain search
                # is redundant and can spend minutes on those irrelevant affine components.
                bounded_exhausted = false
                hit = try
                    Witness.bounded_membership_candidate(
                        S, sgens; bub = lambda, smax = probe_config.smax,
                        degree_bounds = probe_config.db,
                        generator_core_strategy = probe_config.strategy,
                        generator_core_threshold =
                            probe_config.generator_core_threshold,
                        search_strategy = probe_config.search,
                        window_size = probe_config.window,
                        window_min_generators = probe_config.window_min,
                        gb_engine = probe_config.bounded_gb,
                        stage_budget_seconds = probe_config.stage_budget,
                        progress = (event, db, k, s, seconds) -> begin
                            println("presolve: C4 core ", event, " db=", db,
                                    " generators=", k,
                                    startswith(event, "done") ?
                                        " s=$(s) t=$(round(seconds; digits=3))s" : "")
                            flush(stdout)
                        end)
                catch err
                    if err isa Witness.BoundedProbeBudgetExceeded
                        bounded_exhausted = true
                        println(
                            "presolve: C4 bounded proposer budget exhausted; ",
                            "continuing to exact fallback")
                        flush(stdout)
                        nothing
                    else
                        rethrow()
                    end
                end
                saturation = hit !== nothing && hit.s > 0 ? :localization : :none
                if hit !== nothing
                    return PentagonEmptyCandidate(
                        Dict{String,Any}(
                            "engine" => "bounded_membership_proposer",
                            "method" => "certificate_first",
                            "presolve" => true, "finished" => fin,
                            "n_eliminated" => length(trace),
                            "degBound" => hit.degBound, "s" => hit.s,
                            "selected_generators" => hit.selected,
                            "total_generators" => hit.total,
                            "candidate_method" => hit.method,
                            "candidate_search" => probe_config.search,
                            "gauge_basis_source" => gauge_basis_source,
                            "gauge_complement" => gauge_complement),
                        context(
                            saturation; core_indices = hit.indices,
                            core_power = hit.s))
                end
                bounded_exhausted ||
                    println(
                        "presolve: C4 bounded probe completed without a hit; ",
                        "falling back to exact degrevlex dimension analysis")
                flush(stdout)
            end
            if localized_first && certificate_first == "1"
                # The bounded probe has finished and cannot authorize the
                # localized route.  Do not retain a complete affine Singular
                # presentation beside the independently constructed
                # Rabinowitsch presentation.
                S = nothing
                ys = nothing
                sgens = nothing
                solver_gens = nothing
                solver_indices = nothing
                lambda = nothing
                GC.gc(false)
            end
            solve_gb = nothing
            solve_nvars = length(kept)
            used_localized_system = false
            localization_factor_count = 0
            localized_generator_normalization = "none@v1"
            if localized_first
                mathematical_units = m1_unit_keys(keys)
                localized_generator_normalization =
                    "m1_unit_content_scalar_dedup@v1"
                localized_probe = _localized_presolve_system(
                    red, trace, kept, nvv, mathematical_units;
                    ordering = :degrevlex,
                    generator_normalization =
                        localized_generator_normalization)
                localization_factor_count =
                    localized_probe.factor_count
                presentation_shape = try
                    _c4_singular_presentation_shape(
                        localized_probe.gens)
                catch err
                    (err isa InterruptException ||
                     err isa OutOfMemoryError) && rethrow()
                    nothing
                end
                if presentation_shape !== nothing
                    try
                        println(
                            "presolve: all-M1 normalized presentation ready ",
                            "(vars=", presentation_shape.variables,
                            ", gens=", presentation_shape.generators,
                            ", terms=", presentation_shape.terms,
                            ", term_range=", presentation_shape.min_terms,
                            "-", presentation_shape.max_terms,
                            ", max_degree=",
                            presentation_shape.max_monomial_degree,
                            ", total_degree=",
                            presentation_shape.total_monomial_degree, ")")
                        flush(stdout)
                        _c4_emit_progress(
                            exact_gb_progress, "presentation_ready",
                            0, 0, 0, presentation_shape.generators;
                            input_total = presentation_shape.generators,
                            presentation_generator_count =
                                presentation_shape.generators,
                            presentation_variable_count =
                                presentation_shape.variables,
                            presentation_term_count =
                                presentation_shape.terms,
                            presentation_min_terms =
                                presentation_shape.min_terms,
                            presentation_max_terms =
                                presentation_shape.max_terms,
                            presentation_max_monomial_degree =
                                presentation_shape.max_monomial_degree,
                            presentation_total_monomial_degree =
                                presentation_shape.total_monomial_degree)
                    catch err
                        (err isa InterruptException ||
                         err isa OutOfMemoryError) && rethrow()
                        nothing
                    end
                end
                println(
                    "presolve: all-M1 normalized localization degrevlex ",
                    "GB start (strategy=", exact_gb_strategy,
                    ", vars=", length(localized_probe.vars),
                    ", gens=", length(localized_probe.gens),
                    ", factors=", localization_factor_count, ")")
                flush(stdout)
                localized_gb_started = time()
                localized_exact_gb = _c4_exact_standard_basis(
                    localized_probe.ring,
                    localized_probe.gens,
                    collect(eachindex(localized_probe.gens));
                    strategy = exact_gb_strategy,
                    probe_budget_seconds = exact_gb_probe_budget,
                    progress = exact_gb_progress)
                dloc = Singular.dimension(localized_exact_gb.basis)
                println(
                    "presolve: all-M1 normalized localization degrevlex ",
                    "GB done (dim=", dloc,
                    ", strategy=", exact_gb_strategy,
                    ", selected=", localized_exact_gb.selected,
                    ", iterations=", localized_exact_gb.iterations,
                    ", t=", round(
                        time() - localized_gb_started; digits = 3),
                    "s)")
                flush(stdout)
                if dloc == -1
                    return PentagonEmptyCandidate(
                        Dict{String,Any}(
                            "engine" => "Singular",
                            "method" =>
                                "all_m1_normalized_rabinowitsch_reduced_ideal_dim",
                            "dim" => -1,
                            "presolve" => true,
                            "finished" => fin,
                            "n_eliminated" => length(trace),
                            "gb_strategy" => exact_gb_strategy,
                            "gb_selected_generators" =>
                                localized_exact_gb.selected,
                            "localization_factors" =>
                                localization_factor_count,
                            "generator_normalization" =>
                                localized_generator_normalization),
                        localized_context(
                            localized_probe;
                            core_indices =
                                localized_exact_gb.core_indices))
                end
                dloc == 0 || return _unresolved(
                    "all-M1-unit normalized localized reduced ideal is not zero-dimensional";
                    evidence = Dict(
                        "engine" => "Singular",
                        "presolve" => true,
                        "dim" => dloc,
                        "finished" => fin,
                        "n_eliminated" => length(trace),
                        "gb_strategy" => exact_gb_strategy,
                        "generator_normalization" =>
                            localized_generator_normalization))
                localized = _localized_presolve_system(
                    red, trace, kept, nvv, mathematical_units;
                    ordering = :lex,
                    generator_normalization =
                        localized_generator_normalization)
                println(
                    "presolve: all-M1 normalized localization lex ",
                    "conversion start (vars=", length(localized.vars),
                    ", gens=", length(localized.gens), ")")
                flush(stdout)
                localized_lex_started = time()
                solve_gb = _gb(Singular.Ideal(
                    localized.ring, localized.gens);
                    progress = exact_gb_progress)
                println(
                    "presolve: all-M1 normalized localization lex ",
                    "conversion done (t=", round(
                        time() - localized_lex_started; digits = 3),
                    "s)")
                flush(stdout)
                solve_nvars = length(localized.vars)
                used_localized_system = true
            else
            # Emptiness and dimension do not require lexicographic order.  In
            # particular, `stdfglm` rejects a positive-dimensional affine
            # presentation; falling from that rejection into direct lex `std`
            # before M1 localization created the R7 time wall.  Decide the
            # affine and saturated dimensions in the already-built degree
            # ordering.  Construct a lex presentation only if nonempty
            # zero-dimensional solutions actually have to be extracted.
            println(
                "presolve: singular degrevlex GB start (strategy=",
                exact_gb_strategy, ", vars=", length(kept),
                ", gens=", length(solver_gens), ")")
            flush(stdout)
            affine_gb_started = time()
            exact_gb = _c4_exact_standard_basis(
                S, solver_gens, solver_indices;
                strategy = exact_gb_strategy,
                probe_budget_seconds = exact_gb_probe_budget,
                progress = exact_gb_progress)
            G2 = exact_gb.basis
            d2 = Singular.dimension(G2)
            println(
                "presolve: singular degrevlex GB done (dim=", d2,
                ", strategy=", exact_gb_strategy,
                ", selected=", exact_gb.selected,
                ", iterations=", exact_gb.iterations,
                ", t=", round(time() - affine_gb_started; digits = 3), "s)")
            flush(stdout)
            saturated_empty = false
            saturation_power = nothing
            full_reduced_ideal = nothing
            if d2 == -1
                return PentagonEmptyCandidate(
                    Dict{String,Any}("engine" => "Singular", "method" => "reduced_ideal_dim",
                                     "dim" => -1, "presolve" => true,
                                     "gb_strategy" => exact_gb_strategy,
                                     "gb_selected_generators" =>
                                         exact_gb.selected,
                                     "finished" => fin, "n_eliminated" => length(trace)),
                    context(
                        :none;
                        core_indices = exact_gb.core_indices,
                        core_power = 0))
            elseif d2 != 0 && !isone(lambda)
                saturation_started = time()
                println("presolve: reduced-ideal saturation start")
                flush(stdout)
                full_reduced_ideal =
                    Singular.Ideal(S, solver_gens)
                sat_ideal, sat_power =
                    _c4_observed_saturation(
                        full_reduced_ideal,
                        Singular.Ideal(S, lambda),
                        exact_gb_progress)
                Gsat = _c4_observed_std(
                    sat_ideal, exact_gb_progress)
                saturated_dim = Singular.dimension(Gsat)
                saturated_empty = saturated_dim == -1
                saturation_power = Int(sat_power)
                println(
                    "presolve: reduced-ideal saturation done (dim=",
                    saturated_dim, ", t=",
                    round(time() - saturation_started; digits = 3), "s)")
                flush(stdout)
                if saturated_empty
                    return PentagonEmptyCandidate(
                        Dict{String,Any}("engine" => "Singular",
                                         "method" => "reduced_localized_ideal_dim",
                                         "dim" => -1, "presolve" => true,
                                         "finished" => fin, "n_eliminated" => length(trace)),
                        context(
                            :localization;
                            core_power = saturation_power))
                end
            end
            solve_gb = nothing
            solve_nvars = length(kept)
            used_localized_system = false
            localization_factor_count = 0
            if d2 == 0
                lex_system = _c4_reduced_singular_system(
                    red, kept, units; ordering = :lex)
                println(
                    "presolve: zero-dimensional lex conversion start (vars=",
                    length(kept), ")")
                flush(stdout)
                lex_started = time()
                solve_gb = _gb(Singular.Ideal(
                    lex_system.ring, lex_system.solver_generators);
                    progress = exact_gb_progress)
                println(
                    "presolve: zero-dimensional lex conversion done (t=",
                    round(time() - lex_started; digits = 3), "s)")
                flush(stdout)
            else
                mathematical_units = m1_unit_keys(keys)
                localized_probe = _localized_presolve_system(
                    red, trace, kept, nvv, mathematical_units;
                    ordering = :degrevlex)
                localization_factor_count =
                    localized_probe.factor_count
                println(
                        "presolve: all-M1 localization degrevlex GB start (vars=",
                        length(localized_probe.vars), ", factors=",
                        localization_factor_count, ")"); flush(stdout)
                localized_gb_started = time()
                localized_probe_gb = _c4_observed_std(
                    Singular.Ideal(
                        localized_probe.ring,
                        localized_probe.gens),
                    exact_gb_progress)
                dloc = Singular.dimension(localized_probe_gb)
                println(
                    "presolve: all-M1 localization degrevlex GB done (dim=",
                    dloc, ", t=",
                    round(time() - localized_gb_started; digits = 3), "s)")
                flush(stdout)
                if dloc == -1
                    return PentagonEmptyCandidate(
                        Dict{String,Any}(
                            "engine" => "Singular",
                            "method" =>
                                "all_m1_rabinowitsch_reduced_ideal_dim",
                            "dim" => -1,
                            "presolve" => true,
                            "finished" => fin,
                            "n_eliminated" => length(trace),
                            "localization_factors" =>
                                localization_factor_count),
                        localized_context(localized_probe))
                end
                dloc == 0 || return _unresolved(
                    "all-M1-unit localized reduced ideal is not zero-dimensional";
                    evidence = Dict("engine" => "Singular", "presolve" => true,
                                    "dim" => dloc, "finished" => fin,
                                    "n_eliminated" => length(trace)))
                localized = _localized_presolve_system(
                    red, trace, kept, nvv, mathematical_units;
                    ordering = :lex)
                println(
                    "presolve: all-M1 localization lex conversion start (vars=",
                    length(localized.vars), ")")
                flush(stdout)
                localized_lex_started = time()
                solve_gb = _gb(Singular.Ideal(
                    localized.ring, localized.gens);
                    progress = exact_gb_progress)
                println(
                    "presolve: all-M1 localization lex conversion done (t=",
                    round(time() - localized_lex_started; digits = 3), "s)")
                flush(stdout)
                solve_nvars = length(localized.vars)
                used_localized_system = true
            end
            end
            extraction_started = time()
            rr = solutions_from_gb(solve_gb, solve_nvars)
            rr === nothing && (rr = solutions_via_triang(
                solve_gb, solve_nvars;
                progress = exact_gb_progress))
            println(
                "presolve: exact solution extraction done (candidates=",
                rr === nothing ? "none" : length(rr), ", t=",
                round(time() - extraction_started; digits = 3), "s)")
            flush(stdout)
            rr === nothing && return _unresolved("reduced zero-dimensional solution extraction failed";
                evidence = Dict("engine" => "Singular", "presolve" => true,
                                "localized" => used_localized_system))
            raw0 = [Dict{Int,Nemo.QQBarFieldElem}(kept[j] => get(sol, j, QQBAR(0))
                                                  for j in 1:length(kept)) for sol in rr]
            tables = _filter_m1_unit_tables(
                _extend_by_trace(raw0, trace, keys, nvv), keys)
            if isempty(tables)
                if !isone(lambda) && !saturated_empty
                    retry_saturation_started = time()
                    println(
                        "presolve: reduced-ideal final saturation start")
                    flush(stdout)
                    full_reduced_ideal === nothing &&
                        (full_reduced_ideal =
                            Singular.Ideal(S, solver_gens))
                    sat_ideal, sat_power =
                        _c4_observed_saturation(
                            full_reduced_ideal,
                            Singular.Ideal(S, lambda),
                            exact_gb_progress)
                    Gsat = _c4_observed_std(
                        sat_ideal, exact_gb_progress)
                    final_saturated_dim = Singular.dimension(Gsat)
                    println(
                        "presolve: reduced-ideal final saturation done (dim=",
                        final_saturated_dim, ", t=",
                        round(
                            time() - retry_saturation_started;
                            digits = 3), "s)")
                    flush(stdout)
                    if final_saturated_dim == -1
                        return PentagonEmptyCandidate(
                            Dict{String,Any}("engine" => "Singular",
                                             "method" => "reduced_localized_ideal_dim",
                                             "dim" => -1, "presolve" => true,
                                             "finished" => fin, "n_eliminated" => length(trace)),
                            context(
                                :localization;
                                core_power = Int(sat_power)))
                    end
                end
                return _unresolved(
                    "all reduced candidates lie outside the all-M1-unit open set but localized " *
                    "emptiness was not proved";
                    evidence = Dict("engine" => "Singular", "presolve" => true,
                                    "empty_candidate" => true))
            end
            used_localized_system ||
                (localization_factor_count = length(
                    _localized_m1_conditions(
                        trace, kept, nvv, m1_unit_keys(keys))))
            solved_evidence = Dict{String,Any}(
                "engine" => "Singular", "presolve" => true,
                "finished" => fin, "n_eliminated" => length(trace),
                "localized_solve" => used_localized_system,
                "localization_factors" => localization_factor_count)
            localized_generator_normalization == "none@v1" ||
                (solved_evidence["generator_normalization"] =
                    localized_generator_normalization)
            return PentagonSolved(tables,
                solved_evidence,
                _localized_positive_context(
                    red, trace, kept, units, fixed, fin, nvv;
                    gauge_complement = gauge_complement,
                    strata_candidates = strata_candidates,
                    gauge_basis_source = gauge_basis_source,
                    generator_normalization =
                        localized_generator_normalization))
        end
        tables = _filter_m1_unit_tables(
            _extend_by_trace(raw0, trace, keys, nvv), keys)
        isempty(tables) && return _unresolved(
            "trace extension produced no checkable solution; localized emptiness unproved";
            evidence = Dict("engine" => "Singular", "presolve" => true,
                            "empty_candidate" => true))
        return PentagonSolved(tables,
            Dict{String,Any}("engine" => "Singular", "presolve" => true,
                             "finished" => fin, "n_eliminated" => length(trace),
                             "localized_solve" => false,
                             "localization_factors" => length(
                                 _localized_m1_conditions(
                                     trace, kept, nvv, m1_unit_keys(keys)))),
            _localized_positive_context(
                red, trace, kept, units, fixed, fin, nvv;
                gauge_complement = gauge_complement,
                strata_candidates = strata_candidates,
                gauge_basis_source = gauge_basis_source))
    end
    println(
        "pentagon: singular lex GB start (presolve=false, vars=",
        length(keys), ", gens=", length(gens), ")")
    flush(stdout)
    plain_gb_started = time()
    G = _gb(
        Singular.Ideal(R, gens);
        progress = exact_gb_progress)
    plain_dimension = Singular.dimension(G)
    println(
        "pentagon: singular lex GB done (presolve=false, dim=",
        plain_dimension, ", basis=", Singular.ngens(G), ", t=",
        round(time() - plain_gb_started; digits = 3), "s)")
    flush(stdout)
    if plain_dimension == -1
        return PentagonEmptyCandidate(
            Dict{String,Any}("engine" => "Singular", "method" => "gauge_slice_dim",
                             "dim" => -1, "presolve" => false),
            Dict{Symbol,Any}(
                :kind => :plain_slice, :saturation => :none, :fixed => fixed,
                :gauge_complement => gauge_complement,
                :core_power => 0,
                :strata_candidates => strata_candidates,
                :gauge_basis_source => gauge_basis_source))
    end
    if plain_dimension != 0
        # ON-DEMAND nondegeneracy saturation: a positive-dimensional component usually means a
        # DEGENERATE pentagon branch (vanishing F-blocks -- not a fusion category; a genuine one has
        # every bubble F^{a a* a}_a nonzero, since 1/bubble = the FS-signed dimension).  Saturating by
        # the bubbles' product removes it.  Saturation is EXPENSIVE (it ground FR_3_1_0_3's 64-var
        # ideal for >10 min while the unsaturated solve is 1.1s), so it runs ONLY on this retry path;
        # on the fast path the exact checker's M1 invertibility test rejects any degenerate candidate,
        # keeping the certified count honest.
        bub = one(R)
        for a in labels
            a == unit && continue
            da = nothing
            for b in labels
                if Nc(a, b, unit); da = b; break; end    # a* : the dual
            end
            da === nothing && continue
            k = (a, da, a, a, unit, unit)
            haskey(U, k) && (bub *= U[k])
        end
        saturation_power = nothing
        if !isone(bub)
            println(
                "pentagon: singular bubble saturation start ",
                "(presolve=false, vars=", length(keys),
                ", gens=", length(gens), ")")
            flush(stdout)
            plain_saturation_started = time()
            sat_ideal, sat_power = _c4_observed_saturation(
                Singular.Ideal(R, gens), Singular.Ideal(R, bub),
                exact_gb_progress)
            saturation_power = Int(sat_power)
            G = _gb(sat_ideal; progress = exact_gb_progress)
            plain_dimension = Singular.dimension(G)
            println(
                "pentagon: singular bubble saturation done ",
                "(presolve=false, dim=", plain_dimension,
                ", basis=", Singular.ngens(G), ", t=",
                round(
                    time() - plain_saturation_started;
                    digits = 3), "s)")
            flush(stdout)
        end
        if plain_dimension == -1
            return PentagonEmptyCandidate(
                Dict{String,Any}("engine" => "Singular",
                                 "method" => "gauge_slice_bubble_saturated_dim",
                                 "dim" => -1, "presolve" => false),
                Dict{Symbol,Any}(
                    :kind => :plain_slice, :saturation => :bubble,
                    :fixed => fixed, :gauge_complement => gauge_complement,
                    :core_power => saturation_power,
                    :strata_candidates => strata_candidates,
                    :gauge_basis_source => gauge_basis_source))
        end
        plain_dimension == 0 || return _unresolved(
            "gauge-fixed pentagon ideal is not zero-dimensional after nondegeneracy saturation";
            evidence = Dict("engine" => "Singular", "presolve" => false,
                            "dim" => plain_dimension))
    end
    extraction_started = time()
    println(
        "pentagon: exact solution extraction start (presolve=false, vars=",
        length(keys), ", basis=", Singular.ngens(G), ")")
    flush(stdout)
    raw = solutions_from_gb(G, length(keys))
    # 0-dim but NOT triangular (the FR_4_1_0_5 / FR_5_1_0_1 shape): triangular-decomposition fallback
    raw === nothing && (raw = solutions_via_triang(
        G, length(keys); progress = exact_gb_progress))
    println(
        "pentagon: exact solution extraction done (presolve=false, candidates=",
        raw === nothing ? "none" : length(raw), ", t=",
        round(time() - extraction_started; digits = 3), "s)")
    flush(stdout)
    raw === nothing && return _unresolved(
        "zero-dimensional pentagon solution extraction failed after triangular fallback";
        evidence = Dict("engine" => "Singular", "presolve" => false))
    isempty(raw) && return _unresolved(
        "solution extractor returned no tables without a no-completion certificate";
        evidence = Dict("engine" => "Singular", "presolve" => false,
                        "empty_candidate" => true))
    tables = FTable[Dict(keys[i] => get(sol, i, QQBAR(0)) for i in 1:length(keys)) for sol in raw]
    PentagonSolved(tables,
        Dict{String,Any}("engine" => "Singular", "presolve" => false),
        plain_positive_context())
end

# ---- R4: in-process completeness certification of the pentagon enumeration (ADR 0009) ----

function _localized_pentagon_completeness(
        labels, unit, Nc, extracted::Int, proof_context::Dict{Symbol,Any};
        witness = nothing, progress = nothing)
    keys = pentagon_keys(labels, unit, Nc)
    gauge_complement = collect(
        Int, get(proof_context, :gauge_complement, Int[]))
    expected_fixed = isempty(gauge_complement) ?
                     gauge_fixed_keys(keys, labels, unit, Nc) :
                     try
                         c4_gauge_basis(
                             keys, labels, unit, Nc, gauge_complement)
                     catch
                         Int[]
                     end
    valid_context =
        get(proof_context, :kind, nothing) == :localized_positive &&
        get(proof_context, :original_nvars, -1) == length(keys) &&
        get(proof_context, :fixed, Int[]) == expected_fixed &&
        haskey(proof_context, :red) && haskey(proof_context, :trace) &&
        haskey(proof_context, :kept) && haskey(proof_context, :trace_units)
    valid_context || return Dict{String,Any}(
        "scope" => "main_gauge_slice", "dim" => 1, "extracted" => extracted,
        "certified" => false, "trust" => "residual",
        "method" => "invalid or incomplete localized-positive proof context")

    red = proof_context[:red]
    trace = proof_context[:trace]
    kept = collect(Int, proof_context[:kept])
    trace_units = Set{Int}(proof_context[:trace_units])
    nvv = Int(proof_context[:original_nvars])
    generator_normalization = String(get(
        proof_context, :generator_normalization, "none@v1"))
    generator_normalization in C4_LOCALIZED_GENERATOR_NORMALIZATIONS ||
        return Dict{String,Any}(
            "scope" => "main_gauge_slice", "dim" => 1,
            "extracted" => extracted, "certified" => false,
            "trust" => "residual",
            "method" => "unsupported localized-generator normalization")
    localized = try
        _localized_presolve_system(
            red, trace, kept, nvv, m1_unit_keys(keys);
            ordering = :degrevlex,
            generator_normalization = generator_normalization)
    catch err
        return Dict{String,Any}(
            "scope" => "main_gauge_slice", "dim" => 1, "extracted" => extracted,
            "certified" => false, "trust" => "residual",
            "method" => "localized-positive system reconstruction failed " *
                        "($(nameof(typeof(err))))")
    end
    localization = Dict{String,Any}(
        "scope" => "all_m1_1x1_nonzero",
        "model" => "rabinowitsch_factors@v1",
        "original_nvars" => nvv,
        "reduced_nvars" => localized.reduced_nvars,
        "factor_count" => localized.factor_count,
        "zero_dimensional_anchor" => localized.anchor,
        "presolve_finished" => Bool(get(proof_context, :finished, false)))
    generator_normalization == "none@v1" ||
        (localization["generator_normalization"] =
            generator_normalization)
    base = Dict{String,Any}(
        "scope" => "main_gauge_slice", "extracted" => extracted,
        "localization" => localization)
    isempty(gauge_complement) ||
        (base["gauge_complement_indices"] = gauge_complement)

    function witnessed(vd; distinct_points = nothing)
        witness === nothing && return (nothing, nothing, nothing)
        try
            claim = Dict{String,Any}("vdim" => vd)
            if distinct_points !== nothing
                claim["distinct_points"] = distinct_points
                claim["point_count_method"] = "trace_form_rank_char0"
            end
            ref = Witness.emit_localized_vdim(
                witness, localized.ring, localized.gens,
                claim;
                trace = trace, kept = kept, trace_units = trace_units,
                original_nvars = nvv, gauge_fixed = true,
                reduced_nvars = localized.reduced_nvars,
                localization_factor_count = localized.factor_count,
                anchor = localized.anchor,
                gauge_complement =
                    isempty(gauge_complement) ? nothing : gauge_complement,
                generator_normalization = generator_normalization,
                progress = progress)
            rep = Witness.replay_pentagon(witness, labels, unit, Nc)
            get(rep, "replayed", false) ||
                return (nothing, nothing,
                        "emitted localized R4 witness did not replay")
            return (ref, rep, nothing)
        catch err
            return (nothing, nothing,
                    "localized R4 witness emission or replay failed " *
                    "($(nameof(typeof(err))))")
        end
    end

    _c4_emit_progress(
        progress, "completeness_ideal_start", 1,
        length(localized.gens), 0, 0;
        added = length(localized.gens),
        input_count = length(localized.gens))
    ideal_started = time_ns()
    I = Singular.Ideal(localized.ring, localized.gens)
    _c4_emit_progress(
        progress, "completeness_ideal_returned", 1,
        length(localized.gens), 0, 0;
        added = length(localized.gens),
        input_count = length(localized.gens),
        duration_nanoseconds = time_ns() - ideal_started)
    G = _c4_progress_std(
        I, progress, "completeness_basis", length(localized.gens);
        completeness_scope = "localized_pentagon")
    d = Singular.dimension(G)
    if d == -1
        merge!(base, Dict{String,Any}(
            "dim" => -1, "vdim" => 0,
            "certified" => extracted == 0,
            "trust" => "engine",
            "method" => "all-M1-unit localized reduced ideal is inconsistent"))
        return base
    end
    if d != 0
        merge!(base, Dict{String,Any}(
            "dim" => d, "certified" => false, "trust" => "residual",
            "method" => "all-M1-unit localized reduced ideal is positive-dimensional"))
        return base
    end
    vd = Singular.vdim(G)
    if vd == extracted
        merge!(base, Dict{String,Any}(
            "dim" => 0, "vdim" => vd, "certified" => true,
            "trust" => "engine",
            "method" => "localized Rabinowitsch vdim == extracted"))
        w, rep, err = witnessed(vd)
        if w !== nothing
            base["witness"] = w
            base["replay"] = rep
            base["trust"] = "witnessed"
        elseif err !== nothing
            base["witness_error"] = err
        end
        return base
    end
    rad = _c4_progress_radical(I, progress, length(localized.gens))
    Gr = _c4_progress_std(
        rad, progress, "completeness_radical_basis",
        Singular.ngens(rad);
        completeness_scope = "localized_pentagon")
    vr = Singular.vdim(Gr)
    merge!(base, Dict{String,Any}(
        "dim" => 0, "vdim" => vd, "vdim_radical" => vr,
        "certified" => false,
        "trust" => "residual",
        "method" => vr == extracted ?
                    "localized radical vdim == extracted (engine-cited; trace-form replay pending)" :
                    vr > extracted ?
                    "UNDER-ENUMERATION CANDIDATE on the all-M1-unit localization (engine-cited)" :
                    "COUNT INCONSISTENCY CANDIDATE: extracted exceeds localized radical vdim"))
    w, rep, err = witnessed(vd; distinct_points = vr)
    if w !== nothing
        base["witness"] = w
        base["replay"] = rep
        if vr == extracted
            base["certified"] = true
            base["trust"] = "witnessed"
            base["method"] =
                "exact characteristic-zero trace-form rank == extracted (multiplicity removed)"
        elseif vr > extracted
            base["method"] =
                "UNDER-ENUMERATION PROVED by exact characteristic-zero trace-form rank"
        else
            base["method"] =
                "COUNT INCONSISTENCY PROVED: extraction exceeds exact trace-form point count"
        end
    elseif err !== nothing
        base["witness_error"] = err
    end
    base
end

"""Certify the pentagon enumeration COMPLETE: the number of DISTINCT solutions of the gauge-fixed
pentagon ideal must equal the number of extracted solutions.  In-process Singular (ADR 0012 -- this
retires the last banned subprocess-string path): a degrevlex `std` + `vdim` (count WITH multiplicity);
`vdim == extracted` already certifies zero multiplicity.  On a mismatch, a radical computation
may propose the distinct count, but admission comes from an independent exact replay of the
characteristic-zero quotient-algebra trace-form rank; a larger rank proves under-enumeration and
is never silently absorbed.  Mirrors the solver's FAST path (the raw gauge-fixed ideal).  When
the solver supplies an exact presolve handoff, the certificate instead counts the all-M1-unit
localization of the reduced ideal through a replayable Rabinowitsch presentation; this is
bijective to the category-relevant open subset of the original slice."""
function pentagon_completeness(labels, unit, Nc, extracted::Int;
                               witness = nothing,
                               proof_context::Dict{Symbol,Any} =
                                   Dict{Symbol,Any}(),
                               progress = nothing)
    keys = pentagon_keys(labels, unit, Nc)
    if isempty(keys)
        return Dict{String,Any}(
            "scope" => "main_gauge_slice", "dim" => 0, "vdim" => 1,
            "extracted" => extracted, "certified" => extracted == 1,
            "method" => "trivial ring", "trust" => "theorem")
    end
    get(proof_context, :kind, nothing) == :localized_positive &&
        return _localized_pentagon_completeness(
            labels, unit, Nc, extracted, proof_context;
            witness = witness, progress = progress)
    gauge_complement = collect(
        Int, get(proof_context, :gauge_complement, Int[]))
    fixed = isempty(gauge_complement) ?
            gauge_fixed_keys(keys, labels, unit, Nc) :
            c4_gauge_basis(keys, labels, unit, Nc, gauge_complement)
    R, vars, U, gens = pentagon_system(labels, unit, Nc, keys, fixed; ordering = :degrevlex)
    witness_context = isempty(gauge_complement) ?
                      Dict{String,Any}() :
                      Dict{String,Any}(
                          "gauge_mode" => "c4_m1_complement",
                          "gauge_complement_indices" => gauge_complement)
    # Optional replayable-witness emission is flag-and-continue: a failure cannot alter the
    # engine-side slice count, but only a successful independent replay earns witnessed trust.
    function witnessed(f)
        witness === nothing && return (nothing, nothing, nothing)
        try
            ref = f()
            rep = Witness.replay_pentagon(witness, labels, unit, Nc)
            get(rep, "replayed", false) ||
                return (nothing, nothing, "emitted R4 witness did not replay")
            return (ref, rep, nothing)
        catch err
            return (nothing, nothing,
                    "R4 witness emission or replay failed ($(nameof(typeof(err))))")
        end
    end
    _c4_emit_progress(
        progress, "completeness_ideal_start", 1,
        length(gens), 0, 0;
        added = length(gens), input_count = length(gens))
    ideal_started = time_ns()
    I = Singular.Ideal(R, gens)
    _c4_emit_progress(
        progress, "completeness_ideal_returned", 1,
        length(gens), 0, 0;
        added = length(gens), input_count = length(gens),
        duration_nanoseconds = time_ns() - ideal_started)
    G = _c4_progress_std(
        I, progress, "completeness_basis", length(gens);
        completeness_scope = "pentagon")
    d = Singular.dimension(G)
    if d == -1
        ret = Dict{String,Any}(
            "scope" => "main_gauge_slice", "dim" => -1, "vdim" => 0,
            "extracted" => extracted, "certified" => extracted == 0,
            "method" => "inconsistent (no solutions)", "trust" => "engine")
        return ret
    end
    d == 0 || return Dict{String,Any}(
        "scope" => "main_gauge_slice", "dim" => d, "extracted" => extracted,
        "certified" => false, "trust" => "residual",
        "method" => "positive-dimensional (saturated-ideal certificate pending)")
    vd = Singular.vdim(G)
    if vd == extracted
        ret = Dict{String,Any}(
            "scope" => "main_gauge_slice", "dim" => 0, "vdim" => vd,
            "extracted" => extracted, "certified" => true, "trust" => "engine",
            "method" => "vdim == extracted (no multiplicity; radical not needed)")
        isempty(gauge_complement) ||
            (ret["gauge_complement_indices"] = gauge_complement)
        w, rep, err = witnessed(
            () -> Witness.emit_gb(
                witness, R, gens, Dict{String,Any}("vdim" => vd);
                ordering = :degrevlex, system = "pentagon",
                gauge_fixed = !isempty(fixed),
                context_extra = witness_context, progress = progress))
        if w !== nothing
            ret["witness"] = w
            ret["replay"] = rep
            ret["trust"] = "witnessed"
        elseif err !== nothing
            ret["witness_error"] = err
        end
        return ret
    end
    rad = _c4_progress_radical(I, progress, length(gens))
    Gr = _c4_progress_std(
        rad, progress, "completeness_radical_basis",
        Singular.ngens(rad);
        completeness_scope = "pentagon")
    vr = Singular.vdim(Gr)
    ret = Dict{String,Any}(
        "scope" => "main_gauge_slice", "dim" => 0, "vdim" => vd,
        "vdim_radical" => vr, "extracted" => extracted,
        "certified" => false,
        "trust" => "residual",
        "method" => vr == extracted ?
                    "vdim_radical == extracted (engine-cited; trace-form replay pending)" :
                    vr > extracted ?
                    "UNDER-ENUMERATION CANDIDATE: engine radical count exceeds extraction" :
                    "COUNT INCONSISTENCY CANDIDATE: extraction exceeds engine radical count")
    isempty(gauge_complement) ||
        (ret["gauge_complement_indices"] = gauge_complement)
    w, rep, err = witnessed(
        () -> Witness.emit_gb(
            witness, R, gens,
            Dict{String,Any}(
                "vdim" => vd,
                "distinct_points" => vr,
                "point_count_method" => "trace_form_rank_char0");
            ordering = :degrevlex, system = "pentagon",
            gauge_fixed = !isempty(fixed),
            context_extra = witness_context,
            basis = G, progress = progress))
    if w !== nothing
        ret["witness"] = w
        ret["replay"] = rep
        if vr == extracted
            ret["certified"] = true
            ret["trust"] = "witnessed"
            ret["method"] =
                "exact characteristic-zero trace-form rank == extracted (multiplicity removed)"
        elseif vr > extracted
            ret["method"] =
                "UNDER-ENUMERATION PROVED by exact characteristic-zero trace-form rank"
        else
            ret["method"] =
                "COUNT INCONSISTENCY PROVED: extraction exceeds exact trace-form point count"
        end
    elseif err !== nothing
        ret["witness_error"] = err
    end
    return ret
end

# ---- the hexagon solve over one exact coefficient field --------------------
#
# Tier 1 places the displayed F-table in a small cyclotomic field.  That is a
# useful fast route, not a scientific domain restriction.  Tier 2 constructs
# the embedded number field generated by the displayed F-values themselves.
# Both routes return the same `CoefficientHome` contract and the downstream
# polynomial system, solution extraction, witness emitter, and independent
# replayer use its exact power-basis coordinates.

struct CoefficientHome
    route::String
    field::Any
    embedding_root::Any
    val2field::Dict{Nemo.QQBarFieldElem,Any}
    descriptor::Any
end

_qq_text(q) =
    string(Nemo.numerator(q)) * "/" *
    string(Nemo.denominator(q))

function _embedded_value(K, root, value)
    # Evaluate the exact power-basis polynomial through FLINT's dedicated
    # QQBar primitive.  Rebuilding `root^i` (and even Julia-level Horner
    # arithmetic) made degree-32 descriptor replay needlessly expensive.
    polynomial = parent(Nemo.defining_polynomial(K))(value)
    Nemo.evaluate(polynomial, root)
end

function _observed_coefficient_minimal_polynomial(
        value, supplied, progress, phase, unit_kind,
        unit_id, ordinal, count)
    source = supplied === nothing ? "computed" : "provided"
    started = time_ns()
    _coefficient_home_progress(
        progress, phase, unit_kind, unit_id,
        ordinal, count, "STARTED";
        message = "source=$source")
    polynomial = if supplied === nothing
        Zx, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
        Nemo.minpoly(Zx, value)
    else
        supplied
    end
    _coefficient_home_progress(
        progress, phase, unit_kind, unit_id,
        ordinal, count, "RETURNED";
        message =
            "source=$source degree=$(Nemo.degree(polynomial)) " *
            "elapsed_ns=$(time_ns() - started)")
    polynomial
end

"""Factor one exact minimal polynomial over `K` and return only a linear
factor whose image is exactly `value` under `evaluate`.

Factorization proposes field elements; exact embedded equality remains the
admission rule.  The helper preserves factor iteration and first-match order
while giving the primitive and cyclotomic routes one shared observable path.
"""
function _linear_preimage_from_minimal_polynomial(
        value, K, minimal_polynomial, evaluate;
        progress = nothing,
        unit_id = "field-value",
        ordinal = 1,
        count = 1)
    factorization = _observed_field_factorization(
        K, minimal_polynomial;
        progress = progress,
        unit_id = unit_id,
        ordinal = ordinal,
        count = count)

    match_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_EXACT_EMBEDDING_MATCH", "FIELD_VALUE",
        unit_id, ordinal, count, "STARTED")
    linear_factors = [
        factor for (factor, _) in factorization
        if Nemo.degree(factor) == 1]
    linear_factor_count = 0
    hit = nothing
    for (factor_ordinal, factor) in enumerate(linear_factors)
        linear_factor_count = factor_ordinal
        factor_id = unit_id * "-factor-" *
            lpad(string(factor_ordinal), 8, '0')
        candidate = Nemo.divexact(
            -Nemo.coeff(factor, 0),
            Nemo.coeff(factor, 1))
        evaluation_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_EMBEDDED_VALUE_EVALUATION",
            "FIELD_FACTOR", factor_id, factor_ordinal,
            length(linear_factors), "STARTED")
        candidate_image = evaluate(candidate)
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_EMBEDDED_VALUE_EVALUATION",
            "FIELD_FACTOR", factor_id, factor_ordinal,
            length(linear_factors), "RETURNED";
            message = "elapsed_ns=$(time_ns() - evaluation_started)")
        comparison_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_EXACT_VALUE_COMPARISON",
            "FIELD_FACTOR", factor_id, factor_ordinal,
            length(linear_factors), "STARTED")
        matched = candidate_image == value
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_EXACT_VALUE_COMPARISON",
            "FIELD_FACTOR", factor_id, factor_ordinal,
            length(linear_factors), "RETURNED";
            message =
                "matched=$matched " *
                "elapsed_ns=$(time_ns() - comparison_started)")
        if matched
            hit = candidate
            break
        end
    end
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_EXACT_EMBEDDING_MATCH", "FIELD_VALUE",
        unit_id, ordinal, count, "RETURNED";
        message =
            "matched=$(hit !== nothing) " *
            "linear_factors_tested=$linear_factor_count " *
            "elapsed_ns=$(time_ns() - match_started)")
    hit
end

"""Factor one exact rational polynomial over `K` with paired observation.

Both embedded-field constructors use this one factorization boundary.  The
observer is verdict-inert; the returned exact factorization is unchanged.
"""
function _observed_field_factorization(
        K, minimal_polynomial;
        progress = nothing,
        unit_id = "field-value",
        ordinal = 1,
        count = 1)
    factor_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_FIELD_FACTORIZATION", "FIELD_VALUE",
        unit_id, ordinal, count, "STARTED";
        message =
            "field_degree=$(Nemo.degree(K)) " *
            "minimal_polynomial_degree=$(Nemo.degree(minimal_polynomial))")
    polynomial_over_field = Nemo.change_base_ring(
        K, minimal_polynomial)
    factorization = Nemo.factor(polynomial_over_field)
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_FIELD_FACTORIZATION", "FIELD_VALUE",
        unit_id, ordinal, count, "RETURNED";
        message = "elapsed_ns=$(time_ns() - factor_started)")
    factorization
end

"""Return the exact preimage of `value` in the embedded field `(K, root)`, or
`nothing` when `value` is not in that field.

Factoring the value's minimal polynomial over `K` is only a proposal for the
preimage.  Admission requires a linear factor whose root evaluates to the
original QQBar element under the pinned embedding, using exact equality.
"""
function _value_in_embedded_field(
        value, K, root;
        minimal_polynomial = nothing,
        progress = nothing,
        unit_id = "embedded-value",
        ordinal = 1,
        count = 1)
    mp = _observed_coefficient_minimal_polynomial(
        value, minimal_polynomial, progress,
        "COEFFICIENT_HOME_VALUE_MINIMAL_POLYNOMIAL", "FIELD_VALUE",
        unit_id, ordinal, count)
    if Nemo.degree(mp) == 1
        q = Nemo.divexact(
            -Nemo.coeff(mp, 0), Nemo.coeff(mp, 1))
        return K(q)
    end
    _linear_preimage_from_minimal_polynomial(
        value, K, mp,
        candidate -> _embedded_value(K, root, candidate);
        progress = progress,
        unit_id = unit_id,
        ordinal = ordinal,
        count = count)
end

function _monic_coefficient_field_polynomial(polynomial)
    # Number-field constructors may retain a nonmonic rational scalar
    # multiple of the primitive element's minimal polynomial.  The exact
    # roots and power basis are unchanged by dividing out that scalar, while
    # the public embedded-number-field contract requires one canonical monic
    # polynomial so the emitter and an independent replayer name identical
    # bytes.
    leading = Nemo.leading_coefficient(polynomial)
    iszero(leading) &&
        error("embedded coefficient field has a zero leading coefficient")
    polynomial *= inv(leading)
    Nemo.leading_coefficient(polynomial) == 1 ||
        error("embedded coefficient field did not normalize to a monic polynomial")
    polynomial
end

function _embedded_field_descriptor(K, root; enumerated_roots = nothing)
    polynomial = _monic_coefficient_field_polynomial(
        Nemo.defining_polynomial(K))
    roots = enumerated_roots === nothing ?
        unique(Nemo.roots(QQBAR, polynomial)) :
        copy(enumerated_roots)
    length(roots) == Nemo.degree(K) ||
        error("embedded coefficient field root enumeration is incomplete")
    sort!(roots; lt = Nemo.is_less_root_order)
    root_index = findfirst(==(root), roots)
    root_index === nothing &&
        error("embedded primitive element is not a root of its defining polynomial")
    Dict{String,Any}(
        "embedded_primitive" => Dict{String,Any}(
            "schema" => "embedded-number-field@v1",
            "minpoly" => [
                _qq_text(Nemo.coeff(polynomial, i))
                for i in 0:Nemo.degree(polynomial)],
            "degree" => Nemo.degree(K),
            "root_order" => "calcium_root_order@v1",
            "root_index" => root_index))
end

function _parse_qq_text(value)
    value isa AbstractString ||
        error("number-field coefficient is not a rational string")
    pieces = split(value, "/")
    length(pieces) == 2 ||
        error("number-field coefficient is not p/q")
    denominator = parse(BigInt, pieces[2])
    denominator != 0 ||
        error("number-field coefficient has zero denominator")
    q = Nemo.QQ(parse(BigInt, pieces[1]), denominator)
    _qq_text(q) == value ||
        error("number-field coefficient is not canonical")
    q
end

function _descriptor_int(value, label::String)
    value isa Integer && !(value isa Bool) ||
        error(label * " is not an exact integer")
    try
        Int(value)
    catch
        error(label * " is outside the addressable integer range")
    end
end

function _field_from_embedded_generator(
        root;
        minimal_polynomial = nothing,
        progress = nothing,
        unit_id = "field-generator",
        ordinal = 1,
        count = 1)
    polynomial = _observed_coefficient_minimal_polynomial(
        root, minimal_polynomial, progress,
        "COEFFICIENT_HOME_GENERATOR_MINIMAL_POLYNOMIAL", "FIELD_GENERATOR",
        unit_id, ordinal, count)
    polynomial = _monic_coefficient_field_polynomial(
        polynomial)
    field_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_NUMBER_FIELD_CONSTRUCTION",
        "FIELD_GENERATOR", unit_id, ordinal, count, "STARTED";
        message = "polynomial_degree=$(Nemo.degree(polynomial))")
    K, _ = Nemo.number_field(
        polynomial, "a"; cached = false)
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_NUMBER_FIELD_CONSTRUCTION",
        "FIELD_GENERATOR", unit_id, ordinal, count, "RETURNED";
        message =
            "field_degree=$(Nemo.degree(K)) " *
            "elapsed_ns=$(time_ns() - field_started)")
    K, root
end

"""Emit one verdict-inert coefficient-home stage to an optional observer.

The observer shares the exact six-field callback used by the surrounding
matrix-equivalence lane.  It is deliberately fail-open: observation failure
cannot alter field construction or any later scientific result.
"""
function _coefficient_home_progress(
        progress, phase, unit_kind, unit_id,
        ordinal::Int, count::Int, state; message = nothing)
    progress === nothing && return nothing
    try
        progress(
            String(phase), String(unit_kind), String(unit_id),
            ordinal, count, String(state); message = message)
    catch
        nothing
    end
    nothing
end

"""Classify coefficient values once, retaining first-occurrence order.

The old route recomputed a minimal polynomial before discovering that a value
was a duplicate. Matrix presentations commonly repeat a small exact alphabet
across thousands of coordinates, so that work dominated coefficient-home
startup. Exact QQBar equality now removes duplicates first. The aligned
non-rational values, degrees, and exact minimal polynomials retain
first-occurrence order; later route, containment, and preimage stages reuse
those call-local polynomial objects without changing field construction.
"""
function _classify_coefficient_values(values, progress, unit_id)
    input_values = collect(values)
    classification_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_VALUE_CLASSIFICATION", "VALUE_SET",
        unit_id, 1, 1, "STARTED";
        message = "input_values=$(length(input_values))")

    # Exact de-duplication is deliberately separated from algebraic-value
    # classification.  The former is cheap for the repeated matrix alphabets
    # seen in production; the latter calls `minpoly` and is the operation for
    # which per-unit observability is useful.
    deduplication_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_EXACT_DEDUPLICATION", "VALUE_SET",
        unit_id, 1, 1, "STARTED";
        message = "input_values=$(length(input_values))")
    unique_values = Nemo.QQBarFieldElem[]
    seen = Set{Nemo.QQBarFieldElem}()
    for value in input_values
        value in seen && continue
        push!(seen, value)
        push!(unique_values, value)
    end
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_EXACT_DEDUPLICATION", "VALUE_SET",
        unit_id, 1, 1, "RETURNED";
        message =
            "distinct_values=$(length(unique_values)) " *
            "elapsed_ns=$(time_ns() - deduplication_started)")

    ordered = Nemo.QQBarFieldElem[]
    degrees = Int[]
    minimal_polynomials = Any[]
    unique_count = length(unique_values)
    Zx, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    for (ordinal, value) in enumerate(unique_values)
        value_id = unit_id * "-value-" * lpad(string(ordinal), 8, '0')
        value_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_UNIQUE_VALUE_CLASSIFICATION",
            "UNIQUE_VALUE", value_id, ordinal, unique_count, "STARTED")
        disposition = "zero"
        degree = nothing
        if !iszero(value)
            minimal_polynomial = Nemo.minpoly(Zx, value)
            degree = Int(Nemo.degree(minimal_polynomial))
            if degree == 1
                disposition = "rational"
            else
                disposition = "nonrational"
                push!(ordered, value)
                push!(degrees, degree)
                push!(minimal_polynomials, minimal_polynomial)
            end
        end
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_UNIQUE_VALUE_CLASSIFICATION",
            "UNIQUE_VALUE", value_id, ordinal, unique_count, "RETURNED";
            message =
                "disposition=$disposition" *
                (degree === nothing ? "" : " minpoly_degree=$degree") *
                " elapsed_ns=$(time_ns() - value_started)")
    end
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_VALUE_CLASSIFICATION", "VALUE_SET",
        unit_id, 1, 1, "RETURNED";
        message =
            "distinct_values=$(length(unique_values)) " *
            "nonrational_unique=$(length(ordered)) " *
            "elapsed_ns=$(time_ns() - classification_started)")
    (
        values = ordered,
        degrees = degrees,
        minimal_polynomials = minimal_polynomials,
    )
end

"""Construct the exact embedded number field generated by `values`.

Starting from one embedded generator, merge a value outside the current field
with primitive candidates `a + c*b`, `c = 1,-1,2,-2,...`.  The primitive
element theorem guarantees that only finitely many rational `c` are bad.  A
candidate is accepted only after exact factorization plus QQBar equality proves
that it contains both the old generator and the new value.  There is
deliberately no finite coefficient-search bound: an operational interruption
is unresolved and never narrows the coefficient-field quantifier.
"""
function primitive_coefficient_home(values; progress = nothing)
    classified = _classify_coefficient_values(
        values, progress, "primitive-input")
    _primitive_coefficient_home_ordered(
        classified.values, classified.minimal_polynomials;
        progress = progress)
end

function _primitive_coefficient_home_ordered(
        ordered, minimal_polynomials; progress = nothing)
    length(ordered) == length(minimal_polynomials) ||
        error("primitive coefficient inputs lost minimal-polynomial bindings")
    isempty(ordered) &&
        return CoefficientHome(
            "QQ", nothing, nothing,
            Dict{Nemo.QQBarFieldElem,Any}(), "QQ")

    initial_field_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_PRIMITIVE_INITIAL_FIELD", "FIELD",
        "primitive-initial", 1, 1, "STARTED")
    K, root = _field_from_embedded_generator(
        first(ordered);
        minimal_polynomial = first(minimal_polynomials),
        progress = progress,
        unit_id = "primitive-initial",
        ordinal = 1,
        count = 1)
    root_minimal_polynomial = Nemo.defining_polynomial(K)
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_PRIMITIVE_INITIAL_FIELD", "FIELD",
        "primitive-initial", 1, 1, "RETURNED";
        message =
            "degree=$(Nemo.degree(K)) " *
            "elapsed_ns=$(time_ns() - initial_field_started)")
    merge_count = length(ordered) - 1
    for merge_ordinal in 1:merge_count
        value_index = merge_ordinal + 1
        value = ordered[value_index]
        value_minimal_polynomial = minimal_polynomials[value_index]
        unit_id = "primitive-merge-" *
            lpad(string(merge_ordinal), 8, '0')
        merge_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_PRIMITIVE_MERGE", "FIELD_VALUE",
            unit_id, merge_ordinal, merge_count, "STARTED";
            message = "current_degree=$(Nemo.degree(K))")
        containment_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_PRIMITIVE_CONTAINMENT", "FIELD_VALUE",
            unit_id, merge_ordinal, merge_count, "STARTED";
            message = "current_degree=$(Nemo.degree(K))")
        contained = _value_in_embedded_field(
            value, K, root;
            minimal_polynomial = value_minimal_polynomial,
            progress = progress,
            unit_id = unit_id * "-containment",
            ordinal = merge_ordinal,
            count = merge_count) !== nothing
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_PRIMITIVE_CONTAINMENT", "FIELD_VALUE",
            unit_id, merge_ordinal, merge_count, "RETURNED";
            message =
                "contained=$contained " *
                "elapsed_ns=$(time_ns() - containment_started)")
        if contained
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_PRIMITIVE_MERGE", "FIELD_VALUE",
                unit_id, merge_ordinal, merge_count, "RETURNED";
                message =
                    "already_contained=true degree=$(Nemo.degree(K)) " *
                    "elapsed_ns=$(time_ns() - merge_started)")
            continue
        end
        coefficient = 1
        attempt = 0
        while true
            attempt += 1
            attempt_started = time_ns()
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_PRIMITIVE_MERGE", "FIELD_VALUE",
                unit_id, merge_ordinal, merge_count, "OBSERVED";
                message =
                    "candidate_attempt=$attempt candidate_state=STARTED " *
                    "coefficient=$coefficient")
            candidate_unit_id = unit_id * "-candidate-" *
                lpad(string(attempt), 8, '0')
            scaling_started = time_ns()
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_PRIMITIVE_CANDIDATE_SCALING",
                "FIELD_VALUE", candidate_unit_id,
                merge_ordinal, merge_count, "STARTED";
                message = "coefficient=$coefficient")
            scaled_value = coefficient * value
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_PRIMITIVE_CANDIDATE_SCALING",
                "FIELD_VALUE", candidate_unit_id,
                merge_ordinal, merge_count, "RETURNED";
                message =
                    "coefficient=$coefficient " *
                    "elapsed_ns=$(time_ns() - scaling_started)")
            addition_started = time_ns()
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_PRIMITIVE_CANDIDATE_ADDITION",
                "FIELD_VALUE", candidate_unit_id,
                merge_ordinal, merge_count, "STARTED";
                message =
                    "current_degree=$(Nemo.degree(K)) " *
                    "value_degree=$(Nemo.degree(value_minimal_polynomial))")
            candidate_root = root + scaled_value
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_PRIMITIVE_CANDIDATE_ADDITION",
                "FIELD_VALUE", candidate_unit_id,
                merge_ordinal, merge_count, "RETURNED";
                message =
                    "elapsed_ns=$(time_ns() - addition_started)")
            candidate_field, _ =
                _field_from_embedded_generator(
                    candidate_root;
                    progress = progress,
                    unit_id = candidate_unit_id,
                    ordinal = merge_ordinal,
                    count = merge_count)
            contains_root = _value_in_embedded_field(
                root, candidate_field, candidate_root;
                minimal_polynomial = root_minimal_polynomial,
                progress = progress,
                unit_id = candidate_unit_id * "-current-root",
                ordinal = merge_ordinal,
                count = merge_count) !== nothing
            contains_value = contains_root &&
                _value_in_embedded_field(
                    value, candidate_field, candidate_root;
                    minimal_polynomial = value_minimal_polynomial,
                    progress = progress,
                    unit_id = candidate_unit_id * "-new-value",
                    ordinal = merge_ordinal,
                    count = merge_count) !== nothing
            accepted = contains_root && contains_value
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_PRIMITIVE_MERGE", "FIELD_VALUE",
                unit_id, merge_ordinal, merge_count, "OBSERVED";
                message =
                    "candidate_attempt=$attempt candidate_state=RETURNED " *
                    "coefficient=$coefficient accepted=$accepted " *
                    "candidate_degree=$(Nemo.degree(candidate_field)) " *
                    "elapsed_ns=$(time_ns() - attempt_started)")
            if accepted
                K = candidate_field
                root = candidate_root
                root_minimal_polynomial = Nemo.defining_polynomial(K)
                break
            end
            coefficient =
                coefficient > 0 ? -coefficient :
                1 - coefficient
        end
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_PRIMITIVE_MERGE", "FIELD_VALUE",
            unit_id, merge_ordinal, merge_count, "RETURNED";
            message =
                "already_contained=false candidate_attempts=$attempt " *
                "degree=$(Nemo.degree(K)) " *
                "elapsed_ns=$(time_ns() - merge_started)")
    end

    val2field = Dict{Nemo.QQBarFieldElem,Any}()
    for (ordinal, (value, minimal_polynomial)) in enumerate(zip(
            ordered, minimal_polynomials))
        unit_id = "primitive-preimage-" * lpad(string(ordinal), 8, '0')
        preimage_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_PRIMITIVE_PREIMAGE", "FIELD_VALUE",
            unit_id, ordinal, length(ordered), "STARTED";
            message = "field_degree=$(Nemo.degree(K))")
        preimage = _value_in_embedded_field(
            value, K, root;
            minimal_polynomial = minimal_polynomial,
            progress = progress,
            unit_id = unit_id,
            ordinal = ordinal,
            count = length(ordered))
        preimage === nothing &&
            error("primitive coefficient field lost an input value")
        val2field[value] = preimage
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_PRIMITIVE_PREIMAGE", "FIELD_VALUE",
            unit_id, ordinal, length(ordered), "RETURNED";
            message = "elapsed_ns=$(time_ns() - preimage_started)")
    end
    descriptor_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_DESCRIPTOR", "FIELD",
        "primitive-descriptor", 1, 1, "STARTED";
        message = "field_degree=$(Nemo.degree(K))")
    descriptor = _embedded_field_descriptor(K, root)
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_DESCRIPTOR", "FIELD",
        "primitive-descriptor", 1, 1, "RETURNED";
        message =
            "field_degree=$(Nemo.degree(K)) " *
            "elapsed_ns=$(time_ns() - descriptor_started)")
    CoefficientHome(
        "embedded_primitive@v1", K, root,
        val2field, descriptor)
end

# This is an operational refinement starting point, not a mathematical search
# bound.  Certified ball comparisons double the precision until exactly one
# member of the complete finite root set overlaps.
const COEFFICIENT_HOME_CERTIFIED_INITIAL_PRECISION_BITS = 64
const COEFFICIENT_HOME_ROOT_ISOLATION_RETRY_PREFIX =
    "unable to isolate all roots"
const COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE =
    "embedded_relative_candidate@v1"

function _next_coefficient_home_precision(precision::Int)
    precision > 0 ||
        error("coefficient-field embedding precision is not positive")
    precision <= div(typemax(Int), 2) ||
        error("coefficient-field embedding precision overflowed")
    2 * precision
end

"""Select one member of a complete finite set by rigorous unique overlap.

Both target and candidate callbacks return certified Acb enclosures at the
requested precision.  Multiple overlaps trigger precision refinement; zero
overlaps violate the caller's exact-root invariant and fail closed.
"""
function _certified_unique_overlap(
        candidates, target_at_precision, candidate_at_precision;
        progress = nothing,
        phase,
        unit_kind,
        unit_id,
        ordinal = 1,
        count = 1,
        start_message = nothing,
        zero_match_error)
    isempty(candidates) && error(zero_match_error)
    started = time_ns()
    _coefficient_home_progress(
        progress, phase, unit_kind,
        unit_id, ordinal, count, "STARTED";
        message = start_message)
    precision = COEFFICIENT_HOME_CERTIFIED_INITIAL_PRECISION_BITS
    while true
        target = target_at_precision(precision)
        matches = Any[]
        for candidate in candidates
            image = candidate_at_precision(candidate, precision)
            Nemo.overlaps(image, target) && push!(matches, candidate)
        end
        if length(matches) == 1
            _coefficient_home_progress(
                progress, phase, unit_kind,
                unit_id, ordinal, count, "RETURNED";
                message =
                    "precision_bits=$precision " *
                    "elapsed_ns=$(time_ns() - started)")
            return only(matches)
        end
        isempty(matches) && error(zero_match_error)
        _coefficient_home_progress(
            progress, phase, unit_kind,
            unit_id, ordinal, count, "OBSERVED";
            message =
                "precision_bits=$precision " *
                "overlapping_candidates=$(length(matches)) refinement=RETRY")
        precision = _next_coefficient_home_precision(precision)
    end
end

"""Isolate every root of `factor` under one certified base-field embedding.

The coefficient balls and returned root balls are rigorous Acb enclosures.
`factor` is an exact irreducible factor of a characteristic-zero minimal
polynomial, hence squarefree.  Failure to isolate at this working precision is
operational only; the caller retries at doubled precision.
"""
function _factor_root_balls_under_embedding(
        factor, embedding, precision::Int)
    work_precision = _next_coefficient_home_precision(precision)
    CC = Nemo.AcbField(work_precision; cached = false)
    CCx, _ = Nemo.polynomial_ring(
        CC, "coefficient_root"; cached = false)
    polynomial = CCx([
        CC(embedding(Nemo.coeff(factor, i), work_precision))
        for i in 0:Nemo.degree(factor)])
    Nemo.roots(
        polynomial;
        target = precision,
        initial_prec = work_precision)
end

"""Select the unique exact factor containing `value` under `embedding`.

This is not a numerical guess.  The complete exact factorization is scanned,
all roots are enclosed rigorously, and precision grows until exactly one root
ball overlaps the exact QQBar value's enclosure.  Distinct factors are
coprime and the original characteristic-zero minimal polynomial is separable,
so that unique overlap identifies one exact factor.  No finite precision is a
scientific cutoff.
"""
function _certified_embedded_factor(
        value, embedding, factorization;
        progress = nothing,
        unit_id = "relative-factor",
        ordinal = 1,
        count = 1)
    factors = collect(factorization)
    isempty(factors) &&
        error("coefficient-field factorization returned no factors")
    started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_CERTIFIED_FACTOR_SELECTION",
        "FIELD_VALUE", unit_id, ordinal, count, "STARTED";
        message = "factor_count=$(length(factors))")
    precision = COEFFICIENT_HOME_CERTIFIED_INITIAL_PRECISION_BITS
    while true
        target_field = Nemo.AcbField(precision; cached = false)
        target = target_field(value)
        matches = Tuple{Any,Int}[]
        roots_examined = 0
        isolation_retry = false
        for (factor_ordinal, (factor, _)) in enumerate(factors)
            isolation_unit_id = unit_id * "-factor-" *
                lpad(string(factor_ordinal), 8, '0')
            isolation_started = time_ns()
            _coefficient_home_progress(
                progress,
                "COEFFICIENT_HOME_CERTIFIED_FACTOR_ROOT_ISOLATION",
                "FIELD_FACTOR", isolation_unit_id,
                factor_ordinal, length(factors), "STARTED";
                message =
                    "precision_bits=$precision " *
                    "factor_degree=$(Nemo.degree(factor))")
            roots = try
                _factor_root_balls_under_embedding(
                    factor, embedding, precision)
            catch err
                retryable = err isa ErrorException && occursin(
                    COEFFICIENT_HOME_ROOT_ISOLATION_RETRY_PREFIX,
                    err.msg)
                retryable || rethrow(err)
                isolation_retry = true
                _coefficient_home_progress(
                    progress,
                    "COEFFICIENT_HOME_CERTIFIED_FACTOR_ROOT_ISOLATION",
                    "FIELD_FACTOR", isolation_unit_id,
                    factor_ordinal, length(factors), "OBSERVED";
                    message =
                        "precision_bits=$precision " *
                        "root_isolation=RETRY " *
                        "elapsed_ns=$(time_ns() - isolation_started)")
                Any[]
            end
            isolation_retry && break
            _coefficient_home_progress(
                progress,
                "COEFFICIENT_HOME_CERTIFIED_FACTOR_ROOT_ISOLATION",
                "FIELD_FACTOR", isolation_unit_id,
                factor_ordinal, length(factors), "RETURNED";
                message =
                    "precision_bits=$precision " *
                    "root_count=$(length(roots)) " *
                    "elapsed_ns=$(time_ns() - isolation_started)")
            for (root_index, root_ball) in enumerate(roots)
                roots_examined += 1
                Nemo.overlaps(target, root_ball) &&
                    push!(matches, (factor, root_index))
            end
        end
        if isolation_retry
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_CERTIFIED_FACTOR_SELECTION",
                "FIELD_VALUE", unit_id, ordinal, count, "OBSERVED";
                message =
                    "precision_bits=$precision " *
                    "root_isolation=RETRY")
            precision = _next_coefficient_home_precision(precision)
            continue
        end
        if length(matches) == 1
            factor, root_index = only(matches)
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_CERTIFIED_FACTOR_SELECTION",
                "FIELD_VALUE", unit_id, ordinal, count, "RETURNED";
                message =
                    "precision_bits=$precision " *
                    "roots_examined=$roots_examined " *
                    "factor_degree=$(Nemo.degree(factor)) " *
                    "factor_root_index=$root_index " *
                    "elapsed_ns=$(time_ns() - started)")
            return factor
        end
        isempty(matches) &&
            error("no exact coefficient-field factor matches the pinned embedding")
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_CERTIFIED_FACTOR_SELECTION",
            "FIELD_VALUE", unit_id, ordinal, count, "OBSERVED";
            message =
                "precision_bits=$precision " *
                "overlapping_roots=$(length(matches)) refinement=RETRY")
        precision = _next_coefficient_home_precision(precision)
    end
end

"""Select one absolute number-field embedding by certified unique overlap."""
function _certified_absolute_embedding(
        K, target_at_precision;
        progress = nothing,
        phase = "COEFFICIENT_HOME_CERTIFIED_ABSOLUTE_EMBEDDING",
        unit_id = "absolute-embedding",
        ordinal = 1,
        count = 1)
    enumeration_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_ABSOLUTE_EMBEDDING_ENUMERATION",
        "FIELD", unit_id, ordinal, count, "STARTED";
        message = "field_degree=$(Nemo.degree(K))")
    embeddings = Hecke.complex_embeddings(K)
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_ABSOLUTE_EMBEDDING_ENUMERATION",
        "FIELD", unit_id, ordinal, count, "RETURNED";
        message =
            "embedding_count=$(length(embeddings)) " *
            "elapsed_ns=$(time_ns() - enumeration_started)")
    generator = Nemo.gen(K)
    _certified_unique_overlap(
        embeddings,
        target_at_precision,
        (embedding, precision) -> embedding(generator, precision);
        progress = progress,
        phase = phase,
        unit_kind = "FIELD_EMBEDDING",
        unit_id = unit_id,
        ordinal = ordinal,
        count = count,
        start_message =
            "field_degree=$(Nemo.degree(K)) " *
            "embedding_count=$(length(embeddings))",
        zero_match_error =
            "no absolute field embedding matches the certified target")
end

"""Evaluate one relative-field element in rigorous complex balls.

`base_embedding` fixes the old absolute field and `new_value` fixes the
relative generator.  Horner evaluation controls enclosure growth without
changing the represented exact algebraic number.
"""
function _relative_element_ball(
        element, base_embedding, new_value, precision::Int)
    CC = Nemo.AcbField(precision; cached = false)
    generator_ball = CC(new_value)
    relative_field = Nemo.parent(element)
    result = CC(0)
    for i in (Nemo.degree(relative_field) - 1):-1:0
        result *= generator_ball
        result += CC(base_embedding(Nemo.coeff(element, i), precision))
    end
    result
end

"""Return the exact QQBar root and complete root set for one Hecke embedding.

The complete exact root set is enumerated only here, after all relative-field
merges.  Unique overlap with the Hecke embedding's rigorous enclosure selects
an existing exact QQBar root; it never constructs a primitive root by QQBar
binary arithmetic.
"""
function _exact_root_from_certified_embedding(
        K, embedding;
        progress = nothing,
        unit_id = "relative-final-root")
    polynomial = _monic_coefficient_field_polynomial(
        Nemo.defining_polynomial(K))
    enumeration_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_EXACT_ROOT_ENUMERATION", "FIELD",
        unit_id, 1, 1, "STARTED";
        message = "field_degree=$(Nemo.degree(K))")
    roots = unique(Nemo.roots(QQBAR, polynomial))
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_EXACT_ROOT_ENUMERATION", "FIELD",
        unit_id, 1, 1, "RETURNED";
        message =
            "root_count=$(length(roots)) " *
            "elapsed_ns=$(time_ns() - enumeration_started)")
    length(roots) == Nemo.degree(K) ||
        error("exact coefficient-field root enumeration is incomplete")

    generator = Nemo.gen(K)
    root = _certified_unique_overlap(
        roots,
        precision -> embedding(generator, precision),
        (candidate, precision) -> Nemo.AcbField(
            precision; cached = false)(candidate);
        progress = progress,
        phase = "COEFFICIENT_HOME_CERTIFIED_ROOT_SELECTION",
        unit_kind = "FIELD",
        unit_id = unit_id,
        start_message = "root_count=$(length(roots))",
        zero_match_error =
            "certified coefficient-field embedding names no exact root")
    root, roots
end

"""Experimental exact coefficient-home candidate using relative extensions.

This function is deliberately not selected by `coefficient_home`.  It is a
differential candidate for the observed QQBar primitive-sum bottleneck.  At
each value it factors the exact minimal polynomial over the current field,
selects the unique embedded factor with certified Acb enclosures, constructs
that relative extension, converts it exactly to an absolute simple field, and
transports every retained coordinate through the exact isomorphism.  It
enumerates an exact QQBar primitive root only once at the end.

Every returned coordinate is exact number-field arithmetic.  Ball arithmetic
only selects among complete finite exact root sets by unique rigorous overlap;
it never decides an approximate equality or a scientific verdict.
"""
function _relative_coefficient_home(values; progress = nothing)
    classified = _classify_coefficient_values(
        values, progress, "relative-input")
    _relative_coefficient_home_ordered(
        classified.values, classified.minimal_polynomials;
        progress = progress)
end

function _relative_coefficient_home_ordered(
        ordered, minimal_polynomials; progress = nothing)
    length(ordered) == length(minimal_polynomials) ||
        error("relative coefficient inputs lost minimal-polynomial bindings")
    isempty(ordered) &&
        return CoefficientHome(
            "QQ", nothing, nothing,
            Dict{Nemo.QQBarFieldElem,Any}(), "QQ")

    K, _ = _field_from_embedded_generator(
        first(ordered);
        minimal_polynomial = first(minimal_polynomials),
        progress = progress,
        unit_id = "relative-initial",
        ordinal = 1,
        count = 1)
    first_value = first(ordered)
    embedding = _certified_absolute_embedding(
        K,
        precision -> Nemo.AcbField(
            precision; cached = false)(first_value);
        progress = progress,
        phase = "COEFFICIENT_HOME_RELATIVE_INITIAL_EMBEDDING",
        unit_id = "relative-initial")
    val2field = Dict{Nemo.QQBarFieldElem,Any}(
        first_value => Nemo.gen(K))

    merge_count = length(ordered) - 1
    for merge_ordinal in 1:merge_count
        value_index = merge_ordinal + 1
        value = ordered[value_index]
        minimal_polynomial = minimal_polynomials[value_index]
        unit_id = "relative-merge-" *
            lpad(string(merge_ordinal), 8, '0')
        merge_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_RELATIVE_MERGE", "FIELD_VALUE",
            unit_id, merge_ordinal, merge_count, "STARTED";
            message = "current_degree=$(Nemo.degree(K))")

        factorization = _observed_field_factorization(
            K, minimal_polynomial;
            progress = progress,
            unit_id = unit_id,
            ordinal = merge_ordinal,
            count = merge_count)
        factor = _certified_embedded_factor(
            value, embedding, factorization;
            progress = progress,
            unit_id = unit_id,
            ordinal = merge_ordinal,
            count = merge_count)
        factor_degree = Nemo.degree(factor)
        if factor_degree == 1
            val2field[value] = Nemo.divexact(
                -Nemo.coeff(factor, 0),
                Nemo.coeff(factor, 1))
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_RELATIVE_MERGE", "FIELD_VALUE",
                unit_id, merge_ordinal, merge_count, "RETURNED";
                message =
                    "already_contained=true degree=$(Nemo.degree(K)) " *
                    "elapsed_ns=$(time_ns() - merge_started)")
            continue
        end

        relative_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_RELATIVE_EXTENSION", "FIELD_VALUE",
            unit_id, merge_ordinal, merge_count, "STARTED";
            message =
                "base_degree=$(Nemo.degree(K)) " *
                "relative_degree=$factor_degree")
        relative_field, relative_generator = Nemo.number_field(
            factor, "b"; cached = false, check = false)
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_RELATIVE_EXTENSION", "FIELD_VALUE",
            unit_id, merge_ordinal, merge_count, "RETURNED";
            message = "elapsed_ns=$(time_ns() - relative_started)")

        absolute_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_RELATIVE_ABSOLUTIZATION", "FIELD",
            unit_id, merge_ordinal, merge_count, "STARTED";
            message =
                "base_degree=$(Nemo.degree(K)) " *
                "relative_degree=$factor_degree")
        absolute_field, absolute_to_relative =
            Hecke.absolute_simple_field(
                relative_field; cached = false, simplify = false)
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_RELATIVE_ABSOLUTIZATION", "FIELD",
            unit_id, merge_ordinal, merge_count, "RETURNED";
            message =
                "absolute_degree=$(Nemo.degree(absolute_field)) " *
                "elapsed_ns=$(time_ns() - absolute_started)")

        primitive_image = absolute_to_relative(
            Nemo.gen(absolute_field))
        old_embedding = embedding
        embedding = _certified_absolute_embedding(
            absolute_field,
            precision -> _relative_element_ball(
                primitive_image, old_embedding, value, precision);
            progress = progress,
            phase = "COEFFICIENT_HOME_RELATIVE_EMBEDDING",
            unit_id = unit_id,
            ordinal = merge_ordinal,
            count = merge_count)

        transport_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_RELATIVE_COORDINATE_TRANSPORT",
            "FIELD", unit_id, merge_ordinal, merge_count, "STARTED";
            message = "coordinate_count=$(length(val2field) + 1)")
        transported = Dict{Nemo.QQBarFieldElem,Any}()
        for (old_value, coordinate) in val2field
            transported[old_value] = Hecke.preimage(
                absolute_to_relative,
                relative_field(coordinate))
        end
        transported[value] = Hecke.preimage(
            absolute_to_relative, relative_generator)
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_RELATIVE_COORDINATE_TRANSPORT",
            "FIELD", unit_id, merge_ordinal, merge_count, "RETURNED";
            message =
                "coordinate_count=$(length(transported)) " *
                "elapsed_ns=$(time_ns() - transport_started)")

        K = absolute_field
        val2field = transported
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_RELATIVE_MERGE", "FIELD_VALUE",
            unit_id, merge_ordinal, merge_count, "RETURNED";
            message =
                "already_contained=false relative_degree=$factor_degree " *
                "degree=$(Nemo.degree(K)) " *
                "elapsed_ns=$(time_ns() - merge_started)")
    end

    root, enumerated_roots = _exact_root_from_certified_embedding(
        K, embedding; progress = progress)
    descriptor_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_DESCRIPTOR", "FIELD",
        "relative-descriptor", 1, 1, "STARTED";
        message = "field_degree=$(Nemo.degree(K))")
    descriptor = _embedded_field_descriptor(
        K, root; enumerated_roots = enumerated_roots)
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_DESCRIPTOR", "FIELD",
        "relative-descriptor", 1, 1, "RETURNED";
        message =
            "field_degree=$(Nemo.degree(K)) " *
            "elapsed_ns=$(time_ns() - descriptor_started)")
    CoefficientHome(
        COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE, K, root,
        val2field, descriptor)
end

"""Exactly express every non-rational value in ONE cyclotomic field Q(zeta_N):
search `N <= max_conductor`
(euler_phi-compatible), and for each value pick the root of its minpoly inside Q(zeta_N) that equals
the value EXACTLY in QQBar under the fixed embedding zeta_N -> root_of_unity(QQBAR, N).  Returns
`(conductor, K, zqbar, val2K)` with `K === nothing` when everything is rational,
or `nothing` when some value is not embedded within the searched conductor
range. `nothing` does not prove non-cyclotomicity:
the value may have conductor above `max_conductor`, or it may require the
general embedded-number-field tier 2."""
function cyclotomic_home(vals; max_conductor = 60, progress = nothing)
    max_conductor isa Integer &&
        !(max_conductor isa Bool) &&
        max_conductor >= 1 ||
        error("cyclotomic route maximum conductor must be a positive integer")
    classified = _classify_coefficient_values(
        vals, progress, "cyclotomic-input")
    _cyclotomic_home_ordered(
        classified.values,
        classified.degrees,
        classified.minimal_polynomials;
        max_conductor = max_conductor,
        progress = progress)
end

function _cyclotomic_home_ordered(
        nonrat, degs, minimal_polynomials;
        max_conductor, progress = nothing)
    length(nonrat) == length(degs) == length(minimal_polynomials) ||
        error("cyclotomic coefficient inputs lost minimal-polynomial bindings")
    isempty(nonrat) && return (1, nothing, nothing, Dict{Nemo.QQBarFieldElem,Any}())
    conductor_count = max(max_conductor - 2, 1)
    for conductor in 3:max_conductor
        phi = Int(Nemo.euler_phi(Nemo.ZZ(conductor)))
        all(d -> phi % d == 0, degs) || continue
        conductor_ordinal = conductor - 2
        conductor_id = "conductor-" * lpad(string(conductor), 6, '0')
        conductor_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_CYCLOTOMIC_CONDUCTOR", "CONDUCTOR",
            conductor_id, conductor_ordinal, conductor_count, "STARTED";
            message =
                "conductor=$conductor phi=$phi " *
                "nonrational_values=$(length(nonrat))")
        K, _ = Nemo.cyclotomic_field(conductor)
        zq = Nemo.root_of_unity(QQBAR, conductor)
        k2q(c) = _embedded_value(K, zq, c)
        val2K = Dict{Nemo.QQBarFieldElem,Any}()
        ok = true
        tested = 0
        for (value_ordinal, v) in enumerate(nonrat)
            tested = value_ordinal
            value_id = conductor_id * "-value-" *
                lpad(string(value_ordinal), 8, '0')
            value_started = time_ns()
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_CYCLOTOMIC_VALUE", "FIELD_VALUE",
                value_id, value_ordinal, length(nonrat), "STARTED";
                message =
                    "conductor=$conductor minpoly_degree=$(degs[value_ordinal])")
            hit = _linear_preimage_from_minimal_polynomial(
                v, K, minimal_polynomials[value_ordinal], k2q;
                progress = progress,
                unit_id = value_id,
                ordinal = value_ordinal,
                count = length(nonrat))
            _coefficient_home_progress(
                progress, "COEFFICIENT_HOME_CYCLOTOMIC_VALUE", "FIELD_VALUE",
                value_id, value_ordinal, length(nonrat), "RETURNED";
                message =
                    "conductor=$conductor matched=$(hit !== nothing) " *
                    "elapsed_ns=$(time_ns() - value_started)")
            hit === nothing && (ok = false; break)
            val2K[v] = hit
        end
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_CYCLOTOMIC_CONDUCTOR", "CONDUCTOR",
            conductor_id, conductor_ordinal, conductor_count, "RETURNED";
            message =
                "conductor=$conductor matched_all=$ok tested=$tested " *
                "elapsed_ns=$(time_ns() - conductor_started)")
        ok && return (conductor, K, zq, val2K)
    end
    nothing
end

"""Build one exact coefficient home for the displayed F-values.

The finite cyclotomic conductor search is a routing preference only.  A miss
falls through to the general embedded primitive-field constructor and has no
negative or incompleteness meaning.
"""
function coefficient_home(
        values;
        cyclotomic_route_max_conductor = 60,
        progress = nothing)
    cyclotomic_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_ROUTE", "ROUTE",
        "cyclotomic", 1, 1, "STARTED";
        message =
            "maximum_conductor=$cyclotomic_route_max_conductor")
    classified = _classify_coefficient_values(
        values, progress, "coefficient-input")
    cyclotomic = _cyclotomic_home_ordered(
        classified.values,
        classified.degrees,
        classified.minimal_polynomials;
        max_conductor = cyclotomic_route_max_conductor,
        progress = progress)
    if cyclotomic !== nothing
        conductor, K, root, val2field = cyclotomic
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_ROUTE", "ROUTE",
            "cyclotomic", 1, 1, "RETURNED";
            message =
                "matched=true conductor=$conductor route=" *
                (K === nothing ? "QQ" : "cyclotomic@v1") *
                " elapsed_ns=$(time_ns() - cyclotomic_started)")
        return CoefficientHome(
            K === nothing ? "QQ" : "cyclotomic@v1",
            K, root, val2field,
            K === nothing ? "QQ" :
            Dict{String,Any}(
                "cyclotomic" => conductor))
    end
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_ROUTE", "ROUTE",
        "cyclotomic", 1, 1, "RETURNED";
        message =
            "matched=false " *
            "elapsed_ns=$(time_ns() - cyclotomic_started)")
    primitive_started = time_ns()
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_ROUTE", "ROUTE",
        "embedded-primitive", 1, 1, "STARTED")
    home = _primitive_coefficient_home_ordered(
        classified.values, classified.minimal_polynomials;
        progress = progress)
    _coefficient_home_progress(
        progress, "COEFFICIENT_HOME_ROUTE", "ROUTE",
        "embedded-primitive", 1, 1, "RETURNED";
        message =
            "route=$(home.route) " *
            "elapsed_ns=$(time_ns() - primitive_started)")
    home
end

"""Reconstruct a declared exact coefficient field and prove that it contains
every non-rational input value under the declared embedding.

This is the witness-side route: the field representation is certificate data,
while exact QQBar equality re-establishes every input coercion.  Consequently
replay is independent of the emitter's cyclotomic routing threshold.
"""
function coefficient_home_from_descriptor(
        values, descriptor; progress = nothing)
    # Descriptor replay consumes the same exact non-rational alphabet as
    # construction.  Share its exact de-duplication/classification path so a
    # witness replay cannot reintroduce one `minpoly` call per matrix
    # coordinate.
    classified = _classify_coefficient_values(
        values, progress, "descriptor-input")
    Zx, x = Nemo.polynomial_ring(Nemo.QQ, "t")
    if descriptor == "QQ"
        isempty(classified.values) ||
            error("QQ coefficient descriptor omits a non-rational input")
        return CoefficientHome(
            "QQ", nothing, nothing,
            Dict{Nemo.QQBarFieldElem,Any}(), "QQ")
    end
    descriptor isa AbstractDict ||
        error("coefficient-field descriptor is malformed")

    K = nothing
    root = nothing
    route = ""
    canonical = nothing
    if Set(String.(keys(descriptor))) ==
       Set(["cyclotomic"])
        conductor = _descriptor_int(
            descriptor["cyclotomic"],
            "cyclotomic conductor")
        conductor >= 3 ||
            error("cyclotomic conductor is outside the declared format")
        K, _ = Nemo.cyclotomic_field(conductor)
        root = Nemo.root_of_unity(
            QQBAR, conductor)
        route = "cyclotomic@v1"
        canonical =
            Dict{String,Any}(
                "cyclotomic" => conductor)
    elseif Set(String.(keys(descriptor))) ==
           Set(["embedded_primitive"])
        primitive = descriptor["embedded_primitive"]
        primitive isa AbstractDict ||
            error("embedded coefficient-field descriptor is malformed")
        Set(String.(keys(primitive))) == Set([
            "schema", "minpoly", "degree",
            "root_order", "root_index"]) ||
            error("embedded coefficient-field descriptor has unknown or missing fields")
        String(primitive["schema"]) ==
            "embedded-number-field@v1" ||
            error("unsupported embedded-number-field schema")
        String(primitive["root_order"]) ==
            "calcium_root_order@v1" ||
            error("unsupported embedded-field root order")
        coefficients = primitive["minpoly"]
        coefficients isa Vector &&
            length(coefficients) >= 2 ||
            error("embedded field has no defining polynomial")
        polynomial = sum(
            _parse_qq_text(coefficients[i + 1]) * x^i
            for i in 0:(length(coefficients) - 1);
            init = zero(Zx))
        Nemo.degree(polynomial) ==
            length(coefficients) - 1 ||
            error("embedded field defining polynomial has a zero leading coefficient")
        Nemo.coeff(
            polynomial,
            Nemo.degree(polynomial)) == 1 ||
            error("embedded field defining polynomial is not monic")
        irreducibility_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_DESCRIPTOR_IRREDUCIBILITY",
            "FIELD", "descriptor-field", 1, 1, "STARTED";
            message = "polynomial_degree=$(Nemo.degree(polynomial))")
        irreducible = Nemo.is_irreducible(polynomial)
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_DESCRIPTOR_IRREDUCIBILITY",
            "FIELD", "descriptor-field", 1, 1, "RETURNED";
            message =
                "irreducible=$irreducible " *
                "elapsed_ns=$(time_ns() - irreducibility_started)")
        irreducible ||
            error("embedded field defining polynomial is reducible")
        declared_degree = _descriptor_int(
            primitive["degree"],
            "embedded field degree")
        declared_degree >= 1 ||
            error("embedded field degree is not positive")
        Nemo.degree(polynomial) ==
            declared_degree ||
            error("embedded field degree does not match its polynomial")
        field_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_DESCRIPTOR_FIELD_CONSTRUCTION",
            "FIELD", "descriptor-field", 1, 1, "STARTED";
            message = "field_degree=$declared_degree")
        K, _ = Nemo.number_field(
            polynomial, "a"; cached = false)
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_DESCRIPTOR_FIELD_CONSTRUCTION",
            "FIELD", "descriptor-field", 1, 1, "RETURNED";
            message =
                "field_degree=$(Nemo.degree(K)) " *
                "elapsed_ns=$(time_ns() - field_started)")
        Nemo.degree(K) == declared_degree ||
            error("embedded field degree does not match its descriptor")
        roots_started = time_ns()
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_DESCRIPTOR_ROOT_ENUMERATION",
            "FIELD", "descriptor-field", 1, 1, "STARTED";
            message = "field_degree=$declared_degree")
        roots = unique(Nemo.roots(QQBAR, polynomial))
        sort!(roots; lt = Nemo.is_less_root_order)
        _coefficient_home_progress(
            progress, "COEFFICIENT_HOME_DESCRIPTOR_ROOT_ENUMERATION",
            "FIELD", "descriptor-field", 1, 1, "RETURNED";
            message =
                "root_count=$(length(roots)) " *
                "elapsed_ns=$(time_ns() - roots_started)")
        length(roots) == declared_degree ||
            error("embedded field root enumeration is incomplete")
        root_index = _descriptor_int(
            primitive["root_index"],
            "embedded field root index")
        root_index in eachindex(roots) ||
            error("embedded field root index is out of range")
        root = roots[root_index]
        route = "embedded_primitive@v1"
        canonical =
            _embedded_field_descriptor(
                K, root; enumerated_roots = roots)
    else
        error("unsupported coefficient-field descriptor")
    end
    canonical == descriptor ||
        error("coefficient-field descriptor is not canonical")

    val2field = Dict{Nemo.QQBarFieldElem,Any}()
    value_count = length(classified.values)
    for (ordinal, (value, minimal_polynomial)) in enumerate(zip(
            classified.values, classified.minimal_polynomials))
        preimage = _value_in_embedded_field(
            value, K, root;
            minimal_polynomial = minimal_polynomial,
            progress = progress,
            unit_id = "descriptor-value-" * lpad(string(ordinal), 8, '0'),
            ordinal = ordinal,
            count = value_count)
        preimage === nothing &&
            error("declared coefficient field does not contain an input value")
        val2field[value] = preimage
    end
    CoefficientHome(
        route, K, root, val2field, canonical)
end

"""BACKEND-GENERIC hexagon generator builder (single source of truth, cf. `_pentagon_gens`): the
same body serves the Singular solve/emit path and the SparsePolys witness-replay path.  `co` embeds
a QQBar F-value as a backend constant; `vars` = r_1..r_m, s_1..s_m.  Returns the deduplicated
generator list (both hexagon chains in deterministic loop order + the R*S = 1 rows)."""
function _hexagon_gens(labels, unit, Nc, FK, rkeys, m, vars, Z, O, co)
    ridx = Dict(k => i for (i, k) in enumerate(rkeys))
    Rv(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : vars[ridx[(a, b, c)]]
    Sv(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : vars[m + ridx[(a, b, c)]]
    gens = typeof(Z)[]
    seen = Set{typeof(Z)}()
    function push_eq!(e)
        (!iszero(e) && !(e in seen)) || return
        push!(seen, e); push!(gens, e)
    end
    for a in labels, b in labels, c in labels, d in labels, e in labels
        Nc(e, b, d) || continue
        for g in labels
            Nc(a, g, d) || continue
            F0 = co(FK(a, c, b, d, e, g))
            rhs1 = Z; rhs2 = Z
            for f in labels
                fac = co(FK(c, a, b, d, e, f)) * co(FK(a, b, c, d, f, g))
                iszero(fac) && continue
                rhs1 += fac * Rv(c, f, d)
                rhs2 += fac * Sv(f, c, d)
            end
            push_eq!(Rv(c, a, e) * F0 * Rv(c, b, g) - rhs1)
            push_eq!(Sv(a, c, e) * F0 * Sv(b, c, g) - rhs2)
        end
    end
    for i in 1:m
        push!(gens, vars[i] * vars[m + i] - O)             # R * Rinv = 1
    end
    gens
end

"""Build the hexagon system for a certified F-table: variables r_1..r_m, s_1..s_m with R*S = 1
(nondegeneracy BUILT IN), coefficients in one exact home. Returns
(:trivial,) | (R, vars, gens, m, rkeys, rational_only, K, embedded_root, field_descriptor)."""
function _hexagon_system(
        labels, unit, Nd, Ftab;
        ordering = :lex,
        cyclotomic_route_max_conductor = 60)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, _, _, _ = Verify.fk_closure(labels, unit, Nc, Ftab)
    non = [x for x in labels if x != unit]
    rkeys = NTuple{3,String}[]
    for a in non, b in non, c in labels
        Nc(a, b, c) && push!(rkeys, (a, b, c))
    end
    m = length(rkeys)
    m == 0 && return (:trivial,)
    field_values = [
        Ftab[key] for key in sort!(collect(keys(Ftab)))]
    home = coefficient_home(
        field_values;
        cyclotomic_route_max_conductor =
            cyclotomic_route_max_conductor)
    K = home.field
    embedded_root = home.embedding_root
    val2K = home.val2field
    rational_only = (K === nothing)
    SR = rational_only ? Singular.QQ : Singular.CoefficientRing(K)
    R, vars = Singular.polynomial_ring(SR, vcat(["r$i" for i in 1:m], ["s$i" for i in 1:m]);
                                       ordering = ordering)
    O = one(R); Z = zero(R)
    Zx, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    cocache = Dict{Nemo.QQBarFieldElem,Any}()
    function co(v)                                         # QQBar F-value -> a constant of R
        iszero(v) && return Z
        get!(cocache, v) do
            mp = Nemo.minpoly(Zx, v)
            if Nemo.degree(mp) == 1
                q = Nemo.divexact(-Nemo.coeff(mp, 0), Nemo.coeff(mp, 1))
                return rational_only ? Singular.QQ(Rational{BigInt}(q)) * O : SR(K(q)) * O
            end
            SR(val2K[v]) * O
        end
    end
    gens = _hexagon_gens(labels, unit, Nc, FK, rkeys, m, vars, Z, O, co)
    (
        R, vars, gens, m, rkeys, rational_only, K,
        embedded_root, home.descriptor)
end

"""Extract every point of a complete exact refinement-character system.

This is an untrusted producer. It uses a Smith transformation to diagonalize
the full integer character matrix, enumerates every exact QQBar root of the
diagonal equations, and maps the points back through the unimodular variable
transformation. `Verify.verify_refinement_character_solution_list` then
independently recomputes the relation lattice, Smith index, every equation,
distinctness, and the final count before this function reports `SOLVED` or
`EMPTY`.

No character row is sampled or truncated. A positive-dimensional system or an
addressability/library failure remains `UNRESOLVED`.
"""
function solve_refinement_character_system(labels, equations)
    A, constants, input_error =
        Verify._refinement_character_matrix(labels, equations)
    input_error === nothing ||
        return (
            status = :INPUT_INVALID,
            solutions = Dict{String,Nemo.QQBarFieldElem}[],
            evidence = Dict{String,Any}(
                "detail" => input_error[2]))
    nrows = Nemo.nrows(A)
    nvariables = Nemo.ncols(A)
    transformed = try
        Nemo.snf_with_transform(A)
    catch err
        return (
            status = :UNRESOLVED,
            solutions = Dict{String,Nemo.QQBarFieldElem}[],
            evidence = Dict{String,Any}(
                "detail" =>
                    "Smith transformation unavailable ($(nameof(typeof(err))))"))
    end
    D, U, V = transformed
    U * A * V == D ||
        return (
            status = :UNRESOLVED,
            solutions = Dict{String,Nemo.QQBarFieldElem}[],
            evidence = Dict{String,Any}(
                "detail" => "Smith transformation failed its exact identity"))
    rank = Int(Nemo.rank(A))
    transformed_constants = Nemo.QQBarFieldElem[]
    for i in 1:nrows
        value = QQBAR(1)
        for j in 1:nrows
            exponent = BigInt(U[i, j])
            exponent == 0 ||
                (value *= constants[j]^exponent)
        end
        push!(transformed_constants, value)
    end
    if any(transformed_constants[i] != 1
           for i in (rank + 1):nrows)
        solutions = Dict{String,Nemo.QQBarFieldElem}[]
        replay =
            Verify.verify_refinement_character_solution_list(
                labels, equations, solutions)
        replay[1] == :PROVED ||
            return (
                status = :UNRESOLVED,
                solutions = solutions,
                evidence = Dict{String,Any}(
                    "detail" =>
                        "empty character proposal failed independent replay"))
        return (
            status = :EMPTY,
            solutions = solutions,
            evidence = Dict{String,Any}(
                "rank" => rank,
                "dimension" => -1,
                "point_count" => BigInt(0),
                "replay" => replay))
    end
    rank == nvariables ||
        return (
            status = :UNRESOLVED,
            solutions = Dict{String,Nemo.QQBarFieldElem}[],
            evidence = Dict{String,Any}(
                "rank" => rank,
                "dimension" => nvariables - rank,
                "detail" =>
                    "refinement character system is positive-dimensional"))

    invariants = BigInt[]
    root_lists = Vector{Vector{Nemo.QQBarFieldElem}}()
    Qx, z = Nemo.polynomial_ring(QQBAR, "z")
    for i in 1:nvariables
        diagonal = BigInt(D[i, i])
        diagonal == 0 &&
            return (
                status = :UNRESOLVED,
                solutions = Dict{String,Nemo.QQBarFieldElem}[],
                evidence = Dict{String,Any}(
                    "detail" =>
                        "full-rank Smith form contains a zero diagonal"))
        constant = transformed_constants[i]
        if diagonal < 0
            diagonal = -diagonal
            constant = inv(constant)
        end
        diagonal <= typemax(Int) ||
            return (
                status = :UNRESOLVED,
                solutions = Dict{String,Nemo.QQBarFieldElem}[],
                evidence = Dict{String,Any}(
                    "detail" =>
                        "Smith invariant exceeds polynomial-exponent addressability"))
        degree = Int(diagonal)
        roots_exact = try
            unique(Nemo.roots(QQBAR, z^degree - constant))
        catch err
            return (
                status = :UNRESOLVED,
                solutions = Dict{String,Nemo.QQBarFieldElem}[],
                evidence = Dict{String,Any}(
                    "detail" =>
                        "exact diagonal root extraction failed ($(nameof(typeof(err))))"))
        end
        length(roots_exact) == degree ||
            return (
                status = :UNRESOLVED,
                solutions = Dict{String,Nemo.QQBarFieldElem}[],
                evidence = Dict{String,Any}(
                    "detail" =>
                        "exact diagonal root enumeration is incomplete"))
        sort!(roots_exact; lt = Nemo.is_less_root_order)
        push!(invariants, diagonal)
        push!(root_lists, roots_exact)
    end
    point_count = prod(invariants; init = BigInt(1))
    point_count <= typemax(Int) ||
        return (
            status = :UNRESOLVED,
            solutions = Dict{String,Nemo.QQBarFieldElem}[],
            evidence = Dict{String,Any}(
                "point_count" => point_count,
                "detail" =>
                    "finite refinement set exceeds in-memory collection addressability"))

    solutions = Dict{String,Nemo.QQBarFieldElem}[]
    sizehint!(solutions, Int(point_count))
    for roots_tuple in Iterators.product(root_lists...)
        solution = Dict{String,Nemo.QQBarFieldElem}()
        for j in 1:nvariables
            value = QQBAR(1)
            for k in 1:nvariables
                exponent = BigInt(V[j, k])
                exponent == 0 ||
                    (value *= roots_tuple[k]^exponent)
            end
            solution[labels[j]] = value
        end
        push!(solutions, solution)
    end
    replay =
        Verify.verify_refinement_character_solution_list(
            labels, equations, solutions)
    replay[1] == :PROVED ||
        return (
            status = :UNRESOLVED,
            solutions = solutions,
            evidence = Dict{String,Any}(
                "point_count" => point_count,
                "detail" =>
                    "extracted character points failed independent replay",
                "replay" => replay))
    (
        status = isempty(solutions) ? :EMPTY : :SOLVED,
        solutions = solutions,
        evidence = Dict{String,Any}(
            "rank" => rank,
            "dimension" => 0,
            "smith_invariants" => invariants,
            "point_count" => point_count,
            "replay" => replay))
end

function solve_hexagon(
        labels, unit, Nd, Ftab;
        cyclotomic_route_max_conductor = 60)
    br = Verify.verify_based_ring(labels, unit, Nd)     # rung-0 gate (same trust boundary as pentagon)
    br[1] == :PROVED || return (:INVALID_RING, string(br[1]) * ": " * br[2])
    sys = _hexagon_system(
        labels, unit, Nd, Ftab;
        ordering = :lex,
        cyclotomic_route_max_conductor =
            cyclotomic_route_max_conductor)
    sys === (:trivial,) && return [Dict{NTuple{3,String},Nemo.QQBarFieldElem}()]
    R, vars, gens, m, rkeys, rational_only, K, embedded_root, _ = sys

    # A Laurent-character contradiction is already an exact proof that the
    # complete hexagon system is empty.  Use it before asking a generic
    # Groebner engine to rediscover the same fact.  This solver result remains
    # only a proposal: `hexagon_completeness` independently emits and replays
    # the integer-relation witness before any database admission.
    toric = try
        Witness.hexagon_toric_analysis(
            R, gens;
            K = rational_only ? nothing : K)
    catch
        nothing
    end
    toric !== nothing &&
        toric.applicable &&
        toric.dimension == -1 &&
        return Dict{
            NTuple{3,String},
            Nemo.QQBarFieldElem}[]

    exact_gb_progress = _c4_exact_gb_progress_sink("hexagon")
    _c4_emit_progress(
        exact_gb_progress, "ideal_start", 1, length(gens), 0, 0;
        added = length(gens), input_count = length(gens))
    ideal_started = time_ns()
    ideal = Singular.Ideal(R, gens)
    _c4_emit_progress(
        exact_gb_progress, "ideal_returned", 1, length(gens), 0, 0;
        added = length(gens), input_count = length(gens),
        duration_nanoseconds = time_ns() - ideal_started)
    G = try
        _c4_emit_progress(
            exact_gb_progress, "basis_start", 1, length(gens), 0, 0;
            added = length(gens), input_count = length(gens),
            basis_engine = "stdfglm")
        basis_started = time_ns()
        Gf = _c4_observed_stdfglm(ideal, exact_gb_progress)
        Gf.isGB = true
        _c4_emit_progress(
            exact_gb_progress, "basis_returned", 1, length(gens),
            Singular.ngens(Gf), 0;
            basis_engine = "stdfglm",
            duration_nanoseconds = time_ns() - basis_started)
        Gf
    catch
        _c4_emit_progress(
            exact_gb_progress, "basis_fallback_start", 1,
            length(gens), 0, 0;
            added = length(gens), input_count = length(gens),
            basis_engine = "std")
        fallback_started = time_ns()
        fallback = _c4_observed_std(ideal, exact_gb_progress)
        _c4_emit_progress(
            exact_gb_progress, "basis_fallback_returned", 1,
            length(gens), Singular.ngens(fallback), 0;
            basis_engine = "std",
            duration_nanoseconds = time_ns() - fallback_started)
        fallback
    end
    dG = Singular.dimension(G)
    dG == -1 && return Dict{NTuple{3,String},Nemo.QQBarFieldElem}[]   # inconsistent: NO braidings (definitive)
    dG == 0 || return nothing
    conv = rational_only ? (c -> QQBAR(_qq(c))) :
           (c -> begin
                e = K(c)
                _embedded_value(K, embedded_root, e)
            end)
    raw = solutions_from_gb(G, 2m; conv = conv)
    raw === nothing && return nothing
    [Dict(rkeys[i] => get(sol, i, QQBAR(0)) for i in 1:m) for sol in raw]
end

# ---- S2: the HEXAGON completeness certificate (the braiding-level analog of R4) ----

"""Certify the raw braiding-solution enumeration COMPLETE for one certified displayed F-table:
the hexagon system's distinct-solution count must equal the extracted R-table count.
Nondegeneracy is BUILT IN (`R*S = 1`).  This is a solution-set certificate, not by itself a
braided-moduli or exactly-once catalogue certificate: an F-preserving residual gauge
transformation can still move R, and relabelings can identify pairs.  The joint `(F,R)`
`Aut(N) semidirect Gauge` quotient is a separate obligation.  The algebra lane uses degrevlex
std + vdim; on a vdim mismatch, an engine radical count is only a proposal and the exact
characteristic-zero trace-form replay supplies the admissible distinct-point count."""
function hexagon_completeness(
        labels, unit, Nd, Ftab, extracted::Int;
        cyclotomic_route_max_conductor = 60,
        witness = nothing,
        progress = nothing)
    sys = _hexagon_system(
        labels, unit, Nd, Ftab;
        ordering = :degrevlex,
        cyclotomic_route_max_conductor =
            cyclotomic_route_max_conductor)
    sys === (:trivial,) && return Dict{String,Any}(
        "dim" => 0, "vdim" => 1, "extracted" => extracted,
        "certified" => extracted == 1,
        "trust" => extracted == 1 ? "theorem" : "residual",
        "method" => "trivial (no R-keys)")
    R, vars, gens, m, rkeys, rational_only, K, _, field_descriptor = sys
    function witnessed(f)
        witness === nothing && return (nothing, nothing, nothing)
        try
            ref = f()
            rep = Witness.replay_hexagon(
                witness, labels, unit, Nd, Ftab)
            get(rep, "replayed", false) ||
                return (nothing, rep,
                        "emitted hexagon witness did not independently replay")
            return (ref, rep, nothing)
        catch err
            return (nothing, nothing,
                    "hexagon witness emission or replay failed " *
                    "($(nameof(typeof(err))))")
        end
    end
    Kw = rational_only ? nothing : K

    # Hexagon variables are paired with explicit inverses.  When every
    # complete generator is monomial/binomial, the system is exactly a
    # Laurent-character problem: integer relations decide consistency and a
    # full-rank Smith lattice index counts all geometric points in
    # characteristic zero.  This is a theorem-side alternative presentation
    # of the SAME complete ideal, not a sparse approximation.  Any
    # non-binomial generator falls through unchanged to the general
    # Groebner/trace-form route below.
    toric = try
        Witness.hexagon_toric_analysis(
            R, gens; K = Kw)
    catch
        nothing
    end
    if toric !== nothing && toric.applicable
        if toric.dimension > 0
            return Dict{String,Any}(
                "dim" => toric.dimension,
                "extracted" => extracted,
                "certified" => false,
                "trust" => "residual",
                "method" =>
                    "exact Laurent-character lattice has positive dimension")
        end
        point_count = toric.point_count
        matches = point_count == extracted
        ret = Dict{String,Any}(
            "dim" => toric.dimension,
            "vdim" => point_count,
            "extracted" => extracted,
            "certified" => false,
            "trust" => "residual",
            "method" =>
                toric.dimension == -1 ?
                "exact Laurent-character contradiction (all R variables are units; replay pending)" :
                "exact Laurent-character Smith index (replay pending)")
        w, rep, err = witnessed(
            () -> Witness.emit_hexagon_toric(
                witness, R, gens, toric;
                K = Kw,
                field_descriptor = field_descriptor))
        if w !== nothing
            ret["witness"] = w
            ret["replay"] = rep
            if matches
                ret["certified"] = true
                ret["trust"] = "witnessed"
                ret["method"] =
                    toric.dimension == -1 ?
                    "exact replayed Laurent-character contradiction (no braidings)" :
                    "exact replayed Laurent-character Smith lattice index == extracted"
            elseif point_count > extracted
                ret["method"] =
                    "UNDER-ENUMERATION PROVED by replayed Laurent-character Smith lattice index"
            else
                ret["method"] =
                    "COUNT INCONSISTENCY PROVED: extraction exceeds replayed Laurent-character point count"
            end
        elseif err !== nothing
            ret["witness_error"] = err
        end
        return ret
    end

    _c4_emit_progress(
        progress, "completeness_ideal_start", 1,
        length(gens), 0, 0;
        added = length(gens), input_count = length(gens))
    ideal_started = time_ns()
    I = Singular.Ideal(R, gens)
    _c4_emit_progress(
        progress, "completeness_ideal_returned", 1,
        length(gens), 0, 0;
        added = length(gens), input_count = length(gens),
        duration_nanoseconds = time_ns() - ideal_started)
    G = _c4_progress_std(
        I, progress, "completeness_basis", length(gens);
        completeness_scope = "hexagon")
    d = Singular.dimension(G)
    if d == -1
        ok = extracted == 0
        ret = Dict{String,Any}(
            "dim" => -1, "vdim" => 0, "extracted" => extracted,
            "certified" => ok, "trust" => ok ? "engine" : "residual",
            "method" => "inconsistent (no braidings)")
        if ok
            # A unit ideal already settles the science, but lifting 1 against
            # every hexagon generator can dominate the entire run.  Let an
            # untracked bounded basis propose a much smaller proving core,
            # compact it by exact deletion probes, then recompute the cofactor
            # identity over the exact coefficient field and replay it against
            # the COMPLETE generator list.  The finite ladder and compaction
            # count are proposal heuristics only: any miss falls back to the
            # unbounded exact emitter and can never become an EMPTY claim.
            candidate = witness === nothing ? nothing : try
                Witness.bounded_membership_candidate(
                    R, gens; bub = one(R), smax = 0,
                    degree_bounds = (2, 3, 4, 6, 8),
                    core_compaction = "ddmin",
                    core_compaction_max_probes = 64,
                    progress = _c4_witness_core_progress(progress))
            catch
                nothing
            end
            w, rep, err = witnessed(
                () -> Witness.emit_empty(
                    witness, R, gens; system = "hexagon", K = Kw,
                    field_descriptor = field_descriptor,
                    smax = 0,
                    degBound =
                        candidate === nothing ?
                        nothing : candidate.degBound,
                    exact_core =
                        candidate === nothing ?
                        nothing : candidate.indices,
                    exact_power =
                        candidate === nothing ?
                        nothing : candidate.s,
                    core_progress =
                        _c4_witness_core_progress(progress)))
            if w !== nothing
                ret["witness"] = w
                ret["replay"] = rep
                ret["trust"] = "witnessed"
            elseif err !== nothing
                ret["witness_error"] = err
            end
        end
        return ret
    end
    d == 0 || return Dict{String,Any}(
        "dim" => d, "extracted" => extracted, "certified" => false,
        "trust" => "residual",
        "method" => "positive-dimensional hexagon ideal")
    vd = Singular.vdim(G)
    if vd == extracted
        ret = Dict{String,Any}(
            "dim" => 0, "vdim" => vd, "extracted" => extracted,
            "certified" => true, "trust" => "engine",
            "method" => "vdim == extracted (no multiplicity; radical not needed)")
        w, rep, err = witnessed(
            () -> Witness.emit_gb(
                witness, R, gens, Dict{String,Any}("vdim" => vd);
                ordering = :degrevlex, system = "hexagon", K = Kw,
                field_descriptor = field_descriptor,
                progress = progress))
        if w !== nothing
            ret["witness"] = w
            ret["replay"] = rep
            ret["trust"] = "witnessed"
        elseif err !== nothing
            ret["witness_error"] = err
        end
        return ret
    end
    rad = _c4_progress_radical(I, progress, length(gens))
    Gr = _c4_progress_std(
        rad, progress, "completeness_radical_basis",
        Singular.ngens(rad);
        completeness_scope = "hexagon")
    vr = Singular.vdim(Gr)
    method = vr == extracted ?
             "vdim_radical == extracted (multiplicity only; engine-cited)" :
             vr > extracted ?
             "UNDER-ENUMERATION CANDIDATE: engine radical count exceeds extraction" :
             "COUNT INCONSISTENCY CANDIDATE: extraction exceeds engine radical count"
    ret = Dict{String,Any}(
        "dim" => 0, "vdim" => vd, "vdim_radical" => vr,
        "extracted" => extracted, "certified" => false,
        "trust" => "residual",
        "method" => method)
    w, rep, err = witnessed(
        () -> Witness.emit_gb(
            witness, R, gens,
            Dict{String,Any}(
                "vdim" => vd,
                "distinct_points" => vr,
                "point_count_method" => "trace_form_rank_char0");
            ordering = :degrevlex, system = "hexagon", K = Kw,
            field_descriptor = field_descriptor, basis = G,
            progress = progress))
    if w !== nothing
        ret["witness"] = w
        ret["replay"] = rep
        if vr == extracted
            ret["certified"] = true
            ret["trust"] = "witnessed"
            ret["method"] =
                "exact characteristic-zero trace-form rank == extracted (multiplicity removed)"
        elseif vr > extracted
            ret["method"] =
                "UNDER-ENUMERATION PROVED by exact characteristic-zero trace-form rank"
        else
            ret["method"] =
                "COUNT INCONSISTENCY PROVED: extraction exceeds exact trace-form point count"
        end
    elseif err !== nothing
        ret["witness_error"] = err
    end
    return ret
end

# ---- S2: the R4 STRATIFICATION certificate (slice-complete -> moduli-complete) ----

"""Certify that the transverse gauge slice {pivot F = 1} misses NO stratum.  A pivot symbol's
vanishing is GAUGE-INVARIANT (gauge only rescales each F-symbol by a nonzero factor), so the
slice reaches every nondegenerate gauge orbit iff for EACH pivot i the locus
{pentagon, F_i = 0, nondegenerate} is EMPTY -- and a deeper stratum (several pivots zero) lies
inside a single-pivot locus, so per-pivot emptiness covers all strata (faithful port of the
Python #31 semantics).  By default the test fixes an independent basis of gauge characters whose
selected coordinates are M1-backed 1x1 blocks.  Those coordinates are nonzero on every category,
so this partial slice still reaches every nondegenerate gauge orbit; `strata_gauge="none"` keeps
the fully ungauged system.  Nondegeneracy enters as bubble-product saturation -- STRICTLY WEAKER
than full F-matrix-determinant nondegeneracy, hence CONSERVATIVE: a dim = -1 verdict is sound a
fortiori, and a surviving component is an honest not-certified, never a false certificate."""
function pentagon_strata_certificate(labels, unit, Nc; witness_dir = nothing,
                                     knife_db = (2, 3, 4), knife_s = (1, 2, 4, 8),
                                     knife_only = false, witness_smax::Int = 16,
                                     strata_gauge::String = "m1_basis",
                                     generator_core_strategy::String =
                                         "term_count_geometric_prefix",
                                     generator_core_threshold::Int = 4096,
                                     bounded_gb_engine::String = "std",
                                     strata_cover::String = "product_then_pivots",
                                     gauge_complement = nothing,
                                     candidate_hints =
                                         Dict{Int,Dict{Symbol,Any}}(),
                                     progress = nothing)
    strata_gauge in ("none", "m1_basis") ||
        error("unsupported C4 stratum gauge strategy")
    strata_cover in ("auto", "per_pivot", "product_then_pivots") ||
        error("unsupported C4 stratum cover strategy")
    keys = pentagon_keys(labels, unit, Nc)
    isempty(keys) && return Dict{String,Any}(
        "certified" => true, "pivots" => 0, "m1_pivots" => 0,
        "strata_pivots" => 0, "m1" => String[], "strata" => Any[],
        "method" => "trivial ring")
    units = m1_unit_keys(keys)
    fixed_m1 = m1_gauge_fixed_keys(keys, labels, unit, Nc)
    explicit_complement = gauge_complement !== nothing
    declared_complement = explicit_complement ?
                          collect(Int, gauge_complement) : Int[]
    complement = explicit_complement ?
                 sort!(unique(copy(declared_complement))) :
                 [i for i in gauge_fixed_keys(keys, labels, unit, Nc)
                  if !(i in units)]
    (!explicit_complement ||
     length(complement) == length(declared_complement)) ||
        error("C4 gauge complement contains duplicate rows")
    fixed_all = explicit_complement ?
                c4_gauge_basis(keys, labels, unit, Nc, complement) :
                gauge_fixed_keys(keys, labels, unit, Nc)
    # A 1x1 F-block pivot is nonzero by M1, so its zero stratum contains no category
    # without any Groebner call.  Only higher-block pivots owe an explicit stratum witness.
    fixed = copy(complement)
    hints_cover = strata_gauge == "m1_basis" && !isempty(fixed) &&
                  all(i -> haskey(candidate_hints, i), fixed)
    effective_cover = hints_cover ? "per_pivot" :
                      strata_cover == "auto" ?
                      (length(fixed) <= 2 ? "per_pivot" : "product_then_pivots") :
                      strata_cover
    # On every remaining stratum the M1 basis coordinates are still nonzero.  Fixing that
    # independent partial gauge slice therefore preserves all nondegenerate gauge orbits while
    # removing avoidable torus directions from the exact-algebra problem.
    stratum_fixed = strata_gauge == "m1_basis" ? fixed_m1 : Int[]
    R, vars, U, gens = pentagon_system(
        labels, unit, Nc, keys, stratum_fixed; ordering = :degrevlex)
    bub = bubble_product(labels, unit, Nc, U, one(R))
    strata = Vector{Dict{String,Any}}()
    allempty = true
    pivot_paths = witness_dir === nothing ? String[] :
                  [joinpath(witness_dir, "strata_pivot$(i).json") for i in fixed]
    function stratum_witness_matches_scope(path, pivot)
        try
            doc = JSON.parsefile(path)
            ctx = doc["context"]
            String(get(ctx, "gauge_mode", "")) == strata_gauge ||
                return false
            Int.(get(ctx, "gauge_complement_indices", Int[])) ==
                complement || return false
            system = String(get(ctx, "system", ""))
            system == "strata" &&
                return Int(get(ctx, "pivot_index", 0)) == pivot
            system == "strata_product" &&
                return Int.(get(ctx, "pivot_indices", Int[])) == fixed
            false
        catch
            false
        end
    end

    # Exact union cover: V(prod_i p_i) = union_i V(p_i).  Therefore one emptiness identity
    # for {pentagon, prod_i p_i = 0}, on the globally covering M1 partial gauge slice, proves
    # every remaining pivot-zero stratum empty at once.  Keep the per-pivot path as a bounded
    # fallback because the product generator is not uniformly cheaper on every system.
    if effective_cover == "product_then_pivots" && !isempty(fixed) &&
       witness_dir !== nothing && !any(isfile, pivot_paths)
        product_pivot = prod((vars[i] for i in fixed); init = one(R))
        Igens = vcat(gens, [product_pivot])
        nbase = length(gens) - length(stratum_fixed)
        core_priority = vcat(
            collect((nbase + 1):length(gens)), [length(Igens)])
        product_ref = nothing
        product_knife = nothing
        for db in knife_db
            progress === nothing ||
                progress("strata_product", "attempt";
                         pivots = length(fixed), degBound = db)
            try
                product_ref = Witness.emit_empty(
                    pivot_paths[1], R, Igens; bub = bub, smax = witness_smax,
                    system = "strata_product",
                    gauge_fixed = !isempty(stratum_fixed), degBound = db,
                    generator_core_strategy = generator_core_strategy,
                    generator_core_threshold = generator_core_threshold,
                    bounded_gb_engine = bounded_gb_engine,
                    core_progress =
                        (event, cdb, k, s, seconds) ->
                            (progress === nothing ? nothing :
                             progress("strata_product_core", event;
                                      pivots = length(fixed), degBound = cdb,
                                      generators = k, s = s,
                                      seconds = round(seconds; digits = 3))),
                    core_priority = core_priority,
                    context_extra = Dict{String,Any}(
                        "gauge_mode" => strata_gauge,
                        "pivot_indices" => fixed,
                        "gauge_complement_indices" => complement))
                wdoc = JSON.parsefile(pivot_paths[1])
                product_knife = (db, Int(wdoc["s"]))
                break
            catch
                # Bounded product miss: fall through the declared ladder, then to the
                # independently witnessable per-pivot cover.
            end
        end
        if product_ref !== nothing
            for path in pivot_paths[2:end]
                cp(pivot_paths[1], path; force = true)
            end
            for (i, path) in zip(fixed, pivot_paths)
                push!(strata, Dict{String,Any}(
                    "pivot" => join(keys[i], "|"), "dim" => -1,
                    "cover" => "product",
                    "bounded_membership" => Dict(
                        "degBound" => product_knife[1], "s" => product_knife[2]),
                    "witness" => Witness.existing_ref(path)))
            end
            progress === nothing ||
                progress("strata_product", "done";
                         pivots = length(fixed), degBound = product_knife[1])
            return Dict{String,Any}(
                "certified" => true, "pivots" => length(fixed_all),
                "m1_pivots" => length(fixed_m1),
                "strata_pivots" => length(fixed),
                "strata_gauge" => strata_gauge,
                "strata_cover" => "product",
                "strata_cover_policy" => strata_cover,
                "gauge_complement_indices" => complement,
                "m1" => [join(keys[i], "|") for i in fixed_m1],
                "strata" => strata,
                "knife_ladder" => Dict{String,Any}(
                    "db" => collect(knife_db), "s" => collect(knife_s),
                    "witness_smax" => witness_smax,
                    "knife_only" => knife_only),
                "method" => "$(length(fixed_m1)) M1-unit pivot(s) are nonzero; " *
                            "one replayable product-zero certificate covers the union of " *
                            "$(length(fixed)) remaining pivot strata")
        end
    end
    for i in fixed
        Igens = vcat(gens, [vars[i]])
        I = nothing
        wpath = witness_dir === nothing ? nothing :
                joinpath(witness_dir, "strata_pivot$(i).json")
        # Gauge equations and the pivot equation are structural premises of this chart.  Put
        # them first in the deterministic proving-core search; the full generator ordering and
        # hash binding remain unchanged in the emitted witness.
        nbase = length(gens) - length(stratum_fixed)
        core_priority = vcat(collect((nbase + 1):length(gens)), [length(Igens)])
        # W7 KNIFE, bounded-membership FIRST: a degree-bounded std is orders of magnitude
        # cheaper than the full one, and finding bub^s (or 1) inside it PROVES the saturated
        # locus empty outright.  When a witness is requested, carry sparse provenance through
        # the bounded basis at moderate input width; very wide presentations retain the exact
        # quotient-support fallback.  Either route must emit and replay the same full-list-bound
        # polynomial identity.  The full Groebner/saturation path is opt-in fallback.
        d = nothing; sat_used = false; saturation_power = nothing
        knife = nothing; wref = nothing
        resumed = false; resumed_cover = nothing
        hint = try
            raw = strata_gauge == "m1_basis" ?
                  get(candidate_hints, i, nothing) : nothing
            raw === nothing ? nothing : (
                db = Int(raw[:degree_bound]),
                power = Int(raw[:power]),
                core = collect(Int, raw[:core_indices]),
                method = String(raw[:method]))
        catch
            nothing
        end
        attempt_dbs = hint === nothing ?
                      collect(Int, knife_db) :
                      unique(vcat([hint.db], collect(Int, knife_db)))
        if wpath !== nothing && isfile(wpath) &&
           stratum_witness_matches_scope(wpath, i)
            rep = try
                Witness.replay_pentagon(wpath, labels, unit, Nc)
            catch
                Dict{String,Any}("replayed" => false)
            end
            if get(rep, "replayed", false)
                d = -1
                wref = Witness.existing_ref(wpath)
                resumed = true
                resumed_cover = try
                    get(JSON.parsefile(wpath)["context"], "system", "") ==
                        "strata_product" ? "product" : "per_pivot"
                catch
                    nothing
                end
                progress === nothing || progress("stratum", "reused"; pivot = i)
            end
        end
        if d != -1
            for db in attempt_dbs
                progress === nothing || progress("stratum", "attempt"; pivot = i, degBound = db)
                if wpath === nothing
                    I === nothing && (I = Singular.Ideal(R, Igens))
                    Gb = Singular.with_degBound(
                        () -> _c4_observed_std(I, progress), db)
                    for s in (isone(bub) ? (0,) : Tuple(knife_s))
                        target = isone(bub) ? one(R) : bub^s
                        reduced = (
                            progress === nothing ||
                            !C4_NATIVE_PROTOCOL_ENABLED[]) ?
                            Singular.reduce(target, Gb) :
                            Singular.with_prot(
                                () -> Singular.reduce(target, Gb), true)
                        if iszero(reduced)
                            d = -1; sat_used = !isone(bub); knife = (db, s)
                            break
                        end
                    end
                else
                    try
                        wref = Witness.emit_empty(
                            wpath, R, Igens; bub = bub, smax = witness_smax,
                            system = "strata", gauge_fixed = !isempty(stratum_fixed),
                            pivot_index = i, degBound = db,
                            generator_core_strategy = generator_core_strategy,
                            generator_core_threshold = generator_core_threshold,
                            exact_core =
                                hint !== nothing && db == hint.db ?
                                hint.core : nothing,
                            exact_power =
                                hint !== nothing && db == hint.db ?
                                hint.power : nothing,
                            bounded_gb_engine = bounded_gb_engine,
                            core_progress =
                                (event, db, k, s, seconds) ->
                                    (progress === nothing ? nothing :
                                     progress("stratum_core", event; pivot = i,
                                              degBound = db, generators = k,
                                              s = s, seconds = round(seconds; digits = 3))),
                            core_priority = core_priority,
                            context_extra = Dict{String,Any}(
                                "gauge_mode" => strata_gauge,
                                "gauge_complement_indices" => complement))
                        wdoc = JSON.parsefile(wpath)
                        s = Int(wdoc["s"])
                        d = -1; sat_used = !isone(bub) && s > 0; knife = (db, s)
                    catch
                        # A bounded miss is operational evidence only.  Continue the declared
                        # ladder; never promote it to a survival or emptiness claim.
                    end
                end
                knife === nothing || break
            end
        end
        if d != -1 && knife === nothing && !knife_only     # fallback: the full engine path
            progress === nothing || progress("stratum", "unbounded"; pivot = i)
            I === nothing && (I = Singular.Ideal(R, Igens))
            G = _c4_observed_std(I, progress)
            d = Singular.dimension(G)
            if d != -1 && !isone(bub)
                sat_ideal, sat_power =
                    _c4_observed_saturation(
                        I, Singular.Ideal(R, bub), progress)
                saturation_power = Int(sat_power)
                G = _c4_observed_std(sat_ideal, progress)
                d = Singular.dimension(G)
                sat_used = true
            end
            if d == -1 && wpath !== nothing
                wref = try
                    Witness.emit_empty(wpath, R, Igens;
                                       bub = sat_used ? bub : one(R),
                                       smax = witness_smax, system = "strata",
                                       gauge_fixed = !isempty(stratum_fixed),
                                       pivot_index = i,
                                       generator_core_strategy =
                                           generator_core_strategy,
                                       generator_core_threshold =
                                           generator_core_threshold,
                                       exact_power =
                                           sat_used ? saturation_power : 0,
                                       bounded_gb_engine = bounded_gb_engine,
                                       core_progress =
                                           (event, db, k, s, seconds) ->
                                               (progress === nothing ? nothing :
                                                progress("stratum_core", event; pivot = i,
                                                         degBound = db, generators = k,
                                                         s = s,
                                                         seconds = round(seconds; digits = 3))),
                                       core_priority = core_priority,
                                       context_extra = Dict{String,Any}(
                                           "gauge_mode" => strata_gauge,
                                           "gauge_complement_indices" => complement))
                catch err
                    Dict{String,Any}("error" => sprint(showerror, err))
                end
            end
        end
        # knife-only miss: d stays `nothing` -- UNDECIDED, never an emptiness or a
        # survival claim (verdict discipline: a knife that missed proves nothing).
        allempty &= (d == -1)
        row = Dict{String,Any}("pivot" => join(keys[i], "|"), "dim" => d)
        hint === nothing || (row["candidate_method"] = hint.method)
        knife === nothing || (row["bounded_membership"] = Dict("degBound" => knife[1], "s" => knife[2]))
        resumed && (row["resumed_witness"] = true)
        resumed_cover === nothing || (row["cover"] = resumed_cover)
        (d != -1 && knife === nothing && knife_only) && (row["knife_missed"] = true)
        if d == -1 && witness_dir !== nothing
            row["witness"] = wref
            progress === nothing || progress("stratum", "done"; pivot = i,
                                               degBound = knife === nothing ? 0 : knife[1])
        end
        push!(strata, row)
    end
    nmiss = count(r -> get(r, "knife_missed", false), strata)
    Dict{String,Any}("certified" => allempty, "pivots" => length(fixed_all),
                     "m1_pivots" => length(fixed_m1),
                     "strata_pivots" => length(fixed),
                     "strata_gauge" => strata_gauge,
                     "gauge_complement_indices" => complement,
                     "strata_cover" =>
                         (!isempty(strata) &&
                          all(get(r, "cover", "") == "product" for r in strata)) ?
                         "product" : "per_pivot",
                     "strata_cover_policy" => strata_cover,
                     "m1" => [join(keys[i], "|") for i in fixed_m1],
                     "strata" => strata,
                     "knife_ladder" => Dict{String,Any}("db" => collect(knife_db),
                                                        "s" => collect(knife_s),
                                                        "witness_smax" => witness_smax,
                                                        "knife_only" => knife_only),
                     "method" => allempty ? "$(length(fixed_m1)) M1-unit pivot(s) are nonzero; every " *
                                            "remaining {pentagon, pivot=0} locus is empty after bubble " *
                                            "saturation: the slice reaches every nondegenerate orbit" :
                                 nmiss > 0 ? "knife-only: $(nmiss)/$(length(fixed)) pivots UNDECIDED at " *
                                             "ladder db=$(collect(knife_db)) s=$(collect(knife_s)) -- no " *
                                             "emptiness claim, no survival claim (deeper ladder or the " *
                                             "full engine path would decide)" :
                                 "a pivot-zero locus survives bubble saturation: lower stratum possible " *
                                 "(full-determinant saturation or primary decomposition would sharpen)")
end

"""Upgrade a witnessed main-slice R4 count to GLOBAL multiplicity-free gauge-orbit COVERAGE when
every remaining gauge-pivot zero locus is replayably empty.

This is the fast path, not the general chart algorithm.  It proves that every nondegenerate
pentagon solution is gauge-equivalent to a point in the enumerated main slice.  A surviving or
undecided pivot-zero locus returns an honest local-only record; it must later become a full-ideal
child chart and is never inferred from a generator core.  Exact `Aut(N) ⋉ Gauge` quotient
deduplication is a separate certificate and is required before overall catalogue completeness."""
function certify_positive_coverage(
        labels, unit, Nc, slice_cert::Dict{String,Any},
        terminal_verifier::Dict{String,Any}, proofdir::String;
        knife_db = (2, 3, 4, 6, 8), knife_s = (1, 2, 4, 8, 16),
        witness_smax::Int = 16, knife_only::Bool = true,
        strata_gauge::String = "m1_basis",
        generator_core_strategy::String = "term_count_geometric_prefix",
        generator_core_threshold::Int = 4096,
        bounded_gb_engine::String = "std",
        strata_cover::String = "auto",
        proof_context::Dict{Symbol,Any} = Dict{Symbol,Any}(),
        progress = nothing)
    scope = "all_nondegenerate_gauge_orbits"
    function local_only(reason)
        Dict{String,Any}(
            "scope" => scope, "certified" => false,
            "route" => "main_slice_only", "reason" => reason)
    end
    total = Int(get(terminal_verifier, "total", -1))
    proved = Int(get(terminal_verifier, "proved", -1))
    disproved = Int(get(terminal_verifier, "disproved", -1))
    unresolved = Int(get(terminal_verifier, "unresolved", -1))
    (total >= 0 && proved >= 0 && disproved >= 0 && unresolved >= 0 &&
     total == proved + disproved + unresolved) ||
        return local_only("invalid terminal-verifier accounting")
    unresolved == 0 ||
        return local_only("at least one extracted point lacks a terminal exact-verifier verdict")
    get(slice_cert, "certified", false) ||
        return local_only("the main gauge slice is not count-certified")
    Int(get(slice_cert, "extracted", -1)) == total ||
        return local_only("the slice count is not bound to the verifier manifest")

    keys = pentagon_keys(labels, unit, Nc)
    if isempty(keys)
        get(slice_cert, "trust", "") == "theorem" && total == 1 ||
            return local_only("the trivial-ring slice theorem did not match one extracted point")
        return Dict{String,Any}(
            "scope" => scope, "certified" => true, "route" => "trivial",
            "reason" => "the unique trivial associator covers the unique gauge orbit")
    end
    get(slice_cert, "trust", "") == "witnessed" ||
        return local_only("the main-slice count has not independently replayed")
    slice_ref = get(slice_cert, "witness", nothing)
    slice_replay = get(slice_cert, "replay", nothing)
    (slice_ref isa Dict && slice_replay isa Dict &&
     get(slice_ref, "kind", "") == "vdim" &&
     get(slice_replay, "replayed", false)) ||
        return local_only("the main-slice witness or replay is missing")

    mkpath(proofdir)
    slice_path = joinpath(proofdir, String(slice_ref["file"]))
    if !isfile(slice_path)
        return local_only("the main-slice witness is outside the positive-completeness artifact")
    end
    current_ref = try
        Witness.existing_ref(slice_path)
    catch
        nothing
    end
    current_ref == slice_ref ||
        return local_only("the main-slice witness bytes do not match their reference")
    public_ref(ref) = Dict{String,Any}(
        "file" => joinpath(basename(proofdir), String(ref["file"])),
        "kind" => String(ref["kind"]), "sha256" => String(ref["sha256"]))
    gauge_complement = collect(
        Int, get(proof_context, :gauge_complement,
                 get(slice_cert, "gauge_complement_indices", Int[])))
    if !isempty(gauge_complement)
        try
            c4_gauge_basis(keys, labels, unit, Nc, gauge_complement)
        catch
            return local_only("the main-slice gauge complement failed exact rank validation")
        end
        scope_matches = try
            wctx = JSON.parsefile(slice_path)["context"]
            String(get(wctx, "gauge_mode", "")) ==
                "c4_m1_complement" &&
            Int.(get(wctx, "gauge_complement_indices", Int[])) ==
                gauge_complement
        catch
            false
        end
        scope_matches ||
            return local_only("the main-slice witness belongs to a different gauge complement")
    end
    candidate_hints = get(
        proof_context, :strata_candidates,
        Dict{Int,Dict{Symbol,Any}}())

    strata = try
        pentagon_strata_certificate(
            labels, unit, Nc; witness_dir = proofdir, knife_db = knife_db,
            knife_s = knife_s, knife_only = knife_only,
            witness_smax = witness_smax, strata_gauge = strata_gauge,
            generator_core_strategy = generator_core_strategy,
            generator_core_threshold = generator_core_threshold,
            bounded_gb_engine = bounded_gb_engine, strata_cover = strata_cover,
            gauge_complement =
                isempty(gauge_complement) ? nothing : gauge_complement,
            candidate_hints = candidate_hints,
            progress = progress)
    catch
        return local_only("gauge-pivot strata certification failed")
    end
    expected_complement = isempty(gauge_complement) ?
        [i for i in gauge_fixed_keys(keys, labels, unit, Nc)
         if !(i in m1_unit_keys(keys))] : gauge_complement
    Int.(get(strata, "gauge_complement_indices", Int[])) ==
        expected_complement ||
        return local_only("the stratum certificate belongs to a different gauge complement")
    get(strata, "certified", false) ||
        return local_only("a pivot-zero stratum is surviving or undecided and requires a child chart")
    rows = get(strata, "strata", Any[])
    paths = String[]
    for row in rows
        ref = get(row, "witness", nothing)
        (ref isa Dict && haskey(ref, "file") && haskey(ref, "sha256")) ||
            return local_only("a required pivot-zero stratum lacks an emptiness witness")
        push!(paths, joinpath(proofdir, String(ref["file"])))
    end
    replays = try
        Witness.replay_pentagon_strata(paths, labels, unit, Nc)
    catch
        [Dict{String,Any}("replayed" => false) for _ in paths]
    end
    length(replays) == length(rows) ||
        return local_only("pivot-zero witness replay cardinality mismatch")
    for (row, rep) in zip(rows, replays)
        get(rep, "replayed", false) ||
            return local_only("a pivot-zero stratum witness did not independently replay")
        row["witness"] = public_ref(row["witness"])
        row["replay"] = rep
    end
    Dict{String,Any}(
        "scope" => scope, "certified" => true,
        "route" => "main_slice_plus_empty_pivot_strata",
        "reason" => "the witnessed main slice covers every nondegenerate gauge orbit",
        "slice" => Dict{String,Any}(
            "scope" => "main_gauge_slice",
            "extracted" => Int(slice_cert["extracted"]),
            "witness" => public_ref(slice_ref), "replay" => slice_replay),
        "strata" => strata)
end

# ---- emit the proposed (N, F) as an exact-root spec@v3 for the checker ----

"""An exact QQBar value as a spec@v3 algnum.

Rationals use one reduced pair.  Every non-rational uses its primitive
positive-leading irreducible integer minimal polynomial plus a one-based index
in exact real/imaginary lexicographic root order.  No floating-point selector
enters a production artifact.
"""
function _serialize_qqbar(z)
    Verify.Exact.serialize_qqbar(z)
end

"""CANONICAL JSON (sorted object keys, deterministic element order) -- artifact bytes must be a
pure function of content, independent of Dict iteration order (the e2e byte-determinism debt)."""
_cjson(x::AbstractString) = JSON.json(x)
_cjson(x::Bool) = x ? "true" : "false"
_cjson(x::Real) = JSON.json(x)
_cjson(::Nothing) = "null"
_cjson(x::Tuple) = _cjson(collect(x))
_cjson(x::AbstractVector) = "[" * join((_cjson(v) for v in x), ",") * "]"
_cjson(d::AbstractDict) = "{" * join(("$(JSON.json(String(k))):$(_cjson(v))"
                                      for (k, v) in sort!(collect(d); by = p -> String(first(p)))), ",") * "}"

"""Write a proposed categorification (labels, unit, N, F-table, optional R-table) as a scalar `spec@v3`
JSON for the exact checkers.  The SOLVER proposes; `Verify.verify_fusion_category` /
`Verify.verify_modular` on this file certify.  CANONICAL serialization: byte-identical output
for identical content (N rows sorted, object keys sorted)."""
function emit_spec(labels, unit, Nd, ftab, path;
                   rtab = Dict{NTuple{3,String},Nemo.QQBarFieldElem}(),
                   ring = "solved", cat = "solved")
    N = [Any[a, b, c, n] for ((a, b, c), n) in sort(collect(Nd))]
    F = Dict(join(k, "|") => _serialize_qqbar(v) for (k, v) in ftab)
    Rr = Dict(join(k, "|") => _serialize_qqbar(v) for (k, v) in rtab)
    o = Dict("schema" => "spec@v3", "indexing" => "scalar@v1",
             "ring" => ring, "cat" => cat, "labels" => labels,
             "unit" => unit, "N" => N, "F" => F, "R" => Rr,
             "unrecognised" => String[], "multiplicity_free" => true)
    open(path, "w") do fh; write(fh, _cjson(o)); end
    path
end

"""Write a complete matrix-valued `(N,F,R)` proposal as canonical `spec@v3`.

The caller supplies exact QQBar block dictionaries under the accepted
source-row/target-column convention. Every coordinate is serialized through
the exact root-index identity; this writer performs no numerical recognition,
gauge quotient, or completeness inference. The independent matrix checker
must still admit the emitted file. An optional `coordinate_advance` callback
observes each serialized F/R coordinate and the final document write; it is an
operational counting hook and has no scientific authority.
"""
function emit_matrix_spec(
        labels, unit, Nd, fblocks, path;
        rblocks = Dict(),
        ring = "matrix-solved",
        cat = "matrix-solved",
        coordinate_advance = nothing)
    fusion_rows = [
        Any[a, b, c, multiplicity]
        for ((a, b, c), multiplicity) in
            sort(collect(Nd); by = pair -> pair[1])]
    ftable = Dict{String,Any}()
    for (base, block) in fblocks, (indices, value) in block
        key = join(
            vcat(collect(base), string.(collect(indices))), "|")
        haskey(ftable, key) && error("matrix F coordinate emitted twice")
        ftable[key] = _serialize_qqbar(value)
        coordinate_advance === nothing ||
            coordinate_advance(("F", base..., indices...))
    end
    rtable = Dict{String,Any}()
    for (base, block) in rblocks, (indices, value) in block
        key = join(
            vcat(collect(base), string.(collect(indices))), "|")
        haskey(rtable, key) && error("matrix R coordinate emitted twice")
        rtable[key] = _serialize_qqbar(value)
        coordinate_advance === nothing ||
            coordinate_advance(("R", base..., indices...))
    end
    document = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "ring" => ring,
        "cat" => cat,
        "labels" => labels,
        "unit" => unit,
        "N" => fusion_rows,
        "F" => ftable,
        "R" => rtable,
        "unrecognised" => String[],
        "multiplicity_free" =>
            all(multiplicity <= 1
                for multiplicity in values(Nd)))
    open(path, "w") do io
        write(io, _cjson(document))
    end
    coordinate_advance === nothing ||
        coordinate_advance(("DOCUMENT_WRITE",))
    path
end

include(joinpath(@__DIR__, "Witness.jl"))                  # replayable completeness witnesses (S2/D1)
include(joinpath(@__DIR__, "ChildCharts.jl"))              # full-ideal positive-F chart atlas

"""Turn an engine-side empty candidate into a GLOBAL no-categorification theorem, or fail closed.

Route B:
  1. replay a plain, M1-localized, or all-F-determinant-localized emptiness witness on the
     gauge slice;
  2. use M1 for every 1x1-block pivot;
  3. on a globally covering M1 partial gauge slice, emit and replay a bubble-nondegenerate
     emptiness witness for every remaining pivot-zero stratum.

The function returns `PentagonProvedEmpty` only when every required witness replays.  Any engine
failure, missing witness, or uncovered stratum returns `PentagonUnresolved`."""
function certify_no_categorification(labels, unit, Nc, candidate::PentagonEmptyCandidate,
                                     proofdir::String; progress = nothing)
    mkpath(proofdir)
    public_ref(ref) = Dict{String,Any}("file" => joinpath(basename(proofdir), ref["file"]),
                                        "kind" => ref["kind"], "sha256" => ref["sha256"])
    config = try
        sdb = _env_positive_ints("AUTOTQFT_C4_SLICE_DEGREE_BOUNDS", (2, 3, 4, 6, 8))
        tdb = _env_positive_ints("AUTOTQFT_C4_STRATA_DEGREE_BOUNDS", (2, 3, 4, 6, 8))
        sm = parse(Int, get(ENV, "AUTOTQFT_C4_WITNESS_SMAX", "16"))
        sm > 0 || error("AUTOTQFT_C4_WITNESS_SMAX must be positive")
        fb = get(ENV, "AUTOTQFT_C4_UNBOUNDED_FALLBACK", "0")
        fb in ("0", "1") || error("AUTOTQFT_C4_UNBOUNDED_FALLBACK must be 0 or 1")
        sg = get(ENV, "AUTOTQFT_C4_STRATA_GAUGE", "m1_basis")
        sg in ("none", "m1_basis") ||
            error("AUTOTQFT_C4_STRATA_GAUGE must be none or m1_basis")
        gcs = get(ENV, "AUTOTQFT_C4_GENERATOR_CORE",
                  "term_count_geometric_prefix")
        gcs == "term_count_geometric_prefix" ||
            error("unsupported AUTOTQFT_C4_GENERATOR_CORE")
        gct = parse(Int, get(ENV, "AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD", "4096"))
        gct > 0 || error("AUTOTQFT_C4_GENERATOR_CORE_THRESHOLD must be positive")
        bge = get(ENV, "AUTOTQFT_C4_BOUNDED_GB", "std")
        bge in ("std", "slimgb") ||
            error("AUTOTQFT_C4_BOUNDED_GB must be std or slimgb")
        sc = get(ENV, "AUTOTQFT_C4_STRATA_COVER", "product_then_pivots")
        sc in ("per_pivot", "product_then_pivots") ||
            error("AUTOTQFT_C4_STRATA_COVER is unsupported")
        toric_raw = get(
            ENV, "AUTOTQFT_C4_TORIC_FULL_DETERMINANT", "0")
        toric_raw in ("0", "1") ||
            error("AUTOTQFT_C4_TORIC_FULL_DETERMINANT must be 0 or 1")
        toric_max = parse(
            Int,
            get(ENV, "AUTOTQFT_C4_TORIC_MAX_BRANCH_VARIABLES",
                string(TORIC_MAX_BRANCH_VARIABLES)))
        1 <= toric_max <= TORIC_MAX_BRANCH_VARIABLES ||
            error(
                "C4 toric proposer branch control is outside the current " *
                "implementation range; exact fallback remains available")
        (slice_db = sdb, strata_db = tdb, witness_smax = sm, fallback_raw = fb,
         strata_gauge = sg, generator_core_strategy = gcs,
         generator_core_threshold = gct, bounded_gb_engine = bge,
         strata_cover = sc, toric_enabled = toric_raw == "1",
         toric_max_branch_variables = toric_max)
    catch
        return _unresolved("invalid C4 algorithm configuration";
            evidence = Dict("stage" => "C4.config", "candidate" => candidate.evidence))
    end
    slice_db = config.slice_db
    strata_db = config.strata_db
    witness_smax = config.witness_smax
    fallback_raw = config.fallback_raw
    strata_gauge = config.strata_gauge
    generator_core_strategy = config.generator_core_strategy
    generator_core_threshold = config.generator_core_threshold
    bounded_gb_engine = config.bounded_gb_engine
    strata_cover = config.strata_cover
    toric_enabled = config.toric_enabled
    toric_max_branch_variables = config.toric_max_branch_variables
    allow_unbounded = fallback_raw == "1"
    large_working_set =
        get(candidate.evidence, "total_generators", 0) >=
        Witness.LARGE_WORKING_SET_GENERATORS
    ctx = candidate.proof_context
    keys_for_scope = pentagon_keys(labels, unit, Nc)
    default_complement = [
        i for i in gauge_fixed_keys(keys_for_scope, labels, unit, Nc)
        if !(i in m1_unit_keys(keys_for_scope))
    ]
    gauge_complement = try
        collect(Int, get(ctx, :gauge_complement, default_complement))
    catch
        return _unresolved("invalid C4 gauge-complement handoff";
            evidence = Dict("stage" => "C4", "candidate" => candidate.evidence))
    end
    try
        c4_gauge_basis(
            keys_for_scope, labels, unit, Nc, gauge_complement)
    catch
        return _unresolved("C4 gauge-complement handoff failed exact rank validation";
            evidence = Dict("stage" => "C4", "candidate" => candidate.evidence))
    end
    strata_candidates = get(
        ctx, :strata_candidates, Dict{Int,Dict{Symbol,Any}}())
    slice_path = joinpath(proofdir, "slice_empty.json")
    slice_ref = nothing
    slice_replay = nothing
    function release_slice_context!()
        get(ctx, :kind, nothing) in
            (
                :localized_slice,
                :localized_rabinowitsch_slice,
                :toric_branch_slice) || return
        # The candidate is an operational handoff, not a durable proof object.  Once the
        # canonical witness bytes exist, replay reconstructs everything from N + those bytes;
        # retaining the reduced Singular ring/generators and dense-index trace alongside the
        # independent sparse replayer needlessly doubles the live set.  Keep only the small
        # scope metadata so an in-process resume can reuse a valid witness.
        for key in (
                :ring, :gens, :red, :trace, :lambda, :kept, :units,
                :toric_analysis, :toric_membership_candidates,
                :reduced_nvars, :localization_factor_count, :anchor)
            pop!(ctx, key, nothing)
        end
        GC.gc(true)
    end
    function slice_witness_matches_scope(path)
        try
            doc = JSON.parsefile(path)
            wctx = doc["context"]
            system = String(get(wctx, "system", ""))
            kind = get(ctx, :kind, nothing)
            expected_system =
                kind == :localized_slice ? "pentagon_localized" :
                kind == :localized_rabinowitsch_slice ?
                    "pentagon_localized_rabinowitsch" :
                kind == :toric_branch_slice ?
                    "pentagon_toric_full_determinant" :
                    "pentagon_slice"
            system == expected_system || return false
            if kind == :toric_branch_slice
                toric_enabled || return false
                Int(get(wctx, "smith_transform_limit", 0)) ==
                    TORIC_SNF_TRANSFORM_LIMIT || return false
                Int(get(wctx, "max_branch_variables", -1)) ==
                    toric_max_branch_variables || return false
            end
            if kind == :localized_rabinowitsch_slice
                String(get(
                    wctx, "generator_normalization", "none@v1")) ==
                    String(get(
                        ctx, :generator_normalization, "none@v1")) ||
                    return false
            end
            if isempty(gauge_complement)
                return String(get(wctx, "gauge_mode", "full_basis")) ==
                       "full_basis" &&
                       !haskey(wctx, "gauge_complement_indices")
            end
            String(get(wctx, "gauge_mode", "")) ==
                "c4_m1_complement" || return false
            Int.(get(wctx, "gauge_complement_indices", Int[])) ==
                gauge_complement
        catch
            false
        end
    end
    try
        if isfile(slice_path) && slice_witness_matches_scope(slice_path)
            prior = try
                Witness.replay_pentagon(slice_path, labels, unit, Nc)
            catch
                Dict{String,Any}("replayed" => false)
            end
            if get(prior, "replayed", false)
                slice_ref = Witness.existing_ref(slice_path)
                slice_replay = prior
                release_slice_context!()
                progress === nothing || progress("slice", "reused")
            end
        end
        if slice_ref === nothing
            plain = nothing
            if ctx[:kind] == :plain_slice
                keys = keys_for_scope
                fixed = c4_gauge_basis(
                    keys, labels, unit, Nc, gauge_complement)
                R, _, U, gens = pentagon_system(labels, unit, Nc, keys, fixed;
                                                 ordering = :degrevlex)
                sat = get(ctx, :saturation, :none)
                bub = sat == :bubble ?
                      bubble_product(labels, unit, Nc, U, one(R)) : one(R)
                plain = (R = R, gens = gens, bub = bub, sat = sat)
            elseif ctx[:kind] == :toric_branch_slice
                toric_enabled ||
                    return _unresolved(
                        "toric empty candidate is disabled by current C4 policy";
                        evidence = Dict(
                            "stage" => "C4.config",
                            "candidate" => candidate.evidence))
                Int(get(
                    ctx, :toric_transform_limit, -1)) ==
                    TORIC_SNF_TRANSFORM_LIMIT ||
                    return _unresolved(
                        "toric empty candidate has a mismatched Smith policy";
                        evidence = Dict(
                            "stage" => "C4.config",
                            "candidate" => candidate.evidence))
                Int(get(
                    ctx, :toric_full_snf_entry_limit, -1)) ==
                    TORIC_SNF_FULL_ENTRY_LIMIT ||
                    return _unresolved(
                        "toric empty candidate has a mismatched full-Smith policy";
                        evidence = Dict(
                            "stage" => "C4.config",
                            "candidate" => candidate.evidence))
                Int(get(
                    ctx, :toric_max_branch_variables, -1)) ==
                    toric_max_branch_variables ||
                    return _unresolved(
                        "toric empty candidate has a mismatched branch policy";
                        evidence = Dict(
                            "stage" => "C4.config",
                            "candidate" => candidate.evidence))
            elseif !(ctx[:kind] in (
                    :localized_slice,
                    :localized_rabinowitsch_slice))
                return _unresolved("unsupported empty-candidate proof scope";
                    evidence = Dict("stage" => "C4", "candidate" => candidate.evidence))
            end
            function emit_at(db)
                if ctx[:kind] == :toric_branch_slice
                    Witness.emit_toric_branch_empty(
                        slice_path;
                        red = ctx[:red],
                        trace = ctx[:trace],
                        kept = ctx[:kept],
                        units = ctx[:units],
                        keys = keys_for_scope,
                        labels = labels,
                        unit = unit,
                        Nc = Nc,
                        gauge_complement = gauge_complement,
                        transform_limit = TORIC_SNF_TRANSFORM_LIMIT,
                        full_snf_entry_limit =
                            TORIC_SNF_FULL_ENTRY_LIMIT,
                        max_branch_variables =
                            toric_max_branch_variables,
                        analysis = get(ctx, :toric_analysis, nothing),
                        membership_candidates = get(
                            ctx, :toric_membership_candidates,
                            nothing),
                        global_membership_candidate = get(
                            ctx,
                            :toric_global_membership_candidate,
                            nothing),
                        witness_smax = witness_smax,
                        generator_core_strategy =
                            generator_core_strategy,
                        generator_core_threshold =
                            generator_core_threshold,
                        bounded_gb_engine = bounded_gb_engine,
                        progress = (
                            event, details) -> begin
                            progress === nothing ||
                                progress(
                                    "slice_emit", event;
                                    details...)
                        end)
                elseif ctx[:kind] == :localized_slice
                    sat = ctx[:saturation] == :localization ? "localization" : "none"
                    Witness.emit_localized_empty(
                        slice_path, ctx[:ring], ctx[:gens];
                        lambda = ctx[:lambda], trace = ctx[:trace], kept = ctx[:kept],
                        units = ctx[:units], gauge_fixed = true, saturation = sat,
                        smax = witness_smax, degBound = db,
                        generator_core_strategy = generator_core_strategy,
                        generator_core_threshold = generator_core_threshold,
                        exact_core = get(ctx, :core_indices, nothing),
                        exact_power = get(ctx, :core_power, nothing),
                        gauge_complement = gauge_complement,
                        bounded_gb_engine = bounded_gb_engine)
                elseif ctx[:kind] ==
                       :localized_rabinowitsch_slice
                    Witness.emit_localized_rabinowitsch_empty(
                        slice_path, ctx[:ring], ctx[:gens];
                        trace = ctx[:trace],
                        kept = ctx[:kept],
                        trace_units = ctx[:units],
                        original_nvars = length(keys_for_scope),
                        gauge_fixed = !isempty(ctx[:fixed]),
                        reduced_nvars = ctx[:reduced_nvars],
                        localization_factor_count =
                            ctx[:localization_factor_count],
                        anchor = ctx[:anchor],
                        gauge_complement = gauge_complement,
                        generator_normalization = String(get(
                            ctx, :generator_normalization,
                            "none@v1")),
                        degBound = db,
                        generator_core_strategy =
                            generator_core_strategy,
                        generator_core_threshold =
                            generator_core_threshold,
                        exact_core = get(
                            ctx, :core_indices, nothing),
                        bounded_gb_engine =
                            bounded_gb_engine)
                else
                    scope_context = Dict{String,Any}(
                        "saturation_element" =>
                            (plain.sat == :bubble ? "bubble" : "none"),
                        "gauge_mode" => isempty(gauge_complement) ?
                                        "full_basis" : "c4_m1_complement")
                    isempty(gauge_complement) ||
                        (scope_context["gauge_complement_indices"] =
                            gauge_complement)
                    Witness.emit_empty(
                        slice_path, plain.R, plain.gens; bub = plain.bub,
                        smax = witness_smax,
                        system = "pentagon_slice", gauge_fixed = true, degBound = db,
                        generator_core_strategy = generator_core_strategy,
                        generator_core_threshold = generator_core_threshold,
                        exact_power = get(ctx, :core_power, nothing),
                        bounded_gb_engine = bounded_gb_engine,
                        context_extra = scope_context)
                end
            end
            attempt_ladder =
                ctx[:kind] == :toric_branch_slice ? Any[nothing] : slice_db
            for db in attempt_ladder
                progress === nothing ||
                    progress("slice", "attempt"; degBound = db)
                try
                    slice_ref = emit_at(db)
                    progress === nothing ||
                        progress("slice", "emitted"; degBound = db)
                    break
                catch err
                    progress === nothing ||
                        progress(
                            "slice", "failed"; degBound = db,
                            error_class = String(nameof(typeof(err))))
                    println(
                        "C4 slice witness attempt failed at degBound=", db,
                        " (", nameof(typeof(err)), "): ",
                        sprint(showerror, err))
                    flush(stdout)
                    # A bounded miss proves nothing; continue only along the declared ladder.
                end
            end
            if slice_ref === nothing && allow_unbounded &&
               ctx[:kind] != :toric_branch_slice
                progress === nothing || progress("slice", "unbounded")
                slice_ref = emit_at(nothing)
            end
            slice_ref === nothing &&
                error("declared bounded slice-witness ladder was exhausted")
            release_slice_context!()
            slice_replay = Witness.replay_pentagon(
                slice_path, labels, unit, Nc;
                progress = (
                    event, details) -> begin
                    progress === nothing ||
                        progress(
                            "slice_replay", event;
                            details...)
                end)
        end
    catch
        return _unresolved("slice emptiness certificate emission or replay failed";
            evidence = Dict("stage" => "C4.slice", "candidate" => candidate.evidence))
    end
    get(slice_replay, "replayed", false) ||
        return _unresolved("slice emptiness witness did not replay";
            evidence = Dict("stage" => "C4.slice_replay", "candidate" => candidate.evidence))
    # `replay_pentagon` has now reduced the independently rebuilt full pentagon system to this
    # small checks dictionary.  Collect that unreachable verifier working set before constructing
    # the second full system for the strata phase.  This is a lifetime boundary, not a different
    # algebraic algorithm, and avoids overlapping two complete high-rank representations.
    large_working_set && GC.gc(true)

    strata_s = Tuple(sort!(unique([s for s in (1, 2, 4, 8, 16, witness_smax)
                                    if s <= witness_smax])))
    strata = try
        pentagon_strata_certificate(
            labels, unit, Nc; witness_dir = proofdir, knife_db = Tuple(strata_db),
            knife_s = strata_s, knife_only = !allow_unbounded,
            witness_smax = witness_smax, strata_gauge = strata_gauge,
            generator_core_strategy = generator_core_strategy,
            generator_core_threshold = generator_core_threshold,
            bounded_gb_engine = bounded_gb_engine,
            strata_cover = strata_cover,
            gauge_complement = gauge_complement,
            candidate_hints = strata_candidates,
            progress = progress)
    catch
        return _unresolved("gauge-slice stratum certification failed";
            evidence = Dict("stage" => "C4.strata", "candidate" => candidate.evidence))
    end
    Int.(get(strata, "gauge_complement_indices", Int[])) ==
        gauge_complement ||
        return _unresolved("stratum certificate scope does not match the main gauge slice";
            evidence = Dict("stage" => "C4.strata_scope",
                            "candidate" => candidate.evidence))
    get(strata, "certified", false) ||
        return _unresolved("gauge slice is not proved to cover every nondegenerate orbit";
            evidence = Dict("stage" => "C4.strata", "candidate" => candidate.evidence,
                            "uncovered_strata" => count(r -> get(r, "dim", nothing) != -1,
                                                       get(strata, "strata", Any[]))))
    # The emitter's Singular ring, generators, bounded bases, and lift matrices are not part of
    # `strata`; only witness references and scope metadata survive.  Reclaim them before the
    # independent sparse replay rebuilds the system, so proposal and verification working sets
    # do not coexist merely because they share one Julia process.
    large_working_set && GC.gc(true)
    strata_rows = get(strata, "strata", Any[])
    strata_paths = String[]
    for row in strata_rows
        w = get(row, "witness", nothing)
        (w isa Dict && haskey(w, "file") && haskey(w, "sha256")) ||
            return _unresolved("a required pivot-zero stratum lacks an emptiness witness";
                evidence = Dict("stage" => "C4.strata_witness",
                                "candidate" => candidate.evidence))
        push!(strata_paths, joinpath(proofdir, w["file"]))
    end
    strata_replays = try
        Witness.replay_pentagon_strata(strata_paths, labels, unit, Nc)
    catch
        [Dict{String,Any}("replayed" => false) for _ in strata_paths]
    end
    length(strata_replays) == length(strata_rows) ||
        return _unresolved("stratum witness replay cardinality mismatch";
            evidence = Dict("stage" => "C4.strata_replay",
                            "candidate" => candidate.evidence))
    for (row, rep) in zip(strata_rows, strata_replays)
        get(rep, "replayed", false) ||
            return _unresolved("a pivot-zero stratum witness did not replay";
                evidence = Dict("stage" => "C4.strata_replay",
                                "candidate" => candidate.evidence))
        w = row["witness"]
        row["witness"] = public_ref(w)
        row["replay"] = rep
    end
    proof = Dict{String,Any}(
        "scope" => "all_categorifications",
        "route" => "gauge_slice_plus_strata",
        "replayed" => true,
        "candidate" => candidate.evidence,
        "slice" => Dict{String,Any}("witness" => public_ref(slice_ref),
                                    "replay" => slice_replay),
        "strata" => strata)
    PentagonProvedEmpty(proof)
end

end # module
