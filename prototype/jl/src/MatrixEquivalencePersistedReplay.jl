"""Exact matrix-pair certificate mathematics for already proved parents.

The Python presentation-pair owner checks the complete recorded inputs,
positive-parent dependencies and byte bindings, then assembles the retained
receipt. This kernel reconstructs the two exact presentations once and checks
the complete C7 certificate. It does not mint a receipt or reprove C1--C5.

Positive witnesses retain the full dual-label gauge check; searched results
retain their declared route and map accounting. Self-braiding exclusions
recompute the exact trace-count obstruction across all self channels; other
negatives independently exhaust the complete unit-fixing based-ring maps and replay every required exact
unit-ideal certificate. Parent reconstruction and the polynomial compiler are
shared with the producer; process separation is not algorithmic independence.

scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
  The fusion-profile terminal branches use only the theorem that fixed-fusion
  gauge orbits, together with exhaustive unit-fixing based-ring relabellings,
  are the monoidal-equivalence classes. Both complete parents have checked
  validity dependencies. Searched outcomes freshly exhaust the maps; every same-ring
  negative certificate addresses the full-gauge proposition.  No global
  quotient or census claim is inherited.
scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
  The braided-profile branches use the displayed simultaneous F/R gauge and
  based-ring relabelling action.  The stabilizer result is not used for replay
  soundness, and no enumeration, quotient-completeness, or census claim is
  inherited.

"""
module MatrixEquivalencePersistedReplay

include(joinpath(@__DIR__, "MatrixEquivalence.jl"))
using .MatrixEquivalence

export replay_pair_result

const DualBasis = MatrixEquivalence.MatrixGaugeWitnessDualBasis
const _TERMINAL_OUTCOMES = Set(["EQUIVALENT", "DISTINCT"])
const _EQUIVALENT_EVIDENCE_FIELDS = Set([
    "equivalence_ruleset", "based_ring_isomorphism_count",
    "mapping_direction", "target_to_source_labels",
    "gauge_coordinate_basis", "target_basis_gauge",
    "witness_replay", "witness_checker_ruleset",
    "witness_search_route", "arithmetic"])
const _BASED_RING_DISTINCT_EVIDENCE_FIELDS = Set([
    "equivalence_ruleset", "based_ring_isomorphism_count",
    "based_ring_isomorphism_search_exhausted"])
const _UNIT_IDEAL_DISTINCT_EVIDENCE_FIELDS = Set([
    "equivalence_ruleset", "based_ring_isomorphism_count",
    "based_ring_isomorphism_search_exhausted",
    "unit_ideal_certificates", "arithmetic"])
const _UNIT_IDEAL_CERTIFICATE_FIELDS = Set([
    "schema", "ruleset", "mapping_direction",
    "target_to_source_labels", "polynomial_coordinate_basis",
    "profile_braided", "variables", "coeff_field",
    "generator_encoding", "generators", "cofactors",
    "candidate_sha256", "reference_sha256"])


_nv(side, a, b, c) = get(side.fusion, (a, b, c), 0)

"A necessary object signature used only to prune an otherwise exhaustive search."
function _ring_object_signature(side, object)
    (
        object == side.unit,
        Tuple(sort!([
            _nv(side, object, b, c)
            for b in side.labels for c in side.labels])),
        Tuple(sort!([
            _nv(side, b, object, c)
            for b in side.labels for c in side.labels])),
        Tuple(sort!([
            _nv(side, b, c, object)
            for b in side.labels for c in side.labels])))
end

"""Freshly exhaust all unit-fixing based-ring maps.

This is deliberately separate from `MatrixEquivalence.based_ring_isomorphisms`.
The signatures are necessary invariants only; every completed map is checked
against the complete fusion tensor, so pruning cannot create a false negative.
"""
function _unit_fixing_based_ring_isomorphisms(candidate, reference)
    length(candidate.labels) == length(reference.labels) ||
        return Vector{Dict{String,String}}()
    signatures_candidate = Dict(
        label => _ring_object_signature(candidate, label)
        for label in candidate.labels)
    signatures_reference = Dict(
        label => _ring_object_signature(reference, label)
        for label in reference.labels)
    choices = Dict(
        label => sort!([
            source for source in reference.labels
            if signatures_candidate[label] ==
                signatures_reference[source]])
        for label in candidate.labels)
    any(isempty, values(choices)) &&
        return Vector{Dict{String,String}}()
    reference.unit in choices[candidate.unit] ||
        return Vector{Dict{String,String}}()

    order = sort!(
        [label for label in candidate.labels
         if label != candidate.unit];
        by = label -> (length(choices[label]), label))
    mapping = Dict(candidate.unit => reference.unit)
    used = Set([reference.unit])
    out = Vector{Dict{String,String}}()

    function visit(position)
        if position > length(order)
            all(
                _nv(candidate, a, b, c) ==
                    _nv(reference,
                        mapping[a], mapping[b], mapping[c])
                for a in candidate.labels
                for b in candidate.labels
                for c in candidate.labels) &&
                push!(out, copy(mapping))
            return
        end
        target = order[position]
        for source in choices[target]
            source in used && continue
            source == reference.unit && continue
            mapping[target] = source
            push!(used, source)
            assigned = collect(keys(mapping))
            partial_ok = all(
                _nv(candidate, a, b, c) ==
                    _nv(reference,
                        mapping[a], mapping[b], mapping[c])
                for a in assigned
                for b in assigned
                for c in assigned)
            partial_ok && visit(position + 1)
            delete!(used, source)
            delete!(mapping, target)
        end
    end
    visit(1)
    out
end

function _string_map(value)
    value isa AbstractDict || return nothing
    all(key -> key isa String, keys(value)) || return nothing
    all(item -> item isa String, values(value)) || return nothing
    Dict{String,String}(key => item for (key, item) in value)
end

function _map_key(mapping, target_labels)
    Tuple(mapping[label] for label in target_labels)
end

function _exact_nonnegative_integer(value)
    value isa Integer && !(value isa Bool) && value >= 0
end

function _has_exact_fields(value, expected)
    value isa AbstractDict || return false
    all(key -> key isa String, keys(value)) || return false
    Set(keys(value)) == expected
end

function _common_evidence_valid(evidence, isomorphism_count)
    get(evidence, "equivalence_ruleset", nothing) ==
        MatrixEquivalence.PAIR_RULESET || return false
    count = get(evidence, "based_ring_isomorphism_count", nothing)
    isomorphism_count === nothing && return count === nothing
    _exact_nonnegative_integer(count) || return false
    count == isomorphism_count
end

"""Replay one exact orbit witness.

The categorical lift from an exact relabelling-and-gauge witness uses
scientific-ref:
Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
For the braided branch it additionally uses the simultaneous F/R action in
scientific-ref:
Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
This adapter is search-independent but shares the landed matrix-equation
checker; it is not an implementation-independent verifier.
"""
function _replay_equivalent(candidate, reference, evidence,
                            profile, isomorphisms; progress = nothing)
    supplied = isomorphisms === nothing
    _has_exact_fields(evidence, _EQUIVALENT_EVIDENCE_FIELDS) ||
        return (false, Dict{String,Any}(),
                "positive evidence has the wrong exact field set")
    _common_evidence_valid(evidence, supplied ? nothing : length(isomorphisms)) ||
        return (false, Dict{String,Any}(),
                "positive evidence has inconsistent ring-isomorphism accounting")
    get(evidence, "mapping_direction", nothing) ==
        MatrixEquivalence.MAPPING_DIRECTION ||
        return (false, Dict{String,Any}(),
                "positive evidence has the wrong mapping direction")
    get(evidence, "gauge_coordinate_basis", nothing) ==
        MatrixEquivalence.GAUGE_COORDINATE_BASIS ||
        return (false, Dict{String,Any}(),
                "positive evidence has the wrong gauge coordinate basis")
    get(evidence, "witness_replay", nothing) == "PROVED" ||
        return (false, Dict{String,Any}(),
                "positive evidence lacks the declared exact witness replay")
    get(evidence, "witness_checker_ruleset", nothing) ==
        DualBasis.DUAL_BASIS_WITNESS_RULESET ||
        return (false, Dict{String,Any}(),
                "positive evidence names the wrong witness checker")
    mapping = _string_map(get(
        evidence, "target_to_source_labels", nothing))
    mapping === nothing &&
        return (false, Dict{String,Any}(),
                "positive evidence has a malformed label map")
    map_key = try
        _map_key(mapping, candidate.labels)
    catch error
        (error isa InterruptException || error isa OutOfMemoryError) &&
            rethrow()
        nothing
    end
    map_key === nothing &&
        return (false, Dict{String,Any}(),
                "positive evidence label map has the wrong target domain")
    supplied || map_key in Set(_map_key(sigma, candidate.labels)
                   for sigma in isomorphisms) ||
        return (false, Dict{String,Any}(),
                "positive evidence map is not an exhausted based-ring isomorphism")

    braided = profile == "braided_fusion_category"
    serialized_gauge = get(evidence, "target_basis_gauge", nothing)
    serialized_gauge isa AbstractDict ||
        return (false, Dict{String,Any}(),
                "positive evidence has no serialized target-basis gauge")
    gauge = try
        MatrixEquivalence.witness_gauge_matrices(
            serialized_gauge, candidate.labels, candidate.fusion)
    catch error
        (error isa InterruptException || error isa OutOfMemoryError) &&
            rethrow()
        nothing
    end
    gauge === nothing &&
        return (false, Dict{String,Any}(),
                "serialized target-basis gauge is malformed")

    direct_ordinal = supplied ? nothing : findfirst(
        sigma -> MatrixEquivalence._sigma_fast_path(
            candidate, reference, sigma, braided),
        isomorphisms)
    structured = !supplied && direct_ordinal === nothing ?
        MatrixEquivalence._structured_permutation_pair_witness(
            candidate, reference, isomorphisms;
            braided = braided, progress = progress) :
        nothing
    expected_route = if supplied
        ("SUPPLIED_EXACT_WITNESS_REPLAY", "EXACT_QQBAR")
    elseif direct_ordinal !== nothing
        identity_gauge = MatrixEquivalence._full_gauge_dict(
            candidate, Dict{NTuple{3,String},Any}())
        direct_map_key = _map_key(
            isomorphisms[direct_ordinal], candidate.labels)
        map_key == direct_map_key && gauge == identity_gauge ?
            ("DIRECT_EXACT_WITNESS_REPLAY", "EXACT_QQBAR") :
            nothing
    elseif structured !== nothing
        structured_map_key = _map_key(
            structured.sigma, candidate.labels)
        map_key == structured_map_key && gauge == structured.gauge ?
            ("STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY",
             "EXACT_QQBAR") :
            nothing
    else
        ("QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY",
         "EXACT_QQBAR_AND_QQ_GROEBNER")
    end
    expected_route !== nothing &&
        (get(evidence, "witness_search_route", nothing),
         get(evidence, "arithmetic", nothing)) == expected_route ||
        return (false, Dict{String,Any}(),
                "positive evidence route/arithmetic does not match the exact witness-search state")
    MatrixEquivalence._emit_progress(
        progress, "PERSISTED_GAUGE_WITNESS_REPLAY", "PAIR",
        "candidate-reference", 1, 1, "STARTED")
    started = time_ns()
    replay = DualBasis.verify_matrix_parent_gauge_witness_dual_basis(
            candidate.labels, candidate.unit, candidate.fusion,
            reference.labels, reference.unit, reference.fusion,
            reference.FM, braided ? reference.RM : nothing,
            candidate.FM, braided ? candidate.RM : nothing,
            mapping, gauge)
    MatrixEquivalence._emit_progress(
        progress, "PERSISTED_GAUGE_WITNESS_REPLAY", "PAIR",
        "candidate-reference", 1, 1, "RETURNED";
        message =
            "proved=$(replay[1] == :PROVED) " *
            "elapsed_ns=$(time_ns() - started)")
    replay[1] == :PROVED ||
        return (false, Dict{String,Any}(),
                "dual-label-basis exact witness replay failed")
    (true,
     Dict{String,Any}(
         "proof_replay_kind" =>
             "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS",
         "unit_fixing_based_ring_isomorphism_count_recomputed" =>
             supplied ? nothing : length(isomorphisms),
         "witness_checker_ruleset" => replay[3]["ruleset"],
         "implementation_independent" => false,
         (supplied ? ["supplied_witness_only" => true] : Pair{String,Any}[])...),
     "")
end

"""Replay the necessary based-ring exclusion.

The categorical implication uses scientific-ref:
Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
For a braided request it also uses the simultaneous action in scientific-ref:
Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
Any admitted equivalence induces one of the freshly exhausted unit-fixing
maps.
"""
function _replay_based_ring_distinct(evidence, isomorphisms)
    _has_exact_fields(
        evidence, _BASED_RING_DISTINCT_EVIDENCE_FIELDS) ||
        return (false, Dict{String,Any}(),
                "based-ring exclusion has the wrong exact evidence field set")
    isempty(isomorphisms) ||
        return (false, Dict{String,Any}(),
                "fresh based-ring exhaustion found an isomorphism")
    _common_evidence_valid(evidence, 0) ||
        return (false, Dict{String,Any}(),
                "based-ring exclusion has inconsistent isomorphism accounting")
    get(evidence, "based_ring_isomorphism_search_exhausted", nothing) === true ||
        return (false, Dict{String,Any}(),
                "based-ring exclusion does not declare exhaustive search")
    (true,
     Dict{String,Any}(
         "proof_replay_kind" =>
             "FRESH_EXHAUSTIVE_UNIT_FIXING_BASED_RING_EXCLUSION",
         "unit_fixing_based_ring_isomorphism_count_recomputed" => 0,
         "enumerator_implementation_separate_from_producer" => true,
         "parent_loader_independent" => false,
         "implementation_independent" => false),
     "")
end

"""Replay full-gauge exclusion for every exhausted label map.

Each exact cofactor identity directly rules out a full-gauge solution for its
map.  Exhaustive exclusion becomes categorical distinctness by scientific-ref:
Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
At the braided profile it also uses the simultaneous action in scientific-ref:
Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
The generator compiler remains shared, so this is not
implementation-independent.
"""
function _replay_unit_ideal_distinct(
        candidate, reference, profile, evidence, isomorphisms;
        progress = nothing)
    _has_exact_fields(
        evidence, _UNIT_IDEAL_DISTINCT_EVIDENCE_FIELDS) ||
        return (false, Dict{String,Any}(),
                "unit-ideal evidence has the wrong exact field set")
    isempty(isomorphisms) &&
        return (false, Dict{String,Any}(),
                "unit-ideal proof kind requires at least one based-ring isomorphism")
    _common_evidence_valid(evidence, length(isomorphisms)) ||
        return (false, Dict{String,Any}(),
                "unit-ideal evidence has inconsistent isomorphism accounting")
    get(evidence, "based_ring_isomorphism_search_exhausted", nothing) === true ||
        return (false, Dict{String,Any}(),
                "unit-ideal evidence does not declare exhaustive map search")
    get(evidence, "arithmetic", nothing) ==
        "EXACT_QQ_GROEBNER_WITH_ENGINE_FREE_REPLAY" ||
        return (false, Dict{String,Any}(),
                "unit-ideal evidence has the wrong arithmetic contract")
    certificates = get(evidence, "unit_ideal_certificates", nothing)
    certificates isa AbstractVector ||
        return (false, Dict{String,Any}(),
                "unit-ideal evidence does not contain a certificate vector")
    length(certificates) == length(isomorphisms) ||
        return (false, Dict{String,Any}(),
                "unit-ideal certificate count does not cover every label map")

    expected_maps = Set(
        _map_key(sigma, candidate.labels)
        for sigma in isomorphisms)
    expected_braided = profile == "braided_fusion_category"
    replayed_maps = Set{Any}()
    for (ordinal, certificate) in enumerate(certificates)
        _has_exact_fields(
            certificate, _UNIT_IDEAL_CERTIFICATE_FIELDS) ||
            return (false, Dict{String,Any}(),
                    "a unit-ideal certificate has the wrong exact field set")
        get(certificate, "profile_braided", nothing) === expected_braided ||
            return (false, Dict{String,Any}(),
                    "a unit-ideal certificate is bound to a different categorical profile")
        mapping = _string_map(get(
            certificate, "target_to_source_labels", nothing))
        mapping === nothing &&
            return (false, Dict{String,Any}(),
                    "a unit-ideal certificate has a malformed label map")
        key = try
            _map_key(mapping, candidate.labels)
        catch error
            (error isa InterruptException || error isa OutOfMemoryError) &&
                rethrow()
            nothing
        end
        if key === nothing || !(key in expected_maps) || key in replayed_maps
            return (false, Dict{String,Any}(),
                    "unit-ideal certificate maps are missing, extraneous, or duplicated")
        end
        unit_id = "certificate-" * lpad(string(ordinal), 6, '0')
        generator_count = length(certificate["generators"])
        cofactor_count = length(certificate["cofactors"])
        MatrixEquivalence._emit_progress(
            progress, "PERSISTED_UNIT_IDEAL_CERTIFICATE_REPLAY",
            "CERTIFICATE", unit_id, ordinal, length(certificates),
            "STARTED";
            message =
                "generators=$generator_count cofactors=$cofactor_count")
        started = time_ns()
        replayed = MatrixEquivalence._replay_distinct_certificate_loaded(
            candidate, reference, certificate)
        MatrixEquivalence._emit_progress(
            progress, "PERSISTED_UNIT_IDEAL_CERTIFICATE_REPLAY",
            "CERTIFICATE", unit_id, ordinal, length(certificates),
            "RETURNED";
            message =
                "verified=$replayed elapsed_ns=$(time_ns() - started)")
        replayed ||
            return (false, Dict{String,Any}(),
                    "an exact unit-ideal certificate failed engine-free replay")
        push!(replayed_maps, key)
    end
    replayed_maps == expected_maps ||
        return (false, Dict{String,Any}(),
                "unit-ideal certificates do not cover the exhausted map set")
    (true,
     Dict{String,Any}(
         "proof_replay_kind" =>
             "ALL_MAPS_EXACT_UNIT_IDEAL_ENGINE_FREE_REPLAY",
         "unit_fixing_based_ring_isomorphism_count_recomputed" =>
             length(isomorphisms),
         "unit_ideal_certificates_replayed" => length(certificates),
         "groebner_engine_independent" => true,
         "categorical_proposition_compiler_independent" => false,
         "implementation_independent" => false),
     "")
end

function _replay_terminal_loaded(
        candidate, reference, profile, result; progress = nothing)
    outcome = result["outcome"]
    proof_kind = result["proof_kind"]
    outcome isa String && proof_kind isa String ||
        return (false, Dict{String,Any}(),
                "outcome or proof kind is not a string")
    outcome in _TERMINAL_OUTCOMES ||
        return (false, Dict{String,Any}(),
                "serialized result is not terminal")
    evidence = result["evidence"]
    if outcome=="DISTINCT" && proof_kind=="EXACT_SELF_BRAIDING_TRACE_EXCLUSION"
        profile=="braided_fusion_category" ||
            return (false,Dict{String,Any}(),"self-braiding is not a fusion-profile invariant")
        MatrixEquivalence._emit_progress(progress,"PERSISTED_SELF_BRAIDING_TRACE","PAIR",
            "candidate-reference",1,1,"STARTED")
        obstruction=MatrixEquivalence._self_braiding_trace_obstruction(candidate,reference)
        valid=obstruction!==nothing && MatrixEquivalence.canonical_json(evidence)==MatrixEquivalence.canonical_json(Dict{String,Any}(
            "equivalence_ruleset"=>MatrixEquivalence.PAIR_RULESET,
            "self_braiding_trace_obstruction"=>obstruction))
        MatrixEquivalence._emit_progress(progress,"PERSISTED_SELF_BRAIDING_TRACE","PAIR",
            "candidate-reference",1,1,"RETURNED";message="valid=$valid")
        valid || return (false,Dict{String,Any}(),"self-braiding trace obstruction did not replay")
        return (true,Dict{String,Any}(
            "proof_replay_kind"=>"FRESH_EXACT_SELF_BRAIDING_TRACE_EXCLUSION",
            "unit_fixing_based_ring_isomorphism_count_recomputed"=>nothing,
            "implementation_independent"=>false),"")
    end
    if outcome == "EQUIVALENT" && proof_kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH" &&
            get(evidence, "witness_search_route", nothing) == "SUPPLIED_EXACT_WITNESS_REPLAY"
        # One checked bijection and all F/R gauge equations suffice for a
        # positive witness. Negatives without a global obstruction exhaust maps below.
        return _replay_equivalent(candidate, reference, evidence, profile, nothing;
                                  progress = progress)
    end
    MatrixEquivalence._emit_progress(
        progress, "PERSISTED_BASED_RING_ISOMORPHISM_SEARCH", "PAIR",
        "candidate-reference", 1, 1, "STARTED")
    isomorphism_started = time_ns()
    isomorphisms = _unit_fixing_based_ring_isomorphisms(
        candidate, reference)
    MatrixEquivalence._emit_progress(
        progress, "PERSISTED_BASED_RING_ISOMORPHISM_SEARCH", "PAIR",
        "candidate-reference", 1, 1, "RETURNED";
        message =
            "isomorphisms=$(length(isomorphisms)) " *
            "elapsed_ns=$(time_ns() - isomorphism_started)")
    evidence = result["evidence"]

    if outcome == "EQUIVALENT" &&
       proof_kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
        return _replay_equivalent(
            candidate, reference, evidence,
            profile, isomorphisms; progress = progress)
    elseif outcome == "DISTINCT" &&
           proof_kind ==
               "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION"
        return _replay_based_ring_distinct(evidence, isomorphisms)
    elseif outcome == "DISTINCT" &&
           proof_kind ==
               "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION"
        return _replay_unit_ideal_distinct(
            candidate, reference, profile, evidence, isomorphisms;
            progress = progress)
    end
    (false, Dict{String,Any}(),
     "outcome and proof kind are not an admitted terminal proposal pair")
end


"""Check one parsed terminal result under the caller's complete parent premise.

This is a conditional mathematical kernel, not a standalone complete-category
or retained-evidence reader. The Python boundary owns exact result envelopes,
input binding, positive parents and receipt assembly. Exact coordinate loading,
profile-specific proof checks and every C7 predicate still run here.
"""
function replay_pair_result(candidate_path, reference_path, profile, result;
                            progress = nothing)
    rejected(detail) = Dict{String,Any}(
        "replay_state" => "REPLAY_REJECTED", "detail" => detail,
        "proof_replay" => Dict{String,Any}())
    try
        profile in ("fusion_category", "braided_fusion_category") ||
            return rejected("unsupported matrix certificate profile")
        result isa AbstractDict && get(result, "categorical_profile", nothing) == profile ||
            return rejected("matrix certificate has a different categorical profile")
        candidate = MatrixEquivalence._load_proved_side(
            candidate_path; progress = progress, unit_id = "persisted-candidate")
        reference = MatrixEquivalence._load_proved_side(
            reference_path; progress = progress, unit_id = "persisted-reference")
        replayed, proof, detail = _replay_terminal_loaded(
            candidate, reference, profile, result; progress = progress)
        replayed || return rejected(detail)
        Dict{String,Any}(
            "replay_state" => "EXACT_TERMINAL_REPLAY_VALID",
            "detail" => "", "proof_replay" => proof)
    catch error
        (error isa InterruptException || error isa OutOfMemoryError) && rethrow()
        rejected("matrix certificate reconstruction or replay failed")
    end
end

end # module
