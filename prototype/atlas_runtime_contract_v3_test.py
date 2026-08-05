"""Adversarial controls for the combined receipt-backed RuntimeContract."""

import copy

import jsonschema

import atlas_fr_receipt_backed_subject as C7
import atlas_runtime_contract_v3 as RUNTIME
import atlas_validator_component_effective_v16 as COMPONENTS
import atlas_validator_component_registry_v15 as C7_COMPONENT
import atlas_validator_component_registry_v16 as PROFILE_COMPONENT
import canonical_identity as CI
import solver_verifier_cr1_successor_compact as COMPACT
import solver_verifier_cr1_successor_resolved as RESOLVED


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid combined RuntimeContract: " + label)


def main():
    document, raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    body = document["body"]
    assert body["profile_registry"]["registry_id"] == (
        COMPACT.COMBINED_PROFILE_REGISTRY_ID)
    assert body["compatibility_scopes"] == list(
        COMPACT.COMPATIBILITY_SCOPES)
    assert body["exact_source_bytes_required"] is True
    assert body["caller_selected_callbacks"] is False
    assert body["matrix_or_additional_family_completion_claimed"] is False
    assert body["product_authority"] is False
    runtime_validator = RUNTIME.open_resolved_validator()
    assert runtime_validator.runtime_reference == RUNTIME.runtime_reference(
        document)
    rejects(
        lambda: RESOLVED.ValidatedRuntimeResolver(document),
        "resolved validator opened outside the fixed runtime loader")
    for row in body["components"]:
        reference = row["artifact"]
        assert reference["media_type"] == COMPACT._SOURCE_MEDIA_TYPES[
            reference["artifact_schema"]]

    effective, _raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    COMPONENTS.validate_component_binding(
        body["profile_component_binding"], PROFILE_COMPONENT.ROLE,
        scope=PROFILE_COMPONENT.SCOPE, registry=effective)
    c7_registry, _raw = C7_COMPONENT.load_registry(
        expected_semantic_sha256=C7_COMPONENT.REGISTRY_SEMANTIC_SHA256)
    for row, scope in zip(
            body["receipt_backed_c7_component_bindings"],
            (C7.F_SCOPE, C7.R_SCOPE)):
        C7_COMPONENT.validate_component_binding(
            row["component"], C7_COMPONENT.ROLE,
            scope=scope, registry=c7_registry)
        _scope_row, implementation = COMPONENTS._scoped_row(
            effective, C7_COMPONENT.ROLE, scope)
        assert row["component"]["payload"]["source_registry"] == (
            implementation["source_registry"])
        assert row["component"]["payload"]["component"] == (
            implementation["component"])
        effective_selection_binding = COMPONENTS.component_binding(
            C7_COMPONENT.ROLE, scope=scope, registry=effective)
        assert row["component"]["id"] != effective_selection_binding["id"]

    assignments = RUNTIME.artifact_assignments(document)
    ids = [reference["artifact_id"] for reference, _raw in assignments]
    assert len(ids) == len(set(ids))
    assert RUNTIME.runtime_reference(document)["artifact_id"] in ids
    for reference, exact in assignments:
        assert reference["byte_count"] == len(exact)
        assert reference["sha256"] == RUNTIME._sha256(exact)

    rejects(lambda: RUNTIME.load_registry(require_released=True),
            "released authority")
    changed = copy.deepcopy(document)
    changed["body"]["profile_registry"]["registry_id"] = (
        "closed-artifact-profile-registry-sha256-" + "0" * 64)
    rejects(lambda: RUNTIME.validate_registry(changed), "profile registry")
    changed = copy.deepcopy(document)
    changed["body"]["receipt_backed_c7_component_bindings"].pop()
    rejects(lambda: RUNTIME.validate_registry(changed), "missing R component")
    changed = copy.deepcopy(document)
    changed["body"]["components"].pop()
    rejects(lambda: RUNTIME.validate_registry(changed), "source omitted")
    changed = copy.deepcopy(document)
    python_source = next(
        row for row in changed["body"]["components"]
        if row["artifact"]["artifact_schema"] == "python-source@v1")
    assert python_source["artifact"]["media_type"] == "text/plain"
    python_source["artifact"]["media_type"] = "application/json"
    changed["runtime_id"] = COMPACT._document_id(
        COMPACT._RUNTIME_PREFIX, COMPACT._RUNTIME_TAG, changed["body"])
    rejects(lambda: COMPACT.validate_runtime(changed),
            "Python source with JSON media type")
    changed = copy.deepcopy(document)
    changed["body"]["product_authority"] = True
    rejects(lambda: RUNTIME.validate_registry(changed), "product authority")

    print(
        "atlas_runtime_contract_v3_test: immutable CR1 base, effective-v16 "
        "F/R C7 plus compact profile bindings, fixed 37-profile registry, "
        "complete exact source assignments, compatibility disclosure, and "
        "no scientific/admission/writer/product authority passed")


if __name__ == "__main__":
    main()
