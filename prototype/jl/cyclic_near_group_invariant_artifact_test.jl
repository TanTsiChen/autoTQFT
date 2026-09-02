#!/usr/bin/env julia

using JSON
using Test

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantArtifact

const Cuntz = CyclicNearGroupCuntzCategory
const Artifact = CyclicNearGroupInvariantArtifact

function n1_invariants()
    delta = (Cuntz.Q(1) + sqrt(Cuntz.Q(5))) / Cuntz.Q(2)
    (
        order = 1,
        multiplicity = 1,
        delta = delta,
        pairing = reshape(Cuntz.Exact[Cuntz.Q(1)], 1, 1),
        a = Cuntz.Exact[Cuntz.Q(1)],
        b = Cuntz.Exact[-inv(delta)],
        c = Cuntz.Q(1),
        source_branch = "Z1+1-exact-artifact-control",
    )
end

function rebind!(document)
    document["artifact_id"] = Artifact._artifact_id(document["body"])
    document
end

function rebind_target!(document)
    document["artifact_id"] =
        Artifact._target_artifact_id(document["body"])
    document
end

function duplicate_top_schema(raw, schema=Artifact.SCHEMA)
    marker = "\"schema\":\"$schema\""
    replacement = marker * "," * marker
    replace(String(raw), marker => replacement; count=1)
end

@testset "exact cyclic near-group invariant artifact" begin
    n1 = n1_invariants()
    build_progress = Any[]
    first_artifact = build_exact_invariant_artifact(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1",
        progress=event -> push!(build_progress, event))
    @test count(
        event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            event.state == "STARTED",
        build_progress) == 1
    @test count(
        event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            event.state == "RETURNED",
        build_progress) == 1
    second = build_exact_invariant_artifact(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1")
    @test first_artifact == second
    @test Artifact._build_exact_invariant_artifact_from_current_validation(
        n1;
        pairing_parameter=0,
        ansatz_key="z1-plus-1-generic-control",
        producer_kind="deterministic_constructor",
        producer_ruleset="cyclic-near-group-artifact-control@v1") ==
        first_artifact
    validated = validate_exact_invariant_artifact(first_artifact)
    @test validated.invariants == n1
    @test startswith(first_artifact["artifact_id"], Artifact.ID_PREFIX)
    @test all(
        value === false
        for value in values(first_artifact["body"]["authorities"]))
    @test all(
        value === false
        for value in values(first_artifact["body"]["source_firewall"]))

    primary = z3_plus_3_invariants()
    conjugate_system = z3_plus_3_invariants(conjugate_system=true)
    primary_artifact = build_exact_invariant_artifact(
        primary;
        pairing_parameter=1,
        ansatz_key="z3-plus-3-primary-control",
        producer_kind="main_agent",
        producer_ruleset="z3-plus-3-exact-calibration@v1")
    conjugate_artifact = build_exact_invariant_artifact(
        conjugate_system;
        pairing_parameter=2,
        ansatz_key="z3-plus-3-conjugate-control",
        producer_kind="main_agent",
        producer_ruleset="z3-plus-3-exact-calibration@v1")
    @test validate_exact_invariant_artifact(primary_artifact).invariants ==
          primary
    @test validate_exact_invariant_artifact(conjugate_artifact).invariants ==
          conjugate_system

    different_origin = deepcopy(primary_artifact)
    different_origin["body"]["proposal_origin"] = Dict(
        "producer_kind" => "exact_solver",
        "producer_ruleset" => "method-neutral-origin-control@v1")
    rebind!(different_origin)
    @test different_origin["artifact_id"] != primary_artifact["artifact_id"]
    @test validate_exact_invariant_artifact(different_origin).invariants ==
          validate_exact_invariant_artifact(primary_artifact).invariants

    stale_id = deepcopy(first_artifact)
    stale_id["body"]["ansatz_key"] = "changed"
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(stale_id)

    authority_mutation = deepcopy(first_artifact)
    authority_mutation["body"]["authorities"]["novelty_authority"] = true
    rebind!(authority_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(authority_mutation)

    firewall_mutation = deepcopy(first_artifact)
    firewall_mutation["body"]["source_firewall"][
        "external_database_rows_available_to_proposer"] = true
    rebind!(firewall_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(firewall_mutation)

    equation_mutation = deepcopy(first_artifact)
    equation_mutation["body"]["b"][1] = Dict("rat" => [0, 1])
    rebind!(equation_mutation)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(equation_mutation)

    noncanonical_exact = deepcopy(first_artifact)
    noncanonical_exact["body"]["a"][1] = Dict("rat" => [2, 2])
    rebind!(noncanonical_exact)
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(noncanonical_exact)

    nonstring_key = Dict{Any,Any}(first_artifact)
    nonstring_key[:schema] = pop!(nonstring_key, "schema")
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(nonstring_key)

    malformed_exact = deepcopy(first_artifact)
    malformed_exact["body"]["a"] = Any[["not", "an", "exact", "value"]]
    @test_throws Artifact.InvariantArtifactRejected validate_exact_invariant_artifact(malformed_exact)

    @test_throws Artifact.InvariantArtifactRejected begin
        build_exact_invariant_artifact(
            primary;
            pairing_parameter=2,
            ansatz_key="wrong-pairing",
            producer_kind="main_agent",
            producer_ruleset="wrong-pairing-control@v1")
    end

    schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_exact_invariants_v1_candidate.schema.json"))
    @test schema["properties"]["schema"]["const"] == Artifact.SCHEMA
    @test schema["properties"]["body"]["properties"][
        "category_coordinate_closure_assertion"]["const"] == "not_claimed"

    target = build_equation_target_artifact(
        5;
        target_role="calibration",
        target_key="z5-plus-5-source-blind-calibration-v1")
    validated_target = validate_equation_target_artifact(target)
    @test length(validated_target.branches) == 12
    @test target["body"]["pairing_parameters"] == [1, 2, 3, 4]
    @test target["body"]["base_branch_count"] == 12
    @test target["body"]["b_coordinate_count_per_branch"] == 5
    @test target["body"]["equation_denominator"][
        "per_branch_residual_count"] == 41
    @test target["body"]["equation_denominator"][
        "all_branch_residual_slot_count"] == 492
    @test all(value === false
        for value in values(target["body"]["source_firewall"]))
    @test all(value === false
        for value in values(target["body"]["payload_absence"]))
    @test all(value === false
        for value in values(target["body"]["authorities"]))
    @test all(
        Set(keys(branch)) == Set([
            "branch_key", "pairing_parameter", "quadratic_exponent",
            "cubic_root_index", "a", "c"])
        for branch in target["body"]["branches"])

    stale_target = deepcopy(target)
    stale_target["artifact_id"] =
        Artifact.TARGET_ID_PREFIX * repeat("0", 64)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(stale_target)

    target_solution_injection = deepcopy(target)
    target_solution_injection["body"]["branches"][1]["c"] =
        deepcopy(target["body"]["delta"])
    rebind_target!(target_solution_injection)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(target_solution_injection)

    same_id_target_injection = deepcopy(target)
    same_id_target_injection["body"]["branches"][1]["c"] =
        deepcopy(target["body"]["delta"])
    @test same_id_target_injection["artifact_id"] == target["artifact_id"]
    @test_throws Artifact.InvariantArtifactRejected begin
        validate_equation_target_artifact(same_id_target_injection)
    end

    target_authority = deepcopy(target)
    target_authority["body"]["authorities"][
        "proposal_method_authority"] = true
    rebind_target!(target_authority)
    @test_throws Artifact.InvariantArtifactRejected validate_equation_target_artifact(target_authority)

    target_schema = JSON.parsefile(joinpath(
        @__DIR__, "..", "schemas",
        "cyclic_near_group_equation_target_v1_candidate.schema.json"))
    @test target_schema["properties"]["schema"]["const"] ==
          Artifact.TARGET_SCHEMA
    @test target_schema["properties"]["body"]["properties"][
        "payload_absence"]["\$ref"] == "#/\$defs/payloadAbsence"

    mktempdir() do directory
        path = joinpath(directory, "invariants.json")
        write_progress = Any[]
        raw = write_exact_invariant_artifact(
            path, first_artifact;
            progress=event -> push!(write_progress, event))
        @test count(event -> event.state == "STARTED", write_progress) == 1
        @test read(path) == raw
        load_progress = Any[]
        @test load_exact_invariant_artifact(
            path; progress=event -> push!(load_progress, event)).invariants == n1
        @test count(event -> event.state == "STARTED", load_progress) == 1

        construction_progress = Any[]
        constructed = construct_category_from_exact_invariant_artifact(
            path; progress=event -> push!(construction_progress, event))
        @test constructed.document == first_artifact
        @test constructed.invariants == n1
        @test constructed.category.labels == ["g0", "rho"]
        @test length(constructed.category.fusion) == 5
        @test sum(length(block) for block in
                  values(constructed.category.F); init=0) == 5
        @test count(
            event -> event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
                event.state == "STARTED",
            construction_progress) == 1
        @test count(
            event -> event.phase == "CUNTZ_INVARIANT_REPLAY" &&
                event.state == "RETURNED",
            construction_progress) == 1
        @test_throws Artifact.InvariantArtifactRejected write_exact_invariant_artifact(path, first_artifact)

        newline_path = joinpath(directory, "newline.json")
        write(newline_path, vcat(raw, UInt8('\n')))
        @test_throws Artifact.InvariantArtifactRejected load_exact_invariant_artifact(newline_path)

        duplicate_path = joinpath(directory, "duplicate.json")
        write(duplicate_path, duplicate_top_schema(raw))
        @test_throws Artifact.InvariantArtifactRejected load_exact_invariant_artifact(duplicate_path)

        target_path = joinpath(directory, "target.json")
        target_raw = write_equation_target_artifact(target_path, target)
        @test read(target_path) == target_raw
        @test length(load_equation_target_artifact(target_path).branches) == 12

        duplicate_target_path = joinpath(directory, "duplicate-target.json")
        write(
            duplicate_target_path,
            duplicate_top_schema(target_raw, Artifact.TARGET_SCHEMA))
        @test_throws Artifact.InvariantArtifactRejected load_equation_target_artifact(duplicate_target_path)
    end
end

println("cyclic_near_group_invariant_artifact_test: PASS")
