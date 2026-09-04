using SHA
using TOML

@testset "ED workflow binds callable v2 post-processing without solver promotion" begin
  repository_root = LatticeNumericsHarness.find_repository_root()
  manifest_path = joinpath(
    repository_root,
    "lattice_numerics",
    "library",
    "ed",
    "workflows",
    "topological_order_diagnosis",
    "manifest.toml",
  )
  common_registry_path = joinpath(
    repository_root,
    "lattice_numerics",
    "library",
    "common",
    "implementations",
    "registry.toml",
  )
  ed_registry_path = joinpath(
    repository_root,
    "lattice_numerics",
    "library",
    "ed",
    "implementations",
    "registry.toml",
  )
  manifest = TOML.parsefile(manifest_path)
  common_registry = TOML.parsefile(common_registry_path)
  ed_registry = TOML.parsefile(ed_registry_path)
  common = Dict(
    String(entry["capability_id"]) => entry
    for entry in common_registry["implementations"]
  )
  ed = Dict(
    String(entry["capability_id"]) => entry
    for entry in ed_registry["implementations"]
  )
  stages = Dict(
    String(stage["stage_id"]) => stage
    for stage in manifest["stages"]
  )

  @test manifest["workflow_version"] == "2"
  @test manifest["status"] == "specification_only"
  comprehensive_artifact_types = Set([
    "observable-diagnostic-v2",
    "claim-ledger-v2",
    "comprehensive-topology-report-v2",
    "report-rendering-receipt-v2",
  ])
  unconditional_artifact_types = Set(String.(manifest["produces_artifacts"]["types"]))
  optional_artifact_types = Set(String.(manifest["optional_produces_artifacts"]["types"]))
  @test "numerical-validation-summary-v1" in unconditional_artifact_types
  @test "fusion-rules-v1" in optional_artifact_types
  @test "fusion-rules-v1" in manifest["optional_requires_artifacts"]["types"]
  fusion_inputs = only(input for input in manifest["optional_inputs"] if input["stage_id"] == "verlinde_branches_optional")
  @test Set(fusion_inputs["types"]) == Set(["modular-s-v1", "modular-s-v2"])
  @test "verlinde_branches_optional" in stages["numerical_summary"]["depends_on"]
  @test !("numerical-summary-rendering-receipt-v1" in unconditional_artifact_types)
  @test "numerical-summary-rendering-receipt-v1" in optional_artifact_types
  @test isempty(intersect(comprehensive_artifact_types, unconditional_artifact_types))
  @test issubset(Set([
    "ed-size-campaign-v2",
    "boundary-twist-flow-v2",
    "mes-basis-v2",
    "modular-s-v2",
    "modular-data-series-v1",
    "diagnostic-export-manifest-v1",
  ]), optional_artifact_types)
  @test issubset(comprehensive_artifact_types, optional_artifact_types)

  callable_common = [
    "campaign_index_builder",
    "campaign_size_role_selector",
    "spectrum_metrics_postprocessor",
    "low_energy_manifold_candidates",
    "capability_method_planning",
    "sector_correspondence_resolver",
    "finite_size_scaling",
    "ground_space_stability_series",
    "local_indistinguishability",
    "twist_subspace_tracker",
    "mes_minima_clusterer",
    "mes_branch_enumerator",
    "modular_alignment_postprocessor",
    "modular_quality",
    "verlinde_branch_evaluator",
    "modular_data_series",
    "numerical_validation_summary_assembler",
    "numerical_validation_summary_renderer",
    "observable_diagnostic_assembler",
    "claim_ledger_evaluator",
    "comprehensive_report_assembler",
    "comprehensive_report_renderer",
    "diagnostic_exporter",
  ]
  callable_paths = String[]
  for capability_id in callable_common
    @test haskey(common, capability_id)
    entry = common[capability_id]
    @test entry["status"] == "experimental"
    entry_point = String(entry["entry_point"])
    @test !isempty(entry_point)
    push!(callable_paths, entry_point)
    source_path = joinpath(repository_root, split(entry_point, '/')...)
    @test isfile(source_path)
    @test String(entry["source_sha256"]) == bytes2hex(sha256(read(source_path)))
  end
  @test length(callable_paths) == length(unique(callable_paths))

  @test ed["ed_feasibility_estimation"]["status"] == "experimental"
  feasibility_path = String(ed["ed_feasibility_estimation"]["entry_point"])
  @test isfile(joinpath(repository_root, split(feasibility_path, '/')...))
  @test String(ed["ed_feasibility_estimation"]["source_sha256"]) == bytes2hex(sha256(
    read(joinpath(repository_root, split(feasibility_path, '/')...)),
  ))

  for capability_id in (
    "finite_hilbert_matrix_free",
    "multi_size_spectrum_campaign",
    "sectorwise_lanczos",
    "state_reconstruction",
    "local_operator_ground_space_projection",
    "u1_boundary_twist_flow",
  )
    @test ed[capability_id]["status"] == "specification_only"
    @test isempty(String(ed[capability_id]["entry_point"]))
  end
  for capability_id in (
    "mes_search",
    "modular_route_selection",
    "modular_s_two_basis",
    "modular_s_three_basis",
    "modular_t_mapping_class",
    "topological_order_diagnosis",
  )
    @test common[capability_id]["status"] == "specification_only"
    @test isempty(String(common[capability_id]["entry_point"]))
  end

  @test stages["method_candidates"]["component"] == "capability_method_planning"
  @test stages["feasibility"]["depends_on"] == ["method_candidates"]
  @test stages["low_energy_manifold_candidates"]["depends_on"] == ["per_size_spectrum_metrics"]
  @test stages["candidate_ground_spaces"]["depends_on"] == ["low_energy_manifold_candidates"]
  @test stages["candidate_ground_spaces"]["iteration_key"] == ["size_id", "candidate_ground_space_artifact_id"]
  @test stages["modular_route"]["iteration_key"] == ["size_id", "candidate_ground_space_artifact_id"]
  @test "candidate_ground_spaces" in stages["modular_route"]["depends_on"]
  @test stages["ground_space_series"]["group_by"] == ["candidate_manifold_dimension", "shape_family_id"]
  @test stages["numerical_summary"]["completion_policy"] == "always_after_dependencies_terminal"
  @test "low-energy-manifold-candidates-v1" in optional_artifact_types
  @test stages["feasibility"]["component"] == "ed_feasibility_estimation"
  @test stages["campaign_index"]["component"] == "campaign_index_builder"
  @test stages["size_role_selection"]["component"] == "campaign_size_role_selector"
  @test stages["ground_space_series"]["component"] == "ground_space_stability_series"
  @test stages["twist_subspace_tracking_optional"]["component"] ==
    "twist_subspace_tracker"
  @test stages["mes_branch_enumeration_optional"]["component"] ==
    "mes_branch_enumerator"
  @test stages["modular_quality_optional"]["component"] == "modular_quality"
  @test stages["modular_data_series_optional"]["component"] ==
    "modular_data_series"
  @test Bool(stages["modular_data_series_optional"]["optional"])
  @test Set(String.(stages["modular_data_series_optional"]["depends_on"])) == Set([
    "ground_space_series",
    "modular_quality_optional",
    "verlinde_branches_optional",
  ])
  @test stages["modular_data_series_optional"]["depends_on_route_groups"] ==
    ["modular_calculation"]
  activation = stages["modular_data_series_optional"]["activation_policy"]
  @test activation["policy_id"] == "minimum_compatible_modular_records_v1"
  @test Int(activation["minimum_compatible_records"]) == 2
  @test Set(String.(activation["required_size_fields"])) == Set([
    "size_id", "shape_family_id", "size_metric_value", "N_sites",
  ])
  @test Bool(activation["same_shape_family"])
  @test Bool(activation["s_requires_equal_matrix_dimension"])
  @test Bool(activation["s_requires_reversible_gauge"])
  @test Bool(activation["t_requires_shared_anyon_permutation"])
  @test activation["t_common_phase_modes"] ==
    ["DIRECT", "PROJECTIVE_ONE_GLOBAL_PHASE"]
  @test activation["fusion_comparison_key"] ==
    "fusion_ring_isomorphism_class"

  @test Set(String.(stages["evidence_validation"]["depends_on"])) == Set([
    "ground_space_series",
    "finite_size_scaling",
    "local_indistinguishability_optional",
    "twist_subspace_tracking_optional",
    "modular_route",
    "modular_quality_optional",
    "verlinde_branches_optional",
    "modular_data_series_optional",
  ])
  @test stages["evidence_validation"]["depends_on_route_groups"] ==
    ["modular_calculation"]

  @test stages["numerical_summary"]["component"] ==
    "numerical_validation_summary_assembler"
  @test !Bool(get(stages["numerical_summary"], "optional", false))
  @test Set(String.(stages["numerical_summary"]["depends_on"])) == Set([
    "low_energy_manifold_candidates",
    "ground_space_series",
    "finite_size_scaling",
    "evidence_validation",
    "modular_route",
    "modular_quality_optional",
    "verlinde_branches_optional",
    "modular_data_series_optional",
  ])
  @test !haskey(stages["numerical_summary"], "depends_on_route_groups")
  @test stages["summary_rendering"]["component"] ==
    "numerical_validation_summary_renderer"
  @test !Bool(get(stages["summary_rendering"], "optional", false))
  @test stages["summary_rendering"]["depends_on"] == ["numerical_summary"]
  @test all(
    dependency -> !occursin("benchmark", lowercase(String(dependency))),
    vcat(
      stages["numerical_summary"]["depends_on"],
      stages["summary_rendering"]["depends_on"],
    ),
  )

  full_diagnostics_chain = [
    "diagnostic_assembly",
    "claim_evaluation",
    "comprehensive_report",
    "report_rendering",
    "diagnostic_export_optional",
  ]
  @test stages["diagnostic_assembly"]["component"] ==
    "observable_diagnostic_assembler"
  @test stages["claim_evaluation"]["component"] == "claim_ledger_evaluator"
  @test stages["comprehensive_report"]["component"] ==
    "comprehensive_report_assembler"
  @test stages["report_rendering"]["component"] ==
    "comprehensive_report_renderer"
  @test all(stage_id -> Bool(stages[stage_id]["optional"]), full_diagnostics_chain)
  @test stages["diagnostic_export_optional"]["depends_on"] ==
    ["report_rendering"]

  result_surface = manifest["result_surface"]
  @test result_surface["default_surface"] == "concise_summary"
  @test result_surface["default_files"] == [
    "outputs/summary/numerical_validation_summary.json",
    "outputs/summary/numerical_validation_summary.md",
  ]
  @test result_surface["default_artifact_types"] ==
    ["numerical-validation-summary-v1"]
  @test Bool(result_surface["full_diagnostics_requires_explicit_request"])
  @test result_surface["full_diagnostics_request_flag"] == "full_diagnostics"
  @test result_surface["full_diagnostics_stage_id"] ==
    "diagnostic_assembly"
  @test result_surface["full_diagnostics_artifact_type"] ==
    "diagnostic-export-manifest-v1"

  select_stage_ids = function(request_flags)
    selected = Set(
      String(stage["stage_id"])
      for stage in manifest["stages"]
      if !Bool(get(stage, "optional", false))
    )
    request_flag = String(result_surface["full_diagnostics_request_flag"])
    Bool(get(request_flags, request_flag, false)) || return selected
    pending = [String(result_surface["full_diagnostics_stage_id"])]
    while !isempty(pending)
      stage_id = popfirst!(pending)
      stage_id in selected && continue
      @test Bool(get(stages[stage_id], "optional", false))
      push!(selected, stage_id)
      for stage in manifest["stages"]
        candidate_id = String(stage["stage_id"])
        Bool(get(stage, "optional", false)) || continue
        stage_id in String.(get(stage, "depends_on", Any[])) || continue
        push!(pending, candidate_id)
      end
    end
    return selected
  end

  ordinary_stage_ids = select_stage_ids(Dict{String, Bool}())
  @test "numerical_summary" in ordinary_stage_ids
  @test "summary_rendering" in ordinary_stage_ids
  @test isempty(intersect(Set(full_diagnostics_chain), ordinary_stage_ids))

  full_diagnostics_stage_ids = select_stage_ids(Dict("full_diagnostics" => true))
  @test setdiff(full_diagnostics_stage_ids, ordinary_stage_ids) ==
    Set(full_diagnostics_chain)
  @test all(
    dependency -> dependency in full_diagnostics_stage_ids,
    Iterators.flatten(
      String.(stages[stage_id]["depends_on"])
      for stage_id in full_diagnostics_chain
    ),
  )

  route_group = only(manifest["route_groups"])
  @test route_group["iteration_key"] == ["size_id", "candidate_ground_space_artifact_id"]
  @test route_group["branch_execution_function"] == "execute_candidate_branches"
  route_branches = Dict(
    String(branch["route_value"]) => branch
    for branch in route_group["branches"]
  )
  without_mes = route_branches["MAPPING_CLASS_WITHOUT_MES"]
  @test without_mes["component"] == "modular_t_mapping_class"
  @test Set(String.(without_mes["expected_artifacts"])) == Set([
    "mapping-class-operator-v1",
    "modular-t-v1",
    "validation-report-v1",
  ])
end
