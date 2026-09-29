#!/usr/bin/env julia

"""Serialized-certificate controls for matrix candidate-pair replay.

The fixtures are generated in a temporary directory and never enter canonical
scientific state. Every replay parses the saved result and reconstructs both
parents; no producer-loaded gauge or certificate is passed into the checker.
The actual combined native process is qualified at the Python worker boundary.
"""

include(joinpath(
    @__DIR__, "src", "MatrixEquivalencePersistedReplay.jl"))
using .MatrixEquivalencePersistedReplay
using Test
import JSON, SHA

const ME = MatrixEquivalencePersistedReplay.MatrixEquivalence
const MATRIX_FIXTURE = joinpath(
    @__DIR__, "..", "fixtures", "mult_control_a4.spec.json")
const A4_CERTIFICATE = joinpath(
    @__DIR__, "..", "fixtures",
    "a4_neargroup_classification_certificate.json")
const NemoLib = ME.Nemo
const Q = ME.QQBAR
const COEFFICIENT_HOME_OBSERVATION = Dict{String,Any}(
    "nondefault_coefficient_home_experiment" => true,
    "coefficient_home_construction_requested" => "embedded_relative_candidate@v1",
    "coefficient_home_construction_observed" => "NOT_REACHED",
    "default_coefficient_home_route_changed" => false)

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

include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))
using .MatrixPresentationFixtures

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

function replay_saved(candidate, reference, profile, result, receipt)
    kernel = replay_serialized_pair(candidate, reference, profile, result;
        progress = ME.stderr_progress_callback("PERSISTED_PROVED_PARENT_PAIR_REPLAY"))
    write_document(receipt, kernel)
    @test Set(keys(kernel)) == Set(["replay_state", "detail", "proof_replay"])
    kernel
end

@testset "persisted replay does not relabel operational failures" begin
    @test_throws OutOfMemoryError begin
        MatrixEquivalencePersistedReplay._replay_equivalent(
            OperationalFailurePairSide(OutOfMemoryError()), nothing,
            operational_failure_evidence(),
            "fusion_category")
    end
    @test_throws InterruptException begin
        MatrixEquivalencePersistedReplay._replay_equivalent(
            OperationalFailurePairSide(InterruptException()), nothing,
            operational_failure_evidence(),
            "fusion_category")
    end
end

@testset "matrix certificate replay preserves every native proof obligation" begin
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

    candidate_path = write_document(
        joinpath(work, "z2-trivial.json"), trivial)
    renamed_path = write_document(
        joinpath(work, "z2-trivial-renamed.json"), renamed)
    twisted_path = write_document(
        joinpath(work, "z2-twisted.json"), twisted)

    positive = ME.decide_pair(
        candidate_path, renamed_path, "fusion_category")

    @test positive["outcome"] == "EQUIVALENT"
    @test positive["proof_kind"] ==
          "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"
    @test positive["evidence"]["target_to_source_labels"] == rename
    positive_path = write_document(
        joinpath(work, "positive-result.json"), positive)
    positive_receipt_path = joinpath(work, "positive-receipt.json")
    positive_receipt = replay_saved(
        candidate_path, renamed_path, "fusion_category",
        positive_path, positive_receipt_path)
    @test positive_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test positive_receipt["proof_replay"]["proof_replay_kind"] ==
          "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS"
    positive_progress = Any[]
    positive_callback = (
            phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> push!(positive_progress, (
                phase = String(phase), unit_kind = String(unit_kind),
                unit_id = String(unit_id), ordinal = ordinal,
                count = count, state = String(state), message = message))
    positive_observed = replay_pair_result(
        candidate_path, renamed_path, "fusion_category", positive;
        progress = positive_callback)
    @test positive_observed == positive_receipt
    @test count(
        event -> event.phase == "MATRIX_PENTAGON" &&
            event.state == "STARTED",
        positive_progress) == 0
    @test !any(
        event ->
            event.phase == "PERSISTED_BASED_RING_ISOMORPHISM_SEARCH" &&
            event.state == "RETURNED",
        positive_progress)
    @test [event.state for event in positive_progress
           if event.phase == "PERSISTED_GAUGE_WITNESS_REPLAY"] ==
          ["STARTED", "RETURNED"]

    extra_positive = deepcopy(positive)
    merge!(extra_positive["evidence"], COEFFICIENT_HOME_OBSERVATION)
    extra_positive_receipt = replay_pair_result(
        candidate_path, renamed_path, "fusion_category", extra_positive)
    @test extra_positive_receipt == positive_receipt
    @test positive_receipt["proof_replay"]["unit_fixing_based_ring_isomorphism_count_recomputed"] === nothing

    # Search observations cannot invalidate the exact witness. This kernel
    # proves equations, not that the historical producer followed that route;
    # the public recorded reader separately binds the original result bytes.
    route_tampered = deepcopy(positive)
    route_tampered["evidence"]["witness_search_route"] =
        "QQ_GROEBNER_THEN_EXACT_WITNESS_REPLAY"
    route_tampered["evidence"]["arithmetic"] =
        "EXACT_QQBAR_AND_QQ_GROEBNER"
    route_tampered_path = write_document(
        joinpath(work, "route-tampered-positive.json"), route_tampered)
    route_tampered_receipt = replay_saved(
        candidate_path, renamed_path, "fusion_category",
        route_tampered_path,
        joinpath(work, "route-tampered-receipt.json"))
    @test route_tampered_receipt == positive_receipt

    # Exercise the same persisted path with a genuine multiplicity-two block,
    # complete braided data, and independently renamed source labels.
    matrix_document = JSON.parsefile(MATRIX_FIXTURE)
    matrix_rename = Dict(
        "1" => "u", "1p" => "p", "1pp" => "q", "3" => "x")
    matrix_reference_path = write_document(
        joinpath(work, "a4-reference-renamed.json"),
        relabel_document(matrix_document, matrix_rename))
    matrix_positive = ME.decide_pair(
        MATRIX_FIXTURE, matrix_reference_path,
        "braided_fusion_category")
    @test matrix_positive["outcome"] == "EQUIVALENT"
    @test matrix_positive["evidence"]["target_to_source_labels"] ==
          matrix_rename
    matrix_positive_path = write_document(
        joinpath(work, "matrix-positive-result.json"),
        matrix_positive)
    matrix_receipt = replay_saved(
        MATRIX_FIXTURE, matrix_reference_path,
        "braided_fusion_category", matrix_positive_path,
        joinpath(work, "matrix-positive-receipt.json"))
    @test matrix_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test matrix_receipt["proof_replay"]["proof_replay_kind"] ==
          "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS"

    # Preserve the checker's mathematical cause through saved-witness replay,
    # not only through a fresh comparison. None of these refutes a parent.
    for defect in (:singular, :unit, :wrong_gauge)
        changed = deepcopy(matrix_positive)
        blocks = changed["evidence"]["target_basis_gauge"]
        if defect == :singular
            blocks["3|3|3"][2] = deepcopy(blocks["3|3|3"][1])
        elseif defect == :unit
            blocks["1|1|1"][1][1] = Dict("rat"=>[2,1])
        else
            blocks["3|3|3"] = [[Dict("rat"=>[i==j ? 2 : 0,1]) for j in 1:2] for i in 1:2]
        end
        rejected = replay_pair_result(MATRIX_FIXTURE, matrix_reference_path,
            "braided_fusion_category", changed)
        @test rejected["replay_state"] == "REPLAY_REJECTED"
        @test startswith(rejected["detail"], "exact gauge witness rejected (")
        expected = defect == :singular ? "singular on" :
            defect == :unit ? "convention-fixed unit fusion space" : "F equation failed on"
        @test occursin(expected, rejected["detail"])
    end

    labels_a4, unit_a4, fusion_a4, source_F_a4, source_R_a4 =
        ME.Verify.load_spec_v2(MATRIX_FIXTURE)
    a4_certificate = JSON.parsefile(A4_CERTIFICATE)
    twisted_class_index = findfirst(
        row -> occursin("nontrivial", row["class_id"]),
        a4_certificate["classes"])
    @test twisted_class_index !== nothing
    twisted_a4_document = a4_certificate["classes"][
        twisted_class_index]["representative_spec"]
    twisted_a4_reference_path = write_document(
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
    permutation_F, permutation_R = gauge_tables(
        twisted_labels_a4, twisted_unit_a4, twisted_fusion_a4,
        twisted_source_F_a4, dummy_R_a4,
        permutation_gauge; sigma = identity_map)
    permutation_candidate_path = write_document(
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
    permutation_positive_path = write_document(
        joinpath(work, "permutation-positive-result.json"),
        permutation_envelope)
    permutation_receipt = replay_saved(
        permutation_candidate_path, twisted_a4_reference_path,
        "fusion_category", permutation_positive_path,
        joinpath(work, "permutation-positive-receipt.json"))
    @test permutation_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test permutation_receipt["proof_replay"]["proof_replay_kind"] ==
          "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS"

    permutation_as_direct = deepcopy(permutation_envelope)
    permutation_as_direct["evidence"]["witness_search_route"] =
        "DIRECT_EXACT_WITNESS_REPLAY"
    permutation_as_direct_path = write_document(
        joinpath(work, "permutation-as-direct-result.json"),
        permutation_as_direct)
    permutation_as_direct_receipt = replay_saved(
        permutation_candidate_path, twisted_a4_reference_path,
        "fusion_category", permutation_as_direct_path,
        joinpath(work, "permutation-as-direct-receipt.json"))
    @test permutation_as_direct_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"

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
    gauged_F, gauged_R = gauge_tables(
        labels_a4, unit_a4, fusion_a4,
        source_F_a4, source_R_a4,
        applied_gauge; sigma = source_automorphism)
    gauged_candidate_path = write_document(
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
    groebner_positive_path = write_document(
        joinpath(work, "groebner-positive-result.json"),
        groebner_positive)
    groebner_receipt = replay_saved(
        gauged_candidate_path, matrix_reference_path,
        "braided_fusion_category", groebner_positive_path,
        joinpath(work, "groebner-positive-receipt.json"))
    @test groebner_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test groebner_receipt["proof_replay"]["proof_replay_kind"] ==
          "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS"

    inverse_route_tamper = deepcopy(groebner_positive)
    inverse_route_tamper["evidence"]["witness_search_route"] =
        "DIRECT_EXACT_WITNESS_REPLAY"
    inverse_route_tamper["evidence"]["arithmetic"] = "EXACT_QQBAR"
    inverse_route_tamper_path = write_document(
        joinpath(work, "groebner-as-direct-result.json"),
        inverse_route_tamper)
    inverse_route_receipt = replay_saved(
        gauged_candidate_path, matrix_reference_path,
        "braided_fusion_category", inverse_route_tamper_path,
        joinpath(work, "groebner-as-direct-receipt.json"))
    @test inverse_route_receipt == groebner_receipt

    negative = ME.decide_pair(
        candidate_path, twisted_path, "fusion_category")
    @test negative["outcome"] == "DISTINCT"
    @test negative["proof_kind"] ==
          "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION"
    negative_path = write_document(
        joinpath(work, "negative-result.json"), negative)
    negative_receipt = replay_saved(
        candidate_path, twisted_path, "fusion_category",
        negative_path, joinpath(work, "negative-receipt.json"))
    @test negative_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test negative_receipt["proof_replay"][
              "unit_ideal_certificates_replayed"] == 1
    @test negative_receipt["proof_replay"][
              "groebner_engine_independent"] === true
    @test negative_receipt["proof_replay"][
              "categorical_proposition_compiler_independent"] === false

    negative_progress = Any[]
    negative_callback = (
            phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> push!(negative_progress, (
                phase = String(phase), unit_kind = String(unit_kind),
                unit_id = String(unit_id), ordinal = ordinal,
                count = count, state = String(state), message = message))
    negative_observed = replay_pair_result(
        candidate_path, twisted_path, "fusion_category", negative;
        progress = negative_callback)
    @test negative_observed == negative_receipt
    # Both exact endpoints are reconstructed once under the checked-parent
    # premise. C7 replay must not repeat their already proved C1--C5 equations.
    @test count(
        event -> event.phase == "MATRIX_PENTAGON" &&
            event.state == "STARTED",
        negative_progress) == 0
    negative_certificate_events = [
        event for event in negative_progress
        if event.phase == "PERSISTED_UNIT_IDEAL_CERTIFICATE_REPLAY"]
    @test [event.state for event in negative_certificate_events] ==
          ["STARTED", "RETURNED"]
    @test negative_certificate_events[1].count == 1
    @test occursin("verified=true", negative_certificate_events[2].message)

    extra_negative = deepcopy(negative)
    merge!(extra_negative["evidence"], COEFFICIENT_HOME_OBSERVATION)
    extra_negative_receipt = replay_pair_result(
        candidate_path, twisted_path, "fusion_category", extra_negative)
    @test extra_negative_receipt == negative_receipt

    extra_certificate = deepcopy(negative)
    extra_certificate["evidence"]["unit_ideal_certificates"][1][
        "unreplayed_provenance"] = "forbidden"
    extra_certificate_receipt = replay_pair_result(
        candidate_path, twisted_path, "fusion_category", extra_certificate)
    @test extra_certificate_receipt["replay_state"] == "REPLAY_REJECTED"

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
    semion_path = write_document(joinpath(work, "semion.json"), semion)
    antisemion_path = write_document(
        joinpath(work, "antisemion.json"), antisemion)
    monoidal_pair = ME.decide_pair(
        semion_path, antisemion_path, "fusion_category")
    @test monoidal_pair["outcome"] == "EQUIVALENT"
    braided_pair = ME.decide_pair(
        semion_path, antisemion_path, "braided_fusion_category")
    @test braided_pair["outcome"] == "DISTINCT"
    @test braided_pair["proof_kind"] ==
          "EXACT_SELF_BRAIDING_TRACE_EXCLUSION"
    @test !haskey(braided_pair["evidence"],"unit_ideal_certificates")
    braided_pair_path = write_document(
        joinpath(work, "braided-distinct-result.json"), braided_pair)
    braided_receipt = replay_saved(
        semion_path, antisemion_path, "braided_fusion_category",
        braided_pair_path,
        joinpath(work, "braided-distinct-receipt.json"))
    @test braided_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    observed_trace = deepcopy(braided_pair)
    merge!(observed_trace["evidence"], COEFFICIENT_HOME_OBSERVATION)
    @test replay_pair_result(semion_path, antisemion_path,
        "braided_fusion_category", observed_trace) == braided_receipt
    delete!(observed_trace["evidence"], "self_braiding_trace_obstruction")
    @test replay_pair_result(semion_path, antisemion_path,
        "braided_fusion_category", observed_trace)["replay_state"] == "REPLAY_REJECTED"

    # The fast trace route must not erase coverage of the retained full
    # braided polynomial certificate. Build it with the existing owners,
    # without adding a production bypass or a second solver.
    a, b = ME._load_proved_side(semion_path), ME._load_proved_side(antisemion_path)
    sigma = only(ME.based_ring_isomorphisms(a, b))
    home = ME.CoefficientFields.coefficient_home(ME._pair_values(a, b, true))
    system = ME._gauge_layout(a, home; strict_unit_slice=false)
    generators = ME._pair_generators(a, b, sigma, system, home;
        braided=true, include_unit_blocks=true)
    ring, _ = ME._singular_ring(system; ordering=:degrevlex)
    ideal = ME.Singular.Ideal(ring, [ME._singular_poly(ring, p) for p in generators])
    @test ME._is_unit_ideal(ME.Singular.std(ideal))
    certificate = ME._unit_ideal_certificate(a, b, sigma, system, generators, ring, ideal, home, true)
    @test certificate["profile_braided"] === true
    braided_certificate = deepcopy(braided_pair)
    braided_certificate["proof_kind"] = "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION"
    braided_certificate["detail"] = "complete braided gauge ideal excluded for the only based-ring map"
    braided_certificate["evidence"] = Dict{String,Any}(
        "equivalence_ruleset"=>ME.PAIR_RULESET, "based_ring_isomorphism_count"=>1,
        "based_ring_isomorphism_search_exhausted"=>true,
        "unit_ideal_certificates"=>Any[certificate],
        "arithmetic"=>"EXACT_QQ_GROEBNER_WITH_ENGINE_FREE_REPLAY")
    certificate_path = write_document(joinpath(work, "braided-unit-ideal.json"), braided_certificate)
    @test replay_saved(semion_path, antisemion_path, "braided_fusion_category",
        certificate_path, joinpath(work, "braided-unit-ideal-replay.json"))["replay_state"] == "EXACT_TERMINAL_REPLAY_VALID"

    cross_profile = deepcopy(braided_certificate)
    cross_profile["categorical_profile"] = "fusion_category"
    cross_profile_path = write_document(
        joinpath(work, "braided-certificate-as-fusion-result.json"),
        cross_profile)
    cross_profile_receipt = replay_saved(
        semion_path, antisemion_path, "fusion_category",
        cross_profile_path,
        joinpath(work, "cross-profile-receipt.json"))
    @test cross_profile_receipt["replay_state"] == "REPLAY_REJECTED"

    # A second, separately implemented exhaustive ring-map search replays the
    # rank-mismatch negative without trusting the serialized count.
    z3_labels = ["1", "g", "h"]
    z3_residue = Dict("1" => 0, "g" => 1, "h" => 2)
    z3_label = Dict(0 => "1", 1 => "g", 2 => "h")
    z3_product(a, b) = z3_label[mod(
        z3_residue[a] + z3_residue[b], 3)]
    z3_path = write_document(
        joinpath(work, "z3-trivial.json"),
        pointed_document(
            "z3-persisted-replay", z3_labels, "1", z3_product))
    ring_distinct = ME.decide_pair(
        candidate_path, z3_path, "fusion_category")
    @test ring_distinct["outcome"] == "DISTINCT"
    @test ring_distinct["proof_kind"] ==
          "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION"
    ring_distinct_path = write_document(
        joinpath(work, "ring-distinct-result.json"), ring_distinct)
    ring_receipt = replay_saved(
        candidate_path, z3_path, "fusion_category",
        ring_distinct_path, joinpath(work, "ring-receipt.json"))
    @test ring_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test ring_receipt["proof_replay"]["proof_replay_kind"] ==
          "FRESH_EXHAUSTIVE_UNIT_FIXING_BASED_RING_EXCLUSION"

    extra_ring = deepcopy(ring_distinct)
    merge!(extra_ring["evidence"], COEFFICIENT_HOME_OBSERVATION)
    extra_ring_receipt = replay_pair_result(
        candidate_path, z3_path, "fusion_category", extra_ring)
    @test extra_ring_receipt == ring_receipt

    # Both C3 automorphisms give valid positive witnesses. A first-hit order
    # in a producer/enumerator cannot determine whether either proof replays.
    z3_positive = ME.decide_pair(z3_path, z3_path, "fusion_category")
    for mapping in (Dict(a => a for a in z3_labels),
                    Dict("1" => "1", "g" => "h", "h" => "g"))
        witness = deepcopy(z3_positive)
        witness["evidence"]["target_to_source_labels"] = mapping
        @test replay_pair_result(z3_path, z3_path, "fusion_category",
                                 witness)["replay_state"] == "EXACT_TERMINAL_REPLAY_VALID"
    end
    wrong_map = deepcopy(z3_positive)
    wrong_map["evidence"]["target_to_source_labels"]["g"] = "1"
    @test replay_pair_result(z3_path, z3_path, "fusion_category",
                             wrong_map)["replay_state"] == "REPLAY_REJECTED"
    wrong_gauge = deepcopy(z3_positive)
    first_gauge = first(keys(wrong_gauge["evidence"]["target_basis_gauge"]))
    wrong_gauge["evidence"]["target_basis_gauge"][first_gauge] = Any[Any[rational(0)]]
    @test replay_pair_result(z3_path, z3_path, "fusion_category",
                             wrong_gauge)["replay_state"] == "REPLAY_REJECTED"

    # Same-ring DISTINCT with two automorphisms must carry and replay exactly
    # one certificate for each map.  Z3 has identity and inversion maps, while
    # its nontrivial H3 class is monoidally distinct from the trivial class.
    zeta3 = NemoLib.root_of_unity(Q, 3)
    z3_cocycle(a, b, c) = zeta3^(
        z3_residue[a] *
        div(z3_residue[b] + z3_residue[c], 3))
    z3_omega_path = write_document(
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
    multi_map_path = write_document(
        joinpath(work, "multi-map-negative-result.json"),
        multi_map_negative)
    multi_map_receipt = replay_saved(
        z3_omega_path, z3_path, "fusion_category",
        multi_map_path, joinpath(work, "multi-map-receipt.json"))
    @test multi_map_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test multi_map_receipt["proof_replay"][
              "unit_ideal_certificates_replayed"] == 2

    missing_map = deepcopy(multi_map_negative)
    pop!(missing_map["evidence"]["unit_ideal_certificates"])
    missing_map_path = write_document(
        joinpath(work, "multi-map-missing-result.json"), missing_map)
    missing_map_receipt = replay_saved(
        z3_omega_path, z3_path, "fusion_category",
        missing_map_path,
        joinpath(work, "multi-map-missing-receipt.json"))
    @test missing_map_receipt["replay_state"] == "REPLAY_REJECTED"

    duplicate_map = deepcopy(multi_map_negative)
    duplicate_map["evidence"]["unit_ideal_certificates"][2] =
        deepcopy(duplicate_map["evidence"][
            "unit_ideal_certificates"][1])
    duplicate_map_path = write_document(
        joinpath(work, "multi-map-duplicate-result.json"), duplicate_map)
    duplicate_map_receipt = replay_saved(
        z3_omega_path, z3_path, "fusion_category",
        duplicate_map_path,
        joinpath(work, "multi-map-duplicate-receipt.json"))
    @test duplicate_map_receipt["replay_state"] == "REPLAY_REJECTED"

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
    z4_path = write_document(
        joinpath(work, "z4-trivial.json"),
        pointed_document(
            "z4-backtracking-control", z4_labels, "1", z4_product))
    v4_path = write_document(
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
    equal_rank_path = write_document(
        joinpath(work, "equal-rank-ring-distinct-result.json"),
        equal_rank_distinct)
    equal_rank_receipt = replay_saved(
        z4_path, v4_path, "fusion_category", equal_rank_path,
        joinpath(work, "equal-rank-ring-distinct-receipt.json"))
    @test equal_rank_receipt["replay_state"] ==
          "EXACT_TERMINAL_REPLAY_VALID"
    @test equal_rank_receipt["proof_replay"][
              "unit_fixing_based_ring_isomorphism_count_recomputed"] == 0

    # Cofactor tampering must fail in a fresh replay process.
    tampered_negative = deepcopy(negative)
    certificate = tampered_negative["evidence"][
        "unit_ideal_certificates"][1]
    cofactor_key = first(sort!(collect(keys(certificate["cofactors"]))))
    certificate["cofactors"][cofactor_key][1][1] = "0/1"
    tampered_negative_path = write_document(
        joinpath(work, "tampered-negative-result.json"),
        tampered_negative)
    tampered_receipt = replay_saved(
        candidate_path, twisted_path, "fusion_category",
        tampered_negative_path,
        joinpath(work, "tampered-negative-receipt.json"))
    @test tampered_receipt["replay_state"] == "REPLAY_REJECTED"

    # Every declared nonterminal/invalid outcome is rejected before any proof
    # kind can be promoted. Envelope and byte-binding tests belong to Python.
    for outcome in ("INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID")
        nonterminal = deepcopy(positive)
        nonterminal["outcome"] = outcome
        nonterminal["proof_kind"] = "MUST_NOT_BE_REPLAYED"
        receipt = replay_pair_result(
            candidate_path, renamed_path, "fusion_category", nonterminal)
        @test receipt["replay_state"] ==
              "REPLAY_REJECTED"
    end

end

println(
    "matrix_equivalence_persisted_replay_test: complete native certificate replay PASS")
