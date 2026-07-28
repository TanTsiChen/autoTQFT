#!/usr/bin/env julia
"""Governed durable L0 exhaustion campaign.

Usage:
  julia l0_exhaustion_campaign.jl run <rank> <artifact-root>
      --code-snapshot <full-git-sha>
      [--prefix-depth <n>]
      [--operational-max-new-subtrees <n>]
  julia l0_exhaustion_campaign.jl replay <artifact-root> [replay-output]
  julia l0_exhaustion_campaign.jl status <artifact-root>

The operational subtree stop defaults to zero (disabled).  A positive value
creates only a resumable partial checkpoint and can never issue an exhaustion
claim.  The artifact root is campaign evidence, not the canonical ``rings/``
tree; promotion requires the governed product writer after replay.
"""

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))

using .L0Exhaustion
import JSON

const REPO = normpath(joinpath(@__DIR__, "..", ".."))
# Seven external-source variables plus the internal prior-product KB_DIR are
# all forbidden blind inputs, although KB_DIR is not itself an external source.
const FORBIDDEN_BLIND_INPUT_ENVIRONMENT = [
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
    "KB_DIR",
]

function option(args, name; default = nothing)
    indices = findall(==(name), args)
    length(indices) <= 1 || error("option $name is repeated")
    isempty(indices) && return default
    index = only(indices)
    index < length(args) || error("option $name lacks a value")
    args[index + 1]
end

function _git(arguments...)
    command = Cmd(vcat(
        ["git", "-C", REPO],
        String.(collect(arguments))))
    strip(read(command, String))
end

function require_clean_snapshot(snapshot)
    current = _git("rev-parse", "HEAD")
    current == snapshot ||
        error("code snapshot differs from the current Git HEAD")
    isempty(_git("status", "--porcelain", "--untracked-files=all")) ||
        error(
            "governed L0 campaigns require a clean tracked and untracked "
            * "working tree; use an external artifact root")
end

function require_source_blind_environment()
    present = sort!([
        name for name in FORBIDDEN_BLIND_INPUT_ENVIRONMENT
        if haskey(ENV, name)
    ])
    isempty(present) ||
        error(
            "governed L0 generation/replay requires every forbidden blind "
            * "input environment variable to be absent: " * join(present, ", "))
end

function refuse_canonical_target(path)
    target = normpath(abspath(path))
    for guarded in (
            joinpath(REPO, "rings"),
            joinpath(REPO, "kb"),
            joinpath(REPO, "prototype", "fixtures"),
            joinpath(REPO, "tasks"))
        root = realpath(guarded)
        if target == root ||
                startswith(target, root * Base.Filesystem.path_separator)
            error(
                "campaign artifacts cannot write directly into a canonical "
                * "data tree")
        end
    end
end

function parse_nonnegative(raw, label)
    value = tryparse(Int, String(raw))
    value !== nothing && value >= 0 ||
        error("$label must be a nonnegative integer")
    value
end

function main(args)
    isempty(args) && error("missing L0 exhaustion action")
    action = args[1]
    if action == "run"
        length(args) >= 4 ||
            error("run requires rank, artifact root, and options")
        rank = tryparse(Int, args[2])
        rank !== nothing && rank >= 1 ||
            error("rank must be a positive integer")
        root = abspath(args[3])
        snapshot = option(args, "--code-snapshot")
        snapshot === nothing &&
            error("--code-snapshot is required")
        depth = parse_nonnegative(
            option(
                args,
                "--prefix-depth";
                default = string(Enumerate.PREFIX_DEPTH)),
            "prefix depth")
        stop = parse_nonnegative(
            option(
                args,
                "--operational-max-new-subtrees";
                default = "0"),
            "operational subtree stop")
        require_source_blind_environment()
        require_clean_snapshot(snapshot)
        refuse_canonical_target(root)
        plan = build_plan(
            rank;
            prefix_depth = depth,
            code_snapshot = snapshot)
        index = run_campaign(
            plan,
            root;
            operational_max_new_subtrees = stop)
        JSON.print(stdout, index)
        write(stdout, "\n")
    elseif action == "replay"
        2 <= length(args) <= 3 ||
            error("replay requires artifact root and optional output")
        root = abspath(args[2])
        plan = load_canonical_document(joinpath(root, "plan.json"))
        require_source_blind_environment()
        require_clean_snapshot(String(plan["code_snapshot"]))
        result = replay_exhaustion(plan, root)
        output =
            length(args) == 3 ?
                abspath(args[3]) :
                joinpath(root, "replay.json")
        refuse_canonical_target(output)
        write_replay(output, result)
        JSON.print(stdout, Dict(
            "schema" => result["schema"],
            "rank" => result["rank"],
            "claim_grade" => result["claim_grade"],
            "accepted_ring_count" =>
                result["accepted_ring_count"],
            "accepted_ring_list_sha256" =>
                result["accepted_ring_list_sha256"],
            "output" => basename(output),
        ))
        write(stdout, "\n")
    elseif action == "status"
        length(args) == 2 ||
            error("status requires exactly one artifact root")
        index = load_canonical_document(
            joinpath(abspath(args[2]), "index.json"))
        JSON.print(stdout, index)
        write(stdout, "\n")
    else
        error("unknown L0 exhaustion action $action")
    end
end

main(ARGS)
