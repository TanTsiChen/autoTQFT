#!/usr/bin/env julia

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
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedEvaluation.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedExperimentArtifact
using .CyclicNearGroupSeedEvaluation

const Evaluation = CyclicNearGroupSeedEvaluation

function test_code_identity(character='a')
    Dict{String,Any}(
        "profile" => "clean-julia-source-closure-runtime@v2",
        "source_scope" => "prototype/jl/src/*.jl",
        "source_file_count" => 17,
        "source_closure_sha256" => repeat(string(character), 64),
        "julia_version" => string(VERSION),
        "operating_system" => string(Sys.KERNEL),
        "architecture" => string(Sys.ARCH),
        "project_sha256" => repeat("c", 64),
        "manifest_sha256" => repeat("d", 64),
        "clean_repository_required" => true,
    )
end

function rebind_checkpoint!(document)
    document["checkpoint_id"] = Evaluation._content_id(
        Evaluation.CHECKPOINT_ID_PREFIX,
        Evaluation._CHECKPOINT_DOMAIN,
        document["body"])
    document
end

@testset "cyclic near-group local seed evaluation" begin
    target = load_equation_target_artifact(joinpath(
        @__DIR__, "..", "campaigns",
        "cyclic_near_group_z5_calibration_target_v1.json")).document
    plan = load_seed_calibration_plan(joinpath(
        @__DIR__, "..", "campaigns",
        "cyclic_near_group_z5_seed_calibration_plan_v1.json"), target)
    proposal = load_seed_proposal_artifact(joinpath(
        @__DIR__, "..", "campaigns",
        "cyclic_near_group_z5_mechanical_seed_proposals_v1.json"),
        plan, target).document
    identity = test_code_identity()
    run = build_seed_evaluation_run(
        plan, target, proposal; code_identity=identity)
    @test validate_seed_evaluation_run(
        run, plan, target, proposal; code_identity=identity) == run
    @test run["body"]["slot_denominator"] == 48
    @test length(run["body"]["slot_order"]) == 48
    @test run["body"]["interruption_recovery"]["scope"] ==
          "completed_seed_to_exact_slot_only"
    @test run["body"]["interruption_recovery"][
        "partial_numerical_state_reused"] === false
    @test run["body"]["interruption_recovery"][
        "published_or_database_artifact_used_as_resume_input"] === false
    run_schema = Verify.load_spec_document(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_seed_evaluation_run_v1_candidate.schema.json"))
    checkpoint_schema = Verify.load_spec_document(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_seed_slot_checkpoint_v1_candidate.schema.json"))
    @test run_schema["properties"]["schema"]["const"] == RUN_SCHEMA
    @test checkpoint_schema["properties"]["schema"]["const"] ==
          CHECKPOINT_SCHEMA
    @test_throws SeedEvaluationRejected validate_seed_evaluation_run(
        run, plan, target, proposal;
        code_identity=test_code_identity('e'))

    events = Any[]
    checkpoint = evaluate_seed_slot_checkpoint(
        run, plan, target, proposal, 1;
        code_identity=identity,
        progress=event -> push!(events, event))
    validated_checkpoint = validate_seed_slot_checkpoint(
        checkpoint, run, plan, target, proposal;
        code_identity=identity)
    body = validated_checkpoint.document["body"]
    @test validated_checkpoint.row.global_ordinal == 1
    @test body["terminal_state"] == "EXACT_INVARIANT_RECONSTRUCTED"
    @test body["coarse_refinement"]["status"] == "CONVERGED"
    @test body["fine_refinement"]["status"] == "CONVERGED"
    @test body["exactification"][
        "all_exact_residuals_literal_zero"] === true
    @test body["exactification"][
        "coordinate_key_is_category_identity"] === false
    @test body["exactification"]["exact_residual_count"] == 41
    @test body["exactification"]["exact_invariant_artifact"]["body"][
        "compiler_input_complete"] === true
    custom_ansatz(_run, row) =
        "test-custom:$(row.branch_key):slot-$(row.slot_ordinal)"
    validated_inputs = Evaluation._validated_inputs(plan, target, proposal)
    # Expected scientific-stage misses are distinguishable within the existing
    # checkpoint. Operational and input faults produce no completed checkpoint.
    for reason in (:RECOGNITION_MISS, :EXACT_SOURCE_REJECTED)
        failure = Evaluation.Exactification.SeedExactificationRejected(
            "injected stage rejection", reason)
        rejected = Evaluation._evaluate_seed_slot_checkpoint(
            run, validated_inputs, 1;
            exactifier=(_args...; _kwargs...) -> throw(failure))
        @test rejected["body"]["terminal_state"] == "EXACTIFICATION_REJECTED"
        @test rejected["body"]["exactification"]["status"] == String(reason)
        @test validate_seed_slot_checkpoint(
            rejected, run, plan, target, proposal;
            code_identity=identity).document == rejected
    end
    for failure in (ErrorException("injected backend failure"),
                    Evaluation.Exactification.SeedExactificationRejected(
                        "invalid input", :INVALID_INPUT))
        caught = try
            Evaluation._evaluate_seed_slot_checkpoint(
                run, validated_inputs, 1;
                exactifier=(_args...; _kwargs...) -> throw(failure))
        catch error
            error
        end
        @test caught === failure
    end
    custom_checkpoint = evaluate_validated_seed_slot_checkpoint(
        run, validated_inputs, 1; ansatz_key_builder=custom_ansatz)
    @test custom_checkpoint["body"]["exactification"][
        "exact_invariant_artifact"]["body"]["ansatz_key"] ==
        custom_ansatz(run, validated_checkpoint.row)
    @test validate_validated_seed_slot_body(
        custom_checkpoint["body"], run, validated_inputs;
        ansatz_key_builder=custom_ansatz).document == custom_checkpoint
    @test_throws SeedEvaluationRejected validate_validated_seed_slot_body(
        custom_checkpoint["body"], run, validated_inputs)
    @test body["partial_numerical_state_persisted"] === false
    @test body["complete_f_or_verified_category_used_as_resume_input"] ===
          false
    @test body["published_or_database_artifact_used_as_resume_input"] ===
          false
    @test body["total_residual_evaluations"] ==
          body["coarse_refinement"]["residual_evaluations"] +
          body["fine_refinement"]["residual_evaluations"]
    @test first(events).state == "STARTED"
    @test last(events).state == "RETURNED"
    @test all(event.coordinate[1:2] ==
        (body["branch_key"], body["slot_ordinal"]) for event in events)
    raw_checkpoint = String(Evaluation._canonical_bytes(checkpoint))
    @test !occursin("approximation", raw_checkpoint)
    @test !occursin("complete_f_presentation", raw_checkpoint)

    broken_observer_calls = Ref(0)
    observer_inert_checkpoint = evaluate_seed_slot_checkpoint(
        run, plan, target, proposal, 1;
        code_identity=identity,
        progress=_event -> begin
            broken_observer_calls[] += 1
            error("operational observer failure")
        end)
    @test broken_observer_calls[] > 0
    @test Evaluation._canonical_bytes(observer_inert_checkpoint) ==
          Evaluation._canonical_bytes(checkpoint)

    forged = deepcopy(checkpoint)
    forged["body"]["exactification"][
        "coordinate_key_is_category_identity"] = true
    rebind_checkpoint!(forged)
    @test_throws SeedEvaluationRejected validate_seed_slot_checkpoint(
        forged, run, plan, target, proposal; code_identity=identity)

    changed_origin = deepcopy(checkpoint)
    changed_origin["body"]["exactification"][
        "exact_invariant_artifact"]["body"]["proposal_origin"][
            "producer_ruleset"] = "changed-ruleset@v1"
    rebind_checkpoint!(changed_origin)
    @test_throws Exception validate_seed_slot_checkpoint(
        changed_origin, run, plan, target, proposal; code_identity=identity)

    mktempdir() do temporary
        temporary = realpath(temporary)
        output = joinpath(temporary, "seed-work")
        repository_root = normpath(joinpath(@__DIR__, "..", ".."))
        @test_throws SeedEvaluationRejected guard_external_work_root(
            repository_root,
            joinpath(repository_root, "seed-evaluation-work-must-be-absent");
            must_exist=false)
        fresh = start_seed_evaluation(
            output, plan, target, proposal;
            repository_root=repository_root,
            code_identity=identity, maximum_new_slots=0)
        @test fresh.summary["completed_slot_count"] == 0
        @test fresh.summary["pending_slot_count"] == 48
        slot_path = joinpath(
            output, "slots",
            Evaluation._checkpoint_name(validated_checkpoint.row))
        Evaluation._atomic_write_checkpoint(slot_path, checkpoint)
        resumed = resume_seed_evaluation(
            output, plan, target, proposal;
            repository_root=repository_root,
            code_identity=identity, maximum_new_slots=0)
        @test resumed.summary["completed_slot_count"] == 1
        @test resumed.summary["reused_completed_slot_count"] == 1
        @test resumed.summary["newly_evaluated_slot_count"] == 0
        @test resumed.summary["pending_slot_count"] == 47
        @test resumed.summary[
            "published_or_database_artifact_used_as_resume_input"] === false
        @test_throws SeedEvaluationRejected resume_seed_evaluation(
            output, plan, target, proposal;
            repository_root=repository_root,
            code_identity=test_code_identity('e'), maximum_new_slots=0)
    end
end

println("cyclic_near_group_seed_evaluation_test: PASS")
