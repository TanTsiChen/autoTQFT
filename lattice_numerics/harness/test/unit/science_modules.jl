using Test
using LinearAlgebra

const SCIENCE_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))

include(joinpath(SCIENCE_HARNESS_ROOT, "src", "campaign", "SpectrumMetrics.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "campaign", "CampaignIndex.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "campaign", "SectorCorrespondence.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "campaign", "FiniteSizeScaling.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "campaign", "SizeRoles.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "topology", "LocalIndistinguishability.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "topology", "TwistSubspaceTracking.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "topology", "MESMinimaClustering.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "topology", "MESBranchEnumeration.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "topology", "ModularAlignment.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "topology", "ModularQuality.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "topology", "VerlindeBranches.jl"))
include(joinpath(SCIENCE_HARNESS_ROOT, "src", "validation", "BenchmarkEligibility.jl"))

using .SpectrumMetrics
using .CampaignIndex
using .SectorCorrespondence
using .FiniteSizeScaling
using .SizeRoles
using .LocalIndistinguishability
using .TwistSubspaceTracking
using .MESMinimaClustering
using .MESBranchEnumeration
using .ModularAlignment
using .ModularQuality
using .VerlindeBranches
using .BenchmarkEligibility

@testset "Spectrum metrics retain role semantics" begin
    unique_ground = analyze_spectrum(
        [0.0, 1.0, 3.0],
        [0.01, 0.02, 0.7];
        q = 1,
        enumerated_sectors = ["k0", "k1"],
        expected_sectors = ["k1", "k0"],
        requested_state_count = 3,
        converged_state_count = 3,
    )
    @test unique_ground.ratio_criterion.status == :not_applicable
    @test unique_ground.ratio_criterion.value === nothing
    @test unique_ground.unique_ground_state_isolation.status == :pass
    @test unique_ground.bounds.delta_upper ≈ 0.02
    @test unique_ground.bounds.gap_lower ≈ 0.97
    @test unique_ground.residuals.by_role.ground_group == 0.01
    @test unique_ground.residuals.by_role.first_excluded == 0.02
    @test unique_ground.residuals.by_role.auxiliary_tail == 0.7
    @test unique_ground.residuals.full_maximum_descriptive == 0.7
    @test unique_ground.residuals.relative_to_splitting.ground_group === nothing
    @test unique_ground.coverage.complete

    multiplet = analyze_spectrum(
        [0.0, 0.04, 0.9, 2.0],
        [0.01, 0.02, 0.03, 0.8];
        q = 2,
        enumerated_sectors = [0, 1],
        expected_sectors = [0, 1],
        requested_state_count = 3,
        converged_state_count = 3,
    )
    @test multiplet.ratio_criterion.applicable
    @test multiplet.bounds.splitting ≈ 0.04
    @test multiplet.bounds.delta_upper ≈ 0.07
    @test multiplet.bounds.gap_lower ≈ 0.81
    @test multiplet.bounds.ratio_upper ≈ 0.07 / 0.81
    @test multiplet.residuals.by_role.auxiliary_tail == 0.8

    incomplete = coverage_receipt(
        enumerated_sectors = ["k0"],
        expected_sectors = ["k0", "k1"],
        global_guard_passed = true,
        requested_state_count = 3,
        available_state_count = 2,
        converged_state_count = 1,
        q = 1,
        coverage_role = :isolation,
    )
    @test !incomplete.complete
    @test incomplete.missing_sectors == ["k1"]
    @test incomplete.first_excluded_present
    @test !incomplete.first_excluded_converged
    @test !incomplete.requested_count_satisfied
    @test_throws ArgumentError conservative_bounds([1.0, 0.0], [0.0, 0.0], 1)
end

@testset "Campaign index and selection receipts" begin
    entries = [
        CampaignEntry("large", (6, 4); shape_family = "rectangular", roles = [:spectrum],
                      complete = true, geometry_metric = 1.5, artifact_path = "large.toml"),
        CampaignEntry("small", (3, 3); shape_family = "square", roles = [:smoke, :spectrum],
                      complete = true, geometry_metric = 1.0, artifact_path = "small.toml"),
        CampaignEntry("mid", (4, 4); shape_family = "square", roles = [:spectrum, :modular],
                      complete = false, geometry_metric = 1.0, artifact_path = "mid.toml"),
    ]
    index = build_campaign_index(reverse(entries); campaign_id = "campaign-A")
    @test [entry.artifact_id for entry in campaign_entries(index)] == ["small", "mid", "large"]
    receipt = select_campaign_entries(
        index;
        role = :spectrum,
        accepted_shape_families = ["square"],
        require_complete = true,
        maximum_geometry_metric = 1.2,
    )
    @test receipt.selected_ids == ["small"]
    @test only(filter(decision -> decision.artifact_id == "mid", receipt.decisions)).reasons == [:incomplete_artifact]
    @test :shape_family_rejected in only(filter(decision -> decision.artifact_id == "large", receipt.decisions)).reasons
    @test_throws ArgumentError build_campaign_index([entries[1], entries[1]]; campaign_id = "duplicate")
end

@testset "Sector correspondence is allowlisted and replayable" begin
    source = [
        SectorFingerprint("a", [1, 0], [0.2, 0.8]),
        SectorFingerprint("b", [0, 1], [0.7, 0.1]),
    ]
    target = [
        SectorFingerprint("A", [0, 1], [0.2, 0.8001]),
        SectorFingerprint("B", [1, 0], [0.7001, 0.1]),
    ]
    swap = SectorTransform(:point_group, [0 1; 1 0]; modulus = [4, 4], derivation = "C4 generator")
    identity = SectorTransform(:reciprocal_basis, Matrix{Int}(I, 2, 2); modulus = [4, 4])
    replay = replay_correspondence(source, target, swap)
    @test replay.complete
    @test [mapping.target_id for mapping in replay.mappings] == ["A", "B"]
    @test replay.maximum_residual ≈ 1e-4 atol = 1e-12
    selection = select_correspondence(source, target, [identity, swap])
    @test selection.status == :resolved
    @test selection.selected.transformation.kind == :point_group
    @test apply_transform(swap, [1, 0]) == [0, 1]
    repeated_momentum = replay_correspondence(
        [
            SectorFingerprint("s0", [2, 2], [0.0]),
            SectorFingerprint("s1", [2, 2], [1.0]),
        ],
        [
            SectorFingerprint("t0", [2, 2], [1.001]),
            SectorFingerprint("t1", [2, 2], [0.001]),
        ],
        identity,
    )
    @test repeated_momentum.complete
    @test [(mapping.source_id, mapping.target_id) for mapping in repeated_momentum.mappings] ==
          [("s0", "t1"), ("s1", "t0")]
    @test_throws ArgumentError SectorTransform(:visual_shift, Matrix{Int}(I, 2, 2); modulus = [4, 4])
    @test_throws ArgumentError SectorTransform(:affine_momentum_shift, Matrix{Int}(I, 2, 2);
                                               shift = [1, 0], modulus = [4, 4])
    @test_throws ArgumentError SectorTransform(:commensurability_map, Matrix{Int}(I, 2, 2);
                                               modulus = [4, 4], reviewed = false)
end

@testset "Finite-size analysis escalates evidence by point count" begin
    two = finite_size_analysis([0.5, 0.25], [1.8, 1.4])
    @test two.mode == :descriptive
    @test isempty(two.fits)
    @test length(two.trends) == 1

    three = finite_size_analysis([0.5, 0.25, 0.125], [2.0, 1.5, 1.25])
    @test three.mode == :low_confidence
    @test all(fit.confidence == :low for fit in three.fits)
    @test fit_by_name(three, :linear).residual_dof == 1
    @test fit_by_name(three, :linear).leave_one_out !== nothing
    @test !three.quantitative_ready

    four = finite_size_analysis([0.5, 0.25, 0.125, 0.0625], [2.0, 1.5, 1.25, 1.125])
    @test four.mode == :quantitative
    @test Set(fit.model for fit in four.fits) == Set([:constant, :linear])
    @test all(fit.residual_dof >= 2 for fit in four.fits)
    @test four.quantitative_ready
    @test four.model_spread !== nothing
    @test only(filter(record -> record.model == :quadratic, four.rejected_models)).reason == :insufficient_residual_dof

    x5 = [0.5, 0.4, 0.3, 0.2, 0.1]
    y5 = 1.0 .+ 2.0 .* x5 .+ 0.5 .* x5 .^ 2
    five = finite_size_analysis(x5, y5)
    @test fit_by_name(five, :quadratic).residual_dof == 2
    @test fit_by_name(five, :quadratic).thermodynamic_intercept ≈ 1.0 atol = 1e-10
    @test fit_by_name(five, :quadratic).leave_one_out.maximum_absolute_residual < 1e-10
    @test_throws ArgumentError finite_size_analysis([0.2, 0.1, 0.05], [1, 2, 3]; models = [:cubic])
end

@testset "Scientific size roles are explicit" begin
    candidates = [
        SizeCandidate("s3", (6, 4); particles = 8, shape_family = "rect", capabilities = [:spectrum, :tee], cost = 8),
        SizeCandidate("s1", (3, 3); particles = 3, shape_family = "square", capabilities = [:smoke, :spectrum], cost = 1),
        SizeCandidate(
            "s2", (4, 4);
            particles = 4,
            shape_family = "square",
            capabilities = [:spectrum, :twist, :modular, :tee],
            cost = 4,
            u1_charge_applicable = true,
            low_energy_subspace_validated = true,
            subspace_memory_required_bytes = 4_096,
            subspace_memory_available_bytes = 8_192,
        ),
        SizeCandidate("bad", (5, 5); particles = 5, shape_family = "square", capabilities = [:spectrum, :twist], cost = 2, complete = false),
    ]
    requirements = [
        RoleRequirement(:spectrum; minimum_count = 2, maximum_count = 2,
                        required_capabilities = [:spectrum], accepted_shape_families = ["square"]),
        RoleRequirement(:twist; minimum_count = 1, required_capabilities = [:twist]),
        RoleRequirement(:tee; minimum_count = 2, required_capabilities = [:tee]),
    ]
    assignment = assign_size_roles(candidates, requirements)
    @test assignment.all_requirements_satisfied
    @test [candidate.size_id for candidate in role_set(assignment, :spectrum)] == ["s1", "s2"]
    @test [candidate.size_id for candidate in role_set(assignment, :twist)] == ["s2"]
    @test Set(candidate.size_id for candidate in role_set(assignment, :tee)) == Set(["s2", "s3"])
    @test isempty(role_set(assignment, :modular))
    @test_throws ArgumentError RoleRequirement(:unknown; minimum_count = 1)
end

@testset "Local projections and structure factors remain separate" begin
    identity2 = Matrix{ComplexF64}(I, 2, 2)
    operators = [
        ProjectedOperator("density-4", "density", "site", "L4", 4, identity2),
        ProjectedOperator("density-6", "density", "site", "L6", 6,
                          ComplexF64[1.01 0.002; 0.002 0.99]),
        ProjectedOperator("bond-6", "bond", "nearest-neighbor", "L6", 6,
                          ComplexF64[1.0 0.03im; -0.03im 1.0]),
    ]
    analysis = analyze_local_indistinguishability(operators)
    @test analysis.ground_dimension == 2
    @test analysis.worst_operator_id == "bond-6"
    @test length(analysis.families) == 2
    @test only(filter(record -> record.operator_id == "density-4", analysis.operators)).normalized_error == 0
    @test only(filter(record -> record.operator_id == "density-6", analysis.operators)).diagonal_spread ≈ 0.02
    @test length(analysis.size_series) == 2

    mislabeled = ProjectedOperator("sf", "order", "global", "L4", 4, identity2;
                                   analysis_role = :structure_factor)
    @test_throws ArgumentError analyze_local_indistinguishability([mislabeled])
    structure = analyze_structure_factor([
        StructureFactorPoint("sf4", "L4", 4, "(pi,pi)", 0.20; normalization = "per_site"),
        StructureFactorPoint("sf6", "L6", 6, "(pi,pi)", 0.15; normalization = "per_site"),
    ])
    @test structure.analysis_role == :structure_factor
    @test only(structure.series).deltas[1].delta_value ≈ -0.05
end

@testset "Twist transport and adaptive refinement" begin
    basis0 = Matrix{ComplexF64}(I, 2, 2)
    basis1 = basis0[:, [2, 1]]
    tracked = track_twist_path([0.0, 1.0], [basis0, basis1]; gaps = [0.5, 0.4])
    @test tracked.subspace_dimension == 2
    @test tracked.edges[1].minimum_singular_value ≈ 1.0
    @test tracked.edges[1].permutation == [2, 1]
    @test tracked.edges[1].minimum_endpoint_gap == 0.4
    @test tracked.return_permutation == [2, 1]

    rotating_basis(parameter) = reshape(ComplexF64[cos(parameter), sin(parameter)], 2, 1)
    refined = adaptive_twist_tracking(
        [0.0, pi / 2],
        parameter -> (basis = rotating_basis(parameter), gap = 1.0);
        minimum_singular_value = 0.8,
        maximum_principal_angle = 0.7,
        maximum_refinement_rounds = 4,
    )
    @test refined.convergence_receipt.converged
    @test refined.initial_parameters == [0.0, pi / 2]
    @test length(refined.refined_parameters) > length(refined.initial_parameters)
    @test !isempty(refined.refinement_actions)
    @test :small_overlap_singular_value in refined.refinement_actions[1].reasons
    @test refined.tracking.minimum_singular_value >= 0.8

    gap_blocked = adaptive_twist_tracking(
        [0.0, 1.0],
        parameter -> (basis = reshape(ComplexF64[1, 0], 2, 1), gap = 0.01);
        minimum_gap = 0.1,
        maximum_refinement_rounds = 1,
    )
    @test !gap_blocked.convergence_receipt.converged
    @test gap_blocked.convergence_receipt.stopping_reason == :maximum_refinement_rounds
    @test :small_gap in gap_blocked.refinement_actions[1].reasons
end

@testset "MES minima clustering is deterministic and payload-backed" begin
    restarts = [
        MESRestart(4, 0.50, [2.0, 0.0]; converged = false, payload_reference = "restarts.jsonl#4"),
        MESRestart(0, 0.10, [0.01, 0.0]; payload_reference = "restarts.jsonl#0"),
        MESRestart(1, 0.11, [2pi - 0.01, 0.0]; payload_reference = "restarts.jsonl#1"),
        MESRestart(2, 0.20, [1.0, 1.0]; payload_reference = "restarts.jsonl#2"),
        MESRestart(3, 0.205, [1.03, 1.0]; payload_reference = "restarts.jsonl#3"),
    ]
    clustered = cluster_mes_minima(
        restarts;
        objective_tolerance = 0.02,
        coordinate_tolerance = 0.05,
        periods = [2pi, nothing],
        require_complete_features = false,
        allow_legacy_coordinate_only = true,
    )
    @test length(clustered.clusters) == 2
    @test clustered.clusters[1].member_restart_indices == [0, 1]
    @test clustered.clusters[2].member_restart_indices == [2, 3]
    @test clustered.clusters[1].representative_restart_index == 0
    @test clustered.clusters[1].member_payload_references == ["restarts.jsonl#0", "restarts.jsonl#1"]
    @test only(clustered.excluded).restart_index == 4
    replayed = cluster_mes_minima(
        reverse(restarts);
        objective_tolerance = 0.02,
        coordinate_tolerance = 0.05,
        periods = [2pi, nothing],
        require_complete_features = false,
        allow_legacy_coordinate_only = true,
    )
    @test [cluster.member_restart_indices for cluster in replayed.clusters] ==
          [cluster.member_restart_indices for cluster in clustered.clusters]
    @test coordinate_distance([0.01], [2pi - 0.01]; periods = [2pi]) ≈ 0.02
    @test_throws ArgumentError MESRestart(9, 0.0, [0.0]; payload_reference = "")
end

@testset "Every complete MES basis and cross-cut pair is retained" begin
    cut_x = [
        MESCandidate("a1", "c1", "x", 0.10, [1, 0]; converged = true, reproducible = true, reproduction_error = 0.0),
        MESCandidate("a2", "c1", "x", 0.11, [1, 0.01]; converged = true, reproducible = true, reproduction_error = 0.0),
        MESCandidate("b", "c2", "x", 0.20, [0, 1]; converged = true, reproducible = true, reproduction_error = 0.0),
        MESCandidate("c", "c3", "x", 0.30, [1, 1]; converged = true, reproducible = true, reproduction_error = 0.0),
    ]
    x_branches = enumerate_mes_bases(
        cut_x; ground_dimension = 2, maximum_reproduction_error = 1e-10,
    )
    @test x_branches.candidate_combination_count == 6
    @test x_branches.complete_branch_count == 1
    @test count(record -> record.reason == :repeated_minimum_cluster, x_branches.rejected) == 1
    @test [branch.branch_id for branch in x_branches.branches] == ["mes-branch-0001"]
    @test only(x_branches.branches).scientifically_verified

    cut_y = [
        MESCandidate("u", "d1", "y", 0.1, [1, 1]; converged = true, reproducible = true, reproduction_error = 0.0),
        MESCandidate("v", "d2", "y", 0.2, [1, -1]; converged = true, reproducible = true, reproduction_error = 0.0),
    ]
    y_branches = enumerate_mes_bases(
        cut_y; ground_dimension = 2, maximum_reproduction_error = 1e-10,
    )
    paired = pair_cross_cut_branches(
        x_branches.branches,
        y_branches.branches;
        minimum_overlap_singular_value = 1e-8,
    )
    @test length(paired.pairs) == 1
    @test length(paired.valid_pairs) == 1
    @test length(paired.raw_modular_children) == 1
    @test all(child.raw_overlap == only(filter(pair -> pair.pair_id == child.parent_pair_id, paired.pairs)).raw_overlap
              for child in paired.raw_modular_children)
end

@testset "Blind Modular alignment preserves evidence layers" begin
    canonical_s = ComplexF64[1 1; 1 -1] / sqrt(2)
    raw = Diagonal(ComplexF64[im, -1]) * canonical_s[[2, 1], [2, 1]] *
          Diagonal(ComplexF64[-im, 1])
    aligned = blind_modular_alignment(
        raw;
        row_labels = ["e", "1"],
        column_labels = ["e", "1"],
        vacuum_row_label = "1",
        vacuum_column_label = "1",
    )
    @test aligned.raw == raw
    @test aligned.raw !== aligned.blind_aligned
    @test replay_blind_alignment(raw, aligned.blind_receipt) ≈ aligned.blind_aligned
    @test aligned.blind_receipt.target_used == false
    @test aligned.postseal_benchmark_aligned === nothing
    @test aligned.lowdin !== nothing
    @test aligned.polar !== nothing
    vacuum_row_index = only(findall(==("1"), aligned.blind_receipt.row_labels_aligned))
    vacuum_column_index = only(findall(==("1"), aligned.blind_receipt.column_labels_aligned))
    @test all(abs(imag(value)) < 1e-12 && real(value) >= -1e-12
              for value in aligned.blind_aligned[vacuum_row_index, :])
    @test all(abs(imag(value)) < 1e-12 && real(value) >= -1e-12
              for value in aligned.blind_aligned[:, vacuum_column_index])
end

@testset "Modular quality separates raw and aligned criteria" begin
    s_matrix = ComplexF64[1 1; 1 -1] / sqrt(2)
    raw = Diagonal(ComplexF64[1, im]) * s_matrix
    quality = evaluate_modular_quality(raw, s_matrix; lowdin_matrix = s_matrix, polar_matrix = s_matrix)
    @test !hasproperty(quality.raw_metrics, :symmetry_residual)
    @test hasproperty(quality.aligned_metrics, :symmetry_residual)
    @test quality.aligned_metrics.symmetry_residual == 0
    @test quality.finite_size_grade == :A
    @test quality.status == :pass

    identity_gauge = ReversibleGauge([1, 2], [1, 2], ComplexF64[1, 1], ComplexF64[1, 1])
    comparison = compare_modular_sizes([
        (size_id = "L4", matrix = s_matrix, gauge = identity_gauge),
        (size_id = "L6", matrix = s_matrix, gauge = identity_gauge),
    ])
    @test only(comparison.comparisons).normalized_frobenius_distance == 0
    @test only(comparison.comparisons).gauge_class == :reversible_permutations_and_phases
    @test_throws ArgumentError ReversibleGauge([1, 2], [1, 2], ComplexF64[1, 2], ComplexF64[1, 1])
end

@testset "Verlinde evaluation retains every safe vacuum branch" begin
    s_matrix = ComplexF64[1 1; 1 -1] / sqrt(2)
    result = evaluate_verlinde_branches(s_matrix; vacuum_candidates = [2, 1])
    @test result.safe_vacua == [1, 2]
    @test length(result.branches) == 2
    @test result.all_safe_branches_retained
    @test all(branch.integrality_residual < 1e-10 for branch in result.branches)
    @test all(size(branch.fusion_coefficients) == (2, 2, 2) for branch in result.branches)
    @test all(branch.identity_consistent for branch in result.branches)
    @test all(branch.commutative && branch.associative for branch in result.branches)
    @test all(branch.conjugation_consistent for branch in result.branches)
    @test all(branch.negative_leakage < 1e-10 for branch in result.branches)
    @test length(unique(branch.fusion_ring_isomorphism_class for branch in result.branches)) == 1

    unsafe = evaluate_verlinde_branches(Matrix{ComplexF64}(I, 2, 2))
    @test isempty(unsafe.branches)
    @test [record.vacuum_index for record in unsafe.unsafe_vacua] == [1, 2]
end

@testset "Version-independent fusion envelopes replay every branch" begin
    matrix = ComplexF64[1 1; 1 -1] / sqrt(2)
    encoded = Dict("real" => [real.(matrix[i, :]) for i in axes(matrix, 1)],
                   "imag" => [imag.(matrix[i, :]) for i in axes(matrix, 1)])
    metadata = Dict("artifact_id" => "fusion.anonymous", "run_id" => "test-run",
                    "model_snapshot_sha256" => repeat("a", 64))
    for kind in ("modular-s-v1", "modular-s-v2")
        source_data = kind == "modular-s-v1" ?
            Dict{String, Any}("result_matrix" => encoded, "gauge_record" => Dict("ordering" => "recorded"), "quality_status" => "PASS") :
            Dict{String, Any}("matrix_records" => Dict("blind_convention_aligned" => Dict("matrix" => encoded, "transformation_replay_status" => "PASS")),
                             "branch_pair" => Dict("pairing_status" => "BLIND_VALID", "conditioning" => Dict("status" => "ACCEPTABLE")),
                             "quality_evaluations" => [Dict("matrix_role" => "blind_convention_aligned", "status" => "PASS")],
                             "blind_alignment_receipt" => Dict("status" => "ALIGNED", "alignment_replay_status" => "PASS"), "quality_status" => "PASS")
        source = Dict{String, Any}("artifact_type" => kind, "artifact_id" => "modular-s.anonymous",
            "model_snapshot_sha256" => repeat("a", 64), "run_id" => "test-run", "method" => "ed",
            "status" => "COMPLETED", "data" => source_data)
        binding = Dict("artifact" => source, "path" => "lattice_numerics/work/anonymous/ed/test-run/outputs/s.json", "sha256" => repeat("b", 64))
        result = build_fusion_rules_artifact(binding; metadata, size_id = "size-1")
        @test result["data"]["outcome"] == "AVAILABLE"
        @test length(result["data"]["branches"]) == 2
        @test result["data"]["candidate_vacua"] == [0, 1]
        @test validate_fusion_rules_artifact(result, source)
        @test result["data"]["request_state"] == Dict("applicable" => true, "evaluated" => true)
        @test length(result["numerical_controls"]) == 4
        @test all(control["semantic_role"] == "search_control" for control in result["numerical_controls"])
        # Historical controls remain replayable, but cannot override request state.
        legacy = deepcopy(result)
        delete!(legacy["data"], "request_state")
        for control in legacy["numerical_controls"]
            control["semantic_role"] = "physical_scope"
        end
        append!(legacy["numerical_controls"], [
            Dict("name" => "fusion_applicable", "semantic_role" => "physical_scope", "value" => true),
            Dict("name" => "fusion_evaluated", "semantic_role" => "physical_scope", "value" => true),
        ])
        @test validate_fusion_rules_artifact(legacy, source)
        contradictory = deepcopy(result)
        push!(contradictory["numerical_controls"],
            Dict("name" => "fusion_evaluated", "semantic_role" => "physical_scope", "value" => false))
        @test_throws ErrorException validate_fusion_rules_artifact(contradictory, source)
        changed_request = deepcopy(result)
        changed_request["data"]["request_state"]["evaluated"] = false
        @test_throws ErrorException validate_fusion_rules_artifact(changed_request, source)
        wrong_role = deepcopy(result)
        wrong_role["numerical_controls"][1]["semantic_role"] = "physical_scope"
        @test_throws ErrorException validate_fusion_rules_artifact(wrong_role, source)
        @test all(!haskey(branch, "fusion_coefficients") for branch in result["data"]["branches"])
        forged = deepcopy(result)
        forged["data"]["branches"][1]["rounded_fusion_table"][1][1][1] = 2
        @test_throws ErrorException validate_fusion_rules_artifact(forged, source)
        missing_branch = deepcopy(result)
        pop!(missing_branch["data"]["branches"])
        @test_throws ErrorException validate_fusion_rules_artifact(missing_branch, source)
        pending = build_fusion_rules_artifact(binding; metadata, size_id = "size-1", evaluated = false)
        @test pending["data"]["outcome"] == "UNRESOLVED"
        @test validate_fusion_rules_artifact(pending, source)
        excluded = build_fusion_rules_artifact(binding; metadata, size_id = "size-1", applicable = false)
        @test excluded["data"]["outcome"] == "NOT_APPLICABLE"
        @test validate_fusion_rules_artifact(excluded, source)
        bad_binding = deepcopy(binding)
        value = kind == "modular-s-v1" ? bad_binding["artifact"]["data"]["result_matrix"] :
            bad_binding["artifact"]["data"]["matrix_records"]["blind_convention_aligned"]["matrix"]
        value["real"][1][1] += 0.2
        failed = build_fusion_rules_artifact(bad_binding; metadata, size_id = "size-1")
        @test failed["data"]["outcome"] == "UNAVAILABLE"
        @test all(!haskey(branch, "rounded_fusion_table") for branch in failed["data"]["branches"])
        @test validate_fusion_rules_artifact(failed, bad_binding["artifact"])
        if kind == "modular-s-v2"
            adjusted = deepcopy(binding)
            adjusted["artifact"]["data"]["matrix_records"]["polar_unitary"] = deepcopy(adjusted["artifact"]["data"]["matrix_records"]["blind_convention_aligned"])
            push!(adjusted["artifact"]["data"]["quality_evaluations"], Dict("matrix_role" => "polar_unitary", "status" => "PASS"))
            diagnostic = build_fusion_rules_artifact(adjusted; metadata, size_id = "size-1",
                source_s_matrix_locator = "/data/matrix_records/polar_unitary/matrix")
            @test diagnostic["data"]["outcome"] == "DIAGNOSTIC_ONLY"
            @test validate_fusion_rules_artifact(diagnostic, adjusted["artifact"])
            unresolved = deepcopy(binding)
            unresolved["artifact"]["data"]["blind_alignment_receipt"]["status"] = "AMBIGUOUS"
            @test build_fusion_rules_artifact(unresolved; metadata, size_id = "size-1")["data"]["outcome"] == "UNRESOLVED"
        end
    end
    absent = build_fusion_rules_artifact(; metadata, size_id = "size-1")
    @test absent["data"]["outcome"] == "INSUFFICIENT_DATA"
    @test validate_fusion_rules_artifact(absent)
end

@testset "Nine anonymous objects retain every valid unclassified fusion table" begin
    n = 9
    matrix = [cis(2pi * a * b / n) / sqrt(n) for a in 0:n-1, b in 0:n-1]
    result = evaluate_verlinde_branches(matrix)
    @test length(result.branches) == n
    for branch in result.branches
        @test branch.status == :pass
        @test branch.fusion_ring_isomorphism_class === nothing
        vacuum = branch.vacuum_index - 1
        # The Fourier sum gives this table directly, independently of classification.
        @test all(branch.rounded_fusion_coefficients[a+1, b+1, c+1] ==
            Int(c == mod(a + b - vacuum, n)) for a in 0:n-1, b in 0:n-1, c in 0:n-1)
    end
    encoded = Dict("real" => [real.(matrix[i, :]) for i in 1:n],
                   "imag" => [imag.(matrix[i, :]) for i in 1:n])
    source = Dict{String, Any}("artifact_type" => "modular-s-v1", "artifact_id" => "s.anonymous-nine",
        "model_snapshot_sha256" => repeat("a", 64), "run_id" => "test-run", "method" => "ed",
        "status" => "COMPLETED", "data" => Dict("result_matrix" => encoded,
            "gauge_record" => Dict("ordering" => "recorded"), "quality_status" => "PASS"))
    binding = Dict("artifact" => source, "path" => "lattice_numerics/work/anonymous/ed/test-run/outputs/s.json", "sha256" => repeat("b", 64))
    metadata = Dict("artifact_id" => "fusion.anonymous-nine", "run_id" => "test-run",
        "model_snapshot_sha256" => repeat("a", 64))
    artifact = build_fusion_rules_artifact(binding; metadata, size_id = "size-nine")
    @test artifact["data"]["outcome"] == "AVAILABLE"
    @test length(artifact["data"]["branches"]) == n
    @test all(branch["status"] == "PASS" && branch["fusion_ring_isomorphism_class"] === nothing &&
        haskey(branch, "rounded_fusion_table") for branch in artifact["data"]["branches"])
    @test validate_fusion_rules_artifact(artifact, source)
    false_class = deepcopy(artifact)
    false_class["data"]["branches"][1]["fusion_ring_isomorphism_class"] = "invented-class"
    @test_throws ErrorException validate_fusion_rules_artifact(false_class, source)
end

@testset "Benchmark eligibility is scoped by scientific role" begin
    common_checks = [
        ScientificCheck("model", :MODEL_IDENTITY, "model-A", :pass),
        ScientificCheck("ground", :GROUND_GROUP, "spectrum-A", :pass),
        ScientificCheck("gap", :ISOLATION_GAP, "spectrum-A", :pass),
        ScientificCheck("tail", :SPECTRUM_TAIL, "spectrum-A", :fail;
                        detail = "auxiliary tail residual is large"),
        ScientificCheck("mes", :MES_PARENT, "mes-A", :pass),
        ScientificCheck("modular", :MODULAR_PARENT, "modular-A", :pass),
        ScientificCheck("benchmark", :BENCHMARK_MODULAR, "modular-A", :pass),
    ]
    modular = benchmark_eligibility(
        "benchmark-modular-A",
        profile_requirements(:BENCHMARK_MODULAR),
        common_checks,
    )
    @test modular.eligibility_status == :eligible
    @test isempty(modular.blocking_checks)
    @test only(filter(check -> check.role == :SPECTRUM_TAIL, modular.unrelated_checks)).status == :fail

    failed_gap_checks = [
        check.role == :ISOLATION_GAP ?
            ScientificCheck("gap", :ISOLATION_GAP, "spectrum-A", :fail;
                            detail = "first excluded state residual failed") : check
        for check in common_checks
    ]
    blocked = benchmark_eligibility(
        "benchmark-modular-B",
        profile_requirements(:BENCHMARK_MODULAR),
        failed_gap_checks,
    )
    @test blocked.eligibility_status == :ineligible
    @test any(check -> check.role == :ISOLATION_GAP && check.check_id == "gap", blocked.blocking_checks)

    missing = benchmark_eligibility(
        "benchmark-missing-parent",
        [:MODEL_IDENTITY, :MES_PARENT],
        [ScientificCheck("model", :MODEL_IDENTITY, "model-A", :pass)],
    )
    @test missing.eligibility_status == :ineligible
    @test only(filter(check -> check.role == :MES_PARENT, missing.blocking_checks)).status == :missing
    @test profile_requirements(:BENCHMARK_SPECTRUM) |> roles -> :SPECTRUM_TAIL in roles
end
