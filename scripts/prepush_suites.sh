#!/bin/sh
# prepush_suites: THE focused pre-push gate -- one gate, all entrances.  The native git
# pre-push hook (scripts/githooks/), the Bash-tool hook (scripts/hooks/prepush_gate.py) and
# the ops layer's ship verb (prototype/ops.py) all run THIS script, so a push made from any
# process meets the same gate as one typed at the shell.  Cadence rule owner:
# docs/REPOSITORY_GOVERNANCE.md.
#
# The repo commits CONTRACTS, never machines: any machine-local interpreter/env setup belongs
# in gitignored .autotqft/env.local (sourced when present, may export AUTOTQFT_PYTHON); the
# default is python3 from PATH.  Focused tests may invoke the configured pinned Julia
# environment.  External corpora and open-ended scientific campaigns are deliberately not run
# here; their source replayers and campaign drivers own those evidence-producing executions.
# Finite, deterministic release-boundary regressions explicitly listed below remain part of this
# gate even when they are long.
set -e
cd "$(dirname "$0")/.."

# Native Git hooks export repository-local variables such as GIT_DIR.  Once we
# have entered this worktree, clear that caller context so Git rediscovers this
# repository normally and tests that create independent fixture repositories
# cannot accidentally operate on the caller's worktree.
git_local_env_vars=$(git rev-parse --local-env-vars 2>/dev/null || true)
for git_local_env_var in $git_local_env_vars; do
    unset "$git_local_env_var"
done

[ -f .autotqft/env.local ] && . .autotqft/env.local
PY="${AUTOTQFT_PYTHON:-python3}"
echo "suite: privacy self-test"
./scripts/test_privacy_scan.sh
echo "suite: privacy scan (incremental, verified frontier)"
./scripts/privacy_scan.sh incremental
echo "suite: check_environment_test.py"
"$PY" scripts/check_environment_test.py
echo "suite: scientific_reference_check_test.py"
"$PY" scripts/scientific_reference_check_test.py
echo "suite: scientific_reference_check.py"
"$PY" scripts/scientific_reference_check.py
cd prototype
for t in db_schema_test.py kb_ingest_test.py kb_legacy_writer_boundary_test.py \
         kb_native_ingest_boundary_test.py \
         kb_spine_test.py kb_validity_test.py \
         fusion_rings_test.py fusion_realization_test.py mult_control_test.py \
         mult_control_a4_twisted_test.py \
         a4_neargroup_certificate_test.py \
         matrix_fusion_scheme_artifact_test.py \
         completeness_semantics_test.py \
         recognition_semantics_test.py kac_backend_test.py \
         external_error_dossier_test.py \
         dashboard_semantics_test.py classification_semantics_test.py \
         positive_strata_test.py resource_semantics_test.py s2_campaign_test.py \
         trace_form_independent_test.py \
         nocat_recert_test.py braided_campaign_test.py \
         canonical_identity_test.py \
         identity_domain_registry_test.py \
         identity_domain_registry_successor_test.py \
         scalar_refinement_artifact_test.py \
         spine_origin_test.py \
         spine_origin_v2_test.py \
         spine_record_test.py \
         kb_identity_v2_test.py \
         based_ring_canonical_sat_test.py \
         based_ring_canonical_lrat_test.py \
         based_ring_canonical_evidence_package_test.py \
         based_ring_canonicalization_integration_test.py \
         based_ring_canonical_release_candidate_test.py \
         solver_verifier_contract_test.py \
         solver_verifier_object_executor_test.py \
         solver_verifier_braided_child_executor_test.py \
         solver_verifier_frozen_family_test.py \
         solver_verifier_equivalence_executor_test.py \
         solver_verifier_solution_domain_test.py \
         solver_verifier_proposal_adapters_test.py \
         solver_verifier_proposal_adapters_v2_candidate_test.py \
         solver_verifier_proposal_bundle_v2_test.py \
         solver_verifier_normal_return_replay_candidate_test.py \
         solver_verifier_real_batch_v2_bridge_candidate_test.py \
         solver_verifier_causal_category_attempt_test.py \
         solver_verifier_causal_full_atlas_test.py \
         solver_verifier_scalar_fusion_coverage_test.py \
         solver_verifier_scalar_braiding_coverage_test.py \
         solver_verifier_scalar_braiding_empty_test.py \
         solver_verifier_transport_batch_test.py \
         solver_verifier_normal_return_batch_archive_candidate_test.py \
         closed_artifact_closure_test.py \
         closed_artifact_archive_test.py \
         solver_verifier_cr1_adapter_test.py \
         complete_envelope_cr1_bridge_test.py \
         complete_envelope_a1_oracle_capture_test.py \
         complete_envelope_a1_fresh_replay_test.py \
         complete_envelope_a1_scientific_crosswalk_test.py \
         complete_envelope_a1_differential_test.py \
         atlas_validator_component_registry_v14_test.py \
         atlas_validator_component_effective_v14_test.py \
         atlas_runtime_contract_v2_test.py \
         exact_runtime_attestation_test.py \
         exact_runtime_attestation_v2_test.py \
         exact_runtime_attestation_v3_test.py \
         solver_verifier_cr1_runtime_adapter_test.py \
         identity_domain_registry_artifact_v14_test.py \
         identity_domain_registry_artifact_v15_test.py \
         identity_domain_registry_artifact_v16_test.py \
         identity_domain_registry_artifact_v17_test.py \
         identity_domain_registry_artifact_v18_test.py \
         identity_domain_registry_artifact_v19_test.py \
         solver_verifier_cr1_successor_adapter_test.py \
         solver_verifier_scalar_a1_exact_intersection_fixture_test.py \
         solver_verifier_cr1_native_n_context_envelope_test.py \
         atlas_validator_component_registry_v15_test.py \
         atlas_validator_component_registry_v16_test.py \
         atlas_validator_component_effective_v16_test.py \
         atlas_runtime_contract_v3_test.py \
         atlas_fr_independent_c7_source_closure_test.py \
         atlas_fr_independent_c7_test.py \
         solver_verifier_cr1_independent_c6_test.py \
         solver_verifier_cr1_a1_construction_binding_test.py \
         solver_verifier_category_v2_candidate_test.py \
         solver_verifier_category_v2_profile_registry_test.py \
         solver_verifier_category_v2_release_candidate_test.py \
         solver_verifier_category_v2_release_profile_registry_test.py \
         solver_verifier_category_v2_release_scalar_a1_adapter_test.py \
         solver_verifier_category_v2_release_qualification_candidate_test.py \
         solver_verifier_category_v2_release_qualification_profile_registry_test.py \
         solver_verifier_category_v2_release_qualification_adapter_test.py \
         solver_verifier_category_v2_release_origin_support_candidate_test.py \
         solver_verifier_category_v2_release_origin_support_profile_registry_test.py \
         atlas_validator_component_registry_v23_test.py \
         atlas_validator_component_effective_v23_test.py \
         atlas_validator_component_effective_sealed_source_test.py \
         atlas_validator_component_effective_v24_test.py \
         atlas_validator_component_effective_v25_test.py \
         atlas_runtime_contract_v10_test.py \
         atlas_runtime_contract_v11_test.py \
         atlas_runtime_contract_v12_test.py \
         solver_verifier_category_v2_release_gate_test.py \
         scalar_a1_release_projection_boundary_audit_test.py \
         scalar_a1_release_dependency_gap_audit_test.py \
         scalar_a1_release_profile_registry_snapshot_test.py \
         scalar_a1_release_profile_callback_binding_test.py \
         scalar_a1_release_direct_profile_registry_test.py \
         scalar_a1_release_direct_profile_subregistries_test.py \
         atlas_fr_receipt_backed_subject_import_boundary_test.py \
         scalar_a1_release_instance_occurrence_observation_test.py \
         scalar_a1_release_direct_downstream_occurrence_observation_test.py \
         scalar_a1_release_callback_reachability_audit_test.py \
         scalar_a1_release_python_import_context_audit_test.py \
         scalar_a1_release_repository_byte_envelope_test.py \
         scalar_a1_release_profile_projection_test.py \
         scalar_a1_release_semantic_seed_manifest_test.py \
         scalar_a1_release_runtime_record_test.py \
         scalar_a1_release_runtime_contract_test.py \
         solver_verifier_category_v2_release_scalar_a1_direct_adapter_test.py \
         solver_verifier_category_v2_release_qualification_direct_runtime_test.py \
         solver_verifier_category_v2_release_direct_downstream_adapter_test.py \
         scalar_a1_release_authority_acceptance_audit_test.py \
         scalar_a1_release_authority_acceptance_audit_v2_test.py \
         scalar_a1_release_authority_positive_inventory_independent_test.py \
         scalar_a1_release_direct_chain_execution_inventory_test.py \
         scalar_a1_release_direct_chain_execution_inventory_independent_test.py \
         scalar_a1_release_clean_direct_terminal_replay_test.py \
         scalar_a1_release_independent_layer37_replay_test.py \
         scalar_a1_release_independent_layer49_replay_test.py \
         scalar_a1_release_independent_layer58_replay_test.py \
         scalar_a1_release_independent_layer62_replay_test.py \
         scalar_a1_release_independent_layer66_replay_test.py \
         scalar_a1_release_independent_layer70_replay_test.py \
         scalar_a1_release_independent_layer80_replay_test.py \
         scalar_a1_release_independent_layer83_replay_test.py \
         scalar_a1_release_independent_layer85_replay_test.py \
         scalar_a1_release_execution_boundary_manifest_test.py \
         scalar_a1_release_external_runtime_inventory_test.py \
         atlas_subject_artifact_registry_v12_test.py \
         atlas_subject_artifact_effective_v12_test.py \
         atlas_successor_runtime_candidate_test.py \
         atlas_successor_admission_v1_test.py \
         atlas_support_admission_v2_test.py \
         atlas_validation_session_test.py \
         atlas_record_assembly_engine_test.py \
         atlas_record_state_engine_test.py \
         canonical_identity_migration_test.py \
         migration_universe_test.py \
         atlas_migration_policy_registry_test.py \
         atlas_migration_views_test.py \
         atlas_validator_component_registry_test.py \
         atlas_n_primary_artifact_test.py \
         atlas_f_primary_artifact_test.py \
         atlas_f_scalar_subject_test.py \
         atlas_r_primary_artifact_test.py \
         atlas_r_scalar_subject_test.py \
         atlas_pivotal_primary_artifact_test.py \
         atlas_pivotal_scalar_subject_test.py \
         atlas_profile_registry_test.py \
         atlas_claim_contract_registry_test.py \
         atlas_claim_record_test.py \
         atlas_claim_state_test.py \
         atlas_release_gate_test.py \
         atlas_legacy_state_assembly_differential_test.py \
         atlas_claim_bundle_test.py \
         atlas_subject_artifact_registry_test.py \
         atlas_edge_profile_registry_test.py \
         atlas_edge_record_test.py \
         atlas_edge_catalog_test.py \
         atlas_refinement_subject_identity_test.py \
         discovery_claims_test.py \
         theory_candidate_test.py \
         discovery_campaign_test.py \
         first_positive_test.py \
         nocat_solver_contract_test.py \
         novelty_dossier_test.py \
         external_record_native_claim_profile_test.py \
         gen_kac_query_manifest_v2_test.py \
         source_universe_test.py \
         source_universe_own_canon_test.py \
         source_universe_own_canon_v2_candidate_test.py \
         source_universe_kac_test.py \
         source_universe_anyonwiki_test.py \
         source_universe_ghy_test.py \
         ghy_online_capture_test.py \
         source_universe_ghy_online_test.py \
         ghy_residual_resolution_test.py \
         ghy_lee_yang_dossier_test.py \
         t_ext_qual_dependency_closure_candidate_test.py \
         theory_boundary_registry_test.py \
         theory_boundary_gate_test.py \
         category_l0_release_test.py \
         category_l0_canon_test.py \
         symmetry_a1_s0_test.py \
         symmetry_a1_s1_test.py \
         symmetry_a1_s1_crosspath_test.py \
         production_specs_test.py \
         ops_test.py ring_pipeline_test.py run_manifest.py \
         negative_test.py numberfield_test.py metamorphic_test.py \
         lattice_contracts_test.py report_contracts_test.py; do
    echo "suite: $t"
    "$PY" "$t"
done
echo "suite: rung0_differential.py"
"$PY" rung0_differential.py
echo "suite: matrix_equivalence_test.py --julia"
"$PY" matrix_equivalence_test.py --julia
echo "suite: solver_verifier_category_v2_matrix_pair_adapter_test.py --julia"
"$PY" solver_verifier_category_v2_matrix_pair_adapter_test.py --julia
echo "suite: ring_runner_v2_contract_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/ring_runner_v2_contract_test.jl
echo "suite: gate_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/gate_test.jl
echo "suite: c4_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/c4_test.jl
echo "suite: matrix_equivalence_persisted_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/matrix_equivalence_persisted_replay_test.jl
echo "suite: category_release_origin_projection_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/category_release_origin_projection_test.jl
echo "suite: spine_member_routing_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/spine_member_routing_test.jl
echo "suite: complete_envelope_independent_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --compiled-modules=no --pkgimages=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/complete_envelope_independent_replay_test.jl
echo "suite: scalar_a1_release_independent_layer37_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer37_replay_test.jl
echo "suite: scalar_a1_release_independent_layer49_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer49_replay_test.jl
echo "suite: scalar_a1_release_independent_layer58_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer58_replay_test.jl
echo "suite: scalar_a1_release_independent_layer62_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer62_replay_test.jl
echo "suite: scalar_a1_release_independent_layer66_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer66_replay_test.jl
echo "suite: scalar_a1_release_independent_layer70_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer70_replay_test.jl
echo "suite: scalar_a1_release_independent_layer80_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer80_replay_test.jl
echo "suite: scalar_a1_release_independent_layer83_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer83_replay_test.jl
echo "suite: scalar_a1_release_independent_layer85_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/scalar_a1_release_independent_layer85_replay_test.jl
echo "suite: agent_system_test.py"
"$PY" ../harness/system/agent_system_test.py
echo "suite: scalar_a1_source_blind_postfreeze_bridge_test.py"
"$PY" scalar_a1_source_blind_postfreeze_bridge_test.py
echo "suite: atlas_fr_receipt_backed_subject_test.py (long final vertical)"
"$PY" atlas_fr_receipt_backed_subject_test.py
echo "prepush suites: ALL PASS"
