#!/usr/bin/env julia

"""Persistent untrusted scalar F/R proposal worker.

The worker amortizes Julia/package startup only.  Every command loads one
immutable exact input and executes the existing ``propose`` function in full.
It owns no validity, coverage, equivalence, identity, or product authority.
An unexpected exception terminates the worker so later requests cannot inherit
unexamined mutable state.
"""

include(joinpath(@__DIR__, "scientific_scalar_category_proposal_driver.jl"))

const PROPOSAL_CAMPAIGN_COMMAND_SCHEMA =
    "scientific-scalar-category-proposal-campaign-command@v1-candidate"

function _campaign_path(root, value; must_exist)
    value isa String && !isempty(value) ||
        error("proposal campaign path is absent")
    direct = abspath(value)
    relative = relpath(direct, root)
    (relative == ".." || startswith(relative, "../") ||
     startswith(relative, "..\\")) &&
        error("proposal campaign path escapes its session root")
    if must_exist
        isfile(direct) || error("proposal campaign input is absent")
        realpath(direct) == direct ||
            error("proposal campaign input traverses a symlink")
    else
        ispath(direct) && error("proposal campaign output already exists")
        parent = dirname(direct)
        isdir(parent) || error("proposal campaign output parent is absent")
        realpath(parent) == parent ||
            error("proposal campaign output parent traverses a symlink")
    end
    direct
end

function _campaign_command(line, root)
    command = JSON.parse(line)
    command isa AbstractDict || error("proposal campaign command is not an object")
    Set(keys(command)) == Set([
        "schema", "command", "request_id", "mode", "input_path",
        "output_path"]) ||
        error("proposal campaign command fields changed")
    command["schema"] == PROPOSAL_CAMPAIGN_COMMAND_SCHEMA ||
        error("unsupported proposal campaign command schema")
    command["command"] in ("propose", "close") ||
        error("unsupported proposal campaign command")
    request_id = command["request_id"]
    request_id isa String && occursin(r"^[a-z0-9-]+$", request_id) ||
        error("proposal campaign request identity is invalid")
    if command["command"] == "close"
        command["mode"] === nothing ||
            error("proposal campaign close command supplied a mode")
        command["input_path"] === nothing ||
            error("proposal campaign close command supplied an input")
        command["output_path"] === nothing ||
            error("proposal campaign close command supplied an output")
        return command
    end
    command["mode"] in ("fusion", "braiding") ||
        error("persistent proposal campaign supports direct F/R only")
    command["input_path"] = _campaign_path(
        root, command["input_path"]; must_exist = true)
    command["output_path"] = _campaign_path(
        root, command["output_path"]; must_exist = false)
    command
end

"""Route every persistent worker's operational solver stream through stdout.

Persistent workers own a line-oriented stdout protocol which the Python
campaign reader already separates from result markers.  One-shot drivers do
not call this helper and therefore retain their single-result stdout contract.
"""
function _configure_persistent_solver_progress()
    # This worker owns a line-oriented stdout protocol.  Route the otherwise
    # stderr-only operational GB events into that controlled channel so the
    # Python campaign can persist and analyze them while one-shot drivers keep
    # stdout as a single science JSON document.
    Solve.C4_EXACT_GB_PROGRESS_IO[] = stdout
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    nothing
end

function main_campaign()
    length(ARGS) == 1 || error(
        "usage: scientific_scalar_category_proposal_campaign_driver.jl SESSION_ROOT")
    session_root = realpath(ARGS[1])
    isdir(session_root) || error("proposal campaign session root is absent")
    _configure_persistent_solver_progress()
    println("AUTOTQFT_PROPOSAL_CAMPAIGN_READY direct-fr")
    flush(stdout)
    for line in eachline(stdin)
        command = _campaign_command(line, session_root)
        request_id = command["request_id"]
        if command["command"] == "close"
            println("AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED " * request_id)
            flush(stdout)
            return
        end
        result = proposal_request(command["mode"], command["input_path"])
        ispath(command["output_path"]) &&
            error("proposal campaign output appeared before write")
        open(command["output_path"], "w") do handle
            write(handle, Solve.canonical_json(result))
        end
        println("AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT " * request_id)
        flush(stdout)
    end
    error("proposal campaign command stream ended without explicit close")
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main_campaign()
