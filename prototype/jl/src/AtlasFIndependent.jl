"""Independent exact replay of one complete matrix associator presentation.

This module intentionally does not import ``Verify.jl``.  It reconstructs the
matrix-coordinate universe, strict-unit closure, rigidity bubbles,
associator blocks, and every multiplicity-contracted pentagon directly from a
canonical ``spec@v3`` transport document.  It shares only Nemo's exact
algebraic-number substrate and the accepted root-index language.

The caller separately proves the bound N parent.  This checker therefore
establishes the local F-extension predicates only; it computes no gauge
quotient, equivalence class, census, or semantic category identity.
"""
module AtlasFIndependent

# scientific-ref: ENO_algebraic_number_field_model@arxiv_math_0203060v11
include(joinpath(@__DIR__, "Exact.jl"))
using .Exact
import JSON
import Nemo

const QQB = Nemo.QQBarField()


function _integer(value, label)
    value isa Integer && !(value isa Bool) ||
        error("$label must be an integer")
    try
        Int(value)
    catch
        error("$label is outside this replay's addressable range")
    end
end


function _algnum(value)
    value isa AbstractDict ||
        error("exact algebraic value must be an object")
    fields = Set(String.(keys(value)))
    if fields == Set(["rat"])
        pair = value["rat"]
        pair isa AbstractVector && length(pair) == 2 ||
            error("exact rational value is malformed")
        numerator = BigInt(pair[1])
        denominator = BigInt(pair[2])
        denominator > 0 ||
            error("exact rational denominator must be positive")
        gcd(abs(numerator), denominator) == 1 ||
            error("exact rational value must be reduced")
        return QQB(Nemo.QQ(numerator, denominator))
    end
    fields == Set(["coeffs", "root_order", "root_index"]) ||
        error("unsupported exact algebraic value fields")
    coefficients = BigInt.(value["coeffs"])
    root_index = value["root_index"]
    root_index isa Integer && !(root_index isa Bool) ||
        error("exact root index must be an integer")
    Exact.qqbar_from_root_index(
        coefficients, String(value["root_order"]), BigInt(root_index))
end


_load(path) = _load(JSON.parsefile(path))

function _load(document::AbstractDict)
    get(document, "schema", nothing) == "spec@v3" ||
        error("independent F replay requires spec@v3")
    get(document, "indexing", nothing) == "multiplicity@v2" ||
        error("independent F replay requires multiplicity@v2")
    isempty(get(document, "unrecognised", Any[])) ||
        error("independent F replay rejects unrecognised values")
    labels = String.(document["labels"])
    !isempty(labels) && length(Set(labels)) == length(labels) ||
        error("invalid simple-label universe")
    unit = String(document["unit"])
    unit in labels || error("tensor unit is outside the label universe")

    multiplicities = Dict{NTuple{3,String},Int}()
    for row in document["N"]
        row isa AbstractVector && length(row) == 4 ||
            error("fusion row must have four fields")
        key = (String(row[1]), String(row[2]), String(row[3]))
        all(label -> label in labels, key) ||
            error("fusion row uses an unknown label")
        haskey(multiplicities, key) &&
            error("duplicate fusion coordinate")
        value = _integer(row[4], "fusion multiplicity")
        value >= 0 || error("fusion multiplicity is negative")
        multiplicities[key] = value
    end
    Nv(a, b, c) = get(multiplicities, (a, b, c), 0)

    blocks = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},Nemo.QQBarFieldElem}}()
    for (raw_key, raw_value) in document["F"]
        parts = String.(split(String(raw_key), "|"))
        length(parts) == 10 || error("F key does not have ten segments")
        all(label -> label in labels, parts[1:6]) ||
            error("F key uses an unknown label")
        base = NTuple{6,String}(parts[1:6])
        index = NTuple{4,Int}(
            _integer(parse(BigInt, item), "multiplicity index")
            for item in parts[7:10])
        a, b, c, d, e, f = base
        alpha, beta, gamma, delta = index
        (1 <= alpha <= Nv(a, b, e) &&
         1 <= beta <= Nv(e, c, d) &&
         1 <= gamma <= Nv(b, c, f) &&
         1 <= delta <= Nv(a, f, d)) ||
            error("F key has an out-of-range multiplicity index")
        block = get!(blocks, base) do
            Dict{NTuple{4,Int},Nemo.QQBarFieldElem}()
        end
        haskey(block, index) && error("duplicate logical F coordinate")
        block[index] = _algnum(raw_value)
    end
    return labels, unit, multiplicities, blocks
end


function _notify_progress(progress, phase, state, completed, total, coordinate)
    progress === nothing && return nothing
    try
        progress((
            phase=String(phase),
            state=String(state),
            completed=Int(completed),
            total=Int(total),
            coordinate=coordinate,
        ))
    catch
        nothing
    end
    nothing
end


function verify(path; progress=nothing)
    loaded = try
        _load(path)
    catch failure
        return (
            :UNRESOLVED,
            "independent exact replay could not reconstruct its transport: " *
            sprint(showerror, failure))
    end
    _verify_loaded(loaded; progress=progress)
end


function _verify_loaded(loaded; progress=nothing)
    labels, unit, multiplicities, blocks = loaded
    Nv(a, b, c) = get(multiplicities, (a, b, c), 0)
    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 && Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 && Nv(a, f, d) > 0
    zero_value = QQB(0)
    one_value = QQB(1)

    function Fvalue(a, b, c, d, e, f, alpha, beta, gamma, delta)
        allowed(a, b, c, d, e, f) || return zero_value
        a == unit &&
            return e == b && f == d && beta == gamma ?
                one_value : zero_value
        b == unit &&
            return e == a && f == c && beta == delta ?
                one_value : zero_value
        c == unit &&
            return e == d && f == b && alpha == delta ?
                one_value : zero_value
        block = get(blocks, (a, b, c, d, e, f), nothing)
        block === nothing && return zero_value
        get(block, (alpha, beta, gamma, delta), zero_value)
    end

    # Fvalue reconstructs the convention-fixed strict-unit closure.  Before
    # using that projection, compare every redundant coordinate supplied by
    # the frozen transport with the exact value it states.  Otherwise a
    # contradictory unit-block entry (including an off-diagonal entry whose
    # canonical value is zero) would be silently replaced and this replay
    # would prove a different presentation from the one it received.
    for ((a, b, c, d, e, f), block) in blocks
        for ((alpha, beta, gamma, delta), value) in block
            expected =
                !allowed(a, b, c, d, e, f) ? zero_value :
                a == unit ?
                    (e == b && f == d && beta == gamma ?
                        one_value : zero_value) :
                b == unit ?
                    (e == a && f == c && beta == delta ?
                        one_value : zero_value) :
                c == unit ?
                    (e == d && f == b && alpha == delta ?
                        one_value : zero_value) : nothing
            expected === nothing && continue
            value == expected ||
                return (
                    :INPUT_INVALID,
                    "explicit strict-unit or forbidden F coordinate " *
                    "contradicts the canonical closure")
        end
    end

    nonunit = [label for label in labels if label != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels,
        e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        block = get(blocks, (a, b, c, d, e, f), nothing)
        block === nothing &&
            return (:INPUT_INCOMPLETE, "independent replay found a missing F block")
        for alpha in 1:Nv(a, b, e), beta in 1:Nv(e, c, d),
            gamma in 1:Nv(b, c, f), delta in 1:Nv(a, f, d)
            haskey(block, (alpha, beta, gamma, delta)) ||
                return (
                    :INPUT_INCOMPLETE,
                    "independent replay found a missing F matrix entry")
        end
    end

    # The simple-dual pairing is already a based-ring predicate.  Rechecking
    # the unique unit channel here makes the exact F-bubble obligation local
    # and explicit rather than inheriting it from producer metadata.
    for a in nonunit
        duals = [b for b in labels if Nv(a, b, unit) == 1]
        length(duals) == 1 ||
            return (:DISPROVED, "rigidity: no unique simple dual")
        dual = only(duals)
        iszero(Fvalue(
            a, dual, a, a, unit, unit, 1, 1, 1, 1)) &&
            return (:DISPROVED, "rigidity: zero duality bubble")
    end

    invertibility_total = length(labels)^4
    invertibility_completed = 0
    invertibility_cadence = max(1, cld(invertibility_total, 100))
    _notify_progress(
        progress, "FUSION_MATRIX_INVERTIBILITY", "STARTED",
        0, invertibility_total, nothing)
    for a in labels, b in labels, c in labels, d in labels
        rows = [
            (e, alpha, beta)
            for e in labels
            for alpha in 1:Nv(a, b, e)
            for beta in 1:Nv(e, c, d)]
        columns = [
            (f, gamma, delta)
            for f in labels
            for gamma in 1:Nv(b, c, f)
            for delta in 1:Nv(a, f, d)]
        length(rows) == length(columns) ||
            return (:DISPROVED, "associator path spaces have unequal dimensions")
        if !isempty(rows)
            block = Nemo.matrix(
                QQB,
                [Fvalue(
                     a, b, c, d,
                     row[1], column[1],
                     row[2], row[3], column[2], column[3])
                 for row in rows, column in columns])
            iszero(Nemo.det(block)) &&
                return (:DISPROVED, "associator matrix is singular")
        end
        invertibility_completed += 1
        if (invertibility_completed < invertibility_total &&
                invertibility_completed % invertibility_cadence == 0)
            _notify_progress(
                progress, "FUSION_MATRIX_INVERTIBILITY", "OBSERVED",
                invertibility_completed, invertibility_total,
                (a, b, c, d))
        end
    end
    _notify_progress(
        progress, "FUSION_MATRIX_INVERTIBILITY", "RETURNED",
        invertibility_total, invertibility_total, nothing)

    # Independent enumeration of all external path indices.  No support
    # pruning, sampled equation set, or configured bound changes this domain.
    # scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
    pentagon_total = length(labels)^5
    pentagon_completed = 0
    pentagon_cadence = max(1, cld(pentagon_total, 100))
    _notify_progress(
        progress, "FUSION_PENTAGON", "STARTED",
        0, pentagon_total, nothing)
    for a in labels, b in labels, c in labels, d in labels, total in labels
        for f in labels, g in labels, k in labels, l in labels
            Nv(a, b, f) > 0 || continue
            Nv(g, d, total) > 0 || continue
            Nv(a, k, total) > 0 || continue
            Nv(c, d, l) > 0 || continue
            for m1 in 1:Nv(a, b, f), m2 in 1:Nv(f, c, g),
                m3 in 1:Nv(g, d, total), n1 in 1:Nv(c, d, l),
                r1 in 1:Nv(b, l, k), r2 in 1:Nv(a, k, total)
                left = zero_value
                for n2 in 1:Nv(f, l, total)
                    left += Fvalue(
                        f, c, d, total, g, l,
                        m2, m3, n1, n2) *
                        Fvalue(
                            a, b, l, total, f, k,
                            m1, n2, r1, r2)
                end
                right = zero_value
                for h in labels
                    for s1 in 1:Nv(b, c, h),
                        s2 in 1:Nv(a, h, g),
                        t1 in 1:Nv(h, d, k)
                        right += Fvalue(
                            a, b, c, g, f, h,
                            m1, m2, s1, s2) *
                            Fvalue(
                                a, h, d, total, g, k,
                                s2, m3, t1, r2) *
                            Fvalue(
                                b, c, d, k, h, l,
                                s1, t1, n1, r1)
                    end
                end
                left == right ||
                    return (:DISPROVED, "matrix pentagon residue is nonzero")
            end
        end
        pentagon_completed += 1
        if (pentagon_completed < pentagon_total &&
                pentagon_completed % pentagon_cadence == 0)
            _notify_progress(
                progress, "FUSION_PENTAGON", "OBSERVED",
                pentagon_completed, pentagon_total,
                (a, b, c, d, total))
        end
    end
    _notify_progress(
        progress, "FUSION_PENTAGON", "RETURNED",
        pentagon_total, pentagon_total, nothing)
    return (
        :PROVED,
        "complete strict-unit matrix associators are invertible and rigid; " *
        "every multiplicity-contracted pentagon holds")
end

end
