# Common Implementation Registry

The machine-readable authority is
`lattice_numerics/library/common/implementations/registry.toml`. A common
workflow contract is not callable merely because its manifest exists.

| Capability ID | Entry point | Status | Smoke gate |
| --- | --- | --- | --- |
| `torus_ground_space_degeneracy` | None | `specification_only` | Ground grouping agrees with independent covered-spectrum controls |
| `finite_size_scaling` | `lattice_numerics/harness/src/campaign/FiniteSizeScaling.jl` | `experimental` | Synthetic finite-gap, closing-gap, overfit, model-spread, and leave-one-out controls pass |
| `ground_space_stability_series` | `lattice_numerics/harness/src/campaign/SpectrumSeries.jl` | `experimental` | Candidate dimensions, conservative gaps, commensurability, and sector maps replay |
| `local_indistinguishability` | `lattice_numerics/harness/src/topology/LocalIndistinguishability.jl` | `experimental` | Projected local operators agree with direct dense controls and retain worst offenders |
| `modular_route_selection` | None | `specification_only` | Every homology, cut, broken-symmetry, and leakage route control passes |
| `topological_order_diagnosis` | None | `specification_only` | Evidence ladders replay and spectral evidence alone never identifies topology |
| `spatial_renyi2` | None | `specification_only` | Purity and entropy agree with direct small-system contraction |
| `mes_search` | None | `specification_only` | Complete stable minima are recovered from independent starts |
| `modular_s_two_basis` | None | `specification_only` | Raw overlap and reported gauge alignment replay |
| `modular_s_three_basis` | None | `specification_only` | Three-basis consistency and orientation checks pass |
| `modular_quality` | `lattice_numerics/harness/src/topology/ModularQuality.jl` | `experimental` | Raw and blind-aligned algebra checks replay on their declared matrix roles |
| `modular_t_mapping_class` | None | `specification_only` | Mapping-class parent and ambiguity retention replay |
| `tee_from_scaling` | None | `specification_only` | Scaling or region-combination estimator passes synthetic controls |
| `tee_from_modular_s` | None | `specification_only` | Vacuum-dependent inference preserves label ambiguity |
| `single_particle_band_geometry` | None | `specification_only` | Real-space/Bloch, Hermiticity, gap, and Chern controls pass |
| `campaign_index_builder` | `lattice_numerics/harness/src/campaign/CampaignIndex.jl` | `experimental` | Campaign entries and shape-role selections replay under input reversal |
| `campaign_size_role_selector` | `lattice_numerics/harness/src/campaign/SizeRoles.jl` | `experimental` | Role-specific structural prerequisites fail closed and emit deterministic receipts |
| `spectrum_metrics_postprocessor` | `lattice_numerics/harness/src/campaign/SpectrumMetrics.jl` | `experimental` | q=1 applicability, residual roles, conservative bounds, and coverage replay |
| `sector_correspondence_resolver` | `lattice_numerics/harness/src/campaign/SectorCorrespondence.jl` | `experimental` | Only allowlisted measured-fingerprint transformations survive correspondence replay |
| `twist_subspace_tracker` | `lattice_numerics/harness/src/topology/TwistSubspaceTracking.jl` | `experimental` | Parallel transport and every scientific refinement trigger replay with bounded stops |
| `mes_minima_clusterer` | `lattice_numerics/harness/src/topology/MESMinimaClustering.jl` | `experimental` | Full-feature blind minima clustering is deterministic and payload-backed |
| `mes_branch_enumerator` | `lattice_numerics/harness/src/topology/MESBranchEnumeration.jl` | `experimental` | Every normalized orthogonal converged reproducible blind branch and cross-cut pair is retained |
| `modular_alignment_postprocessor` | `lattice_numerics/harness/src/topology/ModularAlignment.jl` | `experimental` | Blind label and phase alignment replays without target or post-seal input |
| `verlinde_branch_evaluator` | `lattice_numerics/harness/src/topology/VerlindeBranches.jl` | `experimental` | Every denominator-safe vacuum branch retains integer and fusion-ring checks |
| `criterion_state_projector` | `lattice_numerics/tools/project_criterion_state.jl` | `experimental` | Every valid v2 state tuple projects deterministically without verdict collapse |
| `applicability_resolver` | `lattice_numerics/harness/src/diagnostics/ApplicabilityResolver.jl` | `experimental` | Registered applicability rules replay from verified facts and reject unsupported rule IDs |
| `policy_resolver` | `lattice_numerics/tools/resolve_diagnostic_policy.jl` | `experimental` | Origin priority, override authority, exact dotted policy paths, operators, and units replay |
| `source_resolver` | `lattice_numerics/tools/resolve_diagnostic_sources.jl` | `experimental` | Registered adapters resolve typed operands and preserve explicit missing-source receipts |
| `criterion_evaluator` | `lattice_numerics/tools/evaluate_criterion.jl` | `experimental` | V2 state, source, threshold, uncertainty, and comparison replay pass synthetic controls |
| `observable_diagnostic_assembler` | `lattice_numerics/tools/assemble_diagnostics.jl` | `experimental` | Every v2 suite criterion is emitted exactly once per scope with exact counts |
| `missing_data_assembler` | `lattice_numerics/harness/src/diagnostics/MissingDataAssembler.jl` | `experimental` | Missing inputs produce deterministic actions without fabricating failures |
| `scope_resolver` | `lattice_numerics/tools/resolve_diagnostic_scope.jl` | `experimental` | Registered selectors, filters, and quantifiers preserve every repeated criterion scope |
| `claim_ledger_evaluator` | `lattice_numerics/tools/evaluate_claims.jl` | `experimental` | Scoped aggregation and contradiction rules replay without benchmark authority |
| `comprehensive_report_assembler` | `lattice_numerics/tools/assemble_comprehensive_report.jl` | `experimental` | V2 report envelopes bind diagnostics, scoped claims, missing-data actions, and artifact closure |
| `comprehensive_report_renderer` | `lattice_numerics/tools/render_diagnostic_report.jl` | `experimental` | Bounded repeated rendering is byte-identical, reference-preserving, and row-complete |
| `diagnostic_report_validator` | `lattice_numerics/tools/validate_diagnostic_report.jl` | `experimental` | Schema family, closure, benchmark firewall, language, and rendering receipts replay |
| `diagnostic_exporter` | `lattice_numerics/tools/export_diagnostics.jl` | `experimental` | Allowlisted archives are link-safe, sealed-only, normalized, and byte-identical |
| `benchmark_eligibility_evaluator` | `lattice_numerics/harness/src/validation/BenchmarkEligibility.jl` | `experimental` | Scientific-role requirements fail closed before any post-seal oracle comparison |
| `diagnostic_schema_compatibility_validator` | `lattice_numerics/harness/src/validation/SchemaCompatibility.jl` | `experimental` | Locked schema families and the immutable legacy renderer hash replay exactly |
| `modular_data_series` | `lattice_numerics/harness/src/topology/ModularSeries.jl` | `experimental` | Only the main S result enters physical-size-ordered comparisons, and missing shared T labels fail closed without changing per-size availability |
| `numerical_validation_summary_assembler` | `lattice_numerics/tools/assemble_numerical_validation_summary.jl` | `experimental` | Ground ratios replay, display matrices and fusion rules are copied only at their selected sizes, and benchmark sources fail closed |
| `numerical_validation_summary_renderer` | `lattice_numerics/tools/render_numerical_validation_summary.jl` | `experimental` | Plain concise headings and statuses, bounded display matrices, objective-language lint, and repeated bytes replay |
| `low_energy_manifold_candidates` | `lattice_numerics/harness/src/campaign/LowEnergyManifoldCandidates.jl` | `experimental` | Declared search coverage, numerical multiplicity, conservative bounds, competing branches and manifest input identities replay |
| `capability_method_planning` | `lattice_numerics/harness/src/campaign/MethodPlanning.jl` | `experimental` | Anonymous capability records select only executable alternatives with independent smoke checks |
| `model_acceptance` | `lattice_numerics/tools/run_model_acceptance.jl` | `experimental` | Stub commands prove preflight order, immutable plans, failure evidence and one continuous lock |
| `workspace_lifecycle` | `lattice_numerics/harness/src/runtime/WorkspaceLifecycle.jl` | `experimental` | Temporary repository fixtures prove plain lifecycle messages, one locked cleanup per fresh calculation, and exception-safe release |

Promotion requires a nonempty entry point, source identity, focused tests, and
the listed smoke gate. No capability is currently promoted.

The diagnostic and scientific post-processing helpers are callable but remain
`experimental`. Every callable capability has one distinct entry point and a
SHA-256 source identity in the registry. Their status does not promote the ED
eigensolver, MES optimizer, raw Modular producer, TEE calculation, or final
scientific diagnosis.

## Diagnostic harness inventory

The package declaration and usage boundary are
`lattice_numerics/harness/Project.toml` and
`lattice_numerics/harness/README.md`. The package entry point is
`lattice_numerics/harness/src/LatticeNumericsHarness.jl`; the shared CLI JSON
and repository-path plumbing is
`lattice_numerics/tools/diagnostic_cli_common.jl`.

The diagnostic engine modules are:

- `lattice_numerics/harness/src/diagnostics/Types.jl`
- `lattice_numerics/harness/src/diagnostics/RegistryLoader.jl`
- `lattice_numerics/harness/src/diagnostics/ApplicabilityResolver.jl`
- `lattice_numerics/harness/src/diagnostics/PolicyResolver.jl`
- `lattice_numerics/harness/src/diagnostics/SourceResolver.jl`
- `lattice_numerics/harness/src/diagnostics/CriterionEvaluator.jl`
- `lattice_numerics/harness/src/diagnostics/ScopeResolver.jl`
- `lattice_numerics/harness/src/diagnostics/SuiteAssembler.jl`
- `lattice_numerics/harness/src/diagnostics/ClaimEvaluator.jl`
- `lattice_numerics/harness/src/diagnostics/MissingDataAssembler.jl`
- `lattice_numerics/harness/src/diagnostics/ReportAssembler.jl`
- `lattice_numerics/harness/src/diagnostics/Renderer.jl`
- `lattice_numerics/harness/src/diagnostics/Exporter.jl`

The campaign and scientific post-processing modules are:

- `lattice_numerics/harness/src/campaign/CampaignIndex.jl`
- `lattice_numerics/harness/src/campaign/Feasibility.jl`
- `lattice_numerics/harness/src/campaign/FiniteSizeScaling.jl`
- `lattice_numerics/harness/src/campaign/SectorCorrespondence.jl`
- `lattice_numerics/harness/src/campaign/SizeRoles.jl`
- `lattice_numerics/harness/src/campaign/SpectrumMetrics.jl`
- `lattice_numerics/harness/src/campaign/SpectrumSeries.jl`
- `lattice_numerics/harness/src/topology/LocalIndistinguishability.jl`
- `lattice_numerics/harness/src/topology/TwistSubspaceTracking.jl`
- `lattice_numerics/harness/src/topology/MESMinimaClustering.jl`
- `lattice_numerics/harness/src/topology/MESBranchEnumeration.jl`
- `lattice_numerics/harness/src/topology/ModularAlignment.jl`
- `lattice_numerics/harness/src/topology/ModularQuality.jl`
- `lattice_numerics/harness/src/topology/ModularSeries.jl`
- `lattice_numerics/harness/src/topology/VerlindeBranches.jl`
- `lattice_numerics/harness/src/reporting/NumericalSummary.jl`
- `lattice_numerics/harness/src/reporting/NumericalSummaryRenderer.jl`
- `lattice_numerics/harness/src/runtime/WorkspaceLifecycle.jl`

The validation boundary is implemented by:

- `lattice_numerics/harness/src/validation/ArtifactClosure.jl`
- `lattice_numerics/harness/src/validation/BenchmarkEligibility.jl`
- `lattice_numerics/harness/src/validation/ReportValidation.jl`
- `lattice_numerics/harness/src/validation/SchemaCompatibility.jl`
- `lattice_numerics/harness/src/legacy/validate_diagnostic_report_v1.jl`

Focused harness coverage is routed through
`lattice_numerics/harness/test/runtests.jl`, with
`lattice_numerics/harness/test/unit/diagnostics.jl`,
`lattice_numerics/harness/test/unit/campaign_orchestration.jl`,
`lattice_numerics/harness/test/unit/science_modules.jl`, and
`lattice_numerics/harness/test/integration/cli_smoke.jl` as its current test
surfaces. Report assembly, bounded rendering, and export use
`lattice_numerics/harness/test/unit/report_pipeline.jl`; independent archive,
portable-manifest, and source-file closure validation uses
`lattice_numerics/harness/test/integration/export_validation.jl`; scientific
fixture replay uses
`lattice_numerics/harness/test/regression/scientific_fixtures.jl`, and the
complete three-fixture diagnostic pipeline is replayed by
`lattice_numerics/harness/test/regression/end_to_end_fci.jl`. Workflow binding
is checked by `lattice_numerics/harness/test/integration/workflow_binding.jl`;
explicit timing, peak-RSS, size, and repeat-hash measurements are in
`lattice_numerics/harness/test/performance/report_pipeline_performance.jl`.
Fail-closed role, twist, MES, and Modular algebra behavior is covered by
`lattice_numerics/harness/test/unit/science_gap_completion.jl`.

The science regression inputs are declared by
`lattice_numerics/harness/test/fixtures/checkerboard_boson_nu_quarter_regression_v1/fixture.toml`
and
`lattice_numerics/harness/test/fixtures/honeycomb_fermion_nu_third_regression_v1/fixture.toml`.
The immutable-legacy control is
`lattice_numerics/harness/test/fixtures/honeycomb_boson_nu_half_legacy_regression_v1/fixture.toml`.
They are identity-free, hash-bound regression snapshots. The fixtures may
preserve post-seal comparison receipts, but they are not oracle inputs, live
run artifacts, or promoted solver implementations.
