"""Adversarial controls for the assurance-qualification Runtime."""

import copy
import hashlib
import pickle

import atlas_runtime_contract_v12 as RUNTIME
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_qualification_adapter as ADAPTER
import solver_verifier_category_v2_release_qualification_profile_registry as PROFILES
import solver_verifier_category_v2_release_qualification_runtime_record as RECORD


def rejects(action, label):
    try:
        action()
    except (AttributeError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError(
        "invalid assurance-qualification Runtime accepted: " + label)


def main():
    document, raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert RUNTIME.registry_semantic_sha256() == (
        RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert raw == CI.canonical_bytes(document) + b"\n"
    assert RUNTIME.loads_runtime(CI.canonical_bytes(document)) == document
    body = document["body"]
    assert body["profile_registry"]["artifact_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID)
    profile_sources = [
        row["artifact"] for row in body["components"]
        if row["logical_name"] ==
        RECORD.PROFILE_REGISTRY_SOURCE_LOGICAL_NAME]
    assert len(profile_sources) == 1
    profile_source = profile_sources[0]
    assert profile_source["artifact_schema"] == "json-document-source@v1"
    assert all(profile_source[field] == body["profile_registry"][field]
               for field in ("sha256", "byte_count", "media_type"))
    assert body["assurance_qualification_candidate_bridge_selected"] is True
    assert body[
        "pair_exact_membership_assurance_coverage_selected"] is True
    assert body[
        "partition_exact_membership_and_pair_coverage_selected"] is True
    assert body["transitive_runtime_source_closure_selected"] is True
    assert body[
        "assurance_qualification_candidate_bridge_established"] is True
    assert body[
        "released_assurance_qualified_pair_partition_established"] is False
    assert "assurance_qualified_pair_and_partition_qualification" not in (
        body["activation_blockers"])
    assert "current_byte_scalar_a1_release_vertical_qualification" in (
        body["activation_blockers"])
    assert all(body[field] is False
               for field in RUNTIME._FALSE_AUTHORITY_FIELDS)

    source_names = {
        row["logical_name"] for row in body["components"]}
    for required in (
        "prototype/atlas_runtime_contract_v11_candidate.json",
        "prototype/atlas_validator_component_effective_v25_candidate.json",
        "prototype/identity_domain_registry_artifact_v18_candidate.json",
        "prototype/solver_verifier_category_v2_release_qualification_candidate.py",
        "prototype/solver_verifier_category_v2_release_qualification_adapter.py",
        "prototype/solver_verifier_category_v2_release_qualification_runtime_record.py",
        RECORD.PROFILE_REGISTRY_SOURCE_LOGICAL_NAME,
    ):
        assert required in source_names

    capability = RUNTIME.open_category_release_qualification_runtime()
    rejects(lambda: copy.copy(capability), "copied Runtime capability")
    rejects(lambda: copy.deepcopy(capability), "deep-copied Runtime capability")
    rejects(lambda: pickle.dumps(capability), "serialized Runtime capability")
    rejects(
        lambda: RUNTIME.ValidatedCategoryReleaseQualificationRuntime(document),
        "direct Runtime capability construction")
    roots = RUNTIME.root_role_assignments(capability)
    assert set(roots) == {
        "component_registry_root", "identity_registry_root",
        "runtime_contract_root"}
    assert roots["runtime_contract_root"] == (
        RUNTIME.runtime_reference(document), CI.canonical_bytes(document))

    assignments = RUNTIME.artifact_assignments(document)
    by_id = {
        reference["artifact_id"]: (reference, exact)
        for reference, exact in assignments}
    assert len(by_id) == len(assignments)
    runtime_reference = RUNTIME.runtime_reference(document)
    assert by_id[runtime_reference["artifact_id"]] == (
        runtime_reference, CI.canonical_bytes(document))
    assert hashlib.sha256(
        by_id[profile_source["artifact_id"]][1]
    ).hexdigest() == body["profile_registry"]["sha256"]

    registry = (
        PROFILES.compile_category_v2_release_qualification_profile_registry_candidate())
    closure_assignments = ADAPTER._runtime_closure_assignments(
        document, assignments)
    closed, canonical_assignments = CLOSURE.build_and_resolve_closure(
        (runtime_reference,), closure_assignments, registry)
    fresh = CLOSURE.resolve_closure(
        CI.canonical_bytes(closed.manifest), canonical_assignments, registry)
    assert closed.root_ids == fresh.root_ids == (
        runtime_reference["artifact_id"],)
    assert closed.artifact_ids == fresh.artifact_ids
    assert RUNTIME.loads_runtime(
        fresh.artifact_bytes(runtime_reference["artifact_id"])) == document
    assert closed.scientific_authority is False
    assert fresh.scientific_authority is False

    rejects(
        lambda: RUNTIME.load_registry(require_released=True),
        "released Runtime authority")
    changed = copy.deepcopy(document)
    changed["body"][
        "released_assurance_qualified_pair_partition_established"] = True
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "unproved released qualification")
    changed = copy.deepcopy(document)
    changed["body"]["activation_blockers"].remove(
        "current_byte_scalar_a1_release_vertical_qualification")
    changed["body"]["open_requirements"].remove(
        "current_byte_scalar_a1_release_vertical_qualification")
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RUNTIME.validate_registry(changed),
        "hidden current-byte blocker")
    changed = copy.deepcopy(document)
    profile_row = next(
        row for row in changed["body"]["components"]
        if row["logical_name"] ==
        RECORD.PROFILE_REGISTRY_SOURCE_LOGICAL_NAME)
    profile_row["artifact"] = copy.deepcopy(
        changed["body"]["base_category_release_runtime"])
    changed["runtime_id"] = RUNTIME._content_id(changed["body"])
    rejects(
        lambda: RECORD.validate_runtime(changed),
        "crossed profile-registry source alias")

    print(
        "atlas_runtime_contract_v12_test: exact v11/v25/v18/83-profile "
        "Runtime, typed profile binding plus same-byte source alias, full "
        "transitive closure and fresh replay, remaining blockers, "
        "noncopyable capability, and no authority passed")


if __name__ == "__main__":
    main()
