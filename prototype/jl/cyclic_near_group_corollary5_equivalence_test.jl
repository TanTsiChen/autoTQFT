#!/usr/bin/env julia

using Test

include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify: SpecIO, CoefficientFields
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCorollary5Equivalence.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantArtifact
using .CyclicNearGroupCorollary5Equivalence

const Cuntz = CyclicNearGroupCuntzCategory
const Artifact = CyclicNearGroupInvariantArtifact
const C5 = CyclicNearGroupCorollary5Equivalence

function artifact(invariants, pairing_parameter, name)
    Artifact.build_exact_invariant_artifact(
        invariants;
        pairing_parameter=pairing_parameter,
        ansatz_key=name,
        producer_kind="deterministic_constructor",
        producer_ruleset="corollary5-equivalence-control@v1")
end

function automorphism_pullback(invariants, multiplier, name)
    order = invariants.order
    image = [mod(multiplier * x, order) for x in 0:(order - 1)]
    (
        order=order,
        multiplicity=invariants.multiplicity,
        delta=invariants.delta,
        pairing=Cuntz.Exact[
            invariants.pairing[image[x + 1] + 1, image[y + 1] + 1]
            for x in 0:(order - 1), y in 0:(order - 1)],
        a=Cuntz.Exact[
            invariants.a[image[x + 1] + 1] for x in 0:(order - 1)],
        b=Cuntz.Exact[
            invariants.b[image[x + 1] + 1] for x in 0:(order - 1)],
        c=invariants.c,
        source_branch=name,
    )
end

@testset "cyclic near-group Corollary-5 exact equivalence" begin
    primary = Cuntz.z3_plus_3_invariants()
    conjugate = Cuntz.z3_plus_3_invariants(conjugate_system=true)
    primary_artifact = artifact(primary, 1, "z3-corollary5-primary")
    pulled = automorphism_pullback(primary, 2, "z3-corollary5-pullback")
    pulled_artifact = artifact(pulled, 1, "z3-corollary5-pullback")
    conjugate_artifact = artifact(
        conjugate, 2, "z3-corollary5-conjugate")

    equivalent = C5.matching_source_automorphisms(
        primary_artifact, pulled_artifact)
    @test equivalent == [2]
    @test C5.matching_source_automorphisms(
        pulled_artifact, primary_artifact) == equivalent
    @test C5.matching_source_automorphisms(
        primary_artifact, primary_artifact) == [1]

    orbit = C5.canonical_exact_invariant_orbit(primary_artifact)
    @test C5.canonical_exact_invariant_orbit(pulled_artifact) == orbit
    @test orbit.automorphism_denominator == orbit.orbit_size == 2
    renamed_artifact = artifact(primary, 1, "another-proposal-origin")
    @test C5.canonical_exact_invariant_orbit(renamed_artifact) == orbit
    @test C5.matching_source_automorphisms(primary_artifact, renamed_artifact) == [1]
    @test C5.canonical_exact_invariant_orbit(primary_artifact;
        progress=_event -> error("deliberate observer failure")) == orbit
    for document in (primary_artifact, pulled_artifact, conjugate_artifact)
        events = Any[]
        @test C5.canonical_exact_invariant_orbit(document;
            coefficient_arithmetic=:relative_field,
            progress=e -> push!(events, e)) == C5.canonical_exact_invariant_orbit(document)
        @test count(e -> e.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS" &&
            e.state == "RETURNED" && e.completed == e.total == 19, events) == 1
    end
    @test C5.canonical_exact_invariant_orbit(primary_artifact;
        coefficient_arithmetic=:relative_field,
        progress=_event -> error("deliberate observer failure")) == orbit
    @test_throws ErrorException C5.canonical_exact_invariant_orbit(
        primary_artifact; coefficient_arithmetic=:unsupported)

    distinct = C5.matching_source_automorphisms(
        primary_artifact, conjugate_artifact)
    @test isempty(distinct)
    @test primary.c != conjugate.c
    @test C5.canonical_exact_invariant_orbit(conjugate_artifact).canonical_tuple !=
        orbit.canonical_tuple

    for (first, second) in ((primary_artifact, pulled_artifact),
            (primary_artifact, primary_artifact), (primary_artifact, conjugate_artifact))
        direct = C5.matching_source_automorphisms(first, second)
        @test !isempty(direct) == (C5.canonical_exact_invariant_orbit(first).canonical_tuple ==
            C5.canonical_exact_invariant_orbit(second).canonical_tuple)
        @test C5.matching_source_automorphisms(first, second;
            coefficient_arithmetic=:relative_field,
            progress=_event -> error("deliberate observer failure")) == direct
    end
    @test_throws ErrorException C5.matching_source_automorphisms(
        primary_artifact, pulled_artifact; coefficient_arithmetic=:unsupported)

    malformed = deepcopy(primary_artifact)
    malformed["body"]["b"][2] = malformed["body"]["b"][1]
    @test_throws Artifact.InvariantArtifactRejected C5.matching_source_automorphisms(
        malformed, pulled_artifact)
    @test_throws Artifact.InvariantArtifactRejected C5.canonical_exact_invariant_orbit(
        malformed)
    @test_throws Artifact.InvariantArtifactRejected C5.canonical_exact_invariant_orbit(
        malformed; coefficient_arithmetic=:relative_field)
    # This input has a freshly matching source ID but fails the mathematics.
    # Removing a pair envelope must not weaken the complete source predicates.
    wrong_b = copy(primary.b)
    wrong_b[2] += 1
    invalid_source = Artifact.encode_exact_invariant_artifact(
        merge(primary, (b=wrong_b,)); pairing_parameter=1,
        ansatz_key="invalid-source", producer_kind="deterministic_constructor",
        producer_ruleset="corollary5-equivalence-control@v1")
    for arithmetic in (:qqbar, :relative_field)
        @test_throws Artifact.InvariantArtifactRejected C5.matching_source_automorphisms(
            invalid_source, primary_artifact; coefficient_arithmetic=arithmetic)
    end

    Q = Cuntz.Q
    delta = (Q(1) + sqrt(Q(5))) / 2
    trivial = (order=1, multiplicity=1, delta=delta,
        pairing=reshape([Q(1)], 1, 1), a=[Q(1)], b=[-inv(delta)],
        c=Q(1), source_branch="trivial-group-control")
    trivial_first = artifact(trivial, 0, "trivial-first-origin")
    trivial_second = artifact(trivial, 0, "trivial-second-origin")
    @test C5.matching_source_automorphisms(trivial_first, trivial_second) == [0]
    @test C5.matching_source_automorphisms(trivial_first, trivial_first) == [0]
    trivial_orbit = C5.canonical_exact_invariant_orbit(trivial_first)
    @test trivial_orbit.automorphism_denominator == trivial_orbit.orbit_size == 1
    @test trivial_orbit.canonical_tuple["pairing_parameter"] == 0
    @test C5.canonical_exact_invariant_orbit(trivial_second) == trivial_orbit

    @test_throws ArgumentError C5.matching_source_automorphisms(primary_artifact, trivial_first)
    # The ordinary Python owner covers finite abelian groups. This independent
    # cyclic control must not silently enumerate only cyclic multipliers for V4.
    i, r = sqrt(Q(-1)), sqrt(Q(2))
    coordinates = vec(collect(Iterators.product(0:1, 0:1)))
    v4 = (order=4, multiplicity=4, group_orders=(2,2), delta=2+2r,
        pairing=[Q(-1)^sum(x.*y) for x in coordinates, y in coordinates],
        a=[i^(-x[1]^2-x[2]^2+2x[2]) for x in coordinates],
        b=[-inv(2+2r), (-1-i)/(2r), (-1+i)/(2r), Q(1)/2],
        c=Q(1), source_branch="noncyclic-domain-control")
    v4_source = Artifact.build_exact_invariant_artifact(v4;
        ansatz_key="noncyclic-domain", producer_kind="deterministic_constructor",
        producer_ruleset="corollary5-equivalence-control@v1")
    @test_throws ArgumentError C5.matching_source_automorphisms(v4_source, v4_source)
end

println(
    "cyclic_near_group_corollary5_equivalence_test: " *
    "complete decoded-value witnesses, canonical orbits, source refusal and observer controls PASS")
