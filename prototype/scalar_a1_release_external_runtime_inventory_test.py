"""Recorded, adversarial, and optional live controls for runtime inventory."""

import copy
import json
import os
import subprocess
import sys

import jsonschema

import scalar_a1_release_external_runtime_inventory as INVENTORY
import scalar_a1_release_runtime_record as RUNTIME_RECORD


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document, raw = INVENTORY.load_inventory()
    with open(INVENTORY.SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)

    body = document["body"]
    summary = body["inventory_summary"]
    assert document["inventory_id"] == (
        "scalar-a1-release-external-runtime-inventory-sha256-"
        "71737ef75c6c3e1a640652456d18a063ab5397adc9bbd7391de76d73417b1195")
    assert summary == {
        "root_count": 9,
        "entry_count": 15298,
        "regular_file_count": 13060,
        "directory_count": 2151,
        "relative_symlink_count": 87,
        "total_regular_file_bytes": 1189855728,
        "python_distribution_count": 11,
        "python_distribution_file_occurrence_count": 2808,
        "duplicate_occurrences_retained_without_semantic_deduplication": True,
    }
    roots = {row["root_id"]: row for row in body["inventory_roots"]}
    assert set(roots) == {
        "cpython-base-runtime", "julia-application-runtime",
        "julia-depot-artifacts", "julia-depot-packages",
        "julia-depot-scratchspaces", "native-cadical-lrat-producer",
        "native-lrat-reference-checker",
        "python-producer-only-sat-distributions",
        "python-verifier-core-distributions",
    }
    producer_paths = {
        row["logical_path"]
        for row in roots["python-producer-only-sat-distributions"]["entries"]}
    verifier_paths = {
        row["logical_path"]
        for row in roots["python-verifier-core-distributions"]["entries"]}
    assert not producer_paths.intersection(verifier_paths)
    assert any("/pyformula" in path for path in producer_paths)
    assert any("/pysolvers" in path for path in producer_paths)
    assert not any("/pyformula" in path or "/pysolvers" in path
                   for path in verifier_paths)
    assert [row["distribution"] for row in body[
        "python_distribution_records"]] == [
            "python-sat", "six", "attrs", "jsonschema",
            "jsonschema-specifications", "mpmath", "numpy", "referencing",
            "rpds-py", "sympy", "typing-extensions"]
    assert [row["tool_id"] for row in body["native_tool_observations"]] == [
        "cadical-lrat-producer", "lrat-trim-reference-checker"]
    assert all(row[
        "source_pin_or_binary_digest_is_scientific_authority"] is False
        for row in body["native_tool_observations"])
    assert body["python_launcher_control"][
        "machine_local_launcher_or_control_text_persisted"] is False
    assert body["python_launcher_control"][
        "launcher_and_venv_relocation_complete"] is False
    assert body["observation_platform"]["julia"][
        "configured_version_selector_bytes_inventoried"] is False
    assert {row["logical_name"] for row in body[
        "unselected_julia_depot_entries"]} == {
            "compiled", "compiled.migrated-stale-20260726", "logs",
            "registries"}
    scope = body["scope_and_stability"]
    assert scope["current_named_bytes_inventoried"] is True
    assert scope["independent_inventory_reconstruction_complete"] is True
    assert scope["co_present_bytes_are_an_execution_allowlist"] is False
    assert scope[
        "python_site_packages_auto_import_permitted_in_sealed_verifier"] is False
    assert scope["sealed_python_dependency_root_injection_implemented"] is False
    for field in INVENTORY._OPEN_CLOSURE_FIELDS:
        assert scope[field] is False
    for field in INVENTORY._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    changed = copy.deepcopy(document)
    changed["body"]["inventory_roots"][0]["entries"][0]["sha256"] = "0" * 64
    _expect_rejected(
        lambda: INVENTORY.validate_document(changed),
        "runtime inventory accepted changed bytes with stale root identity")
    changed = copy.deepcopy(document)
    changed["body"]["python_distribution_file_occurrences"].pop()
    _expect_rejected(
        lambda: INVENTORY.validate_document(changed),
        "runtime inventory accepted a missing distribution occurrence")
    changed = copy.deepcopy(document)
    changed["body"]["scope_and_stability"][
        "complete_external_runtime_byte_closure"] = True
    _expect_rejected(
        lambda: INVENTORY.validate_document(changed),
        "runtime inventory claimed an unproved external byte closure")
    changed = copy.deepcopy(document)
    changed["body"]["release_authority"] = True
    _expect_rejected(
        lambda: INVENTORY.validate_document(changed),
        "runtime inventory acquired release authority")
    _expect_rejected(
        lambda: INVENTORY.load_inventory(require_released=True),
        "runtime inventory acquired released status")
    _expect_rejected(
        lambda: INVENTORY.loads_inventory(
            b'{"schema":"x","schema":"y"}'),
        "runtime inventory accepted a duplicate JSON key")

    assert b"/Users/" not in raw
    assert b"local-exchange" not in raw
    assert b"file://" not in raw

    live_result = None
    if os.environ.get(
            "AUTOTQFT_EXTERNAL_RUNTIME_INVENTORY_LIVE_REPLAY") == "1":
        module = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "scalar_a1_release_external_runtime_inventory_independent.py")
        completed = subprocess.run(
            [
                sys.executable, "-I", "-S", "-B", module,
                INVENTORY.DEFAULT_INVENTORY,
            ], cwd=INVENTORY.REPO, env=os.environ, check=True,
            capture_output=True, text=True)
        live_result = json.loads(completed.stdout)
        assert live_result == {
            "inventory_id": document["inventory_id"],
            "root_count": 9,
            "entry_count": 15298,
            "regular_file_byte_count": 1189855728,
            "distribution_occurrence_count": 2808,
            "every_named_byte_and_occurrence_replayed": True,
            "fresh_process": True,
            "scientific_authority": False,
            "release_authority": False,
        }

    suffix = (
        " Fresh isolated replay independently reconstructed every current "
        "byte and RECORD occurrence."
        if live_result is not None else
        " Live replay is explicitly opt-in because this observation is not "
        "a portable release package.")
    print(
        "scalar_a1_release_external_runtime_inventory_test: 9 path-free "
        "logical roots bind 1,189,855,728 regular-file bytes; verifier-core "
        "and producer-only Python distributions remain separate, every "
        "distribution occurrence is retained, and all execution-closure, "
        "portability, trust, and authority claims fail closed." + suffix)


if __name__ == "__main__":
    main()
