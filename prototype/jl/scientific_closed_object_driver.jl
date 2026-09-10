#!/usr/bin/env julia

"""Exact one-presentation verifier kernel for the ADR 0039 object boundary.

The input is one frozen, complete ``spec@v3`` presentation and one requested
fusion or braided profile.  Scalar and genuine-multiplicity routes are
selected from the explicit indexing field.  No unknown coordinate is chosen,
no solver is called, and no family, equivalence, quotient, identity, admission,
writer, or product proposition is evaluated.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify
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

function verify_closed_object(path, profile; progress = nothing, coefficient_home = nothing)
    profile in ("fusion_category", "braided_fusion_category") ||
        return _result(
            "INPUT_INVALID", profile, "UNKNOWN",
            "unsupported closed-object categorical profile";
            contract = Dict{String,Any}(
                "outcome" => "INPUT_INVALID",
                "detail" => "categorical profile is outside this contract"))
    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Verify.SpecificationInputError(
            "closed-object receipt production requires spec@v3"))
    indexing = get(document, "indexing", nothing)
    coefficient_home === nothing || indexing == "multiplicity@v2" ||
        error("coefficient coordinates are supported only for the matrix arithmetic route")
    loaded = if indexing == "scalar@v1"
        Verify._load_spec_v3_scalar_envelope(
            path; document = document, progress = progress)
    elseif indexing == "multiplicity@v2"
        Verify._load_spec_v3_matrix_envelope(
            path; document = document, progress = progress)
    else
        throw(Verify.SpecificationInputError(
            "closed-object receipt production requires explicit scalar@v1 or multiplicity@v2 indexing"))
    end
    contract = Dict{String,Any}(
        "outcome" => "PROVED",
        "detail" => "exact spec@v3 bytes, indexing, and coefficient domains loaded")
    fusion_verdict = indexing == "scalar@v1" ?
        Verify._verify_fusion_category_loaded(
            loaded; progress = progress) :
        Verify._verify_fusion_category_v2_loaded(
            loaded; progress = progress, coefficient_home = coefficient_home)
    fusion = _stage(fusion_verdict)
    fusion_verdict[1] == :PROVED ||
        return _result(
            String(fusion_verdict[1]), profile, indexing,
            String(fusion_verdict[2]);
            contract = contract, fusion = fusion)
    profile == "fusion_category" &&
        return _result(
            "PROVED", profile, indexing,
            "the supplied complete presentation satisfies the exact fusion-category proposition";
            contract = contract, fusion = fusion)

    braided_verdict = indexing == "scalar@v1" ?
        Verify._verify_braided_after_fusion_loaded(
            loaded; progress = progress) :
        Verify._verify_braided_after_fusion_v2_loaded(
            loaded; progress = progress)
    braided = _stage(braided_verdict)
    _result(
        String(braided_verdict[1]), profile, indexing,
        String(braided_verdict[2]);
        contract = contract, fusion = fusion, braided = braided)
end

function main()
    length(ARGS) in (4, 5) || error(
        "usage: scientific_closed_object_driver.jl " *
        "SUBJECT PROFILE RUNTIME_ATTESTATION OUTPUT [COEFFICIENT_COORDINATES]")
    subject_path, profile, runtime_path, output_path = ARGS[1:4]
    progress = ScientificExactVerifierProgress.verifier_progress_callback(
        "category_closed_object", "PRIMARY_CLOSED_OBJECT", "subject")
    result = try
        _validate_runtime_request(runtime_path)
        home = if length(ARGS) == 5
            # A failed arithmetic proposal is an execution nonresult, never a
            # claim that the independently supplied category is invalid.
            try
                started = time_ns()
                native_progress = (phase,kind,id,ordinal,count,state;message=nothing) -> progress((
                    phase=phase, state=state, total=count,
                    completed=state=="RETURNED" ? ordinal : max(0,ordinal-1),
                    coordinate=(kind,id,message), orientation="coefficient-coordinates",
                    elapsed_nanoseconds=Int(time_ns()-started)))
                Verify.CoefficientFields.coefficient_home_from_coordinates(
                    Verify.SpecIO.load_spec_document(ARGS[5]);
                    decode_scalar=Verify.SpecIO.rebuild_exact, progress=native_progress)
            catch error
                error isa InterruptException || error isa OutOfMemoryError ? rethrow() :
                    Base.error("the untrusted coefficient coordinate proposal could not be loaded")
            end
        else
            nothing
        end
        verify_closed_object(
            subject_path, profile; progress = progress, coefficient_home = home)
    catch error
        if error isa Verify.SpecificationInputError ||
           error isa Verify.Exact.ExactInputError
            _result(
                "INPUT_INVALID", profile, "UNKNOWN",
                "the subject failed the exact closed-presentation contract";
                contract = Dict{String,Any}(
                    "outcome" => "INPUT_INVALID",
                    "detail" => "exact closed-presentation contract failure"))
        elseif error isa Verify.VerifierCapabilityError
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
