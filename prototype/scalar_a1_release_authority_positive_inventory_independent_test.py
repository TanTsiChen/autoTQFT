"""Adversarial controls for the independent positive-authority replay."""

import copy
import hashlib
import json
import os

import jsonschema

import scalar_a1_release_authority_positive_inventory_independent as REPLAY


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
AUDIT = os.path.join(
    HERE, "scalar_a1_release_authority_acceptance_audit_v2_candidate.json")
RECEIPT = os.path.join(
    HERE,
    "scalar_a1_release_authority_positive_independent_replay_v1_candidate."
    "json")
RECEIPT_SCHEMA = os.path.join(
    HERE, "schemas",
    "scalar_a1_release_authority_positive_independent_replay_v1_candidate."
    "schema.json")
RECEIPT_ID = (
    "scalar-a1-release-authority-positive-independent-replay-sha256-"
    "73a126756cd08df8470dd832064ed0d803d7fe241377dc8a8c84687e9fe7350d")


def _canonical(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _remint(document):
    document["audit_id"] = REPLAY.AUDIT_PREFIX + hashlib.sha256(_canonical([
        REPLAY.AUDIT_TAG, document["body"]])).hexdigest()
    return _canonical(document)


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("independent positive-authority replay accepted " + label)


def main():
    raw = open(AUDIT, "rb").read()
    result = REPLAY.replay(raw, repo=REPO)
    assert result["route_runtime_root_count"] == 10
    assert result["downstream_runtime_root_count"] == 3
    assert result["downstream_runtime_component_occurrence_count"] == 391
    assert result["shared_runtime_root_count"] == 2
    assert result["profile_count"] == 85
    assert result["profile_type_edge_count"] == 677
    assert result["callback_count"] == 170
    assert result["adapter_stage_count"] == 3
    assert result["terminal_artifact_count"] == 1015
    assert result["terminal_typed_occurrence_count"] == 6639
    assert result["selected_acceptance_edge_count"] == 179
    assert result["selected_acceptance_dependent_artifact_count"] == 22
    assert result["selected_acceptance_dependency_artifact_count"] == 77
    assert result["selected_acceptance_edge_count_by_stage"] == {
        "route-membership-and-assurance": 94,
        "pair-and-partition-assurance-qualification": 25,
        "selected-proposal-origin-support": 60,
    }
    assert result["route_manifest_count"] == 4
    assert result["route_role_artifact_occurrence_count"] == 62
    assert result[
        "positive_authority_inventory_set_equality_established"] is True
    assert result[
        "negative_boundary_inventory_independently_reconstructed"] is False
    assert result["negative_boundary_replay_complete"] is False
    assert result["complete_authority_acceptance_graph"] is False
    assert result["release_authority"] is False

    receipt_raw = open(RECEIPT, "rb").read()
    receipt = json.loads(receipt_raw.decode("utf-8"))
    assert receipt_raw == _canonical(receipt) + b"\n"
    schema = json.load(open(RECEIPT_SCHEMA, encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(receipt, schema)
    assert receipt == REPLAY.build_receipt(raw, repo=REPO)
    assert receipt["receipt_id"] == RECEIPT_ID
    body = receipt["body"]
    assert body[
        "positive_authority_inventory_set_equality_established"] is True
    assert body[
        "terminal_structure_typing_and_selected_edges_independently_"
        "reconstructed"] is True
    assert body["terminal_artifact_payload_bytes_complete"] is False
    assert body[
        "negative_boundary_inventory_independently_reconstructed"] is False
    assert body["negative_boundary_replay_complete"] is False
    assert body["complete_authority_acceptance_graph"] is False
    assert body["artifact_typed_occurrence_closure_complete"] is False
    assert body["release_authority"] is False

    document = json.loads(raw.decode("utf-8"))
    changed = copy.deepcopy(document)
    changed["body"]["route_runtime_acceptance"][
        "capability_root_occurrences"].pop()
    changed["body"]["route_runtime_acceptance"][
        "capability_root_occurrence_count"] -= 1
    _rejects(
        lambda: REPLAY.replay(_remint(changed), repo=REPO),
        "a reminted missing Runtime root")

    changed = copy.deepcopy(document)
    changed["body"]["type_acceptance_profile_graph"][
        "typed_dependency_edges"].pop()
    changed["body"]["type_acceptance_edge_count"] -= 1
    _rejects(
        lambda: REPLAY.replay(_remint(changed), repo=REPO),
        "a reminted missing profile edge")

    changed = copy.deepcopy(document)
    changed["body"]["adapter_acceptance_stages"][0][
        "required_stage_calls"].pop()
    _rejects(
        lambda: REPLAY.replay(_remint(changed), repo=REPO),
        "a reminted weakened adapter boundary")

    changed = copy.deepcopy(document)
    changed["body"]["terminal_instance_observation"][
        "selected_acceptance_edges"].pop()
    changed["body"]["terminal_instance_observation"][
        "selected_acceptance_edge_count"] -= 1
    _rejects(
        lambda: REPLAY.replay(_remint(changed), repo=REPO),
        "a reminted missing selected instance edge")

    changed = copy.deepcopy(document)
    changed["body"]["authority_acceptance_graph_established"] = True
    _rejects(
        lambda: REPLAY.replay(_remint(changed), repo=REPO),
        "a positive inventory promoted to complete authority")
    _rejects(
        lambda: REPLAY.replay(b'{"schema":1,"schema":2}', repo=REPO),
        "duplicate strict-JSON keys")

    print(
        "scalar_a1_release_authority_positive_inventory_independent_test: "
        "ten route and three downstream Runtime roots, 391 Runtime "
        "occurrences, 85 profiles/677 typed edges/170 callback slots, three "
        "adapter stages, the independently typed 1015-artifact/6639-"
        "occurrence terminal DAG, and all 179 selected positive acceptance "
        "edges matched exactly; negative-boundary replay, payload closure, "
        "complete authority, and release remain false")


if __name__ == "__main__":
    main()
