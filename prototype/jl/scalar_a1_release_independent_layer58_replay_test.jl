#!/usr/bin/env julia
"""Portable and archive-backed controls for independent layer 58."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer58Replay.jl"))
using .ScalarA1ReleaseIndependentLayer58Replay
using Test

const M = ScalarA1ReleaseIndependentLayer58Replay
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

function logical_n_fixture()
    K = M.L49
    payload = Dict{String,Any}(
        "schema" => K.N_LOGICAL_SCHEMA,
        "artifact_profile" => K._N_ARTIFACT_PROFILE,
        "basis_labels" => Any["0", "1"],
        "unit_label" => "0",
        "dual_labels" => Any["0", "1"],
        "coordinate_order" => K._N_COORDINATE_ORDER,
        "fusion_convention" => K._N_FUSION_CONVENTION,
        "value_language" => K._N_VALUE_LANGUAGE,
        "coefficients" => Any[1, 0, 0, 1, 0, 1, 1, 0],
    )
    CI.mint_identity(K._N_DOMAIN, "LP", payload)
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

@testset "persisted layer-58 receipt is the exact terminal projection" begin
    receipt = load_candidate(
        "scalar_a1_release_independent_layer58_replay_v1_candidate.json")
    M.validate_layer58_receipt(receipt)
    @test receipt["receipt_id"] ==
        "scalar-a1-release-independent-layer58-replay-sha256-" *
        "f7d7fa4eff5fde19baf031598441420b0df061b4fd0e02961bd46578b6306d6e"
    body = receipt["body"]
    @test body["layer_profile_count"] == 58
    @test body["layer_artifact_count"] == 951
    @test body["layer_occurrence_count"] == 1905
    @test body["n_based_ring_mathematics_recomputed"] === true
    @test body["canonical_based_ring_recomputed"] === true
    @test body["complete_aut_n_action_recomputed"] === true
    @test body["e3_certificate_replayed"] === false
    @test body["f_r_category_algebra_recomputed"] === false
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
            "scientific_authority", "e3_certificate_replayed",
            "f_r_category_algebra_recomputed")
        changed = deepcopy(receipt)
        changed["body"][field] = true
        changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
            IR.canonical_stream_bytes(Any[M._RECEIPT_TAG, changed["body"]]))
        @test_throws M.Layer58ReplayRejected M.validate_layer58_receipt(changed)
    end
end

@testset "native 58-profile registry is exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer58_registry(registry)
    native = deepcopy(registry)
    native["body"]["profiles"] = [
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] in M._LAYER58_SCHEMAS]
    native["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, native["body"])
    @test native["registry_id"] == M.LAYER58_PROFILE_REGISTRY_ID
    M.validate_layer58_registry(native; allow_terminal_superset=false)
    changed = deepcopy(native)
    changed["body"]["profiles"][end]["dependency_extraction_profile"] =
        "caller-selected@v1"
    changed["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, changed["body"])
    @test_throws M.Layer58ReplayRejected M.validate_layer58_registry(
        changed; allow_terminal_superset=false)
end

@testset "exact based-ring mathematics rejects a broken unit" begin
    logical_n = logical_n_fixture()
    M._validate_n_mathematics(logical_n)
    canonical = M._canonical_from_n(logical_n)
    @test canonical["rank"] == 2
    @test canonical["automorphism_order"] == 1

    broken = deepcopy(logical_n)
    broken["payload"]["coefficients"][4] = 0
    broken = CI.mint_identity(
        M.L49._N_DOMAIN, "LP", broken["payload"])
    @test_throws M.Layer58ReplayRejected M._validate_n_mathematics(broken)
end

archive = joinpath(
    REPO, ".autotqft", "runs", "scalar-a1-direct-terminal-f9952-archive")
if isdir(archive)
    @testset "real archive and resolved mutations" begin
        result = M.replay_terminal_layer58(archive)
        @test (result.layer_artifact_count, result.layer_occurrence_count) ==
            (951, 1905)
        @test result.n_based_ring_mathematics_recomputed
        @test result.canonical_based_ring_recomputed
        @test result.complete_aut_n_action_recomputed
        @test !result.e3_certificate_replayed
        @test !result.f_r_category_algebra_recomputed

        references, bytes_by_id, documents = load_archive(archive)
        relations = [document for document in values(documents)
                     if get(document, "schema", nothing) ==
                        M.RELATION_RECORD_SCHEMA]
        @test length(relations) == 2
        relation = M._validate_relation_record(first(relations))
        context = relation["equivalence_context"]
        partial_context = deepcopy(context)
        pop!(partial_context["payload"][
            "canonical_label_image_permutations"])
        partial_context = CI.mint_identity(
            M._CONTEXT_DOMAIN, "EC", partial_context["payload"])
        @test_throws M.Layer58ReplayRejected M._validate_equivalence_context(
            partial_context, relation["runtime_components"])

        validations = [document for document in values(documents)
                       if get(document, "schema", nothing) ==
                          M.CLAIM_VALIDATION_SCHEMA]
        scalar_f = only(document for document in validations
                        if document["body"]["route"] == "scalar_category" &&
                           document["body"]["level"] == "F")
        symmetry_f = only(document for document in validations
                          if document["body"]["route"] == "a1_symmetry" &&
                             document["body"]["level"] == "F")
        changed = deepcopy(scalar_f)
        changed["body"]["native_n_support"] =
            deepcopy(symmetry_f["body"]["native_n_support"])
        remint!(changed, "claim_validation_id",
                M._CLAIM_VALIDATION_PREFIX, M._CLAIM_VALIDATION_TAG)
        M._validate_claim_validation(changed)
        raw = IR.canonical_stream_bytes(changed)
        reference = M._artifact_reference(
            changed["claim_validation_id"], M.CLAIM_VALIDATION_SCHEMA, raw)
        changed_references = copy(references)
        changed_bytes = copy(bytes_by_id)
        changed_documents = copy(documents)
        changed_references[changed["claim_validation_id"]] = reference
        changed_bytes[changed["claim_validation_id"]] = raw
        changed_documents[changed["claim_validation_id"]] = changed
        @test_throws M.Layer58ReplayRejected begin
            M._validate_resolved_claim_validation(
                changed, changed_references, changed_bytes,
                changed_documents)
        end
    end
end

println(
    "scalar_a1_release_independent_layer58_replay_test: exact 58-profile " *
    "projection and scientific-boundary controls PASS")
