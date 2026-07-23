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
# Trust: this file is committed exact arithmetic on SparsePolys (the witness-replay
# layer's audited primitives) -- same tier as the checkers.  A nonzero-constant reduced
# generator flags inconsistency, but the EMPTY theorem is never issued here: the caller
# confirms on the (now tiny) reduced system through the trusted engine path.
module Presolve

using ..SparsePolys
export presolve, sp_from_terms, sp_to_string

const Q = Rational{BigInt}

_pow(p::SPoly{Q}, k::Int) = k == 0 ? spconst(p.nv, one(Q)) : reduce(*, fill(p, k))

"substitute x_i := q into p (exact; q must not contain x_i)"
function substitute(p::SPoly{Q}, i::Int, q::SPoly{Q})
    out = spzero(Q, p.nv)
    for (e, c) in p.terms
        k = e[i]
        if k == 0
            out += SPoly{Q}(p.nv, Dict(copy(e) => c))
        else
            e2 = copy(e); e2[i] = 0
            out += SPoly{Q}(p.nv, Dict(e2 => c)) * _pow(q, k)
        end
    end
    out
end

_isconst(e::Vector{Int}) = all(==(0), e)

"""Fixpoint structural elimination.  Returns (reduced, trace, inconsistent) where
`trace` is the ordered [(i, expr)] with expr in ORIGINAL variable indexing (solutions of
the reduced system extend by back-substituting the trace in REVERSE).  Guards: an
elimination fires only when the substituted expression has <= `max_terms` terms and the
variable's maximal power anywhere is <= `max_pow` (term-growth control; both recorded
by the caller)."""
_vars_of(p::SPoly{Q}) = (s = Set{Int}();
                         for (e, _) in p.terms, (i, k) in enumerate(e)
                             k != 0 && push!(s, i)
                         end; s)

function presolve(gens::Vector{SPoly{Q}}; max_terms::Int = 6, max_pow::Int = 3,
                  progress = nothing)
    gs = Vector{Union{Nothing,SPoly{Q}}}([p for p in gens if !isempty(p.terms)])
    nv = isempty(gs) ? 0 : gs[1].nv
    # occurrence index (the sparsity weapon): var -> gen indices containing it, so an
    # elimination touches ONLY the few generators where the variable occurs -- the naive
    # full-rescan version was O(eliminations x |system|) and burned the whole budget on
    # the 156k-generator rank-6 systems it exists for.
    occ = [Set{Int}() for _ in 1:nv]
    for (gi, p) in enumerate(gs), i in _vars_of(p)
        push!(occ[i], gi)
    end
    trace = Tuple{Int,SPoly{Q}}[]
    eliminated = falses(nv)
    queue = collect(1:length(gs))
    inqueue = trues(length(gs))
    pops = 0
    while !isempty(queue)
        gi = popfirst!(queue); inqueue[gi] = false
        pops += 1
        # falsifier instrumentation: the R6_012 probe #1 burned its whole budget in
        # silence (no stats line ever printed), so a capped run yielded NO
        # elimination-rate reading -- the callback makes every future timeout legible.
        progress !== nothing && pops % 100_000 == 0 && progress(:pops, pops, length(trace))
        p = gs[gi]
        (p === nothing || length(p.terms) < 2) && continue
        best = 0; bestc = zero(Q)
        for (e, c) in p.terms
            s = findall(!=(0), e)
            (length(s) == 1 && e[s[1]] == 1) || continue
            i = s[1]
            eliminated[i] && continue
            any(e2 !== e && e2[i] != 0 for (e2, _) in p.terms) && continue
            length(p.terms) - 1 <= max_terms || continue
            # power guard over the OCCURRENCE set only (cheap: |occ| is small)
            mp = 0
            for gj in occ[i]
                q = gs[gj]; q === nothing && continue
                for (e2, _) in q.terms
                    e2[i] > mp && (mp = e2[i])
                end
            end
            mp <= max_pow || continue
            best = i; bestc = c
            break
        end
        best == 0 && continue
        i, c = best, bestc
        rest = SPoly{Q}(nv, Dict(copy(e) => v for (e, v) in p.terms
                                 if !(length(findall(!=(0), e)) == 1 && e[i] == 1 &&
                                      sum(e) == 1)))
        expr = rest * spconst(nv, -1 / c)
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
            q2 = substitute(q, i, expr)
            newvars = isempty(q2.terms) ? Set{Int}() : _vars_of(q2)
            for v in setdiff(oldvars, newvars)
                delete!(occ[v], gj)
            end
            for v in setdiff(newvars, oldvars)
                push!(occ[v], gj)
            end
            gs[gj] = isempty(q2.terms) ? nothing : q2
            if gs[gj] !== nothing && !inqueue[gj]
                push!(queue, gj); inqueue[gj] = true
            end
        end
        empty!(occ[i])
    end
    red = SPoly{Q}[p for p in gs if p !== nothing]
    inconsistent = any(all(_isconst(e) for (e, _) in p.terms) for p in red)
    (red, trace, inconsistent)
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

end # module
