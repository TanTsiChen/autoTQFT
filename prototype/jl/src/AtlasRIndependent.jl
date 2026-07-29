"""Independent exact replay of one complete matrix braiding presentation.

This module does not import ``Verify.jl``.  It first invokes the separately
implemented complete F replay, then reconstructs every R block, checks exact
invertibility, and evaluates both hexagons entry by entry in the declared
source-row/target-column convention.  It computes no joint quotient,
equivalence class, modularity, ribbon structure, census, or semantic identity.
"""
module AtlasRIndependent

include(joinpath(@__DIR__, "AtlasFIndependent.jl"))
include(joinpath(@__DIR__, "Exact.jl"))
using .AtlasFIndependent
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


function _load_r(path, labels, multiplicities)
    document = JSON.parsefile(path)
    get(document, "schema", nothing) == "spec@v3" ||
        error("independent R replay requires spec@v3")
    get(document, "indexing", nothing) == "multiplicity@v2" ||
        error("independent R replay requires multiplicity@v2")
    isempty(get(document, "unrecognised", Any[])) ||
        error("independent R replay rejects unrecognised values")
    Nv(a, b, c) = get(multiplicities, (a, b, c), 0)
    blocks = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},Nemo.QQBarFieldElem}}()
    for (raw_key, raw_value) in document["R"]
        parts = String.(split(String(raw_key), "|"))
        length(parts) == 5 || error("R key does not have five segments")
        all(label -> label in labels, parts[1:3]) ||
            error("R key uses an unknown label")
        base = NTuple{3,String}(parts[1:3])
        index = NTuple{2,Int}(
            _integer(parse(BigInt, item), "multiplicity index")
            for item in parts[4:5])
        a, b, c = base
        row, column = index
        (1 <= row <= Nv(a, b, c) &&
         1 <= column <= Nv(b, a, c)) ||
            error("R key has an out-of-range multiplicity index")
        block = get!(blocks, base) do
            Dict{NTuple{2,Int},Nemo.QQBarFieldElem}()
        end
        haskey(block, index) && error("duplicate logical R coordinate")
        block[index] = _algnum(raw_value)
    end
    blocks
end


function verify(path)
    f_result = AtlasFIndependent.verify(path)
    f_result[1] == :PROVED || return f_result
    loaded = try
        AtlasFIndependent._load(path)
    catch failure
        return (
            :UNRESOLVED,
            "independent R replay could not reconstruct its F transport: " *
            sprint(showerror, failure))
    end
    labels, unit, multiplicities, f_blocks = loaded
    r_blocks = try
        _load_r(path, labels, multiplicities)
    catch failure
        return (
            :UNRESOLVED,
            "independent R replay could not reconstruct its transport: " *
            sprint(showerror, failure))
    end
    Nv(a, b, c) = get(multiplicities, (a, b, c), 0)
    zero_value = QQB(0)
    one_value = QQB(1)

    for a in labels, b in labels, c in labels
        Nv(a, b, c) == Nv(b, a, c) ||
            return (
                :DISPROVED,
                "braided commutativity fails for ($a,$b,$c)")
    end

    # Redundant strict-unit entries must agree with the exact identity.  The
    # canonical transport omits them, but accepting a contradictory redundant
    # entry would make the checked table differ from the stated table.
    for ((a, b, _c), raw) in r_blocks
        (a == unit || b == unit) || continue
        for ((row, column), value) in raw
            value == (row == column ? one_value : zero_value) ||
                return (
                    :INPUT_INVALID,
                    "redundant strict-unit R coordinate is contradictory")
        end
    end

    blocks = Dict{NTuple{3,String},Any}()
    inverse_blocks = Dict{NTuple{3,String},Any}()
    for a in labels, b in labels, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        block = if a == unit || b == unit
            Nemo.identity_matrix(QQB, n)
        else
            raw = get(r_blocks, (a, b, c), nothing)
            raw === nothing &&
                return (
                    :INPUT_INCOMPLETE,
                    "independent replay found a missing R block")
            for row in 1:n, column in 1:n
                haskey(raw, (row, column)) ||
                    return (
                        :INPUT_INCOMPLETE,
                        "independent replay found a missing R matrix entry")
            end
            Nemo.matrix(
                QQB,
                [raw[(row, column)]
                 for row in 1:n, column in 1:n])
        end
        iszero(Nemo.det(block)) &&
            return (:DISPROVED, "independent replay found a singular R block")
        blocks[(a, b, c)] = block
        inverse_blocks[(a, b, c)] = inv(block)
    end

    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 && Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 && Nv(a, f, d) > 0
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
        block = get(f_blocks, (a, b, c, d, e, f), nothing)
        block === nothing && return zero_value
        get(block, (alpha, beta, gamma, delta), zero_value)
    end
    left_paths(a, b, c, d) = [
        (e, alpha, beta)
        for e in labels
        for alpha in 1:Nv(a, b, e)
        for beta in 1:Nv(e, c, d)]
    right_paths(a, b, c, d) = [
        (f, gamma, delta)
        for f in labels
        for gamma in 1:Nv(b, c, f)
        for delta in 1:Nv(a, f, d)]

    # Both equations below are evaluated as explicit sums from the
    # ((c a) b) source basis to the (a (b c)) target basis.  This is a second
    # implementation of the categorical equations, not a call to the matrix
    # composition helper in Verify.jl.
    # scientific-ref: EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
    checked = 0
    for a in labels, b in labels, c in labels, d in labels
        initial = left_paths(c, a, b, d)
        isempty(initial) && continue
        final = right_paths(a, b, c, d)
        length(initial) == length(final) ||
            return (
                :DISPROVED,
                "independent hexagon path-space dimensions disagree")
        for (e, source_ca, outer_eb) in initial,
            (g, target_bc, outer_ag) in final
            lhs = zero_value
            lhs_inverse = zero_value
            for target_ac in 1:Nv(a, c, e),
                source_cb in 1:Nv(c, b, g)
                f_entry = Fvalue(
                    a, c, b, d, e, g,
                    target_ac, outer_eb, source_cb, outer_ag)
                lhs +=
                    blocks[(c, a, e)][source_ca, target_ac] *
                    f_entry *
                    blocks[(c, b, g)][source_cb, target_bc]
                lhs_inverse +=
                    inverse_blocks[(a, c, e)][source_ca, target_ac] *
                    f_entry *
                    inverse_blocks[(b, c, g)][source_cb, target_bc]
            end

            rhs = zero_value
            rhs_inverse = zero_value
            for f in labels,
                source_ab in 1:Nv(a, b, f),
                source_cf in 1:Nv(c, f, d),
                target_fc in 1:Nv(f, c, d)
                left_f = Fvalue(
                    c, a, b, d, e, f,
                    source_ca, outer_eb, source_ab, source_cf)
                right_f = Fvalue(
                    a, b, c, d, f, g,
                    source_ab, target_fc, target_bc, outer_ag)
                rhs +=
                    left_f *
                    blocks[(c, f, d)][source_cf, target_fc] *
                    right_f
                rhs_inverse +=
                    left_f *
                    inverse_blocks[(f, c, d)][source_cf, target_fc] *
                    right_f
            end
            lhs == rhs ||
                return (
                    :DISPROVED,
                    "independent matrix hexR residue is nonzero")
            lhs_inverse == rhs_inverse ||
                return (
                    :DISPROVED,
                    "independent matrix hexRinv residue is nonzero")
        end
        checked += 1
    end
    (
        :PROVED,
        "every R block is invertible and both exact matrix hexagons hold " *
        "on $checked path-space blocks")
end

end
