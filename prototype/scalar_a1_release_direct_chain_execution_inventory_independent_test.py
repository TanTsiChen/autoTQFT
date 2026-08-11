"""Adversarial controls for the stdlib-only direct-chain replay."""

import copy
import hashlib
import json
import os

import jsonschema

import scalar_a1_release_direct_chain_execution_inventory_independent as REPLAY


INVENTORY = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "scalar_a1_release_direct_chain_execution_inventory_v1_candidate.json")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECEIPT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "scalar_a1_release_direct_chain_execution_independent_replay_v1_"
    "candidate.json")
RECEIPT_SCHEMA = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "schemas",
    "scalar_a1_release_direct_chain_execution_independent_replay_v1_"
    "candidate.schema.json")
RECEIPT_ID = (
    "scalar-a1-release-direct-chain-execution-independent-replay-sha256-"
    "4c4d0b2ba415037df6963366c9ed19d438fb4fd923de9e145e063f43e777364c")


def _canonical(value):
    return json.dumps(
        value, ensure_ascii=True, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _remint(document):
    document["inventory_id"] = REPLAY.PREFIX + hashlib.sha256(_canonical([
        REPLAY.TAG, document["body"]])).hexdigest()
    return _canonical(document)


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("independent direct-chain replay accepted " + label)


def main():
    raw = open(INVENTORY, "rb").read()
    result = REPLAY.replay(raw, repo=REPO)
    assert result["selected_entrypoint_count"] == 3
    assert result["static_module_count"] == 132
    assert result["expanded_module_count"] == 138
    assert result["registered_repository_file_count"] == 303
    assert result["mechanical_existing_path_count"] == 300
    assert result["repository_mechanical_union_file_count"] == 389
    assert result["supplemental_file_count"] == 37
    assert result[
        "static_registered_repository_set_equality_established"] is True
    assert result[
        "positive_call_diagnostic_independently_reconstructed"] is False
    assert result["execution_influence_graph_complete"] is False
    assert result["exact_source_byte_closure_complete"] is False
    assert result["release_authority"] is False

    receipt_raw = open(RECEIPT, "rb").read()
    receipt = json.loads(receipt_raw.decode("utf-8"))
    assert receipt_raw == _canonical(receipt) + b"\n"
    schema = json.load(open(RECEIPT_SCHEMA, encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(receipt, schema)
    assert receipt == REPLAY.build_receipt(raw, repo=REPO)
    assert receipt["receipt_id"] == RECEIPT_ID
    assert receipt["body"][
        "static_registered_repository_set_equality_established"] is True
    assert receipt["body"][
        "complete_execution_inventory_independently_reconstructed"] is False

    document = json.loads(raw.decode("utf-8"))
    changed = copy.deepcopy(document)
    changed["body"]["static_import_projection"]["module_set"][
        "sha256"] = "0" * 64
    _rejects(
        lambda: REPLAY.replay(_remint(changed), repo=REPO),
        "a reminted false static-module commitment")
    changed = copy.deepcopy(document)
    changed["body"]["selected_entrypoints"][0]["callable"] = (
        "substituted_entrypoint")
    _rejects(
        lambda: REPLAY.replay(_remint(changed), repo=REPO),
        "a reminted entrypoint substitution")
    changed = copy.deepcopy(document)
    changed["body"]["repository_mechanical_union"][
        "supplemental_files"].pop()
    _rejects(
        lambda: REPLAY.replay(_remint(changed), repo=REPO),
        "a reminted missing supplemental source")
    _rejects(
        lambda: REPLAY.replay(b'{"schema":1,"schema":2}', repo=REPO),
        "duplicate exact-JSON keys")

    print(
        "scalar_a1_release_direct_chain_execution_inventory_independent_test: "
        "semantic-seed entrypoints, 132 static and 138 registered modules, "
        "303 registered files, 300 path references, and the exact 389-file "
        "mechanical safety union independently matched; call diagnostics and "
        "all execution/source/release closure remain false")


if __name__ == "__main__":
    main()
