module NumericalSummaryTests

using SHA
using Test
import JSON3

const HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
const REPOSITORY_ROOT = normpath(joinpath(HARNESS_ROOT, "..", ".."))

module SummaryHarness
const SUMMARY_HARNESS_ROOT = normpath(joinpath(@__DIR__, "..", ".."))
include(joinpath(SUMMARY_HARNESS_ROOT, "src", "campaign", "SpectrumMetrics.jl"))
include(joinpath(SUMMARY_HARNESS_ROOT, "src", "campaign", "LowEnergyManifoldCandidates.jl"))
include(joinpath(SUMMARY_HARNESS_ROOT, "src", "reporting", "NumericalSummary.jl"))
end

module ArtifactValidationHarness
const ARTIFACT_VALIDATION_REPOSITORY_ROOT = normpath(joinpath(@__DIR__, "..", "..", "..", ".."))
include(joinpath(
  ARTIFACT_VALIDATION_REPOSITORY_ROOT,
  "lattice_numerics", "tools", "validate_artifact.jl",
))
end

const SummaryForTest = SummaryHarness.NumericalSummary
const ArtifactValidationForTest = ArtifactValidationHarness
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

function materialize_summary_binding!(binding, directory)
  artifact_id = String(binding["artifact"]["artifact_id"])
  path = joinpath(directory, "$(artifact_id).json")
  bytes = JSON3.write(binding["artifact"]) * "\n"
  write(path, bytes)
  binding["path"] = replace(relpath(path, REPOSITORY_ROOT), '\\' => '/')
  binding["sha256"] = bytes2hex(sha256(codeunits(bytes)))
  return binding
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
  for key in (:modular_s, :modular_t, :modular_routes, :fusion_rules)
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
  coverage = "COMPLETE_FINITE_SPACE",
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
      "sector_coverage_status" => coverage,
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
    "finite_size_quality_grade" => Dict{String, Any}(
      "grade" => "FINITE_SIZE_ACCEPTABLE", "evaluated_metrics" => metrics,
    ),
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
  quality_status = "PASS", alignment_status = "ALIGNED",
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
        "conditioning" => Dict{String, Any}("status" => "ACCEPTABLE"),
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
      "verlinde_enumeration_receipt" => Dict{String, Any}(
        "status" => "COMPLETE",
        "enumeration_complete" => true,
      ),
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

function legacy_modular_s_binding(
  artifact_id;
  size_id = "size-1", ground_id = "ground.size-1",
  shape_family_id = "square", size_metric_value = 4.0, N_sites = 16,
)
  artifact = summary_artifact(
    "modular-s-v1",
    artifact_id,
    Dict{String, Any}(
      "result_matrix" => complex_matrix([[1.0 + 0im, 0im], [0im, -1.0 + 0im]]),
      "quality_status" => "PASS",
    );
    parents = Any[summary_parent("ground-space-v1", ground_id)],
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
  nonpositive_ground = validated_summary(
    summary_metadata(); ground_space_series = nonpositive,
  )["ground_state_degeneracy"]
  nonpositive_record = only(nonpositive_ground["per_size"])
  @test nonpositive_record["splitting_to_gap_ratio"] === nothing
  @test nonpositive_record["status"] == "UNRESOLVED"
  @test "some ground-state results lack enough evidence for a complete comparison" in
    nonpositive_ground["size_dependence"]["limitations"]
  @test all(
    limitation -> !occursin("sector coverage is incomplete", limitation),
    nonpositive_ground["size_dependence"]["limitations"],
  )
end

@testset "ground projection respects sector coverage before candidate dimension" begin
  low_energy = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16; coverage = "LOW_ENERGY_COVERED"),
  ]))
  low_energy_record = only(validated_summary(
    summary_metadata(); ground_space_series = low_energy,
  )["ground_state_degeneracy"]["per_size"])
  @test low_energy_record["status"] == "REPORTED"
  @test low_energy_record["splitting_to_gap_ratio"] == 0.1

  incomplete = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16; coverage = "INCOMPLETE"),
  ]))
  incomplete_ground = validated_summary(
    summary_metadata(); ground_space_series = incomplete,
  )["ground_state_degeneracy"]
  incomplete_record = only(incomplete_ground["per_size"])
  @test incomplete_record["status"] == "INSUFFICIENT_DATA"
  @test incomplete_record["splitting_to_gap_ratio"] === nothing
  @test !haskey(incomplete_record, "splitting_to_gap_ratio_upper")
  @test incomplete_ground["status"] == "PARTIAL"
  @test incomplete_ground["size_dependence"]["degeneracy_consistency"] == "UNRESOLVED"

  unresolved = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16; coverage = "UNRESOLVED"),
  ]))
  unresolved_ground = validated_summary(
    summary_metadata(); ground_space_series = unresolved,
  )["ground_state_degeneracy"]
  @test only(unresolved_ground["per_size"])["status"] == "UNRESOLVED"
  @test unresolved_ground["size_dependence"]["status"] == "UNRESOLVED"

  mixed = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16),
    ground_spec("size-2", 5.0, 25; coverage = "INCOMPLETE"),
  ]))
  mixed_ground = validated_summary(
    summary_metadata(["size-1", "size-2"]); ground_space_series = mixed,
  )["ground_state_degeneracy"]
  @test mixed_ground["status"] == "PARTIAL"
  @test mixed_ground["size_dependence"]["status"] == "INSUFFICIENT_DATA"
  @test mixed_ground["size_dependence"]["degeneracy_consistency"] == "UNRESOLVED"

  q1_unexcluded = summary_binding(ground_series_from_specs([
    ground_spec(
      "size-1", 4.0, 16; q = 1, excluded = false,
      coverage = "LOW_ENERGY_COVERED",
    ),
  ]))
  q1_ground = validated_summary(
    summary_metadata(); ground_space_series = q1_unexcluded,
  )["ground_state_degeneracy"]
  q1_record = only(q1_ground["per_size"])
  @test q1_record["status"] == "INSUFFICIENT_DATA"
  @test q1_record["splitting_to_gap_ratio"] === nothing
  @test "some ground-state results lack enough evidence for a complete comparison" in
    q1_ground["size_dependence"]["limitations"]
  @test all(
    limitation -> !occursin("sector coverage is incomplete", limitation),
    q1_ground["size_dependence"]["limitations"],
  )

  parent_output_root = joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics", "work", "source-test", "ed", "test-run", "outputs",
  )
  mkpath(parent_output_root)
  mktempdir(parent_output_root; prefix = "ground-coverage-closure-") do artifact_directory
    materialize_summary_binding!(q1_unexcluded, artifact_directory)
    validation = validation_binding([q1_unexcluded])
    only(validation["artifact"]["parent_artifacts"])["sha256"] = q1_unexcluded["sha256"]
    materialize_summary_binding!(validation, artifact_directory)
    envelope = SummaryForTest.assemble_numerical_validation_summary_artifact(
      summary_metadata();
      ground_space_series = q1_unexcluded,
      evidence_validation = validation,
    )
    @test ArtifactValidationForTest.validate_numerical_summary_artifact(
      envelope, REPOSITORY_ROOT,
    )
    @test ArtifactValidationForTest.LatticeNumericsHarness.validate_numerical_summary_closure(
      envelope; repository_root = REPOSITORY_ROOT,
    )
  end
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

@testset "physical metadata orders numeric-looking size IDs" begin
  specs = [
    ground_spec("size-10", 10.0, 100; L1 = 10, L2 = 10),
    ground_spec("size-2", 2.0, 4; L1 = 2, L2 = 2),
  ]
  ground = summary_binding(ground_series_from_specs(reverse(specs)))
  summary = validated_summary(
    summary_metadata(["size-10", "size-2"]); ground_space_series = ground,
  )
  @test summary["system_sizes"] == ["size-2", "size-10"]
  @test [record["size_id"] for record in summary["ground_state_degeneracy"]["per_size"]] ==
    ["size-2", "size-10"]
  @test [record["size_id"] for record in summary["modular_data"]["per_size"]] ==
    ["size-2", "size-10"]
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

  unresolved_cases = Any[
    (
      "alignment ambiguity",
      modular_s_binding(
        "modular-s.alignment-ambiguous", "s.alignment-ambiguous";
        alignment_status = "AMBIGUOUS",
      ),
      "UNRESOLVED", "PASS",
    ),
    (
      "quality ambiguity",
      modular_s_binding(
        "modular-s.quality-ambiguous", "s.quality-ambiguous";
        quality_status = "AMBIGUOUS",
      ),
      "UNRESOLVED", "AMBIGUOUS",
    ),
    (
      "diagnostic only",
      modular_s_binding(
        "modular-s.diagnostic", "s.diagnostic";
        quality_status = "DIAGNOSTIC_ONLY",
      ),
      "DIAGNOSTIC_ONLY", "DIAGNOSTIC_ONLY",
    ),
    (
      "invalid output",
      modular_s_binding(
        "modular-s.invalid", "s.invalid";
        quality_status = "OUTPUT_INVALID",
        matrix = "unvalidated matrix payload",
      ),
      "UNAVAILABLE", "OUTPUT_INVALID",
    ),
  ]
  for (label, binding, expected_status, expected_quality) in unresolved_cases
    case_summary = validated_summary(
      summary_metadata(); ground_space_series = ground, modular_s = [binding],
    )
    projection = only(case_summary["modular_data"]["per_size"])["s"]
    @test projection["status"] == expected_status
    @test projection["quality_status"] == expected_quality
    @test length(projection["branch_ids"]) == 1
    @test length(projection["matrix_refs"]) == 1
    @test projection["representative_matrix"] === nothing
    @test projection["status"] != "AMBIGUOUS"
  end

  for (conditioning_status, expected_status) in (
    "ILL_CONDITIONED" => "DIAGNOSTIC_ONLY",
    "SINGULAR" => "UNAVAILABLE",
    "UNRESOLVED" => "UNRESOLVED",
  )
    binding = modular_s_binding(
      "modular-s.conditioning-$(lowercase(conditioning_status))",
      "s.conditioning-$(lowercase(conditioning_status))";
      matrix = "conditioning-rejected matrix",
    )
    binding["artifact"]["data"]["branch_pair"]["conditioning"]["status"] =
      conditioning_status
    case_summary = validated_summary(
      summary_metadata(); ground_space_series = ground, modular_s = [binding],
    )
    projection = only(case_summary["modular_data"]["per_size"])["s"]
    @test projection["status"] == expected_status
    @test length(projection["branch_ids"]) == 1
    @test length(projection["matrix_refs"]) == 1
    @test projection["representative_matrix"] === nothing
  end

  invalid_sibling = modular_s_binding(
    "modular-s.invalid-sibling", "s.invalid-sibling";
    quality_status = "OUTPUT_INVALID", matrix = "unvalidated sibling matrix",
  )
  unresolved_sibling = modular_s_binding(
    "modular-s.unresolved-sibling", "s.unresolved-sibling";
    alignment_status = "UNRESOLVED",
  )
  for sibling in (invalid_sibling, unresolved_sibling)
    mixed_summary = validated_summary(
      summary_metadata(); ground_space_series = ground,
      modular_s = [unique_s, sibling],
    )
    mixed = only(mixed_summary["modular_data"]["per_size"])["s"]
    @test mixed["status"] == "AVAILABLE"
    @test mixed["quality_status"] == "PASS"
    @test mixed["branch_ids"] == ["s.branch.1"]
    @test length(mixed["matrix_refs"]) == 1
    @test mixed["representative_matrix"] !== nothing
  end

  legacy = legacy_modular_s_binding("modular-s.legacy")
  legacy_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [legacy],
  )
  legacy_projection = only(legacy_summary["modular_data"]["per_size"])["s"]
  @test legacy_projection["status"] == "AVAILABLE"
  @test legacy_projection["branch_ids"] == ["modular-s.legacy"]
  @test legacy_projection["representative_matrix"] !== nothing
  @test only(legacy_projection["matrix_refs"])["source_locator"] == "/data/result_matrix"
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

  unidentified_t = deepcopy(t)
  only(unidentified_t["artifact"]["data"]["admissible_candidates"])[
    "vacuum_label_status"
  ] = "UNRESOLVED"
  unidentified_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_t = [unidentified_t],
  )
  unidentified = only(unidentified_summary["modular_data"]["per_size"])["t"]
  @test unidentified["status"] == "UNRESOLVED"
  @test unidentified["candidate_ids"] == ["t.1"]
  @test unidentified["representative_matrix"] === nothing
  @test length(unidentified["matrix_refs"]) == 1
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

@testset "fusion keeps unresolved evidence without copying unvalidated rules" begin
  ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  single_branch = fusion_branch("fusion.single-ambiguous")
  single_branch["branch_status"] = "AMBIGUOUS"
  single_branch["rounded_fusion_table"] = "unvalidated fusion payload"
  single = modular_s_binding(
    "modular-s.single-ambiguous", "s.single-ambiguous";
    verlinde_branches = Any[single_branch],
  )
  single["artifact"]["data"]["verlinde_enumeration_receipt"] = Dict{String, Any}(
    "status" => "PARTIAL", "enumeration_complete" => false,
  )
  single_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [single],
  )
  single_projection = only(single_summary["modular_data"]["per_size"])["fusion"]
  @test single_projection["status"] == "UNRESOLVED"
  @test single_projection["branch_ids"] == ["fusion.single-ambiguous"]
  @test isempty(single_projection["table_refs"])
  @test isempty(single_projection["isomorphism_classes"])
  @test isempty(single_projection["nonzero_rule_sets"])

  branches = Any[]
  for id in ("fusion.ambiguous-a", "fusion.ambiguous-b")
    branch = fusion_branch(id)
    branch["branch_status"] = "AMBIGUOUS"
    push!(branches, branch)
  end
  multiple = modular_s_binding(
    "modular-s.multiple-ambiguous", "s.multiple-ambiguous";
    verlinde_branches = branches,
  )
  multiple_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [multiple],
  )
  multiple_projection = only(multiple_summary["modular_data"]["per_size"])["fusion"]
  @test multiple_projection["status"] == "AMBIGUOUS"
  @test multiple_projection["branch_ids"] == [
    "fusion.ambiguous-a", "fusion.ambiguous-b",
  ]
  @test isempty(multiple_projection["table_refs"])
  @test isempty(multiple_projection["nonzero_rule_sets"])

  diagnostic_branch = fusion_branch("fusion.diagnostic-grade")
  diagnostic_branch["finite_size_quality_grade"]["grade"] = "DIAGNOSTIC_ONLY"
  diagnostic = modular_s_binding(
    "modular-s.diagnostic-fusion", "s.diagnostic-fusion";
    verlinde_branches = Any[diagnostic_branch],
  )
  diagnostic_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [diagnostic],
  )
  diagnostic_projection = only(diagnostic_summary["modular_data"]["per_size"])["fusion"]
  @test diagnostic_projection["status"] == "DIAGNOSTIC_ONLY"
  @test diagnostic_projection["branch_ids"] == ["fusion.diagnostic-grade"]
  @test isempty(diagnostic_projection["table_refs"])
  @test isempty(diagnostic_projection["nonzero_rule_sets"])

  for (sibling_status, expected_status) in (
    "AMBIGUOUS" => "AMBIGUOUS", "UNRESOLVED" => "UNRESOLVED",
  )
    good = fusion_branch("fusion.primary-with-sibling")
    sibling = fusion_branch("fusion.$(lowercase(sibling_status))-sibling")
    sibling["branch_status"] = sibling_status
    binding = modular_s_binding(
      "modular-s.primary-with-$(lowercase(sibling_status))", "s.with-sibling";
      verlinde_branches = Any[good, sibling],
    )
    summary = validated_summary(
      summary_metadata(); ground_space_series = ground, modular_s = [binding],
    )
    projection = only(summary["modular_data"]["per_size"])["fusion"]
    @test projection["status"] == expected_status
    @test projection["branch_ids"] == sort!([
      "fusion.primary-with-sibling", "fusion.$(lowercase(sibling_status))-sibling",
    ])
    @test projection["isomorphism_classes"] == ["z2-ring"]
    @test isempty(projection["table_refs"])
    @test isempty(projection["nonzero_rule_sets"])
  end

  rejected = fusion_branch("fusion.rejected-status")
  rejected["branch_status"] = "FAIL"
  rejected["associativity_status"] = "UNRESOLVED"
  rejected_only = modular_s_binding(
    "modular-s.rejected-status", "s.rejected-status";
    verlinde_branches = Any[rejected],
  )
  rejected_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [rejected_only],
  )
  rejected_projection = only(rejected_summary["modular_data"]["per_size"])["fusion"]
  @test rejected_projection["status"] == "UNAVAILABLE"
  @test rejected_projection["branch_ids"] == ["fusion.rejected-status"]
  @test isempty(rejected_projection["table_refs"])

  unresolved_sibling = fusion_branch("fusion.unresolved-sibling")
  unresolved_sibling["branch_status"] = "UNRESOLVED"
  mixed = modular_s_binding(
    "modular-s.rejected-and-unresolved", "s.rejected-and-unresolved";
    verlinde_branches = Any[rejected, unresolved_sibling],
  )
  mixed_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [mixed],
  )
  mixed_projection = only(mixed_summary["modular_data"]["per_size"])["fusion"]
  @test mixed_projection["status"] == "UNRESOLVED"
  @test mixed_projection["branch_ids"] == [
    "fusion.rejected-status", "fusion.unresolved-sibling",
  ]
  @test isempty(mixed_projection["table_refs"])
  @test isempty(mixed_projection["nonzero_rule_sets"])

  receipt_only = modular_s_binding(
    "modular-s.receipt-unresolved", "s.receipt-unresolved";
    verlinde_branches = Any[],
  )
  receipt_only["artifact"]["data"]["verlinde_enumeration_receipt"] = Dict{String, Any}(
    "status" => "UNRESOLVED", "enumeration_complete" => false,
  )
  receipt_summary = validated_summary(
    summary_metadata(); ground_space_series = ground, modular_s = [receipt_only],
  )
  receipt_projection = only(receipt_summary["modular_data"]["per_size"])["fusion"]
  @test receipt_projection["status"] == "UNRESOLVED"
  @test isempty(receipt_projection["branch_ids"])
  @test isempty(receipt_projection["table_refs"])
  @test isempty(receipt_projection["nonzero_rule_sets"])
end

@testset "partial Verlinde enumeration cannot publish a final fusion rule set" begin
  parent_output_root = joinpath(
    REPOSITORY_ROOT,
    "lattice_numerics", "work", "source-test", "ed", "test-run", "outputs",
  )
  mkpath(parent_output_root)
  mktempdir(parent_output_root; prefix = "summary-closure-") do artifact_directory
    ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
    partial_s = modular_s_binding(
      "modular-s.partial-verlinde", "s.partial-verlinde";
      verlinde_branches = Any[fusion_branch("fusion.known-good")],
    )
    partial_s["artifact"]["data"]["verlinde_enumeration_receipt"] = Dict{String, Any}(
      "status" => "PARTIAL", "enumeration_complete" => false,
    )
    materialize_summary_binding!(ground, artifact_directory)
    materialize_summary_binding!(partial_s, artifact_directory)
    validation = validation_binding([ground, partial_s])
    for (parent, binding) in zip(
      validation["artifact"]["parent_artifacts"], (ground, partial_s),
    )
      parent["sha256"] = binding["sha256"]
    end
    materialize_summary_binding!(validation, artifact_directory)

    envelope = SummaryForTest.assemble_numerical_validation_summary_artifact(
      summary_metadata();
      ground_space_series = ground,
      modular_s = [partial_s],
      evidence_validation = validation,
    )
    fusion = only(envelope["data"]["modular_data"]["per_size"])["fusion"]
    @test fusion["status"] == "UNRESOLVED"
    @test fusion["branch_ids"] == ["fusion.known-good"]
    @test fusion["isomorphism_classes"] == ["z2-ring"]
    @test isempty(fusion["table_refs"])
    @test isempty(fusion["nonzero_rule_sets"])
    @test ArtifactValidationForTest.validate_numerical_summary_artifact(
      envelope, REPOSITORY_ROOT,
    )
    @test ArtifactValidationForTest.LatticeNumericsHarness.validate_numerical_summary_closure(
      envelope; repository_root = REPOSITORY_ROOT,
    )
  end
end

@testset "largest validation-ready size is presentation representative" begin
  specs = [
    ground_spec("size-1", 4.0, 16),
    ground_spec("size-2", 5.0, 25),
    ground_spec("rect-1", 4.5, 20; family = "rectangle", L1 = 4, L2 = 5),
  ]
  ground = summary_binding(ground_series_from_specs(specs))
  s1 = modular_s_binding(
    "modular-s.small", "s.small";
    verlinde_branches = Any[fusion_branch("fusion.small")],
  )
  s2 = modular_s_binding(
    "modular-s.large", "s.large";
    size_id = "size-2", ground_id = "ground.size-2", size_metric_value = 5.0, N_sites = 25,
    verlinde_branches = Any[fusion_branch("fusion.large")],
  )
  sr = modular_s_binding(
    "modular-s.rect", "s.rect";
    size_id = "rect-1", ground_id = "ground.rect-1",
    shape_family_id = "rectangle", size_metric_value = 4.5, N_sites = 20,
  )
  t1 = modular_t_binding("modular-t.small", ["t.small"])
  t2 = modular_t_binding(
    "modular-t.large", ["t.large"];
    size_id = "size-2", ground_id = "ground.size-2", size_metric_value = 5.0,
    N_sites = 25,
  )
  summary = validated_summary(
    summary_metadata(["size-1", "size-2", "rect-1"]);
    ground_space_series = ground,
    modular_s = [s1, s2, sr],
    modular_t = [t1, t2],
  )
  representatives = Dict(
    item["shape_family_id"] => item["size_id"]
    for item in summary["modular_data"]["representative_sizes"]
  )
  @test length(representatives) ==
    length(summary["modular_data"]["representative_sizes"])
  @test representatives == Dict("rectangle" => "rect-1", "square" => "size-2")
  per_size = Dict(record["size_id"] => record for record in summary["modular_data"]["per_size"])
  @test per_size["size-1"]["s"]["representative_matrix"] === nothing
  @test per_size["size-1"]["t"]["representative_matrix"] === nothing
  @test isempty(per_size["size-1"]["fusion"]["nonzero_rule_sets"])
  @test per_size["size-2"]["s"]["representative_matrix"] !== nothing
  @test per_size["size-2"]["t"]["representative_matrix"] !== nothing
  @test length(per_size["size-2"]["fusion"]["nonzero_rule_sets"]) == 1
  @test per_size["rect-1"]["s"]["representative_matrix"] !== nothing
end

@testset "S T and distinct fusion results choose display sizes independently" begin
  specs = [
    ground_spec("size-2", 2.0, 4; L1 = 2, L2 = 2),
    ground_spec("size-4", 4.0, 16; L1 = 4, L2 = 4),
    ground_spec("size-6", 6.0, 36; L1 = 6, L2 = 6),
  ]
  ground = summary_binding(ground_series_from_specs(specs))
  small_s = modular_s_binding(
    "modular-s.size-2", "s.size-2";
    size_id = "size-2", ground_id = "ground.size-2", size_metric_value = 2.0,
    N_sites = 4,
    verlinde_branches = Any[
      fusion_branch("fusion.a.small"; ring_class = "class-a"),
      fusion_branch("fusion.b.small"; ring_class = "class-b"),
    ],
  )
  larger_fusion_only = modular_s_binding(
    "modular-s.size-4", "s.size-4";
    size_id = "size-4", ground_id = "ground.size-4", size_metric_value = 4.0,
    N_sites = 16, quality_status = "UNRESOLVED",
    verlinde_branches = Any[
      fusion_branch("fusion.a.large"; ring_class = "class-a"),
    ],
  )
  large_t = modular_t_binding(
    "modular-t.size-6", ["t.size-6"];
    size_id = "size-6", ground_id = "ground.size-6", size_metric_value = 6.0,
    N_sites = 36,
  )
  summary = validated_summary(
    summary_metadata(["size-2", "size-4", "size-6"]);
    ground_space_series = ground,
    modular_s = [small_s, larger_fusion_only],
    modular_t = [large_t],
  )
  per_size = Dict(record["size_id"] => record for record in summary["modular_data"]["per_size"])

  @test per_size["size-2"]["s"]["representative_matrix"] !== nothing
  @test per_size["size-4"]["s"]["representative_matrix"] === nothing
  @test per_size["size-6"]["t"]["representative_matrix"] !== nothing
  @test Set(
    rule_set["isomorphism_class"]
    for rule_set in per_size["size-2"]["fusion"]["nonzero_rule_sets"]
  ) == Set(["class-b"])
  @test Set(
    rule_set["isomorphism_class"]
    for rule_set in per_size["size-4"]["fusion"]["nonzero_rule_sets"]
  ) == Set(["class-a"])
  @test isempty(per_size["size-6"]["fusion"]["nonzero_rule_sets"])
  representatives = summary["modular_data"]["representative_sizes"]
  @test length(representatives) == 1
  @test only(representatives) == Dict{String, Any}(
    "shape_family_id" => "square", "size_id" => "size-6",
  )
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
    "outcome" => "PARTIAL",
    "limitations" => String[],
  )
end

function summary_with_modular_series_outcome(outcome)
  specs = [ground_spec("size-1", 4.0, 16), ground_spec("size-2", 5.0, 25)]
  ground = summary_binding(ground_series_from_specs(specs))
  modular_s = Any[
    modular_s_binding(
      "modular-s.series-small", "s.small";
      verlinde_branches = Any[fusion_branch("fusion.small")],
    ),
    modular_s_binding(
      "modular-s.series-large", "s.large";
      size_id = "size-2", ground_id = "ground.size-2",
      size_metric_value = 5.0, N_sites = 25,
      verlinde_branches = Any[fusion_branch("fusion.large")],
    ),
  ]
  modular_t = Any[
    modular_t_binding("modular-t.series-small", ["t.small"]),
    modular_t_binding(
      "modular-t.series-large", ["t.large"];
      size_id = "size-2", ground_id = "ground.size-2",
      size_metric_value = 5.0, N_sites = 25,
    ),
  ]
  data = compact_series_data()
  family = only(data["size_dependence"])
  row = only(family["rows"])
  if outcome == "COMPARED"
    row["t_status"] = "COMPARED"
    row["t_distance"] = 0.02
    row["t_alignment"] = Dict{String, Any}(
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
      "normalized_frobenius_distance" => 0.02,
      "status" => "COMPARED",
    )
  elseif outcome == "INCONSISTENT"
    # Bind the changed class to a second valid multiplication table in the
    # legacy source, rather than editing an unsupported series label.
    branch = only(modular_s[2]["artifact"]["data"]["verlinde_branches"])
    branch["fusion_ring_isomorphism_class"] = "different-ring"
    branch["rounded_fusion_table"][2][2][2] = 1
    ratio = (1 + sqrt(5)) / 2
    modular_s[2]["artifact"]["data"]["matrix_records"]["blind_convention_aligned"]["matrix"] =
      complex_matrix([ComplexF64[1, ratio] ./ sqrt(1 + ratio^2), ComplexF64[ratio, -1] ./ sqrt(1 + ratio^2)])
    data["per_size_records"][2]["fusion_ring_isomorphism_classes"] = ["different-ring"]
    row["fusion_class_status"] = "INCONSISTENT"
    row["common_fusion_classes"] = String[]
  elseif outcome == "AMBIGUOUS"
    row["s_status"] = "AMBIGUOUS"
    row["s_distance"] = nothing
  elseif outcome in ("INSUFFICIENT_DATA", "UNRESOLVED")
    for record in data["per_size_records"]
      record["fusion_status"] = "INSUFFICIENT_DATA"
      record["fusion_ring_isomorphism_classes"] = String[]
    end
    row["s_status"] = outcome
    row["s_distance"] = nothing
    row["t_status"] = outcome
    row["t_distance"] = nothing
    row["t_alignment"] = nothing
    row["fusion_class_status"] = "INSUFFICIENT_DATA"
    row["common_fusion_classes"] = String[]
  elseif outcome != "PARTIAL"
    error("Unsupported compact Modular series outcome fixture $(outcome).")
  end
  row["status"] = outcome
  family["status"] = outcome
  data["outcome"] = outcome
  series_parents = Any[
    summary_parent(
      binding["artifact"]["artifact_type"], binding["artifact"]["artifact_id"];
      path = binding["path"],
    )
    for binding in Any[ground, modular_s..., modular_t...]
  ]
  series = summary_binding(summary_artifact(
    "modular-data-series-v1", "modular-series.$(lowercase(outcome))", data;
    parents = series_parents,
  ))
  return validated_summary(
    summary_metadata(["size-1", "size-2"]);
    ground_space_series = ground,
    modular_s = modular_s,
    modular_t = modular_t,
    modular_data_series = series,
  )
end

@testset "Modular series availability preserves compared and incomplete outcomes" begin
  compared = summary_with_modular_series_outcome("COMPARED")
  compared_dependence = compared["modular_data"]["size_dependence"]
  @test compared_dependence["status"] == "AVAILABLE"
  @test compared_dependence["outcome"] == "COMPARED"
  @test compared["modular_data"]["status"] == "COMPLETE"

  inconsistent = summary_with_modular_series_outcome("INCONSISTENT")
  inconsistent_dependence = inconsistent["modular_data"]["size_dependence"]
  @test inconsistent_dependence["status"] == "AVAILABLE"
  @test inconsistent_dependence["outcome"] == "INCONSISTENT"
  @test inconsistent["modular_data"]["status"] == "COMPLETE"

  partial = summary_with_modular_series_outcome("PARTIAL")
  partial_dependence = partial["modular_data"]["size_dependence"]
  @test partial_dependence["status"] == "AVAILABLE"
  @test partial_dependence["outcome"] == "PARTIAL"
  @test partial["modular_data"]["status"] == "PARTIAL"

  for (outcome, expected_status) in (
    "AMBIGUOUS" => "AMBIGUOUS",
    "INSUFFICIENT_DATA" => "INSUFFICIENT_DATA",
    "UNRESOLVED" => "UNRESOLVED",
  )
    summary = summary_with_modular_series_outcome(outcome)
    dependence = summary["modular_data"]["size_dependence"]
    @test dependence["outcome"] == outcome
    @test dependence["status"] == expected_status
    @test summary["modular_data"]["status"] == "PARTIAL"
  end
end

@testset "compact Modular series validation is O(N) and lightweight" begin
  data = compact_series_data()
  @test SummaryForTest.validate_modular_data_series_semantics(data)
  artifact = summary_artifact("modular-data-series-v1", "modular-series.test", data)
  @test_throws ErrorException SummaryForTest.validate_modular_data_series_closure(artifact, Any[])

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

  missing_distance = deepcopy(data)
  missing_distance["size_dependence"][1]["rows"][1]["s_distance"] = nothing
  @test_throws ErrorException SummaryForTest.validate_modular_data_series_semantics(missing_distance)

  false_fusion_stability = deepcopy(data)
  false_fusion_stability["per_size_records"][2][
    "fusion_ring_isomorphism_classes"
  ] = ["different-ring"]
  @test_throws ErrorException SummaryForTest.validate_modular_data_series_semantics(
    false_fusion_stability,
  )

  legacy_matrix_stability = deepcopy(data)
  legacy_matrix_stability["outcome"] = "STABLE"
  legacy_matrix_stability["size_dependence"][1]["status"] = "STABLE"
  legacy_matrix_stability["size_dependence"][1]["rows"][1]["status"] = "STABLE"
  @test_throws ErrorException SummaryForTest.validate_modular_data_series_semantics(
    legacy_matrix_stability,
  )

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
  aligned_row["status"] = "COMPARED"
  aligned["size_dependence"][1]["status"] = "COMPARED"
  aligned["outcome"] = "COMPARED"
  @test SummaryForTest.validate_modular_data_series_semantics(aligned)
end

function independent_fusion_binding(source; artifact_id = "fusion.$(source["artifact"]["artifact_id"])", kwargs...)
  artifact = SummaryForTest.VerlindeBranches.build_fusion_rules_artifact(
    source; metadata = Dict{String, Any}("artifact_id" => artifact_id, "run_id" => "test-run",
      "model_snapshot_sha256" => SUMMARY_SNAPSHOT_SHA), size_id = source["size_id"], kwargs...,
  )
  return summary_binding(artifact; size_id = source["size_id"], shape_family_id = source["shape_family_id"],
    size_metric_value = source["size_metric_value"], N_sites = source["N_sites"])
end

function fusion_ready_s(artifact_id; version = 1, dimension_ratio = 1.0, kwargs...)
  matrix = complex_matrix([
    ComplexF64[1, dimension_ratio] ./ sqrt(1 + dimension_ratio^2),
    ComplexF64[dimension_ratio, -1] ./ sqrt(1 + dimension_ratio^2),
  ])
  if version == 1
    source = legacy_modular_s_binding(artifact_id; kwargs...)
    source["artifact"]["data"]["result_matrix"] = matrix
    source["artifact"]["data"]["gauge_record"] = Dict("label_convention" => "retained_order")
    return source
  end
  return modular_s_binding(artifact_id, "pair.$(artifact_id)"; matrix = matrix, kwargs...)
end

@testset "Independent fusion reads both S formats and preserves failure states" begin
  ground = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  for version in (1, 2)
    source = fusion_ready_s("modular-s.format-$(version)"; version)
    fusion = independent_fusion_binding(source)
    fusion_schema = joinpath(REPOSITORY_ROOT, "lattice_numerics/library/common/artifacts/schemas/fusion-rules-v1.schema.json")
    @test ArtifactValidationForTest.validate_registered_schema(fusion["artifact"], fusion_schema) === nothing
    summary = validated_summary(summary_metadata(); ground_space_series = ground,
      modular_s = [source], fusion_rules = [fusion])
    result = only(summary["modular_data"]["per_size"])["fusion"]
    @test result["status"] == "AVAILABLE"
    @test length(result["nonzero_rule_sets"]) == 1
    @test all(ref["source_id"] == fusion["artifact"]["artifact_id"] for ref in result["table_refs"])
    @test all(startswith(ref["source_locator"], "/data/branches/") for ref in result["table_refs"])
    pending = independent_fusion_binding(source; evaluated = false)
    pending_result = only(validated_summary(summary_metadata(); ground_space_series = ground,
      modular_s = [source], fusion_rules = [pending])["modular_data"]["per_size"])["fusion"]
    @test pending_result["status"] == "UNRESOLVED"
    excluded = independent_fusion_binding(source; applicable = false)
    @test only(validated_summary(summary_metadata(); ground_space_series = ground,
      modular_s = [source], fusion_rules = [excluded])["modular_data"]["per_size"])["fusion"]["status"] == "NOT_APPLICABLE"
    bad = deepcopy(source)
    value = version == 1 ? bad["artifact"]["data"]["result_matrix"] :
      bad["artifact"]["data"]["matrix_records"]["blind_convention_aligned"]["matrix"]
    value["real"][1][1] += 0.2
    failed = independent_fusion_binding(bad)
    result = only(validated_summary(summary_metadata(); ground_space_series = ground,
      modular_s = [bad], fusion_rules = [failed])["modular_data"]["per_size"])["fusion"]
    @test result["status"] == "UNAVAILABLE"
    @test isempty(result["nonzero_rule_sets"])
    forged = deepcopy(fusion)
    forged["artifact"]["data"]["branches"][1]["integrality_error"] = 1.0
    @test_throws ErrorException validated_summary(summary_metadata(); ground_space_series = ground,
      modular_s = [source], fusion_rules = [forged])
  end
  source = fusion_ready_s("modular-s.pending")
  @test only(validated_summary(summary_metadata(); ground_space_series = ground,
    modular_s = [source])["modular_data"]["per_size"])["fusion"]["status"] == "UNRESOLVED"
  @test only(validated_summary(summary_metadata(); ground_space_series = ground)["modular_data"]["per_size"])["fusion"]["status"] == "INSUFFICIENT_DATA"
  absent = SummaryForTest.VerlindeBranches.build_fusion_rules_artifact(; metadata = Dict{String, Any}(
    "artifact_id" => "fusion.absent", "run_id" => "test-run", "method" => "ed",
    "model_snapshot_sha256" => SUMMARY_SNAPSHOT_SHA), size_id = "size-1")
  @test only(validated_summary(summary_metadata(); ground_space_series = ground,
    fusion_rules = [summary_binding(absent)])["modular_data"]["per_size"])["fusion"]["status"] == "INSUFFICIENT_DATA"
  adjusted = fusion_ready_s("modular-s.adjusted"; version = 2)
  adjusted_data = adjusted["artifact"]["data"]
  adjusted_data["matrix_records"]["polar_unitary"] = deepcopy(adjusted_data["matrix_records"]["blind_convention_aligned"])
  push!(adjusted_data["quality_evaluations"], Dict("matrix_role" => "polar_unitary", "status" => "PASS"))
  diagnostic = independent_fusion_binding(adjusted; source_s_matrix_locator = "/data/matrix_records/polar_unitary/matrix")
  result = only(validated_summary(summary_metadata(); ground_space_series = ground, modular_s = [adjusted],
    fusion_rules = [diagnostic])["modular_data"]["per_size"])["fusion"]
  @test result["status"] == "DIAGNOSTIC_ONLY"
  @test isempty(result["nonzero_rule_sets"])
end

@testset "Independent fusion retains inequivalent candidates and each shape family" begin
  specs = [ground_spec("size-1", 4.0, 16), ground_spec("size-2", 5.0, 25),
    ground_spec("size-3", 4.0, 20; family = "rectangle", L1 = 4, L2 = 5)]
  ground = summary_binding(ground_series_from_specs(specs))
  sources = [fusion_ready_s("modular-s.small"),
    fusion_ready_s("modular-s.other-ring"; dimension_ratio = (1 + sqrt(5))/2),
    fusion_ready_s("modular-s.large"; size_id = "size-2", ground_id = "ground.size-2", size_metric_value = 5.0, N_sites = 25),
    fusion_ready_s("modular-s.rectangle"; size_id = "size-3", ground_id = "ground.size-3", shape_family_id = "rectangle", N_sites = 20)]
  fusions = independent_fusion_binding.(sources[[1,2,4]])
  summary = validated_summary(summary_metadata(["size-1", "size-2", "size-3"]);
    ground_space_series = ground, modular_s = sources, fusion_rules = fusions)
  records = Dict(record["size_id"] => record for record in summary["modular_data"]["per_size"])
  @test records["size-1"]["fusion"]["status"] == "AMBIGUOUS"
  @test length(records["size-1"]["fusion"]["isomorphism_classes"]) == 2
  @test length(records["size-1"]["fusion"]["nonzero_rule_sets"]) == 2
  @test records["size-2"]["fusion"]["status"] == "UNRESOLVED"
  @test records["size-3"]["fusion"]["status"] == "AVAILABLE"
  @test length(records["size-3"]["fusion"]["nonzero_rule_sets"]) == 1
  @test sum(length(record["fusion"]["nonzero_rule_sets"]) for record in values(records)) == 3
end

@testset "Independent fusion summary round trip resolves retained rule tables" begin
  mktempdir() do root
    function materialize(binding)
      path = joinpath(root, split(binding["path"], '/')...)
      mkpath(dirname(path))
      bytes = JSON3.write(binding["artifact"]) * "\n"
      write(path, bytes)
      binding["sha256"] = bytes2hex(sha256(codeunits(bytes)))
      return binding
    end
    ground = materialize(summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)])))
    source = materialize(fusion_ready_s("modular-s.round-trip"))
    fusion = materialize(independent_fusion_binding(source))
    validation = validation_binding([ground, source, fusion])
    validation["artifact"]["parent_artifacts"] = [SummaryForTest.parent_reference(binding, "test") for binding in [ground, source, fusion]]
    materialize(validation)
    artifact = SummaryForTest.assemble_numerical_validation_summary_artifact(summary_metadata();
      ground_space_series = ground, modular_s = [source], fusion_rules = [fusion], evidence_validation = validation,
      envelope_metadata = Dict{String, Any}("method" => "ed"))
    summary = JSON3.read(JSON3.write(artifact), Dict{String, Any})
    validate_closure = ArtifactValidationForTest.LatticeNumericsHarness.validate_numerical_summary_closure
    @test validate_closure(summary; repository_root = root)
    @test ArtifactValidationForTest.validate_registered_schema(summary,
      joinpath(REPOSITORY_ROOT, "lattice_numerics/library/common/artifacts/schemas/numerical-validation-summary-v1.schema.json")) === nothing
    sparse = only(only(summary["data"]["modular_data"]["per_size"])["fusion"]["nonzero_rule_sets"])
    sparse["rules"][1]["outputs"][1]["multiplicity"] += 1
    @test_throws ErrorException validate_closure(summary; repository_root = root)
  end
end

@testset "Unclassified nine-object fusion survives schemas and parent closure at every size" begin
  mktempdir() do root
    artifact_directory = "lattice_numerics/library/common/artifacts"
    mkpath(dirname(joinpath(root, artifact_directory)))
    cp(joinpath(REPOSITORY_ROOT, artifact_directory), joinpath(root, artifact_directory))
    function materialize(binding)
      path = joinpath(root, split(binding["path"], '/')...)
      mkpath(dirname(path))
      bytes = JSON3.write(binding["artifact"]) * "\n"
      write(path, bytes)
      binding["sha256"] = bytes2hex(sha256(codeunits(bytes)))
      return binding
    end
    sources = Any[]
    fusions = Any[]
    matrix = [ComplexF64[cis(2pi * a * b / 9) / 3 for b in 0:8] for a in 0:8]
    for (index, metric, sites) in ((1, 4.0, 16), (2, 6.0, 36))
      source = fusion_ready_s("s.nine-$(index)"; size_id = "size-$(index)",
        ground_id = "ground.size-$(index)", size_metric_value = metric, N_sites = sites)
      source["artifact"]["data"]["result_matrix"] = complex_matrix(matrix)
      source["artifact"]["data"]["construction_kind"] = "two_mes_bases"
      source["artifact"]["data"]["raw_overlaps"] = [complex_matrix(matrix)]
      source["artifact"]["data"]["singular_values"] = ones(9)
      merge!(source["artifact"], Dict{String, Any}(
        "producer" => Dict("kind" => "stage", "component_id" => "modular_s", "component_version" => "1"),
        "implementation" => Dict("implementation_id" => "anonymous_matrix_fixture", "version" => "1",
          "source_sha256" => SUMMARY_SOURCE_SHA, "registry_status" => "run_local"),
        "environment" => Dict("environment_id" => "diagnostics",
          "declaration_path" => "lattice_numerics/environments/diagnostics/Project.toml"),
        "numerical_controls" => Any[], "limitations" => String[], "payloads" => Any[],
      ))
      push!(sources, materialize(source))
      push!(fusions, materialize(independent_fusion_binding(source)))
    end
    ground = materialize(summary_binding(ground_series_from_specs([
      ground_spec("size-1", 4.0, 16; q = 9), ground_spec("size-2", 6.0, 36; q = 9),
    ])))
    parents = [ground; sources; fusions]
    validation = validation_binding(parents)
    validation["artifact"]["parent_artifacts"] = [SummaryForTest.parent_reference(binding, "test") for binding in parents]
    materialize(validation)
    artifact = SummaryForTest.assemble_numerical_validation_summary_artifact(summary_metadata(["size-1", "size-2"]);
      ground_space_series = ground, modular_s = sources, fusion_rules = fusions, evidence_validation = validation,
      envelope_metadata = Dict{String, Any}("method" => "ed"))
    summary = JSON3.read(JSON3.write(artifact), Dict{String, Any})
    schema_root = joinpath(REPOSITORY_ROOT, "lattice_numerics/library/common/artifacts/schemas")
    for fusion in fusions
      @test ArtifactValidationForTest.validate_registered_schema(fusion["artifact"],
        joinpath(schema_root, "fusion-rules-v1.schema.json")) === nothing
      @test ArtifactValidationForTest.validate_repository_artifact_closure(fusion["artifact"], root)
    end
    @test ArtifactValidationForTest.validate_registered_schema(summary,
      joinpath(schema_root, "numerical-validation-summary-v1.schema.json")) === nothing
    validate_closure = ArtifactValidationForTest.LatticeNumericsHarness.validate_numerical_summary_closure
    @test validate_closure(summary; repository_root = root)
    for record in summary["data"]["modular_data"]["per_size"]
      fusion = record["fusion"]
      @test fusion["status"] == "AVAILABLE"
      @test isempty(fusion["isomorphism_classes"])
      @test length(fusion["branch_ids"]) == length(fusion["nonzero_rule_sets"]) == length(fusion["table_refs"]) == 9
      @test all(rule["isomorphism_class"] === nothing && length(rule["rules"]) == 81 for rule in fusion["nonzero_rule_sets"])
    end
    missing_branch = deepcopy(summary)
    pop!(missing_branch["data"]["modular_data"]["per_size"][1]["fusion"]["nonzero_rule_sets"])
    @test_throws ErrorException validate_closure(missing_branch; repository_root = root)
    series = compact_series_data()
    for record in series["per_size_records"]
      record["fusion_ring_isomorphism_classes"] = Any[nothing]
      record["fusion_status"] = "AVAILABLE"
    end
    row = only(only(series["size_dependence"])["rows"])
    row["fusion_class_status"] = "UNRESOLVED"
    row["common_fusion_classes"] = String[]
    @test SummaryForTest.validate_modular_data_series_semantics(series)
    series_artifact = merge(deepcopy(summary), summary_artifact("modular-data-series-v1", "series.nine", series))
    @test ArtifactValidationForTest.validate_registered_schema(series_artifact,
      joinpath(schema_root, "modular-data-series-v1.schema.json")) === nothing
    row["fusion_class_status"] = "STABLE"
    @test_throws ErrorException SummaryForTest.validate_modular_data_series_semantics(series)
  end
end

@testset "series retains legacy fusion provenance and independent source priority" begin
  matrix = complex_matrix([ComplexF64[1, 1] / sqrt(2), ComplexF64[1, -1] / sqrt(2)])
  for class_id in ("z2-ring", nothing)
    sources = Any[
      modular_s_binding("s.legacy-small", "s.small"; matrix,
        verlinde_branches = [fusion_branch("branch.small"; ring_class = class_id)]),
      modular_s_binding("s.legacy-large", "s.large"; matrix, size_id = "size-2",
        ground_id = "ground.size-2", size_metric_value = 5.0, N_sites = 25,
        verlinde_branches = [fusion_branch("branch.large"; ring_class = class_id)]),
    ]
    data = compact_series_data()
    for record in data["per_size_records"]
      record["t_status"] = "INSUFFICIENT_DATA"
      record["t_candidate_ids"] = String[]
      record["t_candidate_records"] = Any[]
      record["fusion_ring_isomorphism_classes"] = Any[class_id]
    end
    row = only(only(data["size_dependence"])["rows"])
    row["t_status"] = "INSUFFICIENT_DATA"
    row["fusion_class_status"] = class_id === nothing ? "UNRESOLVED" : "STABLE"
    row["common_fusion_classes"] = class_id === nothing ? String[] : [class_id]
    references = [SummaryForTest.parent_reference(binding, "legacy source") for binding in sources]
    artifact = summary_artifact("modular-data-series-v1", "series.legacy", data; parents = references)
    @test SummaryForTest.validate_modular_data_series_closure(artifact, sources)
    fusion_only = deepcopy(artifact)
    for (index, record) in enumerate(fusion_only["data"]["per_size_records"])
      record["s_record_ids"] = String[]
      record["s_matrix_roles"] = String[]
      record["s_status"] = "INSUFFICIENT_DATA"
      record["fusion_source_ids"] = [sources[index]["artifact"]["artifact_id"]]
    end
    fusion_only_row = only(only(fusion_only["data"]["size_dependence"])["rows"])
    fusion_only_row["s_status"] = "INSUFFICIENT_DATA"
    fusion_only_row["s_distance"] = nothing
    if class_id === nothing
      fusion_only_row["status"] = "UNRESOLVED"
      only(fusion_only["data"]["size_dependence"])["status"] = "UNRESOLVED"
      fusion_only["data"]["outcome"] = "UNRESOLVED"
    end
    @test SummaryForTest.validate_modular_data_series_closure(fusion_only, sources)
    failed = deepcopy(sources)
    failed[1]["artifact"]["data"]["verlinde_branches"][1]["branch_status"] = "FAIL"
    @test_throws ErrorException SummaryForTest.validate_modular_data_series_closure(artifact, failed)

    # The new source is numerically evaluated. Its complete class set replaces
    # the historical annotation from that same S file, including a null one.
    fusions = independent_fusion_binding.(sources)
    classes = sort!(unique(branch["fusion_ring_isomorphism_class"] for branch in fusions[1]["artifact"]["data"]["branches"]))
    for (index, record) in enumerate(data["per_size_records"])
      record["fusion_ring_isomorphism_classes"] = classes
      record["fusion_source_ids"] = [sources[index]["artifact"]["artifact_id"], fusions[index]["artifact"]["artifact_id"]]
    end
    row["fusion_class_status"] = "STABLE"
    row["common_fusion_classes"] = classes
    append!(artifact["parent_artifacts"], [SummaryForTest.parent_reference(binding, "fusion source") for binding in fusions])
    @test SummaryForTest.validate_modular_data_series_closure(artifact, [sources; fusions])
    for record in data["per_size_records"]
      record["fusion_ring_isomorphism_classes"] = Any[class_id]
    end
    row["fusion_class_status"] = class_id === nothing ? "UNRESOLVED" : "STABLE"
    row["common_fusion_classes"] = class_id === nothing ? String[] : [class_id]
    @test_throws ErrorException SummaryForTest.validate_modular_data_series_closure(artifact, [sources; fusions])
  end
end

@testset "default summary accepts a series of independent v1 S fusion results" begin
  ground = summary_binding(ground_series_from_specs([
    ground_spec("size-1", 4.0, 16), ground_spec("size-2", 6.0, 36),
  ]))
  sources = [fusion_ready_s("s.series-small"), fusion_ready_s("s.series-large";
    size_id = "size-2", ground_id = "ground.size-2", size_metric_value = 6.0, N_sites = 36)]
  fusions = independent_fusion_binding.(sources)
  harness = ArtifactValidationForTest.LatticeNumericsHarness
  data = harness.assemble_modular_data_series([
    (size_id = source["size_id"], shape_family_id = source["shape_family_id"],
      size_metric_value = source["size_metric_value"], N_sites = source["N_sites"], fusion_sources = [fusion])
    for (source, fusion) in zip(sources, fusions)
  ])
  scientific = [ground; sources; fusions]
  series = summary_binding(harness.modular_data_series_envelope(data;
    metadata = Dict("artifact_id" => "series.independent", "run_id" => "test-run",
      "model_snapshot_sha256" => SUMMARY_SNAPSHOT_SHA, "method" => "ed"),
    parent_artifacts = [SummaryForTest.parent_reference(binding, "series source") for binding in scientific]))
  summary = validated_summary(summary_metadata(["size-1", "size-2"]);
    ground_space_series = ground, modular_s = sources, fusion_rules = fusions, modular_data_series = series)
  @test all(record["fusion"]["status"] == "AVAILABLE" for record in summary["modular_data"]["per_size"])
  @test only(only(summary["modular_data"]["size_dependence"]["shape_families"])["rows"])["fusion_class_status"] == "STABLE"
  @test all(haskey(summary["sources"], fusion["artifact"]["artifact_id"]) for fusion in fusions)
  @test_throws ErrorException validated_summary(summary_metadata(["size-1", "size-2"]);
    ground_space_series = ground, modular_s = sources, fusion_rules = [fusions[2]], modular_data_series = series)
end

const LAST_CANDIDATE_BINDINGS = Ref{Any}(nothing)

function candidate_summary_artifact(metadata; test_state_overrides = Dict(), kwargs...)
  options = Dict{Symbol, Any}(pairs(kwargs))
  lineage = copy(get(options, :candidate_lineage_artifacts, Any[]))
  for candidate in get(options, :candidate_manifold_sets, Any[])
    append!(lineage, get(candidate, "test_lineage_artifacts", Any[]))
  end
  # These fixtures create actual, separate MES parents for the recursive branch contract.
  for source in get(options, :modular_s, Any[])
    artifact = source["artifact"]
    if !any(p -> p["artifact_type"] in ("mes-basis-v1", "mes-basis-v2"), artifact["parent_artifacts"])
      parent = only(p for p in artifact["parent_artifacts"] if p["artifact_type"] == "ground-space-v1")
      for cut in ("a", "b")
        mes = summary_binding(summary_artifact("mes-basis-v2", "mes.$(artifact["artifact_id"]).$cut",
          Dict("ground_space_artifact_id" => parent["artifact_id"], "dimension" => length(artifact["data"]["result_matrix"]["real"])); parents = [parent]))
        push!(lineage, mes)
        push!(artifact["parent_artifacts"], SummaryForTest.parent_reference(mes, "MES"))
      end
      source["test_lineage_artifacts"] = lineage[end-1:end]
    else
      append!(lineage, get(source, "test_lineage_artifacts", Any[]))
    end
  end
  options[:candidate_lineage_artifacts] = unique(b -> b["artifact"]["artifact_id"], lineage)
  scientific = Any[]
  for key in (:candidate_manifold_sets, :candidate_ground_spaces, :ground_space_series_branches,
      :modular_data_series_branches, :modular_s, :modular_t, :fusion_rules, :modular_routes,
      :candidate_lineage_artifacts, :finite_size_scaling_branches)
    append!(scientific, get(options, key, Any[]))
  end
  checks = Any[Dict{String, Any}("check_id" => "scientific-parent-closure", "status" => "PASS")]
  for binding in sort(get(options, :candidate_manifold_sets, Any[]); by = b -> b["artifact"]["data"]["size_id"])
    data = binding["artifact"]["data"]
    for c in data["candidates"]
      gid = SummaryForTest.planned_ground_id(c)
      sb = [b for b in get(options, :modular_s, Any[]) if any(p -> p["artifact_id"] == gid, b["artifact"]["parent_artifacts"])]
      tb = [b for b in get(options, :modular_t, Any[]) if any(p -> p["artifact_id"] == gid, b["artifact"]["parent_artifacts"])]
      fb = [b for b in get(options, :fusion_rules, Any[]) if get(b["artifact"]["data"], "source_s_artifact_id", nothing) in [b["artifact"]["artifact_id"] for b in sb]]
      sections = Dict("s" => SummaryForTest.project_s_for_size(sb), "t" => SummaryForTest.project_t_for_size(tb),
        "fusion" => SummaryForTest.project_fusion_for_size(sb; fusion_bindings = fb))
      for observable in ("s", "t", "fusion")
        section = sections[observable]
        haskey(section, "evaluation_state") || SummaryForTest.evaluation_projection!(section, observable == "s" ? sb : observable == "t" ? tb : fb; observable)
        state = Dict{String, Any}("size_id" => data["size_id"], "candidate_id" => c["candidate_id"],
          "dimension" => c["dimension"], "observable" => observable)
        for key in ("evaluation_state", "result_state", "reason_code")
          state[key] = section[key]
        end
        if state["evaluation_state"] != "COMPLETED"
          state["evaluation_state"] = c["follow_up_status"] == "ELIGIBLE" ? "NOT_RUN" : "NOT_REQUESTED"
          state["reason_code"] = c["follow_up_status"] == "ELIGIBLE" ? "FOLLOW_UP_NOT_RUN" : "NOT_REQUESTED"
        end
        merge!(state, get(test_state_overrides, (c["candidate_id"], observable), Dict()))
        push!(checks, Dict("check_id" => "candidate_follow_up_state_v1", "status" => "PASS", "observed" => state))
      end
    end
  end
  options[:evidence_validation] = validation_binding(scientific; checks)
  LAST_CANDIDATE_BINDINGS[] = vcat(scientific, [options[:evidence_validation]])
  return SummaryForTest.assemble_numerical_validation_summary_artifact(metadata; options...)
end

function candidate_summary_fixture(energies; size_id = "size-1", L = 4,
    family_id = "symmetry_resolved_restarted_lanczos",
    display_name = "symmetry-resolved restarted Lanczos method", coverage = "LOW_ENERGY_COVERED",
    maximum_dimension = length(energies) - 1, residuals = fill(1.0e-12, length(energies)))
  h = ArtifactValidationForTest.LatticeNumericsHarness
  method = Dict{String, Any}("method_family_id" => family_id, "display_name" => display_name,
    "representation" => "common occupation basis", "verified_symmetries_used" => ["particle_number"],
    "implementation_id" => "anonymous-diagonalization", "environment_id" => "diagnostics")
  source = summary_artifact("low-energy-spectrum-v1", "spectrum.$(size_id)", Dict{String, Any}(
    "energies" => Float64.(energies), "residuals" => residuals,
    "state_mappings" => [Dict("sorted_index" => i, "discovery_index" => i) for i in 0:length(energies)-1],
    "coverage_status" => coverage, "next_state_evidence" => "independently checked stored states"))
  source["implementation"] = Dict("implementation_id" => method["implementation_id"])
  source["environment"] = Dict("environment_id" => "diagnostics")
  source["numerical_controls"] = [
    Dict("name" => "size_id", "semantic_role" => "physical_scope", "value" => size_id),
    Dict("name" => "execution_method", "semantic_role" => "lossless_transform", "value" => method),
    Dict("name" => "low_energy_coverage", "semantic_role" => "physical_scope", "value" => Dict(
      "enumerated_sectors" => ["fixed-number"], "expected_sectors" => ["fixed-number"],
      "global_guard_passed" => true, "requested_state_count" => length(energies), "converged_state_count" => length(energies)))
  ]
  data = h.LowEnergyManifoldCandidates.enumerate_low_energy_manifolds(source;
    size_id, maximum_dimension, execution_method = method)
  candidates = summary_artifact("low-energy-manifold-candidates-v1", "candidates.$(size_id)", data;
    parents = [summary_parent(source["artifact_type"], source["artifact_id"])])
  binding = summary_binding(candidates; size_id, L1 = L, L2 = L, N_sites = L^2,
    size_metric_value = Float64(L), shape_family_id = "square")
  grounds = [summary_binding(summary_artifact("ground-space-v1", SummaryForTest.planned_ground_id(c),
    Dict("dimension" => c["dimension"], "member_indices" => c["member_indices"],
      "energy_spread" => c["multiplet_width"], "separation_to_next" => c["edge_excitation_gap"],
      "clustering_criterion" => "quasi_degenerate_low_energy_candidate_v1", "outcome" => "PASS");
    parents = [summary_parent(candidates["artifact_type"], candidates["artifact_id"]), summary_parent(source["artifact_type"], source["artifact_id"])]))
    for c in data["candidates"] if c["follow_up_status"] == "ELIGIBLE"]
  binding["test_lineage_artifacts"] = [summary_binding(source)]
  return (candidates = binding, grounds = grounds, source = summary_binding(source))
end

@testset "candidate summary separates exact multiplicity and finite-size manifolds" begin
  h = ArtifactValidationForTest.LatticeNumericsHarness
  fixture = candidate_summary_fixture([0, 0.010565533, 0.569813943, 0.569813943 + 1.0e-12])
  source = fusion_ready_s("modular-s.candidate"; ground_id = only(fixture.grounds)["artifact"]["artifact_id"])
  source["artifact"]["data"]["result_matrix"]["real"][1][1] += 0.2
  failed_fusion = independent_fusion_binding(source)
  artifact = candidate_summary_artifact(summary_metadata();
    candidate_manifold_sets = [fixture.candidates], candidate_ground_spaces = fixture.grounds,
    modular_s = [source], fusion_rules = [failed_fusion])
  data = artifact["data"]
  row = only(data["ground_state_degeneracy"]["per_size"])
  @test row["exact_ground_eigenspace_multiplicity"] == 1
  @test [c["dimension"] for c in row["candidate_manifolds"]] == [2, 3]
  @test row["candidate_manifolds"][1]["splitting_to_gap_ratio"] ≈ 0.018892378 atol = 2.0e-9
  result = only(data["modular_data"]["per_size"])
  @test !haskey(result, "s")
  parents = LAST_CANDIDATE_BINDINGS[]
  context = (registry = Dict(b["artifact"]["artifact_id"] => b["artifact"] for b in parents),
    sources = Dict(b["artifact"]["artifact_id"] => SummaryForTest.parent_reference(b, "test source") for b in parents))
  @test h.NumericalSummaryValidation.validate_ground(data["ground_state_degeneracy"], Set(["size-1"]), context)
  @test h.NumericalSummaryValidation.validate_modular(data["modular_data"], Set(["size-1"]), context)
  bad_ground = deepcopy(data["ground_state_degeneracy"])
  bad_ground["per_size"][1]["exact_ground_eigenspace_multiplicity"] = 2
  @test_throws ErrorException h.NumericalSummaryValidation.validate_ground(bad_ground, Set(["size-1"]), context)
  bad_ground = deepcopy(data["ground_state_degeneracy"])
  pop!(bad_ground["per_size"][1]["candidate_manifolds"])
  @test_throws ErrorException h.NumericalSummaryValidation.validate_ground(bad_ground, Set(["size-1"]), context)
  bad_ground = deepcopy(data["ground_state_degeneracy"])
  bad_ground["per_size"][1]["method"]["display_name"] = "unrecorded method"
  @test_throws ErrorException h.NumericalSummaryValidation.validate_ground(bad_ground, Set(["size-1"]), context)
  bad_modular = deepcopy(data["modular_data"])
  bad_modular["per_size"][1]["candidate_manifold_results"][1]["dimension"] = 3
  @test_throws ErrorException h.NumericalSummaryValidation.validate_modular(bad_modular, Set(["size-1"]), context)
  bad_modular = deepcopy(data["modular_data"])
  bad_modular["per_size"][1]["candidate_manifold_results"][1]["fusion"]["evaluation_state"] = "NOT_RUN"
  @test_throws ErrorException h.NumericalSummaryValidation.validate_modular(bad_modular, Set(["size-1"]), context)
  fusion = result["candidate_manifold_results"][1]["fusion"]
  @test fusion["evaluation_state"] == "COMPLETED"
  @test fusion["result_state"] == "QUALITY_CHECK_FAILED"
  complete_failure = candidate_summary_artifact(summary_metadata();
    candidate_manifold_sets = [fixture.candidates], candidate_ground_spaces = fixture.grounds,
    modular_s = [source], fusion_rules = [failed_fusion], test_state_overrides = Dict(
      ("size-1.q2", "t") => Dict("evaluation_state" => "NOT_REQUESTED", "result_state" => "UNRESOLVED", "reason_code" => "NOT_REQUESTED")))
  @test complete_failure["data"]["generation_status"] == "COMPLETE"
  @test complete_failure["data"]["modular_data"]["per_size"][1]["candidate_manifold_results"][1]["fusion"]["result_state"] == "QUALITY_CHECK_FAILED"
  schema = joinpath(REPOSITORY_ROOT, "lattice_numerics/library/common/artifacts/schemas/numerical-validation-summary-v1.schema.json")
  @test ArtifactValidationForTest.validate_registered_schema(artifact, schema) === nothing
  markdown = h.NumericalSummaryRenderer.render_numerical_summary(artifact).markdown
  @test occursin("Lowest-level multiplicity within numerical tolerance", markdown)
  @test occursin("| 4 × 4 | 1 | q = 2 |", markdown)
  @test occursin("calculated; no branch passed", markdown)
  @test occursin("Fusion coefficients were calculated", markdown)
  @test occursin("symmetry-resolved restarted Lanczos method", markdown)
  @test !occursin("size-1.q2", markdown)
  @test ncodeunits(markdown) <= 64 * 1024
  @test ncodeunits(h.Renderer.canonical_json(artifact)) <= 256 * 1024
  @test markdown == h.NumericalSummaryRenderer.render_numerical_summary(artifact).markdown
  repeated = candidate_summary_artifact(summary_metadata();
    candidate_manifold_sets = [fixture.candidates], candidate_ground_spaces = fixture.grounds,
    modular_s = [source], fusion_rules = [failed_fusion])
  @test h.Renderer.canonical_json(artifact) == h.Renderer.canonical_json(repeated)
  forged = deepcopy(failed_fusion); forged["candidate_id"] = "size-1.q3"
  @test_throws ErrorException RAW_ASSEMBLE_SUMMARY(summary_metadata();
    candidate_manifold_sets = [fixture.candidates], candidate_ground_spaces = fixture.grounds,
    modular_s = [source], fusion_rules = [forged])
  orphan = deepcopy(only(fixture.grounds)); orphan["artifact"]["artifact_id"] = "ground.orphan"
  @test_throws ErrorException RAW_ASSEMBLE_SUMMARY(summary_metadata();
    candidate_manifold_sets = [fixture.candidates], candidate_ground_spaces = [orphan])
end

@testset "candidate summary retains dimensions, request reasons, and independent methods" begin
  h = ArtifactValidationForTest.LatticeNumericsHarness
  first_size = candidate_summary_fixture([0, 0.001, 0.1, 20.0])
  second_size = candidate_summary_fixture([0, 0.001, 0.1, 20.0]; size_id = "size-2", L = 5,
    family_id = "stabilizer_formalism", display_name = "stabilizer method")
  overrides = Dict(("size-1.q2", "s") => Dict("evaluation_state" => "NOT_REQUESTED", "reason_code" => "NOT_REQUESTED"),
    ("size-1.q3", "s") => Dict("reason_code" => "RESOURCE_LIMIT"))
  artifact = candidate_summary_artifact(summary_metadata(["size-1", "size-2"]);
    candidate_manifold_sets = [first_size.candidates, second_size.candidates],
    candidate_ground_spaces = vcat(first_size.grounds, second_size.grounds), test_state_overrides = overrides)
  markdown = h.NumericalSummaryRenderer.render_numerical_summary(artifact).markdown
  @test occursin("Several candidate manifolds remain", markdown)
  @test occursin("symmetry-resolved restarted Lanczos method", markdown)
  @test occursin("stabilizer method", markdown)
  @test occursin("not requested", markdown)
  @test occursin("not run: resource limit", markdown)
  @test occursin("not evaluated: resource limit", markdown)
  @test !occursin("S matrix at the largest", markdown)
  markdown_lines = split(markdown, '\n')
  for header in (
      "| Size | Lowest-level multiplicity within numerical tolerance | Candidate low-energy manifold | δ/Δ | Follow-up calculation | Numerical method |",
      "| Size | Candidate manifold | Modular S | Modular T | Fusion rules |")
    header_line = findfirst(==(header), markdown_lines)
    @test header_line !== nothing
    rows = markdown_lines[header_line + 2:header_line + 5]
    @test all(startswith(row, "| ") for row in rows)
    @test all(startswith(row, "| 4 × 4 |") for row in rows[1:2])
    @test all(startswith(row, "| 5 × 5 |") for row in rows[3:4])
  end
  fixtures = [candidate_summary_fixture([0, 0.001, 0.1, 20.0]; size_id = "size-$(i)", L = i + 2) for i in 1:8]
  sets = [f.candidates for f in fixtures]
  sizes = ["size-$(i)" for i in 1:8]
  typical = candidate_summary_artifact(summary_metadata(sizes); candidate_manifold_sets = sets)
  reversed = candidate_summary_artifact(summary_metadata(sizes); candidate_manifold_sets = reverse(sets))
  @test ncodeunits(h.Renderer.canonical_json(typical)) <= 256 * 1024
  @test ncodeunits(h.NumericalSummaryRenderer.render_numerical_summary(typical).markdown) <= 64 * 1024
  @test h.Renderer.canonical_json(typical) == h.Renderer.canonical_json(reversed)
  @test h.NumericalSummaryRenderer.render_numerical_summary(typical).markdown == h.NumericalSummaryRenderer.render_numerical_summary(reversed).markdown
  for (spectrum, coverage) in (([0, 1, 2, 3], "LOW_ENERGY_COVERED"), ([0, 0.001, 0.1, 20.0], "INCOMPLETE"))
    f = candidate_summary_fixture(spectrum; coverage)
    output = candidate_summary_artifact(summary_metadata(); candidate_manifold_sets = [f.candidates])
    text = h.NumericalSummaryRenderer.render_numerical_summary(output).markdown
    if coverage == "INCOMPLETE"
      @test !occursin("No multi-state candidate passed", text)
      @test occursin("incomplete", text)
    else
      @test occursin("No multi-state candidate passed the numerical follow-up screen", text)
      @test occursin("no eligible multi-state low-energy manifold", text)
    end
  end
end

@testset "candidate size-dependence projections reject mutation and omission" begin
  h = ArtifactValidationForTest.LatticeNumericsHarness
  fixture = candidate_summary_fixture([0, 0.001, 0.1, 20.0])
  source = summary_binding(ground_series_from_specs([ground_spec("size-1", 4.0, 16)]))
  source["artifact"]["data"]["candidate_manifold_dimension"] = 2
  branch = Dict{String, Any}("dimension" => 2, "source_id" => source["artifact"]["artifact_id"],
    "source_locator" => "/data", "size_dependence" => SummaryForTest.project_ground_space(source, nothing)["size_dependence"])
  modular = summary_binding(summary_artifact("modular-data-series-v1", "series.candidate", compact_series_data()))
  modular["artifact"]["data"]["candidate_manifold_dimension"] = 2
  modular_branch = Dict{String, Any}("dimension" => 2,
    "size_dependence" => SummaryForTest.modular_series_projection(modular))
  for (binding, projected, artifact_type) in ((source, branch, "ground-space-series-v1"),
      (modular, modular_branch, "modular-data-series-v1"))
    context = (registry = Dict(binding["artifact"]["artifact_id"] => binding["artifact"],
        fixture.candidates["artifact"]["artifact_id"] => fixture.candidates["artifact"]),
      sources = Dict(binding["artifact"]["artifact_id"] => SummaryForTest.parent_reference(binding, "test source")))
    section = Dict{String, Any}("candidate_size_dependence" => [projected])
    @test h.NumericalSummaryValidation.validate_candidate_dependence(section, context, artifact_type)
    forged = deepcopy(section); forged["candidate_size_dependence"][1]["dimension"] = 3
    @test_throws ErrorException h.NumericalSummaryValidation.validate_candidate_dependence(forged, context, artifact_type)
    forged = deepcopy(section); forged["candidate_size_dependence"][1]["size_dependence"]["status"] = "invented"
    @test_throws ErrorException h.NumericalSummaryValidation.validate_candidate_dependence(forged, context, artifact_type)
    @test_throws ErrorException h.NumericalSummaryValidation.validate_candidate_dependence(Dict("candidate_size_dependence" => []), context, artifact_type)
    @test_throws ErrorException h.NumericalSummaryValidation.validate_candidate_dependence(Dict(), context, artifact_type)
  end
end

@testset "S T and fusion execution states remain independent of result quality" begin
  h = ArtifactValidationForTest.LatticeNumericsHarness
  renderer = h.NumericalSummaryRenderer
  for subject in (:s_matrix, :t_matrix, :fusion)
    for (evaluation, result, reason, expected) in (
        ("NOT_REQUESTED", "UNRESOLVED", "NOT_REQUESTED", "not requested"),
        ("NOT_RUN", "UNRESOLVED", "RESOURCE_LIMIT", "not run: resource limit"),
        ("COMPLETED", "AVAILABLE", "RESULT_REPORTED", "calculated and accepted"),
        ("COMPLETED", "AMBIGUOUS", "RESULT_REPORTED", subject == :fusion ? "several fusion rules" : "several matrices"),
        ("COMPLETED", "QUALITY_CHECK_FAILED", "QUALITY_CHECK_FAILED", subject == :fusion ? "no branch passed" : "quality checks failed"),
        ("NOT_RUN", "NOT_APPLICABLE", "ONE_DIMENSIONAL_MANIFOLD", "not applicable"),
        ("COMPLETED", "UNRESOLVED", "NUMERICAL_EVIDENCE_UNRESOLVED", "calculated; unresolved"))
      section = Dict("evaluation_state" => evaluation, "result_state" => result, "reason_code" => reason)
      @test occursin(expected, renderer.section_status_text(section, "unused", subject))
    end
  end
end

function candidate_validation_context()
  parents = LAST_CANDIDATE_BINDINGS[]
  return (registry = Dict(b["artifact"]["artifact_id"] => b["artifact"] for b in parents),
    sources = Dict(b["artifact"]["artifact_id"] => SummaryForTest.parent_reference(b, "test source") for b in parents))
end

@testset "sealed candidate accounting separates completion from numerical ambiguity" begin
  h = ArtifactValidationForTest.LatticeNumericsHarness
  fixture = candidate_summary_fixture([0, 0.001, 0.1, 20.0])
  states = Dict((c["candidate_id"], k) => Dict("evaluation_state" => "NOT_REQUESTED", "result_state" => "UNRESOLVED", "reason_code" => "NOT_REQUESTED")
    for c in fixture.candidates["artifact"]["data"]["candidates"] for k in ("s", "t", "fusion"))
  artifact = candidate_summary_artifact(summary_metadata(); candidate_manifold_sets = [fixture.candidates], test_state_overrides = states)
  data = artifact["data"]
  @test data["generation_status"] == "COMPLETE"
  @test data["ground_state_degeneracy"]["status"] == "COMPLETE"
  @test data["modular_data"]["status"] == "COMPLETE"
  @test length(data["modular_data"]["per_size"][1]["candidate_manifold_results"]) == 2
  context = candidate_validation_context()
  @test h.NumericalSummaryValidation.validate_modular(data["modular_data"], Set(["size-1"]), context)
  @test h.NumericalSummaryValidation.validate_completion(data, context)
  for change! in (
      d -> (d["generation_status"] = "PARTIAL"),
      d -> (d["source_selection_policy"]["validation_gate"]["status"] = "UNRESOLVED"),
      d -> (d["source_selection_policy"]["validation_gate"]["outcome"] = "FAIL"),
      d -> (d["source_selection_policy"]["validation_gate"]["cross_file_checks_passed"] = false))
    modified = deepcopy(data); change!(modified)
    @test_throws ErrorException h.NumericalSummaryValidation.validate_completion(modified, context)
  end
  for change! in (
      s -> (s["reason_code"] = "RESOURCE_LIMIT"),
      s -> delete!(s, "evaluation_state"),
      s -> delete!(s, "state_source"),
      s -> (s["state_source"]["source_locator"] = "/data/checks/4/observed"))
    mutated = deepcopy(data["modular_data"])
    change!(mutated["per_size"][1]["candidate_manifold_results"][1]["s"])
    @test_throws Exception h.NumericalSummaryValidation.validate_modular(mutated, Set(["size-1"]), context)
  end
  forged = deepcopy(fixture.candidates)
  forged["follow_up_requests"] = Dict("size-1.q2" => Dict("s" => Dict("reason_code" => "RESOURCE_LIMIT")))
  @test_throws ErrorException candidate_summary_artifact(summary_metadata(); candidate_manifold_sets = [forged])
  states[("size-1.q2", "s")] = Dict("evaluation_state" => "FAILED", "result_state" => "UNRESOLVED", "reason_code" => "IMPLEMENTATION_FAILURE")
  failed = candidate_summary_artifact(summary_metadata(); candidate_manifold_sets = [fixture.candidates], test_state_overrides = states)
  @test failed["data"]["generation_status"] == "COMPLETE"
  @test failed["data"]["ground_state_degeneracy"]["per_size"][1]["candidate_manifolds"][1]["follow_up_evaluation_state"] == "FAILED"
  @test occursin("started; failed before completion", h.NumericalSummaryRenderer.render_numerical_summary(failed).markdown)
  context = candidate_validation_context()
  @test h.NumericalSummaryValidation.validate_modular(failed["data"]["modular_data"], Set(["size-1"]), context)
  pending = candidate_summary_artifact(summary_metadata(); candidate_manifold_sets = [fixture.candidates])
  @test pending["data"]["modular_data"]["status"] == "PARTIAL"
  @test pending["data"]["generation_status"] == "PARTIAL"
  pending_complete = deepcopy(pending["data"]); pending_complete["generation_status"] = "COMPLETE"
  @test_throws ErrorException h.NumericalSummaryValidation.validate_completion(pending_complete, candidate_validation_context())
  forged_status = deepcopy(pending["data"]["modular_data"]); forged_status["status"] = "COMPLETE"
  @test_throws ErrorException h.NumericalSummaryValidation.validate_modular(forged_status, Set(["size-1"]), candidate_validation_context())
end

@testset "candidate search limits and unresolved numerical multiplicity remain visible" begin
  h = ArtifactValidationForTest.LatticeNumericsHarness
  for fixture in (candidate_summary_fixture([0, 0.001, 0.1, 20.0]; maximum_dimension = 5),
      candidate_summary_fixture([0, 5e-11, 1.0, 2.0]; residuals = [1e-9, 1e-9, 1e-12, 1e-12]))
    artifact = candidate_summary_artifact(summary_metadata(); candidate_manifold_sets = [fixture.candidates])
    record = only(artifact["data"]["ground_state_degeneracy"]["per_size"])
    markdown = h.NumericalSummaryRenderer.render_numerical_summary(artifact).markdown
    @test !occursin("No multi-state candidate passed", markdown)
    @test occursin("Lowest-level multiplicity within numerical tolerance", markdown)
    @test all(c -> c["ground_space_artifact_id"] === nothing, record["candidate_manifolds"])
    @test all(c -> c["planned_ground_space_artifact_id"] !== nothing, record["candidate_manifolds"])
    if !record["search_scope_complete"]
      @test occursin("More low-energy states are required", markdown)
      @test artifact["data"]["generation_status"] == "PARTIAL"
    else
      @test record["exact_ground_eigenspace_multiplicity"] === nothing
      @test record["multiplicity_resolution_status"] == "UNRESOLVED"
      @test occursin("| 4 × 4 | unresolved | q = 2 |", markdown)
    end
    schema = joinpath(REPOSITORY_ROOT, "lattice_numerics/library/common/artifacts/schemas/numerical-validation-summary-v1.schema.json")
    @test ArtifactValidationForTest.validate_registered_schema(artifact, schema) === nothing
  end
end

@testset "candidate scaling fits bind one dimension geometry and ground series" begin
  h = ArtifactValidationForTest.LatticeNumericsHarness
  fixtures = [candidate_summary_fixture([0, 0.001, 0.1, 20.0]; size_id = "size-$i", L = i + 3) for i in 1:2]
  series, scalings = Any[], Any[]
  for q in (2, 3)
    scaling = scaling_binding(status = "QUANTITATIVE", estimate = q / 100, interval = [q / 200, q / 50])
    scaling["artifact"]["artifact_id"] = "finite-scaling.q$q"
    scaling["path"] = "$(SUMMARY_RUN_PREFIX)/finite-scaling.q$q.json"
    ground = summary_binding(ground_series_from_specs([ground_spec("size-$i", Float64(i + 3), (i + 3)^2; q,
      ground_space_artifact_id = "ground.size-$i.q$q") for i in 1:2]; artifact_id = "ground-series.q$q", scaling_id = scaling["artifact"]["artifact_id"]))
    ground["artifact"]["data"]["candidate_manifold_dimension"] = q
    scaling["artifact"]["numerical_controls"] = [Dict("name" => "candidate_branch_binding", "semantic_role" => "physical_scope", "value" => Dict(
      "candidate_manifold_dimension" => q, "shape_family_id" => "square", "ground_space_series_artifact_id" => ground["artifact"]["artifact_id"]))]
    points = Any[]
    for (point, metric) in zip(ground["artifact"]["data"]["size_points"], ground["artifact"]["data"]["per_size_metrics"])
      point["low_energy_spectrum_artifact_id"] = "spectrum.$(point["size_id"])"
      point["commensurability_class"] = "compatible"
      for (key, kind) in (("low_energy_spectrum_artifact_id", "low-energy-spectrum-v1"),
          ("ground_space_artifact_id", "ground-space-v1"))
        parent = summary_parent(kind, point[key])
        push!(ground["artifact"]["parent_artifacts"], deepcopy(parent))
        push!(scaling["artifact"]["parent_artifacts"], deepcopy(parent))
      end
      fit_point = Dict{String, Any}(key => point[key] for key in ("size_id", "low_energy_spectrum_artifact_id",
        "ground_space_artifact_id", "size_metric_value", "N_sites", "shape_family_id", "commensurability_class"))
      fit_point["value"] = metric["width_to_gap_ratio"]
      fit_point["uncertainty"] = 0.01
      push!(points, fit_point)
    end
    scaling["artifact"]["data"]["quantities"][1]["data_points"] = points
    push!(series, ground); push!(scalings, scaling)
  end
  artifact = candidate_summary_artifact(summary_metadata(["size-1", "size-2"]);
    candidate_manifold_sets = [f.candidates for f in fixtures], ground_space_series_branches = series, finite_size_scaling_branches = scalings)
  section = artifact["data"]["ground_state_degeneracy"]
  @test [b["size_dependence"]["thermodynamic_estimate"] for b in section["candidate_size_dependence"]] == [0.02, 0.03]
  @test [b["size_dependence"]["confidence_interval"] for b in section["candidate_size_dependence"]] == [[0.01, 0.04], [0.015, 0.06]]
  context = candidate_validation_context()
  @test h.NumericalSummaryValidation.validate_candidate_dependence(section, context, "ground-space-series-v1")
  @test occursin("confidence interval", h.NumericalSummaryRenderer.render_numerical_summary(artifact).markdown)
  modified = deepcopy(section)
  modified["candidate_size_dependence"][1]["size_dependence"]["thermodynamic_estimate"] = 0.3
  @test_throws ErrorException h.NumericalSummaryValidation.validate_candidate_dependence(modified, context, "ground-space-series-v1")
  for key in ("candidate_manifold_dimension", "shape_family_id", "ground_space_series_artifact_id")
    changed = deepcopy(scalings)
    changed[1]["artifact"]["numerical_controls"][1]["value"][key] = key == "candidate_manifold_dimension" ? 3 : "another-branch"
    @test_throws ErrorException candidate_summary_artifact(summary_metadata(["size-1", "size-2"]);
      candidate_manifold_sets = [f.candidates for f in fixtures], ground_space_series_branches = series, finite_size_scaling_branches = changed)
  end
  for (key, value) in (("ground_space_artifact_id", "ground.size-1.q3"),
      ("low_energy_spectrum_artifact_id", "spectrum.another"), ("size_id", "another-size"),
      ("shape_family_id", "another-shape"), ("commensurability_class", "incompatible"),
      ("N_sites", 99), ("size_metric_value", 99.0), ("value", 0.9))
    changed = deepcopy(scalings)
    changed[1]["artifact"]["data"]["quantities"][1]["data_points"][1][key] = value
    @test_throws ErrorException candidate_summary_artifact(summary_metadata(["size-1", "size-2"]);
      candidate_manifold_sets = [f.candidates for f in fixtures], ground_space_series_branches = series, finite_size_scaling_branches = changed)
  end
  for change! in (
      b -> pop!(b["artifact"]["data"]["quantities"][1]["data_points"]),
      b -> (b["artifact"]["data"]["quantities"][1]["data_points"][2] = deepcopy(b["artifact"]["data"]["quantities"][1]["data_points"][1])),
      b -> (b["artifact"]["parent_artifacts"][1]["sha256"] = repeat("c", 64)))
    changed = deepcopy(scalings)
    change!(changed[1])
    @test_throws ErrorException candidate_summary_artifact(summary_metadata(["size-1", "size-2"]);
      candidate_manifold_sets = [f.candidates for f in fixtures], ground_space_series_branches = series, finite_size_scaling_branches = changed)
  end
  @test_throws ErrorException candidate_summary_artifact(summary_metadata(["size-1", "size-2"]);
    candidate_manifold_sets = [f.candidates for f in fixtures], ground_space_series_branches = series, finite_size_scaling_branches = scalings[1:1])
end

end
