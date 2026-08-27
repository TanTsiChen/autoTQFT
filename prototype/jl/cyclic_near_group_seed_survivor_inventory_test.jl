#!/usr/bin/env julia

using Test

include(joinpath(@__DIR__, "src", "Solve.jl"))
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
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedSurvivorInventory.jl"))

using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedExperimentArtifact
using .CyclicNearGroupSeedEvaluation
using .CyclicNearGroupSeedSurvivorInventory
using .Solve

const Artifact = CyclicNearGroupInvariantArtifact
const Evaluation = CyclicNearGroupSeedEvaluation
const Inventory = CyclicNearGroupSeedSurvivorInventory

function test_code_identity()
    Dict{String,Any}(
        "profile" => "clean-julia-source-closure-runtime@v2",
        "source_scope" => "prototype/jl/src/*.jl",
        "source_file_count" => 18,
        "source_closure_sha256" => repeat("a", 64),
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

function rebind_artifact!(document)
    document["artifact_id"] = Artifact._artifact_id(document["body"])
    document
end

function rebind_inventory!(document)
    document["inventory_id"] = Inventory._inventory_id(document["body"])
    document
end

@testset "cyclic near-group seed survivor inventory" begin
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
    validated = Evaluation._validated_inputs(plan, target, proposal)
    rows = Evaluation._slot_rows(validated)

    first_checkpoint = evaluate_seed_slot_checkpoint(
        run, plan, target, proposal, 1; code_identity=identity)
    @test first_checkpoint["body"]["terminal_state"] ==
          "EXACT_INVARIANT_RECONSTRUCTED"
    second_checkpoint = deepcopy(first_checkpoint)
    second_body = second_checkpoint["body"]
    second_body["global_ordinal"] = 2
    second_body["slot_ordinal"] = 2
    second_body["seed_key"] = rows[2].seed_key
    second_artifact = second_body["exactification"][
        "exact_invariant_artifact"]
    second_artifact["body"]["ansatz_key"] =
        "z5-seed-calibration:mechanical_control:" *
        rows[2].branch_key * ":slot-2"
    rebind_artifact!(second_artifact)
    second_body["exactification"]["exact_invariant_artifact"] =
        second_artifact
    rebind_checkpoint!(second_checkpoint)
    @test validate_seed_slot_checkpoint(
        second_checkpoint, run, plan, target, proposal;
        code_identity=identity).row.global_ordinal == 2

    coarse_miss = (
        status=:ITERATION_LIMIT,
        precision_bits=256,
        iterations=80,
        residual_evaluations=1,
        jacobian_builds=0,
        accepted_steps=0,
        residual_norm=BigFloat(1),
        maximum_residual=BigFloat(1),
        last_step_norm=BigFloat(0),
    )
    checkpoints = Dict{String,Any}[first_checkpoint, second_checkpoint]
    for row in rows[3:end]
        push!(checkpoints, Evaluation._slot_checkpoint_document(
            run, validated, row, coarse_miss, nothing,
            Evaluation._empty_exactification("NOT_RUN"),
            "COARSE_NUMERICAL_MISS"))
    end
    @test length(checkpoints) == 48

    mktempdir() do temporary
        temporary = realpath(temporary)
        evaluation_root = joinpath(temporary, "complete-seed-run")
        mkdir(evaluation_root)
        mkdir(joinpath(evaluation_root, "slots"))
        Artifact._write_canonical_document(
            joinpath(evaluation_root, "run.json"), run)
        for (row, checkpoint) in zip(rows, checkpoints)
            Evaluation._atomic_write_checkpoint(
                joinpath(
                    evaluation_root, "slots",
                    Evaluation._checkpoint_name(row)),
                checkpoint)
        end
        repository_root = realpath(joinpath(@__DIR__, "..", ".."))
        events = Any[]
        inventory = build_seed_survivor_inventory(
            evaluation_root, plan, target, proposal;
            repository_root=repository_root,
            progress=event -> push!(events, event))
        body = inventory["body"]
        @test body["completed_slot_count"] == 48
        @test body["terminal_state_counts"] == Dict(
            "COARSE_NUMERICAL_MISS" => 46,
            "FINE_NUMERICAL_MISS" => 0,
            "EXACTIFICATION_REJECTED" => 0,
            "EXACT_INVARIANT_RECONSTRUCTED" => 2,
        )
        @test body["exact_invariant_occurrence_count"] == 2
        @test body["distinct_exact_invariant_coordinate_key_count"] == 1
        @test body["survivors"][1]["occurrence_global_ordinals"] == [1, 2]
        @test body["survivors"][1]["representative_global_ordinal"] == 1
        @test body["grouping"]["coordinate_keys_are_category_identities"] ===
              false
        @test body["grouping"][
            "representative_compilation_is_category_deduplication"] === false
        @test all(value === false for value in values(body["authorities"]))
        @test first(events).state == "STARTED"
        @test last(events).state == "RETURNED"
        @test count(event -> event.state == "PROGRESS", events) == 48
        @test count(event -> event.state == "OBSERVED", events) == 48
        @test validate_seed_survivor_inventory(inventory) == inventory
        selected_events = Any[]
        selected = select_seed_survivor_for_compilation(
            inventory, 1; progress=event -> push!(selected_events, event))
        @test selected.survivor == body["survivors"][1]
        @test selected.exact_invariant.document ==
              body["survivors"][1]["exact_invariant_artifact"]
        @test [(event.state, event.completed, event.total)
               for event in selected_events] == [
            ("STARTED", 0, 1),
            ("PROGRESS", 0, 1),
            ("OBSERVED", 1, 1),
            ("RETURNED", 1, 1),
        ]
        @test_throws Inventory.SeedSurvivorInventoryRejected begin
            select_seed_survivor_for_compilation(inventory, 2)
        end

        schema = Solve.Verify.load_spec_document(joinpath(
            @__DIR__, "..", "schemas",
            "cyclic_near_group_seed_survivor_inventory_v1_candidate.schema.json"))
        @test schema["properties"]["schema"]["const"] == Inventory.SCHEMA
        @test schema["properties"]["body"]["properties"][
            "complete_seed_to_exact_slot_denominator"]["const"] === true
        @test schema["\$defs"]["grouping"]["properties"][
            "coordinate_keys_are_category_identities"]["const"] === false

        output = joinpath(temporary, "survivors.json")
        raw = write_seed_survivor_inventory(output, inventory)
        @test read(output) == raw
        @test load_seed_survivor_inventory(output) == inventory
        @test replay_seed_survivor_inventory(
            inventory, evaluation_root, plan, target, proposal;
            repository_root=repository_root) == inventory

        false_identity = deepcopy(inventory)
        false_identity["body"]["grouping"][
            "coordinate_keys_are_category_identities"] = true
        rebind_inventory!(false_identity)
        @test_throws Inventory.SeedSurvivorInventoryRejected begin
            validate_seed_survivor_inventory(false_identity)
        end

        lost_occurrence = deepcopy(inventory)
        pop!(lost_occurrence["body"]["occurrences"])
        rebind_inventory!(lost_occurrence)
        @test_throws Inventory.SeedSurvivorInventoryRejected begin
            validate_seed_survivor_inventory(lost_occurrence)
        end

        missing_path = joinpath(
            evaluation_root, "slots", Evaluation._checkpoint_name(last(rows)))
        rm(missing_path)
        @test_throws Evaluation.SeedEvaluationRejected begin
            build_seed_survivor_inventory(
                evaluation_root, plan, target, proposal;
                repository_root=repository_root)
        end
    end
end

println("cyclic_near_group_seed_survivor_inventory_test: PASS")
