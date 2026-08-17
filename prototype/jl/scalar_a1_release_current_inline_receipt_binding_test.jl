#!/usr/bin/env julia
"""Focused controls for the current-only inline C6 receipt binding adapter."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrent88Replay.jl"))
using .ScalarA1ReleaseIndependentCurrent88Replay
using Test

const C = ScalarA1ReleaseIndependentCurrent88Replay
const IR = C.IR
const ARCHIVE = joinpath(
    @__DIR__, "..", "..", ".autotqft", "runs",
    "scalar-a1-current-terminal-20260815")
const MANIFEST_ID =
    "closed-artifact-closure-manifest-sha256-" *
    "1cfea2a3576af8517a96a97bc89d5783953b06e8e8e39754c410a57124ef90be"

function _archive_state()
    manifest_path = joinpath(
        ARCHIVE, "roots",
        IR.archive_address_filename("manifest", MANIFEST_ID, ".json"))
    manifest = IR.validate_closure_manifest(
        IR.parse_exact_json_bytes(read(manifest_path)))
    references = Dict(
        String(reference["artifact_id"]) => reference
        for reference in manifest["body"]["artifact_index"])
    wrappers = Any[]
    for reference in values(references)
        reference["artifact_schema"] == C.L49.WRAPPER_SCHEMA || continue
        raw = read(joinpath(
            ARCHIVE, "objects", IR.archive_address_filename(
                "artifact", reference["artifact_id"], ".bin")))
        push!(wrappers, IR.parse_exact_json_bytes(raw))
    end
    references, wrappers
end

@testset "unchanged generic binding outside the exact C6 wrapper" begin
    digest = repeat("1", 64)
    reference = Dict{String,Any}(
        "schema" => IR.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id" => "focused-source-sha256-" * digest,
        "artifact_schema" => "focused-source@v1",
        "media_type" => "application/json",
        "byte_count" => 1,
        "sha256" => digest,
    )
    document = Dict{String,Any}(
        "schema" => "focused-container@v1",
        "dependency" => deepcopy(reference),
    )
    references = Dict(String(reference["artifact_id"]) => reference)
    @test C._validate_current_embedded_reference_bindings(
        document, references) === nothing
    @test_throws IR.ReplayUnresolved begin
        C._validate_current_embedded_reference_bindings(
            document, Dict{String,Any}())
    end
end

if isdir(ARCHIVE)
    @testset "exact inline C6 exception remains fail closed" begin
        references, wrappers = _archive_state()
        @test length(wrappers) == 4
        for wrapper in wrappers
            inline_reference = wrapper["body"]["embedded_receipt_reference"]
            @test wrapper["body"][
                "embedded_receipt_is_separate_closure_artifact"] === false
            @test !haskey(references, inline_reference["artifact_id"])
            @test_throws IR.ReplayUnresolved begin
                IR._validate_embedded_reference_bindings(wrapper, references)
            end
            @test C._validate_current_embedded_reference_bindings(
                wrapper, references) === nothing
        end

        wrapper = first(wrappers)

        changed_flag = deepcopy(wrapper)
        changed_flag["body"][
            "embedded_receipt_is_separate_closure_artifact"] = true
        @test_throws C.Current88ReplayRejected begin
            C._validate_current_embedded_reference_bindings(
                changed_flag, references)
        end

        changed_reference = deepcopy(wrapper)
        changed_reference["body"]["embedded_receipt_reference"]["sha256"] =
            repeat("0", 64)
        @test_throws C.Current88ReplayRejected begin
            C._validate_current_embedded_reference_bindings(
                changed_reference, references)
        end

        changed_receipt = deepcopy(wrapper)
        changed_receipt["body"]["embedded_receipt"]["body"]["outcome"] =
            "UNRESOLVED"
        @test_throws C.Current88ReplayRejected begin
            C._validate_current_embedded_reference_bindings(
                changed_receipt, references)
        end

        duplicate_inline = deepcopy(wrapper)
        duplicate_inline["shadow_inline_receipt_reference"] = deepcopy(
            wrapper["body"]["embedded_receipt_reference"])
        @test_throws C.Current88ReplayRejected begin
            C._validate_current_embedded_reference_bindings(
                duplicate_inline, references)
        end

        missing_physical = copy(references)
        delete!(
            missing_physical,
            String(wrapper["body"]["kernel"]["artifact_id"]))
        @test_throws C.Current88ReplayRejected begin
            C._validate_current_embedded_reference_bindings(
                wrapper, missing_physical)
        end

        wrong_profile = deepcopy(wrapper)
        wrong_profile["schema"] = "unrelated-inline-container@v1"
        @test_throws IR.ReplayUnresolved begin
            C._validate_current_embedded_reference_bindings(
                wrong_profile, references)
        end
    end
end

println(
    "scalar_a1_release_current_inline_receipt_binding_test: exact inline " *
    "receipt hash-before-projection, unchanged physical closure resolution, " *
    "and fail-closed profile/flag/hash/duplicate/missing-reference controls " *
    "passed")
