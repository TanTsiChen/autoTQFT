"""Exact algebraic-number core for the Julia/Oscar verifier (Phase 0).

Algebraic numbers are carried as Nemo `QQBar` (Calcium's qqbar = the field of algebraic numbers):
exact +,-,*,/,==,iszero over Q-bar with no primitive-element construction. New `spec@v3`
artifacts identify a root by a canonical irreducible polynomial and an exact root-order index.
Legacy `spec@v1/v2` recognition inputs retain their finite-decimal selector for compatibility:
the selector is accepted only when it lies in a fixed small ball containing exactly one exact
root; ambiguous or distant selectors are rejected rather than guessed. All subsequent arithmetic
and verdicts use the selected QQBar value."""
module Exact
using Nemo, Hecke
const QQb = QQBarField()
export qqbar_from, qqbar_from_root_index, exact_root_index,
       serialize_qqbar, standard_primitive_root,
       is_zero_exact, cnum, QQb, ExactInputError

"""A proved violation of the exact algebraic-value input contract.

Only checks performed explicitly by this module may raise this type. Backend,
resource, and implementation failures retain their original exception type so
the public verifier can classify them as ``UNRESOLVED`` rather than falsely
calling the scientific input invalid.
"""
struct ExactInputError <: Exception
    message::String
end
Base.showerror(io::IO, error::ExactInputError) =
    print(io, error.message)

"A ComplexF64 approximation of a QQBar element (for root selection only, never for verdicts)."
function cnum(r)
    a = ArbField(128)
    C = AcbField(128)
    z = C(r)
    return ComplexF64(Float64(real(z)), Float64(imag(z)))
end

const ROOT_SELECTOR_RADIUS = 1.0e-12
const ROOT_SELECTOR_SEPARATION = 16.0 * ROOT_SELECTOR_RADIUS
const EXACT_ROOT_ORDER = "real_imag_lex_exact@v1"

"""Return the exact root `exp(2*pi*i/order)` without a numeric selector."""
function standard_primitive_root(order::Integer)
    order isa Bool &&
        throw(ExactInputError("cyclotomic order must be an integer"))
    3 <= order <= typemax(Int) ||
        throw(ExactInputError("cyclotomic order is outside the supported range"))
    selected_order = Int(order)
    Zx, x = polynomial_ring(ZZ, "x")
    roots_exact = roots(QQb, cyclotomic(selected_order, x))
    upper = filter(root -> imag(root) > 0, roots_exact)
    isempty(upper) &&
        throw(ExactInputError(
            "cyclotomic polynomial has no upper-half-plane root"))
    maximum_real = maximum(real(root) for root in upper)
    selected = filter(root -> real(root) == maximum_real, upper)
    length(selected) == 1 ||
        throw(ExactInputError(
            "the standard positive cyclotomic embedding is not unique"))
    zeta = only(selected)
    zeta^selected_order == 1 ||
        throw(ExactInputError("selected root has the wrong order"))
    zeta
end

function _exact_root_lt(a, b)
    # Compare exact parts directly. Materializing real/imag as new QQBar
    # elements can require polynomial factorization on every sort comparison.
    # FLINT's separate default root order is NOT real_imag_lex_exact@v1.
    Nemo.is_equal_real(a, b) ?
        Nemo.is_less_imag(a, b) :
        Nemo.is_less_real(a, b)
end

function _canonical_exact_roots(p)
    roots_exact = unique(roots(QQb, p))
    sort!(roots_exact; lt = _exact_root_lt)
    roots_exact
end

function _primitive_positive_polynomial(
        coeffs::Vector{<:Integer})
    length(coeffs) >= 3 ||
        throw(ExactInputError(
            "indexed algebraic polynomial must have degree at least two"))
    coeffs[end] > 0 ||
        throw(ExactInputError(
            "indexed algebraic polynomial must have positive leading coefficient"))
    content = foldl(
        gcd, (abs(BigInt(c)) for c in coeffs);
        init = BigInt(0))
    content == 1 ||
        throw(ExactInputError(
            "indexed algebraic polynomial must be primitive"))
    Zx, x = polynomial_ring(ZZ, "x")
    pz = sum(
        ZZ(coeffs[k + 1]) * x^k
        for k in 0:(length(coeffs) - 1))
    degree(pz) == length(coeffs) - 1 ||
        throw(ExactInputError(
            "indexed algebraic polynomial has zero leading coefficient"))
    is_irreducible(pz) ||
        throw(ExactInputError(
            "indexed algebraic polynomial must be irreducible over QQ"))
    Qx, y = polynomial_ring(QQ, "x")
    pq = sum(
        QQ(coeffs[k + 1]) * y^k
        for k in 0:(length(coeffs) - 1))
    pq
end

"""Rebuild one exact algebraic number from a canonical irreducible polynomial
and a one-based index in exact `(real part, imaginary part)` lexicographic
order.

Unlike the legacy finite-decimal selector, every bit of this identity is exact.
The polynomial must be primitive with positive leading coefficient and degree
at least two.  Root enumeration is required to recover every distinct root,
then exact algebraic comparisons establish the documented order.
"""
function qqbar_from_root_index(
        coeffs::Vector{<:Integer},
        root_order::AbstractString,
        root_index::Integer)
    root_order == EXACT_ROOT_ORDER ||
        throw(ExactInputError(
            "unsupported exact algebraic root order"))
    root_index isa Bool &&
        throw(ExactInputError(
            "algebraic root index must be an integer, not a boolean"))
    p = _primitive_positive_polynomial(coeffs)
    roots_exact = _canonical_exact_roots(p)
    length(roots_exact) == degree(p) ||
        throw(ExactInputError(
            "exact algebraic root enumeration is incomplete"))
    1 <= root_index <= length(roots_exact) ||
        throw(ExactInputError(
            "algebraic root index is out of range"))
    chosen = roots_exact[Int(root_index)]
    iszero(evaluate(p, chosen)) ||
        throw(ExactInputError(
            "indexed algebraic value does not satisfy its polynomial"))
    chosen
end

"""Return the exact one-based root index of `value` for a canonical
irreducible integer polynomial."""
function exact_root_index(
        coeffs::Vector{<:Integer}, value)
    p = _primitive_positive_polynomial(coeffs)
    iszero(evaluate(p, value)) ||
        throw(ExactInputError(
            "algebraic value does not satisfy its polynomial"))
    roots_exact = _canonical_exact_roots(p)
    length(roots_exact) == degree(p) ||
        throw(ExactInputError(
            "exact algebraic root enumeration is incomplete"))
    index = findfirst(==(value), roots_exact)
    index === nothing &&
        throw(ExactInputError(
            "algebraic value is absent from its exact root enumeration"))
    index
end

"""Serialize one exact algebraic value under the `spec@v3` identity.

Rational values use a reduced pair. Every non-rational value uses its
primitive positive-leading irreducible integer minimal polynomial and its
one-based position in the exact real/imaginary root order. No numerical
selector is emitted.
"""
function serialize_qqbar(value)
    Zx, _ = polynomial_ring(ZZ, "x")
    polynomial = minpoly(Zx, QQb(value))
    d = degree(polynomial)
    if d == 1
        rational = QQ(
            -coeff(polynomial, 0),
            coeff(polynomial, 1))
        return Dict(
            "rat" => [
                BigInt(numerator(rational)),
                BigInt(denominator(rational))])
    end

    coeffs = [
        BigInt(coeff(polynomial, exponent))
        for exponent in 0:d]
    coeffs[end] < 0 &&
        (coeffs = [-coefficient for coefficient in coeffs])
    content = foldl(
        gcd,
        (abs(coefficient) for coefficient in coeffs);
        init = BigInt(0))
    content == 1 ||
        (coeffs = [
            div(coefficient, content)
            for coefficient in coeffs])
    Dict(
        "coeffs" => coeffs,
        "root_order" => EXACT_ROOT_ORDER,
        "root_index" =>
            exact_root_index(coeffs, QQb(value)))
end

"""Rebuild an exact QQBar algebraic number from an integer defining polynomial
(ascending coefficients) and a numeric root selector.

The selector is identification metadata, not a numerical truth test. Acceptance
requires one root within `ROOT_SELECTOR_RADIUS` and every other root outside the
larger separation ball. This makes the represented exact root unambiguous at the
declared cross-stack precision; close-root inputs need a stronger future
representation (for example a rational isolating box).
"""
function qqbar_from(coeffs::Vector{<:Integer}, re::Real, im::Real)
    length(coeffs) >= 2 || throw(ExactInputError("algebraic polynomial must have positive degree"))
    coeffs[end] != 0 || throw(ExactInputError("algebraic polynomial has zero leading coefficient"))
    isfinite(re) && isfinite(im) ||
        throw(ExactInputError("algebraic root selector must be finite"))
    Qx, x = polynomial_ring(QQ, "x")
    p = sum(QQ(coeffs[k+1]) * x^k for k in 0:length(coeffs)-1)
    rts = unique(roots(QQb, p))
    isempty(rts) && throw(ExactInputError("algebraic polynomial has no QQBar root"))
    target = ComplexF64(Float64(re), Float64(im))
    distances = [abs(cnum(r) - target) for r in rts]
    order = sortperm(distances)
    best = distances[order[1]]
    best <= ROOT_SELECTOR_RADIUS ||
        throw(ExactInputError("numeric selector is not close to any exact polynomial root"))
    if length(order) > 1 && distances[order[2]] <= ROOT_SELECTOR_SEPARATION
        throw(ExactInputError("numeric selector does not uniquely identify an exact polynomial root"))
    end
    chosen = rts[order[1]]
    iszero(evaluate(p, chosen)) ||
        throw(ExactInputError("selected algebraic value does not satisfy its defining polynomial"))
    return chosen
end

is_zero_exact(x) = iszero(x)
end
