#!/usr/bin/env python3
"""Focused graph controls for the shared resolved-subclosure projection."""

import copy

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import closed_artifact_closure_test as FIXTURE
import solver_verifier_resolved_artifact_subclosure as SUBCLOSURE


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("resolved subclosure accepted " + label)


def main():
    fixture = FIXTURE._fixture({})
    resolved = CLOSURE.resolve_closure(
        fixture["manifest_raw"], fixture["assignments"], fixture["registry"])
    root_a = SUBCLOSURE.reachable_artifact_assignments(
        resolved, (fixture["root_a"],))
    assert {
        reference["artifact_id"] for reference, _raw in root_a
    } == {
        fixture["root_a"]["artifact_id"],
        fixture["child"]["artifact_id"],
        fixture["proof_left"]["artifact_id"],
    }
    root_b = SUBCLOSURE.reachable_artifact_assignments(
        resolved, (fixture["root_b"],))
    assert {
        reference["artifact_id"] for reference, _raw in root_b
    } == {
        fixture["root_b"]["artifact_id"],
        fixture["child"]["artifact_id"],
        fixture["proof_left"]["artifact_id"],
        fixture["proof_right"]["artifact_id"],
    }
    both = SUBCLOSURE.reachable_artifact_assignments(
        resolved, fixture["roots"])
    assert len(both) == 5
    assert tuple(reference["artifact_id"] for reference, _raw in both) == (
        tuple(sorted(reference["artifact_id"]
                     for reference, _raw in both)))
    assert fixture["registry"].reference["artifact_id"] not in {
        reference["artifact_id"] for reference, _raw in both}
    assert all(
        resolved.artifact_bytes(reference["artifact_id"]) == raw
        for reference, raw in both)
    rejects(
        lambda: SUBCLOSURE.reachable_artifact_assignments(
            resolved, (fixture["root_a"], fixture["root_a"])),
        "a repeated root")
    rejects(
        lambda: SUBCLOSURE.reachable_artifact_assignments(
            object(), (fixture["root_a"],)),
        "a caller-selected closure")
    changed = copy.deepcopy(fixture["root_a"])
    changed["artifact_id"] = "changed-root"
    rejects(
        lambda: SUBCLOSURE.reachable_artifact_assignments(
            resolved, (changed,)),
        "a changed root")

    original = CLOSURE.ResolvedArtifactClosure.artifact_bytes
    entered = []

    def forged(*_args, **_keywords):
        entered.append(True)
        return b"forged"

    CLOSURE.ResolvedArtifactClosure.artifact_bytes = forged
    try:
        rejects(
            lambda: SUBCLOSURE.reachable_artifact_assignments(
                resolved, (fixture["root_a"],)),
            "a replaced resolved-closure callpoint")
        assert entered == []
    finally:
        CLOSURE.ResolvedArtifactClosure.artifact_bytes = original

    assert CI.canonical_bytes(resolved.manifest) == fixture["manifest_raw"]
    print(
        "solver_verifier_resolved_artifact_subclosure_test: PASS; one "
        "validated multi-root closure yielded exact, canonical, registry-free "
        "root dependency subgraphs with no document or authority mint")


if __name__ == "__main__":
    main()
