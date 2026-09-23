#!/usr/bin/env julia

"""Proposal-only candidate-pair driver for the equivalence@v2 orbit decision.

One frozen candidate against one frozen reference at one profile; the result
is the `matrix-equivalence-pair@proposal-v3` envelope of
`src/MatrixEquivalence.jl`.  This driver releases no rule: the released
candidate-equivalence adapter keeps failing closed on matrix pairs
(`MATRIX_EQUIVALENCE_UNRELEASED`) until the rule-evolution human gate, and
this separate surface exists so the decision procedure, its witnesses, and
its engine-free unit-ideal replays can be exercised and reviewed before any
release.
"""

include(joinpath(@__DIR__, "src", "MatrixEquivalence.jl"))
using .MatrixEquivalence
import JSON

function main()
    length(ARGS) == 4 || error(
        "usage: matrix_equivalence_driver.jl " *
        "CANDIDATE REFERENCE PROFILE OUTPUT")
    candidate_path, reference_path, profile, output_path = ARGS
    MatrixEquivalence.ExactIdeals.NATIVE_PROTOCOL_ENABLED[] = true
    progress = MatrixEquivalence.stderr_progress_callback(
        "STANDALONE_PAIR")
    result = MatrixEquivalence.decide_pair(
        candidate_path, reference_path, profile; progress = progress)
    open(output_path, "w") do handle
        JSON.print(handle, result)
    end
    println(
        result["outcome"], " (", result["proof_kind"], ")")
end

main()
