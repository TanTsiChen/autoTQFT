module RingRunnerV2Contract

export BRAIDED_TERMINAL_ROUTING_CONTRACT_ID,
       CURRENT_BRAIDED_TERMINAL_VERDICTS,
       braided_terminal_routing_contract,
       full_data_pipeline_status

# This allowlist is the current ring_result@v2 scientific contract.  Unknown
# strings are nonterminal until a versioned rule change explicitly admits them.
# The ID/set pair is immutable: a changed set requires a successor ID and may
# never be constructed by unioning observed tags.
const BRAIDED_TERMINAL_ROUTING_CONTRACT_ID =
    "ring-result-v2-braided-terminal-routing@v1"
const CURRENT_BRAIDED_TERMINAL_VERDICTS = Set([
    "MTC_pseudounitary",
    "premodular",
    "symmetric",
    "nondegenerate_braided_nonunitary",
    "degenerate_braided_nonunitary",
    "symmetric_nonunitary",
])

"""Return a machine-readable export of this exact routing contract."""
function braided_terminal_routing_contract()
    Dict{String,Any}(
        "schema" => "braided-terminal-routing-contract-export@v1",
        "contract_id" => BRAIDED_TERMINAL_ROUTING_CONTRACT_ID,
        "current_braided_terminal_verdicts" =>
            sort!(collect(CURRENT_BRAIDED_TERMINAL_VERDICTS)))
end

"""Map one full-data classifier tag to its fail-closed pipeline status."""
function full_data_pipeline_status(verdict)
    tag = String(verdict)
    tag == "DISPROVED" && return "GATE_FAILED"
    tag in CURRENT_BRAIDED_TERMINAL_VERDICTS && return "OK"
    "UNRESOLVED"
end

end

if abspath(PROGRAM_FILE) == abspath(@__FILE__)
    ARGS == ["--export-routing-contract-json"] ||
        error("usage: RingRunnerV2Contract.jl --export-routing-contract-json")
    import JSON
    JSON.print(
        stdout,
        RingRunnerV2Contract.braided_terminal_routing_contract())
    println()
end
