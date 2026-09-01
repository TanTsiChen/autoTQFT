module NumericalSummaryValidationTests

using SHA
using Test
import JSON3

const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))

module ValidationHarness
const VALIDATION_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
include(joinpath(VALIDATION_HARNESS_ROOT, "src", "diagnostics", "SourceResolver.jl"))
include(joinpath(VALIDATION_HARNESS_ROOT, "src", "reporting", "NumericalSummary.jl"))
include(joinpath(VALIDATION_HARNESS_ROOT, "src", "validation", "NumericalSummaryValidation.jl"))
end

const SummaryAssemblerForValidationTest = ValidationHarness.NumericalSummary
const SummaryValidationForTest = ValidationHarness.NumericalSummaryValidation
const VALIDATION_SNAPSHOT_SHA = repeat("a", 64)
const NESTED_PARENT_SHA = repeat("e", 64)
const VALIDATION_OUTPUT_ROOT = "lattice_numerics/work/summary-validation/ed/test-run/outputs"

function validation_artifact(artifact_type, artifact_id, data; parents = Any[], status = "COMPLETED")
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
    "model_snapshot_sha256" => VALIDATION_SNAPSHOT_SHA,
    "parent_artifacts" => parents,
    "numerical_controls" => Any[],
    "status" => status,
    "limitations" => String[],
    "payloads" => Any[],
    "data" => data,
  )
end

function validation_parent(artifact_type, artifact_id)
  return Dict{String, Any}(
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "path" => "$(VALIDATION_OUTPUT_ROOT)/$(artifact_id).json",
    "sha256" => NESTED_PARENT_SHA,
  )
end

function complex_matrix(real_rows, imag_rows = nothing)
  imag_rows === nothing && (imag_rows = [[0.0 for _ in row] for row in real_rows])
  return Dict{String, Any}(
    "real" => [[Float64(value) for value in row] for row in real_rows],
    "imag" => [[Float64(value) for value in row] for row in imag_rows],
  )
end

function ground_series_fixture()
  points = Any[
    Dict{String, Any}(
      "size_id" => "size-1", "ground_space_artifact_id" => "ground.size-1",
      "L1" => 4, "L2" => 4, "N_sites" => 16, "size_metric_value" => 4.0,
      "shape_family_id" => "square",
    ),
    Dict{String, Any}(
      "size_id" => "size-2", "ground_space_artifact_id" => "ground.size-2",
      "L1" => 5, "L2" => 5, "N_sites" => 25, "size_metric_value" => 5.0,
      "shape_family_id" => "square",
    ),
  ]
  metrics = Any[
    Dict{String, Any}(
      "size_id" => "size-1", "candidate_dimension" => 1,
      "multiplet_width" => 0.0, "edge_excitation_gap" => 2.0,
      "multiplet_width_upper" => 0.0, "edge_excitation_gap_lower" => 1.5,
      "width_to_gap_ratio" => 0.0, "width_to_gap_ratio_upper" => 0.0,
      "excluded_state_evidence" => true,
    ),
    Dict{String, Any}(
      "size_id" => "size-2", "candidate_dimension" => 2,
      "multiplet_width" => 0.2, "edge_excitation_gap" => 2.0,
      "multiplet_width_upper" => 0.3, "edge_excitation_gap_lower" => 1.5,
      "width_to_gap_ratio" => 0.1, "width_to_gap_ratio_upper" => 0.2,
      "excluded_state_evidence" => true,
    ),
  ]
  return validation_artifact(
    "ground-space-series-v1", "ground-series.test",
    Dict{String, Any}(
      "size_points" => points,
      "per_size_metrics" => metrics,
      "dimension_consistency" => "EXACT_ACROSS_SIZES",
      "outcome" => "STABLE",
      "evidence_grade" => "WEAK",
    ),
  )
end

function modular_s_fixture()
  ground_parent = validation_parent("ground-space-v1", "ground.size-2")
  matrix = complex_matrix([[1.0, 0.0], [0.0, -1.0]])
  quality = Dict{String, Any}(
    "matrix_role" => "blind_convention_aligned",
    "status" => "PASS",
    "unitarity_residual" => 0.0,
  )
  grade = Dict{String, Any}(
    "evaluated_metrics" => Any[
      Dict{String, Any}(
        "metric_id" => "modular_s.verlinde_integer_error", "status" => "PASS",
        "observed" => 0.0, "threshold" => 1.0e-8, "operator" => "LE",
      ),
      Dict{String, Any}(
        "metric_id" => "modular_s.verlinde_imaginary_residual", "status" => "PASS",
        "observed" => 0.0, "threshold" => 1.0e-8, "operator" => "LE",
      ),
      Dict{String, Any}(
        "metric_id" => "modular_s.verlinde_negative_leakage", "status" => "PASS",
        "observed" => 0.0, "threshold" => 1.0e-8, "operator" => "LE",
      ),
    ],
  )
  fusion_branch = Dict{String, Any}(
    "branch_id" => "fusion-branch-1",
    "branch_status" => "SURVIVES",
    "evaluated_matrix_role" => "blind_convention_aligned",
    "vacuum_index" => 0,
    "identity_object" => 0,
    "rounded_fusion_table" => Any[
      Any[Any[1, 0], Any[0, 1]],
      Any[Any[0, 1], Any[1, 0]],
    ],
    "conjugation_map" => [0, 1],
    "fusion_ring_isomorphism_class" => "z2-ring",
    "finite_size_quality_grade" => grade,
    "denominator_minimum" => 0.5,
    "denominator_safety_threshold" => 1.0e-8,
    "nearest_integer_error" => 0.0,
    "imaginary_residual" => 0.0,
    "negative_leakage" => 0.0,
    "associativity_status" => "PASS",
    "commutativity_status" => "PASS",
    "conjugation_consistency_status" => "PASS",
  )
  return validation_artifact(
    "modular-s-v2", "modular-s.size-2",
    Dict{String, Any}(
      "branch_pair" => Dict{String, Any}(
        "branch_pair_id" => "branch-pair-1",
        "pairing_status" => "BLIND_VALID",
        "common_ground_space" => deepcopy(ground_parent),
      ),
      "matrix_records" => Dict{String, Any}(
        "blind_convention_aligned" => Dict{String, Any}(
          "matrix" => matrix, "transformation_replay_status" => "PASS",
        ),
      ),
      "blind_alignment_receipt" => Dict{String, Any}(
        "status" => "UNIQUE", "alignment_replay_status" => "PASS",
      ),
      "quality_evaluations" => Any[quality],
      "quality_status" => "PASS",
      "verlinde_branches" => Any[fusion_branch],
    );
    parents = Any[ground_parent],
  )
end

function modular_t_fixture()
  ground_parent = validation_parent("ground-space-v1", "ground.size-2")
  return validation_artifact(
    "modular-t-v1", "modular-t.size-2",
    Dict{String, Any}(
      "outcome" => "AMBIGUOUS",
      "admissible_candidates" => Any[
        Dict{String, Any}(
          "candidate_id" => "t-candidate-a",
          "matrix" => complex_matrix([[1.0, 0.0], [0.0, 0.0]], [[0.0, 0.0], [0.0, 1.0]]),
          "vacuum_label_status" => "IDENTIFIED",
        ),
        Dict{String, Any}(
          "candidate_id" => "t-candidate-b",
          "matrix" => complex_matrix([[1.0, 0.0], [0.0, -1.0]]),
          "vacuum_label_status" => "LABEL_AMBIGUOUS",
        ),
      ],
      "common_phase_status" => "UNIDENTIFIED",
    );
    parents = Any[ground_parent],
    status = "AMBIGUOUS",
  )
end

function modular_series_fixture(; parents = Any[], modality = :s)
  modality in (:s, :t) || error("Unsupported fixture modality.")
  s_enabled = modality == :s
  t_enabled = modality == :t
  return validation_artifact(
    "modular-data-series-v1", "modular-series.test",
    Dict{String, Any}(
      "per_size_records" => Any[Dict{String, Any}(
        "size_id" => "size-2",
        "shape_family_id" => "square",
        "size_metric_value" => 5.0,
        "N_sites" => 25,
        "s_status" => s_enabled ? "AVAILABLE" : "INSUFFICIENT_DATA",
        "s_matrix_roles" => s_enabled ? ["blind_convention_aligned"] : String[],
        "s_record_ids" => s_enabled ? ["branch-pair-1"] : String[],
        "t_status" => t_enabled ? "AMBIGUOUS" : "INSUFFICIENT_DATA",
        "t_candidate_ids" => t_enabled ? ["t-candidate-a", "t-candidate-b"] : String[],
        "t_candidate_records" => t_enabled ? Any[
          Dict{String, Any}(
            "candidate_id" => "t-candidate-a",
            "shared_anyon_permutation" => [1, 2],
            "comparison_mode" => "PROJECTIVE",
            "alignment_contract" => "shared_anyon_labeling_v1",
            "alignment_receipt_id" => "alignment.t-candidate-a",
          ),
          Dict{String, Any}(
            "candidate_id" => "t-candidate-b",
            "shared_anyon_permutation" => [1, 2],
            "comparison_mode" => "PROJECTIVE",
            "alignment_contract" => "shared_anyon_labeling_v1",
            "alignment_receipt_id" => "alignment.t-candidate-b",
          ),
        ] : Any[],
        "fusion_status" => s_enabled ? "AVAILABLE" : "INSUFFICIENT_DATA",
        "fusion_ring_isomorphism_classes" => s_enabled ? ["z2-ring"] : String[],
      )],
      "outcome" => "INSUFFICIENT_DATA",
      "size_metric" => "shortest_noncontractible_cycle",
      "shape_family_handling" => "SEPARATE_COMPARISONS",
      "s_comparisons" => Any[],
      "t_comparisons" => Any[],
      "t_unresolved_pairs" => Any[],
      "t_tie_tolerance" => 1.0e-12,
      "fusion_comparisons" => Any[Dict{String, Any}(
        "shape_family_id" => "square",
        "per_size_classes" => Any[Dict{String, Any}(
          "size_id" => "size-2",
          "fusion_ring_isomorphism_classes" => s_enabled ? ["z2-ring"] : String[],
        )],
        "common_canonical_classes" => s_enabled ? ["z2-ring"] : String[],
        "omitted_sizes" => s_enabled ? Any[] : Any[Dict{String, Any}(
          "size_id" => "size-2", "reason" => "no canonical fusion class",
        )],
        "status" => "INSUFFICIENT_DATA",
      )],
      "limitations" => sort!([
        "cross-size comparison requires at least two sizes",
        "no compatible cross-size S comparison is available",
        "no compatible cross-size T comparison is available",
        "fusion comparison requires class evidence at two or more compatible sizes",
        "T comparison never uses independent row or column phases",
        "matrix entries are not extrapolated to the thermodynamic limit",
        "fusion data are compared only by canonical ring isomorphism class",
      ]),
    ),
    parents = parents,
  )
end

function write_source(root, relative_path, artifact)
  absolute_path = joinpath(root, split(relative_path, '/')...)
  mkpath(dirname(absolute_path))
  open(absolute_path, "w") do io
    JSON3.write(io, artifact)
    write(io, '\n')
  end
  return bytes2hex(sha256(read(absolute_path))), absolute_path
end

function written_binding(root, artifact; kwargs...)
  relative_path = "$(VALIDATION_OUTPUT_ROOT)/$(artifact["artifact_id"]).json"
  digest, absolute_path = write_source(root, relative_path, artifact)
  binding = Dict{String, Any}(
    "artifact" => artifact,
    "path" => relative_path,
    "sha256" => digest,
  )
  for (key, value) in pairs(kwargs)
    binding[String(key)] = value
  end
  return binding, absolute_path
end

function build_validation_fixture(root; modality = :s)
  ground_binding, ground_path = written_binding(root, ground_series_fixture())
  s_binding = nothing
  s_path = nothing
  t_binding = nothing
  t_path = nothing
  if modality == :s
    s_binding, s_path = written_binding(
      root, modular_s_fixture();
      size_id = "size-2", shape_family_id = "square", size_metric_value = 5.0,
      N_sites = 25, ground_space_artifact_id = "ground.size-2",
    )
  elseif modality == :t
    t_binding, t_path = written_binding(
      root, modular_t_fixture();
      size_id = "size-2", shape_family_id = "square", size_metric_value = 5.0,
      N_sites = 25, ground_space_artifact_id = "ground.size-2",
    )
  else
    error("Unsupported fixture modality.")
  end
  modular_binding = modality == :s ? s_binding : t_binding
  series_parents = Any[
    Dict{String, Any}(
      "artifact_type" => binding["artifact"]["artifact_type"],
      "artifact_id" => binding["artifact"]["artifact_id"],
      "path" => binding["path"],
      "sha256" => binding["sha256"],
    ) for binding in (ground_binding, modular_binding)
  ]
  series_binding, series_path = written_binding(
    root, modular_series_fixture(parents = series_parents, modality = modality),
  )
  validation_parents = Any[
    Dict{String, Any}(
      "artifact_type" => binding["artifact"]["artifact_type"],
      "artifact_id" => binding["artifact"]["artifact_id"],
      "path" => binding["path"],
      "sha256" => binding["sha256"],
    ) for binding in (ground_binding, modular_binding, series_binding)
  ]
  validation_binding, validation_path = written_binding(
    root,
    validation_artifact(
      "validation-report-v1",
      "validation.summary-test",
      Dict{String, Any}(
        "outcome" => "PASS",
        "checks" => Any[Dict{String, Any}(
          "check_id" => "scientific-parent-closure",
          "status" => "PASS",
        )],
        "cross_file_checks_passed" => true,
      );
      parents = validation_parents,
    ),
  )
  metadata = Dict{String, Any}(
    "summary_id" => "summary.validation-test",
    "model_id" => "model.test",
    "model_snapshot_sha256" => VALIDATION_SNAPSHOT_SHA,
    "run_or_campaign_ids" => ["test-run"],
    "system_sizes" => ["size-1", "size-2"],
  )
  summary = SummaryAssemblerForValidationTest.assemble_numerical_validation_summary_artifact(
    metadata;
    ground_space_series = ground_binding,
    modular_s = modality == :s ? Any[s_binding] : Any[],
    modular_t = modality == :t ? Any[t_binding] : Any[],
    modular_data_series = series_binding,
    evidence_validation = validation_binding,
  )
  paths = Dict{String, String}(
    "ground-series.test" => ground_path,
    "modular-series.test" => series_path,
    "validation.summary-test" => validation_path,
  )
  modality == :s && (paths["modular-s.size-2"] = s_path)
  modality == :t && (paths["modular-t.size-2"] = t_path)
  return summary, paths
end

function closure_source_references(value, result = Any[])
  if value isa AbstractDict
    haskey(value, "source_locator") && push!(result, value)
    for child in values(value)
      closure_source_references(child, result)
    end
  elseif value isa AbstractVector || value isa Tuple
    for child in value
      closure_source_references(child, result)
    end
  end
  return result
end

function update_source_identity!(summary, artifact_id, field, value)
  matches = 0
  for parent in summary["parent_artifacts"]
    if String(parent["artifact_id"]) == artifact_id
      parent[field] = value
      matches += 1
    end
  end
  matches == 1 || error("Fixture expected one parent $(artifact_id).")
  for source in closure_source_references(summary)
    String(source["artifact_id"]) == artifact_id && (source[field] = value)
  end
  return summary
end

function with_validation_fixture(action; modality = :s)
  mktempdir() do repository_root
    summary, paths = build_validation_fixture(repository_root; modality = modality)
    action(repository_root, summary, paths)
  end
end

@testset "complete numerical-summary closure replays every projection" begin
  with_validation_fixture() do repository_root, summary, _
    @test SummaryValidationForTest.validate_numerical_summary_closure(
      summary; repository_root = repository_root,
    )
    @test summary["data"]["summary_id"] == summary["artifact_id"]
    @test length(closure_source_references(summary)) > 20
  end
end


@testset "source identity, hash, path, pointer, and firewall tampering fail closed" begin
  with_validation_fixture() do repository_root, summary, paths
    open(paths["ground-series.test"], "a") do io
      write(io, ' ')
    end
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      summary; repository_root = repository_root,
    )
  end

  with_validation_fixture() do repository_root, summary, _
    bad_path = deepcopy(summary)
    source = first(filter(
      item -> endswith(String(item["source_locator"]), "/candidate_dimension"),
      closure_source_references(bad_path),
    ))
    source["path"] = "$(VALIDATION_OUTPUT_ROOT)/wrong-parent.json"
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      bad_path; repository_root = repository_root,
    )

    bad_pointer = deepcopy(summary)
    pointer_source = first(filter(
      item -> endswith(String(item["source_locator"]), "/candidate_dimension"),
      closure_source_references(bad_pointer),
    ))
    pointer_source["source_locator"] = "/data/does_not_exist"
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      bad_pointer; repository_root = repository_root,
    )

    wrong_parent = deepcopy(summary)
    filter!(
      parent -> String(parent["artifact_id"]) != "modular-s.size-2",
      wrong_parent["parent_artifacts"],
    )
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      wrong_parent; repository_root = repository_root,
    )

    benchmark = deepcopy(summary)
    update_source_identity!(
      benchmark, "ground-series.test", "path",
      "lattice_numerics/work/summary-validation/ed/test-run/benchmarks/ground-series.json",
    )
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      benchmark; repository_root = repository_root,
    )

    wrong_id = deepcopy(summary)
    wrong_id["data"]["summary_id"] = "different.summary-id"
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      wrong_id; repository_root = repository_root,
    )
  end
end

@testset "ground, S, T, fusion, and series values remain source-backed" begin
  with_validation_fixture() do repository_root, summary, _
    wrong_geometry = deepcopy(summary)
    wrong_geometry["data"]["ground_state_degeneracy"]["per_size"][1]["L1"] = 99
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      wrong_geometry; repository_root = repository_root,
    )

    wrong_s = deepcopy(summary)
    s_branch = only(wrong_s["data"]["modular_data"]["per_size"][2]["s"]["branches"])
    s_branch["matrix"]["real"][1][1] = 0.5
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      wrong_s; repository_root = repository_root,
    )
  end

  with_validation_fixture(; modality = :t) do repository_root, summary, _
    wrong_t = deepcopy(summary)
    t_candidate = first(wrong_t["data"]["modular_data"]["per_size"][2]["t"]["candidates"])
    t_candidate["common_phase_status"] = "IDENTIFIED"
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      wrong_t; repository_root = repository_root,
    )
  end

  with_validation_fixture() do repository_root, summary, _
    wrong_fusion = deepcopy(summary)
    fusion = only(wrong_fusion["data"]["modular_data"]["per_size"][2]["fusion"]["branches"])
    fusion["rounded_fusion_table"][1][1][1] = 7
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      wrong_fusion; repository_root = repository_root,
    )

    wrong_series = deepcopy(summary)
    wrong_series["data"]["modular_data"]["size_dependence"]["outcome"] = "AMBIGUOUS"
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      wrong_series; repository_root = repository_root,
    )
  end
end

@testset "validation gate and self-consistent series rewrites fail closed" begin
  with_validation_fixture() do repository_root, summary, paths
    validation = JSON3.read(
      read(paths["validation.summary-test"], String), Dict{String, Any},
    )
    validation["data"]["cross_file_checks_passed"] = false
    relative_path = only(filter(
      parent -> String(parent["artifact_id"]) == "validation.summary-test",
      summary["parent_artifacts"],
    ))["path"]
    digest, _ = write_source(repository_root, relative_path, validation)
    update_source_identity!(summary, "validation.summary-test", "sha256", digest)
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      summary; repository_root = repository_root,
    )
  end

  with_validation_fixture() do repository_root, summary, paths
    series = JSON3.read(
      read(paths["modular-series.test"], String), Dict{String, Any},
    )
    only(series["data"]["per_size_records"])[
      "fusion_ring_isomorphism_classes"
    ] = ["invented-ring"]
    comparison = only(series["data"]["fusion_comparisons"])
    only(comparison["per_size_classes"])[
      "fusion_ring_isomorphism_classes"
    ] = ["invented-ring"]
    comparison["common_canonical_classes"] = ["invented-ring"]
    series_relative_path = only(filter(
      parent -> String(parent["artifact_id"]) == "modular-series.test",
      summary["parent_artifacts"],
    ))["path"]
    series_digest, _ = write_source(repository_root, series_relative_path, series)
    update_source_identity!(summary, "modular-series.test", "sha256", series_digest)
    summary["data"]["modular_data"]["size_dependence"][
      "fusion_comparisons"
    ] = deepcopy(series["data"]["fusion_comparisons"])

    validation = JSON3.read(
      read(paths["validation.summary-test"], String), Dict{String, Any},
    )
    validation_parent = only(filter(
      parent -> String(parent["artifact_id"]) == "modular-series.test",
      validation["parent_artifacts"],
    ))
    validation_parent["sha256"] = series_digest
    validation_relative_path = only(filter(
      parent -> String(parent["artifact_id"]) == "validation.summary-test",
      summary["parent_artifacts"],
    ))["path"]
    validation_digest, _ = write_source(
      repository_root, validation_relative_path, validation,
    )
    update_source_identity!(
      summary, "validation.summary-test", "sha256", validation_digest,
    )
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      summary; repository_root = repository_root,
    )
  end

  with_validation_fixture() do repository_root, summary, _
    summary["run_id"] = "unrelated-run"
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      summary; repository_root = repository_root,
    )
  end
end

@testset "q=1 null semantics and ratios are independently replayed" begin
  with_validation_fixture() do repository_root, summary, _
    wrong_q1 = deepcopy(summary)
    q1 = wrong_q1["data"]["ground_state_degeneracy"]["per_size"][1]
    q1["splitting_to_gap_ratio"]["value"] = 0.0
    q1["splitting_to_gap_ratio"]["status"] = "REPORTED"
    q1["ratio_status"] = "REPORTED"
    wrong_q1["data"]["ground_state_degeneracy"]["size_dependence"][
      "ratio_sequence"
    ][1]["ratio"] = deepcopy(q1["splitting_to_gap_ratio"])
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      wrong_q1; repository_root = repository_root,
    )
  end

  with_validation_fixture() do repository_root, summary, paths
    ground_document = JSON3.read(
      read(paths["ground-series.test"], String), Dict{String, Any},
    )
    ground_document["data"]["per_size_metrics"][2]["width_to_gap_ratio"] = 0.11
    relative_path = only(filter(
      parent -> String(parent["artifact_id"]) == "ground-series.test",
      summary["parent_artifacts"],
    ))["path"]
    digest, _ = write_source(repository_root, relative_path, ground_document)
    update_source_identity!(summary, "ground-series.test", "sha256", digest)

    q2 = summary["data"]["ground_state_degeneracy"]["per_size"][2]
    q2["splitting_to_gap_ratio"]["value"] = 0.11
    ratio_sequence = summary["data"]["ground_state_degeneracy"]["size_dependence"][
      "ratio_sequence"
    ]
    ratio_sequence[2]["ratio"] = deepcopy(q2["splitting_to_gap_ratio"])
    @test_throws ErrorException SummaryValidationForTest.validate_numerical_summary_closure(
      summary; repository_root = repository_root,
    )
  end
end

end
