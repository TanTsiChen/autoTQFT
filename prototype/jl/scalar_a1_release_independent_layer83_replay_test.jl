#!/usr/bin/env julia
"""Portable and archive-backed controls for independent layer 83."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer83Replay.jl"))
using .ScalarA1ReleaseIndependentLayer83Replay
using Test

const M = ScalarA1ReleaseIndependentLayer83Replay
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
        "scalar_a1_release_independent_layer80_replay_v1_candidate.json")
    M.L80.validate_layer80_receipt(receipt)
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
            documents[artifact_id] = document
        end
    end
    for document in values(documents)
        M._validate_embedded_bindings(
            document, String(document["schema"]), references)
    end
    registry = M.validate_layer83_registry(
        IR.parse_exact_json_bytes(bytes_by_id[M.TERMINAL_PROFILE_REGISTRY_ID]))
    manifest, references, bytes_by_id, documents, registry
end

function remint_qualification(document, schema)
    id_field, domain, namespace, _body_schema = M._DOCUMENT_PROFILES[schema]
    identity = M.CI.mint_identity(
        domain, namespace, deepcopy(document["canonical_identity"]["payload"]))
    Dict{String,Any}(
        "schema" => schema,
        id_field => identity["id"],
        "canonical_identity" => identity,
    )
end

function remint_runtime(document)
    changed = deepcopy(document)
    changed["runtime_id"] = M._runtime_content_id(changed["body"])
    changed
end

@testset "native 83-profile registry is exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer83_registry(registry)
    native = deepcopy(registry)
    native["body"]["profiles"] = [
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] in M._LAYER83_SCHEMAS]
    native["registry_id"] = M.LAYER83_PROFILE_REGISTRY_ID
    M.validate_layer83_registry(native; allow_terminal_superset=false)
end

archive = joinpath(
    REPO, ".autotqft", "runs", "scalar-a1-direct-terminal-f9952-archive")
if isdir(archive)
    @testset "real layer-83 candidate assurance coverage" begin
        _manifest, references, bytes_by_id, documents, registry =
            load_archive(archive)
        predecessor = predecessor_from_receipt()
        M._validate_qualification_joins(
            predecessor, references, bytes_by_id, documents, registry)

        runtime = only(row for row in values(documents)
                       if row["schema"] == M.RUNTIME_SCHEMA)
        pair = only(row for row in values(documents)
                    if row["schema"] == M.PAIR_QUALIFICATION_SCHEMA)
        partition = only(row for row in values(documents)
                         if row["schema"] ==
                            M.PARTITION_QUALIFICATION_SCHEMA)

        changed_runtime = deepcopy(runtime)
        changed_runtime["body"]["profile_component_binding"][
            "independent_source_reconstruction_complete"] = true
        changed_runtime = remint_runtime(changed_runtime)
        @test_throws M.Layer83ReplayRejected M._validate_runtime(changed_runtime)

        changed_pair = deepcopy(pair)
        changed_pair["canonical_identity"]["payload"][
            "fresh_release_assurance_consumed"] = true
        changed_pair = remint_qualification(
            changed_pair, M.PAIR_QUALIFICATION_SCHEMA)
        @test_throws M.Layer83ReplayRejected M._validate_pair_qualification(
            changed_pair)

        crossed_pair = deepcopy(pair)
        supports = crossed_pair["canonical_identity"]["payload"][
            "membership_assurance_supports"]
        supports[1]["membership"] = deepcopy(supports[2]["membership"])
        crossed_pair["canonical_identity"]["payload"][
            "support_accounting_sha256"] = M._sha256(
                IR.canonical_stream_bytes(supports))
        crossed_pair = remint_qualification(
            crossed_pair, M.PAIR_QUALIFICATION_SCHEMA)
        runtime_reference = M._artifact_reference(
            runtime["runtime_id"], M.RUNTIME_SCHEMA,
            IR.canonical_stream_bytes(runtime))
        @test_throws M.Layer83ReplayRejected M._validate_pair_join(
            crossed_pair, runtime_reference,
            references, bytes_by_id, documents)

        changed_partition = deepcopy(partition)
        changed_partition["canonical_identity"]["payload"][
            "released_partition_qualification_established"] = true
        changed_partition = remint_qualification(
            changed_partition, M.PARTITION_QUALIFICATION_SCHEMA)
        @test_throws M.Layer83ReplayRejected M._validate_partition_qualification(
            changed_partition)

        missing_pair = deepcopy(partition)
        empty!(missing_pair["canonical_identity"]["payload"][
            "pair_qualification_supports"])
        missing_pair["canonical_identity"]["payload"]["pair_proof_count"] = 0
        missing_pair["canonical_identity"]["payload"][
            "pair_support_accounting_sha256"] = M._sha256(
                IR.canonical_stream_bytes(Any[]))
        missing_pair = remint_qualification(
            missing_pair, M.PARTITION_QUALIFICATION_SCHEMA)
        @test_throws M.Layer83ReplayRejected M._validate_partition_join(
            missing_pair, runtime_reference,
            references, bytes_by_id, documents)
    end
end

receipt_path = joinpath(
    PROTOTYPE,
    "scalar_a1_release_independent_layer83_replay_v1_candidate.json")
if isfile(receipt_path)
    @testset "persisted layer-83 receipt" begin
        receipt = load_candidate(
            "scalar_a1_release_independent_layer83_replay_v1_candidate.json")
        M.validate_layer83_receipt(receipt)
        @test receipt["body"]["layer_profile_count"] == 83
        @test receipt["body"]["layer_artifact_count"] == 1010
        @test receipt["body"]["layer_occurrence_count"] == 6579
        for field in (
                "repository_source_inventory_independently_reconstructed",
                "fresh_release_assurance_consumed",
                "released_assurance_qualification_established",
                "proposal_origin_support_established",
                "complete_terminal_profile_replay", "scientific_authority")
            changed = deepcopy(receipt)
            changed["body"][field] = true
            changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
                IR.canonical_stream_bytes(
                    Any[M._RECEIPT_TAG, changed["body"]]))
            @test_throws M.Layer83ReplayRejected M.validate_layer83_receipt(
                changed)
        end
    end
end

println(
    "scalar_a1_release_independent_layer83_replay_test: exact Runtime " *
    "selected-source surface, candidate pair/partition assurance coverage, " *
    "and no-release boundary PASS")
