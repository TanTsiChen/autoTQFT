#!/usr/bin/env julia

using JSON
using SHA
using Test

include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedProposal.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExperimentArtifact.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedExperimentArtifact
using .Verify

@testset "cyclic near-group clean-context response import" begin
    target_path = joinpath(
        @__DIR__, "..", "campaigns",
        "cyclic_near_group_z5_calibration_target_v1.json")
    plan_path = joinpath(
        @__DIR__, "..", "campaigns",
        "cyclic_near_group_z5_seed_calibration_plan_v1.json")
    mechanical_path = joinpath(
        @__DIR__, "..", "campaigns",
        "cyclic_near_group_z5_mechanical_seed_proposals_v1.json")
    target = load_equation_target_artifact(target_path).document
    plan = load_seed_calibration_plan(plan_path, target)
    mechanical = load_seed_proposal_artifact(
        mechanical_path, plan, target).document
    response = Dict{String,Any}(
        "schema" => LLM_RESPONSE_SCHEMA,
        "branch_seed_sets" =>
            deepcopy(mechanical["body"]["branch_seed_sets"]),
    )

    mktempdir() do directory
        response_path = joinpath(directory, "response.json")
        output_path = joinpath(directory, "llm-proposal.json")
        response_raw = CyclicNearGroupInvariantArtifact._write_canonical_document(
            response_path, response)
        importer = joinpath(
            @__DIR__, "cyclic_near_group_seed_llm_proposal_import.jl")
        command = `$(Base.julia_cmd()) --project=$(@__DIR__) $importer $target_path $plan_path $response_path $output_path`
        summary = JSON.parse(read(command, String))
        proposal = load_seed_proposal_artifact(
            output_path, plan, target).document
        @test summary["proposal_id"] == proposal["proposal_id"]
        @test summary["proposal_slot_count"] == 48
        @test summary["response_byte_count"] == length(response_raw)
        @test summary["response_sha256"] ==
              bytes2hex(SHA.sha256(response_raw))
        @test summary["proposal_sha256"] ==
              bytes2hex(SHA.sha256(read(output_path)))
        @test summary["clean_context_requested"] === true
        @test summary["clean_context_mechanically_attested"] === false
        @test summary[
            "solver_or_verifier_feedback_consumed_by_importer"] === false
        @test all(summary[field] === false for field in (
            "complete_category_outcomes_executed",
            "scientific_authority", "negative_authority",
            "equivalence_authority", "proposal_method_advantage_authority",
            "permanent_proposer_share_authority", "novelty_authority",
            "release_authority", "writer_authority", "product_authority"))
        @test proposal["body"]["arm"] == "llm_guided"
        @test proposal["body"]["producer"]["producer_kind"] ==
              "main_agent"
        @test_throws ProcessFailedException read(command, String)

        newline_response = joinpath(directory, "newline-response.json")
        write(newline_response, vcat(response_raw, UInt8('\n')))
        newline_output = joinpath(directory, "newline-output.json")
        newline_command = `$(Base.julia_cmd()) --project=$(@__DIR__) $importer $target_path $plan_path $newline_response $newline_output`
        @test_throws ProcessFailedException read(newline_command, String)
        @test !ispath(newline_output)
    end
end

println("cyclic_near_group_seed_llm_proposal_import_test: PASS")
