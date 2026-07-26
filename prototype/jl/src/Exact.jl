"""Exact algebraic-number core for the Julia/Oscar verifier (Phase 0).

Algebraic numbers are carried as Nemo `QQBar` (Calcium's qqbar = the field of algebraic numbers):
exact +,-,*,/,==,iszero over Q-bar with no primitive-element construction. Recognition (Python) hands
each F/R value as (integer defining-polynomial coeffs, numeric root selector); we rebuild the exact
element by taking the polynomial's roots in QQBar. The approximate selector is accepted only when it
lies in a fixed small ball containing exactly one exact root; ambiguous or distant selectors are
rejected rather than guessed. All subsequent arithmetic and verdicts use the selected QQBar value."""
module Exact
using Nemo, Hecke
const QQb = QQBarField()
export qqbar_from, is_zero_exact, cnum, QQb

"A ComplexF64 approximation of a QQBar element (for root selection only, never for verdicts)."
function cnum(r)
    a = ArbField(128)
    C = AcbField(128)
    z = C(r)
    return ComplexF64(Float64(real(z)), Float64(imag(z)))
end

const ROOT_SELECTOR_RADIUS = 1.0e-12
const ROOT_SELECTOR_SEPARATION = 16.0 * ROOT_SELECTOR_RADIUS

"""Rebuild an exact QQBar algebraic number from an integer defining polynomial
(ascending coefficients) and a numeric root selector.

The selector is identification metadata, not a numerical truth test. Acceptance
requires one root within `ROOT_SELECTOR_RADIUS` and every other root outside the
larger separation ball. This makes the represented exact root unambiguous at the
declared cross-stack precision; close-root inputs need a stronger future
representation (for example a rational isolating box).
"""
function qqbar_from(coeffs::Vector{<:Integer}, re::Real, im::Real)
    length(coeffs) >= 2 || throw(ArgumentError("algebraic polynomial must have positive degree"))
    coeffs[end] != 0 || throw(ArgumentError("algebraic polynomial has zero leading coefficient"))
    isfinite(re) && isfinite(im) ||
        throw(ArgumentError("algebraic root selector must be finite"))
    Qx, x = polynomial_ring(QQ, "x")
    p = sum(QQ(coeffs[k+1]) * x^k for k in 0:length(coeffs)-1)
    rts = unique(roots(QQb, p))
    isempty(rts) && throw(ArgumentError("algebraic polynomial has no QQBar root"))
    target = ComplexF64(Float64(re), Float64(im))
    distances = [abs(cnum(r) - target) for r in rts]
    order = sortperm(distances)
    best = distances[order[1]]
    best <= ROOT_SELECTOR_RADIUS ||
        throw(ArgumentError("numeric selector is not close to any exact polynomial root"))
    if length(order) > 1 && distances[order[2]] <= ROOT_SELECTOR_SEPARATION
        throw(ArgumentError("numeric selector does not uniquely identify an exact polynomial root"))
    end
    chosen = rts[order[1]]
    iszero(evaluate(p, chosen)) ||
        throw(ArgumentError("selected algebraic value does not satisfy its defining polynomial"))
    return chosen
end

is_zero_exact(x) = iszero(x)
end
