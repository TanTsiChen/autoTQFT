#!/usr/bin/env julia

using Test
import Nemo
include(joinpath(@__DIR__, "scientific_scalar_quotient_driver.jl"))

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

function check_quotient(kind)
    joint = kind == "braiding"
    profile = joint ? BRAIDING : FUSION
    phase = joint ? "JOINT" : "FUSION"
    reconstruction = joint ? "PAIR_RECONSTRUCTION" : "PROPOSAL_RECONSTRUCTION"
    Q = Nemo.QQBarField()
    labels, unit = ["0", "1"], "0"
    Nd = Dict{NTuple{3,String},Int}(
        (a, b, string(mod(parse(Int, a) + parse(Int, b), 2))) => 1
        for a in labels for b in labels)
    fkeys, rkeys = GaugeClasses._scalar_parent_key_universe(labels, unit, Nd)
    F, R = Dict(key => Q(1) for key in fkeys), Dict(key => Q(1) for key in rkeys)
    classify(members; progress=nothing) = joint ?
        GaugeClasses.classify_braided_orbits(members, fkeys, rkeys, labels, unit, Nd; progress) :
        GaugeClasses.classify_orbits(members, fkeys, labels, unit, Nd; progress)
    replay(members, claim; progress=nothing) = joint ?
        GaugeClasses.replay_braided_orbit_memberships(members, fkeys, rkeys, labels, unit, Nd,
            claim["gauge_classes"], claim["orbits"], claim["membership_witnesses"]; progress) :
        GaugeClasses.replay_orbit_memberships(members, fkeys, labels, unit, Nd,
            claim["gauge_classes"], claim["orbits"], claim["membership_witnesses"]; progress)
    members = joint ? [(F, R)] : [F]
    partition = classify(members)
    @test partition["certified"] === true
    baseline = Dict("replayed" => true, "checks" => Dict(
        (joint ? "complete_joint_key_universe" : "complete_f_key_universe") => true,
        "binding_gauge_classes" => true, "binding_edge_cardinality" => true,
        "edge_partition_exhaustive" => true, "all_memberships_exact" => true,
        "binding_orbits" => true))
    @test partition["membership_replay"] == baseline
    events, failures = Any[], Ref(0)
    @test classify(members; progress=event -> push!(events, event)) == partition
    @test classify(members; progress=_ -> begin
        failures[] += 1
        error("operational observer failure")
    end) == partition
    @test failures[] > 0
    @test Set([phase * suffix for suffix in (
        "_GAUGE_MATRIX", "_GAUGE_SIGNATURE", "_GAUGE_KERNEL", "_GAUGE_INVARIANT",
        "_ORBIT_PROPOSAL", "_ORBIT_MEMBERSHIP")]) <= Set(event.phase for event in events)
    automorphisms = filter(event -> event.phase == "RING_AUTOMORPHISM_SEARCH", events)
    @test first(automorphisms).state == "STARTED" && last(automorphisms).state == "RETURNED"
    @test all(event.total === nothing for event in automorphisms)
    for suffix in ("_GAUGE_SIGNATURE", "_ORBIT_MEMBERSHIP")
        selected = filter(event -> event.phase == phase * suffix, events)
        @test first(selected).state == "STARTED" && last(selected).state == "RETURNED"
        @test all(event.total == 1 for event in selected)
    end

    mktempdir() do root
        member_root = joinpath(root, joint ? "pairs" : "proposals")
        mkdir(member_root)
        stem = joint ? "pair-" : "proposal-"
        spec = Dict{String,Any}(
            "schema" => "spec@v3", "indexing" => "scalar@v1",
            "ring" => "scalar-quotient-z2", "cat" => "scalar-quotient-z2",
            "labels" => labels, "unit" => unit,
            "N" => Any[Any[a, b, c, m] for ((a, b, c), m) in sort!(collect(Nd))],
            "F" => Dict(join(key, "|") => Dict("rat" => [1, 1]) for key in fkeys),
            "R" => joint ? Dict(join(key, "|") => Dict("rat" => [1, 1]) for key in rkeys) : Dict(),
            "unrecognised" => Any[], "multiplicity_free" => true)
        domain = merge(spec, Dict("F" => Dict(), "R" => Dict()))
        domain_path = joinpath(root, "domain.json")
        open(io -> JSON.print(io, domain), domain_path, "w")
        first_path = joinpath(member_root, stem * "000001.json")
        open(io -> JSON.print(io, spec), first_path, "w")
        run(count; progress=nothing) = classify_quotient(
            profile, member_root, count, joint ? nothing : domain_path; progress)
        driver_events = Any[]
        full = run(1; progress=event -> push!(driver_events, event))
        @test full["outcome"] == "PROVED"
        @test full["schema"] == profile.schema && full["scope"] == profile.scope
        @test all(full[field] === false for field in profile.unrecomputed)
        @test full["quotient"] == Dict(
            "gauge_classes" => partition["classes"], "orbits" => partition["orbits"],
            "automorphisms" => partition["automorphisms"],
            "route" => joint ? "exact_joint_aut_gauge_orbits" : "exact_aut_gauge_orbits",
            "membership_witnesses" => partition["membership_witnesses"])
        for wanted in (joint ? [reconstruction] : [reconstruction, "COORDINATE_DOMAIN_RECONSTRUCTION"])
            selected = filter(event -> event.phase == wanted, driver_events)
            @test first(selected).state == "STARTED" && last(selected).state == "RETURNED"
            @test all(event.total == 1 for event in selected)
        end
        @test "EXACT_SPEC_VALUE_RECONSTRUCTION" in Set(event.phase for event in driver_events)
        @test run(1; progress=_progress_callback(profile)) == full
        @test replay(members, full["quotient"]) == baseline
        @test replay(members, full["quotient"]; progress=_ -> error("observer failed")) == baseline

        second_path = joinpath(member_root, stem * "000002.json")
        other = deepcopy(spec)
        changed_table = joint ? "R" : "F"
        other[changed_table] = Dict(join(key, "|") => Dict("rat" => [-1, 1])
                                   for key in (joint ? rkeys : fkeys))
        open(io -> JSON.print(io, other), second_path, "w")
        full_family = run(2)
        @test full_family["outcome"] == "PROVED"
        @test full_family["quotient"]["orbits"] == [[1], [2]]
        runtime_path, output_path, log_path = (joinpath(root, name) for name in (
            "runtime.json", "kernel.json", "progress.log"))
        runtime = Dict("schema" => "exact-runtime-attestation@v1",
            "attestation_id" => "focused-quotient-test",
            "observation_context" => profile.runtime_context,
            "body" => ExactRuntimeProbe.observe_julia_runtime())
        open(io -> JSON.print(io, runtime), runtime_path, "w")
        args = vcat([kind], joint ? String[] : [domain_path],
                    [member_root, "2", runtime_path, output_path])
        open(log_path, "w") do io
            redirect_stderr(io) do
                main(args)
            end
        end
        @test JSON.parsefile(output_path) == full_family
        logged = [JSON.parse(line[length("AUTOTQFT_PROGRESS ")+1:end])
            for line in eachline(log_path) if startswith(line, "AUTOTQFT_PROGRESS ")]
        @test any(row["phase"] == phase * "_ORBIT_MEMBERSHIP" for row in logged)
        @test all(row[field] === false for row in logged for field in
            ("scientific_authority", "execution_authority", "resume_authority", "standalone_authority"))
        args[end-2] = "1"
        open(log_path, "w") do io
            redirect_stderr(io) do
                main(args)
            end
        end
        @test JSON.parsefile(output_path)["outcome"] == "IMPLEMENTATION_FAILURE"
        @test occursin("\"state\":\"FAILED\"", read(log_path, String))
        push!(members, joint ? (F, Dict(key => -value for (key, value) in R)) :
                              Dict(key => -value for (key, value) in F))
        for change in (
                claim -> pop!(claim["membership_witnesses"]),
                claim -> (claim["orbits"] = [[1, 2]]),
                claim -> begin
                    edge = claim["membership_witnesses"][1]
                    edge["target_class"] = edge["target_class"] == 1 ? 2 : 1
                    edge["target"] = claim["gauge_classes"][edge["target_class"]][1]
                end)
            bad_claim = deepcopy(full_family["quotient"])
            change(bad_claim)
            @test replay(members, bad_claim)["replayed"] === false
        end
        @test_throws Verify.SpecificationInputError run(1) # no directory truncation
        empty!(other[changed_table])
        open(io -> JSON.print(io, other), second_path, "w")
        @test run(2)["outcome"] == "UNRESOLVED"
        open(io -> JSON.print(io, spec), second_path, "w")
        @test_throws Verify.SpecificationInputError run(2) # duplicate exact point
    end

    # A finite list is not globally closed merely because each point has a
    # canonical identity: a nontrivial Aut(N) image may be absent from the list.
    zlabels = ["0", "1", "2"]
    zN = Dict((a, b, string(mod(parse(Int, a) + parse(Int, b), 3))) => 1
              for a in zlabels for b in zlabels)
    zf, zr = GaugeClasses._scalar_parent_key_universe(zlabels, "0", zN)
    zF, zR = Dict(key => Q(1) for key in zf), Dict(key => Q(1) for key in zr)
    zF[first(zf)] = Q(0)
    unclosed = joint ?
        GaugeClasses.classify_braided_orbits([(zF, zR)], zf, zr, zlabels, "0", zN) :
        GaugeClasses.classify_orbits([zF], zf, zlabels, "0", zN)
    @test unclosed["certified"] === false && !isempty(unclosed["missing_images"])
    println("scalar_", kind, "_quotient_test: PASS")
end

@testset "scalar quotient complete replay and observation" begin
    check_quotient(only(ARGS))
    @test_throws ErrorException main(String[])
    @test_throws ErrorException main(["propose", "fusion", "unused", "unused", "1", "unused"])
end
