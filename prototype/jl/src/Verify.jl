"""Pentagon checker (verify_fusion_category) for the Julia/Oscar verifier (Phase 0).
Exact over QQBar: every surviving pentagon equation's residual is decided by `iszero` (Calcium's
exact algebraic-number equality) -- no primitive-element field build. Mirrors the Python
verify_fusion_category pentagon loop faithfully."""
module Verify
include(joinpath(@__DIR__, "Exact.jl"))
using .Exact, Nemo
import JSON
export verify_fusion_category

function load_spec(path)
    j = JSON.parsefile(path)
    labels = String.(j["labels"]); unit = String(j["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in j["N"]; Nd[(String(t[1]),String(t[2]),String(t[3]))] = Int(t[4]); end
    Nc(a,b,c) = get(Nd,(a,b,c),0) > 0
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (k,x) in j["F"]
        key = NTuple{6,String}(String.(split(k,"|")))
        v = haskey(x,"rat") ? QQb(Nemo.QQ(x["rat"][1], x["rat"][2])) :
                              qqbar_from(Vector{Int}(x["coeffs"]), x["re"], x["im"])
        F[key] = v
    end
    return labels, unit, Nc, F
end

function verify_fusion_category(path)
    labels, unit, Nc, Ftab = load_spec(path)
    Z = QQb(0); O = QQb(1)
    allowed(a,b,c,d,e,f) = Nc(a,b,e) && Nc(e,c,d) && Nc(b,c,f) && Nc(a,f,d)
    function FK(a,b,c,d,e,f)
        allowed(a,b,c,d,e,f) || return Z
        a==unit && return (e==b && f==d) ? O : Z
        b==unit && return (e==a && f==c) ? O : Z
        c==unit && return (e==d && f==b) ? O : Z
        return get(Ftab,(a,b,c,d,e,f),Z)
    end
    # coverage: every all-non-unit allowed F-channel must be present. A missing key would default
    # to 0 and let PROVED certify a table the input never gave (or a false DISPROVED); an incomplete
    # input is INPUT_INCOMPLETE, not a verdict. (Unrecognised values -> missing keys land here.)
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels, e in labels, f in labels
        allowed(a,b,c,d,e,f) || continue
        haskey(Ftab,(a,b,c,d,e,f)) || return (:INPUT_INCOMPLETE, "missing F-symbol ($a|$b|$c|$d|$e|$f)")
    end
    for a in labels, b in labels, c in labels, d in labels, e in labels, f in labels
        Nc(a,b,f) || continue
        for g in labels; Nc(g,d,e) || continue
            for k in labels; Nc(a,k,e) || continue
                for l in labels; Nc(c,d,l) || continue
                    lhs = FK(f,c,d,e,g,l) * FK(a,b,l,e,f,k)
                    rhs = Z
                    for h in labels
                        rhs += FK(a,b,c,g,f,h) * FK(a,h,d,e,g,k) * FK(b,c,d,k,h,l)
                    end
                    iszero(lhs - rhs) || return (:DISPROVED, "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)")
                end
            end
        end
    end
    return (:PROVED, "all pentagon equations hold")
end
end
