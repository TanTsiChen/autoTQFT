#!/usr/bin/env julia
"""Portable and archive-backed controls for independent layer 49."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer49Replay.jl"))
using .ScalarA1ReleaseIndependentLayer49Replay
using Test

const M = ScalarA1ReleaseIndependentLayer49Replay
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
    payload = Dict{String,Any}(
        "schema" => M.N_LOGICAL_SCHEMA,
        "artifact_profile" => M._N_ARTIFACT_PROFILE,
        "basis_labels" => Any["0", "1"],
        "unit_label" => "0",
        "dual_labels" => Any["0", "1"],
        "coordinate_order" => M._N_COORDINATE_ORDER,
        "fusion_convention" => M._N_FUSION_CONVENTION,
        "value_language" => M._N_VALUE_LANGUAGE,
        "coefficients" => Any[1, 0, 0, 1, 0, 1, 1, 0],
    )
    CI.mint_identity(M._N_DOMAIN, "LP", payload)
end

function f_entry(key, value)
    a, b, c, d, e, alpha, beta, f, gamma, delta = key
    Dict{String,Any}(
        "a" => a, "b" => b, "c" => c, "d" => d,
        "e" => e, "f" => f, "alpha" => alpha, "beta" => beta,
        "gamma" => gamma, "delta" => delta, "value" => value)
end

function logical_f_fixture(n_identity)
    universe = M._f_coordinate_universe(n_identity)
    unit = n_identity["payload"]["unit_label"]
    coordinates = Any[]
    nonunit = 0
    for key in universe
        fixed = M._f_strict_unit_value(key, unit)
        value = if fixed === nothing
            nonunit += 1
            Dict{String,Any}("rat" => Any[-1, 1])
        else
            Dict{String,Any}("rat" => Any[fixed, 1])
        end
        push!(coordinates, f_entry(key, value))
    end
    payload = Dict{String,Any}(
        "schema" => M.F_LOGICAL_SCHEMA,
        "artifact_profile" => M._F_ARTIFACT_PROFILE,
        "n_logical_presentation" => deepcopy(n_identity),
        "basis_labels" => deepcopy(n_identity["payload"]["basis_labels"]),
        "unit_label" => n_identity["payload"]["unit_label"],
        "dual_labels" => deepcopy(n_identity["payload"]["dual_labels"]),
        "indexing_profile" => M._F_INDEXING_PROFILE,
        "fusion_space_basis_profile" => M._FUSION_SPACE_BASIS,
        "fusion_space_bases" => M._fusion_space_bases(n_identity),
        "source_path_order" => M._F_SOURCE_PATH_ORDER,
        "target_path_order" => M._F_TARGET_PATH_ORDER,
        "associator_direction" => M._F_ASSOCIATOR_DIRECTION,
        "unit_reconstruction" => M._F_UNIT_RECONSTRUCTION,
        "duality_rigidity_convention" => M._F_DUALITY_RIGIDITY,
        "gauge_action" => M._F_GAUGE_ACTION,
        "value_language" => M._EXACT_VALUE_LANGUAGE,
        "coordinate_order" => M._F_COORDINATE_ORDER,
        "independent_nonunit_coordinate_count" => nonunit,
        "coordinates" => coordinates,
    )
    CI.mint_identity(M._F_DOMAIN, "LP", payload)
end

function r_entry(key, value)
    a, b, c, source_row, target_column = key
    Dict{String,Any}(
        "a" => a, "b" => b, "c" => c,
        "source_row" => source_row, "target_column" => target_column,
        "value" => value)
end

function logical_r_fixture(f_identity)
    universe = M._r_coordinate_universe(f_identity)
    n_identity = f_identity["payload"]["n_logical_presentation"]
    unit = n_identity["payload"]["unit_label"]
    coordinates = Any[]
    nonunit = 0
    for key in universe
        fixed = M._r_strict_unit_value(key, unit)
        value = if fixed === nothing
            nonunit += 1
            Dict{String,Any}("rat" => Any[1, 1])
        else
            Dict{String,Any}("rat" => Any[fixed, 1])
        end
        push!(coordinates, r_entry(key, value))
    end
    payload = Dict{String,Any}(
        "schema" => M.R_LOGICAL_SCHEMA,
        "artifact_profile" => M._R_ARTIFACT_PROFILE,
        "f_logical_presentation" => deepcopy(f_identity),
        "basis_labels" => deepcopy(n_identity["payload"]["basis_labels"]),
        "unit_label" => unit,
        "dual_labels" => deepcopy(n_identity["payload"]["dual_labels"]),
        "indexing_profile" => M._F_INDEXING_PROFILE,
        "fusion_space_basis_profile" => M._FUSION_SPACE_BASIS,
        "fusion_space_bases" => M._fusion_space_bases(n_identity),
        "source_basis_profile" => M._R_SOURCE_BASIS,
        "target_basis_profile" => M._R_TARGET_BASIS,
        "braiding_direction" => M._R_BRAIDING_DIRECTION,
        "unit_reconstruction" => M._R_UNIT_RECONSTRUCTION,
        "gauge_action" => M._R_GAUGE_ACTION,
        "value_language" => M._EXACT_VALUE_LANGUAGE,
        "coordinate_order" => M._R_COORDINATE_ORDER,
        "braiding_blocks" => M._braiding_blocks(f_identity),
        "independent_nonunit_coordinate_count" => nonunit,
        "coordinates" => coordinates,
    )
    CI.mint_identity(M._R_DOMAIN, "LP", payload)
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
        if reference["artifact_schema"] in M._NEW_SCHEMAS ||
                reference["artifact_schema"] in M.L37._OVERLAY_SCHEMAS
            documents[artifact_id] = IR.parse_exact_json_bytes(raw)
        end
    end
    references, bytes_by_id, documents
end

@testset "persisted layer-49 receipt is the exact terminal projection" begin
    receipt = load_candidate(
        "scalar_a1_release_independent_layer49_replay_v1_candidate.json")
    M.validate_layer49_receipt(receipt)
    @test receipt["receipt_id"] ==
        "scalar-a1-release-independent-layer49-replay-sha256-" *
        "4b5ad2166860779530c9b4aa78bbdeb20f07765ad7a2d8a844a8fd45351c71b2"
    body = receipt["body"]
    @test body["layer_profile_count"] == 49
    @test body["layer_artifact_count"] == 928
    @test body["layer_occurrence_count"] == 1557
    @test body["historical_c6_transport_requires_multiplicity_free"] === true
    @test body["general_multiplicity_c6_profile_validated"] === false
    @test body["c6_mathematical_kernel_recomputed"] === false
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
            "scientific_authority", "c6_mathematical_kernel_recomputed",
            "general_multiplicity_c6_profile_validated")
        changed = deepcopy(receipt)
        changed["body"][field] = true
        changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
            IR.canonical_stream_bytes(Any[M._RECEIPT_TAG, changed["body"]]))
        @test_throws M.Layer49ReplayRejected M.validate_layer49_receipt(changed)
    end
end

@testset "native 49-profile registry is exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer49_registry(registry)
    native = deepcopy(registry)
    native["body"]["profiles"] = [
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] in M._LAYER49_SCHEMAS]
    native["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, native["body"])
    @test native["registry_id"] == M.LAYER49_PROFILE_REGISTRY_ID
    M.validate_layer49_registry(native; allow_terminal_superset=false)
    changed = deepcopy(native)
    changed["body"]["profiles"][end]["dependency_extraction_profile"] =
        "caller-selected@v1"
    changed["registry_id"] = IR._REGISTRY_PREFIX * IR._document_digest(
        IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA, changed["body"])
    @test_throws M.Layer49ReplayRejected M.validate_layer49_registry(
        changed; allow_terminal_superset=false)
end

@testset "complete N/F/R coordinates and transports reject mutation" begin
    logical_n = logical_n_fixture()
    logical_f = logical_f_fixture(logical_n)
    logical_r = logical_r_fixture(logical_f)
    M._validate_n_logical(logical_n)
    M._validate_f_logical(logical_f)
    M._validate_r_logical(logical_r)
    @test length(logical_f["payload"]["coordinates"]) == 8
    @test length(logical_r["payload"]["coordinates"]) == 4

    f_transport = M._f_transport(logical_f)
    f_raw = IR.canonical_stream_bytes(f_transport)
    f_id = "cr1-independent-c6-f-transport-sha256-" * M._sha256(f_raw)
    M._validate_transport(f_transport, "F", f_id, f_raw)
    r_transport = M._r_transport(logical_r, logical_f)
    r_raw = IR.canonical_stream_bytes(r_transport)
    r_id = "cr1-independent-c6-r-transport-sha256-" * M._sha256(r_raw)
    M._validate_transport(r_transport, "R", r_id, r_raw)

    incomplete = deepcopy(logical_f)
    pop!(incomplete["payload"]["coordinates"])
    incomplete = CI.mint_identity(M._F_DOMAIN, "LP", incomplete["payload"])
    @test_throws M.Layer49ReplayRejected M._validate_f_logical(incomplete)

    wrong_unit = deepcopy(logical_f)
    wrong_unit["payload"]["coordinates"][1]["value"] =
        Dict{String,Any}("rat" => Any[0, 1])
    wrong_unit = CI.mint_identity(M._F_DOMAIN, "LP", wrong_unit["payload"])
    @test_throws M.Layer49ReplayRejected M._validate_f_logical(wrong_unit)

    changed_transport = deepcopy(f_transport)
    key = first(keys(changed_transport["F"]))
    changed_transport["F"][key] = Dict{String,Any}("rat" => Any[1, 1])
    changed_raw = IR.canonical_stream_bytes(changed_transport)
    changed_id = "cr1-independent-c6-f-transport-sha256-" *
        M._sha256(changed_raw)
    M._validate_transport(changed_transport, "F", changed_id, changed_raw)
    @test changed_transport != M._f_transport(logical_f)
end

archive = joinpath(
    REPO, ".autotqft", "runs", "scalar-a1-direct-terminal-f9952-archive")
if isdir(archive)
    @testset "real archive joins reject reminted cross-lane substitutions" begin
        result = M.replay_terminal_layer49(archive)
        @test (result.layer_artifact_count, result.layer_occurrence_count) ==
            (928, 1557)
        references, bytes_by_id, documents = load_archive(archive)
        wrappers = [document for document in values(documents)
                    if get(document, "schema", nothing) == M.WRAPPER_SCHEMA]
        assurances = [document for document in values(documents)
                      if get(document, "schema", nothing) == M.ASSURANCE_SCHEMA]
        @test length(wrappers) == 4
        @test length(assurances) == 4

        wrapper = only(document for document in wrappers
                       if document["body"]["route"] == "scalar_category" &&
                          document["body"]["level"] == "F")
        alternate = only(document for document in wrappers
                         if document["body"]["route"] == "a1_symmetry" &&
                            document["body"]["level"] == "F")
        changed_wrapper = deepcopy(wrapper)
        changed_wrapper["body"]["adapter_records"][1]["record"] =
            deepcopy(alternate["body"]["adapter_records"][1]["record"])
        remint!(changed_wrapper, "c6_receipt_id",
                M._WRAPPER_PREFIX, M._WRAPPER_TAG)
        M._validate_wrapper(changed_wrapper)
        changed_wrapper_raw = IR.canonical_stream_bytes(changed_wrapper)
        changed_wrapper_reference = M._artifact_reference(
            changed_wrapper["c6_receipt_id"], M.WRAPPER_SCHEMA,
            changed_wrapper_raw)
        wrapper_references = copy(references)
        wrapper_bytes = copy(bytes_by_id)
        wrapper_documents = copy(documents)
        wrapper_references[changed_wrapper["c6_receipt_id"]] =
            changed_wrapper_reference
        wrapper_bytes[changed_wrapper["c6_receipt_id"]] = changed_wrapper_raw
        wrapper_documents[changed_wrapper["c6_receipt_id"]] = changed_wrapper
        @test_throws M.Layer49ReplayRejected M._validate_resolved_wrapper(
            changed_wrapper, wrapper_references, wrapper_bytes,
            wrapper_documents)

        assurance = only(document for document in assurances
                         if document["body"]["route"] == "scalar_category" &&
                            document["body"]["level"] == "F")
        other = only(document for document in assurances
                     if document["body"]["route"] == "a1_symmetry" &&
                        document["body"]["level"] == "F")
        changed_assurance = deepcopy(assurance)
        changed_assurance["body"]["primary_support"] =
            deepcopy(other["body"]["primary_support"])
        remint!(changed_assurance, "assurance_id",
                M._ASSURANCE_PREFIX, M._ASSURANCE_TAG)
        M._validate_assurance(changed_assurance)
        changed_assurance_raw = IR.canonical_stream_bytes(changed_assurance)
        changed_assurance_reference = M._artifact_reference(
            changed_assurance["assurance_id"], M.ASSURANCE_SCHEMA,
            changed_assurance_raw)
        assurance_references = copy(references)
        assurance_bytes = copy(bytes_by_id)
        assurance_documents = copy(documents)
        assurance_references[changed_assurance["assurance_id"]] =
            changed_assurance_reference
        assurance_bytes[changed_assurance["assurance_id"]] =
            changed_assurance_raw
        assurance_documents[changed_assurance["assurance_id"]] =
            changed_assurance
        @test_throws M.Layer49ReplayRejected M._validate_resolved_assurance(
            changed_assurance, assurance_references, assurance_bytes,
            assurance_documents)
    end
end

println(
    "scalar_a1_release_independent_layer49_replay_test: exact 49-profile " *
    "projection, complete logical coordinates, deterministic transports, " *
    "resolved C6/assurance joins, mutation rejection, and no-authority PASS")
