"""Adversarial controls for the scalar/A1 execution-boundary candidate."""

import copy
import json
import os
import subprocess
import sys

import jsonschema

import scalar_a1_release_execution_boundary_manifest as BOUNDARY
import scalar_a1_release_runtime_record as RUNTIME_RECORD


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document, raw = BOUNDARY.load_manifest()
    with open(BOUNDARY.SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)

    body = document["body"]
    assert body["selected_direct_runtime"]["artifact_id"] == (
        RUNTIME_RECORD.SELECTED_RUNTIME_ID)
    assert body["semantic_seed_manifest_root"]["artifact_id"] == (
        RUNTIME_RECORD.SELECTED_SEMANTIC_SEED_ID)
    assert [row["role"] for row in body["execution_roles"]] == [
        "independent_replayer",
        "main_orchestrator",
        "primary_single_object_verifier",
        "set_and_equivalence_certifier",
        "solver_or_certificate_producer",
        "typed_receipt_join_consumer",
    ]
    handoff = body["exact_byte_handoff_policy"]
    assert handoff["producer_and_verifier_may_share_a_process"] is False
    assert handoff["canonical_exact_bytes_only"] is True
    assert handoff["producer_exit_is_the_only_valid_freeze_mechanism"] is False
    assert handoff["published_object_mutation_permitted"] is False
    assert body["verification_worker_reuse_policy"] == {
        "dedicated_clean_candidate_worker_reuse_permitted": True,
        "producer_code_or_state_may_enter_reused_worker": False,
        "reuse_requires_complete_artifact_profile_implementation_runtime_"
        "route_and_assurance_binding_equality": True,
        "cross_request_mutable_scientific_state_permitted": False,
        "same_implementation_reuse_is_independent_evidence": False,
        "fresh_process_independent_replay_required": True,
        "fresh_process_release_replay_required": True,
    }
    assert body["isolated_runtime_policy"]["python_invocation_flags"] == [
        "-I", "-S", "-B", "--check-hash-based-pycs", "always"]
    assert body["isolated_runtime_policy"]["julia_invocation_flags"] == [
        "--startup-file=no", "--history-file=no",
        "--compiled-modules=no", "--pkgimages=no"]
    scientific = body["scientific_invariants"]
    assert scientific["mathematical_predicate_removed_for_throughput"] is False
    assert scientific["rank_or_level_truncation_selected"] is False
    assert scientific["multiplicity_truncation_selected"] is False
    assert scientific["resource_stop_disposition"] == "NONTERMINAL"
    status = body["implementation_status"]
    assert status["lightweight_selected_runtime_record_parser_available"] is True
    assert status["full_runtime_validation_remains_execution_prerequisite"] \
        is True
    assert status["execution_boundary_enforced"] is False
    assert status["current_integrated_regression_is_release_trust_evidence"] \
        is False
    for field in BOUNDARY._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    module_path = os.path.abspath(BOUNDARY.__file__)
    runtime_path = RUNTIME_RECORD.DEFAULT_RUNTIME
    cold_script = r"""
import importlib.util
import json
import os
import sys
module_path, runtime_path = sys.argv[1:]
sys.path.insert(0, os.path.dirname(module_path))
spec = importlib.util.spec_from_file_location("execution_boundary", module_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
runtime_module = sys.modules["scalar_a1_release_runtime_record"]
runtime, runtime_raw = runtime_module.load_runtime(runtime_path)
document = module.expected_document(runtime_raw=runtime_raw)
blocked = sorted(name for name in sys.modules if (
    name == "jsonschema" or name == "canonical_identity" or
    name == "scalar_a1_release_runtime_contract" or
    name.startswith("atlas_runtime_contract_v") or
    name.startswith("pysat") or name.startswith("sympy") or
    name.startswith("numpy")))
print(json.dumps({"manifest_id": document["manifest_id"],
                  "blocked": blocked}, sort_keys=True))
"""
    cold = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", cold_script,
         module_path, runtime_path],
        check=True, capture_output=True, text=True)
    cold_result = json.loads(cold.stdout)
    assert cold_result["manifest_id"] == document["manifest_id"]
    assert cold_result["blocked"] == []

    changed = copy.deepcopy(document)
    changed["body"]["exact_byte_handoff_policy"][
        "producer_and_verifier_may_share_a_process"] = True
    _expect_rejected(
        lambda: BOUNDARY.validate_document(changed),
        "boundary accepted a shared producer/verifier process")
    changed = copy.deepcopy(document)
    changed["body"]["scientific_invariants"][
        "heuristics_may_prune_a_terminal_scientific_claim"] = True
    _expect_rejected(
        lambda: BOUNDARY.validate_document(changed),
        "boundary accepted heuristic terminal pruning")
    changed = copy.deepcopy(document)
    changed["body"]["scientific_invariants"][
        "resource_stop_disposition"] = "DISPROVED"
    _expect_rejected(
        lambda: BOUNDARY.validate_document(changed),
        "boundary promoted resource exhaustion to a verdict")
    changed = copy.deepcopy(document)
    changed["body"]["execution_roles"].pop(3)
    _expect_rejected(
        lambda: BOUNDARY.validate_document(changed),
        "boundary omitted the set/equivalence certifier")
    changed = copy.deepcopy(document)
    changed["body"]["implementation_status"][
        "execution_boundary_enforced"] = True
    _expect_rejected(
        lambda: BOUNDARY.validate_document(changed),
        "boundary claimed enforcement without evidence")
    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _expect_rejected(
        lambda: BOUNDARY.validate_document(changed),
        "boundary acquired scientific authority")
    _expect_rejected(
        lambda: BOUNDARY.load_manifest(require_released=True),
        "boundary acquired released authority")

    assert b"/Users/" not in raw
    assert b"file://" not in raw
    print(
        "scalar_a1_release_execution_boundary_manifest_test: six exact "
        "solver/verifier roles, immutable canonical-byte handoff, sealed "
        "fully bound worker reuse, fresh independent/release replay, isolated "
        "Python/Julia policy, no truncation, NONTERMINAL resource stops, and "
        "all open implementation/authority fields fail closed")


if __name__ == "__main__":
    main()
