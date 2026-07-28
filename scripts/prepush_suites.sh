#!/bin/sh
# prepush_suites: THE focused pre-push gate -- one gate, all entrances.  The native git
# pre-push hook (scripts/githooks/), the Bash-tool hook (scripts/hooks/prepush_gate.py) and
# the ops layer's ship verb (prototype/ops.py) all run THIS script, so a push made from any
# process meets the same gate as one typed at the shell.  Cadence rule owner:
# docs/REPOSITORY_GOVERNANCE.md.
#
# The repo commits CONTRACTS, never machines: any machine-local interpreter/env setup belongs
# in gitignored .autotqft/env.local (sourced when present, may export AUTOTQFT_PYTHON); the
# default is python3 from PATH.  Suites needing Julia/Singular or external corpora are
# deliberately NOT here (env-dependent; their campaign drivers own them).
set -e
cd "$(dirname "$0")/.."
[ -f .autotqft/env.local ] && . .autotqft/env.local
PY="${AUTOTQFT_PYTHON:-python3}"
echo "suite: privacy self-test"
./scripts/test_privacy_scan.sh
echo "suite: privacy scan (incremental, verified frontier)"
./scripts/privacy_scan.sh incremental
echo "suite: check_environment_test.py"
"$PY" scripts/check_environment_test.py
cd prototype
for t in db_schema_test.py kb_ingest_test.py kb_spine_test.py kb_validity_test.py \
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
         scalar_refinement_artifact_test.py \
         spine_origin_test.py \
         spine_record_test.py \
         kb_identity_v2_test.py \
         canonical_identity_migration_test.py \
         migration_universe_test.py \
         discovery_claims_test.py \
         theory_candidate_test.py \
         discovery_campaign_test.py \
         theory_boundary_registry_test.py \
         theory_boundary_gate_test.py \
         symmetry_a1_s0_test.py \
         production_specs_test.py \
         ops_test.py ring_pipeline_test.py run_manifest.py \
         negative_test.py numberfield_test.py metamorphic_test.py \
         lattice_contracts_test.py report_contracts_test.py; do
    echo "suite: $t"
    "$PY" "$t"
done
echo "suite: agent_system_test.py"
"$PY" ../harness/system/agent_system_test.py
echo "prepush suites: ALL PASS"
