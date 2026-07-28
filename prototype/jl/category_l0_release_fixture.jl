#!/usr/bin/env julia

"""Test-only fixture builder/replayer for category L0 release controls.

The production release path is `l0_exhaustion_campaign.jl`, whose clean Git
snapshot gate is deliberately not bypassable.  This helper supplies small
temporary evidence to the test suite; its all-zero snapshot cannot be mistaken
for governed release evidence.
"""

include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "Enumerate.jl"))
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "L0Exhaustion.jl"))

using .L0Exhaustion

const TEST_SNAPSHOT = repeat("0", 40)

function build_fixture(root, largest_rank)
    for rank in 1:largest_rank
        campaign = joinpath(
            root, "ranks", "rank-" * lpad(string(rank), 4, '0'))
        plan = build_plan(rank; code_snapshot = TEST_SNAPSHOT)
        run_campaign(plan, campaign)
        replay = replay_exhaustion(plan, campaign)
        write_replay(joinpath(campaign, "replay.json"), replay)
    end
end

function replay_fixture(campaign, output)
    plan = load_canonical_document(joinpath(campaign, "plan.json"))
    replay = replay_exhaustion(plan, campaign)
    write_replay(output, replay)
end

function main(arguments)
    !isempty(arguments) || error("missing category L0 fixture action")
    if arguments[1] == "build"
        length(arguments) == 3 ||
            error("build requires artifact root and largest rank")
        largest_rank = tryparse(Int, arguments[3])
        largest_rank !== nothing && largest_rank >= 1 ||
            error("largest rank must be positive")
        build_fixture(abspath(arguments[2]), largest_rank)
    elseif arguments[1] == "replay"
        length(arguments) == 3 ||
            error("replay requires campaign root and output")
        replay_fixture(abspath(arguments[2]), abspath(arguments[3]))
    else
        error("unknown category L0 fixture action")
    end
end

main(ARGS)
