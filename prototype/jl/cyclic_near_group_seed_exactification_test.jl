#!/usr/bin/env julia

using Nemo
using Test

include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantTarget
using .CyclicNearGroupSeedExactification

const Cuntz = CyclicNearGroupCuntzCategory
function matches_base(branch, invariants)
    branch.order == invariants.order &&
        branch.multiplicity == invariants.multiplicity &&
        branch.delta == invariants.delta &&
        branch.pairing == invariants.pairing &&
        branch.a == invariants.a &&
        branch.c == invariants.c
end

function approximate(values, precision_bits)
    complex_field = AcbField(precision_bits)
    setprecision(BigFloat, precision_bits) do
        Complex{BigFloat}[
            Complex{BigFloat}(
                BigFloat(real(complex_field(value))),
                BigFloat(imag(complex_field(value))))
            for value in values]
    end
end

@testset "cyclic near-group numerical seed exactification" begin
    primary = Cuntz.z3_plus_3_invariants()
    branch = only(filter(
        candidate -> matches_base(candidate, primary),
        enumerate_cyclic_near_group_branches(3)))
    exact_approximation = approximate(primary.b, 512)

    numeric_residuals = numeric_b_equation_residuals(
        branch, exact_approximation; precision_bits=512)
    @test length(numeric_residuals) == 19
    @test maximum(abs, numeric_residuals) < big"1e-140"

    mutated_exact = copy(primary.b)
    mutated_exact[2] += Cuntz.Q(1) // 100
    exact_mutated_residuals = b_equation_residuals(branch, mutated_exact)
    numeric_mutated_residuals = numeric_b_equation_residuals(
        branch, approximate(mutated_exact, 512); precision_bits=512)
    @test length(exact_mutated_residuals) == length(numeric_mutated_residuals)
    @test all(
        abs(numeric - approximate([exact.residual], 512)[1]) < big"1e-140"
        for (exact, numeric) in
            zip(exact_mutated_residuals, numeric_mutated_residuals))

    reconstruction_progress = Any[]
    reconstructed = exactify_b_approximation(
        branch, exact_approximation;
        precision_bits=512,
        enclosure_radius=big"1e-120",
        recognition_schedule=[(4, 32), (8, 64)],
        source_branch=primary.source_branch,
        progress=event -> push!(reconstruction_progress, event))
    @test reconstructed.b == primary.b
    @test reconstructed.invariants == primary
    @test reconstructed.recognition_parameters == [(8, 64), (8, 64)]
    @test first(reconstruction_progress).state == "STARTED"
    @test last(reconstruction_progress).state == "RETURNED"
    @test all(
        event.scientific_authority === false &&
        event.category_authority === false
        for event in reconstruction_progress)

    perturbed = copy(exact_approximation)
    perturbed[2] += Complex{BigFloat}(big"2e-3", big"-1e-3")
    perturbed[3] += Complex{BigFloat}(big"-1.5e-3", big"8e-4")
    refinement_progress = Any[]
    refinement = refine_b_seed(
        branch, perturbed;
        precision_bits=512,
        target_bits=120,
        maximum_iterations=40,
        progress=event -> push!(refinement_progress, event))
    @test refinement.status == :CONVERGED
    @test refinement.maximum_residual <= ldexp(big"1.0", -120)
    @test refinement.residual_evaluations >= 1 +
          2 * 2 * (branch.order - 1) * refinement.jacobian_builds
    @test refinement.accepted_steps <= refinement.jacobian_builds
    @test abs(refinement.approximation[1] +
          approximate([inv(branch.delta)], 512)[1]) < big"1e-70"
    @test first(refinement_progress).state == "STARTED"
    @test last(refinement_progress).state == "RETURNED"
    @test last(refinement_progress).residual_evaluations ==
          refinement.residual_evaluations

    refined_exact = exactify_b_approximation(
        branch, refinement.approximation;
        precision_bits=512,
        enclosure_radius=big"1e-32",
        recognition_schedule=[(4, 32), (8, 64)],
        source_branch=primary.source_branch)
    @test refined_exact.b == primary.b

    wrong = copy(exact_approximation)
    wrong[2] = Complex{BigFloat}(0, 0)
    @test_throws SeedExactificationRejected exactify_b_approximation(
        branch, wrong;
        precision_bits=512,
        enclosure_radius=big"1e-120",
        recognition_schedule=[(4, 32), (8, 64)])
    irrelevant_b_zero = copy(exact_approximation)
    irrelevant_b_zero[1] = Complex{BigFloat}(19, -7)
    @test exactify_b_approximation(
        branch, irrelevant_b_zero;
        precision_bits=512,
        enclosure_radius=big"1e-120",
        recognition_schedule=[(4, 32), (8, 64)],
        source_branch=primary.source_branch).b == primary.b
    limited = refine_b_seed(
        branch, perturbed;
        precision_bits=256,
        target_bits=72,
        maximum_iterations=40,
        maximum_residual_evaluations=1)
    @test limited.status == :EVALUATION_LIMIT
    @test limited.iterations == 0
    @test limited.residual_evaluations == 1
    @test_throws SeedExactificationRejected numeric_b_equation_residuals(
        branch, exact_approximation[1:2])
    @test_throws SeedExactificationRejected refine_b_seed(
        branch, perturbed; precision_bits=64)

    # This control uses only the frozen Z5 target and a source-blind phase
    # grid.  It asserts route feasibility, not completeness or a stored answer.
    z5_branch = first(enumerate_cyclic_near_group_branches(5))
    z5_seed = normalized_polar_b_seed(
        z5_branch,
        fill(1, 4),
        [0, 1 // 4, 1 // 2, 3 // 4];
        precision_bits=256)
    @test abs(sum(abs2, z5_seed) -
          (one(BigFloat) - inv(real(approximate(
              [z5_branch.delta], 256)[1])))) < big"1e-70"
    z5_coarse = refine_b_seed(
        z5_branch, z5_seed;
        precision_bits=256,
        target_bits=72,
        maximum_iterations=40,
        maximum_residual_evaluations=1_000)
    @test z5_coarse.status == :CONVERGED
    @test z5_coarse.residual_evaluations <= 1_000
    z5_fine = refine_b_seed(
        z5_branch, z5_coarse.approximation;
        precision_bits=1024,
        target_bits=240,
        maximum_iterations=30,
        maximum_residual_evaluations=1_000)
    @test z5_fine.status == :CONVERGED
    @test z5_fine.residual_evaluations <= 1_000
    z5_exact = exactify_b_approximation(
        z5_branch, z5_fine.approximation;
        precision_bits=1024,
        enclosure_radius=ldexp(big"1.0", -210),
        recognition_schedule=[
            (4, 32), (8, 64), (16, 64), (24, 96), (32, 128)])
    @test length(z5_exact.b) == 5
    @test all(row -> iszero(row.residual),
        b_equation_residuals(z5_branch, z5_exact.b))
    @test length(z5_exact.recognition_parameters) == 4
    @test_throws SeedExactificationRejected normalized_polar_b_seed(
        z5_branch, zeros(4), fill(0, 4))
    @test_throws SeedExactificationRejected normalized_polar_b_seed(
        z5_branch, ones(4), fill(1, 4))

    # Order-14 work must report a bounded terminal state before building even
    # one finite-difference Jacobian.  This is an observability/control check,
    # not evidence for or against any branch or category.
    z14_branch = first(enumerate_cyclic_near_group_branches(14))
    z14_seed = normalized_polar_b_seed(
        z14_branch,
        fill(1, 13),
        [BigInt(index - 1) // BigInt(13) for index in 1:13];
        precision_bits=256)
    z14_progress = Any[]
    z14_bounded = refine_b_seed(
        z14_branch, z14_seed;
        precision_bits=256,
        target_bits=72,
        maximum_iterations=1,
        maximum_residual_evaluations=1,
        progress=event -> push!(z14_progress, event))
    @test z14_bounded.status == :EVALUATION_LIMIT
    @test z14_bounded.iterations == 0
    @test z14_bounded.residual_evaluations == 1
    @test z14_bounded.jacobian_builds == 0
    @test z14_bounded.accepted_steps == 0
    @test first(z14_progress).state == "STARTED"
    @test last(z14_progress).state == "RETURNED"
    @test last(z14_progress).residual_evaluations == 1
end

println("cyclic_near_group_seed_exactification_test: PASS")
