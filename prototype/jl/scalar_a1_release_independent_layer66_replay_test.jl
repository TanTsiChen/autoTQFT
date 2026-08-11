#!/usr/bin/env julia
"""Portable and archive-backed controls for independent layer 66."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer66Replay.jl"))
using .ScalarA1ReleaseIndependentLayer66Replay
using Test

const M = ScalarA1ReleaseIndependentLayer66Replay
const IR = M.IR
const CI = M.CI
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

@testset "persisted layer-66 receipt is the exact terminal projection" begin
    receipt = load_candidate(
        "scalar_a1_release_independent_layer66_replay_v1_candidate.json")
    M.validate_layer66_receipt(receipt)
    @test receipt["receipt_id"] ==
        "scalar-a1-release-independent-layer66-replay-sha256-" *
        "4a964ef858e184a7360a081b9e5a6515eeddf921bfb26fd9317d08de2604aee0"
    body = receipt["body"]
    @test body["layer_profile_count"] == 66
    @test body["layer_artifact_count"] == 973
    @test body["layer_occurrence_count"] == 2552
    @test body["candidate_category_identity_membership_replayed"] === true
    @test body["sp2_identity_reconstruction_replayed"] === true
    @test body["r_to_f_identity_projection_replayed"] === true
    @test body["category_algebra_recomputed"] === false
    @test body["category_uniqueness_established"] === false
    @test body["category_identity_authority"] === false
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
            "category_uniqueness_established")
        changed = deepcopy(receipt)
        changed["body"][field] = true
        changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
            IR.canonical_stream_bytes(Any[M._RECEIPT_TAG, changed["body"]]))
        @test_throws M.Layer66ReplayRejected M.validate_layer66_receipt(changed)
    end
end

@testset "native 66-profile registry is exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer66_registry(registry)
    native = deepcopy(registry)
    native["body"]["profiles"] = [
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] in M._LAYER66_SCHEMAS]
    native["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, native["body"])
    @test native["registry_id"] == M.LAYER66_PROFILE_REGISTRY_ID
    M.validate_layer66_registry(native; allow_terminal_superset=false)
    changed = deepcopy(native)
    descriptor = only(row for row in changed["body"]["profiles"]
                      if row["artifact_schema"] == M.ASSURANCE_SCHEMA)
    descriptor["dependency_extraction_profile"] = "caller-selected@v1"
    changed["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, changed["body"])
    @test_throws M.Layer66ReplayRejected M.validate_layer66_registry(
        changed; allow_terminal_superset=false)
end

archive = joinpath(
    REPO, ".autotqft", "runs", "scalar-a1-direct-terminal-f9952-archive")
if isdir(archive)
    @testset "real memberships and exact SP2/F-parent mutations" begin
        result = M.replay_terminal_layer66(archive)
        @test (result.layer_artifact_count, result.layer_occurrence_count) ==
            (973, 2552)
        @test result.candidate_category_identity_membership_replayed
        @test result.sp2_identity_reconstruction_replayed
        @test result.r_to_f_identity_projection_replayed
        @test !result.category_algebra_recomputed
        @test !result.category_uniqueness_established
        @test !result.scientific_authority

        _references, _bytes_by_id, documents = load_archive(archive)
        runtime = only(document for document in values(documents)
                       if document["schema"] == M.RUNTIME_SCHEMA)
        receipts = [document for document in values(documents)
                    if document["schema"] == M.MEMBERSHIP_RECEIPT_SCHEMA]
        manifests = [document for document in values(documents)
                     if document["schema"] == M.MEMBERSHIP_MANIFEST_SCHEMA]
        by_key = Dict(
            (String(document["body"]["route"]),
             String(document["body"]["level"])) => document
            for document in receipts)
        manifest_by_key = Dict(
            (String(document["body"]["route"]),
             Int(document["body"]["membership_count"])) => document
            for document in manifests)
        @test length(by_key) == 4
        @test length(manifest_by_key) == 4
        for route in ("scalar_category", "a1_symmetry")
            fusion = by_key[(route, "F")]
            braided = by_key[(route, "R")]
            @test M._membership_manifest_document(
                runtime, Any[fusion]) == manifest_by_key[(route, 1)]
            @test M._membership_manifest_document(
                runtime, Any[fusion, braided]) == manifest_by_key[(route, 2)]
            @test M._expected_f_parent_identity(
                braided["body"]["category_identity"]) ==
                fusion["body"]["category_identity"]
        end

        @test_throws M.Layer66ReplayRejected M._membership_manifest_document(
            runtime, Any[
                by_key[("scalar_category", "F")],
                by_key[("a1_symmetry", "R")]])

        changed_r = deepcopy(by_key[("scalar_category", "R")])
        changed_r["body"]["fusion_membership_receipt"] =
            M._reference_for_document(
                by_key[("a1_symmetry", "F")], "receipt_id",
                M.MEMBERSHIP_RECEIPT_SCHEMA)
        remint!(changed_r, "receipt_id", M._MEMBERSHIP_RECEIPT_PREFIX,
                M._MEMBERSHIP_RECEIPT_TAG)
        M._validate_membership_receipt(changed_r)
        @test_throws M.Layer66ReplayRejected M._membership_manifest_document(
            runtime, Any[by_key[("scalar_category", "F")], changed_r])

        changed_manifest = deepcopy(
            manifest_by_key[("scalar_category", 2)])
        changed_identity = changed_manifest["body"]["memberships"][2][
            "category_identity"]
        changed_identity["payload"]["canonical_f_orbit_signature"] =
            changed_identity["payload"]["canonical_joint_fr_orbit_signature"]
        changed_identity = CI.mint_identity(
            M.L37._SPINE_DOMAINS["R"], "SP", changed_identity["payload"])
        M._validate_category_identity(changed_identity, "R")
        changed_manifest["body"]["memberships"][2]["category_identity"] =
            changed_identity
        changed_manifest["body"]["membership_accounting_sha256"] = M._sha256(
            IR.canonical_stream_bytes(
                changed_manifest["body"]["memberships"]))
        remint!(changed_manifest, "manifest_id",
                M._MEMBERSHIP_MANIFEST_PREFIX, M._MEMBERSHIP_MANIFEST_TAG)
        @test_throws M.Layer66ReplayRejected begin
            M._validate_membership_manifest(changed_manifest)
        end
    end
end

println(
    "scalar_a1_release_independent_layer66_replay_test: exact 66-profile " *
    "projection, candidate SP2 membership, and R-to-F identity controls PASS")
