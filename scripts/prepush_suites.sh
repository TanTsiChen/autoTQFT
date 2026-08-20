#!/bin/sh
# prepush_suites: one development proposition for every supported local push path.
# The native git pre-push hook (scripts/githooks/) and the ops layer's ship verb
# (prototype/ops.py) run THIS script.  The Bash-tool hook
# (scripts/hooks/prepush_gate.py) only verifies and delegates to the native
# hook; it never hosts this potentially long calculation.  This script proves
# repository hygiene plus a fixed set of
# cross-cutting scientific-kernel invariants.  It does not re-mint a current
# provenance closure, replay experimental candidate versions, or claim a
# scientific milestone, immutable release, or production activation.  A
# contributor still runs the focused tests for the changed surface before the
# coherent commit; those tests are selected by the changed proposition, not by
# requiring every historical candidate to keep the same digest.  The fixed
# kernel keeps one real proposal -> N/F/R -> CR-1 vertical and the public KB
# no-mint boundary.  Standalone object/dependent-R/CR-1 regressions and the
# test-only legacy/debug KB candidate mechanics remain affected-semantics
# tests: they are not repeated here after their propositions have already been
# represented or after the public route has stopped before their mathematics.
# Proposal-v2 LRAT, certificate-package, and canonicalization-integration
# suites likewise remain affected-semantics tests until their immutable rule,
# writer, and product consumers are activated.  The SAT differential stays in
# this kernel because it replays the current 115-ring rank-1--7 canonical
# identity/Aut(N) corpus; the three successor-package suites do not.  Removal
# from this list neither deletes a test nor weakens its owning acceptance
# predicate.  Cadence and validation-layer ownership:
# docs/REPOSITORY_GOVERNANCE.md and ADR 0044.
#
# The repo commits CONTRACTS, never machines: any machine-local interpreter/env setup belongs
# in gitignored .autotqft/env.local (sourced when present, may export AUTOTQFT_PYTHON); the
# default is python3 from PATH.  Focused tests may invoke the configured pinned Julia
# environment.  External corpora, open-ended campaigns, exact current-release provenance
# remints, experimental-version replays, frozen-history replays, and full independent
# release verticals do not run here.  Tests outside this fixed kernel remain callable at
# the claim or implementation boundary they actually validate; no scientific proposition
# is weakened by a development-push pass.
# The exact entry inventory and its adversarial controls run first. The
# applicability policy then revalidates that inventory and mechanically
# prevents a stronger claim-scoped gate from entering this ordinary-push path.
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
echo "suite: development_gate_entry_inventory.py"
"$PY" scripts/development_gate_entry_inventory.py --check
echo "suite: development_gate_entry_inventory_test.py"
"$PY" scripts/development_gate_entry_inventory_test.py
echo "suite: validation_gate_policy.py"
"$PY" scripts/validation_gate_policy.py --check
echo "suite: validation_gate_policy_test.py"
"$PY" scripts/validation_gate_policy_test.py
echo "suite: privacy self-test"
./scripts/test_privacy_scan.sh
echo "suite: privacy scan (incremental, verified frontier)"
./scripts/privacy_scan.sh incremental
echo "suite: check_environment_test.py"
"$PY" scripts/check_environment_test.py
echo "suite: scripts/hooks/prepush_gate_test.py"
"$PY" scripts/hooks/prepush_gate_test.py
echo "suite: scientific_milestone_suites_test.py"
"$PY" scripts/scientific_milestone_suites_test.py
echo "suite: scientific_reference_check_test.py"
"$PY" scripts/scientific_reference_check_test.py
echo "suite: scientific_reference_check.py"
"$PY" scripts/scientific_reference_check.py
echo "suite: anyonwiki_sl2_source_semantics_test.py"
"$PY" prototype/anyonwiki_sl2_source_semantics_test.py
cd prototype
for t in db_schema_test.py \
         kb_legacy_writer_boundary_test.py \
         kb_spine_test.py \
         kb_validity_test.py \
         fusion_rings_test.py \
         fusion_realization_test.py \
         mult_control_test.py \
         matrix_fusion_scheme_artifact_test.py \
         completeness_semantics_test.py \
         recognition_semantics_test.py \
         resource_semantics_test.py \
         trace_form_independent_test.py \
         nocat_recert_test.py \
         canonical_identity_test.py \
         identity_domain_registry_test.py \
         spine_record_test.py \
         kb_identity_v2_test.py \
         based_ring_canonical_sat_test.py \
         solver_verifier_contract_test.py \
         solver_verifier_frozen_family_test.py \
         solver_verifier_equivalence_executor_test.py \
         solver_verifier_solution_domain_test.py \
         source_blind_discover_own_canon_known_match_test.py \
         solver_verifier_proposal_bundle_v2_test.py \
         closed_artifact_closure_test.py \
         atlas_admission_deterministic_boundary_test.py \
         atlas_record_assembly_engine_test.py \
         atlas_record_state_engine_test.py \
         theory_boundary_registry_test.py \
         theory_boundary_gate_test.py \
         ops_test.py \
         ring_pipeline_test.py \
         run_manifest.py \
         negative_test.py \
         numberfield_test.py \
         metamorphic_test.py; do
    echo "suite: $t"
    "$PY" "$t"
done
echo "suite: rung0_differential.py"
"$PY" rung0_differential.py
echo "suite: matrix_equivalence_test.py (structural)"
"$PY" matrix_equivalence_test.py
echo "suite: development_push_scientific_kernel.jl"
"$JULIA_BIN" --startup-file=no --history-file=no \
    --project="$JULIA_VERIFY_PROJECT" \
    jl/development_push_scientific_kernel.jl
echo "prepush suites: DEVELOPMENT PUSH GATE PASS"
echo "nonclaim: no scientific milestone, immutable release, external-union, genesis, writer, or product authority"
