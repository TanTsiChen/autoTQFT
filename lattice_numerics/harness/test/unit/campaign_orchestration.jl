using Test

const CAMPAIGN_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))

isdefined(@__MODULE__, :SpectrumMetrics) ||
    include(joinpath(CAMPAIGN_HARNESS_ROOT, "src", "campaign", "SpectrumMetrics.jl"))
isdefined(@__MODULE__, :FiniteSizeScaling) ||
    include(joinpath(CAMPAIGN_HARNESS_ROOT, "src", "campaign", "FiniteSizeScaling.jl"))
isdefined(@__MODULE__, :Feasibility) ||
    include(joinpath(CAMPAIGN_HARNESS_ROOT, "src", "campaign", "Feasibility.jl"))
isdefined(@__MODULE__, :SpectrumSeries) ||
    include(joinpath(CAMPAIGN_HARNESS_ROOT, "src", "campaign", "SpectrumSeries.jl"))

using .SpectrumMetrics
using .FiniteSizeScaling
using .Feasibility
using .SpectrumSeries

function _campaign_candidate(
    size_id,
    cycle,
    sector_dimension;
    shape_family = "square",
    commensurability_class = "even",
    implementation_available = true,
    charge_integral = true,
    sector_bound_verified = true,
)
    return FeasibilityCandidate(
        size_id,
        (round(Int, cycle), round(Int, cycle));
        particle_count = 4,
        shape_family = shape_family,
        commensurability_class = commensurability_class,
        shortest_noncontractible_cycle = cycle,
        full_hilbert_dimension = 100_000,
        largest_sector_dimension = sector_dimension,
        sector_bound_verified = sector_bound_verified,
        bytes_per_amplitude = 16,
        krylov_vector_count = 5,
        stored_state_count = 2,
        krylov_iteration_limit = 50,
        implementation_available = implementation_available,
        charge_integral = charge_integral,
    )
end

function _campaign_spectrum_result(q)
    energies = q == 1 ? [0.0, 1.0, 2.0] :
               q == 2 ? [0.0, 0.02, 1.0, 2.0] :
               q == 3 ? [0.0, 0.01, 0.02, 1.0, 2.0] :
               throw(ArgumentError("test helper supports q=1,2,3"))
    residuals = fill(1e-4, length(energies))
    return analyze_spectrum(
        energies,
        residuals;
        q = q,
        requested_state_count = length(energies),
        converged_state_count = length(energies),
        enumerated_sectors = ["all"],
        expected_sectors = ["all"],
    )
end

function _campaign_size_point(
    linear_size,
    q;
    size_id = "L$(linear_size)",
    lattice_size = (linear_size, linear_size),
    particle_count = 4,
    shape_family = "square",
    shortest_cycle = linear_size,
    aspect_ratio = 1.0,
)
    result = _campaign_spectrum_result(q)
    return SpectrumSizePoint(
        size_id,
        lattice_size,
        result;
        particle_count = particle_count,
        shortest_noncontractible_cycle = shortest_cycle,
        aspect_ratio = aspect_ratio,
        shape_family = shape_family,
        spectrum_state_count = q + 2,
        sector_signature = ["sector-$index" for index in 1:q],
        spectrum_artifact_id = "spectrum-$size_id",
        ground_space_artifact_id = "ground-$size_id",
        symmetry_fingerprint_artifact_id = "symmetry-$size_id",
    )
end

function _campaign_binding(from, to; residual = 1e-9, status = :pass)
    return SectorCorrespondenceBinding(
        from,
        to;
        transformation_kind = :point_group,
        residual = residual,
        status = status,
        derivation = "replayed measured point-group fingerprint",
    )
end

@testset "Deterministic feasibility estimates and operational receipts" begin
    @test fixed_particle_dimension(4, 2) == 6
    @test fixed_particle_dimension(4, 2; statistics = :boson) == 10
    @test fixed_particle_dimension(2, 3; statistics = :fermion) == 0
    @test_throws ArgumentError fixed_particle_dimension(4, 2; statistics = :anyon)

    feasible_small = _campaign_candidate("small", 4, 100)
    feasible_large = _campaign_candidate("large", 6, 200)
    conservative = _campaign_candidate("conservative", 5.5, 150; sector_bound_verified = false)
    too_large = _campaign_candidate("too-large", 7, 1_000)
    missing_dependency = _campaign_candidate("missing-dependency", 5, 100;
                                             implementation_available = false)
    invalid_charge = _campaign_candidate("invalid-charge", 5.2, 100; charge_integral = false)
    wrong_shape = _campaign_candidate("rectangular", 8, 80; shape_family = "rectangular")
    candidates = [
        feasible_small,
        feasible_large,
        conservative,
        too_large,
        missing_dependency,
        invalid_charge,
        wrong_shape,
    ]
    budget = ResourceBudget(
        50_000;
        maximum_sector_dimension = 500,
        maximum_state_storage_bytes = 10_000,
        maximum_work_units = 20_000,
        probe_id = "probe-2026-08-19",
    )

    estimate = resource_estimate(feasible_small)
    @test feasible_small.uses_krylov_basis
    @test estimate.uses_krylov_basis
    @test estimate.vector_bytes == 1_600
    @test estimate.krylov_bytes == 8_000
    @test estimate.state_storage_bytes == 3_200
    @test estimate.total_memory_bytes == 12_800
    @test estimate.work_units == 5_000
    @test estimate.formulas.vector_bytes == "largest_working_dimension * bytes_per_amplitude"

    @test evaluate_feasibility(feasible_small, budget).status == :FEASIBLE
    @test evaluate_feasibility(too_large, budget).status == :RESOURCE_UNAVAILABLE
    @test evaluate_feasibility(missing_dependency, budget).status == :DEPENDENCY_MISSING
    invalid = evaluate_feasibility(invalid_charge, budget)
    @test invalid.status == :UNRESOLVED
    @test invalid.physical_conclusion == :not_applicable
    conservative_receipt = evaluate_feasibility(conservative, budget)
    @test conservative_receipt.status == :FEASIBLE
    @test conservative_receipt.estimate.sector_bound == :conservative_upper_bound
    @test only(filter(check -> check.check_id == :sector_bound_provenance,
                      conservative_receipt.checks)).status == :conservative_bound

    selection = select_feasible_candidates(
        reverse(candidates),
        budget;
        minimum_selected = 2,
        maximum_selected = 2,
        accepted_shape_families = ["square"],
        accepted_commensurability_classes = ["even"],
        ordering = :largest_cycle_first,
    )
    @test selection.satisfied
    @test selection.selected_size_ids == ["large", "conservative"]
    @test selection.ranking_metric ==
          :shortest_noncontractible_cycle_within_shape_and_commensurability_family
    @test :global_selection_capacity in
          only(filter(decision -> decision.size_id == "small", selection.decisions)).reasons
    @test :shape_family_rejected in
          only(filter(decision -> decision.size_id == "rectangular", selection.decisions)).reasons
    @test :resource_unavailable in
          only(filter(decision -> decision.size_id == "too-large", selection.decisions)).reasons
    replay = select_feasible_candidates(
        candidates,
        budget;
        minimum_selected = 2,
        maximum_selected = 2,
        accepted_shape_families = ["square"],
        accepted_commensurability_classes = ["even"],
    )
    @test replay.selected_size_ids == selection.selected_size_ids
    @test_throws ArgumentError ResourceBudget(-1; probe_id = "bad")
end

@testset "Shape selection is explicit and shortest-cycle ordered" begin
    points = [
        _campaign_size_point(6, 2),
        _campaign_size_point(4, 2),
        _campaign_size_point(5, 2),
        _campaign_size_point(8, 2; size_id = "rect", lattice_size = (8, 4),
                             shape_family = "rectangular", shortest_cycle = 4,
                             aspect_ratio = 2.0),
    ]
    policy = ShapeSelectionPolicy("square"; maximum_aspect_ratio = 1.1,
                                  minimum_shortest_cycle = 4, minimum_point_count = 3)
    receipt = select_shape_series(points, policy)
    @test receipt.satisfied
    @test receipt.selected_size_ids == ["L4", "L5", "L6"]
    @test receipt.shortest_cycle_sequence == [4.0, 5.0, 6.0]
    @test receipt.geometry_metric == :shortest_noncontractible_cycle
    rect_decision = only(filter(decision -> decision.size_id == "rect", receipt.decisions))
    @test Set(rect_decision.reasons) == Set([:shape_family_rejected, :aspect_ratio_exceeded])

    duplicate_cycle = _campaign_size_point(
        5,
        2;
        size_id = "duplicate-cycle",
        shortest_cycle = 4,
    )
    strict = select_shape_series([_campaign_size_point(4, 2), duplicate_cycle],
                                 ShapeSelectionPolicy("square"; maximum_aspect_ratio = 1.1,
                                                      minimum_point_count = 2))
    @test !strict.satisfied
    @test only(filter(decision -> decision.size_id == "duplicate-cycle",
                      strict.decisions)).reasons == [:shortest_cycle_not_strictly_increasing]
end

@testset "Commensurability explains measured dimension patterns" begin
    patterned_points = [
        _campaign_size_point(4, 2),
        _campaign_size_point(5, 3),
        _campaign_size_point(6, 2),
        _campaign_size_point(7, 3),
    ]
    analysis = analyze_commensurability(
        patterned_points;
        candidate_periods = [4, 2, 3],
        minimum_support_count = 4,
    )
    @test analysis.status == :validated
    @test analysis.tested_periods == [2, 3, 4]
    @test analysis.tested_variables == collect(COMMENSURABILITY_VARIABLES)
    @test analysis.selected_period == 2
    @test analysis.selected_variable == :L1_mod_p
    @test analysis.support_count == 4
    @test analysis.supporting_size_ids == ["L4", "L5", "L6", "L7"]
    @test isempty(analysis.unresolved_cases)
    @test length(analysis.trials) == 12
    dimension = analyze_dimension_consistency(patterned_points, analysis)
    @test dimension.status == :validated_commensurability_pattern
    @test dimension.candidate_dimensions == [2, 3]
    @test dimension.selected_dimension === nothing

    partial_points = patterned_points[1:3]
    partial = analyze_commensurability(
        partial_points;
        candidate_periods = [2, 3],
        minimum_support_count = 4,
    )
    @test partial.status == :partial
    @test partial.support_count == 2
    @test analyze_dimension_consistency(partial_points, partial).status == :partially_consistent

    exact_points = [_campaign_size_point(size, 2) for size in 4:7]
    exact = analyze_commensurability(exact_points; candidate_periods = [2, 3])
    @test exact.status == :not_applicable
    exact_dimension = analyze_dimension_consistency(exact_points, exact)
    @test exact_dimension.status == :exact_across_sizes
    @test exact_dimension.selected_dimension == 2
end

@testset "Spectrum series orchestrates shape, sectors, and finite-size fits" begin
    points = [
        _campaign_size_point(7, 3),
        _campaign_size_point(4, 2),
        _campaign_size_point(6, 2),
        _campaign_size_point(5, 3),
        _campaign_size_point(8, 2; size_id = "rect", lattice_size = (8, 4),
                             shape_family = "rectangular", shortest_cycle = 4,
                             aspect_ratio = 2.0),
    ]
    policy = ShapeSelectionPolicy(
        "square";
        maximum_aspect_ratio = 1.1,
        minimum_shortest_cycle = 4,
        minimum_point_count = 4,
    )
    bindings = [
        _campaign_binding("L4", "L6"),
        _campaign_binding("L5", "L7"),
    ]
    series = build_spectrum_series(
        points;
        shape_policy = policy,
        candidate_periods = [2, 3, 4],
        sector_correspondences = bindings,
        minimum_commensurability_support = 4,
        sector_residual_tolerance = 1e-3,
    )
    @test series.selected_size_ids == ["L4", "L5", "L6", "L7"]
    @test series.shape_selection.satisfied
    @test series.commensurability.status == :validated
    @test series.dimension_consistency.status == :validated_commensurability_pattern
    @test series.sector_consistency.grouped_by_commensurability
    @test series.sector_consistency.grouping == :commensurability_class
    @test series.sector_consistency.expected_edges == [("L4", "L6"), ("L5", "L7")]
    @test series.sector_consistency.status == :pass
    @test series.coverage_complete
    @test series.outcome == :stable
    @test series.evidence_grade == :strong
    @test length(series.size_points) == 4
    @test Set(record.metric for record in series.finite_size_analyses) ==
          Set([:splitting, :delta_upper, :gap, :gap_lower, :ratio, :ratio_upper])
    @test all(record.analysis.mode == :quantitative for record in series.finite_size_analyses)
    @test all(record.analysis.quantitative_ready for record in series.finite_size_analyses)
    @test all(all(fit.residual_dof >= 2 for fit in record.analysis.fits)
              for record in series.finite_size_analyses)
    @test only(filter(decision -> decision.size_id == "rect",
                      series.shape_selection.decisions)).accepted == false

    missing_link = build_spectrum_series(
        points;
        shape_policy = policy,
        candidate_periods = [2, 3, 4],
        sector_correspondences = bindings[1:1],
        minimum_commensurability_support = 4,
        sector_residual_tolerance = 1e-3,
    )
    @test missing_link.sector_consistency.status == :unresolved
    @test missing_link.outcome == :unresolved
    @test any(edge -> edge.reason == :missing_correspondence,
              missing_link.sector_consistency.edges)

    high_residual = build_spectrum_series(
        points;
        shape_policy = policy,
        candidate_periods = [2, 3, 4],
        sector_correspondences = [bindings[1], _campaign_binding("L5", "L7"; residual = 0.1)],
        minimum_commensurability_support = 4,
        sector_residual_tolerance = 1e-3,
    )
    @test high_residual.sector_consistency.status == :fail
    @test high_residual.outcome == :inconsistent

    replay = build_spectrum_series(
        reverse(points);
        shape_policy = policy,
        candidate_periods = [4, 3, 2],
        sector_correspondences = reverse(bindings),
        minimum_commensurability_support = 4,
        sector_residual_tolerance = 1e-3,
    )
    @test replay.selected_size_ids == series.selected_size_ids
    @test replay.commensurability.selected_period == series.commensurability.selected_period
    @test replay.sector_consistency.expected_edges == series.sector_consistency.expected_edges
end

@testset "Exact-dimension series and q=1 scaling remain honest" begin
    points = [_campaign_size_point(size, 1) for size in 4:7]
    bindings = [_campaign_binding("L4", "L5"), _campaign_binding("L5", "L6"),
                _campaign_binding("L6", "L7")]
    series = build_spectrum_series(
        points;
        shape_policy = ShapeSelectionPolicy("square"; maximum_aspect_ratio = 1.1,
                                            minimum_point_count = 4),
        candidate_periods = [2, 3],
        sector_correspondences = bindings,
    )
    @test series.commensurability.status == :not_applicable
    @test series.dimension_consistency.status == :exact_across_sizes
    @test series.dimension_consistency.selected_dimension == 1
    @test !series.sector_consistency.grouped_by_dimension
    @test series.sector_consistency.grouping == :shape_sequence
    @test series.sector_consistency.status == :pass
    @test series.outcome == :stable
    @test !(:ratio in [record.metric for record in series.finite_size_analyses])
    @test !(:ratio_upper in [record.metric for record in series.finite_size_analyses])
end
