#!/usr/bin/env julia
"""Standalone, default-unrun dense-vs-path differential driver.

The caller supplies one already materialized exact scalar A1 specification.
This program performs no construction, sampling, capping, timeout, database
lookup, release lookup, or capability minting.  It invokes the frozen dense
closed-object verifier once and the unactivated path candidate once.
"""

using JSON

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(
    @__DIR__, "src", "SymmetryA1FusionPathVerifierCandidate.jl"))

using .SymmetryA1FusionPathVerifierCandidate

function _usage_error()
    error(
        "usage: julia symmetry_a1_fusion_path_verifier_candidate_differential.jl " *
        "LEVEL EXACT_SCALAR_SPEC.json")
end

length(ARGS) == 2 || _usage_error()
level = tryparse(Int, ARGS[1])
level === nothing && _usage_error()
level in candidate_contract().exact_a1_levels || _usage_error()

result = differential_closed_a1_path_candidate(ARGS[2], level)
JSON.print(stdout, result, 2)
println()

# A mismatch remains a durable, schema-valid non-authoritative observation,
# while the nonzero process status prevents a supervisor from treating it as
# a successful qualification gate.
(
    result["dense_and_path_verdicts_exactly_equal"] &&
    result["first_failure_coordinate_and_message_equal"]
) || exit(2)
