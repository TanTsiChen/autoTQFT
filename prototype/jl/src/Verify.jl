"""Fusion-category (pentagon), braided (hexagon) and modular (S/T, central charge) checkers for the
Julia/Oscar verifier. Exact over Nemo QQBar (Calcium): every residual is decided by `iszero` -- no
primitive-element field build, and QQBar's native sqrt / conj / det carry the modular data directly.
Faithful ports of the Python verify_* checkers. A missing / unrecognised symbol -> INPUT_INCOMPLETE."""
module Verify
include(joinpath(@__DIR__, "Exact.jl"))
using .Exact, Nemo
import JSON
export verify_fusion_category, verify_braided, verify_modular

const QQBAR = QQBarField()
rebuild(x) = haskey(x, "rat") ? QQb(Nemo.QQ(x["rat"][1], x["rat"][2])) :
                                qqbar_from(Vector{Int}(x["coeffs"]), x["re"], x["im"])

function load_spec(path)
    j = JSON.parsefile(path)
    labels = String.(j["labels"]); unit = String(j["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in j["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (k, x) in j["F"]; F[NTuple{6,String}(String.(split(k, "|")))] = rebuild(x); end
    R = Dict{NTuple{3,String},QQBarFieldElem}()
    if haskey(j, "R"); for (k, x) in j["R"]; R[NTuple{3,String}(String.(split(k, "|")))] = rebuild(x); end; end
    return labels, unit, Nd, F, R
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

function verify_fusion_category(path)
    labels, unit, Nd, Ftab, _ = load_spec(path)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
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
    pv = verify_fusion_category(path)
    pv[1] == :PROVED || return pv
    labels, unit, Nd, Ftab, Rtab = load_spec(path)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, allowed, Z, O = fk_closure(labels, unit, Nc, Ftab)
    R(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)
    Rinv(a, b, c) = (v = R(a, b, c); iszero(v) ? Z : O / v)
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

"Frobenius-Perron dimension of `a`: the largest real root of the fusion matrix N_a's charpoly."
function perron_dims(labels, Nd)
    Zx, _ = polynomial_ring(Nemo.ZZ, "x")
    n = length(labels)
    d = Dict{String,QQBarFieldElem}()
    for a in labels
        Na = zero_matrix(Nemo.ZZ, n, n)
        for (j, b) in enumerate(labels), (k, c) in enumerate(labels)
            Na[j, k] = get(Nd, (a, b, c), 0)
        end
        reals = [r for r in roots(QQBAR, charpoly(Zx, Na)) if isreal(r)]
        isempty(reals) && return nothing
        d[a] = maximum(reals)
    end
    du = d[labels[findfirst(==("1"), labels)]]   # d_unit; unit is "1"
    return Dict(a => d[a] / du for a in labels)
end

function verify_modular(path)
    br = verify_braided(path)
    br[1] == :PROVED || return br
    labels, unit, Nd, Ftab, Rtab = load_spec(path)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    Nv(a, b, c) = QQb(get(Nd, (a, b, c), 0))
    FK, _, Z, O = fk_closure(labels, unit, Nc, Ftab)
    R(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)
    dual = Dict{String,String}()                                    # a* : the unique b with N(a,b,1)=1
    for a in labels
        st = [b for b in labels if get(Nd, (a, b, unit), 0) == 1]
        dual[a] = length(st) == 1 ? st[1] : a
    end

    d = perron_dims(labels, Nd)
    d === nothing && return (:UNRESOLVED, "no positive Perron eigenvector")
    theta = Dict(a => (sum(Nv(a, a, c) * d[c] * R(a, a, c) for c in labels) / d[a]) for a in labels)

    all(is_root_of_unity(theta[a]) for a in labels) ||
        return (:DISPROVED, "a twist is not a root of unity (violates Vafa)")

    D2 = sum(d[a]^2 for a in labels); D = sqrt(D2)
    n = length(labels); idx = Dict(labels[i] => i for i in 1:n)
    Sij(a, b) = sum(Nv(dual[a], b, c) * theta[c] / (theta[a] * theta[b]) * d[c] for c in labels) / D
    S = matrix(QQBAR, [Sij(labels[i], labels[j]) for i in 1:n, j in 1:n])
    iszero(det(S)) && return (:NOT_MODULAR, "S-matrix degenerate (pre-modular, not a UMTC)")

    Sd = matrix(QQBAR, [conj(S[i, j]) for i in 1:n, j in 1:n])       # S^dagger = conj transpose
    Sdag = transpose(Sd)
    Id = identity_matrix(QQBAR, n)
    Cmat = matrix(QQBAR, [labels[j] == dual[labels[i]] ? O : Z for i in 1:n, j in 1:n])
    Tv = [theta[labels[i]] for i in 1:n]

    checks = Dict{String,Bool}()
    checks["S_symmetric"] = (S == transpose(S))
    checks["S_unitary"] = (S * Sdag == Id)
    checks["S_squared_is_C"] = (S * S == Cmat)
    checks["twist_dual"] = all(theta[a] == theta[dual[a]] for a in labels)
    # Verlinde: sum_x S_ax S_bx conj(S_cx)/S_1x == N_ab^c
    verl = true
    for a in labels, b in labels, c in labels
        val = sum(S[idx[a], idx[x]] * S[idx[b], idx[x]] * conj(S[idx[c], idx[x]]) / S[idx[unit], idx[x]]
                  for x in labels)
        iszero(val - Nv(a, b, c)) || (verl = false)
    end
    checks["verlinde"] = verl
    # (ST)^3 = e^{2πic/8} S^2 ; e^{2πic/8} = (1/D) sum d^2 theta (Gauss sum)
    cc = sum(d[a]^2 * theta[a] for a in labels) / D
    ST = S * diagonal_matrix(Tv)
    checks["modular_ST3"] = (ST * ST * ST == cc * (S * S))
    checks["central_charge_welldefined"] = iszero(cc * conj(cc) - O)
    # L5 unitarity (gauge-invariant): |bubble(a) bubble(a*)| d_a d_a* = 1 ; |R_ab^c R_ba^c| = 1
    bubble(a) = FK(a, dual[a], a, a, unit, unit)
    pu = all(iszero(bubble(a) * conj(bubble(a)) * bubble(dual[a]) * conj(bubble(dual[a])) * d[a]^2 * d[dual[a]]^2 - O)
             for a in labels)
    ur = all(!Nc(a, b, c) ? true :
             iszero(R(a, b, c) * R(b, a, c) * conj(R(a, b, c) * R(b, a, c)) - O)
             for a in labels, b in labels, c in labels)
    checks["pseudo_unitary"] = pu
    checks["unitary_braiding"] = ur

    failed = [k for (k, v) in checks if !v]
    isempty(failed) || return (:DISPROVED, "modular admissibility failed: " * join(sort(failed), ", "))
    return (:PROVED, "UMTC: modular, admissible, unitary; e^{2πic/8}=$(cc)")
end
end
