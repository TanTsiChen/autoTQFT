"""Exact and adversarial controls for authority-acceptance audit v2."""

import copy
import os
import tempfile

import canonical_identity as CI
import scalar_a1_release_authority_acceptance_audit_v2 as AUDIT


AUDIT_ID = (
    "scalar-a1-release-authority-acceptance-v2-sha256-"
    "a1d752b9ec97c244447f6d3357364d2e09ef934974640f678f6dd9f937de373b")
ROUTE_RUNTIME_ID = (
    "scalar-a1-release-runtime-sha256-"
    "d0658240f267f4b357af375d3339c8fae5cfe3e8d119629a3ee0cee81c2aa638")
DOWNSTREAM_RUNTIME_ID = (
    "atlas-category-release-qualification-runtime-sha256-"
    "3dfe19c32d816a0fbccabf6caad9c0a92dce7055335f3b0af8d106d4b62cf310")


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError(
        "invalid authority-acceptance v2 candidate accepted: " + label)


def _load_raw(raw):
    descriptor, path = tempfile.mkstemp(
        prefix="scalar-a1-authority-acceptance-v2-test-")
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
        return AUDIT.load_audit(path)
    finally:
        try:
            os.unlink(path)
        except FileNotFoundError:
            pass


def main():
    document, file_raw = AUDIT.load_audit(expected_audit_id=AUDIT_ID)
    canonical = CI.canonical_bytes(document)
    assert file_raw == canonical + b"\n"
    assert document["audit_id"] == AUDIT_ID
    body = document["body"]

    route = body["route_runtime_acceptance"]
    downstream = body["downstream_runtime_acceptance"]
    assert route["runtime"]["artifact_id"] == ROUTE_RUNTIME_ID
    assert downstream["runtime"]["artifact_id"] == DOWNSTREAM_RUNTIME_ID
    assert route["capability_root_occurrence_count"] == 10
    assert downstream["capability_root_occurrence_count"] == 3
    assert route["projected_route_root_roles"] == [
        "component_registry_root",
        "identity_registry_root",
        "runtime_contract_root",
    ]
    assert body["shared_runtime_root_count"] == 2
    assert {
        (row["route_runtime_role"], row["downstream_runtime_role"])
        for row in body["shared_runtime_roots"]
    } == {
        ("component_registry_root", "component_registry_root"),
        ("identity_registry_root", "identity_registry_root"),
    }

    assert body["type_acceptance_profile_count"] == 85
    assert body["type_acceptance_edge_count"] == 677
    assert body["profile_callback_binding_count"] == 170
    assert downstream["qualification_profile_count"] == 83
    assert downstream["origin_support_profile_count"] == 85
    assert downstream["runtime_component_occurrence_count"] == 391
    assert not any(
        "matrix" in schema.lower()
        for schema in body["type_acceptance_profile_graph"][
            "reachable_artifact_schemas"])

    stages = body["adapter_acceptance_stages"]
    assert [row["stage"] for row in stages] == [
        "route-membership-and-assurance",
        "pair-and-partition-assurance-qualification",
        "selected-proposal-origin-support",
    ]
    assert body["adapter_acceptance_stage_count"] == len(stages) == 3
    assert all(
        row["forbidden_imports_present"] == [] and
        row["static_source_and_acceptance_call_binding_complete"] is True
        for row in stages)
    assert stages[0]["fixed_runtime_module"] == (
        "scalar_a1_release_runtime_contract")
    assert stages[1]["fixed_runtime_module"] == (
        "solver_verifier_category_v2_release_qualification_direct_runtime")
    assert stages[2]["fixed_runtime_module"] == stages[1][
        "fixed_runtime_module"]

    terminal = body["terminal_instance_observation"]
    assert terminal["artifact_count"] == 1015
    assert terminal["typed_occurrence_count"] == 6639
    assert terminal["selected_acceptance_edge_count"] == 179
    assert terminal["selected_acceptance_dependent_artifact_count"] == 22
    assert terminal["selected_acceptance_dependency_artifact_count"] == 77
    assert terminal["selected_acceptance_edge_count_by_stage"] == {
        "route-membership-and-assurance": 94,
        "pair-and-partition-assurance-qualification": 25,
        "selected-proposal-origin-support": 60,
    }
    assert terminal["route_manifest_count"] == 4
    assert terminal["f_role_inventory_occurrence_count"] == 2
    assert terminal["r_role_inventory_occurrence_count"] == 2
    assert terminal["route_role_artifact_occurrence_count"] == 62
    assert terminal[
        "route_labels_rederived_from_persisted_artifact_bytes"] is False
    assert terminal["persisted_artifact_payload_bytes_complete"] is False
    assert not any(
        "matrix" in row["dependent_artifact"]["artifact_schema"].lower()
        for row in terminal["selected_acceptance_edges"])

    denials = body["negative_authority_boundary_inventory"]
    assert len(denials) == 12
    assert sum(
        row["candidate_rejection_mechanism_bound"] is True
        for row in denials) == 10
    assert all(
        row["persisted_fresh_replay_receipt_bound"] is False
        for row in denials)
    assert {
        row["denial_class"] for row in denials
        if row["candidate_rejection_mechanism_bound"] is False
    } == {
        "post-import-monkeypatch-or-hostile-process-substitution",
        "portable-package-byte-or-trust-substitution",
    }
    assert set(body["open_negative_authority_boundaries"]) == {
        row["denial_class"] for row in denials}
    assert body["negative_authority_boundary_replay_complete"] is False
    assert body["authority_acceptance_graph_established"] is False
    assert body[
        "independent_authority_graph_reconstruction_complete"] is False
    for field in AUDIT._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    persisted_text = canonical.decode("utf-8")
    assert AUDIT.REPO not in persisted_text
    assert "/Users/" not in persisted_text
    assert "file://" not in persisted_text
    assert all(
        not os.path.isabs(row["logical_path"])
        for row in body["denial_control_sources"])

    _rejects(
        lambda: _load_raw(canonical + b"\n\n"),
        "noncanonical transport bytes")
    _rejects(
        lambda: _load_raw(b'{"schema":1,"schema":2}'),
        "duplicate exact-JSON keys")

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _rejects(
        lambda: AUDIT.validate_document(changed),
        "scientific authority")
    changed = copy.deepcopy(document)
    changed["body"]["profile_type_edges_are_instance_edges"] = True
    _rejects(
        lambda: AUDIT.validate_document(changed),
        "profile type edges promoted to instance edges")
    changed = copy.deepcopy(document)
    changed["body"]["negative_authority_boundary_replay_complete"] = True
    _rejects(
        lambda: AUDIT.validate_document(changed),
        "incomplete negative replay promoted to complete")
    changed = copy.deepcopy(document)
    changed["body"]["terminal_instance_observation"][
        "selected_acceptance_edges"].pop()
    changed["body"]["terminal_instance_observation"][
        "selected_acceptance_edge_count"] -= 1
    _rejects(
        lambda: AUDIT.validate_document(changed),
        "missing observed acceptance edge")
    _rejects(
        lambda: AUDIT.load_audit(require_released=True),
        "candidate acquired released authority")

    print(
        "scalar_a1_release_authority_acceptance_audit_v2_test: exact d065 "
        "ten-root and direct downstream three-root surfaces, two reused "
        "roots, 85 profiles/677 type edges/170 callback slots, three fixed "
        "adapter boundaries, 391 Runtime-component occurrences, 179 exact "
        "observed acceptance edges across 22 consumers, four 15/16-role "
        "route manifests, twelve explicit denial obligations, portable "
        "persisted text, and every no-authority boundary passed; negative "
        "receipts and independent graph reconstruction remain false")


if __name__ == "__main__":
    main()
