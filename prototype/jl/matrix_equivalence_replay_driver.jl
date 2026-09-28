#!/usr/bin/env julia

"""Exact certificate kernel for the checked Python presentation-pair boundary.

This driver does not prove either parent or mint a retained replay receipt.
The caller supplies proved parents and owns exact input bindings. Native code
reconstructs all coordinates and checks the complete requested C7 proof.
"""

include(joinpath(@__DIR__, "src", "MatrixEquivalencePersistedReplay.jl"))
using .MatrixEquivalencePersistedReplay
import JSON

function main()
    length(ARGS) == 5 || error(
        "usage: matrix_equivalence_replay_driver.jl " *
        "CANDIDATE REFERENCE PROFILE CHECKED_RESULT OUTPUT")
    candidate_path, reference_path, profile, result_path, output_path = ARGS
    abspath(output_path) in Set(abspath.([candidate_path, reference_path, result_path])) &&
        error("kernel output must not overwrite an exact input")
    ME = MatrixEquivalencePersistedReplay.MatrixEquivalence
    progress = ME.stderr_progress_callback("PERSISTED_PROVED_PARENT_PAIR_REPLAY")
    kernel = try
        result = ME.Verify.SpecIO.parse_exact_json(read(result_path, String);
            description = "matrix certificate JSON")
        replay_pair_result(candidate_path, reference_path, profile, result;
                           progress = progress)
    catch error
        (error isa InterruptException || error isa OutOfMemoryError) && rethrow()
        Dict("replay_state" => "REPLAY_REJECTED",
             "detail" => "matrix certificate input could not be reconstructed; " *
                         ME.Verify.failure_detail(error),
             "proof_replay" => Dict{String,Any}())
    end
    open(output_path, "w") do handle
        JSON.print(handle, kernel)
    end
    println(kernel["replay_state"])
end

main()
