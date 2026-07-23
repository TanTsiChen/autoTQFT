"""Fusion-category (pentagon), braided (hexagon) and modular (S/T, central charge) checkers for the
Julia/Oscar verifier. Exact over Nemo QQBar (Calcium): every residual is decided by `iszero` -- no
primitive-element field build, and QQBar's native sqrt / conj / det carry the modular data directly.
Faithful ports of the Python verify_* checkers. A missing / unrecognised symbol -> INPUT_INCOMPLETE."""
module Verify
include(joinpath(@__DIR__, "Exact.jl"))
using .Exact, Nemo
import JSON
export verify_based_ring, verify_fusion_category, verify_braided, verify_modular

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

# ---- Rung 0: based-ring axioms (faithful port of the Python BasedRingProfile@v1 checker). ----
# THE intake gate: every N entering the system -- from the search enumerator, an external-DB adapter,
# or a human -- is an UNTRUSTED proposal until this passes (propose/verify at every layer, layer 0
# included). The dual is DERIVED from the pairing (search proposes only N), so a broken pairing is a
# DISPROVED here, not a missing input. Integer arithmetic throughout; first violated predicate reported.
function verify_based_ring(labels, unit, Nd)
    isempty(labels) && return (:INPUT_INVALID, "based_ring/shape: empty basis")
    length(Set(labels)) == length(labels) || return (:INPUT_INVALID, "based_ring/shape: duplicate basis labels")
    unit in labels || return (:INPUT_INVALID, "based_ring/shape: unit not in basis")
    for ((a, b, c), n) in Nd
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID, "based_ring/index_closure: ($a,$b,$c) outside basis")
        n >= 0 || return (:INPUT_INVALID, "based_ring/integrality: N[$a,$b,$c]=$n < 0")
    end
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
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

# ---- spec@v2 multiplicity lane: the matrix-valued pentagon rung (D3.2, docs/design/
# multiplicity.md).  Index convention IS the spec@v2 contract's (db_schema.validate_spec_v2
# is the authoritative bounds judge): F key a|b|c|d|e|f|al|be|ga|de addresses
# [F^{abc}_d]_{(e,al,be),(f,ga,de)} with al<=N^{ab}_e, be<=N^{ec}_d, ga<=N^{bc}_f,
# de<=N^{af}_d.  At all-indices-1 every formula below degenerates EXACTLY to the scalar
# checker (the embedding regression in jl/v2_checker_test.jl locks this).

function load_spec_v2(path)
    j = JSON.parsefile(path)
    j["schema"] == "spec@v2" || error("not a spec@v2 document: $(get(j, "schema", "?"))")
    labels = String.(j["labels"]); unit = String(j["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in j["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
    FM = Dict{NTuple{6,String},Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (k, x) in j["F"]
        p = String.(split(k, "|"))
        get!(FM, NTuple{6,String}(p[1:6]), Dict{NTuple{4,Int},QQBarFieldElem}())[
            NTuple{4,Int}(parse.(Int, p[7:10]))] = rebuild(x)
    end
    RM = Dict{NTuple{3,String},Dict{NTuple{2,Int},QQBarFieldElem}}()
    if haskey(j, "R")
        for (k, x) in j["R"]
            p = String.(split(k, "|"))
            get!(RM, NTuple{3,String}(p[1:3]), Dict{NTuple{2,Int},QQBarFieldElem}())[
                NTuple{2,Int}(parse.(Int, p[4:5]))] = rebuild(x)
        end
    end
    labels, unit, Nd, FM, RM
end

function verify_fusion_category_v2(path)
    labels, unit, Nd, FM, _ = load_spec_v2(path)
    br = verify_based_ring(labels, unit, Nd)           # rung 0 handles N>1 natively
    br[1] == :PROVED || return br
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    Nc(a, b, c) = Nv(a, b, c) > 0
    Z = QQb(0); O = QQb(1)
    allowed(a, b, c, d, e, f) = Nc(a, b, e) && Nc(e, c, d) && Nc(b, c, f) && Nc(a, f, d)
    # unit-slot identities in matrix form (bounds force the unit-adjacent index to 1;
    # the surviving pair must be EQUAL for the associator to be the identity map):
    function FMel(a, b, c, d, e, f, al, be, ga, de)
        allowed(a, b, c, d, e, f) || return Z
        a == unit && return (e == b && f == d && be == ga) ? O : Z
        b == unit && return (e == a && f == c && be == de) ? O : Z
        c == unit && return (e == d && f == b && al == de) ? O : Z
        blk = get(FM, (a, b, c, d, e, f), nothing)
        blk === nothing && return Z
        get(blk, (al, be, ga, de), Z)
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels, e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        need = Nv(a, b, e) * Nv(e, c, d) * Nv(b, c, f) * Nv(a, f, d)
        blk = get(FM, (a, b, c, d, e, f), nothing)
        (blk === nothing || length(blk) < need) &&
            return (:INPUT_INCOMPLETE, "missing F entries in block ($a|$b|$c|$d|$e|$f)")
    end
    # M1 lift: the FULL associator matrix (rows (e,al,be), cols (f,ga,de)) invertible
    for a in labels, b in labels, c in labels, d in labels
        rows = [(e, al, be) for e in labels for al in 1:Nv(a, b, e) for be in 1:Nv(e, c, d)]
        cols = [(f, ga, de) for f in labels for ga in 1:Nv(b, c, f) for de in 1:Nv(a, f, d)]
        (isempty(rows) || length(rows) != length(cols)) && continue
        Mx = matrix(QQBAR, [FMel(a, b, c, d, r[1], cc[1], r[2], r[3], cc[2], cc[3])
                            for r in rows, cc in cols])
        iszero(det(Mx)) && return (:DISPROVED, "associator not invertible: [F^{$a,$b,$c}_$d] singular")
    end
    # pentagon with multiplicity contractions: for every block (a,b,c,d,e,f|g,k,l) and
    # every external index tuple (m1,m2,m3; n1,r1,r2),
    #   sum_{n2} [F^{fcd}_e]_{(g,m2,m3),(l,n1,n2)} [F^{abl}_e]_{(f,m1,n2),(k,r1,r2)}
    # = sum_{h,s1,s2,t1} [F^{abc}_g]_{(f,m1,m2),(h,s1,s2)} [F^{ahd}_e]_{(g,s2,m3),(k,t1,r2)}
    #                    [F^{bcd}_k]_{(h,s1,t1),(l,n1,r1)}
    for a in labels, b in labels, c in labels, d in labels, e in labels, f in labels
        Nc(a, b, f) || continue
        for g in labels; Nc(g, d, e) || continue
            for k in labels; Nc(a, k, e) || continue
                for l in labels; Nc(c, d, l) || continue
                    for m1 in 1:Nv(a, b, f), m2 in 1:Nv(f, c, g), m3 in 1:Nv(g, d, e),
                        n1 in 1:Nv(c, d, l), r1 in 1:Nv(b, l, k), r2 in 1:Nv(a, k, e)
                        lhs = Z
                        for n2 in 1:Nv(f, l, e)
                            lhs += FMel(f, c, d, e, g, l, m2, m3, n1, n2) *
                                   FMel(a, b, l, e, f, k, m1, n2, r1, r2)
                        end
                        rhs = Z
                        for h in labels
                            for s1 in 1:Nv(b, c, h), s2 in 1:Nv(a, h, g), t1 in 1:Nv(h, d, k)
                                rhs += FMel(a, b, c, g, f, h, m1, m2, s1, s2) *
                                       FMel(a, h, d, e, g, k, s2, m3, t1, r2) *
                                       FMel(b, c, d, k, h, l, s1, t1, n1, r1)
                            end
                        end
                        iszero(lhs - rhs) ||
                            return (:DISPROVED, "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l) " *
                                                "idx ($m1,$m2,$m3;$n1,$r1,$r2)")
                    end
                end
            end
        end
    end
    return (:PROVED, "all pentagon equations hold (multiplicity lane)")
end

function verify_fusion_category(path)
    labels, unit, Nd, Ftab, _ = load_spec(path)
    br = verify_based_ring(labels, unit, Nd)           # the ladder: rung 0 before the pentagon rung
    br[1] == :PROVED || return br
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, allowed, Z, O = fk_closure(labels, unit, Nc, Ftab)
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels, e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        haskey(Ftab, (a, b, c, d, e, f)) || return (:INPUT_INCOMPLETE, "missing F-symbol ($a|$b|$c|$d|$e|$f)")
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

# ---- The modular-rung CLASSIFIER (ADR 0011). Returns a TYPE tag, not a UMTC yes/no. `DISPROVED`
# is reserved for INCONSISTENT data (fails a universal axiom); every self-consistent object is
# classified in the lattice  fusion -> braided -> {symmetric | pre-modular | modular}  x  {unitary |
# non-unitary}. The unitary flag is pseudo-unitarity (d_cat == d_FP), a gauge-invariant criterion.
function verify_modular(path)
    labels, unit, Nd, Ftab, Rtab = load_spec(path)
    n = length(labels)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    Nv(a, b, c) = QQb(get(Nd, (a, b, c), 0))
    FK, _, Z, O = fk_closure(labels, unit, Nc, Ftab)
    dual = Dict{String,String}()                                    # a* : the unique b with N(a,b,1)=1
    for a in labels
        st = [b for b in labels if get(Nd, (a, b, unit), 0) == 1]
        dual[a] = length(st) == 1 ? st[1] : a
    end
    dFP = perron_dims(labels, Nd)
    dFP === nothing && return (:UNRESOLVED, "no positive Perron eigenvector")
    # CATEGORICAL (pivotal) dims d_cat[a] = 1 / [F^{a a* a}_a]_{1,1} -- NOT Frobenius-Perron. These
    # carry the ribbon/modular data; d_cat == d_FP iff the category is pseudo-unitary. (Using FP for a
    # non-unitary category gives |theta| != 1, a FALSE Vafa violation -- the bug that motivated ADR 0011.)
    bub = Dict(a => FK(a, dual[a], a, a, unit, unit) for a in labels)
    any(iszero(bub[a]) for a in labels) && return (:UNRESOLVED, "degenerate F-bubble")
    dcat = Dict(a => O / bub[a] for a in labels)                     # 1/bubble = nu_a * d_a (FS-signed)
    # Pseudo-unitary iff |categorical dim| == FP dim -- compared as |d_cat|^2 = d_cat*conj(d_cat) ==
    # d_FP^2, robust BOTH to the Frobenius-Schur sign nu_a = +-1 (1/bubble carries it) AND to a complex
    # bubble from a non-spherical pivotal (where d_cat is genuinely complex; d_cat^2 would then wrongly
    # fail). When pseudo-unitary the TRUE dims are the FP ones (positive), used for twist/S/c: 1/bubble's
    # FS sign would flip theta (semion i -> -i, c=1 -> -1). Only a genuine non-pseudo-unitary category
    # uses the categorical dims.
    pseudo_unitary = all(dcat[a] * conj(dcat[a]) == dFP[a]^2 for a in labels)
    d = pseudo_unitary ? dFP : dcat
    su(tag) = pseudo_unitary ? tag : Symbol(string(tag) * "_nonunitary")

    # ---- fusion rung: no braiding data -> a fusion category (not braided) ----
    if isempty(Rtab)
        pv = verify_fusion_category(path)
        pv[1] == :PROVED || return pv
        return (su(:fusion), "rank=$n fusion category (no braiding data); pseudo_unitary=$pseudo_unitary")
    end

    # ---- braided rung: pentagon + hexagon ----
    br = verify_braided(path)
    br[1] == :PROVED || return br
    R(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)
    theta = Dict(a => (sum(Nv(a, a, c) * d[c] * R(a, a, c) for c in labels) / d[a]) for a in labels)
    # a braided category whose (categorical) twist is not a root of unity is braided-but-not-ribbon
    # (a non-spherical pivotal): a valid TYPE, NOT an inconsistency.
    all(is_root_of_unity(theta[a]) for a in labels) ||
        return (:braided_nonribbon, "rank=$n braided; twist not a root of unity (non-spherical pivotal)")

    D2 = sum(d[a]^2 for a in labels); Dtot = sqrt(D2)
    iszero(Dtot) && return (:UNRESOLVED, "total quantum dimension D^2 = 0 (degenerate / non-spherical pivotal)")
    Sij(a, b) = sum(Nv(dual[a], b, c) * theta[c] / (theta[a] * theta[b]) * d[c] for c in labels) / Dtot
    S = matrix(QQBAR, [Sij(labels[i], labels[j]) for i in 1:n, j in 1:n])
    Cmat = matrix(QQBAR, [labels[j] == dual[labels[i]] ? O : Z for i in 1:n, j in 1:n])
    Tv = [theta[labels[i]] for i in 1:n]
    cc = sum(d[a]^2 * theta[a] for a in labels) / Dtot               # e^{2πic/8} (Gauss sum)
    # the DERIVED S/T signature: the twist multiset h_a = arg(theta_a)/2pi mod 1 (numeric), emitted as a
    # STRUCTURED field for the closed-loop round-trip (ADR 0012: cross-stack data is a defined structure,
    # never a prose string the other stack must re-parse) -- does the derived S/T reproduce the DB's S/T?
    twh = sort([mod(angle(cnum(theta[a])) / (2 * pi), 1.0) for a in labels])
    braided_data = Dict{String,Any}("rank" => n, "twist_h" => twh, "pseudo_unitary" => pseudo_unitary)

    # ---- pre-modular (S degenerate): distinguish symmetric (trivial monodromy) ----
    if iszero(det(S))
        symmetric = all(!Nc(a, b, c) ? true : isone(R(a, b, c) * R(b, a, c))
                        for a in labels, b in labels, c in labels)
        return (su(symmetric ? :symmetric : :premodular),
                "rank=$n $(symmetric ? "symmetric" : "pre-modular") (S degenerate); pseudo_unitary=$pseudo_unitary",
                braided_data)
    end
    # ---- modular consistency: S symmetric, S^2 = C, (ST)^3 = cc S^2, |Gauss|=1 ----
    # SEMANTICS (ADR 0011, corrected 2026-07-20): these are the DEFINING identities of MODULARITY,
    # NOT universal consistency axioms.  This block is reached ONLY after `verify_braided` PROVED,
    # so the braided data is already exactly self-consistent (hexagons hold) -- a failure here means
    # the object is NON-MODULAR, never INCONSISTENT.  Issuing DISPROVED was a false negative (caught
    # on FR_7_1_2_11: hexagons to 1e-50, yet S^2 != C by O(1)).  The structural cause is a
    # NON-SPHERICAL pivotal: on a non-self-dual object the categorical dim d_cat[a] can be complex
    # with d_cat[a] != d_cat[a*], so the naive S-formula is not the true (spherical) modular S.
    # We CLASSIFY (honest type + evidence), reserving DISPROVED for genuinely inconsistent data.
    spherical = all(d[a] == d[dual[a]] for a in labels)      # spherical <=> d_a = d_{a*}
    ST = S * diagonal_matrix(Tv)
    s_sym = (S == transpose(S)); s2c = (S * S == Cmat)
    st3 = (ST * ST * ST == cc * (S * S)); gok = iszero(cc * conj(cc) - O)
    if !(s_sym && s2c && st3 && gok)
        why = !s_sym ? "S not symmetric" : !s2c ? "S^2 != charge conjugation" :
              !st3 ? "(ST)^3 != e^{2πic/8} S^2" : "|Gauss| != 1"
        tag = spherical ? :nonmodular : :braided_nonspherical
        return (su(tag),
                "rank=$n self-consistent braided (hexagons hold) but NON-MODULAR " *
                "($(spherical ? "spherical" : "non-spherical pivotal: d_a != d_{a*}"); $why); " *
                "pseudo_unitary=$pseudo_unitary",
                braided_data)
    end
    gz = cnum(cc)
    return (pseudo_unitary ? :UMTC : :MTC_nonunitary,               # unitary MTC = UMTC (v1 terminal)
            "rank=$n e^{2πic/8}=$(cc) unitary=$pseudo_unitary",
            merge(braided_data, Dict{String,Any}("gauss" => [real(gz), imag(gz)])))
end
end
