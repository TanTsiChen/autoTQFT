#!/usr/bin/env julia

# Caller-selected staging writer for the proposal-only scalar refinement
# bundle.  It never writes to kb/ implicitly and grants no product authority.
include(joinpath(@__DIR__, "src", "RefinementArtifacts.jl"))
using .RefinementArtifacts

length(ARGS) == 2 ||
    error(
        "usage: refinement_artifact_writer.jl PARENT_SPEC OUTPUT_ARTIFACT")

write_scalar_refinement_artifact(ARGS[1], ARGS[2])
println(ARGS[2])
