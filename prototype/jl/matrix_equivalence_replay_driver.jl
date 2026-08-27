#!/usr/bin/env julia

"""Proposal-only CLI for replaying a serialized matrix pair result.

The driver writes a replay receipt for every well-formed invocation, including
fail-closed rejections.  The receipt carries no released scientific, admission,
identity, quotient, census, writer, or product authority.  Starting this CLI as
a new process supplies process separation; the receipt itself does not attest
that launch history or producer independence.
"""

include(joinpath(
    @__DIR__, "src", "MatrixEquivalencePersistedReplay.jl"))
using .MatrixEquivalencePersistedReplay
import JSON

function main()
    length(ARGS) == 5 || error(
        "usage: matrix_equivalence_replay_driver.jl " *
        "CANDIDATE REFERENCE PROFILE SERIALIZED_RESULT OUTPUT_RECEIPT")
    candidate_path, reference_path, profile, result_path, output_path = ARGS
    output_absolute = abspath(output_path)
    output_absolute in Set(abspath.([
        candidate_path, reference_path, result_path])) &&
        error("output receipt must not overwrite an exact replay input")
    progress =
        MatrixEquivalencePersistedReplay.MatrixEquivalence.stderr_progress_callback(
            "PERSISTED_PAIR_REPLAY")
    receipt =
        MatrixEquivalencePersistedReplay.replay_persisted_pair_result(
            candidate_path, reference_path, profile, result_path;
            progress = progress)
    open(output_path, "w") do handle
        JSON.print(handle, receipt)
    end
    println(receipt["replay_state"])
end

main()
