# Replayable completeness witnesses -- witness@v1 (docs/design/replayable-witnesses.md, S2/D1).
#
# EMITTER (Singular side, UNTRUSTED): after the engine computes a reduced Groebner basis G of the
# claim ideal I = <f_1..f_r>, `lift` produces cofactors c_ji with g_j = sum_i c_ji f_i; for
# emptiness-after-saturation claims a single identity bub^s = sum_i c_i f_i is emitted instead.
# Everything the emitter writes is a PROPOSAL -- the search stays outside the trust base.
#
# REPLAYER (SparsePolys side, TRUSTED ARITHMETIC ONLY): rebuilds the generators from N/F through
# the SAME backend-generic builders (`Solve._pentagon_gens` / `Solve._hexagon_gens` -- hash-bound,
# never read from the witness), then checks with textbook primitives and no Groebner engine:
#   1. G subset I         -- each cofactor identity, by direct multiply/sum/compare;
#   2. I subset <G>       -- each f_i reduces to 0 under multivariate division by G;
#   3. G is a GB          -- Buchberger: every S-polynomial reduces to 0;
#   4. the claim, combinatorially -- vdim = #standard monomials; emptiness = the single identity
#      bub^s in I (on the vanishing locus bub^s = 0 forces bub = 0, so {f = 0, bub != 0} is empty;
#      with bub = 1, s = 0 this is 1 in I: the variety is empty over EVERY field extension).
# Trust base of a replayed claim: Base rational arithmetic (+ Nemo cyclotomic-field arithmetic for
# hexagon witnesses) + SparsePolys + this file.  Singular exits the trust base for that claim.
module Witness

import Singular, Nemo, JSON, SHA
import ..Solve
using ..SparsePolys

# ---- shared canonical serialization (the emitter converts engine polys to SPoly FIRST, so the
# ---- byte-level generator hash is computed by the SAME code on both sides of the trust boundary)

_ser_c(c::Rational{BigInt}) = string(numerator(c)) * "/" * string(denominator(c))
_ser_c(c) = [_ser_c(Rational{BigInt}(Nemo.coeff(c, i))) for i in 0:(Nemo.degree(Nemo.parent(c)) - 1)]

ser_poly(p::SPoly) = [Any[_ser_c(c), copy(e)]
                      for (e, c) in sort!(collect(p.terms); lt = (a, b) -> mono_lt(:lex, a[1], b[1]))]

gens_sha(gens_sp) = SHA.bytes2hex(SHA.sha256(Solve._cjson([ser_poly(g) for g in gens_sp])))

"Singular polynomial -> SPoly{T} via the coefficient converter `conv`."
function sing2sp(p, nv::Int, conv, ::Type{T}) where {T}
    d = Dict{Vector{Int},T}()
    for (ev, c) in zip(Singular.exponent_vectors(p), Singular.coefficients(p))
        d[Vector{Int}(ev)] = conv(c)
    end
    SPoly{T}(nv, d)
end

function _convT(K)
    K === nothing ? (c -> Rational{BigInt}(Singular.QQ(c)), Rational{BigInt}) :
                    (c -> K(c), typeof(zero(K)))
end

_pq(s::AbstractString) = (p = split(s, "/"); parse(BigInt, p[1]) // parse(BigInt, p[2]))

"deserialize one polynomial; `K === nothing` reads QQ coefficients, else power-basis vectors of K."
function parse_poly(v, nv::Int, K)
    if K === nothing
        d = Dict{Vector{Int},Rational{BigInt}}()
        for t in v; d[Int.(t[2])] = _pq(t[1]); end
        return SPoly{Rational{BigInt}}(nv, d)
    end
    z = Nemo.gen(K)
    d = Dict{Vector{Int},typeof(zero(K))}()
    for t in v
        d[Int.(t[2])] = sum(K(_pq(t[1][i])) * z^(i - 1) for i in 1:length(t[1]); init = zero(K))
    end
    SPoly{typeof(zero(K))}(nv, d)
end

# ---- emitters (Singular side) ----

function _lift_rows(I, SM)
    Tm, rest = Singular.lift(I, SM)
    for j in 1:Singular.ngens(rest)
        all(iszero, Array(rest[j])) || error("lift left a nonzero remainder (G not in I?)")
    end
    [Array(Tm[j]) for j in 1:Singular.ngens(SM)]
end

function _write(path, doc)
    open(path, "w") do fh; write(fh, Solve._cjson(doc)); end
    Dict{String,Any}("file" => basename(path), "kind" => doc["claim"]["kind"],
                     "sha256" => SHA.bytes2hex(SHA.sha256(read(path))))
end

"""Emit a Groebner-basis witness for a 0-dimensional claim (`claim` e.g. Dict("vdim" => k)) over
the ideal <gens> in R.  Reduced GB + full cofactor matrix; the replayer re-derives dim/vdim
combinatorially, so the engine's own dim/vdim numbers are never stored as trusted content."""
function emit_gb(path, R, gens, claim; ordering::Symbol, system::String,
                 gauge_fixed::Bool = false, K = nothing, conductor::Int = 1)
    nv = Singular.nvars(R)
    conv, T = _convT(K)
    I = Singular.Ideal(R, gens)
    G = Singular.std(I; complete_reduction = true)
    rows = _lift_rows(I, G)
    fsp = [sing2sp(g, nv, conv, T) for g in gens]
    cof = Vector{Any}()
    for row in rows
        sr = Dict{String,Any}()
        for (i, c) in enumerate(row)
            iszero(c) || (sr[string(i)] = ser_poly(sing2sp(c, nv, conv, T)))
        end
        push!(cof, sr)
    end
    cl = Dict{String,Any}("kind" => "vdim"); merge!(cl, Dict(String(k) => v for (k, v) in claim))
    doc = Dict{String,Any}(
        "schema" => "witness@v1", "ordering" => String(ordering), "nvars" => nv,
        "coeff_field" => K === nothing ? "QQ" : Dict("cyclotomic" => conductor),
        "n_gens" => length(gens), "gens_sha256" => gens_sha(fsp),
        "context" => Dict{String,Any}("system" => system, "gauge_fixed" => gauge_fixed),
        "G" => [ser_poly(sing2sp(G[j], nv, conv, T)) for j in 1:Singular.ngens(G)],
        "cofactors" => cof, "claim" => cl)
    _write(path, doc)
end

"""Emit an EMPTINESS witness: find s with bub^s in <gens> (s = 0 / bub = 1 for a plain unit
ideal), lift the single cofactor row, and re-verify the identity in-engine before writing.
`degBound`: compute under a Singular degree bound (the W7 knife -- the bounded std is orders of
magnitude cheaper than the full one, and SOUNDNESS is untouched: the in-engine identity check
plus the engine-free replay validate the certificate regardless of GB completeness)."""
function emit_empty(path, R, gens; bub = nothing, smax::Int = 16, system::String,
                    gauge_fixed::Bool = false, pivot_index = nothing, K = nothing,
                    conductor::Int = 1, degBound = nothing,
                    context_extra = Dict{String,Any}())
    nv = Singular.nvars(R)
    conv, T = _convT(K)
    b = bub === nothing ? one(R) : bub
    I = Singular.Ideal(R, gens)
    if degBound === nothing
        G = Singular.std(I)
        Tm = nothing
    else
        # the W7 pipeline: lift_std TRACKS the transformation (G = I*Tm) during the BOUNDED
        # computation -- a plain bounded lift() explodes (its internal module GB ignores the
        # bound's benefit; observed: 90 min without finishing one pivot)
        G, Tm = Singular.with_degBound(() -> Singular.lift_std(I), degBound)
    end
    s = nothing
    for cand in 0:(isone(b) ? 0 : smax)
        if iszero(Singular.reduce(b^cand, G)); s = cand; break; end
    end
    s === nothing && error("no s <= $smax with bub^s in the ideal (claim not witnessable)")
    p = b^s
    row = if Tm === nothing
        _lift_rows(I, Singular.Ideal(R, [p]))[1]
    else                                                   # cofactors = Tm * division-quotient
        Q, rest, uu = Singular.division(Singular.Ideal(R, [p]), G)
        iszero(rest[1]) || error("bounded division left a remainder (raise degBound)")
        uv = Array(uu[1])
        isone(uv[1]) || error("division unit != 1 (unsupported normalization)")
        q = Array(Q[1])
        [begin
             acc = zero(R)
             for j in 1:Singular.ngens(G)
                 (iszero(q[j]) || iszero(Tm[i, j])) && continue
                 acc += Tm[i, j] * q[j]
             end
             acc
         end for i in 1:length(gens)]
    end
    acc = zero(R)
    for (i, c) in enumerate(row); acc += c * gens[i]; end
    acc == p || error("cofactor identity failed in-engine (lift misuse)")
    sr = Dict{String,Any}()
    for (i, c) in enumerate(row)
        iszero(c) || (sr[string(i)] = ser_poly(sing2sp(c, nv, conv, T)))
    end
    fsp = [sing2sp(g, nv, conv, T) for g in gens]
    context = Dict{String,Any}("system" => system, "gauge_fixed" => gauge_fixed,
                               "pivot_index" => pivot_index)
    for (k, v) in context_extra
        context[String(k)] = v
    end
    doc = Dict{String,Any}(
        "schema" => "witness@v1", "ordering" => "degrevlex", "nvars" => nv,
        "coeff_field" => K === nothing ? "QQ" : Dict("cyclotomic" => conductor),
        "n_gens" => length(gens), "gens_sha256" => gens_sha(fsp),
        "context" => context,
        "bub" => ser_poly(sing2sp(b, nv, conv, T)), "s" => s,
        "cofactors" => [sr], "claim" => Dict{String,Any}("kind" => "empty"))
    _write(path, doc)
end

"""Emit an emptiness witness for the presolve-reduced ideal.  The witness carries the exact
elimination trace in ORIGINAL variable indexing; replay reconstructs the original pentagon
generators, validates every elimination independently, rebuilds the cleared reduced ideal, and
only then checks the localized membership identity."""
function emit_localized_empty(path, R, gens; lambda, trace, kept, units,
                              gauge_fixed::Bool, saturation::String, smax::Int = 16)
    rows = [Dict{String,Any}("variable" => i, "expression" => ser_poly(expr))
            for (i, expr) in trace]
    tsha = SHA.bytes2hex(SHA.sha256(Solve._cjson(rows)))
    emit_empty(path, R, gens; bub = saturation == "localization" ? lambda : one(R),
               smax = smax, system = "pentagon_localized", gauge_fixed = gauge_fixed,
               context_extra = Dict{String,Any}(
                   "original_nvars" => (isempty(trace) ? length(kept) : trace[1][2].nv),
                   "kept_indices" => collect(Int, kept),
                   "unit_indices" => sort!(collect(Int, units)),
                   "trace" => rows, "trace_sha256" => tsha,
                   "saturation_element" => saturation))
end

# ---- sparse rebuilders (the replayer's INDEPENDENT reconstruction of the generators from N/F) ----

function _pentagon_sparse(labels, unit, Nc, gauge_fixed::Bool)
    keys = Solve.pentagon_keys(labels, unit, Nc)
    fixed = gauge_fixed ? Solve.gauge_fixed_keys(keys, labels, unit, Nc) : Int[]
    nv = max(length(keys), 1)
    T = Rational{BigInt}
    vars = [spvar(nv, i, one(T)) for i in 1:nv]
    U, gens = Solve._pentagon_gens(labels, unit, Nc, keys, fixed, vars, spzero(T, nv), spconst(nv, one(T)))
    (keys, nv, vars, U, gens)
end

"""hexagon generators on the sparse backend; returns (gens, nv, K, N) with K === nothing when the
F-values are all rational.  Mirrors `_hexagon_system`'s field-home logic through the SAME
`cyclotomic_home`, so emitter and replayer agree on the field or fail the conductor binding."""
function _hexagon_sparse(labels, unit, Nd, Ftab; maxN = 60)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, _, _, _ = Solve.Verify.fk_closure(labels, unit, Nc, Ftab)
    non = [x for x in labels if x != unit]
    rkeys = NTuple{3,String}[]
    for a in non, b in non, c in labels
        Nc(a, b, c) && push!(rkeys, (a, b, c))
    end
    m = length(rkeys)
    m == 0 && return nothing                               # trivial systems carry no witness
    home = Solve.cyclotomic_home(collect(values(Ftab)); maxN = maxN)
    home === nothing && return nothing                     # non-cyclotomic: no witness lane yet
    N, K, _, val2K = home
    nv = 2m
    T = K === nothing ? Rational{BigInt} : typeof(zero(K))
    one_c = K === nothing ? one(Rational{BigInt}) : one(K)
    Z = spzero(T, nv); O = spconst(nv, one_c)
    vars = [spvar(nv, i, one_c) for i in 1:nv]
    Zx, _ = Nemo.polynomial_ring(Nemo.QQ, "t")
    cocache = Dict{Nemo.QQBarFieldElem,SPoly{T}}()
    function co(v)
        iszero(v) && return Z
        get!(cocache, v) do
            mp = Nemo.minpoly(Zx, v)
            if Nemo.degree(mp) == 1
                q = Nemo.divexact(-Nemo.coeff(mp, 0), Nemo.coeff(mp, 1))
                return spconst(nv, K === nothing ? Rational{BigInt}(q) : K(q))
            end
            spconst(nv, val2K[v])
        end
    end
    gens = Solve._hexagon_gens(labels, unit, Nc, FK, rkeys, m, vars, Z, O, co)
    (gens, nv, K, N)
end

# ---- the replay core (trusted arithmetic only) ----

function _replay(doc, gens_sp::Vector{SPoly{T}}, K; expected_bub = nothing) where {T}
    nv = Int(doc["nvars"])
    ord = Symbol(doc["ordering"])
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}("replayed" => ok, "checks" => checks)
    checks["binding_gens_sha256"] = (gens_sha(gens_sp) == doc["gens_sha256"])
    checks["binding_n_gens"] = (length(gens_sp) == Int(doc["n_gens"]))
    (checks["binding_gens_sha256"] && checks["binding_n_gens"]) || return out(false)
    if doc["claim"]["kind"] == "empty"
        s = Int(doc["s"])
        bub = parse_poly(doc["bub"], nv, K)
        one_sp = spconst(nv, K === nothing ? one(Rational{BigInt}) : one(K))
        # SOUNDNESS BINDING: the stored bub must be the INDEPENDENTLY REBUILT saturation element
        # (claim: the bub-saturated locus is empty) or the constant 1 (the STRONGER claim 1 in I).
        # A witness whose bub is any other polynomial proves nothing and is rejected here.
        checks["binding_bub"] = (bub == one_sp) || (expected_bub !== nothing && bub == expected_bub)
        checks["binding_bub"] || return out(false)
        acc = spzero(T, nv)
        for (k, v) in doc["cofactors"][1]
            acc += parse_poly(v, nv, K) * gens_sp[parse(Int, k)]
        end
        checks["cofactor_identity_bub_s"] = (acc == (s == 0 ? one_sp : bub^s))
        return out(checks["cofactor_identity_bub_s"])
    end
    G = [parse_poly(v, nv, K) for v in doc["G"]]
    ok = true
    for (j, row) in enumerate(doc["cofactors"])            # 1. G subset I
        acc = spzero(T, nv)
        for (k, v) in row
            acc += parse_poly(v, nv, K) * gens_sp[parse(Int, k)]
        end
        if acc != G[j]
            ok = false
            break
        end
    end
    checks["cofactor_identities"] = ok
    ok || return out(false)
    checks["membership_reductions"] = all(iszero(reduce_full(f, G, ord)) for f in gens_sp)   # 2. I subset <G>
    checks["membership_reductions"] || return out(false)
    checks["buchberger"] = buchberger_certified(G, ord)    # 3. G is a Groebner basis
    checks["buchberger"] || return out(false)
    smc = standard_monomial_count(G, ord)                  # 4. the claim, combinatorially
    checks["standard_monomials"] = smc
    checks["claim_vdim"] = (smc !== nothing && smc == Int(doc["claim"]["vdim"]))
    out(checks["claim_vdim"])
end

"replay context binding: the coefficient field the witness declares, rebuilt independently."
function _field_of(doc)
    cf = doc["coeff_field"]
    cf == "QQ" && return (nothing, 1)
    N = Int(cf["cyclotomic"])
    K, _ = Nemo.cyclotomic_field(N)
    (K, N)
end

# ---- independent replay of the presolve elimination trace (dense Laurent SPoly form) ----

_spterm(nv::Int, e::Vector{Int}, c::T) where {T} =
    iszero(c) ? spzero(T, nv) : SPoly{T}(nv, Dict{Vector{Int},T}(copy(e) => c))

function _lpow(p::SPoly{T}, n::Int) where {T}
    n >= 0 || error("negative polynomial power in localized trace replay")
    out = spconst(p.nv, one(T))
    base = p
    k = n
    while k > 0
        isodd(k) && (out *= base)
        k >>= 1
        k > 0 && (base *= base)
    end
    out
end

"""All mathematically admissible expressions `x_i = q` exposed by one current generator under
the two presolve rules.  Engineering guards and greedy order are deliberately absent: replay
checks the exact transformation, not the proposal strategy."""
function _trace_candidates(p::SPoly{T}, i::Int, units::Set{Int}) where {T}
    ts = collect(p.terms)
    out = SPoly{T}[]
    # Rule 1: c*x_i + rest = 0, with x_i absent from rest.
    for (j, (e, c)) in enumerate(ts)
        (e[i] == 1 && count(!iszero, e) == 1) || continue
        all(k == j || ts[k][1][i] == 0 for k in eachindex(ts)) || continue
        rest = spzero(T, p.nv)
        for (k, (er, cr)) in enumerate(ts)
            k == j || (rest += _spterm(p.nv, er, cr))
        end
        push!(out, spconst(p.nv, -inv(c)) * rest)
    end
    # Rule 2: c1*x_i*u + c2*v = 0, with u a Laurent monomial in M1 units.
    if length(ts) == 2
        for j in 1:2
            e1, c1 = ts[j]; e2, c2 = ts[3 - j]
            (e1[i] == 1 && e2[i] == 0) || continue
            all(v == i || e1[v] == 0 || v in units for v in eachindex(e1)) || continue
            er = e2 .- e1
            er[i] += 1
            push!(out, _spterm(p.nv, er, -c2 / c1))
        end
    end
    unique(out)
end

"Exact Laurent substitution x_i := q; a negative occurrence of x_i is not an admissible step."
function _lsubst(p::SPoly{T}, i::Int, q::SPoly{T}) where {T}
    out = spzero(T, p.nv)
    for (e, c) in p.terms
        e[i] >= 0 || return nothing
        rest = copy(e); k = rest[i]; rest[i] = 0
        out += _spterm(p.nv, rest, c) * _lpow(q, k)
    end
    out
end

"Clear every negative exponent by one monomial multiplication, matching Presolve._clear_denoms."
function _clear_laurent(p::SPoly{T}) where {T}
    iszero(p) && return p
    shift = zeros(Int, p.nv)
    for e in keys(p.terms), i in eachindex(e)
        e[i] < 0 && (shift[i] = max(shift[i], -e[i]))
    end
    all(iszero, shift) && return p
    _spterm(p.nv, shift, one(T)) * p
end

function _compact(p::SPoly{T}, kept::Vector{Int}) where {T}
    gone = setdiff(1:p.nv, kept)
    all(all(e[i] == 0 for i in gone) for e in keys(p.terms)) || return nothing
    d = Dict{Vector{Int},T}()
    for (e, c) in p.terms
        d[e[kept]] = c
    end
    SPoly{T}(length(kept), d)
end

function _replay_localized_pentagon(doc, labels, unit, Nc)
    ctx = doc["context"]
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}("replayed" => ok, "checks" => checks)
    keys, nv, _, _, gens = _pentagon_sparse(labels, unit, Nc, Bool(ctx["gauge_fixed"]))
    checks["binding_original_nvars"] = (nv == Int(ctx["original_nvars"]))
    checks["binding_reduced_nvars"] = (Int(doc["nvars"]) == length(ctx["kept_indices"]))
    (checks["binding_original_nvars"] && checks["binding_reduced_nvars"]) || return out(false)

    rows = ctx["trace"]
    checks["binding_trace_sha256"] =
        SHA.bytes2hex(SHA.sha256(Solve._cjson(rows))) == ctx["trace_sha256"]
    checks["binding_trace_sha256"] || return out(false)
    trace = [(Int(r["variable"]), parse_poly(r["expression"], nv, nothing)) for r in rows]
    eliminated = [i for (i, _) in trace]
    kept = Int.(ctx["kept_indices"])
    checks["binding_kept_indices"] =
        (length(unique(eliminated)) == length(eliminated) &&
         kept == sort!(collect(setdiff(Set(1:nv), Set(eliminated)))))
    checks["binding_kept_indices"] || return out(false)

    units = Set(Int.(ctx["unit_indices"]))
    mathematical_units = Solve.m1_unit_keys(keys)
    checks["binding_m1_units"] = issubset(units, mathematical_units)
    checks["binding_m1_units"] || return out(false)
    # Every Laurent denominator in the stored trace must be an independently known M1 unit.
    denoms_ok = true
    for (_, q) in trace, e in Base.keys(q.terms), j in eachindex(e)
        if e[j] < 0 && !(j in units)
            denoms_ok = false
            break
        end
    end
    checks["binding_trace_denominators"] = denoms_ok
    checks["binding_trace_denominators"] || return out(false)

    current = [g for g in gens if !iszero(g)]
    steps_ok = true
    for (i, q) in trace
        (1 <= i <= nv && all(e[i] == 0 for e in Base.keys(q.terms))) ||
            (steps_ok = false; break)
        hit = findfirst(p -> any(c -> c == q, _trace_candidates(p, i, units)), current)
        if hit === nothing
            steps_ok = false
            break
        end
        next = SPoly{Rational{BigInt}}[]
        for (j, p) in enumerate(current)
            j == hit && continue
            p2 = _lsubst(p, i, q)
            if p2 === nothing
                steps_ok = false
                break
            end
            iszero(p2) || push!(next, p2)
        end
        steps_ok || break
        current = next
    end
    checks["trace_exact"] = steps_ok
    steps_ok || return out(false)

    compact = SPoly{Rational{BigInt}}[]
    for p in current
        q = _compact(_clear_laurent(p), kept)
        q === nothing && return out(false)
        iszero(q) || push!(compact, q)
    end
    reduced_nv = length(kept)
    one_q = one(Rational{BigInt})
    lambda = spconst(reduced_nv, one_q)
    for (j, i) in enumerate(kept)
        i in units && (lambda *= spvar(reduced_nv, j, one_q))
    end
    sat = String(ctx["saturation_element"])
    checks["binding_saturation_mode"] = sat in ("none", "localization")
    checks["binding_saturation_mode"] || return out(false)
    rep = _replay(doc, compact, nothing; expected_bub = lambda)
    merge!(checks, rep["checks"])
    Dict{String,Any}("replayed" => Bool(rep["replayed"]), "checks" => checks)
end

"""Replay a pentagon-system witness (R4 vdim / gauge-fixed emptiness / strata emptiness) against
N ALONE: rebuilds the generators from (labels, unit, Nc) via the shared builder, appends the
pivot variable for strata witnesses, rebuilds the bubble product independently, and runs the
check chain.  Returns the verdict Dict; "replayed" => true flips the claim's trust annotation
from "engine: Singular" to "replayed: SparsePolys"."""
function replay_pentagon(path::String, labels, unit, Nc)
    doc = JSON.parsefile(path)
    ctx = doc["context"]
    get(ctx, "system", "") == "pentagon_localized" &&
        return _replay_localized_pentagon(doc, labels, unit, Nc)
    K, _ = _field_of(doc)
    K === nothing || return Dict{String,Any}("replayed" => false, "checks" =>
        Dict{String,Any}("binding_field" => "pentagon witness must be over QQ"))
    keys, nv, vars, U, gens = _pentagon_sparse(labels, unit, Nc, Bool(ctx["gauge_fixed"]))
    checks0 = Dict{String,Any}("binding_nvars" => (nv == Int(doc["nvars"])))
    checks0["binding_nvars"] || return Dict{String,Any}("replayed" => false, "checks" => checks0)
    expected_bub = nothing
    if ctx["system"] == "strata"
        pi = Int(ctx["pivot_index"])
        gens = vcat(gens, [vars[pi]])
        expected_bub = Solve.bubble_product(labels, unit, Nc, U, spconst(nv, one(Rational{BigInt})))
    elseif ctx["system"] == "pentagon_slice" &&
           get(ctx, "saturation_element", "none") == "bubble"
        expected_bub = Solve.bubble_product(labels, unit, Nc, U,
                                            spconst(nv, one(Rational{BigInt})))
    end
    _replay(doc, gens, nothing; expected_bub = expected_bub)
end

"Replay a hexagon-system witness (vdim / emptiness) against (N, F) alone."
function replay_hexagon(path::String, labels, unit, Nd, Ftab; maxN = 60)
    doc = JSON.parsefile(path)
    K, N = _field_of(doc)
    sys = _hexagon_sparse(labels, unit, Nd, Ftab; maxN = maxN)
    sys === nothing && return Dict{String,Any}("replayed" => false, "checks" =>
        Dict{String,Any}("binding_system" => "no sparse hexagon system (trivial or non-cyclotomic)"))
    gens, nv, Kr, Nr = sys
    checks0 = Dict{String,Any}("binding_nvars" => (nv == Int(doc["nvars"])),
                               "binding_conductor" => (Kr === nothing ? (K === nothing) : (K !== nothing && N == Nr)))
    (checks0["binding_nvars"] && checks0["binding_conductor"]) ||
        return Dict{String,Any}("replayed" => false, "checks" => checks0)
    _replay(doc, gens, Kr === nothing ? nothing : K)
end

end # module
