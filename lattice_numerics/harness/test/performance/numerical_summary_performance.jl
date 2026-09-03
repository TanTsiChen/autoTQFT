module NumericalSummaryPerformanceTests

using SHA
using Test

module PerformanceRendererHarness
const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
include(joinpath(HARNESS_ROOT, "src", "diagnostics", "Types.jl"))
include(joinpath(HARNESS_ROOT, "src", "diagnostics", "Renderer.jl"))
include(joinpath(HARNESS_ROOT, "src", "reporting", "NumericalSummaryRenderer.jl"))
end

const SummaryRendererForPerformance =
  PerformanceRendererHarness.NumericalSummaryRenderer
const RendererForPerformance = PerformanceRendererHarness.Renderer
const MAXIMUM_RENDER_ELAPSED_NS = 120_000_000_000
const MAXIMUM_MARKDOWN_BYTES = 64 * 1024
const MAXIMUM_SOURCE_SUMMARY_BYTES = 256 * 1024
const SOURCE_SHA256 = repeat("a", 64)
const SNAPSHOT_SHA256 = repeat("b", 64)

function identity_matrix(dimension = 4)
  return Dict{String, Any}(
    "real" => [
      [row == column ? 1.0 : 0.0 for column in 1:dimension]
      for row in 1:dimension
    ],
    "imag" => [[0.0 for _ in 1:dimension] for _ in 1:dimension],
  )
end

source_ref(source_id, locator) = Dict{String, Any}(
  "source_id" => source_id, "source_locator" => locator,
)

function source_entry(artifact_type, artifact_id)
  return Dict{String, Any}(
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "path" => "lattice_numerics/work/source.test/ed/performance-run/outputs/$(artifact_id).json",
    "sha256" => bytes2hex(sha256(codeunits(artifact_id))),
  )
end

function sparse_rules(branch_id)
  return Dict{String, Any}(
    "isomorphism_class" => "stable-ring",
    "branch_id" => branch_id,
    "rules" => Any[
      Dict{String, Any}(
        "left_object" => 0, "right_object" => 1,
        "outputs" => Any[Dict{String, Any}("object" => 1, "multiplicity" => 1)],
      ),
      Dict{String, Any}(
        "left_object" => 1, "right_object" => 1,
        "outputs" => Any[Dict{String, Any}("object" => 0, "multiplicity" => 1)],
      ),
    ],
  )
end

function compact_performance_summary(size_count = 8)
  size_count >= 2 || throw(ArgumentError("performance fixture needs at least two sizes"))
  size_ids = ["size-$(index)" for index in 1:size_count]
  ground = Any[Dict{String, Any}(
    "size_id" => size_id,
    "L1" => index + 3,
    "L2" => index + 3,
    "N_sites" => (index + 3)^2,
    "size_metric_value" => Float64(index + 3),
    "shape_family_id" => "square",
    "degeneracy" => 2,
    "splitting_to_gap_ratio" => 0.1 / index,
    "splitting_to_gap_ratio_upper" => 0.1 / index + 0.001,
    "status" => "REPORTED",
    "source_id" => "ground-series",
    "source_locator" => "/data/per_size_metrics/$(index - 1)",
  ) for (index, size_id) in enumerate(size_ids)]
  modular = Any[Dict{String, Any}(
    "size_id" => size_id,
    "shape_family_id" => "square",
    "size_metric_value" => Float64(index + 3),
    "N_sites" => (index + 3)^2,
    "s" => Dict{String, Any}(
      "status" => "AVAILABLE", "quality_status" => "PASS",
      "branch_ids" => ["s.$(index)"],
      "representative_matrix" => index == length(size_ids) ? identity_matrix() : nothing,
      "matrix_refs" => Any[source_ref("modular-s", "/data/branches/$(index - 1)/matrix")],
    ),
    "t" => Dict{String, Any}(
      "status" => "AVAILABLE", "quality_status" => "PASS",
      "candidate_ids" => ["t.$(index)"],
      "representative_matrix" => index == length(size_ids) ? identity_matrix() : nothing,
      "matrix_refs" => Any[source_ref("modular-t", "/data/candidates/$(index - 1)/matrix")],
    ),
    "fusion" => Dict{String, Any}(
      "status" => "AVAILABLE", "quality_status" => "PASS",
      "branch_ids" => ["fusion.$(index)"],
      "isomorphism_classes" => ["stable-ring"],
      "nonzero_rule_sets" => index == length(size_ids) ?
        Any[sparse_rules("fusion.$(index)")] : Any[],
      "table_refs" => Any[source_ref("modular-s", "/data/branches/$(index - 1)/fusion")],
    ),
  ) for (index, size_id) in enumerate(size_ids)]
  rows = Any[]
  for index in 1:(size_count - 1)
    distance = 0.01 * (size_count - index)
    push!(rows, Dict{String, Any}(
      "size_id" => "size-$(index)",
      "s_status" => "COMPARED", "s_distance" => distance,
      "t_status" => "COMPARED", "t_distance" => distance / 2,
      "t_alignment" => Dict{String, Any}(
        "shape_family_id" => "square",
        "reference_size_id" => "size-$(size_count)",
        "size_id" => "size-$(index)",
        "size_candidate_id" => "t.$(index)",
        "reference_candidate_id" => "t.$(size_count)",
        "size_permutation" => [1, 2, 3, 4],
        "reference_permutation" => [2, 1, 3, 4],
        "canonical_label_order" => ["vacuum", "a", "b", "c"],
        "comparison_mode" => "PROJECTIVE",
        "common_phase_treatment" => "ONE_GLOBAL_UNIT_PHASE_REMOVED",
        "applied_global_phase" => Dict{String, Any}("real" => 1.0, "imag" => 0.0),
        "phase_minimizer_status" => "UNIQUE",
        "normalized_frobenius_distance" => distance / 2,
        "status" => "COMPARED",
      ),
      "fusion_class_status" => "STABLE",
      "common_fusion_classes" => ["stable-ring"],
      "status" => "COMPARED",
    ))
  end
  data = Dict{String, Any}(
    "summary_id" => "summary.performance-test",
    "model_id" => "model.performance-test",
    "run_or_campaign_ids" => ["performance-run"],
    "system_sizes" => size_ids,
    "generation_status" => "COMPLETE",
    "sources" => Dict{String, Any}(
      "ground-series" => source_entry("ground-space-series-v1", "ground-series"),
      "modular-s" => source_entry("modular-s-v2", "modular-s"),
      "modular-t" => source_entry("modular-t-v1", "modular-t"),
    ),
    "ground_state_degeneracy" => Dict{String, Any}(
      "status" => "COMPLETE",
      "per_size" => ground,
      "size_dependence" => Dict{String, Any}(
        "status" => "AVAILABLE",
        "size_metric" => "shortest_noncontractible_cycle",
        "shape_family_handling" => "SEPARATE",
        "degeneracy_consistency" => "CONSISTENT",
        "ratio_trend_status" => "TREND_ONLY",
        "selected_fit" => nothing,
        "thermodynamic_estimate" => nothing,
        "confidence_interval" => nothing,
        "limitations" => String[],
        "source_refs" => Any[source_ref("ground-series", "/data/size_dependence")],
      ),
    ),
    "modular_data" => Dict{String, Any}(
      "status" => "COMPLETE",
      "joint_st_compatibility" => "AVAILABLE",
      "representative_sizes" => Any[Dict{String, Any}(
        "shape_family_id" => "square", "size_id" => "size-$(size_count)",
      )],
      "per_size" => modular,
      "size_dependence" => Dict{String, Any}(
        "status" => "AVAILABLE", "outcome" => "COMPARED",
        "size_metric" => "shortest_noncontractible_cycle",
        "shape_family_handling" => "SEPARATE_COMPARISONS",
        "shape_families" => Any[Dict{String, Any}(
          "shape_family_id" => "square",
          "reference_size_id" => "size-$(size_count)",
          "rows" => rows, "status" => "COMPARED",
        )],
        "limitations" => String[],
        "source_ref" => source_ref("modular-s", "/data/size_dependence"),
      ),
    ),
    "source_selection_policy" => Dict{String, Any}(
      "policy_id" => "numerical_validation_summary_source_policy_v1",
      "policy_version" => "1",
      "benchmark_oracle_used" => false,
      "validation_gate" => Dict{String, Any}(
        "status" => "AVAILABLE", "outcome" => "PASS",
        "cross_file_checks_passed" => true,
        "source" => source_ref("ground-series", "/data"),
      ),
    ),
  )
  return Dict{String, Any}(
    "schema_version" => "numerical-validation-summary-v1",
    "artifact_type" => "numerical-validation-summary-v1",
    "artifact_id" => "summary.performance-test",
    "run_id" => "performance-run",
    "producer" => Dict{String, Any}(
      "kind" => "workflow",
      "component_id" => "numerical_validation_summary_assembler",
      "component_version" => "1",
    ),
    "method" => "ed",
    "implementation" => Dict{String, Any}(
      "implementation_id" => "numerical_validation_summary_assembler",
      "version" => "1", "source_sha256" => SOURCE_SHA256,
      "registry_status" => "experimental",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ),
    "model_snapshot_sha256" => SNAPSHOT_SHA256,
    "parent_artifacts" => Any[], "numerical_controls" => Any[],
    "status" => "COMPLETED",
    "limitations" => ["finite-size caveat $(index)" for index in 1:12],
    "payloads" => Any[], "data" => data,
  )
end

function elapsed_ns(f)
  started = time_ns()
  result = f()
  return result, Int(time_ns() - started)
end

function write_canonical_json(path, value)
  bytes = RendererForPerformance.canonical_json(value) * "\n"
  write(path, bytes)
  return bytes
end

occurrences(pattern, text) = length(collect(eachmatch(Regex(pattern), text)))
headings(markdown) = [line for line in split(markdown, '\n') if startswith(line, "#")]
function limitation_lines(markdown)
  block = last(split(markdown, "## Limitations"))
  return [line for line in split(block, '\n') if startswith(line, "- ")]
end

@testset "realistic eight-size compact-summary performance and replay" begin
  mktempdir() do temporary_root
    summary = compact_performance_summary()
    SummaryRendererForPerformance.render_numerical_summary(summary)

    summary_path = joinpath(temporary_root, "numerical_validation_summary.json")
    summary_bytes = write_canonical_json(summary_path, summary)
    first_render, first_elapsed_ns = elapsed_ns() do
      SummaryRendererForPerformance.render_numerical_summary(summary)
    end
    replay_render, replay_elapsed_ns = elapsed_ns() do
      SummaryRendererForPerformance.render_numerical_summary(summary)
    end
    markdown = first_render.markdown

    @test 0 <= first_elapsed_ns <= MAXIMUM_RENDER_ELAPSED_NS
    @test 0 <= replay_elapsed_ns <= MAXIMUM_RENDER_ELAPSED_NS
    @test first_render.markdown == replay_render.markdown
    @test first_render.objective_language_lint == replay_render.objective_language_lint
    @test first_render.objective_language_lint["passed"]
    @test first_render.externalized_payloads == Any[]
    @test first_render.markdown_bytes == ncodeunits(markdown)
    @test first_render.markdown_bytes < MAXIMUM_MARKDOWN_BYTES
    @test ncodeunits(summary_bytes) <= MAXIMUM_SOURCE_SUMMARY_BYTES
    per_size = summary["data"]["modular_data"]["per_size"]
    @test count(record -> record["s"]["representative_matrix"] !== nothing, per_size) == 1
    @test count(record -> record["t"]["representative_matrix"] !== nothing, per_size) == 1
    @test count(record -> !isempty(record["fusion"]["nonzero_rule_sets"]), per_size) == 1
    @test headings(markdown) == [
      "# Numerical Results Summary",
      "## 1. Ground-state degeneracy",
      "## 2. Modular S and T matrices",
      "## Limitations",
    ]
    @test occurrences("S matrix at the largest size with an available matrix", markdown) == 1
    @test occurrences("T matrix at the largest size with an available matrix", markdown) == 1
    @test occurrences("Fusion rules at the largest size with this validated rule set", markdown) == 1
    rows = only(summary["data"]["modular_data"]["size_dependence"]["shape_families"])["rows"]
    @test length(rows) == 7
    @test length(rows) <= length(summary["data"]["system_sizes"]) - 1
    @test length(limitation_lines(markdown)) <= 8
    for forbidden in (
      "s_comparisons", "t_comparisons", "t_unresolved_pairs", "fusion_comparisons",
      "degeneracy_sequence", "ratio_sequence", "rounded_fusion_table", "[[[",
    )
      @test !occursin(forbidden, markdown)
    end

    markdown_path = joinpath(temporary_root, "numerical_validation_summary.md")
    write(markdown_path, markdown)
    source_sha256 = bytes2hex(sha256(read(summary_path)))
    receipt_data, receipt_elapsed_ns = elapsed_ns() do
      SummaryRendererForPerformance.numerical_summary_rendering_receipt_data(
        first_render;
        source_summary_artifact_id = summary["artifact_id"],
        source_summary_path =
          "lattice_numerics/work/source.test/ed/performance-run/outputs/summary/numerical_validation_summary.json",
        source_summary_sha256 = source_sha256,
        output_markdown_path =
          "lattice_numerics/work/source.test/ed/performance-run/outputs/summary/numerical_validation_summary.md",
      )
    end
    receipt = SummaryRendererForPerformance.numerical_summary_rendering_receipt_envelope(
      receipt_data, summary,
    )
    replay_receipt_data =
      SummaryRendererForPerformance.numerical_summary_rendering_receipt_data(
        replay_render;
        source_summary_artifact_id = summary["artifact_id"],
        source_summary_path = receipt_data["source_summary_path"],
        source_summary_sha256 = source_sha256,
        output_markdown_path = receipt_data["output_markdown_path"],
      )
    replay_receipt =
      SummaryRendererForPerformance.numerical_summary_rendering_receipt_envelope(
        replay_receipt_data, summary,
      )

    @test receipt_elapsed_ns >= 0
    @test RendererForPerformance.canonical_json(receipt_data) ==
      RendererForPerformance.canonical_json(replay_receipt_data)
    @test RendererForPerformance.canonical_json(receipt) ==
      RendererForPerformance.canonical_json(replay_receipt)
    @test receipt_data["output_markdown_sha256"] == bytes2hex(sha256(read(markdown_path)))
    @test receipt_data["output_markdown_bytes"] == filesize(markdown_path)
    @test receipt_data["externalized_payloads"] == Any[]
    @test receipt["artifact_type"] == "numerical-summary-rendering-receipt-v1"
    @test receipt["status"] == "COMPLETED"

    metrics = Dict{String, Any}(
      "schema_version" => "numerical-summary-performance-metrics-v1",
      "fixture" => Dict{String, Any}(
        "system_size_count" => 8,
        "reference_row_count" => length(rows),
        "inline_s_matrix_count" => occurrences(
          "S matrix at the largest size with an available matrix", markdown,
        ),
        "inline_t_matrix_count" => occurrences(
          "T matrix at the largest size with an available matrix", markdown,
        ),
        "inline_fusion_class_count" => occurrences(
          "Fusion rules at the largest size with this validated rule set", markdown,
        ),
      ),
      "measurements" => Any[
        Dict{String, Any}(
          "metric_id" => "source_summary_size", "unit" => "bytes",
          "value" => ncodeunits(summary_bytes), "budget" => MAXIMUM_SOURCE_SUMMARY_BYTES,
        ),
        Dict{String, Any}(
          "metric_id" => "first_render_elapsed", "unit" => "nanoseconds",
          "value" => first_elapsed_ns, "budget" => MAXIMUM_RENDER_ELAPSED_NS,
        ),
        Dict{String, Any}(
          "metric_id" => "replay_render_elapsed", "unit" => "nanoseconds",
          "value" => replay_elapsed_ns, "budget" => MAXIMUM_RENDER_ELAPSED_NS,
        ),
        Dict{String, Any}(
          "metric_id" => "markdown_size", "unit" => "bytes",
          "value" => first_render.markdown_bytes, "budget" => MAXIMUM_MARKDOWN_BYTES,
        ),
        Dict{String, Any}(
          "metric_id" => "receipt_elapsed", "unit" => "nanoseconds",
          "value" => receipt_elapsed_ns,
        ),
      ],
      "invariants" => Dict{String, Any}(
        "markdown_replay_identity" => first_render.markdown == replay_render.markdown,
        "receipt_replay_identity" => RendererForPerformance.canonical_json(receipt) ==
          RendererForPerformance.canonical_json(replay_receipt),
        "markdown_sha256" => receipt_data["output_markdown_sha256"],
      ),
    )
    println(
      "NUMERICAL_SUMMARY_PERFORMANCE_METRICS=" *
      RendererForPerformance.canonical_json(metrics),
    )
  end
end

@testset "32-size compact source summary stays within the JSON budget" begin
  summary = compact_performance_summary(32)
  summary_bytes = RendererForPerformance.canonical_json(summary) * "\n"
  per_size = summary["data"]["modular_data"]["per_size"]
  family = only(summary["data"]["modular_data"]["size_dependence"]["shape_families"])

  @test length(summary["data"]["system_sizes"]) == 32
  @test length(family["rows"]) == 31
  @test ncodeunits(summary_bytes) <= MAXIMUM_SOURCE_SUMMARY_BYTES
  @test count(record -> record["s"]["representative_matrix"] !== nothing, per_size) == 1
  @test count(record -> record["t"]["representative_matrix"] !== nothing, per_size) == 1
  @test count(record -> !isempty(record["fusion"]["nonzero_rule_sets"]), per_size) == 1
end

end # module
