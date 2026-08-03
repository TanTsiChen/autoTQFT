"""Cheap stream and summary controls for the fresh-process A1 replay."""

import copy
import os
import tempfile

import canonical_identity as CI
import complete_envelope_a1_fresh_replay as FRESH
import complete_envelope_a1_oracle_capture as CAPTURE


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("fresh A1 replay accepted " + label)


def _summary():
    false_flags = {
        "independent_implementation": False,
        "independent_evidence": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return {
        "schema": CAPTURE.CAPTURE_SCHEMA,
        "oracle": {
            "exact_bytes_file": CAPTURE.ORACLE_BYTES_NAME,
            "completed_normally": True,
            "captured_final_assembly_count": 1,
            "assembly_schema": "synthetic-assembly@v1",
            "assembly_id": "synthetic-assembly-id",
            "exact_byte_count": 17,
            "exact_sha256": "a" * 64,
        },
        "bridge": {
            "exact_stream_roundtrip_complete": True,
            "logical_root": {
                "artifact_id": "synthetic-logical-root",
                "artifact_schema": "synthetic-root@v1",
                "byte_count": 1,
                "sha256": "b" * 64,
            },
        },
        "runtime": {
            "runtime_contract": {
                "artifact_id": "synthetic-runtime",
                "artifact_schema": "synthetic-runtime@v1",
                "byte_count": 1,
                "sha256": "c" * 64,
            },
        },
        "closure": {
            "archive_directory": CAPTURE.ARCHIVE_NAME,
            "manifest_id": "synthetic-manifest-id",
        },
        "category_algebra_recomputed_during_bridge": False,
        **false_flags,
    }


def main():
    value = {
        "schema": "synthetic-fresh-stream@v1",
        "values": [None, False, True, 1, "exact"],
    }
    raw = CI.canonical_bytes(value)
    with tempfile.TemporaryDirectory() as directory:
        stream_path = os.path.join(directory, "stream.json")
        with open(stream_path, "wb") as handle:
            handle.write(raw)
        FRESH.compare_exact_stream(
            value, stream_path, expected_byte_count=len(raw),
            expected_sha256=FRESH.hashlib.sha256(raw).hexdigest())
        with open(stream_path, "ab") as handle:
            handle.write(b"x")
        rejects(
            lambda: FRESH.compare_exact_stream(
                value, stream_path, expected_byte_count=len(raw),
                expected_sha256=FRESH.hashlib.sha256(raw).hexdigest()),
            "trailing exact bytes")

    with tempfile.TemporaryDirectory() as directory:
        summary_path = os.path.join(directory, CAPTURE.SUMMARY_NAME)
        summary = _summary()
        with open(summary_path, "wb") as handle:
            handle.write(CI.canonical_bytes(summary))
        assert FRESH.load_summary(directory) == summary

        promoted = copy.deepcopy(summary)
        promoted["scientific_authority"] = True
        with open(summary_path, "wb") as handle:
            handle.write(CI.canonical_bytes(promoted))
        rejects(
            lambda: FRESH.load_summary(directory),
            "a capture that self-granted scientific authority")

        with open(summary_path, "wb") as handle:
            handle.write(CI.canonical_bytes(summary) + b"\n")
        rejects(
            lambda: FRESH.load_summary(directory),
            "a noncanonical capture summary")

    with tempfile.TemporaryDirectory() as directory:
        summary = _summary()
        summary_path = os.path.join(directory, CAPTURE.SUMMARY_NAME)
        with open(summary_path, "wb") as handle:
            handle.write(CI.canonical_bytes(summary))
        receipt = {
            "schema": FRESH.RECEIPT_SCHEMA,
            "capture_manifest_id": summary["closure"]["manifest_id"],
            "logical_root": summary["bridge"]["logical_root"],
            "runtime_contract": summary["runtime"]["runtime_contract"],
            "assembly_schema": summary["oracle"]["assembly_schema"],
            "assembly_id": summary["oracle"]["assembly_id"],
            "exact_byte_count": summary["oracle"]["exact_byte_count"],
            "exact_sha256": summary["oracle"]["exact_sha256"],
            "process_model": FRESH.PROCESS_MODEL,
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
        FRESH.validate_replay_receipt(receipt, summary)
        invocations = []
        original_run = FRESH.subprocess.run

        def fake_run(command, **kwargs):
            invocations.append((command, kwargs))
            return FRESH.subprocess.CompletedProcess(
                command, 0, stdout=CI.canonical_bytes(receipt) + b"\n",
                stderr=b"")

        try:
            FRESH.subprocess.run = fake_run
            replayed, publication = FRESH.replay_capture(
                directory, publish_receipt=False)
        finally:
            FRESH.subprocess.run = original_run
        assert replayed == receipt
        assert publication == "NOT_REQUESTED"
        assert len(invocations) == 1
        command, keyword_arguments = invocations[0]
        assert command[:3] == [
            FRESH.sys.executable, "-B", os.path.abspath(FRESH.__file__)]
        assert command[3:] == ["--child", os.path.abspath(directory)]
        assert keyword_arguments["capture_output"] is True
        assert keyword_arguments["check"] is False

        promoted = copy.deepcopy(receipt)
        promoted["independent_evidence"] = True
        rejects(
            lambda: FRESH.validate_replay_receipt(promoted, summary),
            "an independent-evidence overclaim")
        rejects(
            lambda: FRESH._replay_capture_in_child(directory),
            "a same-process call outside the child entrypoint")

    print(
        "complete_envelope_a1_fresh_replay_test: full stream equality, trailing-"
        "byte rejection, canonical summary, enforced new-interpreter dispatch, "
        "and no-authority controls passed")


if __name__ == "__main__":
    main()
