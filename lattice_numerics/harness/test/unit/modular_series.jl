module ModularSeriesTests

using LinearAlgebra
using SHA
using Test
import JSON3

const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))

module SeriesHarness
const SERIES_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
include(joinpath(SERIES_HARNESS_ROOT, "src", "topology", "ModularQuality.jl"))
include(joinpath(SERIES_HARNESS_ROOT, "src", "topology", "ModularSeries.jl"))
end

module SeriesArtifactValidator
include(normpath(joinpath(@__DIR__, "..", "..", "..", "tools", "validate_artifact.jl")))
end

using .SeriesHarness.ModularQuality: ReversibleGauge
using .SeriesHarness.ModularSeries: assemble_modular_data_series,
    compare_modular_t_sizes, modular_data_series_envelope

identity_gauge(dimension) = ReversibleGauge(
    collect(1:dimension), collect(1:dimension),
    ones(ComplexF64, dimension), ones(ComplexF64, dimension),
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
    id,
    matrix;
    mode = "DIRECT",
    permutation = collect(1:size(matrix, 1)),
    canonical_labels = ["anyon-$(index)" for index in 1:size(matrix, 1)],
)
    return (
        candidate_id = id,
        matrix = matrix,
        anyon_permutation = permutation,
        canonical_label_order = canonical_labels,
        comparison_mode = mode,
        alignment_contract = "shared_anyon_labeling_v1",
    )
end

function t_candidate_without_labels(id, matrix; mode = "DIRECT")
    return (
        candidate_id = id,
        matrix = matrix,
        anyon_permutation = collect(1:size(matrix, 1)),
        comparison_mode = mode,
        alignment_contract = "shared_anyon_labeling_v1",
    )
end

function branched_record(size_id, metric, branch_ids, candidate_ids, fusion_classes)
    matrix = Matrix{ComplexF64}(I, 2, 2)
    return (
        size_id = size_id,
        shape_family_id = "square",
        size_metric_value = metric,
        N_sites = round(Int, metric^2),
        s_records = Any[(
            matrix = matrix,
            gauge = identity_gauge(2),
            matrix_role = "blind_convention_aligned",
            record_id = branch_id,
        ) for branch_id in branch_ids],
        t_candidates = Any[t_candidate(candidate_id, matrix) for candidate_id in candidate_ids],
        fusion_classes = fusion_classes,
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

@testset "reference-size series is deterministic and O(N)" begin
    s_matrix = ComplexF64[1 0; 0 -1]
    t_matrix = ComplexF64[1 0; 0 im]
    records = [size_record(
        "size-$(index)", Float64(index), index^2;
        s_matrix = s_matrix,
        s_gauge = identity_gauge(2),
        t_candidates = [t_candidate("t-$(index)", t_matrix)],
        fusion_classes = ["z2-ring"],
    ) for index in 1:8]

    data = assemble_modular_data_series(reverse(records))
    @test data == assemble_modular_data_series(records)
    @test [record["size_id"] for record in data["per_size_records"]] ==
        ["size-$(index)" for index in 1:8]
    @test Set(keys(data)) == Set([
        "per_size_records", "size_dependence", "size_metric",
        "shape_family_handling", "outcome", "limitations",
    ])
    dependence = only(data["size_dependence"])
    @test dependence["reference_size_id"] == "size-8"
    @test length(dependence["rows"]) == 7
    @test length(dependence["rows"]) <= length(records) - 1
    @test all(row -> row["s_distance"] <= 1e-14, dependence["rows"])
    @test all(row -> row["t_distance"] <= 1e-14, dependence["rows"])
    @test all(row -> row["fusion_class_status"] == "STABLE", dependence["rows"])
    @test all(row -> row["status"] == "COMPARED", dependence["rows"])
    @test dependence["status"] == "COMPARED"
    @test data["outcome"] == "COMPARED"
    @test all_numbers_finite(data)
end

@testset "ambiguous branches retain IDs without Cartesian comparisons" begin
    small = branched_record(
        "small", 4.0, ["s-small-a", "s-small-b"],
        ["t-small-a", "t-small-b", "t-small-c"], ["class-a", "class-b"],
    )
    large = branched_record(
        "large", 6.0, ["s-large-a", "s-large-b"],
        ["t-large-a", "t-large-b", "t-large-c"], ["class-a", "class-b"],
    )
    data = assemble_modular_data_series([large, small])
    @test all(record -> record["s_status"] == "AMBIGUOUS", data["per_size_records"])
    @test all(record -> record["t_status"] == "AMBIGUOUS", data["per_size_records"])
    @test data["per_size_records"][1]["s_record_ids"] == ["s-small-a", "s-small-b"]
    @test data["per_size_records"][1]["t_candidate_ids"] ==
        ["t-small-a", "t-small-b", "t-small-c"]
    row = only(only(data["size_dependence"])["rows"])
    @test row["s_status"] == "AMBIGUOUS"
    @test row["s_distance"] === nothing
    @test row["t_status"] == "AMBIGUOUS"
    @test row["t_distance"] === nothing
    @test row["t_alignment"] === nothing
    @test row["fusion_class_status"] == "AMBIGUOUS"
    @test row["common_fusion_classes"] == ["class-a", "class-b"]
    @test data["outcome"] == "AMBIGUOUS"

    t_result = compare_modular_t_sizes([small, large])
    @test isempty(t_result.comparisons)
    @test length(t_result.unresolved_pairs) == 1
    @test only(t_result.unresolved_pairs)["status"] == "AMBIGUOUS"
    @test only(t_result.unresolved_pairs)["candidate_ids"] ==
        ["t-small-a", "t-small-b", "t-small-c"]
end

@testset "T uses independent permutations into one canonical label order" begin
    canonical = ComplexF64[1 0; 0 im]
    raw_swapped = canonical[[2, 1], [2, 1]]
    labels = ["vacuum", "anyon"]
    small = size_record(
        "small", 4.0, 16;
        t_candidates = [t_candidate(
            "t-small", canonical; permutation = [1, 2], canonical_labels = labels,
        )],
    )
    large = size_record(
        "large", 6.0, 36;
        t_candidates = [t_candidate(
            "t-large", raw_swapped; permutation = [2, 1], canonical_labels = labels,
        )],
    )
    result = compare_modular_t_sizes([large, small])
    comparison = only(result.comparisons)
    @test result.outcome == "COMPARED"
    @test comparison["size_permutation"] == [1, 2]
    @test comparison["reference_permutation"] == [2, 1]
    @test comparison["canonical_label_order"] == labels
    @test comparison["normalized_frobenius_distance"] <= 1e-14

    row = only(only(assemble_modular_data_series([small, large])["size_dependence"])["rows"])
    @test row["t_status"] == "COMPARED"
    @test row["t_alignment"]["reference_permutation"] == [2, 1]

    incompatible = size_record(
        "large", 6.0, 36;
        t_candidates = [t_candidate(
            "t-large", raw_swapped; permutation = [2, 1],
            canonical_labels = ["vacuum", "different-anyon"],
        )],
    )
    unresolved = assemble_modular_data_series([small, incompatible])
    unresolved_row = only(only(unresolved["size_dependence"])["rows"])
    @test unresolved_row["t_status"] == "UNRESOLVED"
    @test unresolved_row["t_distance"] === nothing
    @test unresolved_row["t_alignment"] === nothing
    @test all(record -> record["t_status"] == "AVAILABLE", unresolved["per_size_records"])
end

@testset "missing canonical T labels disable only cross-size comparison" begin
    matrix = ComplexF64[1 0; 0 im]
    records = [
        size_record(
            "size-2", 2.0, 4;
            t_candidates = [t_candidate_without_labels("t-2", matrix)],
        ),
        size_record(
            "size-10", 10.0, 100;
            t_candidates = [t_candidate_without_labels("t-10", matrix)],
        ),
    ]
    data = assemble_modular_data_series(reverse(records))
    @test [record["size_id"] for record in data["per_size_records"]] ==
        ["size-2", "size-10"]
    @test all(record -> record["t_status"] == "AVAILABLE", data["per_size_records"])
    @test all(record ->
        only(record["t_candidate_records"])["canonical_label_order"] === nothing,
        data["per_size_records"],
    )
    dependence = only(data["size_dependence"])
    @test dependence["reference_size_id"] == "size-10"
    row = only(dependence["rows"])
    @test row["size_id"] == "size-2"
    @test row["t_status"] == "UNRESOLVED"
    @test row["t_distance"] === nothing
    @test row["t_alignment"] === nothing

    comparison = compare_modular_t_sizes(records)
    @test isempty(comparison.comparisons)
    @test only(comparison.unresolved_pairs)["status"] == "UNRESOLVED"
end

@testset "concise S excludes diagnostic matrix roles" begin
    matrix = Matrix{ComplexF64}(I, 2, 2)
    entries = Any[
        (
            matrix = "diagnostic-only data is not parsed by the concise series",
            matrix_role = "raw_overlap",
            record_id = "s.raw",
        ),
        (
            matrix = matrix,
            gauge = identity_gauge(2),
            matrix_role = "blind_convention_aligned",
            record_id = "s.main",
        ),
    ]
    record = (
        size_id = "size-2",
        shape_family_id = "square",
        size_metric_value = 2.0,
        N_sites = 4,
        s_records = entries,
        t_candidates = Any[],
        fusion_classes = String[],
    )
    concise = only(assemble_modular_data_series([record])["per_size_records"])
    @test concise["s_status"] == "AVAILABLE"
    @test concise["s_matrix_roles"] == ["blind_convention_aligned"]
    @test concise["s_record_ids"] == ["s.main"]

    raw_only = merge(record, (s_records = entries[1:1],))
    omitted = only(assemble_modular_data_series([raw_only])["per_size_records"])
    @test omitted["s_status"] == "INSUFFICIENT_DATA"
    @test isempty(omitted["s_matrix_roles"])
    @test isempty(omitted["s_record_ids"])
end

@testset "T direct and projective comparisons remain distinct" begin
    base = ComplexF64[1 0; 0 im]
    rotated = cis(0.51) .* base
    direct = compare_modular_t_sizes([
        size_record("small", 4.0, 16; t_candidates = [t_candidate("small", base)]),
        size_record("large", 6.0, 36; t_candidates = [t_candidate("large", rotated)]),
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
    @test direct.outcome == "COMPARED"
    @test only(projective.comparisons)["normalized_frobenius_distance"] <= 1e-14
    @test projective.outcome == "COMPARED"
    @test only(projective.comparisons)["common_phase_treatment"] ==
        "ONE_GLOBAL_UNIT_PHASE_REMOVED"
    @test only(projective.comparisons)["phase_minimizer_status"] == "UNIQUE"

    nonzero_series = assemble_modular_data_series([
        size_record(
            "small", 4.0, 16;
            s_matrix = base,
            s_gauge = identity_gauge(2),
            t_candidates = [t_candidate("small", base)],
            fusion_classes = ["same-ring"],
        ),
        size_record(
            "large", 6.0, 36;
            s_matrix = ComplexF64[-1 0; 0 im],
            s_gauge = identity_gauge(2),
            t_candidates = [t_candidate("large", rotated)],
            fusion_classes = ["same-ring"],
        ),
    ])
    dependence = only(nonzero_series["size_dependence"])
    row = only(dependence["rows"])
    @test row["s_distance"] > 0.1
    @test row["t_distance"] > 0.1
    @test row["s_status"] == "COMPARED"
    @test row["t_status"] == "COMPARED"
    @test row["fusion_class_status"] == "STABLE"
    @test row["status"] == "COMPARED"
    @test dependence["status"] == "COMPARED"
    @test nonzero_series["outcome"] == "COMPARED"
end

@testset "fusion classes compare only with the reference size" begin
    data = assemble_modular_data_series([
        size_record("small", 4.0, 16; fusion_classes = ["class-a"]),
        size_record("medium", 5.0, 25; fusion_classes = ["class-b"]),
        size_record("large", 6.0, 36; fusion_classes = ["class-a"]),
    ])
    rows = only(data["size_dependence"])["rows"]
    @test length(rows) == 2
    @test rows[1]["fusion_class_status"] == "STABLE"
    @test rows[2]["fusion_class_status"] == "INCONSISTENT"
    @test data["outcome"] == "INCONSISTENT"
end

@testset "unclassified valid fusion stays available without false cross-size classes" begin
    for (small_classes, large_classes, common) in (
        (Any[nothing], Any[nothing], String[]),
        (Any["class-a", nothing], Any["class-a"], ["class-a"]),
        (Any["class-a", nothing], Any["class-b"], String[]),
    )
        data = assemble_modular_data_series([
            size_record("small", 4.0, 16; fusion_classes = small_classes),
            size_record("large", 6.0, 36; fusion_classes = large_classes),
        ])
        @test all(record["fusion_status"] == "AVAILABLE" for record in data["per_size_records"])
        row = only(only(data["size_dependence"])["rows"])
        @test row["fusion_class_status"] == "UNRESOLVED"
        @test row["common_fusion_classes"] == common
        @test data["outcome"] == "UNRESOLVED"
        @test any(message -> occursin("equivalence under relabeling", message), data["limitations"])
    end
    single = assemble_modular_data_series([size_record("single", 4.0, 16; fusion_classes = Any[nothing])])
    @test only(single["per_size_records"])["fusion_status"] == "AVAILABLE"
    @test only(single["per_size_records"])["fusion_ring_isomorphism_classes"] == Any[nothing]
end

@testset "shape families choose their own physical reference" begin
    records = [
        size_record("square-small", 4.0, 16; family = "square"),
        size_record("rect-small", 3.0, 12; family = "rectangle"),
        size_record("square-large", 6.0, 36; family = "square"),
        size_record("rect-large", 5.0, 30; family = "rectangle"),
    ]
    dependence = assemble_modular_data_series(records)["size_dependence"]
    @test [(item["shape_family_id"], item["reference_size_id"]) for item in dependence] == [
        ("rectangle", "rect-large"), ("square", "square-large"),
    ]
    @test all(item -> length(item["rows"]) == 1, dependence)
end

@testset "single-size and invalid inputs fail closed" begin
    single = size_record("single", 4.0, 16)
    @test compare_modular_t_sizes([single]).outcome == "INSUFFICIENT_DATA"
    data = assemble_modular_data_series([single])
    @test data["outcome"] == "INSUFFICIENT_DATA"
    @test only(data["size_dependence"])["reference_size_id"] == "single"
    @test isempty(only(data["size_dependence"])["rows"])

    @test_throws ArgumentError assemble_modular_data_series([
        size_record("bad-metric", Inf, 16),
    ])
    @test_throws ArgumentError compare_modular_t_sizes([
        size_record(
            "bad-matrix", 4.0, 16;
            t_candidates = [t_candidate("bad", ComplexF64[NaN 0; 0 1])],
        ),
    ])
    @test_throws ArgumentError compare_modular_t_sizes([single]; tie_tolerance = Inf)

    forbidden = (
        candidate_id = "forbidden",
        matrix = Matrix{ComplexF64}(I, 2, 2),
        anyon_permutation = [1, 2],
        comparison_mode = "DIRECT",
        row_phases = ComplexF64[1, 1],
    )
    @test_throws ArgumentError compare_modular_t_sizes([
        size_record("bad-gauge", 4.0, 16; t_candidates = [forbidden]),
    ])

    two = Matrix{ComplexF64}(I, 2, 2)
    three = Matrix{ComplexF64}(I, 3, 3)
    incompatible = assemble_modular_data_series([
        size_record("small", 4.0, 16; s_matrix = two, s_gauge = identity_gauge(2)),
        size_record("large", 6.0, 36; s_matrix = three, s_gauge = identity_gauge(3)),
    ])
    @test only(only(incompatible["size_dependence"])["rows"])["s_status"] ==
        "UNRESOLVED"
end

@testset "artifact envelope remains compatible" begin
    data = assemble_modular_data_series([size_record("single", 4.0, 16)])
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
end

@testset "independent fusion files bind complete classes to two physical sizes" begin
    repository_root = normpath(joinpath(HARNESS_ROOT, "..", ".."))
    snapshot = repeat("a", 64)
    function parent_reference(binding)
        artifact = binding["artifact"]
        return Dict("artifact_type" => artifact["artifact_type"], "artifact_id" => artifact["artifact_id"],
            "path" => binding["path"], "sha256" => binding["sha256"])
    end
    function materialize(root, artifact)
        relative = "lattice_numerics/work/series-test/ed/series-run/outputs/$(artifact["artifact_id"]).json"
        path = joinpath(root, split(relative, '/')...)
        mkpath(dirname(path))
        bytes = JSON3.write(artifact) * "\n"
        write(path, bytes)
        return Dict{String,Any}("artifact" => artifact, "path" => relative,
            "sha256" => bytes2hex(sha256(codeunits(bytes))))
    end
    function s_artifact(matrix, id)
        encoded = Dict("real" => [real.(matrix[i, :]) for i in axes(matrix, 1)],
            "imag" => [imag.(matrix[i, :]) for i in axes(matrix, 1)])
        return Dict{String,Any}(
            "schema_version" => "modular-s-v1", "artifact_type" => "modular-s-v1",
            "artifact_id" => id, "run_id" => "series-run", "method" => "ed", "status" => "COMPLETED",
            "model_snapshot_sha256" => snapshot, "parent_artifacts" => Any[],
            "producer" => Dict("kind" => "stage", "component_id" => "anonymous-s", "component_version" => "1"),
            "implementation" => Dict("implementation_id" => "anonymous-s", "version" => "1",
                "source_sha256" => bytes2hex(sha256(read(@__FILE__))), "registry_status" => "run_local"),
            "environment" => Dict("environment_id" => "diagnostics",
                "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml"),
            "numerical_controls" => Any[], "limitations" => String[], "payloads" => Any[],
            "data" => Dict("construction_kind" => "two_mes_bases", "raw_overlaps" => [encoded],
                "result_matrix" => encoded, "singular_values" => svdvals(matrix),
                "gauge_record" => Dict("label_order" => collect(0:(size(matrix, 1) - 1))), "quality_status" => "PASS"),
        )
    end
    for (n, valid, expected) in ((2, true, "STABLE"), (9, true, "UNRESOLVED"), (2, false, "INSUFFICIENT_DATA"))
        mktempdir() do root
            artifact_directory = "lattice_numerics/library/common/artifacts"
            mkpath(dirname(joinpath(root, artifact_directory)))
            cp(joinpath(repository_root, artifact_directory), joinpath(root, artifact_directory))
            matrix = [cis(2pi * a * b / n) / sqrt(n) for a in 0:(n - 1), b in 0:(n - 1)]
            valid || (matrix[1, 1] += 0.2)
            sources, fusions, records = Any[], Any[], Any[]
            for (index, metric) in ((1, 4.0), (2, 6.0))
                source = materialize(root, s_artifact(matrix, "s.size-$(index)"))
                fusion = materialize(root, SeriesArtifactValidator.LatticeNumericsHarness.build_fusion_rules_artifact(
                    source; metadata = Dict("artifact_id" => "fusion.size-$(index)", "run_id" => "series-run",
                        "model_snapshot_sha256" => snapshot), size_id = "size-$(index)",
                ))
                push!(sources, source)
                push!(fusions, fusion)
                push!(records, (size_id = "size-$(index)", shape_family_id = "square",
                    size_metric_value = metric, N_sites = round(Int, metric^2),
                    s_matrix = matrix, s_gauge = identity_gauge(n), s_matrix_role = "blind_convention_aligned",
                    s_record_id = source["artifact"]["artifact_id"], fusion_sources = [fusion]))
            end
            data = assemble_modular_data_series(records)
            @test data == assemble_modular_data_series(reverse(records))
            @test only(only(data["size_dependence"])["rows"])["fusion_class_status"] == expected
            @test all(record["fusion_status"] == (valid ? "AVAILABLE" : "UNAVAILABLE") for record in data["per_size_records"])
            @test all(record["fusion_source_ids"] == ["fusion.$(record["size_id"])"] for record in data["per_size_records"])
            if n == 9
                @test all(record["fusion_ring_isomorphism_classes"] == Any[nothing] for record in data["per_size_records"])
            elseif !valid
                @test all(isempty(record["fusion_ring_isomorphism_classes"]) for record in data["per_size_records"])
            end
            parents = parent_reference.([sources; fusions])
            metadata = Dict("artifact_id" => "series.bound", "run_id" => "series-run",
                "model_snapshot_sha256" => snapshot, "method" => "ed")
            artifact = modular_data_series_envelope(data; metadata, parent_artifacts = parents)
            binding = materialize(root, artifact)
            @test SeriesArtifactValidator.run_validator(binding["path"]; repository_root = root) === nothing
            validate = candidate -> SeriesArtifactValidator.validate_modular_data_series_artifact(candidate, root)
            roundtrip = JSON3.read(read(joinpath(root, split(binding["path"], '/')...), String), Dict{String,Any})
            @test validate(roundtrip)

            missing = deepcopy(artifact)
            filter!(parent -> parent["artifact_id"] != "fusion.size-1", missing["parent_artifacts"])
            @test_throws ErrorException validate(missing)
            swapped = deepcopy(artifact)
            swapped["data"]["per_size_records"][1]["fusion_source_ids"] = ["fusion.size-2"]
            @test_throws ErrorException validate(swapped)
            false_classes = deepcopy(artifact)
            for record in false_classes["data"]["per_size_records"]
                record["fusion_ring_isomorphism_classes"] = ["unbound-class"]
                record["fusion_status"] = "AVAILABLE"
            end
            row = only(only(false_classes["data"]["size_dependence"])["rows"])
            row["common_fusion_classes"] = ["unbound-class"]
            row["fusion_class_status"] = "STABLE"
            @test_throws ErrorException validate(false_classes)
            free = deepcopy(data)
            free["per_size_records"][1]["fusion_source_ids"] = String[]
            @test_throws ArgumentError modular_data_series_envelope(free; metadata, parent_artifacts = parents)
            @test_throws ArgumentError assemble_modular_data_series([
                merge(records[1], (fusion_classes = ["unbound-class"],)), records[2],
            ])

            # Rehashed tampering reaches numerical replay, not just the byte check.
            for mutation in ("model", "source-hash", "table", "failed-source")
                changed = deepcopy(mutation == "failed-source" ? sources[1]["artifact"] : fusions[1]["artifact"])
                if mutation == "model"
                    changed["model_snapshot_sha256"] = repeat("c", 64)
                elseif mutation == "source-hash"
                    only(changed["parent_artifacts"])["sha256"] = repeat("c", 64)
                elseif mutation == "table"
                    if valid
                        changed["data"]["branches"][1]["rounded_fusion_table"][1][1][1] += 1
                    else
                        changed["data"]["outcome"] = "AVAILABLE"
                    end
                else
                    changed["status"] = "FAILED"
                end
                altered = materialize(root, changed)
                candidate = deepcopy(artifact)
                for parent in candidate["parent_artifacts"]
                    parent["artifact_id"] == changed["artifact_id"] && (parent["sha256"] = altered["sha256"])
                end
                @test_throws ErrorException validate(candidate)
                materialize(root, mutation == "failed-source" ? sources[1]["artifact"] : fusions[1]["artifact"])
            end
            parent_path = joinpath(root, split(fusions[1]["path"], '/')...)
            write(parent_path, read(parent_path, String) * "\n")
            @test_throws ErrorException validate(artifact)
        end
    end
end

end # module
