#!/usr/bin/env julia

using JSON
using SHA
using Test

@testset "cyclic near-group seed calibration CLI" begin
    mktempdir() do directory
        target = joinpath(
            @__DIR__, "..", "campaigns",
            "cyclic_near_group_z5_calibration_target_v1.json")
        plan = joinpath(directory, "plan.json")
        mechanical = joinpath(directory, "mechanical.json")
        stdout_path = joinpath(directory, "generate-stdout.json")
        stderr_path = joinpath(directory, "generate-stderr.jsonl")
        generator = joinpath(
            @__DIR__, "cyclic_near_group_seed_calibration_generate.jl")
        command = `$(Base.julia_cmd()) --project=$(@__DIR__) $generator $target $plan $mechanical`
        open(stdout_path, "w") do stdout_io
            open(stderr_path, "w") do stderr_io
                run(pipeline(command; stdout=stdout_io, stderr=stderr_io))
            end
        end
        summary = JSON.parsefile(stdout_path)
        plan_document = JSON.parsefile(plan)
        mechanical_document = JSON.parsefile(mechanical)
        plan_raw = read(plan)
        mechanical_raw = read(mechanical)
        @test plan_raw == read(joinpath(
            @__DIR__, "..", "campaigns",
            "cyclic_near_group_z5_seed_calibration_plan_v1.json"))
        @test mechanical_raw == read(joinpath(
            @__DIR__, "..", "campaigns",
            "cyclic_near_group_z5_mechanical_seed_proposals_v1.json"))
        @test summary["plan_id"] == plan_document["plan_id"]
        @test summary["mechanical_proposal_id"] ==
              mechanical_document["proposal_id"]
        @test summary["branch_count"] == 12
        @test summary["seed_slots_per_branch_per_arm"] == 4
        @test summary["seed_slots_per_arm"] == 48
        @test summary["feedback_round_count"] == 0
        @test summary["plan_byte_count"] == length(plan_raw)
        @test summary["plan_sha256"] == bytes2hex(SHA.sha256(plan_raw))
        @test summary["mechanical_byte_count"] == length(mechanical_raw)
        @test summary["mechanical_sha256"] ==
              bytes2hex(SHA.sha256(mechanical_raw))
        @test all(summary[field] === false for field in (
            "llm_response_present",
            "complete_category_outcomes_executed",
            "equivalence_executed",
            "external_comparison_executed",
            "scientific_authority",
            "negative_authority",
            "proposal_method_advantage_authority",
            "permanent_proposer_share_authority",
            "novelty_authority",
            "release_authority",
            "writer_authority",
            "product_authority",
        ))

        replay_stdout = joinpath(directory, "replay-stdout.json")
        replay_stderr = joinpath(directory, "replay-stderr.jsonl")
        replay = joinpath(
            @__DIR__, "cyclic_near_group_seed_calibration_replay.jl")
        replay_command =
            `$(Base.julia_cmd()) --project=$(@__DIR__) $replay $target $plan $mechanical`
        open(replay_stdout, "w") do stdout_io
            open(replay_stderr, "w") do stderr_io
                run(pipeline(
                    replay_command; stdout=stdout_io, stderr=stderr_io))
            end
        end
        replay_summary = JSON.parsefile(replay_stdout)
        @test replay_summary["plan_id"] == summary["plan_id"]
        @test replay_summary["mechanical_proposal_id"] ==
              summary["mechanical_proposal_id"]
        @test replay_summary["plan_sha256"] == summary["plan_sha256"]
        @test replay_summary["mechanical_sha256"] ==
              summary["mechanical_sha256"]
        @test replay_summary[
            "fresh_process_same_implementation_rederivation_passed"] === true
        @test replay_summary[
            "independent_implementation_replay_executed"] === false
        @test_throws ProcessFailedException run(pipeline(
            command; stdout=devnull, stderr=devnull))
    end
end

println("cyclic_near_group_seed_calibration_generate_test: PASS")
