#!/usr/bin/env julia
"""Portable and archive-backed controls for independent layer 62."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer62Replay.jl"))
using .ScalarA1ReleaseIndependentLayer62Replay
using Test

const M = ScalarA1ReleaseIndependentLayer62Replay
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

function remint!(document, id_field, prefix, tag)
    document[id_field] = M._document_id(prefix, tag, document["body"])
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

@testset "persisted layer-62 receipt is the exact terminal projection" begin
    receipt = load_candidate(
        "scalar_a1_release_independent_layer62_replay_v1_candidate.json")
    M.validate_layer62_receipt(receipt)
    @test receipt["receipt_id"] ==
        "scalar-a1-release-independent-layer62-replay-sha256-" *
        "c3cb8a4026341885c1d941f3083b7903f06bfd714d6c1d323fb42642fb6f91c0"
    body = receipt["body"]
    @test body["layer_profile_count"] == 62
    @test body["layer_artifact_count"] == 960
    @test body["layer_occurrence_count"] == 2212
    @test body["terminal_admission_manifest_instance_count"] == 0
    @test body["presentation_candidate_admission_replayed"] === true
    @test body["candidate_admission_manifest_instance_replayed"] === false
    @test body["category_algebra_recomputed"] === false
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
            "scientific_authority", "category_identity_established",
            "candidate_admission_manifest_instance_replayed")
        changed = deepcopy(receipt)
        changed["body"][field] = true
        changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
            IR.canonical_stream_bytes(Any[M._RECEIPT_TAG, changed["body"]]))
        @test_throws M.Layer62ReplayRejected M.validate_layer62_receipt(changed)
    end
end

@testset "native 62-profile registry is exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer62_registry(registry)
    native = deepcopy(registry)
    native["body"]["profiles"] = [
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] in M._LAYER62_SCHEMAS]
    native["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, native["body"])
    @test native["registry_id"] == M.LAYER62_PROFILE_REGISTRY_ID
    M.validate_layer62_registry(native; allow_terminal_superset=false)
    changed = deepcopy(native)
    descriptor = only(row for row in changed["body"]["profiles"]
                      if row["artifact_schema"] == M.ASSURANCE_SCHEMA)
    descriptor["dependency_extraction_profile"] = "caller-selected@v1"
    changed["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, changed["body"])
    @test_throws M.Layer62ReplayRejected M.validate_layer62_registry(
        changed; allow_terminal_superset=false)
end

archive = joinpath(
    REPO, ".autotqft", "runs", "scalar-a1-direct-terminal-f9952-archive")
if isdir(archive)
    @testset "real archive, exact F/R joins, and non-vacuous manifest boundary" begin
        result = M.replay_terminal_layer62(archive)
        @test (result.layer_artifact_count, result.layer_occurrence_count) ==
            (960, 2212)
        @test result.terminal_admission_manifest_instance_count == 0
        @test result.presentation_candidate_admission_replayed
        @test !result.candidate_admission_manifest_instance_replayed
        @test !result.category_algebra_recomputed
        @test !result.scientific_authority

        references, bytes_by_id, documents = load_archive(archive)
        runtime = only(document for document in values(documents)
                       if document["schema"] == M.RUNTIME_SCHEMA)
        receipts = [document for document in values(documents)
                    if document["schema"] == M.ADMISSION_RECEIPT_SCHEMA]
        by_key = Dict(
            (String(document["body"]["route"]),
             String(document["body"]["level"])) => document
            for document in receipts)
        @test Set(keys(by_key)) == Set((
            ("scalar_category", "F"), ("scalar_category", "R"),
            ("a1_symmetry", "F"), ("a1_symmetry", "R")))

        for route in ("scalar_category", "a1_symmetry")
            fusion = by_key[(route, "F")]
            braided = by_key[(route, "R")]
            fusion_manifest = M._manifest_document(runtime, Any[fusion])
            braided_manifest = M._manifest_document(
                runtime, Any[fusion, braided])
            M._validate_admission_manifest(fusion_manifest)
            M._validate_admission_manifest(braided_manifest)
            M._validate_resolved_manifest(
                fusion_manifest, references, bytes_by_id, copy(documents))
            M._validate_resolved_manifest(
                braided_manifest, references, bytes_by_id, copy(documents))
            @test fusion_manifest["body"]["receipt_count"] == 1
            @test braided_manifest["body"]["receipt_count"] == 2
            @test length(braided_manifest["body"]["admission_edge_index"]) == 1
        end

        @test_throws M.Layer62ReplayRejected M._manifest_document(
            runtime, Any[
                by_key[("scalar_category", "F")],
                by_key[("a1_symmetry", "R")]])

        changed = deepcopy(by_key[("scalar_category", "R")])
        changed["body"]["fusion_admission_receipt"] =
            M._reference_for_document(
                by_key[("a1_symmetry", "F")], "receipt_id",
                M.ADMISSION_RECEIPT_SCHEMA)
        remint!(changed, "receipt_id", M._ADMISSION_RECEIPT_PREFIX,
                M._ADMISSION_RECEIPT_TAG)
        M._validate_admission_receipt(changed)
        @test_throws M.Layer62ReplayRejected begin
            M._validate_resolved_admission_receipt(
                changed, references, bytes_by_id, copy(documents))
        end
    end
end

println(
    "scalar_a1_release_independent_layer62_replay_test: exact 62-profile " *
    "projection, F/R admission joins, and zero-instance manifest boundary PASS")
