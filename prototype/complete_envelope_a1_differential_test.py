"""Cheap process-boundary and authority controls for the A1 differential."""

import copy
import os
import tempfile

import canonical_identity as CI
import complete_envelope_a1_differential as DIFFERENTIAL
import complete_envelope_a1_fresh_replay as FRESH
import complete_envelope_a1_fresh_replay_test as FRESH_FIXTURE
import complete_envelope_a1_oracle_capture as CAPTURE
import complete_envelope_a1_scientific_crosswalk as CROSSWALK
import complete_envelope_a1_scientific_crosswalk_test as CROSSWALK_FIXTURE


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("A1 differential accepted " + label)


def _fresh_receipt(summary):
    return {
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


def main():
    summary = FRESH_FIXTURE._summary()
    summary_raw = CI.canonical_bytes(summary)
    n, f, r = CROSSWALK_FIXTURE._legacy_artifacts()
    projection = CROSSWALK.projection_from_validated_oracle_parts(
        n, f, r,
        {"N": "legacy-n-claim", "F": "legacy-f-claim", "R": "legacy-r-claim"})
    legacy = DIFFERENTIAL._legacy_child_document(
        _fresh_receipt(summary), projection, summary, summary_raw)
    DIFFERENTIAL.validate_legacy_child(legacy, summary, summary_raw)

    changed = copy.deepcopy(legacy)
    changed["body"]["independent_evidence"] = True
    changed["legacy_replay_id"] = DIFFERENTIAL._content_id(
        DIFFERENTIAL._LEGACY_PREFIX, DIFFERENTIAL._LEGACY_TAG,
        changed["body"])
    rejects(
        lambda: DIFFERENTIAL.validate_legacy_child(
            changed, summary, summary_raw),
        "an independent-evidence overclaim")

    changed = copy.deepcopy(legacy)
    changed["body"]["legacy_projection"]["claim_ids"]["R"] = "different"
    rejects(
        lambda: DIFFERENTIAL.validate_legacy_child(
            changed, summary, summary_raw),
        "a changed projection under the old child identity")

    with tempfile.TemporaryDirectory() as directory:
        with open(
                os.path.join(directory, CAPTURE.SUMMARY_NAME),
                "wb") as handle:
            handle.write(summary_raw)
        invocations = []
        original_run = DIFFERENTIAL.subprocess.run

        def fake_run(command, **kwargs):
            invocations.append((command, kwargs))
            return DIFFERENTIAL.subprocess.CompletedProcess(
                command, 0, stdout=CI.canonical_bytes(legacy) + b"\n",
                stderr=b"")

        try:
            DIFFERENTIAL.subprocess.run = fake_run
            replayed = DIFFERENTIAL.run_legacy_projection_in_fresh_process(
                directory)
        finally:
            DIFFERENTIAL.subprocess.run = original_run
        assert replayed == legacy
        assert len(invocations) == 1
        command, keyword_arguments = invocations[0]
        assert command[:3] == [
            DIFFERENTIAL.sys.executable, "-B",
            os.path.abspath(DIFFERENTIAL.__file__)]
        assert command[3:] == ["--child", os.path.abspath(directory)]
        assert keyword_arguments["capture_output"] is True
        assert keyword_arguments["check"] is False

    rejects(
        lambda: DIFFERENTIAL._legacy_child("not-a-capture"),
        "a same-process legacy projection outside the child entrypoint")

    print(
        "complete_envelope_a1_differential_test: content-bound legacy replay "
        "projection, enforced new-interpreter dispatch, projection mutation "
        "rejection, and explicit no-authority/no-independent-evidence boundary "
        "passed")


if __name__ == "__main__":
    main()
