"""Adversarial controls for the version-neutral Atlas state fold."""

import atlas_record_state_engine as ENGINE
import canonical_identity as CI
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (ValueError, ENGINE.RecordStateConflict):
        return
    raise AssertionError("invalid common record-state fold accepted: " + label)


def _identity(label):
    return CI.mint_identity(
        "autotqft.test.common-record-state@v1", "TR", {"label": label})


def main():
    root = _identity("root")
    middle = _identity("middle")
    leaf = _identity("leaf")
    records = {row["id"]: row for row in (root, middle, leaf)}
    dependencies = {
        root["id"]: set(),
        middle["id"]: {root["id"]},
        leaf["id"]: {middle["id"]},
    }
    states = {row["id"]: "VALID" for row in (root, middle, leaf)}
    states[root["id"]] = "INVALIDATED"
    folded = ENGINE.fold_effective_validity(
        records, dependencies, states,
        reference_factory=K2.canonical_identity_reference,
        blocker_schema="test-record-state-blocker@v1")
    assert folded[root["id"]]["basis"] == "DIRECT_INVALIDATION"
    assert folded[middle["id"]]["basis"] == "DEPENDENCY_INVALIDATION"
    assert folded[leaf["id"]]["basis"] == "DEPENDENCY_INVALIDATION"
    assert folded[leaf["id"]]["blockers"][0]["record"]["id"] == middle["id"]

    review = dict(states)
    review[root["id"]] = "UNDER_REVIEW"
    reviewed = ENGINE.fold_effective_validity(
        records, dependencies, review,
        reference_factory=K2.canonical_identity_reference,
        blocker_schema="test-record-state-blocker@v1")
    assert reviewed[leaf["id"]]["effective"] == "UNDER_REVIEW"
    assert reviewed[leaf["id"]]["basis"] == "DEPENDENCY_UNDER_REVIEW"

    rejects(
        lambda: ENGINE.fold_effective_validity(
            records, {**dependencies, root["id"]: {leaf["id"]}}, states,
            reference_factory=K2.canonical_identity_reference,
            blocker_schema="test-record-state-blocker@v1"),
        "dependency cycle")
    rejects(
        lambda: ENGINE.fold_effective_validity(
            records, {key: value for key, value in dependencies.items()
                      if key != leaf["id"]}, states,
            reference_factory=K2.canonical_identity_reference,
            blocker_schema="test-record-state-blocker@v1"),
        "missing dependency row")
    rejects(
        lambda: ENGINE.fold_effective_validity(
            records, dependencies,
            {**states, leaf["id"]: "OPERATIONAL_FAILURE"},
            reference_factory=K2.canonical_identity_reference,
            blocker_schema="test-record-state-blocker@v1"),
        "operational failure promoted to scientific validity")

    print(
        "atlas_record_state_engine_test: exact closed dependency coverage, "
        "valid/review/invalid propagation, cycle rejection, typed blockers, "
        "and no operational-to-scientific promotion passed")


if __name__ == "__main__":
    main()
