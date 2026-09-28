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
include(joinpath(@__DIR__, "src", "MatrixEquivalence.jl"))
using .ExactRuntimeProbe
using .MatrixEquivalence
import JSON

function validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("matrix proved-parent runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported matrix proved-parent runtime request")
    runtime["observation_context"] ==
        "candidate_equivalence_parent_receipt_process" ||
        error("matrix proved-parent runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("matrix proved-parent runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("matrix proved-parent scientific runtime changed at $key")
    end
    runtime
end

function main()
    args = copy(ARGS)
    witness_path = nothing
    if length(args) >= 2 && args[end-1] == "--witness"
        witness_path = pop!(args)
        pop!(args)
    end
    supplied_witness = witness_path === nothing ? nothing : JSON.parsefile(witness_path)
    length(args) in (5, 6, 7) || error(
        "usage: matrix_equivalence_parent_receipt_driver.jl " *
        "CANDIDATE REFERENCE PROFILE PROVED_PARENT_PAIR OUTPUT; or " *
        "CANDIDATE REFERENCE PROFILE RUNTIME OUTPUT PROVED_PARENT_PAIR; or " *
        "CANDIDATE REFERENCE PROFILE RUNTIME OUTPUT PROVED_PARENT_PAIR " *
        "embedded_relative_candidate@v1; each form optionally accepts --witness WITNESS_JSON")
    candidate_path, reference_path, profile = args[1:3]
    runtime_path = length(args) in (6, 7) ? args[4] : nothing
    output_path = args[5]
    parent_pair_path = length(args) in (6, 7) ? args[6] : args[4]
    coefficient_home_request = length(args) == 7 ? args[7] : nothing
    coefficient_home_request === nothing ||
        coefficient_home_request ==
            MatrixEquivalence.CoefficientFields.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE ||
        error("unsupported non-default coefficient-home experiment")
    output_absolute = abspath(output_path)
    exact_inputs = runtime_path === nothing ?
        [candidate_path, reference_path, parent_pair_path] :
        [candidate_path, reference_path, runtime_path, parent_pair_path]
    witness_path === nothing || push!(exact_inputs, witness_path)
    output_absolute in Set(abspath.(exact_inputs)) &&
        error("output must not overwrite an exact pair input")
    MatrixEquivalence.ExactIdeals.NATIVE_PROTOCOL_ENABLED[] = true
    progress = MatrixEquivalence.stderr_progress_callback(
        "PARENT_RECEIPT_PAIR")
    observed_coefficient_home_route = Ref{Union{Nothing,String}}(nothing)
    result = try
        runtime_path === nothing || validate_runtime_request(runtime_path)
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
    result["evidence"]["scientific_process_runtime_attested"] =
        runtime_path !== nothing
    result["evidence"]["runtime_observation_context"] =
        runtime_path === nothing ? nothing :
        "candidate_equivalence_parent_receipt_process"
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
    println(result["outcome"], " (", result["proof_kind"], ")")
end

main()
