#!/usr/bin/env julia
# Exact compatible-unitary metric proposal-checker tests.
#
# These tests verify supplied positive Gram witnesses relative to exact F/R
# data.  They do not mint product children, replace parent pentagon/hexagon
# proofs, or infer non-unitarizability from a rejected candidate metric.
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
using Nemo
using Test
include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))
using .MatrixPresentationFixtures: gauge_tables, scalar_blocks, scalar_grams

const Q = Verify.QQBAR

@testset "pointed braided witness and non-unitary gauge" begin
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
    G = Dict(key => Q(1) for key in keys(Nd))

    base = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_grams(G); RM = scalar_blocks(R, 2))
    @test base[1] == :PROVED
    @test base[3]["compatible_unitarity"] === true
    @test base[3]["braiding_isometry_checked"] === true
    @test base[3]["negative_scope"] == "candidate_witness_only"
    events = Any[]
    observed = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_grams(G); RM = scalar_blocks(R, 2), progress=event -> push!(events, event))
    broken = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_grams(G); RM = scalar_blocks(R, 2), progress=_ -> error("observer failed"))
    result_bytes(result) = Verify.SpecIO.canonical_json(
        [String(result[1]), result[2], result[3]])
    @test result_bytes(observed) == result_bytes(base) == result_bytes(broken)
    for (phase, total) in (("UNITARY_METRIC_POSITIVITY", 9),
                           ("UNITARY_ASSOCIATOR_ISOMETRY", 27),
                           ("UNITARY_BRAIDING_ISOMETRY", 9))
        selected = filter(event -> event.phase == phase, events)
        @test first(selected).state == "STARTED"
        @test first(selected).completed == 0
        @test last(selected).state == "RETURNED"
        @test last(selected).completed == last(selected).total == total
        @test all(event -> !event.scientific_authority && !event.resume_authority, selected)
    end
    @test any(event -> event.orientation == "exact-row-isometry", events)

    # Complete inputs with a bad zero entry must fail the fast path. Missing
    # entries are not implicit zeros, and failed observation cannot admit them.
    bad_F = copy(F)
    bad_F[first(sort!(collect(keys(F))))] = Q(0)
    empty!(events)
    rejected = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(bad_F, 4), scalar_grams(G); progress=event -> push!(events, event))
    @test rejected[1] == :DISPROVED
    @test occursin("F_isometry", rejected[2])
    @test last(events).state == "FAILED"
    @test last(events).phase == "UNITARY_ASSOCIATOR_ISOMETRY"
    delete!(bad_F, first(sort!(collect(keys(F)))))
    missing_F = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(bad_F, 4), scalar_grams(G); progress=_ -> error("observer failed"))
    @test missing_F[1] == :INPUT_INCOMPLETE
    canonical_theta = Dict(
        a => zeta3^(exponent[a]^2) for a in labels)
    unitary_child = verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), scalar_grams(G), canonical_theta)
    @test unitary_child[1] == :PROVED
    @test unitary_child[3]["child_compatible_unitarity"] == "PROVED"
    @test unitary_child[3]["unitary_ribbon_compatibility"] === true
    @test unitary_child[3]["product_authority"] === false
    modular_events = Any[]
    modular = verify_unitary_modular_witness_v2(
        labels, "1", Nd, scalar_blocks(F,4), scalar_blocks(R,2), scalar_grams(G), canonical_theta;
        progress=event -> push!(modular_events,event))
    @test modular[1] == :PROVED
    data = modular[3]
    @test data["duals"] == ["1", "b", "a"]
    @test data["closed_surface_dimensions"] == Q.([1,3,9,27])
    @test data["chiral_central_charge_mod_8"] == 2
    @test data["transparent_simple_objects"] == ["1"]
    @test data["normalized_S"] == [[zeta3^(exponent[a]*exponent[b])/sqrt(Q(3)) for b in labels] for a in labels]
    # Independent literal quartic Verlinde contraction checks all N entries.
    S = data["normalized_S"]
    for i in 1:3, j in 1:3, k in 1:3
        @test sum(S[i][l]*S[j][l]*conj(S[k][l])/S[1][l] for l in 1:3) ==
              get(Nd,(labels[i],labels[j],labels[k]),0)
    end
    @test count(e -> e.phase=="UNITARY_METRIC_POSITIVITY" && e.state=="STARTED", modular_events) == 1
    verlinde = filter(e -> e.phase=="UNITARY_MODULAR_VERLINDE", modular_events)
    @test last(verlinde).completed == last(verlinde).total == 27
    @test verify_unitary_modular_witness_v2(
        labels,"1",Nd,scalar_blocks(F,4),scalar_blocks(R,2),scalar_grams(G),canonical_theta;
        progress=_ -> error("broken observer")) == modular
    empty!(events)
    observed_child = verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), scalar_grams(G),
        canonical_theta; progress=event -> push!(events, event))
    failed_child = verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), scalar_grams(G),
        canonical_theta; progress=_ -> error("observer failed"))
    @test observed_child == unitary_child == failed_child
    for (phase, total) in (("PIVOTAL_DUALITY_BUBBLES", 3),
                           ("PIVOTAL_FUSION_DIMENSIONS", 3),
                           ("PIVOTAL_OPERATORS", 9),
                           ("BALANCED_MONODROMY", 9),
                           ("DRINFELD_SCALARS", 3),
                           ("PIVOTAL_COORDINATES", 9),
                           ("UNITARY_METRIC_POSITIVITY", 9),
                           ("UNITARY_ASSOCIATOR_ISOMETRY", 27),
                           ("UNITARY_BRAIDING_ISOMETRY", 9))
        selected = filter(event -> event.phase == phase, events)
        # In particular, Drinfeld lineage must not reconstruct every pivotal
        # block again merely to test the induced scalar coordinates.
        @test count(event -> event.state == "STARTED", selected) == 1
        @test first(selected).completed == 0
        @test last(selected).state == "RETURNED"
        @test last(selected).completed == last(selected).total == total
        @test all(event -> !event.scientific_authority && !event.resume_authority, selected)
    end
    empty!(events)
    dense_N = Dict((a,b,c) => get(Nd, (a,b,c), 0)
        for a in labels for b in labels for c in labels)
    @test verify_unitary_ribbon_child_v2(
        labels, "1", dense_N, scalar_blocks(F, 4), scalar_blocks(R, 2), scalar_grams(G),
        canonical_theta; progress=event -> push!(events, event)) == unitary_child
    @test all(event -> event.total == 9, filter(
        event -> event.phase in ("PIVOTAL_OPERATORS", "PIVOTAL_COORDINATES", "BALANCED_MONODROMY"), events))

    wrong_twist = merge(canonical_theta, Dict("a" => Q(2)))
    empty!(events)
    rejected_twist = verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), scalar_grams(G),
        wrong_twist; progress=event -> push!(events, event))
    @test rejected_twist[1] == :DISPROVED
    @test last(events).phase == "BALANCED_MONODROMY"
    @test last(events).state == "FAILED"
    @test last(events).completed < last(events).total
    @test verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), scalar_grams(G),
        wrong_twist; progress=_ -> error("observer failed")) == rejected_twist

    # The full nonzero vertex gauge is larger than the unitary gauge.  Under
    # F' = u_L F u_R^-1, the same abstract metric has coordinate matrix
    # G' = u^-dagger G u^-1.  This exact non-unit-modulus control locks the F,
    # R, and Gram orientations simultaneously.
    vertex_gauge(a, b, c) =
        (a == "1" || b == "1") ? Q(1) :
        (a == "a" && b == "b" && c == "1") ? Q(2) :
        Q(1)
    gauged_F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (key, value) in F
        a, b, c, d, e, f = key
        gauged_F[key] =
            value *
            vertex_gauge(a, b, e) * vertex_gauge(e, c, d) /
            (vertex_gauge(b, c, f) * vertex_gauge(a, f, d))
    end
    gauged_R = Dict(
        (a, b, c) =>
            value * vertex_gauge(a, b, c) /
            vertex_gauge(b, a, c)
        for ((a, b, c), value) in R)
    gauged_G = Dict(
        (a, b, c) =>
            Q(1) /
            (conj(vertex_gauge(a, b, c)) *
             vertex_gauge(a, b, c))
        for (a, b, c) in keys(Nd))
    gauged = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_grams(gauged_G);
        RM = scalar_blocks(gauged_R, 2))
    @test gauged[1] == :PROVED
    gauged_child = verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_blocks(gauged_R, 2), scalar_grams(gauged_G),
        canonical_theta)
    @test gauged_child[1] == :PROVED
    @test gauged_child[3]["induced_pivotal_coordinates"] ==
          unitary_child[3]["induced_pivotal_coordinates"]
    @test verify_unitary_modular_witness_v2(labels,"1",Nd,scalar_blocks(gauged_F,4),
        scalar_blocks(gauged_R,2),scalar_grams(gauged_G),canonical_theta) == modular

    fusion_only = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_grams(gauged_G))
    @test fusion_only[1] == :PROVED
    @test fusion_only[3]["braiding_isometry_checked"] === false

    indefinite = copy(gauged_G)
    indefinite[("a", "b", "1")] = Q(-1)
    @test verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_grams(indefinite);
        RM = scalar_blocks(gauged_R, 2))[1] == :DISPROVED

    incompatible_metric = copy(gauged_G)
    incompatible_metric[("a", "b", "1")] = Q(1) / 5
    bad_metric = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_grams(incompatible_metric);
        RM = scalar_blocks(gauged_R, 2))
    @test bad_metric[1] == :DISPROVED
    @test occursin("isometry", bad_metric[2])
    unresolved_child = verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_blocks(gauged_R, 2),
        scalar_grams(incompatible_metric), canonical_theta;
        progress=event -> push!(events, event))
    @test unresolved_child[1] == :UNRESOLVED
    @test unresolved_child[3]["negative_scope"] ==
          "rejected_candidate_metric_only"
    @test last(events).phase == "UNITARY_ASSOCIATOR_ISOMETRY"
    @test last(events).state == "FAILED"

    incompatible_R = copy(gauged_R)
    incompatible_R[("a", "b", "1")] *= Q(2)
    bad_braiding = verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_grams(gauged_G);
        RM = scalar_blocks(incompatible_R, 2))
    @test bad_braiding[1] == :DISPROVED
    @test occursin("R_isometry", bad_braiding[2])

    incomplete = copy(gauged_G)
    delete!(incomplete, ("a", "b", "1"))
    @test verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_grams(incomplete))[1] ==
          :INPUT_INCOMPLETE

    unsupported = copy(gauged_G)
    unsupported[("a", "a", "1")] = Q(1)
    @test verify_compatible_unitary_witness_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_grams(unsupported))[1] ==
          :INPUT_INVALID
end

@testset "Rep(Z2) child-specific unitary ribbon separation" begin
    labels = ["1", "s"]
    Nd = Dict(
        ("1", "1", "1") => 1,
        ("1", "s", "s") => 1,
        ("s", "1", "s") => 1,
        ("s", "s", "1") => 1)
    F = Dict(
        ("s", "s", "s", "s", "1", "1") => Q(1))
    R = Dict(("s", "s", "1") => Q(1))
    G = Dict(key => Q(1) for key in keys(Nd))

    positive = verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), scalar_grams(G),
        Dict("1" => Q(1), "s" => Q(1)))
    negative = verify_unitary_ribbon_child_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), scalar_grams(G),
        Dict("1" => Q(1), "s" => Q(-1)))
    @test positive[1] == :PROVED
    @test positive[3]["unitary_ribbon_compatibility"] === true
    @test negative[1] == :DISPROVED
    @test negative[3]["obstruction"] ==
          "exact_nonpositive_ribbon_quantum_dimension"
    @test negative[3]["nonpositive_dimension_labels"] == ["s"]

    # Quantifier-semantics control: Galindo's necessary positivity statement
    # excludes an exact nonreal dimension just as decisively as a nonpositive
    # real one.  The parent thunk must not be needed for this child-level
    # obstruction.
    nonreal = Verify._classify_unitary_ribbon_child(
        (
            :PROVED, "synthetic exact-dimension branch control",
            Dict{String,Any}(
                "ribbon" => true,
                "induced_pivotal_quantum_dimensions" => Dict(
                    "1" => Q(1), "s" => root_of_unity(Q, 3)))),
        () -> error("nonreal child obstruction evaluated parent metric"))
    @test nonreal[1] == :DISPROVED
    @test nonreal[3]["obstruction"] ==
          "exact_nonreal_ribbon_quantum_dimension"
    @test nonreal[3]["nonreal_dimension_labels"] == ["s"]
end

@testset "genuine multiplicity Rep(A4) metric" begin
    labels, unit, Nd, FM, RM = Verify.load_spec_v2(joinpath(
        @__DIR__, "..", "fixtures", "mult_control_a4.spec.json"))
    dimensions = Dict(
        "1" => 1, "1p" => 1, "1pp" => 1, "3" => 3)
    GM = Dict{Tuple{String,String,String},MatElem}()
    for a in labels, b in labels, c in labels
        n = get(Nd, (a, b, c), 0)
        n == 0 && continue
        # The A4 construction Hilbert-Schmidt-normalizes non-unit intertwiners.
        # Multiplication by sqrt(dim(c)) makes them coisometries, so their
        # exact coordinate Gram is dim(c) I.  Canonical unit intertwiners are
        # already scale-one identities.
        scale = (a == unit || b == unit) ? Q(1) : Q(dimensions[c])
        GM[(a, b, c)] = scale * identity_matrix(Q, n)
    end
    result = verify_compatible_unitary_witness_v2(
        labels, unit, Nd, FM, GM; RM = RM)
    @test result[1] == :PROVED
    @test result[3]["associator_blocks_checked"] > 0
    @test result[3]["braiding_blocks_checked"] > 0
    @test size(GM[("3", "3", "3")]) == (2, 2)
    child = verify_unitary_ribbon_child_v2(
        labels, unit, Nd, FM, RM, GM,
        Dict(a => Q(1) for a in labels))
    @test child[1] == :PROVED
    @test child[3]["unitary_ribbon_compatibility"] === true

    # A genuine nonabelian, non-unitary GL(2) presentation change.  This locks
    # the order of both tensor factors and all inverse/dagger placements:
    #
    #   F' = U_L F U_R^-1,
    #   G' = U^-dagger G U^-1.
    gauge = Dict(
        key => identity_matrix(Q, get(Nd, key, 0))
        for key in keys(GM))
    gauge[("3", "3", "3")] =
        matrix(Q, [Q(2) Q(1); Q(0) Q(1)])
    gauged_GM = Dict{Tuple{String,String,String},MatElem}()
    for (key, metric) in GM
        Uinv = inv(gauge[key])
        gauged_GM[key] =
            transpose(map_entries(conj, Uinv)) * metric * Uinv
    end

    gauged_FM, gauged_RM = gauge_tables(labels, unit, Nd, FM, RM, gauge)
    nonabelian_gauge = verify_compatible_unitary_witness_v2(
        labels, unit, Nd, gauged_FM, gauged_GM;
        RM = gauged_RM)
    @test nonabelian_gauge[1] == :PROVED
    gauged_child = verify_unitary_ribbon_child_v2(
        labels, unit, Nd, gauged_FM, gauged_RM, gauged_GM,
        Dict(a => Q(1) for a in labels))
    @test gauged_child[1] == :PROVED

    nonhermitian = deepcopy(GM)
    nonhermitian[("3", "3", "3")] =
        matrix(Q, [Q(3) Q(1); Q(0) Q(3)])
    @test verify_compatible_unitary_witness_v2(
        labels, unit, Nd, FM, nonhermitian)[1] ==
          :DISPROVED

    indefinite = deepcopy(GM)
    indefinite[("3", "3", "3")] =
        matrix(Q, [Q(1) Q(2); Q(2) Q(1)])
    @test verify_compatible_unitary_witness_v2(
        labels, unit, Nd, FM, indefinite)[1] ==
          :DISPROVED

    incompatible = deepcopy(GM)
    incompatible[("3", "3", "3")][1, 1] = Q(4)
    bad = verify_compatible_unitary_witness_v2(
        labels, unit, Nd, FM, incompatible; RM = RM)
    @test bad[1] == :DISPROVED
    @test occursin("F_isometry", bad[2])

    incompatible_R = deepcopy(RM)
    incompatible_R[("3", "3", "3")][(1, 1)] = Q(1)
    events = Any[]
    bad_R = verify_compatible_unitary_witness_v2(
        labels, unit, Nd, FM, GM; RM = incompatible_R,
        progress=event -> push!(events, event))
    @test bad_R[1] == :DISPROVED
    @test occursin("R_isometry", bad_R[2])
    @test last(events).state == "FAILED"
    @test last(events).phase == "UNITARY_BRAIDING_ISOMETRY"

    incomplete = deepcopy(GM)
    delete!(incomplete, ("3", "3", "3"))
    empty!(events)
    @test verify_compatible_unitary_witness_v2(
        labels, unit, Nd, FM, incomplete;
        progress=event -> push!(events, event))[1] ==
          :INPUT_INCOMPLETE
    @test last(events).state == "FAILED"
    @test last(events).phase == "UNITARY_METRIC_POSITIVITY"
    @test last(events).completed + 1 == last(events).total
end

@testset "complete Cuntz identity metric" begin
    include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
    category = CyclicNearGroupCuntzCategory.construct_z3_plus_3_category()
    G = Dict(key => identity_matrix(Q, n) for (key, n) in category.fusion)
    events = Any[]
    observed = verify_compatible_unitary_witness_v2(
        category.labels, category.unit, category.fusion, category.F, G;
        progress=event -> push!(events, event))
    @test observed[1] == :PROVED
    @test any(event -> event.phase == "UNITARY_METRIC_POSITIVITY" &&
        event.state == "RETURNED" && event.completed == event.total > 0, events)
    @test last(events).phase == "UNITARY_ASSOCIATOR_ISOMETRY"
    @test last(events).completed == last(events).total == observed[3]["associator_blocks_checked"]
    @test verify_compatible_unitary_witness_v2(
        category.labels, category.unit, category.fusion, category.F, G;
        progress=_ -> error("observer failed")) == observed
end

println("COMPATIBLE-UNITARY WITNESS TESTS PASS")
