#!/usr/bin/env julia
"""Focused controls for the flat-current 33-profile CR-1 reader."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrentCR1Replay.jl"))
using .ScalarA1ReleaseIndependentCurrentCR1Replay

const C = ScalarA1ReleaseIndependentCurrentCR1Replay
const IR = C.IR
const FROZEN_CR1_SOURCE_COMMIT =
    "7bde3d12ba12cfd8c3c012a2fc6b7b01f00e593c"
const REPOSITORY = normpath(joinpath(@__DIR__, "..", ".."))

function _frozen_raw(relative_path)
    read(`git -C $REPOSITORY show $(FROZEN_CR1_SOURCE_COMMIT * ":" *
        String(relative_path))`)
end

function _canonical_document(raw)
    payload = !isempty(raw) && raw[end] == 0x0a ? raw[1:end-1] : raw
    IR.parse_exact_json_bytes(payload), payload
end

function _rejects(action, label)
    try
        action()
    catch error
        error isa C.CurrentCR1ReplayRejected && return
        rethrow()
    end
    error("invalid current CR-1 profile accepted: " * label)
end

function main()
    terminal, _terminal_raw = _canonical_document(_frozen_raw(
        "prototype/scalar_a1_release_current_profile_registry_v1_candidate.json"))
    current33 = deepcopy(terminal)
    current33["body"]["profiles"] = Any[
        row for row in current33["body"]["profiles"]
        if row["artifact_schema"] in C._CURRENT_CR1_SCHEMAS]
    current33["registry_id"] = C.CURRENT_CR1_PROFILE_REGISTRY_ID
    @assert C.validate_current33_registry(current33) == current33
    @assert length(current33["body"]["profiles"]) == 33

    wrong_registry = deepcopy(current33)
    wrong_registry["registry_id"] =
        "closed-artifact-profile-registry-sha256-" * repeat("0", 64)
    _rejects(
        () -> C.validate_current33_registry(wrong_registry),
        "changed registry identity")

    documents = Dict{String,Any}()
    for (relative_path, artifact_id, validator) in (
            ("prototype/identity_domain_registry_current_candidate.json",
             C._IDENTITY_ARTIFACT_ID, C._validate_identity_registry),
            ("prototype/atlas_subject_artifact_current_candidate.json",
             C._SUBJECT_ARTIFACT_ID, C._validate_subject_registry),
            ("prototype/atlas_validator_component_current_candidate.json",
             C._COMPONENT_ARTIFACT_ID, C._validate_component_registry))
        raw = _frozen_raw(relative_path)
        document = C._parse_json_line(raw, relative_path)
        validated, occurrences = validator(document, raw, artifact_id)
        @assert validated == document
        @assert all(
            occurrence.dependent_artifact_id == artifact_id
            for occurrence in occurrences)
        documents[artifact_id] = document
    end
    C._validate_current_interface_joins(documents)

    crossed = deepcopy(documents)
    crossed_subject = deepcopy(crossed[C._SUBJECT_ARTIFACT_ID])
    crossed_subject["identity_domain_registry"]["artifact_id"] =
        "identity-domain-registry-current-sha256-" * repeat("0", 64)
    crossed[C._SUBJECT_ARTIFACT_ID] = crossed_subject
    _rejects(
        () -> C._validate_current_interface_joins(crossed),
        "crossed semantic-interface snapshot")

    current_component_raw = read(joinpath(
        @__DIR__, "..", "atlas_validator_component_current_candidate.json"))
    current_component = C._parse_json_line(
        current_component_raw, "current component registry")
    _rejects(
        () -> C._validate_component_registry(
            current_component, current_component_raw,
            C._COMPONENT_ARTIFACT_ID),
        "unreviewed current component snapshot")

    cr1, cr1_raw = _canonical_document(_frozen_raw(
        "prototype/atlas_cr1_runtime_contract_current_candidate.json"))
    validated_cr1, cr1_occurrences = C._validate_current_cr1_runtime(
        cr1, cr1_raw, C._CURRENT_CR1_RUNTIME_ID)
    @assert validated_cr1 == cr1
    @assert length(cr1_occurrences) == 65
    @assert count(
        row -> row.role == "runtime_component_registry_snapshot",
        cr1_occurrences) == 1

    descriptor = only(
        row for row in current33["body"]["profiles"]
        if row["artifact_schema"] == IR.RUNTIME_CONTRACT_SCHEMA)
    changed_descriptor = deepcopy(descriptor)
    changed_descriptor["dependency_rules"] = Any[
        row for row in changed_descriptor["dependency_rules"]
        if row["role"] != "runtime_component_registry_snapshot"]
    _rejects(
        () -> C._validate_current_runtime_descriptor(changed_descriptor),
        "missing typed current component snapshot role")

    changed_cr1 = deepcopy(cr1)
    changed_cr1["body"]["scientific_authority"] = true
    changed_cr1["runtime_id"] = C._CURRENT_CR1_RUNTIME_PREFIX * C._sha256(
        IR.canonical_stream_bytes(Any[
            C._CURRENT_CR1_RUNTIME_TAG, changed_cr1["body"]]))
    _rejects(
        () -> C._validate_current_cr1_runtime(
            changed_cr1, IR.canonical_stream_bytes(changed_cr1),
            changed_cr1["runtime_id"]),
        "promoted CR-1 scientific authority")

    println(
        "scalar_a1_release_current_cr1_independent_profile_test: " *
        "exact 33-profile projection, three reviewed provenance registries, " *
        "65 Runtime occurrences, interface joins, and mutation rejection passed")
end

main()
