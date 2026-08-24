#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0ObstructionIndependentAssurance.jl"))

using .CanonicalIdentity
using .L0ObstructionIndependentAssurance

function main(arguments)
    length(arguments) == 3 || error(
        "usage: l0_obstruction_independent_assurance.jl " *
        "<replay.json> <partition.json> <full-code-snapshot>")
    replay, replay_raw = load_canonical_document(arguments[1])
    partition, partition_raw = load_canonical_document(arguments[2])
    result = build_assurance(
        replay, replay_raw, partition, partition_raw;
        code_snapshot=arguments[3])
    validate_assurance(
        result, replay, replay_raw, partition, partition_raw)
    print(canonical_json(result))
end

main(ARGS)
