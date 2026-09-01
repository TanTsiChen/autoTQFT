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
const RendererTypesForPerformance = PerformanceRendererHarness.HarnessTypes

const LARGE_MATRIX_DIMENSION = 128
const MAXIMUM_RENDER_ELAPSED_NS = 120_000_000_000
const MAXIMUM_SOURCE_SUMMARY_BYTES = 16 * 1024 * 1024
const MAXIMUM_EXTERNAL_PAYLOAD_BYTES = 16 * 1024 * 1024
const PERFORMANCE_SOURCE_SHA256 = repeat("a", 64)
const PERFORMANCE_SNAPSHOT_SHA256 = repeat("b", 64)

function sourced_value(value, status)
  return Dict{String, Any}(
    "value" => value,
    "status" => String(status),
    "sources" => Any[],
  )
end

function performance_source(artifact_type, artifact_id, locator)
  return Dict{String, Any}(
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "path" => "lattice_numerics/work/source.test/ed/performance-test/outputs/$(artifact_id).json",
    "sha256" => bytes2hex(sha256(codeunits("$(artifact_type):$(artifact_id)"))),
    "source_locator" => locator,
  )
end

function fourier_matrix(dimension)
  normalization = inv(sqrt(Float64(dimension)))
  real_rows = Vector{Vector{Float64}}(undef, dimension)
  imaginary_rows = Vector{Vector{Float64}}(undef, dimension)
  for row in 1:dimension
    real_row = Vector{Float64}(undef, dimension)
    imaginary_row = Vector{Float64}(undef, dimension)
    for column in 1:dimension
      angle = -2pi * (row - 1) * (column - 1) / dimension
      real_row[column] = normalization * cos(angle)
      imaginary_row[column] = normalization * sin(angle)
    end
    real_rows[row] = real_row
    imaginary_rows[row] = imaginary_row
  end
  return Dict{String, Any}("real" => real_rows, "imag" => imaginary_rows)
end

function diagonal_phase_matrix(dimension)
  real_rows = [[0.0 for _ in 1:dimension] for _ in 1:dimension]
  imaginary_rows = [[0.0 for _ in 1:dimension] for _ in 1:dimension]
  for index in 1:dimension
    angle = 2pi * (index - 1) / dimension
    real_rows[index][index] = cos(angle)
    imaginary_rows[index][index] = sin(angle)
  end
  return Dict{String, Any}("real" => real_rows, "imag" => imaginary_rows)
end

function performance_summary(dimension)
  size_id = "size-$(dimension)"
  ground_record = Dict{String, Any}(
    "size_id" => size_id,
    "degeneracy" => sourced_value(dimension, "REPORTED"),
    "splitting" => sourced_value(1.0e-8, "REPORTED"),
    "gap" => sourced_value(1.0, "REPORTED"),
    "splitting_to_gap_ratio" => sourced_value(1.0e-8, "REPORTED"),
    "splitting_to_gap_ratio_upper" => sourced_value(1.1e-8, "REPORTED"),
    "ratio_status" => "REPORTED",
  )
  modular_record = Dict{String, Any}(
    "size_id" => size_id,
    "shape_family_id" => "square",
    "size_metric_value" => Float64(dimension),
    "N_sites" => dimension,
    "s" => Dict{String, Any}(
      "status" => "AVAILABLE",
      "branches" => Any[Dict{String, Any}(
        "branch_pair_id" => "branch-large",
        "matrix_role" => "blind_convention_aligned",
        "source_version" => "modular-s-v2",
        "quality_status" => "PASS",
        "matrix" => fourier_matrix(dimension),
        "source" => performance_source(
          "modular-s-v2", "modular-s.performance-test", "/data/matrix",
        ),
      )],
      "diagnostic_only_branches" => Any[],
    ),
    "t" => Dict{String, Any}(
      "status" => "AVAILABLE",
      "outcome" => "UNIQUELY_IDENTIFIED",
      "candidates" => Any[Dict{String, Any}(
        "candidate_id" => "candidate-large",
        "vacuum_label_status" => "IDENTIFIED",
        "common_phase_status" => "IDENTIFIED",
        "matrix" => diagonal_phase_matrix(dimension),
        "source" => performance_source(
          "modular-t-v1", "modular-t.performance-test", "/data/admissible_candidates/0",
        ),
      )],
    ),
    "fusion" => Dict{String, Any}(
      "status" => "NOT_APPLICABLE",
      "isomorphism_classes" => Any[],
      "branches" => Any[],
      "diagnostic_only_branches" => Any[],
    ),
  )
  data = Dict{String, Any}(
    "summary_id" => "summary.performance-test",
    "model_id" => "model.performance-test",
    "run_or_campaign_ids" => ["performance-test"],
    "system_sizes" => [size_id],
    "generation_status" => "PARTIAL",
    "ground_state_degeneracy" => Dict{String, Any}(
      "status" => "PARTIAL",
      "per_size" => Any[ground_record],
      "size_dependence" => Dict{String, Any}(
        "status" => "INSUFFICIENT_DATA",
        "size_metric" => nothing,
        "shape_family_handling" => "UNRESOLVED",
        "degeneracy_sequence" => Any[Dict{String, Any}(
          "size_id" => size_id,
          "shape_family_id" => "square",
          "size_metric_value" => Float64(dimension),
          "degeneracy" => sourced_value(dimension, "REPORTED"),
        )],
        "ratio_sequence" => Any[Dict{String, Any}(
          "size_id" => size_id,
          "shape_family_id" => "square",
          "size_metric_value" => Float64(dimension),
          "ratio" => sourced_value(1.0e-8, "REPORTED"),
          "conservative_upper_bound" => sourced_value(1.1e-8, "REPORTED"),
        )],
        "dimension_consistency" => "INSUFFICIENT_DATA",
        "ratio_trend" => Dict{String, Any}(
          "status" => "INSUFFICIENT_DATA",
          "selected_fit" => nothing,
          "thermodynamic_estimate" => nothing,
          "confidence_interval" => nothing,
          "model_spread" => nothing,
          "bootstrap_or_resampling" => nothing,
          "leave_one_out" => nothing,
          "limitations" => String[],
        ),
        "limitations" => String[],
      ),
    ),
    "modular_data" => Dict{String, Any}(
      "status" => "PARTIAL",
      "per_size" => Any[modular_record],
      "size_dependence" => Dict{String, Any}(
        "status" => "INSUFFICIENT_DATA",
        "size_metric" => nothing,
        "shape_family_handling" => "UNRESOLVED",
        "s_comparisons" => Any[],
        "t_comparisons" => Any[],
        "t_unresolved_pairs" => Any[],
        "t_tie_tolerance" => 1.0e-12,
        "fusion_comparisons" => Any[],
        "limitations" => String[],
      ),
    ),
    "source_selection_policy" => Dict{String, Any}(
      "policy_id" => "numerical_validation_summary_source_policy_v1",
      "policy_version" => "1",
      "benchmark_oracle_used" => false,
      "validation_gate" => Dict{String, Any}(
        "status" => "INSUFFICIENT_DATA", "outcome" => nothing,
        "cross_file_checks_passed" => nothing, "source" => nothing,
      ),
    ),
  )
  return Dict{String, Any}(
    "schema_version" => "numerical-validation-summary-v1",
    "artifact_type" => "numerical-validation-summary-v1",
    "artifact_id" => "summary.performance-test",
    "run_id" => "performance-test",
    "producer" => Dict{String, Any}(
      "kind" => "workflow",
      "component_id" => "numerical_validation_summary_assembler",
      "component_version" => "1",
    ),
    "method" => "ed",
    "implementation" => Dict{String, Any}(
      "implementation_id" => "numerical_validation_summary_assembler",
      "version" => "1",
      "source_sha256" => PERFORMANCE_SOURCE_SHA256,
      "registry_status" => "experimental",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ),
    "model_snapshot_sha256" => PERFORMANCE_SNAPSHOT_SHA256,
    "parent_artifacts" => Any[],
    "numerical_controls" => Any[],
    "status" => "COMPLETED",
    "limitations" => String[],
    "payloads" => Any[],
    "data" => data,
  )
end

function payload_writer(temporary_root, subdirectory)
  payload_root = joinpath(temporary_root, subdirectory)
  mkpath(payload_root)
  return function (role, contents, digest)
    filename = "$(role)-$(digest).json"
    path = joinpath(payload_root, filename)
    open(path, "w") do io
      write(io, contents)
    end
    return joinpath(subdirectory, filename)
  end
end

function elapsed_ns(f)
  started_ns = time_ns()
  result = f()
  return result, Int(time_ns() - started_ns)
end

function write_canonical_json(path, value)
  bytes = RendererForPerformance.canonical_json(value) * "\n"
  open(path, "w") do io
    write(io, bytes)
  end
  return bytes
end

@testset "large numerical summary rendering performance and replay" begin
  mktempdir() do temporary_root
    budget = RendererTypesForPerformance.DEFAULT_RENDERING_BUDGET

    warmup_summary = performance_summary(8)
    SummaryRendererForPerformance.render_numerical_summary(
      warmup_summary;
      budget = budget,
      payload_writer = payload_writer(temporary_root, "warmup-payloads"),
    )

    summary = performance_summary(LARGE_MATRIX_DIMENSION)
    summary_repository_directory =
      "lattice_numerics/work/source.test/ed/performance-test/outputs/summary"
    source_summary_repository_path =
      "$(summary_repository_directory)/numerical_validation_summary.json"
    output_markdown_repository_path =
      "$(summary_repository_directory)/numerical_validation_summary.md"
    summary_path = joinpath(temporary_root, source_summary_repository_path)
    mkpath(dirname(summary_path))
    summary_bytes = write_canonical_json(summary_path, summary)
    writer = payload_writer(temporary_root, "$(summary_repository_directory)/payloads")

    first_render, first_elapsed_ns = elapsed_ns() do
      SummaryRendererForPerformance.render_numerical_summary(
        summary; budget = budget, payload_writer = writer,
      )
    end
    replay_render, replay_elapsed_ns = elapsed_ns() do
      SummaryRendererForPerformance.render_numerical_summary(
        summary; budget = budget, payload_writer = writer,
      )
    end

    @test 0 <= first_elapsed_ns <= MAXIMUM_RENDER_ELAPSED_NS
    @test 0 <= replay_elapsed_ns <= MAXIMUM_RENDER_ELAPSED_NS
    @test first_render.markdown == replay_render.markdown
    @test first_render.externalized_payloads == replay_render.externalized_payloads
    @test first_render.objective_language_lint == replay_render.objective_language_lint
    @test first_render.objective_language_lint["passed"]

    @test length(first_render.externalized_payloads) == 2
    roles = sort(String.(getindex.(first_render.externalized_payloads, "role")))
    @test length(unique(roles)) == 2
    @test startswith(roles[1], "s_size_128_branch_large_modular_s_performance_test_")
    @test startswith(roles[2], "t_size_128_candidate_large_modular_t_performance_test_")
    external_payload_bytes = 0
    for payload in first_render.externalized_payloads
      payload_path = joinpath(temporary_root, String(payload["path"]))
      @test payload["shape"] == [LARGE_MATRIX_DIMENSION, LARGE_MATRIX_DIMENSION]
      @test isfile(payload_path)
      @test filesize(payload_path) == Int(payload["byte_count"])
      @test bytes2hex(sha256(read(payload_path))) == payload["sha256"]
      @test Int(payload["byte_count"]) > budget.maximum_inline_json_bytes
      external_payload_bytes += Int(payload["byte_count"])
    end
    @test external_payload_bytes <= MAXIMUM_EXTERNAL_PAYLOAD_BYTES
    @test length(collect(eachmatch(r"External payload:", first_render.markdown))) == 2
    @test !occursin("\"real\":", first_render.markdown)
    @test first_render.markdown_bytes == ncodeunits(first_render.markdown)
    @test first_render.markdown_bytes <= budget.maximum_markdown_bytes
    @test ncodeunits(summary_bytes) <= MAXIMUM_SOURCE_SUMMARY_BYTES

    markdown_path = joinpath(temporary_root, output_markdown_repository_path)
    open(markdown_path, "w") do io
      write(io, first_render.markdown)
    end
    source_summary_sha256 = bytes2hex(sha256(read(summary_path)))
    receipt_data, receipt_elapsed_ns = elapsed_ns() do
      SummaryRendererForPerformance.numerical_summary_rendering_receipt_data(
        first_render;
        source_summary_artifact_id = summary["artifact_id"],
        source_summary_path = source_summary_repository_path,
        source_summary_sha256 = source_summary_sha256,
        output_markdown_path = output_markdown_repository_path,
      )
    end
    receipt = SummaryRendererForPerformance.numerical_summary_rendering_receipt_envelope(
      receipt_data, summary,
    )
    replay_receipt_data =
      SummaryRendererForPerformance.numerical_summary_rendering_receipt_data(
        replay_render;
        source_summary_artifact_id = summary["artifact_id"],
        source_summary_path = source_summary_repository_path,
        source_summary_sha256 = source_summary_sha256,
        output_markdown_path = output_markdown_repository_path,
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
    @test receipt_data["source_summary_sha256"] == source_summary_sha256
    @test receipt_data["output_markdown_sha256"] ==
      bytes2hex(sha256(read(markdown_path)))
    @test receipt_data["output_markdown_bytes"] == filesize(markdown_path)
    @test receipt_data["externalized_payloads"] == first_render.externalized_payloads
    @test receipt_data["renderer_source_sha256"] ==
      SummaryRendererForPerformance.numerical_summary_renderer_source_sha256()
    @test receipt_data["template_source_sha256"] ==
      SummaryRendererForPerformance.numerical_summary_template_sha256()
    @test receipt_data["deterministic_ordering"]["passed"]
    @test receipt["artifact_type"] == "numerical-summary-rendering-receipt-v1"
    @test receipt["status"] == "COMPLETED"
    @test only(receipt["parent_artifacts"])["sha256"] == source_summary_sha256

    receipt_path = joinpath(temporary_root, "receipt.json")
    receipt_bytes = write_canonical_json(receipt_path, receipt)
    @test bytes2hex(sha256(read(receipt_path))) ==
      bytes2hex(sha256(codeunits(receipt_bytes)))
    for payload in receipt["payloads"]
      path = joinpath(temporary_root, String(payload["path"]))
      @test isfile(path)
      @test bytes2hex(sha256(read(path))) == payload["sha256"]
    end

    metrics = Dict{String, Any}(
      "schema_version" => "numerical-summary-performance-metrics-v1",
      "fixture" => Dict{String, Any}(
        "matrix_dimension" => LARGE_MATRIX_DIMENSION,
        "externalized_matrix_count" => length(first_render.externalized_payloads),
      ),
      "measurements" => Any[
        Dict{String, Any}(
          "metric_id" => "first_render_elapsed",
          "unit" => "nanoseconds",
          "value" => first_elapsed_ns,
          "budget" => MAXIMUM_RENDER_ELAPSED_NS,
          "assertion_policy" => "broad_operational_smoke_budget",
        ),
        Dict{String, Any}(
          "metric_id" => "replay_render_elapsed",
          "unit" => "nanoseconds",
          "value" => replay_elapsed_ns,
          "budget" => MAXIMUM_RENDER_ELAPSED_NS,
          "assertion_policy" => "broad_operational_smoke_budget",
        ),
        Dict{String, Any}(
          "metric_id" => "receipt_elapsed",
          "unit" => "nanoseconds",
          "value" => receipt_elapsed_ns,
          "assertion_policy" => "measure_only",
        ),
        Dict{String, Any}(
          "metric_id" => "source_summary_size",
          "unit" => "bytes",
          "value" => ncodeunits(summary_bytes),
          "budget" => MAXIMUM_SOURCE_SUMMARY_BYTES,
          "assertion_policy" => "fixture_safety_budget",
        ),
        Dict{String, Any}(
          "metric_id" => "external_payload_total_size",
          "unit" => "bytes",
          "value" => external_payload_bytes,
          "budget" => MAXIMUM_EXTERNAL_PAYLOAD_BYTES,
          "assertion_policy" => "fixture_safety_budget",
        ),
        Dict{String, Any}(
          "metric_id" => "markdown_size",
          "unit" => "bytes",
          "value" => first_render.markdown_bytes,
          "budget" => budget.maximum_markdown_bytes,
          "assertion_policy" => "registered_rendering_budget",
        ),
        Dict{String, Any}(
          "metric_id" => "receipt_size",
          "unit" => "bytes",
          "value" => ncodeunits(receipt_bytes),
          "assertion_policy" => "measure_only",
        ),
      ],
      "invariants" => Dict{String, Any}(
        "markdown_replay_identity" => first_render.markdown == replay_render.markdown,
        "receipt_replay_identity" => RendererForPerformance.canonical_json(receipt) ==
          RendererForPerformance.canonical_json(replay_receipt),
        "markdown_sha256" => receipt_data["output_markdown_sha256"],
        "receipt_sha256" => bytes2hex(sha256(codeunits(receipt_bytes))),
      ),
    )
    println(
      "NUMERICAL_SUMMARY_PERFORMANCE_METRICS=" *
      RendererForPerformance.canonical_json(metrics),
    )
  end
end

end
