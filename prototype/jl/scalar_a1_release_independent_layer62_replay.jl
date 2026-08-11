#!/usr/bin/env julia
"""Replay the independently implemented first 62 terminal profiles.

The output path is write-once: an absent path is created exclusively, an
existing regular file is accepted only when its bytes are already identical,
and different existing bytes are never replaced.
"""
module ScalarA1ReleaseIndependentLayer62ReplayDriver

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer62Replay.jl"))
using .ScalarA1ReleaseIndependentLayer62Replay

const REPLAY = ScalarA1ReleaseIndependentLayer62Replay

_reject(message) = throw(REPLAY.Layer62ReplayRejected(String(message)))

function _existing_bytes_match(path, raw)
    ispath(path) || return false
    islink(path) && _reject("layer-62 receipt output cannot be a symbolic link")
    isfile(path) || _reject(
        "layer-62 receipt output exists but is not a regular file")
    read(path) == raw || _reject(
        "layer-62 receipt output exists with different bytes; refusing overwrite")
    true
end

function _publish_once(path, receipt)
    selected = abspath(String(path))
    parent = dirname(selected)
    isdir(parent) && !islink(parent) || _reject(
        "layer-62 receipt output parent must be a real existing directory")
    raw = REPLAY.IR.canonical_stream_bytes(
        REPLAY.validate_layer62_receipt(receipt))
    _existing_bytes_match(selected, raw) && return selected
    islink(selected) && _reject(
        "layer-62 receipt output cannot be a symbolic link")
    io = try
        Base.Filesystem.open(
            selected,
            Base.JL_O_WRONLY | Base.JL_O_CREAT | Base.JL_O_EXCL |
            Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW,
            0o600)
    catch error
        _existing_bytes_match(selected, raw) && return selected
        _reject("layer-62 receipt could not be created exclusively: " *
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
        "layer-62 receipt bytes changed during publication")
    selected
end

function main(arguments=ARGS)
    length(arguments) == 2 || _reject(
        "usage: scalar_a1_release_independent_layer62_replay.jl " *
        "ARCHIVE_DIRECTORY RECEIPT_OUTPUT")
    archive_directory, output_path = String.(arguments)
    result = REPLAY.replay_terminal_layer62(archive_directory)
    receipt = REPLAY.layer62_receipt(result)
    _publish_once(output_path, receipt)
    println(receipt["receipt_id"])
    println(
        "profiles=$(result.layer_profile_count) " *
        "artifacts=$(result.layer_artifact_count) " *
        "occurrences=$(result.layer_occurrence_count) " *
        "admission_manifest_instances=" *
        "$(result.terminal_admission_manifest_instance_count) " *
        "excluded_profiles=$(result.excluded_terminal_profile_count) " *
        "scientific_authority=$(result.scientific_authority)")
    receipt
end

end # module ScalarA1ReleaseIndependentLayer62ReplayDriver

if abspath(PROGRAM_FILE) == @__FILE__
    ScalarA1ReleaseIndependentLayer62ReplayDriver.main()
end
