#!/usr/bin/env julia

using JSON, Test
for name in ("Verify", "CyclicNearGroupCuntzCategory",
        "CyclicNearGroupInvariantTarget", "CyclicNearGroupInvariantArtifact",
        "CyclicNearGroupSeedExactification", "CyclicNearGroupSeedProposal",
        "CyclicNearGroupSeedExperimentArtifact")
    include(joinpath(@__DIR__, "src", name * ".jl"))
end
using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedExperimentArtifact
const Experiment = CyclicNearGroupSeedExperimentArtifact

function rebind_plan!(document)
    document["plan_id"] = Experiment._content_id(
        Experiment.PLAN_ID_PREFIX, Experiment._PLAN_DOMAIN, document["body"])
    document
end
function rebind_proposal!(document)
    document["proposal_id"] = Experiment._content_id(
        Experiment.PROPOSAL_ID_PREFIX, Experiment._PROPOSAL_DOMAIN, document["body"])
    document
end

@testset "complete historical seed plan and arbitrary proposal reads" begin
    campaigns = joinpath(@__DIR__, "..", "campaigns")
    target_path = joinpath(campaigns, "cyclic_near_group_z5_calibration_target_v1.json")
    plan_path = joinpath(campaigns, "cyclic_near_group_z5_seed_calibration_plan_v1.json")
    mechanical_path = joinpath(campaigns, "cyclic_near_group_z5_mechanical_seed_proposals_v1.json")
    paths = [target_path, plan_path, mechanical_path]
    original = read.(paths)
    target = load_equation_target_artifact(target_path).document
    plan = load_seed_calibration_plan(plan_path, target)
    mechanical = load_seed_proposal_artifact(mechanical_path, plan, target).document
    @test load_seed_calibration_plan(plan_path, target) == plan
    @test validate_z5_seed_calibration_plan(plan, target) == plan
    @test plan["body"]["equal_seed_slots_per_branch"] == 4
    @test plan["body"]["total_seed_slots_per_arm"] == 48
    @test plan["body"]["feedback_round_count"] == 0
    @test plan["body"]["common_route"]["coarse_maximum_residual_evaluations"] == 1_500
    @test plan["body"]["common_route"]["initial_damping_decimal"] == "1e-6"
    @test plan["body"]["common_route"]["general_matrix_pentagon_verification_required"] === true
    @test plan["body"]["measurement_boundary"]["equal_slots_set_permanent_llm_share"] === false
    @test plan["body"]["interruption_recovery"]["scope"] == "completed_seed_to_exact_slot_only"
    @test plan["body"]["interruption_recovery"]["partial_numerical_state_reused"] === false
    @test plan["body"]["interruption_recovery"]["published_or_database_artifact_used_as_resume_input"] === false
    @test all(value === false for value in values(plan["body"]["authorities"]))
    for (file, schema) in (
            ("cyclic_near_group_seed_calibration_plan_v1_candidate.schema.json", PLAN_SCHEMA),
            ("cyclic_near_group_seed_proposals_v1_candidate.schema.json", PROPOSAL_SCHEMA))
        @test JSON.parsefile(joinpath(@__DIR__, "..", "schemas", file))[
            "properties"]["schema"]["const"] == schema
    end

    checked = validate_seed_proposal_artifact(mechanical, plan, target)
    @test mechanical["body"]["proposal_slot_count"] == 48
    @test length(checked.directions_by_branch) == 12
    @test all(length(row) == 4 for row in values(checked.directions_by_branch))
    @test all(value === false for value in values(mechanical["body"]["payload_absence"]))
    @test all(value === false for value in values(mechanical["body"]["authorities"]))

    # Synthetic untrusted input exercises the historical LLM arm reader.
    # It is not a new model call, producer, accepted source or category result.
    llm = deepcopy(mechanical)
    llm["body"]["arm"] = "llm_guided"
    llm["body"]["producer"] = Dict("producer_kind" => "untrusted_worker",
        "producer_ruleset" => "historical-reader-control")
    first_seed = llm["body"]["branch_seed_sets"][1]["seeds"][1]
    first_seed["weights"][1] = [7, 3]
    first_seed["phase_turns"][1] = [1, 7]
    rebind_proposal!(llm)
    imported = validate_seed_proposal_artifact(llm, plan, target)
    @test imported.document == llm
    @test imported.directions_by_branch != checked.directions_by_branch
    @test llm["proposal_id"] != mechanical["proposal_id"]
    for producer in ("main_agent", "human_proposal")
        other = deepcopy(llm)
        other["body"]["producer"]["producer_kind"] = producer
        rebind_proposal!(other)
        @test validate_seed_proposal_artifact(other, plan, target).document == other
    end

    changed_budget = deepcopy(plan)
    changed_budget["body"]["common_route"]["coarse_maximum_residual_evaluations"] = 1_499
    rebind_plan!(changed_budget)
    @test_throws SeedExperimentArtifactRejected validate_z5_seed_calibration_plan(changed_budget, target)

    for mutate in (
            d -> (d["body"]["arm"] = 1),
            d -> (d["body"]["producer"]["producer_kind"] = "trusted_oracle"),
            d -> (d["body"]["clean_context_attested"] = true),
            d -> pop!(d["body"]["branch_seed_sets"]),
            d -> reverse!(d["body"]["branch_seed_sets"]),
            d -> pop!(d["body"]["branch_seed_sets"][1]["seeds"]),
            d -> (d["body"]["branch_seed_sets"][1]["seeds"][1]["weights"][1] = [2, 2]),
            d -> (d["body"]["payload_absence"]["b_values_present"] = true),
            d -> (d["body"]["source_firewall"]["known_exact_b_values_available_to_proposer"] = true),
            d -> (d["body"]["authorities"]["category_validity_authority"] = true))
        invalid = deepcopy(llm)
        mutate(invalid)
        rebind_proposal!(invalid)
        @test_throws SeedExperimentArtifactRejected validate_seed_proposal_artifact(invalid, plan, target)
    end
    for (field, value, message) in (
            ("weights", [-1, 1], "cyclic near-group seed proposal: polar weights must be nonnegative"),
            ("phase_turns", [1, 1], "cyclic near-group seed proposal: phase turns must lie in [0,1)"))
        invalid = deepcopy(llm)
        invalid["body"]["branch_seed_sets"][1]["seeds"][1][field][1] = value
        rebind_proposal!(invalid)
        failure = try
            validate_seed_proposal_artifact(invalid, plan, target)
        catch exception
            exception
        end
        @test failure isa ErrorException
        @test failure.msg == message
    end
    changed_mechanical = deepcopy(mechanical)
    changed_mechanical["body"]["branch_seed_sets"][1]["seeds"][1]["phase_turns"][1] = [1, 7]
    rebind_proposal!(changed_mechanical)
    @test_throws SeedExperimentArtifactRejected validate_seed_proposal_artifact(changed_mechanical, plan, target)
    wrong_identity = deepcopy(llm)
    wrong_identity["proposal_id"] = mechanical["proposal_id"]
    @test_throws SeedExperimentArtifactRejected validate_seed_proposal_artifact(wrong_identity, plan, target)

    mktempdir() do directory
        # Use the common canonical writer, not a retired calibration producer.
        llm_path = joinpath(directory, "llm-control.json")
        CyclicNearGroupInvariantArtifact._write_canonical_document(llm_path, llm)
        @test load_seed_proposal_artifact(llm_path, plan, target).document == llm
        newline_path = joinpath(directory, "newline.json")
        write(newline_path, vcat(original[3], UInt8('\n')))
        @test_throws Exception load_seed_proposal_artifact(newline_path, plan, target)
    end
    @test read.(paths) == original
end

println("cyclic_near_group_seed_experiment_artifact_test: PASS")
