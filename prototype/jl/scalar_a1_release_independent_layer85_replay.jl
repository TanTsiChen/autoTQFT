#!/usr/bin/env julia
"""Replay and publish the independent complete 85-profile projection.

The output path is write-once: an absent path is created exclusively, an
existing regular file is accepted only when its bytes are already identical,
and different existing bytes are never replaced.
"""
module ScalarA1ReleaseIndependentLayer85ReplayDriver

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer85Replay.jl"))
using .ScalarA1ReleaseIndependentLayer85Replay

const REPLAY = ScalarA1ReleaseIndependentLayer85Replay

_reject(message) = throw(REPLAY.Layer85ReplayRejected(String(message)))

function _existing_bytes_match(path, raw)
    ispath(path) || return false
    islink(path) && _reject("layer-85 receipt output cannot be a symbolic link")
    isfile(path) || _reject(
        "layer-85 receipt output exists but is not a regular file")
    read(path) == raw || _reject(
        "layer-85 receipt output exists with different bytes; refusing overwrite")
    true
end

function _publish_once(path, receipt)
    selected = abspath(String(path))
    parent = dirname(selected)
    isdir(parent) && !islink(parent) || _reject(
        "layer-85 receipt output parent must be a real existing directory")
    raw = REPLAY.IR.canonical_stream_bytes(
        REPLAY.validate_layer85_receipt(receipt))
    _existing_bytes_match(selected, raw) && return selected
    islink(selected) && _reject(
        "layer-85 receipt output cannot be a symbolic link")
    io = try
        Base.Filesystem.open(
            selected,
            Base.JL_O_WRONLY | Base.JL_O_CREAT | Base.JL_O_EXCL |
            Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW,
            0o600)
    catch error
        _existing_bytes_match(selected, raw) && return selected
        _reject("layer-85 receipt could not be created exclusively: " *
                sprint(showerror, error))
    end
    completed = false
    try
        write(io, raw)
        flush(io)
        completed = true
    finally
        close(io)
        if !completed
            try
                rm(selected)
            catch
            end
        end
    end
    read(selected) == raw || _reject(
        "layer-85 receipt bytes changed during publication")
    selected
end

function main(arguments=ARGS)
    length(arguments) == 2 || _reject(
        "usage: scalar_a1_release_independent_layer85_replay.jl " *
        "ARCHIVE_DIRECTORY RECEIPT_OUTPUT")
    archive_directory, output_path = String.(arguments)
    result = REPLAY.replay_terminal_layer85(archive_directory)
    receipt = REPLAY.layer85_receipt(result)
    _publish_once(output_path, receipt)
    println(receipt["receipt_id"])
    println(
        "profiles=$(result.layer_profile_count) " *
        "artifacts=$(result.layer_artifact_count) " *
        "occurrences=$(result.layer_occurrence_count) " *
        "excluded_profiles=$(result.excluded_terminal_profile_count) " *
        "candidate_origin_support=$(result.candidate_proposal_origin_support_established) " *
        "released_origin_support=$(result.released_origin_support_established) " *
        "scientific_authority=$(result.scientific_authority)")
    receipt
end

end # module ScalarA1ReleaseIndependentLayer85ReplayDriver

if abspath(PROGRAM_FILE) == @__FILE__
    ScalarA1ReleaseIndependentLayer85ReplayDriver.main()
end
