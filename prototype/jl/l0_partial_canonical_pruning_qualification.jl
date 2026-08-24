#!/usr/bin/env julia
"""Run the exact ranks-two-through-seven partial-canonical qualification.

Usage:
  julia l0_partial_canonical_pruning_qualification.jl \
      <fresh-external-output-file> --code-snapshot <full-git-sha>

Progress is best-effort canonical JSON on stderr.  The sole output file is a
canonical, source- and runtime-bound, authority-free qualification document.
"""
module L0PartialCanonicalPruningQualificationRunner

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningQualification.jl"))

using .CanonicalIdentity: canonical_json
using .L0PartialCanonicalPruningQualification

const REPO = normpath(joinpath(@__DIR__, "..", ".."))
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
const FORBIDDEN_EXTERNAL_ENVIRONMENT = (
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
    "KB_DIR",
)

mutable struct ProgressSink
    active::Bool
    ordinal::Int
end

function _git(arguments...)
    command = Cmd(vcat(["git", "-C", REPO], String.(collect(arguments))))
    strip(read(command, String))
end

function _require_clean_snapshot(snapshot)
    _git("rev-parse", "HEAD") == snapshot ||
        error("qualification code snapshot differs from HEAD")
    isempty(_git("status", "--porcelain", "--untracked-files=all")) ||
        error("qualification requires a completely clean worktree")
end

function _require_runtime()
    project = Base.active_project()
    project !== nothing || error("qualification has no active Julia project")
    realpath(project) == realpath(joinpath(REPO, "prototype", "jl", "Project.toml")) ||
        error("qualification is using the wrong Julia project")
    length(DEPOT_PATH) == 1 ||
        error("qualification requires exactly one Julia depot")
    isdir(only(DEPOT_PATH)) && !islink(only(DEPOT_PATH)) ||
        error("qualification Julia depot is unavailable or linked")
    LOAD_PATH == ["@", "@stdlib"] ||
        error("qualification requires JULIA_LOAD_PATH=@:@stdlib")
    Threads.nthreads() == 1 ||
        error("qualification requires exactly one Julia thread")
    nothing
end

function _external_fresh_output(path)
    output = abspath(String(path))
    ispath(output) && error("qualification output must be fresh")
    islink(output) && error("qualification output cannot be a symbolic link")
    parent = dirname(output)
    isdir(parent) && !islink(parent) ||
        error("qualification output parent is unavailable or linked")
    resolved_parent = realpath(parent)
    resolved_repo = realpath(REPO)
    resolved_depot = realpath(only(DEPOT_PATH))
    target = joinpath(resolved_parent, basename(output))
    separator = string(Base.Filesystem.path_separator)
    contains(root, candidate) =
        candidate == root || startswith(candidate, root * separator)
    any(root -> contains(root, target) || contains(target, root),
        (resolved_repo, resolved_depot)) &&
        error("qualification output must be external to repo and depot")
    target
end

function _progress_callback()
    sink = ProgressSink(true, 0)
    function emit(event)
        sink.active || return nothing
        sink.ordinal += 1
        document = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => "category_l0",
            "context" => "L0_PARTIAL_CANONICAL_QUALIFICATION",
            "phase" => "COMPLETE_TREE_DIFFERENTIAL",
            "unit_kind" => "categorical_rank",
            "unit_id" => "rank-$(event.rank)",
            "unit_ordinal" => event.rank - 1,
            "unit_count" => 6,
            "state" => String(event.state),
            "message" =>
                "event=" * string(sink.ordinal) *
                " rank=" * string(event.rank) *
                " layout=" * string(event.layout_ordinal) * "/" *
                    string(event.layout_count) *
                " subtree=" * string(event.subtree_ordinal) * "/" *
                    string(event.subtree_count) *
                " baseline_nodes=" * string(event.baseline_nodes) *
                " candidate_nodes=" * string(event.candidate_nodes) *
                " canonical_prunes=" * string(event.canonical_prunes),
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
            error("cannot fsync qualification output parent")
    finally
        close(handle)
    end
end

function main(arguments=ARGS)
    length(arguments) == 3 && arguments[2] == "--code-snapshot" ||
        error("expected output and --code-snapshot <full-git-sha>")
    output = String(arguments[1])
    snapshot = String(arguments[3])
    present = sort!([
        name for name in FORBIDDEN_EXTERNAL_ENVIRONMENT if haskey(ENV, name)
    ])
    isempty(present) ||
        error("qualification forbids external database inputs: " *
              join(present, ", "))
    _require_runtime()
    _require_clean_snapshot(snapshot)
    target = _external_fresh_output(output)
    qualification = build_qualification(
        snapshot; progress_callback=_progress_callback())
    _require_clean_snapshot(snapshot)
    write_qualification(target, qualification)
    _fsync_parent(target)
    loaded = load_qualification(target)
    canonical_json(loaded) == canonical_json(qualification) ||
        error("durable qualification reopen differs")
    write(stdout, canonical_json(Dict{String,Any}(
        "schema" => "l0-partial-canonical-pruning-qualification-run@v1-candidate",
        "qualification_id" => qualification["qualification_id"],
        "output" => target,
        "scientific_authority" => false,
        "activation_authority" => false,
        "release_authority" => false,
    )), "\n")
    flush(stdout)
end

main()

end
