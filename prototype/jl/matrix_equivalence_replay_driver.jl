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
    length(ARGS) in (5, 6) || error(
        "usage: matrix_equivalence_replay_driver.jl " *
        "CANDIDATE REFERENCE PROFILE SERIALIZED_RESULT OUTPUT_RECEIPT; or " *
        "CANDIDATE REFERENCE PROFILE SERIALIZED_RESULT PROVED_PARENT_PAIR " *
        "OUTPUT_RECEIPT")
    candidate_path, reference_path, profile, result_path = ARGS[1:4]
    proved_parent_pair_path = length(ARGS) == 6 ? ARGS[5] : nothing
    output_path = ARGS[end]
    output_absolute = abspath(output_path)
    exact_inputs = proved_parent_pair_path === nothing ?
        [candidate_path, reference_path, result_path] :
        [candidate_path, reference_path, result_path, proved_parent_pair_path]
    output_absolute in Set(abspath.(exact_inputs)) &&
        error("output receipt must not overwrite an exact replay input")
    progress =
        MatrixEquivalencePersistedReplay.MatrixEquivalence.stderr_progress_callback(
            proved_parent_pair_path === nothing ?
                "PERSISTED_PAIR_REPLAY" :
                "PERSISTED_PROVED_PARENT_PAIR_REPLAY")
    receipt = if proved_parent_pair_path === nothing
        MatrixEquivalencePersistedReplay.replay_persisted_pair_result(
            candidate_path, reference_path, profile, result_path;
            progress = progress)
    else
        MatrixEquivalencePersistedReplay.
            replay_persisted_proved_parent_pair_result(
                candidate_path, reference_path, profile, result_path,
                proved_parent_pair_path; progress = progress)
    end
    open(output_path, "w") do handle
        JSON.print(handle, receipt)
    end
    println(receipt["replay_state"])
end

main()
