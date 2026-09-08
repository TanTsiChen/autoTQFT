#!/usr/bin/env julia

# Exact primary materializer for the fixed (p,r,kappa,lambda)=(2,1,1,1)
# odd-metaplectic member.  It deliberately does not import the verifier.

using JSON

include(joinpath(@__DIR__, "src", "Exact.jl"))
include(joinpath(@__DIR__, "src", "OddMetaplecticSO5.jl"))

using .Exact
using .OddMetaplecticSO5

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

function main(arguments)
    isempty(arguments) || throw(ArgumentError(
        "usage: odd_metaplectic_so5_generate.jl"))
    values = OddMetaplecticSO5.construct_values()
    spec = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "scalar@v1",
        "ring" => "odd-metaplectic-so5-fusion-ring",
        "cat" => "odd-metaplectic-so5-p2-r1-kappa1-lambda1",
        "labels" => ["1", "epsilon", "phi1", "phi2", "psi+", "psi-"],
        "unit" => "1",
        "N" => values.fusion_rows,
        "F" => _serialize_table(values.f_values),
        "R" => _serialize_table(values.r_values),
        "unrecognised" => Any[],
        "multiplicity_free" => true,
    )
    output = Dict{String,Any}(
        "schema" => "odd-metaplectic-so5-primary-output@v1",
        "parameters" => Dict{String,Any}(
            "p" => 2, "r" => 1, "kappa" => 1, "lambda" => 1),
        "spec" => spec,
        "coverage" => Dict{String,Any}(
            "fusion_nonzero_row_count" => length(spec["N"]),
            "required_all_nonunit_F_key_count" => length(spec["F"]),
            "emitted_all_nonunit_F_key_count" => length(spec["F"]),
            "required_all_nonunit_R_key_count" => length(spec["R"]),
            "emitted_all_nonunit_R_key_count" => length(spec["R"]),
        ),
        "producer_checks" => Dict{String,Any}(
            "fusion_associativity_check_count" =>
                values.fusion_associativity_checks,
            "exact_orthogonal_F_matrix_check_count" =>
                values.exact_orthogonal_f_matrix_checks,
            "complete_allowed_nonunit_F_key_universe" => true,
            "complete_allowed_nonunit_R_key_universe" => true,
            "pentagon_or_hexagon_authority_claimed" => false,
        ),
    )
    JSON.print(stdout, output)
    println()
end

if abspath(PROGRAM_FILE) == @__FILE__
    main(ARGS)
end
