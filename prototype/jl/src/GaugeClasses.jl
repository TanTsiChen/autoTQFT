"""Gauge-class separation and automorphism orbits for F-symbol tables (the R3c core, ADR 0006 R3).

The gauge group acts on a multiplicity-free F-table by `F' = F * lambda^M`, where `M` is the
keys-x-verts integer exponent matrix (rows: pentagon keys; cols: non-unit fusion vertices; entries
+-1 from the four vertices of `F^{abc}_d[e,f]`).  Therefore the COMPLETE monomial gauge invariants
are `prod_k F(key_k)^{v_k}` for `v` ranging over the integer LEFT KERNEL of `M` -- decidable by
integer linear algebra, computed exactly over Nemo QQBar.  Zero patterns are gauge-invariant and
split first; within a pattern group, invariants of the support-restricted `M` separate exactly.

Validated by resolving the FR_4_1_0_3 (Rep(D5)) 20-vs-3 discrepancy: 20 slice solutions = 5 labeled
gauge classes x a uniform 4-fold residual gauge; the 5 classes form 3 orbits under the fusion-ring
automorphism sigma = (X<->Y); AnyonWiki's 3 = one representative per orbit (their NumericCategories
count is UP TO FUSION-RING AUTOMORPHISM; our slice counts labeled gauge classes).
"""
module GaugeClasses
import Nemo

export gauge_matrix, classify_tables, classify_orbits, relabel_table, ring_automorphisms

"The keys-x-verts integer gauge-exponent matrix."
function gauge_matrix(keys, labels, unit, Nc)
    non = [x for x in labels if x != unit]
    verts = [(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
    vidx = Dict(v => i for (i, v) in enumerate(verts))
    M = Nemo.zero_matrix(Nemo.ZZ, length(keys), max(length(verts), 1))
    for (r, (a, b, c, d, e, f)) in enumerate(keys)
        for (vv, s) in (((a, b, e), 1), ((e, c, d), 1), ((b, c, f), -1), ((a, f, d), -1))
            if vv[1] != unit && vv[2] != unit && haskey(vidx, vv)
                M[r, vidx[vv]] += s
            end
        end
    end
    M
end

"""Exact gauge signature: zero pattern plus the ordered integer-left-kernel monomial invariants.
`kcache` is keyed by the immutable support tuple, so repeated table patterns reuse one kernel."""
function _signature(F, keys, M, kcache)
    QQBAR = Nemo.QQBarField()
    support = Tuple(i for (i, k) in enumerate(keys) if haskey(F, k) && !iszero(F[k]))
    K = get!(kcache, support) do
        Nemo.kernel(M[collect(support), :])
    end
    invariants = Tuple(begin
        acc = QQBAR(1)
        for (s, ki) in enumerate(support)
            e = Int(K[j, s])
            e == 0 || (acc *= F[keys[ki]]^e)
        end
        acc
    end for j in 1:Nemo.nrows(K))
    (Tuple(i in support for i in eachindex(keys)), invariants)
end

function _classify(tabs, keys, labels, unit, Nc)
    M = gauge_matrix(keys, labels, unit, Nc)
    kcache = Dict{Any,Any}()
    signatures = [_signature(F, keys, M, kcache) for F in tabs]
    groups = Dict{Any,Vector{Int}}()
    for (i, signature) in enumerate(signatures)
        push!(get!(groups, signature, Int[]), i)
    end
    classes = sort!(collect(values(groups)); by = minimum)
    classes, signatures, M, kcache
end

"""Partition `tabs` into exact gauge classes.  Hash-indexing immutable exact signatures replaces
the previous linear scan over existing classes: hash collisions still fall back to exact
`isequal`, so the optimization changes complexity, not semantics."""
function classify_tables(tabs, keys, labels, unit, Nc)
    classes, _, _, _ = _classify(tabs, keys, labels, unit, Nc)
    classes
end

"Exactly enumerate unit-fixing label bijections that preserve the complete fusion tensor."
function ring_automorphisms(labels, unit, Nd)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    signatures = Dict(
        a => (a == unit,
              sort([Nv(a, b, c) for b in labels for c in labels]),
              sort([Nv(b, a, c) for b in labels for c in labels]))
        for a in labels)
    automorphisms = Vector{Dict{String,String}}()
    function rec(perm::Dict{String,String}, rest::Vector{String})
        if isempty(rest)
            all(Nv(a, b, c) == Nv(perm[a], perm[b], perm[c])
                for a in labels, b in labels, c in labels) &&
                push!(automorphisms, copy(perm))
            return
        end
        a = first(rest)
        for target in labels
            target in values(perm) && continue
            signatures[a] == signatures[target] || continue
            perm[a] = target
            assigned = collect(keys(perm))
            partial_ok = all(
                Nv(x, y, z) == Nv(perm[x], perm[y], perm[z])
                for x in assigned, y in assigned, z in assigned)
            partial_ok && rec(perm, rest[2:end])
            delete!(perm, a)
        end
    end
    rec(Dict(unit => unit), [a for a in labels if a != unit])
    automorphisms
end

"""Exact `Aut(N) semidirect Gauge` partition of the supplied F tables.

Every automorphism image is looked up by its complete exact gauge signature.  A missing image
fails closed: it means the supplied table set is not closed under the declared equivalence, so no
quotient-completeness claim is available.  Returned classes/orbits use 1-based input indices."""
function classify_orbits(tabs, keys, labels, unit, Nd)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    classes, signatures, M, kcache = _classify(tabs, keys, labels, unit, Nc)
    class_of = Dict{Any,Int}()
    for (ci, members) in enumerate(classes)
        class_of[signatures[first(members)]] = ci
    end
    automorphisms = ring_automorphisms(labels, unit, Nd)
    parent = collect(eachindex(classes))
    function root(i)
        while parent[i] != i
            parent[i] = parent[parent[i]]
            i = parent[i]
        end
        i
    end
    function unite(i, j)
        ri, rj = root(i), root(j)
        ri == rj || (parent[max(ri, rj)] = min(ri, rj))
    end
    missing = Any[]
    for (ci, members) in enumerate(classes)
        representative = tabs[first(members)]
        for (ai, sigma) in enumerate(automorphisms)
            image = relabel_table(representative, keys, sigma)
            if length(image) != length(keys)
                push!(missing, Dict("class" => ci, "automorphism" => ai,
                                    "reason" => "relabelled table is incomplete"))
                continue
            end
            signature = _signature(image, keys, M, kcache)
            target = get(class_of, signature, 0)
            if target == 0
                push!(missing, Dict("class" => ci, "automorphism" => ai,
                                    "reason" => "automorphism image is absent"))
            else
                unite(ci, target)
            end
        end
    end
    byroot = Dict{Int,Vector{Int}}()
    class_index = zeros(Int, length(tabs))
    for (ci, members) in enumerate(classes), i in members
        class_index[i] = ci
    end
    for i in eachindex(tabs)
        push!(get!(byroot, root(class_index[i]), Int[]), i)
    end
    orbits = sort!(collect(values(byroot)); by = minimum)
    Dict{String,Any}(
        "certified" => isempty(missing),
        "method" => "exact zero-pattern + integer-left-kernel invariants + exhaustive Aut(N)",
        "classes" => classes, "orbits" => orbits,
        "automorphisms" => [[sigma[a] for a in labels] for sigma in automorphisms],
        "missing_images" => missing)
end

"The relabeled F-table `F∘sigma` for a fusion-ring automorphism `sigma::Dict{String,String}`."
relabel_table(F, keys, sig) =
    Dict(k => F[(sig[k[1]], sig[k[2]], sig[k[3]], sig[k[4]], sig[k[5]], sig[k[6]])]
         for k in keys if haskey(F, (sig[k[1]], sig[k[2]], sig[k[3]], sig[k[4]], sig[k[5]], sig[k[6]])))

end # module
