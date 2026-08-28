"""Exact persisted replay of one serialized matrix candidate-pair result.

This proposal-only module never trusts the serialized outcome.  Its standalone
entry binds the exact candidate, reference, and result bytes, re-proves both
parent profiles, and then re-evaluates the declared terminal proof kind.  Its
proved-parent entry additionally binds the existing exact positive-parent pair
and consumes those receipts while skipping repeated object predicates; both
entries freshly replay the complete declared C7 proof:

* `EQUIVALENT` rebuilds the target-to-source label map and target-basis gauge
  and calls the exact dual-label-basis witness checker.
* based-ring `DISTINCT` independently re-exhausts all unit-fixing based-ring
  isomorphisms and requires the set to be empty.
* same-ring `DISTINCT` independently re-exhausts the finite label maps, checks
  exact map coverage, and replays every serialized unit-ideal certificate.

The last replay is independent of the Groebner engine but intentionally uses
the same audited categorical proposition compiler as `MatrixEquivalence`; it
is not implementation-independent.  Nonterminal or invalid pair outcomes are
rejected and can never become evidence through this surface.

scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
  The fusion-profile terminal branches use only the theorem that fixed-fusion
  gauge orbits, together with exhaustive unit-fixing based-ring relabellings,
  are the monoidal-equivalence classes.  Both complete parents are re-proved,
  the finite relabelling set is freshly exhausted, and every same-ring
  negative certificate addresses the full-gauge proposition.  No global
  quotient or census claim is inherited.
scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
  The braided-profile branches use the displayed simultaneous F/R gauge and
  based-ring relabelling action.  The stabilizer result is not used for replay
  soundness, and no enumeration, quotient-completeness, or census claim is
  inherited.

Every returned authority bit is false.  A successful receipt establishes only
that one persisted proposal result replayed against the exact bound bytes; it
does not attest process history, producer/search independence, or caller
isolation.  The companion CLI and its tests establish fresh-process separation
operationally.  The receipt releases no rule and grants no admission, identity,
quotient, census, writer, or product authority.
"""
module MatrixEquivalencePersistedReplay

include(joinpath(@__DIR__, "MatrixEquivalence.jl"))
using .MatrixEquivalence
import JSON, SHA

export replay_persisted_pair_result,
       replay_persisted_proved_parent_pair_result,
       REPLAY_SCHEMA, REPLAY_RULESET, REPLAY_CLAIM_SCOPE,
       PROVED_PARENT_REPLAY_SCHEMA, PROVED_PARENT_REPLAY_RULESET,
       PROVED_PARENT_REPLAY_CLAIM_SCOPE

const REPLAY_SCHEMA =
    "matrix-equivalence-persisted-replay@proposal-v1"
const REPLAY_RULESET =
    "equivalence@v2-candidate-pair-persisted-replay@proposal-v1"
const REPLAY_CLAIM_SCOPE =
    "one_serialized_candidate_pair_result_only_" *
    "proposal_replay_no_rule_release_no_admission_no_identity_" *
    "no_global_quotient_no_census_no_writer_no_product"
const PROVED_PARENT_REPLAY_SCHEMA =
    "matrix-equivalence-proved-parent-persisted-replay@proposal-v1"
const PROVED_PARENT_REPLAY_RULESET =
    "equivalence@v2-proved-parent-pair-persisted-replay@proposal-v1"
const PROVED_PARENT_REPLAY_CLAIM_SCOPE =
    "one_serialized_candidate_pair_result_with_two_exact_positive_parents_" *
    "proposal_replay_no_rule_release_no_admission_no_identity_" *
    "no_global_quotient_no_census_no_writer_no_product"
const DualBasis = MatrixEquivalence.MatrixGaugeWitnessDualBasis

const _PAIR_TOP_LEVEL_FIELDS = Set([
    "schema", "ruleset", "claim_scope", "outcome",
    "categorical_profile", "proof_kind", "detail", "evidence",
    "subjects"])
const _SUBJECT_PAIR_FIELDS = Set(["schema", "candidate", "reference"])
const _SUBJECT_FIELDS = Set([
    "schema", "role", "media_type", "byte_count",
    "digest_algorithm", "sha256"])
const _TERMINAL_OUTCOMES = Set(["EQUIVALENT", "DISTINCT"])
const _NONTERMINAL_OUTCOMES = Set([
    "INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID"])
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

function _authority()
    Dict{String,Any}(
        "released_scientific_verdict" => false,
        "rule_release" => false,
        "candidate_admission" => false,
        "category_identity" => false,
        "global_quotient" => false,
        "census" => false,
        "writer" => false,
        "product_database" => false)
end

function _receipt(state, detail, bindings;
                  replayed_outcome = nothing,
                  replayed_proof_kind = nothing,
                  proof_replay = Dict{String,Any}(),
                  schema = REPLAY_SCHEMA,
                  ruleset = REPLAY_RULESET,
                  claim_scope = REPLAY_CLAIM_SCOPE)
    Dict{String,Any}(
        "schema" => schema,
        "ruleset" => ruleset,
        "claim_scope" => claim_scope,
        "replay_state" => state,
        "detail" => detail,
        "proposal_terminal_replay_valid" =>
            state == "EXACT_TERMINAL_REPLAY_VALID",
        "replayed_pair_outcome" => replayed_outcome,
        "replayed_pair_proof_kind" => replayed_proof_kind,
        "proof_replay" => proof_replay,
        "bindings" => bindings,
        "authority" => _authority())
end

function _sha256(bytes)
    SHA.bytes2hex(SHA.sha256(bytes))
end

function _byte_binding(path, role, media_type)
    bytes = read(path)
    binding = Dict{String,Any}(
        "schema" => "exact-input-byte-binding@proposal-v1",
        "role" => role,
        "media_type" => media_type,
        "byte_count" => length(bytes),
        "digest_algorithm" => "sha256",
        "sha256" => _sha256(bytes))
    bytes, binding
end

"""Parse the already-bound result bytes without a duplicate-key collapse.

The ordinary `JSON.jl` dictionary materializer silently keeps one occurrence
of a repeated member.  Reuse the exact verifier's recursive dictionary here so
the second occurrence is rejected while the JSON tree is being materialized,
including inside subjects, evidence, certificates, and algebraic values.  In
particular, this is not a parse-then-canonicalize check: no semantic consumer
can observe a collapsed result document.
"""
function _parse_bound_result_document(bytes)
    parsed = try
        JSON.parse(
            String(bytes);
            dicttype = MatrixEquivalence.Verify._UniqueJSONDict)
    catch error
        error isa MatrixEquivalence.Verify.SpecificationInputError &&
            rethrow()
        (error isa ArgumentError || error isa BoundsError) ||
            rethrow()
        throw(MatrixEquivalence.Verify.SpecificationInputError(
            "invalid serialized pair-result JSON: " *
            sprint(showerror, error)))
    end
    MatrixEquivalence.Verify._plain_json(parsed)
end

function _same_byte_binding(left, right)
    left isa AbstractDict && right isa AbstractDict || return false
    get(left, "byte_count", nothing) == get(right, "byte_count", nothing) &&
        get(left, "sha256", nothing) == get(right, "sha256", nothing)
end

function _bindings(candidate, reference, result, requested_profile)
    Dict{String,Any}(
        "candidate" => candidate,
        "reference" => reference,
        "serialized_result" => result,
        "requested_profile" => requested_profile,
        "expected_pair_schema" => MatrixEquivalence.PAIR_SCHEMA,
        "expected_pair_ruleset" => MatrixEquivalence.PAIR_RULESET,
        "expected_pair_claim_scope" => MatrixEquivalence.CLAIM_SCOPE)
end

function _proved_parent_bindings(
        candidate, reference, result, parent_pair, requested_profile)
    bindings = _bindings(
        candidate, reference, result, requested_profile)
    bindings["proved_parent_pair"] = parent_pair
    bindings["expected_proved_parent_pair_schema"] =
        "scientific-exact-presentation-pair@v1-candidate"
    bindings
end

function _declared_subject_matches(declared, actual, role)
    declared isa AbstractDict || return false
    Set(String.(collect(keys(declared)))) == _SUBJECT_FIELDS || return false
    get(declared, "schema", nothing) ==
        "exact-input-byte-binding@proposal-v1" || return false
    get(declared, "role", nothing) == role || return false
    get(declared, "media_type", nothing) == "application/json" || return false
    get(declared, "digest_algorithm", nothing) == "sha256" || return false
    byte_count = get(declared, "byte_count", nothing)
    byte_count isa Integer && !(byte_count isa Bool) && byte_count >= 0 ||
        return false
    byte_count == actual["byte_count"] || return false
    sha256 = get(declared, "sha256", nothing)
    sha256 isa String && sha256 == actual["sha256"]
end

function _subjects_match(result, candidate_binding, reference_binding)
    subjects = get(result, "subjects", nothing)
    subjects isa AbstractDict || return false
    Set(String.(collect(keys(subjects)))) == _SUBJECT_PAIR_FIELDS || return false
    get(subjects, "schema", nothing) ==
        MatrixEquivalence.SUBJECT_PAIR_SCHEMA || return false
    _declared_subject_matches(
        get(subjects, "candidate", nothing),
        candidate_binding, "candidate") || return false
    _declared_subject_matches(
        get(subjects, "reference", nothing),
        reference_binding, "reference")
end

function _valid_envelope(result, requested_profile,
                         candidate_binding, reference_binding)
    result isa AbstractDict ||
        return (false, "serialized pair result is not a JSON object")
    Set(String.(collect(keys(result)))) == _PAIR_TOP_LEVEL_FIELDS ||
        return (false, "serialized pair result has the wrong top-level field set")
    get(result, "schema", nothing) == MatrixEquivalence.PAIR_SCHEMA ||
        return (false, "serialized pair result has the wrong schema")
    get(result, "ruleset", nothing) == MatrixEquivalence.PAIR_RULESET ||
        return (false, "serialized pair result has the wrong ruleset")
    get(result, "claim_scope", nothing) == MatrixEquivalence.CLAIM_SCOPE ||
        return (false, "serialized pair result has the wrong claim scope")
    requested_profile in (
        "fusion_category", "braided_fusion_category") ||
        return (false, "requested replay profile is unsupported")
    get(result, "categorical_profile", nothing) == requested_profile ||
        return (false, "serialized pair result is bound to a different profile")
    get(result, "detail", nothing) isa String ||
        return (false, "serialized pair result detail is not a string")
    get(result, "evidence", nothing) isa AbstractDict ||
        return (false, "serialized pair evidence is not an object")
    _subjects_match(result, candidate_binding, reference_binding) ||
        return (false, "serialized subject bindings do not match the exact inputs")
    (true, "")
end

function _load_proved_pair(
        candidate_path, reference_path, profile; progress = nothing)
    candidate, candidate_state, _ =
        MatrixEquivalence._load_side(
            candidate_path, profile;
            progress = progress, unit_id = "persisted-candidate")
    candidate !== nothing && candidate_state == "PROVED" ||
        return (nothing, nothing,
                "candidate does not replay as proved at the bound profile")
    reference, reference_state, _ =
        MatrixEquivalence._load_side(
            reference_path, profile;
            progress = progress, unit_id = "persisted-reference")
    reference !== nothing && reference_state == "PROVED" ||
        return (nothing, nothing,
                "reference does not replay as proved at the bound profile")
    (candidate, reference, "")
end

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
    _has_exact_fields(evidence, _EQUIVALENT_EVIDENCE_FIELDS) ||
        return (false, Dict{String,Any}(),
                "positive evidence has the wrong exact field set")
    _common_evidence_valid(evidence, length(isomorphisms)) ||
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
    map_key in Set(_map_key(sigma, candidate.labels)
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

    direct_ordinal = findfirst(
        sigma -> MatrixEquivalence._sigma_fast_path(
            candidate, reference, sigma, braided),
        isomorphisms)
    structured = direct_ordinal === nothing ?
        MatrixEquivalence._structured_permutation_pair_witness(
            candidate, reference, isomorphisms;
            braided = braided, progress = progress) :
        nothing
    expected_route = if direct_ordinal !== nothing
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
             length(isomorphisms),
         "witness_checker_ruleset" => replay[3]["ruleset"],
         "implementation_independent" => false),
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

function _replay_terminal(
        candidate_path, reference_path, profile, result;
        progress = nothing)
    candidate, reference, load_error = _load_proved_pair(
        candidate_path, reference_path, profile; progress = progress)
    candidate === nothing &&
        return (false, Dict{String,Any}(), load_error)
    _replay_terminal_loaded(
        candidate, reference, profile, result; progress = progress)
end

function _replay_terminal_with_proved_parents(
        candidate_path, reference_path, profile, result,
        proved_parent_pair_path; progress = nothing)
    pair = MatrixEquivalence._validate_proved_parent_pair(
        proved_parent_pair_path, candidate_path, reference_path, profile)
    candidate = MatrixEquivalence._load_proved_side(
        candidate_path; progress = progress, unit_id = "persisted-candidate")
    reference = MatrixEquivalence._load_proved_side(
        reference_path; progress = progress, unit_id = "persisted-reference")
    replayed, proof_replay, replay_error = _replay_terminal_loaded(
        candidate, reference, profile, result; progress = progress)
    replayed || return (replayed, proof_replay, replay_error)
    proof_replay["proved_parent_receipt_mode"] = true
    proof_replay["repeated_object_verification_skipped"] = true
    proof_replay["proved_parent_pair_validation_independent"] = false
    proof_replay[
        "closed_object_proposition_consumed_from_parent_receipts"] =
        pair["body"]["member_proposition_profile"]
    (true, proof_replay, "")
end

"""Replay one persisted pair result against exact caller-owned inputs.

The explicit `requested_profile` prevents a result file from selecting a
different proposition silently.  Candidate, reference, and serialized-result
paths are hashed before and after replay.  Production callers should still use
immutable content-addressed paths; any detected replacement is rejected.
"""
function _mode_receipt(
        proved_parent_mode, state, detail, bindings; kwargs...)
    _receipt(
        state, detail, bindings;
        schema = proved_parent_mode ?
            PROVED_PARENT_REPLAY_SCHEMA : REPLAY_SCHEMA,
        ruleset = proved_parent_mode ?
            PROVED_PARENT_REPLAY_RULESET : REPLAY_RULESET,
        claim_scope = proved_parent_mode ?
            PROVED_PARENT_REPLAY_CLAIM_SCOPE : REPLAY_CLAIM_SCOPE,
        kwargs...)
end

function _replay_persisted_pair_result(
        candidate_path, reference_path, requested_profile, result_path;
        progress = nothing, proved_parent_pair_path = nothing)
    proved_parent_mode = proved_parent_pair_path !== nothing
    candidate_binding = Dict{String,Any}()
    reference_binding = Dict{String,Any}()
    result_binding = Dict{String,Any}()
    parent_pair_binding = Dict{String,Any}()
    bindings = Dict{String,Any}(
        "requested_profile" => requested_profile,
        "expected_pair_schema" => MatrixEquivalence.PAIR_SCHEMA,
        "expected_pair_ruleset" => MatrixEquivalence.PAIR_RULESET,
        "expected_pair_claim_scope" => MatrixEquivalence.CLAIM_SCOPE)
    try
        _, candidate_binding = _byte_binding(
            candidate_path, "candidate", "application/json")
        _, reference_binding = _byte_binding(
            reference_path, "reference", "application/json")
        result_bytes, result_binding = _byte_binding(
            result_path, "serialized_pair_result", "application/json")
        if proved_parent_mode
            _, parent_pair_binding = _byte_binding(
                proved_parent_pair_path,
                "proved_parent_pair", "application/json")
            bindings = _proved_parent_bindings(
                candidate_binding, reference_binding, result_binding,
                parent_pair_binding, requested_profile)
        else
            bindings = _bindings(
                candidate_binding, reference_binding,
                result_binding, requested_profile)
        end
        result = try
            _parse_bound_result_document(result_bytes)
        catch error
            error isa InterruptException && rethrow()
            error isa OutOfMemoryError && rethrow()
            error isa MatrixEquivalence.Verify.SpecificationInputError ||
                rethrow()
            return _mode_receipt(
                proved_parent_mode,
                "REPLAY_REJECTED",
                "serialized pair result failed the duplicate-key-rejecting exact JSON input contract",
                bindings)
        end
        valid, envelope_error = _valid_envelope(
            result, requested_profile,
            candidate_binding, reference_binding)
        valid || return _mode_receipt(
            proved_parent_mode,
            "REPLAY_REJECTED", envelope_error, bindings)

        outcome = get(result, "outcome", nothing)
        if outcome in _NONTERMINAL_OUTCOMES
            return _mode_receipt(
                proved_parent_mode,
                "NONTERMINAL_RESULT_REJECTED",
                "nonterminal and invalid pair outcomes cannot become evidence",
                bindings)
        end
        outcome in _TERMINAL_OUTCOMES ||
            return _mode_receipt(
                proved_parent_mode,
                "REPLAY_REJECTED",
                "serialized result carries an unknown outcome",
                bindings)

        replayed, proof_replay, replay_error = if proved_parent_mode
            _replay_terminal_with_proved_parents(
                candidate_path, reference_path, requested_profile, result,
                proved_parent_pair_path; progress = progress)
        else
            _replay_terminal(
                candidate_path, reference_path,
                requested_profile, result; progress = progress)
        end

        _, candidate_after = _byte_binding(
            candidate_path, "candidate", "application/json")
        _, reference_after = _byte_binding(
            reference_path, "reference", "application/json")
        _, result_after = _byte_binding(
            result_path, "serialized_pair_result", "application/json")
        parent_pair_after = if proved_parent_mode
            last(_byte_binding(
                proved_parent_pair_path,
                "proved_parent_pair", "application/json"))
        else
            Dict{String,Any}()
        end
        if !_same_byte_binding(candidate_binding, candidate_after) ||
           !_same_byte_binding(reference_binding, reference_after) ||
           !_same_byte_binding(result_binding, result_after) ||
           (proved_parent_mode &&
            !_same_byte_binding(parent_pair_binding, parent_pair_after))
            return _mode_receipt(
                proved_parent_mode,
                "REPLAY_REJECTED",
                "an exact input path changed during persisted replay",
                bindings)
        end
        replayed || return _mode_receipt(
            proved_parent_mode,
            "REPLAY_REJECTED", replay_error, bindings)
        _mode_receipt(
            proved_parent_mode,
            "EXACT_TERMINAL_REPLAY_VALID",
            proved_parent_mode ?
                "the serialized proposal result replayed from exact bound bytes while consuming its positive parent pair" :
                "the serialized proposal result replayed from exact bound bytes",
            bindings;
            replayed_outcome = result["outcome"],
            replayed_proof_kind = result["proof_kind"],
            proof_replay = proof_replay)
    catch error
        error isa InterruptException && rethrow()
        error isa OutOfMemoryError && rethrow()
        _mode_receipt(
            proved_parent_mode,
            "REPLAY_REJECTED",
            "persisted replay failed closed on malformed input or an implementation failure",
            bindings)
    end
end

function replay_persisted_pair_result(
        candidate_path, reference_path, requested_profile, result_path;
        progress = nothing)
    _replay_persisted_pair_result(
        candidate_path, reference_path, requested_profile, result_path;
        progress = progress)
end

"""Freshly replay C7 while consuming an exact positive-parent pair.

The proved-parent document is byte-bound before and after replay and must bind
the same two presentations and requested profile.  Both presentations are
still parsed and reconstructed exactly, but their already proved based-ring,
pentagon, and hexagon predicates are not recomputed.
"""
function replay_persisted_proved_parent_pair_result(
        candidate_path, reference_path, requested_profile, result_path,
        proved_parent_pair_path; progress = nothing)
    _replay_persisted_pair_result(
        candidate_path, reference_path, requested_profile, result_path;
        progress = progress,
        proved_parent_pair_path = proved_parent_pair_path)
end

end # module
