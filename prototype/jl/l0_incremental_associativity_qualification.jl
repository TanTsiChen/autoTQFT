#!/usr/bin/env julia
"""Run the exact ranks-two-through-seven incremental-associativity qualification.

Usage:
  julia l0_incremental_associativity_qualification.jl <fresh-output> \
    --code-snapshot <full-git-sha> --lean-executable <exact-lean>

Progress is best-effort canonical JSON on stderr.  The sole output is an
authority-free, source/runtime-bound qualification document.
"""
module L0IncrementalAssociativityQualificationRunner

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningQualification.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityQualification.jl"))

using .CanonicalIdentity: canonical_json
using .L0IncrementalAssociativityQualification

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
        error("incremental qualification snapshot differs from HEAD")
    isempty(_git("status", "--porcelain", "--untracked-files=all")) ||
        error("incremental qualification requires a clean worktree")
end

function _require_runtime()
    project = Base.active_project()
    project !== nothing || error("incremental qualification has no project")
    realpath(project) ==
        realpath(joinpath(REPO, "prototype", "jl", "Project.toml")) ||
        error("incremental qualification is using the wrong Julia project")
    length(DEPOT_PATH) == 1 ||
        error("incremental qualification requires one Julia depot")
    isdir(only(DEPOT_PATH)) && !islink(only(DEPOT_PATH)) ||
        error("incremental qualification Julia depot is unavailable or linked")
    LOAD_PATH == ["@", "@stdlib"] ||
        error("incremental qualification requires JULIA_LOAD_PATH=@:@stdlib")
    Threads.nthreads() == 1 ||
        error("incremental qualification requires one Julia thread")
end

function _fresh_external_output(path)
    output = abspath(String(path))
    ispath(output) && error("incremental qualification output must be fresh")
    parent = dirname(output)
    isdir(parent) && !islink(parent) ||
        error("incremental qualification output parent is unavailable or linked")
    target = joinpath(realpath(parent), basename(output))
    roots = (realpath(REPO), realpath(only(DEPOT_PATH)))
    separator = string(Base.Filesystem.path_separator)
    contains(root, candidate) =
        candidate == root || startswith(candidate, root * separator)
    any(root -> contains(root, target) || contains(target, root), roots) &&
        error("incremental qualification output overlaps repo or depot")
    target
end

function _progress_callback()
    sink = ProgressSink(true)
    function emit(event)
        sink.active || return nothing
        document = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => "category_l0",
            "context" => "L0_INCREMENTAL_ASSOCIATIVITY_QUALIFICATION",
            "phase" => "COMPLETE_PREDECESSOR_DIFFERENTIAL",
            "unit_kind" => "categorical_rank",
            "unit_id" => "rank-$(event.rank)",
            "unit_ordinal" => event.rank - 1,
            "unit_count" => 6,
            "state" => String(event.state),
            "message" =>
                "rank=$(event.rank) " *
                "layout=$(event.layout_ordinal)/$(event.layout_count) " *
                "subtree=$(event.subtree_ordinal)/$(event.subtree_count) " *
                "nodes=$(event.nodes) " *
                "associativity_prunes=$(event.associativity_prunes) " *
                "canonical_prunes=$(event.canonical_prunes) " *
                "incremental_equation_checks=$(event.associativity_equation_checks)",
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

function _fsync_parent(path)
    handle = Base.Filesystem.open(
        dirname(path),
        Base.JL_O_RDONLY | Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW)
    try
        ccall(:fsync, Cint, (Cint,), fd(handle)) == 0 ||
            error("cannot fsync incremental qualification output parent")
    finally
        close(handle)
    end
end

function main(arguments=ARGS)
    length(arguments) == 5 &&
        arguments[2] == "--code-snapshot" &&
        arguments[4] == "--lean-executable" ||
        error("expected output --code-snapshot <sha> --lean-executable <path>")
    output = String(arguments[1])
    snapshot = String(arguments[3])
    lean = String(arguments[5])
    present = sort!([
        name for name in FORBIDDEN_EXTERNAL_ENVIRONMENT if haskey(ENV, name)
    ])
    isempty(present) ||
        error("incremental qualification forbids external data inputs: " *
              join(present, ", "))
    _require_runtime()
    _require_clean_snapshot(snapshot)
    target = _fresh_external_output(output)
    qualification = build_qualification(
        snapshot, lean; progress_callback=_progress_callback())
    _require_clean_snapshot(snapshot)
    write_qualification(target, qualification)
    _fsync_parent(target)
    loaded = load_qualification(target)
    canonical_json(loaded) == canonical_json(qualification) ||
        error("incremental qualification durable reopen differs")
    write(stdout, canonical_json(Dict{String,Any}(
        "schema" =>
            "l0-incremental-associativity-qualification-run@v1-candidate",
        "qualification_id" => qualification["qualification_id"],
        "output" => target,
        "candidate_activated" => false,
        "scientific_authority" => false,
        "exhaustion_authority" => false,
        "release_authority" => false,
    )), "\n")
    flush(stdout)
end

main()

end
