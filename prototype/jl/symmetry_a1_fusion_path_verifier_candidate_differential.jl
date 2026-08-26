#!/usr/bin/env julia
"""Standalone, default-unrun dense-vs-path differential driver.

The caller supplies one already materialized exact scalar A1 specification.
This program performs no construction, sampling, capping, timeout, database
lookup, release lookup, or capability minting.  It invokes the frozen dense
closed-object verifier once and the unactivated path candidate once.
"""

using JSON

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
include(joinpath(
    @__DIR__, "src", "SymmetryA1FusionPathVerifierCandidate.jl"))

using .SymmetryA1FusionPathVerifierCandidate
using .ScientificExactVerifierProgress

function _usage_error()
    error(
        "usage: julia symmetry_a1_fusion_path_verifier_candidate_differential.jl " *
        "LEVEL EXACT_SCALAR_SPEC.json")
end

length(ARGS) == 2 || _usage_error()
level = tryparse(Int, ARGS[1])
level === nothing && _usage_error()
level in candidate_contract().exact_a1_levels || _usage_error()

result = differential_closed_a1_path_candidate(
    ARGS[2], level;
    dense_progress = verifier_progress_callback(
        "symmetry_a1_exact_verifier", "DENSE_PATH_DIFFERENTIAL",
        "level-$(level)-dense-closed-scalar"),
    path_progress = verifier_progress_callback(
        "symmetry_a1_exact_verifier", "PATH_CANDIDATE_DIFFERENTIAL",
        "level-$(level)-path-closed-scalar";
        unit_kind = "VERIFIER_PREDICATE"))
JSON.print(stdout, result, 2)
println()

# Equality of two early rejections is not success.  Exit zero only for the
# exact full-positive result; the Python harness independently rechecks the
# same gate before it can publish receipt/result/COMPLETE.
dense = result["dense"]
path = result["path_candidate"]
positive = (
    result["dense_and_path_verdicts_exactly_equal"] &&
    result["first_failure_coordinate_and_message_equal"] &&
    result["dense_first_equation_failure"] === nothing &&
    result["path_first_equation_failure"] === nothing &&
    dense == path &&
    dense["fusion"]["status"] == "PROVED" &&
    path["fusion"]["status"] == "PROVED" &&
    dense["braided"] !== nothing &&
    path["braided"] !== nothing &&
    dense["braided"]["status"] == "PROVED" &&
    path["braided"]["status"] == "PROVED" &&
    dense["classification"] !== nothing &&
    path["classification"] !== nothing &&
    dense["classification"]["status"] == "MTC_pseudounitary" &&
    path["classification"]["status"] == "MTC_pseudounitary"
)
positive || exit(2)
