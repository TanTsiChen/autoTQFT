#!/usr/bin/env julia
"""Focused exact-current controls for the additive Layer58 join adapter."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrent88Replay.jl"))
using .ScalarA1ReleaseIndependentCurrent88Replay
using Test

const C = ScalarA1ReleaseIndependentCurrent88Replay
const IR = C.IR
const L49 = C.L49
const L58 = C.L58
const ARCHIVE = joinpath(
    @__DIR__, "..", "..", ".autotqft", "runs",
    "scalar-a1-current-terminal-20260815")
const MANIFEST_ID =
    "closed-artifact-closure-manifest-sha256-" *
    "1cfea2a3576af8517a96a97bc89d5783953b06e8e8e39754c410a57124ef90be"

function _load_current_state()
    manifest_path = joinpath(
        ARCHIVE, "roots",
        IR.archive_address_filename("manifest", MANIFEST_ID, ".json"))
    manifest = IR.validate_closure_manifest(
        IR.parse_exact_json_bytes(read(manifest_path)))
    references = Dict(
        String(reference["artifact_id"]) => reference
        for reference in manifest["body"]["artifact_index"])
    bytes_by_id = Dict{String,Vector{UInt8}}()
    for artifact_id in keys(references)
        bytes_by_id[artifact_id] = read(joinpath(
            ARCHIVE, "objects",
            IR.archive_address_filename("artifact", artifact_id, ".bin")))
    end
    registry_id = String(manifest["body"]["profile_registry"]["artifact_id"])
    terminal_registry = C.validate_current88_registry(
        IR.parse_exact_json_bytes(bytes_by_id[registry_id]))
    documents = Dict{String,Any}()
    for artifact_id in sort(collect(keys(references)))
        reference = references[artifact_id]
        schema = String(reference["artifact_schema"])
        document, _occurrences = C._validate_profile_artifact(
            schema, reference, bytes_by_id[artifact_id], artifact_id,
            terminal_registry)
        documents[artifact_id] = document
    end
    references, bytes_by_id, documents, terminal_registry
end

function _only_document(documents, schema)
    only(document for document in values(documents)
         if document isa AbstractDict &&
            get(document, "schema", nothing) == schema)
end

function _remint!(document, id_field, prefix, tag)
    document[id_field] = L49._document_id(prefix, tag, document["body"])
    document
end

function _install_document!(
        references, bytes_by_id, documents, document, id_field, schema)
    raw = IR.canonical_stream_bytes(document)
    artifact_id = String(document[id_field])
    reference = L49._artifact_reference(artifact_id, schema, raw)
    references[artifact_id] = reference
    bytes_by_id[artifact_id] = raw
    documents[artifact_id] = document
    reference
end

@testset "current Layer58 join preserves exact current native closure" begin
    isdir(ARCHIVE) || error("focused current terminal archive is absent")
    references, bytes_by_id, documents, terminal_registry =
        _load_current_state()

    @test C._validate_current_layer58_joins(
        references, bytes_by_id, documents, terminal_registry) === nothing

    native = _only_document(documents, L58.RUNTIME_SCHEMA)
    native_spec = C._CURRENT_CONTROL_RUNTIME_SPECS[L58.RUNTIME_SCHEMA]
    historical_registry_remint = deepcopy(native)
    historical_registry_remint["body"]["profile_registry"]["registry_id"] =
        L58.LAYER58_PROFILE_REGISTRY_ID
    _remint!(
        historical_registry_remint, "runtime_id", native_spec.prefix,
        native_spec.tag)
    @test L49._content_addressed_body(
        historical_registry_remint, L58.RUNTIME_SCHEMA, "runtime_id",
        native_spec.prefix, native_spec.tag, native_spec.fields) ==
        historical_registry_remint["body"]
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(
            historical_registry_remint, terminal_registry)
    end

    historical_references = copy(references)
    historical_bytes = copy(bytes_by_id)
    historical_documents = copy(documents)
    historical_runtime_reference = _install_document!(
        historical_references, historical_bytes, historical_documents,
        historical_registry_remint, "runtime_id", L58.RUNTIME_SCHEMA)
    support = first(document for document in values(documents)
                    if document isa AbstractDict &&
                       get(document, "schema", nothing) ==
                        L58.N_SUPPORT_SCHEMA)
    changed_runtime_support = deepcopy(support)
    changed_runtime_support["body"]["runtime_contract"] =
        historical_runtime_reference
    _remint!(
        changed_runtime_support, "n_support_id", L58._N_SUPPORT_PREFIX,
        L58._N_SUPPORT_TAG)
    @test L58._validate_n_support(changed_runtime_support) ==
        changed_runtime_support
    _install_document!(
        historical_references, historical_bytes, historical_documents,
        changed_runtime_support, "n_support_id", L58.N_SUPPORT_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_n_support(
            changed_runtime_support, historical_references, historical_bytes,
            historical_documents, Dict{String,Any}(), terminal_registry)
    end

    supports = Any[document for document in values(documents)
                   if document isa AbstractDict &&
                      get(document, "schema", nothing) == L58.N_SUPPORT_SCHEMA]
    @test length(supports) == 2
    first_support, second_support = supports
    @test first_support["body"]["subject_record"] !=
        second_support["body"]["subject_record"]
    changed_subject_support = deepcopy(first_support)
    changed_subject_support["body"]["subject_record"] = deepcopy(
        second_support["body"]["subject_record"])
    _remint!(
        changed_subject_support, "n_support_id", L58._N_SUPPORT_PREFIX,
        L58._N_SUPPORT_TAG)
    @test L58._validate_n_support(changed_subject_support) ==
        changed_subject_support
    changed_references = copy(references)
    changed_bytes = copy(bytes_by_id)
    changed_documents = copy(documents)
    _install_document!(
        changed_references, changed_bytes, changed_documents,
        changed_subject_support, "n_support_id", L58.N_SUPPORT_SCHEMA)
    @test_throws C.L58.Layer58ReplayRejected begin
        C._validate_current_resolved_n_support(
            changed_subject_support, changed_references, changed_bytes,
            changed_documents, Dict{String,Any}(), terminal_registry)
    end

    changed_reference_index = copy(references)
    changed_native_reference = deepcopy(references[native_spec.runtime_id])
    changed_native_reference["sha256"] = repeat("0", 64)
    changed_reference_index[native_spec.runtime_id] = changed_native_reference
    @test_throws C.Current88ReplayRejected begin
        C._current_layer49_runtime_instance!(
            Dict{String,Any}(), L58.RUNTIME_SCHEMA,
            changed_reference_index, bytes_by_id, documents,
            terminal_registry)
    end

    changed_runtime_bytes = copy(bytes_by_id)
    changed_runtime_bytes[native_spec.runtime_id] = vcat(
        changed_runtime_bytes[native_spec.runtime_id], UInt8[0x20])
    @test_throws C.Current88ReplayRejected begin
        C._current_layer49_runtime_instance!(
            Dict{String,Any}(), L58.RUNTIME_SCHEMA, references,
            changed_runtime_bytes, documents, terminal_registry)
    end

    changed_predecessor = deepcopy(native)
    changed_predecessor["body"][native_spec.base_field]["artifact_id"] =
        "atlas-c6-assurance-runtime-sha256-" * repeat("2", 64)
    _remint!(
        changed_predecessor, "runtime_id", native_spec.prefix,
        native_spec.tag)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(
            changed_predecessor, terminal_registry)
    end
end

println(
    "scalar_a1_release_current_layer58_join_adapter_test: exact current " *
    "native closure and fail-closed legal-remint, cross-subject, raw, " *
    "reference, and predecessor controls passed")
