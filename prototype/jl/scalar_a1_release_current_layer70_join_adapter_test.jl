#!/usr/bin/env julia
"""Focused exact-current controls for the additive Layer70 join adapter."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrent88Replay.jl"))
using .ScalarA1ReleaseIndependentCurrent88Replay
using Test

const C = ScalarA1ReleaseIndependentCurrent88Replay
const IR = C.IR
const L49 = C.L49
const L62 = C.L62
const L66 = C.L66
const L70 = C.L70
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

@testset "current Layer70 join preserves exact independent-C7 closure" begin
    isdir(ARCHIVE) || error("focused current terminal archive is absent")
    references, bytes_by_id, documents, terminal_registry =
        _load_current_state()

    @test C._validate_current_layer70_joins(
        references, bytes_by_id, documents, terminal_registry) === nothing

    runtime = _only_document(documents, L70.RUNTIME_SCHEMA)
    runtime_spec = C._CURRENT_CONTROL_RUNTIME_SPECS[L70.RUNTIME_SCHEMA]
    historical_registry_remint = deepcopy(runtime)
    historical_registry_remint["body"]["profile_registry"]["registry_id"] =
        L70.LAYER70_PROFILE_REGISTRY_ID
    _remint!(
        historical_registry_remint, "runtime_id", runtime_spec.prefix,
        runtime_spec.tag)
    @test L49._content_addressed_body(
        historical_registry_remint, L70.RUNTIME_SCHEMA, "runtime_id",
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
            Dict{String,Any}(), L70.RUNTIME_SCHEMA,
            changed_reference_index, bytes_by_id, documents,
            terminal_registry)
    end

    changed_runtime_bytes = copy(bytes_by_id)
    changed_runtime_bytes[runtime_spec.runtime_id] = vcat(
        changed_runtime_bytes[runtime_spec.runtime_id], UInt8[0x20])
    @test_throws C.Current88ReplayRejected begin
        C._current_layer49_runtime_instance!(
            Dict{String,Any}(), L70.RUNTIME_SCHEMA, references,
            changed_runtime_bytes, documents, terminal_registry)
    end

    changed_predecessor = deepcopy(runtime)
    changed_predecessor["body"][runtime_spec.base_field]["artifact_id"] =
        "atlas-category-membership-runtime-sha256-" * repeat("5", 64)
    _remint!(
        changed_predecessor, "runtime_id", runtime_spec.prefix,
        runtime_spec.tag)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_runtime(
            changed_predecessor, terminal_registry)
    end

    component_cross_subject = deepcopy(runtime)
    component_rows = component_cross_subject["body"]["components"]
    @test length(component_rows) == 2
    @test component_rows[1]["logical_name"] != component_rows[2]["logical_name"]
    first_reference = deepcopy(component_rows[1]["artifact"])
    component_rows[1]["artifact"] = deepcopy(component_rows[2]["artifact"])
    component_rows[2]["artifact"] = first_reference
    _remint!(
        component_cross_subject, "runtime_id", runtime_spec.prefix,
        runtime_spec.tag)
    @test L49._content_addressed_body(
        component_cross_subject, L70.RUNTIME_SCHEMA, "runtime_id",
        runtime_spec.prefix, runtime_spec.tag, runtime_spec.fields) ==
        component_cross_subject["body"]
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_control_source_rows(
            component_cross_subject["body"]["components"], runtime_spec)
    end

    route_level(body) =
        (String(body["route"]), String(body["level"]))
    route_count(body) =
        (String(body["route"]), Int(body["replay_count"]))
    membership_scope(body) =
        (String(body["route"]), Int(body["membership_count"]))
    replays = _documents_by_key(documents, L70.REPLAY_SCHEMA, route_level)
    manifests = _documents_by_key(documents, L70.MANIFEST_SCHEMA, route_count)
    c6_assurances = _documents_by_key(
        documents, L49.ASSURANCE_SCHEMA, route_level)
    membership_receipts = _documents_by_key(
        documents, L66.MEMBERSHIP_RECEIPT_SCHEMA, route_level)
    membership_manifests = _documents_by_key(
        documents, L66.MEMBERSHIP_MANIFEST_SCHEMA, membership_scope)
    expected_route_levels = Set((
        ("scalar_category", "F"), ("scalar_category", "R"),
        ("a1_symmetry", "F"), ("a1_symmetry", "R")))
    @test Set(keys(replays)) == expected_route_levels
    @test Set(keys(c6_assurances)) == expected_route_levels
    @test Set(keys(membership_receipts)) == expected_route_levels
    @test Set(keys(manifests)) == Set((
        ("scalar_category", 1), ("scalar_category", 2),
        ("a1_symmetry", 1), ("a1_symmetry", 2)))
    @test Set(keys(membership_manifests)) == Set(keys(manifests))

    scalar_f_replay = replays[("scalar_category", "F")]
    runtime_cross_subject = deepcopy(scalar_f_replay)
    reminted_runtime_references = copy(references)
    reminted_runtime_bytes = copy(bytes_by_id)
    reminted_runtime_documents = copy(documents)
    alternate_runtime_reference = _install_document!(
        reminted_runtime_references, reminted_runtime_bytes,
        reminted_runtime_documents, historical_registry_remint,
        "runtime_id", L70.RUNTIME_SCHEMA)
    runtime_cross_subject["body"]["runtime_contract"] =
        alternate_runtime_reference
    _remint!(
        runtime_cross_subject, "replay_id", L70._REPLAY_PREFIX,
        L70._REPLAY_TAG)
    @test L70._validate_replay(runtime_cross_subject) == runtime_cross_subject
    _install_document!(
        reminted_runtime_references, reminted_runtime_bytes,
        reminted_runtime_documents, runtime_cross_subject, "replay_id",
        L70.REPLAY_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_independent_c7_replay(
            runtime_cross_subject, reminted_runtime_references,
            reminted_runtime_bytes, reminted_runtime_documents,
            Dict{String,Any}(), terminal_registry)
    end

    @test scalar_f_replay["body"]["c6_assurance"] !=
        replays[("a1_symmetry", "F")]["body"]["c6_assurance"]
    assurance_cross_subject = deepcopy(scalar_f_replay)
    assurance_cross_subject["body"]["c6_assurance"] =
        L70._reference_for_document(
            c6_assurances[("a1_symmetry", "F")], "assurance_id",
            L49.ASSURANCE_SCHEMA)
    _remint!(
        assurance_cross_subject, "replay_id", L70._REPLAY_PREFIX,
        L70._REPLAY_TAG)
    @test L70._validate_replay(assurance_cross_subject) ==
        assurance_cross_subject
    assurance_references = copy(references)
    assurance_bytes = copy(bytes_by_id)
    assurance_documents = copy(documents)
    _install_document!(
        assurance_references, assurance_bytes, assurance_documents,
        assurance_cross_subject, "replay_id", L70.REPLAY_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_independent_c7_replay(
            assurance_cross_subject, assurance_references, assurance_bytes,
            assurance_documents, Dict{String,Any}(), terminal_registry)
    end

    receipt_cross_subject = deepcopy(scalar_f_replay)
    receipt_cross_subject["body"]["candidate_membership_receipt"] =
        L70._reference_for_document(
            membership_receipts[("a1_symmetry", "F")], "receipt_id",
            L66.MEMBERSHIP_RECEIPT_SCHEMA)
    _remint!(
        receipt_cross_subject, "replay_id", L70._REPLAY_PREFIX,
        L70._REPLAY_TAG)
    @test L70._validate_replay(receipt_cross_subject) == receipt_cross_subject
    receipt_references = copy(references)
    receipt_bytes = copy(bytes_by_id)
    receipt_documents = copy(documents)
    _install_document!(
        receipt_references, receipt_bytes, receipt_documents,
        receipt_cross_subject, "replay_id", L70.REPLAY_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_independent_c7_replay(
            receipt_cross_subject, receipt_references, receipt_bytes,
            receipt_documents, Dict{String,Any}(), terminal_registry)
    end

    manifest_cross_subject = deepcopy(manifests[("scalar_category", 1)])
    manifest_cross_subject["body"]["category_membership_manifest"] =
        L70._reference_for_document(
            membership_manifests[("a1_symmetry", 1)], "manifest_id",
            L66.MEMBERSHIP_MANIFEST_SCHEMA)
    _remint!(
        manifest_cross_subject, "manifest_id", L70._MANIFEST_PREFIX,
        L70._MANIFEST_TAG)
    @test L70._validate_manifest(manifest_cross_subject) ==
        manifest_cross_subject
    manifest_references = copy(references)
    manifest_bytes = copy(bytes_by_id)
    manifest_documents = copy(documents)
    _install_document!(
        manifest_references, manifest_bytes, manifest_documents,
        manifest_cross_subject, "manifest_id", L70.MANIFEST_SCHEMA)
    @test_throws C.Current88ReplayRejected begin
        C._validate_current_resolved_independent_c7_manifest(
            manifest_cross_subject, manifest_references, manifest_bytes,
            manifest_documents, Dict{String,Any}(), terminal_registry)
    end
end

println(
    "scalar_a1_release_current_layer70_join_adapter_test: exact current " *
    "independent-C7 closure and fail-closed legal-remint, raw, reference, " *
    "predecessor, and component/runtime/assurance/receipt/manifest " *
    "cross-subject controls passed")
