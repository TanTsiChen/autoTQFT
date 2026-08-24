#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))
include(joinpath(@__DIR__, "src", "L0PartialCanonicalPruningCandidate.jl"))
include(joinpath(@__DIR__, "src", "L0PartialCanonicalPruningQualification.jl"))
include(joinpath(
    @__DIR__, "src", "L0PartialCanonicalPruningActivationReview.jl"))

using .CanonicalIdentity: canonical_json
using .L0PartialCanonicalPruningActivationReview

length(ARGS) == 2 || error("usage: activation-review <code-snapshot> <lean>")
review = build_review(ARGS[1], ARGS[2])
validate_review(review)
print(canonical_json(review))
