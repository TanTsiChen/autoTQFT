"""Run and capture the unchanged complete-envelope A1 oracle once.

The frozen oracle source is never edited.  Its one final assembly is observed
at the existing ``ValidationSession.mint_assembly`` return boundary, after
which the original test continues and must pass normally.  Only after the
oracle returns does this module construct the differential CR-1 graph and
publish one coarse exact-byte capture.  No inner-loop persistence, operational
timeout, or scientific authority is introduced.
"""

import argparse
from contextlib import contextmanager
import hashlib
import os
import tempfile


CAPTURE_SCHEMA = "complete-envelope-a1-oracle-capture@v1-candidate"
ROOT_PROFILE = "legacy-successor-a1-level-1-assembly@v1"
SUMMARY_NAME = "capture.json"
ORACLE_BYTES_NAME = "legacy-assembly.exact.json"
ARCHIVE_NAME = "archive"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)

# Physical file hashes from the frozen-oracle report.  They cover complete
# serialized file bytes, including a final newline where present.
FROZEN_SOURCE_SHA256 = {
    "prototype/atlas_support_admission_v2_test.py": (
        "626f615eed24ea60ad417f587f1764808e6ec91f1eedeb74e5564e20e8ae601d"),
    "prototype/atlas_runtime_contract_v1.py": (
        "c1676a12aa3a6bf37f59ea512d6a05251fa9982741ef72ddd725e67317dc7ca8"),
    "prototype/atlas_runtime_contract_v1_candidate.json": (
        "f1e32a8adda2100b056502717f3aa6b6df7643d7b9f1a43eed8635314b07bee2"),
    "prototype/schemas/atlas_runtime_contract_v1_candidate.schema.json": (
        "fe04dcbc76d825e5136d5be4ff642ad8efb6737fd61dca598a09e0eb9e782df9"),
    "prototype/atlas_validator_component_effective_v13.py": (
        "2005162d9ab749edf8620f14c40443285163f4abfd21477f49dd0ebd41530de2"),
    "prototype/atlas_validator_component_effective_v13_candidate.json": (
        "bce83783bcdfb65be153fa7fb421aed6ffcb80a6fb4cfaa87cadb35f41f32faf"),
    "prototype/schemas/atlas_validator_component_effective_v13_candidate.schema.json": (
        "0fa80808e081be414de1ae9541468833345297ee4fee5062a9c0cf9c947b1806"
    ),
    "prototype/atlas_claim_bundle.py": (
        "881a4f97d23354555012299f23a8403dff3b41f9c2e25cc5776904818c34dabb"),
    "prototype/atlas_fr_context_subject.py": (
        "6de85cf2d21a1ef27541bbf457923937225375385f7f9ec980ec0d961128900c"),
    "prototype/atlas_fr_context_subject_test.py": (
        "fab8ea6881cf11d29855770be283b268ec8b51222bb660e46a24d1ac59e6f66a"),
    "prototype/atlas_record_engine.py": (
        "dd16fc6153c09646201e503d384b85d38d91fbf41a9c2f25b9bd4b78bfbeb484"),
    "prototype/atlas_successor_admission_v1.py": (
        "6839a77a4f81708421e2c1af1eed6d00abbc0b082675c3a0d45082cf26cbe6bc"),
    "prototype/atlas_successor_admission_v2.py": (
        "d51417fce9dbe52c034df45518851d6fd6d0a08e6f66dab49d7bdc29dd121c7f"),
    "prototype/atlas_successor_admission_v3.py": (
        "6a4be759ed3e6edc05153f3c957e95c4190e4a3382922ff45c99291ac4b16b33"),
    "prototype/atlas_successor_assembly_v1.py": (
        "429af95de0c5442ac89277494ab0994efda18b1380c1657ab4c8056b0e94064e"),
    "prototype/atlas_successor_claim_v1.py": (
        "f08aee9b27e6caf4da2f3348e42cbc06e87cc1b837585993273361b40f78a5b5"),
    "prototype/atlas_successor_state_v1.py": (
        "611211244894da52c9a9b63c69d8423344256e30b46a86f8c22222e5f3cf270a"),
    "prototype/atlas_support_record_v1.py": (
        "a16ce1c16d9c329707b1f1eb023114334180bd2575d7f9ca7edb3fc4ee3825cf"),
    "prototype/atlas_support_record_v2.py": (
        "6c3d8d284257197d99b4fe6f2f3f293012f77e0a474b8dfa79c6922b2d1cae65"),
    "prototype/atlas_validation_session.py": (
        "1a22c38da7befc2e2188b6b772c3a13895d480a4fae1ba9f7a3d03da9093e03d"),
    "prototype/canonical_identity.py": (
        "643d20545c96903b1fcf196bf9382e89654f17b71c3a5c55b6f50f81a7fb4100"),
}


class A1OracleCaptureRejected(RuntimeError):
    """The frozen oracle or its exact post-run capture did not close."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_frozen_sources():
    observed = {}
    for relative, expected in FROZEN_SOURCE_SHA256.items():
        path = os.path.join(_REPO, relative)
        try:
            raw = open(path, "rb").read()
        except OSError as exc:
            raise A1OracleCaptureRejected(
                "frozen oracle source is unavailable: " + relative) from exc
        digest = _sha256(raw)
        if digest != expected:
            raise A1OracleCaptureRejected(
                "frozen oracle source bytes changed: " + relative)
        observed[relative] = digest
    return observed


def capture_one_assembly(action, session_class):
    """Observe one existing mint result without changing action semantics."""
    original = session_class.mint_assembly
    captured = []

    def observing(self, state_fold, admission_manifest):
        assembly = original(self, state_fold, admission_manifest)
        if captured:
            raise A1OracleCaptureRejected(
                "frozen oracle minted more than one final assembly")
        captured.append(assembly)
        return assembly

    session_class.mint_assembly = observing
    try:
        result = action()
    finally:
        session_class.mint_assembly = original
    if result is not None:
        raise A1OracleCaptureRejected(
            "frozen oracle unexpectedly changed its return contract")
    if len(captured) != 1:
        raise A1OracleCaptureRejected(
            "frozen oracle did not reach its final assembly boundary")
    return captured[0]


@contextmanager
def closure_only_algebra_controls():
    """Make accidental category algebra after oracle completion fatal."""
    import atlas_fr_context_subject as legacy_context
    import solver_verifier_object_executor as object_executor
    import solver_verifier_proposal_adapters as proposal

    targets = [
        (proposal.A1, "generate_primary"),
        (proposal, "_run_category_driver"),
        (object_executor, "execute_closed_presentation"),
        (legacy_context, "resolve_subject"),
    ]
    originals = [(owner, name, getattr(owner, name)) for owner, name in targets]

    def forbidden(*_args, **_kwargs):
        raise AssertionError(
            "complete-envelope closure-only capture invoked category algebra")

    for owner, name, _value in originals:
        setattr(owner, name, forbidden)
    try:
        yield
    finally:
        for owner, name, value in originals:
            setattr(owner, name, value)


def build_runtime_bound_bridge(assembly):
    """Bind compact old content and the fixed Runtime v2 in one root set."""
    import closed_artifact_closure as closure
    import complete_envelope_cr1_bridge as bridge
    import solver_verifier_cr1_adapter as cr1
    import solver_verifier_cr1_runtime_adapter as runtime_adapter

    with closure_only_algebra_controls():
        graph = bridge.pack_root_document(
            assembly, root_profile=ROOT_PROFILE)
        context = runtime_adapter._bound_context()
        merged = {}
        for reference, raw in graph.assignments:
            cr1._put_assignment(merged, reference, raw)
        for reference, raw in context["runtime_assignments"]:
            cr1._put_assignment(merged, reference, raw)
        assignments = tuple(merged[key] for key in sorted(merged))
        roots = [graph.root_reference, context["runtime_reference"]]
        resolved, _canonical_assignments = closure.build_and_resolve_closure(
            roots, assignments, context["profile_registry"])
        bridge.validate_exact_roundtrip(
            assembly, resolved, graph.root_reference)
    return graph, resolved, context


def _fsync_directory(path):
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _publish_stream(path, chunks):
    """Publish one exact stream with a bounded write buffer and no overwrite."""
    directory = os.path.dirname(path)
    descriptor, staged = tempfile.mkstemp(
        prefix=".complete-envelope-capture-", dir=directory)
    count = 0
    digest = hashlib.sha256()
    buffer = bytearray()
    try:
        with os.fdopen(descriptor, "wb") as handle:
            for chunk in chunks:
                if not isinstance(chunk, bytes):
                    raise A1OracleCaptureRejected(
                        "capture stream emitted a non-byte chunk")
                count += len(chunk)
                digest.update(chunk)
                buffer.extend(chunk)
                if len(buffer) >= 4 * 1024 * 1024:
                    handle.write(buffer)
                    buffer.clear()
            if buffer:
                handle.write(buffer)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(staged, path)
        except FileExistsError as exc:
            raise A1OracleCaptureRejected(
                "capture target already exists and was not overwritten") from exc
        _fsync_directory(directory)
    finally:
        try:
            os.unlink(staged)
        except FileNotFoundError:
            pass
    return count, digest.hexdigest()


def _new_output_directory(path):
    target = os.path.abspath(os.fspath(path))
    parent = os.path.dirname(target)
    if not os.path.isdir(parent) or os.path.islink(parent):
        raise A1OracleCaptureRejected(
            "capture output parent must be an existing real directory")
    try:
        os.mkdir(target)
    except FileExistsError as exc:
        raise A1OracleCaptureRejected(
            "capture output directory must not already exist") from exc
    _fsync_directory(parent)
    return target


def _summary(assembly, graph, resolved, context, archive_result,
             source_hashes, oracle_byte_count, oracle_sha256):
    assembly_identity = assembly["canonical_identity"]
    return {
        "schema": CAPTURE_SCHEMA,
        "oracle": {
            "entrypoint": "prototype/atlas_support_admission_v2_test.py",
            "completed_normally": True,
            "captured_final_assembly_count": 1,
            "frozen_source_sha256": [
                {"path": path, "sha256": source_hashes[path]}
                for path in sorted(source_hashes)
            ],
            "assembly_schema": assembly["schema"],
            "assembly_id": assembly_identity["id"],
            "exact_bytes_file": ORACLE_BYTES_NAME,
            "exact_byte_count": oracle_byte_count,
            "exact_sha256": oracle_sha256,
        },
        "bridge": {
            "root_profile": ROOT_PROFILE,
            "logical_root": graph.root_reference,
            "identity_count": graph.identity_count,
            "identity_occurrence_count": graph.identity_occurrence_count,
            "exact_stream_roundtrip_complete": True,
        },
        "runtime": {
            "runtime_contract": context["runtime_reference"],
            "profile_registry_id": context[
                "profile_registry"].document["registry_id"],
            "component_binding": context["component_binding"],
        },
        "closure": {
            "manifest_id": resolved.manifest_id,
            "roots": list(resolved.root_ids),
            "artifact_count": len(resolved.artifact_ids),
            "archive_directory": ARCHIVE_NAME,
            "archive_result": archive_result,
        },
        "category_algebra_recomputed_during_bridge": False,
        "independent_implementation": False,
        "independent_evidence": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def run_capture(output_directory):
    import atlas_support_admission_v2_test as frozen_oracle
    import atlas_validation_session as legacy_session
    import canonical_identity as canonical_identity
    import closed_artifact_archive as archive
    import complete_envelope_cr1_bridge as bridge

    source_hashes = verify_frozen_sources()
    assembly = capture_one_assembly(
        frozen_oracle.main, legacy_session.ValidationSession)
    # The long oracle is invalid as a frozen comparison if any selected source
    # changed while it was running.
    if verify_frozen_sources() != source_hashes:
        raise A1OracleCaptureRejected(
            "frozen oracle source closure changed during execution")

    graph, resolved, context = build_runtime_bound_bridge(assembly)
    target = _new_output_directory(output_directory)
    archive_directory = os.path.join(target, ARCHIVE_NAME)
    archive_session = archive.open_archive_session(context["profile_registry"])
    archive_result = archive_session.archive(resolved, archive_directory)

    oracle_byte_count, oracle_sha256 = _publish_stream(
        os.path.join(target, ORACLE_BYTES_NAME),
        canonical_identity.iter_canonical_bytes(assembly))
    bridge_root = bridge.loads_logical_root(
        resolved.artifact_bytes(graph.root_reference["artifact_id"]))
    if (
            oracle_byte_count != bridge_root["body"]["expanded_root_byte_count"] or
            oracle_sha256 != bridge_root["body"]["expanded_root_sha256"]):
        raise A1OracleCaptureRejected(
            "published oracle bytes differ from the exact bridge root")

    summary = _summary(
        assembly, graph, resolved, context, archive_result, source_hashes,
        oracle_byte_count, oracle_sha256)
    _publish_stream(
        os.path.join(target, SUMMARY_NAME),
        (canonical_identity.canonical_bytes(summary),))
    _fsync_directory(target)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="capture the unchanged complete-envelope A1 oracle")
    parser.add_argument(
        "--output-directory",
        help="new directory for the coarse exact-byte capture")
    parser.add_argument(
        "--check-frozen-sources", action="store_true",
        help="check frozen source hashes without running the long oracle")
    arguments = parser.parse_args(argv)
    if arguments.check_frozen_sources:
        verify_frozen_sources()
        print("complete_envelope_a1_oracle_capture: frozen sources PASS")
        return
    if not arguments.output_directory:
        parser.error("--output-directory is required for the long capture")
    summary = run_capture(arguments.output_directory)
    print(
        "complete_envelope_a1_oracle_capture: unchanged oracle, exact compact "
        "roundtrip, Runtime-v2 root-set binding, and durable coarse capture "
        "PASS " + summary["closure"]["manifest_id"])


if __name__ == "__main__":
    main()
