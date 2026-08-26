"""Semantic differential from frozen CR-1 Runtime v2 to flat current."""

import hashlib
import os

import atlas_cr1_runtime_contract_current_candidate as CURRENT
import canonical_identity as CI
import solver_verifier_cr1_adapter as CR1


HISTORICAL_RAW_SHA256 = (
    "ee56b31ef3becaca8b1eb798e3123c05411809e00c9389a0693680f5c06ba175")


def _component_semantics(binding):
    component = CI.loads_exact_json(CI.canonical_json(
        binding["payload"]["component"]))
    del component["dependency_sha256"]
    return component


def _assert_current_profile_extension(old_binding, new_binding):
    old = _component_semantics(old_binding)
    new = _component_semantics(new_binding)
    for field in (
            "call_signature", "component_profile", "role",
            "supported_scopes", "unsupported_scope_semantics"):
        assert old[field] == new[field]
    assert old["entrypoint"] == {
        "module": "solver_verifier_cr1_adapter",
        "callable": "compile_scalar_a1_profile_registry_candidate",
    }
    assert new["entrypoint"] == {
        "module": "solver_verifier_cr1_adapter",
        "callable": "compile_scalar_a1_profile_registry_current_candidate",
    }
    additions = {
        "prototype/atlas_subject_artifact_current_candidate.py",
        "prototype/atlas_subject_artifact_current_candidate.json",
        "prototype/identity_domain_registry_current_candidate.py",
        "prototype/identity_domain_registry_current_candidate.json",
        "prototype/jl/scientific_exact_verifier_progress.jl",
    }
    assert set(new["dependency_paths"]) == set(old["dependency_paths"]) | (
        additions)
    assert new["implementation_status"] == (
        "flat_current_scalar_a1_cr1_profile_component_candidate_not_released")
    assert new["semantic_contract"] == (
        "fixed-33-schema-scalar-category-a1-complete-envelope-and-typed-flat-"
        "current-provenance-profile-role-target-universe-with-exact-byte-"
        "validation-and-dependency-extraction@v1")


def main():
    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "atlas_runtime_contract_v2_candidate.json")
    with open(path, "rb") as handle:
        historical_raw = handle.read()
    assert hashlib.sha256(historical_raw).hexdigest() == (
        HISTORICAL_RAW_SHA256)
    historical = CI.loads_exact_json(historical_raw.decode("utf-8"))
    assert historical_raw == CI.canonical_bytes(historical) + b"\n"
    CR1._validate_cr1_runtime_contract(historical)

    current, _raw = CURRENT.load_registry(
        expected_semantic_sha256=CURRENT.REGISTRY_SHA256)
    old_body = historical["body"]
    new_body = current["body"]
    assert old_body["profile_registry"] == {
        "schema": "closed-artifact-profile-registry@v1-candidate",
        "registry_id": CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID,
    }
    assert new_body["profile_registry"] == {
        "schema": "closed-artifact-profile-registry@v1-candidate",
        "registry_id": CR1.CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID,
    }
    _assert_current_profile_extension(
        old_body["profile_component_binding"],
        new_body["profile_component_binding"])
    assert old_body["profile_component_binding"]["payload"][
        "source_registry"] == new_body["profile_component_binding"][
            "payload"]["source_registry"]
    assert all(old_body[field] is new_body[field] is False for field in (
        "caller_selected_callbacks", "scientific_authority",
        "admission_authority", "writer_authority", "product_authority"))
    assert old_body["exact_source_bytes_required"] is (
        new_body["exact_source_bytes_required"] is True)
    assert historical["runtime_id"] != current["runtime_id"]
    assert old_body["base_runtime_contract"] != (
        new_body["base_runtime_contract"])
    assert old_body["effective_component_registry"] != (
        new_body["effective_component_registry"])

    print(
        "atlas_cr1_runtime_contract_current_historical_differential_test: "
        "the frozen CR-1 Runtime retains its exact 30-profile compiler while "
        "the flat-current Runtime adds exactly three typed provenance profiles; "
        "the category-facing profile selection, source-registry origin, and "
        "authority ceiling remain fixed while current provenance is reminted")


if __name__ == "__main__":
    main()
