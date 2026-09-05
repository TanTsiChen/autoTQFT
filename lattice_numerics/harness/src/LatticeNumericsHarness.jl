module LatticeNumericsHarness

include("diagnostics/Types.jl")
include("diagnostics/RegistryLoader.jl")
include("diagnostics/ApplicabilityResolver.jl")
include("diagnostics/PolicyResolver.jl")
include("diagnostics/SourceResolver.jl")
include("diagnostics/CriterionEvaluator.jl")
include("diagnostics/ScopeResolver.jl")
include("diagnostics/SuiteAssembler.jl")
include("diagnostics/ClaimEvaluator.jl")
include("diagnostics/MissingDataAssembler.jl")
include("diagnostics/ReportAssembler.jl")
include("diagnostics/Renderer.jl")
include("diagnostics/Exporter.jl")
include("campaign/SpectrumMetrics.jl")
include("campaign/LowEnergyManifoldCandidates.jl")
include("reporting/NumericalSummary.jl")
include("reporting/NumericalSummaryRenderer.jl")
include("runtime/WorkspaceLifecycle.jl")
include("runtime/RuntimeEnvironment.jl")

include("validation/SchemaCompatibility.jl")
include("validation/ArtifactClosure.jl")
include("validation/NumericalSummaryValidation.jl")
include("validation/ReportValidation.jl")

include("campaign/CampaignIndex.jl")
include("campaign/SectorCorrespondence.jl")
include("campaign/FiniteSizeScaling.jl")
include("campaign/SizeRoles.jl")
include("campaign/Feasibility.jl")
include("campaign/MethodPlanning.jl")
include("campaign/SpectrumSeries.jl")

include("topology/LocalIndistinguishability.jl")
include("topology/TwistSubspaceTracking.jl")
include("topology/MESMinimaClustering.jl")
include("topology/MESBranchEnumeration.jl")
include("topology/ModularAlignment.jl")
include("topology/ModularQuality.jl")
include("topology/ModularSeries.jl")
include("topology/VerlindeBranches.jl")

include("validation/BenchmarkEligibility.jl")

using .HarnessTypes: RenderingBudget, DEFAULT_RENDERING_BUDGET
using .RegistryLoader: find_repository_root, load_harness_registries
using .ApplicabilityResolver: project_criterion_status, validate_state_tuple, rule_applicable,
  validate_criterion_state!
using .PolicyResolver: resolve_policy, threshold_from_policy
using .SourceResolver: SOURCE_ADAPTERS, resolve_typed_source, unresolved_source_receipt
using .CriterionEvaluator: compare_values, evaluate_criterion
using .ScopeResolver: select_scopes, quantify_scopes
using .SuiteAssembler: assemble_observable_diagnostic, assemble_complete_observable_diagnostic
using .ClaimEvaluator: evaluate_claim, assemble_claim_ledger
using .MissingDataAssembler: assemble_missing_data_ledger
using .ReportAssembler: assemble_comprehensive_report, assemble_comprehensive_report_artifact,
  assemble_report_envelope
using .Renderer: render_bounded_markdown, summarize_for_rendering, objective_language_lint,
  rendering_budget_record, rendering_receipt_data, rendering_receipt_envelope
using .Exporter: export_diagnostics, validate_export_allowlist, export_manifest_envelope
using .NumericalSummary: assemble_numerical_validation_summary,
  assemble_numerical_validation_summary_artifact, numerical_summary_envelope,
  validate_modular_data_series_semantics, validate_modular_data_series_closure
using .NumericalSummaryRenderer: DEFAULT_NUMERICAL_SUMMARY_BUDGET,
  render_numerical_summary,
  numerical_summary_rendering_receipt_data, numerical_summary_rendering_receipt_envelope,
  numerical_summary_renderer_source_sha256, numerical_summary_template_sha256
using .WorkspaceLifecycle: WorkspaceBusyError, WorkspaceSafetyError,
  WORKSPACE_LIFECYCLE_SOURCE_SHA256, with_fresh_workspace
using .RuntimeEnvironment: RuntimeEnvironmentSpec, runtime_environment_path,
  prepare_runtime_environment
using .SchemaCompatibility: validate_schema_locks, schema_family
using .ArtifactClosure: validate_source_receipt_closure
using .NumericalSummaryValidation: validate_numerical_summary_closure
using .ReportValidation: validate_v2_criterion!, validate_v2_report!
using .SpectrumMetrics: analyze_spectrum, conservative_bounds, coverage_receipt,
  residual_role_summary
using .LowEnergyManifoldCandidates: enumerate_low_energy_manifolds, candidate_set_envelope,
  materialize_candidate_ground_spaces, validate_candidate_set,
  validate_candidate_ground_space, candidate_branch_lineage, execute_candidate_branches,
  execute_candidate_workflow_stages
using .MethodPlanning: build_method_candidates
using .CampaignIndex: CampaignEntry, CampaignIndexData, build_campaign_index,
  campaign_entries, select_campaign_entries
using .SectorCorrespondence: ALLOWED_TRANSFORMATIONS, SectorTransform, SectorFingerprint,
  apply_transform, replay_correspondence, select_correspondence
using .FiniteSizeScaling: finite_size_analysis, fit_by_name
using .SizeRoles: SCIENTIFIC_SIZE_ROLES, SizeCandidate, RoleRequirement,
  assign_size_roles, role_set
using .Feasibility: ResourceBudget, FeasibilityCandidate, fixed_particle_dimension,
  resource_estimate, evaluate_feasibility, select_feasible_candidates,
  CapabilityRequest, SymmetryVerification, verify_commuting_symmetry,
  SmokeMeasurement, plan_execution, write_workflow_plan!
using .SpectrumSeries: COMMENSURABILITY_VARIABLES, SpectrumSizePoint, ShapeSelectionPolicy,
  SectorCorrespondenceBinding, select_shape_series, analyze_commensurability,
  analyze_dimension_consistency, analyze_sector_consistency, build_spectrum_series,
  build_candidate_spectrum_series
using .LocalIndistinguishability: ProjectedOperator, StructureFactorPoint,
  projection_metrics, analyze_local_indistinguishability, analyze_structure_factor
using .TwistSubspaceTracking: track_twist_path, adaptive_twist_tracking
using .MESMinimaClustering: MESRestart, coordinate_distance, cluster_mes_minima
using .MESBranchEnumeration: MESCandidate, enumerate_mes_bases, pair_cross_cut_branches
using .ModularAlignment: blind_modular_alignment, replay_blind_alignment
using .ModularQuality: ReversibleGauge, apply_reversible_gauge, evaluate_modular_quality,
  compare_modular_sizes
using .ModularSeries: compare_modular_t_sizes, assemble_modular_data_series,
  modular_data_series_envelope, assemble_candidate_modular_data_series
using .VerlindeBranches: evaluate_verlinde_branches, build_fusion_rules_artifact, validate_fusion_rules_artifact
using .BenchmarkEligibility: SCIENTIFIC_ROLES, ScientificCheck, profile_requirements,
  benchmark_eligibility

export RenderingBudget, DEFAULT_RENDERING_BUDGET,
  find_repository_root, load_harness_registries,
  project_criterion_status, validate_state_tuple, rule_applicable, validate_criterion_state!,
  resolve_policy, threshold_from_policy,
  SOURCE_ADAPTERS, resolve_typed_source, unresolved_source_receipt,
  compare_values, evaluate_criterion,
  select_scopes, quantify_scopes,
  assemble_observable_diagnostic, assemble_complete_observable_diagnostic,
  evaluate_claim, assemble_claim_ledger,
  assemble_missing_data_ledger,
  assemble_comprehensive_report, assemble_comprehensive_report_artifact,
  assemble_report_envelope,
  render_bounded_markdown, summarize_for_rendering, objective_language_lint,
  rendering_budget_record, rendering_receipt_data, rendering_receipt_envelope,
  export_diagnostics, validate_export_allowlist, export_manifest_envelope,
  assemble_numerical_validation_summary, assemble_numerical_validation_summary_artifact,
  numerical_summary_envelope, validate_modular_data_series_semantics,
  validate_modular_data_series_closure,
  DEFAULT_NUMERICAL_SUMMARY_BUDGET, render_numerical_summary,
  numerical_summary_rendering_receipt_data, numerical_summary_rendering_receipt_envelope,
  numerical_summary_renderer_source_sha256, numerical_summary_template_sha256,
  WorkspaceBusyError, WorkspaceSafetyError, WORKSPACE_LIFECYCLE_SOURCE_SHA256,
  with_fresh_workspace,
  RuntimeEnvironmentSpec, runtime_environment_path, prepare_runtime_environment,
  validate_schema_locks, schema_family,
  validate_source_receipt_closure,
  validate_numerical_summary_closure,
  validate_v2_criterion!, validate_v2_report!,
  analyze_spectrum, conservative_bounds, coverage_receipt, residual_role_summary,
  enumerate_low_energy_manifolds, candidate_set_envelope, materialize_candidate_ground_spaces,
  validate_candidate_set, validate_candidate_ground_space, candidate_branch_lineage,
  execute_candidate_branches, execute_candidate_workflow_stages, build_method_candidates,
  CampaignEntry, CampaignIndexData, build_campaign_index, campaign_entries,
  select_campaign_entries, ALLOWED_TRANSFORMATIONS, SectorTransform, SectorFingerprint,
  apply_transform, replay_correspondence, select_correspondence,
  finite_size_analysis, fit_by_name,
  SCIENTIFIC_SIZE_ROLES, SizeCandidate, RoleRequirement, assign_size_roles, role_set,
  ResourceBudget, FeasibilityCandidate, fixed_particle_dimension, resource_estimate,
  evaluate_feasibility, select_feasible_candidates,
  CapabilityRequest, SymmetryVerification, verify_commuting_symmetry,
  SmokeMeasurement, plan_execution, write_workflow_plan!,
  COMMENSURABILITY_VARIABLES, SpectrumSizePoint, ShapeSelectionPolicy,
  SectorCorrespondenceBinding, select_shape_series, analyze_commensurability,
  analyze_dimension_consistency, analyze_sector_consistency, build_spectrum_series,
  build_candidate_spectrum_series,
  ProjectedOperator, StructureFactorPoint, projection_metrics,
  analyze_local_indistinguishability, analyze_structure_factor,
  track_twist_path, adaptive_twist_tracking,
  MESRestart, coordinate_distance, cluster_mes_minima,
  MESCandidate, enumerate_mes_bases, pair_cross_cut_branches,
  blind_modular_alignment, replay_blind_alignment,
  ReversibleGauge, apply_reversible_gauge, evaluate_modular_quality, compare_modular_sizes,
  compare_modular_t_sizes, assemble_modular_data_series, modular_data_series_envelope,
  assemble_candidate_modular_data_series,
  evaluate_verlinde_branches, build_fusion_rules_artifact, validate_fusion_rules_artifact,
  SCIENTIFIC_ROLES, ScientificCheck, profile_requirements, benchmark_eligibility

end
