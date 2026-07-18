"""Exact algebraic-number core for the Julia/Oscar verifier (Phase 0).

Algebraic numbers are carried as Nemo `QQBar` (Calcium's qqbar = the field of algebraic numbers):
exact +,-,*,/,==,iszero over Q-bar with no primitive-element construction. Recognition (Python) hands
each F/R value as (integer minimal-polynomial coeffs, numeric value); we rebuild the exact element by
taking the minpoly's roots in QQBar and selecting the one nearest the numeric value (roots are
separated, so the numeric value disambiguates a unique exact root -- never a numeric verdict)."""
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

"Rebuild the exact QQBar algebraic number from its integer minpoly (ascending coeffs) + numeric value."
function qqbar_from(coeffs::Vector{<:Integer}, re::Real, im::Real)
    Qx, x = polynomial_ring(QQ, "x")
    p = sum(QQ(coeffs[k+1]) * x^k for k in 0:length(coeffs)-1)
    rts = roots(QQb, p)
    target = ComplexF64(re, im)
    _, idx = findmin([abs(cnum(r) - target) for r in rts])
    return rts[idx]
end

is_zero_exact(x) = iszero(x)
end
