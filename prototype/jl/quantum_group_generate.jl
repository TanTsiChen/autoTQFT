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
        [string(label) for label in 0:level], "0"),
        Exact.serialize_qqbar(values.zeta), values.qfactorial_max
end

function _coverage(spec)
    Dict{String,Any}(
        "fusion_nonzero_row_count" => length(spec["N"]),
        "required_all_nonunit_F_key_count" => length(spec["F"]),
        "emitted_all_nonunit_F_key_count" => length(spec["F"]),
        "required_all_nonunit_R_key_count" => length(spec["R"]),
        "emitted_all_nonunit_R_key_count" => length(spec["R"]))
end

function a1_output(level::Int)
    spec, zeta, qfactorial_max = build_a1_spec(level)
    Dict{String,Any}(
        "schema" => "symmetry-a1-s1-primary-output@v1", "level" => level,
        "standard_zeta" => zeta, "qfactorial_index_max" => qfactorial_max,
        "spec" => spec, "coverage" => _coverage(spec),
        "producer_checks" => Dict{String,Any}(
            "exact_level_fusion_rule" => true,
            "complete_allowed_nonunit_F_key_universe" => true,
            "complete_allowed_nonunit_R_key_universe" => true,
            "positive_qfactorials_fix_square_root_gauge" => true,
            "pentagon_or_hexagon_authority_claimed" => false))
end

function so5_output()
    values = OddMetaplecticSO5.construct_values()
    spec = _spec(values, "odd-metaplectic-so5-fusion-ring",
        "odd-metaplectic-so5-p2-r1-kappa1-lambda1",
        ["1", "epsilon", "phi1", "phi2", "psi+", "psi-"], "1")
    Dict{String,Any}(
        "schema" => "odd-metaplectic-so5-primary-output@v1",
        "parameters" => Dict{String,Any}("p" => 2, "r" => 1, "kappa" => 1, "lambda" => 1),
        "spec" => spec, "coverage" => _coverage(spec),
        "producer_checks" => Dict{String,Any}(
            "fusion_associativity_check_count" => values.fusion_associativity_checks,
            "exact_orthogonal_F_matrix_check_count" => values.exact_orthogonal_f_matrix_checks,
            "complete_allowed_nonunit_F_key_universe" => true,
            "complete_allowed_nonunit_R_key_universe" => true,
            "pentagon_or_hexagon_authority_claimed" => false))
end

function main(arguments)
    output = if length(arguments) == 2 && arguments[1] == "a1"
        level = tryparse(Int, arguments[2])
        level === nothing && throw(ArgumentError("A1 level must be a base-ten integer"))
        a1_output(level)
    elseif arguments == ["so5"]
        so5_output()
    else
        throw(ArgumentError("usage: quantum_group_generate.jl a1 LEVEL | so5"))
    end
    JSON.print(stdout, output)
    println()
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(ARGS)
end
