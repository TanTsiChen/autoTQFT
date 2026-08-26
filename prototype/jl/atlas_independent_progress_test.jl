#!/usr/bin/env julia

using Test
import JSON

include(joinpath(@__DIR__, "src", "AtlasRIndependent.jl"))
using .AtlasRIndependent

function _unit_transport(path)
    document = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "labels" => ["0"],
        "unit" => "0",
        "N" => Any[Any["0", "0", "0", 1]],
        "F" => Dict{String,Any}(),
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => true,
    )
    open(path, "w") do handle
        JSON.print(handle, document)
    end
end

function _z2_transport(path)
    document = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "labels" => ["0", "1"],
        "unit" => "0",
        "N" => Any[
            Any[string(a), string(b), string((a + b) % 2), 1]
            for a in 0:1 for b in 0:1],
        "F" => Dict{String,Any}(
            "1|1|1|1|0|0|1|1|1|1" => Dict("rat" => [1, 1])),
        "R" => Dict{String,Any}(
            "1|1|0|1|1" => Dict("rat" => [1, 1])),
        "unrecognised" => Any[],
        "multiplicity_free" => true,
    )
    open(path, "w") do handle
        JSON.print(handle, document)
    end
end

@testset "independent C6 progress is verdict-inert" begin
    mktempdir() do temporary
        transport = joinpath(temporary, "unit.spec.json")
        _unit_transport(transport)

        expected = (
            :PROVED,
            "every R block is invertible and both exact matrix hexagons hold " *
            "on 1 path-space blocks")
        baseline = AtlasRIndependent.verify(transport)

        events = Any[]
        observed = AtlasRIndependent.verify(
            transport; progress=event -> push!(events, event))
        broken = AtlasRIndependent.verify(
            transport; progress=_event -> error("observer failure"))

        @test baseline == expected
        @test observed == baseline
        @test broken == baseline
        @test [(event.phase, event.state, event.completed, event.total)
               for event in events] == [
            ("FUSION_MATRIX_INVERTIBILITY", "STARTED", 0, 1),
            ("FUSION_MATRIX_INVERTIBILITY", "RETURNED", 1, 1),
            ("FUSION_PENTAGON", "STARTED", 0, 1),
            ("FUSION_PENTAGON", "RETURNED", 1, 1),
            ("BRAIDED_MATRIX_INVERTIBILITY", "STARTED", 0, 1),
            ("BRAIDED_MATRIX_INVERTIBILITY", "RETURNED", 1, 1),
            ("BRAIDED_HEXAGON", "STARTED", 0, 2),
            ("BRAIDED_HEXAGON", "OBSERVED", 1, 2),
            ("BRAIDED_HEXAGON", "RETURNED", 2, 2),
        ]
    end
end


@testset "nontrivial independent C6 denominators" begin
    mktempdir() do temporary
        transport = joinpath(temporary, "z2.spec.json")
        _z2_transport(transport)
        events = Any[]
        baseline = AtlasRIndependent.verify(transport)
        observed = AtlasRIndependent.verify(
            transport; progress=event -> push!(events, event))
        broken = AtlasRIndependent.verify(
            transport; progress=_event -> error("observer failure"))

        @test baseline == (
            :PROVED,
            "every R block is invertible and both exact matrix hexagons hold " *
            "on 8 path-space blocks")
        @test observed == baseline
        @test broken == baseline
        expected_totals = Dict(
            "FUSION_MATRIX_INVERTIBILITY" => 16,
            "FUSION_PENTAGON" => 32,
            "BRAIDED_MATRIX_INVERTIBILITY" => 4,
            "BRAIDED_HEXAGON" => 16,
        )
        for (phase, total) in expected_totals
            phase_events = [event for event in events if event.phase == phase]
            @test first(phase_events).state == "STARTED"
            @test first(phase_events).total == total
            @test last(phase_events).state == "RETURNED"
            @test last(phase_events).completed == total
            @test last(phase_events).total == total
        end
    end
end

println("atlas_independent_progress_test: PASS")
