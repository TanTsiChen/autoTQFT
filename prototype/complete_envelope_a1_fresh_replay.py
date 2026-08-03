"""Fresh-process replay of one captured complete-envelope A1 differential."""

import argparse
import hashlib
import os
import stat
import subprocess
import sys

import canonical_identity as CI
import complete_envelope_a1_oracle_capture as CAPTURE


RECEIPT_SCHEMA = "complete-envelope-a1-fresh-replay@v1-candidate"
RECEIPT_NAME = "fresh-replay.json"
PROCESS_MODEL = "new_interpreter_no_parent_capability_or_cache"
_CHILD_TOKEN = object()
_HERE = os.path.dirname(os.path.abspath(__file__))


class A1FreshReplayRejected(RuntimeError):
    """The persisted capture did not replay as the same exact logical bytes."""


def _regular_bytes(path, label):
    try:
        metadata = os.lstat(path)
    except OSError as exc:
        raise A1FreshReplayRejected(label + " is unavailable") from exc
    if not stat.S_ISREG(metadata.st_mode):
        raise A1FreshReplayRejected(label + " is not a regular file")
    return open(path, "rb").read()


def load_summary(capture_directory):
    path = os.path.join(capture_directory, CAPTURE.SUMMARY_NAME)
    raw = _regular_bytes(path, "capture summary")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise A1FreshReplayRejected(
            "capture summary is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise A1FreshReplayRejected("capture summary is not canonical")
    required = {
        "schema", "oracle", "bridge", "runtime", "closure",
        "category_algebra_recomputed_during_bridge",
        "independent_implementation", "independent_evidence",
        "scientific_authority", "category_identity_authority",
        "equivalence_authority", "admission_authority", "writer_authority",
        "product_authority",
    }
    if (
            not isinstance(document, dict) or set(document) != required or
            document.get("schema") != CAPTURE.CAPTURE_SCHEMA or
            document.get("category_algebra_recomputed_during_bridge") is not False or
            any(document.get(field) is not False for field in (
                "independent_implementation", "independent_evidence",
                "scientific_authority", "category_identity_authority",
                "equivalence_authority", "admission_authority",
                "writer_authority", "product_authority")) or
            document.get("bridge", {}).get(
                "exact_stream_roundtrip_complete") is not True or
            document.get("oracle", {}).get("completed_normally") is not True or
            document.get("oracle", {}).get(
                "captured_final_assembly_count") != 1 or
            document.get("oracle", {}).get("exact_bytes_file") !=
                CAPTURE.ORACLE_BYTES_NAME or
            document.get("closure", {}).get("archive_directory") !=
                CAPTURE.ARCHIVE_NAME):
        raise A1FreshReplayRejected(
            "capture summary crossed its exact no-authority contract")
    return document


def compare_exact_stream(value, path, *, expected_byte_count, expected_sha256):
    """Compare every canonical byte to the frozen file, then check accounting."""
    if (
            not isinstance(expected_byte_count, int) or
            isinstance(expected_byte_count, bool) or
            expected_byte_count < 1 or
            not isinstance(expected_sha256, str) or
            len(expected_sha256) != 64):
        raise A1FreshReplayRejected("invalid exact-byte accounting")
    try:
        metadata = os.lstat(path)
    except OSError as exc:
        raise A1FreshReplayRejected("frozen assembly bytes are unavailable") from exc
    if not stat.S_ISREG(metadata.st_mode):
        raise A1FreshReplayRejected(
            "frozen assembly byte source is not a regular file")
    count = 0
    digest = hashlib.sha256()
    with open(path, "rb", buffering=4 * 1024 * 1024) as handle:
        for chunk in CI.iter_canonical_bytes(value):
            expected = handle.read(len(chunk))
            if expected != chunk:
                raise A1FreshReplayRejected(
                    "fresh replay differs from the frozen exact byte stream")
            count += len(chunk)
            digest.update(chunk)
        if handle.read(1):
            raise A1FreshReplayRejected(
                "frozen exact byte stream has unconsumed trailing bytes")
    if (
            count != expected_byte_count or
            digest.hexdigest() != expected_sha256 or
            metadata.st_size != expected_byte_count):
        raise A1FreshReplayRejected(
            "fresh replay exact-byte accounting changed")
    return count, digest.hexdigest()


def _publish_receipt(path, receipt):
    raw = CI.canonical_bytes(receipt)
    if os.path.lexists(path):
        existing = _regular_bytes(path, "existing fresh-replay receipt")
        if existing != raw:
            raise A1FreshReplayRejected(
                "existing fresh-replay receipt has unequal exact bytes")
        return "IDEMPOTENT"
    CAPTURE._publish_stream(path, (raw,))
    return "PUBLISHED"


def validate_replay_receipt(receipt, summary):
    """Validate the exact replay claim against the parent-visible capture."""
    required = {
        "schema", "capture_manifest_id", "logical_root",
        "runtime_contract", "assembly_schema", "assembly_id",
        "exact_byte_count", "exact_sha256", "process_model",
        "fresh_process", "parent_process_capability_consumed",
        "parent_process_cache_consumed", "complete_exact_byte_stream_compared",
        "category_algebra_recomputed", "independent_implementation",
        "independent_evidence", "scientific_authority",
        "admission_authority", "writer_authority", "product_authority",
    }
    if not isinstance(receipt, dict) or set(receipt) != required:
        raise A1FreshReplayRejected(
            "fresh-replay receipt changed its exact field universe")
    if not isinstance(summary, dict):
        raise A1FreshReplayRejected("fresh-replay summary is not a document")
    oracle = summary.get("oracle", {})
    if (
            receipt.get("schema") != RECEIPT_SCHEMA or
            receipt.get("capture_manifest_id") !=
                summary.get("closure", {}).get("manifest_id") or
            receipt.get("logical_root") !=
                summary.get("bridge", {}).get("logical_root") or
            receipt.get("runtime_contract") !=
                summary.get("runtime", {}).get("runtime_contract") or
            receipt.get("assembly_schema") != oracle.get("assembly_schema") or
            receipt.get("assembly_id") != oracle.get("assembly_id") or
            receipt.get("exact_byte_count") != oracle.get("exact_byte_count") or
            receipt.get("exact_sha256") != oracle.get("exact_sha256") or
            receipt.get("process_model") != PROCESS_MODEL or
            receipt.get("fresh_process") is not True or
            receipt.get("complete_exact_byte_stream_compared") is not True or
            any(receipt.get(field) is not False for field in (
                "parent_process_capability_consumed",
                "parent_process_cache_consumed", "category_algebra_recomputed",
                "independent_implementation", "independent_evidence",
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise A1FreshReplayRejected(
            "fresh-replay receipt crossed its exact process or authority boundary")
    CI.canonical_bytes(receipt)
    return receipt


def _replay_capture_in_child(
        capture_directory, *, _token=None, _return_assembly=False):
    """Replay inside the subprocess entrypoint; never call as a public API."""
    if _token is not _CHILD_TOKEN:
        raise A1FreshReplayRejected(
            "capture replay requires the fresh-interpreter child entrypoint")
    import closed_artifact_archive as ARCHIVE
    import complete_envelope_cr1_bridge as BRIDGE
    import solver_verifier_cr1_runtime_adapter as RUNTIME_ADAPTER

    capture_directory = os.path.abspath(os.fspath(capture_directory))
    if not os.path.isdir(capture_directory) or os.path.islink(capture_directory):
        raise A1FreshReplayRejected(
            "capture path is not an existing real directory")
    CAPTURE.verify_frozen_sources()
    summary = load_summary(capture_directory)
    context = RUNTIME_ADAPTER._bound_context()
    if (
            summary["runtime"]["runtime_contract"] !=
                context["runtime_reference"] or
            summary["runtime"]["profile_registry_id"] !=
                context["profile_registry"].document["registry_id"] or
            summary["runtime"]["component_binding"] !=
                context["component_binding"]):
        raise A1FreshReplayRejected(
            "fresh process resolved a different Runtime/component binding")

    archive_session = ARCHIVE.open_archive_session(context["profile_registry"])
    resolved = archive_session.load(
        os.path.join(capture_directory, CAPTURE.ARCHIVE_NAME),
        summary["closure"]["manifest_id"])
    if (
            list(resolved.root_ids) != summary["closure"]["roots"] or
            len(resolved.artifact_ids) != summary["closure"]["artifact_count"]):
        raise A1FreshReplayRejected(
            "fresh physical closure differs from its capture summary")

    with CAPTURE.closure_only_algebra_controls():
        assembly = BRIDGE.unpack_root_document(
            resolved, summary["bridge"]["logical_root"])
        oracle = summary["oracle"]
        compare_exact_stream(
            assembly,
            os.path.join(capture_directory, oracle["exact_bytes_file"]),
            expected_byte_count=oracle["exact_byte_count"],
            expected_sha256=oracle["exact_sha256"])
    if (
            assembly.get("schema") != oracle["assembly_schema"] or
            assembly.get("canonical_identity", {}).get("id") !=
                oracle["assembly_id"]):
        raise A1FreshReplayRejected(
            "fresh reconstructed assembly changed its exact identity")

    receipt = {
        "schema": RECEIPT_SCHEMA,
        "capture_manifest_id": resolved.manifest_id,
        "logical_root": summary["bridge"]["logical_root"],
        "runtime_contract": summary["runtime"]["runtime_contract"],
        "assembly_schema": oracle["assembly_schema"],
        "assembly_id": oracle["assembly_id"],
        "exact_byte_count": oracle["exact_byte_count"],
        "exact_sha256": oracle["exact_sha256"],
        "process_model": PROCESS_MODEL,
        "fresh_process": True,
        "parent_process_capability_consumed": False,
        "parent_process_cache_consumed": False,
        "complete_exact_byte_stream_compared": True,
        "category_algebra_recomputed": False,
        "independent_implementation": False,
        "independent_evidence": False,
        "scientific_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    validate_replay_receipt(receipt, summary)
    if _return_assembly:
        return receipt, assembly
    return receipt


def replay_capture(capture_directory, *, publish_receipt=True):
    """Spawn a new interpreter, replay there, and validate in the parent."""
    capture_directory = os.path.abspath(os.fspath(capture_directory))
    summary = load_summary(capture_directory)
    environment = dict(os.environ)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    completed = subprocess.run(
        [sys.executable, "-B", os.path.abspath(__file__), "--child",
         capture_directory],
        cwd=_HERE,
        env=environment,
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        detail = completed.stderr.decode(
            "utf-8", errors="replace").strip()
        raise A1FreshReplayRejected(
            "fresh-interpreter A1 replay failed" +
            ((": " + detail) if detail else ""))
    if not completed.stdout.endswith(b"\n"):
        raise A1FreshReplayRejected(
            "fresh-interpreter A1 replay did not emit one canonical record")
    raw = completed.stdout[:-1]
    try:
        receipt = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise A1FreshReplayRejected(
            "fresh-interpreter A1 replay output is not exact JSON") from exc
    if CI.canonical_bytes(receipt) != raw:
        raise A1FreshReplayRejected(
            "fresh-interpreter A1 replay output is not canonical")
    validate_replay_receipt(receipt, summary)
    publication = "NOT_REQUESTED"
    if publish_receipt:
        publication = _publish_receipt(
            os.path.join(capture_directory, RECEIPT_NAME), receipt)
    return receipt, publication


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="freshly replay one complete-envelope A1 capture")
    parser.add_argument("capture_directory")
    parser.add_argument(
        "--no-publish-receipt", action="store_true",
        help="validate without publishing the coarse replay receipt")
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    arguments = parser.parse_args(argv)
    if arguments.child:
        receipt = _replay_capture_in_child(
            arguments.capture_directory, _token=_CHILD_TOKEN)
        sys.stdout.buffer.write(CI.canonical_bytes(receipt) + b"\n")
        return
    receipt, publication = replay_capture(
        arguments.capture_directory,
        publish_receipt=not arguments.no_publish_receipt)
    print(
        "complete_envelope_a1_fresh_replay: physical closure reload and full "
        "exact-byte stream comparison PASS; independent evidence remains false; "
        + publication + " " + receipt["capture_manifest_id"])


if __name__ == "__main__":
    main()
