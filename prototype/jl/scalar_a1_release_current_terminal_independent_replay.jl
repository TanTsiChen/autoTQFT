#!/usr/bin/env julia
"""Independently replay one selected current scalar/A1 terminal archive.

The Python solver/verifier and archive resolver are not imported.  The
independent Julia current reader validates the complete 88-profile registry,
uses it to validate every archived artifact payload, extracts every typed
dependency occurrence, and replays the retained cross-document joins in one
archive pass.  A registered profile need not have an artifact instance in a
particular closure, so the receipt distinguishes registry coverage from
artifact replay.  One version-neutral receipt is emitted; no additive layer
receipt or historical manifest identity is reminted.

This is independent artifact/occurrence evidence.  It does not recompute all
category algebra, authenticate its own runtime, or grant scientific, release,
writer, product, external-union, or genesis authority.
"""
module ScalarA1ReleaseCurrentTerminalIndependentReplay

import SHA

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrent88Replay.jl"))
using .ScalarA1ReleaseIndependentCurrent88Replay

const C88 = ScalarA1ReleaseIndependentCurrent88Replay
const IR = C88.IR

const RECEIPT_SCHEMA =
    "scalar-a1-release-current-terminal-independent-replay@v1-candidate"
const RECEIPT_TAG =
    "autotqft-scalar-a1-release-current-terminal-independent-replay@v1"
const RECEIPT_PREFIX =
    "scalar-a1-release-current-terminal-independent-replay-sha256-"
const AUTHORITY =
    "independent_current_terminal_artifact_and_occurrence_replay_no_" *
    "scientific_or_release_authority"

struct CurrentTerminalReplayRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::CurrentTerminalReplayRejected) =
    print(io, error.message)

_reject(message) = throw(CurrentTerminalReplayRejected(String(message)))

function _receipt_id(body)
    RECEIPT_PREFIX * bytes2hex(SHA.sha256(
        IR.canonical_stream_bytes(Any[RECEIPT_TAG, body])))
end

function replay(archive_directory::AbstractString,
                manifest_id::AbstractString)
    result = try
        C88.replay_current88(archive_directory, manifest_id)
    catch error
        _reject("current terminal independent replay failed: " *
                sprint(showerror, error))
    end
    result.manifest_id == manifest_id ||
        _reject("independent replay returned another manifest")
    result.terminal_profile_registry_id ==
            C88.CURRENT_TERMINAL_PROFILE_REGISTRY_ID ||
        _reject("independent replay selected another profile registry")
    result.profile_count == 88 &&
        result.unsupported_profile_count == 0 &&
        length(result.profiles) == 88 &&
        result.artifact_count == length(result.artifact_ids) &&
        result.typed_occurrence_count == length(result.occurrences) &&
        result.artifact_count > 0 &&
        result.typed_occurrence_count > 0 ||
        _reject("current terminal replay changed its exact finite surface")
    all(getfield(result, field) === true for field in (
        :all_artifact_payload_digests_checked,
        :complete_88_profile_registry_independently_validated,
        :every_archived_artifact_independently_profile_validated,
        :all_typed_occurrences_independently_extracted,
        :retained_cross_document_joins_replayed,
        :selected_origin_support_projection_replayed,
    )) || _reject("current terminal replay omitted a required proposition")
    all(getfield(result, field) === false for field in (
        :category_algebra_recomputed,
        :scientific_authority,
        :release_authority,
    )) || _reject("current terminal replay crossed its authority boundary")

    body = Dict{String,Any}(
        "activation" => "current-scientific-milestone-candidate",
        "authority" => AUTHORITY,
        "manifest_id" => String(manifest_id),
        "profile_registry_id" => result.terminal_profile_registry_id,
        "profile_count" => result.profile_count,
        "artifact_count" => result.artifact_count,
        "typed_occurrence_count" => result.typed_occurrence_count,
        "unsupported_profile_count" => result.unsupported_profile_count,
        "all_artifact_payload_digests_checked" => true,
        "complete_88_profile_registry_independently_validated" => true,
        "every_archived_artifact_independently_profile_validated" => true,
        "all_typed_occurrences_independently_extracted" => true,
        "complete_terminal_profile_projection_replayed" => true,
        "selected_origin_support_projection_replayed" => true,
        "historical_manifest_identity_required" => false,
        "category_algebra_recomputed" => false,
        "complete_primary_mathematical_independent_replay" => false,
        "complete_execution_influence_closure" => false,
        "exact_source_byte_closure" => false,
        "portable_release_package_complete" => false,
        "fresh_end_to_end_milestone_complete" => false,
        "scientific_authority" => false,
        "release_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
        "external_union_authority" => false,
        "genesis_authority" => false,
    )
    Dict{String,Any}(
        "schema" => RECEIPT_SCHEMA,
        "receipt_id" => _receipt_id(body),
        "body" => body,
    )
end

function main(arguments=ARGS)
    length(arguments) == 3 || _reject(
        "usage: scalar_a1_release_current_terminal_independent_replay.jl " *
        "ARCHIVE_DIRECTORY MANIFEST_ID OUTPUT")
    receipt = replay(arguments[1], arguments[2])
    raw = IR.canonical_stream_bytes(receipt)
    open(arguments[3], "w") do io
        write(io, raw)
        flush(io)
    end
    println(
        "scalar_a1_release_current_terminal_independent_replay: " *
        receipt["receipt_id"] * " profiles=" *
        string(receipt["body"]["profile_count"]) * " artifacts=" *
        string(receipt["body"]["artifact_count"]) * " occurrences=" *
        string(receipt["body"]["typed_occurrence_count"]))
    receipt
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end

end # module ScalarA1ReleaseCurrentTerminalIndependentReplay
