#!/usr/bin/env julia

"""Propose an exact per-F hexagon count witness without solving for R.

The supplied integer is the cardinality of an already materialized and
archived normal-return R batch.  This process rebuilds the complete hexagon
system for the exact F parent and calls only ``hexagon_completeness``.  It
never invokes ``solve_hexagon``, never selects an R coordinate, and carries no
C8 verdict: the independent coverage executor must replay the emitted witness
against the archived R presentations and their positive child receipts.
"""

include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve

length(ARGS) == 3 || error(
    "usage: scientific_scalar_braiding_count_candidate_driver.jl " *
    "F_PARENT EXACT_ARCHIVED_R_COUNT OUTPUT_DIRECTORY")

parent_path, count_text, output_directory = ARGS
extracted = try
    parse(Int, count_text)
catch
    error("archived R count is not an integer")
end
extracted >= 0 || error("archived R count must be nonnegative")
mkpath(output_directory)

labels, unit, Nd, Ftab, Rtab = Solve.Verify.load_spec(parent_path)
isempty(Rtab) || error("hexagon-count parent already contains R coordinates")
witness_path = joinpath(output_directory, "hexagon-count-witness.json")
coverage = Solve.hexagon_completeness(
    labels, unit, Nd, Ftab, extracted; witness = witness_path,
    progress = Solve._c4_exact_gb_progress_sink("hexagon_count"))

# A trivial one-point family needs no witness file.  Every other positive
# candidate must retain one exact witness or remain structurally unusable to
# the Python candidate builder; no producer-side failure becomes a verdict.
open(joinpath(output_directory, "hexagon-count-candidate.json"), "w") do io
    write(io, Solve.canonical_json(coverage))
end
