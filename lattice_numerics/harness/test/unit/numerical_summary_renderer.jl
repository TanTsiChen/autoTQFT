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
const SNAPSHOT_SHA256 = repeat("c", 64)
const SOURCE_SHA256 = repeat("d", 64)

complex_matrix(scale = 1.0) = Dict{String, Any}(
  "real" => [[scale, 0.0], [0.0, scale]],
  "imag" => [[0.0, 0.0], [0.0, 0.0]],
)

source_ref(source_id, locator) = Dict{String, Any}(
  "source_id" => source_id,
  "source_locator" => locator,
)

function source_entry(artifact_type, artifact_id)
  return Dict{String, Any}(
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "path" => "lattice_numerics/work/source.test/ed/renderer-run/outputs/$(artifact_id).json",
    "sha256" => bytes2hex(sha256(codeunits(artifact_id))),
  )
end

function sparse_rule_set(class_id, branch_id)
  return Dict{String, Any}(
    "isomorphism_class" => class_id,
    "branch_id" => branch_id,
    "rules" => Any[
      Dict{String, Any}(
        "left_object" => 0,
        "right_object" => 1,
        "outputs" => Any[Dict{String, Any}("object" => 1, "multiplicity" => 1)],
      ),
      Dict{String, Any}(
        "left_object" => 1,
        "right_object" => 1,
        "outputs" => Any[
          Dict{String, Any}("object" => 0, "multiplicity" => 1),
          Dict{String, Any}("object" => 1, "multiplicity" => 1),
        ],
      ),
    ],
  )
end

function ground_record(index)
  ratio = 0.08 / index
  return Dict{String, Any}(
    "size_id" => "size-$(index)",
    "L1" => index + 2,
    "L2" => index + 2,
    "N_sites" => (index + 2)^2,
    "size_metric_value" => Float64(index + 2),
    "shape_family_id" => "square",
    "degeneracy" => 2,
    "splitting_to_gap_ratio" => ratio,
    "splitting_to_gap_ratio_upper" => ratio + 0.001,
    "status" => "REPORTED",
    "source_id" => "ground-series",
    "source_locator" => "/data/per_size_metrics/$(index - 1)",
  )
end

function modular_record(index; include_matrices = true)
  return Dict{String, Any}(
    "size_id" => "size-$(index)",
    "shape_family_id" => "square",
    "size_metric_value" => Float64(index + 2),
    "N_sites" => (index + 2)^2,
    "s" => Dict{String, Any}(
      "status" => "AVAILABLE",
      "quality_status" => "PASS",
      "branch_ids" => ["s.$(index)"],
      "representative_matrix" => include_matrices ? complex_matrix(1 / sqrt(2)) : nothing,
      "matrix_refs" => Any[source_ref("modular-s", "/data/branches/$(index - 1)/matrix")],
    ),
    "t" => Dict{String, Any}(
      "status" => "AVAILABLE",
      "quality_status" => "PASS",
      "candidate_ids" => ["t.$(index)"],
      "representative_matrix" => include_matrices ? complex_matrix() : nothing,
      "matrix_refs" => Any[source_ref("modular-t", "/data/candidates/$(index - 1)/matrix")],
    ),
    "fusion" => Dict{String, Any}(
      "status" => "AVAILABLE",
      "quality_status" => "PASS",
      "branch_ids" => ["fusion.$(index)"],
      "isomorphism_classes" => ["z2-ring"],
      "nonzero_rule_sets" => Any[sparse_rule_set("z2-ring", "fusion.$(index)")],
      "table_refs" => Any[source_ref("modular-s", "/data/branches/$(index - 1)/fusion")],
    ),
  )
end

function dependence_row(index)
  distance = 0.01 * (8 - index)
  return Dict{String, Any}(
    "size_id" => "size-$(index)",
    "s_status" => "COMPARED",
    "s_distance" => distance,
    "t_status" => "COMPARED",
    "t_distance" => distance / 2,
    "t_alignment" => Dict{String, Any}(
      "shape_family_id" => "square",
      "reference_size_id" => "size-8",
      "size_id" => "size-$(index)",
      "size_candidate_id" => "t.$(index)",
      "reference_candidate_id" => "t.8",
      "size_permutation" => [1, 2],
      "reference_permutation" => [2, 1],
      "canonical_label_order" => ["vacuum", "anyon"],
      "comparison_mode" => "PROJECTIVE",
      "common_phase_treatment" => "ONE_GLOBAL_UNIT_PHASE_REMOVED",
      "applied_global_phase" => Dict{String, Any}("real" => 1.0, "imag" => 0.0),
      "phase_minimizer_status" => "UNIQUE",
      "normalized_frobenius_distance" => distance / 2,
      "status" => "COMPARED",
    ),
    "fusion_class_status" => "STABLE",
    "common_fusion_classes" => ["z2-ring"],
    "status" => "STABLE",
  )
end

function summary_envelope(data; limitations = String[])
  return Dict{String, Any}(
    "schema_version" => "numerical-validation-summary-v1",
    "artifact_type" => "numerical-validation-summary-v1",
    "artifact_id" => "summary.renderer-test",
    "run_id" => "renderer-run",
    "producer" => Dict{String, Any}(
      "kind" => "workflow",
      "component_id" => "numerical_validation_summary_assembler",
      "component_version" => "1",
    ),
    "method" => "ed",
    "implementation" => Dict{String, Any}(
      "implementation_id" => "numerical_validation_summary_assembler",
      "version" => "1",
      "source_sha256" => SOURCE_SHA256,
      "registry_status" => "experimental",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ),
    "model_snapshot_sha256" => SNAPSHOT_SHA256,
    "parent_artifacts" => Any[],
    "numerical_controls" => Any[],
    "status" => "COMPLETED",
    "limitations" => limitations,
    "payloads" => Any[],
    "data" => data,
  )
end

function compact_summary(; limitations = String[])
  ground = Any[ground_record(index) for index in 1:8]
  modular = Any[modular_record(index) for index in 1:8]
  data = Dict{String, Any}(
    "summary_id" => "summary.renderer-test",
    "model_id" => "model.test",
    "run_or_campaign_ids" => ["renderer-run"],
    "system_sizes" => ["size-$(index)" for index in 1:8],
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
        "shape_family_id" => "square", "size_id" => "size-8",
      )],
      "per_size" => modular,
      "size_dependence" => Dict{String, Any}(
        "status" => "AVAILABLE",
        "outcome" => "STABLE",
        "size_metric" => "shortest_noncontractible_cycle",
        "shape_family_handling" => "SEPARATE_COMPARISONS",
        "shape_families" => Any[Dict{String, Any}(
          "shape_family_id" => "square",
          "reference_size_id" => "size-8",
          "rows" => Any[dependence_row(index) for index in 1:7],
          "status" => "STABLE",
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
        "status" => "AVAILABLE",
        "outcome" => "PASS",
        "cross_file_checks_passed" => true,
        "source" => source_ref("ground-series", "/data"),
      ),
    ),
  )
  return summary_envelope(data; limitations = limitations)
end

function ambiguity_summary()
  summary = compact_summary()
  summary["data"]["system_sizes"] = ["size-1", "size-2"]
  summary["data"]["ground_state_degeneracy"]["per_size"] = Any[
    ground_record(1), ground_record(2),
  ]
  record = modular_record(2; include_matrices = false)
  record["s"]["status"] = "AMBIGUOUS"
  record["s"]["branch_ids"] = ["s.alpha", "s.beta"]
  record["s"]["matrix_refs"] = Any[
    source_ref("modular-s", "/data/branches/alpha/matrix"),
    source_ref("modular-s", "/data/branches/beta/matrix"),
  ]
  record["t"]["status"] = "AMBIGUOUS"
  record["t"]["candidate_ids"] = ["t.one", "t.two", "t.three"]
  record["t"]["matrix_refs"] = Any[
    source_ref("modular-t", "/data/candidates/$(index)/matrix") for index in 1:3
  ]
  record["fusion"]["status"] = "AMBIGUOUS"
  record["fusion"]["branch_ids"] = ["fusion.alpha", "fusion.beta"]
  record["fusion"]["isomorphism_classes"] = ["class-a", "class-b"]
  record["fusion"]["nonzero_rule_sets"] = Any[
    sparse_rule_set("class-a", "fusion.alpha"),
    sparse_rule_set("class-a", "fusion.alpha.duplicate"),
    sparse_rule_set("class-b", "fusion.beta"),
  ]
  summary["data"]["modular_data"]["per_size"] = Any[record]
  summary["data"]["modular_data"]["representative_sizes"] = Any[
    Dict{String, Any}("shape_family_id" => "square", "size_id" => "size-2"),
  ]
  summary["data"]["modular_data"]["size_dependence"]["status"] = "AMBIGUOUS"
  summary["data"]["modular_data"]["size_dependence"]["outcome"] = "AMBIGUOUS"
  summary["data"]["modular_data"]["size_dependence"]["shape_families"] = Any[]
  return summary
end

headings(markdown) = [line for line in split(markdown, '\n') if startswith(line, "#")]
occurrences(pattern, text) = length(collect(eachmatch(Regex(pattern), text)))
function limitation_lines(markdown)
  block = last(split(markdown, "## Limitations"))
  return [line for line in split(block, '\n') if startswith(line, "- ")]
end

@testset "compact renderer has four fixed headings and bounded deterministic output" begin
  limitations = vcat(
    ["finite-size caveat $(index)" for index in 1:12],
    [
      "T comparison never uses independent row or column phases",
      "matrix entries are not extrapolated to the thermodynamic limit",
      "NOT_APPLICABLE at one optional route",
    ],
  )
  summary = compact_summary(limitations = limitations)
  first_render = SummaryRendererForTest.render_numerical_summary(summary)
  replay = SummaryRendererForTest.render_numerical_summary(summary)
  markdown = first_render.markdown

  @test first_render.markdown == replay.markdown
  @test first_render.markdown_bytes == ncodeunits(markdown)
  @test first_render.markdown_bytes < 64 * 1024
  @test headings(markdown) == [
    "# Numerical Validation Summary",
    "## 1. Ground-state degeneracy",
    "## 2. Modular data",
    "## Limitations",
  ]
  @test occurrences("Representative S for", markdown) == 1
  @test occurrences("Representative T for", markdown) == 1
  @test occurrences("Fusion class `z2-ring`", markdown) == 1
  @test length(only(summary["data"]["modular_data"]["size_dependence"]["shape_families"])["rows"]) == 7
  @test length(limitation_lines(markdown)) <= 8
  for forbidden in (
    "s_comparisons", "t_comparisons", "t_unresolved_pairs", "fusion_comparisons",
    "degeneracy_sequence", "ratio_sequence", "rounded_fusion_table", "[[[",
    "never uses independent row or column phases", "NOT_APPLICABLE",
  )
    @test !occursin(forbidden, markdown)
  end
  @test first_render.externalized_payloads == Any[]
  @test first_render.objective_language_lint["passed"]
  @test first_render.objective_language_lint["checked_sections"] == [
    "metadata", "ground_state_degeneracy", "modular_data", "limitations",
  ]
end

@testset "ambiguity retains all IDs without inlining candidate matrices" begin
  rendered = SummaryRendererForTest.render_numerical_summary(ambiguity_summary())
  markdown = rendered.markdown
  for id in (
    "s.alpha", "s.beta", "t.one", "t.two", "t.three",
    "fusion.alpha", "fusion.beta",
  )
    @test occursin(id, markdown)
  end
  @test !occursin("Representative S for", markdown)
  @test !occursin("Representative T for", markdown)
  @test !occursin("`[", markdown)
  @test occurrences("S is ambiguous", markdown) == 1
  @test occurrences("T is ambiguous", markdown) == 1
  @test occurrences("Fusion class `class-a`", markdown) == 1
  @test occurrences("Fusion class `class-b`", markdown) == 1
end

@testset "limitations cannot inject headings and objective-language violations fail" begin
  injected = compact_summary(limitations = ["finite caveat\n## Hidden ledger"])
  rendered = SummaryRendererForTest.render_numerical_summary(injected)
  @test headings(rendered.markdown) == [
    "# Numerical Validation Summary",
    "## 1. Ground-state degeneracy",
    "## 2. Modular data",
    "## Limitations",
  ]
  @test !occursin("\n## Hidden ledger", rendered.markdown)

  forbidden = compact_summary(
    limitations = ["This probably indicates a selected physical interpretation."],
  )
  @test_throws ErrorException SummaryRendererForTest.render_numerical_summary(forbidden)
end

@testset "rendering budgets reject negatives and fall back compactly" begin
  fields = fieldnames(RendererTypesForTest.RenderingBudget)
  for bad_field in fields
    budget = Dict{String, Any}(String(field) => 1024 for field in fields)
    budget[String(bad_field)] = -1
    @test_throws ErrorException SummaryRendererForTest.render_numerical_summary(
      compact_summary(); budget = budget,
    )
  end
  tiny = RendererTypesForTest.RenderingBudget(
    maximum_inline_scalar_count = 1,
    maximum_inline_matrix_dimension = 1,
    maximum_inline_json_bytes = 16,
    maximum_markdown_bytes = 1024,
  )
  rendered = SummaryRendererForTest.render_numerical_summary(compact_summary(); budget = tiny)
  @test rendered.markdown_bytes <= 1024
  @test headings(rendered.markdown) == [
    "# Numerical Validation Summary",
    "## 1. Ground-state degeneracy",
    "## 2. Modular data",
    "## Limitations",
  ]
end

@testset "rendering receipt remains available only through explicit calls" begin
  mktempdir() do temporary_root
    summary = compact_summary()
    rendered = SummaryRendererForTest.render_numerical_summary(summary)
    markdown_path = joinpath(temporary_root, "numerical_validation_summary.md")
    write(markdown_path, rendered.markdown)
    receipt_data = SummaryRendererForTest.numerical_summary_rendering_receipt_data(
      rendered;
      source_summary_artifact_id = summary["artifact_id"],
      source_summary_path =
        "lattice_numerics/work/source.test/ed/renderer-run/outputs/summary/numerical_validation_summary.json",
      source_summary_sha256 = SOURCE_SHA256,
      output_markdown_path =
        "lattice_numerics/work/source.test/ed/renderer-run/outputs/summary/numerical_validation_summary.md",
    )
    receipt = SummaryRendererForTest.numerical_summary_rendering_receipt_envelope(
      receipt_data, summary,
    )
    @test receipt_data["output_markdown_sha256"] == bytes2hex(sha256(read(markdown_path)))
    @test receipt_data["output_markdown_bytes"] == filesize(markdown_path)
    @test receipt_data["externalized_payloads"] == Any[]
    @test receipt["artifact_type"] == "numerical-summary-rendering-receipt-v1"
    @test receipt["status"] == "COMPLETED"
    @test length(receipt["payloads"]) == 1
    @test only(receipt["parent_artifacts"])["sha256"] == SOURCE_SHA256
  end
end

end # module
