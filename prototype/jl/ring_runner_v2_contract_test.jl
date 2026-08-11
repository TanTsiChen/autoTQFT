include(joinpath(@__DIR__, "src", "RingRunnerV2Contract.jl"))
using .RingRunnerV2Contract
using Test

@testset "ring_runner full-data v2 routing is allowlist-only" begin
    expected_contract_id =
        "ring-result-v2-braided-terminal-routing@v1"
    expected_positive = Set([
        "MTC_pseudounitary",
        "premodular",
        "symmetric",
        "nondegenerate_braided_nonunitary",
        "degenerate_braided_nonunitary",
        "symmetric_nonunitary",
    ])
    @test BRAIDED_TERMINAL_ROUTING_CONTRACT_ID == expected_contract_id
    @test CURRENT_BRAIDED_TERMINAL_VERDICTS == expected_positive
    @test braided_terminal_routing_contract() == Dict{String,Any}(
        "schema" => "braided-terminal-routing-contract-export@v1",
        "contract_id" => expected_contract_id,
        "current_braided_terminal_verdicts" =>
            sort!(collect(expected_positive)))
    for tag in expected_positive
        @test full_data_pipeline_status(tag) == "OK"
        @test full_data_pipeline_status(Symbol(tag)) == "OK"
    end

    @test full_data_pipeline_status(:DISPROVED) == "GATE_FAILED"
    for tag in (
            :INPUT_INCOMPLETE,
            :INPUT_INVALID,
            :GATE_FAILED,
            :UNRESOLVED,
            :UNSUPPORTED,
            :ERROR,
            :future_scientific_tag)
        @test full_data_pipeline_status(tag) == "UNRESOLVED"
    end
end
