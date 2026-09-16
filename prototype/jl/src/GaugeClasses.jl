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
       ring_automorphisms, classify_fusion_refinement_orbits,
       classify_braided_refinement_orbits,
       replay_fusion_refinement_orbits,
       replay_braided_refinement_orbits,
       classify_refinement_stabilizer_forgetful_map,
       replay_refinement_stabilizer_forgetful_map,
       classify_refinement_lineage_orbit_map,
       replay_refinement_lineage_orbit_map,
       normalize_matrix_gauge_units,
       verify_matrix_parent_gauge_witness,
       JOINT_GAUGE_RULESET

const JOINT_GAUGE_RULESET = "equivalence@v1-joint-fr-gauge@2"

function _notify_progress(
        progress, phase, state, completed, total, coordinate=nothing)
    progress === nothing && return nothing
    try
        progress((
            phase=String(phase),
            state=String(state),
            completed=Int(completed),
            total=total === nothing ? nothing : Int(total),
            coordinate=coordinate,
            orientation=nothing,
        ))
    catch
        nothing
    end
    nothing
end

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
function _signature(
        F, keys, M, kcache; progress=nothing, coordinate=nothing,
        report_invariants=true)
    QQBAR = Nemo.QQBarField()
    support = Tuple(i for (i, k) in enumerate(keys) if haskey(F, k) && !iszero(F[k]))
    K = get!(kcache, support) do
        # Preserve the integer row-index type for the zero-coordinate
        # category as well. `collect(())` has element type `Union{}` and makes
        # Nemo's matrix slicing fail before it can compute the unique empty
        # signature.
        progress === nothing &&
            return Nemo.kernel(M[Int[support...], :])
        kernel_index = length(kcache) + 1
        kernel_coordinate = (
            coordinate, length(support), Nemo.nrows(M), Nemo.ncols(M))
        _notify_progress(
            progress, "FUSION_GAUGE_KERNEL", "STARTED",
            kernel_index - 1, nothing, kernel_coordinate)
        kernel = Nemo.kernel(M[Int[support...], :])
        _notify_progress(
            progress, "FUSION_GAUGE_KERNEL", "RETURNED",
            kernel_index, nothing,
            (kernel_coordinate, Nemo.nrows(kernel)))
        kernel
    end
    invariant_total = Nemo.nrows(K)
    report_invariants = progress !== nothing && report_invariants
    invariant_cadence = report_invariants ?
        max(1, cld(max(invariant_total, 1), 100)) : 1
    if report_invariants
        _notify_progress(
            progress, "FUSION_GAUGE_INVARIANT", "STARTED",
            0, invariant_total, coordinate)
    end
    invariants = Tuple(begin
        acc = QQBAR(1)
        for (s, ki) in enumerate(support)
            e = Int(K[j, s])
            e == 0 || (acc *= F[keys[ki]]^e)
        end
        if report_invariants &&
           (j == invariant_total || j % invariant_cadence == 0)
            _notify_progress(
                progress, "FUSION_GAUGE_INVARIANT", "OBSERVED",
                j, invariant_total, (coordinate, j))
        end
        acc
    end for j in 1:Nemo.nrows(K))
    if report_invariants
        _notify_progress(
            progress, "FUSION_GAUGE_INVARIANT", "RETURNED",
            invariant_total, invariant_total, coordinate)
    end
    (Tuple(i in support for i in eachindex(keys)), invariants)
end

"""Exact torus-orbit signature for a value vector with the declared character
matrix.  This is the table-independent core used by the joint `(F,R)` quotient."""
function _value_signature(
        values, M, kcache; progress=nothing, coordinate=nothing,
        report_invariants=true)
    QQBAR = Nemo.QQBarField()
    support = Tuple(i for (i, value) in enumerate(values) if !iszero(value))
    K = get!(kcache, support) do
        progress === nothing &&
            return Nemo.kernel(M[Int[support...], :])
        kernel_index = length(kcache) + 1
        kernel_coordinate = (
            coordinate, length(support), Nemo.nrows(M), Nemo.ncols(M))
        _notify_progress(
            progress, "JOINT_GAUGE_KERNEL", "STARTED",
            kernel_index - 1, nothing, kernel_coordinate)
        kernel = Nemo.kernel(M[Int[support...], :])
        _notify_progress(
            progress, "JOINT_GAUGE_KERNEL", "RETURNED",
            kernel_index, nothing,
            (kernel_coordinate, Nemo.nrows(kernel)))
        kernel
    end
    invariant_total = Nemo.nrows(K)
    report_invariants = progress !== nothing && report_invariants
    invariant_cadence = report_invariants ?
        max(1, cld(max(invariant_total, 1), 100)) : 1
    if report_invariants
        _notify_progress(
            progress, "JOINT_GAUGE_INVARIANT", "STARTED",
            0, invariant_total, coordinate)
    end
    invariants = Tuple(begin
        acc = QQBAR(1)
        for (s, i) in enumerate(support)
            e = Int(K[j, s])
            e == 0 || (acc *= values[i]^e)
        end
        if report_invariants &&
           (j == invariant_total || j % invariant_cadence == 0)
            _notify_progress(
                progress, "JOINT_GAUGE_INVARIANT", "OBSERVED",
                j, invariant_total, (coordinate, j))
        end
        acc
    end for j in 1:Nemo.nrows(K))
    if report_invariants
        _notify_progress(
            progress, "JOINT_GAUGE_INVARIANT", "RETURNED",
            invariant_total, invariant_total, coordinate)
    end
    (Tuple(i in support for i in eachindex(values)), invariants)
end

function _classify(tabs, keys, labels, unit, Nc; progress=nothing)
    matrix_total = length(keys)
    if progress !== nothing
        _notify_progress(
            progress, "FUSION_GAUGE_MATRIX", "STARTED",
            0, matrix_total, matrix_total)
    end
    M = gauge_matrix(keys, labels, unit, Nc)
    if progress !== nothing
        _notify_progress(
            progress, "FUSION_GAUGE_MATRIX", "RETURNED",
            matrix_total, matrix_total, (Nemo.nrows(M), Nemo.ncols(M)))
    end
    kcache = Dict{Any,Any}()
    signature_total = length(tabs)
    signature_cadence = max(1, cld(max(signature_total, 1), 100))
    _notify_progress(
        progress, "FUSION_GAUGE_SIGNATURE", "STARTED",
        0, signature_total, nothing)
    signatures = if progress === nothing
        [_signature(F, keys, M, kcache) for F in tabs]
    else
        observed_signatures = [
            begin
                signature = _signature(
                    F, keys, M, kcache;
                    progress=progress, coordinate=("TABLE", table_index),
                    report_invariants=(
                        table_index == 1 || table_index == signature_total ||
                        table_index % signature_cadence == 0))
                if table_index == signature_total ||
                   table_index % signature_cadence == 0
                    _notify_progress(
                        progress, "FUSION_GAUGE_SIGNATURE", "OBSERVED",
                        table_index, signature_total, table_index)
                end
                signature
            end
            for (table_index, F) in enumerate(tabs)]
        _notify_progress(
            progress, "FUSION_GAUGE_SIGNATURE", "RETURNED",
            signature_total, signature_total, length(kcache))
        observed_signatures
    end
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
function ring_automorphisms(labels, unit, Nd; progress=nothing)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    signatures = Dict(
        a => (a == unit,
              sort([Nv(a, b, c) for b in labels for c in labels]),
              sort([Nv(b, a, c) for b in labels for c in labels]))
        for a in labels)
    automorphisms = Vector{Dict{String,String}}()
    nodes = progress === nothing ? nothing : Ref(0)
    if nodes !== nothing
        _notify_progress(
            progress, "RING_AUTOMORPHISM_SEARCH", "STARTED",
            0, nothing, (length(labels), 0))
    end
    function rec(perm::Dict{String,String}, rest::Vector{String})
        if nodes !== nothing
            nodes[] += 1
            if nodes[] == 1 || ispow2(nodes[])
                _notify_progress(
                    progress, "RING_AUTOMORPHISM_SEARCH", "PROGRESS",
                    nodes[], nothing, (length(perm), length(automorphisms)))
            end
        end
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
    if nodes !== nothing
        _notify_progress(
            progress, "RING_AUTOMORPHISM_SEARCH", "RETURNED",
            nodes[], nothing, (length(labels), length(automorphisms)))
    end
    automorphisms
end

"""Canonical scalar F/R coordinate universes determined by the complete `N`.

Unit-leg F and R coordinates are implicit strict-unit identities.  Every
non-unit coordinate allowed by `N` is explicit.  Certified quotient APIs use
this reconstruction to prevent a caller-supplied key subset from silently
changing the proposition.
"""
function _scalar_parent_key_universe(labels, unit, Nd)
    non = [a for a in labels if a != unit]
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    fkeys = NTuple{6,String}[
        (a, b, c, d, e, f)
        for a in non for b in non for c in non
        for d in labels for e in labels for f in labels
        if Nv(a, b, e) > 0 &&
           Nv(e, c, d) > 0 &&
           Nv(b, c, f) > 0 &&
           Nv(a, f, d) > 0]
    rkeys = NTuple{3,String}[
        (a, b, c)
        for a in non for b in non for c in labels
        if Nv(a, b, c) > 0]
    fkeys, rkeys
end

function _declares_exact_key_universe(declared, expected)
    declared isa AbstractVector || return false
    length(declared) == length(expected) &&
        Set(declared) == Set(expected)
end

function _table_has_exact_key_universe(table, expected)
    table isa AbstractDict || return false
    length(table) == length(expected) &&
        Set(Base.keys(table)) == Set(expected)
end

"""Construct the strict-unit representative of a full matrix gauge.

For two already strict-unit fusion systems, preservation of the three unit
associators forces every unit-adjacent gauge matrix to be the same nonzero
scalar. Multiplying by the scalar-coboundary gauge

    h^{ab}_c = zeta(a) zeta(b) / zeta(c) * identity

with `zeta(unit) = scalar^-1` and all other `zeta = 1` fixes those matrices to
the identity without changing any F-symbol orbit. This function checks the
full exact invertible gauge and that necessary common-scalar condition, then
returns the normalized representative. It does not itself prove that the
gauge maps one supplied parent to another; use
`verify_matrix_parent_gauge_witness` for that equation.
"""
function normalize_matrix_gauge_units(
        labels, unit, Nd, gauge)
    QQBAR = Nemo.QQBarField()
    QQBarType = Nemo.QQBarFieldElem
    labels isa AbstractVector &&
        all(label -> label isa String, labels) &&
        length(Set(labels)) == length(labels) &&
        unit in labels ||
        return (
            :INPUT_INVALID,
            "matrix unit normalization has an invalid label basis")
    Nd isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "matrix unit normalization fusion tensor must be a dictionary")
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    vertices = [
        (a, b, c)
        for a in labels, b in labels, c in labels
        if Nv(a, b, c) > 0]
    gauge isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "matrix unit normalization gauge must be a dictionary")
    missing = setdiff(Set(vertices), Set(keys(gauge)))
    isempty(missing) ||
        return (
            :INPUT_INCOMPLETE,
            "matrix unit normalization gauge omits a nonzero fusion space")
    extras = setdiff(Set(keys(gauge)), Set(vertices))
    isempty(extras) ||
        return (
            :INPUT_INVALID,
            "matrix unit normalization gauge contains a zero fusion space")

    for key in vertices
        n = Nv(key...)
        U = gauge[key]
        shape_ok = try
            Nemo.nrows(U) == n &&
                Nemo.ncols(U) == n
        catch
            false
        end
        shape_ok ||
            return (
                :INPUT_INVALID,
                "matrix unit normalization has the wrong shape on ($(join(key, ',')))")
        all(
            U[row, col] isa QQBarType
            for row in 1:n, col in 1:n) ||
            return (
                :INPUT_INVALID,
                "matrix unit normalization is not exact QQBar data on ($(join(key, ',')))")
        iszero(Nemo.det(U)) &&
            return (
                :INPUT_INVALID,
                "matrix unit normalization is singular on ($(join(key, ',')))")
    end

    unit_key = (unit, unit, unit)
    Nv(unit_key...) == 1 &&
        haskey(gauge, unit_key) ||
        return (
            :INPUT_INVALID,
            "matrix unit normalization requires a simple strict unit")
    scalar = gauge[unit_key][1, 1]
    iszero(scalar) &&
        return (
            :INPUT_INVALID,
            "matrix unit normalization has a zero unit scalar")
    for key in vertices
        (key[1] == unit || key[2] == unit) ||
            continue
        n = Nv(key...)
        gauge[key] ==
            scalar * Nemo.identity_matrix(QQBAR, n) ||
            return (
                :INPUT_INVALID,
                "matrix unit normalization has inconsistent unit-adjacent gauges")
    end

    zeta = Dict(
        label => label == unit ? inv(scalar) : QQBAR(1)
        for label in labels)
    normalized = Dict(
        key => (
            zeta[key[1]] * zeta[key[2]] /
                zeta[key[3]]) * gauge[key]
        for key in vertices)
    all(
        normalized[key] ==
            Nemo.identity_matrix(QQBAR, Nv(key...))
        for key in vertices
        if key[1] == unit || key[2] == unit) ||
        return (
            :DISPROVED,
            "matrix unit normalization failed its strict-unit postcondition")
    (
        :PROVED,
        "strict-unit matrix gauge representative constructed",
        normalized,
        Dict{String,Any}(
            "ruleset" =>
                "equivalence@v2-strict-unit-gauge-bridge@proposal",
            "unit_vertices_checked" => count(
                key ->
                    key[1] == unit || key[2] == unit,
                vertices),
            "claim_scope" =>
                "gauge normalization only; parent equations not checked"))
end

"""Verify one exact `equivalence@v2` parent gauge witness.

This is a positive orbit-membership predicate, not a complete orbit decision
procedure. `sigma` first relabels the source parent by pullback, and the
supplied complete matrices then act by

    F_target = U_left F_source^sigma U_right^-1
    R_target = U_ab R_source^sigma U_ba^-1.

Both parents must already have passed their independent category checkers.
Unit-adjacent gauge matrices are required explicitly and fixed to the identity.
"""
function verify_matrix_parent_gauge_witness(
        labels, unit, Nd,
        source_F, source_R,
        target_F, target_R,
        sigma, gauge)
    QQBAR = Nemo.QQBarField()
    QQBarType = Nemo.QQBarFieldElem
    labels isa AbstractVector &&
        all(label -> label isa String, labels) &&
        length(Set(labels)) == length(labels) &&
        unit in labels ||
        return (
            :INPUT_INVALID,
            "matrix gauge witness has an invalid label basis")
    Nd isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "matrix gauge witness fusion tensor must be a dictionary")
    Nv(a, b, c) = get(Nd, (a, b, c), 0)

    sigma isa AbstractDict &&
        Set(keys(sigma)) == Set(labels) &&
        all(value -> value isa String, values(sigma)) &&
        Set(values(sigma)) == Set(labels) &&
        sigma[unit] == unit ||
        return (
            :INPUT_INVALID,
            "matrix gauge witness relabelling is not a unit-fixing label bijection")
    all(
        Nv(a, b, c) ==
            Nv(sigma[a], sigma[b], sigma[c])
        for a in labels, b in labels, c in labels) ||
        return (
            :INPUT_INVALID,
            "matrix gauge witness relabelling does not preserve the complete fusion tensor")

    vertices = [
        (a, b, c)
        for a in labels, b in labels, c in labels
        if Nv(a, b, c) > 0]
    gauge isa AbstractDict &&
        Set(keys(gauge)) == Set(vertices) ||
        return (
            :INPUT_INCOMPLETE,
            "matrix gauge witness must contain exactly one matrix for every nonzero fusion space")
    for key in vertices
        n = Nv(key...)
        U = gauge[key]
        shape_ok = try
            Nemo.nrows(U) == n &&
                Nemo.ncols(U) == n
        catch
            false
        end
        shape_ok ||
            return (
                :INPUT_INVALID,
                "matrix gauge witness has the wrong shape on ($(join(key, ',')))")
        all(
            U[row, col] isa QQBarType
            for row in 1:n, col in 1:n) ||
            return (
                :INPUT_INVALID,
                "matrix gauge witness is not exact QQBar data on ($(join(key, ',')))")
        iszero(Nemo.det(U)) &&
            return (
                :INPUT_INVALID,
                "matrix gauge witness is singular on ($(join(key, ',')))")
        if key[1] == unit || key[2] == unit
            U == Nemo.identity_matrix(QQBAR, n) ||
                return (
                    :INPUT_INVALID,
                    "matrix gauge witness changes a convention-fixed unit fusion space")
        end
    end

    (
        source_F isa AbstractDict &&
        target_F isa AbstractDict
    ) || return (
        :INPUT_INVALID,
        "matrix gauge witness F parents must be block dictionaries")
    braided =
        source_R !== nothing || target_R !== nothing
    if braided &&
       !(source_R isa AbstractDict &&
         target_R isa AbstractDict)
        return (
            :INPUT_INVALID,
            "matrix gauge witness must supply both R parents or neither")
    end

    left_paths(a, b, c, d) = [
        (e, al, be)
        for e in labels
        for al in 1:Nv(a, b, e)
        for be in 1:Nv(e, c, d)]
    right_paths(a, b, c, d) = [
        (f, ga, de)
        for f in labels
        for ga in 1:Nv(b, c, f)
        for de in 1:Nv(a, f, d)]
    U(a, b, c) = gauge[(a, b, c)]

    function table_f_block(
            table, a, b, c, d, rows, cols;
            relabel = false)
        out = Nemo.zero_matrix(
            QQBAR, length(rows), length(cols))
        for (row_index, row) in enumerate(rows),
            (col_index, col) in enumerate(cols)
            e, al, be = row
            f, ga, de = col
            base = relabel ?
                (
                    sigma[a], sigma[b], sigma[c],
                    sigma[d], sigma[e], sigma[f]) :
                (a, b, c, d, e, f)
            block = get(table, base, nothing)
            block isa AbstractDict ||
                return nothing
            value = get(
                block, (al, be, ga, de), nothing)
            value isa QQBarType ||
                return nothing
            out[row_index, col_index] = value
        end
        out
    end

    function left_path_gauge(paths, a, b, c, d)
        out = Nemo.zero_matrix(
            QQBAR, length(paths), length(paths))
        for row in eachindex(paths), col in eachindex(paths)
            row_path = paths[row]
            col_path = paths[col]
            row_path[1] == col_path[1] || continue
            channel = row_path[1]
            out[row, col] =
                U(a, b, channel)[
                    row_path[2], col_path[2]] *
                U(channel, c, d)[
                    row_path[3], col_path[3]]
        end
        out
    end

    function right_path_gauge(paths, a, b, c, d)
        out = Nemo.zero_matrix(
            QQBAR, length(paths), length(paths))
        for row in eachindex(paths), col in eachindex(paths)
            row_path = paths[row]
            col_path = paths[col]
            row_path[1] == col_path[1] || continue
            channel = row_path[1]
            out[row, col] =
                U(b, c, channel)[
                    row_path[2], col_path[2]] *
                U(a, channel, d)[
                    row_path[3], col_path[3]]
        end
        out
    end

    f_blocks_checked = 0
    nonunit = [label for label in labels if label != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels
        rows = left_paths(a, b, c, d)
        isempty(rows) && continue
        cols = right_paths(a, b, c, d)
        source = table_f_block(
            source_F, a, b, c, d, rows, cols;
            relabel = true)
        target = table_f_block(
            target_F, a, b, c, d, rows, cols)
        (source !== nothing && target !== nothing) ||
            return (
                :INPUT_INCOMPLETE,
                "matrix gauge witness encountered an incomplete F block ($a,$b,$c;$d)")
        Uleft = left_path_gauge(rows, a, b, c, d)
        Uright = right_path_gauge(cols, a, b, c, d)
        transformed = Uleft * source * inv(Uright)
        transformed == target ||
            return (
                :DISPROVED,
                "matrix gauge witness F equation failed on ($a,$b,$c;$d)")
        f_blocks_checked += 1
    end

    r_blocks_checked = 0
    if braided
        for a in nonunit, b in nonunit, c in labels
            n = Nv(a, b, c)
            n == 0 && continue
            source_raw = get(
                source_R,
                (sigma[a], sigma[b], sigma[c]),
                nothing)
            target_raw =
                get(target_R, (a, b, c), nothing)
            (
                source_raw isa AbstractDict &&
                target_raw isa AbstractDict &&
                all(
                    get(source_raw, (row, col), nothing)
                        isa QQBarType
                    for row in 1:n, col in 1:n) &&
                all(
                    get(target_raw, (row, col), nothing)
                        isa QQBarType
                    for row in 1:n, col in 1:n)
            ) || return (
                :INPUT_INCOMPLETE,
                "matrix gauge witness encountered an incomplete R block ($a,$b,$c)")
            source = Nemo.matrix(
                QQBAR,
                [source_raw[(row, col)]
                 for row in 1:n, col in 1:n])
            target = Nemo.matrix(
                QQBAR,
                [target_raw[(row, col)]
                 for row in 1:n, col in 1:n])
            U(a, b, c) * source * inv(U(b, a, c)) ==
                target ||
                return (
                    :DISPROVED,
                    "matrix gauge witness R equation failed on ($a,$b,$c)")
            r_blocks_checked += 1
        end
    end

    (
        :PROVED,
        "exact matrix parent gauge witness holds",
        Dict{String,Any}(
            "ruleset" =>
                "equivalence@v2-matrix-gauge-witness@proposal",
            "relabeling" => [sigma[label] for label in labels],
            "f_blocks_checked" => f_blocks_checked,
            "r_blocks_checked" => r_blocks_checked,
            "claim_scope" =>
                "positive orbit membership only"))
end

"""Replay explicit Aut(N)-then-Gauge membership edges.

Each edge claims that relabelling one exact representative by one exhaustive
ring automorphism has the complete zero-pattern/kernel-invariant signature of
the named target gauge class.  The replay recomputes the classes, signatures,
automorphisms, every membership, and the induced orbit partition from scratch.
"""
function replay_orbit_memberships(
        tabs, keys, labels, unit, Nd,
        claimed_classes, claimed_orbits, claimed_edges; progress=nothing)
    expected_fkeys, _ =
        _scalar_parent_key_universe(
            labels, unit, Nd)
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "replayed" => ok, "checks" => checks)
    checks["complete_f_key_universe"] =
        _declares_exact_key_universe(
            keys, expected_fkeys) &&
        all(
            table ->
                _table_has_exact_key_universe(
                    table, expected_fkeys),
            tabs)
    checks["complete_f_key_universe"] ||
        return out(false)
    keys = expected_fkeys
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    classes, signatures, M, kcache =
        _classify(tabs, keys, labels, unit, Nc; progress=progress)
    automorphisms =
        ring_automorphisms(labels, unit, Nd; progress=progress)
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
    edge_total = length(claimed_edges)
    edge_cadence = max(1, cld(max(edge_total, 1), 100))
    _notify_progress(
        progress, "FUSION_ORBIT_MEMBERSHIP", "STARTED",
        0, edge_total, nothing)
    for (edge_index, edge) in enumerate(claimed_edges)
        report_edge = progress !== nothing && (
            edge_index == 1 || edge_index == edge_total ||
            (edge_index - 1) % edge_cadence == 0)
        if report_edge
            _notify_progress(
                progress, "FUSION_ORBIT_MEMBERSHIP", "PROGRESS",
                edge_index - 1, edge_total, edge_index)
        end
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
            _signature(
                image, keys, M, kcache;
                progress=progress, coordinate=("EDGE", edge_index),
                report_invariants=report_edge)
        image_signature ==
            signatures[target] || begin
                all_exact = false
                break
            end
        unite(source_class, target_class)
        if edge_index == edge_total || edge_index % edge_cadence == 0
            _notify_progress(
                progress, "FUSION_ORBIT_MEMBERSHIP", "OBSERVED",
                edge_index, edge_total,
                (source_class, automorphism_index, target_class))
        end
    end
    checks["edge_partition_exhaustive"] =
        length(seen) ==
        length(classes) * length(automorphisms)
    checks["all_memberships_exact"] = all_exact
    (checks["edge_partition_exhaustive"] &&
     checks["all_memberships_exact"]) ||
        return out(false)
    _notify_progress(
        progress, "FUSION_ORBIT_MEMBERSHIP", "RETURNED",
        edge_total, edge_total, length(seen))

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
function classify_orbits(tabs, keys, labels, unit, Nd; progress=nothing)
    expected_fkeys, _ =
        _scalar_parent_key_universe(
            labels, unit, Nd)
    complete_key_universe =
        _declares_exact_key_universe(
            keys, expected_fkeys) &&
        all(
            table ->
                _table_has_exact_key_universe(
                    table, expected_fkeys),
            tabs)
    complete_key_universe ||
        return Dict{String,Any}(
            "certified" => false,
            "reason" =>
                "declared F keys or a supplied table do not equal the complete scalar coordinate universe determined by N")
    keys = expected_fkeys
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    classes, signatures, M, kcache = _classify(
        tabs, keys, labels, unit, Nc; progress=progress)
    class_of = Dict{Any,Int}()
    for (ci, members) in enumerate(classes)
        class_of[signatures[first(members)]] = ci
    end
    automorphisms = ring_automorphisms(labels, unit, Nd; progress=progress)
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
    edge_total = length(classes) * length(automorphisms)
    edge_cadence = max(1, cld(edge_total, 100))
    _notify_progress(progress, "FUSION_ORBIT_PROPOSAL", "STARTED", 0, edge_total)
    for (ci, members) in enumerate(classes)
        representative = tabs[first(members)]
        for (ai, sigma) in enumerate(automorphisms)
            edge_index = (ci - 1) * length(automorphisms) + ai
            report_edge = edge_index == 1 || edge_index == edge_total ||
                (edge_index - 1) % edge_cadence == 0
            report_edge && _notify_progress(progress, "FUSION_ORBIT_PROPOSAL",
                "PROGRESS", edge_index - 1, edge_total, (ci, ai))
            image = relabel_table(representative, keys, sigma)
            if length(image) != length(keys)
                push!(missing, Dict("class" => ci, "automorphism" => ai,
                                    "reason" => "relabelled table is incomplete"))
                continue
            end
            signature = _signature(image, keys, M, kcache;
                progress=progress, coordinate=("PROPOSED_EDGE", edge_index),
                report_invariants=report_edge)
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
    _notify_progress(progress, "FUSION_ORBIT_PROPOSAL", "RETURNED", edge_total, edge_total)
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
            classes, orbits, membership_edges; progress=progress) :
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

function _classify_braided(
        pairs, fkeys, rkeys, labels, unit, Nd; progress=nothing)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    matrix_total = length(fkeys) + length(rkeys)
    if progress !== nothing
        _notify_progress(
            progress, "JOINT_GAUGE_MATRIX", "STARTED",
            0, matrix_total, (length(fkeys), length(rkeys)))
    end
    M = joint_gauge_matrix(fkeys, rkeys, labels, unit, Nc)
    if progress !== nothing
        _notify_progress(
            progress, "JOINT_GAUGE_MATRIX", "RETURNED",
            matrix_total, matrix_total, (Nemo.nrows(M), Nemo.ncols(M)))
    end
    QQBAR = Nemo.QQBarField()
    vals(F, R) = vcat(
        Nemo.QQBarFieldElem[get(F, k, QQBAR(0)) for k in fkeys],
        Nemo.QQBarFieldElem[get(R, k, QQBAR(0)) for k in rkeys])
    kcache = Dict{Any,Any}()
    signature_total = length(pairs)
    signature_cadence = max(1, cld(max(signature_total, 1), 100))
    _notify_progress(
        progress, "JOINT_GAUGE_SIGNATURE", "STARTED",
        0, signature_total, nothing)
    signatures = if progress === nothing
        [_value_signature(vals(F, R), M, kcache) for (F, R) in pairs]
    else
        observed_signatures = [
            begin
                signature = _value_signature(
                    vals(F, R), M, kcache;
                    progress=progress, coordinate=("PAIR", pair_index),
                    report_invariants=(
                        pair_index == 1 || pair_index == signature_total ||
                        pair_index % signature_cadence == 0))
                if pair_index == signature_total ||
                   pair_index % signature_cadence == 0
                    _notify_progress(
                        progress, "JOINT_GAUGE_SIGNATURE", "OBSERVED",
                        pair_index, signature_total, pair_index)
                end
                signature
            end
            for (pair_index, (F, R)) in enumerate(pairs)]
        _notify_progress(
            progress, "JOINT_GAUGE_SIGNATURE", "RETURNED",
            signature_total, signature_total, length(kcache))
        observed_signatures
    end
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
        claimed_classes, claimed_orbits, claimed_edges; progress=nothing)
    expected_fkeys, expected_rkeys =
        _scalar_parent_key_universe(
            labels, unit, Nd)
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "replayed" => ok, "checks" => checks)
    checks["complete_joint_key_universe"] =
        _declares_exact_key_universe(
            fkeys, expected_fkeys) &&
        _declares_exact_key_universe(
            rkeys, expected_rkeys) &&
        all(
            pair ->
                pair isa Tuple &&
                length(pair) == 2 &&
                _table_has_exact_key_universe(
                    pair[1], expected_fkeys) &&
                _table_has_exact_key_universe(
                    pair[2], expected_rkeys),
            pairs)
    checks["complete_joint_key_universe"] ||
        return out(false)
    fkeys = expected_fkeys
    rkeys = expected_rkeys
    classes, signatures, M, kcache, vals =
        _classify_braided(
            pairs, fkeys, rkeys, labels, unit, Nd; progress=progress)
    automorphisms = ring_automorphisms(
        labels, unit, Nd; progress=progress)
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
    edge_total = length(claimed_edges)
    edge_cadence = max(1, cld(max(edge_total, 1), 100))
    _notify_progress(
        progress, "JOINT_ORBIT_MEMBERSHIP", "STARTED",
        0, edge_total, nothing)
    for (edge_index, edge) in enumerate(claimed_edges)
        report_edge = progress !== nothing && (
            edge_index == 1 || edge_index == edge_total ||
            (edge_index - 1) % edge_cadence == 0)
        if report_edge
            _notify_progress(
                progress, "JOINT_ORBIT_MEMBERSHIP", "PROGRESS",
                edge_index - 1, edge_total, edge_index)
        end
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
            _value_signature(
                vals(Fp, Rp), M, kcache;
                progress=progress, coordinate=("EDGE", edge_index),
                report_invariants=report_edge)
        image_signature ==
            signatures[target] || begin
                all_exact = false
                break
            end
        unite(source_class, target_class)
        if edge_index == edge_total || edge_index % edge_cadence == 0
            _notify_progress(
                progress, "JOINT_ORBIT_MEMBERSHIP", "OBSERVED",
                edge_index, edge_total,
                (source_class, automorphism_index, target_class))
        end
    end
    checks["edge_partition_exhaustive"] =
        length(seen) ==
        length(classes) * length(automorphisms)
    checks["all_memberships_exact"] = all_exact
    (checks["edge_partition_exhaustive"] &&
     checks["all_memberships_exact"]) ||
        return out(false)
    _notify_progress(
        progress, "JOINT_ORBIT_MEMBERSHIP", "RETURNED",
        edge_total, edge_total, length(seen))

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
function classify_braided_orbits(pairs, fkeys, rkeys, labels, unit, Nd; progress=nothing)
    expected_fkeys, expected_rkeys =
        _scalar_parent_key_universe(
            labels, unit, Nd)
    complete_key_universe =
        _declares_exact_key_universe(
            fkeys, expected_fkeys) &&
        _declares_exact_key_universe(
            rkeys, expected_rkeys) &&
        all(
            pair ->
                pair isa Tuple &&
                length(pair) == 2 &&
                _table_has_exact_key_universe(
                    pair[1], expected_fkeys) &&
                _table_has_exact_key_universe(
                    pair[2], expected_rkeys),
            pairs)
    complete_key_universe ||
        return Dict{String,Any}(
            "certified" => false,
            "reason" =>
                "declared F/R keys or a supplied pair do not equal the complete scalar coordinate universe determined by N")
    fkeys = expected_fkeys
    rkeys = expected_rkeys
    classes, signatures, M, kcache, vals =
        _classify_braided(
            pairs, fkeys, rkeys, labels, unit, Nd; progress=progress)
    class_of = Dict{Any,Int}()
    for (ci, members) in enumerate(classes)
        class_of[signatures[first(members)]] = ci
    end
    automorphisms = ring_automorphisms(labels, unit, Nd; progress=progress)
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
    edge_total = length(classes) * length(automorphisms)
    edge_cadence = max(1, cld(edge_total, 100))
    _notify_progress(progress, "JOINT_ORBIT_PROPOSAL", "STARTED", 0, edge_total)
    for (ci, members) in enumerate(classes)
        F, R = pairs[first(members)]
        for (ai, sigma) in enumerate(automorphisms)
            edge_index = (ci - 1) * length(automorphisms) + ai
            report_edge = edge_index == 1 || edge_index == edge_total ||
                (edge_index - 1) % edge_cadence == 0
            report_edge && _notify_progress(progress, "JOINT_ORBIT_PROPOSAL",
                "PROGRESS", edge_index - 1, edge_total, (ci, ai))
            Fp = relabel_table(F, fkeys, sigma)
            Rp = relabel_r_table(R, rkeys, sigma)
            if length(Fp) != length(fkeys) || length(Rp) != length(rkeys)
                push!(missing, Dict(
                    "class" => ci, "automorphism" => ai,
                    "reason" => "relabelled F/R pair is incomplete"))
                continue
            end
            signature = _value_signature(vals(Fp, Rp), M, kcache;
                progress=progress, coordinate=("PROPOSED_EDGE", edge_index),
                report_invariants=report_edge)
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
    _notify_progress(progress, "JOINT_ORBIT_PROPOSAL", "RETURNED", edge_total, edge_total)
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
            classes, orbits, membership_edges; progress=progress) :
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

# ---- Refinement children under the exact parent stabilizer.
#
# In equivalence@v1, vertex gauge changes only the displayed trivalent bases.
# Pivotal gamma and balancing theta are scalar components indexed by simples,
# so pure gauge acts trivially and a label automorphism acts by pullback
# value'[a] = value[sigma[a]].  The relevant label subgroup is not all Aut(N):
# it is precisely the set whose relabelled parent returns to the same exact
# F-only or joint F/R gauge orbit.

function _fusion_parent_stabilizer(
        F, fkeys, labels, unit, Nd)
    expected_fkeys, _ =
        _scalar_parent_key_universe(
            labels, unit, Nd)
    (_declares_exact_key_universe(
         fkeys, expected_fkeys) &&
     _table_has_exact_key_universe(
         F, expected_fkeys)) ||
        return nothing
    fkeys = expected_fkeys
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    M = gauge_matrix(fkeys, labels, unit, Nc)
    kcache = Dict{Any,Any}()
    base = _signature(F, fkeys, M, kcache)
    automorphisms = ring_automorphisms(labels, unit, Nd)
    indices = Int[]
    for (index, sigma) in enumerate(automorphisms)
        image = relabel_table(F, fkeys, sigma)
        length(image) == length(fkeys) || continue
        _signature(image, fkeys, M, kcache) == base &&
            push!(indices, index)
    end
    (
        automorphisms = automorphisms,
        stabilizer_indices = indices)
end

function _braided_parent_stabilizer(
        F, R, fkeys, rkeys, labels, unit, Nd)
    expected_fkeys, expected_rkeys =
        _scalar_parent_key_universe(
            labels, unit, Nd)
    (_declares_exact_key_universe(
         fkeys, expected_fkeys) &&
     _declares_exact_key_universe(
         rkeys, expected_rkeys) &&
     _table_has_exact_key_universe(
         F, expected_fkeys) &&
     _table_has_exact_key_universe(
         R, expected_rkeys)) ||
        return nothing
    fkeys = expected_fkeys
    rkeys = expected_rkeys
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    M = joint_gauge_matrix(
        fkeys, rkeys, labels, unit, Nc)
    QQBAR = Nemo.QQBarField()
    values(F0, R0) = vcat(
        Nemo.QQBarFieldElem[
            get(F0, key, QQBAR(0)) for key in fkeys],
        Nemo.QQBarFieldElem[
            get(R0, key, QQBAR(0)) for key in rkeys])
    kcache = Dict{Any,Any}()
    base = _value_signature(values(F, R), M, kcache)
    automorphisms = ring_automorphisms(labels, unit, Nd)
    indices = Int[]
    for (index, sigma) in enumerate(automorphisms)
        Fimage = relabel_table(F, fkeys, sigma)
        Rimage = relabel_r_table(R, rkeys, sigma)
        (length(Fimage) == length(fkeys) &&
         length(Rimage) == length(rkeys)) || continue
        _value_signature(
            values(Fimage, Rimage), M, kcache) == base &&
            push!(indices, index)
    end
    (
        automorphisms = automorphisms,
        stabilizer_indices = indices)
end

_label_action_signature(sigma, labels) =
    Tuple(sigma[a] for a in labels)

function _stabilizer_action_signatures(stabilizer, labels)
    sort!(
        [
            _label_action_signature(
                stabilizer.automorphisms[index], labels)
            for index in stabilizer.stabilizer_indices
        ])
end

function _exact_permutation_subgroup(signatures, labels)
    isempty(signatures) && return false
    length(Set(signatures)) == length(signatures) ||
        return false
    label_index = Dict(a => i for (i, a) in enumerate(labels))
    declared = Set(signatures)
    identity = Tuple(labels)
    identity in declared || return false
    for sigma in signatures
        length(sigma) == length(labels) ||
            return false
        Set(sigma) == Set(labels) || return false
        inverse_found = false
        for tau in signatures
            product = Tuple(
                sigma[label_index[tau[i]]]
                for i in eachindex(labels))
            product in declared || return false
            if product == identity
                reverse_product = Tuple(
                    tau[label_index[sigma[i]]]
                    for i in eachindex(labels))
                reverse_product == identity &&
                    (inverse_found = true)
            end
        end
        inverse_found || return false
    end
    true
end

function _refinement_stabilizer_forgetful_data(
        F, R, fkeys, rkeys, labels, unit, Nd)
    fusion =
        _fusion_parent_stabilizer(
            F, fkeys, labels, unit, Nd)
    fusion === nothing &&
        return (
            ok = false,
            reason = "fusion parent F table is incomplete")
    braided =
        _braided_parent_stabilizer(
            F, R, fkeys, rkeys, labels, unit, Nd)
    braided === nothing &&
        return (
            ok = false,
            reason = "braided parent F/R table is incomplete")

    fusion_actions =
        _stabilizer_action_signatures(fusion, labels)
    braided_actions =
        _stabilizer_action_signatures(braided, labels)
    fusion_group =
        _exact_permutation_subgroup(
            fusion_actions, labels)
    braided_group =
        _exact_permutation_subgroup(
            braided_actions, labels)
    fusion_set = Set(fusion_actions)
    missing = [
        action for action in braided_actions
        if !(action in fusion_set)]
    edges = [
        Dict{String,Any}(
            "braided_label_action" => collect(action),
            "fusion_label_action" => collect(action))
        for action in braided_actions
        if action in fusion_set]
    (
        ok =
            fusion_group && braided_group &&
            isempty(missing),
        reason =
            fusion_group && braided_group ?
                (isempty(missing) ? "" :
                 "a joint F/R stabilizer action is absent from the F stabilizer") :
                "an exact parent stabilizer failed the permutation-subgroup replay",
        fusion = fusion,
        braided = braided,
        fusion_actions = fusion_actions,
        braided_actions = braided_actions,
        fusion_group = fusion_group,
        braided_group = braided_group,
        missing = missing,
        edges = edges)
end

"""Independently replay the scalar refinement forgetful map on exact label actions.

For a fixed scalar `(N,F,R)` parent, forgetting `R` must send every exact
joint-F/R parent-stabilizer action to the identical label action in the
F-parent stabilizer.  The replay recomputes both stabilizers from the supplied
parent data; integer array indices are diagnostic only and are never the
mathematical map.
"""
function replay_refinement_stabilizer_forgetful_map(
        F, R, fkeys, rkeys, labels, unit, Nd,
        claimed_fusion_actions,
        claimed_braided_actions,
        claimed_edges)
    data =
        _refinement_stabilizer_forgetful_data(
            F, R, fkeys, rkeys, labels, unit, Nd)
    checks = Dict{String,Any}(
        "parent_tables_complete" => data.ok ||
            hasproperty(data, :fusion))
    hasproperty(data, :fusion) ||
        return Dict{String,Any}(
            "replayed" => false,
            "checks" => checks,
            "reason" => data.reason)
    expected_fusion =
        [collect(action) for action in data.fusion_actions]
    expected_braided =
        [collect(action) for action in data.braided_actions]
    checks["fusion_stabilizer_is_exact_subgroup"] =
        data.fusion_group
    checks["braided_stabilizer_is_exact_subgroup"] =
        data.braided_group
    checks["binding_fusion_label_actions"] =
        claimed_fusion_actions == expected_fusion
    checks["binding_braided_label_actions"] =
        claimed_braided_actions == expected_braided
    checks["binding_complete_forgetful_edges"] =
        claimed_edges == data.edges
    checks["joint_stabilizer_included_in_fusion_stabilizer"] =
        isempty(data.missing)
    replayed = all(values(checks))
    Dict{String,Any}(
        "replayed" => replayed,
        "checks" => checks,
        "reason" => replayed ? "" : data.reason)
end

"""Classify and replay the scalar stabilizer map induced by forgetting `R`.

This is proposal-only evidence relative to supplied exact parent data.  It
does not verify the parent pentagon or hexagons and cannot mint a child,
lineage edge, or product row.
"""
function classify_refinement_stabilizer_forgetful_map(
        F, R, fkeys, rkeys, labels, unit, Nd)
    data =
        _refinement_stabilizer_forgetful_data(
            F, R, fkeys, rkeys, labels, unit, Nd)
    hasproperty(data, :fusion) ||
        return Dict{String,Any}(
            "certified" => false,
            "reason" => data.reason,
            "product_authority" => false)
    fusion_actions =
        [collect(action) for action in data.fusion_actions]
    braided_actions =
        [collect(action) for action in data.braided_actions]
    replay =
        replay_refinement_stabilizer_forgetful_map(
            F, R, fkeys, rkeys, labels, unit, Nd,
            fusion_actions, braided_actions, data.edges)
    Dict{String,Any}(
        "certified" =>
            data.ok && get(replay, "replayed", false),
        "method" =>
            "exact inclusion of joint-F/R stabilizer label actions into the F stabilizer",
        "equivalence_profiles" => Dict(
            "fusion_parent" => "equivalence@v1",
            "braided_parent" => JOINT_GAUGE_RULESET),
        "authority_scope" =>
            "proposal_only_relative_to_supplied_parent_data",
        "product_authority" => false,
        "fusion_stabilizer_automorphism_indices" =>
            data.fusion.stabilizer_indices,
        "braided_stabilizer_automorphism_indices" =>
            data.braided.stabilizer_indices,
        "fusion_stabilizer_label_actions" =>
            fusion_actions,
        "braided_stabilizer_label_actions" =>
            braided_actions,
        "forgetful_membership_witnesses" =>
            data.edges,
        "missing_fusion_images" =>
            [collect(action) for action in data.missing],
        "forgetful_replay" => replay,
        "reason" => data.ok ? "" : data.reason)
end

function _validate_refinement_vectors(children, labels)
    QQBarType = Nemo.QQBarFieldElem
    children isa AbstractVector || return false
    signatures = Tuple[]
    for child in children
        child isa AbstractDict || return false
        Set(keys(child)) == Set(labels) || return false
        all(v -> v isa QQBarType, values(child)) ||
            return false
        any(iszero(child[a]) for a in labels) &&
            return false
        push!(
            signatures,
            Tuple(child[a] for a in labels))
    end
    length(Set(signatures)) == length(signatures) ||
        return false
    true
end

_relabel_refinement(child, labels, sigma) =
    Dict(a => child[sigma[a]] for a in labels)

function _refinement_orbit_edges(
        children, labels, stabilizer)
    _validate_refinement_vectors(children, labels) ||
        return (
            orbits = Vector{Vector{Int}}(),
            edges = Dict{String,Any}[],
            missing = Any[])
    signatures = Dict(
        Tuple(child[a] for a in labels) => i
        for (i, child) in enumerate(children))
    parent = collect(eachindex(children))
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
    edges = Dict{String,Any}[]
    missing = Any[]
    for (source, child) in enumerate(children)
        for automorphism_index in
                stabilizer.stabilizer_indices
            sigma =
                stabilizer.automorphisms[
                    automorphism_index]
            image =
                _relabel_refinement(
                    child, labels, sigma)
            target = get(
                signatures,
                Tuple(image[a] for a in labels), 0)
            if target == 0
                push!(
                    missing,
                    Dict{String,Any}(
                        "source" => source,
                        "automorphism" =>
                            automorphism_index,
                        "reason" =>
                            "parent-stabilizer image is absent"))
                continue
            end
            push!(
                edges,
                Dict{String,Any}(
                    "source" => source,
                    "automorphism" =>
                        automorphism_index,
                    "target" => target))
            unite(source, target)
        end
    end
    byroot = Dict{Int,Vector{Int}}()
    for i in eachindex(children)
        push!(get!(byroot, root(i), Int[]), i)
    end
    (
        orbits =
            sort!(collect(values(byroot)); by = minimum),
        edges = edges,
        missing = missing)
end

function _replay_refinement_orbits(
        children, labels, stabilizer,
        claimed_stabilizer_indices,
        claimed_orbits, claimed_edges)
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "replayed" => ok, "checks" => checks)
    checks["input_vectors_exact_and_distinct"] =
        _validate_refinement_vectors(children, labels)
    checks["binding_parent_stabilizer"] =
        stabilizer.stabilizer_indices ==
        claimed_stabilizer_indices
    (checks["input_vectors_exact_and_distinct"] &&
     checks["binding_parent_stabilizer"]) ||
        return out(false)

    expected_edge_count =
        length(children) *
        length(stabilizer.stabilizer_indices)
    checks["binding_edge_cardinality"] =
        length(claimed_edges) == expected_edge_count
    checks["binding_edge_cardinality"] ||
        return out(false)
    signatures = Dict(
        Tuple(child[a] for a in labels) => i
        for (i, child) in enumerate(children))
    seen = Set{Tuple{Int,Int}}()
    parent = collect(eachindex(children))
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
    exact = true
    for edge in claimed_edges
        parsed = try
            (
                source = Int(get(edge, "source", 0)),
                automorphism =
                    Int(get(edge, "automorphism", 0)),
                target = Int(get(edge, "target", 0)))
        catch
            nothing
        end
        if parsed === nothing ||
           !(parsed.source in eachindex(children)) ||
           !(parsed.target in eachindex(children)) ||
           !(parsed.automorphism in
             stabilizer.stabilizer_indices) ||
           ((parsed.source, parsed.automorphism) in seen)
            exact = false
            break
        end
        push!(
            seen,
            (parsed.source, parsed.automorphism))
        sigma =
            stabilizer.automorphisms[
                parsed.automorphism]
        image =
            _relabel_refinement(
                children[parsed.source], labels, sigma)
        target = get(
            signatures,
            Tuple(image[a] for a in labels), 0)
        if target != parsed.target
            exact = false
            break
        end
        unite(parsed.source, parsed.target)
    end
    checks["edge_partition_exhaustive"] =
        length(seen) == expected_edge_count
    checks["all_memberships_exact"] = exact
    (checks["edge_partition_exhaustive"] &&
     checks["all_memberships_exact"]) ||
        return out(false)
    byroot = Dict{Int,Vector{Int}}()
    for i in eachindex(children)
        push!(get!(byroot, root(i), Int[]), i)
    end
    replayed_orbits =
        sort!(collect(values(byroot)); by = minimum)
    checks["binding_orbits"] =
        replayed_orbits == claimed_orbits
    out(checks["binding_orbits"])
end

function _classify_refinement_orbits(
        children, labels, stabilizer, replayer)
    _validate_refinement_vectors(children, labels) ||
        return Dict{String,Any}(
            "certified" => false,
            "reason" =>
                "refinement vectors are malformed or duplicated")
    orbit_data =
        _refinement_orbit_edges(
            children, labels, stabilizer)
    replay = isempty(orbit_data.missing) ?
        replayer(
            stabilizer.stabilizer_indices,
            orbit_data.orbits,
            orbit_data.edges) :
        Dict{String,Any}(
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "missing_images" =>
                    length(orbit_data.missing)))
    Dict{String,Any}(
        "certified" =>
            isempty(orbit_data.missing) &&
            get(replay, "replayed", false),
        "method" =>
            "exact parent stabilizer acting on complete label-scalar refinements",
        "ring_automorphism_count" =>
            length(stabilizer.automorphisms),
        "parent_stabilizer_automorphism_indices" =>
            stabilizer.stabilizer_indices,
        "parent_stabilizer_automorphisms" => [
            [
                stabilizer.automorphisms[i][a]
                for a in labels]
            for i in stabilizer.stabilizer_indices],
        "orbits" => orbit_data.orbits,
        "missing_images" => orbit_data.missing,
        "membership_witnesses" => orbit_data.edges,
        "membership_replay" => replay)
end

"""Quotient pivotal raw children by a scalar F parent's exact stabilizer."""
function classify_fusion_refinement_orbits(
        F, fkeys, labels, unit, Nd, children)
    stabilizer =
        _fusion_parent_stabilizer(
            F, fkeys, labels, unit, Nd)
    stabilizer === nothing &&
        return Dict{String,Any}(
            "certified" => false,
            "reason" => "fusion parent F table is incomplete")
    _classify_refinement_orbits(
        children, labels, stabilizer,
        (indices, orbits, edges) ->
            replay_fusion_refinement_orbits(
                F, fkeys, labels, unit, Nd,
                children, indices, orbits, edges))
end

"""Quotient balanced raw children by a scalar F/R parent's exact stabilizer."""
function classify_braided_refinement_orbits(
        F, R, fkeys, rkeys, labels, unit, Nd, children)
    stabilizer =
        _braided_parent_stabilizer(
            F, R, fkeys, rkeys, labels, unit, Nd)
    stabilizer === nothing &&
        return Dict{String,Any}(
            "certified" => false,
            "reason" => "braided parent F/R table is incomplete")
    _classify_refinement_orbits(
        children, labels, stabilizer,
        (indices, orbits, edges) ->
            replay_braided_refinement_orbits(
                F, R, fkeys, rkeys, labels, unit, Nd,
                children, indices, orbits, edges))
end

function replay_fusion_refinement_orbits(
        F, fkeys, labels, unit, Nd, children,
        claimed_stabilizer_indices,
        claimed_orbits, claimed_edges)
    stabilizer =
        _fusion_parent_stabilizer(
            F, fkeys, labels, unit, Nd)
    stabilizer === nothing &&
        return Dict{String,Any}(
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "parent_complete" => false))
    _replay_refinement_orbits(
        children, labels, stabilizer,
        claimed_stabilizer_indices,
        claimed_orbits, claimed_edges)
end

function replay_braided_refinement_orbits(
        F, R, fkeys, rkeys, labels, unit, Nd,
        children, claimed_stabilizer_indices,
        claimed_orbits, claimed_edges)
    stabilizer =
        _braided_parent_stabilizer(
            F, R, fkeys, rkeys, labels, unit, Nd)
    stabilizer === nothing &&
        return Dict{String,Any}(
            "replayed" => false,
            "checks" => Dict{String,Any}(
                "parent_complete" => false))
    _replay_refinement_orbits(
        children, labels, stabilizer,
        claimed_stabilizer_indices,
        claimed_orbits, claimed_edges)
end

function _parse_raw_refinement_lineage_pairing(
        claimed_pairs, balanced_count, pivotal_count)
    claimed_pairs isa AbstractVector ||
        return (
            nothing,
            "raw lineage witnesses are not an array")
    length(claimed_pairs) == balanced_count ||
        return (
            nothing,
            "raw lineage witness cardinality does not cover every balanced child")
    mapping = zeros(Int, balanced_count)
    seen_balanced = Set{Int}()
    seen_pivotal = Set{Int}()
    for pair in claimed_pairs
        pair isa AbstractDict ||
            return (
                nothing,
                "a raw lineage witness is not a dictionary")
        parsed = try
            (
                balanced =
                    Int(get(pair, "balanced_child", 0)),
                pivotal =
                    Int(get(
                        pair,
                        "induced_pivotal_child", 0)))
        catch
            nothing
        end
        if parsed === nothing ||
           !(parsed.balanced in 1:balanced_count) ||
           !(parsed.pivotal in 1:pivotal_count) ||
           parsed.balanced in seen_balanced ||
           parsed.pivotal in seen_pivotal
            return (
                nothing,
                "raw lineage witnesses are not a bijection of the two exact child sets")
        end
        push!(seen_balanced, parsed.balanced)
        push!(seen_pivotal, parsed.pivotal)
        mapping[parsed.balanced] = parsed.pivotal
    end
    (length(seen_balanced) == balanced_count &&
     length(seen_pivotal) == pivotal_count) ||
        return (
            nothing,
            "raw lineage witnesses do not cover both exact child sets")
    mapping, ""
end

function _refinement_lineage_orbit_data(
        F, R, fkeys, rkeys, labels, unit, Nd,
        balanced_children, pivotal_children,
        raw_lineage_pairs)
    (_validate_refinement_vectors(
         balanced_children, labels) &&
     _validate_refinement_vectors(
         pivotal_children, labels)) ||
        return (
            ok = false,
            reason =
                "a refinement child set is malformed or duplicated")
    mapping, pairing_error =
        _parse_raw_refinement_lineage_pairing(
            raw_lineage_pairs,
            length(balanced_children),
            length(pivotal_children))
    mapping === nothing &&
        return (
            ok = false,
            reason = pairing_error)

    balanced_quotient =
        classify_braided_refinement_orbits(
            F, R, fkeys, rkeys, labels, unit, Nd,
            balanced_children)
    get(balanced_quotient, "certified", false) ||
        return (
            ok = false,
            reason =
                "balanced-child parent-stabilizer quotient did not certify")
    pivotal_quotient =
        classify_fusion_refinement_orbits(
            F, fkeys, labels, unit, Nd,
            pivotal_children)
    get(pivotal_quotient, "certified", false) ||
        return (
            ok = false,
            reason =
                "pivotal-child parent-stabilizer quotient did not certify")
    forgetful =
        classify_refinement_stabilizer_forgetful_map(
            F, R, fkeys, rkeys, labels, unit, Nd)
    get(forgetful, "certified", false) ||
        return (
            ok = false,
            reason =
                "parent-stabilizer forgetful map did not certify")

    balanced_signatures = Dict(
        Tuple(child[a] for a in labels) => index
        for (index, child) in
            enumerate(balanced_children))
    pivotal_signatures = Dict(
        Tuple(child[a] for a in labels) => index
        for (index, child) in
            enumerate(pivotal_children))
    action_edges = Dict{String,Any}[]
    for action_values in
            forgetful[
                "braided_stabilizer_label_actions"]
        sigma = Dict(
            labels[i] => action_values[i]
            for i in eachindex(labels))
        for source in eachindex(balanced_children)
            balanced_image = Dict(
                a => balanced_children[source][sigma[a]]
                for a in labels)
            balanced_target = get(
                balanced_signatures,
                Tuple(balanced_image[a] for a in labels),
                0)
            balanced_target != 0 ||
                return (
                    ok = false,
                    reason =
                        "a verified braided-stabilizer action has no balanced-child target")

            pivotal_source = mapping[source]
            pivotal_image = Dict(
                a => pivotal_children[pivotal_source][sigma[a]]
                for a in labels)
            pivotal_target = get(
                pivotal_signatures,
                Tuple(pivotal_image[a] for a in labels),
                0)
            pivotal_target != 0 ||
                return (
                    ok = false,
                    reason =
                        "the included fusion-stabilizer action has no pivotal-child target")
            mapping[balanced_target] == pivotal_target ||
                return (
                    ok = false,
                    reason =
                        "the raw balanced-to-pivotal pairing is not stabilizer-equivariant")
            push!(
                action_edges,
                Dict{String,Any}(
                    "action" => copy(action_values),
                    "source_balanced_child" => source,
                    "target_balanced_child" =>
                        balanced_target,
                    "source_induced_pivotal_child" =>
                        pivotal_source,
                    "target_induced_pivotal_child" =>
                        pivotal_target))
        end
    end

    balanced_orbit_of =
        zeros(Int, length(balanced_children))
    for (orbit_index, members) in
            enumerate(balanced_quotient["orbits"])
        for member in members
            balanced_orbit_of[member] = orbit_index
        end
    end
    pivotal_orbit_of =
        zeros(Int, length(pivotal_children))
    for (orbit_index, members) in
            enumerate(pivotal_quotient["orbits"])
        for member in members
            pivotal_orbit_of[member] = orbit_index
        end
    end
    all(>(0), balanced_orbit_of) &&
        all(>(0), pivotal_orbit_of) ||
        return (
            ok = false,
            reason =
                "a quotient omitted an exact raw child")

    orbit_edges = Dict{String,Any}[]
    for (balanced_orbit, members) in
            enumerate(balanced_quotient["orbits"])
        targets = unique([
            pivotal_orbit_of[mapping[member]]
            for member in members])
        length(targets) == 1 ||
            return (
                ok = false,
                reason =
                    "raw lineage does not descend to a single pivotal orbit")
        push!(
            orbit_edges,
            Dict{String,Any}(
                "balanced_child_orbit" =>
                    balanced_orbit,
                "induced_pivotal_child_orbit" =>
                    only(targets),
                "raw_lineage_members" => [
                    Dict{String,Any}(
                        "balanced_child" => member,
                        "induced_pivotal_child" =>
                            mapping[member])
                    for member in members]))
    end
    (
        ok = true,
        reason = "",
        mapping = mapping,
        balanced_quotient = balanced_quotient,
        pivotal_quotient = pivotal_quotient,
        forgetful = forgetful,
        action_edges = action_edges,
        orbit_edges = orbit_edges)
end

"""Replay descent of exact raw Drinfeld lineages to parent-stabilizer orbits.

The raw lineage pairs must come from the convention-locked refinement
verifier.  This function independently recomputes both exact quotients and the
forgetful stabilizer inclusion, then checks every action square and orbit
target.  It does not derive Drinfeld coordinates or prove raw-child
completeness itself.
"""
function replay_refinement_lineage_orbit_map(
        F, R, fkeys, rkeys, labels, unit, Nd,
        balanced_children, pivotal_children,
        raw_lineage_pairs,
        claimed_action_edges,
        claimed_orbit_edges)
    data =
        _refinement_lineage_orbit_data(
            F, R, fkeys, rkeys, labels, unit, Nd,
            balanced_children, pivotal_children,
            raw_lineage_pairs)
    checks = Dict{String,Any}(
        "exact_quotients_and_forgetful_map" => data.ok)
    data.ok ||
        return Dict{String,Any}(
            "replayed" => false,
            "checks" => checks,
            "reason" => data.reason)
    checks["binding_complete_action_edges"] =
        claimed_action_edges == data.action_edges
    checks["binding_orbit_lineage_edges"] =
        claimed_orbit_edges == data.orbit_edges
    Dict{String,Any}(
        "replayed" => all(values(checks)),
        "checks" => checks,
        "reason" =>
            all(values(checks)) ? "" :
            "claimed lineage-orbit evidence differs from exact replay")
end

"""Descend a verifier-derived scalar Drinfeld lineage to exact child orbits.

This proposal-only compositor does not trust an orbit index supplied by the
caller: it recomputes the F and F/R stabilizers, all raw orbit memberships,
the forgetful inclusion, and every commuting action edge.  Product admission
still requires persistent exact parent/child identities and an artifact that
binds this quotient evidence to the verifier's complete raw-lineage proof.
"""
function classify_refinement_lineage_orbit_map(
        F, R, fkeys, rkeys, labels, unit, Nd,
        balanced_children, pivotal_children,
        raw_lineage_pairs)
    data =
        _refinement_lineage_orbit_data(
            F, R, fkeys, rkeys, labels, unit, Nd,
            balanced_children, pivotal_children,
            raw_lineage_pairs)
    data.ok ||
        return Dict{String,Any}(
            "certified" => false,
            "reason" => data.reason,
            "product_authority" => false)
    replay =
        replay_refinement_lineage_orbit_map(
            F, R, fkeys, rkeys, labels, unit, Nd,
            balanced_children, pivotal_children,
            raw_lineage_pairs,
            data.action_edges, data.orbit_edges)
    Dict{String,Any}(
        "certified" =>
            get(replay, "replayed", false),
        "method" =>
            "exact stabilizer-equivariant descent of verifier-derived raw Drinfeld lineages",
        "authority_scope" =>
            "proposal_only_relative_to_supplied_parent_data_and_raw_lineage_pairs",
        "raw_child_completeness_verified_here" =>
            false,
        "drinfeld_coordinates_derived_here" =>
            false,
        "product_authority" => false,
        "balanced_child_orbits" =>
            data.balanced_quotient["orbits"],
        "induced_pivotal_child_orbits" =>
            data.pivotal_quotient["orbits"],
        "complete_action_lineage_witnesses" =>
            data.action_edges,
        "orbit_lineage_witnesses" =>
            data.orbit_edges,
        "lineage_orbit_replay" => replay)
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
