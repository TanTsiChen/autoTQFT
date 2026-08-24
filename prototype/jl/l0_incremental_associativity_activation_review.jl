#!/usr/bin/env julia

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

using .CanonicalIdentity: canonical_json
using .L0IncrementalAssociativityActivationReview

length(ARGS) == 4 || error(
    "usage: activation-review <performance-json> <rank8-root> " *
    "<performance-snapshot> <review-snapshot>")
review = build_review(ARGS[1], ARGS[2], ARGS[3], ARGS[4])
validate_review(review, ARGS[1], ARGS[2], ARGS[3], ARGS[4])
print(canonical_json(review))
