#!/usr/bin/env python3
"""Cheap controls for one staged factorized common-member campaign."""

from __future__ import annotations

import contextlib
import io
import os
from pathlib import Path
import tempfile

import theory_factorized_braided_single_candidate_campaign as CAMPAIGN
import theory_structured_ansatz_candidate_batch_test as BATCH_FIXTURE


def _rejects(action, label):
    try:
        action()
    except CAMPAIGN.FactorizedBraidedSingleCandidateCampaignRejected:
        return
    raise AssertionError("single-candidate campaign accepted " + label)


def _fake_operations(events, *, stop=None):
    archived = {
        "manifest_id": "closed-artifact-manifest-sha256-" + "1" * 64,
        "verified_category_member": {
            "artifact_id": "lane-neutral-category-member-sha256-" + "2" * 64,
            "artifact_schema": CAMPAIGN.LANE_ARCHIVE.COMMON.SCHEMA,
            "media_type": "application/json",
            "byte_count": 1,
            "sha256": "3" * 64,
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
        **dict(CAMPAIGN.LANE_ARCHIVE._FALSE_AUTHORITIES),
    }

    def require_output(output_directory, discovery_directory, environment,
                       *, repo):
        events.append("require-output")
        return CAMPAIGN.SOURCE.require_fresh_output(
            output_directory, discovery_directory, environment, repo=repo)

    def discovery_run(candidate, *, root, output_dir, repo, environment):
        del environment
        events.append("discovery")
        assert Path(output_dir).parent == Path(root)
        assert Path(root).name == "input"
        prepared, _relative = CAMPAIGN.DISCOVERY.BASE._prepare_output(
            root, output_dir, repo)
        assert Path(prepared) == Path(output_dir)
        if stop == "discovery":
            return {"stage": "CAUSAL_BRAIDED_UNRESOLVED"}
        row = CAMPAIGN.BATCH.build(
            root, [candidate],
            blocking_profile="braided_fusion_category")["body"][
                "candidates"][0]
        return {
            "stage": "EXACT_BRAIDED_IDENTITY_RETURNED",
            "source_candidate": {
                "schema": "theory-candidate@v1",
                "artifact_id": row["candidate_record_id"],
                "byte_count": row["envelope_byte_count"],
                "sha256": row["envelope_sha256"],
            },
        }

    def c6_run(_discovery, _root, output, *, repo, environment):
        del repo, environment
        events.append("c6")
        Path(output).mkdir()
        return {
            "manifest_id": "c6-manifest",
            "all_six_receipts_proved": stop != "c6",
            "public_durable_reopen_passed": True,
        }

    def c7_run(_discovery, root, output, *, repo, environment):
        del repo, environment
        events.append("c7")
        Path(output).mkdir()
        if stop == "input-drift":
            with open(Path(root) / "candidate-01.json", "ab") as handle:
                handle.write(b"\n")
        return {
            "manifest_id": "c7-manifest",
            "public_durable_reopen_passed": True,
        }

    def archive_run(_discovery, _root, _c6, _c6_id, _c7, _c7_id,
                    output, *, repo):
        del repo
        events.append("archive")
        Path(output).mkdir()
        (Path(output) / "FAKE-CLOSURE").write_bytes(b"operational-test-only")
        return dict(archived)

    def archive_reopen(directory, manifest_id):
        events.append("reopen")
        assert manifest_id == archived["manifest_id"]
        assert (Path(directory) / "FAKE-CLOSURE").read_bytes() == (
            b"operational-test-only")
        return dict(archived)

    return {
        "batch_build": CAMPAIGN.BATCH.build,
        "require_output": require_output,
        "discovery_run": discovery_run,
        "c6_run": c6_run,
        "c7_run": c7_run,
        "archive_run": archive_run,
        "archive_reopen": archive_reopen,
        "mkdtemp": CAMPAIGN.tempfile.mkdtemp,
        "replace": CAMPAIGN.os.replace,
        "open_fd": CAMPAIGN.os.open,
        "fsync": CAMPAIGN.os.fsync,
        "close": CAMPAIGN.os.close,
        "rmtree": CAMPAIGN.shutil.rmtree,
        "open_file": CAMPAIGN._PRODUCTION_OPEN,
    }


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert CAMPAIGN.main([]) == 0
    assert stream.getvalue() == (
        "factorized braided single-candidate campaign: UNRUN "
        "(explicit --run-real required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-single-candidate-test-") as parent:
        root = os.path.join(parent, "input")
        os.makedirs(root)
        candidate = BATCH_FIXTURE._candidate(root, 1)
        output = os.path.join(parent, "output")
        events = []
        summary = CAMPAIGN._run_core(
            root, candidate, output, CAMPAIGN.DISCOVERY.REPO,
            dict(os.environ), _fake_operations(events),
            _test_token=CAMPAIGN._TEST_TOKEN)
        assert events == [
            "require-output", "discovery", "c6", "c7", "archive",
            "reopen", "reopen"]
        assert Path(output).is_dir()
        assert (Path(output) / "FAKE-CLOSURE").is_file()
        assert not tuple(Path(parent).glob(
            ".autotqft-factorized-single-candidate-*"))
        assert summary["candidate_count"] == 1
        assert summary["completed_candidate_count"] == 1
        assert summary["candidate_boundary_resume_supported"] is False
        assert summary["interrupted_candidate_recomputed_from_start"] is True
        assert all(summary[field] is False
                   for field in CAMPAIGN._FALSE_AUTHORITIES)

    for stop in ("discovery", "c6", "input-drift"):
        with tempfile.TemporaryDirectory(
                prefix="autotqft-factorized-single-candidate-fault-") as parent:
            root = os.path.join(parent, "input")
            os.makedirs(root)
            candidate = BATCH_FIXTURE._candidate(root, 1)
            output = os.path.join(parent, "output")
            events = []
            _rejects(lambda: CAMPAIGN._run_core(
                root, candidate, output, CAMPAIGN.DISCOVERY.REPO,
                dict(os.environ), _fake_operations(events, stop=stop),
                _test_token=CAMPAIGN._TEST_TOKEN), stop + " failure")
            assert not os.path.lexists(output)
            assert not tuple(Path(parent).glob(
                ".autotqft-factorized-single-candidate-*"))

    entered = []
    original = CAMPAIGN.BATCH.build

    def forged(*_args, **_kwargs):
        entered.append(True)
        raise AssertionError("forged batch builder entered")

    CAMPAIGN.BATCH.build = forged
    try:
        _rejects(
            lambda: CAMPAIGN.run_real("x", "y", "z"),
            "a replaced candidate-batch route")
    finally:
        CAMPAIGN.BATCH.build = original
    assert entered == []
    CAMPAIGN._require_callpoints()
    try:
        CAMPAIGN._PRODUCTION_OPERATIONS["batch_build"] = forged
    except TypeError:
        pass
    else:
        raise AssertionError("production operations mapping is mutable")

    source = Path(CAMPAIGN.__file__).read_text(encoding="utf-8")
    assert "subprocess" not in source
    assert "verify_many(" not in source
    assert "COMPLETE.json" not in source
    print(
        "theory_factorized_braided_single_candidate_campaign_test=PASS "
        "candidate=1 staged=true archive_reused=true interruption_restart=true "
        "authority=false")


if __name__ == "__main__":
    main()
