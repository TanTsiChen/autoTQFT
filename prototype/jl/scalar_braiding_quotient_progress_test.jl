#!/usr/bin/env julia

using Test
import Nemo

include(joinpath(@__DIR__, "scientific_scalar_quotient_driver.jl"))
module Proposal
    include(joinpath(@__DIR__, "scientific_scalar_quotient_candidate_driver.jl"))
end

@testset "scalar braided quotient progress is verdict-inert" begin
    QQBAR = Nemo.QQBarField()
    labels = ["0", "1"]
    unit = "0"
    Nd = Dict{NTuple{3,String},Int}(
        (a, b, string(mod(parse(Int, a) + parse(Int, b), 2))) => 1
        for a in labels for b in labels)
    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    F = Dict(key => QQBAR(1) for key in fkeys)
    R = Dict(key => QQBAR(1) for key in rkeys)
    pairs = [(F, R)]
    classified = GaugeClasses.classify_braided_orbits(
        pairs, fkeys, rkeys, labels, unit, Nd)
    @test classified["certified"] === true

    replay(progress=nothing) =
        GaugeClasses.replay_braided_orbit_memberships(
            pairs, fkeys, rkeys, labels, unit, Nd,
            classified["classes"], classified["orbits"],
            classified["membership_witnesses"]; progress=progress)

    baseline = replay()
    # Compare the whole mathematical result, not an opaque historical digest.
    @test baseline == Dict(
        "replayed" => true,
        "checks" => Dict(
            "complete_joint_key_universe" => true,
            "binding_gauge_classes" => true,
            "binding_edge_cardinality" => true,
            "edge_partition_exhaustive" => true,
            "all_memberships_exact" => true,
            "binding_orbits" => true))
    events = Any[]
    observed = replay(event -> push!(events, event))
    broken_calls = Ref(0)
    broken = replay(_event -> begin
        broken_calls[] += 1
        error("operational observer failure")
    end)
    @test baseline == observed == broken
    @test baseline["replayed"] === true
    @test broken_calls[] > 0

    phases = Set(event.phase for event in events)
    @test Set([
        "JOINT_GAUGE_MATRIX",
        "JOINT_GAUGE_SIGNATURE",
        "JOINT_GAUGE_KERNEL",
        "JOINT_GAUGE_INVARIANT",
        "RING_AUTOMORPHISM_SEARCH",
        "JOINT_ORBIT_MEMBERSHIP",
    ]) <= phases
    signature_events = [
        event for event in events
        if event.phase == "JOINT_GAUGE_SIGNATURE"]
    @test first(signature_events).state == "STARTED"
    @test last(signature_events).state == "RETURNED"
    @test all(event.total == length(pairs) for event in signature_events)
    automorphism_events = [
        event for event in events
        if event.phase == "RING_AUTOMORPHISM_SEARCH"]
    @test first(automorphism_events).state == "STARTED"
    @test last(automorphism_events).state == "RETURNED"
    @test all(event.total === nothing for event in automorphism_events)
    membership_events = [
        event for event in events
        if event.phase == "JOINT_ORBIT_MEMBERSHIP"]
    @test first(membership_events).state == "STARTED"
    @test last(membership_events).state == "RETURNED"
    @test all(
        event.total == length(classified["membership_witnesses"])
        for event in membership_events)

    mktempdir() do root
        pair_root = joinpath(root, "pairs")
        mkdir(pair_root)
        spec = Dict{String,Any}(
            "schema" => "spec@v3",
            "indexing" => "scalar@v1",
            "ring" => "scalar-braiding-quotient-progress-z2",
            "cat" => "scalar-braiding-quotient-progress-z2",
            "labels" => labels,
            "unit" => unit,
            "N" => Any[
                Any[a, b, c, multiplicity]
                for ((a, b, c), multiplicity) in sort!(collect(Nd))],
            "F" => Dict(join(key, "|") => Dict("rat" => [1, 1])
                        for key in fkeys),
            "R" => Dict(join(key, "|") => Dict("rat" => [1, 1])
                        for key in rkeys),
            "unrecognised" => Any[],
            "multiplicity_free" => true)
        pair_path = joinpath(pair_root, "pair-000001.json")
        open(pair_path, "w") do handle
            JSON.print(handle, spec)
        end
        claim = Dict{String,Any}(
            "gauge_classes" => classified["classes"],
            "orbits" => classified["orbits"],
            "automorphisms" => classified["automorphisms"],
            "route" => "exact_joint_aut_gauge_orbits",
            "membership_witnesses" => classified["membership_witnesses"])
        body = Dict{String,Any}(
            "authority" => BRAIDING.authority,
            "quotient_ruleset" => BRAIDING.ruleset,
            "scientific_verdict" => "NONE",
            "solution_family_exhaustion_authority" => false,
            "exact_equivalence_authority" => false,
            "global_quotient_authority" => false,
            "category_identity_authority" => false,
            "admission_authority" => false,
            "writer_authority" => false,
            "product_authority" => false,
            "pair_bindings" => [Dict("pair_index" => 1)],
            "quotient_claim" => claim)
        candidate = Dict{String,Any}(
            "schema" => BRAIDING.candidate_schema,
            "canonicalizer" => "autotqft-exact-json@v1",
            "digest_algorithm" => "sha256",
            "candidate_id" => "focused-progress-candidate",
            "body" => body)
        candidate_path = joinpath(root, "candidate.json")
        open(candidate_path, "w") do handle
            JSON.print(handle, candidate)
        end
        driver_events = Any[]
        full = replay_quotient(
            candidate_path, pair_root;
            progress=event -> push!(driver_events, event))
        @test full["outcome"] == "PROVED"
        @test full["schema"] == BRAIDING.schema
        @test full["scope"] == BRAIDING.scope
        @test all(full[field] === false for field in BRAIDING.unrecomputed)
        @test_throws ErrorException _strict_candidate(
            FUSION, candidate_path)
        pair_events = [
            event for event in driver_events
            if event.phase == "PAIR_RECONSTRUCTION"]
        @test first(pair_events).state == "STARTED"
        @test last(pair_events).state == "RETURNED"
        @test all(event.total == 1 for event in pair_events)
        replay_quotient(
            candidate_path, pair_root; progress=_progress_callback(BRAIDING))
        proposed = Proposal.propose("braiding",nothing,pair_root,1)
        @test proposed["quotient_claim"] == merge(claim,Dict(
            "certified"=>true,"equivalence"=>BRAIDING.ruleset,
            "gauge_action_ruleset"=>GaugeClasses.JOINT_GAUGE_RULESET))
        @test proposed["scientific_verdict"] == "NONE"
        @test all(proposed[k] === false for k in (
            "exact_equivalence_authority","global_quotient_authority",
            "category_identity_authority","writer_authority","product_authority"))
        second_path = joinpath(pair_root,"pair-000002.json")
        other = deepcopy(spec)
        other["R"] = Dict(join(key,"|")=>Dict("rat"=>[-1,1]) for key in rkeys)
        open(io->JSON.print(io,other),second_path,"w")
        full_family = Proposal.propose("braiding",nothing,pair_root,2)
        @test full_family["quotient_claim"]["orbits"] == [[1],[2]]

        proposed_events = Any[]
        @test Proposal.propose("braiding",nothing,pair_root,2;
            progress=event -> push!(proposed_events,event)) == full_family
        observer_failures = Ref(0)
        @test Proposal.propose("braiding",nothing,pair_root,2; progress=event -> begin
            observer_failures[] += 1
            error("failed proposal observer")
        end) == full_family
        @test observer_failures[] > 0
        @test Set(["QUOTIENT_MEMBER_RECONSTRUCTION","EXACT_SPEC_VALUE_RECONSTRUCTION",
            "JOINT_GAUGE_MATRIX","JOINT_GAUGE_KERNEL","JOINT_GAUGE_SIGNATURE",
            "JOINT_GAUGE_INVARIANT","RING_AUTOMORPHISM_SEARCH",
            "JOINT_ORBIT_PROPOSAL","JOINT_ORBIT_MEMBERSHIP"]) <=
            Set(event.phase for event in proposed_events)
        orbit_events = filter(event -> event.phase == "JOINT_ORBIT_PROPOSAL",proposed_events)
        @test first(orbit_events).state == "STARTED" && last(orbit_events).state == "RETURNED"
        @test last(orbit_events).completed == last(orbit_events).total ==
            length(full_family["quotient_claim"]["membership_witnesses"])
        output_path, log_path = joinpath(root,"proposed.json"), joinpath(root,"proposal.log")
        args = ["braiding",pair_root,"2",output_path]
        open(log_path,"w") do io
            redirect_stderr(io) do
                Proposal.main(args)
            end
        end
        @test JSON.parsefile(output_path) == full_family
        logged = [JSON.parse(line[length("AUTOTQFT_PROGRESS ")+1:end])
            for line in eachline(log_path) if startswith(line,"AUTOTQFT_PROGRESS ")]
        @test any(row["phase"] == "JOINT_ORBIT_PROPOSAL" for row in logged)
        @test all(row[field] === false for row in logged for field in
            ("scientific_authority","execution_authority","resume_authority","standalone_authority"))
        args[end-1] = "1" # The complete directory still contains two members.
        open(log_path,"w") do io
            redirect_stderr(io) do
                Proposal.main(args)
            end
        end
        @test JSON.parsefile(output_path)["execution_outcome"] == "IMPLEMENTATION_FAILURE"
        @test occursin("\"state\":\"FAILED\"",read(log_path,String))
        candidate["body"]["pair_bindings"] = [Dict("pair_index"=>i) for i in 1:2]
        candidate["body"]["quotient_claim"] = full_family["quotient_claim"]
        open(io->JSON.print(io,candidate),candidate_path,"w")
        @test replay_quotient(candidate_path,pair_root)["outcome"] == "PROVED"
        pop!(candidate["body"]["quotient_claim"]["membership_witnesses"])
        open(io->JSON.print(io,candidate),candidate_path,"w")
        @test replay_quotient(candidate_path,pair_root)["outcome"] != "PROVED"
        @test_throws Proposal.Verify.SpecificationInputError Proposal.propose("braiding",nothing,pair_root,1)
        empty!(other["R"])
        open(io->JSON.print(io,other),second_path,"w")
        @test Proposal.propose("braiding",nothing,pair_root,2)["execution_outcome"] == "UNRESOLVED"
        open(io->JSON.print(io,spec),second_path,"w")
        @test_throws Proposal.Verify.SpecificationInputError Proposal.propose("braiding",nothing,pair_root,2)
    end
end

@test_throws ErrorException main(String[])
@test_throws ErrorException main(["unknown", "candidate", "pairs", "runtime", "output"])
@test_throws ErrorException main(["fusion", "candidate", "pairs", "runtime", "output"])
@test_throws ErrorException main(["braiding", "domain", "candidate", "pairs", "runtime", "output"])

println("scalar_braiding_quotient_progress_test: PASS")
