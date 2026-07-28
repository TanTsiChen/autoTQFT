#!/usr/bin/env julia

length(ARGS) == 2 ||
    error(
        "usage: matrix_fusion_scheme_artifact_writer.jl " *
        "PARENT_SPEC OUTPUT")

include(joinpath(
    @__DIR__, "src",
    "MatrixFusionSchemeArtifacts.jl"))
using .MatrixFusionSchemeArtifacts

write_matrix_fusion_scheme_artifact(
    ARGS[1], ARGS[2])
println(ARGS[2])
