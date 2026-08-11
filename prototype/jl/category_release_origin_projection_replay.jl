#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "CategoryReleaseOriginProjection.jl"))
using .CategoryReleaseOriginProjection

const PROJECTION = CategoryReleaseOriginProjection

function _reject(message)
    throw(PROJECTION.OriginProjectionRejected(String(message)))
end

function _publish_new(path, document)
    selected = abspath(String(path))
    (ispath(selected) || islink(selected)) &&
        _reject("origin projection output already exists")
    parent = dirname(selected)
    isdir(parent) && !islink(parent) ||
        _reject("origin projection output parent is not a real directory")
    raw = PROJECTION.canonical_stream_bytes(document)
    io = try
        Base.Filesystem.open(
            selected,
            Base.JL_O_WRONLY | Base.JL_O_CREAT | Base.JL_O_EXCL |
            Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW,
            0o600)
    catch error
        _reject("origin projection output could not be created exclusively: " *
                sprint(showerror, error))
    end
    try
        write(io, raw)
        flush(io)
    finally
        close(io)
    end
    selected
end

function main(arguments=ARGS)
    length(arguments) == 4 || _reject(
        "usage: category_release_origin_projection_replay.jl " *
        "ARCHIVE_DIRECTORY MANIFEST_ID SUPPORT_JSON NEW_RESULT_JSON")
    archive, manifest_id, support, output = String.(arguments)
    result = PROJECTION.verify_archive_projection(
        archive, manifest_id, support)
    _publish_new(output, result)
    println(result["replay_id"])
    result
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
