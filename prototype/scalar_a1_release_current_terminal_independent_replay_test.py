"""Adversarial controls for the current one-receipt independent replay."""

import copy
import os

import canonical_identity as CI
import scalar_a1_release_current_downstream_occurrence_observation \
    as OBSERVATION
import scalar_a1_release_current_terminal_independent_replay as REPLAY


_HERE = os.path.dirname(os.path.abspath(__file__))
ACTUAL_RECEIPT = os.path.join(
    _HERE,
    "scalar_a1_release_current_terminal_independent_replay_v1_candidate.json")


def _candidate():
    body = {
        "activation": "current-scientific-milestone-candidate",
        "authority": REPLAY.AUTHORITY,
        "manifest_id": "closed-artifact-closure-manifest-sha256-" + "0" * 64,
        "profile_registry_id":
            REPLAY.CURRENT_PROFILE_REGISTRY_ID,
        "profile_count": 88,
        "artifact_count": 1015,
        "typed_occurrence_count": 6639,
        "unsupported_profile_count": 0,
        **{field: True for field in REPLAY._TRUE_FIELDS},
        **{field: False for field in REPLAY._FALSE_FIELDS},
    }
    return {
        "schema": REPLAY.SCHEMA,
        "receipt_id": REPLAY._receipt_id(body),
        "body": body,
    }


def _rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError):
        return
    raise AssertionError("invalid current independent replay accepted: " + label)


def _remint(document):
    document["receipt_id"] = REPLAY._receipt_id(document["body"])
    return document


def main():
    document = _candidate()
    facts = {
        "manifest_id": document["body"]["manifest_id"],
        "profile_registry_id": document["body"]["profile_registry_id"],
        "artifact_count": 1015,
        "dependency_occurrence_count": 6639,
    }
    assert REPLAY.validate_receipt(
        copy.deepcopy(document), observation_facts=facts) == document
    raw = CI.canonical_bytes(document)
    assert REPLAY.loads_receipt(raw, observation_facts=facts) == document
    _rejects(
        lambda: REPLAY.loads_receipt(raw + b"\n"),
        "noncanonical transport newline")

    for field in (
            "complete_88_profile_registry_independently_validated",
            "every_archived_artifact_independently_profile_validated",
            "all_typed_occurrences_independently_extracted"):
        changed = copy.deepcopy(document)
        changed["body"][field] = False
        _rejects(
            lambda value=_remint(changed): REPLAY.validate_receipt(value),
            "missing " + field)
    for field in (
            "scientific_authority", "release_authority",
            "fresh_end_to_end_milestone_complete"):
        changed = copy.deepcopy(document)
        changed["body"][field] = True
        _rejects(
            lambda value=_remint(changed): REPLAY.validate_receipt(value),
            "promoted " + field)

    for field, value in (
            ("manifest_id", "not-a-closure-manifest"),
            ("profile_registry_id",
             "closed-artifact-profile-registry-sha256-" + "3" * 64),
            ("profile_count", 87),
            ("unsupported_profile_count", 1),
            ("artifact_count", True),
            ("typed_occurrence_count", 0)):
        changed = copy.deepcopy(document)
        changed["body"][field] = value
        _rejects(
            lambda candidate=_remint(changed):
                REPLAY.validate_receipt(candidate),
            "changed exact surface " + field)

    changed_facts = dict(facts)
    changed_facts["manifest_id"] = (
        "closed-artifact-closure-manifest-sha256-" + "2" * 64)
    _rejects(
        lambda: REPLAY.validate_receipt(
            copy.deepcopy(document), observation_facts=changed_facts),
        "crossed observation manifest")

    observation, _observation_raw = OBSERVATION.load_observation()
    current_facts = OBSERVATION.validate_observation(observation)
    with open(ACTUAL_RECEIPT, "rb") as handle:
        actual_raw = handle.read()
    actual = REPLAY.loads_receipt(
        actual_raw, observation_facts=current_facts)
    assert actual["body"]["manifest_id"] == observation["manifest_id"]
    assert actual["body"]["profile_registry_id"] == (
        observation["body"]["profile_registry"]["artifact_id"])
    assert actual["body"]["artifact_count"] == len(
        observation["body"]["artifact_index"])
    assert actual["body"]["typed_occurrence_count"] == len(
        observation["body"]["dependency_occurrences"])
    assert CI.canonical_bytes(actual) == actual_raw
    print(
        "scalar_a1_release_current_terminal_independent_replay_test: "
        "the actual current 88-profile receipt "
        "is exactly bound to the current observation; synthetic mutation, "
        "canonical transport, and no-authority controls passed")


if __name__ == "__main__":
    main()
