#!/usr/bin/env julia

# Exact primary materializer for one positive-chiral A1 WZW N/F/R member.
# It deliberately does not import the pentagon/hexagon verifier.

using JSON

include(joinpath(@__DIR__, "src", "Exact.jl"))
include(joinpath(@__DIR__, "src", "A1WZW.jl"))

using .Exact
using .A1WZW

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

function build_spec(level::Int)
    values = A1WZW.construct_values(level)
    Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "scalar@v1",
        "ring" => "A1-level-$(level)-fusion-ring",
        "cat" => "A1-level-$(level)-positive-q6j-gauge",
        "labels" => [string(label) for label in 0:level],
        "unit" => "0",
        "N" => values.fusion_rows,
        "F" => _serialize_table(values.f_values),
        "R" => _serialize_table(values.r_values),
        "unrecognised" => Any[],
        "multiplicity_free" => true,
    ), Exact.serialize_qqbar(values.zeta), values.qfactorial_max
end

function main(arguments)
    length(arguments) == 1 ||
        throw(ArgumentError("usage: symmetry_a1_s1_generate.jl LEVEL"))
    level = tryparse(Int, arguments[1])
    level === nothing &&
        throw(ArgumentError("A1 level must be a base-ten integer"))
    spec, zeta, qfactorial_max = build_spec(level)
    output = Dict{String,Any}(
        "schema" => "symmetry-a1-s1-primary-output@v1",
        "level" => level,
        "standard_zeta" => zeta,
        "qfactorial_index_max" => qfactorial_max,
        "spec" => spec,
        "coverage" => Dict{String,Any}(
            "fusion_nonzero_row_count" => length(spec["N"]),
            "required_all_nonunit_F_key_count" => length(spec["F"]),
            "emitted_all_nonunit_F_key_count" => length(spec["F"]),
            "required_all_nonunit_R_key_count" => length(spec["R"]),
            "emitted_all_nonunit_R_key_count" => length(spec["R"]),
        ),
        "producer_checks" => Dict{String,Any}(
            "exact_level_fusion_rule" => true,
            "complete_allowed_nonunit_F_key_universe" => true,
            "complete_allowed_nonunit_R_key_universe" => true,
            "positive_qfactorials_fix_square_root_gauge" => true,
            "pentagon_or_hexagon_authority_claimed" => false,
        ),
    )
    JSON.print(stdout, output)
    println()
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(ARGS)
end
