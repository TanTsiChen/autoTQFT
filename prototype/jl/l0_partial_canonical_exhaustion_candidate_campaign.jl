#!/usr/bin/env julia
"""Governed no-authority runner for the resumable enum@v2 candidate.

Usage:
  julia l0_partial_canonical_exhaustion_candidate_campaign.jl run \
      <rank> <external-artifact-root> --code-snapshot <full-git-sha> \
      [--prefix-depth <n>] [--operational-max-new-subtrees <n>]
  julia l0_partial_canonical_exhaustion_candidate_campaign.jl \
      run-incremental-v3 <rank> <external-artifact-root> \
      --code-snapshot <full-git-sha> [--prefix-depth <n>] \
      [--operational-max-new-subtrees <n>]
  julia l0_partial_canonical_exhaustion_candidate_campaign.jl replay \
      <external-artifact-root> [replay-output]
  julia l0_partial_canonical_exhaustion_candidate_campaign.jl status \
      <external-artifact-root>

Only a complete, deeply validated subtree is reusable.  Progress is a
best-effort stderr observation with exact subtree denominators; stdout remains
one canonical JSON result.  This candidate never grants exhaustion, release,
writer, product, resume, or standalone authority.
"""
module L0PartialCanonicalExhaustionCandidateCampaign

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(@__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(@__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalExhaustionCandidate.jl"))

using .CanonicalIdentity: canonical_json
using .Enumerate
using .L0PartialCanonicalExhaustionCandidate

const REPO = normpath(joinpath(@__DIR__, "..", ".."))
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
const MAX_CANDIDATE_THREADS = 4
const FORBIDDEN_BLIND_INPUT_ENVIRONMENT = (
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
    "KB_DIR",
)
const THREAD_VARIABLES = (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)

mutable struct ProgressSink
    active::Bool
end

function _git(arguments...)
    command = Cmd(vcat(["git", "-C", REPO], String.(collect(arguments))))
    strip(read(command, String))
end

function _parse_nonnegative(raw, label)
    value = tryparse(Int, String(raw))
    value !== nothing && value >= 0 ||
        error(label * " must be a nonnegative integer")
    value
end

function _parse_options(tokens, allowed)
    iseven(length(tokens)) || error("candidate option lacks a value")
    result = Dict{String,String}()
    for index in 1:2:length(tokens)
        name = String(tokens[index])
        name in allowed || error("unknown candidate option " * name)
        haskey(result, name) && error("candidate option is repeated: " * name)
        result[name] = String(tokens[index + 1])
    end
    result
end

function _require_clean_snapshot(snapshot)
    current = _git("rev-parse", "HEAD")
    current == snapshot || error("candidate code snapshot differs from HEAD")
    isempty(_git("status", "--porcelain", "--untracked-files=all")) ||
        error("candidate campaign requires a completely clean worktree")
end

function _require_source_blind_environment()
    present = sort!([
        name for name in FORBIDDEN_BLIND_INPUT_ENVIRONMENT if haskey(ENV, name)
    ])
    isempty(present) || error(
        "candidate campaign forbids external database inputs: " *
        join(present, ", "))
end

function _require_runtime()
    project = Base.active_project()
    project !== nothing || error("candidate campaign has no active project")
    realpath(project) == realpath(joinpath(REPO, "prototype", "jl", "Project.toml")) ||
        error("candidate campaign is using the wrong Julia project")
    length(DEPOT_PATH) == 1 ||
        error("candidate campaign requires exactly one Julia depot")
    depot = only(DEPOT_PATH)
    islink(depot) && error("candidate Julia depot is a symbolic link")
    isdir(depot) || error("candidate Julia depot is missing")
    LOAD_PATH == ["@", "@stdlib"] ||
        error("candidate campaign requires JULIA_LOAD_PATH=@:@stdlib")
    1 <= Threads.nthreads() <= MAX_CANDIDATE_THREADS ||
        error("candidate campaign permits between one and four Julia threads")
    get(ENV, "JULIA_NUM_THREADS", "") == string(Threads.nthreads()) ||
        error("JULIA_NUM_THREADS must exactly name the active thread count")
    for name in THREAD_VARIABLES
        get(ENV, name, "1") == "1" ||
            error("candidate campaign requires " * name * "=1 or unset")
    end
    options = Base.JLOptions()
    options.startupfile == 2 ||
        error("candidate campaign requires --startup-file=no")
    options.historyfile == 0 ||
        error("candidate campaign requires --history-file=no")
    nothing
end

function _resolved_target(path)
    selected = abspath(String(path))
    islink(selected) && error("candidate output cannot be a symbolic link")
    if ispath(selected)
        return realpath(selected)
    end
    parent = dirname(selected)
    islink(parent) && error("candidate output parent cannot be a symbolic link")
    isdir(parent) || error("candidate output parent is missing")
    joinpath(realpath(parent), basename(selected))
end

function _contains(root, candidate)
    candidate == root || startswith(
        candidate, root * string(Base.Filesystem.path_separator))
end

function _require_external_target(path)
    target = _resolved_target(path)
    guarded = [realpath(REPO), realpath(only(DEPOT_PATH))]
    any(root -> _contains(root, target) || _contains(target, root), guarded) &&
        error("candidate output must be disjoint from repository and depot")
    target
end

function _write_stdout(document)
    write(stdout, canonical_json(document), "\n")
    flush(stdout)
end

function _progress_callback()
    sink = ProgressSink(true)
    function emit(event)
        sink.active || return nothing
        document = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => "category_l0",
            "context" => "L0_PARTIAL_CANONICAL_" * String(event.context),
            "phase" => String(event.phase),
            "unit_kind" => String(event.unit_kind),
            "unit_id" => String(event.unit_id),
            "unit_ordinal" => Int(event.unit_ordinal),
            "unit_count" => Int(event.unit_count),
            "state" => String(event.state),
            "message" =>
                "layout=" * string(event.layout_index) *
                " subtree=" * string(event.subtree_index) *
                " nodes=" * string(event.nodes) *
                " associativity_prunes=" *
                    string(event.associativity_prunes) *
                " canonical_prunes=" * string(event.canonical_prunes) *
                " leaves=" * string(event.leaves) *
                " accepts=" * string(event.accepts),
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

function _prepare(snapshot)
    _require_source_blind_environment()
    _require_runtime()
    _require_clean_snapshot(snapshot)
end

function main(arguments=ARGS)
    isempty(arguments) && error("missing candidate campaign action")
    action = String(arguments[1])
    if action in ("run", "run-incremental-v3")
        length(arguments) >= 5 ||
            error("run requires rank, root, and --code-snapshot")
        rank = tryparse(Int, String(arguments[2]))
        rank !== nothing && rank >= 1 || error("rank must be positive")
        root = _require_external_target(arguments[3])
        options = _parse_options(
            arguments[4:end],
            ("--code-snapshot", "--prefix-depth",
             "--operational-max-new-subtrees"))
        snapshot = get(options, "--code-snapshot", nothing)
        snapshot !== nothing || error("--code-snapshot is required")
        depth = _parse_nonnegative(
            get(options, "--prefix-depth", string(Enumerate.PREFIX_DEPTH)),
            "prefix depth")
        stop = _parse_nonnegative(
            get(options, "--operational-max-new-subtrees", "0"),
            "operational subtree stop")
        _prepare(snapshot)
        plan = action == "run-incremental-v3" ?
            build_incremental_plan(
                rank;
                prefix_depth=depth,
                code_snapshot=String(snapshot)) :
            build_plan(
                rank;
                prefix_depth=depth,
                code_snapshot=String(snapshot))
        _write_stdout(run_campaign(
            plan,
            root;
            operational_max_new_subtrees=stop,
            progress_callback=_progress_callback()))
    elseif action == "replay"
        2 <= length(arguments) <= 3 ||
            error("replay requires a root and optional output")
        root = _require_external_target(arguments[2])
        plan = load_canonical_document(joinpath(root, "plan.json"))
        _prepare(String(plan["code_snapshot"]))
        result = replay_candidate(
            plan, root; progress_callback=_progress_callback())
        output = length(arguments) == 3 ?
            _require_external_target(arguments[3]) : joinpath(root, "replay.json")
        write_replay(output, result)
        _write_stdout(Dict{String,Any}(
            "schema" => result["schema"],
            "rank" => result["rank"],
            "accepted_ring_count" => result["accepted_ring_count"],
            "accepted_ring_list_sha256" =>
                result["accepted_ring_list_sha256"],
            "claim_grade" => result["claim_grade"],
            "authorities" => result["authorities"],
            "output" => basename(output),
        ))
    elseif action == "status"
        length(arguments) == 2 || error("status requires exactly one root")
        root = _require_external_target(arguments[2])
        plan = load_canonical_document(joinpath(root, "plan.json"))
        _prepare(String(plan["code_snapshot"]))
        _write_stdout(campaign_status(plan, root))
    else
        error("unknown candidate campaign action " * action)
    end
end

end

if abspath(PROGRAM_FILE) == abspath(@__FILE__)
    L0PartialCanonicalExhaustionCandidateCampaign.main(ARGS)
end
