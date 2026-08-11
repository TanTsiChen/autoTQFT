#!/usr/bin/env julia
"""Portable and archive-backed controls for independent layer 80."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer80Replay.jl"))
using .ScalarA1ReleaseIndependentLayer80Replay
using Test

const M = ScalarA1ReleaseIndependentLayer80Replay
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
        "scalar_a1_release_independent_layer70_replay_v1_candidate.json")
    M.L70.validate_layer70_receipt(receipt)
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
    manifest, references, bytes_by_id, documents
end

function remint_release(document, schema)
    id_field, domain, namespace, _body_schema = M._DOCUMENT_PROFILES[schema]
    identity = M.CI.mint_identity(
        domain, namespace, deepcopy(document["canonical_identity"]["payload"]))
    Dict{String,Any}(
        "schema" => schema,
        id_field => identity["id"],
        "canonical_identity" => identity,
    )
end

@testset "native 80-profile registry is exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer80_registry(registry)
    native = deepcopy(registry)
    native["body"]["profiles"] = [
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] in M._LAYER80_SCHEMAS]
    native["registry_id"] = M.LAYER80_PROFILE_REGISTRY_ID
    M.validate_layer80_registry(native; allow_terminal_superset=false)
end

archive = joinpath(
    REPO, ".autotqft", "runs", "scalar-a1-direct-terminal-f9952-archive")
if isdir(archive)
    @testset "real layer-80 release-basis joins" begin
        _manifest, references, bytes_by_id, documents = load_archive(archive)
        M._validate_release_joins(
            predecessor_from_receipt(), references, bytes_by_id, documents)
        @test count(row -> row["schema"] == M.ROUTE_SCHEMA,
                    values(documents)) == 4
        @test count(row -> row["schema"] == M.ASSURANCE_SCHEMA,
                    values(documents)) == 4
        @test count(row -> row["schema"] == M.MEMBERSHIP_SCHEMA,
                    values(documents)) == 4

        routes = [row for row in values(documents)
                  if row["schema"] == M.ROUTE_SCHEMA]
        scalar_r = only(row for row in routes
                        if row["canonical_identity"]["payload"]["route"] ==
                           "scalar_category" &&
                           row["canonical_identity"]["payload"][
                               "category_level"] == "R")
        logical_ref = M._role_artifact(scalar_r, "logical_r_presentation")
        logical = M._resolved_document(
            references, bytes_by_id, documents, logical_ref,
            M.L49.R_LOGICAL_SCHEMA, "test logical R")
        spec_ref = M._role_artifact(scalar_r, "production_spec_v3")
        spec = documents[String(spec_ref["artifact_id"])]
        changed_spec = deepcopy(spec)
        first_key = first(sort(collect(keys(changed_spec["F"]))))
        changed_spec["F"][first_key] = Dict("rat" => Any[2, 1])
        @test_throws M.Layer80ReplayRejected M._validate_spec_against_logical(
            changed_spec, logical, "R")

        changed_route = deepcopy(scalar_r)
        changed_route["canonical_identity"]["payload"][
            "source_artifact_accounting_sha256"] = repeat("0", 64)
        changed_route = remint_release(changed_route, M.ROUTE_SCHEMA)
        @test_throws M.Layer80ReplayRejected M._validate_route(changed_route)

        membership = first(row for row in values(documents)
                           if row["schema"] == M.MEMBERSHIP_SCHEMA)
        changed_membership = deepcopy(membership)
        changed_membership["canonical_identity"]["payload"][
            "route_manifest"] = M._reference_for_document(
                scalar_r, M.ROUTE_SCHEMA)
        changed_membership = remint_release(
            changed_membership, M.MEMBERSHIP_SCHEMA)
        @test_throws M.Layer80ReplayRejected M._validate_membership(
            changed_membership)

        pair = only(row for row in values(documents)
                    if row["schema"] == M.PAIR_SCHEMA)
        changed_pair = deepcopy(pair)
        changed_pair["canonical_identity"]["payload"]["disposition"] =
            "DISTINCT"
        changed_pair["canonical_identity"]["payload"]["decision_basis"] =
            "unequal_complete_scalar_mathematical_category_identity"
        changed_pair = remint_release(changed_pair, M.PAIR_SCHEMA)
        @test_throws M.Layer80ReplayRejected M._validate_pair(changed_pair)

        scope = only(row for row in values(documents)
                     if row["schema"] == M.SCOPE_SCHEMA)
        changed_scope = deepcopy(scope)
        changed_scope["canonical_identity"]["payload"][
            "current_scope_established"] = true
        changed_scope = remint_release(changed_scope, M.SCOPE_SCHEMA)
        @test_throws M.Layer80ReplayRejected M._validate_scope(changed_scope)
    end
end

receipt_path = joinpath(
    PROTOTYPE,
    "scalar_a1_release_independent_layer80_replay_v1_candidate.json")
if isfile(receipt_path)
    @testset "persisted layer-80 receipt" begin
        receipt = load_candidate(
            "scalar_a1_release_independent_layer80_replay_v1_candidate.json")
        M.validate_layer80_receipt(receipt)
        @test receipt["body"]["layer_profile_count"] == 80
        @test receipt["body"]["layer_artifact_count"] == 1007
        @test receipt["body"]["layer_occurrence_count"] == 6173
        for field in (
                "assurance_qualification_established",
                "proposal_origin_support_established",
                "current_scope_established", "category_uniqueness_established",
                "scientific_authority")
            changed = deepcopy(receipt)
            changed["body"][field] = true
            changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
                IR.canonical_stream_bytes(
                    Any[M._RECEIPT_TAG, changed["body"]]))
            @test_throws M.Layer80ReplayRejected M.validate_layer80_receipt(
                changed)
        end
    end
end

println(
    "scalar_a1_release_independent_layer80_replay_test: exact release-basis " *
    "registries, route closures, pure memberships, assurance joins, pair, " *
    "and supplied-scope partition PASS")
