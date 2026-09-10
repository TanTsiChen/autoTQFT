#!/usr/bin/env julia

using Test
using SHA
import Nemo

include(joinpath(@__DIR__, "scientific_scalar_fusion_quotient_driver.jl"))
module Proposal
    include(joinpath(@__DIR__, "scientific_scalar_quotient_candidate_driver.jl"))
end

@testset "scalar fusion quotient progress is verdict-inert" begin
    QQBAR = Nemo.QQBarField()
    labels = ["0", "1"]
    unit = "0"
    Nd = Dict{NTuple{3,String},Int}(
        (a, b, string(mod(parse(Int, a) + parse(Int, b), 2))) => 1
        for a in labels for b in labels)
    fkeys, _rkeys = GaugeClasses._scalar_parent_key_universe(
        labels, unit, Nd)
    F = Dict(key => QQBAR(1) for key in fkeys)
    tables = [F]
    classified = GaugeClasses.classify_orbits(
        tables, fkeys, labels, unit, Nd)
    @test classified["certified"] === true

    replay(progress=nothing) = GaugeClasses.replay_orbit_memberships(
        tables, fkeys, labels, unit, Nd,
        classified["classes"], classified["orbits"],
        classified["membership_witnesses"]; progress=progress)
    baseline = replay()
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

    baseline_raw =
        ScientificExactVerifierProgress.CanonicalIdentity.canonical_bytes(
            baseline)
    # Fixed against the parent implementation before progress was introduced.
    @test bytes2hex(sha256(baseline_raw)) ==
        "f9da06562a470e2ac2026bd718f01e871f0f98a08c7488fc4285fd3ad9a1a932"
    @test length(baseline_raw) == 204

    phases = Set(event.phase for event in events)
    @test Set([
        "FUSION_GAUGE_MATRIX",
        "FUSION_GAUGE_SIGNATURE",
        "FUSION_GAUGE_KERNEL",
        "FUSION_GAUGE_INVARIANT",
        "RING_AUTOMORPHISM_SEARCH",
        "FUSION_ORBIT_MEMBERSHIP",
    ]) <= phases
    signatures = [
        event for event in events
        if event.phase == "FUSION_GAUGE_SIGNATURE"]
    @test first(signatures).state == "STARTED"
    @test last(signatures).state == "RETURNED"
    @test all(event.total == length(tables) for event in signatures)
    automorphisms = [
        event for event in events
        if event.phase == "RING_AUTOMORPHISM_SEARCH"]
    @test first(automorphisms).state == "STARTED"
    @test last(automorphisms).state == "RETURNED"
    @test all(event.total === nothing for event in automorphisms)
    memberships = [
        event for event in events
        if event.phase == "FUSION_ORBIT_MEMBERSHIP"]
    @test first(memberships).state == "STARTED"
    @test last(memberships).state == "RETURNED"
    @test all(
        event.total == length(classified["membership_witnesses"])
        for event in memberships)

    mktempdir() do root
        proposal_root = joinpath(root, "proposals")
        mkdir(proposal_root)
        nrows = Any[
            Any[a, b, c, multiplicity]
            for ((a, b, c), multiplicity) in sort!(collect(Nd))]
        common = Dict{String,Any}(
            "schema" => "spec@v3",
            "indexing" => "scalar@v1",
            "labels" => labels,
            "unit" => unit,
            "N" => nrows,
            "unrecognised" => Any[],
            "multiplicity_free" => true)
        domain = merge(common, Dict{String,Any}(
            "ring" => "scalar-fusion-quotient-progress-z2-domain",
            "cat" => "scalar-fusion-quotient-progress-z2-domain",
            "F" => Dict{String,Any}(),
            "R" => Dict{String,Any}()))
        proposal = merge(common, Dict{String,Any}(
            "ring" => "scalar-fusion-quotient-progress-z2",
            "cat" => "scalar-fusion-quotient-progress-z2",
            "F" => Dict(join(key, "|") => Dict("rat" => [1, 1])
                        for key in fkeys),
            "R" => Dict{String,Any}()))
        domain_path = joinpath(root, "domain.json")
        proposal_path = joinpath(
            proposal_root, "proposal-000001.json")
        open(domain_path, "w") do handle
            JSON.print(handle, domain)
        end
        open(proposal_path, "w") do handle
            JSON.print(handle, proposal)
        end
        claim = Dict{String,Any}(
            "gauge_classes" => classified["classes"],
            "orbits" => classified["orbits"],
            "automorphisms" => classified["automorphisms"],
            "route" => "exact_aut_gauge_orbits",
            "membership_witnesses" => classified["membership_witnesses"])
        body = Dict{String,Any}(
            "authority" => CANDIDATE_AUTHORITY,
            "quotient_ruleset" => RULESET,
            "scientific_verdict" => "NONE",
            "solution_family_exhaustion_authority" => false,
            "exact_equivalence_authority" => false,
            "global_quotient_authority" => false,
            "category_identity_authority" => false,
            "admission_authority" => false,
            "writer_authority" => false,
            "product_authority" => false,
            "proposal_bindings" => [Dict("solver_index" => 1)],
            "quotient_claim" => claim)
        candidate = Dict{String,Any}(
            "schema" => CANDIDATE_SCHEMA,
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
            domain_path, candidate_path, proposal_root;
            progress=event -> push!(driver_events, event))
        @test full["outcome"] == "PROVED"
        domain_events = [
            event for event in driver_events
            if event.phase == "COORDINATE_DOMAIN_RECONSTRUCTION"]
        @test first(domain_events).state == "STARTED"
        @test last(domain_events).state == "RETURNED"
        @test all(event.total == 1 for event in domain_events)
        proposal_events = [
            event for event in driver_events
            if event.phase == "PROPOSAL_RECONSTRUCTION"]
        @test first(proposal_events).state == "STARTED"
        @test last(proposal_events).state == "RETURNED"
        @test all(event.total == 1 for event in proposal_events)
        replay_quotient(
            domain_path, candidate_path, proposal_root;
            progress=_progress_callback())
        proposed = Proposal.propose("fusion",domain_path,proposal_root,1)
        @test proposed["quotient_claim"] == merge(claim,Dict(
            "certified"=>true,"equivalence"=>RULESET))
        @test proposed["scientific_verdict"] == "NONE"
        @test all(proposed[k] === false for k in (
            "exact_equivalence_authority","global_quotient_authority",
            "category_identity_authority","writer_authority","product_authority"))
        second_path = joinpath(proposal_root,"proposal-000002.json")
        other = deepcopy(proposal)
        other["F"] = Dict(join(key,"|")=>Dict("rat"=>[-1,1]) for key in fkeys)
        open(io->JSON.print(io,other),second_path,"w")
        full_family = Proposal.propose("fusion",domain_path,proposal_root,2)
        @test full_family["quotient_claim"]["orbits"] == [[1],[2]]
        candidate["body"]["proposal_bindings"] = [Dict("solver_index"=>i) for i in 1:2]
        candidate["body"]["quotient_claim"] = full_family["quotient_claim"]
        open(io->JSON.print(io,candidate),candidate_path,"w")
        @test replay_quotient(domain_path,candidate_path,proposal_root)["outcome"] == "PROVED"
        pop!(candidate["body"]["quotient_claim"]["membership_witnesses"])
        open(io->JSON.print(io,candidate),candidate_path,"w")
        @test replay_quotient(domain_path,candidate_path,proposal_root)["outcome"] != "PROVED"
        @test_throws Proposal.Verify.SpecificationInputError Proposal.propose("fusion",domain_path,proposal_root,1)
        empty!(other["F"])
        open(io->JSON.print(io,other),second_path,"w")
        @test Proposal.propose("fusion",domain_path,proposal_root,2)["execution_outcome"] == "UNRESOLVED"
        open(io->JSON.print(io,proposal),second_path,"w")
        @test_throws Proposal.Verify.SpecificationInputError Proposal.propose("fusion",domain_path,proposal_root,2)
    end
end

println("scalar_fusion_quotient_progress_test: PASS")
