#!/bin/sh
# Scientific-milestone validation above the development-push gate.
#
# This script first proves the development-push proposition, then executes the
# explicitly selected current scalar/A1 milestone proposition.  Experimental
# candidate versions and pre-release compatibility surfaces remain available as
# focused tests, but are not silently promoted into a permanent all-history
# milestone promise.  A future milestone adds the exact tests required by its
# declared claim before it is run.  Passing this script still grants no immutable
# release, writer, product, external-union, or genesis authority.
set -e
cd "$(dirname "$0")/.."

./scripts/prepush_suites.sh

[ -f .autotqft/env.local ] && . .autotqft/env.local
PY="${AUTOTQFT_PYTHON:-python3}"
cd prototype

echo "milestone layer: selected scalar/A1 release/provenance and independent replay"
for t in solver_verifier_category_v2_release_gate_test.py \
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
         scalar_a1_release_external_runtime_inventory_test.py; do
    echo "milestone suite: $t"
    "$PY" "$t"
done

echo "milestone suite: complete_envelope_independent_replay_test.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --compiled-modules=no --pkgimages=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/complete_envelope_independent_replay_test.jl

for t in scalar_a1_release_independent_layer37_replay_test.jl \
         scalar_a1_release_independent_layer49_replay_test.jl \
         scalar_a1_release_independent_layer58_replay_test.jl \
         scalar_a1_release_independent_layer62_replay_test.jl \
         scalar_a1_release_independent_layer66_replay_test.jl \
         scalar_a1_release_independent_layer70_replay_test.jl \
         scalar_a1_release_independent_layer80_replay_test.jl \
         scalar_a1_release_independent_layer83_replay_test.jl \
         scalar_a1_release_independent_layer85_replay_test.jl; do
    echo "milestone suite: $t"
    "$JULIA_BIN" --startup-file=no --history-file=no \
        --project="$JULIA_VERIFY_PROJECT" "jl/$t"
done

echo "milestone suite: scalar_a1_source_blind_postfreeze_bridge_test.py"
"$PY" scalar_a1_source_blind_postfreeze_bridge_test.py
echo "milestone suite: atlas_fr_receipt_backed_subject_test.py (full vertical)"
"$PY" atlas_fr_receipt_backed_subject_test.py

echo "scientific milestone suites: CANDIDATE MILESTONE GATE PASS"
echo "nonclaim: no immutable release, external-union, genesis, writer, or product authority"
