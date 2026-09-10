#!/usr/bin/env julia

using Test

include(joinpath(
    @__DIR__, "matrix_relative_coefficient_home_experiment.jl"))

const FIXTURE = joinpath(
    @__DIR__, "..", "fixtures", "mult_control_a4.spec.json")

@testset "ordinary factor boundary exposes native phases without changing factors" begin
    CF = MatrixEquivalence.CoefficientFields
    K,_ = Nemo.cyclotomic_field(5)
    P,t = Nemo.polynomial_ring(Nemo.QQ, "t")
    expected = CF.observed_field_factorization(K, t^2-2)
    prior = CF.Hecke.get_verbosity_level(:PolyFactor)
    mktempdir() do directory
        open(joinpath(directory, "stdout"), "w+") do output
            open(joinpath(directory, "stderr"), "w+") do diagnostics
                events = String[]
                observer = (phase,kind,id,ordinal,count,state;message=nothing) ->
                    push!(events, state)
                actual = redirect_stdout(output) do
                    redirect_stderr(diagnostics) do
                        CF.observed_field_factorization(K, t^2-2; progress=observer)
                    end
                end
                @test Dict(actual) == Dict(expected)
                @test events == ["STARTED", "RETURNED"]
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
                seekstart(output)
                @test isempty(read(output, String))
                seekstart(diagnostics)
                @test occursin("Trager", read(diagnostics, String))
                broken = CF.observed_field_factorization(K, t^2-2;
                    progress=(args...;kwargs...) -> error("observer unavailable"))
                @test Dict(broken) == Dict(expected)
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
                empty!(events)
                @test_throws Exception CF.observed_field_factorization(
                    K, zero(P); progress=observer)
                @test events == ["STARTED", "FAILED"]
                @test CF.Hecke.get_verbosity_level(:PolyFactor) == prior
            end
        end
    end
end

@testset "read-only relative coefficient-home experiment" begin
    events = NamedTuple[]
    progress = (
            phase, unit_kind, unit_id, ordinal, count, state;
            message = nothing) -> push!(events, (
                phase = String(phase),
                unit_kind = String(unit_kind),
                unit_id = String(unit_id),
                ordinal = Int(ordinal),
                count = Int(count),
                state = String(state),
                message = message))
    result = relative_coefficient_home_experiment(
        FIXTURE, FIXTURE, "fusion_category"; progress = progress)

    @test result["schema"] == EXPERIMENT_SCHEMA
    @test result["operational_outcome"] == "COMPLETED"
    @test result["construction_route"] ==
        MatrixEquivalence.CoefficientFields.COEFFICIENT_HOME_RELATIVE_CANDIDATE_ROUTE
    @test result["descriptor_reconstruction_route"] ==
        "embedded_primitive@v1"
    @test result["field_degree"] > 1
    @test result["input_value_count"] >=
        result["distinct_input_value_count"] >
        result["nonrational_distinct_value_count"] > 0
    @test result["constructed_coordinates_exact"] === true
    @test result["descriptor_reconstructed_coordinates_exact"] === true
    @test result["canonical_descriptor_reconstructed"] === true
    @test result["descriptor_replay_implementation_independent"] === false
    @test result["endpoint_profile_reverified"] === false
    @test result["profile_role"] ==
        "select_F_only_or_F_plus_R_values_without_endpoint_verdict"
    @test result["scientific_authority"] === false
    @test result["execution_authority"] === false
    @test result["resume_authority"] === false
    @test result["pair_verdict_authority"] === false
    @test result["category_verdict_authority"] === false
    @test result["database_write_authority"] === false
    @test !haskey(result, "descriptor")
    @test result["subjects"]["candidate"]["sha256"] ==
        result["subjects"]["reference"]["sha256"]
    @test all(value -> value >= 0, values(result["timing_nanoseconds"]))

    returned_phases = Set(
        event.phase for event in events if event.state == "RETURNED")
    @test "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_INPUT_LOAD" in
        returned_phases
    @test "COEFFICIENT_HOME_RELATIVE_MERGE" in returned_phases
    @test "COEFFICIENT_HOME_EXACT_ROOT_ENUMERATION" in returned_phases
    @test "COEFFICIENT_HOME_DESCRIPTOR_IRREDUCIBILITY" in returned_phases
    @test "COEFFICIENT_HOME_DESCRIPTOR_FIELD_CONSTRUCTION" in returned_phases
    @test "COEFFICIENT_HOME_DESCRIPTOR_ROOT_ENUMERATION" in returned_phases
    @test "COEFFICIENT_HOME_EMBEDDED_VALUE_EVALUATION" in returned_phases
    @test "COEFFICIENT_HOME_EXACT_VALUE_COMPARISON" in returned_phases
    @test "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_DESCRIPTOR_REPLAY" in
        returned_phases
    @test "RELATIVE_COEFFICIENT_HOME_EXPERIMENT_EXACT_REPLAY" in
        returned_phases

    @test_throws ErrorException relative_coefficient_home_experiment(
        FIXTURE, FIXTURE, "unsupported_profile")
end

println("matrix_relative_coefficient_home_experiment_test: PASS")
