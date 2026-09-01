module ModularSeriesTests

using LinearAlgebra
using Test

const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))

module SeriesHarness
const SERIES_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
include(joinpath(SERIES_HARNESS_ROOT, "src", "topology", "ModularQuality.jl"))
include(joinpath(SERIES_HARNESS_ROOT, "src", "topology", "ModularSeries.jl"))
end

using .SeriesHarness.ModularQuality: ReversibleGauge
using .SeriesHarness.ModularSeries: assemble_modular_data_series,
    compare_modular_t_sizes, modular_data_series_envelope

identity_gauge(dimension) = ReversibleGauge(
    collect(1:dimension),
    collect(1:dimension),
    ones(ComplexF64, dimension),
    ones(ComplexF64, dimension),
)

function size_record(
    size_id,
    metric,
    sites;
    family = "square",
    s_matrix = nothing,
    s_gauge = nothing,
    s_matrix_role = "blind_convention_aligned",
    t_candidates = Any[],
    fusion_classes = String[],
)
    return (
        size_id = size_id,
        shape_family_id = family,
        size_metric_value = metric,
        N_sites = sites,
        s_matrix = s_matrix,
        s_gauge = s_gauge,
        s_matrix_role = s_matrix_role,
        t_candidates = t_candidates,
        fusion_classes = fusion_classes,
    )
end

function t_candidate(
    id, matrix;
    mode = "DIRECT",
    permutation = collect(1:size(matrix, 1)),
    alignment_receipt_id = "alignment.$(id)",
)
    return (
        candidate_id = id,
        matrix = matrix,
        anyon_permutation = permutation,
        comparison_mode = mode,
        alignment_contract = "shared_anyon_labeling_v1",
        alignment_receipt_id = alignment_receipt_id,
    )
end

function all_numbers_finite(value)
    if value isa Complex
        return isfinite(real(value)) && isfinite(imag(value))
    elseif value isa Real
        return isfinite(value)
    elseif value isa AbstractDict || value isa NamedTuple
        return all(all_numbers_finite(child) for child in values(value))
    elseif value isa Tuple || value isa AbstractArray
        return all(all_numbers_finite, value)
    end
    return true
end

@testset "Modular series uses physical ordering and reversible S gauges" begin
    s_reference = ComplexF64[1 0; 0 -1]
    t_reference = ComplexF64[1 0; 0 im]
    phase = cis(0.37)
    swapped_gauge = ReversibleGauge(
        [2, 1], [2, 1], ComplexF64[1, 1], ComplexF64[1, 1],
    )
    larger = size_record(
        "size-6", 6.0, 36;
        s_matrix = ComplexF64[-1 0; 0 1],
        s_gauge = swapped_gauge,
        t_candidates = [t_candidate(
            "t-6", phase .* t_reference; mode = "PROJECTIVE",
        )],
        fusion_classes = ["z2-ring"],
    )
    smaller = size_record(
        "size-4", 4.0, 16;
        s_matrix = s_reference,
        s_gauge = identity_gauge(2),
        t_candidates = [t_candidate(
            "t-4", t_reference; mode = "PROJECTIVE",
        )],
        fusion_classes = ["z2-ring"],
    )

    data = assemble_modular_data_series([larger, smaller])
    replay = assemble_modular_data_series([smaller, larger])
    @test data == replay
    @test [record["size_id"] for record in data["per_size_records"]] ==
        ["size-4", "size-6"]
    @test data["size_metric"] == "shortest_noncontractible_cycle"
    @test data["shape_family_handling"] == "SEPARATE_COMPARISONS"
    @test data["outcome"] == "STABLE"
    @test isempty(data["t_unresolved_pairs"])
    @test data["t_tie_tolerance"] == 1e-12
    @test all_numbers_finite(data)

    s_comparison = only(data["s_comparisons"])
    @test s_comparison["left_size_id"] == "size-4"
    @test s_comparison["right_size_id"] == "size-6"
    @test s_comparison["matrix_role"] == "blind_convention_aligned"
    @test s_comparison["gauge_class"] ==
        "reversible_permutations_and_unit_phases"
    @test s_comparison["normalized_frobenius_distance"] <= 1e-14
    @test s_comparison["right_applied_gauge"]["row_permutation"] == [2, 1]

    t_comparison = only(data["t_comparisons"])
    @test t_comparison["comparison_mode"] == "PROJECTIVE"
    @test t_comparison["common_phase_treatment"] ==
        "ONE_GLOBAL_UNIT_PHASE_REMOVED"
    @test t_comparison["shared_anyon_permutation"] == [1, 2]
    @test t_comparison["normalized_frobenius_distance"] <= 1e-14
    @test t_comparison["status"] == "UNIQUE"

    fusion = only(data["fusion_comparisons"])
    @test fusion["common_canonical_classes"] == ["z2-ring"]
    @test fusion["status"] == "STABLE"
end

@testset "T comparison keeps all tied candidate correspondences" begin
    matrix = ComplexF64[1 0; 0 -1]
    left = size_record(
        "left", 4.0, 16;
        t_candidates = [
            t_candidate("left-a", matrix),
            t_candidate("left-b", matrix),
        ],
    )
    right = size_record(
        "right", 5.0, 25;
        t_candidates = [
            t_candidate("right-a", matrix),
            t_candidate("right-b", matrix),
        ],
    )
    result = compare_modular_t_sizes([right, left])
    replay = compare_modular_t_sizes([left, right])
    @test result == replay
    @test result.outcome == "AMBIGUOUS"
    @test length(result.comparisons) == 4
    @test all(comparison -> comparison["status"] == "TIED", result.comparisons)
    @test all(comparison -> comparison["tie_count"] == 4, result.comparisons)
    @test [
        (comparison["left_candidate_id"], comparison["right_candidate_id"])
        for comparison in result.comparisons
    ] == [
        ("left-a", "right-a"),
        ("left-a", "right-b"),
        ("left-b", "right-a"),
        ("left-b", "right-b"),
    ]
end

@testset "same-role S branches remain explicit across sizes" begin
    matrix = Matrix{ComplexF64}(I, 2, 2)
    function branched_record(size_id, metric, sites, branch_ids)
        return (
            size_id = size_id,
            shape_family_id = "square",
            size_metric_value = metric,
            N_sites = sites,
            s_records = Any[(
                matrix = matrix,
                gauge = identity_gauge(2),
                matrix_role = "blind_convention_aligned",
                record_id = branch_id,
            ) for branch_id in branch_ids],
            t_candidates = Any[],
            fusion_classes = String[],
        )
    end
    small = branched_record("small", 4.0, 16, ["small-a", "small-b"])
    large = branched_record("large", 6.0, 36, ["large-a", "large-b"])
    data = assemble_modular_data_series([large, small])
    @test data == assemble_modular_data_series([small, large])
    @test all(record -> record["s_status"] == "AMBIGUOUS", data["per_size_records"])
    @test length(data["s_comparisons"]) == 4
    @test Set((
        comparison["left_record_id"], comparison["right_record_id"],
    ) for comparison in data["s_comparisons"]) == Set([
        ("small-a", "large-a"), ("small-a", "large-b"),
        ("small-b", "large-a"), ("small-b", "large-b"),
    ])
end

@testset "T comparison distinguishes direct and one-global-phase modes" begin
    base = ComplexF64[1 0; 0 im]
    rotated = cis(0.51) .* base
    direct = compare_modular_t_sizes([
        size_record(
            "small", 4.0, 16;
            t_candidates = [t_candidate("small", base; mode = "DIRECT")],
        ),
        size_record(
            "large", 6.0, 36;
            t_candidates = [t_candidate("large", rotated; mode = "DIRECT")],
        ),
    ])
    projective = compare_modular_t_sizes([
        size_record(
            "small", 4.0, 16;
            t_candidates = [t_candidate("small", base; mode = "PROJECTIVE")],
        ),
        size_record(
            "large", 6.0, 36;
            t_candidates = [t_candidate("large", rotated; mode = "PROJECTIVE")],
        ),
    ])
    @test only(direct.comparisons)["normalized_frobenius_distance"] > 0.1
    @test only(projective.comparisons)["normalized_frobenius_distance"] <= 1e-14

    mismatched_labeling = compare_modular_t_sizes([
        size_record(
            "small", 4.0, 16;
            t_candidates = [t_candidate("small", base; permutation = [1, 2])],
        ),
        size_record(
            "large", 6.0, 36;
            t_candidates = [t_candidate("large", base; permutation = [2, 1])],
        ),
    ])
    @test mismatched_labeling.outcome == "UNRESOLVED"
    @test isempty(mismatched_labeling.comparisons)
    @test only(mismatched_labeling.unresolved_pairs)["reason"] ==
        "no shared anyon permutation and phase treatment"

    unresolved_series = assemble_modular_data_series([
        size_record(
            "small", 4.0, 16;
            t_candidates = [t_candidate("small", base; permutation = [1, 2])],
        ),
        size_record(
            "large", 6.0, 36;
            t_candidates = [t_candidate("large", base; permutation = [2, 1])],
        ),
    ])
    @test unresolved_series["outcome"] == "UNRESOLVED"
    @test only(unresolved_series["t_unresolved_pairs"])["status"] == "UNRESOLVED"
end

@testset "partial T size coverage cannot report a stable series" begin
    matrix = ComplexF64[1 0; 0 -1]
    data = assemble_modular_data_series([
        size_record(
            "small", 4.0, 16;
            t_candidates = [t_candidate("small", matrix)],
        ),
        size_record(
            "medium", 5.0, 25;
            t_candidates = [t_candidate("medium", matrix)],
        ),
        size_record("large", 6.0, 36),
    ])
    @test length(data["t_comparisons"]) == 1
    @test length(data["t_unresolved_pairs"]) == 2
    @test all(
        record -> record["status"] == "INSUFFICIENT_DATA",
        data["t_unresolved_pairs"],
    )
    @test data["outcome"] == "INSUFFICIENT_DATA"
    @test "large" in reduce(
        vcat,
        [String.(record["omitted_size_ids"]) for record in data["t_unresolved_pairs"]];
        init = String[],
    )
end

@testset "T rejects independent row and column gauge fields" begin
    forbidden_candidate = (
        candidate_id = "forbidden",
        matrix = Matrix{ComplexF64}(I, 2, 2),
        anyon_permutation = [1, 2],
        comparison_mode = "DIRECT",
        alignment_contract = "shared_anyon_labeling_v1",
        alignment_receipt_id = "alignment.forbidden",
        row_phases = ComplexF64[1, 1],
    )
    @test_throws ArgumentError compare_modular_t_sizes([
        size_record(
            "small", 4.0, 16;
            t_candidates = [forbidden_candidate],
        ),
    ])
end

@testset "Fusion comparisons use canonical classes and retain ambiguity" begin
    ambiguous = assemble_modular_data_series([
        size_record(
            "small", 4.0, 16;
            fusion_classes = ["class-a", "class-b"],
        ),
        size_record(
            "large", 6.0, 36;
            fusion_classes = ["class-b", "class-a"],
        ),
    ])
    comparison = only(ambiguous["fusion_comparisons"])
    @test comparison["common_canonical_classes"] == ["class-a", "class-b"]
    @test comparison["status"] == "AMBIGUOUS"
    @test ambiguous["outcome"] == "AMBIGUOUS"

    inconsistent = assemble_modular_data_series([
        size_record("small", 4.0, 16; fusion_classes = ["class-a"]),
        size_record("large", 6.0, 36; fusion_classes = ["class-b"]),
    ])
    @test only(inconsistent["fusion_comparisons"])["status"] == "INCONSISTENT"
    @test inconsistent["outcome"] == "INCONSISTENT"
end

@testset "Single-size and invalid inputs fail closed" begin
    single = size_record(
        "single", 4.0, 16;
        t_candidates = [t_candidate(
            "single", Matrix{ComplexF64}(I, 2, 2); mode = "PROJECTIVE",
        )],
        fusion_classes = ["class-a"],
    )
    @test compare_modular_t_sizes([single]).outcome == "INSUFFICIENT_DATA"
    assembled = assemble_modular_data_series([single])
    @test assembled["outcome"] == "INSUFFICIENT_DATA"
    @test isempty(assembled["s_comparisons"])
    @test isempty(assembled["t_comparisons"])

    @test_throws ArgumentError assemble_modular_data_series([
        size_record("bad-metric", Inf, 16),
    ])
    @test_throws ArgumentError compare_modular_t_sizes([
        size_record(
            "bad-matrix", 4.0, 16;
            t_candidates = [t_candidate(
                "bad", ComplexF64[NaN 0; 0 1],
            )],
        ),
    ])
    @test_throws ArgumentError compare_modular_t_sizes([single]; tie_tolerance = Inf)

    two_by_two = Matrix{ComplexF64}(I, 2, 2)
    @test_throws ArgumentError assemble_modular_data_series([(
        size_id = "missing-role",
        shape_family_id = "square",
        size_metric_value = 4.0,
        N_sites = 16,
        s_matrix = two_by_two,
        s_gauge = identity_gauge(2),
        t_candidates = Any[],
        fusion_classes = String[],
    )])

    multi_role = assemble_modular_data_series([(
        size_id = "multi-role",
        shape_family_id = "square family",
        size_metric_value = 4.0,
        N_sites = 16,
        s_records = Any[
            (
                matrix = two_by_two,
                gauge = identity_gauge(2),
                matrix_role = "blind_convention_aligned",
            ),
            (
                matrix = two_by_two,
                gauge = identity_gauge(2),
                matrix_role = "raw_overlap",
            ),
        ],
        t_candidates = Any[],
        fusion_classes = String[],
    )])
    @test only(multi_role["per_size_records"])["s_record_ids"] == [
        "multi-role.blind_convention_aligned", "multi-role.raw_overlap",
    ]

    three_by_three = Matrix{ComplexF64}(I, 3, 3)
    @test_throws DimensionMismatch assemble_modular_data_series([
        size_record(
            "small", 4.0, 16;
            s_matrix = two_by_two,
            s_gauge = identity_gauge(2),
        ),
        size_record(
            "large", 6.0, 36;
            s_matrix = three_by_three,
            s_gauge = identity_gauge(3),
        ),
    ])
end

@testset "Artifact envelope binds implementation and finite data" begin
    data = assemble_modular_data_series([
        size_record("single", 4.0, 16),
    ])
    envelope = modular_data_series_envelope(
        data;
        metadata = Dict{String,Any}(
            "artifact_id" => "modular-series-test",
            "run_id" => "run-test",
            "model_snapshot_sha256" => repeat("a", 64),
        ),
        parent_artifacts = Any[],
    )
    @test envelope["artifact_type"] == "modular-data-series-v1"
    @test envelope["implementation"]["implementation_id"] == "modular_data_series"
    @test length(envelope["implementation"]["source_sha256"]) == 64
    @test envelope["data"] == data
    @test all_numbers_finite(envelope)
    @test_throws ArgumentError modular_data_series_envelope(
        data;
        metadata = Dict{String,Any}(
            "artifact_id" => "modular-series-test",
            "run_id" => "run-test",
            "model_snapshot_sha256" => repeat("a", 64),
            "method" => "bogus",
        ),
        parent_artifacts = Any[],
    )
    @test_throws ArgumentError modular_data_series_envelope(
        data;
        metadata = Dict{String,Any}(
            "artifact_id" => "modular-series-test",
            "run_id" => "run-test",
            "model_snapshot_sha256" => repeat("a", 64),
            "numerical_controls" => Any[42],
        ),
        parent_artifacts = Any[],
    )
end

end # module
