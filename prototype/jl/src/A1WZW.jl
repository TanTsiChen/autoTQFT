"""Exact positive-chiral `A1 = SU(2)` WZW `N/F/R` constructor.

Labels are doubled spins `0:k`.  For `h = k + 2`, the distinguished root is
`zeta = exp(2*pi*i/(8h))` and `q = zeta^4 = exp(pi*i/h)`.  The associator is
the positive-real quantum-Racah gauge

    [F^{abc}_d]_{e f} = (-1)^((a+b+c+d)/2)
        sqrt([e+1][f+1]) {a b e; c d f}_q,

and the braiding convention is

    R^{ab}_c = (-1)^((a+b-c)/2)
        zeta^(c(c+2)-a(a+2)-b(b+2)).

Formula/convention source:
`scientific-ref: Bonderson_SU2k_q6j_FR@caltech_thesis_2007`, Section 5.4,
pages 81--82.  Bonderson's half-integer spins are doubled here, and his
`q_B = exp(2*pi*i/(k+2))` is related to this module's
`q = exp(pi*i/(k+2))` by `q = sqrt(q_B)`.  With that translation, the displayed
F sign, q-integers, and R phase agree exactly.

This module constructs exact algebraic values only.  It does not verify the
pentagon or hexagons and therefore grants no scientific authority by itself.
The independent verifier owns those verdicts.
"""
module A1WZW

using Nemo
using ..Exact: standard_primitive_root

export construct_values, fusion_outputs, fusion_coefficient,
       standard_primitive_root

const QQBAR = QQBarField()

function _require(condition, message)
    condition || throw(ArgumentError(message))
end

function _level(value)
    _require(
        value isa Integer && !(value isa Bool) && value >= 1,
        "A1 level must be a positive integer")
    value <= typemax(Int) ||
        throw(ArgumentError("A1 level is outside the addressable integer range"))
    level = Int(value)
    # The construction forms the cyclotomic order 8*(level+2), as well as
    # smaller integer expressions involving at most four labels. Refuse an
    # unaddressable machine integer instead of allowing silent wraparound.
    # This is an implementation-addressability check, not a scientific or
    # released-family cutoff.
    level <= typemax(Int) ÷ 8 - 2 ||
        throw(ArgumentError(
            "A1 level makes the exact cyclotomic order unaddressable"))
    level
end

"""All fusion outputs of doubled spins `left` and `right` at level `k`."""
function fusion_outputs(level::Integer, left::Integer, right::Integer)
    k = _level(level)
    a, b = Int(left), Int(right)
    _require(
        0 <= a <= k && 0 <= b <= k,
        "A1 fusion label is outside level")
    top = min(a + b, 2 * k - a - b)
    collect(abs(a - b):2:top)
end

fusion_coefficient(level::Integer, left::Integer, right::Integer, target::Integer) =
    Int(Int(target) in fusion_outputs(level, left, right))

"""Construct exact `N/F/R` values and the distinguished root for one level.

Only the nonzero `N` rows and the compact verifier-required all-nonunit `F/R`
keys are emitted.  Every allowed `F` key is retained even when its value is
zero.  Channel-driven enumeration avoids an ambient six-dimensional scan and
does not change the finite proposition.
"""
function construct_values(level::Integer)
    k = _level(level)
    h = k + 2
    zeta = standard_primitive_root(8 * h)
    q = zeta^4

    # Every triangle-factorial index is at most k+1 < h, where [n]_q is
    # positive in the selected embedding.  Racah numerators may extend to
    # 2k+1 and can contain the exact zero [h]; retaining those zeros is part of
    # the root-of-unity truncation, not a numerical special case.
    qfactorial_max = 2 * k + 1
    qintegers = QQBarFieldElem[QQBAR(0), QQBAR(1)]
    qtwo = q + inv(q)
    for n in 1:qfactorial_max
        # [n+1] = (q+q^-1)[n] - [n-1], including the exact [h]=0.
        n > 1 && push!(qintegers, qtwo * qintegers[end] - qintegers[end - 1])
        value = qintegers[n + 1]
        if n <= k + 1
            _require(
                isreal(value) && value > 0,
                "A1 q-integer is not positive in the standard embedding")
        end
    end
    qinteger(n::Int) = begin
        _require(1 <= n <= qfactorial_max, "q-integer index is outside the exact table")
        qintegers[n + 1]
    end
    qfactorials = QQBarFieldElem[QQBAR(1)]
    for n in 1:qfactorial_max
        push!(qfactorials, qfactorials[end] * qinteger(n))
    end
    qfactorial(n::Int) = begin
        _require(0 <= n <= qfactorial_max, "q-factorial index is outside the exact table")
        qfactorials[n + 1]
    end

    outputs = Dict{Tuple{Int,Int},Vector{Int}}(
        (a, b) => fusion_outputs(k, a, b)
        for a in 0:k for b in 0:k)
    admissible(a, b, c) = c in outputs[(a, b)]

    q6j_cache = Dict{Tuple{NTuple{4,Int},NTuple{3,Int}},QQBarFieldElem}()
    function q6j(a::Int, b::Int, e::Int, c::Int, d::Int, f::Int)
        _require(
            admissible(a, b, e) && admissible(a, f, d) &&
            admissible(b, c, f) && admissible(e, c, d),
            "inadmissible A1 q-6j tetrahedron")
        alpha = Tuple(sort!([(a + b + e) ÷ 2, (a + d + f) ÷ 2,
                             (b + c + f) ÷ 2, (e + c + d) ÷ 2]))
        beta = Tuple(sort!([(a + b + c + d) ÷ 2, (a + e + c + f) ÷ 2,
                            (b + e + d + f) ÷ 2]))
        get!(q6j_cache, (alpha, beta)) do
            # The twelve beta_j-alpha_i are precisely the numerator indices
            # of the four squared triangle factors; alpha_i+1 are their four
            # denominators. Thus the entire q-6j depends only on these sorted
            # multisets, not on the six ordered labels. Every triangle factor
            # is positive in our embedding, so one positive square root of
            # their product preserves the original gauge. No F entry is omitted.
            radicand = prod(qfactorial(b - a) for a in alpha for b in beta;
                            init = QQBAR(1)) /
                        prod(qfactorial(a + 1) for a in alpha; init = QQBAR(1))
            _require(isreal(radicand) && radicand > 0,
                     "A1 q-6j radicand is not positive")
            racah_sum = QQBAR(0)
            for summation_index in maximum(alpha):minimum(beta)
                denominator = prod(
                    qfactorial(summation_index - bound)
                    for bound in alpha;
                    init = QQBAR(1)) * prod(
                    qfactorial(bound - summation_index)
                    for bound in beta;
                    init = QQBAR(1))
                _require(
                    !iszero(denominator),
                    "A1 q-6j denominator vanishes inside the admissible domain")
                term = qfactorial(summation_index + 1) / denominator
                racah_sum += isodd(summation_index) ? -term : term
            end
            sqrt(radicand) * racah_sum
        end
    end

    fusion_rows = Any[
        Any[string(a), string(b), string(c), 1]
        for a in 0:k for b in 0:k for c in outputs[(a, b)]
    ]

    f_values = Dict{String,QQBarFieldElem}()
    for a in 1:k, b in 1:k, c in 1:k
        for e in outputs[(a, b)], d in outputs[(e, c)], f in outputs[(b, c)]
            admissible(a, f, d) || continue
            phase = isodd((a + b + c + d) ÷ 2) ? -QQBAR(1) : QQBAR(1)
            value = phase * sqrt(qinteger(e + 1) * qinteger(f + 1)) *
                q6j(a, b, e, c, d, f)
            f_values[join((a, b, c, d, e, f), "|")] = value
        end
    end

    r_values = Dict{String,QQBarFieldElem}()
    for a in 1:k, b in 1:k, c in outputs[(a, b)]
        phase = isodd((a + b - c) ÷ 2) ? -QQBAR(1) : QQBAR(1)
        exponent = c * (c + 2) - a * (a + 2) - b * (b + 2)
        r_values[join((a, b, c), "|")] = phase * zeta^exponent
    end

    return (
        level = k,
        zeta = zeta,
        fusion_rows = fusion_rows,
        f_values = f_values,
        r_values = r_values,
        qfactorial_max = qfactorial_max,
    )
end

end
