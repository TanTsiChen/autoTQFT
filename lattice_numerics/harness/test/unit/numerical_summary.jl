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

function validation_binding(bindings; checks = Any[Dict{String, Any}(
  "check_id" => "scientific-parent-closure",
  "status" => "PASS",
)])
  parents = Any[
    summary_parent(
      binding["artifact"]["artifact_type"], binding["artifact"]["artifact_id"];
      path = binding["path"],
    ) for binding in bindings
  ]
  artifact = summary_artifact(
    "validation-report-v1",
    "validation.summary-test",
    Dict{String, Any}(
      "outcome" => "PASS",
      "checks" => checks,
      "cross_file_checks_passed" => true,
    );
    parents = parents,
  )
  return summary_binding(artifact)
end

function validated_summary(metadata; kwargs...)
  options = Dict{Symbol, Any}(key => value for (key, value) in pairs(kwargs))
  scientific = Any[]
  for key in (:ground_space_series, :finite_size_scaling, :modular_data_series)
    binding = get(options, key, nothing)
    binding === nothing || push!(scientific, binding)
  end
  for key in (:modular_s, :modular_t, :modular_routes)
    append!(scientific, get(options, key, Any[]))
  end
  haskey(options, :evidence_validation) || isempty(scientific) ||
    (options[:evidence_validation] = validation_binding(scientific))
  return RAW_ASSEMBLE_SUMMARY(metadata; options...)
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
    (q == 1 || gap === nothing || gap <= 0 ? nothing : splitting / gap) : ratio
  upper_value = ratio_upper === :auto ?
    (q == 1 || gap_lower === nothing || gap_lower <= 0 ? nothing : splitting_upper / gap_lower) : ratio_upper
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

function ground_series_from_specs(specs; artifact_id = "ground-series.test", scaling_id = nothing)
  parents = scaling_id === nothing ? Any[] : Any[
    summary_parent("finite-size-scaling-v1", scaling_id),
  ]
  return summary_artifact(
    "ground-space-series-v1",
    artifact_id,
    Dict{String, Any}(
      "size_points" => Any[spec.point for spec in specs],
      "per_size_metrics" => Any[spec.metric for spec in specs],
      "dimension_consistency" => "EXACT_ACROSS_SIZES",
      "finite_size_scaling_artifact_id" => scaling_id,
      "outcome" => "STABLE",
      "evidence_grade" => length(specs) >= 2 ? "WEAK" : "INCONCLUSIVE",
    );
    parents = parents,
  )
end

function scaling_binding(; status = "TREND_ONLY", estimate = nothing, interval = nothing)
  artifact = summary_artifact(
    "finite-size-scaling-v1",
    "finite-scaling.test",
    Dict{String, Any}(
      "size_metric" => "shortest_noncontractible_cycle",
      "shape_family_modeling" => "SEPARATE_FITS",
      "quantities" => Any[Dict{String, Any}(
        "quantity_id" => "width_to_gap_ratio",
        "selected_fit" => estimate === nothing ? nothing : "linear_inverse_size",
        "thermodynamic_estimate" => estimate,
        "confidence_interval" => interval,
        "model_spread" => 0.2,
        "bootstrap_or_resampling" => "full parent detail",
        "leave_one_out" => Dict{String, Any}(
          "status" => "STABLE",
          "maximum_estimate_shift" => 0.01,
          "conclusion_changed" => false,
        ),
        "extrapolation_status" => status,
        "limitations" => ["finite-size estimate"],
      )],
      "outcome" => status,
    ),
  )
  return summary_binding(artifact)
end

function complex_matrix(values)
  return Dict{String, Any}(
    "real" => [[Float64(real(value)) for value in row] for row in values],
    "imag" => [[Float64(imag(value)) for value in row] for row in values],
  )
end

function modular_t_binding(
  artifact_id, candidate_ids;
  size_id = "size-1", ground_id = "ground.size-1",
  shape_family_id = "square", size_metric_value = 4.0, N_sites = 16,
  outcome = length(candidate_ids) == 1 ? "UNIQUELY_IDENTIFIED" : "AMBIGUOUS",
)
  parent = summary_parent("ground-space-v1", ground_id)
  candidates = Any[
    Dict{String, Any}(
      "candidate_id" => candidate_id,
      "matrix" => complex_matrix(index == 1 ?
        [[1.0 + 0im, 0im], [0im, 0.0 + 1im]] :
        [[1.0 + 0im, 0im], [0im, -1.0 + 0im]]),
      "vacuum_label_status" => "IDENTIFIED",
    ) for (index, candidate_id) in enumerate(candidate_ids)
  ]
  artifact = summary_artifact(
    "modular-t-v1",
    artifact_id,
    Dict{String, Any}(
      "outcome" => outcome,
      "admissible_candidates" => candidates,
      "common_phase_status" => "IDENTIFIED",
    );
    parents = Any[parent],
    status = outcome == "AMBIGUOUS" ? "AMBIGUOUS" : "COMPLETED",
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
  route;
  artifact_id = "modular-route.test",
  ground_series_id = "ground-series.test",
  expected_outputs = [
    "mapping-class-operator-v1", "modular-t-v1", "validation-report-v1",
  ],
)
  artifact = summary_artifact(
    "modular-route-v1",
    artifact_id,
    Dict{String, Any}(
      "route" => route,
      "outcome" => "SELECTED",
      "expected_outputs" => expected_outputs,
    );
    parents = Any[summary_parent("ground-space-series-v1", ground_series_id)],
  )
  return summary_binding(artifact)
end

function fusion_metric(metric_id, observed; threshold = 1.0e-8)
  return Dict{String, Any}(
    "metric_id" => metric_id,
    "status" => "PASS",
    "observed" => observed,
    "threshold" => threshold,
    "operator" => "LE",
  )
end

function fusion_branch(branch_id; ring_class = "z2-ring", survives = true)
  error_value = survives ? 0.0 : 1.0
  metrics = Any[
    fusion_metric("modular_s.verlinde_integer_error", error_value),
    fusion_metric("modular_s.verlinde_imaginary_residual", 0.0),
    fusion_metric("modular_s.verlinde_negative_leakage", 0.0),
  ]
  return Dict{String, Any}(
    "branch_id" => branch_id,
    "branch_status" => "SURVIVES",
    "evaluated_matrix_role" => "blind_convention_aligned",
    "vacuum_index" => 0,
    "identity_object" => 0,
    "rounded_fusion_table" => Any[
      Any[Any[1, 0], Any[0, 1]],
      Any[Any[0, 1], Any[1, 0]],
    ],
    "conjugation_map" => [0, 1],
    "fusion_ring_isomorphism_class" => ring_class,
    "finite_size_quality_grade" => Dict{String, Any}("evaluated_metrics" => metrics),
    "denominator_minimum" => 0.5,
    "denominator_safety_threshold" => 1.0e-8,
    "nearest_integer_error" => error_value,
    "imaginary_residual" => 0.0,
    "negative_leakage" => 0.0,
    "associativity_status" => "PASS",
    "commutativity_status" => "PASS",
    "conjugation_consistency_status" => "PASS",
  )
end

function modular_s_binding(
  artifact_id, branch_pair_id;
  size_id = "size-1", ground_id = "ground.size-1",
  shape_family_id = "square", size_metric_value = 4.0, N_sites = 16,
  quality_status = "PASS", alignment_status = "UNIQUE",
  matrix = complex_matrix([[1.0 + 0im, 0im], [0im, -1.0 + 0im]]),
  verlinde_branches = Any[],
)
  parent = summary_parent("ground-space-v1", ground_id)
  artifact = summary_artifact(
    "modular-s-v2",
    artifact_id,
    Dict{String, Any}(
      "branch_pair" => Dict{String, Any}(
        "branch_pair_id" => branch_pair_id,
        "pairing_status" => "BLIND_VALID",
        "common_ground_space" => deepcopy(parent),
      ),
      "matrix_records" => Dict{String, Any}(
        "blind_convention_aligned" => Dict{String, Any}(
          "matrix" => matrix,
          "transformation_replay_status" => "PASS",
        ),
      ),
      "blind_alignment_receipt" => Dict{String, Any}(
        "status" => alignment_status,
        "alignment_replay_status" => "PASS",
      ),
      "quality_evaluations" => Any[Dict{String, Any}(
        "matrix_role" => "blind_convention_aligned",
        "status" => "PASS",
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

@testset "compact source registry and envelope API" begin
  ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  summary = validated_summary(summary_metadata(); ground_space_series = ground)
  @test Set(keys(summary["sources"])) == Set([
    "ground-series.test", "validation.summary-test",
  ])
  @test summary["sources"]["ground-series.test"] == summary_parent(
    "ground-space-series-v1", "ground-series.test",
  )
  record = only(summary["ground_state_degeneracy"]["per_size"])
  @test Set(keys(record)) == Set([
    "size_id", "L1", "L2", "N_sites", "size_metric_value", "shape_family_id",
    "degeneracy", "splitting_to_gap_ratio", "splitting_to_gap_ratio_upper",
    "status", "source_id", "source_locator",
  ])
  @test record["source_id"] == "ground-series.test"
  @test record["source_locator"] == "/data/per_size_metrics/0"
  envelope = SummaryForTest.assemble_numerical_validation_summary_artifact(
    summary_metadata();
    ground_space_series = ground,
    evidence_validation = validation_binding([ground]),
    envelope_metadata = Dict{String, Any}("method" => "ed"),
  )
  @test envelope["data"]["sources"] == summary["sources"]
  @test Set(String(parent["artifact_id"]) for parent in envelope["parent_artifacts"]) ==
    Set(keys(envelope["data"]["sources"]))
end

@testset "q=1 and unavailable gaps remain explicit" begin
  q1 = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16; q = 1, ratio = 4.0, ratio_upper = 5.0),
  ]))
  q1_record = only(validated_summary(
    summary_metadata(); ground_space_series = q1,
  )["ground_state_degeneracy"]["per_size"])
  @test q1_record["degeneracy"] == 1
  @test q1_record["splitting_to_gap_ratio"] === nothing
  @test q1_record["status"] == "NOT_APPLICABLE"
  @test !haskey(q1_record, "splitting_to_gap_ratio_upper")

  no_gap = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16; gap = nothing, ratio = nothing, ratio_upper = nothing),
  ]))
  no_gap_record = only(validated_summary(
    summary_metadata(); ground_space_series = no_gap,
  )["ground_state_degeneracy"]["per_size"])
  @test no_gap_record["splitting_to_gap_ratio"] === nothing
  @test no_gap_record["status"] == "INSUFFICIENT_DATA"

  nonpositive = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16; gap = 0.0, ratio = nothing, ratio_upper = nothing),
  ]))
  nonpositive_record = only(validated_summary(
    summary_metadata(); ground_space_series = nonpositive,
  )["ground_state_degeneracy"]["per_size"])
  @test nonpositive_record["splitting_to_gap_ratio"] === nothing
  @test nonpositive_record["status"] == "UNRESOLVED"
end

@testset "ground ratios replay without duplicated sequences or fit diagnostics" begin
  specs = [
    ground_spec("size-2", 5.0, 25; splitting = 0.1, gap = 2.0, splitting_upper = 0.12, gap_lower = 1.5),
    ground_spec("size-1", 4.0, 16; splitting = 0.2, gap = 2.0, splitting_upper = 0.3, gap_lower = 1.5),
  ]
  scaling = scaling_binding()
  ground = summary_binding(ground_series_from_specs(specs; scaling_id = "finite-scaling.test"))
  summary = validated_summary(
    summary_metadata(["size-1", "size-2"]);
    ground_space_series = ground,
    finite_size_scaling = scaling,
  )
  records = summary["ground_state_degeneracy"]["per_size"]
  @test [record["size_id"] for record in records] == ["size-1", "size-2"]
  @test [record["splitting_to_gap_ratio"] for record in records] == [0.1, 0.05]
  dependence = summary["ground_state_degeneracy"]["size_dependence"]
  @test dependence["shape_family_handling"] == "SEPARATE"
  @test dependence["ratio_trend_status"] == "TREND_ONLY"
  @test dependence["selected_fit"] === nothing
  @test !haskey(dependence, "degeneracy_sequence")
  @test !haskey(dependence, "ratio_sequence")
  @test !haskey(dependence, "shape_family_series")
  @test !haskey(dependence, "bootstrap_or_resampling")
  @test !haskey(dependence, "leave_one_out")
  @test !haskey(dependence, "model_spread")

  bad = deepcopy(ground)
  bad["artifact"]["data"]["per_size_metrics"][1]["width_to_gap_ratio"] = 0.9
  @test_throws ErrorException validated_summary(
    summary_metadata(["size-1", "size-2"]);
    ground_space_series = bad,
    finite_size_scaling = scaling,
  )
end

@testset "unique and ambiguous S retain IDs without matrix duplication" begin
  ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  unique_s = modular_s_binding("modular-s.one", "s.branch.1")
  unique_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [unique_s],
  )
  unique_projection = only(unique_summary["modular_data"]["per_size"])["s"]
  @test unique_projection["status"] == "AVAILABLE"
  @test unique_projection["branch_ids"] == ["s.branch.1"]
  @test unique_projection["representative_matrix"] !== nothing
  @test only(unique_projection["matrix_refs"]) == Dict{String, Any}(
    "source_id" => "modular-s.one",
    "source_locator" => "/data/matrix_records/blind_convention_aligned/matrix",
  )
  @test !haskey(unique_projection, "quality_evaluation")

  second_s = modular_s_binding(
    "modular-s.two", "s.branch.2";
    matrix = complex_matrix([[1.0 + 0im, 0im], [0im, 1.0 + 0im]]),
  )
  ambiguous_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [unique_s, second_s],
  )
  ambiguous = only(ambiguous_summary["modular_data"]["per_size"])["s"]
  @test ambiguous["status"] == "AMBIGUOUS"
  @test ambiguous["branch_ids"] == ["s.branch.1", "s.branch.2"]
  @test ambiguous["representative_matrix"] === nothing
  @test length(ambiguous["matrix_refs"]) == 2
end

@testset "T is independently reportable when joint S/T compatibility is unresolved" begin
  ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  s = modular_s_binding("modular-s.one", "s.branch.1")
  t = modular_t_binding("modular-t.one", ["t.1"])
  summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [s], modular_t = [t],
  )
  modular = summary["modular_data"]
  @test modular["joint_st_compatibility"] == "UNRESOLVED"
  @test only(modular["per_size"])["s"]["status"] == "AVAILABLE"
  @test only(modular["per_size"])["t"]["status"] == "AVAILABLE"

  ambiguous_t = modular_t_binding("modular-t.many", ["t.1", "t.2", "t.3"])
  ambiguous_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_t = [ambiguous_t],
  )
  projection = only(ambiguous_summary["modular_data"]["per_size"])["t"]
  @test projection["status"] == "AMBIGUOUS"
  @test projection["candidate_ids"] == ["t.1", "t.2", "t.3"]
  @test projection["representative_matrix"] === nothing
  @test length(projection["matrix_refs"]) == 3
end

@testset "mapping-class-without-MES route authorizes independent T" begin
  ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  route = modular_route_binding("MAPPING_CLASS_WITHOUT_MES")
  t = modular_t_binding("modular-t.mapping-class", ["t.mapping-class"])
  summary = validated_summary(
    summary_metadata();
    ground_space_series = ground,
    modular_t = [t],
    modular_routes = [route],
  )
  modular = only(summary["modular_data"]["per_size"])
  @test modular["s"]["status"] == "NOT_APPLICABLE"
  @test modular["t"]["status"] == "AVAILABLE"
  @test modular["fusion"]["status"] == "NOT_APPLICABLE"

  missing_t = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_routes = [route],
  )
  @test only(missing_t["modular_data"]["per_size"])["t"]["status"] ==
    "INSUFFICIENT_DATA"
end

@testset "fusion projection is sparse and quality-gated" begin
  ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  s = modular_s_binding(
    "modular-s.fusion", "s.branch.1";
    verlinde_branches = Any[
      fusion_branch("fusion.good"),
      fusion_branch("fusion.rejected"; survives = false),
    ],
  )
  summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [s],
  )
  fusion = only(summary["modular_data"]["per_size"])["fusion"]
  @test fusion["status"] == "AVAILABLE"
  @test fusion["branch_ids"] == ["fusion.good"]
  @test fusion["isomorphism_classes"] == ["z2-ring"]
  @test length(fusion["nonzero_rule_sets"]) == 1
  @test length(only(fusion["nonzero_rule_sets"])["rules"]) == 4
  @test !haskey(fusion, "rounded_fusion_table")
  @test !occursin("rounded_fusion_table", repr(fusion["nonzero_rule_sets"]))
  @test only(fusion["table_refs"])["source_locator"] ==
    "/data/verlinde_branches/0/rounded_fusion_table"
end

@testset "largest validation-ready size is presentation representative" begin
  specs = [
    ground_spec("size-1", 4.0, 16),
    ground_spec("size-2", 5.0, 25),
    ground_spec("rect-1", 4.5, 20; family = "rectangle", L1 = 4, L2 = 5),
  ]
  ground = summary_binding(ground_series_from_specs(specs))
  s1 = modular_s_binding("modular-s.small", "s.small")
  s2 = modular_s_binding(
    "modular-s.large", "s.large";
    size_id = "size-2", ground_id = "ground.size-2", size_metric_value = 5.0, N_sites = 25,
  )
  sr = modular_s_binding(
    "modular-s.rect", "s.rect";
    size_id = "rect-1", ground_id = "ground.rect-1",
    shape_family_id = "rectangle", size_metric_value = 4.5, N_sites = 20,
  )
  summary = validated_summary(
    summary_metadata(["size-1", "size-2", "rect-1"]);
    ground_space_series = ground,
    modular_s = [s1, s2, sr],
  )
  representatives = Dict(
    item["shape_family_id"] => item["size_id"]
    for item in summary["modular_data"]["representative_sizes"]
  )
  @test representatives == Dict("rectangle" => "rect-1", "square" => "size-2")
end

@testset "source firewall and non-finite values fail closed" begin
  ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  benchmark = deepcopy(ground)
  benchmark["artifact"]["artifact_type"] = "benchmark-report-v1"
  benchmark["artifact"]["schema_version"] = "benchmark-report-v1"
  @test_throws ErrorException validated_summary(
    summary_metadata(); ground_space_series = benchmark,
  )

  nonfinite = deepcopy(ground)
  nonfinite["artifact"]["data"]["size_points"][1]["size_metric_value"] = Inf
  @test_throws ErrorException validated_summary(
    summary_metadata(); ground_space_series = nonfinite,
  )
end

function compact_series_data()
  return Dict{String, Any}(
    "per_size_records" => Any[
      Dict{String, Any}(
        "size_id" => "size-1", "shape_family_id" => "square",
        "size_metric_value" => 4.0, "N_sites" => 16,
        "s_status" => "AVAILABLE",
        "s_matrix_roles" => ["blind_convention_aligned"],
        "s_record_ids" => ["s.small"],
        "t_status" => "AVAILABLE",
        "t_candidate_ids" => ["t.small"],
        "t_candidate_records" => Any[Dict{String, Any}(
          "candidate_id" => "t.small",
          "anyon_permutation" => [1, 2],
          "canonical_label_order" => ["vacuum", "anyon"],
          "comparison_mode" => "DIRECT",
        )],
        "fusion_status" => "AVAILABLE",
        "fusion_ring_isomorphism_classes" => ["z2-ring"],
      ),
      Dict{String, Any}(
        "size_id" => "size-2", "shape_family_id" => "square",
        "size_metric_value" => 5.0, "N_sites" => 25,
        "s_status" => "AVAILABLE",
        "s_matrix_roles" => ["blind_convention_aligned"],
        "s_record_ids" => ["s.large"],
        "t_status" => "AVAILABLE",
        "t_candidate_ids" => ["t.large"],
        "t_candidate_records" => Any[Dict{String, Any}(
          "candidate_id" => "t.large",
          "anyon_permutation" => [2, 1],
          "canonical_label_order" => ["vacuum", "anyon"],
          "comparison_mode" => "DIRECT",
        )],
        "fusion_status" => "AVAILABLE",
        "fusion_ring_isomorphism_classes" => ["z2-ring"],
      ),
    ],
    "size_dependence" => Any[Dict{String, Any}(
      "shape_family_id" => "square",
      "reference_size_id" => "size-2",
      "rows" => Any[Dict{String, Any}(
        "size_id" => "size-1",
        "s_status" => "COMPARED",
        "s_distance" => 0.04,
        "t_status" => "UNRESOLVED",
        "t_distance" => nothing,
        "t_alignment" => nothing,
        "fusion_class_status" => "STABLE",
        "common_fusion_classes" => ["z2-ring"],
        "status" => "PARTIAL",
      )],
      "status" => "PARTIAL",
    )],
    "size_metric" => "shortest_noncontractible_cycle",
    "shape_family_handling" => "SEPARATE_COMPARISONS",
    "outcome" => "STABLE",
    "limitations" => String[],
  )
end

@testset "compact Modular series validation is O(N) and lightweight" begin
  data = compact_series_data()
  @test SummaryForTest.validate_modular_data_series_semantics(data)
  artifact = summary_artifact("modular-data-series-v1", "modular-series.test", data)
  @test SummaryForTest.validate_modular_data_series_closure(artifact, Any[])

  too_many = deepcopy(data)
  push!(too_many["size_dependence"][1]["rows"], deepcopy(
    too_many["size_dependence"][1]["rows"][1],
  ))
  too_many["size_dependence"][1]["rows"][2]["size_id"] = "size-2"
  @test_throws ErrorException SummaryForTest.validate_modular_data_series_semantics(too_many)

  missing_alignment = deepcopy(data)
  row = missing_alignment["size_dependence"][1]["rows"][1]
  row["t_status"] = "COMPARED"
  row["t_distance"] = 0.1
  @test_throws ErrorException SummaryForTest.validate_modular_data_series_semantics(missing_alignment)

  aligned = deepcopy(data)
  aligned_row = aligned["size_dependence"][1]["rows"][1]
  aligned_row["t_status"] = "COMPARED"
  aligned_row["t_distance"] = 0.0
  aligned_row["t_alignment"] = Dict{String, Any}(
    "shape_family_id" => "square",
    "reference_size_id" => "size-2",
    "size_id" => "size-1",
    "size_candidate_id" => "t.small",
    "reference_candidate_id" => "t.large",
    "size_permutation" => [1, 2],
    "reference_permutation" => [2, 1],
    "canonical_label_order" => ["vacuum", "anyon"],
    "comparison_mode" => "DIRECT",
    "common_phase_treatment" => "IDENTIFIED_DIRECT",
    "applied_global_phase" => Dict{String, Any}("real" => 1.0, "imag" => 0.0),
    "phase_minimizer_status" => "NOT_APPLICABLE",
    "normalized_frobenius_distance" => 0.0,
    "status" => "COMPARED",
  )
  @test SummaryForTest.validate_modular_data_series_semantics(aligned)
end

end
