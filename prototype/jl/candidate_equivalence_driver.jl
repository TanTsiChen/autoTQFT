#!/usr/bin/env julia

"""Exact, candidate-centered equivalence for two frozen ``spec@v3`` files.

This driver decides only one pair.  It deliberately does not construct a
catalogue quotient.  A complete scalar coordinate table is compared under
every exact based-ring isomorphism using the released integer-character
lattice invariants.  Matrix-valued close matches remain unsupported until a
general released ``equivalence@v2`` decision procedure exists.

An exact, valid N-only reference can support the necessary-invariant
nonisomorphism exclusion.  Same-ring inputs still require a complete released
equivalence decision and otherwise remain nonterminal.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .Verify, .GaugeClasses
using .ExactRuntimeProbe
import JSON

const SCHEMA = "candidate-equivalence-kernel@v1"
const FUSION_RULESET = "equivalence@v1"
const BRAIDED_RULESET = "equivalence@v1-joint-fr-gauge@2"

function _validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("candidate-equivalence runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported candidate-equivalence runtime request")
    runtime["observation_context"] in (
        "candidate_equivalence_solver_process",
        "candidate_equivalence_fresh_replay_process") ||
        error("candidate-equivalence runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("candidate-equivalence runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error(
                "candidate-equivalence scientific runtime changed at $key")
    end
    runtime
end

function _result(outcome, profile, proof_kind, detail; evidence = Dict{String,Any}())
    Dict{String,Any}(
        "schema" => SCHEMA,
        "scope" => "one_frozen_candidate_one_frozen_reference_only_no_global_quotient",
        "outcome" => outcome,
        "categorical_profile" => profile,
        "proof_kind" => proof_kind,
        "detail" => detail,
        "evidence" => evidence)
end

function _common(path)
    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Verify.SpecificationInputError(
            "candidate equivalence requires exact-root spec@v3"))
    j, labels, unit, Nd, unrecognised, multiplicity_free =
        Verify._load_common(
            path, "spec@v3";
            expected_fields = Verify.SPEC_V3_FIELDS,
            document = document)
    (
        document = j,
        labels = labels,
        unit = unit,
        fusion = Nd,
        unrecognised = unrecognised,
        multiplicity_free = multiplicity_free,
        indexing = get(j, "indexing", nothing))
end

_nv(Nd, a, b, c) = get(Nd, (a, b, c), 0)

function _object_colour(labels, unit, Nd, a)
    entries = sort!([
        _nv(Nd, a, b, c)
        for b in labels for c in labels])
    left_sums = sort!([
        sum(_nv(Nd, a, b, c) for c in labels)
        for b in labels])
    right_sums = sort!([
        sum(_nv(Nd, b, a, c) for c in labels)
        for b in labels])
    (a == unit, Tuple(entries), Tuple(left_sums), Tuple(right_sums))
end

"""Exhaust every unit-fixing based-ring isomorphism A -> B.

Colours prune only.  Every completed bijection is rechecked on the complete
fusion tensor, so correctness does not depend on the pruning invariant.
"""
function _based_ring_isomorphisms(A, B)
    labels_a, labels_b = A.labels, B.labels
    length(labels_a) == length(labels_b) ||
        return Vector{Dict{String,String}}()
    colours_a = Dict(
        a => _object_colour(labels_a, A.unit, A.fusion, a)
        for a in labels_a)
    colours_b = Dict(
        b => _object_colour(labels_b, B.unit, B.fusion, b)
        for b in labels_b)
    candidates = Dict(
        a => [b for b in labels_b if colours_a[a] == colours_b[b]]
        for a in labels_a)
    any(isempty, values(candidates)) &&
        return Vector{Dict{String,String}}()
    order = sort!(collect(labels_a); by = a -> (length(candidates[a]), a))
    out = Vector{Dict{String,String}}()
    mapping = Dict{String,String}()
    used = Set{String}()
    function visit(position)
        if position > length(order)
            all(
                _nv(A.fusion, a, b, c) ==
                    _nv(B.fusion, mapping[a], mapping[b], mapping[c])
                for a in labels_a for b in labels_a for c in labels_a) &&
                push!(out, copy(mapping))
            return
        end
        a = order[position]
        for b in candidates[a]
            b in used && continue
            (a == A.unit) == (b == B.unit) || continue
            mapping[a] = b
            push!(used, b)
            assigned = collect(keys(mapping))
            partial_ok = all(
                _nv(A.fusion, x, y, z) ==
                    _nv(B.fusion, mapping[x], mapping[y], mapping[z])
                for x in assigned for y in assigned for z in assigned)
            partial_ok && visit(position + 1)
            delete!(used, b)
            delete!(mapping, a)
        end
    end
    visit(1)
    out
end

function _profile_check(path, profile)
    result = profile == "fusion_category" ?
        Verify.verify_fusion_category(path) :
        Verify.verify_braided(path)
    (outcome = String(result[1]), detail = String(result[2]))
end

function _profile_failure(profile, candidate_check, reference_check)
    outcomes = Set([candidate_check.outcome, reference_check.outcome])
    outcome = "INPUT_INVALID" in outcomes ? "INPUT_INVALID" :
        "UNSUPPORTED" in outcomes ? "UNSUPPORTED" : "INDETERMINATE"
    _result(
        outcome,
        profile,
        "PROFILE_NOT_PROVED",
        "both exact presentations must be proved at the comparison profile";
        evidence = Dict{String,Any}(
            "candidate_profile_outcome" => candidate_check.outcome,
            "reference_profile_outcome" => reference_check.outcome))
end

function _same_class(classes)
    any(group -> 1 in group && 2 in group, classes)
end

function compare(candidate_path, reference_path, profile)
    profile in ("fusion_category", "braided_fusion_category") ||
        return _result(
            "INPUT_INVALID", profile, "UNSUPPORTED_PROFILE",
            "candidate equivalence v1 accepts fusion_category or braided_fusion_category")
    candidate = _common(candidate_path)
    reference = _common(reference_path)

    candidate_ring = Verify.verify_based_ring(
        candidate.labels, candidate.unit, candidate.fusion)
    reference_ring = Verify.verify_based_ring(
        reference.labels, reference.unit, reference.fusion)
    if candidate_ring[1] != :PROVED || reference_ring[1] != :PROVED
        return _result(
            "INPUT_INVALID", profile, "BASED_RING_INPUT_NOT_PROVED",
            "an input fusion tensor is not a proved based ring";
            evidence = Dict{String,Any}(
                "candidate_based_ring_outcome" => String(candidate_ring[1]),
                "reference_based_ring_outcome" => String(reference_ring[1])))
    end

    # The candidate is the claimed category and must be proved at the requested
    # profile.  The reference may be an authenticated external N-only record:
    # exact based-ring nonisomorphism is already a necessary-invariant
    # exclusion, while a possible same-ring match needs the stronger profile
    # data below.
    candidate_check = _profile_check(candidate_path, profile)
    candidate_check.outcome == "PROVED" ||
        return _result(
            candidate_check.outcome == "INPUT_INVALID" ?
                "INPUT_INVALID" :
            candidate_check.outcome == "UNSUPPORTED" ?
                "UNSUPPORTED" : "INDETERMINATE",
            profile,
            "CANDIDATE_PROFILE_NOT_PROVED",
            "the candidate must be proved at the requested category profile";
            evidence = Dict{String,Any}(
                "candidate_profile_outcome" => candidate_check.outcome))

    isomorphisms = _based_ring_isomorphisms(candidate, reference)
    if isempty(isomorphisms)
        return _result(
            "DISTINCT", profile,
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
            "the complete exact fusion tensors admit no unit-fixing based-ring isomorphism, excluding any category equivalence completion of the reference";
            evidence = Dict{String,Any}(
                "based_ring_isomorphism_search_exhausted" => true,
                "based_ring_isomorphism_count" => 0,
                "equivalence_ruleset" =>
                    profile == "fusion_category" ?
                        FUSION_RULESET : BRAIDED_RULESET))
    end

    if candidate.indexing != "scalar@v1" ||
       reference.indexing != "scalar@v1"
        return _result(
            "UNSUPPORTED", profile, "MATRIX_EQUIVALENCE_UNRELEASED",
            "isomorphic fusion tensors require a released matrix-valued equivalence decision; none is available in v1";
            evidence = Dict{String,Any}(
                "candidate_indexing" => candidate.indexing,
                "reference_indexing" => reference.indexing,
                "based_ring_isomorphism_count" => length(isomorphisms)))
    end

    reference_check = _profile_check(reference_path, profile)
    reference_check.outcome == "PROVED" ||
        return _profile_failure(
            profile, candidate_check, reference_check)

    labels = candidate.labels
    unit = candidate.unit
    Nd = candidate.fusion
    labels_c, unit_c, Nd_c, F_c, R_c = Verify.load_spec(candidate_path)
    labels_c == labels && unit_c == unit && Nd_c == Nd ||
        error("candidate scalar loader changed the exact based-ring data")
    _labels_r, _unit_r, _Nd_r, F_r, R_r = Verify.load_spec(reference_path)
    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    fkeys_reference, rkeys_reference =
        GaugeClasses._scalar_parent_key_universe(
            reference.labels, reference.unit, reference.fusion)
    Set(keys(F_c)) == Set(fkeys) ||
        return _result(
            "INDETERMINATE", profile,
            "INCOMPLETE_CANDIDATE_COORDINATE_UNIVERSE",
            "candidate F coordinates do not equal the complete scalar universe determined by N")
    Set(keys(F_r)) == Set(fkeys_reference) ||
        return _result(
            "INDETERMINATE", profile,
            "INCOMPLETE_REFERENCE_COORDINATE_UNIVERSE",
            "reference F coordinates do not equal the complete scalar universe determined by N")
    if profile == "braided_fusion_category"
        Set(keys(R_c)) == Set(rkeys) ||
            return _result(
                "INDETERMINATE", profile,
                "INCOMPLETE_CANDIDATE_COORDINATE_UNIVERSE",
                "candidate R coordinates do not equal the complete scalar universe determined by N")
        Set(keys(R_r)) == Set(rkeys_reference) ||
            return _result(
                "INDETERMINATE", profile,
                "INCOMPLETE_REFERENCE_COORDINATE_UNIVERSE",
                "reference R coordinates do not equal the complete scalar universe determined by N")
    end

    examined = 0
    for sigma in isomorphisms
        examined += 1
        pulled_f = Dict(
            key => F_r[NTuple{6,String}(sigma[x] for x in key)]
            for key in fkeys)
        equivalent = if profile == "fusion_category"
            Nc(a, b, c) = _nv(Nd, a, b, c) > 0
            _same_class(
                GaugeClasses.classify_tables(
                    [F_c, pulled_f], fkeys, labels, unit, Nc))
        else
            pulled_r = Dict(
                key => R_r[NTuple{3,String}(sigma[x] for x in key)]
                for key in rkeys)
            classes, _, _, _, _ = GaugeClasses._classify_braided(
                [(F_c, R_c), (pulled_f, pulled_r)],
                fkeys, rkeys, labels, unit, Nd)
            _same_class(classes)
        end
        if equivalent
            return _result(
                "EQUIVALENT", profile,
                "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_MATCH",
                "one exhaustive based-ring relabeling has the same complete exact gauge-orbit signature";
                evidence = Dict{String,Any}(
                    "equivalence_ruleset" =>
                        profile == "fusion_category" ?
                            FUSION_RULESET : BRAIDED_RULESET,
                    "based_ring_isomorphism_count" => length(isomorphisms),
                    "isomorphisms_examined_before_witness" => examined,
                    "relabeling" => Dict(
                        label => sigma[label] for label in labels),
                    "complete_coordinate_universe" => true,
                    "arithmetic" => "EXACT_QQBAR_AND_INTEGER_LATTICE"))
        end
    end
    _result(
        "DISTINCT", profile,
        "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_SEPARATION",
        "every exhaustive based-ring relabeling has a distinct complete exact gauge-orbit signature";
        evidence = Dict{String,Any}(
            "equivalence_ruleset" =>
                profile == "fusion_category" ?
                    FUSION_RULESET : BRAIDED_RULESET,
            "based_ring_isomorphism_count" => length(isomorphisms),
            "based_ring_isomorphisms_examined" => examined,
            "based_ring_isomorphism_search_exhausted" => true,
            "complete_coordinate_universe" => true,
            "arithmetic" => "EXACT_QQBAR_AND_INTEGER_LATTICE"))
end

function main()
    length(ARGS) == 5 || error(
        "usage: candidate_equivalence_driver.jl " *
        "CANDIDATE REFERENCE PROFILE RUNTIME_ATTESTATION OUTPUT")
    candidate_path, reference_path, profile, runtime_path, output_path = ARGS
    result = try
        # This observation is made inside the process that executes the exact
        # comparison.  A sibling probe cannot attest this scientific process.
        _validate_runtime_request(runtime_path)
        compare(candidate_path, reference_path, profile)
    catch error
        if error isa Verify.SpecificationInputError ||
           error isa Verify.Exact.ExactInputError
            _result(
                "INPUT_INVALID", profile, "EXACT_INPUT_CONTRACT_FAILURE",
                "an input failed the exact specification contract")
        elseif error isa Verify.VerifierCapabilityError
            _result(
                "UNSUPPORTED", profile, "EXACT_VERIFIER_CAPABILITY_BOUNDARY",
                "the exact verifier cannot address this input")
        elseif error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        else
            _result(
                "INDETERMINATE", profile,
                "IMPLEMENTATION_FAILURE",
                "the candidate-centered exact decision did not close")
        end
    end
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

main()
