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
const SPEC_FIELDS = Set([
    "schema", "ring", "cat", "labels", "unit", "N", "F", "R",
    "unrecognised", "multiplicity_free"])

_is_json_integer(x) = x isa Integer && !(x isa Bool)
_is_json_number(x) = x isa Real && !(x isa Bool) && isfinite(x)

"""Canonical JSON rational syntax used for exact phase invariants."""
function _rational_string(q)
    p, d = numerator(q), denominator(q)
    d == 1 ? string(p) : string(p) * "/" * string(d)
end

"""Exact phase h in [0,1) for a QQBar root of unity z = exp(2πih)."""
function _root_of_unity_phase(z)
    n, k = root_of_unity_as_args(z)
    Nemo.QQ(k, n)
end

function _exact_fields(x, expected, what)
    x isa AbstractDict || throw(ArgumentError("$what must be an object"))
    actual = Set(keys(x))
    actual == Set(expected) ||
        throw(ArgumentError("$what has fields $(sort!(collect(actual))); expected $(sort!(collect(expected)))"))
end

function _machine_integer(x, what)
    _is_json_integer(x) || throw(ArgumentError("$what must be an integer (booleans are not integers)"))
    typemin(Int) <= x <= typemax(Int) ||
        throw(ArgumentError("$what is outside the verifier's addressable integer range"))
    Int(x)
end

function rebuild(x)
    x isa AbstractDict || throw(ArgumentError("algebraic number must be an object"))
    fields = Set(keys(x))
    if fields == Set(["rat"])
        rat = x["rat"]
        rat isa AbstractVector && length(rat) == 2 ||
            throw(ArgumentError("rational value must be {rat:[numerator,denominator]}"))
        all(_is_json_integer, rat) ||
            throw(ArgumentError("rational numerator and denominator must be integers (not booleans)"))
        rat[2] != 0 || throw(ArgumentError("rational denominator must be nonzero"))
        return QQb(Nemo.QQ(rat[1], rat[2]))
    elseif fields == Set(["coeffs", "re", "im"])
        raw = x["coeffs"]
        raw isa AbstractVector && length(raw) >= 2 ||
            throw(ArgumentError("algebraic polynomial must contain at least two coefficients"))
        all(_is_json_integer, raw) ||
            throw(ArgumentError("algebraic polynomial coefficients must be integers (not booleans)"))
        raw[end] != 0 || throw(ArgumentError("algebraic polynomial has zero leading coefficient"))
        _is_json_number(x["re"]) && _is_json_number(x["im"]) ||
            throw(ArgumentError("algebraic root selector must contain finite real numbers"))
        return qqbar_from(BigInt.(raw), x["re"], x["im"])
    end
    throw(ArgumentError(
        "algebraic number must use exactly one of {rat} or {coeffs,re,im}"))
end

function _load_common(path, expected_schema)
    j = JSON.parsefile(path)
    _exact_fields(j, SPEC_FIELDS, "$expected_schema document")
    j["schema"] == expected_schema ||
        throw(ArgumentError("expected a $expected_schema document"))
    j["ring"] isa String || throw(ArgumentError("ring must be a string"))
    j["cat"] isa String || throw(ArgumentError("cat must be a string"))

    raw_labels = j["labels"]
    raw_labels isa AbstractVector && !isempty(raw_labels) ||
        throw(ArgumentError("labels must be a non-empty array"))
    all(x -> x isa String && !isempty(x) && !occursin("|", x), raw_labels) ||
        throw(ArgumentError("every label must be a non-empty string without '|'"))
    labels = Vector{String}(raw_labels)
    length(Set(labels)) == length(labels) ||
        throw(ArgumentError("basis labels must be unique"))
    j["unit"] isa String || throw(ArgumentError("unit must be a string"))
    unit = j["unit"]
    unit in labels || throw(ArgumentError("unit must be one of the basis labels"))

    raw_N = j["N"]
    raw_N isa AbstractVector || throw(ArgumentError("N must be an array"))
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in raw_N
        t isa AbstractVector && length(t) == 4 ||
            throw(ArgumentError("fusion coefficient row is not a 4-tuple"))
        all(x -> x isa String, t[1:3]) ||
            throw(ArgumentError("fusion coefficient labels must be strings"))
        key = (t[1], t[2], t[3])
        all(x -> x in labels, key) ||
            throw(ArgumentError("fusion coefficient $(join(key, '|')) uses a label outside the basis"))
        haskey(Nd, key) && throw(ArgumentError("duplicate fusion coefficient $(join(key, '|'))"))
        n = _machine_integer(t[4], "fusion multiplicity N[$(join(key, ','))]")
        n >= 0 || throw(ArgumentError("fusion multiplicity N[$(join(key, ','))] must be nonnegative"))
        Nd[key] = n
    end

    j["F"] isa AbstractDict || throw(ArgumentError("F must be an object"))
    j["R"] isa AbstractDict || throw(ArgumentError("R must be an object"))
    raw_unrecognised = j["unrecognised"]
    raw_unrecognised isa AbstractVector && all(x -> x isa String, raw_unrecognised) ||
        throw(ArgumentError("unrecognised must be an array of strings"))
    j["multiplicity_free"] isa Bool ||
        throw(ArgumentError("multiplicity_free must be a boolean"))
    multiplicity_free = j["multiplicity_free"]
    multiplicity_free && any(n > 1 for n in values(Nd)) &&
        throw(ArgumentError(
            "multiplicity_free=true contradicts a fusion coefficient greater than one"))
    return j, labels, unit, Nd, Vector{String}(raw_unrecognised), multiplicity_free
end

function _load_spec_envelope(path)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(path, "spec@v1")
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 6 || throw(ArgumentError("F-symbol key $k does not have 6 segments"))
        all(a -> a in labels, p) ||
            throw(ArgumentError("F-symbol key $k contains a label outside the basis"))
        key = NTuple{6,String}(p)
        haskey(F, key) && throw(ArgumentError("duplicate logical F-symbol key $k"))
        F[key] = rebuild(x)
    end
    R = Dict{NTuple{3,String},QQBarFieldElem}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 3 || throw(ArgumentError("R-symbol key $k does not have 3 segments"))
        all(a -> a in labels, p) ||
            throw(ArgumentError("R-symbol key $k contains a label outside the basis"))
        key = NTuple{3,String}(p)
        haskey(R, key) && throw(ArgumentError("duplicate logical R-symbol key $k"))
        R[key] = rebuild(x)
    end
    return (data = (labels, unit, Nd, F, R),
            unrecognised = unrecognised,
            multiplicity_free = multiplicity_free)
end

load_spec(path) = _load_spec_envelope(path).data

function _safe_load(loader, path)
    try
        return loader(path), nothing
    catch e
        # Verdict detail is persisted by the batch drivers. Keep the useful
        # validation message, but never leak a machine-local absolute path.
        msg = replace(sprint(showerror, e), path => basename(path))
        return nothing, (:INPUT_INVALID, "invalid exact specification: " * msg)
    end
end

# ---- Rung 0: based-ring axioms (faithful port of the Python BasedRingProfile@v1 checker). ----
# THE intake gate: every N entering the system -- from the search enumerator, an external-DB adapter,
# or a human -- is an UNTRUSTED proposal until this passes (propose/verify at every layer, layer 0
# included). The dual is DERIVED from the pairing (search proposes only N), so a broken pairing is a
# DISPROVED here, not a missing input. Integer arithmetic throughout; first violated predicate reported.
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
    for (key, n) in Nd
        key isa Tuple && length(key) == 3 && all(a -> a isa String, key) ||
            return (:INPUT_INVALID,
                    "based_ring/shape: every N key must be a triple of string labels")
        a, b, c = key
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID, "based_ring/index_closure: ($a,$b,$c) outside basis")
        _is_json_integer(n) ||
            return (:INPUT_INVALID,
                    "based_ring/integrality: N[$a,$b,$c] must be an integer, not $(typeof(n))")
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
    _load_spec_v2_envelope(path).data
end

function _canonical_index(s, key)
    occursin(r"^[1-9][0-9]*$", s) ||
        throw(ArgumentError(
            "multiplicity index '$s' in key $key is not a canonical positive decimal integer"))
    v = tryparse(Int, s)
    v === nothing &&
        throw(ArgumentError("multiplicity index '$s' in key $key is outside the addressable range"))
    v
end

function _load_spec_v2_envelope(path)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(path, "spec@v2")
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    FM = Dict{NTuple{6,String},Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 10 || throw(ArgumentError("F-symbol key $k does not have 10 segments"))
        all(a -> a in labels, p[1:6]) ||
            throw(ArgumentError("F-symbol key $k contains a label outside the basis"))
        a, b, c, d, e, f = p[1:6]
        idx = NTuple{4,Int}(_canonical_index(s, k) for s in p[7:10])
        al, be, ga, de = idx
        (al <= Nv(a, b, e) && be <= Nv(e, c, d) &&
         ga <= Nv(b, c, f) && de <= Nv(a, f, d)) ||
            throw(ArgumentError("F-symbol key $k has an out-of-range multiplicity index"))
        block = get!(FM, NTuple{6,String}(p[1:6]),
                     Dict{NTuple{4,Int},QQBarFieldElem}())
        haskey(block, idx) && throw(ArgumentError("duplicate logical F-symbol key $k"))
        block[idx] = rebuild(x)
    end
    RM = Dict{NTuple{3,String},Dict{NTuple{2,Int},QQBarFieldElem}}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 5 || throw(ArgumentError("R-symbol key $k does not have 5 segments"))
        all(a -> a in labels, p[1:3]) ||
            throw(ArgumentError("R-symbol key $k contains a label outside the basis"))
        a, b, c = p[1:3]
        idx = NTuple{2,Int}(_canonical_index(s, k) for s in p[4:5])
        all(v -> v <= Nv(a, b, c), idx) ||
            throw(ArgumentError("R-symbol key $k has an out-of-range multiplicity index"))
        block = get!(RM, NTuple{3,String}(p[1:3]),
                     Dict{NTuple{2,Int},QQBarFieldElem}())
        haskey(block, idx) && throw(ArgumentError("duplicate logical R-symbol key $k"))
        block[idx] = rebuild(x)
    end
    return (data = (labels, unit, Nd, FM, RM),
            unrecognised = unrecognised,
            multiplicity_free = multiplicity_free)
end

function _v1_metadata_gate(envelope)
    envelope.multiplicity_free ||
        return (:UNSUPPORTED,
                "spec@v1 declares matrix-valued/non-scalar data; use the spec@v2 profile")
    isempty(envelope.unrecognised) ||
        return (:INPUT_INCOMPLETE,
                "exact specification has $(length(envelope.unrecognised)) unrecognised symbols")
    nothing
end

function verify_fusion_category_v2(path)
    loaded, input_error = _safe_load(_load_spec_v2_envelope, path)
    input_error === nothing || return input_error
    isempty(loaded.unrecognised) ||
        return (:INPUT_INCOMPLETE,
                "exact specification has $(length(loaded.unrecognised)) unrecognised symbols")
    labels, unit, Nd, FM, _ = loaded.data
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
    # Convention-fixed entries may be omitted, but a supplied redundant entry
    # must agree exactly. Otherwise FMel would silently certify a different
    # table from the one stated by the input.
    for (base, blk) in FM
        a, b, c, d, e, f = base
        all(x in labels for x in base) ||
            return (:INPUT_INVALID, "F-symbol key $(join(base, '|')) contains a label outside the basis")
        for ((al, be, ga, de), value) in blk
            (1 <= al <= Nv(a, b, e) && 1 <= be <= Nv(e, c, d) &&
             1 <= ga <= Nv(b, c, f) && 1 <= de <= Nv(a, f, d)) ||
                return (:INPUT_INVALID,
                        "F-symbol $(join(base, '|'))|$al|$be|$ga|$de has an out-of-range index")
            expected = !allowed(a, b, c, d, e, f) ? Z :
                       a == unit ? ((e == b && f == d && be == ga) ? O : Z) :
                       b == unit ? ((e == a && f == c && be == de) ? O : Z) :
                       c == unit ? ((e == d && f == b && al == de) ? O : Z) : nothing
            expected === nothing && continue
            value == expected ||
                return (:INPUT_INVALID,
                        "redundant F-symbol $(join(base, '|'))|$al|$be|$ga|$de " *
                        "contradicts its canonical value")
        end
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit, d in labels, e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        blk = get(FM, (a, b, c, d, e, f), nothing)
        blk === nothing &&
            return (:INPUT_INCOMPLETE, "missing F block ($a|$b|$c|$d|$e|$f)")
        for al in 1:Nv(a, b, e), be in 1:Nv(e, c, d),
            ga in 1:Nv(b, c, f), de in 1:Nv(a, f, d)
            haskey(blk, (al, be, ga, de)) ||
                return (:INPUT_INCOMPLETE,
                        "missing F entry ($a|$b|$c|$d|$e|$f|$al|$be|$ga|$de)")
        end
    end
    # Rigidity is not implied by pentagon plus invertible associator blocks.
    # With the simple-unit pairing already certified at rung 0, the standard
    # skeletal rigidity criterion is the non-vanishing of the unit-to-unit
    # bubble entry [F^{a,a*,a}_a]_{(1,1,1),(1,1,1)} for every simple a.
    for a in labels
        a == unit && continue
        duals = [b for b in labels if Nv(a, b, unit) == 1]
        length(duals) == 1 ||
            return (:DISPROVED, "rigidity: $a does not have a unique simple dual")
        da = only(duals)
        iszero(FMel(a, da, a, a, unit, unit, 1, 1, 1, 1)) &&
            return (:DISPROVED, "rigidity: zero F-bubble for $a")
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
    loaded, input_error = _safe_load(_load_spec_envelope, path)
    input_error === nothing || return input_error
    metadata_error = _v1_metadata_gate(loaded)
    metadata_error === nothing || return metadata_error
    labels, unit, Nd, Ftab, _ = loaded.data
    br = verify_based_ring(labels, unit, Nd)           # the ladder: rung 0 before the pentagon rung
    br[1] == :PROVED || return br
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED, "scalar spec@v1 checker does not support fusion multiplicity N>1")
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
    for a in labels, b in labels, c in labels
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
function perron_dims(labels, unit, Nd)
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
    du = d[unit]
    return Dict(a => d[a] / du for a in labels)
end

# ---- The modular-rung CLASSIFIER (ADR 0011). Returns a TYPE tag, not a yes/no. `DISPROVED`
# is reserved for INCONSISTENT data (fails a universal axiom); every self-consistent object is
# classified in the lattice fusion -> braided -> {symmetric | pre-modular | modular}, together
# with the gauge-invariant pseudo-unitarity predicate
# dim(C) == FPdim(C). Pseudo-unitarity is not a
# proof of existence of a compatible positive dagger structure, so this verifier never promotes
# it to a UnitaryModularTensorCategoryProfile claim.
function verify_modular(path)
    loaded, input_error = _safe_load(_load_spec_envelope, path)
    input_error === nothing || return input_error
    metadata_error = _v1_metadata_gate(loaded)
    metadata_error === nothing || return metadata_error
    labels, unit, Nd, Ftab, Rtab = loaded.data
    n = length(labels)
    # Verify the complete lower rung before deriving any dimensions or modular
    # data. An invalid presentation must not be masked by a pre-check failure.
    # Rank one has a unique trivial braiding even though its compact R table is
    # empty; for higher rank an empty R table means only fusion data was supplied.
    has_nonunit = any(a != unit for a in labels)
    if isempty(Rtab) && has_nonunit
        pv = verify_fusion_category(path)
        pv[1] == :PROVED || return pv
    else
        br = verify_braided(path)
        br[1] == :PROVED || return br
    end
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    Nv(a, b, c) = QQb(get(Nd, (a, b, c), 0))
    FK, _, Z, O = fk_closure(labels, unit, Nc, Ftab)
    dual = Dict{String,String}()                                    # a* : the unique b with N(a,b,1)=1
    for a in labels
        st = [b for b in labels if get(Nd, (a, b, unit), 0) == 1]
        dual[a] = length(st) == 1 ? st[1] : a
    end
    dFP = perron_dims(labels, unit, Nd)
    dFP === nothing && return (:UNRESOLVED, "no positive Perron eigenvector")
    # The individual reciprocal bubble 1/F^{a,a*,a}_a is NOT gauge invariant
    # when a != a*: a general vertex-basis change rescales the a and a*
    # bubbles inversely. The gauge-invariant squared norm is their reciprocal
    # product. Pseudo-unitarity is DEFINED by equality of global and FP
    # dimensions, not by an arbitrary presented pivotal dimension.
    bub = Dict(a => FK(a, dual[a], a, a, unit, unit) for a in labels)
    any(iszero(bub[a]) for a in labels) &&
        return (:DISPROVED, "rigidity: zero F-bubble")
    norm2 = Dict(a => O / (bub[a] * bub[dual[a]]) for a in labels)
    all(isreal(norm2[a]) && norm2[a] > 0 for a in labels) ||
        return (:UNRESOLVED,
                "the reconstructed simple-object squared norms are not positive real; " *
                "the declared F convention is insufficient for this profile")
    global_dim = sum(norm2[a] for a in labels)
    fp_global_dim = sum(dFP[a]^2 for a in labels)
    pseudo_unitary = global_dim == fp_global_dim
    su(tag) = pseudo_unitary ? tag : Symbol(string(tag) * "_nonunitary")
    base_data = Dict{String,Any}(
        "rank" => n,
        "pseudo_unitary" => pseudo_unitary,
        "unitarizability" => pseudo_unitary ? "UNRESOLVED" :
                                                "DISPROVED_BY_NON_PSEUDOUNITARITY",
        "spherical_structure" => pseudo_unitary ? "PROVED" : "NOT_SUPPLIED",
        "spherical_structure_origin" => pseudo_unitary ?
            "canonical_from_pseudounitarity" : "none",
        "global_dimension" => string(global_dim),
        "fp_global_dimension" => string(fp_global_dim))

    # ---- fusion rung: no braiding data -> a fusion category (not braided) ----
    if isempty(Rtab) && has_nonunit
        return (su(:fusion),
                "rank=$n fusion category (no braiding data); " *
                "pseudo_unitary=$pseudo_unitary; full unitarizability " *
                (pseudo_unitary ? "unresolved" : "excluded by non-pseudo-unitarity"),
                base_data)
    end

    # ---- braided rung: pentagon + hexagon already verified above ----
    R(a, b, c) = !Nc(a, b, c) ? Z : (a == unit || b == unit) ? O : get(Rtab, (a, b, c), Z)
    transparent = [
        a for a in labels
        if all(!Nc(a, b, c) || isone(R(a, b, c) * R(b, a, c))
               for b in labels, c in labels)
    ]
    center_kind = length(transparent) == 1 && only(transparent) == unit ? "trivial" :
                  length(transparent) == n ? "symmetric" : "nontrivial"
    merge!(base_data, Dict{String,Any}(
        "muger_center_simple_labels" => transparent,
        "muger_center_kind" => center_kind,
        "ribbon_structure" => pseudo_unitary ? "PROVED" : "NOT_SUPPLIED",
        "ribbon_structure_origin" => pseudo_unitary ?
            "canonical_spherical_structure_plus_braiding" : "none"))

    # The N/F/R contract contains no pivotal, spherical, or ribbon witness.
    # For a pseudo-unitary fusion category ENO's canonical spherical structure
    # supplies that missing structure and makes the trace formulas below
    # meaningful. Outside the pseudo-unitary branch, N/F/R alone certifies the
    # braided and Müger-centre rungs, but not an MTC or modular data.
    if !pseudo_unitary
        tag = center_kind == "trivial" ? :nondegenerate_braided_nonunitary :
              center_kind == "symmetric" ? :symmetric_nonunitary :
                                           :degenerate_braided_nonunitary
        return (tag,
                "rank=$n braided fusion category; Müger center=$center_kind; " *
                "non-pseudo-unitary, so unitarizability is excluded; " *
                "no pivotal/spherical/ribbon witness was supplied, hence no MTC claim",
                base_data)
    end

    # On the pseudo-unitary branch the canonical spherical dimensions are the
    # positive Frobenius-Perron dimensions.
    d = dFP
    theta = Dict(a => (sum(Nv(a, a, c) * d[c] * R(a, a, c) for c in labels) / d[a]) for a in labels)
    # Failure of the derived canonical twist to have finite order cannot refute
    # the already-proved braided category. It signals a convention/checker
    # mismatch in this stronger derived profile and therefore fails closed.
    all(is_root_of_unity(theta[a]) for a in labels) ||
        return (:UNRESOLVED,
                "pseudo-unitary braided category proved, but the reconstructed " *
                "canonical twist was not certified as finite order",
                merge(base_data, Dict("lower_rung" => "braided_pseudounitary")))

    D2 = sum(d[a]^2 for a in labels); Dtot = sqrt(D2)
    iszero(Dtot) &&
        return (:UNRESOLVED, "canonical total quantum dimension D^2 = 0", base_data)
    Sij(a, b) = sum(Nv(dual[a], b, c) * theta[c] / (theta[a] * theta[b]) * d[c] for c in labels) / Dtot
    S = matrix(QQBAR, [Sij(labels[i], labels[j]) for i in 1:n, j in 1:n])
    Cmat = matrix(QQBAR, [labels[j] == dual[labels[i]] ? O : Z for i in 1:n, j in 1:n])
    Tv = [theta[labels[i]] for i in 1:n]
    cc = sum(d[a]^2 * theta[a] for a in labels) / Dtot               # e^{2πic/8} (Gauss sum)
    # Exact root-of-unity phases are available directly from Calcium.  Preserve
    # both the label-indexed T data and its sorted relabelling-invariant
    # fingerprint as canonical rational strings.  `twist_h` remains a numeric
    # compatibility/display field for verdicts@v1; no scientific equality or
    # catalogue identity decision may depend on it.
    twist_phase = Dict(a => _root_of_unity_phase(theta[a]) for a in labels)
    twist_h_exact = sort(collect(values(twist_phase)))
    twist_h_by_label_exact = Dict(
        a => _rational_string(twist_phase[a]) for a in labels)
    braided_data = merge(copy(base_data), Dict{String,Any}(
        "twist_h" => Float64.(twist_h_exact),
        "twist_h_exact" => _rational_string.(twist_h_exact),
        "twist_h_by_label_exact" => twist_h_by_label_exact))

    # Müger degeneracy is checked directly from the exact double braiding; the
    # derived S determinant is an independent consistency check, not the sole
    # classification oracle.
    s_degenerate = iszero(det(S))
    center_degenerate = center_kind != "trivial"
    s_degenerate == center_degenerate ||
        return (:UNRESOLVED,
                "direct Müger-center and reconstructed S-determinant tests disagree",
                merge(braided_data, Dict("lower_rung" => "braided_pseudounitary")))
    if center_degenerate
        symmetric = center_kind == "symmetric"
        return (symmetric ? :symmetric : :premodular,
                "rank=$n $(symmetric ? "symmetric" : "pre-modular") " *
                "(nontrivial Müger center); pseudo_unitary=true; " *
                "full unitarizability unresolved",
                braided_data)
    end
    # ---- modular consistency: S symmetric, S^2 = C, (ST)^3 = cc S^2, |Gauss|=1 ----
    # These identities cross-check the canonical spherical/ribbon derivation.
    # Their failure cannot refute the lower braided category and, after direct
    # triviality of the Müger center has been proved, is treated as an
    # unresolved verifier/convention defect rather than a new mathematical
    # "non-modular" type.
    ST = S * diagonal_matrix(Tv)
    s_sym = (S == transpose(S)); s2c = (S * S == Cmat)
    st3 = (ST * ST * ST == cc * (S * S)); gok = iszero(cc * conj(cc) - O)
    if !(s_sym && s2c && st3 && gok)
        why = !s_sym ? "S not symmetric" : !s2c ? "S^2 != charge conjugation" :
              !st3 ? "(ST)^3 != e^{2πic/8} S^2" : "|Gauss| != 1"
        return (:UNRESOLVED,
                "pseudo-unitary nondegenerate braided category proved, but the " *
                "reconstructed canonical modular data failed an internal identity: $why",
                merge(braided_data,
                      Dict("lower_rung" => "nondegenerate_braided_pseudounitary")))
    end
    # A numeric complex pair is retained for plots and legacy reports, while
    # the scientific invariant is the exact root-of-unity phase.  Failure to
    # establish finite order cannot be replaced by a floating argument.
    is_root_of_unity(cc) ||
        return (:UNRESOLVED,
                "the exact modular identities hold, but the Gauss anomaly was " *
                "not certified as a root of unity",
                merge(braided_data,
                      Dict("lower_rung" => "nondegenerate_braided_pseudounitary")))
    gauss_phase = _root_of_unity_phase(cc)
    central_charge_mod_8 = 8 * gauss_phase
    gz = cnum(cc)
    return (:MTC_pseudounitary,
            "rank=$n e^{2πic/8}=$(cc) pseudo_unitary=true; " *
            "full unitarizability unresolved",
            merge(braided_data, Dict{String,Any}(
                "gauss" => [real(gz), imag(gz)],
                "gauss_phase_exact" => _rational_string(gauss_phase),
                "central_charge_mod_8_exact" =>
                    _rational_string(central_charge_mod_8))))
end
end
