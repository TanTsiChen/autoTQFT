"""Exact and adversarial controls for the real scalar/A1 occurrence graph."""

import copy
import os
import tempfile

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_release_instance_occurrence_observation as OBSERVATION
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_qualification_candidate as QUAL


MANIFEST_ID = (
    "closed-artifact-closure-manifest-sha256-"
    "a0de60a819faecc0a3b5254b80b1da78462b8a6f3c03042232056ef183695249")
QUALIFICATION_RUNTIME_ID = (
    "atlas-category-release-qualification-runtime-sha256-"
    "ca3721ca0e2d9a999b981e843f9867316f5120623f1b086aec4dda7382513ba1")


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("invalid instance-occurrence evidence accepted: " + label)


def _remint(body):
    return CLOSURE._mint_manifest_document(body)


def _load_raw(raw):
    descriptor, path = tempfile.mkstemp(prefix="scalar-a1-occurrence-test-")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
        return OBSERVATION.load_observation(path)
    finally:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass


def main():
    document, file_raw = OBSERVATION.load_observation()
    canonical = CI.canonical_bytes(document)
    assert file_raw == canonical + b"\n"
    body = document["body"]
    assert document["manifest_id"] == MANIFEST_ID
    assert body["artifact_count"] == len(body["artifact_index"]) == 690
    assert body["dependency_occurrence_count"] == len(
        body["dependency_occurrences"]) == 6615
    assert body["roots"] == [
        "ROQ2-sha256-1b84ba9438d297d817ee7bc1f1418b884b8a380a2ec144ee987db1364cc2c6ca"]

    schema_by_id = {
        row["artifact_id"]: row["artifact_schema"]
        for row in body["artifact_index"]}
    route_ids = {
        artifact_id for artifact_id, schema in schema_by_id.items()
        if schema == RELEASE.ROUTE_SCHEMA}
    assert len(route_ids) == 4
    route_role_edges = [
        edge for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] in route_ids and
        edge["role"] == "route_role_artifact"]
    for role in (
            "component_registry_root", "identity_registry_root",
            "runtime_contract_root"):
        assert len([
            edge for edge in route_role_edges
            if edge["occurrence"].endswith("-" + role)]) == 4

    projection = OBSERVATION.project_without_historical_runtime_sources(
        document)
    assert projection["source_manifest_id"] == MANIFEST_ID
    assert projection["qualification_runtime_leaf"] == (
        QUALIFICATION_RUNTIME_ID)
    assert projection["artifact_count"] == 629
    assert projection["dependency_occurrence_count"] == 6248
    assert projection["instance_artifact_schema_count"] == 84
    assert projection[
        "removed_historical_runtime_source_artifact_count"] == 61
    assert projection[
        "removed_historical_runtime_source_occurrence_count"] == 367
    assert projection["profile_target_union_used_as_instance_evidence"] is False
    assert projection["historical_qualification_runtime_reinterpreted"] is False
    assert projection["successor_runtime_source_closure_established"] is False
    assert projection["independent_reconstruction_complete"] is False
    assert projection["scientific_authority"] is False
    assert projection["release_authority"] is False

    retained_ids = {
        row["artifact_id"] for row in projection["artifact_index"]}
    removed = {
        row["artifact_id"]: row["artifact_schema"]
        for row in body["artifact_index"]
        if row["artifact_id"] not in retained_ids}
    assert len(removed) == 61
    assert set(removed.values()) == {
        "json-document-source@v1", "json-schema-source@v1",
        "julia-source@v1", "python-source@v1"}
    runtime_edges = [
        edge for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] == QUALIFICATION_RUNTIME_ID]
    assert len(runtime_edges) == 367
    assert sum(
        edge["role"] == "runtime_source_artifact"
        for edge in runtime_edges) == 364

    _rejects(
        lambda: _load_raw(canonical + b"\n\n"),
        "a noncanonical transport envelope")
    _rejects(
        lambda: _load_raw(b'{"schema":1,"schema":2}'),
        "duplicate exact-JSON keys")

    changed_body = copy.deepcopy(body)
    changed_body["scientific_authority"] = True
    changed = _remint(changed_body)
    _rejects(
        lambda: _load_raw(CI.canonical_bytes(changed)),
        "scientific authority on evidence-only observation")

    changed_body = copy.deepcopy(body)
    extra_runtime = next(
        row for row in changed_body["artifact_index"]
        if row["artifact_schema"] == "python-source@v1")
    extra_runtime["artifact_schema"] = QUAL.QUALIFICATION_RUNTIME_SCHEMA
    _rejects(
        lambda: OBSERVATION.project_without_historical_runtime_sources(
            _remint(changed_body)),
        "two qualification Runtime leaves")

    changed_body = copy.deepcopy(body)
    runtime_row = next(
        row for row in changed_body["artifact_index"]
        if row["artifact_id"] == QUALIFICATION_RUNTIME_ID)
    runtime_row["artifact_schema"] = "json-document-source@v1"
    _rejects(
        lambda: OBSERVATION.project_without_historical_runtime_sources(
            _remint(changed_body)),
        "a missing qualification Runtime leaf")

    changed_body = copy.deepcopy(body)
    removed_id = next(iter(sorted(removed)))
    removed_row = next(
        row for row in changed_body["artifact_index"]
        if row["artifact_id"] == removed_id)
    removed_row["artifact_schema"] = "scientific-solver-request@v1-candidate"
    _rejects(
        lambda: OBSERVATION.project_without_historical_runtime_sources(
            _remint(changed_body)),
        "a non-source artifact hidden below the historical Runtime cut")

    print(
        "scalar_a1_release_instance_occurrence_observation_test: the real "
        "85-profile terminal manifest, four direct F/R route-role surfaces, "
        "single frozen Runtime-v12 leaf, exact 629-artifact/6248-occurrence "
        "projection, source-only cut, canonical transport, and no-authority "
        "boundary passed adversarial replay")


if __name__ == "__main__":
    main()
