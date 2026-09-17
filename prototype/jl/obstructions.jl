#!/usr/bin/env julia
# Selected independent obstruction replay of every supplied N input.
# Input is an array of {labels, unit, N} objects; each N is a complete sparse
# array of [a,b,c,multiplicity]. No source snapshot, Python answer or previous
# assurance is accepted. Output is diagnostic mathematics, not a category DB.
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "Obstructions.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))
using .ScientificExactVerifierProgress

function main(arguments)
    length(arguments) == 2 || error("usage: obstructions.jl INPUT TARGET")
    path, target = arguments
    target in ("fusion", "braided", "modular") ||
        throw(ArgumentError("unsupported categorification target"))
    inputs = Verify.load_spec_document(path)
    inputs isa AbstractVector || throw(ArgumentError("obstruction inputs must be an array"))
    results = Any[]
    for (ordinal, input) in enumerate(inputs)
        input isa AbstractDict && Set(keys(input)) == Set(["labels", "unit", "N"]) ||
            throw(ArgumentError("obstruction input must contain exactly labels, unit and N"))
        input["N"] isa AbstractVector || throw(ArgumentError("N must be an array"))
        tensor = Dict{NTuple{3,String},BigInt}()
        for row in input["N"]
            row isa AbstractVector && length(row) == 4 &&
                all(value -> value isa String, row[1:3]) &&
                Verify.is_json_integer(row[4]) && row[4] > 0 ||
                throw(ArgumentError("N row must have three labels and a positive integer"))
            key = (row[1], row[2], row[3])
            haskey(tensor, key) && throw(ArgumentError("N repeats a coordinate"))
            tensor[key] = BigInt(row[4])
        end
        progress = verifier_progress_callback(
            "bounded_enumeration", "INDEPENDENT_OBSTRUCTIONS", string(ordinal))
        push!(results, Obstructions.check(input["labels"], input["unit"], tensor;
            target=target, progress=progress))
    end
    print(Verify.SpecIO.canonical_json(results))
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main(ARGS)
