"""Exact and adversarial controls for the current terminal observation."""

import ast
import copy
import os

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import scalar_a1_release_current_downstream_occurrence_observation \
    as OBSERVATION


CURRENT_RUNTIME_ID = (
    "atlas-category-release-qualification-runtime-sha256-"
    "2830ef8bc93fa6afefc335b82cd0fbc622acf3a69092e397b06492975bef9387")
CURRENT_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "1bf070c0684082a4232e29f7f4299920a2a11925bb6e4cb3d78b78cf3a7adde6")


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("invalid current terminal observation accepted: " + label)


def _remint(body):
    return CLOSURE._mint_manifest_document(body)


def _capture_imports():
    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "capture_scalar_a1_release_current_downstream_occurrence_"
        "observation.py")
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read(), filename=path)
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def _predecessor_document():
    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "scalar_a1_release_direct_downstream_occurrence_observation_v1_"
        "candidate.json")
    with open(path, "rb") as handle:
        file_raw = handle.read()
    raw = file_raw[:-1] if file_raw.endswith(b"\n") else file_raw
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    return document


def main():
    document, file_raw = OBSERVATION.load_observation()
    canonical = CI.canonical_bytes(document)
    assert file_raw == canonical + b"\n"
    body = document["body"]
    facts = OBSERVATION.validate_observation(document)
    assert facts["direct_runtime_id"] == CURRENT_RUNTIME_ID
    assert facts["profile_registry_id"] == CURRENT_PROFILE_REGISTRY_ID
    assert facts["artifact_count"] == len(body["artifact_index"]) == 788
    assert facts["dependency_occurrence_count"] == len(
        body["dependency_occurrences"]) == 4251
    assert facts["direct_runtime_typed_occurrence_count"] == 259
    assert facts["current_direct_terminal_occurrence_observed"] is True
    assert all(facts[field] is False for field in (
        "historical_differential_required",
        "artifact_payload_archive_replayed",
        "independent_reconstruction_complete",
        "fresh_end_to_end_milestone_complete",
        "scientific_authority", "release_authority",
        "writer_authority", "product_authority",
    ))

    forbidden_imports = {
        "atlas_runtime_contract_v10",
        "atlas_runtime_contract_v11",
        "atlas_runtime_contract_v12",
        "capture_scalar_a1_release_direct_route_occurrence_observation",
        "scalar_a1_release_instance_occurrence_observation",
    }
    assert not (_capture_imports() & forbidden_imports)

    changed = copy.deepcopy(body)
    changed["scientific_authority"] = True
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed)),
        "scientific authority")

    changed = copy.deepcopy(body)
    changed["roots"] = [next(
        row["artifact_id"] for row in changed["artifact_index"]
        if row["artifact_id"] not in body["roots"])]
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed)),
        "substituted terminal root")

    changed = copy.deepcopy(body)
    edge = next(
        row for row in changed["dependency_occurrences"]
        if row["dependent_artifact_id"] == CURRENT_RUNTIME_ID and
        row["role"] == "runtime_source_artifact")
    edge["occurrence"] = "source-99999999"
    changed["dependency_occurrences"].sort(key=CLOSURE._edge_key)
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed)),
        "changed direct Runtime occurrence")

    changed = copy.deepcopy(body)
    route = next(
        row for row in changed["artifact_index"]
        if row["artifact_schema"] == OBSERVATION.ROUTE_SCHEMA)
    route["artifact_schema"] = "python-source@v1"
    _rejects(
        lambda: OBSERVATION.validate_observation(_remint(changed)),
        "missing route record")

    _rejects(
        lambda: OBSERVATION.validate_observation(_predecessor_document()),
        "frozen predecessor graph")
    print(
        "scalar_a1_release_current_downstream_occurrence_observation_test: "
        "current 88-profile/788-artifact/4251-occurrence graph, sole "
        "source-aligned direct Runtime, exact selected record counts, "
        "predecessor denial, canonical transport, and no-authority controls "
        "passed")


if __name__ == "__main__":
    main()
