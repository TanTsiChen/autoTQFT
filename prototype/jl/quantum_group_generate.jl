#!/usr/bin/env julia

# Two existing exact formula kernels; shared serialization, no verifier.
using JSON
include(joinpath(@__DIR__, "src", "Exact.jl"))
include(joinpath(@__DIR__, "src", "A1WZW.jl"))
include(joinpath(@__DIR__, "src", "OddMetaplecticSO5.jl"))

function _serialize_table(values)
    cache = Dict{Any,Any}()
    serialized = Dict{String,Any}()
    for key in sort!(collect(keys(values)))
        value = values[key]
        serialized[key] = get!(cache, value) do
            Exact.serialize_qqbar(value)
        end
    end
    serialized
end

function _spec(values, ring, category, labels, unit)
    Dict{String,Any}(
        "schema" => "spec@v3", "indexing" => "scalar@v1",
        "ring" => ring, "cat" => category, "labels" => labels, "unit" => unit,
        "N" => values.fusion_rows,
        "F" => _serialize_table(values.f_values),
        "R" => _serialize_table(values.r_values),
        "unrecognised" => Any[], "multiplicity_free" => true)
end

function build_a1_spec(level::Int)
    values = A1WZW.construct_values(level)
    _spec(values, "A1-level-$(level)-fusion-ring",
        "A1-level-$(level)-positive-q6j-gauge",
        [string(label) for label in 0:level], "0")
end

function build_so5_spec()
    values = OddMetaplecticSO5.construct_values()
    _spec(values, "odd-metaplectic-so5-fusion-ring",
        "odd-metaplectic-so5-p2-r1-kappa1-lambda1",
        ["1", "epsilon", "phi1", "phi2", "psi+", "psi-"], "1")
end

function main(arguments)
    output = if length(arguments) == 2 && arguments[1] == "a1"
        level = tryparse(Int, arguments[2])
        level === nothing && throw(ArgumentError("A1 level must be a base-ten integer"))
        build_a1_spec(level)
    elseif arguments == ["so5"]
        build_so5_spec()
    else
        throw(ArgumentError("usage: quantum_group_generate.jl a1 LEVEL | so5"))
    end
    JSON.print(stdout, output)
    println()
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(ARGS)
end
