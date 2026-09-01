module NumericalSummaryTests

using Test

const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))

module SummaryHarness
const SUMMARY_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
include(joinpath(SUMMARY_HARNESS_ROOT, "src", "reporting", "NumericalSummary.jl"))
end

const SummaryForTest = SummaryHarness.NumericalSummary
const RAW_ASSEMBLE_SUMMARY = SummaryForTest.assemble_numerical_validation_summary
const SUMMARY_SNAPSHOT_SHA = repeat("a", 64)
const SUMMARY_SOURCE_SHA = repeat("b", 64)
const SUMMARY_RUN_PREFIX = "lattice_numerics/work/source-test/ed/test-run/outputs"

function summary_metadata(sizes = ["size-1"])
  return Dict{String, Any}(
    "summary_id" => "summary.test",
    "model_id" => "model.test",
    "model_snapshot_sha256" => SUMMARY_SNAPSHOT_SHA,
    "run_or_campaign_ids" => ["test-run"],
    "system_sizes" => String.(sizes),
  )
end

function summary_artifact(artifact_type, artifact_id, data; parents = Any[], status = "COMPLETED")
  return Dict{String, Any}(
    "schema_version" => artifact_type,
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "run_id" => "test-run",
    "method" => "ed",
    "status" => status,
    "model_snapshot_sha256" => SUMMARY_SNAPSHOT_SHA,
    "parent_artifacts" => parents,
    "data" => data,
  )
end

function summary_parent(artifact_type, artifact_id; path = "$(SUMMARY_RUN_PREFIX)/$(artifact_id).json")
  return Dict{String, Any}(
    "artifact_type" => artifact_type,
    "artifact_id" => artifact_id,
    "path" => path,
    "sha256" => SUMMARY_SOURCE_SHA,
  )
end

function summary_binding(artifact; path = "$(SUMMARY_RUN_PREFIX)/$(artifact["artifact_id"]).json", kwargs...)
  result = Dict{String, Any}(
    "artifact" => artifact,
    "path" => path,
    "sha256" => SUMMARY_SOURCE_SHA,
  )
  for (key, value) in pairs(kwargs)
    result[String(key)] = value
  end
  return result
end

function validated_summary(metadata; kwargs...)
  options = Dict{Symbol, Any}(key => value for (key, value) in pairs(kwargs))
  scientific = Any[]
  for key in (:ground_space_series, :finite_size_scaling, :modular_data_series)
    value = get(options, key, nothing)
    value === nothing || push!(scientific, value)
  end
  for key in (:modular_s, :modular_t, :modular_routes)
    append!(scientific, get(options, key, Any[]))
  end
  if !haskey(options, :evidence_validation) && !isempty(scientific)
    parents = Any[
      Dict{String, Any}(
        "artifact_type" => binding["artifact"]["artifact_type"],
        "artifact_id" => binding["artifact"]["artifact_id"],
        "path" => binding["path"],
        "sha256" => binding["sha256"],
      ) for binding in scientific
    ]
    validation = summary_artifact(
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
      parents = parents,
    )
    options[:evidence_validation] = summary_binding(validation)
  end
  return RAW_ASSEMBLE_SUMMARY(metadata; options...)
end

function ground_series_artifact(
  ; q = 1, ratio = q == 1 ? nothing : 0.1,
  ratio_upper = q == 1 ? nothing : 0.2,
)
  point = Dict{String, Any}(
    "size_id" => "size-1",
    "ground_space_artifact_id" => "ground.size-1",
    "L1" => 4,
    "L2" => 4,
    "N_sites" => 16,
    "size_metric_value" => 4.0,
    "shape_family_id" => "square",
  )
  metric = Dict{String, Any}(
    "size_id" => "size-1",
    "candidate_dimension" => q,
    "multiplet_width" => q == 1 ? 0.0 : 0.2,
    "edge_excitation_gap" => 2.0,
    "multiplet_width_upper" => q == 1 ? 0.0 : 0.3,
    "edge_excitation_gap_lower" => 1.5,
    "width_to_gap_ratio" => ratio,
    "width_to_gap_ratio_upper" => ratio_upper,
    "excluded_state_evidence" => true,
  )
  return summary_artifact(
    "ground-space-series-v1",
    "ground-series.test",
    Dict{String, Any}(
      "size_points" => Any[point],
      "per_size_metrics" => Any[metric],
      "dimension_consistency" => "EXACT_ACROSS_SIZES",
      "finite_size_scaling_artifact_id" => nothing,
      "outcome" => "STABLE",
      "evidence_grade" => "STRONG",
    ),
  )
end

function complex_matrix(values)
  return Dict{String, Any}(
    "real" => [[Float64(real(value)) for value in row] for row in values],
    "imag" => [[Float64(imag(value)) for value in row] for row in values],
  )
end

function modular_t_binding()
  ground_parent = summary_parent("ground-space-v1", "ground.size-2")
  candidates = Any[
    Dict{String, Any}(
      "candidate_id" => "candidate-z",
      "matrix" => complex_matrix([[1.0 + 0im, 0im], [0im, -1.0 + 0im]]),
      "vacuum_label_status" => "LABEL_AMBIGUOUS",
    ),
    Dict{String, Any}(
      "candidate_id" => "candidate-a",
      "matrix" => complex_matrix([[1.0 + 0im, 0im], [0im, 0.0 + 1im]]),
      "vacuum_label_status" => "IDENTIFIED",
    ),
  ]
  artifact = summary_artifact(
    "modular-t-v1",
    "modular-t.size-2",
    Dict{String, Any}(
      "outcome" => "AMBIGUOUS",
      "admissible_candidates" => candidates,
      "common_phase_status" => "UNIDENTIFIED",
    );
    parents = Any[ground_parent],
    status = "AMBIGUOUS",
  )
  return summary_binding(
    artifact;
    size_id = "size-2",
    shape_family_id = "square",
    size_metric_value = 5.0,
    N_sites = 25,
    ground_space_artifact_id = "ground.size-2",
  )
end

function ground_spec(
  size_id, size_metric_value, N_sites;
  family = "square", L1 = round(Int, sqrt(N_sites)), L2 = L1,
  q = 2, splitting = q == 1 ? 0.0 : 0.2, gap = 2.0,
  splitting_upper = q == 1 ? 0.0 : 0.3, gap_lower = 1.5,
  ratio = :auto, ratio_upper = :auto, excluded = true,
  ground_space_artifact_id = "ground.$(size_id)",
)
  ratio_value = ratio === :auto ?
    (q == 1 || gap <= 0 ? nothing : splitting / gap) : ratio
  upper_value = ratio_upper === :auto ?
    (q == 1 || gap_lower <= 0 ? nothing : splitting_upper / gap_lower) : ratio_upper
  return (
    point = Dict{String, Any}(
      "size_id" => size_id,
      "ground_space_artifact_id" => ground_space_artifact_id,
      "L1" => L1,
      "L2" => L2,
      "N_sites" => N_sites,
      "size_metric_value" => size_metric_value,
      "shape_family_id" => family,
    ),
    metric = Dict{String, Any}(
      "size_id" => size_id,
      "candidate_dimension" => q,
      "multiplet_width" => splitting,
      "edge_excitation_gap" => gap,
      "multiplet_width_upper" => splitting_upper,
      "edge_excitation_gap_lower" => gap_lower,
      "width_to_gap_ratio" => ratio_value,
      "width_to_gap_ratio_upper" => upper_value,
      "excluded_state_evidence" => excluded,
    ),
  )
end

function ground_series_from_specs(specs; artifact_id = "ground-series.multisize")
  scaling_parent = summary_parent("finite-size-scaling-v1", "finite-scaling.test")
  return summary_artifact(
    "ground-space-series-v1",
    artifact_id,
    Dict{String, Any}(
      "size_points" => Any[spec.point for spec in specs],
      "per_size_metrics" => Any[spec.metric for spec in specs],
      "dimension_consistency" => "EXACT_ACROSS_SIZES",
      "finite_size_scaling_artifact_id" => "finite-scaling.test",
      "outcome" => "STABLE",
      "evidence_grade" => length(specs) >= 2 ? "WEAK" : "INCONCLUSIVE",
    ),
    parents = Any[scaling_parent],
  )
end

function scaling_binding(
  ; status = "TREND_ONLY", shape_modeling = "SEPARATE_FITS",
  selected_fit = nothing, thermodynamic_estimate = nothing,
  confidence_interval = nothing, model_spread = nothing,
  bootstrap_or_resampling = "not requested",
  leave_one_out = Dict{String, Any}(
    "status" => "NOT_APPLICABLE",
    "maximum_estimate_shift" => nothing,
    "conclusion_changed" => nothing,
  ),
  limitations = ["trend only fixture"],
)
  quantity = Dict{String, Any}(
    "quantity_id" => "width_to_gap_ratio",
    "selected_fit" => selected_fit,
    "thermodynamic_estimate" => thermodynamic_estimate,
    "confidence_interval" => confidence_interval,
    "model_spread" => model_spread,
    "bootstrap_or_resampling" => bootstrap_or_resampling,
    "leave_one_out" => leave_one_out,
    "extrapolation_status" => status,
    "limitations" => String.(limitations),
  )
  artifact = summary_artifact(
    "finite-size-scaling-v1",
    "finite-scaling.test",
    Dict{String, Any}(
      "size_metric" => "shortest_noncontractible_cycle",
      "shape_family_modeling" => shape_modeling,
      "quantities" => Any[quantity],
      "outcome" => status,
    ),
  )
  return summary_binding(artifact)
end

function unique_modular_t_binding(
  artifact_id, candidate_id;
  size_id = "size-2", ground_id = "ground.size-2",
  shape_family_id = "square", size_metric_value = 5.0, N_sites = 25,
  vacuum_label_status = "IDENTIFIED", common_phase_status = "IDENTIFIED",
  matrix = complex_matrix([[1.0 + 0im, 0im], [0im, 0.0 + 1im]]),
)
  parent = summary_parent("ground-space-v1", ground_id)
  artifact = summary_artifact(
    "modular-t-v1",
    artifact_id,
    Dict{String, Any}(
      "outcome" => "UNIQUELY_IDENTIFIED",
      "admissible_candidates" => Any[Dict{String, Any}(
        "candidate_id" => candidate_id,
        "matrix" => matrix,
        "vacuum_label_status" => vacuum_label_status,
      )],
      "common_phase_status" => common_phase_status,
    );
    parents = Any[parent],
  )
  return summary_binding(
    artifact;
    size_id = size_id,
    shape_family_id = shape_family_id,
    size_metric_value = size_metric_value,
    N_sites = N_sites,
    ground_space_artifact_id = ground_id,
  )
end

function fusion_metric(metric_id, observed; threshold = 1.0e-8, operator = "LE")
  return Dict{String, Any}(
    "metric_id" => metric_id,
    "status" => "PASS",
    "observed" => observed,
    "threshold" => threshold,
    "operator" => operator,
  )
end

function fusion_branch(
  branch_id;
  matrix_role = "blind_convention_aligned",
  ring_class = "z2-ring",
  integer_error = 0.0,
  imaginary_residual = 0.0,
  negative_leakage = 0.0,
  integer_threshold = 1.0e-8,
  metric_ids = (
    "modular_s.verlinde_integer_error",
    "modular_s.verlinde_imaginary_residual",
    "modular_s.verlinde_negative_leakage",
  ),
)
  values = (integer_error, imaginary_residual, negative_leakage)
  metrics = Any[
    fusion_metric(
      metric_ids[index], values[index];
      threshold = index == 1 ? integer_threshold : 1.0e-8,
    ) for index in eachindex(metric_ids)
  ]
  return Dict{String, Any}(
    "branch_id" => branch_id,
    "branch_status" => "SURVIVES",
    "evaluated_matrix_role" => matrix_role,
    "vacuum_index" => 0,
    "identity_object" => 0,
    "rounded_fusion_table" => Any[
      Any[Any[1, 0], Any[0, 1]],
      Any[Any[0, 1], Any[1, 0]],
    ],
    "conjugation_map" => [0, 1],
    "fusion_ring_isomorphism_class" => ring_class,
    "finite_size_quality_grade" => Dict{String, Any}(
      "evaluated_metrics" => metrics,
    ),
    "denominator_minimum" => 0.5,
    "denominator_safety_threshold" => 1.0e-8,
    "nearest_integer_error" => integer_error,
    "imaginary_residual" => imaginary_residual,
    "negative_leakage" => negative_leakage,
    "associativity_status" => "PASS",
    "commutativity_status" => "PASS",
    "conjugation_consistency_status" => "PASS",
  )
end

function modular_s_binding(
  artifact_id, branch_pair_id;
  size_id = "size-2", ground_id = "ground.size-2",
  shape_family_id = "square", size_metric_value = 5.0, N_sites = 25,
  pairing_status = "BLIND_VALID", alignment_status = "UNIQUE",
  replay_status = "PASS", quality_status = "PASS",
  blind_matrix = complex_matrix([[1.0 + 0im, 0im], [0im, -1.0 + 0im]]),
  conditioned_matrix = nothing, verlinde_branches = Any[],
)
  parent = summary_parent("ground-space-v1", ground_id)
  matrix_records = Dict{String, Any}(
    "blind_convention_aligned" => Dict{String, Any}(
      "matrix" => blind_matrix,
      "transformation_replay_status" => replay_status,
    ),
  )
  conditioned_matrix === nothing || (matrix_records["lowdin_conditioned"] = Dict{String, Any}(
    "matrix" => conditioned_matrix,
    "transformation_replay_status" => "PASS",
  ))
  artifact = summary_artifact(
    "modular-s-v2",
    artifact_id,
    Dict{String, Any}(
      "branch_pair" => Dict{String, Any}(
        "branch_pair_id" => branch_pair_id,
        "pairing_status" => pairing_status,
        "common_ground_space" => deepcopy(parent),
      ),
      "matrix_records" => matrix_records,
      "blind_alignment_receipt" => Dict{String, Any}(
        "status" => alignment_status,
        "alignment_replay_status" => replay_status,
      ),
      "quality_evaluations" => Any[Dict{String, Any}(
        "matrix_role" => "blind_convention_aligned",
        "status" => quality_status,
        "unitarity_residual" => 0.0,
      )],
      "quality_status" => quality_status,
      "verlinde_branches" => verlinde_branches,
    );
    parents = Any[parent],
  )
  return summary_binding(
    artifact;
    size_id = size_id,
    shape_family_id = shape_family_id,
    size_metric_value = size_metric_value,
    N_sites = N_sites,
    ground_space_artifact_id = ground_id,
  )
end

function modular_route_binding(
  ground_binding;
  route = "ORDER_4_MODULAR_S",
  expected_outputs = nothing,
)
  ground_parent = Dict{String, Any}(
    "artifact_type" => ground_binding["artifact"]["artifact_type"],
    "artifact_id" => ground_binding["artifact"]["artifact_id"],
    "path" => ground_binding["path"],
    "sha256" => ground_binding["sha256"],
  )
  parents = Any[
    summary_parent("model-snapshot-v1", "model.test"),
    summary_parent("lattice-mapping-v1", "lattice.test"),
    ground_parent,
  ]
  required_parents = Any[Dict{String, Any}(
    "artifact_type" => parent["artifact_type"],
    "artifact_id" => parent["artifact_id"],
    "sha256" => parent["sha256"],
  ) for parent in parents]
  artifact = summary_artifact(
    "modular-route-v1",
    "modular-route.test",
    Dict{String, Any}(
      "route" => route,
      "finite_cluster_symmetry_status" => "EXACT",
      "candidate_microscopic_actions" => Any[Dict{String, Any}(
        "action_id" => "quarter_turn",
        "order" => 4,
        "angle_metadata_radians" => pi / 2,
        "exact_site_permutation" => true,
        "local_dof_compatible" => true,
        "boundary_compatible" => true,
        "power_identity_error" => 0.0,
        "power_identity_tolerance" => 1.0e-10,
        "coefficient_invariance_error" => 0.0,
        "coefficient_invariance_tolerance" => 1.0e-10,
        "cut_mapping_status" => "PASS",
        "mes_alignment_status" => route == "MAPPING_CLASS_WITHOUT_MES" ?
          "UNRESOLVED" : "PASS",
        "homology_matrix" => Any[Any[0, -1], Any[1, 0]],
        "determinant" => 1,
        "orientation" => "preserving",
        "subspace_leakage" => 0.0,
        "subspace_leakage_tolerance" => 1.0e-8,
        "status" => "PASS",
      )],
      "selected_action_id" => "quarter_turn",
      "selected_homology_matrix" => Any[Any[0, -1], Any[1, 0]],
      "active_or_passive_convention" => "active",
      "bra_cut" => nothing,
      "ket_cut" => nothing,
      "cut_artifact_ids" => String[],
      "modular_word" => "S",
      "modular_word_matrix" => Any[Any[0, -1], Any[1, 0]],
      "required_parent_artifacts" => required_parents,
      "expected_outputs" => expected_outputs === nothing ?
        (route == "ORDER_4_MODULAR_S" ?
          ["modular-s-v1", "validation-report-v1"] :
          route == "ORDER_6_MAPPING_CLASS_COMPOSITE" ?
            ["mapping-class-operator-v1", "modular-t-v1", "validation-report-v1"] :
            ["mapping-class-operator-v1", "validation-report-v1"]) :
        String.(expected_outputs),
      "missing_requirements" => String[],
      "outcome" => "SELECTED",
    );
    parents = parents,
  )
  return summary_binding(artifact)
end

@testset "summary identifiers and validation gate fail closed before output" begin
  for (field, value) in (
    "model_id" => "model with space",
    "run_or_campaign_ids" => ["run with space"],
    "system_sizes" => ["size with space"],
  )
    metadata = summary_metadata()
    metadata[field] = value
    @test_throws ErrorException RAW_ASSEMBLE_SUMMARY(metadata)
  end

  ground = summary_binding(ground_series_artifact())
  @test_throws ErrorException RAW_ASSEMBLE_SUMMARY(
    summary_metadata(); ground_space_series = ground,
  )
  uncovered_validation = summary_binding(summary_artifact(
    "validation-report-v1",
    "validation.uncovered",
    Dict{String, Any}(
      "outcome" => "PASS",
      "checks" => Any[Dict{String, Any}(
        "check_id" => "schema-only", "status" => "PASS",
      )],
      "cross_file_checks_passed" => true,
    ),
  ))
  @test_throws ErrorException RAW_ASSEMBLE_SUMMARY(
    summary_metadata();
    ground_space_series = ground,
    evidence_validation = uncovered_validation,
  )

  @test_throws ErrorException SummaryForTest.assemble_numerical_validation_summary_artifact(
    summary_metadata();
    envelope_metadata = Dict{String, Any}("run_id" => "other-run"),
  )
  for envelope_metadata in (
    Dict{String, Any}("method" => "bogus"),
    Dict{String, Any}("limitations" => [""]),
    Dict{String, Any}("numerical_controls" => Any[Dict{String, Any}(
      "name" => "summary_ratio_replay_relative_tolerance",
      "semantic_role" => "lossless_transform",
      "value" => 9.0,
    )]),
    Dict{String, Any}("numerical_controls" => Any[42]),
  )
    @test_throws Exception SummaryForTest.assemble_numerical_validation_summary_artifact(
      summary_metadata(); envelope_metadata = envelope_metadata,
    )
  end

  ground_parent = summary_parent(
    ground["artifact"]["artifact_type"], ground["artifact"]["artifact_id"];
    path = ground["path"],
  )
  unresolved_validation = summary_binding(summary_artifact(
    "validation-report-v1", "validation.unresolved",
    Dict{String, Any}(
      "outcome" => "UNRESOLVED",
      "checks" => Any[Dict{String, Any}(
        "check_id" => "scientific-parent-closure", "status" => "UNRESOLVED",
      )],
      "cross_file_checks_passed" => true,
    );
    parents = Any[ground_parent], status = "UNRESOLVED",
  ))
  @test_throws ErrorException RAW_ASSEMBLE_SUMMARY(
    summary_metadata();
    ground_space_series = ground,
    evidence_validation = unresolved_validation,
  )
end

@testset "q=1 remains explicitly non-ratio-valued" begin
  ground = summary_binding(ground_series_artifact())
  summary = validated_summary(
    summary_metadata(); ground_space_series = ground,
  )
  record = only(summary["ground_state_degeneracy"]["per_size"])
  @test record["degeneracy"]["value"] == 1
  @test record["splitting_to_gap_ratio"]["value"] === nothing
  @test record["splitting_to_gap_ratio"]["status"] == "NOT_APPLICABLE"
  @test record["splitting_to_gap_ratio_upper"]["value"] === nothing
  @test record["splitting_to_gap_ratio_upper"]["status"] == "NOT_APPLICABLE"
  @test record["ratio_status"] == "NOT_APPLICABLE"

  @test_throws ErrorException validated_summary(
    summary_metadata(["size-1", "size-2"]); ground_space_series = ground,
  )
end

@testset "ground-space ratios are independently replayed" begin
  valid = summary_binding(ground_series_artifact(q = 2))
  summary = validated_summary(
    summary_metadata(); ground_space_series = valid,
  )
  record = only(summary["ground_state_degeneracy"]["per_size"])
  @test record["splitting_to_gap_ratio"]["value"] == 0.1
  @test record["splitting_to_gap_ratio_upper"]["value"] == 0.2

  bad_ratio = summary_binding(ground_series_artifact(q = 2, ratio = 0.11))
  @test_throws ErrorException validated_summary(
    summary_metadata(); ground_space_series = bad_ratio,
  )

  bad_upper = summary_binding(ground_series_artifact(q = 2, ratio_upper = 0.21))
  @test_throws ErrorException validated_summary(
    summary_metadata(); ground_space_series = bad_upper,
  )
end

@testset "finite-size scaling must be the ground-series direct parent" begin
  specs = [
    ground_spec("small", 4.0, 16; q = 2),
    ground_spec("large", 6.0, 36; q = 2),
  ]
  ground = summary_binding(ground_series_from_specs(specs))
  valid_scaling = scaling_binding()
  @test validated_summary(
    summary_metadata(["small", "large"]);
    ground_space_series = ground,
    finite_size_scaling = valid_scaling,
  )["ground_state_degeneracy"]["size_dependence"]["ratio_trend"]["status"] ==
    "TREND_ONLY"

  wrong_scaling = deepcopy(valid_scaling)
  wrong_scaling["artifact"]["artifact_id"] = "finite-scaling.other-campaign"
  @test_throws ErrorException validated_summary(
    summary_metadata(["small", "large"]);
    ground_space_series = ground,
    finite_size_scaling = wrong_scaling,
  )
end

@testset "missing Modular S and T are represented, not fabricated" begin
  summary = validated_summary(summary_metadata())
  @test summary["ground_state_degeneracy"]["status"] == "UNAVAILABLE"
  @test summary["modular_data"]["status"] == "UNAVAILABLE"
  record = only(summary["modular_data"]["per_size"])
  @test record["s"]["status"] == "INSUFFICIENT_DATA"
  @test isempty(record["s"]["branches"])
  @test record["t"]["status"] == "INSUFFICIENT_DATA"
  @test record["t"]["outcome"] == "UNRESOLVED"
  @test isempty(record["t"]["candidates"])
  @test record["fusion"]["status"] == "INSUFFICIENT_DATA"
end

@testset "benchmark and oracle paths fail the source firewall" begin
  benchmark_binding = summary_binding(
    ground_series_artifact();
    path = "lattice_numerics/work/test-run/benchmarks/ground-series.json",
  )
  @test_throws ErrorException validated_summary(
    summary_metadata(); ground_space_series = benchmark_binding,
  )

  oracle_binding = summary_binding(
    ground_series_artifact();
    path = "lattice_numerics/work/test-run/oracles/ground-series.json",
  )
  @test_throws ErrorException validated_summary(
    summary_metadata(); ground_space_series = oracle_binding,
  )
end

@testset "multiple admissible T candidates retain ambiguity" begin
  summary = validated_summary(
    summary_metadata(["size-2"]); modular_t = Any[modular_t_binding()],
  )
  record = only(summary["modular_data"]["per_size"])
  @test record["size_id"] == "size-2"
  @test record["t"]["status"] == "AMBIGUOUS"
  @test record["t"]["outcome"] == "AMBIGUOUS"
  @test getindex.(record["t"]["candidates"], "candidate_id") ==
    ["candidate-a", "candidate-z"]
  @test all(
    candidate -> candidate["common_phase_status"] == "UNIDENTIFIED",
    record["t"]["candidates"],
  )
  @test record["s"]["status"] == "INSUFFICIENT_DATA"
end

@testset "multi-size ground projections use physical ordering and complete sequences" begin
  specs = [
    ground_spec(
      "square-large", 6.0, 36;
      family = "square", L1 = 6, L2 = 6, q = 3,
      splitting = 0.3, gap = 3.0, splitting_upper = 0.4, gap_lower = 2.0,
    ),
    ground_spec(
      "rectangular-mid", 5.0, 24;
      family = "rectangular", L1 = 4, L2 = 6, q = 2,
      splitting = 0.4, gap = 2.0, splitting_upper = 0.6, gap_lower = 1.0,
    ),
    ground_spec(
      "square-small", 4.0, 16;
      family = "square", L1 = 4, L2 = 4, q = 1,
    ),
  ]
  ground = summary_binding(ground_series_from_specs(specs))
  summary = validated_summary(
    summary_metadata([spec.point["size_id"] for spec in specs]);
    ground_space_series = ground,
    finite_size_scaling = scaling_binding(shape_modeling = "SEPARATE_FITS"),
  )
  projection = summary["ground_state_degeneracy"]
  records = projection["per_size"]
  expected_ids = ["rectangular-mid", "square-small", "square-large"]
  @test getindex.(records, "size_id") == expected_ids
  @test getindex.(summary["modular_data"]["per_size"], "size_id") == expected_ids
  @test [record["degeneracy"]["value"] for record in records] == [2, 1, 3]
  @test [record["splitting"]["value"] for record in records] == [0.4, 0.0, 0.3]
  @test [record["gap"]["value"] for record in records] == [2.0, 2.0, 3.0]
  ratio_values = [record["splitting_to_gap_ratio"]["value"] for record in records]
  @test ratio_values[1] == 0.2
  @test ratio_values[2] === nothing
  @test ratio_values[3] ≈ 0.1
  @test [record["splitting_to_gap_ratio_upper"]["value"] for record in records] ==
    [0.6, nothing, 0.2]

  dependence = projection["size_dependence"]
  @test dependence["status"] == "AVAILABLE"
  @test dependence["size_metric"] == "shortest_noncontractible_cycle"
  @test dependence["shape_family_handling"] == "SEPARATE_FITS"
  @test getindex.(dependence["degeneracy_sequence"], "size_id") == expected_ids
  @test getindex.(dependence["ratio_sequence"], "size_id") == expected_ids
  @test [item["degeneracy"]["value"] for item in dependence["degeneracy_sequence"]] ==
    [2, 1, 3]
  sequence_ratios = [item["ratio"]["value"] for item in dependence["ratio_sequence"]]
  @test sequence_ratios[1] == 0.2 && sequence_ratios[2] === nothing &&
    sequence_ratios[3] ≈ 0.1
  @test [
    item["conservative_upper_bound"]["value"] for item in dependence["ratio_sequence"]
  ] == [0.6, nothing, 0.2]
  @test getindex.(dependence["shape_family_series"], "shape_family_id") ==
    ["rectangular", "square"]
  @test getindex.(dependence["shape_family_series"][2]["degeneracy_sequence"], "size_id") ==
    ["square-small", "square-large"]

  joint = validated_summary(
    summary_metadata([spec.point["size_id"] for spec in specs]);
    ground_space_series = ground,
    finite_size_scaling = scaling_binding(shape_modeling = "JOINT_EXPLICIT_MODEL"),
  )
  @test joint["ground_state_degeneracy"]["size_dependence"]["shape_family_handling"] ==
    "JOINT_EXPLICIT_MODEL"
  @test length(
    joint["ground_state_degeneracy"]["size_dependence"]["shape_family_series"],
  ) == 2
end

@testset "missing excluded states and nonpositive gaps remain unresolved" begin
  missing_excluded = ground_spec(
    "missing-excluded", 4.0, 16;
    q = 2, splitting = 0.2, gap = 2.0,
    splitting_upper = 0.3, gap_lower = 1.5, excluded = false,
  )
  missing_summary = validated_summary(
    summary_metadata(["missing-excluded"]);
    ground_space_series = summary_binding(ground_series_from_specs([missing_excluded])),
  )
  missing_record = only(missing_summary["ground_state_degeneracy"]["per_size"])
  @test missing_record["gap"]["status"] == "INSUFFICIENT_DATA"
  @test missing_record["splitting_to_gap_ratio"]["value"] === nothing
  @test missing_record["splitting_to_gap_ratio"]["status"] == "INSUFFICIENT_DATA"
  @test missing_record["splitting_to_gap_ratio_upper"]["value"] === nothing
  @test missing_record["splitting_to_gap_ratio_upper"]["status"] == "INSUFFICIENT_DATA"

  nonpositive = ground_spec(
    "gap-zero", 4.0, 16;
    q = 2, splitting = 0.2, gap = 0.0,
    splitting_upper = 0.3, gap_lower = 0.0,
  )
  nonpositive_summary = validated_summary(
    summary_metadata(["gap-zero"]);
    ground_space_series = summary_binding(ground_series_from_specs([nonpositive])),
  )
  nonpositive_record = only(nonpositive_summary["ground_state_degeneracy"]["per_size"])
  @test nonpositive_record["gap"]["value"] == 0.0
  @test nonpositive_record["splitting_to_gap_ratio"]["value"] === nothing
  @test nonpositive_record["splitting_to_gap_ratio"]["status"] == "UNRESOLVED"
  @test nonpositive_record["splitting_to_gap_ratio_upper"]["value"] === nothing
  @test nonpositive_record["splitting_to_gap_ratio_upper"]["status"] == "UNRESOLVED"
end

@testset "single-size dependence stays explicitly insufficient" begin
  ground = summary_binding(ground_series_from_specs([
    ground_spec("single-size", 4.0, 16; q = 1),
  ]))
  summary = validated_summary(
    summary_metadata(["single-size"]); ground_space_series = ground,
  )
  dependence = summary["ground_state_degeneracy"]["size_dependence"]
  @test dependence["status"] == "INSUFFICIENT_DATA"
  @test length(dependence["degeneracy_sequence"]) == 1
  @test length(dependence["ratio_sequence"]) == 1
  @test "cross-size dependence requires at least two sizes" in dependence["limitations"]
end

@testset "incompatible singleton shape families do not create a cross-size result" begin
  specs = [
    ground_spec("square-only", 4.0, 16; family = "square", q = 2),
    ground_spec("rectangle-only", 5.0, 24; family = "rectangular", q = 2),
  ]
  separate = validated_summary(
    summary_metadata([spec.point["size_id"] for spec in specs]);
    ground_space_series = summary_binding(ground_series_from_specs(specs)),
    finite_size_scaling = scaling_binding(shape_modeling = "SEPARATE_FITS"),
  )["ground_state_degeneracy"]["size_dependence"]
  @test separate["status"] == "INSUFFICIENT_DATA"
  @test length(separate["shape_family_series"]) == 2

  joint = validated_summary(
    summary_metadata([spec.point["size_id"] for spec in specs]);
    ground_space_series = summary_binding(ground_series_from_specs(specs)),
    finite_size_scaling = scaling_binding(shape_modeling = "JOINT_EXPLICIT_MODEL"),
  )["ground_state_degeneracy"]["size_dependence"]
  @test joint["status"] == "AVAILABLE"
end

@testset "TREND_ONLY and MODEL_DEPENDENT scaling records are preserved" begin
  ground = summary_binding(ground_series_from_specs([
    ground_spec("trend-size", 4.0, 16; q = 2),
  ]))
  trend = validated_summary(
    summary_metadata(["trend-size"]);
    ground_space_series = ground,
    finite_size_scaling = scaling_binding(
      status = "TREND_ONLY", limitations = ["validated trend only"],
    ),
  )["ground_state_degeneracy"]["size_dependence"]["ratio_trend"]
  @test trend["status"] == "TREND_ONLY"
  @test trend["selected_fit"] === nothing
  @test trend["thermodynamic_estimate"] === nothing
  @test trend["limitations"] == ["validated trend only"]

  leave_one_out = Dict{String, Any}(
    "status" => "UNSTABLE",
    "maximum_estimate_shift" => 0.03,
    "conclusion_changed" => true,
  )
  model_dependent = validated_summary(
    summary_metadata(["trend-size"]);
    ground_space_series = ground,
    finite_size_scaling = scaling_binding(
      status = "MODEL_DEPENDENT",
      selected_fit = "fit.power",
      thermodynamic_estimate = 0.04,
      confidence_interval = [0.01, 0.08],
      model_spread = 0.03,
      bootstrap_or_resampling = "bootstrap-1000",
      leave_one_out = leave_one_out,
      limitations = ["model choice changes the intercept"],
    ),
  )["ground_state_degeneracy"]["size_dependence"]["ratio_trend"]
  @test model_dependent["status"] == "MODEL_DEPENDENT"
  @test model_dependent["selected_fit"] == "fit.power"
  @test model_dependent["thermodynamic_estimate"] == 0.04
  @test model_dependent["confidence_interval"] == [0.01, 0.08]
  @test model_dependent["model_spread"] == 0.03
  @test model_dependent["bootstrap_or_resampling"] == "bootstrap-1000"
  @test model_dependent["leave_one_out"] == leave_one_out
  @test model_dependent["limitations"] == ["model choice changes the intercept"]
end

@testset "blind-valid S branches retain ambiguity and conditioned matrices stay diagnostic" begin
  unique_s = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[modular_s_binding("modular-s.unique", "branch-unique")],
  )
  unique_record = only(unique_s["modular_data"]["per_size"])["s"]
  @test unique_record["status"] == "AVAILABLE"
  @test getindex.(unique_record["branches"], "branch_pair_id") == ["branch-unique"]
  @test isempty(unique_record["diagnostic_only_branches"])

  multiple_s = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[
      modular_s_binding("modular-s.z", "branch-z"),
      modular_s_binding("modular-s.a", "branch-a"),
    ],
  )
  multiple_record = only(multiple_s["modular_data"]["per_size"])["s"]
  @test multiple_record["status"] == "AMBIGUOUS"
  @test getindex.(multiple_record["branches"], "branch_pair_id") ==
    ["branch-a", "branch-z"]

  blind_matrix = complex_matrix([[1.0 + 0im, 0im], [0im, -1.0 + 0im]])
  conditioned_matrix = complex_matrix([[0.5 + 0im, 0im], [0im, -0.5 + 0im]])
  conditioned = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[modular_s_binding(
      "modular-s.conditioned", "branch-conditioned";
      pairing_status = "UNRESOLVED",
      blind_matrix = blind_matrix,
      conditioned_matrix = conditioned_matrix,
    )],
  )
  conditioned_record = only(conditioned["modular_data"]["per_size"])["s"]
  @test conditioned_record["status"] == "DIAGNOSTIC_ONLY"
  @test isempty(conditioned_record["branches"])
  @test length(conditioned_record["diagnostic_only_branches"]) == 1
  @test only(conditioned_record["diagnostic_only_branches"])["matrix"] == blind_matrix
  @test only(conditioned_record["diagnostic_only_branches"])["matrix"] != conditioned_matrix
end

@testset "unique T is available while two unique artifacts aggregate to ambiguity" begin
  unique_binding = unique_modular_t_binding("modular-t.unique", "candidate-only")
  unique_summary = validated_summary(
    summary_metadata(["size-2"]); modular_t = Any[unique_binding],
  )
  unique_t = only(unique_summary["modular_data"]["per_size"])["t"]
  @test unique_t["status"] == "AVAILABLE"
  @test unique_t["outcome"] == "UNIQUELY_IDENTIFIED"
  @test getindex.(unique_t["candidates"], "candidate_id") == ["candidate-only"]
  @test only(unique_t["candidates"])["common_phase_status"] == "IDENTIFIED"

  for binding in (
    unique_modular_t_binding(
      "modular-t.phase-unresolved", "candidate-phase";
      common_phase_status = "UNIDENTIFIED",
    ),
    unique_modular_t_binding(
      "modular-t.vacuum-unresolved", "candidate-vacuum";
      vacuum_label_status = "LABEL_AMBIGUOUS",
    ),
  )
    unresolved_summary = validated_summary(
      summary_metadata(["size-2"]); modular_t = Any[binding],
    )
    unresolved_t = only(unresolved_summary["modular_data"]["per_size"])["t"]
    @test unresolved_t["status"] == "UNRESOLVED"
    @test unresolved_t["outcome"] == "UNRESOLVED"
    @test length(unresolved_t["candidates"]) == 1
  end

  aggregate = validated_summary(
    summary_metadata(["size-2"]);
    modular_t = Any[
      unique_modular_t_binding("modular-t.unique-b", "candidate-b"),
      unique_modular_t_binding("modular-t.unique-a", "candidate-a"),
    ],
  )
  aggregate_t = only(aggregate["modular_data"]["per_size"])["t"]
  @test aggregate_t["status"] == "AMBIGUOUS"
  @test aggregate_t["outcome"] == "AMBIGUOUS"
  @test getindex.(aggregate_t["candidates"], "candidate_id") ==
    ["candidate-a", "candidate-b"]
end

@testset "fusion projection enforces exact metric identities and evidence gates" begin
  valid_branch = fusion_branch("fusion-valid")
  valid_summary = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[modular_s_binding(
      "modular-s.fusion-valid", "branch-fusion-valid";
      verlinde_branches = Any[valid_branch],
    )],
  )
  valid_fusion = only(valid_summary["modular_data"]["per_size"])["fusion"]
  @test valid_fusion["status"] == "AVAILABLE"
  @test valid_fusion["isomorphism_classes"] == ["z2-ring"]
  @test getindex.(
    only(valid_fusion["branches"])["finite_size_quality_grade"]["evaluated_metrics"],
    "metric_id",
  ) == [
    "modular_s.verlinde_integer_error",
    "modular_s.verlinde_imaginary_residual",
    "modular_s.verlinde_negative_leakage",
  ]

  wrong_ids = fusion_branch(
    "fusion-wrong-id";
    metric_ids = (
      "modular_s.unrelated_integer_metric",
      "modular_s.verlinde_imaginary_residual",
      "modular_s.verlinde_negative_leakage",
    ),
  )
  wrong_id_summary = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[modular_s_binding(
      "modular-s.fusion-wrong-id", "branch-fusion-wrong-id";
      verlinde_branches = Any[wrong_ids],
    )],
  )
  wrong_id_fusion = only(wrong_id_summary["modular_data"]["per_size"])["fusion"]
  @test wrong_id_fusion["status"] == "UNRESOLVED"
  @test isempty(wrong_id_fusion["branches"])

  threshold_failure = fusion_branch(
    "fusion-threshold-failure"; integer_error = 0.2, integer_threshold = 0.1,
  )
  threshold_summary = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[modular_s_binding(
      "modular-s.fusion-threshold", "branch-fusion-threshold";
      verlinde_branches = Any[threshold_failure],
    )],
  )
  threshold_fusion = only(threshold_summary["modular_data"]["per_size"])["fusion"]
  @test threshold_fusion["status"] == "UNRESOLVED"
  @test isempty(threshold_fusion["branches"])

  conditioned_branch = fusion_branch(
    "fusion-conditioned"; matrix_role = "lowdin_conditioned",
  )
  conditioned_summary = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[modular_s_binding(
      "modular-s.fusion-conditioned", "branch-fusion-conditioned";
      verlinde_branches = Any[conditioned_branch],
    )],
  )
  conditioned_fusion = only(conditioned_summary["modular_data"]["per_size"])["fusion"]
  @test conditioned_fusion["status"] == "DIAGNOSTIC_ONLY"
  @test isempty(conditioned_fusion["branches"])
  @test getindex.(conditioned_fusion["diagnostic_only_branches"], "branch_id") ==
    ["fusion-conditioned"]

  multiple_classes = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[modular_s_binding(
      "modular-s.fusion-classes", "branch-fusion-classes";
      verlinde_branches = Any[
        fusion_branch("fusion-z2"; ring_class = "z2-ring"),
        fusion_branch("fusion-fibonacci"; ring_class = "fibonacci"),
      ],
    )],
  )
  ambiguous_fusion = only(multiple_classes["modular_data"]["per_size"])["fusion"]
  @test ambiguous_fusion["status"] == "AMBIGUOUS"
  @test ambiguous_fusion["isomorphism_classes"] == ["fibonacci", "z2-ring"]
  @test getindex.(ambiguous_fusion["branches"], "branch_id") ==
    ["fusion-fibonacci", "fusion-z2"]
end

@testset "Modular series distances replay from typed S and T matrices" begin
  s_left = modular_s_binding(
    "modular-s.replay-left", "branch-replay-left";
    size_id = "size-1", ground_id = "ground.size-1",
    size_metric_value = 4.0, N_sites = 16,
  )
  s_right = modular_s_binding(
    "modular-s.replay-right", "branch-replay-right";
    size_id = "size-2", ground_id = "ground.size-2",
  )
  t_left = unique_modular_t_binding(
    "modular-t.replay-left", "candidate-replay-left";
    size_id = "size-1", ground_id = "ground.size-1",
    size_metric_value = 4.0, N_sites = 16,
  )
  t_right = unique_modular_t_binding(
    "modular-t.replay-right", "candidate-replay-right";
    size_id = "size-2", ground_id = "ground.size-2",
  )
  unit_phase = Dict{String, Any}("real" => 1.0, "imag" => 0.0)
  identity_gauge = Dict{String, Any}(
    "row_permutation" => [1, 2], "column_permutation" => [1, 2],
    "row_phases" => Any[deepcopy(unit_phase), deepcopy(unit_phase)],
    "column_phases" => Any[deepcopy(unit_phase), deepcopy(unit_phase)],
  )
  series_data = Dict{String, Any}(
    "per_size_records" => Any[
      Dict{String, Any}(
        "size_id" => "size-1", "shape_family_id" => "square",
        "t_candidate_records" => Any[Dict{String, Any}(
          "candidate_id" => "candidate-replay-left",
          "shared_anyon_permutation" => [1, 2],
          "comparison_mode" => "DIRECT",
          "alignment_contract" => "shared_anyon_labeling_v1",
          "alignment_receipt_id" => "alignment.replay-left",
        )],
      ),
      Dict{String, Any}(
        "size_id" => "size-2", "shape_family_id" => "square",
        "t_candidate_records" => Any[Dict{String, Any}(
          "candidate_id" => "candidate-replay-right",
          "shared_anyon_permutation" => [1, 2],
          "comparison_mode" => "DIRECT",
          "alignment_contract" => "shared_anyon_labeling_v1",
          "alignment_receipt_id" => "alignment.replay-right",
        )],
      ),
    ],
    "t_tie_tolerance" => 1.0e-12,
    "s_comparisons" => Any[Dict{String, Any}(
      "left_size_id" => "size-1", "right_size_id" => "size-2",
      "matrix_role" => "blind_convention_aligned",
      "left_record_id" => "branch-replay-left",
      "right_record_id" => "branch-replay-right",
      "left_applied_gauge" => deepcopy(identity_gauge),
      "right_applied_gauge" => deepcopy(identity_gauge),
      "normalized_frobenius_distance" => 0.0,
    )],
    "t_comparisons" => Any[Dict{String, Any}(
      "left_size_id" => "size-1", "right_size_id" => "size-2",
      "left_candidate_id" => "candidate-replay-left",
      "right_candidate_id" => "candidate-replay-right",
      "shared_anyon_permutation" => [1, 2],
      "alignment_contract" => "shared_anyon_labeling_v1",
      "left_alignment_receipt_id" => "alignment.replay-left",
      "right_alignment_receipt_id" => "alignment.replay-right",
      "comparison_mode" => "DIRECT",
      "common_phase_treatment" => "IDENTIFIED_DIRECT",
      "applied_global_phase" => deepcopy(unit_phase),
      "removed_global_phase" => deepcopy(unit_phase),
      "phase_minimizer_status" => "NOT_APPLICABLE",
      "normalized_frobenius_distance" => 0.0,
      "status" => "UNIQUE", "tie_count" => 1,
    )],
  )
  s_by_size = Dict{String, Vector{Any}}(
    "size-1" => Any[s_left], "size-2" => Any[s_right],
  )
  t_by_size = Dict{String, Vector{Any}}(
    "size-1" => Any[t_left], "size-2" => Any[t_right],
  )
  @test isnothing(SummaryForTest.validate_modular_series_numeric_replay(
    series_data, s_by_size, t_by_size,
  ))
  wrong_s = deepcopy(series_data)
  only(wrong_s["s_comparisons"])["normalized_frobenius_distance"] = 123.0
  @test_throws ErrorException SummaryForTest.validate_modular_series_numeric_replay(
    wrong_s, s_by_size, t_by_size,
  )
  wrong_t = deepcopy(series_data)
  only(wrong_t["t_comparisons"])["normalized_frobenius_distance"] = 456.0
  @test_throws ErrorException SummaryForTest.validate_modular_series_numeric_replay(
    wrong_t, s_by_size, t_by_size,
  )

  tied_t_by_size = deepcopy(t_by_size)
  for (size_id, bindings) in tied_t_by_size
    candidate = deepcopy(only(only(bindings)["artifact"]["data"]["admissible_candidates"]))
    candidate["candidate_id"] *= "-alt"
    push!(only(bindings)["artifact"]["data"]["admissible_candidates"], candidate)
    only(bindings)["artifact"]["data"]["outcome"] = "AMBIGUOUS"
  end
  tied_data = deepcopy(series_data)
  for record in tied_data["per_size_records"]
    base = only(record["t_candidate_records"])
    alternate = deepcopy(base)
    alternate["candidate_id"] *= "-alt"
    alternate["alignment_receipt_id"] *= "-alt"
    push!(record["t_candidate_records"], alternate)
  end
  empty!(tied_data["t_comparisons"])
  for left_candidate in tied_data["per_size_records"][1]["t_candidate_records"],
      right_candidate in tied_data["per_size_records"][2]["t_candidate_records"]
    comparison = deepcopy(only(series_data["t_comparisons"]))
    comparison["left_candidate_id"] = left_candidate["candidate_id"]
    comparison["right_candidate_id"] = right_candidate["candidate_id"]
    comparison["left_alignment_receipt_id"] = left_candidate["alignment_receipt_id"]
    comparison["right_alignment_receipt_id"] = right_candidate["alignment_receipt_id"]
    comparison["status"] = "TIED"
    comparison["tie_count"] = 4
    push!(tied_data["t_comparisons"], comparison)
  end
  @test isnothing(SummaryForTest.validate_modular_series_numeric_replay(
    tied_data, s_by_size, tied_t_by_size,
  ))
  omitted_tie = deepcopy(tied_data)
  resize!(omitted_tie["t_comparisons"], 1)
  only(omitted_tie["t_comparisons"])["status"] = "UNIQUE"
  only(omitted_tie["t_comparisons"])["tie_count"] = 1
  @test_throws ErrorException SummaryForTest.validate_modular_series_numeric_replay(
    omitted_tie, s_by_size, tied_t_by_size,
  )
end

@testset "Modular series parent projection preserves every same-role S branch" begin
  branch_a = modular_s_binding(
    "modular-s.parent-a", "branch-parent-a";
    size_id = "size-1", ground_id = "ground.size-1",
    size_metric_value = 4.0, N_sites = 16,
  )
  branch_b = modular_s_binding(
    "modular-s.parent-b", "branch-parent-b";
    size_id = "size-1", ground_id = "ground.size-1",
    size_metric_value = 4.0, N_sites = 16,
  )
  records = Any[Dict{String, Any}(
    "size_id" => "size-1",
    "s_matrix_roles" => [
      "blind_convention_aligned", "blind_convention_aligned",
    ],
    "s_record_ids" => ["branch-parent-a", "branch-parent-b"],
    "t_candidate_ids" => String[],
    "fusion_ring_isomorphism_classes" => String[],
  )]
  s_by_size = Dict{String, Vector{Any}}(
    "size-1" => Any[branch_a, branch_b],
  )
  @test isnothing(SummaryForTest.validate_modular_series_parent_projection(
    records, s_by_size, Dict{String, Vector{Any}}(),
  ))
  omitted = deepcopy(records)
  pop!(only(omitted)["s_matrix_roles"])
  pop!(only(omitted)["s_record_ids"])
  @test_throws ErrorException SummaryForTest.validate_modular_series_parent_projection(
    omitted, s_by_size, Dict{String, Vector{Any}}(),
  )
end

@testset "campaign Modular routes bind the selected ground-space series" begin
  ground = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16; q = 1),
  ]))
  order_four = validated_summary(
    summary_metadata(["size-1"]);
    ground_space_series = ground,
    modular_routes = Any[modular_route_binding(ground)],
  )
  order_four_record = only(order_four["modular_data"]["per_size"])
  @test order_four_record["s"]["status"] == "INSUFFICIENT_DATA"
  @test order_four_record["t"]["status"] == "NOT_APPLICABLE"

  without_mes = validated_summary(
    summary_metadata(["size-1"]);
    ground_space_series = ground,
    modular_routes = Any[modular_route_binding(
      ground; route = "MAPPING_CLASS_WITHOUT_MES",
    )],
  )
  unresolved = only(without_mes["modular_data"]["per_size"])
  @test unresolved["s"]["status"] == "UNRESOLVED"
  @test unresolved["t"]["status"] == "UNRESOLVED"
  @test unresolved["fusion"]["status"] == "UNRESOLVED"

  size_one_t = unique_modular_t_binding(
    "modular-t.size-1", "candidate-size-1";
    size_id = "size-1", ground_id = "ground.size-1",
    size_metric_value = 4.0, N_sites = 16,
  )
  @test_throws ErrorException validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[modular_s_binding("modular-s.no-cross-mode", "branch-no-cross-mode")],
    modular_t = Any[unique_modular_t_binding(
      "modular-t.no-cross-mode", "candidate-no-cross-mode",
    )],
  )

  compatible_s = modular_s_binding(
    "modular-s.compatible", "branch-compatible",
  )
  compatible_t = unique_modular_t_binding(
    "modular-t.compatible", "candidate-compatible",
  )
  compatible_parents = Any[
    Dict{String, Any}(
      "artifact_type" => binding["artifact"]["artifact_type"],
      "artifact_id" => binding["artifact"]["artifact_id"],
      "path" => binding["path"],
      "sha256" => binding["sha256"],
    ) for binding in (compatible_s, compatible_t)
  ]
  compatible_series = summary_binding(summary_artifact(
    "modular-data-series-v1", "modular-series.compatible",
    Dict{String, Any}(
      "per_size_records" => Any[Dict{String, Any}(
        "size_id" => "size-2", "shape_family_id" => "square",
        "size_metric_value" => 5.0, "N_sites" => 25,
        "s_status" => "AVAILABLE",
        "s_matrix_roles" => ["blind_convention_aligned"],
        "s_record_ids" => ["branch-compatible"],
        "t_status" => "AVAILABLE",
        "t_candidate_ids" => ["candidate-compatible"],
        "t_candidate_records" => Any[Dict{String, Any}(
          "candidate_id" => "candidate-compatible",
          "shared_anyon_permutation" => [1, 2],
          "comparison_mode" => "DIRECT",
          "alignment_contract" => "shared_anyon_labeling_v1",
          "alignment_receipt_id" => "alignment.compatible",
        )],
        "fusion_status" => "INSUFFICIENT_DATA",
        "fusion_ring_isomorphism_classes" => String[],
      )],
      "s_comparisons" => Any[], "t_comparisons" => Any[],
      "t_unresolved_pairs" => Any[], "t_tie_tolerance" => 1.0e-12,
      "fusion_comparisons" => Any[Dict{String, Any}(
        "shape_family_id" => "square",
        "per_size_classes" => Any[Dict{String, Any}(
          "size_id" => "size-2", "fusion_ring_isomorphism_classes" => String[],
        )],
        "common_canonical_classes" => String[],
        "omitted_sizes" => Any[Dict{String, Any}(
          "size_id" => "size-2", "reason" => "no canonical fusion class",
        )],
        "status" => "INSUFFICIENT_DATA",
      )],
      "size_metric" => "shortest_noncontractible_cycle",
      "shape_family_handling" => "SEPARATE_COMPARISONS",
      "outcome" => "INSUFFICIENT_DATA",
      "limitations" => sort!([
        "cross-size comparison requires at least two sizes",
        "no compatible cross-size S comparison is available",
        "no compatible cross-size T comparison is available",
        "fusion comparison requires class evidence at two or more compatible sizes",
        "T comparison never uses independent row or column phases",
        "matrix entries are not extrapolated to the thermodynamic limit",
        "fusion data are compared only by canonical ring isomorphism class",
      ]),
    );
    parents = compatible_parents,
  ))
  compatibility_parents = vcat(compatible_parents, Any[Dict{String, Any}(
    "artifact_type" => compatible_series["artifact"]["artifact_type"],
    "artifact_id" => compatible_series["artifact"]["artifact_id"],
    "path" => compatible_series["path"],
    "sha256" => compatible_series["sha256"],
  )])
  compatibility_validation = summary_binding(summary_artifact(
    "validation-report-v1", "validation.compatible-s-t",
    Dict{String, Any}(
      "outcome" => "PASS",
      "checks" => Any[Dict{String, Any}(
        "check_id" => "modular_s_t_basis_compatibility_v1",
        "status" => "PASS",
        "observed" => Dict{String, Any}(
          "basis_contract" => "shared_anyon_labeling_and_single_global_t_phase_v1",
          "series_artifact_id" => "modular-series.compatible",
          "s_artifact_ids" => ["modular-s.compatible"],
          "t_artifact_ids" => ["modular-t.compatible"],
          "per_size_records" => Any[Dict{String, Any}(
            "size_id" => "size-2",
            "s_record_ids" => ["branch-compatible"],
            "t_candidate_ids" => ["candidate-compatible"],
            "t_candidate_records" => Any[Dict{String, Any}(
              "candidate_id" => "candidate-compatible",
              "shared_anyon_permutation" => [1, 2],
              "comparison_mode" => "DIRECT",
              "alignment_contract" => "shared_anyon_labeling_v1",
              "alignment_receipt_id" => "alignment.compatible",
            )],
          )],
        ),
      )],
      "cross_file_checks_passed" => true,
    );
    parents = compatibility_parents,
  ))
  compatible_both = validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[compatible_s], modular_t = Any[compatible_t],
    modular_data_series = compatible_series,
    evidence_validation = compatibility_validation,
  )
  compatible_record = only(compatible_both["modular_data"]["per_size"])
  @test compatible_record["s"]["status"] == "AVAILABLE"
  @test compatible_record["t"]["status"] == "AVAILABLE"
  tampered_compatibility = deepcopy(compatibility_validation)
  only(only(tampered_compatibility["artifact"]["data"]["checks"])[
    "observed"
  ]["per_size_records"])["t_candidate_ids"] = ["different-candidate"]
  @test_throws ErrorException validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[compatible_s], modular_t = Any[compatible_t],
    modular_data_series = compatible_series,
    evidence_validation = tampered_compatibility,
  )
  tampered_alignment = deepcopy(compatibility_validation)
  only(only(only(tampered_alignment["artifact"]["data"]["checks"])[
    "observed"
  ]["per_size_records"])["t_candidate_records"])[
    "shared_anyon_permutation"
  ] = [2, 1]
  @test_throws ErrorException validated_summary(
    summary_metadata(["size-2"]);
    modular_s = Any[compatible_s], modular_t = Any[compatible_t],
    modular_data_series = compatible_series,
    evidence_validation = tampered_alignment,
  )
  @test_throws ErrorException validated_summary(
    summary_metadata(["size-1"]);
    ground_space_series = ground,
    modular_t = Any[size_one_t],
    modular_routes = Any[modular_route_binding(ground)],
  )

  t_only = validated_summary(
    summary_metadata(["size-1"]);
    ground_space_series = ground,
    modular_t = Any[size_one_t],
    modular_routes = Any[modular_route_binding(
      ground; route = "ORDER_6_MAPPING_CLASS_COMPOSITE",
    )],
  )
  t_only_record = only(t_only["modular_data"]["per_size"])
  @test t_only_record["s"]["status"] == "NOT_APPLICABLE"
  @test t_only_record["t"]["status"] == "AVAILABLE"

  size_one_s = modular_s_binding(
    "modular-s.size-1", "branch-size-1";
    size_id = "size-1", ground_id = "ground.size-1",
    size_metric_value = 4.0, N_sites = 16,
  )
  @test_throws ErrorException validated_summary(
    summary_metadata(["size-1"]);
    ground_space_series = ground,
    modular_s = Any[size_one_s],
    modular_t = Any[size_one_t],
    modular_routes = Any[modular_route_binding(
      ground;
      expected_outputs = [
        "modular-s-v1", "modular-t-v1", "validation-report-v1",
      ],
    )],
  )

  other_ground = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16; q = 1),
  ]; artifact_id = "ground-series.other"))
  wrong_route = modular_route_binding(other_ground)
  @test_throws ErrorException validated_summary(
    summary_metadata(["size-1"]);
    ground_space_series = ground,
    modular_routes = Any[wrong_route],
  )
end

end
