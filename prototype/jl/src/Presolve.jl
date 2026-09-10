# Presolve: the W1 structural-elimination knife (algorithm-evolution lane; hypothesis,
# falsifier and trial protocol recorded on the ledger/T-ASYS4).  Rank-6+ pentagon systems
# kill every general-purpose engine by SIZE (2979 vars x 156458 gens: Singular by time,
# msolve by memory) while being ULTRA-sparse with many special short relations -- so
# eliminate exactly BEFORE any engine:
#
#   RULE: if x_i occurs in some generator ONLY as a solitary linear term c*x_i (no other
#   term of that generator contains x_i), then x_i := -(p - c*x_i)/c is an EXACT,
#   bijective ideal transformation (forward: drop x_i; backward: polynomial
#   back-substitution) -- solutions correspond 1-1 and vdim is preserved.  Iterate to a
#   fixpoint under a term-growth guard (knife parameters, recorded in the trace).
#
# Internal representation is SPARSE monomials (sorted (var, pow) pairs): probe #2 on
# R6_012 showed the dense-exponent-vector version pays O(nvars)=O(2979) on every term
# hash/copy/compare, burning ~5s of wall clock PER ELIMINATION in the cascade phase --
# the sparse form pays O(#vars in the monomial), typically <= 4.  The public boundary
# stays on SparsePolys.SPoly (the witness-replay layer's audited primitives): dense in,
# dense out, all sparse arithmetic private to this module and regression-gated on
# R3_003 (identical reduction stats, identical certified solutions).
#
# Trust: committed exact arithmetic over Rational{BigInt} -- same tier as the checkers.
# A nonzero-constant reduced generator flags inconsistency, but the EMPTY theorem is
# never issued here: the caller must emit and independently replay the elimination
# trace plus a reduced-ideal membership identity under the C4 global-scope gate.
module Presolve

using ..SparsePolys
export presolve, presolve_sparse, sp_from_terms, sp_from_sparse_terms, sp_to_string

const Q = Rational{BigInt}
const SM = Vector{Tuple{Int,Int}}   # sparse monomial: (var, pow) pairs, sorted by var
const SP = Dict{SM,Q}               # sparse polynomial

"monomial product: merge two sorted pair lists, summing powers (zero sums drop --
with the unit-monomial binomial rule, exponents may be NEGATIVE on unit variables)"
function _mmul(a::SM, b::SM)
    isempty(a) && return b
    isempty(b) && return a
    out = Tuple{Int,Int}[]
    i = 1; j = 1
    while i <= length(a) && j <= length(b)
        va, ka = a[i]; vb, kb = b[j]
        if va == vb
            s = ka + kb
            s != 0 && push!(out, (va, s))
            i += 1; j += 1
        elseif va < vb
            push!(out, a[i]); i += 1
        else
            push!(out, b[j]); j += 1
        end
    end
    while i <= length(a); push!(out, a[i]); i += 1; end
    while j <= length(b); push!(out, b[j]); j += 1; end
    out
end

"""clear negative exponents from a reduced generator by multiplying through with the
needed unit monomial (negative exponents exist ONLY on unit variables -- provably
nonzero on every true solution -- so the zero set in the localization is preserved;
the polynomial ring gains spurious unit=0 solutions, which die at back-substitution
or at the downstream checker)."""
function _clear_denoms(p::SP)
    neg = Dict{Int,Int}()
    for (m, _) in p, (v, k) in m
        k < 0 && (neg[v] = max(get(neg, v, 0), -k))
    end
    isempty(neg) && return p
    mul = sort!([(v, k) for (v, k) in neg])
    out = SP()
    for (m, c) in p
        out[_mmul(m, mul)] = c
    end
    out
end

"in-place monomial-coefficient accumulate (zero coefficients are dropped)"
function _padd!(d::SP, m::SM, c::Q)
    nc = get(d, m, zero(Q)) + c
    iszero(nc) ? delete!(d, m) : (d[m] = nc)
    d
end

function _pmul(a::SP, b::SP)
    out = SP()
    for (ma, ca) in a, (mb, cb) in b
        _padd!(out, _mmul(ma, mb), ca * cb)
    end
    out
end

function _ppow(p::SP, k::Int)
    k >= 0 || error("polynomial substitution requires a nonnegative power")
    k == 0 && return SP(SM() => one(Q))
    k == 1 && return p
    isempty(p) && return SP()
    # A unit-binomial pivot is one Laurent monomial: powering it changes
    # exponents and one rational coefficient, never the number of terms.
    if length(p) == 1
        m, c = only(p)
        return SP(SM([(v, Base.Checked.checked_mul(e, k)) for (v, e) in m]) => c^k)
    end
    reduce(_pmul, fill(p, k))
end

"substitute x_i := q into p (exact; q must not contain x_i)"
function _subst(p::SP, i::Int, q::SP)
    out = SP()
    for (m, c) in p
        idx = findfirst(t -> t[1] == i, m)
        if idx === nothing
            _padd!(out, m, c)
        else
            k = m[idx][2]
            rest = SM(vcat(@view(m[1:idx-1]), @view(m[idx+1:end])))
            for (mq, cq) in _ppow(q, k)
                _padd!(out, _mmul(rest, mq), c * cq)
            end
        end
    end
    out
end

_vars_of(p::SP) = (s = Set{Int}();
                   for (m, _) in p, (v, _) in m
                       push!(s, v)
                   end; s)

# dense (audited SPoly boundary) <-> private sparse form
function _to_sparse(p::SPoly{Q})
    d = SP()
    for (e, c) in p.terms
        d[[(i, k) for (i, k) in enumerate(e) if k != 0]] = c
    end
    d
end

function _to_dense(nv::Int, p::SP)
    d = Dict{Vector{Int},Q}()
    for (m, c) in p
        e = zeros(Int, nv)
        for (v, k) in m
            e[v] = k
        end
        d[e] = c
    end
    SPoly{Q}(nv, d)
end

"""One structural-elimination pass with denominator-clear metadata.

The public one-pass wrappers return `(reduced, trace, inconsistent, finished)`;
`red` below is in the module's SPARSE form (render with `sp_to_string`; at rank-6 scale a
dense round-trip is a multi-GB allocation burst); `trace` is the ordered [(i, expr)]
as dense SPoly with expr in ORIGINAL variable indexing (solutions of the reduced
system extend by back-substituting the trace in REVERSE).
Guards: an elimination fires only when the substituted expression has <= `max_terms`
terms and the variable's maximal power anywhere is <= `max_pow` (term-growth control).

CHEAP-FIRST + BUDGET (probe #3 lessons): elimination cost is dominated by target
growth -- generators that RECEIVE repeated substitutions densify, and late
eliminations pay 30x the early ones (measured on R6_012: 12.5s -> 379s per 200
eliminations).  So candidates pass a substitution-cost gate (estimated
term-multiplications) that climbs an escalating threshold ladder: harvest every cheap
elimination system-wide before attempting expensive ones -- after the cheap wave, many
expensive ones have become cheap.  `max_pops` is a deterministic work bound on queue
visits.  `budget_s` is an optional operational wall-clock backstop and therefore must
not be used when byte-reproducible partial presolve state is required.  On either
expiry presolve STOPS CLEANLY and returns the partial reduction with finished=false --
every prefix of the trace is an exact bijective transformation, so a budget stop is
sound, never an error.  The final Inf rung restores the plain fixpoint semantics when
budgets allow."""
function _presolve_result(gs::Vector{Union{Nothing,SP}}, nv::Int;
                   max_terms::Int = 6, max_pow::Int = 3,
                   max_target_terms::Int = 64,
                   budget_s::Float64 = Inf,
                   max_pops::Int = typemax(Int),
                   thresholds::Vector{Float64} = [64.0, 1024.0, 16384.0, Inf],
                   units::Set{Int} = Set{Int}(),
                   localized_monomial_zeros::Bool = true,
                   solitary_linear_elimination::Bool = true,
                   unit_binomial_elimination::Bool = true,
                   progress = nothing)
    max_pops >= 0 || error("presolve queue-pop budget must be nonnegative")
    t0 = time()
    # occurrence index (the sparsity weapon): var -> gen indices containing it, so an
    # elimination touches ONLY the few generators where the variable occurs -- the naive
    # full-rescan version was O(eliminations x |system|) and burned the whole budget on
    # the 156k-generator rank-6 systems it exists for.
    occ = [Set{Int}() for _ in 1:nv]
    for (gi, p) in enumerate(gs), i in _vars_of(p)
        push!(occ[i], gi)
    end
    trace = Tuple{Int,SP}[]
    eliminated = falses(nv)
    pops = 0
    finished = true
    for thr in thresholds
        time() - t0 > budget_s && (finished = false; break)
        queue = [gi for gi in 1:length(gs) if gs[gi] !== nothing]
        inqueue = falses(length(gs))
        for gi in queue
            inqueue[gi] = true
        end
        # A head index preserves FIFO semantics without Vector.popfirst!'s O(length(queue))
        # shift at every visit.  Large pentagon systems can enqueue hundreds of thousands of
        # generators, so the old queue discipline introduced an avoidable quadratic term.
        qhead = 1
        while qhead <= length(queue)
            if pops >= max_pops
                finished = false
                break
            end
            gi = queue[qhead]; qhead += 1; inqueue[gi] = false
            pops += 1
            # falsifier instrumentation: the R6_012 probe #1 burned its whole budget in
            # silence (no stats line ever printed), so a capped run yielded NO
            # elimination-rate reading -- the callback makes every future timeout legible.
            progress !== nothing && pops % 100_000 == 0 && progress(:pops, pops, length(trace))
            if pops % 256 == 0 && time() - t0 > budget_s
                finished = false
                break
            end
            p = gs[gi]
            p === nothing && continue
            best = 0
            bestexpr = SP()
            # shared occurrence-set guards (|occ| is small): power guard; cost gate
            # (threshold ladder, cheap-first); TARGET-SIZE gate -- the probe #5/#6
            # lesson: growth sediments in the RECEIVING generators (max_terms only
            # guards the substituted expression), and a budget-stop then hands the
            # engine a "reduced" system hiding gigantic generators.  A knife exists
            # to make the system SMALLER: an elimination that would push any target
            # past `max_target_terms` (pre-cancellation upper bound) is skipped; the
            # variable simply stays.  A LAURENT occurrence (negative exponent, unit
            # variables only) blocks elimination of that variable: substituting into
            # x^-k would need a multi-term inverse.  Exactness untouched either way.
            _guards = (i, exprlen) -> begin
                mp = 0
                cost = 0.0
                for gj in sort!(collect(occ[i]))
                    q = gs[gj]; q === nothing && continue
                    gj != gi && (cost += length(q) * exprlen)
                    nwith = 0
                    for (m2, _) in q
                        has = false
                        for (v, k) in m2
                            if v == i
                                has = true
                                k < 0 && return false
                                k > mp && (mp = k)
                            end
                        end
                        has && (nwith += 1)
                    end
                    if gj != gi &&
                       (length(q) - nwith) + nwith * exprlen > max_target_terms
                        return false
                    end
                end
                mp <= max_pow && cost <= thr
            end
            # RULE 0 -- localized monomial zero: c*x_i*u = 0, where u is a
            # monomial in independently known unit variables, gives x_i := 0.
            # This is an exact elimination in the same M1 localization as
            # Rule 2; powers x_i^k with k > 1 and products of two nonunits are
            # deliberately excluded because replacing either by x_i = 0 would
            # be only a radical/branch inference.
            if localized_monomial_zeros && length(p) == 1
                monomial, _ = only(p)
                nonunits = [(v, k) for (v, k) in monomial if !(v in units)]
                if length(nonunits) == 1 && only(nonunits)[2] == 1
                    i = only(nonunits)[1]
                    if !eliminated[i] && _guards(i, 0)
                        best = i
                        bestexpr = SP()
                    end
                end
            end
            length(p) < 2 && best == 0 && continue
            # RULE 1 -- solitary linear: x_i occurs in p only as a lone linear term.
            # Dict/Set iteration is hash-seed-dependent across Julia processes.  Since this
            # loop chooses the first admissible elimination, canonical term order is required
            # for campaign determinism (and for a stable presolve performance profile).
            if best == 0 && solitary_linear_elimination
                for (m, c) in sort!(collect(p); by = t -> t[1])
                    (length(m) == 1 && m[1][2] == 1) || continue
                    i = m[1][1]
                    eliminated[i] && continue
                    any(m2 !== m && any(t -> t[1] == i, m2) for (m2, _) in p) &&
                        continue
                    length(p) - 1 <= max_terms || continue
                    _guards(i, length(p) - 1) || continue
                    e = SP()
                    for (m2, v) in p
                        m2 === m && continue
                        e[m2] = v * (-1 / c)
                    end
                    best = i
                    bestexpr = e
                    break
                end
            end
            # RULE 2 -- unit-monomial binomial (the pointed-sector knife): a 2-term
            # generator c1*x_i*u + c2*v with u a monomial in UNIT variables only
            # (1x1-block F-symbols: invertible by M1, hence nonzero on every true
            # solution) gives x_i := (-c2/c1) * v * u^-1 -- a single-Laurent-term
            # elimination over the localization at the units.  Substituting a 1-term
            # expression NEVER grows targets, so these cascade for free.
            if best == 0 && unit_binomial_elimination &&
               length(p) == 2 && !isempty(units)
                tp = sort!(collect(p); by = t -> t[1])
                for idx in 1:2
                    m1, c1 = tp[idx]; m2, c2 = tp[3 - idx]
                    for (v_, k_) in m1
                        k_ == 1 || continue
                        i = v_
                        eliminated[i] && continue
                        any(t -> t[1] == i, m2) && continue
                        all(u[1] == i || u[1] in units for u in m1) || continue
                        _guards(i, 1) || continue
                        rest = SM([(u, -k) for (u, k) in m1 if u != i])
                        best = i
                        bestexpr = SP(_mmul(m2, rest) => c2 * (-1 / c1))
                        break
                    end
                    best != 0 && break
                end
            end
            best == 0 && continue
            i = best
            expr = bestexpr
            push!(trace, (i, expr))
            progress !== nothing && length(trace) % 200 == 0 &&
                progress(:elim, pops, length(trace))
            eliminated[i] = true
            for v in _vars_of(p)
                delete!(occ[v], gi)
            end
            gs[gi] = nothing
            # Requeue order changes the later greedy fixpoint, so canonicalize it too.
            for gj in sort!(collect(occ[i]))
                q = gs[gj]; q === nothing && continue
                oldvars = _vars_of(q)
                q2 = _subst(q, i, expr)
                newvars = isempty(q2) ? Set{Int}() : _vars_of(q2)
                for v in setdiff(oldvars, newvars)
                    delete!(occ[v], gj)
                end
                for v in setdiff(newvars, oldvars)
                    push!(occ[v], gj)
                end
                gs[gj] = isempty(q2) ? nothing : q2
                if gs[gj] !== nothing && !inqueue[gj]
                    push!(queue, gj); inqueue[gj] = true
                end
            end
            empty!(occ[i])
        end
        finished || break
    end
    !finished && progress !== nothing &&
        progress(:stop, pops, length(trace))
    # the reduced system stays SPARSE: probe #4 died SILENTLY (OS kill, no stacktrace)
    # converting ~155k reduced generators back to dense SPoly -- one 2979-long exponent
    # vector PER TERM is a ~20 GB allocation burst.  Only the trace (small: <=max_terms
    # terms per entry) goes dense, for _sp_eval back-substitution compatibility; trace
    # expressions KEEP their Laurent form (back-substitution needs the true inverse),
    # while reduced generators get denominators cleared for the engines.
    denominator_cleared = any(
        p !== nothing && any(k < 0 for (m, _) in p for (_, k) in m)
        for p in gs)
    red = SP[_clear_denoms(p) for p in gs if p !== nothing]
    inconsistent = any(all(isempty(m) for (m, _) in p) for p in red)
    (
        red = red,
        trace = [(i, _to_dense(nv, e)) for (i, e) in trace],
        inconsistent = inconsistent,
        finished = finished,
        denominator_cleared = denominator_cleared,
    )
end

function _presolve(gs::Vector{Union{Nothing,SP}}, nv::Int; kwargs...)
    result = _presolve_result(gs, nv; kwargs...)
    (result.red, result.trace, result.inconsistent, result.finished)
end

function presolve(gens::Vector{SPoly{Q}}; kwargs...)
    nv = isempty(gens) ? 0 : gens[1].nv
    gs = Vector{Union{Nothing,SP}}()
    for p in gens
        isempty(p.terms) || push!(gs, _to_sparse(p))
    end
    _presolve(gs, nv; kwargs...)
end

"""Run the same exact presolver from an already sparse input.  This avoids materializing one
`nvars`-long exponent vector per monomial merely to convert it back to sparse pairs."""
function presolve_sparse(gens::Vector{SP}, nv::Int; kwargs...)
    gs = Vector{Union{Nothing,SP}}(gens)
    _presolve(gs, nv; kwargs...)
end

"""Repeat exact sparse presolve after Laurent denominators are cleared.

Unit-binomial substitution can introduce negative powers of independently known unit
variables.  `_presolve_result` clears those powers only when publishing its reduced
polynomials.  Clearing can expose a new solitary-linear pivot, so one pass is not always a
fixed point of the published polynomial presentation.  This wrapper repeats only when a
clear actually occurred and only for the unbounded exact policy.  A caller-selected wall or
queue-pop bound retains the historical one-pass semantics and cost ceiling.

The returned trace concatenates passes in execution order.  Existing reverse-order
back-substitution therefore reconstructs the later pass first and then the earlier one.
"""
function presolve_sparse_fixedpoint(
        gens::Vector{SP}, nv::Int;
        budget_s::Float64 = Inf,
        max_pops::Int = typemax(Int),
        progress = nothing,
        pass_complete = nothing,
        kwargs...)
    current = Vector{Union{Nothing,SP}}(gens)
    trace = Tuple{Int,SPoly{Q}}[]
    inconsistent = false
    finished = true
    pass = 0
    repeat_allowed = isinf(budget_s) && max_pops == typemax(Int)
    while true
        pass += 1
        pass_progress = progress === nothing ? nothing :
            (kind, pops, eliminations) ->
                progress(pass, kind, pops, eliminations)
        result = _presolve_result(
            current, nv;
            budget_s = budget_s,
            max_pops = max_pops,
            progress = pass_progress,
            kwargs...)
        append!(trace, result.trace)
        inconsistent |= result.inconsistent
        finished &= result.finished
        current = Vector{Union{Nothing,SP}}(result.red)
        pass_complete === nothing || pass_complete(
            pass,
            (
                new_eliminations = length(result.trace),
                total_eliminations = length(trace),
                generators = length(result.red),
                terms = sum(length(p) for p in result.red; init = 0),
                denominator_cleared = result.denominator_cleared,
                inconsistent = result.inconsistent,
                finished = result.finished,
            ))
        (!repeat_allowed || !finished || inconsistent ||
         !result.denominator_cleared) && break
    end
    (SP[p for p in current if p !== nothing], trace,
     inconsistent, finished, pass)
end

"build an SPoly from Singular-style term data [(exponent_vector, Rational)]"
function sp_from_terms(nv::Int, terms)
    d = Dict{Vector{Int},Q}()
    for (e, c) in terms
        iszero(c) || (d[collect(Int, e)] = Q(c))
    end
    SPoly{Q}(nv, d)
end

"Build the private sparse form directly from Singular-style dense term data."
function sp_from_sparse_terms(terms)
    d = SP()
    for (e, c) in terms
        iszero(c) || (d[[(i, k) for (i, k) in enumerate(e) if k != 0]] = Q(c))
    end
    d
end

"""render for msolve (variables renamed via the kept-index map).  SIGN-AWARE join:
msolve's parser mishandles the `a+-c*mono` form CONTEXT-DEPENDENTLY (verified
empirically: `y11+-1*y1, y1-2` solves to y11=1 while `y11-1*y1, y1-2` correctly gives
y11=2) -- never emit `+-`; negative coefficients render as proper `-` terms."""
function sp_to_string(p::SPoly{Q}, name::Dict{Int,String})
    isempty(p.terms) && return "0"
    s = ""
    first = true
    for (e, c) in sort(collect(p.terms); by = t -> t[1])
        mon = String[]
        for (i, k) in enumerate(e)
            k == 0 && continue
            push!(mon, k == 1 ? name[i] : "$(name[i])^$k")
        end
        ac = abs(c)
        coef = denominator(ac) == 1 ? string(numerator(ac)) :
               "$(numerator(ac))/$(denominator(ac))"
        body = isempty(mon) ? coef : coef * "*" * join(mon, "*")
        s *= first ? (c < 0 ? "-" : "") * body : (c < 0 ? "-" : "+") * body
        first = false
    end
    s
end

"sparse-form render (same sign-aware contract); deterministic term order"
function sp_to_string(p::SP, name::Dict{Int,String})
    isempty(p) && return "0"
    s = ""
    first = true
    for (m, c) in sort(collect(p); by = t -> t[1])
        mon = String[]
        for (i, k) in m
            push!(mon, k == 1 ? name[i] : "$(name[i])^$k")
        end
        ac = abs(c)
        coef = denominator(ac) == 1 ? string(numerator(ac)) :
               "$(numerator(ac))/$(denominator(ac))"
        body = isempty(mon) ? coef : coef * "*" * join(mon, "*")
        s *= first ? (c < 0 ? "-" : "") * body : (c < 0 ? "-" : "+") * body
        first = false
    end
    s
end

end # module
