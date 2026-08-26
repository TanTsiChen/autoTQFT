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
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify, .GaugeClasses
using .ExactRuntimeProbe
using .ScientificExactVerifierProgress
import JSON
using SHA

const SCHEMA = "candidate-equivalence-kernel@v1"
const FUSION_RULESET = "equivalence@v1"
const BRAIDED_RULESET = "equivalence@v1-joint-fr-gauge@2"

function _progress_callback(unit_id; unit_kind="EQUATION_PREDICATE")
    common = ScientificExactVerifierProgress.verifier_progress_callback(
        "candidate_equivalence", "PAIR_DECISION", unit_id;
        unit_kind=unit_kind)
    started_ns = time_ns()
    event -> common((
        phase=event.phase,
        state=event.state,
        completed=event.completed,
        total=event.total,
        coordinate=event.coordinate,
        orientation=nothing,
        elapsed_nanoseconds=Int(time_ns() - started_ns),
    ))
end

function _notify_progress(
        progress, phase, state, completed, total, coordinate=nothing)
    progress === nothing && return nothing
    try
        progress((
            phase=String(phase),
            state=String(state),
            completed=Int(completed),
            total=total === nothing ? nothing : Int(total),
            coordinate=coordinate,
        ))
    catch
        nothing
    end
    nothing
end

function _validate_runtime_request(path; parent_receipt_mode = false)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("candidate-equivalence runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported candidate-equivalence runtime request")
    allowed_contexts = parent_receipt_mode ?
        ("candidate_equivalence_parent_receipt_process",) :
        (
            "candidate_equivalence_solver_process",
            "candidate_equivalence_fresh_replay_process")
    runtime["observation_context"] in allowed_contexts ||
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

function _artifact_reference_fields(reference)
    reference isa AbstractDict ||
        error("proved-parent pair artifact reference is absent")
    Set(keys(reference)) == Set([
        "schema", "artifact_id", "artifact_schema", "media_type",
        "byte_count", "sha256"]) ||
        error("proved-parent pair artifact-reference fields changed")
    reference["schema"] == "scientific-artifact-reference@v1" ||
        error("proved-parent pair artifact-reference schema changed")
    reference["media_type"] == "application/json" ||
        error("proved-parent pair requires exact JSON artifacts")
    reference["byte_count"] isa Integer ||
        error("proved-parent pair byte count is not integral")
    reference["byte_count"] >= 0 ||
        error("proved-parent pair byte count is negative")
    digest = reference["sha256"]
    digest isa AbstractString &&
        occursin(r"^[0-9a-f]{64}$", digest) ||
        error("proved-parent pair digest is invalid")
    nothing
end

function _validate_parent_pair(path, candidate_path, reference_path, profile)
    pair = JSON.parsefile(path)
    Set(keys(pair)) == Set([
        "schema", "canonicalizer", "digest_algorithm", "pair_id", "body"]) ||
        error("proved-parent pair fields changed")
    pair["schema"] == "scientific-exact-presentation-pair@v1-candidate" ||
        error("unsupported proved-parent pair schema")
    pair["canonicalizer"] == "autotqft-exact-json@v1" ||
        error("proved-parent pair canonicalizer changed")
    pair["digest_algorithm"] == "sha256" ||
        error("proved-parent pair digest algorithm changed")
    body = pair["body"]
    body isa AbstractDict || error("proved-parent pair body is absent")
    Set(keys(body)) == Set([
        "authority", "frozen_parent_family", "categorical_profile",
        "member_proposition_profile", "members", "pair_semantics",
        "scientific_verdict", "solution_family_exhaustion_authority",
        "exact_equivalence_authority", "global_quotient_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority"]) ||
        error("proved-parent pair body fields changed")
    body["authority"] ==
        "frozen_proved_parent_pair_no_equivalence_verdict_no_quotient_no_writer" ||
        error("proved-parent pair authority changed")
    body["categorical_profile"] == profile ||
        error("proved-parent pair profile changed")
    accepted_parent_profiles = profile == "fusion_category" ?
        Set([
            "fusion-category-validity@v1",
            "braided-fusion-category-validity@v1"]) :
        Set(["braided-fusion-category-validity@v1"])
    body["member_proposition_profile"] in accepted_parent_profiles ||
        error("proved-parent proposition is too weak for this pair")
    body["pair_semantics"] ==
        "one_unordered_pair_from_one_supplied_frozen_parent_family" ||
        error("proved-parent pair semantics changed")
    body["scientific_verdict"] == "NONE" ||
        error("proved-parent input acquired a scientific verdict")
    for key in (
            "solution_family_exhaustion_authority",
            "exact_equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority")
        body[key] === false ||
            error("proved-parent input acquired forbidden authority at $key")
    end
    family = body["frozen_parent_family"]
    _artifact_reference_fields(family)
    family["artifact_schema"] ==
        "scientific-frozen-parent-family@v1-candidate" ||
        error("proved-parent pair family schema changed")

    members = body["members"]
    members isa AbstractVector && length(members) == 2 ||
        error("proved-parent pair requires exactly two members")
    ordering = [
        (String(row["subject"]["artifact_id"]),
         String(row["parent_receipt_id"]))
        for row in members]
    ordering == sort(ordering) ||
        error("proved-parent pair members are not canonical")
    length(unique(first.(ordering))) == 2 ||
        error("proved-parent pair repeats a subject")
    length(unique(last.(ordering))) == 2 ||
        error("proved-parent pair repeats a parent receipt")
    for (row, presentation_path) in zip(
            members, (candidate_path, reference_path))
        Set(keys(row)) == Set([
            "subject", "parent_receipt", "parent_receipt_id"]) ||
            error("proved-parent pair member fields changed")
        subject = row["subject"]
        receipt = row["parent_receipt"]
        _artifact_reference_fields(subject)
        _artifact_reference_fields(receipt)
        receipt["artifact_schema"] ==
            "scientific-verification-receipt@v1-candidate" ||
            error("proved-parent receipt schema changed")
        receipt["artifact_id"] == row["parent_receipt_id"] ||
            error("proved-parent receipt identity changed")
        raw = read(presentation_path)
        subject["byte_count"] == length(raw) ||
            error("proved-parent subject byte count changed")
        subject["sha256"] == bytes2hex(sha256(raw)) ||
            error("proved-parent subject bytes changed")
    end
    pair
end

function _attach_parent_pair_evidence!(result, pair, pair_raw)
    body = pair["body"]
    evidence = result["evidence"]
    evidence["proved_parent_receipt_mode"] = true
    evidence["frozen_pair_id"] = pair["pair_id"]
    evidence["frozen_pair_sha256"] = bytes2hex(sha256(pair_raw))
    evidence["frozen_parent_family_id"] =
        body["frozen_parent_family"]["artifact_id"]
    evidence["parent_receipt_ids"] = sort([
        row["parent_receipt_id"] for row in body["members"]])
    evidence["closed_object_proposition_consumed_from_parent_receipts"] =
        body["member_proposition_profile"]
    evidence["repeated_object_verification_skipped"] = true
    evidence["global_quotient_claimed"] = false
    result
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
    indexing = get(document, "indexing", nothing)
    loaded = indexing == "scalar@v1" ?
        Verify._load_spec_v3_scalar_envelope(
            path; document = document) : nothing
    j, labels, unit, Nd, unrecognised, multiplicity_free = if loaded === nothing
        Verify._load_common(
            path, "spec@v3";
            expected_fields = Verify.SPEC_V3_FIELDS,
            document = document)
    else
        scalar_labels, scalar_unit, scalar_Nd, _F, _R = loaded.data
        (
            document,
            scalar_labels,
            scalar_unit,
            scalar_Nd,
            loaded.unrecognised,
            loaded.multiplicity_free)
    end
    (
        path = path,
        document = j,
        labels = labels,
        unit = unit,
        fusion = Nd,
        unrecognised = unrecognised,
        multiplicity_free = multiplicity_free,
        indexing = indexing,
        loaded = loaded)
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
function _based_ring_isomorphisms(A, B; progress=nothing)
    labels_a, labels_b = A.labels, B.labels
    nodes = Ref(0)
    _notify_progress(
        progress, "BASED_RING_ISOMORPHISM_SEARCH", "STARTED",
        0, nothing, (length(labels_a), length(labels_b)))
    if length(labels_a) != length(labels_b)
        _notify_progress(
            progress, "BASED_RING_ISOMORPHISM_SEARCH", "RETURNED",
            0, nothing, (0, 0))
        return Vector{Dict{String,String}}()
    end
    colours_a = Dict(
        a => _object_colour(labels_a, A.unit, A.fusion, a)
        for a in labels_a)
    colours_b = Dict(
        b => _object_colour(labels_b, B.unit, B.fusion, b)
        for b in labels_b)
    candidates = Dict(
        a => [b for b in labels_b if colours_a[a] == colours_b[b]]
        for a in labels_a)
    if any(isempty, values(candidates))
        _notify_progress(
            progress, "BASED_RING_ISOMORPHISM_SEARCH", "RETURNED",
            0, nothing, (0, 0))
        return Vector{Dict{String,String}}()
    end
    order = sort!(collect(labels_a); by = a -> (length(candidates[a]), a))
    out = Vector{Dict{String,String}}()
    mapping = Dict{String,String}()
    used = Set{String}()
    function visit(position)
        nodes[] += 1
        if nodes[] == 1 || ispow2(nodes[])
            _notify_progress(
                progress, "BASED_RING_ISOMORPHISM_SEARCH", "PROGRESS",
                nodes[], nothing, (position, length(out)))
        end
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
    _notify_progress(
        progress, "BASED_RING_ISOMORPHISM_SEARCH", "RETURNED",
        nodes[], nothing, (length(order) + 1, length(out)))
    out
end

function _profile_check(
        presentation, profile, based_ring = nothing; progress=nothing)
    # Scalar inputs are parsed and their exact algebraic values rebuilt once.
    # The braided route consumes the already-proved fusion rung instead of
    # invoking another fusion-plus-braiding wrapper on the same artifact.
    result = if presentation.loaded === nothing
        profile == "fusion_category" ?
            Verify.verify_fusion_category(
                presentation.path; progress=progress) :
            Verify.verify_braided(
                presentation.path; progress=progress)
    else
        fusion = Verify._verify_fusion_category_loaded(
            presentation.loaded, based_ring; progress=progress)
        if profile == "fusion_category" || fusion[1] != :PROVED
            fusion
        else
            Verify._verify_braided_after_fusion_loaded(
                presentation.loaded; progress=progress)
        end
    end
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

function compare(
        candidate_path, reference_path, profile;
        proved_parent_pair = nothing)
    profile in ("fusion_category", "braided_fusion_category") ||
        return _result(
            "INPUT_INVALID", profile, "UNSUPPORTED_PROFILE",
            "candidate equivalence v1 accepts fusion_category or braided_fusion_category")
    candidate = _common(candidate_path)
    reference = _common(reference_path)

    candidate_ring_execution = nothing
    reference_ring_execution = nothing
    candidate_check = nothing
    if proved_parent_pair === nothing
        candidate_ring_execution = candidate.loaded === nothing ?
            (
                verdict = Verify.verify_based_ring(
                    candidate.labels, candidate.unit, candidate.fusion),
                object = nothing) :
            Verify._certify_scalar_based_ring_loaded(candidate.loaded)
        reference_ring_execution = reference.loaded === nothing ?
            (
                verdict = Verify.verify_based_ring(
                    reference.labels, reference.unit, reference.fusion),
                object = nothing) :
            Verify._certify_scalar_based_ring_loaded(reference.loaded)
        candidate_ring = candidate_ring_execution.verdict
        reference_ring = reference_ring_execution.verdict
        if candidate_ring[1] != :PROVED || reference_ring[1] != :PROVED
            return _result(
                "INPUT_INVALID", profile, "BASED_RING_INPUT_NOT_PROVED",
                "an input fusion tensor is not a proved based ring";
                evidence = Dict{String,Any}(
                    "candidate_based_ring_outcome" => String(candidate_ring[1]),
                    "reference_based_ring_outcome" => String(reference_ring[1])))
        end

        # The legacy candidate/reference route retains its standalone C1--C5
        # proof.  The parent-receipt route below consumes those already-issued
        # object propositions and runs only exact pair predicates.
        candidate_check = _profile_check(
            candidate, profile, candidate_ring_execution.object;
            progress=_progress_callback("candidate-profile"))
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
    end

    isomorphisms = _based_ring_isomorphisms(
        candidate, reference;
        progress=_progress_callback(
            "based-ring-isomorphism-search"; unit_kind="SEARCH_NODE"))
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

    if proved_parent_pair === nothing
        reference_check = _profile_check(
            reference, profile, reference_ring_execution.object;
            progress=_progress_callback("reference-profile"))
        reference_check.outcome == "PROVED" ||
            return _profile_failure(
                profile, candidate_check, reference_check)
    end

    labels = candidate.labels
    unit = candidate.unit
    Nd = candidate.fusion
    candidate.loaded === nothing &&
        error("proved scalar candidate has no loaded exact presentation")
    reference.loaded === nothing &&
        error("proved scalar reference has no loaded exact presentation")
    labels_c, unit_c, Nd_c, F_c, R_c = candidate.loaded.data
    labels_c == labels && unit_c == unit && Nd_c == Nd ||
        error("candidate scalar loader changed the exact based-ring data")
    _labels_r, _unit_r, _Nd_r, F_r, R_r = reference.loaded.data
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
    gauge_total = length(isomorphisms)
    gauge_cadence = max(1, cld(gauge_total, 100))
    gauge_progress = _progress_callback(
        "gauge-orbit-relabelings"; unit_kind="GAUGE_RELABELING")
    _notify_progress(
        gauge_progress, "GAUGE_ORBIT_RELABELING", "STARTED",
        0, gauge_total, nothing)
    for sigma in isomorphisms
        examined += 1
        if examined == 1 || examined == gauge_total ||
           (examined - 1) % gauge_cadence == 0
            _notify_progress(
                gauge_progress, "GAUGE_ORBIT_RELABELING", "PROGRESS",
                examined - 1, gauge_total,
                Tuple(sigma[label] for label in labels))
        end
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
        if (examined < gauge_total && examined % gauge_cadence == 0)
            _notify_progress(
                gauge_progress, "GAUGE_ORBIT_RELABELING", "OBSERVED",
                examined, gauge_total,
                Tuple(sigma[label] for label in labels))
        end
        if equivalent
            _notify_progress(
                gauge_progress, "GAUGE_ORBIT_RELABELING", "RETURNED",
                examined, gauge_total,
                Tuple(sigma[label] for label in labels))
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
    _notify_progress(
        gauge_progress, "GAUGE_ORBIT_RELABELING", "RETURNED",
        examined, gauge_total, nothing)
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
    length(ARGS) in (5, 6) || error(
        "usage: candidate_equivalence_driver.jl " *
        "CANDIDATE REFERENCE PROFILE RUNTIME_ATTESTATION OUTPUT " *
        "[PROVED_PARENT_PAIR]")
    candidate_path, reference_path, profile, runtime_path, output_path =
        ARGS[1:5]
    parent_pair_path = length(ARGS) == 6 ? ARGS[6] : nothing
    result = try
        # This observation is made inside the process that executes the exact
        # comparison.  A sibling probe cannot attest this scientific process.
        _validate_runtime_request(
            runtime_path;
            parent_receipt_mode = parent_pair_path !== nothing)
        parent_pair = parent_pair_path === nothing ? nothing :
            _validate_parent_pair(
                parent_pair_path, candidate_path, reference_path, profile)
        compared = compare(
            candidate_path, reference_path, profile;
            proved_parent_pair = parent_pair)
        parent_pair === nothing ? compared :
            _attach_parent_pair_evidence!(
                compared, parent_pair, read(parent_pair_path))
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
