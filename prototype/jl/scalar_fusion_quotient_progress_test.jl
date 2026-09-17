#!/usr/bin/env julia

using Test
import Nemo

include(joinpath(@__DIR__, "scientific_scalar_quotient_driver.jl"))
module Proposal
    include(joinpath(@__DIR__, "scientific_scalar_quotient_candidate_driver.jl"))
end

@testset "complete support-restricted monomials agree with dense evaluation" begin
    Q = Nemo.QQBarField()
    matrix = Nemo.matrix(Nemo.ZZ, 4, 2, [1, 0, 0, 1, 1, 1, 2, -1])
    alphabet = [Q(0), Q(-2), Q(1 // 2), sqrt(Q(-1))]
    vector_cache, table_cache = Dict{Any,Any}(), Dict{Any,Any}()
    for point in Iterators.product(ntuple(_ -> alphabet, 4)...)
        values = collect(point)
        support = Int[i for i in eachindex(values) if !iszero(values[i])]
        kernel = Nemo.kernel(matrix[support, :])
        invariants = Tuple(begin
            product = Q(1)
            for (s, i) in enumerate(support)
                exponent = Int(kernel[j, s])
                exponent == 0 || (product *= values[i]^exponent)
            end
            product
        end for j in 1:Nemo.nrows(kernel))
        expected = (Tuple(!iszero(value) for value in values), invariants)
        @test GaugeClasses._value_signature(values, matrix, vector_cache) == expected
        table = Dict(i => values[i] for i in support)
        @test GaugeClasses._signature(table, 1:4, matrix, table_cache) == expected
    end
    @test GaugeClasses._value_signature(
        Nemo.QQBarFieldElem[], Nemo.zero_matrix(Nemo.ZZ, 0, 1), Dict{Any,Any}()) == ((), ())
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

    # Compare the whole mathematical result, not an opaque historical digest.
    @test baseline == Dict(
        "replayed" => true,
        "checks" => Dict(
            "complete_f_key_universe" => true,
            "binding_gauge_classes" => true,
            "binding_edge_cardinality" => true,
            "edge_partition_exhaustive" => true,
            "all_memberships_exact" => true,
            "binding_orbits" => true))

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
            "authority" => FUSION.authority,
            "quotient_ruleset" => FUSION.ruleset,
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
            "schema" => FUSION.candidate_schema,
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
        @test full["schema"] == FUSION.schema
        @test full["scope"] == FUSION.scope
        @test all(full[field] === false for field in FUSION.unrecomputed)
        @test_throws ErrorException _strict_candidate(
            BRAIDING, candidate_path)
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
            progress=_progress_callback(FUSION))
        proposed = Proposal.propose("fusion",domain_path,proposal_root,1)
        @test proposed["quotient_claim"] == merge(claim,Dict(
            "certified"=>true,"equivalence"=>FUSION.ruleset))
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

        proposed_events = Any[]
        @test Proposal.propose("fusion",domain_path,proposal_root,2;
            progress=event -> push!(proposed_events,event)) == full_family
        observer_failures = Ref(0)
        @test Proposal.propose("fusion",domain_path,proposal_root,2; progress=event -> begin
            observer_failures[] += 1
            error("failed proposal observer")
        end) == full_family
        @test observer_failures[] > 0
        @test Set(["QUOTIENT_MEMBER_RECONSTRUCTION","EXACT_SPEC_VALUE_RECONSTRUCTION",
            "FUSION_GAUGE_MATRIX","FUSION_GAUGE_KERNEL","FUSION_GAUGE_SIGNATURE",
            "FUSION_GAUGE_INVARIANT","RING_AUTOMORPHISM_SEARCH",
            "FUSION_ORBIT_PROPOSAL","FUSION_ORBIT_MEMBERSHIP"]) <=
            Set(event.phase for event in proposed_events)
        orbit_events = filter(event -> event.phase == "FUSION_ORBIT_PROPOSAL",proposed_events)
        @test first(orbit_events).state == "STARTED" && last(orbit_events).state == "RETURNED"
        @test last(orbit_events).completed == last(orbit_events).total ==
            length(full_family["quotient_claim"]["membership_witnesses"])
        output_path, log_path = joinpath(root,"proposed.json"), joinpath(root,"proposal.log")
        args = ["fusion",domain_path,proposal_root,"2",output_path]
        open(log_path,"w") do io
            redirect_stderr(io) do
                Proposal.main(args)
            end
        end
        @test JSON.parsefile(output_path) == full_family
        logged = [JSON.parse(line[length("AUTOTQFT_PROGRESS ")+1:end])
            for line in eachline(log_path) if startswith(line,"AUTOTQFT_PROGRESS ")]
        @test any(row["phase"] == "FUSION_ORBIT_PROPOSAL" for row in logged)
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

@test_throws ErrorException main(String[])
@test_throws ErrorException main(["unknown", "candidate", "pairs", "runtime", "output"])
@test_throws ErrorException main(["fusion", "candidate", "pairs", "runtime", "output"])
@test_throws ErrorException main(["braiding", "domain", "candidate", "pairs", "runtime", "output"])

println("scalar_fusion_quotient_progress_test: PASS")
