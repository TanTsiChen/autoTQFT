"""Cheap controls for the long A1 oracle's non-invasive capture harness."""

import os
import tempfile

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import complete_envelope_cr1_bridge as BRIDGE
import complete_envelope_a1_oracle_capture as CAPTURE


class FakeSession:
    def mint_assembly(self, state_fold, admission_manifest):
        return {
            "schema": "fake-assembly@v1",
            "state": state_fold,
            "manifest": admission_manifest,
        }


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("A1 oracle capture harness accepted " + label)


def main():
    observed = CAPTURE.verify_frozen_sources()
    assert observed == CAPTURE.FROZEN_SOURCE_SHA256

    original_method = FakeSession.mint_assembly

    def one_action():
        session = FakeSession()
        assert session.mint_assembly("state", "manifest")["schema"] == (
            "fake-assembly@v1")

    assembly = CAPTURE.capture_one_assembly(one_action, FakeSession)
    assert assembly == {
        "schema": "fake-assembly@v1",
        "state": "state",
        "manifest": "manifest",
    }
    assert FakeSession.mint_assembly is original_method

    rejects(
        lambda: CAPTURE.capture_one_assembly(lambda: None, FakeSession),
        "an action that never minted an assembly")

    def two_actions():
        session = FakeSession()
        session.mint_assembly("state-1", "manifest-1")
        session.mint_assembly("state-2", "manifest-2")

    rejects(
        lambda: CAPTURE.capture_one_assembly(two_actions, FakeSession),
        "an action that minted two final assemblies")
    assert FakeSession.mint_assembly is original_method

    with tempfile.TemporaryDirectory() as directory:
        target = os.path.join(directory, "exact.bin")
        chunks = (b"a" * 3, b"b" * (4 * 1024 * 1024), b"c")
        count, digest = CAPTURE._publish_stream(target, chunks)
        raw = open(target, "rb").read()
        assert raw == b"a" * 3 + b"b" * (4 * 1024 * 1024) + b"c"
        assert count == len(raw)
        assert digest == CAPTURE._sha256(raw)
        rejects(
            lambda: CAPTURE._publish_stream(target, (b"different",)),
            "an overwrite of an existing coarse result")

    identity = CI.mint_identity(
        "autotqft.test.capture@v1", "TC", {"value": 1})
    small = {
        "schema": "synthetic-capture-root@v1",
        "canonical_identity": identity,
    }
    graph = BRIDGE.pack_root_document(
        small, root_profile="synthetic-capture@v1")
    registry = CLOSURE.compile_candidate_profile_registry(
        BRIDGE.artifact_profiles())
    resolved, _assignments = CLOSURE.build_and_resolve_closure(
        [graph.root_reference], graph.assignments, registry)
    BRIDGE.validate_exact_roundtrip(
        small, resolved, graph.root_reference)

    print(
        "complete_envelope_a1_oracle_capture_test: frozen hashes, exactly-one "
        "non-invasive assembly observation, method restoration, buffered "
        "no-overwrite publication, and synthetic exact bridge capture passed")


if __name__ == "__main__":
    main()
