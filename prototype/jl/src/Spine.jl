# Spine: the catalogue-identity CORE (ADR 0016 D5/D7) as a reusable module -- minting
# (spine_mint.jl driver) and D4 relation edges + residual-gauge computation (spine_edges.jl
# driver) share one implementation of the canonical-key machinery.  Full semantics documented
# on the functions and in the spine_mint.jl driver header.
module Spine

include(joinpath(@__DIR__, "Solve.jl"))
include(joinpath(@__DIR__, "GaugeClasses.jl"))
using .Solve, .GaugeClasses
import Nemo, JSON, SHA
const QQBAR = Nemo.QQBarField()

function _emit(row)
    out = get(ENV, "RESULTS_JSONL", "")
    isempty(out) && return
    open(out, "a") do fh
        JSON.print(fh, row); write(fh, "\n")
    end
end

_obj(e) = get(e, "schema", "") == "kb-entry@v2" ? e["payload"]["object"] : e["object"]

"rebuild a QQBar table from a serialized algnum dict with '|'-joined keys of arity `n`."
function _table(d, ::Val{n}) where {n}
    T = Dict{NTuple{n,String},Nemo.QQBarFieldElem}()
    for (k, x) in d
        T[NTuple{n,String}(String.(split(k, "|")))] = Solve.Verify.rebuild(x)
    end
    T
end

"exactly enumerate Aut(N): unit-fixing label bijections preserving the fusion tensor."
function ring_automorphisms(labels, unit, Nd)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    auts = Vector{Dict{String,String}}()
    sig = Dict(a => (a == unit, sort([Nv(a, b, c) for b in labels for c in labels]),
                     sort([Nv(b, a, c) for b in labels for c in labels])) for a in labels)
    function rec(perm::Dict{String,String}, rest::Vector{String})
        if isempty(rest)
            for a in labels, b in labels, c in labels     # full exact check on completion
                Nv(a, b, c) == Nv(perm[a], perm[b], perm[c]) || return
            end
            push!(auts, copy(perm))
            return
        end
        a = rest[1]
        for t in labels
            t in values(perm) && continue
            sig[a] == sig[t] || continue                   # sound prune: signature must match
            perm[a] = t
            ok = true                                      # partial consistency over assigned labels
            for x in keys(perm), y in keys(perm), z in keys(perm)
                if Nv(x, y, z) != Nv(perm[x], perm[y], perm[z]); ok = false; break; end
            end
            ok && rec(perm, rest[2:end])
            delete!(perm, a)
        end
    end
    rec(Dict(unit => unit), [a for a in labels if a != unit])
    auts
end

"""(zero-pattern, kernel-invariant vector) of an ordered value vector under exponent matrix M.
`kcache` memoizes the left kernel BY SUPPORT PATTERN -- the kernel depends only on the pattern,
and a big ring's slices share few patterns (the FR_8 sweep recomputed it thousands of times)."""
function _signature(vals::Vector{Nemo.QQBarFieldElem}, M, kcache)
    support = Int[i for (i, v) in enumerate(vals) if !iszero(v)]
    K = get!(kcache, support) do
        Nemo.kernel(M[support, :])
    end
    invs = [begin
                acc = QQBAR(1)
                for (s, ki) in enumerate(support)
                    e = Int(K[j, s]); e == 0 && continue
                    acc *= vals[ki]^e
                end
                acc
            end for j in 1:Nemo.nrows(K)]
    (Tuple(i in support for i in 1:length(vals)), invs)
end

_ser_q(v) = Solve._serialize_qqbar(v)
_ser_tab(vals) = Solve._cjson([_ser_q(v) for v in vals])
_inv_sorted(sig) = sort([_ser_q(v) for v in sig[2]]; by = Solve._cjson)
_sid(parts) = "SP-" * SHA.bytes2hex(SHA.sha256(Solve._cjson(parts)))[1:16]

"""The orbit's CANONICAL signature form, member-subset independent: an Aut(N)⋉Gauge orbit is
Aut(N)·(one gauge class), so the Aut sweep of ANY single member visits every gauge class in the
orbit; the canonical form = minimal serialized (zero-pattern, ORDERED invariant vector) over that
sweep.  Ordered -- NOT the sorted multiset, which collides distinct classes (found on
FR_3_1_0_1: two orbits, one hash).  Feeds the spine id (D5)."""
function _canon_sig(own_sig, relabeled)
    cands = [Solve._cjson([Int[b ? 1 : 0 for b in s[1]], [_ser_q(v) for v in s[2]]])
             for s in vcat([own_sig], [sg for (_, sg) in relabeled])]
    minimum(cands)
end

"""union-find merge: i ~ j when some Aut-relabel of i's values has j's signature.  Signatures
are SERIALIZED ONCE and merged by dict lookup -- never pairwise QQBar equality (the O(n²) exact
comparison sweep was the FR_8_1_0_1 wall: ~4096 children ground a single core for hours)."""
function _orbits(n, sigs, relabeled_sigs)
    ser(s) = Solve._cjson([Int[b ? 1 : 0 for b in s[1]], [_ser_q(v) for v in s[2]]])
    par = collect(1:n)
    find(i) = (while par[i] != i; i = par[i]; end; i)
    idx = Dict{String,Vector{Int}}()
    for j in 1:n
        push!(get!(idx, ser(sigs[j]), Int[]), j)
    end
    for i in 1:n, (_, sg) in relabeled_sigs[i]
        for j in get(idx, ser(sg), Int[])
            i == j && continue
            par[find(i)] = find(j)
        end
    end
    byroot = Dict{Int,Vector{Int}}()
    for i in 1:n; push!(get!(byroot, find(i), Int[]), i); end
    sort(collect(values(byroot)); by = minimum)
end

function mint_ring(ring, recs)
    nocat = [e for (kind, _, e) in recs if kind == :nocat]
    n_minted = 0
    if !isempty(nocat)
        grade = get(get(nocat[1], "grades", Dict{String,Any}()),
                    "no_categorification", Dict{String,Any}())
        m1 = get(grade, "m1", Any[])
        strata = get(grade, "strata", Any[])
        sw = get(grade, "strata_witnesses", Any[])
        pivots = get(grade, "pivots", -1)
        nm1 = get(grade, "m1_pivots", -1)
        nstrata = get(grade, "strata_pivots", -1)
        refs = vcat([get(grade, "slice_witness", nothing)], sw)
        window = get(nocat[1], "window", Dict{String,Any}())
        reach = get(window, "reach", Dict{String,Any}())
        function refok(r)
            r isa Dict || return false
            f = String(get(r, "file", ""))
            safe = !isempty(f) && !startswith(f, "/") &&
                   !(".." in split(f, "/")) && !occursin('\0', f)
            safe && get(r, "kind", "") == "empty" &&
                get(r, "replayed", false) === true &&
                occursin(r"^[0-9a-f]{64}$", String(get(r, "sha256", "")))
        end
        refpaths = [String(get(r, "file", "")) for r in refs if r isa Dict]
        admitted = get(window, "ruleset", "") == "autotqft-rules@0.2" &&
                   get(reach, "completeness", "") == "witnessed" &&
                   get(grade, "scope", "") == "all_categorifications" &&
                   get(grade, "replayed", false) === true &&
                   get(grade, "route", "") in ("ungauged_localized",
                                                "gauge_slice_plus_strata") &&
                   pivots == nm1 + nstrata &&
                   nm1 == length(m1) && nstrata == length(strata) &&
                   length(unique(m1)) == length(m1) &&
                   length(unique(strata)) == length(strata) &&
                   isempty(intersect(Set(m1), Set(strata))) &&
                   length(sw) == nstrata && all(refok, refs) &&
                   length(refpaths) == length(refs) &&
                   length(unique(refpaths)) == length(refpaths)
        admitted || error("NOCAT:$ring is not proof-admitted: spine mint requires a globally " *
                          "scoped replayed no-completion certificate")
        sid = _sid([_obj(nocat[1])["N"], "NOCAT"])
        _emit(Dict("kind" => "spine", "level" => "NOCAT", "spine_id" => sid, "ring" => ring,
                   "representative" => nocat[1]["id"], "members" => [nocat[1]["id"]],
                   "orbit_size" => 1))
        n_minted += 1
    end
    # ---- collect certified slices, lane-blind: deduped F tables + (F,R) records ----
    parents = [(tag, e) for (kind, tag, e) in recs if kind == :parent]
    cats    = [(tag, e) for (kind, tag, e) in recs if kind == :cat]
    childs  = [(tag, e) for (kind, tag, e) in recs if kind == :child]
    isempty(parents) && isempty(cats) && return n_minted
    e0 = !isempty(parents) ? parents[1][2] : cats[1][2]
    obj0 = _obj(e0)
    labels = String.(obj0["labels"]); unit = String(obj0["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in obj0["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    keys6 = Solve.pentagon_keys(labels, unit, Nc)
    Ftabs = Vector{Dict{NTuple{6,String},Nemo.QQBarFieldElem}}()   # deduped F slices
    fmembers = Vector{Vector{String}}()                            # entry ids per F slice
    fidx_of = Dict{String,Int}()                                   # serialized F -> slice index
    fval(F) = Nemo.QQBarFieldElem[get(F, k, QQBAR(0)) for k in keys6]
    slice_of_parent = Dict{Int,Int}()                              # SOLVED slice k -> F index
    function fslice!(F, eid)
        key = _ser_tab(fval(F))
        i = get!(fidx_of, key) do
            push!(Ftabs, F); push!(fmembers, String[]); length(Ftabs)
        end
        push!(fmembers[i], eid)
        i
    end
    crecs = Vector{Tuple{Int,Dict{NTuple{3,String},Nemo.QQBarFieldElem},String}}()  # (fidx, R, id)
    for (k, e) in parents
        slice_of_parent[k] = fslice!(_table(_obj(e)["F"], Val(6)), e["id"])
    end
    for (_, e) in cats
        o = _obj(e)
        fi = fslice!(_table(o["F"], Val(6)), e["id"])
        R = _table(get(o, "R", Dict{String,Any}()), Val(3))
        isempty(R) || push!(crecs, (fi, R, e["id"]))
    end
    for ((fk, _), e) in childs
        haskey(slice_of_parent, fk) || continue
        push!(crecs, (slice_of_parent[fk], _table(get(_obj(e), "R", Dict{String,Any}()), Val(3)), e["id"]))
    end
    # ---- F-level orbits ----
    MF = GaugeClasses.gauge_matrix(keys6, labels, unit, Nc)
    auts = ring_automorphisms(labels, unit, Nd)
    kcF = Dict{Vector{Int},Any}()
    sigs = [_signature(fval(F), MF, kcF) for F in Ftabs]
    rel = [[(σ, _signature(fval(GaugeClasses.relabel_table(F, keys6, σ)), MF, kcF)) for σ in auts]
           for F in Ftabs]
    orbits = _orbits(length(Ftabs), sigs, rel)
    # ---- joint (F,R) machinery ----
    non = [x for x in labels if x != unit]
    rkeys = NTuple{3,String}[(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
    commutative = all(get(Nd, (a, b, c), 0) == get(Nd, (b, a, c), 0)
                      for a in labels, b in labels, c in labels)
    MJ = nothing
    if commutative && !isempty(rkeys)
        verts = [(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
        vidx = Dict(v => i for (i, v) in enumerate(verts))
        MR = Nemo.zero_matrix(Nemo.ZZ, length(rkeys), max(length(verts), 1))
        for (r, (a, b, c)) in enumerate(rkeys)             # R'^{ab}_c = (λ^{ba}_c/λ^{ab}_c) R^{ab}_c
            haskey(vidx, (b, a, c)) && (MR[r, vidx[(b, a, c)]] += 1)
            haskey(vidx, (a, b, c)) && (MR[r, vidx[(a, b, c)]] -= 1)
        end
        MJ = vcat(MF, MR)
    end
    rval(R) = Nemo.QQBarFieldElem[get(R, k, QQBAR(0)) for k in rkeys]
    for orbit in orbits
        dkey(i) = (Solve._cjson(_inv_sorted(sigs[i])), _ser_tab(fval(Ftabs[i])))
        repi = argmin(Dict(i => dkey(i) for i in orbit))
        canon = _canon_sig(sigs[orbit[1]], rel[orbit[1]])
        inv = _inv_sorted(sigs[repi])
        sid = _sid([obj0["N"], canon])
        mem = sort(unique(vcat((fmembers[i] for i in orbit)...)))
        _emit(Dict("kind" => "spine", "level" => "F", "spine_id" => sid, "ring" => ring,
                   "representative" => fmembers[repi][1], "members" => mem,
                   "orbit_size" => length(orbit), "aut_order" => length(auts),
                   "invariant_vector" => inv))
        n_minted += 1
        MJ === nothing && continue
        kids = [(fi, R, id) for (fi, R, id) in crecs if fi in orbit]
        isempty(kids) && continue
        kcJ = Dict{Vector{Int},Any}()
        jval(fi, R) = vcat(fval(Ftabs[fi]), rval(R))
        jsigs = [_signature(jval(fi, R), MJ, kcJ) for (fi, R, _) in kids]
        jrel = [[(σ, begin
                      Fp = GaugeClasses.relabel_table(Ftabs[fi], keys6, σ)
                      Rp = Dict(k => get(R, (σ[k[1]], σ[k[2]], σ[k[3]]), QQBAR(0)) for k in rkeys)
                      _signature(vcat(Nemo.QQBarFieldElem[get(Fp, k, QQBAR(0)) for k in keys6],
                                      Nemo.QQBarFieldElem[Rp[k] for k in rkeys]), MJ, kcJ)
                  end) for σ in auts] for (fi, R, _) in kids]
        for jo in _orbits(length(kids), jsigs, jrel)
            jd(i) = (Solve._cjson(_inv_sorted(jsigs[i])), _ser_tab(jval(kids[i][1], kids[i][2])))
            jrep = argmin(Dict(i => jd(i) for i in jo))
            jcanon = _canon_sig(jsigs[jo[1]], jrel[jo[1]])
            jinv = _inv_sorted(jsigs[jrep])
            _emit(Dict("kind" => "spine", "level" => "R", "spine_id" => _sid([obj0["N"], canon, jcanon]),
                       "ring" => ring, "parent_spine" => sid, "representative" => kids[jrep][3],
                       "members" => sort([kids[i][3] for i in jo]),
                       "orbit_size" => length(jo), "invariant_vector" => jinv))
            n_minted += 1
        end
    end
    n_minted
end

function main(rings)
    kb = get(ENV, "KB_DIR", normpath(joinpath(@__DIR__, "..", "..", "..", "kb")))
    objdir = joinpath(kb, "objects")
    byring = Dict{String,Vector{Tuple}}()
    for fn in sort(readdir(objdir))
        endswith(fn, ".json") || continue
        path = joinpath(objdir, fn)
        if (m = match(r"^NOCAT__(.+)\.json$", fn)) !== nothing
            push!(get!(byring, m[1], Tuple[]), (:nocat, 0, JSON.parsefile(path)))
        elseif (m = match(r"^SOLVED__(.+)__(\d+)__R(\d+)\.json$", fn)) !== nothing
            push!(get!(byring, m[1], Tuple[]), (:child, (parse(Int, m[2]), parse(Int, m[3])), JSON.parsefile(path)))
        elseif (m = match(r"^SOLVED__(.+)__(\d+)\.json$", fn)) !== nothing
            push!(get!(byring, m[1], Tuple[]), (:parent, parse(Int, m[2]), JSON.parsefile(path)))
        elseif (m = match(r"^(FR_[0-9_]+)__cat_(.+)\.json$", fn)) !== nothing
            push!(get!(byring, m[1], Tuple[]), (:cat, String(m[2]), JSON.parsefile(path)))
        end
    end
    todo = isempty(rings) ? sort(collect(keys(byring))) : rings
    total = 0
    for ring in todo
        haskey(byring, ring) || (println("SKIP $ring: no entries"); continue)
        ok = true
        t = @elapsed n = try
            mint_ring(ring, byring[ring])
        catch err
            ok = false
            _emit(Dict("kind" => "spine_error", "ring" => ring, "error" => sprint(showerror, err)))
            println(rpad(ring, 16), " ERROR: ", sprint(showerror, err)[1:min(end, 160)])
            0
        end
        # per-ring completion marker: the resume key for the budgeted campaign driver
        ok && _emit(Dict("kind" => "spine_ring_done", "ring" => ring, "n" => n,
                         "seconds" => round(t, digits = 1)))
        total += n
        println(rpad(ring, 16), " spines=", n, "  $(round(t, digits=1))s")
        flush(stdout)
    end
    println("SPINE MINT DONE: $total records")
end

end # module
