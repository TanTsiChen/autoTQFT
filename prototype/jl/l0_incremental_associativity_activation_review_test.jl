#!/usr/bin/env julia

using Test

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalExhaustionCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityCandidate.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningQualification.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityQualification.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityPerformanceQualification.jl"))
include(joinpath(
    @__DIR__, "src", "L0IncrementalAssociativityActivationReview.jl"))

using .CanonicalIdentity: canonical_bytes
using .L0IncrementalAssociativityActivationReview

const PERF = L0IncrementalAssociativityPerformanceQualification
const REVIEW = L0IncrementalAssociativityActivationReview
const SNAPSHOT = "1"^40

function fake_performance(; faster=true)
    baseline = faster ? 200 : 100
    plan = 5
    search = 100
    total = plan + search
    comparison = Dict{String,Any}(
        "baseline_wall_nanoseconds" => baseline,
        "incremental_plan_wall_nanoseconds" => plan,
        "incremental_search_wall_nanoseconds" => search,
        "incremental_total_wall_nanoseconds" => total,
        "wall_nanoseconds_saved" => baseline - total,
        "candidate_faster_observed" => faster,
        "nodes" => 61523269,
        "associativity_prunes" => 60802745,
        "canonical_prunes" => 720525,
        "leaves" => 0,
        "accepted_rings" => 0,
        "incremental_associativity_equation_checks" => 123,
        "nodes_exact_equal" => true,
        "prunes_exact_equal" => true,
        "leaves_exact_equal" => true,
        "accepted_rings_exact_equal" => true,
        "retained_ring_bytes_exact_equal" => true,
        "persisted_subtree_exact_equal" => true,
    )
    Dict{String,Any}(
        "schema" => PERF.PERFORMANCE_SCHEMA,
        "qualification_id" =>
            "l0-incremental-associativity-performance-qualification-sha256-" *
            "2"^64,
        "body" => Dict{String,Any}(
            "code_snapshot" => "3"^40,
            "correctness_qualification" => Dict{String,Any}(
                "schema" =>
                    "l0-incremental-associativity-qualification@v1-candidate",
                "qualification_id" => PERF.QUALIFICATION_ID,
                "byte_count" => 1,
                "sha256" => PERF.QUALIFICATION_SHA256,
                "qualified_ranks" => [2, 3, 4, 5, 6, 7],
                "subtree_count" => 2075,
                "accepted_ring_count" => 114,
                "candidate_activated" => false,
            ),
            "input" => Dict{String,Any}(
                "campaign" => Dict{String,Any}(),
                "subtree" => Dict{String,Any}(
                    "subtree_id" =>
                        "L0PC2S-sha256-5c9ac339a2325913e956a59efc2afef68ecb23ab73a9b83cbef6b51e2bf27e65",
                    "rank" => 8,
                    "persisted_nodes" => 61523269,
                ),
            ),
            "source_bindings" => Any[],
            "runtime_profile" => Dict{String,Any}(),
            "comparison" => comparison,
            "qualification" => Dict{String,Any}(
                "current_candidate_bytes_measured" => true,
                "fixed_rank_eight_stress_subtree" => true,
                "whole_rank_performance_claimed" => false,
                "performance_threshold_used" => false,
                "candidate_activated" => false,
            ),
            "authorities" => deepcopy(PERF.FALSE_AUTHORITIES),
        ),
    )
end

positive = fake_performance()
positive_raw = canonical_bytes(positive)
review = REVIEW._review_from_performance(positive, positive_raw, SNAPSHOT)
@test REVIEW._validate_review_document(
    review, positive, positive_raw, SNAPSHOT) == review
@test review["body"]["decision"] == "REVIEW_FOR_SEPARATE_ACTIVATION"
@test review["body"]["review_state"]["ready_for_human_review"] === true
@test review["body"]["review_state"]["candidate_activated"] === false
@test all(value === false for value in values(review["body"]["authorities"]))

negative = fake_performance(faster=false)
negative_raw = canonical_bytes(negative)
retained = REVIEW._review_from_performance(negative, negative_raw, SNAPSHOT)
@test retained["body"]["decision"] == "RETAIN_CURRENT_IMPLEMENTATION"
@test retained["body"]["review_state"]["ready_for_human_review"] === false
@test retained["body"]["review_state"]["candidate_faster_observed"] === false

changed = deepcopy(review)
changed["body"]["authorities"]["activation_authority"] = true
@test_throws REVIEW.ActivationReviewError REVIEW._validate_review_document(
    changed, positive, positive_raw, SNAPSHOT)

changed = deepcopy(review)
changed["body"]["decision"] = "RETAIN_CURRENT_IMPLEMENTATION"
@test_throws REVIEW.ActivationReviewError REVIEW._validate_review_document(
    changed, positive, positive_raw, SNAPSHOT)

changed = deepcopy(review)
changed["body"]["review_state"]["candidate_activated"] = true
@test_throws REVIEW.ActivationReviewError REVIEW._validate_review_document(
    changed, positive, positive_raw, SNAPSHOT)

@test_throws REVIEW.ActivationReviewError REVIEW._review_from_performance(
    positive, vcat(positive_raw, UInt8('\n')), SNAPSHOT)

bool_timing = fake_performance()
bool_timing["body"]["comparison"]["baseline_wall_nanoseconds"] = true
@test_throws REVIEW.ActivationReviewError REVIEW._review_from_performance(
    bool_timing, canonical_bytes(bool_timing), SNAPSHOT)

unequal = fake_performance()
unequal["body"]["comparison"]["retained_ring_bytes_exact_equal"] = false
@test_throws REVIEW.ActivationReviewError REVIEW._review_from_performance(
    unequal, canonical_bytes(unequal), SNAPSHOT)

@test length(REVIEW.REVIEW_FILES) == 3
@test length(REVIEW.FALSE_AUTHORITIES) == 9

println(
    "L0 incremental-associativity activation review focused tests: PASS " *
    "positive=review negative=retain activated=false authorities=false")
