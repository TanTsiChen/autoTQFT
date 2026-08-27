#!/usr/bin/env julia

using JSON
using SHA
using Test

@testset "cyclic near-group equation-target CLI" begin
    mktempdir() do directory
        output = joinpath(directory, "target.json")
        stdout_path = joinpath(directory, "stdout.json")
        stderr_path = joinpath(directory, "progress.jsonl")
        generator = joinpath(
            @__DIR__, "cyclic_near_group_equation_target_generate.jl")
        command = `$(Base.julia_cmd()) --project=$(@__DIR__) $generator calibration 1 z1-cli-control $output`
        open(stdout_path, "w") do stdout_io
            open(stderr_path, "w") do stderr_io
                run(pipeline(command; stdout=stdout_io, stderr=stderr_io))
            end
        end

        summary = JSON.parsefile(stdout_path)
        target_raw = read(output)
        target = JSON.parse(String(copy(target_raw)))
        @test summary["artifact_id"] == target["artifact_id"]
        @test summary["order"] == 1
        @test summary["pairing_parameter_count"] == 1
        @test summary["base_branch_count"] == 3
        @test summary["b_coordinate_count_per_branch"] == 1
        @test summary["per_branch_residual_count"] == 5
        @test summary["all_branch_residual_slot_count"] == 15
        @test summary["target_byte_count"] == length(target_raw)
        @test summary["target_sha256"] == bytes2hex(SHA.sha256(target_raw))
        @test summary["same_implementation_exact_rederivation_passed"] === true
        @test summary["independent_implementation_replay_executed"] === false
        @test all(
            summary[field] === false
            for field in (
                "b_values_present",
                "category_coordinates_present",
                "category_verdict_present",
                "proposal_method_selected",
                "scientific_authority",
                "category_existence_authority",
                "candidate_search_completeness_authority",
                "equivalence_authority",
                "external_comparison_authority",
                "novelty_authority",
                "writer_authority",
                "product_authority",
            ))

        prefix = "AUTOTQFT_PROGRESS "
        progress = [
            JSON.parse(line[(length(prefix) + 1):end])
            for line in readlines(stderr_path)
            if startswith(line, prefix)
        ]
        @test length(progress) == 6
        @test Set(row["context"] for row in progress) == Set([
            "EXACT_TARGET_DERIVATION",
            "SAME_IMPLEMENTATION_TARGET_REDERIVATION",
        ])
        @test all(row["unit_count"] == 1 for row in progress)
        @test all(
            row["scientific_authority"] === false &&
            row["execution_authority"] === false &&
            row["resume_authority"] === false &&
            row["standalone_authority"] === false
            for row in progress)

        replay_stdout = joinpath(directory, "replay-stdout.json")
        replay_stderr = joinpath(directory, "replay-progress.jsonl")
        replay_driver = joinpath(
            @__DIR__, "cyclic_near_group_equation_target_replay.jl")
        replay_command =
            `$(Base.julia_cmd()) --project=$(@__DIR__) $replay_driver $output`
        open(replay_stdout, "w") do stdout_io
            open(replay_stderr, "w") do stderr_io
                run(pipeline(
                    replay_command; stdout=stdout_io, stderr=stderr_io))
            end
        end
        replay = JSON.parsefile(replay_stdout)
        @test replay["artifact_id"] == target["artifact_id"]
        @test replay["target_sha256"] == summary["target_sha256"]
        @test replay[
            "fresh_process_same_implementation_rederivation_passed"] === true
        @test replay["independent_implementation_replay_executed"] === false
        replay_progress = [
            JSON.parse(line[(length(prefix) + 1):end])
            for line in readlines(replay_stderr)
            if startswith(line, prefix)
        ]
        @test length(replay_progress) == 3
        @test all(
            row["context"] == "FRESH_PROCESS_TARGET_REDERIVATION"
            for row in replay_progress)
    end
end

println("cyclic_near_group_equation_target_generate_test: PASS")
