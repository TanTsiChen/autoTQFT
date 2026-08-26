"""Exact, cold-import, and adversarial controls for current CR-1 Runtime."""

import copy
import json
import os
import pickle
import subprocess
import sys

import atlas_cr1_runtime_contract_current_candidate as RUNTIME
import canonical_identity as CI


def _rejects(action, label):
    try:
        action()
    except (AttributeError, TypeError, ValueError):
        return
    raise AssertionError("invalid flat-current CR-1 Runtime accepted: " + label)


def main():
    cold_script = r"""
import json
import os
import sys
prototype, runtime_path = sys.argv[1:]
sys.path.insert(0, prototype)
import atlas_cr1_runtime_contract_current_candidate as runtime
document, raw = runtime.load_registry(runtime_path)
blocked = sorted(name for name in sys.modules if (
    name.startswith("atlas_runtime_contract_v") or
    name.startswith("atlas_validator_component_effective_v") or
    name.startswith("atlas_validator_component_registry_v") or
    name.startswith("atlas_subject_artifact_registry_v") or
    name.startswith("identity_domain_registry_artifact_v")))
print(json.dumps({"runtime_id": document["runtime_id"],
                  "raw_sha256": runtime._sha256(raw),
                  "blocked": blocked}, sort_keys=True))
"""
    prototype = os.path.dirname(os.path.abspath(__file__))
    cold = subprocess.run(
        [sys.executable, "-I", "-B", "-c", cold_script, prototype,
         RUNTIME.DEFAULT_REGISTRY],
        check=True, cwd=RUNTIME.REPO, capture_output=True, text=True)
    cold_result = json.loads(cold.stdout)
    assert cold_result["raw_sha256"] == RUNTIME.REGISTRY_SHA256
    assert cold_result["blocked"] == []

    document, raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SHA256)
    assert raw == CI.canonical_bytes(document) + b"\n"
    assert document == RUNTIME.expected_document()
    assert document["runtime_id"] == cold_result["runtime_id"]
    body = document["body"]
    assert len(body["components"]) == 63
    assert body["profile_component_binding"]["domain"] == (
        "autotqft.validator-component@atlas-current-candidate-v1")
    assert body["profile_component_binding"]["payload"][
        "callbacks_activated"] is False
    names = [row["logical_name"] for row in body["components"]]
    assert names == sorted(set(names))
    assert not any(
        name.startswith("prototype/atlas_runtime_contract_v") or
        name.startswith("prototype/atlas_validator_component_effective_v") or
        name.startswith("prototype/atlas_validator_component_registry_v")
        for name in names)
    assert body["base_runtime_contract"]["sha256"] == (
        RUNTIME.BASE.REGISTRY_SHA256)
    assert body["effective_component_registry"]["sha256"] == (
        RUNTIME.COMPONENTS.REGISTRY_SHA256)
    assert all(body[field] is False for field in (
        "caller_selected_callbacks", "scientific_authority",
        "admission_authority", "writer_authority", "product_authority"))

    assignments = RUNTIME.artifact_assignments(document)
    assert len(assignments) == 67
    assignment_ids = [row[0]["artifact_id"] for row in assignments]
    assert assignment_ids == sorted(set(assignment_ids))
    assert RUNTIME.runtime_reference(document)["artifact_id"] in assignment_ids

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    changed["runtime_id"] = RUNTIME.CR1._CR1_RUNTIME_PREFIX + RUNTIME._sha256(
        CI.canonical_bytes([
            RUNTIME.CR1._CR1_RUNTIME_TAG, changed["body"]]))
    _rejects(
        lambda: RUNTIME.validate_registry(changed),
        "scientific authority")
    _rejects(
        lambda: RUNTIME.load_registry(require_released=True),
        "released authority")
    _rejects(
        lambda: pickle.dumps(
            RUNTIME.COMPONENTS.open_default_current_validator_component_registry()),
        "serialized component capability")

    print(
        "atlas_cr1_runtime_contract_current_candidate_test: one exact "
        "63-source flat-current CR-1 Runtime, current 33-profile compiler, "
        "67 collision-free source/runtime/typed-provenance assignments, cold "
        "numbered-predecessor exclusion, and all no-authority controls passed")


if __name__ == "__main__":
    main()
