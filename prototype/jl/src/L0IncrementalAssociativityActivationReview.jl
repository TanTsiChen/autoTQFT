"""Authority-free review of incremental L0 associativity activation.

The review consumes one fully validated current-byte performance artifact and
the correctness qualification already bound by that artifact.  It records
whether the candidate was faster on the fixed rank-eight stress subtree, but
never activates code.  A positive review only recommends a separate,
versioned activation change; a non-positive observation retains the current
implementation.
"""
module L0IncrementalAssociativityActivationReview

import SHA

using ..CanonicalIdentity: canonical_bytes
using ..L0PartialCanonicalExhaustionCandidate
using ..L0IncrementalAssociativityPerformanceQualification

export build_review, validate_review, REVIEW_SCHEMA, FALSE_AUTHORITIES

const REVIEW_SCHEMA =
    "l0-incremental-associativity-activation-review@v1-candidate"
const REVIEW_ID_PREFIX =
    "l0-incremental-associativity-activation-review-sha256-"
const REPO = normpath(joinpath(@__DIR__, "..", "..", ".."))
const REVIEW_FILES = [
    (
        "prototype/jl/src/L0IncrementalAssociativityActivationReview.jl",
        @__FILE__,
    ),
    (
        "prototype/jl/l0_incremental_associativity_activation_review.jl",
        normpath(joinpath(
            @__DIR__, "..",
            "l0_incremental_associativity_activation_review.jl")),
    ),
    (
        "prototype/schemas/l0_incremental_associativity_activation_review_v1_candidate.schema.json",
        normpath(joinpath(
            @__DIR__, "..", "..", "schemas",
            "l0_incremental_associativity_activation_review_v1_candidate.schema.json")),
    ),
]
const FALSE_AUTHORITIES = Dict{String,Any}(
    "scientific_authority" => false,
    "exhaustion_authority" => false,
    "release_authority" => false,
    "activation_authority" => false,
    "performance_activation_authority" => false,
    "writer_authority" => false,
    "product_authority" => false,
    "resume_authority" => false,
    "standalone_authority" => false,
)

struct ActivationReviewError <: Exception
    message::String
end
Base.showerror(io::IO, error::ActivationReviewError) = print(io, error.message)

reject(message) = throw(ActivationReviewError(message))
_sha256(bytes) = SHA.bytes2hex(SHA.sha256(bytes))

function _strict_keys(value, expected, label)
    value isa AbstractDict && Set(keys(value)) == Set(expected) ||
        reject(label * " has an invalid field set")
    value
end

function _snapshot(value, label)
    text = String(value)
    occursin(r"\A(?:[0-9a-f]{40}|[0-9a-f]{64})\z", text) ||
        reject(label * " requires a full code snapshot")
    text
end

function _binding(label, path)
    raw = try
        read(path)
    catch error
        reject("activation-review source is unavailable: " *
               sprint(showerror, error))
    end
    Dict{String,Any}(
        "path" => label,
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
    )
end

_source_bindings() = [_binding(label, path) for (label, path) in REVIEW_FILES]

function _nonnegative_integer(value, label)
    value isa Integer && !(value isa Bool) && value >= 0 ||
        reject(label * " is not a nonnegative integer")
    Int(value)
end

function _performance_reference(performance, raw)
    _strict_keys(
        performance, ["schema", "qualification_id", "body"],
        "performance qualification")
    performance["schema"] ==
        L0IncrementalAssociativityPerformanceQualification.PERFORMANCE_SCHEMA ||
        reject("activation review received the wrong performance schema")
    raw isa AbstractVector{UInt8} ||
        reject("activation review performance bytes are invalid")
    canonical_bytes(performance) == raw ||
        reject("activation review performance bytes are not canonical")
    body = _strict_keys(performance["body"], [
        "code_snapshot", "correctness_qualification", "input",
        "source_bindings", "runtime_profile", "comparison",
        "qualification", "authorities",
    ], "performance body")
    comparison = _strict_keys(body["comparison"], [
        "baseline_wall_nanoseconds", "incremental_plan_wall_nanoseconds",
        "incremental_search_wall_nanoseconds",
        "incremental_total_wall_nanoseconds", "wall_nanoseconds_saved",
        "candidate_faster_observed", "nodes", "associativity_prunes",
        "canonical_prunes", "leaves", "accepted_rings",
        "incremental_associativity_equation_checks", "nodes_exact_equal",
        "prunes_exact_equal", "leaves_exact_equal",
        "accepted_rings_exact_equal", "retained_ring_bytes_exact_equal",
        "persisted_subtree_exact_equal",
    ], "performance comparison")
    for name in [
            "baseline_wall_nanoseconds", "incremental_plan_wall_nanoseconds",
            "incremental_search_wall_nanoseconds",
            "incremental_total_wall_nanoseconds"]
        _nonnegative_integer(comparison[name], name)
    end
    comparison["wall_nanoseconds_saved"] isa Integer &&
        !(comparison["wall_nanoseconds_saved"] isa Bool) ||
        reject("saved wall time is not an integer")
    comparison["incremental_total_wall_nanoseconds"] ==
        comparison["incremental_plan_wall_nanoseconds"] +
        comparison["incremental_search_wall_nanoseconds"] ||
        reject("incremental total timing differs")
    comparison["wall_nanoseconds_saved"] ==
        comparison["baseline_wall_nanoseconds"] -
        comparison["incremental_total_wall_nanoseconds"] ||
        reject("saved wall time differs")
    faster = comparison["candidate_faster_observed"]
    faster isa Bool && faster === (
        comparison["baseline_wall_nanoseconds"] >
        comparison["incremental_total_wall_nanoseconds"]) ||
        reject("performance ordering differs")
    all(comparison[name] === true for name in [
        "nodes_exact_equal", "prunes_exact_equal", "leaves_exact_equal",
        "accepted_rings_exact_equal", "retained_ring_bytes_exact_equal",
        "persisted_subtree_exact_equal",
    ]) || reject("performance scientific equality is incomplete")
    qualification = body["qualification"]
    qualification["current_candidate_bytes_measured"] === true &&
        qualification["fixed_rank_eight_stress_subtree"] === true &&
        qualification["whole_rank_performance_claimed"] === false &&
        qualification["performance_threshold_used"] === false &&
        qualification["candidate_activated"] === false ||
        reject("performance qualification boundary differs")
    all(value === false for value in values(body["authorities"])) ||
        reject("performance qualification crossed an authority boundary")
    correctness = body["correctness_qualification"]
    correctness["qualification_id"] ==
        L0IncrementalAssociativityPerformanceQualification.QUALIFICATION_ID &&
        correctness["sha256"] ==
            L0IncrementalAssociativityPerformanceQualification.QUALIFICATION_SHA256 &&
        correctness["qualified_ranks"] == [2, 3, 4, 5, 6, 7] &&
        correctness["subtree_count"] == 2075 &&
        correctness["accepted_ring_count"] == 114 &&
        correctness["candidate_activated"] === false ||
        reject("performance correctness qualification differs")
    subtree = body["input"]["subtree"]
    subtree["rank"] == 8 && subtree["persisted_nodes"] == 61523269 ||
        reject("performance stress subtree differs")
    Dict{String,Any}(
        "schema" => performance["schema"],
        "qualification_id" => performance["qualification_id"],
        "byte_count" => length(raw),
        "sha256" => _sha256(raw),
        "code_snapshot" => body["code_snapshot"],
        "correctness_qualification_id" => correctness["qualification_id"],
        "stress_subtree_id" => subtree["subtree_id"],
        "baseline_wall_nanoseconds" => comparison[
            "baseline_wall_nanoseconds"],
        "incremental_plan_wall_nanoseconds" => comparison[
            "incremental_plan_wall_nanoseconds"],
        "incremental_search_wall_nanoseconds" => comparison[
            "incremental_search_wall_nanoseconds"],
        "incremental_total_wall_nanoseconds" => comparison[
            "incremental_total_wall_nanoseconds"],
        "wall_nanoseconds_saved" => comparison["wall_nanoseconds_saved"],
        "candidate_faster_observed" => faster,
        "scientific_projection_exact_equal" => true,
    )
end

function _review_from_performance(performance, raw, review_snapshot)
    reference = _performance_reference(performance, raw)
    faster = reference["candidate_faster_observed"]
    body = Dict{String,Any}(
        "code_snapshot" => _snapshot(
            review_snapshot, "activation review"),
        "performance_qualification" => reference,
        "review_source_bindings" => _source_bindings(),
        "decision" => faster ?
            "REVIEW_FOR_SEPARATE_ACTIVATION" :
            "RETAIN_CURRENT_IMPLEMENTATION",
        "review_state" => Dict{String,Any}(
            "complete_correctness_qualification_reopened" => true,
            "current_byte_performance_qualification_reopened" => true,
            "rank_independent_formal_kernel_previously_typechecked" => true,
            "fixed_rank_eight_stress_subtree_exact_equal" => true,
            "candidate_faster_observed" => faster,
            "whole_rank_performance_claimed" => false,
            "performance_threshold_used" => false,
            "human_scientific_review_recorded" => false,
            "ready_for_human_review" => faster,
            "separate_versioned_activation_change_required" => true,
            "candidate_activated" => false,
        ),
        "authorities" => deepcopy(FALSE_AUTHORITIES),
    )
    document = Dict{String,Any}(
        "schema" => REVIEW_SCHEMA,
        "review_id" => REVIEW_ID_PREFIX * _sha256(canonical_bytes(body)),
        "body" => body,
    )
    _validate_review_document(document, performance, raw, review_snapshot)
end

function _validate_review_document(
        document, performance, raw, review_snapshot)
    _strict_keys(document, ["schema", "review_id", "body"],
                 "activation review")
    document["schema"] == REVIEW_SCHEMA ||
        reject("activation review schema differs")
    body = _strict_keys(document["body"], [
        "code_snapshot", "performance_qualification",
        "review_source_bindings", "decision", "review_state", "authorities",
    ], "activation review body")
    body["code_snapshot"] == _snapshot(
        review_snapshot, "activation review") ||
        reject("activation review snapshot differs")
    reference = _performance_reference(performance, raw)
    body["performance_qualification"] == reference ||
        reject("activation review performance reference differs")
    body["review_source_bindings"] == _source_bindings() ||
        reject("activation review source bindings differ")
    faster = reference["candidate_faster_observed"]
    body["decision"] == (faster ?
        "REVIEW_FOR_SEPARATE_ACTIVATION" :
        "RETAIN_CURRENT_IMPLEMENTATION") ||
        reject("activation review decision differs")
    body["review_state"] == Dict{String,Any}(
        "complete_correctness_qualification_reopened" => true,
        "current_byte_performance_qualification_reopened" => true,
        "rank_independent_formal_kernel_previously_typechecked" => true,
        "fixed_rank_eight_stress_subtree_exact_equal" => true,
        "candidate_faster_observed" => faster,
        "whole_rank_performance_claimed" => false,
        "performance_threshold_used" => false,
        "human_scientific_review_recorded" => false,
        "ready_for_human_review" => faster,
        "separate_versioned_activation_change_required" => true,
        "candidate_activated" => false,
    ) || reject("activation review state differs")
    body["authorities"] == FALSE_AUTHORITIES ||
        reject("activation review crossed an authority boundary")
    document["review_id"] ==
        REVIEW_ID_PREFIX * _sha256(canonical_bytes(body)) ||
        reject("activation review identity differs")
    document
end

function _load_performance(path, root, performance_snapshot)
    raw = read(path)
    performance =
        L0IncrementalAssociativityPerformanceQualification.
            load_performance_qualification(
                path, root, _snapshot(
                    performance_snapshot, "performance qualification"))
    canonical_bytes(performance) == raw ||
        reject("performance qualification is not canonical exact bytes")
    performance, raw
end

function build_review(
        performance_path::AbstractString,
        rank_eight_campaign_root::AbstractString,
        performance_snapshot::AbstractString,
        review_snapshot::AbstractString)
    performance, raw = _load_performance(
        performance_path, rank_eight_campaign_root, performance_snapshot)
    _review_from_performance(performance, raw, review_snapshot)
end

function validate_review(
        document,
        performance_path::AbstractString,
        rank_eight_campaign_root::AbstractString,
        performance_snapshot::AbstractString,
        review_snapshot::AbstractString)
    performance, raw = _load_performance(
        performance_path, rank_eight_campaign_root, performance_snapshot)
    _validate_review_document(document, performance, raw, review_snapshot)
end

end
