#!/usr/bin/env julia
"""Portable and archive-backed controls for independent layer 85."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer85Replay.jl"))
using .ScalarA1ReleaseIndependentLayer85Replay
using Test

const M = ScalarA1ReleaseIndependentLayer85Replay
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

function predecessor_from_receipt()
    receipt = load_candidate(
        "scalar_a1_release_independent_layer83_replay_v1_candidate.json")
    M.L83.validate_layer83_receipt(receipt)
    body = receipt["body"]
    occurrences = IR.DependencyOccurrence[
        IR.DependencyOccurrence(
            String(row["dependent_artifact_id"]), String(row["occurrence"]),
            String(row["role"]), String(row["dependency_artifact_id"]))
        for row in body["layer_dependency_occurrences"]
    ]
    (
        layer_artifact_ids=String.(body["layer_artifact_ids"]),
        layer_occurrences=occurrences,
    )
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
        IR._reference_matches_bytes(reference, raw, "test archived artifact")
        bytes_by_id[artifact_id] = raw
        if reference["artifact_schema"] in M._NEW_SCHEMAS
            document = IR.parse_exact_json_bytes(raw)
            M._validate_new_artifact(
                String(reference["artifact_schema"]), document,
                artifact_id, raw)
            IR._validate_embedded_reference_bindings(document, references)
            documents[artifact_id] = document
        end
    end
    registry = M.validate_layer85_registry(
        IR.parse_exact_json_bytes(
            bytes_by_id[M.TERMINAL_PROFILE_REGISTRY_ID]))
    manifest, references, bytes_by_id, documents, registry
end

function remint(document, schema)
    id_field, domain, namespace, _body_schema = M._DOCUMENT_PROFILES[schema]
    identity = M.CI.mint_identity(
        domain, namespace,
        deepcopy(document["canonical_identity"]["payload"]))
    Dict{String,Any}(
        "schema" => schema,
        id_field => identity["id"],
        "canonical_identity" => identity,
    )
end

@testset "native terminal 85-profile registry is exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer85_registry(registry)
    @test length(registry["body"]["profiles"]) == 85
    @test Set(row["artifact_schema"] for row in
              registry["body"]["profiles"]) == M._LAYER85_SCHEMAS
end

archive = joinpath(
    REPO, ".autotqft", "runs", "scalar-a1-direct-terminal-f9952-archive")
if isdir(archive)
    @testset "real layer-85 selected-proposal origin support" begin
        _manifest, references, bytes_by_id, documents, _registry =
            load_archive(archive)
        predecessor = predecessor_from_receipt()
        M._validate_origin_joins(
            predecessor, references, bytes_by_id, documents)

        supports = [row for row in values(documents)
                    if row["schema"] == M.MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA]
        partition = only(row for row in values(documents)
                         if row["schema"] == M.PARTITION_ORIGIN_SUPPORT_SCHEMA)

        construction = deepcopy(first(supports))
        construction["canonical_identity"]["payload"][
            "scientific_construction_claim_established"] = true
        construction = remint(
            construction, M.MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA)
        @test_throws M.Layer85ReplayRejected begin
            M._validate_membership_origin_support(construction)
        end

        replay_promoted = deepcopy(first(supports))
        replay_promoted["canonical_identity"]["payload"][
            "independent_projection_replay_established"] = true
        replay_promoted = remint(
            replay_promoted, M.MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA)
        @test_throws M.Layer85ReplayRejected begin
            M._validate_membership_origin_support(replay_promoted)
        end

        truncated = deepcopy(first(supports))
        empty!(truncated["canonical_identity"]["payload"][
            "selected_proposal_origins"])
        truncated["canonical_identity"]["payload"]["selected_origin_count"] = 0
        truncated["canonical_identity"]["payload"][
            "selected_origin_accounting_sha256"] = M._sha256(
                IR.canonical_stream_bytes(Any[]))
        truncated = remint(truncated, M.MEMBERSHIP_ORIGIN_SUPPORT_SCHEMA)
        @test_throws M.Layer85ReplayRejected begin
            M._validate_membership_origin_support(truncated)
        end

        released = deepcopy(partition)
        released["canonical_identity"]["payload"][
            "released_partition_origin_support_established"] = true
        released = remint(released, M.PARTITION_ORIGIN_SUPPORT_SCHEMA)
        @test_throws M.Layer85ReplayRejected begin
            M._validate_partition_origin_support(released)
        end

        missing = deepcopy(partition)
        pop!(missing["canonical_identity"]["payload"]["origin_support_rows"])
        rows = missing["canonical_identity"]["payload"]["origin_support_rows"]
        missing["canonical_identity"]["payload"]["membership_count"] = 3
        missing["canonical_identity"]["payload"]["assurance_count"] = 3
        missing["canonical_identity"]["payload"]["support_count"] = 3
        missing["canonical_identity"]["payload"][
            "support_accounting_sha256"] = M._sha256(
                IR.canonical_stream_bytes(rows))
        missing = remint(missing, M.PARTITION_ORIGIN_SUPPORT_SCHEMA)
        M._validate_partition_origin_support(missing)
        changed_documents = copy(documents)
        delete!(changed_documents, partition["origin_support_qualification_id"])
        changed_documents[missing["origin_support_qualification_id"]] = missing
        @test_throws M.Layer85ReplayRejected begin
            M._validate_origin_joins(
                predecessor, references, bytes_by_id, changed_documents)
        end
    end
end

receipt_path = joinpath(
    PROTOTYPE,
    "scalar_a1_release_independent_layer85_replay_v1_candidate.json")
if isfile(receipt_path)
    @testset "persisted layer-85 receipt" begin
        receipt = load_candidate(
            "scalar_a1_release_independent_layer85_replay_v1_candidate.json")
        M.validate_layer85_receipt(receipt)
        @test receipt["body"]["layer_profile_count"] == 85
        @test receipt["body"]["layer_artifact_count"] == 1015
        @test receipt["body"]["layer_occurrence_count"] == 6639
        for field in (
                "scientific_construction_claim_established",
                "released_origin_support_established",
                "repository_source_inventory_independently_reconstructed",
                "scientific_authority", "release_authority")
            changed = deepcopy(receipt)
            changed["body"][field] = true
            changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
                IR.canonical_stream_bytes(
                    Any[M._RECEIPT_TAG, changed["body"]]))
            @test_throws M.Layer85ReplayRejected begin
                M.validate_layer85_receipt(changed)
            end
        end
    end
end

println(
    "scalar_a1_release_independent_layer85_replay_test: complete selected-" *
    "proposal owner projection, exact F/R qualification obligations, " *
    "operational-only provenance, and no-release boundary PASS")
