#!/usr/bin/env julia

module L0IncrementalAssociativityPerformanceQualificationRunner

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalExhaustionCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningQualification.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityQualification.jl"))
include(joinpath(
    @__DIR__, "src",
    "L0IncrementalAssociativityPerformanceQualification.jl"))

using .CanonicalIdentity: canonical_bytes, canonical_json
using .L0IncrementalAssociativityPerformanceQualification

const REPO = normpath(joinpath(@__DIR__, "..", ".."))
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
const FORBIDDEN_EXTERNAL_ENVIRONMENT = (
    "AUTOTQFT_EXTERNAL_DB_ROOT", "ANYONWIKI_DIR", "GANNONHOEHN_DIR",
    "KAC_ARCHIVE", "KAC_BIN", "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED", "KB_DIR",
)

mutable struct ProgressSink
    active::Bool
end

function _git(arguments...)
    command = Cmd(vcat(["git", "-C", REPO], String.(collect(arguments))))
    strip(read(command, String))
end

function _require_clean_snapshot(snapshot)
    _git("rev-parse", "HEAD") == snapshot ||
        error("performance qualification snapshot differs from HEAD")
    isempty(_git("status", "--porcelain", "--untracked-files=all")) ||
        error("performance qualification requires a clean worktree")
end

function _require_runtime()
    project = Base.active_project()
    project !== nothing || error("performance qualification has no project")
    realpath(project) ==
        realpath(joinpath(REPO, "prototype", "jl", "Project.toml")) ||
        error("performance qualification is using the wrong Julia project")
    length(DEPOT_PATH) == 1 ||
        error("performance qualification requires one Julia depot")
    isdir(only(DEPOT_PATH)) && !islink(only(DEPOT_PATH)) ||
        error("performance qualification Julia depot is unavailable or linked")
    LOAD_PATH == ["@", "@stdlib"] ||
        error("performance qualification requires JULIA_LOAD_PATH=@:@stdlib")
    Threads.nthreads() == 1 ||
        error("performance qualification requires one Julia thread")
end

function _fresh_external_output(path)
    output = abspath(String(path))
    ispath(output) && error("performance qualification output must be fresh")
    parent = dirname(output)
    isdir(parent) && !islink(parent) ||
        error("performance qualification output parent is unavailable or linked")
    target = joinpath(realpath(parent), basename(output))
    roots = (realpath(REPO), realpath(only(DEPOT_PATH)))
    separator = string(Base.Filesystem.path_separator)
    contains(root, candidate) =
        candidate == root || startswith(candidate, root * separator)
    any(root -> contains(root, target) || contains(target, root), roots) &&
        error("performance qualification output overlaps repo or depot")
    target
end

function _progress_callback()
    sink = ProgressSink(true)
    function emit(arm, ordinal, event)
        sink.active || return nothing
        equation_checks = hasproperty(event, :associativity_equation_checks) ?
            event.associativity_equation_checks : 0
        document = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => "category_l0",
            "context" =>
                "L0_INCREMENTAL_ASSOCIATIVITY_PERFORMANCE_QUALIFICATION",
            "phase" => "RANK8_FIXED_STRESS_SUBTREE_" * String(arm),
            "unit_kind" => "search_arm",
            "unit_id" => lowercase(String(arm)),
            "unit_ordinal" => ordinal,
            "unit_count" => 2,
            "state" => String(event.state),
            "message" =>
                "nodes=$(event.nodes) " *
                "associativity_prunes=$(event.associativity_prunes) " *
                "canonical_prunes=$(event.canonical_prunes) " *
                "incremental_equation_checks=$(equation_checks)",
            "scientific_authority" => false,
            "execution_authority" => false,
            "resume_authority" => false,
            "standalone_authority" => false,
        )
        try
            write(stderr, PROGRESS_PREFIX, canonical_json(document), "\n")
            flush(stderr)
        catch error
            if error isa InterruptException || error isa OutOfMemoryError
                rethrow()
            end
            sink.active = false
        end
        nothing
    end
    emit
end

function _write_new(path, document)
    raw = canonical_bytes(document)
    flags = Base.JL_O_WRONLY | Base.JL_O_CREAT | Base.JL_O_EXCL |
        Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW
    io = Base.Filesystem.open(path, flags, 0o600)
    try
        write(io, raw)
        flush(io)
        ccall(:fsync, Cint, (Cint,), fd(io)) == 0 ||
            error("cannot fsync performance qualification")
    finally
        close(io)
    end
    parent = Base.Filesystem.open(
        dirname(path), Base.JL_O_RDONLY | Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW)
    try
        ccall(:fsync, Cint, (Cint,), fd(parent)) == 0 ||
            error("cannot fsync performance qualification parent")
    finally
        close(parent)
    end
end

function main(arguments=ARGS)
    length(arguments) == 4 && arguments[3] == "--code-snapshot" ||
        error("usage: performance-qualification <campaign-root> <output> --code-snapshot <sha>")
    campaign_root = abspath(String(arguments[1]))
    output = String(arguments[2])
    snapshot = String(arguments[4])
    present = sort!([
        name for name in FORBIDDEN_EXTERNAL_ENVIRONMENT if haskey(ENV, name)
    ])
    isempty(present) || error(
        "performance qualification forbids external data inputs: " *
        join(present, ", "))
    _require_runtime()
    _require_clean_snapshot(snapshot)
    target = _fresh_external_output(output)
    document = build_performance_qualification(
        campaign_root, snapshot; progress_callback=_progress_callback())
    _require_clean_snapshot(snapshot)
    _write_new(target, document)
    reopened = load_performance_qualification(target, campaign_root, snapshot)
    canonical_json(reopened) == canonical_json(document) ||
        error("durable performance qualification reopen differs")
    write(stdout, canonical_json(Dict{String,Any}(
        "schema" => PERFORMANCE_SCHEMA,
        "qualification_id" => document["qualification_id"],
        "output" => target,
        "candidate_faster_observed" =>
            document["body"]["comparison"]["candidate_faster_observed"],
        "candidate_activated" => false,
        "scientific_authority" => false,
        "exhaustion_authority" => false,
    )), "\n")
    flush(stdout)
end

main()

end
