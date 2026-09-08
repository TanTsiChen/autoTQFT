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
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedSurvivorInventory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedSurvivorCompilation.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupSeedSurvivorCompilation
using .Verify

const Artifact = CyclicNearGroupInvariantArtifact
const Compilation = CyclicNearGroupSeedSurvivorCompilation
const Cuntz = CyclicNearGroupCuntzCategory

function test_code_identity()
    Dict{String,Any}(
        "profile" => "clean-julia-source-closure-runtime@v2",
        "source_scope" => "prototype/jl/src/*.jl",
        "source_file_count" => 1,
        "source_closure_sha256" => repeat("a", 64),
        "julia_version" => string(VERSION),
        "operating_system" => string(Sys.KERNEL),
        "architecture" => string(Sys.ARCH),
        "project_sha256" => repeat("c", 64),
        "manifest_sha256" => repeat("d", 64),
        "clean_repository_required" => true,
    )
end

function write_document(path, document)
    Artifact._write_canonical_document(path, document)
    path
end

@testset "cyclic near-group seed survivor compilation" begin
    invariants = Cuntz.z3_plus_3_invariants()
    coordinate_key =
        "cyclic-near-group-exact-invariant-coordinates-sha256-" *
        repeat("b", 64)
    survivor = Dict{String,Any}(
        "survivor_ordinal" => 1,
        "exact_invariant_coordinate_key" => coordinate_key,
        "representative_global_ordinal" => 7,
        "representative_checkpoint_id" =>
            "cyclic-near-group-seed-slot-checkpoint-sha256-" * repeat("c", 64),
        "representative_exact_invariant_artifact_id" =>
            "cyclic-near-group-exact-invariants-sha256-" * repeat("d", 64),
    )
    inventory = Dict{String,Any}(
        "inventory_id" =>
            "cyclic-near-group-seed-survivor-inventory-sha256-" *
            repeat("e", 64),
        "body" => Dict{String,Any}("arm" => "mechanical_control"),
    )
    exact_invariant_artifact = Artifact.build_exact_invariant_artifact(
        invariants;
        pairing_parameter=1,
        ansatz_key="z3-source-to-complete-f-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="source-to-complete-f-control@v1")
    exact_invariant = (
        invariants=invariants,
        document=exact_invariant_artifact,
    )
    presentation = Compilation._expected_presentation(invariants, survivor)
    category = Cuntz.construct_cyclic_near_group_category(
        invariants; ring=presentation.ring, category=presentation.category)

    @test Compilation._expected_near_group_fusion(3, 3) == category.fusion
    @test Compilation._expected_F_coordinate_count(
        category.labels, category.unit, category.fusion) == 263
    schema = Verify.load_spec_document(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_seed_survivor_compilation_v1_candidate.schema.json"))
    @test schema["properties"]["schema"]["const"] == Compilation.SCHEMA
    @test schema["properties"]["body"]["properties"][
        "F_coordinate_count"]["const"] == 1497
    @test schema["\$defs"]["completion"]["properties"][
        "general_matrix_pentagon_verification_executed"]["const"] === false

    mktempdir() do temporary
        spec_path = joinpath(temporary, "spec.json")
        coordinates = Any[]
        Verify.SpecIO.emit_matrix_spec(
            category.labels, category.unit, category.fusion, category.F,
            spec_path;
            rblocks=category.R, ring=category.ring, cat=category.category,
            coordinate_advance=coordinate -> push!(coordinates, coordinate))
        @test length(coordinates) == 264
        @test count(coordinate -> first(coordinate) == "F", coordinates) == 263
        @test last(coordinates) == ("DOCUMENT_WRITE",)

        observations = Compilation._spec_observations(spec_path)
        @test observations.fusion_count == 19
        @test observations.F_count == observations.expected_F_count == 263
        @test observations.R_count == 0
        @test observations.maximum_multiplicity == 3
        receipt = Compilation._build_receipt(
            inventory, survivor, exact_invariant, category, spec_path,
            test_code_identity(); observations=observations)
        @test Compilation._validate_receipt(
            receipt, inventory, survivor, exact_invariant, spec_path;
            observations=observations) == receipt
        @test all(value === false
                  for value in values(receipt["body"]["authorities"]))

        replay_path = joinpath(temporary, "replay.json")
        Verify.SpecIO.emit_matrix_spec(
            category.labels, category.unit, category.fusion, category.F,
            replay_path;
            rblocks=category.R, ring=category.ring, cat=category.category)
        @test read(replay_path) == read(spec_path)

        source_replay = Compilation.replay_exact_invariant_to_complete_f(
            exact_invariant_artifact, spec_path)
        @test source_replay.exact_invariant_artifact_id ==
            exact_invariant_artifact["artifact_id"]
        @test source_replay.spec_sha256 == receipt["body"]["spec_sha256"]
        @test source_replay.F_coordinate_count == 263
        @test source_replay.R_coordinate_count == 0
        @test source_replay.complete_exact_byte_match === true

        changed_f = deepcopy(observations.document)
        changed_key = first(keys(changed_f["F"]))
        changed_f["F"][changed_key] = Dict{String,Any}("rat" => Any[0, 1])
        changed_f_path = write_document(
            joinpath(temporary, "changed-f.json"), changed_f)
        @test_throws Compilation.SeedSurvivorCompilationRejected begin
            Compilation.replay_exact_invariant_to_complete_f(
                exact_invariant_artifact, changed_f_path)
        end

        incomplete = deepcopy(observations.document)
        delete!(incomplete["F"], first(keys(incomplete["F"])))
        incomplete_path = write_document(
            joinpath(temporary, "incomplete.json"), incomplete)
        @test_throws Compilation.SeedSurvivorCompilationRejected begin
            Compilation._spec_observations(incomplete_path)
        end

        empty_fusion = deepcopy(observations.document)
        empty!(empty_fusion["N"])
        empty!(empty_fusion["F"])
        empty_path = write_document(
            joinpath(temporary, "empty-fusion.json"), empty_fusion)
        @test_throws Compilation.SeedSurvivorCompilationRejected begin
            Compilation._spec_observations(empty_path)
        end

        changed = deepcopy(receipt)
        changed["body"]["completion"][
            "general_matrix_pentagon_verification_executed"] = true
        changed["compilation_id"] = Compilation._compilation_id(changed["body"])
        @test_throws Compilation.SeedSurvivorCompilationRejected begin
            Compilation._validate_receipt(
                changed, inventory, survivor, exact_invariant, spec_path;
                observations=observations)
        end
    end
end

println("cyclic_near_group_seed_survivor_compilation_test: PASS")
