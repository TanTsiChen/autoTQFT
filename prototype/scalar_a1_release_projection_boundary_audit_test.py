"""Adversarial controls for the ADR-0043 implementation boundary."""

import copy
import os

import scalar_a1_release_projection_boundary_audit as AUDIT


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document = AUDIT.expected_document()
    AUDIT.validate_document(document)
    body = document["body"]

    current = body["current_candidate_execution_influence"]
    current_modules = {row["module"] for row in current["modules"]}
    assert set(AUDIT.FORBIDDEN_BROAD_BOOTSTRAP_MODULES) <= current_modules
    assert {
        "atlas_runtime_contract_v10",
        "atlas_runtime_contract_v11",
        "atlas_runtime_contract_v12",
        "solver_verifier_category_v2_matrix_pair_adapter",
    } == set(body["forbidden_broad_bootstrap_modules_reached"])
    assert current["static_import_closure_complete"] is True
    assert current["data_driven_dynamic_import_closure_complete"] is False
    assert current["relative_import_site_count"] == 0

    compiler = body["profile_compiler_execution_influence"]
    compiler_modules = {row["module"] for row in compiler["modules"]}
    assert compiler["module_count"] == 114
    assert "scalar_a1_release_direct_profile_registry" in compiler_modules
    assert (
        "solver_verifier_category_v2_release_origin_support_profile_registry"
        not in compiler_modules)
    assert "solver_verifier_category_v2_matrix_pair_adapter" not in (
        compiler_modules)
    assert "atlas_runtime_contract_v10" not in compiler_modules
    assert "atlas_runtime_contract_v11" not in compiler_modules
    assert "atlas_runtime_contract_v12" not in compiler_modules
    assert compiler["static_import_closure_complete"] is True

    for closure in (
            body["current_candidate_source_closure"],
            body["profile_compiler_source_closure"]):
        assert closure["file_count"] == len(closure["files"])
        assert closure["total_byte_count"] == sum(
            row["byte_count"] for row in closure["files"])
        assert all(
            not os.path.isabs(row["logical_path"])
            for row in closure["files"])

    assert body["current_candidate_is_adr0043_release_bootstrap"] is False
    assert body["direct_common_engine_bootstrap_established"] is True
    for field in AUDIT._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "boundary audit accepted scientific authority")

    changed = copy.deepcopy(document)
    changed["body"]["semantic_seeds"]["current_adapter_roots"].pop()
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "boundary audit accepted a missing semantic root")

    changed = copy.deepcopy(document)
    changed["body"]["current_candidate_execution_influence"][
        "modules"][0]["sha256"] = "0" * 64
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "boundary audit accepted changed exact source bytes")

    _expect_rejected(
        lambda: AUDIT.validate_document(document, require_released=True),
        "boundary audit acquired released authority")

    print(
        "scalar_a1_release_projection_boundary_audit_test: current adapters "
        "were mechanically rejected as the ADR-0043 bootstrap; the direct "
        "85-profile compiler avoided the historical compiler, matrix, and "
        "Runtime-v10-v12 chains; dynamic/data/non-Python and all authority "
        "closures stayed explicit blockers")


if __name__ == "__main__":
    main()
