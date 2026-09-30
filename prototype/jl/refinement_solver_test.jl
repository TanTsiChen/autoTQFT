#!/usr/bin/env julia
# Complete Laurent-character extraction and independent count replay for the
# proposed categorical-refinement child lane.
include(joinpath(@__DIR__, "src", "ScalarRefinements.jl"))
using .ScalarRefinements
using Nemo
using Test
include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))
using .MatrixPresentationFixtures: scalar_blocks

const V = ScalarRefinements.Verify
const Q = ScalarRefinements.SpecIO.Exact.QQb
const GaugeClasses = ScalarRefinements.GaugeClasses

function pointed_z3()
    labels = ["1", "a", "b"]
    exponent = Dict("1" => 0, "a" => 1, "b" => 2)
    label(k) = labels[mod(k, 3) + 1]
    Nd = Dict(
        (a, b, label(exponent[a] + exponent[b])) => 1
        for a in labels for b in labels)
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for a in labels[2:end], b in labels[2:end], c in labels[2:end]
        e = label(exponent[a] + exponent[b])
        f = label(exponent[b] + exponent[c])
        d = label(exponent[a] + exponent[b] + exponent[c])
        F[(a, b, c, d, e, f)] = Q(1)
    end
    zeta3 = root_of_unity(Q, 3)
    R = Dict(
        (a, b, label(exponent[a] + exponent[b])) =>
            zeta3^(exponent[a] * exponent[b])
        for a in labels[2:end] for b in labels[2:end])
    labels, Nd, F, R
end

@testset "all pivotal and balancing children of pointed Z3" begin
    labels, Nd, F, R = pointed_z3()

    pivotal_system = V.pivotal_character_system_v2(
        labels, "1", Nd, scalar_blocks(F, 4))
    @test pivotal_system[1] == :PROVED
    pivotal = complete_character_system(
        labels, pivotal_system[3]["equations"])
    @test pivotal.status == :SOLVED
    @test length(pivotal.solutions) == 3
    @test pivotal.evidence["point_count"] == 3
    pivotal_children = [
        V.verify_pivotal_refinement_v2(
            labels, "1", Nd, scalar_blocks(F, 4), gamma)
        for gamma in pivotal.solutions]
    @test all(child -> child[1] == :PROVED, pivotal_children)
    @test count(child -> child[3]["spherical"], pivotal_children) == 1

    balancing_system = V.balancing_character_system_v2(
        labels, "1", Nd, scalar_blocks(R, 2))
    @test balancing_system[1] == :PROVED
    balanced = complete_character_system(
        labels, balancing_system[3]["equations"])
    @test balanced.status == :SOLVED
    @test length(balanced.solutions) == 3
    @test balanced.evidence["point_count"] == 3
    balanced_children = [
        V.verify_balanced_refinement_v2(
            labels, "1", Nd, scalar_blocks(R, 2), theta)
        for theta in balanced.solutions]
    @test all(child -> child[1] == :PROVED, balanced_children)
    @test count(child -> child[3]["ribbon"], balanced_children) == 1

    fkeys = sort!(collect(keys(F)))
    rkeys = sort!(collect(keys(R)))
    pivotal_orbits =
        GaugeClasses.classify_fusion_refinement_orbits(
            F, fkeys, labels, "1", Nd, pivotal.solutions)
    @test pivotal_orbits["certified"] === true
    @test pivotal_orbits["ring_automorphism_count"] == 2
    @test length(
        pivotal_orbits[
            "parent_stabilizer_automorphism_indices"]) == 2
    @test length(pivotal_orbits["orbits"]) == 2
    @test sort!(length.(pivotal_orbits["orbits"])) == [1, 2]

    balanced_orbits =
        GaugeClasses.classify_braided_refinement_orbits(
            F, R, fkeys, rkeys, labels, "1", Nd,
            balanced.solutions)
    @test balanced_orbits["certified"] === true
    @test balanced_orbits["ring_automorphism_count"] == 2
    @test length(
        balanced_orbits[
            "parent_stabilizer_automorphism_indices"]) == 2
    @test length(balanced_orbits["orbits"]) == 2
    @test sort!(length.(balanced_orbits["orbits"])) == [1, 2]

    forgetful =
        GaugeClasses.classify_refinement_stabilizer_forgetful_map(
            F, R, fkeys, rkeys, labels, "1", Nd)
    @test forgetful["certified"] === true
    @test forgetful["product_authority"] === false
    @test isempty(forgetful["missing_fusion_images"])
    @test length(
        forgetful[
            "braided_stabilizer_label_actions"]) == 2
    @test length(
        forgetful[
            "fusion_stabilizer_label_actions"]) == 2
    @test forgetful[
        "forgetful_replay"]["replayed"] === true

    # A caller-selected coordinate subset is not a smaller certified parent
    # proposition.  Both the refinement quotient and the parent quotient must
    # bind the complete scalar key universe reconstructed from N.
    partial_fkeys = fkeys[1:end-1]
    @test GaugeClasses.classify_fusion_refinement_orbits(
        F, partial_fkeys, labels, "1", Nd,
        pivotal.solutions)["certified"] === false
    @test GaugeClasses.classify_refinement_stabilizer_forgetful_map(
        F, R, partial_fkeys, rkeys,
        labels, "1", Nd)["certified"] === false
    partial_rkeys = rkeys[1:end-1]
    @test GaugeClasses.classify_braided_refinement_orbits(
        F, R, fkeys, partial_rkeys,
        labels, "1", Nd,
        balanced.solutions)["certified"] === false
    @test GaugeClasses.classify_braided_orbits(
        [(F, R)], fkeys, partial_rkeys,
        labels, "1", Nd)["certified"] === false

    permuted_forgetful =
        GaugeClasses.classify_refinement_stabilizer_forgetful_map(
            F, R, reverse(fkeys), reverse(rkeys),
            labels, "1", Nd)
    @test permuted_forgetful["certified"] === true
    @test permuted_forgetful[
        "fusion_stabilizer_label_actions"] ==
          forgetful[
              "fusion_stabilizer_label_actions"]
    @test permuted_forgetful[
        "braided_stabilizer_label_actions"] ==
          forgetful[
              "braided_stabilizer_label_actions"]

    action_lineage =
        V.verify_balanced_pivotal_action_equivariance_v2(
            labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2),
            balanced.solutions,
            forgetful[
                "braided_stabilizer_label_actions"])
    @test action_lineage[1] == :PROVED
    @test action_lineage[3][
        "complete_balanced_child_count"] == 3
    @test action_lineage[3][
        "complete_induced_pivotal_child_count"] == 3
    @test length(action_lineage[3][
        "complete_action_lineage_witnesses"]) == 6
    @test action_lineage[3][
        "parent_stabilizer_verified_here"] === false
    @test action_lineage[3]["product_authority"] === false

    lineage_orbits =
        GaugeClasses.classify_refinement_lineage_orbit_map(
            F, R, fkeys, rkeys, labels, "1", Nd,
            balanced.solutions,
            action_lineage[3][
                "induced_pivotal_coordinates"],
            action_lineage[3][
                "raw_balanced_to_induced_pivotal_witnesses"])
    @test lineage_orbits["certified"] === true
    @test lineage_orbits[
        "raw_child_completeness_verified_here"] === false
    @test lineage_orbits[
        "drinfeld_coordinates_derived_here"] === false
    @test length(
        lineage_orbits[
            "orbit_lineage_witnesses"]) == 2
    @test lineage_orbits[
        "lineage_orbit_replay"]["replayed"] === true

    tampered_orbit_lineage =
        deepcopy(
            lineage_orbits[
                "orbit_lineage_witnesses"])
    tampered_orbit_lineage[1][
        "induced_pivotal_child_orbit"] =
            mod1(
                tampered_orbit_lineage[1][
                    "induced_pivotal_child_orbit"] + 1,
                length(
                    lineage_orbits[
                        "induced_pivotal_child_orbits"]))
    @test GaugeClasses.replay_refinement_lineage_orbit_map(
        F, R, fkeys, rkeys, labels, "1", Nd,
        balanced.solutions,
        action_lineage[3][
            "induced_pivotal_coordinates"],
        action_lineage[3][
            "raw_balanced_to_induced_pivotal_witnesses"],
        lineage_orbits[
            "complete_action_lineage_witnesses"],
        tampered_orbit_lineage)["replayed"] === false

    short_balanced = balanced.solutions[1:2]
    @test V.verify_balanced_pivotal_action_equivariance_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2),
        short_balanced,
        forgetful[
            "braided_stabilizer_label_actions"])[1] ==
          :DISPROVED

    tampered_forgetful_edges =
        deepcopy(
            forgetful[
                "forgetful_membership_witnesses"])
    tampered_forgetful_edges[1][
        "fusion_label_action"] =
            reverse(
                tampered_forgetful_edges[1][
                    "fusion_label_action"])
    @test GaugeClasses.replay_refinement_stabilizer_forgetful_map(
        F, R, fkeys, rkeys, labels, "1", Nd,
        forgetful["fusion_stabilizer_label_actions"],
        forgetful["braided_stabilizer_label_actions"],
        tampered_forgetful_edges)["replayed"] === false

    # The same complete commuting square must survive a non-unit-modulus
    # presentation gauge.  This checks the parent-stabilizer map and the
    # Drinfeld fair-basis reconstruction together.
    vertex_gauge(a, b, c) =
        (a == "1" || b == "1") ? Q(1) :
        (a == "a" && b == "b" && c == "1") ? Q(2) :
        Q(1)
    gauged_F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (key, value) in F
        a, b, c, d, e, f = key
        gauged_F[key] =
            value *
            vertex_gauge(a, b, e) *
            vertex_gauge(e, c, d) /
            (vertex_gauge(b, c, f) *
             vertex_gauge(a, f, d))
    end
    gauged_R = Dict(
        (a, b, c) =>
            value * vertex_gauge(a, b, c) /
            vertex_gauge(b, a, c)
        for ((a, b, c), value) in R)
    gauged_forgetful =
        GaugeClasses.classify_refinement_stabilizer_forgetful_map(
            gauged_F, gauged_R, fkeys, rkeys,
            labels, "1", Nd)
    @test gauged_forgetful["certified"] === true
    gauged_action_lineage =
        V.verify_balanced_pivotal_action_equivariance_v2(
            labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_blocks(gauged_R, 2),
            balanced.solutions,
            gauged_forgetful[
                "braided_stabilizer_label_actions"])
    @test gauged_action_lineage[1] == :PROVED
    @test gauged_action_lineage[3][
        "induced_pivotal_coordinates"] ==
          action_lineage[3][
              "induced_pivotal_coordinates"]

    tampered_edges =
        deepcopy(
            balanced_orbits["membership_witnesses"])
    tampered_edges[1]["target"] =
        mod1(tampered_edges[1]["target"] + 1,
             length(balanced.solutions))
    @test GaugeClasses.replay_braided_refinement_orbits(
        F, R, fkeys, rkeys, labels, "1", Nd,
        balanced.solutions,
        balanced_orbits[
            "parent_stabilizer_automorphism_indices"],
        balanced_orbits["orbits"],
        tampered_edges)["replayed"] === false
    missing_edge =
        balanced_orbits["membership_witnesses"][1:end-1]
    @test GaugeClasses.replay_braided_refinement_orbits(
        F, R, fkeys, rkeys, labels, "1", Nd,
        balanced.solutions,
        balanced_orbits[
            "parent_stabilizer_automorphism_indices"],
        balanced_orbits["orbits"],
        missing_edge)["replayed"] === false

    # Removing one exact point is a proved under-enumeration, not a smaller
    # "search result".
    short = pivotal.solutions[1:2]
    @test V.verify_refinement_character_solution_list(
        labels, pivotal_system[3]["equations"], short)[1] ==
          :DISPROVED
    duplicated = vcat(
        pivotal.solutions, [deepcopy(pivotal.solutions[1])])
    @test V.verify_refinement_character_solution_list(
        labels, pivotal_system[3]["equations"], duplicated)[1] ==
          :DISPROVED
end

@testset "braided stabilizer embeds properly in fusion stabilizer" begin
    labels = ["1", "x", "y", "z"]
    bits = Dict(
        "1" => (0, 0), "x" => (1, 0),
        "y" => (0, 1), "z" => (1, 1))
    label = Dict(value => key for (key, value) in bits)
    add(a, b) = label[(
        xor(bits[a][1], bits[b][1]),
        xor(bits[a][2], bits[b][2]))]
    Nd = Dict(
        (a, b, add(a, b)) => 1
        for a in labels for b in labels)
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for a in labels[2:end], b in labels[2:end],
            c in labels[2:end]
        e = add(a, b)
        f = add(b, c)
        d = add(e, c)
        F[(a, b, c, d, e, f)] = Q(1)
    end
    # The exact bicharacter (-1)^(g1 h1) distinguishes the first
    # coordinate.  All six GL(2,2) maps stabilize the trivial F parent, but
    # only the two preserving this self-braiding datum stabilize F/R.
    R = Dict(
        (a, b, add(a, b)) =>
            Q((-1)^(bits[a][1] * bits[b][1]))
        for a in labels[2:end] for b in labels[2:end])
    fkeys = sort!(collect(keys(F)))
    rkeys = sort!(collect(keys(R)))
    forgetful =
        GaugeClasses.classify_refinement_stabilizer_forgetful_map(
            F, R, fkeys, rkeys, labels, "1", Nd)
    @test forgetful["certified"] === true
    @test length(
        forgetful[
            "fusion_stabilizer_label_actions"]) == 6
    @test length(
        forgetful[
            "braided_stabilizer_label_actions"]) == 2
    @test length(
        forgetful[
            "forgetful_membership_witnesses"]) == 2

    balancing_system =
        V.balancing_character_system_v2(
            labels, "1", Nd, scalar_blocks(R, 2))
    @test balancing_system[1] == :PROVED
    balanced =
        complete_character_system(
            labels, balancing_system[3]["equations"])
    @test balanced.status == :SOLVED
    @test length(balanced.solutions) == 4
    action_lineage =
        V.verify_balanced_pivotal_action_equivariance_v2(
            labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2),
            balanced.solutions,
            forgetful[
                "braided_stabilizer_label_actions"])
    @test action_lineage[1] == :PROVED
    @test length(action_lineage[3][
        "complete_action_lineage_witnesses"]) == 8
    lineage_orbits =
        GaugeClasses.classify_refinement_lineage_orbit_map(
            F, R, fkeys, rkeys, labels, "1", Nd,
            balanced.solutions,
            action_lineage[3][
                "induced_pivotal_coordinates"],
            action_lineage[3][
                "raw_balanced_to_induced_pivotal_witnesses"])
    @test lineage_orbits["certified"] === true
    @test length(
        lineage_orbits[
            "balanced_child_orbits"]) == 3
    @test length(
        lineage_orbits[
            "induced_pivotal_child_orbits"]) == 2
    @test length(Set(
        edge["induced_pivotal_child_orbit"]
        for edge in lineage_orbits[
            "orbit_lineage_witnesses"])) == 2

    extra_fusion_action = first([
        action
        for action in
            forgetful[
                "fusion_stabilizer_label_actions"]
        if all(
            action != braided_action
            for braided_action in
                forgetful[
                    "braided_stabilizer_label_actions"])
    ])
    enlarged_braided_actions = vcat(
        forgetful["braided_stabilizer_label_actions"],
        [extra_fusion_action])
    @test GaugeClasses.replay_refinement_stabilizer_forgetful_map(
        F, R, fkeys, rkeys, labels, "1", Nd,
        forgetful["fusion_stabilizer_label_actions"],
        enlarged_braided_actions,
        forgetful[
            "forgetful_membership_witnesses"])[
                "replayed"] === false
end

@testset "Yang-Lee unique pivotal child" begin
    labels = ["1", "t"]
    Nd = Dict(
        ("1", "1", "1") => 1,
        ("1", "t", "t") => 1,
        ("t", "1", "t") => 1,
        ("t", "t", "1") => 1,
        ("t", "t", "t") => 1)
    categorical_d = (Q(1) - sqrt(Q(5))) / Q(2)
    inverse_d = Q(1) / categorical_d
    offdiag = sqrt(inverse_d)
    F = Dict{NTuple{6,String},QQBarFieldElem}(
        ("t", "t", "t", "1", "t", "t") => Q(1),
        ("t", "t", "t", "t", "1", "1") => inverse_d,
        ("t", "t", "t", "t", "1", "t") => offdiag,
        ("t", "t", "t", "t", "t", "1") => offdiag,
        ("t", "t", "t", "t", "t", "t") => -inverse_d)
    system = V.pivotal_character_system_v2(labels, "1", Nd, scalar_blocks(F, 4))
    @test system[1] == :PROVED
    solved = complete_character_system(
        labels, system[3]["equations"])
    @test solved.status == :SOLVED
    @test length(solved.solutions) == 1
    @test solved.solutions[1]["t"] == -1
    @test V.verify_pivotal_refinement_v2(
        labels, "1", Nd, scalar_blocks(F, 4), solved.solutions[1])[3]["spherical"] === true
end

@testset "parent stabilizer is smaller than ring automorphisms" begin
    labels = ["1", "x", "y", "z"]
    bits = Dict(
        "1" => (0, 0), "x" => (1, 0),
        "y" => (0, 1), "z" => (1, 1))
    label = Dict(value => key for (key, value) in bits)
    add(a, b) = label[(
        xor(bits[a][1], bits[b][1]),
        xor(bits[a][2], bits[b][2]))]
    Nd = Dict(
        (a, b, add(a, b)) => 1
        for a in labels for b in labels)

    # Pull back the normalized nontrivial Z2 three-cocycle
    # (-1)^(g1 h1 k1) along the first projection V4 -> Z2.  The V4 fusion
    # ring has six automorphisms, but only the two preserving this parent
    # cohomology class return its F table to the same gauge orbit.
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for a in labels[2:end], b in labels[2:end], c in labels[2:end]
        e = add(a, b)
        f = add(b, c)
        d = add(e, c)
        F[(a, b, c, d, e, f)] =
            isodd(bits[a][1] * bits[b][1] * bits[c][1]) ?
            Q(-1) : Q(1)
    end
    parent_path = joinpath(mktempdir(), "v4-cocycle.json")
    V.SpecIO.emit_spec(
        labels, "1", Nd, F, parent_path;
        ring = "V4", cat = "V4-cocycle-control")
    @test V.verify_fusion_category(parent_path)[1] == :PROVED

    system = V.pivotal_character_system_v2(
        labels, "1", Nd, scalar_blocks(F, 4))
    @test system[1] == :PROVED
    solved = complete_character_system(
        labels, system[3]["equations"])
    @test solved.status == :SOLVED
    @test length(solved.solutions) == 4

    quotient =
        GaugeClasses.classify_fusion_refinement_orbits(
            F, sort!(collect(keys(F))), labels, "1", Nd,
            solved.solutions)
    @test quotient["certified"] === true
    @test quotient["ring_automorphism_count"] == 6
    @test length(
        quotient[
            "parent_stabilizer_automorphism_indices"]) == 2
    @test sort!(length.(quotient["orbits"])) == [1, 1, 2]

    enlarged_stabilizer = vcat(
        quotient[
            "parent_stabilizer_automorphism_indices"],
        first(setdiff(
            1:quotient["ring_automorphism_count"],
            quotient[
                "parent_stabilizer_automorphism_indices"])))
    @test GaugeClasses.replay_fusion_refinement_orbits(
        F, sort!(collect(keys(F))), labels, "1", Nd,
        solved.solutions, enlarged_stabilizer,
        quotient["orbits"],
        quotient["membership_witnesses"])["replayed"] === false
end

@testset "genuine multiplicity pivotal character count" begin
    labels, unit, Nd, FM, _ = V.load_spec_v2(joinpath(
        @__DIR__, "..", "fixtures", "mult_control_a4.spec.json"))
    system = V.pivotal_character_system_v2(
        labels, unit, Nd, FM)
    @test system[1] == :PROVED
    solved = complete_character_system(
        labels, system[3]["equations"])
    @test solved.status == :SOLVED
    @test length(solved.solutions) == 1
    @test V.verify_pivotal_refinement_v2(
        labels, unit, Nd, FM, only(solved.solutions))[1] ==
          :PROVED
end

@testset "empty and positive-dimensional semantics" begin
    inconsistent = [
        (row = Dict("u" => 1), constant = Q(1),
         channel = ("u", "u", "u")),
        (row = Dict("u" => 1), constant = Q(-1),
         channel = ("u", "u", "u"))]
    empty_result = complete_character_system(
        ["u"], inconsistent)
    @test empty_result.status == :EMPTY
    @test isempty(empty_result.solutions)
    @test empty_result.evidence["replay"][1] == :PROVED

    positive_dimensional = [
        (row = Dict("x" => 1), constant = Q(1),
         channel = ("x", "x", "x"))]
    unresolved = complete_character_system(
        ["x", "y"], positive_dimensional)
    @test unresolved.status == :UNRESOLVED
    @test unresolved.evidence["dimension"] == 1
    @test V.verify_refinement_character_solution_list(
        ["x", "y"], positive_dimensional, Any[])[1] ==
          :UNRESOLVED
end

@testset "shared exact character consumer and observation" begin
    @test !isdefined(ScalarRefinements, :Solve)
    labels = ["x$i" for i in 1:12]
    equations = [(row=Dict(labels[i]=>1, labels[i+1]=>-1), constant=Q(2)) for i in 1:11]
    push!(equations, (row=Dict(labels[end]=>3), constant=Q(1)))
    events = String[]
    result = complete_character_system(labels, equations;
        progress=(event, _args...; _details...)->push!(events, event))
    @test result.status == :SOLVED && result.evidence["point_count"] == 3
    @test all(point[labels[i]] == Q(2)^(12-i)*point[labels[end]]
              for point in result.solutions for i in 1:12)
    @test Set(point[labels[end]] for point in result.solutions) ==
        Set(root_of_unity(Q,3)^i for i in 0:2)
    @test all(event in events for event in ("character_smith_start", "character_smith_returned",
        "character_roots_progress", "character_points_progress", "character_verification_returned"))
    @test complete_character_system(labels, equations;
        progress=(_args...; _details...)->error("broken observer")) == result
    negative_power = complete_character_system(["x"], [(row=Dict("x"=>-2), constant=Q(4))])
    @test Set(p["x"] for p in negative_power.solutions) == Set([Q(1//2), Q(-1//2)])
    @test complete_character_system(["x"], [(row=Dict{String,Int}(), constant=Q(-1))]).status == :EMPTY
    for (names, rows) in ((["x"], NamedTuple[]), (["x","x"], equations),
                          (["x"], [(row=Dict("x"=>1), constant=Q(0))]))
        @test complete_character_system(names, rows).status == :INPUT_INVALID
    end
    too_large = complete_character_system(["x"],
        [(row=Dict("x"=>BigInt(typemax(Int))+1), constant=Q(1))])
    @test too_large.status == :UNRESOLVED && isempty(too_large.solutions)
    # Small diagonal root lists, but a complete point set cannot be indexed.
    many = ["x$i" for i in 1:64]
    too_many = complete_character_system(many, [(row=Dict(x=>2), constant=Q(1)) for x in many])
    @test too_many.status == :UNRESOLVED && isempty(too_many.solutions)
    @test too_many.evidence["point_count"] == big(2)^64
    @test_throws ArgumentError ScalarRefinements.ExactIdeals.solve_character_system(
        Nemo.zero_matrix(Nemo.ZZ,1,1), Nemo.QQBarFieldElem[])
end

println("REFINEMENT SOLVER TESTS PASS")
