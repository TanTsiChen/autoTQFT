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

export gauge_matrix, joint_gauge_matrix, classify_tables, classify_orbits,
       classify_braided_orbits, replay_orbit_memberships,
       replay_braided_orbit_memberships, relabel_table, relabel_r_table,
       ring_automorphisms, JOINT_GAUGE_RULESET

const JOINT_GAUGE_RULESET = "equivalence@v1-joint-fr-gauge@2"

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

"""The joint `(F,R)` gauge-character matrix in the convention used by the exact
pentagon/hexagon checkers.

The F rows are those of `gauge_matrix`.  For a non-unit fusion vertex,

    R'^{ab}_c = (u^{ab}_c / u^{ba}_c) R^{ab}_c,

so an R row has `+1` in the `(a,b,c)` column and `-1` in the `(b,a,c)`
column.  Keeping this convention in one shared constructor is essential:
reversing only the R rows relative to the F rows changes the joint orbits and
therefore changes braided-category identity.
"""
function joint_gauge_matrix(fkeys, rkeys, labels, unit, Nc)
    MF = gauge_matrix(fkeys, labels, unit, Nc)
    non = [x for x in labels if x != unit]
    verts = [(a, b, c) for a in non for b in non for c in labels if Nc(a, b, c)]
    vidx = Dict(v => i for (i, v) in enumerate(verts))
    MR = Nemo.zero_matrix(Nemo.ZZ, length(rkeys), max(length(verts), 1))
    for (r, (a, b, c)) in enumerate(rkeys)
        haskey(vidx, (a, b, c)) && (MR[r, vidx[(a, b, c)]] += 1)
        haskey(vidx, (b, a, c)) && (MR[r, vidx[(b, a, c)]] -= 1)
    end
    vcat(MF, MR)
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

"""Exact torus-orbit signature for a value vector with the declared character
matrix.  This is the table-independent core used by the joint `(F,R)` quotient."""
function _value_signature(values, M, kcache)
    QQBAR = Nemo.QQBarField()
    support = Tuple(i for (i, value) in enumerate(values) if !iszero(value))
    K = get!(kcache, support) do
        Nemo.kernel(M[collect(support), :])
    end
    invariants = Tuple(begin
        acc = QQBAR(1)
        for (s, i) in enumerate(support)
            e = Int(K[j, s])
            e == 0 || (acc *= values[i]^e)
        end
        acc
    end for j in 1:Nemo.nrows(K))
    (Tuple(i in support for i in eachindex(values)), invariants)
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

"""Replay explicit Aut(N)-then-Gauge membership edges.

Each edge claims that relabelling one exact representative by one exhaustive
ring automorphism has the complete zero-pattern/kernel-invariant signature of
the named target gauge class.  The replay recomputes the classes, signatures,
automorphisms, every membership, and the induced orbit partition from scratch.
"""
function replay_orbit_memberships(
        tabs, keys, labels, unit, Nd,
        claimed_classes, claimed_orbits, claimed_edges)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    classes, signatures, M, kcache =
        _classify(tabs, keys, labels, unit, Nc)
    automorphisms =
        ring_automorphisms(labels, unit, Nd)
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "replayed" => ok, "checks" => checks)
    checks["binding_gauge_classes"] =
        classes == claimed_classes
    checks["binding_edge_cardinality"] =
        length(claimed_edges) ==
        length(classes) * length(automorphisms)
    (checks["binding_gauge_classes"] &&
     checks["binding_edge_cardinality"]) ||
        return out(false)

    seen = Set{Tuple{Int,Int}}()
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
        ri == rj ||
            (parent[max(ri, rj)] = min(ri, rj))
    end
    all_exact = true
    for edge in claimed_edges
        parsed = try
            (
                source_class =
                    Int(get(edge, "source_class", 0)),
                source =
                    Int(get(edge, "source", 0)),
                automorphism_index =
                    Int(get(edge, "automorphism", 0)),
                target_class =
                    Int(get(edge, "target_class", 0)),
                target =
                    Int(get(edge, "target", 0)))
        catch
            nothing
        end
        if parsed === nothing
            all_exact = false
            break
        end
        source_class = parsed.source_class
        source = parsed.source
        automorphism_index =
            parsed.automorphism_index
        target_class = parsed.target_class
        target = parsed.target
        valid =
            source_class in eachindex(classes) &&
            target_class in eachindex(classes) &&
            automorphism_index in
                eachindex(automorphisms) &&
            source == first(classes[source_class]) &&
            target == first(classes[target_class]) &&
            !((source_class, automorphism_index) in seen)
        if !valid
            all_exact = false
            break
        end
        push!(
            seen,
            (source_class, automorphism_index))
        image = relabel_table(
            tabs[source], keys,
            automorphisms[automorphism_index])
        if length(image) != length(keys)
            all_exact = false
            break
        end
        image_signature =
            _signature(image, keys, M, kcache)
        image_signature ==
            signatures[target] || begin
                all_exact = false
                break
            end
        unite(source_class, target_class)
    end
    checks["edge_partition_exhaustive"] =
        length(seen) ==
        length(classes) * length(automorphisms)
    checks["all_memberships_exact"] = all_exact
    (checks["edge_partition_exhaustive"] &&
     checks["all_memberships_exact"]) ||
        return out(false)

    class_of = zeros(Int, length(tabs))
    for (class_index, members) in
        enumerate(classes), member in members
        class_of[member] = class_index
    end
    byroot = Dict{Int,Vector{Int}}()
    for i in eachindex(tabs)
        push!(
            get!(
                byroot, root(class_of[i]), Int[]),
            i)
    end
    replayed_orbits =
        sort!(collect(values(byroot)); by = minimum)
    checks["binding_orbits"] =
        replayed_orbits == claimed_orbits
    out(all(values(checks)))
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
    membership_edges = Dict{String,Any}[]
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
                push!(
                    membership_edges,
                    Dict{String,Any}(
                        "source_class" => ci,
                        "source" => first(members),
                        "automorphism" => ai,
                        "target_class" => target,
                        "target" =>
                            first(classes[target])))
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
    membership_replay = isempty(missing) ?
        replay_orbit_memberships(
            tabs, keys, labels, unit, Nd,
            classes, orbits, membership_edges) :
        Dict{String,Any}(
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "missing_images" => length(missing)))
    Dict{String,Any}(
        "certified" =>
            isempty(missing) &&
            get(membership_replay, "replayed", false),
        "method" => "exact zero-pattern + integer-left-kernel invariants + exhaustive Aut(N)",
        "classes" => classes, "orbits" => orbits,
        "automorphisms" => [[sigma[a] for a in labels] for sigma in automorphisms],
        "missing_images" => missing,
        "membership_witnesses" =>
            membership_edges,
        "membership_replay" =>
            membership_replay)
end

function _classify_braided(pairs, fkeys, rkeys, labels, unit, Nd)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    M = joint_gauge_matrix(fkeys, rkeys, labels, unit, Nc)
    QQBAR = Nemo.QQBarField()
    vals(F, R) = vcat(
        Nemo.QQBarFieldElem[get(F, k, QQBAR(0)) for k in fkeys],
        Nemo.QQBarFieldElem[get(R, k, QQBAR(0)) for k in rkeys])
    kcache = Dict{Any,Any}()
    signatures = [
        _value_signature(vals(F, R), M, kcache)
        for (F, R) in pairs]
    groups = Dict{Any,Vector{Int}}()
    for (i, signature) in enumerate(signatures)
        push!(get!(groups, signature, Int[]), i)
    end
    classes = sort!(collect(values(groups)); by = minimum)
    classes, signatures, M, kcache, vals
end

"""Replay every Aut(N)-then-joint-gauge membership edge for `(F,R)` pairs.

The replayer independently reconstructs the complete joint character matrix,
support-restricted integer-left-kernel invariants, ring automorphisms, gauge
classes, and induced orbit partition.  No class or automorphism edge may be
omitted.
"""
function replay_braided_orbit_memberships(
        pairs, fkeys, rkeys, labels, unit, Nd,
        claimed_classes, claimed_orbits, claimed_edges)
    classes, signatures, M, kcache, vals =
        _classify_braided(
            pairs, fkeys, rkeys, labels, unit, Nd)
    automorphisms = ring_automorphisms(labels, unit, Nd)
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "replayed" => ok, "checks" => checks)
    checks["binding_gauge_classes"] =
        classes == claimed_classes
    checks["binding_edge_cardinality"] =
        length(claimed_edges) ==
        length(classes) * length(automorphisms)
    (checks["binding_gauge_classes"] &&
     checks["binding_edge_cardinality"]) ||
        return out(false)

    seen = Set{Tuple{Int,Int}}()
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
        ri == rj ||
            (parent[max(ri, rj)] = min(ri, rj))
    end
    all_exact = true
    for edge in claimed_edges
        parsed = try
            (
                source_class =
                    Int(get(edge, "source_class", 0)),
                source =
                    Int(get(edge, "source", 0)),
                automorphism_index =
                    Int(get(edge, "automorphism", 0)),
                target_class =
                    Int(get(edge, "target_class", 0)),
                target =
                    Int(get(edge, "target", 0)))
        catch
            nothing
        end
        if parsed === nothing
            all_exact = false
            break
        end
        source_class = parsed.source_class
        source = parsed.source
        automorphism_index =
            parsed.automorphism_index
        target_class = parsed.target_class
        target = parsed.target
        valid =
            source_class in eachindex(classes) &&
            target_class in eachindex(classes) &&
            automorphism_index in
                eachindex(automorphisms) &&
            source == first(classes[source_class]) &&
            target == first(classes[target_class]) &&
            !((source_class, automorphism_index) in seen)
        if !valid
            all_exact = false
            break
        end
        push!(
            seen,
            (source_class, automorphism_index))
        F, R = pairs[source]
        sigma = automorphisms[automorphism_index]
        Fp = relabel_table(F, fkeys, sigma)
        Rp = relabel_r_table(R, rkeys, sigma)
        if length(Fp) != length(fkeys) ||
           length(Rp) != length(rkeys)
            all_exact = false
            break
        end
        image_signature =
            _value_signature(vals(Fp, Rp), M, kcache)
        image_signature ==
            signatures[target] || begin
                all_exact = false
                break
            end
        unite(source_class, target_class)
    end
    checks["edge_partition_exhaustive"] =
        length(seen) ==
        length(classes) * length(automorphisms)
    checks["all_memberships_exact"] = all_exact
    (checks["edge_partition_exhaustive"] &&
     checks["all_memberships_exact"]) ||
        return out(false)

    class_of = zeros(Int, length(pairs))
    for (class_index, members) in
        enumerate(classes), member in members
        class_of[member] = class_index
    end
    byroot = Dict{Int,Vector{Int}}()
    for i in eachindex(pairs)
        push!(
            get!(
                byroot, root(class_of[i]), Int[]),
            i)
    end
    replayed_orbits =
        sort!(collect(values(byroot)); by = minimum)
    checks["binding_orbits"] =
        replayed_orbits == claimed_orbits
    out(checks["binding_orbits"])
end

"""Exact `Aut(N) semidirect Gauge` partition of supplied `(F,R)` pairs.

The quotient uses the complete zero pattern and integer-left-kernel invariants
of the *joint* F/R character matrix.  Thus a residual gauge transformation
that fixes the displayed F table but moves R is still quotiented correctly.
Every relabelled image must occur among the supplied exact solutions; otherwise
the result fails closed and cannot support an exactly-once catalogue claim.
Returned classes/orbits use 1-based input indices.
"""
function classify_braided_orbits(pairs, fkeys, rkeys, labels, unit, Nd)
    classes, signatures, M, kcache, vals =
        _classify_braided(
            pairs, fkeys, rkeys, labels, unit, Nd)
    class_of = Dict{Any,Int}()
    for (ci, members) in enumerate(classes)
        class_of[signatures[first(members)]] = ci
    end
    automorphisms = ring_automorphisms(labels, unit, Nd)
    membership_edges = Vector{Dict{String,Any}}()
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
        F, R = pairs[first(members)]
        for (ai, sigma) in enumerate(automorphisms)
            Fp = relabel_table(F, fkeys, sigma)
            Rp = relabel_r_table(R, rkeys, sigma)
            if length(Fp) != length(fkeys) || length(Rp) != length(rkeys)
                push!(missing, Dict(
                    "class" => ci, "automorphism" => ai,
                    "reason" => "relabelled F/R pair is incomplete"))
                continue
            end
            signature = _value_signature(vals(Fp, Rp), M, kcache)
            target = get(class_of, signature, 0)
            if target == 0
                push!(missing, Dict(
                    "class" => ci, "automorphism" => ai,
                    "reason" => "automorphism image is absent"))
            else
                push!(
                    membership_edges,
                    Dict{String,Any}(
                        "source_class" => ci,
                        "source" => first(members),
                        "automorphism" => ai,
                        "target_class" => target,
                        "target" =>
                            first(classes[target])))
                unite(ci, target)
            end
        end
    end
    byroot = Dict{Int,Vector{Int}}()
    class_index = zeros(Int, length(pairs))
    for (ci, members) in enumerate(classes), i in members
        class_index[i] = ci
    end
    for i in eachindex(pairs)
        push!(get!(byroot, root(class_index[i]), Int[]), i)
    end
    orbits = sort!(collect(values(byroot)); by = minimum)
    membership_replay = isempty(missing) ?
        replay_braided_orbit_memberships(
            pairs, fkeys, rkeys, labels, unit, Nd,
            classes, orbits, membership_edges) :
        Dict{String,Any}(
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "missing_images" => length(missing)))
    Dict{String,Any}(
        "certified" =>
            isempty(missing) &&
            get(membership_replay, "replayed", false),
        "method" => "exact joint F/R zero-pattern + integer-left-kernel invariants + exhaustive Aut(N)",
        "classes" => classes, "orbits" => orbits,
        "automorphisms" => [[sigma[a] for a in labels] for sigma in automorphisms],
        "missing_images" => missing,
        "membership_witnesses" =>
            membership_edges,
        "membership_replay" =>
            membership_replay)
end

"The relabeled F-table `F∘sigma` for a fusion-ring automorphism `sigma::Dict{String,String}`."
relabel_table(F, keys, sig) =
    Dict(k => F[(sig[k[1]], sig[k[2]], sig[k[3]], sig[k[4]], sig[k[5]], sig[k[6]])]
         for k in keys if haskey(F, (sig[k[1]], sig[k[2]], sig[k[3]], sig[k[4]], sig[k[5]], sig[k[6]])))

"The relabeled R-table `R∘sigma` for a fusion-ring automorphism."
relabel_r_table(R, keys, sig) =
    Dict(k => R[(sig[k[1]], sig[k[2]], sig[k[3]])]
         for k in keys if haskey(R, (sig[k[1]], sig[k[2]], sig[k[3]])))

end # module
