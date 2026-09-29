#!/usr/bin/env julia

"""Receipt-consuming proposal driver for one exact matrix C7 pair.

Both endpoints must belong to one exact frozen parent family through positive
profile receipts.  The driver consumes that dependency and runs only the
matrix relabelling/gauge proposition; it never repeats based-ring, pentagon,
or hexagon verification and carries no quotient, identity, admission, writer,
or product authority.  The standalone full-verification driver remains the
differential oracle.
"""

include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "src", "MatrixEquivalencePersistedReplay.jl"))
using .ExactRuntimeProbe
using .MatrixEquivalencePersistedReplay
const MatrixEquivalence = MatrixEquivalencePersistedReplay.MatrixEquivalence
import JSON

function write_output(directory, name, document)
    path = joinpath(directory, name * ".json")
    ispath(path) && error("matrix execution output already exists")
    open(path, "w") do handle
        JSON.print(handle, document)
    end
    path
end

function main()
    args = copy(ARGS)
    witness_path = nothing
    if length(args) >= 2 && args[end-1] == "--witness"
        witness_path = pop!(args)
        pop!(args)
    end
    supplied_witness = witness_path === nothing ? nothing : JSON.parsefile(witness_path)
    length(args) in (5, 6) || error(
        "usage: matrix_equivalence_parent_receipt_driver.jl " *
        "CANDIDATE REFERENCE PROFILE PROVED_PARENT_PAIR EMPTY_OUTPUT_DIRECTORY " *
        "[embedded_relative_candidate@v1] [--witness WITNESS_JSON]")
    candidate_path, reference_path, profile = args[1:3]
    parent_pair_path, output_directory = args[4:5]
    coefficient_home_request = length(args) == 6 ? args[6] : nothing
    coefficient_home_request === nothing ||
        coefficient_home_request ==
            MatrixEquivalence.CoefficientFields.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE ||
        error("unsupported non-default coefficient-home experiment")
    isdir(output_directory) && isempty(readdir(output_directory)) ||
        error("matrix execution requires an empty output directory")
    write_output(output_directory, "runtime", ExactRuntimeProbe.observe_julia_runtime())
    MatrixEquivalence.ExactIdeals.NATIVE_PROTOCOL_ENABLED[] = true
    progress = MatrixEquivalence.stderr_progress_callback(
        "PARENT_RECEIPT_PAIR")
    observed_coefficient_home_route = Ref{Union{Nothing,String}}(nothing)
    result = try
        if coefficient_home_request === nothing
            MatrixEquivalence.decide_proved_pair(
                candidate_path, reference_path, profile, parent_pair_path;
                progress = progress, supplied_witness = supplied_witness)
        else
            constructor = (values; progress = nothing) -> begin
                home = MatrixEquivalence.CoefficientFields.relative_coefficient_home(
                    values; progress = progress)
                observed_coefficient_home_route[] = home.route
                home
            end
            MatrixEquivalence._decide_proved_pair(
                candidate_path, reference_path, profile, parent_pair_path;
                progress = progress,
                coefficient_home_constructor = constructor,
                supplied_witness = supplied_witness)
        end
    catch error
        (error isa InterruptException || error isa OutOfMemoryError) &&
            rethrow()
        Dict{String,Any}(
            "schema" => MatrixEquivalence.PAIR_SCHEMA,
            "ruleset" => MatrixEquivalence.PAIR_RULESET,
            "claim_scope" =>
                "one_frozen_candidate_one_frozen_reference_only_" *
                "no_global_quotient_no_census_no_rule_release",
            "outcome" => "INDETERMINATE",
            "categorical_profile" => profile,
            "proof_kind" => "IMPLEMENTATION_FAILURE",
            "detail" =>
                "the receipt-consuming matrix process did not close; " *
                MatrixEquivalence.Verify.failure_detail(error),
            "evidence" => Dict{String,Any}())
    end
    if coefficient_home_request !== nothing
        result["evidence"]["nondefault_coefficient_home_experiment"] = true
        result["evidence"]["coefficient_home_construction_requested"] =
            coefficient_home_request
        result["evidence"]["coefficient_home_construction_observed"] =
            observed_coefficient_home_route[] === nothing ?
            "NOT_REACHED" : observed_coefficient_home_route[]
        result["evidence"]["default_coefficient_home_route_changed"] = false
    end
    if !haskey(result, "subjects")
        try
            result["subjects"] = MatrixEquivalence._subject_pair(
                candidate_path, reference_path)
        catch binding_error
            (binding_error isa InterruptException ||
             binding_error isa OutOfMemoryError) && rethrow()
        end
    end
    result["evidence"]["scientific_process_runtime_attested"] = true
    result["evidence"]["runtime_observation_context"] =
        "candidate_equivalence_parent_receipt_process"
    write_output(output_directory, "kernel", result)
    if result["outcome"] in ("EQUIVALENT", "DISTINCT")
        # Replay serialized mathematics, not producer state. Python separately
        # checks parent/runtime observations and constructs the retained receipt.
        projected = deepcopy(result)
        for key in ("proved_parent_receipt_mode", "frozen_pair_id", "frozen_pair_sha256",
                    "parent_receipt_ids", "closed_object_proposition_consumed_from_parent_receipts",
                    "repeated_object_verification_skipped", "global_quotient_claimed",
                    "scientific_process_runtime_attested", "runtime_observation_context")
            delete!(projected["evidence"], key)
        end
        result_path = write_output(output_directory, "result", projected)
        replay = replay_serialized_pair(candidate_path, reference_path, profile, result_path;
            progress = MatrixEquivalence.stderr_progress_callback("PERSISTED_PROVED_PARENT_PAIR_REPLAY"))
        write_output(output_directory, "replay", replay)
    end
    println(result["outcome"], " (", result["proof_kind"], ")")
end

main()
