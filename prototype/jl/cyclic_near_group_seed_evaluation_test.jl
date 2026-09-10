#!/usr/bin/env julia
using Test
for name in ("Verify", "CyclicNearGroupCuntzCategory", "CyclicNearGroupInvariantTarget",
        "CyclicNearGroupInvariantArtifact", "CyclicNearGroupSeedExactification",
        "CyclicNearGroupSeedProposal", "CyclicNearGroupSeedExperimentArtifact",
        "CyclicNearGroupSeedEvaluation")
    include(joinpath(@__DIR__, "src", name * ".jl"))
end
using .CyclicNearGroupSeedEvaluation
const Artifact = CyclicNearGroupInvariantArtifact
const Experiment = CyclicNearGroupSeedExperimentArtifact
const Evaluation = CyclicNearGroupSeedEvaluation

function rebind_checkpoint!(document)
    document["checkpoint_id"] = Evaluation._content_id(
        Evaluation.CHECKPOINT_ID_PREFIX, Evaluation._CHECKPOINT_DOMAIN, document["body"])
    document
end

@testset "completed cyclic seed history is read-only" begin
    campaigns = joinpath(@__DIR__, "..", "campaigns")
    target = Experiment.load_equation_target_artifact(joinpath(campaigns,
        "cyclic_near_group_z5_calibration_target_v1.json")).document
    plan = Experiment.load_seed_calibration_plan(joinpath(campaigns,
        "cyclic_near_group_z5_seed_calibration_plan_v1.json"), target)
    proposal = Experiment.load_seed_proposal_artifact(joinpath(campaigns,
        "cyclic_near_group_z5_mechanical_seed_proposals_v1.json"), plan, target).document
    # Original run and two original records, emitted by the canonical writer.
    # Their old engine identity is provenance, never a current-source lock.
    fixture_path = joinpath(@__DIR__, "..", "fixtures",
        "cyclic_near_group_recorded_seed_read.json")
    fixture_bytes = read(fixture_path)
    fixture = Artifact._load_canonical_document(fixture_path)
    run, exact, miss = fixture["run"], fixture["exact"], fixture["miss"]
    identity = run["body"]["code_identity"]
    @test validate_seed_evaluation_run(run, plan, target, proposal;
        code_identity=identity) == run
    @test run["body"]["slot_denominator"] == 48
    for checkpoint in (exact, miss)
        @test validate_seed_slot_checkpoint(checkpoint, run, plan, target, proposal;
            code_identity=identity).document == checkpoint
    end
    for retired in (:start_seed_evaluation, :resume_seed_evaluation,
            :build_repository_code_identity, :build_seed_evaluation_run,
            :evaluate_seed_slot_checkpoint, :evaluate_validated_seed_slot_checkpoint)
        @test !isdefined(Evaluation, retired)
    end
    changed_identity = deepcopy(identity)
    changed_identity["source_closure_sha256"] = repeat("e", 64)
    @test_throws SeedEvaluationRejected validate_seed_evaluation_run(
        run, plan, target, proposal; code_identity=changed_identity)
    bad = deepcopy(exact)
    bad["body"]["exactification"]["coordinate_key_is_category_identity"] = true
    rebind_checkpoint!(bad)
    @test_throws SeedEvaluationRejected validate_seed_slot_checkpoint(
        bad, run, plan, target, proposal; code_identity=identity)

    validated = Evaluation._validated_inputs(plan, target, proposal)
    rows = Evaluation._slot_rows(validated)
    # A complete synthetic reader control retains all 48 raw occurrences:
    # two exact duplicates and 46 misses, not a new numerical experiment.
    records = map(rows) do row
        checkpoint = deepcopy(row.global_ordinal <= 2 ? exact : miss)
        body = checkpoint["body"]
        for field in ("global_ordinal", "branch_key", "slot_ordinal", "seed_key")
            body[field] = getproperty(row, Symbol(field))
        end
        if row.global_ordinal <= 2
            source = body["exactification"]["exact_invariant_artifact"]
            source["body"]["ansatz_key"] = Evaluation._ansatz_key(run, row)
            source["artifact_id"] = Artifact._artifact_id(source["body"])
        end
        rebind_checkpoint!(checkpoint)
    end
    mktempdir() do temporary
        output = joinpath(realpath(temporary), "recorded")
        slots = joinpath(output, "slots")
        mkpath(slots)
        repository_root = normpath(joinpath(@__DIR__, "..", ".."))
        Artifact._write_canonical_document(joinpath(output, "run.json"), run)
        for (row, checkpoint) in zip(rows, records)
            Artifact._write_canonical_document(
                joinpath(slots, Evaluation._checkpoint_name(row)), checkpoint)
        end
        before = Dict(name => read(joinpath(slots, name)) for name in readdir(slots))
        events = Any[]
        handoff = reopen_completed_seed_evaluation(output, plan, target, proposal;
            repository_root=repository_root, progress=e -> push!(events, e))
        @test handoff.run == run
        @test handoff.checkpoints == records
        @test [r["body"]["global_ordinal"] for r in handoff.checkpoints] == collect(1:48)
        @test count(r -> r["body"]["terminal_state"] == "COARSE_NUMERICAL_MISS",
            handoff.checkpoints) == 46
        @test records[1]["body"]["exactification"]["exact_invariant_coordinate_key"] ==
            records[2]["body"]["exactification"]["exact_invariant_coordinate_key"]
        @test first(events).state == "STARTED"
        @test last(events).state == "RETURNED"
        @test last(events).completed == last(events).total == 48
        @test reopen_completed_seed_evaluation(output, plan, target, proposal;
            repository_root=repository_root, progress=_ -> error("observer failed")) == handoff

        path = joinpath(slots, Evaluation._checkpoint_name(rows[2]))
        saved = joinpath(temporary, "original-slot.json")
        mv(path, saved)
        @test_throws SeedEvaluationRejected reopen_completed_seed_evaluation(
            output, plan, target, proposal; repository_root=repository_root)
        Artifact._write_canonical_document(path, records[1])
        @test_throws SeedEvaluationRejected reopen_completed_seed_evaluation(
            output, plan, target, proposal; repository_root=repository_root)
        rm(path)
        # Rebound IDs do not make mathematically false source data acceptable.
        bad_source_record = deepcopy(records[2])
        exactification = bad_source_record["body"]["exactification"]
        source = exactification["exact_invariant_artifact"]
        source["body"]["b"][2] = deepcopy(source["body"]["b"][1])
        source["artifact_id"] = Artifact._artifact_id(source["body"])
        exactification["exact_invariant_coordinate_key"] = Evaluation._coordinate_key(source)
        rebind_checkpoint!(bad_source_record)
        Artifact._write_canonical_document(path, bad_source_record)
        @test_throws Exception reopen_completed_seed_evaluation(
            output, plan, target, proposal; repository_root=repository_root)
        rm(path)
        mv(saved, path)
        extra = joinpath(slots, "off-plan.json")
        Artifact._write_canonical_document(extra, records[1])
        @test_throws SeedEvaluationRejected reopen_completed_seed_evaluation(
            output, plan, target, proposal; repository_root=repository_root)
        rm(extra)
        @test all(read(joinpath(slots, name)) == raw for (name, raw) in before)
        @test read(joinpath(output, "run.json")) == Evaluation._canonical_bytes(run)
    end
    @test read(fixture_path) == fixture_bytes
end
println("cyclic_near_group_seed_evaluation_test: PASS")
