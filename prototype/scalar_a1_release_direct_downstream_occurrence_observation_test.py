"""Exact and adversarial controls for the direct downstream observation."""

import copy
import os
import tempfile

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_release_direct_downstream_occurrence_observation \
    as OBSERVATION
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_qualification_candidate as QUAL


MANIFEST_ID = (
    "closed-artifact-closure-manifest-sha256-"
    "f9952be06b2c7437952c385f0cbab04e9fb0107f92fc2e8d798c5a30489b57e0")
RUNTIME_ID = (
    "atlas-category-release-qualification-runtime-sha256-"
    "3dfe19c32d816a0fbccabf6caad9c0a92dce7055335f3b0af8d106d4b62cf310")
ROOT_ID = (
    OBSERVATION.TERMINAL_ROOT_ID)


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("invalid direct downstream observation accepted: " + label)


def _remint(body):
    return CLOSURE._mint_manifest_document(body)


def _load_raw(raw):
    descriptor, path = tempfile.mkstemp(
        prefix="scalar-a1-direct-downstream-test-")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
        return OBSERVATION.load_observation(path)
    finally:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass


def _replace_artifact_id(body, old, new):
    for reference in body["artifact_index"]:
        if reference["artifact_id"] == old:
            reference["artifact_id"] = new
    body["roots"] = [new if value == old else value for value in body["roots"]]
    for edge in body["dependency_occurrences"]:
        if edge["dependent_artifact_id"] == old:
            edge["dependent_artifact_id"] = new
        if edge["dependency_artifact_id"] == old:
            edge["dependency_artifact_id"] = new
    body["artifact_index"].sort(key=lambda row: row["artifact_id"])
    body["dependency_occurrences"].sort(key=CLOSURE._edge_key)


def main():
    document, file_raw = OBSERVATION.load_observation()
    canonical = CI.canonical_bytes(document)
    assert file_raw == canonical + b"\n"
    assert document["manifest_id"] == MANIFEST_ID
    body = document["body"]
    assert body["artifact_count"] == len(body["artifact_index"]) == 1015
    assert body["dependency_occurrence_count"] == len(
        body["dependency_occurrences"]) == 6639
    assert body["roots"] == [ROOT_ID]

    facts = OBSERVATION.validate_observation(document)
    assert facts == {
        "manifest_id": MANIFEST_ID,
        "historical_manifest_id": (
            "closed-artifact-closure-manifest-sha256-"
            "a0de60a819faecc0a3b5254b80b1da78462b8a6f3c03042232056ef183695249"),
        "direct_runtime_id": RUNTIME_ID,
        "artifact_count": 1015,
        "dependency_occurrence_count": 6639,
        "direct_runtime_typed_occurrence_count": 391,
        "preserved_upstream_artifact_count": 210,
        "integrated_direct_downstream_differential_complete": True,
        "clean_execution_influence_closure_complete": False,
        "exact_source_byte_closure_complete": False,
        "independent_reconstruction_complete": False,
        "portable_package_complete": False,
        "scientific_authority": False,
        "release_authority": False,
    }

    schemas = {
        row["artifact_id"]: row["artifact_schema"]
        for row in body["artifact_index"]}
    route_ids = {
        artifact_id for artifact_id, schema in schemas.items()
        if schema == RELEASE.ROUTE_SCHEMA}
    assert len(route_ids) == 4
    runtime_edges = [
        edge for edge in body["dependency_occurrences"]
        if edge["dependent_artifact_id"] == RUNTIME_ID]
    assert len(runtime_edges) == 391
    assert sum(
        edge["role"] == "runtime_source_artifact"
        for edge in runtime_edges) == 388

    _rejects(
        lambda: _load_raw(canonical + b"\n\n"),
        "noncanonical transport bytes")
    _rejects(
        lambda: _load_raw(b'{"schema":1,"schema":2}'),
        "duplicate exact-JSON keys")

    changed_body = copy.deepcopy(body)
    changed_body["scientific_authority"] = True
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed_body)),
        "scientific authority")

    changed_body = copy.deepcopy(body)
    changed_body["roots"] = [next(
        row["artifact_id"] for row in changed_body["artifact_index"]
        if row["artifact_id"] != ROOT_ID)]
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed_body)),
        "substituted terminal output root")

    changed_body = copy.deepcopy(body)
    runtime_edge = next(
        edge for edge in changed_body["dependency_occurrences"]
        if edge["dependent_artifact_id"] == RUNTIME_ID and
        edge["role"] == "runtime_source_artifact")
    runtime_edge["occurrence"] = "source-99999999"
    changed_body["dependency_occurrences"].sort(key=CLOSURE._edge_key)
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed_body)),
        "changed direct Runtime occurrence")

    changed_body = copy.deepcopy(body)
    route_row = next(
        row for row in changed_body["artifact_index"]
        if row["artifact_schema"] == RELEASE.ROUTE_SCHEMA)
    route_row["artifact_schema"] = "python-source@v1"
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed_body)),
        "changed preserved upstream artifact set")

    historical, _raw = OBSERVATION.HISTORICAL.load_observation()
    historical_runtime_id = next(
        row["artifact_id"] for row in historical["body"]["artifact_index"]
        if row["artifact_schema"] == QUAL.QUALIFICATION_RUNTIME_SCHEMA)
    changed_body = copy.deepcopy(body)
    _replace_artifact_id(changed_body, RUNTIME_ID, historical_runtime_id)
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed_body)),
        "historical Runtime substitution")

    changed_body = copy.deepcopy(body)
    extra = next(
        row for row in changed_body["artifact_index"]
        if row["artifact_schema"] == "python-source@v1")
    extra["artifact_schema"] = QUAL.QUALIFICATION_RUNTIME_SCHEMA
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed_body)),
        "a second qualification Runtime")

    print(
        "scalar_a1_release_direct_downstream_occurrence_observation_test: "
        "the 1015-artifact/6639-occurrence direct terminal graph, sole "
        "candidate-3 Runtime with 391 exact typed occurrences, four routes, "
        "210 preserved upstream artifacts, 1/1/4/1 downstream records, "
        "canonical transport, old-Runtime denial, and all no-authority "
        "boundaries passed adversarial replay")


if __name__ == "__main__":
    main()
