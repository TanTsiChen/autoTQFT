# SparsePoly: the REPLAYER's polynomial layer (docs/design/replayable-witnesses.md).
# A deliberately minimal exact multivariate polynomial type over any exact coefficient field
# (Base Rational{BigInt} for QQ claims; a Nemo cyclotomic field for hexagon claims), with OUR OWN
# monomial order, division, S-polynomials and standard-monomial count -- the witness replay chain
# must not touch any Groebner ENGINE, only field arithmetic + this committed code.  Everything here
# is textbook (Cox-Little-O'Shea Ch.2) and small enough to audit line by line; the same primitives
# are the Lean lane's on-ramp (ADR 0013).
module SparsePolys

export SPoly, spzero, spconst, spvar, mono_lt, lead, reduce_full, s_poly, buchberger_certified,
       standard_monomial_count, standard_monomials

"exponent-dict polynomial: nv variables, terms = {exponent vector => NONZERO coefficient}."
struct SPoly{T}
    nv::Int
    terms::Dict{Vector{Int},T}
end

function _norm!(d::Dict{Vector{Int},T}) where {T}
    for k in collect(keys(d))                              # collect first: no delete-during-iteration
        iszero(d[k]) && delete!(d, k)
    end
    d
end

spzero(::Type{T}, nv::Int) where {T} = SPoly{T}(nv, Dict{Vector{Int},T}())
spconst(nv::Int, c::T) where {T} =
    iszero(c) ? spzero(T, nv) : SPoly{T}(nv, Dict{Vector{Int},T}(zeros(Int, nv) => c))
function spvar(nv::Int, i::Int, one_c::T) where {T}
    e = zeros(Int, nv); e[i] = 1
    SPoly{T}(nv, Dict{Vector{Int},T}(e => one_c))
end

Base.iszero(p::SPoly) = isempty(p.terms)
Base.:(==)(a::SPoly, b::SPoly) = a.nv == b.nv && a.terms == b.terms
Base.hash(p::SPoly, h::UInt) = hash(p.terms, hash(p.nv, h))

function Base.:+(a::SPoly{T}, b::SPoly{T}) where {T}
    d = Dict{Vector{Int},T}()
    for (k, v) in a.terms; d[copy(k)] = v; end
    for (k, v) in b.terms
        haskey(d, k) ? (d[k] += v) : (d[copy(k)] = v)
    end
    SPoly{T}(a.nv, _norm!(d))
end
Base.:-(a::SPoly{T}) where {T} = SPoly{T}(a.nv, Dict{Vector{Int},T}(copy(k) => -v for (k, v) in a.terms))
Base.:-(a::SPoly{T}, b::SPoly{T}) where {T} = a + (-b)
function Base.:*(a::SPoly{T}, b::SPoly{T}) where {T}
    d = Dict{Vector{Int},T}()
    for (ka, va) in a.terms, (kb, vb) in b.terms
        k = ka .+ kb
        haskey(d, k) ? (d[k] += va * vb) : (d[k] = va * vb)
    end
    SPoly{T}(a.nv, _norm!(d))
end
Base.copy(a::SPoly{T}) where {T} = SPoly{T}(a.nv, Dict{Vector{Int},T}(copy(k) => v for (k, v) in a.terms))
Base.:^(a::SPoly, n::Int) = Base.power_by_squaring(a, n)  # n=1 calls copy (Julia >= 1.12)

"monomial term c*x^e as an SPoly (internal helper for division)."
_term(nv::Int, e::Vector{Int}, c::T) where {T} = SPoly{T}(nv, Dict{Vector{Int},T}(copy(e) => c))

# ---- monomial orders: OUR definitions, matching Singular's lp / dp conventions ----

"a < b in `ord` (:lex with x1 > x2 > ...; :degrevlex = total degree, ties by rightmost-differing
exponent LARGER => smaller monomial -- the standard dp order)."
function mono_lt(ord::Symbol, a::Vector{Int}, b::Vector{Int})
    if ord === :lex
        @inbounds for i in 1:length(a)
            a[i] != b[i] && return a[i] < b[i]
        end
        return false
    elseif ord === :degrevlex
        da = sum(a); db = sum(b)
        da != db && return da < db
        @inbounds for i in length(a):-1:1
            a[i] != b[i] && return a[i] > b[i]
        end
        return false
    end
    error("unknown monomial order $ord")
end

"leading (monomial, coefficient) of a nonzero polynomial under `ord`."
function lead(p::SPoly, ord::Symbol)
    best = nothing
    for k in keys(p.terms)
        (best === nothing || mono_lt(ord, best, k)) && (best = k)
    end
    best === nothing && error("lead of zero polynomial")
    (best, p.terms[best])
end

_divides(m::Vector{Int}, by::Vector{Int}) = all(m[i] >= by[i] for i in 1:length(m))

# ---- multivariate division (the whole replay trust story reduces to this loop) ----

"""Fully reduce `p` modulo `gs` under `ord`: repeatedly cancel the leading term by the FIRST
divisor whose leading monomial divides it, else move it to the remainder.  Terminates because the
leading monomial strictly decreases in `ord` (a well-order on monomials).  Returns the remainder;
`p` is in the ideal iff the remainder is zero WHEN gs is a Groebner basis."""
function reduce_full(p::SPoly{T}, gs::Vector{SPoly{T}}, ord::Symbol) where {T}
    isempty(gs) && return p
    leads = [lead(g, ord) for g in gs]
    r = spzero(T, p.nv)
    cur = p
    while !iszero(cur)
        (lm, lc) = lead(cur, ord)
        hit = 0
        for (j, (gm, _)) in enumerate(leads)
            if _divides(lm, gm); hit = j; break; end
        end
        if hit == 0
            t = _term(p.nv, lm, lc)
            r += t; cur -= t
        else
            (gm, gc) = leads[hit]
            cur -= _term(p.nv, lm .- gm, lc // gc) * gs[hit]
        end
    end
    r
end

"S-polynomial of f and g under `ord` (lcm of leading monomials, leading terms cancelled)."
function s_poly(f::SPoly{T}, g::SPoly{T}, ord::Symbol) where {T}
    (fm, fc) = lead(f, ord); (gm, gc) = lead(g, ord)
    m = max.(fm, gm)
    _term(f.nv, m .- fm, inv(fc)) * f - _term(g.nv, m .- gm, inv(gc)) * g
end

"""Buchberger's criterion: `gs` is a Groebner basis under `ord` iff every S-polynomial reduces to
zero.  Pairs with COPRIME leading monomials are skipped by Buchberger's product criterion (their
S-polynomial always reduces to zero -- a theorem, not an engine shortcut).  Returns true/false."""
function buchberger_certified(gs::Vector{SPoly{T}}, ord::Symbol) where {T}
    leads = [lead(g, ord)[1] for g in gs]
    for i in 1:length(gs), j in (i + 1):length(gs)
        all(min(leads[i][t], leads[j][t]) == 0 for t in 1:gs[i].nv) && continue   # product criterion
        iszero(reduce_full(s_poly(gs[i], gs[j], ord), gs, ord)) || return false
    end
    true
end

# ---- the combinatorial claims (no algebra at all, per the witness design) ----

"The complete finite exponent box, or nothing when a variable remains unbounded."
function _standard_monomial_box(gs, ord)
    isempty(gs) && return nothing
    nv = gs[1].nv
    leads = [lead(g, ord)[1] for g in gs]
    bounds = fill(-1, nv)
    for lm in leads
        i = findfirst(!iszero, lm)
        i === nothing && return (leads, zeros(Int, nv))     # unit ideal
        if lm[i] > 0 && all(lm[t] == 0 for t in 1:nv if t != i)
            bounds[i] = bounds[i] < 0 ? lm[i] : min(bounds[i], lm[i])
        end
    end
    any(b -> b < 0, bounds) && return nothing              # some variable unbounded: not proven 0-dim
    (leads, bounds)
end

function _monomial_progress(progress, visited)
    if progress !== nothing && (visited == 1 || visited % 1024 == 0)
        try
            progress(visited)
        catch
        end
    end
end

"""Count the complete standard-monomial set without enumerating its members.

Within an exponent interval containing no leading exponent, precisely the same
generators divide the chosen prefix. Its width times the suffix count is exact;
the disjoint intervals cover the entire pure-power box. Empty active sets give
the remaining box volume directly. Counts use BigInt, not machine arithmetic.
`nothing` retains its positive-dimensional/unproved meaning. This counts scheme
length only after the caller has proved that gs is a Groebner basis.
"""
function standard_monomial_count(gs::Vector{SPoly{T}}, ord::Symbol;
                                 progress = nothing) where {T}
    box = _standard_monomial_box(gs, ord)
    box === nothing && return nothing
    leads, bounds = box
    nv, visited = length(bounds), 0
    function rec(active, i)
        visited += 1
        _monomial_progress(progress, visited)
        isempty(active) && return prod(BigInt.(bounds[i:end]); init = big(1))
        i > nv && return big(0)
        cuts = sort!(unique!(vcat(0, bounds[i],
            [lm[i] for lm in active if 0 < lm[i] < bounds[i]])))
        count = big(0)
        for j in 1:(length(cuts) - 1)
            selected = [lm for lm in active if lm[i] <= cuts[j]]
            # A lead supported on the assigned prefix kills this and all
            # larger exponents, never a surviving standard monomial.
            any(lm -> all(iszero, @view lm[(i+1):end]), selected) && break
            count += (cuts[j+1] - cuts[j]) * rec(selected, i+1)
        end
        count
    end
    rec(leads, 1)
end

"""Enumerate the standard monomials of a zero-dimensional Groebner basis.

This is the constructive companion to `standard_monomial_count`: it returns the exponent
vectors of the canonical quotient basis, sorted by the declared monomial order.  `nothing`
means that zero-dimensionality is not proved by pure powers in the leading ideal; the unit
ideal has the empty basis.  The routine uses only the independently replayed leading
monomials and is therefore suitable for quotient-algebra calculations in a witness replay.
"""
function standard_monomials(gs::Vector{SPoly{T}}, ord::Symbol;
                            progress = nothing) where {T}
    box = _standard_monomial_box(gs, ord)
    box === nothing && return nothing
    leads, bounds = box
    nv = length(bounds)
    basis = Vector{Vector{Int}}()
    e = zeros(Int, nv)
    function rec(i)
        if i > nv
            if !any(lm -> _divides(e, lm), leads)
                push!(basis, copy(e))
                _monomial_progress(progress, length(basis))
            end
            return
        end
        for x in 0:(bounds[i] - 1)
            e[i] = x
            if any(lm -> all(t <= i ? e[t] >= lm[t] : lm[t] == 0
                             for t in 1:nv), leads)
                e[i] = 0
                return
            end
            rec(i + 1)
        end
        e[i] = 0
    end
    rec(1)
    sort!(basis; lt = (a, b) -> mono_lt(ord, a, b))
    basis
end

end # module
