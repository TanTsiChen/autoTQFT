#!/usr/bin/env julia

"""Fresh independent mathematics for one CR-1 successor presentation.

The input is a deterministic complete matrix-indexed transport reconstructed
from the receipt adapter.  This driver imports only the separately implemented
Atlas F/R checkers and the accepted exact-number substrate; it never imports
the primary ``Verify.jl`` implementation.  It proves no equivalence, family,
admission, release, writer, or product proposition.
"""

include(joinpath(@__DIR__, "src", "AtlasRIndependent.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .AtlasRIndependent
using .ExactRuntimeProbe
using .ScientificExactVerifierProgress
import JSON

const SCHEMA = "scientific-cr1-independent-c6-math-result@v1-candidate"
const SCOPE =
    "one_complete_adapter_bound_presentation_independent_replay_no_solver"
const RUNTIME_CONTEXT = "cr1_successor_independent_c6_process"

function _progress_callback(unit_id)
    common = ScientificExactVerifierProgress.verifier_progress_callback(
        "cr1_independent_c6", RUNTIME_CONTEXT, unit_id)
    started_ns = time_ns()
    event -> common((
        phase=event.phase,
        state=event.state,
        completed=event.completed,
        total=event.total,
        coordinate=event.coordinate,
        orientation=nothing,
        elapsed_nanoseconds=Int(time_ns() - started_ns),
    ))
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
        "primary_verifier_imported" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "solution_family_exhaustion_computed" => false,
        "equivalence_computed" => false,
        "global_quotient_computed" => false,
        "category_identity_computed" => false,
        "admission_computed" => false,
        "writer_invoked" => false)
end

function _validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("independent C6 runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v2" ||
        error("unsupported independent C6 runtime request")
    runtime["observation_context"] == RUNTIME_CONTEXT ||
        error("independent C6 runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("independent C6 runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("independent C6 scientific runtime changed at $key")
    end
    runtime
end

function _verify(path, profile)
    profile in ("fusion_category", "braided_fusion_category") ||
        return _result(
            "INPUT_INVALID", profile, "UNKNOWN",
            "unsupported independent C6 categorical profile";
            contract = Dict{String,Any}(
                "outcome" => "INPUT_INVALID",
                "detail" => "categorical profile is outside C6"))
    document = JSON.parsefile(path)
    indexing = get(document, "indexing", nothing)
    get(document, "schema", nothing) == "spec@v3" &&
        indexing == "multiplicity@v2" ||
        return _result(
            "INPUT_INVALID", profile, "UNKNOWN",
            "independent C6 requires its complete matrix transport";
            contract = Dict{String,Any}(
                "outcome" => "INPUT_INVALID",
                "detail" => "transport schema or indexing changed"))
    contract = Dict{String,Any}(
        "outcome" => "PROVED",
        "detail" =>
            "exact adapter-bound matrix transport entered the independent kernel")

    if profile == "fusion_category"
        fusion_verdict =
            AtlasRIndependent.AtlasFIndependent.verify(
                path; progress=_progress_callback("fusion-replay"))
        fusion = _stage(fusion_verdict)
        return _result(
            String(fusion_verdict[1]), profile, indexing,
            String(fusion_verdict[2]);
            contract = contract, fusion = fusion)
    end

    # ``AtlasRIndependent.verify`` executes its internal independent F proof
    # before any R predicate.  On the positive production path this is one F
    # execution.  A second F call is used only to classify a non-positive
    # result as an F-stage or R-stage disposition; it cannot turn failure into
    # a positive receipt.
    braided_verdict = AtlasRIndependent.verify(
        path; progress=_progress_callback("braided-replay"))
    if braided_verdict[1] == :PROVED
        fusion = Dict{String,Any}(
            "outcome" => "PROVED",
            "detail" =>
                "AtlasRIndependent completed its internal AtlasFIndependent proof")
        braided = _stage(braided_verdict)
        return _result(
            "PROVED", profile, indexing, String(braided_verdict[2]);
            contract = contract, fusion = fusion, braided = braided)
    end

    fusion_verdict = AtlasRIndependent.AtlasFIndependent.verify(
        path; progress=_progress_callback("braided-failure-fusion-replay"))
    fusion = _stage(fusion_verdict)
    if fusion_verdict[1] != :PROVED
        return _result(
            String(fusion_verdict[1]), profile, indexing,
            String(fusion_verdict[2]);
            contract = contract, fusion = fusion)
    end
    braided = _stage(braided_verdict)
    _result(
        String(braided_verdict[1]), profile, indexing,
        String(braided_verdict[2]);
        contract = contract, fusion = fusion, braided = braided)
end

function main()
    length(ARGS) == 4 || error(
        "usage: scientific_cr1_independent_c6_driver.jl " *
        "TRANSPORT PROFILE RUNTIME_ATTESTATION OUTPUT")
    transport_path, profile, runtime_path, output_path = ARGS
    result = try
        _validate_runtime_request(runtime_path)
        _verify(transport_path, profile)
    catch failure
        if failure isa InterruptException || failure isa OutOfMemoryError
            rethrow()
        end
        _result(
            "IMPLEMENTATION_FAILURE", profile, "UNKNOWN",
            "the independent C6 process did not close";
            contract = Dict{String,Any}(
                "outcome" => "IMPLEMENTATION_FAILURE",
                "detail" => "independent C6 implementation failure"))
    end
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

main()
