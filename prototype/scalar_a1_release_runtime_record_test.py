"""Adversarial controls for the lightweight selected Runtime reader."""

import copy
import json
import os
import subprocess
import sys

import scalar_a1_release_runtime_record as RECORD


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    module_path = os.path.abspath(RECORD.__file__)
    cold_script = r"""
import importlib.util
import json
import os
import sys
module_path, runtime_path = sys.argv[1:]
sys.path.insert(0, os.path.dirname(module_path))
spec = importlib.util.spec_from_file_location("selected_runtime_record", module_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
document, raw = module.load_runtime(runtime_path)
blocked = sorted(name for name in sys.modules if (
    name == "jsonschema" or name == "canonical_identity" or
    name == "scalar_a1_release_runtime_contract" or
    name.startswith("atlas_runtime_contract_v") or
    name.startswith("identity_domain_registry_artifact_v") or
    name.startswith("pysat") or name.startswith("sympy") or
    name.startswith("numpy")))
print(json.dumps({"runtime_id": document["runtime_id"], "blocked": blocked,
                  "byte_count": len(raw)}, sort_keys=True))
"""
    cold = subprocess.run(
        [sys.executable, "-I", "-S", "-B", "-c", cold_script,
         module_path, RECORD.DEFAULT_RUNTIME],
        check=True, capture_output=True, text=True)
    cold_result = json.loads(cold.stdout)
    assert cold_result["runtime_id"] == RECORD.SELECTED_RUNTIME_ID
    assert cold_result["blocked"] == []

    document, raw = RECORD.load_runtime()
    assert document["runtime_id"] == RECORD.SELECTED_RUNTIME_ID
    assert len(raw) == cold_result["byte_count"]
    assert RECORD.loads_runtime(raw) == document
    assert RECORD.compare_same_identity_bytes(raw, raw) is True
    reference = RECORD.runtime_reference(document)
    assert reference["artifact_id"] == RECORD.SELECTED_RUNTIME_ID
    assert reference["artifact_schema"] == RECORD.SCHEMA
    assert reference["byte_count"] == len(raw)
    assert document["body"]["semantic_seed_manifest_root"][
        "artifact_id"] == RECORD.SELECTED_SEMANTIC_SEED_ID
    assert not hasattr(RECORD, "open_runtime")
    assert not hasattr(RECORD, "resolve_selected_profile_compiler")

    _expect_rejected(
        lambda: RECORD.loads_runtime(raw + b"\n"),
        "canonical parser accepted a transport newline")
    _expect_rejected(
        lambda: RECORD.loads_runtime(b'{"a":1,"a":2}'),
        "record parser accepted a duplicate key")
    _expect_rejected(
        lambda: RECORD.loads_runtime(b"1.0"),
        "record parser accepted floating-point JSON")
    _expect_rejected(
        lambda: RECORD.loads_runtime(b"{} "),
        "record parser accepted noncanonical whitespace")

    changed = copy.deepcopy(document)
    changed["body"]["matrix_capability_selected"] = True
    changed["runtime_id"] = RECORD._runtime_id(changed["body"])
    _expect_rejected(
        lambda: RECORD.validate_document(changed),
        "record parser accepted a selected matrix capability")
    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    changed["runtime_id"] = RECORD._runtime_id(changed["body"])
    _expect_rejected(
        lambda: RECORD.validate_document(changed),
        "record parser acquired scientific authority")
    changed = copy.deepcopy(document)
    changed["body"]["known_repository_surface"][
        "dynamic_execution_influence_closure_complete"] = True
    changed["runtime_id"] = RECORD._runtime_id(changed["body"])
    _expect_rejected(
        lambda: RECORD.validate_document(changed),
        "record parser closed a dynamic execution gap")
    changed = copy.deepcopy(document)
    changed["body"]["bootstrap_sources"].append(copy.deepcopy(
        changed["body"]["bootstrap_sources"][0]))
    changed["runtime_id"] = RECORD._runtime_id(changed["body"])
    _expect_rejected(
        lambda: RECORD.validate_document(changed),
        "record parser accepted a repeated bootstrap source")
    _expect_rejected(
        lambda: RECORD.validate_document(document, require_released=True),
        "record parser acquired released authority")

    print(
        "scalar_a1_release_runtime_record_test: the selected e162 Runtime "
        "record parses under isolated stdlib-only Python without importing "
        "the full Runtime/component/solver stack; exact bytes, duplicate "
        "keys, selected roots, bootstrap shape, open closure fields, and all "
        "authority boundaries fail closed, while full Runtime validation "
        "remains a separate prerequisite for scientific execution")


if __name__ == "__main__":
    main()
