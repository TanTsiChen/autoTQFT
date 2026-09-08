#!/usr/bin/env julia

using JSON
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
using .CyclicNearGroupSeedProposal
using .CyclicNearGroupSeedExperimentArtifact

const Experiment = CyclicNearGroupSeedExperimentArtifact

function rebind_plan!(document)
    document["plan_id"] = Experiment._content_id(
        Experiment.PLAN_ID_PREFIX, Experiment._PLAN_DOMAIN,
        document["body"])
    document
end

function rebind_proposal!(document)
    document["proposal_id"] = Experiment._content_id(
        Experiment.PROPOSAL_ID_PREFIX, Experiment._PROPOSAL_DOMAIN,
        document["body"])
    document
end

@testset "cyclic near-group seed experiment artifacts" begin
    target = load_equation_target_artifact(joinpath(
        @__DIR__, "..", "campaigns",
        "cyclic_near_group_z5_calibration_target_v1.json")).document
    first_plan = build_z5_seed_calibration_plan(target)
    second_plan = build_z5_seed_calibration_plan(target)
    @test first_plan == second_plan
    @test validate_z5_seed_calibration_plan(first_plan, target) == first_plan
    @test first_plan["body"]["equal_seed_slots_per_branch"] == 4
    @test first_plan["body"]["total_seed_slots_per_arm"] == 48
    @test first_plan["body"]["feedback_round_count"] == 0
    @test first_plan["body"]["common_route"][
        "coarse_maximum_residual_evaluations"] == 1_500
    @test first_plan["body"]["common_route"][
        "initial_damping_decimal"] == "1e-6"
    @test first_plan["body"]["common_route"][
        "general_matrix_pentagon_verification_required"] === true
    @test first_plan["body"]["measurement_boundary"][
        "equal_slots_set_permanent_llm_share"] === false
    @test first_plan["body"]["interruption_recovery"]["scope"] ==
          "completed_seed_to_exact_slot_only"
    @test first_plan["body"]["interruption_recovery"][
        "partial_numerical_state_reused"] === false
    @test first_plan["body"]["interruption_recovery"][
        "published_or_database_artifact_used_as_resume_input"] === false
    @test all(value === false
        for value in values(first_plan["body"]["authorities"]))
    plan_schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_seed_calibration_plan_v1_candidate.schema.json"))
    proposal_schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_seed_proposals_v1_candidate.schema.json"))
    llm_response_schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_seed_llm_response_v1_candidate.schema.json"))
    @test plan_schema["properties"]["schema"]["const"] == PLAN_SCHEMA
    @test proposal_schema["properties"]["schema"]["const"] ==
          PROPOSAL_SCHEMA
    @test llm_response_schema["properties"]["schema"]["const"] ==
          LLM_RESPONSE_SCHEMA
    @test plan_schema["properties"]["body"]["properties"][
        "equal_seed_slots_per_branch"]["const"] == 4

    mechanical = build_mechanical_seed_proposal_artifact(first_plan, target)
    validated_mechanical = validate_seed_proposal_artifact(
        mechanical, first_plan, target)
    @test mechanical["body"]["proposal_slot_count"] == 48
    @test length(validated_mechanical.directions_by_branch) == 12
    @test all(length(directions) == 4
        for directions in values(
            validated_mechanical.directions_by_branch))
    @test all(value === false
        for value in values(mechanical["body"]["payload_absence"]))
    @test all(value === false
        for value in values(mechanical["body"]["authorities"]))

    llm_response = Dict{String,Any}(
        "schema" => LLM_RESPONSE_SCHEMA,
        "branch_seed_sets" =>
            deepcopy(mechanical["body"]["branch_seed_sets"]),
    )
    imported_llm = build_llm_seed_proposal_artifact(
        llm_response, first_plan, target)
    validated_import = validate_seed_proposal_artifact(
        imported_llm, first_plan, target)
    @test imported_llm["body"]["arm"] == "llm_guided"
    @test imported_llm["body"]["producer"] == Dict{String,Any}(
        "producer_kind" => "main_agent",
        "producer_ruleset" =>
            "clean-context-z5-polar-structural-proposal@v1",
    )
    @test validated_import.directions_by_branch ==
          validated_mechanical.directions_by_branch
    @test imported_llm["proposal_id"] != mechanical["proposal_id"]
    extra_response_field = deepcopy(llm_response)
    extra_response_field["clean_context_attested"] = true
    @test_throws SeedExperimentArtifactRejected begin
        build_llm_seed_proposal_artifact(
            extra_response_field, first_plan, target)
    end
    incomplete_llm_response = deepcopy(llm_response)
    pop!(incomplete_llm_response["branch_seed_sets"])
    @test_throws SeedExperimentArtifactRejected begin
        build_llm_seed_proposal_artifact(
            incomplete_llm_response, first_plan, target)
    end

    llm_test_directions = Dict{String,Any}(
        key => deepcopy(directions)
        for (key, directions) in
            validated_mechanical.directions_by_branch)
    llm_test = build_seed_proposal_artifact(
        first_plan, target;
        arm="llm_guided",
        producer_kind="untrusted_worker",
        producer_ruleset="clean-context-contract-control@v1",
        directions_by_branch=llm_test_directions)
    @test validate_seed_proposal_artifact(
        llm_test, first_plan, target).document == llm_test
    @test llm_test["proposal_id"] != mechanical["proposal_id"]
    @test_throws SeedExperimentArtifactRejected begin
        build_seed_proposal_artifact(
            first_plan, target;
            arm=1,
            producer_kind="untrusted_worker",
            producer_ruleset="wrong-arm-type-control@v1",
            directions_by_branch=llm_test_directions)
    end

    changed_budget = deepcopy(first_plan)
    changed_budget["body"]["common_route"][
        "coarse_maximum_residual_evaluations"] = 1_499
    rebind_plan!(changed_budget)
    @test_throws SeedExperimentArtifactRejected begin
        validate_z5_seed_calibration_plan(changed_budget, target)
    end

    noncanonical_rational = deepcopy(mechanical)
    noncanonical_rational["body"]["branch_seed_sets"][1]["seeds"][1][
        "weights"][1] = [2, 2]
    rebind_proposal!(noncanonical_rational)
    @test_throws SeedExperimentArtifactRejected begin
        validate_seed_proposal_artifact(
            noncanonical_rational, first_plan, target)
    end

    changed_mechanical = deepcopy(mechanical)
    changed_mechanical["body"]["branch_seed_sets"][1]["seeds"][1][
        "phase_turns"][1] = [1, 7]
    rebind_proposal!(changed_mechanical)
    @test_throws SeedExperimentArtifactRejected begin
        validate_seed_proposal_artifact(
            changed_mechanical, first_plan, target)
    end

    forbidden_payload = deepcopy(mechanical)
    forbidden_payload["body"]["payload_absence"][
        "b_values_present"] = true
    rebind_proposal!(forbidden_payload)
    @test_throws SeedExperimentArtifactRejected begin
        validate_seed_proposal_artifact(
            forbidden_payload, first_plan, target)
    end

    missing_branch = deepcopy(mechanical)
    pop!(missing_branch["body"]["branch_seed_sets"])
    missing_branch["body"]["proposal_slot_count"] = 44
    rebind_proposal!(missing_branch)
    @test_throws SeedExperimentArtifactRejected begin
        validate_seed_proposal_artifact(
            missing_branch, first_plan, target)
    end

    mktempdir() do directory
        plan_path = joinpath(directory, "plan.json")
        proposal_path = joinpath(directory, "mechanical.json")
        plan_raw = write_seed_calibration_plan(
            plan_path, first_plan, target)
        proposal_raw = write_seed_proposal_artifact(
            proposal_path, mechanical, first_plan, target)
        @test read(plan_path) == plan_raw
        @test read(proposal_path) == proposal_raw
        @test load_seed_calibration_plan(plan_path, target) == first_plan
        @test load_seed_proposal_artifact(
            proposal_path, first_plan, target).document == mechanical
        @test_throws Exception write_seed_calibration_plan(
            plan_path, first_plan, target)

        newline_path = joinpath(directory, "newline.json")
        write(newline_path, vcat(proposal_raw, UInt8('\n')))
        @test_throws Exception load_seed_proposal_artifact(
            newline_path, first_plan, target)
    end
end

println("cyclic_near_group_seed_experiment_artifact_test: PASS")
