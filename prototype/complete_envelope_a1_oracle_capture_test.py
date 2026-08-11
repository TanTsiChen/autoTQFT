"""Cheap controls for the long A1 oracle's non-invasive capture harness."""

import os
import tempfile

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import complete_envelope_cr1_bridge as BRIDGE
import complete_envelope_a1_oracle_capture as CAPTURE


# The historical capture driver remains bound to the exact 2026-08-02 source
# generation in CAPTURE.FROZEN_SOURCE_SHA256.  The current checkout has since
# advanced nine reviewed successor files.  That evolution must not silently
# remint the historical oracle, but it also must not make generic capture
# controls unusable forever.  This map is therefore only a gate over the
# reviewed *current* source generation; CAPTURE.run_capture continues to call
# CAPTURE.verify_frozen_sources and must reject these successor bytes.
_REVIEWED_SUCCESSOR_SOURCE_SHA256 = {
    "prototype/atlas_support_admission_v2_test.py": (
        "31a08245beb28d1aaa9205a8354b10ef23e3288bcf771b9a989d93c90153c82e"),
    "prototype/atlas_runtime_contract_v1.py": (
        "67d87899290ccb9126d169b04b01a343df24469c476dea42364d59732ede55ea"),
    "prototype/atlas_runtime_contract_v1_candidate.json": (
        "7e011b5ea866572c7c75edea228727fe04a81c3f88265721a1178b27c768364c"),
    "prototype/atlas_validator_component_effective_v13.py": (
        "a8aae8ace6261cc41c3ceb45d480bf6d10376ff5a48ccaa32e07e73277e026ce"),
    "prototype/atlas_validator_component_effective_v13_candidate.json": (
        "c9055dc54fa81e4ad1615bf3ae8a29e99f4280bdc5182de82634782676385d1b"),
    "prototype/atlas_successor_admission_v1.py": (
        "9e078b22ecf74538004d4372d09d5a4f8863c114bb46662e14b5f3ae9b92061b"),
    "prototype/atlas_successor_admission_v2.py": (
        "7629e5ba95094a27fe0071cb8a9466cd811e2282ef97a1b68fec37f4e049b12a"),
    "prototype/atlas_successor_admission_v3.py": (
        "2766ccd13f609cc4da3ed4d4856eaf39517751080f9770893a4e45d4d78796cd"),
    "prototype/atlas_validation_session.py": (
        "97859d5cb1d016d3d2703c102ba4e2a7025342f9b10bea3a6ddb7ececba13d18"),
}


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


def _source_bytes(relative):
    path = os.path.join(CAPTURE._REPO, relative)
    with open(path, "rb") as handle:
        return handle.read()


def _validate_source_generation_boundary():
    observed = {
        relative: CAPTURE._sha256(_source_bytes(relative))
        for relative in CAPTURE.FROZEN_SOURCE_SHA256
    }
    historical_mismatches = {
        relative: digest
        for relative, digest in observed.items()
        if digest != CAPTURE.FROZEN_SOURCE_SHA256[relative]
    }
    if not historical_mismatches:
        assert CAPTURE.verify_frozen_sources() == observed
        return "historical source generation active"

    # Exact-set equality matters: an additional changed frozen source is an
    # unreviewed oracle-boundary change, even if all known successor files are
    # still present.
    assert historical_mismatches == _REVIEWED_SUCCESSOR_SOURCE_SHA256
    rejects(
        CAPTURE.verify_frozen_sources,
        "reviewed successor bytes as the historical source generation")
    return "reviewed successor generation; historical driver inactive"


def main():
    source_generation = _validate_source_generation_boundary()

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
        "complete_envelope_a1_oracle_capture_test: " + source_generation +
        ", exact historical/successor source boundary, exactly-one "
        "non-invasive assembly observation, method restoration, buffered "
        "no-overwrite publication, and synthetic exact bridge capture passed")


if __name__ == "__main__":
    main()
