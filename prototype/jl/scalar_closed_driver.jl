#!/usr/bin/env julia

"""Exact verifier process for one complete scalar braided presentation."""

include(joinpath(@__DIR__, "src", "ScalarSpec.jl"))
include(joinpath(@__DIR__, "src", "ClosedScalar.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .ClosedScalar
using .ExactRuntimeProbe
using .ScientificExactVerifierProgress
import JSON

const SCHEMA = "scientific-closed-object-kernel@v1-candidate"
const SCOPE = "one_frozen_closed_presentation_only_no_solver_no_set_claim"

function _validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("closed-object runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported closed-object runtime request")
    runtime["observation_context"] ==
        "single_closed_presentation_primary_process" ||
        error("closed-object runtime context changed")
    body = runtime["body"]
    body isa AbstractDict || error("closed-object runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("closed-object scientific runtime changed at $key")
    end
    runtime
end

_stage(verdict) = Dict{String,Any}(
    "outcome" => String(verdict[1]),
    "detail" => String(verdict[2]))

function _result(
        outcome, profile, indexing, detail;
        contract, fusion = nothing, braided = nothing)
    Dict{String,Any}(
        "schema" => SCHEMA,
        "scope" => SCOPE,
        "categorical_profile" => profile,
        "indexing" => indexing,
        "contract" => contract,
        "fusion" => fusion,
        "braided" => braided,
        "outcome" => outcome,
        "detail" => detail,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "solution_family_exhaustion_computed" => false,
        "equivalence_computed" => false,
        "global_quotient_computed" => false,
        "category_identity_computed" => false,
        "writer_invoked" => false)
end

function verify_closed_scalar(path, profile; progress = nothing)
    profile == "braided_fusion_category" ||
        return _result(
            "INPUT_INVALID", profile, "UNKNOWN",
            "unsupported closed-object categorical profile";
            contract = Dict{String,Any}(
                "outcome" => "INPUT_INVALID",
                "detail" =>
                    "categorical profile is outside this contract"))
    loaded = ClosedScalar.load(path; progress = progress)
    contract = Dict{String,Any}(
        "outcome" => "PROVED",
        "detail" =>
            "exact spec@v3 bytes, indexing, and coefficient domains loaded")
    fusion_verdict = ClosedScalar.verify_fusion(
        loaded; progress = progress)
    fusion = _stage(fusion_verdict)
    fusion_verdict[1] == :PROVED ||
        return _result(
            String(fusion_verdict[1]), profile, "scalar@v1",
            String(fusion_verdict[2]);
            contract = contract, fusion = fusion)
    braided_verdict = ClosedScalar.verify_braiding(
        loaded; progress = progress)
    braided = _stage(braided_verdict)
    _result(
        String(braided_verdict[1]), profile, "scalar@v1",
        String(braided_verdict[2]);
        contract = contract, fusion = fusion, braided = braided)
end

function main()
    length(ARGS) == 4 || error(
        "usage: scalar_closed_driver.jl " *
        "SUBJECT PROFILE RUNTIME_ATTESTATION OUTPUT")
    subject_path, profile, runtime_path, output_path = ARGS
    progress = ScientificExactVerifierProgress.verifier_progress_callback(
        "category_closed_object", "PRIMARY_CLOSED_OBJECT", "subject")
    result = try
        _validate_runtime_request(runtime_path)
        verify_closed_scalar(subject_path, profile; progress = progress)
    catch error
        if error isa ClosedScalar.SpecificationInputError ||
           error isa ClosedScalar.Exact.ExactInputError
            _result(
                "INPUT_INVALID", profile, "UNKNOWN",
                "the subject failed the exact closed-presentation contract";
                contract = Dict{String,Any}(
                    "outcome" => "INPUT_INVALID",
                    "detail" =>
                        "exact closed-presentation contract failure"))
        elseif error isa ClosedScalar.VerifierCapabilityError
            _result(
                "UNSUPPORTED", profile, "UNKNOWN",
                "the exact verifier does not implement this subject profile";
                contract = Dict{String,Any}(
                    "outcome" => "UNSUPPORTED",
                    "detail" => "exact verifier capability boundary"))
        elseif error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        else
            _result(
                "IMPLEMENTATION_FAILURE", profile, "UNKNOWN",
                "the exact closed-object process did not close";
                contract = Dict{String,Any}(
                    "outcome" => "IMPLEMENTATION_FAILURE",
                    "detail" => "closed-object implementation failure"))
        end
    end
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

main()
