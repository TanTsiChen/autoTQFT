module NumericalSummaryValidationTests

using SHA
using Test
import JSON3

module ValidationHarness
const VALIDATION_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
include(joinpath(VALIDATION_HARNESS_ROOT, "src", "diagnostics", "SourceResolver.jl"))
include(joinpath(VALIDATION_HARNESS_ROOT, "src", "campaign", "SpectrumMetrics.jl"))
include(joinpath(VALIDATION_HARNESS_ROOT, "src", "campaign", "LowEnergyManifoldCandidates.jl"))
include(joinpath(VALIDATION_HARNESS_ROOT, "src", "reporting", "NumericalSummary.jl"))
include(joinpath(VALIDATION_HARNESS_ROOT, "src", "validation", "NumericalSummaryValidation.jl"))
end

const SummaryValidationForTest = ValidationHarness.NumericalSummaryValidation
const SNAPSHOT_SHA = repeat("a", 64)
const FIXTURE_OUTPUT_ROOT = "lattice_numerics/work/summary-validation/ed/test-run/outputs"

function artifact_document(artifact_type, artifact_id, data; status = "COMPLETED")
  return Dict{String, Any}(
    "schema_version" => artifact_type,
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "run_id" => "test-run",
    "producer" => Dict{String, Any}(
      "kind" => "workflow", "component_id" => "fixture", "component_version" => "1",
    ),
    "method" => "ed",
    "implementation" => Dict{String, Any}(
      "implementation_id" => "fixture", "version" => "1",
      "source_sha256" => repeat("f", 64), "registry_status" => "experimental",
    ),
    "environment" => Dict{String, Any}(
      "environment_id" => "diagnostics",
      "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml",
    ),
    "model_snapshot_sha256" => SNAPSHOT_SHA,
    "parent_artifacts" => Any[],
    "numerical_controls" => Any[],
    "status" => status,
    "limitations" => String[],
    "payloads" => Any[],
    "data" => data,
  )
end

function complex_matrix(real_rows, imag_rows = nothing)
  imag_rows === nothing && (imag_rows = [[0.0 for _ in row] for row in real_rows])
  return Dict{String, Any}(
    "real" => [[Float64(value) for value in row] for row in real_rows],
    "imag" => [[Float64(value) for value in row] for row in imag_rows],
  )
end

source_reference(source_id, locator) = Dict{String, Any}(
  "source_id" => source_id, "source_locator" => locator,
)

function ground_document()
  return artifact_document(
    "ground-space-series-v1",
    "ground-series.valid",
    Dict{String, Any}(
      "size_points" => Any[
        Dict{String, Any}(
          "size_id" => "size-1", "ground_space_artifact_id" => "ground.size-1",
          "L1" => 4, "L2" => 4, "N_sites" => 16,
          "size_metric_value" => 4.0, "shape_family_id" => "square",
        ),
        Dict{String, Any}(
          "size_id" => "size-2", "ground_space_artifact_id" => "ground.size-2",
          "L1" => 5, "L2" => 5, "N_sites" => 25,
          "size_metric_value" => 5.0, "shape_family_id" => "square",
        ),
      ],
      "per_size_metrics" => Any[
        Dict{String, Any}(
          "size_id" => "size-1", "candidate_dimension" => 1,
          "multiplet_width" => 0.0, "edge_excitation_gap" => 2.0,
          "multiplet_width_upper" => 0.0, "edge_excitation_gap_lower" => 1.5,
          "width_to_gap_ratio" => 0.0, "width_to_gap_ratio_upper" => 0.0,
          "excluded_state_evidence" => true,
          "sector_coverage_status" => "COMPLETE_FINITE_SPACE",
        ),
        Dict{String, Any}(
          "size_id" => "size-2", "candidate_dimension" => 2,
          "multiplet_width" => 0.2, "edge_excitation_gap" => 2.0,
          "multiplet_width_upper" => 0.3, "edge_excitation_gap_lower" => 1.5,
          "width_to_gap_ratio" => 0.1, "width_to_gap_ratio_upper" => 0.2,
          "excluded_state_evidence" => true,
          "sector_coverage_status" => "COMPLETE_FINITE_SPACE",
        ),
      ],
    ),
  )
end

function modular_s_document(matrix)
  fusion_table = Any[
    Any[Any[1, 0], Any[0, 1]],
    Any[Any[0, 1], Any[1, 0]],
  ]
  fusion_branch = Dict{String, Any}(
    "branch_id" => "fusion.branch.valid",
    "branch_status" => "SURVIVES",
    "evaluated_matrix_role" => "blind_convention_aligned",
    "fusion_ring_isomorphism_class" => "z2-ring",
    "rounded_fusion_table" => fusion_table,
    "finite_size_quality_grade" => Dict{String, Any}(
      "evaluated_metrics" => Any[
        Dict{String, Any}(
          "metric_id" => "modular_s.verlinde_integer_error",
          "status" => "PASS", "observed" => 0.0,
        ),
      ],
    ),
  )
  return artifact_document(
    "modular-s-v2",
    "modular-s.valid",
    Dict{String, Any}(
      "matrix_records" => Dict{String, Any}(
        "blind_convention_aligned" => Dict{String, Any}("matrix" => matrix),
      ),
      "verlinde_branches" => Any[fusion_branch],
    ),
  )
end

function modular_t_document(matrix)
  return artifact_document(
    "modular-t-v1",
    "modular-t.valid",
    Dict{String, Any}(
      "outcome" => "UNIQUELY_IDENTIFIED",
      "admissible_candidates" => Any[Dict{String, Any}(
        "candidate_id" => "t.candidate.valid",
        "matrix" => matrix,
        "vacuum_label_status" => "IDENTIFIED",
      )],
      "common_phase_status" => "IDENTIFIED",
    ),
  )
end

function modular_series_document()
  return artifact_document(
    "modular-data-series-v1",
    "modular-series.valid",
    Dict{String, Any}(
      "size_dependence" => Any[Dict{String, Any}(
        "shape_family_id" => "square",
        "reference_size_id" => "size-2",
        "rows" => Any[],
        "status" => "INSUFFICIENT_DATA",
      )],
    ),
  )
end

function validation_document()
  return artifact_document(
    "validation-report-v1",
    "validation.valid",
    Dict{String, Any}(
      "outcome" => "PASS",
      "checks" => Any[Dict{String, Any}(
        "check_id" => "direct-parent-integrity", "status" => "PASS",
      )],
      "cross_file_checks_passed" => true,
    );
    status = "PASS",
  )
end

function write_document(root, document; relative_path = nothing)
  path = relative_path === nothing ?
    "$(FIXTURE_OUTPUT_ROOT)/$(document["artifact_id"]).json" : String(relative_path)
  absolute_path = joinpath(root, split(path, '/')...)
  mkpath(dirname(absolute_path))
  open(absolute_path, "w") do io
    JSON3.write(io, document)
    write(io, '\n')
  end
  return Dict{String, Any}(
    "artifact_type" => String(document["artifact_type"]),
    "artifact_id" => String(document["artifact_id"]),
    "path" => path,
    "sha256" => bytes2hex(sha256(read(absolute_path))),
  )
end

function matrix_projection(source_id, locator, matrix; id_key, id_value)
  return Dict{String, Any}(
    "status" => "AVAILABLE",
    "quality_status" => "PASS",
    id_key => [id_value],
    "representative_matrix" => deepcopy(matrix),
    "matrix_refs" => Any[source_reference(source_id, locator)],
  )
end

function fusion_projection(source_id)
  rules = Any[
    Dict{String, Any}(
      "left_object" => 0, "right_object" => 0,
      "outputs" => Any[Dict{String, Any}("object" => 0, "multiplicity" => 1)],
    ),
    Dict{String, Any}(
      "left_object" => 0, "right_object" => 1,
      "outputs" => Any[Dict{String, Any}("object" => 1, "multiplicity" => 1)],
    ),
    Dict{String, Any}(
      "left_object" => 1, "right_object" => 0,
      "outputs" => Any[Dict{String, Any}("object" => 1, "multiplicity" => 1)],
    ),
    Dict{String, Any}(
      "left_object" => 1, "right_object" => 1,
      "outputs" => Any[Dict{String, Any}("object" => 0, "multiplicity" => 1)],
    ),
  ]
  return Dict{String, Any}(
    "status" => "AVAILABLE",
    "quality_status" => "PASS",
    "branch_ids" => ["fusion.branch.valid"],
    "isomorphism_classes" => ["z2-ring"],
    "nonzero_rule_sets" => Any[Dict{String, Any}(
      "isomorphism_class" => "z2-ring",
      "branch_id" => "fusion.branch.valid",
      "rules" => rules,
    )],
    "table_refs" => Any[source_reference(
      source_id, "/data/verlinde_branches/0/rounded_fusion_table",
    )],
  )
end

function unavailable_fusion_projection()
  return Dict{String, Any}(
    "status" => "INSUFFICIENT_DATA",
    "quality_status" => nothing,
    "branch_ids" => String[],
    "isomorphism_classes" => String[],
    "nonzero_rule_sets" => Any[],
    "table_refs" => Any[],
  )
end

function modular_record(size_id, size_metric_value, n_sites, matrix; fusion = false)
  return Dict{String, Any}(
    "size_id" => size_id,
    "shape_family_id" => "square",
    "size_metric_value" => size_metric_value,
    "N_sites" => n_sites,
    "s" => matrix_projection(
      "modular-s.valid", "/data/matrix_records/blind_convention_aligned/matrix",
      matrix; id_key = "branch_ids", id_value = "s.branch.valid",
    ),
    "t" => matrix_projection(
      "modular-t.valid", "/data/admissible_candidates/0/matrix",
      matrix; id_key = "candidate_ids", id_value = "t.candidate.valid",
    ),
    "fusion" => fusion ? fusion_projection("modular-s.valid") :
      unavailable_fusion_projection(),
  )
end

function build_fixture(root)
  matrix = complex_matrix([[1.0, 0.0], [0.0, -1.0]])
  documents = Dict{String, Any}(
    "ground-series.valid" => ground_document(),
    "modular-s.valid" => modular_s_document(matrix),
    "modular-t.valid" => modular_t_document(matrix),
    "modular-series.valid" => modular_series_document(),
    "validation.valid" => validation_document(),
  )
  parents = Any[]
  sources = Dict{String, Any}()
  for source_id in sort!(collect(keys(documents)))
    parent = write_document(root, documents[source_id])
    push!(parents, parent)
    sources[source_id] = deepcopy(parent)
  end

  ground_records = Any[
    Dict{String, Any}(
      "size_id" => "size-1", "L1" => 4, "L2" => 4, "N_sites" => 16,
      "size_metric_value" => 4.0, "shape_family_id" => "square",
      "degeneracy" => 1, "splitting_to_gap_ratio" => nothing,
      "status" => "NOT_APPLICABLE", "source_id" => "ground-series.valid",
      "source_locator" => "/data/per_size_metrics/0",
    ),
    Dict{String, Any}(
      "size_id" => "size-2", "L1" => 5, "L2" => 5, "N_sites" => 25,
      "size_metric_value" => 5.0, "shape_family_id" => "square",
      "degeneracy" => 2, "splitting_to_gap_ratio" => 0.1,
      "splitting_to_gap_ratio_upper" => 0.2,
      "status" => "REPORTED", "source_id" => "ground-series.valid",
      "source_locator" => "/data/per_size_metrics/1",
    ),
  ]
  alignment = Dict{String, Any}(
    "shape_family_id" => "square",
    "reference_size_id" => "size-2",
    "size_id" => "size-1",
    "size_candidate_id" => "t.candidate.size-1",
    "reference_candidate_id" => "t.candidate.size-2",
    "size_permutation" => [2, 1],
    "reference_permutation" => [1, 2],
    "canonical_label_order" => ["vacuum", "anyon-a"],
    "comparison_mode" => "PROJECTIVE",
    "common_phase_treatment" => "ONE_GLOBAL_UNIT_PHASE_REMOVED",
    "applied_global_phase" => Dict{String, Any}("real" => 0.0, "imag" => 1.0),
    "phase_minimizer_status" => "UNIQUE",
    "normalized_frobenius_distance" => 0.0,
    "status" => "COMPARED",
  )
  modular = Dict{String, Any}(
    "status" => "COMPLETE",
    "joint_st_compatibility" => "AVAILABLE",
    "representative_sizes" => Any[Dict{String, Any}(
      "shape_family_id" => "square", "size_id" => "size-2",
    )],
    "per_size" => Any[
      modular_record("size-1", 4.0, 16, matrix),
      modular_record("size-2", 5.0, 25, matrix; fusion = true),
    ],
    "size_dependence" => Dict{String, Any}(
      "status" => "AVAILABLE",
      "outcome" => "PARTIAL",
      "size_metric" => "shortest_noncontractible_cycle",
      "shape_family_handling" => "SEPARATE",
      "shape_families" => Any[Dict{String, Any}(
        "shape_family_id" => "square",
        "reference_size_id" => "size-2",
        "rows" => Any[Dict{String, Any}(
          "size_id" => "size-1",
          "s_status" => "COMPARED", "s_distance" => 0.0,
          "t_status" => "COMPARED", "t_distance" => 0.0,
          "t_alignment" => alignment,
          "fusion_class_status" => "INSUFFICIENT_DATA",
          "common_fusion_classes" => String[],
          "status" => "PARTIAL",
        )],
        "status" => "PARTIAL",
      )],
      "limitations" => String[],
      "source_ref" => source_reference(
        "modular-series.valid", "/data/size_dependence",
      ),
    ),
  )
  summary = artifact_document(
    "numerical-validation-summary-v1",
    "summary.validation-lightweight",
    Dict{String, Any}(
      "summary_id" => "summary.validation-lightweight",
      "model_id" => "model.test",
      "run_or_campaign_ids" => ["test-run"],
      "system_sizes" => ["size-1", "size-2"],
      "generation_status" => "COMPLETE",
      "sources" => sources,
      "ground_state_degeneracy" => Dict{String, Any}(
        "status" => "COMPLETE",
        "per_size" => ground_records,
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
          "source_refs" => Any[source_reference("ground-series.valid", "/data")],
        ),
      ),
      "modular_data" => modular,
      "source_selection_policy" => Dict{String, Any}(
        "policy_id" => "numerical_validation_summary_source_policy_v1",
        "policy_version" => "1",
        "benchmark_oracle_used" => false,
        "validation_gate" => Dict{String, Any}(
          "status" => "AVAILABLE", "outcome" => "PASS",
          "cross_file_checks_passed" => true,
          "source" => source_reference("validation.valid", "/data"),
        ),
      ),
    ),
  )
  summary["parent_artifacts"] = parents
  summary["numerical_controls"] = Any[
    Dict{String, Any}(
      "name" => "summary_ratio_replay_relative_tolerance",
      "semantic_role" => "lossless_transform", "value" => 1.0e-12,
      "source" => "numerical_validation_summary_source_policy_v1",
    ),
    Dict{String, Any}(
      "name" => "summary_ratio_replay_absolute_tolerance",
      "semantic_role" => "lossless_transform", "value" => 1.0e-14,
      "source" => "numerical_validation_summary_source_policy_v1",
    ),
  ]
  return summary, documents
end

function source_parent(summary, source_id)
  matches = filter(
    parent -> String(parent["artifact_id"]) == source_id,
    summary["parent_artifacts"],
  )
  length(matches) == 1 || error("Fixture requires exactly one parent $(source_id).")
  return only(matches)
end

function rewrite_parent!(root, summary, source_id, document)
  parent = source_parent(summary, source_id)
  path = String(parent["path"])
  replacement = write_document(root, document; relative_path = path)
  parent["sha256"] = replacement["sha256"]
  summary["data"]["sources"][source_id]["sha256"] = replacement["sha256"]
  return document
end

function set_identity_field!(summary, source_id, field, value)
  source_parent(summary, source_id)[field] = value
  summary["data"]["sources"][source_id][field] = value
  return summary
end

function with_fixture(action)
  mktempdir() do root
    summary, documents = build_fixture(root)
    action(root, summary, documents)
  end
end

validate(summary, root) = SummaryValidationForTest.validate_numerical_summary_closure(
  summary; repository_root = root,
)

function expect_invalid(mutate)
  with_fixture() do root, summary, documents
    mutate(root, summary, documents)
    @test_throws ErrorException validate(summary, root)
  end
end

@testset "lightweight validation accepts direct parents and compact sources" begin
  with_fixture() do root, summary, documents
    @test validate(summary, root)
    @test length(summary["data"]["sources"]) == length(summary["parent_artifacts"])

    ground = documents["ground-series.valid"]
    ground["data"]["unprojected_diagnostic"] = Dict("detail" => "retained upstream")
    rewrite_parent!(root, summary, "ground-series.valid", ground)
    @test validate(summary, root)
  end
end

@testset "direct-parent identity, path, hash, snapshot, and firewall checks" begin
  expect_invalid() do root, summary, _
    parent = source_parent(summary, "ground-series.valid")
    absolute_path = joinpath(root, split(String(parent["path"]), '/')...)
    open(absolute_path, "a") do io
      write(io, ' ')
    end
  end

  expect_invalid() do _, summary, _
    set_identity_field!(
      summary, "ground-series.valid", "path",
      join(["lattice_numerics", "..", "escape.json"], "/"),
    )
  end

  expect_invalid() do root, summary, documents
    ground = documents["ground-series.valid"]
    ground["model_snapshot_sha256"] = repeat("b", 64)
    rewrite_parent!(root, summary, "ground-series.valid", ground)
  end

  expect_invalid() do _, summary, _
    set_identity_field!(
      summary, "ground-series.valid", "path",
      "$(FIXTURE_OUTPUT_ROOT)/benchmarks/ground-series.valid.json",
    )
  end

  expect_invalid() do _, summary, _
    summary["data"]["sources"]["ground-series.valid"]["artifact_id"] = "wrong.id"
  end

  expect_invalid() do _, summary, _
    set_identity_field!(summary, "ground-series.valid", "artifact_type", "unknown-v1")
  end
end

@testset "finite ground values and compact ratio replay" begin
  with_fixture() do root, summary, _
    @test validate(summary, root)
    q1 = summary["data"]["ground_state_degeneracy"]["per_size"][1]
    @test q1["splitting_to_gap_ratio"] === nothing
    @test q1["status"] == "NOT_APPLICABLE"
  end

  expect_invalid() do _, summary, _
    q1 = summary["data"]["ground_state_degeneracy"]["per_size"][1]
    q1["splitting_to_gap_ratio"] = 0.0
    q1["status"] = "REPORTED"
  end

  expect_invalid() do _, summary, _
    summary["data"]["ground_state_degeneracy"]["per_size"][2][
      "splitting_to_gap_ratio"
    ] = 0.11
  end

  expect_invalid() do _, summary, _
    summary["data"]["ground_state_degeneracy"]["per_size"][2]["status"] =
      "INSUFFICIENT_DATA"
  end

  with_fixture() do root, summary, _
    projection = summary["data"]["ground_state_degeneracy"]
    record = projection["per_size"][2]
    record["splitting_to_gap_ratio"] = nothing
    delete!(record, "splitting_to_gap_ratio_upper")
    record["status"] = "INSUFFICIENT_DATA"
    @test_throws ErrorException validate(summary, root)

    projection["status"] = "PARTIAL"
    summary["data"]["generation_status"] = "PARTIAL"
    projection["size_dependence"]["degeneracy_consistency"] = "UNRESOLVED"
    projection["size_dependence"]["ratio_trend_status"] = "INSUFFICIENT_DATA"
    @test validate(summary, root)
  end

  with_fixture() do root, summary, documents
    ground = documents["ground-series.valid"]
    metric = ground["data"]["per_size_metrics"][2]
    delete!(metric, "width_to_gap_ratio")
    rewrite_parent!(root, summary, "ground-series.valid", ground)
    @test validate(summary, root)

    metric["multiplet_width"] = 0.22
    rewrite_parent!(root, summary, "ground-series.valid", ground)
    @test_throws ErrorException validate(summary, root)
  end

  expect_invalid() do _, summary, _
    summary["data"]["ground_state_degeneracy"]["per_size"][2][
      "splitting_to_gap_ratio"
    ] = NaN
  end
end

@testset "ground sector coverage and excluded-state evidence replay" begin
  with_fixture() do root, summary, documents
    ground = documents["ground-series.valid"]
    ground["data"]["per_size_metrics"][2]["sector_coverage_status"] =
      "LOW_ENERGY_COVERED"
    rewrite_parent!(root, summary, "ground-series.valid", ground)
    @test validate(summary, root)
  end

  for (coverage, expected_status) in (
    "INCOMPLETE" => "INSUFFICIENT_DATA", "UNRESOLVED" => "UNRESOLVED",
  )
    with_fixture() do root, summary, documents
      ground = documents["ground-series.valid"]
      ground["data"]["per_size_metrics"][2]["sector_coverage_status"] = coverage
      projection = summary["data"]["ground_state_degeneracy"]
      record = projection["per_size"][2]
      record["status"] = expected_status
      record["splitting_to_gap_ratio"] = nothing
      delete!(record, "splitting_to_gap_ratio_upper")
      projection["status"] = "PARTIAL"
      summary["data"]["generation_status"] = "PARTIAL"
      projection["size_dependence"]["degeneracy_consistency"] = "UNRESOLVED"
      projection["size_dependence"]["ratio_trend_status"] = "INSUFFICIENT_DATA"
      rewrite_parent!(root, summary, "ground-series.valid", ground)
      @test validate(summary, root)

      record["status"] = coverage == "INCOMPLETE" ? "UNRESOLVED" : "INSUFFICIENT_DATA"
      @test_throws ErrorException validate(summary, root)
    end
  end

  with_fixture() do root, summary, documents
    ground = documents["ground-series.valid"]
    metric = ground["data"]["per_size_metrics"][1]
    metric["sector_coverage_status"] = "LOW_ENERGY_COVERED"
    metric["excluded_state_evidence"] = false
    projection = summary["data"]["ground_state_degeneracy"]
    q1 = projection["per_size"][1]
    q1["status"] = "INSUFFICIENT_DATA"
    projection["status"] = "PARTIAL"
    summary["data"]["generation_status"] = "PARTIAL"
    projection["size_dependence"]["degeneracy_consistency"] = "UNRESOLVED"
    projection["size_dependence"]["ratio_trend_status"] = "INSUFFICIENT_DATA"
    rewrite_parent!(root, summary, "ground-series.valid", ground)
    @test validate(summary, root)

    q1["status"] = "NOT_APPLICABLE"
    @test_throws ErrorException validate(summary, root)
  end
end

@testset "displayed S and T matrices are source-backed square finite matrices" begin
  expect_invalid() do _, summary, _
    s_matrix = summary["data"]["modular_data"]["per_size"][1]["s"][
      "representative_matrix"
    ]
    push!(s_matrix["real"][1], 0.0)
    push!(s_matrix["imag"][1], 0.0)
  end

  expect_invalid() do _, summary, _
    summary["data"]["modular_data"]["per_size"][2]["t"][
      "representative_matrix"
    ]["imag"][2][2] = Inf
  end

  expect_invalid() do _, summary, _
    summary["data"]["modular_data"]["per_size"][2]["s"][
      "representative_matrix"
    ]["real"][1][1] = 0.5
  end
end

@testset "fusion display requires a surviving blind source branch" begin
  expect_invalid() do root, summary, documents
    branch = documents["modular-s.valid"]["data"]["verlinde_branches"][1]
    branch["branch_status"] = "REJECTED"
    rewrite_parent!(root, summary, "modular-s.valid", documents["modular-s.valid"])
  end

  expect_invalid() do root, summary, documents
    branch = documents["modular-s.valid"]["data"]["verlinde_branches"][1]
    branch["evaluated_matrix_role"] = "raw"
    rewrite_parent!(root, summary, "modular-s.valid", documents["modular-s.valid"])
  end

  expect_invalid() do root, summary, documents
    metric = documents["modular-s.valid"]["data"]["verlinde_branches"][1][
      "finite_size_quality_grade"
    ]["evaluated_metrics"][1]
    metric["status"] = "FAIL"
    rewrite_parent!(root, summary, "modular-s.valid", documents["modular-s.valid"])
  end

  expect_invalid() do _, summary, _
    rule_set = only(summary["data"]["modular_data"]["per_size"][2]["fusion"][
      "nonzero_rule_sets"
    ])
    rule_set["rules"][1]["outputs"][1]["multiplicity"] = 2
  end
end

@testset "sparse fusion rules retain the exact complete canonical source projection" begin
  for independent in (false, true), classified in (false, true)
    with_fixture() do root, summary, documents
      section = summary["data"]["modular_data"]["per_size"][2]["fusion"]
      rule_set = only(section["nonzero_rule_sets"])
      branch = deepcopy(documents["modular-s.valid"]["data"]["verlinde_branches"][1])
      class_id = classified ? "anonymous-two-output-ring" : nothing
      branch["fusion_ring_isomorphism_class"] = class_id
      branch["rounded_fusion_table"][2][2] = Any[1, 2]
      rule_set["isomorphism_class"] = class_id
      section["isomorphism_classes"] = classified ? [class_id] : String[]
      rule_set["rules"][4]["outputs"] = Any[
        Dict{String, Any}("object" => 0, "multiplicity" => 1),
        Dict{String, Any}("object" => 1, "multiplicity" => 2),
      ]
      if independent
        branch["status"] = "PASS"
        for key in ("identity_status", "commutativity_status", "associativity_status", "conjugation_status")
          branch[key] = "PASS"
        end
        document = artifact_document("fusion-rules-v1", "fusion.independent", Dict{String, Any}(
          "outcome" => "AVAILABLE", "branches" => Any[branch],
        ))
        parent = write_document(root, document)
        push!(summary["parent_artifacts"], parent)
        summary["data"]["sources"]["fusion.independent"] = deepcopy(parent)
        section["table_refs"] = Any[source_reference(
          "fusion.independent", "/data/branches/0/rounded_fusion_table",
        )]
      else
        documents["modular-s.valid"]["data"]["verlinde_branches"][1] = branch
        rewrite_parent!(root, summary, "modular-s.valid", documents["modular-s.valid"])
      end
      @test validate(summary, root)
      roundtrip = JSON3.read(JSON3.write(summary), Dict{String, Any})
      @test validate(roundtrip, root)
      mutations = [
        rules -> pop!(rules),
        rules -> empty!(rules),
        rules -> push!(rules, deepcopy(first(rules))),
        rules -> reverse!(rules),
        rules -> pop!(rules[end]["outputs"]),
        rules -> empty!(rules[end]["outputs"]),
        rules -> push!(rules[end]["outputs"], deepcopy(first(rules[end]["outputs"]))),
        rules -> reverse!(rules[end]["outputs"]),
        rules -> (rules[end]["outputs"][2]["multiplicity"] = 1),
        rules -> push!(rules[1]["outputs"], Dict("object" => 1, "multiplicity" => 0)),
        rules -> (rules[1]["left_object"] = 0.0),
        rules -> (rules[1]["outputs"][1]["multiplicity"] = true),
      ]
      for mutate in mutations
        changed = deepcopy(summary)
        changed_rules = only(changed["data"]["modular_data"]["per_size"][2]["fusion"]["nonzero_rule_sets"])["rules"]
        mutate(changed_rules)
        @test_throws ErrorException validate(changed, root)
      end
    end
  end
end

@testset "projective T comparison removes one unit global phase only" begin
  with_fixture() do root, summary, _
    alignment = only(summary["data"]["modular_data"]["size_dependence"][
      "shape_families"
    ])["rows"][1]["t_alignment"]
    @test alignment["size_permutation"] != alignment["reference_permutation"]
    @test validate(summary, root)
  end

  expect_invalid() do _, summary, _
    alignment = only(summary["data"]["modular_data"]["size_dependence"][
      "shape_families"
    ])["rows"][1]["t_alignment"]
    alignment["common_phase_treatment"] = "INDEPENDENT_ROW_COLUMN_PHASES"
  end

  expect_invalid() do _, summary, _
    alignment = only(summary["data"]["modular_data"]["size_dependence"][
      "shape_families"
    ])["rows"][1]["t_alignment"]
    alignment["row_phases"] = [1.0, 1.0]
  end

  expect_invalid() do _, summary, _
    alignment = only(summary["data"]["modular_data"]["size_dependence"][
      "shape_families"
    ])["rows"][1]["t_alignment"]
    alignment["applied_global_phase"] = Dict{String, Any}("real" => 2.0, "imag" => 0.0)
  end
end

@testset "all displayed and comparison sizes are declared" begin
  expect_invalid() do _, summary, _
    summary["data"]["system_sizes"] = ["size-2"]
  end

  expect_invalid() do _, summary, _
    only(summary["data"]["modular_data"]["representative_sizes"])["size_id"] =
      "size-3"
  end

  expect_invalid() do _, summary, _
    only(summary["data"]["modular_data"]["size_dependence"]["shape_families"])[
      "rows"
    ][1]["size_id"] = "size-3"
  end

  expect_invalid() do _, summary, _
    alignment = only(summary["data"]["modular_data"]["size_dependence"][
      "shape_families"
    ])["rows"][1]["t_alignment"]
    alignment["size_id"] = "size-2"
  end

  expect_invalid() do _, summary, _
    alignment = only(summary["data"]["modular_data"]["size_dependence"][
      "shape_families"
    ])["rows"][1]["t_alignment"]
    alignment["reference_size_id"] = "size-3"
  end
end

@testset "source inventory and aggregate state cannot hide omitted evidence" begin
  expect_invalid() do _, summary, _
    delete!(summary["data"]["sources"], "ground-series.valid")
  end
  expect_invalid() do _, summary, _
    source = pop!(summary["data"]["sources"], "validation.valid")
    summary["data"]["sources"]["renamed-source"] = source
  end
  expect_invalid() do _, summary, _
    summary["data"]["generation_status"] = "PARTIAL"
  end
  for key in ("status", "outcome", "cross_file_checks_passed")
    expect_invalid() do _, summary, _
      summary["data"]["source_selection_policy"]["validation_gate"][key] = key == "cross_file_checks_passed" ? false : "UNRESOLVED"
    end
  end
end

end
