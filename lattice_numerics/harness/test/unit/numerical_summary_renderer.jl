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
    "status" => "COMPARED",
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
        "degeneracy_consistency" => "EXACT_ACROSS_SIZES",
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
        "outcome" => "COMPARED",
        "size_metric" => "shortest_noncontractible_cycle",
        "shape_family_handling" => "SEPARATE_COMPARISONS",
        "shape_families" => Any[Dict{String, Any}(
          "shape_family_id" => "square",
          "reference_size_id" => "size-8",
          "rows" => Any[dependence_row(index) for index in 1:7],
          "status" => "COMPARED",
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

function no_data_summary()
  summary = compact_summary(limitations = [
    "modular-data-series-v1 is unavailable",
    "joint_st_compatibility = UNRESOLVED",
  ])
  summary["data"]["system_sizes"] = Any[]
  summary["data"]["generation_status"] = "PARTIAL"
  summary["data"]["ground_state_degeneracy"]["status"] = "UNAVAILABLE"
  summary["data"]["ground_state_degeneracy"]["per_size"] = Any[]
  summary["data"]["modular_data"]["status"] = "UNAVAILABLE"
  summary["data"]["modular_data"]["per_size"] = Any[]
  summary["data"]["modular_data"]["representative_sizes"] = Any[]
  summary["data"]["modular_data"]["size_dependence"]["shape_families"] = Any[]
  return summary
end

function null_size_summary()
  summary = compact_summary()
  summary["data"]["system_sizes"] = ["size-10", "size-2"]
  ground = Any[ground_record(10), ground_record(2)]
  modular = Any[modular_record(10; include_matrices = false), modular_record(2; include_matrices = false)]
  for record in vcat(ground, modular)
    record["shape_family_id"] = nothing
    record["size_metric_value"] = nothing
    record["N_sites"] = nothing
  end
  for record in modular
    for key in ("s", "t", "fusion")
      record[key]["status"] = "UNAVAILABLE"
    end
    record["fusion"]["nonzero_rule_sets"] = Any[]
  end
  summary["data"]["ground_state_degeneracy"]["per_size"] = ground
  summary["data"]["modular_data"]["per_size"] = modular
  summary["data"]["modular_data"]["representative_sizes"] = Any[]
  summary["data"]["modular_data"]["joint_st_compatibility"] = "UNRESOLVED"
  summary["data"]["modular_data"]["size_dependence"]["shape_families"] = Any[
    Dict{String, Any}(
      "shape_family_id" => nothing,
      "reference_size_id" => "size-10",
      "rows" => Any[
        Dict{String, Any}(
          "size_id" => size_id, "s_distance" => nothing, "t_distance" => nothing,
          "fusion_class_status" => "INSUFFICIENT_DATA", "status" => "INSUFFICIENT_DATA",
        ) for size_id in ("size-10", "size-2")
      ],
    ),
  ]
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
    "# Numerical Results Summary",
    "## 1. Ground-state degeneracy",
    "## 2. Modular S and T matrices",
    "## Limitations",
  ]
  @test occurrences("S matrix at the largest size with an available matrix", markdown) == 1
  @test occurrences("T matrix at the largest size with an available matrix", markdown) == 1
  @test occurrences("Fusion rules at the largest size with this validated rule set", markdown) == 1
  @test occursin("System sizes included in this report: 3 × 3, 4 × 4", markdown)
  @test !occursin("Sizes calculated:", markdown)
  @test occursin("q is the candidate ground-state multiplicity", markdown)
  @test occursin("| Size | Candidate ground states q | δ/Δ | What this means |", markdown)
  @test occursin(
    "A value of 0 means the two matrices agree after the allowed changes of state order and phase convention.",
    markdown,
  )
  @test occursin("S and T were compared with the largest size", markdown)
  @test !occursin("Consistent across sizes", markdown)
  @test length(only(summary["data"]["modular_data"]["size_dependence"]["shape_families"])["rows"]) == 7
  @test length(limitation_lines(markdown)) <= 8
  for forbidden in (
    "s_comparisons", "t_comparisons", "t_unresolved_pairs", "fusion_comparisons",
    "degeneracy_sequence", "ratio_sequence", "rounded_fusion_table", "[[[",
    "never uses independent row or column phases", "NOT_APPLICABLE",
  )
    @test !occursin(forbidden, markdown)
  end
  for code in (
    "COMPLETED", "COMPLETE", "PARTIAL", "REPORTED", "AVAILABLE", "AMBIGUOUS",
    "INSUFFICIENT_DATA", "UNRESOLVED", "NOT_APPLICABLE", "UNAVAILABLE",
    "DIAGNOSTIC_ONLY", "TREND_ONLY", "MODEL_DEPENDENT",
  )
    @test !occursin(Regex("\\b$(code)\\b"), markdown)
  end
  for term in (
    "artifact", "payload", "receipt", "closure", "replay", "source locator",
    "schema", "route group", "criterion instance", "source_sha256",
  )
    @test !occursin(term, lowercase(markdown))
  end
  @test findfirst("q is the candidate", markdown).start < findfirst("| Size |", markdown).start
  @test occursin("δ/Δ is the dimensionless finite-size splitting ratio", markdown)
  @test !occursin("IDs and source files", markdown)
  @test !occursin("exact solver", lowercase(markdown))
  @test !occursin("size-1", markdown)
  @test !occursin("square", markdown)
  @test first_render.externalized_payloads == Any[]
  @test first_render.objective_language_lint["passed"]
  @test first_render.objective_language_lint["checked_sections"] == [
    "metadata", "ground_state_degeneracy", "modular_data", "limitations",
  ]
end

@testset "ambiguity counts alternatives without exposing technical IDs" begin
  summary = ambiguity_summary()
  rendered = SummaryRendererForTest.render_numerical_summary(summary)
  markdown = rendered.markdown
  for id in (
    "s.alpha", "s.beta", "t.one", "t.two", "t.three",
    "fusion.alpha", "fusion.beta",
  )
    @test occursin(id, SummaryRendererForTest.canonical_json(summary))
    @test !occursin(id, markdown)
  end
  @test !occursin("S matrix at the largest size with an available matrix", markdown)
  @test !occursin("T matrix at the largest size with an available matrix", markdown)
  @test !occursin("Fusion rules at the largest size with this validated rule set", markdown)
  @test !occursin("`[", markdown)
  @test occurrences(raw"Several possible S matrices remain \(2\)\.", markdown) == 1
  @test occurrences(raw"Several possible T matrices remain \(3\)\.", markdown) == 1
  @test occurrences(
    raw"More than one possible set of fusion rules remains at 4 × 4 \(2\)\.",
    markdown,
  ) == 1
  @test occursin("| 4 × 4 | Several possible matrices remain | Several possible matrices remain | Several possible rule sets remain |", markdown)
  @test !occursin("Several possible matrices remain (2)", markdown)
  @test !occursin("Several possible rule sets remain (2)", markdown)
  @test !occursin("isomorphism class", lowercase(markdown))

  incomplete_enumeration = ambiguity_summary()
  incomplete_fusion = incomplete_enumeration["data"]["modular_data"]["per_size"][1][
    "fusion"
  ]
  incomplete_fusion["nonzero_rule_sets"] = Any[]
  incomplete_markdown = SummaryRendererForTest.render_numerical_summary(
    incomplete_enumeration,
  ).markdown
  @test occurrences(
    raw"More than one possible set of fusion rules remains at 4 × 4 \(2\)\.",
    incomplete_markdown,
  ) == 1
  @test !occursin("Fusion rules at the largest size with this validated rule set", incomplete_markdown)

  defensive = ambiguity_summary()
  defensive_s = defensive["data"]["modular_data"]["per_size"][1]["s"]
  defensive_s["branch_ids"] = ["s.only"]
  defensive_markdown = SummaryRendererForTest.render_numerical_summary(defensive).markdown
  @test occursin("| 4 × 4 | Could not be determined |", defensive_markdown)
  @test !occursin("Several possible S matrices remain (1).", defensive_markdown)

  repeated_vacuum_branches = ambiguity_summary()
  repeated_vacuum_branches["data"]["modular_data"]["per_size"][1]["fusion"][
    "isomorphism_classes"
  ] = ["one-rule-set"]
  repeated_markdown = SummaryRendererForTest.render_numerical_summary(
    repeated_vacuum_branches,
  ).markdown
  @test !occursin("| Several possible rule sets remain |", repeated_markdown)

  mixed = compact_summary()
  mixed_records = mixed["data"]["modular_data"]["per_size"]
  mixed_records[1]["s"]["status"] = "AMBIGUOUS"
  mixed_records[1]["s"]["branch_ids"] = ["s.alpha", "s.shared"]
  mixed_records[1]["s"]["representative_matrix"] = nothing
  mixed_records[2]["s"]["status"] = "AMBIGUOUS"
  mixed_records[2]["s"]["branch_ids"] = ["s.shared", "s.beta"]
  mixed_records[2]["s"]["representative_matrix"] = nothing
  mixed_markdown = SummaryRendererForTest.render_numerical_summary(mixed).markdown
  @test occurrences("S matrix at the largest size with an available matrix", mixed_markdown) == 1
  @test !occursin("Several possible S matrices remain", mixed_markdown)
  @test !any(id -> occursin(id, mixed_markdown), ("s.alpha", "s.shared", "s.beta"))

  per_size = compact_summary()
  per_size_records = per_size["data"]["modular_data"]["per_size"][1:2]
  per_size["data"]["modular_data"]["per_size"] = per_size_records
  for (record, ids) in zip(per_size_records, (("s.alpha", "s.beta"), ("s.gamma", "s.delta")))
    record["s"]["status"] = "AMBIGUOUS"
    record["s"]["branch_ids"] = collect(ids)
    record["s"]["representative_matrix"] = nothing
  end
  per_size_markdown = SummaryRendererForTest.render_numerical_summary(per_size).markdown
  @test occurrences(raw"Several possible S matrices remain \(2\)\.", per_size_markdown) == 1
  @test !occursin("Several possible S matrices remain (4).", per_size_markdown)

  changing_fusion = compact_summary()
  changing_records = changing_fusion["data"]["modular_data"]["per_size"]
  changing_records[1]["fusion"]["nonzero_rule_sets"] = Any[
    sparse_rule_set("class-a", "fusion.a"),
  ]
  largest_rule_set = sparse_rule_set("class-b", "fusion.b")
  largest_rule_set["rules"][2]["outputs"][2]["object"] = 7
  changing_records[end]["fusion"]["nonzero_rule_sets"] = Any[largest_rule_set]
  changing_markdown = SummaryRendererForTest.render_numerical_summary(changing_fusion).markdown
  @test occursin("Fusion rules at the largest size with this validated rule set", changing_markdown)
  @test occursin("1 × 1 = 0 + 7", changing_markdown)
  @test !occursin("possible set of fusion rules", lowercase(changing_markdown))
end

@testset "fusion rules cover every retained shape family without silent omission" begin
  summary = compact_summary()
  rectangle = modular_record(6; include_matrices = false)
  rectangle["size_id"] = "rectangle-6"
  rectangle["shape_family_id"] = "rectangle"
  rectangle["size_metric_value"] = 6.0
  rectangle["N_sites"] = 24
  rectangle_rules = sparse_rule_set("rectangle-ring", "fusion.rectangle")
  rectangle_rules["rules"][2]["outputs"][2]["object"] = 7
  rectangle["fusion"]["branch_ids"] = ["fusion.rectangle"]
  rectangle["fusion"]["isomorphism_classes"] = ["rectangle-ring"]
  rectangle["fusion"]["nonzero_rule_sets"] = Any[rectangle_rules]
  push!(summary["data"]["modular_data"]["per_size"], rectangle)

  markdown = SummaryRendererForTest.render_numerical_summary(summary).markdown
  @test occurrences(
    "Fusion rules at the largest size with this validated rule set \\(10 × 10\\)", markdown,
  ) == 1
  @test occurrences(
    "Fusion rules at the largest size with this validated rule set \\(24 sites\\)", markdown,
  ) == 1
  @test occurrences(raw"1 × 1 = 0 \+ 1", markdown) == 1
  @test occurrences(raw"1 × 1 = 0 \+ 7", markdown) == 1
  @test !occursin("Additional valid fusion rules", markdown)

  one_rule_budget = RendererTypesForTest.RenderingBudget(
    maximum_inline_table_rows = 1,
  )
  shortened = SummaryRendererForTest.render_numerical_summary(
    summary; budget = one_rule_budget,
  ).markdown
  @test occursin(
    "Additional valid fusion rules are listed in the JSON file.", shortened,
  )
end

@testset "partial and unavailable data render safely with null size metadata" begin
  empty_render = SummaryRendererForTest.render_numerical_summary(no_data_summary())
  @test occursin("No ground-state result was available.", empty_render.markdown)
  @test occursin("No Modular S or T matrix was available.", empty_render.markdown)
  @test occursin("The JSON file records why each result is missing.", empty_render.markdown)
  @test occursin(
    "Report status: Partial; some requested result states are still missing.",
    empty_render.markdown,
  )
  @test !occursin(r"\b(?:PARTIAL|UNAVAILABLE|UNRESOLVED)\b", empty_render.markdown)

  null_render = SummaryRendererForTest.render_numerical_summary(null_size_summary())
  @test occursin("No Modular S or T matrix was available.", null_render.markdown)
  @test !occursin("unspecified shape", null_render.markdown)
  @test findfirst("4 × 4", null_render.markdown) < findfirst("12 × 12", null_render.markdown)

  physical = null_size_summary()
  physical_records = physical["data"]["modular_data"]["per_size"]
  physical_records[1]["size_metric_value"] = 2.0
  physical_records[1]["N_sites"] = 4
  physical_records[2]["size_metric_value"] = 10.0
  physical_records[2]["N_sites"] = 100
  physical_markdown = SummaryRendererForTest.render_numerical_summary(physical).markdown
  dependence_block = last(split(
    physical_markdown,
    "Largest completed system used for comparison";
    limit = 2,
  ))
  @test findfirst("| 12 × 12 |", dependence_block) < findfirst("| 4 × 4 |", dependence_block)
end

@testset "nonzero matrix distances are reported without a stability verdict" begin
  summary = compact_summary()
  family = only(
    summary["data"]["modular_data"]["size_dependence"]["shape_families"],
  )
  row = first(family["rows"])
  row["s_distance"] = 0.25
  row["t_distance"] = 0.125
  row["s_status"] = "COMPARED"
  row["t_status"] = "COMPARED"
  row["status"] = "COMPARED"
  family["status"] = "COMPARED"
  summary["data"]["modular_data"]["size_dependence"]["outcome"] = "COMPARED"

  markdown = SummaryRendererForTest.render_numerical_summary(summary).markdown
  @test occursin("| 3 × 3 | 0.25 | 0.125 |", markdown)
  @test occursin("S and T were compared with the largest size", markdown)
  @test !occursin("Consistent across sizes", markdown)
end

@testset "limitations use explicit messages and send unknown details to JSON" begin
  injected = compact_summary(limitations = ["finite caveat\n## Hidden ledger"])
  rendered = SummaryRendererForTest.render_numerical_summary(injected)
  @test headings(rendered.markdown) == [
    "# Numerical Results Summary",
    "## 1. Ground-state degeneracy",
    "## 2. Modular S and T matrices",
    "## Limitations",
  ]
  @test !occursin("\n## Hidden ledger", rendered.markdown)

  forbidden = compact_summary(
    limitations = ["This probably indicates a selected physical interpretation."],
  )
  forbidden_markdown = SummaryRendererForTest.render_numerical_summary(forbidden).markdown
  @test occursin(
    "More technical details are available in the JSON file.", forbidden_markdown,
  )
  @test !occursin("probably indicates", forbidden_markdown)

  status_codes = [
    "COMPLETED", "COMPLETE", "PARTIAL", "FAILED", "TIMEOUT", "RESOURCE_UNAVAILABLE",
    "DEPENDENCY_MISSING", "OUTPUT_INVALID", "REPORTED", "AVAILABLE", "AMBIGUOUS",
    "INSUFFICIENT_DATA", "UNRESOLVED", "NOT_APPLICABLE", "UNAVAILABLE",
    "DIAGNOSTIC_ONLY", "PASS", "FAIL", "NOT_EVALUATED", "STABLE", "CONSISTENT",
    "INCONSISTENT", "TREND_ONLY", "LOW_CONFIDENCE", "QUANTITATIVE", "MODEL_DEPENDENT",
    "COMPARED", "CONFIRMED", "IDENTIFIED", "UNIQUE", "SURVIVES", "BLIND_VALID",
    "SEPARATE_COMPARISONS", "COMPLETE_FINITE_SPACE",
    "EXACT_ACROSS_SIZES", "VALIDATED_COMMENSURABILITY_PATTERN", "PARTIALLY_CONSISTENT",
    "ESTABLISHED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE",
    "APPLICABLE", "EXECUTED", "NOT_EXECUTED", "ATTEMPTED", "SUFFICIENT",
    "INSUFFICIENT", "NOT_REQUIRED", "EVALUATED", "NOT_REQUESTED",
    "UNSTABLE", "VALIDATED", "INCOMPLETE", "INCONCLUSIVE", "ALIGNED",
    "SELECTED", "UNIQUELY_IDENTIFIED", "LABEL_AMBIGUOUS", "UNIDENTIFIED",
  ]
  for start in 1:7:length(status_codes)
    batch = status_codes[start:min(start + 6, end)]
    summary = compact_summary(limitations = ["Result: $(code)" for code in batch])
    markdown = SummaryRendererForTest.render_numerical_summary(summary).markdown
    for code in status_codes
      @test !occursin(Regex("\\b$(code)\\b"), markdown)
    end
  end

  producer_limitations = compact_summary(limitations = [
    "multiple surviving S branches are retained without selection",
    "multiple surviving T candidates are retained without selection",
    "a cross-size T comparison lacks a common canonical anyon labeling",
    "cross-size comparison requires at least two sizes in one shape family",
    "shape families are compared separately",
    "leave-one-out status UNSTABLE",
    "future internal status SOME_NEW_STATUS",
    "validated width_to_gap_ratio finite-size analysis is unavailable",
  ])
  producer_markdown = SummaryRendererForTest.render_numerical_summary(
    producer_limitations,
  ).markdown
  for sentence in (
    "Several possible S matrices remain, so no single matrix was chosen.",
    "Several possible T matrices remain, so no single matrix was chosen.",
    "The state labels could not be matched across sizes, so the T matrices were not compared.",
    "At least two systems with the same shape are needed to compare changes with size.",
    "The result changed when one size was omitted.",
    "A validated splitting-to-gap trend was not available.",
  )
    @test occursin(sentence, producer_markdown)
  end
  @test !occursin("SOME_NEW_STATUS", producer_markdown)
  @test !occursin("Systems with different shapes were compared separately.", producer_markdown)
  @test occurrences(
    "More technical details are available in the JSON file", producer_markdown,
  ) == 1

  acronym_markdown = SummaryRendererForTest.render_numerical_summary(compact_summary(
    limitations = ["FCI calculation results were included", "The DAG was recorded"],
  )).markdown
  @test !occursin("FCI calculation", acronym_markdown)
  @test !occursin("DAG", acronym_markdown)
  @test occurrences(
    "More technical details are available in the JSON file", acronym_markdown,
  ) == 1

  @test SummaryRendererForTest.status_to_text("COMPLETED") == "Finished"
  @test SummaryRendererForTest.status_to_text("COMPLETE") ==
    "All requested results are available"
  @test SummaryRendererForTest.report_status_text("COMPLETE") ==
    "Complete; calculation availability and quality are reported below."
  complete_markdown = SummaryRendererForTest.render_numerical_summary(compact_summary()).markdown
  @test occursin(
    "Report status: Complete; calculation availability and quality are reported below.",
    complete_markdown,
  )
  @test !occursin("All requested results are available", complete_markdown)

  pattern = compact_summary()
  pattern["data"]["ground_state_degeneracy"]["size_dependence"][
    "degeneracy_consistency"
  ] = "VALIDATED_COMMENSURABILITY_PATTERN"
  pattern_markdown = SummaryRendererForTest.render_numerical_summary(pattern).markdown
  @test occursin(
    "ground-state counts follow a confirmed repeating pattern.",
    pattern_markdown,
  )

  partial = compact_summary()
  partial["data"]["ground_state_degeneracy"]["size_dependence"][
    "degeneracy_consistency"
  ] = "PARTIALLY_CONSISTENT"
  partial_markdown = SummaryRendererForTest.render_numerical_summary(partial).markdown
  @test occursin(
    "Some completed sizes have the same ground-state count, but not all sizes agree.",
    partial_markdown,
  )

  separate = compact_summary()
  separate_ground = separate["data"]["ground_state_degeneracy"]["per_size"]
  for (index, metric) in enumerate((9.0, 10.0))
    record = ground_record(8 + index)
    record["size_id"] = "elongated-$(index)"
    record["shape_family_id"] = "elongated"
    record["size_metric_value"] = metric
    record["degeneracy"] = 3
    push!(separate_ground, record)
  end
  separate["data"]["ground_state_degeneracy"]["size_dependence"][
    "degeneracy_consistency"
  ] = "PARTIALLY_CONSISTENT"
  separate_markdown = SummaryRendererForTest.render_numerical_summary(separate).markdown
  @test occursin(
    "The same ground-state count was found at all completed sizes for systems of sizes 3 × 3, 4 × 4, 5 × 5, 6 × 6, 7 × 7, 8 × 8, 9 × 9, 10 × 10: " *
    "2 → 2 → 2 → 2 → 2 → 2 → 2 → 2.",
    separate_markdown,
  )
  @test occursin(
    "The same ground-state count was found at all completed sizes for systems of sizes 11 × 11, 12 × 12: 3 → 3.",
    separate_markdown,
  )
  @test !occursin(
    "Some completed sizes have the same ground-state count, but not all for",
    separate_markdown,
  )

  single_family = compact_summary()
  lone = ground_record(9)
  lone["size_id"] = "elongated-1"
  lone["shape_family_id"] = "elongated"
  push!(single_family["data"]["ground_state_degeneracy"]["per_size"], lone)
  single_markdown = SummaryRendererForTest.render_numerical_summary(single_family).markdown
  @test occursin(
    "The available data did not determine whether the ground-state count is stable for " *
    "systems of sizes 11 × 11. Candidate counts were: 2.",
    single_markdown,
  )

  incomplete_ground = compact_summary()
  incomplete_records = incomplete_ground["data"]["ground_state_degeneracy"]["per_size"]
  incomplete_records[1]["status"] = "INSUFFICIENT_DATA"
  incomplete_ground["data"]["ground_state_degeneracy"]["size_dependence"]["status"] =
    "UNRESOLVED"
  incomplete_ground["data"]["ground_state_degeneracy"]["size_dependence"][
    "degeneracy_consistency"
  ] = "UNRESOLVED"
  incomplete_ground["data"]["ground_state_degeneracy"]["size_dependence"][
    "ratio_trend_status"
  ] = "UNRESOLVED"
  incomplete_markdown = SummaryRendererForTest.render_numerical_summary(
    incomplete_ground,
  ).markdown
  @test occursin(
    "The available data did not determine whether the ground-state count is stable. " *
    "Candidate counts were: 2 → 2 → 2 → 2 → 2 → 2 → 2 → 2.",
    incomplete_markdown,
  )
  @test occursin(
    "The available data did not support a reliable comparison across sizes.",
    incomplete_markdown,
  )
  @test !occursin(
    "The same ground-state count was found at all completed sizes",
    incomplete_markdown,
  )
  unresolved_ground = deepcopy(incomplete_ground)
  unresolved_ground["data"]["ground_state_degeneracy"]["per_size"][1]["status"] =
    "UNRESOLVED"
  unresolved_markdown = SummaryRendererForTest.render_numerical_summary(
    unresolved_ground,
  ).markdown
  @test occursin(
    "Could not be determined, so the ratio was not used",
    unresolved_markdown,
  )
  @test !occursin("The gap was not positive", unresolved_markdown)

  missing_labels = compact_summary()
  missing_label_row = only(
    missing_labels["data"]["modular_data"]["size_dependence"]["shape_families"]
  )["rows"][1]
  missing_label_row["t_status"] = "UNRESOLVED"
  missing_label_row["t_distance"] = nothing
  missing_label_row["status"] = "PARTIAL"
  missing_label_markdown = SummaryRendererForTest.render_numerical_summary(
    missing_labels,
  ).markdown
  @test occursin("Could not match the state labels", missing_label_markdown)
  @test !occursin(
    "Finished, but some requested results are missing",
    last(split(missing_label_markdown, "Largest completed square system")),
  )

  multiplicity = compact_summary()
  displayed_fusion = last(filter(
    record -> !isempty(record["fusion"]["nonzero_rule_sets"]),
    multiplicity["data"]["modular_data"]["per_size"],
  ))
  fusion_rules = only(displayed_fusion["fusion"]["nonzero_rule_sets"])["rules"]
  fusion_rules[2]["outputs"][1]["multiplicity"] = 2
  multiplicity_markdown = SummaryRendererForTest.render_numerical_summary(multiplicity).markdown
  @test occursin("1 × 1 = 2·0 + 1", multiplicity_markdown)
  @test !occursin("1 × 1 = 2 0 + 1", multiplicity_markdown)

  internal_terms = [
    "artifact", "parent artifact", "child artifact", "payload", "receipt", "closure",
    "replay", "source locator", "schema", "schema version", "DAG", "route group",
    "criterion instance", "claim ledger", "artifact ledger", "oracle", "post-seal",
    "smoke gate", "specification_only", "source_sha256", "matrix role", "blind-aligned",
    "conditioned matrix", "canonical label order",
    "parent_artifact", "child_artifact", "source_locator", "schema_version", "route_group",
    "criterion_instance", "claim_ledger", "artifact_ledger", "post_seal", "smoke_gate",
    "matrix_role", "blind_aligned", "conditioned_matrix", "canonical_label_order",
  ]
  for start in 1:7:length(internal_terms)
    batch = internal_terms[start:min(start + 6, end)]
    summary = compact_summary(limitations = ["The $(term) was recorded" for term in batch])
    markdown = lowercase(replace(
      SummaryRendererForTest.render_numerical_summary(summary).markdown,
      "&#95;" => "_",
    ))
    for term in internal_terms
      @test !occursin(lowercase(term), markdown)
    end
  end

  rewritten_internal = SummaryRendererForTest.render_numerical_summary(compact_summary(
    limitations = [
      "source_sha256 did not match",
      "parent_artifact was missing",
      "child_artifact could not be checked",
    ],
  )).markdown
  @test occurrences(
    "More technical details are available in the JSON file", rewritten_internal,
  ) == 1
  @test !occursin("source_sha256", rewritten_internal)
  @test !occursin("parent_artifact", rewritten_internal)
  @test !occursin("child_artifact", rewritten_internal)

  method_notes = SummaryRendererForTest.render_numerical_summary(compact_summary(
    limitations = [
      "shape families are compared separately",
      "T comparison never uses independent row or column phases",
      "matrix entries are not extrapolated to the thermodynamic limit",
      "fusion rules are compared only by canonical ring isomorphism class",
    ],
  )).markdown
  for note in (
    "shape families are compared separately",
    "independent row or column phases",
    "not extrapolated to the thermodynamic limit",
    "canonical ring isomorphism class",
  )
    @test !occursin(note, method_notes)
  end
  @test occursin("- None recorded.", method_notes)
end

@testset "rendering budgets preserve core tables while reducing optional detail" begin
  fields = fieldnames(RendererTypesForTest.RenderingBudget)
  for bad_field in fields
    budget = Dict{String, Any}(String(field) => 1024 for field in fields)
    budget[String(bad_field)] = -1
    @test_throws ErrorException SummaryRendererForTest.render_numerical_summary(
      compact_summary(); budget = budget,
    )
  end

  summary = compact_summary()
  data = summary["data"]
  default_budget = SummaryRendererForTest.DEFAULT_NUMERICAL_SUMMARY_BUDGET
  limitations = SummaryRendererForTest.collect_limitations(summary, data)
  fusion_count = SummaryRendererForTest.fusion_rule_count(data["modular_data"])
  comparison_count = SummaryRendererForTest.modular_comparison_row_count(
    data["modular_data"],
  )
  full = SummaryRendererForTest.summary_markdown(
    summary, data, default_budget, limitations;
    fusion_rule_limit = fusion_count,
    comparison_row_limit = comparison_count,
  )
  matrixless = SummaryRendererForTest.summary_markdown(
    summary, data, default_budget, limitations;
    include_matrix_contents = false,
    fusion_rule_limit = fusion_count,
    comparison_row_limit = comparison_count,
  )
  fusionless = SummaryRendererForTest.summary_markdown(
    summary, data, default_budget, limitations;
    include_matrix_contents = false,
    fusion_rule_limit = 0,
    comparison_row_limit = comparison_count,
  )
  core = SummaryRendererForTest.summary_markdown(
    summary, data, default_budget, limitations;
    include_matrix_contents = false,
    fusion_rule_limit = 0,
    comparison_row_limit = 0,
  )
  @test ncodeunits(full) > ncodeunits(matrixless) > ncodeunits(fusionless) >
    ncodeunits(core)

  matrix_stage = SummaryRendererForTest.render_numerical_summary(
    summary; budget = RendererTypesForTest.RenderingBudget(
      maximum_markdown_bytes = ncodeunits(matrixless),
    ),
  ).markdown
  @test !occursin("S matrix at the largest size with an available matrix", matrix_stage)
  @test !occursin("T matrix at the largest size with an available matrix", matrix_stage)
  @test occursin("1 × 1 = 0 + 1", matrix_stage)
  @test !occursin("additional size comparison rows", matrix_stage)

  fusion_stage = SummaryRendererForTest.render_numerical_summary(
    summary; budget = RendererTypesForTest.RenderingBudget(
      maximum_markdown_bytes = ncodeunits(fusionless),
    ),
  ).markdown
  @test occursin("Additional valid fusion rules are listed in the JSON file.", fusion_stage)
  @test !occursin("- 0 × 1 = 1", fusion_stage)
  @test !occursin("additional size comparison rows", fusion_stage)

  comparison_stage = SummaryRendererForTest.render_numerical_summary(
    summary; budget = RendererTypesForTest.RenderingBudget(
      maximum_markdown_bytes = ncodeunits(core),
    ),
  ).markdown
  @test occursin("Additional valid fusion rules are listed in the JSON file.", comparison_stage)
  @test occursin("additional size comparison rows are listed in the JSON file.", comparison_stage)
  for index in 1:8
    @test occurrences("\\| $(index + 2) × $(index + 2) \\|", comparison_stage) >= 2
  end

  tiny = RendererTypesForTest.RenderingBudget(maximum_markdown_bytes = 1024)
  @test_throws ErrorException SummaryRendererForTest.render_numerical_summary(
    summary; budget = tiny,
  )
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

@testset "method names, physical labels, and fusion failure meaning" begin
  summary = compact_summary()
  summary["numerical_controls"] = Any[Dict(
    "name" => "method_family", "semantic_role" => "lossless_transform",
    "value" => "symmetry_resolved_lanczos",
  )]
  for record in summary["data"]["ground_state_degeneracy"]["per_size"]
    record["shape_family_id"] = "opaque-shape-7fca"
  end
  for record in summary["data"]["modular_data"]["per_size"]
    record["shape_family_id"] = "opaque-shape-7fca"
  end
  # Larger sizes without fusion must not erase an available smaller result.
  for record in summary["data"]["modular_data"]["per_size"][2:end]
    record["fusion"]["status"] = "UNAVAILABLE"
    record["fusion"]["nonzero_rule_sets"] = Any[]
    record["fusion"]["isomorphism_classes"] = Any[]
    record["fusion"]["branch_ids"] = Any[]
  end
  markdown = SummaryRendererForTest.render_numerical_summary(summary).markdown
  @test occursin("Symmetry-resolved Lanczos method", markdown)
  @test !occursin("opaque-shape-7fca", markdown)
  @test occursin("Fusion rules at the largest size with this validated rule set (3 × 3)", markdown)
  @test occursin("Evaluated; no branch passed the fusion checks", markdown)
  @test SummaryRendererForTest.status_to_text("UNRESOLVED"; subject = :fusion) !=
    SummaryRendererForTest.status_to_text("NOT_APPLICABLE"; subject = :fusion)
end

@testset "unclassified tables retain all sizes and branches in presentation" begin
  summary = compact_summary()
  modular = summary["data"]["modular_data"]
  for (index, record) in enumerate(modular["per_size"])
    fusion = record["fusion"]
    fusion["isomorphism_classes"] = String[]
    fusion["branch_ids"] = ["fusion.$(index).first", "fusion.$(index).second"]
    fusion["nonzero_rule_sets"] = [sparse_rule_set(nothing, id) for id in fusion["branch_ids"]]
  end
  representatives, ambiguities = SummaryRendererForTest.fusion_display_data(modular)
  @test length(representatives) == 16
  @test isempty(ambiguities)
  @test all(item.rule_set["isomorphism_class"] === nothing for item in representatives)
  markdown = SummaryRendererForTest.render_numerical_summary(summary).markdown
  for size in 3:10
    @test occursin("At $(size) × $(size), 2 fusion table(s) passed the algebraic checks.", markdown)
  end
  @test occursin("Equivalence under relabeling has not been established", markdown)
  @test occursin("Validated fusion table at size (3 × 3)", markdown)
  @test !occursin("largest size with this validated rule set", markdown)
  # The minimal rendering still counts every omitted table before listing the JSON fallback.
  io = IOBuffer()
  SummaryRendererForTest.render_fusion!(io, modular, 0)
  minimal = String(take!(io))
  @test occurrences("2 fusion table", minimal) == 8
  @test occursin("Additional valid fusion rules are listed in the JSON file.", minimal)
  row = Dict("status" => "UNRESOLVED", "s_status" => "INSUFFICIENT_DATA",
    "t_status" => "INSUFFICIENT_DATA", "fusion_class_status" => "UNRESOLVED")
  @test SummaryRendererForTest.comparison_row_meaning(row) == "Fusion equivalence under relabeling could not be determined"
  @test SummaryRendererForTest.status_to_text("UNRESOLVED"; subject = :fusion_comparison) ==
    "Equivalence under relabeling could not be determined"
end

end # module
