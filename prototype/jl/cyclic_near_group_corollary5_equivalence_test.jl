#!/usr/bin/env julia

using Test

include(joinpath(@__DIR__, "src", "Solve.jl"))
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

    equivalent = C5.decide_exact_invariant_pair(
        primary_artifact, pulled_artifact)
    @test equivalent["body"]["outcome"] == "EQUIVALENT"
    @test equivalent["body"]["proof_kind"] ==
        "EXACT_EVANS_GANNON_COROLLARY5_AUTOMORPHISM_ORBIT_MATCH"
    @test equivalent["body"]["automorphism_denominator"] == 2
    @test equivalent["body"]["all_automorphisms_exhausted"] === true
    @test equivalent["body"]["selected_witness_multiplier"] == 2
    @test C5.validate_exact_invariant_pair_result(
        equivalent, primary_artifact, pulled_artifact) == equivalent
    @test C5.decide_exact_invariant_pair(
        pulled_artifact, primary_artifact) == equivalent

    distinct = C5.decide_exact_invariant_pair(
        primary_artifact, conjugate_artifact)
    @test distinct["body"]["outcome"] == "DISTINCT"
    @test distinct["body"]["proof_kind"] ==
        "EXACT_EVANS_GANNON_COROLLARY5_AUTOMORPHISM_ORBIT_EXHAUSTION"
    @test distinct["body"]["matching_automorphism_count"] == 0
    @test distinct["body"]["selected_witness_multiplier"] === nothing
    @test all(
        row["c_equal"] === false
        for row in distinct["body"]["automorphism_rows"])

    tampered = deepcopy(distinct)
    tampered["body"]["outcome"] = "EQUIVALENT"
    @test_throws C5.Corollary5EquivalenceRejected C5.validate_exact_invariant_pair_result(
        tampered, primary_artifact, conjugate_artifact)

    malformed = deepcopy(primary_artifact)
    malformed["body"]["b"][2] = malformed["body"]["b"][1]
    @test_throws C5.Corollary5EquivalenceRejected C5.decide_exact_invariant_pair(
        malformed, pulled_artifact)

    @test_throws C5.Corollary5EquivalenceRejected C5.decide_exact_invariant_pair(
        primary_artifact, primary_artifact)
    @test all(
        value === false
        for value in values(equivalent["body"]["authorities"]))
end

println(
    "cyclic_near_group_corollary5_equivalence_test: " *
    "exact positive orbit, exhaustive c-separation, replay, and tamper PASS")
