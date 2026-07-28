#!/usr/bin/env julia

# Fresh exact mathematical replay for one persisted proposal-only scalar
# refinement bundle.
include(joinpath(@__DIR__, "src", "RefinementArtifacts.jl"))
using .RefinementArtifacts

length(ARGS) == 1 ||
    error(
        "usage: refinement_artifact_replay.jl REFINEMENT_ARTIFACT")

artifact =
    RefinementArtifacts.CanonicalIdentity.loads_exact_json(
        read(ARGS[1], String))
result = replay_scalar_refinement_artifact(artifact)
println(
    RefinementArtifacts.CanonicalIdentity.canonical_json(
        result))
get(result, "replayed", false) || exit(1)
