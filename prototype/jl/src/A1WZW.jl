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

"""The exact root `exp(2*pi*i/order)` selected without a numerical verdict."""
function standard_primitive_root(order::Int)
    _require(order >= 3, "cyclotomic order must be at least three")
    Zx, x = polynomial_ring(ZZ, "x")
    roots_exact = roots(QQBAR, cyclotomic(order, x))
    upper = filter(root -> imag(root) > 0, roots_exact)
    _require(!isempty(upper), "cyclotomic polynomial has no upper-half-plane root")
    maximum_real = maximum(real(root) for root in upper)
    selected = filter(root -> real(root) == maximum_real, upper)
    _require(
        length(selected) == 1,
        "the standard positive cyclotomic embedding is not unique")
    zeta = only(selected)
    _require(zeta^order == 1, "selected root has the wrong order")
    return zeta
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
    qintegers = QQBarFieldElem[QQBAR(1)]
    for n in 1:qfactorial_max
        value = sum(
            q^(n - 1 - 2 * index)
            for index in 0:(n - 1);
            init = QQBAR(0))
        if n <= k + 1
            _require(
                isreal(value) && value > 0,
                "A1 q-integer is not positive in the standard embedding")
        end
        push!(qintegers, value)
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

    delta_cache = Dict{NTuple{3,Int},QQBarFieldElem}()
    function delta(a::Int, b::Int, c::Int)
        get!(delta_cache, (a, b, c)) do
            _require(admissible(a, b, c), "inadmissible A1 triangle")
            x = (a + b - c) ÷ 2
            y = (a - b + c) ÷ 2
            z = (-a + b + c) ÷ 2
            t = (a + b + c) ÷ 2 + 1
            radicand = qfactorial(x) * qfactorial(y) *
                qfactorial(z) / qfactorial(t)
            _require(
                isreal(radicand) && radicand > 0,
                "A1 triangle radicand is not positive")
            sqrt(radicand)
        end
    end

    q6j_cache = Dict{NTuple{6,Int},QQBarFieldElem}()
    function q6j(a::Int, b::Int, e::Int, c::Int, d::Int, f::Int)
        get!(q6j_cache, (a, b, e, c, d, f)) do
            _require(
                admissible(a, b, e) && admissible(a, f, d) &&
                admissible(b, c, f) && admissible(e, c, d),
                "inadmissible A1 q-6j tetrahedron")
            alpha = (
                (a + b + e) ÷ 2,
                (a + d + f) ÷ 2,
                (b + c + f) ÷ 2,
                (e + c + d) ÷ 2,
            )
            beta = (
                (a + b + c + d) ÷ 2,
                (a + e + c + f) ÷ 2,
                (b + e + d + f) ÷ 2,
            )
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
            delta(a, b, e) * delta(a, d, f) *
                delta(b, c, f) * delta(e, c, d) * racah_sum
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
