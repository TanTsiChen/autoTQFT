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
#   4. the claim -- vdim = #standard monomials; distinct geometric points = rank of the
#      quotient-algebra trace form in characteristic zero; emptiness = the identity bub^s in I
#      (on the vanishing locus bub^s = 0 forces bub = 0, so {f = 0, bub != 0} is empty; with
#      bub = 1, s = 0 this is 1 in I: the variety is empty over EVERY field extension).
# Trust base of a replayed claim: Base rational arithmetic (+ Nemo/Hecke
# exact number-field arithmetic for hexagon witnesses) + SparsePolys + this
# file.  Singular exits the trust base for that claim.
module Witness

import Singular, Nemo, JSON, SHA
import ..Solve
import ..Solve: CoefficientFields
using ..SparsePolys

const GENERATOR_CORE_THRESHOLD = 4096
const GENERATOR_CORE_STRATEGY = "term_count_geometric_prefix"
const BOUNDED_GB_ENGINE = "std"
const LARGE_WORKING_SET_GENERATORS = 32768
const MODULAR_SUPPORT_PRIME = 32003
const BOUNDED_MODULAR_SUPPORT_MIN_GENERATORS = 256

"""Best-effort operational observation; never influence a scientific path."""
function _emit_progress(progress, args...)
    progress === nothing && return nothing
    try
        progress(args...)
    catch
        nothing
    end
    nothing
end

# ---- shared canonical serialization.  The emitter and replayer produce the same byte stream
# ---- independently; the emitter streams one Singular polynomial at a time so hashing does not
# ---- require a second, dense-exponent copy of the complete generator system.

_ser_c(c::Rational{BigInt}) = string(numerator(c)) * "/" * string(denominator(c))
_ser_c(c) = [_ser_c(Rational{BigInt}(Nemo.coeff(c, i))) for i in 0:(Nemo.degree(Nemo.parent(c)) - 1)]

ser_poly(p::SPoly) = [Any[_ser_c(c), copy(e)]
                      for (e, c) in sort!(collect(p.terms); lt = (a, b) -> mono_lt(:lex, a[1], b[1]))]

"""Compact Laurent-polynomial encoding for presolve traces.  Trace expressions have original-ring
variable indices but only a few nonzero exponents; storing a full exponent vector per monomial made
R5_010 serialize hundreds of millions of redundant zeros."""
ser_trace_poly(p::SPoly) = [
    Any[_ser_c(c), [Any[i, k] for (i, k) in enumerate(e) if k != 0]]
    for (e, c) in sort!(collect(p.terms); lt = (a, b) -> mono_lt(:lex, a[1], b[1]))
]

"""Lexicographic comparison for sparse exponent vectors with increasing variable indices."""
function _sparse_mono_lt_lex(a, b)
    ia = 1
    ib = 1
    while ia <= length(a) || ib <= length(b)
        va = ia <= length(a) ? a[ia][1] : typemax(Int)
        vb = ib <= length(b) ? b[ib][1] : typemax(Int)
        v = min(va, vb)
        ka = va == v ? a[ia][2] : 0
        kb = vb == v ? b[ib][2] : 0
        ka != kb && return ka < kb
        va == v && (ia += 1)
        vb == v && (ib += 1)
    end
    false
end

function gens_sha(gens_sp; encoding = "dense_exponents@v1")
    if encoding == "sparse_stream@v1"
        ctx = SHA.SHA2_256_CTX()
        put(s) = SHA.update!(ctx, codeunits(s))
        put("autotqft-gens-sparse-stream@v1\n")
        put("G$(length(gens_sp))\n")
        for g in gens_sp
            terms = sort!(collect(g.terms);
                          lt = (a, b) -> mono_lt(:lex, a[1], b[1]))
            put("T$(length(terms))\n")
            for (e, c) in terms
                cs = Solve.canonical_json(_ser_c(c))
                put("C$(ncodeunits(cs)):")
                put(cs)
                pairs = [(i, k) for (i, k) in enumerate(e) if k != 0]
                put("M$(length(pairs))")
                for (i, k) in pairs
                    put(",$i:$k")
                end
                put("\n")
            end
        end
        return SHA.bytes2hex(SHA.digest!(ctx))
    end
    rows = if encoding == "dense_exponents@v1"
        [ser_poly(g) for g in gens_sp]
    elseif encoding == "sparse_monomials@v1"
        [ser_trace_poly(g) for g in gens_sp]
    else
        error("unsupported generator-hash encoding")
    end
    SHA.bytes2hex(SHA.sha256(Solve.canonical_json(rows)))
end

"""Hash Singular generators in the canonical sparse byte stream without materializing SPolys.

Each Singular polynomial is canonical already, but its engine term order need not be lexicographic,
so only that polynomial's sparse terms are buffered and sorted.  Peak auxiliary space is therefore
proportional to the largest generator, rather than `nvars * total_terms`.
"""
function singular_gens_sha(gens, conv; encoding = "sparse_stream@v1")
    encoding == "sparse_stream@v1" ||
        error("direct Singular hashing requires sparse_stream@v1")
    ctx = SHA.SHA2_256_CTX()
    put(s) = SHA.update!(ctx, codeunits(s))
    put("autotqft-gens-sparse-stream@v1\n")
    put("G$(length(gens))\n")
    for g in gens
        terms = Any[]
        for (ev, c) in zip(Singular.exponent_vectors(g), Singular.coefficients(g))
            m = Tuple{Int,Int}[]
            for (i, k) in enumerate(ev)
                k == 0 || push!(m, (i, Int(k)))
            end
            push!(terms, (m, conv(c)))
        end
        sort!(terms; lt = (a, b) -> _sparse_mono_lt_lex(a[1], b[1]))
        put("T$(length(terms))\n")
        for (m, c) in terms
            cs = Solve.canonical_json(_ser_c(c))
            put("C$(ncodeunits(cs)):")
            put(cs)
            put("M$(length(m))")
            for (i, k) in m
                put(",$i:$k")
            end
            put("\n")
        end
    end
    SHA.bytes2hex(SHA.digest!(ctx))
end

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

function _coeff_field_doc(K, conductor, field_descriptor)
    K === nothing && return "QQ"
    field_descriptor === nothing ?
        Dict{String,Any}("cyclotomic" => conductor) :
        field_descriptor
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

function parse_trace_poly(v, nv::Int)
    d = Dict{Vector{Int},Rational{BigInt}}()
    for t in v
        e = zeros(Int, nv)
        seen = Set{Int}()
        for pair in t[2]
            i, k = Int(pair[1]), Int(pair[2])
            (1 <= i <= nv && k != 0 && !(i in seen)) ||
                error("invalid sparse trace monomial")
            e[i] = k
            push!(seen, i)
        end
        d[e] = _pq(t[1])
    end
    SPoly{Rational{BigInt}}(nv, d)
end

# ---- emitters (Singular side) ----

"""Expose native lift/syzygy protocol only on an already observed route."""
function _observed_lift(worker, progress)
    (progress === nothing || !Solve.C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return worker()
    Singular.with_prot(worker, true)
end

function _lift_rows(I, SM; progress = nothing)
    Solve._c4_emit_progress(
        progress, "witness_lift_start", 1,
        Singular.ngens(I), Singular.ngens(SM), 0;
        input_count = Singular.ngens(I),
        candidate_count = Singular.ngens(SM))
    started = time_ns()
    Tm, rest = _observed_lift(
        () -> Singular.lift(I, SM), progress)
    for j in 1:Singular.ngens(rest)
        all(iszero, Array(rest[j])) || error("lift left a nonzero remainder (G not in I?)")
    end
    rows = [Array(Tm[j]) for j in 1:Singular.ngens(SM)]
    Solve._c4_emit_progress(
        progress, "witness_lift_returned", 1,
        Singular.ngens(I), length(rows), 0;
        input_count = Singular.ngens(I),
        candidate_count = length(rows),
        duration_nanoseconds = time_ns() - started)
    rows
end

function _observed_reduced_std(ideal, progress)
    worker = () -> Singular.std(ideal; complete_reduction = true)
    (progress === nothing || !Solve.C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return worker()
    Singular.with_prot(worker, true)
end

"""Hash an artifact as a byte stream without materializing a second copy."""
function file_sha256(path)
    open(path, "r") do io
        SHA.bytes2hex(SHA.sha256(io))
    end
end

function _write(path, doc)
    open(path, "w") do fh; write(fh, Solve.canonical_json(doc)); end
    Dict{String,Any}("file" => basename(path), "kind" => doc["claim"]["kind"],
                     "sha256" => file_sha256(path))
end

"""Reconstruct the public byte-bound reference for an already emitted witness.  Resume callers
must replay the witness independently before trusting this reference; this helper only avoids
re-running a successful exact-algebra emission after an outer process interruption."""
function existing_ref(path)
    doc = JSON.parsefile(path)
    Dict{String,Any}("file" => basename(path), "kind" => doc["claim"]["kind"],
                     "sha256" => file_sha256(path))
end

"""Emit a Groebner-basis witness for a 0-dimensional claim (`claim` e.g. Dict("vdim" => k)) over
the ideal <gens> in R.  Reduced GB + full cofactor matrix; the replayer re-derives dim/vdim
combinatorially, so the engine's own dim/vdim numbers are never stored as trusted content.
An optional already-computed `basis` is only a lifetime optimization: it is reduced again, lifted
against the complete generator ideal, and the independent replay still checks both ideal
inclusions and Buchberger's criterion."""
function emit_gb(path, R, gens, claim; ordering::Symbol, system::String,
                 gauge_fixed::Bool = false, K = nothing, conductor::Int = 1,
                 field_descriptor = nothing,
                 context_extra = Dict{String,Any}(),
                 basis = nothing,
                 progress = nothing)
    nv = Singular.nvars(R)
    conv, T = _convT(K)
    I = Singular.Ideal(R, gens)
    basis_input = basis === nothing ? I : basis
    basis_input_count = Singular.ngens(basis_input)
    Solve._c4_emit_progress(
        progress, "witness_reduced_basis_start", 1,
        basis_input_count, 0, 0;
        input_count = basis_input_count,
        basis_engine = "std_complete_reduction")
    basis_started = time_ns()
    G = _observed_reduced_std(basis_input, progress)
    Solve._c4_emit_progress(
        progress, "witness_reduced_basis_returned", 1,
        basis_input_count, Singular.ngens(G), 0;
        input_count = basis_input_count,
        basis_engine = "std_complete_reduction",
        duration_nanoseconds = time_ns() - basis_started)
    rows = _lift_rows(I, G; progress = progress)
    Solve._c4_emit_progress(
        progress, "witness_serialization_start", 1,
        Singular.ngens(G), 0, 0;
        input_count = Singular.ngens(G))
    serialization_started = time_ns()
    cof = Vector{Any}()
    for row in rows
        sr = Dict{String,Any}()
        for (i, c) in enumerate(row)
            iszero(c) || (sr[string(i)] = ser_poly(sing2sp(c, nv, conv, T)))
        end
        push!(cof, sr)
    end
    cl = Dict{String,Any}("kind" => "vdim"); merge!(cl, Dict(String(k) => v for (k, v) in claim))
    context = Dict{String,Any}("system" => system, "gauge_fixed" => gauge_fixed)
    for (k, v) in context_extra
        context[String(k)] = v
    end
    doc = Dict{String,Any}(
        "schema" => "witness@v1", "ordering" => String(ordering), "nvars" => nv,
        "coeff_field" => _coeff_field_doc(
            K, conductor, field_descriptor),
        "n_gens" => length(gens), "gens_hash_encoding" => "sparse_stream@v1",
        "gens_sha256" => singular_gens_sha(gens, conv; encoding = "sparse_stream@v1"),
        "context" => context,
        "G" => [ser_poly(sing2sp(G[j], nv, conv, T)) for j in 1:Singular.ngens(G)],
        "cofactors" => cof, "claim" => cl)
    reference = _write(path, doc)
    Solve._c4_emit_progress(
        progress, "witness_serialization_returned", 1,
        Singular.ngens(G), Singular.ngens(G), 0;
        input_count = Singular.ngens(G),
        duration_nanoseconds = time_ns() - serialization_started)
    reference
end

function _membership_power(
        R, b, G, smax;
        progress = nothing,
        degBound = nothing,
        selected::Int = Singular.ngens(G))
    powers = 0:(isone(b) ? 0 : smax)
    if progress === nothing
        for cand in powers
            iszero(Singular.reduce(b^cand, G)) && return cand
        end
        return nothing
    end
    total = length(powers)
    for (ordinal, cand) in enumerate(powers)
        _emit_progress(
            progress,
            "attempt_membership_power[$ordinal/$total,s=$cand]",
            degBound, selected, cand, 0.0)
        started = time()
        worker = () -> iszero(Singular.reduce(b^cand, G))
        hit = (progress === nothing ||
               !Solve.C4_NATIVE_PROTOCOL_ENABLED[]) ?
              worker() : Singular.with_prot(worker, true)
        _emit_progress(
            progress,
            "done_membership_power[$ordinal/$total,s=$cand,hit=$hit]",
            degBound, selected, hit ? cand : nothing,
            time() - started)
        hit && return cand
    end
    nothing
end

"""Find an exact one-generator monomial membership identity `b^s = q*g_i`.

This is a linear scan over generator supports and does not invoke a Groebner
engine.  It is especially important after Laurent presolve: cleared generators
can contain large monomial factors in variables already known to be units, so a
localized contradiction may be a single exact divisibility check even when a
degree-bounded standard-basis heuristic misses it.
"""
function _direct_monomial_membership(
        R, gens, b, smax::Int; indices = eachindex(gens),
        required_power = nothing)
    smax >= 0 || error("monomial membership exponent bound must be nonnegative")
    required_power === nothing ||
        (0 <= required_power <= smax) ||
        error("required monomial membership power is outside the declared range")
    bindices = collect(Int, indices)
    all(i -> i in eachindex(gens), bindices) ||
        error("monomial membership generator index is out of range")
    bevs = collect(Singular.exponent_vectors(b))
    length(bevs) == 1 || return nothing
    be = bevs[1]
    proposals = Tuple{Int,Int}[]
    for i in bindices
        evs = collect(Singular.exponent_vectors(gens[i]))
        length(evs) == 1 || continue
        ge = evs[1]
        minimum_s = 0
        possible = true
        for j in eachindex(ge)
            ge[j] == 0 && continue
            if be[j] == 0
                possible = false
                break
            end
            minimum_s = max(minimum_s, cld(Int(ge[j]), Int(be[j])))
        end
        possible || continue
        s = required_power === nothing ? minimum_s : Int(required_power)
        minimum_s <= s <= smax || continue
        push!(proposals, (s, i))
    end
    sort!(proposals)
    for (s, i) in proposals
        p = b^s
        divisible, quotient = Singular.divides(p, gens[i])
        divisible || continue
        quotient * gens[i] == p ||
            error("Singular returned an invalid exact monomial quotient")
        return (s = s, indices = [i],
                cofactors = [(i, quotient)])
    end
    nothing
end

function _singular_term(R, exponent, coefficient)
    builder = Singular.MPolyBuildCtx(R)
    Singular.push_term!(builder, coefficient, exponent)
    Singular.finish(builder)
end

"""Find a two-generator contradiction after localizing at a monomial `b`.

The recognized exact pattern is

    g = u*x,                 f = t + x*h,

where `u` and `t` are monomials in variables inverted by `b`.  For a
sufficiently large `s`, polynomial divisibility constructs

    b^s = A*f - B*g

directly.  No radical inference is trusted here: the returned cofactors are
accepted only after the polynomial identity is checked exactly.
"""
function _direct_localized_pair_membership(
        R, gens, b, smax::Int; indices = eachindex(gens),
        required_power = nothing)
    smax >= 0 || error("localized-pair exponent bound must be nonnegative")
    required_power === nothing ||
        (0 <= required_power <= smax) ||
        error("required localized-pair power is outside the declared range")
    selected = collect(Int, indices)
    all(i -> i in eachindex(gens), selected) ||
        error("localized-pair generator index is out of range")
    bevs = collect(Singular.exponent_vectors(b))
    length(bevs) == 1 || return nothing
    be = bevs[1]
    unit_variable = BitVector(e > 0 for e in be)
    any(unit_variable) || return nothing

    # A monomial u*x with exactly one nonlocalized variable, occurring linearly,
    # is an exact localized pivot for x.
    pivots = Dict{Int,Vector{Int}}()
    exponent_cache = Dict{Int,Vector{Vector{Int}}}()
    coefficient_cache = Dict{Int,Vector{Any}}()
    for i in selected
        evs = [Vector{Int}(ev) for ev in Singular.exponent_vectors(gens[i])]
        exponent_cache[i] = evs
        coefficient_cache[i] =
            Any[c for c in Singular.coefficients(gens[i])]
        length(evs) == 1 || continue
        outside = [j for j in eachindex(evs[1])
                   if evs[1][j] > 0 && !unit_variable[j]]
        length(outside) == 1 || continue
        v = only(outside)
        evs[1][v] == 1 || continue
        push!(get!(pivots, v, Int[]), i)
    end
    isempty(pivots) && return nothing

    candidates = Tuple{Int,Int,Int,Int}[]
    unit_term_index = Dict{Int,Int}()
    for i in selected
        evs = exponent_cache[i]
        length(evs) >= 2 || continue
        unit_terms = [k for k in eachindex(evs)
                      if all(evs[k][j] == 0 || unit_variable[j]
                             for j in eachindex(evs[k]))]
        length(unit_terms) == 1 || continue
        k0 = only(unit_terms)
        others = [k for k in eachindex(evs) if k != k0]
        common = Set(j for j in eachindex(evs[first(others)])
                     if evs[first(others)][j] > 0 && !unit_variable[j])
        for k in Iterators.drop(others, 1)
            intersect!(common, Set(j for j in eachindex(evs[k])
                                   if evs[k][j] > 0 && !unit_variable[j]))
        end
        for v in sort!(collect(common))
            haskey(pivots, v) || continue
            for pivot in pivots[v]
                push!(candidates, (length(evs), i, pivot, v))
                unit_term_index[i] = k0
            end
        end
    end
    sort!(unique!(candidates))
    powers = required_power === nothing ?
             collect(0:smax) : [Int(required_power)]
    power_cache = Dict(s => b^s for s in powers)
    best = nothing
    best_key = nothing
    for (_, fi, gi, _) in candidates
        k0 = unit_term_index[fi]
        t = _singular_term(
            R, exponent_cache[fi][k0], coefficient_cache[fi][k0])
        residual = gens[fi] - t
        for s in powers
            best_key === nothing || s <= best_key[1] || break
            p = power_cache[s]
            divides_t, A = Singular.divides(p, t)
            divides_t || continue
            divides_g, B = Singular.divides(A * residual, gens[gi])
            divides_g || continue
            row = [(fi, A), (gi, -B)]
            sum((c * gens[i] for (i, c) in row); init = zero(R)) == p ||
                error("localized-pair cofactor identity failed")
            cofactor_terms =
                sum(length(Singular.coefficients(c)) for (_, c) in row)
            key = (s, cofactor_terms, min(fi, gi), max(fi, gi))
            if best_key === nothing || key < best_key
                best_key = key
                best = (s = s, indices = sort!([fi, gi]),
                        cofactors = row)
            end
            break
        end
    end
    best
end

function _bounded_gb(I, degBound, engine::String; progress = nothing)
    engine in ("std", "slimgb") || error("unsupported bounded Groebner engine")
    Singular.with_degBound(
        () -> engine == "std" ?
              Solve._c4_observed_std(I, progress) :
              Solve._c4_observed_slimgb(I, progress),
        degBound)
end

"""Operational stop from an isolated, untrusted bounded-membership probe.

This exception carries no mathematical meaning.  The C4 caller catches it and
continues to the general exact route.
"""
struct BoundedProbeBudgetExceeded <: Exception
    seconds::Int
end

Base.showerror(io::IO, err::BoundedProbeBudgetExceeded) =
    print(io, "isolated bounded probe exceeded its ", err.seconds,
          " second operational budget")

"""Operational stop from an isolated unbounded exact unit-ideal proposer."""
struct ExactProbeBudgetExceeded <: Exception
    seconds::Int
end

Base.showerror(io::IO, err::ExactProbeBudgetExceeded) =
    print(io, "isolated exact proposer exceeded its ", err.seconds,
          " second operational budget")

const _BOUNDED_WATCHDOG_READY = Ref(false)
const _SIGKILL = 9

function _pid_exists(pid::Int)
    ccall(:kill, Cint, (Cint, Cint), Cint(pid), Cint(0)) == 0
end

function _reap_child_nohang(pid::Int)
    status = Ref{Cint}(0)
    ccall(
        :waitpid, Cint, (Cint, Ref{Cint}, Cint),
        Cint(pid), status, Cint(1))
end

"""Snapshot live direct children of this Julia worker.

`general.lib::watchdog` closes its fork link on timeout but, on supported
Singular builds, the compute child can remain runnable.  We identify that
direct child independently so returning to the exact fallback cannot overlap
two algebra kernels.
"""
function _direct_child_states()
    Sys.isunix() ||
        error("bounded-probe process isolation requires a POSIX process model")
    rows = Dict{Int,String}()
    output = read(`ps -axo pid=,ppid=,stat=`, String)
    parent = getpid()
    for line in eachline(IOBuffer(output))
        parts = split(strip(line))
        length(parts) == 3 || continue
        pid = tryparse(Int, parts[1])
        ppid = tryparse(Int, parts[2])
        (pid === nothing || ppid === nothing || ppid != parent) && continue
        # The short-lived ps process appears in its own snapshot but is gone
        # after read(...) returns; exclude it by liveness rather than command
        # spelling.
        _pid_exists(pid) || continue
        rows[pid] = parts[3]
    end
    rows
end

"""Kill every new watchdog child and wait until none remains runnable."""
function _cleanup_watchdog_children(before::Set{Int}; timeout_seconds = 5.0)
    deadline = time() + timeout_seconds
    while true
        current = _direct_child_states()
        targets = [
            (pid, state) for (pid, state) in current
            if !(pid in before)]
        isempty(targets) && return
        for (pid, state) in targets
            startswith(state, "Z") ||
                ccall(
                    :kill, Cint, (Cint, Cint),
                    Cint(pid), Cint(_SIGKILL))
            _reap_child_nohang(pid)
        end
        time() < deadline ||
            error("failed to terminate an isolated bounded-probe child")
        sleep(0.05)
    end
end

"""Serialize a parent-ring polynomial without depending on its variable names."""
function _watchdog_poly_expr(p)
    coeffs = Singular.coefficients(p)
    exponents = Singular.exponent_vectors(p)
    isempty(coeffs) && return "0"
    terms = String[]
    sizehint!(terms, length(coeffs))
    for (coefficient, exponent) in zip(coeffs, exponents)
        coefficient_expr = try
            num = numerator(coefficient)
            den = denominator(coefficient)
            isone(den) ? string(num) : string(num) * "/" * string(den)
        catch
            # Non-rational exact coefficient domains retain their native
            # Singular spelling.  Julia's rational `//` spelling is the one
            # representation that must not cross this parser boundary.
            replace(string(coefficient), "//" => "/")
        end
        factors = String["(" * coefficient_expr * ")"]
        for (i, power) in enumerate(exponent)
            power == 0 && continue
            push!(
                factors,
                power == 1 ? "var($i)" : "var($i)^$(Int(power))")
        end
        push!(terms, join(factors, "*"))
    end
    join(terms, "+")
end

"""Install the Singular-side probe used by `general.lib::watchdog`.

The library watchdog forks a second Singular process.  A killed Groebner
proposal therefore cannot poison the parent kernel, which remains available
for the required exact fallback.
"""
function _ensure_bounded_watchdog!()
    _BOUNDED_WATCHDOG_READY[] && return
    Singular.libSingular.call_interpreter(raw"""
proc autotqft_bounded_probe_v1(ideal I, poly b, int smax, int db, string engine)
{
  int olddb=degBound;
  degBound=db;
  ideal G;
  if (engine=="std") { G=std(I); }
  else { G=slimgb(I); }
  degBound=olddb;
  poly p=1;
  for (int s=0; s<=smax; s++)
  {
    if (reduce(p,G)==0) { return(s); }
    p=p*b;
  }
  return(-1);
}
proc autotqft_unit_ideal_probe_v1(ideal I, string engine)
{
  ideal G;
  if (engine=="std") { G=std(I); }
  else { G=slimgb(I); }
  if (reduce(1,G)==0) { return(1); }
  return(0);
}
proc autotqft_exact_membership_probe_v1(ideal I, poly b, int smax, string engine)
{
  ideal G;
  if (engine=="std") { G=std(I); }
  else { G=slimgb(I); }
  poly p=1;
  for (int s=0; s<=smax; s++)
  {
    if (reduce(p,G)==0) { return(s); }
    p=p*b;
  }
  return(-1);
}
""")
    _BOUNDED_WATCHDOG_READY[] = true
end

"""Run one exact membership proposal in a killable Singular child process."""
function _bounded_membership_probe_isolated(
        R, selected, b, smax, degBound, engine, timeout_seconds::Int)
    timeout_seconds > 0 ||
        throw(BoundedProbeBudgetExceeded(timeout_seconds))
    isempty(selected) &&
        error("isolated bounded probe requires at least one generator")
    engine in ("std", "slimgb") ||
        error("unsupported bounded Groebner engine")
    _ensure_bounded_watchdog!()
    ideal_expr =
        "ideal(" *
        join((_watchdog_poly_expr(g) for g in selected), ",") *
        ")"
    command =
        "autotqft_bounded_probe_v1(" * ideal_expr * ",(" *
        _watchdog_poly_expr(b) * ")," * string(smax) * "," *
        string(degBound) *
        ",\"" * engine * "\")"
    before = Set(keys(_direct_child_states()))
    result = try
        Singular.LibGeneral.watchdog(
            R, timeout_seconds, command)
    finally
        _cleanup_watchdog_children(before)
    end
    result == "Killed" &&
        throw(BoundedProbeBudgetExceeded(timeout_seconds))
    result isa Integer ||
        error("isolated bounded probe returned an unsupported result")
    value = Int(result)
    value == -1 && return nothing
    0 <= value <= smax ||
        error("isolated bounded probe returned an invalid exponent")
    value
end

"""Run an unbounded exact unit-ideal proposal in a killable Singular child.

A `true` result is still only a proposal: the caller must extract an exact
cofactor identity against the original generators and independently replay it.
A `false` result concerns only the selected subideal and cannot support a
scientific negative.  Timeout is purely operational.
"""
function _unit_ideal_probe_isolated(
        R, selected, engine, timeout_seconds::Int)
    timeout_seconds > 0 ||
        throw(ExactProbeBudgetExceeded(timeout_seconds))
    isempty(selected) &&
        error("isolated exact proposer requires at least one generator")
    engine in ("std", "slimgb") ||
        error("unsupported exact proposer Groebner engine")
    _ensure_bounded_watchdog!()
    ideal_expr =
        "ideal(" *
        join((_watchdog_poly_expr(g) for g in selected), ",") *
        ")"
    command =
        "autotqft_unit_ideal_probe_v1(" * ideal_expr *
        ",\"" * engine * "\")"
    before = Set(keys(_direct_child_states()))
    result = try
        Singular.LibGeneral.watchdog(
            R, timeout_seconds, command)
    finally
        _cleanup_watchdog_children(before)
    end
    result == "Killed" &&
        throw(ExactProbeBudgetExceeded(timeout_seconds))
    result isa Integer ||
        error("isolated exact proposer returned an unsupported result")
    Int(result) in (0, 1) ||
        error("isolated exact proposer returned an invalid result")
    Int(result) == 1
end

"""Run unbounded exact localized-membership discovery in a killable child.

The exponent limit only bounds this proposer.  A miss or timeout has no
scientific meaning and must fall through to a complete route.
"""
function _exact_membership_probe_isolated(
        R, selected, b, smax::Int, engine,
        timeout_seconds::Int)
    timeout_seconds > 0 ||
        throw(ExactProbeBudgetExceeded(timeout_seconds))
    smax >= 0 ||
        error("isolated exact proposer exponent bound must be nonnegative")
    isempty(selected) &&
        error("isolated exact proposer requires at least one generator")
    engine in ("std", "slimgb") ||
        error("unsupported exact proposer Groebner engine")
    _ensure_bounded_watchdog!()
    ideal_expr =
        "ideal(" *
        join((_watchdog_poly_expr(g) for g in selected), ",") *
        ")"
    command =
        "autotqft_exact_membership_probe_v1(" * ideal_expr *
        ",(" * _watchdog_poly_expr(b) * ")," * string(smax) *
        ",\"" * engine * "\")"
    before = Set(keys(_direct_child_states()))
    result = try
        Singular.LibGeneral.watchdog(
            R, timeout_seconds, command)
    finally
        _cleanup_watchdog_children(before)
    end
    result == "Killed" &&
        throw(ExactProbeBudgetExceeded(timeout_seconds))
    result isa Integer ||
        error("isolated exact proposer returned an unsupported result")
    value = Int(result)
    value == -1 && return nothing
    0 <= value <= smax ||
        error("isolated exact proposer returned an invalid exponent")
    value
end

function _bounded_membership_probe_with_deadline(
        R, selected, b, smax, degBound, engine, deadline;
        progress = nothing)
    deadline === nothing &&
        return _bounded_membership_probe(
            R, selected, b, smax, degBound, engine;
            progress = progress)
    remaining = ceil(Int, deadline - time())
    remaining > 0 || throw(BoundedProbeBudgetExceeded(0))
    _bounded_membership_probe_isolated(
        R, selected, b, smax, degBound, engine, remaining)
end

"""Run one untracked membership probe and release its Singular-owned working set immediately."""
function _bounded_membership_probe(
        R, selected, b, smax, degBound, engine;
        progress = nothing)
    I = Singular.Ideal(R, selected)
    G = nothing
    try
        G = _bounded_gb(I, degBound, engine; progress = progress)
        _membership_power(
            R, b, G, smax;
            progress = progress,
            degBound = degBound,
            selected = length(selected))
    finally
        G === nothing || finalize(G)
        finalize(I)
    end
end

"""Divide monomial content supported on the localization element.

For `g_i = u_i*q_i`, with every variable of `u_i` inverted by the squarefree
monomial `b`, the two generator systems define the same localized ideal.  The
returned `localization_power` is a uniform `k` such that every `u_i` divides
`b^k`, allowing any certificate over the `q_i` to be mapped back exactly to
the original generators.
"""
function _localized_unit_content_generators(R, selected, b)
    nv = Singular.nvars(R)
    bcoefficients = collect(Singular.coefficients(b))
    bexponents = collect(Singular.exponent_vectors(b))
    length(bcoefficients) == 1 && isone(bcoefficients[1]) &&
        length(bexponents) == 1 ||
        error("unit-content normalization requires a monic localization monomial")
    be = collect(Int, bexponents[1])
    all(power -> power in (0, 1), be) ||
        error("unit-content normalization requires a squarefree localization monomial")
    unit_variables = findall(==(1), be)
    isempty(unit_variables) &&
        return (
            generators = selected,
            factor_exponents = [zeros(Int, nv) for _ in selected],
            localization_power = 0,
            nontrivial = 0)

    normalized = Vector{eltype(selected)}(undef, length(selected))
    factor_exponents = Vector{Vector{Int}}(undef, length(selected))
    localization_power = 0
    nontrivial = 0
    for (i, generator) in enumerate(selected)
        coefficients = collect(Singular.coefficients(generator))
        exponents = collect(Singular.exponent_vectors(generator))
        if isempty(coefficients)
            normalized[i] = generator
            factor_exponents[i] = zeros(Int, nv)
            continue
        end
        factor = zeros(Int, nv)
        for variable in unit_variables
            factor[variable] = minimum(
                Int(exponent[variable]) for exponent in exponents)
        end
        any(!iszero, factor) && (nontrivial += 1)
        localization_power = max(localization_power, maximum(factor))
        builder = Singular.MPolyBuildCtx(R)
        for (coefficient, exponent) in zip(coefficients, exponents)
            reduced_exponent =
                [Int(exponent[j]) - factor[j] for j in 1:nv]
            all(>=(0), reduced_exponent) ||
                error("unit-content normalization produced a negative exponent")
            Singular.push_term!(builder, coefficient, reduced_exponent)
        end
        normalized[i] = Singular.finish(builder)
        factor_exponents[i] = factor
    end
    (
        generators = normalized,
        factor_exponents = factor_exponents,
        localization_power = localization_power,
        nontrivial = nontrivial)
end

"""Compute a tracked basis and return its transformation as a sparse module.

The pinned Singular.jl wrapper named `lift_std_sparse_transformation_matrix`
calls the dense `id_LiftStd` entry point and then copies that matrix into a
module.  LibSingular exposes `id_LiftStd_sparse`, which performs the same exact
tracked standard-basis computation but transfers the result directly as a
sparse module.  Avoiding that representation copy changes no algebraic
semantics; every selected transformation row is still checked below.
"""
function _lift_std_sparse_no_copy(
        M::Singular.sideal{S}; complete_reduction::Bool = false) where S
    R = Singular.base_ring(M)
    basis_ptr, transform_ptr = GC.@preserve M R begin
        Singular.libSingular.id_LiftStd_sparse(
            M.ptr, R.ptr, complete_reduction)
    end
    Singular.sideal{S}(R, basis_ptr), Singular.Module(R, transform_ptr)
end

function _observed_lift_std_sparse(I, progress)
    (progress === nothing || !Solve.C4_NATIVE_PROTOCOL_ENABLED[]) &&
        return _lift_std_sparse_no_copy(I)
    Singular.with_prot(() -> _lift_std_sparse_no_copy(I), true)
end

"""Carry exact provenance through one bounded standard-basis computation.

For moderate input width this is strictly preferable to first computing an
untracked basis and then asking `lift(I, target)` to rediscover the provenance:
the latter may enter a much larger syzygy computation even when the bounded
basis is already `[1]`.  A degree bound can make this computation incomplete,
but it cannot make the emitted identity false.  The target reduction, composed
transformation row, direct in-engine equality, and engine-free replay all have
to agree before the result is admitted.
"""
function _tracked_sparse_bounded_lift(
        R, selected, b, smax::Int, degBound::Int;
        required_power = nothing,
        progress = nothing)
    isempty(selected) &&
        error("tracked bounded lift requires at least one generator")
    required_power === nothing ||
        (0 <= required_power <= smax) ||
        error("required membership power is outside the declared range")
    I = Singular.Ideal(R, selected)
    G = nothing
    transformation = nothing
    membership_target = nothing
    quotient = nothing
    remainder = nothing
    unit = nothing
    try
        _emit_progress(
            progress, "tracked_basis_start", degBound,
            length(selected), required_power, 0.0)
        basis_started = time()
        G, transformation = Singular.with_degBound(
            () -> _observed_lift_std_sparse(I, progress), degBound)
        _emit_progress(
            progress, "tracked_basis_done", degBound,
            length(selected), required_power, time() - basis_started)
        s = required_power === nothing ?
            _membership_power(
                R, b, G, smax;
                progress = progress,
                degBound = degBound,
                selected = length(selected)) :
            Int(required_power)
        s === nothing &&
            error("tracked bounded basis did not prove the required membership")
        basis_size = Singular.ngens(G)
        println(
            "witness: tracked sparse bounded basis ", basis_size,
            " elements; reducing membership target")
        flush(stdout)
        p = b^s
        membership_target = Singular.Ideal(R, [p])
        _emit_progress(
            progress, "tracked_target_lift_start", degBound,
            length(selected), s, 0.0)
        lift_started = time()
        quotient, remainder, unit = _observed_lift(
            () -> Singular.lift(
                G, membership_target, true, true, true),
            progress)
        _emit_progress(
            progress, "tracked_target_lift_done", degBound,
            length(selected), s, time() - lift_started)
        all(iszero, Array(remainder[1])) ||
            error("tracked bounded reduction left a remainder (raise degBound)")
        isone(unit[1, 1]) ||
            error("tracked bounded reduction unit != 1")
        quotient_row = Array(quotient[1])
        length(quotient_row) == basis_size ||
            error("tracked bounded quotient has an invalid width")
        sum((quotient_row[j] * G[j] for j in eachindex(quotient_row));
            init = zero(R)) == p ||
            error("tracked bounded reduction returned an invalid identity")
        row = _sparse_transformation_row(
            transformation, quotient, basis_size, length(selected))
        sum((row[i] * selected[i] for i in eachindex(selected));
            init = zero(R)) == p ||
            error("tracked sparse bounded lift returned an invalid identity")
        (
            s = s,
            row = row,
            basis_size = basis_size,
            quotient_support = count(!iszero, quotient_row),
            lift_strategy = "tracked_sparse_bounded_basis")
    finally
        for object in (
                unit, remainder, quotient, membership_target,
                transformation, G, I)
            object === nothing || finalize(object)
        end
    end
end

"""Lift only the bounded-basis rows used by one exact membership quotient.

The untracked bounded basis is a proposer.  Exact division first writes the
target as a combination of a usually much smaller support of basis elements.
Only those supported basis elements are then lifted to the input generators.
The composed row is accepted only after a direct polynomial identity check, so
neither an incomplete degree-bounded basis nor a target-lift failure can create
a false certificate.
"""
function _quotient_support_target_lift(
        R, selected, b, smax::Int, degBound::Int, engine::String;
        required_power = nothing,
        progress = nothing)
    isempty(selected) &&
        error("quotient-support lift requires at least one generator")
    required_power === nothing ||
        (0 <= required_power <= smax) ||
        error("required membership power is outside the declared range")
    I = Singular.Ideal(R, selected)
    _emit_progress(
        progress, "quotient_basis_start", degBound,
        length(selected), required_power, 0.0)
    basis_started = time()
    G = _bounded_gb(I, degBound, engine; progress = progress)
    _emit_progress(
        progress, "quotient_basis_done", degBound,
        length(selected), required_power, time() - basis_started)
    s = required_power === nothing ?
        _membership_power(
            R, b, G, smax;
            progress = progress,
            degBound = degBound,
            selected = length(selected)) :
        Int(required_power)
    s === nothing &&
        error("bounded basis did not prove the required membership")
    basis_size = Singular.ngens(G)
    println(
        "witness: bounded basis ", basis_size,
        " elements; reducing membership target")
    flush(stdout)
    p = b^s
    membership_target = Singular.Ideal(R, [p])
    # `division(target, G)` tells LibSingular that G is not known to be a
    # standard basis and therefore computes std(G) again.  Here G is the
    # deliberately degree-bounded reducer set.  Reduce directly against that
    # fixed set while tracking coefficients.  A bounded set may miss a true
    # membership, but zero remainder plus both exact identities below is a
    # sufficient certificate and cannot create a false positive.
    _emit_progress(
        progress, "quotient_reduction_start", degBound,
        length(selected), s, 0.0)
    quotient_started = time()
    Q, rest, uu = _observed_lift(
        () -> Singular.lift(
            G, membership_target, true, true, true),
        progress)
    _emit_progress(
        progress, "quotient_reduction_done", degBound,
        length(selected), s, time() - quotient_started)
    all(iszero, Array(rest[1])) ||
        error("bounded tracked reduction left a remainder (raise degBound)")
    isone(uu[1, 1]) ||
        error("tracked-reduction unit != 1 (unsupported normalization)")
    quotient = Array(Q[1])
    length(quotient) == basis_size ||
        error("bounded membership quotient has an invalid width")
    sum((quotient[j] * G[j] for j in eachindex(quotient));
        init = zero(R)) == p ||
        error("bounded tracked reduction returned an invalid identity")
    used = findall(!iszero, quotient)
    isempty(used) &&
        error("zero quotient cannot represent a nonzero membership target")
    targets = [G[j] for j in used]
    coefficients = [quotient[j] for j in used]
    println(
        "witness: bounded basis ", basis_size,
        " elements; quotient support ", length(used))
    println(
        "witness: quotient basis indices=", join(used, ","),
        " target_terms=",
        join(
            (length(Singular.coefficients(target)) for target in targets),
            ","),
        " coefficient_terms=",
        join(
            (length(Singular.coefficients(coefficient))
             for coefficient in coefficients),
            ","))
    for (j, target) in enumerate(targets)
        if length(Singular.coefficients(target)) <= 4
            println("witness: quotient target ", j, " = ", target)
        end
    end
    flush(stdout)
    finalize(uu)
    finalize(rest)
    finalize(Q)
    finalize(membership_target)
    finalize(G)
    GC.gc(true)

    target_ideal = Singular.Ideal(R, targets)
    _emit_progress(
        progress, "quotient_target_lift_start", degBound,
        length(selected), s, 0.0)
    target_lift_started = time()
    lifted, lift_rest = Singular.with_degBound(
        () -> _observed_lift(
            () -> Singular.lift(I, target_ideal), progress),
        degBound)
    _emit_progress(
        progress, "quotient_target_lift_done", degBound,
        length(selected), s, time() - target_lift_started)
    Singular.ngens(lifted) == length(targets) ||
        error("target lift returned an invalid rank")
    for j in 1:Singular.ngens(lift_rest)
        all(iszero, Array(lift_rest[j])) ||
            error("target lift left a nonzero remainder")
    end
    combined = nothing
    for j in eachindex(targets)
        term = coefficients[j] * lifted[j]
        combined = combined === nothing ? term : combined + term
    end
    row = Array(combined)
    length(row) == length(selected) ||
        error("target lift returned an invalid row width")
    sum((row[i] * selected[i] for i in eachindex(selected));
        init = zero(R)) == p ||
        error("quotient-support target lift returned an invalid identity")
    finalize(lift_rest)
    finalize(lifted)
    finalize(target_ideal)
    finalize(I)
    (
        s = s,
        row = row,
        basis_size = basis_size,
        quotient_support = length(used),
        lift_strategy = "quotient_support_target_lift")
end

"""Apply a sparse lift transformation only to the quotient row used by a target."""
function _sparse_transformation_row(Tm, Q, basis_size::Int, input_size::Int)
    quotient = Singular.Matrix(Q)
    combined = nothing
    for j in 1:basis_size
        coefficient = quotient[j, 1]
        iszero(coefficient) && continue
        term = coefficient * Tm[j]
        combined = combined === nothing ? term : combined + term
    end
    combined === nothing &&
        error("zero quotient cannot represent a nonzero membership target")
    row = Array(combined)
    length(row) == input_size ||
        error("sparse lift transformation has an invalid rank")
    row
end

"""Use finite-field provenance only to propose a smaller exact `QQ` core.

The modular row has no proof status: characteristic reduction may erase
coefficients or select a support that does not work over `QQ`.  We therefore
recompute bounded membership over `QQ`, extract a fresh exact cofactor row on
that smaller core, expand it back to the complete input width, and check the
full polynomial identity.  Any modular miss, bad-prime effect, or exact
recheck failure returns `nothing` and leaves the complete exact route
mandatory.
"""
function _modular_support_exact_lift(
        R, selected, b, power::Int, smax::Int, degBound::Int,
        engine::String;
        progress = nothing)
    engine == "std" || return nothing
    length(selected) >= BOUNDED_MODULAR_SUPPORT_MIN_GENERATORS ||
        return nothing
    local_support = try
        _modular_membership_support(
            R, selected, b, power, degBound;
            prime = MODULAR_SUPPORT_PRIME,
            progress = progress)
    catch err
        (err isa InterruptException || err isa OutOfMemoryError) && rethrow()
        println(
            "witness: modular support proposer unavailable (",
            nameof(typeof(err)), "); retaining complete exact route")
        flush(stdout)
        nothing
    end
    GC.gc(true)
    (
        local_support !== nothing &&
        !isempty(local_support) &&
        length(local_support) < length(selected)
    ) || return nothing

    compact = selected[local_support]
    exact_power = try
        _bounded_membership_probe(
            R, compact, b, power, degBound, engine;
            progress = progress)
    catch err
        (err isa InterruptException || err isa OutOfMemoryError) && rethrow()
        nothing
    end
    if exact_power === nothing
        println(
            "witness: modular support ", length(local_support), "/",
            length(selected),
            " failed exact QQ recheck; retaining complete exact route")
        flush(stdout)
        return nothing
    end

    exact = try
        _tracked_sparse_bounded_lift(
            R, compact, b, smax, degBound;
            required_power = exact_power,
            progress = progress)
    catch tracked_error
        (
            tracked_error isa InterruptException ||
            tracked_error isa OutOfMemoryError
        ) && rethrow()
        try
            _quotient_support_target_lift(
                R, compact, b, smax, degBound, engine;
                required_power = exact_power,
                progress = progress)
        catch quotient_error
            (
                quotient_error isa InterruptException ||
                quotient_error isa OutOfMemoryError
            ) && rethrow()
            println(
                "witness: compact exact provenance extraction failed; ",
                "retaining complete exact route")
            flush(stdout)
            return nothing
        end
    end

    row = [zero(R) for _ in eachindex(selected)]
    for (local_index, original_index) in enumerate(local_support)
        row[original_index] = exact.row[local_index]
    end
    p = b^exact.s
    sum((row[i] * selected[i] for i in eachindex(selected));
        init = zero(R)) == p ||
        error("modular-support exact recheck returned an invalid full-width identity")
    println(
        "witness: modular support ", length(local_support), "/",
        length(selected), " passed exact QQ recheck")
    flush(stdout)
    (
        s = exact.s,
        row = row,
        basis_size = exact.basis_size,
        quotient_support = exact.quotient_support,
        lift_strategy =
            "modular_support_exact_" * exact.lift_strategy,
        modular_support_prime = MODULAR_SUPPORT_PRIME,
        modular_support_input = length(selected),
        modular_support_selected = length(local_support))
end

"""Select among exact bounded-provenance algorithms.

`tracked_basis_route_threshold` is an engineering routing threshold, never a
mathematical cap: both branches must produce the same kind of exact polynomial
identity and both are checked identically.  In the lower quarter of the
tracked-width band, where retained `QQ` provenance has shown coefficient
explosion, a finite-field row may propose a smaller support; only a fresh
exact `QQ` recheck can admit that compaction.  Wider systems keep the faster
complete sparse tracked-basis path instead of paying a time-for-space
compaction pass.  The quotient-support path remains available above the
tracked-width band, where retaining every input column can dominate the
standard-basis computation.
"""
function _bounded_exact_lift(
        R, selected, b, smax::Int, degBound::Int, engine::String;
        required_power = nothing,
        tracked_basis_route_threshold::Int = GENERATOR_CORE_THRESHOLD,
        progress = nothing)
    tracked_basis_route_threshold > 0 ||
        error("tracked-basis routing threshold must be positive")
    if engine == "std" &&
       length(selected) <= tracked_basis_route_threshold
        candidate_power = required_power
        compact_support_route = (
            length(selected) >=
                BOUNDED_MODULAR_SUPPORT_MIN_GENERATORS &&
            length(selected) <=
                tracked_basis_route_threshold ÷ 4
        )
        if candidate_power === nothing && compact_support_route
            candidate_power = _bounded_membership_probe(
                R, selected, b, smax, degBound, engine;
                progress = progress)
            candidate_power === nothing &&
                error(
                    "bounded basis did not prove the required membership")
        end
        if candidate_power !== nothing && compact_support_route
            compact = _modular_support_exact_lift(
                R, selected, b, Int(candidate_power), smax,
                degBound, engine; progress = progress)
            compact === nothing || return compact
        end
        return _tracked_sparse_bounded_lift(
            R, selected, b, smax, degBound;
            required_power = candidate_power,
            progress = progress)
    end
    _quotient_support_target_lift(
        R, selected, b, smax, degBound, engine;
        required_power = required_power,
        progress = progress)
end

"""Untrusted finite-field proposal for the support of one QQ identity.

The returned indices have no proof status.  Coefficients are reduced modulo a
prime, a sparse tracked bounded basis is formed there, and only the nonzero
input columns of the resulting target row are retained.  Callers must rerun
the membership calculation over `QQ`; witness emission and independent replay
also remain over `QQ`.  A bad prime, modular accident, or incomplete bounded
basis can therefore cause only a miss, never a false certificate.
"""
function _modular_membership_support(
        R, selected, b, power::Int, degBound::Int;
        prime::Int = MODULAR_SUPPORT_PRIME,
        progress = nothing)
    power >= 0 ||
        error("modular support target power must be nonnegative")
    degBound > 0 ||
        error("modular support degree bound must be positive")
    prime == MODULAR_SUPPORT_PRIME ||
        error("unsupported modular support characteristic")
    isempty(selected) &&
        error("modular support requires at least one generator")
    nv = Singular.nvars(R)
    K = Singular.Fp(prime)
    Rp, _ = Singular.polynomial_ring(
        K, ["mp$i" for i in 1:nv];
        ordering = :degrevlex)
    function reduce_poly(p)
        builder = Singular.MPolyBuildCtx(Rp)
        exponents = zeros(Int, nv)
        for (exponent, coefficient0) in zip(
                Singular.exponent_vectors(p),
                Singular.coefficients(p))
            coefficient =
                Rational{BigInt}(Singular.QQ(coefficient0))
            denominator_mod =
                Int(mod(denominator(coefficient), prime))
            denominator_mod == 0 &&
                error("modular support prime divides a denominator")
            numerator_mod =
                Int(mod(numerator(coefficient), prime))
            modular_coefficient =
                K(numerator_mod) // K(denominator_mod)
            fill!(exponents, 0)
            for i in 1:nv
                exponents[i] = Int(exponent[i])
            end
            Singular.push_term!(
                builder, modular_coefficient, exponents)
        end
        Singular.finish(builder)
    end
    modular_generators = reduce_poly.(selected)
    modular_target = reduce_poly(b^power)
    I = nothing
    G = nothing
    transformation = nothing
    target_ideal = nothing
    quotient = nothing
    remainder = nothing
    unit = nothing
    try
        I = Singular.Ideal(Rp, modular_generators)
        _emit_progress(
            progress, "modular_tracked_basis_start", degBound,
            length(selected), power, 0.0)
        basis_started = time()
        G, transformation = Singular.with_degBound(
            () -> _observed_lift_std_sparse(I, progress), degBound)
        _emit_progress(
            progress, "modular_tracked_basis_done", degBound,
            length(selected), power, time() - basis_started)
        target_ideal = Singular.Ideal(Rp, [modular_target])
        _emit_progress(
            progress, "modular_target_lift_start", degBound,
            length(selected), power, 0.0)
        lift_started = time()
        quotient, remainder, unit = _observed_lift(
            () -> Singular.lift(
                G, target_ideal, true, true, true),
            progress)
        _emit_progress(
            progress, "modular_target_lift_done", degBound,
            length(selected), power, time() - lift_started)
        all(iszero, Array(remainder[1])) || return nothing
        isone(unit[1, 1]) || return nothing
        row = _sparse_transformation_row(
            transformation, quotient,
            Singular.ngens(G), length(selected))
        sum(
            (row[i] * modular_generators[i]
             for i in eachindex(modular_generators));
            init = zero(Rp)) == modular_target ||
            error(
                "modular support transformation returned an invalid identity")
        support = findall(!iszero, row)
        isempty(support) ? nothing : support
    finally
        for object in (
                unit, remainder, quotient, target_ideal,
                transformation, G, I)
            object === nothing || finalize(object)
        end
    end
end

"""Find a deterministic generator prefix that already proves the bounded membership claim.

Tracking a transformation matrix across every generator can dominate the Groebner computation:
on the C4 R5_010 slice, 23,674 columns did not finish in 286 seconds, while the first proving
9,624-column prefix lifted in 0.144 seconds.  Sort by term count (stable index tie-break) and take
the first proving geometric prefix.  Deliberately do NOT minimize it: on the deterministic R5_010
system every geometric probe finished below 1.4 seconds, while an arbitrary negative midpoint in
a bisection could become a new Groebner wall.  The final sparse cofactor row uses indices in the
FULL generator list, so witness hash binding and replay semantics are unchanged."""
function _bounded_generator_core(R, gens, b, smax, degBound;
                                 strategy::String = GENERATOR_CORE_STRATEGY,
                                 priority::Vector{Int} = Int[],
                                 maximum_generators::Int = typemax(Int),
                                 gb_engine::String = BOUNDED_GB_ENGINE,
                                 deadline = nothing,
                                 progress = nothing)
    strategy == GENERATOR_CORE_STRATEGY ||
        error("unsupported bounded generator-core strategy")
    isempty(gens) && error("cannot prove membership from an empty generator list")
    maximum_generators > 0 ||
        error("bounded generator-core maximum must be positive")
    priority = sort!(unique(priority))
    all(i -> i in eachindex(gens), priority) ||
        error("generator-core priority index is out of range")
    pset = Set(priority)
    rest = sort!([i for i in eachindex(gens) if !(i in pset)];
                 by = i -> (length(Singular.coefficients(gens[i])), i))
    order = vcat(priority, rest)
    function probe(k)
        t0 = time()
        _emit_progress(progress, "attempt", degBound, k, nothing, 0.0)
        idx = order[1:k]
        s = _bounded_membership_probe_with_deadline(
            R, gens[idx], b, smax, degBound, gb_engine, deadline;
            progress = progress)
        _emit_progress(progress, "done", degBound, k, s, time() - t0)
        s
    end
    n = min(length(order), maximum_generators)
    length(priority) <= n ||
        error("bounded generator-core maximum excludes structural priority generators")
    # A nearly-full prefix can be much harder than the full ideal: the omitted
    # tail relations may be precisely the reductions that make the standard
    # basis small.  Once a geometric rung contains at least 90% of the allowed
    # generators, probe the full allowed set instead of paying for a
    # strictly smaller near-full anti-optimization.
    promote_near_full(k) = k < n && 10 * k >= 9 * n ? n : k
    hi = min(max(64, length(priority)), n)
    hi = promote_near_full(hi)
    found = probe(hi)
    while found === nothing
        hi == n && error("bounded generator prefixes do not prove the membership claim")
        hi = min(2 * hi, n)
        hi = promote_near_full(hi)
        found = probe(hi)
    end
    # The untracked discovery basis cannot supply cofactors and must not survive into the tracked
    # lift.  Return only the proving indices and exponent; both callers deliberately recompute the
    # small core with transformations enabled.
    (indices = order[1:hi], s = found)
end

"""Shrink a known proving generator set by deterministic delta debugging.

Every accepted deletion is followed by a fresh exact reduction of `b^s` to zero in the
degree-bounded basis of the smaller ideal.  A miss has no mathematical meaning and merely keeps
the generators.  Therefore compaction can change proposal cost but cannot create a false
membership candidate; the eventual emitted cofactor identity and independent replay remain the
scientific admission boundary."""
function _compact_membership_core(
        R, gens, b, smax::Int, degBound::Int, indices, known_s::Int;
        max_probes::Int = 64, gb_engine::String = BOUNDED_GB_ENGINE,
        deadline = nothing,
        progress = nothing)
    max_probes > 0 || error("core-compaction probe limit must be positive")
    active = unique(collect(Int, indices))
    (!isempty(active) && all(i -> i in eachindex(gens), active)) ||
        error("core-compaction indices are empty or out of range")
    known_s >= 0 || error("known membership exponent must be nonnegative")
    active_s = known_s
    granularity = 2
    probes = 0
    while length(active) > 1 && probes < max_probes
        nchunks = min(granularity, length(active))
        bounds = [floor(Int, (j - 1) * length(active) / nchunks) + 1
                  for j in 1:nchunks]
        push!(bounds, length(active) + 1)
        reduced = false
        for j in 1:nchunks
            probes >= max_probes && break
            lo, hi = bounds[j], bounds[j + 1] - 1
            trial = vcat(active[1:(lo - 1)], active[(hi + 1):end])
            isempty(trial) && continue
            t0 = time()
            s = _bounded_membership_probe_with_deadline(
                R, gens[trial], b, smax, degBound, gb_engine, deadline;
                progress = progress)
            probes += 1
            _emit_progress(
                progress, "compact_remove[$(hi - lo + 1)]", degBound,
                length(trial), s, time() - t0)
            if s !== nothing
                active = trial
                active_s = s
                granularity = max(2, granularity - 1)
                reduced = true
                break
            end
        end
        if !reduced
            granularity >= length(active) && break
            granularity = min(length(active), 2 * granularity)
        end
    end
    (indices = active, s = active_s, probes = probes)
end

"""Cheap, untrusted membership proposer.

Try an exact degree-bounded reduction without retaining a cofactor matrix.  A hit is only a
candidate core and exponent: every caller that makes a mathematical emptiness claim must
recompute a lifted identity over the exact coefficient field and replay it against the complete
generator list.  A bounded miss has no scientific meaning.
"""
function bounded_membership_candidate(R, gens; bub = nothing, smax::Int = 16,
                                      degree_bounds = (2, 3, 4, 6, 8),
                                      generator_core_strategy::String =
                                          GENERATOR_CORE_STRATEGY,
                                      generator_core_threshold::Int =
                                          GENERATOR_CORE_THRESHOLD,
                                      core_priority::Vector{Int} = Int[],
                                      search_strategy::String = "geometric_prefix",
                                      window_size::Int = 4096,
                                      window_min_generators::Int = 32768,
                                      core_compaction::String = "none",
                                      core_compaction_max_probes::Int = 64,
                                      core_compaction_max_generators::Int = 8192,
                                      maximum_generators::Int = typemax(Int),
                                      gb_engine::String = BOUNDED_GB_ENGINE,
                                      stage_budget_seconds::Int = 0,
                                      direct_only::Bool = false,
                                      progress = nothing)
    b = bub === nothing ? one(R) : bub
    isempty(degree_bounds) &&
        error("bounded membership degree ladder must not be empty")
    any(db -> db <= 0, degree_bounds) &&
        error("bounded membership degree bounds must be positive")
    search_strategy in ("geometric_prefix", "term_count_windows",
                        "adaptive_term_count", "priority_only") ||
        error("unsupported bounded membership search strategy")
    window_size > 0 || error("bounded membership window size must be positive")
    window_min_generators > 0 ||
        error("bounded membership window switch must be positive")
    core_compaction in ("none", "ddmin") ||
        error("unsupported bounded membership core compaction")
    core_compaction_max_probes > 0 ||
        error("core-compaction probe limit must be positive")
    core_compaction_max_generators > 0 ||
        error("core-compaction generator limit must be positive")
    maximum_generators > 0 ||
        error("bounded candidate generator maximum must be positive")
    gb_engine in ("std", "slimgb") ||
        error("unsupported bounded Groebner engine")
    stage_budget_seconds >= 0 ||
        error("bounded candidate stage budget must be nonnegative")
    deadline =
        stage_budget_seconds == 0 ? nothing : time() + stage_budget_seconds
    function result(db, s, idx; method::String = "bounded_gb")
        selected = collect(Int, idx)
        probes = 0
        compacted = false
        if method == "bounded_gb" && core_compaction == "ddmin" &&
           length(selected) > 1 &&
           length(selected) <= core_compaction_max_generators
            compact = try
                _compact_membership_core(
                    R, gens, b, smax, db, selected, s;
                    max_probes = core_compaction_max_probes,
                    gb_engine = gb_engine, deadline = deadline,
                    progress = progress)
            catch
                nothing
            end
            if compact !== nothing
                selected = compact.indices
                s = compact.s
                probes = compact.probes
                compacted = true
            end
        end
        (degBound = db, s = s, selected = length(selected),
         total = length(gens), indices = selected,
         method = method,
         core_compaction = compacted ? "ddmin" : "none",
         core_compaction_probes = probes)
    end
    direct_scope = search_strategy == "priority_only" ?
                   sort!(unique(core_priority)) : collect(eachindex(gens))
    direct = _direct_monomial_membership(
        R, gens, b, smax; indices = direct_scope)
    if direct !== nothing
        db = first(degree_bounds)
        _emit_progress(
            progress, "done_direct_monomial", db, 1, direct.s, 0.0)
        return result(
            db, direct.s, direct.indices; method = "direct_monomial")
    end
    direct_pair = _direct_localized_pair_membership(
        R, gens, b, smax; indices = direct_scope)
    if direct_pair !== nothing
        db = first(degree_bounds)
        _emit_progress(
            progress, "done_direct_localized_pair", db, 2,
            direct_pair.s, 0.0)
        return result(
            db, direct_pair.s, direct_pair.indices;
            method = "direct_localized_pair")
    end
    direct_only && return nothing
    if search_strategy == "priority_only"
        idx = sort!(unique(core_priority))
        isempty(idx) && return nothing
        all(i -> i in eachindex(gens), idx) ||
            error("bounded membership priority index is out of range")
        for db in degree_bounds
            t0 = time()
            _emit_progress(
                progress, "attempt_priority", db, length(idx), nothing, 0.0)
            s = try
                _bounded_membership_probe_with_deadline(
                    R, gens[idx], b, smax, db, gb_engine, deadline;
                    progress = progress)
            catch err
                err isa BoundedProbeBudgetExceeded && rethrow()
                nothing
            end
            _emit_progress(
                progress, "done_priority", db, length(idx), s, time() - t0)
            s === nothing || return result(db, s, idx)
        end
        return nothing
    end
    search_strategy = search_strategy == "adaptive_term_count" ?
                      (length(gens) >= window_min_generators ?
                       "term_count_windows" : "geometric_prefix") :
                      search_strategy
    if search_strategy == "term_count_windows"
        priority = sort!(unique(core_priority))
        pset = Set(priority)
        rest = sort!([i for i in eachindex(gens) if !(i in pset)];
                     by = i -> (length(Singular.coefficients(gens[i])), i))
        # Structural premises (gauge equations, pivot/product equation, or inverse
        # equations) belong in every independent term-count window.  The old disjoint
        # slicing placed them only in the first window, so later windows could not find a
        # short proof that used one structural premise plus a local polynomial block.
        # A hit without them would still have been sound, but the proposer search was
        # needlessly incomplete.
        for db in degree_bounds, lo in 1:window_size:max(length(rest), 1)
            hi = min(lo + window_size - 1, length(rest))
            chunk = isempty(rest) ? Int[] : rest[lo:hi]
            idx = vcat(priority, chunk)
            isempty(idx) && continue
            t0 = time()
            _emit_progress(
                progress, "attempt_window[$lo:$hi]", db,
                length(idx), nothing, 0.0)
            try
                s = _bounded_membership_probe_with_deadline(
                    R, gens[idx], b, smax, db, gb_engine, deadline;
                    progress = progress)
                _emit_progress(
                    progress, "done_window[$lo:$hi]", db,
                    length(idx), s, time() - t0)
                s === nothing || return result(db, s, idx)
            catch err
                err isa BoundedProbeBudgetExceeded && rethrow()
                _emit_progress(
                    progress, "failed_window[$lo:$hi]", db,
                    length(idx), nothing, time() - t0)
            end
        end
        return nothing
    end
    for db in degree_bounds
        try
            if length(gens) <= generator_core_threshold
                t0 = time()
                _emit_progress(
                    progress, "attempt", db,
                    length(gens), nothing, 0.0)
                s = _bounded_membership_probe_with_deadline(
                    R, gens, b, smax, db, gb_engine, deadline;
                    progress = progress)
                _emit_progress(
                    progress, "done", db,
                    length(gens), s, time() - t0)
                s === nothing ||
                    return result(db, s, collect(eachindex(gens)))
            else
                core = _bounded_generator_core(
                    R, gens, b, smax, db;
                    strategy = generator_core_strategy, priority = core_priority,
                    maximum_generators = maximum_generators,
                    gb_engine = gb_engine, deadline = deadline,
                    progress = progress)
                return result(db, core.s, core.indices)
            end
        catch err
            err isa BoundedProbeBudgetExceeded && rethrow()
            # A bounded proposer miss has no scientific meaning.  Continue only along the
            # declared finite ladder; the caller either runs its general solver or stays
            # unresolved.
        end
    end
    nothing
end

"""Emit an EMPTINESS witness: find s with bub^s in <gens> (s = 0 / bub = 1 for a plain unit
ideal), lift the single cofactor row, and re-verify the identity in-engine before writing.
`degBound`: compute under a Singular degree bound (the W7 knife -- the bounded std is orders of
magnitude cheaper than the full one, and SOUNDNESS is untouched: the in-engine identity check
plus the engine-free replay validate the certificate regardless of GB completeness)."""
function emit_empty(path, R, gens; bub = nothing, smax::Int = 16, system::String,
                    gauge_fixed::Bool = false, pivot_index = nothing, K = nothing,
                    conductor::Int = 1, degBound = nothing,
                    field_descriptor = nothing,
                    generator_core_strategy::String = GENERATOR_CORE_STRATEGY,
                    generator_core_threshold::Int = GENERATOR_CORE_THRESHOLD,
                    core_priority::Vector{Int} = Int[],
                    exact_core = nothing,
                    exact_power = nothing,
                    localized_unit_content::Bool = false,
                    bounded_gb_engine::String = BOUNDED_GB_ENGINE,
                    gens_sha256_override = nothing,
                    core_progress = nothing,
                    context_extra = Dict{String,Any}())
    generator_core_strategy == GENERATOR_CORE_STRATEGY ||
        error("unsupported generator-core strategy")
    generator_core_threshold > 0 ||
        error("generator-core threshold must be positive")
    exact_power === nothing ||
        exact_power >= 0 ||
        error("exact candidate power must be nonnegative")
    if gens_sha256_override !== nothing
        gens_sha256_override isa AbstractString &&
            occursin(r"^[0-9a-f]{64}$", gens_sha256_override) ||
            error("generator hash override is not a SHA-256 digest")
    end
    nv = Singular.nvars(R)
    conv, T = _convT(K)
    b = bub === nothing ? one(R) : bub
    effective_smax =
        exact_power === nothing ? smax : max(smax, Int(exact_power))
    declared_core = if exact_core === nothing
        collect(eachindex(gens))
    else
        # Preserve the deterministic proving order returned by the bounded
        # candidate search.  Re-sorting by original index leaves the ideal
        # unchanged but can replace its already-tested cheap Groebner path by a
        # much harder one.  Cofactors are still mapped back through these
        # original indices and checked against the full generator list.
        idx = unique(collect(Int, exact_core))
        (!isempty(idx) && all(i -> i in eachindex(gens), idx)) ||
            error("exact generator core is empty or out of range")
        idx
    end
    direct = _direct_monomial_membership(
        R, gens, b, effective_smax; indices = declared_core,
        required_power = exact_power)
    direct_strategy = "direct_monomial_division"
    if direct === nothing
        direct = _direct_localized_pair_membership(
            R, gens, b, effective_smax; indices = declared_core,
            required_power = exact_power)
        direct_strategy = "direct_localized_pair_identity"
    end
    active = collect(eachindex(gens))
    core_context = nothing
    if direct !== nothing
        active = direct.indices
        s = direct.s
        p = b^s
        row = direct.cofactors
        core_context = Dict{String,Any}(
            "strategy" => direct_strategy,
            "threshold" => generator_core_threshold,
            "discovery_gb" => "none",
            "lift_strategy" => "direct_exact_division",
            "priority" => length(core_priority),
            "selected" => length(active), "total" => length(gens))
    else
        # The bounded lane lifts only its proving core.  Constructing the full
        # |gens|-column ideal there was dead work and kept a second Singular copy of
        # high-rank systems alive through the transformation-matrix computation.
        normalization = nothing
        bounded_lift = nothing
        if degBound === nothing
            active = exact_core === nothing ?
                collect(eachindex(gens)) : declared_core
            full_I = Singular.Ideal(R, gens[active])
            G = Solve._c4_observed_std(full_I, core_progress)
            Tm = nothing
            core_context = Dict{String,Any}(
                "strategy" => exact_core === nothing ?
                    "full_unbounded" : "exact_candidate_core",
                "threshold" => generator_core_threshold,
                "discovery_gb" => "std",
                "lift_strategy" => "unbounded_exact_lift",
                "priority" => length(core_priority),
                "selected" => length(active),
                "total" => length(gens))
        else
            active = if exact_core !== nothing
                declared_core
            elseif length(gens) <= generator_core_threshold
                collect(eachindex(gens))
            else
                _bounded_generator_core(
                    R, gens, b, effective_smax, degBound;
                    strategy = generator_core_strategy, priority = core_priority,
                    gb_engine = bounded_gb_engine,
                    progress = core_progress).indices
            end
            normalization =
                localized_unit_content ?
                _localized_unit_content_generators(
                    R, gens[active], b) :
                nothing
            lift_generators =
                normalization === nothing ?
                gens[active] : normalization.generators
            bounded_lift = _bounded_exact_lift(
                R, lift_generators, b, effective_smax, Int(degBound),
                bounded_gb_engine;
                required_power =
                    normalization === nothing ? exact_power : nothing,
                tracked_basis_route_threshold =
                    generator_core_threshold,
                progress = core_progress)
            core_context = Dict{String,Any}(
                "strategy" => exact_core !== nothing ? "exact_candidate_core" :
                              length(gens) <= generator_core_threshold ?
                              "full_below_threshold" : generator_core_strategy,
                "threshold" => generator_core_threshold,
                "discovery_gb" => bounded_gb_engine,
                "lift_strategy" =>
                    normalization === nothing ?
                    bounded_lift.lift_strategy :
                    "localized_unit_content_" *
                    bounded_lift.lift_strategy,
                "priority" => length(core_priority),
                "selected" => length(active), "total" => length(gens))
            core_context["bounded_basis"] =
                bounded_lift.basis_size
            core_context["quotient_support"] =
                bounded_lift.quotient_support
            if hasproperty(bounded_lift, :modular_support_prime)
                core_context["support_proposer"] =
                    "finite_field_untrusted"
                core_context["modular_support_prime"] =
                    bounded_lift.modular_support_prime
                core_context["modular_support_input"] =
                    bounded_lift.modular_support_input
                core_context["modular_support_selected"] =
                    bounded_lift.modular_support_selected
                core_context["support_admission"] =
                    "fresh_exact_QQ_membership_and_full_width_identity"
            end
            if normalization !== nothing
                core_context["unit_content_generators"] =
                    normalization.nontrivial
                core_context["localization_power_shift"] =
                    normalization.localization_power
            end
        end
        s = if degBound === nothing
            exact_power === nothing ?
                _membership_power(
                    R, b, G, smax;
                    progress = core_progress,
                    degBound = degBound,
                    selected = length(active)) :
                Int(exact_power)
        else
            bounded_lift.s
        end
        s === nothing &&
            error("no s <= $smax with bub^s in the ideal (claim not witnessable)")
        p = b^s
        row = if degBound === nothing
            lifted = _lift_rows(full_I, Singular.Ideal(R, [p]))[1]
            [(active[i], c) for (i, c) in enumerate(lifted) if !iszero(c)]
        else
            combined = bounded_lift.row
            support = Tuple{Int,Any}[]
            if normalization === nothing
                for (i, gi) in enumerate(active)
                    c = combined[i]
                    iszero(c) || push!(support, (gi, c))
                end
            else
                normalized_accumulator = zero(R)
                raw_support = Tuple{Int,Int,Any}[]
                for (i, gi) in enumerate(active)
                    c = combined[i]
                    if !iszero(c)
                        normalized_accumulator +=
                            c * normalization.generators[i]
                        push!(raw_support, (i, gi, c))
                    end
                end
                normalized_accumulator == p ||
                    error("normalized cofactor identity failed in-engine")
                shift = normalization.localization_power
                b_exponent =
                    collect(Int, only(Singular.exponent_vectors(b)))
                bpower_exponent = shift .* b_exponent
                for (i, gi, c) in raw_support
                    multiplier_exponent =
                        bpower_exponent .-
                        normalization.factor_exponents[i]
                    all(>=(0), multiplier_exponent) ||
                        error(
                            "unit-content certificate cannot be lifted polynomially")
                    multiplier = _singular_term(
                        R, multiplier_exponent,
                        one(Singular.base_ring(R)))
                    push!(support, (gi, c * multiplier))
                end
                s += shift
                p = b^s
            end
            support
        end
    end
    acc = zero(R)
    for (i, c) in row
        acc += c * gens[i]
    end
    acc == p || error("cofactor identity failed in-engine (lift misuse)")
    sr = Dict{String,Any}()
    for (i, c) in row
        sr[string(i)] = ser_poly(sing2sp(c, nv, conv, T))
    end
    context = Dict{String,Any}("system" => system, "gauge_fixed" => gauge_fixed,
                               "pivot_index" => pivot_index)
    for (k, v) in context_extra
        context[String(k)] = v
    end
    core_context === nothing || (context["generator_core"] = core_context)
    doc = Dict{String,Any}(
        "schema" => "witness@v1", "ordering" => "degrevlex", "nvars" => nv,
        "coeff_field" => _coeff_field_doc(
            K, conductor, field_descriptor),
        "n_gens" => length(gens), "gens_hash_encoding" => "sparse_stream@v1",
        # A representation-native override is proposal data only.  It avoids
        # extracting dense exponent vectors back out of Singular when the
        # caller already owns the exact sparse generator list.  Independent
        # replay reconstructs that list from N and rejects any mismatch.
        "gens_sha256" =>
            gens_sha256_override === nothing ?
            singular_gens_sha(
                gens, conv; encoding = "sparse_stream@v1") :
            String(gens_sha256_override),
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
                              gauge_fixed::Bool, saturation::String, smax::Int = 16,
                              degBound = nothing,
                              generator_core_strategy::String =
                                  GENERATOR_CORE_STRATEGY,
                              generator_core_threshold::Int =
                                  GENERATOR_CORE_THRESHOLD,
                              exact_core = nothing,
                              exact_power = nothing,
                              gauge_complement = nothing,
                              bounded_gb_engine::String = BOUNDED_GB_ENGINE,
                              core_progress = nothing)
    rows = [Dict{String,Any}("variable" => i, "expression" => ser_trace_poly(expr))
            for (i, expr) in trace]
    tsha = SHA.bytes2hex(SHA.sha256(Solve.canonical_json(rows)))
    context = Dict{String,Any}(
        "original_nvars" => (isempty(trace) ? length(kept) : trace[1][2].nv),
        "kept_indices" => collect(Int, kept),
        "unit_indices" => sort!(collect(Int, units)),
        "trace_encoding" => "sparse_monomials@v1",
        "trace" => rows, "trace_sha256" => tsha,
        "saturation_element" => saturation)
    if gauge_complement !== nothing && !isempty(gauge_complement)
        context["gauge_mode"] = "c4_m1_complement"
        context["gauge_complement_indices"] =
            sort!(unique(collect(Int, gauge_complement)))
    end
    emit_empty(path, R, gens; bub = saturation == "localization" ? lambda : one(R),
               smax = smax, system = "pentagon_localized", gauge_fixed = gauge_fixed,
               degBound = degBound,
               generator_core_strategy = generator_core_strategy,
               generator_core_threshold = generator_core_threshold,
               exact_core = exact_core,
               exact_power = exact_power,
               bounded_gb_engine = bounded_gb_engine,
               core_progress = core_progress,
               context_extra = context)
end

function _toric_sparse_poly_document(p::Solve.Presolve.SP)
    [
        Any[_ser_c(coefficient),
            [Any[v, exponent] for (v, exponent) in monomial]]
        for (monomial, coefficient) in sort!(collect(p); by = t -> t[1])
    ]
end

function _toric_sparse_generators_sha(generators)
    # Preserve the historical canonical-JSON byte stream exactly, but feed it
    # to SHA incrementally.  Materializing the complete nested document first
    # made high-rank exact coefficients coexist with a second multi-gigabyte
    # decimal string during both emission and replay.
    ctx = SHA.SHA2_256_CTX()
    put(s) = SHA.update!(ctx, codeunits(s))
    put("[")
    for (generator_index, generator) in enumerate(generators)
        generator_index == 1 || put(",")
        put("[")
        terms = sort!(collect(generator); by = t -> t[1])
        for (term_index, (monomial, coefficient)) in enumerate(terms)
            term_index == 1 || put(",")
            put("[")
            put(Solve.canonical_json(_ser_c(coefficient)))
            put(",[")
            for (pair_index, (variable, exponent)) in enumerate(monomial)
                pair_index == 1 || put(",")
                put("[")
                put(string(variable))
                put(",")
                put(string(exponent))
                put("]")
            end
            put("]]")
        end
        put("]")
    end
    put("]")
    SHA.bytes2hex(SHA.digest!(ctx))
end

"""Hash native toric generators in the witness sparse-stream encoding.

This is byte-for-byte the same canonical stream as `singular_gens_sha`, but it
does not densify every exponent vector through the Singular wrapper.  The
digest remains untrusted emitter data: replay independently reconstructs the
generators from N and recomputes the stream.
"""
function _toric_sparse_stream_generators_sha(generators)
    ctx = SHA.SHA2_256_CTX()
    put(s) = SHA.update!(ctx, codeunits(s))
    put("autotqft-gens-sparse-stream@v1\n")
    put("G$(length(generators))\n")
    for generator in generators
        terms = sort!(
            collect(generator);
            lt = (a, b) -> _sparse_mono_lt_lex(a[1], b[1]))
        put("T$(length(terms))\n")
        for (monomial, coefficient) in terms
            cs = Solve.canonical_json(_ser_c(coefficient))
            put("C$(ncodeunits(cs)):")
            put(cs)
            put("M$(length(monomial))")
            for (variable, exponent) in monomial
                put(",$variable:$exponent")
            end
            put("\n")
        end
    end
    SHA.bytes2hex(SHA.digest!(ctx))
end

"""Build the ordinary-polynomial system for one localized toric branch.

The sparse branch presentation is reconstructed canonically by `Solve`; this
function only changes representation for the untrusted Singular proposer.
"""
function _toric_branch_singular_system(toric, branch)
    presentation = Solve._toric_branch_presentation(
        toric, branch.zero_variables, branch.nonzero_variables)
    presentation.nvars > 0 ||
        error("a variable-free surviving toric branch is not witnessable here")
    R, variables = Singular.polynomial_ring(
        Singular.QQ,
        ["tb$i" for i in 1:presentation.nvars];
        ordering = :degrevlex)
    generators = [
        Solve._singular_sparse_poly(R, p, presentation.nvars)
        for p in presentation.gens]
    bubble = prod(
        (variables[i] for i in sort!(collect(presentation.units)));
        init = one(R))
    (
        ring = R,
        generators = generators,
        bubble = bubble,
        presentation = presentation)
end

"""Complete transformed toric ideal in ordinary Singular coordinates.

Unlike a zero/nonzero child branch, this presentation retains every nonunit
coordinate unconstrained.  Membership of the product of the known toric units
therefore proves emptiness of the whole localized transformed ideal at once,
without treating a branch-count guard as a mathematical boundary.
"""
function _toric_global_singular_system(toric)
    toric.nvars > 0 ||
        error("a variable-free toric system is not witnessable here")
    R, variables = Singular.polynomial_ring(
        Singular.QQ,
        ["tg$i" for i in 1:toric.nvars];
        ordering = :degrevlex)
    generators = [
        Solve._singular_sparse_poly(R, p, toric.nvars)
        for p in toric.gens]
    bubble = prod(
        (variables[i] for i in sort!(collect(toric.units)));
        init = one(R))
    (
        ring = R,
        generators = generators,
        bubble = bubble,
        nvars = toric.nvars,
        units = toric.units)
end

"""Search the complete transformed localized ideal for one exact identity.

The exponent and time limits govern only this untrusted proposer.  A miss
falls through to the original complete ideal and has no scientific meaning.
On a hit, witness emission lifts against every transformed generator and
independent replay reconstructs the transformation from `N`.
"""
function toric_global_membership_candidate(
        analysis;
        degree_bounds = (2, 3, 4, 6, 8),
        smax::Int = 16,
        generator_core_strategy::String = GENERATOR_CORE_STRATEGY,
        generator_core_threshold::Int = GENERATOR_CORE_THRESHOLD,
        search_strategy::String = "geometric_prefix",
        window_size::Int = 4096,
        window_min_generators::Int = 32768,
        gb_engine::String = BOUNDED_GB_ENGINE,
        stage_budget_seconds::Int = 0,
        exact_stage_budget_seconds::Int = 0,
        core_compaction::String = "none",
        core_compaction_max_probes::Int = 64,
        modular_support_prime::Int = 0,
        modular_support_min_generators::Int = 1024,
        progress = nothing)
    exact_stage_budget_seconds >= 0 ||
        error("toric exact proposer budget must be nonnegative")
    modular_support_prime in (0, MODULAR_SUPPORT_PRIME) ||
        error("unsupported modular support characteristic")
    modular_support_min_generators > 0 ||
        error("modular support generator threshold must be positive")
    toric = analysis.toric
    (!toric.applicable || toric.inconsistent) &&
        return (
            certified = false,
            hit = nothing,
            reason = "global transformed membership is not applicable")
    system = _toric_global_singular_system(toric)
    structural_indices =
        hasproperty(toric, :structural_indices) ?
        toric.structural_indices : Int[]
    stage_deadline =
        stage_budget_seconds == 0 ?
        nothing : time() + stage_budget_seconds
    hit = try
        bounded_membership_candidate(
            system.ring, system.generators;
            bub = system.bubble,
            smax = smax,
            degree_bounds = degree_bounds,
            generator_core_strategy = generator_core_strategy,
            generator_core_threshold = generator_core_threshold,
            core_priority = structural_indices,
            search_strategy = search_strategy,
            window_size = window_size,
            window_min_generators = window_min_generators,
            core_compaction = core_compaction,
            core_compaction_max_probes =
                core_compaction_max_probes,
            gb_engine = gb_engine,
            stage_budget_seconds = stage_budget_seconds,
            progress = progress)
    catch err
        err isa BoundedProbeBudgetExceeded ? nothing : rethrow()
    end
    if hit !== nothing &&
       hit.method == "bounded_gb" &&
       hit.degBound !== nothing &&
       modular_support_prime != 0 &&
       length(hit.indices) >= modular_support_min_generators
        original_indices = collect(Int, hit.indices)
        modular_started = time()
        _emit_progress(
            progress, "attempt_modular_support", Int(hit.degBound),
            length(original_indices), Int(hit.s), 0.0)
        local_support = try
            _modular_membership_support(
                system.ring,
                system.generators[original_indices],
                system.bubble, Int(hit.s), Int(hit.degBound);
                prime = modular_support_prime,
                progress = progress)
        catch
            nothing
        end
        GC.gc(true)
        if local_support !== nothing &&
           length(local_support) < length(original_indices)
            proposed_indices = original_indices[local_support]
            _emit_progress(
                progress, "done_modular_support", Int(hit.degBound),
                length(proposed_indices), Int(hit.s),
                time() - modular_started)
            recheck_started = time()
            _emit_progress(
                progress, "attempt_modular_exact_recheck",
                Int(hit.degBound), length(proposed_indices),
                Int(hit.s), 0.0)
            exact_s = try
                _bounded_membership_probe_with_deadline(
                    system.ring,
                    system.generators[proposed_indices],
                    system.bubble, Int(hit.s), Int(hit.degBound),
                    gb_engine, stage_deadline; progress = progress)
            catch
                nothing
            end
            _emit_progress(
                progress,
                exact_s === nothing ?
                "failed_modular_exact_recheck" :
                "done_modular_exact_recheck",
                Int(hit.degBound), length(proposed_indices),
                exact_s, time() - recheck_started)
            if exact_s !== nothing
                hit = merge(
                    hit,
                    (
                        s = Int(exact_s),
                        selected = length(proposed_indices),
                        indices = proposed_indices,
                        core_compaction =
                            "modular_support_exact_recheck",
                        core_compaction_probes = 1,
                        modular_support_prime =
                            modular_support_prime,
                        modular_support_input =
                            length(original_indices)))
            end
        else
            _emit_progress(
                progress, "failed_modular_support", Int(hit.degBound),
                length(original_indices), Int(hit.s),
                time() - modular_started)
        end
    end
    if hit === nothing && exact_stage_budget_seconds > 0
        exact_s = try
            _exact_membership_probe_isolated(
                system.ring, system.generators,
                system.bubble, smax, gb_engine,
                exact_stage_budget_seconds)
        catch err
            err isa ExactProbeBudgetExceeded ? nothing : rethrow()
        end
        if exact_s !== nothing
            hit = (
                degBound = nothing,
                s = exact_s,
                selected = length(system.generators),
                total = length(system.generators),
                indices = collect(eachindex(system.generators)),
                method = "exact_unbounded_gb",
                core_compaction = "none",
                core_compaction_probes = 0)
        end
    end
    (
        certified = hit !== nothing,
        hit = hit,
        reason = hit === nothing ?
            "complete transformed ideal has no membership candidate" :
            "complete transformed localized ideal has an exact membership candidate")
end

"""Search for exact membership certificates on every structurally surviving branch.

This routine is a proposer only.  A degree-bound miss or an operational deadline
has no mathematical meaning; callers must continue to the general exact route.
On a hit, the returned generator indices and power merely make certificate
extraction deterministic.  Admission later reconstructs the branch from `N` and
checks the complete cofactor identity without Singular or a search bound.
"""
function toric_branch_membership_candidates(
        analysis;
        degree_bounds = (2, 3, 4, 6, 8),
        smax::Int = 16,
        generator_core_strategy::String = GENERATOR_CORE_STRATEGY,
        generator_core_threshold::Int = GENERATOR_CORE_THRESHOLD,
        search_strategy::String = "geometric_prefix",
        window_size::Int = 4096,
        window_min_generators::Int = 32768,
        gb_engine::String = BOUNDED_GB_ENGINE,
        stage_budget_seconds::Int = 0,
        exact_stage_budget_seconds::Int = 0)
    exact_stage_budget_seconds >= 0 ||
        error("toric exact proposer budget must be nonnegative")
    branches = analysis.branches
    toric = analysis.toric
    expected_branch_count = toric.inconsistent ? big(1) :
        big(1) << length(branches.branch_variables)
    BigInt(length(branches.branches)) == expected_branch_count ||
        return (
            certified = false,
            hits = Dict{String,Any}(),
            reason = "structural branch partition is not materialized")
    survivors = [row for row in branches.branches if !row.closed]
    hits = Dict{String,Any}()
    deadline =
        stage_budget_seconds == 0 ?
        nothing : time() + stage_budget_seconds
    for row in survivors
        system = _toric_branch_singular_system(toric, row)
        remaining_budget = if deadline === nothing
            0
        else
            remaining = ceil(Int, deadline - time())
            remaining > 0 ||
                throw(BoundedProbeBudgetExceeded(stage_budget_seconds))
            remaining
        end
        hit = try
            bounded_membership_candidate(
                system.ring, system.generators;
                bub = system.bubble,
                smax = smax,
                degree_bounds = degree_bounds,
                generator_core_strategy = generator_core_strategy,
                generator_core_threshold = generator_core_threshold,
                search_strategy = search_strategy,
                window_size = window_size,
                window_min_generators = window_min_generators,
                gb_engine = gb_engine,
                stage_budget_seconds = remaining_budget)
        catch err
            err isa BoundedProbeBudgetExceeded ? nothing : rethrow()
        end
        if hit === nothing && exact_stage_budget_seconds > 0
            exact_s = try
                _exact_membership_probe_isolated(
                    system.ring, system.generators,
                    system.bubble, smax, gb_engine,
                    exact_stage_budget_seconds)
            catch err
                err isa ExactProbeBudgetExceeded ? nothing : rethrow()
            end
            if exact_s !== nothing
                hit = (
                    degBound = nothing,
                    s = exact_s,
                    selected = length(system.generators),
                    total = length(system.generators),
                    indices = collect(eachindex(system.generators)),
                    method = "exact_unbounded_gb",
                    core_compaction = "none",
                    core_compaction_probes = 0)
            end
        end
        hit === nothing &&
            return (
                certified = false,
                hits = hits,
                reason = "a structurally surviving branch has no bounded membership candidate")
        hits[row.mask] = hit
    end
    (
        certified = true,
        hits = hits,
        reason = isempty(survivors) ?
            "no structural branch survives" :
            "every structural survivor has an exact membership candidate")
end

"""Materialize exact, self-contained witness documents for surviving branches."""
function _toric_branch_membership_documents(
        analysis, candidates;
        smax::Int = 16,
        generator_core_strategy::String = GENERATOR_CORE_STRATEGY,
        generator_core_threshold::Int = GENERATOR_CORE_THRESHOLD,
        gb_engine::String = BOUNDED_GB_ENGINE,
        progress = (_event, _details) -> nothing)
    survivors = [row for row in analysis.branches.branches if !row.closed]
    expected_masks = Set(row.mask for row in survivors)
    observed_masks = Set(String(mask) for mask in keys(candidates.hits))
    candidates.certified && observed_masks == expected_masks ||
        error("toric branch membership candidates do not cover every survivor")
    documents = Any[]
    for branch in survivors
        system = _toric_branch_singular_system(
            analysis.toric, branch)
        hit = candidates.hits[branch.mask]
        nested = mktemp() do witness_path, handle
            close(handle)
            emit_empty(
                witness_path, system.ring, system.generators;
                bub = system.bubble,
                smax = max(smax, Int(hit.s)),
                system = "toric_branch_localized",
                degBound = hit.degBound === nothing ?
                    nothing : Int(hit.degBound),
                generator_core_strategy = generator_core_strategy,
                generator_core_threshold = generator_core_threshold,
                exact_core = collect(Int, hit.indices),
                exact_power = Int(hit.s),
                bounded_gb_engine = gb_engine,
                core_progress = (
                    event, degree_bound, selected, power,
                    elapsed_seconds) -> _emit_progress(
                        progress, "branch_cofactor_" * event,
                        (branch_mask = branch.mask,
                         degree_bound = degree_bound,
                         selected = selected, power = power,
                         elapsed_seconds = elapsed_seconds)),
                gens_sha256_override =
                    _toric_sparse_stream_generators_sha(
                        system.presentation.gens),
                context_extra = Dict{String,Any}(
                    "branch_mask" => branch.mask,
                    "branch_normalization" =>
                        "zero_substitution_then_unit_content@v1",
                    "branch_unit_indices" =>
                        sort!(collect(system.presentation.units))))
            JSON.parsefile(witness_path)
        end
        push!(documents, Dict{String,Any}(
            "mask" => branch.mask,
            "normalization" =>
                "zero_substitution_then_unit_content@v1",
            "unit_indices" =>
                sort!(collect(system.presentation.units)),
            "witness" => nested))
    end
    documents
end

"""Materialize one exact witness for the complete transformed localized ideal."""
function _toric_global_membership_document(
        analysis, candidate;
        smax::Int = 16,
        generator_core_strategy::String = GENERATOR_CORE_STRATEGY,
        generator_core_threshold::Int = GENERATOR_CORE_THRESHOLD,
        gb_engine::String = BOUNDED_GB_ENGINE,
        progress = (_event, _details) -> nothing)
    candidate.certified && candidate.hit !== nothing ||
        error("global toric membership candidate is not certified")
    _emit_progress(
        progress,
        "singular_system_start",
        (generators = length(analysis.toric.gens),))
    system = _toric_global_singular_system(analysis.toric)
    _emit_progress(
        progress,
        "singular_system_done",
        (generators = length(system.generators),
         variables = system.nvars))
    hit = candidate.hit
    _emit_progress(
        progress,
        "native_generator_hash_start",
        (generators = length(analysis.toric.gens),))
    generator_hash =
        _toric_sparse_stream_generators_sha(
            analysis.toric.gens)
    _emit_progress(
        progress,
        "native_generator_hash_done",
        (generators = length(analysis.toric.gens),))
    mktemp() do witness_path, handle
        close(handle)
        _emit_progress(
            progress,
            "cofactor_emit_start",
            (selected = length(hit.indices), power = Int(hit.s)))
        emit_empty(
            witness_path, system.ring, system.generators;
            bub = system.bubble,
            smax = max(smax, Int(hit.s)),
            system = "toric_global_localized",
            degBound = hit.degBound === nothing ?
                nothing : Int(hit.degBound),
            generator_core_strategy = generator_core_strategy,
            generator_core_threshold = generator_core_threshold,
            exact_core = collect(Int, hit.indices),
            exact_power = Int(hit.s),
            bounded_gb_engine = gb_engine,
            gens_sha256_override = generator_hash,
            core_progress = (
                event, degree_bound, selected, power,
                elapsed_seconds) -> _emit_progress(
                    progress, "cofactor_" * event,
                    (degree_bound = degree_bound,
                     selected = selected, power = power,
                     elapsed_seconds = elapsed_seconds)),
            context_extra = Dict{String,Any}(
                "normalization" =>
                    "complete_toric_localized_ideal@v1",
                "unit_indices" =>
                    sort!(collect(system.units))))
        _emit_progress(
            progress,
            "cofactor_emit_done",
            (selected = length(hit.indices), power = Int(hit.s)))
        JSON.parsefile(witness_path)
    end
end

"""Canonical compact record of a recomputable exact toric branch analysis."""
function _toric_analysis_document(analysis)
    localized = analysis.localized
    toric = analysis.toric
    branches = analysis.branches
    determinants = analysis.determinants
    Dict{String,Any}(
        "certified" => analysis.certified,
        "determinants" => Dict{String,Any}(
            "count" => length(determinants.polynomials),
            "block_sizes" => determinants.block_sizes,
            "block_labels" => [collect(block) for block in determinants.block_labels]),
        "localization" => Dict{String,Any}(
            "factor_count" => localized.factor_count,
            "m1_factor_count" => analysis.m1_factor_count,
            "determinant_factor_count" => analysis.determinant_factor_count,
            "residual_factor_count" => localized.residual_factor_count,
            "monomial_unit_variables" => localized.monomial_unit_variables,
            "impossible_condition" => localized.impossible_condition,
            "nvars" => localized.nvars,
            "units" => sort!(collect(localized.units)),
            "n_gens" => length(localized.gens),
            "gens_sha256" => _toric_sparse_generators_sha(localized.gens)),
        "toric" => Dict{String,Any}(
            "applicable" => toric.applicable,
            "inconsistent" => toric.inconsistent,
            "inconsistency_reason" => toric.inconsistency_reason,
            "nvars" => toric.nvars,
            "units" => sort!(collect(toric.units)),
            "n_gens" => length(toric.gens),
            "gens_sha256" => _toric_sparse_generators_sha(toric.gens),
            "compact_generators" => toric.compact_generators,
            "transformed_generators" => toric.transformed_generators,
            "unit_binomials" => toric.unit_binomials,
            "lattice_rows" => toric.lattice_rows,
            "lattice_basis_fallback" => toric.lattice_basis_fallback,
            "full_transform_maximum" => string(toric.full_transform_maximum),
            "unit_rank" => toric.unit_rank,
            "unit_variables" => toric.unit_variables,
            "input_nonunit_variables" => toric.input_nonunit_variables,
            "nonunit_variables" => toric.nonunit_variables,
            "zero_eliminations" => toric.zero_eliminations,
            "post_toric_inconsistent_flag" =>
                toric.post_toric_inconsistent_flag,
            "torsion_invariants" => toric.torsion_invariants,
            "free_unit_variables" => toric.free_unit_variables,
            "structural_indices" => toric.structural_indices),
        "branch_cover" => Dict{String,Any}(
            "certified" => branches.certified,
            "reason" => branches.reason,
            "branch_variables" => branches.branch_variables,
            "closed" => branches.closed,
            "survivors" => branches.survivors,
            "branches" => [
                Dict{String,Any}(
                    "mask" => row.mask,
                    "zero_variables" => row.zero_variables,
                    "nonzero_variables" => row.nonzero_variables,
                    "closed" => row.closed,
                    "method" => row.method,
                    "generator_indices" => row.generator_indices,
                    "relation" => [
                        Any[pair.first, pair.second]
                        for pair in row.relation],
                    "relation_constant" => row.relation_constant)
                for row in branches.branches]))
end

"""Emit an exact full-determinant toric branch-cover emptiness proposal.

The artifact carries only a validated presolve trace and a compact recomputable
analysis.  Replay rebuilds the original pentagon generators from N, validates
every trace step, reconstructs all F-block determinants independently, and
reruns the Smith/branch checker.  Version 2 may additionally carry exact
localized-ideal membership identities for branches not closed by character
arithmetic alone.  Those identities are checked against independently rebuilt,
canonically normalized branch ideals; no Groebner engine, degree bound, or
profiler output is trusted.
"""
function emit_toric_branch_empty(
        path; red, trace, kept, units, keys, labels, unit, Nc,
        gauge_complement,
        transform_limit::Int = Solve.TORIC_SNF_TRANSFORM_LIMIT,
        full_snf_entry_limit::Int =
            Solve.TORIC_SNF_FULL_ENTRY_LIMIT,
        max_branch_variables::Int = Solve.TORIC_MAX_BRANCH_VARIABLES,
        analysis = nothing,
        membership_candidates = nothing,
        global_membership_candidate = nothing,
        witness_smax::Int = 16,
        generator_core_strategy::String = GENERATOR_CORE_STRATEGY,
        generator_core_threshold::Int = GENERATOR_CORE_THRESHOLD,
        bounded_gb_engine::String = BOUNDED_GB_ENGINE,
        progress = (_event, _details) -> nothing)
    transform_limit == Solve.TORIC_SNF_TRANSFORM_LIMIT ||
        error("unsupported toric Smith-transform policy")
    full_snf_entry_limit == Solve.TORIC_SNF_FULL_ENTRY_LIMIT ||
        error("unsupported toric full-Smith presentation policy")
    0 <= max_branch_variables <= Solve.TORIC_MAX_BRANCH_VARIABLES ||
        error("toric branch limit is outside the released checker bound")
    fixed = Solve.c4_gauge_basis(
        keys, labels, unit, Nc, gauge_complement)
    analysis === nothing &&
        (analysis = Solve._toric_full_determinant_analysis(
            red, trace, kept, length(keys), units,
            keys, labels, unit, Nc;
            transform_limit = transform_limit,
            full_snf_entry_limit = full_snf_entry_limit,
            max_branch_variables = max_branch_variables))
    use_global_membership =
        !analysis.certified &&
        global_membership_candidate !== nothing &&
        global_membership_candidate.certified
    membership_documents = if analysis.certified ||
                              use_global_membership
        Any[]
    else
        membership_candidates === nothing &&
            error("toric full-determinant analysis has an unwitnessed surviving branch")
        _toric_branch_membership_documents(
            analysis, membership_candidates;
            smax = witness_smax,
            generator_core_strategy = generator_core_strategy,
            generator_core_threshold = generator_core_threshold,
            gb_engine = bounded_gb_engine,
            progress = (
                event, details) -> _emit_progress(
                    progress, "branch_membership_" * event, details))
    end
    global_membership_document =
        use_global_membership ?
        _toric_global_membership_document(
            analysis, global_membership_candidate;
            smax = witness_smax,
            generator_core_strategy = generator_core_strategy,
            generator_core_threshold = generator_core_threshold,
            gb_engine = bounded_gb_engine,
            progress = (
                event, details) ->
                _emit_progress(
                    progress,
                    "global_membership_" * event, details)) :
        nothing
    schema = analysis.certified ?
             "toric-branch-witness@v1" :
             use_global_membership ?
             "toric-branch-witness@v3" :
             "toric-branch-witness@v2"
    rows = [
        Dict{String,Any}(
            "variable" => i,
            "expression" => ser_trace_poly(expression))
        for (i, expression) in trace]
    trace_sha = SHA.bytes2hex(
        SHA.sha256(Solve.canonical_json(rows)))
    explicit_complement = !isempty(gauge_complement)
    context = Dict{String,Any}(
        "system" => "pentagon_toric_full_determinant",
        "gauge_fixed" => !isempty(fixed),
        "gauge_mode" =>
            explicit_complement ? "c4_m1_complement" : "full_basis",
        "original_nvars" => length(keys),
        "kept_indices" => collect(Int, kept),
        "unit_indices" => sort!(collect(Int, units)),
        "trace_encoding" => "sparse_monomials@v1",
        "trace" => rows,
        "trace_sha256" => trace_sha,
        "localization_scope" =>
            "all_m1_and_all_associator_determinants",
        "determinant_scope" =>
            "all_distinct_nontrivial_multiplicity_free_f_blocks",
        "smith_transform_limit" => transform_limit,
        "smith_full_entry_limit" => full_snf_entry_limit,
        "max_branch_variables" => max_branch_variables)
    schema == "toric-branch-witness@v2" &&
        (context["branch_closure_policy"] =
            "character_or_exact_localized_membership@v1")
    schema == "toric-branch-witness@v3" &&
        (context["branch_closure_policy"] =
            "global_exact_localized_membership@v1")
    explicit_complement &&
        (context["gauge_complement_indices"] =
            sort!(collect(Int, gauge_complement)))
    _emit_progress(
        progress,
        "analysis_document_start",
        (localized_generators = length(analysis.localized.gens),
         toric_generators = length(analysis.toric.gens)))
    analysis_document = _toric_analysis_document(analysis)
    _emit_progress(
        progress,
        "analysis_document_done",
        (localized_generators = length(analysis.localized.gens),
         toric_generators = length(analysis.toric.gens)))
    doc = Dict{String,Any}(
        "schema" => schema,
        "nvars" => length(kept),
        "context" => context,
        "analysis" => analysis_document,
        "claim" => Dict{String,Any}("kind" => "empty"))
    schema == "toric-branch-witness@v2" &&
        (doc["branch_membership_witnesses"] =
            membership_documents)
    schema == "toric-branch-witness@v3" &&
        (doc["toric_global_membership_witness"] =
            global_membership_document)
    _emit_progress(progress, "artifact_write_start", (schema = schema,))
    reference = _write(path, doc)
    _emit_progress(progress, "artifact_write_done", (schema = schema,))
    reference
end

function _localized_rabinowitsch_context(
        trace, kept, trace_units;
        original_nvars::Int, gauge_fixed::Bool,
        reduced_nvars::Int, localization_factor_count::Int,
        anchor::Bool, gauge_complement = nothing,
        generator_normalization::String = "none@v1")
    generator_normalization in
        Solve.C4_LOCALIZED_GENERATOR_NORMALIZATIONS ||
        error("unsupported localized-generator normalization")
    rows = [Dict{String,Any}("variable" => i, "expression" => ser_trace_poly(expr))
            for (i, expr) in trace]
    tsha = SHA.bytes2hex(SHA.sha256(Solve.canonical_json(rows)))
    explicit = gauge_complement !== nothing && !isempty(gauge_complement)
    context = Dict{String,Any}(
        "gauge_mode" => explicit ? "c4_m1_complement" :
                        (gauge_fixed ? "full_basis" : "none"),
        "original_nvars" => original_nvars,
        "reduced_nvars" => reduced_nvars,
        "kept_indices" => collect(Int, kept),
        "unit_indices" => sort!(collect(Int, trace_units)),
        "trace_encoding" => "sparse_monomials@v1",
        "trace" => rows, "trace_sha256" => tsha,
        "localization_model" => "rabinowitsch_factors@v1",
        "localization_unit_scope" => "all_m1_1x1",
        "localization_factor_count" => localization_factor_count,
        "zero_dimensional_anchor" => anchor)
    generator_normalization == "none@v1" ||
        (context["generator_normalization"] =
            generator_normalization)
    explicit &&
        (context["gauge_complement_indices"] =
            sort!(unique(collect(Int, gauge_complement))))
    context
end

"""Emit a vdim witness for the Rabinowitsch presentation of a presolve-localized positive
pentagon slice.  The reduced generators and localization factors are not trusted payload: replay
reconstructs both from N plus the exact elimination trace, then rebuilds every inverse equation
before checking the Groebner certificate and standard-monomial count."""
function emit_localized_vdim(path, R, gens, claim; trace, kept, trace_units,
                             original_nvars::Int, gauge_fixed::Bool,
                             reduced_nvars::Int, localization_factor_count::Int,
                             anchor::Bool, gauge_complement = nothing,
                             generator_normalization::String = "none@v1",
                             quotient_reductions = Any[], basis = nothing,
                             progress = nothing)
    context = _localized_rabinowitsch_context(
        trace, kept, trace_units;
        original_nvars = original_nvars,
        gauge_fixed = gauge_fixed,
        reduced_nvars = reduced_nvars,
        localization_factor_count = localization_factor_count,
        anchor = anchor,
        gauge_complement = gauge_complement,
        generator_normalization = generator_normalization)
    _record_quotient_reductions!(context, quotient_reductions)
    emit_gb(
        path, R, gens, claim; ordering = :degrevlex,
        system = "pentagon_localized_vdim", gauge_fixed = gauge_fixed,
        context_extra = context, basis = basis, progress = progress)
end

function _record_quotient_reductions!(context, reductions)
    # Replay derives units, full ideals and inverse equations independently.
    isempty(reductions) || (context["quotient_reductions"] = [Dict{String,Any}(
        "kept_indices" => collect(Int, reduction.kept),
        "trace" => [Dict{String,Any}(
            "variable" => i, "expression" => ser_trace_poly(q))
            for (i, q) in reduction.trace]) for reduction in reductions])
    context
end

"""Emit an EMPTY witness for the complete all-M1 Rabinowitsch presentation.

This route is stronger and more exact than saturating only the product of kept
M1 coordinates: replay propagates every original M1 condition through the
elimination trace and reconstructs every inverse equation before checking the
unit-ideal cofactor identity.
"""
function emit_localized_rabinowitsch_empty(
        path, R, gens; trace, kept, trace_units,
        original_nvars::Int, gauge_fixed::Bool,
        reduced_nvars::Int, localization_factor_count::Int,
        anchor::Bool, gauge_complement = nothing,
        generator_normalization::String = "none@v1",
        stratum_pivot = nothing, quotient_reductions = Any[],
        degBound = nothing,
        generator_core_strategy::String = GENERATOR_CORE_STRATEGY,
        generator_core_threshold::Int = GENERATOR_CORE_THRESHOLD,
        exact_core = nothing,
        bounded_gb_engine::String = BOUNDED_GB_ENGINE,
        core_progress = nothing)
    context = _localized_rabinowitsch_context(
        trace, kept, trace_units;
        original_nvars = original_nvars,
        gauge_fixed = gauge_fixed,
        reduced_nvars = reduced_nvars,
        localization_factor_count = localization_factor_count,
        anchor = anchor,
        gauge_complement = gauge_complement,
        generator_normalization = generator_normalization)
    system = "pentagon_localized_rabinowitsch"
    if stratum_pivot !== nothing
        gauge_complement !== nothing &&
            stratum_pivot in gauge_complement || error("invalid localized stratum scope")
        system = "strata"
        context["gauge_mode"] = "m1_basis"
        context["pivot_index"] = Int(stratum_pivot)
    end
    _record_quotient_reductions!(context, quotient_reductions)
    emit_empty(
        path, R, gens;
        bub = one(R), smax = 0,
        system = system,
        gauge_fixed = gauge_fixed,
        degBound = degBound,
        generator_core_strategy = generator_core_strategy,
        generator_core_threshold = generator_core_threshold,
        exact_core = exact_core,
        exact_power = 0,
        bounded_gb_engine = bounded_gb_engine,
        core_progress = core_progress,
        context_extra = context)
end

# ---- sparse rebuilders (the replayer's INDEPENDENT reconstruction of the generators from N/F) ----

function _witness_gauge_basis(keys, labels, unit, Nc, gauge_mode, gauge_complement)
    gauge_mode == "full_basis" &&
        return Solve.gauge_fixed_keys(keys, labels, unit, Nc)
    gauge_mode == "m1_basis" &&
        return Solve.m1_gauge_fixed_keys(keys, labels, unit, Nc)
    if gauge_mode == "c4_m1_complement"
        declared = collect(Int, gauge_complement)
        declared == sort!(unique(copy(declared))) ||
            error("C4 witness gauge complement is not canonical")
        return Solve.c4_gauge_basis(keys, labels, unit, Nc, declared)
    end
    gauge_mode == "none" && return Int[]
    error("unsupported pentagon witness gauge mode")
end

function _pentagon_sparse(labels, unit, Nc, gauge_fixed::Bool;
                          gauge_mode::String =
                              (gauge_fixed ? "full_basis" : "none"),
                          gauge_complement = Int[])
    keys = Solve.pentagon_keys(labels, unit, Nc)
    fixed = _witness_gauge_basis(
        keys, labels, unit, Nc, gauge_mode, gauge_complement)
    (gauge_fixed == !isempty(fixed)) ||
        error("inconsistent pentagon witness gauge metadata")
    nv = max(length(keys), 1)
    T = Rational{BigInt}
    vars = [spvar(nv, i, one(T)) for i in 1:nv]
    U, gens = Solve._pentagon_gens(labels, unit, Nc, keys, fixed, vars, spzero(T, nv), spconst(nv, one(T)))
    (keys, nv, vars, U, gens)
end

"""Hexagon generators on the sparse backend; returns
`(gens, nv, K, field_descriptor)` with `K === nothing` when the F-values are
all rational.  Mirrors `_hexagon_system` through the same exact coefficient
home, so emitter and replayer agree on both the abstract field and its pinned
embedding or fail the field binding."""
function _hexagon_sparse(labels, unit, Nd, Ftab;
                         cyclotomic_route_max_conductor = 60,
                         field_descriptor = nothing)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, _, _, _ = Solve.Verify.fk_closure(labels, unit, Nc, Ftab)
    non = [x for x in labels if x != unit]
    rkeys = NTuple{3,String}[]
    for a in non, b in non, c in labels
        Nc(a, b, c) && push!(rkeys, (a, b, c))
    end
    m = length(rkeys)
    m == 0 && return nothing                               # trivial systems carry no witness
    field_values = [
        Ftab[key] for key in sort!(collect(keys(Ftab)))]
    home =
        field_descriptor === nothing ?
        CoefficientFields.coefficient_home(
            field_values;
            cyclotomic_route_max_conductor =
                cyclotomic_route_max_conductor) :
        CoefficientFields.coefficient_home_from_descriptor(
            field_values, field_descriptor)
    K = home.field
    val2K = home.val2field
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
    (gens, nv, K, home.descriptor)
end

"""Normalize one nonzero binomial as the character equation `x^row = constant`.

The orientation is canonical: the first nonzero exponent is positive.  No gcd
division is allowed, because `x^(d*a)=c` and `x^a=c'` are not equivalent without
choosing a root of `c`.
"""
function _hexagon_character(generator::SPoly)
    terms = collect(generator.terms)
    length(terms) == 2 ||
        error("a hexagon character must be a nonzero binomial")
    exponent1, coefficient1 = terms[1]
    exponent2, coefficient2 = terms[2]
    row = exponent1 .- exponent2
    constant = -coefficient2 / coefficient1
    first_nonzero = findfirst(!iszero, row)
    first_nonzero === nothing &&
        error("normalized hexagon binomial has zero character row")
    if row[first_nonzero] < 0
        row = -row
        constant = inv(constant)
    end
    row, constant
end

function _hexagon_character_matrix(rows, nv::Int)
    matrix = Nemo.zero_matrix(Nemo.ZZ, length(rows), nv)
    for i in eachindex(rows), j in 1:nv
        matrix[i, j] = rows[i][j]
    end
    matrix
end

"""Exact Laurent-character analysis of an all-unit hexagon system.

Every hexagon variable has a paired inverse variable through `r_i*s_i-1`, so on the
hexagon variety every coordinate lies in the algebraic torus.  If every remaining
generator is a monomial or binomial, the complete system is therefore a system of
characters `x^a=c`:

* one nonzero monomial, two identical characters with different constants, or an
  integer relation among character rows whose constants violate the same relation
  proves emptiness;
* a consistent row lattice of rank `nvars` has exactly the Smith lattice index many
  geometric points over an algebraic closure;
* lower rank proves positive dimension.

No generator is discarded.  Scalar multiples and identical character equations are
canonicalized only after their exact constants have been compared.  Character-zero
checks and Smith normal form use exact integer arithmetic; constants stay in `QQ` or
the declared exact embedded number field.
"""
function _hexagon_toric_analysis(gens::Vector{SPoly{T}}) where {T}
    isempty(gens) &&
        return (
            applicable = false, dimension = nothing,
            point_count = nothing,
            document = Dict{String,Any}(
                "applicable" => false,
                "reason" => "empty_generator_list"))
    nv = gens[1].nv
    all(g -> g.nv == nv, gens) ||
        error("hexagon toric analysis saw inconsistent variable counts")
    iseven(nv) ||
        return (
            applicable = false, dimension = nothing,
            point_count = nothing,
            document = Dict{String,Any}(
                "applicable" => false,
                "reason" => "unpaired_variable_count"))
    sample = first(values(first(gens).terms))
    one_c = one(sample)
    m = nv ÷ 2
    variables = [spvar(nv, i, one_c) for i in 1:nv]
    one_sp = spconst(nv, one_c)
    inverse_rows = [
        variables[i] * variables[m + i] - one_sp
        for i in 1:m]
    all_variables_units =
        all(row -> any(==(row), gens), inverse_rows)
    all_variables_units ||
        return (
            applicable = false, dimension = nothing,
            point_count = nothing,
            document = Dict{String,Any}(
                "applicable" => false,
                "reason" => "inverse_pair_equations_missing"))

    one_term = findfirst(g -> length(g.terms) == 1, gens)
    non_binomial =
        findfirst(g -> length(g.terms) > 2, gens)
    non_binomial === nothing ||
        return (
            applicable = false, dimension = nothing,
            point_count = nothing,
            document = Dict{String,Any}(
                "applicable" => false,
                "reason" => "non_binomial_generator",
                "generator" => non_binomial))
    if one_term !== nothing
        document = Dict{String,Any}(
            "applicable" => true,
            "unit_model" => "paired_inverse_equations@v1",
            "unit_pairs" => m,
            "input_generators" => length(gens),
            "character_rows" => 0,
            "character_rank" => nothing,
            "canonical_relation_basis_rows" => nothing,
            "relation_consistency" => "not_needed",
            "inconsistent" => true,
            "inconsistency_reason" => "unit_monomial",
            "contradiction_generator" => one_term,
            "dimension" => -1,
            "smith_invariants" => String[],
            "lattice_index" => "0",
            "point_count" => "0")
        return (
            applicable = true, dimension = -1,
            point_count = BigInt(0),
            document = document)
    end

    rows = Vector{Vector{Int}}()
    constants = T[]
    generator_indices = Int[]
    row_position = Dict{Any,Int}()
    direct_conflict = nothing
    for (generator_index, generator) in enumerate(gens)
        row, constant =
            _hexagon_character(generator)
        signature = Tuple(row)
        if haskey(row_position, signature)
            previous = row_position[signature]
            if constants[previous] != constant &&
               direct_conflict === nothing
                direct_conflict = (
                    previous = previous,
                    current_generator = generator_index,
                    previous_generator =
                        generator_indices[previous],
                    current_constant = constant)
            end
            continue
        end
        row_position[signature] = length(rows) + 1
        push!(rows, row)
        push!(constants, constant)
        push!(generator_indices, generator_index)
    end
    row_document = [
        Dict{String,Any}(
            "row" => [
                Any[i, string(exponent)]
                for (i, exponent) in enumerate(row)
                if exponent != 0],
            "constant" => _ser_c(constants[k]),
            "generator" => generator_indices[k])
        for (k, row) in enumerate(rows)]
    rows_sha256 =
        SHA.bytes2hex(SHA.sha256(
            Solve.canonical_json(row_document)))
    matrix = _hexagon_character_matrix(rows, nv)
    rank = Int(Nemo.rank(matrix))

    if direct_conflict !== nothing
        conflict = direct_conflict
        previous = conflict.previous
        document = Dict{String,Any}(
            "applicable" => true,
            "unit_model" => "paired_inverse_equations@v1",
            "unit_pairs" => m,
            "input_generators" => length(gens),
            "character_rows" => length(rows),
            "character_rows_sha256" => rows_sha256,
            "character_rank" => rank,
            "canonical_relation_basis_rows" =>
                length(rows) - rank,
            "relation_consistency" => "violated",
            "inconsistent" => true,
            "inconsistency_reason" =>
                "duplicate_character_constants",
            "contradiction_generators" => [
                conflict.previous_generator,
                conflict.current_generator],
            "contradiction_constants" => [
                _ser_c(constants[previous]),
                _ser_c(conflict.current_constant)],
            "dimension" => -1,
            "smith_invariants" => String[],
            "lattice_index" => "0",
            "point_count" => "0")
        return (
            applicable = true, dimension = -1,
            point_count = BigInt(0),
            document = document)
    end

    relations = Nemo.kernel(matrix; side = :left)
    relations * matrix ==
        Nemo.zero_matrix(
            Nemo.ZZ, Nemo.nrows(relations), nv) ||
        error("invalid integer character-kernel basis")
    Nemo.nrows(relations) ==
        length(rows) - rank ||
        error("incomplete integer character-kernel basis")
    bad_relation = nothing
    for i in 1:Nemo.nrows(relations)
        relation_constant = one_c
        sparse_relation = Any[]
        for j in eachindex(constants)
            exponent = BigInt(relations[i, j])
            exponent == 0 && continue
            relation_constant *=
                constants[j]^exponent
            push!(
                sparse_relation,
                Any[j, string(exponent)])
        end
        if relation_constant != one_c
            bad_relation = (
                index = i, relation = sparse_relation,
                constant = relation_constant)
            break
        end
    end
    if bad_relation !== nothing
        document = Dict{String,Any}(
            "applicable" => true,
            "unit_model" => "paired_inverse_equations@v1",
            "unit_pairs" => m,
            "input_generators" => length(gens),
            "character_rows" => length(rows),
            "character_rows_sha256" => rows_sha256,
            "character_rank" => rank,
            "canonical_relation_basis_rows" =>
                Nemo.nrows(relations),
            "relation_consistency" => "violated",
            "inconsistent" => true,
            "inconsistency_reason" =>
                "character_relation",
            "contradiction_relation" =>
                bad_relation.relation,
            "contradiction_constant" =>
                _ser_c(bad_relation.constant),
            "dimension" => -1,
            "smith_invariants" => String[],
            "lattice_index" => "0",
            "point_count" => "0")
        return (
            applicable = true, dimension = -1,
            point_count = BigInt(0),
            document = document)
    end

    dimension = nv - rank
    invariants = BigInt[]
    lattice_index = nothing
    point_count = nothing
    if rank == nv
        smith = Nemo.snf(matrix)
        invariants = [
            abs(BigInt(smith[i, i]))
            for i in 1:rank]
        all(>(0), invariants) ||
            error("invalid hexagon Smith invariant")
        lattice_index =
            prod(invariants; init = BigInt(1))
        point_count = lattice_index
    end
    document = Dict{String,Any}(
        "applicable" => true,
        "unit_model" => "paired_inverse_equations@v1",
        "unit_pairs" => m,
        "input_generators" => length(gens),
        "character_rows" => length(rows),
        "character_rows_sha256" => rows_sha256,
        "character_rank" => rank,
        "canonical_relation_basis_rows" =>
            Nemo.nrows(relations),
        "relation_consistency" => "all_trivial",
        "inconsistent" => false,
        "inconsistency_reason" => nothing,
        "dimension" => dimension,
        "smith_invariants" =>
            string.(invariants),
        "lattice_index" =>
            lattice_index === nothing ?
            nothing : string(lattice_index),
        "point_count" =>
            point_count === nothing ?
            nothing : string(point_count))
    (
        applicable = true, dimension = dimension,
        point_count = point_count,
        document = document)
end

"""Convert the complete Singular hexagon system once and run the exact toric analysis."""
function hexagon_toric_analysis(R, gens; K = nothing)
    nv = Singular.nvars(R)
    conv, T = _convT(K)
    sparse = [
        sing2sp(generator, nv, conv, T)
        for generator in gens]
    _hexagon_toric_analysis(sparse)
end

"""Emit a replayable exact Laurent-character/Smith hexagon point-count witness."""
function emit_hexagon_toric(
        path, R, gens, candidate;
        K = nothing, conductor::Int = 1,
        field_descriptor = nothing)
    candidate.applicable ||
        error("hexagon toric witness is not applicable")
    candidate.point_count === nothing &&
        error("hexagon toric witness has no finite point count")
    conv, _ = _convT(K)
    nv = Singular.nvars(R)
    claim = Dict{String,Any}(
        "kind" => "vdim",
        "vdim" => candidate.point_count,
        "distinct_points" =>
            candidate.point_count,
        "point_count_method" =>
            "laurent_character_smith_char0")
    doc = Dict{String,Any}(
        "schema" => "hexagon-toric-witness@v1",
        "nvars" => nv,
        "coeff_field" => _coeff_field_doc(
            K, conductor, field_descriptor),
        "n_gens" => length(gens),
        "gens_hash_encoding" =>
            "sparse_stream@v1",
        "gens_sha256" =>
            singular_gens_sha(
                gens, conv;
                encoding = "sparse_stream@v1"),
        "context" => Dict{String,Any}(
            "system" => "hexagon",
            "ambient" =>
                "all_variables_units_via_paired_inverses",
            "method" =>
                "complete_laurent_character_lattice@v1"),
        "analysis" => candidate.document,
        "claim" => claim)
    _write(path, doc)
end

# ---- the replay core (trusted arithmetic only) ----

function _trace_form_progress(
        progress, event::String, completed::Int, total::Int,
        basis_size::Int; details...)
    progress === nothing && return nothing
    # Small phases need only their boundary event.  Long phases expose about
    # one hundred deterministic work checkpoints, independent of wall-clock
    # speed and without claiming an ETA.
    stride = total < 100 ? max(total, 1) : cld(total, 100)
    completed == 0 || completed == total || completed % stride == 0 ||
        return nothing
    Solve._c4_emit_progress(
        progress, event, completed, total, basis_size,
        max(total - completed, 0);
        completed_count = completed,
        unit_count = total,
        details...)
end

"""Exact Gaussian rank over the coefficient field, using no numerical threshold."""
function _exact_matrix_rank(
        matrix::Matrix{T}; progress = nothing) where {T}
    work = copy(matrix)
    nrows, ncols = size(work)
    pivot_row = 1
    _trace_form_progress(
        progress, "trace_form_rank_start", 0, ncols, nrows;
        row_count = nrows, column_count = ncols)
    for column in 1:ncols
        pivot = findfirst(
            row -> !iszero(work[row, column]),
            pivot_row:nrows)
        if pivot !== nothing
            pivot = first(pivot_row:nrows) + pivot - 1
            if pivot != pivot_row
                for j in 1:ncols
                    work[pivot_row, j], work[pivot, j] =
                        work[pivot, j], work[pivot_row, j]
                end
            end
            for row in (pivot_row + 1):nrows
                iszero(work[row, column]) && continue
                factor = work[row, column] / work[pivot_row, column]
                for j in column:ncols
                    work[row, j] -= factor * work[pivot_row, j]
                end
            end
            pivot_row += 1
        end
        _trace_form_progress(
            progress, "trace_form_rank_progress",
            column, ncols, nrows;
            row_count = nrows, column_count = ncols,
            pivot_count = pivot_row - 1)
        pivot_row > nrows && begin
            _trace_form_progress(
                progress, "trace_form_rank_progress",
                ncols, ncols, nrows;
                row_count = nrows, column_count = ncols,
                pivot_count = pivot_row - 1)
            break
        end
    end
    rank = pivot_row - 1
    _trace_form_progress(
        progress, "trace_form_rank_returned", ncols, ncols, nrows;
        row_count = nrows, column_count = ncols,
        rank = rank)
    rank
end

"""Return the rank of the trace pairing on `A = K[x]/<G>`.

For a finite commutative algebra over a characteristic-zero field, the radical of
`(a,b) -> Tr(m_ab)` is the nilradical.  Its exact rank is therefore
`dim_K(A_red)`, i.e. the number of geometric points counted without
multiplicity.  The replay constructs the standard-monomial basis from the
already verified Groebner basis, reduces every basis product with the local
division code, and performs exact field elimination.  Singular and its radical
implementation are not used.
"""
function _trace_form_rank(
        G::Vector{SPoly{T}}, ord::Symbol;
        progress = nothing) where {T}
    _trace_form_progress(
        progress, "trace_form_standard_monomials_start",
        0, length(G), 0;
        generator_count = length(G))
    basis = standard_monomials(G, ord)
    basis === nothing && return nothing
    d = length(basis)
    standard_monomial_count(G, ord) == d || return nothing
    _trace_form_progress(
        progress, "trace_form_standard_monomials_returned",
        length(G), length(G), d;
        generator_count = length(G),
        standard_monomial_count = d)
    d == 0 && return 0
    nv = G[1].nv
    sample = nothing
    for g in G
        if !iszero(g)
            sample = first(values(g.terms))
            break
        end
    end
    sample === nothing && return nothing
    one_c = one(sample)
    zero_c = zero(sample)
    monomials = [
        SPoly{T}(
            nv,
            Dict{Vector{Int},T}(copy(exponent) => one_c))
        for exponent in basis
    ]
    basis_index = Dict{Any,Int}(
        Tuple(exponent) => i for (i, exponent) in enumerate(basis))
    function normal_form(poly)
        remainder = reduce_full(poly, G, ord)
        for exponent in keys(remainder.terms)
            haskey(basis_index, Tuple(exponent)) || return nothing
        end
        remainder
    end

    # Commutativity leaves d(d+1)/2 distinct products.  Retaining their exact
    # sparse normal forms avoids recomputing them when the trace Gram matrix is
    # assembled without forcing a dense d^3 structure-constant tensor.  This
    # cache is an implementation choice, not a premise.
    products = Dict{Tuple{Int,Int},SPoly{T}}()
    product_total = d * (d + 1) ÷ 2
    product_completed = 0
    _trace_form_progress(
        progress, "trace_form_products_start",
        0, product_total, d;
        standard_monomial_count = d)
    for i in 1:d, j in i:d
        remainder = normal_form(monomials[i] * monomials[j])
        remainder === nothing && return nothing
        products[(i, j)] = remainder
        product_completed += 1
        _trace_form_progress(
            progress, "trace_form_products_progress",
            product_completed, product_total, d;
            standard_monomial_count = d)
    end
    _trace_form_progress(
        progress, "trace_form_products_returned",
        product_total, product_total, d;
        standard_monomial_count = d)
    product(i, j) = products[i <= j ? (i, j) : (j, i)]

    basis_traces = [zero_c for _ in 1:d]
    trace_total = d * d
    trace_completed = 0
    _trace_form_progress(
        progress, "trace_form_basis_traces_start",
        0, trace_total, d;
        standard_monomial_count = d)
    for i in 1:d, j in 1:d
        basis_traces[i] +=
            get(product(i, j).terms, basis[j], zero_c)
        trace_completed += 1
        _trace_form_progress(
            progress, "trace_form_basis_traces_progress",
            trace_completed, trace_total, d;
            standard_monomial_count = d)
    end
    _trace_form_progress(
        progress, "trace_form_basis_traces_returned",
        trace_total, trace_total, d;
        standard_monomial_count = d)
    gram = Matrix{T}(undef, d, d)
    gram_total = d * (d + 1) ÷ 2
    gram_completed = 0
    _trace_form_progress(
        progress, "trace_form_gram_start",
        0, gram_total, d;
        standard_monomial_count = d)
    for i in 1:d, j in i:d
        value = zero_c
        for (exponent, coefficient) in product(i, j).terms
            value += coefficient *
                     basis_traces[basis_index[Tuple(exponent)]]
        end
        gram[i, j] = value
        gram[j, i] = value
        gram_completed += 1
        _trace_form_progress(
            progress, "trace_form_gram_progress",
            gram_completed, gram_total, d;
            standard_monomial_count = d)
    end
    _trace_form_progress(
        progress, "trace_form_gram_returned",
        gram_total, gram_total, d;
        standard_monomial_count = d)
    _exact_matrix_rank(gram; progress = progress)
end

"""Propose the characteristic-zero trace-form rank from a Singular basis.

This adapter is emitter-side convenience only.  It converts a completely
reduced Singular basis into the independent `SparsePolys` representation and
uses the same exact trace-form arithmetic that the witness replayer will run
again from the serialized basis.  A caller may use the result to populate a
`distinct_points` claim, but only the subsequently replayed witness carries
release-facing authority.
"""
function trace_form_rank_singular(
        basis; ordering::Symbol, K = nothing,
        progress = nothing)
    ring = Singular.base_ring(basis)
    nv = Singular.nvars(ring)
    input_count = Singular.ngens(basis)
    Solve._c4_emit_progress(
        progress, "trace_form_reduced_basis_start", 1,
        input_count, 0, 0;
        input_count = input_count,
        basis_engine = "std_complete_reduction")
    started = time_ns()
    reduced = _observed_reduced_std(basis, progress)
    Solve._c4_emit_progress(
        progress, "trace_form_reduced_basis_returned", 1,
        input_count, Singular.ngens(reduced), 0;
        input_count = input_count,
        basis_engine = "std_complete_reduction",
        duration_nanoseconds = time_ns() - started)
    conv, T = _convT(K)
    sparse = [
        sing2sp(reduced[i], nv, conv, T)
        for i in 1:Singular.ngens(reduced)]
    isempty(sparse) && return nothing
    _trace_form_rank(
        sparse, ordering; progress = progress)
end

function _replay(doc, gens_sp::Vector{SPoly{T}}, K;
                 expected_bub = nothing, progress = nothing) where {T}
    nv = Int(doc["nvars"])
    ord = Symbol(doc["ordering"])
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}("replayed" => ok, "checks" => checks)
    hash_encoding = get(doc, "gens_hash_encoding", "dense_exponents@v1")
    checks["binding_gens_hash_encoding"] =
        hash_encoding in ("dense_exponents@v1", "sparse_monomials@v1", "sparse_stream@v1")
    checks["binding_gens_hash_encoding"] || return out(false)
    checks["binding_gens_sha256"] =
        (gens_sha(gens_sp; encoding = hash_encoding) == doc["gens_sha256"])
    checks["binding_n_gens"] = (length(gens_sp) == Int(doc["n_gens"]))
    (checks["binding_gens_sha256"] && checks["binding_n_gens"]) || return out(false)
    claim = get(doc, "claim", nothing)
    claim isa AbstractDict || return out(false)
    claim_kind = get(claim, "kind", "")
    if claim_kind == "empty"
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
    # The only other witness@v1 claim admitted by this replay contract is an
    # exact finite-dimensional quotient count.  Do not let an unknown future
    # or tampered claim kind inherit vdim semantics merely because it carries
    # fields with a compatible shape.
    claim_kind == "vdim" || return out(false)
    G = [parse_poly(v, nv, K) for v in doc["G"]]
    if length(doc["cofactors"]) != length(G)
        checks["cofactor_identities"] = false
        return out(false)
    end
    ok = true
    _emit_progress(progress, "cofactors_start", (completed = 0, total = length(G),))
    for (j, row) in enumerate(doc["cofactors"])            # 1. G subset I
        acc = spzero(T, nv)
        for (k, v) in row
            acc += parse_poly(v, nv, K) * gens_sp[parse(Int, k)]
        end
        if acc != G[j]
            ok = false
            break
        end
        _emit_progress(progress, "cofactors_progress", (completed = j, total = length(G),))
    end
    checks["cofactor_identities"] = ok
    _emit_progress(progress, ok ? "cofactors_returned" : "cofactors_failed", (total = length(G),))
    ok || return out(false)
    _emit_progress(progress, "membership_start", (completed = 0, total = length(gens_sp),))
    for (i, f) in enumerate(gens_sp)                      # 2. I subset <G>
        ok = iszero(reduce_full(f, G, ord))
        ok || break
        if i % 128 == 0 || i == length(gens_sp)
            _emit_progress(progress, "membership_progress", (completed = i, total = length(gens_sp),))
        end
    end
    checks["membership_reductions"] = ok
    _emit_progress(progress, ok ? "membership_returned" : "membership_failed", (total = length(gens_sp),))
    checks["membership_reductions"] || return out(false)
    _emit_progress(progress, "buchberger_start", (total = length(G),))
    checks["buchberger"] = buchberger_certified(G, ord)    # 3. G is a Groebner basis
    _emit_progress(progress, checks["buchberger"] ? "buchberger_returned" : "buchberger_failed", (total = length(G),))
    checks["buchberger"] || return out(false)
    _emit_progress(progress, "standard_monomials_start", (total = length(G),))
    smc = standard_monomial_count(G, ord)                  # 4. the claim, combinatorially
    _emit_progress(progress, "standard_monomials_returned", (count = smc,))
    checks["standard_monomials"] = smc
    checks["claim_vdim"] =
        smc !== nothing && smc == Int(claim["vdim"])
    checks["claim_vdim"] || return out(false)
    if haskey(claim, "distinct_points")
        checks["binding_point_count_method"] =
            get(claim, "point_count_method", nothing) ==
            "trace_form_rank_char0"
        checks["binding_point_count_method"] || return out(false)
        # Trace-form arithmetic also serves the emitter's five-coordinate
        # progress interface. Keep the public witness replay's (event, details)
        # callback while forwarding its complete finite-loop counts.
        trace_progress = progress === nothing ? nothing :
            (event, _coordinates...; details...) ->
                _emit_progress(progress, event, (; details...))
        trace_rank = _trace_form_rank(G, ord; progress = trace_progress)
        checks["trace_form_rank"] = trace_rank
        claimed = claim["distinct_points"]
        checks["claim_distinct_points"] =
            claimed isa Integer && !(claimed isa Bool) &&
            trace_rank !== nothing && trace_rank == Int(claimed)
        return out(checks["claim_distinct_points"])
    end
    out(true)
end

"Replay context binding: rebuild and canonically validate the declared exact field."
function _field_of(doc)
    descriptor = get(
        doc, "coeff_field", nothing)
    descriptor === nothing &&
        error("witness has no coefficient-field descriptor")
    home = CoefficientFields.coefficient_home_from_descriptor(
        Nemo.QQBarFieldElem[], descriptor)
    (home.field, home.descriptor)
end

# ---- independent replay of the presolve elimination trace ----

# The public SparsePolys layer intentionally uses dense exponent vectors because its small
# Groebner-basis certificates value simplicity.  A presolve trace, however, starts from tens of
# thousands of pentagon generators in hundreds or thousands of variables, with only 2--4 variables
# per monomial.  Rebuilding that system in the dense representation made a rank-5 replay retain
# over 5 GiB.  This private Laurent type is an INDEPENDENT verifier implementation (it does not call
# the Presolve proposer): immutable sparse monomials support only the exact operations needed to
# validate every elimination.  The final reduced system is converted back to audited SPoly before
# the cofactor identity is checked.
const LMono = Vector{Tuple{Int,Int}}

struct LPoly{T}
    nv::Int
    terms::Dict{LMono,T}
end

function _lnorm!(d::Dict{LMono,T}) where {T}
    for m in collect(keys(d))
        iszero(d[m]) && delete!(d, m)
    end
    d
end

_lzero(::Type{T}, nv::Int) where {T} = LPoly{T}(nv, Dict{LMono,T}())
_lconst(nv::Int, c::T) where {T} =
    iszero(c) ? _lzero(T, nv) : LPoly{T}(nv, Dict{LMono,T}(LMono() => c))
function _lvar(nv::Int, i::Int, one_c::T) where {T}
    LPoly{T}(nv, Dict{LMono,T}([(i, 1)] => one_c))
end
_lterm(nv::Int, m::LMono, c::T) where {T} =
    iszero(c) ? _lzero(T, nv) : LPoly{T}(nv, Dict{LMono,T}(copy(m) => c))

Base.iszero(p::LPoly) = isempty(p.terms)
Base.:(==)(a::LPoly, b::LPoly) = a.nv == b.nv && a.terms == b.terms
Base.hash(p::LPoly, h::UInt) = hash(p.terms, hash(p.nv, h))

function _lmmul(a::LMono, b::LMono)
    out = Tuple{Int,Int}[]
    i = 1
    j = 1
    while i <= length(a) && j <= length(b)
        va, ka = a[i]
        vb, kb = b[j]
        if va == vb
            k = ka + kb
            k == 0 || push!(out, (va, k))
            i += 1
            j += 1
        elseif va < vb
            push!(out, a[i])
            i += 1
        else
            push!(out, b[j])
            j += 1
        end
    end
    while i <= length(a)
        push!(out, a[i])
        i += 1
    end
    while j <= length(b)
        push!(out, b[j])
        j += 1
    end
    out
end

function Base.:+(a::LPoly{T}, b::LPoly{T}) where {T}
    a.nv == b.nv || error("Laurent polynomial variable-count mismatch")
    d = copy(a.terms)
    for (m, c) in b.terms
        d[m] = get(d, m, zero(T)) + c
    end
    LPoly{T}(a.nv, _lnorm!(d))
end
Base.:-(a::LPoly{T}) where {T} =
    LPoly{T}(a.nv, Dict{LMono,T}(m => -c for (m, c) in a.terms))
Base.:-(a::LPoly{T}, b::LPoly{T}) where {T} = a + (-b)
function Base.:*(a::LPoly{T}, b::LPoly{T}) where {T}
    a.nv == b.nv || error("Laurent polynomial variable-count mismatch")
    d = Dict{LMono,T}()
    for (ma, ca) in a.terms, (mb, cb) in b.terms
        m = _lmmul(ma, mb)
        d[m] = get(d, m, zero(T)) + ca * cb
    end
    LPoly{T}(a.nv, _lnorm!(d))
end
Base.copy(a::LPoly{T}) where {T} = LPoly{T}(a.nv, copy(a.terms))

function _lpoly_pow(p::LPoly{T}, n::Int) where {T}
    n >= 0 || error("negative polynomial power in localized trace replay")
    out = _lconst(p.nv, one(T))
    base = p
    k = n
    while k > 0
        isodd(k) && (out *= base)
        k >>= 1
        k > 0 && (base *= base)
    end
    out
end

function _pentagon_laurent(labels, unit, Nc, gauge_fixed::Bool;
                           gauge_mode::String =
                               (gauge_fixed ? "full_basis" : "none"),
                           gauge_complement = Int[])
    keys = Solve.pentagon_keys(labels, unit, Nc)
    fixed = _witness_gauge_basis(
        keys, labels, unit, Nc, gauge_mode, gauge_complement)
    (gauge_fixed == !isempty(fixed)) ||
        error("inconsistent pentagon witness gauge metadata")
    nv = max(length(keys), 1)
    T = Rational{BigInt}
    vars = [_lvar(nv, i, one(T)) for i in 1:nv]
    U, gens = Solve._pentagon_gens(
        labels, unit, Nc, keys, fixed, vars, _lzero(T, nv), _lconst(nv, one(T)))
    (keys, nv, vars, U, gens)
end

function _sp_to_lpoly(p::SPoly{T}) where {T}
    d = Dict{LMono,T}()
    for (e, c) in p.terms
        d[[(i, k) for (i, k) in enumerate(e) if k != 0]] = c
    end
    LPoly{T}(p.nv, d)
end

function _parse_ltrace_poly(v, nv::Int, encoding::String)
    if encoding == "dense_exponents@v1"
        return _sp_to_lpoly(parse_poly(v, nv, nothing))
    end
    d = Dict{LMono,Rational{BigInt}}()
    for t in v
        pairs = Tuple{Int,Int}[]
        seen = Set{Int}()
        last_i = 0
        for pair in t[2]
            i, k = Int(pair[1]), Int(pair[2])
            (1 <= i <= nv && k != 0 && !(i in seen) && i > last_i) ||
                error("invalid sparse trace monomial")
            push!(pairs, (i, k))
            push!(seen, i)
            last_i = i
        end
        d[pairs] = _pq(t[1])
    end
    LPoly{Rational{BigInt}}(nv, _lnorm!(d))
end

"""Hash a sparse verifier generator list in exactly the same byte stream as the emitter's
`sparse_stream@v1` encoder, without materializing dense exponent vectors."""
function gens_sha(gens_sp::Vector{LPoly{T}}; encoding = "sparse_stream@v1") where {T}
    encoding == "sparse_stream@v1" ||
        error("the sparse Laurent replayer requires sparse_stream@v1 generator hashes")
    ctx = SHA.SHA2_256_CTX()
    put(s) = SHA.update!(ctx, codeunits(s))
    put("autotqft-gens-sparse-stream@v1\n")
    put("G$(length(gens_sp))\n")
    for g in gens_sp
        terms = sort!(collect(g.terms); lt = (a, b) -> _sparse_mono_lt_lex(a[1], b[1]))
        put("T$(length(terms))\n")
        for (m, c) in terms
            cs = Solve.canonical_json(_ser_c(c))
            put("C$(ncodeunits(cs)):")
            put(cs)
            put("M$(length(m))")
            for (i, k) in m
                put(",$i:$k")
            end
            put("\n")
        end
    end
    SHA.bytes2hex(SHA.digest!(ctx))
end

function _parse_lpoly_dense(v, nv::Int)
    d = Dict{LMono,Rational{BigInt}}()
    for t in v
        e = Int.(t[2])
        length(e) == nv || error("witness polynomial exponent length mismatch")
        d[[(i, k) for (i, k) in enumerate(e) if k != 0]] = _pq(t[1])
    end
    LPoly{Rational{BigInt}}(nv, _lnorm!(d))
end

"""Engine-free emptiness replay over the sparse verifier representation.  This is the same
mathematical check as `_replay`'s empty branch: full-generator hash binding, independent bubble
binding, and an exact cofactor identity for `bub^s`."""
function _replay_empty_laurent(doc, gens::Vector{LPoly{Rational{BigInt}}};
                                expected_bub = nothing)
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}("replayed" => ok, "checks" => checks)
    checks["binding_field"] = get(doc, "coeff_field", nothing) == "QQ"
    checks["binding_claim_kind"] = get(get(doc, "claim", Dict()), "kind", "") == "empty"
    checks["binding_nvars"] =
        (isempty(gens) ? Int(doc["nvars"]) >= 0 : gens[1].nv == Int(doc["nvars"]))
    (checks["binding_field"] && checks["binding_claim_kind"] &&
     checks["binding_nvars"]) || return out(false)
    encoding = get(doc, "gens_hash_encoding", "dense_exponents@v1")
    checks["binding_gens_hash_encoding"] = encoding == "sparse_stream@v1"
    checks["binding_gens_hash_encoding"] || return out(false)
    checks["binding_gens_sha256"] =
        gens_sha(gens; encoding = encoding) == doc["gens_sha256"]
    checks["binding_n_gens"] = length(gens) == Int(doc["n_gens"])
    (checks["binding_gens_sha256"] && checks["binding_n_gens"]) || return out(false)

    nv = Int(doc["nvars"])
    bub = _parse_lpoly_dense(doc["bub"], nv)
    one_l = _lconst(nv, one(Rational{BigInt}))
    checks["binding_bub"] =
        (bub == one_l) || (expected_bub !== nothing && bub == expected_bub)
    checks["binding_bub"] || return out(false)
    s = Int(doc["s"])
    checks["binding_s_nonnegative"] = s >= 0
    checks["binding_s_nonnegative"] || return out(false)
    rows = doc["cofactors"]
    checks["binding_single_cofactor_row"] = length(rows) == 1
    checks["binding_single_cofactor_row"] || return out(false)
    acc = _lzero(Rational{BigInt}, nv)
    for (k, v) in rows[1]
        gi = try
            parse(Int, k)
        catch
            0
        end
        (1 <= gi <= length(gens)) || return out(false)
        acc += _parse_lpoly_dense(v, nv) * gens[gi]
    end
    target = s == 0 ? one_l : _lpoly_pow(bub, s)
    checks["cofactor_identity_bub_s"] = acc == target
    out(checks["cofactor_identity_bub_s"])
end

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
the presolve rules.  Engineering guards and greedy order are deliberately absent: replay
checks the exact transformation, not the proposal strategy."""
function _trace_candidates(p::SPoly{T}, i::Int, units::Set{Int}) where {T}
    ts = collect(p.terms)
    out = SPoly{T}[]
    # Rule 0: c*x_i*u = 0, with u supported only on independently known
    # units, gives x_i = 0 in the localization.  A power of x_i or a second
    # nonunit factor is not an admissible trace step.
    if length(ts) == 1
        e, _ = only(ts)
        if e[i] == 1 &&
           all(v == i || e[v] == 0 || v in units for v in eachindex(e))
            push!(out, spzero(T, p.nv))
        end
    end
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

function _dense_vars(p::SPoly)
    out = Set{Int}()
    for e in Base.keys(p.terms), i in eachindex(e)
        e[i] == 0 || push!(out, i)
    end
    out
end

_lmexp(m::LMono, i::Int) = begin
    for (v, k) in m
        v == i && return k
        v > i && break
    end
    0
end

function _trace_candidates(p::LPoly{T}, i::Int, units::Set{Int}) where {T}
    ts = collect(p.terms)
    out = LPoly{T}[]
    # Rule 0: c*x_i*u = 0, with u supported only on independently known
    # units, gives x_i = 0 in the localization.
    if length(ts) == 1
        m, _ = only(ts)
        if _lmexp(m, i) == 1 &&
           all(v == i || v in units for (v, _) in m)
            push!(out, _lzero(T, p.nv))
        end
    end
    # Rule 1: the only occurrence of x_i is the solitary monomial x_i.
    for (j, (m, c)) in enumerate(ts)
        m == [(i, 1)] || continue
        all(k == j || _lmexp(ts[k][1], i) == 0 for k in eachindex(ts)) || continue
        rest = _lzero(T, p.nv)
        for (k, (mr, cr)) in enumerate(ts)
            k == j || (rest += _lterm(p.nv, mr, cr))
        end
        push!(out, _lconst(p.nv, -inv(c)) * rest)
    end
    # Rule 2: c1*x_i*u + c2*v, with u supported only on independently known M1 units.
    if length(ts) == 2
        for j in 1:2
            m1, c1 = ts[j]
            m2, c2 = ts[3 - j]
            (_lmexp(m1, i) == 1 && _lmexp(m2, i) == 0) || continue
            all(v == i || v in units for (v, _) in m1) || continue
            invrest = [(v, -k) for (v, k) in m1 if v != i]
            push!(out, _lterm(p.nv, _lmmul(m2, invrest), -c2 / c1))
        end
    end
    unique(out)
end

function _lsubst(p::LPoly{T}, i::Int, q::LPoly{T}) where {T}
    # Accumulate directly into one dictionary.  The algebraically equivalent
    # `out += term * q^k` form copied the entire growing accumulator once per
    # input term; across a long exact presolve trace that introduced a
    # quadratic implementation cost unrelated to the verifier semantics.
    out = Dict{LMono,T}()
    powers = Dict{Int,LPoly{T}}(
        0 => _lconst(p.nv, one(T)),
        1 => q)
    for (m, c) in p.terms
        k = _lmexp(m, i)
        k >= 0 || return nothing
        rest = [(v, e) for (v, e) in m if v != i]
        qpower = get!(powers, k) do
            _lpoly_pow(q, k)
        end
        for (qm, qc) in qpower.terms
            monomial = _lmmul(rest, qm)
            coefficient =
                get(out, monomial, zero(T)) + c * qc
            iszero(coefficient) ?
                delete!(out, monomial) :
                (out[monomial] = coefficient)
        end
    end
    LPoly{T}(p.nv, out)
end

function _clear_laurent(p::LPoly{T}) where {T}
    iszero(p) && return p
    shifts = Dict{Int,Int}()
    for m in keys(p.terms), (v, k) in m
        k < 0 && (shifts[v] = max(get(shifts, v, 0), -k))
    end
    isempty(shifts) && return p
    mul = sort!([(v, k) for (v, k) in shifts])
    _lterm(p.nv, mul, one(T)) * p
end

function _compact(p::LPoly{T}, kept::Vector{Int}) where {T}
    remap = Dict(old => new for (new, old) in enumerate(kept))
    d = Dict{LMono,T}()
    for (m, c) in p.terms
        all(haskey(remap, v) for (v, _) in m) || return nothing
        d[[(remap[v], k) for (v, k) in m]] = c
    end
    LPoly{T}(length(kept), d)
end

function _dense_vars(p::LPoly)
    Set(v for m in keys(p.terms) for (v, _) in m)
end

"""Rebuild the verifier-side variable occurrence index after exact normalization."""
function _trace_replay_rebuild_occurrence!(occurrence, current)
    foreach(empty!, occurrence)
    for (generator_index, generator) in enumerate(current)
        generator === nothing && continue
        for variable in _dense_vars(generator)
            push!(occurrence[variable], generator_index)
        end
    end
end

"""Clear replay denominators only when all negative powers are known units.

This independently reproduces the exact localization normalization between presolve passes;
the returned booleans distinguish an absent normalization from an invalid denominator.
"""
function _trace_replay_clear_denominators!(
        current, occurrence, mathematical_units)
    clear_needed = false
    clear_valid = true
    for generator in current
        generator === nothing && continue
        for monomial in Base.keys(generator.terms),
            (variable, exponent) in monomial
            if exponent < 0
                clear_needed = true
                if !(variable in mathematical_units)
                    clear_valid = false
                    break
                end
            end
        end
        clear_valid || break
    end
    if clear_needed && clear_valid
        for generator_index in eachindex(current)
            generator = current[generator_index]
            generator === nothing && continue
            current[generator_index] = _clear_laurent(generator)
        end
        _trace_replay_rebuild_occurrence!(occurrence, current)
    end
    (clear_needed, clear_valid)
end

function _trace_replay_matching_pivot(
        current, occurrence, variable, expression, mathematical_units)
    for generator_index in sort!(collect(occurrence[variable]))
        generator = current[generator_index]
        generator === nothing && continue
        if any(candidate -> candidate == expression,
               _trace_candidates(
                   generator, variable, mathematical_units))
            return generator_index
        end
    end
    nothing
end

"""Resolve one stored trace pivot, inferring only exact denominator-clear boundaries."""
function _trace_replay_pivot!(
        current, occurrence, variable, expression, mathematical_units)
    normalized = false
    pivot_has_negative_occurrence = any(
        any(_lmexp(monomial, variable) < 0
            for monomial in Base.keys(current[generator_index].terms))
        for generator_index in occurrence[variable]
        if current[generator_index] !== nothing)
    if pivot_has_negative_occurrence
        clear_needed, clear_valid = _trace_replay_clear_denominators!(
            current, occurrence, mathematical_units)
        (clear_needed && clear_valid) ||
            return (nothing, false, false)
        normalized = true
    end
    pivot_index = _trace_replay_matching_pivot(
        current, occurrence, variable, expression,
        mathematical_units)
    if pivot_index === nothing && !normalized
        clear_needed, clear_valid = _trace_replay_clear_denominators!(
            current, occurrence, mathematical_units)
        clear_valid || return (nothing, false, false)
        if clear_needed
            normalized = true
            pivot_index = _trace_replay_matching_pivot(
                current, occurrence, variable, expression,
                mathematical_units)
        end
    end
    (pivot_index, normalized, true)
end

"Replay a whole sparse elimination trace independently, visiting every affected generator."
function _replay_localized_trace(gens, trace, kept, nv, units; progress = nothing)
    checks = Dict{String,Any}()
    out(generators) = (generators = generators, checks = checks)
    eliminated = first.(trace)
    checks["binding_kept_indices"] =
        all(i -> 1 <= i <= nv, eliminated) &&
        length(unique(eliminated)) == length(eliminated) &&
        kept == sort!(collect(setdiff(Set(1:nv), Set(eliminated))))
    checks["binding_kept_indices"] || return out(nothing)
    checks["binding_trace_denominators"] = all(
        k >= 0 || j in units for (_, q) in trace for m in keys(q.terms) for (j, k) in m)
    checks["binding_trace_denominators"] || return out(nothing)
    # The occurrence index is only an acceleration. Every pivot relation and
    # affected substitution is checked; this does not call the presolver.
    current = Vector{Union{Nothing,LPoly{Rational{BigInt}}}}(undef, length(gens))
    occ = [Set{Int}() for _ in 1:nv]
    for (gi, g) in enumerate(gens)
        current[gi] = iszero(g) ? nothing : g
    end
    _trace_replay_rebuild_occurrence!(occ, current)
    steps_ok = true
    denominator_clear_boundaries = 0
    started = time_ns()
    _emit_progress(progress, "trace_start", (completed = 0, total = length(trace),))
    for (ordinal, (i, q)) in enumerate(trace)
        all(_lmexp(m, i) == 0 for m in keys(q.terms)) ||
            (steps_ok = false; break)
        hit, normalized, normalization_valid =
            _trace_replay_pivot!(current, occ, i, q, units)
        normalization_valid || (steps_ok = false; break)
        normalized && (denominator_clear_boundaries += 1)
        hit === nothing && (steps_ok = false; break)
        for v in _dense_vars(current[hit])
            delete!(occ[v], hit)
        end
        current[hit] = nothing
        for gi in sort!(collect(occ[i]))
            p = current[gi]
            p === nothing && continue
            oldvars = _dense_vars(p)
            p2 = _lsubst(p, i, q)
            p2 === nothing && (steps_ok = false; break)
            newvars = iszero(p2) ? Set{Int}() : _dense_vars(p2)
            for v in setdiff(oldvars, newvars)
                delete!(occ[v], gi)
            end
            for v in setdiff(newvars, oldvars)
                push!(occ[v], gi)
            end
            current[gi] = iszero(p2) ? nothing : p2
        end
        steps_ok || break
        empty!(occ[i])
        if ordinal % 32 == 0 || ordinal == length(trace)
            _emit_progress(progress, "trace_progress", (
                completed = ordinal, total = length(trace),
                duration_nanoseconds = time_ns() - started))
        end
    end
    checks["trace_exact"] = steps_ok
    checks["trace_denominator_clear_boundaries"] = denominator_clear_boundaries
    _emit_progress(progress, steps_ok ? "trace_returned" : "trace_failed", (
        total = length(trace), duration_nanoseconds = time_ns() - started))
    steps_ok || return out(nothing)
    compact = LPoly{Rational{BigInt}}[]
    for p in current
        p === nothing && continue
        q = _compact(_clear_laurent(p), kept)
        q === nothing && return out(nothing)
        iszero(q) || push!(compact, q)
    end
    out(compact)
end

function _l_to_spoly(p::LPoly{T}) where {T}
    d = Dict{Vector{Int},T}()
    for (m, c) in p.terms
        e = zeros(Int, p.nv)
        for (v, k) in m
            e[v] = k
        end
        d[e] = c
    end
    SPoly{T}(p.nv, d)
end

function _l_condition_signature(p::LPoly{Rational{BigInt}})
    Tuple((Tuple(m), numerator(c), denominator(c))
          for (m, c) in sort!(collect(p.terms); by = t -> t[1]))
end

function _normalize_lcondition(p::LPoly{Rational{BigInt}})
    iszero(p) && return (Int[], p)
    terms = sort!(collect(p.terms); by = t -> t[1])
    common = Dict{Int,Int}(v => k for (v, k) in terms[1][1])
    for (m, _) in Iterators.drop(terms, 1)
        md = Dict{Int,Int}(m)
        for v in collect(keys(common))
            k = min(common[v], get(md, v, 0))
            k == 0 ? delete!(common, v) : (common[v] = k)
        end
    end
    d = Dict{LMono,Rational{BigInt}}()
    for (m, c) in terms
        mr = LMono()
        for (v, k) in m
            r = k - get(common, v, 0)
            r == 0 || push!(mr, (v, r))
        end
        d[mr] = get(d, mr, zero(Rational{BigInt})) + c
    end
    _lnorm!(d)
    first_coeff = sort!(collect(d); by = t -> t[1])[1][2]
    residual = LPoly{Rational{BigInt}}(
        p.nv, Dict{LMono,Rational{BigInt}}(
            copy(m) => c / first_coeff for (m, c) in d))
    (sort!(collect(keys(common))), residual)
end

"""Independently remove only common monomial content supported on known units."""
function _localized_strip_unit_content(
        p::LPoly{Rational{BigInt}}, units::Set{Int})
    iszero(p) && return p
    terms = sort!(collect(p.terms); by = t -> t[1])
    common = Dict{Int,Int}(
        variable => exponent
        for (variable, exponent) in terms[1][1]
        if variable in units)
    for (monomial, _) in Iterators.drop(terms, 1)
        exponents = Dict(monomial)
        for variable in collect(keys(common))
            common[variable] = min(
                common[variable], get(exponents, variable, 0))
        end
    end
    first_coefficient = terms[1][2]
    normalized = Dict{LMono,Rational{BigInt}}()
    for (monomial, coefficient) in terms
        reduced = LMono([
            (variable, exponent - get(common, variable, 0))
            for (variable, exponent) in monomial
            if exponent - get(common, variable, 0) != 0])
        normalized[reduced] =
            get(normalized, reduced, zero(Rational{BigInt})) +
            coefficient / first_coefficient
    end
    _lnorm!(normalized)
    LPoly{Rational{BigInt}}(p.nv, normalized)
end

"""Canonical exact signature modulo a nonzero rational scalar.

The unit-content division can change the sparse-monomial ordering.  Normalize
against the first term *after* that division, matching the mathematical
scalar-equivalence relation without sharing the proposer implementation.
A term-count-dependent Tuple makes Set membership compile a new huge native
method for each polynomial shape. A complete, delimited string has the same
exact equality relation without that compilation cost; this is not a hash.
"""
function _localized_generator_signature(
        p::LPoly{Rational{BigInt}})
    terms = sort!(collect(p.terms); by = term -> term[1])
    isempty(terms) && return ""
    first_coefficient = terms[1][2]
    output = IOBuffer()
    for (monomial, coefficient) in terms
        print(output, length(monomial), ':')
        for (variable, exponent) in monomial
            print(output, variable, '^', exponent, ';')
        end
        scalar = coefficient / first_coefficient
        print(output, '=', numerator(scalar), '/', denominator(scalar), '\n')
    end
    String(take!(output))
end

"""Replay the exact localized presentation normalization without proposer helpers."""
function _localized_compact_generators(
        generators, units::Set{Int})
    seen = Set{String}()
    out = LPoly{Rational{BigInt}}[]
    for generator in generators
        iszero(generator) && continue
        normalized = _localized_strip_unit_content(
            generator, units)
        iszero(normalized) && continue
        signature = _localized_generator_signature(normalized)
        signature in seen && continue
        push!(seen, signature)
        push!(out, normalized)
    end
    out
end

"""Rebuild quotient units independently from exact full-ideal relations.

If a variable divides every term except one unit monomial, the relation gives
its inverse. Precompute those support implications, then close from 1 only.
The historical binomial-only mode and ordinary polynomial input restrictions
remain explicit. No proposer-derived unit set or radical certificate is used.
"""
function _localized_quotient_units(generators; binomial_only::Bool = true)
    implications = Tuple{Set{Int},Set{Int}}[]
    for p in generators
        all(c != 0 for c in values(p.terms)) || error("zero coefficient")
        all(i >= 1 && k >= 1 for m in keys(p.terms) for (i, k) in m) ||
            error("unit replay requires polynomial, not Laurent, generators")
        (length(p.terms) == 2 || (!binomial_only && length(p.terms) > 2)) || continue
        supports = [Set(i for (i, _) in m) for m in keys(p.terms)]
        occurrences = Dict{Int,Tuple{Int,Int}}()
        for (index, support) in enumerate(supports), variable in support
            count, index_sum = get(occurrences, variable, (0, 0))
            occurrences[variable] = (count + 1, index_sum + index)
        end
        n = length(supports)
        for (variable, (count, index_sum)) in occurrences
            count == n - 1 || continue
            missing = n * (n + 1) ÷ 2 - index_sum
            push!(implications, (supports[missing], Set([variable])))
        end
    end
    known = Set{Int}()
    while true
        inferred = copy(known)
        for (premise, conclusion) in implications
            issubset(premise, known) && union!(inferred, conclusion)
        end
        inferred == known && return known
        known = inferred
    end
end

"""Independent reconstruction of the final all-M1 nonvanishing factors.

This deliberately does not call the proposer-side helper.  It starts from the mathematical M1
unit set rebuilt from N, propagates every coordinate through the validated trace, clears only
M1-backed Laurent denominators, and canonicalizes common monomial factors."""
function _localized_m1_conditions(trace, kept::Vector{Int}, nv::Int,
                                  mathematical_units::Set{Int})
    T = Rational{BigInt}
    factors = Union{Nothing,LPoly{T}}[]
    occ = [Set{Int}() for _ in 1:nv]
    for i in sort!(collect(mathematical_units))
        push!(factors, _lvar(nv, i, one(T)))
        push!(occ[i], length(factors))
    end
    for (i, q) in trace
        affected = sort!(collect(occ[i]))
        for fi in affected
            p = factors[fi]
            p === nothing && continue
            oldvars = _dense_vars(p)
            any(m -> _lmexp(m, i) < 0, keys(p.terms)) &&
                error("localization factor retained a negative exponent")
            p2 = _lsubst(p, i, q)
            p2 === nothing && error("localization factor substitution failed")
            p2 = _clear_laurent(p2)
            newvars = _dense_vars(p2)
            for v in setdiff(oldvars, newvars)
                delete!(occ[v], fi)
            end
            for v in setdiff(newvars, oldvars)
                push!(occ[v], fi)
            end
            factors[fi] = p2
        end
        empty!(occ[i])
    end

    monomial_support = Set{Int}()
    residuals = Dict{Any,LPoly{T}}()
    for p0 in factors
        p0 === nothing && continue
        compact = _compact(p0, kept)
        compact === nothing &&
            error("localization factor still contains an eliminated variable")
        iszero(compact) && return LPoly{T}[compact]
        support, residual = _normalize_lcondition(compact)
        union!(monomial_support, support)
        if !(length(residual.terms) == 1 && isempty(first(keys(residual.terms))))
            sig = _l_condition_signature(residual)
            residuals[sig] = residual
        end
    end
    out = LPoly{T}[]
    if !isempty(monomial_support)
        push!(out, _lterm(
            length(kept), [(i, 1) for i in sort!(collect(monomial_support))], one(T)))
    end
    for sig in sort!(collect(keys(residuals)); by = repr)
        push!(out, residuals[sig])
    end
    out
end

function _lembed(p::LPoly{T}, total_nvars::Int) where {T}
    total_nvars >= p.nv || error("cannot embed into fewer variables")
    LPoly{T}(total_nvars, Dict{LMono,T}(copy(m) => c for (m, c) in p.terms))
end

function _localized_vdim_generators(compact, conditions, reduced_nvars::Int, anchor::Bool)
    T = Rational{BigInt}
    total_nvars = reduced_nvars + length(conditions) + (anchor ? 1 : 0)
    gens = LPoly{T}[_lembed(p, total_nvars) for p in compact]
    one_l = _lconst(total_nvars, one(T))
    for (j, p) in enumerate(conditions)
        z = _lvar(total_nvars, reduced_nvars + j, one(T))
        push!(gens, z * _lembed(p, total_nvars) - one_l)
    end
    anchor && push!(gens, _lvar(total_nvars, total_nvars, one(T)))
    gens
end

"Reconstruct successive isomorphic quotient presentations, including nilpotents and all inverses."
function _replay_quotient_reductions(gens, nv, rounds; progress = nothing)
    checks = Any[]
    out(ok) = (replayed = ok, generators = gens, nvars = nv, checks = checks)
    for (ordinal, row) in enumerate(rounds)
        _emit_progress(progress, "quotient_start", (
            completed = ordinal - 1, total = length(rounds), input_count = length(gens),
            original_variables = nv))
        trace, kept = try
            ([(Int(r["variable"]), _parse_ltrace_poly(
                r["expression"], nv, "sparse_monomials@v1")) for r in row["trace"]],
             Int.(row["kept_indices"]))
        catch
            push!(checks, Dict("binding_quotient_trace" => false))
            return out(false)
        end
        units = _localized_quotient_units(gens; binomial_only = false)
        replay = _replay_localized_trace(gens, trace, kept, nv, units; progress = progress)
        push!(checks, replay.checks)
        replay.generators === nothing && return out(false)
        compact_units = Set(j for (j, i) in enumerate(kept) if i in units)
        compact = _localized_compact_generators(replay.generators, compact_units)
        # Transport ALL independently proved units, not just denominators
        # appearing in a stored trace. Dropping one could add zero components.
        conditions = _localized_m1_conditions(trace, kept, nv, units)
        anchor = isempty(kept) && isempty(conditions)
        gens = _localized_vdim_generators(compact, conditions, length(kept), anchor)
        gens = _localized_compact_generators(gens,
            _localized_quotient_units(gens; binomial_only = false))
        nv = length(kept) + length(conditions) + (anchor ? 1 : 0)
        _emit_progress(progress, "quotient_returned", (
            completed = ordinal, total = length(rounds), input_count = length(gens),
            retained_variables = nv))
    end
    out(true)
end

function _lpoly_to_presolve(p::LPoly{Rational{BigInt}})
    out = Solve.Presolve.SP()
    for (monomial, coefficient) in p.terms
        Solve.Presolve._padd!(
            out, Solve.Presolve.SM(copy(monomial)), coefficient)
    end
    out
end

function _presolve_to_lpoly(
        p::Solve.Presolve.SP, nvars::Int)
    LPoly{Rational{BigInt}}(
        nvars,
        Dict{LMono,Rational{BigInt}}(
            LMono(copy(monomial)) => coefficient
            for (monomial, coefficient) in p))
end

"""Replay every v2 membership closure against recomputed toric branches."""
function _replay_toric_branch_membership_cover(doc, analysis)
    checks = Dict{String,Any}()
    out(ok) = (replayed = ok, checks = checks)
    ctx = get(doc, "context", Dict())
    checks["binding_branch_closure_policy"] =
        get(ctx, "branch_closure_policy", "") ==
        "character_or_exact_localized_membership@v1"
    checks["binding_branch_closure_policy"] || return out(false)

    rows = get(doc, "branch_membership_witnesses", Any[])
    survivors = [
        branch for branch in analysis.branches.branches
        if !branch.closed]
    expected_masks = Set(branch.mask for branch in survivors)
    observed_masks = try
        String[row["mask"] for row in rows]
    catch
        String[]
    end
    checks["binding_branch_membership_partition"] =
        length(observed_masks) == length(unique(observed_masks)) &&
        Set(observed_masks) == expected_masks
    checks["binding_branch_membership_partition"] ||
        return out(false)

    branch_by_mask = Dict(branch.mask => branch for branch in survivors)
    replays = Any[]
    all_replayed = true
    for row in rows
        mask = String(row["mask"])
        branch = branch_by_mask[mask]
        presentation = try
            Solve._toric_branch_presentation(
                analysis.toric,
                branch.zero_variables,
                branch.nonzero_variables)
        catch
            all_replayed = false
            push!(replays, Dict{String,Any}(
                "mask" => mask, "replayed" => false,
                "checks" => Dict{String,Any}(
                    "binding_branch_presentation" => false)))
            continue
        end
        metadata_ok =
            get(row, "normalization", "") ==
                "zero_substitution_then_unit_content@v1" &&
            try
                Int.(row["unit_indices"]) ==
                    sort!(collect(presentation.units))
            catch
                false
            end
        nested = get(row, "witness", Dict())
        nested_context = get(nested, "context", Dict())
        nested_scope_ok =
            get(nested, "schema", "") == "witness@v1" &&
            get(nested_context, "system", "") ==
                "toric_branch_localized" &&
            get(nested_context, "branch_mask", "") == mask &&
            get(nested_context, "branch_normalization", "") ==
                "zero_substitution_then_unit_content@v1" &&
            try
                Int.(nested_context["branch_unit_indices"]) ==
                    sort!(collect(presentation.units))
            catch
                false
            end
        branch_replay = if metadata_ok && nested_scope_ok
            generators = [
                _presolve_to_lpoly(p, presentation.nvars)
                for p in presentation.gens]
            one_q = one(Rational{BigInt})
            expected_bubble = prod(
                (_lvar(presentation.nvars, i, one_q)
                 for i in sort!(collect(presentation.units)));
                init = _lconst(presentation.nvars, one_q))
            try
                _replay_empty_laurent(
                    nested, generators;
                    expected_bub = expected_bubble)
            catch
                Dict{String,Any}(
                    "replayed" => false,
                    "checks" => Dict{String,Any}(
                        "cofactor_identity_bub_s" => false))
            end
        else
            Dict{String,Any}(
                "replayed" => false,
                "checks" => Dict{String,Any}(
                    "binding_branch_metadata" => metadata_ok,
                    "binding_branch_witness_scope" =>
                        nested_scope_ok))
        end
        branch_replay["mask"] = mask
        branch_replay["checks"]["binding_branch_metadata"] =
            metadata_ok
        branch_replay["checks"]["binding_branch_witness_scope"] =
            nested_scope_ok
        all_replayed &= get(branch_replay, "replayed", false)
        push!(replays, branch_replay)
    end
    checks["branch_membership_replays"] = replays
    checks["all_surviving_branches_membership_closed"] =
        all_replayed && length(rows) == length(survivors)
    out(checks["all_surviving_branches_membership_closed"])
end

"""Replay a v3 identity on the complete transformed toric localization."""
function _replay_toric_global_membership(doc, analysis)
    checks = Dict{String,Any}()
    out(ok) = (replayed = ok, checks = checks)
    ctx = get(doc, "context", Dict())
    checks["binding_branch_closure_policy"] =
        get(ctx, "branch_closure_policy", "") ==
        "global_exact_localized_membership@v1"
    checks["binding_branch_closure_policy"] || return out(false)

    nested = get(
        doc, "toric_global_membership_witness", Dict())
    nested_context = get(nested, "context", Dict())
    expected_units = sort!(collect(analysis.toric.units))
    checks["binding_global_membership_scope"] =
        get(nested, "schema", "") == "witness@v1" &&
        get(nested_context, "system", "") ==
            "toric_global_localized" &&
        get(nested_context, "normalization", "") ==
            "complete_toric_localized_ideal@v1" &&
        try
            Int.(nested_context["unit_indices"]) ==
                expected_units
        catch
            false
        end
    checks["binding_global_membership_scope"] ||
        return out(false)

    generators = [
        _presolve_to_lpoly(p, analysis.toric.nvars)
        for p in analysis.toric.gens]
    one_q = one(Rational{BigInt})
    expected_bubble = prod(
        (_lvar(analysis.toric.nvars, i, one_q)
         for i in expected_units);
        init = _lconst(analysis.toric.nvars, one_q))
    replay = try
        _replay_empty_laurent(
            nested, generators;
            expected_bub = expected_bubble)
    catch
        Dict{String,Any}(
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "cofactor_identity_bub_s" => false))
    end
    checks["global_membership_replay"] = replay
    checks["global_localized_ideal_closed"] =
        get(replay, "replayed", false)
    out(checks["global_localized_ideal_closed"])
end

"""Independent reconstruction for the toric full-determinant witness route."""
function _replay_toric_branch_pentagon(
        doc, labels, unit, Nc;
        progress = (_event, _details) -> nothing)
    replay_started = time()
    report(event, details = NamedTuple()) =
        _emit_progress(
            progress,
            event,
            merge(
                details,
                (elapsed_seconds =
                    round(time() - replay_started; digits = 3),)))
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}("replayed" => ok, "checks" => checks)
    schema = String(get(doc, "schema", ""))
    checks["binding_schema"] =
        schema in (
            "toric-branch-witness@v1",
            "toric-branch-witness@v2",
            "toric-branch-witness@v3")
    checks["binding_claim_kind"] =
        get(get(doc, "claim", Dict()), "kind", "") == "empty"
    (checks["binding_schema"] && checks["binding_claim_kind"]) ||
        return out(false)
    ctx = get(doc, "context", Dict())
    checks["binding_system"] =
        get(ctx, "system", "") ==
        "pentagon_toric_full_determinant"
    checks["binding_localization_scope"] =
        get(ctx, "localization_scope", "") ==
        "all_m1_and_all_associator_determinants"
    checks["binding_determinant_scope"] =
        get(ctx, "determinant_scope", "") ==
        "all_distinct_nontrivial_multiplicity_free_f_blocks"
    checks["binding_toric_policy"] =
        get(ctx, "smith_transform_limit", 0) ==
            Solve.TORIC_SNF_TRANSFORM_LIMIT &&
        get(
            ctx, "smith_full_entry_limit",
            Solve.TORIC_SNF_FULL_ENTRY_LIMIT) ==
            Solve.TORIC_SNF_FULL_ENTRY_LIMIT &&
        0 <= get(ctx, "max_branch_variables", -1) <=
            Solve.TORIC_MAX_BRANCH_VARIABLES
    all(checks[key] for key in (
        "binding_system", "binding_localization_scope",
        "binding_determinant_scope", "binding_toric_policy")) ||
        return out(false)

    gauge_fixed = try
        Bool(ctx["gauge_fixed"])
    catch
        false
    end
    gauge_mode = String(get(ctx, "gauge_mode", ""))
    gauge_complement = try
        Int.(get(ctx, "gauge_complement_indices", Int[]))
    catch
        Int[]
    end
    complement_is_canonical =
        gauge_complement == sort!(unique(copy(gauge_complement)))
    expected_gauge_fixed =
        gauge_mode == "c4_m1_complement" ? true :
        gauge_mode == "full_basis" ?
            !isempty(Solve.gauge_fixed_keys(
                Solve.pentagon_keys(labels, unit, Nc),
                labels, unit, Nc)) :
            false
    checks["binding_gauge_scope"] =
        gauge_fixed == expected_gauge_fixed &&
        complement_is_canonical &&
        ((gauge_mode == "c4_m1_complement" &&
          !isempty(gauge_complement) &&
          haskey(ctx, "gauge_complement_indices")) ||
         (gauge_mode == "full_basis" &&
          isempty(gauge_complement) &&
          !haskey(ctx, "gauge_complement_indices")))
    checks["binding_gauge_scope"] || return out(false)
    report("pentagon_rebuild_start")
    keys, original_nvars, _, _, generators = try
        _pentagon_laurent(
            labels, unit, Nc, true;
            gauge_mode = gauge_mode,
            gauge_complement = gauge_complement)
    catch
        checks["binding_gauge_scope"] = false
        return out(false)
    end
    report(
        "pentagon_rebuild_done",
        (generators = length(generators),
         variables = original_nvars))
    checks["binding_original_nvars"] =
        original_nvars == Int(get(ctx, "original_nvars", -1))
    checks["binding_original_nvars"] || return out(false)

    rows = get(ctx, "trace", Any[])
    checks["binding_trace_sha256"] =
        SHA.bytes2hex(SHA.sha256(Solve.canonical_json(rows))) ==
        get(ctx, "trace_sha256", "")
    checks["binding_trace_encoding"] =
        get(ctx, "trace_encoding", "") ==
        "sparse_monomials@v1"
    (checks["binding_trace_sha256"] &&
     checks["binding_trace_encoding"]) || return out(false)
    trace = try
        [(Int(row["variable"]),
          _parse_ltrace_poly(
              row["expression"], original_nvars,
              "sparse_monomials@v1"))
         for row in rows]
    catch
        checks["binding_trace_shape"] = false
        return out(false)
    end
    checks["binding_trace_shape"] = true
    eliminated = first.(trace)
    kept = try
        Int.(ctx["kept_indices"])
    catch
        Int[]
    end
    checks["binding_kept_indices"] =
        length(unique(eliminated)) == length(eliminated) &&
        kept == sort!(collect(
            setdiff(Set(1:original_nvars), Set(eliminated)))) &&
        Int(get(doc, "nvars", -1)) == length(kept)
    checks["binding_kept_indices"] || return out(false)

    mathematical_units = Solve.m1_unit_keys(keys)
    units = try
        Set(Int.(ctx["unit_indices"]))
    catch
        Set{Int}()
    end
    checks["binding_m1_units"] = units == mathematical_units
    checks["binding_m1_units"] || return out(false)
    denominators_ok = true
    for (_, expression) in trace
        for monomial in Base.keys(expression.terms), (v, exponent) in monomial
            if exponent < 0 && !(v in mathematical_units)
                denominators_ok = false
                break
            end
        end
        denominators_ok || break
    end
    checks["binding_trace_denominators"] = denominators_ok
    denominators_ok || return out(false)

    # Validate every proposed elimination against an independently rebuilt
    # current generator and update only its exact occurrence component.
    current = Vector{Union{Nothing,LPoly{Rational{BigInt}}}}(
        undef, length(generators))
    occurrence = [Set{Int}() for _ in 1:original_nvars]
    for (generator_index, generator) in enumerate(generators)
        if iszero(generator)
            current[generator_index] = nothing
        else
            current[generator_index] = generator
            for variable in _dense_vars(generator)
                push!(occurrence[variable], generator_index)
            end
        end
    end
    report(
        "trace_replay_start",
        (steps = length(trace), generators = length(generators)))
    trace_exact = true
    denominator_clear_boundaries = 0
    for (trace_index, (variable, expression)) in enumerate(trace)
        if !(1 <= variable <= original_nvars) ||
           any(_lmexp(monomial, variable) != 0
               for monomial in Base.keys(expression.terms))
            trace_exact = false
            break
        end
        pivot_index, normalized, normalization_valid =
            _trace_replay_pivot!(
                current, occurrence, variable, expression,
                mathematical_units)
        normalization_valid || (trace_exact = false; break)
        normalized && (denominator_clear_boundaries += 1)
        if pivot_index === nothing
            trace_exact = false
            break
        end
        pivot = current[pivot_index]
        for v in _dense_vars(pivot)
            delete!(occurrence[v], pivot_index)
        end
        current[pivot_index] = nothing
        for generator_index in sort!(
                collect(occurrence[variable]))
            generator = current[generator_index]
            generator === nothing && continue
            old_variables = _dense_vars(generator)
            substituted = _lsubst(
                generator, variable, expression)
            if substituted === nothing
                trace_exact = false
                break
            end
            new_variables = iszero(substituted) ?
                            Set{Int}() :
                            _dense_vars(substituted)
            for v in setdiff(old_variables, new_variables)
                delete!(occurrence[v], generator_index)
            end
            for v in setdiff(new_variables, old_variables)
                push!(occurrence[v], generator_index)
            end
            current[generator_index] =
                iszero(substituted) ? nothing : substituted
        end
        trace_exact || break
        empty!(occurrence[variable])
        if trace_index % 100 == 0 ||
           trace_index == length(trace)
            report(
                "trace_replay_progress",
                (completed = trace_index, total = length(trace)))
        end
    end
    checks["trace_exact"] = trace_exact
    checks["trace_denominator_clear_boundaries"] =
        denominator_clear_boundaries
    trace_exact || return out(false)
    report("trace_replay_done", (steps = length(trace),))

    compact_laurent = LPoly{Rational{BigInt}}[]
    for generator in current
        generator === nothing && continue
        compact_generator = _compact(
            _clear_laurent(generator), kept)
        compact_generator === nothing &&
            return out(false)
        iszero(compact_generator) ||
            push!(compact_laurent, compact_generator)
    end
    compact = _lpoly_to_presolve.(compact_laurent)
    report(
        "compact_reduced_done",
        (generators = length(compact),
         terms = sum(length, compact; init = 0)))

    report("m1_conditions_start")
    m1_laurent = try
        _localized_m1_conditions(
            trace, kept, original_nvars,
            mathematical_units)
    catch
        checks["binding_m1_conditions"] = false
        return out(false)
    end
    checks["binding_m1_conditions"] = true
    m1_conditions = _lpoly_to_presolve.(m1_laurent)
    report(
        "m1_conditions_done",
        (conditions = length(m1_conditions),
         terms = sum(length, m1_conditions; init = 0)))

    report("determinant_build_start")
    determinant_data = Solve._toric_associator_determinants(
        keys, labels, unit, Nc)
    report(
        "determinant_build_done",
        (determinants = length(determinant_data.polynomials),
         terms = sum(length, determinant_data.polynomials; init = 0)))
    determinant_laurent = [
        _presolve_to_lpoly(p, original_nvars)
        for p in determinant_data.polynomials]
    determinant_trace_ok = true
    report(
        "determinant_trace_start",
        (steps = length(trace),
         determinants = length(determinant_laurent)))
    for (trace_index, (variable, expression)) in enumerate(trace)
        for i in eachindex(determinant_laurent)
            determinant = determinant_laurent[i]
            variable in _dense_vars(determinant) || continue
            substituted = _lsubst(
                determinant, variable, expression)
            if substituted === nothing
                determinant_trace_ok = false
                break
            end
            # The proposer clears M1-backed Laurent denominators after each
            # substitution; reproduce that exact polynomial presentation before
            # the next trace variable is considered.
            determinant_laurent[i] = _clear_laurent(substituted)
        end
        determinant_trace_ok || break
        if trace_index % 100 == 0 ||
           trace_index == length(trace)
            report(
                "determinant_trace_progress",
                (completed = trace_index, total = length(trace)))
        end
    end
    checks["determinant_trace_exact"] = determinant_trace_ok
    determinant_trace_ok || return out(false)
    determinant_conditions = Solve.Presolve.SP[]
    for determinant in determinant_laurent
        compact_determinant = _compact(
            _clear_laurent(determinant), kept)
        if compact_determinant === nothing
            checks["determinant_trace_exact"] = false
            return out(false)
        end
        push!(
            determinant_conditions,
            _lpoly_to_presolve(compact_determinant))
    end
    checks["determinant_count"] =
        length(determinant_conditions)
    report(
        "determinant_trace_done",
        (determinants = length(determinant_conditions),
         terms = sum(length, determinant_conditions; init = 0)))

    remap = Dict(old => new for (new, old) in enumerate(kept))
    base_units = Set(
        remap[i] for i in kept if i in mathematical_units)
    report("toric_recompute_start")
    core = Solve._toric_full_determinant_from_compact(
        compact, m1_conditions, determinant_conditions,
        base_units, length(kept);
        transform_limit = Int(ctx["smith_transform_limit"]),
        full_snf_entry_limit = Int(get(
            ctx, "smith_full_entry_limit",
            Solve.TORIC_SNF_FULL_ENTRY_LIMIT)),
        max_branch_variables = Int(ctx["max_branch_variables"]),
        progress = (
            event, details) ->
            report("toric_" * event, details))
    report("toric_recompute_done")
    analysis = merge(
        core, (determinants = determinant_data,))
    recomputed = _toric_analysis_document(analysis)
    checks["binding_analysis"] =
        Solve.canonical_json(recomputed) ==
        Solve.canonical_json(get(doc, "analysis", Dict()))
    checks["binding_analysis"] || return out(false)
    report("analysis_binding_done")
    branches = analysis.branches
    if schema == "toric-branch-witness@v3"
        # A single identity in the complete transformed localization closes
        # every value of every nonunit coordinate simultaneously.  No
        # exponential zero/nonzero branch set is asserted or materialized.
        global_membership =
            _replay_toric_global_membership(doc, analysis)
        report(
            "global_membership_replay_done",
            (replayed = global_membership.replayed,))
        merge!(checks, global_membership.checks)
        checks["branch_partition_exhaustive"] = false
        checks["binding_branch_membership_partition"] = true
        checks["all_surviving_branches_membership_closed"] =
            global_membership.replayed
        checks["all_branches_closed"] =
            global_membership.replayed
        return out(global_membership.replayed)
    end
    expected_masks = if analysis.toric.inconsistent
        Set([""])
    else
        n = length(branches.branch_variables)
        Set(
            join(iszero(mask & (1 << (j - 1))) ? "0" : "1"
                 for j in 1:n)
            for mask in 0:((1 << n) - 1))
    end
    observed_masks = Set(row.mask for row in branches.branches)
    checks["branch_partition_exhaustive"] =
        observed_masks == expected_masks &&
        length(observed_masks) == length(branches.branches)
    checks["all_branches_closed"] =
        analysis.certified &&
        branches.certified &&
        branches.survivors == 0 &&
        all(row.closed for row in branches.branches)
    if schema == "toric-branch-witness@v1"
        checks["binding_branch_closure_policy"] =
            !haskey(ctx, "branch_closure_policy") &&
            !haskey(doc, "branch_membership_witnesses")
        checks["binding_branch_membership_partition"] = true
        checks["all_surviving_branches_membership_closed"] =
            branches.survivors == 0
        return out(checks["branch_partition_exhaustive"] &&
                   checks["binding_branch_closure_policy"] &&
                   checks["all_branches_closed"])
    end
    membership = _replay_toric_branch_membership_cover(
        doc, analysis)
    merge!(checks, membership.checks)
    checks["all_branches_closed"] =
        checks["branch_partition_exhaustive"] &&
        membership.replayed &&
        branches.closed + branches.survivors ==
            length(branches.branches)
    out(checks["all_branches_closed"])
end

function _replay_localized_pentagon(doc, labels, unit, Nc; progress = nothing)
    ctx = doc["context"]
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}("replayed" => ok, "checks" => checks)
    system = String(get(ctx, "system", ""))
    localized_stratum = system == "strata" &&
        get(ctx, "localization_model", "") == "rabinowitsch_factors@v1"
    localized_rabinowitsch =
        localized_stratum || system in (
            "pentagon_localized_vdim",
            "pentagon_localized_rabinowitsch")
    checks["binding_localized_system"] =
        localized_stratum || system in (
            "pentagon_localized",
            "pentagon_localized_vdim",
            "pentagon_localized_rabinowitsch")
    checks["binding_localized_system"] || return out(false)
    gauge_fixed = Bool(ctx["gauge_fixed"])
    gauge_mode = String(get(ctx, "gauge_mode",
                            gauge_fixed ? "full_basis" : "none"))
    gauge_complement = try
        Int.(get(ctx, "gauge_complement_indices", Int[]))
    catch
        Int[]
    end
    _emit_progress(progress, "original_generators_start", (;))
    started = time_ns()
    keys, nv, vars, _, gens = _pentagon_laurent(
        labels, unit, Nc, gauge_fixed; gauge_mode = gauge_mode,
        gauge_complement = gauge_complement)
    if localized_stratum
        checks["binding_stratum_scope"] = try
            Solve.c4_gauge_basis(keys, labels, unit, Nc, gauge_complement)
            # _pentagon_laurent already binds gauge_fixed to the actual basis,
            # including a valid empty M1 basis. Never invent a gauge equation.
            gauge_mode == "m1_basis" &&
                get(doc["claim"], "kind", "") == "empty" &&
                Int(ctx["pivot_index"]) in gauge_complement
        catch
            false
        end
        checks["binding_stratum_scope"] || return out(false)
        push!(gens, vars[Int(ctx["pivot_index"])])
    end
    _emit_progress(progress, "original_generators_returned", (
        completed = length(gens), total = length(gens), original_variables = nv,
        duration_nanoseconds = time_ns() - started))
    checks["binding_gauge_basis"] =
        gauge_mode != "c4_m1_complement" || !isempty(gauge_complement)
    checks["binding_gauge_basis"] || return out(false)
    checks["binding_original_nvars"] = (nv == Int(ctx["original_nvars"]))
    checks["binding_reduced_nvars"] = localized_rabinowitsch ?
        (Int(ctx["reduced_nvars"]) == length(ctx["kept_indices"])) :
        (Int(doc["nvars"]) == length(ctx["kept_indices"]))
    (checks["binding_original_nvars"] && checks["binding_reduced_nvars"]) || return out(false)

    rows = ctx["trace"]
    checks["binding_trace_sha256"] =
        SHA.bytes2hex(SHA.sha256(Solve.canonical_json(rows))) == ctx["trace_sha256"]
    checks["binding_trace_sha256"] || return out(false)
    encoding = get(ctx, "trace_encoding", "dense_exponents@v1")
    checks["binding_trace_encoding"] =
        encoding in ("dense_exponents@v1", "sparse_monomials@v1")
    checks["binding_trace_encoding"] || return out(false)
    trace = [(Int(r["variable"]),
              _parse_ltrace_poly(r["expression"], nv, encoding)) for r in rows]
    kept = Int.(ctx["kept_indices"])

    units = Set(Int.(ctx["unit_indices"]))
    mathematical_units = Solve.m1_unit_keys(keys)
    checks["binding_m1_units"] = issubset(units, mathematical_units)
    checks["binding_m1_units"] || return out(false)
    trace_replay = _replay_localized_trace(gens, trace, kept, nv, units; progress = progress)
    merge!(checks, trace_replay.checks)
    trace_replay.generators === nothing && return out(false)
    compact = trace_replay.generators
    generator_normalization = String(get(
        ctx, "generator_normalization", "none@v1"))
    checks["binding_generator_normalization"] =
        generator_normalization in
            Solve.C4_LOCALIZED_GENERATOR_NORMALIZATIONS &&
        (localized_rabinowitsch ||
         generator_normalization == "none@v1")
    checks["binding_generator_normalization"] || return out(false)
    if generator_normalization != "none@v1"
        compact_units = Set(
            compact_index
            for (compact_index, original_index) in enumerate(kept)
            if original_index in mathematical_units)
        compact = _localized_compact_generators(
            compact, compact_units)
    end
    reduced_nv = length(kept)
    one_q = one(Rational{BigInt})
    lambda = _lconst(reduced_nv, one_q)
    for (j, i) in enumerate(kept)
        i in units && (lambda *= _lvar(reduced_nv, j, one_q))
    end
    if localized_rabinowitsch
        checks["binding_field"] = get(doc, "coeff_field", nothing) == "QQ"
        checks["binding_localization_model"] =
            get(ctx, "localization_model", "") == "rabinowitsch_factors@v1"
        checks["binding_localization_unit_scope"] =
            get(ctx, "localization_unit_scope", "") == "all_m1_1x1"
        (checks["binding_field"] && checks["binding_localization_model"] &&
         checks["binding_localization_unit_scope"]) || return out(false)
        conditions = try
            _localized_m1_conditions(trace, kept, nv, mathematical_units)
        catch
            checks["binding_localization_factors"] = false
            return out(false)
        end
        factor_count = length(conditions)
        checks["binding_localization_factors"] =
            factor_count == Int(ctx["localization_factor_count"])
        checks["binding_localization_factors"] || return out(false)
        anchor = Bool(get(ctx, "zero_dimensional_anchor", false))
        checks["binding_zero_dimensional_anchor"] =
            anchor == (reduced_nv == 0 && factor_count == 0)
        checks["binding_zero_dimensional_anchor"] || return out(false)
        total_nvars = reduced_nv + factor_count + (anchor ? 1 : 0)
        proof_gens = _localized_vdim_generators(
            compact, conditions, reduced_nv, anchor)
        if generator_normalization in ("binomial_unit_content_scalar_dedup@v1",
                                       "polynomial_unit_content_scalar_dedup@v1")
            proof_gens = _localized_compact_generators(
                proof_gens, _localized_quotient_units(proof_gens;
                    binomial_only = generator_normalization ==
                        "binomial_unit_content_scalar_dedup@v1"))
        end
        if haskey(ctx, "quotient_reductions")
            rounds = ctx["quotient_reductions"]
            checks["binding_quotient_scope"] =
                (system == "pentagon_localized_vdim" || localized_stratum) &&
                rounds isa AbstractVector
            checks["binding_quotient_scope"] || return out(false)
            quotient = _replay_quotient_reductions(
                proof_gens, total_nvars, rounds; progress = progress)
            checks["quotient_reductions"] = quotient.checks
            quotient.replayed || return out(false)
            proof_gens, total_nvars = quotient.generators, quotient.nvars
        end
        checks["binding_total_nvars"] = Int(doc["nvars"]) == total_nvars
        checks["binding_total_nvars"] || return out(false)
        _emit_progress(progress, "groebner_start", (
            completed = 0, total = length(proof_gens),))
        basis_started = time_ns()
        rep = _replay(doc, [_l_to_spoly(p) for p in proof_gens], nothing; progress = progress)
        _emit_progress(progress, rep["replayed"] ? "groebner_returned" : "groebner_failed", (
            completed = length(proof_gens), total = length(proof_gens),
            duration_nanoseconds = time_ns() - basis_started))
        merge!(checks, rep["checks"])
        return Dict{String,Any}(
            "replayed" => Bool(rep["replayed"]), "checks" => checks)
    end
    sat = String(ctx["saturation_element"])
    checks["binding_saturation_mode"] = sat in ("none", "localization")
    checks["binding_saturation_mode"] || return out(false)
    rep = get(doc, "gens_hash_encoding", "dense_exponents@v1") == "sparse_stream@v1" ?
          _replay_empty_laurent(doc, compact; expected_bub = lambda) :
          _replay(doc, [_l_to_spoly(p) for p in compact], nothing;
                  expected_bub = _l_to_spoly(lambda))
    merge!(checks, rep["checks"])
    Dict{String,Any}("replayed" => Bool(rep["replayed"]), "checks" => checks)
end

function _replay_strata_laurent_docs(docs, labels, unit, Nc; progress = nothing)
    isempty(docs) && return Dict{String,Any}[]
    first_ctx = docs[1]["context"]
    gauge_fixed = Bool(first_ctx["gauge_fixed"])
    gauge_mode = String(get(first_ctx, "gauge_mode",
                            gauge_fixed ? "full_basis" : "none"))
    keys, nv, vars, U, base_gens = _pentagon_laurent(
        labels, unit, Nc, gauge_fixed; gauge_mode = gauge_mode)
    mathematical_units = Solve.m1_unit_keys(keys)
    declared_complement = try
        Int.(get(first_ctx, "gauge_complement_indices", Int[]))
    catch
        Int[]
    end
    explicit_complement = haskey(first_ctx, "gauge_complement_indices")
    complement_valid = true
    expected_pivots = if explicit_complement
        complement_valid =
            declared_complement == sort!(unique(copy(declared_complement)))
        if complement_valid
            complement_valid = try
                Solve.c4_gauge_basis(
                    keys, labels, unit, Nc, declared_complement)
                true
            catch
                false
            end
        end
        declared_complement
    else
        [
            i for i in Solve.gauge_fixed_keys(keys, labels, unit, Nc)
            if !(i in mathematical_units)
        ]
    end
    expected_bub = Solve.bubble_product(
        labels, unit, Nc, U, _lconst(nv, one(Rational{BigInt})))
    out = Dict{String,Any}[]
    for (ordinal, doc) in enumerate(docs)
        _emit_progress(progress, "stratum_start", (completed = ordinal - 1, total = length(docs),))
        ctx = doc["context"]
        system = String(get(ctx, "system", ""))
        same_scope = (system in ("strata", "strata_product") &&
                      Bool(ctx["gauge_fixed"]) == gauge_fixed &&
                      String(get(ctx, "gauge_mode",
                                 Bool(ctx["gauge_fixed"]) ? "full_basis" : "none")) ==
                          gauge_mode &&
                      haskey(ctx, "gauge_complement_indices") ==
                          explicit_complement &&
                      (!explicit_complement ||
                       try
                           Int.(ctx["gauge_complement_indices"]) ==
                               declared_complement
                       catch
                           false
                       end))
        if !same_scope
            push!(out, Dict{String,Any}(
                "replayed" => false,
                "checks" => Dict{String,Any}("binding_strata_scope" => false)))
            continue
        end
        proof_gens = base_gens
        scope_checks = Dict{String,Any}(
            "binding_strata_scope" => true,
            "binding_gauge_complement" => complement_valid)
        if !complement_valid
            push!(out, Dict{String,Any}(
                "replayed" => false, "checks" => scope_checks))
            continue
        end
        if system == "strata"
            pi = try
                Int(ctx["pivot_index"])
            catch
                0
            end
            scope_checks["binding_pivot_index"] = pi in expected_pivots
            if !scope_checks["binding_pivot_index"]
                push!(out, Dict{String,Any}(
                    "replayed" => false, "checks" => scope_checks))
                continue
            end
            proof_gens = vcat(base_gens, [vars[pi]])
        else
            pis = try
                Int.(ctx["pivot_indices"])
            catch
                Int[]
            end
            scope_checks["binding_product_pivots"] = pis == expected_pivots
            if !scope_checks["binding_product_pivots"]
                push!(out, Dict{String,Any}(
                    "replayed" => false, "checks" => scope_checks))
                continue
            end
            product_pivot = prod((vars[i] for i in pis);
                                 init = _lconst(nv, one(Rational{BigInt})))
            proof_gens = vcat(base_gens, [product_pivot])
        end
        rep = _replay_empty_laurent(
            doc, proof_gens; expected_bub = expected_bub)
        merge!(rep["checks"], scope_checks)
        push!(out, rep)
        _emit_progress(progress, "stratum_returned", (completed = ordinal, total = length(docs), replayed = rep["replayed"]))
    end
    out
end

"""Replay a set of stratum witnesses against one independently rebuilt pentagon system.  Every
witness still checks its own full generator hash and cofactor identity; sharing the immutable
base system only removes repeated parsing and allocation."""
function replay_pentagon_strata(paths::Vector{String}, labels, unit, Nc; progress = nothing)
    docs = [JSON.parsefile(path) for path in paths]
    all(get(doc, "gens_hash_encoding", "dense_exponents@v1") == "sparse_stream@v1" &&
        !haskey(doc["context"], "localization_model")
        for doc in docs) ||
        return [replay_pentagon(path, labels, unit, Nc; progress = progress) for path in paths]
    _replay_strata_laurent_docs(docs, labels, unit, Nc; progress = progress)
end

function _presolve_to_replay_poly(p, total_nvars::Int)
    coefficients =
        Dict{Vector{Int},Rational{BigInt}}()
    for (monomial, coefficient) in p
        exponents = zeros(Int, total_nvars)
        for (variable, exponent) in monomial
            1 <= variable <= total_nvars ||
                error("chart condition variable is out of range")
            exponent >= 0 ||
                error("chart condition is not a polynomial")
            exponents[variable] = exponent
        end
        coefficients[exponents] =
            get(
                coefficients, exponents,
                zero(Rational{BigInt})) +
            Rational{BigInt}(coefficient)
        iszero(coefficients[exponents]) &&
            delete!(coefficients, exponents)
    end
    SPoly{Rational{BigInt}}(
        total_nvars, coefficients)
end

"""Rebuild and replay one full-ideal chart witness from N alone.

The chart leaf is rebound to the deterministic support-rank tree.  The replay
backend reconstructs all Pentagon equations, zero premises, gauge equations,
M1 conditions, F-block determinants, and Rabinowitsch equations without
reading stored generators or invoking a Groebner engine.
"""
function _replay_full_ideal_chart(doc, labels, unit, Nc; progress = nothing)
    ctx = doc["context"]
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "replayed" => ok, "checks" => checks)
    checks["binding_field"] =
        doc["coeff_field"] == "QQ"
    checks["binding_tree_version"] =
        get(ctx, "tree_version", "") ==
        Solve.FULL_IDEAL_CHART_TREE_VERSION
    checks["binding_nondegeneracy_model"] =
        get(ctx, "nondegeneracy_model", "") ==
        Solve.FULL_IDEAL_NONDEGENERACY_MODEL
    checks["binding_point_count_model"] =
        get(ctx, "point_count_model", "") ==
        Solve.FULL_IDEAL_POINT_COUNT_MODEL
    all(values(checks)) || return out(false)

    keys = Solve.pentagon_keys(labels, unit, Nc)
    isempty(keys) && return out(false)
    preferred = try
        Int.(ctx["preferred_complement_indices"])
    catch
        return out(false)
    end
    tree = try
        Solve._full_ideal_chart_tree(
            keys, labels, unit, Nc;
            preferred_complement = preferred)
    catch
        return out(false)
    end
    leaf_id = String(get(ctx, "leaf_id", ""))
    leaf_position =
        findfirst(
            leaf -> leaf["leaf_id"] == leaf_id,
            tree.leaves)
    checks["binding_leaf_id"] =
        leaf_position !== nothing
    checks["binding_leaf_id"] || return out(false)
    leaf = tree.leaves[leaf_position]
    fixed = try
        Int.(ctx["fixed_indices"])
    catch
        return out(false)
    end
    zeros = try
        Int.(ctx["zero_indices"])
    catch
        return out(false)
    end
    checks["binding_leaf_kind"] =
        String(get(ctx, "leaf_kind", "")) ==
        String(leaf["kind"])
    checks["binding_fixed_indices"] =
        fixed == Int.(leaf["fixed_indices"])
    checks["binding_zero_indices"] =
        zeros == Int.(leaf["zero_indices"])
    checks["binding_decision_path"] =
        get(ctx, "decision_path", Any[]) ==
        leaf["decision_path"]
    checks["binding_gauge_flag"] =
        Bool(get(ctx, "gauge_fixed", false)) ==
        !isempty(fixed)
    all(values(checks)) || return out(false)

    original_nvars = length(keys)
    fixed_set = Set(fixed)
    condition_specs = Any[]
    for i in sort!(
            collect(Solve.m1_unit_keys(keys)))
        i in fixed_set && continue
        push!(condition_specs, (:coordinate, i))
    end
    m1_count = length(condition_specs)
    determinant_data =
        Solve._toric_associator_determinants(
            keys, labels, unit, Nc)
    append!(
        condition_specs,
        [(:determinant, p)
         for p in determinant_data.polynomials])
    determinant_count =
        length(determinant_data.polynomials)
    total_nvars =
        original_nvars + length(condition_specs)
    checks["binding_original_nvars"] =
        Int(get(ctx, "original_nvars", -1)) ==
        original_nvars
    checks["binding_m1_conditions"] =
        Int(get(ctx, "m1_condition_count", -1)) ==
        m1_count
    checks["binding_determinants"] =
        Int(get(ctx, "determinant_count", -1)) ==
        determinant_count
    checks["binding_nvars"] =
        Int(doc["nvars"]) == total_nvars
    all(values(checks)) || return out(false)

    T = Rational{BigInt}
    variables = [
        spvar(total_nvars, i, one(T))
        for i in 1:total_nvars]
    _, generators = Solve._pentagon_gens(
        labels, unit, Nc, keys, fixed, variables,
        spzero(T, total_nvars),
        spconst(total_nvars, one(T)))
    append!(generators, [variables[i] for i in zeros])
    conditions = SPoly{T}[]
    for spec in condition_specs
        if spec[1] == :coordinate
            push!(conditions, variables[spec[2]])
        else
            push!(
                conditions,
                _presolve_to_replay_poly(
                    spec[2], total_nvars))
        end
    end
    one_sp = spconst(total_nvars, one(T))
    for (j, condition) in enumerate(conditions)
        push!(
            generators,
            variables[original_nvars + j] *
                condition - one_sp)
    end
    replay = _replay(doc, generators, nothing; progress = progress)
    merge!(replay["checks"], checks)
    replay
end

"""Replay a pentagon-system witness (R4 vdim / gauge-fixed emptiness / strata emptiness) against
N ALONE: rebuilds the generators from (labels, unit, Nc) via the shared builder, appends the
pivot variable for strata witnesses, rebuilds the bubble product independently, and runs the
check chain.  Returns the verdict Dict; "replayed" => true flips the claim's trust annotation
from "engine: Singular" to "replayed: SparsePolys"."""
function replay_pentagon(
        path::String, labels, unit, Nc;
        progress = nothing)
    doc = JSON.parsefile(path)
    ctx = doc["context"]
    if get(ctx, "system", "") == "strata" && haskey(ctx, "localization_model")
        return _replay_localized_pentagon(doc, labels, unit, Nc; progress = progress)
    end
    get(ctx, "system", "") ==
        "pentagon_full_ideal_chart" &&
        return _replay_full_ideal_chart(
            doc, labels, unit, Nc; progress = progress)
    get(ctx, "system", "") == "pentagon_toric_full_determinant" &&
        return _replay_toric_branch_pentagon(
            doc, labels, unit, Nc; progress = progress)
    get(ctx, "system", "") in (
            "pentagon_localized",
            "pentagon_localized_vdim",
            "pentagon_localized_rabinowitsch") &&
        return _replay_localized_pentagon(doc, labels, unit, Nc; progress = progress)
    if get(ctx, "system", "") in ("strata", "strata_product") &&
       get(doc, "gens_hash_encoding", "dense_exponents@v1") == "sparse_stream@v1"
        return _replay_strata_laurent_docs([doc], labels, unit, Nc; progress = progress)[1]
    end
    K, _ = _field_of(doc)
    K === nothing || return Dict{String,Any}("replayed" => false, "checks" =>
        Dict{String,Any}("binding_field" => "pentagon witness must be over QQ"))
    gauge_fixed = Bool(ctx["gauge_fixed"])
    gauge_mode = String(get(ctx, "gauge_mode",
                            gauge_fixed ? "full_basis" : "none"))
    gauge_complement = try
        Int.(get(ctx, "gauge_complement_indices", Int[]))
    catch
        Int[]
    end
    keys, nv, vars, U, gens = _pentagon_sparse(
        labels, unit, Nc, gauge_fixed; gauge_mode = gauge_mode,
        gauge_complement = gauge_complement)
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
    _replay(doc, gens, nothing; expected_bub = expected_bub, progress = progress)
end

function _parse_hexagon_relation(raw, nrows::Int)
    raw isa Vector ||
        error("hexagon contradiction relation is not a list")
    relation = zeros(BigInt, nrows)
    previous = 0
    for item in raw
        item isa Vector && length(item) == 2 ||
            error("invalid sparse hexagon contradiction relation")
        index_raw, exponent_raw = item
        index_raw isa Integer &&
            !(index_raw isa Bool) ||
            error("invalid hexagon relation row index")
        index = Int(index_raw)
        1 <= index <= nrows && index > previous ||
            error("noncanonical hexagon relation row index")
        exponent_raw isa AbstractString ||
            error("hexagon relation exponent is not an exact integer string")
        exponent = parse(BigInt, exponent_raw)
        exponent != 0 ||
            error("zero exponent in sparse hexagon relation")
        relation[index] = exponent
        previous = index
    end
    any(!iszero, relation) ||
        error("empty hexagon contradiction relation")
    relation
end

function _hexagon_relation_constant(constants, relation)
    value = one(first(constants))
    for i in eachindex(constants)
        iszero(relation[i]) ||
            (value *= constants[i]^relation[i])
    end
    value
end

"""Replay an exact Laurent-character/Smith hexagon count from `(N,F)` alone.

The contradiction route checks the stored integer relation directly; it does
not trust the emitter's choice of a kernel basis.  The consistent route
recomputes a complete integer-kernel basis over `ZZ`, verifies every constant
relation, and then recomputes the Smith invariants.  Singular is absent from
both proof paths.
"""
function _replay_hexagon_toric(doc, gens; progress = nothing)
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "replayed" => ok, "checks" => checks)
    checks["binding_schema"] =
        get(doc, "schema", "") ==
        "hexagon-toric-witness@v1"
    context = get(doc, "context", Dict())
    checks["binding_system"] =
        get(context, "system", "") == "hexagon" &&
        get(context, "ambient", "") ==
            "all_variables_units_via_paired_inverses" &&
        get(context, "method", "") ==
            "complete_laurent_character_lattice@v1"
    checks["binding_nvars"] =
        !isempty(gens) &&
        gens[1].nv == Int(get(doc, "nvars", -1))
    checks["binding_gens_hash_encoding"] =
        get(doc, "gens_hash_encoding", "") ==
        "sparse_stream@v1"
    checks["binding_gens_sha256"] =
        checks["binding_gens_hash_encoding"] &&
        gens_sha(
            gens; encoding = "sparse_stream@v1") ==
        get(doc, "gens_sha256", "")
    checks["binding_n_gens"] =
        length(gens) == Int(get(doc, "n_gens", -1))
    all(checks[key] for key in (
        "binding_schema", "binding_system",
        "binding_nvars", "binding_gens_hash_encoding",
        "binding_gens_sha256", "binding_n_gens")) ||
        return out(false)

    nv = gens[1].nv
    iseven(nv) || return out(false)
    m = nv ÷ 2
    sample = first(values(first(gens).terms))
    one_c = one(sample)
    variables = [spvar(nv, i, one_c) for i in 1:nv]
    one_sp = spconst(nv, one_c)
    inverse_rows = [
        variables[i] * variables[m + i] - one_sp
        for i in 1:m]
    checks["all_variables_units"] =
        all(row -> any(==(row), gens), inverse_rows)
    checks["all_variables_units"] || return out(false)

    stored = get(doc, "analysis", nothing)
    checks["binding_analysis_model"] =
        stored isa AbstractDict &&
        get(stored, "applicable", false) === true &&
        get(stored, "unit_model", "") ==
            "paired_inverse_equations@v1" &&
        get(stored, "unit_pairs", nothing) == m &&
        get(stored, "input_generators", nothing) ==
            length(gens)
    checks["binding_analysis_model"] || return out(false)
    reason = get(stored, "inconsistency_reason", nothing)

    point_count = nothing
    toric_route = nothing
    if reason == "unit_monomial"
        checks["all_generators_laurent_monomial_or_binomial"] =
            all(generator -> length(generator.terms) <= 2, gens)
        generator_index =
            get(stored, "contradiction_generator", nothing)
        checks["unit_monomial_contradiction"] =
            checks["all_generators_laurent_monomial_or_binomial"] &&
            generator_index isa Integer &&
            !(generator_index isa Bool) &&
            1 <= generator_index <= length(gens) &&
            length(gens[Int(generator_index)].terms) == 1
        checks["binding_character_lattice"] =
            get(stored, "character_rows", nothing) == 0 &&
            get(stored, "character_rank", "not-null") === nothing &&
            get(
                stored,
                "canonical_relation_basis_rows",
                "not-null") === nothing &&
            get(stored, "relation_consistency", "") ==
                "not_needed"
        checks["binding_analysis_claim"] =
            get(stored, "inconsistent", false) === true &&
            get(stored, "dimension", nothing) == -1 &&
            get(stored, "smith_invariants", nothing) == Any[] &&
            get(stored, "lattice_index", nothing) == "0" &&
            get(stored, "point_count", nothing) == "0"
        all(checks[key] for key in (
            "unit_monomial_contradiction",
            "binding_character_lattice",
            "binding_analysis_claim")) ||
            return out(false)
        point_count = BigInt(0)
        toric_route = "unit_monomial_contradiction"
    else
        checks["all_generators_laurent_binomial"] =
            all(generator -> length(generator.terms) == 2, gens)
        checks["all_generators_laurent_binomial"] ||
            return out(false)

        rows = Vector{Vector{Int}}()
        constants = typeof(one_c)[]
        generator_indices = Int[]
        row_position = Dict{Any,Int}()
        duplicate_constants_consistent = true
        for (generator_index, generator) in
                enumerate(gens)
            row, constant =
                _hexagon_character(generator)
            signature = Tuple(row)
            if haskey(row_position, signature)
                previous = row_position[signature]
                constants[previous] == constant ||
                    (duplicate_constants_consistent = false)
                continue
            end
            row_position[signature] = length(rows) + 1
            push!(rows, row)
            push!(constants, constant)
            push!(generator_indices, generator_index)
        end
        row_document = [
            Dict{String,Any}(
                "row" => [
                    Any[i, string(exponent)]
                    for (i, exponent) in enumerate(row)
                    if exponent != 0],
                "constant" => _ser_c(constants[k]),
                "generator" => generator_indices[k])
            for (k, row) in enumerate(rows)]
        rows_sha256 =
            SHA.bytes2hex(SHA.sha256(
                Solve.canonical_json(row_document)))
        matrix = _hexagon_character_matrix(rows, nv)
        _emit_progress(progress, "character_rank_start", (rows = length(rows), columns = nv))
        rank = Int(Nemo.rank(matrix))
        _emit_progress(progress, "character_rank_returned", (rank = rank,))
        relation_rank = length(rows) - rank
        checks["binding_character_lattice"] =
            get(stored, "character_rows", nothing) ==
                length(rows) &&
            get(stored, "character_rows_sha256", "") ==
                rows_sha256 &&
            get(stored, "character_rank", nothing) ==
                rank &&
            get(
                stored,
                "canonical_relation_basis_rows",
                nothing) == relation_rank
        checks["binding_character_lattice"] ||
            return out(false)

        if reason == "duplicate_character_constants"
            contradiction =
                get(stored, "contradiction_generators", nothing)
            valid_indices =
                contradiction isa Vector &&
                length(contradiction) == 2 &&
                all(
                    index ->
                        index isa Integer &&
                        !(index isa Bool) &&
                        1 <= index <= length(gens),
                    contradiction)
            if valid_indices
                first_index, second_index =
                    Int.(contradiction)
                first_row, first_constant =
                    _hexagon_character(gens[first_index])
                second_row, second_constant =
                    _hexagon_character(gens[second_index])
                checks["duplicate_character_contradiction"] =
                    first_index != second_index &&
                    first_row == second_row &&
                    first_constant != second_constant
                checks["binding_contradiction_constants"] =
                    get(
                        stored,
                        "contradiction_constants",
                        nothing) ==
                    Any[
                        _ser_c(first_constant),
                        _ser_c(second_constant)]
            else
                checks["duplicate_character_contradiction"] =
                    false
                checks["binding_contradiction_constants"] =
                    false
            end
            checks["binding_relation_consistency"] =
                get(stored, "relation_consistency", "") ==
                "violated"
            all(checks[key] for key in (
                "duplicate_character_contradiction",
                "binding_contradiction_constants",
                "binding_relation_consistency")) ||
                return out(false)
            point_count = BigInt(0)
            toric_route =
                "duplicate_character_contradiction"
        elseif reason == "character_relation"
            relation = try
                _parse_hexagon_relation(
                    get(
                        stored,
                        "contradiction_relation",
                        nothing),
                    length(rows))
            catch
                nothing
            end
            if relation === nothing
                checks["contradiction_character_relation"] =
                    false
                checks["contradiction_constant_nontrivial"] =
                    false
                checks["binding_contradiction_constant"] =
                    false
            else
                relation_matrix =
                    Nemo.zero_matrix(
                        Nemo.ZZ, 1, length(rows))
                for i in eachindex(relation)
                    relation_matrix[1, i] = relation[i]
                end
                checks["contradiction_character_relation"] =
                    relation_matrix * matrix ==
                    Nemo.zero_matrix(Nemo.ZZ, 1, nv)
                relation_constant =
                    _hexagon_relation_constant(
                        constants, relation)
                checks["contradiction_constant_nontrivial"] =
                    relation_constant != one_c
                checks["binding_contradiction_constant"] =
                    get(
                        stored,
                        "contradiction_constant",
                        nothing) ==
                    _ser_c(relation_constant)
            end
            checks["binding_relation_consistency"] =
                get(stored, "relation_consistency", "") ==
                "violated"
            all(checks[key] for key in (
                "contradiction_character_relation",
                "contradiction_constant_nontrivial",
                "binding_contradiction_constant",
                "binding_relation_consistency")) ||
                return out(false)
            point_count = BigInt(0)
            toric_route =
                "character_relation_contradiction"
        elseif reason === nothing &&
               get(stored, "inconsistent", true) === false
            _emit_progress(progress, "integer_relations_start", (rows = length(rows), columns = nv))
            relations =
                Nemo.kernel(matrix; side = :left)
            _emit_progress(progress, "integer_relations_returned", (rows = Nemo.nrows(relations),))
            checks["complete_integer_relation_basis"] =
                Nemo.nrows(relations) == relation_rank &&
                relations * matrix ==
                    Nemo.zero_matrix(
                        Nemo.ZZ, relation_rank, nv)
            all_relations_trivial =
                checks["complete_integer_relation_basis"]
            if all_relations_trivial
                _emit_progress(progress, "character_relations_start", (completed = 0, total = Nemo.nrows(relations)))
                for i in 1:Nemo.nrows(relations)
                    relation =
                        [
                            BigInt(relations[i, j])
                            for j in 1:length(constants)]
                    if _hexagon_relation_constant(
                            constants, relation) != one_c
                        all_relations_trivial = false
                        break
                    end
                    if i % 128 == 0 || i == Nemo.nrows(relations)
                        _emit_progress(progress, "character_relations_progress", (completed = i, total = Nemo.nrows(relations)))
                    end
                end
                _emit_progress(progress, all_relations_trivial ? "character_relations_returned" : "character_relations_failed", (total = Nemo.nrows(relations),))
            end
            checks["all_character_relations_trivial"] =
                all_relations_trivial
            checks["duplicate_character_constants_consistent"] =
                duplicate_constants_consistent
            dimension = nv - rank
            checks["binding_relation_consistency"] =
                get(stored, "relation_consistency", "") ==
                "all_trivial"
            checks["binding_dimension"] =
                get(stored, "dimension", nothing) ==
                dimension
            dimension == 0 || return out(false)
            _emit_progress(progress, "smith_start", (rows = length(rows), columns = nv))
            smith = Nemo.snf(matrix)
            _emit_progress(progress, "smith_returned", (rank = rank,))
            invariants = [
                abs(BigInt(smith[i, i]))
                for i in 1:rank]
            all(>(0), invariants) ||
                return out(false)
            point_count =
                prod(
                    invariants;
                    init = BigInt(1))
            checks["smith_invariants_exact"] =
                get(
                    stored,
                    "smith_invariants",
                    nothing) == string.(invariants)
            checks["lattice_point_count_exact"] =
                get(stored, "lattice_index", nothing) ==
                    string(point_count) &&
                get(stored, "point_count", nothing) ==
                    string(point_count)
            all(checks[key] for key in (
                "complete_integer_relation_basis",
                "all_character_relations_trivial",
                "duplicate_character_constants_consistent",
                "binding_relation_consistency",
                "binding_dimension",
                "smith_invariants_exact",
                "lattice_point_count_exact")) ||
                return out(false)
            toric_route = "smith_lattice_index"
        else
            checks["binding_inconsistency_reason"] =
                false
            return out(false)
        end

        if point_count == 0
            checks["binding_analysis_claim"] =
                get(stored, "inconsistent", false) === true &&
                get(stored, "dimension", nothing) == -1 &&
                get(stored, "smith_invariants", nothing) == Any[] &&
                get(stored, "lattice_index", nothing) == "0" &&
                get(stored, "point_count", nothing) == "0"
            checks["binding_analysis_claim"] ||
                return out(false)
        end
    end

    checks["toric_route"] = toric_route
    checks["exact_laurent_character_claim"] =
        toric_route !== nothing &&
        point_count !== nothing
    claim = get(doc, "claim", Dict())
    checks["binding_claim_kind"] =
        get(claim, "kind", "") == "vdim"
    checks["binding_point_count_method"] =
        get(claim, "point_count_method", "") ==
        "laurent_character_smith_char0"
    checks["toric_point_count"] = point_count
    checks["claim_vdim"] =
        get(claim, "vdim", nothing) isa Integer &&
        !(get(claim, "vdim", nothing) isa Bool) &&
        BigInt(claim["vdim"]) == point_count
    checks["claim_distinct_points"] =
        get(
            claim, "distinct_points",
            nothing) isa Integer &&
        !(get(
            claim, "distinct_points",
            nothing) isa Bool) &&
        BigInt(claim["distinct_points"]) ==
            point_count
    out(all(checks[key] for key in (
        "exact_laurent_character_claim",
        "binding_claim_kind",
        "binding_point_count_method",
        "claim_vdim",
        "claim_distinct_points")))
end

"Replay a hexagon-system witness (Groebner or Laurent-character) against (N, F) alone."
function replay_hexagon(path::String, labels, unit, Nd, Ftab; progress = nothing)
    doc = JSON.parsefile(path)
    declared_field = get(doc, "coeff_field", nothing)
    declared_field === nothing &&
        return Dict{String,Any}(
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "binding_coefficient_field" => false,
                "coefficient_field_error" =>
                    "missing coefficient-field descriptor"))
    _emit_progress(progress, "hexagon_system_start", (simple_objects = length(labels),))
    sys = try
        _hexagon_sparse(
            labels, unit, Nd, Ftab;
            field_descriptor = declared_field)
    catch err
        return Dict{String,Any}(
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "binding_coefficient_field" => false,
                "coefficient_field_error" =>
                    string(nameof(typeof(err)))))
    end
    sys === nothing && return Dict{String,Any}("replayed" => false, "checks" =>
        Dict{String,Any}("binding_system" =>
            "no nontrivial sparse hexagon system"))
    gens, nv, K, field_descriptor = sys
    _emit_progress(progress, "hexagon_system_returned", (generators = length(gens), variables = nv))
    checks0 = Dict{String,Any}("binding_nvars" => (nv == Int(doc["nvars"])),
                               "binding_coefficient_field" =>
                                   declared_field == field_descriptor)
    (checks0["binding_nvars"] &&
     checks0["binding_coefficient_field"]) ||
        return Dict{String,Any}("replayed" => false, "checks" => checks0)
    _emit_progress(progress, "hexagon_witness_start", (schema = get(doc, "schema", ""),))
    replay =
        get(doc, "schema", "") ==
        "hexagon-toric-witness@v1" ?
        _replay_hexagon_toric(doc, gens; progress = progress) :
        _replay(doc, gens, K; progress = progress)
    replay_checks = get!(
        replay, "checks", Dict{String,Any}())
    for (key, value) in checks0
        replay_checks[key] = value
    end
    _emit_progress(progress, "hexagon_witness_returned", (replayed = replay["replayed"],))
    replay
end

end # module
