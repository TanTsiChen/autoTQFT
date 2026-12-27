"""Fusion-category (pentagon), braided (hexagon) and modular (S/T, central charge) checkers for the
Julia verifier. Values are decoded exactly in Nemo QQBar. Large matrix equations
use one fully replayed embedded number field; every residual is exact, with no
numerical tolerance. QQBar carries the remaining small and modular checks.
Faithful ports of the Python verify_* checkers. A missing / unrecognised symbol -> INPUT_INCOMPLETE."""
module Verify
include(joinpath(@__DIR__, "SpecIO.jl"))
include(joinpath(@__DIR__, "EquationBlocks.jl"))
include(joinpath(@__DIR__, "ClosedScalar.jl"))
import .ClosedScalar: verify_based_ring, fk_closure, _scalar_metadata_gate,
    _scalar_pentagon_equation_count, _scalar_hexagon_predicate_count,
    verify_braiding as _verify_braided_after_fusion_loaded
import .SpecIO: Exact, SPEC_FIELDS, SPEC_V3_FIELDS, SpecificationInputError,
    VerifierCapabilityError, is_json_integer, load_spec_document, rebuild_exact,
    _exact_fields, _machine_integer, _load_common, _load_spec_v3_scalar_envelope,
    ExactValueDecoder, decode_exact_value!,
    _EquationProgressTracker,
    _EQUATION_PROGRESS_TARGET_CHECKS, _EQUATION_PROGRESS_MIN_INTERVAL_NS,
    _emit_equation_progress, start_progress, advance_progress!, fail_progress!,
    finish_progress!
include(joinpath(@__DIR__, "CoefficientFields.jl"))
using .Exact, Nemo
import JSON
import Hecke
export verify_based_ring, verify_fusion_category, verify_braided,
       verify_category,
       verify_category_from_exact_invariant_artifact,
       check_matrix_fusion_domain,
       verify_braided_v2,
       verify_modular, verify_modular_children, verify_modular_batch,
       verify_closed_scalar_object,
       verify_pivotal_refinement_v2, pivotal_character_system_v2,
       verify_balanced_refinement_v2,
       balancing_character_system_v2,
       verify_balanced_pivotal_lineage_v2,
       verify_balanced_pivotal_action_equivariance_v2,
       verify_compatible_unitary_witness_v2,
       verify_unitary_ribbon_child_v2,
       verify_category_structures_v2,
       verify_unitary_modular_witness_v2,
       refinement_character_matrix, verify_refinement_character_solution_list, rebuild_algnum,
       load_spec_document

const QQBAR = QQBarField()

function _load_complete_category(path; progress=nothing, decoder=nothing, native_field=true)
    document = load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(SpecificationInputError("complete category input requires exact spec@v3"))
    scalar = get(document, "indexing", nothing) == "scalar@v1"
    loaded = scalar ?
        _load_spec_v3_scalar_envelope(path; document=document, progress=progress, native_field=native_field) :
        _load_matrix_spec_envelope(path; document=document, progress=progress,
            read_only=true, decoder=decoder, native_field=native_field)
    scalar, loaded
end

"""Check supplied complete N/F(/R), or R conditional on this exact N/F.

The exact byte/index/basis convention is SpecIO's; descriptive names have no
role. This operation performs neither construction nor classification. It
loads the input once and reuses that same associator for both hexagons. A
dependent call does not prove N/F: the caller owns its positive parent binding.
Failures belong to the current stage and do not erase completed predicates.
"""
function verify_category(path; braided::Bool, dependent::Bool=false, progress=nothing,
        splitting_path=nothing, coefficient_path=nothing, near_group_source=nothing,
        based_ring_cache=nothing)
    dependent && !braided && throw(ArgumentError("conditional R requires braided=true"))
    fusion = braiding = nothing
    stage = dependent ? :braiding : :fusion
    try
        # Category and arithmetic witnesses use the same exact literals. Decode
        # each literal once during intake; neither the memo nor its JSON keys
        # belong to the mathematical kernels or a later verification call.
        scalar, loaded, home = let decoder = coefficient_path === nothing ? nothing : ExactValueDecoder()
            scalar, loaded = _load_complete_category(path; progress=progress, decoder=decoder,
                native_field=coefficient_path===nothing && splitting_path===nothing && near_group_source===nothing)
            !braided && !isempty(loaded.data[5]) &&
                throw(SpecificationInputError("N/F input must not supply an R table"))
            scalar && (splitting_path !== nothing || coefficient_path !== nothing || near_group_source !== nothing) &&
                throw(VerifierCapabilityError("auxiliary matrix witnesses require matrix indexing"))
            dependent && (splitting_path !== nothing || near_group_source !== nothing) &&
                throw(VerifierCapabilityError("conditional R does not use a fusion witness"))
            near_group_source !== nothing && splitting_path !== nothing &&
                throw(VerifierCapabilityError("select one fusion proof route, not two auxiliary witnesses"))
            # Auxiliary coordinates propose arithmetic, not category data. Failed
            # parsing/embedding remains a nonresult of the selected operation.
            home = if coefficient_path === nothing
                nothing
            else
                try
                    started = time_ns()
                    observation = progress === nothing ? nothing :
                        (phase,kind,id,ordinal,count,state;message=nothing) -> progress((
                            phase=phase, state=state, total=count,
                            completed=state=="RETURNED" ? ordinal : max(0,ordinal-1),
                            coordinate=(kind,id,message), orientation="coefficient-coordinates",
                            unique_values=length(decoder.values), cache_hits=decoder.hits,
                            cache_misses=decoder.misses,
                            elapsed_nanoseconds=Int(time_ns()-started)))
                    CoefficientFields.coefficient_home_from_coordinates(
                        load_spec_document(coefficient_path);
                        decode_scalar=x -> decode_exact_value!(decoder, x; read_only=true),
                        progress=observation)
                catch error
                    throw(ErrorException("coefficient coordinates could not be checked: " * sprint(showerror,error)))
                end
            end
            (scalar, loaded, home)
        end
        splittings = if splitting_path === nothing
            nothing
        else
            try
                load_spec_document(splitting_path)
            catch error
                # A malformed optional basis selects the complete generic
                # equations. Operational failures must not trigger fallback.
                error isa SpecificationInputError || rethrow()
                Dict{String,Any}()
            end
        end
        if !dependent
            # The serial batch owns this transient cache. Its exact domain key
            # includes all N data; F/R predicates are never cached. No caller
            # boolean, saved verdict or cross-batch proof is accepted.
            based_ring = if based_ring_cache === nothing
                nothing
            else
                certified = get!(based_ring_cache, _based_ring_domain_key(loaded)) do
                    _certify_based_ring_domain_loaded(loaded)
                end
                certified.domain === nothing && return (fusion=certified.verdict, braiding=nothing)
                certified.domain
            end
            fusion = near_group_source !== nothing ?
                verify_category_from_near_group_source(first(near_group_source), loaded, last(near_group_source);
                    progress=progress, proposed_coefficient_home=home, based_ring=based_ring) :
                scalar ? _verify_fusion_category_loaded(loaded, based_ring; progress=progress) :
                _verify_fusion_category_v2_loaded(loaded, based_ring; progress=progress,
                    splitting_basis=splittings, coefficient_home=home)
        end
        if braided && (dependent || first(fusion) == :PROVED)
            stage = :braiding
            braiding = scalar ? _verify_braided_after_fusion_loaded(loaded; progress=progress) :
                _verify_braided_after_fusion_v2_loaded(loaded; progress=progress, coefficient_home=home)
        end
    catch error
        outcome = error isa SpecificationInputError || error isa Exact.ExactInputError ?
            :INPUT_INVALID : error isa VerifierCapabilityError ? :UNSUPPORTED : :UNRESOLVED
        verdict = (outcome, sprint(showerror, error))
        if stage == :fusion
            fusion = verdict
        else
            braiding = verdict
        end
    end
    (fusion=fusion, braiding=braiding)
end

"""Prove the supplied complete normal-gauge N/F by sufficient reconstruction.

Evans--Gannon Corollary 5 (converse) supplies complete orthonormal binary
inclusions in a strict endomorphism category. The qualified eight-word formulas
are their basis changes, so full binding discharges invertibility and every
pentagon. See the source-theorem coherence qualification in the source-question
report. Source generation alone is not this check: the original supplied N/F,
unit coordinates, rigidity, all source equations and every F entry must agree.
Source equations use the existing faithful common-field arithmetic, whether
coordinates are supplied or constructed; their exact embedding is always checked.

A bad auxiliary source or different gauge is UNRESOLVED, not refutation of
the supplied category. There is no implicit generic fallback. Arithmetic or
implementation failures propagate; no R, identity or novelty is proved here.
"""
function verify_category_from_exact_invariant_artifact(
        source, loaded, path; based_ring=nothing, progress=nothing,
        proposed_coefficient_home=nothing)
    domain = check_matrix_fusion_domain(loaded, based_ring; progress=progress)
    domain === nothing || return domain
    Cuntz = source.CyclicNearGroupCuntzCategory
    validated = try
        Cuntz._run_progress_stage(
                progress, "CUNTZ_INVARIANT_REPLAY", 1) do
            source.load_exact_invariant_artifact(path; progress=progress,
                coefficient_arithmetic=:relative_field,
                proposed_coefficient_home=proposed_coefficient_home)
        end
    catch error
        error isa source.InvariantArtifactRejected || rethrow()
        return (:UNRESOLVED, "near-group source theorem premises did not bind; no generic fallback")
    end
    _verify_near_group_binding(Cuntz, loaded, validated; progress=progress)
end

"""The same sufficient proof, from mathematical source data without an artifact.

The caller selects the qualified source module as implementation, not authority
supplied by a proposal. Original source bytes and selected code belong to the
ordinary retained check. A rejected auxiliary source is a nonresult, never a
refutation of the category and never an implicit expensive generic fallback.
"""
function verify_category_from_near_group_source(source, loaded, path;
        progress=nothing, proposed_coefficient_home=nothing, based_ring=nothing)
    domain = check_matrix_fusion_domain(loaded, based_ring; progress=progress)
    domain === nothing || return domain
    validated = try
        source.load_source(path; progress=progress, proposed_coefficient_home=proposed_coefficient_home)
    catch error
        # This input is an auxiliary witness, not the category presentation.
        # Both JSON decoding and mathematical source failures are nonresults;
        # operational failures keep the outer stage's original diagnosis.
        (error isa source.SourceRejected || error isa SpecificationInputError ||
            error isa Exact.ExactInputError) || rethrow()
        return (:UNRESOLVED, "near-group source theorem premises did not bind; no generic fallback")
    end
    _verify_near_group_binding(source.CyclicNearGroupCuntzCategory, loaded, validated; progress=progress)
end

function _verify_near_group_binding(Cuntz, loaded, validated; progress=nothing)
    labels, unit, N, F, _ = loaded.data
    replay = validated.coefficient_replay
    # Only coefficients actually checked above may use the source field, not
    # unchecked extra entries of an untrusted proposed coefficient home.
    coordinates = replay.coordinates
    checked = Dict{NTuple{3,Cuntz.Exact},Bool}()
    total, matched = 0, true
    expected = Cuntz.visit_normal_gauge_F(validated.invariants;
            progress=progress, phase="NEAR_GROUP_COMPLETE_F_BINDING") do key, indices, amplitude, phase
        supplied = get(F, key, nothing)
        value = supplied === nothing ? nothing : get(supplied, indices, nothing)
        total += 1
        if value === nothing
            matched = false
        else
            # The supplied value is part of the key: a later changed channel
            # cannot inherit the result of another equal expected monomial.
            matched &= get!(checked, (amplitude, phase, value)) do
                if haskey(coordinates, amplitude) && haskey(coordinates, phase)
                    replay.image_equals(coordinates[amplitude] * coordinates[phase], value)
                else
                    # Radicals/combined phases absent from the checked source
                    # keep the original exact arithmetic, never a missing check.
                    amplitude * phase == value
                end
            end
        end
    end
    (labels == expected.labels && unit == expected.unit && N == expected.fusion) ||
        return (:UNRESOLVED, "near-group source and supplied N/labels differ; no generic fallback")
    matched || return (:UNRESOLVED,
        "supplied F is not the complete source normal gauge; no generic fallback")
    (:PROVED, "complete N/F binds the qualified finite-abelian positive-source theorem; " *
        "$total F entries; all pentagons follow by complete basis coherence")
end

const DRINFELD_LINEAGE_CONVENTION =
    "egno-8.30__bartlett-pairing-fair__source-row-r@v1"
const UNITARY_RIBBON_IDENTIFICATION_PROFILE =
    "galindo-3.2-3.4-3.5__positive-dimension-child-identification@v1"
_is_json_number(x) = x isa Real && !(x isa Bool) && isfinite(x)

"A bounded operational cause for retained feedback, not a traceback or verdict."
function failure_detail(error)
    detail = first(split(sprint(showerror, error; context = :limit => true), '\n'; limit = 2))
    detail = replace(detail, r"\b[A-Za-z][A-Za-z0-9+.-]*://\S+" => "<uri>")
    detail = replace(detail, r"(?<![\w])(?:[A-Za-z]:[\\/]|/|~[\\/])[^\s\"'<>]+" => "<path>")
    detail = replace(detail, r"(?i)\b(?:authorization|password|token|api[_-]?key|secret)\s*[:=]\s*\S+" => "<redacted>")
    string(nameof(typeof(error))) * ": " * first(detail, 320)
end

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


# ---- Matrix-valued pentagon rung (D3.2, docs/design/multiplicity.md).
# The spec@v3 multiplicity@v2 index convention is:
# F key a|b|c|d|e|f|al|be|ga|de addresses
# [F^{abc}_d]_{(e,al,be),(f,ga,de)} with al<=N^{ab}_e, be<=N^{ec}_d, ga<=N^{bc}_f,
# de<=N^{af}_d.  At all-indices-1 every formula below degenerates EXACTLY to the scalar
# checker (the complete scalar embedding controls exercise both checkers).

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

"""Load editable coordinates, or a private read-only input for exact verification.

Read-only loads share coefficient representatives and complete singleton blocks
within one call. Kernels must not mutate them. Ordinary mathematical readers
retain independent mutable elements and blocks; neither mode alters the document.
"""
function _load_matrix_spec_envelope(path; document = nothing, progress = nothing,
        read_only::Bool=false, decoder=nothing, native_field=false)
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
    if decoder === nothing || haskey(j, "coefficient_field")
        decoder = ExactValueDecoder(get(j, "coefficient_field", nothing);
            native_field=native_field && all(v isa AbstractDict && !haskey(v, "coeffs")
                for name in ("F", "R") for v in values(j[name])), progress=progress)
    end
    T = valtype(decoder.values)
    label_values = Dict(label => label for label in labels)
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},T}}()
    f_singletons = Dict{T,Dict{NTuple{4,Int},T}}()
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
        base = ntuple(i -> label_values[p[i]], 6)
        haskey(FM, base) && haskey(FM[base], idx) &&
            throw(SpecificationInputError(
                "duplicate logical F-symbol key $k"))
        decoded = decode_exact_value!(
            decoder, x, exact_progress, k;
            orientation = "F", read_only=read_only)
        if read_only && Nv(a,b,e) == Nv(e,c,d) == Nv(b,c,f) == Nv(a,f,d) == 1
            # The full admissible block has one coordinate. Shared blocks
            # belong only to this private read-only verification input.
            FM[base] = get!(f_singletons, decoded) do
                Dict(idx => decoded)
            end
        else
            block = get!(FM, base) do
                Dict{NTuple{4,Int},T}()
            end
            block[idx] = decoded
        end
    end
    RM = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},T}}()
    r_singletons = Dict{T,Dict{NTuple{2,Int},T}}()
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
        base = ntuple(i -> label_values[p[i]], 3)
        haskey(RM, base) && haskey(RM[base], idx) &&
            throw(SpecificationInputError(
                "duplicate logical R-symbol key $k"))
        decoded = decode_exact_value!(
            decoder, x, exact_progress, k;
            orientation = "R", read_only=read_only)
        if read_only && Nv(a,b,c) == Nv(b,a,c) == 1
            RM[base] = get!(r_singletons, decoded) do
                Dict(idx => decoded)
            end
        else
            block = get!(RM, base) do
                Dict{NTuple{2,Int},T}()
            end
            block[idx] = decoded
        end
    end
    finish_progress!(
        exact_progress;
        unique_values = length(decoder.values),
        cache_hits = decoder.hits,
        cache_misses = decoder.misses)
    (
        data = (labels, unit, Nd, FM, RM),
        coefficient_field = decoder.field,
        unrecognised = unrecognised,
        multiplicity_free = multiplicity_free)
end

"""Transport read-only F/R blocks without expanding repeated singleton blocks.

The exact image has already been checked. This representation changes neither
coordinates nor equations; the equation kernels only read these dictionaries.
"""
function _transport_matrix_values(table, image)
    I, T = keytype(valtype(table)), valtype(image)
    blocks = Dict{keytype(table),Dict{I,T}}()
    singletons = Dict{Tuple{I,T},Dict{I,T}}()
    for (base, block) in table
        blocks[base] = if length(block) == 1
            index, value = only(block)
            mapped = image[value]
            get!(singletons, (index, mapped)) do
                Dict(index => mapped)
            end
        else
            Dict(index => image[value] for (index,value) in block)
        end
    end
    blocks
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
    # Omitted and explicit zeros are one coefficient function, including for
    # in-memory inputs. Own mutable integers without expanding rank^3 zeros.
    (copy(labels), unit, Dict(key => deepcopy(BigInt(n)) for (key, n) in Nd if !iszero(n)))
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

# Representation choice only; all equations and determinant fallback remain.
const _MATRIX_COEFFICIENT_FIELD_MIN_DIMENSION = 16
# A large number of small blocks can dominate just as much as one large block.
# This is a measured arithmetic heuristic, not an equation or resource bound.
const _MATRIX_COEFFICIENT_FIELD_MIN_PREDICATES = 1_000_000

"""Count the complete nonunit F domain by joining the two fusion trees.

For each (a,b,c,d), the block has dim((ab)c -> d) * dim(a(bc) -> d)
entries. This does not assume associativity or discard zero-valued entries.
Once all supplied coordinates are distinct and admissible, equal cardinality
proves completeness without visiting labels^6 or expanding multiplicity indices.
"""
function _matrix_f_coordinate_count(labels, unit, Nd; progress=nothing)
    products = Dict{Tuple{String,String},Dict{String,Int}}()
    for ((a,b,c), n) in Nd
        n > 0 && (get!(products, (a,b), Dict{String,Int}())[c] = n)
    end
    empty_product = Dict{String,Int}()
    outputs(a,b) = get(products, (a,b), empty_product)
    nonunit = filter(!=(unit), labels)
    tracker = start_progress(progress, "MATRIX_F_COORDINATE_COUNT", () -> BigInt(length(nonunit))^3)
    total = BigInt(0)
    for a in nonunit, b in nonunit, c in nonunit
        left, right = Dict{String,BigInt}(), Dict{String,BigInt}()
        for (e, nab) in outputs(a,b), (d, nec) in outputs(e,c)
            left[d] = get(left,d,BigInt(0)) + BigInt(nab)*nec
        end
        for (f, nbc) in outputs(b,c), (d, naf) in outputs(a,f)
            right[d] = get(right,d,BigInt(0)) + BigInt(nbc)*naf
        end
        total += sum(size*get(right,d,BigInt(0)) for (d,size) in left; init=BigInt(0))
        advance_progress!(tracker, (a,b,c))
    end
    finish_progress!(tracker)
    total
end

"""Check complete N/F, normalized units and rigidity before a coherence proof.

Return the first non-proof, or nothing. Both direct equations and a qualified
source theorem must consume these same actual input checks.
"""
function check_matrix_fusion_domain(
        loaded,
        based_ring::Union{Nothing,_VerifiedBasedRingDomain} = nothing;
        progress = nothing)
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
    field = get(loaded, :coefficient_field, nothing)
    field = field === nothing ? QQBAR : field
    Z = field(0); O = field(1)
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
    expected_coordinates = _matrix_f_coordinate_count(labels, unit, Nd; progress=progress)
    supplied_coordinates = sum(BigInt(length(block)) for (base,block) in FM
        if unit ∉ base[1:3]; init=BigInt(0))
    supplied_coordinates == expected_coordinates ||
        return (:INPUT_INCOMPLETE,
                "complete matrix F domain has $supplied_coordinates/$expected_coordinates admissible nonunit entries")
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
    nothing
end

function _verify_fusion_category_v2_loaded(
        loaded,
        based_ring::Union{Nothing,_VerifiedBasedRingDomain} = nothing;
        progress = nothing, coefficient_home::Union{Nothing,CoefficientFields.CoefficientHome} = nothing,
        splitting_basis = nothing)
    domain = check_matrix_fusion_domain(loaded, based_ring; progress=progress)
    domain === nothing || return domain
    labels, unit, Nd, FM, _ = loaded.data
    Nv(a,b,c) = get(Nd,(a,b,c),0)
    # Honour explicitly supplied arithmetic/basis routes, including their
    # existing input-image checks. Tensor inference needs no auxiliary data.
    tensor = coefficient_home===nothing && splitting_basis===nothing ?
        _try_tensor_fusion(loaded; progress=progress) : nothing
    tensor === nothing || return tensor
    certificate = splitting_basis === nothing ? nothing :
        _try_complete_splitting_basis(loaded, splitting_basis; progress=progress)
    if certificate !== nothing
        # Complete binary bases and all triple equalities identify F with
        # invertible changes of basis, not just solutions of the pentagon.
        # No second F transport, determinant pass or unused pentagon count.
        ambient=certificate.associator_group_order==0 ? "" :
            ", checked graded associator on $(certificate.associator_group_order) group elements"
        return (:PROVED,"all pentagon equations hold (multiplicity lane; complete splitting basis, " *
            "$(certificate.triple_blocks) triple blocks, $(certificate.scalar_equalities) scalar equalities$ambient)")
    end
    # This is an exact arithmetic route, not a category/family selector.
    # Input completeness and rigidity were checked above on the original data.
    large = any(
        sum(BigInt(Nv(a,b,e)) * Nv(e,c,d) for e in labels) >=
            _MATRIX_COEFFICIENT_FIELD_MIN_DIMENSION
        for a in labels, b in labels, c in labels, d in labels)
    pentagon_count = _observed_exact_operation(progress, "MATRIX_PENTAGON_COUNT") do
        _matrix_pentagon_equation_count(labels, Nv)
    end
    field = get(loaded, :coefficient_field, nothing)
    field === nothing || return _verify_matrix_equations(
        loaded, field, nothing; progress=progress, pentagon_count=pentagon_count)
    if large || pentagon_count >= _MATRIX_COEFFICIENT_FIELD_MIN_PREDICATES || coefficient_home!==nothing
        image = _matrix_coefficient_image(FM; progress=progress,coefficient_home=coefficient_home)
        mapped = _transport_matrix_values(FM, image.values)
        transported = merge(loaded, (data=(labels,unit,Nd,mapped,loaded.data[5]),))
        return _verify_matrix_equations(
            transported, image.field, image.conjugates; progress=progress,
            pentagon_count=pentagon_count)
    end
    _verify_matrix_equations(loaded, QQBAR, nothing; progress=progress, pentagon_count=pentagon_count)
end

"""Prove a complete matrix presentation by exact tensor factorization.

Product-shaped labels are only a hint. The full Cartesian object bijection,
every fusion coefficient, every F coordinate (including zeros and unit-slot
identities), and both restricted fusion categories must check. Tensor products
and path-basis permutations then give invertibility and the pentagon; R still
goes through the complete braided verifier. A failed hint selects the generic
proof, never a negative category claim. See the tensor-product proof section
in docs/design/multiplicity.md.

Caller precondition: the original based ring, complete F domain, redundant
unit entries and rigidity have already been checked on these same data.
# scientific-ref: EGNO_reverse_braiding_deligne_product@tensor_categories_2015
"""
function _try_tensor_fusion(loaded; progress=nothing)
    labels, unit, Nd, FM, RM = loaded.data
    components = Dict{String,NTuple{2,String}}()
    for label in labels
        pair = nothing
        if startswith(label, "[")
            pair = try
                SpecIO.parse_exact_json(label; description="product-label hint")
            catch error
                error isa SpecificationInputError || rethrow()
                nothing
            end
        end
        if !(pair isa AbstractVector && length(pair)==2 &&
                all(x -> x isa String && !isempty(x), pair))
            pair = split(label, '*')
            length(pair)==2 && all(!isempty, pair) || return nothing
        end
        components[label] = (String(pair[1]), String(pair[2]))
    end
    factor_labels = ntuple(k -> unique([components[x][k] for x in labels]), 2)
    all(xs -> 1 < length(xs) < length(labels), factor_labels) || return nothing
    reverse = Dict(pair => label for (label,pair) in components)
    length(reverse)==length(labels)==BigInt(length(factor_labels[1]))*length(factor_labels[2]) ||
        return nothing
    units = components[unit]
    factors = ntuple(2) do k
        slice = Dict(x => components[x][k] for x in labels
                     if components[x][3-k]==units[3-k])
        n = Dict(ntuple(i -> slice[key[i]], 3) => m for (key,m) in Nd
                 if all(x -> haskey(slice,x), key))
        f = Dict(ntuple(i -> slice[key[i]], 6) => block for (key,block) in FM
                 if all(x -> haskey(slice,x), key))
        merge(loaded, (data=(factor_labels[k],units[k],n,f,empty(RM)),
                       multiplicity_free=all(m -> m<=1, values(n))))
    end
    nleft, nright = factors[1].data[3], factors[2].data[3]
    support = BigInt(count(>(0),values(nleft)))*count(>(0),values(nright))
    count(>(0),values(Nd))==support || return nothing
    nprogress = start_progress(progress,"TENSOR_FUSION_COEFFICIENTS",()->support)
    for (left,mleft) in nleft, (right,mright) in nright
        mleft>0 && mright>0 || continue
        key = ntuple(k -> reverse[(left[k],right[k])], 3)
        if get(Nd,key,0) != BigInt(mleft)*mright
            fail_progress!(nprogress,key; orientation="NOT_FACTORED")
            return nothing
        end
        advance_progress!(nprogress,key)
    end
    finish_progress!(nprogress)
    field = get(loaded, :coefficient_field, nothing)
    field = field === nothing ? QQBAR : field
    Z, O = field(0), field(1)
    function entry(factor, key, index)
        _, u, n, f, _ = factor.data
        a,b,c,d,e,g = key
        al,be,ga,de = index
        a==u && return (e==b && g==d && be==ga) ? O : Z
        b==u && return (e==a && g==c && be==de) ? O : Z
        c==u && return (e==d && g==b && al==de) ? O : Z
        block = get(f,key,nothing)
        block===nothing ? nothing : get(block,index,nothing)
    end
    coordinates = sum(length,values(FM);init=0)
    fprogress = start_progress(progress,"TENSOR_ASSOCIATOR_COORDINATES",()->coordinates)
    T = typeof(O)
    products = Dict{Tuple{T,T},T}()
    for (base,block) in FM
        left = ntuple(k -> components[base[k]][1], 6)
        right = ntuple(k -> components[base[k]][2], 6)
        a,b,c,d,e,f = right
        widths = (get(nright,(a,b,e),0), get(nright,(e,c,d),0),
                  get(nright,(b,c,f),0), get(nright,(a,f,d),0))
        all(>(0),widths) || return nothing
        for (index,value) in block
            li = ntuple(k -> div(index[k]-1,widths[k])+1, 4)
            ri = ntuple(k -> mod(index[k]-1,widths[k])+1, 4)
            lv, rv = entry(factors[1],left,li), entry(factors[2],right,ri)
            expected = (lv===nothing || rv===nothing) ? nothing :
                get!(products,(lv,rv)) do
                    lv*rv
                end
            if value != expected
                fail_progress!(fprogress,(base...,index...); orientation="NOT_FACTORED")
                return nothing
            end
            advance_progress!(fprogress,(base...,index...))
        end
    end
    finish_progress!(fprogress)
    for k in 1:2
        proof = _observed_exact_operation(progress,"TENSOR_FACTOR_$k") do
            # Ranks strictly decrease, including recursively encoded products.
            _verify_fusion_category_v2_loaded(factors[k];progress=progress)
        end
        proof[1]==:PROVED || return nothing
    end
    (:PROVED, "complete tensor factorization: ranks " *
        "$(length(factor_labels[1])) × $(length(factor_labels[2])), " *
        "$support fusion coefficients and $coordinates supplied F coordinates; " *
        "both complete fusion factors verified")
end

struct _SplittingBasisRejected <: Exception
    detail::String
end

"""Check a sufficient fusion certificate, not a family or unitarity claim.

Every binary splitting is a basis, and every supplied F is its exact triple
change of basis, so each F block is invertible. The ambient category is ordinary vector spaces, or graded
vector spaces with a fully checked finite-group associator. Both four-leaf
pentagon paths then express the same basis change. False auxiliary premises select the
generic route; they do not refute the category. The caller checks the original
input, C1 and rigidity first; all R obligations remain separate.
See docs/design/multiplicity.md#complete-splitting-basis-certificates.
"""
function _try_complete_splitting_basis(loaded, data; progress=nothing)
    tracker = start_progress(progress,"COMPLETE_SPLITTING_BASIS",()->1)
    result = try
        _check_complete_splitting_basis(loaded,data;progress=progress)
    catch error
        if error isa _SplittingBasisRejected || error isa SpecificationInputError ||
                error isa Exact.ExactInputError
            fail_progress!(tracker,("certificate-rejected",);orientation="generic-pentagon-fallback")
            return nothing
        end
        rethrow() # Backend/resource/implementation failures are not safe fallbacks.
    end
    advance_progress!(tracker,("all-premises",);triple_blocks=result.triple_blocks,
        scalar_equalities=result.scalar_equalities)
    finish_progress!(tracker)
    result
end

function _check_complete_splitting_basis(loaded,data;progress=nothing)
    labels,unit,N,F,_ = loaded.data
    require(ok,detail) = ok || throw(_SplittingBasisRejected(detail))
    require(data isa AbstractDict,"certificate object")
    modules = get(data,"simple_modules",nothing)
    require(modules isa AbstractVector && all(row isa AbstractDict &&
        get(row,"label",nothing) isa String && haskey(row,"vector_space_dimension") for row in modules),
        "dimension rows")
    dims = Dict(row["label"]=>row["vector_space_dimension"] for row in modules)
    require(length(dims)==length(modules) && Set(keys(dims))==Set(labels),"dimension domain")
    require(all(d isa Integer && !(d isa Bool) && 0<d<=typemax(Int) for d in values(dims)) &&
        dims[unit]==1,"positive integer dimensions")
    dims = Dict(a=>Int(d) for (a,d) in dims)
    basis = get(data,"fusion_basis",nothing)
    require(basis isa AbstractDict && get(basis,"indexing",nothing) in
        ("scalar@v1","multiplicity@v2"),"basis indexing")
    rows = get(basis,"channels",nothing)
    require(rows isa AbstractVector && all(row isa AbstractDict &&
        get(row,"labels",nothing) isa AbstractVector && length(row["labels"])==3 &&
        all(a isa String for a in row["labels"]) for row in rows),"channel rows")
    channels = Dict(Tuple(row["labels"])=>row for row in rows)
    require(length(channels)==length(rows) && Set(keys(channels))==
        Set(key for (key,n) in N if n>0),"complete channel domain")
    require(get(basis,"tensor_basis_order","left index first, right index fastest")==
        "left index first, right index fastest","tensor convention")
    convention="J_ab^c: V_c -> V_a tensor V_b; stored left tree i = sum_j right tree j * F[i,j]"
    require(get(basis,"injection_convention",convention)==convention,"injection convention")
    decoder = ExactValueDecoder()
    multiplication=nothing; grades=Dict{String,Vector{Int}}(); ambient=nothing
    if haskey(data,"graded_associator")
        # scientific-ref:EGNO_graded_associator@tensor_categories_2015_example_2_3_8
        # Values are the actual ambient associator, not its inverse. No group
        # representation or source theorem is assumed by this certificate.
        graded=data["graded_associator"]
        require(graded isa AbstractDict,"graded associator object")
        table=get(graded,"multiplication_table",nothing)
        require(table isa AbstractVector && !isempty(table),"finite grading group")
        order=length(table)
        index(x)=x isa Integer && !(x isa Bool) && 0<=x<order
        require(all(row isa AbstractVector && length(row)==order && all(index,row) for row in table),
            "group table indices")
        neutral=get(graded,"unit",nothing)
        require(index(neutral),"group unit index")
        neutral=Int(neutral)+1
        multiplication=[Int(table[g][h])+1 for g in 1:order,h in 1:order]
        require(all(multiplication[neutral,g]==multiplication[g,neutral]==g &&
            any(multiplication[g,h]==multiplication[h,g]==neutral for h in 1:order)
            for g in 1:order),"group unit and inverses")
        tracker=start_progress(progress,"GRADING_GROUP",()->big(order)^3)
        for g in 1:order,h in 1:order,k in 1:order
            require(multiplication[multiplication[g,h],k]==multiplication[g,multiplication[h,k]],
                "group associativity")
            advance_progress!(tracker,(g,h,k))
        end
        finish_progress!(tracker)
        raw_grades=get(graded,"object_grades",nothing)
        require(raw_grades isa AbstractDict && Set(keys(raw_grades))==Set(labels),"object grade domain")
        for a in labels
            row=raw_grades[a]
            require(row isa AbstractVector && length(row)==dims[a] && all(index,row),"object grade indices")
            grades[a]=Int.(row).+1
        end
        require(grades[unit]==[neutral],"unit object grade")
        raw=get(graded,"values",nothing)
        require(raw isa AbstractVector && length(raw)==order &&
            all(plane isa AbstractVector && length(plane)==order &&
                all(row isa AbstractVector && length(row)==order for row in plane) for plane in raw),
            "complete ambient associator")
        ambient=[decode_exact_value!(decoder,raw[g][h][k])
            for g in 1:order,h in 1:order,k in 1:order]
        require(all(!iszero,ambient),"invertible ambient associator")
        require(all(ambient[neutral,g,h]==ambient[g,neutral,h]==ambient[g,h,neutral]==1
            for g in 1:order,h in 1:order),"normalized ambient associator")
    end
    decoded = Dict{Tuple{String,String,String},Any}()
    for ((a,b,c),row) in channels
        maps = basis["indexing"]=="scalar@v1" ? [get(row,"injection",nothing)] : get(row,"injections",nothing)
        require(maps isa AbstractVector && length(maps)==N[(a,b,c)],"map multiplicity")
        converted=[]
        for raw in maps
            require(raw isa AbstractVector && length(raw)==big(dims[a])*dims[b] &&
                all(r isa AbstractVector && length(r)==dims[c] for r in raw),"map shape")
            entries=Dict{Tuple{Int,Int},QQBarFieldElem}()
            for i in eachindex(raw), j in eachindex(raw[i])
                v=decode_exact_value!(decoder,raw[i][j])
                iszero(v) && continue
                if ambient!==nothing
                    require(multiplication[grades[a][div(i-1,dims[b])+1],grades[b][mod(i-1,dims[b])+1]]==grades[c][j],
                        "grade-preserving splitting")
                end
                entries[(i,j)]=v
            end
            push!(converted,entries)
        end
        decoded[(a,b,c)]=converted
    end
    alphabet = vcat([v for block in values(F) for v in values(block)],
        [v for channel in values(decoded) for m in channel for v in values(m)],
        ambient===nothing ? QQBarFieldElem[] : vec(ambient))
    # These basis determinants and tree equalities do not use adjoints.
    image = _matrix_coefficient_image(Dict("all"=>Dict(enumerate(alphabet)));
        progress=progress,conjugate_inputs=false)
    K=image.field; Z=K(0); O=K(1)
    if ambient!==nothing
        ambient=map(v->image.values[v],ambient)
        order=size(ambient,1)
        tracker=start_progress(progress,"AMBIENT_COCYCLE",()->big(order)^4)
        for g in 1:order,h in 1:order,k in 1:order,l in 1:order
            require(ambient[multiplication[g,h],k,l]*ambient[g,h,multiplication[k,l]]==
                ambient[g,h,k]*ambient[g,multiplication[h,k],l]*ambient[h,k,l],"ambient pentagon")
            advance_progress!(tracker,(g,h,k,l))
        end
        finish_progress!(tracker)
    end
    maps=Dict(key=>[Dict(ij=>image.values[v] for (ij,v) in m) for m in channel]
        for (key,channel) in decoded)
    tracker=start_progress(progress,"BINARY_SPLITTINGS",()->length(labels)^2)
    for a in labels,b in labels
        dimension=big(dims[a])*dims[b]
        require(sum(get(N,(a,b,c),0)*big(dims[c]) for c in labels)==dimension,
            "binary dimension equality")
        _observe_equation_progress_if_due!(tracker,(a,b);orientation="binary-basis-start",block_dimension=Int(dimension))
        M=zero_matrix(K,Int(dimension),Int(dimension)); offset=0
        for c in labels, m in get(maps,(a,b,c),())
            for ((i,j),v) in m
                M[i,offset+j]=v
            end
            offset+=dims[c]
        end
        require(!iszero(det(M)),"singular binary splitting")
        require(!(unit in (a,b)) || M==identity_matrix(K,size(M,1)),"strict unit splitting")
        advance_progress!(tracker,(a,b))
    end
    finish_progress!(tracker)
    function tree(a,b,c,d,path,left)
        e,alpha,beta=path
        inner,outer = left ? (maps[(a,b,e)][alpha],maps[(e,c,d)][beta]) :
            (maps[(b,c,e)][alpha],maps[(a,e,d)][beta])
        grouped=Dict{Int,Vector{Tuple{Int,Int,typeof(Z)}}}()
        for ((row,l),v) in outer
            x,k = left ? (div(row-1,dims[c])+1,mod(row-1,dims[c])+1) :
                (mod(row-1,dims[e])+1,div(row-1,dims[e])+1)
            push!(get!(grouped,x,Tuple{Int,Int,typeof(Z)}[]),(k,l,v))
        end
        out=Dict{NTuple{4,Int},typeof(Z)}()
        for ((row,x),v) in inner
            width=left ? dims[b] : dims[c]
            i,j=div(row-1,width)+1,mod(row-1,width)+1
            for (k,l,w) in get(grouped,x,())
                key=left ? (i,j,k,l) : (k,i,j,l)
                out[key]=get(out,key,Z)+v*w
            end
        end
        filter!(p->!iszero(last(p)),out)
        if left && ambient!==nothing
            for ((i,j,k,l),v) in out
                out[(i,j,k,l)]=v*ambient[grades[a][i],grades[b][j],grades[c][k]]
            end
        end
        out
    end
    blocks=0; equations=big(0)
    tracker=start_progress(progress,"TRIPLE_TREE_EQUALITIES",()->length(labels)^4)
    for a in labels,b in labels,c in labels,d in labels
        left=[(e,alpha,beta) for e in labels for alpha in 1:get(N,(a,b,e),0) for beta in 1:get(N,(e,c,d),0)]
        right=[(f,gamma,delta) for f in labels for gamma in 1:get(N,(b,c,f),0) for delta in 1:get(N,(a,f,d),0)]
        require(length(left)==length(right),"triple multiplicity equality")
        if !isempty(left)
            _observe_equation_progress_if_due!(tracker,(a,b,c,d);orientation="triple-tree-start",block_dimension=length(left))
            blocks+=1
            R=[tree(a,b,c,d,path,false) for path in right]
            for (i,(e,alpha,beta)) in enumerate(left)
                L=tree(a,b,c,d,(e,alpha,beta),true)
                total=Dict{NTuple{4,Int},typeof(Z)}()
                for (j,(f,gamma,delta)) in enumerate(right)
                    v=unit in (a,b,c) ? (i==j ? O : Z) :
                        image.values[F[(a,b,c,d,e,f)][(alpha,beta,gamma,delta)]]
                    iszero(v) && continue
                    for (key,w) in R[j]
                        total[key]=get(total,key,Z)+v*w
                    end
                end
                filter!(p->!iszero(last(p)),total)
                require(L==total,"triple tree equality "*join((a,b,c,d,e,string(alpha),string(beta)),"|"))
                equations+=big(dims[a])*dims[b]*dims[c]*dims[d]
            end
        end
        advance_progress!(tracker,(a,b,c,d))
    end
    finish_progress!(tracker)
    (triple_blocks=blocks,scalar_equalities=equations,channels=length(channels),
        associator_group_order=ambient===nothing ? 0 : size(ambient,1))
end

"""Establish the exact image of every supplied coefficient.

CoefficientHome has checked the local field embedding, not its proposed
coordinates. Every original QQBar image is checked here before number-field
zero tests may decide a matrix equation. A changed field presentation needs
its own checked embedding; no coordinate or category verdict is inherited.
Conjugates are prepared for row-isometry consumers. Pure field equations
select `conjugate_inputs=false`: their field need not be closed under complex
conjugation, and no conjugate map is built or returned for those consumers.
"""
function _matrix_coefficient_image(FM; progress=nothing,
        coefficient_home::Union{Nothing,CoefficientFields.CoefficientHome}=nothing,
        conjugate_inputs::Bool=true)
    original = unique([value for block in values(FM) for value in values(block)])
    inputs = unique(vcat(original, [QQb(0),QQb(1)]))
    conjugate_inputs && union!(inputs,conj.(original))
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
    # against every original QQBar input below, and required conjugates.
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
    image_equals = if to_original !== nothing
        _observed_exact_operation(progress, "MATRIX_COEFFICIENT_FIELD_EMBEDDING") do
            # The presentation changed; the home map cannot check this field.
            CoefficientFields.embedded_value_checker(field,embedding_root)
        end
    else
        home.image_equals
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
        image_equals(coordinate,value) || error("matrix coefficient image is not exact")
        mapped[value]=coordinate
        advance_progress!(tracker,ordinal)
    end
    finish_progress!(tracker)
    conjugates=conjugate_inputs ? Dict(mapped[value]=>mapped[conj(value)] for value in inputs) : nothing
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
        loaded, coefficient_field, conjugate_values; pentagon_count, progress=nothing,
        threads=Threads.nthreads(:default))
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
        progress, "MATRIX_PENTAGON", () -> pentagon_count)
    strict_unit_identities = Threads.Atomic{Int}(0)
    # Index exact nonzero rows of the third RHS factor by its fixed column.
    # Canonical unit entries pass through the same checked accessor. This is
    # support evaluation, not equation pruning: every external predicate below
    # is still visited, including all-zero contractions. Input rows precede
    # l below; the first counterexample follows that traversal, not a canonical
    # ordering of all possible counterexamples.
    column_cache() = Dict{
        Tuple{String,String,String,String,String,String,Int,Int},
        Vector{Tuple{Int,Int,typeof(Z)}}}()
    function rhs_column(rhs_columns, b, c, d, k, h, l, n1, r1)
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
    # A fixed first fusion vertex groups cheap rows while keeping its m1 basis
    # vectors in separate blocks for genuine-multiplicity work. Every row still
    # owns its prefix/products across all output columns.
    # This is a traversal order, not a canonical ordering of counterexamples.
    vertices = ((a,b,f,m1) for a in labels for b in labels
        for f in positive_outputs[(a,b)] for m1 in 1:Nv(a,b,f))
    failure = EquationBlocks.check_blocks(vertices; initialize=column_cache,
            progress=pentagon_progress, threads=threads,
            parallel_safe=EquationBlocks.readonly_arithmetic(coefficient_field)) do rhs_columns, (a,b,f,m1), tracker
        local c,d,e,g,k,m2,m3,l,n1,r1,r2,n2,h,s1,t1,coordinate,lhs,rhs,first,second,third,prefix
        # The already checked strict-unit Kronecker entries collapse either
        # pentagon path to the same F entry, for arbitrary nonunit F values:
        # a=1 -> F[b,c,d;e], b=1 -> F[a,c,d;e],
        # c=1 -> F[a,b,d;e], d=1 -> F[a,b,c;e].
        # Multiplicity indices are identified by those Kronecker deltas;
        # no other pentagon equation or invertibility premise is used.
        unit_rows = 0
        for c in labels, d in labels, e in labels,
            g in positive_outputs[(f,c)]
            Nc(g,d,e) || continue
            strict_unit = a == unit || b == unit || c == unit || d == unit
            for k in positive_right_inputs[(a,e)],
                m2 in 1:Nv(f,c,g), m3 in 1:Nv(g,d,e)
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
                        coordinate = (
                            a, b, c, d, e, f, g, k, l,
                            m1, m2, m3, n1, r1, r2)
                        if strict_unit
                            unit_rows += 1
                            advance_progress!(tracker, coordinate;
                                orientation="strict-unit-identity")
                            continue
                        end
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
                                    rhs_column(rhs_columns, b, c, d, k, h, l, n1, r1)
                                prefix = get!(rhs_prefix_cache, (h, s1, t1, r2)) do
                                    value = Z
                                    for s2 in 1:Nv(a, h, g)
                                        left_factor = FMel_known_supported(
                                            a, b, c, g, f, h,
                                            m1, m2, s1, s2)
                                        iszero(left_factor) && continue
                                        right_factor = FMel_known_supported(
                                            a, h, d, e, g, k,
                                            s2, m3, t1, r2)
                                        iszero(right_factor) && continue
                                        value += product(left_factor, right_factor)
                                    end
                                    value
                                end
                                iszero(prefix) || (rhs += product(prefix, third))
                            end
                        end
                        holds = iszero(lhs - rhs)
                        if !holds
                            tracker === nothing || fail_progress!(tracker, coordinate)
                            return (
                                :DISPROVED,
                                "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l) " *
                                "idx ($m1,$m2,$m3;$n1,$r1,$r2)")
                        end
                        tracker === nothing || advance_progress!(tracker, coordinate)
                    end
                end
            end
        end
        unit_rows == 0 || Threads.atomic_add!(strict_unit_identities, unit_rows)
        nothing
    end
    failure === nothing || return failure
    finish_progress!(pentagon_progress;
        strict_unit_identities=strict_unit_identities[])
    return (:PROVED, "all pentagon equations hold (multiplicity lane)")
end

function verify_fusion_category_v2(path; progress = nothing,
        coefficient_home::Union{Nothing,CoefficientFields.CoefficientHome}=nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_matrix_spec_envelope(
                input_path; progress = progress, read_only=true),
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
    ClosedScalar.verify_fusion_extension(loaded; progress = progress)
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

"""Exact matrix hexagon checker for multiplicity `spec@v3`.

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
        loaded; progress = nothing,
        coefficient_home::Union{Nothing,CoefficientFields.CoefficientHome}=nothing)
    labels, unit, Nd, FM, RM = loaded.data
    field = get(loaded, :coefficient_field, nothing)
    field === nothing || return _verify_matrix_hexagons(loaded, field; progress=progress)
    # F and R need one faithful coefficient field. In particular, a real F
    # field need not contain the braiding phases. Reuse the exact image check
    # used by the pentagon, then evaluate the same two hexagon contractions.
    # Neither the contractions nor the R inverses require complex conjugates.
    # No family recognition, sampled equations or persistent proof cache.
    alphabet = unique([value for table in (FM, RM)
        for block in values(table) for value in values(block)])
    # A caller may have supplied only F coordinates. Reuse its arithmetic
    # proposal only when it covers the whole F/R alphabet;
    # otherwise retain ordinary joint-field construction. Coverage is not
    # validity: the exact image checker below still checks every coordinate.
    if coefficient_home !== nothing && !all(
            value -> haskey(coefficient_home.val2field,value) || Nemo.degree(value)==1,
            alphabet)
        coefficient_home = nothing
    end
    image = _matrix_coefficient_image(
        Dict(:all => Dict(enumerate(alphabet))); progress=progress,
        coefficient_home=coefficient_home,conjugate_inputs=false)
    transported = merge(loaded,
        (data=(labels,unit,Nd,_transport_matrix_values(FM,image.values),
                              _transport_matrix_values(RM,image.values)),))
    _verify_matrix_hexagons(transported, image.field; progress=progress)
end

function _verify_matrix_hexagons(loaded, coefficient_field; progress=nothing,
        threads=Threads.nthreads(:default))
    labels, unit, Nd, FM, RM = loaded.data
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    Z = coefficient_field(0)
    O = coefficient_field(1)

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
            identity_matrix(coefficient_field, n)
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
                coefficient_field,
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

    # The path ranges below guarantee support for every F entry. Complete F
    # and its unit convention were checked by the fusion parent. The exact
    # commutativity check above identifies intermediate path dimensions: no
    # rectangular channel is silently truncated by these contractions.
    function Fentry(a, b, c, d, e, f, al, be, ga, de)
        a == unit && return (e == b && f == d && be == ga) ? O : Z
        b == unit && return (e == a && f == c && be == de) ? O : Z
        c == unit && return (e == d && f == b && al == de) ? O : Z
        FM[(a, b, c, d, e, f)][(al, be, ga, de)]
    end
    hexagon_progress = start_progress(progress, "MATRIX_HEXAGON",
        () -> _matrix_hexagon_predicate_count(labels, Nv))
    checked = Threads.Atomic{Int}(0)
    # Build path bases once per object block; dispatch rows, not individual
    # matrix entries. Each prefix still serves all of that row's final columns.
    rows = ((a,b,c,d,row,entry,final)
        for (d,c,b,a) in Iterators.product(labels,labels,labels,labels)
        for initial in ([(e,al,be) for e in labels
            for al in 1:Nv(c,a,e) for be in 1:Nv(e,b,d)],) if !isempty(initial)
        for final in ([(g,ga,de) for g in labels
            for ga in 1:Nv(b,c,g) for de in 1:Nv(a,g,d)],)
        for (row,entry) in enumerate(initial))
    failure = EquationBlocks.check_blocks(rows; progress=hexagon_progress, threads=threads,
            parallel_safe=EquationBlocks.readonly_arithmetic(coefficient_field)) do _, (a,b,c,d,row,(e,al,be),final), tracker
        local coordinate,orientation,braid,prefix,f,s,v,value,middle,t,coefficient
        local col,g,ga,de,lhs,left,right,i,j,rhs,entry_coordinate
        coordinate = (a, b, c, d)
        _observe_equation_progress_if_due!(
            tracker, coordinate;
            orientation = "matrix-block-start")
        # The two orientations use the same tensor contraction. The inverse
        # braiding reverses its arguments before inversion, not afterwards.
        for (orientation, braid) in (
                ("hexR", Rblock),
                ("hexRinv", (x, y, z) -> Rinvblock(y, x, z)))
            # F_cab * R_(c,f): the outer channel leaves s fixed. Reuse
            # this one row across final columns, not a dense channel map.
            prefix = Tuple{String,Int,Int,typeof(Z)}[]
            for f in labels, s in 1:Nv(a, b, f), v in 1:Nv(f, c, d)
                value = Z
                middle = braid(c, f, d)
                for t in 1:Nv(c, f, d)
                    coefficient = Fentry(c, a, b, d, e, f, al, be, s, t)
                    iszero(coefficient) || (value += coefficient * middle[t, v])
                end
                iszero(value) || push!(prefix, (f, s, v, value))
            end
            for (col, (g, ga, de)) in enumerate(final)
                lhs = Z
                left, right = braid(c, a, e), braid(c, b, g)
                for i in 1:Nv(a, c, e), j in 1:Nv(c, b, g)
                    iszero(left[al, i]) && continue
                    iszero(right[j, ga]) && continue
                    lhs += left[al, i] *
                        Fentry(a, c, b, d, e, g, i, be, j, de) * right[j, ga]
                end
                rhs = Z
                for (f, s, v, value) in prefix
                    coefficient = Fentry(a, b, c, d, f, g, s, v, ga, de)
                    iszero(coefficient) || (rhs += value * coefficient)
                end
                entry_coordinate = (coordinate..., row, col)
                if !iszero(lhs - rhs)
                    tracker === nothing || fail_progress!(
                        tracker, entry_coordinate; orientation)
                    return (:DISPROVED,
                        "matrix $orientation ($a,$b,$c,$d) entry ($row,$col)")
                end
                tracker === nothing || advance_progress!(
                    tracker, entry_coordinate; orientation)
            end
        end
        row == 1 && Threads.atomic_add!(checked, 1)
        nothing
    end
    failure === nothing || return failure
    finish_progress!(hexagon_progress)
    (:PROVED, "both matrix hexagon equations hold on $(checked[]) path-space blocks")
end

function verify_braided_v2(path; progress = nothing,
        coefficient_home::Union{Nothing,CoefficientFields.CoefficientHome}=nothing)
    loaded, input_error =
        _safe_load(
            input_path -> _load_matrix_spec_envelope(
                input_path; progress = progress, read_only=true),
            path)
    input_error === nothing || return input_error
    pentagon = _verify_fusion_category_v2_loaded(
        loaded; progress = progress, coefficient_home=coefficient_home)
    pentagon[1] == :PROVED || return pentagon
    _verify_braided_after_fusion_v2_loaded(
        loaded; progress = progress, coefficient_home=coefficient_home)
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

function _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, gamma; progress = nothing)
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
    bubble_progress = start_progress(progress, "PIVOTAL_DUALITY_BUBBLES", () -> length(labels))
    for a in labels
        _observe_equation_progress_if_due!(bubble_progress, (a,))
        value = fentry(
            a, dual[a], a, a, unit, unit, 1, 1, 1, 1)
        if value === nothing
            fail_progress!(bubble_progress, (a,); orientation="missing-F")
            return (:INPUT_INCOMPLETE,
                    "pivotal/F_complete: missing duality bubble for $a")
        end
        if iszero(value)
            fail_progress!(bubble_progress, (a,); orientation="zero-bubble")
            return (:DISPROVED,
                    "pivotal/rigidity: zero duality bubble for $a")
        end
        bubble[a] = value
        advance_progress!(bubble_progress, (a,))
    end
    finish_progress!(bubble_progress)
    paired_dimension = Dict(
        a => QQb(1) / (bubble[a] * bubble[dual[a]])
        for a in labels)
    all(isreal(paired_dimension[a]) && paired_dimension[a] > 0
        for a in labels) ||
        return (:UNRESOLVED,
                "pivotal/pairing_convention: reconstructed paired dimensions are not positive real")
    fusion_dimension = Dict{String,QQBarFieldElem}()
    dimension_progress = start_progress(progress, "PIVOTAL_FUSION_DIMENSIONS", () -> length(labels))
    for a in labels
        _observe_equation_progress_if_due!(dimension_progress, (a,); orientation="exact-positive-root")
        fusion_dimension[a] = sqrt(paired_dimension[a])
        advance_progress!(dimension_progress, (a,))
    end
    finish_progress!(dimension_progress)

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
    operator_progress = start_progress(progress, "PIVOTAL_OPERATORS",
        () -> count(>(0), values(Nd)))
    for j in labels, k in labels, i in labels
        n = Nv(j, k, i)
        n == 0 && continue
        _observe_equation_progress_if_due!(operator_progress, (j,k,i); block_dimension=n)
        # A_{i*,j,k} = S_{j,k,i*} S_{k,i*,j} S_{i*,j,k}.
        S1 = apex(dual[i], j, k)
        S2 = apex(k, dual[i], j)
        S3 = apex(j, k, dual[i])
        if S1 === nothing || S2 === nothing || S3 === nothing
            fail_progress!(operator_progress, (j,k,i); orientation="apex")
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
        if Tconjugate * Tconjugate != Iblock
            fail_progress!(operator_progress, (j,k,i); orientation="involution")
            return (:UNRESOLVED,
                    "pivotal/operator_reconstruction: reconstructed block is not an involution on channel ($j|$k|$i)")
        end
        scalar = Tconjugate[1, 1]
        if Tconjugate != scalar * Iblock
            fail_progress!(operator_progress, (j,k,i); orientation="scalarity")
            return (:DISPROVED,
                    "pivotal/coherence: canonical pivotal operator is nonscalar on channel ($j|$k|$i)")
        end
        operator_scalar[(j, k, i)] = scalar
        advance_progress!(operator_progress, (j,k,i); block_dimension=n)
    end
    finish_progress!(operator_progress)

    data = Dict{String,Any}(
        "fusion_dimensions" => fusion_dimension,
        "fair_duality_bubbles" => fair_bubble,
        "duality_vertex_fair_gauge" => eta_scale,
        "pivotal_indicators" => pivotal_indicator,
        "pivotal_operator_scalars" => operator_scalar)
    gamma === nothing && return (:PROVED,
        "all canonical pivotal-operator blocks were reconstructed exactly", data)
    _check_pivotal_coordinates(labels, unit, Nd, data, gamma; progress=progress)
end

# Check supplied/derived coordinates against the same-call reconstruction.
# The caller has checked their domain (or derived it from checked F/R/theta).
# No persisted cache or externally supplied pivotal certificate is accepted.
function _check_pivotal_coordinates(labels, unit, Nd, data, gamma;
        progress = nothing)
    fusion_dimension = data["fusion_dimensions"]
    operator_scalar = data["pivotal_operator_scalars"]
    coordinate_progress = start_progress(progress, "PIVOTAL_COORDINATES", () -> length(operator_scalar))
    for j in labels, k in labels, i in labels
        haskey(operator_scalar, (j,k,i)) || continue
        _observe_equation_progress_if_due!(coordinate_progress, (j,k,i))
        if gamma[j] * gamma[k] != gamma[i] * operator_scalar[(j,k,i)]
            fail_progress!(coordinate_progress, (j,k,i); orientation="scalar-equation")
            return (:DISPROVED,
                    "pivotal/coherence: pivotal scalar equation fails on channel ($j|$k|$i)")
        end
        advance_progress!(coordinate_progress, (j,k,i))
    end
    finish_progress!(coordinate_progress)
    dual = Dict(a => only([b for b in labels if get(Nd, (a,b,unit), 0) == 1])
        for a in labels)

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
            "fair_duality_bubbles" => data["fair_duality_bubbles"],
            "duality_vertex_fair_gauge" => data["duality_vertex_fair_gauge"],
            "quantum_dimensions" => quantum_dimension,
            "pivotal_indicators" => data["pivotal_indicators"],
            "pivotal_operator_scalars" => operator_scalar))
end

"""Verify pivotal/spherical coordinates against matrix-valued exact F data.

This checker reconstructs complete pivotal-operator blocks but does not replace
the independent parent pentagon, invertibility, or rigidity proof.
"""
function verify_pivotal_refinement_v2(labels, unit, Nd, FM, gamma; progress = nothing)
    _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, gamma; progress=progress)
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

"""Decode the complete labelled Laurent-character input shared by producers/checkers."""
function refinement_character_matrix(labels, equations)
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
        refinement_character_matrix(labels, equations)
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
function pivotal_character_system_v2(labels, unit, Nd, FM; progress = nothing)
    reconstructed =
        _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, nothing; progress=progress)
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

# ---- Exact balancing/ribbon refinement predicates (proposal implementation).
#
# These functions verify refinement coordinates RELATIVE TO supplied exact
# based-ring and R data.  They do not verify F or the hexagons and therefore
# cannot by themselves promote an unverified proposal to a braided parent.
# A product caller must bind their result to a separately PROVED braided-parent
# artifact.  Keeping that boundary explicit prevents a cheap refinement check
# from silently replacing the full parent checker.

function _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta; progress = nothing)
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
    monodromy_progress = start_progress(progress, "BALANCED_MONODROMY",
        () -> count(>(0), values(Nd)))
    for a in labels, b in labels, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        _observe_equation_progress_if_due!(monodromy_progress, (a,b,c); block_dimension=n)
        Rab = rblock(a, b, c)
        if Rab === nothing
            fail_progress!(monodromy_progress, (a,b,c); orientation="missing-R")
            return (:INPUT_INCOMPLETE,
                    "balancing/R_complete: missing R block or entry for ($a|$b|$c)")
        end
        Rba = rblock(b, a, c)
        if Rba === nothing
            fail_progress!(monodromy_progress, (a,b,c); orientation="missing-reverse-R")
            return (:INPUT_INCOMPLETE,
                    "balancing/R_complete: missing reverse R block or entry for ($b|$a|$c)")
        end
        if iszero(det(Rab))
            fail_progress!(monodromy_progress, (a,b,c); orientation="singular-R")
            return (:DISPROVED,
                    "balancing/R_invertibility: R[$a,$b,$c] is singular")
        end

        # On the source basis Hom(c,a tensor b), naturality and the balancing identity are the
        # complete matrix equation
        #   theta[c] I = theta[a] theta[b] R^{ab}_c R^{ba}_c.
        # No trace, determinant, or selected entry is a substitute.
        B = Rab * Rba
        Iblock = identity_matrix(QQBAR, n)
        scalar = B[1, 1]
        if B != scalar * Iblock
            fail_progress!(monodromy_progress, (a,b,c); orientation="scalarity")
            return (:DISPROVED,
                    "balancing/coherence: double braiding is nonscalar on channel ($a|$b|$c)")
        end
        if theta !== nothing
            lhs = theta[c] * Iblock
            rhs = (theta[a] * theta[b]) * B
            if lhs != rhs
                fail_progress!(monodromy_progress, (a,b,c); orientation="twist-equation")
                return (:DISPROVED,
                        "balancing/coherence: twist equation fails on channel ($a|$b|$c)")
            end
        end
        monodromy_scalar[(a, b, c)] = scalar
        advance_progress!(monodromy_progress, (a,b,c); block_dimension=n)
    end
    finish_progress!(monodromy_progress)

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
function verify_balanced_refinement_v2(labels, unit, Nd, RM, theta; progress = nothing)
    _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta; progress=progress)
end

"""Reconstruct the complete balancing Laurent-character system from matrix R data."""
function balancing_character_system_v2(labels, unit, Nd, RM; progress = nothing)
    reconstructed =
        _verify_balanced_refinement_blocks(
            labels, unit, Nd, RM, nothing; progress=progress)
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
# checker derives gamma rather than accepting it from a producer, checks it
# against every reconstructed pivotal block, and fails closed if ribbon
# duality and induced sphericality disagree.

function verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, RM, theta; progress = nothing)
    theta === nothing &&
        return (
            :INPUT_INCOMPLETE,
            "drinfeld/theta_complete: a balanced child must supply every twist coordinate")
    pivotal_base =
        _verify_pivotal_refinement_blocks(labels, unit, Nd, FM, nothing; progress=progress)
    pivotal_base[1] == :PROVED || return pivotal_base

    balanced =
        _verify_balanced_refinement_blocks(labels, unit, Nd, RM, theta; progress=progress)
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
    drinfeld_progress = start_progress(progress, "DRINFELD_SCALARS", () -> length(labels))
    for a in labels
        _observe_equation_progress_if_due!(drinfeld_progress, (a,))
        b = dual[a]
        raw_braiding = presented_unit_braiding(a)
        if raw_braiding === nothing
            fail_progress!(drinfeld_progress, (a,); orientation="missing-unit-R")
            return (
                :INPUT_INCOMPLETE,
                "drinfeld/R_complete: missing unit-channel braiding for ($a|$b|$unit)")
        end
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
        if duality_factor != QQb(pivotal_indicator[a])
            fail_progress!(drinfeld_progress, (a,); orientation="duality-indicator")
            return (
                :UNRESOLVED,
                "drinfeld/convention: fair duality factor and pivotal indicator disagree for $a")
        end
        drinfeld_scalar[a] = duality_factor * fair_braiding
        advance_progress!(drinfeld_progress, (a,))
    end
    finish_progress!(drinfeld_progress)

    induced_gamma = Dict(
        a => drinfeld_scalar[a] * theta[a] for a in labels)
    # Nonzero/unit-normalized coordinates follow from the already checked
    # rigidity, R invertibility, canonical unit blocks and theta domain. Reuse
    # the exact pivotal operators built above, not a second F reconstruction.
    induced_pivotal = _check_pivotal_coordinates(
        labels, unit, Nd, pivotal_base[3], induced_gamma; progress=progress)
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
# The multiplicity@v2 convention writes F rows in the left-associated tree basis and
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
        labels, unit, Nd, FM, RM, GM, theta; progress = nothing)
    lineage = verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, RM, theta; progress=progress)
    _classify_unitary_ribbon_child(
        lineage,
        () -> verify_compatible_unitary_witness_v2(
            labels, unit, Nd, FM, GM; RM = RM, progress=progress))
end

"""Check supplied extra structures independently on an already proved parent.

No pentagon/hexagon replay, missing-structure search or physical interpretation.
The metric proves parent unitarizability; a rejected metric is only a rejected
witness. Ribbon compatibility concerns these exact twists, not every possible
refinement of the parent. Reuse each completed check within this operation.
"""
function verify_category_structures_v2(
        labels, unit, Nd, FM, RM; gram=nothing, twists=nothing, progress=nothing)
    results = Dict{String,Any}()
    function checked(operation)
        try
            operation()
        catch error
            error isa InterruptException && rethrow()
            (:UNRESOLVED, sprint(showerror, error))
        end
    end
    if gram !== nothing
        results["metric"] = checked() do
            verify_compatible_unitary_witness_v2(
                labels, unit, Nd, FM, gram; RM=RM, progress=progress)
        end
    end
    if twists !== nothing && RM !== nothing
        lineage = checked() do
            verify_balanced_pivotal_lineage_v2(
                labels, unit, Nd, FM, RM, twists; progress=progress)
        end
        results["ribbon"] = lineage
        if lineage[1] == :PROVED
            # Complete matrix balancing has already checked R_ab R_ba on
            # every channel. Reuse its exact scalars, not another R product.
            transparent = [a for a in labels if all(twists[c] == twists[a]*twists[b]
                for ((x,b,c),m) in Nd if x == a && m > 0)]
            results["transparency"] = (:PROVED, "complete checked balancing scalars",
                Dict("transparent_simple_objects"=>transparent,
                     "method"=>"complete_matrix_balancing_then_exact_channel_scalars"))
        end
        results["unitary_ribbon"] = checked() do
            _classify_unitary_ribbon_child(lineage,
                () -> get(results, "metric", (:UNRESOLVED, "no positive metric supplied")))
        end
    end
    results
end

"""Derive modular data from one checked metric/ribbon witness on a coherent parent.

The caller must bind complete N/F/R to its original positive proof. This call
checks additional structure, not parent coherence or microscopic realization.
Balancing already checks every entry of R_ab R_ba = theta_c/(theta_a theta_b) I;
after that proof, testing the scalar for one is a complete transparency check,
not a trace-only test. S uses the dual-first orientation with T=diag(theta).
"""
function verify_unitary_modular_witness_v2(
        labels, unit, Nd, FM, RM, GM, theta; progress=nothing)
    child = verify_unitary_ribbon_child_v2(
        labels, unit, Nd, FM, RM, GM, theta; progress=progress)
    child[1] == :PROVED || return child
    derive_unitary_modular_data_v2(labels, unit, Nd, theta, child[3]; progress=progress)
end

"""Derive the same exact modular data from an already checked ribbon child.

The caller binds the original positive parent, metric, twists and child
predicate together. This operation does not authenticate external records.
Optional transparency must concern that same given braiding. All modular-data
relations and predictions remain checked here; no tag selects or proves them.
"""
function derive_unitary_modular_data_v2(
        labels, unit, Nd, theta, child; transparent=nothing, progress=nothing)
    derive_modular_data_v2(labels, unit, Nd, theta, child;
        transparent=transparent, progress=progress, require_unitary=true)
end

"Normalized ribbon S in the existing dual-first convention, also for degenerate braidings."
function ribbon_S_matrix(labels, unit, Nd, theta, d)
    # scientific-ref: EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17
    dual = Dict(a => only([b for b in labels if get(Nd,(a,b,unit),0) == 1]) for a in labels)
    products = Dict((a,b) => Tuple{String,Int}[] for a in labels for b in labels)
    for ((a,b,c),m) in Nd
        m > 0 && push!(products[(a,b)],(c,m))
    end
    total = sqrt(sum(d[a]^2 for a in labels))
    s = matrix(QQBAR, [sum((QQBAR(m)*d[c]*theta[c]/(theta[a]*theta[b])
        for (c,m) in products[(dual[a],b)]);init=QQBAR(0))/total for a in labels,b in labels])
    total,s
end

"Vacuum-disk entropy offset, conditional on a gapped unitary realization."
function vacuum_disk_tee(total; sectors="all simple objects of the modular category")
    # scientific-ref: Kitaev_Preskill_vacuum_disk_entropy@arxiv_hep_th_0510092v2
    Dict("gamma_nats"=>Dict("log_base"=>"e", "argument"=>total),
        "entropy_convention"=>"von Neumann; S(A)=alpha*boundary_length-gamma+corrections",
        "sectors"=>sectors,
        "assumptions"=>"Vacuum-sector ground state and contractible disk; gapped unitary realization; region and complement large compared with correlation length; controlled boundary corrections. No extra parity projection or symmetry-resolved entropy.",
        "discrimination"=>"Total quantum dimension only; equal gamma does not identify equal topological orders.")
end

"Check every fusion character using sparse products, without a quartic Verlinde contraction."
function _check_fusion_characters(labels, unit, products, S, progress, phase)
    positions = Dict(a=>i for (i,a) in enumerate(labels))
    vacuum = positions[unit]
    tracker = start_progress(progress, phase, () -> length(labels)^3)
    for a in labels, b in labels, l in eachindex(labels)
        lhs = sum((m*S[positions[c],l] for (c,m) in products[(a,b)]); init=zero(base_ring(S)))
        if iszero(S[vacuum,l]) || lhs*S[vacuum,l] != S[positions[a],l]*S[positions[b],l]
            fail_progress!(tracker, (a,b,labels[l]))
            return false
        end
        advance_progress!(tracker, (a,b,labels[l]))
    end
    finish_progress!(tracker)
    true
end

"""Fermion-orbit invariants of the same checked ribbon category with center sVec.

No pointedness, rank or multiplicity restriction. The quotient fusion numbers
and S/T² are not a new complete category or a selected spin TQFT. The caller
owns coherence, ribbon and center proofs; reduced relations are checked here.
"""
function derive_fermion_orbit_data_v2(labels, unit, Nd, theta, d, fermion, total, S;
        require_unitary=false, progress=nothing)
    # scientific-ref: Bruillard_et_al_super_modular@arxiv_1603_09294v3
    positions = Dict(a=>i for (i,a) in enumerate(labels))
    products = Dict((a,b)=>Tuple{String,Int}[] for a in labels for b in labels)
    for ((a,b,c),m) in Nd
        m > 0 && push!(products[(a,b)],(c,m))
    end
    unresolved(reason) = (:UNRESOLVED, reason)
    fermion in labels && get(Nd,(fermion,fermion,unit),0) == 1 &&
        products[(fermion,fermion)] == [(unit,1)] && theta[fermion] == -1 && d[fermion] == 1 ||
        return unresolved("the supplied local fermion failed its order, twist or dimension check")
    all(length(products[(fermion,a)]) == 1 && only(products[(fermion,a)])[2] == 1 for a in labels) ||
        return unresolved("tensoring by the local fermion is not a permutation of simples")
    partners = Dict(a=>only(products[(fermion,a)])[1] for a in labels)
    all(partners[a] != a && partners[partners[a]] == a &&
        d[partners[a]] == d[a] && theta[partners[a]] == -theta[a] for a in labels) ||
        return unresolved("fermion pairing, equal dimensions or opposite twists failed")
    all(is_root_of_unity(theta[a]) for a in labels) ||
        return unresolved("the exact twists were not certified as finite order")
    all(S[positions[partners[a]],positions[b]] == S[positions[a],positions[b]] &&
        S[positions[a],positions[partners[b]]] == S[positions[a],positions[b]] for a in labels,b in labels) ||
        return unresolved("premodular S did not descend to the fermion orbits")
    pairs = Vector{String}[]
    representative = Dict{String,String}()
    for a in vcat([unit], [a for a in labels if a != unit])
        haskey(representative,a) && continue
        b = partners[a]
        push!(pairs,[a,b])
        representative[a] = representative[b] = a
    end
    reps = first.(pairs)
    q = length(reps)
    dual = Dict(a=>only([b for b in labels if get(Nd,(a,b,unit),0) == 1]) for a in labels)
    reduced_dual = Dict(a=>representative[dual[a]] for a in reps)
    reduced_total = total/sqrt(QQBAR(2))
    s = matrix(QQBAR,[sqrt(QQBAR(2))*S[positions[a],positions[b]] for a in reps,b in reps])
    C = matrix(QQBAR,[QQBAR(b == reduced_dual[a]) for a in reps,b in reps])
    positive = all(isreal(d[a]) && d[a] > 0 for a in labels)
    relations = _observed_exact_operation(progress,"FERMION_ORBIT_RELATIONS") do
        reduced_total^2 == sum(d[a]^2 for a in reps) && s == transpose(s) && s*s == C &&
        all(s[1,j] == d[reps[j]]/reduced_total for j in 1:q) &&
        (!require_unitary || (positive &&
            s*matrix(QQBAR,[conj(s[j,i]) for i in 1:q,j in 1:q]) == identity_matrix(QQBAR,q)))
    end
    relations || return unresolved("reduced S failed exact normalization, duality or required unitarity")
    # Nhat_ab^[c] = N_ab^c + N_ab^(fc), not the unquotiented fusion tensor.
    reduced_products = Dict((a,b)=>[(c,m) for c in reps
        for m in (get(Nd,(a,b,c),0)+get(Nd,(a,b,partners[c]),0),) if m > 0] for a in reps,b in reps)
    _check_fusion_characters(reps,unit,reduced_products,s,progress,"FERMION_ORBIT_VERLINDE") ||
        return unresolved("reduced S disagrees with the complete orbit fusion coefficients")
    (:PROVED,"exact fermion-orbit data; not a selected spin TQFT",Dict(
        "fermion_pairs"=>pairs,
        "topological_spins_mod_1"=>[QQBAR(_root_of_unity_phase(theta[a])) for a in labels],
        "reduced"=>Dict(
            "representatives"=>reps, "vacuum_index"=>0,
            "duals"=>[reduced_dual[a] for a in reps],
            "N"=>[Any[a,b,c,m] for a in reps for b in reps for (c,m) in reduced_products[(a,b)]],
            "quantum_dimensions"=>[d[a] for a in reps], "total_quantum_dimension"=>reduced_total,
            "normalized_S"=>[[s[i,j] for j in 1:q] for i in 1:q],
            "twist_squares"=>[theta[a]^2 for a in reps],
            "topological_spins_mod_half"=>[QQBAR(_root_of_unity_phase(theta[a]^2)/2) for a in reps],
            "scope"=>"Fermion-orbit invariants, not complete category data or full spin-sector modular maps.",
            "checks"=>Dict("free_fermion_pairing"=>true,"representative_independent"=>true,
                "positive_dimensions"=>positive,"S_unitarity"=>require_unitary ? true : nothing,
                "S_squared_is_charge_conjugation"=>true,"Verlinde_coefficients"=>q^3,
                "Verlinde_method"=>"complete_orbit_fusion_characters_and_S_invertibility"))))
end

"""Extract c modulo 1/2 from the checked unitary fermion-orbit matrices.

For the congruence lift V = u U, U = T̂² and u = exp(-2πi c/12).
The word H below obeys V H = H V^(b²). Its projective version drops u,
so U H = u^(b²-1) H U^(b²). The vacuum column determines that scalar.
See docs/design/categorical-refinement-profiles.md for the unknown-level
argument and the gcd 24. This is conditional on a spin realization.
"""
function fermionic_charge_mod_half(s, twists2; progress=nothing)
    # scientific-ref: You_fermionic_congruence_lift@arxiv_2311_01096v1
    n = length(twists2)
    n > 0 && size(s) == (n,n) && isone(first(twists2)) &&
        all(is_root_of_unity, twists2) || return nothing
    orders = [Int(first(root_of_unity_as_args(t))) for t in twists2]
    m = foldl(lcm, BigInt.(orders))
    image = _matrix_coefficient_image(Dict(:orbit=>Dict(enumerate(vcat(
        [s[i,j] for i in 1:n for j in 1:n],twists2))));progress=progress)
    K, values = image.field, image.values
    S = matrix(K,[values[s[i,j]] for i in 1:n,j in 1:n])
    Sinv = matrix(K,[image.conjugates[S[j,i]] for i in 1:n,j in 1:n])
    U = [values[t] for t in twists2]
    US = diagonal_matrix(U)*S
    degree, phase = 0, QQBAR(1)
    witnesses = Dict{String,Any}[]
    b = 3
    while degree != 24
        b += 2
        isone(gcd(b,6*m)) || continue
        a = invmod(big(b),2*m)
        k = div(1-a,2)
        L = diagonal_matrix([U[i]^Int(mod(k,orders[i])) for i in 1:n])
        H = L*S*US^(b-1)*L*Sinv
        pivot = findfirst(i->!iszero(H[i,1]),1:n)
        pivot === nothing && return nothing
        power = b^2-1
        factor = twists2[pivot]
        right = [values[factor]*v^(power+1) for v in U]
        all(iszero(H[i,j]) || U[i] == right[j] for i in 1:n, j in 1:n) || return nothing
        push!(witnesses, Dict("b"=>b, "scalar"=>factor))
        degree, x, y = gcdx(degree,power)
        phase = phase^x * factor^y
    end
    all(phase^div(w["b"]^2-1,24) == w["scalar"] for w in witnesses) || return nothing
    # phase = exp(-4πi c). Use the opposite phase to give 0 <= c < 1/2.
    residue = QQBAR(_root_of_unity_phase(conj(phase))/2)
    (residue, Dict("outcome"=>"PROVED", "conjugations"=>witnesses,
        "common_exponent"=>degree, "exp_minus_4pi_i_c"=>phase))
end

"""Derive RT data from a checked spherical ribbon child, not necessarily unitary.

The caller supplies the same-parent ribbon/dimension proof. The optional unitary
requirement preserves the stronger existing consumer; modular relations alone
never establish unitarizability of the fusion category.
"""
function derive_modular_data_v2(
        labels, unit, Nd, theta, child; transparent=nothing, progress=nothing,
        require_unitary=false)
    d = child["quantum_dimensions"]
    phase_prefix = require_unitary ? "UNITARY_MODULAR" : "MODULAR"
    n = length(labels)
    dual = Dict(a => only([b for b in labels if get(Nd, (a,b,unit), 0) == 1]) for a in labels)
    channels = [(a,b,c,m) for ((a,b,c),m) in Nd if m > 0]
    if transparent === nothing
        transparent = _observed_exact_operation(progress, phase_prefix * "_CENTER") do
            [a for a in labels if all(theta[c] == theta[a] * theta[b]
                for (x,b,c,_) in channels if x == a)]
        end
    end
    checks = Dict{String,Any}(
        "coherence_reverified" => false,
        "parent_associator_blocks_checked" => get(child, "parent_associator_blocks_checked", nothing),
        "parent_braiding_blocks_checked" => get(child, "parent_braiding_blocks_checked", nothing),
        "balancing_channels" => length(channels),
        "transparency_method" => "complete_matrix_balancing_then_exact_channel_scalars",
        "positive_dimensions" => all(isreal(d[a]) && d[a] > 0 for a in labels))
    if transparent != [unit]
        return (:DEGENERATE, "the supplied ribbon category has nontrivial transparent simples",
            Dict("transparent_simple_objects" => transparent, "checks" => checks))
    end
    products = Dict((a,b) => Tuple{String,Int}[] for a in labels for b in labels)
    for (a,b,c,m) in channels
        push!(products[(a,b)], (c,m))
    end
    D, S = _observed_exact_operation(progress, phase_prefix * "_DATA") do
        ribbon_S_matrix(labels,unit,Nd,theta,d)
    end
    theta_vector = [theta[a] for a in labels]
    xi = sum(d[a]^2 * theta[a] for a in labels)/D
    vacuum = [d[a]/D for a in labels]
    # Matrix arithmetic in QQbar repeatedly factors intermediate minimal
    # polynomials. Reuse the checked coefficient-image owner: every original
    # value and required conjugate is replayed before field arithmetic decides
    # any relation. Public data retain their original QQbar values.
    image = _observed_exact_operation(progress, phase_prefix * "_COEFFICIENT_FIELD") do
        _matrix_coefficient_image(Dict(:modular=>Dict(enumerate(vcat(
            [S[i,j] for i in 1:n for j in 1:n],theta_vector,[xi],vacuum))));progress=progress)
    end
    K,values = image.field,image.values
    s = matrix(K,[values[S[i,j]] for i in 1:n,j in 1:n])
    C = matrix(K,[K(b == dual[a]) for a in labels,b in labels])
    ST = s*diagonal_matrix([values[t] for t in theta_vector])
    modular = _observed_exact_operation(progress, phase_prefix * "_RELATIONS") do
        s == transpose(s) && s*s == C &&
        (!require_unitary || (checks["positive_dimensions"] &&
            s*matrix(K,[image.conjugates[s[j,i]] for i in 1:n,j in 1:n]) == identity_matrix(K,n))) &&
        ST*ST*ST == values[xi]*C && values[xi]*image.conjugates[values[xi]] == 1 &&
        all(s[findfirst(==(unit),labels),j] == values[vacuum[j]] for j in 1:n)
    end
    modular || return (:UNRESOLVED, "derived modular data failed an exact consistency relation",
        Dict("checks" => checks))
    # N_a S = S diag(S_a,l/S_1,l), together with S invertibility above, proves
    # every Verlinde coefficient. Sparse fusion products avoid a second
    # quartic contraction; no coordinate or coefficient is sampled.
    _check_fusion_characters(labels,unit,products,s,progress,phase_prefix * "_VERLINDE") ||
        return (:UNRESOLVED, "derived modular data disagree with the complete fusion tensor", Dict("checks"=>checks))
    genus = _observed_exact_operation(progress, phase_prefix * "_PREDICTIONS") do
        [sum(v^(2-2*g) for v in vacuum) for g in 0:3]
    end
    all(v -> is_integer(v) && v >= 1, genus) || return (
        :UNRESOLVED, "closed-surface dimensions are not positive exact integers", Dict("checks"=>checks))
    is_root_of_unity(xi) && all(is_root_of_unity,theta_vector) || return (
        :UNRESOLVED, "the exact Gauss anomaly or twists were not certified as finite order", Dict("checks"=>checks))
    merge!(checks, Dict("S_unitarity"=>require_unitary ? true : nothing, "S_squared_is_charge_conjugation"=>true,
        "projective_modular_relation"=>true, "Verlinde_coefficients"=>n^3,
        "Verlinde_method"=>require_unitary ? "complete_fusion_characters_and_S_unitarity" : "complete_fusion_characters_and_S_invertibility"))
    data = Dict{String,Any}("labels"=>labels, "unit"=>unit, "duals"=>[dual[a] for a in labels],
            "quantum_dimensions"=>[d[a] for a in labels], "total_quantum_dimension"=>D,
            "normalized_S"=>[[S[i,j] for j in 1:n] for i in 1:n], "twists"=>theta_vector,
            "topological_spins_mod_1"=>[QQBAR(_root_of_unity_phase(z)) for z in theta_vector],
            "T_convention"=>"diag(twists); no framing or exp(-2*pi*i*c/24) factor",
            "multiplicative_central_charge"=>xi,
            (require_unitary ? "chiral_central_charge_mod_8" : "gauss_sum_phase_times_8_mod_8")=>QQBAR(8*_root_of_unity_phase(xi)),
            "absolute_chiral_central_charge"=>nothing,
            "closed_surface_dimensions"=>genus, "transparent_simple_objects"=>transparent,
            "closed_surface_dimension_formula"=>"sum_a (d_a/D)^(2-2*g), integer g>=0; examples indexed by genus 0,1,2,3",
            "closed_surface_assumptions"=>"Closed connected oriented vacuum surface, without punctures, boundaries or defects; not exact finite-lattice degeneracy.",
            "checks"=>checks)
    require_unitary && (data["topological_entanglement_entropy"] = vacuum_disk_tee(D))
    (:PROVED, "checked spherical ribbon structure and exact modular data", data)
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

function _classify_scalar_after_fusion(loaded; progress = nothing)
    labels, unit, _, _, Rtab = loaded.data
    # The caller has established the complete fusion rung. Check every
    # supplied R before deriving dimensions or modular data. Rank one has a
    # unique trivial braiding even though its
    # compact R table is empty; for higher rank an empty R table supplies only
    # fusion data.
    has_nonunit = any(a != unit for a in labels)
    if !(isempty(Rtab) && has_nonunit)
        braided = _verify_braided_after_fusion_loaded(loaded; progress = progress)
        braided[1] == :PROVED || return braided
    end
    _classify_modular_after_lower_loaded(loaded; progress = progress)
end

function _verify_modular_loaded(loaded; progress = nothing)
    fusion = _verify_fusion_category_loaded(loaded; progress = progress)
    fusion[1] == :PROVED || return fusion
    _classify_scalar_after_fusion(loaded; progress = progress)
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

    (
        verdict = _classify_scalar_after_fusion(child_loaded),
        loaded = child_loaded)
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
    results = [_verify_modular_child(prepared.parent, path) for path in child_paths]
    (
        parent = prepared.verdict,
        children = [result.verdict for result in results])
end

"""Classify a stream of scalar files, reusing at most one proved N/F parent.

Every file is parsed and its metadata checked anew. Reuse requires exact
equality of labels, unit, N and F; a changed presentation receives a fresh
fusion proof, never an inferred equivalence. Every R table and applicable
classification predicate is checked independently. Only in-process exact
proof state is retained; no serialized cache or resume token exists.

Call `emit(path, verdict_or_exception, seconds)` immediately after each file,
so the existing consumer can persist complete prefixes. An emit failure
propagates; an observation failure cannot alter mathematics. `progress`, when
supplied, receives `(path, event)` from the existing exact-stage observers.
"""
function verify_modular_batch(emit, paths; progress = nothing)
    parent = nothing
    for path in paths
        observe = progress === nothing ? nothing : event -> progress(path, event)
        started = time_ns()
        result = try
            loaded, input_error = _safe_load(
                input_path -> _load_scalar_spec_envelope(input_path; progress = observe), path)
            if input_error !== nothing
                input_error
            else
                metadata_error = _scalar_metadata_gate(loaded)
                if metadata_error !== nothing
                    metadata_error
                elseif parent !== nothing && _scalar_child_matches_parent(parent, loaded)
                    _classify_scalar_after_fusion(loaded; progress = observe)
                else
                    prepared = _certify_scalar_fusion_loaded(loaded; progress = observe)
                    parent = prepared.parent
                    parent === nothing ? prepared.verdict :
                        _classify_scalar_after_fusion(loaded; progress = observe)
                end
            end
        catch err
            err isa InterruptException && rethrow()
            err
        end
        emit(path, result, Float64(time_ns() - started) / 1.0e9)
    end
    nothing
end
end
