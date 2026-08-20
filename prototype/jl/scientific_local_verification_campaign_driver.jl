#!/usr/bin/env julia

"""Persistent process-local C1/C4/C5 worker for immutable batches.

This is an execution-topology successor to the one-shot batch driver.  It
reuses only the loaded Julia/package/runtime process.  Every request is still
an immutable batch and ``verify_batch`` still constructs a fresh exact-N C1
cache, evaluates every eligible F through complete C4, and evaluates every
eligible parent-bound R through complete C5.  Unexpected exceptions terminate
the worker so a later request cannot inherit unproved backend state.
"""

include(joinpath(@__DIR__, "scientific_local_verification_batch_driver.jl"))

const CAMPAIGN_COMMAND_SCHEMA =
    "scientific-local-verification-campaign-command@v1-candidate"
const CAMPAIGN_BATCH_SCHEMA =
    "scientific-local-verification-campaign-batch@v1-candidate"
const CAMPAIGN_BATCH_SCOPE =
    "one_immutable_batch_in_one_bound_persistent_exact_worker"

function _within_root(root, path; must_exist)
    path isa String && !isempty(path) ||
        error("campaign worker path is absent")
    direct = abspath(path)
    relative = relpath(direct, root)
    (relative == ".." || startswith(relative, "../") ||
     startswith(relative, "..\\")) &&
        error("campaign worker path escapes its session root")
    if must_exist
        isfile(direct) || error("campaign worker input file is absent")
        realpath(direct) == direct ||
            error("campaign worker input traverses a symlink")
    else
        ispath(direct) && error("campaign worker output already exists")
        parent = dirname(direct)
        isdir(parent) || error("campaign worker output parent is absent")
        realpath(parent) == parent ||
            error("campaign worker output parent traverses a symlink")
    end
    direct
end

function _command(line, session_root)
    command = JSON.parse(line)
    command isa AbstractDict || error("campaign command is not an object")
    Set(keys(command)) == Set([
        "schema", "command", "request_id", "request_path", "output_path"]) ||
        error("campaign command fields changed")
    command["schema"] == CAMPAIGN_COMMAND_SCHEMA ||
        error("unsupported campaign command schema")
    command["command"] in ("verify", "close") ||
        error("unsupported campaign worker command")
    request_id = command["request_id"]
    request_id isa String && occursin(r"^[a-z0-9-]+$", request_id) ||
        error("campaign request identity is invalid")
    if command["command"] == "close"
        command["request_path"] === nothing ||
            error("close command supplied a request path")
        command["output_path"] === nothing ||
            error("close command supplied an output path")
        return command
    end
    command["request_path"] = _within_root(
        session_root, command["request_path"]; must_exist = true)
    command["output_path"] = _within_root(
        session_root, command["output_path"]; must_exist = false)
    command
end

function _campaign_batch(legacy)
    diagnostics = legacy["diagnostics"]
    Dict{String,Any}(
        "schema" => CAMPAIGN_BATCH_SCHEMA,
        "scope" => CAMPAIGN_BATCH_SCOPE,
        "mode" => legacy["mode"],
        "item_ids" => legacy["item_ids"],
        "item_count" => legacy["item_count"],
        "result_count" => legacy["result_count"],
        "results" => legacy["results"],
        "parent_sha256" => legacy["parent_sha256"],
        "parent_receipt_sha256" => legacy["parent_receipt_sha256"],
        "diagnostics" => Dict{String,Any}(
            "exact_n_domain_count" => diagnostics["exact_n_domain_count"],
            "based_ring_evaluation_count" =>
                diagnostics["based_ring_evaluation_count"],
            "fusion_presentation_evaluation_count" =>
                diagnostics["fusion_presentation_evaluation_count"],
            "braided_presentation_evaluation_count" =>
                diagnostics["braided_presentation_evaluation_count"],
            "parent_load_count" => diagnostics["parent_load_count"],
            "worker_runtime_binding_consumed" => true,
            "shared_process_campaign_worker" => true,
            "fresh_process_per_batch" => false,
            "independent_replay_shared" => false,
            "validated_campaign_result_completed" => true),
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "solution_family_exhaustion_computed" => false,
        "equivalence_computed" => false,
        "category_identity_computed" => false,
        "writer_invoked" => false)
end

function main()
    length(ARGS) == 3 || error(
        "usage: scientific_local_verification_campaign_driver.jl " *
        "PRIMARY_RUNTIME CHILD_RUNTIME SESSION_ROOT")
    primary_runtime_path, child_runtime_path, raw_root = ARGS
    session_root = realpath(raw_root)
    isdir(session_root) || error("campaign session root is absent")
    _validate_runtime_request(primary_runtime_path, PRIMARY_CONTEXT)
    _validate_runtime_request(child_runtime_path, CHILD_CONTEXT)
    println("AUTOTQFT_CAMPAIGN_READY canonical")
    flush(stdout)
    for line in eachline(stdin)
        command = _command(line, session_root)
        if command["command"] == "close"
            println("AUTOTQFT_CAMPAIGN_CLOSED " * command["request_id"])
            flush(stdout)
            return
        end
        request = _load_request(command["request_path"])
        result = _campaign_batch(verify_batch(request))
        # The session directory is private to this single worker and the
        # command validator has already rejected an existing output.  Recheck
        # immediately before the only write; Julia has no Python-style `x`
        # mode, so this is the narrow single-writer equivalent here.
        ispath(command["output_path"]) &&
            error("campaign worker output appeared before write")
        open(command["output_path"], "w") do handle
            JSON.print(handle, result)
        end
        println("AUTOTQFT_CAMPAIGN_RESULT " * command["request_id"])
        flush(stdout)
    end
    error("campaign command stream ended without an explicit close")
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main()
