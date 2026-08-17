"""Focused exact-byte and cold-path controls for the flat current Runtime."""

import copy
import os
import subprocess
import sys
import tempfile

import atlas_runtime_contract_current_candidate as RUNTIME
import canonical_identity as CI


HERE = os.path.dirname(os.path.abspath(__file__))


def rejects(action, label):
    try:
        action()
    except (OSError, TypeError, ValueError):
        return
    raise AssertionError("invalid current Runtime accepted: " + label)


def main():
    runtime = RUNTIME.open_default_current_runtime_contract()
    document = runtime.document
    assert runtime.artifact_reference["sha256"] == RUNTIME.REGISTRY_SHA256
    assert runtime.scientific_authority is False
    assert runtime.admission_authority is False
    assert runtime.release_authority is False
    assert runtime.writer_authority is False
    assert runtime.product_authority is False
    assert document["historical_source_chain_required_at_runtime"] is False
    assert document["callbacks_activated"] is True
    assert all(document[field] is False for field in (
        "scientific_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority", "migration_authority",
        "compatibility_authority",
    ))
    assert document["legacy_claim_contract"]["role"] == (
        "byte_exact_differential_target_only")
    assert document["legacy_claim_contract"]["accepted_by_successor"] is False
    assert document["legacy_claim_contract"]["automatic_upgrade"] is False

    identity = runtime.identity
    assert RUNTIME.validate_runtime_contract_identity(identity) == document
    assert RUNTIME.runtime_contract_identity(document)["id"] == identity["id"]

    role = "artifact_parser"
    scope = "based_ring_canonical_evidence_package"
    binding = runtime.component_binding(role, scope=scope)
    assert binding["payload"]["role"] == role
    assert binding["payload"]["scope"] == scope
    assert binding["payload"]["callbacks_activated"] is True
    callback = runtime.resolve_component(role, scope=scope)
    assert callback.__module__ == "based_ring_canonical_release_candidate"
    assert callback.__name__ == "parse_package"
    rejects(
        lambda: runtime.component_binding(role, scope="not_registered"),
        "scope outside the Runtime closure")

    changed = copy.deepcopy(document)
    changed["legacy_claim_contract"]["accepted_by_successor"] = True
    rejects(lambda: RUNTIME.validate_registry(changed), "legacy promotion")
    changed = copy.deepcopy(document)
    changed["required_component_scopes"][0]["scope"] = "not_registered"
    rejects(lambda: RUNTIME.validate_registry(changed), "component substitution")
    changed = copy.deepcopy(document)
    changed["engine_policy"]["resource_thresholds_select_scientific_scope"] = (
        True)
    rejects(lambda: RUNTIME.validate_registry(changed), "resource-selected science")
    rejects(
        lambda: RUNTIME.loads_current_runtime_contract(
            CI.canonical_bytes(document)),
        "noncanonical missing terminal newline")
    rejects(
        lambda: RUNTIME.loads_current_runtime_contract(
            RUNTIME.open_default_current_runtime_contract().raw.replace(
                b'"activation":"release-candidate"',
                b'"activation":"released"', 1)),
        "byte mutation")
    duplicate = runtime.raw.replace(
        b'{', b'{"schema":"atlas-runtime-contract-current@v1-candidate",',
        1)
    rejects(
        lambda: RUNTIME.loads_current_runtime_contract(duplicate),
        "duplicate JSON key")

    with tempfile.TemporaryDirectory() as directory:
        link = os.path.join(directory, "runtime.json")
        os.symlink(RUNTIME.DEFAULT_REGISTRY, link)
        rejects(
            lambda: RUNTIME.open_current_runtime_contract(link),
            "symbolic-link substitution")

    cold = subprocess.run(
        [sys.executable, "-c", """
import sys
sys.path.insert(0, r'""" + HERE + """')
import atlas_runtime_contract_current_candidate as runtime
capability = runtime.open_default_current_runtime_contract()
capability.resolve_component(
    'artifact_parser', scope='based_ring_canonical_evidence_package')
import atlas_support_record_v1
import atlas_support_record_v2
import atlas_successor_admission_v1
import atlas_successor_admission_v2
import atlas_successor_admission_v3
import atlas_successor_claim_v1
import atlas_successor_state_v1
import atlas_successor_assembly_v1
import atlas_validation_session
for name in sys.modules:
    forbidden = (
        name == 'atlas_runtime_contract_v1' or
        name == 'atlas_claim_contract_registry' or
        name == 'identity_domain_registry_successor' or
        name.startswith('identity_domain_registry_artifact_v') or
        name.startswith('atlas_subject_artifact_registry_v') or
        name.startswith('atlas_validator_component_registry_v') or
        name.startswith('atlas_validator_component_effective_v') or
        name.startswith('atlas_subject_artifact_effective_v'))
    if forbidden:
        raise AssertionError('predecessor imported: ' + name)
"""],
        check=False, capture_output=True, text=True)
    if cold.returncode != 0:
        raise AssertionError(
            "cold current Runtime imported a predecessor:\n" +
            cold.stdout + cold.stderr)

    print(
        "atlas_runtime_contract_current_candidate_test: one flat-current "
        "snapshot, nine exact source-bound callbacks, frozen legacy bytes, "
        "identity replay, mutation controls, no authority, and cold "
        "predecessor exclusion pass")


if __name__ == "__main__":
    main()
