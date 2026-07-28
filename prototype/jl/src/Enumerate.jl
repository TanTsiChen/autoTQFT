"""The L0 ring ENUMERATOR (task #46; design: docs/design/ring-enumerator.md).

Enumerates ALL multiplicity-free based rings of rank n -- basis {1 = x_1, ..., x_n}, an
involution `*` fixing the unit, structure constants N in {0,1} -- one canonical representative
per ring-isomorphism class, with Aut(N) and a deterministic complete-run record.  A released
exhaustion claim additionally requires durable subtree artifacts and independent cover replay;
the current implementation does not yet provide those mechanisms.

Method (isomorph-free by construction):
  1. DUALITY FIRST: the self-dual count s is an isomorphism invariant, so duality types are
     enumerated as canonical layouts (self-dual non-units first, then dual pairs adjacent);
     within a type the symmetry group is Stab(*) = S_s x (S_p wr Z2).
  2. FROBENIUS ORBITS AS CELLS: the based-ring symmetries N(a,b,c) = N(a*,c,b) = N(c,b*,a)
     generate an S3 action on non-unit triples; one 0/1 decision per orbit (propagation encodes
     Frobenius + anti-multiplicativity EXACTLY).
  3. SOUND PRUNING: a branch dies only when a FULLY-DETERMINED associativity instance fails --
     unrepairable by later cells, so no completable table is ever pruned (the exhaustion
     certificate's soundness rests on exactly this property).
  4. LEAF: full associativity re-check + CANONICITY (lex-min of the Stab(*) orbit; distinct
     accepted tables are distinct iso classes -- the orbit minimum is unique -- so subtrees
     never need cross-deduplication). Aut(N) = the stabilizer, for free.
  5. Every kept ring is rung-0 certified by the trusted checker in the driver.

PARALLELISM (the general rules of docs/design/ring-pipeline.md, instantiated for TREE work):
the first PREFIX_DEPTH orbit cells are enumerated serially into the list of consistent prefix
assignments -- a STATIC partition into independent subtrees (rule 1: subtree independence;
rule 7: the partition is a fixed function of n alone, never of the thread count, so results and
certificates are jobs-invariant).  Subtrees run on Julia THREADS: this engine is pure-functional
integer Julia with no global state -- by rule 3 (isolation grain = ENGINE EVIDENCE, never
assumption) the thread grain is legal here, unlike the Singular-backed lanes.  Each subtree
carries its own counters and prefix manifest, and output is sorted canonically (order independent
of scheduling).

CURRENT ASSURANCE BOUNDARY: ``enumerate_rings`` itself launches every subtree and returns only
after all finish. Its counters remain only a deterministic in-memory complete-run record. The
separate ``L0Exhaustion`` layer supplies immutable per-subtree artifacts, resumability, exact
prefix-cover reconstruction, and fresh same-enumerator replay for explicitly released finite
windows. That replay proves persistence and deterministic reproduction, not an independent
second derivation of search-tree completeness; accepted rings are separately checked by the
general based-ring verifier.
"""
module Enumerate

export enumerate_rings, canonical_key, duality_layouts,
       layout_partition, enumerate_subtree, PREFIX_DEPTH

const PREFIX_DEPTH = 8                                     # fixed partition rule (jobs-invariant)

# ---- duality layouts + stabilizers ----

function duality_layouts(n::Int)
    outs = Vector{Vector{Int}}()
    for p in 0:div(n - 1, 2)
        s = (n - 1) - 2p
        d = collect(1:n)
        base = 1 + s
        for k in 1:p
            i = base + 2k - 1; j = base + 2k
            d[i], d[j] = j, i
        end
        push!(outs, d)
    end
    outs
end

function _all_perms(v::Vector{T}) where {T}
    isempty(v) && return [T[]]
    outs = Vector{Vector{T}}()
    for (i, x) in enumerate(v)
        rest = vcat(v[1:i-1], v[i+1:end])
        for p in _all_perms(rest)
            push!(outs, vcat([x], p))
        end
    end
    outs
end

function duality_stabilizer(n::Int, dual::Vector{Int})
    selfd = [a for a in 2:n if dual[a] == a]
    pairs = [(a, dual[a]) for a in 2:n if dual[a] > a]
    perms = Vector{Vector{Int}}()
    for sp in _all_perms(selfd), pp in _all_perms(collect(1:length(pairs)))
        for mask in 0:(2^length(pairs) - 1)
            σ = collect(1:n)
            for (i, a) in enumerate(selfd)
                σ[a] = sp[i]
            end
            for (i, (a, b)) in enumerate(pairs)
                (ta, tb) = pairs[pp[i]]
                if (mask >> (i - 1)) & 1 == 1
                    ta, tb = tb, ta
                end
                σ[a] = ta; σ[b] = tb
            end
            push!(perms, σ)
        end
    end
    perms
end

function frobenius_orbit(t::NTuple{3,Int}, dual::Vector{Int})
    seen = Set{NTuple{3,Int}}()
    stack = [t]
    while !isempty(stack)
        x = pop!(stack)
        x in seen && continue
        push!(seen, x)
        (a, b, c) = x
        push!(stack, (dual[a], c, b))
        push!(stack, (c, dual[b], a))
    end
    sort!(collect(seen))
end

# ---- per-subtree search state (thread-local by construction: one state per task) ----

mutable struct SState
    n::Int
    dual::Vector{Int}
    orbits::Vector{Vector{NTuple{3,Int}}}
    stab::Vector{Vector{Int}}
    Nv::Array{Int8,3}
    nodes::Int
    prunes::Int
    leaves::Int
    accepts::Int
    rings::Vector{Tuple{Vector{Int},Dict{NTuple{3,Int},Int},Int}}
end

function fresh_state(n, dual, orbits, stab)
    Nv = fill(Int8(-1), n, n, n)
    for b in 1:n, c in 1:n
        Nv[1, b, c] = (b == c) ? 1 : 0
        Nv[b, 1, c] = (b == c) ? 1 : 0
    end
    for a in 2:n, b in 2:n
        Nv[a, b, 1] = (b == dual[a]) ? 1 : 0
    end
    SState(n, dual, orbits, stab, Nv, 0, 0, 0, 0,
           Vector{Tuple{Vector{Int},Dict{NTuple{3,Int},Int},Int}}())
end

function assoc_ok_partial(st::SState)
    n = st.n; Nv = st.Nv
    for a in 2:n, b in 2:n, c in 2:n, d in 1:n
        lhs = 0; det = true
        for e in 1:n
            x = Nv[a, b, e]
            x < 0 && (det = false; break)
            if x > 0
                y = Nv[e, c, d]
                y < 0 && (det = false; break)
                lhs += Int(y)
            end
        end
        det || continue
        rhs = 0
        for e in 1:n
            x = Nv[b, c, e]
            x < 0 && (det = false; break)
            if x > 0
                y = Nv[a, e, d]
                y < 0 && (det = false; break)
                rhs += Int(y)
            end
        end
        det || continue
        lhs == rhs || return false
    end
    true
end

function assoc_ok_full(st::SState)
    n = st.n; Nv = st.Nv
    for a in 1:n, b in 1:n, c in 1:n, d in 1:n
        lhs = sum(Int(Nv[a, b, e]) * Int(Nv[e, c, d]) for e in 1:n)
        rhs = sum(Int(Nv[b, c, e]) * Int(Nv[a, e, d]) for e in 1:n)
        lhs == rhs || return false
    end
    true
end

cellvec(st::SState) = Int8[st.Nv[a, b, c] for a in 2:st.n for b in 2:st.n for c in 2:st.n]

function relabeled_vec(st::SState, σ)
    n = st.n
    inv = zeros(Int, n)
    for a in 1:n
        inv[σ[a]] = a
    end
    Int8[st.Nv[inv[a], inv[b], inv[c]] for a in 2:n for b in 2:n for c in 2:n]
end

function recurse!(st::SState, i::Int)
    st.nodes = Base.Checked.checked_add(st.nodes, 1)
    if i > length(st.orbits)
        st.leaves = Base.Checked.checked_add(st.leaves, 1)
        assoc_ok_full(st) || return
        v = cellvec(st)
        aut = 0
        for σ in st.stab
            w = relabeled_vec(st, σ)
            w < v && return                                # not the canonical representative
            w == v && (aut += 1)
        end
        st.accepts = Base.Checked.checked_add(st.accepts, 1)
        Nd = Dict{NTuple{3,Int},Int}()
        n = st.n
        for a in 1:n, b in 1:n, c in 1:n
            st.Nv[a, b, c] == 1 && (Nd[(a, b, c)] = 1)
        end
        push!(st.rings, (copy(st.dual), Nd, aut))
        return
    end
    for v in (Int8(0), Int8(1))
        for t in st.orbits[i]; st.Nv[t...] = v; end
        if assoc_ok_partial(st)
            recurse!(st, i + 1)
        else
            st.prunes = Base.Checked.checked_add(st.prunes, 1)
        end
    end
    for t in st.orbits[i]; st.Nv[t...] = Int8(-1); end
end

"Serially enumerate the consistent assignments of the first k orbit cells (the subtree prefixes)."
function consistent_prefixes(n, dual, orbits, stab, k)
    0 <= k <= length(orbits) ||
        error("prefix depth exceeds the orbit-cell partition")
    prefixes = Vector{Vector{Int8}}()
    st = fresh_state(n, dual, orbits, stab)
    function walk(i, acc)
        if i > k
            push!(prefixes, copy(acc))
            return
        end
        for v in (Int8(0), Int8(1))
            for t in st.orbits[i]; st.Nv[t...] = v; end
            push!(acc, v)
            assoc_ok_partial(st) && walk(i + 1, acc)
            pop!(acc)
        end
        for t in st.orbits[i]; st.Nv[t...] = Int8(-1); end
    end
    walk(1, Int8[])
    prefixes
end

# ---- the enumerator ----

"""Build the deterministic prefix partition for one canonical duality layout.

``prefix_depth`` is a scheduling coordinate only.  Every consistent prefix is
retained, so changing it repartitions the same complete finite search tree.
"""
function layout_partition(
        n::Int, dual::Vector{Int};
        prefix_depth::Int = PREFIX_DEPTH)
    n >= 1 || error("categorical rank must be positive")
    prefix_depth >= 0 || error("prefix depth must be nonnegative")
    dual in duality_layouts(n) ||
        error("duality layout is not the canonical layout for this rank")
    seen = Set{NTuple{3,Int}}()
    orbits = Vector{Vector{NTuple{3,Int}}}()
    for a in 2:n, b in 2:n, c in 2:n
        (a, b, c) in seen && continue
        orb = frobenius_orbit((a, b, c), dual)
        for x in orb
            push!(seen, x)
        end
        push!(orbits, orb)
    end
    sort!(orbits; by = first)
    stab = duality_stabilizer(n, dual)
    effective_depth = min(length(orbits), prefix_depth)
    prefixes = consistent_prefixes(
        n, dual, orbits, stab, effective_depth)
    (
        orbits = orbits,
        stabilizer = stab,
        prefix_depth = effective_depth,
        prefixes = prefixes,
    )
end

function _enumerate_subtree(
        n::Int,
        dual::Vector{Int},
        orbits,
        stabilizer,
        prefix::Vector{Int8})
    st = fresh_state(n, dual, orbits, stabilizer)
    for (index, value) in enumerate(prefix)
        for triple in orbits[index]
            st.Nv[triple...] = value
        end
    end
    recurse!(st, length(prefix) + 1)
    st
end

"""Exhaust exactly one deterministic subtree and return its complete state.

The supplied prefix must be one member of the complete consistent-prefix
partition.  This is the primitive used by durable campaign writers and their
independent replayer; it performs no persistence itself.
"""
function enumerate_subtree(
        n::Int,
        dual::Vector{Int},
        prefix::AbstractVector{<:Integer};
        prefix_depth::Int = length(prefix))
    partition = layout_partition(
        n, dual; prefix_depth = prefix_depth)
    values = Int8[]
    for value in prefix
        value in (0, 1) ||
            error("subtree prefix values must be binary")
        push!(values, Int8(value))
    end
    length(values) == partition.prefix_depth ||
        error("subtree prefix length does not match the effective depth")
    values in partition.prefixes ||
        error("subtree prefix is inconsistent or absent from the partition")
    _enumerate_subtree(
        n,
        dual,
        partition.orbits,
        partition.stabilizer,
        values)
end

"""Enumerate all mult-free based rings of rank n. Returns (rings, run_records).

The subtree partition is a fixed function of n and output is canonically
sorted.  The records describe a completed in-memory run; they are not durable
resume artifacts or independently replayed exhaustion certificates.
"""
function enumerate_rings(n::Int)
    rings = Vector{Tuple{Vector{Int},Dict{NTuple{3,Int},Int},Int}}()
    cert = Vector{Dict{String,Any}}()
    if n == 1
        push!(rings, ([1], Dict((1, 1, 1) => 1), 1))
        push!(cert, Dict(
            "layout" => [1], "nodes" => 1, "prunes" => 0, "leaves" => 1,
            "accepts" => 1, "subtrees" => 1, "threads" => 1,
            "complete_run" => true, "durable_resume" => false,
            "per_subtree" => [
                Dict("subtree" => 1, "prefix" => Int[],
                     "nodes" => 1, "prunes" => 0, "leaves" => 1,
                     "accepts" => 1, "completed" => true),
            ]))
        return rings, cert
    end
    for dual in duality_layouts(n)
        partition = layout_partition(n, dual)
        orbits = partition.orbits
        stab = partition.stabilizer
        k = partition.prefix_depth
        prefixes = partition.prefixes
        states = Vector{SState}(undef, length(prefixes))
        Threads.@threads for pi in 1:length(prefixes)
            states[pi] = _enumerate_subtree(
                n, dual, orbits, stab, prefixes[pi])
        end
        for st in states
            append!(rings, st.rings)
        end
        per_subtree = [
            Dict("subtree" => i, "prefix" => Int.(prefixes[i]),
                 "nodes" => states[i].nodes,
                 "prunes" => states[i].prunes,
                 "leaves" => states[i].leaves,
                 "accepts" => states[i].accepts,
                 "completed" => true)
            for i in eachindex(states)
        ]
        push!(cert, Dict(
            "layout" => copy(dual), "n_orbit_cells" => length(orbits),
            "stab_order" => length(stab), "prefix_depth" => k,
            "subtrees" => length(prefixes), "threads" => Threads.nthreads(),
            "nodes" => sum(s.nodes for s in states; init = 0),
            "prunes" => sum(s.prunes for s in states; init = 0),
            "leaves" => sum(s.leaves for s in states; init = 0),
            "accepts" => sum(s.accepts for s in states; init = 0),
            "complete_run" => true, "durable_resume" => false,
            "per_subtree" => per_subtree))
    end
    sort!(rings; by = r -> (count(a -> r[1][a] != a, 2:n), cellvec_of(n, r[2])))
    rings, cert
end

cellvec_of(n, Nd) = Int8[get(Nd, (a, b, c), 0) for a in 2:n for b in 2:n for c in 2:n]

# ---- canonical key (shared with the reconciliation) ----

function canonical_key(n::Int, dual::Vector{Int}, Nd::Dict{NTuple{3,Int},Int})
    s = count(a -> dual[a] == a, 2:n)
    p = div((n - 1) - s, 2)
    layout = duality_layouts(n)[p + 1]
    best = nothing
    for σ in _layout_perms(n, dual, layout)
        inv = zeros(Int, n)
        for a in 1:n
            inv[σ[a]] = a
        end
        vec = Int8[get(Nd, (inv[a], inv[b], inv[c]), 0)
                   for a in 2:n for b in 2:n for c in 2:n]
        (best === nothing || vec < best) && (best = vec)
    end
    (p, best)
end

"All bijections of 1..n fixing 1 that transport `dual` onto `layout`."
function _layout_perms(n, dual, layout)
    selfd_src = [a for a in 2:n if dual[a] == a]
    pairs_src = [(a, dual[a]) for a in 2:n if dual[a] > a]
    selfd_dst = [a for a in 2:n if layout[a] == a]
    pairs_dst = [(a, layout[a]) for a in 2:n if layout[a] > a]
    outs = Vector{Vector{Int}}()
    length(selfd_src) == length(selfd_dst) || return outs
    for sp in _all_perms(selfd_dst), pp in _all_perms(collect(1:length(pairs_dst)))
        for mask in 0:(2^length(pairs_src) - 1)
            σ = collect(1:n)
            for (i, a) in enumerate(selfd_src)
                σ[a] = sp[i]
            end
            for (i, (a, b)) in enumerate(pairs_src)
                (ta, tb) = pairs_dst[pp[i]]
                if (mask >> (i - 1)) & 1 == 1
                    ta, tb = tb, ta
                end
                σ[a] = ta; σ[b] = tb
            end
            push!(outs, σ)
        end
    end
    outs
end

end # module
