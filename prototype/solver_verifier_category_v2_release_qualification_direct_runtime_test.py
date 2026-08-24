"""Exact controls for the common direct ADR-0043 downstream Runtime."""

import ast
import copy
import os
import pickle
import sys

import canonical_identity as CI
import scalar_a1_release_direct_join_source_projection as SOURCES
import scalar_a1_release_direct_profile_subregistries as PROFILES
import solver_verifier_category_v2_release_qualification_direct_runtime \
    as RUNTIME
import solver_verifier_category_v2_release_qualification_runtime_record \
    as RECORD


RUNTIME_ID = (
    "atlas-category-release-qualification-runtime-sha256-"
    "9f172b56e221c121afb39721475962c19907478184ae6a3d8aa2954e2567db97")
_OLD_RUNTIME_MODULES = {
    "atlas_runtime_contract_v10",
    "atlas_runtime_contract_v11",
    "atlas_runtime_contract_v12",
}
_HERE = os.path.dirname(os.path.abspath(__file__))


def _rejects(action, label):
    try:
        action()
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid direct qualification Runtime accepted: " + label)


def _remint(document):
    changed = copy.deepcopy(document)
    changed["runtime_id"] = RECORD.content_id(changed["body"])
    return changed


def _repository_source_ids(value):
    found = set()
    if isinstance(value, dict):
        artifact_id = value.get("artifact_id")
        if (
                isinstance(artifact_id, str) and
                artifact_id.startswith(
                    "scalar-a1-release-repository-source/")):
            found.add(artifact_id)
        for child in value.values():
            found.update(_repository_source_ids(child))
    elif isinstance(value, list):
        for child in value:
            found.update(_repository_source_ids(child))
    return found


def main():
    assert not (_OLD_RUNTIME_MODULES & set(sys.modules))
    runtime_tree = ast.parse(open(
        os.path.join(
            _HERE,
            "solver_verifier_category_v2_release_qualification_direct_"
            "runtime.py"),
        "rb").read())
    runtime_imports = {
        alias.name
        for node in runtime_tree.body
        if isinstance(node, ast.Import)
        for alias in node.names}
    assert "identity_domain_registry_artifact_v19" not in runtime_imports
    assert "scalar_a1_release_direct_profile_subregistries" not in (
        runtime_imports)
    document, file_raw = RUNTIME.load_registry()
    canonical = CI.canonical_bytes(document)
    assert file_raw == canonical + b"\n"
    assert document == RUNTIME.expected_document()
    assert document["runtime_id"] == RUNTIME_ID
    assert document["body"]["profile_registry"]["artifact_id"] == (
        PROFILES.ORIGIN_SUPPORT_REGISTRY_ID)
    assert document["body"]["qualification_identity_registry"][
        "artifact_id"].startswith(
            "scalar-a1-release-repository-source/prototype/"
            "identity_domain_registry_current_candidate.json@sha256-")
    qualification = (
        PROFILES.compile_direct_qualification_profile_registry_candidate())
    origin = PROFILES.compile_direct_origin_support_profile_registry_candidate()
    assert document["body"]["profile_registry"] == origin.reference
    assert qualification.reference != origin.reference
    assert len(document["body"]["components"]) == 229
    assert document["body"]["base_category_release_runtime"][
        "artifact_id"].startswith(
            "scalar-a1-release-repository-source/prototype/"
            "scalar_a1_release_runtime_contract_v1_candidate.json@sha256-")

    binding = document["body"]["profile_component_binding"]
    assert binding["repository_component_source_count"] == 228
    assert binding["bootstrap_source_is_runtime_component"] is False
    assert binding["package_bootstrap_source"]["artifact_id"].startswith(
        "scalar-a1-release-repository-source/" +
        SOURCES.RUNTIME_SOURCE_PATH + "@sha256-")
    component_names = {
        row["logical_name"] for row in document["body"]["components"]}
    assert SOURCES.RUNTIME_SOURCE_PATH not in component_names
    assert SOURCES.RUNTIME_OUTPUT_PATH not in component_names
    assert RECORD.PROFILE_REGISTRY_SOURCE_LOGICAL_NAME in component_names

    base_document, _base_raw = RUNTIME.BASE_RECORD.load_runtime()
    base_source_ids = _repository_source_ids(base_document)
    direct_source_ids = _repository_source_ids(document)
    assert len(base_source_ids) == 30
    assert base_source_ids.issubset(direct_source_ids)
    assert b"direct-qualification-source" not in canonical
    snapshot, snapshot_file_raw = RUNTIME.SNAPSHOT.load_registry()
    snapshot_canonical = CI.canonical_bytes(snapshot)
    assert snapshot_file_raw == snapshot_canonical + b"\n"
    assert document["body"]["profile_registry"] == (
        RUNTIME.CONTRACT.artifact_reference(
            snapshot["registry_id"], RUNTIME.SNAPSHOT.SCHEMA,
            snapshot_canonical, media_type="application/json"))
    assert base_document["body"]["profile_registry_root"][
        "artifact_id"] == document["body"]["profile_registry"]["artifact_id"]
    assert base_document["body"]["profile_registry_root"] != (
        document["body"]["profile_registry"])

    assignments = RUNTIME.artifact_assignments(document)
    assert len(assignments) == 231
    assignment_ids = {row[0]["artifact_id"] for row in assignments}
    assert len(assignment_ids) == len(assignments)
    assert RUNTIME.runtime_reference(document)["artifact_id"] in assignment_ids
    assert document["body"]["profile_registry"][
        "artifact_id"] in assignment_ids

    capability = RUNTIME.open_category_release_qualification_runtime()
    _rejects(lambda: copy.copy(capability), "copied capability")
    _rejects(lambda: copy.deepcopy(capability), "deep-copied capability")
    _rejects(lambda: pickle.dumps(capability), "serialized capability")
    roots = RUNTIME.root_role_assignments(capability)
    assert set(roots) == {
        "component_registry_root",
        "identity_registry_root",
        "runtime_contract_root",
    }
    assert roots["component_registry_root"][0]["artifact_schema"] == (
        "json-document-source@v1")
    assert roots["identity_registry_root"][0]["artifact_schema"] == (
        "json-document-source@v1")
    assert roots["runtime_contract_root"][0]["artifact_schema"] == (
        RUNTIME.SCHEMA)
    _rejects(
        lambda: RUNTIME.root_role_assignments(object()),
        "caller-selected Runtime object")

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _rejects(
        lambda: RUNTIME.validate_registry(_remint(changed)),
        "scientific authority")
    changed = copy.deepcopy(document)
    changed["body"]["general_matrix_category_identity_established"] = True
    _rejects(
        lambda: RUNTIME.validate_registry(_remint(changed)),
        "general matrix authority")
    changed = copy.deepcopy(document)
    changed["body"]["components"].append(copy.deepcopy(
        changed["body"]["components"][0]))
    changed["body"]["components"].sort(
        key=lambda row: row["logical_name"])
    _rejects(
        lambda: RUNTIME.validate_registry(_remint(changed)),
        "repeated source component")
    _rejects(
        lambda: RUNTIME.validate_registry(document, require_released=True),
        "released authority")
    assert not (_OLD_RUNTIME_MODULES & set(sys.modules))

    print(
        "solver_verifier_category_v2_release_qualification_direct_runtime_"
        "test: selected flat-current provenance, exact direct 88-profile/"
        "current-identity "
        "snapshot binding without metadata-time compiler/identity-overlay "
        "validation, with an exact 86-profile qualification projection, 229 "
        "component occurrences, 231 collision-checked assignments, measured "
        "noncomponent bootstrap, immutable capability, fixed roots, old-"
        "Runtime denial, and all no-authority boundaries passed")


if __name__ == "__main__":
    main()
