#!/usr/bin/env julia
"""Focused exact-current controls for the additive Layer62 join adapter."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrent88Replay.jl"))
using .ScalarA1ReleaseIndependentCurrent88Replay
using Test

const C = ScalarA1ReleaseIndependentCurrent88Replay
const IR = C.IR
const L49 = C.L49
const L58 = C.L58
const L62 = C.L62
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

function _documents_by_key(documents, schema)
    Dict(
        (String(document["body"]["route"]),
         String(document["body"]["level"])) => document
        for document in values(documents)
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

@testset "current Layer62 join preserves exact candidate-admission closure" begin
    isdir(ARCHIVE) || error("focused current terminal archive is absent")
    references, bytes_by_id, documents, terminal_registry =
        _load_current_state()

    @test C._validate_current_layer62_joins(
        references, bytes_by_id, documents, terminal_registry) === nothing
    @test isempty(document for document in values(documents)
                  if document isa AbstractDict &&
                     get(document, "schema", nothing) ==
                        L62.ADMISSION_MANIFEST_SCHEMA)

    runtime = _only_document(documents, L62.RUNTIME_SCHEMA)
    runtime_spec = C._CURRENT_CONTROL_RUNTIME_SPECS[L62.RUNTIME_SCHEMA]
    historical_registry_remint = deepcopy(runtime)
    historical_registry_remint["body"]["profile_registry"]["registry_id"] =
        L62.LAYER62_PROFILE_REGISTRY_ID
    _remint!(
        historical_registry_remint, "runtime_id", runtime_spec.prefix,
        runtime_spec.tag)
    @test L49._content_addressed_body(
        historical_registry_remint, L62.RUNTIME_SCHEMA, "runtime_id",
        runtime_spec.prefix, runtime_spec.tag, runtime_spec.fields) ==
        historical_registry_remint["body"]
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(
            historical_registry_remint, terminal_registry)
    end

    changed_reference_index = copy(references)
    changed_runtime_reference = deepcopy(references[runtime_spec.runtime_id])
    changed_runtime_reference["sha256"] = repeat("0", 64)
    changed_reference_index[runtime_spec.runtime_id] =
        changed_runtime_reference
    @test_throws C.Current88ReplayRejected begin
        C._current_layer49_runtime_instance!(
            Dict{String,Any}(), L62.RUNTIME_SCHEMA,
            changed_reference_index, bytes_by_id, documents,
            terminal_registry)
    end

    changed_runtime_bytes = copy(bytes_by_id)
    changed_runtime_bytes[runtime_spec.runtime_id] = vcat(
        changed_runtime_bytes[runtime_spec.runtime_id], UInt8[0x20])
    @test_throws C.Current88ReplayRejected begin
        C._current_layer49_runtime_instance!(
            Dict{String,Any}(), L62.RUNTIME_SCHEMA, references,
            changed_runtime_bytes, documents, terminal_registry)
    end

    changed_predecessor = deepcopy(runtime)
    changed_predecessor["body"][runtime_spec.base_field]["artifact_id"] =
        "atlas-native-n-context-runtime-sha256-" * repeat("3", 64)
    _remint!(
        changed_predecessor, "runtime_id", runtime_spec.prefix,
        runtime_spec.tag)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(
            changed_predecessor, terminal_registry)
    end

    assurances = _documents_by_key(documents, L62.ASSURANCE_SCHEMA)
    receipts = _documents_by_key(documents, L62.ADMISSION_RECEIPT_SCHEMA)
    @test Set(keys(assurances)) == Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    @test Set(keys(receipts)) == Set(keys(assurances))

    cross_subject_assurance = deepcopy(assurances[("scalar_category", "F")])
    @test assurances[("scalar_category", "F")]["body"][
        "target_validation"] != assurances[("a1_symmetry", "F")]["body"][
            "target_validation"]
    cross_subject_assurance["body"]["target_validation"] = deepcopy(
        assurances[("a1_symmetry", "F")]["body"]["target_validation"])
    _remint!(
        cross_subject_assurance, "assurance_id", L62._ASSURANCE_PREFIX,
        L62._ASSURANCE_TAG)
    @test L62._validate_assurance(cross_subject_assurance) ==
        cross_subject_assurance
    assurance_references = copy(references)
    assurance_bytes = copy(bytes_by_id)
    assurance_documents = copy(documents)
    _install_document!(
        assurance_references, assurance_bytes, assurance_documents,
        cross_subject_assurance, "assurance_id", L62.ASSURANCE_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_admission_assurance(
            cross_subject_assurance, assurance_references, assurance_bytes,
            assurance_documents, Dict{String,Any}(), terminal_registry)
    end

    cross_subject_receipt = deepcopy(receipts[("scalar_category", "F")])
    cross_subject_receipt["body"]["target_validation"] = deepcopy(
        receipts[("a1_symmetry", "F")]["body"]["target_validation"])
    cross_subject_receipt["body"]["admission_assurance"] =
        L62._reference_for_document(
            assurances[("a1_symmetry", "F")], "assurance_id",
            L62.ASSURANCE_SCHEMA)
    _remint!(
        cross_subject_receipt, "receipt_id",
        L62._ADMISSION_RECEIPT_PREFIX, L62._ADMISSION_RECEIPT_TAG)
    @test L62._validate_admission_receipt(cross_subject_receipt) ==
        cross_subject_receipt
    receipt_references = copy(references)
    receipt_bytes = copy(bytes_by_id)
    receipt_documents = copy(documents)
    _install_document!(
        receipt_references, receipt_bytes, receipt_documents,
        cross_subject_receipt, "receipt_id",
        L62.ADMISSION_RECEIPT_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_admission_receipt(
            cross_subject_receipt, receipt_references, receipt_bytes,
            receipt_documents, Dict{String,Any}(), terminal_registry)
    end
end

println(
    "scalar_a1_release_current_layer62_join_adapter_test: exact current " *
    "candidate-admission closure and fail-closed legal-remint, raw, " *
    "reference, predecessor, manifest-absence, and cross-subject controls " *
    "passed")
