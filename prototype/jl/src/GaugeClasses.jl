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

export gauge_matrix, classify_tables, relabel_table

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

"""Partition `tabs` (F-dicts key->QQBarFieldElem) into gauge classes.  Returns a Vector of index
vectors.  Complete and exact: zero-pattern split + left-kernel monomial invariants over QQBar."""
function classify_tables(tabs, keys, labels, unit, Nc)
    M = gauge_matrix(keys, labels, unit, Nc)
    QQBAR = Nemo.QQBarField()
    pat(F) = Tuple(haskey(F, k) && !iszero(F[k]) for k in keys)
    groups = Dict{Any,Vector{Int}}()
    for (i, F) in enumerate(tabs)
        push!(get!(groups, pat(F), Int[]), i)
    end
    classes = Vector{Vector{Int}}()
    for (p, members) in sort(collect(groups); by = g -> minimum(g[2]))
        support = Int[i for (i, b) in enumerate(p) if b]   # typed: empty support (trivial ring) stays Int[]
        K = Nemo.kernel(M[support, :])                    # rows v with v' * M_support = 0
        nk = Nemo.nrows(K)
        local_classes = Vector{Tuple{Vector{Nemo.QQBarFieldElem},Vector{Int}}}()
        for i in members
            F = tabs[i]
            vec = [begin
                       acc = QQBAR(1)
                       for (s, ki) in enumerate(support)
                           e = Int(K[j, s]); e == 0 && continue
                           acc *= F[keys[ki]]^e
                       end
                       acc
                   end for j in 1:nk]
            placed = false
            for lc in local_classes
                if lc[1] == vec
                    push!(lc[2], i); placed = true; break
                end
            end
            placed || push!(local_classes, (vec, [i]))
        end
        append!(classes, [lc[2] for lc in local_classes])
    end
    classes
end

"The relabeled F-table `F∘sigma` for a fusion-ring automorphism `sigma::Dict{String,String}`."
relabel_table(F, keys, sig) =
    Dict(k => F[(sig[k[1]], sig[k[2]], sig[k[3]], sig[k[4]], sig[k[5]], sig[k[6]])]
         for k in keys if haskey(F, (sig[k[1]], sig[k[2]], sig[k[3]], sig[k[4]], sig[k[5]], sig[k[6]])))

end # module
