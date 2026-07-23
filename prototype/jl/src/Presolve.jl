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
# never issued here: the caller confirms on the (now tiny) reduced system through the
# trusted engine path.
module Presolve

using ..SparsePolys
export presolve, sp_from_terms, sp_to_string

const Q = Rational{BigInt}
const SM = Vector{Tuple{Int,Int}}   # sparse monomial: (var, pow) pairs, sorted by var
const SP = Dict{SM,Q}               # sparse polynomial

"monomial product: merge two sorted pair lists, summing powers"
function _mmul(a::SM, b::SM)
    isempty(a) && return b
    isempty(b) && return a
    out = Tuple{Int,Int}[]
    i = 1; j = 1
    while i <= length(a) && j <= length(b)
        va, ka = a[i]; vb, kb = b[j]
        if va == vb
            push!(out, (va, ka + kb)); i += 1; j += 1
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

_ppow(p::SP, k::Int) = k == 0 ? SP(SM() => one(Q)) : k == 1 ? p : reduce(_pmul, fill(p, k))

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

"""Fixpoint structural elimination.  Returns (reduced, trace, inconsistent, finished);
`reduced` is in the module's SPARSE form (render with `sp_to_string`; at rank-6 scale a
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
expensive ones have become cheap.  `budget_s` bounds wall clock; on expiry presolve
STOPS CLEANLY and returns the partial reduction with finished=false -- every prefix of
the trace is an exact bijective transformation, so a budget stop is sound, never an
error.  The final Inf rung restores the plain fixpoint semantics when budget allows."""
function presolve(gens::Vector{SPoly{Q}}; max_terms::Int = 6, max_pow::Int = 3,
                  max_target_terms::Int = 64,
                  budget_s::Float64 = Inf,
                  thresholds::Vector{Float64} = [64.0, 1024.0, 16384.0, Inf],
                  progress = nothing)
    t0 = time()
    nv = isempty(gens) ? 0 : gens[1].nv
    gs = Vector{Union{Nothing,SP}}()
    for p in gens
        isempty(p.terms) || push!(gs, _to_sparse(p))
    end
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
        while !isempty(queue)
            gi = popfirst!(queue); inqueue[gi] = false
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
            (p === nothing || length(p) < 2) && continue
            best = 0; bestc = zero(Q)
            for (m, c) in p
                (length(m) == 1 && m[1][2] == 1) || continue
                i = m[1][1]
                eliminated[i] && continue
                any(m2 !== m && any(t -> t[1] == i, m2) for (m2, _) in p) && continue
                length(p) - 1 <= max_terms || continue
                # power guard + cost gate + TARGET-SIZE gate over the OCCURRENCE set
                # (|occ| is small).  The size gate is the probe #5/#6 lesson: growth
                # sediments in the RECEIVING generators (max_terms only guards the
                # substituted expression), and a budget-stop then hands the engine a
                # "reduced" system hiding gigantic generators -- unrenderable and
                # unsolvable.  A knife exists to make the system SMALLER: an
                # elimination that would push any target past `max_target_terms`
                # (pre-cancellation upper bound) is skipped; the variable simply
                # stays.  Exactness is untouched either way.
                mp = 0
                cost = 0.0
                grown = false
                for gj in occ[i]
                    q = gs[gj]; q === nothing && continue
                    gj != gi && (cost += length(q) * (length(p) - 1))
                    nwith = 0
                    for (m2, _) in q
                        has = false
                        for (v, k) in m2
                            v == i && (has = true; k > mp && (mp = k))
                        end
                        has && (nwith += 1)
                    end
                    if gj != gi &&
                       (length(q) - nwith) + nwith * (length(p) - 1) > max_target_terms
                        grown = true
                        break
                    end
                end
                grown && continue
                mp <= max_pow || continue
                cost <= thr || continue
                best = i; bestc = c
                break
            end
            best == 0 && continue
            i, c = best, bestc
            expr = SP()
            for (m, v) in p
                (length(m) == 1 && m[1] == (i, 1)) && continue
                expr[m] = v * (-1 / c)
            end
            push!(trace, (i, expr))
            progress !== nothing && length(trace) % 200 == 0 &&
                progress(:elim, pops, length(trace))
            eliminated[i] = true
            for v in _vars_of(p)
                delete!(occ[v], gi)
            end
            gs[gi] = nothing
            for gj in collect(occ[i])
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
    # the reduced system stays SPARSE: probe #4 died SILENTLY (OS kill, no stacktrace)
    # converting ~155k reduced generators back to dense SPoly -- one 2979-long exponent
    # vector PER TERM is a ~20 GB allocation burst.  Only the trace (small: <=max_terms
    # terms per entry) goes dense, for _sp_eval back-substitution compatibility.
    red = SP[p for p in gs if p !== nothing]
    inconsistent = any(all(isempty(m) for (m, _) in p) for p in red)
    (red, [(i, _to_dense(nv, e)) for (i, e) in trace], inconsistent, finished)
end

"build an SPoly from Singular-style term data [(exponent_vector, Rational)]"
function sp_from_terms(nv::Int, terms)
    d = Dict{Vector{Int},Q}()
    for (e, c) in terms
        iszero(c) || (d[collect(Int, e)] = Q(c))
    end
    SPoly{Q}(nv, d)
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
