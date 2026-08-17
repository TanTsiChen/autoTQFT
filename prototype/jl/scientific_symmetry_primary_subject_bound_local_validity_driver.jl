#!/usr/bin/env julia

"""Subject-bound local-validity kernels for the symmetry-primary lane.

The F mode checks one complete N/F presentation and emits its exact byte
binding.  The R mode consumes that positive, typed F evidence, binds the exact
parent N/F presentation, complete child N/F/R presentation, and parent receipt,
then evaluates only the R completeness/nondegeneracy and both hexagons.  R mode
does not replay the fusion predicates or the pentagon.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .Verify
using .ExactRuntimeProbe
import JSON
import SHA

const F_SCHEMA =
    "scientific-symmetry-primary-subject-bound-f-kernel@v1-candidate"
const R_SCHEMA =
    "scientific-symmetry-primary-subject-bound-r-kernel@v1-candidate"
const F_SCOPE =
    "one_exact_symmetry_primary_nf_subject_fusion_validity_no_solver_no_set_claim"
const R_SCOPE =
    "one_exact_symmetry_primary_nfr_child_bound_to_subject_bound_f_parent_no_fusion_replay"
const IMPLEMENTATION_SCHEMA =
    "scientific-symmetry-primary-subject-bound-local-validity-implementation@v1-candidate"
const RECEIPT_SCHEMA = "scientific-verification-receipt@v1-candidate"
const F_PROFILE = "fusion-category-validity@v1"

struct SubjectContractError <: Exception
    message::String
end

Base.showerror(io::IO, error::SubjectContractError) =
    print(io, error.message)

_stage(outcome, detail) = Dict{String,Any}(
    "outcome" => String(outcome), "detail" => String(detail))
_stage(verdict) = _stage(verdict[1], verdict[2])

function _binding(path)
    raw = read(path)
    Dict{String,Any}(
        "byte_count" => length(raw),
        "sha256" => bytes2hex(SHA.sha256(raw)))
end

function _same_binding(left, right)
    left isa AbstractDict && right isa AbstractDict &&
        Set(keys(left)) == Set(["byte_count", "sha256"]) &&
        left == right
end

function _reference_matches_path(reference, path)
    reference isa AbstractDict || return false
    binding = _binding(path)
    get(reference, "byte_count", nothing) == binding["byte_count"] &&
        get(reference, "sha256", nothing) == binding["sha256"]
end

function _validate_runtime_request(path, context)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("subject-bound local-validity runtime fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported subject-bound local-validity runtime")
    runtime["observation_context"] == context ||
        error("subject-bound local-validity runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("subject-bound local-validity runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("subject-bound local-validity runtime changed at $key")
    end
    runtime
end

function _validate_implementation_request(path)
    implementation = JSON.parsefile(path)
    Set(keys(implementation)) == Set([
        "schema", "canonicalizer", "digest_algorithm",
        "implementation_id", "body"]) ||
        error("subject-bound implementation fields changed")
    implementation["schema"] == IMPLEMENTATION_SCHEMA ||
        error("subject-bound implementation schema changed")
    implementation["canonicalizer"] == "autotqft-exact-json@v1" ||
        error("subject-bound implementation canonicalizer changed")
    implementation["digest_algorithm"] == "sha256" ||
        error("subject-bound implementation digest changed")
    body = implementation["body"]
    body isa AbstractDict || error("subject-bound implementation body is absent")
    get(body, "components", nothing) isa AbstractVector ||
        error("subject-bound implementation component closure is absent")
    implementation
end

function _f_result(
        outcome, indexing, detail, subject_binding, runtime_binding,
        implementation_binding; contract, fusion = nothing,
        fusion_predicate_evaluated = false)
    Dict{String,Any}(
        "schema" => F_SCHEMA,
        "scope" => F_SCOPE,
        "subject_binding" => subject_binding,
        "runtime_binding" => runtime_binding,
        "implementation_binding" => implementation_binding,
        "indexing" => indexing,
        "contract" => contract,
        "fusion" => fusion,
        "outcome" => outcome,
        "detail" => detail,
        "fusion_predicate_evaluated" => fusion_predicate_evaluated,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "solution_family_exhaustion_computed" => false,
        "equivalence_computed" => false,
        "global_quotient_computed" => false,
        "category_identity_computed" => false,
        "writer_invoked" => false)
end

function _r_result(
        outcome, indexing, detail, parent_nf_binding, child_nfr_binding,
        parent_receipt_binding, parent_f_kernel_binding, runtime_binding,
        implementation_binding; contract, parent_binding = nothing,
        braided = nothing, parent_receipt_consumed = false,
        parent_kernel_consumed = false,
        braided_child_predicate_evaluated = false)
    Dict{String,Any}(
        "schema" => R_SCHEMA,
        "scope" => R_SCOPE,
        "parent_nf_binding" => parent_nf_binding,
        "child_nfr_binding" => child_nfr_binding,
        "parent_receipt_binding" => parent_receipt_binding,
        "parent_f_kernel_binding" => parent_f_kernel_binding,
        "runtime_binding" => runtime_binding,
        "implementation_binding" => implementation_binding,
        "indexing" => indexing,
        "contract" => contract,
        "parent_binding" => parent_binding,
        "braided" => braided,
        "outcome" => outcome,
        "detail" => detail,
        "parent_fusion_receipt_consumed" => parent_receipt_consumed,
        "parent_fusion_kernel_consumed" => parent_kernel_consumed,
        "fusion_validity_recomputed" => false,
        "pentagon_replayed" => false,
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

function _load_v3(path, indexing)
    document = Verify.load_spec_document(path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Verify.SpecificationInputError(
            "subject-bound local validity requires spec@v3"))
    get(document, "indexing", nothing) == indexing ||
        throw(Verify.SpecificationInputError(
            "subject-bound presentations changed indexing"))
    if indexing == "scalar@v1"
        return Verify._load_spec_v3_scalar_envelope(path; document = document)
    elseif indexing == "multiplicity@v2"
        return Verify._load_spec_v3_matrix_envelope(path; document = document)
    end
    throw(Verify.SpecificationInputError(
        "subject-bound local validity requires scalar@v1 or multiplicity@v2 indexing"))
end

function verify_f_subject(subject_path, runtime_path, implementation_path)
    subject_binding = _binding(subject_path)
    runtime_binding = _binding(runtime_path)
    implementation_binding = _binding(implementation_path)
    document = Verify.load_spec_document(subject_path)
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Verify.SpecificationInputError(
            "subject-bound F verification requires spec@v3"))
    supplied_r = get(document, "R", nothing)
    supplied_r isa AbstractDict && isempty(supplied_r) ||
        throw(Verify.SpecificationInputError(
            "subject-bound F verification requires an exact N/F parent with empty R data"))
    indexing = get(document, "indexing", nothing)
    loaded = _load_v3(subject_path, indexing)
    contract = _stage(
        :PROVED,
        "exact N/F spec@v3 bytes and their subject binding loaded")
    verdict = indexing == "scalar@v1" ?
        Verify._verify_fusion_category_loaded(loaded) :
        Verify._verify_fusion_category_v2_loaded(loaded)
    fusion = _stage(verdict)
    _f_result(
        String(verdict[1]), indexing, String(verdict[2]),
        subject_binding, runtime_binding, implementation_binding;
        contract = contract, fusion = fusion,
        fusion_predicate_evaluated = true)
end

function _validate_typed_f_parent(
        receipt_path, parent_path, parent_kernel_path)
    receipt = JSON.parsefile(receipt_path)
    get(receipt, "schema", nothing) == RECEIPT_SCHEMA ||
        throw(SubjectContractError(
            "R child requires a scientific parent receipt"))
    body = get(receipt, "body", nothing)
    body isa AbstractDict ||
        throw(SubjectContractError("F parent receipt body is absent"))
    (get(body, "verifier_role", nothing) == "primary_exact" &&
     get(body, "verification_scope", nothing) == "one_closed_presentation" &&
     get(body, "proposition_profile", nothing) == F_PROFILE &&
     get(body, "outcome", nothing) == "PROVED" &&
     isempty(get(body, "parent_receipt_ids", Any[]))) ||
        throw(SubjectContractError(
            "R child requires one positive primary F receipt"))
    subject = get(body, "subject", nothing)
    _reference_matches_path(subject, parent_path) ||
        throw(SubjectContractError(
            "F parent receipt names different N/F bytes"))

    kernel = JSON.parsefile(parent_kernel_path)
    (get(kernel, "schema", nothing) == F_SCHEMA &&
     get(kernel, "scope", nothing) == F_SCOPE &&
     get(kernel, "outcome", nothing) == "PROVED" &&
     _same_binding(
         get(kernel, "subject_binding", nothing), _binding(parent_path))) ||
        throw(SubjectContractError(
            "F parent typed kernel is not positive evidence for these N/F bytes"))

    kernel_references = Any[]
    for row in get(body, "execution_trace", Any[])
        evidence = get(row, "evidence_artifacts", nothing)
        evidence isa AbstractVector ||
            throw(SubjectContractError(
                "F parent receipt trace evidence is malformed"))
        matches = [
            reference for reference in evidence
            if get(reference, "artifact_schema", nothing) == F_SCHEMA &&
               _reference_matches_path(reference, parent_kernel_path)]
        length(matches) == 1 ||
            throw(SubjectContractError(
                "every F parent predicate requires its exact typed kernel evidence"))
        push!(kernel_references, only(matches))
    end
    isempty(kernel_references) &&
        throw(SubjectContractError("F parent receipt trace is empty"))
    all(reference -> reference == first(kernel_references), kernel_references) ||
        throw(SubjectContractError(
            "F parent receipt predicates name different typed kernels"))
    receipt, kernel
end

function _metadata_gate(loaded, indexing)
    indexing == "scalar@v1" && return Verify._scalar_metadata_gate(loaded)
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

function verify_r_child(
        parent_path, child_path, parent_receipt_path, parent_kernel_path,
        runtime_path, implementation_path)
    parent_nf_binding = _binding(parent_path)
    child_nfr_binding = _binding(child_path)
    parent_receipt_binding = _binding(parent_receipt_path)
    parent_f_kernel_binding = _binding(parent_kernel_path)
    runtime_binding = _binding(runtime_path)
    implementation_binding = _binding(implementation_path)
    _validate_typed_f_parent(
        parent_receipt_path, parent_path, parent_kernel_path)
    parent_document = Verify.load_spec_document(parent_path)
    child_document = Verify.load_spec_document(child_path)
    parent_indexing = get(parent_document, "indexing", nothing)
    child_indexing = get(child_document, "indexing", nothing)
    indexing = parent_indexing == child_indexing &&
               parent_indexing in ("scalar@v1", "multiplicity@v2") ?
               parent_indexing : "UNKNOWN"
    contract = _stage(
        :PROVED,
        "exact parent N/F, child N/F/R, parent receipt, and typed F-kernel bytes loaded")
    indexing == "UNKNOWN" &&
        return _r_result(
            "INPUT_INVALID", indexing,
            "R child and F parent have incompatible indexing",
            parent_nf_binding, child_nfr_binding, parent_receipt_binding,
            parent_f_kernel_binding, runtime_binding, implementation_binding;
            contract = contract,
            parent_binding = _stage(
                :INPUT_INVALID, "parent and child indexing do not match"),
            parent_receipt_consumed = true,
            parent_kernel_consumed = true)

    parent = _load_v3(parent_path, indexing)
    child = _load_v3(child_path, indexing)
    metadata_error = _metadata_gate(child, indexing)
    metadata_error === nothing ||
        return _r_result(
            String(metadata_error[1]), indexing, String(metadata_error[2]),
            parent_nf_binding, child_nfr_binding, parent_receipt_binding,
            parent_f_kernel_binding, runtime_binding, implementation_binding;
            contract = contract, parent_binding = _stage(metadata_error),
            parent_receipt_consumed = true,
            parent_kernel_consumed = true)
    _same_fusion_parent(parent, child) ||
        return _r_result(
            "INPUT_INVALID", indexing,
            "R child N/F coordinates differ from its proved F parent",
            parent_nf_binding, child_nfr_binding, parent_receipt_binding,
            parent_f_kernel_binding, runtime_binding, implementation_binding;
            contract = contract,
            parent_binding = _stage(
                :INPUT_INVALID,
                "child labels, unit, N, or complete F data differ from the parent"),
            parent_receipt_consumed = true,
            parent_kernel_consumed = true)

    binding = _stage(
        :PROVED,
        "child labels, unit, N, indexing, and complete F data exactly match the typed positive parent")
    # scientific-ref:
    # EGNO_braiding_hexagons@tensor_categories_2015_def_8_1_1
    # This invokes only the post-fusion two-hexagon checker.  The positive,
    # subject-bound F parent supplies fusion validity; no pentagon is replayed.
    verdict = indexing == "scalar@v1" ?
        Verify._verify_braided_after_fusion_loaded(child) :
        Verify._verify_braided_after_fusion_v2_loaded(child)
    braided = _stage(verdict)
    _r_result(
        String(verdict[1]), indexing, String(verdict[2]),
        parent_nf_binding, child_nfr_binding, parent_receipt_binding,
        parent_f_kernel_binding, runtime_binding, implementation_binding;
        contract = contract, parent_binding = binding, braided = braided,
        parent_receipt_consumed = true, parent_kernel_consumed = true,
        braided_child_predicate_evaluated = true)
end

function _write(path, result)
    open(path, "w") do handle
        JSON.print(handle, result)
    end
end

function main()
    isempty(ARGS) && error(
        "usage: scientific_symmetry_primary_subject_bound_local_validity_driver.jl F|R ...")
    mode = ARGS[1]
    if mode == "F"
        length(ARGS) == 5 || error(
            "usage: ... F SUBJECT RUNTIME IMPLEMENTATION OUTPUT")
        _, subject_path, runtime_path, implementation_path, output_path = ARGS
        subject_binding = _binding(subject_path)
        runtime_binding = _binding(runtime_path)
        implementation_binding = _binding(implementation_path)
        result = try
            _validate_runtime_request(
                runtime_path, "single_closed_presentation_primary_process")
            _validate_implementation_request(implementation_path)
            verify_f_subject(subject_path, runtime_path, implementation_path)
        catch exception
            if exception isa Verify.SpecificationInputError ||
               exception isa Verify.Exact.ExactInputError ||
               exception isa SubjectContractError
                _f_result(
                    "INPUT_INVALID", "UNKNOWN",
                    "the F subject failed the exact subject-bound contract",
                    subject_binding, runtime_binding, implementation_binding;
                    contract = _stage(
                        :INPUT_INVALID,
                        "exact subject-bound F presentation contract failure"))
            elseif exception isa Verify.VerifierCapabilityError
                _f_result(
                    "UNSUPPORTED", "UNKNOWN",
                    "the exact verifier does not implement this F subject profile",
                    subject_binding, runtime_binding, implementation_binding;
                    contract = _stage(
                        :UNSUPPORTED,
                        "exact subject-bound F verifier capability boundary"))
            elseif exception isa InterruptException ||
                   exception isa OutOfMemoryError
                rethrow()
            else
                _f_result(
                    "IMPLEMENTATION_FAILURE", "UNKNOWN",
                    "the exact subject-bound F process did not close",
                    subject_binding, runtime_binding, implementation_binding;
                    contract = _stage(
                        :IMPLEMENTATION_FAILURE,
                        "subject-bound F implementation failure"))
            end
        end
        _write(output_path, result)
    elseif mode == "R"
        length(ARGS) == 8 || error(
            "usage: ... R PARENT CHILD PARENT_RECEIPT PARENT_F_KERNEL RUNTIME IMPLEMENTATION OUTPUT")
        (_, parent_path, child_path, parent_receipt_path,
         parent_kernel_path, runtime_path, implementation_path,
         output_path) = ARGS
        bindings = (
            _binding(parent_path), _binding(child_path),
            _binding(parent_receipt_path), _binding(parent_kernel_path),
            _binding(runtime_path), _binding(implementation_path))
        result = try
            _validate_runtime_request(
                runtime_path, "braided_child_from_fusion_parent_process")
            _validate_implementation_request(implementation_path)
            verify_r_child(
                parent_path, child_path, parent_receipt_path,
                parent_kernel_path, runtime_path, implementation_path)
        catch exception
            if exception isa Verify.SpecificationInputError ||
               exception isa Verify.Exact.ExactInputError ||
               exception isa SubjectContractError
                _r_result(
                    "INPUT_INVALID", "UNKNOWN",
                    "the R child or typed F parent failed the exact subject-bound contract",
                    bindings...;
                    contract = _stage(
                        :INPUT_INVALID,
                        "exact subject-bound parent/child contract failure"))
            elseif exception isa Verify.VerifierCapabilityError
                _r_result(
                    "UNSUPPORTED", "UNKNOWN",
                    "the exact verifier does not implement this R child profile",
                    bindings...;
                    contract = _stage(
                        :UNSUPPORTED,
                        "exact subject-bound R verifier capability boundary"))
            elseif exception isa InterruptException ||
                   exception isa OutOfMemoryError
                rethrow()
            else
                _r_result(
                    "IMPLEMENTATION_FAILURE", "UNKNOWN",
                    "the exact subject-bound R process did not close",
                    bindings...;
                    contract = _stage(
                        :IMPLEMENTATION_FAILURE,
                        "subject-bound R implementation failure"))
            end
        end
        _write(output_path, result)
    else
        error("subject-bound local validity mode must be F or R")
    end
end

main()
