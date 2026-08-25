#!/usr/bin/env python3
"""Cheap candidate-boundary resume controls for structured ansatz batches."""

from __future__ import annotations

import contextlib
import copy
import io
import os
from pathlib import Path
import tempfile

import canonical_identity as CI
import theory_structured_ansatz_braided_batch_resume as RESUME
import theory_structured_ansatz_candidate_batch as BATCH
import theory_structured_ansatz_candidate_batch_test as FIXTURE


def _rejects(action, label):
    try:
        action()
    except RESUME.StructuredAnsatzBraidedBatchResumeRejected:
        return
    raise AssertionError("structured-ansatz batch resume accepted " + label)


def _fake_routes(state):
    def single_run(root, candidate_file, output_directory):
        row = BATCH.build(
            root, [candidate_file],
            blocking_profile="braided_fusion_category")["body"][
                "candidates"][0]
        candidate_id = row["candidate_record_id"]
        state["calls"].append(candidate_id)
        if state.get("fail_candidate") == candidate_id:
            raise RESUME.StructuredAnsatzBraidedBatchResumeRejected(
                "focused interrupted candidate")
        digest = RESUME._sha256(candidate_id.encode("ascii"))
        archive = {
            "manifest_id": "closed-artifact-manifest-sha256-" + digest,
            "verified_category_member": {
                "artifact_id": "lane-neutral-category-member-sha256-" + digest,
                "artifact_schema": (
                    "scientific-lane-neutral-verified-category-member@v1-"
                    "candidate"),
                "media_type": "application/json",
                "byte_count": 1,
                "sha256": digest,
            },
            "source_route": "category_factorized_v1",
            "artifact_count": 98,
            "root_count": 1,
            "registered_factorized_closure_replayed": True,
            "source_primary_receipts_atomically_validated": True,
            "source_primary_receipt_internal_artifacts_rehydrated": False,
            "c6_receipt_dependencies_resolved": True,
            "category_algebra_recomputed": False,
            "public_durable_reopen_passed": True,
            **dict(RESUME.SINGLE.LANE_ARCHIVE._FALSE_AUTHORITIES),
        }
        output = Path(output_directory)
        output.mkdir()
        (output / "FOCUSED.json").write_bytes(CI.canonical_bytes(archive))
        return {
            "candidate_record_id": (
                "structured-ansatz-candidate-sha256-" + "0" * 64
                if state.get("wrong_candidate_summary") else candidate_id),
            "candidate_count": 1,
            "completed_candidate_count": 1,
            "incomplete_candidate_count": 0,
            "public_durable_reopen_passed": True,
            "lane_neutral_archive_manifest_id": archive["manifest_id"],
            "verified_category_member": archive[
                "verified_category_member"],
        }

    def single_reopen(output_directory, manifest_id):
        state["reopens"] += 1
        raw = (Path(output_directory) / "FOCUSED.json").read_bytes()
        archive = CI.loads_exact_json(raw.decode("utf-8"))
        assert CI.canonical_bytes(archive) == raw
        assert archive["manifest_id"] == manifest_id
        return archive

    return single_run, single_reopen


def _batch(root):
    first = FIXTURE._candidate(root, 1)
    second = FIXTURE._candidate(root, 2)
    return BATCH.build(
        root, [first, second],
        blocking_profile="braided_fusion_category")


def _execute(batch, root, output, state):
    single_run, single_reopen = _fake_routes(state)
    return RESUME._execute(
        batch, root, output, single_run, single_reopen,
        _test_token=RESUME._TEST_TOKEN)


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert RESUME.main([]) == 0
    assert stream.getvalue() == (
        "structured-ansatz braided batch resume: UNRUN "
        "(explicit --run required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-ansatz-resume-") as parent:
        root = os.path.join(parent, "source")
        os.makedirs(root)
        batch = _batch(root)
        rows = batch["body"]["candidates"]
        state = {
            "calls": [], "reopens": 0,
            "fail_candidate": rows[1]["candidate_record_id"],
        }
        output = os.path.join(parent, "campaign")
        _rejects(
            lambda: _execute(batch, root, output, state),
            "an interrupted second candidate as completion")
        assert Path(output).is_dir()
        assert RESUME._member_directory(Path(output), 1).is_dir()
        assert not RESUME._member_directory(Path(output), 2).exists()
        assert not (Path(output) / RESUME._RESULT_FILE).exists()
        assert not (Path(output) / RESUME._COMPLETE_FILE).exists()
        assert state["calls"] == [
            rows[0]["candidate_record_id"], rows[1]["candidate_record_id"]]
        assert (Path(output) / RESUME._INPUTS_DIRECTORY /
                rows[0]["payload_file"]).read_bytes() == (
                    Path(root, rows[0]["payload_file"]).read_bytes())

        state["fail_candidate"] = None
        result = _execute(batch, root, output, state)
        assert result["candidate_archive_reused_count"] == 1
        assert result["candidate_archive_fresh_count"] == 1
        assert state["calls"] == [
            rows[0]["candidate_record_id"], rows[1]["candidate_record_id"],
            rows[1]["candidate_record_id"]]
        reopened = RESUME._reopen_core(
            Path(output), _fake_routes(state)[1])
        assert reopened["candidate_count"] == 2
        assert reopened["all_candidate_archives_deep_reopened"] is True
        assert all(reopened[field] is False
                   for field in RESUME._FALSE_AUTHORITIES)
        _rejects(
            lambda: _execute(batch, root, output, state),
            "a terminal root as a resume root")

        extra_input = Path(output) / RESUME._INPUTS_DIRECTORY / "EXTRA"
        extra_input.write_bytes(b"untrusted extra input")
        _rejects(
            lambda: RESUME._reopen_core(
                Path(output), _fake_routes(state)[1]),
            "an extra file in the frozen input snapshot")
        extra_input.unlink()
        extra_member = (
            RESUME._member_directory(Path(output), 1) / "EXTRA")
        extra_member.write_bytes(b"untrusted extra member data")
        _rejects(
            lambda: RESUME._reopen_core(
                Path(output), _fake_routes(state)[1]),
            "an extra file in a completed member")
        extra_member.unlink()

        (Path(output) / RESUME._COMPLETE_FILE).unlink()
        calls_before = list(state["calls"])
        finalized = _execute(batch, root, output, state)
        assert finalized["candidate_archive_reused_count"] == 2
        assert finalized["candidate_archive_fresh_count"] == 0
        assert state["calls"] == calls_before
        assert (Path(output) / RESUME._COMPLETE_FILE).is_file()

        receipt_path = (
            RESUME._member_directory(Path(output), 1) /
            RESUME._RECEIPT_FILE)
        receipt_raw = receipt_path.read_bytes()
        receipt = CI.loads_exact_json(receipt_raw.decode("utf-8"))
        forged = copy.deepcopy(receipt)
        forged["body"]["candidate_ordinal"] = True
        forged["receipt_id"] = RESUME._content_id(
            RESUME.RECEIPT_PREFIX, "MEMBER_RECEIPT", forged["body"])
        _rejects(lambda: RESUME._validate_document(forged),
                 "bool as a candidate ordinal")
        receipt_path.write_bytes(receipt_raw + b"\n")
        _rejects(
            lambda: RESUME._reopen_core(
                Path(output), _fake_routes(state)[1]),
            "tampered receipt bytes")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-ansatz-resume-symlink-") as parent:
        root = os.path.join(parent, "source")
        os.makedirs(root)
        batch = _batch(root)
        state = {"calls": [], "reopens": 0, "fail_candidate": None}
        output = Path(parent) / "campaign"
        _execute(batch, root, output, state)
        external = Path(parent) / "external-members"
        os.replace(output / RESUME._MEMBERS_DIRECTORY, external)
        os.symlink(external, output / RESUME._MEMBERS_DIRECTORY)
        _rejects(
            lambda: RESUME._reopen_core(
                output, _fake_routes(state)[1]),
            "an externalized members directory symlink")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-ansatz-resume-drift-") as parent:
        root = os.path.join(parent, "source")
        os.makedirs(root)
        batch = _batch(root)
        rows = batch["body"]["candidates"]
        state = {
            "calls": [], "reopens": 0,
            "fail_candidate": rows[1]["candidate_record_id"],
        }
        output = os.path.join(parent, "campaign")
        _rejects(lambda: _execute(batch, root, output, state),
                 "an interrupted candidate")
        with open(Path(root) / rows[1]["payload_file"], "ab") as handle:
            handle.write(b"\n")
        state["fail_candidate"] = None
        _rejects(lambda: _execute(batch, root, output, state),
                 "changed live proposal bytes on resume")
        assert len(state["calls"]) == 2

    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-ansatz-resume-overlap-") as root:
        batch = _batch(root)
        state = {"calls": [], "reopens": 0, "fail_candidate": None}
        _rejects(
            lambda: _execute(
                batch, root, os.path.join(root, "campaign"), state),
            "an output contained in its proposal root")
        assert state["calls"] == []

    with tempfile.TemporaryDirectory(
            prefix="autotqft-structured-ansatz-resume-wrong-unit-") as parent:
        root = os.path.join(parent, "source")
        os.makedirs(root)
        batch = _batch(root)
        state = {
            "calls": [], "reopens": 0, "fail_candidate": None,
            "wrong_candidate_summary": True,
        }
        output = Path(parent) / "campaign"
        _rejects(
            lambda: _execute(batch, root, output, state),
            "a single-candidate summary for the wrong work unit")
        assert not RESUME._member_directory(output, 1).exists()
        assert not (output / RESUME._RESULT_FILE).exists()
        assert not (output / RESUME._COMPLETE_FILE).exists()

    print(
        "theory_structured_ansatz_braided_batch_resume_test=PASS "
        "candidates=2 prefix_reused=1 incomplete_recomputed=1 "
        "result_only_finalized=true terminal_resume=false authority=false")


if __name__ == "__main__":
    main()
