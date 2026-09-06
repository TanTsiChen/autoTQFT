#!/usr/bin/env julia

using Nemo
using Test
using LinearAlgebra

include(joinpath(
    @__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedExactification.jl"))
include(joinpath(
    @__DIR__, "src", "CyclicNearGroupSeedProposal.jl"))

using .CyclicNearGroupCuntzCategory
using .CyclicNearGroupInvariantTarget
using .CyclicNearGroupSeedExactification
using .CyclicNearGroupSeedProposal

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
    exact_residual_progress = [
        event for event in reconstruction_progress
        if event.phase == "CYCLIC_NEAR_GROUP_EXACT_B_RESIDUALS"]
    @test count(event -> event.state == "STARTED",
        exact_residual_progress) == 1
    @test first(exact_residual_progress).completed == 0
    @test first(exact_residual_progress).total == 19
    @test last(exact_residual_progress).state == "RETURNED"
    @test last(exact_residual_progress).completed == 19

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
    @test refinement.residual_evaluations >= 1 + refinement.accepted_steps
    @test first(refinement_progress).jacobian_method == "analytic"
    @test first(refinement_progress).finite_difference_bits === nothing
    central = refine_b_seed(branch, perturbed;
        precision_bits=512, target_bits=120, maximum_iterations=40,
        jacobian_method=:central)
    @test central.status == :CONVERGED
    @test maximum(abs, central.approximation - refinement.approximation) <
        ldexp(big"1.0", -115)
    @test refinement.residual_evaluations < central.residual_evaluations
    @test central.residual_evaluations >= 1 +
        2 * 2 * (branch.order - 1) * central.jacobian_builds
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
    @test limited.maximum_residual == maximum(abs,
        numeric_b_equation_residuals(branch, limited.approximation;
            precision_bits=256))

    # A source equation can exceed the target even though both of its real
    # components pass. Exercise that boundary through the public proposer.
    setprecision(BigFloat, 512) do
        target = ldexp(one(BigFloat), -32)
        perturbation = Complex{BigFloat}(target, target)
        boundary_seed = copy(exact_approximation)
        boundary_seed[2] += perturbation
        residuals = numeric_b_equation_residuals(
            branch, boundary_seed; precision_bits=512)
        component_max = max(maximum(abs ∘ real, residuals),
                            maximum(abs ∘ imag, residuals))
        complex_max = maximum(abs, residuals)
        @test complex_max > component_max * big"1.01"
        boundary_seed[2] = exact_approximation[2] + perturbation *
            (2target / (component_max + complex_max))
        boundary_residuals = numeric_b_equation_residuals(
            branch, boundary_seed; precision_bits=512)
        @test max(maximum(abs ∘ real, boundary_residuals),
                  maximum(abs ∘ imag, boundary_residuals)) < target
        @test maximum(abs, boundary_residuals) > target
        boundary = refine_b_seed(branch, boundary_seed;
            precision_bits=512, target_bits=32,
            maximum_iterations=1, maximum_residual_evaluations=1)
        @test boundary.status == :EVALUATION_LIMIT
        @test boundary.maximum_residual == maximum(abs, boundary_residuals)
    end
    @test_throws SeedExactificationRejected numeric_b_equation_residuals(
        branch, exact_approximation[1:2])
    @test_throws SeedExactificationRejected refine_b_seed(
        branch, perturbed; precision_bits=64)
    @test_throws SeedExactificationRejected refine_b_seed(
        branch, perturbed; jacobian_method=:unknown)
    @test_throws SeedExactificationRejected refine_b_seed(
        branch, perturbed; initial_damping=Inf)
    @test_throws SeedExactificationRejected refine_linear_b_seed(
        branch, perturbed[1:2])
    @test_throws SeedExactificationRejected refine_linear_b_seed(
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

    # Corollary-5 constraints reduce the same source-blind control to two
    # independent phases without removing any full source residual.
    z5_phase_seed = cyclic_phase_b_seed(
        z5_branch, [0, 1 // 4]; precision_bits=256)
    z5_a = approximate(z5_branch.a, 256)
    @test all(
        abs(abs(z5_phase_seed[index]) - inv(sqrt(big"5.0"))) < big"1e-70"
        for index in 2:5)
    @test all(
        abs(z5_a[x + 1] * z5_phase_seed[mod(-x, 5) + 1] -
            conj(z5_phase_seed[x + 1])) < big"1e-70"
        for x in 0:4)
    z5_linear_progress = Any[]
    z5_linear = refine_linear_b_seed(
        z5_branch, z5_phase_seed;
        precision_bits=256,
        target_bits=72,
        maximum_iterations=80,
        maximum_residual_evaluations=4_500,
        progress=event -> push!(z5_linear_progress, event))
    @test z5_linear.status == :CONVERGED
    @test z5_linear.iterations == 0
    @test z5_linear.residual_evaluations == 1
    @test first(z5_linear_progress).optimizer_variable_count == 0
    z5_linear_exact = exactify_b_approximation(
        z5_branch, z5_linear.approximation;
        precision_bits=512,
        enclosure_radius=ldexp(big"1.0", -70),
        recognition_schedule=[
            (4, 32), (8, 64), (16, 64)])
    @test all(row -> iszero(row.residual),
        b_equation_residuals(z5_branch, z5_linear_exact.b))
    z5_phase_progress = Any[]
    z5_phase = refine_cyclic_phase_seed(
        z5_branch, [0, 1 // 4];
        precision_bits=256,
        target_bits=72,
        maximum_iterations=80,
        maximum_residual_evaluations=4_500,
        progress=event -> push!(z5_phase_progress, event))
    @test z5_phase.status == :CONVERGED
    z5_phase_central = refine_cyclic_phase_seed(z5_branch, [0, 1 // 4];
        precision_bits=256, target_bits=72,
        maximum_iterations=80, maximum_residual_evaluations=4_500,
        jacobian_method=:central)
    @test z5_phase_central.status == :CONVERGED
    @test z5_phase.residual_evaluations < z5_phase_central.residual_evaluations
    @test first(z5_phase_progress).optimizer_variable_count == 2
    @test last(z5_phase_progress).state == "RETURNED"
    @test all(
        event.last_step_norm !== nothing &&
        event.residual_decrease !== nothing
        for event in z5_phase_progress)
    z5_phase_exact = exactify_b_approximation(
        z5_branch, z5_phase.approximation;
        precision_bits=1024,
        enclosure_radius=ldexp(big"1.0", -70),
        recognition_schedule=[
            (4, 32), (8, 64), (16, 64), (24, 96), (32, 128)])
    @test z5_phase_exact.b == z5_linear_exact.b
    @test all(row -> iszero(row.residual),
        b_equation_residuals(z5_branch, z5_phase_exact.b))
    z5_orbit = only(orbit
        for orbit in cyclic_branch_automorphism_orbits(
            enumerate_cyclic_near_group_branches(5))
        if branch_key(z5_branch) in branch_key.(orbit))
    @test length(z5_orbit) == 2
    for member in z5_orbit
        multiplier = branch_automorphism_multiplier(z5_branch, member)
        image = cyclic_automorphism_indices(5, multiplier)
        transported_b = [z5_phase_exact.b[index + 1] for index in image]
        @test complete_invariants(member, transported_b).b == transported_b
    end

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

    z14_turns = [BigInt(index - 1) // BigInt(13) for index in 1:6]
    z14_phase_zero = cyclic_phase_b_seed(
        z14_branch, z14_turns;
        self_inverse_sign=0, precision_bits=256)
    z14_phase_one = cyclic_phase_b_seed(
        z14_branch, z14_turns;
        self_inverse_sign=1, precision_bits=256)
    z14_a = approximate(z14_branch.a, 256)
    @test all(
        abs(abs(z14_phase_zero[index]) - inv(sqrt(big"14.0"))) <
            big"1e-70"
        for index in 2:14)
    @test all(
        abs(z14_a[x + 1] * z14_phase_zero[mod(-x, 14) + 1] -
            conj(z14_phase_zero[x + 1])) < big"1e-70"
        for x in 0:13)
    @test abs(z14_phase_zero[8] + z14_phase_one[8]) < big"1e-70"
    @test z14_phase_zero[setdiff(1:14, [8])] ==
          z14_phase_one[setdiff(1:14, [8])]

    # At the fixed numerical precision, the complete 36-branch denominator
    # has only three or four free real coordinates after equation (3.3).
    # This is a route-shape regression, not an exact rank or existence claim.
    z14_linear_dimensions = Int[]
    for candidate_branch in enumerate_cyclic_near_group_branches(14)
        candidate_seed = cyclic_phase_b_seed(
            candidate_branch, z14_turns; precision_bits=256)
        candidate_progress = Any[]
        bounded_linear = refine_linear_b_seed(
            candidate_branch, candidate_seed;
            precision_bits=256,
            target_bits=72,
            maximum_iterations=1,
            maximum_residual_evaluations=1,
            progress=event -> push!(candidate_progress, event))
        @test bounded_linear.status == :EVALUATION_LIMIT
        push!(z14_linear_dimensions,
            first(candidate_progress).optimizer_variable_count)
    end
    @test count(==(3), z14_linear_dimensions) == 12
    @test count(==(4), z14_linear_dimensions) == 24

    # This is a local-route miss only.  It proves that resolution-aware
    # stopping avoids the known silent tail; it says nothing about existence.
    z14_phase_progress = Any[]
    z14_phase_miss = refine_cyclic_phase_seed(
        z14_branch, z14_turns;
        self_inverse_sign=1,
        precision_bits=256,
        target_bits=72,
        maximum_iterations=80,
        maximum_residual_evaluations=4_500,
        progress=event -> push!(z14_phase_progress, event))
    @test z14_phase_miss.status == :STALLED
    @test z14_phase_miss.iterations < 80
    @test z14_phase_miss.residual_evaluations < 1_000
    @test z14_phase_miss.maximum_residual > ldexp(big"1.0", -72)
    @test any(event -> event.state == "STALLED", z14_phase_progress)
    @test last(z14_phase_progress).state == "RETURNED"
    @test all(event -> event.optimizer_variable_count == 6,
        z14_phase_progress)

    # This branch/seed pair is a fixed numerical positive control selected
    # after route analysis. It checks the paper's linear-first reduction only;
    # it is not a search denominator or an exact/category result.
    z14_linear_branch = only(branch
        for branch in enumerate_cyclic_near_group_branches(14)
        if branch_key(branch) == "z14-plus-14-p1-q27-c1")
    z14_linear_seed = cyclic_phase_b_seed(
        z14_linear_branch, z14_turns;
        self_inverse_sign=1, precision_bits=256)
    z14_fixed_phase = refine_cyclic_phase_seed(
        z14_linear_branch, z14_turns;
        self_inverse_sign=1,
        precision_bits=256,
        target_bits=72,
        maximum_iterations=80,
        maximum_residual_evaluations=4_500)
    @test z14_fixed_phase.status == :CONVERGED
    @test z14_fixed_phase.maximum_residual <= ldexp(big"1.0", -72)
    @test z14_fixed_phase.residual_evaluations < 250
    z14_linear_progress = Any[]
    z14_linear = refine_linear_b_seed(
        z14_linear_branch, z14_linear_seed;
        precision_bits=256,
        target_bits=72,
        maximum_iterations=80,
        maximum_residual_evaluations=4_500,
        progress=event -> push!(z14_linear_progress, event))
    @test z14_linear.status == :CONVERGED
    @test z14_linear.iterations < 10
    @test z14_linear.residual_evaluations < 60
    @test z14_linear.maximum_residual <= ldexp(big"1.0", -72)
    @test first(z14_linear_progress).optimizer_variable_count == 3
    @test last(z14_linear_progress).state == "RETURNED"

    # These four precision controls use the separately selected positive
    # branch. The original q13-c1 directions and their obstruction remain
    # unchanged; this is no replacement of the historical trial denominator.
    for direction in mechanical_polar_seed_directions(z14_linear_branch)
        seed = materialize_b_seed(z14_linear_branch, direction; precision_bits=256)
        control = refine_linear_b_seed(z14_linear_branch, seed;
            precision_bits=256, target_bits=72,
            maximum_iterations=20, maximum_residual_evaluations=100)
        full = numeric_b_equation_residuals(
            z14_linear_branch, control.approximation; precision_bits=256)
        @test control.status == :CONVERGED
        @test length(full) == 239
        @test control.maximum_residual == maximum(abs, full) <= ldexp(big"1.0", -72)
    end

    @test_throws SeedExactificationRejected cyclic_phase_b_seed(
        z5_branch, [0])
    @test_throws SeedExactificationRejected cyclic_phase_b_seed(
        z5_branch, [0, 1 // 4]; self_inverse_sign=1)
    @test_throws SeedExactificationRejected cyclic_phase_b_seed(
        z5_branch, [0, 1])
    @test_throws SeedExactificationRejected cyclic_phase_b_seed(
        enumerate_cyclic_near_group_branches(1)[1], [])

    # Derivative qualification visits every row and every real parameter at
    # non-solutions. It detects missing conjugate terms and colliding indices
    # (x=y, x=0, and self-inverse coordinates), not only derivative values at
    # an already converged root.
    setprecision(BigFloat, 256) do
        E = CyclicNearGroupSeedExactification
        for candidate in (z5_branch, z14_branch)
            n = candidate.order
            parameters = E._numeric_branch(candidate, 256)
            seed = Complex{BigFloat}[
                Complex{BigFloat}(g // 17, (g^2 + 1) // 101) for g in 0:(n - 1)]
            variables = E._pack_variables(seed)
            unpack = z -> E._unpack_variables(z, seed[1], n)
            tangents = E._complex_tangents(
                Matrix{BigFloat}(I, length(variables), length(variables)), n)
            linear_variables, linear_unpack, linear_tangents =
                E._linear_b_parameterization(candidate, parameters, seed, 256)
            turns = [BigFloat(g) / 13 for g in 0:(div(n - 1, 2) - 1)]
            phase_variables = 2big(pi) .* turns
            phase_unpack = z -> E._cyclic_phase_b(parameters, z, n, 0)
            cases = (
                (variables, unpack, tangents),
                (linear_variables, linear_unpack, linear_tangents),
                (phase_variables, phase_unpack, E._phase_tangents(phase_unpack(phase_variables), n)),
            )
            for (coordinates, decoder, tangent) in cases
                evaluator = z -> E._real_residual_vector(parameters, decoder(z), n)
                residual = evaluator(coordinates)
                analytic = E._analytic_jacobian(parameters, decoder(coordinates), tangent, n)
                central = E._finite_difference_jacobian(
                    evaluator, coordinates, residual, ldexp(big"1.0", -80))
                @test size(analytic) == (2b_equation_denominator(n), length(coordinates))
                @test isempty(analytic) || maximum(abs, analytic - central) < ldexp(big"1.0", -140)
            end
        end
    end
end

println("cyclic_near_group_seed_exactification_test: PASS")
