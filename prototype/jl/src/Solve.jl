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
fusion-category checker; `evidence` describes only the untrusted synthesis path."""
struct PentagonSolved <: PentagonOutcome
    solutions::Vector{FTable}
    evidence::Dict{String,Any}
end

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

"""Convert the Singular generators to SparsePolys, run the presolve knife (staged,
flushed progress -- probe #1 on R6_012 burned its budget in silence, so every stage
must be legible from runner.log even when a cap fires), print the reduction stats.
Returns (red_sparse, trace_dense, inconsistent, finished)."""
function _presolve_reduce(gens, nvv; units::Set{Int} = Set{Int}())
    t0 = time()
    sps = Vector{SparsePolys.SPoly{Rational{BigInt}}}(undef, length(gens))
    for (k, g) in enumerate(gens)
        sps[k] = Presolve.sp_from_terms(nvv,
                     collect(zip(Singular.exponent_vectors(g),
                                 (Rational{BigInt}(Singular.QQ(c))
                                  for c in Singular.coefficients(g)))))
        k % 20000 == 0 && (println("presolve: converted ", k, "/", length(gens),
                                   " gens  t=", round(time() - t0; digits = 1),
                                   "s"); flush(stdout))
    end
    println("presolve: conversion done, ", length(gens), " gens  t=",
            round(time() - t0; digits = 1), "s"); flush(stdout)
    pbudget = parse(Float64, get(ENV, "AUTOTQFT_PRESOLVE_BUDGET", "Inf"))
    red, trace, inc, fin = Presolve.presolve(sps;
        budget_s = pbudget,
        units = units,
        progress = (kind, pops, elims) ->
            (println("presolve: ", kind, " pops=", pops, " elims=", elims,
                     "  t=", round(time() - t0; digits = 1), "s");
             flush(stdout)))
    println("presolve: vars ", nvv, " -> ", nvv - length(trace),
            ", gens ", length(gens), " -> ", length(red),
            ", terms ", sum(length(p) for p in red; init = 0),
            fin ? "" : "  BUDGET-STOP(partial, exact)",
            inc ? "  INCONSISTENT-FLAG" : ""); flush(stdout)
    (red, trace, inc, fin)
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

"evaluate an ascending-coefficient (Int/Rational/String) vector as a polynomial at a QQBar point"
function _eval_coeffs_at(coeffs, tau)
    acc = QQBAR(0); pw = QQBAR(1)
    for c in coeffs
        acc += QQBAR(Nemo.QQ(c isa String ? parse(Rational{BigInt}, c) : Rational{BigInt}(c)))* pw
        pw *= tau
    end
    acc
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
    sols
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
    sols
end

"""FALLBACK extraction for a 0-dim lex GB that is NOT triangular (some variable led by no generator
alone, or the branch generator specializing to zero -- e.g. FR_4_1_0_5 / FR_5_1_0_1): decompose the
variety into TRIANGULAR components with Singular's triang.lib (Lazard's `triangL` on the REDUCED lex
GB is the standard entry; `triangLfak` / `triangM` are backups), run the regular-chain extractor on
each component, and UNION the solutions with exact QQBar dedup (components may share points).
All-or-nothing: if ANY component resists extraction the whole call returns `nothing` -- a partial
union would silently break the enumeration-completeness accounting -- so UNRESOLVED stays honest.
Runs only on the fallback path; the fast path never pays for the decomposition."""
function solutions_via_triang(G, nvars; conv = c -> QQBAR(_qq(c)))
    Gr = try
        Singular.std(G; complete_reduction = true)         # triang.lib REQUIRES a reduced lex GB
    catch
        return nothing
    end
    comps = nothing
    for decomp in (Singular.LibTriang.triangL, Singular.LibTriang.triangLfak, Singular.LibTriang.triangM)
        comps = try
            decomp(Gr)
        catch
            nothing
        end
        comps isa Vector && !isempty(comps) && break
        comps = nothing
    end
    comps === nothing && return nothing
    sols = Dict{Int,Nemo.QQBarFieldElem}[]
    for T in comps
        T isa Singular.sideal || return nothing
        # a unit-ideal component (nonzero constant generator) has an EMPTY variety: contributes nothing
        any(i -> !iszero(T[i]) && isempty(_vars_in(T[i])), 1:Singular.ngens(T)) && continue
        s = solutions_from_gb(T, nvars; conv = conv)
        s === nothing && return nothing                    # non-extractable component: stay honest
        append!(sols, s)
    end
    out = Dict{Int,Nemo.QQBarFieldElem}[]
    for s in sols
        any(t -> t == s, out) || push!(out, s)             # exact QQBar equality dedup across components
    end
    out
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
            tables = _extend_by_trace(raw0, trace, keys, nvv)
            isempty(tables) && return _unresolved(
                "all denominator-cleared candidates were spurious; localized emptiness unproved";
                evidence = Dict("engine" => "msolve", "presolve" => true,
                                "empty_candidate" => true))
            return PentagonSolved(tables,
                Dict{String,Any}("engine" => "msolve", "presolve" => true,
                                 "finished" => fin, "n_eliminated" => length(trace)))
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
            Dict{String,Any}("engine" => "msolve", "presolve" => false))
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
        red, trace, inc, fin = _presolve_reduce(gens, nvv; units = units)
        inc && return _unresolved("presolve contradiction flag has no replayed certificate";
            evidence = Dict("engine" => "presolve", "presolve" => true,
                            "finished" => fin, "n_eliminated" => length(trace)))
        kept = sort(collect(setdiff(Set(1:nvv), Set(t[1] for t in trace))))
        raw0 = nothing
        if isempty(kept)
            raw0 = isempty(red) ? [Dict{Int,Nemo.QQBarFieldElem}()] : nothing
            raw0 === nothing && return _unresolved("reduced system has no kept variables but is nontrivial";
                evidence = Dict("engine" => "singular", "presolve" => true))
        else
            S, ys = Singular.polynomial_ring(Singular.QQ,
                                             ["y$j" for j in 1:length(kept)];
                                             ordering = :lex)
            remap = Dict{Int,Int}(i => j for (j, i) in enumerate(kept))
            println("presolve: building reduced Singular ideal (vars=", length(kept),
                    ", gens=", length(red), ")"); flush(stdout)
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
                k % 20000 == 0 && (println("presolve: built ", k, "/", length(red));
                                   flush(stdout))
            end
            println("presolve: singular GB start (stdfglm, vars=", length(kept),
                    ")"); flush(stdout)
            I2 = Singular.Ideal(S, sgens)
            G2 = _gb(I2)
            d2 = Singular.dimension(G2)
            lambda = one(S)
            for (j, i) in enumerate(kept)
                i in units && (lambda *= ys[j])
            end
            context(saturation) = Dict{Symbol,Any}(
                :kind => :localized_slice, :ring => S, :gens => sgens,
                :trace => trace, :kept => kept, :units => units,
                :lambda => lambda, :saturation => saturation,
                :fixed => fixed, :finished => fin)
            if d2 == -1
                return PentagonEmptyCandidate(
                    Dict{String,Any}("engine" => "Singular", "method" => "reduced_ideal_dim",
                                     "dim" => -1, "presolve" => true,
                                     "finished" => fin, "n_eliminated" => length(trace)),
                    context(:none))
            elseif d2 != 0 && !isone(lambda)
                Gsat = _gb(Singular.saturation(I2, Singular.Ideal(S, lambda))[1])
                if Singular.dimension(Gsat) == -1
                    return PentagonEmptyCandidate(
                        Dict{String,Any}("engine" => "Singular",
                                         "method" => "reduced_localized_ideal_dim",
                                         "dim" => -1, "presolve" => true,
                                         "finished" => fin, "n_eliminated" => length(trace)),
                        context(:localization))
                end
            end
            d2 == 0 || return _unresolved("reduced pentagon ideal is not zero-dimensional";
                evidence = Dict("engine" => "Singular", "presolve" => true,
                                "dim" => d2, "finished" => fin,
                                "n_eliminated" => length(trace)))
            rr = solutions_from_gb(G2, length(kept))
            rr === nothing && (rr = solutions_via_triang(G2, length(kept)))
            rr === nothing && return _unresolved("reduced zero-dimensional solution extraction failed";
                evidence = Dict("engine" => "Singular", "presolve" => true, "dim" => d2))
            raw0 = [Dict{Int,Nemo.QQBarFieldElem}(kept[j] => get(sol, j, QQBAR(0))
                                                  for j in 1:length(kept)) for sol in rr]
            tables = _extend_by_trace(raw0, trace, keys, nvv)
            if isempty(tables)
                if !isone(lambda)
                    Gsat = _gb(Singular.saturation(I2, Singular.Ideal(S, lambda))[1])
                    if Singular.dimension(Gsat) == -1
                        return PentagonEmptyCandidate(
                            Dict{String,Any}("engine" => "Singular",
                                             "method" => "reduced_localized_ideal_dim",
                                             "dim" => -1, "presolve" => true,
                                             "finished" => fin, "n_eliminated" => length(trace)),
                            context(:localization))
                    end
                end
                return _unresolved(
                    "all reduced candidates were spurious but localized emptiness was not proved";
                    evidence = Dict("engine" => "Singular", "presolve" => true,
                                    "empty_candidate" => true))
            end
            return PentagonSolved(tables,
                Dict{String,Any}("engine" => "Singular", "presolve" => true,
                                 "finished" => fin, "n_eliminated" => length(trace)))
        end
        tables = _extend_by_trace(raw0, trace, keys, nvv)
        isempty(tables) && return _unresolved(
            "trace extension produced no checkable solution; localized emptiness unproved";
            evidence = Dict("engine" => "Singular", "presolve" => true,
                            "empty_candidate" => true))
        return PentagonSolved(tables,
            Dict{String,Any}("engine" => "Singular", "presolve" => true,
                             "finished" => fin, "n_eliminated" => length(trace)))
    end
    G = _gb(Singular.Ideal(R, gens))
    if Singular.dimension(G) == -1
        return PentagonEmptyCandidate(
            Dict{String,Any}("engine" => "Singular", "method" => "gauge_slice_dim",
                             "dim" => -1, "presolve" => false),
            Dict{Symbol,Any}(:kind => :plain_slice, :saturation => :none, :fixed => fixed))
    end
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
        if Singular.dimension(G) == -1
            return PentagonEmptyCandidate(
                Dict{String,Any}("engine" => "Singular",
                                 "method" => "gauge_slice_bubble_saturated_dim",
                                 "dim" => -1, "presolve" => false),
                Dict{Symbol,Any}(:kind => :plain_slice, :saturation => :bubble,
                                 :fixed => fixed))
        end
        Singular.dimension(G) == 0 || return _unresolved(
            "gauge-fixed pentagon ideal is not zero-dimensional after nondegeneracy saturation";
            evidence = Dict("engine" => "Singular", "presolve" => false,
                            "dim" => Singular.dimension(G)))
    end
    raw = solutions_from_gb(G, length(keys))
    # 0-dim but NOT triangular (the FR_4_1_0_5 / FR_5_1_0_1 shape): triangular-decomposition fallback
    raw === nothing && (raw = solutions_via_triang(G, length(keys)))
    raw === nothing && return _unresolved(
        "zero-dimensional pentagon solution extraction failed after triangular fallback";
        evidence = Dict("engine" => "Singular", "presolve" => false))
    isempty(raw) && return _unresolved(
        "solution extractor returned no tables without a no-completion certificate";
        evidence = Dict("engine" => "Singular", "presolve" => false,
                        "empty_candidate" => true))
    tables = FTable[Dict(keys[i] => get(sol, i, QQBAR(0)) for i in 1:length(keys)) for sol in raw]
    PentagonSolved(tables,
        Dict{String,Any}("engine" => "Singular", "presolve" => false))
end

# ---- R4: in-process completeness certification of the pentagon enumeration (ADR 0009) ----

"""Certify the pentagon enumeration COMPLETE: the number of DISTINCT solutions of the gauge-fixed
pentagon ideal must equal the number of extracted solutions.  In-process Singular (ADR 0012 -- this
retires the last banned subprocess-string path): a degrevlex `std` + `vdim` (count WITH multiplicity);
`vdim == extracted` already certifies (zero multiplicity), and only on a mismatch is the RADICAL
computed to separate multiplicity (vdim_radical == extracted) from PROVEN under-enumeration
(vdim_radical > extracted -- never silently absorbed).  Mirrors the solver's FAST path (the raw
gauge-fixed ideal); rings that needed the on-demand saturation retry are reported not-certified here
(their certificate belongs to the saturated ideal -- pending with the triangular-decomposition work)."""
function pentagon_completeness(labels, unit, Nc, extracted::Int; witness = nothing)
    keys = pentagon_keys(labels, unit, Nc)
    if isempty(keys)
        return Dict{String,Any}("dim" => 0, "vdim" => 1, "extracted" => extracted,
                                "certified" => extracted == 1, "method" => "trivial ring")
    end
    fixed = gauge_fixed_keys(keys, labels, unit, Nc)
    R, vars, U, gens = pentagon_system(labels, unit, Nc, keys, fixed; ordering = :degrevlex)
    # optional replayable-witness emission (flag-and-continue: an emission failure is RECORDED,
    # never allowed to touch the verdict -- the engine-cited certificate stands on its own)
    wit(f) = witness === nothing ? nothing :
             (try; f(); catch err; Dict{String,Any}("error" => sprint(showerror, err)); end)
    I = Singular.Ideal(R, gens)
    G = Singular.std(I)
    d = Singular.dimension(G)
    if d == -1
        ret = Dict{String,Any}("dim" => -1, "vdim" => 0, "extracted" => extracted,
                               "certified" => extracted == 0, "method" => "inconsistent (no solutions)")
        w = wit(() -> Witness.emit_empty(witness, R, gens; system = "pentagon", gauge_fixed = true))
        w === nothing || (ret["witness"] = w)
        return ret
    end
    d == 0 || return Dict{String,Any}("dim" => d, "extracted" => extracted, "certified" => false,
                                      "method" => "positive-dimensional (saturated-ideal certificate pending)")
    vd = Singular.vdim(G)
    if vd == extracted
        ret = Dict{String,Any}("dim" => 0, "vdim" => vd, "extracted" => extracted, "certified" => true,
                               "method" => "vdim == extracted (no multiplicity; radical not needed)")
        w = wit(() -> Witness.emit_gb(witness, R, gens, Dict{String,Any}("vdim" => vd);
                                      ordering = :degrevlex, system = "pentagon", gauge_fixed = true))
        w === nothing || (ret["witness"] = w)
        return ret
    end
    rad = Singular.LibPrimdec.radical(I)
    Gr = Singular.std(rad)
    vr = Singular.vdim(Gr)
    ret = Dict{String,Any}("dim" => 0, "vdim" => vd, "vdim_radical" => vr, "extracted" => extracted,
                           "certified" => vr == extracted,
                           "method" => vr == extracted ? "vdim_radical == extracted (multiplicity only)" :
                                       "UNDER-ENUMERATION PROVED: vdim_radical > extracted")
    witness === nothing ||                                 # honest engine residual, per the witness design
        (ret["witness"] = Dict{String,Any}("error" => "radical-path claim not witnessable yet (engine-cited)"))
    return ret
end

# ---- the hexagon solve over a cyclotomic coefficient field (tier 1 of the single-field ladder) ----

"""Exactly express every non-rational value in ONE cyclotomic field Q(zeta_N): search N <= maxN
(euler_phi-compatible), and for each value pick the root of its minpoly inside Q(zeta_N) that equals
the value EXACTLY in QQBar under the fixed embedding zeta_N -> root_of_unity(QQBAR, N).  Returns
(N, K, zqbar, val2K) with K === nothing when everything is rational, or `nothing` when some value is
NOT cyclotomic (the Hecke-compositum tier 2 -- the D5 certificate machinery -- is the planned next)."""
function cyclotomic_home(vals; maxN = 60)
    Zx, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    nonrat = Nemo.QQBarFieldElem[]
    degs = Int[]
    for v in vals
        iszero(v) && continue
        d = Nemo.degree(Nemo.minpoly(Zx, v))
        d == 1 && continue
        v in nonrat || (push!(nonrat, v); push!(degs, d))
    end
    isempty(nonrat) && return (1, nothing, nothing, Dict{Nemo.QQBarFieldElem,Any}())
    for N in 3:maxN
        phi = Int(Nemo.euler_phi(Nemo.ZZ(N)))
        all(d -> phi % d == 0, degs) || continue
        K, _ = Nemo.cyclotomic_field(N)
        zq = Nemo.root_of_unity(QQBAR, N)
        k2q(c) = sum(QQBAR(Nemo.coeff(c, i)) * zq^i for i in 0:(Nemo.degree(K) - 1); init = QQBAR(0))
        val2K = Dict{Nemo.QQBarFieldElem,Any}()
        ok = true
        for v in nonrat
            mpK = Nemo.change_base_ring(K, Nemo.minpoly(Zx, v))
            hit = nothing
            for (g, _) in Nemo.factor(mpK)
                Nemo.degree(g) == 1 || continue
                r = Nemo.divexact(-Nemo.coeff(g, 0), Nemo.coeff(g, 1))
                if k2q(r) == v                             # EXACT identification in QQBar
                    hit = r; break
                end
            end
            hit === nothing && (ok = false; break)
            val2K[v] = hit
        end
        ok && return (N, K, zq, val2K)
    end
    nothing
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
(nondegeneracy BUILT IN), coefficients in the cyclotomic home. Returns
(:nonfield,) | (:trivial,) | (R, vars, gens, m, rkeys, rational_only, K, zq, N)."""
function _hexagon_system(labels, unit, Nd, Ftab; ordering = :lex, maxN = 60)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, _, _, _ = Verify.fk_closure(labels, unit, Nc, Ftab)
    non = [x for x in labels if x != unit]
    rkeys = NTuple{3,String}[]
    for a in non, b in non, c in labels
        Nc(a, b, c) && push!(rkeys, (a, b, c))
    end
    m = length(rkeys)
    m == 0 && return (:trivial,)
    home = cyclotomic_home(collect(values(Ftab)); maxN = maxN)
    home === nothing && return (:nonfield,)
    N, K, zq, val2K = home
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
    (R, vars, gens, m, rkeys, rational_only, K, zq, N)
end

function solve_hexagon(labels, unit, Nd, Ftab; maxN = 60)
    br = Verify.verify_based_ring(labels, unit, Nd)     # rung-0 gate (same trust boundary as pentagon)
    br[1] == :PROVED || return (:INVALID_RING, string(br[1]) * ": " * br[2])
    sys = _hexagon_system(labels, unit, Nd, Ftab; ordering = :lex, maxN = maxN)
    sys === (:trivial,) && return [Dict{NTuple{3,String},Nemo.QQBarFieldElem}()]
    sys === (:nonfield,) && return :nonfield
    R, vars, gens, m, rkeys, rational_only, K, zq, _ = sys
    G = try
        Gf = Singular.LibStandard.stdfglm(Singular.Ideal(R, gens))
        Gf.isGB = true
        Gf
    catch
        Singular.std(Singular.Ideal(R, gens))
    end
    dG = Singular.dimension(G)
    dG == -1 && return Dict{NTuple{3,String},Nemo.QQBarFieldElem}[]   # inconsistent: NO braidings (definitive)
    dG == 0 || return nothing
    conv = rational_only ? (c -> QQBAR(_qq(c))) :
           (c -> begin
                e = K(c)
                sum(QQBAR(Nemo.coeff(e, i)) * zq^i for i in 0:(Nemo.degree(K) - 1); init = QQBAR(0))
            end)
    raw = solutions_from_gb(G, 2m; conv = conv)
    raw === nothing && return nothing
    [Dict(rkeys[i] => get(sol, i, QQBAR(0)) for i in 1:m) for sol in raw]
end

# ---- S2: the HEXAGON completeness certificate (the braiding-level analog of R4) ----

"""Certify the braiding enumeration COMPLETE for a certified F-table: the hexagon system's
distinct-solution count must equal the extracted braiding count.  Nondegeneracy is BUILT IN
(R*S = 1), and the hexagon layer has no gauge freedom of its own (the gauge was spent fixing F),
so unlike R4 this is a MODULI certificate directly -- no strata.  degrevlex std + vdim;
the radical is computed only on a vdim mismatch (multiplicity vs proven under-enumeration)."""
function hexagon_completeness(labels, unit, Nd, Ftab, extracted::Int; maxN = 60, witness = nothing)
    sys = _hexagon_system(labels, unit, Nd, Ftab; ordering = :degrevlex, maxN = maxN)
    sys === (:trivial,) && return Dict{String,Any}("dim" => 0, "vdim" => 1, "extracted" => extracted,
                                                   "certified" => extracted == 1, "method" => "trivial (no R-keys)")
    sys === (:nonfield,) && return Dict{String,Any}("certified" => false,
                                                    "method" => "non-cyclotomic F-values (Hecke tier-2 pending)")
    R, vars, gens, m, rkeys, rational_only, K, zq, condN = sys
    wit(f) = witness === nothing ? nothing :
             (try; f(); catch err; Dict{String,Any}("error" => sprint(showerror, err)); end)
    Kw = rational_only ? nothing : K
    I = Singular.Ideal(R, gens)
    G = Singular.std(I)
    d = Singular.dimension(G)
    if d == -1
        ret = Dict{String,Any}("dim" => -1, "vdim" => 0, "extracted" => extracted,
                               "certified" => extracted == 0, "method" => "inconsistent (no braidings)")
        w = wit(() -> Witness.emit_empty(witness, R, gens; system = "hexagon", K = Kw, conductor = condN))
        w === nothing || (ret["witness"] = w)
        return ret
    end
    d == 0 || return Dict{String,Any}("dim" => d, "extracted" => extracted, "certified" => false,
                                      "method" => "positive-dimensional hexagon ideal")
    vd = Singular.vdim(G)
    if vd == extracted
        ret = Dict{String,Any}("dim" => 0, "vdim" => vd, "extracted" => extracted, "certified" => true,
                               "method" => "vdim == extracted (no multiplicity; radical not needed)")
        w = wit(() -> Witness.emit_gb(witness, R, gens, Dict{String,Any}("vdim" => vd);
                                      ordering = :degrevlex, system = "hexagon", K = Kw, conductor = condN))
        w === nothing || (ret["witness"] = w)
        return ret
    end
    rad = Singular.LibPrimdec.radical(I)
    Gr = Singular.std(rad)
    vr = Singular.vdim(Gr)
    ret = Dict{String,Any}("dim" => 0, "vdim" => vd, "vdim_radical" => vr, "extracted" => extracted,
                           "certified" => vr == extracted,
                           "method" => vr == extracted ? "vdim_radical == extracted (multiplicity only)" :
                                       "UNDER-ENUMERATION PROVED: vdim_radical > extracted")
    witness === nothing ||
        (ret["witness"] = Dict{String,Any}("error" => "radical-path claim not witnessable yet (engine-cited)"))
    return ret
end

# ---- S2: the R4 STRATIFICATION certificate (slice-complete -> moduli-complete) ----

"""Certify that the transverse gauge slice {pivot F = 1} misses NO stratum.  A pivot symbol's
vanishing is GAUGE-INVARIANT (gauge only rescales each F-symbol by a nonzero factor), so the
slice reaches every nondegenerate gauge orbit iff for EACH pivot i the locus
{pentagon, F_i = 0, nondegenerate} is EMPTY -- and a deeper stratum (several pivots zero) lies
inside a single-pivot locus, so per-pivot emptiness covers all strata (faithful port of the
Python #31 semantics).  The test runs on the UNGAUGED pentagon ideal (emptiness of a
gauge-invariant locus needs no slice); nondegeneracy enters as bubble-product saturation --
STRICTLY WEAKER than full F-matrix-determinant nondegeneracy, hence CONSERVATIVE: a dim = -1
verdict is sound a fortiori, and a surviving component is an honest not-certified, never a
false certificate."""
function pentagon_strata_certificate(labels, unit, Nc; witness_dir = nothing,
                                     knife_db = (2, 3, 4), knife_s = (1, 2, 4, 8),
                                     knife_only = false)
    keys = pentagon_keys(labels, unit, Nc)
    isempty(keys) && return Dict{String,Any}(
        "certified" => true, "pivots" => 0, "m1_pivots" => 0,
        "strata_pivots" => 0, "m1" => String[], "strata" => Any[],
        "method" => "trivial ring")
    fixed_all = gauge_fixed_keys(keys, labels, unit, Nc)
    units = m1_unit_keys(keys)
    fixed_m1 = [i for i in fixed_all if i in units]
    # A 1x1 F-block pivot is nonzero by M1, so its zero stratum contains no category
    # without any Groebner call.  Only higher-block pivots owe an explicit stratum witness.
    fixed = [i for i in fixed_all if !(i in units)]
    R, vars, U, gens = pentagon_system(labels, unit, Nc, keys, Int[]; ordering = :degrevlex)
    bub = bubble_product(labels, unit, Nc, U, one(R))
    strata = Vector{Dict{String,Any}}()
    allempty = true
    for i in fixed
        Igens = vcat(gens, [vars[i]])
        I = Singular.Ideal(R, Igens)
        # W7 KNIFE, bounded-membership FIRST: a degree-bounded std is orders of magnitude
        # cheaper than the full one, and finding bub^s (or 1) inside it PROVES the saturated
        # locus empty outright -- the full Groebner/saturation path below is only the fallback.
        d = nothing; sat_used = false; knife = nothing
        for db in knife_db
            Gb = Singular.with_degBound(() -> Singular.std(I), db)
            for s in (isone(bub) ? (0,) : Tuple(knife_s))
                if iszero(Singular.reduce(isone(bub) ? one(R) : bub^s, Gb))
                    d = -1; sat_used = !isone(bub); knife = (db, s)
                    break
                end
            end
            knife === nothing || break
        end
        if knife === nothing && !knife_only                # fallback: the full engine path
            G = Singular.std(I)
            d = Singular.dimension(G)
            if d != -1 && !isone(bub)
                G = Singular.std(Singular.saturation(I, Singular.Ideal(R, bub))[1])
                d = Singular.dimension(G)
                sat_used = true
            end
        end
        # knife-only miss: d stays `nothing` -- UNDECIDED, never an emptiness or a
        # survival claim (verdict discipline: a knife that missed proves nothing).
        allempty &= (d == -1)
        row = Dict{String,Any}("pivot" => join(keys[i], "|"), "dim" => d)
        knife === nothing || (row["bounded_membership"] = Dict("degBound" => knife[1], "s" => knife[2]))
        (knife === nothing && knife_only) && (row["knife_missed"] = true)
        if d == -1 && witness_dir !== nothing               # emptiness witness: bub^s in the ideal
            row["witness"] = try
                Witness.emit_empty(joinpath(witness_dir, "strata_pivot$(i).json"), R, Igens;
                                   bub = sat_used ? bub : one(R), system = "strata", pivot_index = i,
                                   degBound = knife === nothing ? nothing : knife[1])
            catch err
                Dict{String,Any}("error" => sprint(showerror, err))
            end
        end
        push!(strata, row)
    end
    nmiss = count(r -> get(r, "knife_missed", false), strata)
    Dict{String,Any}("certified" => allempty, "pivots" => length(fixed_all),
                     "m1_pivots" => length(fixed_m1),
                     "strata_pivots" => length(fixed),
                     "m1" => [join(keys[i], "|") for i in fixed_m1],
                     "strata" => strata,
                     "knife_ladder" => Dict{String,Any}("db" => collect(knife_db),
                                                        "s" => collect(knife_s),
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

"""Write a proposed categorification (labels, unit, N, F-table, optional R-table) as a `spec@v1`
JSON for the exact checkers.  The SOLVER proposes; `Verify.verify_fusion_category` /
`Verify.verify_modular` on this file certify.  CANONICAL serialization: byte-identical output
for identical content (N rows sorted, object keys sorted)."""
function emit_spec(labels, unit, Nd, ftab, path;
                   rtab = Dict{NTuple{3,String},Nemo.QQBarFieldElem}(),
                   ring = "solved", cat = "solved")
    N = [Any[a, b, c, n] for ((a, b, c), n) in sort(collect(Nd))]
    F = Dict(join(k, "|") => _serialize_qqbar(v) for (k, v) in ftab)
    Rr = Dict(join(k, "|") => _serialize_qqbar(v) for (k, v) in rtab)
    o = Dict("schema" => "spec@v1", "ring" => ring, "cat" => cat, "labels" => labels,
             "unit" => unit, "N" => N, "F" => F, "R" => Rr,
             "unrecognised" => String[], "multiplicity_free" => true)
    open(path, "w") do fh; write(fh, _cjson(o)); end
    path
end

include(joinpath(@__DIR__, "Witness.jl"))                  # replayable completeness witnesses (S2/D1)

"""Turn an engine-side empty candidate into a GLOBAL no-categorification theorem, or fail closed.

Route B (the currently produced route):
  1. replay a plain or localized emptiness witness on the gauge slice;
  2. use M1 for every 1x1-block pivot;
  3. emit and replay an ungauged, bubble-nondegenerate emptiness witness for every remaining
     pivot-zero stratum.

The function returns `PentagonProvedEmpty` only when every required witness replays.  Any engine
failure, missing witness, or uncovered stratum returns `PentagonUnresolved`."""
function certify_no_categorification(labels, unit, Nc, candidate::PentagonEmptyCandidate,
                                     proofdir::String)
    mkpath(proofdir)
    public_ref(ref) = Dict{String,Any}("file" => joinpath(basename(proofdir), ref["file"]),
                                        "kind" => ref["kind"], "sha256" => ref["sha256"])
    ctx = candidate.proof_context
    slice_path = joinpath(proofdir, "slice_empty.json")
    slice_ref = nothing
    slice_replay = nothing
    try
        if ctx[:kind] == :localized_slice
            sat = ctx[:saturation] == :localization ? "localization" : "none"
            slice_ref = Witness.emit_localized_empty(
                slice_path, ctx[:ring], ctx[:gens];
                lambda = ctx[:lambda], trace = ctx[:trace], kept = ctx[:kept],
                units = ctx[:units], gauge_fixed = true, saturation = sat)
        elseif ctx[:kind] == :plain_slice
            keys = pentagon_keys(labels, unit, Nc)
            fixed = gauge_fixed_keys(keys, labels, unit, Nc)
            R, _, U, gens = pentagon_system(labels, unit, Nc, keys, fixed;
                                             ordering = :degrevlex)
            sat = get(ctx, :saturation, :none)
            bub = sat == :bubble ? bubble_product(labels, unit, Nc, U, one(R)) : one(R)
            slice_ref = Witness.emit_empty(
                slice_path, R, gens; bub = bub, system = "pentagon_slice",
                gauge_fixed = true,
                context_extra = Dict{String,Any}(
                    "saturation_element" => (sat == :bubble ? "bubble" : "none")))
        else
            return _unresolved("unsupported empty-candidate proof scope";
                evidence = Dict("stage" => "C4", "candidate" => candidate.evidence))
        end
        slice_replay = Witness.replay_pentagon(slice_path, labels, unit, Nc)
    catch
        return _unresolved("slice emptiness certificate emission or replay failed";
            evidence = Dict("stage" => "C4.slice", "candidate" => candidate.evidence))
    end
    get(slice_replay, "replayed", false) ||
        return _unresolved("slice emptiness witness did not replay";
            evidence = Dict("stage" => "C4.slice_replay", "candidate" => candidate.evidence))

    strata = try
        pentagon_strata_certificate(labels, unit, Nc; witness_dir = proofdir)
    catch
        return _unresolved("gauge-slice stratum certification failed";
            evidence = Dict("stage" => "C4.strata", "candidate" => candidate.evidence))
    end
    get(strata, "certified", false) ||
        return _unresolved("gauge slice is not proved to cover every nondegenerate orbit";
            evidence = Dict("stage" => "C4.strata", "candidate" => candidate.evidence,
                            "uncovered_strata" => count(r -> get(r, "dim", nothing) != -1,
                                                       get(strata, "strata", Any[]))))
    for row in get(strata, "strata", Any[])
        w = get(row, "witness", nothing)
        (w isa Dict && haskey(w, "file") && haskey(w, "sha256")) ||
            return _unresolved("a required pivot-zero stratum lacks an emptiness witness";
                evidence = Dict("stage" => "C4.strata_witness",
                                "candidate" => candidate.evidence))
        wp = joinpath(proofdir, w["file"])
        rep = try
            Witness.replay_pentagon(wp, labels, unit, Nc)
        catch
            Dict{String,Any}("replayed" => false)
        end
        get(rep, "replayed", false) ||
            return _unresolved("a pivot-zero stratum witness did not replay";
                evidence = Dict("stage" => "C4.strata_replay",
                                "candidate" => candidate.evidence))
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
