"""No-authority execution-boundary candidate for the scalar/A1 lane.

ADR 0039 separates proposal production, closed-object verification,
set/equivalence certification, independent replay, and receipt joining.  ADR
0043 additionally requires all selected execution influence to be closed.  A
single Python regression process currently exercises all of those semantics,
but it is candidate evidence rather than a final trust boundary because
producer-only native extensions can coexist with verifier state.

This manifest fixes the intended role and byte-handoff policy without
implementing or claiming the boundary.  It preserves every exact mathematical
predicate, permits a dedicated sealed verifier worker only under complete
binding equality, requires fresh independent/release replay, and treats every
resource stop as nonterminal.  It grants no scientific or release authority.
"""

import hashlib
import os

import scalar_a1_release_runtime_record as RUNTIME_RECORD


SCHEMA = "scalar-a1-release-execution-boundary@v1-candidate"
MANIFEST_VERSION = (
    "autotqft-scalar-a1-release-execution-boundary@candidate-1")
MANIFEST_PREFIX = "scalar-a1-release-execution-boundary-sha256-"
MANIFEST_TAG = "autotqft-scalar-a1-release-execution-boundary@v1"
AUTHORITY = (
    "execution_boundary_policy_candidate_no_scientific_or_release_authority")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MANIFEST = os.path.join(
    _HERE, "scalar_a1_release_execution_boundary_v1_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scalar_a1_release_execution_boundary_v1_candidate.schema.json")

_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "release_authority",
    "admission_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
)

_BODY_FIELDS = frozenset({
    "activation", "authority", "accepted_decision_handles",
    "selected_direct_runtime", "semantic_seed_manifest_root",
    "execution_roles", "exact_byte_handoff_policy",
    "verification_worker_reuse_policy", "isolated_runtime_policy",
    "scientific_invariants", "implementation_status",
    "activation_blockers", *_FALSE_AUTHORITY_FIELDS,
})


class ScalarA1ReleaseExecutionBoundaryRejected(ValueError):
    """The scalar/A1 execution-boundary candidate failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return RUNTIME_RECORD.loads_exact_json(
        RUNTIME_RECORD.canonical_bytes(value))


def _manifest_id(body):
    return MANIFEST_PREFIX + _sha256(RUNTIME_RECORD.canonical_bytes([
        MANIFEST_TAG, body]))


def _execution_roles():
    return [{
        "role": "independent_replayer",
        "trust_class": "distinct_exact_implementation_replay",
        "input_contract": "frozen_exact_artifact_closure_and_claim_profile",
        "output_contract": "independent_no_authority_receipt_bytes",
        "permitted_operations": [
            "replay_only_the_selected_claim",
            "emit_exact_scoped_independent_evidence",
        ],
        "forbidden_operations": [
            "import_primary_or_producer_implementation_state",
            "reuse_primary_process_or_cache",
            "treat_same_implementation_repetition_as_independence",
            "grant_claims_outside_the_selected_profile",
        ],
    }, {
        "role": "main_orchestrator",
        "trust_class": "untrusted_search_and_scheduling_control_plane",
        "input_contract": "declared_goal_and_frozen_runtime_roots",
        "output_contract": "explicit_solver_and_verifier_request_bytes",
        "permitted_operations": [
            "select_and_prioritize_proposal_lanes",
            "schedule_retry_or_resume_nonterminal_work",
            "request_an_explicit_scientific_claim_profile",
        ],
        "forbidden_operations": [
            "mutate_sealed_verifier_roots_or_profiles",
            "override_or_reinterpret_a_verifier_verdict",
            "turn_resource_exhaustion_into_refutation_or_completeness",
            "write_current_view_or_product_state",
        ],
    }, {
        "role": "primary_single_object_verifier",
        "trust_class": "exact_closed_proposition_checker",
        "input_contract": "complete_frozen_presentation_and_explicit_profile",
        "output_contract": "scoped_exact_validation_receipt_bytes",
        "permitted_operations": [
            "check_c0_through_requested_c6_exact_predicates",
            "compute_uniquely_determined_consequences",
            "emit_a_scoped_proved_disproved_or_nonterminal_outcome",
        ],
        "forbidden_operations": [
            "select_or_complete_missing_coordinates",
            "invoke_a_solver_or_proposal_backend",
            "infer_family_completeness_from_one_object",
            "import_producer_only_dependencies",
        ],
    }, {
        "role": "set_and_equivalence_certifier",
        "trust_class": "exact_requested_c7_or_c8_checker",
        "input_contract": "frozen_pair_family_or_certificate_and_explicit_claim",
        "output_contract": "scoped_exact_set_or_equivalence_receipt_bytes",
        "permitted_operations": [
            "check_exact_presentation_identity_or_equivalence",
            "check_requested_finite_coverage_emptiness_or_global_quotient",
            "retain_every_input_and_pair_disposition",
        ],
        "forbidden_operations": [
            "invent_or_silently_shrink_the_declared_domain",
            "merge_categories_by_heuristic_or_necessary_invariant",
            "infer_an_unrequested_census_or_future_database_uniqueness",
            "generate_new_category_coordinates_as_a_verdict",
        ],
    }, {
        "role": "solver_or_certificate_producer",
        "trust_class": "untrusted_coordinate_and_evidence_producer",
        "input_contract": "explicit_solver_request_and_declared_domain_bytes",
        "output_contract": "complete_proposal_batch_and_proof_candidate_bytes",
        "permitted_operations": [
            "select_solve_complete_or_enumerate_declared_coordinates",
            "use_deterministic_cas_heuristic_or_ai_proposal_backends",
            "emit_proposals_frontiers_and_untrusted_certificate_candidates",
        ],
        "forbidden_operations": [
            "emit_validity_refutation_or_completeness_authority",
            "merge_mathematical_category_identities",
            "admit_write_or_publish_product_rows",
            "hide_materialized_normal_return_siblings",
        ],
    }, {
        "role": "typed_receipt_join_consumer",
        "trust_class": "exact_no_algebra_dependency_join",
        "input_contract": "closed_receipts_and_typed_occurrence_bytes",
        "output_contract": "no_authority_qualification_and_join_bytes",
        "permitted_operations": [
            "compare_exact_references_and_parent_bindings",
            "account_for_every_typed_role_route_and_origin_occurrence",
            "reuse_a_fully_equal_already_validated_receipt",
        ],
        "forbidden_operations": [
            "invoke_solver_ideal_pentagon_hexagon_c6_or_c7_entrypoints",
            "synthesize_missing_evidence_or_occurrences",
            "reinterpret_a_nonterminal_outcome",
            "write_current_view_or_product_state",
        ],
    }]


def expected_document(*, runtime_raw=None):
    if runtime_raw is None:
        runtime, runtime_raw = RUNTIME_RECORD.load_runtime()
    else:
        runtime = RUNTIME_RECORD.loads_runtime(runtime_raw)
    runtime_reference = RUNTIME_RECORD.runtime_reference(runtime)
    semantic_seed = _copy_exact(
        runtime["body"]["semantic_seed_manifest_root"])
    body = {
        "activation": "preimplementation-audit-candidate",
        "authority": AUTHORITY,
        "accepted_decision_handles": ["SV-EXEC-1", "SCA1-RU-A"],
        "selected_direct_runtime": runtime_reference,
        "semantic_seed_manifest_root": semantic_seed,
        "execution_roles": _execution_roles(),
        "exact_byte_handoff_policy": {
            "canonical_exact_bytes_only": True,
            "shared_in_memory_language_objects_cross_boundary": False,
            "producer_and_verifier_may_share_a_process": False,
            "complete_normal_return_archive_precedes_selection": True,
            "objects_first_root_last_publication_required": True,
            "verifier_opens_only_an_immutable_published_root": True,
            "published_object_mutation_permitted": False,
            "publication_freeze_mechanism": (
                "producer_exit_or_irrevocable_write_capability_revocation"),
            "producer_exit_is_the_only_valid_freeze_mechanism": False,
            "equal_content_address_requires_equal_canonical_bytes": True,
            "caller_selected_verifier_roots": False,
            "automatic_verifier_fallback": False,
            "causal_attempt_and_child_topology_required_for_production": True,
        },
        "verification_worker_reuse_policy": {
            "dedicated_clean_candidate_worker_reuse_permitted": True,
            "producer_code_or_state_may_enter_reused_worker": False,
            "reuse_requires_complete_artifact_profile_implementation_runtime_"
            "route_and_assurance_binding_equality": True,
            "cross_request_mutable_scientific_state_permitted": False,
            "same_implementation_reuse_is_independent_evidence": False,
            "fresh_process_independent_replay_required": True,
            "fresh_process_release_replay_required": True,
        },
        "isolated_runtime_policy": {
            "python_invocation_flags": [
                "-I", "-S", "-B", "--check-hash-based-pycs", "always"],
            "julia_invocation_flags": [
                "--startup-file=no", "--history-file=no",
                "--compiled-modules=no", "--pkgimages=no"],
            "network_access_permitted": False,
            "ambient_user_site_permitted": False,
            "dynamic_package_installation_permitted": False,
            "writable_source_or_runtime_mount_permitted": False,
            "producer_only_dependencies_visible_to_verifier": False,
            "selected_runtime_bytes_must_be_package_bound": True,
            "system_loader_and_native_dependency_bytes_must_be_closed": True,
        },
        "scientific_invariants": {
            "complete_closed_presentation_predicates_preserved": True,
            "complete_n_multiplicity_free_eligibility_preserved": True,
            "exact_c7_identity_and_equivalence_predicates_preserved": True,
            "full_ideal_and_exhaustive_methods_remain_available_when_claim_"
            "quantifiers_require_them": True,
            "c8_or_global_quotient_only_for_an_explicit_set_claim": True,
            "heuristics_may_order_search_only": True,
            "heuristics_may_prune_a_terminal_scientific_claim": False,
            "proposal_backend_kind_changes_scientific_authority": False,
            "mathematical_predicate_removed_for_throughput": False,
            "rank_or_level_truncation_selected": False,
            "multiplicity_truncation_selected": False,
            "resource_budget_changes_the_scientific_domain": False,
            "resource_stop_disposition": "NONTERMINAL",
        },
        "implementation_status": {
            "lightweight_selected_runtime_record_parser_available": True,
            "full_runtime_validation_remains_execution_prerequisite": True,
            "execution_boundary_enforced": False,
            "producer_verifier_dependency_partition_established": False,
            "causal_attempt_and_archive_aware_handoff_established": False,
            "authority_acceptance_graph_complete": False,
            "execution_influence_closure_complete": False,
            "exact_source_byte_closure_complete": False,
            "artifact_typed_occurrence_closure_complete": False,
            "complete_external_runtime_byte_closure_established": False,
            "portable_package_complete": False,
            "out_of_package_trust_selected": False,
            "fresh_release_replay_complete": False,
            "current_integrated_regression_is_release_trust_evidence": False,
        },
        "activation_blockers": [
            "enforce_process_and_dependency_separation",
            "bind_causal_attempt_topology_and_archive_aware_handoff",
            "complete_and_independently_reconstruct_all_four_closures",
            "bind_exact_external_runtime_package_native_and_loader_bytes",
            "build_and_independently_replay_the_portable_package",
            "select_out_of_package_trust_and_run_fresh_release_replay",
        ],
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return {
        "schema": SCHEMA,
        "manifest_version": MANIFEST_VERSION,
        "manifest_id": _manifest_id(body),
        "body": body,
    }


def validate_document(
        document, *, runtime_raw=None, require_released=False):
    if require_released:
        raise ScalarA1ReleaseExecutionBoundaryRejected(
            "execution-boundary candidate has no released authority")
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "manifest_version", "manifest_id", "body"} or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != _BODY_FIELDS):
        raise ScalarA1ReleaseExecutionBoundaryRejected(
            "execution-boundary candidate has the wrong envelope")
    body = document["body"]
    if (
            document["schema"] != SCHEMA or
            document["manifest_version"] != MANIFEST_VERSION or
            document["manifest_id"] != _manifest_id(body) or
            body["activation"] != "preimplementation-audit-candidate" or
            body["authority"] != AUTHORITY or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise ScalarA1ReleaseExecutionBoundaryRejected(
            "execution-boundary candidate crossed its no-authority boundary")
    if document != expected_document(runtime_raw=runtime_raw):
        raise ScalarA1ReleaseExecutionBoundaryRejected(
            "execution-boundary candidate differs from the selected policy")
    RUNTIME_RECORD.canonical_bytes(document)
    return document


def load_manifest(
        path=DEFAULT_MANIFEST, *, runtime_raw=None, require_released=False):
    with open(path, "rb") as handle:
        file_raw = handle.read()
    raw = file_raw[:-1] if file_raw.endswith(b"\n") else file_raw
    document = RUNTIME_RECORD.loads_exact_json(raw)
    validate_document(
        document, runtime_raw=runtime_raw,
        require_released=require_released)
    if file_raw not in {raw, raw + b"\n"}:
        raise ScalarA1ReleaseExecutionBoundaryRejected(
            "execution-boundary file has a noncanonical transport envelope")
    return document, raw


if __name__ == "__main__":
    print(RUNTIME_RECORD.canonical_bytes(expected_document()).decode("utf-8"))
