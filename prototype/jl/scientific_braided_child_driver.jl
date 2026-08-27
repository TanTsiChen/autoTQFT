#!/usr/bin/env julia

"""Exact braided-child verifier over one proved fusion-parent receipt.

The parent and child are complete ``spec@v3`` artifacts.  This kernel binds
their labels, unit, fusion coefficients, indexing, and complete F data exactly,
then checks only the child's complete/nondegenerate R data and both hexagons.
It deliberately does not replay based-ring, rigidity, F-block invertibility,
or pentagon validity: those predicates are supplied by the content-bound
positive fusion-parent receipt.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify
using .ExactRuntimeProbe
using .ScientificExactVerifierProgress
import JSON
import SHA

const SCHEMA = "scientific-braided-child-kernel@v1-candidate"
const SCOPE =
    "one_complete_r_child_bound_to_one_proved_fusion_parent_no_fusion_replay"
const PARENT_PROFILE = "fusion-category-validity@v1"

_stage(outcome, detail) = Dict{String,Any}(
    "outcome" => String(outcome), "detail" => String(detail))
_stage(verdict) = _stage(verdict[1], verdict[2])

function _result(
        outcome, indexing, detail;
        contract, parent_binding = nothing, braided = nothing,
        parent_receipt_consumed = false,
        braided_child_predicate_evaluated = false)
    Dict{String,Any}(
        "schema" => SCHEMA,
        "scope" => SCOPE,
        "indexing" => indexing,
        "contract" => contract,
        "parent_binding" => parent_binding,
        "braided" => braided,
        "outcome" => outcome,
        "detail" => detail,
        "parent_fusion_receipt_consumed" => parent_receipt_consumed,
        "fusion_validity_recomputed" => false,
        "braided_child_predicate_evaluated" =>
            braided_child_predicate_evaluated,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "solution_family_exhaustion_computed" => false,
        "equivalence_computed" => false,
        "global_quotient_computed" => false,
        "category_identity_computed" => false,
        "writer_invoked" => false)
end

function _validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("braided-child runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported braided-child runtime request")
    runtime["observation_context"] ==
        "braided_child_from_fusion_parent_process" ||
        error("braided-child runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("braided-child runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("braided-child scientific runtime changed at $key")
    end
    runtime
end

function _sha256_hex(raw::Vector{UInt8})
    bytes2hex(SHA.sha256(raw))
end

function _validate_parent_receipt(path, parent_path)
    receipt = JSON.parsefile(path)
    get(receipt, "schema", nothing) ==
        "scientific-verification-receipt@v1-candidate" ||
        error("braided child requires a scientific parent receipt")
    body = get(receipt, "body", nothing)
    body isa AbstractDict ||
        error("braided-child parent receipt body is absent")
    get(body, "verification_scope", nothing) ==
        "one_closed_presentation" ||
        error("braided-child parent receipt has another scope")
    get(body, "proposition_profile", nothing) == PARENT_PROFILE ||
        error("braided child requires a fusion-category parent receipt")
    get(body, "outcome", nothing) == "PROVED" ||
        error("braided child requires a positive fusion parent")
    subject = get(body, "subject", nothing)
    subject isa AbstractDict ||
        error("braided-child parent subject binding is absent")
    parent_raw = read(parent_path)
    get(subject, "byte_count", nothing) == length(parent_raw) ||
        error("braided-child parent byte count differs from its receipt")
    get(subject, "sha256", nothing) == _sha256_hex(parent_raw) ||
        error("braided-child parent bytes differ from their receipt")
    receipt
end

function _load_v3(path, indexing; progress = nothing)
    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Verify.SpecificationInputError(
            "braided-child receipt production requires spec@v3"))
    get(document, "indexing", nothing) == indexing ||
        throw(Verify.SpecificationInputError(
            "braided child and fusion parent use different indexing"))
    if indexing == "scalar@v1"
        return Verify._load_spec_v3_scalar_envelope(
            path; document = document, progress = progress)
    elseif indexing == "multiplicity@v2"
        return Verify._load_spec_v3_matrix_envelope(
            path; document = document, progress = progress)
    end
    throw(Verify.SpecificationInputError(
        "braided-child verifier requires scalar@v1 or multiplicity@v2 indexing"))
end

_role_progress(progress, role) =
    progress === nothing ? nothing :
    event -> progress(merge(
        event, (subject_role = String(role),)))

function _metadata_gate(loaded, indexing)
    indexing == "scalar@v1" &&
        return Verify._scalar_metadata_gate(loaded)
    isempty(loaded.unrecognised) ||
        return (
            :INPUT_INCOMPLETE,
            "exact specification has $(length(loaded.unrecognised)) unrecognised symbols")
    nothing
end

function _same_fusion_parent(parent, child)
    parent_labels, parent_unit, parent_N, parent_F, _ = parent.data
    child_labels, child_unit, child_N, child_F, _ = child.data
    parent_labels == child_labels &&
        parent_unit == child_unit &&
        parent_N == child_N &&
        parent_F == child_F
end

function verify_braided_child(
        parent_path, child_path, parent_receipt_path; progress = nothing)
    _validate_parent_receipt(parent_receipt_path, parent_path)
    parent_document = Verify.load_spec_document(parent_path)
    child_document = Verify.load_spec_document(child_path)
    parent_indexing = get(parent_document, "indexing", nothing)
    child_indexing = get(child_document, "indexing", nothing)
    indexing = parent_indexing == child_indexing &&
               parent_indexing in ("scalar@v1", "multiplicity@v2") ?
               parent_indexing : "UNKNOWN"
    contract = _stage(
        :PROVED,
        "exact parent receipt and complete parent/child spec@v3 bytes loaded")
    indexing == "UNKNOWN" &&
        return _result(
            "INPUT_INVALID", indexing,
            "braided child and fusion parent have incompatible indexing";
            contract = contract,
            parent_binding = _stage(
                :INPUT_INVALID,
                "parent and child indexing do not match"),
            parent_receipt_consumed = true)

    parent = _load_v3(
        parent_path, indexing;
        progress = _role_progress(progress, "parent"))
    child = _load_v3(
        child_path, indexing;
        progress = _role_progress(progress, "child"))
    metadata_error = _metadata_gate(child, indexing)
    metadata_error === nothing ||
        return _result(
            String(metadata_error[1]), indexing, String(metadata_error[2]);
            contract = contract,
            parent_binding = _stage(metadata_error),
            parent_receipt_consumed = true)
    _same_fusion_parent(parent, child) ||
        return _result(
            "INPUT_INVALID", indexing,
            "braided child N/F coordinates do not exactly match its proved fusion parent";
            contract = contract,
            parent_binding = _stage(
                :INPUT_INVALID,
                "child labels, unit, N, or complete F data differ from the parent"),
            parent_receipt_consumed = true)

    binding = _stage(
        :PROVED,
        "child labels, unit, N, indexing, and complete F data exactly match the proved parent")
    # scientific-ref:
    # EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
    # Definition 8.1.1, equations (8.1)--(8.2), and Exercise 8.1.6 supply the
    # two hexagons and strict-unit braiding identities.  The exact repository
    # convention translation is implemented in Verify.jl and checked here on
    # every supplied R coordinate; the citation is not verdict authority.
    braided_verdict = indexing == "scalar@v1" ?
        Verify._verify_braided_after_fusion_loaded(
            child; progress = progress) :
        Verify._verify_braided_after_fusion_v2_loaded(
            child; progress = progress)
    braided = _stage(braided_verdict)
    _result(
        String(braided_verdict[1]), indexing, String(braided_verdict[2]);
        contract = contract,
        parent_binding = binding,
        braided = braided,
        parent_receipt_consumed = true,
        braided_child_predicate_evaluated = true)
end

function main()
    length(ARGS) == 5 || error(
        "usage: scientific_braided_child_driver.jl " *
        "PARENT_SPEC CHILD_SPEC PARENT_RECEIPT RUNTIME_ATTESTATION OUTPUT")
    parent_path, child_path, parent_receipt_path, runtime_path, output_path =
        ARGS
    progress = ScientificExactVerifierProgress.verifier_progress_callback(
        "category_braided_child", "PARENT_BOUND_CHILD", "child")
    result = try
        _validate_runtime_request(runtime_path)
        verify_braided_child(
            parent_path, child_path, parent_receipt_path;
            progress = progress)
    catch error
        if error isa Verify.SpecificationInputError ||
           error isa Verify.Exact.ExactInputError
            _result(
                "INPUT_INVALID", "UNKNOWN",
                "the parent or child failed the exact closed-presentation contract";
                contract = _stage(
                    :INPUT_INVALID,
                    "exact parent/child presentation contract failure"))
        elseif error isa Verify.VerifierCapabilityError
            _result(
                "UNSUPPORTED", "UNKNOWN",
                "the exact verifier does not implement this child profile";
                contract = _stage(
                    :UNSUPPORTED,
                    "exact braided-child verifier capability boundary"))
        elseif error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        else
            _result(
                "IMPLEMENTATION_FAILURE", "UNKNOWN",
                "the exact braided-child process did not close";
                contract = _stage(
                    :IMPLEMENTATION_FAILURE,
                    "braided-child implementation failure"))
        end
    end
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

main()
