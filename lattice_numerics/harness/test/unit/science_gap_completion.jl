module ScienceGapCompletionTests

using Test
using LinearAlgebra

const GAP_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))

include(joinpath(GAP_HARNESS_ROOT, "src", "campaign", "SizeRoles.jl"))
include(joinpath(GAP_HARNESS_ROOT, "src", "topology", "TwistSubspaceTracking.jl"))
include(joinpath(GAP_HARNESS_ROOT, "src", "topology", "MESMinimaClustering.jl"))
include(joinpath(GAP_HARNESS_ROOT, "src", "topology", "MESBranchEnumeration.jl"))
include(joinpath(GAP_HARNESS_ROOT, "src", "topology", "ModularQuality.jl"))

using .SizeRoles
using .TwistSubspaceTracking
using .MESMinimaClustering
using .MESBranchEnumeration
using .ModularQuality

@testset "Size roles require structural evidence" begin
    tag_only = SizeCandidate(
        "tag-only", (4, 4);
        particles = 4,
        shape_family = "square",
        capabilities = [:competing_order, :modular, :twist],
        cost = 1,
    )
    requirements = [
        RoleRequirement(
            :competing_order;
            minimum_count = 1,
            required_capabilities = [:competing_order],
            maximum_ground_group_residual = 1e-8,
        ),
        RoleRequirement(:modular; minimum_count = 1, required_capabilities = [:modular]),
        RoleRequirement(:twist; minimum_count = 1, required_capabilities = [:twist]),
    ]
    rejected = assign_size_roles([tag_only], requirements)
    @test !rejected.all_requirements_satisfied
    @test all(isempty(assignment.selected) for assignment in rejected.assignments)
    rejected_by_role = Dict(assignment.role => assignment for assignment in rejected.assignments)
    @test :ground_group_vectors_not_validated in
        rejected_by_role[:competing_order].decisions[1].reasons
    @test :stored_vectors_missing in rejected_by_role[:modular].decisions[1].reasons
    @test :u1_charge_not_applicable in rejected_by_role[:twist].decisions[1].reasons
    @test all(assignment.structural_validation_mode == :fail_closed for assignment in rejected.assignments)

    competing = SizeCandidate(
        "competing", (4, 5);
        particles = 5,
        shape_family = "rect",
        capabilities = [:competing_order],
        cost = 2,
        model_is_interacting = true,
        ground_group_vectors_validated = true,
        ground_group_dimension = 4,
        ground_group_residual = 1e-10,
    )
    modular = SizeCandidate(
        "modular", (5, 5);
        particles = 5,
        shape_family = "square",
        capabilities = [:modular],
        cost = 3,
        stored_vectors = true,
        cuts_validated = true,
        complete_ground_space_basis = true,
        parent_residuals_adequate = true,
        route_compatible_geometry = true,
    )
    twist = SizeCandidate(
        "twist", (6, 4);
        particles = 6,
        shape_family = "rect",
        capabilities = [:twist],
        cost = 4,
        u1_charge_applicable = true,
        low_energy_subspace_validated = true,
        subspace_memory_required_bytes = 4_000,
        subspace_memory_available_bytes = 8_000,
    )
    admitted = assign_size_roles([twist, modular, competing], requirements)
    @test admitted.all_requirements_satisfied
    @test only(role_set(admitted, :competing_order)).size_id == "competing"
    @test only(role_set(admitted, :modular)).size_id == "modular"
    @test only(role_set(admitted, :twist)).size_id == "twist"
    @test all(assignment.scientifically_verified for assignment in admitted.assignments)
    @test all(!isempty(assignment.selection_receipt.selected_ids) for assignment in admitted.assignments)

    insufficient_memory = SizeCandidate(
        "twist-small-memory", (6, 5);
        particles = 6,
        shape_family = "rect",
        capabilities = [:twist],
        cost = 5,
        u1_charge_applicable = true,
        low_energy_subspace_validated = true,
        subspace_memory_required_bytes = 8_001,
        subspace_memory_available_bytes = 8_000,
    )
    memory_result = assign_size_roles([insufficient_memory], [requirements[3]])
    @test :subspace_memory_inadequate in only(memory_result.assignments).decisions[1].reasons

    legacy_requirement = RoleRequirement(
        :twist;
        minimum_count = 1,
        required_capabilities = [:twist],
        enforce_structural_prerequisites = false,
        allow_unverified_legacy = true,
    )
    legacy = assign_size_roles([tag_only], [legacy_requirement])
    @test only(legacy.assignments).selected_ids == ["tag-only"]
    @test !only(legacy.assignments).satisfied
    @test only(legacy.assignments).selection_receipt.unverified_legacy_selection
end

@testset "Twist refinement records gap and permutation triggers" begin
    fixed_basis = reshape(ComplexF64[1, 0], 2, 1)
    gap_refinement = adaptive_twist_tracking(
        [0.0, 1.0],
        parameter -> (basis = fixed_basis, gap = 1.0 - 0.9parameter);
        maximum_isolation_gap_relative_change = 0.5,
        maximum_refinement_rounds = 1,
    )
    @test :rapid_isolation_gap_change in first(gap_refinement.refinement_actions).reasons
    @test first(gap_refinement.refinement_actions).trigger_receipt.relative_isolation_gap_change > 0.5
    @test gap_refinement.convergence_receipt.maximum_isolation_gap_relative_change == 0.5
    @test :rapid_isolation_gap_change in
        gap_refinement.convergence_receipt.remaining_refinement_reasons

    identity_basis = Matrix{ComplexF64}(I, 2, 2)
    hadamard_basis = ComplexF64[1 1; 1 -1] / sqrt(2)
    permutation_refinement = adaptive_twist_tracking(
        [0.0, 1.0],
        parameter -> (basis = parameter == 0 ? identity_basis : hadamard_basis, gap = 1.0);
        minimum_permutation_score_margin = 1e-12,
        maximum_refinement_rounds = 1,
    )
    first_action = first(permutation_refinement.refinement_actions)
    @test :ambiguous_state_permutation in first_action.reasons
    @test first_action.trigger_receipt.permutation_score_margin <= 1e-12
    @test first_action.trigger_receipt.runner_up_permutation !== nothing
    @test first_action.trigger_receipt.permutation_ambiguous
    @test permutation_refinement.convergence_receipt.minimum_permutation_score_margin == 1e-12
    @test !isempty(permutation_refinement.convergence_receipt.final_edge_evaluations)
end

function restart(
    index,
    objective,
    coordinate,
    phase_coordinates,
    entropy,
    purity,
    curvature,
    reproduction_error,
)
    return MESRestart(
        index,
        objective,
        [coordinate];
        payload_reference = "restart-records.jsonl#$index",
        phase_fixed_coordinates = phase_coordinates,
        entropy = entropy,
        purity = purity,
        local_curvature = curvature,
        reproduction_error = reproduction_error,
    )
end

const CLUSTER_POLICY = (
    objective_tolerance = 0.02,
    coordinate_tolerance = 0.04,
    phase_fixed_coordinate_tolerance = 0.05,
    entropy_tolerance = 0.02,
    purity_tolerance = 0.02,
    minimum_mutual_overlap = 0.99,
    local_curvature_tolerance = 0.08,
    reproduction_error_tolerance = 2e-9,
    maximum_reproduction_error = 1e-8,
)

@testset "MES clustering uses the full deterministic feature set" begin
    records = [
        restart(0, 0.10, 0.00, ComplexF64[1, 0], 0.50, 0.70, [2.0, 3.0], 1e-9),
        restart(1, 0.11, 0.01, im .* ComplexF64[1, 0.01], 0.51, 0.71, [2.01, 3.01], 2e-9),
        restart(2, 0.20, 1.00, ComplexF64[0, 1], 0.80, 0.40, [4.0, 5.0], 1e-9),
        restart(3, 0.21, 1.01, ComplexF64[0.01, 1], 0.81, 0.41, [4.01, 5.01], 2e-9),
    ]
    clustered = cluster_mes_minima(records; CLUSTER_POLICY...)
    replayed = cluster_mes_minima(reverse(records); CLUSTER_POLICY...)
    @test [cluster.member_restart_indices for cluster in clustered.clusters] == [[0, 1], [2, 3]]
    @test [cluster.member_restart_indices for cluster in replayed.clusters] ==
        [cluster.member_restart_indices for cluster in clustered.clusters]
    @test clustered.clustering_receipt.feature_set == collect(MESMinimaClustering._FULL_FEATURE_SET)
    @test clustered.clustering_receipt.scientifically_verified
    @test clustered.clustering_receipt.record_receipts[2].phase_fix_pivot_index == 1
    @test clustered.clustering_receipt.record_receipts[2].phase_fix_replay_residual < 1e-14
    linked = only(filter(
        receipt -> receipt.left_restart_index == 0 && receipt.right_restart_index == 1,
        clustered.clustering_receipt.pairwise_decisions,
    ))
    @test linked.linked
    @test linked.mutual_overlap >= CLUSTER_POLICY.minimum_mutual_overlap
    @test linked.local_curvature_distance <= CLUSTER_POLICY.local_curvature_tolerance

    same_legacy_different_state = [
        restart(10, 0.1, 0.0, ComplexF64[1, 0], 0.5, 0.7, [2.0], 1e-9),
        restart(11, 0.1, 0.0, ComplexF64[0, 1], 0.5, 0.7, [2.0], 1e-9),
    ]
    separated = cluster_mes_minima(same_legacy_different_state; CLUSTER_POLICY...)
    @test length(separated.clusters) == 2
    @test :mutual_overlap_too_small in only(separated.clustering_receipt.pairwise_decisions).reasons

    incomplete = MESRestart(20, 0.1, [0.0]; payload_reference = "restart-records.jsonl#20")
    fail_closed = cluster_mes_minima([incomplete]; CLUSTER_POLICY...)
    @test isempty(fail_closed.clusters)
    @test only(fail_closed.excluded).reason == :missing_clustering_feature
end

@testset "MES branches enforce every blind scientific prerequisite" begin
    good = [
        MESCandidate(
            "a", "cluster-a", "x", 0.1, ComplexF64[2, 0];
            converged = true, reproducible = true, reproduction_error = 1e-10,
        ),
        MESCandidate(
            "b", "cluster-b", "x", 0.2, ComplexF64[0, 3];
            converged = true, reproducible = true, reproduction_error = 2e-10,
        ),
    ]
    accepted = enumerate_mes_bases(
        good;
        ground_dimension = 2,
        maximum_reproduction_error = 1e-9,
    )
    branch = only(accepted.branches)
    @test branch.independent
    @test branch.orthogonality_residual <= 1e-8
    @test branch.all_converged
    @test branch.all_reproducible
    @test branch.no_phase_duplicates
    @test branch.validation_receipt.input_norms == [2.0, 3.0]
    @test accepted.enumeration_receipt.target_used == false
    good_y = [
        MESCandidate(
            "y-a", "y-cluster-a", "y", 0.1, ComplexF64[1, 1];
            converged = true, reproducible = true, reproduction_error = 1e-10,
        ),
        MESCandidate(
            "y-b", "y-cluster-b", "y", 0.2, ComplexF64[1, -1];
            converged = true, reproducible = true, reproduction_error = 2e-10,
        ),
    ]
    accepted_y = enumerate_mes_bases(
        good_y;
        ground_dimension = 2,
        maximum_reproduction_error = 1e-9,
    )
    strict_pairs = pair_cross_cut_branches(accepted.branches, accepted_y.branches)
    @test length(strict_pairs.raw_modular_children) == 1
    @test only(strict_pairs.raw_modular_children).scientifically_verified

    unverified = [
        MESCandidate("legacy-a", "legacy-cluster-a", "x", 0.1, [1, 0]),
        MESCandidate("legacy-b", "legacy-cluster-b", "x", 0.2, [0, 1]),
    ]
    fail_closed_unverified = enumerate_mes_bases(unverified; ground_dimension = 2)
    @test isempty(fail_closed_unverified.branches)
    @test :convergence_evidence_missing in only(fail_closed_unverified.rejected).reasons
    legacy_unverified = enumerate_mes_bases(
        unverified;
        ground_dimension = 2,
        allow_unverified_legacy = true,
    )
    @test length(legacy_unverified.branches) == 1
    @test !only(legacy_unverified.branches).scientifically_verified
    @test only(legacy_unverified.enumeration_receipt.combination_receipts).legacy_evidence_used
    legacy_y = [
        MESCandidate("legacy-y-a", "legacy-y-cluster-a", "y", 0.1, [1, 1]),
        MESCandidate("legacy-y-b", "legacy-y-cluster-b", "y", 0.2, [1, -1]),
    ]
    legacy_unverified_y = enumerate_mes_bases(
        legacy_y;
        ground_dimension = 2,
        allow_unverified_legacy = true,
    )
    blocked_legacy_pair = pair_cross_cut_branches(
        legacy_unverified.branches,
        legacy_unverified_y.branches,
    )
    @test isempty(blocked_legacy_pair.raw_modular_children)
    admitted_legacy_pair = pair_cross_cut_branches(
        legacy_unverified.branches,
        legacy_unverified_y.branches;
        allow_unverified_legacy = true,
    )
    @test length(admitted_legacy_pair.raw_modular_children) == 1
    @test !only(admitted_legacy_pair.raw_modular_children).scientifically_verified

    duplicate = [
        MESCandidate("a", "cluster-a", "x", 0.1, [1, 0]),
        MESCandidate("duplicate", "cluster-b", "x", 0.2, [-im, 0]),
    ]
    duplicate_result = enumerate_mes_bases(duplicate; ground_dimension = 2)
    @test isempty(duplicate_result.branches)
    @test :phase_duplicate in only(duplicate_result.rejected).reasons
    @test !isempty(only(duplicate_result.rejected).phase_duplicate_pairs)

    nonorthogonal = [
        MESCandidate("a", "cluster-a", "x", 0.1, [1, 0]),
        MESCandidate("tilted", "cluster-b", "x", 0.2, [1, 1]),
    ]
    nonorthogonal_result = enumerate_mes_bases(nonorthogonal; ground_dimension = 2)
    @test :non_orthogonal in only(nonorthogonal_result.rejected).reasons

    not_reproducible = [
        MESCandidate("a", "cluster-a", "x", 0.1, [1, 0]; converged = false),
        MESCandidate(
            "b", "cluster-b", "x", 0.2, [0, 1];
            reproducible = false, reproduction_error = 2e-3,
        ),
    ]
    rejected = enumerate_mes_bases(
        not_reproducible;
        ground_dimension = 2,
        maximum_reproduction_error = 1e-4,
    )
    @test :candidate_not_converged in only(rejected.rejected).reasons
    @test :candidate_not_reproducible in only(rejected.rejected).reasons
    @test :reproduction_error_missing in only(rejected.rejected).reasons
    @test :reproduction_error_exceeded in only(rejected.rejected).reasons
end

@testset "Modular algebra checks are aligned-only" begin
    aligned_s = ComplexF64[1 1; 1 -1] / sqrt(2)
    raw = Diagonal(ComplexF64[1, im]) * aligned_s
    quality = evaluate_modular_quality(
        raw,
        aligned_s;
        charge_conjugation_matrix = Matrix{ComplexF64}(I, 2, 2),
    )
    @test !hasproperty(quality.raw_metrics, :charge_conjugation_residual)
    @test quality.aligned_metrics.charge_conjugation_residual < 1e-12
    @test quality.aligned_checks.charge_conjugation.object_role == :blind_aligned
    @test quality.aligned_checks.charge_conjugation.passed
    @test quality.status == :pass

    word_quality = evaluate_modular_quality(
        reshape(ComplexF64[im], 1, 1),
        reshape(ComplexF64[1], 1, 1);
        charge_conjugation_matrix = reshape(ComplexF64[1], 1, 1),
        aligned_t_matrix = reshape(ComplexF64[1], 1, 1),
    )
    @test word_quality.aligned_checks.modular_word.factors == [:S, :T, :S, :T, :S, :T]
    @test word_quality.aligned_metrics.modular_word_residual == 0
    @test word_quality.aligned_checks.modular_word.passed
    @test word_quality.aligned_checks.modular_word.object_role == :blind_aligned

    failed = evaluate_modular_quality(
        aligned_s,
        aligned_s;
        charge_conjugation_matrix = ComplexF64[0 1; 1 0],
    )
    @test !failed.aligned_checks.charge_conjugation.passed
    @test failed.status == :fail
end

end # module
