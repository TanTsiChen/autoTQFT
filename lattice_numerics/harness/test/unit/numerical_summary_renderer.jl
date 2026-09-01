module NumericalSummaryRendererTests

using SHA
using Test

const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))

module RendererHarness
const RENDERER_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
include(joinpath(RENDERER_HARNESS_ROOT, "src", "diagnostics", "Types.jl"))
include(joinpath(RENDERER_HARNESS_ROOT, "src", "diagnostics", "Renderer.jl"))
include(joinpath(RENDERER_HARNESS_ROOT, "src", "reporting", "NumericalSummaryRenderer.jl"))
end

const SummaryRendererForTest = RendererHarness.NumericalSummaryRenderer
const RendererTypesForTest = RendererHarness.HarnessTypes
const RENDERER_SNAPSHOT_SHA = repeat("c", 64)
const RENDERER_SOURCE_SHA = repeat("d", 64)

function renderer_matrix(dimension = 2)
  return Dict{String, Any}(
    "real" => [
      [row == column ? 1.0 : 0.0 for column in 1:dimension]
      for row in 1:dimension
    ],
    "imag" => [[0.0 for _ in 1:dimension] for _ in 1:dimension],
  )
end

function renderer_source(artifact_id, locator)
  return Dict{String, Any}(
    "artifact_type" => "modular-s-v2",
    "artifact_id" => artifact_id,
    "path" => "lattice_numerics/work/source.test/ed/test-run/outputs/$(artifact_id).json",
    "sha256" => bytes2hex(sha256(codeunits(artifact_id))),
    "source_locator" => locator,
  )
end

function renderer_summary(; limitation = nothing, include_matrix = true)
  sourced(value, status) = Dict{String, Any}(
    "value" => value,
    "status" => status,
    "sources" => Any[],
  )
  ground_record = Dict{String, Any}(
    "size_id" => "size-1",
    "degeneracy" => sourced(1, "REPORTED"),
    "splitting" => sourced(0.0, "REPORTED"),
    "gap" => sourced(2.0, "REPORTED"),
    "splitting_to_gap_ratio" => sourced(nothing, "NOT_APPLICABLE"),
    "splitting_to_gap_ratio_upper" => sourced(nothing, "NOT_APPLICABLE"),
    "ratio_status" => "NOT_APPLICABLE",
  )
  s_branches = include_matrix ? Any[Dict{String, Any}(
    "branch_pair_id" => "branch-1",
    "matrix_role" => "blind_convention_aligned",
    "source_version" => "modular-s-v2",
    "quality_status" => "PASS",
    "matrix" => renderer_matrix(),
    "source" => renderer_source("modular-s.renderer-test", "/data/matrix"),
  )] : Any[]
  modular_record = Dict{String, Any}(
    "size_id" => "size-1",
    "shape_family_id" => "square",
    "size_metric_value" => 4.0,
    "N_sites" => 16,
    "s" => Dict{String, Any}(
      "status" => include_matrix ? "AVAILABLE" : "INSUFFICIENT_DATA",
      "branches" => s_branches,
      "diagnostic_only_branches" => Any[],
    ),
    "t" => Dict{String, Any}(
      "status" => "NOT_APPLICABLE",
      "outcome" => "UNRESOLVED",
      "candidates" => Any[],
    ),
    "fusion" => Dict{String, Any}(
      "status" => "NOT_APPLICABLE",
      "isomorphism_classes" => Any[],
      "branches" => Any[],
      "diagnostic_only_branches" => Any[],
    ),
  )
  data = Dict{String, Any}(
    "summary_id" => "summary.renderer-test",
    "model_id" => "model.test",
    "run_or_campaign_ids" => ["test-run"],
    "system_sizes" => ["size-1"],
    "generation_status" => "PARTIAL",
    "ground_state_degeneracy" => Dict{String, Any}(
      "status" => "PARTIAL",
      "per_size" => Any[ground_record],
      "size_dependence" => Dict{String, Any}(
        "status" => "INSUFFICIENT_DATA",
        "size_metric" => nothing,
        "shape_family_handling" => "UNRESOLVED",
        "degeneracy_sequence" => Any[Dict{String, Any}(
          "size_id" => "size-1",
          "shape_family_id" => "square",
          "size_metric_value" => 4.0,
          "degeneracy" => sourced(1, "REPORTED"),
        )],
        "ratio_sequence" => Any[Dict{String, Any}(
          "size_id" => "size-1",
          "shape_family_id" => "square",
          "size_metric_value" => 4.0,
          "ratio" => sourced(nothing, "NOT_APPLICABLE"),
          "conservative_upper_bound" => sourced(nothing, "NOT_APPLICABLE"),
        )],
        "dimension_consistency" => "EXACT_ACROSS_SIZES",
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
  limitations = limitation === nothing ? String[] : [String(limitation)]
  return Dict{String, Any}(
    "schema_version" => "numerical-validation-summary-v1",
    "artifact_type" => "numerical-validation-summary-v1",
    "artifact_id" => "summary.renderer-test",
    "run_id" => "test-run",
    "producer" => Dict{String, Any}(
      "kind" => "workflow",
      "component_id" => "numerical_validation_summary_assembler",
      "component_version" => "1",
    ),
    "method" => "common",
    "implementation" => Dict{String, Any}(
      "implementation_id" => "numerical_validation_summary_assembler",
      "version" => "1",
      "source_sha256" => RENDERER_SOURCE_SHA,
      "registry_status" => "experimental",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ),
    "model_snapshot_sha256" => RENDERER_SNAPSHOT_SHA,
    "parent_artifacts" => Any[],
    "numerical_controls" => Any[],
    "status" => "COMPLETED",
    "limitations" => limitations,
    "payloads" => Any[],
    "data" => data,
  )
end

function markdown_headings(markdown)
  return [line for line in split(markdown, '\n') if startswith(line, "#")]
end

@testset "summary renderer emits only the fixed concise headings" begin
  rendered = SummaryRendererForTest.render_numerical_summary(renderer_summary())
  @test markdown_headings(rendered.markdown) == [
    "# Numerical Validation Summary",
    "## Run metadata",
    "## 1. Ground-state degeneracy",
    "### Per-size results",
    "### Size dependence",
    "## 2. Modular data",
    "### Per-size S and T",
    "### Fusion rules",
    "### Size dependence",
    "## Availability and limitations",
  ]
  for forbidden_heading in (
    "## Criterion diagnostics",
    "## Missing-data ledger",
    "## Claim ledger",
    "## Post-seal benchmark appendix",
    "## Artifact ledger",
  )
    @test !occursin(forbidden_heading, rendered.markdown)
  end
  @test rendered.objective_language_lint["passed"]
  @test rendered.objective_language_lint["checked_sections"] == [
    "run_metadata",
    "ground_state_degeneracy",
    "modular_data",
    "availability_and_limitations",
  ]
end

@testset "objective-language violations fail before a report is returned" begin
  forbidden = renderer_summary(
    limitation = "This probably indicates a selected physical interpretation.",
  )
  @test_throws ErrorException SummaryRendererForTest.render_numerical_summary(forbidden)
end

@testset "rendering budgets are nonnegative and inline identifiers are escaped" begin
  fields = (
    "maximum_inline_scalar_count",
    "maximum_inline_vector_length",
    "maximum_inline_matrix_dimension",
    "maximum_inline_table_rows",
    "maximum_inline_json_bytes",
    "maximum_markdown_bytes",
    "maximum_comprehensive_json_bytes",
  )
  for bad_field in fields
    budget = Dict{String, Any}(field => 1024 for field in fields)
    budget[bad_field] = -1
    @test_throws ErrorException SummaryRendererForTest.render_numerical_summary(
      renderer_summary(); budget = budget,
    )
  end

  summary = renderer_summary(include_matrix = false)
  modular = only(summary["data"]["modular_data"]["per_size"])
  modular["t"] = Dict{String, Any}(
    "status" => "AVAILABLE",
    "outcome" => "UNIQUELY_IDENTIFIED",
    "candidates" => Any[Dict{String, Any}(
      "candidate_id" => "candidate ` one",
      "matrix" => renderer_matrix(),
      "vacuum_label_status" => "IDENTIFIED",
      "common_phase_status" => "IDENTIFIED",
      "source" => renderer_source(
        "modular-t.escape-test", "/data/admissible_candidates/0",
      ),
    )],
  )
  rendered = SummaryRendererForTest.render_numerical_summary(summary)
  @test occursin("candidate &#96; one", rendered.markdown)
  @test !occursin("candidate ` one", rendered.markdown)
end

@testset "limitation text cannot inject Markdown structure" begin
  summary = renderer_summary(limitation = "finite caveat\n## Hidden ledger")
  rendered = SummaryRendererForTest.render_numerical_summary(summary)
  @test markdown_headings(rendered.markdown) == [
    "# Numerical Validation Summary",
    "## Run metadata",
    "## 1. Ground-state degeneracy",
    "### Per-size results",
    "### Size dependence",
    "## 2. Modular data",
    "### Per-size S and T",
    "### Fusion rules",
    "### Size dependence",
    "## Availability and limitations",
  ]
  @test !occursin("\n## Hidden ledger", rendered.markdown)
end

@testset "rendering is deterministic and externalized payloads are hashed" begin
  mktempdir() do temporary_root
    written = Dict{String, String}()
    writer = function (role, contents, digest)
      path = joinpath(temporary_root, "$(role)-$(digest).json")
      open(path, "w") do io
        write(io, contents)
      end
      written[digest] = path
      return path
    end
    tiny_matrix_budget = RendererTypesForTest.RenderingBudget(
      maximum_inline_scalar_count = 64,
      maximum_inline_matrix_dimension = 1,
      maximum_inline_json_bytes = 4096,
      maximum_markdown_bytes = 500 * 1024,
    )
    summary = renderer_summary()
    first_render = SummaryRendererForTest.render_numerical_summary(
      summary; budget = tiny_matrix_budget, payload_writer = writer,
    )
    replay = SummaryRendererForTest.render_numerical_summary(
      summary; budget = tiny_matrix_budget, payload_writer = writer,
    )
    @test first_render.markdown == replay.markdown
    @test first_render.externalized_payloads == replay.externalized_payloads
    @test first_render.objective_language_lint == replay.objective_language_lint
    @test first_render.markdown_bytes == ncodeunits(first_render.markdown)
    @test length(first_render.externalized_payloads) == 1

    payload = only(first_render.externalized_payloads)
    @test startswith(payload["role"], "s_size_1_branch_1_modular_s_renderer_test_")
    @test isfile(payload["path"])
    @test bytes2hex(sha256(read(payload["path"]))) == payload["sha256"]
    @test ncodeunits(read(payload["path"], String)) == payload["byte_count"]
    @test occursin("External payload:", first_render.markdown)
    @test !occursin("`[1.0, 0.0]`", first_render.markdown)

    markdown_path = joinpath(temporary_root, "summary.md")
    open(markdown_path, "w") do io
      write(io, first_render.markdown)
    end
    receipt_data = SummaryRendererForTest.numerical_summary_rendering_receipt_data(
      first_render;
      source_summary_artifact_id = summary["artifact_id"],
      source_summary_path =
        "lattice_numerics/work/renderer-test/ed/renderer-run/outputs/summary/numerical_validation_summary.json",
      source_summary_sha256 = RENDERER_SOURCE_SHA,
      output_markdown_path =
        "lattice_numerics/work/renderer-test/ed/renderer-run/outputs/summary/numerical_validation_summary.md",
    )
    @test receipt_data["output_markdown_sha256"] ==
      bytes2hex(sha256(read(markdown_path)))
    @test receipt_data["output_markdown_bytes"] == filesize(markdown_path)
    @test receipt_data["renderer_source_sha256"] ==
      SummaryRendererForTest.numerical_summary_renderer_source_sha256()
    @test receipt_data["template_source_sha256"] ==
      SummaryRendererForTest.numerical_summary_template_sha256()
    @test receipt_data["externalized_payloads"] == first_render.externalized_payloads
    @test receipt_data["rendering_budget"] == first_render.rendering_budget
    @test receipt_data["deterministic_ordering"]["passed"]

    receipt = SummaryRendererForTest.numerical_summary_rendering_receipt_envelope(
      receipt_data, summary,
    )
    @test receipt["artifact_type"] == "numerical-summary-rendering-receipt-v1"
    @test receipt["status"] == "COMPLETED"
    @test only(receipt["parent_artifacts"])["sha256"] == RENDERER_SOURCE_SHA
    @test length(receipt["payloads"]) == 2
    @test receipt["data"]["output_markdown_sha256"] ==
      bytes2hex(sha256(codeunits(first_render.markdown)))
    @test_throws ErrorException SummaryRendererForTest.numerical_summary_rendering_receipt_data(
      first_render;
      source_summary_artifact_id = summary["artifact_id"],
      source_summary_path = receipt_data["source_summary_path"],
      source_summary_sha256 = RENDERER_SOURCE_SHA,
      output_markdown_path = receipt_data["output_markdown_path"],
      language = "zh",
    )
    @test_throws ErrorException SummaryRendererForTest.numerical_summary_rendering_receipt_envelope(
      receipt_data, summary; metadata = Dict{String, Any}("method" => "bogus"),
    )
    @test_throws ErrorException SummaryRendererForTest.numerical_summary_rendering_receipt_envelope(
      receipt_data, summary;
      metadata = Dict{String, Any}("numerical_controls" => Any[42]),
    )
  end
end


@testset "external payload roles bind distinct source identities" begin
  mktempdir() do temporary_root
    summary = renderer_summary(include_matrix = false)
    modular = only(summary["data"]["modular_data"]["per_size"])
    modular["t"] = Dict{String, Any}(
      "status" => "AMBIGUOUS",
      "outcome" => "AMBIGUOUS",
      "candidates" => Any[
        Dict{String, Any}(
          "candidate_id" => "shared-local-id",
          "matrix" => renderer_matrix(),
          "vacuum_label_status" => "IDENTIFIED",
          "common_phase_status" => "IDENTIFIED",
          "source" => renderer_source("modular-t.parent-a", "/data/admissible_candidates/0"),
        ),
        Dict{String, Any}(
          "candidate_id" => "shared-local-id",
          "matrix" => renderer_matrix(),
          "vacuum_label_status" => "IDENTIFIED",
          "common_phase_status" => "IDENTIFIED",
          "source" => renderer_source("modular-t.parent-b", "/data/admissible_candidates/0"),
        ),
      ],
    )
    writer = (role, contents, digest) -> begin
      path = joinpath(temporary_root, "$(role)-$(digest).json")
      write(path, contents)
      path
    end
    budget = RendererTypesForTest.RenderingBudget(maximum_inline_matrix_dimension = 1)
    rendered = SummaryRendererForTest.render_numerical_summary(
      summary; budget = budget, payload_writer = writer,
    )
    roles = String.(getindex.(rendered.externalized_payloads, "role"))
    @test length(roles) == 2
    @test length(unique(roles)) == 2
    @test all(role -> occursin("shared_local_id", role), roles)
  end
end

end
