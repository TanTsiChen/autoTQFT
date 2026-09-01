#!/usr/bin/env julia
"""Independently replay one or more physical flat-current CR-1 archives.

The driver is intentionally small: Python supplies one archive directory and
one or more exact manifest identities, while the Julia reader validates every
indexed byte, profile, dependency occurrence, and retained document join.  It
does not run category algebra or grant scientific, release, admission, writer,
or product authority.
"""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrentCR1Replay.jl"))
using .ScalarA1ReleaseIndependentCurrentCR1Replay

const CURRENT = ScalarA1ReleaseIndependentCurrentCR1Replay
const IR = CURRENT.IR

function main(arguments=ARGS)
    length(arguments) >= 2 || error(
        "usage: current_cr1_archive_independent_replay.jl " *
        "ARCHIVE_DIRECTORY MANIFEST_ID [MANIFEST_ID ...]")
    archive_directory = String(arguments[1])
    rows = Any[]
    for manifest_id in String.(arguments[2:end])
        resolved = CURRENT.replay_current_cr1_archive(
            archive_directory, manifest_id)
        resolved.manifest_id == manifest_id ||
            error("current CR-1 replay returned another manifest")
        resolved.registry["registry_id"] ==
                CURRENT.CURRENT_CR1_PROFILE_REGISTRY_ID ||
            error("current CR-1 replay selected another registry")
        resolved.external_profile_handlers_used === false ||
            error("current CR-1 replay used caller-selected profile handlers")
        push!(rows, Dict{String,Any}(
            "artifact_count" => length(resolved.references),
            "manifest_id" => manifest_id,
            "profile_registry_id" =>
                String(resolved.registry["registry_id"]),
            "root_count" => length(resolved.root_ids),
        ))
    end
    result = Dict{String,Any}(
        "archive_count" => length(rows),
        "archives" => rows,
        "category_algebra_recomputed" => false,
        "scientific_authority" => false,
        "release_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
    println(String(IR.canonical_stream_bytes(result)))
    result
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
