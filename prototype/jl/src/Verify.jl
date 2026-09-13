"""Fusion-category (pentagon), braided (hexagon) and modular (S/T, central charge) checkers for the
Julia verifier. Values are decoded exactly in Nemo QQBar. Large matrix equations
use one fully replayed embedded number field; every residual is exact, with no
numerical tolerance. QQBar carries the remaining small and modular checks.
Faithful ports of the Python verify_* checkers. A missing / unrecognised symbol -> INPUT_INCOMPLETE."""
module Verify
include(joinpath(@__DIR__, "SpecIO.jl"))
import .SpecIO: Exact, SPEC_FIELDS, SPEC_V3_FIELDS, SpecificationInputError,
    VerifierCapabilityError, is_json_integer, load_spec_document, rebuild_exact,
    _exact_fields, _machine_integer, _load_common, _load_spec_v3_scalar_envelope,
    _ExactSpecValueDecoder, _exact_literal_key, _decode_exact_spec_value!,
    _decode_exact_spec_value_and_token!, _EquationProgressTracker,
    _EQUATION_PROGRESS_TARGET_CHECKS, _EQUATION_PROGRESS_MIN_INTERVAL_NS,
    _emit_equation_progress, start_progress, advance_progress!, fail_progress!,
    finish_progress!
include(joinpath(@__DIR__, "CoefficientFields.jl"))
using .Exact, Nemo
import JSON
import Hecke
export verify_based_ring, verify_fusion_category, verify_braided,
       verify_braided_v2,
       verify_modular, verify_modular_children,
       verify_closed_scalar_object,
       verify_pivotal_refinement,
       verify_pivotal_refinement_v2, pivotal_character_system,
       pivotal_character_system_v2, verify_balanced_refinement,
       verify_balanced_refinement_v2, balancing_character_system,
       balancing_character_system_v2,
       verify_balanced_pivotal_lineage,
       verify_balanced_pivotal_lineage_v2,
       verify_balanced_pivotal_action_equivariance,
       verify_balanced_pivotal_action_equivariance_v2,
       verify_compatible_unitary_witness,
       verify_compatible_unitary_witness_v2,
       verify_unitary_ribbon_child,
       verify_unitary_ribbon_child_v2,
       verify_refinement_character_solution_list, rebuild_algnum,
       load_spec_document

const QQBAR = QQBarField()
const DRINFELD_LINEAGE_CONVENTION =
    "egno-8.30__bartlett-pairing-fair__source-row-r@v1"
const UNITARY_RIBBON_IDENTIFICATION_PROFILE =
    "galindo-3.2-3.4-3.5__positive-dimension-child-identification@v1"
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

function rebuild(x)
    x isa AbstractDict || throw(SpecificationInputError("algebraic number must be an object"))
    fields = Set(keys(x))
    if fields == Set(["rat"])
        rat = x["rat"]
        rat isa AbstractVector && length(rat) == 2 ||
            throw(SpecificationInputError("rational value must be {rat:[numerator,denominator]}"))
        all(is_json_integer, rat) ||
            throw(SpecificationInputError("rational numerator and denominator must be integers (not booleans)"))
        rat[2] != 0 || throw(SpecificationInputError("rational denominator must be nonzero"))
        return QQb(Nemo.QQ(rat[1], rat[2]))
    elseif fields == Set(["coeffs", "re", "im"])
        raw = x["coeffs"]
        raw isa AbstractVector && length(raw) >= 2 ||
            throw(SpecificationInputError("algebraic polynomial must contain at least two coefficients"))
        all(is_json_integer, raw) ||
            throw(SpecificationInputError("algebraic polynomial coefficients must be integers (not booleans)"))
        raw[end] != 0 || throw(SpecificationInputError("algebraic polynomial has zero leading coefficient"))
        _is_json_number(x["re"]) && _is_json_number(x["im"]) ||
            throw(SpecificationInputError("algebraic root selector must contain finite real numbers"))
        return qqbar_from(BigInt.(raw), x["re"], x["im"])
    end
    throw(SpecificationInputError(
        "algebraic number must use exactly one of {rat} or {coeffs,re,im}"))
end

"""Rebuild an algebraic value carried outside a versioned spec envelope.

Knowledge-base payloads and spine inputs preserve the value object but do not
repeat the enclosing spec version. Dispatch is therefore by the two disjoint
field sets. Legacy finite-decimal selectors remain readable; new exact-root
values never pass through the legacy selector.
"""
function rebuild_algnum(x)
    x isa AbstractDict ||
        throw(SpecificationInputError("algebraic number must be an object"))
    fields = Set(keys(x))
    if fields == Set(["rat"])
        # The exact reader is stricter (reduced pair, positive denominator) and
        # every new serializer emits that form. A noncanonical historical
        # rational remains a legacy compatibility input.
        rat = x["rat"]
        if (rat isa AbstractVector && length(rat) == 2 &&
                all(is_json_integer, rat) && rat[2] > 0 &&
                gcd(abs(BigInt(rat[1])), BigInt(rat[2])) == 1)
            return rebuild_exact(x)
        end
        return rebuild(x)
    elseif fields == Set(["coeffs", "root_order", "root_index"])
        return rebuild_exact(x)
    elseif fields == Set(["coeffs", "re", "im"])
        return rebuild(x)
    end
    throw(SpecificationInputError(
        "unsupported algebraic-number field set outside a spec envelope"))
end

function _load_spec_envelope(path; document = nothing)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(
            path, "spec@v1";
            document = document)
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 6 || throw(SpecificationInputError("F-symbol key $k does not have 6 segments"))
        all(a -> a in labels, p) ||
            throw(SpecificationInputError("F-symbol key $k contains a label outside the basis"))
        key = NTuple{6,String}(p)
        haskey(F, key) && throw(SpecificationInputError("duplicate logical F-symbol key $k"))
        F[key] = rebuild(x)
    end
    R = Dict{NTuple{3,String},QQBarFieldElem}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 3 || throw(SpecificationInputError("R-symbol key $k does not have 3 segments"))
        all(a -> a in labels, p) ||
            throw(SpecificationInputError("R-symbol key $k contains a label outside the basis"))
        key = NTuple{3,String}(p)
        haskey(R, key) && throw(SpecificationInputError("duplicate logical R-symbol key $k"))
        R[key] = rebuild(x)
    end
    return (data = (labels, unit, Nd, F, R),
            unrecognised = unrecognised,
            multiplicity_free = multiplicity_free)
end

function _spec_schema(doc)
    schema = get(doc, "schema", nothing)
    schema isa String ||
        throw(SpecificationInputError(
            "exact specification has no string schema"))
    schema
end

function _load_scalar_spec_envelope(path; progress = nothing)
    document = load_spec_document(path)
    schema = _spec_schema(document)
    loaded = if schema == "spec@v1"
        _load_spec_envelope(
            path; document = document)
    elseif schema == "spec@v3"
        _load_spec_v3_scalar_envelope(
            path; document = document, progress = progress)
    else
        throw(SpecificationInputError(
            "scalar checker supports spec@v1 and scalar spec@v3"))
    end
    # Retain only the validated envelope kind, not a second raw JSON tree.
    # Strict fresh replay can therefore enforce its spec@v3 boundary without
    # parsing the same scientific artifact again.
    merge(loaded, (schema = schema,))
end

load_spec(path) = _load_scalar_spec_envelope(path).data

function _safe_load(loader, path)
    try
        return loader(path), nothing
    catch e
        # User cancellation and process-level memory exhaustion belong to the
        # operational supervisor. Do not convert either into a verifier row.
        (e isa InterruptException || e isa OutOfMemoryError) &&
            rethrow()
        # Verdict detail is persisted by the batch drivers. Keep the useful
        # validation message, but never leak a machine-local absolute path.
        msg = replace(sprint(showerror, e), path => basename(path))
        e isa VerifierCapabilityError &&
            return nothing, (
                :UNRESOLVED,
                "exact-verifier capability boundary: " * msg)
        (e isa SpecificationInputError ||
         e isa Exact.ExactInputError) &&
            return nothing, (
                :INPUT_INVALID,
                "invalid exact specification: " * msg)
        return nothing, (
            :UNRESOLVED,
            "exact-verifier implementation failure (" *
            String(nameof(typeof(e))) * "): " * msg)
    end
end

# ---- Rung 0: based-ring axioms (faithful port of the Python BasedRingProfile@v1 checker). ----
# THE intake gate: every N entering the system -- from the search enumerator, an external-DB adapter,
# or a human -- is an UNTRUSTED proposal until this passes (propose/verify at every layer, layer 0
# included). The dual is DERIVED from the pairing (search proposes only N), so a broken pairing is a
# DISPROVED here, not a missing input. Arbitrary-precision integer arithmetic
# throughout; first violated predicate reported.  In particular, associativity
# must never be evaluated modulo the machine word size.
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
    exact_N = Dict{Tuple{String,String,String},BigInt}()
    for (key, n) in Nd
        key isa Tuple && length(key) == 3 && all(a -> a isa String, key) ||
            return (:INPUT_INVALID,
                    "based_ring/shape: every N key must be a triple of string labels")
        a, b, c = key
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID, "based_ring/index_closure: ($a,$b,$c) outside basis")
        is_json_integer(n) ||
            return (:INPUT_INVALID,
                    "based_ring/integrality: N[$a,$b,$c] must be an integer, not $(typeof(n))")
        n >= 0 || return (:INPUT_INVALID, "based_ring/integrality: N[$a,$b,$c]=$n < 0")
        exact_N[(a, b, c)] = BigInt(n)
    end
    zero_N = BigInt(0)
    Nv(a, b, c) = get(exact_N, (a, b, c), zero_N)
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
    _load_matrix_spec_envelope(path).data
end

function _canonical_index(s, key)
    occursin(r"^[1-9][0-9]*$", s) ||
        throw(SpecificationInputError(
            "multiplicity index '$s' in key $key is not a canonical positive decimal integer"))
    v = tryparse(Int, s)
    v === nothing &&
        throw(SpecificationInputError("multiplicity index '$s' in key $key is outside the addressable range"))
    v
end

function _load_spec_v2_envelope(path; document = nothing)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(
            path, "spec@v2";
            document = document)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    FM = Dict{NTuple{6,String},Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 10 || throw(SpecificationInputError("F-symbol key $k does not have 10 segments"))
        all(a -> a in labels, p[1:6]) ||
            throw(SpecificationInputError("F-symbol key $k contains a label outside the basis"))
        a, b, c, d, e, f = p[1:6]
        idx = NTuple{4,Int}(_canonical_index(s, k) for s in p[7:10])
        al, be, ga, de = idx
        (al <= Nv(a, b, e) && be <= Nv(e, c, d) &&
         ga <= Nv(b, c, f) && de <= Nv(a, f, d)) ||
            throw(SpecificationInputError("F-symbol key $k has an out-of-range multiplicity index"))
        block = get!(FM, NTuple{6,String}(p[1:6]),
                     Dict{NTuple{4,Int},QQBarFieldElem}())
        haskey(block, idx) && throw(SpecificationInputError("duplicate logical F-symbol key $k"))
        block[idx] = rebuild(x)
    end
    RM = Dict{NTuple{3,String},Dict{NTuple{2,Int},QQBarFieldElem}}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 5 || throw(SpecificationInputError("R-symbol key $k does not have 5 segments"))
        all(a -> a in labels, p[1:3]) ||
            throw(SpecificationInputError("R-symbol key $k contains a label outside the basis"))
        a, b, c = p[1:3]
        idx = NTuple{2,Int}(_canonical_index(s, k) for s in p[4:5])
        row, col = idx
        (row <= Nv(a, b, c) && col <= Nv(b, a, c)) ||
            throw(SpecificationInputError(
                "R-symbol key $k has an out-of-range source-row or target-column index"))
        block = get!(RM, NTuple{3,String}(p[1:3]),
                     Dict{NTuple{2,Int},QQBarFieldElem}())
        haskey(block, idx) && throw(SpecificationInputError("duplicate logical R-symbol key $k"))
        block[idx] = rebuild(x)
    end
    return (data = (labels, unit, Nd, FM, RM),
            unrecognised = unrecognised,
            multiplicity_free = multiplicity_free)
end

function _load_spec_v3_matrix_envelope(
        path; document = nothing, progress = nothing)
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        _load_common(
            path, "spec@v3";
            expected_fields = SPEC_V3_FIELDS,
            document = document)
    j["indexing"] == "multiplicity@v2" ||
        throw(SpecificationInputError(
            "matrix checker requires spec@v3 indexing=multiplicity@v2"))
    exact_progress = start_progress(
        progress, "EXACT_SPEC_VALUE_RECONSTRUCTION",
        () -> length(j["F"]) + length(j["R"]))
    decoder = _ExactSpecValueDecoder()
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (k, x) in j["F"]
        p = split(k, "|")
        length(p) == 10 ||
            throw(SpecificationInputError(
                "F-symbol key $k does not have 10 segments"))
        all(a -> a in labels, p[1:6]) ||
            throw(SpecificationInputError(
                "F-symbol key $k contains a label outside the basis"))
        a, b, c, d, e, f = p[1:6]
        idx = NTuple{4,Int}(
            _canonical_index(s, k)
            for s in p[7:10])
        al, be, ga, de = idx
        (al <= Nv(a, b, e) &&
         be <= Nv(e, c, d) &&
         ga <= Nv(b, c, f) &&
         de <= Nv(a, f, d)) ||
            throw(SpecificationInputError(
                "F-symbol key $k has an out-of-range multiplicity index"))
        block = get!(
            FM, NTuple{6,String}(p[1:6]),
            Dict{NTuple{4,Int},QQBarFieldElem}())
        haskey(block, idx) &&
            throw(SpecificationInputError(
                "duplicate logical F-symbol key $k"))
        decoded = _decode_exact_spec_value!(
            decoder, x, exact_progress, k;
            orientation = "F")
        block[idx] = decoded
    end
    RM = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},QQBarFieldElem}}()
    for (k, x) in j["R"]
        p = split(k, "|")
        length(p) == 5 ||
            throw(SpecificationInputError(
                "R-symbol key $k does not have 5 segments"))
        all(a -> a in labels, p[1:3]) ||
            throw(SpecificationInputError(
                "R-symbol key $k contains a label outside the basis"))
        a, b, c = p[1:3]
        idx = NTuple{2,Int}(
            _canonical_index(s, k)
            for s in p[4:5])
        row, col = idx
        (row <= Nv(a, b, c) && col <= Nv(b, a, c)) ||
            throw(SpecificationInputError(
                "R-symbol key $k has an out-of-range source-row or target-column index"))
        block = get!(
            RM, NTuple{3,String}(p[1:3]),
            Dict{NTuple{2,Int},QQBarFieldElem}())
        haskey(block, idx) &&
            throw(SpecificationInputError(
                "duplicate logical R-symbol key $k"))
        decoded = _decode_exact_spec_value!(
            decoder, x, exact_progress, k;
            orientation = "R")
        block[idx] = decoded
    end
    finish_progress!(
        exact_progress;
        unique_values = length(decoder.values),
        cache_hits = decoder.hits,
        cache_misses = decoder.misses)
    (
        data = (labels, unit, Nd, FM, RM),
        unrecognised = unrecognised,
        multiplicity_free = multiplicity_free)
end

function _load_matrix_spec_envelope(path; progress = nothing)
    document = load_spec_document(path)
    schema = _spec_schema(document)
    schema == "spec@v2" &&
        return _load_spec_v2_envelope(
            path; document = document)
    schema == "spec@v3" &&
        return _load_spec_v3_matrix_envelope(
            path; document = document, progress = progress)
    throw(SpecificationInputError(
        "matrix checker supports spec@v2 and multiplicity spec@v3"))
end

function _scalar_metadata_gate(envelope)
    envelope.multiplicity_free ||
        return (:UNSUPPORTED,
                "scalar specification declares matrix-valued/non-scalar data")
    isempty(envelope.unrecognised) ||
        return (:INPUT_INCOMPLETE,
                "exact specification has $(length(envelope.unrecognised)) unrecognised symbols")
    nothing
end

"""Process-local proof state for one exact, basis-labelled N domain.

The key contains the label order, unit, and complete parsed fusion-coefficient
dictionary.  It deliberately omits F/R coordinates and presentation metadata.
Only ``_certify_based_ring_domain_loaded`` can construct a positive state, and
the fusion verifiers below recompare the complete key before consuming it.
This permits one C1 evaluation for several closed presentations over exactly
the same N domain without caching any C3/C4/C5 conclusion.
"""
struct _VerifiedBasedRingDomain
    key::Tuple
end

function _based_ring_domain_key(loaded)
    labels, unit, Nd, _, _ = loaded.data
    # Canonicalise the *complete* coefficient function, rather than the
    # storage convention used by one presentation.  An omitted coefficient
    # and an explicitly supplied zero are the same exact N datum throughout
    # the verifier, so they must name the same reusable C1 domain.
    rows = [
        (a, b, c, BigInt(get(Nd, (a, b, c), 0)))
        for a in labels for b in labels for c in labels]
    (Tuple(labels), unit, Tuple(rows))
end

function _certify_based_ring_domain_loaded(loaded)
    labels, unit, Nd, _, _ = loaded.data
    verdict = verify_based_ring(labels, unit, Nd)
    domain = verdict[1] == :PROVED ?
        _VerifiedBasedRingDomain(_based_ring_domain_key(loaded)) : nothing
    (verdict = verdict, domain = domain)
end

function _consume_based_ring_domain(loaded, domain::_VerifiedBasedRingDomain)
    domain.key == _based_ring_domain_key(loaded) ||
        error("based-ring proof state belongs to another exact N domain")
    nothing
end

"""Count the exact dense scalar pentagon rows without evaluating F symbols.

This factorized O(rank^5) count is equal to the existing dense traversal's
nine-label support predicate.  It runs only when a caller requests progress;
the ordinary verifier performs no denominator prepass.
"""
function _scalar_pentagon_equation_count(labels, Nc)
    left_output_count = Dict(
        (a, b) => count(f -> Nc(a, b, f), labels)
        for a in labels, b in labels)
    right_input_count = Dict(
        (d, e) => count(g -> Nc(g, d, e), labels)
        for d in labels, e in labels)
    middle_input_count = Dict(
        (a, e) => count(k -> Nc(a, k, e), labels)
        for a in labels, e in labels)
    right_output_count = Dict(
        (c, d) => count(l -> Nc(c, d, l), labels)
        for c in labels, d in labels)
    total = BigInt(0)
    for a in labels, b in labels, c in labels, d in labels, e in labels
        total += (
            BigInt(left_output_count[(a, b)]) *
            right_input_count[(d, e)] *
            middle_input_count[(a, e)] *
            right_output_count[(c, d)])
    end
    total
end

"""Count both exact dense scalar hexagon predicates.

The existing loop evaluates two orientations for every admitted six-label
row.  The free middle label contributes one factor of the categorical rank.
"""
function _scalar_hexagon_predicate_count(labels, Nc)
    row_count = BigInt(0)
    for d in labels
        left_count = count(
            pair -> Nc(pair[1], pair[2], d),
            Iterators.product(labels, labels))
        right_count = count(
            pair -> Nc(pair[1], pair[2], d),
            Iterators.product(labels, labels))
        row_count += BigInt(length(labels)) * left_count * right_count
    end
    2 * row_count
end

"""Count exact matrix-pentagon predicates by sparse fusion-path convolution.

For fixed external labels, the left and right fusion-path multiplicities are
independent. Their dot product over the common output is exactly the number of
external index tuples in the established matrix-pentagon traversal. Precomputing
the nonzero binary products avoids the former dense seven-label scan; progress
observation therefore does not create a large silent prepass of its own.
"""
function _matrix_pentagon_equation_count(labels, Nv)
    rank = length(labels)
    outputs = [Tuple{Int,Int}[] for _ in 1:rank, _ in 1:rank]
    for left in 1:rank, right in 1:rank, target in 1:rank
        multiplicity = Nv(
            labels[left], labels[right], labels[target])
        multiplicity > 0 &&
            push!(outputs[left, right], (target, Int(multiplicity)))
    end

    total = BigInt(0)
    left_paths = zeros(BigInt, rank)
    right_paths = zeros(BigInt, rank)
    for a in 1:rank, b in 1:rank, c in 1:rank, d in 1:rank
        fill!(left_paths, 0)
        fill!(right_paths, 0)
        for (f, first) in outputs[a, b]
            for (g, second) in outputs[f, c]
                for (e, third) in outputs[g, d]
                    left_paths[e] += BigInt(first) * second * third
                end
            end
        end
        for (l, first) in outputs[c, d]
            for (k, second) in outputs[b, l]
                for (e, third) in outputs[a, k]
                    right_paths[e] += BigInt(first) * second * third
                end
            end
        end
        total += sum(
            left_paths[e] * right_paths[e]
            for e in 1:rank)
    end
    total
end

"""Count nonempty square associator blocks checked for exact invertibility."""
function _matrix_associator_invertibility_block_count(labels, Nv)
    total = BigInt(0)
    for a in labels, b in labels, c in labels, d in labels
        row_dimension = sum(
            BigInt(Nv(a, b, e)) * Nv(e, c, d)
            for e in labels)
        column_dimension = sum(
            BigInt(Nv(b, c, f)) * Nv(a, f, d)
            for f in labels)
        row_dimension > 0 && row_dimension == column_dimension &&
            (total += 1)
    end
    total
end

"""Count both matrix-hexagon entry predicates over exact path spaces."""
function _matrix_hexagon_predicate_count(labels, Nv)
    total = BigInt(0)
    for a in labels, b in labels, c in labels, d in labels
        initial_dimension = sum(
            BigInt(Nv(c, a, e)) * Nv(e, b, d)
            for e in labels)
        final_dimension = sum(
            BigInt(Nv(b, c, f)) * Nv(a, f, d)
            for f in labels)
        total += 2 * initial_dimension * final_dimension
    end
    total
end

function _observe_equation_progress_if_due!(
        tracker::Union{Nothing,_EquationProgressTracker}, coordinate;
        orientation = nothing, details...)
    tracker === nothing && return nothing
    tracker.callback === nothing && return nothing
    try
        now = time_ns()
        timed = now - tracker.last_report_ns >=
            _EQUATION_PROGRESS_MIN_INTERVAL_NS
        if tracker.completed == 0 || timed
            _emit_equation_progress(
                tracker, "OBSERVED";
                coordinate = coordinate, orientation = orientation,
                observation_paced = timed,
                details...)
        end
    catch
        nothing
    end
    nothing
end

"""Observe one indivisible exact operation without changing its result.

This is the shared boundary for exact algebra calls that do not expose an
internal work counter.  A caller sees the named operation start and return;
if the underlying package call is long, an external liveness monitor can then
attribute that interval to a precise mathematical operation rather than to an
unlabelled verifier black box.  Observer failures remain verdict-inert.
"""
@inline function _observed_exact_operation(
        operation, progress, phase::AbstractString)
    progress === nothing && return operation()
    tracker = start_progress(progress, phase, () -> 1)
    result = try
        operation()
    catch
        fail_progress!(
            tracker, (String(phase),); orientation = "EXCEPTION")
        rethrow()
    end
    advance_progress!(
        tracker, (String(phase),); orientation = "RETURNED")
    finish_progress!(tracker)
    result
end

const _EXACT_LITERAL_ZERO_TOKEN = 1
const _EXACT_LITERAL_ONE_TOKEN = 2
# Representation choice only; all equations and determinant fallback remain.
const _MATRIX_COEFFICIENT_FIELD_MIN_DIMENSION = 16

function _verify_fusion_category_v2_loaded(
        loaded,
        based_ring::Union{Nothing,_VerifiedBasedRingDomain} = nothing;
        progress = nothing, coefficient_home::Union{Nothing,CoefficientFields.CoefficientHome} = nothing)
    isempty(loaded.unrecognised) ||
        return (:INPUT_INCOMPLETE,
                "exact specification has $(length(loaded.unrecognised)) unrecognised symbols")
    labels, unit, Nd, FM, _ = loaded.data
    if based_ring === nothing
        br = verify_based_ring(labels, unit, Nd)       # rung 0 handles N>1 natively
        br[1] == :PROVED || return br
    else
        _consume_based_ring_domain(loaded, based_ring)
    end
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
    # This is an exact arithmetic route, not a category/family selector.
    # Input completeness and rigidity were checked above on the original data.
    large = any(
        sum(BigInt(Nv(a,b,e)) * Nv(e,c,d) for e in labels) >=
            _MATRIX_COEFFICIENT_FIELD_MIN_DIMENSION
        for a in labels, b in labels, c in labels, d in labels)
    if large || coefficient_home!==nothing
        image = _matrix_coefficient_image(FM; progress=progress,coefficient_home=coefficient_home)
        mapped = Dict(key => Dict(index => image.values[value]
            for (index,value) in block) for (key,block) in FM)
        transported = merge(loaded, (data=(labels,unit,Nd,mapped,loaded.data[5]),))
        return _verify_matrix_equations(
            transported, image.field, image.conjugates; progress=progress)
    end
    _verify_matrix_equations(loaded, QQBAR, nothing; progress=progress)
end

"""Re-establish a faithful exact image of every F coefficient and conjugate.

The shared constructor proposes coordinates. Irreducibility, the exact
primitive-root equation and every original QQBar image are checked here before
number-field zero tests may decide any matrix equation. A supplied process-local
CoefficientHome is equally untrusted; it bypasses only field rediscovery.
"""
function _matrix_coefficient_image(FM; progress=nothing,
        coefficient_home::Union{Nothing,CoefficientFields.CoefficientHome}=nothing)
    original = unique([value for block in values(FM) for value in values(block)])
    inputs = unique(vcat(original, conj.(original), [QQb(0),QQb(1)]))
    started = time_ns()
    native_progress = progress === nothing ? nothing :
        (phase,kind,id,ordinal,count,state;message=nothing) -> progress((
            phase=phase, state=state,
            completed=state=="RETURNED" ? ordinal : max(0,ordinal-1),
            total=count, coordinate=(kind,id,message), orientation="coefficient-field",
            elapsed_nanoseconds=Int(time_ns()-started),
            scientific_authority=false, execution_authority=false,
            resume_authority=false, standalone_authority=false))
    home = coefficient_home===nothing ? CoefficientFields.relative_coefficient_home(inputs;
        progress=native_progress,reduced=true,descriptor=false,keep_relative=true) : coefficient_home
    original_field = home.field === nothing ? Nemo.QQ : home.field
    field = original_field
    embedding_root = home.embedding_root
    to_original = nothing
    # A nonintegral primitive presentation can give otherwise modest inputs
    # enormous rational coordinates. Use the existing exact field isomorphism,
    # not a product cache or another equation path. Final images remain checked
    # against every original QQBar input below, including its conjugate.
    if home.field !== nothing && embedding_root isa QQBarFieldElem &&
            !Hecke.is_defining_polynomial_nice(field)
        field,to_original = _observed_exact_operation(
                progress,"MATRIX_FIELD_PRESENTATION_REDUCTION") do
            scopes=(:Simplify,:AbsNumFieldOrder,:LLL)
            levels=map(Hecke.get_verbosity_level,scopes)
            try
                for scope in scopes
                    Hecke.set_verbosity_level(scope,progress===nothing ? 0 : 1)
                end
                # Native progress must never contaminate canonical JSON stdout.
                redirect_stdout(stderr) do
                    Hecke.simplify(original_field;
                        canonical=false,cached=false,save_LLL_basis=false)
                end
            finally
                for (scope,level) in zip(scopes,levels)
                    Hecke.set_verbosity_level(scope,level)
                end
            end
        end
        Nemo.degree(field)==Nemo.degree(original_field) ||
            error("matrix field presentation changed its degree")
        embedding_root = _observed_exact_operation(
                progress,"MATRIX_REDUCED_EMBEDDING_REPLAY") do
            CoefficientFields.embedded_value(original_field,home.embedding_root,
                to_original(Nemo.gen(field)))
        end
    end
    if home.field !== nothing
        _observed_exact_operation(progress, "MATRIX_COEFFICIENT_FIELD_EMBEDDING") do
            polynomial = Nemo.defining_polynomial(field)
            Nemo.is_irreducible(polynomial) ||
                error("matrix coefficient field is not a field")
            CoefficientFields.is_faithful_embedding(field,embedding_root) ||
                error("matrix coefficient embedding is not faithful")
        end
    end
    polynomial_ring,_ = Nemo.polynomial_ring(Nemo.QQ,"t")
    mapped = Dict{QQBarFieldElem,typeof(field(0))}()
    tracker = start_progress(
        progress,"MATRIX_COEFFICIENT_IMAGE_REPLAY",()->length(inputs))
    for (ordinal,value) in enumerate(inputs)
        _observe_equation_progress_if_due!(tracker,ordinal;
            orientation="exact-coefficient-image")
        coordinate = if haskey(home.val2field,value)
            home.val2field[value]
        else
            polynomial=Nemo.minpoly(polynomial_ring,value)
            Nemo.degree(polynomial)==1 ||
                error("matrix field omitted an exact coefficient")
            original_field(-Nemo.coeff(polynomial,0)/Nemo.coeff(polynomial,1))
        end
        parent(coordinate)===original_field || error("matrix coefficient has another field parent")
        if to_original !== nothing
            transformed=Hecke.preimage(to_original,coordinate)
            to_original(transformed)==coordinate ||
                error("matrix field coordinate transport is not exact")
            coordinate=transformed
        end
        exact = home.field === nothing ? QQb(coordinate) == value :
            CoefficientFields.embedded_value_equals(field,embedding_root,coordinate,value)
        exact || error("matrix coefficient image is not exact")
        mapped[value]=coordinate
        advance_progress!(tracker,ordinal)
    end
    finish_progress!(tracker)
    conjugates=Dict(mapped[value]=>mapped[conj(value)] for value in inputs)
    (field=field,embedding_root=embedding_root,
        values=mapped,conjugates=conjugates)
end

"""Exact square row-isometry; failure alone does not decide invertibility.

Combine equal signed bilinear terms and share exact commutative products only
within this matrix. A full local table falls back to ordinary multiplication;
its capacity never limits coefficients, equations, or mathematical scope.
"""
function _prove_exact_row_isometry(matrix, conjugate_value; advance=nothing,
        maximum_products::Int=32768)
    maximum_products>=0 || error("negative row-isometry product capacity")
    dimension, columns = size(matrix)
    dimension == columns || return false
    dimension == 0 && return true
    zero_value,one_value=zero(matrix[1,1]),one(matrix[1,1])
    representatives=[one_value]
    binding=Dict(one_value=>(1,1),-one_value=>(1,-1),zero_value=>(0,0))
    function identify(value)
        if !haskey(binding,value)
            push!(representatives,value);index=length(representatives)
            binding[value]=(index,1);binding[-value]=(index,-1)
        end
        binding[value]
    end
    left=map(identify,matrix)
    right=map(value->identify(conjugate_value(value)),matrix)
    support=[[column for column in 1:columns if left[row,column][1]!=0]
        for row in 1:dimension]
    products=Dict{Tuple{Int,Int},eltype(representatives)}()
    completed=0
    total=dimension*(dimension+1)÷2
    report(row,other)=advance===nothing ? nothing : try
        advance(row,other,completed,total)
    catch
        nothing
    end
    for row in 1:dimension, other in row:dimension
        report(row,other)
        terms=Dict{Tuple{Int,Int},Int}()
        row==other && (terms[(1,1)]=-1)
        for column in support[row]
            a,s=left[row,column];b,t=right[other,column];b==0 && continue
            key=minmax(a,b);terms[key]=get(terms,key,0)+s*t
        end
        residual=zero_value
        for (key,count) in terms
            count==0 && continue
            a,b=key
            value=if a==1
                representatives[b]
            elseif haskey(products,key)
                products[key]
            else
                product=representatives[a]*representatives[b]
                length(products)<maximum_products && (products[key]=product)
                product
            end
            residual+=count==1 ? value : count==-1 ? -value : count*value
        end
        iszero(residual) || return false
        completed+=1;report(row,other)
    end
    true
end

"""Exact commutative products for one pentagon input row, then discarded.

Unlike the Gram reduction above, this contraction evaluates each contribution
in its original order rather than combining signed bilinear coefficients.
The finite storage capacity always falls back to ordinary exact multiplication.
"""
function _row_product_evaluator(Z, O, maximum_products::Int=32768)
    maximum_products >= 0 || throw(ArgumentError("negative product capacity"))
    maximum_products == 0 && return (a,b)->a*b
    representatives = typeof(Z)[O]
    indices = Dict{typeof(Z),Int}(Z=>0, O=>1, -O=>-1)
    products = Dict{Tuple{Int,Int},typeof(Z)}()
    function intern(value)
        get!(indices, value) do
            negative = -value
            if haskey(indices, negative)
                return -indices[negative]
            end
            push!(representatives, value)
            length(representatives)
        end
    end
    function multiply(a, b)
        ia, ib = intern(a), intern(b)
        (ia == 0 || ib == 0) && return Z
        first, second = minmax(abs(ia), abs(ib))
        key = (first, second)
        value = if first == 1
            representatives[second]
        elseif haskey(products, key)
            products[key]
        else
            result = representatives[first] * representatives[second]
            length(products) < maximum_products && (products[key] = result)
            result
        end
        (ia < 0) == (ib < 0) ? value : -value
    end
    multiply
end

# A function barrier gives both exact representations the same fully typed
# equation loops. The original loaded N and complete F coordinates are retained.
function _verify_matrix_equations(
        loaded, coefficient_field, conjugate_values; progress=nothing)
    labels,unit,Nd,FM,_=loaded.data
    Nv(a,b,c)=get(Nd,(a,b,c),0)
    Nc(a,b,c)=Nv(a,b,c)>0
    positive_outputs=Dict((a,b)=>[c for c in labels if Nc(a,b,c)]
        for a in labels,b in labels)
    positive_right_inputs=Dict((a,e)=>[k for k in labels if Nc(a,k,e)]
        for a in labels,e in labels)
    Z=coefficient_field(0); O=coefficient_field(1)
    function FMel_known_supported(a,b,c,d,e,f,al,be,ga,de)
        a==unit && return (e==b && f==d && be==ga) ? O : Z
        b==unit && return (e==a && f==c && be==de) ? O : Z
        c==unit && return (e==d && f==b && al==de) ? O : Z
        FM[(a,b,c,d,e,f)][(al,be,ga,de)]
    end
    associator_progress=start_progress(
        progress,"MATRIX_ASSOCIATOR_INVERTIBILITY",
        ()->_matrix_associator_invertibility_block_count(labels,Nv))
    exact_isometry_attempts=0
    exact_isometry_certificates=0
    determinant_evaluations=0
    scalar_nonzero_checks=0
    stats()=(scalar_nonzero_checks=scalar_nonzero_checks,
        exact_isometry_attempts=exact_isometry_attempts,
        exact_isometry_certificates=exact_isometry_certificates,
        determinant_evaluations=determinant_evaluations)
    for a in labels,b in labels,c in labels,d in labels
        rows=[(e,al,be) for e in labels for al in 1:Nv(a,b,e) for be in 1:Nv(e,c,d)]
        cols=[(f,ga,de) for f in labels for ga in 1:Nv(b,c,f) for de in 1:Nv(a,f,d)]
        (isempty(rows) || length(rows)!=length(cols)) && continue
        coordinate=(a,b,c,d)
        _observe_equation_progress_if_due!(associator_progress,coordinate;
            orientation="matrix-block-start",block_dimension=length(rows),stats()...)
        entries=[FMel_known_supported(a,b,c,d,r[1],cc[1],r[2],r[3],cc[2],cc[3])
            for r in rows,cc in cols]
        # Field selection and invertibility certificates have different cost
        # boundaries. A scalar needs only a nonzero test; once conjugates are
        # certified, small unitary blocks can avoid costly field inversions
        # just as the largest block does. Failed isometry still requires det.
        if length(rows)>1 && conjugate_values!==nothing
            exact_isometry_attempts+=1
            advance=(row,other,completed,total)->_observe_equation_progress_if_due!(
                associator_progress,(coordinate...,"ROW_PAIR",row,other,
                    "completed_pairs",completed,"total_pairs",total);
                orientation="exact-row-isometry",block_dimension=length(rows),stats()...)
            # Implicit unit blocks create fresh field zero/one values. Their
            # exact conjugates are themselves, regardless of whether a nested
            # field backend hashes them like the transported input instances.
            if _prove_exact_row_isometry(entries,
                    value -> iszero(value) || isone(value) ? value :
                        conjugate_values[value]; advance=advance)
                exact_isometry_certificates+=1
                advance_progress!(associator_progress,coordinate;
                    orientation="exact-row-isometry",block_dimension=length(rows),stats()...)
                continue
            end
        end
        singular=if length(rows)==1
            scalar_nonzero_checks+=1
            iszero(entries[1,1])
        else
            determinant_evaluations+=1
            iszero(det(matrix(coefficient_field,entries)))
        end
        if singular
            fail_progress!(associator_progress,coordinate;
                orientation="matrix-block",block_dimension=length(rows),stats()...)
            return (:DISPROVED,"associator not invertible: [F^{$a,$b,$c}_$d] singular")
        end
        advance_progress!(associator_progress,coordinate;
            orientation="matrix-block",block_dimension=length(rows),stats()...)
    end
    finish_progress!(associator_progress;stats()...)
    # pentagon with multiplicity contractions: for every block (a,b,c,d,e,f|g,k,l) and
    # every external index tuple (m1,m2,m3; n1,r1,r2),
    #   sum_{n2} [F^{fcd}_e]_{(g,m2,m3),(l,n1,n2)} [F^{abl}_e]_{(f,m1,n2),(k,r1,r2)}
    # = sum_{h,s1,s2,t1} [F^{abc}_g]_{(f,m1,m2),(h,s1,s2)} [F^{ahd}_e]_{(g,s2,m3),(k,t1,r2)}
    #                    [F^{bcd}_k]_{(h,s1,t1),(l,n1,r1)}
    pentagon_progress = start_progress(
        progress, "MATRIX_PENTAGON",
        () -> _matrix_pentagon_equation_count(labels, Nv))
    # Index exact nonzero rows of the third RHS factor by its fixed column.
    # Canonical unit entries pass through the same checked accessor. This is
    # support evaluation, not equation pruning: every external predicate below
    # is still visited, including all-zero contractions. Input rows precede
    # l below; the first counterexample follows that traversal, not a canonical
    # ordering of all possible counterexamples.
    rhs_columns = Dict{
        Tuple{String,String,String,String,String,String,Int,Int},
        Vector{Tuple{Int,Int,typeof(Z)}}}()
    function rhs_column(b, c, d, k, h, l, n1, r1)
        get!(rhs_columns, (b, c, d, k, h, l, n1, r1)) do
            column = Tuple{Int,Int,typeof(Z)}[]
            for s1 in 1:Nv(b, c, h), t1 in 1:Nv(h, d, k)
                value = FMel_known_supported(
                    b, c, d, k, h, l, s1, t1, n1, r1)
                iszero(value) || push!(column, (s1, t1, value))
            end
            column
        end
    end
    for a in labels, b in labels, c in labels, d in labels, e in labels
        for f in positive_outputs[(a, b)]
            for g in positive_outputs[(f, c)]
                Nc(g, d, e) || continue
                for k in positive_right_inputs[(a, e)]
                    for m1 in 1:Nv(a, b, f),
                        m2 in 1:Nv(f, c, g),
                        m3 in 1:Nv(g, d, e)
                        # Neither prefix factor depends on (l,n1,r1). Sum s2
                        # once per supported (h,s1,t1,r2), across every l for
                        # this row, then discard the cache before the next row.
                        rhs_prefix_cache = Dict{
                            Tuple{String,Int,Int,Int},typeof(Z)}()
                        product = _row_product_evaluator(Z, O)
                        for l in positive_outputs[(c, d)]
                            Nc(b, l, k) || continue
                            for n1 in 1:Nv(c, d, l),
                                r1 in 1:Nv(b, l, k),
                                r2 in 1:Nv(a, k, e)
                                lhs = Z
                                rhs = Z
                                for n2 in 1:Nv(f, l, e)
                                    first = FMel_known_supported(
                                        f, c, d, e, g, l, m2, m3, n1, n2)
                                    iszero(first) && continue
                                    second = FMel_known_supported(
                                        a, b, l, e, f, k, m1, n2, r1, r2)
                                    iszero(second) || (lhs += product(first, second))
                                end
                                for h in positive_outputs[(b, c)]
                                    (Nc(a, h, g) && Nc(h, d, k)) || continue
                                    for (s1, t1, third) in
                                            rhs_column(b, c, d, k, h, l, n1, r1)
                                        prefix = get!(rhs_prefix_cache, (h, s1, t1, r2)) do
                                            value = Z
                                            for s2 in 1:Nv(a, h, g)
                                                first = FMel_known_supported(
                                                    a, b, c, g, f, h,
                                                    m1, m2, s1, s2)
                                                iszero(first) && continue
                                                second = FMel_known_supported(
                                                    a, h, d, e, g, k,
                                                    s2, m3, t1, r2)
                                                iszero(second) && continue
                                                value += product(first, second)
                                            end
                                            value
                                        end
                                        iszero(prefix) || (rhs += product(prefix, third))
                                    end
                                end
                                coordinate = (
                                    a, b, c, d, e, f, g, k, l,
                                    m1, m2, m3, n1, r1, r2)
                                holds = iszero(lhs - rhs)
                                if !holds
                                    pentagon_progress === nothing ||
                                        fail_progress!(
                                            pentagon_progress, coordinate)
                                    return (
                                        :DISPROVED,
                                        "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l) " *
                                        "idx ($m1,$m2,$m3;$n1,$r1,$r2)")
                                end
                                pentagon_progress === nothing ||
                                    advance_progress!(
                                        pentagon_progress, coordinate)
                            end
                        end
                    end
                end
            end
        end
    end
    finish_progress!(pentagon_progress)
    return (:PROVED, "all pentagon equations hold (multiplicity lane)")
end

function verify_fusion_category_v2(path; progress = nothing,
        coefficient_home::Union{Nothing,CoefficientFields.CoefficientHome}=nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_matrix_spec_envelope(
                input_path; progress = progress),
            path)
    input_error === nothing || return input_error
    _verify_fusion_category_v2_loaded(
        loaded; progress = progress, coefficient_home=coefficient_home)
end

"""Process-local binding of one loaded scalar envelope to a proved based ring."""
struct _VerifiedScalarBasedRingEnvelope{T}
    loaded::T
end

function _certify_scalar_based_ring_loaded(loaded)
    labels, unit, Nd, _, _ = loaded.data
    verdict = verify_based_ring(labels, unit, Nd)
    object = verdict[1] == :PROVED ?
        _VerifiedScalarBasedRingEnvelope(loaded) : nothing
    (verdict = verdict, object = object)
end

function _verify_fusion_category_loaded(
        loaded,
        based_ring::Union{
            Nothing,_VerifiedScalarBasedRingEnvelope,
            _VerifiedBasedRingDomain} = nothing;
        progress = nothing)
    metadata_error = _scalar_metadata_gate(loaded)
    metadata_error === nothing || return metadata_error
    labels, unit, Nd, Ftab, _ = loaded.data
    if based_ring === nothing
        certified = _certify_scalar_based_ring_loaded(loaded)
        certified.object === nothing && return certified.verdict
    elseif based_ring isa _VerifiedScalarBasedRingEnvelope
        based_ring.loaded === loaded ||
            error(
                "based-ring proof state belongs to another loaded " *
                "scalar presentation")
    else
        _consume_based_ring_domain(loaded, based_ring)
    end
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED, "scalar checker does not support fusion multiplicity N>1")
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
    pentagon_progress = start_progress(
        progress, "SCALAR_PENTAGON",
        () -> _scalar_pentagon_equation_count(labels, Nc))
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
                    if !iszero(lhs - rhs)
                        pentagon_progress === nothing ||
                            fail_progress!(
                                pentagon_progress,
                                (a, b, c, d, e, f, g, k, l))
                        return (
                            :DISPROVED,
                            "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)")
                    end
                    pentagon_progress === nothing ||
                        advance_progress!(
                            pentagon_progress,
                            (a, b, c, d, e, f, g, k, l))
                end
            end
        end
    end
    finish_progress!(pentagon_progress)
    return (:PROVED, "all pentagon equations hold")
end

"""In-memory proof state created only by the exact scalar fusion verifier.

This object is process-local and deliberately has no serializer.  It carries
the exact parsed parent used by the successful pentagon check so a batch of R
children can be bound to that same N/F presentation without trusting a
caller-supplied boolean or a persisted cache token.  A fresh process always
rebuilds it from the parent specification.
"""
struct _VerifiedScalarFusionParent{T}
    loaded::T
end

"""Process-local proof state for one exact scalar braided presentation.

Only the exact fusion-plus-hexagon ladder below can construct this value.  It
has no serializer and no persisted-receipt authority; it exists solely so a
same-process deterministic consumer can use the exact table that was just
checked without parsing or checking the presentation again.
"""
struct _VerifiedScalarBraidedObject{T}
    loaded::T
end

function _certify_scalar_fusion_loaded(loaded; progress = nothing)
    verdict = _verify_fusion_category_loaded(
        loaded; progress = progress)
    parent = verdict[1] == :PROVED ?
        _VerifiedScalarFusionParent(loaded) : nothing
    (verdict = verdict, parent = parent)
end

function _prepare_scalar_fusion_parent(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_scalar_spec_envelope(
                input_path; progress = progress),
            path)
    if input_error !== nothing
        return (verdict = input_error, parent = nothing)
    end
    _certify_scalar_fusion_loaded(loaded; progress = progress)
end

verify_fusion_category(path; progress = nothing) =
    _prepare_scalar_fusion_parent(
        path; progress = progress).verdict

function _verify_braided_after_fusion_loaded(
        loaded; progress = nothing)
    labels, unit, Nd, Ftab, Rtab = loaded.data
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
    hexagon_progress = start_progress(
        progress, "SCALAR_HEXAGON",
        () -> _scalar_hexagon_predicate_count(labels, Nc))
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
            if !iszero(lhs1 - rhs1)
                hexagon_progress === nothing ||
                    fail_progress!(
                        hexagon_progress, (a, b, c, d, e, g);
                        orientation = "hexR")
                return (:DISPROVED, "hexR ($a,$b,$c,$d,$e,$g)")
            end
            hexagon_progress === nothing ||
                advance_progress!(
                    hexagon_progress, (a, b, c, d, e, g);
                    orientation = "hexR")
            if !iszero(lhs2 - rhs2)
                hexagon_progress === nothing ||
                    fail_progress!(
                        hexagon_progress, (a, b, c, d, e, g);
                        orientation = "hexRinv")
                return (:DISPROVED, "hexRinv ($a,$b,$c,$d,$e,$g)")
            end
            hexagon_progress === nothing ||
                advance_progress!(
                    hexagon_progress, (a, b, c, d, e, g);
                    orientation = "hexRinv")
        end
    end
    finish_progress!(hexagon_progress)
    return (:PROVED, "both hexagon equations hold")
end

function _verify_braided_loaded(loaded; progress = nothing)
    pentagon = _verify_fusion_category_loaded(
        loaded; progress = progress)
    pentagon[1] == :PROVED || return pentagon
    _verify_braided_after_fusion_loaded(
        loaded; progress = progress)
end

function _certify_scalar_braided_loaded(
        loaded; progress = nothing)
    fusion = _certify_scalar_fusion_loaded(
        loaded; progress = progress)
    if fusion.parent === nothing
        return (
            fusion = fusion.verdict,
            braided = nothing,
            verdict = fusion.verdict,
            object = nothing)
    end
    braided = _verify_braided_after_fusion_loaded(
        fusion.parent.loaded; progress = progress)
    object = braided[1] == :PROVED ?
        _VerifiedScalarBraidedObject(fusion.parent.loaded) : nothing
    (
        fusion = fusion.verdict,
        braided = braided,
        verdict = braided,
        object = object)
end

function _prepare_scalar_braided_object(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_scalar_spec_envelope(
                input_path; progress = progress),
            path)
    if input_error !== nothing
        return (
            fusion = input_error,
            braided = nothing,
            verdict = input_error,
            object = nothing)
    end
    _certify_scalar_braided_loaded(
        loaded; progress = progress)
end

verify_braided(path; progress = nothing) =
    _prepare_scalar_braided_object(
        path; progress = progress).verdict

"""Exact matrix hexagon checker for `spec@v2` and multiplicity `spec@v3`.

The F convention is

    L_(e,alpha,beta) =
        sum_(f,gamma,delta) F[(e,alpha,beta),(f,gamma,delta)]
                               Rtree_(f,gamma,delta),

and the source-row/target-column braiding convention is

    T^{ab}_alpha =
        sum_beta R^{ab}_c[alpha,beta] T^{ba}_beta compose flip_(a,b).

Consequently a vertex-basis change gives
`F' = U_left F U_right^-1` and `R' = U_ab R U_ba^-1`.
The two block equations below reduce entry-for-entry to `verify_braided` when
every fusion multiplicity is one.
"""
function _verify_braided_after_fusion_v2_loaded(
        loaded; progress = nothing)
    labels, unit, Nd, FM, RM = loaded.data
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    Z = QQb(0)
    O = QQb(1)

    for a in labels, b in labels, c in labels
        Nv(a, b, c) == Nv(b, a, c) ||
            return (
                :DISPROVED,
                "braided commutativity: N[$a,$b,$c]=" *
                "$(Nv(a,b,c)) != N[$b,$a,$c]=$(Nv(b,a,c))")
    end

    # Convention-fixed unit blocks may be omitted. If supplied, every entry
    # must equal the exact canonical identity rather than being ignored.
    for ((a, b, c), block) in RM
        for ((row, col), value) in block
            expected =
                (a == unit || b == unit) ?
                (row == col ? O : Z) : nothing
            expected === nothing && continue
            value == expected ||
                return (
                    :INPUT_INVALID,
                    "redundant R-symbol $a|$b|$c|$row|$col " *
                    "contradicts its canonical value")
        end
    end

    Rblocks = Dict{NTuple{3,String},Any}()
    Rinvblocks = Dict{NTuple{3,String},Any}()
    for a in labels, b in labels, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        block = if a == unit || b == unit
            identity_matrix(QQBAR, n)
        else
            raw = get(RM, (a, b, c), nothing)
            raw === nothing &&
                return (
                    :INPUT_INCOMPLETE,
                    "missing R block ($a|$b|$c)")
            for row in 1:n, col in 1:n
                haskey(raw, (row, col)) ||
                    return (
                        :INPUT_INCOMPLETE,
                        "missing R entry ($a|$b|$c|$row|$col)")
            end
            matrix(
                QQBAR,
                [raw[(row, col)]
                 for row in 1:n, col in 1:n])
        end
        iszero(det(block)) &&
            return (
                :DISPROVED,
                "degenerate R block ($a|$b|$c)")
        Rblocks[(a, b, c)] = block
        Rinvblocks[(a, b, c)] = inv(block)
    end
    Rblock(a, b, c) = Rblocks[(a, b, c)]
    Rinvblock(a, b, c) = Rinvblocks[(a, b, c)]

    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 &&
        Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 &&
        Nv(a, f, d) > 0
    function Fentry(a, b, c, d, e, f, al, be, ga, de)
        allowed(a, b, c, d, e, f) || return Z
        a == unit &&
            return (e == b && f == d && be == ga) ? O : Z
        b == unit &&
            return (e == a && f == c && be == de) ? O : Z
        c == unit &&
            return (e == d && f == b && al == de) ? O : Z
        get(
            get(
                FM, (a, b, c, d, e, f),
                Dict{NTuple{4,Int},QQBarFieldElem}()),
            (al, be, ga, de), Z)
    end
    left_paths(a, b, c, d) = [
        (e, al, be)
        for e in labels
        for al in 1:Nv(a, b, e)
        for be in 1:Nv(e, c, d)]
    right_paths(a, b, c, d) = [
        (f, ga, de)
        for f in labels
        for ga in 1:Nv(b, c, f)
        for de in 1:Nv(a, f, d)]
    function Fblock(a, b, c, d, rows, cols)
        matrix(
            QQBAR,
            [Fentry(
                 a, b, c, d,
                 row[1], col[1],
                 row[2], row[3],
                 col[2], col[3])
             for row in rows, col in cols])
    end

    # A channel operator acting on the first multiplicity coordinate of each
    # path, with the second (outer) coordinate held fixed.
    function inner_channel_map(from, to, operator)
        matrix(
            QQBAR,
            [fr[1] == dest[1] && fr[3] == dest[3] ?
                 operator(fr[1])[fr[2], dest[2]] : Z
             for fr in from, dest in to])
    end
    # The middle leg of the hexagon holds the first coordinate fixed and acts
    # on the second multiplicity coordinate.
    function outer_channel_map(from, to, operator)
        matrix(
            QQBAR,
            [fr[1] == dest[1] && fr[2] == dest[2] ?
                 operator(fr[1])[fr[3], dest[3]] : Z
             for fr in from, dest in to])
    end
    function first_difference(
            lhs, rhs, tracker, coordinate, orientation)
        for row in 1:nrows(lhs), col in 1:ncols(lhs)
            entry_coordinate = (coordinate..., row, col)
            if !iszero(lhs[row, col] - rhs[row, col])
                tracker === nothing ||
                    fail_progress!(
                        tracker, entry_coordinate;
                        orientation = orientation)
                return (row, col)
            end
            tracker === nothing ||
                advance_progress!(
                    tracker, entry_coordinate;
                    orientation = orientation)
        end
        nothing
    end

    hexagon_progress = start_progress(
        progress, "MATRIX_HEXAGON",
        () -> _matrix_hexagon_predicate_count(labels, Nv))
    checked = 0
    for a in labels, b in labels, c in labels, d in labels
        # Both equations are matrices from the ((c a) b) path basis to the
        # (a (b c)) path basis.
        initial = left_paths(c, a, b, d)
        isempty(initial) && continue
        ac_rows = left_paths(a, c, b, d)
        ac_cols = right_paths(a, c, b, d)
        final = right_paths(a, b, c, d)
        cab_cols = right_paths(c, a, b, d)
        abc_rows = left_paths(a, b, c, d)
        coordinate = (a, b, c, d)
        if !(
            length(initial) == length(ac_rows) &&
            length(ac_cols) == length(final) &&
            length(cab_cols) == length(abc_rows)
        )
            hexagon_progress === nothing ||
                fail_progress!(
                    hexagon_progress, coordinate;
                    orientation = "path-space-dimensions")
            return (
                :DISPROVED,
                "matrix hexagon path-space dimensions disagree for " *
                "($a,$b,$c,$d)")
        end

        _observe_equation_progress_if_due!(
            hexagon_progress, coordinate;
            orientation = "matrix-block-start")

        F_acb = Fblock(a, c, b, d, ac_rows, ac_cols)
        F_cab = Fblock(c, a, b, d, initial, cab_cols)
        F_abc = Fblock(a, b, c, d, abc_rows, final)

        lhs = inner_channel_map(
                  initial, ac_rows,
                  e -> Rblock(c, a, e)) *
              F_acb *
              inner_channel_map(
                  ac_cols, final,
                  g -> Rblock(c, b, g))
        rhs = F_cab *
              outer_channel_map(
                  cab_cols, abc_rows,
                  f -> Rblock(c, f, d)) *
              F_abc
        mismatch = first_difference(
            lhs, rhs, hexagon_progress, coordinate, "hexR")
        mismatch === nothing ||
            return (
                :DISPROVED,
                "matrix hexR ($a,$b,$c,$d) entry " *
                "($(mismatch[1]),$(mismatch[2]))")

        lhs_inv = inner_channel_map(
                      initial, ac_rows,
                      e -> Rinvblock(a, c, e)) *
                  F_acb *
                  inner_channel_map(
                      ac_cols, final,
                      g -> Rinvblock(b, c, g))
        rhs_inv = F_cab *
                  outer_channel_map(
                      cab_cols, abc_rows,
                      f -> Rinvblock(f, c, d)) *
                  F_abc
        mismatch = first_difference(
            lhs_inv, rhs_inv, hexagon_progress, coordinate, "hexRinv")
        mismatch === nothing ||
            return (
                :DISPROVED,
                "matrix hexRinv ($a,$b,$c,$d) entry " *
                "($(mismatch[1]),$(mismatch[2]))")
        checked += 1
    end
    finish_progress!(hexagon_progress)
    (
        :PROVED,
        "both matrix hexagon equations hold on $checked path-space blocks")
end

function verify_braided_v2(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_matrix_spec_envelope(
                input_path; progress = progress),
            path)
    input_error === nothing || return input_error
    pentagon = _verify_fusion_category_v2_loaded(
        loaded; progress = progress)
    pentagon[1] == :PROVED || return pentagon
    _verify_braided_after_fusion_v2_loaded(
        loaded; progress = progress)
end

# ---- Exact pivotal/spherical refinement predicates (proposal implementation).
#
# scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2
# Bartlett's pairing-convention formula expresses T^i_{jk}, up to the
# irrelevant yanking conjugation, as the product of pivotal indicators and
# the three-apex-associator monodromy in a fair duality basis.  Scalarity and
# the scalar value are invariant under that conjugation, which is exactly what
# the pivotal-structure equation needs.  As with the balancing checker below,
# this predicate is relative to supplied exact F data and must be bound to a
# separately PROVED fusion-parent artifact before product admission.

function _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, gamma)
    br = verify_based_ring(labels, unit, Nd)
    br[1] == :PROVED || return br

    if gamma !== nothing
        gamma isa AbstractDict ||
            return (:INPUT_INVALID,
                    "pivotal/shape: gamma must be a label-indexed dictionary")
        Set(keys(gamma)) == Set(labels) ||
            return (:INPUT_INVALID,
                    "pivotal/shape: gamma must contain exactly one value for every simple label")
        all(v -> v isa QQBarFieldElem, values(gamma)) ||
            return (:INPUT_INVALID,
                    "pivotal/exactness: every gamma value must be an exact QQBar element")
        any(iszero(gamma[a]) for a in labels) &&
            return (:DISPROVED,
                    "pivotal/automorphism: every simple pivotal scalar must be nonzero")
        isone(gamma[unit]) ||
            return (:DISPROVED,
                    "pivotal/unit: the tensor-unit pivotal scalar is not one")
    end

    FM isa AbstractDict ||
        return (:INPUT_INVALID,
                "pivotal/shape: matrix F data must be a block dictionary")
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 && Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 && Nv(a, f, d) > 0

    for (key, block) in FM
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "pivotal/F_shape: every F-block key must be a six-tuple of string labels")
        a, b, c, d, e, f = key
        all(x -> x in labels, key) ||
            return (:INPUT_INVALID,
                    "pivotal/F_index_closure: F[$(join(key, ','))] uses a label outside the basis")
        allowed(a, b, c, d, e, f) ||
            return (:INPUT_INVALID,
                    "pivotal/F_support: F[$(join(key, ','))] is supplied on a forbidden block")
        block isa AbstractDict ||
            return (:INPUT_INVALID,
                    "pivotal/F_shape: F[$(join(key, ','))] must be an entry dictionary")
        for (idx, value) in block
            (idx isa Tuple && length(idx) == 4 &&
             all(i -> i isa Integer && !(i isa Bool), idx)) ||
                return (:INPUT_INVALID,
                        "pivotal/F_shape: every F entry index must be an integer four-tuple")
            al, be, ga, de = idx
            (1 <= al <= Nv(a, b, e) &&
             1 <= be <= Nv(e, c, d) &&
             1 <= ga <= Nv(b, c, f) &&
             1 <= de <= Nv(a, f, d)) ||
                return (:INPUT_INVALID,
                        "pivotal/F_bounds: F[$(join(key, ','))][$al,$be,$ga,$de] is out of range")
            value isa QQBarFieldElem ||
                return (:INPUT_INVALID,
                        "pivotal/exactness: every F entry must be an exact QQBar element")
            expected =
                a == unit ?
                    ((e == b && f == d && be == ga) ? QQb(1) : QQb(0)) :
                b == unit ?
                    ((e == a && f == c && be == de) ? QQb(1) : QQb(0)) :
                c == unit ?
                    ((e == d && f == b && al == de) ? QQb(1) : QQb(0)) :
                nothing
            expected === nothing && continue
            value == expected ||
                return (:INPUT_INVALID,
                        "pivotal/F_unit: redundant unit-leg F entry contradicts the canonical identity")
        end
    end

    function fentry(a, b, c, d, e, f, al, be, ga, de)
        allowed(a, b, c, d, e, f) || return QQb(0)
        a == unit &&
            return (e == b && f == d && be == ga) ? QQb(1) : QQb(0)
        b == unit &&
            return (e == a && f == c && be == de) ? QQb(1) : QQb(0)
        c == unit &&
            return (e == d && f == b && al == de) ? QQb(1) : QQb(0)
        block = get(FM, (a, b, c, d, e, f), nothing)
        block === nothing && return nothing
        get(block, (al, be, ga, de), nothing)
    end

    dual = Dict(
        a => only([b for b in labels if Nv(a, b, unit) == 1])
        for a in labels)

    # In the current skeletal convention the associator bubble
    # F^{a,a*,a}_a[1,1;1,1] is Bartlett's a_a.  Its product with the dual
    # bubble is the inverse paired dimension.  This reconstructs the canonical
    # positive root choice without assuming pseudo-unitarity.
    bubble = Dict{String,QQBarFieldElem}()
    for a in labels
        value = fentry(
            a, dual[a], a, a, unit, unit, 1, 1, 1, 1)
        value === nothing &&
            return (:INPUT_INCOMPLETE,
                    "pivotal/F_complete: missing duality bubble for $a")
        iszero(value) &&
            return (:DISPROVED,
                    "pivotal/rigidity: zero duality bubble for $a")
        bubble[a] = value
    end
    paired_dimension = Dict(
        a => QQb(1) / (bubble[a] * bubble[dual[a]])
        for a in labels)
    all(isreal(paired_dimension[a]) && paired_dimension[a] > 0
        for a in labels) ||
        return (:UNRESOLVED,
                "pivotal/pairing_convention: reconstructed paired dimensions are not positive real")
    fusion_dimension = Dict(
        a => sqrt(paired_dimension[a]) for a in labels)

    # Re-gauge only the one-dimensional duality vertices
    # eta_a : 1 -> a* tensor a.  For each non-self-dual pair, choose the
    # exact ratio that makes both fair-basis associator coefficients +1/d_a.
    # Self-dual coefficients cannot be changed this way; their signs are the
    # pivotal indicators.
    eta_scale = Dict(a => QQb(1) for a in labels)
    seen = Set{String}()
    for a in labels
        a in seen && continue
        b = dual[a]
        push!(seen, a); push!(seen, b)
        a == b && continue
        eta_scale[b] = QQb(1) / (fusion_dimension[a] * bubble[a])
    end
    vertex_scale(a, b, c) =
        c == unit && a == dual[b] ? eta_scale[b] : QQb(1)
    fair_value(a, b, c, d, e, f, al, be, ga, de) = begin
        value = fentry(a, b, c, d, e, f, al, be, ga, de)
        value === nothing && return nothing
        value *
        vertex_scale(a, b, e) * vertex_scale(e, c, d) /
        (vertex_scale(b, c, f) * vertex_scale(a, f, d))
    end
    fair_bubble = Dict(
        a => fair_value(
            a, dual[a], a, a, unit, unit, 1, 1, 1, 1)
        for a in labels)
    all(v -> v !== nothing, values(fair_bubble)) ||
        return (:INPUT_INCOMPLETE,
                "pivotal/F_complete: fair-basis duality bubble is missing")
    for a in labels
        fair_bubble[a] == fair_bubble[dual[a]] ||
            return (:UNRESOLVED,
                    "pivotal/fair_basis: dual associator coefficients did not agree")
        if a != dual[a]
            (isreal(fair_bubble[a]) && fair_bubble[a] > 0 &&
             fair_bubble[a] * fusion_dimension[a] == 1) ||
                return (:UNRESOLVED,
                        "pivotal/fair_basis: non-self-dual coefficient is not the positive reciprocal fusion dimension")
        end
    end

    pivotal_indicator = Dict{String,Int}()
    for a in labels
        if a != dual[a]
            pivotal_indicator[a] = 1
            continue
        end
        sign_value = fair_bubble[a] * fusion_dimension[a]
        if sign_value == 1
            pivotal_indicator[a] = 1
        elseif sign_value == -1
            pivotal_indicator[a] = -1
        else
            return (:UNRESOLVED,
                    "pivotal/indicator: self-dual fair-basis coefficient is not an exact sign")
        end
    end

    missing_apex = Ref("")
    function apex(i, j, k)
        nsource = Nv(j, k, dual[i])
        ntarget = Nv(i, j, dual[k])
        nsource == ntarget ||
            return nothing
        values = QQBarFieldElem[]
        sizehint!(values, ntarget * nsource)
        for beta in 1:ntarget, alpha in 1:nsource
            value = fair_value(
                i, j, k, unit, dual[k], dual[i],
                beta, 1, alpha, 1)
            if value === nothing
                missing_apex[] =
                    "($i|$j|$k|$(dual[k])|$(dual[i])|$beta|$alpha)"
                return nothing
            end
            push!(values, value)
        end
        matrix(QQBAR, ntarget, nsource, values)
    end

    operator_scalar = Dict{
        Tuple{String,String,String},QQBarFieldElem}()
    for j in labels, k in labels, i in labels
        n = Nv(j, k, i)
        n == 0 && continue
        # A_{i*,j,k} = S_{j,k,i*} S_{k,i*,j} S_{i*,j,k}.
        S1 = apex(dual[i], j, k)
        S2 = apex(k, dual[i], j)
        S3 = apex(j, k, dual[i])
        if S1 === nothing || S2 === nothing || S3 === nothing
            if isempty(missing_apex[])
                return (:UNRESOLVED,
                        "pivotal/apex: incompatible apex-associator dimensions")
            else
                return (:INPUT_INCOMPLETE,
                        "pivotal/F_complete: missing apex associator " *
                        missing_apex[])
            end
        end
        A = S3 * S2 * S1
        sign = pivotal_indicator[i] *
               pivotal_indicator[j] *
               pivotal_indicator[k]
        Tconjugate = sign * A
        Iblock = identity_matrix(QQBAR, n)
        Tconjugate * Tconjugate == Iblock ||
            return (:UNRESOLVED,
                    "pivotal/operator_reconstruction: reconstructed block is not an involution on channel ($j|$k|$i)")
        scalar = Tconjugate[1, 1]
        Tconjugate == scalar * Iblock ||
            return (:DISPROVED,
                    "pivotal/coherence: canonical pivotal operator is nonscalar on channel ($j|$k|$i)")
        if gamma !== nothing
            gamma[j] * gamma[k] == gamma[i] * scalar ||
                return (:DISPROVED,
                        "pivotal/coherence: pivotal scalar equation fails on channel ($j|$k|$i)")
        end
        operator_scalar[(j, k, i)] = scalar
    end

    gamma === nothing &&
        return (
            :PROVED,
            "all canonical pivotal-operator blocks were reconstructed exactly",
            Dict{String,Any}(
                "fusion_dimensions" => fusion_dimension,
                "fair_duality_bubbles" => fair_bubble,
                "duality_vertex_fair_gauge" => eta_scale,
                "pivotal_indicators" => pivotal_indicator,
                "pivotal_operator_scalars" => operator_scalar))

    quantum_dimension = Dict(
        a => gamma[a] * fusion_dimension[a] for a in labels)
    spherical = all(
        quantum_dimension[a] == quantum_dimension[dual[a]]
        for a in labels)
    spherical_sign_test = all(
        gamma[a] == 1 || gamma[a] == -1 for a in labels)
    spherical == spherical_sign_test ||
        return (:UNRESOLVED,
                "pivotal/spherical_crosscheck: trace and exact-sign criteria disagree")
    return (
        :PROVED,
        spherical ?
            "all pivotal equations and spherical trace equalities hold" :
            "all pivotal equations hold; left/right simple traces are not equal",
        Dict{String,Any}(
            "pivotal" => true,
            "spherical" => spherical,
            "fusion_dimensions" => fusion_dimension,
            "fair_duality_bubbles" => fair_bubble,
            "duality_vertex_fair_gauge" => eta_scale,
            "quantum_dimensions" => quantum_dimension,
            "pivotal_indicators" => pivotal_indicator,
            "pivotal_operator_scalars" => operator_scalar))
end

"""Verify pivotal/spherical coordinates against matrix-valued exact F data.

This checker reconstructs complete pivotal-operator blocks but does not replace
the independent parent pentagon, invertibility, or rigidity proof.
"""
function verify_pivotal_refinement_v2(labels, unit, Nd, FM, gamma)
    _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, gamma)
end

function _character_rows(
        labels, unit, channel_scalars;
        kind::Symbol)
    equations = NamedTuple[]
    for (channel, constant) in sort!(
            collect(channel_scalars); by = first)
        a, b, c = channel
        row = Dict(label => 0 for label in labels)
        if kind == :pivotal
            row[a] += 1
            row[b] += 1
            row[c] -= 1
        elseif kind == :balancing
            row[c] += 1
            row[a] -= 1
            row[b] -= 1
        else
            error("unsupported refinement character kind")
        end
        filter!(pair -> last(pair) != 0, row)
        push!(
            equations,
            (row = row, constant = constant, channel = channel))
    end
    push!(
        equations,
        (
            row = Dict(unit => 1),
            constant = QQb(1),
            channel = (unit, unit, unit)))
    equations
end

function _refinement_character_matrix(labels, equations)
    labels isa AbstractVector &&
        !isempty(labels) &&
        all(a -> a isa String, labels) &&
        length(Set(labels)) == length(labels) ||
        return (
            nothing, nothing,
            (:INPUT_INVALID,
             "refinement_character/shape: labels must be unique strings"))
    equations isa AbstractVector ||
        return (
            nothing, nothing,
            (:INPUT_INVALID,
             "refinement_character/shape: equations must be an array"))
    isempty(equations) &&
        return (
            nothing, nothing,
            (:INPUT_INCOMPLETE,
             "refinement_character/complete: equation list is empty"))
    label_index = Dict(a => i for (i, a) in enumerate(labels))
    A = Nemo.zero_matrix(
        Nemo.ZZ, length(equations), length(labels))
    constants = QQBarFieldElem[]
    for (i, equation) in enumerate(equations)
        hasproperty(equation, :row) &&
            hasproperty(equation, :constant) ||
            return (
                nothing, nothing,
                (:INPUT_INVALID,
                 "refinement_character/shape: every equation needs row and constant fields"))
        row = equation.row
        row isa AbstractDict ||
            return (
                nothing, nothing,
                (:INPUT_INVALID,
                 "refinement_character/shape: every character row must be a dictionary"))
        for (label, exponent) in row
            label isa String && haskey(label_index, label) ||
                return (
                    nothing, nothing,
                    (:INPUT_INVALID,
                     "refinement_character/index_closure: row uses an unknown label"))
            exponent isa Integer && !(exponent isa Bool) ||
                return (
                    nothing, nothing,
                    (:INPUT_INVALID,
                     "refinement_character/integrality: exponents must be integers"))
            A[i, label_index[label]] += BigInt(exponent)
        end
        equation.constant isa QQBarFieldElem ||
            return (
                nothing, nothing,
                (:INPUT_INVALID,
                 "refinement_character/exactness: constants must be exact QQBar elements"))
        iszero(equation.constant) &&
            return (
                nothing, nothing,
                (:INPUT_INVALID,
                 "refinement_character/torus: character constants must be nonzero"))
        push!(constants, equation.constant)
    end
    A, constants, nothing
end

function _character_relation_constant(constants, relation)
    value = QQb(1)
    for j in eachindex(constants)
        exponent = BigInt(relation[j])
        exponent == 0 ||
            (value *= constants[j]^exponent)
    end
    value
end

"""Independently certify a complete finite list of refinement-character solutions.

The checker never trusts an extractor's Smith transformations. It reconstructs
the full integer row lattice, verifies a complete left-kernel relation basis,
computes the Smith lattice index independently, checks every exact nonzero
assignment against every equation, and compares the distinct assignment count
with that index. A positive-dimensional system remains `UNRESOLVED`.
"""
function verify_refinement_character_solution_list(
        labels, equations, solutions)
    A, constants, input_error =
        _refinement_character_matrix(labels, equations)
    input_error === nothing || return input_error
    solutions isa AbstractVector ||
        return (
            :INPUT_INVALID,
            "refinement_character/shape: solutions must be an array")

    rank = Int(Nemo.rank(A))
    relations = Nemo.kernel(A; side = :left)
    relations * A ==
        Nemo.zero_matrix(
            Nemo.ZZ, Nemo.nrows(relations), Nemo.ncols(A)) ||
        return (
            :UNRESOLVED,
            "refinement_character/replay: integer relation basis failed its kernel identity")
    Nemo.nrows(relations) == Nemo.nrows(A) - rank ||
        return (
            :UNRESOLVED,
            "refinement_character/replay: integer relation basis is incomplete")
    consistent = true
    for i in 1:Nemo.nrows(relations)
        relation = [
            BigInt(relations[i, j])
            for j in 1:length(constants)]
        if _character_relation_constant(constants, relation) != 1
            consistent = false
            break
        end
    end

    if !consistent
        isempty(solutions) ||
            return (
                :DISPROVED,
                "refinement_character/count: inconsistent character relations have supplied solutions")
        return (
            :PROVED,
            "complete exact character relation proves the refinement set empty",
            Dict{String,Any}(
                "dimension" => -1,
                "distinct_points" => BigInt(0),
                "relation_consistency" => "violated"))
    end

    nvariables = length(labels)
    rank == nvariables ||
        return (
            :UNRESOLVED,
            "refinement_character/dimension: exact character system has positive dimension $(nvariables - rank)")
    smith = Nemo.snf(A)
    invariants = [
        abs(BigInt(smith[i, i]))
        for i in 1:nvariables]
    all(>(0), invariants) ||
        return (
            :UNRESOLVED,
            "refinement_character/smith: nonpositive invariant in a full-rank lattice")
    point_count = prod(invariants; init = BigInt(1))

    exact_tuples = Tuple[]
    for (solution_index, solution) in enumerate(solutions)
        solution isa AbstractDict ||
            return (
                :INPUT_INVALID,
                "refinement_character/shape: solution $solution_index is not a dictionary")
        Set(keys(solution)) == Set(labels) ||
            return (
                :INPUT_INVALID,
                "refinement_character/shape: solution $solution_index does not contain exactly the declared labels")
        all(v -> v isa QQBarFieldElem, values(solution)) ||
            return (
                :INPUT_INVALID,
                "refinement_character/exactness: solution $solution_index contains a non-QQBar value")
        any(iszero(solution[a]) for a in labels) &&
            return (
                :DISPROVED,
                "refinement_character/torus: solution $solution_index contains zero")
        for equation in equations
            lhs = QQb(1)
            for (label, exponent) in equation.row
                lhs *= solution[label]^BigInt(exponent)
            end
            lhs == equation.constant ||
                return (
                    :DISPROVED,
                    "refinement_character/equation: solution $solution_index fails an exact character row")
        end
        push!(exact_tuples, Tuple(solution[a] for a in labels))
    end
    length(Set(exact_tuples)) == length(exact_tuples) ||
        return (
            :DISPROVED,
            "refinement_character/distinctness: duplicate exact assignments were supplied")
    BigInt(length(solutions)) == point_count ||
        return (
            :DISPROVED,
            "refinement_character/count: supplied $(length(solutions)) distinct assignments but exact Smith index is $point_count")
    (
        :PROVED,
        "every exact refinement assignment verified and the Smith lattice index proves completeness",
        Dict{String,Any}(
            "dimension" => 0,
            "distinct_points" => point_count,
            "smith_invariants" => invariants,
            "relation_consistency" => "all_trivial"))
end

"""Reconstruct the complete pivotal Laurent-character system from matrix F data."""
function pivotal_character_system_v2(labels, unit, Nd, FM)
    reconstructed =
        _verify_pivotal_refinement_blocks(
            labels, unit, Nd, FM, nothing)
    reconstructed[1] == :PROVED || return reconstructed
    equations = _character_rows(
        labels, unit,
        reconstructed[3]["pivotal_operator_scalars"];
        kind = :pivotal)
    (
        :PROVED,
        "complete pivotal Laurent-character system reconstructed",
        Dict{String,Any}(
            "labels" => copy(labels),
            "equations" => equations,
            "pivotal_indicators" =>
                reconstructed[3]["pivotal_indicators"],
            "fusion_dimensions" =>
                reconstructed[3]["fusion_dimensions"]))
end

"""Scalar multiplicity-free wrapper for `verify_pivotal_refinement_v2`."""
function verify_pivotal_refinement(labels, unit, Nd, Ftab, gamma)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar pivotal checker does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (:INPUT_INVALID,
                "pivotal/shape: scalar F data must be a dictionary")
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "pivotal/F_shape: every scalar F key must be a six-tuple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "pivotal/exactness: every scalar F value must be an exact QQBar element")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, gamma)
end

"""Scalar multiplicity-free pivotal Laurent-character reconstruction."""
function pivotal_character_system(labels, unit, Nd, Ftab)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar pivotal system does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (:INPUT_INVALID,
                "pivotal/shape: scalar F data must be a dictionary")
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "pivotal/F_shape: every scalar F key must be a six-tuple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "pivotal/exactness: every scalar F value must be an exact QQBar element")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    pivotal_character_system_v2(labels, unit, Nd, FM)
end

# ---- Exact balancing/ribbon refinement predicates (proposal implementation).
#
# These functions verify refinement coordinates RELATIVE TO supplied exact
# based-ring and R data.  They do not verify F or the hexagons and therefore
# cannot by themselves promote an unverified proposal to a braided parent.
# A product caller must bind their result to a separately PROVED braided-parent
# artifact.  Keeping that boundary explicit prevents a cheap refinement check
# from silently replacing the full parent checker.

function _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta)
    br = verify_based_ring(labels, unit, Nd)
    br[1] == :PROVED || return br

    if theta !== nothing
        theta isa AbstractDict ||
            return (:INPUT_INVALID,
                    "balancing/shape: theta must be a label-indexed dictionary")
        Set(keys(theta)) == Set(labels) ||
            return (:INPUT_INVALID,
                    "balancing/shape: theta must contain exactly one value for every simple label")
        all(v -> v isa QQBarFieldElem, values(theta)) ||
            return (:INPUT_INVALID,
                    "balancing/exactness: every theta value must be an exact QQBar element")
        any(iszero(theta[a]) for a in labels) &&
            return (:DISPROVED,
                    "balancing/automorphism: every simple twist scalar must be nonzero")
        isone(theta[unit]) ||
            return (:DISPROVED,
                    "balancing/unit: the tensor-unit twist is not one")
    end

    RM isa AbstractDict ||
        return (:INPUT_INVALID,
                "balancing/shape: matrix R data must be a block dictionary")
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    for a in labels, b in labels, c in labels
        Nv(a, b, c) == Nv(b, a, c) ||
            return (:DISPROVED,
                    "balancing/braided_commutativity: N[$a,$b,$c] != N[$b,$a,$c]")
    end

    # The accepted joint-gauge convention writes the braiding as the basis
    # expansion
    #
    #   c_ab(B_ab) = R^{ab}_c B_ba,
    #
    # so the first stored index is the source-basis row and the second is the
    # target-basis column.  This is the unique matrix lift of
    # R' = u_ab R u_ba^-1 from equivalence@v1.  On an admitted braided parent
    # the two dimensions agree, but validating the rectangular orientation
    # first keeps the contract meaningful even for a rejected proposal.
    for (key, block) in RM
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "balancing/R_shape: every R-block key must be a triple of string labels")
        a, b, c = key
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID,
                    "balancing/R_index_closure: R[$a,$b,$c] uses a label outside the basis")
        nsource = Nv(a, b, c)
        ntarget = Nv(b, a, c)
        nsource > 0 ||
            return (:INPUT_INVALID,
                    "balancing/R_support: R[$a,$b,$c] is supplied on a forbidden channel")
        block isa AbstractDict ||
            return (:INPUT_INVALID,
                    "balancing/R_shape: R[$a,$b,$c] must be an entry dictionary")
        for (idx, value) in block
            (idx isa Tuple && length(idx) == 2 &&
             all(i -> i isa Integer && !(i isa Bool), idx)) ||
                return (:INPUT_INVALID,
                        "balancing/R_shape: every R entry index must be an integer pair")
            row, col = idx
            (1 <= row <= nsource && 1 <= col <= ntarget) ||
                return (:INPUT_INVALID,
                        "balancing/R_bounds: R[$a,$b,$c][$row,$col] is outside its source-row/target-column block")
            value isa QQBarFieldElem ||
                return (:INPUT_INVALID,
                        "balancing/exactness: every R entry must be an exact QQBar element")
            if a == unit || b == unit
                expected = row == col ? QQb(1) : QQb(0)
                value == expected ||
                    return (:INPUT_INVALID,
                            "balancing/R_unit: redundant unit-leg R[$a,$b,$c][$row,$col] contradicts the canonical identity")
            end
        end
    end

    function rblock(a, b, c)
        nsource = Nv(a, b, c)
        ntarget = Nv(b, a, c)
        if a == unit || b == unit
            return identity_matrix(QQBAR, nsource)
        end
        block = get(RM, (a, b, c), nothing)
        block === nothing && return nothing
        for row in 1:nsource, col in 1:ntarget
            haskey(block, (row, col)) || return nothing
        end
        matrix(QQBAR, [
            block[(row, col)]
            for row in 1:nsource, col in 1:ntarget])
    end

    monodromy_scalar = Dict{
        Tuple{String,String,String},QQBarFieldElem}()
    for a in labels, b in labels, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        Rab = rblock(a, b, c)
        Rab === nothing &&
            return (:INPUT_INCOMPLETE,
                    "balancing/R_complete: missing R block or entry for ($a|$b|$c)")
        Rba = rblock(b, a, c)
        Rba === nothing &&
            return (:INPUT_INCOMPLETE,
                    "balancing/R_complete: missing reverse R block or entry for ($b|$a|$c)")
        iszero(det(Rab)) &&
            return (:DISPROVED,
                    "balancing/R_invertibility: R[$a,$b,$c] is singular")

        # On the source basis Hom(c,a tensor b), naturality and the balancing identity are the
        # complete matrix equation
        #   theta[c] I = theta[a] theta[b] R^{ab}_c R^{ba}_c.
        # No trace, determinant, or selected entry is a substitute.
        B = Rab * Rba
        Iblock = identity_matrix(QQBAR, n)
        scalar = B[1, 1]
        B == scalar * Iblock ||
            return (:DISPROVED,
                    "balancing/coherence: double braiding is nonscalar on channel ($a|$b|$c)")
        if theta !== nothing
            lhs = theta[c] * Iblock
            rhs = (theta[a] * theta[b]) * B
            lhs == rhs ||
                return (:DISPROVED,
                        "balancing/coherence: twist equation fails on channel ($a|$b|$c)")
        end
        monodromy_scalar[(a, b, c)] = scalar
    end

    theta === nothing &&
        return (
            :PROVED,
            "all exact double-braiding blocks are scalar",
            Dict{String,Any}(
                "monodromy_scalars" => monodromy_scalar))

    dual = Dict(
        a => only([b for b in labels if Nv(a, b, unit) == 1])
        for a in labels)
    ribbon_failures = [
        a for a in labels if theta[dual[a]] != theta[a]]
    ribbon = isempty(ribbon_failures)
    return (
        :PROVED,
        ribbon ?
            "all balancing equations and ribbon duality hold" :
            "all balancing equations hold; ribbon duality fails",
        Dict{String,Any}(
            "balanced" => true,
            "ribbon" => ribbon,
            "ribbon_failure_labels" => ribbon_failures))
end

"""Verify exact matrix-valued balancing data relative to a supplied R table.

`RM[(a,b,c)][(source_row,target_col)]` is the basis-expansion matrix
of `R^{ab}_c`, fixed by the accepted joint gauge law
`R' = U_ab R U_ba^-1`.  This checker owns the complete double-braiding
equation and ribbon duality predicate, but not the parent pentagon or
hexagons.
"""
function verify_balanced_refinement_v2(labels, unit, Nd, RM, theta)
    _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta)
end

"""Reconstruct the complete balancing Laurent-character system from matrix R data."""
function balancing_character_system_v2(labels, unit, Nd, RM)
    reconstructed =
        _verify_balanced_refinement_blocks(
            labels, unit, Nd, RM, nothing)
    reconstructed[1] == :PROVED || return reconstructed
    equations = _character_rows(
        labels, unit,
        reconstructed[3]["monodromy_scalars"];
        kind = :balancing)
    (
        :PROVED,
        "complete balancing Laurent-character system reconstructed",
        Dict{String,Any}(
            "labels" => copy(labels),
            "equations" => equations))
end

"""Scalar multiplicity-free wrapper for `verify_balanced_refinement_v2`."""
function verify_balanced_refinement(labels, unit, Nd, Rtab, theta)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar balancing checker does not support fusion multiplicity N>1")
    Rtab isa AbstractDict ||
        return (:INPUT_INVALID,
                "balancing/shape: scalar R data must be a dictionary")
    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for (key, value) in Rtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "balancing/R_shape: every scalar R key must be a triple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "balancing/exactness: every scalar R value must be an exact QQBar element")
        RM[key] = Dict((1, 1) => value)
    end
    _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta)
end

"""Scalar multiplicity-free balancing Laurent-character reconstruction."""
function balancing_character_system(labels, unit, Nd, Rtab)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar balancing system does not support fusion multiplicity N>1")
    Rtab isa AbstractDict ||
        return (:INPUT_INVALID,
                "balancing/shape: scalar R data must be a dictionary")
    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for (key, value) in Rtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "balancing/R_shape: every scalar R key must be a triple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "balancing/exactness: every scalar R value must be an exact QQBar element")
        RM[key] = Dict((1, 1) => value)
    end
    balancing_character_system_v2(labels, unit, Nd, RM)
end

# ---- Exact balanced-to-Drinfeld-induced-pivotal lineage.
#
# scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30
# EGNO (8.30) fixes
#
#   u_X = (ev_X tensor id) (c_{X,X*} tensor id)
#         (id_X tensor coev_{X*})
#
# with associators inserted coherently.  In the repository's F convention,
# Bartlett pairing convention, and fair duality basis, its simple component is
#
#   u_a = d_a F^{a,a*,a}_{a;1,1} R^{a,a*}_1
#       = p_a R^{a,a*}_1.
#
# The displayed F and R factors are first moved to the same reconstructed fair
# duality basis.  Omitting p_a is wrong on self-dual objects (the exact semion
# control has p_s = -1).  A twist then induces gamma_a = u_a theta_a.  This
# checker derives gamma rather than accepting it from a producer, replays all
# pivotal blocks, and fails closed if ribbon duality and induced sphericality
# disagree.

function verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, RM, theta)
    theta === nothing &&
        return (
            :INPUT_INCOMPLETE,
            "drinfeld/theta_complete: a balanced child must supply every twist coordinate")
    pivotal_base =
        _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, nothing)
    pivotal_base[1] == :PROVED || return pivotal_base

    balanced =
        _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta)
    balanced[1] == :PROVED || return balanced

    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    dual = Dict(
        a => only([b for b in labels if Nv(a, b, unit) == 1])
        for a in labels)
    fusion_dimension = pivotal_base[3]["fusion_dimensions"]
    fair_bubble = pivotal_base[3]["fair_duality_bubbles"]
    fair_gauge = pivotal_base[3]["duality_vertex_fair_gauge"]
    pivotal_indicator = pivotal_base[3]["pivotal_indicators"]

    vertex_scale(a, b, c) =
        c == unit && a == dual[b] ? fair_gauge[b] : QQb(1)
    function presented_unit_braiding(a)
        b = dual[a]
        (a == unit || b == unit) && return QQb(1)
        block = get(RM, (a, b, unit), nothing)
        block === nothing && return nothing
        get(block, (1, 1), nothing)
    end

    fair_unit_braiding = Dict{String,QQBarFieldElem}()
    drinfeld_duality_factor = Dict{String,QQBarFieldElem}()
    drinfeld_scalar = Dict{String,QQBarFieldElem}()
    for a in labels
        b = dual[a]
        raw_braiding = presented_unit_braiding(a)
        raw_braiding === nothing &&
            return (
                :INPUT_INCOMPLETE,
                "drinfeld/R_complete: missing unit-channel braiding for ($a|$b|$unit)")
        fair_braiding =
            vertex_scale(a, b, unit) * raw_braiding /
            vertex_scale(b, a, unit)
        fair_unit_braiding[a] = fair_braiding

        # Keep the full diagrammatic factor in evidence and independently
        # compare it with the pivotal indicator.  This makes a future change
        # to either the F or duality convention fail closed instead of
        # silently changing the induced child.
        duality_factor = fusion_dimension[a] * fair_bubble[a]
        drinfeld_duality_factor[a] = duality_factor
        duality_factor == QQb(pivotal_indicator[a]) ||
            return (
                :UNRESOLVED,
                "drinfeld/convention: fair duality factor and pivotal indicator disagree for $a")
        drinfeld_scalar[a] = duality_factor * fair_braiding
    end

    induced_gamma = Dict(
        a => drinfeld_scalar[a] * theta[a] for a in labels)
    induced_pivotal =
        _verify_pivotal_refinement_blocks(
            labels, unit, Nd, FM, induced_gamma)
    induced_pivotal[1] == :PROVED ||
        return (
            :UNRESOLVED,
            "drinfeld/induced_pivotal: reconstructed coordinates did not replay through the pivotal blocks",
            Dict{String,Any}(
                "drinfeld_lineage_convention" =>
                    DRINFELD_LINEAGE_CONVENTION,
                "lower_pivotal_status" => string(induced_pivotal[1]),
                "lower_pivotal_message" => induced_pivotal[2]))

    ribbon = balanced[3]["ribbon"]
    spherical = induced_pivotal[3]["spherical"]
    ribbon == spherical ||
        return (
            :UNRESOLVED,
            "drinfeld/ribbon_spherical_crosscheck: dual-twist and induced-pivotal predicates disagree",
            Dict{String,Any}(
                "drinfeld_lineage_convention" =>
                    DRINFELD_LINEAGE_CONVENTION,
                "ribbon" => ribbon,
                "induced_pivotal_spherical" => spherical))

    (
        :PROVED,
        ribbon ?
            "balanced child and its Drinfeld-induced spherical pivotal child replay exactly" :
            "balanced non-ribbon child and its Drinfeld-induced nonspherical pivotal child replay exactly",
        Dict{String,Any}(
            "drinfeld_lineage_convention" =>
                DRINFELD_LINEAGE_CONVENTION,
            "authority_scope" =>
                "proposal_only_relative_to_supplied_parent_data",
            "product_authority" => false,
            "balanced" => true,
            "ribbon" => ribbon,
            "induced_pivotal_spherical" => spherical,
            "ribbon_spherical_agreement" => true,
            "fair_unit_channel_braidings" => fair_unit_braiding,
            "drinfeld_duality_factors" => drinfeld_duality_factor,
            "drinfeld_scalars" => drinfeld_scalar,
            "induced_pivotal_coordinates" => induced_gamma,
            "induced_pivotal_quantum_dimensions" =>
                induced_pivotal[3]["quantum_dimensions"],
            "ribbon_failure_labels" =>
                balanced[3]["ribbon_failure_labels"]))
end

"""Multiplicity-free wrapper for exact balanced-to-pivotal lineage replay."""
function verify_balanced_pivotal_lineage(
        labels, unit, Nd, Ftab, Rtab, theta)
    any(n > 1 for n in values(Nd)) &&
        return (
            :UNSUPPORTED,
            "scalar balanced-to-pivotal lineage does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "drinfeld/F_shape: scalar F data must be a dictionary")
    Rtab isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "drinfeld/R_shape: scalar R data must be a dictionary")

    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (
                :INPUT_INVALID,
                "drinfeld/F_shape: every scalar F key must be a six-tuple of string labels")
        value isa QQBarFieldElem ||
            return (
                :INPUT_INVALID,
                "drinfeld/exactness: every scalar F value must be an exact QQBar element")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for (key, value) in Rtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (
                :INPUT_INVALID,
                "drinfeld/R_shape: every scalar R key must be a triple of string labels")
        value isa QQBarFieldElem ||
            return (
                :INPUT_INVALID,
                "drinfeld/exactness: every scalar R value must be an exact QQBar element")
        RM[key] = Dict((1, 1) => value)
    end
    verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, RM, theta)
end

function _normalize_refinement_label_action_group(
        labels, unit, Nd, declared_actions)
    declared_actions isa AbstractVector ||
        return (
            nothing,
            (:INPUT_INVALID,
             "refinement_action/shape: label actions must be an array"))
    isempty(declared_actions) &&
        return (
            nothing,
            (:INPUT_INVALID,
             "refinement_action/group: the declared action group is empty"))
    signatures = Tuple[]
    for (index, action) in enumerate(declared_actions)
        values = if action isa AbstractDict
            Set(keys(action)) == Set(labels) ||
                return (
                    nothing,
                    (:INPUT_INVALID,
                     "refinement_action/shape: action $index does not contain exactly the declared labels"))
            [action[a] for a in labels]
        elseif action isa AbstractVector
            length(action) == length(labels) ||
                return (
                    nothing,
                    (:INPUT_INVALID,
                     "refinement_action/shape: action $index has the wrong length"))
            collect(action)
        else
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/shape: every action must be a label dictionary or ordered image array"))
        end
        all(value -> value isa String, values) ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/shape: every action image must be a string label"))
        Set(values) == Set(labels) ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/permutation: action $index is not a label permutation"))
        values[findfirst(==(unit), labels)] == unit ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/unit: action $index does not fix the tensor unit"))
        sigma = Dict(labels[i] => values[i] for i in eachindex(labels))
        all(
            get(Nd, (a, b, c), 0) ==
            get(Nd, (sigma[a], sigma[b], sigma[c]), 0)
            for a in labels for b in labels for c in labels) ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/fusion: action $index does not preserve the complete fusion tensor"))
        push!(signatures, Tuple(values))
    end
    length(Set(signatures)) == length(signatures) ||
        return (
            nothing,
            (:INPUT_INVALID,
             "refinement_action/distinctness: duplicate label actions were supplied"))

    sort!(signatures)
    signature_set = Set(signatures)
    identity = Tuple(labels)
    identity in signature_set ||
        return (
            nothing,
            (:INPUT_INVALID,
             "refinement_action/group: the identity action is absent"))
    label_index = Dict(a => i for (i, a) in enumerate(labels))
    for sigma in signatures
        inverse_found = false
        for tau in signatures
            product = Tuple(
                sigma[label_index[tau[i]]]
                for i in eachindex(labels))
            product in signature_set ||
                return (
                    nothing,
                    (:INPUT_INVALID,
                     "refinement_action/group: the declared actions are not closed under composition"))
            if product == identity
                reverse_product = Tuple(
                    tau[label_index[sigma[i]]]
                    for i in eachindex(labels))
                reverse_product == identity &&
                    (inverse_found = true)
            end
        end
        inverse_found ||
            return (
                nothing,
                (:INPUT_INVALID,
                 "refinement_action/group: an action has no declared two-sided inverse"))
    end
    (
        [
            Dict(labels[i] => signature[i]
                 for i in eachindex(labels))
            for signature in signatures
        ],
        nothing)
end

"""Verify exact Drinfeld-lineage equivariance for a declared label-action group.

The function reconstructs both complete raw refinement sets from their exact
character systems: the supplied balanced list must attain its Smith count,
and the independently induced pivotal list must attain the pivotal Smith
count.  Every induced coordinate is derived by the convention-locked
Drinfeld checker.  It then checks the complete action graph and the commuting
square on both `u` and `gamma`.

This function deliberately does not decide whether the declared actions are
the parent stabilizer.  Compose it with
`GaugeClasses.classify_refinement_stabilizer_forgetful_map`; absent that
binding, its evidence is only relative to a declared based-ring action.
"""
function verify_balanced_pivotal_action_equivariance_v2(
        labels, unit, Nd, FM, RM,
        balanced_children, declared_actions)
    actions, action_error =
        _normalize_refinement_label_action_group(
            labels, unit, Nd, declared_actions)
    action_error === nothing || return action_error

    balancing_system =
        balancing_character_system_v2(
            labels, unit, Nd, RM)
    balancing_system[1] == :PROVED ||
        return balancing_system
    balanced_completeness =
        verify_refinement_character_solution_list(
            labels,
            balancing_system[3]["equations"],
            balanced_children)
    balanced_completeness[1] == :PROVED ||
        return balanced_completeness

    lineages = Any[]
    induced_pivotal_children = Any[]
    for (index, theta) in enumerate(balanced_children)
        lineage =
            verify_balanced_pivotal_lineage_v2(
                labels, unit, Nd, FM, RM, theta)
        lineage[1] == :PROVED ||
            return (
                :UNRESOLVED,
                "refinement_action/lineage: balanced child $index did not produce a replayed Drinfeld lineage",
                Dict{String,Any}(
                    "lower_status" => string(lineage[1]),
                    "lower_message" => lineage[2]))
        push!(lineages, lineage[3])
        push!(
            induced_pivotal_children,
            lineage[3]["induced_pivotal_coordinates"])
    end

    pivotal_system =
        pivotal_character_system_v2(
            labels, unit, Nd, FM)
    pivotal_system[1] == :PROVED ||
        return pivotal_system
    pivotal_completeness =
        verify_refinement_character_solution_list(
            labels,
            pivotal_system[3]["equations"],
            induced_pivotal_children)
    pivotal_completeness[1] == :PROVED ||
        return (
            :UNRESOLVED,
            "refinement_action/lineage_completeness: induced pivotal children do not replay as the complete pivotal set",
            Dict{String,Any}(
                "lower_status" =>
                    string(pivotal_completeness[1]),
                "lower_message" =>
                    pivotal_completeness[2]))

    balanced_signatures = Dict(
        Tuple(theta[a] for a in labels) => index
        for (index, theta) in enumerate(balanced_children))
    pivotal_signatures = Dict(
        Tuple(gamma[a] for a in labels) => index
        for (index, gamma) in
            enumerate(induced_pivotal_children))
    length(balanced_signatures) == length(balanced_children) ||
        return (
            :UNRESOLVED,
            "refinement_action/internal: balanced signatures lost exact distinctness")
    length(pivotal_signatures) ==
        length(induced_pivotal_children) ||
        return (
            :UNRESOLVED,
            "refinement_action/internal: induced pivotal signatures lost exact distinctness")

    action_edges = Dict{String,Any}[]
    for (action_index, sigma) in enumerate(actions)
        action_values = [sigma[a] for a in labels]
        for (source, theta) in enumerate(balanced_children)
            theta_image =
                Dict(a => theta[sigma[a]] for a in labels)
            target = get(
                balanced_signatures,
                Tuple(theta_image[a] for a in labels), 0)
            target != 0 ||
                return (
                    :DISPROVED,
                    "refinement_action/closure: the complete balanced set is not preserved by declared action $action_index",
                    Dict{String,Any}(
                        "action" => action_values,
                        "source_balanced_child" => source))

            source_u =
                lineages[source]["drinfeld_scalars"]
            target_u =
                lineages[target]["drinfeld_scalars"]
            u_equivariant = all(
                target_u[a] == source_u[sigma[a]]
                for a in labels)
            u_equivariant ||
                return (
                    :UNRESOLVED,
                    "refinement_action/drinfeld_equivariance: reconstructed Drinfeld scalars do not commute with a declared parent action",
                    Dict{String,Any}(
                        "action" => action_values,
                        "source_balanced_child" => source,
                        "target_balanced_child" => target))

            source_gamma =
                induced_pivotal_children[source]
            target_gamma =
                induced_pivotal_children[target]
            expected_gamma =
                Dict(a => source_gamma[sigma[a]]
                     for a in labels)
            gamma_equivariant = all(
                target_gamma[a] == expected_gamma[a]
                for a in labels)
            gamma_equivariant ||
                return (
                    :UNRESOLVED,
                    "refinement_action/pivotal_equivariance: induced pivotal coordinates do not commute with a declared parent action",
                    Dict{String,Any}(
                        "action" => action_values,
                        "source_balanced_child" => source,
                        "target_balanced_child" => target))
            pivotal_target = get(
                pivotal_signatures,
                Tuple(expected_gamma[a] for a in labels),
                0)
            pivotal_target == target ||
                return (
                    :UNRESOLVED,
                    "refinement_action/commuting_square: exact pivotal target lookup disagrees with the balanced target")
            push!(
                action_edges,
                Dict{String,Any}(
                    "action" => action_values,
                    "source_balanced_child" => source,
                    "target_balanced_child" => target,
                    "source_induced_pivotal_child" =>
                        source,
                    "target_induced_pivotal_child" =>
                        pivotal_target))
        end
    end

    (
        :PROVED,
        "complete balanced-to-induced-pivotal set and every declared action square replay exactly",
        Dict{String,Any}(
            "drinfeld_lineage_convention" =>
                DRINFELD_LINEAGE_CONVENTION,
            "authority_scope" =>
                "proposal_only_relative_to_supplied_parent_data_and_declared_based_ring_actions",
            "parent_stabilizer_verified_here" => false,
            "product_authority" => false,
            "complete_balanced_child_count" =>
                length(balanced_children),
            "complete_induced_pivotal_child_count" =>
                length(induced_pivotal_children),
            "balanced_completeness" =>
                balanced_completeness[3],
            "induced_pivotal_completeness" =>
                pivotal_completeness[3],
            "declared_label_actions" => [
                [sigma[a] for a in labels]
                for sigma in actions],
            "induced_pivotal_coordinates" =>
                induced_pivotal_children,
            "raw_balanced_to_induced_pivotal_witnesses" => [
                Dict{String,Any}(
                    "balanced_child" => index,
                    "induced_pivotal_child" => index)
                for index in eachindex(balanced_children)],
            "complete_action_lineage_witnesses" =>
                action_edges))
end

"""Multiplicity-free wrapper for complete Drinfeld action-equivariance replay."""
function verify_balanced_pivotal_action_equivariance(
        labels, unit, Nd, Ftab, Rtab,
        balanced_children, declared_actions)
    any(n > 1 for n in values(Nd)) &&
        return (
            :UNSUPPORTED,
            "scalar Drinfeld action-equivariance does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "refinement_action/F_shape: scalar F data must be a dictionary")
    Rtab isa AbstractDict ||
        return (
            :INPUT_INVALID,
            "refinement_action/R_shape: scalar R data must be a dictionary")

    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key) &&
         value isa QQBarFieldElem) ||
            return (
                :INPUT_INVALID,
                "refinement_action/F_shape: every scalar F entry must be an exact value on a six-label key")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for (key, value) in Rtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key) &&
         value isa QQBarFieldElem) ||
            return (
                :INPUT_INVALID,
                "refinement_action/R_shape: every scalar R entry must be an exact value on a three-label key")
        RM[key] = Dict((1, 1) => value)
    end
    verify_balanced_pivotal_action_equivariance_v2(
        labels, unit, Nd, FM, RM,
        balanced_children, declared_actions)
end

# ---- Exact compatible-unitary metric witness (proposal implementation).
#
# scientific-ref: Yamagami_unitary_F_basis_criterion@doi_10.2969_jmsj_1191593955
# scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3
# Yamagami Section 4 is the primary source for the unitary polygonal/F-matrix
# criterion; Galindo Remark 2.2(ii) records the same criterion.  It says that a
# fusion category is unitarizable
# exactly when bases can be chosen in which every associator matrix is
# unitary.  A positive Gram matrix on every fusion space is the
# basis-independent coordinate form of that criterion.  This checker verifies
# a SUPPLIED witness; failure rejects only that witness and is never a proof
# that no compatible unitary structure exists.
#
# The spec@v2 convention writes F rows in the left-associated tree basis and
# columns in the right-associated tree basis, so F maps right coordinates to
# left coordinates.  With
#
#   H_L = direct_sum_e G_ab^e tensor G_ec^d
#   H_R = direct_sum_f G_bc^f tensor G_af^d,
#
# exact isometry is F^dagger H_L F = H_R.  The accepted R gauge convention
# stores source-basis rows and target-basis columns, hence
# R^dagger G_ab^c R = G_ba^c.

_metric_dagger(M) = transpose(map_entries(conj, M))

function _metric_positive_definite(M)
    M == _metric_dagger(M) || return false
    for k in 1:nrows(M)
        minor = det(M[1:k, 1:k])
        isreal(minor) && minor > 0 || return false
    end
    true
end

function _verify_compatible_unitary_witness_blocks(
        labels, unit, Nd, FM, GM; RM = nothing, progress = nothing)
    br = verify_based_ring(labels, unit, Nd)
    br[1] == :PROVED || return br
    Nv(a, b, c) = get(Nd, (a, b, c), 0)

    GM isa AbstractDict ||
        return (:INPUT_INVALID,
                "unitarity/metric_shape: fusion-space Gram data must be a block dictionary")
    expected_channels = Set(
        (a, b, c) for a in labels for b in labels for c in labels
        if Nv(a, b, c) > 0)
    actual_channels = Set{Tuple{String,String,String}}()
    metric_progress = start_progress(
        progress, "UNITARY_METRIC_POSITIVITY", () -> length(expected_channels))
    for (key, block) in GM
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "unitarity/metric_shape: every Gram key must be a triple of string labels")
        a, b, c = key
        (a in labels && b in labels && c in labels) ||
            return (:INPUT_INVALID,
                    "unitarity/metric_index_closure: G[$a,$b,$c] uses a label outside the basis")
        Nv(a, b, c) > 0 ||
            return (:INPUT_INVALID,
                    "unitarity/metric_support: G[$a,$b,$c] is supplied on a forbidden channel")
        push!(actual_channels, (a, b, c))
        block isa MatElem ||
            return (:INPUT_INVALID,
                    "unitarity/metric_shape: G[$a,$b,$c] must be an exact matrix")
        n = Nv(a, b, c)
        (nrows(block) == n && ncols(block) == n) ||
            return (:INPUT_INVALID,
                    "unitarity/metric_bounds: G[$a,$b,$c] must be a $n-by-$n matrix")
        all(block[row, col] isa QQBarFieldElem
            for row in 1:n for col in 1:n) ||
            return (:INPUT_INVALID,
                    "unitarity/exactness: every Gram entry must be an exact QQBar element")
        _observe_equation_progress_if_due!(metric_progress, key;
            orientation="positive-gram", block_dimension=n)
        if block != _metric_dagger(block)
            fail_progress!(metric_progress, key; orientation="hermitian")
            return (:DISPROVED,
                    "unitarity/metric_hermitian: proposed G[$a,$b,$c] is not Hermitian")
        end
        if !_metric_positive_definite(block)
            fail_progress!(metric_progress, key; orientation="positive-definite")
            return (:DISPROVED,
                    "unitarity/metric_positivity: proposed G[$a,$b,$c] is not positive definite")
        end
        advance_progress!(metric_progress, key; block_dimension=n)
    end
    missing_channels = setdiff(expected_channels, actual_channels)
    if !isempty(missing_channels)
        fail_progress!(metric_progress, first(sort!(collect(missing_channels)));
            orientation="missing-gram")
        return (:INPUT_INCOMPLETE,
                "unitarity/metric_complete: missing Gram block " *
                join(first(sort!(collect(missing_channels))), "|"))
    end

    # The unit-slot bases are fixed by the spec contract, so their metric is
    # fixed as well.  This is a harmless normalization of a positive witness,
    # not a restriction on unitarizability.
    for a in labels
        for key in ((unit, a, a), (a, unit, a))
            if GM[key] != identity_matrix(QQBAR, 1)
                fail_progress!(metric_progress, key; orientation="unit-normalization")
                return (:DISPROVED,
                        "unitarity/unit_normalization: G[$(join(key, ','))] is not the canonical identity")
            end
        end
    end
    finish_progress!(metric_progress)
    identity_metric = all(block == identity_matrix(QQBAR, nrows(block))
        for block in values(GM))

    FM isa AbstractDict ||
        return (:INPUT_INVALID,
                "unitarity/F_shape: matrix F data must be a block dictionary")
    allowed(a, b, c, d, e, f) =
        Nv(a, b, e) > 0 && Nv(e, c, d) > 0 &&
        Nv(b, c, f) > 0 && Nv(a, f, d) > 0
    for (key, block) in FM
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "unitarity/F_shape: every F-block key must be a six-tuple of string labels")
        a, b, c, d, e, f = key
        all(x -> x in labels, key) ||
            return (:INPUT_INVALID,
                    "unitarity/F_index_closure: F[$(join(key, ','))] uses a label outside the basis")
        allowed(a, b, c, d, e, f) ||
            return (:INPUT_INVALID,
                    "unitarity/F_support: F[$(join(key, ','))] is supplied on a forbidden block")
        block isa AbstractDict ||
            return (:INPUT_INVALID,
                    "unitarity/F_shape: F[$(join(key, ','))] must be an entry dictionary")
        for (idx, value) in block
            (idx isa Tuple && length(idx) == 4 &&
             all(i -> i isa Integer && !(i isa Bool), idx)) ||
                return (:INPUT_INVALID,
                        "unitarity/F_shape: every F entry index must be an integer four-tuple")
            al, be, ga, de = idx
            (1 <= al <= Nv(a, b, e) &&
             1 <= be <= Nv(e, c, d) &&
             1 <= ga <= Nv(b, c, f) &&
             1 <= de <= Nv(a, f, d)) ||
                return (:INPUT_INVALID,
                        "unitarity/F_bounds: F[$(join(key, ','))][$al,$be,$ga,$de] is out of range")
            value isa QQBarFieldElem ||
                return (:INPUT_INVALID,
                        "unitarity/exactness: every F entry must be an exact QQBar element")
            expected =
                a == unit ?
                    ((e == b && f == d && be == ga) ? QQb(1) : QQb(0)) :
                b == unit ?
                    ((e == a && f == c && be == de) ? QQb(1) : QQb(0)) :
                c == unit ?
                    ((e == d && f == b && al == de) ? QQb(1) : QQb(0)) :
                nothing
            expected === nothing && continue
            value == expected ||
                return (:INPUT_INVALID,
                        "unitarity/F_unit: redundant unit-leg F entry contradicts the canonical identity")
        end
    end

    function fentry(a, b, c, d, e, f, al, be, ga, de)
        allowed(a, b, c, d, e, f) || return QQb(0)
        a == unit &&
            return (e == b && f == d && be == ga) ? QQb(1) : QQb(0)
        b == unit &&
            return (e == a && f == c && be == de) ? QQb(1) : QQb(0)
        c == unit &&
            return (e == d && f == b && al == de) ? QQb(1) : QQb(0)
        block = get(FM, (a, b, c, d, e, f), nothing)
        block === nothing && return nothing
        get(block, (al, be, ga, de), nothing)
    end

    associator_blocks = 0
    coefficient_image = nothing
    associator_progress = start_progress(progress, "UNITARY_ASSOCIATOR_ISOMETRY",
        () -> _matrix_associator_invertibility_block_count(labels, Nv))
    for a in labels, b in labels, c in labels, d in labels
        left = [
            (e, al, be)
            for e in labels
            for al in 1:Nv(a, b, e)
            for be in 1:Nv(e, c, d)]
        right = [
            (f, ga, de)
            for f in labels
            for ga in 1:Nv(b, c, f)
            for de in 1:Nv(a, f, d)]
        isempty(left) && continue
        coordinate = (a, b, c, d)
        _observe_equation_progress_if_due!(associator_progress, coordinate;
            orientation="matrix-block-start", block_dimension=length(left))
        if length(left) != length(right)
            fail_progress!(associator_progress, coordinate; orientation="dimension")
            return (:DISPROVED,
                    "unitarity/F_dimension: associator block ($a|$b|$c|$d) is not square")
        end

        entries = Matrix{QQBarFieldElem}(undef, length(left), length(right))
        for (i, (e, al, be)) in enumerate(left), (j, (f, ga, de)) in enumerate(right)
            value = fentry(
                a, b, c, d, e, f, al, be, ga, de)
            if value === nothing
                fail_progress!(associator_progress, coordinate; orientation="missing-F")
                return (:INPUT_INCOMPLETE,
                        "unitarity/F_complete: missing F entry " *
                        "($a|$b|$c|$d|$e|$f|$al|$be|$ga|$de)")
            end
            entries[i, j] = value
        end
        isometry = if identity_metric
            # For a square complex matrix, F F† = I iff F† F = I. Reuse
            # the complete exact row-pair kernel, including zero entries;
            # this is not an assumption about an arbitrary vertex gauge.
            advance = (row, other, completed, total) ->
                _observe_equation_progress_if_due!(associator_progress,
                    (coordinate..., "ROW_PAIR", row, other, completed, total);
                    orientation="exact-row-isometry", block_dimension=length(left))
            if length(left) >= _MATRIX_COEFFICIENT_FIELD_MIN_DIMENSION ||
                    coefficient_image !== nothing
                # Reuse the canonical verifier's checked image and its cost
                # threshold. Every original F value and conjugate is replayed;
                # this process-local field is not a saved witness or verdict.
                coefficient_image === nothing && (coefficient_image =
                    _matrix_coefficient_image(FM; progress=progress))
                image = coefficient_image
                _prove_exact_row_isometry(map(value -> image.values[value], entries),
                    value -> image.conjugates[value]; advance=advance)
            else
                _prove_exact_row_isometry(entries, conj; advance=advance)
            end
        else
            Fblock = matrix(QQBAR, entries)
            Hleft = zero_matrix(QQBAR, length(left), length(left))
            for i in eachindex(left), j in eachindex(left)
                ei, ali, bei = left[i]
                ej, alj, bej = left[j]
                ei == ej || continue
                Hleft[i, j] =
                    GM[(a, b, ei)][ali, alj] *
                    GM[(ei, c, d)][bei, bej]
            end
            Hright = zero_matrix(QQBAR, length(right), length(right))
            for i in eachindex(right), j in eachindex(right)
                fi, gai, dei = right[i]
                fj, gaj, dej = right[j]
                fi == fj || continue
                Hright[i, j] =
                    GM[(b, c, fi)][gai, gaj] *
                    GM[(a, fi, d)][dei, dej]
            end
            _metric_dagger(Fblock) * Hleft * Fblock == Hright
        end
        if !isometry
            fail_progress!(associator_progress, coordinate; orientation="F-isometry")
            return (:DISPROVED,
                    "unitarity/F_isometry: proposed metric is not compatible with associator ($a|$b|$c|$d)")
        end
        associator_blocks += 1
        advance_progress!(associator_progress, coordinate; block_dimension=length(left))
    end
    finish_progress!(associator_progress)

    braiding_blocks = 0
    if RM !== nothing
        RM isa AbstractDict ||
            return (:INPUT_INVALID,
                    "unitarity/R_shape: matrix R data must be a block dictionary")
        for a in labels, b in labels, c in labels
            Nv(a, b, c) == Nv(b, a, c) ||
                return (:DISPROVED,
                        "unitarity/braided_commutativity: N[$a,$b,$c] != N[$b,$a,$c]")
        end
        for (key, block) in RM
            (key isa Tuple && length(key) == 3 &&
             all(x -> x isa String, key)) ||
                return (:INPUT_INVALID,
                        "unitarity/R_shape: every R-block key must be a triple of string labels")
            a, b, c = key
            (a in labels && b in labels && c in labels) ||
                return (:INPUT_INVALID,
                        "unitarity/R_index_closure: R[$a,$b,$c] uses a label outside the basis")
            nsource = Nv(a, b, c)
            ntarget = Nv(b, a, c)
            nsource > 0 ||
                return (:INPUT_INVALID,
                        "unitarity/R_support: R[$a,$b,$c] is supplied on a forbidden channel")
            block isa AbstractDict ||
                return (:INPUT_INVALID,
                        "unitarity/R_shape: R[$a,$b,$c] must be an entry dictionary")
            for (idx, value) in block
                (idx isa Tuple && length(idx) == 2 &&
                 all(i -> i isa Integer && !(i isa Bool), idx)) ||
                    return (:INPUT_INVALID,
                            "unitarity/R_shape: every R entry index must be an integer pair")
                row, col = idx
                (1 <= row <= nsource && 1 <= col <= ntarget) ||
                    return (:INPUT_INVALID,
                            "unitarity/R_bounds: R[$a,$b,$c][$row,$col] is outside its source-row/target-column block")
                value isa QQBarFieldElem ||
                    return (:INPUT_INVALID,
                            "unitarity/exactness: every R entry must be an exact QQBar element")
                if a == unit || b == unit
                    expected = row == col ? QQb(1) : QQb(0)
                    value == expected ||
                        return (:INPUT_INVALID,
                                "unitarity/R_unit: redundant unit-leg R entry contradicts the canonical identity")
                end
            end
        end

        function rblock(a, b, c)
            nsource = Nv(a, b, c)
            ntarget = Nv(b, a, c)
            if a == unit || b == unit
                return identity_matrix(QQBAR, nsource)
            end
            block = get(RM, (a, b, c), nothing)
            block === nothing && return nothing
            for row in 1:nsource, col in 1:ntarget
                haskey(block, (row, col)) || return nothing
            end
            matrix(QQBAR, [
                block[(row, col)]
                for row in 1:nsource, col in 1:ntarget])
        end

        braiding_progress = start_progress(progress, "UNITARY_BRAIDING_ISOMETRY",
            () -> length(expected_channels))
        for a in labels, b in labels, c in labels
            Nv(a, b, c) == 0 && continue
            coordinate = (a, b, c)
            _observe_equation_progress_if_due!(braiding_progress, coordinate;
                orientation="R-isometry", block_dimension=Nv(a, b, c))
            Rblock = rblock(a, b, c)
            if Rblock === nothing
                fail_progress!(braiding_progress, coordinate; orientation="missing-R")
                return (:INPUT_INCOMPLETE,
                        "unitarity/R_complete: missing R block or entry for ($a|$b|$c)")
            end
            if _metric_dagger(Rblock) * GM[(a, b, c)] * Rblock != GM[(b, a, c)]
                fail_progress!(braiding_progress, coordinate; orientation="R-isometry")
                return (:DISPROVED,
                        "unitarity/R_isometry: proposed metric is not compatible with braiding ($a|$b|$c)")
            end
            braiding_blocks += 1
            advance_progress!(braiding_progress, coordinate; block_dimension=Nv(a, b, c))
        end
        finish_progress!(braiding_progress)
    end

    (
        :PROVED,
        RM === nothing ?
            "complete positive fusion-space metric makes every associator an exact isometry" :
            "complete positive fusion-space metric makes every associator and braiding block an exact isometry",
        Dict{String,Any}(
            "compatible_unitarity" => true,
            "metric_model" => "fusion_space_gram@v1",
            "conjugation" =>
                "qqbar_standard_complex_conjugation@v1",
            "associator_blocks_checked" => associator_blocks,
            "braiding_blocks_checked" => braiding_blocks,
            "braiding_isometry_checked" => RM !== nothing,
            "negative_scope" =>
                "candidate_witness_only"))
end

"""Verify a complete exact positive metric witness for matrix-valued F/R data.

This is a proposal-only parent witness relative to supplied exact data.  A
PROVED result establishes parent unitarizability only after binding to a
separately verified fusion or braided parent.  Any failure rejects the supplied
metric; it does not prove that no other compatible metric exists and says
nothing by itself about a refinement child.
"""
function verify_compatible_unitary_witness_v2(
        labels, unit, Nd, FM, GM; RM = nothing, progress = nothing)
    _verify_compatible_unitary_witness_blocks(
        labels, unit, Nd, FM, GM; RM = RM, progress = progress)
end

"""Multiplicity-free wrapper for `verify_compatible_unitary_witness_v2`."""
function verify_compatible_unitary_witness(
        labels, unit, Nd, Ftab, Gtab; Rtab = nothing, progress = nothing)
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar compatible-unitary checker does not support fusion multiplicity N>1")
    Ftab isa AbstractDict ||
        return (:INPUT_INVALID,
                "unitarity/F_shape: scalar F data must be a dictionary")
    Gtab isa AbstractDict ||
        return (:INPUT_INVALID,
                "unitarity/metric_shape: scalar Gram data must be a dictionary")
    FM = Dict{
        Tuple{String,String,String,String,String,String},
        Dict{Tuple{Int,Int,Int,Int},QQBarFieldElem}}()
    for (key, value) in Ftab
        (key isa Tuple && length(key) == 6 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "unitarity/F_shape: every scalar F key must be a six-tuple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "unitarity/exactness: every scalar F value must be an exact QQBar element")
        FM[key] = Dict((1, 1, 1, 1) => value)
    end
    GM = Dict{
        Tuple{String,String,String},
        MatElem}()
    for (key, value) in Gtab
        (key isa Tuple && length(key) == 3 &&
         all(x -> x isa String, key)) ||
            return (:INPUT_INVALID,
                    "unitarity/metric_shape: every scalar Gram key must be a triple of string labels")
        value isa QQBarFieldElem ||
            return (:INPUT_INVALID,
                    "unitarity/exactness: every scalar Gram value must be an exact QQBar element")
        GM[key] = matrix(QQBAR, 1, 1, [value])
    end
    RM = if Rtab === nothing
        nothing
    else
        Rtab isa AbstractDict ||
            return (:INPUT_INVALID,
                    "unitarity/R_shape: scalar R data must be a dictionary")
        blocks = Dict{
            Tuple{String,String,String},
            Dict{Tuple{Int,Int},QQBarFieldElem}}()
        for (key, value) in Rtab
            (key isa Tuple && length(key) == 3 &&
             all(x -> x isa String, key)) ||
                return (:INPUT_INVALID,
                        "unitarity/R_shape: every scalar R key must be a triple of string labels")
            value isa QQBarFieldElem ||
                return (:INPUT_INVALID,
                        "unitarity/exactness: every scalar R value must be an exact QQBar element")
            blocks[key] = Dict((1, 1) => value)
        end
        blocks
    end
    _verify_compatible_unitary_witness_blocks(
        labels, unit, Nd, FM, GM; RM = RM, progress = progress)
end

function _classify_unitary_ribbon_child(
        lineage, parent_metric_check::Function)
    lineage[1] == :PROVED || return lineage
    data = lineage[3]
    data["ribbon"] ||
        return (
            :DISPROVED,
            "unitary-ribbon/child_kind: the exact balanced child is not ribbon",
            Dict{String,Any}(
                "child_compatible_unitarity" => "DISPROVED",
                "authority_scope" =>
                    "proposal_only_relative_to_supplied_parent_data",
                "product_authority" => false,
                "obstruction" => "not_a_ribbon_child",
                "drinfeld_lineage_convention" =>
                    data["drinfeld_lineage_convention"]))

    dimensions = data["induced_pivotal_quantum_dimensions"]
    nonreal = sort!([
        label for (label, value) in dimensions if !isreal(value)])
    isempty(nonreal) ||
        return (
            :DISPROVED,
            "unitary-ribbon/nonreal_dimension_obstruction: a unitary ribbon structure cannot have a nonreal simple quantum dimension",
            Dict{String,Any}(
                "child_compatible_unitarity" => "DISPROVED",
                "authority_scope" =>
                    "proposal_only_relative_to_supplied_parent_data",
                "product_authority" => false,
                "obstruction" =>
                    "exact_nonreal_ribbon_quantum_dimension",
                "nonreal_dimension_labels" => nonreal,
                "quantum_dimensions" => dimensions,
                "identification_profile" =>
                    UNITARY_RIBBON_IDENTIFICATION_PROFILE))
    nonpositive = sort!([
        label for (label, value) in dimensions if !(value > 0)])
    isempty(nonpositive) ||
        return (
            :DISPROVED,
            "unitary-ribbon/positive_dimension_obstruction: a unitary ribbon structure cannot have a nonpositive simple quantum dimension",
            Dict{String,Any}(
                "child_compatible_unitarity" => "DISPROVED",
                "authority_scope" =>
                    "proposal_only_relative_to_supplied_parent_data",
                "product_authority" => false,
                "obstruction" =>
                    "exact_nonpositive_ribbon_quantum_dimension",
                "nonpositive_dimension_labels" => nonpositive,
                "quantum_dimensions" => dimensions,
                "identification_profile" =>
                    UNITARY_RIBBON_IDENTIFICATION_PROFILE))

    parent_metric = parent_metric_check()
    if parent_metric[1] in (
            :INPUT_INVALID, :INPUT_INCOMPLETE, :UNSUPPORTED)
        return parent_metric
    elseif parent_metric[1] != :PROVED
        # A rejected candidate metric is not a negative existential result.
        return (
            :UNRESOLVED,
            "unitary-ribbon/parent_metric_witness: the supplied parent metric was rejected, so child compatibility remains unresolved",
            Dict{String,Any}(
                "child_compatible_unitarity" => "UNRESOLVED",
                "authority_scope" =>
                    "proposal_only_relative_to_supplied_parent_data",
                "product_authority" => false,
                "candidate_parent_metric_status" =>
                    string(parent_metric[1]),
                "candidate_parent_metric_message" =>
                    parent_metric[2],
                "negative_scope" =>
                    "rejected_candidate_metric_only"))
    end

    # scientific-ref: Galindo_unitary_braiding_and_ribbon@arxiv_1209_2022v3
    # Galindo Theorem 3.2 makes the verified braiding unitary for the proved
    # unitary parent.  Proposition 3.4 says ribbon structures form a torsor
    # under simple-object signs, and Theorem 3.5 supplies the unique unitary
    # ribbon child.  Exact positivity of every dimension fixes every sign to
    # +1 and therefore identifies this exact enumerated child, rather than
    # merely asserting that some compatible child exists.
    (
        :PROVED,
        "the exact positive-dimensional ribbon child is identified as the unique unitary ribbon child of the supplied unitary parent",
        Dict{String,Any}(
            "parent_unitarizability" => "PROVED",
            "child_compatible_unitarity" => "PROVED",
            "unitary_ribbon_compatibility" => true,
            "authority_scope" =>
                "proposal_only_relative_to_supplied_parent_data",
            "product_authority" => false,
            "identification_profile" =>
                UNITARY_RIBBON_IDENTIFICATION_PROFILE,
            "drinfeld_lineage_convention" =>
                data["drinfeld_lineage_convention"],
            "induced_pivotal_coordinates" =>
                data["induced_pivotal_coordinates"],
            "quantum_dimensions" => dimensions,
            "parent_metric_model" =>
                parent_metric[3]["metric_model"],
            "parent_associator_blocks_checked" =>
                parent_metric[3]["associator_blocks_checked"],
            "parent_braiding_blocks_checked" =>
                parent_metric[3]["braiding_blocks_checked"]))
end

"""Classify one exact ribbon child's compatibility with a supplied parent metric.

The positive path is a theorem-application witness: complete exact parent
metric/F/R isometries plus exact Drinfeld lineage and positive ribbon quantum
dimensions identify the unique unitary ribbon child.  A nonpositive exact
dimension is a child-level obstruction.  Rejection of the supplied metric
leaves the existential compatibility proposition UNRESOLVED.

This remains relative to supplied parent data and has no product identity,
parent-artifact binding, persistent certificate, or release authority.
"""
function verify_unitary_ribbon_child_v2(
        labels, unit, Nd, FM, RM, GM, theta)
    lineage = verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, RM, theta)
    _classify_unitary_ribbon_child(
        lineage,
        () -> verify_compatible_unitary_witness_v2(
            labels, unit, Nd, FM, GM; RM = RM))
end

"""Multiplicity-free wrapper for `verify_unitary_ribbon_child_v2`."""
function verify_unitary_ribbon_child(
        labels, unit, Nd, Ftab, Rtab, Gtab, theta)
    lineage = verify_balanced_pivotal_lineage(
        labels, unit, Nd, Ftab, Rtab, theta)
    _classify_unitary_ribbon_child(
        lineage,
        () -> verify_compatible_unitary_witness(
            labels, unit, Nd, Ftab, Gtab; Rtab = Rtab))
end

"Frobenius-Perron dimension of `a`: the largest real root of the fusion matrix N_a's charpoly."
function perron_dims(labels, unit, Nd; progress = nothing)
    Zx, _ = polynomial_ring(Nemo.ZZ, "x")
    n = length(labels)
    d = Dict{String,QQBarFieldElem}()
    perron_progress = start_progress(
        progress, "MODULAR_CLASSIFICATION_PERRON_ROOTS",
        () -> length(labels))
    for a in labels
        perron_progress === nothing || _emit_equation_progress(
            perron_progress, "OBSERVED";
            coordinate = (a,), orientation = "ROOT_STARTED",
            subject_role = "fusion_matrix")
        Na = zero_matrix(Nemo.ZZ, n, n)
        for (j, b) in enumerate(labels), (k, c) in enumerate(labels)
            Na[j, k] = get(Nd, (a, b, c), 0)
        end
        reals = [r for r in roots(QQBAR, charpoly(Zx, Na)) if isreal(r)]
        if isempty(reals)
            fail_progress!(
                perron_progress, (a,); orientation = "NO_REAL_ROOT",
                subject_role = "fusion_matrix")
            return nothing
        end
        d[a] = maximum(reals)
        advance_progress!(
            perron_progress, (a,); orientation = "ROOT_RETURNED",
            subject_role = "fusion_matrix")
    end
    finish_progress!(perron_progress)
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
function _classify_modular_after_lower_loaded(
        loaded; progress = nothing)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    n = length(labels)
    has_nonunit = any(a != unit for a in labels)
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    Nv(a, b, c) = QQb(get(Nd, (a, b, c), 0))
    FK, _, Z, O = fk_closure(labels, unit, Nc, Ftab)
    dual = Dict{String,String}()                                    # a* : the unique b with N(a,b,1)=1
    for a in labels
        st = [b for b in labels if get(Nd, (a, b, unit), 0) == 1]
        dual[a] = length(st) == 1 ? st[1] : a
    end
    dFP = perron_dims(labels, unit, Nd; progress = progress)
    dFP === nothing && return (:UNRESOLVED, "no positive Perron eigenvector")
    # The individual reciprocal bubble 1/F^{a,a*,a}_a is NOT gauge invariant
    # when a != a*: a general vertex-basis change rescales the a and a*
    # bubbles inversely. The gauge-invariant squared norm is their reciprocal
    # product. Pseudo-unitarity is DEFINED by equality of global and FP
    # dimensions, not by an arbitrary presented pivotal dimension.
    norm_progress = start_progress(
        progress, "MODULAR_CLASSIFICATION_NORMS", () -> 1)
    bub = Dict(a => FK(a, dual[a], a, a, unit, unit) for a in labels)
    if any(iszero(bub[a]) for a in labels)
        fail_progress!(
            norm_progress, ("simple_object_norms",);
            orientation = "ZERO_F_BUBBLE")
        return (:DISPROVED, "rigidity: zero F-bubble")
    end
    norm2 = Dict(a => O / (bub[a] * bub[dual[a]]) for a in labels)
    if !all(isreal(norm2[a]) && norm2[a] > 0 for a in labels)
        fail_progress!(
            norm_progress, ("simple_object_norms",);
            orientation = "NONPOSITIVE_OR_NONREAL")
        return (:UNRESOLVED,
                "the reconstructed simple-object squared norms are not positive real; " *
                "the declared F convention is insufficient for this profile")
    end
    global_dim = sum(norm2[a] for a in labels)
    fp_global_dim = sum(dFP[a]^2 for a in labels)
    pseudo_unitary = global_dim == fp_global_dim
    advance_progress!(
        norm_progress, ("simple_object_norms",);
        orientation = "RETURNED")
    finish_progress!(norm_progress)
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
    transparent = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_MUGER_CENTER") do
        [
            a for a in labels
            if all(!Nc(a, b, c) || isone(R(a, b, c) * R(b, a, c))
                   for b in labels, c in labels)
        ]
    end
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
    theta = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_CANONICAL_TWISTS") do
        Dict(
            a => (
                sum(Nv(a, a, c) * d[c] * R(a, a, c)
                    for c in labels) / d[a])
            for a in labels)
    end
    # Failure of the derived canonical twist to have finite order cannot refute
    # the already-proved braided category. It signals a convention/checker
    # mismatch in this stronger derived profile and therefore fails closed.
    twists_have_finite_order = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_TWIST_ORDERS") do
        all(is_root_of_unity(theta[a]) for a in labels)
    end
    twists_have_finite_order ||
        return (:UNRESOLVED,
                "pseudo-unitary braided category proved, but the reconstructed " *
                "canonical twist was not certified as finite order",
                merge(base_data, Dict("lower_rung" => "braided_pseudounitary")))

    D2, Dtot = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_TOTAL_DIMENSION") do
        exact_squared_dimension = sum(d[a]^2 for a in labels)
        (exact_squared_dimension, sqrt(exact_squared_dimension))
    end
    iszero(Dtot) &&
        return (:UNRESOLVED, "canonical total quantum dimension D^2 = 0", base_data)
    Sij(a, b) = sum(
        Nv(dual[a], b, c) * theta[c] /
            (theta[a] * theta[b]) * d[c]
        for c in labels) / Dtot
    S, Cmat, Tv, cc = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_MODULAR_DATA") do
        exact_s = matrix(
            QQBAR,
            [Sij(labels[i], labels[j]) for i in 1:n, j in 1:n])
        exact_c = matrix(
            QQBAR,
            [labels[j] == dual[labels[i]] ? O : Z
             for i in 1:n, j in 1:n])
        exact_t = [theta[labels[i]] for i in 1:n]
        # e^{2πic/8} (Gauss sum)
        exact_cc = sum(d[a]^2 * theta[a] for a in labels) / Dtot
        (exact_s, exact_c, exact_t, exact_cc)
    end
    # Exact root-of-unity phases are available directly from Calcium.  Preserve
    # both the label-indexed T data and its sorted relabelling-invariant
    # fingerprint as canonical rational strings.  `twist_h` remains a numeric
    # compatibility/display field for verdicts@v1; no scientific equality or
    # catalogue identity decision may depend on it.
    twist_phase, twist_h_exact = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_TWIST_PHASES") do
        exact_phases = Dict(
            a => _root_of_unity_phase(theta[a]) for a in labels)
        (exact_phases, sort(collect(values(exact_phases))))
    end
    twist_h_by_label_exact = Dict(
        a => _rational_string(twist_phase[a]) for a in labels)
    braided_data = merge(copy(base_data), Dict{String,Any}(
        "twist_h" => Float64.(twist_h_exact),
        "twist_h_exact" => _rational_string.(twist_h_exact),
        "twist_h_by_label_exact" => twist_h_by_label_exact))

    # Müger degeneracy is checked directly from the exact double braiding; the
    # derived S determinant is an independent consistency check, not the sole
    # classification oracle.
    s_degenerate = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_S_DETERMINANT") do
        iszero(det(S))
    end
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
    ST = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_ST_MATRIX") do
        S * diagonal_matrix(Tv)
    end
    s_sym = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_S_SYMMETRY") do
        S == transpose(S)
    end
    s2c = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_S_SQUARED") do
        S * S == Cmat
    end
    st3 = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_ST_CUBED") do
        ST * ST * ST == cc * (S * S)
    end
    gok = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_GAUSS_NORM") do
        iszero(cc * conj(cc) - O)
    end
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
    gauss_has_finite_order = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_GAUSS_ORDER") do
        is_root_of_unity(cc)
    end
    gauss_has_finite_order ||
        return (:UNRESOLVED,
                "the exact modular identities hold, but the Gauss anomaly was " *
                "not certified as a root of unity",
                merge(braided_data,
                      Dict("lower_rung" => "nondegenerate_braided_pseudounitary")))
    gauss_phase = _observed_exact_operation(
            progress, "MODULAR_CLASSIFICATION_GAUSS_PHASE") do
        _root_of_unity_phase(cc)
    end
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

"""Verify one exact scalar presentation through its applicable object rungs.

The specification is parsed once.  The based-ring, rigidity, invertibility,
and pentagon predicates run once; if the presentation supplies a braiding (or
is rank one, where the trivial braiding is forced), both hexagons run once;
classification then consumes that already verified lower rung.  ``nothing``
means that a higher rung was not executed after an earlier failure or because
no braiding was supplied.  It is never a scientific verdict.

This entry point certifies only the supplied closed presentation.  It performs
no solution-family exhaustion, equivalence quotient, or category-census
claim.  The standalone public rung functions remain independent differential
and fresh-replay oracles.
"""
function _verify_closed_scalar_loaded(
        loaded; progress = nothing)
    fusion = _verify_fusion_category_loaded(
        loaded; progress = progress)
    fusion[1] == :PROVED || return (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = nothing,
        classification = nothing)

    labels, unit, _, _, Rtab = loaded.data
    has_nonunit = any(label != unit for label in labels)
    braided_applicable = !(isempty(Rtab) && has_nonunit)
    braided = braided_applicable ?
        _verify_braided_after_fusion_loaded(
            loaded; progress = progress) : nothing
    braided !== nothing && braided[1] != :PROVED && return (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = braided,
        classification = nothing)

    (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = braided,
        classification = _classify_modular_after_lower_loaded(
            loaded; progress = progress))
end

function _prepare_closed_scalar_object(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_scalar_spec_envelope(
                input_path; progress = progress),
            path)
    if input_error !== nothing
        return (
            verification = (
                scope = "single_exact_scalar_presentation",
                fusion = input_error,
                braided = nothing,
                classification = nothing),
            loaded = nothing)
    end
    (
        verification = _verify_closed_scalar_loaded(
            loaded; progress = progress),
        loaded = loaded)
end

verify_closed_scalar_object(path; progress = nothing) =
    _prepare_closed_scalar_object(
        path; progress = progress).verification

function _verify_modular_loaded(loaded; progress = nothing)
    labels, unit, _, _, Rtab = loaded.data
    # Verify the complete lower rung before deriving any dimensions or modular
    # data. An invalid presentation must not be masked by a stronger-rung
    # pre-check failure. Rank one has a unique trivial braiding even though its
    # compact R table is empty; for higher rank an empty R table supplies only
    # fusion data.
    has_nonunit = any(a != unit for a in labels)
    lower = if isempty(Rtab) && has_nonunit
        _verify_fusion_category_loaded(loaded; progress = progress)
    else
        _verify_braided_loaded(loaded; progress = progress)
    end
    lower[1] == :PROVED || return lower
    _classify_modular_after_lower_loaded(loaded; progress = progress)
end

function verify_modular(path; progress = nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_scalar_spec_envelope(
                input_path; progress = progress),
            path)
    input_error === nothing || return input_error
    _verify_modular_loaded(loaded; progress = progress)
end

function _scalar_child_matches_parent(
        parent::_VerifiedScalarFusionParent, child_loaded)
    parent_labels, parent_unit, parent_N, parent_F, _ =
        parent.loaded.data
    child_labels, child_unit, child_N, child_F, _ =
        child_loaded.data
    child_labels == parent_labels &&
        child_unit == parent_unit &&
        child_N == parent_N &&
        child_F == parent_F
end

function _verify_modular_child(
        parent::_VerifiedScalarFusionParent, path)
    child_loaded, input_error =
        _safe_load(_load_scalar_spec_envelope, path)
    input_error === nothing ||
        return (verdict = input_error, loaded = nothing)
    metadata_error = _scalar_metadata_gate(child_loaded)
    metadata_error === nothing ||
        return (verdict = metadata_error, loaded = nothing)
    _scalar_child_matches_parent(parent, child_loaded) ||
        return (
            verdict = (
                :INPUT_INVALID,
                "modular child N/F presentation does not exactly match " *
                "its verified fusion parent"),
            loaded = nothing)

    labels, unit, _, _, Rtab = child_loaded.data
    has_nonunit = any(a != unit for a in labels)
    if !(isempty(Rtab) && has_nonunit)
        braided =
            _verify_braided_after_fusion_loaded(child_loaded)
        braided[1] == :PROVED ||
            return (verdict = braided, loaded = child_loaded)
    end
    (
        verdict =
            _classify_modular_after_lower_loaded(child_loaded),
        loaded = child_loaded)
end

function _verify_modular_children(
        parent::_VerifiedScalarFusionParent,
        child_paths::AbstractVector)
    [_verify_modular_child(parent, path) for path in child_paths]
end

"""Verify a batch of scalar R children against one exact fusion parent.

The parent is parsed and its complete based-ring, rigidity, invertibility, and
pentagon ladder is verified once. Each child is then parsed once, required to
carry exactly the same labels, unit, N, and F values, and independently checked
for complete/nondegenerate R data, both hexagons, and every requested modular
classification predicate. Parent failure returns no child verdicts because no
verified reuse boundary exists. The process-local parent proof state is never
serialized; fresh replay reconstructs it from `parent_path`.
"""
function verify_modular_children(
        parent_path, child_paths::AbstractVector)
    prepared = _prepare_scalar_fusion_parent(parent_path)
    prepared.parent === nothing &&
        return (parent = prepared.verdict, children = Any[])
    results =
        _verify_modular_children(prepared.parent, child_paths)
    (
        parent = prepared.verdict,
        children = [result.verdict for result in results])
end
end
