"""Fusion-category (pentagon) and braided (hexagon) checkers for the Julia/Oscar verifier.
Exact over Nemo QQBar (Calcium): every surviving pentagon / hexagon residual is decided by `iszero`
-- no primitive-element field build. Faithful ports of the Python verify_fusion_category /
verify_braided loops. A missing / unrecognised symbol -> INPUT_INCOMPLETE, never a silent 0."""
module Verify
include(joinpath(@__DIR__, "Exact.jl"))
using .Exact, Nemo
import JSON
export verify_fusion_category, verify_braided

rebuild(x) = haskey(x, "rat") ? QQb(Nemo.QQ(x["rat"][1], x["rat"][2])) :
                                qqbar_from(Vector{Int}(x["coeffs"]), x["re"], x["im"])

function load_spec(path)
    j = JSON.parsefile(path)
    labels = String.(j["labels"]); unit = String(j["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in j["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (k, x) in j["F"]; F[NTuple{6,String}(String.(split(k, "|")))] = rebuild(x); end
    R = Dict{NTuple{3,String},QQBarFieldElem}()
    if haskey(j, "R"); for (k, x) in j["R"]; R[NTuple{3,String}(String.(split(k, "|")))] = rebuild(x); end; end
    return labels, unit, Nc, F, R
end

"The associator lookup FK^{abc}_d,ef with unit shortcuts (mirrors Python FK), plus `allowed`."
function fk_closure(labels, unit, Nc, Ftab)
    Z = QQb(0); O = QQb(1)
    allowed(a, b, c, d, e, f) = Nc(a, b, e) && Nc(e, c, d) && Nc(b, c, f) && Nc(a, f, d)
    function FK(a, b, c, d, e, f)
        allowed(a, b, c, d, e, f) || return Z
        a == unit && return (e == b && f == d) ? O : Z
        b == unit && return (e == a && f == c) ? O : Z
        c == unit && return (e == d && f == b) ? O : Z
        return get(Ftab, (a, b, c, d, e, f), Z)
    end
    return FK, allowed, Z, O
end

function verify_fusion_category(path)
    labels, unit, Nc, Ftab, _ = load_spec(path)
    FK, allowed, Z, O = fk_closure(labels, unit, Nc, Ftab)
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels, e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        haskey(Ftab, (a, b, c, d, e, f)) || return (:INPUT_INCOMPLETE, "missing F-symbol ($a|$b|$c|$d|$e|$f)")
    end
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
                    iszero(lhs - rhs) || return (:DISPROVED, "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)")
                end
            end
        end
    end
    return (:PROVED, "all pentagon equations hold")
end

function verify_braided(path)
    pv = verify_fusion_category(path)                                  # hexagon builds ON the pentagon
    pv[1] == :PROVED || return pv
    labels, unit, Nc, Ftab, Rtab = load_spec(path)
    FK, allowed, Z, O = fk_closure(labels, unit, Nc, Ftab)
    R(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)
    Rinv(a, b, c) = (v = R(a, b, c); iszero(v) ? Z : O / v)
    # coverage + non-degeneracy: every all-non-unit allowed R-channel present and nonzero
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in labels
        Nc(a, b, c) || continue
        haskey(Rtab, (a, b, c)) || return (:INPUT_INCOMPLETE, "missing R-symbol ($a|$b|$c)")
        iszero(Rtab[(a, b, c)]) && return (:DISPROVED, "degenerate R-symbol ($a|$b|$c)")
    end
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
            iszero(lhs1 - rhs1) || return (:DISPROVED, "hexR ($a,$b,$c,$d,$e,$g)")
            iszero(lhs2 - rhs2) || return (:DISPROVED, "hexRinv ($a,$b,$c,$d,$e,$g)")
        end
    end
    return (:PROVED, "both hexagon equations hold")
end
end
