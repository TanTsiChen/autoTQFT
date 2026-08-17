#!/usr/bin/env julia
"""Focused exact-current controls for the additive Layer49 join adapter."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrent88Replay.jl"))
using .ScalarA1ReleaseIndependentCurrent88Replay
using Test

const C = ScalarA1ReleaseIndependentCurrent88Replay
const IR = C.IR
const L37 = C.L37
const L49 = C.L49
const ARCHIVE = joinpath(
    @__DIR__, "..", "..", ".autotqft", "runs",
    "scalar-a1-current-terminal-20260815")
const MANIFEST_ID =
    "closed-artifact-closure-manifest-sha256-" *
    "1cfea2a3576af8517a96a97bc89d5783953b06e8e8e39754c410a57124ef90be"
const REQUIRED_SCHEMAS = Set((
    IR.RUNTIME_CONTRACT_SCHEMA,
    L37.RUNTIME_SCHEMA,
    L49.C6_RUNTIME_SCHEMA,
    L49.ASSURANCE_RUNTIME_SCHEMA,
    L49.WRAPPER_SCHEMA,
    L49.ASSURANCE_SCHEMA,
    L49.KERNEL_SCHEMA,
    L49.EXACT_RUNTIME_V2_SCHEMA,
    L49.IMPLEMENTATION_SCHEMA,
    L49.N_LOGICAL_SCHEMA,
    L49.F_LOGICAL_SCHEMA,
    L49.R_LOGICAL_SCHEMA,
    L49.F_TRANSPORT_SCHEMA,
    L49.R_TRANSPORT_SCHEMA,
    L37.ADAPTER_SCHEMA,
    L37.CLAIM_SCHEMA,
    L37.SUPPORT_SCHEMA,
    L37.C7_RESULT_SCHEMA,
    L37.SEMANTIC_SUBJECT_SCHEMA,
    IR.VERIFICATION_RECEIPT_SCHEMA,
))

function _load_layer49_state()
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
    for (artifact_id, reference) in references
        schema = String(reference["artifact_schema"])
        schema in REQUIRED_SCHEMAS || continue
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

function _remint_runtime(document, spec)
    changed = deepcopy(document)
    changed["runtime_id"] = L49._document_id(
        spec.prefix, spec.tag, changed["body"])
    changed
end

function _reference_for_runtime(document, schema)
    raw = IR.canonical_stream_bytes(document)
    L49._artifact_reference(document["runtime_id"], schema, raw), raw
end

@testset "current Layer49 join preserves exact current Runtime identities" begin
    isdir(ARCHIVE) || error("focused current terminal archive is absent")
    references, bytes_by_id, documents, terminal_registry =
        _load_layer49_state()

    @test C._validate_current_layer49_joins(
        references, bytes_by_id, documents, terminal_registry) === nothing

    c6_runtime = _only_document(documents, L49.C6_RUNTIME_SCHEMA)
    c6_spec = C._CURRENT_CONTROL_RUNTIME_SPECS[L49.C6_RUNTIME_SCHEMA]
    historical_c6 = deepcopy(c6_runtime)
    historical_c6["body"]["profile_registry"]["registry_id"] =
        L49.LAYER47_PROFILE_REGISTRY_ID
    historical_c6 = _remint_runtime(historical_c6, c6_spec)
    @test L49._validate_c6_runtime(historical_c6) == historical_c6
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(historical_c6, terminal_registry)
    end

    assurance_runtime =
        _only_document(documents, L49.ASSURANCE_RUNTIME_SCHEMA)
    assurance_spec =
        C._CURRENT_CONTROL_RUNTIME_SPECS[L49.ASSURANCE_RUNTIME_SCHEMA]
    historical_assurance = deepcopy(assurance_runtime)
    historical_assurance["body"]["profile_registry"]["registry_id"] =
        L49.LAYER49_PROFILE_REGISTRY_ID
    historical_assurance = _remint_runtime(
        historical_assurance, assurance_spec)
    @test L49._validate_assurance_runtime(historical_assurance) ==
        historical_assurance
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(
            historical_assurance, terminal_registry)
    end

    historical_c6_reference, historical_c6_raw =
        _reference_for_runtime(historical_c6, L49.C6_RUNTIME_SCHEMA)
    wrapper = only(document for document in values(documents)
                   if get(document, "schema", nothing) == L49.WRAPPER_SCHEMA &&
                      document["body"]["route"] == "scalar_category" &&
                      document["body"]["level"] == "F")
    changed_wrapper = deepcopy(wrapper)
    changed_wrapper["body"]["closure_runtime_contract"] =
        historical_c6_reference
    changed_wrapper["c6_receipt_id"] = L49._document_id(
        L49._WRAPPER_PREFIX, L49._WRAPPER_TAG, changed_wrapper["body"])
    @test L49._validate_wrapper(changed_wrapper) == changed_wrapper
    changed_wrapper_raw = IR.canonical_stream_bytes(changed_wrapper)
    changed_wrapper_reference = L49._artifact_reference(
        changed_wrapper["c6_receipt_id"], L49.WRAPPER_SCHEMA,
        changed_wrapper_raw)
    changed_references = copy(references)
    changed_bytes = copy(bytes_by_id)
    changed_documents = copy(documents)
    changed_references[historical_c6["runtime_id"]] =
        historical_c6_reference
    changed_bytes[historical_c6["runtime_id"]] = historical_c6_raw
    changed_documents[historical_c6["runtime_id"]] = historical_c6
    changed_references[changed_wrapper["c6_receipt_id"]] =
        changed_wrapper_reference
    changed_bytes[changed_wrapper["c6_receipt_id"]] = changed_wrapper_raw
    changed_documents[changed_wrapper["c6_receipt_id"]] = changed_wrapper
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_c6_wrapper(
            changed_wrapper, changed_references, changed_bytes,
            changed_documents, Dict{String,Any}(), terminal_registry)
    end

    changed_reference_index = copy(references)
    changed_c6_reference = deepcopy(references[c6_spec.runtime_id])
    changed_c6_reference["sha256"] = repeat("0", 64)
    changed_reference_index[c6_spec.runtime_id] = changed_c6_reference
    @test_throws C.Current88ReplayRejected begin
        C._current_layer49_runtime_instance!(
            Dict{String,Any}(), L49.C6_RUNTIME_SCHEMA,
            changed_reference_index, bytes_by_id, documents,
            terminal_registry)
    end

    changed_bytes = copy(bytes_by_id)
    changed_bytes[c6_spec.runtime_id] = vcat(
        changed_bytes[c6_spec.runtime_id], UInt8[0x20])
    @test_throws C.Current88ReplayRejected begin
        C._current_layer49_runtime_instance!(
            Dict{String,Any}(), L49.C6_RUNTIME_SCHEMA, references,
            changed_bytes, documents, terminal_registry)
    end

    changed_predecessor = deepcopy(c6_runtime)
    changed_predecessor["body"][c6_spec.base_field]["artifact_id"] =
        "atlas-runtime-contract-v3-sha256-" * repeat("2", 64)
    changed_predecessor = _remint_runtime(changed_predecessor, c6_spec)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(
            changed_predecessor, terminal_registry)
    end
end

println(
    "scalar_a1_release_current_layer49_join_adapter_test: exact current " *
    "Layer49 joins and fail-closed historical-registry, legal-remint, raw, " *
    "reference, and predecessor controls passed")
