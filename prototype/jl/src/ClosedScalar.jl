"""Exact verifier for one complete scalar braided spec@v3 presentation.

This current kernel owns based-ring checks, scalar pentagon, and both scalar
hexagon orientations.  Exact input materialization is owned by ScalarSpec.
It does not solve, enumerate a family, compute equivalence, identity,
admission, or product state.
"""
module ClosedScalar

using ..ScalarSpec
using ..ScalarSpec.Exact: QQb
using Nemo

export SpecificationInputError, VerifierCapabilityError,
       load, verify_fusion, verify_braiding

const QQBAR = QQBarField()

function verify_based_ring(labels, unit, Nd)
    labels isa AbstractVector ||
        return (:INPUT_INVALID, "based_ring/shape: labels must be an array")
    isempty(labels) && return (:INPUT_INVALID, "based_ring/shape: empty basis")
    all(a -> a isa String && !isempty(a) && !occursin("|", a), labels) ||
        return (:INPUT_INVALID,
                "based_ring/shape: labels must be non-empty strings without '|'")
    length(Set(labels)) == length(labels) || return (:INPUT_INVALID, "based_ring/shape: duplicate basis labels")
    unit isa String || return (:INPUT_INVALID, "based_ring/shape: unit must be a string")
    unit in labels || return (:INPUT_INVALID, "based_ring/shape: unit not in basis")
    Nd isa AbstractDict ||
        return (:INPUT_INVALID, "based_ring/shape: N must be a dictionary")
    exact_N = Dict{Tuple{String,String,String},BigInt}()
    for (key, n) in Nd
        key isa Tuple && length(key) == 3 && all(a -> a isa String, key) ||
            return (:INPUT_INVALID,
                    "based_ring/shape: every N key must be a triple of string labels")
        a, b, c = key
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID, "based_ring/index_closure: ($a,$b,$c) outside basis")
        is_json_integer(n) ||
            return (:INPUT_INVALID,
                    "based_ring/integrality: N[$a,$b,$c] must be an integer, not $(typeof(n))")
        n >= 0 || return (:INPUT_INVALID, "based_ring/integrality: N[$a,$b,$c]=$n < 0")
        exact_N[(a, b, c)] = BigInt(n)
    end
    zero_N = BigInt(0)
    Nv(a, b, c) = get(exact_N, (a, b, c), zero_N)
    for a in labels, b in labels                       # unit equations N[1,a,b] = N[a,1,b] = delta_ab
        want = a == b ? 1 : 0
        Nv(unit, a, b) == want || return (:DISPROVED, "based_ring/unit: N[1,$a,$b]=$(Nv(unit,a,b)) != $want")
        Nv(a, unit, b) == want || return (:DISPROVED, "based_ring/unit: N[$a,1,$b]=$(Nv(a,unit,b)) != $want")
    end
    dual = Dict{String,String}()                       # simple-unit pairing N[a,b,1] = delta_{b,a*}
    for a in labels
        st = String[]
        for b in labels
            v = Nv(a, b, unit)
            v in (0, 1) || return (:DISPROVED, "based_ring/pairing: N[$a,$b,1]=$v not in {0,1}")
            v == 1 && push!(st, b)
        end
        length(st) == 1 || return (:DISPROVED, "based_ring/pairing: $a has $(length(st)) duals (want exactly 1)")
        dual[a] = st[1]
    end
    dual[unit] == unit || return (:DISPROVED, "based_ring/duality: dual(1)=$(dual[unit]) != 1")
    for a in labels
        dual[dual[a]] == a || return (:DISPROVED, "based_ring/duality: dual(dual($a))=$(dual[dual[a]]) != $a")
    end
    for a in labels, b in labels, c in labels, d in labels   # associativity
        lhs = sum(Nv(a, b, e) * Nv(e, c, d) for e in labels)
        rhs = sum(Nv(b, c, e) * Nv(a, e, d) for e in labels)
        lhs == rhs || return (:DISPROVED, "based_ring/associativity: (a,b,c,d)=($a,$b,$c,$d) LHS=$lhs != RHS=$rhs")
    end
    for a in labels, b in labels, c in labels
        v = Nv(a, b, c)
        v == Nv(dual[b], dual[a], dual[c]) ||          # dual anti-involution vs multiplication
            return (:DISPROVED, "based_ring/dual_anti_mult: N[$a,$b,$c]=$v != N[$(dual[b]),$(dual[a]),$(dual[c])]")
        v == Nv(dual[a], c, b) ||                      # Frobenius reciprocity
            return (:DISPROVED, "based_ring/frobenius: N[$a,$b,$c]=$v != N[$(dual[a]),$c,$b]")
        v == Nv(c, dual[b], a) ||
            return (:DISPROVED, "based_ring/frobenius: N[$a,$b,$c]=$v != N[$c,$(dual[b]),$a]")
    end
    return (:PROVED, "all BasedRingProfile@v1 predicates hold")
end

fk_closure(labels, unit, Nc, Ftab) = begin
    Z = QQb(0); O = QQb(1)
    allowed(a, b, c, d, e, f) = Nc(a, b, e) && Nc(e, c, d) && Nc(b, c, f) && Nc(a, f, d)
    function FK(a, b, c, d, e, f)
        allowed(a, b, c, d, e, f) || return Z
        a == unit && return (e == b && f == d) ? O : Z
        b == unit && return (e == a && f == c) ? O : Z
        c == unit && return (e == d && f == b) ? O : Z
        return get(Ftab, (a, b, c, d, e, f), Z)
    end
    (FK, allowed, Z, O)
end

function _scalar_metadata_gate(envelope)
    envelope.multiplicity_free ||
        return (:UNSUPPORTED,
                "scalar specification declares matrix-valued/non-scalar data")
    isempty(envelope.unrecognised) ||
        return (:INPUT_INCOMPLETE,
                "exact specification has $(length(envelope.unrecognised)) unrecognised symbols")
    nothing
end

"""Count the exact dense scalar pentagon rows without evaluating F symbols.

This factorized O(rank^5) count is equal to the existing dense traversal's
nine-label support predicate.  It runs only when a caller requests progress;
the ordinary verifier performs no denominator prepass.
"""
function _scalar_pentagon_equation_count(labels, Nc)
    left_output_count = Dict(
        (a, b) => count(f -> Nc(a, b, f), labels)
        for a in labels, b in labels)
    right_input_count = Dict(
        (d, e) => count(g -> Nc(g, d, e), labels)
        for d in labels, e in labels)
    middle_input_count = Dict(
        (a, e) => count(k -> Nc(a, k, e), labels)
        for a in labels, e in labels)
    right_output_count = Dict(
        (c, d) => count(l -> Nc(c, d, l), labels)
        for c in labels, d in labels)
    total = BigInt(0)
    for a in labels, b in labels, c in labels, d in labels, e in labels
        total += (
            BigInt(left_output_count[(a, b)]) *
            right_input_count[(d, e)] *
            middle_input_count[(a, e)] *
            right_output_count[(c, d)])
    end
    total
end

"""Count both exact dense scalar hexagon predicates.

The existing loop evaluates two orientations for every admitted six-label
row.  The free middle label contributes one factor of the categorical rank.
"""
function _scalar_hexagon_predicate_count(labels, Nc)
    row_count = BigInt(0)
    for d in labels
        left_count = count(
            pair -> Nc(pair[1], pair[2], d),
            Iterators.product(labels, labels))
        right_count = count(
            pair -> Nc(pair[1], pair[2], d),
            Iterators.product(labels, labels))
        row_count += BigInt(length(labels)) * left_count * right_count
    end
    2 * row_count
end

function verify_fusion(loaded; progress = nothing)
    metadata_error = _scalar_metadata_gate(loaded)
    metadata_error === nothing || return metadata_error
    labels, unit, Nd, Ftab, _ = loaded.data
    based_ring = verify_based_ring(labels, unit, Nd)
    based_ring[1] == :PROVED || return based_ring
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED, "scalar checker does not support fusion multiplicity N>1")
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, allowed, Z, O = fk_closure(labels, unit, Nc, Ftab)
    # The compact table omits convention-fixed unit-leg and forbidden entries.
    # If one is supplied redundantly, require exact agreement rather than
    # silently replacing it inside FK.
    for (key, value) in Ftab
        a, b, c, d, e, f = key
        all(x in labels for x in key) ||
            return (:INPUT_INVALID, "F-symbol key $(join(key, '|')) contains a label outside the basis")
        expected = !allowed(a, b, c, d, e, f) ? Z :
                   a == unit ? ((e == b && f == d) ? O : Z) :
                   b == unit ? ((e == a && f == c) ? O : Z) :
                   c == unit ? ((e == d && f == b) ? O : Z) : nothing
        expected === nothing && continue
        value == expected ||
            return (:INPUT_INVALID,
                    "redundant F-symbol $(join(key, '|')) contradicts its canonical value")
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels, e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        haskey(Ftab, (a, b, c, d, e, f)) || return (:INPUT_INCOMPLETE, "missing F-symbol ($a|$b|$c|$d|$e|$f)")
    end
    # A pentagon solution with a vanishing duality bubble is a semisimple
    # monoidal presentation, not a rigid fusion-category presentation.
    for a in labels
        a == unit && continue
        duals = [b for b in labels if Nc(a, b, unit)]
        length(duals) == 1 ||
            return (:DISPROVED, "rigidity: $a does not have a unique simple dual")
        iszero(FK(a, only(duals), a, a, unit, unit)) &&
            return (:DISPROVED, "rigidity: zero F-bubble for $a")
    end
    # M1: associator non-degeneracy -- every F-matrix [F^{abc}_d]_{e,f} must be INVERTIBLE (a
    # degenerate pentagon solution with vanishing blocks is NOT a fusion category; the Python checker
    # has this check, and without it the solver's degenerate branches certify falsely).
    for a in labels, b in labels, c in labels, d in labels
        es = [e for e in labels if Nc(a, b, e) && Nc(e, c, d)]
        fs = [f for f in labels if Nc(b, c, f) && Nc(a, f, d)]
        (isempty(es) || length(es) != length(fs)) && continue
        Mx = matrix(QQBAR, [FK(a, b, c, d, e, f) for e in es, f in fs])
        iszero(det(Mx)) && return (:DISPROVED, "associator not invertible: [F^{$a,$b,$c}_$d] singular")
    end
    pentagon_progress = start_progress(
        progress, "SCALAR_PENTAGON",
        () -> _scalar_pentagon_equation_count(labels, Nc))
    for a in labels, b in labels, c in labels, d in labels, e in labels, f in labels
        Nc(a, b, f) || continue
        for g in labels; Nc(g, d, e) || continue
            for k in labels; Nc(a, k, e) || continue
                for l in labels; Nc(c, d, l) || continue
                    lhs = FK(f, c, d, e, g, l) * FK(a, b, l, e, f, k)
                    rhs = Z
                    for h in labels
                        rhs += FK(a, b, c, g, f, h) * FK(a, h, d, e, g, k) * FK(b, c, d, k, h, l)
                    end
                    if !iszero(lhs - rhs)
                        pentagon_progress === nothing ||
                            fail_progress!(
                                pentagon_progress,
                                (a, b, c, d, e, f, g, k, l))
                        return (
                            :DISPROVED,
                            "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)")
                    end
                    pentagon_progress === nothing ||
                        advance_progress!(
                            pentagon_progress,
                            (a, b, c, d, e, f, g, k, l))
                end
            end
        end
    end
    finish_progress!(pentagon_progress)
    return (:PROVED, "all pentagon equations hold")
end

function verify_braiding(
        loaded; progress = nothing)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, allowed, Z, O = fk_closure(labels, unit, Nc, Ftab)
    for a in labels, b in labels, c in labels  # scientific-ref: EGNO_braided_implies_commutative_grothendieck_ring@tensor_categories_2015_remark_4_14_9
        get(Nd, (a, b, c), 0) == get(Nd, (b, a, c), 0) ||
            return (:DISPROVED,
                    "braided commutativity: N[$a,$b,$c]=$(get(Nd,(a,b,c),0)) != " *
                    "N[$b,$a,$c]=$(get(Nd,(b,a,c),0))")
    end
    R(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)
    Rinv(a, b, c) = (v = R(a, b, c); iszero(v) ? Z : O / v)
    for (key, value) in Rtab
        a, b, c = key
        all(x in labels for x in key) ||
            return (:INPUT_INVALID, "R-symbol key $(join(key, '|')) contains a label outside the basis")
        expected = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : nothing
        expected === nothing && continue
        value == expected ||
            return (:INPUT_INVALID,
                    "redundant R-symbol $(join(key, '|')) contradicts its canonical value")
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in labels
        Nc(a, b, c) || continue
        haskey(Rtab, (a, b, c)) || return (:INPUT_INCOMPLETE, "missing R-symbol ($a|$b|$c)")
        iszero(Rtab[(a, b, c)]) && return (:DISPROVED, "degenerate R-symbol ($a|$b|$c)")
    end
    hexagon_progress = start_progress(
        progress, "SCALAR_HEXAGON",
        () -> _scalar_hexagon_predicate_count(labels, Nc))
    for a in labels, b in labels, c in labels, d in labels, e in labels
        Nc(e, b, d) || continue
        for g in labels; Nc(a, g, d) || continue
            F0 = FK(a, c, b, d, e, g)
            lhs1 = R(c, a, e) * F0 * R(c, b, g)
            lhs2 = Rinv(a, c, e) * F0 * Rinv(b, c, g)
            rhs1 = Z; rhs2 = Z
            for f in labels
                fac = FK(c, a, b, d, e, f) * FK(a, b, c, d, f, g)
                iszero(fac) && continue
                rhs1 += fac * R(c, f, d)
                rhs2 += fac * Rinv(f, c, d)
            end
            if !iszero(lhs1 - rhs1)
                hexagon_progress === nothing ||
                    fail_progress!(
                        hexagon_progress, (a, b, c, d, e, g);
                        orientation = "hexR")
                return (:DISPROVED, "hexR ($a,$b,$c,$d,$e,$g)")
            end
            hexagon_progress === nothing ||
                advance_progress!(
                    hexagon_progress, (a, b, c, d, e, g);
                    orientation = "hexR")
            if !iszero(lhs2 - rhs2)
                hexagon_progress === nothing ||
                    fail_progress!(
                        hexagon_progress, (a, b, c, d, e, g);
                        orientation = "hexRinv")
                return (:DISPROVED, "hexRinv ($a,$b,$c,$d,$e,$g)")
            end
            hexagon_progress === nothing ||
                advance_progress!(
                    hexagon_progress, (a, b, c, d, e, g);
                    orientation = "hexRinv")
        end
    end
    finish_progress!(hexagon_progress)
    return (:PROVED, "both hexagon equations hold")
end
end
