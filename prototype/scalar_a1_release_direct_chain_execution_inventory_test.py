"""Exact and adversarial controls for the direct-chain execution inventory."""

import copy
import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_direct_chain_execution_inventory as INVENTORY


INVENTORY_ID = (
    "scalar-a1-release-direct-chain-execution-sha256-"
    "11061b152e67fb1a5c99d116115e1547077b119fe9a1aef058828519210e4d4e")


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError(
        "invalid direct-chain execution inventory accepted: " + label)


def _load_raw(raw):
    descriptor, path = tempfile.mkstemp(
        prefix="scalar-a1-direct-chain-execution-test-")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
        return INVENTORY.load_inventory(path)
    finally:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass


def main():
    document, file_raw = INVENTORY.load_inventory(
        expected_inventory_id=INVENTORY_ID)
    canonical = CI.canonical_bytes(document)
    assert file_raw == canonical + b"\n"
    assert document["inventory_id"] == INVENTORY_ID
    body = document["body"]

    assert body["selected_entrypoint_count"] == 3
    assert [row["stage"] for row in body["selected_entrypoints"]] == [
        "route-membership-and-assurance",
        "pair-and-partition-assurance-qualification",
        "selected-proposal-origin-support",
    ]
    static = body["static_import_projection"]
    assert static["module_set"]["row_count"] == 132
    assert static["import_edge_set"]["row_count"] == 562
    assert static["dynamic_import_site_set"]["row_count"] == 16
    assert static["relative_import_site_set"]["row_count"] == 0

    dynamic = body["registered_dynamic_projection"]
    assert dynamic["registry_file_set"]["row_count"] == 32
    assert dynamic["entrypoint_declaration_set"]["row_count"] == 107
    assert dynamic["expanded_module_set"]["row_count"] == 138
    assert dynamic["registered_repository_file_set"]["row_count"] == 303
    assert dynamic["mechanical_existing_path_set"]["row_count"] == 300

    repository = body["repository_mechanical_union"]
    assert repository["prior_compiler_envelope_file_count"] == 352
    assert repository["direct_chain_file_set"]["row_count"] == 389
    assert repository["supplemental_file_set"]["row_count"] == 37
    assert len(repository["supplemental_files"]) == 37
    supplemental = {
        row["logical_path"] for row in repository["supplemental_files"]}
    assert {
        "prototype/solver_verifier_category_v2_release_scalar_a1_direct_"
        "adapter.py",
        "prototype/solver_verifier_category_v2_release_qualification_direct_"
        "adapter.py",
        "prototype/solver_verifier_category_v2_release_origin_support_direct_"
        "adapter.py",
        "prototype/solver_verifier_category_v2_release_qualification_direct_"
        "runtime.py",
    }.issubset(supplemental)
    assert repository["mechanical_union_is_exact_source_byte_closure"] is False

    calls = body["positive_call_projection"]
    assert calls["callback_count"] == 170
    assert calls["sets"]["callback_seed_functions"]["row_count"] == 105
    assert calls["sets"]["additional_direct_entrypoint_seed_functions"][
        "row_count"] == 3
    assert calls["sets"]["reachable_functions"]["row_count"] == 1154
    assert calls["sets"]["resolved_call_edges"]["row_count"] == 2616
    assert calls["sets"]["unresolved_call_sites"]["row_count"] == 3587
    assert calls["sets"]["resolved_runtime_leaf_calls"]["row_count"] == 1629
    assert calls["sets"]["interprocedural_fixed_file_reads"][
        "row_count"] == 122
    assert sum(
        row["count"] for row in calls["unresolved_dispatch_class_counts"]
    ) == 3587

    imports = body["import_and_initialization_projection"]
    assert imports["sets"]["all_lexical_import_sites"]["row_count"] == 1259
    assert imports["sets"]["selected_local_module_sources"][
        "row_count"] == 132
    assert imports["sets"]["selected_local_import_edges"][
        "row_count"] == 561
    assert imports["sets"]["selected_external_imports"]["row_count"] == 37
    assert imports["combined_positive_callable_count"] == 1207
    assert imports["initialization_only_callable_count"] == 53
    assert imports["unresolved_external_call_site_count"] == 383
    assert imports["external_lexical_import_association_count"] == 20

    assert body["forbidden_broad_bootstrap_modules_reached"] == []
    assert body["selected_three_stage_entrypoint_scope_complete"] is True
    for field in (
            "independent_static_registered_repository_reconstruction_complete",
            "independent_positive_call_diagnostic_reconstruction_complete",
            "independent_inventory_reconstruction_complete",
            "authority_acceptance_graph_complete",
            "execution_influence_graph_complete",
            "exact_source_byte_closure_complete",
            "artifact_typed_occurrence_closure_complete",
            "portable_package_complete",
            "out_of_package_trust_selected",
            "fresh_release_replay_complete"):
        assert body[field] is False
    for field in INVENTORY._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    persisted = canonical.decode("utf-8")
    assert INVENTORY.REPO not in persisted
    assert "/Users/" not in persisted
    assert "file://" not in persisted
    assert all(
        not os.path.isabs(row["logical_path"])
        for row in repository["supplemental_files"])

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _rejects(
        lambda: INVENTORY.validate_document(changed),
        "scientific authority")
    changed = copy.deepcopy(document)
    changed["body"]["positive_call_projection"]["sets"][
        "unresolved_call_sites"]["sha256"] = "0" * 64
    _rejects(
        lambda: INVENTORY.validate_document(changed),
        "changed unresolved-call set commitment")
    _rejects(
        lambda: _load_raw(b'{"schema":1,"schema":2}'),
        "duplicate exact-JSON keys")
    _rejects(
        lambda: INVENTORY.load_inventory(require_released=True),
        "candidate acquired released authority")

    print(
        "scalar_a1_release_direct_chain_execution_inventory_test: three "
        "accepted direct entrypoints, 132 static/138 registered modules, "
        "389 exact mechanically named repository files (37 beyond the prior "
        "compiler envelope), 1154 positive functions, 3587 unresolved "
        "dispatch sites, 1259 lexical imports, 383 unresolved external "
        "calls, no broad predecessor, and every closure/authority blocker "
        "passed")


if __name__ == "__main__":
    main()
