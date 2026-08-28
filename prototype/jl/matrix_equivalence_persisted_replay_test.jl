#!/usr/bin/env julia

"""Fresh-process controls for persisted matrix candidate-pair replay.

The fixtures are generated in a temporary directory and never enter canonical
scientific state.  Every CLI invocation starts a new Julia process, so no
loaded parent, gauge, certificate, or decision-module state can be reused from
the producer process.
"""

include(joinpath(
    @__DIR__, "src", "MatrixEquivalencePersistedReplay.jl"))
using .MatrixEquivalencePersistedReplay
using Test
import JSON, SHA

const ME = MatrixEquivalencePersistedReplay.MatrixEquivalence
const DRIVER = joinpath(
    @__DIR__, "matrix_equivalence_replay_driver.jl")
const PROJECT = dirname(Base.active_project())
const MATRIX_FIXTURE = joinpath(
    @__DIR__, "..", "fixtures", "mult_control_a4.spec.json")
const A4_CERTIFICATE = joinpath(
    @__DIR__, "..", "fixtures",
    "a4_neargroup_classification_certificate.json")
const NemoLib = ME.Nemo
const Q = ME.QQBAR
const QQBarElement = typeof(Q(0))

struct OperationalFailurePairSide
    error::Exception
end
function Base.getproperty(
        side::OperationalFailurePairSide, name::Symbol)
    name == :labels && throw(getfield(side, :error))
    getfield(side, name)
end

function operational_failure_evidence()
    Dict{String,Any}(
        "equivalence_ruleset" => ME.PAIR_RULESET,
        "based_ring_isomorphism_count" => 0,
        "mapping_direction" => ME.MAPPING_DIRECTION,
        "target_to_source_labels" => Dict("x" => "x"),
        "gauge_coordinate_basis" => ME.GAUGE_COORDINATE_BASIS,
        "target_basis_gauge" => Dict{String,Any}(),
        "witness_replay" => "PROVED",
        "witness_checker_ruleset" =>
            MatrixEquivalencePersistedReplay.DualBasis.DUAL_BASIS_WITNESS_RULESET,
        "witness_search_route" => "UNREACHED_OPERATIONAL_CONTROL",
        "arithmetic" => "UNREACHED_OPERATIONAL_CONTROL")
end

function write_json(path, document)
    open(path, "w") do handle
        JSON.print(handle, document)
    end
    path
end

function json_text(value)
    sprint(handle -> JSON.print(handle, value))
end

"""Serialize one document with a deliberate duplicate at an object path.

The shadow member is emitted before the original member.  A conventional
last-wins parser would therefore retain the original valid value and could
continue into semantic replay; the persisted-replay parser must reject while
materializing the JSON tree instead.
"""
function duplicate_member_json(document, object_path, key, shadow_value)
    function emit(value, remaining_path)
        value isa AbstractDict ||
            error("duplicate-member path does not name a JSON object")
        parts = String[]
        if isempty(remaining_path)
            haskey(value, key) ||
                error("duplicate-member target key is absent")
            push!(parts, json_text(key) * ":" * json_text(shadow_value))
        end
        for (member, item) in value
            encoded = if !isempty(remaining_path) &&
                         String(member) == first(remaining_path)
                emit(item, remaining_path[2:end])
            else
                json_text(item)
            end
            push!(parts, json_text(String(member)) * ":" * encoded)
        end
        "{" * join(parts, ",") * "}"
    end
    emit(document, String.(object_path))
end

function write_raw_json(path, bytes)
    open(path, "w") do handle
        write(handle, bytes)
    end
    path
end

function rational(value)
    Dict{String,Any}("rat" => Any[value, 1])
end

function exact_fourth_root(root_index)
    Dict{String,Any}(
        "coeffs" => Any[1, 0, 1],
        "root_order" => "real_imag_lex_exact@v1",
        "root_index" => root_index)
end

function pointed_document(name, labels, unit, product; cocycle_sign = 1)
    nonunit = [label for label in labels if label != unit]
    F = Dict{String,Any}()
    for a in nonunit, b in nonunit, c in nonunit
        d = product(product(a, b), c)
        e = product(a, b)
        f = product(b, c)
        sign = length(labels) == 2 ? cocycle_sign : 1
        F[join(
            [a, b, c, d, e, f, "1", "1", "1", "1"],
            "|")] = rational(sign)
    end
    Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "ring" => name,
        "cat" => "persisted-replay-control",
        "labels" => labels,
        "unit" => unit,
        "N" => Any[
            Any[a, b, product(a, b), 1]
            for a in labels for b in labels],
        "F" => F,
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => true)
end

function exact_pointed_document(
        name, labels, unit, product, cocycle)
    nonunit = [label for label in labels if label != unit]
    F = Dict{String,Any}()
    for a in nonunit, b in nonunit, c in nonunit
        d = product(product(a, b), c)
        e = product(a, b)
        f = product(b, c)
        F[join(
            [a, b, c, d, e, f, "1", "1", "1", "1"],
            "|")] = ME.Verify.Exact.serialize_qqbar(cocycle(a, b, c))
    end
    Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "ring" => name,
        "cat" => "persisted-replay-control",
        "labels" => labels,
        "unit" => unit,
        "N" => Any[
            Any[a, b, product(a, b), 1]
            for a in labels for b in labels],
        "F" => F,
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => true)
end

function relabel_document(document, target_to_source)
    source = deepcopy(document)
    source["labels"] = [
        target_to_source[String(label)]
        for label in source["labels"]]
    source["unit"] = target_to_source[String(source["unit"])]
    source["N"] = Any[
        Any[
            target_to_source[String(row[1])],
            target_to_source[String(row[2])],
            target_to_source[String(row[3])], row[4]]
        for row in source["N"]]
    function relabel_key(key, object_arity)
        parts = split(String(key), "|")
        join(vcat(
            [target_to_source[parts[index]]
             for index in 1:object_arity],
            parts[(object_arity + 1):end]), "|")
    end
    source["F"] = Dict(
        relabel_key(key, 6) => value
        for (key, value) in source["F"])
    source["R"] = Dict(
        relabel_key(key, 3) => value
        for (key, value) in source["R"])
    source
end

function exact_matrix_document(template, FM, RM)
    document = deepcopy(template)
    document["schema"] = "spec@v3"
    document["indexing"] = "multiplicity@v2"
    document["F"] = Dict(
        join(vcat(collect(base), string.(collect(indices))), "|") =>
            ME.Verify.Exact.serialize_qqbar(value)
        for (base, block) in FM
        for (indices, value) in block)
    document["R"] = Dict(
        join(vcat(collect(base), string.(collect(indices))), "|") =>
            ME.Verify.Exact.serialize_qqbar(value)
        for (base, block) in RM
        for (indices, value) in block)
    document
end


"Apply one exact target-basis matrix gauge to a relabelled source parent."
function gauge_parent_tables(
        labels, unit, fusion, source_F, source_R, gauge, sigma)
    multiplicity(a, b, c) = get(fusion, (a, b, c), 0)
    nonunit = [label for label in labels if label != unit]
    target_F = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarElement}}()
    for a in nonunit, b in nonunit, c in nonunit, d in labels
        left = [
            (e, alpha, beta)
            for e in labels
            for alpha in 1:multiplicity(a, b, e)
            for beta in 1:multiplicity(e, c, d)]
        right = [
            (f, gamma, delta)
            for f in labels
            for gamma in 1:multiplicity(b, c, f)
            for delta in 1:multiplicity(a, f, d)]
        isempty(left) && continue
        source_block = NemoLib.matrix(
            Q,
            [source_F[(
                 sigma[a], sigma[b], sigma[c], sigma[d],
                 sigma[row[1]], sigma[col[1]])][
                 (row[2], row[3], col[2], col[3])]
             for row in left, col in right])
        gauge_left = NemoLib.zero_matrix(
            Q, length(left), length(left))
        for row in eachindex(left), col in eachindex(left)
            e_row, alpha_row, beta_row = left[row]
            e_col, alpha_col, beta_col = left[col]
            e_row == e_col || continue
            gauge_left[row, col] =
                gauge[(a, b, e_row)][alpha_row, alpha_col] *
                gauge[(e_row, c, d)][beta_row, beta_col]
        end
        gauge_right = NemoLib.zero_matrix(
            Q, length(right), length(right))
        for row in eachindex(right), col in eachindex(right)
            f_row, gamma_row, delta_row = right[row]
            f_col, gamma_col, delta_col = right[col]
            f_row == f_col || continue
            gauge_right[row, col] =
                gauge[(b, c, f_row)][gamma_row, gamma_col] *
                gauge[(a, f_row, d)][delta_row, delta_col]
        end
        transformed = gauge_left * source_block * inv(gauge_right)
        for (row, (e, alpha, beta)) in enumerate(left),
            (col, (f, gamma, delta)) in enumerate(right)
            block = get!(
                target_F, (a, b, c, d, e, f),
                Dict{NTuple{4,Int},QQBarElement}())
            block[(alpha, beta, gamma, delta)] = transformed[row, col]
        end
    end

    target_R = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},QQBarElement}}()
    for a in nonunit, b in nonunit, c in labels
        n = multiplicity(a, b, c)
        n == 0 && continue
        raw = source_R[(sigma[a], sigma[b], sigma[c])]
        source_block = NemoLib.matrix(
            Q, [raw[(row, col)] for row in 1:n, col in 1:n])
        transformed =
            gauge[(a, b, c)] * source_block *
            inv(gauge[(b, a, c)])
        target_R[(a, b, c)] = Dict(
            (row, col) => transformed[row, col]
            for row in 1:n for col in 1:n)
    end
    target_F, target_R
end

function replay_cli(candidate, reference, profile, result, receipt)
    command = `$(Base.julia_cmd()) --startup-file=no --history-file=no --project=$PROJECT $DRIVER $candidate $reference $profile $result $receipt`
    run(pipeline(command; stdout = devnull, stderr = stderr))
    ME.Verify.load_spec_document(receipt)
end

function assert_no_authority(receipt)
    @test receipt["claim_scope"] ==
          MatrixEquivalencePersistedReplay.REPLAY_CLAIM_SCOPE
    @test all(value === false
              for value in values(receipt["authority"]))
end

function file_sha256(path)
    open(path, "r") do handle
        SHA.bytes2hex(SHA.sha256(handle))
    end
end

function replay_document(work, name, document,
                         candidate, reference, profile)
    path = write_json(joinpath(work, name * ".json"), document)
    replay_persisted_pair_result(
        candidate, reference, profile, path)
end

@testset "persisted replay does not relabel operational failures" begin
    @test_throws OutOfMemoryError begin
        MatrixEquivalencePersistedReplay._replay_equivalent(
            OperationalFailurePairSide(OutOfMemoryError()), nothing,
            operational_failure_evidence(),
            "fusion_category", Any[])
    end
    @test_throws InterruptException begin
        MatrixEquivalencePersistedReplay._replay_equivalent(
            OperationalFailurePairSide(InterruptException()), nothing,
            operational_failure_evidence(),
            "fusion_category", Any[])
    end
end

@testset "persisted matrix-pair replay is fresh, exact, and proposal-only" begin
    work = mktempdir()
    z2_labels = ["1", "s"]
    z2_product(a, b) =
        a == "1" ? b : (b == "1" ? a : "1")
    trivial = pointed_document(
        "z2-persisted-replay", z2_labels, "1", z2_product)
    twisted = pointed_document(
        "z2-persisted-replay", z2_labels, "1", z2_product;
        cocycle_sign = -1)
    rename = Dict("1" => "u", "s" => "x")
    renamed = relabel_document(trivial, rename)

    candidate_path = write_json(
        joinpath(work, "z2-trivial.json"), trivial)
    renamed_path = write_json(
        joinpath(work, "z2-trivial-renamed.json"), renamed)
    twisted_path = write_json(
        joinpath(work, "z2-twisted.json"), twisted)

    positive = ME.decide_pair(
        candidate_path, renamed_path, "fusion_category")

    # Duplicate members are rejected by the byte parser before envelope,
    # subject-binding, witness, or certificate semantics.  Each shadow appears
    # before the valid original, so JSON.jl's ordinary last-wins materializer
    # would erase the adversarial value and allow semantic processing.
    duplicate_controls = [
        (
            "duplicate-top-level-outcome",
            String[], "outcome", "MUST_NOT_REACH_SEMANTICS"),
        (
            "duplicate-nested-subject-sha256",
            ["subjects", "candidate"], "sha256", repeat("0", 64)),
        (
            "duplicate-nested-label-map",
            ["evidence", "target_to_source_labels"],
            first(sort!(collect(keys(
                positive["evidence"]["target_to_source_labels"])))),
            "MUST_NOT_REACH_SEMANTICS")]
    for (name, object_path, key, shadow_value) in duplicate_controls
        duplicate_path = write_raw_json(
            joinpath(work, name * ".json"),
            duplicate_member_json(
                positive, object_path, key, shadow_value))
        receipt = replay_persisted_pair_result(
            candidate_path, renamed_path, "fusion_category",
            duplicate_path)
        @test receipt["replay_state"] == "REPLAY_REJECTED"
        @test receipt["detail"] ==
              "serialized pair result failed the duplicate-key-rejecting exact JSON input contract"
        @test receipt["proposal_terminal_replay_valid"] === false
        @test receipt["replayed_pair_outcome"] === nothing
        @test isempty(receipt["proof_replay"])
        assert_no_authority(receipt)
    end
    @test positive["outcome"] == "EQUIVALENT"
    @test positive["proof_kind"] ==
          "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
    @test positive["evidence"]["target_to_source_labels"] == rename
    positive_path = write_json(
        joinpath(work, "positive-result.json"), positive)
    positive_receipt_path = joinpath(work, "positive-receipt.json")
    positive_receipt = replay_cli(
        candidate_path, renamed_path, "fusion_category",
        positive_path, positive_receipt_path)
    @test positive_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test positive_receipt["replayed_pair_outcome"] == "EQUIVALENT"
    @test positive_receipt["proof_replay"]["proof_replay_kind"] ==
          "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS"
    @test positive_receipt["bindings"]["candidate"]["sha256"] ==
          file_sha256(candidate_path)
    @test positive_receipt["bindings"]["reference"]["sha256"] ==
          file_sha256(renamed_path)
    @test positive_receipt["bindings"]["serialized_result"]["sha256"] ==
          file_sha256(positive_path)
    assert_no_authority(positive_receipt)

    positive_progress = Any[]
    positive_callback = (
            phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> push!(positive_progress, (
                phase = String(phase), unit_kind = String(unit_kind),
                unit_id = String(unit_id), ordinal = ordinal,
                count = count, state = String(state), message = message))
    positive_observed = replay_persisted_pair_result(
        candidate_path, renamed_path, "fusion_category", positive_path;
        progress = positive_callback)
    @test positive_observed == positive_receipt
    @test count(
        event -> event.phase == "MATRIX_PENTAGON" &&
            event.state == "STARTED",
        positive_progress) == 2
    @test any(
        event ->
            event.phase == "PERSISTED_BASED_RING_ISOMORPHISM_SEARCH" &&
            event.state == "RETURNED",
        positive_progress)
    @test [event.state for event in positive_progress
           if event.phase == "PERSISTED_GAUGE_WITNESS_REPLAY"] ==
          ["STARTED", "RETURNED"]

    extra_positive = deepcopy(positive)
    extra_positive["evidence"]["unreplayed_provenance"] = "forbidden"
    extra_positive_receipt = replay_document(
        work, "extra-positive-evidence", extra_positive,
        candidate_path, renamed_path, "fusion_category")
    @test extra_positive_receipt["replay_state"] == "REPLAY_REJECTED"
    assert_no_authority(extra_positive_receipt)

    # Changing both fields to another superficially valid pair is still
    # rejected: the replayer recomputes whether this exact map is a direct
    # table match instead of trusting serialized route provenance.
    route_tampered = deepcopy(positive)
    route_tampered["evidence"]["witness_search_route"] =
        "QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY"
    route_tampered["evidence"]["arithmetic"] =
        "EXACT_QQBAR_AND_QQ_GROEBNER"
    route_tampered_path = write_json(
        joinpath(work, "route-tampered-positive.json"), route_tampered)
    route_tampered_receipt = replay_cli(
        candidate_path, renamed_path, "fusion_category",
        route_tampered_path,
        joinpath(work, "route-tampered-receipt.json"))
    @test route_tampered_receipt["replay_state"] == "REPLAY_REJECTED"
    assert_no_authority(route_tampered_receipt)

    # Exercise the same persisted path with a genuine multiplicity-two block,
    # complete braided data, and independently renamed source labels.
    matrix_document = JSON.parsefile(MATRIX_FIXTURE)
    matrix_rename = Dict(
        "1" => "u", "1p" => "p", "1pp" => "q", "3" => "x")
    matrix_reference_path = write_json(
        joinpath(work, "a4-reference-renamed.json"),
        relabel_document(matrix_document, matrix_rename))
    matrix_positive = ME.decide_pair(
        MATRIX_FIXTURE, matrix_reference_path,
        "braided_fusion_category")
    @test matrix_positive["outcome"] == "EQUIVALENT"
    @test matrix_positive["evidence"]["target_to_source_labels"] ==
          matrix_rename
    matrix_positive_path = write_json(
        joinpath(work, "matrix-positive-result.json"),
        matrix_positive)
    matrix_receipt = replay_cli(
        MATRIX_FIXTURE, matrix_reference_path,
        "braided_fusion_category", matrix_positive_path,
        joinpath(work, "matrix-positive-receipt.json"))
    @test matrix_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test matrix_receipt["proof_replay"]["proof_replay_kind"] ==
          "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS"
    assert_no_authority(matrix_receipt)

    labels_a4, unit_a4, fusion_a4, source_F_a4, source_R_a4 =
        ME.Verify.load_spec_v2(MATRIX_FIXTURE)
    a4_certificate = JSON.parsefile(A4_CERTIFICATE)
    twisted_class_index = findfirst(
        row -> occursin("nontrivial", row["class_id"]),
        a4_certificate["classes"])
    @test twisted_class_index !== nothing
    twisted_a4_document = a4_certificate["classes"][
        twisted_class_index]["representative_spec"]
    twisted_a4_reference_path = write_json(
        joinpath(work, "a4-twisted-reference.json"),
        twisted_a4_document)
    twisted_labels_a4, twisted_unit_a4, twisted_fusion_a4,
        twisted_source_F_a4, _twisted_source_R_a4 =
        ME.Verify.load_spec_v2(twisted_a4_reference_path)
    identity_map = Dict(label => label for label in twisted_labels_a4)
    permutation_gauge = Dict(
        key => NemoLib.identity_matrix(Q, multiplicity)
        for (key, multiplicity) in twisted_fusion_a4 if multiplicity > 0)
    permutation_gauge[("3", "3", "3")] =
        NemoLib.matrix(Q, [Q(0) Q(1); Q(1) Q(0)])
    dummy_R_a4 = Dict(
        (a, b, c) => Dict(
            (row, col) => Q(row == col ? 1 : 0)
            for row in 1:multiplicity for col in 1:multiplicity)
        for ((a, b, c), multiplicity) in twisted_fusion_a4
        if a != twisted_unit_a4 && b != twisted_unit_a4 && multiplicity > 0)
    permutation_F, permutation_R = gauge_parent_tables(
        twisted_labels_a4, twisted_unit_a4, twisted_fusion_a4,
        twisted_source_F_a4, dummy_R_a4,
        permutation_gauge, identity_map)
    permutation_candidate_path = write_json(
        joinpath(work, "a4-permutation-gauged.json"),
        exact_matrix_document(
            twisted_a4_document, permutation_F, permutation_R))
    permutation_envelope = ME.decide_pair(
        permutation_candidate_path, twisted_a4_reference_path,
        "fusion_category")
    @test permutation_envelope["outcome"] == "EQUIVALENT"
    @test permutation_envelope["evidence"]["witness_search_route"] ==
          "STRUCTURED_PERMUTATION_THEN_EXACT_WITNESS_REPLAY"
    @test permutation_envelope["evidence"]["arithmetic"] ==
          "EXACT_QQBAR"
    permutation_positive_path = write_json(
        joinpath(work, "permutation-positive-result.json"),
        permutation_envelope)
    permutation_receipt = replay_cli(
        permutation_candidate_path, twisted_a4_reference_path,
        "fusion_category", permutation_positive_path,
        joinpath(work, "permutation-positive-receipt.json"))
    @test permutation_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test permutation_receipt["proof_replay"]["proof_replay_kind"] ==
          "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS"
    assert_no_authority(permutation_receipt)

    permutation_as_direct = deepcopy(permutation_envelope)
    permutation_as_direct["evidence"]["witness_search_route"] =
        "DIRECT_EXACT_WITNESS_REPLAY"
    permutation_as_direct_path = write_json(
        joinpath(work, "permutation-as-direct-result.json"),
        permutation_as_direct)
    permutation_as_direct_receipt = replay_cli(
        permutation_candidate_path, twisted_a4_reference_path,
        "fusion_category", permutation_as_direct_path,
        joinpath(work, "permutation-as-direct-receipt.json"))
    @test permutation_as_direct_receipt["replay_state"] ==
          "REPLAY_REJECTED"
    assert_no_authority(permutation_as_direct_receipt)

    # Qualify the other positive producer branch with the existing exact A4
    # control: a non-diagonal GL(2) gauge, a based-ring automorphism, and an
    # independently renamed source label basis force witness extraction after
    # the Groebner route rather than the direct table-equality fast path.
    source_automorphism = Dict(
        "1" => "1", "1p" => "1pp", "1pp" => "1p", "3" => "3")
    applied_gauge = Dict(
        key => NemoLib.identity_matrix(Q, multiplicity)
        for (key, multiplicity) in fusion_a4 if multiplicity > 0)
    applied_gauge[("3", "3", "3")] =
        NemoLib.matrix(Q, [Q(2) Q(1); Q(0) Q(1)])
    applied_gauge[("1p", "3", "3")] =
        NemoLib.matrix(Q, reshape([Q(5)], 1, 1))
    applied_gauge[("3", "3", "1")] =
        NemoLib.matrix(Q, reshape([Q(-2) // Q(3)], 1, 1))
    gauged_F, gauged_R = gauge_parent_tables(
        labels_a4, unit_a4, fusion_a4,
        source_F_a4, source_R_a4,
        applied_gauge, source_automorphism)
    gauged_candidate_path = write_json(
        joinpath(work, "a4-nondiagonal-gauged.json"),
        exact_matrix_document(matrix_document, gauged_F, gauged_R))
    groebner_positive = ME.decide_pair(
        gauged_candidate_path, matrix_reference_path,
        "braided_fusion_category")
    @test groebner_positive["outcome"] == "EQUIVALENT"
    @test groebner_positive["evidence"]["witness_search_route"] ==
          "QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY"
    @test groebner_positive["evidence"]["arithmetic"] ==
          "EXACT_QQBAR_AND_QQ_GROEBNER"
    recovered_gauge = ME.witness_gauge_matrices(
        groebner_positive["evidence"]["target_basis_gauge"],
        labels_a4, fusion_a4)
    @test any(
        recovered_gauge[key] !=
            NemoLib.identity_matrix(Q, multiplicity)
        for (key, multiplicity) in fusion_a4
        if multiplicity > 0)
    groebner_positive_path = write_json(
        joinpath(work, "groebner-positive-result.json"),
        groebner_positive)
    groebner_receipt = replay_cli(
        gauged_candidate_path, matrix_reference_path,
        "braided_fusion_category", groebner_positive_path,
        joinpath(work, "groebner-positive-receipt.json"))
    @test groebner_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test groebner_receipt["proof_replay"]["proof_replay_kind"] ==
          "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS"
    assert_no_authority(groebner_receipt)

    inverse_route_tamper = deepcopy(groebner_positive)
    inverse_route_tamper["evidence"]["witness_search_route"] =
        "DIRECT_EXACT_WITNESS_REPLAY"
    inverse_route_tamper["evidence"]["arithmetic"] = "EXACT_QQBAR"
    inverse_route_tamper_path = write_json(
        joinpath(work, "groebner-as-direct-result.json"),
        inverse_route_tamper)
    inverse_route_receipt = replay_cli(
        gauged_candidate_path, matrix_reference_path,
        "braided_fusion_category", inverse_route_tamper_path,
        joinpath(work, "groebner-as-direct-receipt.json"))
    @test inverse_route_receipt["replay_state"] == "REPLAY_REJECTED"
    @test inverse_route_receipt["proposal_terminal_replay_valid"] === false
    assert_no_authority(inverse_route_receipt)

    negative = ME.decide_pair(
        candidate_path, twisted_path, "fusion_category")
    @test negative["outcome"] == "DISTINCT"
    @test negative["proof_kind"] ==
          "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION"
    negative_path = write_json(
        joinpath(work, "negative-result.json"), negative)
    negative_receipt = replay_cli(
        candidate_path, twisted_path, "fusion_category",
        negative_path, joinpath(work, "negative-receipt.json"))
    @test negative_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test negative_receipt["replayed_pair_outcome"] == "DISTINCT"
    @test negative_receipt["proof_replay"][
              "unit_ideal_certificates_replayed"] == 1
    @test negative_receipt["proof_replay"][
              "groebner_engine_independent"] === true
    @test negative_receipt["proof_replay"][
              "categorical_proposition_compiler_independent"] === false
    assert_no_authority(negative_receipt)

    negative_progress = Any[]
    negative_callback = (
            phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> push!(negative_progress, (
                phase = String(phase), unit_kind = String(unit_kind),
                unit_id = String(unit_id), ordinal = ordinal,
                count = count, state = String(state), message = message))
    negative_observed = replay_persisted_pair_result(
        candidate_path, twisted_path, "fusion_category", negative_path;
        progress = negative_callback)
    @test negative_observed == negative_receipt
    # The two proved endpoints are each loaded once for the whole replay.
    # Certificate replay consumes those loaded exact sides instead of
    # repeating both complete parent predicates for every label map.
    @test count(
        event -> event.phase == "MATRIX_PENTAGON" &&
            event.state == "STARTED",
        negative_progress) == 2
    negative_certificate_events = [
        event for event in negative_progress
        if event.phase == "PERSISTED_UNIT_IDEAL_CERTIFICATE_REPLAY"]
    @test [event.state for event in negative_certificate_events] ==
          ["STARTED", "RETURNED"]
    @test negative_certificate_events[1].count == 1
    @test occursin("verified=true", negative_certificate_events[2].message)

    extra_negative = deepcopy(negative)
    extra_negative["evidence"]["unreplayed_provenance"] = "forbidden"
    extra_negative_receipt = replay_document(
        work, "extra-negative-evidence", extra_negative,
        candidate_path, twisted_path, "fusion_category")
    @test extra_negative_receipt["replay_state"] == "REPLAY_REJECTED"
    assert_no_authority(extra_negative_receipt)

    extra_certificate = deepcopy(negative)
    extra_certificate["evidence"]["unit_ideal_certificates"][1][
        "unreplayed_provenance"] = "forbidden"
    extra_certificate_receipt = replay_document(
        work, "extra-unit-ideal-certificate", extra_certificate,
        candidate_path, twisted_path, "fusion_category")
    @test extra_certificate_receipt["replay_state"] == "REPLAY_REJECTED"
    assert_no_authority(extra_certificate_receipt)

    # Semion and anti-semion have the same exact fusion parent but inequivalent
    # braidings.  A braided unit-ideal certificate therefore cannot be
    # relabelled as a fusion-category negative: braided DISTINCT does not imply
    # monoidal DISTINCT.
    semion = pointed_document(
        "z2-semion-profile-control", z2_labels, "1", z2_product;
        cocycle_sign = -1)
    semion["cat"] = "semion-profile-control"
    semion["R"] = Dict{String,Any}(
        "s|s|1|1|1" => exact_fourth_root(2))
    antisemion = deepcopy(semion)
    antisemion["cat"] = "antisemion-profile-control"
    antisemion["R"]["s|s|1|1|1"] = exact_fourth_root(1)
    semion_path = write_json(joinpath(work, "semion.json"), semion)
    antisemion_path = write_json(
        joinpath(work, "antisemion.json"), antisemion)
    monoidal_pair = ME.decide_pair(
        semion_path, antisemion_path, "fusion_category")
    @test monoidal_pair["outcome"] == "EQUIVALENT"
    braided_pair = ME.decide_pair(
        semion_path, antisemion_path, "braided_fusion_category")
    @test braided_pair["outcome"] == "DISTINCT"
    @test braided_pair["proof_kind"] ==
          "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION"
    @test all(certificate["profile_braided"] === true
              for certificate in braided_pair["evidence"][
                  "unit_ideal_certificates"])
    braided_pair_path = write_json(
        joinpath(work, "braided-distinct-result.json"), braided_pair)
    braided_receipt = replay_cli(
        semion_path, antisemion_path, "braided_fusion_category",
        braided_pair_path,
        joinpath(work, "braided-distinct-receipt.json"))
    @test braided_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    assert_no_authority(braided_receipt)

    cross_profile = deepcopy(braided_pair)
    cross_profile["categorical_profile"] = "fusion_category"
    cross_profile_path = write_json(
        joinpath(work, "braided-certificate-as-fusion-result.json"),
        cross_profile)
    cross_profile_receipt = replay_cli(
        semion_path, antisemion_path, "fusion_category",
        cross_profile_path,
        joinpath(work, "cross-profile-receipt.json"))
    @test cross_profile_receipt["replay_state"] == "REPLAY_REJECTED"
    @test cross_profile_receipt["proposal_terminal_replay_valid"] === false
    assert_no_authority(cross_profile_receipt)

    # A second, separately implemented exhaustive ring-map search replays the
    # rank-mismatch negative without trusting the serialized count.
    z3_labels = ["1", "g", "h"]
    z3_residue = Dict("1" => 0, "g" => 1, "h" => 2)
    z3_label = Dict(0 => "1", 1 => "g", 2 => "h")
    z3_product(a, b) = z3_label[mod(
        z3_residue[a] + z3_residue[b], 3)]
    z3_path = write_json(
        joinpath(work, "z3-trivial.json"),
        pointed_document(
            "z3-persisted-replay", z3_labels, "1", z3_product))
    ring_distinct = ME.decide_pair(
        candidate_path, z3_path, "fusion_category")
    @test ring_distinct["outcome"] == "DISTINCT"
    @test ring_distinct["proof_kind"] ==
          "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION"
    ring_distinct_path = write_json(
        joinpath(work, "ring-distinct-result.json"), ring_distinct)
    ring_receipt = replay_cli(
        candidate_path, z3_path, "fusion_category",
        ring_distinct_path, joinpath(work, "ring-receipt.json"))
    @test ring_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test ring_receipt["proof_replay"]["proof_replay_kind"] ==
          "FRESH_EXHAUSTIVE_UNIT_FIXING_BASED_RING_EXCLUSION"
    assert_no_authority(ring_receipt)

    extra_ring = deepcopy(ring_distinct)
    extra_ring["evidence"]["unreplayed_provenance"] = "forbidden"
    extra_ring_receipt = replay_document(
        work, "extra-ring-evidence", extra_ring,
        candidate_path, z3_path, "fusion_category")
    @test extra_ring_receipt["replay_state"] == "REPLAY_REJECTED"
    assert_no_authority(extra_ring_receipt)

    # Same-ring DISTINCT with two automorphisms must carry and replay exactly
    # one certificate for each map.  Z3 has identity and inversion maps, while
    # its nontrivial H3 class is monoidally distinct from the trivial class.
    zeta3 = NemoLib.root_of_unity(Q, 3)
    z3_cocycle(a, b, c) = zeta3^(
        z3_residue[a] *
        div(z3_residue[b] + z3_residue[c], 3))
    z3_omega_path = write_json(
        joinpath(work, "z3-omega.json"),
        exact_pointed_document(
            "z3-omega-persisted-replay", z3_labels, "1",
            z3_product, z3_cocycle))
    multi_map_negative = ME.decide_pair(
        z3_omega_path, z3_path, "fusion_category")
    @test multi_map_negative["outcome"] == "DISTINCT"
    @test multi_map_negative["proof_kind"] ==
          "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION"
    @test multi_map_negative["evidence"][
              "based_ring_isomorphism_count"] == 2
    @test length(multi_map_negative["evidence"][
              "unit_ideal_certificates"]) == 2
    multi_map_path = write_json(
        joinpath(work, "multi-map-negative-result.json"),
        multi_map_negative)
    multi_map_receipt = replay_cli(
        z3_omega_path, z3_path, "fusion_category",
        multi_map_path, joinpath(work, "multi-map-receipt.json"))
    @test multi_map_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test multi_map_receipt["proof_replay"][
              "unit_ideal_certificates_replayed"] == 2
    assert_no_authority(multi_map_receipt)

    missing_map = deepcopy(multi_map_negative)
    pop!(missing_map["evidence"]["unit_ideal_certificates"])
    missing_map_path = write_json(
        joinpath(work, "multi-map-missing-result.json"), missing_map)
    missing_map_receipt = replay_cli(
        z3_omega_path, z3_path, "fusion_category",
        missing_map_path,
        joinpath(work, "multi-map-missing-receipt.json"))
    @test missing_map_receipt["replay_state"] == "REPLAY_REJECTED"
    assert_no_authority(missing_map_receipt)

    duplicate_map = deepcopy(multi_map_negative)
    duplicate_map["evidence"]["unit_ideal_certificates"][2] =
        deepcopy(duplicate_map["evidence"][
            "unit_ideal_certificates"][1])
    duplicate_map_path = write_json(
        joinpath(work, "multi-map-duplicate-result.json"), duplicate_map)
    duplicate_map_receipt = replay_cli(
        z3_omega_path, z3_path, "fusion_category",
        duplicate_map_path,
        joinpath(work, "multi-map-duplicate-receipt.json"))
    @test duplicate_map_receipt["replay_state"] == "REPLAY_REJECTED"
    assert_no_authority(duplicate_map_receipt)

    # Z4 and V4 have equal rank and identical per-object multiset signatures,
    # but no unit-fixing group/ring isomorphism.  This forces the independent
    # replayer through nonempty candidate choices and backtracking to the empty
    # completed-map set rather than closing only on a rank mismatch.
    z4_labels = ["1", "a", "b", "c"]
    z4_residue = Dict("1" => 0, "a" => 1, "b" => 2, "c" => 3)
    z4_label = Dict(0 => "1", 1 => "a", 2 => "b", 3 => "c")
    z4_product(a, b) = z4_label[mod(
        z4_residue[a] + z4_residue[b], 4)]
    v4_labels = ["1", "x", "y", "z"]
    v4_bits = Dict(
        "1" => (0, 0), "x" => (1, 0),
        "y" => (0, 1), "z" => (1, 1))
    v4_label = Dict(value => label for (label, value) in v4_bits)
    v4_product(a, b) = v4_label[(
        xor(v4_bits[a][1] == 1, v4_bits[b][1] == 1) ? 1 : 0,
        xor(v4_bits[a][2] == 1, v4_bits[b][2] == 1) ? 1 : 0)]
    z4_path = write_json(
        joinpath(work, "z4-trivial.json"),
        pointed_document(
            "z4-backtracking-control", z4_labels, "1", z4_product))
    v4_path = write_json(
        joinpath(work, "v4-trivial.json"),
        pointed_document(
            "v4-backtracking-control", v4_labels, "1", v4_product))
    z4_side, _, _ = ME._load_side(z4_path, "fusion_category")
    v4_side, _, _ = ME._load_side(v4_path, "fusion_category")
    @test all(any(
        MatrixEquivalencePersistedReplay._ring_object_signature(
            z4_side, target) ==
        MatrixEquivalencePersistedReplay._ring_object_signature(
            v4_side, source)
        for source in v4_side.labels)
        for target in z4_side.labels)
    @test isempty(
        MatrixEquivalencePersistedReplay._unit_fixing_based_ring_isomorphisms(
            z4_side, v4_side))
    equal_rank_distinct = ME.decide_pair(
        z4_path, v4_path, "fusion_category")
    @test equal_rank_distinct["outcome"] == "DISTINCT"
    @test equal_rank_distinct["proof_kind"] ==
          "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION"
    equal_rank_path = write_json(
        joinpath(work, "equal-rank-ring-distinct-result.json"),
        equal_rank_distinct)
    equal_rank_receipt = replay_cli(
        z4_path, v4_path, "fusion_category", equal_rank_path,
        joinpath(work, "equal-rank-ring-distinct-receipt.json"))
    @test equal_rank_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test equal_rank_receipt["proof_replay"][
              "unit_fixing_based_ring_isomorphism_count_recomputed"] == 0
    assert_no_authority(equal_rank_receipt)

    # Cofactor tampering must fail in a fresh replay process.
    tampered_negative = deepcopy(negative)
    certificate = tampered_negative["evidence"][
        "unit_ideal_certificates"][1]
    cofactor_key = first(sort!(collect(keys(certificate["cofactors"]))))
    certificate["cofactors"][cofactor_key][1][1] = "0/1"
    tampered_negative_path = write_json(
        joinpath(work, "tampered-negative-result.json"),
        tampered_negative)
    tampered_receipt = replay_cli(
        candidate_path, twisted_path, "fusion_category",
        tampered_negative_path,
        joinpath(work, "tampered-negative-receipt.json"))
    @test tampered_receipt["replay_state"] == "REPLAY_REJECTED"
    @test tampered_receipt["proposal_terminal_replay_valid"] === false
    assert_no_authority(tampered_receipt)

    # Every declared nonterminal/invalid outcome is rejected before any proof
    # kind can be promoted.  These calls still parse persisted result bytes.
    for outcome in ("INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID")
        nonterminal = deepcopy(positive)
        nonterminal["outcome"] = outcome
        nonterminal["proof_kind"] = "MUST_NOT_BE_REPLAYED"
        nonterminal_path = write_json(
            joinpath(work, lowercase(outcome) * "-result.json"),
            nonterminal)
        receipt = replay_persisted_pair_result(
            candidate_path, renamed_path, "fusion_category",
            nonterminal_path)
        @test receipt["replay_state"] ==
              "NONTERMINAL_RESULT_REJECTED"
        @test receipt["proposal_terminal_replay_valid"] === false
        @test receipt["replayed_pair_outcome"] === nothing
        assert_no_authority(receipt)
    end

    # Schema, ruleset, and explicit caller-selected profile are immutable
    # proposition bindings, not advisory metadata.
    for (field, replacement) in (
            ("schema", "matrix-equivalence-pair@other"),
            ("ruleset", "equivalence@other"),
            ("categorical_profile", "braided_fusion_category"))
        rebound = deepcopy(positive)
        rebound[field] = replacement
        rebound_path = write_json(
            joinpath(work, "rebound-" * field * ".json"), rebound)
        receipt = replay_persisted_pair_result(
            candidate_path, renamed_path, "fusion_category",
            rebound_path)
        @test receipt["replay_state"] == "REPLAY_REJECTED"
        @test receipt["proposal_terminal_replay_valid"] === false
        assert_no_authority(receipt)
    end

    # Replacing a bound input after decision serialization is not a new pair:
    # it is rejected on exact byte/hash mismatch in another fresh process.
    write_json(renamed_path, relabel_document(twisted, rename))
    replacement_receipt = replay_cli(
        candidate_path, renamed_path, "fusion_category",
        positive_path, joinpath(work, "replacement-receipt.json"))
    @test replacement_receipt["replay_state"] == "REPLAY_REJECTED"
    @test replacement_receipt["proposal_terminal_replay_valid"] === false
    assert_no_authority(replacement_receipt)
end

println(
    "matrix_equivalence_persisted_replay_test: fresh-process proposal replay PASS")
