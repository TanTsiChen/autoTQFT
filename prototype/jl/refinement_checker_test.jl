#!/usr/bin/env julia
# Exact balancing/ribbon proposal-checker tests.
#
# These tests deliberately call the in-memory refinement predicate.  They do
# not mint a child record or bypass the independent pentagon/hexagon parent
# checks required by the categorical-refinement release.
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
using Nemo
using Test
include(joinpath(@__DIR__, "test_support", "MatrixPresentationFixtures.jl"))
using .MatrixPresentationFixtures: scalar_blocks
import JSON

const Q = Verify.QQBAR

function exact_algnum(z)
    Zx, _ = polynomial_ring(ZZ, "t")
    mp = minpoly(Zx, z)
    degree(mp) == 1 && begin
        q = QQ(-coeff(mp, 0), coeff(mp, 1))
        return Dict("rat" => [
            BigInt(numerator(q)), BigInt(denominator(q))])
    end
    coeffs = [BigInt(coeff(mp, i)) for i in 0:degree(mp)]
    coeffs[end] < 0 && (coeffs = [-c for c in coeffs])
    content = foldl(gcd, (abs(c) for c in coeffs); init=BigInt(0))
    content == 1 || (coeffs = [div(c, content) for c in coeffs])
    Dict(
        "coeffs" => coeffs,
        "root_order" => Verify.Exact.EXACT_ROOT_ORDER,
        "root_index" => Verify.Exact.exact_root_index(coeffs, z))
end

function write_scalar_spec(labels, unit, Nd, Ftab)
    path = joinpath(mktempdir(), "refinement-parent.json")
    doc = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "scalar@v1",
        "ring" => "refinement-control-ring",
        "cat" => "refinement-control-parent",
        "labels" => labels,
        "unit" => unit,
        "N" => [
            Any[a, b, c, n]
            for ((a, b, c), n) in sort(
                collect(Nd); by=x -> x[1])],
        "F" => Dict(
            join(key, "|") => exact_algnum(value)
            for (key, value) in Ftab),
        "R" => Dict{String,Any}(),
        "unrecognised" => String[],
        "multiplicity_free" => true)
    open(path, "w") do io
        JSON.print(io, doc)
    end
    path
end

@testset "pivotal operators and spherical classification" begin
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
    @test verify_fusion_category(
        write_scalar_spec(labels, "1", Nd, F))[1] == :PROVED

    trivial_gamma = Dict(a => Q(1) for a in labels)
    result = verify_pivotal_refinement_v2(
        labels, "1", Nd, scalar_blocks(F, 4), trivial_gamma)
    @test result[1] == :PROVED
    @test result[3]["pivotal"] === true
    @test result[3]["spherical"] === true

    # Every Z3 character is a pivotal structure.  The order-three characters
    # are not spherical, and must not be discarded merely because the same
    # parent also has a canonical spherical child.
    zeta3 = root_of_unity(Q, 3)
    character_gamma = Dict(
        a => zeta3^exponent[a] for a in labels)
    result = verify_pivotal_refinement_v2(
        labels, "1", Nd, scalar_blocks(F, 4), character_gamma)
    @test result[1] == :PROVED
    @test result[3]["spherical"] === false

    # A non-unit-modulus duality-vertex gauge changes the two non-self-dual
    # bubbles inversely.  Fair-basis reconstruction must remove that
    # presentation choice exactly.
    u(a, b, c) =
        (a == "a" && b == "b" && c == "1") ? Q(2) : Q(1)
    gauged_F = Dict{NTuple{6,String},QQBarFieldElem}()
    for (key, value) in F
        a, b, c, d, e, f = key
        gauged_F[key] = value * u(a, b, e) * u(e, c, d) /
                        (u(b, c, f) * u(a, f, d))
    end
    gauged = verify_pivotal_refinement_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), character_gamma)
    @test gauged[1] == :PROVED
    @test gauged[3]["spherical"] === false

    bad_gamma = copy(trivial_gamma)
    bad_gamma["a"] = Q(2)
    @test verify_pivotal_refinement_v2(
        labels, "1", Nd, scalar_blocks(F, 4), bad_gamma)[1] == :DISPROVED

    missing_F = copy(F)
    delete!(missing_F, ("a", "a", "a", "1", "b", "b"))
    @test verify_pivotal_refinement_v2(
        labels, "1", Nd, scalar_blocks(missing_F, 4), trivial_gamma)[1] ==
          :INPUT_INCOMPLETE
end

@testset "Yang-Lee pivotal indicator" begin
    labels = ["1", "t"]
    Nd = Dict(
        ("1", "1", "1") => 1,
        ("1", "t", "t") => 1,
        ("t", "1", "t") => 1,
        ("t", "t", "1") => 1,
        ("t", "t", "t") => 1)

    # The non-pseudo-unitary Galois conjugate uses categorical dimension
    # d=(1-sqrt(5))/2.  Its bubble is 1/d<0, so the self-dual pivotal
    # indicator is -1 and T^t_{tt}=-1.
    categorical_d = (Q(1) - sqrt(Q(5))) / Q(2)
    inverse_d = Q(1) / categorical_d
    offdiag = sqrt(inverse_d)
    F = Dict{NTuple{6,String},QQBarFieldElem}(
        ("t", "t", "t", "1", "t", "t") => Q(1),
        ("t", "t", "t", "t", "1", "1") => inverse_d,
        ("t", "t", "t", "t", "1", "t") => offdiag,
        ("t", "t", "t", "t", "t", "1") => offdiag,
        ("t", "t", "t", "t", "t", "t") => -inverse_d)
    @test verify_fusion_category(
        write_scalar_spec(labels, "1", Nd, F))[1] == :PROVED

    gamma = Dict("1" => Q(1), "t" => Q(-1))
    result = verify_pivotal_refinement_v2(
        labels, "1", Nd, scalar_blocks(F, 4), gamma)
    @test result[1] == :PROVED
    @test result[3]["spherical"] === true
    @test result[3]["pivotal_indicators"]["t"] == -1
    @test result[3]["pivotal_operator_scalars"][("t", "t", "t")] ==
          Q(-1)

    wrong = Dict("1" => Q(1), "t" => Q(1))
    @test verify_pivotal_refinement_v2(
        labels, "1", Nd, scalar_blocks(F, 4), wrong)[1] == :DISPROVED
end

@testset "multiplicity pivotal block reconstruction" begin
    labels, unit, Nd, FM, _ = Verify.load_spec_v2(joinpath(
        @__DIR__, "..", "fixtures", "mult_control_a4.spec.json"))
    gamma = Dict(a => Q(1) for a in labels)
    result = verify_pivotal_refinement_v2(
        labels, unit, Nd, FM, gamma)
    @test result[1] == :PROVED
    @test result[3]["spherical"] === true
    @test result[3]["pivotal_indicators"]["3"] == 1
    @test result[3]["pivotal_operator_scalars"][("3", "3", "3")] ==
          Q(1)
    events = Any[]
    observed = verify_pivotal_refinement_v2(labels, unit, Nd, FM, gamma;
        progress=event -> push!(events, event))
    @test observed == result == verify_pivotal_refinement_v2(
        labels, unit, Nd, FM, gamma; progress=_ -> error("observer failed"))
    for phase in ("PIVOTAL_OPERATORS", "PIVOTAL_COORDINATES")
        selected = filter(event -> event.phase == phase, events)
        @test count(event -> event.state == "STARTED", selected) == 1
        @test last(selected).state == "RETURNED"
        @test last(selected).completed == last(selected).total == count(>(0), values(Nd))
    end
    @test any(event -> event.phase == "PIVOTAL_OPERATORS" &&
        haskey(event, :block_dimension) && event.block_dimension == 2, events)
    @test pivotal_character_system_v2(labels, unit, Nd, FM) ==
          pivotal_character_system_v2(labels, unit, Nd, FM; progress=_ -> error("observer failed"))

    # Malformed coordinates remain cheap input errors; no F reconstruction
    # starts. Invalid based-ring input must still return a typed failure.
    empty!(events)
    @test verify_pivotal_refinement_v2(labels, unit, Nd, nothing, Dict(unit => Q(1));
        progress=event -> push!(events, event))[1] == :INPUT_INVALID
    @test isempty(events)
    @test verify_pivotal_refinement_v2(labels, "absent-unit", Nd, FM, gamma)[1] != :PROVED

    # Replacing the complete apex block by diag(1,-1) makes its threefold
    # monodromy the same nonscalar involution.  It is an exact obstruction:
    # no scalar gamma can satisfy the pivotal equation on the two-dimensional
    # fusion space.  The fixture mutation is a coordinate-level negative
    # control, not a claim that the mutated F data remain a fusion parent.
    obstructed = deepcopy(FM)
    obstructed[("3", "3", "3", unit, "3", "3")] = Dict(
        (1, 1, 1, 1) => Q(1),
        (1, 1, 2, 1) => Q(0),
        (2, 1, 1, 1) => Q(0),
        (2, 1, 2, 1) => Q(-1))
    empty!(events)
    obstruction = verify_pivotal_refinement_v2(
        labels, unit, Nd, obstructed, gamma; progress=event -> push!(events, event))
    @test obstruction[1] == :DISPROVED
    @test last(events).phase == "PIVOTAL_OPERATORS"
    @test last(events).state == "FAILED"
    @test verify_pivotal_refinement_v2(labels, unit, Nd, obstructed, gamma;
        progress=_ -> error("observer failed")) == obstruction
end

@testset "canonical pseudo-unitary child regression" begin
    fixture_dir = joinpath(@__DIR__, "..", "fixtures", "fusion_category")
    for name in (
        "r6_013_toric_counterexample.json",
        "r6_026_solver_counterexample.json",
        "r7_027_solver_counterexample.json",
        "r7_038_solver_counterexample.json")
        path = joinpath(fixture_dir, name)
        parent = verify_modular(path)
        @test parent[1] == :fusion
        @test parent[3]["pseudo_unitary"] === true
        labels, unit, Nd, Ftab, _ = Verify.load_spec(path)
        gamma = Dict(a => Q(1) for a in labels)
        child = verify_pivotal_refinement_v2(
            labels, unit, Nd, scalar_blocks(Ftab, 4), gamma)
        @test child[1] == :PROVED
        @test child[3]["spherical"] === true
    end
end

@testset "scalar balancing and ribbon classification" begin
    labels = ["1", "a", "b"]
    exponent = Dict("1" => 0, "a" => 1, "b" => 2)
    label(k) = labels[mod(k, 3) + 1]
    Nd = Dict{Tuple{String,String,String},Int}()
    for a in labels, b in labels
        Nd[(a, b, label(exponent[a] + exponent[b]))] = 1
    end
    F = Dict{NTuple{6,String},QQBarFieldElem}()
    for a in labels[2:end], b in labels[2:end], c in labels[2:end]
        e = label(exponent[a] + exponent[b])
        f = label(exponent[b] + exponent[c])
        d = label(exponent[a] + exponent[b] + exponent[c])
        F[(a, b, c, d, e, f)] = Q(1)
    end

    zeta3 = root_of_unity(Q, 3)
    R = Dict{Tuple{String,String,String},QQBarFieldElem}()
    for a in labels[2:end], b in labels[2:end]
        c = label(exponent[a] + exponent[b])
        R[(a, b, c)] = zeta3^(exponent[a] * exponent[b])
    end

    # q(g)=zeta_3^(g^2) has polarization
    # q(g+h)/(q(g)q(h))=zeta_3^(2gh), the exact double braiding.
    ribbon_theta = Dict(
        a => zeta3^(exponent[a]^2) for a in labels)
    result = verify_balanced_refinement_v2(
        labels, "1", Nd, scalar_blocks(R, 2), ribbon_theta)
    @test result[1] == :PROVED
    @test result[3]["balanced"] === true
    @test result[3]["ribbon"] === true
    @test isempty(result[3]["ribbon_failure_labels"])
    lineage = verify_balanced_pivotal_lineage_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), ribbon_theta)
    @test lineage[1] == :PROVED
    @test lineage[3]["ribbon"] === true
    @test lineage[3]["induced_pivotal_spherical"] === true
    @test all(
        isone(lineage[3]["induced_pivotal_coordinates"][a])
        for a in labels)

    # Multiplying by the order-three tensor character chi(g)=zeta_3^g
    # preserves balancing, but not theta[g*]=theta[g].  This is the smallest
    # control proving that balanced non-ribbon children must be retained.
    nonribbon_theta = Dict(
        a => ribbon_theta[a] * zeta3^exponent[a]
        for a in labels)
    result = verify_balanced_refinement_v2(
        labels, "1", Nd, scalar_blocks(R, 2), nonribbon_theta)
    @test result[1] == :PROVED
    @test result[3]["balanced"] === true
    @test result[3]["ribbon"] === false
    @test Set(result[3]["ribbon_failure_labels"]) == Set(["a", "b"])
    nonribbon_lineage = verify_balanced_pivotal_lineage_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), nonribbon_theta)
    @test nonribbon_lineage[1] == :PROVED
    @test nonribbon_lineage[3]["ribbon"] === false
    @test nonribbon_lineage[3]["induced_pivotal_spherical"] === false
    @test nonribbon_lineage[3]["induced_pivotal_coordinates"]["a"] ==
          zeta3
    @test nonribbon_lineage[3]["induced_pivotal_coordinates"]["b"] ==
          zeta3^2

    bad_theta = copy(ribbon_theta)
    bad_theta["a"] = Q(1)
    @test verify_balanced_refinement_v2(
        labels, "1", Nd, scalar_blocks(R, 2), bad_theta)[1] == :DISPROVED

    missing_R = copy(R)
    delete!(missing_R, ("a", "b", "1"))
    @test verify_balanced_refinement_v2(
        labels, "1", Nd, scalar_blocks(missing_R, 2), ribbon_theta)[1] ==
          :INPUT_INCOMPLETE

    zero_theta = copy(ribbon_theta)
    zero_theta["a"] = Q(0)
    @test verify_balanced_refinement_v2(
        labels, "1", Nd, scalar_blocks(R, 2), zero_theta)[1] == :DISPROVED
end

@testset "gauge and relabelling invariance" begin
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
    theta = Dict(a => zeta3^(exponent[a]^2) for a in labels)
    baseline_lineage = verify_balanced_pivotal_lineage_v2(
        labels, "1", Nd, scalar_blocks(F, 4), scalar_blocks(R, 2), theta)
    @test baseline_lineage[1] == :PROVED

    # An arbitrary non-unit-modulus scalar vertex-basis change acts by
    # R'^{ab}_c = u_ab^c / u_ba^c R^{ab}_c.  The two factors cancel from
    # the complete double braiding.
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
    gauged = verify_balanced_refinement_v2(
        labels, "1", Nd, scalar_blocks(gauged_R, 2), theta)
    @test gauged[1] == :PROVED
    @test gauged[3]["ribbon"] === true
    gauged_lineage = verify_balanced_pivotal_lineage_v2(
        labels, "1", Nd, scalar_blocks(gauged_F, 4), scalar_blocks(gauged_R, 2), theta)
    @test gauged_lineage[1] == :PROVED
    @test gauged_lineage[3]["drinfeld_scalars"] ==
          baseline_lineage[3]["drinfeld_scalars"]
    @test gauged_lineage[3]["induced_pivotal_coordinates"] ==
          baseline_lineage[3]["induced_pivotal_coordinates"]

    rename = Dict("1" => "u", "a" => "x", "b" => "y")
    renamed_labels = [rename[a] for a in labels]
    renamed_N = Dict(
        (rename[a], rename[b], rename[c]) => n
        for ((a, b, c), n) in Nd)
    renamed_R = Dict(
        (rename[a], rename[b], rename[c]) => value
        for ((a, b, c), value) in gauged_R)
    renamed_theta = Dict(rename[a] => value for (a, value) in theta)
    renamed = verify_balanced_refinement_v2(
        renamed_labels, "u", renamed_N, scalar_blocks(renamed_R, 2), renamed_theta)
    @test renamed[1] == :PROVED
    @test renamed[3]["ribbon"] === true
end

@testset "Drinfeld convention controls" begin
    labels = ["1", "s"]
    Nd = Dict(
        ("1", "1", "1") => 1,
        ("1", "s", "s") => 1,
        ("s", "1", "s") => 1,
        ("s", "s", "1") => 1)

    # The exact semion control forces the pivotal-indicator factor in
    # u_s = p_s R^{s,s}_1.  Its nontrivial associator has p_s=-1,
    # R^{s,s}_1=i, and theta_s=i, hence u_s=-i and gamma_s=1.
    semion_F = Dict(
        ("s", "s", "s", "s", "1", "1") => Q(-1))
    imaginary_unit = root_of_unity(Q, 4)
    semion_R = Dict(("s", "s", "1") => imaginary_unit)
    semion_theta =
        Dict("1" => Q(1), "s" => imaginary_unit)
    semion = verify_balanced_pivotal_lineage_v2(
        labels, "1", Nd, scalar_blocks(semion_F, 4), scalar_blocks(semion_R, 2), semion_theta)
    @test semion[1] == :PROVED
    @test semion[3]["drinfeld_duality_factors"]["s"] == Q(-1)
    @test semion[3]["fair_unit_channel_braidings"]["s"] ==
          imaginary_unit
    @test semion[3]["drinfeld_scalars"]["s"] == -imaginary_unit
    @test semion[3]["induced_pivotal_coordinates"]["s"] == Q(1)
    @test verify_balanced_pivotal_lineage_v2(
        labels, "1", Nd, scalar_blocks(semion_F, 4), scalar_blocks(semion_R, 2), nothing)[1] ==
          :INPUT_INCOMPLETE

    # Fibonacci exercises the nontrivial fusion-dimension factor rather than
    # only d=1 pointed data.  In the fair basis d_tau F[1,1]=1, so the
    # Drinfeld scalar is R^{tau,tau}_1=theta_tau^-1.
    fibonacci_N = Dict(
        ("1", "1", "1") => 1,
        ("1", "t", "t") => 1,
        ("t", "1", "t") => 1,
        ("t", "t", "1") => 1,
        ("t", "t", "t") => 1)
    fibonacci_dimension = (Q(1) + sqrt(Q(5))) / Q(2)
    inverse_dimension = Q(1) / fibonacci_dimension
    inverse_sqrt_dimension = sqrt(inverse_dimension)
    fibonacci_F = Dict(
        ("t", "t", "t", "1", "t", "t") => Q(1),
        ("t", "t", "t", "t", "1", "1") =>
            inverse_dimension,
        ("t", "t", "t", "t", "1", "t") =>
            inverse_sqrt_dimension,
        ("t", "t", "t", "t", "t", "1") =>
            inverse_sqrt_dimension,
        ("t", "t", "t", "t", "t", "t") =>
            -inverse_dimension)
    zeta5 = root_of_unity(Q, 5)
    zeta10 = root_of_unity(Q, 10)
    fibonacci_R = Dict(
        ("t", "t", "1") => zeta5^3,
        ("t", "t", "t") => zeta10^3)
    fibonacci_theta = Dict(
        "1" => Q(1), "t" => zeta5^2)
    fibonacci = verify_balanced_pivotal_lineage_v2(
        ["1", "t"], "1", fibonacci_N, scalar_blocks(fibonacci_F, 4),
        scalar_blocks(fibonacci_R, 2), fibonacci_theta)
    @test fibonacci[1] == :PROVED
    @test fibonacci[3]["drinfeld_duality_factors"]["t"] == Q(1)
    @test fibonacci[3]["drinfeld_scalars"]["t"] == zeta5^3
    @test fibonacci[3]["induced_pivotal_coordinates"]["t"] == Q(1)
    @test fibonacci[3]["induced_pivotal_quantum_dimensions"]["t"] ==
          fibonacci_dimension

    # Symmetric Rep(Z2) has two ribbon children.  Both induced pivotal
    # structures are spherical; their opposite exact quantum dimensions must
    # remain distinct for the later child-compatible-unitarity decision.
    repz2_F = Dict(
        ("s", "s", "s", "s", "1", "1") => Q(1))
    repz2_R = Dict(("s", "s", "1") => Q(1))
    positive = verify_balanced_pivotal_lineage_v2(
        labels, "1", Nd, scalar_blocks(repz2_F, 4), scalar_blocks(repz2_R, 2),
        Dict("1" => Q(1), "s" => Q(1)))
    negative = verify_balanced_pivotal_lineage_v2(
        labels, "1", Nd, scalar_blocks(repz2_F, 4), scalar_blocks(repz2_R, 2),
        Dict("1" => Q(1), "s" => Q(-1)))
    @test positive[1] == :PROVED
    @test negative[1] == :PROVED
    @test positive[3]["ribbon"] === true
    @test negative[3]["ribbon"] === true
    @test positive[3]["induced_pivotal_spherical"] === true
    @test negative[3]["induced_pivotal_spherical"] === true
    @test positive[3]["induced_pivotal_quantum_dimensions"]["s"] ==
          Q(1)
    @test negative[3]["induced_pivotal_quantum_dimensions"]["s"] ==
          Q(-1)
end

@testset "complete multiplicity block is mandatory" begin
    labels, unit, Nd, FM, parent_RM = Verify.load_spec_v2(joinpath(
        @__DIR__, "..", "fixtures", "mult_control_a4.spec.json"))
    parent_lineage = verify_balanced_pivotal_lineage_v2(
        labels, unit, Nd, FM, parent_RM,
        Dict(a => Q(1) for a in labels))
    @test parent_lineage[1] == :PROVED
    @test parent_lineage[3]["ribbon"] === true
    @test all(
        isone(parent_lineage[3]["induced_pivotal_coordinates"][a])
        for a in labels)

    RM = Dict{
        Tuple{String,String,String},
        Dict{Tuple{Int,Int},QQBarFieldElem}}()
    for a in labels, b in labels, c in labels
        n = get(Nd, (a, b, c), 0)
        (n == 0 || a == unit || b == unit) && continue
        RM[(a, b, c)] = Dict(
            (row, col) => (row == col ? Q(1) : Q(0))
            for row in 1:n for col in 1:n)
    end
    theta = Dict(a => Q(1) for a in labels)

    # This is a coordinate-level positive control only: the refinement
    # predicate proves the double-braiding equations relative to RM, while a
    # product parent would still need a separately verified matrix hexagon.
    result = verify_balanced_refinement_v2(
        labels, unit, Nd, RM, theta)
    @test result[1] == :PROVED
    @test result[3]["ribbon"] === true

    # On the N^{3,3}_3=2 block choose an invertible unipotent R.  Its square
    # has the same trace and determinant as the identity but is not scalar:
    # checking a trace, determinant, or one diagonal entry would accept it
    # incorrectly; the complete block equation must reject it.
    nonscalar = deepcopy(RM)
    nonscalar[("3", "3", "3")] = Dict(
        (1, 1) => Q(1), (1, 2) => Q(1),
        (2, 1) => Q(0), (2, 2) => Q(1))
    @test verify_balanced_refinement_v2(
        labels, unit, Nd, nonscalar, theta)[1] == :DISPROVED

    incomplete = deepcopy(RM)
    delete!(incomplete[("3", "3", "3")], (2, 1))
    @test verify_balanced_refinement_v2(
        labels, unit, Nd, incomplete, theta)[1] ==
          :INPUT_INCOMPLETE

    contradictory_unit = deepcopy(RM)
    contradictory_unit[(unit, "3", "3")] =
        Dict((1, 1) => Q(2))
    @test verify_balanced_refinement_v2(
        labels, unit, Nd, contradictory_unit, theta)[1] ==
          :INPUT_INVALID
end

println("REFINEMENT CHECKER TESTS PASS")
