#!/bin/sh
# The native Git hook calls the bounded common selection. Domain regressions
# are explicit, independently callable scientific obligations. This script is
# the only command selection; tests and their assertions remain with their
# existing owners. See docs/REPOSITORY_GOVERNANCE.md for applicability.
set -e
common=0
theory=0
fullchain=0
numerical=0
theory_regressions=0
[ "$#" -ne 0 ] || common=1
if [ "$#" -eq 1 ] && [ "$1" = --help ]; then
    echo "Usage: scripts/prepush_suites.sh [--common] [--theory] [--fullchain] [--numerical] [--theory-regressions]"
    echo "Default/--common: bounded repository and shared scientific checks; no native theory battery."
    echo "--theory: exact mathematical kernel and selected theory research consumers (can be slow)."
    echo "--fullchain: category/lattice/feedback and host integration controls."
    echo "--numerical: small real ED, measurement/evidence and execution controls."
    echo "--theory-regressions: theory selection with complete Worker/method modules."
    echo "Combine explicit scopes as needed; repeated scopes run once. Other affected and release tests remain explicit."
    exit 0
fi
# Parse everything before any check; a bad combination cannot execute a prefix.
for scope do
    case "$scope" in
        --common) common=1 ;;
        --theory) theory=1 ;;
        --fullchain) fullchain=1 ;;
        --numerical) numerical=1 ;;
        --theory-regressions) theory=1; theory_regressions=1 ;;
        *) echo "Unknown test scope; use --help. No checks were run." >&2; exit 2 ;;
    esac
done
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
export PYTHONPATH="$(pwd)/prototype"
PY="${AUTOTQFT_PYTHON:-python3}"
if [ "$theory" -eq 1 ]; then
    : "${JULIA_BIN:?The theory scope requires the configured Julia runtime}"
    : "${JULIA_VERIFY_PROJECT:?The theory scope requires the configured Julia project}"
fi

if [ "$common" -eq 1 ]; then
    echo "suite: source_lifecycle_inventory.py"
    "$PY" scripts/source_lifecycle_inventory.py --check
    echo "suite: source_lifecycle_inventory_test.py"
    "$PY" scripts/source_lifecycle_inventory_test.py
    echo "suite: privacy self-test"
    ./scripts/test_privacy_scan.sh
    echo "suite: privacy scan (main delta, cached)"
    ./scripts/privacy_scan.sh incremental
    echo "suite: check_environment_test.py"
    "$PY" scripts/check_environment_test.py
    echo "suite: scripts/hooks/prepush_gate_test.py"
    "$PY" scripts/hooks/prepush_gate_test.py
    echo "suite: scientific_reference_check_test.py"
    "$PY" scripts/scientific_reference_check_test.py
    echo "suite: scientific_reference_check.py"
    "$PY" scripts/scientific_reference_check.py
fi

if [ "$fullchain" -eq 1 ]; then
    echo "suite: independent Worker transport"
    "$PY" -B -m unittest -v autotqft.worker_transport_test
    echo "suite: dsh_yield_report_test.py"
    "$PY" scripts/dsh_yield_report_test.py
    echo "suite: dsh_allocation_controller_test.py"
    "$PY" scripts/dsh_allocation_controller_test.py
fi

cd prototype

if [ "$common" -eq 1 ] || [ "$theory" -eq 1 ]; then
    echo "suite: shared exact JSON values"
    "$PY" autotqft/evidence/exact_json_test.py
fi

# Complete tiny inputs exercise the actual verifier and original record reader.
# The broader theory classes below contain these same tests; select them once.
if [ "$common" -eq 1 ] && [ "$theory" -eq 0 ]; then
    echo "suite: common complete-input and scientific-outcome boundaries"
    "$PY" -B -m unittest -v \
        autotqft.verification.category_test.CategoryCoreTest.test_full_nf_and_nfr_without_legacy_envelopes \
        autotqft.verification.category_test.CategoryCoreTest.test_adverse_and_incomplete_are_distinct \
        autotqft.verification.category_test.CategoryCoreTest.test_operational_failures_are_nonresults \
        autotqft.verification.category_test.CategoryCoreTest.test_retention_and_original_binding
    echo "suite: common Worker outcome and transport boundaries"
    worker_suite=autotqft.dshworker_test.DshWorkerTest
    "$PY" -B -m unittest -v \
        "$worker_suite.test_unknown_program_refuses_before_any_verb" \
        "$worker_suite.test_bound_verification_outcomes_reach_accounting_without_exceptions" \
        "$worker_suite.test_operation_failures_do_not_mint_verifier_outcomes" \
        "$worker_suite.test_validation_cause_depth_preserves_nonresults_and_stage" \
        "$worker_suite.test_reader_survives_a_nonblocking_stdin_descriptor" \
        "$worker_suite.test_run_manifest_contract_is_enforced_by_the_worker"
fi

if [ "$common" -eq 1 ] || [ "$fullchain" -eq 1 ]; then
    echo "suite: shared lattice algebra"
    "$PY" -B -m unittest -v \
        autotqft.lattice.interpretation_test.LocalDefinitions.test_standard_spaces_have_exact_algebra_and_explicit_cutoffs \
        autotqft.lattice.interpretation_test.Composition.test_pairing_mixed_dimensions_and_three_body_against_kronecker \
        autotqft.lattice.interpretation_test.Composition.test_reference_reordering_carries_fermionic_sign
fi

if [ "$common" -eq 1 ] || [ "$numerical" -eq 1 ]; then
    echo "suite: shared finite matrix and state precision"
    "$PY" -B -m unittest -v \
        autotqft.realization.reference_study_test.DenseReferenceTest.test_nonuniform_complex_fermion_and_exception_against_source_formula \
        autotqft.realization.reference_study_test.DenseReferenceTest.test_zero_residual_does_not_excuse_missing_or_duplicate_states
fi

if [ "$theory" -eq 1 ]; then
    echo "suite: theory external-source semantics"
    "$PY" anyonwiki_sl2_source_semantics_test.py
    for t in fusion_rings_test.py \
             fusion_realization_test.py \
             mult_control_test.py \
             autotqft/completion/pentagon_test.py \
             autotqft/verification/matrix_polynomials_test.py \
             completeness_semantics_test.py \
             recognition_semantics_test.py \
             based_ring_canonical_sat_test.py \
             solver_verifier_contract_test.py \
             autotqft/identity/presentation_pair_test.py \
             autotqft/evidence/scalar_batch_test.py \
             numberfield_test.py \
             autotqft/evidence/finite_symmetry_test.py \
             autotqft/verification/closed_object_test.py \
             autotqft/identity/spine_canonical_layout_test.py \
             autotqft/search/presented_test.py; do
        echo "suite: $t"
        "$PY" "$t"
    done

    # Current complete verification has no dependency on the original archive
    # fixture producer. Keep its actual intake, failure, process and product checks.
    echo "suite: independent category core, batch and raw-input boundary"
    "$PY" -B -m unittest -v \
        autotqft.verification.category_test.CategoryCoreTest \
        autotqft.verification.category_test.CategoryBatchTest \
        autotqft.verification.category_test.CategoryCommandTest \
        autotqft.verification.properties_test \
        autotqft.verification.qualification_test

    if [ "$theory_regressions" -eq 1 ]; then
        echo "suite: complete Worker and method-development regressions"
        "$PY" -B -m unittest -v autotqft.dshworker_test \
            autotqft.search.programs.method_development_test
    else
        echo "suite: theory Worker and method-development boundaries"
        worker_suite=autotqft.dshworker_test.DshWorkerTest
        method_suite=autotqft.search.programs.method_development_test
        "$PY" -B -m unittest -v \
            "$worker_suite.test_operator_is_served_alone_and_confines_paths" \
            "$worker_suite.test_hello_propose_validate_and_refusals" \
            "$worker_suite.test_advertised_family_choices_match_each_program_and_verb" \
            "$worker_suite.test_native_constructor_failures_remain_operational" \
            "$worker_suite.test_missing_native_dependency_is_not_a_proposal_rejection" \
            "$worker_suite.test_finite_parameter_views_preserve_the_whole_denominator" \
            "$worker_suite.test_unknown_program_refuses_before_any_verb" \
            "$worker_suite.test_free_exploration_uses_the_executable_method_loop" \
            "$worker_suite.test_interrupted_proposal_batches_keep_completed_slots" \
            "$worker_suite.test_refusals_survive_the_module_entry_point" \
            "$worker_suite.test_failed_retries_do_not_borrow_an_earlier_terminal" \
            "$worker_suite.test_bound_verification_outcomes_reach_accounting_without_exceptions" \
            "$worker_suite.test_operation_failures_do_not_mint_verifier_outcomes" \
            "$worker_suite.test_validation_cause_depth_preserves_nonresults_and_stage" \
            "$worker_suite.test_reader_survives_a_nonblocking_stdin_descriptor" \
            "$worker_suite.test_run_manifest_contract_is_enforced_by_the_worker" \
            "$worker_suite.test_program_manifests_are_validated_against_the_contract_at_load" \
            "$method_suite.MethodCoordinateKitTest.test_exact_integer_indices_from_symbolic_matrix_callbacks" \
            "$method_suite.MethodCoordinateKitTest.test_frozen_exact_algebra_preserves_embeddings_and_domains" \
            "$method_suite.MethodCoordinateKitTest.test_frozen_tensor_basis_matches_complete_constructor_coordinates" \
            "$method_suite.MethodCoordinateKitTest.test_confined_tensor_basis_reuse_keeps_its_recorded_helper" \
            "$method_suite.MethodCoordinateKitTest.test_confined_selected_pentagons_and_frozen_reuse" \
            "$method_suite.MethodCoordinateKitTest.test_fusion_only_coordinates_do_not_require_commutative_N" \
            "$method_suite.MethodDevelopmentAdvertisementTest.test_program_is_advertised_served_in_free_exploration_and_refuses_without_run_root" \
            "$method_suite.MethodDevelopmentAdvertisementTest.test_proposal_refusals_are_static_and_typed" \
            "$method_suite.MethodDevelopmentAdvertisementTest.test_candidate_outcome_classes_follow_every_validation" \
            "$method_suite.MethodDevelopmentAdvertisementTest.test_execution_grant_is_launch_owned_frozen_and_not_shared_default" \
            "$method_suite.MethodDevelopmentAdvertisementTest.test_backend_failure_reason_reaches_feedback_without_a_candidate" \
            "$method_suite.MethodDevelopmentLoopTest.test_complete_matrix_worker_proofs_and_negative_feedback" \
            "$method_suite.MethodDevelopmentLoopTest.test_controlled_failure_and_successful_revision" \
            "$method_suite.MethodDevelopmentLoopTest.test_typed_nonresults_never_become_candidates_or_verdicts" \
            "$method_suite.MethodDevelopmentLoopTest.test_recorded_nonresults_reach_feedback_and_method_reads" \
            "$method_suite.MethodDevelopmentLoopTest.test_refused_first_reuse_can_retry_without_phantom_execution" \
            "$method_suite.MethodDevelopmentLoopTest.test_reuse_checkpoints_follow_complete_accounting" \
            "$method_suite.MethodDevelopmentLoopTest.test_interrupted_batch_keeps_each_completed_attempt_readable" \
            "$method_suite.MethodDevelopmentLoopTest.test_recorded_representation_inputs_reach_local_and_reused_methods" \
            "$method_suite.MethodDevelopmentLoopTest.test_unreadable_reuse_inputs_leave_no_copy_and_can_retry" \
            "$method_suite.MethodDevelopmentConfinementTest.test_native_exact_codec_reuses_selected_sources_without_host_writes" \
            "$method_suite.MethodDevelopmentConfinementTest.test_native_source_has_no_host_write_read_network_or_child_authority" \
            "$method_suite.MethodDevelopmentConfinementTest.test_generated_code_cannot_alter_trusted_validation_or_evidence" \
            "$method_suite.MethodDevelopmentConfinementTest.test_generated_code_cannot_reach_the_network_child_processes_the_checkout_or_the_ledger"
    fi

    echo "suite: category-level topological qualification"
    "$JULIA_BIN" --startup-file=no --history-file=no \
        --project="$JULIA_VERIFY_PROJECT" jl/tqft_qualification_test.jl

    echo "suite: complete exact verifier block execution"
    "$JULIA_BIN" --startup-file=no --history-file=no \
        --project="$JULIA_VERIFY_PROJECT" jl/verify_parallel_test.jl

    echo "suite: development_push_scientific_kernel.jl"
    "$JULIA_BIN" --startup-file=no --history-file=no \
        --project="$JULIA_VERIFY_PROJECT" \
        jl/development_push_scientific_kernel.jl
fi

if [ "$fullchain" -eq 1 ]; then
    echo "suite: full-chain operator and research joins"
    "$PY" autotqft/realization/operator_program_test.py
    "$PY" -B -m unittest -v autotqft.realization.research_investment_test \
        autotqft.realization.research_scope_test \
        autotqft.realization.research_handoff_test \
        autotqft.realization.research_search_test \
        autotqft.realization.research_receiving_test
    handoff_suite=autotqft.realization.study_handoff_test
    "$PY" -B -m unittest -v \
        autotqft.lattice.catalogue_test.CatalogueTest.test_receive_from_old_subject_without_following_shared_dependencies \
        autotqft.lattice.catalogue_test.CatalogueTest.test_related_receiving_is_explicit_and_accepts_producer_relation_names \
        autotqft.realization.research_catalogue_test.ResearchCatalogueTest.test_incremental_export_shares_report_and_successor_context \
        autotqft.realization.category_handoff_test.CategoryHandoffTest.test_actual_program_output_becomes_a_complete_readable_lattice_task \
        autotqft.realization.category_handoff_test.CategoryHandoffTest.test_prepared_task_reaches_lattice_worker_when_optional_diagnostic_is_unavailable \
        autotqft.realization.category_handoff_test.CategoryHandoffTest.test_unavailable_interpretation_preserves_verified_category_status \
        autotqft.realization.category_handoff_test.CategoryHandoffTest.test_source_substitution_and_changed_positive_evidence_are_rejected \
        autotqft.realization.tqft_interpretation_test.TQFTInterpretationTest.test_toric_and_three_fermion_data_are_not_interchangeable \
        autotqft.realization.tqft_interpretation_test.TQFTInterpretationTest.test_general_genus_prediction_has_no_finite_lattice_exactness_claim \
        "$handoff_suite.StudyHandoffTest.test_actual_tee_measurement_reopens_its_source_run_for_comparison" \
        "$handoff_suite.StudyHandoffTest.test_alternative_support_cannot_replace_original_target_assessment" \
        "$handoff_suite.StudyHandoffTest.test_target_size_comparison_uses_bound_unions_and_history_without_ed" \
        autotqft.realization.finite_comparison_test \
        "$handoff_suite.StudyHandoffTest.test_failed_ed_projection_reaches_assessment_and_cold_feedback_as_diagnostics" \
        "$handoff_suite.StudyHandoffTest.test_product_grading_requires_explicit_parity_and_matching_spectral_scope" \
        "$handoff_suite.StudyHandoffTest.test_size_availability_is_independent_of_point_order_and_survives_feedback" \
        "$handoff_suite.EpisodeHandoffTest.test_actual_followup_uses_complete_blind_history_without_target_feedback" \
        "$handoff_suite.EpisodeHandoffTest.test_target_packets_are_refused_without_a_research_override" \
        "$handoff_suite.EpisodeHandoffTest.test_general_research_survives_restricted_continuation_without_target_import" \
        "$handoff_suite.EpisodeHandoffTest.test_fresh_numerical_research_refuses_original_informed_history" \
        "$handoff_suite.EpisodeHandoffTest.test_default_numerical_inputs_do_not_depend_on_undisclosed_target" \
        "$handoff_suite.EpisodeHandoffTest.test_driver_executes_two_rounds_and_preserves_scoped_exit" \
        "$handoff_suite.EpisodeHandoffTest.test_driver_limit_is_operational_and_never_accepts_the_candidate" \
        "$handoff_suite.EpisodeHandoffTest.test_revised_model_needs_its_own_checks_and_starts_fresh_history" \
        "$handoff_suite.EpisodeHandoffTest.test_source_counterexample_blocks_continuation_but_mechanism_failure_does_not"
fi

if [ "$numerical" -eq 1 ]; then
    echo "suite: numerical observations, execution and retained evidence"
    "$PY" -B -m unittest -v \
        autotqft.realization.reference_study_test.DenseReferenceTest.test_transferred_input_in_a_fresh_numerical_process \
        autotqft.realization.reference_study_test.StudySemanticsTest.test_coverage_tail_and_q_one_are_not_multiplet_evidence \
        autotqft.realization.numerical_program_test.NumericalProgramTest.test_estimates_do_not_refuse_dense_states_or_lightweight_measurements \
        autotqft.realization.numerical_program_test.NumericalProgramTest.test_union_identity_and_precision_follow_contributing_saved_columns \
        autotqft.realization.numerical_execution_test.ExecutionTest.test_changed_pool_capacity_preserves_and_later_admits_prepared_science \
        autotqft.realization.numerical_execution_test.ExecutionTest.test_submitter_death_clean_environment_and_dependent_stages \
        autotqft.realization.numerical_jobs_test.JobsTest.test_ed_source_files_reopened_before_first_and_repeated_collection \
        autotqft.realization.numerical_program_test.HistoricalFrameTest.test_text_only_history_allows_size_analysis_but_does_not_recompute_missing_states
fi

[ "$common" -eq 0 ] || echo "prepush suites: DEVELOPMENT PUSH GATE PASS"
[ "$theory" -eq 0 ] || echo "selected scope: THEORY CHECKS PASS"
[ "$fullchain" -eq 0 ] || echo "selected scope: FULL-CHAIN CHECKS PASS"
[ "$numerical" -eq 0 ] || echo "selected scope: NUMERICAL CHECKS PASS"
[ "$theory_regressions" -eq 0 ] || echo "additional scope: COMPLETE WORKER/METHOD REGRESSIONS PASS"
echo "nonclaim: no full-domain qualification, scientific milestone, release, or product authority"
