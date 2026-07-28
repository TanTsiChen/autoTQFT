#!/usr/bin/env julia

length(ARGS) == 1 ||
    error(
        "usage: matrix_fusion_scheme_artifact_replay.jl ARTIFACT")

include(joinpath(
    @__DIR__, "src",
    "MatrixFusionSchemeArtifacts.jl"))
using .MatrixFusionSchemeArtifacts

artifact =
    MatrixFusionSchemeArtifacts.CanonicalIdentity.loads_exact_json(
        read(ARGS[1], String))
result =
    replay_matrix_fusion_scheme_artifact(
        artifact)
println(
    MatrixFusionSchemeArtifacts.CanonicalIdentity.canonical_json(
        result))
get(result, "replayed", false) ||
    exit(1)
