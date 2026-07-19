"""The categorification SOLVER on the Julia exact core (ADR 0006 propose/verify; ADR 0012 D1).

Given a based ring (labels, unit, N) with NO F-symbols, PROPOSE F-symbols by solving the pentagon
equations -- untrusted (Singular Groebner `std` + Nemo QQBar root extraction) -- then CERTIFY each
candidate with the exact L0 pentagon checker (`Verify.verify_fusion_category`).  Trust rests on the
checker, not the solver.  All in-process and typed (Singular.jl, no subprocess) -- the banned
cross-stack-string pattern of ADR 0012 D2 is gone.  The exact-core dep set here is {Singular, Nemo,
Hecke} -- NOT full Oscar (Polymake, an unused polyhedral-geometry dep, fails to precompile on macOS
AND is pure trust-surface liability; cf. the post-verifier minimal-dependence review).

Pipeline:  pentagon_keys (unknowns) -> pentagon_system (Singular polys) + gauge_fixed_keys (-> 0-dim)
        -> Singular.std (lex GB) -> shape-position QQBar solutions -> Verify each.
"""
module Solve
include(joinpath(@__DIR__, "Verify.jl"))
using .Verify
import Singular, Nemo, JSON

const QQBAR = Nemo.QQBarField()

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

"""Indices of a maximal independent set of keys (pivot rows of the gauge action matrix); fixing those
F-symbols to 1 kills the gauge freedom so the pentagon ideal is 0-dimensional.  (Uses Nemo rref;
independent of the polynomial ring.)"""
function gauge_fixed_keys(keys, labels, unit, Nc)
    non = [x for x in labels if x != unit]
    verts = [(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
    vidx = Dict(v => i for (i, v) in enumerate(verts))
    M = Nemo.zero_matrix(Nemo.QQ, length(keys), max(length(verts), 1))
    for (r, (a, b, c, d, e, f)) in enumerate(keys)
        for (vv, s) in (((a, b, e), 1), ((e, c, d), 1), ((b, c, f), -1), ((a, f, d), -1))
            if vv[1] != unit && vv[2] != unit && haskey(vidx, vv)
                M[r, vidx[vv]] += s
            end
        end
    end
    rk, A = Nemo.rref(Nemo.transpose(M))
    fixed = Int[]
    for i in 1:rk                                          # one pivot column per independent row of M
        for j in 1:size(A, 2)
            if !Nemo.iszero(A[i, j]); push!(fixed, j); break; end   # break the INNER loop only
        end
    end
    fixed
end

"""The pentagon residues as Singular polynomials in a fresh lex QQ[x_1..x_k]. Returns (R, vars, gens):
the ring, the key-indexed variables, and the ideal generators (pentagon residues + the gauge-fix)."""
function pentagon_system(labels, unit, Nc, keys, fixed)
    n = max(length(keys), 1)
    R, vars = Singular.polynomial_ring(Singular.QQ, ["x$i" for i in 1:n]; ordering = :lex)
    U = Dict(k => vars[i] for (i, k) in enumerate(keys))
    Z = zero(R); O = one(R)
    function F(a, b, c, d, e, f)
        (Nc(a, b, e) && Nc(e, c, d) && Nc(b, c, f) && Nc(a, f, d)) || return Z
        a == unit && return (e == b && f == d) ? O : Z
        b == unit && return (e == a && f == c) ? O : Z
        c == unit && return (e == d && f == b) ? O : Z
        return get(U, (a, b, c, d, e, f), Z)
    end
    gens = Singular.elem_type(R)[]
    seen = Set{Singular.elem_type(R)}()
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
    R, vars, U, gens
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
function solutions_from_gb(G, nvars)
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
    # specialize p at `sub` (all vars > i known) to a univariate in x_i over QQBar
    function _specialize(p, i, sub)
        coeffs = Dict{Int,Nemo.QQBarFieldElem}()
        for (ev, c) in zip(Singular.exponent_vectors(p), Singular.coefficients(p))
            monval = QQBAR(1)
            for (j, e) in enumerate(ev)
                (j == i || e == 0) && continue
                monval *= sub[j]^e                         # j > i: already solved
            end
            coeffs[ev[i]] = get(coeffs, ev[i], QQBAR(0)) + QQBAR(_qq(c)) * monval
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
    sols
end

# ---- top level ----

"""Solve + return the F-symbol tables (Dict key -> QQBarFieldElem) proposed for a based ring, or
`nothing` if the gauge-fixed pentagon ideal is not 0-dim / not shape position (honest UNRESOLVED)."""
function solve_pentagon(labels, unit, Nc)
    keys = pentagon_keys(labels, unit, Nc)
    isempty(keys) && return [Dict{NTuple{6,String},Nemo.QQBarFieldElem}()]   # trivial ring: unique empty F
    fixed = gauge_fixed_keys(keys, labels, unit, Nc)
    R, vars, U, gens = pentagon_system(labels, unit, Nc, keys, fixed)
    # stdfglm = degrevlex std + FGLM conversion to the ring's lex ordering -- orders of magnitude
    # faster than a direct lex std on the larger pentagon systems (e.g. FR_3_1_0_3's 64 variables:
    # lex-direct grinds >15 min, stdfglm is seconds -- same escalation the Python Singular path used).
    # Fall back to direct std if it errors (stdfglm requires 0-dim).
    function _gb(I)
        try
            Gf = Singular.LibStandard.stdfglm(I)
            Gf.isGB = true   # library procs return plain ideals; the result IS a lex GB -- mark it
            Gf
        catch
            Singular.std(I)
        end
    end
    G = _gb(Singular.Ideal(R, gens))
    if Singular.dimension(G) != 0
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
        if !isone(bub)
            G = _gb(Singular.saturation(Singular.Ideal(R, gens), Singular.Ideal(R, bub))[1])
        end
        Singular.dimension(G) == 0 || return nothing
    end
    raw = solutions_from_gb(G, length(keys))
    raw === nothing && return nothing
    [Dict(keys[i] => get(sol, i, QQBAR(0)) for i in 1:length(keys)) for sol in raw]
end

# ---- emit the proposed (N, F) as a spec@v1 for the exact checker (propose -> verify handoff) ----

"An exact QQBar value as a spec@v1 algnum: {rat:[p,q]} when rational, else {coeffs (ascending int
minpoly), re, im} for the checker to rebuild the exact root."
function _serialize_qqbar(z)
    Zx, _ = Nemo.polynomial_ring(Nemo.ZZ, "t")
    mp = Nemo.minpoly(Zx, z)
    d = Nemo.degree(mp)
    if d == 1                                              # rational: minpoly c1*t + c0, z = -c0/c1
        return Dict("rat" => [-Int(Nemo.coeff(mp, 0)), Int(Nemo.coeff(mp, 1))])
    end
    w = Verify.Exact.cnum(z)
    return Dict("coeffs" => [Int(Nemo.coeff(mp, i)) for i in 0:d],
                "re" => real(w), "im" => imag(w))
end

"""Write a proposed categorification (labels, unit, N, F-table) as a `spec@v1` JSON (R empty) for the
exact pentagon checker.  The SOLVER proposes; `Verify.verify_fusion_category` on this file certifies."""
function emit_spec(labels, unit, Nd, ftab, path)
    N = [Any[a, b, c, n] for ((a, b, c), n) in Nd]
    F = Dict(join(k, "|") => _serialize_qqbar(v) for (k, v) in ftab)
    o = Dict("schema" => "spec@v1", "ring" => "solved", "cat" => "solved", "labels" => labels,
             "unit" => unit, "N" => N, "F" => F, "R" => Dict{String,Any}(),
             "unrecognised" => String[], "multiplicity_free" => true)
    open(path, "w") do fh; JSON.print(fh, o); end
    path
end

end # module
