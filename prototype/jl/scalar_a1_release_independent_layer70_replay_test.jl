#!/usr/bin/env julia
"""Portable and archive-backed controls for independent layer 70."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer70Replay.jl"))
using .ScalarA1ReleaseIndependentLayer70Replay
using Test

const M = ScalarA1ReleaseIndependentLayer70Replay
const IR = M.IR
const PROTOTYPE = normpath(joinpath(@__DIR__, ".."))
const REPO = normpath(joinpath(PROTOTYPE, ".."))

function load_candidate(name; text_newline=false)
    raw = read(joinpath(PROTOTYPE, name))
    if text_newline
        @test !isempty(raw) && raw[end] == 0x0a
        pop!(raw)
        @test isempty(raw) || raw[end] != 0x0a
    end
    document = IR.parse_exact_json_bytes(raw)
    @test IR.canonical_stream_bytes(document) == raw
    document
end

function load_archive(archive)
    roots = joinpath(archive, "roots")
    objects = joinpath(archive, "objects")
    manifest_path = joinpath(
        roots, IR.archive_address_filename(
            "manifest", M.TERMINAL_MANIFEST_ID, ".json"))
    manifest = IR.validate_closure_manifest(
        IR.parse_exact_json_bytes(read(manifest_path)))
    references = Dict(
        String(row["artifact_id"]) => Dict{String,Any}(row)
        for row in manifest["body"]["artifact_index"])
    bytes_by_id = Dict{String,Vector{UInt8}}()
    documents = Dict{String,Any}()
    for (artifact_id, reference) in references
        raw = read(joinpath(
            objects, IR.archive_address_filename(
                "artifact", artifact_id, ".bin")))
        bytes_by_id[artifact_id] = raw
        if reference["artifact_schema"] in M._NEW_SCHEMAS
            documents[artifact_id] = IR.parse_exact_json_bytes(raw)
        end
    end
    references, bytes_by_id, documents
end

@testset "persisted layer-70 receipt is the exact terminal projection" begin
    receipt = load_candidate(
        "scalar_a1_release_independent_layer70_replay_v1_candidate.json")
    M.validate_layer70_receipt(receipt)
    @test receipt["receipt_id"] ==
        "scalar-a1-release-independent-layer70-replay-sha256-" *
        "5bb09e7a9cbd1fe210449c1f90bfb50d73b395c5ee84a91aefc79092ac8ab02b"
    body = receipt["body"]
    @test body["layer_profile_count"] == 70
    @test body["layer_artifact_count"] == 983
    @test body["layer_occurrence_count"] == 2966
    @test body["multiplicity_free_scope_enforced"] === true
    @test body["saturated_left_kernel_completeness_proven"] === true
    @test body["exact_invariant_vectors_recomputed"] === true
    @test body["independent_c7_assurance_established"] === true
    @test body["multiplicity_bearing_equivalence_v2_established"] === false
    @test body["category_algebra_recomputed"] === false
    @test body["category_uniqueness_established"] === false
    @test body["scientific_authority"] === false

    manifest = IR.validate_closure_manifest(load_candidate(
        "scalar_a1_release_direct_downstream_occurrence_observation_v1_candidate.json";
        text_newline=true))
    references = Dict(
        String(row["artifact_id"]) => row
        for row in manifest["body"]["artifact_index"])
    profiles = Set(String.(body["layer_profiles"]))
    @test body["layer_artifact_ids"] == sort(String[
        artifact_id for (artifact_id, row) in references
        if String(row["artifact_schema"]) in profiles])
    expected_occurrences = sort([(
        String(row["dependent_artifact_id"]), String(row["occurrence"]),
        String(row["role"]), String(row["dependency_artifact_id"]))
        for row in manifest["body"]["dependency_occurrences"]
        if String(references[String(row["dependent_artifact_id"])][
            "artifact_schema"]) in profiles])
    actual_occurrences = [(
        String(row["dependent_artifact_id"]), String(row["occurrence"]),
        String(row["role"]), String(row["dependency_artifact_id"]))
        for row in body["layer_dependency_occurrences"]]
    @test actual_occurrences == expected_occurrences

    for field in (
            "scientific_authority", "category_identity_authority",
            "category_uniqueness_established",
            "multiplicity_bearing_equivalence_v2_established")
        changed = deepcopy(receipt)
        changed["body"][field] = true
        changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
            IR.canonical_stream_bytes(Any[M._RECEIPT_TAG, changed["body"]]))
        @test_throws M.Layer70ReplayRejected M.validate_layer70_receipt(changed)
    end
end

@testset "native 70-profile registry is exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer70_registry(registry)
    native = deepcopy(registry)
    native["body"]["profiles"] = [
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] in M._LAYER70_SCHEMAS]
    native["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, native["body"])
    @test native["registry_id"] == M.LAYER70_PROFILE_REGISTRY_ID
    M.validate_layer70_registry(native; allow_terminal_superset=false)
    changed = deepcopy(native)
    descriptor = only(row for row in changed["body"]["profiles"]
                      if row["artifact_schema"] == M.REPLAY_SCHEMA)
    descriptor["dependency_extraction_profile"] = "caller-selected@v1"
    changed["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, changed["body"])
    @test_throws M.Layer70ReplayRejected M.validate_layer70_registry(
        changed; allow_terminal_superset=false)
end

archive = joinpath(
    REPO, ".autotqft", "runs", "scalar-a1-direct-terminal-f9952-archive")
if isdir(archive)
    @testset "real C7 joins, saturated kernels, and exact mutations" begin
        result = M.replay_terminal_layer70(archive)
        @test (result.layer_artifact_count, result.layer_occurrence_count) ==
            (983, 2966)
        @test result.archived_c7_source_closure_validated
        @test result.recorded_runtime_attestations_validated
        @test result.multiplicity_free_scope_enforced
        @test result.complete_minimizer_fibres_recomputed
        @test result.character_matrices_recomputed
        @test result.saturated_left_kernel_completeness_proven
        @test result.exact_invariant_vectors_recomputed
        @test result.complete_sp2_envelopes_reminted
        @test result.independent_c7_assurance_established
        @test !result.category_algebra_recomputed
        @test !result.category_uniqueness_established
        @test !result.scientific_authority
        @test M.layer70_receipt(result) == load_candidate(
            "scalar_a1_release_independent_layer70_replay_v1_candidate.json")

        references, bytes_by_id, documents = load_archive(archive)
        M._validate_new_joins(references, bytes_by_id, documents)
        replays = [document for document in values(documents)
                   if document["schema"] == M.REPLAY_SCHEMA]
        braided = only(document for document in replays
                       if document["body"]["route"] == "scalar_category" &&
                          document["body"]["level"] == "R")
        body = braided["body"]
        math = body["independent_math"]
        logical = math["body"]["logical_presentation"]
        subject = body["primary_category_identity"]
        M._replay_math(math, "R", logical, subject)

        nonsaturated = deepcopy(math)
        candidate = only(row for row in
                         nonsaturated["body"]["invariant_evaluation_input"][
                             "candidates"]
                         if row["candidate_id"] == "F-00000000")
        candidate["saturated_kernel_basis"][1][1] = 2
        @test_throws M.Layer70ReplayRejected M._replay_math(
            nonsaturated, "R", logical, subject)

        changed_invariant = deepcopy(math)
        changed_invariant["body"]["invariant_evaluation_output"][
            "results"][1]["invariant_vector"][1] = Dict("rat" => [2, 1])
        @test_throws M.Layer70ReplayRejected M._replay_math(
            changed_invariant, "R", logical, subject)

        changed_runtime = deepcopy(math)
        changed_runtime["body"]["exact_runtime_attestation"]["body"][
            "oscar_environment"]["manifest_toml_sha256"] = repeat("0", 64)
        @test_throws M.Layer70ReplayRejected M._replay_math(
            changed_runtime, "R", logical, subject)

        changed_fibre = deepcopy(math)
        push!(changed_fibre["body"]["canonical_to_source_minimizers"],
              deepcopy(first(changed_fibre["body"][
                  "canonical_to_source_minimizers"])))
        @test_throws M.Layer70ReplayRejected M._replay_math(
            changed_fibre, "R", logical, subject)
    end
end

println(
    "scalar_a1_release_independent_layer70_replay_test: exact 70-profile " *
    "projection, complete multiplicity-free C7 replay, saturated-kernel " *
    "proofs, and no-authority controls PASS")
