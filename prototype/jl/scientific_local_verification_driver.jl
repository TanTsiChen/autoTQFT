#!/usr/bin/env julia

"""Exact primary/dependent verification for a single input, batch or campaign.

Python owns execution and evidence. These native entry modes share
one complete primary verification operation, not validity between inputs.
A batch alone can reuse its exact N-domain checks; a campaign reuses only
the process. Fresh child mode consumes one proved parent without fusion replay.
Single matrix inputs retain optional coefficient coordinates.

The driver is an execution-topology adapter around ``Verify.jl``.  It does
not change any equation or terminal outcome.  In primary mode it interns only
the positive/negative based-ring result under the complete exact N-domain key;
every surviving presentation still runs its own coordinate-completeness,
rigidity, full-block determinant, and complete pentagon checks.  In dependent
mode one already proved F parent is loaded and bound once, while every child
still runs its own complete R/nondegeneracy and both-hexagon checks.

Only typed input-contract or declared capability failures are isolated to one
item and do not suppress sibling rows.  Any unexpected backend/implementation
exception poisons the shared process and is rethrown, so the supervisor can
conservatively mark the complete batch nonterminal; no later sibling verdict
is trusted after an exception whose state-safety is unproved.  Interrupt and
process-level memory exhaustion are likewise supervisor events and are never
converted into mathematical refutations.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .Verify
using .ExactRuntimeProbe
using .ScientificExactVerifierProgress
import JSON
import SHA

const REQUEST_SCHEMA =
    "scientific-local-verification-batch-request@v1-candidate"
const BATCH_SCHEMA =
    "scientific-local-verification-batch-kernel@v1-candidate"
const BATCH_SCOPE =
    "one_immutable_batch_one_process_item_scoped_exact_local_verification"
const PRIMARY_CONTEXT =
    "archived_proposal_batch_primary_process"
const CHILD_CONTEXT =
    "archived_proposal_batch_braided_child_process"

const OBJECT_SCHEMA = "scientific-closed-object-kernel@v1-candidate"
const OBJECT_SCOPE =
    "one_frozen_closed_presentation_only_no_solver_no_set_claim"
const CHILD_SCHEMA = "scientific-braided-child-kernel@v1-candidate"
const CHILD_SCOPE =
    "one_complete_r_child_bound_to_one_proved_fusion_parent_no_fusion_replay"
const PARENT_PROFILE = "fusion-category-validity@v1"

_stage(verdict) = Dict{String,Any}(
    "outcome" => String(verdict[1]),
    "detail" => String(verdict[2]))
_stage(outcome, detail) = Dict{String,Any}(
    "outcome" => String(outcome), "detail" => String(detail))

function _sha256_file(path)
    bytes2hex(SHA.sha256(read(path)))
end

function _validate_runtime_request(path, expected_context)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("local-verification batch runtime request fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported local-verification batch runtime request")
    runtime["observation_context"] == expected_context ||
        error("local-verification batch runtime context changed")
    body = runtime["body"]
    body isa AbstractDict ||
        error("local-verification batch runtime body is absent")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        get(body, key, nothing) == observed[key] ||
            error("local-verification batch runtime changed at $key")
    end
    runtime
end

function _object_result(
        outcome, profile, indexing, detail;
        contract, fusion = nothing, braided = nothing)
    Dict{String,Any}(
        "schema" => OBJECT_SCHEMA,
        "scope" => OBJECT_SCOPE,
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

function _child_result(
        outcome, indexing, detail;
        contract, parent_binding = nothing, braided = nothing,
        parent_receipt_consumed = false,
        braided_child_predicate_evaluated = false)
    Dict{String,Any}(
        "schema" => CHILD_SCHEMA,
        "scope" => CHILD_SCOPE,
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

function _item_failure(mode, profile, error)
    (error isa InterruptException || error isa OutOfMemoryError) && throw(error)
    if error isa Verify.SpecificationInputError ||
       error isa Verify.Exact.ExactInputError
        detail = "the item failed the exact closed-presentation contract"
        stage = _stage(:INPUT_INVALID, "exact presentation contract failure")
        return mode == "primary" ?
            _object_result(
                "INPUT_INVALID", profile, "UNKNOWN", detail;
                contract = stage) :
            _child_result(
                "INPUT_INVALID", "UNKNOWN", detail;
                contract = stage)
    elseif error isa Verify.VerifierCapabilityError
        detail = "the exact verifier does not implement this item profile"
        stage = _stage(:UNSUPPORTED, "exact verifier capability boundary")
        return mode == "primary" ?
            _object_result(
                "UNSUPPORTED", profile, "UNKNOWN", detail;
                contract = stage) :
            _child_result(
                "UNSUPPORTED", "UNKNOWN", detail;
                contract = stage)
    end
    # The exception-safety of Nemo/Oscar/Singular and this shared Julia state
    # is not established for arbitrary backend failures.  Continuing could
    # therefore turn a contaminated sibling into a false PROVED result.
    throw(error)
end

function _load_v3(
        path; document = nothing, progress = nothing)
    document === nothing && (document = Verify.load_spec_document(path))
    get(document, "schema", nothing) == "spec@v3" ||
        throw(Verify.SpecificationInputError(
            "local-verification batch requires spec@v3"))
    indexing = get(document, "indexing", nothing)
    loaded = if indexing == "scalar@v1"
        Verify._load_spec_v3_scalar_envelope(
            path; document = document, progress = progress)
    elseif indexing == "multiplicity@v2"
        Verify._load_spec_v3_matrix_envelope(
            path; document = document, progress = progress)
    else
        throw(Verify.SpecificationInputError(
            "local-verification batch requires scalar@v1 or multiplicity@v2 indexing"))
    end
    indexing, loaded
end

function _metadata_gate(loaded, indexing)
    indexing == "scalar@v1" &&
        return Verify._scalar_metadata_gate(loaded)
    isempty(loaded.unrecognised) ||
        return (
            :INPUT_INCOMPLETE,
            "exact specification has $(length(loaded.unrecognised)) unrecognised symbols")
    nothing
end

function verify_closed_object(
        path, profile; progress = nothing, coefficient_home = nothing,
        based_ring_cache = nothing, counters = nothing,
        scalar_only::Val{SCALAR_ONLY} = Val(false)) where {SCALAR_ONLY}
    (SCALAR_ONLY ? profile == "braided_fusion_category" :
     profile in ("fusion_category", "braided_fusion_category")) ||
        return _object_result(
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
    SCALAR_ONLY && indexing != "scalar@v1" &&
        throw(Verify.SpecificationInputError("scalar checker requires indexing=scalar@v1"))
    coefficient_home === nothing || indexing == "multiplicity@v2" ||
        error("coefficient coordinates are supported only for the matrix arithmetic route")
    loaded = if SCALAR_ONLY
        Verify._load_spec_v3_scalar_envelope(path; document = document, progress = progress)
    else
        last(_load_v3(path; document = document, progress = progress))
    end
    contract = Dict{String,Any}(
        "outcome" => "PROVED",
        "detail" => "exact spec@v3 bytes, indexing, and coefficient domains loaded")
    fusion_verdict = if SCALAR_ONLY
        Verify.ClosedScalar.verify_fusion(loaded; progress = progress)
    elseif based_ring_cache === nothing
        indexing == "scalar@v1" ?
        Verify._verify_fusion_category_loaded(
            loaded; progress = progress) :
        Verify._verify_fusion_category_v2_loaded(
            loaded; progress = progress, coefficient_home = coefficient_home)
    else
        metadata_error = _metadata_gate(loaded, indexing)
        if metadata_error !== nothing
            metadata_error
        else
            domain_key = Verify._based_ring_domain_key(loaded)
            certified = get!(based_ring_cache, domain_key) do
                counters["based_ring_evaluation_count"] += 1
                Verify._certify_based_ring_domain_loaded(loaded)
            end
            if certified.domain === nothing
                certified.verdict
            else
                counters["fusion_presentation_evaluation_count"] += 1
                indexing == "scalar@v1" ?
                    Verify._verify_fusion_category_loaded(
                        loaded, certified.domain; progress = progress) :
                    Verify._verify_fusion_category_v2_loaded(
                        loaded, certified.domain; progress = progress)
            end
        end
    end
    fusion = _stage(fusion_verdict)
    fusion_verdict[1] == :PROVED ||
        return _object_result(
            String(fusion_verdict[1]), profile, indexing,
            String(fusion_verdict[2]);
            contract = contract, fusion = fusion)
    profile == "fusion_category" &&
        return _object_result(
            "PROVED", profile, indexing,
            "the supplied complete presentation satisfies the exact fusion-category proposition";
            contract = contract, fusion = fusion)

    counters === nothing || (counters["braided_presentation_evaluation_count"] += 1)
    braided_verdict = indexing == "scalar@v1" ?
        Verify._verify_braided_after_fusion_loaded(
            loaded; progress = progress) :
        Verify._verify_braided_after_fusion_v2_loaded(
            loaded; progress = progress)
    braided = _stage(braided_verdict)
    _object_result(
        String(braided_verdict[1]), profile, indexing,
        String(braided_verdict[2]);
        contract = contract, fusion = fusion, braided = braided)
end

function _primary_item(
        path, profile, based_ring_cache, counters; progress = nothing)
    try
        profile in ("fusion_category", "braided_fusion_category") ||
            throw(Verify.SpecificationInputError(
                "unsupported closed-object categorical profile"))
        verify_closed_object(
            path, profile; based_ring_cache = based_ring_cache,
            counters = counters, progress = progress)
    catch error
        _item_failure("primary", profile, error)
    end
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
    get(subject, "sha256", nothing) == bytes2hex(SHA.sha256(parent_raw)) ||
        error("braided-child parent bytes differ from their receipt")
    receipt
end

function _same_fusion_parent(parent, child)
    parent_labels, parent_unit, parent_N, parent_F, _ = parent.data
    child_labels, child_unit, child_N, child_F, _ = child.data
    parent_labels == child_labels &&
        parent_unit == child_unit &&
        parent_N == child_N &&
        parent_F == child_F
end

_role_progress(progress, role) =
    progress === nothing ? nothing :
    event -> progress(merge(
        event, (subject_role = String(role),)))

function _verify_braided_child_loaded(
        parent, child, indexing; progress = nothing, counters = nothing)
    Base.@nospecialize parent child
    contract = _stage(
        :PROVED,
        "exact parent receipt and complete parent/child spec@v3 bytes loaded")
    metadata_error = _metadata_gate(child, indexing)
    metadata_error === nothing ||
        return _child_result(
            String(metadata_error[1]), indexing, String(metadata_error[2]);
            contract = contract,
            parent_binding = _stage(metadata_error),
            parent_receipt_consumed = true)
    _same_fusion_parent(parent, child) ||
        return _child_result(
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
    counters === nothing || (counters["braided_presentation_evaluation_count"] += 1)
    braided_verdict = indexing == "scalar@v1" ?
        Verify._verify_braided_after_fusion_loaded(
            child; progress = progress) :
        Verify._verify_braided_after_fusion_v2_loaded(
            child; progress = progress)
    braided = _stage(braided_verdict)
    _child_result(
        String(braided_verdict[1]), indexing, String(braided_verdict[2]);
        contract = contract,
        parent_binding = binding,
        braided = braided,
        parent_receipt_consumed = true,
        braided_child_predicate_evaluated = true)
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
        return _child_result(
            "INPUT_INVALID", indexing,
            "braided child and fusion parent have incompatible indexing";
            contract = contract,
            parent_binding = _stage(
                :INPUT_INVALID,
                "parent and child indexing do not match"),
            parent_receipt_consumed = true)

    _, parent = _load_v3(
        parent_path; document = parent_document,
        progress = _role_progress(progress, "parent"))
    _, child = _load_v3(
        child_path; document = child_document,
        progress = _role_progress(progress, "child"))
    _verify_braided_child_loaded(parent, child, indexing; progress = progress)
end

function _child_item(
        path, parent, indexing, counters; progress = nothing)
    try
        # Preserve the established child-oracle stage boundary: syntactically
        # exact JSON is first compared to the parent's indexing, and an
        # indexing mismatch is a parent-binding failure.  Full spec@v3 shape
        # loading follows only after that cheap exact comparison.
        child_document = Verify.load_spec_document(path)
        contract = _stage(
            :PROVED,
            "exact parent receipt and complete parent/child spec@v3 bytes loaded")
        child_indexing = get(child_document, "indexing", nothing)
        child_indexing == indexing ||
            return _child_result(
                "INPUT_INVALID", "UNKNOWN",
                "braided child and fusion parent have incompatible indexing";
                contract = contract,
                parent_binding = _stage(
                    :INPUT_INVALID,
                    "parent and child indexing do not match"),
                parent_receipt_consumed = true)
        _, child = _load_v3(
            path; document = child_document,
            progress = progress)
        _verify_braided_child_loaded(
            parent, child, indexing; progress = progress, counters = counters)
    catch error
        _item_failure("braided_child", "braided_fusion_category", error)
    end
end

function _load_request(path)
    request = JSON.parsefile(path)
    Set(keys(request)) == Set([
        "schema", "mode", "items", "parent_path",
        "parent_receipt_path"]) ||
        error("local-verification batch request fields changed")
    request["schema"] == REQUEST_SCHEMA ||
        error("unsupported local-verification batch request")
    mode = request["mode"]
    mode in ("primary", "braided_child") ||
        error("unsupported local-verification batch mode")
    items = request["items"]
    items isa AbstractVector && !isempty(items) ||
        error("local-verification batch requires a nonempty item list")
    expected_fields = mode == "primary" ?
        Set(["item_id", "subject_path", "categorical_profile"]) :
        Set(["item_id", "subject_path"])
    all(row -> row isa AbstractDict && Set(keys(row)) == expected_fields,
        items) || error("local-verification batch item fields changed")
    ids = [row["item_id"] for row in items]
    all(value -> value isa String && !isempty(value), ids) ||
        error("local-verification batch item identity is invalid")
    length(Set(ids)) == length(ids) ||
        error("local-verification batch repeats an item identity")
    all(row -> row["subject_path"] isa String &&
               !isempty(row["subject_path"]), items) ||
        error("local-verification batch subject path is invalid")
    if mode == "primary"
        request["parent_path"] === nothing ||
            error("primary batch unexpectedly supplied a parent")
        request["parent_receipt_path"] === nothing ||
            error("primary batch unexpectedly supplied a parent receipt")
        all(row -> row["categorical_profile"] isa String,
            items) || error("primary batch profile is invalid")
    else
        request["parent_path"] isa String &&
            !isempty(request["parent_path"]) ||
            error("braided-child batch parent path is absent")
        request["parent_receipt_path"] isa String &&
            !isempty(request["parent_receipt_path"]) ||
            error("braided-child batch parent receipt path is absent")
    end
    request
end

function _item_evaluation(before, after)
    fields = (
        "based_ring_c1_evaluated" => "based_ring_evaluation_count",
        "fusion_c4_evaluated" => "fusion_presentation_evaluation_count",
        "braided_c5_evaluated" => "braided_presentation_evaluation_count",
    )
    result = Dict{String,Bool}()
    for (flag, counter) in fields
        delta = after[counter] - before[counter]
        delta in (0, 1) || error(
            "one local-verification item changed $counter by $delta")
        result[flag] = delta == 1
    end
    result
end

function verify_batch(
        request;
        primary_evaluator = _primary_item,
        child_evaluator = _child_item)
    mode = request["mode"]
    items = request["items"]
    counters = Dict{String,Int}(
        "based_ring_evaluation_count" => 0,
        "fusion_presentation_evaluation_count" => 0,
        "braided_presentation_evaluation_count" => 0,
        "parent_load_count" => 0)
    results = Any[]
    parent_sha256 = nothing
    parent_receipt_sha256 = nothing
    if mode == "primary"
        cache = Dict{Any,Any}()
        for (item_ordinal, row) in enumerate(items)
            before = copy(counters)
            progress = verifier_progress_callback(
                "category_local_verifier", PRIMARY_CONTEXT,
                "primary-item-$(item_ordinal)")
            kernel = primary_evaluator(
                row["subject_path"], row["categorical_profile"],
                cache, counters; progress = progress)
            push!(results, Dict{String,Any}(
                "item_id" => row["item_id"],
                "subject_sha256" => _sha256_file(row["subject_path"]),
                "evaluation" => _item_evaluation(before, counters),
                "kernel" => kernel))
        end
        exact_n_domain_count = length(cache)
    else
        parent_path = request["parent_path"]
        parent_receipt_path = request["parent_receipt_path"]
        _validate_parent_receipt(parent_receipt_path, parent_path)
        parent_progress = verifier_progress_callback(
            "category_local_verifier", CHILD_CONTEXT,
            "braided-parent")
        indexing, parent = _load_v3(
            parent_path; progress = parent_progress)
        counters["parent_load_count"] = 1
        parent_sha256 = _sha256_file(parent_path)
        parent_receipt_sha256 = _sha256_file(parent_receipt_path)
        for (item_ordinal, row) in enumerate(items)
            before = copy(counters)
            progress = verifier_progress_callback(
                "category_local_verifier", CHILD_CONTEXT,
                "braided-child-item-$(item_ordinal)")
            kernel = child_evaluator(
                row["subject_path"], parent, indexing, counters;
                progress = progress)
            push!(results, Dict{String,Any}(
                "item_id" => row["item_id"],
                "subject_sha256" => _sha256_file(row["subject_path"]),
                "evaluation" => _item_evaluation(before, counters),
                "kernel" => kernel))
        end
        exact_n_domain_count = 0
    end
    Dict{String,Any}(
        "schema" => BATCH_SCHEMA,
        "scope" => BATCH_SCOPE,
        "mode" => mode,
        "item_ids" => [row["item_id"] for row in items],
        "item_count" => length(items),
        "result_count" => length(results),
        "results" => results,
        "parent_sha256" => parent_sha256,
        "parent_receipt_sha256" => parent_receipt_sha256,
        "diagnostics" => Dict{String,Any}(
            "kernel_process_launch_attempt_count" => 1,
            "kernel_process_started_count" => 1,
            "kernel_runtime_binding_validation_count" => 1,
            "exact_n_domain_count" => exact_n_domain_count,
            "based_ring_evaluation_count" =>
                counters["based_ring_evaluation_count"],
            "fusion_presentation_evaluation_count" =>
                counters["fusion_presentation_evaluation_count"],
            "braided_presentation_evaluation_count" =>
                counters["braided_presentation_evaluation_count"],
            "parent_load_count" => counters["parent_load_count"],
            "shared_process_local_batch" => true,
            "fresh_process_per_item" => false,
            "independent_replay_shared" => false),
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "solution_family_exhaustion_computed" => false,
        "equivalence_computed" => false,
        "category_identity_computed" => false,
        "writer_invoked" => false)
end

function _batch_main()
    length(ARGS) == 3 || error(
        "usage: scientific_local_verification_driver.jl batch " *
        "REQUEST RUNTIME_ATTESTATION OUTPUT")
    request_path, runtime_path, output_path = ARGS
    request = _load_request(request_path)
    context = request["mode"] == "primary" ?
        PRIMARY_CONTEXT : CHILD_CONTEXT
    _validate_runtime_request(runtime_path, context)
    result = verify_batch(request)
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
end

function _child_main()
    length(ARGS) == 5 || error(
        "usage: scientific_local_verification_driver.jl child " *
        "PARENT_SPEC CHILD_SPEC PARENT_RECEIPT RUNTIME_ATTESTATION OUTPUT")
    parent_path, child_path, parent_receipt_path, runtime_path, output_path =
        ARGS
    progress = ScientificExactVerifierProgress.verifier_progress_callback(
        "category_braided_child", "PARENT_BOUND_CHILD", "child")
    result = try
        _validate_runtime_request(runtime_path, "braided_child_from_fusion_parent_process")
        verify_braided_child(
            parent_path, child_path, parent_receipt_path;
            progress = progress)
    catch error
        if error isa Verify.SpecificationInputError ||
           error isa Verify.Exact.ExactInputError
            _child_result(
                "INPUT_INVALID", "UNKNOWN",
                "the parent or child failed the exact closed-presentation contract";
                contract = _stage(
                    :INPUT_INVALID,
                    "exact parent/child presentation contract failure"))
        elseif error isa Verify.VerifierCapabilityError
            _child_result(
                "UNSUPPORTED", "UNKNOWN",
                "the exact verifier does not implement this child profile";
                contract = _stage(
                    :UNSUPPORTED,
                    "exact braided-child verifier capability boundary"))
        elseif error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        else
            _child_result(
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

function _single_main(; scalar_only::Val{SCALAR_ONLY} = Val(false)) where {SCALAR_ONLY}
    length(ARGS) in (4, 5) || error(
        "usage: scientific_local_verification_driver.jl single " *
        "SUBJECT PROFILE RUNTIME_ATTESTATION OUTPUT [COEFFICIENT_COORDINATES]")
    subject_path, profile, runtime_path, output_path = ARGS[1:4]
    SCALAR_ONLY && length(ARGS) != 4 && error("scalar input has no coefficient-home argument")
    progress = ScientificExactVerifierProgress.verifier_progress_callback(
        "category_closed_object", "PRIMARY_CLOSED_OBJECT", "subject")
    result = try
        _validate_runtime_request(runtime_path, "single_closed_presentation_primary_process")
        home = if !SCALAR_ONLY && length(ARGS) == 5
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
            subject_path, profile; progress = progress, coefficient_home = home,
            scalar_only = scalar_only)
    catch error
        if error isa Verify.SpecificationInputError ||
           error isa Verify.Exact.ExactInputError
            _object_result(
                "INPUT_INVALID", profile, "UNKNOWN",
                "the subject failed the exact closed-presentation contract";
                contract = Dict{String,Any}(
                    "outcome" => "INPUT_INVALID",
                    "detail" => "exact closed-presentation contract failure"))
        elseif error isa Verify.VerifierCapabilityError
            _object_result(
                "UNSUPPORTED", profile, "UNKNOWN",
                "the exact verifier does not implement this subject profile";
                contract = Dict{String,Any}(
                    "outcome" => "UNSUPPORTED",
                    "detail" => "exact verifier capability boundary"))
        elseif error isa InterruptException || error isa OutOfMemoryError
            rethrow()
        else
            _object_result(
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

function _campaign_main()
    length(ARGS) == 3 || error(
        "usage: scientific_local_verification_driver.jl campaign " *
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

if abspath(PROGRAM_FILE) == abspath(@__FILE__)
    # Select before compiling a mode; a child must not compile campaign entry.
    isempty(ARGS) && error("expected one verification mode: single, child, batch, campaign")
    mode = popfirst!(ARGS)
    if mode in ("single", "scalar")
        # Specialize the selected input domain; a narrow scalar invocation must
        # not compile the unused matrix/coefficient-coordinate branches.
        _single_main(; scalar_only = Val(mode == "scalar"))
    elseif mode == "child"
        _child_main()
    elseif mode == "batch"
        _batch_main()
    elseif mode == "campaign"
        _campaign_main()
    else
        error("unsupported verification mode")
    end
end
