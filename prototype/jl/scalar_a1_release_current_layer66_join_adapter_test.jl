#!/usr/bin/env julia
"""Focused exact-current controls for the additive Layer66 join adapter."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrent88Replay.jl"))
using .ScalarA1ReleaseIndependentCurrent88Replay
using Test

const C = ScalarA1ReleaseIndependentCurrent88Replay
const IR = C.IR
const L49 = C.L49
const L62 = C.L62
const L66 = C.L66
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

function _documents_by_key(documents, schema, key_function)
    Dict(key_function(document["body"]) => document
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

@testset "current Layer66 join preserves exact category-membership closure" begin
    isdir(ARCHIVE) || error("focused current terminal archive is absent")
    references, bytes_by_id, documents, terminal_registry =
        _load_current_state()

    @test C._validate_current_layer66_joins(
        references, bytes_by_id, documents, terminal_registry) === nothing

    runtime = _only_document(documents, L66.RUNTIME_SCHEMA)
    runtime_spec = C._CURRENT_CONTROL_RUNTIME_SPECS[L66.RUNTIME_SCHEMA]
    historical_registry_remint = deepcopy(runtime)
    historical_registry_remint["body"]["profile_registry"]["registry_id"] =
        L66.LAYER66_PROFILE_REGISTRY_ID
    _remint!(
        historical_registry_remint, "runtime_id", runtime_spec.prefix,
        runtime_spec.tag)
    @test L49._content_addressed_body(
        historical_registry_remint, L66.RUNTIME_SCHEMA, "runtime_id",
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
            Dict{String,Any}(), L66.RUNTIME_SCHEMA,
            changed_reference_index, bytes_by_id, documents,
            terminal_registry)
    end

    changed_runtime_bytes = copy(bytes_by_id)
    changed_runtime_bytes[runtime_spec.runtime_id] = vcat(
        changed_runtime_bytes[runtime_spec.runtime_id], UInt8[0x20])
    @test_throws C.Current88ReplayRejected begin
        C._current_layer49_runtime_instance!(
            Dict{String,Any}(), L66.RUNTIME_SCHEMA, references,
            changed_runtime_bytes, documents, terminal_registry)
    end

    changed_predecessor = deepcopy(runtime)
    changed_predecessor["body"][runtime_spec.base_field]["artifact_id"] =
        "atlas-candidate-admission-runtime-sha256-" * repeat("4", 64)
    _remint!(
        changed_predecessor, "runtime_id", runtime_spec.prefix,
        runtime_spec.tag)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(
            changed_predecessor, terminal_registry)
    end

    route_level(body) =
        (String(body["route"]), String(body["level"]))
    manifest_scope(body) =
        (String(body["route"]), Int(body["membership_count"]))
    assurances = _documents_by_key(
        documents, L66.ASSURANCE_SCHEMA, route_level)
    receipts = _documents_by_key(
        documents, L66.MEMBERSHIP_RECEIPT_SCHEMA, route_level)
    manifests = _documents_by_key(
        documents, L66.MEMBERSHIP_MANIFEST_SCHEMA, manifest_scope)
    expected_route_levels = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    @test Set(keys(assurances)) == expected_route_levels
    @test Set(keys(receipts)) == expected_route_levels
    @test Set(keys(manifests)) == Set((
        ("scalar_category", 1), ("scalar_category", 2),
        ("a1_symmetry", 1), ("a1_symmetry", 2)))

    scalar_f_assurance = assurances[("scalar_category", "F")]
    symmetry_f_assurance = assurances[("a1_symmetry", "F")]
    @test scalar_f_assurance["body"]["candidate_admission_receipt"] !=
        symmetry_f_assurance["body"]["candidate_admission_receipt"]
    cross_subject_assurance = deepcopy(scalar_f_assurance)
    cross_subject_assurance["body"]["candidate_admission_receipt"] =
        deepcopy(symmetry_f_assurance["body"]["candidate_admission_receipt"])
    _remint!(
        cross_subject_assurance, "assurance_id", L66._ASSURANCE_PREFIX,
        L66._ASSURANCE_TAG)
    @test L66._validate_assurance(cross_subject_assurance) ==
        cross_subject_assurance
    assurance_references = copy(references)
    assurance_bytes = copy(bytes_by_id)
    assurance_documents = copy(documents)
    _install_document!(
        assurance_references, assurance_bytes, assurance_documents,
        cross_subject_assurance, "assurance_id", L66.ASSURANCE_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_membership_assurance(
            cross_subject_assurance, assurance_references, assurance_bytes,
            assurance_documents, Dict{String,Any}(), terminal_registry)
    end

    cross_subject_receipt = deepcopy(receipts[("scalar_category", "F")])
    cross_subject_receipt["body"]["candidate_admission_receipt"] = deepcopy(
        receipts[("a1_symmetry", "F")]["body"][
            "candidate_admission_receipt"])
    cross_subject_receipt["body"]["membership_assurance"] =
        L66._reference_for_document(
            symmetry_f_assurance, "assurance_id", L66.ASSURANCE_SCHEMA)
    _remint!(
        cross_subject_receipt, "receipt_id",
        L66._MEMBERSHIP_RECEIPT_PREFIX, L66._MEMBERSHIP_RECEIPT_TAG)
    @test L66._validate_membership_receipt(cross_subject_receipt) ==
        cross_subject_receipt
    receipt_references = copy(references)
    receipt_bytes = copy(bytes_by_id)
    receipt_documents = copy(documents)
    _install_document!(
        receipt_references, receipt_bytes, receipt_documents,
        cross_subject_receipt, "receipt_id",
        L66.MEMBERSHIP_RECEIPT_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_membership_receipt(
            cross_subject_receipt, receipt_references, receipt_bytes,
            receipt_documents, Dict{String,Any}(), terminal_registry)
    end

    scalar_manifest = manifests[("scalar_category", 1)]
    symmetry_manifest = manifests[("a1_symmetry", 1)]
    cross_subject_manifest = deepcopy(scalar_manifest)
    cross_subject_manifest["body"]["memberships"] = deepcopy(
        symmetry_manifest["body"]["memberships"])
    cross_subject_manifest["body"]["root_receipt"] = deepcopy(
        only(cross_subject_manifest["body"]["memberships"])["receipt"])
    cross_subject_manifest["body"]["membership_accounting_sha256"] =
        L66._sha256(IR.canonical_stream_bytes(
            cross_subject_manifest["body"]["memberships"]))
    _remint!(
        cross_subject_manifest, "manifest_id",
        L66._MEMBERSHIP_MANIFEST_PREFIX, L66._MEMBERSHIP_MANIFEST_TAG)
    @test L66._validate_membership_manifest(cross_subject_manifest) ==
        cross_subject_manifest
    manifest_references = copy(references)
    manifest_bytes = copy(bytes_by_id)
    manifest_documents = copy(documents)
    _install_document!(
        manifest_references, manifest_bytes, manifest_documents,
        cross_subject_manifest, "manifest_id",
        L66.MEMBERSHIP_MANIFEST_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_membership_manifest(
            cross_subject_manifest, manifest_references, manifest_bytes,
            manifest_documents, Dict{String,Any}(), terminal_registry)
    end
end

println(
    "scalar_a1_release_current_layer66_join_adapter_test: exact current " *
    "category-membership closure and fail-closed legal-remint, raw, " *
    "reference, predecessor, and cross-subject assurance/receipt/manifest " *
    "controls passed")
